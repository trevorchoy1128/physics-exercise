# B2 新題（批次 B2-b7）：量度加速度及 g 的實驗；自由落體與垂直上拋；兩段運動及追及（綜合題及難題）
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import math, random

TOPICS = {'exp': {'zh': '量度加速度及 g 的實驗', 'en': 'Measuring acceleration and g'},
          'free': {'zh': '自由落體與垂直上拋', 'en': 'Free fall and vertical projection'},
          'two': {'zh': '兩段運動及追及', 'en': 'Two-stage motion and chasing'}}
T = 'exp'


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


def g(x):
    s = ('%.6f' % x).rstrip('0').rstrip('.')
    return '0' if s in ('-0', '') else s


def mn(x):
    """負數用真正的減號（數學模式內）。"""
    return x


# ---------------- v–t 計算 ----------------
def vat(pts, t):
    for (t1, v1), (t2, v2) in zip(pts, pts[1:]):
        if t1 <= t <= t2 and t2 > t1:
            return v1 + (v2 - v1) * (t - t1) / (t2 - t1)
    raise ValueError(t)


def _cut(pts, ta, tb):
    out = [(ta, vat(pts, ta))]
    for t, v in pts:
        if ta < t < tb:
            out.append((t, v))
    out.append((tb, vat(pts, tb)))
    return out


def disp(pts, ta=None, tb=None):
    """折線 v–t 圖在 [ta,tb] 的有向面積。"""
    ta = pts[0][0] if ta is None else ta
    tb = pts[-1][0] if tb is None else tb
    p = _cut(pts, ta, tb)
    return sum((t2 - t1) * (v1 + v2) / 2 for (t1, v1), (t2, v2) in zip(p, p[1:]))


def dist(pts, ta=None, tb=None):
    ta = pts[0][0] if ta is None else ta
    tb = pts[-1][0] if tb is None else tb
    p = _cut(pts, ta, tb)
    tot = 0.0
    for (t1, v1), (t2, v2) in zip(p, p[1:]):
        if v1 * v2 < 0:
            tc = t1 + (t2 - t1) * v1 / (v1 - v2)
            tot += abs(v1) * (tc - t1) / 2 + abs(v2) * (t2 - tc) / 2
        else:
            tot += abs((t2 - t1) * (v1 + v2) / 2)
    return tot


# ---------------- 圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round,line join=round]'
END = r'\end{tikzpicture}'
TL = r'$t$ / s'
VL = r'$v$ / m s$^{-1}$'
SL = r'$s$ / m'
AL = r'$a$ / m s$^{-2}$'


def graph(xmax, xmaj, ymin, ymax, ymaj, curves, xlab=TL, ylab=VL, u=0.8, uy=None, grid=False, minor=2,
          labels=(), guides=(), xt=None, yt=None, ticks=True, extra='', xlp='below'):
    """線圖。grid=True 時兩軸每主格同為 u cm（正方形格）。x 軸畫在 y = 0。
    curves: [(點列, 選項)]；labels: [(x, y, 文字, 位置)]；guides: [(x, y)] 由點到兩軸的虛線。
    xt / yt：只標這些刻度值（None = 每個主刻度）。"""
    uy = u if (uy is None or grid) else uy
    nx = round(xmax / xmaj)
    j0, j1 = round(ymin / ymaj), round(ymax / ymaj)
    X = lambda v: v / xmaj * u
    Y = lambda v: v / ymaj * uy
    b = PIC
    if grid:
        s = u / minor
        b += r'\draw[gray!35,line width=0.2pt,step=%.4f] (0,%.4f) grid (%.4f,%.4f);' % (s, Y(ymin), X(xmax), Y(ymax))
        b += r'\draw[gray!70,line width=0.35pt,step=%.4f] (0,%.4f) grid (%.4f,%.4f);' % (u, Y(ymin), X(xmax), Y(ymax))
    b += r'\draw[-{Stealth[length=2mm]}] (0,0) -- (%.3f,0) node[right] {%s};' % (X(xmax) + 0.5, xlab)
    b += r'\draw[-{Stealth[length=2mm]}] (0,%.3f) -- (0,%.3f) node[above] {%s};' % (min(Y(ymin), 0), Y(ymax) + 0.5, ylab)
    if ticks:
        xs = xt if xt is not None else [i * xmaj for i in range(1, nx + 1)]
        for x in xs:
            if ymin < 0:
                b += r'\draw (%.3f,0.06) -- (%.3f,-0.06); \node[below,inner sep=2pt] at (%.3f,%.3f) {%s};' % (X(x), X(x), X(x), Y(ymin), g(x))
            else:
                b += r'\draw (%.3f,0) -- ++(0,-0.08) node[%s,inner sep=2pt] {%s};' % (X(x), xlp, g(x))
        ys = yt if yt is not None else [j * ymaj for j in range(j0, j1 + 1) if j != 0]
        for y in ys:
            b += r'\draw (0,%.3f) -- ++(-0.08,0) node[left,inner sep=2pt] {%s};' % (Y(y), ('$-$' + g(-y)) if y < 0 else g(y))
    b += r'\node[%s,inner sep=2pt] at (0,0) {0};' % ('left' if ymin < 0 else 'below left')
    for x, y in guides:
        b += r'\draw[dashed,gray] (%.3f,0) -- (%.3f,%.3f) -- (0,%.3f);' % (X(x), X(x), Y(y), Y(y))
    for pts, opt in curves:
        b += r'\draw[%s] %s;' % (opt, ' -- '.join('(%.3f,%.3f)' % (X(x), Y(y)) for x, y in pts))
    for x, y, t, pos in labels:
        b += r'\node[%s] at (%.3f,%.3f) {%s};' % (pos, X(x), Y(y), t)
    return b + extra + END


def smooth(f, t0, t1, n=40):
    return [(t0 + (t1 - t0) * i / n, f(t0 + (t1 - t0) * i / n)) for i in range(n + 1)]


def mini(ox, oy, ylab, curves, cap, w=2.6, h=1.7, ymin=0.0, xlab='$t$', marks=()):
    """選擇題用的小線圖（不標數值）。curves 坐標為 0–1（y 可負，ymin 為 y 的最小值，比例 0–1 對 h）。"""
    s = ''
    y0 = oy + (-ymin) * h / (1 - ymin) if ymin < 0 else oy
    sc = h / (1 - ymin) if ymin < 0 else h
    s += r'\draw[-{Stealth[length=1.6mm]}] (%.3f,%.3f) -- (%.3f,%.3f) node[right,inner sep=1pt] {%s};' % (ox, y0, ox + w, y0, xlab)
    s += r'\draw[-{Stealth[length=1.6mm]}] (%.3f,%.3f) -- (%.3f,%.3f) node[above,inner sep=1pt] {%s};' % (ox, oy, ox, oy + h + 0.15, ylab)
    s += r'\node[below left,inner sep=1pt] at (%.3f,%.3f) {0};' % (ox, y0)
    for pts, opt in curves:
        s += r'\draw[%s] %s;' % (opt, ' -- '.join('(%.3f,%.3f)' % (ox + x * (w - 0.3), y0 + y * sc) for x, y in pts))
    for x, y, t, pos in marks:
        s += r'\node[%s,font=\footnotesize] at (%.3f,%.3f) {%s};' % (pos, ox + x * (w - 0.3), y0 + y * sc, t)
    s += r'\node[font=\bfseries] at (%.3f,%.3f) {%s};' % (ox + w / 2 - 0.1, oy - 0.45 - (y0 - oy) * 0, cap)
    return s


def panel4(items, top=''):
    """items: 四個 (ylab, curves, 選項 dict) 依 A–D 排列成 2×2。top：畫在上方的額外 TikZ。"""
    b = PIC + top
    pos = [(0, 0), (4.0, 0), (0, -3.2), (4.0, -3.2)]
    for (ylab, curves, kw), (ox, oy), c in zip(items, pos, 'ABCD'):
        b += mini(ox, oy, ylab, curves, c, **kw)
    return b + END


def table(rows, hw=2.4, cw=1.2, rh=0.62):
    ncol = len(rows[0][1]) + 1
    Wd = hw + (ncol - 1) * cw
    H = rh * len(rows)
    b = PIC + r'\draw (0,0) rectangle (%.2f,%.2f);' % (Wd, -H)
    for r in range(1, len(rows)):
        b += r'\draw (0,%.2f) -- (%.2f,%.2f);' % (-r * rh, Wd, -r * rh)
    for c in range(ncol - 1):
        x = hw + c * cw
        b += r'\draw (%.2f,0) -- (%.2f,%.2f);' % (x, x, -H)
    for r, (h, vals) in enumerate(rows):
        y = -(r + 0.5) * rh
        b += r'\node[text height=1.6ex,text depth=0.4ex] at (%.2f,%.2f) {%s};' % (hw / 2, y, h)
        for c, v in enumerate(vals):
            b += r'\node[text height=1.6ex,text depth=0.4ex] at (%.2f,%.2f) {%s};' % (hw + (c + 0.5) * cw, y, v)
    return b + END


# ---------------- 題目 helper ----------------
CHECK = []
NUM = {}
CNT = {c: 0 for c in 'ABCD'}
_rnd = random.Random(2707)


def _pick():
    m = min(CNT.values())
    return _rnd.choice([k for k in 'ABCD' if CNT[k] == m])


def mc(diff, zh, en, correct, wrong, why_zh, why_en, letter=None, **kw):
    """correct / wrong 可以是字串或 (中, 英)。why 內 @1 @2 @3 換成三個錯誤選項的字母。"""
    letter = letter or _pick()
    CNT[letter] += 1
    pos = 'ABCD'.index(letter)
    opts = list(wrong)
    opts.insert(pos, correct)
    wl = [c for c in 'ABCD' if c != letter]
    for i, c in enumerate(wl):
        why_zh = why_zh.replace('@%d' % (i + 1), c)
        why_en = why_en.replace('@%d' % (i + 1), c)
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


ST = {'1': ('只有 (1)', '(1) only'), '2': ('只有 (2)', '(2) only'), '3': ('只有 (3)', '(3) only'),
      '12': ('只有 (1) 和 (2)', '(1) and (2) only'), '13': ('只有 (1) 和 (3)', '(1) and (3) only'),
      '23': ('只有 (2) 和 (3)', '(2) and (3) only'), '123': ('(1)、(2) 和 (3)', '(1), (2) and (3)')}
_ORD = ['1', '2', '3', '12', '13', '23', '123']


def mcs(diff, zh, en, cor, wrong, why_zh, why_en, **kw):
    """判斷題：四個選項按 (1)…(1)(2)(3) 次序排列。"""
    keys = sorted([cor] + list(wrong), key=_ORD.index)
    letter = 'ABCD'[keys.index(cor)]
    CNT[letter] += 1
    opts = [ST[k] for k in keys]
    d = {'kind': 'MC', 'diff': diff, 'topic': T, 'zh': zh, 'en': en, 'answer': letter,
         'why_zh': why_zh, 'why_en': why_en,
         'opts_zh': [o[0] for o in opts], 'opts_en': [o[1] for o in opts]}
    CHECK.append((d['opts_zh'], ST[cor][0], letter))
    CHECK.append((d['opts_en'], ST[cor][1], letter))
    d.update(kw)
    return d


def mcg(diff, zh, en, cor_panel, wrong_panels, why_zh, why_en, top='', **kw):
    """選圖題：四幅小圖 A–D，正確圖放在抽到的字母位置。why 內 @1 @2 @3 為錯誤圖字母。"""
    letter = _pick()
    pos = 'ABCD'.index(letter)
    items = list(wrong_panels)
    items.insert(pos, cor_panel)
    fig = panel4(items, top)
    return mc(diff, zh, en, letter, [c for c in 'ABCD' if c != letter], why_zh, why_en, letter=letter, fig=fig, **kw)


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


def ms(x):
    """數值加單位 m s^-1 的 LaTeX 片段（不含 $）。"""
    return x


U = r'm s$^{-1}$'
U2 = r'm s$^{-2}$'
Q = []

# ---------------- 本批次的圖 ----------------
def both(fn, *a, **k):
    """回傳 {'fig_zh':…, 'fig_en':…}。fn(lang, …) 畫圖。"""
    return {'fig_zh': fn('zh', *a, **k), 'fig_en': fn('en', *a, **k)}


def tblfig(lang, rz, re_, **k):
    return table(rz if lang == 'zh' else re_, **k)


def tape_body(xs, y=0.0, k=0.35, pad=0.8, h=0.5, x0=0.0):
    a, b = xs[0] - pad, xs[-1] + pad
    s = r'\draw[line width=0.5pt] (%.3f,%.3f) rectangle (%.3f,%.3f);' % (x0 + a * k, y - h / 2, x0 + b * k, y + h / 2)
    for x in xs:
        s += r'\fill (%.3f,%.3f) circle (0.045);' % (x0 + x * k, y)
    return s


def tapes4(sets, k=0.32):
    """四條紙帶 A–D（由上而下）。"""
    s = PIC
    for i, (c, xs) in enumerate(zip('ABCD', sets)):
        y = -i * 0.85
        s += r'\node[font=\bfseries] at (-0.6,%.3f) {%s};' % (y, c)
        s += tape_body(xs, y, k=k, pad=0.6, h=0.42)
    return s + END


def tape_secs(lang, xs, secs, k=0.35, note=None):
    """紙帶，下面用括號標出各段長度。secs: [(i0, i1, 文字)] 以點的序號表示。"""
    s = PIC + tape_body(xs, 0, k=k)
    for i0, i1, t in secs:
        xa, xb = xs[i0] * k, xs[i1] * k
        s += r'\draw[line width=0.4pt] (%.3f,-0.35) -- (%.3f,-0.45) -- (%.3f,-0.45) -- (%.3f,-0.35);' % (xa, xa, xb, xb)
        s += r'\node[below,font=\footnotesize] at (%.3f,-0.45) {%s};' % ((xa + xb) / 2, t)
    if note:
        s += r'\node[above,font=\footnotesize] at (%.3f,0.3) {%s};' % (xs[0] * k, note[0] if lang == 'zh' else note[1])
    return s + END


def lightgate(x, y, ang=0, lab=None, lpos='above'):
    """光閘（側視）：直立支架，(x, y) 為支架底部（在跑道上）；光束高度在 y+0.62。ang 不用。"""
    s = r'\draw[line width=0.6pt,fill=gray!25] (%.3f,%.3f) rectangle (%.3f,%.3f);' % (x - 0.09, y, x + 0.09, y + 1.05)
    s += r'\fill (%.3f,%.3f) circle (0.05);' % (x, y + 0.62)
    if lab:
        s += r'\node[%s,font=\footnotesize,inner sep=2pt] at (%.3f,%.3f) {%s};' % (lpos, x, y + 1.05, lab)
    return s


def runway(lang, gates=((3.2, 'X'), (6.2, 'Y')), ang=10, L=8.0, card=True, logger=True, dim=None):
    """斜放的跑道、小車（頂部有卡）及光閘。gates: [(沿跑道位置, 名)]。"""
    c, sn = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    P = lambda d, h=0.0: (L * c - d * c - h * sn, d * sn + h * c)  # 由高端向下 d 處（跑道由右下至左上）
    s = PIC
    # 跑道（左高右低）
    A = (0, L * sn); Bp = (L * c, 0)
    s += r'\draw[line width=1pt] (0,%.3f) -- (%.3f,0);' % (L * sn, L * c)
    s += r'\draw[line width=0.6pt] (0,%.3f) -- (0,-0.6) (%.3f,0) -- (%.3f,-0.6);' % (L * sn, L * c, L * c)
    s += r'\draw[line width=0.6pt] (-0.4,-0.6) -- (%.3f,-0.6);' % (L * c + 0.4)
    # 小車
    s += r'\begin{scope}[shift={(%.3f,%.3f)},rotate=%.2f]' % (0.6 * c, L * sn - 0.6 * sn, -ang)
    s += r'\draw[line width=0.7pt,fill=gray!15] (0,0.12) rectangle (1.1,0.45);'
    s += r'\draw[fill=white] (0.22,0.1) circle (0.1) (0.88,0.1) circle (0.1);'
    if card:
        s += r'\draw[line width=0.7pt,fill=black] (0.5,0.45) rectangle (0.6,0.85);'
    s += r'\end{scope}'
    s += r'\draw[-{Stealth[length=2mm]}] (%.3f,%.3f) -- ++(%.3f,%.3f);' % (1.0 * c, L * sn - 1.0 * sn + 1.15, 0.8 * c, -0.8 * sn)
    gl = {'zh': '光閘 ', 'en': 'light gate '}[lang]
    pts = []
    for d, nm in gates:
        x, y = d * c, L * sn - d * sn
        s += lightgate(x, y, 0, gl + nm, 'above')
        pts.append((x, y))
    if logger:
        bx, by = L * c * 0.55, -1.7
        s += r'\draw[line width=0.7pt] (%.3f,%.3f) rectangle (%.3f,%.3f);' % (bx - 1.0, by - 0.3, bx + 1.0, by + 0.3)
        s += r'\node[font=\footnotesize] at (%.3f,%.3f) {%s};' % (bx, by, {'zh': '數據記錄器', 'en': 'data-logger'}[lang])
        for x, y in pts:
            s += r'\draw[line width=0.4pt] (%.3f,%.3f) .. controls (%.3f,%.3f) .. (%.3f,%.3f);' % (x, y, x + 0.2, by + 0.9, bx + (x - bx) * 0.3, by + 0.3)
    if dim:
        (d1, d2, t) = dim
        x1, y1 = d1 * c, L * sn - d1 * sn
        x2, y2 = d2 * c, L * sn - d2 * sn
        o = -0.45
        s += r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (%.3f,%.3f) -- (%.3f,%.3f) node[midway,below left,font=\footnotesize] {%s};' % (
            x1 - o * sn * -1, y1 + o * c, x2 - o * sn * -1, y2 + o * c, t)
    return s + END


def dropapp(lang, kind='gate', hlab='$h$', ball=0.0):
    """電磁鐵放下鋼球：kind='gate' 下方有光閘；kind='pad' 下方有觸發板（計時器）。"""
    s = PIC
    s += r'\draw[line width=0.8pt] (-2.3,4.6) -- (-2.3,-0.4) (-2.8,-0.4) -- (3.0,-0.4);'
    s += r'\draw[line width=0.8pt] (-2.3,4.3) -- (-0.25,4.3);'
    s += r'\draw[line width=0.7pt,fill=gray!30] (-0.25,4.0) rectangle (0.25,4.45);'
    s += r'\draw[line width=0.4pt] ' + ' '.join('(%.3f,4.0) -- (%.3f,4.45)' % (-0.2 + i * 0.1, -0.15 + i * 0.1) for i in range(4)) + ';'
    s += r'\node[above,font=\footnotesize] at (-1.2,4.3) {%s};' % {'zh': '電磁鐵', 'en': 'electromagnet'}[lang]
    s += r'\draw[fill=gray!60] (0,3.82) circle (0.18);'
    s += r'\node[right,font=\footnotesize] at (0.2,3.7) {%s};' % {'zh': '鋼球', 'en': 'steel ball'}[lang]
    if kind == 'gate':
        s += r'\draw[line width=0.7pt,fill=gray!25] (-0.6,0.35) rectangle (0.6,0.75);'
        s += r'\draw[line width=0.7pt,fill=white] (-0.35,0.35) rectangle (0.35,0.62);'
        s += r'\draw[dashed,line width=0.3pt] (-0.6,0.5) -- (0.6,0.5);'
        s += r'\draw[line width=0.6pt] (0.6,0.55) -- (1.0,0.55) -- (1.0,0.0);'
        s += r'\node[right,font=\footnotesize] at (0.65,0.85) {%s};' % {'zh': '光閘', 'en': 'light gate'}[lang]
        ybot = 0.5
        s += r'\draw[line width=0.7pt] (0.4,-0.4) rectangle (1.6,0.0); \node[font=\scriptsize] at (1.0,-0.2) {%s};' % {'zh': '記錄器', 'en': 'logger'}[lang]
    else:
        s += r'\draw[line width=0.7pt,fill=gray!25] (-0.6,-0.4) rectangle (0.6,-0.25);'
        s += r'\node[above right,font=\footnotesize,inner sep=1pt] at (0.6,-0.25) {%s};' % {'zh': '觸發板', 'en': 'trap door'}[lang]
        ybot = -0.25
        s += r'\draw[line width=0.7pt] (1.75,1.6) rectangle (2.85,2.2); \node[font=\scriptsize,align=center] at (2.3,1.9) {%s};' % {'zh': '計時器', 'en': 'timer'}[lang]
        s += r'\draw[line width=0.4pt] (0.25,4.22) -- (2.3,4.22) -- (2.3,2.2) (2.3,1.6) -- (2.3,-0.32) -- (0.6,-0.32);'
    s += r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (-0.95,3.82) -- (-0.95,%.3f) node[midway,left,font=\footnotesize] {%s};' % (ybot, hlab) if kind == 'gate' else \
         r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (-1.0,3.64) -- (-1.0,%.3f) node[midway,left,font=\footnotesize] {%s};' % (ybot, hlab)
    s += r'\draw[dashed,line width=0.3pt] (-1.1,3.82) -- (-0.2,3.82);' if kind == 'gate' else r'\draw[dashed,line width=0.3pt] (-1.2,3.64) -- (-0.2,3.64);'
    return s + END


def strobe(lang, pos, k=0.13, labels=None, rlab=None, r=0.15):
    """頻閃照片：球的影像（由上而下），旁邊寫讀數。pos 單位 cm。"""
    s = PIC
    H = max(pos) * k
    s += r'\draw[line width=0.5pt] (-0.25,0.3) rectangle (0.25,%.3f);' % (-H - 0.4)
    for i, p in enumerate(pos):
        y = -p * k
        s += r'\draw[fill=gray!60] (0,%.3f) circle (%.3f);' % (y, r)
        s += r'\draw[dashed,line width=0.3pt] (0.2,%.3f) -- (1.0,%.3f);' % (y, y)
        if labels:
            s += r'\node[right,font=\footnotesize] at (1.0,%.3f) {%s};' % (y, labels[i])
    if rlab:
        s += r'\node[above,font=\footnotesize] at (0,0.3) {%s};' % (rlab[0] if lang == 'zh' else rlab[1])
    return s + END


def cliff(lang, h_lab, top_obj='stone', u_arrow=None, sea=True, hlab_pos=None, extra=''):
    s = PIC
    s += r'\fill[gray!20] (0,0) rectangle (2.2,4.0); \draw[line width=0.8pt] (0,4.0) -- (2.2,4.0) -- (2.2,0);'
    if sea:
        s += r'\draw[line width=0.6pt] (2.2,0) -- (5.2,0);'
        s += r'\draw[line width=0.4pt] ' + ' '.join('(%.2f,-0.12) .. controls (%.2f,-0.02) .. (%.2f,-0.12)' % (2.4 + i * 0.5, 2.6 + i * 0.5, 2.8 + i * 0.5) for i in range(5)) + ';'
        s += r'\node[font=\footnotesize] at (4.4,-0.45) {%s};' % {'zh': '海面', 'en': 'sea'}[lang]
    else:
        s += r'\draw[line width=0.6pt] (2.2,0) -- (5.2,0);'
    s += r'\draw[fill=gray!60] (2.45,4.15) circle (0.13);'
    if u_arrow:
        s += r'\draw[-{Stealth[length=2mm]},line width=0.6pt] (2.45,4.35) -- (2.45,5.1) node[right,font=\footnotesize] {%s};' % u_arrow
    s += r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (3.4,4.0) -- (3.4,0) node[midway,right,font=\footnotesize] {%s};' % h_lab
    s += r'\draw[dashed,line width=0.3pt] (2.6,4.0) -- (3.6,4.0);'
    return s + extra + END


def window_fig(lang, wh, hb):
    s = PIC
    s += r'\fill[gray!15] (1.4,-0.2) rectangle (4.4,5.6); \draw[line width=0.6pt] (1.4,-0.2) -- (1.4,5.6);'
    s += r'\draw[line width=0.8pt,fill=white] (1.6,3.0) rectangle (3.2,4.6);'
    s += r'\draw[line width=0.4pt] (2.4,3.0) -- (2.4,4.6);'
    s += r'\draw[line width=0.6pt] (-0.6,-0.2) -- (1.4,-0.2);'
    s += r'\draw[fill=gray!60] (0.6,0.05) circle (0.13);'
    s += r'\draw[-{Stealth[length=2mm]},line width=0.6pt] (0.6,0.3) -- (0.6,1.2);'
    s += r'\draw[dashed,line width=0.3pt] (0.4,0.05) -- (3.7,0.05) (3.2,3.0) -- (3.7,3.0) (3.2,4.6) -- (3.7,4.6);'
    s += r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (3.6,0.05) -- (3.6,3.0) node[midway,right,font=\footnotesize] {%s};' % hb
    s += r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (3.6,3.0) -- (3.6,4.6) node[midway,right,font=\footnotesize] {%s};' % wh
    s += r'\node[font=\footnotesize] at (2.4,4.85) {%s};' % {'zh': '窗', 'en': 'window'}[lang]
    s += r'\node[below,font=\footnotesize] at (0.6,-0.2) {%s};' % {'zh': '拋出點', 'en': 'point of projection'}[lang]
    return s + END


def car_icon(x, y=0.0):
    s = r'\draw[line width=0.6pt,fill=gray!20] (%.3f,%.3f) -- ++(1.2,0) -- ++(0,0.3) -- ++(-0.25,0.05) -- ++(-0.2,0.22) -- ++(-0.45,0) -- ++(-0.2,-0.22) -- ++(-0.1,0) -- cycle;' % (x, y + 0.12)
    s += r'\draw[fill=white] (%.3f,%.3f) circle (0.11) (%.3f,%.3f) circle (0.11);' % (x + 0.28, y + 0.11, x + 0.92, y + 0.11)
    return s


