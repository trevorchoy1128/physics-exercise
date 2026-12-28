# B9 新題（批次 B9-b7）：向心力的來源、水平圓周運動、垂直圓周運動
# focus：綜合題及難題：逆向求半徑或速率、與能量守恆結合。
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import math
from decimal import Decimal, ROUND_HALF_UP
from figlib import thermometer, bulb  # noqa: F401（本批次沒有用到溫度計或燈泡）

TOPICS = {'source': {'zh': '向心力的來源', 'en': 'Sources of centripetal force'},
          'horiz': {'zh': '水平圓周運動', 'en': 'Horizontal circular motion'},
          'vert': {'zh': '垂直圓周運動', 'en': 'Vertical circular motion'}}

G = 9.81
PI = math.pi
GZ = r'（取 $g=9.81$ m s$^{-2}$）'
GE = r' (Take $g=9.81$ m s$^{-2}$.)'
MS = r'm s$^{-1}$'
RS = r'rad s$^{-1}$'
DEG = r'$^\circ$'
rad = math.radians
sin = lambda d: math.sin(rad(d))
cos = lambda d: math.cos(rad(d))
tan = lambda d: math.tan(rad(d))
adeg = lambda f, x: math.degrees(f(x))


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
    e = math.floor(math.log10(abs(x)))
    m = sf(x / 10 ** e, n)
    if float(m) >= 10:
        e += 1
        m = sf(x / 10 ** e, n)
    return r'%s\times10^{%d}' % (m, e)


def Fm(x, n=3):
    """數學模式內用（不含 $）。"""
    return sci(x, n) if abs(x) >= 1e4 else sf(x, n)


def F(x, n=3):
    """一般數值：|x| ≥ 10000 用科學記數（含 $）。"""
    if abs(x) >= 1e4:
        return '$' + sci(x, n) + '$'
    return sf(x, n)


# ---------------- MC 建構 ----------------
LET = 'ABCD'


def mcn(diff, topic, zh, en, val, wrongs, unit, wz, we, n=3, unit_en=None, **kw):
    """數值 MC：val 正確值；wrongs=[(值, 錯誤成因中, 錯誤成因英), ...]。選項由小至大排列。"""
    ue = unit if unit_en is None else unit_en
    items = [(val, None, None)] + list(wrongs)
    items.sort(key=lambda t: t[0])
    sp = lambda u: '' if not u else (u if u == DEG else ' ' + u)
    oz = [F(v, n) + sp(unit) for v, _, _ in items]
    oe = [F(v, n) + sp(ue) for v, _, _ in items]
    ai = [i for i, t in enumerate(items) if t[1] is None][0]
    rz = '；'.join('%s %s' % (LET[i], t[1]) for i, t in enumerate(items) if t[1] is not None)
    re_ = '; '.join('%s %s' % (LET[i], t[2]) for i, t in enumerate(items) if t[2] is not None)
    d = {'kind': 'MC', 'diff': diff, 'topic': topic, 'zh': zh, 'en': en,
         'opts_zh': oz, 'opts_en': oe, 'answer': LET[ai], '_chk': F(val, n) + sp(unit),
         'why_zh': wz + '。' + rz + '。', 'why_en': we + '. ' + re_ + '.'}
    d.update(kw)
    return d


def mct(diff, topic, zh, en, oz, oe, ans, wz, we, **kw):
    d = {'kind': 'MC', 'diff': diff, 'topic': topic, 'zh': zh, 'en': en,
         'opts_zh': oz, 'opts_en': oe, 'answer': ans, 'why_zh': wz, 'why_en': we}
    d.update(kw)
    return d


def o3(*keys):
    zh = {'1': '只有 (1)', '2': '只有 (2)', '3': '只有 (3)', '12': '只有 (1) 和 (2)', '13': '只有 (1) 和 (3)',
          '23': '只有 (2) 和 (3)', '123': '(1)、(2) 和 (3)'}
    en = {'1': '(1) only', '2': '(2) only', '3': '(3) only', '12': '(1) and (2) only', '13': '(1) and (3) only',
          '23': '(2) and (3) only', '123': '(1), (2) and (3)'}
    return [zh[k] for k in keys], [en[k] for k in keys]


def SQ(diff, topic, zh, en, parts, **kw):
    d = {'kind': 'SQ', 'diff': diff, 'topic': topic, 'zh': zh, 'en': en, 'parts': parts}
    d.update(kw)
    return d


def P(marks, lines, zh, en, mz, me, mark):
    return {'marks': marks, 'lines': lines, 'zh': zh, 'en': en, 'ms_zh': mz, 'ms_en': me, 'mark': mark}


def S(diff, topic, marks, lines, zh, en, az, ae):
    return {'kind': 'S', 'diff': diff, 'topic': topic, 'marks': marks, 'lines': lines,
            'zh': zh, 'en': en, 'ans_zh': az, 'ans_en': ae}


def figs(fn, *a, cap=True, **k):
    d = {'fig_zh': fn('zh', *a, **k), 'fig_en': fn('en', *a, **k)}
    if cap:
        d.update({'cap_zh': '圖 1', 'cap_en': 'Figure 1'})
    return d


# ---------------- 圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round,line join=round]'
END = r'\end{tikzpicture}'
AR = r'-{Stealth[length=2.4mm]}'
DA = r'{Stealth[length=1.8mm]}-{Stealth[length=1.8mm]}'


def T_(b):
    return PIC + b + END


