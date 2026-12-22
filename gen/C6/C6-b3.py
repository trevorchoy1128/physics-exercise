# C6 新題批次 C6-b3：楊氏雙縫實驗（MC 50、SQ 30、S 20）
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
from figlib import thermometer, bulb  # noqa: F401
import math

TOPICS = {'ds': {'zh': '楊氏雙縫實驗', 'en': "Young's double-slit experiment"}}
T = 'ds'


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


def sci(x, n=3):
    x = float('%.12g' % x)
    e = math.floor(math.log10(abs(x)))
    m = sf(x / 10 ** e, n)
    if float(m) >= 10:
        e += 1
        m = sf(x / 10 ** e, n)
    return r'%s\times10^{%d}' % (m, e)


# ---------------- 圖 ----------------
LAB = {
    'zh': {'laser': '激光', 'ds': '雙縫', 'screen': '屏幕', 'bright': '灰色部分\\\\為亮紋', 'water': '水',
           'strip': '屏幕上的干涉條紋（灰色部分為亮紋）', 'white': '白光源', 'liquid': '液體',
           'ss': '單縫', 'filter': '濾光片', 'rfilter': '紅色濾光片', 'gfilter': '綠色濾光片', 'cm': 'cm'},
    'en': {'laser': 'laser', 'ds': 'double slit', 'screen': 'screen', 'bright': 'grey regions\\\\are bright', 'water': 'water',
           'strip': 'interference fringes on the screen (grey: bright fringes)', 'white': 'white light source',
           'liquid': 'liquid', 'ss': 'single slit', 'filter': 'filter', 'rfilter': 'red filter', 'gfilter': 'green filter', 'cm': 'cm'},
}
PIC = r'\begin{tikzpicture}[font=\small,line cap=round]'
END = r'\end{tikzpicture}'