def road_light(lang, dlab, vlab):
    s = PIC
    s += r'\draw[line width=0.8pt] (-0.3,0) -- (8.6,0);'
    s += car_icon(0.0)
    s += r'\draw[-{Stealth[length=2mm]},line width=0.6pt] (1.3,0.45) -- (2.1,0.45) node[right,font=\footnotesize] {%s};' % vlab
    s += r'\draw[line width=1.6pt] (7.6,0) -- (7.6,0.5);'
    s += r'\node[above,font=\footnotesize] at (7.6,0.55) {%s};' % {'zh': '停車線', 'en': 'stop line'}[lang]
    s += r'\draw[line width=0.6pt] (8.2,0) -- (8.2,1.6); \draw[line width=0.6pt,fill=gray!30] (8.0,1.6) rectangle (8.4,2.5);'
    s += r'\foreach \yy in {1.75,2.05,2.35} {\draw (8.2,\yy) circle (0.1);}'
    s += r'\draw[dashed,line width=0.3pt] (1.2,0) -- (1.2,-0.6) (7.6,0) -- (7.6,-0.6);'
    s += r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (1.2,-0.5) -- (7.6,-0.5) node[midway,below,font=\footnotesize] {%s};' % dlab
    return s + END

# @@ENDBODY

GV = 9.81
GS = r'取 $g=9.81$ %s。' % U2
GE = r'Take $g=9.81$ %s.' % U2

# =====================================================================
# 課題 exp：MC（17）
# =====================================================================
T = 'exp'

# X-MC1 易：打點計時器，平均速率
n_int, L = 15, 18.0
v = L / 100 / (n_int * 0.02)
NUM['XMC1'] = (v, 0.60)
Q.append(mc(1,
    r'一部打點計時器每秒在紙帶上打 50 點。紙帶上某段連續的 16 點，由第一點至最後一點長 18.0 cm。紙帶在這段時間內的平均速率是多少？',
    r'A ticker-tape timer makes 50 dots per second on a tape. On a section of the tape there are 16 consecutive dots, and the distance from the first dot to the last dot is 18.0 cm. What is the average speed of the tape over this section?',
    r'%s %s' % (sf(v, 2), U), [r'%s %s' % (sf(0.18 / 0.32, 2), U), r'%s %s' % (sf(0.18 / 0.15, 2), U), r'60 %s' % U],
    r'16 點之間只有 15 個間隔，時間 $=15\times0.02=0.30$ s；平均速率 $=\dfrac{0.180}{0.30}=%s$ %s。@1：把 16 點當作 16 個間隔（0.32 s）；@2：誤以為每個間隔是 0.01 s，時間當作 0.15 s；@3：長度未由 cm 換成 m。' % (sf(v, 2), U),
    r'16 dots give only 15 intervals, so time $=15\times0.02=0.30$ s; average speed $=\dfrac{0.180}{0.30}=%s$ %s. @1: 16 dots were counted as 16 intervals (0.32 s); @2: each interval was wrongly taken as 0.01 s, giving 0.15 s; @3: the length was not converted from cm to m.' % (sf(v, 2), U)))

# X-MC2 易：單一光閘求速率
w, tb = 0.045, 0.018
v = w / tb
NUM['XMC2'] = (v, 2.5)
Q.append(mc(1,
    r'一輛小車頂部裝有一張寬 4.5 cm 的卡。小車經過一個光閘時，卡遮擋光束的時間是 0.018 s。小車經過光閘時的速率約是多少？',
    r'A card of width 4.5 cm is mounted on top of a trolley. When the trolley passes a light gate, the card blocks the light beam for 0.018 s. What is the approximate speed of the trolley when it passes the light gate?',
    r'%s %s' % (sf(v, 2), U), [r'0.40 %s' % U, r'250 %s' % U, r'0.00081 %s' % U],
    r'速率 $\approx\dfrac{\text{卡寬}}{\text{遮擋時間}}=\dfrac{0.045}{0.018}=%s$ %s。@1：時間除以卡寬；@2：卡寬未換成 m；@3：把卡寬乘以時間。' % (sf(v, 2), U),
    r'Speed $\approx\dfrac{\text{card width}}{\text{time blocked}}=\dfrac{0.045}{0.018}=%s$ %s. @1: time divided by width; @2: the width was not converted to m; @3: width multiplied by time.' % (sf(v, 2), U)))

# X-MC3 易：哪條紙帶代表勻加速
k0 = [0, 1.5, 3.0, 4.5, 6.0, 7.5, 9.0, 10.5]
k1 = [0, 0.5, 1.5, 3.0, 5.0, 7.5, 10.5, 14.0]          # 間距 0.5,1,1.5,…（勻加速）
k2 = [0, 3.5, 6.5, 9.0, 11.0, 12.5, 13.5, 14.0]         # 減速
k3 = [0, 0.4, 1.0, 2.6, 3.4, 5.8, 7.0, 10.4]            # 不規則
sets = {'C': k1}
order = [k0, k3, k1, k2]   # A 勻速，B 不規則，C 勻加速，D 減速
Q.append(mc(1,
    r'下圖顯示四條由打點計時器打出的紙帶，每條紙帶上最先打出的點都在左端。哪一條紙帶代表以勻加速度運動的小車？',
    r'The figure shows four tapes produced by a ticker-tape timer. On each tape the first dot made is at the left end. Which tape represents a trolley moving with uniform acceleration?',
    'C', ['A', 'B', 'D'],
    r'C 的相鄰點距每次增加相同的長度（0.5 cm、1.0 cm、1.5 cm……），表示速度每 0.02 s 增加相同的數值，即勻加速度。A 的點距不變（勻速）；B 的點距時大時小（加速度不均勻）；D 的點距愈來愈小（減速）。',
    r'On tape C the spacing increases by the same amount each time (0.5 cm, 1.0 cm, 1.5 cm, …), so the velocity increases by equal amounts every 0.02 s: uniform acceleration. A has constant spacing (uniform velocity); B has irregular spacing (non-uniform acceleration); D has decreasing spacing (slowing down).',
    letter='C', fig=tapes4(order)))

# X-MC4 易：頻閃照片判斷題
Q.append(mcs(1,
    r'一名學生用頻率為 $f$ 的頻閃燈拍攝一個下落的球，得到一張頻閃照片。下列哪些敘述是正確的？\par (1) 照片上相鄰兩個影像相隔的時間是 $\dfrac1f$。\par (2) 若相鄰影像的距離每次增加相同的長度，球以勻加速度運動。\par (3) 若提高頻閃燈的頻率，球在同一段下落中留下的影像會較多。',
    r'A student uses a stroboscope of frequency $f$ to take a stroboscopic photograph of a falling ball. Which of the following statements are correct?\par (1) The time interval between two successive images is $\dfrac1f$.\par (2) If the separation between successive images increases by the same length each time, the ball moves with uniform acceleration.\par (3) If the frequency of the stroboscope is increased, more images of the ball are obtained for the same fall.',
    '123', ['12', '13', '23'],
    r'(1) 頻閃燈每秒閃 $f$ 次，相鄰閃光相隔 $\dfrac1f$。(2) 相等時間內位移的增加量不變，表示速度每段時間增加相同數值，即勻加速。(3) 頻率愈高，閃光的次數愈多，影像也愈多。三句都正確。',
    r'(1) The stroboscope flashes $f$ times per second, so successive flashes are $\dfrac1f$ apart. (2) A constant increase in displacement over equal time intervals means the velocity increases by equal amounts: uniform acceleration. (3) A higher frequency gives more flashes and hence more images. All three are correct.'))

# X-MC5 易：時間間隔
Q.append(mc(1,
    r'一部 50 Hz 的打點計時器在紙帶上打出 26 點。由第一點至最後一點經過了多少時間？',
    r'A 50 Hz ticker-tape timer makes 26 dots on a tape. How much time passes from the first dot to the last dot?',
    '0.50 s', ['0.52 s', '0.25 s', '1.3 s'],
    r'26 點之間有 25 個間隔，每個間隔 0.02 s，時間 $=25\times0.02=0.50$ s。@1：把 26 點當作 26 個間隔；@2：誤以為每個間隔是 0.01 s；@3：$26\div20$，計算錯誤。',
    r'26 dots give 25 intervals of 0.02 s each, so time $=25\times0.02=0.50$ s. @1: 26 dots were treated as 26 intervals; @2: each interval was wrongly taken as 0.01 s; @3: $26\div20$, a wrong calculation.'))

# X-MC6 中：兩個光閘 + 時間
w, t1, t2, dt = 0.050, 0.0625, 0.025, 0.60
u_, v_ = w / t1, w / t2
a = (v_ - u_) / dt
NUM['XMC6'] = (a, 2.0)
Q.append(mc(2,
    r'一輛小車沿斜道向下加速，車頂的卡寬 5.0 cm。卡經過光閘 X 和光閘 Y 時遮擋光束的時間分別是 0.0625 s 和 0.025 s；數據記錄器顯示卡由 X 到達 Y 用了 0.60 s。小車的加速度是多少？',
    r'A trolley accelerates down a runway. The card on the trolley is 5.0 cm wide. The card blocks light gates X and Y for 0.0625 s and 0.025 s respectively, and the data-logger shows that the card takes 0.60 s to go from X to Y. What is the acceleration of the trolley?',
    r'%s %s' % (sf(a, 2), U2), [r'%s %s' % (sf(v_ / dt, 2), U2), r'%s %s' % (sf(v_ - u_, 2), U2), r'%s %s' % (sf((v_ + u_) / dt, 2), U2)],
    r'$u=\dfrac{0.050}{0.0625}=%s$ %s，$v=\dfrac{0.050}{0.025}=%s$ %s；$a=\dfrac{v-u}{t}=\dfrac{%s-%s}{0.60}=%s$ %s。@1：漏了初速 $u$；@2：只計速度改變，未除以時間；@3：把 $u$ 和 $v$ 相加。' % (sf(u_, 2), U, sf(v_, 2), U, sf(v_, 2), sf(u_, 2), sf(a, 2), U2),
    r'$u=\dfrac{0.050}{0.0625}=%s$ %s, $v=\dfrac{0.050}{0.025}=%s$ %s; $a=\dfrac{v-u}{t}=\dfrac{%s-%s}{0.60}=%s$ %s. @1: the initial velocity $u$ was missed; @2: only the change in velocity, not divided by time; @3: $u$ and $v$ were added.' % (sf(u_, 2), U, sf(v_, 2), U, sf(v_, 2), sf(u_, 2), sf(a, 2), U2),
    **both(runway)))

# X-MC7 中：兩個光閘 + 距離
w, t1, t2, sXY = 0.025, 0.050, 0.0125, 0.75
u_, v_ = w / t1, w / t2
a = (v_ ** 2 - u_ ** 2) / (2 * sXY)
NUM['XMC7'] = (a, 2.5)
Q.append(mc(2,
    r'一張寬 2.5 cm 的卡裝在小車上。小車沿斜道向下作勻加速運動，先後經過相距 0.75 m 的兩個光閘，卡遮擋兩個光閘的時間分別是 0.050 s 和 0.0125 s。小車的加速度是多少？',
    r'A card of width 2.5 cm is mounted on a trolley. The trolley moves down a runway with uniform acceleration and passes two light gates 0.75 m apart. The card blocks the two light gates for 0.050 s and 0.0125 s respectively. What is the acceleration of the trolley?',
    r'%s %s' % (sf(a, 2), U2), [r'%s %s' % (sf((v_ - u_) / sXY, 2), U2), r'%s %s' % (sf(v_ ** 2 / (2 * sXY), 2), U2), r'%s %s' % (sf((v_ ** 2 - u_ ** 2) / sXY, 2), U2)],
    r'$u=\dfrac{0.025}{0.050}=%s$ %s，$v=\dfrac{0.025}{0.0125}=%s$ %s。用 $v^2=u^2+2as$：$a=\dfrac{%s^2-%s^2}{2\times0.75}=%s$ %s。@1：$\dfrac{v-u}{s}$ 單位不對；@2：漏了 $u^2$；@3：漏了 2。' % (sf(u_, 2), U, sf(v_, 2), U, sf(v_, 2), sf(u_, 2), sf(a, 2), U2),
    r'$u=\dfrac{0.025}{0.050}=%s$ %s, $v=\dfrac{0.025}{0.0125}=%s$ %s. Using $v^2=u^2+2as$: $a=\dfrac{%s^2-%s^2}{2\times0.75}=%s$ %s. @1: $\dfrac{v-u}{s}$ has the wrong unit; @2: $u^2$ was missed; @3: the factor 2 was missed.' % (sf(u_, 2), U, sf(v_, 2), U, sf(v_, 2), sf(u_, 2), sf(a, 2), U2)))

# X-MC8 中：紙帶分段（每段 5 個間隔）求加速度
Ls = [1.6, 2.5, 3.4, 4.3]
dL = (Ls[1] - Ls[0]) / 100
a = dL / 0.1 ** 2
NUM['XMC8'] = (a, 0.9)
xs = [0]
for Ln in Ls:
    for j in range(5):
        xs.append(xs[-1] + Ln / 5 + (j - 2) * 0.0)
Q.append(mc(2,
    r'一部 50 Hz 的打點計時器記錄一輛小車的運動。紙帶由開始起每 5 個間隔剪成一段，連續四段的長度依次為 1.6 cm、2.5 cm、3.4 cm 和 4.3 cm。小車的加速度是多少？',
    r'A 50 Hz ticker-tape timer records the motion of a trolley. The tape is cut into sections of 5 intervals each. Four consecutive sections have lengths 1.6 cm, 2.5 cm, 3.4 cm and 4.3 cm. What is the acceleration of the trolley?',
    r'%s %s' % (sf(a, 2), U2), [r'0.090 %s' % U2, r'%s %s' % (sf(dL / 0.02 ** 2, 3), U2), r'0.45 %s' % U2],
    r'每段時間 $T=5\times0.02=0.10$ s。每段的平均速度依次為 0.16、0.25、0.34、0.43 %s，即每 0.10 s 增加 0.090 %s，$a=\dfrac{0.090}{0.10}=%s$ %s。@1：只把長度增加量 0.009 m 除以 0.10 s 一次；@2：誤以為每段是 0.02 s（$\dfrac{0.009}{0.02^2}$）；@3：把 0.009 m 除以 0.02 s。' % (U, U, sf(a, 2), U2),
    r'Each section lasts $T=5\times0.02=0.10$ s. The average velocities are 0.16, 0.25, 0.34, 0.43 %s, increasing by 0.090 %s every 0.10 s, so $a=\dfrac{0.090}{0.10}=%s$ %s. @1: the increase in length 0.009 m was divided by 0.10 s only once; @2: each section was wrongly taken as 0.02 s ($\dfrac{0.009}{0.02^2}$); @3: 0.009 m was divided by 0.02 s.' % (U, U, sf(a, 2), U2)))

# X-MC9 中：頻閃，由靜止開始的第 3 個影像
s3, t3 = 0.436, 0.30
gm = 2 * s3 / t3 ** 2
NUM['XMC9'] = (gm, 9.689)
Q.append(mc(2,
    r'一個球在頻閃燈第一次閃光時由靜止釋放，頻閃燈的頻率是 10 Hz。照片中，球的第一個影像（釋放時）與第四個影像相距 43.6 cm。由此求得的重力加速度 $g$ 是多少？',
    r'A ball is released from rest at the instant of the first flash of a 10 Hz stroboscope. In the photograph, the first image (at release) and the fourth image are 43.6 cm apart. What value of the acceleration due to gravity $g$ is obtained?',
    r'%s %s' % (sf(gm, 3), U2), [r'%s %s' % (sf(s3 / t3 ** 2, 3), U2), r'%s %s' % (sf(2 * s3 / 0.4 ** 2, 3), U2), r'%s %s' % (sf(s3 / t3, 3), U2)],
    r'第一至第四個影像之間有 3 個間隔，$t=3\times0.10=0.30$ s。$s=\dfrac12gt^2$，$g=\dfrac{2\times0.436}{0.30^2}=%s$ %s。@1：漏了 $\dfrac12$；@2：把 4 個影像當作 0.40 s；@3：$\dfrac{s}{t}$ 是平均速度，不是加速度。' % (sf(gm, 3), U2),
    r'There are 3 intervals between the first and fourth images, so $t=3\times0.10=0.30$ s. $s=\dfrac12gt^2$, $g=\dfrac{2\times0.436}{0.30^2}=%s$ %s. @1: the $\dfrac12$ was missed; @2: 4 images were taken as 0.40 s; @3: $\dfrac{s}{t}$ is the average velocity, not the acceleration.' % (sf(gm, 3), U2)))

# X-MC10 中：s–t² 圖斜率
sl = 1.20 / 0.25
gm = 2 * sl
NUM['XMC10'] = (gm, 9.6)
Q.append(mc(2,
    r'一名學生量度一個鋼球由靜止落下不同高度 $s$ 所需的時間 $t$，並繪畫 $s$ 對 $t^2$ 的線圖（如下）。由線圖求得的 $g$ 是多少？',
    r'A student measures the time $t$ for a steel ball to fall from rest through different heights $s$, and plots $s$ against $t^2$ as shown. What value of $g$ is obtained from the graph?',
    r'%s %s' % (sf(gm, 2), U2), [r'%s %s' % (sf(sl, 2), U2), r'%s %s' % (sf(sl / 2, 2), U2), r'%s %s' % (sf(1 / sl, 2), U2)],
    r'$s=\dfrac12gt^2$，所以斜率 $=\dfrac g2$。斜率 $=\dfrac{1.20}{0.25}=4.8$ %s，$g=2\times4.8=%s$ %s。@1：把斜率直接當作 $g$；@2：把斜率除以 2；@3：把軸調轉了，求了 $\dfrac{t^2}{s}$。' % (U2, sf(gm, 2), U2),
    r'$s=\dfrac12gt^2$, so the slope $=\dfrac g2$. Slope $=\dfrac{1.20}{0.25}=4.8$ %s, so $g=2\times4.8=%s$ %s. @1: the slope was taken as $g$; @2: the slope was halved; @3: the axes were swapped, giving $\dfrac{t^2}{s}$.' % (U2, sf(gm, 2), U2),
    fig=graph(0.25, 0.05, 0, 1.2, 0.2, [([(0, 0), (0.25, 1.20)], 'very thick')], xlab=r'$t^2$ / s$^2$', ylab=SL, u=0.9, grid=True,
              extra=''.join(r'\fill (%.3f,%.3f) circle (0.06);' % (x / 0.05 * 0.9, x * sl / 0.2 * 0.9) for x in (0.05, 0.10, 0.15, 0.20, 0.25)))))

# X-MC11 中：量得 g 偏小的原因
Q.append(mcs(2,
    r'一名學生量度一個球由靜止落下的高度 $h$，並用秒錶量度下落時間 $t$，再用 $g=\dfrac{2h}{t^2}$ 計算 $g$。他得到的 $g$ 比 9.81 %s 小。下列哪些可能是原因？\par (1) 量得的 $h$ 比實際下落的高度小。\par (2) 球落地後，他才遲了按停秒錶。\par (3) 球釋放後，他才遲了按動秒錶。' % U2,
    r'A student measures the height $h$ through which a ball falls from rest and uses a stopwatch to measure the time of fall $t$. He calculates $g$ using $g=\dfrac{2h}{t^2}$ and obtains a value smaller than 9.81 %s. Which of the following could be the reason(s)?\par (1) The measured $h$ is smaller than the actual height of fall.\par (2) He stopped the stopwatch late after the ball hit the ground.\par (3) He started the stopwatch late after the ball was released.' % U2,
    '12', ['1', '3', '123'],
    r'(1) $h$ 偏小，$g$ 偏小。(2) 遲按停令 $t$ 偏大，$g=\dfrac{2h}{t^2}$ 偏小。(3) 遲按動令 $t$ 偏小，$g$ 會偏大，所以不是原因。',
    r'(1) A smaller $h$ gives a smaller $g$. (2) Stopping late makes $t$ too large, so $g=\dfrac{2h}{t^2}$ is too small. (3) Starting late makes $t$ too small, so $g$ would be too large; this is not a reason.'))

# X-MC12 中：光閘量度 g（單一光閘）
d, tb, h = 0.0120, 0.00320, 0.720
v = d / tb
gm = v ** 2 / (2 * h)
NUM['XMC12'] = (gm, 9.766)
Q.append(mc(2,
    r'一個直徑 1.20 cm 的鋼球由靜止落下，在下落了 0.720 m 時經過一個光閘，遮擋光束的時間是 3.20 ms。由此求得的 $g$ 約是多少？',
    r'A steel ball of diameter 1.20 cm falls from rest and passes through a light gate after falling 0.720 m. It blocks the light beam for 3.20 ms. What is the approximate value of $g$ obtained?',
    r'%s %s' % (sf(gm, 3), U2), [r'%s %s' % (sf(v ** 2 / h, 3), U2), r'%s %s' % (sf(v / h, 3), U2), r'%s %s' % (sf(2 * h / v ** 2, 3), U2)],
    r'$v=\dfrac{0.0120}{0.00320}=%s$ %s。$v^2=2gh$，$g=\dfrac{%s^2}{2\times0.720}=%s$ %s。@1：漏了 2；@2：把速率除以高度；@3：把公式倒轉了。' % (sf(v, 3), U, sf(v, 3), sf(gm, 3), U2),
    r'$v=\dfrac{0.0120}{0.00320}=%s$ %s. $v^2=2gh$, $g=\dfrac{%s^2}{2\times0.720}=%s$ %s. @1: the factor 2 was missed; @2: speed divided by height; @3: the formula was inverted.' % (sf(v, 3), U, sf(v, 3), sf(gm, 3), U2),
    **both(dropapp, 'gate', '0.720 m')))

# X-MC13 中：自由落體紙帶
l1, l2, T2 = 3.10, 4.66, 0.04
a = (l2 - l1) / 100 / T2 ** 2
NUM['XMC13'] = (a, 9.75)
Q.append(mc(2,
    r'一個重物拖着紙帶穿過 50 Hz 的打點計時器下落。紙帶上連續兩段、每段 2 個間隔的長度分別是 3.10 cm 和 4.66 cm。重物的加速度是多少？',
    r'A falling weight pulls a tape through a 50 Hz ticker-tape timer. Two consecutive sections of the tape, each of 2 intervals, have lengths 3.10 cm and 4.66 cm. What is the acceleration of the weight?',
    r'%s %s' % (sf(a, 3), U2), [r'%s %s' % (sf((l2 - l1) / 100 / T2, 3), U2), r'%s %s' % (sf((l2 - l1) / 100 / 0.02 ** 2, 3), U2), r'%s %s' % (sf((l2 - l1) / 100 / (2 * T2 ** 2), 3), U2)],
    r'每段 $T=2\times0.02=0.04$ s。兩段的平均速度相差 $\dfrac{0.0466-0.0310}{0.04}=0.39$ %s，兩段中間時刻相隔 0.04 s，所以 $a=\dfrac{0.0156}{0.04^2}=%s$ %s。@1：只除以 $T$ 一次；@2：誤用 $T=0.02$ s；@3：多除了 2。' % (U, sf(a, 3), U2),
    r'Each section lasts $T=2\times0.02=0.04$ s. The average velocities differ by $\dfrac{0.0466-0.0310}{0.04}=0.39$ %s, and the mid-times of the sections are 0.04 s apart, so $a=\dfrac{0.0156}{0.04^2}=%s$ %s. @1: divided by $T$ only once; @2: $T=0.02$ s was wrongly used; @3: an extra factor of 2.' % (U, sf(a, 3), U2)))

# X-MC14 難：兩個高度消去計時延誤
h1, h2 = 0.400, 1.200
t1, t2 = 0.298, 0.507
gm = 2 * (math.sqrt(h2) - math.sqrt(h1)) ** 2 / (t2 - t1) ** 2
NUM['XMC14'] = (gm, 9.81)
Q.append(mc(3,
    r'一名學生用電磁鐵和觸發板（如圖）量度 $g$。電磁鐵關掉後，鋼球要延遲一段固定的時間才開始下落，但計時器在關掉電磁鐵時已開始計時。下落高度為 0.400 m 和 1.200 m 時，計時器的讀數分別是 0.298 s 和 0.507 s。若考慮這段延遲時間，$g$ 的最佳估計是多少？',
    r'A student measures $g$ with an electromagnet and a trap door (see figure). After the electromagnet is switched off, the steel ball starts to fall only after a constant delay, but the timer starts when the electromagnet is switched off. For heights of fall 0.400 m and 1.200 m, the timer readings are 0.298 s and 0.507 s respectively. Taking this delay into account, what is the best estimate of $g$?',
    r'%s %s' % (sf(gm, 3), U2), [r'%s %s' % (sf(2 * h2 / t2 ** 2, 3), U2), r'%s %s' % (sf(2 * h1 / t1 ** 2, 3), U2), r'%s %s' % (sf((h2 - h1) / (0.5 * (t2 - t1) ** 2), 3), U2)],
    r'設延遲時間為 $\delta$，則 $t-\delta=\sqrt{\dfrac{2h}{g}}$。兩式相減：$t_2-t_1=\sqrt{\dfrac2g}\left(\sqrt{h_2}-\sqrt{h_1}\right)$，$g=\dfrac{2(\sqrt{1.200}-\sqrt{0.400})^2}{(0.507-0.298)^2}=%s$ %s。@1、@2：只用一組數據，延遲時間令 $t$ 偏大，$g$ 偏小；@3：誤以為高度差與時間差符合 $s=\dfrac12gt^2$（球經過 0.400 m 時已有速度）。' % (sf(gm, 3), U2),
    r'Let the delay be $\delta$; then $t-\delta=\sqrt{\dfrac{2h}{g}}$. Subtracting: $t_2-t_1=\sqrt{\dfrac2g}\left(\sqrt{h_2}-\sqrt{h_1}\right)$, so $g=\dfrac{2(\sqrt{1.200}-\sqrt{0.400})^2}{(0.507-0.298)^2}=%s$ %s. @1, @2: only one set of data is used; the delay makes $t$ too large and $g$ too small; @3: wrongly assumes the height difference and time difference obey $s=\dfrac12gt^2$ (the ball is already moving at 0.400 m).' % (sf(gm, 3), U2),
    **both(dropapp, 'pad', '$h$')))

