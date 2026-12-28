# B10 新題批次 B10-b3：衞星運動（sat）——以速率及周期的推導和計算為主
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
from figlib import thermometer, bulb  # noqa: F401（本批次沒有用到溫度計及燈泡）
import math
from decimal import Decimal, ROUND_HALF_UP

TOPICS = {'sat': {'zh': '衛星運動', 'en': 'Satellite motion'}}
CUR = 'sat'

G = 6.67e-11
ME = 5.97e24
RE = 6.37e6
GM = G * ME
PI = math.pi
HR = 3600.0
DAY = 86400.0


# ---------------- 數字格式（四捨五入） ----------------
def sf(x, n=3):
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
    """a\\times10^{b}（不含 $），四捨五入。"""
    x = float('%.12g' % x)
    e = math.floor(math.log10(abs(x)))
    m = Decimal(repr(x / 10 ** e)).quantize(Decimal(1).scaleb(-(n - 1)), rounding=ROUND_HALF_UP)
    if abs(m) >= 10:
        e += 1
        m = Decimal(repr(x / 10 ** e)).quantize(Decimal(1).scaleb(-(n - 1)), rounding=ROUND_HALF_UP)
    return r'%s\times10^{%d}' % ('%.*f' % (n - 1, m), e)


def num(x, n=3):
    """0.01 至 9999 用一般寫法，否則用科學記數。"""
    return sf(x, n) if 0.01 <= abs(x) < 999.5 else sci(x, n)


def rv(x, n=3):
    """取 n 位有效數字後的數值（題目顯示的數據，再用來計算）。"""
    return float(sf(x, n)) if 0.01 <= abs(x) < 9999.5 else float(sci(x, n).replace(r'\times10^{', 'e').replace('}', ''))


GZ = r'（已知：$G=6.67\times10^{-11}$ N m$^{2}$ kg$^{-2}$；地球質量 $=5.97\times10^{24}$ kg；地球半徑 $=6.37\times10^{6}$ m）'
GEN = r'(Given: $G=6.67\times10^{-11}$ N m$^{2}$ kg$^{-2}$; mass of the Earth $=5.97\times10^{24}$ kg; radius of the Earth $=6.37\times10^{6}$ m)'
GZm = r'（已知：$G=6.67\times10^{-11}$ N m$^{2}$ kg$^{-2}$；地球質量 $=5.97\times10^{24}$ kg）'
GEm = r'(Given: $G=6.67\times10^{-11}$ N m$^{2}$ kg$^{-2}$; mass of the Earth $=5.97\times10^{24}$ kg)'
GZ0 = r'（$G=6.67\times10^{-11}$ N m$^{2}$ kg$^{-2}$）'
GE0 = r'($G=6.67\times10^{-11}$ N m$^{2}$ kg$^{-2}$)'

# ---------------- 題目 helper ----------------
CHECK = []
Q = []


