# C7 新題批次 C7-b2：聲速與回聲（echo）——回聲及聲速計算、聲納、量度聲速實驗
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
from figlib import thermometer, bulb  # noqa: F401（本批次沒有用到溫度計及燈泡）
import math

TOPICS = {'echo': {'zh': '聲速與回聲', 'en': 'Speed of sound and echoes'}}
CUR = 'echo'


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


def near(a, b, tol=1e-9):
    return abs(a - b) <= tol * max(1.0, abs(a), abs(b))


# ---------------- 題目 helper ----------------
CHECK = []


def mc(diff, zh, en, correct, wrong, letter, why_zh, why_en, **kw):
    """文字選項：correct 放在 letter 位置，其餘依 wrong 次序。"""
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
    return d


def mcn(diff, zh, en, cor, wrong, unit, why_zh, why_en, n=None, **kw):
    """數值選項：cor 及 wrong 為數值（或 (數值, 有效數字)），由小至大排列，答案字母自動定出。"""
    def fmt(v):
        x, k = v if isinstance(v, tuple) else (v, n or 3)
        return x, (sf(x, k) + (' ' + unit if unit else ''))
    allv = [fmt(cor)] + [fmt(w) for w in wrong]
    cs = allv[0][1]
    allv.sort(key=lambda t: t[0])
    opts = [t[1] for t in allv]
    letter = 'ABCD'[opts.index(cs)]
    d = {'kind': 'MC', 'diff': diff, 'topic': CUR, 'zh': zh, 'en': en, 'answer': letter,
         'why_zh': why_zh, 'why_en': why_en, 'opts': opts}
    CHECK.append((opts, cs, letter))
    d.update(kw)
    return d


def st(n):
    m = {'1': ('只有 (1)', '(1) only'), '2': ('只有 (2)', '(2) only'), '3': ('只有 (3)', '(3) only'),
         '12': ('只有 (1) 和 (2)', '(1) and (2) only'), '13': ('只有 (1) 和 (3)', '(1) and (3) only'),
         '23': ('只有 (2) 和 (3)', '(2) and (3) only'), '123': ('(1)、(2) 和 (3)', '(1), (2) and (3)')}
    return m[n]


def sq(diff, zh, en, parts, **kw):
    d = {'kind': 'SQ', 'diff': diff, 'topic': CUR, 'zh': zh, 'en': en, 'parts': parts}
    d.update(kw)
    return d


def P(marks, lines, zh, en, ms_zh, ms_en, mark, **kw):
    d = {'marks': marks, 'lines': lines, 'zh': zh, 'en': en, 'ms_zh': ms_zh, 'ms_en': ms_en, 'mark': mark}
    d.update(kw)
    return d


def s(diff, marks, lines, zh, en, ans_zh, ans_en, **kw):
    d = {'kind': 'S', 'diff': diff, 'topic': CUR, 'marks': marks, 'lines': lines, 'zh': zh, 'en': en,
         'ans_zh': ans_zh, 'ans_en': ans_en}
    d.update(kw)
    return d


def figs(fn, *a, **k):
    return {'fig_zh': fn('zh', *a, **k), 'fig_en': fn('en', *a, **k)}


def pfigs(fn, *a, **k):
    """分題用的圖（分題 dict 也用 fig_zh / fig_en）。"""
    return figs(fn, *a, **k)


# ---------------- 圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round,line join=round]'
END = r'\end{tikzpicture}'
LAB = {
    'zh': {'wall': '牆', 'cliff': '懸崖', 'building': '大廈', 'sea': '海面', 'bed': '海床', 'fish': '魚群',
           'tb': '時基：%s／格', 'mic': '咪高峰', 'cro': '示波器', 'src': '聲源 S', 'sensor': '超聲波感應器',
           'water': '水', 'probe': '探頭', 'steel': '船身鋼板', 'sig': '咪高峰訊號', 'time': '時間 $t$ / s',
           'robot': '機械人吸塵機', 'X': '懸崖 X', 'Y': '懸崖 Y', 'transducer': '聲納裝置', 'P1': '牆 1', 'P2': '牆 2'},
    'en': {'wall': 'wall', 'cliff': 'cliff', 'building': 'building', 'sea': 'sea surface', 'bed': 'sea bed', 'fish': 'fish',
           'tb': 'time base: %s/div', 'mic': 'microphone', 'cro': 'CRO', 'src': 'source S', 'sensor': 'ultrasonic sensor',
           'water': 'water', 'probe': 'probe', 'steel': 'steel hull plate', 'sig': 'microphone signal', 'time': 'time $t$ / s',
           'robot': 'robot vacuum', 'X': 'cliff X', 'Y': 'cliff Y', 'transducer': 'sonar unit', 'P1': 'wall 1', 'P2': 'wall 2'},
}