# X-MC15 難：打點計時器的實際頻率比假設的低
Q.append(mcs(3,
    r'一名學生用打點計時器量度小車的加速度。他計算時假設打點計時器每秒打 50 點，但打點計時器實際的頻率略低於 50 Hz。下列哪些敘述是正確的？\par (1) 紙帶上相鄰兩點實際相隔的時間比 0.02 s 長。\par (2) 他求得的小車速度比實際的速度大。\par (3) 他求得的加速度比實際的加速度小。',
    r'A student uses a ticker-tape timer to measure the acceleration of a trolley. In his calculations he assumes that the timer makes 50 dots per second, but the actual frequency of the timer is slightly lower than 50 Hz. Which of the following statements are correct?\par (1) The actual time interval between two adjacent dots is longer than 0.02 s.\par (2) The velocities of the trolley he obtains are larger than the actual velocities.\par (3) The acceleration he obtains is smaller than the actual acceleration.',
    '12', ['1', '13', '123'],
    r'(1) 頻率較低，每秒打的點較少，相鄰兩點相隔的時間 $\dfrac1f$ 比 0.02 s 長。(2) 速度 $=\dfrac{\text{點距}}{\text{時間}}$，他用了偏小的時間 0.02 s，所以求得的速度偏大。(3) 加速度 $=\dfrac{\Delta s}{T^2}$，所用的 $T$ 偏小，求得的加速度偏大，不是偏小，所以 (3) 錯。',
    r'(1) A lower frequency means fewer dots per second, so the interval $\dfrac1f$ between adjacent dots is longer than 0.02 s. (2) Velocity $=\dfrac{\text{spacing}}{\text{time}}$; he uses a time (0.02 s) that is too small, so his velocities are too large. (3) Acceleration $=\dfrac{\Delta s}{T^2}$; with $T$ too small the acceleration he obtains is too large, not too small, so (3) is wrong.'))

# X-MC16 難：頻閃，第一個影像時球已在運動
T5 = 0.05
posr = [5.00, 11.00, 19.45, 30.35, 43.70]
sepr = [posr[i + 1] - posr[i] for i in range(4)]
dav = (sepr[3] - sepr[0]) / 3 / 100
gm = dav / T5 ** 2
NUM['XMC16'] = (gm, 9.8)
gw1 = 2 * (posr[4] - posr[0]) / 100 / 0.2 ** 2
Q.append(mc(3,
    r'一個下落中的球被 20 Hz 的頻閃燈拍攝。照片上連續五個影像的位置讀數（由米尺讀出，向下為正）分別是 %s cm。拍第一個影像時球已在運動。由此求得的 $g$ 是多少？' % '、'.join('%.2f' % p for p in posr),
    r'A falling ball is photographed with a 20 Hz stroboscope. The position readings (read from a metre rule, downwards positive) of five successive images are %s cm. The ball is already moving when the first image is taken. What value of $g$ is obtained?' % ', '.join('%.2f' % p for p in posr),
    r'%s %s' % (sf(gm, 3), U2), [r'%s %s' % (sf(gw1, 3), U2), r'%s %s' % (sf(dav / T5, 3), U2), r'%s %s' % (sf(dav / 0.1 ** 2, 3), U2)],
    r'相鄰影像距離為 %s cm，每次增加 $\Delta s=%s$ cm。$\Delta s=gT^2$，$T=\dfrac1{20}=0.05$ s，$g=\dfrac{%s}{0.05^2}=%s$ %s。@1：誤用 $s=\dfrac12gt^2$，忽略了球在第一個影像時已有速度；@2：只除以 $T$ 一次；@3：誤用 $T=0.10$ s。' % (
        '、'.join('%.2f' % x for x in sepr), '%.2f' % (dav * 100), sf(dav, 3), sf(gm, 3), U2),
    r'The separations are %s cm, increasing by $\Delta s=%s$ cm each time. $\Delta s=gT^2$ with $T=\dfrac1{20}=0.05$ s, so $g=\dfrac{%s}{0.05^2}=%s$ %s. @1: $s=\dfrac12gt^2$ was wrongly used, ignoring that the ball is already moving at the first image; @2: divided by $T$ only once; @3: $T=0.10$ s was wrongly used.' % (
        ', '.join('%.2f' % x for x in sepr), '%.2f' % (dav * 100), sf(dav, 3), sf(gm, 3), U2),
    **both(strobe, posr, k=0.11, labels=['%.2f cm' % p for p in posr])))

# X-MC17 難：v²–s 圖
sl = (2.76 - 0.36) / 0.80
a = sl / 2
NUM['XMC17'] = (a, 1.5)
Q.append(mc(3,
    r'一輛小車由斜道上某點開始沿斜道向下作勻加速運動。一名學生用光閘量度小車經過不同位置時的速率 $v$，$s$ 是由第一個光閘起量度的距離。他繪畫 $v^2$ 對 $s$ 的線圖如下。小車的加速度是多少？',
    r'A trolley moves down a runway with uniform acceleration. A student uses light gates to measure the speed $v$ of the trolley at different positions, where $s$ is the distance measured from the first light gate. He plots $v^2$ against $s$ as shown. What is the acceleration of the trolley?',
    r'%s %s' % (sf(a, 2), U2), [r'%s %s' % (sf(sl, 2), U2), r'%s %s' % (sf(2.76 / 0.8 / 2, 2), U2), r'%s %s' % (sf(2 * sl, 2), U2)],
    r'$v^2=u^2+2as$，所以斜率 $=2a$，截距 $=u^2$。斜率 $=\dfrac{2.76-0.36}{0.80}=3.0$ %s，$a=1.5$ %s。@1：把斜率當作 $a$；@2：忽略了截距，用 $\dfrac{2.76}{0.80}\div2$；@3：把斜率乘以 2。' % (U2, U2),
    r'$v^2=u^2+2as$, so slope $=2a$ and intercept $=u^2$. Slope $=\dfrac{2.76-0.36}{0.80}=3.0$ %s, so $a=1.5$ %s. @1: the slope was taken as $a$; @2: the intercept was ignored, using $\dfrac{2.76}{0.80}\div2$; @3: the slope was doubled.' % (U2, U2),
    fig=graph(0.8, 0.2, 0, 3.0, 0.6, [([(0, 0.36), (0.8, 2.76)], 'very thick')], xlab=SL, ylab=r'$v^2$ / m$^2$ s$^{-2}$', u=1.0, grid=True,
              guides=[(0.8, 2.76)], yt=[0.6, 1.2, 1.8, 2.4, 3.0],
              labels=[(0, 0.36, '0.36', 'below right'), (0.8, 2.76, '(0.80, 2.76)', 'above left')])))

# =====================================================================
# 課題 exp：SQ（10）
# =====================================================================
T = 'exp'

# X-SQ1 中：紙帶分段
a_, u0 = 0.8, 0.26
xs = [100 * (u0 * (0.02 * k) + 0.5 * a_ * (0.02 * k) ** 2) for k in range(21)]
Ls = [xs[5 * (i + 1)] - xs[5 * i] for i in range(4)]
NUM['XSQ1'] = (Ls[0], 3.0)
vs = [L / 100 / 0.1 for L in Ls]
aa = (vs[3] - vs[0]) / 0.3
NUM['XSQ1a'] = (aa, 0.8)
secz = [(5 * i, 5 * i + 5, '%s cm' % sf(Ls[i], 2)) for i in range(4)]
Q.append(sq(2,
    r'一輛小車拖着紙帶穿過一部 50 Hz 的打點計時器沿斜道向下運動。下圖顯示紙帶的一部分，最先打出的點在左端，紙帶已由第一點起每 5 個間隔分成一段，各段長度如圖所示。',
    r'A trolley pulls a tape through a 50 Hz ticker-tape timer as it moves down a runway. The figure shows part of the tape; the first dot made is at the left end. Starting from the first dot, the tape is divided into sections of 5 intervals each, with lengths as shown.',
    [P(1, 1, r'每一段代表多少時間？', r'What time does each section represent?',
       r'$5\times0.02=0.10$ s', r'$5\times0.02=0.10$ s', '1A'),
     P(2, 2, r'求小車在第一段及第四段的平均速度。', r'Find the average velocities of the trolley in the first section and in the fourth section.',
       r'第一段：$\dfrac{%s}{0.10}=%s$ %s（1A）；第四段：$\dfrac{%s}{0.10}=%s$ %s（1A）' % (sf(Ls[0] / 100, 2), sf(vs[0], 2), U, sf(Ls[3] / 100, 2), sf(vs[3], 2), U),
       r'First section: $\dfrac{%s}{0.10}=%s$ %s (1A); fourth section: $\dfrac{%s}{0.10}=%s$ %s (1A)' % (sf(Ls[0] / 100, 2), sf(vs[0], 2), U, sf(Ls[3] / 100, 2), sf(vs[3], 2), U), '1A+1A'),
     P(2, 3, r'求小車的加速度。', r'Find the acceleration of the trolley.',
       r'兩段平均速度分別是第一段及第四段中間時刻的速度，相隔 $3\times0.10=0.30$ s（1M）。$a=\dfrac{%s-%s}{0.30}=%s$ %s（1A）' % (sf(vs[3], 2), sf(vs[0], 2), sf(aa, 2), U2),
       r'The average velocities are the velocities at the mid-times of the first and fourth sections, which are $3\times0.10=0.30$ s apart (1M). $a=\dfrac{%s-%s}{0.30}=%s$ %s (1A)' % (sf(vs[3], 2), sf(vs[0], 2), sf(aa, 2), U2), '1M+1A'),
     P(1, 2, r'紙帶上哪個特徵顯示小車作勻加速運動？', r'Which feature of the tape shows that the trolley has uniform acceleration?',
       r'相鄰各段的長度每次增加相同的數值（0.8 cm）。', r'The length of successive sections increases by the same amount (0.8 cm) each time.', '1')],
    fig=tape_secs('zh', xs, secz, k=0.5)))

# X-SQ2 易：單一光閘
w, tb = 0.040, 0.032
v = w / tb
NUM['XSQ2'] = (v, 1.25)
Q.append(sq(1,
    r'一名學生想用一個光閘、一部數據記錄器及一張卡量度小車經過斜道上某點時的速率。',
    r'A student wants to measure the speed of a trolley as it passes a point on a runway, using a light gate, a data-logger and a card.',
    [P(2, 3, r'說明他須量度哪兩個量，以及如何由這兩個量求得速率。', r'State the two quantities he needs to measure and how the speed is obtained from them.',
       r'量度卡的寬度 $d$（用尺）及卡遮擋光束的時間 $t$（由數據記錄器）（1）；速率 $=\dfrac dt$（1）。',
       r'Measure the width $d$ of the card (with a rule) and the time $t$ for which the card blocks the light beam (from the data-logger) (1); speed $=\dfrac dt$ (1).', '1+1'),
     P(2, 2, r'卡寬 4.0 cm，遮擋光束的時間是 0.032 s。求小車的速率。', r'The card is 4.0 cm wide and it blocks the beam for 0.032 s. Find the speed of the trolley.',
       r'$v=\dfrac{0.040}{0.032}$（1M）$=%s$ %s（1A）' % (sf(v, 3), U), r'$v=\dfrac{0.040}{0.032}$ (1M) $=%s$ %s (1A)' % (sf(v, 3), U), '1M+1A'),
     P(1, 2, r'小車正在加速。解釋為何用較窄的卡會較好。', r'The trolley is accelerating. Explain why it is better to use a narrower card.',
       r'求得的是卡經過光束期間的平均速率；卡愈窄，這段時間愈短，平均速率愈接近該點的瞬時速率。',
       r'The value found is the average speed while the card passes the beam; a narrower card gives a shorter time, so the average speed is closer to the instantaneous speed at that point.', '1')]))

# X-SQ3 中：兩個光閘
w, t1, t2, dt = 0.050, 0.100, 0.040, 0.75
u_, v_ = w / t1, w / t2
a = (v_ - u_) / dt
sXY = (u_ + v_) / 2 * dt
NUM['XSQ3'] = (a, 1.0); NUM['XSQ3b'] = (sXY, 0.65625)
Q.append(sq(2,
    r'下圖所示，一輛小車由斜道頂部釋放後沿斜道向下運動，先後經過光閘 X 和光閘 Y。小車上的卡寬 5.0 cm。數據記錄器記錄了以下數據：卡遮擋 X 的時間 = 0.100 s；卡遮擋 Y 的時間 = 0.040 s；卡由 X 到達 Y 所需的時間 = 0.75 s。',
    r'As shown, a trolley released at the top of a runway moves down the runway and passes light gates X and Y in turn. The card on the trolley is 5.0 cm wide. The data-logger records: time for the card to block X = 0.100 s; time to block Y = 0.040 s; time for the card to go from X to Y = 0.75 s.',
    [P(2, 2, r'求小車經過 X 和 Y 時的速率。', r'Find the speeds of the trolley when it passes X and Y.',
       r'$u=\dfrac{0.050}{0.100}=%s$ %s（1A）；$v=\dfrac{0.050}{0.040}=%s$ %s（1A）' % (sf(u_, 2), U, sf(v_, 3), U),
       r'$u=\dfrac{0.050}{0.100}=%s$ %s (1A); $v=\dfrac{0.050}{0.040}=%s$ %s (1A)' % (sf(u_, 2), U, sf(v_, 3), U), '1A+1A'),
     P(2, 2, r'求小車的加速度。', r'Find the acceleration of the trolley.',
       r'$a=\dfrac{v-u}{t}=\dfrac{%s-%s}{0.75}$（1M）$=%s$ %s（1A）' % (sf(v_, 3), sf(u_, 2), sf(a, 2), U2),
       r'$a=\dfrac{v-u}{t}=\dfrac{%s-%s}{0.75}$ (1M) $=%s$ %s (1A)' % (sf(v_, 3), sf(u_, 2), sf(a, 2), U2), '1M+1A'),
     P(2, 2, r'求 X 和 Y 之間的距離。', r'Find the distance between X and Y.',
       r'$s=\dfrac12(u+v)t=\dfrac12(%s+%s)\times0.75$（1M）$=%s$ m（1A）' % (sf(u_, 2), sf(v_, 3), sf(sXY, 3)),
       r'$s=\dfrac12(u+v)t=\dfrac12(%s+%s)\times0.75$ (1M) $=%s$ m (1A)' % (sf(u_, 2), sf(v_, 3), sf(sXY, 3)), '1M+1A'),
     P(1, 2, r'若把 Y 移到更低的位置，卡遮擋 Y 的時間會怎樣改變？解釋你的答案。', r'If Y is moved further down the runway, how would the time for the card to block Y change? Explain your answer.',
       r'時間會縮短，因為小車在更低的位置速率較大，卡較快經過光束。', r'The time becomes shorter, because the trolley moves faster further down the runway and the card passes the beam more quickly.', '1')],
    **both(runway)))

# X-SQ4 中：電磁鐵及觸發板，數據表
hs = [0.300, 0.500, 0.700, 0.900, 1.100]
gt = 9.79
ts = [float(sf(math.sqrt(2 * h / gt), 3)) for h in hs]
t2s = [t ** 2 for t in ts]
gm = 2 * hs[-1] / float(sf(t2s[-1], 3))
NUM['XSQ4'] = (gm, gm)
rz = [('$h$ / m', ['%.3f' % h for h in hs]), ('$t$ / s', ['%.3f' % t for t in ts]),
      ('$t^2$ / s$^2$', [sf(t2s[0], 3), '', sf(t2s[2], 3), '', sf(t2s[4], 3)])]
Q.append(sq(2,
    r'一名學生用電磁鐵、觸發板及電子計時器量度 $g$。鋼球由靜止落下高度 $h$，計時器量得下落時間 $t$。結果如下表所示。',
    r'A student uses an electromagnet, a trap door and an electronic timer to measure $g$. A steel ball falls from rest through a height $h$ and the timer measures the time of fall $t$. The results are shown in the table.',
    [P(2, 2, r'完成表中 $t^2$ 一行的兩個空格（取三位有效數字）。', r'Complete the two blanks in the $t^2$ row of the table (to 3 significant figures).',
       r'%s s$^2$（1A）；%s s$^2$（1A）' % (sf(t2s[1], 3), sf(t2s[3], 3)), r'%s s$^2$ (1A); %s s$^2$ (1A)' % (sf(t2s[1], 3), sf(t2s[3], 3)), '1A+1A'),
     P(2, 3, r'解釋為何 $h$ 對 $t^2$ 的線圖應是一條穿過原點的直線。', r'Explain why the graph of $h$ against $t^2$ should be a straight line through the origin.',
       r'球由靜止開始（$u=0$）作勻加速運動，$h=\dfrac12gt^2$（1）。$g$ 是常數，所以 $h$ 與 $t^2$ 成正比，線圖是一條穿過原點的直線（1）。',
       r'The ball starts from rest ($u=0$) with uniform acceleration, so $h=\dfrac12gt^2$ (1). As $g$ is constant, $h$ is directly proportional to $t^2$ and the graph is a straight line through the origin (1).', '1+1'),
     P(2, 3, r'最佳擬合直線穿過原點及點 $(%s\text{ s}^2,\ 1.100\text{ m})$。求 $g$。' % sf(t2s[4], 3), r'The best-fit line passes through the origin and the point $(%s\text{ s}^2,\ 1.100\text{ m})$. Find $g$.' % sf(t2s[4], 3),
       r'斜率 $=\dfrac{1.100}{%s}=\dfrac g2$（1M）；$g=%s$ %s（1A）' % (sf(t2s[4], 3), sf(gm, 3), U2),
       r'Slope $=\dfrac{1.100}{%s}=\dfrac g2$ (1M); $g=%s$ %s (1A)' % (sf(t2s[4], 3), sf(gm, 3), U2), '1M+1A')],
    fig=table(rz, hw=1.8, cw=1.25)))

# X-SQ5 難：電磁鐵延遲
h1, h2, t1, t2 = 0.500, 1.250, 0.334, 0.520
g1 = 2 * h2 / t2 ** 2
gm = 2 * (math.sqrt(h2) - math.sqrt(h1)) ** 2 / (t2 - t1) ** 2
dl = t1 - math.sqrt(2 * h1 / gm)
NUM['XSQ5'] = (gm, gm)
Q.append(sq(3,
    r'一名學生用下圖的裝置量度 $g$。關掉電磁鐵時計時器開始計時，鋼球撞落觸發板時計時器停止。電磁鐵的磁性要一段固定的延遲時間 $\delta$ 才消失，球才開始下落。下落高度 $h=0.500$ m 時，計時器讀數為 0.334 s；$h=1.250$ m 時，讀數為 0.520 s。',
    r'A student measures $g$ with the apparatus shown. The timer starts when the electromagnet is switched off and stops when the ball hits the trap door. The magnetism of the electromagnet takes a constant delay $\delta$ to disappear before the ball starts to fall. For a height of fall $h=0.500$ m the timer reads 0.334 s; for $h=1.250$ m it reads 0.520 s.',
    [P(2, 2, r'只用 $h=1.250$ m 的數據，並假設 $\delta=0$，計算 $g$。', r'Using only the data for $h=1.250$ m and assuming $\delta=0$, calculate $g$.',
       r'$1.250=\dfrac12g(0.520)^2$（1M），$g=%s$ %s（1A）' % (sf(g1, 3), U2), r'$1.250=\dfrac12g(0.520)^2$ (1M), $g=%s$ %s (1A)' % (sf(g1, 3), U2), '1M+1A'),
     P(1, 2, r'解釋為何 (a) 的答案比實際的 $g$ 小。', r'Explain why the answer to (a) is smaller than the actual value of $g$.',
       r'計時器讀數包括延遲時間，比真正的下落時間長；$g=\dfrac{2h}{t^2}$，$t$ 偏大所以 $g$ 偏小。', r'The timer reading includes the delay and is longer than the actual time of fall; since $g=\dfrac{2h}{t^2}$, a larger $t$ gives a smaller $g$.', '1'),
     P(3, 4, r'真正的下落時間是 $(t-\delta)$。利用兩組數據消去 $\delta$，求 $g$ 及 $\delta$。', r'The actual time of fall is $(t-\delta)$. Use both sets of data to eliminate $\delta$ and find $g$ and $\delta$.',
       r'$t-\delta=\sqrt{\dfrac{2h}{g}}$，兩式相減：$0.520-0.334=\sqrt{\dfrac2g}\left(\sqrt{1.250}-\sqrt{0.500}\right)$（1M）；$g=%s$ %s（1A）；$\delta=0.334-\sqrt{\dfrac{2\times0.500}{%s}}=%s$ s（1A）' % (sf(gm, 3), U2, sf(gm, 3), sf(dl, 2)),
       r'$t-\delta=\sqrt{\dfrac{2h}{g}}$; subtracting the two equations: $0.520-0.334=\sqrt{\dfrac2g}\left(\sqrt{1.250}-\sqrt{0.500}\right)$ (1M); $g=%s$ %s (1A); $\delta=0.334-\sqrt{\dfrac{2\times0.500}{%s}}=%s$ s (1A)' % (sf(gm, 3), U2, sf(gm, 3), sf(dl, 2)), '1M+1A+1A')],
    **both(dropapp, 'pad', '$h$')))

# X-SQ6 中：頻閃照片（由靜止釋放）
T25 = 0.05
from decimal import Decimal as _D, ROUND_HALF_UP as _RH
pos6 = [float(_D(repr(100 * 0.5 * GV * (T25 * k) ** 2)).quantize(_D('0.01'), rounding=_RH)) for k in range(6)]
sep6 = [pos6[i + 1] - pos6[i] for i in range(5)]
dd6 = [sep6[i + 1] - sep6[i] for i in range(4)]
dav6 = sum(dd6) / 4 / 100
g6 = dav6 / T25 ** 2
NUM['XSQ6'] = (g6, 9.81)
g6d = float(sf(dav6, 3)) / T25 ** 2          # 用三位有效數字的 Δs 計算
g6s = 2 * pos6[5] / 100 / (5 * T25) ** 2      # 用 s=½gt² 計算
Q.append(sq(2,
    r'一個球在頻閃燈閃光的一刻由靜止釋放，頻閃燈的頻率是 20 Hz。下圖是球的頻閃照片，圖旁的數字是由米尺讀出各影像的位置（由釋放點向下量度）。',
    r'A ball is released from rest at the instant of a flash of a 20 Hz stroboscope. The figure shows the stroboscopic photograph of the ball; the numbers are the positions of the images read from a metre rule (measured downwards from the point of release).',
    [P(1, 1, r'相鄰兩個影像相隔多少時間？', r'What is the time interval between two successive images?', r'$\dfrac1{20}=0.05$ s', r'$\dfrac1{20}=0.05$ s', '1A'),
     P(2, 3, r'求相鄰影像之間的距離，並用這些距離說明球作勻加速運動。', r'Find the separations between successive images and use them to show that the ball has uniform acceleration.',
       r'距離：%s cm（1）。相鄰距離每次增加約 %s cm，大致不變，所以是勻加速運動（1）。' % ('、'.join('%.2f' % x for x in sep6), '%.2f' % (dav6 * 100)),
       r'Separations: %s cm (1). They increase by about %s cm each time, roughly constant, so the acceleration is uniform (1).' % (', '.join('%.2f' % x for x in sep6), '%.2f' % (dav6 * 100)), '1+1'),
     P(2, 3, r'求 $g$。', r'Find $g$.',
       r'$\Delta s=gT^2$：$g=\dfrac{%s}{0.05^2}$（1M）$=%s$ %s（1A）（或用 $s=\dfrac12gt^2$，$%s=\dfrac12g(0.25)^2$，$g=%s$ %s；%s–%s %s 均可）' % (sf(dav6, 3), sf(g6d, 3), U2, '%.4f' % (pos6[5] / 100), sf(g6s, 3), U2, sf(g6d, 3), sf(g6s, 3), U2),
       r'$\Delta s=gT^2$: $g=\dfrac{%s}{0.05^2}$ (1M) $=%s$ %s (1A) (or using $s=\dfrac12gt^2$, $%s=\dfrac12g(0.25)^2$, $g=%s$ %s; accept %s–%s %s)' % (sf(dav6, 3), sf(g6d, 3), U2, '%.4f' % (pos6[5] / 100), sf(g6s, 3), U2, sf(g6d, 3), sf(g6s, 3), U2), '1M+1A'),
     P(1, 2, r'與用秒錶計時相比，用頻閃照片的一個好處是甚麼？', r'State one advantage of using a stroboscopic photograph instead of timing with a stopwatch.',
       r'沒有人的反應時間誤差（或：可以同時得到多組位置和時間的數據）。', r'There is no error due to human reaction time (or: many sets of position–time data are obtained at once).', '1')],
    **both(strobe, pos6, k=0.25, r=0.1, labels=['%.2f cm' % p for p in pos6])))