def mc(diff, zh, en, correct, wrong, letter, why_zh, why_en, **kw):
    pos = 'ABCD'.index(letter)
    opts = list(wrong)
    opts.insert(pos, correct)
    assert len(opts) == 4
    d = {'kind': 'MC', 'diff': diff, 'topic': CUR, 'zh': zh, 'en': en, 'answer': letter,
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
    return d


def mcn(diff, zh, en, val, wrongs, unit, why_zh, why_en, n=3, unit_en=None, desc=False, **kw):
    """數值選項：由小至大（desc=True 由大至小）排列，答案字母自動定出。"""
    allv = [val] + list(wrongs)
    allv_sorted = sorted(allv, reverse=desc)
    letter = 'ABCD'[allv_sorted.index(val)]
    u_en = unit if unit_en is None else unit_en

    def f(x, u):
        return ('$%s$ %s' % (num(x, n), u)).strip()
    if u_en == unit:
        opts = [f(x, unit) for x in allv_sorted]
        correct = f(val, unit)
        wrong = [o for o in opts if o != correct]
    else:
        opts = [(f(x, unit), f(x, u_en)) for x in allv_sorted]
        correct = (f(val, unit), f(val, u_en))
        wrong = [o for o in opts if o != correct]
    assert len(wrong) == 3, (opts, zh[:30])
    return mc(diff, zh, en, correct, wrong, letter, why_zh, why_en, **kw)


def st(n):
    m = {'1': ('只有 (1)', '(1) only'), '2': ('只有 (2)', '(2) only'), '3': ('只有 (3)', '(3) only'),
         '12': ('只有 (1) 和 (2)', '(1) and (2) only'), '13': ('只有 (1) 和 (3)', '(1) and (3) only'),
         '23': ('只有 (2) 和 (3)', '(2) and (3) only'), '123': ('(1)、(2) 和 (3)', '(1), (2) and (3)')}
    return m[n]


def sq(diff, zh, en, parts, **kw):
    d = {'kind': 'SQ', 'diff': diff, 'topic': CUR, 'zh': zh, 'en': en, 'parts': parts}
    d.update(kw)
    Q.append(d)
    return d


def P(marks, lines, zh, en, ms_zh, ms_en, mark):
    return {'marks': marks, 'lines': lines, 'zh': zh, 'en': en, 'ms_zh': ms_zh, 'ms_en': ms_en, 'mark': mark}


def s(diff, marks, lines, zh, en, ans_zh, ans_en, **kw):
    d = {'kind': 'S', 'diff': diff, 'topic': CUR, 'marks': marks, 'lines': lines, 'zh': zh, 'en': en,
         'ans_zh': ans_zh, 'ans_en': ans_en}
    d.update(kw)
    Q.append(d)
    return d


def figs(fn, *a, **k):
    return {'fig_zh': fn('zh', *a, **k), 'fig_en': fn('en', *a, **k)}


def tabs(rows_zh, rows_en, spec):
    return {'fig_zh': tab(rows_zh, spec), 'fig_en': tab(rows_en, spec)}


def tab(rows, spec):
    s_ = r'{\renewcommand{\arraystretch}{1.35}\begin{tabular}{' + spec + r'}\hline '
    for r in rows:
        s_ += ' & '.join(r) + r'\\\hline '
    return s_ + r'\end{tabular}}'


# ---------------- 圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round]'
END = r'\end{tikzpicture}'
WD = {'zh': {'E': '地球', 'P': '行星', 'X': '行星 X', 'Y': '行星 Y', 'orb': '軌道', 'not': '（不按比例）'},
      'en': {'E': 'Earth', 'P': 'planet', 'X': 'planet X', 'Y': 'planet Y', 'orb': 'orbit', 'not': '(not to scale)'}}


def arrow(x1, y1, x2, y2, opt='thick'):
    return r'\draw[%s,-{Stealth[length=2.4mm]}] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, x1, y1, x2, y2)


def satel(x, y, lab=None, pos='above right'):
    b = r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (x - 0.28, y, x + 0.28, y)
    b += r'\draw[fill=white] (%.3f,%.3f) rectangle (%.3f,%.3f) (%.3f,%.3f) rectangle (%.3f,%.3f);' % (
        x - 0.36, y - 0.07, x - 0.16, y + 0.07, x + 0.16, y - 0.07, x + 0.36, y + 0.07)
    b += r'\filldraw[fill=gray!70] (%.3f,%.3f) rectangle (%.3f,%.3f);' % (x - 0.1, y - 0.1, x + 0.1, y + 0.1)
    if lab:
        b += r'\node[%s,inner sep=4pt] at (%.3f,%.3f) {%s};' % (pos, x, y, lab)
    return b


def planet(L, R=1.0, name='E'):
    b = r'\filldraw[fill=gray!15,thick] (0,0) circle (%.2f);' % R
    b += r'\fill (0,0) circle (1.3pt);'
    if name:
        b += r'\node[below,inner sep=3pt] at (0,-0.05) {%s};' % WD[L].get(name, name)
    return b


def orbit_fig(L, name='E', Ro=2.3, ang=45, slab='S', v=True, vlab='$v$', r=None, h=None, R=None, scale=True, Rp=1.0):
    """行星及一條圓形軌道；r：中心至衞星的標籤；h：離地高度標籤（畫在 -40°）；R：行星半徑標籤。"""
    b = PIC + planet(L, Rp, name)
    b += r'\draw[dashed] (0,0) circle (%.2f);' % Ro
    a = math.radians(ang)
    x, y = Ro * math.cos(a), Ro * math.sin(a)
    if r:
        f = (Rp + Ro) / 2 / Ro
        b += r'\draw (0,0) -- (%.3f,%.3f);' % (x, y)
        b += r'\node[fill=white,inner sep=1pt,font=\footnotesize] at (%.3f,%.3f) {%s};' % (f * x, f * y, r)
    b += satel(x, y, slab, 'above right' if ang < 70 else 'right')
    if v:
        tx, ty = -math.sin(a), math.cos(a)
        b += arrow(x, y, x + 1.0 * tx, y + 1.0 * ty)
        b += r'\node[above left,inner sep=1pt] at (%.3f,%.3f) {%s};' % (x + 1.0 * tx, y + 1.0 * ty, vlab)
    if h:
        a2 = math.radians(-35)
        c, s_ = math.cos(a2), math.sin(a2)
        b += r'\draw[{Stealth[length=1.8mm]}-{Stealth[length=1.8mm]}] (%.3f,%.3f) -- (%.3f,%.3f) node[midway,below left,inner sep=1pt] {%s};' % (
            Rp * c, Rp * s_, Ro * c, Ro * s_, h)
    if R:
        a3 = math.radians(165)
        b += r'\draw (0,0) -- (%.3f,%.3f) node[midway,above,inner sep=2pt] {%s};' % (Rp * math.cos(a3), Rp * math.sin(a3), R)
    if scale:
        b += r'\node[font=\footnotesize] at (0,%.2f) {%s};' % (-Ro - 0.45, WD[L]['not'])
    return b + END


def two_orb(L, ra=1.6, rb=2.7, la='A', lb='B', ta=None, tb=None, name='E', aa=30, ab=125, scale=True):
    b = PIC + planet(L, 0.85, name)
    b += r'\draw[dashed] (0,0) circle (%.2f) (0,0) circle (%.2f);' % (ra, rb)
    for rr, lab, t, ang in ((ra, la, ta, aa), (rb, lb, tb, ab)):
        a = math.radians(ang)
        x, y = rr * math.cos(a), rr * math.sin(a)
        if t:
            b += r'\draw (0,0) -- (%.3f,%.3f);' % (x, y)
            f = (0.85 + rr) / 2 / rr
            mx, my = f * x, f * y
            b += r'\node[fill=white,inner sep=1pt,font=\footnotesize] at (%.3f,%.3f) {%s};' % (mx, my, t)
        b += satel(x, y, lab, 'above right' if ang < 90 else 'above left')
    if scale:
        b += r'\node[font=\footnotesize] at (0,%.2f) {%s};' % (-rb - 0.45, WD[L]['not'])
    return b + END


def two_planets(L, ta, tb, ma, mb):
    """兩個行星各有一顆衞星。"""
    b = PIC
    for cx, nm, rr, t, m in ((0, 'X', 1.5, ta, ma), (5.2, 'Y', 2.0, tb, mb)):
        b += r'\begin{scope}[shift={(%.2f,0)}]' % cx
        b += r'\filldraw[fill=gray!15,thick] (0,0) circle (0.7); \fill (0,0) circle (1.3pt);'
        b += r'\node[below,inner sep=2pt,font=\footnotesize] at (0,-0.72) {%s};' % WD[L][nm]
        b += r'\node[below,inner sep=2pt,font=\footnotesize] at (0,-0.05) {%s};' % m
        b += r'\draw[dashed] (0,0) circle (%.2f);' % rr
        a = math.radians(50)
        x, y = rr * math.cos(a), rr * math.sin(a)
        b += r'\draw (0,0) -- (%.3f,%.3f);' % (x, y)
        b += r'\node[fill=white,inner sep=1pt,font=\footnotesize] at (%.3f,%.3f) {%s};' % (0.6 * x, 0.6 * y, t)
        b += satel(x, y)
        b += r'\end{scope}'
    b += r'\node[font=\footnotesize] at (2.6,-2.45) {%s};' % WD[L]['not']
    return b + END


def arc_fig(L, theta, lab):
    """衞星由 P 移到 Q，圓心角 theta。"""
    Ro = 2.3
    b = PIC + planet(L, 1.0, 'E')
    b += r'\draw[dashed] (0,0) circle (%.2f);' % Ro
    a1, a2 = math.radians(20), math.radians(20 + theta)
    p = (Ro * math.cos(a1), Ro * math.sin(a1))
    q = (Ro * math.cos(a2), Ro * math.sin(a2))
    b += r'\draw (0,0) -- (%.3f,%.3f) (0,0) -- (%.3f,%.3f);' % (p + q)
    b += r'\draw (0.55,0) ++(20:0) arc (20:%d:0.55);' % (20 + theta) if False else ''
    b += r'\draw (%.3f,%.3f) arc (20:%d:0.6);' % (0.6 * math.cos(a1), 0.6 * math.sin(a1), 20 + theta)
    am = math.radians(20 + theta / 2)
    b += r'\node at (%.3f,%.3f) {%s};' % (0.9 * math.cos(am) + 0.05, 0.9 * math.sin(am), lab)
    b += r'\draw[thick,-{Stealth[length=2.4mm]}] (%.3f,%.3f) arc (%d:%d:%.2f);' % (
        (Ro + 0.25) * math.cos(a1 + 0.12), (Ro + 0.25) * math.sin(a1 + 0.12), 20 + 7, 20 + theta - 7, Ro + 0.25)
    b += satel(*p, 'P', 'below right') + satel(*q, 'Q', 'above left' if 20 + theta > 90 else 'above right')
    b += r'\node[font=\footnotesize] at (0,%.2f) {%s};' % (-Ro - 0.45, WD[L]['not'])
    return b + END


def dir_fig(L, order):
    """衞星在軌道頂部（逆時針運行），四個箭咀 A–D。order：四個方向 ['in','out','fwd','back'] 依 A–D 次序。"""
    Ro = 2.2
    b = PIC + planet(L, 1.0, 'E')
    b += r'\draw[dashed] (0,0) circle (%.2f);' % Ro
    b += r'\draw[thick,-{Stealth[length=2.4mm]}] (%.3f,%.3f) arc (-30:-10:%.2f);' % (Ro * math.cos(math.radians(-30)), Ro * math.sin(math.radians(-30)), Ro)
    b += r'\node[right,font=\footnotesize] at (%.3f,%.3f) {%s};' % (Ro * math.cos(math.radians(-20)) + 0.1, Ro * math.sin(math.radians(-20)),
                                                            '運行方向' if L == 'zh' else 'direction of motion')
    x, y = 0, Ro
    vec = {'in': (0, -0.95), 'out': (0, 0.95), 'fwd': (-1.05, 0), 'back': (1.05, 0)}
    posn = {'in': 'right', 'out': 'right', 'fwd': 'above', 'back': 'above'}
    for lab, d in zip('ABCD', order):
        dx, dy = vec[d]
        b += arrow(x, y, x + dx, y + dy)
        b += r'\node[%s,inner sep=2pt] at (%.3f,%.3f) {%s};' % (posn[d], x + dx, y + dy, lab)
    b += r'\filldraw[fill=gray!70] (-0.1,%.3f) rectangle (0.1,%.3f);' % (Ro - 0.1, Ro + 0.1)
    b += r'\node[above left,inner sep=3pt] at (-0.1,%.3f) {S};' % (Ro + 0.05)
    return b + END


def grid_graph(L, xlab, ylab, nx, ny, xs, ys, pts, line=None, curve=None, cell=0.55, xlabs=None, ylabs=None):
    """方格（正方形）坐標紙。nx、ny：格數；xs、ys：每格代表的數值；pts：數據點；line：(x1,y1,x2,y2)；curve：點列。"""
    W, H = nx * cell, ny * cell
    b = PIC + r'\draw[gray!45,step=%.3f] (0,0) grid (%.3f,%.3f);' % (cell, W, H)
    b += r'\draw[thick,-{Stealth[length=2.2mm]}] (0,0) -- (%.3f,0); \draw[thick,-{Stealth[length=2.2mm]}] (0,0) -- (0,%.3f);' % (W + 0.4, H + 0.4)
    X = lambda v: v / xs * cell
    Y = lambda v: v / ys * cell
    for i in range(0, nx + 1, xlabs or 1):
        b += r'\node[below,font=\footnotesize] at (%.3f,0) {%s};' % (i * cell, ('%g' % (i * xs)))
    for j in range(0, ny + 1, ylabs or 1):
        if j:
            b += r'\node[left,font=\footnotesize] at (0,%.3f) {%s};' % (j * cell, ('%g' % (j * ys)))
    b += r'\node[right,align=left] at (%.3f,0) {%s};' % (W + 0.45, xlab)
    b += r'\node[above] at (0,%.3f) {%s};' % (H + 0.45, ylab)
    if line:
        x1, y1, x2, y2 = line
        b += r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (X(x1), Y(y1), X(x2), Y(y2))
    if curve:
        b += r'\draw[thick] plot[smooth] coordinates {%s};' % ' '.join('(%.3f,%.3f)' % (X(a), Y(c)) for a, c in curve)
    for a, c in pts:
        b += r'\draw (%.3f,%.3f) -- ++(0.1,0.1) -- ++(-0.2,-0.2) ++(0,0.2) -- ++(0.2,-0.2);' % (X(a) - 0.0, Y(c))
    return b + END


def graph4(L, ylab, xlab, kinds):
    """四幅小圖 A–D；kinds：'lin0' 過原點直線、'lini' 有截距直線、'up' 上升曲線（凹向下）、'dec' 下降曲線。"""
    b = PIC
    for i, k in enumerate(kinds):
        ox = i * 3.3
        b += r'\begin{scope}[shift={(%.2f,0)}]' % ox
        b += r'\draw[thick,-{Stealth[length=2mm]}] (0,0) -- (2.3,0); \draw[thick,-{Stealth[length=2mm]}] (0,0) -- (0,2.1);'
        b += r'\node[left,font=\footnotesize] at (0,2.0) {%s}; \node[below,font=\footnotesize] at (2.2,0) {%s};' % (ylab, xlab)
        b += r'\node[below left,font=\footnotesize] at (0,0) {0};'
        if k == 'lin0':
            b += r'\draw[thick] (0,0) -- (2.0,1.7);'
        elif k == 'lini':
            b += r'\draw[thick] (0,0.6) -- (2.0,1.8);'
        elif k == 'up':
            b += r'\draw[thick] (0,0) .. controls (0.3,1.2) and (1.0,1.6) .. (2.0,1.75);'
        else:
            b += r'\draw[thick] (0.2,1.85) .. controls (0.45,0.5) and (1.0,0.3) .. (2.0,0.22);'
        b += r'\node at (1.1,-0.65) {%s};' % 'ABCD'[i]
        b += r'\end{scope}'
    return b + END


# =====================================================================
#                              MC（50 題）
# =====================================================================

# MC1 易：由 r 求速率
r1 = 8.40e6
v1 = math.sqrt(GM / r1)
mcn(1, r'一顆衞星以半徑 $8.40\times10^{6}$ m 的圓形軌道繞地球運行。衞星的速率是多少？' + GZm,
    r'A satellite moves round the Earth in a circular orbit of radius $8.40\times10^{6}$ m. What is the speed of the satellite? ' + GEm,
    v1, [GM / r1, math.sqrt(2 * GM / r1), math.sqrt(GM / r1) / (2 * PI)], r'm s$^{-1}$',
    r'$v=\sqrt{\dfrac{GM}{r}}=\sqrt{\dfrac{(6.67\times10^{-11})(5.97\times10^{24})}{8.40\times10^{6}}}=%s$ m s$^{-1}$。$%s$ 是漏了開方；$%s$ 多乘了 $\sqrt{2}$；$%s$ 錯把 $v$ 除以 $2\pi$。' % (sci(v1), sci(GM / r1), sci(math.sqrt(2 * GM / r1)), sci(v1 / (2 * PI))),
    r'$v=\sqrt{\dfrac{GM}{r}}=\sqrt{\dfrac{(6.67\times10^{-11})(5.97\times10^{24})}{8.40\times10^{6}}}=%s$ m s$^{-1}$. $%s$ omits the square root; $%s$ has an extra factor $\sqrt{2}$; $%s$ wrongly divides $v$ by $2\pi$.' % (sci(v1), sci(GM / r1), sci(math.sqrt(2 * GM / r1)), sci(v1 / (2 * PI))))

# MC2 易：由 r 及 v 求周期（分鐘）
r2, v2 = 7.50e6, 7.29e3
T2 = 2 * PI * r2 / v2 / 60
mcn(1, r'一顆衞星以 $7.29\times10^{3}$ m s$^{-1}$ 的速率在半徑 $7.50\times10^{6}$ m 的圓形軌道上繞地球運行。衞星的周期是多少？',
    r'A satellite moves round the Earth at $7.29\times10^{3}$ m s$^{-1}$ in a circular orbit of radius $7.50\times10^{6}$ m. What is the period of the satellite?',
    T2, [r2 / v2 / 60, PI * r2 / v2 / 60, T2 / 60], '分鐘',
    r'$T=\dfrac{2\pi r}{v}=\dfrac{2\pi(7.50\times10^{6})}{7.29\times10^{3}}=%s$ s $=%s$ 分鐘。用 $\dfrac{r}{v}$ 得 %s 分鐘；用 $\dfrac{\pi r}{v}$（半圈）得 %s 分鐘；%s 是把秒化成小時，而不是分鐘。' % (sf(T2 * 60), sf(T2), sf(r2 / v2 / 60), sf(PI * r2 / v2 / 60), sf(T2 / 60)),
    r'$T=\dfrac{2\pi r}{v}=\dfrac{2\pi(7.50\times10^{6})}{7.29\times10^{3}}=%s$ s $=%s$ min. $\dfrac{r}{v}$ gives %s min; $\dfrac{\pi r}{v}$ (half a revolution) gives %s min; %s comes from converting seconds to hours instead of minutes.' % (sf(T2 * 60), sf(T2), sf(r2 / v2 / 60), sf(PI * r2 / v2 / 60), sf(T2 / 60)),
    unit_en='min')

# MC3 易：速率公式
mc(1, r'一顆衞星以半徑 $r$ 的圓形軌道繞質量為 $M$ 的行星運行。衞星的質量為 $m$。衞星的速率 $v$ 是多少？（$G$ 為萬有引力常數）',
   r'A satellite of mass $m$ moves round a planet of mass $M$ in a circular orbit of radius $r$. What is the speed $v$ of the satellite? ($G$ is the universal gravitational constant.)',
   r'$\sqrt{\dfrac{GM}{r}}$', [r'$\sqrt{\dfrac{Gm}{r}}$', r'$\dfrac{GM}{r}$', r'$\sqrt{\dfrac{GM}{r^{2}}}$'], 'D',
   r'$\dfrac{GMm}{r^{2}}=\dfrac{mv^{2}}{r}$，所以 $v^{2}=\dfrac{GM}{r}$，$v=\sqrt{\dfrac{GM}{r}}$。速率由行星質量 $M$ 決定，與衞星質量 $m$ 無關（A 錯）；B 漏了開方；C 未把 $\dfrac{1}{r}$ 約去。',
   r'$\dfrac{GMm}{r^{2}}=\dfrac{mv^{2}}{r}$, so $v^{2}=\dfrac{GM}{r}$ and $v=\sqrt{\dfrac{GM}{r}}$. The speed depends on the mass $M$ of the planet, not on the mass $m$ of the satellite (A is wrong); B omits the square root; C fails to cancel one factor of $r$.')

# MC4 易：周期公式
mc(1, r'一顆衞星以半徑 $r$ 的圓形軌道繞質量為 $M$ 的地球運行。以下哪項是衞星的周期 $T$？（$G$ 為萬有引力常數）',
   r'A satellite moves round the Earth of mass $M$ in a circular orbit of radius $r$. Which of the following gives the period $T$ of the satellite? ($G$ is the universal gravitational constant.)',
   r'$2\pi\sqrt{\dfrac{r^{3}}{GM}}$', [r'$2\pi\sqrt{\dfrac{GM}{r^{3}}}$', r'$2\pi\sqrt{\dfrac{r^{2}}{GM}}$', r'$\dfrac{2\pi r^{3}}{GM}$'], 'A',
   r'$\dfrac{GMm}{r^{2}}=mr\left(\dfrac{2\pi}{T}\right)^{2}$，得 $T^{2}=\dfrac{4\pi^{2}r^{3}}{GM}$，即 $T=2\pi\sqrt{\dfrac{r^{3}}{GM}}$。B 把分子分母倒轉（那是 $\omega$ 的倒數關係弄錯）；C 用了 $r^{2}$；D 漏了開方。',
   r'$\dfrac{GMm}{r^{2}}=mr\left(\dfrac{2\pi}{T}\right)^{2}$ gives $T^{2}=\dfrac{4\pi^{2}r^{3}}{GM}$, i.e. $T=2\pi\sqrt{\dfrac{r^{3}}{GM}}$. B inverts the fraction; C uses $r^{2}$; D omits the square root.')

# MC5 中：空氣阻力令軌道降低
mc(2, r'一顆低軌道衞星受稀薄空氣的阻力影響，軌道半徑在數個月內慢慢減小。衞星每一刻仍可視為作勻速圓周運動。與原來相比，衞星的速率和周期有甚麼改變？',
   r'A low-orbit satellite is affected by the resistance of the thin air, and its orbital radius decreases slowly over several months. At each moment the satellite may still be regarded as moving in uniform circular motion. Compared with before, how do the speed and the period of the satellite change?',
   ('速率增加，周期減少', 'speed increases, period decreases'),
   [('速率減少，周期增加', 'speed decreases, period increases'), ('速率減少，周期減少', 'speed decreases, period decreases'), ('速率增加，周期增加', 'speed increases, period increases')], 'A',
   r'$v=\sqrt{\dfrac{GM}{r}}$，$r$ 減小時 $v$ 增加；$T^{2}\propto r^{3}$，$r$ 減小時 $T$ 減少。很多學生以為「有阻力，所以速率減少」，但衞星降到較低軌道時，引力對它作的功比阻力作的功多，速率反而增加。',
   r'$v=\sqrt{\dfrac{GM}{r}}$, so $v$ increases as $r$ decreases; $T^{2}\propto r^{3}$, so $T$ decreases. Many students think that resistance must reduce the speed, but as the satellite drops to a lower orbit, gravity does more work on it than the resistance does, so its speed actually increases.')

# MC6 中：由高度求周期（分鐘）
h6 = 1.20e6
r6 = RE + h6
T6 = 2 * PI * math.sqrt(r6 ** 3 / GM)
T6h = 2 * PI * math.sqrt(h6 ** 3 / GM)
T6R = 2 * PI * math.sqrt(RE ** 3 / GM)
mcn(2, r'一顆科學衞星在離地面 $1.20\times10^{6}$ m 的高度作圓周運動。衞星的周期是多少？' + GZ,
    r'A scientific satellite moves in a circular orbit at a height of $1.20\times10^{6}$ m above the Earth’s surface. What is the period of the satellite? ' + GEN,
    T6 / 60, [T6h / 60, T6R / 60, T6 / 60 * 2 * PI], '分鐘',
    r'$r=R+h=6.37\times10^{6}+1.20\times10^{6}=7.57\times10^{6}$ m，$T=2\pi\sqrt{\dfrac{r^{3}}{GM}}=%s$ s $=%s$ 分鐘。用 $h$ 代替 $r$ 得 %s 分鐘；只用地球半徑得 %s 分鐘；%s 分鐘是多乘了 $2\pi$。' % (sf(T6), sf(T6 / 60), sf(T6h / 60), sf(T6R / 60), sf(T6 / 60 * 2 * PI)),
    r'$r=R+h=6.37\times10^{6}+1.20\times10^{6}=7.57\times10^{6}$ m, $T=2\pi\sqrt{\dfrac{r^{3}}{GM}}=%s$ s $=%s$ min. Using $h$ instead of $r$ gives %s min; using only the Earth’s radius gives %s min; %s min has an extra factor of $2\pi$.' % (sf(T6), sf(T6 / 60), sf(T6h / 60), sf(T6R / 60), sf(T6 / 60 * 2 * PI)),
    unit_en='min')

# MC7 中：由高度求速率
h7 = 2.50e6
r7 = RE + h7
v7 = math.sqrt(GM / r7)
mcn(2, r'一顆導航測試衞星在離地面 $2.50\times10^{6}$ m 的高度作圓周運動。衞星的速率是多少？' + GZ,
    r'A navigation test satellite moves in a circular orbit at a height of $2.50\times10^{6}$ m above the Earth’s surface. What is the speed of the satellite? ' + GEN,
    v7, [math.sqrt(GM / h7), math.sqrt(GM / RE), math.sqrt(GM / r7 ** 2) * 1000], r'm s$^{-1}$',
    r'$r=6.37\times10^{6}+2.50\times10^{6}=8.87\times10^{6}$ m，$v=\sqrt{\dfrac{GM}{r}}=%s$ m s$^{-1}$。用 $h$ 作 $r$ 得 $%s$；用地球半徑作 $r$ 得 $%s$（這是貼近地面的衞星速率）；$%s$ 是用了 $\sqrt{GM/r^{2}}$ 再把單位弄錯。' % (sci(v7), sci(math.sqrt(GM / h7)), sci(math.sqrt(GM / RE)), sci(math.sqrt(GM / r7 ** 2) * 1000)),
    r'$r=6.37\times10^{6}+2.50\times10^{6}=8.87\times10^{6}$ m, $v=\sqrt{\dfrac{GM}{r}}=%s$ m s$^{-1}$. Using $h$ as $r$ gives $%s$; using the Earth’s radius gives $%s$ (the speed of a satellite skimming the surface); $%s$ comes from $\sqrt{GM/r^{2}}$ with a unit slip.' % (sci(v7), sci(math.sqrt(GM / h7)), sci(math.sqrt(GM / RE)), sci(math.sqrt(GM / r7 ** 2) * 1000)))

# MC8 中：由 v 及 r 求月球質量
v8, r8 = 1.20e3, 2.40e6
M8 = v8 ** 2 * r8 / G
mcn(2, r'一部探測器以 $1.20\times10^{3}$ m s$^{-1}$ 的速率在半徑 $2.40\times10^{6}$ m 的圓形軌道上繞某衞星（天體）運行。該天體的質量是多少？' + GZ0,
    r'A probe moves at $1.20\times10^{3}$ m s$^{-1}$ in a circular orbit of radius $2.40\times10^{6}$ m round a moon. What is the mass of the moon? ' + GE0,
    M8, [v8 * r8 / G, v8 ** 2 / (G * r8), v8 ** 2 * r8 / (2 * PI * G)], 'kg',
    r'$\dfrac{GMm}{r^{2}}=\dfrac{mv^{2}}{r}\Rightarrow M=\dfrac{v^{2}r}{G}=\dfrac{(1.20\times10^{3})^{2}(2.40\times10^{6})}{6.67\times10^{-11}}=%s$ kg。$%s$ kg 漏了把 $v$ 平方；$%s$ kg 是把 $r$ 放在分母；$%s$ kg 錯除了 $2\pi$。' % (sci(M8), sci(v8 * r8 / G), sci(v8 ** 2 / (G * r8)), sci(v8 ** 2 * r8 / (2 * PI * G))),
    r'$\dfrac{GMm}{r^{2}}=\dfrac{mv^{2}}{r}\Rightarrow M=\dfrac{v^{2}r}{G}=\dfrac{(1.20\times10^{3})^{2}(2.40\times10^{6})}{6.67\times10^{-11}}=%s$ kg. $%s$ kg forgets to square $v$; $%s$ kg puts $r$ in the denominator; $%s$ kg wrongly divides by $2\pi$.' % (sci(M8), sci(v8 * r8 / G), sci(v8 ** 2 / (G * r8)), sci(v8 ** 2 * r8 / (2 * PI * G))))

# MC9 中：由 r 及 T（日）求行星質量
r9, T9d = 1.50e8, 2.40
T9 = T9d * DAY
M9 = 4 * PI ** 2 * r9 ** 3 / (G * T9 ** 2)
mcn(2, r'行星 X 的一顆天然衞星以半徑 $1.50\times10^{8}$ m 的圓形軌道繞 X 運行，周期為 2.40 日。X 的質量是多少？' + GZ0,
    r'A natural moon of planet X moves round X in a circular orbit of radius $1.50\times10^{8}$ m with a period of 2.40 days. What is the mass of X? ' + GE0,
    M9, [4 * PI ** 2 * r9 ** 3 / (G * T9), 4 * PI ** 2 * r9 ** 3 / (G * (T9d * 24) ** 2), 4 * PI ** 2 * r9 ** 3 / (G * T9d ** 2)], 'kg',
    r'$T=2.40\times86400=%s$ s，$M=\dfrac{4\pi^{2}r^{3}}{GT^{2}}=%s$ kg。$%s$ kg 漏了把 $T$ 平方；$%s$ kg 是把 $T$ 以小時代入；$%s$ kg 是把 $T$ 以日代入。' % (sci(T9), sci(M9), sci(4 * PI ** 2 * r9 ** 3 / (G * T9)), sci(4 * PI ** 2 * r9 ** 3 / (G * (T9d * 24) ** 2)), sci(4 * PI ** 2 * r9 ** 3 / (G * T9d ** 2))),
    r'$T=2.40\times86400=%s$ s, $M=\dfrac{4\pi^{2}r^{3}}{GT^{2}}=%s$ kg. $%s$ kg forgets to square $T$; $%s$ kg substitutes $T$ in hours; $%s$ kg substitutes $T$ in days.' % (sci(T9), sci(M9), sci(4 * PI ** 2 * r9 ** 3 / (G * T9)), sci(4 * PI ** 2 * r9 ** 3 / (G * (T9d * 24) ** 2)), sci(4 * PI ** 2 * r9 ** 3 / (G * T9d ** 2))))

# MC10 中：r 加倍，T 的改變
T10 = 3.0 * 2 ** 1.5
mcn(2, r'衞星 P 以半徑 $r$ 的圓形軌道繞地球運行，周期為 3.0 小時。衞星 Q 的軌道半徑為 $2r$。Q 的周期是多少？',
    r'Satellite P moves round the Earth in a circular orbit of radius $r$ with a period of 3.0 hours. The orbital radius of satellite Q is $2r$. What is the period of Q?',
    T10, [6.0, 12.0, 3.0 * math.sqrt(2)], '小時',
    r'$T^{2}\propto r^{3}$，$T_Q=3.0\times2^{3/2}=%s$ 小時。6.0 小時是以為 $T\propto r$；12 小時是以為 $T\propto r^{2}$；%s 小時是以為 $T\propto\sqrt{r}$。' % (sf(T10), sf(3 * math.sqrt(2), 2)),
    r'$T^{2}\propto r^{3}$, so $T_Q=3.0\times2^{3/2}=%s$ h. 6.0 h assumes $T\propto r$; 12 h assumes $T\propto r^{2}$; %s h assumes $T\propto\sqrt{r}$.' % (sf(T10), sf(3 * math.sqrt(2), 2)),
    n=2, unit_en='hours')

# MC11 中：由周期比求半徑比
mc(2, r'衞星 A 和 B 都以圓形軌道繞地球運行，周期分別為 1.5 小時和 12 小時。B 的軌道半徑是 A 的多少倍？',
   r'Satellites A and B both move round the Earth in circular orbits, with periods 1.5 hours and 12 hours respectively. How many times the orbital radius of A is the orbital radius of B?',
   '4', ['2.83', '8', '64'], 'B',
   r'$\dfrac{T_B}{T_A}=8$，$r\propto T^{2/3}$，$\dfrac{r_B}{r_A}=8^{2/3}=4$。2.83 是 $\sqrt{8}$（用了 $r\propto\sqrt{T}$）；8 是以為 $r\propto T$；64 是以為 $r\propto T^{2}$。',
   r'$\dfrac{T_B}{T_A}=8$ and $r\propto T^{2/3}$, so $\dfrac{r_B}{r_A}=8^{2/3}=4$. 2.83 is $\sqrt{8}$ (using $r\propto\sqrt{T}$); 8 assumes $r\propto T$; 64 assumes $r\propto T^{2}$.')

# MC12 難：由周期比求速率比
mc(3, r'衞星 X 以速率 $v$ 繞地球作圓周運動。衞星 Y 也繞地球作圓周運動，其周期是 X 的 27 倍。Y 的速率是多少？',
   r'Satellite X moves round the Earth in a circular orbit at speed $v$. Satellite Y also moves round the Earth in a circular orbit, with a period 27 times that of X. What is the speed of Y?',
   r'$\dfrac{v}{3}$', [r'$\dfrac{v}{\sqrt{27}}$', r'$\dfrac{v}{9}$', r'$\dfrac{v}{27}$'], 'A',
   r'$T^{2}\propto r^{3}$：$\dfrac{r_Y}{r_X}=27^{2/3}=9$。$v\propto\dfrac{1}{\sqrt{r}}$：$v_Y=\dfrac{v}{\sqrt{9}}=\dfrac{v}{3}$。$\dfrac{v}{9}$ 是把半徑比當作速率比；$\dfrac{v}{27}$ 是以為 $v\propto\dfrac{1}{T}$（忘了 $r$ 也變）；$\dfrac{v}{\sqrt{27}}$ 是把周期比代入 $v\propto\dfrac{1}{\sqrt{r}}$。',
   r'$T^{2}\propto r^{3}$: $\dfrac{r_Y}{r_X}=27^{2/3}=9$. $v\propto\dfrac{1}{\sqrt{r}}$: $v_Y=\dfrac{v}{\sqrt{9}}=\dfrac{v}{3}$. $\dfrac{v}{9}$ takes the radius ratio as the speed ratio; $\dfrac{v}{27}$ assumes $v\propto\dfrac{1}{T}$ (forgetting that $r$ also changes); $\dfrac{v}{\sqrt{27}}$ puts the period ratio into $v\propto\dfrac{1}{\sqrt{r}}$.')

# MC13 中：判斷題（推導的物理）
mc(2, r'以下哪些有關繞地球作勻速圓周運動的衞星的陳述是正確的？\\(1) 地球對衞星的引力就是衞星所需的向心力。\\(2) 衞星的向心加速度等於衞星所在處的引力場強度。\\(3) 在同一軌道上，質量較大的衞星速率較大。',
   r'Which of the following statements about a satellite in uniform circular motion round the Earth are correct?\\(1) The gravitational force of the Earth on the satellite is the centripetal force required by the satellite.\\(2) The centripetal acceleration of the satellite equals the gravitational field strength at its position.\\(3) In the same orbit, a satellite of larger mass moves faster.',
   st('12'), [st('13'), st('23'), st('123')], 'A',
   r'(1) 對：引力是唯一作用於衞星的力，提供向心力。(2) 對：$ma=\dfrac{GMm}{r^{2}}$，$a=\dfrac{GM}{r^{2}}=g$（該處）。(3) 錯：$v=\sqrt{\dfrac{GM}{r}}$，與衞星質量無關。',
   r'(1) Correct: gravity is the only force on the satellite and provides the centripetal force. (2) Correct: $ma=\dfrac{GMm}{r^{2}}$ so $a=\dfrac{GM}{r^{2}}=g$ there. (3) Wrong: $v=\sqrt{\dfrac{GM}{r}}$ does not depend on the mass of the satellite.')

# MC14 中：由 r 及 T 求向心加速度
r14, T14h = 2.00e7, 7.80
T14 = T14h * HR
a14 = 4 * PI ** 2 * r14 / T14 ** 2
w14 = [2 * PI * r14 / T14 ** 2, r14 / T14 ** 2, 4 * PI ** 2 * r14 / T14h ** 2]
mcn(2, r'一顆衞星以半徑 $2.00\times10^{7}$ m 的圓形軌道繞一個行星運行，周期為 7.80 小時。衞星的向心加速度是多少？',
    r'A satellite moves round a planet in a circular orbit of radius $2.00\times10^{7}$ m with a period of 7.80 hours. What is the centripetal acceleration of the satellite?',
    a14, w14, r'm s$^{-2}$',
    r'$T=7.80\times3600=%s$ s，$a=\omega^{2}r=\dfrac{4\pi^{2}r}{T^{2}}=%s$ m s$^{-2}$。$%s$ 是用了 $\dfrac{2\pi r}{T^{2}}$（即 $\dfrac{v}{T}$）；$%s$ 漏了 $4\pi^{2}$；$%s$ 是沒有把小時化成秒。' % (sci(T14), num(a14), num(w14[0]), num(w14[1]), num(w14[2])),
    r'$T=7.80\times3600=%s$ s, $a=\omega^{2}r=\dfrac{4\pi^{2}r}{T^{2}}=%s$ m s$^{-2}$. $%s$ uses $\dfrac{2\pi r}{T^{2}}$ (i.e. $\dfrac{v}{T}$); $%s$ omits $4\pi^{2}$; $%s$ does not convert hours to seconds.' % (sci(T14), num(a14), num(w14[0]), num(w14[1]), num(w14[2])))

# MC15 中：角速度
r15 = 1.00e7
w15 = math.sqrt(GM / r15 ** 3)
mcn(2, r'一顆衞星以半徑 $1.00\times10^{7}$ m 的圓形軌道繞地球運行。衞星的角速度是多少？' + GZm,
    r'A satellite moves round the Earth in a circular orbit of radius $1.00\times10^{7}$ m. What is the angular velocity of the satellite? ' + GEm,
    w15, [GM / r15 ** 3, w15 / (2 * PI), w15 * 2 * PI], r'rad s$^{-1}$',
    r'$v=r\omega$ 及 $v=\sqrt{\dfrac{GM}{r}}$，所以 $\omega=\sqrt{\dfrac{GM}{r^{3}}}=%s$ rad s$^{-1}$。$%s$ 漏了開方；$%s$ 是 $\dfrac{1}{T}$（每秒轉數，不是角速度）；$%s$ 多乘了 $2\pi$。' % (sci(w15), sci(GM / r15 ** 3), sci(w15 / (2 * PI)), sci(w15 * 2 * PI)),
    r'$v=r\omega$ and $v=\sqrt{\dfrac{GM}{r}}$, so $\omega=\sqrt{\dfrac{GM}{r^{3}}}=%s$ rad s$^{-1}$. $%s$ omits the square root; $%s$ is $\dfrac{1}{T}$ (revolutions per second, not angular velocity); $%s$ has an extra factor of $2\pi$.' % (sci(w15), sci(GM / r15 ** 3), sci(w15 / (2 * PI)), sci(w15 * 2 * PI)))

# MC16 難：貼地軌道周期求密度
T16h = 1.80
T16 = T16h * HR
rho16 = 3 * PI / (G * T16 ** 2)
w16 = [3 * PI / (G * T16h ** 2), 3 / (4 * PI * G * T16 ** 2), 4 * PI ** 2 / (G * T16 ** 2)]
mcn(3, r'一部探測器在行星 Y 表面附近（軌道半徑可視為等於 Y 的半徑）作圓周運動，周期為 1.80 小時。Y 可視為均勻球體。Y 的平均密度是多少？（球體體積 $=\dfrac{4}{3}\pi R^{3}$，$R$ 為半徑）' + GZ0,
    r'A probe moves in a circular orbit just above the surface of planet Y (the orbital radius may be taken as the radius of Y). Its period is 1.80 hours. Y may be regarded as a uniform sphere. What is the average density of Y? (Volume of a sphere $=\dfrac{4}{3}\pi R^{3}$, where $R$ is the radius.) ' + GE0,
    rho16, w16, r'kg m$^{-3}$',
    r'$\dfrac{GMm}{R^{2}}=mR\dfrac{4\pi^{2}}{T^{2}}\Rightarrow M=\dfrac{4\pi^{2}R^{3}}{GT^{2}}$。$\rho=\dfrac{M}{\frac{4}{3}\pi R^{3}}=\dfrac{3\pi}{GT^{2}}=\dfrac{3\pi}{(6.67\times10^{-11})(1.80\times3600)^{2}}=%s$ kg m$^{-3}$（$R$ 約去）。$%s$ 沒有把小時化成秒；$%s$ 是漏了 $M$ 式中的 $4\pi^{2}$（得 $\rho=\dfrac{3}{4\pi GT^{2}}$）；$%s$ 是誤把 $\dfrac{4\pi^{2}}{GT^{2}}$ 當作密度。' % (num(rho16), num(w16[0]), num(w16[1]), num(w16[2])),
    r'$\dfrac{GMm}{R^{2}}=mR\dfrac{4\pi^{2}}{T^{2}}\Rightarrow M=\dfrac{4\pi^{2}R^{3}}{GT^{2}}$. $\rho=\dfrac{M}{\frac{4}{3}\pi R^{3}}=\dfrac{3\pi}{GT^{2}}=\dfrac{3\pi}{(6.67\times10^{-11})(1.80\times3600)^{2}}=%s$ kg m$^{-3}$ ($R$ cancels). $%s$ does not convert hours to seconds; $%s$ omits the $4\pi^{2}$ in the expression for $M$ (giving $\rho=\dfrac{3}{4\pi GT^{2}}$); $%s$ wrongly takes $\dfrac{4\pi^{2}}{GT^{2}}$ as the density.' % (num(rho16), num(w16[0]), num(w16[1]), num(w16[2])))

# MC17 中：衞星動能
m17, h17 = 850, 2.63e6
r17 = RE + h17
K17 = GM * m17 / (2 * r17)
w17 = [GM * m17 / r17, GM * m17 / (2 * h17), GM * m17 / r17 ** 2]
mcn(2, r'一顆質量為 850 kg 的衞星在離地面 $2.63\times10^{6}$ m 的高度作圓周運動。衞星的動能是多少？' + GZ,
    r'A satellite of mass 850 kg moves in a circular orbit at a height of $2.63\times10^{6}$ m above the Earth’s surface. What is the kinetic energy of the satellite? ' + GEN,
    K17, w17, 'J',
    r'$r=6.37\times10^{6}+2.63\times10^{6}=9.00\times10^{6}$ m。$mv^{2}=\dfrac{GMm}{r}$，$\text{KE}=\dfrac{1}{2}mv^{2}=\dfrac{GMm}{2r}=%s$ J。$%s$ J 漏了 $\dfrac{1}{2}$；$%s$ J 用了 $h$ 作 $r$；$%s$ 是引力的數值（單位為 N），不是動能。' % (sci(K17), sci(w17[0]), sci(w17[1]), sci(w17[2])),
    r'$r=6.37\times10^{6}+2.63\times10^{6}=9.00\times10^{6}$ m. $mv^{2}=\dfrac{GMm}{r}$, so $\text{KE}=\dfrac{1}{2}mv^{2}=\dfrac{GMm}{2r}=%s$ J. $%s$ J omits the $\dfrac{1}{2}$; $%s$ J uses $h$ as $r$; $%s$ is the value of the gravitational force (in N), not the kinetic energy.' % (sci(K17), sci(w17[0]), sci(w17[1]), sci(w17[2])))

# MC18 難：r 變 3 倍，v 與 KE
mc(3, r'一顆衞星由半徑 $r$ 的圓形軌道轉移到半徑 $3r$ 的圓形軌道（衞星質量不變）。與原來相比，衞星在新軌道上的速率和動能分別是原來的多少倍？',
   r'A satellite is transferred from a circular orbit of radius $r$ to a circular orbit of radius $3r$ (its mass is unchanged). Compared with before, by what factors do the speed and the kinetic energy of the satellite change in the new orbit?',
   (r'速率：$\dfrac{1}{\sqrt{3}}$；動能：$\dfrac{1}{3}$', r'speed: $\dfrac{1}{\sqrt{3}}$; KE: $\dfrac{1}{3}$'),
   [(r'速率：$\dfrac{1}{3}$；動能：$\dfrac{1}{9}$', r'speed: $\dfrac{1}{3}$; KE: $\dfrac{1}{9}$'),
    (r'速率：$\dfrac{1}{\sqrt{3}}$；動能：$\dfrac{1}{\sqrt{3}}$', r'speed: $\dfrac{1}{\sqrt{3}}$; KE: $\dfrac{1}{\sqrt{3}}$'),
    (r'速率：$\sqrt{3}$；動能：3', r'speed: $\sqrt{3}$; KE: 3')], 'D',
   r'$v=\sqrt{\dfrac{GM}{r}}$，半徑變 3 倍，速率變 $\dfrac{1}{\sqrt{3}}$ 倍；$\text{KE}\propto v^{2}$，所以動能變 $\dfrac{1}{3}$ 倍。A 是以為 $v\propto\dfrac{1}{r}$；B 忘了動能與 $v^{2}$ 成正比；C 以為高軌道衞星較快。',
   r'$v=\sqrt{\dfrac{GM}{r}}$: when the radius is tripled, the speed becomes $\dfrac{1}{\sqrt{3}}$ times; $\text{KE}\propto v^{2}$, so the KE becomes $\dfrac{1}{3}$ times. A assumes $v\propto\dfrac{1}{r}$; B forgets that KE is proportional to $v^{2}$; C thinks a higher satellite is faster.')

# MC19 中：不同行星，同一軌道半徑
mc(2, r'行星 X 的質量是行星 Y 的 4 倍。衞星 P 繞 X 運行，衞星 Q 繞 Y 運行，兩者的圓形軌道半徑相同。P 的速率與 Q 的速率之比，以及 P 的周期與 Q 的周期之比是多少？',
   r'The mass of planet X is 4 times that of planet Y. Satellite P moves round X and satellite Q moves round Y, both in circular orbits of the same radius. What are the ratio of the speed of P to that of Q, and the ratio of the period of P to that of Q?',
   (r'速率比 $2:1$；周期比 $1:2$', r'speed ratio $2:1$; period ratio $1:2$'),
   [(r'速率比 $4:1$；周期比 $1:4$', r'speed ratio $4:1$; period ratio $1:4$'),
    (r'速率比 $2:1$；周期比 $2:1$', r'speed ratio $2:1$; period ratio $2:1$'),
    (r'速率比 $1:2$；周期比 $2:1$', r'speed ratio $1:2$; period ratio $2:1$')], 'A',
   r'$v=\sqrt{\dfrac{GM}{r}}\propto\sqrt{M}$，速率比 $=\sqrt{4}=2$；$T=\dfrac{2\pi r}{v}$，$r$ 相同，周期比 $=1:2$。B 漏了開方；C 以為速率大周期也大；D 把比例倒轉了。',
   r'$v=\sqrt{\dfrac{GM}{r}}\propto\sqrt{M}$, so the speed ratio is $\sqrt{4}=2$; $T=\dfrac{2\pi r}{v}$ with the same $r$, so the period ratio is $1:2$. B omits the square root; C thinks a larger speed means a longer period; D inverts the ratio.')

# MC20 易：單位
mc(1, r'$G$ 為萬有引力常數，$M$ 為地球質量，$r$ 為衞星的軌道半徑。$\sqrt{\dfrac{r^{3}}{GM}}$ 的單位是甚麼？（$G$ 的單位是 N m$^{2}$ kg$^{-2}$）',
   r'$G$ is the universal gravitational constant, $M$ is the mass of the Earth and $r$ is the orbital radius of a satellite. What is the unit of $\sqrt{\dfrac{r^{3}}{GM}}$? (The unit of $G$ is N m$^{2}$ kg$^{-2}$.)',
   's', [r'm s$^{-1}$', r'm s$^{-2}$', r's$^{-1}$'], 'D',
   r'N $=$ kg m s$^{-2}$，所以 $G$ 的單位是 m$^{3}$ kg$^{-1}$ s$^{-2}$，$GM$ 的單位是 m$^{3}$ s$^{-2}$。$\dfrac{r^{3}}{GM}$ 的單位是 s$^{2}$，開方得 s。這正是 $T=2\pi\sqrt{\dfrac{r^{3}}{GM}}$ 中的時間單位。m s$^{-1}$ 是 $\sqrt{\dfrac{GM}{r}}$（速率）的單位；s$^{-1}$ 是角速度 $\sqrt{\dfrac{GM}{r^{3}}}$ 的單位。',
   r'N $=$ kg m s$^{-2}$, so the unit of $G$ is m$^{3}$ kg$^{-1}$ s$^{-2}$ and that of $GM$ is m$^{3}$ s$^{-2}$. $\dfrac{r^{3}}{GM}$ has unit s$^{2}$; its square root has unit s, the time unit in $T=2\pi\sqrt{\dfrac{r^{3}}{GM}}$. m s$^{-1}$ is the unit of $\sqrt{\dfrac{GM}{r}}$ (speed); s$^{-1}$ is the unit of the angular velocity $\sqrt{\dfrac{GM}{r^{3}}}$.')

# MC21 易：v^2 對 1/r 的線圖
mc(1, r'多顆衞星以不同半徑 $r$ 的圓形軌道繞地球運行。以下哪幅線圖最能表示衞星速率的平方 $v^{2}$ 與 $\dfrac{1}{r}$ 的關係？',
   r'Several satellites move round the Earth in circular orbits of different radii $r$. Which graph best shows the relationship between the square of the speed $v^{2}$ of a satellite and $\dfrac{1}{r}$?',
   'A', ['B', 'C', 'D'], 'A',
   r'$v^{2}=\dfrac{GM}{r}=GM\times\dfrac{1}{r}$，$v^{2}$ 與 $\dfrac{1}{r}$ 成正比，線圖是一條穿過原點的直線，斜率為 $GM$，即 A。B 是上升曲線；C 的直線有截距；D 是下降曲線（$v^{2}$ 對 $r$ 的形狀）。',
   r'$v^{2}=\dfrac{GM}{r}=GM\times\dfrac{1}{r}$, so $v^{2}$ is directly proportional to $\dfrac{1}{r}$: a straight line through the origin with slope $GM$, i.e. A. B is a rising curve; C is a straight line with an intercept; D is a falling curve (the shape of $v^{2}$ against $r$).',
   **figs(graph4, '$v^{2}$', r'$\frac{1}{r}$', ['lin0', 'up', 'lini', 'dec']))

# MC22 中：T^2 對 r^3 線圖求行星質量
k22 = 3.0e-16
M22 = 4 * PI ** 2 / (G * k22)
pts22 = [(1.0, 3.0), (2.5, 7.5), (4.0, 12.0), (6.0, 18.0)]
fig22 = lambda L: grid_graph(L, r'$r^{3}$ / $10^{25}$ m$^{3}$', r'$T^{2}$ / $10^{9}$ s$^{2}$', 7, 10, 1, 2, pts22, line=(0, 0, 6.5, 19.5))
w22 = [1 / (G * k22), 2 * PI / (G * k22), 4 * PI ** 2 / (G * k22 * 100)]
mcn(2, r'行星 Z 有多顆天然衞星。下圖顯示各衞星周期的平方 $T^{2}$ 與軌道半徑的立方 $r^{3}$ 的關係。Z 的質量是多少？' + GZ0,
    r'Planet Z has several natural moons. The graph shows the square of the period $T^{2}$ of each moon against the cube of its orbital radius $r^{3}$. What is the mass of Z? ' + GE0,
    M22, w22, 'kg',
    r'斜率 $=\dfrac{18.0\times10^{9}}{6.0\times10^{25}}=3.0\times10^{-16}$ s$^{2}$ m$^{-3}$。$T^{2}=\dfrac{4\pi^{2}}{GM}r^{3}$，斜率 $=\dfrac{4\pi^{2}}{GM}$，$M=\dfrac{4\pi^{2}}{G\times\text{斜率}}=%s$ kg。$%s$ kg 漏了 $4\pi^{2}$；$%s$ kg 是用了 $2\pi$ 代替 $4\pi^{2}$；$%s$ kg 是讀軸時把 $10^{9}$ 當作 $10^{11}$。' % (sci(M22), sci(w22[0]), sci(w22[1]), sci(w22[2])),
    r'Slope $=\dfrac{18.0\times10^{9}}{6.0\times10^{25}}=3.0\times10^{-16}$ s$^{2}$ m$^{-3}$. $T^{2}=\dfrac{4\pi^{2}}{GM}r^{3}$, so slope $=\dfrac{4\pi^{2}}{GM}$ and $M=\dfrac{4\pi^{2}}{G\times\text{slope}}=%s$ kg. $%s$ kg omits $4\pi^{2}$; $%s$ kg uses $2\pi$ instead of $4\pi^{2}$; $%s$ kg misreads $10^{9}$ on the axis as $10^{11}$.' % (sci(M22), sci(w22[0]), sci(w22[1]), sci(w22[2])),
    fig_zh=fig22('zh'), fig_en=fig22('en'))

# MC23 易：加速度方向
mc(1, r'衞星 S 以恆定速率沿圓形軌道逆時針繞地球運行。圖中哪個箭咀表示 S 在圖示位置時加速度的方向？',
   r'Satellite S moves anticlockwise round the Earth at constant speed in a circular orbit. Which arrow in the figure shows the direction of the acceleration of S at the position shown?',
   'D', ['A', 'B', 'C'], 'D',
   r'作勻速圓周運動的衞星，加速度（向心加速度）指向圓心，即指向地心（D）。A 是速度的方向（切線、沿運行方向）；B 指離地心；C 與運行方向相反。',
   r'For a satellite in uniform circular motion, the (centripetal) acceleration points towards the centre of the circle, i.e. the centre of the Earth (D). A is the direction of the velocity (along the tangent, in the direction of motion); B points away from the Earth; C is opposite to the motion.',
   **figs(dir_fig, ['fwd', 'out', 'back', 'in']))

# MC24 中：由速率求高度
v24 = 5.50e3
r24 = GM / v24 ** 2
h24 = r24 - RE
mcn(2, r'一顆衞星以 $5.50\times10^{3}$ m s$^{-1}$ 的速率繞地球作圓周運動。衞星離地面多高？' + GZ,
    r'A satellite moves round the Earth in a circular orbit at a speed of $5.50\times10^{3}$ m s$^{-1}$. How high is the satellite above the Earth’s surface? ' + GEN,
    h24, [r24, h24 + 2 * RE, r24 / 2], 'm',
    r'$r=\dfrac{GM}{v^{2}}=\dfrac{(6.67\times10^{-11})(5.97\times10^{24})}{(5.50\times10^{3})^{2}}=%s$ m，高度 $h=r-R=%s$ m。$%s$ m 是軌道半徑（忘了減地球半徑）；$%s$ m 是把 $R$ 加上而不是減去；$%s$ m 是把 $r$ 除以 2。' % (sci(r24), sci(h24), sci(r24), sci(h24 + 2 * RE), sci(r24 / 2)),
    r'$r=\dfrac{GM}{v^{2}}=\dfrac{(6.67\times10^{-11})(5.97\times10^{24})}{(5.50\times10^{3})^{2}}=%s$ m, so the height is $h=r-R=%s$ m. $%s$ m is the orbital radius (forgetting to subtract the Earth’s radius); $%s$ m adds $R$ instead of subtracting it; $%s$ m halves $r$.' % (sci(r24), sci(h24), sci(r24), sci(h24 + 2 * RE), sci(r24 / 2)))

# MC25 難：由周期求高度
T25 = 110 * 60
r25 = (GM * T25 ** 2 / (4 * PI ** 2)) ** (1 / 3)
h25 = r25 - RE
w25 = [r25, (GM * T25 ** 2) ** (1 / 3) - RE, (GM * T25 ** 2 / (4 * PI ** 2)) ** 0.5 - RE]
mcn(3, r'一顆地球觀測衞星以圓形軌道繞地球運行，周期為 110 分鐘。衞星離地面多高？' + GZ,
    r'An Earth-observation satellite moves round the Earth in a circular orbit with a period of 110 minutes. How high is the satellite above the Earth’s surface? ' + GEN,
    h25, w25, 'm',
    r'$T=6600$ s，$r^{3}=\dfrac{GMT^{2}}{4\pi^{2}}$，$r=%s$ m，$h=r-R=%s$ m。$%s$ m 是軌道半徑（未減 $R$）；$%s$ m 漏了 $4\pi^{2}$；$%s$ m 是開平方而不是開立方。' % (sci(r25), sci(h25), sci(w25[0]), sci(w25[1]), sci(w25[2])),
    r'$T=6600$ s, $r^{3}=\dfrac{GMT^{2}}{4\pi^{2}}$, $r=%s$ m, $h=r-R=%s$ m. $%s$ m is the orbital radius ($R$ not subtracted); $%s$ m omits $4\pi^{2}$; $%s$ m takes a square root instead of a cube root.' % (sci(r25), sci(h25), sci(w25[0]), sci(w25[1]), sci(w25[2])), desc=True)

# MC26 易：半圈所需時間
r26, v26 = 1.00e7, 6.31e3
t26 = PI * r26 / v26 / HR
mcn(1, r'一顆衞星以 $6.31\times10^{3}$ m s$^{-1}$ 的速率在半徑 $1.00\times10^{7}$ m 的圓形軌道上繞地球運行。衞星由地球的一邊運行到正對面的另一邊（即半圈）需時多少？',
    r'A satellite moves round the Earth at $6.31\times10^{3}$ m s$^{-1}$ in a circular orbit of radius $1.00\times10^{7}$ m. How long does it take to travel from one side of the Earth to the opposite side (i.e. half a revolution)?',
    t26, [2 * t26, t26 / 2, r26 / v26 / HR], '小時',
    r'半圈的路程 $=\pi r$，時間 $=\dfrac{\pi r}{v}=\dfrac{\pi(1.00\times10^{7})}{6.31\times10^{3}}=%s$ s $=%s$ 小時。%s 小時是一整圈的時間；%s 小時是四分之一圈；%s 小時是用了 $\dfrac{r}{v}$。' % (sf(t26 * HR), sf(t26), sf(2 * t26), sf(t26 / 2), sf(r26 / v26 / HR)),
    r'Half a revolution is a distance of $\pi r$, so time $=\dfrac{\pi r}{v}=\dfrac{\pi(1.00\times10^{7})}{6.31\times10^{3}}=%s$ s $=%s$ h. %s h is the time for a full revolution; %s h is a quarter of a revolution; %s h uses $\dfrac{r}{v}$.' % (sf(t26 * HR), sf(t26), sf(2 * t26), sf(t26 / 2), sf(r26 / v26 / HR)),
    unit_en='h')

# MC27 中：每日繞地球的圈數
h27 = 5.00e5
r27 = RE + h27
T27 = 2 * PI * math.sqrt(r27 ** 3 / GM)
n27 = DAY / T27
w27 = [DAY / (2 * PI * math.sqrt(RE ** 3 / GM)), DAY / T27 / 2, DAY / (2 * PI * math.sqrt((RE + 2 * h27) ** 3 / GM))]
mcn(2, r'一顆衞星在離地面 $5.00\times10^{5}$ m 的高度作圓周運動。它在 24 小時內大約繞地球多少圈？' + GZ,
    r'A satellite moves in a circular orbit at a height of $5.00\times10^{5}$ m above the Earth’s surface. About how many revolutions round the Earth does it make in 24 hours? ' + GEN,
    n27, w27, '',
    r'$r=6.87\times10^{6}$ m，$T=2\pi\sqrt{\dfrac{r^{3}}{GM}}=%s$ s。圈數 $=\dfrac{86400}{%s}=%s$。%s 是用地球半徑作 $r$；%s 是把圈數除以 2；%s 是把高度加倍。' % (sf(T27), sf(T27), sf(n27), sf(w27[0]), sf(w27[1]), sf(w27[2])),
    r'$r=6.87\times10^{6}$ m, $T=2\pi\sqrt{\dfrac{r^{3}}{GM}}=%s$ s. Number of revolutions $=\dfrac{86400}{%s}=%s$. %s uses the Earth’s radius as $r$; %s halves the number; %s doubles the height.' % (sf(T27), sf(T27), sf(n27), sf(w27[0]), sf(w27[1]), sf(w27[2])))

# MC28 中：虛構行星的衞星周期（日）
M28, r28 = 3.20e26, 5.00e8
T28 = 2 * PI * math.sqrt(r28 ** 3 / (G * M28)) / DAY
w28 = [math.sqrt(r28 ** 3 / (G * M28)) / DAY, 4 * PI ** 2 * r28 ** 3 / (G * M28) / DAY ** 2 * 1, T28 * 2]
mcn(2, r'行星 W 的質量為 $3.20\times10^{26}$ kg。它的一顆衞星以半徑 $5.00\times10^{8}$ m 的圓形軌道繞 W 運行。這顆衞星的周期是多少日？' + GZ0,
    r'The mass of planet W is $3.20\times10^{26}$ kg. One of its moons moves round W in a circular orbit of radius $5.00\times10^{8}$ m. What is the period of this moon in days? ' + GE0,
    T28, w28[:2] + [T28 * PI], '日',
    r'$T=2\pi\sqrt{\dfrac{r^{3}}{GM}}=2\pi\sqrt{\dfrac{(5.00\times10^{8})^{3}}{(6.67\times10^{-11})(3.20\times10^{26})}}=%s$ s $=%s$ 日。%s 日漏了 $2\pi$；%s 日是漏了開方（$\dfrac{4\pi^{2}r^{3}}{GM}$ 是 $T^{2}$）再除以 $86400^{2}$；%s 日多乘了 $\pi$。' % (sci(T28 * DAY), sf(T28), sf(w28[0]), sf(w28[1]), sf(T28 * PI)),
    r'$T=2\pi\sqrt{\dfrac{r^{3}}{GM}}=2\pi\sqrt{\dfrac{(5.00\times10^{8})^{3}}{(6.67\times10^{-11})(3.20\times10^{26})}}=%s$ s $=%s$ days. %s days omits $2\pi$; %s days forgets the square root (takes $T^{2}=\dfrac{4\pi^{2}r^{3}}{GM}$ divided by $86400^{2}$); %s days has an extra factor of $\pi$.' % (sci(T28 * DAY), sf(T28), sf(w28[0]), sf(w28[1]), sf(T28 * PI)),
    unit_en='days')

# MC29 中：高度等於 R 時的速率
mc(2, r'衞星 P 在地球表面附近作圓周運動（軌道半徑可視為地球半徑 $R$），速率為 $v_0$。衞星 Q 在離地面高度 $R$ 處作圓周運動。Q 的速率是多少？',
   r'Satellite P moves in a circular orbit just above the Earth’s surface (its orbital radius may be taken as the Earth’s radius $R$) with speed $v_0$. Satellite Q moves in a circular orbit at a height $R$ above the Earth’s surface. What is the speed of Q?',
   r'$\dfrac{v_0}{\sqrt{2}}$', [r'$v_0$', r'$\dfrac{v_0}{2}$', r'$\dfrac{v_0}{4}$'], 'B',
   r'Q 的軌道半徑 $=R+R=2R$。$v\propto\dfrac{1}{\sqrt{r}}$，$v_Q=\dfrac{v_0}{\sqrt{2}}$。A 是誤以為 $r=R$（用了高度）；C 是以為 $v\propto\dfrac{1}{r}$；D 是以為 $v\propto\dfrac{1}{r^{2}}$（與引力的關係混淆）。',
   r'The orbital radius of Q is $R+R=2R$. $v\propto\dfrac{1}{\sqrt{r}}$, so $v_Q=\dfrac{v_0}{\sqrt{2}}$. A wrongly takes $r=R$ (using the height); C assumes $v\propto\dfrac{1}{r}$; D assumes $v\propto\dfrac{1}{r^{2}}$ (confused with the force).')

# MC30 中：v = sqrt(gR)
g30, R30 = 3.71, 3.39e6
v30 = math.sqrt(g30 * R30)
mcn(2, r'某行星表面的重力加速度為 3.71 m s$^{-2}$，半徑為 $3.39\times10^{6}$ m。一部探測器在該行星表面附近作圓周運動（軌道半徑可視為行星半徑）。探測器的速率是多少？',
    r'The acceleration due to gravity on the surface of a planet is 3.71 m s$^{-2}$ and its radius is $3.39\times10^{6}$ m. A probe moves in a circular orbit just above the surface (the orbital radius may be taken as the radius of the planet). What is the speed of the probe?',
    v30, [g30 * R30, math.sqrt(2 * g30 * R30), math.sqrt(g30 * R30) / 2], r'm s$^{-1}$',
    r'向心加速度 $=g$：$\dfrac{v^{2}}{R}=g$，$v=\sqrt{gR}=\sqrt{3.71\times3.39\times10^{6}}=%s$ m s$^{-1}$。$%s$ 漏了開方；$%s$ 多乘了 $\sqrt{2}$；$%s$ 錯除了 2。' % (sci(v30), sci(g30 * R30), sci(math.sqrt(2 * g30 * R30)), sci(v30 / 2)),
    r'Centripetal acceleration $=g$: $\dfrac{v^{2}}{R}=g$, so $v=\sqrt{gR}=\sqrt{3.71\times3.39\times10^{6}}=%s$ m s$^{-1}$. $%s$ omits the square root; $%s$ has an extra factor $\sqrt{2}$; $%s$ wrongly divides by 2.' % (sci(v30), sci(g30 * R30), sci(math.sqrt(2 * g30 * R30)), sci(v30 / 2)))

# MC31 中：T = 2π sqrt(R/g)
T31 = 2 * PI * math.sqrt(RE / 9.81) / 60
w31 = [math.sqrt(RE / 9.81) / 60, 2 * PI * math.sqrt(RE / 9.81) / HR, PI * math.sqrt(RE / 9.81) / 60]
mcn(2, r'假設沒有空氣阻力，一顆衞星可貼着地球表面作圓周運動。地球表面的重力加速度為 9.81 m s$^{-2}$，地球半徑為 $6.37\times10^{6}$ m。這顆衞星的周期是多少？',
    r'Suppose there were no air resistance, so that a satellite could move in a circular orbit just above the Earth’s surface. The acceleration due to gravity at the surface is 9.81 m s$^{-2}$ and the Earth’s radius is $6.37\times10^{6}$ m. What would be the period of this satellite?',
    T31, [w31[0], w31[2], T31 * 2], '分鐘',
    r'$g=\omega^{2}R=\dfrac{4\pi^{2}R}{T^{2}}$，$T=2\pi\sqrt{\dfrac{R}{g}}=2\pi\sqrt{\dfrac{6.37\times10^{6}}{9.81}}=%s$ s $=%s$ 分鐘。%s 分鐘漏了 $2\pi$；%s 分鐘只用了 $\pi$；%s 分鐘多乘了 2。' % (sf(T31 * 60), sf(T31), sf(w31[0]), sf(w31[2]), sf(T31 * 2)),
    r'$g=\omega^{2}R=\dfrac{4\pi^{2}R}{T^{2}}$, so $T=2\pi\sqrt{\dfrac{R}{g}}=2\pi\sqrt{\dfrac{6.37\times10^{6}}{9.81}}=%s$ s $=%s$ min. %s min omits $2\pi$; %s min uses only $\pi$; %s min has an extra factor of 2.' % (sf(T31 * 60), sf(T31), sf(w31[0]), sf(w31[2]), sf(T31 * 2)),
    unit_en='min', desc=True)

# MC32 易：為何速率與衞星質量無關
mc(1, r'兩顆質量不同的衞星在同一圓形軌道上繞地球運行。為甚麼它們的速率相同？',
   r'Two satellites of different masses move round the Earth in the same circular orbit. Why do they have the same speed?',
   ('引力和所需向心力都與衞星質量成正比，衞星質量在方程中消去。', 'Both the gravitational force and the required centripetal force are proportional to the mass of the satellite, so the mass cancels in the equation.'),
   [('地球對兩顆衞星的引力相同。', 'The Earth exerts the same gravitational force on both satellites.'),
    ('太空中沒有空氣阻力。', 'There is no air resistance in space.'),
    ('兩顆衞星都處於失重狀態，所以不受引力。', 'Both satellites are weightless, so no gravitational force acts on them.')], 'A',
   r'$\dfrac{GMm}{r^{2}}=\dfrac{mv^{2}}{r}$，兩邊都有 $m$，消去後 $v=\sqrt{\dfrac{GM}{r}}$。B 錯：引力與 $m$ 成正比，質量大的衞星受較大引力。C 不是原因。D 錯：衞星仍受引力，引力提供向心力。',
   r'$\dfrac{GMm}{r^{2}}=\dfrac{mv^{2}}{r}$: $m$ appears on both sides and cancels, giving $v=\sqrt{\dfrac{GM}{r}}$. B is wrong: the force is proportional to $m$, so the heavier satellite feels a larger force. C is not the reason. D is wrong: the satellites are still acted on by gravity, which provides the centripetal force.')

# MC33 中：引力對衞星作功
mc(2, r'一顆衞星沿圓形軌道繞地球作勻速圓周運動。以下哪些陳述是正確的？\\(1) 地球引力對衞星不作功。\\(2) 衞星的動能保持不變。\\(3) 衞星的速度保持不變。',
   r'A satellite moves round the Earth in uniform circular motion. Which of the following statements are correct?\\(1) The gravitational force of the Earth does no work on the satellite.\\(2) The kinetic energy of the satellite remains constant.\\(3) The velocity of the satellite remains constant.',
   st('12'), [st('1'), st('13'), st('123')], 'B',
   r'(1) 對：引力指向地心，與速度（切線方向）垂直，不作功。(2) 對：沒有功作於衞星，速率不變，動能不變。(3) 錯：速度的方向不斷改變，所以速度不是恆定的。',
   r'(1) Correct: gravity points to the Earth’s centre, perpendicular to the velocity (along the tangent), so it does no work. (2) Correct: no work is done, so the speed and hence the KE stay constant. (3) Wrong: the direction of the velocity keeps changing, so the velocity is not constant.')

# MC34 中：動能比
mc(2, r'衞星 P 的質量為 $m$，以半徑 $r$ 的圓形軌道繞地球運行；衞星 Q 的質量為 $2m$，以半徑 $4r$ 的圓形軌道繞地球運行。P 的動能與 Q 的動能之比是多少？',
   r'Satellite P of mass $m$ moves round the Earth in a circular orbit of radius $r$; satellite Q of mass $2m$ moves round the Earth in a circular orbit of radius $4r$. What is the ratio of the kinetic energy of P to that of Q?',
   '$2:1$', ['$1:2$', '$4:1$', '$8:1$'], 'B',
   r'$\text{KE}=\dfrac{1}{2}mv^{2}=\dfrac{GMm}{2r}\propto\dfrac{m}{r}$。$\dfrac{\text{KE}_P}{\text{KE}_Q}=\dfrac{m/r}{2m/4r}=2$。$1:2$ 是把比例倒轉；$4:1$ 是忘了 Q 的質量是 $2m$；$8:1$ 是以為 $\text{KE}\propto\dfrac{m}{r^{2}}$。',
   r'$\text{KE}=\dfrac{1}{2}mv^{2}=\dfrac{GMm}{2r}\propto\dfrac{m}{r}$. $\dfrac{\text{KE}_P}{\text{KE}_Q}=\dfrac{m/r}{2m/4r}=2$. $1:2$ inverts the ratio; $4:1$ forgets that Q has mass $2m$; $8:1$ assumes $\text{KE}\propto\dfrac{m}{r^{2}}$.')

# MC35 中：行星質量減半、軌道半徑加倍
mc(2, r'衞星 A 繞地球作圓周運動，速率為 $v$。行星 Y 的質量是地球的一半。衞星 B 繞 Y 作圓周運動，其軌道半徑是 A 的兩倍。B 的速率是多少？',
   r'Satellite A moves round the Earth in a circular orbit at speed $v$. The mass of planet Y is half that of the Earth. Satellite B moves round Y in a circular orbit whose radius is twice that of A. What is the speed of B?',
   r'$\dfrac{v}{2}$', [r'$v$', r'$\dfrac{v}{\sqrt{2}}$', r'$\dfrac{v}{4}$'], 'C',
   r'$v=\sqrt{\dfrac{GM}{r}}$，$\dfrac{v_B}{v}=\sqrt{\dfrac{1/2}{2}}=\sqrt{\dfrac{1}{4}}=\dfrac{1}{2}$。$\dfrac{v}{4}$ 漏了開方；$\dfrac{v}{\sqrt{2}}$ 只考慮了其中一個改變；$v$ 是以為兩個因素互相抵消。',
   r'$v=\sqrt{\dfrac{GM}{r}}$, so $\dfrac{v_B}{v}=\sqrt{\dfrac{1/2}{2}}=\sqrt{\dfrac{1}{4}}=\dfrac{1}{2}$. $\dfrac{v}{4}$ omits the square root; $\dfrac{v}{\sqrt{2}}$ considers only one of the changes; $v$ assumes the two factors cancel.')

# MC36 難：M 及 r 同時改變，周期
mc(3, r'衞星 P 以半徑 $r$ 的圓形軌道繞行星 X 運行，周期為 $T$。行星 Y 的質量是 X 的 8 倍。衞星 Q 以半徑 $2r$ 的圓形軌道繞 Y 運行。Q 的周期是多少？',
   r'Satellite P moves round planet X in a circular orbit of radius $r$ with period $T$. The mass of planet Y is 8 times that of X. Satellite Q moves round Y in a circular orbit of radius $2r$. What is the period of Q?',
   '$T$', [r'$\dfrac{T}{2}$', '$2T$', r'$2\sqrt{2}\,T$'], 'B',
   r'$T=2\pi\sqrt{\dfrac{r^{3}}{GM}}\propto\sqrt{\dfrac{r^{3}}{M}}$。$\dfrac{T_Q}{T}=\sqrt{\dfrac{2^{3}}{8}}=1$，所以 $T_Q=T$。$2\sqrt{2}\,T$ 是忘了行星質量也改變了；$\dfrac{T}{2}$ 和 $2T$ 是用了錯誤的冪次。',
   r'$T=2\pi\sqrt{\dfrac{r^{3}}{GM}}\propto\sqrt{\dfrac{r^{3}}{M}}$. $\dfrac{T_Q}{T}=\sqrt{\dfrac{2^{3}}{8}}=1$, so $T_Q=T$. $2\sqrt{2}\,T$ forgets that the mass of the planet has also changed; $\dfrac{T}{2}$ and $2T$ use wrong powers.')

# MC37 易：較低軌道的衞星
mc(1, r'衞星 L 和 H 都繞地球作圓周運動，L 的軌道半徑較 H 的小。以下哪些陳述是正確的？\\(1) L 的速率較 H 的大。\\(2) L 的周期較 H 的短。\\(3) L 的向心加速度較 H 的大。',
   r'Satellites L and H both move round the Earth in circular orbits, and the orbital radius of L is smaller than that of H. Which of the following statements are correct?\\(1) The speed of L is larger than that of H.\\(2) The period of L is shorter than that of H.\\(3) The centripetal acceleration of L is larger than that of H.',
   st('123'), [st('12'), st('13'), st('23')], 'D',
   r'$v=\sqrt{\dfrac{GM}{r}}$，$r$ 較小則 $v$ 較大，(1) 對；$T^{2}\propto r^{3}$，$r$ 較小則 $T$ 較短，(2) 對；$a=\dfrac{GM}{r^{2}}$，$r$ 較小則 $a$ 較大，(3) 對。',
   r'$v=\sqrt{\dfrac{GM}{r}}$: smaller $r$ gives larger $v$, (1) correct; $T^{2}\propto r^{3}$: smaller $r$ gives shorter $T$, (2) correct; $a=\dfrac{GM}{r^{2}}$: smaller $r$ gives larger $a$, (3) correct.')

# MC38 難：由速率比求周期比
mc(3, r'衞星 A 和 B 都繞地球作圓周運動。A 的速率是 B 的 2 倍。B 的周期是 A 的多少倍？',
   r'Satellites A and B both move round the Earth in circular orbits. The speed of A is twice that of B. How many times the period of A is the period of B?',
   '8', ['2', '4', '16'], 'C',
   r'$v\propto\dfrac{1}{\sqrt{r}}$，$\dfrac{v_A}{v_B}=2$ 得 $\dfrac{r_B}{r_A}=4$。$T^{2}\propto r^{3}$：$\dfrac{T_B}{T_A}=4^{3/2}=8$。（或 $T=\dfrac{2\pi r}{v}$：$\dfrac{T_B}{T_A}=4\times2=8$。）2 是以為 $T\propto\dfrac{1}{v}$；4 是半徑比；16 是以為 $T\propto r^{2}$。',
   r'$v\propto\dfrac{1}{\sqrt{r}}$, so $\dfrac{v_A}{v_B}=2$ gives $\dfrac{r_B}{r_A}=4$. $T^{2}\propto r^{3}$: $\dfrac{T_B}{T_A}=4^{3/2}=8$. (Or $T=\dfrac{2\pi r}{v}$: $\dfrac{T_B}{T_A}=4\times2=8$.) 2 assumes $T\propto\dfrac{1}{v}$ only; 4 is the radius ratio; 16 assumes $T\propto r^{2}$.')

# MC39 易：向心力來源
mc(1, r'一顆人造衞星關掉引擎，沿圓形軌道繞地球運行。是甚麼力提供衞星所需的向心力？',
   r'An artificial satellite with its engines switched off moves round the Earth in a circular orbit. What provides the centripetal force required by the satellite?',
   ('地球對衞星的引力', 'the gravitational force of the Earth on the satellite'),
   [('引擎的推力', 'the thrust of the engines'), ('空氣阻力', 'air resistance'), ('離心力', 'the centrifugal force')], 'A',
   r'衞星關掉引擎後只受地球引力作用，引力指向地心，提供向心力。引擎已關掉，沒有推力；太空中空氣極稀薄，阻力很小且與運動方向相反；「離心力」並不是作用於衞星的真實的力。',
   r'With its engines off, the satellite is acted on only by the Earth’s gravity, which points to the Earth’s centre and provides the centripetal force. The engines are off, so there is no thrust; the air is extremely thin and any resistance acts opposite to the motion; the “centrifugal force” is not a real force acting on the satellite.')

# MC40 易：向心力 mv^2/r
m40, v40, r40 = 1200, 6.90e3, 8.37e6
F40 = m40 * v40 ** 2 / r40
mcn(1, r'一顆質量為 1200 kg 的衞星以 $6.90\times10^{3}$ m s$^{-1}$ 的速率在半徑 $8.37\times10^{6}$ m 的圓形軌道上繞地球運行。地球對衞星的引力是多少？',
    r'A satellite of mass 1200 kg moves round the Earth at $6.90\times10^{3}$ m s$^{-1}$ in a circular orbit of radius $8.37\times10^{6}$ m. What is the gravitational force of the Earth on the satellite?',
    F40, [m40 * v40 / r40, m40 * 9.81, m40 * v40 ** 2 / (2 * r40)], 'N',
    r'引力提供向心力：$F=\dfrac{mv^{2}}{r}=\dfrac{1200(6.90\times10^{3})^{2}}{8.37\times10^{6}}=%s$ N。%s N 漏了把 $v$ 平方；$%s$ N 是用了地面的 $g$（衞星所在處 $g$ 較小）；$%s$ N 是誤用了動能式的 $\dfrac{1}{2}$。' % (sci(F40), sf(m40 * v40 / r40), sci(m40 * 9.81), sci(m40 * v40 ** 2 / (2 * r40))),
    r'Gravity provides the centripetal force: $F=\dfrac{mv^{2}}{r}=\dfrac{1200(6.90\times10^{3})^{2}}{8.37\times10^{6}}=%s$ N. %s N forgets to square $v$; $%s$ N uses $g$ at the Earth’s surface ($g$ is smaller at the satellite); $%s$ N wrongly includes the $\dfrac{1}{2}$ from the KE formula.' % (sci(F40), sf(m40 * v40 / r40), sci(m40 * 9.81), sci(m40 * v40 ** 2 / (2 * r40))))

# MC41 中：哪組數據可能
cands41 = [(3.00e7, math.sqrt(GM / 3.00e7)), (7.00e6, 6.31e3), (1.20e7, 7.80e3), (2.00e7, 5.64e3)]
mc(3, r'以下各選項列出一顆「繞地球作圓周運動的衞星」的軌道半徑 $r$ 及速率 $v$。哪一組數據是可能的？' + GZm,
   r'Each option gives the orbital radius $r$ and speed $v$ of a “satellite in a circular orbit round the Earth”. Which set of data is possible? ' + GEm,
   (r'$r=3.00\times10^{7}$ m，$v=%s$ m s$^{-1}$' % sci(cands41[0][1]), r'$r=3.00\times10^{7}$ m, $v=%s$ m s$^{-1}$' % sci(cands41[0][1])),
   [(r'$r=%s$ m，$v=%s$ m s$^{-1}$' % (sci(a), sci(b)), r'$r=%s$ m, $v=%s$ m s$^{-1}$' % (sci(a), sci(b))) for a, b in cands41[1:]], 'D',
   r'圓形軌道必須符合 $v=\sqrt{\dfrac{GM}{r}}$（即 $v^{2}r=GM=%s$ m$^{3}$ s$^{-2}$）。$r=3.00\times10^{7}$ m 時 $v=%s$ m s$^{-1}$，D 符合。$r=7.00\times10^{6}$ m 時應為 $%s$（$6.31\times10^{3}$ 是 $r=1.00\times10^{7}$ m 的速率）；$r=1.20\times10^{7}$ m 時應為 $%s$（$7.80\times10^{3}$ 約是貼近地面的低軌道衞星的速率）；$r=2.00\times10^{7}$ m 時應為 $%s$。' % (sci(GM), sci(cands41[0][1]), sci(math.sqrt(GM / 7e6)), sci(math.sqrt(GM / 1.2e7)), sci(math.sqrt(GM / 2e7))),
   r'A circular orbit must satisfy $v=\sqrt{\dfrac{GM}{r}}$ (i.e. $v^{2}r=GM=%s$ m$^{3}$ s$^{-2}$). For $r=3.00\times10^{7}$ m, $v=%s$ m s$^{-1}$, so D fits. For $r=7.00\times10^{6}$ m it should be $%s$ ($6.31\times10^{3}$ is the speed for $r=1.00\times10^{7}$ m); for $r=1.20\times10^{7}$ m it should be $%s$ ($7.80\times10^{3}$ is roughly the speed of a satellite in a low orbit close to the surface); for $r=2.00\times10^{7}$ m it should be $%s$.' % (sci(GM), sci(cands41[0][1]), sci(math.sqrt(GM / 7e6)), sci(math.sqrt(GM / 1.2e7)), sci(math.sqrt(GM / 2e7))))

# MC42 易：同一軌道上相同的物理量
mc(1, r'質量為 500 kg 的衞星 P 和質量為 1500 kg 的衞星 Q 在同一圓形軌道上繞地球運行。以下哪個物理量對兩者是相同的？',
   r'Satellite P of mass 500 kg and satellite Q of mass 1500 kg move round the Earth in the same circular orbit. Which of the following quantities is the same for both?',
   ('速率', 'speed'), [('動能', 'kinetic energy'), ('所受的引力', 'gravitational force acting on it'), ('動量的量值', 'magnitude of momentum')], 'A',
   r'$v=\sqrt{\dfrac{GM}{r}}$ 與衞星質量無關，所以速率相同。動能 $\dfrac{1}{2}mv^{2}$、引力 $\dfrac{GMm}{r^{2}}$ 和動量 $mv$ 都與 $m$ 成正比，Q 的是 P 的 3 倍。',
   r'$v=\sqrt{\dfrac{GM}{r}}$ does not depend on the mass of the satellite, so the speeds are equal. The KE $\dfrac{1}{2}mv^{2}$, the force $\dfrac{GMm}{r^{2}}$ and the momentum $mv$ are all proportional to $m$, so those of Q are 3 times those of P.')

# MC43 中：r = 5.00e7 m 的周期（小時）
r43 = 5.00e7
T43 = 2 * PI * math.sqrt(r43 ** 3 / GM) / HR
w43 = [math.sqrt(r43 ** 3 / GM) / HR, 2 * PI * r43 / math.sqrt(GM / r43) / HR / 2, 2 * PI * math.sqrt((r43 - RE) ** 3 / GM) / HR]
mcn(2, r'一顆研究衞星以半徑 $5.00\times10^{7}$ m 的圓形軌道繞地球運行。衞星的周期是多少？' + GZm,
    r'A research satellite moves round the Earth in a circular orbit of radius $5.00\times10^{7}$ m. What is the period of the satellite? ' + GEm,
    T43, w43, '小時',
    r'$T=2\pi\sqrt{\dfrac{r^{3}}{GM}}=2\pi\sqrt{\dfrac{(5.00\times10^{7})^{3}}{(6.67\times10^{-11})(5.97\times10^{24})}}=%s$ s $=%s$ 小時。%s 小時漏了 $2\pi$；%s 小時是半圈的時間；%s 小時是錯把 $5.00\times10^{7}$ m 減去地球半徑 $R$ 作軌道半徑。' % (sci(T43 * HR), sf(T43), sf(w43[0]), sf(w43[1]), sf(w43[2])),
    r'$T=2\pi\sqrt{\dfrac{r^{3}}{GM}}=2\pi\sqrt{\dfrac{(5.00\times10^{7})^{3}}{(6.67\times10^{-11})(5.97\times10^{24})}}=%s$ s $=%s$ h. %s h omits $2\pi$; %s h is the time for half a revolution; %s h wrongly subtracts $R$ from $5.00\times10^{7}$ m.' % (sci(T43 * HR), sf(T43), sf(w43[0]), sf(w43[1]), sf(w43[2])),
    unit_en='hours', desc=True)

# MC44 中：繞月球與繞地球（同一軌道半徑）
k44 = math.sqrt(0.0123)
mcn(2, r'月球的質量是地球的 0.0123 倍。探測器 P 繞月球、探測器 Q 繞地球運行，兩者的圓形軌道半徑相同。P 的速率是 Q 的多少倍？',
    r'The mass of the Moon is 0.0123 times that of the Earth. Probe P moves round the Moon and probe Q moves round the Earth, in circular orbits of the same radius. How many times the speed of Q is the speed of P?',
    k44, [0.0123, 0.0123 ** 2, 1 / k44], '',
    r'$v=\sqrt{\dfrac{GM}{r}}\propto\sqrt{M}$（$r$ 相同），$\dfrac{v_P}{v_Q}=\sqrt{0.0123}=%s$。0.0123 漏了開方；%s 是把質量比平方；%s 是把比例倒轉。' % (sf(k44), sf(0.0123 ** 2), sf(1 / k44)),
    r'$v=\sqrt{\dfrac{GM}{r}}\propto\sqrt{M}$ (same $r$), so $\dfrac{v_P}{v_Q}=\sqrt{0.0123}=%s$. 0.0123 omits the square root; %s squares the mass ratio; %s inverts the ratio.' % (sf(k44), sf(0.0123 ** 2), sf(1 / k44)))

# MC45 難：周期變 3 倍，速率的改變
k45 = 3 ** (-1 / 3)
mcn(3, r'一顆衞星由一條圓形軌道轉移到另一條圓形軌道，使周期變為原來的 3 倍。衞星在新軌道上的速率是原來的多少倍？',
    r'A satellite is moved from one circular orbit to another so that its period becomes 3 times the original value. By what factor does its speed change?',
    k45, [1 / 3, 1 / math.sqrt(3), 3 ** (-2 / 3)], '',
    r'$r\propto T^{2/3}$：半徑變 $3^{2/3}$ 倍；$v\propto r^{-1/2}$：速率變 $(3^{2/3})^{-1/2}=3^{-1/3}=%s$ 倍。%s 是以為 $v\propto\dfrac{1}{T}$；%s 是把周期比直接代入 $v\propto\dfrac{1}{\sqrt{r}}$；%s 是 $3^{-2/3}$（半徑比的倒數）。' % (sf(k45), sf(1 / 3), sf(1 / math.sqrt(3)), sf(3 ** (-2 / 3))),
    r'$r\propto T^{2/3}$: the radius becomes $3^{2/3}$ times; $v\propto r^{-1/2}$: the speed becomes $(3^{2/3})^{-1/2}=3^{-1/3}=%s$ times. %s assumes $v\propto\dfrac{1}{T}$; %s puts the period ratio into $v\propto\dfrac{1}{\sqrt{r}}$; %s is $3^{-2/3}$ (the reciprocal of the radius ratio).' % (sf(k45), sf(1 / 3), sf(1 / math.sqrt(3)), sf(3 ** (-2 / 3))), desc=True)

# MC46 難：由 v 及 T 求天體質量
v46, T46h = 1.60e3, 2.00
T46 = T46h * HR
r46 = v46 * T46 / (2 * PI)
M46 = v46 ** 2 * r46 / G
w46 = [v46 ** 3 * T46 / G, v46 ** 3 * T46h / (2 * PI * G), v46 ** 2 * (v46 * T46) / (G * 4 * PI ** 2)]
mcn(3, r'一部探測器繞某衞星（天體）作圓周運動，速率為 $1.60\times10^{3}$ m s$^{-1}$，周期為 2.00 小時。該天體的質量是多少？' + GZ0,
    r'A probe moves round a moon in a circular orbit with speed $1.60\times10^{3}$ m s$^{-1}$ and period 2.00 hours. What is the mass of the moon? ' + GE0,
    M46, w46, 'kg',
    r'$r=\dfrac{vT}{2\pi}=\dfrac{(1.60\times10^{3})(7200)}{2\pi}=%s$ m；$M=\dfrac{v^{2}r}{G}=%s$ kg。$%s$ kg 漏了除以 $2\pi$（用了 $r=vT$）；$%s$ kg 沒有把小時化成秒；$%s$ kg 多除了 $2\pi$。' % (sci(r46), sci(M46), sci(w46[0]), sci(w46[1]), sci(w46[2])),
    r'$r=\dfrac{vT}{2\pi}=\dfrac{(1.60\times10^{3})(7200)}{2\pi}=%s$ m; $M=\dfrac{v^{2}r}{G}=%s$ kg. $%s$ kg forgets to divide by $2\pi$ (uses $r=vT$); $%s$ kg does not convert hours to seconds; $%s$ kg divides by an extra $2\pi$.' % (sci(r46), sci(M46), sci(w46[0]), sci(w46[1]), sci(w46[2])))

# MC47 易：向心加速度與 r
mc(1, r'一顆衞星以半徑 $r$ 的圓形軌道繞地球運行，向心加速度為 $a$。若衞星改在半徑 $3r$ 的圓形軌道上運行，向心加速度是多少？',
   r'A satellite moves round the Earth in a circular orbit of radius $r$ with centripetal acceleration $a$. If it moves instead in a circular orbit of radius $3r$, what is its centripetal acceleration?',
   r'$\dfrac{a}{9}$', [r'$\dfrac{a}{\sqrt{3}}$', r'$\dfrac{a}{3}$', r'$\dfrac{a}{27}$'], 'C',
   r'向心加速度 $=$ 引力場強度 $=\dfrac{GM}{r^{2}}\propto\dfrac{1}{r^{2}}$，半徑變 3 倍，加速度變 $\dfrac{1}{9}$。$\dfrac{a}{3}$ 以為 $a\propto\dfrac{1}{r}$；$\dfrac{a}{\sqrt{3}}$ 與速率的關係混淆；$\dfrac{a}{27}$ 是以為 $a\propto\dfrac{1}{r^{3}}$。',
   r'Centripetal acceleration $=$ gravitational field strength $=\dfrac{GM}{r^{2}}\propto\dfrac{1}{r^{2}}$; tripling the radius makes the acceleration $\dfrac{1}{9}$ as large. $\dfrac{a}{3}$ assumes $a\propto\dfrac{1}{r}$; $\dfrac{a}{\sqrt{3}}$ confuses it with the speed relation; $\dfrac{a}{27}$ assumes $a\propto\dfrac{1}{r^{3}}$.')

# MC48 中：角速度比
mc(2, r'衞星 A 和 B 都繞地球作圓周運動，B 的軌道半徑是 A 的 4 倍。B 的角速度是 A 的多少倍？',
   r'Satellites A and B both move round the Earth in circular orbits. The orbital radius of B is 4 times that of A. How many times the angular velocity of A is the angular velocity of B?',
   r'$\dfrac{1}{8}$', [r'$\dfrac{1}{4}$', r'$\dfrac{1}{16}$', r'$\dfrac{1}{64}$'], 'B',
   r'$\omega=\sqrt{\dfrac{GM}{r^{3}}}\propto r^{-3/2}$，$\dfrac{\omega_B}{\omega_A}=4^{-3/2}=\dfrac{1}{8}$。$\dfrac{1}{4}$ 是以為 $\omega\propto\dfrac{1}{r}$；$\dfrac{1}{16}$ 是以為 $\omega\propto\dfrac{1}{r^{2}}$；$\dfrac{1}{64}$ 是漏了開方（$\omega^{2}\propto r^{-3}$）。',
   r'$\omega=\sqrt{\dfrac{GM}{r^{3}}}\propto r^{-3/2}$, so $\dfrac{\omega_B}{\omega_A}=4^{-3/2}=\dfrac{1}{8}$. $\dfrac{1}{4}$ assumes $\omega\propto\dfrac{1}{r}$; $\dfrac{1}{16}$ assumes $\omega\propto\dfrac{1}{r^{2}}$; $\dfrac{1}{64}$ forgets the square root ($\omega^{2}\propto r^{-3}$).')

# MC49 易：由 r 及 T 求速率
r49, T49h = 8.06e6, 2.00
v49 = 2 * PI * r49 / (T49h * HR)
mcn(1, r'一顆衞星以半徑 $8.06\times10^{6}$ m 的圓形軌道繞地球運行，周期為 2.00 小時。衞星的速率是多少？',
    r'A satellite moves round the Earth in a circular orbit of radius $8.06\times10^{6}$ m with a period of 2.00 hours. What is the speed of the satellite?',
    v49, [r49 / (T49h * HR), v49 / 60, PI * r49 / (T49h * HR)], r'm s$^{-1}$',
    r'$v=\dfrac{2\pi r}{T}=\dfrac{2\pi(8.06\times10^{6})}{2.00\times3600}=%s$ m s$^{-1}$。$%s$ 漏了 $2\pi$；$%s$ 只用了 $\pi$；$%s$ 是把周期化成秒時多乘了 60。' % (sci(v49), sci(r49 / (T49h * HR)), sci(PI * r49 / (T49h * HR)), num(v49 / 60)),
    r'$v=\dfrac{2\pi r}{T}=\dfrac{2\pi(8.06\times10^{6})}{2.00\times3600}=%s$ m s$^{-1}$. $%s$ omits $2\pi$; $%s$ uses only $\pi$; $%s$ multiplies by an extra 60 when converting the period to seconds.' % (sci(v49), sci(r49 / (T49h * HR)), sci(PI * r49 / (T49h * HR)), num(v49 / 60)))

# MC50 難：判斷題（低、高軌道同質量衞星）
mc(3, r'質量相同的衞星 A 和 B 都繞地球作圓周運動，A 的軌道半徑較 B 的小。以下哪些陳述是正確的？\\(1) A 的動能較 B 的大。\\(2) A 的周期較 B 的短。\\(3) A 的角速度較 B 的小。',
   r'Satellites A and B of the same mass both move round the Earth in circular orbits, and the orbital radius of A is smaller than that of B. Which of the following statements are correct?\\(1) The kinetic energy of A is larger than that of B.\\(2) The period of A is shorter than that of B.\\(3) The angular velocity of A is smaller than that of B.',
   st('12'), [st('1'), st('2'), st('23')], 'C',
   r'(1) 對：$\text{KE}=\dfrac{GMm}{2r}$，$r$ 較小則動能較大。(2) 對：$T^{2}\propto r^{3}$。(3) 錯：$\omega=\dfrac{2\pi}{T}$，A 的周期較短，所以角速度較大。學生常以為「速率大但走的圈小，角速度較小」，其實 $\omega=\dfrac{v}{r}$，$v$ 大而 $r$ 小，$\omega$ 一定較大。',
   r'(1) Correct: $\text{KE}=\dfrac{GMm}{2r}$, so smaller $r$ means larger KE. (2) Correct: $T^{2}\propto r^{3}$. (3) Wrong: $\omega=\dfrac{2\pi}{T}$ and A has the shorter period, so its angular velocity is larger. Indeed $\omega=\dfrac{v}{r}$ with larger $v$ and smaller $r$, so $\omega$ must be larger.')


# =====================================================================
#                              S 短計算（20 題）
# =====================================================================
def ans(*lines):
    return r'\\'.join(lines)


# S1 易：由 r 求 v
rs1 = 9.50e6
vs1 = math.sqrt(GM / rs1)
s(1, 2, 3, r'一顆衞星以半徑 $9.50\times10^{6}$ m 的圓形軌道繞地球運行。求衞星的速率。' + GZm,
  r'A satellite moves round the Earth in a circular orbit of radius $9.50\times10^{6}$ m. Find the speed of the satellite. ' + GEm,
  ans(r'$v=\sqrt{\dfrac{GM}{r}}=\sqrt{\dfrac{(6.67\times10^{-11})(5.97\times10^{24})}{9.50\times10^{6}}}$ \quad 1M', r'$=%s$ m s$^{-1}$ \quad 1A' % sci(vs1)),
  ans(r'$v=\sqrt{\dfrac{GM}{r}}=\sqrt{\dfrac{(6.67\times10^{-11})(5.97\times10^{24})}{9.50\times10^{6}}}$ \quad 1M', r'$=%s$ m s$^{-1}$ \quad 1A' % sci(vs1)))

# S2 易：由 r 及 v 求 T
rs2, vs2 = 1.10e7, 6.02e3
Ts2 = 2 * PI * rs2 / vs2
s(1, 2, 3, r'一顆衞星以 $6.02\times10^{3}$ m s$^{-1}$ 的速率在半徑 $1.10\times10^{7}$ m 的圓形軌道上繞地球運行。求衞星的周期，答案以小時表示。',
  r'A satellite moves round the Earth at $6.02\times10^{3}$ m s$^{-1}$ in a circular orbit of radius $1.10\times10^{7}$ m. Find the period of the satellite in hours.',
  ans(r'$T=\dfrac{2\pi r}{v}=\dfrac{2\pi(1.10\times10^{7})}{6.02\times10^{3}}=%s$ s \quad 1M' % sci(Ts2), r'$=%s$ 小時 \quad 1A' % sf(Ts2 / HR)),
  ans(r'$T=\dfrac{2\pi r}{v}=\dfrac{2\pi(1.10\times10^{7})}{6.02\times10^{3}}=%s$ s \quad 1M' % sci(Ts2), r'$=%s$ h \quad 1A' % sf(Ts2 / HR)))

# S3 易：由 v 及 r 求天體質量
vs3, rs3 = 1.68e3, 1.90e6
Ms3 = vs3 ** 2 * rs3 / G
s(1, 2, 3, r'一部探測器以 $1.68\times10^{3}$ m s$^{-1}$ 的速率在半徑 $1.90\times10^{6}$ m 的圓形軌道上繞某天體運行。求該天體的質量。' + GZ0,
  r'A probe moves round a celestial body at $1.68\times10^{3}$ m s$^{-1}$ in a circular orbit of radius $1.90\times10^{6}$ m. Find the mass of the body. ' + GE0,
  ans(r'$\dfrac{GMm}{r^{2}}=\dfrac{mv^{2}}{r}\Rightarrow M=\dfrac{v^{2}r}{G}=\dfrac{(1.68\times10^{3})^{2}(1.90\times10^{6})}{6.67\times10^{-11}}$ \quad 1M', r'$=%s$ kg \quad 1A' % sci(Ms3)),
  ans(r'$\dfrac{GMm}{r^{2}}=\dfrac{mv^{2}}{r}\Rightarrow M=\dfrac{v^{2}r}{G}=\dfrac{(1.68\times10^{3})^{2}(1.90\times10^{6})}{6.67\times10^{-11}}$ \quad 1M', r'$=%s$ kg \quad 1A' % sci(Ms3)))

# S4 易：周期比
Ts4 = 1.60 * 2.25 ** 1.5
s(1, 2, 3, r'衞星 A 以半徑 $r$ 的圓形軌道繞地球運行，周期為 1.60 小時。衞星 B 的軌道半徑為 $2.25r$。求 B 的周期。',
  r'Satellite A moves round the Earth in a circular orbit of radius $r$ with a period of 1.60 hours. The orbital radius of satellite B is $2.25r$. Find the period of B.',
  ans(r'$T^{2}\propto r^{3}$：$\dfrac{T_B}{T_A}=(2.25)^{3/2}=%s$ \quad 1M' % sf(2.25 ** 1.5, 4), r'$T_B=1.60\times%s=%s$ 小時 \quad 1A' % (sf(2.25 ** 1.5, 4), sf(Ts4))),
  ans(r'$T^{2}\propto r^{3}$: $\dfrac{T_B}{T_A}=(2.25)^{3/2}=%s$ \quad 1M' % sf(2.25 ** 1.5, 4), r'$T_B=1.60\times%s=%s$ h \quad 1A' % (sf(2.25 ** 1.5, 4), sf(Ts4))))

# S5 易：推導 v
s(1, 2, 4, r'一顆質量為 $m$ 的衞星以速率 $v$ 在半徑 $r$ 的圓形軌道上繞質量為 $M$ 的行星運行。推導 $v=\sqrt{\dfrac{GM}{r}}$，其中 $G$ 為萬有引力常數。',
  r'A satellite of mass $m$ moves round a planet of mass $M$ at speed $v$ in a circular orbit of radius $r$. Derive $v=\sqrt{\dfrac{GM}{r}}$, where $G$ is the universal gravitational constant.',
  ans(r'行星對衞星的引力提供向心力：$\dfrac{GMm}{r^{2}}=\dfrac{mv^{2}}{r}$ \quad 1', r'約去 $m$ 及一個 $r$：$v^{2}=\dfrac{GM}{r}$，所以 $v=\sqrt{\dfrac{GM}{r}}$ \quad 1'),
  ans(r'The gravitational force of the planet provides the centripetal force: $\dfrac{GMm}{r^{2}}=\dfrac{mv^{2}}{r}$ \quad 1', r'Cancelling $m$ and one $r$: $v^{2}=\dfrac{GM}{r}$, so $v=\sqrt{\dfrac{GM}{r}}$ \quad 1'))

# S6 易：速率比
vs6 = 3.90e3 * 2
s(1, 2, 3, r'衞星 P 以 $3.90\times10^{3}$ m s$^{-1}$ 的速率繞地球作圓周運動。衞星 Q 的軌道半徑是 P 的 $\dfrac{1}{4}$。求 Q 的速率。',
  r'Satellite P moves round the Earth in a circular orbit at $3.90\times10^{3}$ m s$^{-1}$. The orbital radius of satellite Q is $\dfrac{1}{4}$ that of P. Find the speed of Q.',
  ans(r'$v\propto\dfrac{1}{\sqrt{r}}$：$\dfrac{v_Q}{v_P}=\sqrt{\dfrac{r_P}{r_Q}}=\sqrt{4}=2$ \quad 1M', r'$v_Q=%s$ m s$^{-1}$ \quad 1A' % sci(vs6)),
  ans(r'$v\propto\dfrac{1}{\sqrt{r}}$: $\dfrac{v_Q}{v_P}=\sqrt{\dfrac{r_P}{r_Q}}=\sqrt{4}=2$ \quad 1M', r'$v_Q=%s$ m s$^{-1}$ \quad 1A' % sci(vs6)))

# S7 中：由高度求周期
hs7 = 3.00e6
rs7 = RE + hs7
Ts7 = 2 * PI * math.sqrt(rs7 ** 3 / GM)
s(2, 3, 4, r'一顆衞星在離地面 $3.00\times10^{6}$ m 的高度繞地球作圓周運動。求衞星的周期，答案以分鐘表示。' + GZ,
  r'A satellite moves round the Earth in a circular orbit at a height of $3.00\times10^{6}$ m above the surface. Find the period of the satellite in minutes. ' + GEN,
  ans(r'$r=6.37\times10^{6}+3.00\times10^{6}=9.37\times10^{6}$ m \quad 1A', r'$T=2\pi\sqrt{\dfrac{r^{3}}{GM}}=2\pi\sqrt{\dfrac{(9.37\times10^{6})^{3}}{(6.67\times10^{-11})(5.97\times10^{24})}}$ \quad 1M', r'$=%s$ s $=%s$ 分鐘 \quad 1A' % (sf(Ts7), sf(Ts7 / 60))),
  ans(r'$r=6.37\times10^{6}+3.00\times10^{6}=9.37\times10^{6}$ m \quad 1A', r'$T=2\pi\sqrt{\dfrac{r^{3}}{GM}}=2\pi\sqrt{\dfrac{(9.37\times10^{6})^{3}}{(6.67\times10^{-11})(5.97\times10^{24})}}$ \quad 1M', r'$=%s$ s $=%s$ min \quad 1A' % (sf(Ts7), sf(Ts7 / 60))))

# S8 中：由高度求速率
hs8 = 9.00e5
rs8 = RE + hs8
vs8 = math.sqrt(GM / rs8)
s(2, 2, 3, r'一顆海洋監測衞星在離地面 $9.00\times10^{5}$ m 的高度繞地球作圓周運動。求衞星的速率。' + GZ,
  r'An ocean-monitoring satellite moves round the Earth in a circular orbit at a height of $9.00\times10^{5}$ m above the surface. Find the speed of the satellite. ' + GEN,
  ans(r'$r=6.37\times10^{6}+0.90\times10^{6}=7.27\times10^{6}$ m；$v=\sqrt{\dfrac{GM}{r}}$ \quad 1M', r'$=%s$ m s$^{-1}$ \quad 1A' % sci(vs8)),
  ans(r'$r=6.37\times10^{6}+0.90\times10^{6}=7.27\times10^{6}$ m; $v=\sqrt{\dfrac{GM}{r}}$ \quad 1M', r'$=%s$ m s$^{-1}$ \quad 1A' % sci(vs8)))

# S9 中：由周期求軌道半徑
Ts9 = 12.0 * HR
rs9 = (GM * Ts9 ** 2 / (4 * PI ** 2)) ** (1 / 3)
s(2, 3, 4, r'一顆衞星以圓形軌道繞地球運行，周期為 12.0 小時。求衞星的軌道半徑。' + GZm,
  r'A satellite moves round the Earth in a circular orbit with a period of 12.0 hours. Find the orbital radius of the satellite. ' + GEm,
  ans(r'$\dfrac{GMm}{r^{2}}=mr\left(\dfrac{2\pi}{T}\right)^{2}\Rightarrow r^{3}=\dfrac{GMT^{2}}{4\pi^{2}}$ \quad 1M', r'$T=12.0\times3600=%s$ s，$r^{3}=\dfrac{(6.67\times10^{-11})(5.97\times10^{24})(%s)^{2}}{4\pi^{2}}$ \quad 1M' % (sci(Ts9), sci(Ts9)), r'$r=%s$ m \quad 1A' % sci(rs9)),
  ans(r'$\dfrac{GMm}{r^{2}}=mr\left(\dfrac{2\pi}{T}\right)^{2}\Rightarrow r^{3}=\dfrac{GMT^{2}}{4\pi^{2}}$ \quad 1M', r'$T=12.0\times3600=%s$ s, $r^{3}=\dfrac{(6.67\times10^{-11})(5.97\times10^{24})(%s)^{2}}{4\pi^{2}}$ \quad 1M' % (sci(Ts9), sci(Ts9)), r'$r=%s$ m \quad 1A' % sci(rs9)))

# S10 中：由周期求高度
Ts10 = 3.00 * HR
rs10 = (GM * Ts10 ** 2 / (4 * PI ** 2)) ** (1 / 3)
hs10 = rs10 - RE
s(2, 3, 4, r'一顆通訊衞星以圓形軌道繞地球運行，周期為 3.00 小時。求衞星離地面的高度。' + GZ,
  r'A communication satellite moves round the Earth in a circular orbit with a period of 3.00 hours. Find the height of the satellite above the Earth’s surface. ' + GEN,
  ans(r'$r^{3}=\dfrac{GMT^{2}}{4\pi^{2}}=\dfrac{(6.67\times10^{-11})(5.97\times10^{24})(10800)^{2}}{4\pi^{2}}$ \quad 1M', r'$r=%s$ m \quad 1A' % sci(rs10), r'$h=r-R=%s$ m \quad 1A' % sci(hs10)),
  ans(r'$r^{3}=\dfrac{GMT^{2}}{4\pi^{2}}=\dfrac{(6.67\times10^{-11})(5.97\times10^{24})(10800)^{2}}{4\pi^{2}}$ \quad 1M', r'$r=%s$ m \quad 1A' % sci(rs10), r'$h=r-R=%s$ m \quad 1A' % sci(hs10)))

# S11 中：由 r 及 T 求行星質量
rs11, Ts11d = 6.70e8, 3.55
Ts11 = Ts11d * DAY
Ms11 = 4 * PI ** 2 * rs11 ** 3 / (G * Ts11 ** 2)
s(2, 3, 4, r'行星 K 的一顆天然衞星以半徑 $6.70\times10^{8}$ m 的圓形軌道繞 K 運行，周期為 3.55 日。求 K 的質量。' + GZ0,
  r'A natural moon of planet K moves round K in a circular orbit of radius $6.70\times10^{8}$ m with a period of 3.55 days. Find the mass of K. ' + GE0,
  ans(r'$T=3.55\times86400=%s$ s \quad 1A' % sci(Ts11), r'$M=\dfrac{4\pi^{2}r^{3}}{GT^{2}}=\dfrac{4\pi^{2}(6.70\times10^{8})^{3}}{(6.67\times10^{-11})(%s)^{2}}$ \quad 1M' % sci(Ts11), r'$=%s$ kg \quad 1A' % sci(Ms11)),
  ans(r'$T=3.55\times86400=%s$ s \quad 1A' % sci(Ts11), r'$M=\dfrac{4\pi^{2}r^{3}}{GT^{2}}=\dfrac{4\pi^{2}(6.70\times10^{8})^{3}}{(6.67\times10^{-11})(%s)^{2}}$ \quad 1M' % sci(Ts11), r'$=%s$ kg \quad 1A' % sci(Ms11)))

# S12 中：衞星動能
ms12, rs12 = 2.30e3, 1.20e7
Ks12 = GM * ms12 / (2 * rs12)
s(2, 2, 3, r'一顆質量為 $2.30\times10^{3}$ kg 的衞星以半徑 $1.20\times10^{7}$ m 的圓形軌道繞地球運行。求衞星的動能。' + GZm,
  r'A satellite of mass $2.30\times10^{3}$ kg moves round the Earth in a circular orbit of radius $1.20\times10^{7}$ m. Find the kinetic energy of the satellite. ' + GEm,
  ans(r'$mv^{2}=\dfrac{GMm}{r}$，$\text{KE}=\dfrac{1}{2}mv^{2}=\dfrac{GMm}{2r}=\dfrac{(6.67\times10^{-11})(5.97\times10^{24})(2.30\times10^{3})}{2(1.20\times10^{7})}$ \quad 1M', r'$=%s$ J \quad 1A' % sci(Ks12)),
  ans(r'$mv^{2}=\dfrac{GMm}{r}$, $\text{KE}=\dfrac{1}{2}mv^{2}=\dfrac{GMm}{2r}=\dfrac{(6.67\times10^{-11})(5.97\times10^{24})(2.30\times10^{3})}{2(1.20\times10^{7})}$ \quad 1M', r'$=%s$ J \quad 1A' % sci(Ks12)))

# S13 中：向心加速度
hs13 = 1.50e6
rs13 = RE + hs13
as13 = GM / rs13 ** 2
s(2, 2, 3, r'一顆衞星在離地面 $1.50\times10^{6}$ m 的高度繞地球作圓周運動。求衞星的向心加速度。' + GZ,
  r'A satellite moves round the Earth in a circular orbit at a height of $1.50\times10^{6}$ m above the surface. Find the centripetal acceleration of the satellite. ' + GEN,
  ans(r'向心加速度 $=$ 該處的引力場強度：$a=\dfrac{GM}{r^{2}}=\dfrac{(6.67\times10^{-11})(5.97\times10^{24})}{(7.87\times10^{6})^{2}}$ \quad 1M', r'$=%s$ m s$^{-2}$ \quad 1A' % sf(as13)),
  ans(r'Centripetal acceleration $=$ gravitational field strength there: $a=\dfrac{GM}{r^{2}}=\dfrac{(6.67\times10^{-11})(5.97\times10^{24})}{(7.87\times10^{6})^{2}}$ \quad 1M', r'$=%s$ m s$^{-2}$ \quad 1A' % sf(as13)))

# S14 中：v = sqrt(gR)
gs14, Rs14 = 0.620, 4.70e5
vs14 = math.sqrt(gs14 * Rs14)
s(2, 2, 3, r'某矮行星表面的重力加速度為 0.620 m s$^{-2}$，半徑為 $4.70\times10^{5}$ m。一部探測器在它的表面附近作圓周運動（軌道半徑可視為矮行星的半徑）。求探測器的速率。',
  r'The acceleration due to gravity on the surface of a dwarf planet is 0.620 m s$^{-2}$ and its radius is $4.70\times10^{5}$ m. A probe moves in a circular orbit just above its surface (the orbital radius may be taken as the radius of the dwarf planet). Find the speed of the probe.',
  ans(r'向心加速度 $=g$：$\dfrac{v^{2}}{R}=g$，$v=\sqrt{gR}=\sqrt{0.620\times4.70\times10^{5}}$ \quad 1M', r'$=%s$ m s$^{-1}$ \quad 1A' % sf(vs14)),
  ans(r'Centripetal acceleration $=g$: $\dfrac{v^{2}}{R}=g$, $v=\sqrt{gR}=\sqrt{0.620\times4.70\times10^{5}}$ \quad 1M', r'$=%s$ m s$^{-1}$ \quad 1A' % sf(vs14)))

# S15 中：每日圈數
hs15 = 8.00e5
rs15 = RE + hs15
Ts15 = 2 * PI * math.sqrt(rs15 ** 3 / GM)
s(2, 3, 4, r'一顆氣象衞星在離地面 $8.00\times10^{5}$ m 的高度繞地球作圓周運動。求它在 24 小時內繞地球多少圈。' + GZ,
  r'A weather satellite moves round the Earth in a circular orbit at a height of $8.00\times10^{5}$ m above the surface. Find how many revolutions it makes in 24 hours. ' + GEN,
  ans(r'$r=7.17\times10^{6}$ m，$T=2\pi\sqrt{\dfrac{r^{3}}{GM}}$ \quad 1M', r'$=%s$ s \quad 1A' % sf(Ts15), r'圈數 $=\dfrac{24\times3600}{%s}=%s$ \quad 1A' % (sf(Ts15), sf(DAY / Ts15))),
  ans(r'$r=7.17\times10^{6}$ m, $T=2\pi\sqrt{\dfrac{r^{3}}{GM}}$ \quad 1M', r'$=%s$ s \quad 1A' % sf(Ts15), r'Number of revolutions $=\dfrac{24\times3600}{%s}=%s$ \quad 1A' % (sf(Ts15), sf(DAY / Ts15))))

# S16 中：角速度
rs16 = 1.60e7
ws16 = math.sqrt(GM / rs16 ** 3)
s(2, 2, 3, r'一顆衞星以半徑 $1.60\times10^{7}$ m 的圓形軌道繞地球運行。求衞星的角速度。' + GZm,
  r'A satellite moves round the Earth in a circular orbit of radius $1.60\times10^{7}$ m. Find the angular velocity of the satellite. ' + GEm,
  ans(r'$\dfrac{GMm}{r^{2}}=mr\omega^{2}\Rightarrow\omega=\sqrt{\dfrac{GM}{r^{3}}}=\sqrt{\dfrac{(6.67\times10^{-11})(5.97\times10^{24})}{(1.60\times10^{7})^{3}}}$ \quad 1M', r'$=%s$ rad s$^{-1}$ \quad 1A' % sci(ws16)),
  ans(r'$\dfrac{GMm}{r^{2}}=mr\omega^{2}\Rightarrow\omega=\sqrt{\dfrac{GM}{r^{3}}}=\sqrt{\dfrac{(6.67\times10^{-11})(5.97\times10^{24})}{(1.60\times10^{7})^{3}}}$ \quad 1M', r'$=%s$ rad s$^{-1}$ \quad 1A' % sci(ws16)))

# S17 難：由貼地軌道周期求密度
Ts17 = 1.40 * HR
rho17 = 3 * PI / (G * Ts17 ** 2)
s(3, 3, 5, r'一部探測器在某小行星表面附近作圓周運動（軌道半徑可視為小行星的半徑），周期為 1.40 小時。小行星可視為均勻球體。求它的平均密度。（球體體積 $=\dfrac{4}{3}\pi R^{3}$，$R$ 為半徑）' + GZ0,
  r'A probe moves in a circular orbit just above the surface of an asteroid (the orbital radius may be taken as the radius of the asteroid), with a period of 1.40 hours. The asteroid may be regarded as a uniform sphere. Find its average density. (Volume of a sphere $=\dfrac{4}{3}\pi R^{3}$, where $R$ is the radius.) ' + GE0,
  ans(r'$\dfrac{GMm}{R^{2}}=mR\dfrac{4\pi^{2}}{T^{2}}\Rightarrow M=\dfrac{4\pi^{2}R^{3}}{GT^{2}}$ \quad 1M', r'$\rho=\dfrac{M}{\frac{4}{3}\pi R^{3}}=\dfrac{3\pi}{GT^{2}}$ \quad 1M', r'$=\dfrac{3\pi}{(6.67\times10^{-11})(1.40\times3600)^{2}}=%s$ kg m$^{-3}$ \quad 1A' % sci(rho17)),
  ans(r'$\dfrac{GMm}{R^{2}}=mR\dfrac{4\pi^{2}}{T^{2}}\Rightarrow M=\dfrac{4\pi^{2}R^{3}}{GT^{2}}$ \quad 1M', r'$\rho=\dfrac{M}{\frac{4}{3}\pi R^{3}}=\dfrac{3\pi}{GT^{2}}$ \quad 1M', r'$=\dfrac{3\pi}{(6.67\times10^{-11})(1.40\times3600)^{2}}=%s$ kg m$^{-3}$ \quad 1A' % sci(rho17)))

# S18 難：由 v 及 T 求天體質量
vs18, Ts18h = 2.10e3, 3.20
Ts18 = Ts18h * HR
rs18 = vs18 * Ts18 / (2 * PI)
Ms18 = vs18 ** 2 * rs18 / G
s(3, 3, 5, r'一部探測器繞某行星作圓周運動，速率為 $2.10\times10^{3}$ m s$^{-1}$，周期為 3.20 小時。求該行星的質量。' + GZ0,
  r'A probe moves round a planet in a circular orbit with speed $2.10\times10^{3}$ m s$^{-1}$ and period 3.20 hours. Find the mass of the planet. ' + GE0,
  ans(r'$r=\dfrac{vT}{2\pi}=\dfrac{(2.10\times10^{3})(3.20\times3600)}{2\pi}=%s$ m \quad 1M+1A' % sci(rs18), r'$M=\dfrac{v^{2}r}{G}=%s$ kg \quad 1A' % sci(Ms18)),
  ans(r'$r=\dfrac{vT}{2\pi}=\dfrac{(2.10\times10^{3})(3.20\times3600)}{2\pi}=%s$ m \quad 1M+1A' % sci(rs18), r'$M=\dfrac{v^{2}r}{G}=%s$ kg \quad 1A' % sci(Ms18)))

# S19 難：由 v 求 r，再求 T
Ms19, vs19 = 4.87e24, 6.50e3
rs19 = G * Ms19 / vs19 ** 2
Ts19 = 2 * PI * rs19 / vs19
s(3, 3, 5, r'行星 V 的質量為 $4.87\times10^{24}$ kg。一部探測器以 $6.50\times10^{3}$ m s$^{-1}$ 的速率繞 V 作圓周運動。求探測器的周期，答案以分鐘表示。' + GZ0,
  r'The mass of planet V is $4.87\times10^{24}$ kg. A probe moves round V in a circular orbit at $6.50\times10^{3}$ m s$^{-1}$. Find the period of the probe in minutes. ' + GE0,
  ans(r'$r=\dfrac{GM}{v^{2}}=\dfrac{(6.67\times10^{-11})(4.87\times10^{24})}{(6.50\times10^{3})^{2}}=%s$ m \quad 1M+1A' % sci(rs19), r'$T=\dfrac{2\pi r}{v}=%s$ s $=%s$ 分鐘 \quad 1A' % (sf(Ts19), sf(Ts19 / 60))),
  ans(r'$r=\dfrac{GM}{v^{2}}=\dfrac{(6.67\times10^{-11})(4.87\times10^{24})}{(6.50\times10^{3})^{2}}=%s$ m \quad 1M+1A' % sci(rs19), r'$T=\dfrac{2\pi r}{v}=%s$ s $=%s$ min \quad 1A' % (sf(Ts19), sf(Ts19 / 60))))

# S20 難：不同行星的貼地衞星周期
TE20 = 84.5
k20 = math.sqrt(1.5 ** 3 / 3)
s(3, 3, 5, r'貼着地球表面運行的衞星的周期約為 84.5 分鐘（不計空氣阻力）。行星 X 的質量是地球的 3 倍，半徑是地球的 1.5 倍。求貼着 X 表面運行的衞星的周期。',
  r'The period of a satellite skimming the Earth’s surface is about 84.5 minutes (ignoring air resistance). The mass of planet X is 3 times that of the Earth, and its radius is 1.5 times that of the Earth. Find the period of a satellite skimming the surface of X.',
  ans(r'$T=2\pi\sqrt{\dfrac{R^{3}}{GM}}\propto\sqrt{\dfrac{R^{3}}{M}}$ \quad 1M', r'$\dfrac{T_X}{T_E}=\sqrt{\dfrac{1.5^{3}}{3}}=%s$ \quad 1M' % sf(k20, 4), r'$T_X=84.5\times%s=%s$ 分鐘 \quad 1A' % (sf(k20, 4), sf(TE20 * k20))),
  ans(r'$T=2\pi\sqrt{\dfrac{R^{3}}{GM}}\propto\sqrt{\dfrac{R^{3}}{M}}$ \quad 1M', r'$\dfrac{T_X}{T_E}=\sqrt{\dfrac{1.5^{3}}{3}}=%s$ \quad 1M' % sf(k20, 4), r'$T_X=84.5\times%s=%s$ min \quad 1A' % (sf(k20, 4), sf(TE20 * k20))))


# =====================================================================
#                              SQ 結構題（30 題）
# =====================================================================
def C(zh, en):
    return {'cap_zh': zh, 'cap_en': en}


F1 = C('圖 1', 'Figure 1')

# SQ1 易：地球觀測衞星（高度 7.00e5 m）
h = 7.00e5; r = RE + h; v = math.sqrt(GM / r); T = 2 * PI * r / v
sq(1, r'圖 1 顯示一顆地球觀測衞星 S 在離地面 $7.00\times10^{5}$ m 的高度繞地球作圓周運動。' + GZ,
   r'Figure 1 shows an Earth-observation satellite S moving round the Earth in a circular orbit at a height of $7.00\times10^{5}$ m above the surface. ' + GEN,
   [P(1, 2, r'求 S 的軌道半徑。', r'Find the orbital radius of S.',
      r'$r=6.37\times10^{6}+7.00\times10^{5}=%s$ m \quad 1A' % sci(r), r'$r=6.37\times10^{6}+7.00\times10^{5}=%s$ m \quad 1A' % sci(r), '1A'),
    P(2, 3, r'求 S 的速率。', r'Find the speed of S.',
      r'$v=\sqrt{\dfrac{GM}{r}}=\sqrt{\dfrac{(6.67\times10^{-11})(5.97\times10^{24})}{%s}}$ \quad 1M\\ $=%s$ m s$^{-1}$ \quad 1A' % (sci(r), sci(v)),
      r'$v=\sqrt{\dfrac{GM}{r}}=\sqrt{\dfrac{(6.67\times10^{-11})(5.97\times10^{24})}{%s}}$ \quad 1M\\ $=%s$ m s$^{-1}$ \quad 1A' % (sci(r), sci(v)), '1M+1A'),
    P(2, 3, r'求 S 的周期，答案以分鐘表示。', r'Find the period of S in minutes.',
      r'$T=\dfrac{2\pi r}{v}=\dfrac{2\pi(%s)}{%s}$ \quad 1M\\ $=%s$ s $=%s$ 分鐘 \quad 1A' % (sci(r), sci(v), sf(T), sf(T / 60)),
      r'$T=\dfrac{2\pi r}{v}=\dfrac{2\pi(%s)}{%s}$ \quad 1M\\ $=%s$ s $=%s$ min \quad 1A' % (sci(r), sci(v), sf(T), sf(T / 60)), '1M+1A')],
   **figs(orbit_fig, h=r'$7.00\times10^{5}$ m', R=r'$R$'), **F1)

# SQ2 易：推導與解釋
r = 1.30e7; v = math.sqrt(GM / r)
sq(1, r'一顆質量為 $m$ 的衞星以速率 $v$ 在半徑 $r$ 的圓形軌道上繞地球運行。地球質量為 $M$，$G$ 為萬有引力常數。',
   r'A satellite of mass $m$ moves round the Earth at speed $v$ in a circular orbit of radius $r$. The mass of the Earth is $M$ and $G$ is the universal gravitational constant.',
   [P(1, 2, r'甚麼力提供衞星所需的向心力？', r'What force provides the centripetal force required by the satellite?',
      r'地球對衞星的引力 \quad 1', r'The gravitational force of the Earth on the satellite \quad 1', '1'),
    P(2, 3, r'證明 $v=\sqrt{\dfrac{GM}{r}}$。', r'Show that $v=\sqrt{\dfrac{GM}{r}}$.',
      r'$\dfrac{GMm}{r^{2}}=\dfrac{mv^{2}}{r}$ \quad 1\\ $v^{2}=\dfrac{GM}{r}$，$v=\sqrt{\dfrac{GM}{r}}$ \quad 1',
      r'$\dfrac{GMm}{r^{2}}=\dfrac{mv^{2}}{r}$ \quad 1\\ $v^{2}=\dfrac{GM}{r}$, $v=\sqrt{\dfrac{GM}{r}}$ \quad 1', '1+1'),
    P(1, 2, r'另一顆質量為 $3m$ 的衞星在同一軌道上運行。它的速率是否較大？解釋你的答案。', r'Another satellite of mass $3m$ moves in the same orbit. Is its speed larger? Explain your answer.',
      r'不是，速率相同，因為 $v=\sqrt{\dfrac{GM}{r}}$ 與衞星的質量無關（$m$ 在推導中消去）。 \quad 1',
      r'No, the speed is the same, because $v=\sqrt{\dfrac{GM}{r}}$ does not depend on the mass of the satellite ($m$ cancels in the derivation). \quad 1', '1'),
    P(2, 3, r'若 $r=1.30\times10^{7}$ m，求 $v$。' + GZm, r'If $r=1.30\times10^{7}$ m, find $v$. ' + GEm,
      r'$v=\sqrt{\dfrac{(6.67\times10^{-11})(5.97\times10^{24})}{1.30\times10^{7}}}$ \quad 1M\\ $=%s$ m s$^{-1}$ \quad 1A' % sci(v),
      r'$v=\sqrt{\dfrac{(6.67\times10^{-11})(5.97\times10^{24})}{1.30\times10^{7}}}$ \quad 1M\\ $=%s$ m s$^{-1}$ \quad 1A' % sci(v), '1M+1A')])

# SQ3 中：三顆衞星的數據表
rX, rY, rZ = 7.00e6, 1.40e7, 2.80e7
vX = math.sqrt(GM / rX)
vY, vZ = vX / math.sqrt(2), vX / 2
TZ = 2 * PI * rZ / vZ
sq(2, r'表 1 列出三顆繞地球作圓周運動的衞星 X、Y 和 Z 的軌道半徑。' + GZm,
   r'Table 1 shows the orbital radii of three satellites X, Y and Z moving round the Earth in circular orbits. ' + GEm,
   [P(2, 3, r'求 X 的速率。', r'Find the speed of X.',
      r'$v_X=\sqrt{\dfrac{GM}{r}}=\sqrt{\dfrac{(6.67\times10^{-11})(5.97\times10^{24})}{7.00\times10^{6}}}$ \quad 1M\\ $=%s$ m s$^{-1}$ \quad 1A' % sci(vX),
      r'$v_X=\sqrt{\dfrac{GM}{r}}=\sqrt{\dfrac{(6.67\times10^{-11})(5.97\times10^{24})}{7.00\times10^{6}}}$ \quad 1M\\ $=%s$ m s$^{-1}$ \quad 1A' % sci(vX), '1M+1A'),
    P(2, 3, r'不再代入 $G$ 和地球質量，利用比例求 Y 和 Z 的速率。', r'Without substituting $G$ and the mass of the Earth again, use proportion to find the speeds of Y and Z.',
      r'$v\propto\dfrac{1}{\sqrt{r}}$：$v_Y=\dfrac{v_X}{\sqrt{2}}=%s$ m s$^{-1}$ \quad 1\\ $v_Z=\dfrac{v_X}{\sqrt{4}}=%s$ m s$^{-1}$ \quad 1' % (sci(vY), sci(vZ)),
      r'$v\propto\dfrac{1}{\sqrt{r}}$: $v_Y=\dfrac{v_X}{\sqrt{2}}=%s$ m s$^{-1}$ \quad 1\\ $v_Z=\dfrac{v_X}{\sqrt{4}}=%s$ m s$^{-1}$ \quad 1' % (sci(vY), sci(vZ)), '1+1'),
    P(2, 3, r'求 Z 的周期，答案以小時表示。', r'Find the period of Z in hours.',
      r'$T_Z=\dfrac{2\pi r_Z}{v_Z}=\dfrac{2\pi(2.80\times10^{7})}{%s}$ \quad 1M\\ $=%s$ s $=%s$ 小時 \quad 1A' % (sci(vZ), sci(TZ), sf(TZ / HR)),
      r'$T_Z=\dfrac{2\pi r_Z}{v_Z}=\dfrac{2\pi(2.80\times10^{7})}{%s}$ \quad 1M\\ $=%s$ s $=%s$ h \quad 1A' % (sci(vZ), sci(TZ), sf(TZ / HR)), '1M+1A')],
   **tabs([[r'\textbf{衞星}', 'X', 'Y', 'Z'], [r'軌道半徑 / m', r'$7.00\times10^{6}$', r'$1.40\times10^{7}$', r'$2.80\times10^{7}$']],
          [[r'\textbf{Satellite}', 'X', 'Y', 'Z'], [r'orbital radius / m', r'$7.00\times10^{6}$', r'$1.40\times10^{7}$', r'$2.80\times10^{7}$']], '|c|c|c|c|'),
   cap_zh='表 1', cap_en='Table 1')

# SQ4 中：T^2 對 r^3 線圖（行星 Q 的天然衞星）
sq(2, r'圖 1 顯示行星 Q 的四顆天然衞星的周期平方 $T^{2}$ 與軌道半徑立方 $r^{3}$ 的關係。各衞星都以圓形軌道繞 Q 運行。' + GZ0,
   r'Figure 1 shows the square of the period $T^{2}$ against the cube of the orbital radius $r^{3}$ for four natural moons of planet Q. Each moon moves round Q in a circular orbit. ' + GE0,
   [P(2, 4, r'由牛頓萬有引力定律推導 $T^{2}=\dfrac{4\pi^{2}}{GM}r^{3}$，其中 $M$ 為 Q 的質量。', r'Using Newton’s law of gravitation, derive $T^{2}=\dfrac{4\pi^{2}}{GM}r^{3}$, where $M$ is the mass of Q.',
      r'$\dfrac{GMm}{r^{2}}=mr\omega^{2}=mr\left(\dfrac{2\pi}{T}\right)^{2}$ \quad 1\\ 整理得 $T^{2}=\dfrac{4\pi^{2}}{GM}r^{3}$ \quad 1',
      r'$\dfrac{GMm}{r^{2}}=mr\omega^{2}=mr\left(\dfrac{2\pi}{T}\right)^{2}$ \quad 1\\ Rearranging: $T^{2}=\dfrac{4\pi^{2}}{GM}r^{3}$ \quad 1', '1+1'),
    P(3, 4, r'由圖 1 求 Q 的質量。', r'Find the mass of Q from Figure 1.',
      r'斜率 $=\dfrac{18\times10^{9}}{6.0\times10^{25}}=3.0\times10^{-16}$ s$^{2}$ m$^{-3}$ \quad 1A\\ $\dfrac{4\pi^{2}}{GM}=3.0\times10^{-16}$ \quad 1M\\ $M=%s$ kg \quad 1A' % sci(M22),
      r'Slope $=\dfrac{18\times10^{9}}{6.0\times10^{25}}=3.0\times10^{-16}$ s$^{2}$ m$^{-3}$ \quad 1A\\ $\dfrac{4\pi^{2}}{GM}=3.0\times10^{-16}$ \quad 1M\\ $M=%s$ kg \quad 1A' % sci(M22), '1A+1M+1A'),
    P(1, 2, r'Q 的另一顆衞星周期為 $1.0\times10^{5}$ s。由圖 1 的關係求它的 $r^{3}$。', r'Another moon of Q has a period of $1.0\times10^{5}$ s. Use the relationship in Figure 1 to find its $r^{3}$.',
      r'$r^{3}=\dfrac{T^{2}}{\text{斜率}}=\dfrac{1.0\times10^{10}}{3.0\times10^{-16}}=%s$ m$^{3}$ \quad 1' % sci(1e10 / 3e-16, 2),
      r'$r^{3}=\dfrac{T^{2}}{\text{slope}}=\dfrac{1.0\times10^{10}}{3.0\times10^{-16}}=%s$ m$^{3}$ \quad 1' % sci(1e10 / 3e-16, 2), '1')],
   fig_zh=fig22('zh'), fig_en=fig22('en'), **F1)

# SQ5 難：探測器繞行星 X
r5, T5h, R5 = 4.20e6, 2.50, 3.40e6
T5 = T5h * HR
M5 = 4 * PI ** 2 * r5 ** 3 / (G * T5 ** 2)
g5 = G * M5 / R5 ** 2
v5 = 2 * PI * r5 / T5
T5b = T5 * (R5 / r5) ** 1.5
sq(3, r'一部探測器以半徑 $4.20\times10^{6}$ m 的圓形軌道繞行星 X 運行，周期為 2.50 小時。X 的半徑為 $3.40\times10^{6}$ m。' + GZ0,
   r'A probe moves round planet X in a circular orbit of radius $4.20\times10^{6}$ m with a period of 2.50 hours. The radius of X is $3.40\times10^{6}$ m. ' + GE0,
   [P(2, 3, r'求 X 的質量。', r'Find the mass of X.',
      r'$M=\dfrac{4\pi^{2}r^{3}}{GT^{2}}=\dfrac{4\pi^{2}(4.20\times10^{6})^{3}}{(6.67\times10^{-11})(2.50\times3600)^{2}}$ \quad 1M\\ $=%s$ kg \quad 1A' % sci(M5),
      r'$M=\dfrac{4\pi^{2}r^{3}}{GT^{2}}=\dfrac{4\pi^{2}(4.20\times10^{6})^{3}}{(6.67\times10^{-11})(2.50\times3600)^{2}}$ \quad 1M\\ $=%s$ kg \quad 1A' % sci(M5), '1M+1A'),
    P(2, 3, r'求 X 表面的引力場強度。', r'Find the gravitational field strength on the surface of X.',
      r'$g=\dfrac{GM}{R^{2}}=\dfrac{(6.67\times10^{-11})(%s)}{(3.40\times10^{6})^{2}}$ \quad 1M\\ $=%s$ N kg$^{-1}$ \quad 1A' % (sci(M5), sf(g5)),
      r'$g=\dfrac{GM}{R^{2}}=\dfrac{(6.67\times10^{-11})(%s)}{(3.40\times10^{6})^{2}}$ \quad 1M\\ $=%s$ N kg$^{-1}$ \quad 1A' % (sci(M5), sf(g5)), '1M+1A'),
    P(2, 3, r'探測器其後降到貼近 X 表面的圓形軌道（軌道半徑可視為 X 的半徑）。不用 X 的質量，求探測器的新周期。', r'The probe later descends to a circular orbit just above the surface of X (the orbital radius may be taken as the radius of X). Without using the mass of X, find the new period of the probe.',
      r'$T^{2}\propto r^{3}$：$T_{\text{新}}=2.50\times\left(\dfrac{3.40}{4.20}\right)^{3/2}$ \quad 1M\\ $=%s$ 小時 \quad 1A' % sf(T5b / HR),
      r'$T^{2}\propto r^{3}$: $T_{\text{new}}=2.50\times\left(\dfrac{3.40}{4.20}\right)^{3/2}$ \quad 1M\\ $=%s$ h \quad 1A' % sf(T5b / HR), '1M+1A'),
    P(2, 3, r'探測器在新軌道上的速率較原來的大還是小？解釋你的答案。', r'Is the speed of the probe in the new orbit larger or smaller than before? Explain your answer.',
      r'較大。 \quad 1\\ $v=\sqrt{\dfrac{GM}{r}}$，$M$ 不變而 $r$ 減小，所以 $v$ 增加。 \quad 1',
      r'Larger. \quad 1\\ $v=\sqrt{\dfrac{GM}{r}}$; $M$ is unchanged and $r$ decreases, so $v$ increases. \quad 1', '1+1')])

# SQ6 中：空氣阻力令軌道降低
r6a, r6b = 6.90e6, 6.80e6
v6a, v6b = math.sqrt(GM / r6a), math.sqrt(GM / r6b)
T6a, T6b = 2 * PI * r6a / v6a, 2 * PI * r6b / v6b
sq(2, r'一顆低軌道衞星受稀薄空氣的阻力影響，軌道半徑在一年內由 $r_1=6.90\times10^{6}$ m 慢慢減小至 $r_2=6.80\times10^{6}$ m（圖 1）。衞星每一刻都可視為作勻速圓周運動。' + GZm,
   r'A low-orbit satellite is affected by the resistance of the thin air, and its orbital radius decreases slowly from $r_1=6.90\times10^{6}$ m to $r_2=6.80\times10^{6}$ m in one year (Figure 1). At each moment the satellite may be regarded as moving in uniform circular motion. ' + GEm,
   [P(2, 3, r'求衞星在兩條軌道上的速率。', r'Find the speeds of the satellite in the two orbits.',
      r'$v=\sqrt{\dfrac{GM}{r}}$ \quad 1M\\ $r=6.90\times10^{6}$ m：$%s$ m s$^{-1}$；$r=6.80\times10^{6}$ m：$%s$ m s$^{-1}$ \quad 1A' % (sci(v6a), sci(v6b)),
      r'$v=\sqrt{\dfrac{GM}{r}}$ \quad 1M\\ $r=6.90\times10^{6}$ m: $%s$ m s$^{-1}$; $r=6.80\times10^{6}$ m: $%s$ m s$^{-1}$ \quad 1A' % (sci(v6a), sci(v6b)), '1M+1A'),
    P(1, 2, r'一名學生說：「空氣阻力與運動方向相反，所以衞星的速率一定減小。」根據 (a) 的結果評論這說法。', r'A student says, “Air resistance acts opposite to the motion, so the speed of the satellite must decrease.” Comment on this statement using the result of (a).',
      r'說法錯誤：衞星降到較低軌道，由 $v=\sqrt{\dfrac{GM}{r}}$，$r$ 減小時速率反而增加。 \quad 1',
      r'The statement is wrong: the satellite drops to a lower orbit and, by $v=\sqrt{\dfrac{GM}{r}}$, its speed increases as $r$ decreases. \quad 1', '1'),
    P(2, 3, r'求衞星周期的改變，答案以秒表示。', r'Find the change in the period of the satellite, in seconds.',
      r'$T=\dfrac{2\pi r}{v}$：$T_1=%s$ s，$T_2=%s$ s \quad 1M\\ 周期減少了 $%s$ s \quad 1A' % (sf(T6a, 4), sf(T6b, 4), sf(T6a - T6b)),
      r'$T=\dfrac{2\pi r}{v}$: $T_1=%s$ s, $T_2=%s$ s \quad 1M\\ The period decreases by $%s$ s \quad 1A' % (sf(T6a, 4), sf(T6b, 4), sf(T6a - T6b)), '1M+1A')],
   **figs(two_orb, 1.75, 2.45, '', '', r'$r_2$', r'$r_1$', aa=150, ab=40), **F1)

# SQ7 易：加速度方向及計算
r = 1.20e7; a = GM / r ** 2; v = math.sqrt(GM / r)
sq(1, r'圖 1 顯示衞星 S 以恆定速率沿半徑 $1.20\times10^{7}$ m 的圓形軌道繞地球運行，$v$ 為 S 在圖示位置的速度。' + GZm,
   r'Figure 1 shows satellite S moving round the Earth at constant speed in a circular orbit of radius $1.20\times10^{7}$ m; $v$ is the velocity of S at the position shown. ' + GEm,
   [P(1, 2, r'寫出 S 在圖示位置時加速度的方向。', r'State the direction of the acceleration of S at the position shown.',
      r'指向地心（圓心）。 \quad 1', r'Towards the centre of the Earth (the centre of the circle). \quad 1', '1'),
    P(1, 2, r'S 的速率不變，為甚麼仍說它在加速？', r'The speed of S is constant. Why is it still said to be accelerating?',
      r'S 的速度方向不斷改變，所以速度在改變，即有加速度。 \quad 1', r'The direction of the velocity of S keeps changing, so the velocity changes, i.e. there is an acceleration. \quad 1', '1'),
    P(2, 3, r'求 S 的加速度的量值。', r'Find the magnitude of the acceleration of S.',
      r'$a=\dfrac{GM}{r^{2}}=\dfrac{(6.67\times10^{-11})(5.97\times10^{24})}{(1.20\times10^{7})^{2}}$ \quad 1M\\ $=%s$ m s$^{-2}$ \quad 1A' % sf(a),
      r'$a=\dfrac{GM}{r^{2}}=\dfrac{(6.67\times10^{-11})(5.97\times10^{24})}{(1.20\times10^{7})^{2}}$ \quad 1M\\ $=%s$ m s$^{-2}$ \quad 1A' % sf(a), '1M+1A'),
    P(2, 3, r'由此求 S 的速率。', r'Hence find the speed of S.',
      r'$a=\dfrac{v^{2}}{r}\Rightarrow v=\sqrt{ar}=\sqrt{%s\times1.20\times10^{7}}$ \quad 1M\\ $=%s$ m s$^{-1}$ \quad 1A' % (sf(a), sci(v)),
      r'$a=\dfrac{v^{2}}{r}\Rightarrow v=\sqrt{ar}=\sqrt{%s\times1.20\times10^{7}}$ \quad 1M\\ $=%s$ m s$^{-1}$ \quad 1A' % (sf(a), sci(v)), '1M+1A')],
   **figs(orbit_fig, ang=60, r='$r$'), **F1)

# SQ8 中：兩條軌道 2R 與 5R
rA8, rB8 = 2 * RE, 5 * RE
TA8 = 2 * PI * math.sqrt(rA8 ** 3 / GM)
kv8 = math.sqrt(5 / 2)
kT8 = 2.5 ** 1.5
sq(2, r'圖 1 顯示兩顆衞星 A 和 B 以圓形軌道繞地球運行，軌道半徑分別為 $2R$ 和 $5R$，其中 $R$ 為地球半徑。' + GZ,
   r'Figure 1 shows two satellites A and B moving round the Earth in circular orbits of radii $2R$ and $5R$ respectively, where $R$ is the radius of the Earth. ' + GEN,
   [P(2, 3, r'求 A 的速率與 B 的速率之比。', r'Find the ratio of the speed of A to the speed of B.',
      r'$v\propto\dfrac{1}{\sqrt{r}}$ \quad 1M\\ $\dfrac{v_A}{v_B}=\sqrt{\dfrac{5R}{2R}}=%s$ \quad 1A' % sf(kv8),
      r'$v\propto\dfrac{1}{\sqrt{r}}$ \quad 1M\\ $\dfrac{v_A}{v_B}=\sqrt{\dfrac{5R}{2R}}=%s$ \quad 1A' % sf(kv8), '1M+1A'),
    P(2, 3, r'求 A 的周期，答案以小時表示。', r'Find the period of A in hours.',
      r'$T_A=2\pi\sqrt{\dfrac{(2\times6.37\times10^{6})^{3}}{(6.67\times10^{-11})(5.97\times10^{24})}}$ \quad 1M\\ $=%s$ s $=%s$ 小時 \quad 1A' % (sci(TA8), sf(TA8 / HR)),
      r'$T_A=2\pi\sqrt{\dfrac{(2\times6.37\times10^{6})^{3}}{(6.67\times10^{-11})(5.97\times10^{24})}}$ \quad 1M\\ $=%s$ s $=%s$ h \quad 1A' % (sci(TA8), sf(TA8 / HR)), '1M+1A'),
    P(2, 3, r'由此求 B 的周期。', r'Hence find the period of B.',
      r'$\dfrac{T_B}{T_A}=\left(\dfrac{5}{2}\right)^{3/2}=%s$ \quad 1M\\ $T_B=%s$ 小時 \quad 1A' % (sf(kT8), sf(TA8 / HR * kT8)),
      r'$\dfrac{T_B}{T_A}=\left(\dfrac{5}{2}\right)^{3/2}=%s$ \quad 1M\\ $T_B=%s$ h \quad 1A' % (sf(kT8), sf(TA8 / HR * kT8)), '1M+1A')],
   **figs(two_orb, 1.5, 2.9, 'A', 'B', '$2R$', '$5R$', aa=55, ab=140), **F1)

# SQ9 中：動能
m9, r9a, r9b = 1500, 7.20e6, 2.40e7
K9a, K9b = GM * m9 / (2 * r9a), GM * m9 / (2 * r9b)
sq(2, r'一顆質量為 1500 kg 的衞星由半徑 $7.20\times10^{6}$ m 的圓形軌道轉移到半徑 $2.40\times10^{7}$ m 的圓形軌道。' + GZm,
   r'A satellite of mass 1500 kg is transferred from a circular orbit of radius $7.20\times10^{6}$ m to a circular orbit of radius $2.40\times10^{7}$ m. ' + GEm,
   [P(2, 3, r'證明衞星在半徑 $r$ 的圓形軌道上的動能為 $\dfrac{GMm}{2r}$，其中 $M$ 為地球質量，$m$ 為衞星質量。', r'Show that the kinetic energy of the satellite in a circular orbit of radius $r$ is $\dfrac{GMm}{2r}$, where $M$ is the mass of the Earth and $m$ is the mass of the satellite.',
      r'$\dfrac{GMm}{r^{2}}=\dfrac{mv^{2}}{r}\Rightarrow mv^{2}=\dfrac{GMm}{r}$ \quad 1\\ $\text{KE}=\dfrac{1}{2}mv^{2}=\dfrac{GMm}{2r}$ \quad 1',
      r'$\dfrac{GMm}{r^{2}}=\dfrac{mv^{2}}{r}\Rightarrow mv^{2}=\dfrac{GMm}{r}$ \quad 1\\ $\text{KE}=\dfrac{1}{2}mv^{2}=\dfrac{GMm}{2r}$ \quad 1', '1+1'),
    P(2, 3, r'求衞星動能的改變。', r'Find the change in the kinetic energy of the satellite.',
      r'$\text{KE}_1=%s$ J，$\text{KE}_2=%s$ J \quad 1M\\ 動能減少了 $%s$ J \quad 1A' % (sci(K9a), sci(K9b), sci(K9a - K9b)),
      r'$\text{KE}_1=%s$ J, $\text{KE}_2=%s$ J \quad 1M\\ The KE decreases by $%s$ J \quad 1A' % (sci(K9a), sci(K9b), sci(K9a - K9b)), '1M+1A'),
    P(1, 2, r'要把衞星送到較高的軌道，火箭引擎需要作功；但衞星的動能卻減少了。這是否違反能量守恆？簡單解釋。', r'Work must be done by the rocket engines to send the satellite to the higher orbit, yet its kinetic energy decreases. Does this violate the conservation of energy? Explain briefly.',
      r'不違反：引擎所作的功及減少了的動能都轉為衞星的（引力）勢能，衞星離地球越遠，勢能越大。 \quad 1',
      r'No: the work done by the engines and the KE lost are converted into the (gravitational) potential energy of the satellite, which increases as it moves further from the Earth. \quad 1', '1')])

# SQ10 難：貼地衞星 v = sqrt(gR)、T = 2π sqrt(R/g)
g10, R10 = 24.8, 6.99e7
v10 = math.sqrt(g10 * R10); T10 = 2 * PI * math.sqrt(R10 / g10)
sq(3, r'行星 J 表面的重力加速度為 24.8 m s$^{-2}$，半徑為 $6.99\times10^{7}$ m。假設 J 沒有大氣層，一部探測器可在 J 表面附近作圓周運動（軌道半徑可視為 J 的半徑 $R$）。',
   r'The acceleration due to gravity on the surface of planet J is 24.8 m s$^{-2}$ and its radius is $6.99\times10^{7}$ m. Assume that J has no atmosphere, so that a probe can move in a circular orbit just above its surface (the orbital radius may be taken as the radius $R$ of J).',
   [P(2, 3, r'證明探測器的速率為 $v=\sqrt{gR}$，其中 $g$ 為 J 表面的重力加速度。', r'Show that the speed of the probe is $v=\sqrt{gR}$, where $g$ is the acceleration due to gravity on the surface of J.',
      r'探測器的向心加速度等於該處的重力加速度：$\dfrac{v^{2}}{R}=g$ \quad 1\\ 所以 $v=\sqrt{gR}$ \quad 1',
      r'The centripetal acceleration of the probe equals the acceleration due to gravity there: $\dfrac{v^{2}}{R}=g$ \quad 1\\ so $v=\sqrt{gR}$ \quad 1', '1+1'),
    P(1, 2, r'求 $v$。', r'Find $v$.',
      r'$v=\sqrt{24.8\times6.99\times10^{7}}=%s$ m s$^{-1}$ \quad 1A' % sci(v10), r'$v=\sqrt{24.8\times6.99\times10^{7}}=%s$ m s$^{-1}$ \quad 1A' % sci(v10), '1A'),
    P(2, 3, r'求探測器的周期，答案以小時表示。', r'Find the period of the probe in hours.',
      r'$T=\dfrac{2\pi R}{v}=\dfrac{2\pi(6.99\times10^{7})}{%s}$ \quad 1M\\ $=%s$ s $=%s$ 小時 \quad 1A' % (sci(v10), sci(T10), sf(T10 / HR)),
      r'$T=\dfrac{2\pi R}{v}=\dfrac{2\pi(6.99\times10^{7})}{%s}$ \quad 1M\\ $=%s$ s $=%s$ h \quad 1A' % (sci(v10), sci(T10), sf(T10 / HR)), '1M+1A'),
    P(1, 2, r'實際上，人造衞星不會在地球表面附近運行。解釋原因。', r'In reality, artificial satellites do not orbit just above the Earth’s surface. Explain why.',
      r'地球有大氣層，空氣阻力很大，衞星會很快減速、燒毀或墜落（地面亦有高山建築物阻擋）。 \quad 1',
      r'The Earth has an atmosphere; the large air resistance would quickly slow the satellite down so that it burns up or falls (there are also mountains and buildings in the way). \quad 1', '1')])

# SQ11 中：v^2 對 1/r 線圖（行星 Y）
GM11 = 4.0e13
M11 = GM11 / G
pts11 = [(1.0, 4.3), (2.0, 7.8), (3.0, 12.2), (4.0, 15.9)]
fig11 = lambda L: grid_graph(L, r'$\frac{1}{r}$ / $10^{-7}$ m$^{-1}$', r'$v^{2}$ / $10^{6}$ m$^{2}$ s$^{-2}$', 5, 10, 1, 2, pts11, line=(0, 0, 4.5, 18.0))
r11 = 1 / 2.5e-7
v11 = math.sqrt(GM11 * 2.5e-7)
sq(2, r'科學家量度了多部繞行星 Y 作圓周運動的探測器的軌道半徑 $r$ 和速率 $v$，並畫出圖 1 中 $v^{2}$ 對 $\dfrac{1}{r}$ 的線圖。' + GZ0,
   r'Scientists measured the orbital radius $r$ and speed $v$ of several probes moving round planet Y in circular orbits, and plotted the graph of $v^{2}$ against $\dfrac{1}{r}$ in Figure 1. ' + GE0,
   [P(2, 3, r'解釋為何線圖是一條穿過原點的直線。', r'Explain why the graph is a straight line through the origin.',
      r'$\dfrac{GMm}{r^{2}}=\dfrac{mv^{2}}{r}\Rightarrow v^{2}=GM\times\dfrac{1}{r}$ \quad 1\\ $GM$ 是常數，所以 $v^{2}\propto\dfrac{1}{r}$，線圖是穿過原點的直線。 \quad 1',
      r'$\dfrac{GMm}{r^{2}}=\dfrac{mv^{2}}{r}\Rightarrow v^{2}=GM\times\dfrac{1}{r}$ \quad 1\\ $GM$ is a constant, so $v^{2}\propto\dfrac{1}{r}$ and the graph is a straight line through the origin. \quad 1', '1+1'),
    P(2, 3, r'由線圖的斜率求 Y 的質量。', r'Find the mass of Y from the slope of the graph.',
      r'斜率 $=\dfrac{18\times10^{6}}{4.5\times10^{-7}}=4.0\times10^{13}$ m$^{3}$ s$^{-2}$ $=GM$ \quad 1M\\ $M=\dfrac{4.0\times10^{13}}{6.67\times10^{-11}}=%s$ kg \quad 1A' % sci(M11),
      r'Slope $=\dfrac{18\times10^{6}}{4.5\times10^{-7}}=4.0\times10^{13}$ m$^{3}$ s$^{-2}$ $=GM$ \quad 1M\\ $M=\dfrac{4.0\times10^{13}}{6.67\times10^{-11}}=%s$ kg \quad 1A' % sci(M11), '1M+1A'),
    P(2, 3, r'另一部探測器的軌道半徑為 $4.0\times10^{6}$ m。利用線圖求它的速率。', r'Another probe has an orbital radius of $4.0\times10^{6}$ m. Use the graph to find its speed.',
      r'$\dfrac{1}{r}=2.5\times10^{-7}$ m$^{-1}$，由線圖 $v^{2}=10\times10^{6}$ m$^{2}$ s$^{-2}$ \quad 1M\\ $v=%s$ m s$^{-1}$ \quad 1A' % sci(v11),
      r'$\dfrac{1}{r}=2.5\times10^{-7}$ m$^{-1}$; from the graph $v^{2}=10\times10^{6}$ m$^{2}$ s$^{-2}$ \quad 1M\\ $v=%s$ m s$^{-1}$ \quad 1A' % sci(v11), '1M+1A')],
   fig_zh=fig11('zh'), fig_en=fig11('en'), **F1)

# SQ12 易：衞星為何不掉下來
r = 2.00e7; v = math.sqrt(GM / r); T = 2 * PI * r / v
sq(1, r'圖 1 顯示一顆導航衞星以半徑 $r=2.00\times10^{7}$ m 的圓形軌道繞地球運行。' + GZm,
   r'Figure 1 shows a navigation satellite moving round the Earth in a circular orbit of radius $r=2.00\times10^{7}$ m. ' + GEm,
   [P(1, 2, r'一名學生問：「衞星受地球引力作用，為甚麼不會掉到地面？」試解答。', r'A student asks, “The satellite is pulled by the Earth’s gravity. Why does it not fall to the ground?” Answer the question.',
      r'引力全部用作提供向心力，只改變衞星速度的方向；衞星有足夠的切向速率，所以沿圓形軌道運行而不會撞向地面。 \quad 1',
      r'The gravitational force is used entirely as the centripetal force and only changes the direction of the velocity; the satellite has a large enough tangential speed, so it keeps moving in the circular orbit instead of hitting the ground. \quad 1', '1'),
    P(2, 3, r'求衞星的速率。', r'Find the speed of the satellite.',
      r'$v=\sqrt{\dfrac{GM}{r}}=\sqrt{\dfrac{(6.67\times10^{-11})(5.97\times10^{24})}{2.00\times10^{7}}}$ \quad 1M\\ $=%s$ m s$^{-1}$ \quad 1A' % sci(v),
      r'$v=\sqrt{\dfrac{GM}{r}}=\sqrt{\dfrac{(6.67\times10^{-11})(5.97\times10^{24})}{2.00\times10^{7}}}$ \quad 1M\\ $=%s$ m s$^{-1}$ \quad 1A' % sci(v), '1M+1A'),
    P(2, 3, r'求衞星的周期，答案以小時表示。', r'Find the period of the satellite in hours.',
      r'$T=\dfrac{2\pi r}{v}=\dfrac{2\pi(2.00\times10^{7})}{%s}$ \quad 1M\\ $=%s$ s $=%s$ 小時 \quad 1A' % (sci(v), sci(T), sf(T / HR)),
      r'$T=\dfrac{2\pi r}{v}=\dfrac{2\pi(2.00\times10^{7})}{%s}$ \quad 1M\\ $=%s$ s $=%s$ h \quad 1A' % (sci(v), sci(T), sf(T / HR)), '1M+1A')],
   **figs(orbit_fig, ang=35, r=r'$r$', v=True), **F1)

# SQ13 易：氣象衞星（高度 1.45e6 m）
h = 1.45e6; r = RE + h; T = 2 * PI * math.sqrt(r ** 3 / GM); n = DAY / T
sq(1, r'圖 1 顯示一顆氣象衞星在離地面 $1.45\times10^{6}$ m 的高度繞地球作圓周運動。' + GZ,
   r'Figure 1 shows a weather satellite moving round the Earth in a circular orbit at a height of $1.45\times10^{6}$ m above the surface. ' + GEN,
   [P(1, 2, r'求衞星的軌道半徑。', r'Find the orbital radius of the satellite.',
      r'$r=6.37\times10^{6}+1.45\times10^{6}=%s$ m \quad 1A' % sci(r), r'$r=6.37\times10^{6}+1.45\times10^{6}=%s$ m \quad 1A' % sci(r), '1A'),
    P(2, 3, r'求衞星的周期。', r'Find the period of the satellite.',
      r'$T=2\pi\sqrt{\dfrac{r^{3}}{GM}}=2\pi\sqrt{\dfrac{(%s)^{3}}{(6.67\times10^{-11})(5.97\times10^{24})}}$ \quad 1M\\ $=%s$ s \quad 1A' % (sci(r), sf(T)),
      r'$T=2\pi\sqrt{\dfrac{r^{3}}{GM}}=2\pi\sqrt{\dfrac{(%s)^{3}}{(6.67\times10^{-11})(5.97\times10^{24})}}$ \quad 1M\\ $=%s$ s \quad 1A' % (sci(r), sf(T)), '1M+1A'),
    P(1, 2, r'衞星在 24 小時內繞地球多少圈？', r'How many revolutions round the Earth does the satellite make in 24 hours?',
      r'$\dfrac{86400}{%s}=%s$ 圈 \quad 1' % (sf(T), sf(n)), r'$\dfrac{86400}{%s}=%s$ revolutions \quad 1' % (sf(T), sf(n)), '1'),
    P(1, 2, r'若把衞星放在較高的圓形軌道上，它在 24 小時內繞地球的圈數會增加還是減少？', r'If the satellite were placed in a higher circular orbit, would the number of revolutions in 24 hours increase or decrease?',
      r'減少，因為 $T^{2}\propto r^{3}$，軌道越高周期越長。 \quad 1', r'Decrease, because $T^{2}\propto r^{3}$: the higher the orbit, the longer the period. \quad 1', '1')],
   **figs(orbit_fig, h=r'$1.45\times10^{6}$ m', v=False, slab='S'), **F1)

# SQ14 難：最短周期
Tmin = 2 * PI * math.sqrt(RE ** 3 / GM)
r14b = (GM * (90 * 60) ** 2 / (4 * PI ** 2)) ** (1 / 3)
sq(3, r'一名學生聲稱：「只要衞星飛得夠低，它繞地球一圈只需 60 分鐘。」' + GZ,
   r'A student claims, “If a satellite flies low enough, it takes only 60 minutes to go round the Earth once.” ' + GEN,
   [P(2, 3, r'求一顆貼着地球表面運行的衞星的周期（不計空氣阻力），答案以分鐘表示。', r'Find the period, in minutes, of a satellite skimming the Earth’s surface (ignore air resistance).',
      r'$T=2\pi\sqrt{\dfrac{R^{3}}{GM}}=2\pi\sqrt{\dfrac{(6.37\times10^{6})^{3}}{(6.67\times10^{-11})(5.97\times10^{24})}}$ \quad 1M\\ $=%s$ s $=%s$ 分鐘 \quad 1A' % (sf(Tmin), sf(Tmin / 60)),
      r'$T=2\pi\sqrt{\dfrac{R^{3}}{GM}}=2\pi\sqrt{\dfrac{(6.37\times10^{6})^{3}}{(6.67\times10^{-11})(5.97\times10^{24})}}$ \quad 1M\\ $=%s$ s $=%s$ min \quad 1A' % (sf(Tmin), sf(Tmin / 60)), '1M+1A'),
    P(2, 3, r'解釋為何這學生的說法不正確。', r'Explain why the student’s claim is incorrect.',
      r'軌道半徑越小，周期越短（$T^{2}\propto r^{3}$），但軌道半徑不能小於地球半徑。 \quad 1\\ 所以繞地球的衞星周期最少約為 %s 分鐘，不可能是 60 分鐘。 \quad 1' % sf(Tmin / 60),
      r'The smaller the orbital radius, the shorter the period ($T^{2}\propto r^{3}$), but the orbital radius cannot be smaller than the Earth’s radius. \quad 1\\ So the period of a satellite round the Earth is at least about %s min; it cannot be 60 min. \quad 1' % sf(Tmin / 60), '1+1'),
    P(2, 3, r'一顆衞星的周期為 90.0 分鐘。求它離地面的高度。', r'A satellite has a period of 90.0 minutes. Find its height above the Earth’s surface.',
      r'$r^{3}=\dfrac{GMT^{2}}{4\pi^{2}}$，$T=5400$ s，$r=%s$ m \quad 1M\\ $h=r-R=%s$ m \quad 1A' % (sci(r14b), sci(r14b - RE)),
      r'$r^{3}=\dfrac{GMT^{2}}{4\pi^{2}}$, $T=5400$ s, $r=%s$ m \quad 1M\\ $h=r-R=%s$ m \quad 1A' % (sci(r14b), sci(r14b - RE)), '1M+1A')])

# SQ15 中：兩顆天然衞星（表）
rA15, TA15d, TB15d = 2.10e8, 1.30, 5.20
rB15 = rA15 * (TB15d / TA15d) ** (2 / 3)
M15 = 4 * PI ** 2 * rA15 ** 3 / (G * (TA15d * DAY) ** 2)
kv15 = math.sqrt(rB15 / rA15)
sq(2, r'表 1 列出行星 N 的兩顆天然衞星 A 和 B 的數據。兩者都以圓形軌道繞 N 運行。' + GZ0,
   r'Table 1 shows data for two natural moons A and B of planet N. Both move round N in circular orbits. ' + GE0,
   [P(2, 3, r'利用 $T^{2}\propto r^{3}$ 求 B 的軌道半徑。', r'Use $T^{2}\propto r^{3}$ to find the orbital radius of B.',
      r'$\dfrac{r_B}{r_A}=\left(\dfrac{5.20}{1.30}\right)^{2/3}=4^{2/3}=%s$ \quad 1M\\ $r_B=%s$ m \quad 1A' % (sf(4 ** (2 / 3)), sci(rB15)),
      r'$\dfrac{r_B}{r_A}=\left(\dfrac{5.20}{1.30}\right)^{2/3}=4^{2/3}=%s$ \quad 1M\\ $r_B=%s$ m \quad 1A' % (sf(4 ** (2 / 3)), sci(rB15)), '1M+1A'),
    P(2, 3, r'利用 A 的數據求 N 的質量。', r'Use the data of A to find the mass of N.',
      r'$M=\dfrac{4\pi^{2}r^{3}}{GT^{2}}=\dfrac{4\pi^{2}(2.10\times10^{8})^{3}}{(6.67\times10^{-11})(1.30\times86400)^{2}}$ \quad 1M\\ $=%s$ kg \quad 1A' % sci(M15),
      r'$M=\dfrac{4\pi^{2}r^{3}}{GT^{2}}=\dfrac{4\pi^{2}(2.10\times10^{8})^{3}}{(6.67\times10^{-11})(1.30\times86400)^{2}}$ \quad 1M\\ $=%s$ kg \quad 1A' % sci(M15), '1M+1A'),
    P(2, 3, r'求 A 的速率與 B 的速率之比。', r'Find the ratio of the speed of A to the speed of B.',
      r'$v\propto\dfrac{1}{\sqrt{r}}$ \quad 1M\\ $\dfrac{v_A}{v_B}=\sqrt{\dfrac{r_B}{r_A}}=\sqrt{%s}=%s$ \quad 1A' % (sf(4 ** (2 / 3)), sf(kv15)),
      r'$v\propto\dfrac{1}{\sqrt{r}}$ \quad 1M\\ $\dfrac{v_A}{v_B}=\sqrt{\dfrac{r_B}{r_A}}=\sqrt{%s}=%s$ \quad 1A' % (sf(4 ** (2 / 3)), sf(kv15)), '1M+1A')],
   **tabs([[r'\textbf{衞星}', r'\textbf{軌道半徑 / m}', r'\textbf{周期 / 日}'], ['A', r'$2.10\times10^{8}$', '1.30'], ['B', '?', '5.20']],
          [[r'\textbf{Moon}', r'\textbf{Orbital radius / m}', r'\textbf{Period / day}'], ['A', r'$2.10\times10^{8}$', '1.30'], ['B', '?', '5.20']], '|c|c|c|'),
   cap_zh='表 1', cap_en='Table 1')

# SQ16 中：火箭在高處釋放衞星
h = 1.80e6; r = RE + h; v = math.sqrt(GM / r); T = 2 * PI * r / v
sq(2, r'圖 1 顯示一枚火箭把衞星 S 帶到離地面 $1.80\times10^{6}$ m 的高度，然後沿切線方向釋放 S，使它作圓周運動。' + GZ,
   r'Figure 1 shows a rocket carrying satellite S to a height of $1.80\times10^{6}$ m above the Earth’s surface and then releasing S along the tangent so that it moves in a circular orbit. ' + GEN,
   [P(2, 3, r'求 S 被釋放時所需的速率。', r'Find the speed that S must have when it is released.',
      r'$r=6.37\times10^{6}+1.80\times10^{6}=%s$ m \quad 1M\\ $v=\sqrt{\dfrac{GM}{r}}=%s$ m s$^{-1}$ \quad 1A' % (sci(r), sci(v)),
      r'$r=6.37\times10^{6}+1.80\times10^{6}=%s$ m \quad 1M\\ $v=\sqrt{\dfrac{GM}{r}}=%s$ m s$^{-1}$ \quad 1A' % (sci(r), sci(v)), '1M+1A'),
    P(1, 2, r'若 S 被釋放時的速率比 (a) 的答案小，預測 S 其後的運動。', r'If S were released with a speed smaller than the answer to (a), predict the subsequent motion of S.',
      r'所需的向心力 $\dfrac{mv^{2}}{r}$ 比引力小，S 會向地球方向偏移（落到較低處，不能維持原來的圓形軌道）。 \quad 1',
      r'The centripetal force needed, $\dfrac{mv^{2}}{r}$, would be smaller than the gravitational force, so S would curve towards the Earth (drop lower and could not stay in the original circular orbit). \quad 1', '1'),
    P(2, 3, r'求 S 的周期，答案以分鐘表示。', r'Find the period of S in minutes.',
      r'$T=\dfrac{2\pi r}{v}$ \quad 1M\\ $=%s$ s $=%s$ 分鐘 \quad 1A' % (sf(T), sf(T / 60)),
      r'$T=\dfrac{2\pi r}{v}$ \quad 1M\\ $=%s$ s $=%s$ min \quad 1A' % (sf(T), sf(T / 60)), '1M+1A')],
   **figs(orbit_fig, ang=60, h=r'$1.80\times10^{6}$ m'), **F1)

# SQ17 易：T^2 ∝ r^3 填表
sq(1, r'衞星 P 以半徑 $r_0$ 的圓形軌道繞地球運行，周期為 2.0 小時。表 1 列出另外兩顆繞地球運行的衞星 Q 和 S 的部分數據。',
   r'Satellite P moves round the Earth in a circular orbit of radius $r_0$ with a period of 2.0 hours. Table 1 shows some data for two other satellites Q and S moving round the Earth.',
   [P(1, 2, r'寫出衞星的周期 $T$ 與軌道半徑 $r$ 的關係。', r'State the relationship between the period $T$ and the orbital radius $r$ of a satellite.',
      r'$T^{2}\propto r^{3}$ \quad 1', r'$T^{2}\propto r^{3}$ \quad 1', '1'),
    P(2, 3, r'求 Q 的周期。', r'Find the period of Q.',
      r'$\dfrac{T_Q}{2.0}=\left(\dfrac{4r_0}{r_0}\right)^{3/2}=8$ \quad 1M\\ $T_Q=16$ 小時 \quad 1A',
      r'$\dfrac{T_Q}{2.0}=\left(\dfrac{4r_0}{r_0}\right)^{3/2}=8$ \quad 1M\\ $T_Q=16$ h \quad 1A', '1M+1A'),
    P(1, 2, r'求 S 的軌道半徑（以 $r_0$ 表示）。', r'Find the orbital radius of S (in terms of $r_0$).',
      r'$\dfrac{r_S}{r_0}=\left(\dfrac{54}{2.0}\right)^{2/3}=27^{2/3}=9$，$r_S=9r_0$ \quad 1',
      r'$\dfrac{r_S}{r_0}=\left(\dfrac{54}{2.0}\right)^{2/3}=27^{2/3}=9$, $r_S=9r_0$ \quad 1', '1')],
   **tabs([[r'\textbf{衞星}', r'\textbf{軌道半徑}', r'\textbf{周期 / 小時}'], ['P', '$r_0$', '2.0'], ['Q', '$4r_0$', '?'], ['S', '?', '54']],
          [[r'\textbf{Satellite}', r'\textbf{Orbital radius}', r'\textbf{Period / h}'], ['P', '$r_0$', '2.0'], ['Q', '$4r_0$', '?'], ['S', '?', '54']], '|c|c|c|'),
   cap_zh='表 1', cap_en='Table 1')

# SQ18 中：兩顆同質量衞星，r 與 2r
sq(2, r'圖 1 顯示質量相同的衞星 A 和 B 繞地球作圓周運動，軌道半徑分別為 $r$ 和 $2r$。',
   r'Figure 1 shows satellites A and B of the same mass moving round the Earth in circular orbits of radii $r$ and $2r$ respectively.',
   [P(2, 3, r'求地球對 A 的引力與地球對 B 的引力之比。', r'Find the ratio of the gravitational force of the Earth on A to that on B.',
      r'$F\propto\dfrac{1}{r^{2}}$ \quad 1M\\ $F_A:F_B=4:1$ \quad 1A', r'$F\propto\dfrac{1}{r^{2}}$ \quad 1M\\ $F_A:F_B=4:1$ \quad 1A', '1M+1A'),
    P(2, 3, r'求 A 的速率與 B 的速率之比。', r'Find the ratio of the speed of A to that of B.',
      r'$v\propto\dfrac{1}{\sqrt{r}}$ \quad 1M\\ $v_A:v_B=\sqrt{2}:1$（$=%s:1$） \quad 1A' % sf(math.sqrt(2)), r'$v\propto\dfrac{1}{\sqrt{r}}$ \quad 1M\\ $v_A:v_B=\sqrt{2}:1$ ($=%s:1$) \quad 1A' % sf(math.sqrt(2)), '1M+1A'),
    P(1, 2, r'一名學生說：「B 的軌道較大，所以 B 需要較大的向心力。」評論這說法。', r'A student says, “B has a larger orbit, so B needs a larger centripetal force.” Comment on this statement.',
      r'說法錯誤：B 所需的向心力 $=\dfrac{mv^{2}}{r}$，由引力提供；B 的引力只有 A 的 $\dfrac{1}{4}$，所以 B 的向心力較小。 \quad 1',
      r'The statement is wrong: the centripetal force on B, $\dfrac{mv^{2}}{r}$, is provided by gravity, which on B is only $\dfrac{1}{4}$ of that on A, so B’s centripetal force is smaller. \quad 1', '1')],
   **figs(two_orb, 1.45, 2.9, 'A', 'B', '$r$', '$2r$', aa=55, ab=140), **F1)

# SQ19 中：由一段圓弧的時間求周期及半徑
th19, t19 = 72, 18.0
T19 = t19 * 60 * 360 / th19
r19 = (GM * T19 ** 2 / (4 * PI ** 2)) ** (1 / 3)
v19 = 2 * PI * r19 / T19
sq(2, r'圖 1 顯示一顆衞星沿圓形軌道繞地球運行。衞星由 P 運行到 Q，所對的圓心角為 $72^{\circ}$，需時 18.0 分鐘。' + GZ,
   r'Figure 1 shows a satellite moving round the Earth in a circular orbit. It takes 18.0 minutes to travel from P to Q, which subtend an angle of $72^{\circ}$ at the Earth’s centre. ' + GEN,
   [P(1, 2, r'求衞星的周期。', r'Find the period of the satellite.',
      r'$T=18.0\times\dfrac{360^{\circ}}{72^{\circ}}=90.0$ 分鐘 $=%s$ s \quad 1A' % sf(T19), r'$T=18.0\times\dfrac{360^{\circ}}{72^{\circ}}=90.0$ min $=%s$ s \quad 1A' % sf(T19), '1A'),
    P(2, 3, r'求衞星的軌道半徑。', r'Find the orbital radius of the satellite.',
      r'$r^{3}=\dfrac{GMT^{2}}{4\pi^{2}}=\dfrac{(6.67\times10^{-11})(5.97\times10^{24})(%s)^{2}}{4\pi^{2}}$ \quad 1M\\ $r=%s$ m \quad 1A' % (sf(T19), sci(r19)),
      r'$r^{3}=\dfrac{GMT^{2}}{4\pi^{2}}=\dfrac{(6.67\times10^{-11})(5.97\times10^{24})(%s)^{2}}{4\pi^{2}}$ \quad 1M\\ $r=%s$ m \quad 1A' % (sf(T19), sci(r19)), '1M+1A'),
    P(2, 3, r'求衞星的速率。', r'Find the speed of the satellite.',
      r'$v=\dfrac{2\pi r}{T}=\dfrac{2\pi(%s)}{%s}$ \quad 1M\\ $=%s$ m s$^{-1}$ \quad 1A' % (sci(r19), sf(T19), sci(v19)),
      r'$v=\dfrac{2\pi r}{T}=\dfrac{2\pi(%s)}{%s}$ \quad 1M\\ $=%s$ m s$^{-1}$ \quad 1A' % (sci(r19), sf(T19), sci(v19)), '1M+1A'),
    P(1, 2, r'求衞星離地面的高度。', r'Find the height of the satellite above the Earth’s surface.',
      r'$h=r-R=%s$ m \quad 1A' % sci(r19 - RE), r'$h=r-R=%s$ m \quad 1A' % sci(r19 - RE), '1A')],
   **figs(arc_fig, 72, r'72$^{\circ}$'), **F1)

# SQ20 中：繞行星 W（質量 4.87e24 kg，半徑 6.05e6 m）
M20, R20, h20 = 4.87e24, 6.05e6, 2.50e5
v20 = math.sqrt(G * M20 / R20)
r20 = R20 + h20
T20 = 2 * PI * math.sqrt(r20 ** 3 / (G * M20))
sq(2, r'行星 W 的質量為 $4.87\times10^{24}$ kg，半徑為 $6.05\times10^{6}$ m。' + GZ0,
   r'The mass of planet W is $4.87\times10^{24}$ kg and its radius is $6.05\times10^{6}$ m. ' + GE0,
   [P(2, 3, r'若可以不計大氣阻力，求一部貼着 W 表面作圓周運動的探測器的速率。', r'If atmospheric resistance could be ignored, find the speed of a probe moving in a circular orbit just above the surface of W.',
      r'$v=\sqrt{\dfrac{GM}{R}}=\sqrt{\dfrac{(6.67\times10^{-11})(4.87\times10^{24})}{6.05\times10^{6}}}$ \quad 1M\\ $=%s$ m s$^{-1}$ \quad 1A' % sci(v20),
      r'$v=\sqrt{\dfrac{GM}{R}}=\sqrt{\dfrac{(6.67\times10^{-11})(4.87\times10^{24})}{6.05\times10^{6}}}$ \quad 1M\\ $=%s$ m s$^{-1}$ \quad 1A' % sci(v20), '1M+1A'),
    P(2, 3, r'另一部探測器在離 W 表面 $2.50\times10^{5}$ m 的高度作圓周運動。求它的周期，答案以分鐘表示。', r'Another probe moves in a circular orbit at a height of $2.50\times10^{5}$ m above the surface of W. Find its period in minutes.',
      r'$r=6.05\times10^{6}+2.50\times10^{5}=%s$ m，$T=2\pi\sqrt{\dfrac{r^{3}}{GM}}$ \quad 1M\\ $=%s$ s $=%s$ 分鐘 \quad 1A' % (sci(r20), sf(T20), sf(T20 / 60)),
      r'$r=6.05\times10^{6}+2.50\times10^{5}=%s$ m, $T=2\pi\sqrt{\dfrac{r^{3}}{GM}}$ \quad 1M\\ $=%s$ s $=%s$ min \quad 1A' % (sci(r20), sf(T20), sf(T20 / 60)), '1M+1A'),
    P(1, 2, r'若第二部探測器的質量加倍，它的周期會否改變？解釋你的答案。', r'If the mass of the second probe were doubled, would its period change? Explain your answer.',
      r'不會。$T=2\pi\sqrt{\dfrac{r^{3}}{GM}}$ 只與 W 的質量及軌道半徑有關，與探測器的質量無關。 \quad 1',
      r'No. $T=2\pi\sqrt{\dfrac{r^{3}}{GM}}$ depends only on the mass of W and the orbital radius, not on the mass of the probe. \quad 1', '1')])

# SQ21 中：v 對 r 的線圖（地球衞星）
curve21 = [(x / 10, math.sqrt(GM / (x / 10 * 1e7)) / 1e3) for x in range(8, 81, 2)]
pts21 = [(rr, math.sqrt(GM / (rr * 1e7)) / 1e3) for rr in (1, 2, 4, 8)]
fig21 = lambda L: grid_graph(L, r'$r$ / $10^{7}$ m', r'$v$ / km s$^{-1}$', 9, 8, 1, 1, pts21, curve=curve21)
v21b = math.sqrt(GM / 2e7) / 1e3
M21 = (rv(v21b, 2) * 1e3) ** 2 * 2e7 / G
sq(2, r'圖 1 顯示繞地球作圓周運動的衞星的速率 $v$ 與軌道半徑 $r$ 的關係。' + GZ0,
   r'Figure 1 shows how the speed $v$ of a satellite in a circular orbit round the Earth varies with the orbital radius $r$. ' + GE0,
   [P(2, 3, r'由圖 1 讀出 $r=2.0\times10^{7}$ m 時 $v$ 的值，並由此求地球的質量。', r'Read from Figure 1 the value of $v$ when $r=2.0\times10^{7}$ m, and hence find the mass of the Earth.',
      r'$v\approx %s$ km s$^{-1}$ \quad 1A\\ $M=\dfrac{v^{2}r}{G}=\dfrac{(%s\times10^{3})^{2}(2.0\times10^{7})}{6.67\times10^{-11}}=%s$ kg（接受 $5.6\times10^{24}$ 至 $6.4\times10^{24}$ kg） \quad 1A' % (sf(v21b, 2), sf(v21b, 2), sci(M21, 2)),
      r'$v\approx %s$ km s$^{-1}$ \quad 1A\\ $M=\dfrac{v^{2}r}{G}=\dfrac{(%s\times10^{3})^{2}(2.0\times10^{7})}{6.67\times10^{-11}}=%s$ kg (accept $5.6\times10^{24}$ to $6.4\times10^{24}$ kg) \quad 1A' % (sf(v21b, 2), sf(v21b, 2), sci(M21, 2)), '1A+1A'),
    P(2, 3, r'不用 $G$ 和地球質量，預測 $r=8.0\times10^{7}$ m 時衞星的速率，並以圖 1 驗證。', r'Without using $G$ or the mass of the Earth, predict the speed of a satellite when $r=8.0\times10^{7}$ m, and check it with Figure 1.',
      r'$r$ 增至 4 倍，$v$ 變為 $\dfrac{1}{\sqrt{4}}=\dfrac{1}{2}$ \quad 1M\\ $v\approx\dfrac{%s}{2}=%s$ km s$^{-1}$，與圖中的值相符。 \quad 1A' % (sf(v21b, 2), sf(rv(v21b, 2) / 2, 2)),
      r'$r$ becomes 4 times, so $v$ becomes $\dfrac{1}{\sqrt{4}}=\dfrac{1}{2}$ \quad 1M\\ $v\approx\dfrac{%s}{2}=%s$ km s$^{-1}$, agreeing with the graph. \quad 1A' % (sf(v21b, 2), sf(rv(v21b, 2) / 2, 2)), '1M+1A'),
    P(1, 2, r'要從線圖得出一條直線，應以 $v$ 對甚麼作圖？', r'To obtain a straight-line graph, what should $v$ be plotted against?',
      r'$\dfrac{1}{\sqrt{r}}$（或以 $v^{2}$ 對 $\dfrac{1}{r}$ 作圖） \quad 1', r'$\dfrac{1}{\sqrt{r}}$ (or plot $v^{2}$ against $\dfrac{1}{r}$) \quad 1', '1')],
   fig_zh=fig21('zh'), fig_en=fig21('en'), **F1)

# SQ22 易：r = 3R 處的加速度與速率
a22 = 9.81 / 9
r22 = 3 * RE
v22 = math.sqrt(a22 * r22)
T22 = 2 * PI * r22 / v22
sq(1, r'圖 1 顯示一顆衞星以半徑 $3R$ 的圓形軌道繞地球運行，$R=6.37\times10^{6}$ m 為地球半徑。地球表面的引力場強度為 9.81 N kg$^{-1}$。',
   r'Figure 1 shows a satellite moving round the Earth in a circular orbit of radius $3R$, where $R=6.37\times10^{6}$ m is the radius of the Earth. The gravitational field strength at the Earth’s surface is 9.81 N kg$^{-1}$.',
   [P(2, 3, r'求衞星的向心加速度。', r'Find the centripetal acceleration of the satellite.',
      r'$g\propto\dfrac{1}{r^{2}}$：$a=\dfrac{9.81}{3^{2}}$ \quad 1M\\ $=%s$ m s$^{-2}$ \quad 1A' % sf(a22),
      r'$g\propto\dfrac{1}{r^{2}}$: $a=\dfrac{9.81}{3^{2}}$ \quad 1M\\ $=%s$ m s$^{-2}$ \quad 1A' % sf(a22), '1M+1A'),
    P(2, 3, r'求衞星的速率。', r'Find the speed of the satellite.',
      r'$a=\dfrac{v^{2}}{r}$，$v=\sqrt{ar}=\sqrt{%s\times3(6.37\times10^{6})}$ \quad 1M\\ $=%s$ m s$^{-1}$ \quad 1A' % (sf(a22), sci(v22)),
      r'$a=\dfrac{v^{2}}{r}$, $v=\sqrt{ar}=\sqrt{%s\times3(6.37\times10^{6})}$ \quad 1M\\ $=%s$ m s$^{-1}$ \quad 1A' % (sf(a22), sci(v22)), '1M+1A'),
    P(1, 2, r'求衞星的周期，答案以小時表示。', r'Find the period of the satellite in hours.',
      r'$T=\dfrac{2\pi r}{v}=%s$ s $=%s$ 小時 \quad 1A' % (sci(T22), sf(T22 / HR)), r'$T=\dfrac{2\pi r}{v}=%s$ s $=%s$ h \quad 1A' % (sci(T22), sf(T22 / HR)), '1A')],
   **figs(orbit_fig, ang=50, r='$3R$', R='$R$', v=False), **F1)

# SQ23 中：軌道轉移的速率、動能及周期
m23, r23a, r23b = 900, 7.00e6, 2.10e7
v23a, v23b = math.sqrt(GM / r23a), math.sqrt(GM / r23b)
dK23 = 0.5 * m23 * (v23a ** 2 - v23b ** 2)
sq(2, r'一顆質量為 900 kg 的衞星原本在半徑 $7.00\times10^{6}$ m 的圓形軌道 A 上運行，其後轉移到半徑 $2.10\times10^{7}$ m 的圓形軌道 B（圖 1，$r_A$ 和 $r_B$ 為兩條軌道的半徑）。' + GZm,
   r'A satellite of mass 900 kg moves at first in circular orbit A of radius $7.00\times10^{6}$ m and is later transferred to circular orbit B of radius $2.10\times10^{7}$ m (Figure 1; $r_A$ and $r_B$ are the radii of the two orbits). ' + GEm,
   [P(2, 3, r'求衞星在軌道 A 和 B 上的速率。', r'Find the speeds of the satellite in orbits A and B.',
      r'$v=\sqrt{\dfrac{GM}{r}}$ \quad 1M\\ $v_A=%s$ m s$^{-1}$，$v_B=%s$ m s$^{-1}$ \quad 1A' % (sci(v23a), sci(v23b)),
      r'$v=\sqrt{\dfrac{GM}{r}}$ \quad 1M\\ $v_A=%s$ m s$^{-1}$, $v_B=%s$ m s$^{-1}$ \quad 1A' % (sci(v23a), sci(v23b)), '1M+1A'),
    P(2, 3, r'求衞星動能的改變。', r'Find the change in the kinetic energy of the satellite.',
      r'$\Delta\text{KE}=\dfrac{1}{2}(900)\left[(%s)^{2}-(%s)^{2}\right]$ \quad 1M\\ 動能減少 $%s$ J \quad 1A' % (sci(v23a), sci(v23b), sci(dK23)),
      r'$\Delta\text{KE}=\dfrac{1}{2}(900)\left[(%s)^{2}-(%s)^{2}\right]$ \quad 1M\\ The KE decreases by $%s$ J \quad 1A' % (sci(v23a), sci(v23b), sci(dK23)), '1M+1A'),
    P(2, 3, r'不另外計算周期，求衞星在 B 上的周期是在 A 上的多少倍。', r'Without calculating the periods separately, find how many times the period in A the period in B is.',
      r'$T^{2}\propto r^{3}$，$\dfrac{r_B}{r_A}=3$ \quad 1M\\ $\dfrac{T_B}{T_A}=3^{3/2}=%s$ \quad 1A' % sf(3 ** 1.5),
      r'$T^{2}\propto r^{3}$, $\dfrac{r_B}{r_A}=3$ \quad 1M\\ $\dfrac{T_B}{T_A}=3^{3/2}=%s$ \quad 1A' % sf(3 ** 1.5), '1M+1A')],
   **figs(two_orb, 1.45, 2.8, 'A', 'B', r'$r_A$', r'$r_B$', aa=55, ab=135), **F1)

# SQ24 難：兩個行星的貼地衞星與密度
MP, RP, MQ, RQ = 6.4e23, 3.4e6, 5.7e26, 5.8e7
vP = math.sqrt(G * MP / RP)
TP = 2 * PI * math.sqrt(RP ** 3 / (G * MP)); TQ = 2 * PI * math.sqrt(RQ ** 3 / (G * MQ))
rhoP = MP / (4 / 3 * PI * RP ** 3); rhoQ = MQ / (4 / 3 * PI * RQ ** 3)
sq(3, r'表 1 列出行星 P 和 Q 的質量和半徑。假設兩個行星都沒有大氣層，衞星可在它們表面附近作圓周運動（軌道半徑可視為行星半徑）。（球體體積 $=\dfrac{4}{3}\pi R^{3}$，$R$ 為半徑）' + GZ0,
   r'Table 1 shows the masses and radii of planets P and Q. Assume that neither planet has an atmosphere, so that a satellite can move in a circular orbit just above its surface (the orbital radius may be taken as the radius of the planet). (Volume of a sphere $=\dfrac{4}{3}\pi R^{3}$, where $R$ is the radius.) ' + GE0,
   [P(2, 3, r'求貼着 P 表面運行的衞星的速率。', r'Find the speed of a satellite skimming the surface of P.',
      r'$v=\sqrt{\dfrac{GM}{R}}=\sqrt{\dfrac{(6.67\times10^{-11})(6.4\times10^{23})}{3.4\times10^{6}}}$ \quad 1M\\ $=%s$ m s$^{-1}$ \quad 1A' % sci(vP),
      r'$v=\sqrt{\dfrac{GM}{R}}=\sqrt{\dfrac{(6.67\times10^{-11})(6.4\times10^{23})}{3.4\times10^{6}}}$ \quad 1M\\ $=%s$ m s$^{-1}$ \quad 1A' % sci(vP), '1M+1A'),
    P(2, 3, r'證明貼着行星表面運行的衞星的周期 $T$ 與行星的平均密度 $\rho$ 的關係為 $T^{2}=\dfrac{3\pi}{G\rho}$。', r'Show that the period $T$ of a satellite skimming the surface of a planet is related to the average density $\rho$ of the planet by $T^{2}=\dfrac{3\pi}{G\rho}$.',
      r'$T^{2}=\dfrac{4\pi^{2}R^{3}}{GM}$，而 $M=\rho\times\dfrac{4}{3}\pi R^{3}$ \quad 1\\ $T^{2}=\dfrac{4\pi^{2}R^{3}}{G\rho\frac{4}{3}\pi R^{3}}=\dfrac{3\pi}{G\rho}$ \quad 1',
      r'$T^{2}=\dfrac{4\pi^{2}R^{3}}{GM}$ and $M=\rho\times\dfrac{4}{3}\pi R^{3}$ \quad 1\\ $T^{2}=\dfrac{4\pi^{2}R^{3}}{G\rho\frac{4}{3}\pi R^{3}}=\dfrac{3\pi}{G\rho}$ \quad 1', '1+1'),
    P(2, 3, r'Q 的質量比 P 大很多。一名學生因此認為貼着 Q 表面運行的衞星周期較短。利用 (b) 的結果評論這看法。', r'The mass of Q is much larger than that of P, so a student thinks that a satellite skimming the surface of Q has a shorter period. Comment on this view using the result of (b).',
      r'$\rho_P=%s$ kg m$^{-3}$，$\rho_Q=%s$ kg m$^{-3}$，Q 的密度較小。 \quad 1\\ $T\propto\dfrac{1}{\sqrt{\rho}}$，所以 Q 的貼地衞星周期反而較長（$T_P=%s$ h，$T_Q=%s$ h），學生的看法錯誤。 \quad 1' % (sci(rhoP, 2), sci(rhoQ, 2), sf(TP / HR, 2), sf(TQ / HR, 2)),
      r'$\rho_P=%s$ kg m$^{-3}$ and $\rho_Q=%s$ kg m$^{-3}$, so Q is less dense. \quad 1\\ $T\propto\dfrac{1}{\sqrt{\rho}}$, so the skimming satellite of Q actually has the longer period ($T_P=%s$ h, $T_Q=%s$ h); the student is wrong. \quad 1' % (sci(rhoP, 2), sci(rhoQ, 2), sf(TP / HR, 2), sf(TQ / HR, 2)), '1+1')],
   **tabs([[r'\textbf{行星}', r'\textbf{質量 / kg}', r'\textbf{半徑 / m}'], ['P', r'$6.4\times10^{23}$', r'$3.4\times10^{6}$'], ['Q', r'$5.7\times10^{26}$', r'$5.8\times10^{7}$']],
          [[r'\textbf{Planet}', r'\textbf{Mass / kg}', r'\textbf{Radius / m}'], ['P', r'$6.4\times10^{23}$', r'$3.4\times10^{6}$'], ['Q', r'$5.7\times10^{26}$', r'$5.8\times10^{7}$']], '|c|c|c|'),
   cap_zh='表 1', cap_en='Table 1')

# SQ25 中：表中三顆衞星的 T^2/r^3
rr25 = [7.00e6, 1.00e7, 2.00e7]
TT25 = [rv(2 * PI * math.sqrt(x ** 3 / GM)) for x in rr25]
kk25 = [t ** 2 / x ** 3 for t, x in zip(TT25, rr25)]
kav = sum(kk25) / 3
M25 = 4 * PI ** 2 / (G * rv(kav))
sq(1, r'表 1 列出三顆繞地球作圓周運動的衞星的軌道半徑 $r$ 和周期 $T$。' + GZ0,
   r'Table 1 shows the orbital radius $r$ and period $T$ of three satellites moving round the Earth in circular orbits. ' + GE0,
   [P(2, 3, r'計算每顆衞星的 $\dfrac{T^{2}}{r^{3}}$。', r'Calculate $\dfrac{T^{2}}{r^{3}}$ for each satellite.',
      r'X：$%s$；Y：$%s$；Z：$%s$（單位 s$^{2}$ m$^{-3}$） \quad 2（全對 2 分，兩個對 1 分）' % tuple(sci(k) for k in kk25),
      r'X: $%s$; Y: $%s$; Z: $%s$ (unit s$^{2}$ m$^{-3}$) \quad 2 (all correct 2 marks, two correct 1 mark)' % tuple(sci(k) for k in kk25), '2'),
    P(1, 2, r'(a) 的結果顯示甚麼？', r'What does the result of (a) show?',
      r'$\dfrac{T^{2}}{r^{3}}$ 是常數，即 $T^{2}\propto r^{3}$。 \quad 1', r'$\dfrac{T^{2}}{r^{3}}$ is a constant, i.e. $T^{2}\propto r^{3}$. \quad 1', '1'),
    P(2, 3, r'由此求地球的質量。', r'Hence find the mass of the Earth.',
      r'$\dfrac{T^{2}}{r^{3}}=\dfrac{4\pi^{2}}{GM}$ \quad 1M\\ $M=\dfrac{4\pi^{2}}{(6.67\times10^{-11})(%s)}=%s$ kg \quad 1A' % (sci(kav), sci(M25)),
      r'$\dfrac{T^{2}}{r^{3}}=\dfrac{4\pi^{2}}{GM}$ \quad 1M\\ $M=\dfrac{4\pi^{2}}{(6.67\times10^{-11})(%s)}=%s$ kg \quad 1A' % (sci(kav), sci(M25)), '1M+1A')],
   **tabs([[r'\textbf{衞星}', r'$r$ / m', r'$T$ / s'], ['X', r'$7.00\times10^{6}$', r'$%s$' % sci(TT25[0])], ['Y', r'$1.00\times10^{7}$', r'$%s$' % sci(TT25[1])], ['Z', r'$2.00\times10^{7}$', r'$%s$' % sci(TT25[2])]],
          [[r'\textbf{Satellite}', r'$r$ / m', r'$T$ / s'], ['X', r'$7.00\times10^{6}$', r'$%s$' % sci(TT25[0])], ['Y', r'$1.00\times10^{7}$', r'$%s$' % sci(TT25[1])], ['Z', r'$2.00\times10^{7}$', r'$%s$' % sci(TT25[2])]], '|c|c|c|'),
   cap_zh='表 1', cap_en='Table 1')

# SQ26 中：由衞星數據求地球質量及密度
r26, T26h = 1.35e7, 4.34
T26 = T26h * HR
M26 = 4 * PI ** 2 * r26 ** 3 / (G * T26 ** 2)
rho26 = M26 / (4 / 3 * PI * RE ** 3)
v26 = 2 * PI * r26 / T26
sq(2, r'一顆衞星以半徑 $1.35\times10^{7}$ m 的圓形軌道繞地球運行，周期為 4.34 小時。地球半徑為 $6.37\times10^{6}$ m。' + GZ0,
   r'A satellite moves round the Earth in a circular orbit of radius $1.35\times10^{7}$ m with a period of 4.34 hours. The radius of the Earth is $6.37\times10^{6}$ m. ' + GE0,
   [P(2, 3, r'求衞星的速率。', r'Find the speed of the satellite.',
      r'$v=\dfrac{2\pi r}{T}=\dfrac{2\pi(1.35\times10^{7})}{4.34\times3600}$ \quad 1M\\ $=%s$ m s$^{-1}$ \quad 1A' % sci(v26),
      r'$v=\dfrac{2\pi r}{T}=\dfrac{2\pi(1.35\times10^{7})}{4.34\times3600}$ \quad 1M\\ $=%s$ m s$^{-1}$ \quad 1A' % sci(v26), '1M+1A'),
    P(2, 3, r'由此求地球的質量。', r'Hence find the mass of the Earth.',
      r'$M=\dfrac{v^{2}r}{G}=\dfrac{(%s)^{2}(1.35\times10^{7})}{6.67\times10^{-11}}$ \quad 1M\\ $=%s$ kg \quad 1A' % (sci(v26), sci(M26)),
      r'$M=\dfrac{v^{2}r}{G}=\dfrac{(%s)^{2}(1.35\times10^{7})}{6.67\times10^{-11}}$ \quad 1M\\ $=%s$ kg \quad 1A' % (sci(v26), sci(M26)), '1M+1A'),
    P(2, 3, r'求地球的平均密度。（球體體積 $=\dfrac{4}{3}\pi R^{3}$，$R$ 為半徑）', r'Find the average density of the Earth. (Volume of a sphere $=\dfrac{4}{3}\pi R^{3}$, where $R$ is the radius.)',
      r'$\rho=\dfrac{M}{\frac{4}{3}\pi R^{3}}=\dfrac{%s}{\frac{4}{3}\pi(6.37\times10^{6})^{3}}$ \quad 1M\\ $=%s$ kg m$^{-3}$ \quad 1A' % (sci(M26), sci(rho26)),
      r'$\rho=\dfrac{M}{\frac{4}{3}\pi R^{3}}=\dfrac{%s}{\frac{4}{3}\pi(6.37\times10^{6})^{3}}$ \quad 1M\\ $=%s$ kg m$^{-3}$ \quad 1A' % (sci(M26), sci(rho26)), '1M+1A')])

# SQ27 易：由 v = 2πr/T 推導 T^2 ∝ r^3
r27 = 1.50e7
T27 = 2 * PI * math.sqrt(r27 ** 3 / GM)
sq(1, r'一顆衞星以速率 $v$ 在半徑 $r$ 的圓形軌道上繞地球運行，周期為 $T$。地球質量為 $M$。',
   r'A satellite moves round the Earth at speed $v$ in a circular orbit of radius $r$ with period $T$. The mass of the Earth is $M$.',
   [P(1, 2, r'以 $r$ 和 $T$ 寫出 $v$。', r'Write down $v$ in terms of $r$ and $T$.',
      r'$v=\dfrac{2\pi r}{T}$ \quad 1', r'$v=\dfrac{2\pi r}{T}$ \quad 1', '1'),
    P(2, 3, r'已知 $v=\sqrt{\dfrac{GM}{r}}$，證明 $T^{2}=\dfrac{4\pi^{2}r^{3}}{GM}$。', r'Given that $v=\sqrt{\dfrac{GM}{r}}$, show that $T^{2}=\dfrac{4\pi^{2}r^{3}}{GM}$.',
      r'$\left(\dfrac{2\pi r}{T}\right)^{2}=\dfrac{GM}{r}$ \quad 1\\ $\dfrac{4\pi^{2}r^{2}}{T^{2}}=\dfrac{GM}{r}\Rightarrow T^{2}=\dfrac{4\pi^{2}r^{3}}{GM}$ \quad 1',
      r'$\left(\dfrac{2\pi r}{T}\right)^{2}=\dfrac{GM}{r}$ \quad 1\\ $\dfrac{4\pi^{2}r^{2}}{T^{2}}=\dfrac{GM}{r}\Rightarrow T^{2}=\dfrac{4\pi^{2}r^{3}}{GM}$ \quad 1', '1+1'),
    P(2, 3, r'若 $r=1.50\times10^{7}$ m，求 $T$，答案以小時表示。' + GZm, r'If $r=1.50\times10^{7}$ m, find $T$ in hours. ' + GEm,
      r'$T=2\pi\sqrt{\dfrac{(1.50\times10^{7})^{3}}{(6.67\times10^{-11})(5.97\times10^{24})}}$ \quad 1M\\ $=%s$ s $=%s$ 小時 \quad 1A' % (sci(T27), sf(T27 / HR)),
      r'$T=2\pi\sqrt{\dfrac{(1.50\times10^{7})^{3}}{(6.67\times10^{-11})(5.97\times10^{24})}}$ \quad 1M\\ $=%s$ s $=%s$ h \quad 1A' % (sci(T27), sf(T27 / HR)), '1M+1A')])

# SQ28 難：由速率比求半徑及周期
r28a = 8.00e6
r28b = r28a / 0.80 ** 2
T28a = 2 * PI * math.sqrt(r28a ** 3 / GM); T28b = 2 * PI * math.sqrt(r28b ** 3 / GM)
sq(3, r'衞星 A 以半徑 $8.00\times10^{6}$ m 的圓形軌道繞地球運行。衞星 B 也繞地球作圓周運動，速率是 A 的 0.80 倍。兩顆衞星在同一平面上沿同一方向運行。' + GZm,
   r'Satellite A moves round the Earth in a circular orbit of radius $8.00\times10^{6}$ m. Satellite B also moves round the Earth in a circular orbit, with a speed 0.80 times that of A. Both satellites move in the same plane and in the same direction. ' + GEm,
   [P(2, 3, r'求 B 的軌道半徑。', r'Find the orbital radius of B.',
      r'$v\propto\dfrac{1}{\sqrt{r}}\Rightarrow\dfrac{r_B}{r_A}=\left(\dfrac{1}{0.80}\right)^{2}$ \quad 1M\\ $r_B=%s$ m \quad 1A' % sci(r28b),
      r'$v\propto\dfrac{1}{\sqrt{r}}\Rightarrow\dfrac{r_B}{r_A}=\left(\dfrac{1}{0.80}\right)^{2}$ \quad 1M\\ $r_B=%s$ m \quad 1A' % sci(r28b), '1M+1A'),
    P(2, 3, r'求 A 和 B 的周期。', r'Find the periods of A and B.',
      r'$T=2\pi\sqrt{\dfrac{r^{3}}{GM}}$ \quad 1M\\ $T_A=%s$ s，$T_B=%s$ s \quad 1A' % (sf(T28a), sf(T28b)),
      r'$T=2\pi\sqrt{\dfrac{r^{3}}{GM}}$ \quad 1M\\ $T_A=%s$ s, $T_B=%s$ s \quad 1A' % (sf(T28a), sf(T28b)), '1M+1A'),
    P(2, 3, r'某時刻 A 剛好在 B 與地心連線上（A 在 B 的正「下方」）。A 繞地球一圈回到原位時，B 繞地球轉了多少度？解釋 A 是否仍在 B 的正下方。', r'At a certain instant A is exactly on the line joining B and the Earth’s centre (A directly “below” B). When A has completed one revolution and returned to its starting position, through what angle has B turned? Explain whether A is still directly below B.',
      r'B 轉過的角度 $=360^{\circ}\times\dfrac{T_A}{T_B}=%s^{\circ}$ \quad 1\\ 不在正下方：B 的周期較長，未轉完一圈（落後 A 約 $%s^{\circ}$）。 \quad 1' % (sf(360 * T28a / T28b), sf(360 - 360 * T28a / T28b)),
      r'Angle turned by B $=360^{\circ}\times\dfrac{T_A}{T_B}=%s^{\circ}$ \quad 1\\ No: B has the longer period and has not completed a revolution (it is about $%s^{\circ}$ behind A). \quad 1' % (sf(360 * T28a / T28b), sf(360 - 360 * T28a / T28b)), '1+1')])

# SQ29 中：兩個行星各有一顆衞星
M29 = 2.0e25; r29 = 9.0e6
vX29 = math.sqrt(G * M29 / r29)
TX29 = 2 * PI * r29 / vX29
sq(2, r'圖 1 顯示行星 X 和 Y，各有一顆衞星作圓周運動。X 的質量為 $M=2.0\times10^{25}$ kg，其衞星的軌道半徑為 $r=9.0\times10^{6}$ m；Y 的質量為 $4M$，其衞星的軌道半徑為 $2r$。' + GZ0,
   r'Figure 1 shows planets X and Y, each with a satellite in circular motion. The mass of X is $M=2.0\times10^{25}$ kg and the orbital radius of its satellite is $r=9.0\times10^{6}$ m; the mass of Y is $4M$ and the orbital radius of its satellite is $2r$. ' + GE0,
   [P(2, 3, r'求 X 的衞星的速率和周期。', r'Find the speed and period of the satellite of X.',
      r'$v=\sqrt{\dfrac{GM}{r}}=%s$ m s$^{-1}$ \quad 1A\\ $T=\dfrac{2\pi r}{v}=%s$ s \quad 1A' % (sci(vX29), sf(TX29)),
      r'$v=\sqrt{\dfrac{GM}{r}}=%s$ m s$^{-1}$ \quad 1A\\ $T=\dfrac{2\pi r}{v}=%s$ s \quad 1A' % (sci(vX29), sf(TX29)), '1A+1A'),
    P(2, 3, r'不再代入數據，求 Y 的衞星的速率和周期。', r'Without substituting the data again, find the speed and period of the satellite of Y.',
      r'$v\propto\sqrt{\dfrac{M}{r}}$：$\dfrac{v_Y}{v_X}=\sqrt{\dfrac{4}{2}}=\sqrt{2}$，$v_Y=%s$ m s$^{-1}$ \quad 1\\ $T\propto\sqrt{\dfrac{r^{3}}{M}}$：$\dfrac{T_Y}{T_X}=\sqrt{\dfrac{8}{4}}=\sqrt{2}$，$T_Y=%s$ s \quad 1' % (sci(vX29 * math.sqrt(2)), sf(TX29 * math.sqrt(2))),
      r'$v\propto\sqrt{\dfrac{M}{r}}$: $\dfrac{v_Y}{v_X}=\sqrt{\dfrac{4}{2}}=\sqrt{2}$, $v_Y=%s$ m s$^{-1}$ \quad 1\\ $T\propto\sqrt{\dfrac{r^{3}}{M}}$: $\dfrac{T_Y}{T_X}=\sqrt{\dfrac{8}{4}}=\sqrt{2}$, $T_Y=%s$ s \quad 1' % (sci(vX29 * math.sqrt(2)), sf(TX29 * math.sqrt(2))), '1+1')],
   **figs(two_planets, '$r$', '$2r$', '$M$', '$4M$'), **F1)

# SQ30 難：由月球數據求周期 1 日的衞星軌道（不用 G、M）
rM, TMd = 3.84e8, 27.3
r30 = rM * (1 / TMd) ** (2 / 3)
v30b = 2 * PI * r30 / DAY
sq(3, r'月球以半徑 $3.84\times10^{8}$ m 的圓形軌道繞地球運行，周期為 27.3 日。地球半徑為 $6.37\times10^{6}$ m。工程師想把一顆衞星放在周期為 1.00 日的圓形軌道上。（本題不可使用 $G$ 及地球質量的數值。）',
   r'The Moon moves round the Earth in a circular orbit of radius $3.84\times10^{8}$ m with a period of 27.3 days. The radius of the Earth is $6.37\times10^{6}$ m. Engineers want to place a satellite in a circular orbit with a period of 1.00 day. (Do not use the values of $G$ or the mass of the Earth in this question.)',
   [P(2, 3, r'求衞星的軌道半徑。', r'Find the orbital radius of the satellite.',
      r'$T^{2}\propto r^{3}$：$\dfrac{r}{3.84\times10^{8}}=\left(\dfrac{1.00}{27.3}\right)^{2/3}$ \quad 1M\\ $r=%s$ m \quad 1A' % sci(r30),
      r'$T^{2}\propto r^{3}$: $\dfrac{r}{3.84\times10^{8}}=\left(\dfrac{1.00}{27.3}\right)^{2/3}$ \quad 1M\\ $r=%s$ m \quad 1A' % sci(r30), '1M+1A'),
    P(1, 2, r'求衞星離地面的高度。', r'Find the height of the satellite above the Earth’s surface.',
      r'$h=r-R=%s$ m \quad 1A' % sci(r30 - RE), r'$h=r-R=%s$ m \quad 1A' % sci(r30 - RE), '1A'),
    P(2, 3, r'求衞星的速率。', r'Find the speed of the satellite.',
      r'$v=\dfrac{2\pi r}{T}=\dfrac{2\pi(%s)}{86400}$ \quad 1M\\ $=%s$ m s$^{-1}$ \quad 1A' % (sci(r30), sci(v30b)),
      r'$v=\dfrac{2\pi r}{T}=\dfrac{2\pi(%s)}{86400}$ \quad 1M\\ $=%s$ m s$^{-1}$ \quad 1A' % (sci(r30), sci(v30b)), '1M+1A')])


# =====================================================================
def _selfcheck():
    from collections import Counter
    assert len(Q) == 100, len(Q)
    cnt = Counter((q['topic'], q['kind']) for q in Q)
    assert cnt == Counter({('sat', 'MC'): 50, ('sat', 'SQ'): 30, ('sat', 'S'): 20}), cnt
    for i, q in enumerate(Q):
        assert q['diff'] in (1, 2, 3)
        if q['kind'] == 'MC':
            for L in ('zh', 'en'):
                o = q.get('opts_' + L) or q['opts']
                assert len(o) == 4 and len(set(o)) == 4, (i, o)
        elif q['kind'] == 'SQ':
            assert 2 <= len(q['parts']) <= 4, i
            assert 2 <= sum(p['marks'] for p in q['parts']) <= 8, i
        else:
            assert 2 <= q['marks'] <= 3, i
        txt = repr(q)
        assert 'round(' not in txt
    for opts, correct, letter in CHECK:
        assert opts['ABCD'.index(letter)] == correct, (opts, correct, letter)
    # 數值重算（獨立計算）
    assert abs(math.sqrt(6.67e-11 * 5.97e24 / 8.40e6) - v1) < 1e-6 and abs(v1 - 6885) < 1
    assert abs(2 * math.pi * math.sqrt((6.37e6 + 1.2e6) ** 3 / (6.67e-11 * 5.97e24)) / 60 - T6 / 60) < 1e-9
    assert abs(M22 - 4 * math.pi ** 2 / (6.67e-11 * 3.0e-16)) < 1e15
    assert abs(rB15 / rA15 - 4 ** (2 / 3)) < 1e-12 and abs(TA8 * 2.5 ** 1.5 - 2 * math.pi * math.sqrt((5 * RE) ** 3 / GM)) < 1e-6
    assert abs(v11 - math.sqrt(4.0e13 / 4.0e6)) < 1e-9
    assert abs(T19 - 5400) < 1e-9 and abs(r30 - (GM * DAY ** 2 / (4 * math.pi ** 2)) ** (1 / 3)) / r30 < 0.02
    d = Counter(q['diff'] for q in Q)
    a = Counter(q['answer'] for q in Q if q['kind'] == 'MC')
    figs_ = sum(1 for q in Q if q.get('fig') or q.get('fig_zh'))
    sqf = sum(1 for q in Q if q['kind'] == 'SQ' and (q.get('fig') or q.get('fig_zh')))
    dk = {k: dict(sorted(Counter(q['diff'] for q in Q if q['kind'] == k).items())) for k in ('MC', 'SQ', 'S')}
    return dict(diff=dict(sorted(d.items())), by_kind=dk, ans=dict(sorted(a.items())), figs=figs_, sq_with_fig=sqf)


if __name__ == '__main__':
    print(_selfcheck())
else:
    _selfcheck()