def ray(x1, y1, x2, y2, opt='thick'):
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    return (r'\draw[%s,-{Stealth[length=2.4mm]}] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, x1, y1, mx, my) +
            r'\draw[%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, mx, my, x2, y2))


def dimh(x1, x2, y, lab, pos='below'):
    return (r'\draw[{Stealth[length=1.8mm]}-{Stealth[length=1.8mm]}] (%.3f,%.3f) -- (%.3f,%.3f) node[midway,%s,inner sep=2pt] {%s};' % (x1, y, x2, y, pos, lab) +
            r'\draw[gray] (%.3f,%.3f) -- ++(0,0.25) (%.3f,%.3f) -- ++(0,0.25);' % (x1, y - 0.12, x2, y - 0.12))


def dimv(x, y1, y2, lab=None, pos='right'):
    b = (r'\draw[gray] (%.3f,%.3f) -- ++(0.25,0) (%.3f,%.3f) -- ++(0.25,0);' % (x - 0.12, y1, x - 0.12, y2) +
         r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (%.3f,%.3f) -- (%.3f,%.3f)' % (x, y1, x, y2))
    if lab:
        b += r' node[midway,%s,inner sep=2pt] {%s}' % (pos, lab)
    return b + ';'


def person(x, y=0.0, s=1.0, lab=None):
    b = r'\draw[line width=0.9pt] (%.3f,%.3f) circle (%.3f);' % (x, y + 1.42 * s, 0.15 * s)
    b += r'\draw[line width=0.9pt] (%.3f,%.3f) -- (%.3f,%.3f);' % (x, y + 1.27 * s, x, y + 0.62 * s)
    b += r'\draw[line width=0.9pt] (%.3f,%.3f) -- (%.3f,%.3f) -- (%.3f,%.3f);' % (x - 0.22 * s, y, x, y + 0.62 * s, x + 0.22 * s, y)
    b += r'\draw[line width=0.9pt] (%.3f,%.3f) -- (%.3f,%.3f) -- (%.3f,%.3f);' % (x - 0.3 * s, y + 0.85 * s, x, y + 1.12 * s, x + 0.3 * s, y + 0.85 * s)
    if lab:
        b += r'\node[above,inner sep=2pt] at (%.3f,%.3f) {%s};' % (x, y + 1.58 * s, lab)
    return b


def obj(kind, x, side=1, lab=None, h=2.6):
    """反射面。side=1：反射面向左（物體在 x 的右邊）；side=-1：反射面向右。"""
    f = side
    b = ''
    if kind == 'cliff':
        pts = [(0, 0), (0.15, 0.7), (-0.05, 1.4), (0.12, 2.1), (0, h)]
        poly = ' -- '.join('(%.3f,%.3f)' % (x + f * px, py) for px, py in pts)
        b += r'\fill[gray!30] %s -- (%.3f,%.3f) -- (%.3f,0) -- cycle;' % (poly, x + f * 1.3, h, x + f * 1.3)
        b += r'\draw[thick] %s -- (%.3f,%.3f);' % (poly, x + f * 1.3, h)
        top = (x + f * 0.65, h)
    elif kind == 'building':
        b += r'\draw[thick,fill=gray!15] (%.3f,0) rectangle (%.3f,%.3f);' % (x, x + f * 1.6, h + 0.4)
        for i in range(3):
            for j in range(4):
                xx = x + f * (0.3 + i * 0.45)
                yy = 0.4 + j * 0.65
                b += r'\draw (%.3f,%.3f) rectangle (%.3f,%.3f);' % (xx, yy, xx + f * 0.25, yy + 0.35)
        top = (x + f * 0.8, h + 0.4)
    else:  # wall
        b += r'\fill[gray!30] (%.3f,0) rectangle (%.3f,%.3f);' % (x, x + f * 0.35, h)
        b += r'\draw[thick] (%.3f,0) -- (%.3f,%.3f) -- (%.3f,%.3f) -- (%.3f,0);' % (x, x, h, x + f * 0.35, h, x + f * 0.35)
        top = (x + f * 0.17, h)
    if lab:
        b += r'\node[above,inner sep=2pt] at (%.3f,%.3f) {%s};' % (top[0], top[1], lab)
    return b


def scene(L, people=(), objs=(), dims=(), pulse=None, x0=-0.8, x1=None, extra=''):
    """people: [(x, 標籤)]；objs: [(種類, x, side, 標籤key或None)]；dims: [(x1, x2, y, 文字)]；pulse: (xa, xb, y)。"""
    t = LAB[L]
    b = PIC
    xs = [o[1] + o[2] * 1.4 for o in objs] + [p[0] for p in people]
    if x1 is None:
        x1 = max(xs) + 0.2
    xa = min([x0] + [o[1] + o[2] * 1.4 for o in objs])
    b += r'\draw[thick] (%.3f,0) -- (%.3f,0);' % (xa - 0.1, x1)
    for k, x, side, labk in objs:
        b += obj(k, x, side, t.get(labk, labk) if labk else None)
    for x, lab in people:
        b += person(x, lab=lab)
    if pulse:
        xa_, xb_, y = pulse
        b += ray(xa_, y, xb_, y, 'thick') + ray(xb_, y - 0.35, xa_, y - 0.35, 'thick,dashed')
    for d in dims:
        b += dimh(*d)
    return b + extra + END


def robot(x, lab):
    b = r'\draw[thick,fill=gray!15] (%.3f,0.05) rectangle (%.3f,0.45);' % (x - 0.6, x + 0.6)
    b += r'\fill (%.3f,0.18) rectangle (%.3f,0.32);' % (x + 0.6, x + 0.68)
    b += r'\draw[thick,fill=white] (%.3f,0.05) circle (0.06) (%.3f,0.05) circle (0.06);' % (x - 0.35, x + 0.35)
    b += r'\node[above,inner sep=2pt] at (%.3f,0.45) {%s};' % (x, lab)
    return b


def ship_sea(L, depth=None, fish=False, hull_dim=None, fish_lab=True):
    t = LAB[L]
    yb = -3.3
    b = PIC
    b += r'\fill[gray!10] (-3.8,0) rectangle (3,%.2f);' % yb
    b += r'\draw[thick] (-3.8,0) -- (3,0); \draw[thick] (-3.8,%.2f) -- (3,%.2f);' % (yb, yb)
    for i in range(18):
        x = -3.6 + i * 0.38
        b += r'\draw (%.3f,%.2f) -- (%.3f,%.2f);' % (x, yb, x - 0.2, yb - 0.22)
    b += r'\node[above right,inner sep=2pt] at (-3.8,0) {%s};' % t['sea']
    b += r'\node[above right,inner sep=2pt] at (-3.8,%.2f) {%s};' % (yb, t['bed'])
    b += r'\draw[thick,fill=white] (-1.6,0.45) -- (1.6,0.45) -- (1.25,-0.3) -- (-1.25,-0.3) -- cycle;'
    b += r'\draw[thick,fill=white] (-0.55,0.45) rectangle (0.65,1.0);'
    b += r'\fill (-0.14,-0.3) rectangle (0.14,-0.42);'
    if fish:
        b += r'\draw[dashed] (0,-0.42) -- (-1.15,%.2f) (0,-0.42) -- (1.15,%.2f);' % (yb, yb)
        for fx, fy in [(-0.25, -1.45), (0.2, -1.62), (-0.05, -1.85), (0.32, -1.3)]:
            b += r'\fill (%.3f,%.3f) ellipse (0.15 and 0.06);' % (fx, fy)
            b += r'\fill (%.3f,%.3f) -- (%.3f,%.3f) -- (%.3f,%.3f) -- cycle;' % (fx + 0.13, fy, fx + 0.25, fy + 0.07, fx + 0.25, fy - 0.07)
        if fish_lab:
            b += r'\draw[gray] (0.6,-1.55) -- (1.7,-1.55); \node[right,inner sep=2pt] at (1.7,-1.55) {%s};' % t['fish']
    else:
        b += ray(-0.25, -0.45, -0.25, yb + 0.05) + ray(0.25, yb + 0.05, 0.25, -0.45, 'thick,dashed')
    if depth:
        y0 = 0 if hull_dim else -0.3
        b += r'\draw[gray] (1.3,-0.3) -- (2.55,-0.3);' if not hull_dim else ''
        b += dimv(2.4, y0, yb, depth)
    return b + END


U = 0.55


def cro(L, spikes, tb, nx=10, ny=4, base=1.0):
    """示波器屏幕：方格 U×U；spikes: [(格位置, 高度(格), 標籤)]。"""
    t = LAB[L]
    W, H = nx * U, ny * U
    b = PIC
    b += r'\draw[gray!55,line width=0.3pt] (0,0) grid[step=%.3f] (%.3f,%.3f);' % (U, W, H)
    b += r'\draw[line width=0.9pt] (0,0) rectangle (%.3f,%.3f);' % (W, H)
    y0 = base * U
    path = '(0,%.3f)' % y0
    for xd, hd, lab in spikes:
        x = xd * U
        path += ' -- (%.3f,%.3f) -- (%.3f,%.3f) -- (%.3f,%.3f)' % (x - 0.06, y0, x, y0 + hd * U, x + 0.06, y0)
    path += ' -- (%.3f,%.3f)' % (W, y0)
    b += r'\draw[thick] %s;' % path
    for xd, hd, lab in spikes:
        if lab:
            b += r'\node[above,inner sep=1.5pt,fill=white] at (%.3f,%.3f) {%s};' % (xd * U, y0 + hd * U, lab)
    b += r'\node[below,inner sep=3pt] at (%.3f,0) {%s};' % (W / 2, t['tb'] % tb)
    return b + END


def logger(L, peaks, tmax=0.6, step=0.1, sx=10.0):
    """咪高峰訊號–時間圖。peaks: [(t, 高度, 標籤)]。"""
    t = LAB[L]
    b = PIC
    X = tmax * sx
    b += r'\draw[-{Stealth[length=2mm]}] (0,0) -- (%.3f,0) node[right] {%s};' % (X + 0.5, t['time'])
    b += r'\draw[-{Stealth[length=2mm]}] (0,0) -- (0,2.3) node[above] {%s};' % t['sig']
    n = int(round(tmax / step))
    for i in range(n + 1):
        x = i * step * sx
        b += r'\draw (%.3f,0) -- (%.3f,-0.1) node[below] {%s};' % (x, x, sf(i * step, 1) if i else '0')
    for i in range(n):
        x = (i + 0.5) * step * sx
        b += r'\draw (%.3f,0) -- (%.3f,-0.06);' % (x, x)
    for tt, h, lab in peaks:
        x = tt * sx
        pts = ['(%.3f,%.3f)' % (x + k * 0.04, (h * math.exp(-(k - 1) / 3.0) if k % 2 else 0.0)) for k in range(11)]
        b += r'\draw[thick] %s;' % ' -- '.join(pts)
        if lab:
            b += r'\node[above,inner sep=2pt] at (%.3f,%.3f) {%s};' % (x + 0.04, h, lab)
    return b + END


def mics(L, dlab, cro_box=True):
    t = LAB[L]
    b = PIC
    b += r'\draw[thick] (-0.6,0) -- (8.2,0);'
    b += r'\fill (0.3,0.6) circle (2pt); \node[above,inner sep=3pt] at (0.3,0.6) {%s};' % t['src']
    for x, lab in [(2.6, 'A'), (7.0, 'B')]:
        b += r'\draw[thick] (%.3f,0) -- (%.3f,0.45);' % (x, x)
        b += r'\draw[thick,fill=white] (%.3f,0.6) circle (0.15);' % x
        b += r'\node[below right,inner sep=2pt] at (%.3f,0.5) {%s};' % (x + 0.12, lab)
    if cro_box:
        b += r'\draw[thick,fill=white] (3.7,1.6) rectangle (5.9,2.9);'
        b += r'\draw (3.95,1.8) rectangle (5.15,2.7); \draw (5.5,2.25) circle (0.12);'
        b += r'\node[above,inner sep=2pt] at (4.8,2.9) {%s};' % t['cro']
        b += r'\draw (2.6,0.75) .. controls (2.6,1.4) and (3.3,2.0) .. (3.7,2.0);'
        b += r'\draw (7.0,0.75) .. controls (7.0,1.4) and (6.3,2.0) .. (5.9,2.0);'
    b += dimh(2.6, 7.0, -0.35, dlab)
    return b + END


def tank(L, Hlab, wlab=None):
    t = LAB[L]
    b = PIC
    b += r'\fill[gray!15] (0,0) rectangle (3.2,1.6);'
    b += r'\draw[thick] (0,4.2) -- (0,0) -- (3.2,0) -- (3.2,4.2);'
    b += r'\draw[thick] (-0.1,4.2) -- (3.3,4.2);'
    b += r'\draw (0,1.6) -- (3.2,1.6); \node[below left,inner sep=3pt] at (3.2,1.6) {%s};' % t['water']
    b += r'\draw[thick,fill=white] (1.25,3.95) rectangle (1.95,4.2);'
    b += r'\draw[gray] (1.95,4.08) -- (3.9,4.6); \node[right,inner sep=2pt] at (3.9,4.6) {%s};' % t['sensor']
    b += ray(1.42, 3.9, 1.42, 1.65) + ray(1.78, 1.65, 1.78, 3.9, 'thick,dashed')
    b += r'\draw[gray] (1.95,3.95) -- (4.0,3.95) (3.2,0) -- (4.0,0);'
    b += dimv(3.85, 0, 3.95, Hlab)
    if wlab:
        b += dimv(0.5, 0, 1.6, wlab)
    return b + END


def plate(L, tlab=None, lab='steel'):
    t = LAB[L]
    b = PIC
    b += r'\fill[gray!25] (0,0) rectangle (5.0,1.3); \draw[thick] (0,0) rectangle (5.0,1.3);'
    b += r'\node[below,inner sep=3pt] at (2.5,0) {%s};' % t[lab]
    b += r'\draw[thick,fill=white] (2.1,1.3) rectangle (2.9,1.75); \draw[thick] (2.5,1.75) -- (2.5,2.2);'
    b += r'\node[right,inner sep=3pt] at (2.9,1.6) {%s};' % t['probe']
    b += ray(2.35, 1.25, 2.35, 0.05) + ray(2.65, 0.05, 2.65, 1.25, 'thick,dashed')
    if tlab:
        b += r'\draw[gray] (5.0,1.3) -- (5.7,1.3) (5.0,0) -- (5.7,0);'
        b += dimv(5.55, 0, 1.3, tlab)
    return b + END


def table(L, rows, hw=2.6, cw=1.5, rh=0.62):
    ncol = len(rows[0][1]) + 1
    Wd = hw + (ncol - 1) * cw
    H = rh * len(rows)
    b = PIC + r'\draw (0,0) rectangle (%.2f,%.2f);' % (Wd, -H)
    for r in range(1, len(rows)):
        b += r'\draw (0,%.2f) -- (%.2f,%.2f);' % (-r * rh, Wd, -r * rh)
    for c in range(ncol - 1):
        x = hw + c * cw
        b += r'\draw (%.2f,0) -- (%.2f,%.2f);' % (x, x, -H)
    for r, (hd, vals) in enumerate(rows):
        y = -(r + 0.5) * rh
        hdt = hd[L] if isinstance(hd, dict) else hd
        b += r'\node at (%.2f,%.2f) {%s};' % (hw / 2, y, hdt)
        for c, v in enumerate(vals):
            b += r'\node at (%.2f,%.2f) {%s};' % (hw + (c + 0.5) * cw, y, v)
    return b + END


def graph(L, pts, line, xmax, xstep, ymax, ystep, xlab, ylab, unit=1.0, minor=5):
    """方格紙圖：每 xstep / ystep 為 unit cm（正方形大格，minor 小格）。pts: [(x,y)]；line: ((x1,y1),(x2,y2))。"""
    nx, ny = int(round(xmax / xstep)), int(round(ymax / ystep))
    W, H = nx * unit, ny * unit
    sx, sy = unit / xstep, unit / ystep
    b = PIC
    b += r'\draw[gray!30,line width=0.2pt] (0,0) grid[step=%.3f] (%.3f,%.3f);' % (unit / minor, W, H)
    b += r'\draw[gray!70,line width=0.4pt] (0,0) grid[step=%.3f] (%.3f,%.3f);' % (unit, W, H)
    b += r'\draw[-{Stealth[length=2mm]}] (0,0) -- (%.3f,0) node[right] {%s};' % (W + 0.8, xlab[L])
    b += r'\draw[-{Stealth[length=2mm]}] (0,0) -- (0,%.3f) node[above] {%s};' % (H + 0.4, ylab[L])
    for i in range(nx + 1):
        b += r'\node[below,inner sep=2pt] at (%.3f,0) {%s};' % (i * unit, sf(i * xstep, 2) if i else '0')
    for j in range(1, ny + 1):
        v = j * ystep
        b += r'\node[left,inner sep=2pt] at (0,%.3f) {%s};' % (j * unit, ('%d' % v) if abs(v - round(v)) < 1e-9 else sf(v, 2))
    (x1, y1), (x2, y2) = line
    b += r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (x1 * sx, y1 * sy, x2 * sx, y2 * sy)
    for x, y in pts:
        X, Y = x * sx, y * sy
        b += r'\draw[line width=0.8pt] (%.3f,%.3f) -- (%.3f,%.3f) (%.3f,%.3f) -- (%.3f,%.3f);' % (X - 0.09, Y - 0.09, X + 0.09, Y + 0.09, X - 0.09, Y + 0.09, X + 0.09, Y - 0.09)
    return b + END


Q = []
V = 340.0

# =====================================================================
# MC
# =====================================================================

# MC1 易：井深
t = 0.40
d = V * t / 2
Q.append(mcn(1,
    r'一名學生向一口深井大叫，0.40 s 後聽到由井底水面反射回來的回聲。空氣中的聲速為 340 m s$^{-1}$。井口與水面相距多遠？',
    r'A student shouts into a deep well and hears the echo from the water surface at the bottom 0.40 s later. The speed of sound in air is 340 m s$^{-1}$. How far is the water surface below the top of the well?',
    (d, 2), [(V * t, 3), (V * t * 2, 3), (V / t, 3)], 'm',
    r'聲音來回共走 $2d$：$2d=340\times0.40=136$ m，$d=%s$ m。136 m 是忘記除以 2；272 m 是把來回距離再乘 2；850 m 是誤用 $v\div t$。' % sf(d, 2),
    r'The sound travels $2d$ there and back: $2d=340\times0.40=136$ m, so $d=%s$ m. 136 m forgets to divide by 2; 272 m multiplies by 2 instead; 850 m wrongly uses $v\div t$.' % sf(d, 2)))

# MC2 易：探魚器
t, v = 0.012, 1500
d = v * t / 2
Q.append(mcn(1,
    r'一艘漁船的探魚器垂直向下發出超聲波脈衝，0.012 s 後收到由一群魚反射的回聲。海水中的聲速為 1500 m s$^{-1}$。魚群在探魚器下面多深？',
    r'The fish finder of a fishing boat sends an ultrasonic pulse vertically downwards and receives the echo from a shoal of fish 0.012 s later. The speed of sound in sea water is 1500 m s$^{-1}$. How deep is the shoal of fish below the fish finder?',
    (d, 2), [(d / 2, 2), (d * 2, 2), (d * 10, 2)], 'm',
    r'$d=\dfrac{vt}{2}=\dfrac{1500\times0.012}{2}=%s$ m。18 m 忘記來回；4.5 m 多除了一次 2；90 m 把 0.012 s 看成 0.12 s。' % sf(d, 2),
    r'$d=\dfrac{vt}{2}=\dfrac{1500\times0.012}{2}=%s$ m. 18 m forgets the return trip; 4.5 m divides by 2 twice; 90 m misreads 0.012 s as 0.12 s.' % sf(d, 2)))

# MC3 易：回聲概念判斷
Q.append(mc(1,
    r'下列有關回聲的敘述，哪些正確？\\(1) 聲音遇到又大又硬的平滑牆壁時，反射較明顯，回聲較清楚。\\(2) 在四周空曠的大草地上大叫，通常聽不到回聲。\\(3) 回聲的波長比原來的聲音長。',
    r'Which of the following statements about echoes are correct?\\(1) Sound is reflected more strongly by a large, hard and smooth wall, so the echo is clearer.\\(2) A person shouting in the middle of a large open field usually hears no echo.\\(3) The wavelength of an echo is longer than that of the original sound.',
    st('12'), [st('1'), st('2'), st('13')], 'D',
    r'(1) 正確：大而硬的平滑表面把大部分聲能反射回來。(2) 正確：附近沒有反射面，聲音不會反射回來。(3) 錯誤：反射時聲音的頻率及速率都不變，所以波長不變。',
    r'(1) Correct: a large, hard, smooth surface reflects most of the sound energy. (2) Correct: there is no nearby reflecting surface, so no sound comes back. (3) Incorrect: on reflection the frequency and the speed are unchanged, so the wavelength is unchanged.'))

# MC4 易：清楚回聲的最短距離（炎熱的日子）
tmin, v = 0.10, 346
dmin = v * tmin / 2
Q.append(mcn(1,
    r'人耳要清楚分辨原來的聲音與它的回聲，兩者最少要相隔 0.10 s。在一個炎熱的日子，空氣中的聲速為 346 m s$^{-1}$。當天一名學生要站在離大牆最少多遠的位置拍手，才可聽到清楚的回聲？',
    r'The human ear can distinguish an echo from the original sound only if they are at least 0.10 s apart. On a hot day the speed of sound in air is 346 m s$^{-1}$. On that day, what is the minimum distance from a large wall at which a student must clap in order to hear a distinct echo?',
    (dmin, 3), [(dmin / 2, 3), (dmin * 2, 3), (v / tmin, 3)], 'm',
    r'$2d=346\times0.10=34.6$ m，$d=%s$ m。34.6 m 忘記來回；8.65 m 多除了一次 2；3460 m 誤用 $v\div t$。' % sf(dmin, 3),
    r'$2d=346\times0.10=34.6$ m, so $d=%s$ m. 34.6 m forgets the return trip; 8.65 m divides by 2 twice; 3460 m wrongly uses $v\div t$.' % sf(dmin, 3)))

# MC5 易：工地打樁聲
t = 0.60
d = V * t
Q.append(mcn(1,
    r'一名市民看見遠處工地的打樁機撞擊樁柱，0.60 s 後才聽到撞擊聲。空氣中的聲速為 340 m s$^{-1}$，光傳播所需的時間可略去不計。打樁機與他相距多遠？',
    r'A man sees a pile driver at a distant construction site strike a pile, and hears the bang 0.60 s later. The speed of sound in air is 340 m s$^{-1}$ and the time taken by light can be neglected. How far is the pile driver from him?',
    (d, 3), [(d / 2, 3), (d / 4, 2), (d * 2, 3)], 'm',
    r'撞擊聲由工地直接傳到他，不是回聲，不用除以 2：$d=340\times0.60=%s$ m。102 m 誤當回聲除以 2；51 m 除了兩次 2；408 m 乘了 2。' % sf(d, 3),
    r'The bang travels directly from the site to him; it is not an echo, so do not divide by 2: $d=340\times0.60=%s$ m. 102 m wrongly treats it as an echo; 51 m divides by 2 twice; 408 m multiplies by 2.' % sf(d, 3)))

# MC6 易：運動會計時
d = 60
dt = d / V
Q.append(mcn(1,
    r'運動會的 60 m 短跑中，計時員站在終點，聽到起點的發令槍聲才按下秒錶。空氣中的聲速為 340 m s$^{-1}$。他記錄的時間比運動員實際所用的時間短了約多少？',
    r'In a 60 m sprint on sports day, a timekeeper at the finishing line starts his stopwatch when he hears the starting gun fired at the starting line. The speed of sound in air is 340 m s$^{-1}$. By about how much is his recorded time shorter than the actual time taken by the runner?',
    (dt, 2), [(dt / 2, 2), (dt * 2, 2), (V / d, 2)], 's',
    r'槍聲要走 60 m 才到計時員：$t=\dfrac{60}{340}=%s$ s，所以記錄時間短了約 0.18 s。0.088 s 誤除以 2；0.35 s 誤當來回；5.7 s 誤用 $v\div d$。' % sf(dt, 2),
    r'The sound needs to travel 60 m to reach the timekeeper: $t=\dfrac{60}{340}=%s$ s, so the recorded time is about 0.18 s too short. 0.088 s divides by 2; 0.35 s treats it as a return trip; 5.7 s uses $v\div d$.' % sf(dt, 2)))

# MC7 易：潛水員的手提聲納
t, v = 0.060, 1500
d = v * t / 2
Q.append(mcn(1,
    r'一名潛水員用手提聲納向前方發出超聲波脈衝，0.060 s 後收到由一塊礁石反射的回聲。海水中的聲速為 1500 m s$^{-1}$。潛水員與礁石相距多遠？',
    r'A diver points a handheld sonar forwards and sends an ultrasonic pulse. The echo from a rock is received 0.060 s later. The speed of sound in sea water is 1500 m s$^{-1}$. How far is the diver from the rock?',
    (d, 2), [(d / 2, 3), (V * t / 2, 3), (d * 2, 2)], 'm',
    r'$d=\dfrac{1500\times0.060}{2}=%s$ m。90 m 忘記來回；22.5 m 多除了一次 2；10.2 m 誤用空氣中的聲速 340 m s$^{-1}$。' % sf(d, 2),
    r'$d=\dfrac{1500\times0.060}{2}=%s$ m. 90 m forgets the return trip; 22.5 m divides by 2 twice; 10.2 m wrongly uses the speed of sound in air, 340 m s$^{-1}$.' % sf(d, 2)))

# MC8 易：機械人吸塵機
t = 2.0e-3
d = V * t / 2
Q.append(mcn(1,
    r'機械人吸塵機前方的超聲波感應器向一幅牆發出脈衝，2.0 ms 後收到回聲。空氣中的聲速為 340 m s$^{-1}$。吸塵機與牆相距多遠？',
    r'The ultrasonic sensor at the front of a robot vacuum sends a pulse towards a wall and receives the echo 2.0 ms later. The speed of sound in air is 340 m s$^{-1}$. How far is the robot vacuum from the wall?',
    (d, 2), [(V * t, 2), (V * 2.0 / 2, 2), (V * 2.0, 2)], 'm',
    r'$t=2.0\times10^{-3}$ s，$d=\dfrac{340\times2.0\times10^{-3}}{2}=%s$ m。0.68 m 忘記來回；340 m 及 680 m 沒有把 ms 換成 s。' % sf(d, 2),
    r'$t=2.0\times10^{-3}$ s, $d=\dfrac{340\times2.0\times10^{-3}}{2}=%s$ m. 0.68 m forgets the return trip; 340 m and 680 m do not convert ms into s.' % sf(d, 2)))

# MC9 易：哪個不是利用回聲
Q.append(mc(1,
    r'下列哪一項<b>不是</b>利用回聲？',
    r'Which of the following does <b>not</b> make use of echoes?',
    ('由看見閃電至聽到雷聲的時間估計閃電的距離', 'Estimating the distance of lightning from the time between seeing the flash and hearing the thunder'),
    [('蝙蝠在黑暗中找出昆蟲的位置', 'A bat locating insects in the dark'),
     ('測量船用聲納量度海水的深度', 'A survey ship measuring the depth of the sea with sonar'),
     ('醫生用超聲波掃描檢查胎兒', 'A doctor examining a foetus with an ultrasound scan')], 'D',
    r'雷聲由閃電處直接傳到觀察者，沒有反射，所以不是回聲。蝙蝠、聲納及超聲波掃描都是發出聲波，再接收由物體或界面反射回來的回聲。',
    r'The thunder travels directly from the lightning to the observer without reflection, so it is not an echo. Bats, sonar and ultrasound scans all send out sound and receive the echoes reflected by objects or boundaries.'))

# MC10 易：拍手至聽到回聲的時間
d = 51
t = 2 * d / V
Q.append(mcn(1,
    r'一名學生站在一幅大牆前 51 m 處拍手一下。空氣中的聲速為 340 m s$^{-1}$。由拍手至聽到回聲需時多久？',
    r'A student stands 51 m in front of a large wall and claps once. The speed of sound in air is 340 m s$^{-1}$. How long after the clap does the student hear the echo?',
    (t, 2), [(t / 2, 2), (t / 4, 2), (t * 2, 2)], 's',
    r'$t=\dfrac{2d}{v}=\dfrac{2\times51}{340}=%s$ s。0.15 s 忘記來回；0.075 s 把距離除以 2；0.60 s 乘多了一次 2。' % sf(t, 2),
    r'$t=\dfrac{2d}{v}=\dfrac{2\times51}{340}=%s$ s. 0.15 s forgets the return trip; 0.075 s halves the distance; 0.60 s multiplies by 2 once too often.' % sf(t, 2)))

# MC11 易：由已知深度求海水中聲速
d, t = 1110, 1.5
v = 2 * d / t
Q.append(mcn(1,
    r'某處海床深 1110 m。測量船在該處向海床發出聲納脈衝，1.5 s 後收到回聲。由此求得的海水中聲速是多少？',
    r'At a certain place the sea bed is 1110 m deep. A survey ship there sends a sonar pulse towards the sea bed and receives the echo 1.5 s later. What is the speed of sound in sea water found from these data?',
    (v, 3), [(d / t, 3), (d * t / 2, 3), (d / t / 2, 3)], 'm s$^{-1}$',
    r'$v=\dfrac{2d}{t}=\dfrac{2\times1110}{1.5}=%s$ m s$^{-1}$。740 忘記來回；370 把距離除以 2 再除以時間；833 誤用 $\dfrac{d\times t}{2}$。' % sf(v, 3),
    r'$v=\dfrac{2d}{t}=\dfrac{2\times1110}{1.5}=%s$ m s$^{-1}$. 740 forgets the return trip; 370 halves the distance and then divides by the time; 833 wrongly uses $\dfrac{d\times t}{2}$.' % sf(v, 3)))

# MC12 易：走向牆壁，回聲時間及響度
Q.append(mc(1,
    r'一名學生一邊慢慢走向一幅大牆，一邊每隔一段時間拍手一下。與在較遠處比較，在較近處拍手時，由拍手至聽到回聲的時間及回聲的響度有甚麼改變？',
    r'A student walks slowly towards a large wall and claps from time to time. Compared with clapping farther away, how do the time between the clap and the echo and the loudness of the echo change when the student is nearer the wall?',
    ('時間較短，回聲較響', 'The time is shorter and the echo is louder.'),
    [('時間較短，回聲較弱', 'The time is shorter and the echo is softer.'),
     ('時間較長，回聲較響', 'The time is longer and the echo is louder.'),
     ('時間不變，回聲較響', 'The time is unchanged and the echo is louder.')], 'D',
    r'距離較近，聲音來回的路程 $2d$ 較短，所以時間較短；聲音傳播的路程較短，散開及損失的能量較少，所以回聲較響。',
    r'When the student is nearer, the round-trip path $2d$ is shorter, so the time is shorter. The sound travels a shorter path, so less energy spreads out or is lost and the echo is louder.'))

# MC13 易：山洞長度
t = 0.35
d = V * t / 2
Q.append(mcn(1,
    r'一名探險者在一個山洞的洞口大叫，0.35 s 後聽到由洞的盡頭石壁反射的回聲。空氣中的聲速為 340 m s$^{-1}$。洞口至盡頭石壁相距多遠？',
    r'An explorer shouts at the entrance of a cave and hears the echo from the rock wall at the far end of the cave 0.35 s later. The speed of sound in air is 340 m s$^{-1}$. How far is the far wall from the entrance?',
    (d, 3), [(V * t, 3), (2 * V * t, 3), (V / t, 3)], 'm',
    r'$d=\dfrac{340\times0.35}{2}=%s$ m。119 m 忘記來回；238 m 把來回路程乘 2；971 m 誤用 $v\div t$。' % sf(d, 3),
    r'$d=\dfrac{340\times0.35}{2}=%s$ m. 119 m forgets the return trip; 238 m multiplies by 2; 971 m uses $v\div t$.' % sf(d, 3)))

# MC14 易：回聲法需要量度甚麼
Q.append(mc(1,
    r'學生用回聲法量度空氣中的聲速：在一幅大牆前拍手，並量度由拍手至聽到回聲的時間。要計算聲速，學生必須量度下列哪些物理量？\\(1) 學生與牆之間的距離\\(2) 由拍手至聽到回聲的時間\\(3) 拍手聲的頻率',
    r'A student measures the speed of sound in air by the echo method: he claps in front of a large wall and measures the time between the clap and the echo. Which of the following quantities must be measured in order to calculate the speed of sound?\\(1) the distance between the student and the wall\\(2) the time between the clap and the echo\\(3) the frequency of the clapping sound',
    st('12'), [st('1'), st('2'), st('123')], 'A',
    r'$v=\dfrac{2d}{t}$，只需要距離 $d$ 及時間 $t$。聲速與頻率無關，拍手聲也沒有單一頻率，所以 (3) 不需要。',
    r'$v=\dfrac{2d}{t}$, so only the distance $d$ and the time $t$ are needed. The speed of sound does not depend on frequency, and a clap has no single frequency, so (3) is not needed.'))

# MC15 易：冰山
t, v = 0.80, 1450
d = v * t / 2
Q.append(mcn(1,
    r'一艘船在寒冷的海域用聲納探測前方水中的冰山。聲納脈衝發出後 0.80 s 收到由冰山反射的回聲。該處海水中的聲速為 1450 m s$^{-1}$。冰山與船相距多遠？',
    r'A ship uses sonar to detect an iceberg in the water ahead in a cold sea. The echo from the iceberg is received 0.80 s after the sonar pulse is sent. The speed of sound in the sea water there is 1450 m s$^{-1}$. How far is the iceberg from the ship?',
    (d, 3), [(d / 2, 3), (d / 4, 3), (v * t, 3)], 'm',
    r'$d=\dfrac{1450\times0.80}{2}=%s$ m。1160 m 忘記來回；290 m 及 145 m 多除了 2。' % sf(d, 3),
    r'$d=\dfrac{1450\times0.80}{2}=%s$ m. 1160 m forgets the return trip; 290 m and 145 m divide by 2 too many times.' % sf(d, 3)))

# MC16 中：兩幅牆之間，第二個回聲
d1, d2 = 34, 51
t2 = 2 * d2 / V
Q.append(mcn(2,
    r'一名學生站在兩幅互相平行的大牆之間，與牆 1 相距 34 m，與牆 2 相距 51 m。他拍手一下，先後聽到兩個回聲。空氣中的聲速為 340 m s$^{-1}$。拍手後多久聽到第二個回聲？',
    r'A student stands between two large parallel walls, 34 m from wall 1 and 51 m from wall 2. He claps once and hears two echoes one after the other. The speed of sound in air is 340 m s$^{-1}$. How long after the clap does he hear the second echo?',
    (t2, 2), [(2 * d1 / V, 2), (d2 / V, 2), (2 * (d2 - d1) / V, 2)], 's',
    r'第二個回聲來自較遠的牆 2：$t=\dfrac{2\times51}{340}=%s$ s。0.20 s 是第一個回聲（牆 1）；0.15 s 忘記來回；0.10 s 是兩個回聲的相隔時間。' % sf(t2, 2),
    r'The second echo comes from the farther wall 2: $t=\dfrac{2\times51}{340}=%s$ s. 0.20 s is the first echo (wall 1); 0.15 s forgets the return trip; 0.10 s is the interval between the two echoes.' % sf(t2, 2),
    **figs(lambda L: scene(L, people=[(3.4, None)], objs=[('wall', 0.0, -1, 'P1'), ('wall', 8.5, 1, 'P2')],
                           dims=[(0.0, 3.4, -0.45, '34 m'), (3.4, 8.5, -0.45, '51 m')], x0=-0.6, x1=9.1))))

# MC17 易：棒球場
v, t = 343, 0.35
d = v * t
Q.append(mcn(1,
    r'一名觀眾在球場看棒球比賽，他看見球棒擊中球後 0.35 s 才聽到擊球聲。空氣中的聲速為 343 m s$^{-1}$，光傳播所需的時間可略去不計。擊球處與觀眾相距多遠？',
    r'A spectator watching a baseball game hears the sound of the bat hitting the ball 0.35 s after he sees it happen. The speed of sound in air is 343 m s$^{-1}$ and the time taken by light can be neglected. How far is the batter from the spectator?',
    (d, 3), [(d / 2, 3), (d * 2, 3), (v / t, 3)], 'm',
    r'聲音直接傳到觀眾（不是回聲）：$d=343\times0.35=%s$ m。60.0 m 誤當回聲除以 2；240 m 乘了 2；980 m 誤用 $v\div t$。' % sf(d, 3),
    r'The sound travels directly to the spectator (not an echo): $d=343\times0.35=%s$ m. 60.0 m wrongly halves it as for an echo; 240 m doubles it; 980 m uses $v\div t$.' % sf(d, 3)))

# MC18 難：汽車駛向牆壁，回聲時間
u, d0 = 15, 255
t = 2 * d0 / (V + u)
Q.append(mcn(3,
    r'一輛汽車以 15 m s$^{-1}$ 的穩定速率沿直路駛向一幅垂直的大牆。汽車與牆相距 255 m 時，司機短暫地響號。空氣中的聲速為 340 m s$^{-1}$。響號後多久司機聽到回聲？',
    r'A car travels at a steady speed of 15 m s$^{-1}$ along a straight road towards a large vertical wall. When the car is 255 m from the wall, the driver sounds the horn briefly. The speed of sound in air is 340 m s$^{-1}$. How long after sounding the horn does the driver hear the echo?',
    (t, 3), [(2 * d0 / V, 3), (d0 / V, 2), (d0 / (V + u), 2)], 's',
    r'聲音與汽車在時間 $t$ 內走過的距離之和等於 $2\times255$ m：$(340+15)t=510$，$t=%s$ s。1.50 s 沒有考慮汽車移動；0.75 s 及 0.72 s 忘記聲音要來回。' % sf(t, 3),
    r'In time $t$, the distances travelled by the sound and by the car add up to $2\times255$ m: $(340+15)t=510$, $t=%s$ s. 1.50 s ignores the motion of the car; 0.75 s and 0.72 s forget that the sound goes there and back.' % sf(t, 3)))

# MC19 中：海床變深
t1, t2, v = 0.40, 0.52, 1500
dd = v * (t2 - t1) / 2
Q.append(mcn(2,
    r'一艘測量船沿直線航行，並用聲納垂直向下量度海深。在 X 點時回聲在發出脈衝後 0.40 s 收到；在 Y 點時回聲在 0.52 s 後收到。海水中的聲速為 1500 m s$^{-1}$。Y 點的海床比 X 點深多少？',
    r'A survey ship sails in a straight line and measures the depth of the sea with sonar directed vertically downwards. At point X the echo is received 0.40 s after the pulse is sent; at point Y it is received 0.52 s after. The speed of sound in sea water is 1500 m s$^{-1}$. How much deeper is the sea bed at Y than at X?',
    (dd, 2), [(v * (t2 - t1), 3), (v * t2 / 2, 3), (v * t2, 3)], 'm',
    r'深度 $=\dfrac{vt}{2}$，相差 $=\dfrac{1500\times(0.52-0.40)}{2}=%s$ m。180 m 忘記除以 2；390 m 是 Y 點的深度；780 m 是 Y 點深度未除以 2。' % sf(dd, 2),
    r'Depth $=\dfrac{vt}{2}$, so the difference $=\dfrac{1500\times(0.52-0.40)}{2}=%s$ m. 180 m forgets to divide by 2; 390 m is the depth at Y; 780 m is the depth at Y without dividing by 2.' % sf(dd, 2)))

# MC20 中：兩個咪高峰 + 示波器
dAB, tb, ndiv = 1.70, 2e-3, 2.5
t = ndiv * tb
v = dAB / t
Q.append(mcn(2,
    r'兩個咪高峰 A 和 B 相距 1.70 m，與聲源 S 在同一直線上，並接到雙線示波器的兩個輸入。S 發出一下短促的聲音，示波器屏幕上顯示 A、B 收到的訊號如下（時基 2 ms／格）。空氣中的聲速是多少？',
    r'Two microphones A and B, 1.70 m apart, are in a straight line with a sound source S and are connected to the two inputs of a double-beam CRO. S produces a short sound. The signals received by A and B are shown on the CRO screen below (time base 2 ms/div). What is the speed of sound in air?',
    (v, 3), [(v / 2, 3), (dAB / (ndiv * 1e-3), 3), (2 * dAB / (ndiv * 1e-3), 3)], 'm s$^{-1}$',
    r'兩個脈衝相隔 2.5 格：$t=2.5\times2=5.0$ ms。$v=\dfrac{1.70}{5.0\times10^{-3}}=%s$ m s$^{-1}$。這不是回聲，不用乘 2；170 是誤除以 2；680 是誤當時基為 1 ms／格；1360 是用錯時基又誤乘 2。' % sf(v, 3),
    r'The pulses are 2.5 div apart: $t=2.5\times2=5.0$ ms. $v=\dfrac{1.70}{5.0\times10^{-3}}=%s$ m s$^{-1}$. This is not an echo, so do not multiply by 2. 170 divides by 2; 680 takes the time base as 1 ms/div; 1360 uses the wrong time base and multiplies by 2.' % sf(v, 3),
    **figs(cro, [(2.0, 2.0, 'A'), (4.5, 1.4, 'B')], '2 ms')))

# MC21 中：水缸水位感應器
H, t = 2.00, 6.0e-3
gap = V * t / 2
h = H - gap
Q.append(mcn(2,
    r'一個超聲波感應器裝在水缸頂部，與缸底相距 2.00 m，並垂直向下發出脈衝。脈衝被水面反射，感應器在發出脈衝後 6.0 ms 收到回聲。空氣中的聲速為 340 m s$^{-1}$。缸內的水有多深？',
    r'An ultrasonic sensor is fixed at the top of a water tank, 2.00 m above the bottom, and sends pulses vertically downwards. A pulse is reflected by the water surface and the sensor receives the echo 6.0 ms after sending it. The speed of sound in air is 340 m s$^{-1}$. What is the depth of the water in the tank?',
    (h, 2), [(gap, 3), (H - gap / 2, 3), (V * t, 3)], 'm',
    r'感應器至水面：$\dfrac{340\times6.0\times10^{-3}}{2}=1.02$ m；水深 $=2.00-1.02=%s$ m。1.02 m 是感應器至水面的距離；1.49 m 多除了一次 2；2.04 m 忘記除以 2（比水缸還高，不合理）。' % sf(h, 2),
    r'Sensor to water surface: $\dfrac{340\times6.0\times10^{-3}}{2}=1.02$ m; water depth $=2.00-1.02=%s$ m. 1.02 m is the distance from the sensor to the surface; 1.49 m divides by 2 twice; 2.04 m forgets to divide by 2 (taller than the tank, impossible).' % sf(h, 2),
    **figs(tank, '2.00 m')))

# MC22 中：聲納用超聲波的原因
Q.append(mc(2,
    r'測量船的聲納用超聲波而不用可聽聲。下列哪些是原因？\\(1) 超聲波的波長短，衍射不明顯，可以集中成一窄束射向海床。\\(2) 超聲波在海水中的速率比可聽聲快。\\(3) 超聲波的波長短，可以探測較細小的物體。',
    r'The sonar of a survey ship uses ultrasound instead of audible sound. Which of the following are reasons?\\(1) Ultrasound has a short wavelength, so diffraction is not obvious and it can be sent towards the sea bed as a narrow beam.\\(2) Ultrasound travels faster than audible sound in sea water.\\(3) Ultrasound has a short wavelength, so it can detect smaller objects.',
    st('13'), [st('1'), st('12'), st('23')], 'D',
    r'(1)、(3) 正確：頻率高、波長短，波束不易散開，亦可被較細小的物體有效反射。(2) 錯誤：在同一介質中，不同頻率的聲波速率相同。',
    r'(1) and (3) are correct: the high frequency means a short wavelength, so the beam does not spread much and smaller objects can reflect it effectively. (2) is wrong: in the same medium, sound of all frequencies travels at the same speed.'))

# MC23 中：反應時間令結果偏差
d, tm = 60, 0.39
v = 2 * d / tm
Q.append(mcn(2,
    r'一名學生站在大牆前 60 m 處拍手，他的同學用秒錶量得由拍手至聽到回聲的時間為 0.39 s。由這次量度計得的聲速是多少？',
    r'A student claps 60 m in front of a large wall. His classmate uses a stopwatch and measures the time between the clap and the echo to be 0.39 s. What is the speed of sound calculated from this measurement?',
    (v, 3), [(v / 2, 3), (V, 3), (2 * v, 3)], 'm s$^{-1}$',
    r'$v=\dfrac{2\times60}{0.39}=%s$ m s$^{-1}$。（結果比 340 m s$^{-1}$ 小，因為人手按秒錶有反應時間，時間量得太長。）154 忘記來回；340 是課本數值而不是由數據計算；615 乘多了一次 2。' % sf(v, 3),
    r'$v=\dfrac{2\times60}{0.39}=%s$ m s$^{-1}$. (It is smaller than 340 m s$^{-1}$ because of the reaction time in operating the stopwatch, so the time measured is too long.) 154 forgets the return trip; 340 is the textbook value, not calculated from the data; 615 multiplies by 2 once too often.' % sf(v, 3)))

# MC24 難：拍手次數與間隔數目
d, nclap, T = 57, 26, 8.5
nint = nclap - 1
t = T / nint
v = 2 * d / t
Q.append(mcn(3,
    r'一名學生站在大牆前 57 m 處連續拍手，並調節拍手的快慢，直至每一下拍手聲都與上一下拍手的回聲同時出現。他的同學在第 1 下拍手時開動秒錶，在第 26 下拍手時停止秒錶，讀數為 8.5 s。空氣中的聲速是多少？',
    r'A student stands 57 m in front of a large wall and claps repeatedly. He adjusts the rate until each clap coincides with the echo of the previous clap. His classmate starts a stopwatch at the 1st clap and stops it at the 26th clap; the reading is 8.5 s. What is the speed of sound in air?',
    (v, 3), [(2 * d / (T / nclap), 3), (2 * d / (T / (nint - 1)), 3), (d / t, 3)], 'm s$^{-1}$',
    r'第 1 至第 26 下拍手之間有 25 個間隔，每個間隔等於聲音來回的時間：$t=\dfrac{8.5}{25}=0.34$ s，$v=\dfrac{2\times57}{0.34}=%s$ m s$^{-1}$。349 誤用 26 個間隔；322 誤用 24 個間隔；168 忘記來回。' % sf(v, 3),
    r'There are 25 intervals between the 1st and the 26th claps, and each interval equals the round-trip time: $t=\dfrac{8.5}{25}=0.34$ s, $v=\dfrac{2\times57}{0.34}=%s$ m s$^{-1}$. 349 uses 26 intervals; 322 uses 24 intervals; 168 forgets the return trip.' % sf(v, 3)))

# MC25 難：經水及經空氣傳來的兩下聲音
vw, dt = 1500, 0.50
d = dt / (1 / V - 1 / vw)
Q.append(mcn(3,
    r'一名工人敲擊湖中一根部分浸在水中的金屬柱。一名泳客在遠處，頭部一半浸在水中，先聽到經水傳來的聲音，0.50 s 後再聽到經空氣傳來的聲音。空氣中及水中的聲速分別為 340 m s$^{-1}$ 及 1500 m s$^{-1}$。泳客與金屬柱相距多遠？',
    r'A worker strikes a metal post standing partly in the water of a lake. A swimmer some distance away, with his head half under water, first hears the sound through the water and then, 0.50 s later, the sound through the air. The speeds of sound in air and in water are 340 m s$^{-1}$ and 1500 m s$^{-1}$ respectively. How far is the swimmer from the post?',
    (d, 3), [(V * dt, 3), (2 * d, 3), ((vw - V) * dt, 3)], 'm',
    r'$\dfrac{d}{340}-\dfrac{d}{1500}=0.50$，$d=\dfrac{0.50}{\frac{1}{340}-\frac{1}{1500}}=%s$ m。170 m 只用空氣中聲速；440 m 誤當回聲乘 2；580 m 誤用速率之差乘時間。' % sf(d, 3),
    r'$\dfrac{d}{340}-\dfrac{d}{1500}=0.50$, so $d=\dfrac{0.50}{\frac{1}{340}-\frac{1}{1500}}=%s$ m. 170 m uses the speed in air only; 440 m wrongly doubles it as for an echo; 580 m multiplies the difference in speeds by the time.' % sf(d, 3)))

# MC26 中：超聲波掃描，器官厚度
v, t1, t2 = 1540, 26e-6, 91e-6
th = v * (t2 - t1) / 2
Q.append(mcn(2,
    r'進行超聲波掃描時，探測器向體內發出一個脈衝，在 26 $\mu$s 及 91 $\mu$s 後分別收到由某器官前表面及後表面反射的回聲。超聲波在軟組織中的速率為 1540 m s$^{-1}$。這個器官的厚度是多少？',
    r'In an ultrasound scan, the probe sends a pulse into the body. Echoes from the front and back surfaces of an organ are received 26 $\mu$s and 91 $\mu$s later respectively. The speed of ultrasound in soft tissue is 1540 m s$^{-1}$. What is the thickness of the organ?',
    (th * 100, 2), [(v * t2 / 2 * 100, 2), (v * (t2 - t1) * 100, 2), (v * t2 * 100, 2)], 'cm',
    r'厚度 $=\dfrac{1540\times(91-26)\times10^{-6}}{2}=%s$ m $=%s$ cm。10 cm 忘記除以 2；7.0 cm 是後表面的深度；14 cm 是後表面深度未除以 2。' % (sf(th, 2), sf(th * 100, 2)),
    r'Thickness $=\dfrac{1540\times(91-26)\times10^{-6}}{2}=%s$ m $=%s$ cm. 10 cm forgets to divide by 2; 7.0 cm is the depth of the back surface; 14 cm is that depth without dividing by 2.' % (sf(th, 2), sf(th * 100, 2))))

# MC27 中：眼球長度
v, t = 1530, 31.0e-6
L_ = v * t / 2
Q.append(mcn(2,
    r'眼科醫生用超聲波量度眼球的長度。探測器貼在眼前，發出的脈衝在 31.0 $\mu$s 後收到由眼球後方視網膜反射的回聲。超聲波在眼球內的平均速率為 1530 m s$^{-1}$。眼球的長度約為多少？',
    r'An eye doctor uses ultrasound to measure the length of an eyeball. With the probe placed at the front of the eye, the echo from the retina at the back of the eyeball is received 31.0 $\mu$s after the pulse is sent. The average speed of ultrasound in the eyeball is 1530 m s$^{-1}$. What is the length of the eyeball?',
    (L_ * 1e3, 3), [(L_ * 1e3 / 2, 3), (L_ * 2e3, 3), (V * t / 2 * 1e3, 3)], 'mm',
    r'$L=\dfrac{1530\times31.0\times10^{-6}}{2}=%s$ m $=%s$ mm。47.4 mm 忘記來回；11.9 mm 多除了一次 2；5.27 mm 誤用空氣中的聲速 340 m s$^{-1}$（探測器貼着眼睛，超聲波在眼球內傳播）。' % (sf(L_, 3), sf(L_ * 1e3, 3)),
    r'$L=\dfrac{1530\times31.0\times10^{-6}}{2}=%s$ m $=%s$ mm. 47.4 mm forgets the return trip; 11.9 mm divides by 2 twice; 5.27 mm wrongly uses the speed of sound in air, 340 m s$^{-1}$ (the probe touches the eye, so the ultrasound travels in the eyeball).' % (sf(L_, 3), sf(L_ * 1e3, 3))))

# MC28 中：d–t 線圖斜率
Q.append(mc(2,
    r'學生用回聲法在不同距離 $d$（學生與牆的距離）量度由拍手至聽到回聲的時間 $t$，然後以 $d$ 為縱軸、$t$ 為橫軸作圖，得出一條通過原點的直線。若空氣中的聲速為 $v$，直線的斜率等於',
    r'Using the echo method, a student measures the time $t$ between a clap and its echo at different distances $d$ from a wall. He plots $d$ (vertical axis) against $t$ (horizontal axis) and obtains a straight line through the origin. If the speed of sound in air is $v$, the slope of the line equals',
    r'$\dfrac{v}{2}$', [r'$v$', r'$2v$', r'$\dfrac{2}{v}$'], 'D',
    r'$2d=vt$，所以 $d=\dfrac{v}{2}t$，斜率 $=\dfrac{v}{2}$。$v$ 是忘記來回；$\dfrac{2}{v}$ 是 $t$–$d$ 線圖（$t$ 為縱軸）的斜率。',
    r'$2d=vt$, so $d=\dfrac{v}{2}t$ and the slope $=\dfrac{v}{2}$. $v$ forgets the return trip; $\dfrac{2}{v}$ is the slope of a $t$–$d$ graph (with $t$ on the vertical axis).'))

# MC29 中：較熱的日子，t–d 線圖的斜率
Q.append(mc(2,
    r'學生用回聲法在不同距離 $d$ 量度由拍手至聽到回聲的時間 $t$，然後以 $t$ 為縱軸、$d$ 為橫軸作圖，得出一條通過原點的直線。若在一個較熱的日子（聲速較大）重做實驗，新的直線與原來的比較會怎樣？',
    r'Using the echo method, a student measures the time $t$ between a clap and its echo at different distances $d$, and plots $t$ (vertical axis) against $d$ (horizontal axis). The graph is a straight line through the origin. If the experiment is repeated on a hotter day (greater speed of sound), how does the new line compare with the original one?',
    ('較平（斜率較小）', 'It is less steep (smaller slope).'),
    [('較陡（斜率較大）', 'It is steeper (larger slope).'), ('斜率不變', 'Its slope is unchanged.'),
     ('斜率不變，但不再通過原點', 'Its slope is unchanged but it no longer passes through the origin.')], 'C',
    r'$t=\dfrac{2}{v}d$，斜率 $=\dfrac{2}{v}$。聲速較大，斜率較小，直線較平；$d=0$ 時 $t=0$，仍然通過原點。',
    r'$t=\dfrac{2}{v}d$, so the slope is $\dfrac{2}{v}$. A greater speed gives a smaller slope, so the line is less steep; $t=0$ when $d=0$, so it still passes through the origin.'))

# MC30 中：鋁板厚度
v, t = 6400, 5.0e-6
th = v * t / 2
Q.append(mcn(2,
    r'工程師把超聲波探頭貼在一塊鋁板的表面，探頭發出的脈衝在 5.0 $\mu$s 後收到由鋁板另一面反射的回聲。超聲波在鋁中的速率為 6400 m s$^{-1}$。鋁板的厚度是多少？',
    r'An engineer places an ultrasonic probe on the surface of an aluminium plate. The echo from the opposite face of the plate is received 5.0 $\mu$s after the pulse is sent. The speed of ultrasound in aluminium is 6400 m s$^{-1}$. What is the thickness of the plate?',
    (th * 1e3, 2), [(th * 2e3, 2), (th * 0.5e3, 2), (th * 1e4, 2)], 'mm',
    r'$d=\dfrac{6400\times5.0\times10^{-6}}{2}=0.016$ m $=%s$ mm。32 mm 忘記來回；8.0 mm 多除了一次 2；160 mm 是單位換算錯誤。' % sf(th * 1e3, 2),
    r'$d=\dfrac{6400\times5.0\times10^{-6}}{2}=0.016$ m $=%s$ mm. 32 mm forgets the return trip; 8.0 mm divides by 2 twice; 160 mm is a unit slip.' % sf(th * 1e3, 2)))

# MC31 中：示波器上的探魚器訊號
tb, v = 4e-3, 1500
xf, xb = 3.0, 8.5
x0 = 0.5
tf = (xf - x0) * tb
dfish = v * tf / 2
Q.append(mcn(2,
    r'一艘漁船的探魚器垂直向下發出超聲波脈衝。示波器屏幕上顯示發出的脈衝 P、由魚群反射的回聲 Q 及由海床反射的回聲 R，如下圖所示（時基 4 ms／格）。海水中的聲速為 1500 m s$^{-1}$。魚群在探魚器下面多深？',
    r'The fish finder of a fishing boat sends ultrasonic pulses vertically downwards. The CRO screen below shows the emitted pulse P, the echo Q from a shoal of fish and the echo R from the sea bed (time base 4 ms/div). The speed of sound in sea water is 1500 m s$^{-1}$. How deep is the shoal of fish below the fish finder?',
    (dfish, 2), [(v * tf, 2), (v * (xb - x0) * tb / 2, 2), (v * (xb - xf) * tb / 2, 3)], 'm',
    r'P 至 Q 相隔 2.5 格：$t=2.5\times4=10$ ms，深度 $=\dfrac{1500\times0.010}{2}=%s$ m。15 m 忘記除以 2；24 m 是海床的深度；16.5 m 是魚群至海床的距離。' % sf(dfish, 2),
    r'P to Q is 2.5 div: $t=2.5\times4=10$ ms, depth $=\dfrac{1500\times0.010}{2}=%s$ m. 15 m forgets to divide by 2; 24 m is the depth of the sea bed; 16.5 m is the distance from the fish to the sea bed.' % sf(dfish, 2),
    **figs(cro, [(x0, 2.2, 'P'), (xf, 1.0, 'Q'), (xb, 1.6, 'R')], '4 ms')))

# MC32 中：為何站遠一點
Q.append(mc(2,
    r'學生用一下拍手及秒錶量度回聲的時間來求聲速。老師建議學生站在離牆較遠的位置。這主要是因為',
    r'A student uses a single clap and a stopwatch to time the echo in order to find the speed of sound. The teacher suggests standing farther from the wall. This is mainly because',
    ('量得的時間較長，人的反應時間所引起的誤差相對較小。', 'the time measured is longer, so the error due to human reaction time is relatively smaller.'),
    [('距離較遠，聲音傳播得較快。', 'sound travels faster over a longer distance.'),
     ('距離較遠，回聲會較響。', 'the echo is louder when the distance is longer.'),
     ('距離較遠，聲音的頻率會改變，較易分辨回聲。', 'the frequency of the sound changes over a longer distance, so the echo is easier to recognise.')], 'A',
    r'反應時間約 0.1–0.2 s，與量得的時間比較，時間越長，反應時間引起的誤差所佔的比例越小。聲速與距離無關；距離較遠回聲反而較弱；反射不會改變頻率。',
    r'The reaction time is about 0.1–0.2 s. The longer the time measured, the smaller the fraction of it that comes from the reaction-time error. The speed does not depend on distance; the echo is actually softer when farther away; reflection does not change the frequency.'))

# MC33 中：選擇反射面
Q.append(mc(2,
    r'學生在操場用回聲法量度聲速。下列哪些做法可以令回聲較清楚、較易量度？\\(1) 選用一幅又大又平的硬牆。\\(2) 選擇附近沒有其他建築物或大型物件的位置。\\(3) 盡量站近牆，使距離少於 5 m。',
    r'Students measure the speed of sound by the echo method in the playground. Which of the following make the echo clearer and easier to time?\\(1) Choose a large, flat and hard wall.\\(2) Choose a place with no other buildings or large objects nearby.\\(3) Stand as close to the wall as possible, at less than 5 m.',
    st('12'), [st('1'), st('13'), st('123')], 'B',
    r'(1) 正確：大而平的硬牆反射較強。(2) 正確：避免收到由其他物體反射的回聲而混淆。(3) 錯誤：距離少於約 17 m 時，回聲與原來的聲音相隔少於 0.1 s，人耳無法分辨，亦難以計時。',
    r'(1) Correct: a large, flat, hard wall reflects strongly. (2) Correct: it avoids confusion with echoes from other objects. (3) Wrong: at less than about 17 m the echo returns within 0.1 s of the original sound, so the ear cannot separate them and timing is impossible.'))

# MC34 中：兩個咪高峰的安排
Q.append(mc(2,
    r'學生用兩個咪高峰 A、B 及電子計時器量度聲速：聲音到達 A 時計時器開始計時，到達 B 時停止計時。下列哪些正確？\\(1) 聲速等於 AB 的距離除以計時器的讀數，不用乘或除以 2。\\(2) 聲源要放在 A、B 的連線上，並在 A 的外側。\\(3) 聲源要放在 A 與 B 之間的中點。',
    r'A student measures the speed of sound with two microphones A and B and an electronic timer: the timer starts when the sound reaches A and stops when it reaches B. Which of the following are correct?\\(1) The speed of sound equals the distance AB divided by the timer reading, with no factor of 2.\\(2) The source should be on the line through A and B, beyond A.\\(3) The source should be at the midpoint between A and B.',
    st('12'), [st('1'), st('2'), st('13')], 'D',
    r'(1) 正確：計時器量得的是聲音由 A 單程傳到 B 的時間，不是回聲，所以 $v=\dfrac{AB}{t}$。(2) 正確：這樣聲音由 A 到 B 走的距離正好等於 AB。(3) 錯誤：在中點時聲音同時到達 A、B，計時器讀數約為零。',
    r'(1) Correct: the timer measures the one-way time for the sound to go from A to B; this is not an echo, so $v=\dfrac{AB}{t}$. (2) Correct: then the sound travels exactly the distance AB from A to B. (3) Wrong: at the midpoint the sound reaches A and B at the same time and the timer reads about zero.'))

# MC35 中：燈塔的無線電訊號及霧號
t = 4.0
d = V * t
Q.append(mcn(2,
    r'霧天時，一座燈塔同時發出無線電訊號及霧號聲。附近一艘船收到無線電訊號後 4.0 s 才聽到霧號聲。空氣中的聲速為 340 m s$^{-1}$，無線電波以光速傳播。船與燈塔相距多遠？',
    r'On a foggy day, a lighthouse sends out a radio signal and a foghorn sound at the same time. A nearby ship hears the foghorn 4.0 s after receiving the radio signal. The speed of sound in air is 340 m s$^{-1}$ and radio waves travel at the speed of light. How far is the ship from the lighthouse?',
    (d, 3), [(d / 2, 3), (2 * d, 3), (V / t, 2)], 'm',
    r'無線電波的傳播時間可略去不計，聲音直接由燈塔傳到船：$d=340\times4.0=%s$ m。680 m 誤當回聲除以 2；2720 m 乘了 2；85 m 誤用 $v\div t$。' % sf(d, 3),
    r'The travel time of the radio waves is negligible, and the sound travels directly from the lighthouse to the ship: $d=340\times4.0=%s$ m. 680 m wrongly halves it as for an echo; 2720 m doubles it; 85 m uses $v\div t$.' % sf(d, 3)))

# MC36 難：飛向牆的蝙蝠
u, t = 5.0, 0.10
d = (V + u) * t / 2
Q.append(mcn(3,
    r'一隻蝙蝠以 5.0 m s$^{-1}$ 的速率直飛向一幅牆，在某一刻發出一個超聲波脈衝，0.10 s 後收到由牆反射的回聲。空氣中的聲速為 340 m s$^{-1}$。發出脈衝時，蝙蝠與牆相距多遠？',
    r'A bat flies straight towards a wall at 5.0 m s$^{-1}$. At a certain instant it emits an ultrasonic pulse and receives the echo from the wall 0.10 s later. The speed of sound in air is 340 m s$^{-1}$. How far was the bat from the wall when it emitted the pulse?',
    (d, 3), [(V * t / 2, 3), ((V - u) * t / 2, 3), ((V + u) * t, 3)], 'm',
    r'在 0.10 s 內，聲音走的距離與蝙蝠飛過的距離之和等於 $2d$：$2d=(340+5.0)(0.10)$，$d=%s$ m。17.0 m 沒有考慮蝙蝠移動；16.8 m 誤把兩者相減；34.5 m 忘記除以 2。' % sf(d, 3),
    r'In 0.10 s, the distance travelled by the sound plus that flown by the bat equals $2d$: $2d=(340+5.0)(0.10)$, $d=%s$ m. 17.0 m ignores the motion of the bat; 16.8 m subtracts instead of adding; 34.5 m forgets to divide by 2.' % sf(d, 3)))

# MC37 中：反應時間抵消
Q.append(mc(2,
    r'學生 A 在空曠的地方開發令槍。學生 B 站在遠處，看見槍口冒煙時開動秒錶，聽到槍聲時停止秒錶，再由 A、B 的距離計算聲速。假設 B 開動及停止秒錶時的反應時間相同，與真正的聲速比較，計得的聲速會',
    r'In an open area, student A fires a starting pistol. Student B, standing far away, starts a stopwatch on seeing the smoke and stops it on hearing the bang, and calculates the speed of sound from the distance between A and B. Assume B has the same reaction time when starting and stopping the stopwatch. Compared with the true speed of sound, the calculated speed is',
    ('相同', 'the same'), [('較大', 'larger'), ('較小', 'smaller'), ('較大或較小，視乎反應時間的長短', 'larger or smaller, depending on the length of the reaction time')], 'B',
    r'開動及停止秒錶都延遲了相同的反應時間，兩個延遲互相抵消，量得的時間間隔等於聲音傳播的時間，所以計得的聲速不受影響。',
    r'Both the start and the stop are delayed by the same reaction time, so the two delays cancel. The time interval measured equals the travel time of the sound, so the calculated speed is not affected.'))

# MC38 難：聲納預設聲速與實際不同
vs, va, dr = 1500, 1450, 300
t = 2 * dr / vs
da = va * t / 2
Q.append(mcn(3,
    r'一部深度計假設海水中的聲速為 1500 m s$^{-1}$，由回聲時間計算水深，在某處顯示「300 m」。但該處海水較冷，聲速實際只有 1450 m s$^{-1}$。該處的實際水深是多少？',
    r'A depth meter assumes that the speed of sound in sea water is 1500 m s$^{-1}$ and calculates the depth from the echo time. At a certain place it displays “300 m”. However, the water there is colder and the actual speed of sound is only 1450 m s$^{-1}$. What is the actual depth there?',
    (da, 3), [(dr, 3), (dr * vs / va, 3), (da / 2, 3)], 'm',
    r'回聲時間 $t=\dfrac{2\times300}{1500}=0.400$ s；實際水深 $=\dfrac{1450\times0.400}{2}=%s$ m。300 m 是顯示的數值；310 m 把比例倒轉；145 m 多除了一次 2。' % sf(da, 3),
    r'Echo time $t=\dfrac{2\times300}{1500}=0.400$ s; actual depth $=\dfrac{1450\times0.400}{2}=%s$ m. 300 m is the displayed value; 310 m inverts the ratio; 145 m divides by 2 once too often.' % sf(da, 3)))

# MC39 難：站在拍手者與懸崖之間的同學
dA, dAB = 102, 34
dBc = dA - dAB
dt = ((dA + dBc) - dAB) / V
assert near(dt, 2 * dBc / V)
Q.append(mcn(3,
    r'學生 A 站在一面懸崖前 102 m 處拍手一下。學生 B 站在 A 與懸崖之間、離 A 34 m 處，先聽到直接傳來的拍手聲，然後聽到由懸崖反射的回聲。空氣中的聲速為 340 m s$^{-1}$。B 聽到的兩下聲音相隔多久？',
    r'Student A stands 102 m in front of a cliff and claps once. Student B stands between A and the cliff, 34 m from A. B first hears the clap directly and then the echo from the cliff. The speed of sound in air is 340 m s$^{-1}$. What is the time interval between the two sounds heard by B?',
    (dt, 2), [(dBc / V, 2), (dAB / V, 2), (dA / V, 2)], 's',
    r'直接聲：34 m；回聲：$102+68=170$ m。路程差 $=170-34=136$ m（$=2\times68$ m），$\Delta t=\dfrac{136}{340}=%s$ s。0.20 s 忘記 B 至懸崖要來回；0.10 s 是直接聲由 A 傳到 B 的時間；0.30 s 是聲音由 A 單程傳到懸崖的時間。' % sf(dt, 2),
    r'Direct sound: 34 m; echo: $102+68=170$ m. Path difference $=170-34=136$ m ($=2\times68$ m), so $\Delta t=\dfrac{136}{340}=%s$ s. 0.20 s forgets that the sound goes from B to the cliff and back; 0.10 s is the time for the direct sound from A to B; 0.30 s is the one-way time from A to the cliff.' % sf(dt, 2),
    **figs(lambda L: scene(L, people=[(0.0, 'A'), (2.2, 'B')], objs=[('cliff', 6.6, 1, 'cliff')],
                           dims=[(0.0, 6.6, -0.95, '102 m'), (0.0, 2.2, -0.4, '34 m')], x1=8.1))))

# MC40 難：聲納脈衝的發出間隔
T, v = 0.50, 1500
dmax = v * T / 2
Q.append(mcn(3,
    r'一部回聲測深儀每隔 0.50 s 向海床發出一個超聲波脈衝。為免把某個脈衝的回聲誤當作下一個脈衝的回聲，每個回聲都要在下一個脈衝發出之前收到。海水中的聲速為 1500 m s$^{-1}$。這部測深儀可以量度的最大水深是多少？',
    r'An echo sounder sends an ultrasonic pulse towards the sea bed every 0.50 s. To avoid mistaking the echo of one pulse for that of the next, each echo must be received before the next pulse is sent. The speed of sound in sea water is 1500 m s$^{-1}$. What is the maximum depth that this echo sounder can measure?',
    (dmax, 3), [(v * T, 3), (v, 3), (2 * v * T * 2, 3)], 'm',
    r'回聲時間最多 0.50 s：$d_\text{max}=\dfrac{1500\times0.50}{2}=%s$ m。750 m 忘記來回；1500 m 乘了 2 而不是除以 2；3000 m 誤用 $v\div t$。' % sf(dmax, 3),
    r'The echo time can be at most 0.50 s: $d_\text{max}=\dfrac{1500\times0.50}{2}=%s$ m. 750 m forgets the return trip; 1500 m multiplies by 2 instead of dividing; 3000 m wrongly uses $v\div t$.' % sf(dmax, 3)))

# MC41 中：數據記錄器的聲音訊號
d, ta, tb_ = 51, 0.10, 0.40
v = 2 * d / (tb_ - ta)
Q.append(mcn(2,
    r'一名學生站在大牆前 51 m 處拍手一下，身旁的咪高峰接到數據記錄器，記錄的訊號如下圖所示。由此求得的空氣中聲速是多少？',
    r'A student stands 51 m in front of a large wall and claps once. A microphone beside him is connected to a data logger, which records the signal shown below. What is the speed of sound in air found from this record?',
    (v, 3), [(d / (tb_ - ta), 3), (2 * d / tb_, 3), (2 * d / ta, 3)], 'm s$^{-1}$',
    r'兩個訊號相隔 $0.40-0.10=0.30$ s，$v=\dfrac{2\times51}{0.30}=%s$ m s$^{-1}$。170 忘記來回；255 誤用 0.40 s；1020 誤用 0.10 s。' % sf(v, 3),
    r'The two signals are $0.40-0.10=0.30$ s apart, so $v=\dfrac{2\times51}{0.30}=%s$ m s$^{-1}$. 170 forgets the return trip; 255 uses 0.40 s; 1020 uses 0.10 s.' % sf(v, 3),
    **figs(logger, [(ta, 1.8, None), (tb_, 0.9, None)], 0.5, 0.1, 12.0)))

# MC42 中：聲納裝置在水面下
h0, t, v = 5.0, 0.12, 1500
d = h0 + v * t / 2
Q.append(mcn(2,
    r'一艘船的聲納裝置裝在船底，位於海面下 5.0 m。裝置垂直向下發出脈衝，0.12 s 後收到由海床反射的回聲。海水中的聲速為 1500 m s$^{-1}$。由海面至海床的深度是多少？',
    r'The sonar unit of a ship is fixed at the bottom of the hull, 5.0 m below the sea surface. It sends a pulse vertically downwards and receives the echo from the sea bed 0.12 s later. The speed of sound in sea water is 1500 m s$^{-1}$. What is the depth from the sea surface to the sea bed?',
    (d, 2), [(v * t / 2, 2), (v * t / 2 - h0, 2), (v * t / 4, 2)], 'm',
    r'裝置至海床 $=\dfrac{1500\times0.12}{2}=90$ m；海面至海床 $=90+5.0=%s$ m。90 m 漏加 5.0 m；85 m 誤把 5.0 m 減去；45 m 多除了一次 2。' % sf(d, 2),
    r'Unit to sea bed $=\dfrac{1500\times0.12}{2}=90$ m; sea surface to sea bed $=90+5.0=%s$ m. 90 m leaves out the 5.0 m; 85 m subtracts the 5.0 m instead; 45 m divides by 2 twice.' % sf(d, 2)))

# MC43 中：水缸模型量度水中聲速
d, t = 0.45, 0.60e-3
v = 2 * d / t
Q.append(mcn(2,
    r'一個超聲波發射兼接收器放在水缸底部，向上發出脈衝。缸內水深 0.45 m，脈衝被水面反射，發出後 0.60 ms 收到回聲。由此求得的水中聲速是多少？',
    r'An ultrasonic transmitter-receiver is placed at the bottom of a water tank and sends pulses upwards. The water is 0.45 m deep. A pulse is reflected by the water surface and the echo is received 0.60 ms after it is sent. What is the speed of sound in water found?',
    (v, 3), [(d / t, 3), (4 * d / t, 3), (2 * d / 0.60, 2)], 'm s$^{-1}$',
    r'$v=\dfrac{2\times0.45}{0.60\times10^{-3}}=%s$ m s$^{-1}$。750 忘記來回；3000 乘多了一次 2；1.5 沒有把 ms 換成 s。' % sf(v, 3),
    r'$v=\dfrac{2\times0.45}{0.60\times10^{-3}}=%s$ m s$^{-1}$. 750 forgets the return trip; 3000 multiplies by 2 once too often; 1.5 does not convert ms into s.' % sf(v, 3)))

# MC44 中：示波器上的聲納脈衝判斷
Q.append(mc(2,
    r'測量船的聲納把發出的脈衝及海床的回聲顯示在示波器上。下列哪些敘述正確？\\(1) 回聲脈衝的高度比發出的脈衝矮，因為聲波在傳播及反射時損失了能量。\\(2) 回聲的頻率與發出的超聲波相同。\\(3) 若海床較深，回聲脈衝在屏幕上離發出的脈衝較遠（時基不變）。',
    r'The sonar of a survey ship displays the emitted pulse and the echo from the sea bed on a CRO. Which of the following statements are correct?\\(1) The echo pulse is shorter than the emitted pulse because the sound loses energy as it travels and is reflected.\\(2) The echo has the same frequency as the emitted ultrasound.\\(3) If the sea bed is deeper, the echo pulse appears farther from the emitted pulse on the screen (time base unchanged).',
    st('123'), [st('12'), st('13'), st('23')], 'D',
    r'(1) 正確：聲波散開並被部分吸收，回聲較弱。(2) 正確：反射不改變頻率。(3) 正確：海床較深，回聲時間較長，在屏幕上相隔較多格。',
    r'(1) Correct: the sound spreads out and is partly absorbed, so the echo is weaker. (2) Correct: reflection does not change the frequency. (3) Correct: a deeper sea bed gives a longer echo time, so more divisions apart on the screen.'))

# MC45 難：兩懸崖之間的多次回聲
dX, dY = 170, 255
W = dX + dY
heard = sorted({2 * dX / V, 2 * dY / V, 2 * W / V, (2 * W + 2 * dX) / V, (2 * W + 2 * dY) / V, 4 * W / V})
assert near(heard[0], 1.0) and near(heard[1], 1.5) and near(heard[2], 2.5) and near(heard[3], 3.5) and near(heard[4], 4.0)
Q.append(mc(3,
    r'一名遠足人士站在兩面互相平行的垂直峭壁 X 和 Y 之間，與 X 相距 170 m，與 Y 相距 255 m。他開了一槍，其後聽到一連串回聲（包括被峭壁多次反射的較弱回聲）。空氣中的聲速為 340 m s$^{-1}$。在開槍後下列哪一個時間，他<b>不會</b>聽到回聲？',
    r'A hiker stands between two parallel vertical cliffs X and Y, 170 m from X and 255 m from Y. He fires a gun and then hears a series of echoes (including fainter ones reflected several times by the cliffs). The speed of sound in air is 340 m s$^{-1}$. At which of the following times after the shot will he <b>not</b> hear an echo?',
    '4.5 s', ['1.5 s', '2.5 s', '3.5 s'], 'D',
    r'X 的回聲：$\dfrac{340}{340}=1.0$ s；Y 的回聲：$\dfrac{510}{340}=1.5$ s；X 的回聲越過他到 Y 再返回（或相反）：路程 $2(170+255)=850$ m，2.5 s；再被 X 或 Y 反射一次：$\dfrac{850+340}{340}=3.5$ s、$\dfrac{850+510}{340}=4.0$ s，之後是 5.0 s……所以 4.5 s 不會聽到回聲。',
    r'Echo from X: $\dfrac{340}{340}=1.0$ s; from Y: $\dfrac{510}{340}=1.5$ s; the echo from X passing him to Y and back (or the reverse): path $2(170+255)=850$ m, 2.5 s; one more reflection at X or Y: $\dfrac{850+340}{340}=3.5$ s and $\dfrac{850+510}{340}=4.0$ s, then 5.0 s, and so on. So no echo arrives at 4.5 s.',
    **figs(lambda L: scene(L, people=[(3.0, None)], objs=[('cliff', 0.0, -1, 'X'), ('cliff', 7.5, 1, 'Y')],
                           dims=[(0.0, 3.0, -0.45, '170 m'), (3.0, 7.5, -0.45, '255 m')], x0=-1.4, x1=9.0))))

# MC46 難：投石入井
g, T = 9.81, 3.0
# 解 sqrt(2d/g) + d/V = T
lo, hi = 0.0, 100.0
for _ in range(200):
    mid = (lo + hi) / 2
    if math.sqrt(2 * mid / g) + mid / V > T:
        hi = mid
    else:
        lo = mid
dw = lo
d0 = 0.5 * g * T ** 2
Q.append(mcn(3,
    r'一名學生把一塊石頭由井口靜止釋放，3.0 s 後聽到石頭落水的聲音。空氣中的聲速為 340 m s$^{-1}$，$g=9.81$ m s$^{-2}$，空氣阻力可略去不計。井口與水面的距離最接近下列哪一個數值？',
    r'A student releases a stone from rest at the top of a well and hears it hit the water 3.0 s later. The speed of sound in air is 340 m s$^{-1}$, $g=9.81$ m s$^{-2}$ and air resistance is negligible. Which of the following is closest to the distance from the top of the well to the water surface?',
    (dw, 3), [(d0, 3), (2 * d0, 3), (V * T / 2, 3)], 'm',
    r'總時間 = 落下時間 + 聲音上傳時間：$\sqrt{\dfrac{2d}{9.81}}+\dfrac{d}{340}=3.0$，解得 $d\approx%s$ m。44.1 m 沒有扣除聲音傳播的時間；88.3 m 漏了 $\frac12$；510 m 誤當回聲計算。' % sf(dw, 3),
    r'Total time = falling time + time for the sound to come up: $\sqrt{\dfrac{2d}{9.81}}+\dfrac{d}{340}=3.0$, giving $d\approx%s$ m. 44.1 m ignores the travel time of the sound; 88.3 m leaves out the $\frac12$; 510 m treats it as an echo.' % sf(dw, 3)))

# MC47 易：蝙蝠收到兩隻昆蟲的回聲
t1, t2 = 0.010, 0.016
dd = V * (t2 - t1) / 2
Q.append(mcn(1,
    r'一隻蝙蝠發出一個超聲波脈衝，在 0.010 s 及 0.016 s 後分別收到由前方同一直線上兩隻昆蟲反射的回聲。空氣中的聲速為 340 m s$^{-1}$。假設蝙蝠及昆蟲都不動，兩隻昆蟲相距多遠？',
    r'A bat emits an ultrasonic pulse and receives echoes from two insects, in the same straight line ahead of it, 0.010 s and 0.016 s later. The speed of sound in air is 340 m s$^{-1}$. Assuming the bat and the insects are stationary, how far apart are the two insects?',
    (dd, 3), [(2 * dd, 3), (dd / 2, 2), (V * t1 / 2, 3)], 'm',
    r'相差 $=\dfrac{340\times(0.016-0.010)}{2}=%s$ m。2.04 m 忘記除以 2；0.51 m 多除了一次 2；1.70 m 是第一隻昆蟲與蝙蝠的距離。' % sf(dd, 3),
    r'Separation $=\dfrac{340\times(0.016-0.010)}{2}=%s$ m. 2.04 m forgets to divide by 2; 0.51 m divides by 2 twice; 1.70 m is the distance of the first insect from the bat.' % sf(dd, 3)))

# MC48 中：最深的位置
ts = {'P': 0.24, 'Q': 0.40, 'R': 0.32, 'S': 0.18}
v = 1500
dQ = v * ts['Q'] / 2
dS = v * ts['S'] / 2
Q.append(mc(2,
    r'一艘測量船在 P、Q、R、S 四個位置用聲納量度海深，收到海床回聲所需的時間分別為 0.24 s、0.40 s、0.32 s 及 0.18 s。海水中的聲速為 1500 m s$^{-1}$。哪一個位置的海最深？該處深多少？',
    r'A survey ship measures the depth of the sea with sonar at four positions P, Q, R and S. The times taken to receive the echoes from the sea bed are 0.24 s, 0.40 s, 0.32 s and 0.18 s respectively. The speed of sound in sea water is 1500 m s$^{-1}$. At which position is the sea deepest, and how deep is it there?',
    ('Q，%s m' % sf(dQ, 3), 'Q, %s m' % sf(dQ, 3)),
    [('Q，%s m' % sf(2 * dQ, 3), 'Q, %s m' % sf(2 * dQ, 3)), ('S，%s m' % sf(dS, 3), 'S, %s m' % sf(dS, 3)),
     ('S，%s m' % sf(2 * dS, 3), 'S, %s m' % sf(2 * dS, 3))], 'A',
    r'回聲時間越長，海越深，所以 Q 最深：$d=\dfrac{1500\times0.40}{2}=%s$ m。600 m 忘記除以 2；S 的回聲時間最短，是最淺的位置。' % sf(dQ, 3),
    r'The longer the echo time, the deeper the sea, so Q is the deepest: $d=\dfrac{1500\times0.40}{2}=%s$ m. 600 m forgets to divide by 2; S has the shortest echo time and is the shallowest.' % sf(dQ, 3)))

# MC49 中：較熱的日子
v, t = 346, 0.45
d = v * t / 2
Q.append(mcn(2,
    r'在一個炎熱的下午，空氣中的聲速為 346 m s$^{-1}$。一名學生在大廈前拍手一下，0.45 s 後聽到回聲。學生與大廈相距多遠？',
    r'On a hot afternoon, the speed of sound in air is 346 m s$^{-1}$. A student claps once in front of a building and hears the echo 0.45 s later. How far is the student from the building?',
    (d, 3), [(V * t / 2, 3), (v * t, 3), (d / 2, 3)], 'm',
    r'$d=\dfrac{346\times0.45}{2}=%s$ m。76.5 m 用了 340 m s$^{-1}$ 而不是題中的聲速；156 m 忘記除以 2；38.9 m 多除了一次 2。' % sf(d, 3),
    r'$d=\dfrac{346\times0.45}{2}=%s$ m. 76.5 m uses 340 m s$^{-1}$ instead of the given speed; 156 m forgets to divide by 2; 38.9 m divides by 2 twice.' % sf(d, 3)))

# MC50 難：駛向懸崖的船，聽到回聲時的距離
u, t = 12, 2.5
d0 = (V + u) * t / 2
d1 = d0 - u * t
Q.append(mcn(3,
    r'一艘船以 12 m s$^{-1}$ 的穩定速率駛向一面垂直的懸崖。船鳴笛一下，2.5 s 後船上的人聽到回聲。空氣中的聲速為 340 m s$^{-1}$。船上的人<b>聽到回聲時</b>，船與懸崖相距多遠？',
    r'A boat moves towards a vertical cliff at a steady speed of 12 m s$^{-1}$. It sounds its horn once and the people on board hear the echo 2.5 s later. The speed of sound in air is 340 m s$^{-1}$. How far is the boat from the cliff <b>when the echo is heard</b>?',
    (d1, 3), [(V * t / 2, 3), (d0, 3), (d0 + u * t / 2, 3)], 'm',
    r'鳴笛時：$2d_0=(340+12)(2.5)$，$d_0=%s$ m；2.5 s 內船前進 30 m，聽到回聲時相距 $%s-30=%s$ m。425 m 沒有考慮船移動；%s m 是鳴笛時的距離；%s m 把船前進的距離加錯了方向。' % (sf(d0, 3), sf(d0, 3), sf(d1, 3), sf(d0, 3), sf(d0 + u * t / 2, 3)),
    r'When the horn sounds: $2d_0=(340+12)(2.5)$, $d_0=%s$ m. In 2.5 s the boat moves 30 m closer, so the distance is $%s-30=%s$ m when the echo is heard. 425 m ignores the motion of the boat; %s m is the distance when the horn sounds; %s m adds the boat’s displacement in the wrong direction.' % (sf(d0, 3), sf(d0, 3), sf(d1, 3), sf(d0, 3), sf(d0 + u * t / 2, 3))))

# =====================================================================
# SQ
# =====================================================================
LAB['zh']['rock'] = '石壁'
LAB['en']['rock'] = 'rock face'
LAB['zh']['mount'] = '山壁'
LAB['en']['mount'] = 'mountain face'


def robot_fig(L, dlab):
    t = LAB[L]
    b = PIC + r'\draw[thick] (-0.4,0) -- (6.6,0);'
    b += robot(0.6, t['robot']) + obj('wall', 6.0, 1, t['wall'], h=2.0)
    b += ray(1.32, 0.36, 5.95, 0.36) + ray(5.95, 0.14, 1.32, 0.14, 'thick,dashed')
    b += dimh(1.28, 6.0, -0.45, dlab)
    return b + END


# SQ1 易：石礦場石壁
d = 187
t = 2 * d / V
Q.append(sq(1,
    r'一名學生站在石礦場內，面向一幅垂直的大石壁，與石壁相距 187 m（如圖所示，並非按比例繪畫）。他大叫一聲。空氣中的聲速為 340 m s$^{-1}$。',
    r'A student stands in a quarry facing a large vertical rock face, 187 m from it, as shown (not to scale). He shouts once. The speed of sound in air is 340 m s$^{-1}$.',
    [P(1, 2, r'解釋為何學生能聽到自己聲音的回聲。', r'Explain why the student can hear an echo of his own voice.',
       r'聲音（聲波）被石壁反射，傳回學生處 \quad 1', r'The sound (wave) is reflected by the rock face back to the student \quad 1', '1'),
     P(2, 3, r'求由大叫至聽到回聲的時間。', r'Find the time between the shout and the echo.',
       r'$t=\dfrac{2d}{v}=\dfrac{2\times187}{340}$ \quad 1M\\$=%s$ s \quad 1A' % sf(t, 2),
       r'$t=\dfrac{2d}{v}=\dfrac{2\times187}{340}$ \quad 1M\\$=%s$ s \quad 1A' % sf(t, 2), '1M+1A')],
    **figs(lambda L: scene(L, people=[(0.0, None)], objs=[('cliff', 6.0, 1, 'rock')], dims=[(0.0, 6.0, -0.45, '187 m')],
                           pulse=(0.45, 5.9, 1.3), x1=7.4))))

# SQ2 易：測量船聲納
t, v = 0.28, 1500
d = v * t / 2
Q.append(sq(1,
    r'一艘測量船用聲納量度海深（如圖所示，並非按比例繪畫）。船底的聲納裝置垂直向下發出一個超聲波脈衝，0.28 s 後收到由海床反射的回聲。海水中的聲速為 1500 m s$^{-1}$。',
    r'A survey ship measures the depth of the sea with sonar, as shown (not to scale). The sonar unit at the bottom of the ship sends an ultrasonic pulse vertically downwards and receives the echo from the sea bed 0.28 s later. The speed of sound in sea water is 1500 m s$^{-1}$.',
    [P(1, 2, r'超聲波與可聽聲有甚麼分別？', r'How does ultrasound differ from audible sound?',
       r'超聲波的頻率高於 20 kHz（高於人耳的可聽範圍）\quad 1', r'Ultrasound has a frequency above 20 kHz (above the audible range of the human ear) \quad 1', '1'),
     P(2, 3, r'求聲納裝置下面海床的深度 $d$。', r'Find the depth $d$ of the sea bed below the sonar unit.',
       r'$d=\dfrac{vt}{2}=\dfrac{1500\times0.28}{2}$ \quad 1M\\$=%s$ m \quad 1A' % sf(d, 2),
       r'$d=\dfrac{vt}{2}=\dfrac{1500\times0.28}{2}$ \quad 1M\\$=%s$ m \quad 1A' % sf(d, 2), '1M+1A'),
     P(1, 1, r'船其後駛到海床較淺的地方。回聲所需的時間會怎樣改變？', r'The ship later moves to a place where the sea bed is shallower. How does the time taken for the echo change?',
       r'時間較短 \quad 1', r'The time is shorter \quad 1', '1')],
    **figs(ship_sea, '$d$')))

# SQ3 中：同步拍擊法
d, N, T = 90.0, 30, 16.2
t = T / N
v = 2 * d / t
Q.append(sq(2,
    r'兩名學生在學校操場上用回聲法量度空氣中的聲速。操場一旁有一幅又大又平的垂直牆壁。他們有兩塊木塊（互相敲擊以發出短促的聲音）、一個秒錶及一把長卷尺。',
    r'Two students measure the speed of sound in air by the echo method in the school playground. There is a large, flat vertical wall at one side of the playground. They have two wooden blocks (knocked together to make short sounds), a stopwatch and a long measuring tape.',
    [P(3, 5, r'描述他們應如何進行實驗，以準確量度聲音來回牆壁一次所需的時間 $t$，並寫出如何計算聲速 $v$。',
       r'Describe how they should carry out the experiment to measure accurately the time $t$ for sound to travel to the wall and back, and state how the speed of sound $v$ is calculated.',
       r'用卷尺量度學生與牆之間的距離 $d$（例如約 90 m）\quad 1\\一人連續敲擊木塊，調節快慢，直至每一下敲擊聲都與上一下敲擊聲的回聲同時出現 \quad 1\\另一人用秒錶量度 $N$ 個（例如 30 個）間隔的總時間，$t=\dfrac{\text{總時間}}{N}$，$v=\dfrac{2d}{t}$ \quad 1',
       r'Measure the distance $d$ between the students and the wall with the tape (e.g. about 90 m) \quad 1\\One student knocks the blocks repeatedly and adjusts the rate until each knock coincides with the echo of the previous knock \quad 1\\The other times $N$ intervals (e.g. 30) with the stopwatch; $t=\dfrac{\text{total time}}{N}$ and $v=\dfrac{2d}{t}$ \quad 1', '1+1+1'),
     P(2, 3, r'他們站在牆前 90.0 m 處，量得 30 個間隔共歷時 16.2 s。求空氣中的聲速。',
       r'Standing 90.0 m from the wall, they find that 30 intervals take 16.2 s. Find the speed of sound in air.',
       r'$t=\dfrac{16.2}{30}=%s$ s \quad 1M\\$v=\dfrac{2\times90.0}{%s}=%s$ m s$^{-1}$ \quad 1A' % (sf(t, 3), sf(t, 3), sf(v, 3)),
       r'$t=\dfrac{16.2}{30}=%s$ s \quad 1M\\$v=\dfrac{2\times90.0}{%s}=%s$ m s$^{-1}$ \quad 1A' % (sf(t, 3), sf(t, 3), sf(v, 3)), '1M+1A'),
     P(1, 2, r'解釋為何量度 30 個間隔的總時間，比只量度一個間隔好。', r'Explain why timing 30 intervals is better than timing just one interval.',
       r'按秒錶的反應時間誤差分攤到 30 個間隔，所以每個間隔的相對誤差較小 \quad 1',
       r'The reaction-time error in operating the stopwatch is shared among 30 intervals, so the fractional error in each interval is smaller \quad 1', '1')]))

# SQ4 中：兩個咪高峰 + 雙線示波器
dAB, tb = 1.36, 1e-3
xA, xB = 1.0, 5.0
t = (xB - xA) * tb
v = dAB / t
x2 = xA + 2 * dAB / V / tb
Q.append(sq(2,
    r'圖中的兩個咪高峰 A 和 B 相距 1.36 m，與聲源 S 在同一直線上，並分別接到雙線示波器的兩個輸入。S 發出一下短促的聲音。',
    r'In the figure, two microphones A and B, 1.36 m apart, are in a straight line with a sound source S and are connected to the two inputs of a double-beam CRO. S produces a short sound.',
    [P(1, 2, r'下圖顯示示波器屏幕上 A、B 收到的訊號，時基為 1 ms／格。求聲音由 A 傳到 B 所需的時間。',
       r'The figure below shows the signals from A and B on the CRO screen. The time base is 1 ms/div. Find the time taken for the sound to travel from A to B.',
       r'相隔 4.0 格：$t=4.0\times1=%s$ ms \quad 1A' % sf(t * 1e3, 2), r'They are 4.0 div apart: $t=4.0\times1=%s$ ms \quad 1A' % sf(t * 1e3, 2), '1A',
       **pfigs(cro, [(xA, 2.0, 'A'), (xB, 1.4, 'B')], '1 ms')),
     P(2, 3, r'求空氣中的聲速。', r'Find the speed of sound in air.',
       r'$v=\dfrac{1.36}{4.0\times10^{-3}}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % sf(v, 3),
       r'$v=\dfrac{1.36}{4.0\times10^{-3}}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % sf(v, 3), '1M+1A'),
     P(1, 2, r'解釋為何 S 必須放在 A、B 的連線上，而且在 A 的外側。', r'Explain why S must be on the line through A and B, beyond A.',
       r'這樣聲音到達 A 之後，再走的距離正好等於 AB（1.36 m）\quad 1', r'Then, after reaching A, the sound travels a further distance exactly equal to AB (1.36 m) \quad 1', '1'),
     P(1, 2, r'把 B 移到離 A 2.72 m 處，其他不變。B 的訊號會出現在屏幕上第幾格的位置（以屏幕左邊為 0 格）？',
       r'B is moved to 2.72 m from A, with everything else unchanged. At which division on the screen (counting from 0 at the left edge) will the signal of B appear?',
       r'時間加倍為 8.0 ms，即 A 訊號後 8.0 格，在第 %s 格 \quad 1' % sf(x2, 2),
       r'The time doubles to 8.0 ms, i.e. 8.0 div after the signal of A, at division %s \quad 1' % sf(x2, 2), '1')],
    **figs(mics, '1.36 m')))

# SQ5 中：數據表
ds = [40.0, 60.0, 80.0, 100.0]
ts = [0.24, 0.35, 0.47, 0.59]
vs = [2 * a / b for a, b in zip(ds, ts)]
vbar = sum(float(sf(x, 3)) for x in vs) / 4
Q.append(sq(2,
    r'一名學生在大牆前不同距離 $d$ 處拍手，用身旁連接數據記錄器的咪高峰量度由拍手至收到回聲的時間 $t$，結果如下表所示。',
    r'A student claps at different distances $d$ from a large wall. A microphone beside him, connected to a data logger, measures the time $t$ between the clap and the echo. The results are shown in the table.',
    [P(2, 3, r'用 $d=80.0$ m 的數據計算空氣中的聲速。', r'Use the data for $d=80.0$ m to calculate the speed of sound in air.',
       r'$v=\dfrac{2d}{t}=\dfrac{2\times80.0}{0.47}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % sf(vs[2], 3),
       r'$v=\dfrac{2d}{t}=\dfrac{2\times80.0}{0.47}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % sf(vs[2], 3), '1M+1A'),
     P(2, 3, r'計算四組數據所得聲速的平均值。', r'Calculate the mean value of the speed of sound obtained from the four sets of data.',
       r'四組數值：%s、%s、%s、%s m s$^{-1}$ \quad 1M\\平均值 $=%s$ m s$^{-1}$ \quad 1A' % (tuple(sf(x, 3) for x in vs) + (sf(vbar, 3),)),
       r'The four values: %s, %s, %s, %s m s$^{-1}$ \quad 1M\\Mean $=%s$ m s$^{-1}$ \quad 1A' % (tuple(sf(x, 3) for x in vs) + (sf(vbar, 3),)), '1M+1A'),
     P(1, 2, r'一名同學說：「在 $d=80.0$ m 時，聲音在 0.47 s 內走了 80.0 m。」指出他的錯誤。', r'A classmate says, “At $d=80.0$ m, the sound travels 80.0 m in 0.47 s.” Point out his mistake.',
       r'聲音在 0.47 s 內走到牆再返回，共走了 160 m（$2d$）\quad 1', r'In 0.47 s the sound goes to the wall and back, a total of 160 m ($2d$) \quad 1', '1')],
    **figs(table, [({'zh': '$d$ / m', 'en': '$d$ / m'}, ['40.0', '60.0', '80.0', '100.0']),
                   ({'zh': '$t$ / s', 'en': '$t$ / s'}, ['0.24', '0.35', '0.47', '0.59'])], hw=1.6, cw=1.4)))

# SQ6 中：水缸水位感應器
H, t = 2.40, 9.0e-3
gap = V * t / 2
h = H - gap
h2 = 1.50
t2 = 2 * (H - h2) / V
Q.append(sq(2,
    r'一個超聲波感應器裝在水缸頂部，垂直向下發出脈衝，並接收由水面反射的回聲。感應器與缸底相距 2.40 m（如圖所示）。空氣中的聲速為 340 m s$^{-1}$。某一刻，感應器在發出脈衝後 9.0 ms 收到回聲。',
    r'An ultrasonic sensor is fixed at the top of a water tank. It sends pulses vertically downwards and receives the echoes from the water surface. The sensor is 2.40 m above the bottom of the tank, as shown. The speed of sound in air is 340 m s$^{-1}$. At a certain moment the sensor receives the echo 9.0 ms after sending a pulse.',
    [P(2, 3, r'求感應器與水面的距離。', r'Find the distance between the sensor and the water surface.',
       r'$\dfrac{340\times9.0\times10^{-3}}{2}$ \quad 1M\\$=%s$ m \quad 1A' % sf(gap, 3),
       r'$\dfrac{340\times9.0\times10^{-3}}{2}$ \quad 1M\\$=%s$ m \quad 1A' % sf(gap, 3), '1M+1A'),
     P(1, 1, r'求缸內水的深度。', r'Find the depth of the water in the tank.',
       r'$2.40-%s=%s$ m \quad 1A' % (sf(gap, 3), sf(h, 2)), r'$2.40-%s=%s$ m \quad 1A' % (sf(gap, 3), sf(h, 2)), '1A'),
     P(2, 3, r'向缸注水，直至水深為 1.50 m。此時感應器在發出脈衝後多久收到回聲？', r'Water is added until its depth is 1.50 m. How long after sending a pulse does the sensor now receive the echo?',
       r'感應器至水面 $=2.40-1.50=0.90$ m \quad 1M\\$t=\dfrac{2\times0.90}{340}=%s$ s（%s ms）\quad 1A' % (sf(t2, 2), sf(t2 * 1e3, 2)),
       r'Sensor to surface $=2.40-1.50=0.90$ m \quad 1M\\$t=\dfrac{2\times0.90}{340}=%s$ s (%s ms) \quad 1A' % (sf(t2, 2), sf(t2 * 1e3, 2)), '1M+1A')],
    **figs(tank, '2.40 m')))

# SQ7 難：兩次鳴笛求船速
t1, T, t2 = 4.0, 35.0, 2.0
u = V * (t1 - t2) / (2 * T - (t1 - t2))
D1 = (V + u) * t1 / 2
D2 = (V + u) * t2 / 2
assert near(D1 - D2, u * T)
Q.append(sq(3,
    r'一艘船以穩定速率 $u$ 駛向一面垂直的懸崖。船第一次鳴笛時與懸崖相距 $D_1$，4.0 s 後船員聽到回聲。第一次鳴笛後 35.0 s，船第二次鳴笛，這次 2.0 s 後聽到回聲。空氣中的聲速為 340 m s$^{-1}$。',
    r'A boat moves at a steady speed $u$ towards a vertical cliff. When it sounds its horn for the first time it is $D_1$ from the cliff, and the sailors hear the echo 4.0 s later. 35.0 s after the first horn, the boat sounds its horn again, and this time the echo is heard 2.0 s later. The speed of sound in air is 340 m s$^{-1}$.',
    [P(1, 2, r'解釋為何 $2D_1=(340+u)(4.0)$。', r'Explain why $2D_1=(340+u)(4.0)$.',
       r'在 4.0 s 內，聲音走的距離（$340\times4.0$）與船走的距離（$u\times4.0$）之和等於 $2D_1$ \quad 1',
       r'In 4.0 s, the distance travelled by the sound ($340\times4.0$) plus that travelled by the boat ($u\times4.0$) equals $2D_1$ \quad 1', '1'),
     P(1, 2, r'寫出第二次鳴笛時船與懸崖的距離 $D_2$ 所滿足的類似關係，並以 $D_1$ 及 $u$ 表示 $D_2$。', r'Write down a similar relation for the distance $D_2$ from the cliff at the second horn, and express $D_2$ in terms of $D_1$ and $u$.',
       r'$2D_2=(340+u)(2.0)$，而 $D_2=D_1-35.0u$ \quad 1', r'$2D_2=(340+u)(2.0)$, and $D_2=D_1-35.0u$ \quad 1', '1'),
     P(2, 4, r'求船速 $u$。', r'Find the speed $u$ of the boat.',
       r'相減：$2(35.0u)=(340+u)(4.0-2.0)$ \quad 1M\\$70u=680+2u$，$u=%s$ m s$^{-1}$ \quad 1A' % sf(u, 2),
       r'Subtracting: $2(35.0u)=(340+u)(4.0-2.0)$ \quad 1M\\$70u=680+2u$, $u=%s$ m s$^{-1}$ \quad 1A' % sf(u, 2), '1M+1A'),
     P(1, 2, r'求 $D_1$。', r'Find $D_1$.',
       r'$D_1=\dfrac{(340+%s)(4.0)}{2}=%s$ m \quad 1A' % (sf(u, 2), sf(D1, 3)), r'$D_1=\dfrac{(340+%s)(4.0)}{2}=%s$ m \quad 1A' % (sf(u, 2), sf(D1, 3)), '1A')]))

# SQ8 中：船身鋼板厚度
v, tb = 5900, 2e-6
t1 = 4.0 * tb
x1 = v * t1 / 2
t2 = 3.0 * tb
x2_ = v * t2 / 2
Q.append(sq(2,
    r'船廠技術員用超聲波探頭檢查一艘舊船的船身鋼板。探頭貼在鋼板的外表面，發出短促的超聲波脈衝，並接收由鋼板內表面反射的回聲（如圖所示）。超聲波在鋼中的速率為 5900 m s$^{-1}$。',
    r'A shipyard technician checks the steel hull plate of an old ship with an ultrasonic probe. The probe is placed on the outer surface of the plate. It sends short ultrasonic pulses and receives the echoes from the inner surface of the plate, as shown. The speed of ultrasound in steel is 5900 m s$^{-1}$.',
    [P(2, 3, r'下圖顯示示波器屏幕上發出的脈衝 P 及回聲 Q，時基為 2 $\mu$s／格。求鋼板的厚度 $x$。',
       r'The figure below shows the emitted pulse P and the echo Q on the CRO screen. The time base is 2 $\mu$s/div. Find the thickness $x$ of the plate.',
       r'P 至 Q 相隔 4.0 格，$t=8.0\ \mu$s \quad 1M\\$x=\dfrac{5900\times8.0\times10^{-6}}{2}=%s$ m（%s mm）\quad 1A' % (sf(x1, 3), sf(x1 * 1e3, 3)),
       r'P to Q is 4.0 div, $t=8.0\ \mu$s \quad 1M\\$x=\dfrac{5900\times8.0\times10^{-6}}{2}=%s$ m (%s mm) \quad 1A' % (sf(x1, 3), sf(x1 * 1e3, 3)), '1M+1A',
       **pfigs(cro, [(1.0, 2.2, 'P'), (5.0, 1.2, 'Q')], r'2 $\mu$s')),
     P(2, 3, r'在船身的另一處，回聲出現在 P 後 3.0 格。該處的鋼板有甚麼問題？求該處鋼板的厚度。',
       r'At another part of the hull, the echo appears 3.0 div after P. What is wrong with the plate there? Find the thickness of the plate there.',
       r'回聲較早回來，鋼板較薄（例如被腐蝕／生銹）\quad 1\\$x=\dfrac{5900\times6.0\times10^{-6}}{2}=%s$ m（%s mm）\quad 1A' % (sf(x2_, 3), sf(x2_ * 1e3, 3)),
       r'The echo returns earlier, so the plate is thinner there (e.g. corroded) \quad 1\\$x=\dfrac{5900\times6.0\times10^{-6}}{2}=%s$ m (%s mm) \quad 1A' % (sf(x2_, 3), sf(x2_ * 1e3, 3)), '1+1A'),
     P(1, 2, r'解釋為何回聲 Q 比發出的脈衝 P 矮。', r'Explain why the echo Q is shorter than the emitted pulse P.',
       r'超聲波在鋼中傳播時有能量被吸收／散開，而且在內表面只有部分被反射 \quad 1',
       r'Some energy of the ultrasound is absorbed or spreads out in the steel, and only part of it is reflected at the inner surface \quad 1', '1')],
    **figs(plate, '$x$')))

# SQ9 中：超聲波掃描
v, tb = 1540, 20e-6
tq, tr = 2 * tb, 6 * tb
dq, dr_ = v * tq / 2, v * tr / 2
Q.append(sq(2,
    r'醫生用超聲波掃描檢查病人的膀胱。探測器貼在皮膚上，垂直向體內發出脈衝。下圖顯示示波器屏幕上發出的脈衝 P、由膀胱前壁反射的回聲 Q 及由膀胱後壁反射的回聲 R，時基為 20 $\mu$s／格。超聲波在軟組織中的速率為 1540 m s$^{-1}$。',
    r'A doctor examines a patient’s bladder with an ultrasound scan. The probe is placed on the skin and sends pulses into the body. The CRO screen below shows the emitted pulse P, the echo Q from the front wall of the bladder and the echo R from its back wall. The time base is 20 $\mu$s/div. The speed of ultrasound in soft tissue is 1540 m s$^{-1}$.',
    [P(2, 3, r'求膀胱前壁在皮膚下的深度。', r'Find the depth of the front wall of the bladder below the skin.',
       r'P 至 Q：$2\times20=40\ \mu$s \quad 1M\\深度 $=\dfrac{1540\times40\times10^{-6}}{2}=%s$ m（%s cm）\quad 1A' % (sf(dq, 3), sf(dq * 100, 3)),
       r'P to Q: $2\times20=40\ \mu$s \quad 1M\\Depth $=\dfrac{1540\times40\times10^{-6}}{2}=%s$ m (%s cm) \quad 1A' % (sf(dq, 3), sf(dq * 100, 3)), '1M+1A'),
     P(2, 3, r'求膀胱前壁與後壁之間的距離。', r'Find the distance between the front wall and the back wall of the bladder.',
       r'Q 至 R：$4\times20=80\ \mu$s \quad 1M\\距離 $=\dfrac{1540\times80\times10^{-6}}{2}=%s$ m（%s cm）\quad 1A' % (sf(dr_ - dq, 3), sf((dr_ - dq) * 100, 3)),
       r'Q to R: $4\times20=80\ \mu$s \quad 1M\\Distance $=\dfrac{1540\times80\times10^{-6}}{2}=%s$ m (%s cm) \quad 1A' % (sf(dr_ - dq, 3), sf((dr_ - dq) * 100, 3)), '1M+1A'),
     P(1, 2, r'解釋為何一個脈衝會產生多於一個回聲。', r'Explain why one pulse produces more than one echo.',
       r'脈衝每遇到兩種不同組織之間的界面，部分被反射，其餘繼續前進到下一個界面 \quad 1',
       r'At each boundary between two different tissues, part of the pulse is reflected and the rest goes on to the next boundary \quad 1', '1')],
    **figs(cro, [(1.0, 2.2, 'P'), (3.0, 1.4, 'Q'), (7.0, 0.9, 'R')], r'20 $\mu$s')))

# SQ10 易：雷聲
t = 5.5
d = V * t
Q.append(sq(1,
    r'一名學生看見閃電後 5.5 s 聽到雷聲。空氣中的聲速為 340 m s$^{-1}$，光速為 $3.0\times10^{8}$ m s$^{-1}$。',
    r'A student hears thunder 5.5 s after seeing a lightning flash. The speed of sound in air is 340 m s$^{-1}$ and the speed of light is $3.0\times10^{8}$ m s$^{-1}$.',
    [P(2, 3, r'估計閃電與學生的距離。', r'Estimate the distance between the lightning and the student.',
       r'$d=340\times5.5$ \quad 1M\\$=%s$ m \quad 1A' % sf(d, 3), r'$d=340\times5.5$ \quad 1M\\$=%s$ m \quad 1A' % sf(d, 3), '1M+1A'),
     P(1, 2, r'解釋為何計算時可以略去光傳播所需的時間。', r'Explain why the time taken by the light can be neglected in the calculation.',
       r'光速遠大於聲速，光走這段距離只需約 $%s$ s，與 5.5 s 比較可略去 \quad 1' % (r'6\times10^{-6}'),
       r'Light is much faster than sound; it takes only about $6\times10^{-6}$ s to cover the distance, which is negligible compared with 5.5 s \quad 1', '1')]))

# SQ11 易：運動會計時
d, tr = 110, 14.20
ts_ = d / V
ta = tr + ts_
Q.append(sq(1,
    r'運動會的 110 m 跨欄賽中，計時員站在終點，聽到起點的發令槍聲時才按下秒錶，量得一名運動員的時間為 14.20 s。空氣中的聲速為 340 m s$^{-1}$。',
    r'In a 110 m hurdles race on sports day, a timekeeper at the finishing line starts the stopwatch on hearing the starting gun fired at the starting line. He records 14.20 s for a runner. The speed of sound in air is 340 m s$^{-1}$.',
    [P(2, 3, r'求槍聲由起點傳到終點所需的時間。', r'Find the time taken for the sound of the gun to travel from the starting line to the finishing line.',
       r'$t=\dfrac{110}{340}$ \quad 1M\\$=%s$ s \quad 1A' % sf(ts_, 3), r'$t=\dfrac{110}{340}$ \quad 1M\\$=%s$ s \quad 1A' % sf(ts_, 3), '1M+1A'),
     P(1, 1, r'運動員實際所用的時間是多少？', r'What is the actual time taken by the runner?',
       r'$14.20+%s=%s$ s \quad 1A' % (sf(ts_, 3), sf(ta, 4)), r'$14.20+%s=%s$ s \quad 1A' % (sf(ts_, 3), sf(ta, 4)), '1A'),
     P(1, 2, r'建議計時員應怎樣做才可量得較準確的時間。', r'Suggest what the timekeeper should do to obtain a more accurate time.',
       r'看見槍口冒煙（或閃光）時便按下秒錶，因為光傳到終點的時間可略去 \quad 1',
       r'Start the stopwatch on seeing the smoke (or flash) of the gun, since light takes a negligible time to reach the finishing line \quad 1', '1')]))

# SQ12 難：經水及經空氣的聲音
vw = 1500
d = 255
dt = d / V - d / vw
dt2 = 0.87
d2 = dt2 / (1 / V - 1 / vw)
Q.append(sq(3,
    r'一名工人敲擊湖中一根部分浸在水中的金屬柱。一名泳客在 255 m 外，頭部一半浸在水中，先後聽到兩下敲擊聲：一下經水傳來，另一下經空氣傳來。空氣中及水中的聲速分別為 340 m s$^{-1}$ 及 1500 m s$^{-1}$。',
    r'A worker strikes a metal post standing partly in the water of a lake. A swimmer 255 m away, with his head half under water, hears the knock twice: once through the water and once through the air. The speeds of sound in air and in water are 340 m s$^{-1}$ and 1500 m s$^{-1}$ respectively.',
    [P(1, 2, r'哪一下聲音先到達泳客？解釋你的答案。', r'Which sound reaches the swimmer first? Explain your answer.',
       r'經水傳來的聲音先到，因為聲音在水中傳播得較快 \quad 1', r'The sound through the water arrives first, because sound travels faster in water \quad 1', '1'),
     P(2, 3, r'求兩下聲音相隔的時間。', r'Find the time interval between the two sounds.',
       r'$\Delta t=\dfrac{255}{340}-\dfrac{255}{1500}$ \quad 1M\\$=%s-%s=%s$ s \quad 1A' % (sf(d / V, 3), sf(d / vw, 3), sf(dt, 2)),
       r'$\Delta t=\dfrac{255}{340}-\dfrac{255}{1500}$ \quad 1M\\$=%s-%s=%s$ s \quad 1A' % (sf(d / V, 3), sf(d / vw, 3), sf(dt, 2)), '1M+1A'),
     P(2, 3, r'泳客游到另一位置後，聽到兩下聲音相隔 0.87 s。求他此時與金屬柱的距離。', r'The swimmer moves to another position and now hears the two sounds 0.87 s apart. Find his distance from the post now.',
       r'$\dfrac{d}{340}-\dfrac{d}{1500}=0.87$ \quad 1M\\$d=%s$ m \quad 1A' % sf(d2, 3),
       r'$\dfrac{d}{340}-\dfrac{d}{1500}=0.87$ \quad 1M\\$d=%s$ m \quad 1A' % sf(d2, 3), '1M+1A')]))

# SQ13 中：海豚
v, t = 1500, 0.080
d = v * t / 2
u, T = 10, 2.0
d2 = d - u * T
t2 = 2 * d2 / v
Q.append(sq(2,
    r'一條海豚利用回聲定位尋找食物。牠發出一下「咔嗒」聲，0.080 s 後收到由一條靜止的魚反射的回聲。海水中的聲速為 1500 m s$^{-1}$。',
    r'A dolphin uses echolocation to find food. It emits a click and receives the echo from a stationary fish 0.080 s later. The speed of sound in sea water is 1500 m s$^{-1}$.',
    [P(2, 3, r'求海豚與魚的距離。', r'Find the distance between the dolphin and the fish.',
       r'$d=\dfrac{1500\times0.080}{2}$ \quad 1M\\$=%s$ m \quad 1A' % sf(d, 2), r'$d=\dfrac{1500\times0.080}{2}$ \quad 1M\\$=%s$ m \quad 1A' % sf(d, 2), '1M+1A'),
     P(2, 3, r'海豚隨即以 10 m s$^{-1}$ 的速率直游向魚，2.0 s 後再發出一下咔嗒聲。這一下咔嗒聲的回聲要多久才回到海豚？（略去回聲傳播期間海豚的移動。）',
       r'The dolphin then swims straight towards the fish at 10 m s$^{-1}$ and emits another click 2.0 s later. How long does the echo of this click take to return to the dolphin? (Neglect the motion of the dolphin while the echo travels.)',
       r'距離 $=60-10\times2.0=%s$ m \quad 1M\\$t=\dfrac{2\times%s}{1500}=%s$ s \quad 1A' % (sf(d2, 2), sf(d2, 2), sf(t2, 2)),
       r'Distance $=60-10\times2.0=%s$ m \quad 1M\\$t=\dfrac{2\times%s}{1500}=%s$ s \quad 1A' % (sf(d2, 2), sf(d2, 2), sf(t2, 2)), '1M+1A'),
     P(1, 2, r'海豚發出的咔嗒聲頻率很高。解釋這對找出細小的魚有甚麼好處。', r'The clicks of a dolphin have a very high frequency. Explain how this helps it to locate small fish.',
       r'頻率高、波長短，細小的物體也能有效地反射聲波 \quad 1', r'A high frequency means a short wavelength, so even small objects reflect the sound effectively \quad 1', '1')]))

# SQ14 中：海床數據表
v = 1500
pos = ['P', 'Q', 'R', 'S', 'T']
tt = [0.40, 0.36, 0.22, 0.30, 0.40]
dP = v * tt[0] / 2
dR = v * tt[2] / 2
Q.append(sq(2,
    r'一艘測量船沿直線航行，經過 P、Q、R、S、T 五個位置，在每個位置用聲納垂直向下發出脈衝，收到海床回聲所需的時間如下表所示。海水中的聲速為 1500 m s$^{-1}$。',
    r'A survey ship sails in a straight line past five positions P, Q, R, S and T. At each position it sends a sonar pulse vertically downwards. The times taken to receive the echoes from the sea bed are shown in the table. The speed of sound in sea water is 1500 m s$^{-1}$.',
    [P(2, 3, r'求 P 處的海深。', r'Find the depth of the sea at P.',
       r'$d=\dfrac{1500\times0.40}{2}$ \quad 1M\\$=%s$ m \quad 1A' % sf(dP, 3), r'$d=\dfrac{1500\times0.40}{2}$ \quad 1M\\$=%s$ m \quad 1A' % sf(dP, 3), '1M+1A'),
     P(2, 3, r'海底有一座海山。哪一個位置最接近山頂？山頂比 P 處的海床高多少？', r'There is a seamount on the sea bed. Which position is nearest to its top? How much higher is the top than the sea bed at P?',
       r'R（回聲時間最短）\quad 1\\R 處深 $%s$ m，高 $%s-%s=%s$ m \quad 1A' % (sf(dR, 3), sf(dP, 3), sf(dR, 3), sf(dP - dR, 3)),
       r'R (shortest echo time) \quad 1\\Depth at R $=%s$ m, height $=%s-%s=%s$ m \quad 1A' % (sf(dR, 3), sf(dP, 3), sf(dR, 3), sf(dP - dR, 3)), '1+1A'),
     P(1, 2, r'解釋為何脈衝要垂直向下發出。', r'Explain why the pulses must be sent vertically downwards.',
       r'這樣量得的才是船正下方的深度；斜向發出時聲音走的路程比深度長 \quad 1',
       r'Only then is the depth directly below the ship measured; a slanting pulse travels a longer path than the depth \quad 1', '1')],
    **figs(table, [({'zh': '位置', 'en': 'position'}, pos), ({'zh': '回聲時間 / s', 'en': 'echo time / s'}, ['%.2f' % x for x in tt])], hw=2.6, cw=1.2)))

# SQ15 難：兩幅牆之間的多次回聲
t1, t3 = 0.20, 0.50
W = V * t3 / 2
a = V * t1 / 2
Q.append(sq(3,
    r'一名學生站在兩幢大廈互相平行的外牆之間（牆 1 和牆 2，如圖所示，並非按比例繪畫），兩幅牆相距 $W$。他拍手一下，0.20 s 後聽到第一個回聲（來自較近的牆 1）。其後他聽到一個較弱的回聲，那是聲音被兩幅牆各反射一次後傳回來的，在拍手後 0.50 s 到達。空氣中的聲速為 340 m s$^{-1}$。',
    r'A student stands between the parallel outer walls of two buildings (wall 1 and wall 2, as shown, not to scale), which are a distance $W$ apart. He claps once and hears the first echo (from the nearer wall 1) 0.20 s later. Afterwards he hears a fainter echo, the sound that has been reflected once by each wall, which arrives 0.50 s after the clap. The speed of sound in air is 340 m s$^{-1}$.',
    [P(2, 3, r'設學生與牆 1 相距 $a$。證明經兩幅牆各反射一次的回聲所走的路程等於 $2W$，與 $a$ 無關。',
       r'Let the student be a distance $a$ from wall 1. Show that the path of the echo reflected once by each wall is $2W$, independent of $a$.',
       r'路程 $=2a+2(W-a)$（到牆 1 來回，再到牆 2 來回；或先到牆 2）\quad 1\\$=2W$，與 $a$ 無關 \quad 1',
       r'Path $=2a+2(W-a)$ (to wall 1 and back, then to wall 2 and back, or the other order) \quad 1\\$=2W$, independent of $a$ \quad 1', '1+1'),
     P(1, 2, r'求 $W$。', r'Find $W$.',
       r'$W=\dfrac{340\times0.50}{2}=%s$ m \quad 1A' % sf(W, 2), r'$W=\dfrac{340\times0.50}{2}=%s$ m \quad 1A' % sf(W, 2), '1A'),
     P(2, 3, r'求學生與兩幅牆的距離，並寫出他聽到由牆 2 反射的回聲的時間。', r'Find the distances of the student from the two walls, and state when he hears the echo from wall 2.',
       r'$a=\dfrac{340\times0.20}{2}=%s$ m，與牆 2 相距 $%s$ m \quad 1A\\牆 2 的回聲：$\dfrac{2\times%s}{340}=%s$ s \quad 1A' % (sf(a, 2), sf(W - a, 2), sf(W - a, 2), sf(2 * (W - a) / V, 2)),
       r'$a=\dfrac{340\times0.20}{2}=%s$ m, and $%s$ m from wall 2 \quad 1A\\Echo from wall 2: $\dfrac{2\times%s}{340}=%s$ s \quad 1A' % (sf(a, 2), sf(W - a, 2), sf(W - a, 2), sf(2 * (W - a) / V, 2)), '1A+1A'),
     P(1, 2, r'解釋為何經兩幅牆反射的回聲較弱。', r'Explain why the echo reflected by both walls is fainter.',
       r'它走的路程較長，能量散開得較多，而且每次反射都損失部分能量 \quad 1', r'It travels a longer path so its energy spreads out more, and some energy is lost at each reflection \quad 1', '1')],
    **figs(lambda L: scene(L, people=[(3.0, None)], objs=[('building', 0.0, -1, 'P1'), ('building', 8.0, 1, 'P2')],
                           dims=[(0.0, 8.0, -0.45, '$W$')], x0=-1.8, x1=9.8))))

# SQ16 易：山壁回聲
t = 1.4
d = V * t / 2
Q.append(sq(1,
    r'一名童軍站在山上，面向遠處一幅垂直的山壁大叫一聲，1.4 s 後聽到回聲（如圖所示，並非按比例繪畫）。空氣中的聲速為 340 m s$^{-1}$。',
    r'A scout on a hill shouts towards a distant vertical mountain face and hears the echo 1.4 s later, as shown (not to scale). The speed of sound in air is 340 m s$^{-1}$.',
    [P(1, 2, r'甚麼是回聲？', r'What is an echo?',
       r'回聲是聲音遇到障礙物後反射回來的聲音 \quad 1', r'An echo is sound reflected back from an obstacle \quad 1', '1'),
     P(2, 3, r'求童軍與山壁的距離 $d$。', r'Find the distance $d$ between the scout and the mountain face.',
       r'$d=\dfrac{340\times1.4}{2}$ \quad 1M\\$=%s$ m \quad 1A' % sf(d, 3), r'$d=\dfrac{340\times1.4}{2}$ \quad 1M\\$=%s$ m \quad 1A' % sf(d, 3), '1M+1A')],
    **figs(lambda L: scene(L, people=[(0.0, None)], objs=[('cliff', 6.0, 1, 'mount')], dims=[(0.0, 6.0, -0.45, '$d$')],
                           pulse=(0.45, 5.9, 1.3), x1=7.4))))

# SQ17 中：手機錄音程式量度回聲
d, t = 25.5, 0.150
v = 2 * d / t
t5 = 2 * 5.0 / V
Q.append(sq(2,
    r'一名學生站在一幅大牆前 25.5 m 處拍手一下，並用手機的錄音程式記錄聲音。程式顯示的波形中，拍手聲與回聲相隔 0.150 s。',
    r'A student stands 25.5 m in front of a large wall and claps once, recording the sound with a recording app on a mobile phone. In the waveform shown by the app, the clap and its echo are 0.150 s apart.',
    [P(2, 3, r'求空氣中的聲速。', r'Find the speed of sound in air.',
       r'$v=\dfrac{2\times25.5}{0.150}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % sf(v, 3), r'$v=\dfrac{2\times25.5}{0.150}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % sf(v, 3), '1M+1A'),
     P(1, 2, r'與用人手按秒錶計時比較，用錄音程式量度時間有甚麼好處？', r'What is the advantage of timing with the recording app compared with using a stopwatch by hand?',
       r'沒有人的反應時間所引起的誤差 \quad 1', r'There is no error due to human reaction time \quad 1', '1'),
     P(2, 3, r'學生走到離牆只有 5.0 m 處再拍手。他自己聽不到清楚的回聲，但錄音程式仍能量出時間。解釋這兩點。（人耳要分辨兩下聲音，兩者最少要相隔 0.10 s。）',
       r'The student moves to only 5.0 m from the wall and claps again. He cannot hear a distinct echo himself, but the app can still measure the time. Explain both observations. (The ear can distinguish two sounds only if they are at least 0.10 s apart.)',
       r'回聲時間 $=\dfrac{2\times5.0}{340}=%s$ s，少於 0.10 s，人耳分辨不到 \quad 1\\錄音程式可分辨遠短於 0.10 s 的時間，波形上仍可見兩個分開的訊號 \quad 1' % sf(t5, 2),
       r'Echo time $=\dfrac{2\times5.0}{340}=%s$ s, less than 0.10 s, so the ear cannot separate them \quad 1\\The app can resolve times much shorter than 0.10 s, so two separate signals still show on the waveform \quad 1' % sf(t5, 2), '1+1')]))

# SQ18 難：投石入井
g, d = 9.81, 45
tf = math.sqrt(2 * d / g)
tsd = d / V
Q.append(sq(3,
    r'一口井的井口與水面相距 45 m。一名學生把一塊石頭由井口靜止釋放，然後聽到石頭落水的聲音。空氣中的聲速為 340 m s$^{-1}$，$g=9.81$ m s$^{-2}$，空氣阻力可略去不計。',
    r'The water surface in a well is 45 m below the top. A student releases a stone from rest at the top of the well and then hears it hit the water. The speed of sound in air is 340 m s$^{-1}$, $g=9.81$ m s$^{-2}$ and air resistance is negligible.',
    [P(2, 3, r'求石頭落到水面所需的時間。', r'Find the time taken for the stone to reach the water.',
       r'$45=\dfrac12(9.81)t^2$ \quad 1M\\$t=%s$ s \quad 1A' % sf(tf, 3), r'$45=\dfrac12(9.81)t^2$ \quad 1M\\$t=%s$ s \quad 1A' % sf(tf, 3), '1M+1A'),
     P(1, 2, r'求落水聲由水面傳到井口所需的時間。', r'Find the time taken for the sound to travel from the water surface to the top of the well.',
       r'$\dfrac{45}{340}=%s$ s \quad 1A' % sf(tsd, 3), r'$\dfrac{45}{340}=%s$ s \quad 1A' % sf(tsd, 3), '1A'),
     P(1, 1, r'由釋放石頭至聽到落水聲共需多少時間？', r'What is the total time from releasing the stone to hearing it hit the water?',
       r'$%s+%s=%s$ s \quad 1A' % (sf(tf, 3), sf(tsd, 3), sf(tf + tsd, 3)), r'$%s+%s=%s$ s \quad 1A' % (sf(tf, 3), sf(tsd, 3), sf(tf + tsd, 3)), '1A'),
     P(1, 2, r'另一名學生只量度總時間，並把它代入 $d=\frac12gt^2$ 來估計井深。他的估計值會偏大還是偏小？解釋你的答案。',
       r'Another student measures only the total time and substitutes it into $d=\frac12gt^2$ to estimate the depth. Will his estimate be too large or too small? Explain your answer.',
       r'偏大，因為總時間包括聲音傳上來的時間，比石頭落下的時間長 \quad 1', r'Too large, because the total time includes the time for the sound to come up, so it is longer than the falling time \quad 1', '1')]))

# SQ19 中：潛艇聲納
v, t, T, uw = 1500, 0.60, 2.0, 5.0
d = v * t / 2
d2 = d - uw * T
t2 = 2 * d2 / v
Q.append(sq(2,
    r'一艘靜止的潛艇的聲納每隔 2.0 s 向前方發出一個短促的超聲波脈衝。海水中的聲速為 1500 m s$^{-1}$。',
    r'The sonar of a stationary submarine sends a short ultrasonic pulse forwards every 2.0 s. The speed of sound in sea water is 1500 m s$^{-1}$.',
    [P(2, 3, r'某個脈衝發出後 0.60 s，聲納收到由前方一條鯨魚反射的回聲。求鯨魚與潛艇的距離。', r'The echo of a pulse from a whale ahead is received 0.60 s after the pulse is sent. Find the distance between the whale and the submarine.',
       r'$d=\dfrac{1500\times0.60}{2}$ \quad 1M\\$=%s$ m \quad 1A' % sf(d, 3), r'$d=\dfrac{1500\times0.60}{2}$ \quad 1M\\$=%s$ m \quad 1A' % sf(d, 3), '1M+1A'),
     P(2, 3, r'鯨魚以 5.0 m s$^{-1}$ 直游向潛艇。求下一個脈衝（2.0 s 後發出）的回聲時間。（略去回聲傳播期間鯨魚的移動。）',
       r'The whale swims straight towards the submarine at 5.0 m s$^{-1}$. Find the echo time of the next pulse (sent 2.0 s later). (Neglect the motion of the whale while the pulse travels.)',
       r'距離 $=%s-5.0\times2.0=%s$ m \quad 1M\\$t=\dfrac{2\times%s}{1500}=%s$ s \quad 1A' % (sf(d, 3), sf(d2, 3), sf(d2, 3), sf(t2, 3)),
       r'Distance $=%s-5.0\times2.0=%s$ m \quad 1M\\$t=\dfrac{2\times%s}{1500}=%s$ s \quad 1A' % (sf(d, 3), sf(d2, 3), sf(d2, 3), sf(t2, 3)), '1M+1A'),
     P(1, 2, r'解釋為何聲納要發出短促的脈衝，而不是連續的聲音。', r'Explain why the sonar sends short pulses instead of a continuous sound.',
       r'這樣才能分辨及量度每個脈衝由發出至收到回聲的時間 \quad 1', r'Only then can the time from sending each pulse to receiving its echo be identified and measured \quad 1', '1')]))

# SQ20 中：機械人吸塵機
t = 4.0e-3
d = V * t / 2
u, tstop = 0.25, 1.0e-3
dstop = V * tstop / 2
tm = (d - dstop) / u
Q.append(sq(2,
    r'一部機械人吸塵機前方裝有超聲波感應器，向前方的牆發出脈衝（如圖所示，並非按比例繪畫）。空氣中的聲速為 340 m s$^{-1}$。',
    r'A robot vacuum has an ultrasonic sensor at its front, which sends pulses towards a wall ahead, as shown (not to scale). The speed of sound in air is 340 m s$^{-1}$.',
    [P(2, 3, r'感應器在發出脈衝後 4.0 ms 收到回聲。求吸塵機前端與牆的距離 $d$。', r'The sensor receives the echo 4.0 ms after sending a pulse. Find the distance $d$ between the front of the robot and the wall.',
       r'$d=\dfrac{340\times4.0\times10^{-3}}{2}$ \quad 1M\\$=%s$ m \quad 1A' % sf(d, 2),
       r'$d=\dfrac{340\times4.0\times10^{-3}}{2}$ \quad 1M\\$=%s$ m \quad 1A' % sf(d, 2), '1M+1A'),
     P(2, 3, r'吸塵機以 0.25 m s$^{-1}$ 的速率直駛向牆。當回聲時間減至 1.0 ms 時，吸塵機便會轉向。由 (a) 的位置開始，吸塵機要行駛多久才轉向？',
       r'The robot moves straight towards the wall at 0.25 m s$^{-1}$. It turns when the echo time drops to 1.0 ms. Starting from the position in (a), how long does it travel before turning?',
       r'轉向時與牆相距 $\dfrac{340\times1.0\times10^{-3}}{2}=%s$ m \quad 1M\\時間 $=\dfrac{%s-%s}{0.25}=%s$ s \quad 1A' % (sf(dstop, 2), sf(d, 2), sf(dstop, 2), sf(tm, 2)),
       r'Distance from the wall when turning $=\dfrac{340\times1.0\times10^{-3}}{2}=%s$ m \quad 1M\\Time $=\dfrac{%s-%s}{0.25}=%s$ s \quad 1A' % (sf(dstop, 2), sf(d, 2), sf(dstop, 2), sf(tm, 2)), '1M+1A')],
    **figs(robot_fig, '$d$')))

# SQ21 中：燈塔
t = 6.0
d = V * t
v2 = 330
d2 = v2 * t
Q.append(sq(2,
    r'霧天時，一座燈塔同時發出無線電訊號及霧號聲。一艘船收到無線電訊號後 6.0 s 聽到霧號聲。船員取空氣中的聲速為 340 m s$^{-1}$ 來計算船與燈塔的距離。',
    r'On a foggy day, a lighthouse sends out a radio signal and a foghorn sound at the same time. A ship hears the foghorn 6.0 s after receiving the radio signal. The crew take the speed of sound in air as 340 m s$^{-1}$ to calculate the distance from the lighthouse.',
    [P(1, 2, r'解釋為何可以略去無線電訊號傳播所需的時間。', r'Explain why the travel time of the radio signal can be neglected.',
       r'無線電波以光速（$3\times10^{8}$ m s$^{-1}$）傳播，所需時間遠小於 6.0 s \quad 1', r'Radio waves travel at the speed of light ($3\times10^{8}$ m s$^{-1}$), so the time taken is much less than 6.0 s \quad 1', '1'),
     P(2, 3, r'船員計得的距離是多少？', r'What distance do the crew calculate?',
       r'$d=340\times6.0$ \quad 1M\\$=%s$ m \quad 1A' % sf(d, 3), r'$d=340\times6.0$ \quad 1M\\$=%s$ m \quad 1A' % sf(d, 3), '1M+1A'),
     P(2, 3, r'當天氣溫較低，聲速實際只有 330 m s$^{-1}$。求實際的距離，並指出船員計得的距離偏大還是偏小。', r'The air was colder that day and the speed of sound was actually only 330 m s$^{-1}$. Find the actual distance and state whether the crew’s distance is too large or too small.',
       r'$330\times6.0=%s$ m \quad 1A\\船員計得的距離偏大 \quad 1' % sf(d2, 3), r'$330\times6.0=%s$ m \quad 1A\\The crew’s distance is too large \quad 1' % sf(d2, 3), '1A+1')]))

# SQ22 難：聲納探測潛艇
tb, v = 40e-3, 1500
xP, xQ, xR = 1.0, 4.0, 9.0
dsub = v * (xQ - xP) * tb / 2
dbed = v * (xR - xP) * tb / 2
dsub2 = dsub - 30
xQ2 = xP + 2 * dsub2 / v / tb
Q.append(sq(3,
    r'一艘船的聲納垂直向下發出超聲波脈衝。下圖顯示示波器屏幕上發出的脈衝 P、由一艘潛艇反射的回聲 Q 及由海床反射的回聲 R，時基為 40 ms／格。海水中的聲速為 1500 m s$^{-1}$。',
    r'The sonar of a ship sends ultrasonic pulses vertically downwards. The CRO screen below shows the emitted pulse P, the echo Q from a submarine and the echo R from the sea bed. The time base is 40 ms/div. The speed of sound in sea water is 1500 m s$^{-1}$.',
    [P(2, 3, r'求潛艇在聲納下面的深度。', r'Find the depth of the submarine below the sonar.',
       r'P 至 Q：$3.0\times40=120$ ms \quad 1M\\深度 $=\dfrac{1500\times0.120}{2}=%s$ m \quad 1A' % sf(dsub, 2),
       r'P to Q: $3.0\times40=120$ ms \quad 1M\\Depth $=\dfrac{1500\times0.120}{2}=%s$ m \quad 1A' % sf(dsub, 2), '1M+1A'),
     P(1, 2, r'求潛艇與海床之間的距離。', r'Find the distance between the submarine and the sea bed.',
       r'海床深 $\dfrac{1500\times0.320}{2}=%s$ m，距離 $=%s-%s=%s$ m \quad 1A' % (sf(dbed, 3), sf(dbed, 3), sf(dsub, 2), sf(dbed - dsub, 3)),
       r'Sea bed depth $=\dfrac{1500\times0.320}{2}=%s$ m, distance $=%s-%s=%s$ m \quad 1A' % (sf(dbed, 3), sf(dbed, 3), sf(dsub, 2), sf(dbed - dsub, 3)), '1A'),
     P(2, 3, r'潛艇其後垂直上升 30 m（船不動，示波器設定不變）。Q 會出現在屏幕上第幾格的位置（以屏幕左邊為 0 格）？',
       r'The submarine then rises vertically by 30 m (the ship stays still and the CRO settings are unchanged). At which division on the screen (counting from 0 at the left edge) will Q appear?',
       r'新深度 $=%s$ m，回聲時間 $=\dfrac{2\times%s}{1500}=%s$ ms \quad 1M\\即 P 後 %s 格，在第 %s 格 \quad 1A' % (sf(dsub2, 2), sf(dsub2, 2), sf(2 * dsub2 / v * 1e3, 2), sf(xQ2 - xP, 2), sf(xQ2, 2)),
       r'New depth $=%s$ m, echo time $=\dfrac{2\times%s}{1500}=%s$ ms \quad 1M\\i.e. %s div after P, at division %s \quad 1A' % (sf(dsub2, 2), sf(dsub2, 2), sf(2 * dsub2 / v * 1e3, 2), sf(xQ2 - xP, 2), sf(xQ2, 2)), '1M+1A')],
    **figs(cro, [(xP, 2.2, 'P'), (xQ, 1.0, 'Q'), (xR, 1.6, 'R')], '40 ms')))

# SQ23 易：數據記錄器
d, ta, tb_ = 93.5, 0.10, 0.65
v = 2 * d / (tb_ - ta)
Q.append(sq(1,
    r'一名學生站在大牆前 93.5 m 處拍手一下。他身旁的咪高峰接到數據記錄器，記錄的訊號如下圖所示。',
    r'A student stands 93.5 m in front of a large wall and claps once. A microphone beside him is connected to a data logger, which records the signal shown below.',
    [P(1, 2, r'由圖讀出由拍手至收到回聲的時間。', r'Read from the graph the time between the clap and the echo.',
       r'$0.65-0.10=%s$ s \quad 1A' % sf(tb_ - ta, 2), r'$0.65-0.10=%s$ s \quad 1A' % sf(tb_ - ta, 2), '1A'),
     P(2, 3, r'求空氣中的聲速。', r'Find the speed of sound in air.',
       r'$v=\dfrac{2\times93.5}{0.55}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % sf(v, 3), r'$v=\dfrac{2\times93.5}{0.55}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % sf(v, 3), '1M+1A'),
     P(1, 2, r'解釋為何第二個訊號比第一個弱。', r'Explain why the second signal is weaker than the first.',
       r'回聲走了較長的路程，能量散開，而且反射時有部分能量被牆吸收 \quad 1', r'The echo has travelled a longer path so its energy has spread out, and some energy is absorbed by the wall on reflection \quad 1', '1')],
    **figs(logger, [(ta, 1.8, None), (tb_, 0.8, None)], 0.7, 0.1, 10.0)))

# SQ24 中：2d–t 線圖
dd = [30, 50, 70, 90]
tdata = [2 * x / V + 0.02 for x in dd]
tr_ = [float(sf(x, 2)) for x in tdata]
pts = [(tt_, 2 * x) for tt_, x in zip(tr_, dd)]
t_end = 0.60
y_end = V * (t_end - 0.02)
Q.append(sq(2,
    r'一名學生用咪高峰及電子計時器量度聲音來回大牆一次所需的時間 $t$。他改變與牆的距離 $d$，並以 $2d$ 對 $t$ 作圖，得出下面的線圖。',
    r'A student uses a microphone and an electronic timer to measure the time $t$ for sound to travel to a large wall and back. He changes his distance $d$ from the wall and plots $2d$ against $t$, as shown below.',
    [P(2, 3, r'由線圖求空氣中的聲速。', r'Find the speed of sound in air from the graph.',
       r'聲速 = 斜率，例如用線上的點 (0.02 s, 0) 及 (0.52 s, 170 m)：$\dfrac{170-0}{0.52-0.02}$ \quad 1M\\$=%s$ m s$^{-1}$（接受 330–350）\quad 1A' % sf(170 / 0.50, 3),
       r'Speed = slope, e.g. using the points (0.02 s, 0) and (0.52 s, 170 m) on the line: $\dfrac{170-0}{0.52-0.02}$ \quad 1M\\$=%s$ m s$^{-1}$ (accept 330–350) \quad 1A' % sf(170 / 0.50, 3), '1M+1A'),
     P(1, 2, r'解釋為何以 $2d$ 而不是 $d$ 作縱軸，線圖的斜率便等於聲速。', r'Explain why plotting $2d$ instead of $d$ on the vertical axis makes the slope equal to the speed of sound.',
       r'在時間 $t$ 內聲音走了 $2d$（來回），$v=\dfrac{2d}{t}$ \quad 1', r'In time $t$ the sound travels $2d$ (there and back), so $v=\dfrac{2d}{t}$ \quad 1', '1'),
     P(2, 3, r'線圖沒有通過原點，與 $t$ 軸相交於約 0.02 s。提出一個可能的原因，並指出這會否影響 (a) 的答案。', r'The graph does not pass through the origin but cuts the $t$-axis at about 0.02 s. Suggest a possible reason, and state whether this affects the answer to (a).',
       r'每次量得的時間都多了一個固定的數值（例如計時器有固定的延遲）\quad 1\\不會，斜率不受固定誤差影響 \quad 1',
       r'Every time reading includes the same extra amount (e.g. a fixed delay in the timer) \quad 1\\No, the slope is not affected by a constant error \quad 1', '1+1')],
    **figs(graph, pts, ((0.02, 0), (t_end, y_end)), 0.6, 0.1, 200, 50, {'zh': '$t$ / s', 'en': '$t$ / s'}, {'zh': '$2d$ / m', 'en': '$2d$ / m'})))

# SQ25 中：演講廳的回聲
tmin = 0.10
dmin = V * tmin / 2
Lh = 30.0
th = 2 * Lh / V
Q.append(sq(2,
    r'人耳要清楚分辨原來的聲音與它的回聲，兩者最少要相隔 0.10 s。空氣中的聲速為 340 m s$^{-1}$。一個空置的演講廳長 30.0 m，講者站在講台（演講廳的一端）上說話。',
    r'The human ear can distinguish an echo from the original sound only if they are at least 0.10 s apart. The speed of sound in air is 340 m s$^{-1}$. An empty lecture hall is 30.0 m long, and a speaker talks on the stage at one end of the hall.',
    [P(2, 3, r'求要聽到清楚的回聲，聽者與反射面之間的最短距離。', r'Find the minimum distance between a listener and a reflecting surface for a distinct echo to be heard.',
       r'$2d=340\times0.10$ \quad 1M\\$d=%s$ m \quad 1A' % sf(dmin, 2), r'$2d=340\times0.10$ \quad 1M\\$d=%s$ m \quad 1A' % sf(dmin, 2), '1M+1A'),
     P(1, 2, r'講者能否聽到由演講廳後牆反射的清楚回聲？以計算支持你的答案。', r'Can the speaker hear a distinct echo from the back wall of the hall? Support your answer with a calculation.',
       r'$t=\dfrac{2\times30.0}{340}=%s$ s $>0.10$ s，能聽到 \quad 1' % sf(th, 3), r'$t=\dfrac{2\times30.0}{340}=%s$ s $>0.10$ s, so yes \quad 1' % sf(th, 3), '1'),
     P(1, 2, r'建議一個減弱這個回聲的方法，並簡單解釋。', r'Suggest a way to reduce this echo and explain briefly.',
       r'在後牆鋪上軟而多孔的物料（例如布簾、吸音板），吸收聲能，減少反射 \quad 1', r'Cover the back wall with soft, porous material (e.g. curtains, acoustic panels) to absorb sound energy and reduce reflection \quad 1', '1')]))

# SQ26 易：探魚器
v, tf, tf2 = 1500, 0.016, 0.020
df, df2 = v * tf / 2, v * tf2 / 2
Q.append(sq(1,
    r'一艘漁船的探魚器垂直向下發出超聲波脈衝（如圖所示，並非按比例繪畫）。海水中的聲速為 1500 m s$^{-1}$。',
    r'The fish finder of a fishing boat sends ultrasonic pulses vertically downwards, as shown (not to scale). The speed of sound in sea water is 1500 m s$^{-1}$.',
    [P(2, 3, r'探魚器在發出脈衝後 0.016 s 收到由魚群反射的回聲。求魚群在探魚器下面的深度。', r'The fish finder receives the echo from a shoal of fish 0.016 s after sending a pulse. Find the depth of the fish below the fish finder.',
       r'$d=\dfrac{1500\times0.016}{2}$ \quad 1M\\$=%s$ m \quad 1A' % sf(df, 2), r'$d=\dfrac{1500\times0.016}{2}$ \quad 1M\\$=%s$ m \quad 1A' % sf(df, 2), '1M+1A'),
     P(1, 2, r'稍後，魚群的回聲時間變為 0.020 s。魚群向上還是向下游了多少？', r'A little later, the echo time from the fish becomes 0.020 s. Have the fish moved up or down, and by how much?',
       r'新深度 %s m，向下游了 $%s-%s=%s$ m \quad 1A' % (sf(df2, 2), sf(df2, 2), sf(df, 2), sf(df2 - df, 2)),
       r'New depth %s m, so they moved down by $%s-%s=%s$ m \quad 1A' % (sf(df2, 2), sf(df2, 2), sf(df, 2), sf(df2 - df, 2)), '1A')],
    **figs(ship_sea, None, True)))

# SQ27 難：鋁管傳聲
Lp, vaal = 102, 6400
tair = Lp / V
tal = Lp / vaal
gapt = float(sf(tair - tal, 3))
tal_m = tair - gapt
val = Lp / tal_m
Q.append(sq(3,
    r'一條長 102 m 的筆直鋁管架在空曠的地方。一名工人用錘子敲打管的一端一下，一名學生把耳朵貼近管的另一端，先後聽到兩下聲音，相隔 %s s。空氣中的聲速為 340 m s$^{-1}$。' % sf(gapt, 3),
    r'A straight aluminium pipe 102 m long is set up in an open area. A worker strikes one end of the pipe once with a hammer. A student with his ear near the other end hears two sounds %s s apart. The speed of sound in air is 340 m s$^{-1}$.' % sf(gapt, 3),
    [P(1, 2, r'解釋為何學生聽到兩下聲音。', r'Explain why the student hears two sounds.',
       r'聲音分別經鋁管及經空氣傳來，聲音在鋁中傳播得較快，所以先後到達 \quad 1', r'The sound comes through the aluminium and through the air; it travels faster in aluminium, so the two arrive at different times \quad 1', '1'),
     P(1, 2, r'求聲音經空氣由管的一端傳到另一端所需的時間。', r'Find the time taken for the sound to travel through the air from one end of the pipe to the other.',
       r'$\dfrac{102}{340}=%s$ s \quad 1A' % sf(tair, 3), r'$\dfrac{102}{340}=%s$ s \quad 1A' % sf(tair, 3), '1A'),
     P(2, 3, r'求聲音在鋁中的速率。', r'Find the speed of sound in aluminium.',
       r'經鋁管的時間 $=%s-%s=%s$ s \quad 1M\\$v=\dfrac{102}{%s}\approx6.4\times10^{3}$ m s$^{-1}$ \quad 1A' % (sf(tair, 3), sf(gapt, 3), sf(tal_m, 2), sf(tal_m, 2)),
       r'Time through the pipe $=%s-%s=%s$ s \quad 1M\\$v=\dfrac{102}{%s}\approx6.4\times10^{3}$ m s$^{-1}$ \quad 1A' % (sf(tair, 3), sf(gapt, 3), sf(tal_m, 2), sf(tal_m, 2)), '1M+1A')]))

# SQ28 中：一個咪高峰 + 示波器
dw, tb = 1.02, 2e-3
xP, xE = 1.0, 4.0
t = (xE - xP) * tb
v = 2 * dw / t
xE2 = xP + 2 * 1.70 / V / tb
Q.append(sq(2,
    r'一個揚聲器與一個咪高峰並排放在實驗桌上，面向 1.02 m 外的一塊大木板。揚聲器發出一個短促的聲音脈衝，咪高峰先收到直接傳來的脈衝 P，再收到由木板反射的回聲 Q。咪高峰接到示波器，屏幕上的訊號如下圖所示，時基為 2 ms／格。',
    r'A loudspeaker and a microphone are placed side by side on a bench, facing a large wooden board 1.02 m away. The loudspeaker emits a short pulse of sound. The microphone first picks up the pulse P directly and then the echo Q from the board. The microphone is connected to a CRO, and the signal is shown below. The time base is 2 ms/div.',
    [P(1, 2, r'由屏幕求由 P 至 Q 的時間。', r'Find the time from P to Q from the screen.',
       r'3.0 格 $\times$ 2 ms $=%s$ ms \quad 1A' % sf(t * 1e3, 2), r'3.0 div $\times$ 2 ms $=%s$ ms \quad 1A' % sf(t * 1e3, 2), '1A'),
     P(2, 3, r'求空氣中的聲速。', r'Find the speed of sound in air.',
       r'$v=\dfrac{2\times1.02}{6.0\times10^{-3}}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % sf(v, 3),
       r'$v=\dfrac{2\times1.02}{6.0\times10^{-3}}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % sf(v, 3), '1M+1A'),
     P(1, 2, r'把木板移到 1.70 m 外，其他不變。Q 會出現在屏幕上第幾格的位置（以屏幕左邊為 0 格）？', r'The board is moved to 1.70 m away, with everything else unchanged. At which division on the screen (counting from 0 at the left edge) will Q appear?',
       r'$t=\dfrac{2\times1.70}{340}=10$ ms，即 P 後 5.0 格，在第 %s 格 \quad 1' % sf(xE2, 2),
       r'$t=\dfrac{2\times1.70}{340}=10$ ms, i.e. 5.0 div after P, at division %s \quad 1' % sf(xE2, 2), '1')],
    **figs(cro, [(xP, 2.2, 'P'), (xE, 1.2, 'Q')], '2 ms')))

# SQ29 難：深度計的預設聲速
vs, va, dr = 1500, 1480, 600
t = 2 * dr / vs
da = va * t / 2
Q.append(sq(3,
    r'一部深度計假設海水中的聲速為 1500 m s$^{-1}$，由回聲時間計算船下的水深。在某處它顯示水深為 600 m。後來發現該處海水較冷，聲速實際為 1480 m s$^{-1}$。',
    r'A depth meter assumes that the speed of sound in sea water is 1500 m s$^{-1}$ and calculates the depth below the ship from the echo time. At a certain place it displays a depth of 600 m. It is later found that the water there is colder, and the actual speed of sound is 1480 m s$^{-1}$.',
    [P(2, 3, r'求深度計量得的回聲時間。', r'Find the echo time measured by the depth meter.',
       r'$t=\dfrac{2\times600}{1500}$ \quad 1M\\$=%s$ s \quad 1A' % sf(t, 3), r'$t=\dfrac{2\times600}{1500}$ \quad 1M\\$=%s$ s \quad 1A' % sf(t, 3), '1M+1A'),
     P(1, 2, r'求該處的實際水深。', r'Find the actual depth there.',
       r'$\dfrac{1480\times%s}{2}=%s$ m \quad 1A' % (sf(t, 3), sf(da, 3)), r'$\dfrac{1480\times%s}{2}=%s$ m \quad 1A' % (sf(t, 3), sf(da, 3)), '1A'),
     P(1, 2, r'不用計算，解釋為何深度計顯示的數值偏大。', r'Without calculation, explain why the reading of the depth meter is too large.',
       r'實際聲速較慢，在同一段回聲時間內聲音走的距離較短，但深度計用較大的聲速計算 \quad 1',
       r'The actual speed is lower, so in the same echo time the sound travels a shorter distance, but the meter calculates with a larger speed \quad 1', '1')]))

# SQ30 易：山洞
t = 0.15
d = V * t / 2
t5 = 2 * 5.0 / V
Q.append(sq(1,
    r'一名探險者在山洞內大叫，0.15 s 後聽到由前方石壁反射的回聲。空氣中的聲速為 340 m s$^{-1}$。人耳要清楚分辨原來的聲音與回聲，兩者最少要相隔 0.10 s。',
    r'An explorer in a cave shouts and hears the echo from the rock wall ahead 0.15 s later. The speed of sound in air is 340 m s$^{-1}$. The human ear can distinguish an echo from the original sound only if they are at least 0.10 s apart.',
    [P(2, 3, r'求探險者與石壁的距離。', r'Find the distance between the explorer and the rock wall.',
       r'$d=\dfrac{340\times0.15}{2}$ \quad 1M\\$=%s$ m \quad 1A' % sf(d, 3), r'$d=\dfrac{340\times0.15}{2}$ \quad 1M\\$=%s$ m \quad 1A' % sf(d, 3), '1M+1A'),
     P(2, 3, r'在山洞較窄的部分，石壁只在 5.0 m 外。解釋為何探險者在那裏大叫時聽不到清楚的回聲。', r'In a narrower part of the cave, the rock wall is only 5.0 m away. Explain why the explorer hears no distinct echo when shouting there.',
       r'回聲時間 $=\dfrac{2\times5.0}{340}=%s$ s \quad 1M\\少於 0.10 s，人耳不能把回聲與原來的聲音分辨開 \quad 1' % sf(t5, 2),
       r'Echo time $=\dfrac{2\times5.0}{340}=%s$ s \quad 1M\\This is less than 0.10 s, so the ear cannot separate the echo from the original sound \quad 1' % sf(t5, 2), '1M+1')]))

# =====================================================================
# S（短計算）
# =====================================================================

def s2(diff, marks, zh, en, az, ae):
    return s(diff, marks, 3 if marks == 2 else 4, zh, en, az, ae)


# S1 易
t = 0.50
d = V * t / 2
Q.append(s2(1, 2,
    r'一名學生向一個深坑大叫，0.50 s 後聽到由坑底反射的回聲。空氣中的聲速為 340 m s$^{-1}$。求坑的深度。',
    r'A student shouts into a deep pit and hears the echo from the bottom 0.50 s later. The speed of sound in air is 340 m s$^{-1}$. Find the depth of the pit.',
    r'$d=\dfrac{340\times0.50}{2}$ \quad 1M\\$=%s$ m \quad 1A' % sf(d, 2),
    r'$d=\dfrac{340\times0.50}{2}$ \quad 1M\\$=%s$ m \quad 1A' % sf(d, 2)))

# S2 易
t, v = 0.24, 1500
d = v * t / 2
Q.append(s2(1, 2,
    r'一艘遊艇的回聲測深儀垂直向下發出超聲波脈衝，0.24 s 後收到海床的回聲。海水中的聲速為 1500 m s$^{-1}$。求測深儀下面的海深。',
    r'The echo sounder of a yacht sends an ultrasonic pulse vertically downwards and receives the echo from the sea bed 0.24 s later. The speed of sound in sea water is 1500 m s$^{-1}$. Find the depth of the sea below the echo sounder.',
    r'$d=\dfrac{1500\times0.24}{2}$ \quad 1M\\$=%s$ m \quad 1A' % sf(d, 3),
    r'$d=\dfrac{1500\times0.24}{2}$ \quad 1M\\$=%s$ m \quad 1A' % sf(d, 3)))

# S3 易
d, t = 102, 0.60
v = 2 * d / t
Q.append(s2(1, 2,
    r'一名學生站在一幢大廈前 102 m 處拍手，用咪高峰及電子計時器量得由拍手至收到回聲的時間為 0.60 s。求空氣中的聲速。',
    r'A student stands 102 m in front of a building and claps. Using a microphone and an electronic timer, the time between the clap and the echo is found to be 0.60 s. Find the speed of sound in air.',
    r'$v=\dfrac{2d}{t}=\dfrac{2\times102}{0.60}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % sf(v, 3),
    r'$v=\dfrac{2d}{t}=\dfrac{2\times102}{0.60}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % sf(v, 3)))

# S4 易
t = 3.0
d = V * t
Q.append(s2(1, 2,
    r'一名行山人士看見遠處閃電，3.0 s 後聽到雷聲。空氣中的聲速為 340 m s$^{-1}$，光傳播的時間可略去不計。求閃電與他的距離。',
    r'A hiker sees a distant lightning flash and hears the thunder 3.0 s later. The speed of sound in air is 340 m s$^{-1}$ and the travel time of light is negligible. Find the distance of the lightning from him.',
    r'雷聲直接傳來，不用除以 2：$d=340\times3.0$ \quad 1M\\$=%s$ m \quad 1A' % sf(d, 3),
    r'The thunder comes directly, so do not divide by 2: $d=340\times3.0$ \quad 1M\\$=%s$ m \quad 1A' % sf(d, 3)))

# S5 易
d = 221
t = 2 * d / V
Q.append(s2(1, 2,
    r'一艘渡輪停在一道海堤前 221 m 處鳴笛。空氣中的聲速為 340 m s$^{-1}$。鳴笛後多久船上的人聽到由海堤反射的回聲？',
    r'A ferry stops 221 m in front of a sea wall and sounds its horn. The speed of sound in air is 340 m s$^{-1}$. How long after the horn do the people on board hear the echo from the sea wall?',
    r'$t=\dfrac{2\times221}{340}$ \quad 1M\\$=%s$ s \quad 1A' % sf(t, 2),
    r'$t=\dfrac{2\times221}{340}$ \quad 1M\\$=%s$ s \quad 1A' % sf(t, 2)))

# S6 中
v, t = 6400, 10e-6
d = v * t / 2
Q.append(s2(2, 2,
    r'超聲波探頭貼在一塊鋁塊的頂面，垂直向下發出脈衝，10 $\mu$s 後收到由鋁塊底面反射的回聲。超聲波在鋁中的速率為 6400 m s$^{-1}$。求鋁塊的高度（以 mm 表示）。',
    r'An ultrasonic probe on the top face of an aluminium block sends a pulse vertically downwards and receives the echo from the bottom face 10 $\mu$s later. The speed of ultrasound in aluminium is 6400 m s$^{-1}$. Find the height of the block in mm.',
    r'$d=\dfrac{6400\times10\times10^{-6}}{2}$ \quad 1M\\$=%s$ m $=%s$ mm \quad 1A' % (sf(d, 2), sf(d * 1e3, 2)),
    r'$d=\dfrac{6400\times10\times10^{-6}}{2}$ \quad 1M\\$=%s$ m $=%s$ mm \quad 1A' % (sf(d, 2), sf(d * 1e3, 2))))

# S7 中
v, d = 1500, 22.5
t = 2 * d / v
Q.append(s2(2, 2,
    r'一部水底機械人用聲納探測前方 22.5 m 處的一段水管。海水中的聲速為 1500 m s$^{-1}$。機械人在發出脈衝後多久收到水管的回聲？以 ms 表示答案。',
    r'An underwater robot uses sonar to detect a pipe 22.5 m in front of it. The speed of sound in sea water is 1500 m s$^{-1}$. How long after sending a pulse does the robot receive the echo from the pipe? Give the answer in ms.',
    r'$t=\dfrac{2\times22.5}{1500}$ \quad 1M\\$=%s$ s $=%s$ ms \quad 1A' % (sf(t, 2), sf(t * 1e3, 2)),
    r'$t=\dfrac{2\times22.5}{1500}$ \quad 1M\\$=%s$ s $=%s$ ms \quad 1A' % (sf(t, 2), sf(t * 1e3, 2))))

# S8 中
dAB, t = 2.55, 7.5e-3
v = dAB / t
Q.append(s2(2, 2,
    r'兩個咪高峰相距 2.55 m，與聲源在同一直線上，並接到電子計時器。聲音到達第一個咪高峰時計時器開始計時，到達第二個咪高峰時停止計時。計時器的讀數為 7.5 ms。求空氣中的聲速。',
    r'Two microphones 2.55 m apart are in a straight line with a sound source and are connected to an electronic timer. The timer starts when the sound reaches the first microphone and stops when it reaches the second. The timer reads 7.5 ms. Find the speed of sound in air.',
    r'聲音由一個咪高峰直接傳到另一個，不是回聲：$v=\dfrac{2.55}{7.5\times10^{-3}}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % sf(v, 3),
    r'The sound travels directly from one microphone to the other; it is not an echo: $v=\dfrac{2.55}{7.5\times10^{-3}}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % sf(v, 3)))

# S9 中
d, N, T = 85, 25, 12.5
t = T / N
v = 2 * d / t
Q.append(s2(2, 2,
    r'一名學生站在大牆前 85 m 處連續拍手，使每一下拍手聲都與上一下拍手的回聲同時出現。他的同學量得 25 個拍手間隔共歷時 12.5 s。求空氣中的聲速。',
    r'A student stands 85 m in front of a large wall and claps repeatedly so that each clap coincides with the echo of the previous clap. His classmate finds that 25 intervals between claps take 12.5 s. Find the speed of sound in air.',
    r'每個間隔 $t=\dfrac{12.5}{25}=%s$ s \quad 1M\\$v=\dfrac{2\times85}{%s}=%s$ m s$^{-1}$ \quad 1A' % (sf(t, 2), sf(t, 2), sf(v, 3)),
    r'Each interval $t=\dfrac{12.5}{25}=%s$ s \quad 1M\\$v=\dfrac{2\times85}{%s}=%s$ m s$^{-1}$ \quad 1A' % (sf(t, 2), sf(t, 2), sf(v, 3))))

# S10 中
tb, n = 0.5e-3, 3.5
t = tb * n
d = V * t / 2
Q.append(s2(2, 2,
    r'一部相機用超聲波測距器量度與拍攝對象的距離。測距器發出的脈衝及由對象反射的回聲都顯示在示波器上，時基為 0.5 ms／格，回聲在發出的脈衝後 3.5 格出現。空氣中的聲速為 340 m s$^{-1}$。求相機與拍攝對象的距離。',
    r'A camera uses an ultrasonic rangefinder to measure the distance to its subject. The emitted pulse and the echo from the subject are both displayed on a CRO. The time base is 0.5 ms/div and the echo appears 3.5 div after the emitted pulse. The speed of sound in air is 340 m s$^{-1}$. Find the distance between the camera and the subject.',
    r'$t=3.5\times0.5=1.75$ ms \quad 1M\\$d=\dfrac{340\times1.75\times10^{-3}}{2}=%s$ m \quad 1A' % sf(d, 2),
    r'$t=3.5\times0.5=1.75$ ms \quad 1M\\$d=\dfrac{340\times1.75\times10^{-3}}{2}=%s$ m \quad 1A' % sf(d, 2)))

# S11 中
v, tmin = 330, 0.10
dmin = v * tmin / 2
Q.append(s2(2, 2,
    r'在一個寒冷的早上，空氣中的聲速為 330 m s$^{-1}$。人耳要清楚分辨原來的聲音與回聲，兩者最少要相隔 0.10 s。當天要聽到清楚的回聲，人與反射面最少要相距多遠？',
    r'On a cold morning the speed of sound in air is 330 m s$^{-1}$. The human ear can distinguish an echo from the original sound only if they are at least 0.10 s apart. On that morning, what is the minimum distance between a person and a reflecting surface for a distinct echo to be heard?',
    r'$2d=330\times0.10$ \quad 1M\\$d=%s$ m \quad 1A' % sf(dmin, 3),
    r'$2d=330\times0.10$ \quad 1M\\$d=%s$ m \quad 1A' % sf(dmin, 3)))

# S12 中
v, t1, t2 = 1500, 0.30, 0.38
dd = v * (t2 - t1) / 2
Q.append(s2(2, 2,
    r'一艘船駛過一條海底峽谷。在峽谷邊時，聲納回聲在發出脈衝後 0.30 s 收到；在峽谷正上方時，回聲在 0.38 s 後收到。海水中的聲速為 1500 m s$^{-1}$。求峽谷底比峽谷邊的海床深多少。',
    r'A ship sails over an undersea canyon. At the edge of the canyon, the sonar echo is received 0.30 s after the pulse is sent; directly above the canyon, it is received 0.38 s after. The speed of sound in sea water is 1500 m s$^{-1}$. Find how much deeper the floor of the canyon is than the sea bed at the edge.',
    r'相差 $=\dfrac{1500\times(0.38-0.30)}{2}$ \quad 1M\\$=%s$ m \quad 1A' % sf(dd, 2),
    r'Difference $=\dfrac{1500\times(0.38-0.30)}{2}$ \quad 1M\\$=%s$ m \quad 1A' % sf(dd, 2)))

# S13 中
t = 2.5
d = V * t
Q.append(s2(2, 2,
    r'一艘船上的接收器同時接收由岸上發出的無線電訊號及聲音訊號（兩者同時發出）。聲音訊號比無線電訊號遲 2.5 s 到達。空氣中的聲速為 340 m s$^{-1}$。求船與岸上發射站的距離。',
    r'A receiver on a ship picks up a radio signal and a sound signal sent out at the same time from a station on shore. The sound signal arrives 2.5 s after the radio signal. The speed of sound in air is 340 m s$^{-1}$. Find the distance between the ship and the station.',
    r'無線電波的傳播時間可略去 \quad 1M\\$d=340\times2.5=%s$ m \quad 1A' % sf(d, 3),
    r'The travel time of the radio waves is negligible \quad 1M\\$d=340\times2.5=%s$ m \quad 1A' % sf(d, 3)))

# S14 中
d = 150
t = d / V
Q.append(s2(2, 2,
    r'在一場賽跑中，計時員站在離發令員 150 m 的地方，聽到槍聲才按下秒錶。空氣中的聲速為 340 m s$^{-1}$。他量得的時間比實際短了多少？',
    r'In a race, a timekeeper stands 150 m from the starter and starts the stopwatch on hearing the gun. The speed of sound in air is 340 m s$^{-1}$. By how much is his measured time shorter than the actual time?',
    r'$t=\dfrac{150}{340}$ \quad 1M\\$=%s$ s \quad 1A' % sf(t, 2),
    r'$t=\dfrac{150}{340}$ \quad 1M\\$=%s$ s \quad 1A' % sf(t, 2)))

# S15 中
v, t1, t2 = 1540, 30e-6, 82e-6
th = v * (t2 - t1) / 2
Q.append(s2(2, 2,
    r'超聲波掃描時，探測器在發出脈衝後 30 $\mu$s 及 82 $\mu$s 分別收到由肝臟前表面及後表面反射的回聲。超聲波在軟組織中的速率為 1540 m s$^{-1}$。求肝臟在這個方向上的厚度（以 cm 表示）。',
    r'In an ultrasound scan, echoes from the front and back surfaces of the liver are received 30 $\mu$s and 82 $\mu$s after the pulse is sent. The speed of ultrasound in soft tissue is 1540 m s$^{-1}$. Find the thickness of the liver in this direction, in cm.',
    r'時間差 $=82-30=52\ \mu$s \quad 1M\\厚度 $=\dfrac{1540\times52\times10^{-6}}{2}=%s$ m $=%s$ cm \quad 1A' % (sf(th, 2), sf(th * 100, 2)),
    r'Time difference $=82-30=52\ \mu$s \quad 1M\\Thickness $=\dfrac{1540\times52\times10^{-6}}{2}=%s$ m $=%s$ cm \quad 1A' % (sf(th, 2), sf(th * 100, 2))))

# S16 中：潛艇同時向上及向下發出脈衝
tu, td, v = 0.040, 0.10, 1500
hu, hd = v * tu / 2, v * td / 2
d = hu + hd
assert sf(hu, 2) == '30' and sf(hd, 2) == '75' and sf(d, 3) == '105'
Q.append(s2(2, 2,
    r'一艘靜止的潛艇同時垂直向上及垂直向下各發出一個聲納脈衝，0.040 s 後收到由海面反射的回聲，0.10 s 後收到由海床反射的回聲。海水中的聲速為 1500 m s$^{-1}$。求該處海水的深度（由海面至海床）。',
    r'A stationary submarine sends one sonar pulse vertically upwards and one vertically downwards at the same time. The echo from the sea surface is received 0.040 s later and the echo from the sea bed 0.10 s later. The speed of sound in sea water is 1500 m s$^{-1}$. Find the depth of the sea there (from the sea surface to the sea bed).',
    r'潛艇至海面 $=\dfrac{1500\times0.040}{2}=%s$ m；潛艇至海床 $=\dfrac{1500\times0.10}{2}=%s$ m \quad 1M\\深度 $=%s+%s=%s$ m \quad 1A' % (sf(hu, 2), sf(hd, 2), sf(hu, 2), sf(hd, 2), sf(d, 3)),
    r'Submarine to sea surface $=\dfrac{1500\times0.040}{2}=%s$ m; submarine to sea bed $=\dfrac{1500\times0.10}{2}=%s$ m \quad 1M\\Depth $=%s+%s=%s$ m \quad 1A' % (sf(hu, 2), sf(hd, 2), sf(hu, 2), sf(hd, 2), sf(d, 3))))

# S17 中
W, a = 102, 34
dt = 2 * ((W - a) - a) / V
Q.append(s2(2, 2,
    r'兩幅互相平行的大牆相距 102 m。一名學生站在兩牆之間、離其中一幅牆 34 m 處拍手一下。空氣中的聲速為 340 m s$^{-1}$。他聽到的頭兩個回聲相隔多久？',
    r'Two large parallel walls are 102 m apart. A student stands between them, 34 m from one wall, and claps once. The speed of sound in air is 340 m s$^{-1}$. What is the time interval between the first two echoes he hears?',
    r'與另一幅牆相距 68 m；$\Delta t=\dfrac{2\times68}{340}-\dfrac{2\times34}{340}$ \quad 1M\\$=%s$ s \quad 1A' % sf(dt, 2),
    r'He is 68 m from the other wall; $\Delta t=\dfrac{2\times68}{340}-\dfrac{2\times34}{340}$ \quad 1M\\$=%s$ s \quad 1A' % sf(dt, 2)))

# S18 難
u, t = 12, 1.5
d0 = (V + u) * t / 2
Q.append(s2(3, 3,
    r'一輛巴士以 12 m s$^{-1}$ 的穩定速率駛向一道垂直的隧道口石壁。司機響號一下，1.5 s 後聽到回聲。空氣中的聲速為 340 m s$^{-1}$。求響號時巴士與石壁的距離。',
    r'A bus moves at a steady speed of 12 m s$^{-1}$ towards the vertical rock face above a tunnel entrance. The driver sounds the horn once and hears the echo 1.5 s later. The speed of sound in air is 340 m s$^{-1}$. Find the distance between the bus and the rock face when the horn was sounded.',
    r'聲音走的距離 + 巴士走的距離 $=2d$ \quad 1M\\$2d=340\times1.5+12\times1.5=%s$ m \quad 1M\\$d=%s$ m \quad 1A' % (sf(2 * d0, 3), sf(d0, 3)),
    r'Distance travelled by sound + distance travelled by bus $=2d$ \quad 1M\\$2d=340\times1.5+12\times1.5=%s$ m \quad 1M\\$d=%s$ m \quad 1A' % (sf(2 * d0, 3), sf(d0, 3))))

# S19 難
g, d = 9.81, 20
tf = math.sqrt(2 * d / g)
tsd = d / V
Q.append(s2(3, 3,
    r'一名學生把一塊石頭由一道橋上靜止釋放，石頭落入 20 m 下的河面。空氣中的聲速為 340 m s$^{-1}$，$g=9.81$ m s$^{-2}$，空氣阻力可略去不計。由釋放石頭至學生聽到石頭落水的聲音需時多少？',
    r'A student releases a stone from rest on a bridge and it falls into the river 20 m below. The speed of sound in air is 340 m s$^{-1}$, $g=9.81$ m s$^{-2}$ and air resistance is negligible. How long is it from releasing the stone to hearing it hit the water?',
    r'落下時間：$20=\dfrac12(9.81)t^2$，$t=%s$ s \quad 1M\\聲音傳上來：$\dfrac{20}{340}=%s$ s \quad 1M\\總時間 $=%s$ s \quad 1A' % (sf(tf, 3), sf(tsd, 3), sf(tf + tsd, 3)),
    r'Falling time: $20=\dfrac12(9.81)t^2$, $t=%s$ s \quad 1M\\Sound coming up: $\dfrac{20}{340}=%s$ s \quad 1M\\Total time $=%s$ s \quad 1A' % (sf(tf, 3), sf(tsd, 3), sf(tf + tsd, 3))))

# S20 難
vw, d = 1500, 510
dt = d / V - d / vw
Q.append(s2(3, 3,
    r'一艘船在海上鳴響汽笛，汽笛的聲音同時經空氣及經海水傳到 510 m 外一名浮在海面、頭部一半浸在水中的潛水員。空氣中及海水中的聲速分別為 340 m s$^{-1}$ 及 1500 m s$^{-1}$。潛水員聽到的兩下聲音相隔多久？',
    r'A ship sounds its horn at sea. The sound reaches a diver 510 m away, floating with his head half under water, through both the air and the sea water. The speeds of sound in air and in sea water are 340 m s$^{-1}$ and 1500 m s$^{-1}$ respectively. What is the time interval between the two sounds heard by the diver?',
    r'經空氣：$\dfrac{510}{340}=%s$ s \quad 1M\\經海水：$\dfrac{510}{1500}=%s$ s \quad 1M\\相隔 $=%s$ s \quad 1A' % (sf(d / V, 3), sf(d / vw, 3), sf(dt, 3)),
    r'Through air: $\dfrac{510}{340}=%s$ s \quad 1M\\Through sea water: $\dfrac{510}{1500}=%s$ s \quad 1M\\Interval $=%s$ s \quad 1A' % (sf(d / V, 3), sf(d / vw, 3), sf(dt, 3))))


# ---------------- 自我檢查 ----------------
def _selfcheck():
    from collections import Counter
    for opts, cor, let in CHECK:
        assert opts['ABCD'.index(let)] == cor, (opts, cor, let)
        assert len(set(opts)) == 4, opts
    for q in Q:
        assert q['topic'] in TOPICS
        if q['kind'] == 'MC':
            for k in ('opts', 'opts_zh', 'opts_en'):
                if k in q:
                    assert len(set(q[k])) == 4, q[k]
            assert q['answer'] in 'ABCD'
        if q['kind'] == 'SQ':
            assert 2 <= sum(p['marks'] for p in q['parts']) <= 8, q['zh'][:30]
            assert 2 <= len(q['parts']) <= 4
        if q['kind'] == 'S':
            assert 2 <= q['marks'] <= 3
    cnt = Counter((q['topic'], q['kind']) for q in Q)
    assert cnt == {('echo', 'MC'): 50, ('echo', 'SQ'): 30, ('echo', 'S'): 20}, cnt
    dd = Counter(q['diff'] for q in Q)
    assert len(Q) == 100 and 25 <= dd[1] <= 35 and 45 <= dd[2] <= 55 and 15 <= dd[3] <= 25, dd
    ans = Counter(q['answer'] for q in Q if q['kind'] == 'MC')
    assert all(10 <= ans[k] <= 15 for k in 'ABCD'), ans
    return dd, ans


_selfcheck()