# X-SQ7 易：秒錶量度 g
h, t = 1.80, 0.62
gm = 2 * h / t ** 2
NUM['XSQ7'] = (gm, 9.365)
Q.append(sq(1,
    r'一名學生把一個網球由 1.80 m 高處靜止放下，並用手按秒錶量度網球落地所需的時間，量得 0.62 s。',
    r'A student releases a tennis ball from rest at a height of 1.80 m and uses a hand-operated stopwatch to measure the time taken for the ball to reach the ground. The reading is 0.62 s.',
    [P(2, 2, r'由這組數據計算 $g$。', r'Calculate $g$ from this set of data.',
       r'$1.80=\dfrac12g(0.62)^2$（1M），$g=%s$ %s（1A）' % (sf(gm, 3), U2), r'$1.80=\dfrac12g(0.62)^2$ (1M), $g=%s$ %s (1A)' % (sf(gm, 3), U2), '1M+1A'),
     P(1, 2, r'解釋為何這個方法量得的時間並不可靠。', r'Explain why the time measured by this method is not reliable.',
       r'人的反應時間（約 0.2 s）與下落時間相比並不小，按秒錶的誤差很大。', r'Human reaction time (about 0.2 s) is not small compared with the time of fall, so the timing error is large.', '1'),
     P(2, 3, r'建議兩個改善這個實驗的方法。', r'Suggest two ways to improve this experiment.',
       r'任何兩項（各 1）：增加下落高度；用電子計時器／光閘／頻閃照片計時；重複量度取平均值；改用較細而密度較大的球（如鋼球）以減少空氣阻力的影響。',
       r'Any two (1 each): increase the height of fall; time with an electronic timer / light gates / stroboscopic photograph; repeat and take an average; use a small dense ball (e.g. a steel ball) to reduce the effect of air resistance.', '1+1')]))

# X-SQ8 中：運動感應器 v–t 圖
sl8 = 4.8 / 0.5
dist8 = 0.5 * 0.5 * 4.8
NUM['XSQ8'] = (sl8, 9.6)
Q.append(sq(2,
    r'一名學生把運動感應器放在高處，量度一個球由靜止下落時的速度，取向下為正。數據記錄器畫出的 $v$–$t$ 圖如下。',
    r'A student places a motion sensor high up to measure the velocity of a ball falling from rest, taking downwards as positive. The $v$–$t$ graph plotted by the data-logger is shown.',
    [P(2, 2, r'由線圖求球的加速度。', r'Find the acceleration of the ball from the graph.',
       r'斜率 $=\dfrac{4.8-0}{0.50-0}$（1M）$=%s$ %s（1A）' % (sf(sl8, 2), U2), r'Slope $=\dfrac{4.8-0}{0.50-0}$ (1M) $=%s$ %s (1A)' % (sf(sl8, 2), U2), '1M+1A'),
     P(1, 2, r'所得的值比 9.81 %s 小。提出一個可能的原因。' % U2, r'The value obtained is smaller than 9.81 %s. Suggest one possible reason.' % U2,
       r'空氣阻力影響球的運動（或：感應器量度有誤差）。', r'Air resistance affects the motion of the ball (or: measurement error of the sensor).', '1'),
     P(2, 2, r'求球在首 0.50 s 內下落的距離。', r'Find the distance fallen by the ball in the first 0.50 s.',
       r'面積 $=\dfrac12\times0.50\times4.8$（1M）$=%s$ m（1A）' % sf(dist8, 2), r'Area $=\dfrac12\times0.50\times4.8$ (1M) $=%s$ m (1A)' % sf(dist8, 2), '1M+1A')],
    fig=graph(0.5, 0.1, 0, 5, 1, [([(0, 0), (0.5, 4.8)], 'very thick')], u=0.9, grid=True, minor=5, guides=[(0.5, 4.8)],
              labels=[(0.5, 4.8, '(0.50, 4.8)', 'above left')])))

# X-SQ9 中：自由落體紙帶數據表
Ls9 = [2.50, 4.04, 5.58, 7.12]
vs9 = [L / 100 / 0.04 for L in Ls9]
a9 = (Ls9[3] - Ls9[0]) / 3 / 100 / 0.04 ** 2
NUM['XSQ9'] = (a9, 9.625)
rz9 = [('段 / section', ['1', '2', '3', '4']), ('長度 / cm', ['%.2f' % L for L in Ls9])]
rz9z = [('段', ['1', '2', '3', '4']), ('長度 / cm', ['%.2f' % L for L in Ls9])]
rz9e = [('Section', ['1', '2', '3', '4']), ('Length / cm', ['%.2f' % L for L in Ls9])]
Q.append(sq(2,
    r'一個重物拖着紙帶穿過一部 50 Hz 的打點計時器下落。紙帶由某點起每 2 個間隔分成一段，連續四段的長度如下表所示。',
    r'A falling weight pulls a tape through a 50 Hz ticker-tape timer. Starting from a certain dot, the tape is divided into sections of 2 intervals each. The lengths of four consecutive sections are shown in the table.',
    [P(2, 2, r'求重物在第 1 段及第 4 段的平均速度。', r'Find the average velocities of the weight in section 1 and section 4.',
       r'每段 0.04 s。第 1 段：$\dfrac{0.0250}{0.04}=%s$ %s（1A）；第 4 段：$\dfrac{0.0712}{0.04}=%s$ %s（1A）' % (sf(vs9[0], 3), U, sf(vs9[3], 3), U),
       r'Each section lasts 0.04 s. Section 1: $\dfrac{0.0250}{0.04}=%s$ %s (1A); section 4: $\dfrac{0.0712}{0.04}=%s$ %s (1A)' % (sf(vs9[0], 3), U, sf(vs9[3], 3), U), '1A+1A'),
     P(2, 3, r'求重物的加速度。', r'Find the acceleration of the weight.',
       r'兩個中間時刻相隔 $3\times0.04=0.12$ s；$a=\dfrac{%s-%s}{0.12}$（1M）$=%s$ %s（1A）' % (sf(vs9[3], 3), sf(vs9[0], 3), sf(a9, 3), U2),
       r'The two mid-times are $3\times0.04=0.12$ s apart; $a=\dfrac{%s-%s}{0.12}$ (1M) $=%s$ %s (1A)' % (sf(vs9[3], 3), sf(vs9[0], 3), sf(a9, 3), U2), '1M+1A'),
     P(1, 2, r'所得加速度比 9.81 %s 小。指出一個原因。' % U2, r'The acceleration found is smaller than 9.81 %s. State one reason.' % U2,
       r'紙帶與打點計時器之間有摩擦（或：空氣阻力）。', r'There is friction between the tape and the timer (or: air resistance).', '1')],
    fig_zh=table(rz9z, hw=1.8, cw=1.1), fig_en=table(rz9e, hw=1.8, cw=1.1)))

# X-SQ10 難：光閘、不同高度，v² 對 h
d10, r10 = 0.0150, 0.0075
hs10 = [0.200, 0.400, 0.600, 0.800]
tb10 = [float('%.2f' % (1000 * d10 / math.sqrt(2 * GV * (h + r10)))) for h in hs10]
v3 = d10 / (tb10[2] / 1000)
g10 = 19.6 / 2
rz10z = [('$h$ / m', ['%.3f' % h for h in hs10]), ('遮擋時間 / ms', ['%.2f' % t for t in tb10])]
rz10e = [('$h$ / m', ['%.3f' % h for h in hs10]), ('Time blocked / ms', ['%.2f' % t for t in tb10])]
NUM['XSQ10'] = (v3, 3.456)
Q.append(sq(3,
    r'一個直徑 1.50 cm 的鋼球由靜止釋放，釋放時球的底部在光閘光束上方 $h$ 處。光閘記錄鋼球遮擋光束的時間。學生改變 $h$，結果如下表。',
    r'A steel ball of diameter 1.50 cm is released from rest with its bottom at a height $h$ above the beam of a light gate. The light gate records the time for which the ball blocks the beam. The student varies $h$ and the results are shown in the table.',
    [P(2, 2, r'求 $h=0.600$ m 時鋼球經過光閘的速率。', r'Find the speed of the ball as it passes the light gate when $h=0.600$ m.',
       r'$v=\dfrac{0.0150}{%s\times10^{-3}}$（1M）$=%s$ %s（1A）' % ('%.2f' % tb10[2], sf(v3, 3), U),
       r'$v=\dfrac{0.0150}{%s\times10^{-3}}$ (1M) $=%s$ %s (1A)' % ('%.2f' % tb10[2], sf(v3, 3), U), '1M+1A'),
     P(2, 2, r'學生繪畫 $v^2$ 對 $h$ 的線圖，得到一條斜率為 19.6 m s$^{-2}$ 的直線。求 $g$。', r'The student plots $v^2$ against $h$ and obtains a straight line of slope 19.6 m s$^{-2}$. Find $g$.',
       r'$v^2=2gh$（或 $v^2=2gh+$ 常數），斜率 $=2g$（1M）；$g=%s$ %s（1A）' % (sf(g10, 3), U2), r'$v^2=2gh$ (or $v^2=2gh+$ constant), slope $=2g$ (1M); $g=%s$ %s (1A)' % (sf(g10, 3), U2), '1M+1A'),
     P(2, 3, r'若改用一個大小相同、但空氣阻力的影響不可忽略的輕球（例如乒乓球）重做實驗，$v^2$ 對 $h$ 線圖的斜率會怎樣改變？解釋你的答案。', r'If the experiment is repeated with a light ball of the same size for which air resistance is not negligible (e.g. a table-tennis ball), how would the slope of the graph of $v^2$ against $h$ change? Explain your answer.',
       r'斜率會較小（而且線圖在 $h$ 較大時會向下彎）（1）。空氣阻力令球的加速度小於 $g$，在同一高度 $h$ 時速率較小，$v^2$ 較小（1）。',
       r'The slope would be smaller (and the graph would bend downwards at larger $h$) (1). Air resistance makes the acceleration of the ball less than $g$, so at the same height $h$ the speed, and hence $v^2$, is smaller (1).', '1+1')],
    fig_zh=table(rz10z, hw=2.6, cw=1.1), fig_en=table(rz10e, hw=2.9, cw=1.1)))

# =====================================================================
# 課題 exp：S（7）
# =====================================================================
v = 0.128 / (8 * 0.02)
NUM['XS1'] = (v, 0.8)
Q.append(s(1, 2, 2,
    r'一部 50 Hz 的打點計時器在紙帶上打點。紙帶上某段有 8 個間隔，長 12.8 cm。求紙帶在這段時間內的平均速率。',
    r'A 50 Hz ticker-tape timer makes dots on a tape. A section of the tape containing 8 intervals is 12.8 cm long. Find the average speed of the tape over this section.',
    r'時間 $=8\times0.02=0.16$ s（1M）；平均速率 $=\dfrac{0.128}{0.16}=%s$ %s（1A）' % (sf(v, 2), U),
    r'Time $=8\times0.02=0.16$ s (1M); average speed $=\dfrac{0.128}{0.16}=%s$ %s (1A)' % (sf(v, 2), U)))

v = 0.030 / 0.015
Q.append(s(1, 2, 2,
    r'一張寬 3.0 cm 的卡裝在一輛滑車上。滑車經過光閘時，卡遮擋光束 0.015 s。求滑車經過光閘時的速率。',
    r'A card of width 3.0 cm is fixed on a glider. When the glider passes a light gate, the card blocks the beam for 0.015 s. Find the speed of the glider as it passes the light gate.',
    r'$v=\dfrac{0.030}{0.015}$（1M）$=%s$ %s（1A）' % (sf(v, 2), U),
    r'$v=\dfrac{0.030}{0.015}$ (1M) $=%s$ %s (1A)' % (sf(v, 2), U)))

v = 0.150 * 30
Q.append(s(1, 2, 2,
    r'用 30 Hz 的頻閃燈拍攝一個在桌上滾動的球，照片中相鄰兩個影像相距 15.0 cm。求球在這段時間內的平均速率。',
    r'A ball rolling on a table is photographed with a 30 Hz stroboscope. Two successive images are 15.0 cm apart. Find the average speed of the ball over this interval.',
    r'時間 $=\dfrac1{30}$ s（1M）；平均速率 $=0.150\times30=%s$ %s（1A）' % (sf(v, 2), U),
    r'Time $=\dfrac1{30}$ s (1M); average speed $=0.150\times30=%s$ %s (1A)' % (sf(v, 2), U)))

gm = 2 * 1.70 / 0.35
NUM['XS4'] = (gm, 9.714)
Q.append(s(2, 2, 3,
    r'一名學生量度物體由靜止落下的距離 $s$ 及時間 $t$，繪畫 $s$ 對 $t^2$ 的線圖，得到一條穿過原點及點 $(0.35\text{ s}^2,\ 1.70\text{ m})$ 的直線。求 $g$。',
    r'A student measures the distance $s$ fallen from rest and the time $t$, and plots $s$ against $t^2$. A straight line through the origin and the point $(0.35\text{ s}^2,\ 1.70\text{ m})$ is obtained. Find $g$.',
    r'$s=\dfrac12gt^2$，斜率 $=\dfrac g2=\dfrac{1.70}{0.35}$（1M）；$g=%s$ %s（1A）' % (sf(gm, 3), U2),
    r'$s=\dfrac12gt^2$, slope $=\dfrac g2=\dfrac{1.70}{0.35}$ (1M); $g=%s$ %s (1A)' % (sf(gm, 3), U2)))

a = (0.242 - 0.146) / 0.1 ** 2
NUM['XS5'] = (a, 9.6)
Q.append(s(2, 3, 3,
    r'一個重物拖着紙帶穿過 50 Hz 的打點計時器下落。紙帶上連續兩段、每段 5 個間隔的長度分別是 14.6 cm 和 24.2 cm。求重物的加速度。',
    r'A falling weight pulls a tape through a 50 Hz ticker-tape timer. Two consecutive sections of the tape, each of 5 intervals, are 14.6 cm and 24.2 cm long. Find the acceleration of the weight.',
    r'每段 0.10 s；平均速度分別為 1.46 %s 和 2.42 %s（1M），兩個中間時刻相隔 0.10 s（1M）；$a=\dfrac{2.42-1.46}{0.10}=%s$ %s（1A）' % (U, U, sf(a, 2), U2),
    r'Each section lasts 0.10 s; the average velocities are 1.46 %s and 2.42 %s (1M), and the two mid-times are 0.10 s apart (1M); $a=\dfrac{2.42-1.46}{0.10}=%s$ %s (1A)' % (U, U, sf(a, 2), U2)))

gm = (3.40 ** 2 - 1.50 ** 2) / (2 * 0.475)
NUM['XS6'] = (gm, 9.8)
Q.append(s(2, 2, 3,
    r'一個鋼球垂直下落，先後經過兩個相距 0.475 m 的光閘，量得的速率分別是 1.50 %s 和 3.40 %s。求 $g$。' % (U, U),
    r'A steel ball falls vertically and passes two light gates 0.475 m apart. The measured speeds are 1.50 %s and 3.40 %s respectively. Find $g$.' % (U, U),
    r'$v^2=u^2+2gs$：$3.40^2=1.50^2+2g(0.475)$（1M）；$g=%s$ %s（1A）' % (sf(gm, 3), U2),
    r'$v^2=u^2+2gs$: $3.40^2=1.50^2+2g(0.475)$ (1M); $g=%s$ %s (1A)' % (sf(gm, 3), U2)))

gm = 0.0854 / (0.5 * (0.20 ** 2 - 0.15 ** 2))
NUM['XS7'] = (gm, 9.76)
Q.append(s(3, 3, 4,
    r'一個球在 20 Hz 頻閃燈第一次閃光時由靜止釋放（釋放時的影像為第 0 個影像）。照片中第 3 個與第 4 個影像相距 8.54 cm。求 $g$。',
    r'A ball is released from rest at the first flash of a 20 Hz stroboscope (the image at release is image 0). In the photograph, image 3 and image 4 are 8.54 cm apart. Find $g$.',
    r'第 3、4 個影像的時間分別為 0.15 s 和 0.20 s（1M）。$0.0854=\dfrac12g(0.20^2-0.15^2)$（1M）；$g=%s$ %s（1A）' % (sf(gm, 3), U2),
    r'Images 3 and 4 are at 0.15 s and 0.20 s (1M). $0.0854=\dfrac12g(0.20^2-0.15^2)$ (1M); $g=%s$ %s (1A)' % (sf(gm, 3), U2)))


def balloon_fig(lang, h_lab, vlab):
    s = PIC
    s += r'\draw[line width=0.8pt] (-1.5,0) -- (3.5,0);'
    s += r'\draw[line width=0.4pt] ' + ' '.join('(%.2f,0) -- (%.2f,-0.18)' % (-1.4 + i * 0.35, -1.55 + i * 0.35) for i in range(14)) + ';'
    s += r'\draw[line width=0.7pt,fill=gray!10] (0,5.2) circle (0.9);'
    s += r'\draw[line width=0.5pt] (-0.7,4.65) -- (-0.25,3.9) (0.7,4.65) -- (0.25,3.9);'
    s += r'\draw[line width=0.7pt,fill=gray!30] (-0.3,3.6) rectangle (0.3,3.9);'
    s += r'\draw[-{Stealth[length=2mm]},line width=0.6pt] (1.2,4.6) -- (1.2,5.6) node[right,font=\footnotesize] {%s};' % vlab
    s += r'\draw[fill=black] (0.45,3.55) rectangle (0.6,3.65);'
    s += r'\node[below,font=\footnotesize] at (0.55,3.5) {%s};' % {'zh': '相機', 'en': 'camera'}[lang]
    s += r'\draw[dashed,line width=0.3pt] (0.3,3.6) -- (2.6,3.6);'
    s += r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (2.4,3.6) -- (2.4,0) node[midway,right,font=\footnotesize] {%s};' % h_lab
    return s + END


# =====================================================================
# 課題 free：MC（17）
# =====================================================================
T = 'free'

# F-MC1 易：井深
t = 2.2
d = 0.5 * GV * t * t
Q.append(mc(1,
    r'一名學生把一塊石頭由井口靜止放下，2.2 s 後石頭到達水面。忽略空氣阻力。%s井口至水面的距離是多少？' % GS,
    r'A student releases a stone from rest at the top of a well. The stone reaches the water surface 2.2 s later. Neglect air resistance. %s What is the distance from the top of the well to the water surface?' % GE,
    '%s m' % sf(d, 3), ['%s m' % sf(2 * d, 3), '%s m' % sf(0.5 * GV * t, 3), '%s m' % sf(GV * t, 3)],
    r'$s=\dfrac12gt^2=\dfrac12(9.81)(2.2)^2=%s$ m。@1：漏了 $\dfrac12$；@2：用了 $\dfrac12gt$；@3：$gt$ 是速率，不是距離。' % sf(d, 3),
    r'$s=\dfrac12gt^2=\dfrac12(9.81)(2.2)^2=%s$ m. @1: the $\dfrac12$ was missed; @2: $\dfrac12gt$ was used; @3: $gt$ is a speed, not a distance.' % sf(d, 3)))

# F-MC2 易：a–t 圖（選圖）
kw = dict(ymin=-1.0)
Q.append(mcg(1,
    r'取向上為正。一個球被垂直向上拋出，然後在原處被接住。忽略空氣阻力。下列哪一幅圖最能表示球在空中時的加速度 $a$ 與時間 $t$ 的關係？',
    r'Take upwards as positive. A ball is thrown vertically upwards and is caught at the point of projection. Neglect air resistance. Which graph best shows the relationship between the acceleration $a$ of the ball and time $t$ while it is in the air?',
    ('$a$', [([(0, -0.6), (1, -0.6)], 'very thick')], kw),
    [('$a$', [([(0, 0.6), (1, 0.6)], 'very thick')], kw),
     ('$a$', [([(0, 0.8), (1, -0.8)], 'very thick')], kw),
     ('$a$', [([(0, -0.6), (0.5, -0.6), (0.5, 0), (0.5, -0.6), (1, -0.6)], 'very thick')], kw)],
    r'球在空中只受重力影響，加速度一直是 $g$，方向向下，所以是一條在時間軸下方的水平線。@1：方向錯了；@2：這是 $v$–$t$ 圖的形狀；@3：誤以為最高點的加速度是零。',
    r'In the air the ball accelerates at $g$ downwards throughout, so the graph is a horizontal line below the time axis. @1: wrong direction; @2: this is the shape of the $v$–$t$ graph; @3: wrongly assumes the acceleration is zero at the highest point.'))

# F-MC3 易：到最高點時間
u = 14.0
tt = u / GV
Q.append(mc(1,
    r'一個球以 14 %s 垂直向上拋出。忽略空氣阻力。%s球需多少時間到達最高點？' % (U, GS),
    r'A ball is thrown vertically upwards at 14 %s. Neglect air resistance. %s How long does the ball take to reach its highest point?' % (U, GE),
    '%s s' % sf(tt, 3), ['%s s' % sf(2 * tt, 3), '%s s' % sf(GV / u, 3), '%s s' % sf(u * u / (2 * GV), 3)],
    r'最高點 $v=0$：$0=14-9.81t$，$t=%s$ s。@1：這是上升及落回原處的總時間；@2：把 $g$ 除以 $u$；@3：$\dfrac{u^2}{2g}$ 是最大高度（m）。' % sf(tt, 3),
    r'At the highest point $v=0$: $0=14-9.81t$, $t=%s$ s. @1: this is the total time up and back down; @2: $g$ divided by $u$; @3: $\dfrac{u^2}{2g}$ is the maximum height (m).' % sf(tt, 3)))

# F-MC4 易：由 v–t 圖找最大高度
Q.append(mc(1,
    r'取向上為正。下列哪一項可由一個垂直上拋的球的 $v$–$t$ 圖求得球的最大高度？',
    r'Take upwards as positive. Which of the following, obtained from the $v$–$t$ graph of a ball projected vertically upwards, gives the maximum height of the ball?',
    ('由拋出至線圖與時間軸相交時，線圖與時間軸之間的面積', 'The area between the graph and the time axis from projection until the graph cuts the time axis'),
    [('線圖的斜率', 'The slope of the graph'), ('線圖與 $v$ 軸相交處的數值', 'The value at which the graph cuts the $v$ axis'),
     ('由拋出至球回到原處時，線圖與時間軸之間的總面積', 'The total area between the graph and the time axis from projection until the ball returns')],
    r'面積代表位移；由拋出至 $v=0$（最高點）的面積就是最大高度。@1：斜率是加速度；@2：這是初速；@3：回到原處時上、下兩部分面積相消，總位移為零。',
    r'Area represents displacement; the area from projection to $v=0$ (the highest point) is the maximum height. @1: the slope is the acceleration; @2: this is the initial velocity; @3: the areas above and below the axis cancel, giving zero total displacement.'))

# F-MC5 易：由 45 m 落下的時間
t = math.sqrt(2 * 45 / GV)
Q.append(mc(1,
    r'一個物體由 45 m 高處靜止落下。忽略空氣阻力。%s物體需多少時間到達地面？' % GS,
    r'An object falls from rest from a height of 45 m. Neglect air resistance. %s How long does it take to reach the ground?' % GE,
    '%s s' % sf(t, 3), ['%s s' % sf(45 / GV, 3), '%s s' % sf(90 / GV, 3), '%s s' % sf(math.sqrt(45 / GV), 3)],
    r'$45=\dfrac12(9.81)t^2$，$t=\sqrt{\dfrac{90}{9.81}}=%s$ s。@1：$\dfrac{45}{9.81}$；@2：$\dfrac{90}{9.81}$，忘了開方；@3：漏了 $\dfrac12$。' % sf(t, 3),
    r'$45=\dfrac12(9.81)t^2$, $t=\sqrt{\dfrac{90}{9.81}}=%s$ s. @1: $\dfrac{45}{9.81}$; @2: $\dfrac{90}{9.81}$, the square root was forgotten; @3: the $\dfrac12$ was missed.' % sf(t, 3)))

# F-MC6 中：同時落下及向下拋出的兩個球（判斷題）
Q.append(mcs(2,
    r'球 P 由高樓頂靜止落下；同一時刻，球 Q 由同一點以 5.0 %s 垂直向下拋出。兩球落地前，忽略空氣阻力，下列哪些敘述是正確的？\par (1) 兩球的加速度相同。\par (2) Q 和 P 的速率之差保持不變。\par (3) 兩球之間的距離保持不變。' % U,
    r'Ball P is released from rest at the top of a tall building. At the same instant, ball Q is thrown vertically downwards at 5.0 %s from the same point. Before the balls reach the ground, neglecting air resistance, which of the following statements are correct?\par (1) The two balls have the same acceleration.\par (2) The difference between the speeds of Q and P remains constant.\par (3) The distance between the two balls remains constant.' % U,
    '12', ['1', '13', '123'],
    r'(1) 兩球的加速度都是 $g$。(2) 兩球的速率每秒都增加 9.81 %s，所以 Q 的速率一直比 P 大 5.0 %s，差值不變。(3) 因為 Q 一直比 P 快 5.0 %s，兩球的距離每秒增加 5.0 m，不斷增加，所以 (3) 錯。' % (U, U, U),
    r'(1) Both accelerate at $g$. (2) Both speeds increase by 9.81 %s every second, so Q is always faster than P by 5.0 %s, a constant difference. (3) As Q is always 5.0 %s faster than P, the distance between them increases by 5.0 m every second, so (3) is wrong.' % (U, U, U)))

# F-MC7 中：由懸崖上拋，求落到崖底時間
u, H = 8.0, 30.0
t = (u + math.sqrt(u * u + 2 * GV * H)) / GV
tw1 = math.sqrt(2 * H / GV); tw2 = 2 * u / GV; tw3 = (-u + math.sqrt(u * u + 2 * GV * H)) / GV
NUM['FMC7'] = (t, 3.4196)
Q.append(mc(2,
    r'一個球在 30 m 高的懸崖頂以 8.0 %s 垂直向上拋出，其後落到崖底的地面。忽略空氣阻力。%s球由拋出至到達地面需時多少？' % (U, GS),
    r'A ball is thrown vertically upwards at 8.0 %s from the top of a cliff 30 m high and later lands on the ground at the foot of the cliff. Neglect air resistance. %s How long after projection does the ball reach the ground?' % (U, GE),
    '%s s' % sf(t, 3), ['%s s' % sf(tw1, 3), '%s s' % sf(tw2, 3), '%s s' % sf(tw3, 3)],
    r'取向上為正：$-30=8.0t-\dfrac12(9.81)t^2$，解得 $t=%s$ s（捨去負根）。@1：當作由靜止落下 30 m；@2：只是回到崖頂的時間；@3：把 $g$ 的符號弄錯，用了 $-30=8.0t+\dfrac12(9.81)t^2$。' % sf(t, 3),
    r'Take upwards as positive: $-30=8.0t-\dfrac12(9.81)t^2$, giving $t=%s$ s (rejecting the negative root). @1: treated as falling 30 m from rest; @2: only the time to return to the cliff top; @3: wrong sign of $g$, using $-30=8.0t+\dfrac12(9.81)t^2$.' % sf(t, 3)))