def ray(x1, y1, x2, y2, opt='thick'):
    """運動方向箭咀放在線中間。"""
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    return (r'\draw[%s,-{Stealth[length=2.4mm]}] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, x1, y1, mx, my) +
            r'\draw[%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, mx, my, x2, y2))


def dimh(x1, x2, y, lab, pos='below'):
    return (r'\draw[%s] (%.3f,%.3f) -- (%.3f,%.3f) node[midway,%s,inner sep=2pt] {%s};' % (DA, x1, y, x2, y, pos, lab))


def dimv(x, y1, y2, lab, pos='left'):
    return (r'\draw[%s] (%.3f,%.3f) -- (%.3f,%.3f) node[midway,%s,inner sep=2pt] {%s};' % (DA, x, y1, x, y2, pos, lab))


def hatch(x1, x2, y):
    s = r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (x1, y, x2, y)
    x = x1
    while x < x2 - 0.05:
        s += r'\draw (%.3f,%.3f) -- (%.3f,%.3f);' % (x, y, x + 0.18, y + 0.18)
        x += 0.2
    return s


def anglearc(x, y, a1, a2, r, lab, lr=None):
    lr = lr or r + 0.28
    am = rad((a1 + a2) / 2)
    return (r'\draw (%.3f,%.3f) ++(%.2f:%.2f) arc[start angle=%.2f,end angle=%.2f,radius=%.2f];' % (x, y, a1, r, a1, a2, r) +
            r'\node at (%.3f,%.3f) {%s};' % (x + lr * math.cos(am), y + lr * math.sin(am), lab))


def tabfig(rows, spec=None):
    nc = len(rows[0])
    spec = spec or '|' + '|'.join(['c'] * nc) + '|'
    s = r'\node {\renewcommand{\arraystretch}{1.35}\begin{tabular}{' + spec + r'}\hline '
    for r in rows:
        s += ' & '.join(r) + r'\\\hline '
    return T_(s + r'\end{tabular}};')


TX = {
    'zh': {'table': '光滑水平桌面', 'hole': '小孔', 'bowl': '光滑半球形碗', 'top': '俯視圖', 'ctr': '往彎道圓心',
           'smooth': '光滑水平桌面（俯視圖）', 'pivot': '固定點', 'road': '路面', 'arm': '橫臂', 'chain': '鏈',
           'axis': '轉軸', 'roof': '車頂扶手桿', 'centre': '往圓心', 'lift': '升力 $L$', 'wt': '重量 $mg$',
           'ground': '地面', 'outer': '外軌', 'inner': '內軌', 'ns': '不按比例', 'car': '汽車', 'cyc': '單車手',
           'sled': '雪橇'},
    'en': {'table': 'smooth horizontal table', 'hole': 'hole', 'bowl': 'smooth hemispherical bowl', 'top': 'top view',
           'ctr': 'towards centre of bend', 'smooth': 'smooth horizontal table (top view)', 'pivot': 'fixed point',
           'road': 'road', 'arm': 'arm', 'chain': 'chain', 'axis': 'axis', 'roof': 'roof rail', 'centre': 'towards centre',
           'lift': 'lift $L$', 'wt': 'weight $mg$', 'ground': 'ground', 'outer': 'outer rail', 'inner': 'inner rail',
           'ns': 'not to scale', 'car': 'car', 'cyc': 'cyclist', 'sled': 'sled'},
}


def fig_hole(L, mlab, Mlab, rlab):
    t = TX[L]
    b = r'\fill[gray!12] (-3.0,-0.6) -- (2.0,-0.6) -- (2.8,0.6) -- (-2.2,0.6) -- cycle;'
    b += r'\draw (-3.0,-0.6) -- (2.0,-0.6) -- (2.8,0.6) -- (-2.2,0.6) -- cycle;'
    b += r'\draw[thick] (0,0) -- (0,-2.15);'
    b += r'\fill[gray!35] (-3.0,-0.6) rectangle (2.0,-0.82); \draw (-3.0,-0.6) rectangle (2.0,-0.82);'
    b += r'\draw[thick] (-2.85,-0.82) -- (-2.85,-3.0) (1.85,-0.82) -- (1.85,-3.0);'
    b += r'\draw[dashed] (0,0) ellipse (2.0 and 0.42);'
    b += r'\fill[white] (0,0) ellipse (0.09 and 0.04); \draw (0,0) ellipse (0.09 and 0.04);'
    b += r'\draw[thick] (-2.0,0) -- (0,0);'
    b += r'\fill (-2.0,0) circle (0.13); \draw[gray] (-2.12,0.05) -- (-3.05,0.45); \node[left,inner sep=2pt] at (-3.05,0.45) {%s};' % mlab
    b += r'\node[above,inner sep=2pt] at (-1.0,0) {%s};' % rlab
    b += r'\node[below right,inner sep=1pt,font=\footnotesize] at (0.05,-0.02) {%s};' % t['hole']
    b += r'\draw[thick,fill=gray!50] (-0.3,-2.65) rectangle (0.3,-2.15); \node[right,inner sep=4pt] at (0.3,-2.4) {%s};' % Mlab
    b += r'\node[font=\footnotesize] at (0.9,0.85) {%s};' % t['table']
    return T_(b)


def fig_bowl(L, Rlab, thlab, th=50):
    t = TX[L]
    R = 2.0
    b = r'\fill[gray!15] (-2.0,0) arc[start angle=180,end angle=360,radius=2.0] -- (2.15,0) arc[start angle=0,end angle=-180,radius=2.15] -- cycle;'
    b += r'\draw[thick] (-2.0,0) arc[start angle=180,end angle=360,radius=2.0];'
    b += r'\draw[thick] (-2.15,0) arc[start angle=180,end angle=360,radius=2.15];'
    b += r'\draw[thick] (-2.15,0) -- (-2.0,0) (2.0,0) -- (2.15,0);'
    bx, by = (R - 0.14) * sin(th), -(R - 0.14) * cos(th)
    b += r'\fill (0,0) circle (1.5pt); \node[above,inner sep=3pt] at (0,0) {O};'
    b += r'\draw[dashed] (0,0) -- (0,-2.0);'
    b += r'\draw[dashed] (0,0) -- (%.3f,%.3f);' % (bx, by)
    b += r'\node[above right,inner sep=1pt] at (%.3f,%.3f) {%s};' % (0.55 * bx + 0.05, 0.55 * by, Rlab)
    b += anglearc(0, 0, -90, -90 + th, 0.6, thlab, 0.88) if th < 55 else anglearc(0, 0, -90, -90 + th, 0.4, thlab, 0.62)
    b += r'\draw[dashed,gray] (0,%.3f) ellipse (%.3f and 0.22);' % (by, bx)
    b += r'\fill (%.3f,%.3f) circle (0.14);' % (bx, by)
    b += r'\node[below,font=\footnotesize] at (0,-2.25) {%s};' % t['bowl']
    return T_(b)


def fig_two(L, la, lb, ma, mb):
    t = TX[L]
    a, c = 2.2, 4.0
    b = r'\draw[dashed,gray] (0,0) circle (%.2f) (0,0) circle (%.2f);' % (a, c)
    b += r'\draw[thick] (0,0) -- (%.2f,0);' % c
    b += r'\fill (0,0) circle (2pt); \node[left,inner sep=3pt] at (0,0) {O};'
    b += r'\fill (%.2f,0) circle (0.11); \fill (%.2f,0) circle (0.11);' % (a, c)
    b += r'\node[above left,inner sep=2pt] at (%.2f,0.05) {A}; \node[below right,inner sep=2pt] at (%.2f,-0.05) {B};' % (a, c)
    b += r'\node[right,inner sep=1pt] at (%.2f,0.5) {%s}; \node[right,inner sep=1pt] at (%.2f,0.5) {%s};' % (a + 0.08, ma, c + 0.08, mb)
    b += r'\draw[gray] (0,-0.12) -- (0,-0.85) (%.2f,-0.15) -- (%.2f,-0.85) (%.2f,-0.15) -- (%.2f,-0.85);' % (a, a, c, c)
    b += dimh(0, a, -0.7, la)
    b += dimh(a, c, -0.7, lb)
    b += r'\draw[thick,%s] (%.2f,0.12) -- (%.2f,0.85);' % (AR, a, a)
    b += r'\draw[thick,%s] (%.2f,0.12) -- (%.2f,1.2);' % (AR, c, c)
    b += r'\node[below,font=\footnotesize] at (0,%.2f) {%s};' % (-c - 0.2, t['smooth'])
    return T_(b)


def fig_cone(L, Llab, thlab, ang=34, Lg=3.2):
    t = TX[L]
    b = hatch(-1.0, 1.0, 0)
    bx, by = Lg * sin(ang), -Lg * cos(ang)
    b += r'\draw[dashed] (0,0) -- (0,%.3f);' % (by - 0.3)
    b += r'\draw[dashed,gray] (0,%.3f) ellipse (%.3f and 0.38);' % (by, bx)
    b += r'\draw[thick] (0,0) -- (%.3f,%.3f);' % (bx, by)
    b += r'\node[right,inner sep=3pt] at (%.3f,%.3f) {%s};' % (bx / 2 + 0.05, by / 2, Llab)
    b += anglearc(0, 0, -90, -90 + ang, 0.8, thlab, 1.12)
    b += r'\fill (%.3f,%.3f) circle (0.13);' % (bx, by)
    b += r'\node[above,inner sep=3pt] at (0,0.2) {O};'
    return T_(b)


def fig_bank(L, obj, thlab, ang=22, extra='', W=5.0, cx=2.9, ax=1.9, ay=2.3):
    t = TX[L]
    H = W * tan(ang)
    b = r'\fill[gray!15] (0,0) -- (%.3f,0) -- (%.3f,%.3f) -- cycle;' % (W, W, H)
    b += r'\draw[thick] (-0.6,0) -- (%.3f,0); \draw[thick] (0,0) -- (%.3f,%.3f); \draw (%.3f,0) -- (%.3f,%.3f);' % (W + 0.3, W, H, W, W, H)
    if ang < 18:
        b += r'\draw (1.4,0) arc[start angle=0,end angle=%.2f,radius=1.4];' % ang
        b += r'\node[right,inner sep=2pt] at (1.45,0.13) {%s};' % thlab
    else:
        b += anglearc(0, 0, 0, ang, 0.9, thlab, 1.2)
    b += r'\begin{scope}[shift={(%.3f,%.3f)},rotate=%.2f]' % (cx, cx * tan(ang), ang)
    if obj:
        b += r'\draw[thick,fill=white,rounded corners=2pt] (-0.7,0) rectangle (0.7,0.6); \node[transform shape] at (0,0.3) {%s};' % obj
    else:
        b += r'\draw[thick,fill=white] (-0.85,0.14) rectangle (0.85,0.62); \draw[thick,fill=white] (-0.45,0.62) -- (-0.3,0.95) -- (0.35,0.95) -- (0.5,0.62);'
        b += r'\draw[thick,fill=white] (-0.52,0.14) circle (0.14) (0.52,0.14) circle (0.14);'
    b += r'\end{scope}'
    b += r'\draw[thick,%s] (%.3f,%.3f) -- (%.3f,%.3f) node[left] {%s};' % (AR, ax, ay, ax - 1.7, ay, TX[L]['ctr'])
    return T_(b + extra)


def fig_rails(L, thlab, glab, hlab):
    t = TX[L]
    ang = 14
    W = 6.4
    H = W * tan(ang)
    b = r'\fill[gray!15] (0,0) -- (%.3f,%.3f) -- (%.3f,0) -- cycle;' % (W, H, W)
    b += r'\draw[thick] (-0.5,0) -- (%.3f,0); \draw[thick] (0,0) -- (%.3f,%.3f); \draw (%.3f,0) -- (%.3f,%.3f);' % (W + 0.3, W, H, W, W, H)
    b += anglearc(0, 0, 0, ang, 1.0, thlab, 1.3)
    p1, p2 = 2.7, 5.6
    for p in (p1, p2):
        x, y = p * cos(ang), p * sin(ang)
        b += r'\begin{scope}[shift={(%.3f,%.3f)},rotate=%.2f]\fill (-0.12,0) rectangle (0.12,0.25);\end{scope}' % (x, y, ang)
    x1, y1 = p1 * cos(ang), p1 * sin(ang)
    x2, y2 = p2 * cos(ang), p2 * sin(ang)
    b += r'\node[font=\footnotesize] at (%.3f,%.3f) {%s};' % (x1 + 0.15, y1 - 0.35, t['inner'])
    b += r'\node[font=\footnotesize] at (%.3f,%.3f) {%s};' % (x2 + 0.05, y2 - 0.42, t['outer'])
    nx, ny = -sin(ang) * 0.8, cos(ang) * 0.8
    b += r'\draw[gray] (%.3f,%.3f) -- (%.3f,%.3f) (%.3f,%.3f) -- (%.3f,%.3f);' % (x1 - sin(ang) * 0.3, y1 + cos(ang) * 0.3, x1 + nx, y1 + ny, x2 - sin(ang) * 0.3, y2 + cos(ang) * 0.3, x2 + nx, y2 + ny)
    b += r'\draw[%s] (%.3f,%.3f) -- (%.3f,%.3f) node[midway,above left,inner sep=1pt] {%s};' % (DA, x1 + nx * 0.85, y1 + ny * 0.85, x2 + nx * 0.85, y2 + ny * 0.85, glab)
    xr = W + 0.6
    b += r'\draw[dashed,gray] (%.3f,%.3f) -- (%.3f,%.3f) (%.3f,%.3f) -- (%.3f,%.3f);' % (x1 + 0.2, y1, xr + 0.2, y1, x2 + 0.2, y2, xr + 0.2, y2)
    b += dimv(xr, y1, y2, hlab, 'right')
    b += r'\draw[thick,%s] (1.7,2.2) -- (0.1,2.2) node[left] {%s};' % (AR, t['ctr'])
    return T_(b)


def fig_chair(L, alab, clab, thlab, ang=35):
    t = TX[L]
    a, c = 1.5, 2.6
    b = r'\draw[line width=2pt] (0,-3.3) -- (0,0.7);'
    b += r'\draw[dashed] (0,0.7) -- (0,1.1) (0,-3.3) -- (0,-3.6);'
    b += r'\node[above,inner sep=2pt] at (0,1.1) {%s};' % t['axis']
    b += r'\draw[line width=1.5pt] (0,0.5) -- (%.3f,0.5);' % a
    b += r'\node[above,inner sep=3pt] at (%.3f,0.5) {%s};' % (a / 2, alab)
    ex, ey = a + c * sin(ang), 0.5 - c * cos(ang)
    b += r'\draw[dashed] (%.3f,0.5) -- (%.3f,%.3f);' % (a, a, ey - 0.4)
    b += r'\draw[thick] (%.3f,0.5) -- (%.3f,%.3f);' % (a, ex, ey)
    b += r'\node[right,inner sep=4pt] at (%.3f,%.3f) {%s};' % ((a + ex) / 2, (0.5 + ey) / 2 + 0.1, clab)
    b += anglearc(a, 0.5, -90, -90 + ang, 0.75, thlab, 1.05)
    b += r'\draw[thick,fill=gray!40] (%.3f,%.3f) rectangle (%.3f,%.3f);' % (ex - 0.25, ey - 0.35, ex + 0.25, ey)
    b += r'\draw[gray] (%.3f,%.3f) -- (%.3f,%.3f);' % (ex, ey - 0.35, ex, -3.0)
    b += dimh(0, ex, -2.85, '$r$')
    b += r'\draw[thick] (-1.0,-3.3) -- (1.0,-3.3);'
    return T_(b)


def fig_strap(L, thlab, ang=16):
    t = TX[L]
    Ls = 2.2
    b = hatch(-1.6, 1.6, 0)
    b += r'\node[above,inner sep=4pt] at (0,0.2) {%s};' % t['roof']
    ex, ey = Ls * sin(ang), -Ls * cos(ang)
    b += r'\draw[dashed] (0,0) -- (0,%.3f);' % (ey - 0.5)
    b += r'\draw[thick] (0,0) -- (%.3f,%.3f);' % (ex, ey)
    b += r'\draw[thick] (%.3f,%.3f) circle (0.22);' % (ex + 0.22 * sin(ang), ey - 0.22 * cos(ang))
    if ang < 12:
        ra = 1.5
        b += r'\draw (0,%.3f) arc[start angle=-90,end angle=%.2f,radius=%.2f];' % (-ra, -90 + ang, ra)
        b += r'\node[right,inner sep=2pt] at (%.3f,%.3f) {%s};' % (ra * sin(ang) + 0.04, -ra * cos(ang), thlab)
    else:
        b += anglearc(0, 0, -90, -90 + ang, 1.0, thlab, 1.3)
    b += r'\draw[thick,%s] (-0.6,-3.3) -- (-2.4,-3.3) node[left] {%s};' % (AR, t['ctr'])
    return T_(b)


def fig_plane(L, thlab, ang=28):
    t = TX[L]
    b = r'\begin{scope}[rotate=%.2f]' % ang
    b += r'\draw[line width=1.6pt] (-2.3,0) -- (2.3,0); \draw[thick,fill=white] (0,0) circle (0.28);'
    b += r'\draw[thick,%s] (0,0.28) -- (0,2.3);' % AR
    b += r'\end{scope}'
    lx, ly = -2.3 * sin(ang), 2.3 * cos(ang)
    b += r'\node[above left,inner sep=1pt] at (%.3f,%.3f) {%s};' % (lx, ly, t['lift'])
    b += r'\draw[dashed] (0,0) -- (0,2.4);'
    b += anglearc(0, 0, 90, 90 + ang, 1.3, thlab, 1.6)
    b += r'\draw[thick,%s] (0,-0.28) -- (0,-1.8) node[below] {%s};' % (AR, t['wt'])
    b += r'\draw[thick,%s] (-1.0,-2.1) -- (-2.7,-2.1) node[left] {%s};' % (AR, t['centre'])
    return T_(b)


def fig_loop(L, hlab, rlab, A='A', B='B', C='C'):
    t = TX[L]
    r = 1.15
    cx = 5.4
    b = r'\draw[gray] (-0.9,0) -- (7.6,0);'
    b += r'\draw[thick] (0,3.6) .. controls (0.9,0.3) and (1.8,0) .. (3.2,0) -- (7.4,0);'
    b += r'\draw[thick] (%.3f,%.3f) circle (%.3f);' % (cx, r, r)
    b += r'\fill (0,3.6) circle (0.09); \node[above right,inner sep=2pt] at (0,3.6) {%s};' % A
    b += r'\fill (%.3f,0) circle (1.6pt); \node[below,inner sep=3pt] at (%.3f,0) {%s};' % (cx, cx, B)
    b += r'\fill (%.3f,%.3f) circle (1.6pt); \node[above,inner sep=3pt] at (%.3f,%.3f) {%s};' % (cx, 2 * r, cx, 2 * r, C)
    b += r'\fill (%.3f,%.3f) circle (1pt); \draw[dashed] (%.3f,%.3f) -- (%.3f,%.3f) node[midway,above,inner sep=2pt] {%s};' % (cx, r, cx, r, cx + r, r, rlab)
    b += r'\draw[gray] (-0.1,3.6) -- (-0.75,3.6);'
    b += dimv(-0.6, 0, 3.6, hlab)
    return T_(b)


def fig_hump(L, rlab, dip=False, obj=None):
    t = TX[L]
    R = 3.0
    a = 22
    if not dip:
        cy = -R
        y0 = cy + R * cos(a)
        x0 = R * sin(a)
        b = r'\draw[thick] (-3.2,%.3f) -- (%.3f,%.3f) arc[start angle=%.2f,end angle=%.2f,radius=%.2f] -- (3.2,%.3f);' % (y0, -x0, y0, 90 + a, 90 - a, R, y0)
        b += r'\draw[thick,fill=white] (-0.75,0.15) rectangle (0.75,0.55); \draw[thick,fill=white] (-0.4,0.55) -- (-0.28,0.85) -- (0.32,0.85) -- (0.45,0.55);'
        b += r'\draw[thick,fill=white] (-0.45,0.14) circle (0.14) (0.45,0.14) circle (0.14);'
        b += r'\draw[dashed] (0,0) -- (0,%.3f) node[midway,right,inner sep=3pt] {%s};' % (cy, rlab)
        b += r'\fill (0,%.3f) circle (1.6pt); \node[below,inner sep=3pt] at (0,%.3f) {O};' % (cy, cy)
    else:
        cy = R
        y0 = cy - R * cos(a)
        x0 = R * sin(a)
        b = r'\draw[thick] (-3.2,%.3f) -- (%.3f,%.3f) arc[start angle=%.2f,end angle=%.2f,radius=%.2f] -- (3.2,%.3f);' % (y0, -x0, y0, 270 - a, 270 + a, R, y0)
        b += r'\begin{scope}[yshift=0.04cm]\draw[thick,fill=white] (-0.75,0.15) rectangle (0.75,0.55); \draw[thick,fill=white] (-0.4,0.55) -- (-0.28,0.85) -- (0.32,0.85) -- (0.45,0.55);'
        b += r'\draw[thick,fill=white] (-0.45,0.14) circle (0.14) (0.45,0.14) circle (0.14);\end{scope}'
        b += r'\draw[dashed] (0,0.9) -- (0,%.3f) node[midway,right,inner sep=3pt] {%s};' % (cy, rlab)
        b += r'\fill (0,%.3f) circle (1.6pt); \node[above,inner sep=3pt] at (0,%.3f) {O};' % (cy, cy)
    return T_(b)


def fig_pend(L, thlab, Llab, A='A', B='B', ang=55):
    Lg = 2.8
    if ang >= 80:
        b = hatch(-0.45, 0.45, 0.55) + r'\draw[thick] (0,0.55) -- (0,0); \fill (0,0) circle (1.8pt); \node[above right,inner sep=2pt] at (0.05,0.05) {O};'
    else:
        b = hatch(-1.2, 1.2, 0)
    ex, ey = -Lg * sin(ang), -Lg * cos(ang)
    b += r'\draw[dashed] (0,0) -- (%.3f,%.3f);' % (ex, ey)
    b += r'\draw[thick,fill=white] (%.3f,%.3f) circle (0.14);' % (ex, ey)
    b += r'\node[left,inner sep=4pt] at (%.3f,%.3f) {%s};' % (ex - 0.1, ey, A)
    b += r'\draw[thick] (0,0) -- (0,%.3f) node[midway,right,inner sep=3pt] {%s};' % (-Lg + 0.14, Llab)
    b += r'\fill (0,%.3f) circle (0.14); \node[below,inner sep=4pt] at (0,%.3f) {%s};' % (-Lg, -Lg - 0.1, B)
    b += r'\draw[dashed,gray] (%.3f,%.3f) arc[start angle=%.2f,end angle=%.2f,radius=%.2f];' % (ex, ey, 270 - ang, 270 + 25, Lg)
    if thlab:
        b += anglearc(0, 0, -90 - ang, -90, 0.8, thlab, 1.1)
    return T_(b)


def fig_coaster(L, hA, hC, rB, rC):
    t = TX[L]
    b = r'\draw[gray] (-1.2,0) -- (9.6,0);'
    b += r'\draw[thick] (0,4.0) .. controls (1.0,4.0) and (1.6,0) .. (3.0,0) .. controls (4.3,0) and (5.0,3.0) .. (6.4,3.0) .. controls (7.5,3.0) and (8.0,1.2) .. (9.2,1.0);'
    b += r'\fill (0,4.0) circle (0.09); \node[above,inner sep=3pt] at (0,4.0) {A};'
    b += r'\fill (3.0,0) circle (1.6pt); \node[below,inner sep=3pt] at (3.0,0) {B};'
    b += r'\fill (6.4,3.0) circle (1.6pt); \node[above,inner sep=3pt] at (6.4,3.0) {C};'
    b += r'\draw[gray] (-0.1,4.0) -- (-0.95,4.0);' + dimv(-0.8, 0, 4.0, hA)
    b += r'\draw[dashed,gray] (6.4,2.9) -- (6.4,0);' + dimv(6.4, 0, 2.9, hC, 'right')
    b += r'\node[align=center,font=\footnotesize] at (3.0,-0.8) {%s};' % rB
    b += r'\node[align=center,font=\footnotesize] at (6.4,3.75) {%s};' % rC
    return T_(b)


def fig_qpipe(L, rlab):
    b = r'\fill[gray!15] (0,3.0) arc[start angle=180,end angle=270,radius=3.0] -- (0,0) -- cycle;'
    b += r'\draw[thick] (-0.8,3.0) -- (0,3.0) arc[start angle=180,end angle=270,radius=3.0] -- (5.2,0);'
    b += r'\draw[thick] (0,3.0) -- (0,0) -- (3.0,0);'
    b += r'\fill (3.0,3.0) circle (1.6pt); \node[above right,inner sep=2pt] at (3.0,3.0) {O};'
    b += r'\draw[dashed] (3.0,3.0) -- (0,3.0); \draw[dashed] (3.0,3.0) -- (3.0,0) node[midway,right,inner sep=3pt] {%s};' % rlab
    b += r'\fill (0.12,3.12) circle (0.12); \node[above left,inner sep=3pt] at (0,3.1) {P};'
    b += r'\node[below,inner sep=3pt] at (3.0,0) {Q};'
    return T_(b)


def fig_humptrack(L, hlab, clab, rlab):
    b = r'\draw[gray] (-1.0,0) -- (8.2,0);'
    b += r'\draw[thick] (0,3.2) .. controls (0.8,0.4) and (1.6,0) .. (2.6,0) -- (3.3,0) .. controls (3.9,0) and (4.3,0.9) .. (5.0,0.9) .. controls (5.7,0.9) and (6.1,0) .. (6.7,0) -- (8.0,0);'
    b += r'\fill (0,3.2) circle (0.09); \node[above right,inner sep=2pt] at (0,3.2) {A};'
    b += r'\fill (5.0,0.9) circle (1.6pt); \node[above,inner sep=3pt] at (5.0,0.9) {C};'
    b += r'\draw[gray] (-0.1,3.2) -- (-0.75,3.2);' + dimv(-0.6, 0, 3.2, hlab)
    b += r'\draw[dashed,gray] (5.08,0.9) -- (7.7,0.9);' + dimv(7.5, 0, 0.9, clab, 'right')
    b += r'\node[font=\footnotesize] at (5.0,1.55) {%s};' % rlab
    return T_(b)


Q = []

# ======================================================================
#  source — MC（17）
# ======================================================================
# 1 鏈球在水平面上轉動
Q.append(mct(1, 'source',
    r'一名鏈球運動員握着鋼線的一端，令鋼線另一端的鏈球在水平面上以勻速率作圓周運動，鋼線稍為向下傾斜。不計空氣阻力。哪一個力提供鏈球所需的向心力？',
    r'A hammer thrower holds one end of a steel wire and whirls the hammer at the other end in a horizontal circle with uniform speed. The wire slopes slightly downwards. Neglect air resistance. Which force provides the centripetal force needed by the hammer?',
    ['鏈球的重量', '運動員沿鏈球運動方向的推力', '一個向外的離心力', '鋼線張力的水平分量'],
    ['the weight of the hammer', 'a push from the thrower along the direction of motion of the hammer', 'an outward centrifugal force', 'the horizontal component of the tension in the wire'],
    'D', r'鏈球只受重量及鋼線的張力。重量向下，不能提供水平方向指向圓心的力；張力沿鋼線指向運動員，其豎直分量與重量平衡，水平分量指向圓心，就是向心力。速率不變，沒有沿運動方向的力；「離心力」並不存在。',
    r'Only the weight and the tension in the wire act on the hammer. The weight acts downwards and cannot give a horizontal force towards the centre. The tension acts along the wire towards the thrower; its vertical component balances the weight and its horizontal component, towards the centre, is the centripetal force. The speed is constant, so there is no force along the motion; there is no real "centrifugal force".'))

# 2 儀表板上的手機
Q.append(mct(1, 'source',
    r'一輛汽車在水平路面上以勻速率轉彎。放在水平儀表板上的一部手機隨汽車轉彎而沒有滑動。哪一個力提供手機所需的向心力？',
    r'A car turns a bend on a level road with uniform speed. A mobile phone on the horizontal dashboard goes round the bend with the car without sliding. Which force provides the centripetal force needed by the phone?',
    ['儀表板對手機的（靜）摩擦力', '手機的重量', '儀表板對手機的正向反作用力', '手機對儀表板的摩擦力'],
    ['the (static) friction of the dashboard on the phone', 'the weight of the phone', 'the normal reaction of the dashboard on the phone', 'the friction of the phone on the dashboard'],
    'A', r'手機只在水平方向受儀表板的摩擦力，這個靜摩擦力指向彎道圓心，提供向心力。重量及正向反作用力都在豎直方向，互相平衡（B、C）；D 是作用在儀表板上的力，不是作用在手機上。',
    r'The only horizontal force on the phone is the friction from the dashboard; this static friction points towards the centre of the bend and provides the centripetal force. The weight and the normal reaction are vertical and balance each other (B, C); D acts on the dashboard, not on the phone.'))

# 3 拱橋頂合力
Q.append(mct(1, 'source',
    r'一輛質量為 $m$ 的汽車以速率 $v$ 駛過拱橋的最高點，拱橋頂部可視為半徑 $r$ 的圓弧。路面對汽車的正向反作用力為 $R$。以下哪一條式子正確？（忽略空氣阻力及汽車前進方向的力）',
    r'A car of mass $m$ passes the highest point of a hump-backed bridge with speed $v$. The top of the bridge can be treated as a circular arc of radius $r$. The normal reaction of the road on the car is $R$. Which equation is correct? (Neglect air resistance and the forces along the direction of travel.)',
    [r'$mg-R=\dfrac{mv^2}{r}$', r'$R-mg=\dfrac{mv^2}{r}$', r'$R+mg=\dfrac{mv^2}{r}$', r'$R=mg$'],
    [r'$mg-R=\dfrac{mv^2}{r}$', r'$R-mg=\dfrac{mv^2}{r}$', r'$R+mg=\dfrac{mv^2}{r}$', r'$R=mg$'],
    'A', r'在最高點，圓心在汽車下方，向心力向下：合力 $=mg-R=\dfrac{mv^2}{r}$。B 是凹位最低點的式子；C 把 $R$ 當作向下；D 忽略了汽車有向心加速度。',
    r'At the top, the centre is below the car, so the net force is downwards: $mg-R=\dfrac{mv^2}{r}$. B is the equation for the bottom of a dip; C takes $R$ as downwards; D ignores the centripetal acceleration.'))

# 4 碗內小球受力
Q.append(mct(2, 'source',
    r'一個小球在一個光滑半球形碗的內壁上沿水平圓周作勻速圓周運動（見下圖）。不計空氣阻力。以下哪一項正確列出作用於小球的所有力？',
    r'A small ball moves with uniform speed in a horizontal circle on the inner surface of a smooth hemispherical bowl (see the figure). Neglect air resistance. Which of the following correctly lists all the forces acting on the ball?',
    ['重量和碗的正向反作用力', '重量、碗的正向反作用力和向心力', '重量、碗的正向反作用力和摩擦力', '重量和向心力'],
    ['weight and the normal reaction of the bowl', 'weight, the normal reaction of the bowl and the centripetal force', 'weight, the normal reaction of the bowl and friction', 'weight and the centripetal force'],
    'A', r'碗光滑，沒有摩擦力。小球只受重量及沿半徑指向 O 的正向反作用力；兩者的合力（即正向反作用力的水平分量）就是向心力。向心力不是額外的力，所以 B、D 錯。',
    r'The bowl is smooth, so there is no friction. Only the weight and the normal reaction (along the radius towards O) act; their resultant (the horizontal component of the normal reaction) is the centripetal force. The centripetal force is not an extra force, so B and D are wrong.',
    **figs(fig_bowl, '$R$', r'$\theta$', cap=False)))

# 5 小孔圓盤求速率
m5, M5, r5 = 0.15, 0.60, 0.40
v5 = math.sqrt(M5 * G * r5 / m5)
Q.append(mcn(2, 'source',
    r'一個質量為 0.15 kg 的小圓盤放在光滑水平桌面上，以輕繩穿過桌面中央的小孔連接一個質量為 0.60 kg 的懸掛重物（見下圖）。圓盤繞小孔作半徑 0.40 m 的勻速圓周運動，而重物保持靜止。圓盤的速率是多少？' + GZ,
    r'A small puck of mass 0.15 kg on a smooth horizontal table is joined by a light string through a small hole at the centre of the table to a hanging mass of 0.60 kg (see the figure). The puck moves in a uniform circle of radius 0.40 m about the hole while the hanging mass stays at rest. What is the speed of the puck?' + GE,
    v5, [(math.sqrt(m5 * G * r5 / M5), '把兩個質量對調', 'swaps the two masses'),
         (M5 * G * r5 / m5, '漏了開方', 'forgets the square root'),
         (math.sqrt(M5 * G / (m5 * r5)), '用了 $\\sqrt{Mg/(mr)}$，即誤以為 $T=mv^2r$', 'uses $\\sqrt{Mg/(mr)}$, i.e. wrongly takes $T=mv^2r$')],
    MS, r'張力 $T=Mg=0.60\times9.81=%s$ N 提供向心力：$\dfrac{mv^2}{r}=Mg$，$v=\sqrt{\dfrac{Mgr}{m}}=\sqrt{\dfrac{%s\times0.40}{0.15}}=%s$ m s$^{-1}$' % (sf(M5 * G), sf(M5 * G), sf(v5)),
    r'Tension $T=Mg=0.60\times9.81=%s$ N provides the centripetal force: $\dfrac{mv^2}{r}=Mg$, $v=\sqrt{\dfrac{Mgr}{m}}=\sqrt{\dfrac{%s\times0.40}{0.15}}=%s$ m s$^{-1}$' % (sf(M5 * G), sf(M5 * G), sf(v5)),
    **figs(fig_hole, '0.15 kg', '0.60 kg', '0.40 m', cap=False)))

# 6 小孔圓盤逆求半徑
m6, M6, v6 = 0.20, 0.50, 2.5
r6 = m6 * v6 ** 2 / (M6 * G)
Q.append(mcn(2, 'source',
    r'一個質量為 0.20 kg 的小圓盤在光滑水平桌面上，以輕繩穿過桌面中央的小孔連接一個質量為 0.50 kg 的懸掛重物。圓盤以速率 2.5 m s$^{-1}$ 繞小孔作勻速圓周運動，而重物保持靜止。圓盤的圓周運動半徑是多少？' + GZ,
    r'A small puck of mass 0.20 kg on a smooth horizontal table is joined by a light string through a small hole at the centre of the table to a hanging mass of 0.50 kg. The puck moves in a uniform circle about the hole with speed 2.5 m s$^{-1}$ while the hanging mass stays at rest. What is the radius of the circular motion of the puck?' + GE,
    r6, [(m6 * v6 / (M6 * G), '用了 $mv$ 而不是 $mv^2$', 'uses $mv$ instead of $mv^2$'),
         (M6 * v6 ** 2 / (m6 * G), '把兩個質量對調', 'swaps the two masses'),
         (m6 * v6 ** 2 / M6, '漏了 $g$，把質量當作力', 'omits $g$, treating mass as force')],
    'm', r'$Mg=\dfrac{mv^2}{r}$，$r=\dfrac{mv^2}{Mg}=\dfrac{0.20\times2.5^2}{0.50\times9.81}=%s$ m' % sf(r6),
    r'$Mg=\dfrac{mv^2}{r}$, $r=\dfrac{mv^2}{Mg}=\dfrac{0.20\times2.5^2}{0.50\times9.81}=%s$ m' % sf(r6)))

# 7 碗內小球向心力
m7, th7 = 0.25, 55
Fc7 = m7 * G * tan(th7)
Q.append(mcn(2, 'source',
    r'一個質量為 0.25 kg 的小球在光滑半球形碗的內壁上沿水平圓周作勻速圓周運動。碗的球心為 O，連接 O 與小球的直線與豎直線成 $55^\circ$（見下圖，$\theta=55^\circ$）。作用於小球的向心力是多少？' + GZ,
    r'A small ball of mass 0.25 kg moves with uniform speed in a horizontal circle on the inner surface of a smooth hemispherical bowl. The centre of the bowl is O and the line joining O and the ball makes $55^\circ$ with the vertical (see the figure, $\theta=55^\circ$). What is the centripetal force acting on the ball?' + GE,
    Fc7, [(m7 * G * sin(th7), '用了 $mg\\sin55^\\circ$', 'uses $mg\\sin55^\\circ$'),
          (m7 * G * cos(th7), '用了 $mg\\cos55^\\circ$', 'uses $mg\\cos55^\\circ$'),
          (m7 * G / tan(th7), '用了 $\\dfrac{mg}{\\tan55^\\circ}$，把角度當作與水平所成的角', 'uses $\\dfrac{mg}{\\tan55^\\circ}$, taking the angle from the horizontal')],
    'N', r'正向反作用力 $N$ 沿半徑指向 O：$N\cos55^\circ=mg$，向心力 $=N\sin55^\circ=mg\tan55^\circ=0.25\times9.81\times\tan55^\circ=%s$ N' % sf(Fc7),
    r'The normal reaction $N$ acts along the radius towards O: $N\cos55^\circ=mg$; centripetal force $=N\sin55^\circ=mg\tan55^\circ=0.25\times9.81\times\tan55^\circ=%s$ N' % sf(Fc7),
    **figs(fig_bowl, '$R$', r'$\theta$', th=55, cap=False)))

# 8 碗內小球速率（難）
R8, th8 = 0.50, 60
r8 = R8 * sin(th8)
v8 = math.sqrt(G * r8 * tan(th8))
Q.append(mcn(3, 'source',
    r'一個小球在半徑 0.50 m 的光滑半球形碗的內壁上沿水平圓周作勻速圓周運動。連接碗的球心 O 與小球的直線與豎直線成 $60^\circ$。小球的速率是多少？' + GZ,
    r'A small ball moves with uniform speed in a horizontal circle on the inner surface of a smooth hemispherical bowl of radius 0.50 m. The line joining the centre O of the bowl and the ball makes $60^\circ$ with the vertical. What is the speed of the ball?' + GE,
    v8, [(math.sqrt(G * R8 * tan(th8)), '以碗的半徑 0.50 m 當作圓周運動的半徑', 'takes the bowl radius 0.50 m as the radius of the circle'),
         (math.sqrt(G * r8 / tan(th8)), '用了 $\\dfrac{1}{\\tan60^\\circ}$', 'uses $\\dfrac{1}{\\tan60^\\circ}$'),
         (math.sqrt(G * R8 * cos(th8) * tan(th8)), '以 $R\\cos60^\\circ$ 當作圓周運動的半徑', 'takes $R\\cos60^\\circ$ as the radius of the circle')],
    MS, r'圓周半徑 $r=0.50\sin60^\circ=%s$ m；$mg\tan60^\circ=\dfrac{mv^2}{r}$，$v=\sqrt{gr\tan60^\circ}=\sqrt{9.81\times%s\times\tan60^\circ}=%s$ m s$^{-1}$' % (sf(r8), sf(r8), sf(v8)),
    r'Radius of circle $r=0.50\sin60^\circ=%s$ m; $mg\tan60^\circ=\dfrac{mv^2}{r}$, $v=\sqrt{gr\tan60^\circ}=\sqrt{9.81\times%s\times\tan60^\circ}=%s$ m s$^{-1}$' % (sf(r8), sf(r8), sf(v8))))

# 9 判斷題：水平路面轉彎
oz, oe = o3('1', '2', '12', '13')
Q.append(mct(2, 'source',
    r'一輛汽車在水平路面上以勻速率轉彎。以下哪些陳述是正確的？\\(1) 路面對輪胎的摩擦力提供汽車所需的向心力。\\(2) 汽車的速率不變，所以作用於汽車的合力為零。\\(3) 汽車除了受摩擦力外，還受一個額外的向心力。',
    r'A car turns a bend on a level road with uniform speed. Which of the following statements is/are correct?\\(1) The friction of the road on the tyres provides the centripetal force needed by the car.\\(2) As the speed of the car is constant, the net force on the car is zero.\\(3) Besides friction, an extra centripetal force acts on the car.',
    oz, oe, 'A', r'(1) 正確。(2) 錯：速度方向不斷改變，有向心加速度，合力不為零（指向圓心）。(3) 錯：向心力就是摩擦力，不是額外的力。',
    r'(1) is correct. (2) is wrong: the direction of the velocity keeps changing, so there is a centripetal acceleration and the net force (towards the centre) is not zero. (3) is wrong: the centripetal force is the friction itself, not an extra force.'))

# 10 太空人訓練離心機
m10, r10, T10 = 70, 8.0, 2.0
a10 = 4 * PI ** 2 * r10 / T10 ** 2
F10 = m10 * a10
Q.append(mcn(2, 'source',
    r'在太空人訓練用的離心機中，太空人坐在橫臂末端的座艙內，與轉軸相距 8.0 m，橫臂在水平面上每 2.0 s 轉一圈。太空人的質量為 70 kg。座椅椅背對太空人的水平推力是多少？',
    r'In an astronaut-training centrifuge, an astronaut sits in a capsule at the end of an arm, 8.0 m from the axis. The arm turns in a horizontal plane, making one revolution every 2.0 s. The mass of the astronaut is 70 kg. What is the horizontal push of the seat back on the astronaut?',
    F10, [(m10 * r10 * (1 / T10) ** 2, '把每秒的轉數 0.5 當作角速度', 'takes the number of revolutions per second, 0.5, as the angular speed'),
          (m10 * r10 * T10 ** 2, '把周期 2.0 s 當作角速度', 'takes the period 2.0 s as the angular speed'),
          (m10 * r10 * PI ** 2 / T10 ** 2 * 1, '用了 $\\omega=\\pi/T$', 'uses $\\omega=\\pi/T$')],
    'N', r'$\omega=\dfrac{2\pi}{2.0}=\pi$ rad s$^{-1}$；$F=m\omega^2r=70\times\pi^2\times8.0=%s$ N' % Fm(F10),
    r'$\omega=\dfrac{2\pi}{2.0}=\pi$ rad s$^{-1}$; $F=m\omega^2r=70\times\pi^2\times8.0=%s$ N' % Fm(F10)))

# 11 判斷題：繩長減半
oz, oe = o3('1', '2', '13', '23')
Q.append(mct(3, 'source',
    r'一塊小石繫於輕繩一端，在光滑水平桌面上繞繩的另一端作勻速圓周運動，繩的張力為 $T$。現把繩長減半。以下哪些陳述是正確的？\\(1) 若周期保持不變，張力變為 $\dfrac{T}{2}$。\\(2) 若速率保持不變，張力變為 $\dfrac{T}{2}$。\\(3) 若速率保持不變，小石的向心加速度加倍。',
    r'A small stone tied to one end of a light string moves in a uniform circle about the other end of the string on a smooth horizontal table. The tension in the string is $T$. The length of the string is now halved. Which of the following statements is/are correct?\\(1) If the period stays the same, the tension becomes $\dfrac{T}{2}$.\\(2) If the speed stays the same, the tension becomes $\dfrac{T}{2}$.\\(3) If the speed stays the same, the centripetal acceleration of the stone is doubled.',
    oz, oe, 'C', r'(1) 周期不變即 $\omega$ 不變，$T=m\omega^2r$，$r$ 減半，張力減半，正確。(2) 速率不變，$T=\dfrac{mv^2}{r}$，$r$ 減半，張力加倍，錯。(3) $a=\dfrac{v^2}{r}$ 加倍，正確。',
    r'(1) Same period means same $\omega$; $T=m\omega^2r$, so halving $r$ halves the tension: correct. (2) Same speed: $T=\dfrac{mv^2}{r}$, halving $r$ doubles the tension: wrong. (3) $a=\dfrac{v^2}{r}$ is doubled: correct.'))

# 12 兩質量同一繩：張力比（難）
Q.append(mct(3, 'source',
    r'兩個質量同為 $m$ 的小球 A 和 B 以兩段輕繩連接在固定點 O，在光滑水平桌面上一同繞 O 作勻速圓周運動，O、A、B 保持在同一直線上（見下圖）。OA $=$ AB。繩 OA 的張力與繩 AB 的張力之比是多少？',
    r'Two small balls A and B, each of mass $m$, are joined by two light strings to a fixed point O. They move together in uniform circles about O on a smooth horizontal table, with O, A and B always in a straight line (see the figure). OA $=$ AB. What is the ratio of the tension in string OA to the tension in string AB?',
    ['1 : 2', '2 : 1', '2 : 3', '3 : 2'], ['1 : 2', '2 : 1', '2 : 3', '3 : 2'],
    'D', r'設 OA $=r$，兩球角速度相同。B：$T_{AB}=m\omega^2(2r)$。A：$T_{OA}-T_{AB}=m\omega^2r$，所以 $T_{OA}=3m\omega^2r$。比例 $=3:2$。A 只比較兩球各自所需的向心力；B 是把 A 的比例倒轉；C 是把答案倒轉。',
    r'Let OA $=r$; both balls have the same $\omega$. For B: $T_{AB}=m\omega^2(2r)$. For A: $T_{OA}-T_{AB}=m\omega^2r$, so $T_{OA}=3m\omega^2r$. Ratio $=3:2$. A only compares the centripetal forces needed by each ball; B inverts that; C inverts the answer.',
    **figs(fig_two, '$r$', '$r$', '$m$', '$m$', cap=False)))

# 13 轉盤硬幣逆求半徑
f13, m13, T13 = 0.030, 0.012, 1.2
w13 = 2 * PI / T13
r13 = f13 / (m13 * w13 ** 2)
Q.append(mcn(2, 'source',
    r'一枚質量為 12 g 的硬幣放在水平轉盤上，轉盤每 1.2 s 轉一圈，硬幣隨轉盤轉動而沒有滑動。轉盤對硬幣的摩擦力為 0.030 N。硬幣與轉軸相距多遠？',
    r'A coin of mass 12 g is placed on a horizontal turntable which makes one revolution every 1.2 s. The coin turns with the turntable without slipping. The friction of the turntable on the coin is 0.030 N. How far is the coin from the axis?',
    r13 * 100, [(f13 / (m13 * (1 / T13) ** 2) * 100, '把每秒的轉數 $\\dfrac{1}{1.2}$ 當作角速度', 'takes the number of revolutions per second, $\\dfrac{1}{1.2}$, as $\\omega$'),
                (f13 / (m13 * (2 * PI * T13) ** 2) * 100, '用了 $\\omega=2\\pi T$', 'uses $\\omega=2\\pi T$'),
                (f13 / (m13 * w13) * 100, '漏了 $\\omega$ 的平方', 'forgets to square $\\omega$')],
    'cm', r'$\omega=\dfrac{2\pi}{1.2}=%s$ rad s$^{-1}$；$f=m\omega^2r$，$r=\dfrac{0.030}{0.012\times%s^2}=%s$ m $=%s$ cm' % (sf(w13), sf(w13), sf(r13), sf(r13 * 100)),
    r'$\omega=\dfrac{2\pi}{1.2}=%s$ rad s$^{-1}$; $f=m\omega^2r$, $r=\dfrac{0.030}{0.012\times%s^2}=%s$ m $=%s$ cm' % (sf(w13), sf(w13), sf(r13), sf(r13 * 100))))

# 14 飛機傾斜轉彎：向心力
m14, th14 = 800, 30
F14 = m14 * G * tan(th14)
Q.append(mcn(2, 'source',
    r'一架質量為 800 kg 的小型飛機在水平面上以勻速率轉彎，機翼與水平成 $30^\circ$。升力垂直於機翼。不計其他水平方向的力，飛機所受的向心力是多少？' + GZ,
    r'A light aircraft of mass 800 kg turns in a horizontal circle with uniform speed, with its wings at $30^\circ$ to the horizontal. The lift is perpendicular to the wings. Neglecting other horizontal forces, what is the centripetal force on the aircraft?' + GE,
    F14, [(m14 * G * sin(th14), '用了 $mg\\sin30^\\circ$（以為升力等於 $mg$）', 'uses $mg\\sin30^\\circ$ (taking lift as $mg$)'),
          (m14 * G * cos(th14), '用了 $mg\\cos30^\\circ$', 'uses $mg\\cos30^\\circ$'),
          (m14 * G / tan(th14), '用了 $\\dfrac{mg}{\\tan30^\\circ}$', 'uses $\\dfrac{mg}{\\tan30^\\circ}$')],
    'N', r'升力 $L$：$L\cos30^\circ=mg$，向心力 $=L\sin30^\circ=mg\tan30^\circ=800\times9.81\times\tan30^\circ=%s$ N' % sf(F14),
    r'Lift $L$: $L\cos30^\circ=mg$; centripetal force $=L\sin30^\circ=mg\tan30^\circ=800\times9.81\times\tan30^\circ=%s$ N' % sf(F14),
    **figs(fig_plane, r'$30^\circ$', ang=30, cap=False)))

# 15 石頭繩張力
m15, v15, r15 = 0.25, 4.0, 0.80
T15 = m15 * v15 ** 2 / r15
Q.append(mcn(1, 'source',
    r'一塊質量為 0.25 kg 的小石繫於一條長 0.80 m 的輕繩一端，在光滑水平桌面上繞繩的另一端以速率 4.0 m s$^{-1}$ 作勻速圓周運動。繩的張力是多少？',
    r'A small stone of mass 0.25 kg is tied to one end of a light string of length 0.80 m. It moves in a uniform circle about the other end of the string on a smooth horizontal table with speed 4.0 m s$^{-1}$. What is the tension in the string?',
    T15, [(m15 * v15 / r15, '用了 $\\dfrac{mv}{r}$', 'uses $\\dfrac{mv}{r}$'),
          (m15 * v15 ** 2 * r15, '用了 $mv^2r$', 'uses $mv^2r$'),
          (m15 * v15 ** 2 / r15 + m15 * G, '把重量也加進張力（但桌面光滑，重量由桌面承托）', 'adds the weight to the tension (but the weight is supported by the table)')],
    'N', r'$T=\dfrac{mv^2}{r}=\dfrac{0.25\times4.0^2}{0.80}=%s$ N' % sf(T15),
    r'$T=\dfrac{mv^2}{r}=\dfrac{0.25\times4.0^2}{0.80}=%s$ N' % sf(T15)))

# 16 轉台上的人：摩擦力方向
Q.append(mct(1, 'source',
    r'一名小孩站在遊樂場一個以勻角速度轉動的水平轉台上，隨轉台轉動而沒有滑動。轉台對小孩的摩擦力的方向是怎樣的？',
    r'A child stands on a horizontal platform in a playground that rotates with uniform angular speed. The child turns with the platform without slipping. What is the direction of the friction of the platform on the child?',
    ['沿速度方向', '與速度方向相反', '沿半徑向外', '沿半徑指向轉軸'],
    ['along the direction of the velocity', 'opposite to the velocity', 'along the radius, outwards', 'along the radius, towards the axis'],
    'D', r'小孩作勻速圓周運動，合力須指向圓心。豎直方向重量與正向反作用力平衡，所以摩擦力就是向心力，沿半徑指向轉軸。速率不變，所以沒有沿切線方向的摩擦力。',
    r'The child moves in a uniform circle, so the net force must point to the centre. Vertically, weight and normal reaction balance, so the friction is the centripetal force, along the radius towards the axis. The speed is constant, so there is no tangential friction.'))

# 17 太空站旋轉環：沿輪輻爬向中心（難）
m17, r17, r17b = 60, 150, 50
w17 = math.sqrt(G / r17)
N17 = m17 * w17 ** 2 * r17b
Q.append(mcn(3, 'source',
    r'一個太空站的生活艙是一個半徑為 150 m 的圓環，繞中心軸勻速轉動，使站在圓環外壁（「地板」）上的太空人所受的正向反作用力等於他在地球表面的重量。一名質量為 60 kg 的太空人沿一條輪輻爬向中心軸，停在與軸相距 50 m 的平台上，平台隨太空站轉動。平台對他的正向反作用力是多少？' + GZ,
    r'The living module of a space station is a ring of radius 150 m rotating uniformly about its central axis, so that the normal reaction on an astronaut standing on the outer wall (the "floor") equals his weight on the Earth’s surface. An astronaut of mass 60 kg climbs along a spoke towards the axis and stops on a platform 50 m from the axis, which rotates with the station. What is the normal reaction of the platform on him?' + GE,
    N17, [(m17 * G, '以為正向反作用力不變', 'assumes the normal reaction is unchanged'),
          (m17 * G * r17 / r17b, '以為速率不變（$N\\propto\\dfrac{1}{r}$）', 'assumes the speed is unchanged ($N\\propto\\dfrac{1}{r}$)'),
          (m17 * G * (r17b / r17) ** 2, '以為 $N\\propto r^2$', 'assumes $N\\propto r^2$')],
    'N', r'整個太空站的角速度相同：在外壁 $m\omega^2(150)=mg$。在平台 $N=m\omega^2(50)=\dfrac{50}{150}mg=\dfrac{60\times9.81}{3}=%s$ N' % sf(N17),
    r'The whole station has the same angular speed: at the outer wall $m\omega^2(150)=mg$. On the platform $N=m\omega^2(50)=\dfrac{50}{150}mg=\dfrac{60\times9.81}{3}=%s$ N' % sf(N17)))

# ======================================================================
#  source — SQ（10）
# ======================================================================
m, M, r = 0.12, 0.40, 0.35
v = math.sqrt(M * G * r / m)
Q.append(SQ(2, 'source',
    r'圖 1 顯示一個質量為 0.12 kg 的小圓盤放在光滑水平桌面上，以輕繩穿過桌面中央光滑的小孔，連接一個質量為 0.40 kg 的懸掛重物。圓盤繞小孔作半徑 0.35 m 的勻速圓周運動，懸掛重物保持靜止。' + GZ,
    r'Figure 1 shows a small puck of mass 0.12 kg on a smooth horizontal table. A light string attached to the puck passes through a smooth small hole at the centre of the table and supports a hanging mass of 0.40 kg. The puck moves in a uniform circle of radius 0.35 m about the hole while the hanging mass stays at rest.' + GE,
    [P(2, 3, r'解釋為何繩對圓盤的拉力等於懸掛重物的重量。', r'Explain why the pull of the string on the puck equals the weight of the hanging mass.',
       r'懸掛重物靜止，合力為零，所以繩的張力 $T=Mg$。 \quad 1\\ 繩是輕繩而小孔光滑，繩各處張力相同，所以繩以同樣大小的力拉圓盤。 \quad 1',
       r'The hanging mass is at rest, so the net force on it is zero and the tension $T=Mg$. \quad 1\\ The string is light and the hole is smooth, so the tension is the same throughout and the string pulls the puck with the same force. \quad 1', '1+1'),
     P(2, 3, r'求圓盤的速率。', r'Find the speed of the puck.',
       r'$Mg=\dfrac{mv^2}{r}$：$0.40\times9.81=\dfrac{0.12v^2}{0.35}$ \quad 1M\\ $v=%s$ m s$^{-1}$ \quad 1A' % sf(v),
       r'$Mg=\dfrac{mv^2}{r}$: $0.40\times9.81=\dfrac{0.12v^2}{0.35}$ \quad 1M\\ $v=%s$ m s$^{-1}$ \quad 1A' % sf(v), '1M+1A'),
     P(2, 3, r'圓盤的速率突然稍為增加。預測懸掛重物最初會怎樣移動，並加以解釋。', r'The speed of the puck suddenly increases slightly. Predict how the hanging mass moves at first. Explain your answer.',
       r'在新的速率下，所需向心力 $\dfrac{mv^2}{r}$ 大於繩的張力 $Mg$，圓盤會向外移動（半徑增大）。 \quad 1\\ 所以繩把懸掛重物向上拉，重物上升。 \quad 1',
       r'At the new speed the centripetal force needed, $\dfrac{mv^2}{r}$, is larger than the tension $Mg$, so the puck moves outwards (the radius increases). \quad 1\\ So the string pulls the hanging mass up and it rises. \quad 1', '1+1')],
    **figs(fig_hole, '0.12 kg', '0.40 kg', '0.35 m')))

R, th, m = 0.30, 50, 0.10
Fc = m * G * tan(th)
rr = R * sin(th)
w = math.sqrt(G / (R * cos(th)))
Tp = 2 * PI / w
Q.append(SQ(3, 'source',
    r'圖 1 顯示一個質量為 0.10 kg 的小球在一個半徑 $R=0.30$ m 的光滑半球形碗的內壁上沿水平圓周作勻速圓周運動。碗的球心為 O，連接 O 與小球的直線與豎直線成 $\theta=50^\circ$。' + GZ,
    r'Figure 1 shows a small ball of mass 0.10 kg moving with uniform speed in a horizontal circle on the inner surface of a smooth hemispherical bowl of radius $R=0.30$ m. The centre of the bowl is O and the line joining O and the ball makes $\theta=50^\circ$ with the vertical.' + GE,
    [P(1, 2, r'寫出作用於小球的力。', r'State the forces acting on the ball.',
       r'重量（向下）及碗的正向反作用力（沿半徑指向 O）。 \quad 1', r'Weight (downwards) and the normal reaction of the bowl (along the radius towards O). \quad 1', '1'),
     P(2, 3, r'證明作用於小球的向心力等於 $mg\tan\theta$，並求其數值。', r'Show that the centripetal force on the ball equals $mg\tan\theta$ and find its value.',
       r'$N\cos\theta=mg$，向心力 $=N\sin\theta=mg\tan\theta$ \quad 1M\\ $=0.10\times9.81\times\tan50^\circ=%s$ N \quad 1A' % sf(Fc),
       r'$N\cos\theta=mg$, centripetal force $=N\sin\theta=mg\tan\theta$ \quad 1M\\ $=0.10\times9.81\times\tan50^\circ=%s$ N \quad 1A' % sf(Fc), '1M+1A'),
     P(3, 4, r'求小球的運動周期。', r'Find the period of the motion of the ball.',
       r'圓周半徑 $r=R\sin50^\circ=%s$ m \quad 1M\\ $mg\tan50^\circ=m\omega^2r$，$\omega=\sqrt{\dfrac{9.81\times\tan50^\circ}{%s}}=%s$ rad s$^{-1}$ \quad 1M\\ 周期 $=\dfrac{2\pi}{\omega}=%s$ s \quad 1A' % (sf(rr), sf(rr), sf(w), sf(Tp)),
       r'Radius of circle $r=R\sin50^\circ=%s$ m \quad 1M\\ $mg\tan50^\circ=m\omega^2r$, $\omega=\sqrt{\dfrac{9.81\times\tan50^\circ}{%s}}=%s$ rad s$^{-1}$ \quad 1M\\ Period $=\dfrac{2\pi}{\omega}=%s$ s \quad 1A' % (sf(rr), sf(rr), sf(w), sf(Tp)), '1M+1M+1A'),
     P(2, 3, r'小球的速率增加後，在碗內另一個水平圓周上作勻速圓周運動。這個新圓周比原來的高還是低？解釋你的答案。', r'The ball speeds up and then moves in a uniform circle at another level in the bowl. Is the new circle higher or lower than before? Explain your answer.',
       r'較高。 \quad 1\\ 由 $N\cos\theta=mg$ 及 $N\sin\theta=m\omega^2(R\sin\theta)$ 得 $\cos\theta=\dfrac{g}{\omega^2R}$；轉得較快（$\omega$ 較大）時 $\cos\theta$ 較小，$\theta$ 較大，小球在碗內位置較高。 \quad 1',
       r'Higher. \quad 1\\ From $N\cos\theta=mg$ and $N\sin\theta=m\omega^2(R\sin\theta)$, $\cos\theta=\dfrac{g}{\omega^2R}$; moving faster (larger $\omega$) gives a smaller $\cos\theta$, a larger $\theta$, so the ball rides higher in the bowl. \quad 1', '1+1')],
    **figs(fig_bowl, r'$R$', r'$\theta$')))

m, v, r = 1250, 14, 50
f = m * v ** 2 / r
Q.append(SQ(1, 'source',
    r'一輛質量為 1250 kg 的汽車在水平路面上以勻速率 14 m s$^{-1}$ 沿半徑 50 m 的彎道轉彎。',
    r'A car of mass 1250 kg goes round a bend of radius 50 m on a level road at a uniform speed of 14 m s$^{-1}$.',
    [P(1, 2, r'寫出提供汽車所需向心力的力。', r'Name the force that provides the centripetal force needed by the car.',
       r'路面對輪胎的（側向）摩擦力 \quad 1', r'The (sideways) friction of the road on the tyres \quad 1', '1'),
     P(2, 3, r'求這個力的大小。', r'Find the magnitude of this force.',
       r'$f=\dfrac{mv^2}{r}=\dfrac{1250\times14^2}{50}$ \quad 1M\\ $=%s$ N \quad 1A' % sf(f),
       r'$f=\dfrac{mv^2}{r}=\dfrac{1250\times14^2}{50}$ \quad 1M\\ $=%s$ N \quad 1A' % sf(f), '1M+1A'),
     P(2, 3, r'汽車在彎道上突然駛上一大片油漬，路面與輪胎之間的摩擦力變為零。從上俯視，描述汽車隨後的運動，並加以解釋。', r'On the bend, the car suddenly runs onto a large oil patch and the friction between the road and the tyres becomes zero. Describe the subsequent motion of the car as seen from above. Explain your answer.',
       r'汽車沿駛上油漬那一點的切線方向作直線運動。 \quad 1\\ 水平方向沒有合力（沒有向心力），根據牛頓第一定律，汽車保持那一刻的速度（方向沿切線）。 \quad 1',
       r'The car moves in a straight line along the tangent at the point where it meets the oil. \quad 1\\ There is no net horizontal force (no centripetal force), so by Newton’s first law the car keeps the velocity it had at that instant (along the tangent). \quad 1', '1+1')]))

m, r, T = 75, 9.0, 2.4
w = 2 * PI / T
a = w ** 2 * r
Fh, Fv = m * a, m * G
Fs = math.hypot(Fh, Fv)
Q.append(SQ(3, 'source',
    r'在太空人訓練用的離心機中，一名質量為 75 kg 的太空人坐在橫臂末端的座艙內，與豎直轉軸相距 9.0 m。橫臂在水平面上勻速轉動，每 2.4 s 轉一圈。座椅對太空人施加一個水平推力及一個豎直承托力。' + GZ,
    r'In an astronaut-training centrifuge, an astronaut of mass 75 kg sits in a capsule at the end of an arm, 9.0 m from the vertical axis. The arm rotates uniformly in a horizontal plane, making one revolution every 2.4 s. The seat exerts a horizontal push and a vertical supporting force on the astronaut.' + GE,
    [P(2, 3, r'求太空人的向心加速度。', r'Find the centripetal acceleration of the astronaut.',
       r'$\omega=\dfrac{2\pi}{2.4}=%s$ rad s$^{-1}$ \quad 1M\\ $a=\omega^2r=%s$ m s$^{-2}$ \quad 1A' % (sf(w), sf(a)),
       r'$\omega=\dfrac{2\pi}{2.4}=%s$ rad s$^{-1}$ \quad 1M\\ $a=\omega^2r=%s$ m s$^{-2}$ \quad 1A' % (sf(w), sf(a)), '1M+1A'),
     P(1, 2, r'這個加速度是 $g$ 的多少倍？', r'How many times $g$ is this acceleration?',
       r'$\dfrac{%s}{9.81}=%s$ 倍 \quad 1A' % (sf(a), sf(a / G)), r'$\dfrac{%s}{9.81}=%s$ times \quad 1A' % (sf(a), sf(a / G)), '1A'),
     P(3, 4, r'求座椅對太空人的總作用力的大小。', r'Find the magnitude of the total force exerted by the seat on the astronaut.',
       r'水平推力 $=ma=75\times%s=%s$ N \quad 1M\\ 豎直承托力 $=mg=%s$ N \quad 1M\\ 總作用力 $=\sqrt{%s^2+%s^2}=%s$ N \quad 1A' % (sf(a), sf(Fh), sf(Fv), sf(Fh), sf(Fv), sf(Fs)),
       r'Horizontal push $=ma=75\times%s=%s$ N \quad 1M\\ Vertical support $=mg=%s$ N \quad 1M\\ Total force $=\sqrt{%s^2+%s^2}=%s$ N \quad 1A' % (sf(a), sf(Fh), sf(Fv), sf(Fh), sf(Fv), sf(Fs)), '1M+1M+1A')]))

mb, rb = 0.025, 0.60
Ms = [0.050, 0.100, 0.150, 0.200]
t20 = [20 * 2 * PI * math.sqrt(mb * rb / (Mx * G)) for Mx in Ms]
tt = [sf(x) for x in t20]
assert tt == ['22.0', '15.5', '12.7', '11.0'], tt
Tq = 15.5 / 20
wq = 2 * PI / Tq
Fq = mb * wq ** 2 * rb
t4 = 15.5 * math.sqrt(0.100 / 0.400)
Q.append(SQ(2, 'source',
    r'一名學生用以下裝置研究向心力：一個質量為 0.025 kg 的橡皮塞繫於尼龍線一端，尼龍線穿過一支豎直的光滑玻璃管，另一端掛着質量為 $M$ 的重物。學生握着玻璃管，令橡皮塞在水平面上作勻速圓周運動，半徑保持 0.60 m。表 1 是他的結果。' + GZ,
    r'A student investigates centripetal force with the following set-up: a rubber bung of mass 0.025 kg is tied to one end of a nylon thread, which passes through a vertical smooth glass tube and carries a hanging mass $M$ at the other end. Holding the tube, the student whirls the bung in a uniform horizontal circle of radius kept at 0.60 m. Table 1 shows the results.' + GE,
    [P(1, 2, r'哪一個力提供橡皮塞所需的向心力？這個力的大小與懸掛重物有甚麼關係？', r'Which force provides the centripetal force needed by the bung? How is its magnitude related to the hanging mass?',
       r'尼龍線的張力；大小等於懸掛重物的重量 $Mg$。 \quad 1', r'The tension in the thread; its magnitude equals the weight $Mg$ of the hanging mass. \quad 1', '1'),
     P(3, 4, r'利用 $M=0.100$ kg 的數據，求橡皮塞的角速度及所需的向心力，並與 $Mg$ 比較。', r'Using the data for $M=0.100$ kg, find the angular speed of the bung and the centripetal force needed. Compare it with $Mg$.',
       r'周期 $=\dfrac{15.5}{20}=%s$ s，$\omega=\dfrac{2\pi}{%s}=%s$ rad s$^{-1}$ \quad 1M\\ $F=m\omega^2r=0.025\times%s^2\times0.60=%s$ N \quad 1M\\ $Mg=0.100\times9.81=0.981$ N，兩者大致相同。 \quad 1A' % (sf(Tq), sf(Tq), sf(wq), sf(wq), sf(Fq)),
       r'Period $=\dfrac{15.5}{20}=%s$ s, $\omega=\dfrac{2\pi}{%s}=%s$ rad s$^{-1}$ \quad 1M\\ $F=m\omega^2r=0.025\times%s^2\times0.60=%s$ N \quad 1M\\ $Mg=0.100\times9.81=0.981$ N; they are about the same. \quad 1A' % (sf(Tq), sf(Tq), sf(wq), sf(wq), sf(Fq)), '1M+1M+1A'),
     P(2, 3, r'寫出兩項令實驗結果更準確的做法。', r'State two ways to make the results of the experiment more accurate.',
       r'任何兩項，每項 1 分：\\在玻璃管下方的尼龍線上夾一個萬字夾作記號，令它保持剛好在管口下方，使半徑不變；令橡皮塞保持在水平面上轉動；量度轉 20 圈的時間以減少反應時間的誤差；重複量度取平均值。',
       r'Any two, 1 mark each:\\clip a paper clip on the thread just below the tube as a marker and keep it there, so the radius stays constant; keep the bung moving in a horizontal plane; time 20 revolutions to reduce the effect of reaction time; repeat and take the average.', '1+1'),
     P(2, 3, r'預測當 $M=0.400$ kg 時，橡皮塞轉 20 圈所需的時間。', r'Predict the time for 20 revolutions of the bung when $M=0.400$ kg.',
       r'$Mg=m\omega^2r$，所以 $\omega\propto\sqrt{M}$，時間 $\propto\dfrac{1}{\sqrt{M}}$ \quad 1M\\ $t=15.5\times\sqrt{\dfrac{0.100}{0.400}}=%s$ s \quad 1A' % sf(t4),
       r'$Mg=m\omega^2r$, so $\omega\propto\sqrt{M}$ and time $\propto\dfrac{1}{\sqrt{M}}$ \quad 1M\\ $t=15.5\times\sqrt{\dfrac{0.100}{0.400}}=%s$ s \quad 1A' % sf(t4), '1M+1A')],
    fig_zh=tabfig([[r'懸掛重物的質量 $M$ / kg'] + ['%.3f' % x for x in Ms], [r'轉 20 圈所需時間 / s'] + tt]),
    fig_en=tabfig([[r'Hanging mass $M$ / kg'] + ['%.3f' % x for x in Ms], [r'Time for 20 revolutions / s'] + tt]),
    cap_zh='表 1', cap_en='Table 1'))

r, th = 30, 8
v = math.sqrt(r * G * tan(th))
Q.append(SQ(2, 'source',
    r'一輛巴士在水平路面上以勻速率沿半徑 30 m 的彎道轉彎。車頂扶手桿上掛着的一個吊環（以輕帶懸掛）保持與豎直線成 $8^\circ$，如圖 1 所示。' + GZ,
    r'A bus goes round a bend of radius 30 m on a level road at uniform speed. A hand strap hanging from the roof rail (by a light band) stays at $8^\circ$ to the vertical, as shown in Figure 1.' + GE,
    [P(2, 3, r'寫出作用於吊環的力，並指出哪一個力（或分量）提供吊環所需的向心力。', r'State the forces acting on the strap, and identify which force (or component) provides the centripetal force needed by the strap.',
       r'重量及帶的張力 \quad 1\\ 張力的水平分量提供向心力 \quad 1', r'Weight and the tension in the band \quad 1\\ The horizontal component of the tension provides the centripetal force \quad 1', '1+1'),
     P(3, 4, r'證明 $\tan\theta=\dfrac{v^2}{rg}$，並由此求巴士的速率 $v$。', r'Show that $\tan\theta=\dfrac{v^2}{rg}$ and hence find the speed $v$ of the bus.',
       r'$T\cos\theta=mg$，$T\sin\theta=\dfrac{mv^2}{r}$ \quad 1M\\ 相除得 $\tan\theta=\dfrac{v^2}{rg}$ \quad 1M\\ $v=\sqrt{30\times9.81\times\tan8^\circ}=%s$ m s$^{-1}$ \quad 1A' % sf(v),
       r'$T\cos\theta=mg$, $T\sin\theta=\dfrac{mv^2}{r}$ \quad 1M\\ Dividing gives $\tan\theta=\dfrac{v^2}{rg}$ \quad 1M\\ $v=\sqrt{30\times9.81\times\tan8^\circ}=%s$ m s$^{-1}$ \quad 1A' % sf(v), '1M+1M+1A'),
     P(1, 2, r'巴士以較高的速率駛過同一彎道。吊環與豎直線所成的角會怎樣改變？', r'The bus goes round the same bend at a higher speed. How does the angle between the strap and the vertical change?',
       r'增大（$\tan\theta\propto v^2$） \quad 1', r'It increases ($\tan\theta\propto v^2$) \quad 1', '1')],
    **figs(fig_strap, r'$8^\circ$', ang=8)))

mA, mB, a1, a2, w = 0.20, 0.10, 0.30, 0.20, 4.0
TAB = mB * w ** 2 * (a1 + a2)
TOA = mA * w ** 2 * a1 + TAB
wmax = math.sqrt(5.0 / (mA * a1 + mB * (a1 + a2)))
Q.append(SQ(2, 'source',
    r'圖 1 是俯視圖。質量為 0.20 kg 的小球 A 和質量為 0.10 kg 的小球 B 以兩段輕繩連接在固定點 O，在光滑水平桌面上以角速度 4.0 rad s$^{-1}$ 一同繞 O 作勻速圓周運動。OA $=0.30$ m，AB $=0.20$ m，O、A、B 保持在同一直線上。',
    r'Figure 1 is a top view. A small ball A of mass 0.20 kg and a small ball B of mass 0.10 kg are joined by two light strings to a fixed point O. They move together in uniform circles about O on a smooth horizontal table with angular speed 4.0 rad s$^{-1}$. OA $=0.30$ m and AB $=0.20$ m; O, A and B are always in a straight line.',
    [P(2, 3, r'求繩 AB 的張力。', r'Find the tension in string AB.',
       r'B 的圓周半徑 $=0.30+0.20=0.50$ m；$T_{AB}=m_B\omega^2r_B=0.10\times4.0^2\times0.50$ \quad 1M\\ $=%s$ N \quad 1A' % sf(TAB),
       r'Radius of B $=0.30+0.20=0.50$ m; $T_{AB}=m_B\omega^2r_B=0.10\times4.0^2\times0.50$ \quad 1M\\ $=%s$ N \quad 1A' % sf(TAB), '1M+1A'),
     P(3, 4, r'求繩 OA 的張力，並解釋為何它比繩 AB 的張力大。', r'Find the tension in string OA, and explain why it is larger than the tension in string AB.',
       r'對 A：$T_{OA}-T_{AB}=m_A\omega^2r_A$ \quad 1M\\ $T_{OA}=0.20\times4.0^2\times0.30+%s=%s$ N \quad 1A\\ 繩 AB 把 A 向外拉，繩 OA 除了提供 A 所需的向心力外，還要抵消這個向外的拉力。 \quad 1' % (sf(TAB), sf(TOA)),
       r'For A: $T_{OA}-T_{AB}=m_A\omega^2r_A$ \quad 1M\\ $T_{OA}=0.20\times4.0^2\times0.30+%s=%s$ N \quad 1A\\ String AB pulls A outwards, so string OA must provide the centripetal force on A and also balance this outward pull. \quad 1' % (sf(TAB), sf(TOA)), '1M+1A+1'),
     P(2, 3, r'每段繩可承受的最大張力為 5.0 N。角速度慢慢增加，哪一段繩會先斷？求繩斷時的角速度。', r'Each string can withstand a maximum tension of 5.0 N. The angular speed is slowly increased. Which string breaks first? Find the angular speed at which it breaks.',
       r'OA 的張力較大，OA 先斷；$\omega^2(0.20\times0.30+0.10\times0.50)=5.0$ \quad 1M\\ $\omega=%s$ rad s$^{-1}$ \quad 1A' % sf(wmax),
       r'OA has the larger tension, so OA breaks first; $\omega^2(0.20\times0.30+0.10\times0.50)=5.0$ \quad 1M\\ $\omega=%s$ rad s$^{-1}$ \quad 1A' % sf(wmax), '1M+1A')],
    **figs(fig_two, '0.30 m', '0.20 m', '0.20 kg', '0.10 kg')))

m, r, v = 0.0050, 0.20, 1.5
Fh = m * v ** 2 / r
Fv = m * G
Ft = math.hypot(Fh, Fv)
Q.append(SQ(2, 'source',
    r'一粒質量為 5.0 g 的珠子穿在一個固定、光滑的水平圓形鐵線圈上，鐵線圈的半徑為 0.20 m。珠子沿鐵線以勻速率 1.5 m s$^{-1}$ 運動。' + GZ,
    r'A bead of mass 5.0 g is threaded on a fixed, smooth, horizontal circular wire loop of radius 0.20 m. The bead moves along the wire at a uniform speed of 1.5 m s$^{-1}$.' + GE,
    [P(2, 3, r'解釋為何鐵線對珠子的作用力不是水平的。', r'Explain why the force exerted by the wire on the bead is not horizontal.',
       r'鐵線的作用力的豎直分量要與珠子的重量平衡（珠子沒有上下移動）， \quad 1\\ 而水平分量則提供指向圓心的向心力；所以合起來不是水平的。 \quad 1',
       r'The vertical component of the wire’s force must balance the weight of the bead (the bead does not move up or down), \quad 1\\ while the horizontal component provides the centripetal force towards the centre; so the force is not horizontal. \quad 1', '1+1'),
     P(2, 3, r'求鐵線對珠子的作用力的水平分量。', r'Find the horizontal component of the force exerted by the wire on the bead.',
       r'$F_h=\dfrac{mv^2}{r}=\dfrac{0.0050\times1.5^2}{0.20}$ \quad 1M\\ $=%s$ N \quad 1A' % sf(Fh),
       r'$F_h=\dfrac{mv^2}{r}=\dfrac{0.0050\times1.5^2}{0.20}$ \quad 1M\\ $=%s$ N \quad 1A' % sf(Fh), '1M+1A'),
     P(2, 3, r'求鐵線對珠子的作用力的大小。', r'Find the magnitude of the force exerted by the wire on the bead.',
       r'豎直分量 $=mg=%s$ N；$F=\sqrt{%s^2+%s^2}$ \quad 1M\\ $=%s$ N \quad 1A' % (sf(Fv), sf(Fh), sf(Fv), sf(Ft)),
       r'Vertical component $=mg=%s$ N; $F=\sqrt{%s^2+%s^2}$ \quad 1M\\ $=%s$ N \quad 1A' % (sf(Fv), sf(Fh), sf(Fv), sf(Ft)), '1M+1A')]))

v, th = 90, 35
r = v ** 2 / (G * tan(th))
Q.append(SQ(2, 'source',
    r'圖 1 顯示一架飛機在水平面上以勻速率 90 m s$^{-1}$ 轉彎時的前視圖。機翼與水平成 $35^\circ$，升力 $L$ 垂直於機翼。不計其他水平方向的力。' + GZ,
    r'Figure 1 shows the front view of an aircraft turning in a horizontal circle at a uniform speed of 90 m s$^{-1}$. The wings are at $35^\circ$ to the horizontal and the lift $L$ is perpendicular to the wings. Neglect other horizontal forces.' + GE,
    [P(1, 2, r'哪一個力（或分量）提供飛機所需的向心力？', r'Which force (or component) provides the centripetal force needed by the aircraft?',
       r'升力的水平分量 $L\sin35^\circ$ \quad 1', r'The horizontal component of the lift, $L\sin35^\circ$ \quad 1', '1'),
     P(3, 4, r'求飛機轉彎的半徑。', r'Find the radius of the turn.',
       r'$L\cos35^\circ=mg$，$L\sin35^\circ=\dfrac{mv^2}{r}$ \quad 1M\\ $\tan35^\circ=\dfrac{v^2}{rg}$ \quad 1M\\ $r=\dfrac{90^2}{9.81\times\tan35^\circ}=%s$ m \quad 1A' % Fm(r),
       r'$L\cos35^\circ=mg$, $L\sin35^\circ=\dfrac{mv^2}{r}$ \quad 1M\\ $\tan35^\circ=\dfrac{v^2}{rg}$ \quad 1M\\ $r=\dfrac{90^2}{9.81\times\tan35^\circ}=%s$ m \quad 1A' % Fm(r), '1M+1M+1A'),
     P(2, 3, r'機師想以相同速率在更小的半徑上轉彎。他應怎樣改變機翼的傾角？解釋為何升力也要增加。', r'The pilot wants to turn with a smaller radius at the same speed. How should the angle of the wings be changed? Explain why the lift must also increase.',
       r'增大傾角（$\tan\theta=\dfrac{v^2}{rg}$，$r$ 較小則 $\theta$ 較大）。 \quad 1\\ 豎直方向仍須 $L\cos\theta=mg$；$\theta$ 增大，$\cos\theta$ 減小，所以 $L$ 須增加。 \quad 1',
       r'Increase the angle of bank ($\tan\theta=\dfrac{v^2}{rg}$; smaller $r$ needs larger $\theta$). \quad 1\\ Vertically $L\cos\theta=mg$ must still hold; as $\theta$ increases, $\cos\theta$ decreases, so $L$ must increase. \quad 1', '1+1')],
    **figs(fig_plane, r'$35^\circ$', ang=35)))

m, v, r = 70, 8.0, 16
f = m * v ** 2 / r
Q.append(SQ(1, 'source',
    r'在以下每個情況中，物體都在水平面上作勻速圓周運動。',
    r'In each of the following situations, the object moves in a uniform horizontal circle.',
    [P(1, 2, r'一輛汽車以設計速率駛過光滑的傾斜彎道。哪一個力（或分量）提供汽車所需的向心力？', r'A car goes round a smooth banked bend at its design speed. Which force (or component) provides the centripetal force needed by the car?',
       r'路面正向反作用力的水平分量 \quad 1', r'The horizontal component of the normal reaction of the road \quad 1', '1'),
     P(1, 2, r'一枚硬幣隨水平轉盤轉動而沒有滑動。哪一個力提供硬幣所需的向心力？', r'A coin turns with a horizontal turntable without slipping. Which force provides the centripetal force needed by the coin?',
       r'轉盤對硬幣的（靜）摩擦力 \quad 1', r'The (static) friction of the turntable on the coin \quad 1', '1'),
     P(1, 2, r'一個以繩懸掛的小球作圓錐擺運動。哪一個力（或分量）提供小球所需的向心力？', r'A small ball hanging on a string moves as a conical pendulum. Which force (or component) provides the centripetal force needed by the ball?',
       r'繩的張力的水平分量 \quad 1', r'The horizontal component of the tension in the string \quad 1', '1'),
     P(2, 3, r'一名單車手（連單車質量 70 kg）在水平路面上以 8.0 m s$^{-1}$ 沿半徑 16 m 的彎道轉彎。求路面對單車的側向摩擦力。', r'A cyclist (total mass with the bicycle 70 kg) rides round a bend of radius 16 m on a level road at 8.0 m s$^{-1}$. Find the sideways friction of the road on the bicycle.',
       r'$f=\dfrac{mv^2}{r}=\dfrac{70\times8.0^2}{16}$ \quad 1M\\ $=%s$ N \quad 1A' % sf(f),
       r'$f=\dfrac{mv^2}{r}=\dfrac{70\times8.0^2}{16}$ \quad 1M\\ $=%s$ N \quad 1A' % sf(f), '1M+1A')]))

# ======================================================================
#  source — S（7）
# ======================================================================
m, r, T = 0.30, 0.60, 0.80
w = 2 * PI / T
Tn = m * w ** 2 * r
Q.append(S(1, 'source', 2, 3,
    r'一塊質量為 0.30 kg 的小石繫於輕繩一端，在光滑水平桌面上繞繩的另一端作半徑 0.60 m 的勻速圓周運動，每 0.80 s 轉一圈。求繩的張力。',
    r'A small stone of mass 0.30 kg tied to one end of a light string moves in a uniform circle of radius 0.60 m about the other end on a smooth horizontal table, making one revolution every 0.80 s. Find the tension in the string.',
    r'$\omega=\dfrac{2\pi}{0.80}=%s$ rad s$^{-1}$ \quad 1M\\ $T=m\omega^2r=0.30\times%s^2\times0.60=%s$ N \quad 1A' % (sf(w), sf(w), sf(Tn)),
    r'$\omega=\dfrac{2\pi}{0.80}=%s$ rad s$^{-1}$ \quad 1M\\ $T=m\omega^2r=0.30\times%s^2\times0.60=%s$ N \quad 1A' % (sf(w), sf(w), sf(Tn))))

m, r, w = 0.080, 0.25, 8.0
Mh = m * w ** 2 * r / G
Q.append(S(2, 'source', 2, 3,
    r'一個質量為 0.080 kg 的小圓盤在光滑水平桌面上，以輕繩穿過桌面中央的小孔連接一個懸掛重物。圓盤以角速度 8.0 rad s$^{-1}$ 繞小孔作半徑 0.25 m 的勻速圓周運動，而懸掛重物保持靜止。求懸掛重物的質量。' + GZ,
    r'A small puck of mass 0.080 kg on a smooth horizontal table is joined by a light string through a small hole at the centre of the table to a hanging mass. The puck moves in a uniform circle of radius 0.25 m about the hole with angular speed 8.0 rad s$^{-1}$ while the hanging mass stays at rest. Find the hanging mass.' + GE,
    r'$Mg=m\omega^2r=0.080\times8.0^2\times0.25=%s$ N \quad 1M\\ $M=\dfrac{%s}{9.81}=%s$ kg \quad 1A' % (sf(m * w ** 2 * r), sf(m * w ** 2 * r), sf(Mh)),
    r'$Mg=m\omega^2r=0.080\times8.0^2\times0.25=%s$ N \quad 1M\\ $M=\dfrac{%s}{9.81}=%s$ kg \quad 1A' % (sf(m * w ** 2 * r), sf(m * w ** 2 * r), sf(Mh))))

fm, m, rpm = 0.045, 0.015, 45
w = rpm * 2 * PI / 60
rmax = fm / (m * w ** 2)
Q.append(S(2, 'source', 3, 4,
    r'一個唱盤以每分鐘 45 轉的轉速轉動。一枚質量為 15 g 的硬幣放在唱盤上，唱盤對硬幣可提供的最大摩擦力為 0.045 N。硬幣最多可放在離轉軸多遠而不會滑動？',
    r'A turntable rotates at 45 revolutions per minute. A coin of mass 15 g is placed on it, and the maximum friction the turntable can exert on the coin is 0.045 N. What is the greatest distance from the axis at which the coin can be placed without slipping?',
    r'$\omega=\dfrac{45\times2\pi}{60}=%s$ rad s$^{-1}$ \quad 1M\\ $f_{\max}=m\omega^2r$ \quad 1M\\ $r=\dfrac{0.045}{0.015\times%s^2}=%s$ m \quad 1A' % (sf(w), sf(w), sf(rmax)),
    r'$\omega=\dfrac{45\times2\pi}{60}=%s$ rad s$^{-1}$ \quad 1M\\ $f_{\max}=m\omega^2r$ \quad 1M\\ $r=\dfrac{0.045}{0.015\times%s^2}=%s$ m \quad 1A' % (sf(w), sf(w), sf(rmax))))

v, r = 9.0, 40
th = adeg(math.atan, v ** 2 / (r * G))
Q.append(S(1, 'source', 2, 3,
    r'一列電車以 9.0 m s$^{-1}$ 沿半徑 40 m 的水平彎軌行駛。車廂內以輕帶懸掛的一個吊環偏離豎直線。求吊環與豎直線所成的角。' + GZ,
    r'A tram travels at 9.0 m s$^{-1}$ round a horizontal curved track of radius 40 m. A hand strap hanging by a light band inside the tram is deflected from the vertical. Find the angle between the strap and the vertical.' + GE,
    r'$\tan\theta=\dfrac{v^2}{rg}=\dfrac{9.0^2}{40\times9.81}$ \quad 1M\\ $\theta=%s^\circ$ \quad 1A' % sf(th),
    r'$\tan\theta=\dfrac{v^2}{rg}=\dfrac{9.0^2}{40\times9.81}$ \quad 1M\\ $\theta=%s^\circ$ \quad 1A' % sf(th)))

R, w = 0.40, 6.0
h = G / w ** 2
Q.append(S(2, 'source', 3, 4,
    r'一個小球在半徑 0.40 m 的光滑半球形碗的內壁上，以角速度 6.0 rad s$^{-1}$ 沿水平圓周作勻速圓周運動。碗口水平，球心為 O。求小球的圓周所在的水平面在 O 下方多遠。' + GZ,
    r'A small ball moves with angular speed 6.0 rad s$^{-1}$ in a uniform horizontal circle on the inner surface of a smooth hemispherical bowl of radius 0.40 m. The rim of the bowl is horizontal and its centre is O. Find how far below O the plane of the ball’s circle is.' + GE,
    r'設 O 與小球的連線與豎直線成 $\theta$：$N\cos\theta=mg$，$N\sin\theta=m\omega^2(R\sin\theta)$ \quad 1M\\ 所以 $\cos\theta=\dfrac{g}{\omega^2R}$，距離 $h=R\cos\theta=\dfrac{g}{\omega^2}$ \quad 1M\\ $h=\dfrac{9.81}{6.0^2}=%s$ m \quad 1A' % sf(h),
    r'Let the line from O to the ball make $\theta$ with the vertical: $N\cos\theta=mg$, $N\sin\theta=m\omega^2(R\sin\theta)$ \quad 1M\\ So $\cos\theta=\dfrac{g}{\omega^2R}$ and the distance $h=R\cos\theta=\dfrac{g}{\omega^2}$ \quad 1M\\ $h=\dfrac{9.81}{6.0^2}=%s$ m \quad 1A' % sf(h)))

m, v, r = 60, 14, 35
N = m * v ** 2 / r
Q.append(S(1, 'source', 2, 3,
    r'一輛汽車以 14 m s$^{-1}$ 在水平路面上沿半徑 35 m 的彎道轉彎。一名質量為 60 kg 的乘客坐在光滑的座椅上，身體緊貼車門，隨汽車轉彎。求車門對乘客的推力。',
    r'A car goes round a bend of radius 35 m on a level road at 14 m s$^{-1}$. A passenger of mass 60 kg sits on a smooth seat, pressed against the door, and goes round the bend with the car. Find the push of the door on the passenger.',
    r'車門的推力提供向心力：$F=\dfrac{mv^2}{r}=\dfrac{60\times14^2}{35}$ \quad 1M\\ $=%s$ N \quad 1A' % sf(N),
    r'The push of the door provides the centripetal force: $F=\dfrac{mv^2}{r}=\dfrac{60\times14^2}{35}$ \quad 1M\\ $=%s$ N \quad 1A' % sf(N)))

rpm = 30
w = rpm * 2 * PI / 60
r = 7 * G / w ** 2
Q.append(S(3, 'source', 3, 4,
    r'一部太空人訓練用的離心機的橫臂以每分鐘 30 轉的轉速在水平面上轉動。若要座艙內太空人的向心加速度達到 $7g$，座艙應與轉軸相距多遠？' + GZ,
    r'The arm of an astronaut-training centrifuge rotates in a horizontal plane at 30 revolutions per minute. How far from the axis should the capsule be for the centripetal acceleration of the astronaut in it to reach $7g$?' + GE,
    r'$\omega=\dfrac{30\times2\pi}{60}=\pi$ rad s$^{-1}$ \quad 1M\\ $\omega^2r=7g$ \quad 1M\\ $r=\dfrac{7\times9.81}{\pi^2}=%s$ m \quad 1A' % sf(r),
    r'$\omega=\dfrac{30\times2\pi}{60}=\pi$ rad s$^{-1}$ \quad 1M\\ $\omega^2r=7g$ \quad 1M\\ $r=\dfrac{7\times9.81}{\pi^2}=%s$ m \quad 1A' % sf(r)))

# ======================================================================
#  horiz — MC（17）
# ======================================================================
m, fm, v = 1500, 9000, 18
r = m * v ** 2 / fm
Q.append(mcn(1, 'horiz',
    r'一輛質量為 1500 kg 的汽車在水平路面上以 18 m s$^{-1}$ 轉彎。路面對輪胎可提供的最大側向摩擦力為 9000 N。汽車能安全轉彎的最小半徑是多少？' + GZ,
    r'A car of mass 1500 kg turns on a level road at 18 m s$^{-1}$. The maximum sideways friction the road can exert on the tyres is 9000 N. What is the minimum radius of a bend the car can go round safely?' + GE,
    r, [(m * v / fm, '用了 $mv$ 而不是 $mv^2$', 'uses $mv$ instead of $mv^2$'),
        (m * v ** 2 / (m * G), '以汽車的重量代替最大摩擦力', 'uses the weight of the car instead of the maximum friction'),
        (0.5 * m * v ** 2 / fm, '把向心力與動能混淆，誤用 $f_{\\max}r=\\dfrac{1}{2}mv^2$', 'confuses centripetal force with kinetic energy and wrongly uses $f_{\\max}r=\\dfrac{1}{2}mv^2$')],
    'm', r'$f_{\max}=\dfrac{mv^2}{r_{\min}}$，$r_{\min}=\dfrac{1500\times18^2}{9000}=%s$ m' % sf(r),
    r'$f_{\max}=\dfrac{mv^2}{r_{\min}}$, $r_{\min}=\dfrac{1500\times18^2}{9000}=%s$ m' % sf(r)))

r, th = 80, 12
v = math.sqrt(r * G * tan(th))
Q.append(mcn(1, 'horiz',
    r'一條傾斜彎道的半徑為 80 m，路面與水平成 $12^\circ$。汽車以多少速率轉彎時，路面不需提供任何側向摩擦力？' + GZ,
    r'A banked bend has a radius of 80 m and the road surface makes $12^\circ$ with the horizontal. At what speed can a car go round the bend without needing any sideways friction from the road?' + GE,
    v, [(math.sqrt(r * G / tan(th)), '用了 $\\sqrt{\\dfrac{rg}{\\tan\\theta}}$', 'uses $\\sqrt{\\dfrac{rg}{\\tan\\theta}}$'),
        (r * G * tan(th), '漏了開方', 'forgets the square root'),
        (math.sqrt(r * G * cos(th)), '用了 $\\cos\\theta$', 'uses $\\cos\\theta$')],
    MS, r'$\tan\theta=\dfrac{v^2}{rg}$，$v=\sqrt{80\times9.81\times\tan12^\circ}=%s$ m s$^{-1}$' % sf(v),
    r'$\tan\theta=\dfrac{v^2}{rg}$, $v=\sqrt{80\times9.81\times\tan12^\circ}=%s$ m s$^{-1}$' % sf(v)))

v, r = 22, 180
x = v ** 2 / (r * G)
Q.append(mcn(2, 'horiz',
    r'公路工程師要設計一條半徑 180 m 的傾斜彎道，使汽車以 22 m s$^{-1}$ 轉彎時不需側向摩擦力。路面與水平所成的角應是多少？' + GZ,
    r'A highway engineer designs a banked bend of radius 180 m so that cars going round at 22 m s$^{-1}$ need no sideways friction. What angle should the road surface make with the horizontal?' + GE,
    adeg(math.atan, x), [(adeg(math.asin, x), '用了 $\\sin\\theta=\\dfrac{v^2}{rg}$', 'uses $\\sin\\theta=\\dfrac{v^2}{rg}$'),
                         (adeg(math.atan, 1 / x), '把分子分母倒轉', 'inverts the fraction'),
                         (adeg(math.atan, v / (r * G)), '漏了 $v$ 的平方', 'forgets to square $v$')],
    DEG, r'$\tan\theta=\dfrac{v^2}{rg}=\dfrac{22^2}{180\times9.81}=%s$，$\theta=%s^\circ$' % (sf(x), sf(adeg(math.atan, x))),
    r'$\tan\theta=\dfrac{v^2}{rg}=\dfrac{22^2}{180\times9.81}=%s$, $\theta=%s^\circ$' % (sf(x), sf(adeg(math.atan, x)))))

Lg, th = 1.2, 35
Tp = 2 * PI * math.sqrt(Lg * cos(th) / G)
Q.append(mcn(2, 'horiz',
    r'一個小球以長 1.2 m 的輕繩懸掛，作圓錐擺運動，繩與豎直線成 $35^\circ$（見下圖）。小球的運動周期是多少？' + GZ,
    r'A small ball hanging on a light string of length 1.2 m moves as a conical pendulum, with the string at $35^\circ$ to the vertical (see the figure). What is the period of the motion?' + GE,
    Tp, [(2 * PI * math.sqrt(Lg / G), '漏了 $\\cos35^\\circ$（以繩長代替垂直高度）', 'omits $\\cos35^\\circ$ (uses the string length instead of the vertical height)'),
         (2 * PI * math.sqrt(Lg * sin(th) / G), '用了 $\\sin35^\\circ$', 'uses $\\sin35^\\circ$'),
         (2 * PI * math.sqrt(Lg / (G * cos(th))), '把 $\\cos35^\\circ$ 放錯位置', 'puts $\\cos35^\\circ$ in the wrong place')],
    's', r'$T\cos\theta=mg$，$T\sin\theta=m\omega^2(L\sin\theta)$，所以 $\omega^2=\dfrac{g}{L\cos\theta}$；周期 $=2\pi\sqrt{\dfrac{L\cos\theta}{g}}=2\pi\sqrt{\dfrac{1.2\cos35^\circ}{9.81}}=%s$ s' % sf(Tp),
    r'$T\cos\theta=mg$, $T\sin\theta=m\omega^2(L\sin\theta)$, so $\omega^2=\dfrac{g}{L\cos\theta}$; period $=2\pi\sqrt{\dfrac{L\cos\theta}{g}}=2\pi\sqrt{\dfrac{1.2\cos35^\circ}{9.81}}=%s$ s' % sf(Tp),
    **figs(fig_cone, '1.2 m', r'$35^\circ$', ang=35, cap=False)))

Lg, w = 0.50, 6.0
c = G / (Lg * w ** 2)
Q.append(mcn(3, 'horiz',
    r'一個小球以長 0.50 m 的輕繩懸掛，作圓錐擺運動，角速度為 6.0 rad s$^{-1}$。繩與豎直線所成的角是多少？' + GZ,
    r'A small ball hanging on a light string of length 0.50 m moves as a conical pendulum with angular speed 6.0 rad s$^{-1}$. What is the angle between the string and the vertical?' + GE,
    adeg(math.acos, c), [(adeg(math.asin, c), '用了 $\\sin\\theta=\\dfrac{g}{\\omega^2L}$', 'uses $\\sin\\theta=\\dfrac{g}{\\omega^2L}$'),
                         (adeg(math.atan, 1 / c), '以繩長當作圓周半徑，得 $\\tan\\theta=\\dfrac{\\omega^2L}{g}$', 'takes the string length as the radius, giving $\\tan\\theta=\\dfrac{\\omega^2L}{g}$'),
                         (adeg(math.atan, c), '用了 $\\tan\\theta=\\dfrac{g}{\\omega^2L}$', 'uses $\\tan\\theta=\\dfrac{g}{\\omega^2L}$')],
    DEG, r'$T\cos\theta=mg$，$T\sin\theta=m\omega^2L\sin\theta$，所以 $\cos\theta=\dfrac{g}{\omega^2L}=\dfrac{9.81}{6.0^2\times0.50}=%s$，$\theta=%s^\circ$' % (sf(c), sf(adeg(math.acos, c))),
    r'$T\cos\theta=mg$, $T\sin\theta=m\omega^2L\sin\theta$, so $\cos\theta=\dfrac{g}{\omega^2L}=\dfrac{9.81}{6.0^2\times0.50}=%s$, $\theta=%s^\circ$' % (sf(c), sf(adeg(math.acos, c)))))

m, th = 0.30, 50
Tn = m * G / cos(th)
Q.append(mcn(2, 'horiz',
    r'一個質量為 0.30 kg 的小球以輕繩懸掛，作圓錐擺運動，繩與豎直線成 $50^\circ$。繩的張力是多少？' + GZ,
    r'A small ball of mass 0.30 kg hanging on a light string moves as a conical pendulum with the string at $50^\circ$ to the vertical. What is the tension in the string?' + GE,
    Tn, [(m * G * cos(th), '用了 $mg\\cos50^\\circ$', 'uses $mg\\cos50^\\circ$'),
         (m * G * sin(th), '用了 $mg\\sin50^\\circ$', 'uses $mg\\sin50^\\circ$'),
         (m * G / sin(th), '用了 $\\dfrac{mg}{\\sin50^\\circ}$', 'uses $\\dfrac{mg}{\\sin50^\\circ}$')],
    'N', r'豎直方向：$T\cos50^\circ=mg$，$T=\dfrac{0.30\times9.81}{\cos50^\circ}=%s$ N' % sf(Tn),
    r'Vertically: $T\cos50^\circ=mg$, $T=\dfrac{0.30\times9.81}{\cos50^\circ}=%s$ N' % sf(Tn)))

r, th = 0.50, 30
h = r * tan(th) / 2
Q.append(mcn(3, 'horiz',
    r'一架玩具車由靜止從光滑斜道上高度 $h$ 處滑下，到達底部後駛進一條光滑的傾斜圓形軌道。軌道半徑為 0.50 m，路面與水平成 $30^\circ$，軌道底部與斜道底部同高。若玩具車在軌道上剛好不需側向摩擦力而作水平圓周運動，$h$ 是多少？',
    r'A toy car starts from rest at a height $h$ on a smooth ramp, slides down, and then enters a smooth banked circular track at the same level as the bottom of the ramp. The track has radius 0.50 m and its surface makes $30^\circ$ with the horizontal. If the car moves in a horizontal circle on the track without needing any sideways friction, what is $h$?',
    h, [(r * tan(th), '漏了 $\\dfrac{1}{2}$（以 $v^2=gh$ 計算）', 'omits the $\\dfrac{1}{2}$ (uses $v^2=gh$)'),
        (r / (2 * tan(th)), '用了 $\\dfrac{1}{\\tan30^\\circ}$', 'uses $\\dfrac{1}{\\tan30^\\circ}$'),
        (r * sin(th) / 2, '用了 $\\sin30^\\circ$', 'uses $\\sin30^\\circ$')],
    'm', r'能量守恆：$mgh=\dfrac{1}{2}mv^2$，$v^2=2gh$；傾斜軌道：$v^2=rg\tan30^\circ$。所以 $h=\dfrac{r\tan30^\circ}{2}=\dfrac{0.50\tan30^\circ}{2}=%s$ m' % sf(h),
    r'Energy conservation: $mgh=\dfrac{1}{2}mv^2$, $v^2=2gh$; banked track: $v^2=rg\tan30^\circ$. So $h=\dfrac{r\tan30^\circ}{2}=\dfrac{0.50\tan30^\circ}{2}=%s$ m' % sf(h)))

Q.append(mct(1, 'horiz',
    r'一條傾斜彎道結了冰，路面可視為光滑。一輛汽車以低於設計速率的速率駛進這彎道。汽車隨後會怎樣？',
    r'A banked bend is covered with ice, so the road can be treated as smooth. A car enters the bend at a speed below the design speed. What happens to the car?',
    ['沿斜面向下滑，移向彎內', '沿斜面向上滑，移向彎外', '保持在原來的水平圓周上', '沿切線方向作直線運動'],
    ['It slides down the slope, towards the inside of the bend.', 'It slides up the slope, towards the outside of the bend.', 'It stays on the original horizontal circle.', 'It moves in a straight line along the tangent.'],
    'A', r'路面光滑，汽車只受重量及正向反作用力。速率低於設計速率，$v^2<rg\tan\theta$，沿斜面方向重量的分量 $mg\sin\theta$ 大於所需向心力沿斜面的分量 $\dfrac{mv^2}{r}\cos\theta$，又沒有摩擦力，所以汽車沿斜面向下滑，移向彎內。B 是高於設計速率的情況；C 只在設計速率時成立；D 是完全沒有向心力時的情況。',
    r'The road is smooth, so only the weight and the normal reaction act. Below the design speed, $v^2<rg\tan\theta$, so along the slope the component of the weight $mg\sin\theta$ is larger than the component of the centripetal force needed, $\dfrac{mv^2}{r}\cos\theta$. With no friction, the car slides down the slope towards the inside of the bend. B is the case above the design speed; C holds only at the design speed; D is the case with no centripetal force at all.'))

oz, oe = o3('12', '13', '23', '123')
Q.append(mct(2, 'horiz',
    r'以下哪些有關傾斜彎道的陳述是正確的？\\(1) 汽車以設計速率轉彎時，路面不需提供側向摩擦力。\\(2) 設計速率與汽車的質量無關。\\(3) 汽車以低於設計速率的速率轉彎時，路面的摩擦力沿斜面向上。',
    r'Which of the following statements about a banked bend is/are correct?\\(1) When a car goes round at the design speed, the road need not provide any sideways friction.\\(2) The design speed does not depend on the mass of the car.\\(3) When a car goes round at a speed below the design speed, the friction of the road acts up the slope.',
    oz, oe, 'D', r'(1) 正確：此時 $N\sin\theta$ 剛好提供向心力。(2) 正確：$v=\sqrt{rg\tan\theta}$，與 $m$ 無關。(3) 正確：速率較低時汽車有向下滑的趨勢，摩擦力沿斜面向上。',
    r'(1) Correct: $N\sin\theta$ alone provides the centripetal force. (2) Correct: $v=\sqrt{rg\tan\theta}$, independent of $m$. (3) Correct: at a lower speed the car tends to slide down, so friction acts up the slope.'))

Q.append(mct(2, 'horiz',
    r'一枚硬幣放在水平轉盤上，與轉軸相距 $r$。轉盤的角速度慢慢增加，當角速度達到 $\omega_0$ 時硬幣開始滑動。另一枚相同的硬幣放在與轉軸相距 $4r$ 處，轉盤可提供的最大摩擦力相同。重做實驗，第二枚硬幣在角速度達到多少時開始滑動？',
    r'A coin is placed on a horizontal turntable at a distance $r$ from the axis. The angular speed of the turntable is slowly increased and the coin starts to slip when the angular speed reaches $\omega_0$. An identical coin is placed $4r$ from the axis, with the same maximum friction. The experiment is repeated. At what angular speed does the second coin start to slip?',
    [r'$\dfrac{\omega_0}{4}$', r'$\dfrac{\omega_0}{2}$', r'$2\omega_0$', r'$4\omega_0$'],
    [r'$\dfrac{\omega_0}{4}$', r'$\dfrac{\omega_0}{2}$', r'$2\omega_0$', r'$4\omega_0$'],
    'B', r'$f_{\max}=m\omega^2r$ 不變，所以 $\omega^2\propto\dfrac{1}{r}$，$\omega=\omega_0\sqrt{\dfrac{r}{4r}}=\dfrac{\omega_0}{2}$。A 漏了開方；C、D 以為半徑大較難滑動。',
    r'$f_{\max}=m\omega^2r$ is fixed, so $\omega^2\propto\dfrac{1}{r}$ and $\omega=\omega_0\sqrt{\dfrac{r}{4r}}=\dfrac{\omega_0}{2}$. A forgets the square root; C and D think a larger radius makes slipping harder.'))

Q.append(mct(1, 'horiz',
    r'一名單車手在水平路面上轉彎，所需的側向摩擦力為 $F$。若他以一半的速率駛過半徑為原來一半的彎道，所需的側向摩擦力是多少？',
    r'A cyclist turns on a level road and the sideways friction needed is $F$. If he rides at half the speed round a bend of half the radius, what is the sideways friction needed?',
    [r'$\dfrac{F}{4}$', r'$\dfrac{F}{2}$', r'$F$', r'$2F$'], [r'$\dfrac{F}{4}$', r'$\dfrac{F}{2}$', r'$F$', r'$2F$'],
    'B', r'$F=\dfrac{mv^2}{r}$：$v^2$ 變為 $\dfrac{1}{4}$，$r$ 變為 $\dfrac{1}{2}$，所以新的力 $=\dfrac{1/4}{1/2}F=\dfrac{F}{2}$。A 只考慮速率；C 以為兩者抵消；D 把半徑的影響弄反。',
    r'$F=\dfrac{mv^2}{r}$: $v^2$ becomes $\dfrac{1}{4}$ and $r$ becomes $\dfrac{1}{2}$, so the new force $=\dfrac{1/4}{1/2}F=\dfrac{F}{2}$. A considers the speed only; C thinks the changes cancel; D gets the effect of the radius the wrong way round.'))

v0 = 20
Q.append(mcn(2, 'horiz',
    r'在乾爽的天氣下，汽車在某水平彎道上的最高安全速率為 20 m s$^{-1}$。下雨時，路面可提供的最大側向摩擦力減少至原來的 0.64 倍。下雨時的最高安全速率是多少？',
    r'In dry weather, the maximum safe speed of a car on a certain level bend is 20 m s$^{-1}$. When it rains, the maximum sideways friction the road can provide drops to 0.64 times its original value. What is the maximum safe speed when it rains?',
    v0 * 0.8, [(v0 * 0.64, '以為速率與摩擦力成正比', 'assumes speed is proportional to friction'),
               (v0 * 0.64 ** 2, '以為速率與摩擦力的平方成正比', 'assumes speed is proportional to the square of the friction'),
               (v0 / 0.8, '除以 0.8 而不是乘以 0.8', 'divides by 0.8 instead of multiplying')],
    MS, r'$f_{\max}=\dfrac{mv^2}{r}$，$v\propto\sqrt{f_{\max}}$；$v=20\times\sqrt{0.64}=%s$ m s$^{-1}$' % sf(v0 * 0.8),
    r'$f_{\max}=\dfrac{mv^2}{r}$, $v\propto\sqrt{f_{\max}}$; $v=20\times\sqrt{0.64}=%s$ m s$^{-1}$' % sf(v0 * 0.8)))

oz, oe = o3('1', '12', '13', '23')
Q.append(mct(3, 'horiz',
    r'兩個圓錐擺的繩長不同，懸掛於同一固定點。兩個擺錘都在固定點下方 0.50 m 的同一水平面上作勻速圓周運動。以下哪些物理量對兩個擺錘是相同的？\\(1) 周期\\(2) 速率\\(3) 角速度',
    r'Two conical pendulums with strings of different lengths hang from the same fixed point. Both bobs move in uniform circles in the same horizontal plane, 0.50 m below the fixed point. Which of the following quantities is/are the same for the two bobs?\\(1) period\\(2) speed\\(3) angular speed',
    oz, oe, 'C', r'設垂直距離為 $h$：$\tan\theta=\dfrac{\omega^2r}{g}$ 及 $\tan\theta=\dfrac{r}{h}$，得 $\omega^2=\dfrac{g}{h}$，周期 $=2\pi\sqrt{\dfrac{h}{g}}$，只與 $h$ 有關，所以 (1)、(3) 相同。速率 $v=\omega r$，繩較長的擺錘 $r$ 較大，速率較大，(2) 不同。',
    r'Let the vertical distance be $h$: $\tan\theta=\dfrac{\omega^2r}{g}$ and $\tan\theta=\dfrac{r}{h}$, so $\omega^2=\dfrac{g}{h}$ and period $=2\pi\sqrt{\dfrac{h}{g}}$, depending only on $h$; (1) and (3) are the same. Speed $v=\omega r$; the longer string gives a larger $r$ and a larger speed, so (2) differs.'))

Q.append(mct(2, 'horiz',
    r'一條半徑為 $r$ 的傾斜彎道的設計速率為 $v$。另一條傾斜彎道的傾角相同，但半徑為 $2r$。它的設計速率是多少？',
    r'A banked bend of radius $r$ has a design speed $v$. Another banked bend has the same angle of banking but a radius of $2r$. What is its design speed?',
    [r'$\dfrac{v}{2}$', r'$\dfrac{v}{\sqrt{2}}$', r'$2v$', r'$\sqrt{2}\,v$'], [r'$\dfrac{v}{2}$', r'$\dfrac{v}{\sqrt{2}}$', r'$2v$', r'$\sqrt{2}\,v$'],
    'D', r'$v=\sqrt{rg\tan\theta}\propto\sqrt{r}$，半徑加倍，設計速率變為 $\sqrt{2}\,v$。A、B 把關係弄反；C 漏了開方。',
    r'$v=\sqrt{rg\tan\theta}\propto\sqrt{r}$; doubling the radius gives $\sqrt{2}\,v$. A and B get the relation the wrong way round; C forgets the square root.'))

m, th = 1000, 20
N = m * G / cos(th)
Q.append(mcn(1, 'horiz',
    r'一輛質量為 1000 kg 的汽車以設計速率駛過一條光滑的傾斜彎道，路面與水平成 $20^\circ$。路面對汽車的正向反作用力是多少？' + GZ,
    r'A car of mass 1000 kg goes round a smooth banked bend at its design speed. The road makes $20^\circ$ with the horizontal. What is the normal reaction of the road on the car?' + GE,
    N, [(m * G * cos(th), '用了 $mg\\cos20^\\circ$（斜面上靜止物體的情況）', 'uses $mg\\cos20^\\circ$ (the case of an object at rest on a slope)'),
        (m * G, '以為正向反作用力等於重量', 'takes the normal reaction to equal the weight'),
        (m * G * tan(th), '以向心力 $mg\\tan20^\\circ$ 當作正向反作用力', 'takes the centripetal force $mg\\tan20^\\circ$ as the normal reaction')],
    'N', r'豎直方向沒有加速度：$N\cos20^\circ=mg$，$N=\dfrac{1000\times9.81}{\cos20^\circ}=%s$ N' % Fm(N),
    r'No vertical acceleration: $N\cos20^\circ=mg$, $N=\dfrac{1000\times9.81}{\cos20^\circ}=%s$ N' % Fm(N)))

v, r = 10, 25
x = v ** 2 / (r * G)
Q.append(mcn(2, 'horiz',
    r'一名單車手在水平路面上以 10 m s$^{-1}$ 沿半徑 25 m 的彎道轉彎。為了不翻側，單車（連車手）須向彎內傾斜，使路面對單車的合力（正向反作用力與摩擦力的合力）通過重心。單車與豎直線所成的角是多少？' + GZ,
    r'A cyclist rides round a bend of radius 25 m on a level road at 10 m s$^{-1}$. To avoid toppling, the bicycle (with rider) leans inwards so that the resultant force of the road on the bicycle (normal reaction plus friction) passes through the centre of gravity. What angle does the bicycle make with the vertical?' + GE,
    adeg(math.atan, x), [(adeg(math.atan, 1 / x), '把分子分母倒轉（求得與水平所成的角）', 'inverts the fraction (gives the angle with the horizontal)'),
                         (adeg(math.asin, x), '用了 $\\sin\\theta$', 'uses $\\sin\\theta$'),
                         (adeg(math.acos, x), '用了 $\\cos\\theta$', 'uses $\\cos\\theta$')],
    DEG, r'合力的豎直分量 $N=mg$，水平分量 $f=\dfrac{mv^2}{r}$；$\tan\theta=\dfrac{f}{N}=\dfrac{v^2}{rg}=\dfrac{10^2}{25\times9.81}$，$\theta=%s^\circ$' % sf(adeg(math.atan, x)),
    r'Vertical component $N=mg$, horizontal component $f=\dfrac{mv^2}{r}$; $\tan\theta=\dfrac{f}{N}=\dfrac{v^2}{rg}=\dfrac{10^2}{25\times9.81}$, $\theta=%s^\circ$' % sf(adeg(math.atan, x))))

T, th = 5.0, 38
w = 2 * PI / T
r = G * tan(th) / w ** 2
Q.append(mcn(3, 'horiz',
    r'遊樂場「飛椅」的座椅以鏈懸掛，隨轉軸每 5.0 s 轉一圈，在水平面上作勻速圓周運動，鏈與豎直線成 $38^\circ$。座椅的圓周運動半徑是多少？' + GZ,
    r'In a "chair-o-plane" ride, each chair hangs on a chain and turns with the axis once every 5.0 s, moving in a uniform horizontal circle with the chain at $38^\circ$ to the vertical. What is the radius of the circle of a chair?' + GE,
    r, [(G / (w ** 2 * tan(th)), '用了 $\\dfrac{g}{\\omega^2\\tan38^\\circ}$', 'uses $\\dfrac{g}{\\omega^2\\tan38^\\circ}$'),
        (G * tan(th) / w, '漏了 $\\omega$ 的平方', 'forgets to square $\\omega$'),
        (G * tan(th) * T ** 2, '以周期代替 $\\dfrac{1}{\\omega}$（即 $\\omega=\\dfrac{1}{T}$）', 'uses $\\omega=\\dfrac{1}{T}$')],
    'm', r'$\omega=\dfrac{2\pi}{5.0}=%s$ rad s$^{-1}$；$\tan38^\circ=\dfrac{\omega^2r}{g}$，$r=\dfrac{9.81\tan38^\circ}{%s^2}=%s$ m' % (sf(w), sf(w), sf(r)),
    r'$\omega=\dfrac{2\pi}{5.0}=%s$ rad s$^{-1}$; $\tan38^\circ=\dfrac{\omega^2r}{g}$, $r=\dfrac{9.81\tan38^\circ}{%s^2}=%s$ m' % (sf(w), sf(w), sf(r))))

# ======================================================================
#  horiz — SQ（10）
# ======================================================================
r, th, m = 120, 15, 1300
v = math.sqrt(r * G * tan(th))
N = m * G / cos(th)
Q.append(SQ(2, 'horiz',
    r'圖 1 顯示一輛質量為 1300 kg 的汽車在一條傾斜彎道上的截面圖。彎道的半徑為 120 m，路面與水平成 $15^\circ$。' + GZ,
    r'Figure 1 shows a cross-section of a car of mass 1300 kg on a banked bend. The bend has a radius of 120 m and the road makes $15^\circ$ with the horizontal.' + GE,
    [P(1, 2, r'汽車以設計速率轉彎時，路面不需提供側向摩擦力。寫出此時作用於汽車的力（不計空氣阻力）。', r'At the design speed the road need not provide any sideways friction. State the forces acting on the car in this case (neglect air resistance).',
       r'重量及路面的正向反作用力（垂直於路面） \quad 1', r'Weight and the normal reaction of the road (perpendicular to the road) \quad 1', '1'),
     P(3, 4, r'求彎道的設計速率。', r'Find the design speed of the bend.',
       r'$N\cos15^\circ=mg$，$N\sin15^\circ=\dfrac{mv^2}{r}$ \quad 1M\\ $\tan15^\circ=\dfrac{v^2}{rg}$ \quad 1M\\ $v=\sqrt{120\times9.81\times\tan15^\circ}=%s$ m s$^{-1}$ \quad 1A' % sf(v),
       r'$N\cos15^\circ=mg$, $N\sin15^\circ=\dfrac{mv^2}{r}$ \quad 1M\\ $\tan15^\circ=\dfrac{v^2}{rg}$ \quad 1M\\ $v=\sqrt{120\times9.81\times\tan15^\circ}=%s$ m s$^{-1}$ \quad 1A' % sf(v), '1M+1M+1A'),
     P(2, 3, r'求此時路面對汽車的正向反作用力。', r'Find the normal reaction of the road on the car in this case.',
       r'$N=\dfrac{mg}{\cos15^\circ}=\dfrac{1300\times9.81}{\cos15^\circ}$ \quad 1M\\ $=%s$ N \quad 1A' % Fm(N),
       r'$N=\dfrac{mg}{\cos15^\circ}=\dfrac{1300\times9.81}{\cos15^\circ}$ \quad 1M\\ $=%s$ N \quad 1A' % Fm(N), '1M+1A'),
     P(2, 3, r'汽車以 25 m s$^{-1}$ 駛過同一彎道而沒有滑動。路面對汽車的摩擦力沿哪個方向？解釋你的答案。', r'The car goes round the same bend at 25 m s$^{-1}$ without skidding. In which direction does the friction of the road on the car act? Explain your answer.',
       r'沿斜面向下。 \quad 1\\ 速率高於設計速率，$N\sin\theta$ 不足以提供所需的向心力，汽車有向外（向上）滑的趨勢；沿斜面向下的摩擦力有指向圓心的水平分量，補足向心力。 \quad 1',
       r'Down the slope. \quad 1\\ The speed is above the design speed, so $N\sin\theta$ is not enough to provide the centripetal force; the car tends to slide outwards (up). Friction down the slope has a horizontal component towards the centre that supplies the extra centripetal force. \quad 1', '1+1')],
    **figs(fig_bank, '', r'$15^\circ$', ang=15)))

Lg, m, Tp = 0.90, 0.15, 1.60
c = G * Tp ** 2 / (4 * PI ** 2 * Lg)
th = adeg(math.acos, c)
Tn = m * G / c
Q.append(SQ(3, 'horiz',
    r'圖 1 顯示一個質量為 0.15 kg 的擺錘以長 0.90 m 的輕繩懸掛於 O 點，作圓錐擺運動，繩與豎直線成 $\theta$。量得擺錘的運動周期為 1.60 s。' + GZ,
    r'Figure 1 shows a bob of mass 0.15 kg hanging from point O on a light string of length 0.90 m. It moves as a conical pendulum with the string at $\theta$ to the vertical. The period of the motion is measured to be 1.60 s.' + GE,
    [P(2, 3, r'證明周期 $T_p=2\pi\sqrt{\dfrac{L\cos\theta}{g}}$，其中 $L$ 為繩長。', r'Show that the period $T_p=2\pi\sqrt{\dfrac{L\cos\theta}{g}}$, where $L$ is the length of the string.',
       r'$T\cos\theta=mg$，$T\sin\theta=m\omega^2(L\sin\theta)$ \quad 1M\\ 所以 $\omega^2=\dfrac{g}{L\cos\theta}$，$T_p=\dfrac{2\pi}{\omega}=2\pi\sqrt{\dfrac{L\cos\theta}{g}}$ \quad 1',
       r'$T\cos\theta=mg$, $T\sin\theta=m\omega^2(L\sin\theta)$ \quad 1M\\ So $\omega^2=\dfrac{g}{L\cos\theta}$ and $T_p=\dfrac{2\pi}{\omega}=2\pi\sqrt{\dfrac{L\cos\theta}{g}}$ \quad 1', '1M+1'),
     P(2, 3, r'求 $\theta$。', r'Find $\theta$.',
       r'$\cos\theta=\dfrac{gT_p^2}{4\pi^2L}=\dfrac{9.81\times1.60^2}{4\pi^2\times0.90}=%s$ \quad 1M\\ $\theta=%s^\circ$ \quad 1A' % (sf(c), sf(th)),
       r'$\cos\theta=\dfrac{gT_p^2}{4\pi^2L}=\dfrac{9.81\times1.60^2}{4\pi^2\times0.90}=%s$ \quad 1M\\ $\theta=%s^\circ$ \quad 1A' % (sf(c), sf(th)), '1M+1A'),
     P(2, 3, r'求繩的張力。', r'Find the tension in the string.',
       r'$T=\dfrac{mg}{\cos\theta}=\dfrac{0.15\times9.81}{%s}$ \quad 1M\\ $=%s$ N \quad 1A' % (sf(c), sf(Tn)),
       r'$T=\dfrac{mg}{\cos\theta}=\dfrac{0.15\times9.81}{%s}$ \quad 1M\\ $=%s$ N \quad 1A' % (sf(c), sf(Tn)), '1M+1A'),
     P(1, 2, r'解釋為何無論擺錘轉得多快，繩都不可能變成水平。', r'Explain why the string can never become horizontal, however fast the bob moves.',
       r'張力的豎直分量必須與擺錘的重量平衡；繩若水平，張力沒有豎直分量，無法平衡重量。 \quad 1',
       r'The vertical component of the tension must balance the weight of the bob; if the string were horizontal, the tension would have no vertical component to balance the weight. \quad 1', '1')],
    **figs(fig_cone, '0.90 m', r'$\theta$', ang=45)))

hs = [0.20, 0.30, 0.40, 0.50]
t10 = [sf(10 * 2 * PI * math.sqrt(h / G)) for h in hs]
assert t10 == ['8.97', '11.0', '12.7', '14.2'], t10
Tq = 14.2 / 10
gq = 4 * PI ** 2 * 0.50 / Tq ** 2
t80 = 8.97 * 2
Q.append(SQ(2, 'horiz',
    r'一名學生研究圓錐擺。她改變擺錘的圓周所在的水平面與懸掛點之間的垂直距離 $h$，並量度擺錘轉 10 圈所需的時間 $t$。結果見表 1。',
    r'A student investigates a conical pendulum. She changes the vertical distance $h$ between the point of suspension and the plane of the bob’s circle, and measures the time $t$ for 10 revolutions of the bob. The results are shown in Table 1.',
    [P(2, 3, r'證明圓錐擺的周期 $T_p$ 滿足 $T_p^2=\dfrac{4\pi^2}{g}h$。', r'Show that the period $T_p$ of a conical pendulum satisfies $T_p^2=\dfrac{4\pi^2}{g}h$.',
       r'設繩長 $L$、與豎直線成 $\theta$：$T\cos\theta=mg$，$T\sin\theta=m\omega^2L\sin\theta$ \quad 1M\\ $\omega^2=\dfrac{g}{L\cos\theta}=\dfrac{g}{h}$，所以 $T_p^2=\dfrac{4\pi^2}{\omega^2}=\dfrac{4\pi^2}{g}h$ \quad 1',
       r'Let the string have length $L$ at $\theta$ to the vertical: $T\cos\theta=mg$, $T\sin\theta=m\omega^2L\sin\theta$ \quad 1M\\ $\omega^2=\dfrac{g}{L\cos\theta}=\dfrac{g}{h}$, so $T_p^2=\dfrac{4\pi^2}{\omega^2}=\dfrac{4\pi^2}{g}h$ \quad 1', '1M+1'),
     P(2, 3, r'利用 $h=0.50$ m 的數據求 $g$ 的值。', r'Use the data for $h=0.50$ m to find a value of $g$.',
       r'$T_p=\dfrac{14.2}{10}=1.42$ s \quad 1M\\ $g=\dfrac{4\pi^2h}{T_p^2}=\dfrac{4\pi^2\times0.50}{1.42^2}=%s$ m s$^{-2}$ \quad 1A' % sf(gq),
       r'$T_p=\dfrac{14.2}{10}=1.42$ s \quad 1M\\ $g=\dfrac{4\pi^2h}{T_p^2}=\dfrac{4\pi^2\times0.50}{1.42^2}=%s$ m s$^{-2}$ \quad 1A' % sf(gq), '1M+1A'),
     P(1, 2, r'為何學生量度轉 10 圈的時間，而不是只量度轉 1 圈的時間？', r'Why does the student time 10 revolutions instead of just 1 revolution?',
       r'減低反應時間對量度結果的影響（百分誤差較小）。 \quad 1', r'To reduce the effect of reaction time on the measurement (smaller percentage error). \quad 1', '1'),
     P(2, 3, r'預測當 $h=0.80$ m 時，擺錘轉 10 圈所需的時間。', r'Predict the time for 10 revolutions when $h=0.80$ m.',
       r'$t\propto\sqrt{h}$；$h$ 由 0.20 m 增至 0.80 m（4 倍），$t$ 變為 2 倍 \quad 1M\\ $t=2\times8.97=%s$ s \quad 1A' % sf(t80),
       r'$t\propto\sqrt{h}$; $h$ increases from 0.20 m to 0.80 m (4 times), so $t$ doubles \quad 1M\\ $t=2\times8.97=%s$ s \quad 1A' % sf(t80), '1M+1A')],
    fig_zh=tabfig([[r'$h$ / m'] + ['%.2f' % x for x in hs], [r'轉 10 圈的時間 $t$ / s'] + t10]),
    fig_en=tabfig([[r'$h$ / m'] + ['%.2f' % x for x in hs], [r'Time for 10 revolutions $t$ / s'] + t10]),
    cap_zh='表 1', cap_en='Table 1'))

r, m, fm, fw = 25, 1000, 7200, 4500
v1 = math.sqrt(fm * r / m)
v2 = math.sqrt(fw * r / m)
Q.append(SQ(1, 'horiz',
    r'一輛質量為 1000 kg 的汽車在一個水平的迴旋處沿半徑 25 m 的圓周行駛。在乾爽的天氣下，路面對輪胎可提供的最大側向摩擦力為 7200 N。',
    r'A car of mass 1000 kg travels round a level roundabout along a circle of radius 25 m. In dry weather, the maximum sideways friction the road can exert on the tyres is 7200 N.',
    [P(1, 2, r'哪一個力提供汽車所需的向心力？', r'Which force provides the centripetal force needed by the car?',
       r'路面對輪胎的側向摩擦力 \quad 1', r'The sideways friction of the road on the tyres \quad 1', '1'),
     P(2, 3, r'求汽車在乾爽天氣下能安全駛過迴旋處的最高速率。', r'Find the maximum speed at which the car can go round the roundabout safely in dry weather.',
       r'$f_{\max}=\dfrac{mv^2}{r}$：$7200=\dfrac{1000v^2}{25}$ \quad 1M\\ $v=%s$ m s$^{-1}$ \quad 1A' % sf(v1),
       r'$f_{\max}=\dfrac{mv^2}{r}$: $7200=\dfrac{1000v^2}{25}$ \quad 1M\\ $v=%s$ m s$^{-1}$ \quad 1A' % sf(v1), '1M+1A'),
     P(2, 3, r'下雨時最大側向摩擦力減至 4500 N。求這時的最高安全速率。', r'In the rain the maximum sideways friction drops to 4500 N. Find the maximum safe speed now.',
       r'$4500=\dfrac{1000v^2}{25}$ \quad 1M\\ $v=%s$ m s$^{-1}$ \quad 1A' % sf(v2),
       r'$4500=\dfrac{1000v^2}{25}$ \quad 1M\\ $v=%s$ m s$^{-1}$ \quad 1A' % sf(v2), '1M+1A')]))

a, c, th, m = 3.0, 4.0, 37, 90
r = a + c * sin(th)
Tn = m * G / cos(th)
w = math.sqrt(G * tan(th) / r)
Tp = 2 * PI / w
Q.append(SQ(3, 'horiz',
    r'圖 1 顯示遊樂場的「飛椅」。橫臂長 3.0 m，固定在豎直轉軸上；座椅以長 4.0 m 的鏈掛在橫臂末端。轉軸勻速轉動時，鏈與豎直線成 $37^\circ$，座椅在水平面上作勻速圓周運動。座椅連乘客的質量為 90 kg，鏈的質量可忽略。' + GZ,
    r'Figure 1 shows a "chair-o-plane" ride. An arm of length 3.0 m is fixed to a vertical axis, and a chair hangs from the end of the arm on a chain of length 4.0 m. When the axis rotates uniformly, the chain makes $37^\circ$ with the vertical and the chair moves in a uniform horizontal circle. The mass of the chair with its rider is 90 kg; the mass of the chain is negligible.' + GE,
    [P(1, 2, r'求座椅的圓周運動半徑 $r$。', r'Find the radius $r$ of the circle of the chair.',
       r'$r=3.0+4.0\sin37^\circ=%s$ m \quad 1A' % sf(r), r'$r=3.0+4.0\sin37^\circ=%s$ m \quad 1A' % sf(r), '1A'),
     P(2, 3, r'求鏈的張力。', r'Find the tension in the chain.',
       r'$T\cos37^\circ=mg$ \quad 1M\\ $T=\dfrac{90\times9.81}{\cos37^\circ}=%s$ N \quad 1A' % sf(Tn),
       r'$T\cos37^\circ=mg$ \quad 1M\\ $T=\dfrac{90\times9.81}{\cos37^\circ}=%s$ N \quad 1A' % sf(Tn), '1M+1A'),
     P(3, 4, r'求轉軸轉動的周期。', r'Find the period of rotation of the axis.',
       r'$T\sin37^\circ=m\omega^2r$，所以 $g\tan37^\circ=\omega^2r$ \quad 1M\\ $\omega=\sqrt{\dfrac{9.81\tan37^\circ}{%s}}=%s$ rad s$^{-1}$ \quad 1M\\ 周期 $=\dfrac{2\pi}{\omega}=%s$ s \quad 1A' % (sf(r), sf(w), sf(Tp)),
       r'$T\sin37^\circ=m\omega^2r$, so $g\tan37^\circ=\omega^2r$ \quad 1M\\ $\omega=\sqrt{\dfrac{9.81\tan37^\circ}{%s}}=%s$ rad s$^{-1}$ \quad 1M\\ Period $=\dfrac{2\pi}{\omega}=%s$ s \quad 1A' % (sf(r), sf(w), sf(Tp)), '1M+1M+1A'),
     P(2, 3, r'一名較重的乘客坐上另一張相同的座椅（鏈長相同）。他的鏈與豎直線所成的角會比 $37^\circ$ 大、小還是相同？解釋你的答案。', r'A heavier rider sits on another identical chair (same chain length). Will the angle of his chain with the vertical be larger than, smaller than or equal to $37^\circ$? Explain your answer.',
       r'相同。 \quad 1\\ 由 $T\cos\theta=mg$ 及 $T\sin\theta=m\omega^2r$ 得 $\tan\theta=\dfrac{\omega^2(3.0+4.0\sin\theta)}{g}$，式中沒有 $m$，在相同的 $\omega$ 下角度與質量無關。 \quad 1',
       r'The same. \quad 1\\ From $T\cos\theta=mg$ and $T\sin\theta=m\omega^2r$, $\tan\theta=\dfrac{\omega^2(3.0+4.0\sin\theta)}{g}$, which contains no $m$; at the same $\omega$ the angle does not depend on the mass. \quad 1', '1+1')],
    **figs(fig_chair, '3.0 m', '4.0 m', r'$37^\circ$', ang=37)))

r, th, m = 25, 42, 80
v = math.sqrt(r * G * tan(th))
N = m * G / cos(th)
Q.append(SQ(2, 'horiz',
    r'單車場的彎道是傾斜的。圖 1 顯示一名單車手在彎道上的截面圖，彎道半徑為 25 m，賽道與水平成 $42^\circ$。單車手連單車的質量為 80 kg。' + GZ,
    r'The bends of a velodrome are banked. Figure 1 shows a cross-section of a cyclist on a bend of radius 25 m, with the track at $42^\circ$ to the horizontal. The total mass of the cyclist and bicycle is 80 kg.' + GE,
    [P(2, 3, r'求單車手不需側向摩擦力而轉彎的速率。', r'Find the speed at which the cyclist can go round without needing any sideways friction.',
       r'$\tan42^\circ=\dfrac{v^2}{rg}$ \quad 1M\\ $v=\sqrt{25\times9.81\times\tan42^\circ}=%s$ m s$^{-1}$ \quad 1A' % sf(v),
       r'$\tan42^\circ=\dfrac{v^2}{rg}$ \quad 1M\\ $v=\sqrt{25\times9.81\times\tan42^\circ}=%s$ m s$^{-1}$ \quad 1A' % sf(v), '1M+1A'),
     P(2, 3, r'以這速率轉彎時，求賽道對單車的正向反作用力。', r'At this speed, find the normal reaction of the track on the bicycle.',
       r'$N=\dfrac{mg}{\cos42^\circ}=\dfrac{80\times9.81}{\cos42^\circ}$ \quad 1M\\ $=%s$ N \quad 1A' % sf(N),
       r'$N=\dfrac{mg}{\cos42^\circ}=\dfrac{80\times9.81}{\cos42^\circ}$ \quad 1M\\ $=%s$ N \quad 1A' % sf(N), '1M+1A'),
     P(2, 3, r'在一次熱身中，單車手以 6.0 m s$^{-1}$ 慢速駛過這彎道。描述單車有甚麼趨勢，並指出摩擦力的方向。', r'During a warm-up, the cyclist rides slowly round this bend at 6.0 m s$^{-1}$. Describe the tendency of the bicycle and state the direction of the friction.',
       r'所需向心力小於 $N\sin42^\circ$，單車有沿賽道向下（向內）滑的趨勢。 \quad 1\\ 摩擦力沿賽道向上。 \quad 1',
       r'The centripetal force needed is less than $N\sin42^\circ$, so the bicycle tends to slide down (inwards) along the track. \quad 1\\ Friction acts up the track. \quad 1', '1+1')],
    **figs(fig_bank, TX['zh']['cyc'], r'$42^\circ$', ang=42)))
Q[-1]['fig_en'] = fig_bank('en', TX['en']['cyc'], r'$42^\circ$', ang=42)

r, v, gauge = 600, 30, 1.435
x = v ** 2 / (r * G)
th = adeg(math.atan, x)
dh = gauge * sin(th)
Q.append(SQ(2, 'horiz',
    r'一段鐵路彎軌的半徑為 600 m。為使火車以 30 m s$^{-1}$ 駛過時車輪凸緣不受路軌的側向推力，工程師把外軌墊高，使軌道傾斜（圖 1）。兩條路軌之間的距離（軌距）為 1.435 m。' + GZ,
    r'A curved section of railway track has a radius of 600 m. So that a train passing at 30 m s$^{-1}$ receives no sideways push on its wheel flanges from the rails, engineers raise the outer rail and bank the track (Figure 1). The distance between the two rails (the gauge) is 1.435 m.' + GE,
    [P(1, 2, r'若軌道沒有傾斜（兩條路軌同高），哪一個力提供火車所需的向心力？', r'If the track were not banked (both rails at the same level), which force would provide the centripetal force needed by the train?',
       r'外軌對車輪凸緣向內的側向推力 \quad 1', r'The inward sideways push of the outer rail on the wheel flanges \quad 1', '1'),
     P(2, 3, r'求軌道所需的傾角。', r'Find the angle of banking needed.',
       r'$\tan\theta=\dfrac{v^2}{rg}=\dfrac{30^2}{600\times9.81}=%s$ \quad 1M\\ $\theta=%s^\circ$ \quad 1A' % (sf(x), sf(th)),
       r'$\tan\theta=\dfrac{v^2}{rg}=\dfrac{30^2}{600\times9.81}=%s$ \quad 1M\\ $\theta=%s^\circ$ \quad 1A' % (sf(x), sf(th)), '1M+1A'),
     P(2, 3, r'求外軌須比內軌高出多少（圖 1 中的 $h$）。', r'Find how much higher the outer rail must be than the inner rail ($h$ in Figure 1).',
       r'高度差 $=1.435\sin\theta=1.435\sin%s^\circ$ \quad 1M\\ $=%s$ m \quad 1A' % (sf(th), sf(dh)),
       r'Height difference $=1.435\sin\theta=1.435\sin%s^\circ$ \quad 1M\\ $=%s$ m \quad 1A' % (sf(th), sf(dh)), '1M+1A'),
     P(2, 3, r'一列貨運火車以 15 m s$^{-1}$ 駛過這段彎軌。哪一條路軌會對車輪凸緣施加側向推力？解釋你的答案。', r'A freight train passes along this curve at 15 m s$^{-1}$. Which rail exerts a sideways push on the wheel flanges? Explain your answer.',
       r'內軌。 \quad 1\\ 速率低於設計速率，正向反作用力的水平分量大於所需的向心力，火車有向內（向下）滑的趨勢，內軌把車輪凸緣向外推。 \quad 1',
       r'The inner rail. \quad 1\\ The speed is below the design speed, so the horizontal component of the normal reaction is more than the centripetal force needed; the train tends to slide inwards (down), and the inner rail pushes the flanges outwards. \quad 1', '1+1')],
    **figs(fig_rails, r'$\theta$', '1.435 m', '$h$')))

m, Lg, th = 0.10, 1.0, 70
Tn = m * G / cos(th)
r = Lg * sin(th)
v = math.sqrt(Tn * sin(th) * r / m)
Q.append(SQ(2, 'horiz',
    r'一名學生把一個質量為 0.10 kg 的小球繫於長 1.0 m 的輕繩一端，握着繩的另一端在頭頂上方揮動，使小球在水平面上作勻速圓周運動，手保持不動。繩與豎直線成 $70^\circ$。' + GZ,
    r'A student ties a small ball of mass 0.10 kg to one end of a light string of length 1.0 m. Holding the other end still above her head, she whirls the ball in a uniform horizontal circle. The string makes $70^\circ$ with the vertical.' + GE,
    [P(2, 3, r'學生發現無論怎樣用力揮動，繩都不能完全水平。解釋原因。', r'The student finds that however hard she whirls the ball, the string can never be exactly horizontal. Explain why.',
       r'小球的重量向下，必須由張力的豎直分量平衡； \quad 1\\ 繩若水平，張力沒有豎直分量，小球在豎直方向受不平衡的力。 \quad 1',
       r'The weight of the ball acts downwards and must be balanced by the vertical component of the tension; \quad 1\\ if the string were horizontal, the tension would have no vertical component and there would be an unbalanced vertical force. \quad 1', '1+1'),
     P(2, 3, r'求繩的張力。', r'Find the tension in the string.',
       r'$T\cos70^\circ=mg$ \quad 1M\\ $T=\dfrac{0.10\times9.81}{\cos70^\circ}=%s$ N \quad 1A' % sf(Tn),
       r'$T\cos70^\circ=mg$ \quad 1M\\ $T=\dfrac{0.10\times9.81}{\cos70^\circ}=%s$ N \quad 1A' % sf(Tn), '1M+1A'),
     P(2, 3, r'求小球的速率。', r'Find the speed of the ball.',
       r'$r=1.0\sin70^\circ=%s$ m；$T\sin70^\circ=\dfrac{mv^2}{r}$ \quad 1M\\ $v=%s$ m s$^{-1}$ \quad 1A' % (sf(r), sf(v)),
       r'$r=1.0\sin70^\circ=%s$ m; $T\sin70^\circ=\dfrac{mv^2}{r}$ \quad 1M\\ $v=%s$ m s$^{-1}$ \quad 1A' % (sf(r), sf(v)), '1M+1A')]))

m, fm = 1250, 8000
rs = [20, 40, 80]
vs = [math.sqrt(fm * x / m) for x in rs]
Q.append(SQ(1, 'horiz',
    r'一輛質量為 1250 kg 的汽車在水平路面上轉彎，路面對輪胎可提供的最大側向摩擦力為 8000 N。表 1 列出汽車在不同半徑的彎道上的最高安全速率 $v_{\max}$，其中兩格未填。',
    r'A car of mass 1250 kg turns on level roads, and the maximum sideways friction the road can exert on the tyres is 8000 N. Table 1 lists the maximum safe speed $v_{\max}$ of the car on bends of different radii; two entries are missing.',
    [P(2, 3, r'證明半徑為 40 m 時 $v_{\max}=%s$ m s$^{-1}$。' % sf(vs[1]), r'Show that $v_{\max}=%s$ m s$^{-1}$ when the radius is 40 m.' % sf(vs[1]),
       r'$f_{\max}=\dfrac{mv_{\max}^2}{r}$：$8000=\dfrac{1250v_{\max}^2}{40}$ \quad 1M\\ $v_{\max}=%s$ m s$^{-1}$ \quad 1' % sf(vs[1]),
       r'$f_{\max}=\dfrac{mv_{\max}^2}{r}$: $8000=\dfrac{1250v_{\max}^2}{40}$ \quad 1M\\ $v_{\max}=%s$ m s$^{-1}$ \quad 1' % sf(vs[1]), '1M+1'),
     P(2, 3, r'求表中半徑為 20 m 及 80 m 時的 $v_{\max}$。', r'Find $v_{\max}$ for radii 20 m and 80 m in the table.',
       r'20 m：$%s$ m s$^{-1}$ \quad 1A\\ 80 m：$%s$ m s$^{-1}$ \quad 1A' % (sf(vs[0]), sf(vs[2])),
       r'20 m: $%s$ m s$^{-1}$ \quad 1A\\ 80 m: $%s$ m s$^{-1}$ \quad 1A' % (sf(vs[0]), sf(vs[2])), '1A+1A'),
     P(2, 3, r'解釋為何急彎（半徑較小）前的路牌顯示較低的車速限制。', r'Explain why road signs before sharp bends (small radius) show lower speed limits.',
       r'$v_{\max}=\sqrt{\dfrac{f_{\max}r}{m}}\propto\sqrt{r}$，半徑較小，最高安全速率較低。 \quad 1\\ 車速若超過 $v_{\max}$，摩擦力不足以提供所需的向心力，汽車會打滑而沿切線方向衝出。 \quad 1',
       r'$v_{\max}=\sqrt{\dfrac{f_{\max}r}{m}}\propto\sqrt{r}$, so a smaller radius gives a lower maximum safe speed. \quad 1\\ Above $v_{\max}$, friction cannot provide the centripetal force needed and the car skids off along the tangent. \quad 1', '1+1')],
    fig_zh=tabfig([[r'彎道半徑 / m', '20', '40', '80'], [r'$v_{\max}$ / m s$^{-1}$', '?', sf(vs[1]), '?']]),
    fig_en=tabfig([[r'Radius of bend / m', '20', '40', '80'], [r'$v_{\max}$ / m s$^{-1}$', '?', sf(vs[1]), '?']]),
    cap_zh='表 1', cap_en='Table 1'))

hd, r, m = 15, 20, 630
v = math.sqrt(2 * G * hd)
x = v ** 2 / (r * G)
th = adeg(math.atan, x)
N = m * G / math.cos(math.atan(x))
SLED = dict(ang=th, W=2.6, cx=1.7, ax=2.0, ay=2.6 * tan(th) + 0.4)
Q.append(SQ(3, 'horiz',
    r'一部雪橇（連乘客質量 630 kg）由靜止開始沿冰道滑下，下降了 15 m 的垂直高度後到達一個半徑為 20 m 的水平彎位。冰道的彎位是一道弧形的冰牆，雪橇會沿牆向上「爬」，直至所在位置的牆面傾角剛好使雪橇不需側向摩擦力而轉彎（圖 1）。假設冰道光滑，空氣阻力可忽略。' + GZ,
    r'A bobsleigh (total mass with riders 630 kg) starts from rest and slides down an ice track. After a vertical drop of 15 m it reaches a horizontal bend of radius 20 m. At the bend the track is a curved ice wall; the sled rides up the wall until the wall at its position is tilted at just the right angle for the sled to go round without sideways friction (Figure 1). Assume the track is smooth and air resistance is negligible.' + GE,
    [P(2, 3, r'求雪橇到達彎位時的速率。', r'Find the speed of the sled when it reaches the bend.',
       r'$mgh=\dfrac{1}{2}mv^2$ \quad 1M\\ $v=\sqrt{2\times9.81\times15}=%s$ m s$^{-1}$ \quad 1A' % sf(v),
       r'$mgh=\dfrac{1}{2}mv^2$ \quad 1M\\ $v=\sqrt{2\times9.81\times15}=%s$ m s$^{-1}$ \quad 1A' % sf(v), '1M+1A'),
     P(2, 3, r'求雪橇在彎位所在位置的牆面傾角 $\theta$。（雪橇爬升的高度很小，可忽略其對速率的影響。）', r'Find the angle of tilt $\theta$ of the wall at the position of the sled on the bend. (The sled rises very little, so its effect on the speed can be neglected.)',
       r'$\tan\theta=\dfrac{v^2}{rg}=\dfrac{2\times9.81\times15}{20\times9.81}=%s$ \quad 1M\\ $\theta=%s^\circ$ \quad 1A' % (sf(x), sf(th)),
       r'$\tan\theta=\dfrac{v^2}{rg}=\dfrac{2\times9.81\times15}{20\times9.81}=%s$ \quad 1M\\ $\theta=%s^\circ$ \quad 1A' % (sf(x), sf(th)), '1M+1A'),
     P(3, 4, r'求冰牆對雪橇的正向反作用力，並由此解釋乘客為何在彎位感到身體「變重」。', r'Find the normal reaction of the ice wall on the sled, and hence explain why the riders feel "heavier" on the bend.',
       r'$N=\dfrac{mg}{\cos\theta}=\dfrac{630\times9.81}{\cos%s^\circ}$ \quad 1M\\ $=%s$ N \quad 1A\\ 這是重量的 %s 倍；乘客受座位的推力也大於自身的重量，所以感到變重。 \quad 1' % (sf(th), Fm(N), sf(N / (m * G))),
       r'$N=\dfrac{mg}{\cos\theta}=\dfrac{630\times9.81}{\cos%s^\circ}$ \quad 1M\\ $=%s$ N \quad 1A\\ This is %s times the weight; the seat also pushes on each rider with more than his weight, so they feel heavier. \quad 1' % (sf(th), Fm(N), sf(N / (m * G))), '1M+1A+1')],
    **figs(fig_bank, TX['zh']['sled'], r'$\theta$', **SLED)))
Q[-1]['fig_en'] = fig_bank('en', TX['en']['sled'], r'$\theta$', **SLED)

# ======================================================================
#  horiz — S（7）
# ======================================================================
r, th = 150, 10
v = math.sqrt(r * G * tan(th))
Q.append(S(1, 'horiz', 2, 3,
    r'一條傾斜彎道的半徑為 150 m，路面與水平成 $10^\circ$。求這彎道的設計速率（即汽車不需側向摩擦力而轉彎的速率）。' + GZ,
    r'A banked bend has a radius of 150 m and the road makes $10^\circ$ with the horizontal. Find the design speed of the bend (the speed at which a car needs no sideways friction).' + GE,
    r'$\tan10^\circ=\dfrac{v^2}{rg}$ \quad 1M\\ $v=\sqrt{150\times9.81\times\tan10^\circ}=%s$ m s$^{-1}$ \quad 1A' % sf(v),
    r'$\tan10^\circ=\dfrac{v^2}{rg}$ \quad 1M\\ $v=\sqrt{150\times9.81\times\tan10^\circ}=%s$ m s$^{-1}$ \quad 1A' % sf(v)))

m, fm, v = 900, 5400, 15
r = m * v ** 2 / fm
Q.append(S(1, 'horiz', 2, 3,
    r'一輛質量為 900 kg 的汽車以 15 m s$^{-1}$ 在水平路面上轉彎，路面可提供的最大側向摩擦力為 5400 N。求汽車能安全駛過的彎道的最小半徑。',
    r'A car of mass 900 kg turns on a level road at 15 m s$^{-1}$. The maximum sideways friction the road can provide is 5400 N. Find the minimum radius of a bend the car can go round safely.',
    r'$f_{\max}=\dfrac{mv^2}{r_{\min}}$ \quad 1M\\ $r_{\min}=\dfrac{900\times15^2}{5400}=%s$ m \quad 1A' % sf(r),
    r'$f_{\max}=\dfrac{mv^2}{r_{\min}}$ \quad 1M\\ $r_{\min}=\dfrac{900\times15^2}{5400}=%s$ m \quad 1A' % sf(r)))

Lg, th = 0.75, 28
r = Lg * sin(th)
v = math.sqrt(G * r * tan(th))
Q.append(S(2, 'horiz', 3, 4,
    r'一個擺錘以長 0.75 m 的輕繩懸掛，作圓錐擺運動，繩與豎直線成 $28^\circ$。求擺錘的速率。' + GZ,
    r'A bob hanging on a light string of length 0.75 m moves as a conical pendulum with the string at $28^\circ$ to the vertical. Find the speed of the bob.' + GE,
    r'$r=0.75\sin28^\circ=%s$ m \quad 1M\\ $\tan28^\circ=\dfrac{v^2}{rg}$ \quad 1M\\ $v=\sqrt{9.81\times%s\times\tan28^\circ}=%s$ m s$^{-1}$ \quad 1A' % (sf(r), sf(r), sf(v)),
    r'$r=0.75\sin28^\circ=%s$ m \quad 1M\\ $\tan28^\circ=\dfrac{v^2}{rg}$ \quad 1M\\ $v=\sqrt{9.81\times%s\times\tan28^\circ}=%s$ m s$^{-1}$ \quad 1A' % (sf(r), sf(r), sf(v))))

v, r = 7.5, 15
th = adeg(math.atan, v ** 2 / (r * G))
Q.append(S(1, 'horiz', 2, 3,
    r'一名單車手以 7.5 m s$^{-1}$ 在水平路面上沿半徑 15 m 的彎道轉彎，單車向彎內傾斜，使路面對單車的合力通過重心。求單車與豎直線所成的角。' + GZ,
    r'A cyclist rides round a bend of radius 15 m on a level road at 7.5 m s$^{-1}$, leaning inwards so that the resultant force of the road on the bicycle passes through the centre of gravity. Find the angle between the bicycle and the vertical.' + GE,
    r'$\tan\theta=\dfrac{v^2}{rg}=\dfrac{7.5^2}{15\times9.81}$ \quad 1M\\ $\theta=%s^\circ$ \quad 1A' % sf(th),
    r'$\tan\theta=\dfrac{v^2}{rg}=\dfrac{7.5^2}{15\times9.81}$ \quad 1M\\ $\theta=%s^\circ$ \quad 1A' % sf(th)))

h = 0.35
Tp = 2 * PI * math.sqrt(h / G)
Q.append(S(2, 'horiz', 2, 3,
    r'一個圓錐擺的擺錘在懸掛點下方 0.35 m 的水平面上作勻速圓周運動。求擺錘的運動周期。' + GZ,
    r'The bob of a conical pendulum moves in a uniform circle in a horizontal plane 0.35 m below the point of suspension. Find the period of the motion.' + GE,
    r'$\omega^2=\dfrac{g}{L\cos\theta}=\dfrac{g}{h}$，周期 $=2\pi\sqrt{\dfrac{h}{g}}$ \quad 1M\\ $=2\pi\sqrt{\dfrac{0.35}{9.81}}=%s$ s \quad 1A' % sf(Tp),
    r'$\omega^2=\dfrac{g}{L\cos\theta}=\dfrac{g}{h}$, period $=2\pi\sqrt{\dfrac{h}{g}}$ \quad 1M\\ $=2\pi\sqrt{\dfrac{0.35}{9.81}}=%s$ s \quad 1A' % sf(Tp)))

a, c, th = 2.0, 3.0, 40
r = a + c * sin(th)
v = math.sqrt(G * r * tan(th))
Q.append(S(3, 'horiz', 3, 4,
    r'遊樂場「飛椅」的橫臂長 2.0 m，座椅以長 3.0 m 的鏈掛在橫臂末端。轉動時鏈與豎直線成 $40^\circ$，座椅在水平面上作勻速圓周運動。求座椅的速率。' + GZ,
    r'In a "chair-o-plane" ride, the arm is 2.0 m long and a chair hangs from its end on a chain of length 3.0 m. When rotating, the chain makes $40^\circ$ with the vertical and the chair moves in a uniform horizontal circle. Find the speed of the chair.' + GE,
    r'$r=2.0+3.0\sin40^\circ=%s$ m \quad 1M\\ $\tan40^\circ=\dfrac{v^2}{rg}$ \quad 1M\\ $v=\sqrt{9.81\times%s\times\tan40^\circ}=%s$ m s$^{-1}$ \quad 1A' % (sf(r), sf(r), sf(v)),
    r'$r=2.0+3.0\sin40^\circ=%s$ m \quad 1M\\ $\tan40^\circ=\dfrac{v^2}{rg}$ \quad 1M\\ $v=\sqrt{9.81\times%s\times\tan40^\circ}=%s$ m s$^{-1}$ \quad 1A' % (sf(r), sf(r), sf(v))))

v0 = 22
v = v0 * math.sqrt(0.70)
Q.append(S(2, 'horiz', 2, 3,
    r'在乾爽的路面上，汽車能安全駛過某水平彎道的最高速率為 22 m s$^{-1}$。結冰後，路面可提供的最大側向摩擦力減少了 30%%（即變為原來的 0.70 倍）。求結冰後的最高安全速率。'.replace('30%%', r'30\%'),
    r'On a dry road, the maximum safe speed of a car on a certain level bend is 22 m s$^{-1}$. When the road is icy, the maximum sideways friction the road can provide is reduced by 30\% (i.e. to 0.70 times its original value). Find the maximum safe speed on the icy road.',
    r'$f_{\max}=\dfrac{mv^2}{r}$，$v\propto\sqrt{f_{\max}}$ \quad 1M\\ $v=22\times\sqrt{0.70}=%s$ m s$^{-1}$ \quad 1A' % sf(v),
    r'$f_{\max}=\dfrac{mv^2}{r}$, $v\propto\sqrt{f_{\max}}$ \quad 1M\\ $v=22\times\sqrt{0.70}=%s$ m s$^{-1}$ \quad 1A' % sf(v)))

# ======================================================================
#  vert — MC（16）
# ======================================================================
v = 8.5
r = v ** 2 / G
Q.append(mcn(1, 'vert',
    r'過山車車廂經過一個豎直圓環的最高點時，乘客即使沒有安全帶也剛好不會離開座位所需的最低速率為 8.5 m s$^{-1}$。圓環的半徑是多少？' + GZ,
    r'The minimum speed at which a roller-coaster car can pass the highest point of a vertical loop with the riders just staying in their seats, even without safety belts, is 8.5 m s$^{-1}$. What is the radius of the loop?' + GE,
    r, [(v / G, '漏了 $v$ 的平方', 'forgets to square $v$'),
        (v ** 2 / (2 * G), '誤用 $\\dfrac{1}{2}mv^2=mgr$', 'wrongly uses $\\dfrac{1}{2}mv^2=mgr$'),
        (2 * v ** 2 / G, '求得直徑而不是半徑', 'finds the diameter instead of the radius')],
    'm', r'最低速率時只有重量提供向心力：$mg=\dfrac{mv^2}{r}$，$r=\dfrac{v^2}{g}=\dfrac{8.5^2}{9.81}=%s$ m' % sf(r),
    r'At the minimum speed only the weight provides the centripetal force: $mg=\dfrac{mv^2}{r}$, $r=\dfrac{v^2}{g}=\dfrac{8.5^2}{9.81}=%s$ m' % sf(r)))

r = 36
v = math.sqrt(0.25 * G * r)
Q.append(mcn(2, 'vert',
    r'一輛汽車駛過拱橋的最高點，拱橋頂部可視為半徑 36 m 的圓弧。在最高點，路面對汽車的正向反作用力是汽車重量的 0.75 倍。汽車在最高點的速率是多少？' + GZ,
    r'A car passes the highest point of a hump-backed bridge whose top can be treated as a circular arc of radius 36 m. At the top, the normal reaction of the road on the car is 0.75 times the weight of the car. What is the speed of the car at the top?' + GE,
    v, [(math.sqrt(0.75 * G * r), '以 $\\dfrac{mv^2}{r}=0.75mg$ 計算', 'uses $\\dfrac{mv^2}{r}=0.75mg$'),
        (math.sqrt(G * r), '求得汽車剛離開路面的速率', 'finds the speed at which the car just leaves the road'),
        (math.sqrt(1.75 * G * r), '把正向反作用力當作向下（$N+mg$）', 'takes the normal reaction as downwards ($N+mg$)')],
    MS, r'$mg-N=\dfrac{mv^2}{r}$，$mg-0.75mg=\dfrac{mv^2}{r}$，$v=\sqrt{0.25gr}=\sqrt{0.25\times9.81\times36}=%s$ m s$^{-1}$' % sf(v),
    r'$mg-N=\dfrac{mv^2}{r}$, $mg-0.75mg=\dfrac{mv^2}{r}$, $v=\sqrt{0.25gr}=\sqrt{0.25\times9.81\times36}=%s$ m s$^{-1}$' % sf(v)))

Q.append(mct(1, 'vert',
    r'一名乘客坐在翻圈過山車上，以最低的可能速率經過豎直圓環的最高點（沒有安全帶也不會跌出座位）。在最高點，以下哪一項正確？',
    r'A rider in a looping roller coaster passes the highest point of a vertical loop at the lowest possible speed (without falling out of the seat even without a safety belt). Which of the following is correct at the highest point?',
    ['作用於乘客的合力為零', '座位對乘客的作用力等於乘客的重量', '乘客的加速度為零', '只有乘客的重量作用於乘客'],
    ['The net force on the rider is zero.', 'The force of the seat on the rider equals the rider’s weight.', 'The acceleration of the rider is zero.', 'Only the weight of the rider acts on the rider.'],
    'D', r'以最低速率經過時，座位的作用力剛好為零，重量獨自提供向心力 $mg=\dfrac{mv^2}{r}$。合力等於重量（不為零），加速度為 $g$ 向下（指向圓心），所以 A、C 錯；B 錯，座位的作用力為零。',
    r'At the lowest speed the seat force is just zero and the weight alone provides the centripetal force, $mg=\dfrac{mv^2}{r}$. The net force equals the weight (not zero) and the acceleration is $g$ downwards (towards the centre), so A and C are wrong; B is wrong as the seat force is zero.'))

oz, oe = o3('1', '2', '13', '123')
Q.append(mct(2, 'vert',
    r'一個小球繫於長 $L$ 的輕繩一端，繩的另一端固定於 O。把繩拉直至水平，然後由靜止釋放小球（見下圖）。不計空氣阻力。以下哪些有關小球在最低點的陳述是正確的？\\(1) 繩的張力等於小球重量的 3 倍，與 $L$ 無關。\\(2) 小球的速率與 $L$ 無關。\\(3) 小球的向心加速度為 $2g$。',
    r'A small ball is tied to one end of a light string of length $L$ whose other end is fixed at O. The string is held taut and horizontal, and the ball is released from rest (see the figure). Neglect air resistance. Which of the following statements about the ball at the lowest point is/are correct?\\(1) The tension in the string is 3 times the weight of the ball, independent of $L$.\\(2) The speed of the ball is independent of $L$.\\(3) The centripetal acceleration of the ball is $2g$.',
    oz, oe, 'C', r'能量守恆：$\dfrac{1}{2}mv^2=mgL$，$v=\sqrt{2gL}$，與 $L$ 有關，(2) 錯。向心加速度 $a=\dfrac{v^2}{L}=2g$，(3) 正確。$T-mg=m(2g)$，$T=3mg$，與 $L$ 無關，(1) 正確。',
    r'Energy conservation: $\dfrac{1}{2}mv^2=mgL$, $v=\sqrt{2gL}$, which depends on $L$, so (2) is wrong. Centripetal acceleration $a=\dfrac{v^2}{L}=2g$, so (3) is correct. $T-mg=m(2g)$, $T=3mg$, independent of $L$, so (1) is correct.',
    **figs(fig_pend, '', '$L$', ang=90, cap=False)))

r = 0.30
Q.append(mcn(2, 'vert',
    r'一架玩具車由靜止從光滑路軌上某高度滑下，然後進入一個半徑為 0.30 m 的豎直圓環（見下圖）。要玩具車能經過圓環最高點 C 而不離開路軌，A 點最少要比圓環最低點 B 高多少？',
    r'A toy car slides from rest down a smooth track from a certain height and then enters a vertical loop of radius 0.30 m (see the figure). For the car to pass the top C of the loop without leaving the track, what is the minimum height of A above the bottom B of the loop?',
    2.5 * r, [(2 * r, '只要求玩具車能到達 C（忽略 C 點所需的速率）', 'only requires the car to reach C (ignores the speed needed at C)'),
              (1.5 * r, '以 C 點的高度為 $r$', 'takes the height of C as $r$'),
              (3 * r, '以 C 點的動能為 $mgr$（漏了 $\\dfrac{1}{2}$）', 'takes the kinetic energy at C as $mgr$ (omits the $\\dfrac{1}{2}$)')],
    'm', r'在 C：$v^2\ge gr$。能量守恆：$mgh=mg(2r)+\dfrac{1}{2}mv^2\ge2mgr+\dfrac{1}{2}mgr$，$h_{\min}=2.5r=%s$ m' % sf(2.5 * r),
    r'At C: $v^2\ge gr$. Energy conservation: $mgh=mg(2r)+\dfrac{1}{2}mv^2\ge2mgr+\dfrac{1}{2}mgr$, $h_{\min}=2.5r=%s$ m' % sf(2.5 * r),
    **figs(fig_loop, '$h$', '0.30 m', cap=False)))

m = 0.050
N6 = 3 * m * G
Q.append(mcn(3, 'vert',
    r'一架質量為 0.050 kg 的玩具車由靜止從光滑路軌上的 A 點滑下，A 點比豎直圓環的最低點高 $4r$，其中 $r$ 為圓環半徑。玩具車經過圓環最高點時，路軌對它的作用力是多少？' + GZ,
    r'A toy car of mass 0.050 kg slides from rest from point A on a smooth track. A is $4r$ above the bottom of a vertical loop of radius $r$. What is the force of the track on the car when it passes the top of the loop?' + GE,
    N6, [(4 * m * G, '求得 $\\dfrac{mv^2}{r}$ 後忘記減去重量', 'finds $\\dfrac{mv^2}{r}$ but forgets to subtract the weight'),
         (5 * m * G, '把重量加上而不是減去', 'adds the weight instead of subtracting it'),
         (7 * m * G, '以下降高度為 $4r$（忘了最高點高 $2r$）', 'takes the drop in height as $4r$ (forgets that the top is $2r$ high)')],
    'N', r'能量守恆：$\dfrac{1}{2}mv^2=mg(4r-2r)$，$v^2=4gr$；在最高點 $N+mg=\dfrac{mv^2}{r}=4mg$，$N=3mg=3\times0.050\times9.81=%s$ N' % sf(N6),
    r'Energy conservation: $\dfrac{1}{2}mv^2=mg(4r-2r)$, $v^2=4gr$; at the top $N+mg=\dfrac{mv^2}{r}=4mg$, $N=3mg=3\times0.050\times9.81=%s$ N' % sf(N6)))

r = 50
v = math.sqrt(0.8 * G * r)
Q.append(mcn(2, 'vert',
    r'一條道路經過一個凹位，凹位底部可視為半徑 50 m 的圓弧。為了乘客舒適，路面對汽車的正向反作用力不可超過汽車重量的 1.8 倍。汽車駛過凹位底部的最高速率是多少？' + GZ,
    r'A road passes through a dip whose bottom can be treated as a circular arc of radius 50 m. For the comfort of passengers, the normal reaction of the road on a car must not exceed 1.8 times the weight of the car. What is the maximum speed of a car at the bottom of the dip?' + GE,
    v, [(math.sqrt(1.8 * G * r), '以 $\\dfrac{mv^2}{r}=1.8mg$ 計算，漏了減去重量', 'uses $\\dfrac{mv^2}{r}=1.8mg$, forgetting to subtract the weight'),
        (math.sqrt(2.8 * G * r), '把重量加上而不是減去', 'adds the weight instead of subtracting it'),
        (0.8 * G * r, '漏了開方', 'forgets the square root')],
    MS, r'$N-mg=\dfrac{mv^2}{r}$，$1.8mg-mg=\dfrac{mv^2}{r}$，$v=\sqrt{0.8gr}=\sqrt{0.8\times9.81\times50}=%s$ m s$^{-1}$' % sf(v),
    r'$N-mg=\dfrac{mv^2}{r}$, $1.8mg-mg=\dfrac{mv^2}{r}$, $v=\sqrt{0.8gr}=\sqrt{0.8\times9.81\times50}=%s$ m s$^{-1}$' % sf(v)))

vt, r = 2.5, 0.60
vb = math.sqrt(vt ** 2 + 4 * G * r)
Q.append(mcn(2, 'vert',
    r'一個小球繫於長 0.60 m 的輕繩一端，在豎直平面上繞繩的另一端作圓周運動。小球經過最高點時的速率為 2.5 m s$^{-1}$。不計空氣阻力，小球經過最低點時的速率是多少？' + GZ,
    r'A small ball tied to one end of a light string of length 0.60 m moves in a vertical circle about the other end. Its speed at the highest point is 2.5 m s$^{-1}$. Neglecting air resistance, what is its speed at the lowest point?' + GE,
    vb, [(math.sqrt(vt ** 2 + 2 * G * r), '以下降高度為 $r$ 而不是 $2r$', 'takes the drop in height as $r$ instead of $2r$'),
         (math.sqrt(4 * G * r), '漏了最高點的動能', 'leaves out the kinetic energy at the top'),
         (vt ** 2 + 4 * G * r, '漏了開方', 'forgets the square root')],
    MS, r'能量守恆：$\dfrac{1}{2}mv_b^2=\dfrac{1}{2}mv_t^2+mg(2r)$，$v_b=\sqrt{2.5^2+4\times9.81\times0.60}=%s$ m s$^{-1}$' % sf(vb),
    r'Energy conservation: $\dfrac{1}{2}mv_b^2=\dfrac{1}{2}mv_t^2+mg(2r)$, $v_b=\sqrt{2.5^2+4\times9.81\times0.60}=%s$ m s$^{-1}$' % sf(vb)))

m = 0.30
Q.append(mcn(2, 'vert',
    r'一個質量為 0.30 kg 的小球繫於輕繩一端，在豎直平面上繞繩的另一端作圓周運動，只受重量及繩的張力作用。繩在最低點的張力比在最高點的張力大多少？' + GZ,
    r'A small ball of mass 0.30 kg tied to one end of a light string moves in a vertical circle about the other end, acted on only by its weight and the tension. By how much is the tension at the lowest point larger than the tension at the highest point?' + GE,
    6 * m * G, [(2 * m * G, '只考慮重量在兩點的方向不同，忽略速率改變', 'considers only the change in direction of the weight, ignoring the change in speed'),
                (4 * m * G, '只考慮速率改變，忽略重量的方向', 'considers only the change in speed, ignoring the weight'),
                (5 * m * G, '只在其中一點計入重量（$4mg+mg$）', 'counts the weight at only one of the two points ($4mg+mg$)')],
    'N', r'最低點 $T_b-mg=\dfrac{mv_b^2}{r}$，最高點 $T_t+mg=\dfrac{mv_t^2}{r}$；$v_b^2-v_t^2=4gr$。所以 $T_b-T_t=2mg+4mg=6mg=%s$ N' % sf(6 * m * G),
    r'Lowest point $T_b-mg=\dfrac{mv_b^2}{r}$, highest point $T_t+mg=\dfrac{mv_t^2}{r}$; $v_b^2-v_t^2=4gr$. So $T_b-T_t=2mg+4mg=6mg=%s$ N' % sf(6 * m * G)))

v = 80
r = v ** 2 / G
Q.append(mcn(2, 'vert',
    r'一架飛機在豎直平面上翻圈飛行。機師在翻圈的最高點時，座位對他的作用力剛好為零（他感到「失重」），此時飛機的速率為 80 m s$^{-1}$。翻圈的半徑是多少？' + GZ,
    r'An aircraft flies a vertical loop. At the top of the loop the force of the seat on the pilot is just zero (he feels "weightless"), and the speed of the aircraft is 80 m s$^{-1}$. What is the radius of the loop?' + GE,
    r, [(v / G, '漏了 $v$ 的平方', 'forgets to square $v$'),
        (v ** 2 / (2 * G), '誤用 $\\dfrac{1}{2}mv^2=mgr$', 'wrongly uses $\\dfrac{1}{2}mv^2=mgr$'),
        (2 * v ** 2 / G, '求得直徑而不是半徑', 'finds the diameter instead of the radius')],
    'm', r'座位作用力為零時只有重量提供向心力：$mg=\dfrac{mv^2}{r}$，$r=\dfrac{80^2}{9.81}=%s$ m' % sf(r),
    r'With zero seat force, the weight alone provides the centripetal force: $mg=\dfrac{mv^2}{r}$, $r=\dfrac{80^2}{9.81}=%s$ m' % sf(r)))

Q.append(mct(1, 'vert',
    r'一個摩天輪以勻速率轉動。一名乘客的車廂經過摩天輪的最高點時，乘客的加速度方向是怎樣的？',
    r'A Ferris wheel rotates at uniform speed. When a rider’s cabin passes the highest point of the wheel, what is the direction of the rider’s acceleration?',
    ['豎直向上', '沿切線方向', '加速度為零', '豎直向下'],
    ['vertically upwards', 'along the tangent', 'the acceleration is zero', 'vertically downwards'],
    'D', r'勻速圓周運動的加速度是向心加速度，指向圓心；在最高點圓心在乘客下方，所以加速度豎直向下。速率不變，沒有切線方向的加速度；速度方向改變，所以加速度不為零。',
    r'In uniform circular motion the acceleration is centripetal, towards the centre; at the top the centre is below the rider, so the acceleration is vertically downwards. The speed is constant, so there is no tangential acceleration; the velocity changes direction, so the acceleration is not zero.'))

R, T, m = 24, 36, 48
v = 2 * PI * R / T
Fc = m * v ** 2 / R
Nt = m * G - Fc
Q.append(mcn(2, 'vert',
    r'一個半徑為 24 m 的摩天輪以勻速率轉動，每 36 s 轉一圈。一名質量為 48 kg 的乘客坐在車廂的水平座位上。乘客經過最高點時，座位對乘客的作用力是多少？' + GZ,
    r'A Ferris wheel of radius 24 m rotates at uniform speed, making one revolution every 36 s. A rider of mass 48 kg sits on a horizontal seat in a cabin. What is the force of the seat on the rider at the highest point?' + GE,
    Nt, [(Fc, '把向心力當作座位的作用力', 'takes the centripetal force as the seat force'),
         (m * G, '以為座位的作用力等於重量', 'assumes the seat force equals the weight'),
         (m * G + Fc, '求得的是最低點的作用力', 'finds the seat force at the lowest point')],
    'N', r'$v=\dfrac{2\pi\times24}{36}=%s$ m s$^{-1}$，$\dfrac{mv^2}{r}=%s$ N；最高點 $mg-N=\dfrac{mv^2}{r}$，$N=%s-%s=%s$ N' % (sf(v), sf(Fc), sf(m * G), sf(Fc), sf(Nt)),
    r'$v=\dfrac{2\pi\times24}{36}=%s$ m s$^{-1}$, $\dfrac{mv^2}{r}=%s$ N; at the top $mg-N=\dfrac{mv^2}{r}$, $N=%s-%s=%s$ N' % (sf(v), sf(Fc), sf(m * G), sf(Fc), sf(Nt))))

hc, r = 0.10, 0.40
h = hc + r / 2
Q.append(mcn(3, 'vert',
    r'一架玩具車由靜止從光滑路軌上的 A 點滑下，然後駛過一個駝峰（見下圖）。駝峰頂部 C 比地面高 0.10 m，頂部可視為半徑 0.40 m 的圓弧。要玩具車在 C 點不會離開路軌，A 點最高可比地面高多少？',
    r'A toy car slides from rest from point A on a smooth track and then passes over a hump (see the figure). The top C of the hump is 0.10 m above the ground, and the top can be treated as a circular arc of radius 0.40 m. For the car not to leave the track at C, what is the maximum height of A above the ground?',
    h, [(r / 2, '忘了加上駝峰頂部的高度 0.10 m', 'forgets to add the height 0.10 m of the hump top'),
        (r, '以為 $h$ 等於駝峰的半徑', 'takes $h$ as the radius of the hump'),
        (hc + r, '誤用 $\\dfrac{1}{2}mv^2=mgr$（漏了 $\\dfrac{1}{2}$）', 'wrongly uses $\\dfrac{1}{2}mv^2=mgr$ (omits the $\\dfrac{1}{2}$)')],
    'm', r'在 C 不離開路軌：$mg\ge\dfrac{mv^2}{r}$，$v^2\le gr$。能量守恆：$v^2=2g(h-0.10)\le gr$，$h\le0.10+\dfrac{r}{2}=%s$ m' % sf(h),
    r'Not leaving the track at C: $mg\ge\dfrac{mv^2}{r}$, $v^2\le gr$. Energy conservation: $v^2=2g(h-0.10)\le gr$, $h\le0.10+\dfrac{r}{2}=%s$ m' % sf(h),
    **figs(fig_humptrack, '$h$', '0.10 m', '', cap=False)))

oz, oe = o3('1', '2', '3', '12')
Q.append(mct(2, 'vert',
    r'一個摩天輪以勻速率轉動。考慮坐在車廂水平座位上的一名乘客。以下哪些陳述是正確的？\\(1) 作用於乘客的合力的大小在各點都相同。\\(2) 座位對乘客的作用力在最低點最大。\\(3) 在最高點，作用於乘客的合力向上。',
    r'A Ferris wheel rotates at uniform speed. Consider a rider sitting on a horizontal seat in a cabin. Which of the following statements is/are correct?\\(1) The magnitude of the net force on the rider is the same at all points.\\(2) The force of the seat on the rider is greatest at the lowest point.\\(3) At the highest point, the net force on the rider is upwards.',
    oz, oe, 'D', r'(1) 正確：勻速率，合力 $=\dfrac{mv^2}{r}$ 大小不變。(2) 正確：最低點 $N=mg+\dfrac{mv^2}{r}$，最大。(3) 錯：最高點合力指向圓心，向下。',
    r'(1) Correct: at uniform speed the net force $\dfrac{mv^2}{r}$ has a constant magnitude. (2) Correct: at the lowest point $N=mg+\dfrac{mv^2}{r}$, the largest. (3) Wrong: at the top the net force points to the centre, downwards.'))

T, m, Lg = 400, 30, 2.5
v = math.sqrt((T - m * G) * Lg / m)
Q.append(mcn(1, 'vert',
    r'一名小孩坐在鞦韆上，小孩連座位的質量為 30 kg，鞦韆繩長 2.5 m。小孩經過最低點時，兩條繩的總張力為 400 N。小孩在最低點的速率是多少？' + GZ,
    r'A child sits on a swing. The total mass of the child and the seat is 30 kg and the ropes are 2.5 m long. At the lowest point the total tension in the two ropes is 400 N. What is the speed of the child at the lowest point?' + GE,
    v, [(math.sqrt(T * Lg / m), '忘了減去重量', 'forgets to subtract the weight'),
        (math.sqrt((T + m * G) * Lg / m), '把重量加上而不是減去', 'adds the weight instead of subtracting it'),
        (math.sqrt((T - m * G) / (m * Lg)), '把繩長放錯位置（用了 $\\dfrac{mv^2}{L}$ 寫成 $mv^2L$）', 'puts the length in the wrong place (writes $\\dfrac{mv^2}{L}$ as $mv^2L$)')],
    MS, r'$T-mg=\dfrac{mv^2}{L}$：$400-30\times9.81=\dfrac{30v^2}{2.5}$，$v=%s$ m s$^{-1}$' % sf(v),
    r'$T-mg=\dfrac{mv^2}{L}$: $400-30\times9.81=\dfrac{30v^2}{2.5}$, $v=%s$ m s$^{-1}$' % sf(v)))

m, r, v = 1.5, 0.80, 3.6
N = m * (v ** 2 / r - G)
Q.append(mcn(1, 'vert',
    r'一名學生把一桶水在豎直平面上揮動，水的圓周運動半徑為 0.80 m，水的質量為 1.5 kg。桶經過最高點時的速率為 3.6 m s$^{-1}$。在最高點，桶底對水的作用力是多少？' + GZ,
    r'A student swings a bucket of water in a vertical circle. The water moves in a circle of radius 0.80 m and its mass is 1.5 kg. The speed of the bucket at the highest point is 3.6 m s$^{-1}$. At the highest point, what is the force of the bottom of the bucket on the water?' + GE,
    N, [(m * v ** 2 / r, '求得 $\\dfrac{mv^2}{r}$ 後忘記減去重量', 'finds $\\dfrac{mv^2}{r}$ but forgets to subtract the weight'),
        (m * v ** 2 / r + m * G, '把重量加上而不是減去（最低點的情況）', 'adds the weight instead of subtracting it (the case at the lowest point)'),
        (m * G, '以為作用力等於水的重量', 'takes the force as the weight of the water')],
    'N', r'最高點：$N+mg=\dfrac{mv^2}{r}$，$N=1.5\times\left(\dfrac{3.6^2}{0.80}-9.81\right)=%s$ N' % sf(N),
    r'At the top: $N+mg=\dfrac{mv^2}{r}$, $N=1.5\times\left(\dfrac{3.6^2}{0.80}-9.81\right)=%s$ N' % sf(N)))

# ======================================================================
#  vert — SQ（10）
# ======================================================================
r, m, h = 0.20, 0.080, 0.70
vmin = math.sqrt(G * r)
hmin = 2.5 * r
vc2 = 2 * G * (h - 2 * r)
N = m * (vc2 / r - G)
Q.append(SQ(3, 'vert',
    r'圖 1 顯示一條光滑路軌，路軌末段有一個半徑為 0.20 m 的豎直圓環。一架質量為 0.080 kg 的玩具車由靜止從 A 點釋放，A 點比圓環最低點 B 高 $h$。C 是圓環的最高點。' + GZ,
    r'Figure 1 shows a smooth track ending in a vertical loop of radius 0.20 m. A toy car of mass 0.080 kg is released from rest at point A, which is a height $h$ above the bottom B of the loop. C is the top of the loop.' + GE,
    [P(2, 3, r'求玩具車要經過 C 而不離開路軌，在 C 點所需的最低速率。', r'Find the minimum speed the car needs at C to pass C without leaving the track.',
       r'在 C 路軌作用力最小為零：$mg=\dfrac{mv^2}{r}$ \quad 1M\\ $v=\sqrt{9.81\times0.20}=%s$ m s$^{-1}$ \quad 1A' % sf(vmin),
       r'At C the smallest track force is zero: $mg=\dfrac{mv^2}{r}$ \quad 1M\\ $v=\sqrt{9.81\times0.20}=%s$ m s$^{-1}$ \quad 1A' % sf(vmin), '1M+1A'),
     P(2, 3, r'求 $h$ 的最小值。', r'Find the minimum value of $h$.',
       r'$mgh=mg(2r)+\dfrac{1}{2}m(gr)$ \quad 1M\\ $h=2.5r=%s$ m \quad 1A' % sf(hmin),
       r'$mgh=mg(2r)+\dfrac{1}{2}m(gr)$ \quad 1M\\ $h=2.5r=%s$ m \quad 1A' % sf(hmin), '1M+1A'),
     P(3, 4, r'現把玩具車由 $h=0.70$ m 處釋放。求它經過 C 時路軌對它的作用力。', r'The car is now released from $h=0.70$ m. Find the force of the track on the car as it passes C.',
       r'$v_C^2=2g(0.70-0.40)=%s$ m$^2$ s$^{-2}$ \quad 1M\\ $N+mg=\dfrac{mv_C^2}{r}$ \quad 1M\\ $N=0.080\times\left(\dfrac{%s}{0.20}-9.81\right)=%s$ N（向下） \quad 1A' % (sf(vc2), sf(vc2), sf(N)),
       r'$v_C^2=2g(0.70-0.40)=%s$ m$^2$ s$^{-2}$ \quad 1M\\ $N+mg=\dfrac{mv_C^2}{r}$ \quad 1M\\ $N=0.080\times\left(\dfrac{%s}{0.20}-9.81\right)=%s$ N (downwards) \quad 1A' % (sf(vc2), sf(vc2), sf(N)), '1M+1M+1A'),
     P(1, 2, r'在真實的路軌上，$h$ 的最小值比 (b) 的答案大。解釋原因。', r'On a real track, the minimum value of $h$ is larger than the answer to (b). Explain why.',
       r'真實路軌有摩擦力及空氣阻力，部分機械能變為內能，要更高的起點才有足夠的能量。 \quad 1',
       r'On a real track there is friction and air resistance; some mechanical energy becomes internal energy, so a higher start is needed to have enough energy. \quad 1', '1')],
    **figs(fig_loop, '$h$', '0.20 m')))

m, r, v = 1050, 32, 13
N = m * (G - v ** 2 / r)
vmax = math.sqrt(G * r)
Q.append(SQ(2, 'vert',
    r'圖 1 顯示一輛質量為 1050 kg 的汽車駛過一條拱橋的最高點。拱橋頂部可視為圓心為 O、半徑為 32 m 的圓弧。' + GZ,
    r'Figure 1 shows a car of mass 1050 kg passing the highest point of a hump-backed bridge. The top of the bridge can be treated as a circular arc with centre O and radius 32 m.' + GE,
    [P(1, 2, r'寫出在豎直方向作用於汽車的力。', r'State the vertical forces acting on the car.',
       r'重量（向下）及路面的正向反作用力（向上） \quad 1', r'Weight (downwards) and the normal reaction of the road (upwards) \quad 1', '1'),
     P(2, 3, r'汽車以 13 m s$^{-1}$ 經過最高點。求路面對汽車的正向反作用力。', r'The car passes the top at 13 m s$^{-1}$. Find the normal reaction of the road on the car.',
       r'$mg-N=\dfrac{mv^2}{r}$ \quad 1M\\ $N=1050\times\left(9.81-\dfrac{13^2}{32}\right)=%s$ N \quad 1A' % sf(N),
       r'$mg-N=\dfrac{mv^2}{r}$ \quad 1M\\ $N=1050\times\left(9.81-\dfrac{13^2}{32}\right)=%s$ N \quad 1A' % sf(N), '1M+1A'),
     P(2, 3, r'求汽車經過最高點而不離開路面的最高速率。', r'Find the maximum speed at which the car can pass the top without leaving the road.',
       r'$N=0$ 時：$mg=\dfrac{mv^2}{r}$ \quad 1M\\ $v=\sqrt{9.81\times32}=%s$ m s$^{-1}$ \quad 1A' % sf(vmax),
       r'When $N=0$: $mg=\dfrac{mv^2}{r}$ \quad 1M\\ $v=\sqrt{9.81\times32}=%s$ m s$^{-1}$ \quad 1A' % sf(vmax), '1M+1A'),
     P(2, 3, r'解釋為何乘客在汽車經過最高點時感到身體「變輕」。', r'Explain why the passengers feel "lighter" as the car passes the top.',
       r'乘客要有向下的向心加速度，合力向下，所以座位對乘客向上的作用力小於其重量。 \quad 1\\ 人感到的「重量」來自座位的承托力，承托力減小，所以感到變輕。 \quad 1',
       r'The passengers need a downward centripetal acceleration, so the net force is downwards and the upward force of the seat is less than their weight. \quad 1\\ The "weight" a person feels comes from the support of the seat, which is reduced, so they feel lighter. \quad 1', '1+1')],
    **figs(fig_hump, '32 m')))

m, Lg, th = 0.50, 0.80, 60
hd = Lg * (1 - cos(th))
v2 = 2 * G * hd
Tb = m * G + m * v2 / Lg
c = (3 - 12 / (m * G)) / 2
thmax = adeg(math.acos, c)
Q.append(SQ(3, 'vert',
    r'圖 1 顯示一個質量為 0.50 kg 的擺錘以長 0.80 m 的輕繩懸掛。把擺錘拉至繩與豎直線成 $60^\circ$ 的位置 A（繩拉直），然後由靜止釋放。B 是擺錘的最低點。不計空氣阻力。' + GZ,
    r'Figure 1 shows a bob of mass 0.50 kg hanging on a light string of length 0.80 m. The bob is pulled to position A, with the string taut at $60^\circ$ to the vertical, and released from rest. B is the lowest point of the bob. Neglect air resistance.' + GE,
    [P(2, 3, r'求擺錘經過 B 時的速率。', r'Find the speed of the bob as it passes B.',
       r'下降高度 $=0.80(1-\cos60^\circ)=%s$ m；$\dfrac{1}{2}mv^2=mgh$ \quad 1M\\ $v=\sqrt{2\times9.81\times%s}=%s$ m s$^{-1}$ \quad 1A' % (sf(hd), sf(hd), sf(math.sqrt(v2))),
       r'Drop in height $=0.80(1-\cos60^\circ)=%s$ m; $\dfrac{1}{2}mv^2=mgh$ \quad 1M\\ $v=\sqrt{2\times9.81\times%s}=%s$ m s$^{-1}$ \quad 1A' % (sf(hd), sf(hd), sf(math.sqrt(v2))), '1M+1A'),
     P(2, 3, r'求擺錘經過 B 時繩的張力。', r'Find the tension in the string as the bob passes B.',
       r'$T-mg=\dfrac{mv^2}{L}$ \quad 1M\\ $T=0.50\times9.81+\dfrac{0.50\times%s}{0.80}=%s$ N \quad 1A' % (sf(v2), sf(Tb)),
       r'$T-mg=\dfrac{mv^2}{L}$ \quad 1M\\ $T=0.50\times9.81+\dfrac{0.50\times%s}{0.80}=%s$ N \quad 1A' % (sf(v2), sf(Tb)), '1M+1A'),
     P(3, 5, r'繩可承受的最大張力為 12 N。求擺錘釋放時，繩與豎直線所成的最大角度，使繩不會斷。', r'The string can withstand a maximum tension of 12 N. Find the largest angle between the string and the vertical at release for which the string does not break.',
       r'釋放角 $\theta$：$v^2=2gL(1-\cos\theta)$，$T=mg+\dfrac{mv^2}{L}=mg(3-2\cos\theta)$ \quad 1M\\ $12=0.50\times9.81\times(3-2\cos\theta)$，$\cos\theta=%s$ \quad 1M\\ $\theta=%s^\circ$ \quad 1A' % (sf(c), sf(thmax)),
       r'Release angle $\theta$: $v^2=2gL(1-\cos\theta)$, $T=mg+\dfrac{mv^2}{L}=mg(3-2\cos\theta)$ \quad 1M\\ $12=0.50\times9.81\times(3-2\cos\theta)$, $\cos\theta=%s$ \quad 1M\\ $\theta=%s^\circ$ \quad 1A' % (sf(c), sf(thmax)), '1M+1M+1A')],
    **figs(fig_pend, r'$60^\circ$', '0.80 m', ang=60)))

m, r0 = 0.20, 0.50
vv = [1.0, 1.5, 2.0, 2.5]
Ts = [sf(m * G + m * x ** 2 / r0) for x in vv]
assert Ts == ['2.36', '2.86', '3.56', '4.46'], Ts
rq = m * 2.0 ** 2 / (3.56 - m * G)
T3 = m * G + m * 9 / rq
Q.append(SQ(2, 'vert',
    r'一名學生把一個質量為 0.20 kg 的擺錘以輕繩掛在力傳感器上。擺錘每次由不同高度釋放，在最低點經過一個光閘，量得擺錘在最低點的速率 $v$，同時由力傳感器量得繩在該刻的張力 $T$。結果見表 1。' + GZ,
    r'A student hangs a bob of mass 0.20 kg on a light string from a force sensor. Each time the bob is released from a different height and passes through a light gate at its lowest point, which measures its speed $v$ there; the force sensor measures the tension $T$ at that instant. The results are shown in Table 1.' + GE,
    [P(2, 3, r'解釋為何擺錘在最低點時繩的張力大於擺錘的重量。', r'Explain why the tension at the lowest point is larger than the weight of the bob.',
       r'在最低點擺錘作圓周運動，需要指向圓心（向上）的向心力， \quad 1\\ 所以合力 $T-mg=\dfrac{mv^2}{r}$ 向上，$T>mg$。 \quad 1',
       r'At the lowest point the bob is moving in a circle and needs a centripetal force towards the centre (upwards), \quad 1\\ so the net force $T-mg=\dfrac{mv^2}{r}$ is upwards and $T>mg$. \quad 1', '1+1'),
     P(2, 3, r'利用 $v=2.0$ m s$^{-1}$ 的數據，求擺錘的圓周運動半徑。', r'Use the data for $v=2.0$ m s$^{-1}$ to find the radius of the circular motion of the bob.',
       r'$r=\dfrac{mv^2}{T-mg}=\dfrac{0.20\times2.0^2}{3.56-0.20\times9.81}$ \quad 1M\\ $=%s$ m \quad 1A' % sf(rq),
       r'$r=\dfrac{mv^2}{T-mg}=\dfrac{0.20\times2.0^2}{3.56-0.20\times9.81}$ \quad 1M\\ $=%s$ m \quad 1A' % sf(rq), '1M+1A'),
     P(2, 3, r'預測擺錘在最低點的速率為 3.0 m s$^{-1}$ 時繩的張力。', r'Predict the tension when the speed of the bob at the lowest point is 3.0 m s$^{-1}$.',
       r'$T=mg+\dfrac{mv^2}{r}=0.20\times9.81+\dfrac{0.20\times3.0^2}{%s}$ \quad 1M\\ $=%s$ N \quad 1A' % (sf(rq), sf(T3)),
       r'$T=mg+\dfrac{mv^2}{r}=0.20\times9.81+\dfrac{0.20\times3.0^2}{%s}$ \quad 1M\\ $=%s$ N \quad 1A' % (sf(rq), sf(T3)), '1M+1A')],
    fig_zh=tabfig([[r'最低點的速率 $v$ / m s$^{-1}$'] + ['%.1f' % x for x in vv], [r'繩的張力 $T$ / N'] + Ts]),
    fig_en=tabfig([[r'Speed at lowest point $v$ / m s$^{-1}$'] + ['%.1f' % x for x in vv], [r'Tension $T$ / N'] + Ts]),
    cap_zh='表 1', cap_en='Table 1'))

hA, hC, rB, rC, m = 30, 22, 15, 10, 60
vB = math.sqrt(2 * G * hA)
NB = m * (G + vB ** 2 / rB)
vC2 = 2 * G * (hA - hC)
Fr = m * (vC2 / rC - G)
Q.append(SQ(3, 'vert',
    r'圖 1 顯示一條過山車路軌（不按比例）。車廂由靜止從 A 點出發，A 點比地面高 30 m。B 是一個凹位的最低點，在地面上，凹位底部可視為半徑 15 m 的圓弧。C 是一個駝峰的頂點，比地面高 22 m，駝峰頂部可視為半徑 10 m 的圓弧。一名乘客的質量為 60 kg。假設路軌光滑，空氣阻力可忽略。' + GZ,
    r'Figure 1 shows a roller-coaster track (not to scale). A car starts from rest at A, 30 m above the ground. B is the lowest point of a dip, at ground level; the bottom of the dip can be treated as a circular arc of radius 15 m. C is the top of a hump, 22 m above the ground; the top of the hump can be treated as a circular arc of radius 10 m. A rider has a mass of 60 kg. Assume the track is smooth and air resistance is negligible.' + GE,
    [P(2, 3, r'求車廂在 B 點的速率。', r'Find the speed of the car at B.',
       r'$\dfrac{1}{2}mv_B^2=mg(30)$ \quad 1M\\ $v_B=%s$ m s$^{-1}$ \quad 1A' % sf(vB),
       r'$\dfrac{1}{2}mv_B^2=mg(30)$ \quad 1M\\ $v_B=%s$ m s$^{-1}$ \quad 1A' % sf(vB), '1M+1A'),
     P(2, 3, r'求在 B 點座位對乘客的作用力。', r'Find the force of the seat on the rider at B.',
       r'$N-mg=\dfrac{mv_B^2}{r}$ \quad 1M\\ $N=60\times\left(9.81+\dfrac{2\times9.81\times30}{15}\right)=%s$ N \quad 1A' % sf(NB),
       r'$N-mg=\dfrac{mv_B^2}{r}$ \quad 1M\\ $N=60\times\left(9.81+\dfrac{2\times9.81\times30}{15}\right)=%s$ N \quad 1A' % sf(NB), '1M+1A'),
     P(3, 5, r'證明乘客在 C 點必須由安全扣把他向下拉住，並求安全扣對乘客的作用力。', r'Show that the rider must be held down by a safety restraint at C, and find the force of the restraint on the rider.',
       r'$v_C^2=2g(30-22)=%s$ m$^2$ s$^{-2}$ \quad 1M\\ $\dfrac{v_C^2}{r}=\dfrac{%s}{10}=%s$ m s$^{-2}>g$，只靠重量不足以提供所需的向心力，乘客要額外的向下作用力。 \quad 1\\ $F+mg=\dfrac{mv_C^2}{r}$，$F=60\times(%s-9.81)=%s$ N（向下） \quad 1A' % (sf(vC2), sf(vC2), sf(vC2 / rC), sf(vC2 / rC), sf(Fr)),
       r'$v_C^2=2g(30-22)=%s$ m$^2$ s$^{-2}$ \quad 1M\\ $\dfrac{v_C^2}{r}=\dfrac{%s}{10}=%s$ m s$^{-2}>g$, so the weight alone cannot provide the centripetal force; an extra downward force is needed. \quad 1\\ $F+mg=\dfrac{mv_C^2}{r}$, $F=60\times(%s-9.81)=%s$ N (downwards) \quad 1A' % (sf(vC2), sf(vC2), sf(vC2 / rC), sf(vC2 / rC), sf(Fr)), '1M+1+1A')],
    fig_zh=fig_coaster('zh', '30 m', '22 m', '凹位半徑 15 m', '駝峰半徑 10 m'),
    fig_en=fig_coaster('en', '30 m', '22 m', 'radius of dip 15 m', 'radius of hump 10 m'),
    cap_zh='圖 1', cap_en='Figure 1'))

R, T, m = 25, 50, 55
v = 2 * PI * R / T
Fc = m * v ** 2 / R
Nt, Nb = m * G - Fc, m * G + Fc
Q.append(SQ(1, 'vert',
    r'一個半徑為 25 m 的摩天輪以勻速率轉動，每 50 s 轉一圈。一名質量為 55 kg 的乘客坐在車廂的水平座位上。' + GZ,
    r'A Ferris wheel of radius 25 m rotates at uniform speed, making one revolution every 50 s. A rider of mass 55 kg sits on a horizontal seat in a cabin.' + GE,
    [P(1, 2, r'求乘客的速率。', r'Find the speed of the rider.',
       r'$v=\dfrac{2\pi\times25}{50}=%s$ m s$^{-1}$ \quad 1A' % sf(v), r'$v=\dfrac{2\pi\times25}{50}=%s$ m s$^{-1}$ \quad 1A' % sf(v), '1A'),
     P(2, 3, r'求作用於乘客的向心力。', r'Find the centripetal force on the rider.',
       r'$F=\dfrac{mv^2}{r}=\dfrac{55\times%s^2}{25}$ \quad 1M\\ $=%s$ N \quad 1A' % (sf(v), sf(Fc)),
       r'$F=\dfrac{mv^2}{r}=\dfrac{55\times%s^2}{25}$ \quad 1M\\ $=%s$ N \quad 1A' % (sf(v), sf(Fc)), '1M+1A'),
     P(2, 3, r'求乘客在最高點及最低點時座位對他的作用力。', r'Find the force of the seat on the rider at the highest point and at the lowest point.',
       r'最高點 $N=mg-\dfrac{mv^2}{r}=%s$ N \quad 1A\\ 最低點 $N=mg+\dfrac{mv^2}{r}=%s$ N \quad 1A' % (sf(Nt), sf(Nb)),
       r'Highest point $N=mg-\dfrac{mv^2}{r}=%s$ N \quad 1A\\ Lowest point $N=mg+\dfrac{mv^2}{r}=%s$ N \quad 1A' % (sf(Nt), sf(Nb)), '1A+1A'),
     P(1, 2, r'乘客說他在最高點感到稍為「變輕」。用 (c) 的結果解釋。', r'The rider says he feels slightly "lighter" at the highest point. Explain using the result of (c).',
       r'在最高點座位對他的承托力（%s N）小於他的重量（%s N），所以感到變輕。 \quad 1' % (sf(Nt), sf(m * G)),
       r'At the top the supporting force of the seat (%s N) is less than his weight (%s N), so he feels lighter. \quad 1' % (sf(Nt), sf(m * G)), '1')]))

m, r, vt = 0.20, 0.75, 3.0
Tt = m * (vt ** 2 / r - G)
vb2 = vt ** 2 + 4 * G * r
Tb = m * (vb2 / r + G)
Q.append(SQ(2, 'vert',
    r'一個質量為 0.20 kg 的小球繫於長 0.75 m 的輕繩一端，在豎直平面上繞繩的另一端 O 作圓周運動。小球經過最高點時的速率為 3.0 m s$^{-1}$。不計空氣阻力。' + GZ,
    r'A small ball of mass 0.20 kg is tied to one end of a light string of length 0.75 m and moves in a vertical circle about the other end O. Its speed at the highest point is 3.0 m s$^{-1}$. Neglect air resistance.' + GE,
    [P(2, 3, r'求小球在最高點時繩的張力。', r'Find the tension in the string when the ball is at the highest point.',
       r'$T+mg=\dfrac{mv^2}{r}$ \quad 1M\\ $T=0.20\times\left(\dfrac{3.0^2}{0.75}-9.81\right)=%s$ N \quad 1A' % sf(Tt),
       r'$T+mg=\dfrac{mv^2}{r}$ \quad 1M\\ $T=0.20\times\left(\dfrac{3.0^2}{0.75}-9.81\right)=%s$ N \quad 1A' % sf(Tt), '1M+1A'),
     P(2, 3, r'求小球在最低點的速率。', r'Find the speed of the ball at the lowest point.',
       r'$\dfrac{1}{2}mv_b^2=\dfrac{1}{2}mv_t^2+mg(2r)$ \quad 1M\\ $v_b=\sqrt{3.0^2+4\times9.81\times0.75}=%s$ m s$^{-1}$ \quad 1A' % sf(math.sqrt(vb2)),
       r'$\dfrac{1}{2}mv_b^2=\dfrac{1}{2}mv_t^2+mg(2r)$ \quad 1M\\ $v_b=\sqrt{3.0^2+4\times9.81\times0.75}=%s$ m s$^{-1}$ \quad 1A' % sf(math.sqrt(vb2)), '1M+1A'),
     P(2, 3, r'求小球在最低點時繩的張力。', r'Find the tension in the string when the ball is at the lowest point.',
       r'$T-mg=\dfrac{mv_b^2}{r}$ \quad 1M\\ $T=0.20\times\left(\dfrac{%s}{0.75}+9.81\right)=%s$ N \quad 1A' % (sf(vb2), sf(Tb)),
       r'$T-mg=\dfrac{mv_b^2}{r}$ \quad 1M\\ $T=0.20\times\left(\dfrac{%s}{0.75}+9.81\right)=%s$ N \quad 1A' % (sf(vb2), sf(Tb)), '1M+1A'),
     P(1, 2, r'若繩會斷，最可能在小球經過哪一點時斷？解釋你的答案。', r'If the string breaks, at which point of the circle is it most likely to break? Explain your answer.',
       r'最低點：那裏速率最大，而且張力須同時抵消重量及提供向心力，所以張力最大。 \quad 1',
       r'The lowest point: the speed is greatest there and the tension must both balance the weight and provide the centripetal force, so the tension is greatest. \quad 1', '1')]))

r, m, vt = 3.2, 180, 7.0
vmin = math.sqrt(G * r)
N = m * (vt ** 2 / r - G)
vb = math.sqrt(vt ** 2 + 4 * G * r)
Q.append(SQ(2, 'vert',
    r'在「鐵籠飛車」表演中，一名電單車手在一個球形鐵籠內沿半徑 3.2 m 的豎直圓周行駛。電單車連車手的質量為 180 kg。' + GZ,
    r'In a "globe of death" show, a motorcyclist rides round a vertical circle of radius 3.2 m inside a spherical steel cage. The total mass of the motorcycle and rider is 180 kg.' + GE,
    [P(2, 3, r'求電單車經過最高點而不離開籠壁所需的最低速率。', r'Find the minimum speed at which the motorcycle can pass the top without losing contact with the cage.',
       r'$mg=\dfrac{mv^2}{r}$ \quad 1M\\ $v=\sqrt{9.81\times3.2}=%s$ m s$^{-1}$ \quad 1A' % sf(vmin),
       r'$mg=\dfrac{mv^2}{r}$ \quad 1M\\ $v=\sqrt{9.81\times3.2}=%s$ m s$^{-1}$ \quad 1A' % sf(vmin), '1M+1A'),
     P(1, 2, r'若電單車在最高點的速率低於 (a) 的答案，會發生甚麼事？', r'What happens if the speed of the motorcycle at the top is less than the answer to (a)?',
       r'重量大於所需的向心力，電單車離開籠壁（向下跌離圓周）。 \quad 1', r'The weight is more than the centripetal force needed, so the motorcycle loses contact with the cage (falls away from the circle). \quad 1', '1'),
     P(2, 3, r'電單車以 7.0 m s$^{-1}$ 經過最高點。求籠壁對電單車的作用力。', r'The motorcycle passes the top at 7.0 m s$^{-1}$. Find the force of the cage on the motorcycle.',
       r'$N+mg=\dfrac{mv^2}{r}$ \quad 1M\\ $N=180\times\left(\dfrac{7.0^2}{3.2}-9.81\right)=%s$ N \quad 1A' % sf(N),
       r'$N+mg=\dfrac{mv^2}{r}$ \quad 1M\\ $N=180\times\left(\dfrac{7.0^2}{3.2}-9.81\right)=%s$ N \quad 1A' % sf(N), '1M+1A'),
     P(2, 3, r'車手關掉引擎，由最高點滑行至最低點。假設摩擦力及空氣阻力可忽略，求電單車在最低點的速率。', r'The rider shuts off the engine and coasts from the top to the bottom. Assuming friction and air resistance are negligible, find the speed of the motorcycle at the bottom.',
       r'$\dfrac{1}{2}mv_b^2=\dfrac{1}{2}m(7.0)^2+mg(2\times3.2)$ \quad 1M\\ $v_b=%s$ m s$^{-1}$ \quad 1A' % sf(vb),
       r'$\dfrac{1}{2}mv_b^2=\dfrac{1}{2}m(7.0)^2+mg(2\times3.2)$ \quad 1M\\ $v_b=%s$ m s$^{-1}$ \quad 1A' % sf(vb), '1M+1A')]))

m, r, v = 1200, 45, 16
N = m * (G + v ** 2 / r)
Q.append(SQ(1, 'vert',
    r'圖 1 顯示一輛質量為 1200 kg 的汽車以 16 m s$^{-1}$ 駛過路面一個凹位的最低點。凹位底部可視為圓心為 O、半徑為 45 m 的圓弧。' + GZ,
    r'Figure 1 shows a car of mass 1200 kg passing the lowest point of a dip in the road at 16 m s$^{-1}$. The bottom of the dip can be treated as a circular arc with centre O and radius 45 m.' + GE,
    [P(1, 2, r'在最低點，作用於汽車的合力指向哪個方向？', r'At the lowest point, in which direction does the net force on the car act?',
       r'豎直向上（指向圓心 O） \quad 1', r'Vertically upwards (towards the centre O) \quad 1', '1'),
     P(2, 3, r'求路面對汽車的正向反作用力。', r'Find the normal reaction of the road on the car.',
       r'$N-mg=\dfrac{mv^2}{r}$ \quad 1M\\ $N=1200\times\left(9.81+\dfrac{16^2}{45}\right)=%s$ N \quad 1A' % Fm(N),
       r'$N-mg=\dfrac{mv^2}{r}$ \quad 1M\\ $N=1200\times\left(9.81+\dfrac{16^2}{45}\right)=%s$ N \quad 1A' % Fm(N), '1M+1A'),
     P(2, 3, r'司機說汽車經過凹位時他感到身體「變重」。解釋原因。', r'The driver says he feels "heavier" when the car passes through the dip. Explain why.',
       r'司機也需要向上的向心力，座位對他的承托力 $=mg+\dfrac{mv^2}{r}$，大於他的重量； \quad 1\\ 人感到的「重量」來自承托力，所以感到變重。 \quad 1',
       r'The driver also needs an upward centripetal force, so the seat supports him with $mg+\dfrac{mv^2}{r}$, more than his weight; \quad 1\\ the "weight" a person feels comes from the supporting force, so he feels heavier. \quad 1', '1+1')],
    **figs(fig_hump, '45 m', dip=True)))

r, m = 3.0, 55
v = math.sqrt(2 * G * r)
N = 3 * m * G
Q.append(SQ(2, 'vert',
    r'圖 1 顯示一個滑板場的弧形斜台，斜台是半徑 3.0 m 的四分一圓弧，圓心為 O。一名質量為 55 kg 的滑板手（連滑板）由靜止從斜台頂部 P 滑下，Q 是斜台的最低點。假設斜台光滑，空氣阻力可忽略，滑板手可視為一質點。' + GZ,
    r'Figure 1 shows a curved ramp in a skate park. The ramp is a quarter circle of radius 3.0 m with centre O. A skateboarder of mass 55 kg (with the board) starts from rest at the top P of the ramp and slides down; Q is the lowest point of the ramp. Assume the ramp is smooth, air resistance is negligible and the skateboarder can be treated as a particle.' + GE,
    [P(2, 3, r'求滑板手在 Q 點的速率。', r'Find the speed of the skateboarder at Q.',
       r'$\dfrac{1}{2}mv^2=mgr$ \quad 1M\\ $v=\sqrt{2\times9.81\times3.0}=%s$ m s$^{-1}$ \quad 1A' % sf(v),
       r'$\dfrac{1}{2}mv^2=mgr$ \quad 1M\\ $v=\sqrt{2\times9.81\times3.0}=%s$ m s$^{-1}$ \quad 1A' % sf(v), '1M+1A'),
     P(2, 3, r'求滑板手剛到達 Q 點（仍在弧形部分上）時斜台對他的正向反作用力。', r'Find the normal reaction of the ramp on the skateboarder just as he reaches Q (still on the curved part).',
       r'$N-mg=\dfrac{mv^2}{r}$ \quad 1M\\ $N=55\times9.81+\dfrac{55\times%s}{3.0}=%s$ N \quad 1A' % (sf(v ** 2), sf(N)),
       r'$N-mg=\dfrac{mv^2}{r}$ \quad 1M\\ $N=55\times9.81+\dfrac{55\times%s}{3.0}=%s$ N \quad 1A' % (sf(v ** 2), sf(N)), '1M+1A'),
     P(2, 3, r'證明不論斜台的半徑是多少，滑板手在 Q 點所受的正向反作用力都相同。', r'Show that the normal reaction on the skateboarder at Q is the same whatever the radius of the ramp.',
       r'$v^2=2gr$，所以 $\dfrac{mv^2}{r}=2mg$ \quad 1M\\ $N=mg+2mg=3mg$，與 $r$ 無關。 \quad 1',
       r'$v^2=2gr$, so $\dfrac{mv^2}{r}=2mg$ \quad 1M\\ $N=mg+2mg=3mg$, independent of $r$. \quad 1', '1M+1')],
    **figs(fig_qpipe, '3.0 m')))

# ======================================================================
#  vert — S（6）
# ======================================================================
r = 6.5
v = math.sqrt(G * r)
Q.append(S(1, 'vert', 2, 3,
    r'一條過山車路軌有一個半徑為 6.5 m 的豎直圓環。求車廂經過圓環最高點時，乘客沒有安全帶也不會離開座位所需的最低速率。' + GZ,
    r'A roller-coaster track has a vertical loop of radius 6.5 m. Find the minimum speed at the top of the loop for the riders to stay in their seats even without safety belts.' + GE,
    r'$mg=\dfrac{mv^2}{r}$ \quad 1M\\ $v=\sqrt{9.81\times6.5}=%s$ m s$^{-1}$ \quad 1A' % sf(v),
    r'$mg=\dfrac{mv^2}{r}$ \quad 1M\\ $v=\sqrt{9.81\times6.5}=%s$ m s$^{-1}$ \quad 1A' % sf(v)))

m, r, v = 1150, 28, 9.0
N = m * (G - v ** 2 / r)
Q.append(S(1, 'vert', 2, 3,
    r'一輛質量為 1150 kg 的汽車以 9.0 m s$^{-1}$ 駛過拱橋的最高點，拱橋頂部可視為半徑 28 m 的圓弧。求路面對汽車的正向反作用力。' + GZ,
    r'A car of mass 1150 kg passes the highest point of a hump-backed bridge at 9.0 m s$^{-1}$. The top of the bridge can be treated as a circular arc of radius 28 m. Find the normal reaction of the road on the car.' + GE,
    r'$mg-N=\dfrac{mv^2}{r}$ \quad 1M\\ $N=1150\times\left(9.81-\dfrac{9.0^2}{28}\right)=%s$ N \quad 1A' % sf(N),
    r'$mg-N=\dfrac{mv^2}{r}$ \quad 1M\\ $N=1150\times\left(9.81-\dfrac{9.0^2}{28}\right)=%s$ N \quad 1A' % sf(N)))

m, Lg, v = 40, 3.5, 4.5
T = m * (G + v ** 2 / Lg)
Q.append(S(1, 'vert', 2, 3,
    r'一名小孩坐在鞦韆上，小孩連座位的質量為 40 kg，鞦韆繩長 3.5 m。小孩以 4.5 m s$^{-1}$ 經過最低點。求兩條繩在這一刻的總張力。' + GZ,
    r'A child sits on a swing. The total mass of the child and seat is 40 kg and the ropes are 3.5 m long. The child passes the lowest point at 4.5 m s$^{-1}$. Find the total tension in the two ropes at this instant.' + GE,
    r'$T-mg=\dfrac{mv^2}{L}$ \quad 1M\\ $T=40\times\left(9.81+\dfrac{4.5^2}{3.5}\right)=%s$ N \quad 1A' % sf(T),
    r'$T-mg=\dfrac{mv^2}{L}$ \quad 1M\\ $T=40\times\left(9.81+\dfrac{4.5^2}{3.5}\right)=%s$ N \quad 1A' % sf(T)))

m, Lg = 0.25, 0.60
v = math.sqrt(2 * G * Lg)
T = 3 * m * G
Q.append(S(2, 'vert', 3, 4,
    r'一個質量為 0.25 kg 的小球繫於長 0.60 m 的輕繩一端，繩的另一端固定。把繩拉直至水平，然後由靜止釋放小球。求小球擺至最低點時繩的張力。' + GZ,
    r'A small ball of mass 0.25 kg is tied to one end of a light string of length 0.60 m whose other end is fixed. The string is held taut and horizontal, and the ball is released from rest. Find the tension in the string when the ball reaches the lowest point.' + GE,
    r'$\dfrac{1}{2}mv^2=mgL$，$v^2=2\times9.81\times0.60=%s$ m$^2$ s$^{-2}$ \quad 1M\\ $T-mg=\dfrac{mv^2}{L}$ \quad 1M\\ $T=0.25\times9.81+\dfrac{0.25\times%s}{0.60}=%s$ N \quad 1A' % (sf(v ** 2), sf(v ** 2), sf(T)),
    r'$\dfrac{1}{2}mv^2=mgL$, $v^2=2\times9.81\times0.60=%s$ m$^2$ s$^{-2}$ \quad 1M\\ $T-mg=\dfrac{mv^2}{L}$ \quad 1M\\ $T=0.25\times9.81+\dfrac{0.25\times%s}{0.60}=%s$ N \quad 1A' % (sf(v ** 2), sf(v ** 2), sf(T))))

r, h = 0.30, 0.90
vt = math.sqrt(2 * G * (h - 2 * r))
vm = math.sqrt(G * r)
assert vt > vm
Q.append(S(2, 'vert', 3, 4,
    r'一個小球由靜止從光滑路軌上比豎直圓環最低點高 0.90 m 的位置滑下，然後進入一個半徑為 0.30 m 的豎直圓環。求小球在圓環最高點的速率，並判斷它能否經過最高點而不離開路軌。' + GZ,
    r'A small ball slides from rest down a smooth track from a point 0.90 m above the bottom of a vertical loop of radius 0.30 m, and then enters the loop. Find the speed of the ball at the top of the loop, and decide whether it can pass the top without leaving the track.' + GE,
    r'$\dfrac{1}{2}mv^2=mg(0.90-2\times0.30)$ \quad 1M\\ $v=\sqrt{2\times9.81\times0.30}=%s$ m s$^{-1}$ \quad 1A\\ 不離開路軌所需的最低速率 $=\sqrt{gr}=\sqrt{9.81\times0.30}=%s$ m s$^{-1}$；$v$ 大於此值，所以小球能經過最高點。 \quad 1' % (sf(vt), sf(vm)),
    r'$\dfrac{1}{2}mv^2=mg(0.90-2\times0.30)$ \quad 1M\\ $v=\sqrt{2\times9.81\times0.30}=%s$ m s$^{-1}$ \quad 1A\\ Minimum speed for staying on the track $=\sqrt{gr}=\sqrt{9.81\times0.30}=%s$ m s$^{-1}$; $v$ is larger, so the ball can pass the top. \quad 1' % (sf(vt), sf(vm))))

c = (3 - 2.5) / 2
th = adeg(math.acos, c)
Q.append(S(3, 'vert', 3, 5,
    r'一個單擺的擺錘由靜止釋放，釋放時繩與豎直線成 $\theta$（繩拉直）。擺錘經過最低點時，繩的張力是擺錘重量的 2.5 倍。不計空氣阻力，求 $\theta$。',
    r'The bob of a simple pendulum is released from rest with the taut string at $\theta$ to the vertical. As the bob passes the lowest point, the tension in the string is 2.5 times the weight of the bob. Neglecting air resistance, find $\theta$.',
    r'$v^2=2gL(1-\cos\theta)$ \quad 1M\\ $T=mg+\dfrac{mv^2}{L}=mg(3-2\cos\theta)=2.5mg$ \quad 1M\\ $\cos\theta=%s$，$\theta=%s^\circ$ \quad 1A' % (sf(c), sf(th)),
    r'$v^2=2gL(1-\cos\theta)$ \quad 1M\\ $T=mg+\dfrac{mv^2}{L}=mg(3-2\cos\theta)=2.5mg$ \quad 1M\\ $\cos\theta=%s$, $\theta=%s^\circ$ \quad 1A' % (sf(c), sf(th))))


# ======================================================================
def _selfcheck():
    from collections import Counter
    assert len(Q) == 100, len(Q)
    cnt = Counter((q['topic'], q['kind']) for q in Q)
    assert cnt == Counter({('source', 'MC'): 17, ('source', 'SQ'): 10, ('source', 'S'): 7,
                           ('horiz', 'MC'): 17, ('horiz', 'SQ'): 10, ('horiz', 'S'): 7,
                           ('vert', 'MC'): 16, ('vert', 'SQ'): 10, ('vert', 'S'): 6}), cnt
    bad = ('上題', '參考第', 'previous question', '<br>', '以上皆')
    for i, q in enumerate(Q):
        assert q['diff'] in (1, 2, 3)
        assert q['topic'] in TOPICS
        txt = repr(q)
        for b in bad:
            assert b not in txt, (i, b)
        if q['kind'] == 'MC':
            for L in ('zh', 'en'):
                o = q.get('opts_' + L) or q['opts']
                assert len(o) == 4 and len(set(o)) == 4, (i, o)
            idx = 'ABCD'.index(q['answer'])
            if '_chk' in q:
                assert q['opts_zh'][idx] == q['_chk'], (i, q['opts_zh'][idx], q['_chk'])
        elif q['kind'] == 'SQ':
            assert 2 <= len(q['parts']) <= 4, i
            assert 2 <= sum(p['marks'] for p in q['parts']) <= 8, (i, sum(p['marks'] for p in q['parts']))
        else:
            assert 2 <= q['marks'] <= 3, i
    # 部分數值重算
    assert abs(T - 3 * 0.25 * G) < 1e-9 and abs(th - 75.5225) < 1e-3
    assert sf(2.5) == '2.50' and sf(0.125, 2) == '0.13' and sf(4759.5) == '4760'
    d = Counter(q['diff'] for q in Q)
    a = Counter(q['answer'] for q in Q if q['kind'] == 'MC')
    nf = sum(1 for q in Q if q.get('fig') or q.get('fig_zh'))
    sqf = sum(1 for q in Q if q['kind'] == 'SQ' and (q.get('fig') or q.get('fig_zh')))
    return dict(diff=dict(sorted(d.items())), ans=dict(sorted(a.items())), figs=nf, sq_with_fig=sqf)


if __name__ == '__main__':
    print(_selfcheck())
else:
    _selfcheck()