def ray(x1, y1, x2, y2, opt='thick'):
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    return (r'\draw[%s,-{Stealth[length=2.4mm]}] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, x1, y1, mx, my) +
            r'\draw[%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, mx, my, x2, y2))


def dimh(x1, x2, y, lab, pos='below'):
    return (r'\draw[{Stealth[length=1.8mm]}-{Stealth[length=1.8mm]}] (%.3f,%.3f) -- (%.3f,%.3f) node[midway,%s,inner sep=2pt] {%s};' % (x1, y, x2, y, pos, lab) +
            r'\draw[gray] (%.3f,%.3f) -- ++(0,0.25) (%.3f,%.3f) -- ++(0,0.25);' % (x1, y - 0.12, x2, y - 0.12))


def dimv(x, y1, y2):
    return r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (%.3f,%.3f) -- (%.3f,%.3f);' % (x, y1, x, y2)


def setup(L, lam=None, a=None, D=None, dy=None, src='laser', medium=None, P=None, O=False, filt=None):
    """雙縫裝置（側視，不按比例）。
    src='white'：鎢絲燈泡 + (濾光片) + 單縫。medium='water'/'liquid'：整個浸在液體；'gap'：只有雙縫與屏幕之間有液體。"""
    t = LAB[L]
    b = PIC
    if medium in ('water', 'liquid'):
        x0 = -5.1 if src == 'white' else -0.3
        b += r'\fill[gray!12] (%.2f,-1.95) rectangle (9.5,2.5); \draw (%.2f,-1.95) rectangle (9.5,2.5);' % (x0, x0)
        b += r'\node[above right] at (%.2f,-1.95) {%s};' % (x0, t[medium])
    if medium == 'gap':
        b += r'\fill[gray!12] (3.0,-1.45) rectangle (8.5,1.4); \draw (3.0,-1.45) rectangle (8.5,1.4);'
        b += r'\node[above] at (5.75,-1.45) {%s};' % t['liquid']
    if src == 'white':
        b += bulb(-3.4, 0.05, 0.8)
        b += r'\node[above,align=center] at (-3.6,0.55) {%s};' % t['white']
        if filt:
            b += ray(-3.0, 0, -1.95, 0) + ray(-1.75, 0, -0.55, 0)
            b += r'\fill[gray!35] (-1.92,-0.8) rectangle (-1.78,0.8); \draw (-1.92,-0.8) rectangle (-1.78,0.8);'
            b += r'\node[below,align=center] at (-1.85,-0.8) {%s};' % t[filt]
        else:
            b += ray(-3.0, 0, -0.55, 0)
        b += r'\draw[line width=1.3pt] (-0.5,-1.2)--(-0.5,-0.08) (-0.5,0.08)--(-0.5,1.2); \node[above] at (-0.5,1.2) {%s};' % t['ss']
        b += ray(-0.5, 0, 2.75, 0)
    else:
        b += r'\draw[thick,fill=white] (0,-0.35) rectangle (1.4,0.35); \node at (0.7,0) {%s};' % t['laser']
        b += ray(1.4, 0, 2.7, 0)
    if lam:
        b += r'\node[above,inner sep=3pt] at (%.2f,0) {%s};' % (2.12 if src != 'white' else 1.2, lam)
    b += r'\draw[line width=1.3pt] (2.9,-1.5)--(2.9,-0.34) (2.9,-0.16)--(2.9,0.16) (2.9,0.34)--(2.9,1.5);'
    b += r'\node[above] at (2.9,1.5) {%s};' % t['ds']
    if a:
        b += r'\draw[gray] (2.9,0.25) -- (3.55,0.25) (2.9,-0.25) -- (3.55,-0.25);'
        b += dimv(3.45, -0.25, 0.25) + r'\node[right,inner sep=2pt] at (3.55,0) {%s};' % a
    b += r'\draw[line width=1.6pt] (8.6,-1.7)--(8.6,1.7); \node[above] at (8.6,1.7) {%s};' % t['screen']
    if O:
        b += r'\draw[dashed] (2.9,0) -- (8.6,0); \fill (8.6,0) circle (1.6pt); \node[right,inner sep=3pt] at (8.6,0) {O};'
    if P:
        lab, py = P
        b += r'\draw (2.9,0.25) -- (8.6,%.3f) (2.9,-0.25) -- (8.6,%.3f);' % (py, py)
        b += r'\fill (8.6,%.3f) circle (1.6pt); \node[right,inner sep=3pt] at (8.6,%.3f) {%s};' % (py, py, lab)
    if D:
        b += dimh(2.9, 8.6, -2.35 if medium in ('water', 'liquid') else -2.15, D)
    if dy:
        b += r'\fill[gray!60] (8.75,0.42) rectangle (8.95,0.78) (8.75,-0.18) rectangle (8.95,0.18) (8.75,-0.78) rectangle (8.95,-0.42);'
        b += r'\draw[gray] (8.95,0.6) -- (9.45,0.6) (8.95,0) -- (9.45,0);'
        b += dimv(9.35, 0, 0.6) + r'\node[right,inner sep=2pt] at (9.45,0.3) {%s};' % dy
        b += r'\node[right,align=left,font=\footnotesize] at (9.0,-0.65) {%s};' % t['bright']
    return b + END


def strip(L, n, sep=1.2, dim=None, labels=None, cap=True, tag=None):
    """屏幕正面看的條紋：n 條亮紋（位置 0..n-1）。dim=(p1,p2,文字)，p 可為 x.5；labels={位置: 標籤}（箭咀在下）。"""
    w, x0 = 0.34, 0.75
    W = 2 * x0 + (n - 1) * sep
    X = lambda i: x0 + i * sep
    b = PIC + r'\draw (0,0) rectangle (%.2f,1.0);' % W
    for i in range(n):
        b += r'\fill[gray!60] (%.3f,0.08) rectangle (%.3f,0.92);' % (X(i) - w / 2, X(i) + w / 2)
    if tag:
        b += r'\node[left] at (-0.1,0.5) {%s};' % tag
    if dim:
        i, j, lab = dim
        b += r'\draw[gray] (%.3f,0.92) -- (%.3f,1.5) (%.3f,0.92) -- (%.3f,1.5);' % (X(i), X(i), X(j), X(j))
        b += (r'\draw[{Stealth[length=1.8mm]}-{Stealth[length=1.8mm]}] (%.3f,1.38) -- (%.3f,1.38) node[midway,above,inner sep=2pt] {%s};'
              % (X(i), X(j), lab))
    low = 0.0
    for p, lab in (labels or {}).items():
        b += r'\draw[-{Stealth[length=1.6mm]}] (%.3f,-0.55) -- (%.3f,-0.04); \node[below,inner sep=1pt] at (%.3f,-0.55) {%s};' % (X(p), X(p), X(p), lab)
        low = -1.0
    if cap:
        b += r'\node[below,font=\footnotesize] at (%.2f,%.2f) {%s};' % (W / 2, low - 0.05, LAB[L]['strip'])
    return b + END


def rstrip(L, pos, r0, r1, s=1.5, labels=None):
    """條紋放在米尺（cm）上：pos 為各亮紋中心的讀數（cm）。"""
    w = 0.3
    X = lambda v: (v - r0) * s
    W = (r1 - r0) * s
    m = 0.35
    b = PIC + r'\draw (%.2f,0) rectangle (%.2f,1.0);' % (-m, W + m)
    for p in pos:
        b += r'\fill[gray!60] (%.3f,0.08) rectangle (%.3f,0.92);' % (X(p) - w / 2, X(p) + w / 2)
    b += r'\draw[fill=white] (%.2f,-0.85) rectangle (%.2f,-0.05);' % (-m, W + m)
    k = int(round((r1 - r0) * 10))
    for i in range(k + 1):
        v = r0 + i / 10
        h = 0.32 if i % 10 == 0 else (0.22 if i % 5 == 0 else 0.13)
        b += r'\draw[line width=0.4pt] (%.3f,-0.05) -- ++(0,%.2f);' % (X(v), -h)
        if i % 10 == 0:
            b += r'\node[font=\scriptsize,inner sep=1pt] at (%.3f,-0.62) {%d};' % (X(v), int(round(v)))
    b += r'\node[font=\scriptsize,right,inner sep=2pt] at (%.2f,-0.45) {cm};' % (W + m)
    for p, lab in (labels or {}).items():
        b += r'\node[above,inner sep=2pt] at (%.3f,1.0) {%s};' % (X(p), lab)
    b += r'\node[below,font=\footnotesize] at (%.2f,-0.9) {%s};' % (W / 2, LAB[L]['strip'])
    return b + END


def two(L, nx, ny, lab_len):
    """圖樣 X、Y：同一段長度內分別有 nx、ny 條亮紋（兩端都是亮紋中心）。"""
    w, x0, Ln = 0.3, 0.7, 6.0
    W = Ln + 2 * x0
    b = PIC
    for k, (tag, n, y) in enumerate((('X', nx, 1.6), ('Y', ny, 0.0))):
        b += r'\draw (0,%.2f) rectangle (%.2f,%.2f);' % (y, W, y + 1.0)
        sp = Ln / (n - 1)
        for i in range(n):
            x = x0 + i * sp
            b += r'\fill[gray!60] (%.3f,%.3f) rectangle (%.3f,%.3f);' % (x - w / 2, y + 0.08, x + w / 2, y + 0.92)
        b += r'\node[left] at (-0.1,%.2f) {%s};' % (y + 0.5, tag)
    b += r'\draw[dashed,gray] (%.2f,-0.1) -- (%.2f,2.75) (%.2f,-0.1) -- (%.2f,2.75);' % (x0, x0, x0 + Ln, x0 + Ln)
    b += (r'\draw[{Stealth[length=1.8mm]}-{Stealth[length=1.8mm]}] (%.3f,2.95) -- (%.3f,2.95) node[midway,above,inner sep=2pt] {%s};'
          % (x0, x0 + Ln, lab_len))
    b += r'\node[below,font=\footnotesize] at (%.2f,-0.15) {%s};' % (W / 2, LAB[L]['strip'])
    return b + END


def graph(pts, xmax, ymax, nx, ny, xlab, ylab, line=None, c=0.5, xt=2, yt=2):
    """方格紙圖（正方形方格，每格 c cm）。nx, ny：格數；pts 以數據單位；line=斜率（過原點）。"""
    sx, sy = nx * c / xmax, ny * c / ymax
    W, H = nx * c, ny * c
    b = PIC + r'\draw[step=%.2f,gray!40,line width=0.3pt] (0,0) grid (%.2f,%.2f);' % (c, W, H)
    b += r'\draw[-{Stealth[length=2mm]}] (0,0) -- (%.2f,0) node[right] {%s};' % (W + 0.4, xlab)
    b += r'\draw[-{Stealth[length=2mm]}] (0,0) -- (0,%.2f) node[above] {%s};' % (H + 0.4, ylab)
    for i in range(0, nx + 1, xt):
        b += r'\node[below,font=\footnotesize] at (%.2f,0) {%s};' % (i * c, ('%g' % round(i * xmax / nx, 6)))
    for j in range(yt, ny + 1, yt):
        b += r'\node[left,font=\footnotesize] at (0,%.2f) {%s};' % (j * c, ('%g' % round(j * ymax / ny, 6)))
    if line:
        xe = min(xmax, ymax / line)
        b += r'\draw[thick] (0,0) -- (%.3f,%.3f);' % (xe * sx, line * xe * sy)
    for x, y in pts:
        b += r'\draw[thick] (%.3f,%.3f) +(-0.09,-0.09) -- +(0.09,0.09) +(-0.09,0.09) -- +(0.09,-0.09);' % (x * sx, y * sy)
    return b + END


def table(rows, hw=2.6, cw=1.5):
    ncol = len(rows[0][1]) + 1
    rh = 0.66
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
        b += r'\node[text height=1.7ex,text depth=0.5ex] at (%.2f,%.2f) {%s};' % (hw / 2, y, h)
        for c, v in enumerate(vals):
            b += r'\node[text height=1.7ex,text depth=0.5ex] at (%.2f,%.2f) {%s};' % (hw + (c + 0.5) * cw, y, v)
    return b + END


def figs(fn, *a, **k):
    return {'fig_zh': fn('zh', *a, **k), 'fig_en': fn('en', *a, **k)}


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


def mm(x, n=3):
    """m → mm 字串"""
    return sf(x * 1e3, n)


def nm(x, n=3):
    return sf(x * 1e9, n)


Q = []

# =====================================================================
# MC — 易
# =====================================================================
# E1 條紋圖：9 條亮紋
tot, n = 20.0, 9
Q.append(mc(1,
    r'單色光通過雙縫，在屏幕上形成下圖所示的干涉條紋。圖中標示了最左和最右兩條亮紋中心之間的距離。條紋間距是多少？',
    r'Monochromatic light passes through a double slit and forms the interference fringes shown on a screen. The distance between the centres of the leftmost and the rightmost bright fringes is marked. What is the fringe separation?',
    sf(tot / (n - 1), 3) + ' mm', [sf(tot / n, 3) + ' mm', sf(tot / (n + 1), 3) + ' mm', sf(tot / (n - 2), 3) + ' mm'], 'A',
    r'圖中有 %d 條亮紋，即 %d 個間距：$\Delta y=\dfrac{20.0}{%d}=%s$ mm。B：除以亮紋數目 %d；C：除以 %d；D：除以 %d（少數了一個間距）。' % (n, n - 1, n - 1, sf(tot / (n - 1), 3), n, n + 1, n - 2),
    r'There are %d bright fringes, i.e. %d spacings: $\Delta y=\dfrac{20.0}{%d}=%s$ mm. B: divided by the number of fringes %d; C: divided by %d; D: divided by %d (one spacing missed).' % (n, n - 1, n - 1, sf(tot / (n - 1), 3), n, n + 1, n - 2),
    **figs(strip, n, 0.95, dim=(0, n - 1, '20.0 mm'))))

# E2 條紋圖：第 2 至第 6 條亮紋
tot, n = 9.6, 7
dy = tot / 4
Q.append(mc(1,
    r'下圖顯示雙縫干涉實驗中屏幕上的 7 條亮紋。圖中標示了從左數起第 2 條至第 6 條亮紋中心之間的距離。條紋間距是多少？',
    r'The figure shows 7 bright fringes on the screen in a double-slit interference experiment. The distance between the centres of the 2nd and the 6th bright fringes (counting from the left) is marked. What is the fringe separation?',
    sf(dy, 2) + ' mm', [sf(tot / 5, 3) + ' mm', sf(tot / 7, 3) + ' mm', sf(tot / 6, 2) + ' mm'], 'B',
    r'第 2 條至第 6 條亮紋之間有 $6-2=4$ 個間距：$\Delta y=\dfrac{9.6}{4}=%s$ mm。A：除以 5（數了亮紋數目）；C：除以全部亮紋數目 7；D：除以 6。' % sf(dy, 2),
    r'There are $6-2=4$ spacings between the 2nd and the 6th bright fringes: $\Delta y=\dfrac{9.6}{4}=%s$ mm. A: divided by 5 (number of fringes counted); C: divided by the total number of fringes 7; D: divided by 6.' % sf(dy, 2),
    **figs(strip, n, 1.1, dim=(1, 5, '9.6 mm'))))

# E3 只改 D
dy0, D0, D1 = 2.0, 1.20, 1.80
dy1 = dy0 * D1 / D0
Q.append(mc(1,
    r'在楊氏雙縫實驗中，屏幕與雙縫相距 1.20 m 時，條紋間距為 2.0 mm。若只把屏幕移至與雙縫相距 1.80 m 的位置，條紋間距變為多少？',
    r"In a Young's double-slit experiment, the fringe separation is 2.0 mm when the screen is 1.20 m from the double slit. If only the screen is moved to 1.80 m from the double slit, what will the fringe separation become?",
    sf(dy1, 2) + ' mm', [sf(dy0 * D0 / D1, 3) + ' mm', sf(dy0, 2) + ' mm', sf(dy0 * (D1 / D0) ** 2, 2) + ' mm'], 'C',
    r'$\Delta y\propto D$：$\Delta y^{\prime}=2.0\times\dfrac{1.80}{1.20}=%s$ mm。A：比例倒轉；B：誤以為 $\Delta y$ 與 $D$ 無關；D：誤以為 $\Delta y\propto D^2$。' % sf(dy1, 2),
    r'$\Delta y\propto D$: $\Delta y^{\prime}=2.0\times\dfrac{1.80}{1.20}=%s$ mm. A: ratio inverted; B: $\Delta y$ wrongly taken as independent of $D$; D: $\Delta y\propto D^2$ wrongly assumed.' % sf(dy1, 2)))

# E4 縫距減半
Q.append(mc(1,
    r'在楊氏雙縫實驗中，若改用縫距只有原來一半的雙縫，而其他條件不變，條紋間距會怎樣改變？',
    r"In a Young's double-slit experiment, a double slit with half the original slit separation is used, with all other conditions unchanged. How does the fringe separation change?",
    ('變為原來的兩倍', 'It becomes twice the original.'),
    [('變為原來的一半', 'It becomes half the original.'), ('保持不變', 'It remains unchanged.'), ('變為原來的四倍', 'It becomes four times the original.')], 'D',
    r'$\Delta y=\dfrac{\lambda D}{a}$，$\Delta y\propto\dfrac{1}{a}$。$a$ 減半，$\Delta y$ 加倍。A：誤以為 $\Delta y\propto a$；B：誤以為縫距不影響條紋；C：誤以為 $\Delta y\propto\dfrac{1}{a^2}$。',
    r'$\Delta y=\dfrac{\lambda D}{a}$, so $\Delta y\propto\dfrac{1}{a}$. Halving $a$ doubles $\Delta y$. A: $\Delta y\propto a$ wrongly assumed; B: slit separation wrongly taken to have no effect; C: $\Delta y\propto\dfrac{1}{a^2}$ wrongly assumed.'))

# E5 哪一項改變令 Δy 減小
Q.append(mc(1,
    r'一個楊氏雙縫實驗使用紅色激光。下列哪一項改變會令條紋間距減小？',
    r"A Young's double-slit experiment uses a red laser. Which of the following changes would decrease the fringe separation?",
    ('改用藍色激光', 'Using a blue laser instead'),
    [('把屏幕移離雙縫', 'Moving the screen away from the double slit'), ('改用縫距較小的雙縫', 'Using a double slit of smaller slit separation'), ('改用功率較大的紅色激光', 'Using a red laser of higher power')], 'A',
    r'藍光波長比紅光短，$\Delta y\propto\lambda$，所以 $\Delta y$ 減小。B：$D$ 增大，$\Delta y$ 增大；C：$a$ 減小，$\Delta y$ 增大；D：功率較大只令亮紋較亮，波長不變，$\Delta y$ 不變。',
    r'Blue light has a shorter wavelength than red light and $\Delta y\propto\lambda$, so $\Delta y$ decreases. B: larger $D$ increases $\Delta y$; C: smaller $a$ increases $\Delta y$; D: higher power only makes the fringes brighter; $\lambda$ and $\Delta y$ are unchanged.'))

# E6 較亮激光
Q.append(mc(1,
    r'在楊氏雙縫實驗中，改用一支顏色相同但功率較大的激光筆。屏幕上的條紋會有甚麼改變？',
    r"In a Young's double-slit experiment, a laser pointer of the same colour but higher power is used. What change would be seen in the fringes on the screen?",
    ('條紋間距不變，亮紋較亮', 'The fringe separation is unchanged and the bright fringes are brighter.'),
    [('條紋間距增大，亮紋較亮', 'The fringe separation increases and the bright fringes are brighter.'),
     ('條紋間距減小，亮紋較亮', 'The fringe separation decreases and the bright fringes are brighter.'),
     ('條紋間距不變，但亮紋數目減少', 'The fringe separation is unchanged but there are fewer bright fringes.')], 'B',
    r'顏色相同即波長相同；$\Delta y=\dfrac{\lambda D}{a}$ 與光的強度無關，所以條紋間距不變。功率較大，到達屏幕的能量較多，亮紋較亮。',
    r'The same colour means the same wavelength. $\Delta y=\dfrac{\lambda D}{a}$ does not depend on the intensity, so the fringe separation is unchanged. A higher power delivers more energy to the screen, so the bright fringes are brighter.'))

# E7 白光：最靠近中央的顏色
Q.append(mc(1,
    r'在楊氏雙縫實驗中以白光作光源。屏幕中央是白色亮紋，兩旁是彩色條紋。在中央亮紋旁的第一組彩色條紋中，哪一種顏色最靠近中央亮紋？',
    r"In a Young's double-slit experiment, white light is used as the source. A white central fringe is seen with coloured fringes on both sides. In the first set of coloured fringes next to the central fringe, which colour is nearest to the central fringe?",
    ('紫色', 'Violet'), [('紅色', 'Red'), ('綠色', 'Green'), ('黃色', 'Yellow')], 'C',
    r'各顏色第 1 條亮紋與中央的距離為 $\Delta y=\dfrac{\lambda D}{a}\propto\lambda$。紫光波長最短，所以最靠近中央；紅光波長最長，離中央最遠（A 錯）。',
    r'The 1st bright fringe of each colour is at $\Delta y=\dfrac{\lambda D}{a}\propto\lambda$ from the centre. Violet has the shortest wavelength, so it is nearest the centre; red has the longest wavelength and is farthest (A is wrong).'))

# E8 由裝置圖求 Δy
lam, a, D = 532e-9, 0.20e-3, 1.25
dy = lam * D / a
Q.append(mc(1,
    r'下圖顯示一個楊氏雙縫實驗的裝置（不按比例），圖中標示了綠色激光的波長、雙縫間距及雙縫與屏幕的距離。屏幕上的條紋間距是多少？',
    r"The figure shows the set-up of a Young's double-slit experiment (not to scale). The wavelength of the green laser light, the slit separation and the distance between the double slit and the screen are marked. What is the fringe separation on the screen?",
    mm(dy) + ' mm', [mm(dy / 10) + ' mm', mm(dy * 10) + ' mm', r'$%s$ mm' % sci(dy, 3)], 'D',
    r'$\Delta y=\dfrac{\lambda D}{a}=\dfrac{(532\times10^{-9})(1.25)}{0.20\times10^{-3}}=%s$ m $=%s$ mm。A、B：把 0.20 mm 錯誤換算成 $2.0\times10^{-3}$ m 或 $2.0\times10^{-5}$ m；C：答案以 m 計卻寫成 mm。' % (sci(dy, 3), mm(dy)),
    r'$\Delta y=\dfrac{\lambda D}{a}=\dfrac{(532\times10^{-9})(1.25)}{0.20\times10^{-3}}=%s$ m $=%s$ mm. A, B: 0.20 mm wrongly converted to $2.0\times10^{-3}$ m or $2.0\times10^{-5}$ m; C: the value in m is written with the unit mm.' % (sci(dy, 3), mm(dy)),
    **figs(setup, lam='532 nm', a='0.20 mm', D='1.25 m')))
assert mm(dy) == '3.33'

# E9 單色光條紋特徵
Q.append(mc(1,
    r'在楊氏雙縫實驗中使用單色光。下列有關屏幕上條紋的描述，哪些正確？\\(1) 相鄰亮紋中心之間的距離相等。\\(2) 每條暗紋位於兩條相鄰亮紋的正中間。\\(3) 屏幕中央（與兩條縫距離相等的位置）是一條暗紋。',
    r"Monochromatic light is used in a Young's double-slit experiment. Which of the following descriptions of the fringes on the screen are correct?\\(1) Adjacent bright fringes are equally spaced.\\(2) Each dark fringe lies midway between two adjacent bright fringes.\\(3) The centre of the screen (equidistant from the two slits) is a dark fringe.",
    st('12'), [st('1'), st('23'), st('123')], 'A',
    r'(1)、(2) 正確：條紋間距 $\Delta y$ 不變，暗紋（程差 $(n+\frac{1}{2})\lambda$）在相鄰亮紋正中。(3) 錯：中央程差為零，是相長干涉，所以是亮紋。',
    r'(1) and (2) are correct: the spacing $\Delta y$ is constant and dark fringes (path difference $(n+\frac{1}{2})\lambda$) lie midway between adjacent bright fringes. (3) is wrong: the path difference at the centre is zero, giving constructive interference and a bright fringe.'))

# E10 紅改綠
Q.append(mc(1,
    r'一套楊氏雙縫裝置原本使用紅光。若改用綠光，其他條件不變，下列哪一項正確？',
    r"A Young's double-slit set-up originally uses red light. If green light is used instead with all other conditions unchanged, which of the following is correct?",
    ('條紋間距減小，因為綠光的波長較短', 'The fringe separation decreases because green light has a shorter wavelength.'),
    [('條紋間距增大，因為綠光的頻率較高', 'The fringe separation increases because green light has a higher frequency.'),
     ('條紋間距不變，因為光速不變', 'The fringe separation is unchanged because the speed of light is unchanged.'),
     ('條紋間距減小，因為綠光的速率較慢', 'The fringe separation decreases because green light travels more slowly.')], 'B',
    r'綠光波長比紅光短，$\Delta y\propto\lambda$，所以條紋間距減小。A：頻率較高即波長較短，$\Delta y$ 應減小；C：$\Delta y$ 取決於波長而非光速；D：在空氣中各色光速率相同。',
    r'Green light has a shorter wavelength than red light and $\Delta y\propto\lambda$, so the fringe separation decreases. A: a higher frequency means a shorter wavelength, so $\Delta y$ decreases; C: $\Delta y$ depends on the wavelength, not on the speed; D: all colours travel at the same speed in air.'))

# E11 米尺讀數
pos = [1.0, 1.6, 2.2, 2.8, 3.4, 4.0]
dy_cm = (pos[-1] - pos[0]) / (len(pos) - 1)
Q.append(mc(1,
    r'一名學生把一把米尺放在屏幕上，量度雙縫干涉條紋，如下圖所示。條紋間距是多少？',
    r'A student places a metre rule against the screen to measure the double-slit interference fringes, as shown in the figure. What is the fringe separation?',
    sf(dy_cm * 10, 2) + ' mm', [sf((pos[-1] - pos[0]) / len(pos) * 10, 2) + ' mm', sf(dy_cm, 2) + ' mm', sf(pos[-1] / len(pos) * 10, 2) + ' mm'], 'C',
    r'第一條亮紋在 1.0 cm，最後一條（第 6 條）在 4.0 cm，之間有 5 個間距：$\Delta y=\dfrac{4.0-1.0}{5}=0.60$ cm $=6.0$ mm。A：除以 6；B：單位寫錯（0.60 cm 不是 0.60 mm）；D：直接用 4.0 cm 除以 6，沒有減去起點讀數。',
    r'The first bright fringe is at 1.0 cm and the last (6th) at 4.0 cm, giving 5 spacings: $\Delta y=\dfrac{4.0-1.0}{5}=0.60$ cm $=6.0$ mm. A: divided by 6; B: wrong unit (0.60 cm, not 0.60 mm); D: 4.0 cm divided by 6 without subtracting the starting reading.',
    **figs(rstrip, pos, 0, 5, 1.5)))
assert sf(dy_cm * 10, 2) == '6.0'

# E12 不需要量度的量
Q.append(mc(1,
    r'一名學生用楊氏雙縫實驗量度激光的波長。下列哪一個量是計算波長時不需要的？',
    r"A student uses a Young's double-slit experiment to measure the wavelength of a laser. Which of the following quantities is NOT needed to calculate the wavelength?",
    ('每條縫的闊度', 'the width of each slit'),
    [('兩條縫中心之間的距離', 'the distance between the centres of the two slits'), ('雙縫與屏幕的距離', 'the distance between the double slit and the screen'), ('條紋間距', 'the fringe separation')], 'D',
    r'$\lambda=\dfrac{a\,\Delta y}{D}$，需要縫距 $a$、雙縫與屏幕距離 $D$ 及條紋間距 $\Delta y$。每條縫的闊度不在公式內。',
    r'$\lambda=\dfrac{a\,\Delta y}{D}$ requires the slit separation $a$, the slit-to-screen distance $D$ and the fringe separation $\Delta y$. The width of each slit does not appear in the formula.'))

# E13 縫距增大
Q.append(mc(1,
    r'在楊氏雙縫實驗中，改用縫距較大的雙縫，其他條件不變。屏幕上的條紋會怎樣？',
    r"In a Young's double-slit experiment, a double slit of larger slit separation is used, with all other conditions unchanged. What happens to the fringes on the screen?",
    ('條紋變得較密（條紋間距減小）', 'The fringes become closer together (smaller fringe separation).'),
    [('條紋變得較疏（條紋間距增大）', 'The fringes become farther apart (larger fringe separation).'),
     ('條紋間距不變，但中央亮紋變闊', 'The fringe separation is unchanged but the central fringe becomes wider.'),
     ('條紋消失', 'The fringes disappear.')], 'A',
    r'$\Delta y=\dfrac{\lambda D}{a}$，$a$ 增大則 $\Delta y$ 減小，條紋較密。B：關係倒轉；C：縫距會影響條紋間距；D：兩條縫仍是相干波源，條紋不會消失。',
    r'$\Delta y=\dfrac{\lambda D}{a}$: a larger $a$ gives a smaller $\Delta y$, so the fringes are closer together. B: relation inverted; C: the slit separation does affect $\Delta y$; D: the two slits are still coherent sources, so the fringes do not disappear.'))

# E14 浸入水中：效果與原因
Q.append(mc(1,
    r'把一個楊氏雙縫實驗的整套裝置浸入水中。下列哪一項正確描述條紋間距的改變及其原因？',
    r"The whole set-up of a Young's double-slit experiment is immersed in water. Which of the following correctly describes the change in the fringe separation and its reason?",
    ('條紋間距減小，因為光在水中的波長較短', 'It decreases because the wavelength of light in water is shorter.'),
    [('條紋間距減小，因為光在水中的頻率較低', 'It decreases because the frequency of light in water is lower.'),
     ('條紋間距增大，因為光在水中的波長較長', 'It increases because the wavelength of light in water is longer.'),
     ('條紋間距增大，因為光在水中的速率較高', 'It increases because light travels faster in water.')], 'B',
    r'光進入水中，頻率不變，速率減小，所以波長 $\lambda=\dfrac{v}{f}$ 變短。$\Delta y\propto\lambda$，所以條紋間距減小。A：頻率不會改變；C、D：光在水中速率較低、波長較短。',
    r'When light enters water its frequency is unchanged and its speed decreases, so the wavelength $\lambda=\dfrac{v}{f}$ is shorter. Since $\Delta y\propto\lambda$, the fringe separation decreases. A: the frequency does not change; C, D: light is slower in water and its wavelength is shorter.'))

# E15 a 與 D 同時加倍
Q.append(mc(1,
    r'在楊氏雙縫實驗中，把雙縫與屏幕的距離加倍，同時改用縫距為原來兩倍的雙縫，波長不變。條紋間距會怎樣？',
    r"In a Young's double-slit experiment, the slit-to-screen distance is doubled and a double slit with twice the original slit separation is used. The wavelength is unchanged. What happens to the fringe separation?",
    ('保持不變', 'It remains unchanged.'),
    [('變為原來的兩倍', 'It becomes twice the original.'), ('變為原來的一半', 'It becomes half the original.'), ('變為原來的四倍', 'It becomes four times the original.')], 'C',
    r'$\Delta y=\dfrac{\lambda D}{a}$：$\Delta y^{\prime}=\dfrac{\lambda(2D)}{2a}=\Delta y$，保持不變。A：只考慮了 $D$；B：只考慮了 $a$；D：誤以為兩項改變都令 $\Delta y$ 加倍。',
    r'$\Delta y=\dfrac{\lambda D}{a}$: $\Delta y^{\prime}=\dfrac{\lambda(2D)}{2a}=\Delta y$, unchanged. A: only $D$ considered; B: only $a$ considered; D: both changes wrongly taken to double $\Delta y$.'))

# =====================================================================
# MC — 中
# =====================================================================
# M1 λ 及 D 同時改變
dy0 = 1.5
dy1 = dy0 * (630 / 450) * (1.4 / 1.0)
Q.append(mc(2,
    r'在楊氏雙縫實驗中，用波長 450 nm 的光，屏幕與雙縫相距 1.0 m 時，條紋間距為 1.5 mm。若改用波長 630 nm 的光，並把屏幕移至與雙縫相距 1.4 m，條紋間距變為多少？',
    r"In a Young's double-slit experiment using light of wavelength 450 nm with the screen 1.0 m from the slits, the fringe separation is 1.5 mm. If light of wavelength 630 nm is used and the screen is moved to 1.4 m from the slits, what will the fringe separation become?",
    sf(dy1, 3) + ' mm', [sf(dy0 * 1.4, 3) + ' mm', sf(dy0 / 1.4 / 1.4, 3) + ' mm', sf(dy0, 3) + ' mm'], 'D',
    r'$\Delta y\propto\lambda D$：$\Delta y^{\prime}=1.5\times\dfrac{630}{450}\times\dfrac{1.4}{1.0}=%s$ mm。A：只考慮了其中一項改變；B：兩個比例都倒轉；C：誤以為兩項改變互相抵消。' % sf(dy1, 3),
    r'$\Delta y\propto\lambda D$: $\Delta y^{\prime}=1.5\times\dfrac{630}{450}\times\dfrac{1.4}{1.0}=%s$ mm. A: only one of the changes considered; B: both ratios inverted; C: the two changes wrongly taken to cancel.' % sf(dy1, 3)))

# M2 條紋圖 12 條亮紋 → λ
tot, n, a, D = 22.0e-3, 12, 0.25e-3, 1.0
lam = a * (tot / (n - 1)) / D
w1, w2, w3 = a * (tot / n) / D, a * (tot / (n - 3)) / D, a * (tot / (n + 1)) / D
Q.append(mc(2,
    r'單色光照射縫距 0.25 mm 的雙縫，在與雙縫相距 1.0 m 的屏幕上形成下圖所示的條紋。圖中標示了最左和最右兩條亮紋中心的距離。光的波長是多少？',
    r'Monochromatic light falls on a double slit of slit separation 0.25 mm and forms the fringes shown on a screen 1.0 m away. The distance between the centres of the leftmost and the rightmost bright fringes is marked. What is the wavelength of the light?',
    nm(lam) + ' nm', [nm(w1) + ' nm', nm(w2) + ' nm', nm(w3) + ' nm'], 'A',
    r'12 條亮紋有 11 個間距：$\Delta y=\dfrac{22.0}{11}=2.00$ mm；$\lambda=\dfrac{a\,\Delta y}{D}=\dfrac{(0.25\times10^{-3})(2.00\times10^{-3})}{1.0}=%s$ m $=%s$ nm。B：除以 12；C：除以 9（數錯亮紋數目）；D：除以 13。' % (sci(lam, 3), nm(lam)),
    r'12 bright fringes give 11 spacings: $\Delta y=\dfrac{22.0}{11}=2.00$ mm; $\lambda=\dfrac{a\,\Delta y}{D}=\dfrac{(0.25\times10^{-3})(2.00\times10^{-3})}{1.0}=%s$ m $=%s$ nm. B: divided by 12; C: divided by 9 (fringes miscounted); D: divided by 13.' % (sci(lam, 3), nm(lam)),
    **figs(strip, n, 0.62, dim=(0, n - 1, '22.0 mm'))))
assert nm(lam) == '500'

# M3 白光源 + 濾光片 判斷
Q.append(mc(2,
    r'下圖顯示一個用白光源、單縫及雙縫進行的干涉實驗（不按比例）。下列哪些描述正確？\\(1) 在單縫前放紅色濾光片時，條紋間距比放藍色濾光片時大。\\(2) 不放濾光片時，中央亮紋是白色的。\\(3) 不放濾光片時，離中央愈遠，條紋愈清晰。',
    r'The figure shows an interference experiment using a white light source, a single slit and a double slit (not to scale). Which of the following descriptions are correct?\\(1) With a red filter in front of the single slit, the fringe separation is larger than that with a blue filter.\\(2) Without a filter, the central bright fringe is white.\\(3) Without a filter, the fringes become clearer farther from the centre.',
    st('12'), [st('1'), st('13'), st('123')], 'B',
    r'(1) 正確：紅光波長較長，$\Delta y\propto\lambda$。(2) 正確：中央各色程差均為零，全部相長干涉合成白色。(3) 錯：離中央愈遠，各色亮紋位置分得愈開並互相重疊，條紋變得模糊。',
    r'(1) correct: red light has a longer wavelength and $\Delta y\propto\lambda$. (2) correct: at the centre the path difference is zero for every colour, so all colours interfere constructively to give white. (3) wrong: farther from the centre the fringes of different colours separate and overlap, so the fringes become blurred.',
    **figs(setup, src='white')))

# M4 Δy–D 圖像 → λ
a = 0.40e-3
slope = 1.5  # mm per m
lam = slope * 1e-3 * a
pts = [(0.5, 0.78), (1.0, 1.48), (1.5, 2.28), (2.0, 2.97), (2.5, 3.77)]
Q.append(mc(2,
    r'一名學生用縫距 0.40 mm 的雙縫做楊氏雙縫實驗。他改變雙縫與屏幕的距離 $D$，量度條紋間距 $\Delta y$，並畫出下圖。光的波長是多少？',
    r"A student performs a Young's double-slit experiment with a double slit of slit separation 0.40 mm. He varies the slit-to-screen distance $D$, measures the fringe separation $\Delta y$ and plots the graph below. What is the wavelength of the light?",
    nm(lam, 2) + ' nm', [nm(lam / 10, 2) + ' nm', nm(lam * 10, 2) + ' nm', r'$%s$ nm' % sci(lam * 1e3 * 1e9, 2)], 'C',
    r'斜率 $=\dfrac{\Delta y}{D}=\dfrac{\lambda}{a}=\dfrac{3.0\text{ mm}}{2.0\text{ m}}=1.5\times10^{-3}$；$\lambda=(1.5\times10^{-3})(0.40\times10^{-3})=%s$ m $=%s$ nm。A、B：0.40 mm 換算錯誤（$4.0\times10^{-5}$ m 或 $4.0\times10^{-3}$ m）；D：斜率用了 mm/m 而沒有換算成 m/m。' % (sci(lam, 2), nm(lam, 2)),
    r'Slope $=\dfrac{\Delta y}{D}=\dfrac{\lambda}{a}=\dfrac{3.0\text{ mm}}{2.0\text{ m}}=1.5\times10^{-3}$; $\lambda=(1.5\times10^{-3})(0.40\times10^{-3})=%s$ m $=%s$ nm. A, B: 0.40 mm wrongly converted ($4.0\times10^{-5}$ m or $4.0\times10^{-3}$ m); D: the slope in mm/m used without converting to m/m.' % (sci(lam, 2), nm(lam, 2)),
    fig=graph(pts, 2.5, 4.0, 10, 8, r'$D$ / m', r'$\Delta y$ / mm', line=slope)))

# M5 同一段距離內的間距數目
n1 = 6 * 640 / 480
Q.append(mc(2,
    r'在楊氏雙縫實驗中，用波長 640 nm 的光時，屏幕上一段 18.0 mm 的距離內剛好有 6 個條紋間距。若改用波長 480 nm 的光，其他條件不變，同一段距離內有多少個條紋間距？',
    r"In a Young's double-slit experiment with light of wavelength 640 nm, a length of 18.0 mm on the screen contains exactly 6 fringe spacings. If light of wavelength 480 nm is used with all other conditions unchanged, how many fringe spacings are there in the same length?",
    '%d' % round(n1), ['5', '6', '12'], 'D',
    r'$\Delta y\propto\lambda$，同一段距離內的間距數目 $N=\dfrac{18.0}{\Delta y}\propto\dfrac{1}{\lambda}$：$N=6\times\dfrac{640}{480}=%d$。A：比例倒轉（$6\times\dfrac{480}{640}=4.5$，再進位為 5）；B：誤以為不變；C：誤以為條紋間距減半。' % round(n1),
    r'$\Delta y\propto\lambda$, so the number of spacings in a fixed length is $N=\dfrac{18.0}{\Delta y}\propto\dfrac{1}{\lambda}$: $N=6\times\dfrac{640}{480}=%d$. A: ratio inverted ($6\times\dfrac{480}{640}=4.5$, then rounded up to 5); B: assumed unchanged; C: the fringe separation wrongly taken to be halved.' % round(n1)))
assert abs(n1 - 8) < 1e-9

# M6 由頻率求 Δy
f, a, D, c = 5.45e14, 0.30e-3, 1.5, 3.0e8
lam = c / f
dy = lam * D / a
Q.append(mc(2,
    r'頻率為 $5.45\times10^{14}$ Hz 的單色光照射縫距 0.30 mm 的雙縫，屏幕與雙縫相距 1.5 m。條紋間距是多少？（空氣中光速 $=3.0\times10^{8}$ m s$^{-1}$）',
    r'Monochromatic light of frequency $5.45\times10^{14}$ Hz falls on a double slit of slit separation 0.30 mm. The screen is 1.5 m from the slits. What is the fringe separation? (Speed of light in air $=3.0\times10^{8}$ m s$^{-1}$)',
    mm(dy) + ' mm', [mm(dy / 10) + ' mm', mm(dy * 10, 3) + ' mm', mm(dy / 2) + ' mm'], 'A',
    r'$\lambda=\dfrac{c}{f}=\dfrac{3.0\times10^{8}}{5.45\times10^{14}}=%s$ m；$\Delta y=\dfrac{\lambda D}{a}=\dfrac{(%s)(1.5)}{0.30\times10^{-3}}=%s$ m $=%s$ mm。B、C：0.30 mm 換算錯誤；D：誤把亮紋與相鄰暗紋的距離當作條紋間距。' % (sci(lam, 3), sci(lam, 3), sci(dy, 3), mm(dy)),
    r'$\lambda=\dfrac{c}{f}=\dfrac{3.0\times10^{8}}{5.45\times10^{14}}=%s$ m; $\Delta y=\dfrac{\lambda D}{a}=\dfrac{(%s)(1.5)}{0.30\times10^{-3}}=%s$ m $=%s$ mm. B, C: 0.30 mm wrongly converted; D: the distance from a bright fringe to the adjacent dark fringe taken as the fringe separation.' % (sci(lam, 3), sci(lam, 3), sci(dy, 3), mm(dy))))

# M7 浸入水中：顏色
Q.append(mc(2,
    r'一個用綠色激光的楊氏雙縫實驗原本在空氣中進行。把整套裝置（包括屏幕）浸入水中後，屏幕上的條紋有甚麼改變？',
    r"A Young's double-slit experiment using a green laser is originally carried out in air. The whole set-up (including the screen) is then immersed in water. What change is seen in the fringes on the screen?",
    ('條紋仍是綠色，條紋間距減小', 'The fringes are still green and the fringe separation decreases.'),
    [('條紋變為藍色，因為光的波長變短', 'The fringes become blue because the wavelength becomes shorter.'),
     ('條紋仍是綠色，條紋間距不變', 'The fringes are still green and the fringe separation is unchanged.'),
     ('條紋變為紅色，條紋間距增大', 'The fringes become red and the fringe separation increases.')], 'B',
    r'光的顏色由頻率決定，光進入水中頻率不變，所以仍是綠色。水中波長變短，$\Delta y\propto\lambda$，所以條紋間距減小。A：顏色不由介質中的波長決定；C：忽略了波長的改變；D：顏色與間距的改變都錯。',
    r'The colour of light is determined by its frequency, which is unchanged in water, so the light is still green. The wavelength in water is shorter and $\Delta y\propto\lambda$, so the fringe separation decreases. A: colour is not determined by the wavelength in the medium; C: the change in wavelength is ignored; D: both the colour and the change in spacing are wrong.'))

# M8 浸入液體：判斷
Q.append(mc(2,
    r'把一個楊氏雙縫實驗的整套裝置由空氣移入某透明液體中。與在空氣中比較，下列哪些描述正確？\\(1) 光在雙縫與屏幕之間的速率減小。\\(2) 光的頻率不變。\\(3) 條紋間距減小。',
    r"The whole set-up of a Young's double-slit experiment is moved from air into a transparent liquid. Compared with in air, which of the following descriptions are correct?\\(1) The speed of light between the slits and the screen decreases.\\(2) The frequency of the light is unchanged.\\(3) The fringe separation decreases.",
    st('123'), [st('12'), st('13'), st('3')], 'C',
    r'光進入光密介質，速率減小 (1)；頻率由光源決定，不變 (2)；$\lambda=\dfrac{v}{f}$ 變短，$\Delta y\propto\lambda$，所以條紋間距減小 (3)。三項都正確。',
    r'In an optically denser medium the speed decreases (1); the frequency is set by the source and is unchanged (2); $\lambda=\dfrac{v}{f}$ becomes shorter and $\Delta y\propto\lambda$, so the fringe separation decreases (3). All three are correct.'))

# M9 白光第 1 級光譜闊度
a, D = 0.25e-3, 1.2
dr, dv = 700e-9 * D / a, 400e-9 * D / a
Q.append(mc(2,
    r'白光（波長由 400 nm 至 700 nm）照射縫距 0.25 mm 的雙縫，屏幕與雙縫相距 1.2 m。在中央白色亮紋的一邊，第 1 級彩色條紋中紫色（400 nm）亮紋與紅色（700 nm）亮紋的中心相距多遠？',
    r'White light (wavelengths from 400 nm to 700 nm) falls on a double slit of slit separation 0.25 mm. The screen is 1.2 m from the slits. On one side of the white central fringe, how far apart are the centres of the violet (400 nm) and the red (700 nm) bright fringes in the first-order coloured fringe?',
    mm(dr - dv) + ' mm', [mm(dr) + ' mm', mm(dr + dv) + ' mm', mm(dv) + ' mm'], 'D',
    r'紅光：$\Delta y_r=\dfrac{(700\times10^{-9})(1.2)}{0.25\times10^{-3}}=%s$ mm；紫光：$\Delta y_v=%s$ mm。第 1 級亮紋分別在距中央 $\Delta y_r$ 及 $\Delta y_v$ 處，相距 $%s-%s=%s$ mm。A、C：只計算了一種顏色；B：把兩個距離相加。' % (mm(dr), mm(dv), mm(dr), mm(dv), mm(dr - dv)),
    r'Red: $\Delta y_r=\dfrac{(700\times10^{-9})(1.2)}{0.25\times10^{-3}}=%s$ mm; violet: $\Delta y_v=%s$ mm. The first-order fringes are at $\Delta y_r$ and $\Delta y_v$ from the centre, so they are $%s-%s=%s$ mm apart. A, C: only one colour calculated; B: the two distances added.' % (mm(dr), mm(dv), mm(dr), mm(dv), mm(dr - dv))))

# M10 兩邊第 2 條暗紋
tot = 12.6
dy = tot / 3
Q.append(mc(2,
    r'下圖顯示雙縫干涉實驗中屏幕上的條紋，O 是中央亮紋。X 和 Y 分別是 O 兩邊的第 2 條暗紋，圖中標示了 X 和 Y 之間的距離。條紋間距是多少？',
    r'The figure shows the fringes on the screen in a double-slit interference experiment. O is the central bright fringe. X and Y are the 2nd dark fringes on the two sides of O, and the distance between X and Y is marked. What is the fringe separation?',
    sf(dy, 2) + ' mm', [sf(tot / 4, 3) + ' mm', sf(tot / 2, 2) + ' mm', sf(tot / 5, 3) + ' mm'], 'A',
    r'第 2 條暗紋距 O $1.5\Delta y$，X 和 Y 相距 $2\times1.5\Delta y=3\Delta y$：$\Delta y=\dfrac{12.6}{3}=%s$ mm。B：當作 4 個間距；C：當作 2 個間距；D：當作 5 個間距。' % sf(dy, 2),
    r'The 2nd dark fringe is $1.5\Delta y$ from O, so XY $=2\times1.5\Delta y=3\Delta y$: $\Delta y=\dfrac{12.6}{3}=%s$ mm. B: taken as 4 spacings; C: taken as 2 spacings; D: taken as 5 spacings.' % sf(dy, 2),
    **figs(strip, 7, 1.0, dim=(1.5, 4.5, '12.6 mm'), labels={1.5: 'X', 3: 'O', 4.5: 'Y'})))

# M11 屏幕要移多遠
D0, dy0, dy1 = 1.20, 1.5, 2.0
D1 = D0 * dy1 / dy0
Q.append(mc(2,
    r'在楊氏雙縫實驗中，屏幕與雙縫相距 1.20 m，條紋間距為 1.5 mm。要令條紋間距變為 2.0 mm，屏幕應向遠離雙縫的方向移動多少？（其他條件不變）',
    r"In a Young's double-slit experiment, the screen is 1.20 m from the slits and the fringe separation is 1.5 mm. To make the fringe separation 2.0 mm, how far should the screen be moved away from the slits? (All other conditions unchanged.)",
    sf(D1 - D0, 2) + ' m', [sf(D1, 3) + ' m', sf((dy1 - dy0) / dy1 * D0, 2) + ' m', sf(D0 * (dy1 / dy0) ** 2 - D0, 2) + ' m'], 'B',
    r'$\Delta y\propto D$：$D^{\prime}=1.20\times\dfrac{2.0}{1.5}=%s$ m，屏幕要移動 $%s-1.20=%s$ m。A：答了新的距離而非移動的距離；C：比例錯誤（用了 $\dfrac{0.5}{2.0}\times1.20$）；D：誤以為 $D\propto\Delta y^2$（用了 $1.20\times\left(\dfrac{2.0}{1.5}\right)^2-1.20$）。' % (sf(D1, 3), sf(D1, 3), sf(D1 - D0, 2)),
    r'$\Delta y\propto D$: $D^{\prime}=1.20\times\dfrac{2.0}{1.5}=%s$ m, so the screen moves $%s-1.20=%s$ m. A: the new distance given instead of the distance moved; C: wrong ratio ($\dfrac{0.5}{2.0}\times1.20$ used); D: $D\propto\Delta y^2$ wrongly assumed ($1.20\times\left(\dfrac{2.0}{1.5}\right)^2-1.20$ used).' % (sf(D1, 3), sf(D1, 3), sf(D1 - D0, 2))))

# M12 最大縫距
lam, D, dymin = 532e-9, 1.5, 2.0e-3
amax = lam * D / dymin
Q.append(mc(2,
    r'一名學生用波長 532 nm 的激光做楊氏雙縫實驗，屏幕與雙縫相距 1.5 m。他希望條紋間距最少為 2.0 mm，以便量度。雙縫間距最大可以是多少？',
    r"A student performs a Young's double-slit experiment with a laser of wavelength 532 nm, with the screen 1.5 m from the slits. He wants the fringe separation to be at least 2.0 mm for easy measurement. What is the maximum slit separation?",
    mm(amax) + ' mm', [mm(amax * 10) + ' mm', mm(amax / 10) + ' mm', mm(amax * 2) + ' mm'], 'C',
    r'$a=\dfrac{\lambda D}{\Delta y}=\dfrac{(532\times10^{-9})(1.5)}{2.0\times10^{-3}}=%s$ m $=%s$ mm。$a$ 愈小 $\Delta y$ 愈大，所以這是 $a$ 的最大值。A、B：單位換算錯誤；D：誤把亮紋至相鄰暗紋的距離（1.0 mm）當作條紋間距。' % (sci(amax, 3), mm(amax)),
    r'$a=\dfrac{\lambda D}{\Delta y}=\dfrac{(532\times10^{-9})(1.5)}{2.0\times10^{-3}}=%s$ m $=%s$ mm. A smaller $a$ gives a larger $\Delta y$, so this is the maximum $a$. A, B: unit conversion errors; D: the bright-to-adjacent-dark distance (1.0 mm) taken as the fringe separation.' % (sci(amax, 3), mm(amax))))

# M13 換色後保持 Δy：新 D
D0 = 1.2
D1 = D0 * 660 / 440
Q.append(mc(2,
    r'一套楊氏雙縫裝置用波長 660 nm 的紅光，屏幕與雙縫相距 1.2 m。若改用波長 440 nm 的藍光，雙縫不變，要得到相同的條紋間距，屏幕與雙縫的距離應是多少？',
    r"A Young's double-slit set-up uses red light of wavelength 660 nm with the screen 1.2 m from the slits. If blue light of wavelength 440 nm is used with the same double slit, what should the slit-to-screen distance be to obtain the same fringe separation?",
    sf(D1, 2) + ' m', [sf(D0 * 440 / 660, 2) + ' m', sf(D0, 2) + ' m', sf(D0 * (660 / 440) ** 2, 2) + ' m'], 'D',
    r'$\lambda D$ 保持不變：$D^{\prime}=1.2\times\dfrac{660}{440}=%s$ m。波長較短，要把屏幕移遠才得到相同間距。A：比例倒轉；B：誤以為 $\Delta y$ 與波長無關；C：用了比例的平方。' % sf(D1, 2),
    r'$\lambda D$ must stay constant: $D^{\prime}=1.2\times\dfrac{660}{440}=%s$ m. A shorter wavelength needs a larger $D$ for the same spacing. A: ratio inverted; B: $\Delta y$ wrongly taken as independent of $\lambda$; C: the square of the ratio used.' % sf(D1, 2)))

# M14 圖樣 X、Y 比較 → λ
nx, ny, lx = 5, 6, 640
ly = lx * (nx - 1) / (ny - 1)
Q.append(mc(2,
    r'下圖中，圖樣 X 是用波長 640 nm 的光在一套雙縫裝置得到的條紋；只改變光源後，得到圖樣 Y。兩個圖樣按相同比例畫出，虛線之間的距離相同。圖樣 Y 所用光的波長是多少？',
    r'In the figure, pattern X shows the fringes obtained with light of wavelength 640 nm in a double-slit set-up. Only the light source is changed and pattern Y is obtained. The two patterns are drawn to the same scale, and the distance between the dashed lines is the same for both. What is the wavelength of the light used for pattern Y?',
    sf(ly, 3) + ' nm', [sf(lx * (ny - 1) / (nx - 1), 3) + ' nm', sf(lx * nx / ny, 3) + ' nm', sf(lx * ((nx - 1) / (ny - 1)) ** 2, 3) + ' nm'], 'A',
    r'同一段距離 $L$：X 有 4 個間距，Y 有 5 個間距。$\Delta y_Y=\dfrac{4}{5}\Delta y_X$，$\Delta y\propto\lambda$，所以 $\lambda_Y=640\times\dfrac{4}{5}=%s$ nm。B：比例倒轉；C：用了亮紋數目 $\dfrac{5}{6}$；D：用了比例的平方。' % sf(ly, 3),
    r'Over the same length $L$: X has 4 spacings and Y has 5. $\Delta y_Y=\dfrac{4}{5}\Delta y_X$ and $\Delta y\propto\lambda$, so $\lambda_Y=640\times\dfrac{4}{5}=%s$ nm. B: ratio inverted; C: numbers of fringes $\dfrac{5}{6}$ used; D: the square of the ratio used.' % sf(ly, 3),
    **figs(two, nx, ny, '$L$')))

# M15 圖樣變密：哪一項改變
Q.append(mc(2,
    r'下圖中，圖樣 X 是一個楊氏雙縫實驗原來的條紋。作出一項改變後，得到圖樣 Y（兩個圖樣按相同比例畫出）。這項改變可能是甚麼？',
    r"In the figure, pattern X shows the original fringes in a Young's double-slit experiment. After one change is made, pattern Y is obtained (both patterns drawn to the same scale). What could the change be?",
    ('改用縫距較大的雙縫', 'Using a double slit of larger slit separation'),
    [('把屏幕移離雙縫', 'Moving the screen away from the double slit'), ('改用縫距較小的雙縫', 'Using a double slit of smaller slit separation'), ('改用波長較長的光', 'Using light of a longer wavelength')], 'B',
    r'Y 的條紋較密，$\Delta y$ 較小。$\Delta y=\dfrac{\lambda D}{a}$，增大 $a$ 會令 $\Delta y$ 減小。A（$D$ 增大）、C（$a$ 減小）、D（$\lambda$ 增大）都令 $\Delta y$ 增大。',
    r'The fringes in Y are closer together, so $\Delta y$ is smaller. $\Delta y=\dfrac{\lambda D}{a}$, so increasing $a$ decreases $\Delta y$. A (larger $D$), C (smaller $a$) and D (longer $\lambda$) all increase $\Delta y$.',
    **figs(two, 4, 6, '$L$')))

# M16 a、D 同時改變
dy0 = 3.0
dy1 = dy0 * (2.0 / 1.5) * (0.30 / 0.45)
Q.append(mc(2,
    r'在楊氏雙縫實驗中，縫距 0.30 mm、屏幕與雙縫相距 1.5 m 時，條紋間距為 3.0 mm。若改用縫距 0.45 mm 的雙縫，並把屏幕移至與雙縫相距 2.0 m，波長不變，條紋間距變為多少？',
    r"In a Young's double-slit experiment, the fringe separation is 3.0 mm with a slit separation of 0.30 mm and the screen 1.5 m from the slits. If a double slit of slit separation 0.45 mm is used and the screen is moved to 2.0 m from the slits, with the wavelength unchanged, what will the fringe separation become?",
    sf(dy1, 3) + ' mm', [sf(dy0 * (2.0 / 1.5) * (0.45 / 0.30), 2) + ' mm', sf(dy1 * 1.5 / 2.0 * 1.5 / 2.0, 3) + ' mm', sf(dy0 * (1.5 / 2.0) * (0.45 / 0.30), 3) + ' mm'], 'C',
    r'$\Delta y\propto\dfrac{D}{a}$：$\Delta y^{\prime}=3.0\times\dfrac{2.0}{1.5}\times\dfrac{0.30}{0.45}=%s$ mm。A：$a$ 的比例倒轉；B：$D$ 的比例倒轉；D：兩個比例都倒轉。' % sf(dy1, 3),
    r'$\Delta y\propto\dfrac{D}{a}$: $\Delta y^{\prime}=3.0\times\dfrac{2.0}{1.5}\times\dfrac{0.30}{0.45}=%s$ mm. A: ratio of $a$ inverted; B: ratio of $D$ inverted; D: both ratios inverted.' % sf(dy1, 3)))
assert sf(dy1 * 1.5 / 2.0 * 1.5 / 2.0, 3) == sf(dy0 * (1.5 / 2.0) * (0.30 / 0.45), 3)

# M17 程差 → OP
lam, a, D, pd = 650e-9, 0.50e-3, 1.6, 1.95e-6
n = pd / lam
dy = lam * D / a
Q.append(mc(2,
    r'在楊氏雙縫實驗中，波長 650 nm 的光照射縫距 0.50 mm 的雙縫，屏幕與雙縫相距 1.6 m。O 是中央亮紋，屏幕上一點 P 與兩條縫的程差為 1.95 $\mu$m。O 和 P 相距多遠？',
    r"In a Young's double-slit experiment, light of wavelength 650 nm falls on a double slit of slit separation 0.50 mm, and the screen is 1.6 m from the slits. O is the central bright fringe. The path difference from the two slits to a point P on the screen is 1.95 $\mu$m. How far is P from O?",
    mm(n * dy) + ' mm', [mm(dy) + ' mm', mm(3.5 * dy) + ' mm', mm(2.5 * dy) + ' mm'], 'D',
    r'$\dfrac{1.95\times10^{-6}}{650\times10^{-9}}=%d$，P 是第 %d 條亮紋。$\Delta y=\dfrac{(650\times10^{-9})(1.6)}{0.50\times10^{-3}}=%s$ mm，OP $=3\Delta y=%s$ mm。A：只算了 $\Delta y$；B、C：誤以為 P 是暗紋（$3.5\Delta y$、$2.5\Delta y$）。' % (round(n), round(n), mm(dy), mm(n * dy)),
    r'$\dfrac{1.95\times10^{-6}}{650\times10^{-9}}=%d$, so P is the %drd bright fringe. $\Delta y=\dfrac{(650\times10^{-9})(1.6)}{0.50\times10^{-3}}=%s$ mm, so OP $=3\Delta y=%s$ mm. A: only $\Delta y$ found; B, C: P wrongly treated as a dark fringe ($3.5\Delta y$, $2.5\Delta y$).' % (round(n), round(n), mm(dy), mm(n * dy))))
assert abs(n - 3) < 1e-9

# M18 只有雙縫與屏幕之間注滿液體
dy0, nl = 3.0, 1.25
dy1 = dy0 / nl
Q.append(mc(2,
    r'在楊氏雙縫實驗中，激光與雙縫之間是空氣，條紋間距為 3.0 mm。現把雙縫與屏幕之間的空間注滿折射率為 1.25 的透明液體，如下圖所示（不按比例）。條紋間距變為多少？',
    r"In a Young's double-slit experiment, there is air between the laser and the double slit, and the fringe separation is 3.0 mm. The space between the double slit and the screen is now filled with a transparent liquid of refractive index 1.25, as shown in the figure (not to scale). What will the fringe separation become?",
    sf(dy1, 2) + ' mm', [sf(dy0 * nl, 3) + ' mm', sf(dy0, 2) + ' mm', sf(dy0 / nl ** 2, 3) + ' mm'], 'A',
    r'干涉在雙縫與屏幕之間發生，程差在液體中量度，所以要用液體中的波長 $\dfrac{\lambda}{n}$：$\Delta y^{\prime}=\dfrac{3.0}{1.25}=%s$ mm。B：誤以為波長變長；C：誤以為光源在空氣中所以不變；D：除了兩次 $n$。' % sf(dy1, 2),
    r'Interference takes place between the slits and the screen, where the path difference is in the liquid, so the wavelength in the liquid $\dfrac{\lambda}{n}$ applies: $\Delta y^{\prime}=\dfrac{3.0}{1.25}=%s$ mm. B: wavelength wrongly taken to increase; C: assumed unchanged because the source is in air; D: divided by $n$ twice.' % sf(dy1, 2),
    **figs(setup, medium='gap')))

# M19 比較兩支激光
d1, d2, l2 = 2.8, 2.4, 560
l1 = l2 * d1 / d2
Q.append(mc(2,
    r'一名學生用同一套雙縫裝置先後測試兩支激光。用波長 560 nm 的激光時，條紋間距為 2.4 mm；用另一支激光時，條紋間距為 2.8 mm。另一支激光的波長是多少？',
    r'A student tests two lasers with the same double-slit set-up. With a laser of wavelength 560 nm the fringe separation is 2.4 mm; with the other laser it is 2.8 mm. What is the wavelength of the other laser?',
    sf(l1, 3) + ' nm', [sf(l2 * d2 / d1, 3) + ' nm', sf(l2 + (d1 - d2) * 100, 3) + ' nm', sf(l2 * (d1 / d2) ** 2, 3) + ' nm'], 'B',
    r'$\Delta y\propto\lambda$：$\lambda=560\times\dfrac{2.8}{2.4}=%s$ nm。A：比例倒轉；C：誤以為間距每增加 0.1 mm 波長增加 10 nm（沒有用比例）；D：用了比例的平方。' % sf(l1, 3),
    r'$\Delta y\propto\lambda$: $\lambda=560\times\dfrac{2.8}{2.4}=%s$ nm. A: ratio inverted; C: an additive change was used instead of a ratio; D: the square of the ratio used.' % sf(l1, 3)))

# M20 白光：只見數條彩色條紋的原因
Q.append(mc(2,
    r'在楊氏雙縫實驗中以白光作光源，屏幕上只能看到中央白色亮紋兩旁的數條彩色條紋，再遠處便一片模糊。主要原因是甚麼？',
    r"When white light is used in a Young's double-slit experiment, only a few coloured fringes are seen on each side of the white central fringe; farther out the pattern becomes a uniform blur. What is the main reason?",
    ('不同顏色的條紋間距不同，離中央較遠處各色的亮紋與暗紋互相重疊', 'Different colours have different fringe separations, so far from the centre the bright and dark fringes of different colours overlap.'),
    [('白光不是相干光，不能產生干涉', 'White light is not coherent and cannot produce interference.'),
     ('離中央較遠處，程差太大，光波不能干涉', 'Far from the centre the path difference is too large for the waves to interfere.'),
     ('白光的強度太弱，遠處的條紋看不見', 'White light is too weak for the outer fringes to be seen.')], 'C',
    r'$\Delta y\propto\lambda$，各色條紋間距不同。中央各色亮紋重合；離中央愈遠，某色的亮紋落在另一色的暗紋上，互相重疊，形成模糊的白色。A：光經單縫後兩條縫是相干的，中央確有條紋；B：程差大不阻止干涉；D：與強度無關。',
    r'$\Delta y\propto\lambda$, so different colours have different spacings. At the centre all bright fringes coincide; farther out the bright fringes of one colour fall on dark fringes of another and the patterns overlap into a blur. A: after the single slit the two slits are coherent, as the central fringes show; B: a large path difference does not prevent interference; D: not related to intensity.'))

# M21 燈泡直接照射雙縫
Q.append(mc(2,
    r'一名學生把雙縫實驗中的激光換成一盞鎢絲燈泡，並把燈泡直接放在雙縫前面（中間沒有單縫）。屏幕上看不到干涉條紋。下列哪一項是最主要的原因？',
    r'A student replaces the laser in a double-slit experiment with a filament lamp placed directly in front of the double slit (without a single slit). No interference fringes are seen on the screen. Which of the following is the main reason?',
    ('燈絲不同部分發出的光到達兩條縫時沒有恆定的相位差', 'Light from different parts of the filament reaches the two slits without a constant phase difference.'),
    [('燈泡發出的光頻率太低', 'The frequency of the light from the lamp is too low.'),
     ('燈泡發出的光不能通過窄縫', 'Light from the lamp cannot pass through narrow slits.'),
     ('燈泡發出的光速率較慢', 'Light from the lamp travels more slowly.')], 'D',
    r'燈絲很闊，不同部分隨機發光，經兩條縫的光之間的相位差不斷改變，兩條縫不是相干波源，條紋互相抵銷。加一條單縫後，兩條縫的光來自同一點，便成為相干波源。',
    r'The filament is wide and different parts emit light randomly, so the phase difference between the light at the two slits keeps changing; the slits are not coherent sources and the patterns wash out. A single slit in front makes the light at both slits come from the same narrow source, so they become coherent.'))

# M22 雙縫移近屏幕
D0, dy0 = 2.0, 3.0
dy1 = dy0 * (D0 - 0.5) / D0
Q.append(mc(2,
    r'在楊氏雙縫實驗中，屏幕與雙縫相距 2.0 m，條紋間距為 3.0 mm。屏幕位置不變，把雙縫（連同激光）向屏幕移近 0.50 m。條紋間距變為多少？',
    r"In a Young's double-slit experiment, the screen is 2.0 m from the double slit and the fringe separation is 3.0 mm. Keeping the screen fixed, the double slit (together with the laser) is moved 0.50 m towards the screen. What will the fringe separation become?",
    sf(dy1, 3) + ' mm', [sf(dy0 * (D0 + 0.5) / D0, 3) + ' mm', sf(dy0, 2) + ' mm', sf(dy0 * D0 / (D0 - 0.5), 2) + ' mm'], 'A',
    r'$D^{\prime}=2.0-0.50=1.5$ m，$\Delta y\propto D$：$\Delta y^{\prime}=3.0\times\dfrac{1.5}{2.0}=%s$ mm。B：誤以為距離增至 2.5 m；C：誤以為只有移動屏幕才會改變；D：比例倒轉。' % sf(dy1, 3),
    r'$D^{\prime}=2.0-0.50=1.5$ m and $\Delta y\propto D$: $\Delta y^{\prime}=3.0\times\dfrac{1.5}{2.0}=%s$ mm. B: the distance wrongly taken as 2.5 m; C: assumed only moving the screen matters; D: ratio inverted.' % sf(dy1, 3)))

# M23 一段範圍內的亮紋數目
dy, half = 2.5, 10.0
nb = 2 * int(half // dy) + 1
Q.append(mc(2,
    r'在楊氏雙縫實驗中，條紋間距為 2.5 mm。O 是中央亮紋的中心。在屏幕上以 O 為中點、闊 2.0 cm 的範圍內（包括邊界），共有多少條亮紋的中心？',
    r"In a Young's double-slit experiment, the fringe separation is 2.5 mm. O is the centre of the central bright fringe. Within a 2.0 cm wide region of the screen centred at O (including the edges), how many bright-fringe centres are there?",
    '%d' % nb, ['8', '4', '17'], 'B',
    r'O 兩邊各 1.0 cm $=10$ mm，每邊有 $\dfrac{10}{2.5}=4$ 條亮紋，加上中央亮紋：$2\times4+1=%d$ 條。A：$\dfrac{20}{2.5}=8$，漏了中央亮紋；C：只計一邊；D：把 1.0 cm 當作每邊 20 mm。' % nb,
    r'Each side of O covers 1.0 cm $=10$ mm, containing $\dfrac{10}{2.5}=4$ bright fringes; adding the central fringe gives $2\times4+1=%d$. A: $\dfrac{20}{2.5}=8$, the central fringe missed; C: one side only; D: 20 mm taken on each side.' % nb))
assert nb == 9

# M24 換色後保持 Δy：新 a
a0 = 0.35
a1 = a0 * 525 / 700
Q.append(mc(2,
    r'一套楊氏雙縫裝置用波長 700 nm 的紅光及縫距 0.35 mm 的雙縫。若改用波長 525 nm 的綠光，屏幕位置不變，要得到相同的條紋間距，應改用縫距多少的雙縫？',
    r"A Young's double-slit set-up uses red light of wavelength 700 nm and a double slit of slit separation 0.35 mm. If green light of wavelength 525 nm is used with the screen position unchanged, what slit separation is needed to obtain the same fringe separation?",
    sf(a1, 3) + ' mm', [sf(a0 * 700 / 525, 3) + ' mm', sf(a0, 2) + ' mm', sf(a0 * (525 / 700) ** 2, 3) + ' mm'], 'C',
    r'$\dfrac{\lambda}{a}$ 保持不變：$a^{\prime}=0.35\times\dfrac{525}{700}=%s$ mm。綠光波長較短，要用較小的縫距。A：比例倒轉；B：誤以為不用改變；D：用了比例的平方。' % sf(a1, 3),
    r'$\dfrac{\lambda}{a}$ must stay constant: $a^{\prime}=0.35\times\dfrac{525}{700}=%s$ mm. Green light has a shorter wavelength, so a smaller slit separation is needed. A: ratio inverted; B: assumed no change needed; D: the square of the ratio used.' % sf(a1, 3)))

# M25 條紋圖 → D
tot, n, lam, a = 10.4e-3, 5, 650e-9, 0.30e-3
dy = tot / (n - 1)
D = dy * a / lam
Q.append(mc(2,
    r'波長 650 nm 的激光照射縫距 0.30 mm 的雙縫，屏幕上的條紋如下圖所示，圖中標示了最左和最右兩條亮紋中心的距離。屏幕與雙縫相距多遠？',
    r'Laser light of wavelength 650 nm falls on a double slit of slit separation 0.30 mm. The fringes on the screen are shown in the figure, with the distance between the centres of the leftmost and the rightmost bright fringes marked. How far is the screen from the double slit?',
    sf(D, 2) + ' m', [sf(tot / n * a / lam, 3) + ' m', sf(tot * a / lam, 3) + ' m', sf(dy * a / lam * 10, 2) + ' m'], 'D',
    r'5 條亮紋有 4 個間距：$\Delta y=\dfrac{10.4}{4}=2.6$ mm；$D=\dfrac{a\,\Delta y}{\lambda}=\dfrac{(0.30\times10^{-3})(2.6\times10^{-3})}{650\times10^{-9}}=%s$ m。A：除以 5；B：把 10.4 mm 當作條紋間距；C：單位換算錯誤。' % sf(D, 2),
    r'5 bright fringes give 4 spacings: $\Delta y=\dfrac{10.4}{4}=2.6$ mm; $D=\dfrac{a\,\Delta y}{\lambda}=\dfrac{(0.30\times10^{-3})(2.6\times10^{-3})}{650\times10^{-9}}=%s$ m. A: divided by 5; B: 10.4 mm taken as the fringe separation; C: unit conversion error.' % sf(D, 2),
    **figs(strip, n, 1.5, dim=(0, n - 1, '10.4 mm'))))
assert sf(D, 2) == '1.2'

# =====================================================================
# MC — 難
# =====================================================================
# H1 P（一邊第 3 條亮紋）至 Q（另一邊第 2 條暗紋）
tot = 13.5
k = 3 + 1.5
dy = tot / k
Q.append(mc(3,
    r'下圖顯示雙縫干涉實驗中屏幕上的條紋，O 是中央亮紋。P 是 O 左邊的第 3 條亮紋（中央亮紋不計算在內），Q 是 O 右邊的第 2 條暗紋。圖中標示了 P 和 Q 之間的距離。條紋間距是多少？',
    r'The figure shows the fringes on the screen in a double-slit interference experiment. O is the central bright fringe. P is the 3rd bright fringe to the left of O (not counting the central fringe) and Q is the 2nd dark fringe to the right of O. The distance between P and Q is marked. What is the fringe separation?',
    sf(dy, 2) + ' mm', [sf(tot / 5, 2) + ' mm', sf(tot / 4, 3) + ' mm', sf(tot / 3.5, 3) + ' mm'], 'A',
    r'OP $=3\Delta y$，OQ $=1.5\Delta y$，PQ $=4.5\Delta y$：$\Delta y=\dfrac{13.5}{4.5}=%s$ mm。B：當作 5 個間距；C：當作 4 個間距（把 Q 當作亮紋）；D：OQ 誤當作 $0.5\Delta y$。' % sf(dy, 2),
    r'OP $=3\Delta y$ and OQ $=1.5\Delta y$, so PQ $=4.5\Delta y$: $\Delta y=\dfrac{13.5}{4.5}=%s$ mm. B: taken as 5 spacings; C: taken as 4 spacings (Q treated as bright); D: OQ wrongly taken as $0.5\Delta y$.' % sf(dy, 2),
    **figs(strip, 9, 0.9, dim=(1, 5.5, '13.5 mm'), labels={1: 'P', 4: 'O', 5.5: 'Q'})))

# H2 換波長後 P 點的性質
pd = 3 * 600
m = pd / 400
Q.append(mc(3,
    r'在楊氏雙縫實驗中，用波長 600 nm 的光時，屏幕上的點 P 是中央亮紋一邊的第 3 條亮紋（中央亮紋不計算在內）。若改用波長 400 nm 的光，其他條件不變，P 點會是甚麼？',
    r"In a Young's double-slit experiment with light of wavelength 600 nm, point P on the screen is the 3rd bright fringe on one side of the central fringe (not counting the central fringe). If light of wavelength 400 nm is used with all other conditions unchanged, what will P be?",
    ('第 5 條暗紋', 'the 5th dark fringe'),
    [('第 4 條亮紋', 'the 4th bright fringe'), ('第 4 條暗紋', 'the 4th dark fringe'), ('第 2 條亮紋', 'the 2nd bright fringe')], 'B',
    r'P 的程差 $=3\times600=1800$ nm，與波長無關。$\dfrac{1800}{400}=4.5$，即 $(5-\frac{1}{2})\lambda$，所以 P 是第 5 條暗紋。A：把 4.5 捨入為 4；C：暗紋編號數錯（第 4 條暗紋程差為 $3.5\lambda$）；D：比例倒轉（$3\times\dfrac{400}{600}=2$）。',
    r'The path difference at P is $3\times600=1800$ nm, independent of the wavelength used. $\dfrac{1800}{400}=4.5$, i.e. $(5-\frac{1}{2})\lambda$, so P is the 5th dark fringe. A: 4.5 rounded to 4; C: dark fringes miscounted (the 4th dark fringe has $3.5\lambda$); D: ratio inverted ($3\times\dfrac{400}{600}=2$).'))
assert m == 4.5

# H3 白光：由單色光暗紋位置推出程差，再求哪些波長加強
lam0 = 520
pd = 2.5 * lam0          # 第 3 條暗紋：程差 2.5λ
good = [(k_, pd / k_) for k_ in range(1, 8) if 400 <= pd / k_ <= 700]
assert [k_ for k_, _ in good] == [2, 3] and pd / 1 > 700 and pd / 4 < 400
g2, g3 = sf(good[0][1], 3), sf(good[1][1], 3)
Q.append(mc(3,
    r'在楊氏雙縫實驗中，用波長 %d nm 的單色光時，屏幕上 X 點是中央亮紋一邊的第 3 條暗紋。現改用白光（波長由 400 nm 至 700 nm）作光源，其他條件不變。在 X 點，哪些波長的光發生相長干涉？' % lam0,
    r"In a Young's double-slit experiment using monochromatic light of wavelength %d nm, point X on the screen is the 3rd dark fringe on one side of the central bright fringe. The light source is now replaced by white light (wavelengths from 400 nm to 700 nm), with all other conditions unchanged. For which wavelengths does constructive interference occur at X?" % lam0,
    ('%s nm 和 %s nm' % (g3, g2), '%s nm and %s nm' % (g3, g2)),
    [('只有 %s nm' % g2, '%s nm only' % g2), ('%d nm 和 %s nm' % (lam0, g2), '%d nm and %s nm' % (lam0, g2)), ('只有 %d nm' % lam0, '%d nm only' % lam0)], 'C',
    r'第 3 條暗紋的程差 $=2.5\lambda=2.5\times%d=%s$ nm，與所用光無關。相長干涉：$%s=n\lambda$。$n=1$：%s nm（不可見）；$n=2$：%s nm；$n=3$：%s nm；$n=4$：%s nm（不可見）。所以是 %s nm 和 %s nm。B、D：%d nm 在 X 點是相消干涉，不是相長；A：漏了 $n=3$。' % (lam0, sf(pd, 4), sf(pd, 4), sf(pd, 4), g2, g3, sf(pd / 4, 3), g3, g2, lam0),
    r'The path difference at the 3rd dark fringe is $2.5\lambda=2.5\times%d=%s$ nm, independent of the light used. Constructive: $%s=n\lambda$. $n=1$: %s nm (not visible); $n=2$: %s nm; $n=3$: %s nm; $n=4$: %s nm (not visible). Hence %s nm and %s nm. B, D: %d nm gives destructive, not constructive, interference at X; A: $n=3$ missed.' % (lam0, sf(pd, 4), sf(pd, 4), sf(pd, 4), g2, g3, sf(pd / 4, 3), g3, g2, lam0)))

# H4 A 光亮紋與 B 光暗紋重合
l1, l2, a, D = 600e-9, 480e-9, 0.30e-3, 1.5
d1, d2 = l1 * D / a, l2 * D / a
y = None
for n_ in range(1, 10):
    mm_ = (n_ * l1 / l2) - 0.5
    if abs(mm_ - round(mm_)) < 1e-9:
        y = n_ * d1
        break
Q.append(mc(3,
    r'一束只含波長 600 nm 及 480 nm 兩種光的光照射縫距 0.30 mm 的雙縫，屏幕與雙縫相距 1.5 m。在中央亮紋的一邊，最靠近中央、600 nm 光的亮紋與 480 nm 光的暗紋重合的位置，與中央亮紋相距多遠？',
    r'A beam containing only two wavelengths, 600 nm and 480 nm, falls on a double slit of slit separation 0.30 mm. The screen is 1.5 m from the slits. On one side of the central fringe, how far from the central fringe is the nearest position where a bright fringe of the 600 nm light coincides with a dark fringe of the 480 nm light?',
    mm(y, 2) + ' mm', [mm(4 * d1, 3) + ' mm', mm(d1, 2) + ' mm', mm(0.5 * d2, 2) + ' mm'], 'D',
    r'$\Delta y_{600}=\dfrac{(600\times10^{-9})(1.5)}{0.30\times10^{-3}}=%s$ mm，$\Delta y_{480}=%s$ mm。600 nm 亮紋：$3.0n$；480 nm 暗紋：$2.4(m+\frac{1}{2})$。$n=2$：6.0 mm $=2.4\times2.5$，符合。A：是兩種光亮紋重合的位置（$4\times3.0=5\times2.4$）；B：只是 600 nm 的第 1 條亮紋；C：只是 480 nm 的第 1 條暗紋。' % (mm(d1, 2), mm(d2, 2)),
    r'$\Delta y_{600}=\dfrac{(600\times10^{-9})(1.5)}{0.30\times10^{-3}}=%s$ mm, $\Delta y_{480}=%s$ mm. 600 nm bright: $3.0n$; 480 nm dark: $2.4(m+\frac{1}{2})$. For $n=2$: 6.0 mm $=2.4\times2.5$, which fits. A: where the bright fringes of both coincide ($4\times3.0=5\times2.4$); B: only the 1st bright fringe of 600 nm; C: only the 1st dark fringe of 480 nm.' % (mm(d1, 2), mm(d2, 2))))
assert mm(y, 2) == '6.0'

# H5 百分比變化
fac = 0.9 * 1.25 / 1.5
Q.append(mc(3,
    r'在楊氏雙縫實驗中，光的波長減少 10\%，雙縫與屏幕的距離增加 25\%，縫距增加 50\%。條紋間距的百分比變化是多少？',
    r"In a Young's double-slit experiment, the wavelength is decreased by 10\%, the slit-to-screen distance is increased by 25\% and the slit separation is increased by 50\%. What is the percentage change in the fringe separation?",
    r'$-%s$\%%' % sf((1 - fac) * 100, 2), [r'$-35$\%', r'$+%s$\%%' % sf((0.9 * 1.25 * 1.5 - 1) * 100, 2), r'$+%s$\%%' % sf((0.9 * 1.25 - 1) * 100, 3)], 'A',
    r'$\dfrac{\Delta y^{\prime}}{\Delta y}=\dfrac{0.90\times1.25}{1.50}=%s$，即減少 %s\%%。B：把百分比直接加減（$-10+25-50$）；C：誤以為 $\Delta y\propto a$；D：漏了縫距的改變。' % (sf(fac, 2), sf((1 - fac) * 100, 2)),
    r'$\dfrac{\Delta y^{\prime}}{\Delta y}=\dfrac{0.90\times1.25}{1.50}=%s$, i.e. a decrease of %s\%%. B: percentages simply added ($-10+25-50$); C: $\Delta y\propto a$ wrongly assumed; D: the change in slit separation ignored.' % (sf(fac, 2), sf((1 - fac) * 100, 2))))
assert abs(fac - 0.75) < 1e-12

# H6 頻率 + 液體：由條紋反求折射率
f, a, D, tot, nsp = 5.0e14, 0.30e-3, 1.8, 12.0e-3, 5
lam = 3.0e8 / f
dya = lam * D / a
dyl = tot / nsp
nl = dya / dyl
assert abs(nl - 1.50) < 1e-9
w6, w4 = dya / (tot / 6), dya / (tot / 4)
Q.append(mc(3,
    r'頻率為 $5.0\times10^{14}$ Hz 的光照射縫距 0.30 mm 的雙縫，屏幕與雙縫相距 1.8 m。整套裝置浸在某種透明液體中，量得屏幕上 6 條相鄰亮紋中心之間的總距離為 12.0 mm。液體的折射率是多少？（空氣中光速 $=3.0\times10^{8}$ m s$^{-1}$）',
    r'Light of frequency $5.0\times10^{14}$ Hz falls on a double slit of slit separation 0.30 mm, and the screen is 1.8 m from the slits. The whole set-up is immersed in a transparent liquid, and the total distance between the centres of 6 adjacent bright fringes on the screen is measured to be 12.0 mm. What is the refractive index of the liquid? (Speed of light in air $=3.0\times10^{8}$ m s$^{-1}$)',
    sf(nl, 3), [sf(w4, 3), sf(w6, 3), sf(1 / nl, 2)], 'B',
    r'空氣中 $\lambda=\dfrac{3.0\times10^{8}}{5.0\times10^{14}}=6.0\times10^{-7}$ m，$\Delta y_{\text{空氣}}=\dfrac{(6.0\times10^{-7})(1.8)}{0.30\times10^{-3}}=%s$ mm。6 條亮紋之間有 5 個間距，液體中 $\Delta y=\dfrac{12.0}{5}=%s$ mm。$n=\dfrac{\Delta y_{\text{空氣}}}{\Delta y}=\dfrac{%s}{%s}=%s$。A：當成 4 個間距；C：當成 6 個間距；D：比例倒轉。' % (mm(dya, 2), mm(dyl, 2), mm(dya, 2), mm(dyl, 2), sf(nl, 3)),
    r'In air $\lambda=\dfrac{3.0\times10^{8}}{5.0\times10^{14}}=6.0\times10^{-7}$ m and $\Delta y_{\text{air}}=\dfrac{(6.0\times10^{-7})(1.8)}{0.30\times10^{-3}}=%s$ mm. There are 5 spacings between 6 bright fringes, so in the liquid $\Delta y=\dfrac{12.0}{5}=%s$ mm. $n=\dfrac{\Delta y_{\text{air}}}{\Delta y}=\dfrac{%s}{%s}=%s$. A: taken as 4 spacings; C: taken as 6 spacings; D: ratio inverted.' % (mm(dya, 2), mm(dyl, 2), mm(dya, 2), mm(dyl, 2), sf(nl, 3))))

# H7 判斷：哪些改變令 Δy 不變
Q.append(mc(3,
    r'在楊氏雙縫實驗中，下列哪些做法會令條紋間距保持不變？\\(1) 把縫距和雙縫與屏幕的距離都加倍。\\(2) 把整套裝置浸入折射率為 $n$ 的液體中，並把雙縫與屏幕的距離增至原來的 $n$ 倍。\\(3) 把光的波長減半，並把縫距減半，再把雙縫與屏幕的距離減半。',
    r"In a Young's double-slit experiment, which of the following would keep the fringe separation unchanged?\\(1) Doubling both the slit separation and the slit-to-screen distance.\\(2) Immersing the whole set-up in a liquid of refractive index $n$ and increasing the slit-to-screen distance to $n$ times the original.\\(3) Halving the wavelength, halving the slit separation and then halving the slit-to-screen distance.",
    st('12'), [st('1'), st('13'), st('123')], 'C',
    r'(1)：$\dfrac{\lambda(2D)}{2a}$，不變。(2)：$\dfrac{(\lambda/n)(nD)}{a}$，不變。(3)：$\dfrac{(\lambda/2)(D/2)}{a/2}=\dfrac{1}{2}\cdot\dfrac{\lambda D}{a}$，條紋間距減半，所以 (3) 錯。',
    r'(1): $\dfrac{\lambda(2D)}{2a}$, unchanged. (2): $\dfrac{(\lambda/n)(nD)}{a}$, unchanged. (3): $\dfrac{(\lambda/2)(D/2)}{a/2}=\dfrac{1}{2}\cdot\dfrac{\lambda D}{a}$, so the fringe separation is halved and (3) is wrong.'))

# H8 浸入液體後移動屏幕以回復 Δy
D0, nl = 1.50, 1.36
D1 = D0 * nl
Q.append(mc(3,
    r'一個楊氏雙縫實驗在空氣中進行，屏幕與雙縫相距 1.50 m。把整套裝置浸入折射率為 1.36 的液體後，要令條紋間距回復至在空氣中的數值，屏幕應怎樣移動？（雙縫不變）',
    r"A Young's double-slit experiment is carried out in air with the screen 1.50 m from the slits. After the whole set-up is immersed in a liquid of refractive index 1.36, how should the screen be moved so that the fringe separation returns to its value in air? (The double slit is unchanged.)",
    ('移離雙縫 %s m' % sf(D1 - D0, 2), 'Move it %s m away from the slits' % sf(D1 - D0, 2)),
    [('移近雙縫 %s m' % sf(D0 - D0 / nl, 2), 'Move it %s m towards the slits' % sf(D0 - D0 / nl, 2)),
     ('移離雙縫 %s m' % sf(D1, 3), 'Move it %s m away from the slits' % sf(D1, 3)),
     ('移離雙縫 %s m' % sf(D0 - D0 / nl, 2), 'Move it %s m away from the slits' % sf(D0 - D0 / nl, 2))], 'D',
    r'液體中 $\lambda^{\prime}=\dfrac{\lambda}{1.36}$，要 $\lambda^{\prime}D^{\prime}=\lambda D$：$D^{\prime}=1.36\times1.50=%s$ m，所以屏幕要移離雙縫 $%s-1.50=%s$ m。A：方向及計算都錯（用了 $\dfrac{1.50}{1.36}$）；B：答了新的距離；C：用錯比例 $1.50-\dfrac{1.50}{1.36}$。' % (sf(D1, 3), sf(D1, 3), sf(D1 - D0, 2)),
    r'In the liquid $\lambda^{\prime}=\dfrac{\lambda}{1.36}$; for $\lambda^{\prime}D^{\prime}=\lambda D$: $D^{\prime}=1.36\times1.50=%s$ m, so the screen moves $%s-1.50=%s$ m away. A: wrong direction and calculation ($\dfrac{1.50}{1.36}$ used); B: the new distance given; C: wrong ratio $1.50-\dfrac{1.50}{1.36}$.' % (sf(D1, 3), sf(D1, 3), sf(D1 - D0, 2))))

# H9 米尺讀數 → λ
pos = [1.2 + 0.6 * i for i in range(8)]
a, D = 0.20e-3, 1.8
dy = (pos[-1] - pos[0]) / 7 * 1e-2
lam = a * dy / D
Q.append(mc(3,
    r'在楊氏雙縫實驗中，縫距為 0.20 mm，屏幕與雙縫相距 1.8 m。一名學生把米尺放在屏幕上量度條紋，如下圖所示。光的波長是多少？',
    r"In a Young's double-slit experiment, the slit separation is 0.20 mm and the screen is 1.8 m from the slits. A student places a metre rule against the screen to measure the fringes, as shown in the figure. What is the wavelength of the light?",
    nm(lam) + ' nm', [nm(a * (pos[-1] - pos[0]) / 8 * 1e-2 / D) + ' nm', nm(a * pos[-1] / 7 * 1e-2 / D) + ' nm', nm(lam / 10) + ' nm'], 'A',
    r'8 條亮紋由 1.2 cm 至 5.4 cm，有 7 個間距：$\Delta y=\dfrac{5.4-1.2}{7}=0.60$ cm；$\lambda=\dfrac{a\,\Delta y}{D}=\dfrac{(0.20\times10^{-3})(6.0\times10^{-3})}{1.8}=%s$ m $=%s$ nm。B：除以 8；C：沒有減去起點讀數；D：把 0.60 cm 當作 0.60 mm。' % (sci(lam, 3), nm(lam)),
    r'8 bright fringes from 1.2 cm to 5.4 cm give 7 spacings: $\Delta y=\dfrac{5.4-1.2}{7}=0.60$ cm; $\lambda=\dfrac{a\,\Delta y}{D}=\dfrac{(0.20\times10^{-3})(6.0\times10^{-3})}{1.8}=%s$ m $=%s$ nm. B: divided by 8; C: starting reading not subtracted; D: 0.60 cm taken as 0.60 mm.' % (sci(lam, 3), nm(lam)),
    **figs(rstrip, pos, 1, 6, 1.35)))

# H10 浸入水中而 Δy 不變的方法
Q.append(mc(3,
    r'把一個楊氏雙縫實驗的整套裝置浸入水中（水的折射率 = 1.33）。下列哪一項改變可以令條紋間距與在空氣中時相同？',
    r"The whole set-up of a Young's double-slit experiment is immersed in water (refractive index of water = 1.33). Which of the following changes would make the fringe separation the same as in air?",
    ('改用縫距為原來 $\\dfrac{1}{1.33}$ 倍的雙縫', 'Using a double slit with $\\dfrac{1}{1.33}$ times the original slit separation'),
    [('把屏幕移近，令雙縫與屏幕的距離變為原來的 $\\dfrac{1}{1.33}$ 倍', 'Moving the screen closer so that the slit-to-screen distance becomes $\\dfrac{1}{1.33}$ times the original'),
     ('改用縫距為原來 1.33 倍的雙縫', 'Using a double slit with 1.33 times the original slit separation'),
     ('改用波長較短的光', 'Using light of a shorter wavelength')], 'B',
    r'水中 $\Delta y=\dfrac{(\lambda/1.33)D}{a}$。要回復原值，可把 $a$ 減至 $\dfrac{a}{1.33}$（或把 $D$ 增至 $1.33D$）。A：$D$ 減小令 $\Delta y$ 更小；C：$a$ 增大令 $\Delta y$ 更小；D：波長較短令 $\Delta y$ 更小。',
    r'In water $\Delta y=\dfrac{(\lambda/1.33)D}{a}$. To restore it, reduce $a$ to $\dfrac{a}{1.33}$ (or increase $D$ to $1.33D$). A: a smaller $D$ makes $\Delta y$ even smaller; C: a larger $a$ makes $\Delta y$ smaller; D: a shorter wavelength makes $\Delta y$ smaller.'))

# =====================================================================
# SQ — 易
# =====================================================================
lam, a, D = 405e-9, 0.27e-3, 2.0
dy = lam * D / a
dyr = 650e-9 * D / a
Q.append(sq(1,
    r'下圖顯示一個楊氏雙縫實驗的裝置（不按比例）。一支紫色激光照射雙縫，圖中標示了激光的波長、雙縫間距及雙縫與屏幕的距離。',
    r"The figure shows the set-up of a Young's double-slit experiment (not to scale). A violet laser illuminates the double slit. The wavelength of the laser light, the slit separation and the slit-to-screen distance are marked.",
    [P(1, 2, r'描述在屏幕上看到的圖樣。', r'Describe the pattern seen on the screen.',
       r'等距、亮暗相間的紫色條紋（中央是亮紋） \quad 1', r'Equally spaced, alternate bright and dark violet fringes (bright at the centre) \quad 1', '1'),
     P(2, 3, r'計算條紋間距，答案以 mm 表示。', r'Calculate the fringe separation in mm.',
       r'$\Delta y=\dfrac{\lambda D}{a}=\dfrac{(405\times10^{-9})(2.0)}{0.27\times10^{-3}}$ \quad 1M\\$=%s$ m $=%s$ mm \quad 1A' % (sci(dy, 2), mm(dy, 2)),
       r'$\Delta y=\dfrac{\lambda D}{a}=\dfrac{(405\times10^{-9})(2.0)}{0.27\times10^{-3}}$ \quad 1M\\$=%s$ m $=%s$ mm \quad 1A' % (sci(dy, 2), mm(dy, 2)), '1M+1A'),
     P(2, 3, r'把激光換成波長 650 nm 的紅色激光，其他不變。求新的條紋間距。', r'The laser is replaced by a red laser of wavelength 650 nm with everything else unchanged. Find the new fringe separation.',
       r'$\Delta y\propto\lambda$：$\Delta y^{\prime}=%s\times\dfrac{650}{405}$ \quad 1M\\$=%s$ mm \quad 1A' % (mm(dy, 2), mm(dyr)),
       r'$\Delta y\propto\lambda$: $\Delta y^{\prime}=%s\times\dfrac{650}{405}$ \quad 1M\\$=%s$ mm \quad 1A' % (mm(dy, 2), mm(dyr)), '1M+1A')],
    **figs(setup, lam='405 nm', a='0.27 mm', D='2.0 m')))
assert mm(dy, 2) == '3.0'

pos = [1.3 + 0.5 * i for i in range(7)]
a, D = 0.25e-3, 2.5
dy = 0.5e-2
lam = a * dy / D
Q.append(sq(1,
    r'在楊氏雙縫實驗中，縫距為 0.25 mm，屏幕與雙縫相距 2.5 m。一名學生把米尺放在屏幕上，量度屏幕上的條紋，如下圖所示。',
    r"In a Young's double-slit experiment, the slit separation is 0.25 mm and the screen is 2.5 m from the slits. A student places a metre rule against the screen to measure the fringes, as shown in the figure.",
    [P(2, 3, r'由圖求條紋間距。', r'Find the fringe separation from the figure.',
       r'第 1 條亮紋在 1.3 cm，第 7 條在 4.3 cm，有 6 個間距 \quad 1M\\$\Delta y=\dfrac{4.3-1.3}{6}=0.50$ cm $=5.0$ mm \quad 1A',
       r'The 1st bright fringe is at 1.3 cm and the 7th at 4.3 cm, giving 6 spacings \quad 1M\\$\Delta y=\dfrac{4.3-1.3}{6}=0.50$ cm $=5.0$ mm \quad 1A', '1M+1A'),
     P(2, 3, r'求光的波長。', r'Find the wavelength of the light.',
       r'$\lambda=\dfrac{a\,\Delta y}{D}=\dfrac{(0.25\times10^{-3})(5.0\times10^{-3})}{2.5}$ \quad 1M\\$=%s$ m（%s nm） \quad 1A' % (sci(lam, 2), nm(lam, 2)),
       r'$\lambda=\dfrac{a\,\Delta y}{D}=\dfrac{(0.25\times10^{-3})(5.0\times10^{-3})}{2.5}$ \quad 1M\\$=%s$ m (%s nm) \quad 1A' % (sci(lam, 2), nm(lam, 2)), '1M+1A'),
     P(1, 2, r'為甚麼學生量度多條亮紋的總距離，而不是只量度相鄰兩條亮紋的距離？', r'Why does the student measure across several bright fringes rather than between two adjacent ones only?',
       r'減少量度的百分比誤差（相鄰亮紋距離很小，難以準確量度） \quad 1', r'To reduce the percentage error of the measurement (the spacing between adjacent fringes is too small to measure accurately) \quad 1', '1')],
    **figs(rstrip, pos, 1, 5, 1.6)))

Q.append(sq(1,
    r'下圖顯示一個雙縫干涉實驗（不按比例）。鎢絲燈泡發出的白光先通過紅色濾光片及一條單縫，然後照射雙縫。',
    r'The figure shows a double-slit interference experiment (not to scale). White light from a filament lamp passes through a red filter and a single slit before reaching the double slit.',
    [P(2, 3, r'解釋單縫的作用。', r'Explain the purpose of the single slit.',
       r'單縫令光像從一個窄光源發出 \quad 1\\到達兩條縫的光來自同一波陣面，有恆定的相位差，所以兩條縫成為相干波源 \quad 1',
       r'The single slit makes the light come from a narrow source \quad 1\\Light reaching the two slits comes from the same wavefront with a constant phase difference, so the slits become coherent sources \quad 1', '1+1'),
     P(1, 2, r'描述屏幕上看到的圖樣。', r'Describe the pattern seen on the screen.',
       r'等距、亮暗相間的紅色條紋 \quad 1', r'Equally spaced, alternate bright and dark red fringes \quad 1', '1'),
     P(2, 3, r'把紅色濾光片換成綠色濾光片。條紋間距會怎樣改變？解釋你的答案。', r'The red filter is replaced by a green filter. How does the fringe separation change? Explain your answer.',
       r'條紋間距減小 \quad 1\\綠光波長比紅光短，而 $\Delta y=\dfrac{\lambda D}{a}\propto\lambda$ \quad 1',
       r'The fringe separation decreases \quad 1\\Green light has a shorter wavelength than red light and $\Delta y=\dfrac{\lambda D}{a}\propto\lambda$ \quad 1', '1+1'),
     P(1, 2, r'把濾光片移走。中央亮紋是甚麼顏色？', r'The filter is removed. What is the colour of the central bright fringe?',
       r'白色 \quad 1', r'White \quad 1', '1')],
    **figs(setup, src='white', filt='rfilter')))

tot, n, a, D = 27.0e-3, 10, 0.24e-3, 1.3
dy = tot / (n - 1)
lam = a * dy / D
Q.append(sq(1,
    r'在楊氏雙縫實驗中，單色光照射縫距 0.24 mm 的雙縫，屏幕與雙縫相距 1.3 m。下圖顯示屏幕上的條紋，圖中標示了最左和最右兩條亮紋中心的距離。',
    r"In a Young's double-slit experiment, monochromatic light falls on a double slit of slit separation 0.24 mm, and the screen is 1.3 m from the slits. The figure shows the fringes on the screen, with the distance between the centres of the leftmost and the rightmost bright fringes marked.",
    [P(1, 2, r'求條紋間距。', r'Find the fringe separation.',
       r'10 條亮紋有 9 個間距：$\Delta y=\dfrac{27.0}{9}=%s$ mm \quad 1A' % mm(dy, 2), r'10 bright fringes give 9 spacings: $\Delta y=\dfrac{27.0}{9}=%s$ mm \quad 1A' % mm(dy, 2), '1A'),
     P(2, 3, r'求光的波長。', r'Find the wavelength of the light.',
       r'$\lambda=\dfrac{a\,\Delta y}{D}=\dfrac{(0.24\times10^{-3})(3.0\times10^{-3})}{1.3}$ \quad 1M\\$=%s$ m（%s nm） \quad 1A' % (sci(lam, 3), nm(lam)),
       r'$\lambda=\dfrac{a\,\Delta y}{D}=\dfrac{(0.24\times10^{-3})(3.0\times10^{-3})}{1.3}$ \quad 1M\\$=%s$ m (%s nm) \quad 1A' % (sci(lam, 3), nm(lam)), '1M+1A'),
     P(1, 2, r'若把屏幕移至與雙縫相距 2.6 m，條紋間距變為多少？', r'If the screen is moved to 2.6 m from the slits, what will the fringe separation be?',
       r'$D$ 加倍，$\Delta y$ 加倍：%s mm \quad 1A' % mm(2 * dy, 2), r'$D$ is doubled, so $\Delta y$ is doubled: %s mm \quad 1A' % mm(2 * dy, 2), '1A')],
    **figs(strip, n, 0.72, dim=(0, n - 1, '27.0 mm'))))

dy0, nw = 2.4, 1.33
Q.append(sq(1,
    r'下圖中，一個楊氏雙縫實驗的整套裝置浸在水中（水的折射率 = 1.33）。在空氣中進行時，條紋間距為 2.4 mm。',
    r"In the figure, the whole set-up of a Young's double-slit experiment is immersed in water (refractive index of water = 1.33). When it was carried out in air, the fringe separation was 2.4 mm.",
    [P(3, 3, r'與在空氣中比較，光在水中的 (i) 頻率、(ii) 速率、(iii) 波長，各有甚麼改變（增大、減小或不變）？', r'Compared with in air, how do (i) the frequency, (ii) the speed and (iii) the wavelength of the light in water change (increase, decrease or unchanged)?',
       r'(i) 不變 \quad 1\\(ii) 減小 \quad 1\\(iii) 減小 \quad 1', r'(i) unchanged \quad 1\\(ii) decreases \quad 1\\(iii) decreases \quad 1', '1+1+1'),
     P(2, 3, r'求水中的條紋間距。', r'Find the fringe separation in water.',
       r'$\Delta y_w=\dfrac{\Delta y}{n}=\dfrac{2.4}{1.33}$ \quad 1M\\$=%s$ mm \quad 1A' % sf(dy0 / nw, 2),
       r'$\Delta y_w=\dfrac{\Delta y}{n}=\dfrac{2.4}{1.33}$ \quad 1M\\$=%s$ mm \quad 1A' % sf(dy0 / nw, 2), '1M+1A')],
    **figs(setup, medium='water')))

a, D = 0.30e-3, 1.2
lr, lg, lb = 680e-9, 530e-9, 450e-9
Q.append(sq(1,
    r'一名學生用同一套楊氏雙縫裝置（縫距 0.30 mm，屏幕與雙縫相距 1.2 m），先後使用三種顏色的激光。各激光的波長如下表所示。',
    r"A student uses the same Young's double-slit set-up (slit separation 0.30 mm, screen 1.2 m from the slits) with lasers of three colours in turn. Their wavelengths are shown in the table.",
    [P(2, 3, r'求用紅色激光時的條紋間距。', r'Find the fringe separation with the red laser.',
       r'$\Delta y=\dfrac{(680\times10^{-9})(1.2)}{0.30\times10^{-3}}$ \quad 1M\\$=%s$ mm \quad 1A' % mm(lr * D / a),
       r'$\Delta y=\dfrac{(680\times10^{-9})(1.2)}{0.30\times10^{-3}}$ \quad 1M\\$=%s$ mm \quad 1A' % mm(lr * D / a), '1M+1A'),
     P(2, 2, r'哪一種激光的條紋間距最小？解釋你的答案。', r'Which laser gives the smallest fringe separation? Explain your answer.',
       r'藍色激光 \quad 1\\藍光波長最短，$\Delta y\propto\lambda$ \quad 1', r'The blue laser \quad 1\\Blue light has the shortest wavelength and $\Delta y\propto\lambda$ \quad 1', '1+1'),
     P(1, 2, r'求用藍色激光時的條紋間距。', r'Find the fringe separation with the blue laser.',
       r'$\Delta y=\dfrac{(450\times10^{-9})(1.2)}{0.30\times10^{-3}}=%s$ mm \quad 1A' % mm(lb * D / a, 2),
       r'$\Delta y=\dfrac{(450\times10^{-9})(1.2)}{0.30\times10^{-3}}=%s$ mm \quad 1A' % mm(lb * D / a, 2), '1A')],
    fig_zh=table([('激光顏色', ['紅', '綠', '藍']), ('波長 / nm', ['680', '530', '450'])]),
    fig_en=table([('colour of laser', ['red', 'green', 'blue']), ('wavelength / nm', ['680', '530', '450'])])))

lam, a, D = 600e-9, 0.40e-3, 1.6
dy = lam * D / a
Q.append(sq(1,
    r'下圖顯示一個楊氏雙縫實驗（不按比例）。O 是屏幕上的中央亮紋，P 是 O 上方的第 1 條暗紋。光的波長為 600 nm，雙縫間距為 0.40 mm，雙縫與屏幕相距 1.6 m。',
    r"The figure shows a Young's double-slit experiment (not to scale). O is the central bright fringe on the screen and P is the 1st dark fringe above O. The wavelength of the light is 600 nm, the slit separation is 0.40 mm and the slit-to-screen distance is 1.6 m.",
    [P(1, 2, r'以 $\lambda$ 表示從兩條縫到 P 的程差。', r'Express the path difference from the two slits to P in terms of $\lambda$.',
       r'$0.5\lambda$ \quad 1', r'$0.5\lambda$ \quad 1', '1'),
     P(2, 3, r'解釋為何 P 是暗紋。', r'Explain why P is a dark fringe.',
       r'兩列光波到達 P 時相差半個波長，反相 \quad 1\\發生相消干涉 \quad 1', r'The two waves arrive at P half a wavelength apart, i.e. in antiphase \quad 1\\Destructive interference occurs \quad 1', '1+1'),
     P(2, 3, r'求 O 和 P 之間的距離。', r'Find the distance between O and P.',
       r'$\Delta y=\dfrac{(600\times10^{-9})(1.6)}{0.40\times10^{-3}}=%s$ mm \quad 1M\\OP $=0.5\Delta y=%s$ mm \quad 1A' % (mm(dy, 2), mm(0.5 * dy, 2)),
       r'$\Delta y=\dfrac{(600\times10^{-9})(1.6)}{0.40\times10^{-3}}=%s$ mm \quad 1M\\OP $=0.5\Delta y=%s$ mm \quad 1A' % (mm(dy, 2), mm(0.5 * dy, 2)), '1M+1A')],
    **figs(setup, O=True, P=('P', 0.6))))

lam, D, dy = 635e-9, 1.5, 3.8e-3
a = lam * D / dy
Q.append(sq(1,
    r'一名學生用一支紅色激光筆（波長 635 nm）做楊氏雙縫實驗，屏幕與雙縫相距 1.5 m，量得條紋間距為 3.8 mm。',
    r"A student performs a Young's double-slit experiment with a red laser pointer (wavelength 635 nm). The screen is 1.5 m from the slits and the fringe separation is found to be 3.8 mm.",
    [P(2, 3, r'寫出兩個用激光作光源的好處。', r'State two advantages of using a laser as the light source.',
       r'單色光（只有一個波長） \quad 1\\光束強，且同一光束照射兩條縫時已是相干光，不用單縫 \quad 1',
       r'It is monochromatic (single wavelength) \quad 1\\It is bright, and the beam reaching the two slits is already coherent, so no single slit is needed \quad 1', '1+1'),
     P(1, 2, r'寫出一項使用激光時的安全措施。', r'State one safety precaution when using a laser.',
       r'不可直視激光或其反射光（不可把激光射向別人眼睛） \quad 1', r"Never look directly into the laser beam or its reflection (never point it at anyone's eyes) \quad 1", '1'),
     P(2, 3, r'求雙縫間距。', r'Find the slit separation.',
       r'$a=\dfrac{\lambda D}{\Delta y}=\dfrac{(635\times10^{-9})(1.5)}{3.8\times10^{-3}}$ \quad 1M\\$=%s$ m（%s mm） \quad 1A' % (sci(a, 3), mm(a)),
       r'$a=\dfrac{\lambda D}{\Delta y}=\dfrac{(635\times10^{-9})(1.5)}{3.8\times10^{-3}}$ \quad 1M\\$=%s$ m (%s mm) \quad 1A' % (sci(a, 3), mm(a)), '1M+1A')]))

dy0 = 4.0
dy1 = dy0 * 0.20 / 0.50
Q.append(sq(1,
    r'在楊氏雙縫實驗中，用縫距 0.20 mm 的雙縫時，條紋間距為 4.0 mm。學生之後改用縫距 0.50 mm 的雙縫，光源及屏幕位置不變。',
    r"In a Young's double-slit experiment, the fringe separation is 4.0 mm with a double slit of slit separation 0.20 mm. The student then uses a double slit of slit separation 0.50 mm, with the light source and the screen position unchanged.",
    [P(1, 2, r'預測條紋間距會增大還是減小。', r'Predict whether the fringe separation will increase or decrease.',
       r'減小 \quad 1', r'It decreases \quad 1', '1'),
     P(2, 3, r'求新的條紋間距。', r'Find the new fringe separation.',
       r'$\Delta y\propto\dfrac{1}{a}$：$\Delta y^{\prime}=4.0\times\dfrac{0.20}{0.50}$ \quad 1M\\$=%s$ mm \quad 1A' % sf(dy1, 2),
       r'$\Delta y\propto\dfrac{1}{a}$: $\Delta y^{\prime}=4.0\times\dfrac{0.20}{0.50}$ \quad 1M\\$=%s$ mm \quad 1A' % sf(dy1, 2), '1M+1A'),
     P(1, 2, r'用新的雙縫時，準確量度條紋間距會較容易還是較困難？簡單解釋。', r'With the new double slit, is it easier or harder to measure the fringe separation accurately? Explain briefly.',
       r'較困難，因為條紋較密，量度的百分比誤差較大 \quad 1', r'Harder, because the fringes are closer together and the percentage error in measurement is larger \quad 1', '1')]))

# =====================================================================
# SQ — 中
# =====================================================================
lam, a = 650e-9, 0.30e-3
k = lam / a * 1e3   # mm per m
Ds = [0.8, 1.2, 1.6, 2.0, 2.4]
noise = [0.03, -0.04, 0.02, -0.02, 0.03]
pts = [(d, round(k * d + e, 2)) for d, e in zip(Ds, noise)]
slope_read = 5.2 / 2.4
lam_g = slope_read * 1e-3 * a
Q.append(sq(2,
    r'一名學生用縫距 0.30 mm 的雙縫做楊氏雙縫實驗。他改變雙縫與屏幕的距離 $D$，每次量度條紋間距 $\Delta y$，並畫出下圖的最佳擬合直線。',
    r"A student performs a Young's double-slit experiment using a double slit of slit separation 0.30 mm. He varies the slit-to-screen distance $D$, measures the fringe separation $\Delta y$ each time and draws the best-fit line shown in the graph.",
    [P(2, 3, r'描述他如何準確量度每一個 $\Delta y$。', r'Describe how he can measure each $\Delta y$ accurately.',
       r'用米尺（或游標卡尺）量度多條（例如 10 條）亮紋中心之間的總距離 \quad 1\\把總距離除以間距數目（亮紋數目減 1） \quad 1',
       r'Measure the total distance across many (e.g. 10) bright-fringe centres with a metre rule (or vernier caliper) \quad 1\\Divide the total distance by the number of spacings (number of fringes minus 1) \quad 1', '1+1'),
     P(2, 3, r'求圖線的斜率。', r'Find the slope of the line.',
       r'用圖線上相距較遠的兩點，例如 (0, 0) 及 (2.4, 5.2) \quad 1M\\斜率 $=\dfrac{5.2\text{ mm}}{2.4\text{ m}}=%s\times10^{-3}$（接受 $2.1\times10^{-3}$ 至 $2.2\times10^{-3}$） \quad 1A' % sf(slope_read, 3),
       r'Use two widely separated points on the line, e.g. (0, 0) and (2.4, 5.2) \quad 1M\\Slope $=\dfrac{5.2\text{ mm}}{2.4\text{ m}}=%s\times10^{-3}$ (accept $2.1\times10^{-3}$ to $2.2\times10^{-3}$) \quad 1A' % sf(slope_read, 3), '1M+1A'),
     P(2, 3, r'由此求光的波長。', r'Hence find the wavelength of the light.',
       r'斜率 $=\dfrac{\lambda}{a}$，$\lambda=(%s\times10^{-3})(0.30\times10^{-3})$ \quad 1M\\$=%s$ m（約 %s nm） \quad 1A' % (sf(slope_read, 3), sci(lam_g, 3), nm(lam_g, 2)),
       r'Slope $=\dfrac{\lambda}{a}$, $\lambda=(%s\times10^{-3})(0.30\times10^{-3})$ \quad 1M\\$=%s$ m (about %s nm) \quad 1A' % (sf(slope_read, 3), sci(lam_g, 3), nm(lam_g, 2)), '1M+1A'),
     P(1, 2, r'為何圖線通過原點？', r'Why does the line pass through the origin?',
       r'$\Delta y=\dfrac{\lambda}{a}D$，$\Delta y\propto D$ \quad 1', r'$\Delta y=\dfrac{\lambda}{a}D$, so $\Delta y\propto D$ \quad 1', '1')],
    fig=graph(pts, 2.5, 6.0, 10, 12, r'$D$ / m', r'$\Delta y$ / mm', line=slope_read, yt=2)))

Lx, nx, ny, lx, a = 18.0e-3, 7, 9, 680e-9, 0.30e-3
dyx = Lx / (nx - 1)
dyy = Lx / (ny - 1)
ly = lx * dyy / dyx
D = dyx * a / lx
Q.append(sq(2,
    r'下圖中，圖樣 X 是用波長 680 nm 的激光在一套楊氏雙縫裝置（縫距 0.30 mm）得到的條紋。只把激光換成另一支激光後，得到圖樣 Y。兩個圖樣按相同比例畫出，虛線之間的距離 $L=18.0$ mm。',
    r"In the figure, pattern X shows the fringes obtained with a laser of wavelength 680 nm in a Young's double-slit set-up (slit separation 0.30 mm). Only the laser is replaced and pattern Y is obtained. Both patterns are drawn to the same scale, and the distance between the dashed lines is $L=18.0$ mm.",
    [P(2, 2, r'求圖樣 X 和圖樣 Y 的條紋間距。', r'Find the fringe separations of patterns X and Y.',
       r'X：$\dfrac{18.0}{6}=%s$ mm \quad 1A\\Y：$\dfrac{18.0}{8}=%s$ mm \quad 1A' % (mm(dyx, 2), mm(dyy, 3)),
       r'X: $\dfrac{18.0}{6}=%s$ mm \quad 1A\\Y: $\dfrac{18.0}{8}=%s$ mm \quad 1A' % (mm(dyx, 2), mm(dyy, 3)), '1A+1A'),
     P(2, 3, r'求第二支激光的波長。', r'Find the wavelength of the second laser.',
       r'$\Delta y\propto\lambda$：$\lambda_Y=680\times\dfrac{%s}{%s}$ \quad 1M\\$=%s$ nm \quad 1A' % (mm(dyy, 3), mm(dyx, 2), sf(ly * 1e9, 3)),
       r'$\Delta y\propto\lambda$: $\lambda_Y=680\times\dfrac{%s}{%s}$ \quad 1M\\$=%s$ nm \quad 1A' % (mm(dyy, 3), mm(dyx, 2), sf(ly * 1e9, 3)), '1M+1A'),
     P(2, 3, r'求雙縫與屏幕的距離。', r'Find the distance between the double slit and the screen.',
       r'$D=\dfrac{a\,\Delta y}{\lambda}=\dfrac{(0.30\times10^{-3})(3.0\times10^{-3})}{680\times10^{-9}}$ \quad 1M\\$=%s$ m \quad 1A' % sf(D, 3),
       r'$D=\dfrac{a\,\Delta y}{\lambda}=\dfrac{(0.30\times10^{-3})(3.0\times10^{-3})}{680\times10^{-9}}$ \quad 1M\\$=%s$ m \quad 1A' % sf(D, 3), '1M+1A')],
    **figs(two, nx, ny, '$L$')))

da, dl, la = 3.20, 2.40, 640
nl = da / dl
Q.append(sq(2,
    r'一個用波長 640 nm（在空氣中）紅色激光的楊氏雙縫實驗，在空氣中的條紋間距為 3.20 mm。把整套裝置浸入某透明液體中（如下圖，不按比例），條紋間距變為 2.40 mm。',
    r"A Young's double-slit experiment using a red laser of wavelength 640 nm (in air) gives a fringe separation of 3.20 mm in air. The whole set-up is then immersed in a transparent liquid (see figure, not to scale), and the fringe separation becomes 2.40 mm.",
    [P(2, 3, r'求液體的折射率。', r'Find the refractive index of the liquid.',
       r'$\Delta y\propto\lambda$，$n=\dfrac{\lambda}{\lambda_l}=\dfrac{3.20}{2.40}$ \quad 1M\\$=%s$ \quad 1A' % sf(nl, 3),
       r'$\Delta y\propto\lambda$, $n=\dfrac{\lambda}{\lambda_l}=\dfrac{3.20}{2.40}$ \quad 1M\\$=%s$ \quad 1A' % sf(nl, 3), '1M+1A'),
     P(1, 2, r'求光在液體中的波長。', r'Find the wavelength of the light in the liquid.',
       r'$\lambda_l=\dfrac{640}{%s}=%s$ nm \quad 1A' % (sf(nl, 3), sf(la / nl, 3)), r'$\lambda_l=\dfrac{640}{%s}=%s$ nm \quad 1A' % (sf(nl, 3), sf(la / nl, 3)), '1A'),
     P(2, 3, r'在液體中，條紋仍然是紅色的。解釋原因。', r'In the liquid the fringes are still red. Explain why.',
       r'光的顏色由頻率決定 \quad 1\\光進入液體時頻率不變（只有速率和波長改變） \quad 1',
       r'The colour of light is determined by its frequency \quad 1\\The frequency is unchanged when light enters the liquid (only the speed and wavelength change) \quad 1', '1+1')],
    **figs(setup, medium='liquid')))

a, D = 0.20e-3, 1.6
yv = lambda m_, l: m_ * l * D / a
Q.append(sq(2,
    r'白光（波長由 400 nm 至 700 nm）照射縫距 0.20 mm 的雙縫，屏幕與雙縫相距 1.6 m。屏幕中央是白色亮紋，兩旁是彩色條紋。',
    r'White light (wavelengths from 400 nm to 700 nm) falls on a double slit of slit separation 0.20 mm, and the screen is 1.6 m from the slits. A white central fringe is seen with coloured fringes on both sides.',
    [P(2, 3, r'求第 1 級紫光（400 nm）亮紋及第 1 級紅光（700 nm）亮紋與中央亮紋的距離。', r'Find the distances of the first-order violet (400 nm) and red (700 nm) bright fringes from the central fringe.',
       r'紫：$\dfrac{(400\times10^{-9})(1.6)}{0.20\times10^{-3}}=%s$ mm \quad 1A\\紅：$\dfrac{(700\times10^{-9})(1.6)}{0.20\times10^{-3}}=%s$ mm \quad 1A' % (mm(yv(1, 400e-9), 2), mm(yv(1, 700e-9), 2)),
       r'Violet: $\dfrac{(400\times10^{-9})(1.6)}{0.20\times10^{-3}}=%s$ mm \quad 1A\\Red: $\dfrac{(700\times10^{-9})(1.6)}{0.20\times10^{-3}}=%s$ mm \quad 1A' % (mm(yv(1, 400e-9), 2), mm(yv(1, 700e-9), 2)), '1A+1A'),
     P(2, 3, r'證明第 2 級紅光亮紋比第 3 級紫光亮紋離中央更遠，即第 2 級和第 3 級彩色條紋互相重疊。', r'Show that the second-order red bright fringe is farther from the centre than the third-order violet bright fringe, i.e. the second- and third-order coloured fringes overlap.',
       r'第 2 級紅：$2\times%s=%s$ mm \quad 1M\\第 3 級紫：$3\times%s=%s$ mm，$%s>%s$，所以重疊 \quad 1A' % (mm(yv(1, 700e-9), 2), mm(yv(2, 700e-9), 3), mm(yv(1, 400e-9), 2), mm(yv(3, 400e-9), 2), mm(yv(2, 700e-9), 3), mm(yv(3, 400e-9), 2)),
       r'2nd-order red: $2\times%s=%s$ mm \quad 1M\\3rd-order violet: $3\times%s=%s$ mm; $%s>%s$, so they overlap \quad 1A' % (mm(yv(1, 700e-9), 2), mm(yv(2, 700e-9), 3), mm(yv(1, 400e-9), 2), mm(yv(3, 400e-9), 2), mm(yv(2, 700e-9), 3), mm(yv(3, 400e-9), 2)), '1M+1A'),
     P(1, 2, r'由此解釋為何離中央較遠處看不到清晰的條紋。', r'Hence explain why no clear fringes are seen far from the centre.',
       r'不同級別、不同顏色的亮紋與暗紋互相重疊，混合成近乎均勻的白光 \quad 1', r'Bright and dark fringes of different orders and colours overlap and mix into nearly uniform white light \quad 1', '1')]))
assert yv(2, 700e-9) > yv(3, 400e-9)

lam, a, D, tot = 600e-9, 0.35e-3, 1.75, 19.5e-3
k = 2.5 + 4
dy = tot / k
assert abs(dy - lam * D / a) < 1e-12
Q.append(sq(2,
    r'下圖顯示雙縫干涉實驗中屏幕上的條紋，O 是中央亮紋。X 是 O 左邊的第 3 條暗紋，Y 是 O 右邊的第 4 條亮紋（中央亮紋不計算在內）。圖中標示了 X 和 Y 之間的距離。雙縫間距為 0.35 mm，雙縫與屏幕相距 1.75 m。',
    r'The figure shows the fringes on the screen in a double-slit interference experiment. O is the central bright fringe. X is the 3rd dark fringe to the left of O and Y is the 4th bright fringe to the right of O (not counting the central fringe). The distance between X and Y is marked. The slit separation is 0.35 mm and the slit-to-screen distance is 1.75 m.',
    [P(1, 2, r'X 和 Y 之間相當於多少個條紋間距？', r'How many fringe separations are there between X and Y?',
       r'OX $=2.5\Delta y$，OY $=4\Delta y$，共 $6.5\Delta y$ \quad 1A', r'OX $=2.5\Delta y$ and OY $=4\Delta y$, total $6.5\Delta y$ \quad 1A', '1A'),
     P(1, 2, r'求條紋間距。', r'Find the fringe separation.',
       r'$\Delta y=\dfrac{19.5}{6.5}=%s$ mm \quad 1A' % mm(dy, 2), r'$\Delta y=\dfrac{19.5}{6.5}=%s$ mm \quad 1A' % mm(dy, 2), '1A'),
     P(2, 3, r'求光的波長。', r'Find the wavelength of the light.',
       r'$\lambda=\dfrac{a\,\Delta y}{D}=\dfrac{(0.35\times10^{-3})(3.0\times10^{-3})}{1.75}$ \quad 1M\\$=%s$ m（%s nm） \quad 1A' % (sci(lam, 2), nm(lam, 2)),
       r'$\lambda=\dfrac{a\,\Delta y}{D}=\dfrac{(0.35\times10^{-3})(3.0\times10^{-3})}{1.75}$ \quad 1M\\$=%s$ m (%s nm) \quad 1A' % (sci(lam, 2), nm(lam, 2)), '1M+1A')],
    **figs(strip, 10, 0.8, dim=(2.5, 9, '19.5 mm'), labels={2.5: 'X', 5: 'O', 9: 'Y'})))

tot, n, a, Dw, Dl = 25.2e-3, 8, 0.30e-3, 2.10, 0.30
dy = tot / (n - 1)
Dc = Dw - Dl
lam = a * dy / Dc
lam_w = a * dy / Dw
Q.append(sq(2,
    r'一名學生用激光及縫距 0.30 mm 的雙縫量度激光的波長。他量度激光筆前端至屏幕的距離為 2.10 m，並用這個數值作 $D$。事實上雙縫與激光筆前端相距 0.30 m。下圖顯示屏幕上的條紋，圖中標示了最左和最右兩條亮紋中心的距離。',
    r'A student uses a laser and a double slit of slit separation 0.30 mm to measure the wavelength of the laser. He measures the distance from the front of the laser pointer to the screen as 2.10 m and uses this value as $D$. In fact the double slit is 0.30 m from the front of the laser pointer. The figure shows the fringes on the screen, with the distance between the centres of the leftmost and the rightmost bright fringes marked.',
    [P(1, 2, r'求條紋間距。', r'Find the fringe separation.',
       r'8 條亮紋有 7 個間距：$\Delta y=\dfrac{25.2}{7}=%s$ mm \quad 1A' % mm(dy, 2), r'8 bright fringes give 7 spacings: $\Delta y=\dfrac{25.2}{7}=%s$ mm \quad 1A' % mm(dy, 2), '1A'),
     P(2, 3, r'用正確的 $D$ 求激光的波長。', r'Using the correct value of $D$, find the wavelength of the laser.',
       r'$D=2.10-0.30=1.80$ m；$\lambda=\dfrac{(0.30\times10^{-3})(3.6\times10^{-3})}{1.80}$ \quad 1M\\$=%s$ m（%s nm） \quad 1A' % (sci(lam, 2), nm(lam, 2)),
       r'$D=2.10-0.30=1.80$ m; $\lambda=\dfrac{(0.30\times10^{-3})(3.6\times10^{-3})}{1.80}$ \quad 1M\\$=%s$ m (%s nm) \quad 1A' % (sci(lam, 2), nm(lam, 2)), '1M+1A'),
     P(2, 3, r'學生所得的波長偏大還是偏小？求他的結果與正確值相差的百分比。', r'Is the student\'s wavelength too large or too small? Find the percentage difference between his result and the correct value.'.replace("\\'", "'"),
       r'偏小（$D$ 用大了） \quad 1\\學生：$\dfrac{(0.30\times10^{-3})(3.6\times10^{-3})}{2.10}=%s$ nm，偏小 $\dfrac{%s-%s}{%s}\times100\%%=%s\%%$ \quad 1A' % (nm(lam_w), nm(lam, 2), nm(lam_w), nm(lam, 2), sf((lam - lam_w) / lam * 100, 3)),
       r'Too small ($D$ is too large) \quad 1\\Student: $\dfrac{(0.30\times10^{-3})(3.6\times10^{-3})}{2.10}=%s$ nm, too small by $\dfrac{%s-%s}{%s}\times100\%%=%s\%%$ \quad 1A' % (nm(lam_w), nm(lam, 2), nm(lam_w), nm(lam, 2), sf((lam - lam_w) / lam * 100, 3)), '1+1A')],
    **figs(strip, n, 0.9, dim=(0, n - 1, '25.2 mm'))))

f, a, D, nw = 4.62e14, 0.25e-3, 1.4, 1.33
lam = 3.0e8 / f
dy = lam * D / a
Q.append(sq(2,
    r'頻率為 $4.62\times10^{14}$ Hz 的激光照射縫距 0.25 mm 的雙縫，屏幕與雙縫相距 1.4 m。（空氣中光速 $=3.0\times10^{8}$ m s$^{-1}$）',
    r'Laser light of frequency $4.62\times10^{14}$ Hz falls on a double slit of slit separation 0.25 mm, and the screen is 1.4 m from the slits. (Speed of light in air $=3.0\times10^{8}$ m s$^{-1}$)',
    [P(1, 2, r'求激光在空氣中的波長。', r'Find the wavelength of the laser light in air.',
       r'$\lambda=\dfrac{c}{f}=\dfrac{3.0\times10^{8}}{4.62\times10^{14}}=%s$ m \quad 1A' % sci(lam, 3), r'$\lambda=\dfrac{c}{f}=\dfrac{3.0\times10^{8}}{4.62\times10^{14}}=%s$ m \quad 1A' % sci(lam, 3), '1A'),
     P(2, 3, r'求條紋間距。', r'Find the fringe separation.',
       r'$\Delta y=\dfrac{(%s)(1.4)}{0.25\times10^{-3}}$ \quad 1M\\$=%s$ mm \quad 1A' % (sci(lam, 3), mm(dy)),
       r'$\Delta y=\dfrac{(%s)(1.4)}{0.25\times10^{-3}}$ \quad 1M\\$=%s$ mm \quad 1A' % (sci(lam, 3), mm(dy)), '1M+1A'),
     P(2, 3, r'整套裝置浸入水中（水的折射率 = 1.33）。求新的條紋間距。', r'The whole set-up is immersed in water (refractive index of water = 1.33). Find the new fringe separation.',
       r'$\lambda_w=\dfrac{\lambda}{1.33}$，$\Delta y_w=\dfrac{%s}{1.33}$ \quad 1M\\$=%s$ mm \quad 1A' % (mm(dy), mm(dy / nw)),
       r'$\lambda_w=\dfrac{\lambda}{1.33}$, $\Delta y_w=\dfrac{%s}{1.33}$ \quad 1M\\$=%s$ mm \quad 1A' % (mm(dy), mm(dy / nw)), '1M+1A'),
     P(1, 2, r'在水中，激光的頻率是多少？', r'What is the frequency of the laser light in water?',
       r'$4.62\times10^{14}$ Hz（不變） \quad 1A', r'$4.62\times10^{14}$ Hz (unchanged) \quad 1A', '1A')]))

lam, Dmax, need = 450e-9, 2.0, 3.0e-3
avals = [0.20e-3, 0.30e-3, 0.40e-3]
dys = [lam * Dmax / x for x in avals]
Q.append(sq(2,
    r'一名學生想用波長 450 nm 的藍色激光做楊氏雙縫實驗。實驗室最多只能讓屏幕與雙縫相距 2.0 m，而他希望條紋間距最少為 3.0 mm。他有三塊雙縫，縫距如下表所示。',
    r"A student wants to do a Young's double-slit experiment with a blue laser of wavelength 450 nm. The laboratory allows the screen to be at most 2.0 m from the slits, and he wants the fringe separation to be at least 3.0 mm. He has three double slits with slit separations shown in the table.",
    [P(3, 4, r'以計算說明哪些雙縫適用。', r'Use calculations to show which double slit(s) can be used.',
       r'$D=2.0$ m 時 $\Delta y=\dfrac{(450\times10^{-9})(2.0)}{a}$ \quad 1M\\P：%s mm；Q：%s mm；R：%s mm \quad 1A\\只有 P 和 Q 適用（$\Delta y\geq3.0$ mm） \quad 1A' % tuple(mm(x, 3) for x in dys),
       r'At $D=2.0$ m, $\Delta y=\dfrac{(450\times10^{-9})(2.0)}{a}$ \quad 1M\\P: %s mm; Q: %s mm; R: %s mm \quad 1A\\Only P and Q can be used ($\Delta y\geq3.0$ mm) \quad 1A' % tuple(mm(x, 3) for x in dys), '1M+1A+1A'),
     P(1, 2, r'若他仍想用雙縫 R，提出一個方法令條紋間距增大（不可改變雙縫或屏幕位置）。', r'If he still wants to use double slit R, suggest one way to increase the fringe separation (without changing the double slit or the screen position).',
       r'改用波長較長的激光（例如紅色激光） \quad 1', r'Use a laser of longer wavelength (e.g. a red laser) \quad 1', '1')],
    fig_zh=table([('雙縫', ['P', 'Q', 'R']), ('縫距 / mm', ['0.20', '0.30', '0.40'])], 2.4),
    fig_en=table([('double slit', ['P', 'Q', 'R']), ('slit separation / mm', ['0.20', '0.30', '0.40'])], 3.4)))
assert dys[0] > need and dys[1] >= need - 1e-12 and dys[2] < need

W, D0, D1, a = 30.0e-3, 1.0, 1.5, 0.20e-3
dy0 = W / 10
dy1 = dy0 * D1 / D0
lam = a * dy0 / D0
Q.append(sq(2,
    r'在楊氏雙縫實驗中，屏幕與雙縫相距 1.0 m。屏幕上一段 30.0 mm 的距離內，剛好有 11 條亮紋（兩端都是亮紋中心）。雙縫間距為 0.20 mm。',
    r"In a Young's double-slit experiment, the screen is 1.0 m from the slits. A length of 30.0 mm on the screen contains exactly 11 bright fringes (with bright-fringe centres at both ends). The slit separation is 0.20 mm.",
    [P(1, 2, r'求條紋間距。', r'Find the fringe separation.',
       r'11 條亮紋有 10 個間距：$\Delta y=\dfrac{30.0}{10}=%s$ mm \quad 1A' % mm(dy0, 2), r'11 bright fringes give 10 spacings: $\Delta y=\dfrac{30.0}{10}=%s$ mm \quad 1A' % mm(dy0, 2), '1A'),
     P(2, 3, r'求光的波長。', r'Find the wavelength of the light.',
       r'$\lambda=\dfrac{(0.20\times10^{-3})(3.0\times10^{-3})}{1.0}$ \quad 1M\\$=%s$ m（%s nm） \quad 1A' % (sci(lam, 2), nm(lam, 2)),
       r'$\lambda=\dfrac{(0.20\times10^{-3})(3.0\times10^{-3})}{1.0}$ \quad 1M\\$=%s$ m (%s nm) \quad 1A' % (sci(lam, 2), nm(lam, 2)), '1M+1A'),
     P(2, 3, r'把屏幕移至與雙縫相距 1.5 m。求新的條紋間距，並求屏幕上一段 30.0 mm 的距離內最多可以有多少條亮紋的中心。', r'The screen is moved to 1.5 m from the slits. Find the new fringe separation and the maximum number of bright-fringe centres that can lie within a 30.0 mm length of the screen.',
       r'$\Delta y^{\prime}=3.0\times\dfrac{1.5}{1.0}=%s$ mm \quad 1A\\$\dfrac{30.0}{4.5}=6.67$，最多 6 個完整間距（7 條亮紋只佔 27.0 mm，8 條要 31.5 mm），即最多 7 條亮紋 \quad 1A' % mm(dy1, 2),
       r'$\Delta y^{\prime}=3.0\times\dfrac{1.5}{1.0}=%s$ mm \quad 1A\\$\dfrac{30.0}{4.5}=6.67$, at most 6 whole spacings (7 fringes span only 27.0 mm; 8 would need 31.5 mm), i.e. at most 7 bright fringes \quad 1A' % mm(dy1, 2), '1A+1A')]))

lam, a, D = 650e-9, 0.40e-3, 2.0
dy = lam * D / a
pds = {'P': 1.30e-6, 'Q': 1.625e-6, 'R': 0.975e-6}
ratios = {k_: v / lam for k_, v in pds.items()}
assert [round(x, 6) for x in ratios.values()] == [2.0, 2.5, 1.5]
Q.append(sq(2,
    r'在楊氏雙縫實驗中，波長 650 nm 的光照射縫距 0.40 mm 的雙縫，屏幕與雙縫相距 2.0 m。P、Q、R 是屏幕上中央亮紋同一邊的三點，從兩條縫到各點的程差如下表所示。',
    r"In a Young's double-slit experiment, light of wavelength 650 nm falls on a double slit of slit separation 0.40 mm, and the screen is 2.0 m from the slits. P, Q and R are three points on the same side of the central fringe. The path differences from the two slits to the points are shown in the table.",
    [P(3, 4, r'判斷 P、Q、R 各是亮紋還是暗紋，並指出是第幾條（中央亮紋不計算在內）。', r'Determine whether each of P, Q and R is a bright or dark fringe, and state its order (not counting the central fringe).',
       r'P：$\dfrac{1.30}{0.650}=2$，第 2 條亮紋 \quad 1\\Q：$2.5\lambda$，第 3 條暗紋 \quad 1\\R：$1.5\lambda$，第 2 條暗紋 \quad 1',
       r'P: $\dfrac{1.30}{0.650}=2$, the 2nd bright fringe \quad 1\\Q: $2.5\lambda$, the 3rd dark fringe \quad 1\\R: $1.5\lambda$, the 2nd dark fringe \quad 1', '1+1+1'),
     P(2, 3, r'求 P 和 Q 之間的距離。', r'Find the distance between P and Q.',
       r'$\Delta y=\dfrac{(650\times10^{-9})(2.0)}{0.40\times10^{-3}}=%s$ mm \quad 1M\\PQ $=(2.5-2)\Delta y=%s$ mm \quad 1A' % (mm(dy), mm(0.5 * dy)),
       r'$\Delta y=\dfrac{(650\times10^{-9})(2.0)}{0.40\times10^{-3}}=%s$ mm \quad 1M\\PQ $=(2.5-2)\Delta y=%s$ mm \quad 1A' % (mm(dy), mm(0.5 * dy)), '1M+1A')],
    fig_zh=table([('點', ['P', 'Q', 'R']), (r'程差 / $\mu$m', ['1.300', '1.625', '0.975'])], 2.4),
    fig_en=table([('point', ['P', 'Q', 'R']), (r'path difference / $\mu$m', ['1.300', '1.625', '0.975'])], 3.6)))

lam, a, D = 650e-9, 0.25e-3, 1.0
dy = lam * D / a
Q.append(sq(2,
    r'一名學生起初把一盞鎢絲燈泡直接放在雙縫前面，屏幕上看不到干涉條紋。他之後在燈泡與雙縫之間加上一塊紅色濾光片及一條單縫，如下圖所示（不按比例），便看到暗淡的紅色條紋。',
    r'A student first places a filament lamp directly in front of a double slit, and no interference fringes are seen on the screen. He then adds a red filter and a single slit between the lamp and the double slit, as shown in the figure (not to scale), and dim red fringes are seen.',
    [P(2, 3, r'解釋為何起初看不到干涉條紋。', r'Explain why no interference fringes are seen at first.',
       r'燈絲不同部分各自隨機發光 \quad 1\\到達兩條縫的光沒有恆定的相位差，兩條縫不是相干波源（條紋不斷移動而模糊） \quad 1',
       r'Different parts of the filament emit light randomly and independently \quad 1\\The light at the two slits has no constant phase difference, so the slits are not coherent sources (any pattern keeps shifting and is washed out) \quad 1', '1+1'),
     P(1, 2, r'紅色濾光片有甚麼作用？', r'What is the purpose of the red filter?',
       r'只讓紅光通過，使光近乎單色，得到清晰的單色條紋 \quad 1', r'It lets only red light through, making the light nearly monochromatic and giving clear fringes of one colour \quad 1', '1'),
     P(1, 2, r'為何條紋比用激光時暗淡？', r'Why are the fringes dimmer than when a laser is used?',
       r'濾光片和單縫只讓很小部分的光通過（激光光束集中而強） \quad 1', r'The filter and the single slit let only a small fraction of the light through (a laser beam is concentrated and intense) \quad 1', '1'),
     P(2, 3, r'濾光片只讓波長約 650 nm 的光通過。雙縫間距為 0.25 mm，屏幕與雙縫相距 1.0 m。求條紋間距。', r'The filter transmits light of wavelength about 650 nm only. The slit separation is 0.25 mm and the screen is 1.0 m from the slits. Find the fringe separation.',
       r'$\Delta y=\dfrac{(650\times10^{-9})(1.0)}{0.25\times10^{-3}}$ \quad 1M\\$=%s$ mm \quad 1A' % mm(dy, 2),
       r'$\Delta y=\dfrac{(650\times10^{-9})(1.0)}{0.25\times10^{-3}}$ \quad 1M\\$=%s$ mm \quad 1A' % mm(dy, 2), '1M+1A')],
    **figs(setup, src='white', filt='rfilter')))

tot, n, a, D = 4.8e-2, 5, 0.30e-3, 6.0
dy = tot / (n - 1)
lam = a * dy / D
Q.append(sq(2,
    r'在一個禮堂內，一名學生把激光筆的光射向縫距 0.30 mm 的雙縫，在 6.0 m 外的牆上看到干涉條紋。下圖顯示牆上的條紋，圖中標示了最左和最右兩條亮紋中心的距離。',
    r'In a school hall, a student shines a laser pointer through a double slit of slit separation 0.30 mm and sees interference fringes on a wall 6.0 m away. The figure shows the fringes on the wall, with the distance between the centres of the leftmost and the rightmost bright fringes marked.',
    [P(1, 2, r'求條紋間距。', r'Find the fringe separation.',
       r'5 條亮紋有 4 個間距：$\Delta y=\dfrac{4.8}{4}=1.2$ cm \quad 1A', r'5 bright fringes give 4 spacings: $\Delta y=\dfrac{4.8}{4}=1.2$ cm \quad 1A', '1A'),
     P(2, 3, r'求激光的波長。', r'Find the wavelength of the laser.',
       r'$\lambda=\dfrac{(0.30\times10^{-3})(1.2\times10^{-2})}{6.0}$ \quad 1M\\$=%s$ m（%s nm） \quad 1A' % (sci(lam, 2), nm(lam, 2)),
       r'$\lambda=\dfrac{(0.30\times10^{-3})(1.2\times10^{-2})}{6.0}$ \quad 1M\\$=%s$ m (%s nm) \quad 1A' % (sci(lam, 2), nm(lam, 2)), '1M+1A'),
     P(1, 2, r'用很大的 $D$ 有甚麼好處？', r'What is the advantage of using a large $D$?',
       r'條紋間距較大，量度的百分比誤差較小 \quad 1', r'The fringe separation is larger, so the percentage error in measuring it is smaller \quad 1', '1'),
     P(1, 2, r'為何禮堂的燈應該關掉？', r'Why should the lights in the hall be switched off?',
       r'令條紋與背景的對比較大，較容易看清和量度條紋 \quad 1', r'To increase the contrast between the fringes and the background so that the fringes are easier to see and measure \quad 1', '1')],
    **figs(strip, n, 1.5, dim=(0, n - 1, '4.8 cm'))))

D, lam = 1.6, 675e-9
avals = [0.20, 0.25, 0.40, 0.50]
dys = [lam * D / (x * 1e-3) * 1e3 for x in avals]
prods = [x * y for x, y in zip(avals, dys)]
assert all(abs(p_ - prods[0]) < 1e-9 for p_ in prods)
Q.append(sq(2,
    r'一名學生用同一支激光，屏幕與雙縫相距 1.6 m，先後換上四塊縫距不同的雙縫，量度條紋間距，結果如下表所示。',
    r'A student uses the same laser with the screen 1.6 m from the slits. He uses four double slits of different slit separations in turn and measures the fringe separation. The results are shown in the table.',
    [P(2, 3, r'用表中數據說明 $\Delta y$ 與 $a$ 成反比。', r'Use the data in the table to show that $\Delta y$ is inversely proportional to $a$.',
       r'計算每組 $a\times\Delta y$ \quad 1M\\每組都等於 %s mm$^2$（定值），所以 $\Delta y\propto\dfrac{1}{a}$ \quad 1A' % sf(prods[0], 3),
       r'Calculate $a\times\Delta y$ for each set \quad 1M\\Each equals %s mm$^2$ (a constant), so $\Delta y\propto\dfrac{1}{a}$ \quad 1A' % sf(prods[0], 3), '1M+1A'),
     P(2, 3, r'求激光的波長。', r'Find the wavelength of the laser.',
       r'$\lambda=\dfrac{a\,\Delta y}{D}=\dfrac{(0.20\times10^{-3})(5.40\times10^{-3})}{1.6}$ \quad 1M\\$=%s$ m（%s nm） \quad 1A' % (sci(lam, 3), nm(lam)),
       r'$\lambda=\dfrac{a\,\Delta y}{D}=\dfrac{(0.20\times10^{-3})(5.40\times10^{-3})}{1.6}$ \quad 1M\\$=%s$ m (%s nm) \quad 1A' % (sci(lam, 3), nm(lam)), '1M+1A'),
     P(1, 2, r'預測用縫距 0.30 mm 的雙縫時的條紋間距。', r'Predict the fringe separation with a double slit of slit separation 0.30 mm.',
       r'$\Delta y=\dfrac{%s}{0.30}=%s$ mm \quad 1A' % (sf(prods[0], 3), sf(prods[0] / 0.30, 3)), r'$\Delta y=\dfrac{%s}{0.30}=%s$ mm \quad 1A' % (sf(prods[0], 3), sf(prods[0] / 0.30, 3)), '1A')],
    fig=table([(r'$a$ / mm', ['0.20', '0.25', '0.40', '0.50']), (r'$\Delta y$ / mm', [sf(x, 3) for x in dys])], 2.0, 1.4)))
assert [sf(x, 3) for x in dys] == ['5.40', '4.32', '2.70', '2.16']

dy0, n1, dy2 = 2.80, 1.40, 2.15
dy1 = dy0 / n1
n2 = dy0 / dy2
Q.append(sq(2,
    r'在楊氏雙縫實驗中，激光與雙縫之間是空氣，條紋間距為 2.80 mm。之後把雙縫與屏幕之間的空間注滿折射率為 1.40 的透明液體，如下圖所示（不按比例）。',
    r"In a Young's double-slit experiment, there is air between the laser and the double slit, and the fringe separation is 2.80 mm. The space between the double slit and the screen is then filled with a transparent liquid of refractive index 1.40, as shown in the figure (not to scale).",
    [P(2, 3, r'有同學認為「激光在空氣中發出，所以條紋間距不會改變」。解釋為何這說法錯誤。', r'A classmate says, "The laser light is emitted in air, so the fringe separation will not change." Explain why this statement is wrong.',
       r'干涉發生在雙縫與屏幕之間，兩列光波的程差在液體中形成 \quad 1\\光在液體中的波長變短（$\dfrac{\lambda}{n}$），所以條紋間距減小 \quad 1',
       r'Interference occurs between the slits and the screen, where the path difference is formed in the liquid \quad 1\\The wavelength in the liquid is shorter ($\dfrac{\lambda}{n}$), so the fringe separation decreases \quad 1', '1+1'),
     P(1, 2, r'求注滿液體後的條紋間距。', r'Find the fringe separation with the liquid.',
       r'$\Delta y=\dfrac{2.80}{1.40}=%s$ mm \quad 1A' % sf(dy1, 3), r'$\Delta y=\dfrac{2.80}{1.40}=%s$ mm \quad 1A' % sf(dy1, 3), '1A'),
     P(2, 3, r'把液體換成另一種液體後，條紋間距為 2.15 mm。求這種液體的折射率。', r'The liquid is replaced by another liquid and the fringe separation becomes 2.15 mm. Find the refractive index of this liquid.',
       r'$n=\dfrac{\Delta y_\text{空氣}}{\Delta y_\text{液體}}=\dfrac{2.80}{2.15}$ \quad 1M\\$=%s$ \quad 1A' % sf(n2, 3),
       r'$n=\dfrac{\Delta y_\text{air}}{\Delta y_\text{liquid}}=\dfrac{2.80}{2.15}$ \quad 1M\\$=%s$ \quad 1A' % sf(n2, 3), '1M+1A')],
    **figs(setup, medium='gap')))

L, x0, x1, dy0, a = 2.5, 0.5, 1.0, 3.2e-3, 0.30e-3
D0, D1 = L - x0, L - x1
dy1 = dy0 * D1 / D0
lam = a * dy0 / D0
Q.append(sq(2,
    r'在楊氏雙縫實驗中，激光與屏幕固定不動，相距 2.5 m。雙縫起初放在離激光 0.50 m 處，條紋間距為 3.2 mm。之後把雙縫移至離激光 1.0 m 處。雙縫間距為 0.30 mm。',
    r"In a Young's double-slit experiment, the laser and the screen are fixed 2.5 m apart. The double slit is first placed 0.50 m from the laser and the fringe separation is 3.2 mm. The double slit is then moved to 1.0 m from the laser. The slit separation is 0.30 mm.",
    [P(1, 2, r'若只把激光移近雙縫，條紋間距會否改變？簡單解釋。', r'If only the laser is moved closer to the double slit, will the fringe separation change? Explain briefly.',
       r'不會，因為 $\Delta y=\dfrac{\lambda D}{a}$ 中的 $D$ 是雙縫與屏幕的距離，與激光的位置無關 \quad 1',
       r'No, because $D$ in $\Delta y=\dfrac{\lambda D}{a}$ is the slit-to-screen distance, which does not depend on the position of the laser \quad 1', '1'),
     P(2, 3, r'求雙縫移動後的條紋間距。', r'Find the fringe separation after the double slit is moved.',
       r'$D$ 由 2.0 m 變為 1.5 m \quad 1M\\$\Delta y^{\prime}=3.2\times\dfrac{1.5}{2.0}=%s$ mm \quad 1A' % sf(dy1 * 1e3, 2),
       r'$D$ changes from 2.0 m to 1.5 m \quad 1M\\$\Delta y^{\prime}=3.2\times\dfrac{1.5}{2.0}=%s$ mm \quad 1A' % sf(dy1 * 1e3, 2), '1M+1A'),
     P(2, 3, r'求激光的波長。', r'Find the wavelength of the laser.',
       r'$\lambda=\dfrac{(0.30\times10^{-3})(3.2\times10^{-3})}{2.0}$ \quad 1M\\$=%s$ m（%s nm） \quad 1A' % (sci(lam, 2), nm(lam, 2)),
       r'$\lambda=\dfrac{(0.30\times10^{-3})(3.2\times10^{-3})}{2.0}$ \quad 1M\\$=%s$ m (%s nm) \quad 1A' % (sci(lam, 2), nm(lam, 2)), '1M+1A')]))

# =====================================================================
# SQ — 難
# =====================================================================
l1, l2, a, D = 630e-9, 420e-9, 0.36e-3, 1.8
d1, d2 = l1 * D / a, l2 * D / a
co = 2 * d1
assert abs(2 * l1 - 3 * l2) < 1e-15
Q.append(sq(3,
    r'一個光源只發出波長 630 nm 的紅光及 420 nm 的藍光。這光源照射縫距 0.36 mm 的雙縫，屏幕與雙縫相距 1.8 m。',
    r'A light source emits only red light of wavelength 630 nm and blue light of wavelength 420 nm. The light falls on a double slit of slit separation 0.36 mm, and the screen is 1.8 m from the slits.',
    [P(2, 3, r'求兩種光各自的條紋間距。', r'Find the fringe separation for each colour.',
       r'紅：$\dfrac{(630\times10^{-9})(1.8)}{0.36\times10^{-3}}=%s$ mm \quad 1A\\藍：$\dfrac{(420\times10^{-9})(1.8)}{0.36\times10^{-3}}=%s$ mm \quad 1A' % (mm(d1, 3), mm(d2, 3)),
       r'Red: $\dfrac{(630\times10^{-9})(1.8)}{0.36\times10^{-3}}=%s$ mm \quad 1A\\Blue: $\dfrac{(420\times10^{-9})(1.8)}{0.36\times10^{-3}}=%s$ mm \quad 1A' % (mm(d1, 3), mm(d2, 3)), '1A+1A'),
     P(2, 3, r'除中央亮紋外，求兩種光的亮紋第一次重疊的位置與中央亮紋的距離。這位置看到甚麼顏色？', r'Apart from the central fringe, find the distance from the central fringe at which the bright fringes of the two colours first coincide. What colour is seen there?',
       r'$2\times%s=3\times%s=%s$ mm \quad 1A\\紅光與藍光混合，呈紫紅色（品紅色） \quad 1' % (mm(d1, 3), mm(d2, 3), mm(co, 3)),
       r'$2\times%s=3\times%s=%s$ mm \quad 1A\\Red and blue mix to give magenta \quad 1' % (mm(d1, 3), mm(d2, 3), mm(co, 3)), '1A+1'),
     P(2, 3, r'證明屏幕上沒有任何位置同時是兩種光的暗紋。', r'Show that no position on the screen is a dark fringe for both colours at the same time.',
       r'紅光暗紋：$(m+\frac{1}{2})\times%s=%s(2m+1)$ mm；藍光暗紋：$%s(2k+1)$ mm \quad 1M\\要相等須 $3(2m+1)=2(2k+1)$，左邊是奇數、右邊是偶數，不可能相等，所以沒有位置同時是兩者的暗紋 \quad 1A' % (mm(d1, 3), sf(d1 * 1e3 / 2, 4), sf(d2 * 1e3 / 2, 4)),
       r'Red dark fringes: $(m+\frac{1}{2})\times%s=%s(2m+1)$ mm; blue dark fringes: $%s(2k+1)$ mm \quad 1M\\Equality needs $3(2m+1)=2(2k+1)$: the left side is odd and the right side is even, so they can never be equal; no position is dark for both \quad 1A' % (mm(d1, 3), sf(d1 * 1e3 / 2, 4), sf(d2 * 1e3 / 2, 4)), '1M+1A')]))

pd = 1400
br = [pd / k_ for k_ in range(1, 8) if 400 <= pd / k_ <= 700]
dk = [pd / (k_ + 0.5) for k_ in range(0, 8) if 400 <= pd / (k_ + 0.5) <= 700]
assert [round(x, 1) for x in br] == [700.0, 466.7] and [round(x, 1) for x in dk] == [560.0, 400.0]
Q.append(sq(3,
    r'在楊氏雙縫實驗中以白光（波長由 400 nm 至 700 nm）作光源。屏幕上一點 X 與兩條縫的程差為 1.40 $\mu$m。',
    r"White light (wavelengths from 400 nm to 700 nm) is used in a Young's double-slit experiment. The path difference from the two slits to a point X on the screen is 1.40 $\mu$m.",
    [P(2, 3, r'求在 X 點發生相長干涉的可見光波長。', r'Find the visible wavelengths for which constructive interference occurs at X.',
       r'$1400=n\lambda$ \quad 1M\\$n=2$：700 nm；$n=3$：467 nm \quad 1A', r'$1400=n\lambda$ \quad 1M\\$n=2$: 700 nm; $n=3$: 467 nm \quad 1A', '1M+1A'),
     P(2, 3, r'求在 X 點發生相消干涉的可見光波長。', r'Find the visible wavelengths for which destructive interference occurs at X.',
       r'$1400=(m+\frac{1}{2})\lambda$ \quad 1M\\$m=2$：560 nm；$m=3$：400 nm \quad 1A', r'$1400=(m+\frac{1}{2})\lambda$ \quad 1M\\$m=2$: 560 nm; $m=3$: 400 nm \quad 1A', '1M+1A'),
     P(1, 2, r'由此解釋為何 X 點看起來不是白色。', r'Hence explain why X does not appear white.',
       r'某些波長（如 700 nm、467 nm）加強，某些波長（如 560 nm、400 nm）被抵銷，各色強度不同，混合後帶有顏色 \quad 1',
       r'Some wavelengths (e.g. 700 nm, 467 nm) are reinforced while others (e.g. 560 nm, 400 nm) are cancelled, so the colours have unequal intensities and the mixture is coloured \quad 1', '1')]))

pos = [1.0 + 0.45 * i for i in range(-2, 9)]  # O 左邊亦有亮紋
a, D, nl = 0.30e-3, 2.0, 1.50
dy = 0.45e-2
lam = a * dy / D
dyl = dy / nl
p4 = 1.0 + 4 * dyl * 1e2
Q.append(sq(3,
    r'在楊氏雙縫實驗中，縫距為 0.30 mm，屏幕與雙縫相距 2.0 m。一名學生把米尺放在屏幕上量度條紋，O 是中央亮紋，如下圖所示（O 在 1.0 cm 讀數處）。',
    r"In a Young's double-slit experiment, the slit separation is 0.30 mm and the screen is 2.0 m from the slits. A student places a metre rule against the screen to measure the fringes. O is the central bright fringe, at the 1.0 cm mark, as shown in the figure.",
    [P(2, 3, r'由圖求條紋間距。', r'Find the fringe separation from the figure.',
       r'9 條亮紋由 1.0 cm 至 4.6 cm，有 8 個間距 \quad 1M\\$\Delta y=\dfrac{4.6-1.0}{8}=0.45$ cm $=4.5$ mm \quad 1A',
       r'9 bright fringes from 1.0 cm to 4.6 cm give 8 spacings \quad 1M\\$\Delta y=\dfrac{4.6-1.0}{8}=0.45$ cm $=4.5$ mm \quad 1A', '1M+1A'),
     P(2, 3, r'求光的波長。', r'Find the wavelength of the light.',
       r'$\lambda=\dfrac{(0.30\times10^{-3})(4.5\times10^{-3})}{2.0}$ \quad 1M\\$=%s$ m（%s nm） \quad 1A' % (sci(lam, 3), nm(lam)),
       r'$\lambda=\dfrac{(0.30\times10^{-3})(4.5\times10^{-3})}{2.0}$ \quad 1M\\$=%s$ m (%s nm) \quad 1A' % (sci(lam, 3), nm(lam)), '1M+1A'),
     P(2, 3, r'把整套裝置（包括米尺）浸入折射率為 1.50 的液體中，O 的位置不變。O 右邊的第 4 條亮紋（中央亮紋不計算在內）會在米尺哪個讀數處？', r'The whole set-up (including the rule) is immersed in a liquid of refractive index 1.50, with O unchanged. At what reading on the rule will the 4th bright fringe to the right of O (not counting the central fringe) be?',
       r'$\Delta y_l=\dfrac{4.5}{1.50}=%s$ mm \quad 1M\\讀數 $=1.0+4\times%s=%s$ cm \quad 1A' % (sf(dyl * 1e3, 2), sf(dyl * 1e2, 2), sf(p4, 2)),
       r'$\Delta y_l=\dfrac{4.5}{1.50}=%s$ mm \quad 1M\\Reading $=1.0+4\times%s=%s$ cm \quad 1A' % (sf(dyl * 1e3, 2), sf(dyl * 1e2, 2), sf(p4, 2)), '1M+1A')],
    **figs(rstrip, pos, 0, 5, 1.6, labels={1.0: 'O'})))
assert sf(p4, 2) == '2.2'

lx, ax, ay, L = 480e-9, 0.30e-3, 0.25e-3, 16.0e-3
nx, ny = 9, 7
dyx, dyy = L / (nx - 1), L / (ny - 1)
r = dyy / dyx
ly = lx * r * ay / ax
D = dyx * ax / lx
Q.append(sq(3,
    r'下圖中，圖樣 X 是用波長 480 nm 的光及縫距 0.30 mm 的雙縫得到的條紋。屏幕位置不變，換上另一種光源及縫距 0.25 mm 的雙縫後，得到圖樣 Y。兩個圖樣按相同比例畫出，虛線之間的距離 $L=16.0$ mm。',
    r'In the figure, pattern X shows the fringes obtained with light of wavelength 480 nm and a double slit of slit separation 0.30 mm. With the screen position unchanged, the light source is changed and a double slit of slit separation 0.25 mm is used, giving pattern Y. Both patterns are drawn to the same scale, and the distance between the dashed lines is $L=16.0$ mm.',
    [P(2, 3, r'求 $\dfrac{\Delta y_Y}{\Delta y_X}$。', r'Find $\dfrac{\Delta y_Y}{\Delta y_X}$.',
       r'X：8 個間距，Y：6 個間距 \quad 1M\\$\dfrac{\Delta y_Y}{\Delta y_X}=\dfrac{8}{6}=%s$ \quad 1A' % sf(r, 3),
       r'X: 8 spacings, Y: 6 spacings \quad 1M\\$\dfrac{\Delta y_Y}{\Delta y_X}=\dfrac{8}{6}=%s$ \quad 1A' % sf(r, 3), '1M+1A'),
     P(2, 3, r'求圖樣 Y 所用光的波長。', r'Find the wavelength of the light used for pattern Y.',
       r'$\dfrac{\Delta y_Y}{\Delta y_X}=\dfrac{\lambda_Y}{\lambda_X}\times\dfrac{a_X}{a_Y}$：$\dfrac{4}{3}=\dfrac{\lambda_Y}{480}\times\dfrac{0.30}{0.25}$ \quad 1M\\$\lambda_Y=%s$ nm \quad 1A' % sf(ly * 1e9, 3),
       r'$\dfrac{\Delta y_Y}{\Delta y_X}=\dfrac{\lambda_Y}{\lambda_X}\times\dfrac{a_X}{a_Y}$: $\dfrac{4}{3}=\dfrac{\lambda_Y}{480}\times\dfrac{0.30}{0.25}$ \quad 1M\\$\lambda_Y=%s$ nm \quad 1A' % sf(ly * 1e9, 3), '1M+1A'),
     P(2, 3, r'求雙縫與屏幕的距離。', r'Find the distance between the double slit and the screen.',
       r'$\Delta y_X=\dfrac{16.0}{8}=2.0$ mm；$D=\dfrac{(0.30\times10^{-3})(2.0\times10^{-3})}{480\times10^{-9}}$ \quad 1M\\$=%s$ m \quad 1A' % sf(D, 3),
       r'$\Delta y_X=\dfrac{16.0}{8}=2.0$ mm; $D=\dfrac{(0.30\times10^{-3})(2.0\times10^{-3})}{480\times10^{-9}}$ \quad 1M\\$=%s$ m \quad 1A' % sf(D, 3), '1M+1A')],
    **figs(two, nx, ny, '$L$')))

lam, D = 560e-9, 1.5
k = lam * D * 1e6  # mm^2
avals = [0.50, 0.40, 0.25, 0.20]
inv = [1 / x for x in avals]
noise = [0.03, -0.03, 0.04, -0.02]
pts = [(x, round(k * x + e, 2)) for x, e in zip(inv, noise)]
slope_read = 4.2 / 5.0
lam_g = slope_read * 1e-6 / D
Q.append(sq(3,
    r'一名學生用同一支激光，屏幕與雙縫相距 1.5 m，換上不同縫距 $a$ 的雙縫，量度條紋間距 $\Delta y$。他畫出 $\Delta y$ 對 $\dfrac{1}{a}$ 的線圖及最佳擬合直線，如下圖所示（$\dfrac{1}{a}$ 以 mm$^{-1}$ 為單位）。',
    r'A student uses the same laser with the screen 1.5 m from the slits. He uses double slits of different slit separations $a$ and measures the fringe separation $\Delta y$. He plots a graph of $\Delta y$ against $\dfrac{1}{a}$ with the best-fit line, as shown ($\dfrac{1}{a}$ in mm$^{-1}$).',
    [P(1, 2, r'為何他畫 $\Delta y$ 對 $\dfrac{1}{a}$ 的線圖，而不是 $\Delta y$ 對 $a$ 的線圖？', r'Why does he plot $\Delta y$ against $\dfrac{1}{a}$ rather than against $a$?',
       r'$\Delta y=\lambda D\cdot\dfrac{1}{a}$，$\Delta y$ 對 $\dfrac{1}{a}$ 的線圖是通過原點的直線，較易求斜率 \quad 1',
       r'$\Delta y=\lambda D\cdot\dfrac{1}{a}$, so $\Delta y$ against $\dfrac{1}{a}$ is a straight line through the origin, from which the slope is easily found \quad 1', '1'),
     P(2, 3, r'求圖線的斜率，並寫出單位。', r'Find the slope of the line, with its unit.',
       r'用 (0, 0) 及 (5.0, 4.2) \quad 1M\\斜率 $=\dfrac{4.2}{5.0}=%s$ mm$^2$（接受 0.82 至 0.86） \quad 1A' % sf(slope_read, 2),
       r'Using (0, 0) and (5.0, 4.2) \quad 1M\\Slope $=\dfrac{4.2}{5.0}=%s$ mm$^2$ (accept 0.82 to 0.86) \quad 1A' % sf(slope_read, 2), '1M+1A'),
     P(2, 3, r'由此求激光的波長。', r'Hence find the wavelength of the laser.',
       r'斜率 $=\lambda D$，$%s\times10^{-6}$ m$^2=\lambda\times1.5$ \quad 1M\\$\lambda=%s$ m（%s nm） \quad 1A' % (sf(slope_read, 2), sci(lam_g, 3), nm(lam_g)),
       r'Slope $=\lambda D$: $%s\times10^{-6}$ m$^2=\lambda\times1.5$ \quad 1M\\$\lambda=%s$ m (%s nm) \quad 1A' % (sf(slope_read, 2), sci(lam_g, 3), nm(lam_g)), '1M+1A')],
    fig=graph(pts, 5.0, 5.0, 10, 10, r'$\dfrac{1}{a}$ / mm$^{-1}$', r'$\Delta y$ / mm', line=slope_read)))

a, D, nw = 0.30e-3, 1.5, 1.33
yr_a = 700e-9 * D / a
yr_w = yr_a / nw
Q.append(sq(3,
    r'一個以白光作光源的雙縫干涉實驗（縫距 0.30 mm，屏幕與雙縫相距 1.5 m）原本在空氣中進行。之後整套裝置浸入水中（水的折射率 = 1.33）。',
    r'A double-slit interference experiment using white light (slit separation 0.30 mm, screen 1.5 m from the slits) is first carried out in air. The whole set-up is then immersed in water (refractive index of water = 1.33).',
    [P(1, 2, r'在水中，中央亮紋是甚麼顏色？', r'In water, what is the colour of the central bright fringe?',
       r'白色（各色程差仍為零） \quad 1', r'White (the path difference is still zero for all colours) \quad 1', '1'),
     P(3, 4, r'描述並解釋兩旁彩色條紋的改變。', r'Describe and explain the change in the coloured fringes on both sides.',
       r'彩色條紋向中央靠攏（變得較密），每組顏色的排列不變（紫在內、紅在外） \quad 1\\各色光在水中頻率不變，所以顏色不變 \quad 1\\各色光在水中波長都變為 $\dfrac{1}{1.33}$，$\Delta y\propto\lambda$，所以條紋間距都減小 \quad 1',
       r'The coloured fringes move closer to the centre (more closely spaced) with the same colour order (violet inside, red outside) \quad 1\\The frequency of each colour is unchanged in water, so the colours are unchanged \quad 1\\The wavelength of each colour in water becomes $\dfrac{1}{1.33}$ of that in air and $\Delta y\propto\lambda$, so all spacings decrease \quad 1', '1+1+1'),
     P(2, 3, r'求紅光（空氣中波長 700 nm）第 1 級亮紋在空氣中及水中與中央亮紋的距離。', r'Find the distance of the first-order red (700 nm in air) bright fringe from the central fringe in air and in water.',
       r'空氣：$\dfrac{(700\times10^{-9})(1.5)}{0.30\times10^{-3}}=%s$ mm \quad 1A\\水：$\dfrac{%s}{1.33}=%s$ mm \quad 1A' % (mm(yr_a, 2), mm(yr_a, 2), mm(yr_w)),
       r'Air: $\dfrac{(700\times10^{-9})(1.5)}{0.30\times10^{-3}}=%s$ mm \quad 1A\\Water: $\dfrac{%s}{1.33}=%s$ mm \quad 1A' % (mm(yr_a, 2), mm(yr_a, 2), mm(yr_w)), '1A+1A')],
    **figs(setup, src='white', medium='water')))

# =====================================================================
# S — 短計算
# =====================================================================
def S2(diff, zh, en, step_zh, step_en, res_zh, res_en, marks=2, lines=3, **kw):
    return s(diff, marks, lines, zh, en, step_zh + r' \quad 1M\\' + res_zh + r' \quad 1A',
             step_en + r' \quad 1M\\' + res_en + r' \quad 1A', **kw)


lam, a, D = 680e-9, 0.40e-3, 2.2
dy = lam * D / a
Q.append(S2(1, r'波長 680 nm 的紅光照射縫距 0.40 mm 的雙縫，屏幕與雙縫相距 2.2 m。求條紋間距，答案以 mm 表示。',
    r'Red light of wavelength 680 nm falls on a double slit of slit separation 0.40 mm. The screen is 2.2 m from the slits. Find the fringe separation in mm.',
    r'$\Delta y=\dfrac{\lambda D}{a}=\dfrac{(680\times10^{-9})(2.2)}{0.40\times10^{-3}}$', r'$\Delta y=\dfrac{\lambda D}{a}=\dfrac{(680\times10^{-9})(2.2)}{0.40\times10^{-3}}$',
    r'$=%s$ m $=%s$ mm' % (sci(dy, 3), mm(dy)), r'$=%s$ m $=%s$ mm' % (sci(dy, 3), mm(dy))))

dy, a, D = 2.4e-3, 0.25e-3, 1.10
lam = a * dy / D
Q.append(S2(1, r'在楊氏雙縫實驗中，縫距為 0.25 mm，屏幕與雙縫相距 1.10 m，量得條紋間距為 2.4 mm。求光的波長，答案以 nm 表示。',
    r"In a Young's double-slit experiment, the slit separation is 0.25 mm, the screen is 1.10 m from the slits, and the fringe separation is 2.4 mm. Find the wavelength of the light in nm.",
    r'$\lambda=\dfrac{a\,\Delta y}{D}=\dfrac{(0.25\times10^{-3})(2.4\times10^{-3})}{1.10}$', r'$\lambda=\dfrac{a\,\Delta y}{D}=\dfrac{(0.25\times10^{-3})(2.4\times10^{-3})}{1.10}$',
    r'$=%s$ m $=%s$ nm' % (sci(lam, 3), nm(lam)), r'$=%s$ m $=%s$ nm' % (sci(lam, 3), nm(lam))))

lam, D, dy = 405e-9, 1.6, 2.7e-3
a = lam * D / dy
Q.append(S2(1, r'波長 405 nm 的紫色激光照射雙縫，屏幕與雙縫相距 1.6 m，條紋間距為 2.7 mm。求雙縫間距，答案以 mm 表示。',
    r'A violet laser of wavelength 405 nm illuminates a double slit. The screen is 1.6 m from the slits and the fringe separation is 2.7 mm. Find the slit separation in mm.',
    r'$a=\dfrac{\lambda D}{\Delta y}=\dfrac{(405\times10^{-9})(1.6)}{2.7\times10^{-3}}$', r'$a=\dfrac{\lambda D}{\Delta y}=\dfrac{(405\times10^{-9})(1.6)}{2.7\times10^{-3}}$',
    r'$=%s$ m $=%s$ mm' % (sci(a, 2), mm(a, 2)), r'$=%s$ m $=%s$ mm' % (sci(a, 2), mm(a, 2))))

Q.append(S2(1, r'在楊氏雙縫實驗中，屏幕與雙縫相距 1.0 m 時條紋間距為 2.5 mm。若只把屏幕移至與雙縫相距 1.6 m，求新的條紋間距。',
    r"In a Young's double-slit experiment, the fringe separation is 2.5 mm when the screen is 1.0 m from the slits. If only the screen is moved to 1.6 m from the slits, find the new fringe separation.",
    r'$\Delta y\propto D$：$\Delta y^{\prime}=2.5\times\dfrac{1.6}{1.0}$', r'$\Delta y\propto D$: $\Delta y^{\prime}=2.5\times\dfrac{1.6}{1.0}$',
    r'$=%s$ mm' % sf(2.5 * 1.6, 2), r'$=%s$ mm' % sf(2.5 * 1.6, 2)))

lam, a, D = 0.59e-6, 0.15e-3, 1.2
dy = lam * D / a
Q.append(S2(1, r'波長 0.59 $\mu$m 的黃光照射縫距 0.15 mm 的雙縫，屏幕與雙縫相距 1.2 m。求條紋間距。',
    r'Yellow light of wavelength 0.59 $\mu$m falls on a double slit of slit separation 0.15 mm. The screen is 1.2 m from the slits. Find the fringe separation.',
    r'$\Delta y=\dfrac{(0.59\times10^{-6})(1.2)}{0.15\times10^{-3}}$', r'$\Delta y=\dfrac{(0.59\times10^{-6})(1.2)}{0.15\times10^{-3}}$',
    r'$=%s$ m（%s mm）' % (sci(dy, 3), mm(dy)), r'$=%s$ m (%s mm)' % (sci(dy, 3), mm(dy))))

dy1 = 1.6 * 0.40 / 0.32
Q.append(S2(1, r'在楊氏雙縫實驗中，用縫距 0.40 mm 的雙縫時條紋間距為 1.6 mm。若改用縫距 0.32 mm 的雙縫，其他條件不變，求新的條紋間距。',
    r"In a Young's double-slit experiment, the fringe separation is 1.6 mm with a double slit of slit separation 0.40 mm. If a double slit of slit separation 0.32 mm is used with all other conditions unchanged, find the new fringe separation.",
    r'$\Delta y\propto\dfrac{1}{a}$：$\Delta y^{\prime}=1.6\times\dfrac{0.40}{0.32}$', r'$\Delta y\propto\dfrac{1}{a}$: $\Delta y^{\prime}=1.6\times\dfrac{0.40}{0.32}$',
    r'$=%s$ mm' % sf(dy1, 2), r'$=%s$ mm' % sf(dy1, 2)))

# ---- 中 ----
tot, n, a, D = 16.2e-3, 7, 0.28e-3, 1.5
dy = tot / (n - 1)
lam = a * dy / D
Q.append(s(2, 3, 4, r'在楊氏雙縫實驗中，縫距為 0.28 mm，屏幕與雙縫相距 1.5 m。下圖顯示屏幕上的條紋，圖中標示了最左和最右兩條亮紋中心的距離。求光的波長。',
    r"In a Young's double-slit experiment, the slit separation is 0.28 mm and the screen is 1.5 m from the slits. The figure shows the fringes on the screen, with the distance between the centres of the leftmost and the rightmost bright fringes marked. Find the wavelength of the light.",
    r'7 條亮紋有 6 個間距：$\Delta y=\dfrac{16.2}{6}=%s$ mm \quad 1A\\$\lambda=\dfrac{(0.28\times10^{-3})(2.7\times10^{-3})}{1.5}$ \quad 1M\\$=%s$ m（%s nm） \quad 1A' % (mm(dy, 2), sci(lam, 3), nm(lam)),
    r'7 bright fringes give 6 spacings: $\Delta y=\dfrac{16.2}{6}=%s$ mm \quad 1A\\$\lambda=\dfrac{(0.28\times10^{-3})(2.7\times10^{-3})}{1.5}$ \quad 1M\\$=%s$ m (%s nm) \quad 1A' % (mm(dy, 2), sci(lam, 3), nm(lam)),
    **figs(strip, n, 1.05, dim=(0, n - 1, '16.2 mm'))))

pos = [1.4 + 0.4 * i for i in range(9)]
a, D = 0.15e-3, 1.0
dy = 0.4e-2
lam = a * dy / D
Q.append(s(2, 3, 4, r'在楊氏雙縫實驗中，縫距為 0.15 mm，屏幕與雙縫相距 1.0 m。一名學生把米尺放在屏幕上量度條紋，如下圖所示。求光的波長。',
    r"In a Young's double-slit experiment, the slit separation is 0.15 mm and the screen is 1.0 m from the slits. A student places a metre rule against the screen to measure the fringes, as shown in the figure. Find the wavelength of the light.",
    r'9 條亮紋由 1.4 cm 至 4.6 cm，有 8 個間距：$\Delta y=\dfrac{4.6-1.4}{8}=0.40$ cm \quad 1A\\$\lambda=\dfrac{(0.15\times10^{-3})(4.0\times10^{-3})}{1.0}$ \quad 1M\\$=%s$ m（%s nm） \quad 1A' % (sci(lam, 2), nm(lam, 2)),
    r'9 bright fringes from 1.4 cm to 4.6 cm give 8 spacings: $\Delta y=\dfrac{4.6-1.4}{8}=0.40$ cm \quad 1A\\$\lambda=\dfrac{(0.15\times10^{-3})(4.0\times10^{-3})}{1.0}$ \quad 1M\\$=%s$ m (%s nm) \quad 1A' % (sci(lam, 2), nm(lam, 2)),
    **figs(rstrip, pos, 1, 5, 1.6)))

f, a, D = 7.0e14, 0.20e-3, 1.4
lam = 3.0e8 / f
dy = lam * D / a
Q.append(S2(2, r'頻率為 $7.0\times10^{14}$ Hz 的紫光照射縫距 0.20 mm 的雙縫，屏幕與雙縫相距 1.4 m。求條紋間距。（空氣中光速 $=3.0\times10^{8}$ m s$^{-1}$）',
    r'Violet light of frequency $7.0\times10^{14}$ Hz falls on a double slit of slit separation 0.20 mm. The screen is 1.4 m from the slits. Find the fringe separation. (Speed of light in air $=3.0\times10^{8}$ m s$^{-1}$)',
    r'$\lambda=\dfrac{3.0\times10^{8}}{7.0\times10^{14}}=%s$ m' % sci(lam, 3), r'$\lambda=\dfrac{3.0\times10^{8}}{7.0\times10^{14}}=%s$ m' % sci(lam, 3),
    r'$\Delta y=\dfrac{(%s)(1.4)}{0.20\times10^{-3}}=%s$ mm' % (sci(lam, 3), mm(dy, 2)), r'$\Delta y=\dfrac{(%s)(1.4)}{0.20\times10^{-3}}=%s$ mm' % (sci(lam, 3), mm(dy, 2))))
assert mm(dy, 2) == '3.0'

lam, nw, a, D = 589e-9, 1.33, 0.30e-3, 1.5
dyw = lam / nw * D / a
Q.append(S2(2, r'波長 589 nm（在空氣中）的光照射縫距 0.30 mm 的雙縫，屏幕與雙縫相距 1.5 m。整套裝置浸在水中（水的折射率 = 1.33）。求屏幕上的條紋間距。',
    r'Light of wavelength 589 nm (in air) falls on a double slit of slit separation 0.30 mm, and the screen is 1.5 m from the slits. The whole set-up is immersed in water (refractive index of water = 1.33). Find the fringe separation on the screen.',
    r'$\lambda_w=\dfrac{589}{1.33}=%s$ nm' % sf(lam / nw * 1e9, 3), r'$\lambda_w=\dfrac{589}{1.33}=%s$ nm' % sf(lam / nw * 1e9, 3),
    r'$\Delta y=\dfrac{(%s\times10^{-9})(1.5)}{0.30\times10^{-3}}=%s$ mm' % (sf(lam / nw * 1e9, 3), mm(dyw)), r'$\Delta y=\dfrac{(%s\times10^{-9})(1.5)}{0.30\times10^{-3}}=%s$ mm' % (sf(lam / nw * 1e9, 3), mm(dyw))))

lam, a, D = 520e-9, 0.26e-3, 1.3
dy = lam * D / a
Q.append(S2(2, r'波長 520 nm 的光照射縫距 0.26 mm 的雙縫，屏幕與雙縫相距 1.3 m。求中央亮紋一邊的第 2 條亮紋（中央亮紋不計算在內）與另一邊的第 3 條暗紋之間的距離。',
    r'Light of wavelength 520 nm falls on a double slit of slit separation 0.26 mm, and the screen is 1.3 m from the slits. Find the distance between the 2nd bright fringe on one side of the central fringe (not counting the central fringe) and the 3rd dark fringe on the other side.',
    r'$\Delta y=\dfrac{(520\times10^{-9})(1.3)}{0.26\times10^{-3}}=%s$ mm' % mm(dy, 2), r'$\Delta y=\dfrac{(520\times10^{-9})(1.3)}{0.26\times10^{-3}}=%s$ mm' % mm(dy, 2),
    r'距離 $=(2+2.5)\Delta y=%s$ mm' % mm(4.5 * dy, 3), r'Distance $=(2+2.5)\Delta y=%s$ mm' % mm(4.5 * dy, 3)))

a, D = 0.40e-3, 2.0
w = (700e-9 - 400e-9) * D / a
Q.append(S2(2, r'白光（波長由 400 nm 至 700 nm）照射縫距 0.40 mm 的雙縫，屏幕與雙縫相距 2.0 m。求中央亮紋一邊的第 1 級彩色條紋中，紫色（400 nm）與紅色（700 nm）亮紋中心之間的距離。',
    r'White light (wavelengths from 400 nm to 700 nm) falls on a double slit of slit separation 0.40 mm, and the screen is 2.0 m from the slits. In the first-order coloured fringe on one side of the central fringe, find the distance between the centres of the violet (400 nm) and red (700 nm) bright fringes.',
    r'$\Delta y_r-\Delta y_v=\dfrac{(700-400)\times10^{-9}\times2.0}{0.40\times10^{-3}}$', r'$\Delta y_r-\Delta y_v=\dfrac{(700-400)\times10^{-9}\times2.0}{0.40\times10^{-3}}$',
    r'$=%s$ mm' % mm(w, 2), r'$=%s$ mm' % mm(w, 2)))

D1 = 1.8 * 490 / 630
Q.append(S2(2, r'一套楊氏雙縫裝置用波長 490 nm 的光，屏幕與雙縫相距 1.8 m。若改用波長 630 nm 的光，雙縫不變，要得到相同的條紋間距，屏幕與雙縫應相距多遠？',
    r"A Young's double-slit set-up uses light of wavelength 490 nm with the screen 1.8 m from the slits. If light of wavelength 630 nm is used with the same double slit, how far should the screen be from the slits to obtain the same fringe separation?",
    r'$\lambda D$ 不變：$490\times1.8=630\times D^{\prime}$', r'$\lambda D$ is constant: $490\times1.8=630\times D^{\prime}$',
    r'$D^{\prime}=%s$ m' % sf(D1, 2), r'$D^{\prime}=%s$ m' % sf(D1, 2)))

l1 = 400 * 12 / 8
Q.append(S2(2, r'在同一套楊氏雙縫裝置中，用光 X 時，屏幕上一段 24.0 mm 的距離內剛好有 8 個條紋間距；改用波長 400 nm 的光時，同一段距離內剛好有 12 個條紋間距。求光 X 的波長。',
    r"In the same Young's double-slit set-up, a length of 24.0 mm on the screen contains exactly 8 fringe spacings with light X, and exactly 12 fringe spacings with light of wavelength 400 nm. Find the wavelength of light X.",
    r'$\Delta y_X=\dfrac{24.0}{8}=3.0$ mm，$\Delta y_{400}=\dfrac{24.0}{12}=2.0$ mm，$\Delta y\propto\lambda$', r'$\Delta y_X=\dfrac{24.0}{8}=3.0$ mm, $\Delta y_{400}=\dfrac{24.0}{12}=2.0$ mm, $\Delta y\propto\lambda$',
    r'$\lambda_X=400\times\dfrac{3.0}{2.0}=%s$ nm' % sf(l1, 3), r'$\lambda_X=400\times\dfrac{3.0}{2.0}=%s$ nm' % sf(l1, 3)))

Q.append(S2(2, r'在楊氏雙縫實驗中，光的波長為 500 nm，條紋間距為 2.0 mm。屏幕上一點 P 與兩條縫的程差為 2.25 $\mu$m。P 是亮紋還是暗紋？求 P 與中央亮紋的距離。',
    r"In a Young's double-slit experiment, the wavelength is 500 nm and the fringe separation is 2.0 mm. The path difference from the two slits to a point P on the screen is 2.25 $\mu$m. Is P a bright or dark fringe? Find the distance of P from the central fringe.",
    r'$\dfrac{2.25\times10^{-6}}{500\times10^{-9}}=4.5$，P 是暗紋（第 5 條）', r'$\dfrac{2.25\times10^{-6}}{500\times10^{-9}}=4.5$, so P is a dark fringe (the 5th)',
    r'距離 $=4.5\times2.0=%s$ mm' % sf(9.0, 2), r'Distance $=4.5\times2.0=%s$ mm' % sf(9.0, 2)))

n2 = 2.52 / 1.80
Q.append(S2(2, r'在楊氏雙縫實驗中，激光與雙縫之間是空氣。雙縫與屏幕之間是空氣時，條紋間距為 2.52 mm；把雙縫與屏幕之間注滿某透明液體後，條紋間距變為 1.80 mm。求液體的折射率。',
    r"In a Young's double-slit experiment, there is air between the laser and the double slit. With air between the slits and the screen, the fringe separation is 2.52 mm; after the space between the slits and the screen is filled with a transparent liquid, it becomes 1.80 mm. Find the refractive index of the liquid.",
    r'$\Delta y\propto\lambda$，$n=\dfrac{\lambda}{\lambda_l}=\dfrac{2.52}{1.80}$', r'$\Delta y\propto\lambda$, $n=\dfrac{\lambda}{\lambda_l}=\dfrac{2.52}{1.80}$',
    r'$n=%s$' % sf(n2, 3), r'$n=%s$' % sf(n2, 3)))

# ---- 難 ----
fac = 1.2 * 0.9 / 0.6
Q.append(S2(3, r'在楊氏雙縫實驗中，光的波長增加 20\%，雙縫與屏幕的距離減少 10\%，縫距減少 40\%。求條紋間距的百分比變化。',
    r"In a Young's double-slit experiment, the wavelength is increased by 20\%, the slit-to-screen distance is decreased by 10\% and the slit separation is decreased by 40\%. Find the percentage change in the fringe separation.",
    r'$\dfrac{\Delta y^{\prime}}{\Delta y}=\dfrac{1.20\times0.90}{0.60}$', r'$\dfrac{\Delta y^{\prime}}{\Delta y}=\dfrac{1.20\times0.90}{0.60}$',
    r'$=%s$，即增加 %s\%%' % (sf(fac, 2), sf((fac - 1) * 100, 2)), r'$=%s$, i.e. an increase of %s\%%' % (sf(fac, 2), sf((fac - 1) * 100, 2))))
assert abs(fac - 1.8) < 1e-12

f, nl, a, D = 5.0e14, 1.20, 0.36e-3, 1.8
lam_l = 3.0e8 / f / nl
dy = lam_l * D / a
Q.append(s(3, 3, 4, r'頻率為 $5.0\times10^{14}$ Hz 的激光在空氣中照射縫距 0.36 mm 的雙縫。雙縫與屏幕之間注滿折射率為 1.20 的液體，屏幕與雙縫相距 1.8 m。求條紋間距。（空氣中光速 $=3.0\times10^{8}$ m s$^{-1}$）',
    r'Laser light of frequency $5.0\times10^{14}$ Hz travels in air to a double slit of slit separation 0.36 mm. The space between the slits and the screen is filled with a liquid of refractive index 1.20, and the screen is 1.8 m from the slits. Find the fringe separation. (Speed of light in air $=3.0\times10^{8}$ m s$^{-1}$)',
    r'$\lambda=\dfrac{3.0\times10^{8}}{5.0\times10^{14}}=6.0\times10^{-7}$ m \quad 1A\\$\lambda_l=\dfrac{6.0\times10^{-7}}{1.20}=%s$ m \quad 1M\\$\Delta y=\dfrac{(%s)(1.8)}{0.36\times10^{-3}}=%s$ mm \quad 1A' % (sci(lam_l, 2), sci(lam_l, 2), mm(dy, 3)),
    r'$\lambda=\dfrac{3.0\times10^{8}}{5.0\times10^{14}}=6.0\times10^{-7}$ m \quad 1A\\$\lambda_l=\dfrac{6.0\times10^{-7}}{1.20}=%s$ m \quad 1M\\$\Delta y=\dfrac{(%s)(1.8)}{0.36\times10^{-3}}=%s$ mm \quad 1A' % (sci(lam_l, 2), sci(lam_l, 2), mm(dy, 3))))

pd = 2700
dk = [(k_, pd / (k_ + 0.5)) for k_ in range(0, 10) if 400 <= pd / (k_ + 0.5) <= 700]
assert [k_ for k_, _ in dk] == [4, 5, 6]
_lo, _hi = pd / (3 + 0.5), pd / (7 + 0.5)
assert _lo > 700 and _hi < 400
_w = [sf(x, 3) for _, x in dk]
Q.append(s(3, 3, 4, r'在楊氏雙縫實驗中以白光（波長由 400 nm 至 700 nm）作光源。屏幕上一點 Y 與兩條縫的程差為 2.70 $\mu$m。求在 Y 點發生相消干涉的所有可見光波長。',
    r"White light (wavelengths from 400 nm to 700 nm) is used in a Young's double-slit experiment. The path difference from the two slits to a point Y on the screen is 2.70 $\mu$m. Find all visible wavelengths for which destructive interference occurs at Y.",
    r'相消：$2700=(m+\frac{1}{2})\lambda$，$\lambda=\dfrac{2700}{m+0.5}$ nm \quad 1M\\$m=4$：$\lambda=%s$ nm；$m=5$：$\lambda=%s$ nm \quad 1A\\$m=6$：$\lambda=%s$ nm（$m=3$ 得 %s nm、$m=7$ 得 %s nm，都不可見）；共三個波長 \quad 1A' % (_w[0], _w[1], _w[2], sf(_lo, 3), sf(_hi, 3)),
    r'Destructive: $2700=(m+\frac{1}{2})\lambda$, $\lambda=\dfrac{2700}{m+0.5}$ nm \quad 1M\\$m=4$: $\lambda=%s$ nm; $m=5$: $\lambda=%s$ nm \quad 1A\\$m=6$: $\lambda=%s$ nm ($m=3$ gives %s nm and $m=7$ gives %s nm, both not visible); three wavelengths in all \quad 1A' % (_w[0], _w[1], _w[2], sf(_lo, 3), sf(_hi, 3))))

lam, a, D, W = 600e-9, 0.25e-3, 1.5, 30e-3
dy = lam * D / a
per = int((W / 2) // dy)
nb = 2 * per + 1
Q.append(s(3, 3, 4, r'波長 600 nm 的光照射縫距 0.25 mm 的雙縫，屏幕與雙縫相距 1.5 m。在屏幕上以中央亮紋中心為中點、闊 3.0 cm 的範圍內，共有多少條亮紋的中心？',
    r'Light of wavelength 600 nm falls on a double slit of slit separation 0.25 mm, and the screen is 1.5 m from the slits. Within a 3.0 cm wide region of the screen centred at the centre of the central fringe, how many bright-fringe centres are there?',
    r'$\Delta y=\dfrac{(600\times10^{-9})(1.5)}{0.25\times10^{-3}}=%s$ mm \quad 1M\\每邊 15 mm：$\dfrac{15}{%s}=%s$，每邊 %d 條 \quad 1M\\共 $2\times%d+1=%d$ 條 \quad 1A' % (mm(dy, 2), mm(dy, 2), sf(15e-3 / dy, 3), per, per, nb),
    r'$\Delta y=\dfrac{(600\times10^{-9})(1.5)}{0.25\times10^{-3}}=%s$ mm \quad 1M\\Each side 15 mm: $\dfrac{15}{%s}=%s$, so %d on each side \quad 1M\\Total $2\times%d+1=%d$ \quad 1A' % (mm(dy, 2), mm(dy, 2), sf(15e-3 / dy, 3), per, per, nb)))
assert nb == 9


# ---------------- 自我檢查 ----------------
def _selfcheck():
    from collections import Counter
    for opts, cor, let in CHECK:
        assert opts['ABCD'.index(let)] == cor, (opts, cor, let)
        assert len(set(opts)) == 4, opts
    for q in Q:
        assert q['topic'] in TOPICS
        if q['kind'] == 'MC':
            for k_ in ('opts', 'opts_zh', 'opts_en'):
                if k_ in q:
                    assert len(set(q[k_])) == 4, q[k_]
        if q['kind'] == 'SQ':
            assert 2 <= len(q['parts']) <= 4
            assert 2 <= sum(p_['marks'] for p_ in q['parts']) <= 8
        if q['kind'] == 'S':
            assert 2 <= q['marks'] <= 3
    kinds = Counter(q['kind'] for q in Q)
    assert kinds == {'MC': 50, 'SQ': 30, 'S': 20}, kinds
    diff = Counter(q['diff'] for q in Q)
    assert 25 <= diff[1] <= 35 and 45 <= diff[2] <= 55 and 15 <= diff[3] <= 25, diff
    ans = Counter(q['answer'] for q in Q if q['kind'] == 'MC')
    assert all(10 <= ans[x] <= 15 for x in 'ABCD'), ans
    return kinds, diff, ans


_SC = _selfcheck()
if __name__ == '__main__':
    print(_SC)
    sq_fig = sum(1 for q in Q if q['kind'] == 'SQ' and ('fig' in q or 'fig_zh' in q))
    print('SQ with fig', sq_fig, 'total fig', sum(1 for q in Q if 'fig' in q or 'fig_zh' in q))