# F-MC8 中：向下拋，求高度
u, v = 5.0, 18.0
h = (v * v - u * u) / (2 * GV)
Q.append(mc(2,
    r'一名學生在橋上把一塊石頭以 5.0 %s 垂直向下拋出，石頭以 18 %s 的速率撞到水面。忽略空氣阻力。%s橋面離水面多高？' % (U, U, GS),
    r'A student on a bridge throws a stone vertically downwards at 5.0 %s. The stone hits the water at 18 %s. Neglect air resistance. %s How high is the bridge above the water?' % (U, U, GE),
    '%s m' % sf(h, 3), ['%s m' % sf(v * v / (2 * GV), 3), '%s m' % sf((v * v - u * u) / GV, 3), '%s m' % sf((v - u) ** 2 / (2 * GV), 3)],
    r'取向下為正：$18^2=5.0^2+2(9.81)s$，$s=%s$ m。@1：漏了初速，當作由靜止落下；@2：漏了 2；@3：把 $v^2-u^2$ 錯寫成 $(v-u)^2$。' % sf(h, 3),
    r'Take downwards as positive: $18^2=5.0^2+2(9.81)s$, $s=%s$ m. @1: the initial velocity was ignored (as if falling from rest); @2: the factor 2 was missed; @3: $v^2-u^2$ was wrongly written as $(v-u)^2$.' % sf(h, 3)))

# F-MC9 中：彈跳球 v–t 圖求落下高度
t1, v1, v2 = 0.60, 5.9, 4.0
tt2 = t1 + v2 / GV
h1 = 0.5 * t1 * v1; h2 = v2 ** 2 / (2 * GV)
Q.append(mc(2,
    r'取向上為正。一個球由靜止放下，撞地後反彈。下圖是球的 $v$–$t$ 圖的一部分。球是由離地多高放下的？',
    r'Take upwards as positive. A ball is released from rest, hits the ground and rebounds. The figure shows part of the $v$–$t$ graph of the ball. From what height above the ground was the ball released?',
    '%s m' % sf(h1, 3), ['%s m' % sf(2 * h1, 3), '%s m' % sf(h2, 3), '%s m' % sf(h1 + h2, 3)],
    r'落下高度 = 0 至 0.60 s 線圖與時間軸之間的面積 $=\dfrac12\times0.60\times5.9=%s$ m。@1：漏了 $\dfrac12$；@2：這是反彈的高度；@3：把兩段面積相加。' % sf(h1, 3),
    r'Height of release = area between the graph and the time axis from 0 to 0.60 s $=\dfrac12\times0.60\times5.9=%s$ m. @1: the $\dfrac12$ was missed; @2: this is the rebound height; @3: the two areas were added.' % sf(h1, 3),
    fig=graph(1.2, 0.2, -7, 5, 1, [([(0, 0), (t1, -v1)], 'very thick'), ([(t1, -v1), (t1, v2)], 'thick,dashed'), ([(t1, v2), (tt2, 0)], 'very thick')],
              u=0.9, uy=0.32, xt=[0.2, 0.4, 0.6, 0.8, 1.0], yt=[-v1, v2], guides=[(t1, -v1), (t1, v2)])))

# F-MC10 中：上升中的航拍機掉下零件
u, H = 2.5, 15.0
t = (u + math.sqrt(u * u + 2 * GV * H)) / GV
tw = (-u + math.sqrt(u * u + 2 * GV * H)) / GV
Q.append(mc(2,
    r'一部航拍機以 2.5 %s 的速度勻速垂直上升。航拍機離地 15 m 時，一個小零件從機身鬆脫。忽略空氣阻力。%s零件鬆脫後需多少時間到達地面？' % (U, GS),
    r'A drone rises vertically at a steady 2.5 %s. When the drone is 15 m above the ground, a small part comes loose from it. Neglect air resistance. %s How long after coming loose does the part reach the ground?' % (U, GE),
    '%s s' % sf(t, 3), ['%s s' % sf(math.sqrt(2 * H / GV), 3), '%s s' % sf(tw, 3), '%s s' % sf(H / u, 3)],
    r'零件鬆脫時的速度與航拍機相同，即 2.5 %s 向上。取向上為正：$-15=2.5t-\dfrac12(9.81)t^2$，$t=%s$ s。@1：誤以為零件由靜止落下；@2：誤把初速當作向下；@3：$\dfrac{15}{2.5}$，忽略了加速度。' % (U, sf(t, 3)),
    r'The part has the same velocity as the drone when it comes loose: 2.5 %s upwards. Taking upwards as positive: $-15=2.5t-\dfrac12(9.81)t^2$, $t=%s$ s. @1: wrongly assumes it falls from rest; @2: wrongly takes the initial velocity as downwards; @3: $\dfrac{15}{2.5}$, ignoring the acceleration.' % (U, sf(t, 3))))

# F-MC11 中：由 3.0 s 後的位移求初速
s3, t = 6.0, 3.0
u = (s3 + 0.5 * GV * t * t) / t
Q.append(mc(2,
    r'一個球由地面垂直向上拋出，3.0 s 後球在拋出點上方 6.0 m 處，正在下落。忽略空氣阻力。%s球的初速是多少？' % GS,
    r'A ball is thrown vertically upwards from the ground. 3.0 s later it is 6.0 m above the point of projection and is falling. Neglect air resistance. %s What is the initial speed of the ball?' % GE,
    '%s %s' % (sf(u, 3), U), ['2.00 %s' % U, '%s %s' % (sf((0.5 * GV * t * t - s3) / t, 3), U), '%s %s' % (sf(s3 / t + GV * t, 3), U)],
    r'取向上為正：$6.0=3.0u-\dfrac12(9.81)(3.0)^2$，$u=%s$ %s。@1：$\dfrac{6.0}{3.0}$，忽略了加速度；@2：位移的符號弄錯；@3：位移公式中漏了 $\dfrac12$（$6.0=3.0u-9.81(3.0)^2$）。' % (sf(u, 3), U),
    r'Take upwards as positive: $6.0=3.0u-\dfrac12(9.81)(3.0)^2$, $u=%s$ %s. @1: $\dfrac{6.0}{3.0}$, ignoring the acceleration; @2: wrong sign for the displacement; @3: the $\dfrac12$ in the displacement equation was missed ($6.0=3.0u-9.81(3.0)^2$).' % (sf(u, 3), U)))

# F-MC12 中：首 2.0 s 的路程
u, t = 12.0, 2.0
Hm = u * u / (2 * GV)
sd = u * t - 0.5 * GV * t * t
dist_ = Hm + (Hm - sd)
NUM['FMC12'] = (dist_, 10.30)
Q.append(mc(2,
    r'一個球以 12 %s 垂直向上拋出。忽略空氣阻力。%s球在拋出後首 2.0 s 內所走的路程是多少？' % (U, GS),
    r'A ball is thrown vertically upwards at 12 %s. Neglect air resistance. %s What is the distance travelled by the ball in the first 2.0 s after projection?' % (U, GE),
    '%s m' % sf(dist_, 3), ['%s m' % sf(sd, 3), '%s m' % sf(Hm, 3), '%s m' % sf(2 * Hm, 3)],
    r'最大高度 $=\dfrac{12^2}{2(9.81)}=%s$ m（在 1.22 s 時到達）。2.0 s 時位移 $=12(2.0)-\dfrac12(9.81)(2.0)^2=%s$ m。路程 $=%s+(%s-%s)=%s$ m。@1：這是位移；@2：只計了上升的距離；@3：誤以為球已回到拋出點。' % (sf(Hm, 3), sf(sd, 3), sf(Hm, 3), sf(Hm, 3), sf(sd, 3), sf(dist_, 3)),
    r'Maximum height $=\dfrac{12^2}{2(9.81)}=%s$ m (reached at 1.22 s). Displacement at 2.0 s $=12(2.0)-\dfrac12(9.81)(2.0)^2=%s$ m. Distance $=%s+(%s-%s)=%s$ m. @1: this is the displacement; @2: only the upward distance; @3: wrongly assumes the ball has returned to the point of projection.' % (sf(Hm, 3), sf(sd, 3), sf(Hm, 3), sf(Hm, 3), sf(sd, 3), sf(dist_, 3))))

# F-MC13 中：1.5 s 時的速度
u, t = 8.0, 1.5
v = u - GV * t
Q.append(mc(2,
    r'取向上為正。一個球以 8.0 %s 垂直向上拋出。忽略空氣阻力。%s球在拋出後 1.5 s 的速度是多少？' % (U, GS),
    r'Take upwards as positive. A ball is thrown vertically upwards at 8.0 %s. Neglect air resistance. %s What is the velocity of the ball 1.5 s after projection?' % (U, GE),
    r'$-%s$ %s' % (sf(-v, 3), U), [r'$+%s$ %s' % (sf(-v, 3), U), r'$+%s$ %s' % (sf(u + GV * t, 3), U), r'$-%s$ %s' % (sf(GV * t, 3), U)],
    r'$v=u+at=8.0+(-9.81)(1.5)=-%s$ %s，負號表示球正在向下運動。@1：忽略了負號；@2：把 $g$ 當作正值；@3：漏了初速。' % (sf(-v, 3), U),
    r'$v=u+at=8.0+(-9.81)(1.5)=-%s$ %s; the negative sign means the ball is moving downwards. @1: the sign was ignored; @2: $g$ was taken as positive; @3: the initial velocity was missed.' % (sf(-v, 3), U)))

# F-MC14 難：兩次經過同一點
h, dt = 2.0, 1.2
vP = GV * dt / 2
u = math.sqrt(vP ** 2 + 2 * GV * h)
NUM['FMC14'] = (u, 8.595)
Q.append(mc(3,
    r'一個球由地面垂直向上拋出，它先後兩次經過拋出點上方 2.0 m 的 P 點，兩次相隔 1.2 s。忽略空氣阻力。%s球的初速是多少？' % GS,
    r'A ball is thrown vertically upwards from the ground. It passes point P, 2.0 m above the point of projection, twice, with the two passings 1.2 s apart. Neglect air resistance. %s What is the initial speed of the ball?' % GE,
    '%s %s' % (sf(u, 3), U), ['%s %s' % (sf(vP, 3), U), '%s %s' % (sf(math.sqrt(vP ** 2 + GV * h), 3), U), '%s %s' % (sf(GV * dt, 3), U)],
    r'由 P 上升至最高點再落回 P 的運動對稱，上升部分用 0.60 s，所以球經過 P 時的速率 $=9.81\times0.60=%s$ %s。$u^2=%s^2+2(9.81)(2.0)$，$u=%s$ %s。@1：這只是經過 P 時的速率；@2：漏了 2；@3：把 1.2 s 全當作上升時間。' % (sf(vP, 3), U, sf(vP, 3), sf(u, 3), U),
    r'The motion from P up to the top and back to P is symmetric, so rising from P takes 0.60 s and the speed at P $=9.81\times0.60=%s$ %s. $u^2=%s^2+2(9.81)(2.0)$, $u=%s$ %s. @1: this is only the speed at P; @2: the factor 2 was missed; @3: the whole 1.2 s was taken as the rising time.' % (sf(vP, 3), U, sf(vP, 3), sf(u, 3), U)))

# F-MC15 難：一個落下、一個上拋，何時相遇
H, u = 27.0, 18.0
tm = H / u
Q.append(mc(3,
    r'球 A 由 27 m 高處靜止落下；同一時刻，球 B 在 A 的正下方由地面以 18 %s 垂直向上拋出。忽略空氣阻力。%s兩球何時相遇？' % (U, GS),
    r'Ball A is released from rest at a height of 27 m. At the same instant, ball B is thrown vertically upwards at 18 %s from the ground directly below A. Neglect air resistance. %s When do the two balls meet?' % (U, GE),
    '%s s' % sf(tm, 3), ['%s s' % sf(math.sqrt(2 * H / GV), 3), '%s s' % sf(u / GV, 3), '%s s' % sf(H / (2 * u), 3)],
    r'A 下落 $\dfrac12gt^2$，B 上升 $18t-\dfrac12gt^2$。相遇時兩者之和 = 27 m：$18t=27$，$t=%s$ s（兩球的加速度相同，$g$ 的效應互相抵消）。@1：A 落到地面的時間；@2：B 到達最高點的時間；@3：多除了 2。' % sf(tm, 3),
    r'A falls $\dfrac12gt^2$ and B rises $18t-\dfrac12gt^2$. They meet when the sum is 27 m: $18t=27$, $t=%s$ s (both have the same acceleration, so the effect of $g$ cancels). @1: the time for A to reach the ground; @2: the time for B to reach its highest point; @3: an extra factor of 2.' % sf(tm, 3)))

# F-MC16 難：由 1.0 s 時的高度求最大高度
h1 = 10.0
u = h1 + 0.5 * GV
Hm = u * u / (2 * GV)
uw = h1 + GV
NUM['FMC16'] = (Hm, 11.32)
Q.append(mc(3,
    r'一個球由地面垂直向上拋出，拋出後 1.0 s 時球仍在上升，並在地面上方 10 m。忽略空氣阻力。%s球能到達的最大高度是多少？' % GS,
    r'A ball is thrown vertically upwards from the ground. 1.0 s after projection it is still rising and is 10 m above the ground. Neglect air resistance. %s What is the maximum height reached by the ball?' % GE,
    '%s m' % sf(Hm, 3), ['10.0 m', '%s m' % sf(u * u / GV, 3), '%s m' % sf(uw * uw / (2 * GV), 3)],
    r'$10=u(1.0)-\dfrac12(9.81)(1.0)^2$，$u=%s$ %s；最大高度 $=\dfrac{u^2}{2g}=%s$ m。@1：球在 1.0 s 時仍在上升，10 m 不是最大高度；@2：漏了 2；@3：在位移公式中漏了 $\dfrac12$，得 $u=19.81$ %s。' % (sf(u, 4), U, sf(Hm, 3), U),
    r'$10=u(1.0)-\dfrac12(9.81)(1.0)^2$, $u=%s$ %s; maximum height $=\dfrac{u^2}{2g}=%s$ m. @1: the ball is still rising at 1.0 s, so 10 m is not the maximum; @2: the factor 2 was missed; @3: the $\dfrac12$ in the displacement equation was missed, giving $u=19.81$ %s.' % (sf(u, 4), U, sf(Hm, 3), U)))

# F-MC17 難：彈跳球 v–t 圖（選圖）
cor = [(0, 0), (0.3, -0.9), (0.3, 0.63), (0.72, -0.63), (0.72, 0.44), (1.0, -0.4)]
w1 = [(0, 0), (0.3, -0.9), (0.3, 0.9), (0.9, -0.9), (0.9, 0.9), (1.0, 0.6)]
w2 = [(0, 0), (0.3, -0.9), (0.3, 0.63), (0.51, -0.63), (0.51, 0.44), (0.657, -0.44), (0.657, 0.31), (0.76, -0.31)]
w3 = [(x, -y) for x, y in cor]
kw = dict(ymin=-1.0)
Q.append(mcg(3,
    r'取向上為正。一個球由靜止放下，落地後多次反彈，每次反彈時速率都減少。忽略空氣阻力及球與地面接觸的時間。下列哪一幅 $v$–$t$ 圖最能表示球的運動？',
    r'Take upwards as positive. A ball is released from rest and bounces several times on the ground, losing speed at each bounce. Neglect air resistance and the time of contact with the ground. Which $v$–$t$ graph best represents the motion of the ball?',
    ('$v$', [(cor, 'thick')], kw),
    [('$v$', [(w1, 'thick')], kw), ('$v$', [(w2, 'thick')], kw), ('$v$', [(w3, 'thick')], kw)],
    r'球在空中的加速度一直是 $-g$，所以每段斜線的斜率相同（互相平行）；每次反彈時速度由負值突變為較小的正值。@1：反彈速率沒有減少；@2：反彈後線段較陡，即加速度改變了；@3：正負方向弄反了，球放下後應向下（負）運動。',
    r'In the air the acceleration is always $-g$, so all sloping segments have the same slope (parallel); at each bounce the velocity jumps from negative to a smaller positive value. @1: the rebound speed does not decrease; @2: segments after the bounce are steeper, i.e. the acceleration changes; @3: the signs are reversed: after release the ball should move downwards (negative).'))

# =====================================================================
# 課題 free：SQ（10）
# =====================================================================
T = 'free'

# F-SQ1 易：露台掉下花盆（已知撞地速率）
vg = 14.0
t = vg / GV; h = vg * vg / (2 * GV)
NUM['FSQ1'] = (h, 9.990)
Q.append(sq(1,
    r'一個花盆由露台邊緣靜止掉下，撞到地面時的速率是 14.0 %s。忽略空氣阻力。%s' % (U, GS),
    r'A flowerpot falls from rest from the edge of a balcony and hits the ground at a speed of 14.0 %s. Neglect air resistance. %s' % (U, GE),
    [P(2, 2, r'求花盆下落所需的時間。', r'Find the time taken for the flowerpot to fall.',
       r'$14.0=0+9.81t$（1M），$t=%s$ s（1A）' % sf(t, 3), r'$14.0=0+9.81t$ (1M), $t=%s$ s (1A)' % sf(t, 3), '1M+1A'),
     P(2, 2, r'求露台離地面的高度。', r'Find the height of the balcony above the ground.',
       r'$14.0^2=0+2(9.81)s$（1M），$s=%s$ m（1A）' % sf(h, 3), r'$14.0^2=0+2(9.81)s$ (1M), $s=%s$ m (1A)' % sf(h, 3), '1M+1A')]))

# F-SQ2 易：上拋及畫 v–t 圖
u = 13.5
tt = u / GV; Hm = u * u / (2 * GV)
NUM['FSQ2'] = (Hm, 9.289)
Q.append(sq(1,
    r'一名學生把一個球以 13.5 %s 垂直向上拋出，並在拋出點把球接住。忽略空氣阻力。%s' % (U, GS),
    r'A student throws a ball vertically upwards at 13.5 %s and catches it at the point of projection. Neglect air resistance. %s' % (U, GE),
    [P(1, 1, r'求球到達最高點所需的時間。', r'Find the time taken for the ball to reach its highest point.',
       r'$0=13.5-9.81t$，$t=%s$ s' % sf(tt, 3), r'$0=13.5-9.81t$, $t=%s$ s' % sf(tt, 3), '1A'),
     P(2, 2, r'求球的最大高度（由拋出點起計）。', r'Find the maximum height of the ball (measured from the point of projection).',
       r'$0=13.5^2-2(9.81)s$（1M），$s=%s$ m（1A）' % sf(Hm, 3), r'$0=13.5^2-2(9.81)s$ (1M), $s=%s$ m (1A)' % sf(Hm, 3), '1M+1A'),
     P(2, 4, r'取向上為正，畫出球由拋出至被接住的 $v$–$t$ 圖，並標出線圖與兩軸相交處及終點的數值。', r'Taking upwards as positive, sketch the $v$–$t$ graph of the ball from projection until it is caught. Label the values where the graph meets the axes and at the end point.',
       r'一條斜率為 $-9.81$ %s 的直線，由 $(0,\ 13.5)$ 經 $(%s,\ 0)$ 至 $(%s,\ -13.5)$（直線及斜率 1；數值 1）。' % (U2, sf(tt, 3), sf(2 * tt, 3)),
       r'A straight line of slope $-9.81$ %s from $(0,\ 13.5)$ through $(%s,\ 0)$ to $(%s,\ -13.5)$ (straight line with correct slope 1; values 1).' % (U2, sf(tt, 3), sf(2 * tt, 3)), '1+1')]))

# F-SQ3 中：露台上拋，v–t 圖
u, tf = 6.0, 2.0
vf = u - GV * tf
ttop = u / GV
dsp = u * tf - 0.5 * GV * tf * tf
up = 0.5 * ttop * u; dn = 0.5 * (tf - ttop) * (-vf)
NUM['FSQ3'] = (up + dn, 11.29)
Q.append(sq(2,
    r'取向上為正。一個球從露台垂直向上拋出，其後落到露台下方的地面，撞地時刻為 $t=2.0$ s。下圖是球由拋出至撞地的 $v$–$t$ 圖。忽略空氣阻力。',
    r'Take upwards as positive. A ball is thrown vertically upwards from a balcony and later lands on the ground below at $t=2.0$ s. The figure shows the $v$–$t$ graph of the ball from projection until it hits the ground. Neglect air resistance.',
    [P(1, 1, r'球在何時到達最高點？', r'At what time does the ball reach its highest point?',
       r'$v=0$ 時：$t=\dfrac{6.0}{9.81}=%s$ s' % sf(ttop, 3), r'When $v=0$: $t=\dfrac{6.0}{9.81}=%s$ s' % sf(ttop, 3), '1A'),
     P(2, 3, r'求露台離地面的高度。', r'Find the height of the balcony above the ground.',
       r'位移 = 總面積 $=6.0(2.0)-\dfrac12(9.81)(2.0)^2=%s$ m（1M）；露台高 %s m（1A）' % (sf(dsp, 3), sf(-dsp, 3)),
       r'Displacement = net area $=6.0(2.0)-\dfrac12(9.81)(2.0)^2=%s$ m (1M); the balcony is %s m high (1A)' % (sf(dsp, 3), sf(-dsp, 3)), '1M+1A'),
     P(2, 3, r'求球由拋出至撞地所走的總路程。', r'Find the total distance travelled by the ball from projection until it hits the ground.',
       r'上方面積 $=\dfrac12(%s)(6.0)=%s$ m；下方面積 $=\dfrac12(%s)(%s)=%s$ m（1M）；路程 $=%s$ m（1A）' % (sf(ttop, 3), sf(up, 3), sf(tf - ttop, 3), sf(-vf, 4), sf(dn, 3), sf(up + dn, 3)),
       r'Area above $=\dfrac12(%s)(6.0)=%s$ m; area below $=\dfrac12(%s)(%s)=%s$ m (1M); distance $=%s$ m (1A)' % (sf(ttop, 3), sf(up, 3), sf(tf - ttop, 3), sf(-vf, 4), sf(dn, 3), sf(up + dn, 3)), '1M+1A'),
     P(1, 2, r'解釋為何線圖由開始至結束都是同一條直線，斜率不變。', r'Explain why the graph is a single straight line with constant slope from start to end.',
       r'斜率代表加速度；球在上升、最高點及下落時的加速度都是 $g$（向下），所以斜率不變。', r'The slope represents the acceleration; the acceleration is $g$ (downwards) while rising, at the top and while falling, so the slope is constant.', '1')],
    fig=graph(2.0, 0.5, -14, 7, 2, [([(0, u), (tf, vf)], 'very thick')], u=1.4, uy=0.26, xt=[0.5, 1.0, 1.5, 2.0], yt=[6, -13.62],
              guides=[(tf, vf)], xlp='below left')))

# F-SQ4 中：玩具火箭
a, tb = 5.0, 2.0
v1 = a * tb; h1 = 0.5 * a * tb * tb
Hm = h1 + v1 ** 2 / (2 * GV)
t2 = (v1 + math.sqrt(v1 ** 2 + 2 * GV * h1)) / GV
NUM['FSQ4'] = (tb + t2, 4.7747)
Q.append(sq(2,
    r'一枚玩具火箭由地面靜止開始垂直向上發射。引擎工作的 2.0 s 內，火箭以 5.0 %s 的勻加速度上升；其後引擎停止，火箭只受重力影響。忽略空氣阻力。%s' % (U2, GS),
    r'A toy rocket is launched vertically upwards from rest on the ground. During the 2.0 s that the engine works, the rocket rises with a uniform acceleration of 5.0 %s; then the engine stops and the rocket moves under gravity only. Neglect air resistance. %s' % (U2, GE),
    [P(2, 2, r'求引擎停止時火箭的速率及高度。', r'Find the speed and height of the rocket when the engine stops.',
       r'$v=5.0\times2.0=%s$ %s（1A）；$s=\dfrac12(5.0)(2.0)^2=%s$ m（1A）' % (g(v1), U, g(h1)),
       r'$v=5.0\times2.0=%s$ %s (1A); $s=\dfrac12(5.0)(2.0)^2=%s$ m (1A)' % (g(v1), U, g(h1)), '1A+1A'),
     P(2, 3, r'求火箭的最大高度。', r'Find the maximum height of the rocket.',
       r'引擎停止後再上升 $\dfrac{%s^2}{2(9.81)}=%s$ m（1M）；最大高度 $=%s$ m（1A）' % (g(v1), sf(v1 ** 2 / (2 * GV), 3), sf(Hm, 3)),
       r'After the engine stops it rises a further $\dfrac{%s^2}{2(9.81)}=%s$ m (1M); maximum height $=%s$ m (1A)' % (g(v1), sf(v1 ** 2 / (2 * GV), 3), sf(Hm, 3)), '1M+1A'),
     P(2, 4, r'求火箭由發射至落回地面所需的總時間。', r'Find the total time from launch until the rocket falls back to the ground.',
       r'引擎停止後，取向上為正：$-%s=%st-\dfrac12(9.81)t^2$（1M），$t=%s$ s；總時間 $=2.0+%s=%s$ s（1A）' % (g(h1), g(v1), sf(t2, 3), sf(t2, 3), sf(tb + t2, 3)),
       r'After the engine stops, taking upwards as positive: $-%s=%st-\dfrac12(9.81)t^2$ (1M), $t=%s$ s; total time $=2.0+%s=%s$ s (1A)' % (g(h1), g(v1), sf(t2, 3), sf(t2, 3), sf(tb + t2, 3)), '1M+1A')]))

# F-SQ5 中：彈跳球數據記錄器 v–t 圖
t1, v1, v2 = 0.40, 3.9, 2.8
tt2 = t1 + v2 / GV
hd = 0.5 * t1 * v1; hr = v2 ** 2 / (2 * GV)
tl2 = t1 + 2 * v2 / GV
NUM['FSQ5'] = (tl2, 0.9708)
Q.append(sq(2,
    r'取向上為正。一名學生用運動感應器記錄一個由靜止放下的球撞地後反彈的運動。下圖是數據記錄器畫出的 $v$–$t$ 圖的一部分（忽略球與地面接觸的時間及空氣阻力）。%s' % GS,
    r'Take upwards as positive. A student uses a motion sensor to record the motion of a ball released from rest which hits the ground and rebounds. The figure shows part of the $v$–$t$ graph plotted by the data-logger (the time of contact with the ground and air resistance are negligible). %s' % GE,
    [P(1, 2, r'球在何時撞地？從線圖如何得知？', r'At what time does the ball hit the ground? How can you tell from the graph?',
       r'$t=0.40$ s；此時速度由負值（向下）突變為正值（向上）。', r'$t=0.40$ s; at this instant the velocity suddenly changes from negative (downwards) to positive (upwards).', '1'),
     P(2, 2, r'求球放下時離地的高度。', r'Find the height above the ground from which the ball was released.',
       r'面積 $=\dfrac12\times0.40\times3.9$（1M）$=%s$ m（1A）' % sf(hd, 3), r'Area $=\dfrac12\times0.40\times3.9$ (1M) $=%s$ m (1A)' % sf(hd, 3), '1M+1A'),
     P(2, 3, r'求球反彈後所能到達的最大高度。', r'Find the maximum height reached by the ball after rebounding.',
       r'$0=2.8^2-2(9.81)s$（1M），$s=%s$ m（1A）' % sf(hr, 3), r'$0=2.8^2-2(9.81)s$ (1M), $s=%s$ m (1A)' % sf(hr, 3), '1M+1A'),
     P(2, 3, r'求球第二次撞地的時刻。', r'Find the time at which the ball hits the ground for the second time.',
       r'反彈後在空中的時間 $=\dfrac{2\times2.8}{9.81}=%s$ s（1M）；第二次撞地時刻 $=0.40+%s=%s$ s（1A）' % (sf(2 * v2 / GV, 3), sf(2 * v2 / GV, 3), sf(tl2, 3)),
       r'Time in the air after the rebound $=\dfrac{2\times2.8}{9.81}=%s$ s (1M); second impact at $t=0.40+%s=%s$ s (1A)' % (sf(2 * v2 / GV, 3), sf(2 * v2 / GV, 3), sf(tl2, 3)), '1M+1A')],
    fig=graph(1.0, 0.2, -5, 4, 1, [([(0, 0), (t1, -v1)], 'very thick'), ([(t1, -v1), (t1, v2)], 'thick,dashed'), ([(t1, v2), (tt2, 0)], 'very thick')],
              u=1.2, uy=0.32, xt=[0.2, 0.4, 0.6, 0.8, 1.0], yt=[-v1, v2], guides=[(t1, -v1), (t1, v2)])))

# F-SQ6 難：先後兩塊石頭同時到達海面
H, dly = 60.0, 1.2
t1 = math.sqrt(2 * H / GV); t2 = t1 - dly
u2 = (H - 0.5 * GV * t2 ** 2) / t2
v1f = GV * t1; v2f = u2 + GV * t2
NUM['FSQ6'] = (u2, 14.846)
Q.append(sq(3,
    r'一名學生在 60 m 高的懸崖頂把石頭 A 靜止放下。1.2 s 後，他把石頭 B 垂直向下拋出，兩塊石頭同時到達海面。忽略空氣阻力。%s' % GS,
    r'A student releases stone A from rest at the top of a cliff 60 m high. 1.2 s later he throws stone B vertically downwards, and the two stones reach the sea at the same time. Neglect air resistance. %s' % GE,
    [P(2, 2, r'求 A 到達海面所需的時間。', r'Find the time taken for A to reach the sea.',
       r'$60=\dfrac12(9.81)t^2$（1M），$t=%s$ s（1A）' % sf(t1, 3), r'$60=\dfrac12(9.81)t^2$ (1M), $t=%s$ s (1A)' % sf(t1, 3), '1M+1A'),
     P(3, 4, r'求 B 被拋出時的速率。', r'Find the speed at which B is thrown.',
       r'B 在空中的時間 $=%s-1.2=%s$ s（1M）；$60=u(%s)+\dfrac12(9.81)(%s)^2$（1M）；$u=%s$ %s（1A）' % (sf(t1, 3), sf(t2, 3), sf(t2, 3), sf(t2, 3), sf(u2, 3), U),
       r'Time of B in the air $=%s-1.2=%s$ s (1M); $60=u(%s)+\dfrac12(9.81)(%s)^2$ (1M); $u=%s$ %s (1A)' % (sf(t1, 3), sf(t2, 3), sf(t2, 3), sf(t2, 3), sf(u2, 3), U), '1M+1M+1A'),
     P(1, 2, r'哪塊石頭到達海面時的速率較大？解釋你的答案。', r'Which stone has the greater speed when it reaches the sea? Explain your answer.',
       r'B。兩塊石頭的加速度及位移相同，但 B 的初速較大，由 $v^2=u^2+2gs$ 可知 B 的末速較大。', r'B. Both have the same acceleration and displacement, but B has a larger initial speed, so by $v^2=u^2+2gs$ B has a greater final speed.', '1')],
    **both(cliff, '60 m')))

# F-SQ7 中：熱氣球掉下相機
u, H = 2.0, 35.0
Hm = H + u * u / (2 * GV)
tt = (u + math.sqrt(u * u + 2 * GV * H)) / GV
vf = u - GV * tt
NUM['FSQ7'] = (tt, 2.8829)
Q.append(sq(2,
    r'一個熱氣球以 2.0 %s 勻速垂直上升。當相機離地 35 m 時，一名乘客不小心令相機從吊籃邊緣鬆脫。忽略空氣阻力。%s' % (U, GS),
    r'A hot-air balloon rises vertically at a steady 2.0 %s. When a camera is 35 m above the ground, a passenger accidentally lets it slip from the edge of the basket. Neglect air resistance. %s' % (U, GE),
    [P(1, 1, r'寫出相機剛鬆脫時（相對地面）的速度。', r'State the velocity of the camera (relative to the ground) just after it is released.',
       r'2.0 %s，向上' % U, r'2.0 %s upwards' % U, '1A'),
     P(2, 2, r'求相機離地的最大高度。', r'Find the maximum height of the camera above the ground.',
       r'再上升 $\dfrac{2.0^2}{2(9.81)}=%s$ m（1M）；最大高度 $=%s$ m（1A）' % (sf(u * u / (2 * GV), 3), sf(Hm, 3)),
       r'It rises a further $\dfrac{2.0^2}{2(9.81)}=%s$ m (1M); maximum height $=%s$ m (1A)' % (sf(u * u / (2 * GV), 3), sf(Hm, 3)), '1M+1A'),
     P(2, 3, r'求相機鬆脫後到達地面所需的時間。', r'Find the time taken for the camera to reach the ground after it is released.',
       r'取向上為正：$-35=2.0t-\dfrac12(9.81)t^2$（1M），$t=%s$ s（1A）' % sf(tt, 3), r'Taking upwards as positive: $-35=2.0t-\dfrac12(9.81)t^2$ (1M), $t=%s$ s (1A)' % sf(tt, 3), '1M+1A'),
     P(2, 2, r'求相機到達地面時的速率。', r'Find the speed of the camera when it reaches the ground.',
       r'$v^2=2.0^2+2(9.81)(35)$（1M），$v=%s$ %s（1A）' % (sf(-vf, 3), U), r'$v^2=2.0^2+2(9.81)(35)$ (1M), $v=%s$ %s (1A)' % (sf(-vf, 3), U), '1M+1A')],
    **both(balloon_fig, '35 m', '2.0 %s' % U)))

# F-SQ8 中：最高點的誤解
u, t8 = 16.0, 2.2
v2 = u - GV * t8; s2 = u * t8 - 0.5 * GV * t8 ** 2
NUM['FSQ8'] = (s2, 11.46)
Q.append(sq(2,
    r'取向上為正。一個球以 16 %s 由地面垂直向上拋出。忽略空氣阻力。%s' % (U, GS),
    r'Take upwards as positive. A ball is thrown vertically upwards from the ground at 16 %s. Neglect air resistance. %s' % (U, GE),
    [P(2, 3, r'一名學生說：「球在最高點時速度是零，所以加速度也是零。」解釋這說法為何錯誤。', r'A student says, "At the highest point the velocity of the ball is zero, so its acceleration is also zero." Explain why this statement is wrong.',
       r'球在最高點時仍受重力影響，加速度仍是 9.81 %s 向下（1）。若加速度是零，球的速度不會改變，球會停在最高點而不會落下（1）。' % U2,
       r'At the highest point the ball is still under gravity, so its acceleration is still 9.81 %s downwards (1). If the acceleration were zero, the velocity would not change and the ball would stay at the top instead of falling (1).' % U2, '1+1'),
     P(2, 2, r'求球在拋出後 2.2 s 的速度。', r'Find the velocity of the ball 2.2 s after projection.',
       r'$v=16+(-9.81)(2.2)$（1M）$=-%s$ %s，即 %s %s 向下（1A）' % (sf(-v2, 3), U, sf(-v2, 3), U),
       r'$v=16+(-9.81)(2.2)$ (1M) $=-%s$ %s, i.e. %s %s downwards (1A)' % (sf(-v2, 3), U, sf(-v2, 3), U), '1M+1A'),
     P(2, 2, r'求球在拋出後 2.2 s 時離地的高度。', r'Find the height of the ball above the ground 2.2 s after projection.',
       r'$s=16(2.2)-\dfrac12(9.81)(2.2)^2$（1M）$=%s$ m（1A）' % sf(s2, 3), r'$s=16(2.2)-\dfrac12(9.81)(2.2)^2$ (1M) $=%s$ m (1A)' % sf(s2, 3), '1M+1A')]))

# F-SQ9 難：經過窗
wh, hb, tw = 1.5, 5.0, 0.20
vb = (wh + 0.5 * GV * tw ** 2) / tw
u = math.sqrt(vb ** 2 + 2 * GV * hb)
NUM['FSQ9'] = (u, 13.04)
Q.append(sq(3,
    r'如圖所示，一個球由地面垂直向上拋出，上升時經過一個高 1.5 m 的窗，窗的底邊在拋出點上方 5.0 m。球由窗的底邊上升至頂邊用了 0.20 s。忽略空氣阻力。%s' % GS,
    r'As shown, a ball is thrown vertically upwards from the ground. On its way up it passes a window 1.5 m tall whose bottom edge is 5.0 m above the point of projection. The ball takes 0.20 s to rise from the bottom edge to the top edge of the window. Neglect air resistance. %s' % GE,
    [P(3, 3, r'求球經過窗的底邊時的速率。', r'Find the speed of the ball as it passes the bottom edge of the window.',
       r'取向上為正：$1.5=v_b(0.20)-\dfrac12(9.81)(0.20)^2$（1M+1M）；$v_b=%s$ %s（1A）' % (sf(vb, 3), U),
       r'Taking upwards as positive: $1.5=v_b(0.20)-\dfrac12(9.81)(0.20)^2$ (1M+1M); $v_b=%s$ %s (1A)' % (sf(vb, 3), U), '1M+1M+1A'),
     P(2, 3, r'求球的初速。', r'Find the initial speed of the ball.',
       r'$v_b^2=u^2-2(9.81)(5.0)$（1M）；$u=%s$ %s（1A）' % (sf(u, 3), U), r'$v_b^2=u^2-2(9.81)(5.0)$ (1M); $u=%s$ %s (1A)' % (sf(u, 3), U), '1M+1A'),
     P(1, 2, r'球落下時再經過窗。它由窗的頂邊落到底邊需多少時間？解釋你的答案。', r'The ball passes the window again on its way down. How long does it take to fall from the top edge to the bottom edge? Explain your answer.',
       r'0.20 s。上升和下降的運動對稱（加速度相同），球在同一高度的速率相同。', r'0.20 s. The upward and downward motions are symmetric (same acceleration), so the ball has the same speed at the same height.', '1')],
    **both(window_fig, '1.5 m', '5.0 m')))

# F-SQ10 易：在月球上量度重力加速度
h, tm = 1.60, 1.41
gm = 2 * h / tm ** 2; v = gm * tm
NUM['FSQ10'] = (gm, 1.6096)
Q.append(sq(1,
    r'月球上沒有空氣。一名太空人在月球上把一個鎚子由離地 1.60 m 處靜止放下，量得鎚子經 1.41 s 到達月球表面。',
    r'There is no air on the Moon. An astronaut on the Moon releases a hammer from rest at a height of 1.60 m above the surface and finds that it reaches the surface 1.41 s later.',
    [P(2, 2, r'求月球表面的重力加速度。', r'Find the acceleration due to gravity at the surface of the Moon.',
       r'$1.60=\dfrac12g(1.41)^2$（1M），$g=%s$ %s（1A）' % (sf(gm, 3), U2), r'$1.60=\dfrac12g(1.41)^2$ (1M), $g=%s$ %s (1A)' % (sf(gm, 3), U2), '1M+1A'),
     P(2, 2, r'求鎚子到達月球表面時的速率。', r'Find the speed of the hammer when it reaches the surface of the Moon.',
       r'$v=%s\times1.41$（1M）$=%s$ %s（1A）（或 $v=\dfrac{2s}{t}$）' % (sf(gm, 3), sf(v, 3), U), r'$v=%s\times1.41$ (1M) $=%s$ %s (1A) (or $v=\dfrac{2s}{t}$)' % (sf(gm, 3), sf(v, 3), U), '1M+1A'),
     P(1, 2, r'若在地球上由同一高度放下同一個鎚子（忽略空氣阻力），鎚子落地所需的時間會較長還是較短？解釋你的答案。', r'If the same hammer is released from the same height on the Earth (neglecting air resistance), would the time of fall be longer or shorter? Explain your answer.',
       r'較短。地球表面的重力加速度（9.81 %s）比月球的大，鎚子的速率增加得較快，所以較快落地。' % U2, r'Shorter. The acceleration due to gravity on the Earth (9.81 %s) is larger than that on the Moon, so the speed of the hammer increases faster and it reaches the ground sooner.' % U2, '1')]))

# =====================================================================
# 課題 free：S（7）
# =====================================================================
v = GV * 0.80
Q.append(s(1, 2, 2,
    r'一個蘋果由樹上靜止落下。忽略空氣阻力。%s求蘋果下落 0.80 s 後的速率。' % GS,
    r'An apple falls from rest from a tree. Neglect air resistance. %s Find the speed of the apple 0.80 s after it starts to fall.' % GE,
    r'$v=0+9.81\times0.80$（1M）$=%s$ %s（1A）' % (sf(v, 3), U), r'$v=0+9.81\times0.80$ (1M) $=%s$ %s (1A)' % (sf(v, 3), U)))

u = 7.0
Hm = u * u / (2 * GV)
Q.append(s(1, 2, 2,
    r'一個籃球以 7.0 %s 垂直向上拋出。忽略空氣阻力。%s求籃球上升的最大高度（由拋出點起計）。' % (U, GS),
    r'A basketball is thrown vertically upwards at 7.0 %s. Neglect air resistance. %s Find the maximum height reached by the basketball (measured from the point of projection).' % (U, GE),
    r'$0=7.0^2-2(9.81)s$（1M），$s=%s$ m（1A）' % sf(Hm, 3), r'$0=7.0^2-2(9.81)s$ (1M), $s=%s$ m (1A)' % sf(Hm, 3)))

t = 1.3
d = 0.5 * GV * t * t
Q.append(s(1, 2, 2,
    r'一枚硬幣由許願池上方靜止落下，1.3 s 後到達池底。忽略空氣阻力。%s求硬幣下落的高度。' % GS,
    r'A coin falls from rest above a wishing pool and reaches the bottom 1.3 s later. Neglect air resistance. %s Find the height through which the coin falls.' % GE,
    r'$s=\dfrac12(9.81)(1.3)^2$（1M）$=%s$ m（1A）' % sf(d, 3), r'$s=\dfrac12(9.81)(1.3)^2$ (1M) $=%s$ m (1A)' % sf(d, 3)))

u, h = 20.0, 15.0
disc = math.sqrt(u * u - 2 * GV * h)
ta, tb_ = (u - disc) / GV, (u + disc) / GV
NUM['FS4'] = (ta, 0.9907)
Q.append(s(2, 3, 3,
    r'一個球以 20 %s 由地面垂直向上拋出。忽略空氣阻力。%s求球在拋出點上方 15 m 處的兩個時刻。' % (U, GS),
    r'A ball is thrown vertically upwards from the ground at 20 %s. Neglect air resistance. %s Find the two times at which the ball is 15 m above the point of projection.' % (U, GE),
    r'$15=20t-\dfrac12(9.81)t^2$（1M），即 $4.905t^2-20t+15=0$（1M）；$t=%s$ s 或 $%s$ s（1A）' % (sf(ta, 3), sf(tb_, 3)),
    r'$15=20t-\dfrac12(9.81)t^2$ (1M), i.e. $4.905t^2-20t+15=0$ (1M); $t=%s$ s or $%s$ s (1A)' % (sf(ta, 3), sf(tb_, 3))))

v = math.sqrt(2.0 ** 2 + 2 * GV * 15)
Q.append(s(2, 2, 3,
    r'一塊石頭由 15 m 高處以 2.0 %s 垂直向下拋出。忽略空氣阻力。%s求石頭到達地面時的速率。' % (U, GS),
    r'A stone is thrown vertically downwards at 2.0 %s from a height of 15 m. Neglect air resistance. %s Find the speed of the stone when it reaches the ground.' % (U, GE),
    r'$v^2=2.0^2+2(9.81)(15)$（1M），$v=%s$ %s（1A）' % (sf(v, 3), U), r'$v^2=2.0^2+2(9.81)(15)$ (1M), $v=%s$ %s (1A)' % (sf(v, 3), U)))

u, h = 6.0, 1.2
t = (u - math.sqrt(u * u - 2 * GV * h)) / GV
NUM['FS6'] = (t, 0.2519)
Q.append(s(2, 3, 3,
    r'一個網球以 6.0 %s 的速率由地面垂直反彈向上。忽略空氣阻力。%s網球反彈後需多少時間才第一次到達離地 1.2 m 處？' % (U, GS),
    r'A tennis ball rebounds vertically upwards from the ground at 6.0 %s. Neglect air resistance. %s How long after rebounding does the ball first reach a height of 1.2 m above the ground?' % (U, GE),
    r'$1.2=6.0t-\dfrac12(9.81)t^2$（1M）；$t=%s$ s 或 %s s（1M），第一次是 $t=%s$ s（1A）' % (sf(t, 3), sf((u + math.sqrt(u * u - 2 * GV * h)) / GV, 3), sf(t, 3)),
    r'$1.2=6.0t-\dfrac12(9.81)t^2$ (1M); $t=%s$ s or %s s (1M); the first time is $t=%s$ s (1A)' % (sf(t, 3), sf((u + math.sqrt(u * u - 2 * GV * h)) / GV, 3), sf(t, 3))))

Tt = 25 / GV + 0.5
Hh = 0.5 * GV * Tt ** 2
NUM['FS7'] = (Hh, 45.58)
Q.append(s(3, 3, 4,
    r'一塊石頭由高處靜止落下，它在最後 1.0 s 內下落了 25 m。忽略空氣阻力。%s求石頭下落的總高度。' % GS,
    r'A stone falls from rest from a height. It falls 25 m in the last 1.0 s of its fall. Neglect air resistance. %s Find the total height of the fall.' % GE,
    r'設總時間為 $T$：$\dfrac12gT^2-\dfrac12g(T-1.0)^2=25$（1M），$T=%s$ s（1M）；高度 $=\dfrac12(9.81)(%s)^2=%s$ m（1A）' % (sf(Tt, 3), sf(Tt, 3), sf(Hh, 3)),
    r'Let the total time be $T$: $\dfrac12gT^2-\dfrac12g(T-1.0)^2=25$ (1M), $T=%s$ s (1M); height $=\dfrac12(9.81)(%s)^2=%s$ m (1A)' % (sf(Tt, 3), sf(Tt, 3), sf(Hh, 3))))

# =====================================================================
# 課題 two：MC（16）
# =====================================================================
T = 'two'

# T-MC1 易：思考距離
Q.append(mc(1,
    r'一名司機以 20 %s 駕駛，他的反應時間是 0.60 s。在他看見危險至開始剎車期間，汽車行駛了多遠？' % U,
    r'A driver is driving at 20 %s and his reaction time is 0.60 s. How far does the car travel between the moment he sees a hazard and the moment he starts braking?' % U,
    '12 m', ['33 m', '6.0 m', '0.030 m'],
    r'反應時間內汽車以勻速行駛：$s=20\times0.60=12$ m。@1：$20\div0.60$；@2：多乘了 $\dfrac12$，但這段時間汽車並沒有減速；@3：$0.60\div20$。',
    r'During the reaction time the car moves at constant speed: $s=20\times0.60=12$ m. @1: $20\div0.60$; @2: an extra $\dfrac12$, but the car is not slowing down during this time; @3: $0.60\div20$.'))

# T-MC2 易：剎車距離
u, a = 25.0, 5.0
sb = u * u / (2 * a)
Q.append(mc(1,
    r'一輛汽車以 25 %s 行駛，剎車後以 5.0 %s 的減速度均勻減速至停下。剎車距離是多少？' % (U, U2),
    r'A car travelling at 25 %s brakes and decelerates uniformly at 5.0 %s until it stops. What is the braking distance?' % (U, U2),
    '%s m' % sf(sb, 3), ['%s m' % sf(u * u / a, 3), '%s m' % sf(u * u / (4 * a), 3), '5.0 m'],
    r'$0=25^2-2(5.0)s$，$s=%s$ m。@1：漏了 2；@2：多除了 2；@3：$\dfrac{25}{5.0}=5.0$ 是剎車所需的時間（s），不是距離。' % sf(sb, 3),
    r'$0=25^2-2(5.0)s$, $s=%s$ m. @1: the factor 2 was missed; @2: an extra factor of 2 in the denominator; @3: $\dfrac{25}{5.0}=5.0$ is the braking time (s), not the distance.' % sf(sb, 3)))

# T-MC3 易：飲酒駕駛（判斷題）
Q.append(mcs(1,
    r'一名司機飲酒後駕駛，他的反應時間增加了。若車速及剎車時的減速度不變，下列哪些敘述是正確的？\par (1) 思考距離增加。\par (2) 剎車距離不變。\par (3) 停車距離不變。',
    r'A driver drives after drinking alcohol and his reaction time increases. If the speed of the car and the deceleration during braking are unchanged, which of the following statements are correct?\par (1) The thinking distance increases.\par (2) The braking distance is unchanged.\par (3) The stopping distance is unchanged.',
    '12', ['1', '13', '123'],
    r'思考距離 = 車速 × 反應時間，所以增加；剎車距離 $=\dfrac{u^2}{2a}$ 不變；停車距離 = 思考距離 + 剎車距離，所以增加，(3) 錯。',
    r'Thinking distance = speed × reaction time, so it increases; braking distance $=\dfrac{u^2}{2a}$ is unchanged; stopping distance = thinking distance + braking distance, so it increases and (3) is wrong.'))

# T-MC4 易：兩段 v–t 圖求距離
p = [(0, 0), (5, 6), (12, 6)]
D = 0.5 * 5 * 6 + 7 * 6
NUM['TMC4'] = (D, 57)
Q.append(mc(1,
    r'下圖是一輛玩具車沿直線運動的 $v$–$t$ 圖。玩具車在 12 s 內走了多遠？',
    r'The figure shows the $v$–$t$ graph of a toy car moving along a straight line. How far does the toy car travel in 12 s?',
    '%s m' % g(D), ['72 m', '36 m', '42 m'],
    r'面積 $=\dfrac12\times5\times6+(12-5)\times6=15+42=%s$ m。@1：$6\times12$，把整段當作勻速；@2：$\dfrac12\times12\times6$，把整段當作三角形；@3：只計勻速一段。' % g(D),
    r'Area $=\dfrac12\times5\times6+(12-5)\times6=15+42=%s$ m. @1: $6\times12$, as if uniform throughout; @2: $\dfrac12\times12\times6$, as if one triangle; @3: the uniform stage only.' % g(D),
    fig=graph(12, 1, 0, 8, 1, [(p, 'very thick')], u=0.5, grid=True, guides=[(5, 6)], xt=[2, 4, 6, 8, 10, 12], yt=[2, 4, 6, 8])))

# T-MC5 易：先加速後勻速
D = (2 + 6) / 2 * 4 + 6 * 3
NUM['TMC5'] = (D, 34)
Q.append(mc(1,
    r'一輛小車在 4.0 s 內由 2.0 %s 均勻加速至 6.0 %s，然後以 6.0 %s 勻速行駛 3.0 s。小車在這 7.0 s 內共走了多遠？' % (U, U, U),
    r'A trolley accelerates uniformly from 2.0 %s to 6.0 %s in 4.0 s, then moves at a steady 6.0 %s for 3.0 s. How far does the trolley travel in these 7.0 s?' % (U, U, U),
    '%s m' % g(D), ['42 m', '18 m', '30 m'],
    r'第一段 $s=\dfrac12(2.0+6.0)(4.0)=16$ m；第二段 $s=6.0\times3.0=18$ m；共 %s m。@1：$6.0\times7.0$，把整段當作勻速；@2：只計第二段；@3：第一段用了 $\dfrac12\times6.0\times4.0$，漏了初速。' % g(D),
    r'Stage 1: $s=\dfrac12(2.0+6.0)(4.0)=16$ m; stage 2: $s=6.0\times3.0=18$ m; total %s m. @1: $6.0\times7.0$, as if uniform throughout; @2: stage 2 only; @3: stage 1 taken as $\dfrac12\times6.0\times4.0$, missing the initial speed.' % g(D)))

# T-MC6 中：追及概念（判斷題）
Q.append(mcs(2,
    r'一輛超速汽車以勻速駛過一輛停在路旁的警車，同一時刻警車由靜止開始以勻加速度追趕，最後追上超速汽車。在警車追上的一刻，下列哪些敘述是正確的？\par (1) 兩車由警車開始追趕的位置起所走的距離相同。\par (2) 兩車的速率相同。\par (3) 警車在追趕期間的平均速率等於超速汽車的速率。',
    r'A speeding car moving at constant speed passes a police car parked at the roadside. At that instant the police car starts from rest with uniform acceleration and finally catches up with the speeding car. At the moment the police car catches up, which of the following statements are correct?\par (1) Both cars have travelled the same distance from the point where the police car started.\par (2) The two cars have the same speed.\par (3) The average speed of the police car during the chase equals the speed of the speeding car.',
    '13', ['1', '12', '123'],
    r'(1) 兩車由同一點同時出發，追上時位置相同，所以距離相同。(3) 所用時間也相同，所以平均速率相同。(2) 錯：警車的平均速率 $\dfrac{0+v}{2}$ 等於超速汽車的速率 $V$，所以追上時警車速率 $v=2V$。',
    r'(1) Both start from the same point at the same time and are at the same position when caught, so the distances are equal. (3) The times are also equal, so the average speeds are equal. (2) is wrong: the average speed of the police car, $\dfrac{0+v}{2}$ equals $V$, the speed of the speeding car, so its speed when catching up is $v=2V$.'))

# T-MC7 中：停車距離
u, tr, a = 21.0, 0.60, 7.0
st_ = u * tr; sb = u * u / (2 * a)
NUM['TMC7'] = (st_ + sb, 44.1)
Q.append(mc(2,
    r'一名司機以 21 %s 駕駛，反應時間為 0.60 s，剎車時汽車的減速度是 7.0 %s。汽車的停車距離是多少？' % (U, U2),
    r'A driver drives at 21 %s. His reaction time is 0.60 s and the deceleration of the car during braking is 7.0 %s. What is the stopping distance of the car?' % (U, U2),
    '%s m' % sf(st_ + sb, 3), ['%s m' % sf(sb, 3), '%s m' % sf(st_, 3), '%s m' % sf(st_ + u * u / a, 3)],
    r'思考距離 $=21\times0.60=%s$ m；剎車距離 $=\dfrac{21^2}{2(7.0)}=%s$ m；停車距離 $=%s$ m。@1：只計剎車距離；@2：只計思考距離；@3：剎車距離漏了 2。' % (sf(st_, 3), sf(sb, 3), sf(st_ + sb, 3)),
    r'Thinking distance $=21\times0.60=%s$ m; braking distance $=\dfrac{21^2}{2(7.0)}=%s$ m; stopping distance $=%s$ m. @1: braking distance only; @2: thinking distance only; @3: the factor 2 was missed in the braking distance.' % (sf(st_, 3), sf(sb, 3), sf(st_ + sb, 3))))

# T-MC8 中：追及距離
V, a = 24.0, 3.0
tc = 2 * V / a
sc = V * tc
NUM['TMC8'] = (sc, 384)
Q.append(mc(2,
    r'一輛電單車以 24 %s 的勻速駛過一輛停定的警車，同一時刻警車由靜止開始以 3.0 %s 的勻加速度追趕。警車在離出發點多遠處追上電單車？' % (U, U2),
    r'A motorcycle moving at a steady 24 %s passes a stationary police car. At that instant the police car starts from rest with a uniform acceleration of 3.0 %s. How far from its starting point does the police car catch up with the motorcycle?' % (U, U2),
    '%s m' % g(sc), ['96 m', '192 m', '%s m' % g(a * tc)],
    r'$24t=\dfrac12(3.0)t^2$，$t=16$ s；距離 $=24\times16=%s$ m。@1、@2：$t=8.0$ s 只是兩車速率相同的時刻（@1 為警車在 8.0 s 內所走的距離，@2 為電單車所走的距離）；@3：求得 $t=16$ s 後誤用 $v=at$，得出的 $3.0\times16=48$ 是警車追上時的速率（%s），不是距離。' % (g(sc), U),
    r'$24t=\dfrac12(3.0)t^2$, $t=16$ s; distance $=24\times16=%s$ m. @1, @2: $t=8.0$ s is only when the speeds are equal (@1 is the distance of the police car in 8.0 s, @2 that of the motorcycle); @3: after finding $t=16$ s, $v=at$ was wrongly used; $3.0\times16=48$ is the speed of the police car when it catches up (in %s), not a distance.' % (g(sc), U)))

# T-MC9 中：先加速後減速
a1, t1, a2 = 2.0, 8.0, 4.0
vm = a1 * t1; s1 = 0.5 * a1 * t1 ** 2; s2 = vm ** 2 / (2 * a2)
NUM['TMC9'] = (s1 + s2, 96)
Q.append(mc(2,
    r'一輛汽車由靜止開始以 2.0 %s 的加速度行駛 8.0 s，然後以 4.0 %s 的減速度均勻減速至停下。汽車共走了多遠？' % (U2, U2),
    r'A car starts from rest and accelerates at 2.0 %s for 8.0 s, then decelerates uniformly at 4.0 %s until it stops. How far does the car travel altogether?' % (U2, U2),
    '%s m' % g(s1 + s2), ['%s m' % g(s1), '%s m' % g(s1 + vm ** 2 / a2), '%s m' % g(vm * (t1 + vm / a2))],
    r'最高速率 $=2.0\times8.0=16$ %s。第一段 $=\dfrac12(2.0)(8.0)^2=64$ m；第二段 $=\dfrac{16^2}{2(4.0)}=32$ m；共 %s m。@1：只計第一段；@2：第二段漏了 2；@3：最高速率乘總時間 12 s。' % (U, g(s1 + s2)),
    r'Maximum speed $=2.0\times8.0=16$ %s. Stage 1 $=\dfrac12(2.0)(8.0)^2=64$ m; stage 2 $=\dfrac{16^2}{2(4.0)}=32$ m; total %s m. @1: stage 1 only; @2: the factor 2 was missed in stage 2; @3: maximum speed times the total time 12 s.' % (U, g(s1 + s2))))

# T-MC10 中：升降機平均速率
d = 0.5 * 2 * 3.0 + 6 * 3.0 + 0.5 * 2 * 3.0
av = d / 10
NUM['TMC10'] = (av, 2.4)
Q.append(mc(2,
    r'一部升降機由靜止開始，以 1.5 %s 的加速度上升 2.0 s，然後勻速上升 6.0 s，最後在 2.0 s 內均勻減速至停下。升降機在這 10 s 內的平均速率是多少？' % U2,
    r'A lift starts from rest and rises with an acceleration of 1.5 %s for 2.0 s, then rises at a steady speed for 6.0 s, and finally decelerates uniformly to rest in 2.0 s. What is the average speed of the lift in these 10 s?' % U2,
    '%s %s' % (sf(av, 2), U), ['3.0 %s' % U, '1.5 %s' % U, '1.8 %s' % U],
    r'最高速率 $=1.5\times2.0=3.0$ %s。總距離 $=3.0+18+3.0=24$ m，平均速率 $=\dfrac{24}{10}=%s$ %s。@1：這是最高速率；@2：把 0 和 3.0 平均；@3：只計勻速一段的距離再除以 10 s。' % (U, sf(av, 2), U),
    r'Maximum speed $=1.5\times2.0=3.0$ %s. Total distance $=3.0+18+3.0=24$ m; average speed $=\dfrac{24}{10}=%s$ %s. @1: this is the maximum speed; @2: the average of 0 and 3.0; @3: only the uniform stage distance divided by 10 s.' % (U, sf(av, 2), U)))

# T-MC11 中：最小減速度
u, D, tr = 15.0, 30.0, 0.80
a = u * u / (2 * (D - u * tr))
Q.append(mc(2,
    r'一名司機以 15 %s 駕駛，看見前方 30 m 處有障礙物。他的反應時間是 0.80 s。要在撞到障礙物前停下，剎車時的減速度最少要多大？' % U,
    r'A driver travelling at 15 %s sees an obstacle 30 m ahead. His reaction time is 0.80 s. What is the minimum deceleration needed during braking to stop before hitting the obstacle?' % U,
    '%s %s' % (sf(a, 3), U2), ['%s %s' % (sf(u * u / (2 * D), 3), U2), '%s %s' % (sf(u * u / (D - u * tr), 3), U2), '%s %s' % (sf(u / tr, 3), U2)],
    r'思考距離 $=15\times0.80=12$ m，剩下 $30-12=18$ m 剎車。$0=15^2-2a(18)$，$a=%s$ %s。@1：忽略了反應時間；@2：漏了 2；@3：$\dfrac{15}{0.80}$，把反應時間當作剎車時間。' % (sf(a, 3), U2),
    r'Thinking distance $=15\times0.80=12$ m, leaving $30-12=18$ m for braking. $0=15^2-2a(18)$, $a=%s$ %s. @1: the reaction time was ignored; @2: the factor 2 was missed; @3: $\dfrac{15}{0.80}$, treating the reaction time as the braking time.' % (sf(a, 3), U2)))

# T-MC12 中：兩車 v–t 圖（判斷題）
Q.append(mcs(2,
    r'汽車 A 和 B 在 $t=0$ 時由同一位置出發，沿同一直路向同一方向行駛，兩車的 $v$–$t$ 圖如下。下列哪些敘述是正確的？\par (1) 在 $t=5$ s 時兩車速率相同。\par (2) 在 $t=5$ s 時兩車的距離最大。\par (3) B 在 $t=10$ s 時追上 A。',
    r'Cars A and B start from the same position at $t=0$ and travel in the same direction along a straight road. Their $v$–$t$ graphs are shown. Which of the following statements are correct?\par (1) The two cars have the same speed at $t=5$ s.\par (2) The distance between the cars is the greatest at $t=5$ s.\par (3) B catches up with A at $t=10$ s.',
    '123', ['12', '13', '23'],
    r'(1) 兩線在 $t=5$ s 相交，速率同為 10 %s。(2) 5 s 前 A 較快，距離增加；5 s 後 B 較快，距離縮小，所以 5 s 時距離最大。(3) 0–10 s 內 A 的面積 $=10\times10=100$ m，B 的面積 $=\dfrac12\times10\times20=100$ m，位移相同，B 剛追上 A。' % U,
    r'(1) The lines cross at $t=5$ s, both at 10 %s. (2) Before 5 s A is faster and the gap grows; after 5 s B is faster and the gap shrinks, so the gap is greatest at 5 s. (3) From 0 to 10 s, area for A $=10\times10=100$ m and for B $=\dfrac12\times10\times20=100$ m: equal displacements, so B just catches A.' % U,
    fig=graph(10, 1, 0, 20, 2, [([(0, 10), (10, 10)], 'very thick'), ([(0, 0), (10, 20)], 'very thick,dashed')], u=0.5, grid=True,
              xt=[2, 4, 6, 8, 10], yt=[4, 8, 12, 16, 20], labels=[(10, 10, 'A', 'right'), (10, 20, 'B', 'right')])))

# T-MC13 中：火車行駛時間
v, ta, td, D = 30.0, 60.0, 40.0, 5400.0
sa, sd_ = 0.5 * v * ta, 0.5 * v * td
tu = (D - sa - sd_) / v
NUM['TMC13'] = (tu, 130)
Q.append(mc(2,
    r'一列火車由車站靜止開出，在 60 s 內均勻加速至 30 %s，然後勻速行駛，最後在 40 s 內均勻減速，停在相距 5.4 km 的下一個車站。火車以勻速行駛了多少時間？' % U,
    r'A train leaves a station from rest and accelerates uniformly to 30 %s in 60 s. It then travels at constant speed and finally decelerates uniformly in 40 s, stopping at the next station 5.4 km away. For how long does the train travel at constant speed?' % U,
    '%s s' % g(tu), ['180 s', '80 s', '230 s'],
    r'加速段 $=\dfrac12(30)(60)=900$ m，減速段 $=\dfrac12(30)(40)=600$ m，勻速段 $=5400-900-600=3900$ m，時間 $=\dfrac{3900}{30}=%s$ s。@1：$\dfrac{5400}{30}$，把整段當作勻速；@2：$180-60-40$；@3：這是全程時間。' % g(tu),
    r'Accelerating stage $=\dfrac12(30)(60)=900$ m; decelerating stage $=\dfrac12(30)(40)=600$ m; uniform stage $=5400-900-600=3900$ m, time $=\dfrac{3900}{30}=%s$ s. @1: $\dfrac{5400}{30}$, as if uniform throughout; @2: $180-60-40$; @3: this is the total journey time.' % g(tu)))

# T-MC14 難：限定停車距離求最高車速
D, tr, a = 50.0, 0.70, 6.5
A_, B_, C_ = 1 / (2 * a), tr, -D
vmax = (-B_ + math.sqrt(B_ ** 2 - 4 * A_ * C_)) / (2 * A_)
vno2 = (-B_ + math.sqrt(B_ ** 2 + 4 * D / a)) / (2 / a)      # 剎車距離漏了 2：0.70v + v²/6.5 = 50
NUM['TMC14'] = (vmax, 21.348)
Q.append(mc(3,
    r'一名司機的反應時間是 0.70 s，剎車時汽車的減速度是 6.5 %s。若停車距離不可超過 50 m，汽車的最高車速是多少？' % U2,
    r'A driver has a reaction time of 0.70 s and the deceleration of the car during braking is 6.5 %s. If the stopping distance must not exceed 50 m, what is the maximum speed of the car?' % U2,
    '%s %s' % (sf(vmax, 3), U), ['%s %s' % (sf(math.sqrt(2 * a * D), 3), U), '%s %s' % (sf(math.sqrt(2 * a * D / 2), 3), U), '%s %s' % (sf(vno2, 3), U)],
    r'$0.70v+\dfrac{v^2}{2(6.5)}=50$，即 $\dfrac{v^2}{13}+0.70v-50=0$，$v=%s$ %s。@1：忽略了反應時間（思考距離）；@2：誤以為剎車距離佔停車距離的一半（25 m）；@3：剎車距離漏了 2，用了 $0.70v+\dfrac{v^2}{6.5}=50$。' % (sf(vmax, 3), U),
    r'$0.70v+\dfrac{v^2}{2(6.5)}=50$, i.e. $\dfrac{v^2}{13}+0.70v-50=0$, $v=%s$ %s. @1: the reaction time (thinking distance) was ignored; @2: wrongly assumes the braking distance is half of the stopping distance (25 m); @3: the factor 2 was missed in the braking distance, using $0.70v+\dfrac{v^2}{6.5}=50$.' % (sf(vmax, 3), U)))

# T-MC15 難：遲出發的追及
V, d0, a = 15.0, 3.0, 3.0
# 15(t+3) = 1.5 t^2  ->  1.5t^2 - 15t - 45 = 0
tc = (15 + math.sqrt(225 + 4 * 1.5 * 45)) / 3.0
NUM['TMC15'] = (tc, 12.416)
Q.append(mc(3,
    r'汽車 A 以 15 %s 勻速駛過停在路旁的汽車 B。3.0 s 後，B 由靜止開始以 3.0 %s 的勻加速度沿同一方向追趕 A。B 開始追趕後要多久才追上 A？' % (U, U2),
    r'Car A, moving at a steady 15 %s, passes car B parked at the roadside. 3.0 s later, B starts from rest with a uniform acceleration of 3.0 %s in the same direction to chase A. How long after B starts does it catch up with A?' % (U, U2),
    '%s s' % sf(tc, 3), ['10.0 s', '%s s' % sf(tc + 3, 3), '5.00 s'],
    r'B 出發時 A 已領先 $15\times3.0=45$ m。$15t+45=\dfrac12(3.0)t^2$，即 $t^2-10t-30=0$，$t=5+\sqrt{55}=%s$ s。@1：忽略了 A 的領先距離；@2：這是由 A 經過 B 起計的時間；@3：這是兩車速率相同的時刻。' % sf(tc, 3),
    r'When B starts, A is already $15\times3.0=45$ m ahead. $15t+45=\dfrac12(3.0)t^2$, i.e. $t^2-10t-30=0$, $t=5+\sqrt{55}=%s$ s. @1: the 45 m lead was ignored; @2: this is the time measured from when A passed B; @3: this is when the speeds are equal.' % sf(tc, 3)))

# T-MC16 難：直尺反應時間 → 思考距離
d, v = 0.23, 25.0
tr = math.sqrt(2 * d / GV)
NUM['TMC16'] = (tr * v, 5.4137)
Q.append(mc(3,
    r'一名學生用「接直尺」的方法量度反應時間：同學放開直尺後，直尺下落了 23 cm 才被他接住。若他以 25 %s 駕駛，他的思考距離約是多少？%s' % (U, GS),
    r'A student measures his reaction time by catching a falling rule: after a classmate releases the rule, it falls 23 cm before he catches it. If he drives at 25 %s, what is his approximate thinking distance? %s' % (U, GE),
    '%s m' % sf(tr * v, 3), ['%s m' % sf(math.sqrt(d / GV) * v, 3), '%s m' % sf(d / GV * v, 3), '%s m' % sf(d * v, 3)],
    r'直尺由靜止自由落下：$0.23=\dfrac12(9.81)t^2$，$t=%s$ s。思考距離 $=25\times%s=%s$ m。@1：漏了 $\dfrac12$；@2：誤用 $t=\dfrac sg$；@3：把下落距離乘以車速。' % (sf(tr, 3), sf(tr, 3), sf(tr * v, 3)),
    r'The rule falls freely from rest: $0.23=\dfrac12(9.81)t^2$, $t=%s$ s. Thinking distance $=25\times%s=%s$ m. @1: the $\dfrac12$ was missed; @2: $t=\dfrac sg$ was wrongly used; @3: the falling distance was multiplied by the speed.' % (sf(tr, 3), sf(tr, 3), sf(tr * v, 3))))

# =====================================================================
# 課題 two：SQ（10）
# =====================================================================
T = 'two'

# T-SQ1 易：停車距離
tr, a, u = 0.55, 8.0, 20.0
st_ = u * tr; sb = u * u / (2 * a)
NUM['TSQ1'] = (sb, 25.0)
Q.append(sq(1,
    r'一名司機的反應時間是 0.55 s，剎車時汽車的減速度是 8.0 %s。汽車以 20 %s 行駛時，司機看見前方有危險。' % (U2, U),
    r'A driver has a reaction time of 0.55 s and the deceleration of the car during braking is 8.0 %s. While the car is travelling at 20 %s, the driver sees a hazard ahead.' % (U2, U),
    [P(1, 1, r'求思考距離。', r'Find the thinking distance.', r'$20\times0.55=%s$ m' % sf(st_, 3), r'$20\times0.55=%s$ m' % sf(st_, 3), '1A'),
     P(2, 2, r'求剎車距離。', r'Find the braking distance.',
       r'$0=20^2-2(8.0)s$（1M），$s=%s$ m（1A）' % sf(sb, 3), r'$0=20^2-2(8.0)s$ (1M), $s=%s$ m (1A)' % sf(sb, 3), '1M+1A'),
     P(2, 3, r'若車速加倍至 40 %s，停車距離會否也只是加倍？解釋你的答案。' % U, r'If the speed is doubled to 40 %s, will the stopping distance only be doubled? Explain your answer.' % U,
       r'不會，會多於兩倍（1）。思考距離與車速成正比，會加倍；但剎車距離 $=\dfrac{u^2}{2a}$ 與車速的平方成正比，會變為四倍（1）。',
       r'No, it will be more than doubled (1). The thinking distance is proportional to the speed and doubles, but the braking distance $=\dfrac{u^2}{2a}$ is proportional to the square of the speed and becomes four times as large (1).', '1+1')]))

# T-SQ2 易：單車 v–t 圖
p = [(0, 0), (6, 9), (20, 9)]
a = 9 / 6; D = 0.5 * 6 * 9 + 14 * 9; av = D / 20
NUM['TSQ2'] = (D, 153)
Q.append(sq(1,
    r'下圖是一名單車手沿直路行駛的 $v$–$t$ 圖。',
    r'The figure shows the $v$–$t$ graph of a cyclist moving along a straight road.',
    [P(1, 1, r'求單車手在首 6 s 的加速度。', r'Find the acceleration of the cyclist in the first 6 s.',
       r'$a=\dfrac{9-0}{6}=%s$ %s' % (sf(a, 2), U2), r'$a=\dfrac{9-0}{6}=%s$ %s' % (sf(a, 2), U2), '1A'),
     P(2, 2, r'求單車手在 20 s 內所走的距離。', r'Find the distance travelled by the cyclist in 20 s.',
       r'面積 $=\dfrac12(6)(9)+(20-6)(9)$（1M）$=%s$ m（1A）' % g(D), r'Area $=\dfrac12(6)(9)+(20-6)(9)$ (1M) $=%s$ m (1A)' % g(D), '1M+1A'),
     P(1, 1, r'求單車手在這 20 s 內的平均速率。', r'Find the average speed of the cyclist over these 20 s.',
       r'$\dfrac{%s}{20}=%s$ %s' % (g(D), sf(av, 3), U), r'$\dfrac{%s}{20}=%s$ %s' % (g(D), sf(av, 3), U), '1A')],
    fig=graph(20, 2, 0, 10, 1, [(p, 'very thick')], u=0.45, grid=True, guides=[(6, 9)], xt=[2, 4, 6, 8, 10, 12, 14, 16, 18, 20], yt=[2, 4, 6, 8, 10])))

# T-SQ3 易：60 m 短跑
ta, vm, L = 2.5, 8.0, 60.0
s1 = 0.5 * vm * ta; tc3 = (L - s1) / vm; tt = ta + tc3
NUM['TSQ3'] = (tt, 8.75)
Q.append(sq(1,
    r'一名學生在 60 m 賽跑中，由靜止開始均勻加速 2.5 s，速率達到 8.0 %s，然後以這速率勻速跑到終點。' % U,
    r'In a 60 m race, a student starts from rest and accelerates uniformly for 2.5 s to reach 8.0 %s, then runs at this speed until the finish.' % U,
    [P(2, 2, r'求學生在加速階段所跑的距離。', r'Find the distance run by the student during the accelerating stage.',
       r'$s=\dfrac12(0+8.0)(2.5)$（1M）$=%s$ m（1A）' % g(s1), r'$s=\dfrac12(0+8.0)(2.5)$ (1M) $=%s$ m (1A)' % g(s1), '1M+1A'),
     P(2, 2, r'求學生跑畢全程所需的時間。', r'Find the time taken by the student to finish the race.',
       r'勻速階段時間 $=\dfrac{60-%s}{8.0}=%s$ s（1M）；總時間 $=%s$ s（1A）' % (g(s1), sf(tc3, 3), sf(tt, 3)), r'Time at constant speed $=\dfrac{60-%s}{8.0}=%s$ s (1M); total time $=%s$ s (1A)' % (g(s1), sf(tc3, 3), sf(tt, 3)), '1M+1A')]))

# T-SQ4 難：警車追超速車（遲 2.0 s 出發）
V, a, d0 = 20.0, 2.5, 2.0
te = d0 + V / a
gap = V * te - 0.5 * a * (te - d0) ** 2
tc = 10 + math.sqrt(96)
NUM['TSQ4'] = (gap, 120); NUM['TSQ4b'] = (V * tc, 0.5 * a * (tc - d0) ** 2)
Q.append(sq(3,
    r'一輛超速汽車以 20 %s 的勻速駛過一輛停定的警車（$t=0$）。警車在 $t=2.0$ s 時由靜止開始以 2.5 %s 的勻加速度追趕。下圖是兩車的 $v$–$t$ 圖。' % (U, U2),
    r'A speeding car moving at a steady 20 %s passes a stationary police car at $t=0$. At $t=2.0$ s the police car starts from rest with a uniform acceleration of 2.5 %s to chase it. The figure shows the $v$–$t$ graphs of the two cars.' % (U, U2),
    [P(1, 1, r'兩車在何時速率相同？', r'At what time do the two cars have the same speed?',
       r'$2.5(t-2.0)=20$，$t=%s$ s' % sf(te, 2), r'$2.5(t-2.0)=20$, $t=%s$ s' % sf(te, 2), '1A'),
     P(1, 2, r'解釋為何在這一刻兩車的距離最大。', r'Explain why the distance between the two cars is the greatest at this instant.',
       r'在此之前超速汽車較快，距離不斷增加；之後警車較快，距離開始縮小。', r'Before this the speeding car is faster and the gap keeps increasing; afterwards the police car is faster and the gap starts to decrease.', '1'),
     P(2, 3, r'求兩車之間的最大距離。', r'Find the maximum distance between the two cars.',
       r'超速汽車：$20\times10=200$ m；警車：$\dfrac12(2.5)(8.0)^2=80$ m（1M）；最大距離 $=%s$ m（1A）' % g(gap),
       r'Speeding car: $20\times10=200$ m; police car: $\dfrac12(2.5)(8.0)^2=80$ m (1M); maximum distance $=%s$ m (1A)' % g(gap), '1M+1A'),
     P(3, 4, r'求警車在何時追上超速汽車。', r'Find the time at which the police car catches up with the speeding car.',
       r'$20t=\dfrac12(2.5)(t-2.0)^2$（1M），即 $t^2-20t+4=0$（1M）；$t=%s$ s（1A）（另一根小於 2.0 s，捨去）' % sf(tc, 3),
       r'$20t=\dfrac12(2.5)(t-2.0)^2$ (1M), i.e. $t^2-20t+4=0$ (1M); $t=%s$ s (1A) (the other root is less than 2.0 s and is rejected)' % sf(tc, 3), '1M+1M+1A')],
    **{'fig_' + lg: graph(20, 2, 0, 50, 5, [([(0, 20), (20, 20)], 'very thick'), ([(0, 0), (2, 0), (20, 45)], 'very thick,dashed')], u=0.45, grid=True,
                          xt=[2, 4, 6, 8, 10, 12, 14, 16, 18, 20], yt=[10, 20, 30, 40, 50],
                          labels=[(20, 20, nm[0], 'right'), (20, 45, nm[1], 'right')])
       for lg, nm in (('zh', ('超速汽車', '警車')), ('en', ('speeding car', 'police car')))}))

# T-SQ5 中：黃燈
u, D, tr, a, ta, a2 = 18.0, 60.0, 0.70, 4.5, 3.0, 3.0
st_ = u * tr; sb = u * u / (2 * a); sb2 = u * u / (2 * a2)
NUM['TSQ5'] = (st_ + sb, 48.6)
Q.append(sq(2,
    r'一輛汽車以 18 %s 駛向路口。當汽車離停車線 60 m 時，交通燈轉為黃燈。司機的反應時間是 0.70 s。' % U,
    r'A car is approaching a junction at 18 %s. When the car is 60 m from the stop line, the traffic light turns amber. The reaction time of the driver is 0.70 s.' % U,
    [P(3, 3, r'若司機剎車，汽車的減速度是 4.5 %s。汽車能否在停車線前停下？以計算支持你的答案。' % U2,
       r'If the driver brakes, the deceleration of the car is 4.5 %s. Can the car stop before the stop line? Support your answer with calculations.' % U2,
       r'思考距離 $=18\times0.70=%s$ m（1M）；剎車距離 $=\dfrac{18^2}{2(4.5)}=%s$ m（1M）；停車距離 $=%s$ m $<60$ m，能停下（1A）' % (sf(st_, 3), g(sb), sf(st_ + sb, 3)),
       r'Thinking distance $=18\times0.70=%s$ m (1M); braking distance $=\dfrac{18^2}{2(4.5)}=%s$ m (1M); stopping distance $=%s$ m $<60$ m, so it can stop (1A)' % (sf(st_, 3), g(sb), sf(st_ + sb, 3)), '1M+1M+1A'),
     P(2, 2, r'若司機不剎車，保持 18 %s 行駛，而黃燈維持 3.0 s 後轉為紅燈。汽車能否在紅燈前越過停車線？以計算支持你的答案。' % U,
       r'If instead the driver keeps moving at 18 %s without braking, and the amber light lasts 3.0 s before turning red, can the car cross the stop line before the light turns red? Support your answer with calculations.' % U,
       r'所需時間 $=\dfrac{60}{18}=%s$ s（1M）$>3.0$ s，不能在紅燈前越過（1A）（或：3.0 s 內只行駛 54 m $<60$ m）' % sf(D / u, 3), r'Time needed $=\dfrac{60}{18}=%s$ s (1M) $>3.0$ s, so it cannot cross before the light turns red (1A) (or: in 3.0 s it travels only 54 m $<60$ m)' % sf(D / u, 3), '1M+1A'),
     P(2, 3, r'在濕滑路面上，剎車時的減速度只有 3.0 %s。解釋為何司機這時不能在停車線前停下。' % U2,
       r'On a wet road the deceleration during braking is only 3.0 %s. Explain why the driver cannot stop before the stop line in this case.' % U2,
       r'剎車距離 $=\dfrac{18^2}{2(3.0)}=%s$ m（1）；停車距離 $=%s$ m $>60$ m，所以不能停下（1）。' % (g(sb2), sf(st_ + sb2, 3)),
       r'Braking distance $=\dfrac{18^2}{2(3.0)}=%s$ m (1); stopping distance $=%s$ m $>60$ m, so it cannot stop (1).' % (g(sb2), sf(st_ + sb2, 3)), '1+1')],
    **both(road_light, '60 m', '18 %s' % U)))

# T-SQ6 中：升降機 v–t 圖
p = [(0, 0), (3, 3), (9, 3), (13, 0)]
H = 0.5 * 3 * 3 + 6 * 3 + 0.5 * 4 * 3
NUM['TSQ6'] = (H, 28.5)
Q.append(sq(2,
    r'取向上為正。下圖是一部升降機由地下開始上升至停下的 $v$–$t$ 圖。',
    r'Take upwards as positive. The figure shows the $v$–$t$ graph of a lift rising from the ground floor until it stops.',
    [P(1, 1, r'求升降機在首 3 s 的加速度。', r'Find the acceleration of the lift in the first 3 s.',
       r'$\dfrac{3-0}{3}=1.0$ %s' % U2, r'$\dfrac{3-0}{3}=1.0$ %s' % U2, '1A'),
     P(1, 1, r'求升降機在最後 4 s 的加速度。', r'Find the acceleration of the lift in the last 4 s.',
       r'$\dfrac{0-3}{4}=-0.75$ %s' % U2, r'$\dfrac{0-3}{4}=-0.75$ %s' % U2, '1A'),
     P(2, 2, r'求升降機上升的總高度。', r'Find the total height risen by the lift.',
       r'面積 $=\dfrac12(3)(3)+6(3)+\dfrac12(4)(3)$（1M）$=%s$ m（1A）' % sf(H, 3), r'Area $=\dfrac12(3)(3)+6(3)+\dfrac12(4)(3)$ (1M) $=%s$ m (1A)' % sf(H, 3), '1M+1A'),
     P(2, 4, r'畫出升降機在 $t=0$ 至 $t=13$ s 的位移–時間（$s$–$t$）圖的大概形狀。', r'Sketch the displacement–time ($s$–$t$) graph of the lift from $t=0$ to $t=13$ s.',
       r'0–3 s：斜率逐漸增加的曲線；3–9 s：直線；9–13 s：斜率逐漸減少至零的曲線，終點 %s m（形狀 1；轉折及終點 1）。' % sf(H, 3),
       r'0–3 s: curve with increasing slope; 3–9 s: straight line; 9–13 s: curve with slope decreasing to zero, ending at %s m (shape 1; transitions and end value 1).' % sf(H, 3), '1+1')],
    fig=graph(14, 1, 0, 4, 1, [(p, 'very thick')], u=0.5, grid=True, xt=[2, 4, 6, 8, 10, 12, 14])))

# T-SQ7 中：司機的 v–t 圖
tr, ts, u = 0.8, 4.8, 24.0
a = u / (ts - tr)
D = u * tr + 0.5 * u * (ts - tr)
D2 = u * 1.2 + 0.5 * u * (ts - tr)
NUM['TSQ7'] = (D, 67.2)
Q.append(sq(2,
    r'一名司機看見前方有危險（$t=0$），其後剎車至停下。下圖是汽車的 $v$–$t$ 圖。',
    r'A driver sees a hazard ahead at $t=0$ and then brakes until the car stops. The figure shows the $v$–$t$ graph of the car.',
    [P(1, 1, r'司機的反應時間是多少？', r'What is the reaction time of the driver?', r'0.8 s', r'0.8 s', '1A'),
     P(2, 2, r'求剎車時汽車的減速度。', r'Find the deceleration of the car during braking.',
       r'斜率 $=\dfrac{0-24}{4.8-0.8}$（1M），減速度 $=%s$ %s（1A）' % (sf(a, 2), U2), r'Slope $=\dfrac{0-24}{4.8-0.8}$ (1M); deceleration $=%s$ %s (1A)' % (sf(a, 2), U2), '1M+1A'),
     P(2, 2, r'求停車距離。', r'Find the stopping distance.',
       r'面積 $=24(0.8)+\dfrac12(24)(4.0)$（1M）$=%s$ m（1A）' % sf(D, 3), r'Area $=24(0.8)+\dfrac12(24)(4.0)$ (1M) $=%s$ m (1A)' % sf(D, 3), '1M+1A'),
     P(1, 2, r'若司機疲倦，反應時間增至 1.2 s，而剎車情況不變，求新的停車距離。', r'If the driver is tired and the reaction time increases to 1.2 s with the same braking, find the new stopping distance.',
       r'$24(1.2)+48=%s$ m' % sf(D2, 3), r'$24(1.2)+48=%s$ m' % sf(D2, 3), '1A')],
    fig=graph(5, 1, 0, 28, 4, [([(0, u), (tr, u), (ts, 0)], 'very thick')], u=0.8, grid=True, minor=4, guides=[(tr, u)],
              labels=[(tr, 0, '0.8', 'below'), (ts, 0, '4.8', 'below')], xt=[2, 3])))

# T-SQ8 中：火車在兩站之間
a1, vm, a2, D = 0.60, 18.0, 0.90, 1350.0
t1, s1 = vm / a1, vm ** 2 / (2 * a1)
t3, s3 = vm / a2, vm ** 2 / (2 * a2)
t2 = (D - s1 - s3) / vm
TT = t1 + t2 + t3
NUM['TSQ8'] = (TT, 100)
Q.append(sq(2,
    r'一列火車由車站靜止開出，以 0.60 %s 的加速度均勻加速至 18 %s，然後勻速行駛，最後以 0.90 %s 的減速度均勻減速，剛好停在相距 1350 m 的下一個車站。' % (U2, U, U2),
    r'A train leaves a station from rest, accelerates uniformly at 0.60 %s to 18 %s, then travels at constant speed, and finally decelerates uniformly at 0.90 %s, stopping exactly at the next station 1350 m away.' % (U2, U, U2),
    [P(2, 3, r'求火車在加速階段及減速階段所走的距離。', r'Find the distances travelled by the train during the accelerating and decelerating stages.',
       r'加速：$\dfrac{18^2}{2(0.60)}=%s$ m（1A）；減速：$\dfrac{18^2}{2(0.90)}=%s$ m（1A）' % (g(s1), g(s3)),
       r'Accelerating: $\dfrac{18^2}{2(0.60)}=%s$ m (1A); decelerating: $\dfrac{18^2}{2(0.90)}=%s$ m (1A)' % (g(s1), g(s3)), '1A+1A'),
     P(2, 3, r'求火車由一站到下一站所需的總時間。', r'Find the total time taken by the train from one station to the next.',
       r'加速 %s s，減速 %s s；勻速 $\dfrac{1350-%s-%s}{18}=%s$ s（1M）；總時間 $=%s$ s（1A）' % (g(t1), g(t3), g(s1), g(s3), g(t2), g(TT)),
       r'Accelerating %s s, decelerating %s s; constant speed $\dfrac{1350-%s-%s}{18}=%s$ s (1M); total time $=%s$ s (1A)' % (g(t1), g(t3), g(s1), g(s3), g(t2), g(TT)), '1M+1A'),
     P(1, 1, r'求火車的平均速率。', r'Find the average speed of the train.',
       r'$\dfrac{1350}{%s}=%s$ %s' % (g(TT), sf(D / TT, 3), U), r'$\dfrac{1350}{%s}=%s$ %s' % (g(TT), sf(D / TT, 3), U), '1A')]))

# T-SQ9 難：巴士追汽車
V, d0, a = 12.0, 20.0, 2.5
te = V / a
disc = math.sqrt(V * V - 4 * (a / 2) * d0)
tA, tB = (V - disc) / a, (V + disc) / a
gmax = V * te - d0 - 0.5 * a * te ** 2
NUM['TSQ9'] = (gmax, 8.8)
Q.append(sq(3,
    r'交通燈轉綠時，一輛停在停車線的汽車由靜止開始以 2.5 %s 的勻加速度沿直路行駛。同一時刻，一輛在汽車後方 20 m、以 12 %s 勻速行駛的巴士在旁邊的行車線駛來，方向相同。' % (U2, U),
    r'When the traffic light turns green, a car waiting at the stop line starts from rest with a uniform acceleration of 2.5 %s along a straight road. At the same instant, a bus 20 m behind the car is moving at a steady 12 %s in the next lane in the same direction.' % (U2, U),
    [P(1, 1, r'汽車在何時與巴士的速率相同？', r'When does the car have the same speed as the bus?',
       r'$2.5t=12$，$t=%s$ s' % sf(te, 2), r'$2.5t=12$, $t=%s$ s' % sf(te, 2), '1A'),
     P(2, 3, r'求巴士追上汽車的時刻。', r'Find the time at which the bus catches up with the car.',
       r'$12t-20=\dfrac12(2.5)t^2$（1M），即 $1.25t^2-12t+20=0$；$t=%s$ s（1A）' % sf(tA, 3),
       r'$12t-20=\dfrac12(2.5)t^2$ (1M), i.e. $1.25t^2-12t+20=0$; $t=%s$ s (1A)' % sf(tA, 3), '1M+1A'),
     P(2, 3, r'巴士超越汽車後，汽車會再超越巴士。求汽車再超越巴士的時刻，並解釋為何會發生。', r'After the bus overtakes the car, the car later overtakes the bus again. Find when this happens and explain why.',
       r'同一方程的另一根 $t=%s$ s（1A）。汽車不斷加速，%s s 後比巴士快，最終追回並超越巴士（1）。' % (sf(tB, 3), sf(te, 2)),
       r'The other root of the same equation, $t=%s$ s (1A). The car keeps accelerating and is faster than the bus after %s s, so it eventually catches up and overtakes (1).' % (sf(tB, 3), sf(te, 2)), '1A+1'),
     P(2, 3, r'求巴士領先汽車的最大距離。', r'Find the maximum distance by which the bus leads the car.',
       r'在 $t=%s$ s 時（兩車速率相同）：巴士 $12(%s)-20=%s$ m，汽車 $\dfrac12(2.5)(%s)^2=%s$ m（1M）；最大距離 $=%s$ m（1A）' % (sf(te, 2), sf(te, 2), sf(V * te - d0, 3), sf(te, 2), sf(0.5 * a * te ** 2, 3), sf(gmax, 2)),
       r'At $t=%s$ s (equal speeds): bus $12(%s)-20=%s$ m, car $\dfrac12(2.5)(%s)^2=%s$ m (1M); maximum distance $=%s$ m (1A)' % (sf(te, 2), sf(te, 2), sf(V * te - d0, 3), sf(te, 2), sf(0.5 * a * te ** 2, 3), sf(gmax, 2)), '1M+1A')]))

# T-SQ10 中：接直尺量度反應時間
trials = [17.5, 19.0, 18.1]
mean = sum(trials) / 3
trt = math.sqrt(2 * (mean / 100) / GV)
v = 22.0
NUM['TSQ10'] = (mean, 18.2)
rz = [('次數', ['1', '2', '3']), ('下落距離 / cm', ['%.1f' % x for x in trials])]
re_ = [('Trial', ['1', '2', '3']), ('Distance fallen / cm', ['%.1f' % x for x in trials])]
Q.append(sq(2,
    r'一名學生用「接直尺」的方法量度自己的反應時間：同學在他手指之間由靜止放開一把直尺，他看見直尺下落便立即把它接住。三次的結果如下表。%s' % GS,
    r'A student measures his reaction time by catching a rule: a classmate releases a rule from rest between his fingers, and he catches it as soon as he sees it fall. The results of three trials are shown in the table. %s' % GE,
    [P(2, 3, r'求直尺下落的平均距離，並由此求學生的反應時間。', r'Find the mean distance fallen by the rule and hence the reaction time of the student.',
       r'平均 $=%s$ cm（1A）；$0.%s=\dfrac12(9.81)t^2$，$t=%s$ s（1A）' % (sf(mean, 3), sf(mean, 3).replace('.', ''), sf(trt, 3)),
       r'Mean $=%s$ cm (1A); $0.%s=\dfrac12(9.81)t^2$, $t=%s$ s (1A)' % (sf(mean, 3), sf(mean, 3).replace('.', ''), sf(trt, 3)), '1A+1A'),
     P(2, 2, r'若這名學生以 22 %s 駕駛，求他的思考距離。' % U, r'If this student drives at 22 %s, find his thinking distance.' % U,
       r'$22\times%s$（1M）$=%s$ m（1A）（用 $t=%s$ s 計得 %s m 亦可）' % (sf(trt, 3), sf(v * trt, 3), sf(trt, 3), sf(v * float(sf(trt, 3)), 3)), r'$22\times%s$ (1M) $=%s$ m (1A) (%s m, using $t=%s$ s, is also accepted)' % (sf(trt, 3), sf(v * trt, 3), sf(v * float(sf(trt, 3)), 3), sf(trt, 3)), '1M+1A'),
     P(1, 2, r'解釋為何駕駛時使用手提電話會增加停車距離。', r'Explain why using a mobile phone while driving increases the stopping distance.',
       r'分心令反應時間增加，思考距離（= 車速 × 反應時間）增加，所以停車距離增加。', r'Distraction increases the reaction time, so the thinking distance (= speed × reaction time) and hence the stopping distance increase.', '1')],
    fig_zh=table(rz, hw=2.6, cw=1.0), fig_en=table(re_, hw=3.2, cw=1.0)))

# =====================================================================
# 課題 two：S（6）
# =====================================================================
trs = 12.6 / 18.0
NUM['TS1'] = (trs, 0.70)
Q.append(s(1, 2, 2,
    r'一名司機以 18 %s 駕駛。他看見前方有危險後，汽車在他開始剎車前行駛了 12.6 m。求司機的反應時間。' % U,
    r'A driver is driving at 18 %s. After he sees a hazard ahead, the car travels 12.6 m before he starts to brake. Find the reaction time of the driver.' % U,
    r'思考距離 = 車速 × 反應時間：$12.6=18t$（1M）；$t=%s$ s（1A）' % sf(trs, 2), r'Thinking distance = speed × reaction time: $12.6=18t$ (1M); $t=%s$ s (1A)' % sf(trs, 2)))

D = 0.5 * 3.0 * 5.0 ** 2 + 15.0 * 10
NUM['TS2'] = (D, 187.5)
Q.append(s(1, 2, 3,
    r'一輛汽車由靜止開始以 3.0 %s 的加速度行駛 5.0 s，然後以所達到的速率勻速行駛 10 s。求汽車共走了多遠。' % U2,
    r'A car starts from rest and accelerates at 3.0 %s for 5.0 s, then travels at the speed reached for 10 s. Find the total distance travelled by the car.' % U2,
    r'第一段 $\dfrac12(3.0)(5.0)^2=37.5$ m；速率 $=15$ %s，第二段 $15\times10=150$ m（1M）；共 %s m（1A）' % (U, sf(D, 3)),
    r'Stage 1 $\dfrac12(3.0)(5.0)^2=37.5$ m; speed $=15$ %s, stage 2 $15\times10=150$ m (1M); total %s m (1A)' % (U, sf(D, 3))))

u, tr, a = 28.0, 0.55, 7.0
D = u * tr + u * u / (2 * a)
NUM['TS3'] = (D, 71.4)
Q.append(s(2, 2, 3,
    r'一輛汽車以 28 %s 行駛。司機的反應時間是 0.55 s，剎車時的減速度是 7.0 %s。求停車距離。' % (U, U2),
    r'A car is travelling at 28 %s. The reaction time of the driver is 0.55 s and the deceleration during braking is 7.0 %s. Find the stopping distance.' % (U, U2),
    r'$28(0.55)+\dfrac{28^2}{2(7.0)}=%s+%s$（1M）$=%s$ m（1A）' % (sf(u * tr, 3), g(u * u / (2 * a)), sf(D, 3)),
    r'$28(0.55)+\dfrac{28^2}{2(7.0)}=%s+%s$ (1M) $=%s$ m (1A)' % (sf(u * tr, 3), g(u * u / (2 * a)), sf(D, 3))))

t1 = 2 * 90 / (24 + 6)
av = (90 + 6 * 5) / (t1 + 5)
NUM['TS4'] = (av, 10.909)
Q.append(s(2, 3, 4,
    r'一輛汽車在 90 m 內由 24 %s 均勻減速至 6.0 %s，然後以 6.0 %s 勻速行駛 5.0 s。求汽車在整段運動中的平均速率。' % (U, U, U),
    r'A car decelerates uniformly from 24 %s to 6.0 %s over 90 m, then travels at a steady 6.0 %s for 5.0 s. Find the average speed of the car for the whole motion.' % (U, U, U),
    r'減速時間：$90=\dfrac12(24+6.0)t$，$t=%s$ s（1M）；總距離 $=90+30=120$ m（1M）；平均速率 $=\dfrac{120}{%s}=%s$ %s（1A）' % (g(t1), g(t1 + 5), sf(av, 3), U),
    r'Decelerating time: $90=\dfrac12(24+6.0)t$, $t=%s$ s (1M); total distance $=90+30=120$ m (1M); average speed $=\dfrac{120}{%s}=%s$ %s (1A)' % (g(t1), g(t1 + 5), sf(av, 3), U)))

V, a = 9.0, 1.5
tc = 2 * V / a
NUM['TS5'] = (a * tc, 18.0)
Q.append(s(2, 2, 3,
    r'一名跑手以 9.0 %s 的勻速跑過站在起點的單車手，同一時刻單車手由靜止開始以 1.5 %s 的勻加速度追趕。求單車手追上跑手時的速率。' % (U, U2),
    r'A runner moving at a steady 9.0 %s passes a cyclist standing at the start. At that instant the cyclist starts from rest with a uniform acceleration of 1.5 %s to chase the runner. Find the speed of the cyclist when he catches up with the runner.' % (U, U2),
    r'$9.0t=\dfrac12(1.5)t^2$，$t=%s$ s（1M）；$v=1.5\times%s=%s$ %s（1A）' % (g(tc), g(tc), g(a * tc), U),
    r'$9.0t=\dfrac12(1.5)t^2$, $t=%s$ s (1M); $v=1.5\times%s=%s$ %s (1A)' % (g(tc), g(tc), g(a * tc), U)))

a1, a2, TT = 1.2, 1.8, 25.0
t1 = TT * a2 / (a1 + a2)
vm = a1 * t1
D = 0.5 * vm * TT
NUM['TS6'] = (D, 225)
Q.append(s(3, 3, 4,
    r'一輛巴士由一個車站靜止開出，先以 1.2 %s 均勻加速，然後立即以 1.8 %s 均勻減速，剛好停在下一個車站。全程需時 25 s。求兩個車站之間的距離。' % (U2, U2),
    r'A bus leaves a stop from rest, accelerates uniformly at 1.2 %s and then immediately decelerates uniformly at 1.8 %s, stopping exactly at the next stop. The whole journey takes 25 s. Find the distance between the two stops.' % (U2, U2),
    r'設最高速率為 $v$：$\dfrac v{1.2}+\dfrac v{1.8}=25$（1M），$v=%s$ %s（1M）；距離 $=\dfrac12(%s)(25)=%s$ m（1A）' % (g(vm), U, g(vm), g(D)),
    r'Let the maximum speed be $v$: $\dfrac v{1.2}+\dfrac v{1.8}=25$ (1M), $v=%s$ %s (1M); distance $=\dfrac12(%s)(25)=%s$ m (1A)' % (g(vm), U, g(vm), g(D))))

# @@ENDBODY

# =====================================================================
def _selfcheck():
    from collections import Counter
    for opts, cor, let in CHECK:
        assert opts['ABCD'.index(let)] == cor, (opts, cor, let)
        assert len(set(opts)) == 4, opts
    for i, q in enumerate(Q):
        assert q['diff'] in (1, 2, 3) and q['topic'] in TOPICS
        txt = repr(q)
        assert '@' not in txt, i
        if q['kind'] == 'MC':
            for k in ('opts', 'opts_zh', 'opts_en'):
                if k in q:
                    assert len(q[k]) == 4 and len(set(q[k])) == 4, (i, q[k])
        if q['kind'] == 'SQ':
            assert 2 <= sum(p['marks'] for p in q['parts']) <= 8 and 2 <= len(q['parts']) <= 4, i
        if q['kind'] == 'S':
            assert 2 <= q['marks'] <= 3, i
    for k, (v, ref) in NUM.items():
        assert abs(v - ref) <= 1e-3 * abs(ref) + 1e-9, (k, v, ref)
    cnt = Counter((q['topic'], q['kind']) for q in Q)
    assert cnt == Counter({('exp', 'MC'): 17, ('exp', 'SQ'): 10, ('exp', 'S'): 7,
                           ('free', 'MC'): 17, ('free', 'SQ'): 10, ('free', 'S'): 7,
                           ('two', 'MC'): 16, ('two', 'SQ'): 10, ('two', 'S'): 6}), cnt
    assert len(Q) == 100
    dd = Counter(q['diff'] for q in Q)
    assert 27 <= dd[1] <= 33 and 46 <= dd[2] <= 54 and 17 <= dd[3] <= 23, dd
    ans = Counter(q['answer'] for q in Q if q['kind'] == 'MC')
    assert max(ans.values()) - min(ans.values()) <= 4, ans
    nf = sum(1 for q in Q if q.get('fig') or q.get('fig_zh') or any(p.get('fig') or p.get('fig_zh') for p in q.get('parts', [])))
    sqf = sum(1 for q in Q if q['kind'] == 'SQ' and (q.get('fig') or q.get('fig_zh') or q.get('zh_after')))
    return dict(diff=dict(sorted(dd.items())), ans=dict(sorted(ans.items())), figs=nf, sq_fig=sqf, n=len(Q))


if __name__ == '__main__':
    print(_selfcheck())
else:
    _selfcheck()
