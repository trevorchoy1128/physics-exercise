# A5 新題（批次 A5-b3）：理想氣體物態方程（pV = nRT、摩爾數、分子數、單位換算）
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
from figlib import thermometer, bulb
import math

TOPICS = {'ideal': {'zh': '理想氣體物態方程', 'en': 'Ideal gas equation'}}
T = 'ideal'
R, NA = 8.31, 6.02e23
K0 = 273


# ---------------- 數字格式 ----------------
def sf(x, n=3):
    from decimal import Decimal, ROUND_HALF_UP
    if x == 0:
        return '0'
    neg = x < 0
    x = abs(float('%.12g' % x))
    e = math.floor(math.log10(x))
    d = n - 1 - e
    v = Decimal(repr(x)).quantize(Decimal(1).scaleb(-d), rounding=ROUND_HALF_UP)
    if v >= Decimal(10) ** (e + 1):
        d -= 1
        v = Decimal(repr(x)).quantize(Decimal(1).scaleb(-d), rounding=ROUND_HALF_UP)
    return ('−' if neg else '') + '%.*f' % (max(d, 0), v)


def sci(x, n=3):
    e = math.floor(math.log10(abs(x)))
    m = x / 10 ** e
    if float(sf(m, n)) >= 10:
        e += 1
        m = x / 10 ** e
    return r'%s\times10^{%d}' % (sf(m, n), e)


def nm(x, n=3):
    """數值：0.01 ≤ |x| < 10000 用普通寫法，否則用科學記數（含 $）。"""
    if x != 0 and (abs(x) < 0.01 or abs(x) >= 1e4):
        return '$%s$' % sci(x, n)
    return sf(x, n)


def u(x, unit, n=3):
    return '%s %s' % (nm(x, n), unit)


M3 = r'm$^{3}$'
MOL1 = r'mol$^{-1}$'
KGM3 = r'kg m$^{-3}$'
GZ = r'已知：$R=8.31$ J mol$^{-1}$ K$^{-1}$'
GE = r'Given: $R=8.31$ J mol$^{-1}$ K$^{-1}$'
GZN = r'已知：$R=8.31$ J mol$^{-1}$ K$^{-1}$，$N_A=6.02\times10^{23}$ mol$^{-1}$'
GEN = r'Given: $R=8.31$ J mol$^{-1}$ K$^{-1}$, $N_A=6.02\times10^{23}$ mol$^{-1}$'
NAZ = r'已知：$N_A=6.02\times10^{23}$ mol$^{-1}$'
NAE = r'Given: $N_A=6.02\times10^{23}$ mol$^{-1}$'


def gz(s, nA=False):
    return s + r'\\' + (GZN if nA else GZ)


def ge(s, nA=False):
    return s + r'\\' + (GEN if nA else GE)


# ---------------- 圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round,line join=round]'
END = r'\end{tikzpicture}'


def figs(fn, *a, **k):
    return {'fig_zh': fn('zh', *a, **k), 'fig_en': fn('en', *a, **k)}


def gauge(x, y, r=0.38, ang=60, lab=None):
    """壓強計（圓形錶面，指針）。"""
    b = r'\draw[fill=white,line width=0.7pt] (%.3f,%.3f) circle (%.3f);' % (x, y, r)
    for a in range(-30, 211, 30):
        c, s_ = math.cos(math.radians(a)), math.sin(math.radians(a))
        b += r'\draw[line width=0.3pt] (%.3f,%.3f) -- (%.3f,%.3f);' % (x + 0.78 * r * c, y + 0.78 * r * s_, x + 0.95 * r * c, y + 0.95 * r * s_)
    c, s_ = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    b += r'\draw[line width=0.8pt] (%.3f,%.3f) -- (%.3f,%.3f); \fill (%.3f,%.3f) circle (0.04);' % (x, y, x + 0.7 * r * c, y + 0.7 * r * s_, x, y)
    if lab:
        b += r'\node[right,inner sep=3pt,align=left] at (%.3f,%.3f) {%s};' % (x + r, y, lab)
    return b


def cylinder(L, gas, info=None, glab=True, gauge_on=True):
    """氣樽：樽身、樽頸、閥及壓強計。info：旁邊的資料（多行用 \\\\）。"""
    t = {'zh': '壓強計', 'en': 'pressure gauge'}[L]
    b = PIC
    b += r'\draw[line width=0.9pt,fill=gray!12,rounded corners=10pt] (0,0) rectangle (1.6,3.4);'
    b += r'\draw[line width=0.9pt,fill=gray!12] (0.55,3.4) -- (0.55,3.75) -- (1.05,3.75) -- (1.05,3.4);'
    b += r'\draw[line width=0.8pt,fill=white] (0.62,3.75) rectangle (0.98,4.05);'
    if gauge_on:
        b += r'\draw[line width=0.8pt] (0.98,3.9) -- (1.45,3.9);'
        b += gauge(1.8, 3.9, 0.35, 70, t if glab else None)
    b += r'\node[align=center] at (0.8,1.7) {%s};' % gas
    if info:
        b += r'\node[right,align=left] at (2.3,1.6) {%s};' % info
    return b + END


def cartridge(L):
    """二氧化碳氣彈（小鋼瓶，一端收窄）。"""
    t = {'zh': ('二氧化碳氣彈', '16 g 二氧化碳'), 'en': ('CO$_2$ cartridge', '16 g of CO$_2$')}[L]
    b = PIC
    b += r'\draw[line width=0.9pt,fill=gray!15,rounded corners=8pt] (0,0) rectangle (3.2,1.0);'
    b += r'\draw[line width=0.9pt,fill=gray!15] (3.2,0.3) -- (3.7,0.38) -- (3.7,0.62) -- (3.2,0.7);'
    b += r'\draw[line width=0.9pt,fill=gray!40] (3.7,0.42) rectangle (3.95,0.58);'
    b += r'\node at (1.6,0.5) {%s};' % t[1]
    b += r'\node[below,inner sep=4pt] at (1.9,0) {%s};' % t[0]
    return b + END


def syringe(L, info=None, th=True, sealed=True, gas=None, flask=False):
    """注射器（水平），氣體困在內；sealed：管口封住；flask：左邊接錐形瓶（產生氣體）；旁邊可放溫度計。"""
    tz = {'zh': {'gas': '空氣', 'seal': '封口', 'th': '溫度計', 'p': '活塞', 'fl': '鎂帶及稀酸'},
          'en': {'gas': 'air', 'seal': 'sealed', 'th': 'thermometer', 'p': 'plunger', 'fl': 'magnesium and dilute acid'}}[L]
    b = PIC
    b += r'\fill[gray!15] (0.4,0) rectangle (3.2,0.8);'
    b += r'\draw[line width=0.8pt] (0.4,0) -- (4.8,0) (0.4,0.8) -- (4.8,0.8) (0.4,0) -- (0.4,0.8);'
    b += r'\draw[line width=0.8pt] (0.4,0.3) -- (-0.1,0.3) (0.4,0.5) -- (-0.1,0.5);'
    if sealed:
        b += r'\fill (-0.25,0.22) rectangle (-0.1,0.58);'
        b += r'\node[below,inner sep=2pt] at (-0.17,0.2) {%s};' % tz['seal']
    if flask:
        b += r'\draw[line width=0.8pt] (-0.1,0.3) -- (-1.45,0.3) -- (-1.45,0.0) (-0.1,0.5) -- (-1.65,0.5) -- (-1.65,0.0);'
        b += r'\draw[line width=0.8pt,fill=gray!10] (-1.8,0.0) -- (-1.8,-0.4) -- (-2.6,-1.6) -- (-0.5,-1.6) -- (-1.3,-0.4) -- (-1.3,0.0);'
        b += r'\fill[gray!60] (-1.85,0.0) rectangle (-1.25,0.15);'
        b += r'\fill[gray!30] (-2.33,-1.2) -- (-0.77,-1.2) -- (-0.5,-1.6) -- (-2.6,-1.6) -- cycle;'
        b += r'\draw[line width=0.8pt] (-2.6,-1.6) -- (-0.5,-1.6);'
        b += r'\node[below,inner sep=3pt] at (-1.55,-1.6) {%s};' % tz['fl']
    for i in range(1, 9):
        x = 0.4 + i * 0.5
        b += r'\draw[line width=0.3pt] (%.2f,0.8) -- (%.2f,0.62);' % (x, x)
    b += r'\draw[line width=0.8pt,fill=gray!50] (3.2,0.02) rectangle (3.35,0.78);'
    b += r'\draw[line width=0.8pt] (3.35,0.4) -- (5.6,0.4); \draw[line width=0.8pt] (5.6,0.05) -- (5.6,0.75);'
    b += r'\node at (1.8,0.4) {%s};' % (gas or tz['gas'])
    b += r'\node[right,inner sep=3pt] at (5.6,0.4) {%s};' % tz['p']
    if th:
        b += thermometer(7.9, -0.35, length=1.9, level=0.45, label=tz['th'])
    if info:
        b += r'\node[below,align=center] at (2.6,-0.3) {%s};' % info
    return b + END


def table(rows, cw=1.55, hw=2.6, rh=0.62, hdr=True):
    """rows: [(標題, [值...]), ...] → 表格（第一列為表頭時加粗線）。"""
    ncol = len(rows[0][1]) + 1
    W = hw + (ncol - 1) * cw
    H = rh * len(rows)
    b = PIC + r'\draw (0,0) rectangle (%.2f,%.2f);' % (W, -H)
    for r_ in range(1, len(rows)):
        b += r'\draw%s (0,%.2f) -- (%.2f,%.2f);' % ('[line width=0.9pt]' if (hdr and r_ == 1) else '', -r_ * rh, W, -r_ * rh)
    for c in range(ncol - 1):
        x = hw + c * cw
        b += r'\draw (%.2f,0) -- (%.2f,%.2f);' % (x, x, -H)
    for r_, (h, vals) in enumerate(rows):
        y = -(r_ + 0.5) * rh
        b += r'\node at (%.2f,%.2f) {%s};' % (hw / 2, y, h)
        for c, v in enumerate(vals):
            b += r'\node at (%.2f,%.2f) {%s};' % (hw + (c + 0.5) * cw, y, v)
    return b + END


def tcol(rows, cws, rh=0.62):
    """以列為單位的表格：rows = [[c1,c2,...], ...]，第一列為表頭；cws 為各欄闊度。"""
    W = sum(cws)
    H = rh * len(rows)
    b = PIC + r'\draw (0,0) rectangle (%.2f,%.2f);' % (W, -H)
    for r_ in range(1, len(rows)):
        b += r'\draw%s (0,%.2f) -- (%.2f,%.2f);' % ('[line width=0.9pt]' if r_ == 1 else '', -r_ * rh, W, -r_ * rh)
    x = 0
    for c in cws[:-1]:
        x += c
        b += r'\draw (%.2f,0) -- (%.2f,%.2f);' % (x, x, -H)
    for r_, row in enumerate(rows):
        y = -(r_ + 0.5) * rh
        x = 0
        for c, v in zip(cws, row):
            b += r'\node at (%.2f,%.2f) {%s};' % (x + c / 2, y, v)
            x += c
    return b + END


def g(x):
    s = ('%.6f' % x).rstrip('0').rstrip('.')
    return s.replace('-', '−') if s not in ('-0', '') else '0'


def gr(lines, xmax, xmaj, ymax, ymaj, xlab, ylab, ymin=0, u_=0.9, minor=5, lets=(), dots=(), xtl=None, ytl=None):
    """方格線圖（正方形格）。lines: [([(x,y),...], 選項)]；lets: [(x,y,字,位置)]。"""
    nx, ny = round(xmax / xmaj), round((ymax - ymin) / ymaj)
    X = lambda v: v / xmaj * u_
    Y = lambda v: (v - ymin) / ymaj * u_
    s_ = u_ / minor
    b = PIC
    b += r'\draw[gray!35,line width=0.2pt,step=%.4f] (0,0) grid (%.4f,%.4f);' % (s_, nx * u_, ny * u_)
    b += r'\draw[gray!70,line width=0.35pt,step=%.4f] (0,0) grid (%.4f,%.4f);' % (u_, nx * u_, ny * u_)
    b += r'\draw[-{Stealth[length=2mm]}] (0,0) -- (%.3f,0);' % (nx * u_ + 0.5)
    b += r'\node[below,inner sep=2pt] at (%.3f,-0.55) {%s};' % (nx * u_ / 2, xlab)
    b += r'\draw[-{Stealth[length=2mm]}] (0,0) -- (0,%.3f) node[above] {%s};' % (ny * u_ + 0.45, ylab)
    for i in range(1, nx + 1):
        b += r'\draw (%.3f,0) -- ++(0,-0.08) node[below] {%s};' % (i * u_, (xtl or g)(i * xmaj))
    for j in range(1, ny + 1):
        b += r'\draw (0,%.3f) -- ++(-0.08,0) node[left] {%s};' % (j * u_, (ytl or g)(ymin + j * ymaj))
    if ymin == 0:
        b += r'\node[below left] at (0,0) {0};'
    else:
        b += r'\node[left] at (-0.08,0) {%s}; \node[below] at (0,-0.08) {0};' % g(ymin)
    for pts, opt in lines:
        b += r'\draw[%s] %s;' % (opt, ' -- '.join('(%.3f,%.3f)' % (X(x), Y(y)) for x, y in pts))
    for x, y in dots:
        b += r'\fill (%.3f,%.3f) circle (1.5pt);' % (X(x), Y(y))
    for x, y, t_, pos in lets:
        b += r'\node[%s,inner sep=2pt,fill=white] at (%.3f,%.3f) {%s};' % (pos, X(x), Y(y), t_)
    return b + END


def panels(curves, xl, yl, tags='ABCD', w=2.4, h=1.7, xneg=False):
    """四幅小略圖（2×2），標 A B C D。curves: 每幅一列 [(x,y),...]（0–1 的比例坐標）。xneg：橫軸由負值開始（原點在中間）。"""
    b = PIC
    for k, pts in enumerate(curves):
        ox = (k % 2) * (w + 1.7)
        oy = -(k // 2) * (h + 1.3)
        x0 = ox + (w * 0.55 if xneg else 0)
        b += r'\draw[-{Stealth[length=1.6mm]}] (%.3f,%.3f) -- (%.3f,%.3f) node[below,font=\footnotesize] {%s};' % (ox, oy, ox + w + 0.3, oy, xl)
        b += r'\draw[-{Stealth[length=1.6mm]}] (%.3f,%.3f) -- (%.3f,%.3f) node[left,font=\footnotesize] {%s};' % (x0, oy, x0, oy + h + 0.3, yl)
        b += r'\node[below left,font=\footnotesize,inner sep=1.5pt] at (%.3f,%.3f) {0};' % (x0, oy)
        b += r'\draw[thick] %s;' % ' -- '.join('(%.3f,%.3f)' % (ox + x * w, oy + y * h) for x, y in pts)
        b += r'\node[font=\bfseries] at (%.3f,%.3f) {%s};' % (ox + w / 2, oy - 0.5, tags[k])
    return b + END


def box(x, y, w, h, gas, info, lab):
    b = r'\draw[line width=0.9pt,fill=gray!10] (%.3f,%.3f) rectangle (%.3f,%.3f);' % (x, y, x + w, y + h)
    b += r'\node[align=center] at (%.3f,%.3f) {%s};' % (x + w / 2, y + h / 2, gas)
    b += r'\node[above,font=\bfseries] at (%.3f,%.3f) {%s};' % (x + w / 2, y + h, lab)
    if info:
        b += r'\node[below,align=center] at (%.3f,%.3f) {%s};' % (x + w / 2, y - 0.05, info)
    return b


def two_boxes(L, gx, ix, gy, iy, wx=1.8, wy=1.8, hx=1.6, hy=1.6, tags=('X', 'Y')):
    b = PIC + box(0, 0, wx, hx, gx, ix, tags[0]) + box(wx + 1.6, 0, wy, hy, gy, iy, tags[1])
    return b + END


def flasks(L, ix, iy, valve=True, th=None, lab=('X', 'Y')):
    """兩個燒瓶以管連接，中間有活栓。瓶內標 X、Y；ix、iy 寫在瓶下。th：('水浴文字X','水浴文字Y') 時畫水浴及溫度計。"""
    tz = {'zh': {'v': '活栓'}, 'en': {'v': 'tap'}}[L]
    b = PIC
    for k, (cx, info) in enumerate(((0.0, ix), (4.2, iy))):
        b += r'\draw[line width=0.8pt,fill=gray!10] (%.3f,1.38) arc[start angle=74,end angle=-254,radius=0.9];' % (cx + 0.25)
        b += r'\draw[line width=0.8pt] (%.3f,1.38) -- (%.3f,1.9) (%.3f,1.38) -- (%.3f,1.9);' % (cx + 0.25, cx + 0.25, cx - 0.25, cx - 0.25)
        b += r'\node[font=\bfseries] at (%.3f,0.52) {%s};' % (cx, lab[k])
        if th:
            b += r'\draw[line width=0.7pt] (%.3f,1.05) -- (%.3f,-0.75) -- (%.3f,-0.75) -- (%.3f,1.05);' % (cx - 1.35, cx - 1.35, cx + 1.35, cx + 1.35)
            b += r'\draw[gray,line width=0.4pt] (%.3f,0.9) -- (%.3f,0.9);' % (cx - 1.35, cx - 0.93)
            b += r'\draw[gray,line width=0.4pt] (%.3f,0.9) -- (%.3f,0.9);' % (cx + 0.93, cx + 1.05)
            b += thermometer(cx + 1.15, -0.5, length=2.3, level=0.35 + 0.35 * k)
            b += r'\node[below,align=center] at (%.3f,-0.8) {%s};' % (cx, th[k] + ((r'\\' + info) if info else ''))
        elif info:
            b += r'\node[below,align=center] at (%.3f,-0.42) {%s};' % (cx, info)
    b += r'\draw[line width=0.8pt] (-0.25,1.9) -- (-0.25,2.4) -- (4.45,2.4) -- (4.45,1.9);'
    b += r'\draw[line width=0.8pt] (0.25,1.9) -- (0.25,2.1) -- (3.95,2.1) -- (3.95,1.9);'
    if valve:
        b += r'\draw[line width=0.8pt,fill=white] (2.1,2.25) circle (0.22); \draw[line width=1.2pt] (2.1,2.0) -- (2.1,2.5);'
        b += r'\node[above,inner sep=3pt] at (2.1,2.47) {%s};' % tz['v']
    return b + END


def flask_th(L, gas, info=None, th=True):
    """單一密封燒瓶（加塞），塞上插溫度計；氣體名稱及資料寫在右邊。"""
    b = PIC
    b += r'\draw[line width=0.8pt,fill=gray!10] (0.25,1.38) arc[start angle=74,end angle=-254,radius=0.9];'
    b += r'\draw[line width=0.8pt,fill=gray!10] (0.25,1.38) -- (0.25,2.0) -- (-0.25,2.0) -- (-0.25,1.38);'
    b += r'\fill[gray!70] (-0.3,1.8) rectangle (0.3,2.15);'
    if th:
        b += thermometer(0.0, 0.1, length=2.75, level=0.4)
    b += r'\node[right,align=left] at (1.15,0.5) {%s%s};' % (gas, ('\\\\' + info) if info else '')
    return b + END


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


def P(marks, lines, zh, en, ms_zh, ms_en, mark, **kw):
    d = {'marks': marks, 'lines': lines, 'zh': zh, 'en': en, 'ms_zh': ms_zh, 'ms_en': ms_en, 'mark': mark}
    d.update(kw)
    return d


def s(diff, marks, lines, zh, en, ans_zh, ans_en, **kw):
    d = {'kind': 'S', 'diff': diff, 'topic': T, 'marks': marks, 'lines': lines, 'zh': zh, 'en': en,
         'ans_zh': ans_zh, 'ans_en': ans_en}
    d.update(kw)
    return d


def close(a, b, tol=1e-9):
    return abs(a - b) <= tol * max(abs(a), abs(b), 1e-300)


Q = []

# =====================================================================
# MC（50）
# =====================================================================
# MC1 易：L → m3
Q.append(mc(1,
    r'一個暖水壺的容量為 1.8 L。以 m$^{3}$ 表示，這容量是多少？（1 L = 1000 cm$^{3}$）',
    r'The capacity of a vacuum flask is 1.8 L. What is this capacity in m$^{3}$? (1 L = 1000 cm$^{3}$)',
    r'$1.8\times10^{-3}$ m$^{3}$', [r'$1.8\times10^{-6}$ m$^{3}$', r'$1.8\times10^{-2}$ m$^{3}$', r'$1.8\times10^{3}$ m$^{3}$'], 'A',
    r'1 L = 1000 cm$^{3}$ = $10^{-3}$ m$^{3}$，所以 1.8 L = $1.8\times10^{-3}$ m$^{3}$。B：把 1.8 L 當作 1.8 cm$^{3}$ 換算；C：以為 1 m$^{3}$ = 100 L；D：乘了 1000 而不是除以 1000。',
    r'1 L = 1000 cm$^{3}$ = $10^{-3}$ m$^{3}$, so 1.8 L = $1.8\times10^{-3}$ m$^{3}$. B: 1.8 L treated as 1.8 cm$^{3}$; C: taking 1 m$^{3}$ = 100 L; D: multiplying by 1000 instead of dividing.'))

# MC2 易：N → n
N_ = 1.5e24
n_ = N_ / NA
Q.append(mc(1,
    r'一瓶氨氣含有 $1.5\times10^{24}$ 個氨分子。瓶內氨氣有多少摩爾？' + r'\\' + NAZ,
    r'A bottle contains $1.5\times10^{24}$ ammonia molecules. How many moles of ammonia are there in the bottle?' + r'\\' + NAE,
    sf(n_) + ' mol', [sf(NA / N_) + ' mol', r'$%s$ mol' % sci(N_ * NA), r'$%s$ mol' % sci(1 / NA)], 'B',
    r'$n=\dfrac{N}{N_A}=\dfrac{1.5\times10^{24}}{6.02\times10^{23}}=%s$ mol。A：把 $N_A$ 除以 $N$；C：把 $N$ 乘以 $N_A$；D：只計算了 $\dfrac{1}{N_A}$。' % sf(n_),
    r'$n=\dfrac{N}{N_A}=\dfrac{1.5\times10^{24}}{6.02\times10^{23}}=%s$ mol. A: $N_A$ divided by $N$; C: $N$ multiplied by $N_A$; D: only $\dfrac{1}{N_A}$ is calculated.' % sf(n_)))

# MC3 易：質量 → N
m_, M_ = 9.0, 18
N_ = m_ / M_ * NA
Q.append(mc(1,
    r'水蒸氣的摩爾質量為 18 g mol$^{-1}$。9.0 g 水蒸氣含有多少個水分子？' + r'\\' + NAZ,
    r'The molar mass of water vapour is 18 g mol$^{-1}$. How many water molecules are there in 9.0 g of water vapour?' + r'\\' + NAE,
    '$%s$' % sci(N_), ['$%s$' % sci(9.0 / 0.018 * NA), '$%s$' % sci(18 / 9.0 * NA), '$%s$' % sci(9.0 * NA)], 'C',
    r'$n=\dfrac{m}{M}=\dfrac{9.0}{18}=0.50$ mol，$N=nN_A=0.50\times6.02\times10^{23}=%s$。A：$m$ 用 g、$M$ 用 kg mol$^{-1}$（0.018），單位不一致；B：把 $M$ 除以 $m$；D：把質量（g）當作摩爾數。' % sci(N_),
    r'$n=\dfrac{m}{M}=\dfrac{9.0}{18}=0.50$ mol, $N=nN_A=0.50\times6.02\times10^{23}=%s$. A: $m$ in g but $M$ in kg mol$^{-1}$ (0.018), inconsistent units; B: $M$ divided by $m$; D: the mass in g is taken as the number of moles.' % sci(N_)))

# MC4 易：°C 未轉 K
n_, V_, th = 0.50, 0.012, 27
p_ = n_ * R * (th + K0) / V_
Q.append(mc(1,
    gz(r'一個容積 0.012 m$^{3}$ 的密封容器載有 0.50 mol 理想氣體，溫度為 27 °C。氣體的壓強是多少？'),
    ge(r'A sealed container of volume 0.012 m$^{3}$ contains 0.50 mol of an ideal gas at 27 °C. What is the pressure of the gas?'),
    r'$%s$ Pa' % sci(p_), [r'$%s$ Pa' % sci(n_ * R * th / V_), r'$%s$ Pa' % sci(n_ * R * (th + K0) / 12), r'$%s$ Pa' % sci(n_ * R * (th + K0) / 1.2e-5)], 'D',
    r'$T=27+273=300$ K，$p=\dfrac{nRT}{V}=\dfrac{0.50\times8.31\times300}{0.012}=%s$ Pa。A：溫度用了 27 °C；B：把體積當作 12；C：把 0.012 m$^{3}$ 錯誤換算成 $1.2\times10^{-5}$ m$^{3}$。' % sci(p_),
    r'$T=27+273=300$ K, $p=\dfrac{nRT}{V}=\dfrac{0.50\times8.31\times300}{0.012}=%s$ Pa. A: 27 °C used as the temperature; B: the volume taken as 12; C: 0.012 m$^{3}$ wrongly converted to $1.2\times10^{-5}$ m$^{3}$.' % sci(p_)))

# MC5 易：R 的單位
Q.append(mc(1,
    r'普適氣體常數 $R$ 的單位是 J mol$^{-1}$ K$^{-1}$。下列哪一項與這單位相同？',
    r'The unit of the universal gas constant $R$ is J mol$^{-1}$ K$^{-1}$. Which of the following is equivalent to this unit?',
    r'Pa m$^{3}$ mol$^{-1}$ K$^{-1}$', [r'Pa m$^{-3}$ mol$^{-1}$ K$^{-1}$', r'N m$^{-2}$ mol$^{-1}$ K$^{-1}$', r'Pa m$^{3}$ mol K$^{-1}$'], 'A',
    r'$R=\dfrac{pV}{nT}$，單位為 Pa m$^{3}$ mol$^{-1}$ K$^{-1}$；而 Pa m$^{3}$ = N m$^{-2}$ $\times$ m$^{3}$ = N m = J。B：體積的指數錯；C：N m$^{-2}$ 是 Pa，漏了體積；D：mol 的指數錯。',
    r'$R=\dfrac{pV}{nT}$, so its unit is Pa m$^{3}$ mol$^{-1}$ K$^{-1}$; and Pa m$^{3}$ = N m$^{-2}$ $\times$ m$^{3}$ = N m = J. B: wrong power of volume; C: N m$^{-2}$ is Pa, the volume is missing; D: wrong power of mol.'))

# MC6 易：判斷題（單位）
Q.append(mc(1,
    r'一名學生用 $pV=nRT$ 計算氣體的摩爾數。下列哪些是正確的做法？\\(1) 壓強以 Pa 為單位。\\(2) 體積以 m$^{3}$ 為單位。\\(3) 溫度可以用攝氏度（°C）代入。',
    r'A student uses $pV=nRT$ to calculate the number of moles of a gas. Which of the following are correct practices?\\(1) The pressure is in Pa.\\(2) The volume is in m$^{3}$.\\(3) The temperature may be substituted in degrees Celsius (°C).',
    st('12'), [st('1'), st('13'), st('123')], 'B',
    r'$R=8.31$ J mol$^{-1}$ K$^{-1}$ 是以 SI 單位表示，所以 $p$ 要用 Pa、$V$ 要用 m$^{3}$，而 $T$ 必須是絕對溫度（K）。(3) 錯。',
    r'$R=8.31$ J mol$^{-1}$ K$^{-1}$ is in SI units, so $p$ must be in Pa, $V$ in m$^{3}$, and $T$ must be the absolute temperature (K). (3) is wrong.'))

# MC7 易：同 p、T、V → 同分子數
Q.append(mc(1,
    r'在相同的溫度及壓強下，一個 2.0 L 的氣球載有氦氣，另一個 2.0 L 的氣球載有氧氣。氦氣的分子數目與氧氣的分子數目之比是多少？（一摩爾氦的質量 = 4 g；一摩爾氧氣的質量 = 32 g）',
    r'At the same temperature and pressure, a 2.0 L balloon contains helium and another 2.0 L balloon contains oxygen. What is the ratio of the number of helium molecules to the number of oxygen molecules? (mass of one mole of helium = 4 g; mass of one mole of oxygen = 32 g)',
    '1 : 1', ['1 : 8', '8 : 1', '1 : 16'], 'C',
    r'$n=\dfrac{pV}{RT}$：$p$、$V$、$T$ 都相同，所以摩爾數相同，分子數也相同（1 : 1），與氣體種類無關。A、B、D：錯誤地用了摩爾質量計算分子數；摩爾質量只影響氣體的質量，不影響分子數。',
    r'$n=\dfrac{pV}{RT}$: $p$, $V$ and $T$ are the same, so the numbers of moles, and hence molecules, are equal (1 : 1), whatever the gas. A, B, D: the molar masses are wrongly used to find the numbers of molecules; they affect the mass of the gas, not the number of molecules.'))

# MC8 易：pV–T 線圖
_c = [[(0, 0.5), (1, 0.5)], [(0, 0.35), (1, 0.95)], [(0.08, 0.95), (0.2, 0.5), (0.4, 0.28), (0.7, 0.17), (1, 0.12)], [(0, 0), (1, 0.9)]]
Q.append(mc(1,
    r'一定質量的理想氣體，其溫度 $T$（以 K 計）被改變。下列哪一幅線圖最能表示 $pV$ 怎樣隨 $T$ 改變？（$p$：壓強；$V$：體積）',
    r'The absolute temperature $T$ of a fixed mass of an ideal gas is varied. Which graph best shows how $pV$ varies with $T$? ($p$: pressure; $V$: volume)',
    'D', ['A', 'B', 'C'], 'D',
    r'$pV=nRT$，$n$ 和 $R$ 不變，所以 $pV\propto T$：線圖是一條穿過原點的直線，即 D。A 表示 $pV$ 不變（只在定溫時成立）；B 的截距不為零；C 表示 $pV$ 與 $T$ 成反比。',
    r'$pV=nRT$ with $n$ and $R$ constant, so $pV\propto T$: a straight line through the origin, i.e. D. A shows $pV$ constant (only at constant temperature); B has a non-zero intercept; C shows $pV$ inversely proportional to $T$.',
    fig=panels(_c, '$T$ / K', '$pV$')))

# MC9 易：1 mol 在 0 °C 的體積
V_ = 1.00 * R * 273 / 1.01e5
Q.append(mc(1,
    gz(r'1.00 mol 理想氣體在 0 °C 及 $1.01\times10^{5}$ Pa 下所佔的體積是多少？'),
    ge(r'What is the volume occupied by 1.00 mol of an ideal gas at 0 °C and $1.01\times10^{5}$ Pa?'),
    sf(V_ * 1e3) + ' L', [sf(V_ * 1e3) + r' m$^{3}$', sf(V_ * 1e2) + ' L', sf(V_) + ' L'], 'A',
    r'$V=\dfrac{nRT}{p}=\dfrac{1.00\times8.31\times273}{1.01\times10^{5}}=%s$ m$^{3}$ = %s L。B：答案的單位錯（應為 L）；C、D：m$^{3}$ 與 L 的換算錯。' % (sf(V_), sf(V_ * 1e3)),
    r'$V=\dfrac{nRT}{p}=\dfrac{1.00\times8.31\times273}{1.01\times10^{5}}=%s$ m$^{3}$ = %s L. B: wrong unit (it should be L); C, D: wrong conversion between m$^{3}$ and L.' % (sf(V_), sf(V_ * 1e3))))

# MC10 易：令壓強加倍
Q.append(mc(1,
    r'一個容器內載有一定質量的理想氣體。下列哪一項改變會令氣體的壓強加倍？',
    r'A container holds a fixed mass of an ideal gas. Which of the following changes would double the pressure of the gas?',
    ('體積不變，把絕對溫度由 300 K 升至 600 K', 'Keeping the volume constant, raise the absolute temperature from 300 K to 600 K'),
    [('體積不變，把溫度由 20 °C 升至 40 °C', 'Keeping the volume constant, raise the temperature from 20 °C to 40 °C'),
     ('溫度不變，把體積加倍', 'Keeping the temperature constant, double the volume'),
     ('體積不變，放走一半氣體，再把絕對溫度加倍', 'Keeping the volume constant, let out half of the gas and then double the absolute temperature')], 'B',
    r'$p=\dfrac{nRT}{V}$。B：$T$（K）加倍、$n$、$V$ 不變，$p$ 加倍。A：20 °C 至 40 °C 只是 293 K 至 313 K，$p$ 只增加約 7\%；C：$V$ 加倍，$p$ 減半；D：$n$ 減半而 $T$ 加倍，$p$ 不變。',
    r'$p=\dfrac{nRT}{V}$. B: $T$ (in K) doubles with $n$ and $V$ constant, so $p$ doubles. A: 20 °C to 40 °C is only 293 K to 313 K, so $p$ rises by about 7\%; C: doubling $V$ halves $p$; D: $n$ halves while $T$ doubles, so $p$ is unchanged.'))

# MC11 易：一個分子的質量
m1 = 0.028 / NA
Q.append(mc(1,
    r'一摩爾氮氣的質量為 $28\times10^{-3}$ kg。一個氮分子的質量是多少？' + r'\\' + NAZ,
    r'The mass of one mole of nitrogen is $28\times10^{-3}$ kg. What is the mass of one nitrogen molecule?' + r'\\' + NAE,
    r'$%s$ kg' % sci(m1), [r'$%s$ kg' % sci(28 / NA), r'$%s$ kg' % sci(0.028 * NA), r'$%s$ kg' % sci(NA / 0.028)], 'C',
    r'$m=\dfrac{M}{N_A}=\dfrac{28\times10^{-3}}{6.02\times10^{23}}=%s$ kg。A：用了 28 g 卻以 kg 作單位；B：把 $M$ 乘以 $N_A$；D：把 $N_A$ 除以 $M$。' % sci(m1),
    r'$m=\dfrac{M}{N_A}=\dfrac{28\times10^{-3}}{6.02\times10^{23}}=%s$ kg. A: 28 (in g) used with the unit kg; B: $M$ multiplied by $N_A$; D: $N_A$ divided by $M$.' % sci(m1)))

# MC12 易：足球內空氣摩爾數
p_, V_, th = 1.8e5, 5.0e-3, 20
n_ = p_ * V_ / (R * (th + K0))
Q.append(mc(1,
    gz(r'一個足球的容積為 5.0 L，球內空氣的壓強為 $1.8\times10^{5}$ Pa，溫度為 20 °C。球內空氣有多少摩爾？'),
    ge(r'A football has a volume of 5.0 L. The air inside is at a pressure of $1.8\times10^{5}$ Pa and a temperature of 20 °C. How many moles of air are there in the football?'),
    sf(n_) + ' mol', [sf(p_ * V_ / (R * th)) + ' mol', sf(p_ * 5.0 / (R * (th + K0))) + ' mol', sf(p_ * 5.0 / (R * th)) + ' mol'], 'D',
    r'$n=\dfrac{pV}{RT}=\dfrac{(1.8\times10^{5})(5.0\times10^{-3})}{8.31\times293}=%s$ mol。A：溫度用了 20 °C；B：體積未由 L 轉為 m$^{3}$；C：兩個錯誤都犯了。' % sf(n_),
    r'$n=\dfrac{pV}{RT}=\dfrac{(1.8\times10^{5})(5.0\times10^{-3})}{8.31\times293}=%s$ mol. A: 20 °C used as the temperature; B: the volume not converted from L to m$^{3}$; C: both mistakes.' % sf(n_)))

# MC13 易：冰格 −18 °C
n_, V_, th = 0.040, 1.0e-3, -18
p_ = n_ * R * (th + K0) / V_
Q.append(mc(1,
    gz(r'一個 1.0 L 的密封膠盒放在 −18 °C 的冰格內，盒內有 0.040 mol 空氣。盒內空氣的壓強是多少？（假設膠盒的容積不變）'),
    ge(r'A sealed 1.0 L plastic box containing 0.040 mol of air is placed in a freezer at −18 °C. What is the pressure of the air in the box? (Assume the volume of the box is constant.)'),
    r'$%s$ Pa' % sci(p_), [r'$%s$ Pa' % sci(n_ * R * 18 / V_), r'%s Pa' % sf(n_ * R * (th + K0) / 1.0), r'$%s$ Pa' % sci(n_ * R * (th + K0) / 1e-6)], 'A',
    r'$T=-18+273=255$ K，$p=\dfrac{nRT}{V}=\dfrac{0.040\times8.31\times255}{1.0\times10^{-3}}=%s$ Pa。B：溫度用了 18（忽略負號亦未轉 K）；C：體積未轉為 m$^{3}$；D：把 1.0 L 當作 1.0 cm$^{3}$。' % sci(p_),
    r'$T=-18+273=255$ K, $p=\dfrac{nRT}{V}=\dfrac{0.040\times8.31\times255}{1.0\times10^{-3}}=%s$ Pa. B: 18 used as the temperature (sign ignored and not converted to K); C: the volume not converted to m$^{3}$; D: 1.0 L taken as 1.0 cm$^{3}$.' % sci(p_)))

# MC14 易：N 的表達式
Q.append(mc(1,
    r'某理想氣體的壓強為 $p$、體積為 $V$、絕對溫度為 $T$。以普適氣體常數 $R$ 及阿伏加德羅常數 $N_A$ 表示，氣體分子的數目 $N$ 是多少？',
    r'An ideal gas has pressure $p$, volume $V$ and absolute temperature $T$. In terms of the universal gas constant $R$ and the Avogadro constant $N_A$, what is the number of gas molecules $N$?',
    r'$\dfrac{pVN_A}{RT}$', [r'$\dfrac{pV}{RTN_A}$', r'$\dfrac{RTN_A}{pV}$', r'$\dfrac{pVR}{N_AT}$'], 'B',
    r'$n=\dfrac{pV}{RT}$，$N=nN_A=\dfrac{pVN_A}{RT}$。A：把 $n$ 除以 $N_A$；C：把 $n$ 倒轉；D：$R$ 與 $N_A$ 的位置錯。',
    r'$n=\dfrac{pV}{RT}$ and $N=nN_A=\dfrac{pVN_A}{RT}$. A: $n$ divided by $N_A$; C: $n$ inverted; D: $R$ and $N_A$ in the wrong places.'))

# MC15 易：加入氣體
Q.append(mc(1,
    r'一個剛性容器內有 0.20 mol 氣體，壓強為 50 kPa。再把 0.30 mol 同種氣體泵入容器，溫度保持不變。容器內氣體的新壓強是多少？',
    r'A rigid container holds 0.20 mol of a gas at a pressure of 50 kPa. Another 0.30 mol of the same gas is pumped into the container, with the temperature kept constant. What is the new pressure of the gas in the container?',
    '125 kPa', ['75.0 kPa', '20.0 kPa', '33.3 kPa'], 'C',
    r'$V$、$T$ 不變，$p\propto n$：$p^{\prime}=50\times\dfrac{0.20+0.30}{0.20}=125$ kPa。A：只用了加入的 0.30 mol（$50\times\dfrac{0.30}{0.20}$）；B：比例倒轉（$50\times\dfrac{0.20}{0.50}$）；D：$50\times\dfrac{0.20}{0.30}$。',
    r'With $V$ and $T$ constant, $p\propto n$: $p^{\prime}=50\times\dfrac{0.20+0.30}{0.20}=125$ kPa. A: only the added 0.30 mol used ($50\times\dfrac{0.30}{0.20}$); B: ratio inverted ($50\times\dfrac{0.20}{0.50}$); D: $50\times\dfrac{0.20}{0.30}$.'))

# MC16 中：光管內氖原子數
p_, V_, T_ = 400, 200e-6, 300
N_ = p_ * V_ * NA / (R * T_)
Q.append(mc(2,
    gz(r'一支霓虹光管內載有 200 cm$^{3}$ 氖氣，壓強為 400 Pa，溫度為 300 K。光管內約有多少個氖原子？（每個氖分子只有一個原子）', True),
    ge(r'A neon tube contains 200 cm$^{3}$ of neon at a pressure of 400 Pa and a temperature of 300 K. Approximately how many neon atoms are there in the tube? (Each neon molecule is a single atom.)', True),
    r'$%s$' % sci(N_), [r'$%s$' % sci(p_ * 200 * NA / (R * T_)), r'$%s$' % sci(p_ * V_ / (R * T_)), r'$%s$' % sci(p_ * 200e-9 * NA / (R * T_))], 'A',
    r'$N=\dfrac{pVN_A}{RT}=\dfrac{400\times(200\times10^{-6})\times6.02\times10^{23}}{8.31\times300}=%s$。B：體積未由 cm$^{3}$ 轉為 m$^{3}$；C：只計算了摩爾數；D：把 1 cm$^{3}$ 錯當作 $10^{-9}$ m$^{3}$。' % sci(N_),
    r'$N=\dfrac{pVN_A}{RT}=\dfrac{400\times(200\times10^{-6})\times6.02\times10^{23}}{8.31\times300}=%s$. B: volume not converted from cm$^{3}$ to m$^{3}$; C: only the number of moles calculated; D: 1 cm$^{3}$ wrongly taken as $10^{-9}$ m$^{3}$.' % sci(N_)))

# MC17 中：汽水瓶頂部 CO2 質量
p_, V_, th, M_ = 3.5e5, 40e-6, 5, 44e-3
n_ = p_ * V_ / (R * (th + K0))
m_ = n_ * M_
Q.append(mc(2,
    gz(r'一瓶未開的汽水，瓶頂有 40 cm$^{3}$ 二氧化碳，壓強為 $3.5\times10^{5}$ Pa。汽水放在 5 °C 的雪櫃內。瓶頂二氧化碳的質量約是多少？（一摩爾二氧化碳的質量 = $44\times10^{-3}$ kg）'),
    ge(r'In an unopened bottle of soda, the space at the top contains 40 cm$^{3}$ of carbon dioxide at a pressure of $3.5\times10^{5}$ Pa. The bottle is kept in a refrigerator at 5 °C. What is the approximate mass of the carbon dioxide in this space? (mass of one mole of carbon dioxide = $44\times10^{-3}$ kg)'),
    sf(m_ * 1e3) + ' g', [sf(p_ * V_ / (R * th) * M_ * 1e3) + ' g', r'$%s$ g' % sci(m_), r'$%s$ g' % sci(m_ * 1e9)], 'B',
    r'$n=\dfrac{pV}{RT}=\dfrac{(3.5\times10^{5})(40\times10^{-6})}{8.31\times278}=%s$ mol；$m=nM=%s$ kg $=%s$ g。A：溫度用了 5 °C；C：答案以 kg 計卻寫成 g；D：體積未轉為 m$^{3}$。' % (sci(n_), sci(m_), sf(m_ * 1e3)),
    r'$n=\dfrac{pV}{RT}=\dfrac{(3.5\times10^{5})(40\times10^{-6})}{8.31\times278}=%s$ mol; $m=nM=%s$ kg $=%s$ g. A: 5 °C used as the temperature; C: the value in kg written with the unit g; D: the volume not converted to m$^{3}$.' % (sci(n_), sci(m_), sf(m_ * 1e3))))

# MC18 中：籃球內空氣質量
p_, V_, th, M_ = 1.6e5, 7.1e-3, 25, 29e-3
n_ = p_ * V_ / (R * (th + K0))
m_ = n_ * M_
Q.append(mc(2,
    gz(r'一個籃球的容積為 7.1 L，球內空氣的壓強為 $1.6\times10^{5}$ Pa，溫度為 25 °C。球內空氣的質量是多少？（一摩爾空氣的質量 = $29\times10^{-3}$ kg）'),
    ge(r'A basketball has a volume of 7.1 L. The air inside is at a pressure of $1.6\times10^{5}$ Pa and a temperature of 25 °C. What is the mass of the air in the basketball? (mass of one mole of air = $29\times10^{-3}$ kg)'),
    sf(m_ * 1e3) + ' g', [sf(p_ * V_ / (R * th) * M_ * 1e3) + ' g', sf(m_ * 1e3) + ' kg', sf(n_) + ' g'], 'C',
    r'$n=\dfrac{(1.6\times10^{5})(7.1\times10^{-3})}{8.31\times298}=%s$ mol；$m=nM=%s\times0.029=%s$ kg $=%s$ g。A：溫度用了 25 °C；B：體積用了 7.1（未轉 m$^{3}$），答案大了 1000 倍；D：把摩爾數當作質量。' % (sf(n_), sf(n_), sf(m_), sf(m_ * 1e3)),
    r'$n=\dfrac{(1.6\times10^{5})(7.1\times10^{-3})}{8.31\times298}=%s$ mol; $m=nM=%s\times0.029=%s$ kg $=%s$ g. A: 25 °C used as the temperature; B: volume used as 7.1 (not in m$^{3}$), 1000 times too large; D: the number of moles taken as the mass.' % (sf(n_), sf(n_), sf(m_), sf(m_ * 1e3))))

# MC19 難：打氣次數
V_, p1, p2, p0, Vs = 4.5e-3, 1.0e5, 1.6e5, 1.0e5, 150e-6
k_ = (p2 - p1) * V_ / (p0 * Vs)
assert close(k_, 18)
Q.append(mc(3,
    r'一個排球的容積為 4.5 L，球內空氣的壓強為 $1.0\times10^{5}$ Pa。用氣泵為排球打氣，每次把 150 cm$^{3}$、壓強為 $1.0\times10^{5}$ Pa 的空氣泵入球內。要令球內壓強升至 $1.6\times10^{5}$ Pa，需要打氣多少次？假設溫度不變，且排球的容積不變。',
    r'A volleyball has a volume of 4.5 L and the air inside is at a pressure of $1.0\times10^{5}$ Pa. A pump is used to inflate it; each stroke delivers 150 cm$^{3}$ of air at a pressure of $1.0\times10^{5}$ Pa into the ball. How many strokes are needed to raise the pressure in the ball to $1.6\times10^{5}$ Pa? Assume the temperature and the volume of the ball are constant.',
    '18', ['1.8', '30', '48'], 'B',
    r'定溫下 $n\propto pV$。所需增加的空氣：$\Delta(pV)=(1.6-1.0)\times10^{5}\times4.5\times10^{-3}=270$ J；每次泵入 $pV=(1.0\times10^{5})(150\times10^{-6})=15$ J，次數 $=\dfrac{270}{15}=18$。A：體積換算錯；C：只計算了原有的空氣（$\dfrac{1.0\times4.5}{0.15}$）；D：忘記球內原本已有空氣（$\dfrac{1.6\times4.5}{0.15}$）。',
    r'At constant temperature $n\propto pV$. Air to be added: $\Delta(pV)=(1.6-1.0)\times10^{5}\times4.5\times10^{-3}=270$ J; each stroke gives $pV=(1.0\times10^{5})(150\times10^{-6})=15$ J, so the number of strokes $=\dfrac{270}{15}=18$. A: wrong volume conversion; C: only the original air counted ($\dfrac{1.0\times4.5}{0.15}$); D: the air already in the ball forgotten ($\dfrac{1.6\times4.5}{0.15}$).'))

# MC20 中：摩爾數之比
Q.append(mc(2,
    r'容器 X 內氣體的壓強為 $p$、體積為 $V$、絕對溫度為 $T$。容器 Y 內氣體的壓強為 $3p$、體積為 $\dfrac{V}{2}$、絕對溫度為 $2T$。Y 內氣體的摩爾數與 X 內氣體的摩爾數之比 $n_Y : n_X$ 是多少？',
    r'The gas in container X has pressure $p$, volume $V$ and absolute temperature $T$. The gas in container Y has pressure $3p$, volume $\dfrac{V}{2}$ and absolute temperature $2T$. What is the ratio of the number of moles in Y to that in X, $n_Y : n_X$?',
    '3 : 4', ['3 : 1', '4 : 3', '3 : 2'], 'A',
    r'$n=\dfrac{pV}{RT}$：$\dfrac{n_Y}{n_X}=\dfrac{3\times\frac{1}{2}}{2}=\dfrac{3}{4}$。B：把溫度乘上而不是除去；C：比例倒轉；D：忽略了溫度。',
    r'$n=\dfrac{pV}{RT}$: $\dfrac{n_Y}{n_X}=\dfrac{3\times\frac{1}{2}}{2}=\dfrac{3}{4}$. B: multiplied by the temperature ratio instead of dividing; C: ratio inverted; D: temperature ignored.'))

# MC21 中：求攝氏溫度
n_, V_, p_ = 0.25, 6.0e-3, 1.1e5
T_ = p_ * V_ / (n_ * R)
Q.append(mc(2,
    gz(r'0.25 mol 理想氣體載於 6.0 L 的容器內，壓強為 $1.1\times10^{5}$ Pa。氣體的溫度是多少？'),
    ge(r'0.25 mol of an ideal gas is kept in a 6.0 L container at a pressure of $1.1\times10^{5}$ Pa. What is the temperature of the gas?'),
    sf(T_ - K0) + ' °C', [sf(T_) + ' °C', sf(T_ + K0) + ' °C', r'$%s$ °C' % sci(p_ * 6.0 / (n_ * R) - K0)], 'D',
    r'$T=\dfrac{pV}{nR}=\dfrac{(1.1\times10^{5})(6.0\times10^{-3})}{0.25\times8.31}=%s$ K，$\theta=%s-273=%s$ °C。A：得出的是開爾文溫度，卻寫成 °C；B：加了 273 而不是減去；C：體積未轉為 m$^{3}$。' % (sf(T_), sf(T_), sf(T_ - K0)),
    r'$T=\dfrac{pV}{nR}=\dfrac{(1.1\times10^{5})(6.0\times10^{-3})}{0.25\times8.31}=%s$ K, $\theta=%s-273=%s$ °C. A: the kelvin value is written in °C; B: 273 added instead of subtracted; C: the volume not converted to m$^{3}$.' % (sf(T_), sf(T_), sf(T_ - K0))))

# MC22 中：甲烷密度
p_, th, M_ = 1.01e5, 20, 16e-3
rho = p_ * M_ / (R * (th + K0))
Q.append(mc(2,
    gz(r'一摩爾甲烷的質量為 $16\times10^{-3}$ kg。在 $1.01\times10^{5}$ Pa 及 20 °C 下，甲烷的密度是多少？'),
    ge(r'The mass of one mole of methane is $16\times10^{-3}$ kg. What is the density of methane at $1.01\times10^{5}$ Pa and 20 °C?'),
    sf(rho) + ' ' + KGM3, [sf(rho * 1e3) + ' ' + KGM3, sf(p_ * M_ / (R * th)) + ' ' + KGM3, sf(1 / rho) + ' ' + KGM3], 'B',
    r'取 1 m$^{3}$ 的甲烷：$n=\dfrac{pV}{RT}$，$\rho=\dfrac{nM}{V}=\dfrac{pM}{RT}=\dfrac{(1.01\times10^{5})(0.016)}{8.31\times293}=%s$ kg m$^{-3}$。A：$M$ 用了 16（g）；C：溫度用了 20 °C；D：把式子倒轉，算出的是 $\dfrac{RT}{pM}$。' % sf(rho),
    r'Take 1 m$^{3}$ of methane: $n=\dfrac{pV}{RT}$, $\rho=\dfrac{nM}{V}=\dfrac{pM}{RT}=\dfrac{(1.01\times10^{5})(0.016)}{8.31\times293}=%s$ kg m$^{-3}$. A: $M$ taken as 16 (in g); C: 20 °C used as the temperature; D: the expression inverted, giving $\dfrac{RT}{pM}$.' % sf(rho)))

# MC23 中：真空室每 cm3 分子數
p_, T_ = 1.0e-3, 300
nv = p_ * NA / (R * T_)
Q.append(mc(2,
    gz(r'實驗室的真空室內，剩餘空氣的壓強為 $1.0\times10^{-3}$ Pa，溫度為 300 K。真空室內每立方厘米（cm$^{3}$）約有多少個空氣分子？', True),
    ge(r'In a laboratory vacuum chamber, the remaining air has a pressure of $1.0\times10^{-3}$ Pa and a temperature of 300 K. Approximately how many air molecules are there in each cubic centimetre (cm$^{3}$) of the chamber?', True),
    r'$%s$' % sci(nv * 1e-6), [r'$%s$' % sci(nv), r'$%s$' % sci(nv * 1e6), r'$%s$' % sci(p_ / (R * T_))], 'C',
    r'每 m$^{3}$：$\dfrac{N}{V}=\dfrac{pN_A}{RT}=\dfrac{(1.0\times10^{-3})(6.02\times10^{23})}{8.31\times300}=%s$ m$^{-3}$；1 cm$^{3}$ = $10^{-6}$ m$^{3}$，所以每 cm$^{3}$ 有 $%s$ 個。A：這是每 m$^{3}$ 的數目；B：換算時乘了 $10^{6}$；D：這是每 m$^{3}$ 的摩爾數。' % (sci(nv), sci(nv * 1e-6)),
    r'Per m$^{3}$: $\dfrac{N}{V}=\dfrac{pN_A}{RT}=\dfrac{(1.0\times10^{-3})(6.02\times10^{23})}{8.31\times300}=%s$ m$^{-3}$; 1 cm$^{3}$ = $10^{-6}$ m$^{3}$, so there are $%s$ per cm$^{3}$. A: number per m$^{3}$; B: multiplied by $10^{6}$ in the conversion; D: number of moles per m$^{3}$.' % (sci(nv), sci(nv * 1e-6))))

# MC24 中：混合氣體
nHe, nAr, V_, T_ = 0.10, 0.30, 4.0e-3, 300
p_ = (nHe + nAr) * R * T_ / V_
Q.append(mc(2,
    gz(r'一個 4.0 L 的密封容器內有 0.10 mol 氦氣和 0.30 mol 氬氣，溫度為 27 °C。兩種氣體都可當作理想氣體。容器內氣體的總壓強是多少？'),
    ge(r'A sealed 4.0 L container holds 0.10 mol of helium and 0.30 mol of argon at 27 °C. Both gases may be treated as ideal gases. What is the total pressure of the gas in the container?'),
    r'$%s$ Pa' % sci(p_), [r'$%s$ Pa' % sci(nHe * R * T_ / V_), r'$%s$ Pa' % sci(nAr * R * T_ / V_), r'$%s$ Pa' % sci((nHe + nAr) * R * 27 / V_)], 'A',
    r'理想氣體方程只與分子的總數有關：$n=0.40$ mol，$p=\dfrac{nRT}{V}=\dfrac{0.40\times8.31\times300}{4.0\times10^{-3}}=%s$ Pa。B、C：只計算了其中一種氣體；D：溫度用了 27 °C。' % sci(p_),
    r'The ideal gas equation depends only on the total number of molecules: $n=0.40$ mol, $p=\dfrac{nRT}{V}=\dfrac{0.40\times8.31\times300}{4.0\times10^{-3}}=%s$ Pa. B, C: only one of the gases considered; D: 27 °C used as the temperature.' % sci(p_)))

# MC25 中：判斷（4 g He 與 32 g O2）
Q.append(mc(2,
    r'兩個相同的密封容器放在同一室內。容器 X 載有 4.0 g 氦氣，容器 Y 載有 32 g 氧氣。（一摩爾氦的質量 = 4.0 g；一摩爾氧氣的質量 = 32 g）下列哪些陳述是正確的？\\(1) X 和 Y 內氣體的壓強相同。\\(2) X 和 Y 內氣體的分子數目相同。\\(3) X 和 Y 內氣體的密度相同。',
    r'Two identical sealed containers are placed in the same room. Container X holds 4.0 g of helium and container Y holds 32 g of oxygen. (mass of one mole of helium = 4.0 g; mass of one mole of oxygen = 32 g) Which of the following statements are correct?\\(1) The gases in X and Y have the same pressure.\\(2) X and Y contain the same number of gas molecules.\\(3) The gases in X and Y have the same density.',
    st('12'), [st('1'), st('3'), st('123')], 'C',
    r'兩者都是 1.0 mol，$V$、$T$ 相同，所以 $p=\dfrac{nRT}{V}$ 相同，分子數 $nN_A$ 也相同。(3) 錯：體積相同但質量不同（4.0 g 與 32 g），密度不同。',
    r'Both are 1.0 mol with the same $V$ and $T$, so $p=\dfrac{nRT}{V}$ is the same and so is the number of molecules $nN_A$. (3) is wrong: the volumes are equal but the masses differ (4.0 g and 32 g), so the densities differ.'))

# MC26 中：pV–n 線圖求溫度
T26 = 1200 / (0.40 * R)
Q.append(mc(2,
    gz(r'某學生量度同一溫度下數個不同摩爾數 $n$ 的同種氣體樣本，並繪畫 $pV$ 對 $n$ 的線圖，如下圖所示。氣體的溫度是多少？'),
    ge(r'A student measures several samples of the same gas with different numbers of moles $n$, all at the same temperature, and plots the graph of $pV$ against $n$ shown below. What is the temperature of the gas?'),
    sf(T26 - K0, 2) + ' °C', [sf(T26) + ' °C', sf(T26 + K0) + ' °C', r'$%s$ °C' % sci(3000 - K0)], 'B',
    r'斜率 $=\dfrac{pV}{n}=RT=\dfrac{1200}{0.40}=3000$ J mol$^{-1}$，$T=\dfrac{3000}{8.31}=%s$ K，即 %s °C。A：把 %s K 寫成 °C；C：加了 273；D：把斜率當作開爾文溫度。' % (sf(T26), sf(T26 - K0, 2), sf(T26)),
    r'Slope $=\dfrac{pV}{n}=RT=\dfrac{1200}{0.40}=3000$ J mol$^{-1}$, $T=\dfrac{3000}{8.31}=%s$ K, i.e. %s °C. A: %s K written in °C; C: 273 added; D: the slope taken as the kelvin temperature.' % (sf(T26), sf(T26 - K0, 2), sf(T26)),
    fig=gr([([(0, 0), (0.5, 1500)], 'very thick')], 0.5, 0.1, 1600, 200, '$n$ / mol', '$pV$ / J', u_=0.75)))

# MC27 中：p–T 線圖比較 n
Q.append(mc(2,
    r'兩個相同的剛性容器分別載有氣體樣本 X 和 Y。下圖顯示兩者的壓強 $p$ 隨絕對溫度 $T$ 的變化。X 的摩爾數與 Y 的摩爾數之比 $n_X : n_Y$ 是多少？',
    r'Two identical rigid containers hold gas samples X and Y respectively. The graph shows how the pressure $p$ of each varies with the absolute temperature $T$. What is the ratio of the number of moles of X to that of Y, $n_X : n_Y$?',
    '2.50 : 1', ['0.400 : 1', '1.00 : 1', '1.50 : 1'], 'D',
    r'$V$ 相同，$p=\dfrac{nR}{V}T$，斜率 $\propto n$。在 400 K 時 X 為 160 kPa、Y 為 64 kPa，$\dfrac{n_X}{n_Y}=\dfrac{160}{64}=2.50$。A：比例倒轉；B：誤以為溫度相同即摩爾數相同；C：用了壓強之差 $\dfrac{160-64}{64}$。',
    r'$V$ is the same and $p=\dfrac{nR}{V}T$, so the slope $\propto n$. At 400 K, X is at 160 kPa and Y at 64 kPa, so $\dfrac{n_X}{n_Y}=\dfrac{160}{64}=2.50$. A: ratio inverted; B: wrongly assuming equal temperatures mean equal moles; C: the pressure difference $\dfrac{160-64}{64}$ used.',
    fig=gr([([(0, 0), (400, 160)], 'very thick'), ([(0, 0), (400, 64)], 'very thick')], 400, 100, 200, 40, '$T$ / K', '$p$ / kPa',
           u_=1.0, lets=[(250, 140, 'X', 'above left'), (350, 35, 'Y', 'below')])))

# MC28 中：開口燒瓶加熱
Q.append(mc(2,
    r'一個開口燒瓶內的空氣由 27 °C 慢慢加熱至 127 °C，瓶內壓強一直等於大氣壓強。燒瓶的膨脹可略去不計。原來在瓶內的空氣分子中，有多少百分比離開了燒瓶？',
    r'The air in an open flask is slowly heated from 27 °C to 127 °C, and the pressure inside remains equal to the atmospheric pressure. The expansion of the flask is negligible. What percentage of the air molecules originally in the flask have left it?',
    r'25\%', [r'33\%', r'75\%', r'79\%'], 'A',
    r'$p$、$V$ 不變，$n\propto\dfrac{1}{T}$：$\dfrac{n_2}{n_1}=\dfrac{300}{400}=0.75$，所以有 25\% 離開。B：計算了 $\dfrac{400}{300}-1$；C：這是留在瓶內的百分比；D：溫度用了 °C（$1-\dfrac{27}{127}$）。',
    r'$p$ and $V$ are constant, so $n\propto\dfrac{1}{T}$: $\dfrac{n_2}{n_1}=\dfrac{300}{400}=0.75$, so 25\% have left. B: $\dfrac{400}{300}-1$ calculated; C: this is the percentage remaining; D: temperatures in °C used ($1-\dfrac{27}{127}$).'))

# MC29 中：打開容器漏出的摩爾數
p1, p0, V_, T_ = 3.0e5, 1.0e5, 5.0e-3, 300
dn = (p1 - p0) * V_ / (R * T_)
Q.append(mc(2,
    gz(r'一個 5.0 L 的剛性容器內有壓強 $3.0\times10^{5}$ Pa 的空氣，溫度為 300 K。打開容器的閥門，直至容器內的壓強降至大氣壓強 $1.0\times10^{5}$ Pa，溫度保持不變。有多少摩爾空氣離開了容器？'),
    ge(r'A rigid 5.0 L container holds air at a pressure of $3.0\times10^{5}$ Pa and a temperature of 300 K. Its valve is opened until the pressure inside falls to the atmospheric pressure of $1.0\times10^{5}$ Pa, with the temperature kept constant. How many moles of air have left the container?'),
    sf(dn) + ' mol', [sf(p1 * V_ / (R * T_)) + ' mol', sf(p0 * V_ / (R * T_)) + ' mol', sf((p1 - p0) * 5.0 / (R * T_)) + ' mol'], 'B',
    r'$\Delta n=\dfrac{(p_1-p_2)V}{RT}=\dfrac{(2.0\times10^{5})(5.0\times10^{-3})}{8.31\times300}=%s$ mol。A：這是原有的總摩爾數；C：這是留在容器內的摩爾數；D：體積未轉為 m$^{3}$。' % sf(dn),
    r'$\Delta n=\dfrac{(p_1-p_2)V}{RT}=\dfrac{(2.0\times10^{5})(5.0\times10^{-3})}{8.31\times300}=%s$ mol. A: the original total; C: the amount remaining; D: volume not converted to m$^{3}$.' % sf(dn)))

# MC30 中：熱氣球密度比
r30 = 293 / 373
Q.append(mc(2,
    r'熱氣球內空氣的溫度為 100 °C，氣球外空氣的溫度為 20 °C，兩者的壓強相同。氣球內空氣的密度與氣球外空氣的密度之比是多少？',
    r'The air inside a hot-air balloon is at 100 °C and the air outside is at 20 °C; both are at the same pressure. What is the ratio of the density of the air inside the balloon to that of the air outside?',
    sf(r30), ['0.200', sf(1 / r30), '5.00'], 'C',
    r'$\rho=\dfrac{pM}{RT}$，$p$、$M$ 相同，$\rho\propto\dfrac{1}{T}$：$\dfrac{\rho_\text{內}}{\rho_\text{外}}=\dfrac{293}{373}=%s$。A、D：用了攝氏溫度；B：比例倒轉。' % sf(r30),
    r'$\rho=\dfrac{pM}{RT}$ with the same $p$ and $M$, so $\rho\propto\dfrac{1}{T}$: $\dfrac{\rho_\text{in}}{\rho_\text{out}}=\dfrac{293}{373}=%s$. A, D: Celsius temperatures used; B: ratio inverted.' % sf(r30)))

# MC32 中：2.2 g CO2 的壓強
n_, V_, T_ = 2.2 / 44, 500e-6, 300
p_ = n_ * R * T_ / V_
Q.append(mc(2,
    gz(r'把 2.2 g 二氧化碳載於一個 500 cm$^{3}$ 的密封容器內，溫度為 27 °C。（一摩爾二氧化碳的質量 = $44\times10^{-3}$ kg）容器內氣體的壓強是多少？'),
    ge(r'2.2 g of carbon dioxide is kept in a sealed 500 cm$^{3}$ container at 27 °C. (mass of one mole of carbon dioxide = $44\times10^{-3}$ kg) What is the pressure of the gas in the container?'),
    r'$%s$ Pa' % sci(p_), [r'%s Pa' % sf(n_ * R * T_ / 0.5), r'$%s$ Pa' % sci(n_ * R * 27 / V_), r'$%s$ Pa' % sci(2.2 / 0.044 * R * T_ / V_)], 'D',
    r'$n=\dfrac{2.2\times10^{-3}}{44\times10^{-3}}=0.050$ mol，$p=\dfrac{nRT}{V}=\dfrac{0.050\times8.31\times300}{500\times10^{-6}}=%s$ Pa。A：把 500 cm$^{3}$ 當作 0.5 m$^{3}$；B：溫度用了 27 °C；C：質量用 g 而摩爾質量用 kg，摩爾數大了 1000 倍。' % sci(p_),
    r'$n=\dfrac{2.2\times10^{-3}}{44\times10^{-3}}=0.050$ mol, $p=\dfrac{nRT}{V}=\dfrac{0.050\times8.31\times300}{500\times10^{-6}}=%s$ Pa. A: 500 cm$^{3}$ taken as 0.5 m$^{3}$; B: 27 °C used as the temperature; C: mass in g but molar mass in kg, so $n$ is 1000 times too large.' % sci(p_)))

# MC33 中：泵氣兼加熱
Q.append(mc(2,
    r'一個剛性鋼罐內的氣體溫度為 27 °C。把更多同種氣體泵入罐內，令罐內氣體的摩爾數增至原來的 1.5 倍，同時溫度升至 87 °C。罐內氣體的壓強變為原來的多少倍？',
    r'The gas in a rigid steel tank is at 27 °C. More of the same gas is pumped in so that the number of moles becomes 1.5 times the original, while the temperature rises to 87 °C. By what factor does the pressure of the gas in the tank change?',
    '1.80', [sf(1.5 * 87 / 27), sf(1.5 * 300 / 360), '1.20'], 'A',
    r'$V$ 不變，$p\propto nT$：$\dfrac{p_2}{p_1}=1.5\times\dfrac{360}{300}=1.80$。B：用了攝氏溫度；C：溫度比倒轉；D：漏了摩爾數的改變。',
    r'$V$ is constant, so $p\propto nT$: $\dfrac{p_2}{p_1}=1.5\times\dfrac{360}{300}=1.80$. B: Celsius temperatures used; C: temperature ratio inverted; D: the change in moles omitted.'))

# MC34 中：壓縮時不變的量
Q.append(mc(2,
    r'一支管口封住的注射器內困有一些空氣。把活塞慢慢推入，空氣的溫度保持不變。下列哪一個量保持不變？',
    r'Some air is trapped in a syringe with its nozzle sealed. The plunger is pushed in slowly and the temperature of the air stays constant. Which of the following quantities remains unchanged?',
    ('空氣分子的數目', 'the number of air molecules'),
    [('空氣的密度', 'the density of the air'), ('空氣的壓強', 'the pressure of the air'), ('每單位體積的分子數目', 'the number of molecules per unit volume')], 'B',
    r'注射器封口，沒有空氣進出，所以分子數目（及質量、摩爾數）不變。體積減小，所以密度及單位體積的分子數目增加；由 $pV=nRT$，$p$ 增大。',
    r'The syringe is sealed, so no air enters or leaves: the number of molecules (and the mass and number of moles) is unchanged. The volume decreases, so the density and the number of molecules per unit volume increase; from $pV=nRT$, $p$ increases.'))

# MC35 中：同質量 O2 與 He 的體積比
Q.append(mc(2,
    r'在相同的溫度及壓強下，8.0 g 氧氣所佔的體積與 8.0 g 氦氣所佔的體積之比是多少？（一摩爾氧氣的質量 = 32 g；一摩爾氦的質量 = 4.0 g）',
    r'At the same temperature and pressure, what is the ratio of the volume occupied by 8.0 g of oxygen to that occupied by 8.0 g of helium? (mass of one mole of oxygen = 32 g; mass of one mole of helium = 4.0 g)',
    '1 : 8', ['1 : 1', '8 : 1', '1 : 4'], 'C',
    r'$n_{\text{O}_2}=\dfrac{8.0}{32}=0.25$ mol，$n_\text{He}=\dfrac{8.0}{4.0}=2.0$ mol。$p$、$T$ 相同，$V\propto n$：$0.25 : 2.0=1 : 8$。A：誤以為質量相同即體積相同；B：比例倒轉；D：錯誤地把 8.0 g 氦當作 1.0 mol（$0.25 : 1.0$）。',
    r'$n_{\text{O}_2}=\dfrac{8.0}{32}=0.25$ mol and $n_\text{He}=\dfrac{8.0}{4.0}=2.0$ mol. With the same $p$ and $T$, $V\propto n$: $0.25 : 2.0=1 : 8$. A: wrongly assuming equal masses occupy equal volumes; B: ratio inverted; D: 8.0 g of helium wrongly taken as 1.0 mol ($0.25 : 1.0$).'))

# MC36 中：由分子數求壓強
N_, V_, T_ = 3.0e22, 2.5e-3, 293
p_ = N_ / NA * R * T_ / V_
Q.append(mc(2,
    gz(r'一個 2.5 L 的密封集氣瓶內有 $3.0\times10^{22}$ 個氣體分子，溫度為 20 °C。瓶內氣體的壓強是多少？', True),
    ge(r'A sealed 2.5 L gas jar contains $3.0\times10^{22}$ gas molecules at 20 °C. What is the pressure of the gas in the jar?', True),
    r'$%s$ Pa' % sci(p_), [r'$%s$ Pa' % sci(N_ * R * T_ / V_), r'%s Pa' % sf(N_ / NA * R * T_ / 2.5), r'$%s$ Pa' % sci(N_ / NA * R * 20 / V_)], 'D',
    r'$n=\dfrac{3.0\times10^{22}}{6.02\times10^{23}}=%s$ mol，$p=\dfrac{nRT}{V}=\dfrac{%s\times8.31\times293}{2.5\times10^{-3}}=%s$ Pa。A：把分子數當作摩爾數；B：體積未轉為 m$^{3}$；C：溫度用了 20 °C。' % (sf(N_ / NA), sf(N_ / NA), sci(p_)),
    r'$n=\dfrac{3.0\times10^{22}}{6.02\times10^{23}}=%s$ mol, $p=\dfrac{nRT}{V}=\dfrac{%s\times8.31\times293}{2.5\times10^{-3}}=%s$ Pa. A: the number of molecules used as the number of moles; B: volume not converted to m$^{3}$; C: 20 °C used as the temperature.' % (sf(N_ / NA), sf(N_ / NA), sci(p_))))

# MC38 中：辨認氣體
m_, V_, p_, T_ = 1.30e-3, 1.00e-3, 1.01e5, 300
M38 = m_ * R * T_ / (p_ * V_)
assert 31.5e-3 < M38 < 32.5e-3
Q.append(mc(2,
    gz(r'一個 1.00 L 的燒瓶內載有 1.30 g 某純氣體，壓強為 $1.01\times10^{5}$ Pa，溫度為 27 °C。這氣體最可能是甚麼？（一摩爾的質量：氦 4 g、氮氣 28 g、氧氣 32 g、二氧化碳 44 g）'),
    ge(r'A 1.00 L flask contains 1.30 g of a pure gas at a pressure of $1.01\times10^{5}$ Pa and a temperature of 27 °C. What is the gas most likely to be? (mass of one mole: helium 4 g, nitrogen 28 g, oxygen 32 g, carbon dioxide 44 g)'),
    ('氧氣', 'oxygen'), [('氦', 'helium'), ('氮氣', 'nitrogen'), ('二氧化碳', 'carbon dioxide')], 'C',
    r'$n=\dfrac{pV}{RT}=\dfrac{(1.01\times10^{5})(1.00\times10^{-3})}{8.31\times300}=%s$ mol，$M=\dfrac{m}{n}=\dfrac{1.30}{%s}=%s$ g mol$^{-1}$，最接近氧氣。若誤用 27 °C 計算，$M$ 只得約 3 g mol$^{-1}$，會錯選氦。' % (sf(p_ * V_ / (R * T_)), sf(p_ * V_ / (R * T_)), sf(M38 * 1e3)),
    r'$n=\dfrac{pV}{RT}=\dfrac{(1.01\times10^{5})(1.00\times10^{-3})}{8.31\times300}=%s$ mol, $M=\dfrac{m}{n}=\dfrac{1.30}{%s}=%s$ g mol$^{-1}$, closest to oxygen. Using 27 °C by mistake gives only about 3 g mol$^{-1}$, leading to helium.' % (sf(p_ * V_ / (R * T_)), sf(p_ * V_ / (R * T_)), sf(M38 * 1e3))))
assert 2.5 < m_ * R * 27 / (p_ * V_) * 1e3 < 3.5

# MC39 中：判斷（R 與 pV ∝ T）
Q.append(mc(2,
    r'下列哪些關於理想氣體方程 $pV=nRT$ 的陳述是正確的？\\(1) 所有理想氣體的 $R$ 值都相同。\\(2) 對一定摩爾數的氣體，$pV$ 與絕對溫度成正比。\\(3) 在相同的溫度及壓強下，體積相同的任何兩種氣體質量相同。',
    r'Which of the following statements about the ideal gas equation $pV=nRT$ are correct?\\(1) $R$ has the same value for all ideal gases.\\(2) For a fixed number of moles of gas, $pV$ is directly proportional to the absolute temperature.\\(3) At the same temperature and pressure, equal volumes of any two gases have the same mass.',
    st('12'), [st('13'), st('23'), st('123')], 'A',
    r'(1) 正確：$R$ 是普適常數。(2) 正確：$pV=nR\,T$，$nR$ 不變。(3) 錯誤：相同的 $p$、$V$、$T$ 只表示摩爾數（分子數）相同；不同氣體的摩爾質量不同，所以質量不同。',
    r'(1) is correct: $R$ is a universal constant. (2) is correct: $pV=nR\,T$ with $nR$ constant. (3) is wrong: equal $p$, $V$ and $T$ only mean equal numbers of moles (molecules); different gases have different molar masses, so the masses differ.'))

# MC40 中：兩燒瓶連通
pf = (3.0e5 * 2.0 + 1.0e5 * 3.0) / 5.0
Q.append(mc(2,
    r'燒瓶 X（容積 2.0 L）載有壓強 $3.0\times10^{5}$ Pa 的空氣，燒瓶 Y（容積 3.0 L）載有壓強 $1.0\times10^{5}$ Pa 的空氣，兩者以一條附有活栓的細管連接，如圖所示。兩燒瓶的溫度相同。打開活栓後，溫度保持不變，最後的壓強是多少？細管的容積可略去不計。',
    r'Flask X (volume 2.0 L) contains air at a pressure of $3.0\times10^{5}$ Pa and flask Y (volume 3.0 L) contains air at a pressure of $1.0\times10^{5}$ Pa. They are connected by a narrow tube with a tap, as shown. Both flasks are at the same temperature. The tap is opened and the temperature stays constant. What is the final pressure? The volume of the tube is negligible.',
    r'$%s$ Pa' % sci(pf, 2), [r'$2.0\times10^{5}$ Pa', r'$4.0\times10^{5}$ Pa', r'$2.2\times10^{5}$ Pa'], 'D',
    r'總摩爾數不變，$T$ 不變，所以 $pV$ 的總和不變：$p(2.0+3.0)=3.0\times2.0+1.0\times3.0$，$p=%s$ Pa。A：直接取兩個壓強的平均值；B：把兩個壓強相加；C：把兩個燒瓶的容積對調了（$3.0\times3.0+1.0\times2.0$）。' % sci(pf, 2),
    r'The total number of moles and $T$ are unchanged, so the total $pV$ is unchanged: $p(2.0+3.0)=3.0\times2.0+1.0\times3.0$, $p=%s$ Pa. A: simple average of the two pressures; B: the two pressures added; C: the volumes of the flasks swapped ($3.0\times3.0+1.0\times2.0$).' % sci(pf, 2),
    **figs(flasks, r'2.0 L\\$3.0\times10^{5}$ Pa', r'3.0 L\\$1.0\times10^{5}$ Pa')))

# MC46 中：氣泡上升
r46 = 2.5 * 293 / 281
Q.append(mc(2,
    r'湖底有一個小氣泡，該處的壓強為 $2.5\times10^{5}$ Pa，水溫為 8 °C。氣泡上升至水面，水面的壓強為 $1.0\times10^{5}$ Pa，水溫為 20 °C。假設氣泡內的空氣沒有增減。氣泡在水面時的體積是在湖底時的多少倍？',
    r'A small air bubble is at the bottom of a lake, where the pressure is $2.5\times10^{5}$ Pa and the water temperature is 8 °C. The bubble rises to the surface, where the pressure is $1.0\times10^{5}$ Pa and the water temperature is 20 °C. Assume no air enters or leaves the bubble. How many times its volume at the bottom is the volume of the bubble at the surface?',
    sf(r46), [sf(2.5 * 20 / 8), '2.50', sf(2.5 * 281 / 293)], 'B',
    r'氣泡內的摩爾數不變，$\dfrac{pV}{T}$ 不變：$\dfrac{V_2}{V_1}=\dfrac{p_1}{p_2}\times\dfrac{T_2}{T_1}=2.5\times\dfrac{293}{281}=%s$。A：用了攝氏溫度；C：忽略了溫度改變；D：溫度比倒轉。' % sf(r46),
    r'The number of moles in the bubble is constant, so $\dfrac{pV}{T}$ is constant: $\dfrac{V_2}{V_1}=\dfrac{p_1}{p_2}\times\dfrac{T_2}{T_1}=2.5\times\dfrac{293}{281}=%s$. A: Celsius temperatures used; C: the temperature change ignored; D: temperature ratio inverted.' % sf(r46)))

# MC51 中：錶壓強
pg, p0, V_, T_ = 2.0e5, 1.0e5, 0.020, 290
n_ = (pg + p0) * V_ / (R * T_)
Q.append(mc(2,
    gz(r'一個容積 20 L 的汽車輪胎在 17 °C 時，胎壓計顯示的讀數為 $2.0\times10^{5}$ Pa。胎壓計量度的是胎內壓強比大氣壓強高出的數值，大氣壓強為 $1.0\times10^{5}$ Pa。胎內空氣有多少摩爾？'),
    ge(r'A car tyre of volume 20 L at 17 °C gives a reading of $2.0\times10^{5}$ Pa on a tyre gauge. The gauge measures how much the pressure inside exceeds the atmospheric pressure, which is $1.0\times10^{5}$ Pa. How many moles of air are there in the tyre?'),
    sf(n_) + ' mol', [sf(pg * V_ / (R * T_)) + ' mol', sf(p0 * V_ / (R * T_)) + ' mol', sf((pg + p0) * V_ / (R * 17)) + ' mol'], 'C',
    r'胎內的實際壓強 $=2.0\times10^{5}+1.0\times10^{5}=3.0\times10^{5}$ Pa。$n=\dfrac{pV}{RT}=\dfrac{(3.0\times10^{5})(0.020)}{8.31\times290}=%s$ mol。A：直接用了胎壓計的讀數；B：只用了大氣壓強；D：溫度用了 17 °C。' % sf(n_),
    r'Actual pressure in the tyre $=2.0\times10^{5}+1.0\times10^{5}=3.0\times10^{5}$ Pa. $n=\dfrac{pV}{RT}=\dfrac{(3.0\times10^{5})(0.020)}{8.31\times290}=%s$ mol. A: the gauge reading used directly; B: only the atmospheric pressure used; D: 17 °C used as the temperature.' % sf(n_)))

# MC52 中：同壓同容積不同溫的質量比
r52 = (28 / 32) * (600 / 300)
Q.append(mc(2,
    r'兩個相同的容器 X 和 Y 內氣體的壓強相同。X 載有 300 K 的氮氣，Y 載有 600 K 的氧氣。X 內氣體的質量與 Y 內氣體的質量之比是多少？（一摩爾氮氣的質量 = 28 g；一摩爾氧氣的質量 = 32 g）',
    r'Two identical containers X and Y hold gases at the same pressure. X holds nitrogen at 300 K and Y holds oxygen at 600 K. What is the ratio of the mass of gas in X to that in Y? (mass of one mole of nitrogen = 28 g; mass of one mole of oxygen = 32 g)',
    sf(r52), [sf(28 / 32 / 2), sf(28 / 32), sf(32 / 28 * 2)], 'A',
    r'$m=nM=\dfrac{pVM}{RT}$，$p$、$V$ 相同：$\dfrac{m_X}{m_Y}=\dfrac{28}{32}\times\dfrac{600}{300}=%s$。B：溫度比倒轉；C：忽略了溫度；D：摩爾質量之比倒轉。' % sf(r52),
    r'$m=nM=\dfrac{pVM}{RT}$ with the same $p$ and $V$: $\dfrac{m_X}{m_Y}=\dfrac{28}{32}\times\dfrac{600}{300}=%s$. B: temperature ratio inverted; C: temperature ignored; D: molar-mass ratio inverted.' % sf(r52)))

# MC41 難：連通燒瓶，一個加熱
p41 = 2 * 1.0e5 / (1 + 300 / 400)
TH = {'zh': ('300 K 水浴', '400 K 水浴'), 'en': ('water bath at 300 K', 'water bath at 400 K')}
Q.append(mc(3,
    r'兩個容積相同的燒瓶 X 和 Y 以細管連接。起初兩者的溫度都是 300 K，瓶內空氣的壓強為 $1.0\times10^{5}$ Pa。然後把 Y 放入 400 K 的水浴，X 仍保持在 300 K，如圖所示。最後瓶內空氣的壓強是多少？細管的容積可略去不計。',
    r'Two flasks X and Y of equal volume are connected by a narrow tube. Initially both are at 300 K and the air inside is at a pressure of $1.0\times10^{5}$ Pa. Y is then placed in a water bath at 400 K while X is kept at 300 K, as shown. What is the final pressure of the air? The volume of the tube is negligible.',
    r'$%s$ Pa' % sci(p41), [r'$%s$ Pa' % sci(1.0e5 * 400 / 300), r'$%s$ Pa' % sci(1.0e5 * 350 / 300), r'$1.00\times10^{5}$ Pa'], 'D',
    r'總摩爾數不變，最後兩瓶壓強相同：$\dfrac{pV}{R(300)}+\dfrac{pV}{R(400)}=\dfrac{2(1.0\times10^{5})V}{R(300)}$，$p=\dfrac{2\times10^{5}}{1+\frac{300}{400}}=%s$ Pa。A：誤以為整個系統都升至 400 K；B：用了平均溫度 350 K；C：以為氣體會流到 Y 而壓強不變。' % sci(p41),
    r'The total number of moles is unchanged and the final pressures are equal: $\dfrac{pV}{R(300)}+\dfrac{pV}{R(400)}=\dfrac{2(1.0\times10^{5})V}{R(300)}$, $p=\dfrac{2\times10^{5}}{1+\frac{300}{400}}=%s$ Pa. A: as if the whole system were at 400 K; B: mean temperature 350 K used; C: assuming the gas flows to Y with no change in pressure.' % sci(p41),
    fig_zh=flasks('zh', '', '', valve=False, th=TH['zh']), fig_en=flasks('en', '', '', valve=False, th=TH['en'])))

# MC42 難：氣罐用去的百分比（溫度改變）
f42 = 1 - (5 / 8) * (300 / 280)
Q.append(mc(3,
    r'一個剛性氣罐在 27 °C 時，罐內氣體的壓強為 $8.0\times10^{5}$ Pa。用去部分氣體後，罐內氣體的壓強為 $5.0\times10^{5}$ Pa，溫度為 7 °C。用去的氣體佔原有氣體質量的百分比約是多少？',
    r'In a rigid gas canister at 27 °C, the gas has a pressure of $8.0\times10^{5}$ Pa. After some of the gas has been used, the pressure is $5.0\times10^{5}$ Pa and the temperature is 7 °C. Approximately what percentage of the original mass of gas has been used?',
    r'33\%', [r'38\%', r'42\%', r'67\%'], 'B',
    r'$V$ 不變，$n\propto\dfrac{p}{T}$：$\dfrac{n_2}{n_1}=\dfrac{5.0}{8.0}\times\dfrac{300}{280}=%s$，用去 $1-%s\approx33\%%$。A：忽略了溫度改變（$1-\dfrac{5}{8}$）；C：溫度比倒轉；D：這是剩下的百分比。' % (sf(1 - f42), sf(1 - f42)),
    r'$V$ is constant, so $n\propto\dfrac{p}{T}$: $\dfrac{n_2}{n_1}=\dfrac{5.0}{8.0}\times\dfrac{300}{280}=%s$, so the fraction used is $1-%s\approx33\%%$. A: temperature change ignored ($1-\dfrac{5}{8}$); C: temperature ratio inverted; D: this is the percentage remaining.' % (sf(1 - f42), sf(1 - f42))))
assert round(f42 * 100) == 33 and round((1 - 5 / 8 * 280 / 300) * 100) == 42 and round(37.5 + 0.01) == 38

# MC43 難：抽氣機
p43 = 1.0e5 * (2.0 / 2.5) ** 3
Q.append(mc(3,
    r'一個 2.0 L 的容器內有壓強 $1.0\times10^{5}$ Pa 的空氣。用抽氣機抽氣：每一次，抽氣機的 0.50 L 空汽缸先與容器接通，令容器內的空氣擴散至容器及汽缸內，然後汽缸與容器隔開，汽缸內的空氣被排走。溫度保持不變。抽氣 3 次後，容器內空氣的壓強是多少？',
    r'A 2.0 L container holds air at a pressure of $1.0\times10^{5}$ Pa. A vacuum pump is used: each time, the empty 0.50 L cylinder of the pump is first connected to the container so that the air spreads into both, and then the cylinder is closed off from the container and its air is expelled. The temperature stays constant. What is the pressure of the air in the container after 3 such strokes?',
    r'$%s$ Pa' % sci(p43), [r'$2.50\times10^{4}$ Pa', r'$%s$ Pa' % sci(1.0e5 * 0.75 ** 3), r'$%s$ Pa' % sci(1.0e5 * 0.8 ** 2)], 'C',
    r'每一次：$p(2.0+0.50)=p_\text{前}(2.0)$，壓強變為原來的 $\dfrac{2.0}{2.5}=0.80$ 倍。3 次後 $p=1.0\times10^{5}\times0.80^{3}=%s$ Pa。A：以為每次抽走原有空氣的 25\%%（$1-3\times0.25$）；B：每次乘以 0.75；D：只計算了 2 次。' % sci(p43),
    r'Each stroke: $p(2.0+0.50)=p_\text{before}(2.0)$, so the pressure becomes $\dfrac{2.0}{2.5}=0.80$ of its previous value. After 3 strokes $p=1.0\times10^{5}\times0.80^{3}=%s$ Pa. A: assuming 25\%% of the original air is removed each time ($1-3\times0.25$); B: multiplied by 0.75 each time; D: only 2 strokes counted.' % sci(p43)))

# MC44 難：分子平均間距
v1 = R * 300 / (1.0e5 * NA)
d44 = v1 ** (1 / 3)
Q.append(mc(3,
    gz(r'在 $1.0\times10^{5}$ Pa 及 300 K 下，把空氣當作理想氣體。假設每個分子佔據一個小立方體，立方體的邊長約等於相鄰分子之間的平均距離。這距離約是多少？', True),
    ge(r'Air at $1.0\times10^{5}$ Pa and 300 K is treated as an ideal gas. Assume each molecule occupies a small cube whose side is roughly the mean distance between neighbouring molecules. What is this distance approximately?', True),
    r'$%s$ m' % sci(d44), [r'$%s$ m' % sci(v1), r'$%s$ m' % sci(v1 ** 0.5), r'$%s$ m' % sci((v1 * 1e6) ** (1 / 3))], 'D',
    r'每個分子所佔的體積 $=\dfrac{V}{N}=\dfrac{RT}{pN_A}=\dfrac{8.31\times300}{(1.0\times10^{5})(6.02\times10^{23})}=%s$ m$^{3}$；邊長 $=\sqrt[3]{%s}=%s$ m。A：這是體積，未開立方；B：開了平方根；C：把 m$^{3}$ 誤換為 cm$^{3}$ 再開立方。' % (sci(v1), sci(v1), sci(d44)),
    r'Volume per molecule $=\dfrac{V}{N}=\dfrac{RT}{pN_A}=\dfrac{8.31\times300}{(1.0\times10^{5})(6.02\times10^{23})}=%s$ m$^{3}$; side $=\sqrt[3]{%s}=%s$ m. A: this is the volume, the cube root not taken; B: square root taken; C: m$^{3}$ wrongly converted to cm$^{3}$ before taking the cube root.' % (sci(v1), sci(v1), sci(d44))))

# MC48 難：混合氣體求氮的質量
V_, T_, p_ = 10.0e-3, 300, 1.25e5
n48 = p_ * V_ / (R * T_)
xHe = (28 * n48 - 8.0) / 24
mN2 = 28 * (n48 - xHe)
assert abs(mN2 - 7.0) < 0.05
Q.append(mc(3,
    gz(r'一個 10.0 L 的密封容器內有氦氣和氮氣的混合氣體，總質量為 8.0 g，溫度為 300 K，壓強為 $1.25\times10^{5}$ Pa。（一摩爾氦的質量 = 4.0 g；一摩爾氮氣的質量 = 28 g）混合氣體中氮氣的質量約是多少？'),
    ge(r'A sealed 10.0 L container holds a mixture of helium and nitrogen of total mass 8.0 g at 300 K and $1.25\times10^{5}$ Pa. (mass of one mole of helium = 4.0 g; mass of one mole of nitrogen = 28 g) What is the approximate mass of nitrogen in the mixture?'),
    '7.0 g', ['1.0 g', '4.0 g', '6.0 g'], 'D',
    r'總摩爾數 $n=\dfrac{pV}{RT}=\dfrac{(1.25\times10^{5})(10.0\times10^{-3})}{8.31\times300}\approx0.50$ mol。設氦有 $x$ mol：$4.0x+28(0.50-x)=8.0$，$x=0.25$ mol，氮氣 0.25 mol，質量 $=0.25\times28=7.0$ g。A：這是氦的質量；B：把總質量平分；C：把全部 0.50 mol 當作氦（2.0 g），以為餘下的 6.0 g 是氮氣。',
    r'Total moles $n=\dfrac{pV}{RT}=\dfrac{(1.25\times10^{5})(10.0\times10^{-3})}{8.31\times300}\approx0.50$ mol. Let helium be $x$ mol: $4.0x+28(0.50-x)=8.0$, $x=0.25$ mol, so nitrogen is 0.25 mol of mass $0.25\times28=7.0$ g. A: the mass of helium; B: total mass split equally; C: all 0.50 mol taken as helium (2.0 g), and the remaining 6.0 g taken as nitrogen.'))

# MC49 難：放走一半再加熱
Q.append(mc(3,
    r'一個剛性鋼罐內的氣體溫度為 20 °C。把罐內一半質量的氣體放走，然後把罐加熱，直至罐內壓強回復原來的數值。最後罐內氣體的溫度是多少？',
    r'The gas in a rigid steel can is at 20 °C. Half of the mass of the gas is let out, and the can is then heated until the pressure returns to its original value. What is the final temperature of the gas in the can?',
    '313 °C', ['40 °C', '586 °C', '859 °C'], 'B',
    r'$V$、$p$ 不變，$nT$ 不變：$n$ 減半，$T$ 要加倍，$T=2\times293=586$ K $=313$ °C。A：把攝氏溫度加倍；C：答案是開爾文溫度，卻寫成 °C；D：$586+273$，換算方向錯。',
    r'$V$ and $p$ are unchanged, so $nT$ is constant: $n$ is halved so $T$ doubles, $T=2\times293=586$ K $=313$ °C. A: the Celsius temperature doubled; C: the kelvin value written in °C; D: $586+273$, converted the wrong way.'))

# MC50 難：同質量 H2 與 O2
Q.append(mc(3,
    r'兩個相同的密封容器在相同溫度下，分別載有質量相同的氫氣和氧氣。（一摩爾氫氣的質量 = 2 g；一摩爾氧氣的質量 = 32 g）下列哪些陳述是正確的？\\(1) 氫氣的壓強是氧氣的 16 倍。\\(2) 氫分子的數目是氧分子的 16 倍。\\(3) 兩種氣體的密度相同。',
    r'Two identical sealed containers at the same temperature hold equal masses of hydrogen and oxygen respectively. (mass of one mole of hydrogen = 2 g; mass of one mole of oxygen = 32 g) Which of the following statements are correct?\\(1) The pressure of the hydrogen is 16 times that of the oxygen.\\(2) The number of hydrogen molecules is 16 times that of oxygen molecules.\\(3) The two gases have the same density.',
    st('123'), [st('12'), st('13'), st('23')], 'D',
    r'質量相同，$n=\dfrac{m}{M}$，$\dfrac{n_{\text{H}_2}}{n_{\text{O}_2}}=\dfrac{32}{2}=16$，所以 (2) 正確；$V$、$T$ 相同，$p\propto n$，(1) 正確；密度 $=\dfrac{m}{V}$，質量與體積都相同，(3) 也正確。',
    r'Equal masses with $n=\dfrac{m}{M}$ give $\dfrac{n_{\text{H}_2}}{n_{\text{O}_2}}=\dfrac{32}{2}=16$, so (2) is correct; with the same $V$ and $T$, $p\propto n$, so (1) is correct; density $=\dfrac{m}{V}$ and both mass and volume are equal, so (3) is also correct.'))

# MC53 難：p–θ 線圖求 n
V53 = 2.0e-3
n53 = 120e3 * V53 / (R * 273)
p100 = 120 * 373 / 273
Q.append(mc(3,
    gz(r'一個容積 2.0 L 的密封剛性容器載有某理想氣體。下圖顯示氣體的壓強 $p$ 隨攝氏溫度 $\theta$ 的變化。容器內氣體約有多少摩爾？'),
    ge(r'A sealed rigid container of volume 2.0 L holds an ideal gas. The graph shows how the pressure $p$ of the gas varies with the Celsius temperature $\theta$. Approximately how many moles of gas are there in the container?'),
    sf(n53) + ' mol', [sf(n53 * 1e3) + ' mol', sf(p100 * 1e3 * V53 / (R * 273)) + ' mol', sf(n53 / 10) + ' mol'], 'C',
    r'在 0 °C（273 K）時 $p=120$ kPa：$n=\dfrac{pV}{RT}=\dfrac{(120\times10^{3})(2.0\times10^{-3})}{8.31\times273}=%s$ mol（亦可用 100 °C 時約 164 kPa 及 373 K）。A：體積未轉為 m$^{3}$；B：用了 100 °C 的壓強卻配上 273 K；D：把 2.0 L 錯當作 $2.0\times10^{-4}$ m$^{3}$。' % sf(n53),
    r'At 0 °C (273 K), $p=120$ kPa: $n=\dfrac{pV}{RT}=\dfrac{(120\times10^{3})(2.0\times10^{-3})}{8.31\times273}=%s$ mol (or use about 164 kPa at 100 °C with 373 K). A: volume not converted to m$^{3}$; B: the pressure at 100 °C used with 273 K; D: 2.0 L wrongly taken as $2.0\times10^{-4}$ m$^{3}$.' % sf(n53),
    fig=gr([([(0, 120), (100, p100)], 'very thick')], 100, 20, 170, 10, r'$\theta$ / °C', '$p$ / kPa', ymin=110, u_=0.8)))

# MC54 難：錶壓強及溫度，求用去的百分比
n1 = 5.0e5 * 0.030 / (R * 300)
n2 = 2.5e5 * 0.030 / (R * 285)
f54 = 1 - n2 / n1
fg = 1 - (1.5 / 4.0) * (300 / 285)
assert round(f54 * 100) == 47 and round(fg * 100) == 61
Q.append(mc(3,
    r'一個 30 L 的壓縮空氣缸在 27 °C 時，缸上壓強計的讀數為 $4.0\times10^{5}$ Pa。使用一段時間後，讀數為 $1.5\times10^{5}$ Pa，溫度為 12 °C。壓強計量度的是缸內壓強比大氣壓強（$1.0\times10^{5}$ Pa）高出的數值。缸內空氣被用去了原有質量的百分之幾？',
    r'A 30 L compressed-air tank at 27 °C has a gauge reading of $4.0\times10^{5}$ Pa. After some use, the reading is $1.5\times10^{5}$ Pa and the temperature is 12 °C. The gauge measures how much the pressure inside exceeds the atmospheric pressure ($1.0\times10^{5}$ Pa). What percentage of the original mass of air has been used?',
    r'47\%', [r'63\%', r'61\%', r'50\%'], 'D',
    r'實際壓強：$p_1=5.0\times10^{5}$ Pa，$p_2=2.5\times10^{5}$ Pa。$V$ 不變，$n\propto\dfrac{p}{T}$：$\dfrac{n_2}{n_1}=\dfrac{2.5}{5.0}\times\dfrac{300}{285}=%s$，用去 $1-%s\approx47\%%$。A：用了錶讀數又忽略溫度（$1-\dfrac{1.5}{4.0}$）；B：用了錶讀數（$1-\dfrac{1.5}{4.0}\times\dfrac{300}{285}$）；C：忽略了溫度改變。' % (sf(n2 / n1), sf(n2 / n1)),
    r'Actual pressures: $p_1=5.0\times10^{5}$ Pa, $p_2=2.5\times10^{5}$ Pa. $V$ is constant, so $n\propto\dfrac{p}{T}$: $\dfrac{n_2}{n_1}=\dfrac{2.5}{5.0}\times\dfrac{300}{285}=%s$, so the fraction used is $1-%s\approx47\%%$. A: gauge readings used and temperature ignored ($1-\dfrac{1.5}{4.0}$); B: gauge readings used ($1-\dfrac{1.5}{4.0}\times\dfrac{300}{285}$); C: temperature change ignored.' % (sf(n2 / n1), sf(n2 / n1))))


def tube(L, length, dia, gas):
    """玻璃閃光管（圓柱形）及尺寸。"""
    b = PIC
    b += r'\draw[line width=0.9pt,fill=gray!10,rounded corners=6pt] (0,0) rectangle (6.0,0.8);'
    b += r'\draw[line width=0.8pt] (-0.5,0.4) -- (0,0.4) (6.0,0.4) -- (6.5,0.4);'
    b += r'\node at (3.0,0.4) {%s};' % gas
    b += r'\draw[{Stealth[length=1.8mm]}-{Stealth[length=1.8mm]}] (0,-0.45) -- (6.0,-0.45) node[midway,below,inner sep=2pt] {%s};' % length
    b += r'\draw[gray] (0,-0.05) -- (0,-0.6) (6.0,-0.05) -- (6.0,-0.6);'
    b += r'\draw[gray] (6.0,0) -- (7.0,0) (6.0,0.8) -- (7.0,0.8);'
    b += r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (6.9,0) -- (6.9,0.8);'
    b += r'\node[right,inner sep=2pt,align=left] at (7.0,0.4) {%s};' % dia
    return b + END


TBZ = {'zh': {'s': '樣本', 'p': '壓強 $p$ / kPa', 'V': '體積 $V$ / L', 'T': '溫度 $T$ / K'},
       'en': {'s': 'sample', 'p': 'pressure $p$ / kPa', 'V': 'volume $V$ / L', 'T': 'temperature $T$ / K'}}

# =====================================================================
# SQ（30）
# =====================================================================
# SQ1 易：氬氣樽
V_, p_, th, M_ = 10e-3, 1.5e7, 17, 40e-3
n_ = p_ * V_ / (R * (th + K0))
m_ = n_ * M_
Q.append(sq(1,
    gz(r'下圖顯示焊接用的氬氣樽。氣樽的容積為 10 L，樽內氬氣的壓強為 $1.5\times10^{7}$ Pa，溫度為 17 °C。把氬氣當作理想氣體。（一摩爾氬的質量 = $40\times10^{-3}$ kg）'),
    ge(r'The figure shows an argon cylinder used for welding. The cylinder has a volume of 10 L and the argon inside is at a pressure of $1.5\times10^{7}$ Pa and a temperature of 17 °C. Treat the argon as an ideal gas. (mass of one mole of argon = $40\times10^{-3}$ kg)'),
    [P(2, 2, r'以 SI 單位寫出氬氣的體積及溫度。', r'Write down the volume and the temperature of the argon in SI units.',
       r'$V=10\times10^{-3}=1.0\times10^{-2}$ m$^{3}$ \quad 1A\\$T=17+273=290$ K \quad 1A',
       r'$V=10\times10^{-3}=1.0\times10^{-2}$ m$^{3}$ \quad 1A\\$T=17+273=290$ K \quad 1A', '1A+1A'),
     P(2, 3, r'求樽內氬氣的摩爾數。', r'Find the number of moles of argon in the cylinder.',
       r'$n=\dfrac{pV}{RT}=\dfrac{(1.5\times10^{7})(1.0\times10^{-2})}{8.31\times290}$ \quad 1M\\$=%s$ mol \quad 1A' % sf(n_),
       r'$n=\dfrac{pV}{RT}=\dfrac{(1.5\times10^{7})(1.0\times10^{-2})}{8.31\times290}$ \quad 1M\\$=%s$ mol \quad 1A' % sf(n_), '1M+1A'),
     P(2, 2, r'求樽內氬氣的質量。', r'Find the mass of argon in the cylinder.',
       r'$m=nM=%s\times0.040$ \quad 1M\\$=%s$ kg \quad 1A' % (sf(n_), sf(m_)),
       r'$m=nM=%s\times0.040$ \quad 1M\\$=%s$ kg \quad 1A' % (sf(n_), sf(m_)), '1M+1A')],
    fig_zh=cylinder('zh', r'氬氣\\10 L'), fig_en=cylinder('en', r'argon\\10 L')))

# SQ2 易：注射器
V_, p_, th = 80e-6, 1.0e5, 22
n_ = p_ * V_ / (R * (th + K0))
Q.append(sq(1,
    gz(r'一支管口封住的注射器內困有 80 cm$^{3}$ 空氣，壓強為 $1.0\times10^{5}$ Pa。溫度計顯示室溫為 22 °C，如圖所示。', True),
    ge(r'A syringe with its nozzle sealed traps 80 cm$^{3}$ of air at a pressure of $1.0\times10^{5}$ Pa. A thermometer shows that the room temperature is 22 °C, as shown.', True),
    [P(2, 3, r'求注射器內空氣的摩爾數。', r'Find the number of moles of air in the syringe.',
       r'$n=\dfrac{pV}{RT}=\dfrac{(1.0\times10^{5})(80\times10^{-6})}{8.31\times295}$ \quad 1M\\$=%s$ mol \quad 1A' % sci(n_),
       r'$n=\dfrac{pV}{RT}=\dfrac{(1.0\times10^{5})(80\times10^{-6})}{8.31\times295}$ \quad 1M\\$=%s$ mol \quad 1A' % sci(n_), '1M+1A'),
     P(1, 2, r'求注射器內空氣分子的數目。', r'Find the number of air molecules in the syringe.',
       r'$N=nN_A=%s$ \quad 1A' % sci(n_ * NA), r'$N=nN_A=%s$ \quad 1A' % sci(n_ * NA), '1A'),
     P(2, 3, r'把活塞慢慢推入，直至空氣的體積變為 40 cm$^{3}$，溫度不變。空氣分子的數目會否改變？求空氣的新壓強。',
       r'The plunger is pushed in slowly until the volume of the air is 40 cm$^{3}$, with the temperature unchanged. Does the number of air molecules change? Find the new pressure of the air.',
       r'不變（注射器封口，沒有空氣進出） \quad 1A\\$p=\dfrac{(1.0\times10^{5})(80)}{40}=2.0\times10^{5}$ Pa \quad 1A',
       r'No (the syringe is sealed, so no air enters or leaves) \quad 1A\\$p=\dfrac{(1.0\times10^{5})(80)}{40}=2.0\times10^{5}$ Pa \quad 1A', '1A+1A')],
    **figs(syringe)))

# SQ3 易：數據表，比較摩爾數
rows3 = [('P', 100, 2.0, 300), ('Q', 200, 1.5, 450), ('R', 150, 3.0, 300), ('S', 50, 4.0, 400)]
nn = {k: p * 1e3 * v * 1e-3 / (R * t) for k, p, v, t in rows3}
assert close(nn['P'], nn['Q']) and max(nn, key=nn.get) == 'R'


def tab3(L):
    t = TBZ[L]
    return table([(t['s'], [r[0] for r in rows3]), (t['p'], [str(r[1]) for r in rows3]),
                  (t['V'], ['%.1f' % r[2] for r in rows3]), (t['T'], [str(r[3]) for r in rows3])], cw=1.3, hw=3.3)


Q.append(sq(1,
    gz(r'下表列出四個理想氣體樣本 P、Q、R、S 的壓強、體積及絕對溫度。'),
    ge(r'The table lists the pressure, volume and absolute temperature of four ideal gas samples P, Q, R and S.'),
    [P(2, 3, r'哪兩個樣本所含的分子數目相同？以計算支持你的答案。', r'Which two samples contain the same number of molecules? Support your answer with calculations.',
       r'$n=\dfrac{pV}{RT}\propto\dfrac{pV}{T}$：P：$\dfrac{100\times2.0}{300}=0.667$，Q：$\dfrac{200\times1.5}{450}=0.667$，R：1.5，S：0.5 \quad 1M\\P 和 Q \quad 1A',
       r'$n=\dfrac{pV}{RT}\propto\dfrac{pV}{T}$: P: $\dfrac{100\times2.0}{300}=0.667$, Q: $\dfrac{200\times1.5}{450}=0.667$, R: 1.5, S: 0.5 \quad 1M\\P and Q \quad 1A', '1M+1A'),
     P(2, 3, r'求樣本 R 的摩爾數。', r'Find the number of moles in sample R.',
       r'$n=\dfrac{(150\times10^{3})(3.0\times10^{-3})}{8.31\times300}$ \quad 1M\\$=%s$ mol \quad 1A' % sf(nn['R']),
       r'$n=\dfrac{(150\times10^{3})(3.0\times10^{-3})}{8.31\times300}$ \quad 1M\\$=%s$ mol \quad 1A' % sf(nn['R']), '1M+1A'),
     P(1, 1, r'哪一個樣本所含的分子最少？', r'Which sample contains the fewest molecules?',
       r'S \quad 1A', r'S \quad 1A', '1A')],
    fig_zh=tab3('zh'), fig_en=tab3('en')))

# SQ4 易：沙灘球
V_, p_, th = 0.012, 1.05e5, 30
n_ = p_ * V_ / (R * (th + K0))
p2 = p_ * 293 / 303
Q.append(sq(1,
    gz(r'一個沙灘球的容積為 12 L。在 30 °C 的海灘上，球內空氣的壓強為 $1.05\times10^{5}$ Pa。'),
    ge(r'A beach ball has a volume of 12 L. On a beach at 30 °C, the air inside is at a pressure of $1.05\times10^{5}$ Pa.'),
    [P(1, 1, r'把 30 °C 換算為開爾文溫度。', r'Convert 30 °C to a kelvin temperature.',
       r'$T=30+273=303$ K \quad 1A', r'$T=30+273=303$ K \quad 1A', '1A'),
     P(2, 3, r'求球內空氣的摩爾數。', r'Find the number of moles of air in the ball.',
       r'$n=\dfrac{(1.05\times10^{5})(12\times10^{-3})}{8.31\times303}$ \quad 1M\\$=%s$ mol \quad 1A' % sf(n_),
       r'$n=\dfrac{(1.05\times10^{5})(12\times10^{-3})}{8.31\times303}$ \quad 1M\\$=%s$ mol \quad 1A' % sf(n_), '1M+1A'),
     P(2, 3, r'晚上氣溫降至 20 °C。假設球的容積不變，且沒有漏氣，求球內空氣的新壓強。', r'At night the temperature falls to 20 °C. Assuming the volume of the ball is unchanged and no air leaks out, find the new pressure of the air in the ball.',
       r'$p_2=\dfrac{nRT_2}{V}=1.05\times10^{5}\times\dfrac{293}{303}$ \quad 1M\\$=%s$ Pa \quad 1A' % sci(p2),
       r'$p_2=\dfrac{nRT_2}{V}=1.05\times10^{5}\times\dfrac{293}{303}$ \quad 1M\\$=%s$ Pa \quad 1A' % sci(p2), '1M+1A')]))

# SQ5 易：pV–n 線圖求 R
Q.append(sq(1,
    r'一名學生在 300 K 下量度數個不同摩爾數 $n$ 的氣體樣本，計算每個樣本的 $pV$，並繪畫 $pV$ 對 $n$ 的線圖，如下圖所示。',
    r'A student measures several gas samples with different numbers of moles $n$ at 300 K, calculates $pV$ for each sample and plots the graph of $pV$ against $n$ shown below.',
    [P(1, 2, r'根據 $pV=nRT$，這線圖的斜率代表甚麼？', r'According to $pV=nRT$, what does the slope of the graph represent?',
       r'$RT$（普適氣體常數與絕對溫度的乘積） \quad 1A', r'$RT$ (the product of the universal gas constant and the absolute temperature) \quad 1A', '1A'),
     P(2, 3, r'由線圖求斜率。', r'Find the slope from the graph.',
       r'斜率 $=\dfrac{1000-0}{0.40-0}$ \quad 1M\\$=2500$ J mol$^{-1}$ \quad 1A',
       r'slope $=\dfrac{1000-0}{0.40-0}$ \quad 1M\\$=2500$ J mol$^{-1}$ \quad 1A', '1M+1A'),
     P(2, 2, r'由此求 $R$ 的實驗值。', r'Hence find the experimental value of $R$.',
       r'$R=\dfrac{2500}{300}$ \quad 1M\\$=%s$ J mol$^{-1}$ K$^{-1}$ \quad 1A' % sf(2500 / 300),
       r'$R=\dfrac{2500}{300}$ \quad 1M\\$=%s$ J mol$^{-1}$ K$^{-1}$ \quad 1A' % sf(2500 / 300), '1M+1A')],
    fig=gr([([(0, 0), (0.5, 1250)], 'thick')], 0.5, 0.1, 1400, 200, '$n$ / mol', '$pV$ / J', u_=0.8,
           dots=[(0.1, 250), (0.2, 500), (0.3, 750), (0.4, 1000), (0.5, 1250)])))

# SQ6 易：充氣床褥
V_, p_, th, M_ = 0.15, 1.03e5, 25, 29e-3
n_ = p_ * V_ / (R * (th + K0))
Q.append(sq(1,
    gz(r'一張充氣床褥的容積為 0.15 m$^{3}$，床褥內空氣的壓強為 $1.03\times10^{5}$ Pa，溫度為 25 °C。（一摩爾空氣的質量 = $29\times10^{-3}$ kg）'),
    ge(r'An air mattress has a volume of 0.15 m$^{3}$. The air inside is at a pressure of $1.03\times10^{5}$ Pa and a temperature of 25 °C. (mass of one mole of air = $29\times10^{-3}$ kg)'),
    [P(2, 3, r'求床褥內空氣的摩爾數。', r'Find the number of moles of air in the mattress.',
       r'$n=\dfrac{(1.03\times10^{5})(0.15)}{8.31\times298}$ \quad 1M\\$=%s$ mol \quad 1A' % sf(n_),
       r'$n=\dfrac{(1.03\times10^{5})(0.15)}{8.31\times298}$ \quad 1M\\$=%s$ mol \quad 1A' % sf(n_), '1M+1A'),
     P(2, 2, r'求床褥內空氣的質量。', r'Find the mass of air in the mattress.',
       r'$m=nM=%s\times0.029$ \quad 1M\\$=%s$ kg \quad 1A' % (sf(n_), sf(n_ * M_)),
       r'$m=nM=%s\times0.029$ \quad 1M\\$=%s$ kg \quad 1A' % (sf(n_), sf(n_ * M_)), '1M+1A'),
     P(1, 2, r'解釋為何在 $pV=nRT$ 中不可直接代入 25 °C。', r'Explain why 25 °C cannot be substituted directly into $pV=nRT$.',
       r'$pV=nRT$ 中 $pV$ 與絕對溫度成正比；攝氏零度不是絕對零度，所以 $T$ 必須以 K 計 \quad 1',
       r'In $pV=nRT$, $pV$ is proportional to the absolute temperature; 0 °C is not absolute zero, so $T$ must be in K \quad 1', '1')]))

# SQ7 易：乾冰昇華
m_, M_, V_, T_ = 11.0, 44, 5.0e-3, 300
n_ = m_ / M_
p_ = n_ * R * T_ / V_
Q.append(sq(1,
    gz(r'把 11.0 g 乾冰（固態二氧化碳）放入一個預先抽成真空、容積為 5.0 L 的燒瓶，然後把燒瓶封好。乾冰全部昇華後，瓶內氣體的溫度為 27 °C，如圖所示。（一摩爾二氧化碳的質量 = $44\times10^{-3}$ kg）', True),
    ge(r'11.0 g of dry ice (solid carbon dioxide) is put into a 5.0 L flask that has been evacuated, and the flask is then sealed. After all the dry ice has sublimed, the gas in the flask is at 27 °C, as shown. (mass of one mole of carbon dioxide = $44\times10^{-3}$ kg)', True),
    [P(1, 2, r'求瓶內二氧化碳的摩爾數。', r'Find the number of moles of carbon dioxide in the flask.',
       r'$n=\dfrac{11.0}{44}=0.250$ mol \quad 1A', r'$n=\dfrac{11.0}{44}=0.250$ mol \quad 1A', '1A'),
     P(2, 3, r'求瓶內氣體的壓強。', r'Find the pressure of the gas in the flask.',
       r'$p=\dfrac{nRT}{V}=\dfrac{0.250\times8.31\times300}{5.0\times10^{-3}}$ \quad 1M\\$=%s$ Pa \quad 1A' % sci(p_),
       r'$p=\dfrac{nRT}{V}=\dfrac{0.250\times8.31\times300}{5.0\times10^{-3}}$ \quad 1M\\$=%s$ Pa \quad 1A' % sci(p_), '1M+1A'),
     P(1, 2, r'求瓶內二氧化碳分子的數目。', r'Find the number of carbon dioxide molecules in the flask.',
       r'$N=0.250\times6.02\times10^{23}=%s$ \quad 1A' % sci(n_ * NA), r'$N=0.250\times6.02\times10^{23}=%s$ \quad 1A' % sci(n_ * NA), '1A')],
    fig_zh=flask_th('zh', '二氧化碳', '5.0 L'), fig_en=flask_th('en', 'carbon dioxide', '5.0 L')))

# SQ8 易：閃光管
Lt, dd, p_, T_ = 0.080, 4.0e-3, 6.0e4, 293
V_ = math.pi * (dd / 2) ** 2 * Lt
n_ = p_ * V_ / (R * T_)
Q.append(sq(1,
    gz(r'相機閃光燈內的閃光管是一支圓柱形玻璃管，內部長 8.0 cm、內直徑 4.0 mm，如圖所示。管內載有壓強 $6.0\times10^{4}$ Pa 的氙氣，溫度為 20 °C。', True),
    ge(r'The flash tube in a camera flash unit is a cylindrical glass tube of internal length 8.0 cm and internal diameter 4.0 mm, as shown. It contains xenon at a pressure of $6.0\times10^{4}$ Pa and a temperature of 20 °C.', True),
    [P(2, 3, r'以 m$^{3}$ 為單位，求管內氙氣的體積。', r'Find the volume of the xenon in the tube in m$^{3}$.',
       r'$V=\pi r^{2}l=\pi(2.0\times10^{-3})^{2}(0.080)$ \quad 1M\\$=%s$ m$^{3}$ \quad 1A' % sci(V_),
       r'$V=\pi r^{2}l=\pi(2.0\times10^{-3})^{2}(0.080)$ \quad 1M\\$=%s$ m$^{3}$ \quad 1A' % sci(V_), '1M+1A'),
     P(2, 3, r'求管內氙氣的摩爾數。', r'Find the number of moles of xenon in the tube.',
       r'$n=\dfrac{(6.0\times10^{4})(%s)}{8.31\times293}$ \quad 1M\\$=%s$ mol \quad 1A' % (sci(V_), sci(n_)),
       r'$n=\dfrac{(6.0\times10^{4})(%s)}{8.31\times293}$ \quad 1M\\$=%s$ mol \quad 1A' % (sci(V_), sci(n_)), '1M+1A'),
     P(1, 2, r'求管內氙原子的數目。（每個氙分子只有一個原子）', r'Find the number of xenon atoms in the tube. (Each xenon molecule is a single atom.)',
       r'$N=nN_A=%s$ \quad 1A' % sci(n_ * NA), r'$N=nN_A=%s$ \quad 1A' % sci(n_ * NA), '1A')],
    fig_zh=tube('zh', '8.0 cm', r'內直徑\\4.0 mm', '氙氣'), fig_en=tube('en', '8.0 cm', r'internal\\diameter\\4.0 mm', 'xenon')))

# SQ9 易：找出學生的錯誤
n_ = 1.0e5 * 250e-6 / (R * 293)
nw = 1.0e5 * 250 / (R * 20)
Q.append(sq(1,
    gz(r'一名學生要計算 250 cm$^{3}$ 空氣的摩爾數，空氣的壓強為 $1.0\times10^{5}$ Pa，溫度為 20 °C。他的計算如下：' + r'\\' + r'$n=\dfrac{pV}{RT}=\dfrac{(1.0\times10^{5})(250)}{8.31\times20}=%s$ mol' % sci(nw)),
    ge(r'A student wants to calculate the number of moles in 250 cm$^{3}$ of air at a pressure of $1.0\times10^{5}$ Pa and a temperature of 20 °C. His working is:' + r'\\' + r'$n=\dfrac{pV}{RT}=\dfrac{(1.0\times10^{5})(250)}{8.31\times20}=%s$ mol' % sci(nw)),
    [P(2, 3, r'指出學生計算中的兩個錯誤。', r"Point out two mistakes in the student's working.",
       r'體積未由 cm$^{3}$ 換算為 m$^{3}$（應為 $2.50\times10^{-4}$ m$^{3}$） \quad 1\\溫度未換算為開爾文（應為 293 K） \quad 1',
       r'The volume is not converted from cm$^{3}$ to m$^{3}$ (it should be $2.50\times10^{-4}$ m$^{3}$) \quad 1\\The temperature is not converted to kelvin (it should be 293 K) \quad 1', '1+1'),
     P(2, 3, r'求正確的摩爾數。', r'Find the correct number of moles.',
       r'$n=\dfrac{(1.0\times10^{5})(2.50\times10^{-4})}{8.31\times293}$ \quad 1M\\$=%s$ mol \quad 1A' % sci(n_),
       r'$n=\dfrac{(1.0\times10^{5})(2.50\times10^{-4})}{8.31\times293}$ \quad 1M\\$=%s$ mol \quad 1A' % sci(n_), '1M+1A')]))

# SQ10 中：CO2 氣彈為單車胎充氣
mC, Vt, p0, T_ = 16, 1.2e-3, 1.0e5, 293
nC = mC / 44
na = p0 * Vt / (R * T_)
pC = nC * R * T_ / Vt
pf = p0 + pC
Q.append(sq(2,
    gz(r'一個單車胎充氣用的二氧化碳氣彈載有 16 g 二氧化碳，如圖所示。單車內胎的容積為 1.2 L，起初胎內有壓強 $1.0\times10^{5}$ Pa 的空氣。把氣彈內所有二氧化碳注入內胎，最後胎內氣體的溫度為 20 °C。假設內胎的容積不變，所有氣體都可當作理想氣體。（一摩爾二氧化碳的質量 = $44\times10^{-3}$ kg）'),
    ge(r'A carbon dioxide cartridge for inflating bicycle tyres contains 16 g of carbon dioxide, as shown. A bicycle inner tube has a volume of 1.2 L and initially contains air at a pressure of $1.0\times10^{5}$ Pa. All the carbon dioxide in the cartridge is injected into the inner tube, and finally the gas in the tube is at 20 °C. Assume the volume of the tube is unchanged and all gases can be treated as ideal gases. (mass of one mole of carbon dioxide = $44\times10^{-3}$ kg)'),
    [P(1, 2, r'求氣彈內二氧化碳的摩爾數。', r'Find the number of moles of carbon dioxide in the cartridge.',
       r'$n=\dfrac{16}{44}=%s$ mol \quad 1A' % sf(nC), r'$n=\dfrac{16}{44}=%s$ mol \quad 1A' % sf(nC), '1A'),
     P(2, 3, r'求內胎原有空氣的摩爾數（溫度為 20 °C）。', r'Find the number of moles of air originally in the tube (at 20 °C).',
       r'$n=\dfrac{(1.0\times10^{5})(1.2\times10^{-3})}{8.31\times293}$ \quad 1M\\$=%s$ mol \quad 1A' % sci(na),
       r'$n=\dfrac{(1.0\times10^{5})(1.2\times10^{-3})}{8.31\times293}$ \quad 1M\\$=%s$ mol \quad 1A' % sci(na), '1M+1A'),
     P(2, 3, r'求注入二氧化碳後胎內氣體的壓強。', r'Find the pressure of the gas in the tube after the carbon dioxide is injected.',
       r'$p=\dfrac{(n_\text{空氣}+n_{\text{CO}_2})RT}{V}=\dfrac{(%s+%s)(8.31)(293)}{1.2\times10^{-3}}$ \quad 1M\\$=%s$ Pa \quad 1A' % (sf(na), sf(nC), sci(pf)),
       r'$p=\dfrac{(n_\text{air}+n_{\text{CO}_2})RT}{V}=\dfrac{(%s+%s)(8.31)(293)}{1.2\times10^{-3}}$ \quad 1M\\$=%s$ Pa \quad 1A' % (sf(na), sf(nC), sci(pf)), '1M+1A'),
     P(2, 3, r'二氧化碳剛注入時，胎內氣體的溫度低於 20 °C。描述及解釋其後胎內壓強的變化。', r'Just after the carbon dioxide is injected, the gas in the tube is colder than 20 °C. Describe and explain how the pressure in the tube then changes.',
       r'壓強上升 \quad 1\\氣體由四周吸熱，溫度升至 20 °C；$n$、$V$ 不變，$p\propto T$ \quad 1',
       r'The pressure rises \quad 1\\The gas absorbs heat from the surroundings and warms to 20 °C; with $n$ and $V$ constant, $p\propto T$ \quad 1', '1+1')],
    fig_zh=cartridge('zh'), fig_en=cartridge('en')))

# SQ11 中：兩燒瓶連通
VX, pX, VY, pY, T_ = 1.5e-3, 2.4e5, 2.5e-3, 0.80e5, 300
nX, nY = pX * VX / (R * T_), pY * VY / (R * T_)
pf = (pX * VX + pY * VY) / (VX + VY)
Q.append(sq(2,
    gz(r'燒瓶 X（容積 1.5 L）載有壓強 $2.4\times10^{5}$ Pa 的氮氣，燒瓶 Y（容積 2.5 L）載有壓強 $0.80\times10^{5}$ Pa 的氮氣，兩者的溫度都是 300 K。兩燒瓶以附有活栓的細管連接，如圖所示。細管的容積可略去不計。'),
    ge(r'Flask X (volume 1.5 L) contains nitrogen at a pressure of $2.4\times10^{5}$ Pa and flask Y (volume 2.5 L) contains nitrogen at a pressure of $0.80\times10^{5}$ Pa; both are at 300 K. The flasks are connected by a narrow tube with a tap, as shown. The volume of the tube is negligible.'),
    [P(2, 3, r'求 X 和 Y 內氮氣的摩爾數。', r'Find the numbers of moles of nitrogen in X and in Y.',
       r'$n_X=\dfrac{(2.4\times10^{5})(1.5\times10^{-3})}{8.31\times300}=%s$ mol \quad 1A\\$n_Y=\dfrac{(0.80\times10^{5})(2.5\times10^{-3})}{8.31\times300}=%s$ mol \quad 1A' % (sf(nX), sf(nY)),
       r'$n_X=\dfrac{(2.4\times10^{5})(1.5\times10^{-3})}{8.31\times300}=%s$ mol \quad 1A\\$n_Y=\dfrac{(0.80\times10^{5})(2.5\times10^{-3})}{8.31\times300}=%s$ mol \quad 1A' % (sf(nX), sf(nY)), '1A+1A'),
     P(2, 3, r'打開活栓，溫度保持在 300 K。求最後的壓強。', r'The tap is opened and the temperature is kept at 300 K. Find the final pressure.',
       r'$p=\dfrac{(n_X+n_Y)RT}{V_X+V_Y}=\dfrac{(%s)(8.31)(300)}{4.0\times10^{-3}}$ \quad 1M\\$=%s$ Pa \quad 1A' % (sf(nX + nY), sci(pf)),
       r'$p=\dfrac{(n_X+n_Y)RT}{V_X+V_Y}=\dfrac{(%s)(8.31)(300)}{4.0\times10^{-3}}$ \quad 1M\\$=%s$ Pa \quad 1A' % (sf(nX + nY), sci(pf)), '1M+1A'),
     P(2, 3, r'打開活栓後，氮氣向哪個方向流動？解釋為何最後有些分子由 X 移到 Y。', r'After the tap is opened, in which direction does the nitrogen flow? Explain why some molecules end up moving from X to Y.',
       r'由 X 流向 Y \quad 1\\X 的壓強較高；氣體流動直至兩瓶壓強相等，最後 $n_X^{\prime}=\dfrac{pV_X}{RT}=%s$ mol，比原來少 \quad 1' % sf(pf * VX / (R * T_)),
       r'From X to Y \quad 1\\X is at a higher pressure; gas flows until the pressures are equal, and finally $n_X^{\prime}=\dfrac{pV_X}{RT}=%s$ mol, less than before \quad 1' % sf(pf * VX / (R * T_)), '1+1')],
    **figs(flasks, r'1.5 L\\$2.4\times10^{5}$ Pa', r'2.5 L\\$0.80\times10^{5}$ Pa')))

# SQ12 中：量度摩爾質量
m0, m1, V_, p_, T_ = 152.340, 153.246, 500e-6, 1.01e5, 295
mg = m1 - m0
n_ = p_ * V_ / (R * T_)
M12 = mg / n_
assert 43.5 < M12 < 44.5


def _tc(rows, cws, rh=0.62):
    W = sum(cws); H = rh * len(rows)
    b = PIC + r'\draw (0,0) rectangle (%.2f,%.2f);' % (W, -H)
    for r_ in range(1, len(rows)):
        b += r'\draw (0,%.2f) -- (%.2f,%.2f);' % (-r_ * rh, W, -r_ * rh)
    b += r'\draw (%.2f,0) -- (%.2f,%.2f);' % (cws[0], cws[0], -H)
    for r_, row in enumerate(rows):
        y = -(r_ + 0.5) * rh
        b += r'\node[right] at (0.1,%.2f) {%s};' % (y, row[0]) + r'\node at (%.2f,%.2f) {%s};' % (cws[0] + cws[1] / 2, y, row[1])
    return b + END


def tab12(L):
    if L == 'zh':
        rows = [('抽成真空的燒瓶的質量', '152.340 g'), ('注滿氣體後燒瓶的質量', '153.246 g'), ('燒瓶的容積', '500 cm$^{3}$'),
                ('氣體的壓強', r'$1.01\times10^{5}$ Pa'), ('氣體的溫度', '22 °C')]
        return _tc(rows, [4.4, 2.6])
    rows = [('mass of evacuated flask', '152.340 g'), ('mass of flask filled with gas', '153.246 g'), ('volume of flask', '500 cm$^{3}$'),
            ('pressure of gas', r'$1.01\times10^{5}$ Pa'), ('temperature of gas', '22 °C')]
    return _tc(rows, [5.0, 2.6])


Q.append(sq(2,
    gz(r'一名學生用以下方法找出某純氣體的摩爾質量：先量度一個抽成真空的燒瓶的質量，然後把氣體注入燒瓶，再量度其質量。結果如下表所示。'),
    ge(r'A student finds the molar mass of a pure gas as follows: the mass of an evacuated flask is measured, the flask is filled with the gas and its mass is measured again. The results are shown in the table.'),
    [P(1, 1, r'求燒瓶內氣體的質量。', r'Find the mass of the gas in the flask.',
       r'$m=153.246-152.340=%s$ g \quad 1A' % ('%.3f' % mg), r'$m=153.246-152.340=%s$ g \quad 1A' % ('%.3f' % mg), '1A'),
     P(2, 3, r'求燒瓶內氣體的摩爾數。', r'Find the number of moles of the gas in the flask.',
       r'$n=\dfrac{(1.01\times10^{5})(500\times10^{-6})}{8.31\times295}$ \quad 1M\\$=%s$ mol \quad 1A' % sf(n_),
       r'$n=\dfrac{(1.01\times10^{5})(500\times10^{-6})}{8.31\times295}$ \quad 1M\\$=%s$ mol \quad 1A' % sf(n_), '1M+1A'),
     P(2, 2, r'求氣體的摩爾質量（以 g mol$^{-1}$ 表示）。', r'Find the molar mass of the gas in g mol$^{-1}$.',
       r'$M=\dfrac{m}{n}=\dfrac{%s}{%s}$ \quad 1M\\$=%s$ g mol$^{-1}$ \quad 1A' % ('%.3f' % mg, sf(n_), sf(M12)),
       r'$M=\dfrac{m}{n}=\dfrac{%s}{%s}$ \quad 1M\\$=%s$ g mol$^{-1}$ \quad 1A' % ('%.3f' % mg, sf(n_), sf(M12)), '1M+1A'),
     P(1, 1, r'這氣體可能是氧氣（32 g mol$^{-1}$）、氬（40 g mol$^{-1}$）還是二氧化碳（44 g mol$^{-1}$）？', r'Is the gas likely to be oxygen (32 g mol$^{-1}$), argon (40 g mol$^{-1}$) or carbon dioxide (44 g mol$^{-1}$)?',
       r'二氧化碳 \quad 1A', r'carbon dioxide \quad 1A', '1A')],
    fig_zh=tab12('zh'), fig_en=tab12('en')))

# SQ13 中：熱氣球
Vb, p_, To, Ti, M_ = 2800, 1.0e5, 283, 363, 29e-3
mi = p_ * Vb / (R * Ti) * M_
mo = p_ * Vb / (R * To) * M_
Q.append(sq(2,
    gz(r'一個熱氣球的球囊容積為 2800 m$^{3}$。球囊內的空氣被加熱至 90 °C，而球外空氣的溫度為 10 °C。球內外空氣的壓強都是 $1.0\times10^{5}$ Pa。（一摩爾空氣的質量 = $29\times10^{-3}$ kg）'),
    ge(r'The envelope of a hot-air balloon has a volume of 2800 m$^{3}$. The air in the envelope is heated to 90 °C while the outside air is at 10 °C. The air inside and outside are both at a pressure of $1.0\times10^{5}$ Pa. (mass of one mole of air = $29\times10^{-3}$ kg)'),
    [P(2, 3, r'求球囊內空氣的質量。', r'Find the mass of the air in the envelope.',
       r'$m=\dfrac{pVM}{RT}=\dfrac{(1.0\times10^{5})(2800)(0.029)}{8.31\times363}$ \quad 1M\\$=%s$ kg \quad 1A' % sf(mi),
       r'$m=\dfrac{pVM}{RT}=\dfrac{(1.0\times10^{5})(2800)(0.029)}{8.31\times363}$ \quad 1M\\$=%s$ kg \quad 1A' % sf(mi), '1M+1A'),
     P(2, 3, r'若球囊內的空氣溫度與球外相同（10 °C），球囊內會有多少質量的空氣？由此求加熱期間有多少空氣被迫離開球囊。', r'If the air in the envelope were at the same temperature as outside (10 °C), what mass of air would the envelope hold? Hence find the mass of air forced out of the envelope during heating.',
       r'$m_{10}=\dfrac{(1.0\times10^{5})(2800)(0.029)}{8.31\times283}=%s$ kg \quad 1A\\離開的空氣 $=%s-%s=%s$ kg \quad 1A' % (sf(mo), sf(mo), sf(mi), sf(mo - mi)),
       r'$m_{10}=\dfrac{(1.0\times10^{5})(2800)(0.029)}{8.31\times283}=%s$ kg \quad 1A\\Air forced out $=%s-%s=%s$ kg \quad 1A' % (sf(mo), sf(mo), sf(mi), sf(mo - mi)), '1A+1A'),
     P(2, 3, r'解釋為何在相同壓強下，熱空氣的密度比冷空氣的小。', r'Explain why, at the same pressure, hot air is less dense than cold air.',
       r'由 $pV=nRT$，$p$ 相同時每單位體積的摩爾數 $\dfrac{n}{V}=\dfrac{p}{RT}$ \quad 1\\$T$ 較高，每單位體積的分子較少，所以密度較小 \quad 1',
       r'From $pV=nRT$, at the same $p$ the number of moles per unit volume is $\dfrac{n}{V}=\dfrac{p}{RT}$ \quad 1\\With a higher $T$ there are fewer molecules per unit volume, so the density is smaller \quad 1', '1+1')]))

# SQ14 中：胎壓計及行車後
Vt, pg, p0, T1, T2 = 0.025, 2.3e5, 1.0e5, 288, 313
pa = pg + p0
n_ = pa * Vt / (R * T1)
pa2 = pa * T2 / T1
Q.append(sq(2,
    gz(r'一個汽車輪胎的容積為 25 L。在 15 °C 的早上，胎壓計的讀數為 $2.3\times10^{5}$ Pa。胎壓計量度的是胎內壓強比大氣壓強高出的數值，大氣壓強為 $1.0\times10^{5}$ Pa。假設輪胎的容積不變。'),
    ge(r'A car tyre has a volume of 25 L. On a morning at 15 °C, the tyre gauge reads $2.3\times10^{5}$ Pa. The gauge measures how much the pressure in the tyre exceeds the atmospheric pressure, which is $1.0\times10^{5}$ Pa. Assume the volume of the tyre is constant.'),
    [P(1, 1, r'胎內空氣的實際壓強是多少？', r'What is the actual pressure of the air in the tyre?',
       r'$p=2.3\times10^{5}+1.0\times10^{5}=3.3\times10^{5}$ Pa \quad 1A', r'$p=2.3\times10^{5}+1.0\times10^{5}=3.3\times10^{5}$ Pa \quad 1A', '1A'),
     P(2, 3, r'求胎內空氣的摩爾數。', r'Find the number of moles of air in the tyre.',
       r'$n=\dfrac{(3.3\times10^{5})(25\times10^{-3})}{8.31\times288}$ \quad 1M\\$=%s$ mol \quad 1A' % sf(n_),
       r'$n=\dfrac{(3.3\times10^{5})(25\times10^{-3})}{8.31\times288}$ \quad 1M\\$=%s$ mol \quad 1A' % sf(n_), '1M+1A'),
     P(3, 4, r'行車一段時間後，胎內空氣的溫度升至 40 °C。胎壓計的讀數變為多少？', r'After driving for some time, the air in the tyre is at 40 °C. What is the new reading of the tyre gauge?',
       r'實際壓強 $p_2=3.3\times10^{5}\times\dfrac{313}{288}$ \quad 1M\\$=%s$ Pa \quad 1A\\讀數 $=%s-1.0\times10^{5}=%s$ Pa \quad 1A' % (sci(pa2), sci(pa2), sci(pa2 - p0)),
       r'Actual pressure $p_2=3.3\times10^{5}\times\dfrac{313}{288}$ \quad 1M\\$=%s$ Pa \quad 1A\\Reading $=%s-1.0\times10^{5}=%s$ Pa \quad 1A' % (sci(pa2), sci(pa2), sci(pa2 - p0)), '1M+1A+1A')]))

# SQ15 中：p–T 線圖（兩個容器）
nX = 200e3 * 2.0e-3 / (R * 400)
nY = 80e3 * 4.0e-3 / (R * 400)
p15 = nX * R * 300 / 4.0e-3
Q.append(sq(2,
    gz(r'樣本 X 載於一個 2.0 L 的剛性容器內，樣本 Y 載於一個 4.0 L 的剛性容器內。下圖顯示兩者的壓強 $p$ 隨絕對溫度 $T$ 的變化。'),
    ge(r'Sample X is kept in a rigid 2.0 L container and sample Y in a rigid 4.0 L container. The graph shows how the pressure $p$ of each varies with the absolute temperature $T$.'),
    [P(1, 2, r'解釋為何兩條線都穿過原點。', r'Explain why both lines pass through the origin.',
       r'$n$、$V$ 不變，由 $pV=nRT$，$p\propto T$ \quad 1', r'With $n$ and $V$ constant, $pV=nRT$ gives $p\propto T$ \quad 1', '1'),
     P(2, 3, r'求 X 的摩爾數。', r'Find the number of moles in X.',
       r'在 400 K 時 $p=200$ kPa：$n_X=\dfrac{(200\times10^{3})(2.0\times10^{-3})}{8.31\times400}$ \quad 1M\\$=%s$ mol \quad 1A' % sf(nX),
       r'At 400 K, $p=200$ kPa: $n_X=\dfrac{(200\times10^{3})(2.0\times10^{-3})}{8.31\times400}$ \quad 1M\\$=%s$ mol \quad 1A' % sf(nX), '1M+1A'),
     P(2, 3, r'一名學生說：「Y 的壓強較低，所以 Y 的分子較少。」通過計算評論這說法。', r'A student says, "Y has a lower pressure, so Y has fewer molecules." Comment on this statement with a calculation.',
       r'$n_Y=\dfrac{(80\times10^{3})(4.0\times10^{-3})}{8.31\times400}=%s$ mol \quad 1A\\$n_Y<n_X$，結論正確，但理由不足：比較分子數必須同時考慮體積（$n\propto pV$），不能只看壓強 \quad 1' % sf(nY),
       r'$n_Y=\dfrac{(80\times10^{3})(4.0\times10^{-3})}{8.31\times400}=%s$ mol \quad 1A\\$n_Y<n_X$, so the conclusion is correct but the reasoning is incomplete: the volume must also be considered ($n\propto pV$), not the pressure alone \quad 1' % sf(nY), '1A+1'),
     P(1, 2, r'把 X 的全部氣體移入一個 4.0 L 的容器，溫度為 300 K。求氣體的壓強。', r'All the gas of X is transferred to a 4.0 L container at 300 K. Find the pressure of the gas.',
       r'$p=\dfrac{%s\times8.31\times300}{4.0\times10^{-3}}=%s$ kPa \quad 1A' % (sf(nX), sf(p15 / 1e3)),
       r'$p=\dfrac{%s\times8.31\times300}{4.0\times10^{-3}}=%s$ kPa \quad 1A' % (sf(nX), sf(p15 / 1e3)), '1A')],
    fig=gr([([(0, 0), (400, 200)], 'very thick'), ([(0, 0), (400, 80)], 'very thick')], 400, 100, 240, 40, '$T$ / K', '$p$ / kPa',
           u_=1.0, lets=[(220, 150, 'X', 'above'), (350, 45, 'Y', 'below')])))

# SQ16 中：不同高度空氣的密度
alt = [('0', 101, 15), ('8.8', 33.7, -42)]
rho = [p * 1e3 * 0.029 / (R * (t + K0)) for _, p, t in alt]


def tab16(L):
    h = {'zh': ('高度 / km', '壓強 / kPa', '溫度 / °C'), 'en': ('height / km', 'pressure / kPa', 'temperature / °C')}[L]
    return table([(h[0], [a[0] for a in alt]), (h[1], [str(a[1]) for a in alt]), (h[2], [g(a[2]) for a in alt])], cw=1.5, hw=3.2)


Q.append(sq(2,
    gz(r'下表列出海平面（高度 0）及 8.8 km 高處的大氣壓強及氣溫。（一摩爾空氣的質量 = $29\times10^{-3}$ kg）'),
    ge(r'The table lists the atmospheric pressure and air temperature at sea level (height 0) and at a height of 8.8 km. (mass of one mole of air = $29\times10^{-3}$ kg)'),
    [P(2, 3, r'證明空氣的密度 $\rho=\dfrac{pM}{RT}$，其中 $M$ 是一摩爾空氣的質量。', r'Show that the density of air is $\rho=\dfrac{pM}{RT}$, where $M$ is the mass of one mole of air.',
       r'質量 $m=nM$，$\rho=\dfrac{m}{V}=\dfrac{nM}{V}$ \quad 1\\由 $pV=nRT$，$\dfrac{n}{V}=\dfrac{p}{RT}$，所以 $\rho=\dfrac{pM}{RT}$ \quad 1',
       r'Mass $m=nM$, $\rho=\dfrac{m}{V}=\dfrac{nM}{V}$ \quad 1\\From $pV=nRT$, $\dfrac{n}{V}=\dfrac{p}{RT}$, so $\rho=\dfrac{pM}{RT}$ \quad 1', '1+1'),
     P(2, 3, r'求海平面及 8.8 km 高處空氣的密度。', r'Find the density of air at sea level and at a height of 8.8 km.',
       r'$\rho_0=\dfrac{(101\times10^{3})(0.029)}{8.31\times288}=%s$ kg m$^{-3}$ \quad 1A\\$\rho_{8.8}=\dfrac{(33.7\times10^{3})(0.029)}{8.31\times231}=%s$ kg m$^{-3}$ \quad 1A' % (sf(rho[0]), sf(rho[1])),
       r'$\rho_0=\dfrac{(101\times10^{3})(0.029)}{8.31\times288}=%s$ kg m$^{-3}$ \quad 1A\\$\rho_{8.8}=\dfrac{(33.7\times10^{3})(0.029)}{8.31\times231}=%s$ kg m$^{-3}$ \quad 1A' % (sf(rho[0]), sf(rho[1])), '1A+1A'),
     P(2, 3, r'登山者每次呼吸吸入的空氣體積大致相同。在 8.8 km 高處，每次吸入的空氣分子數目是海平面的多少倍？由此解釋為何登山者在高處常需要帶備氧氣。', r'A climber inhales about the same volume of air in each breath. At 8.8 km, how many times the number of air molecules at sea level does each breath contain? Hence explain why climbers often need to carry oxygen at great heights.',
       r'分子數 $\propto\dfrac{p}{T}$（或 $\propto\rho$）：$\dfrac{%s}{%s}=%s$ 倍 \quad 1A\\每次呼吸吸入的氧分子少於海平面的一半，不足以供身體所需 \quad 1' % (sf(rho[1]), sf(rho[0]), sf(rho[1] / rho[0], 2)),
       r'Number of molecules $\propto\dfrac{p}{T}$ (or $\propto\rho$): $\dfrac{%s}{%s}=%s$ times \quad 1A\\Each breath takes in less than half the oxygen molecules at sea level, not enough for the body \quad 1' % (sf(rho[1]), sf(rho[0]), sf(rho[1] / rho[0], 2)), '1A+1')],
    fig_zh=tab16('zh'), fig_en=tab16('en')))

# SQ17 中：收集氫氣
V_, p_, T_ = 48e-6, 1.01e5, 295
n_ = p_ * V_ / (R * T_)
Q.append(sq(2,
    gz(r'一名學生把鎂帶放入稀酸中，以氣體注射器收集產生的氫氣，如圖所示。反應停止後，注射器內有 48 cm$^{3}$ 氫氣，壓強為 $1.01\times10^{5}$ Pa，溫度為 22 °C。（一摩爾氫氣的質量 = $2.0\times10^{-3}$ kg）', True),
    ge(r'A student puts magnesium ribbon into dilute acid and collects the hydrogen produced in a gas syringe, as shown. When the reaction stops, the syringe contains 48 cm$^{3}$ of hydrogen at a pressure of $1.01\times10^{5}$ Pa and a temperature of 22 °C. (mass of one mole of hydrogen = $2.0\times10^{-3}$ kg)', True),
    [P(2, 3, r'求收集到的氫氣的摩爾數。', r'Find the number of moles of hydrogen collected.',
       r'$n=\dfrac{(1.01\times10^{5})(48\times10^{-6})}{8.31\times295}$ \quad 1M\\$=%s$ mol \quad 1A' % sci(n_),
       r'$n=\dfrac{(1.01\times10^{5})(48\times10^{-6})}{8.31\times295}$ \quad 1M\\$=%s$ mol \quad 1A' % sci(n_), '1M+1A'),
     P(1, 2, r'求氫氣的質量。', r'Find the mass of the hydrogen.',
       r'$m=nM=%s$ kg \quad 1A' % sci(n_ * 2e-3), r'$m=nM=%s$ kg \quad 1A' % sci(n_ * 2e-3), '1A'),
     P(1, 2, r'求氫分子的數目。', r'Find the number of hydrogen molecules.',
       r'$N=nN_A=%s$ \quad 1A' % sci(n_ * NA), r'$N=nN_A=%s$ \quad 1A' % sci(n_ * NA), '1A'),
     P(1, 2, r'另一名學生代入溫度時用了 22 而不是 295。他算出的摩爾數是正確答案的多少倍？', r'Another student substitutes 22 instead of 295 for the temperature. How many times the correct answer is his number of moles?',
       r'$\dfrac{295}{22}=%s$ 倍 \quad 1A' % sf(295 / 22), r'$\dfrac{295}{22}=%s$ times \quad 1A' % sf(295 / 22), '1A')],
    fig_zh=syringe('zh', th=True, sealed=False, gas='氫氣', flask=True), fig_en=syringe('en', th=True, sealed=False, gas='hydrogen', flask=True)))

# SQ18 中：兩個容器比較
nX = 2.0e5 * 3.0e-3 / (R * 300)
nY = 4.0e5 * 1.0e-3 / (R * 400)
mX, mY = nX * 4, nY * 32
p18 = nY * R * 300 / 3.0e-3
Q.append(sq(2,
    gz(r'容器 X 和 Y 分別載有氦氣和氧氣，資料如圖所示。（一摩爾氦的質量 = 4.0 g；一摩爾氧氣的質量 = 32 g）'),
    ge(r'Containers X and Y hold helium and oxygen respectively, with the data shown in the figure. (mass of one mole of helium = 4.0 g; mass of one mole of oxygen = 32 g)'),
    [P(2, 3, r'求 X 和 Y 內氣體的摩爾數。', r'Find the numbers of moles of gas in X and in Y.',
       r'$n_X=\dfrac{(2.0\times10^{5})(3.0\times10^{-3})}{8.31\times300}=%s$ mol \quad 1A\\$n_Y=\dfrac{(4.0\times10^{5})(1.0\times10^{-3})}{8.31\times400}=%s$ mol \quad 1A' % (sf(nX), sf(nY)),
       r'$n_X=\dfrac{(2.0\times10^{5})(3.0\times10^{-3})}{8.31\times300}=%s$ mol \quad 1A\\$n_Y=\dfrac{(4.0\times10^{5})(1.0\times10^{-3})}{8.31\times400}=%s$ mol \quad 1A' % (sf(nX), sf(nY)), '1A+1A'),
     P(2, 3, r'哪一個容器內氣體的質量較大？以計算支持你的答案。', r'Which container holds the larger mass of gas? Support your answer with calculations.',
       r'$m_X=%s\times4.0=%s$ g，$m_Y=%s\times32=%s$ g \quad 1M\\Y 的質量較大（雖然 X 的分子較多） \quad 1A' % (sf(nX), sf(mX), sf(nY), sf(mY)),
       r'$m_X=%s\times4.0=%s$ g, $m_Y=%s\times32=%s$ g \quad 1M\\Y holds the larger mass (although X has more molecules) \quad 1A' % (sf(nX), sf(mX), sf(nY), sf(mY)), '1M+1A'),
     P(2, 3, r'把 Y 內的全部氧氣移入一個與 X 相同的空容器（3.0 L），溫度為 300 K。求氧氣的壓強。', r'All the oxygen in Y is transferred to an empty container identical to X (3.0 L) at 300 K. Find the pressure of the oxygen.',
       r'$p=\dfrac{n_YRT}{V}=\dfrac{%s\times8.31\times300}{3.0\times10^{-3}}$ \quad 1M\\$=%s$ Pa \quad 1A' % (sf(nY), sci(p18)),
       r'$p=\dfrac{n_YRT}{V}=\dfrac{%s\times8.31\times300}{3.0\times10^{-3}}$ \quad 1M\\$=%s$ Pa \quad 1A' % (sf(nY), sci(p18)), '1M+1A')],
    fig_zh=two_boxes('zh', '氦氣', r'3.0 L\\$2.0\times10^{5}$ Pa\\300 K', '氧氣', r'1.0 L\\$4.0\times10^{5}$ Pa\\400 K', wx=2.2, wy=1.4, hx=1.8, hy=1.1),
    fig_en=two_boxes('en', 'helium', r'3.0 L\\$2.0\times10^{5}$ Pa\\300 K', 'oxygen', r'1.0 L\\$4.0\times10^{5}$ Pa\\400 K', wx=2.2, wy=1.4, hx=1.8, hy=1.1)))

# SQ19 中：真空室
p_, T_, V_ = 1.0e-4, 295, 0.30
nv = p_ * NA / (R * T_)
nv0 = 1.0e5 * NA / (R * T_)
Q.append(sq(2,
    gz(r'一個容積 0.30 m$^{3}$ 的真空室被抽氣至壓強 $1.0\times10^{-4}$ Pa，溫度為 22 °C。', True),
    ge(r'A vacuum chamber of volume 0.30 m$^{3}$ is pumped down to a pressure of $1.0\times10^{-4}$ Pa at 22 °C.', True),
    [P(2, 3, r'求真空室內每立方米的氣體分子數目。', r'Find the number of gas molecules per cubic metre in the chamber.',
       r'$\dfrac{N}{V}=\dfrac{pN_A}{RT}=\dfrac{(1.0\times10^{-4})(6.02\times10^{23})}{8.31\times295}$ \quad 1M\\$=%s$ m$^{-3}$ \quad 1A' % sci(nv),
       r'$\dfrac{N}{V}=\dfrac{pN_A}{RT}=\dfrac{(1.0\times10^{-4})(6.02\times10^{23})}{8.31\times295}$ \quad 1M\\$=%s$ m$^{-3}$ \quad 1A' % sci(nv), '1M+1A'),
     P(1, 2, r'求真空室內氣體分子的總數。', r'Find the total number of gas molecules in the chamber.',
       r'$N=%s\times0.30=%s$ \quad 1A' % (sci(nv), sci(nv * V_)), r'$N=%s\times0.30=%s$ \quad 1A' % (sci(nv), sci(nv * V_)), '1A'),
     P(2, 3, r'一名學生說：「真空室內已經沒有氣體分子。」利用計算評論這說法。（可比較壓強為 $1.0\times10^{5}$ Pa 時每立方米的分子數目）', r'A student says, "There are no gas molecules left in the chamber." Comment on this statement with a calculation. (You may compare with the number of molecules per cubic metre at $1.0\times10^{5}$ Pa.)',
       r'在 $1.0\times10^{5}$ Pa 時 $\dfrac{N}{V}=%s$ m$^{-3}$，真空室內只是其 $10^{-9}$ \quad 1\\但仍有約 $%s$ 個分子，說法錯誤；「真空」只表示分子極少 \quad 1' % (sci(nv0), sci(nv * V_, 2)),
       r'At $1.0\times10^{5}$ Pa, $\dfrac{N}{V}=%s$ m$^{-3}$; the chamber has only $10^{-9}$ of this \quad 1\\But there are still about $%s$ molecules, so the statement is wrong; a "vacuum" only has very few molecules \quad 1' % (sci(nv0), sci(nv * V_, 2)), '1+1')]))

# SQ20 中：定容實驗數據
Ts = [20, 40, 60, 80]
ps = [101.0 * (t + K0) / 293 for t in Ts]
V20 = 50e-6
n20 = 101.0e3 * V20 / (R * 293)


def tab20(L):
    h = {'zh': ('溫度 $\\theta$ / °C', '壓強 $p$ / kPa'), 'en': ('temperature $\\theta$ / °C', 'pressure $p$ / kPa')}[L]
    return table([(h[0], [str(t) for t in Ts]), (h[1], ['%.1f' % p for p in ps])], cw=1.4, hw=3.4)


Q.append(sq(2,
    gz(r'一名學生把一支管口接到壓強感應器的密封注射器浸在水浴中，注射器內困有 50.0 cm$^{3}$ 空氣，體積保持不變。他改變水溫，記錄空氣的壓強，結果如下表所示。'),
    ge(r'A student immerses a sealed syringe, whose nozzle is connected to a pressure sensor, in a water bath. The syringe traps 50.0 cm$^{3}$ of air and the volume is kept constant. He varies the water temperature and records the pressure of the air, as shown in the table.'),
    [P(2, 3, r'把各溫度換算為 K，並計算每組數據的 $\dfrac{p}{T}$。這些結果說明甚麼？', r'Convert each temperature to K and calculate $\dfrac{p}{T}$ for each set of data. What do the results show?',
       r'$T$ = 293、313、333、353 K；$\dfrac{p}{T}$ 都約為 %s kPa K$^{-1}$ \quad 1A\\$p/T$ 恆定，即定容下 $p\propto T$ \quad 1' % sf(ps[0] / 293),
       r'$T$ = 293, 313, 333, 353 K; $\dfrac{p}{T}$ is about %s kPa K$^{-1}$ each time \quad 1A\\$p/T$ is constant, i.e. $p\propto T$ at constant volume \quad 1' % sf(ps[0] / 293), '1A+1'),
     P(2, 3, r'求注射器內空氣的摩爾數。', r'Find the number of moles of air in the syringe.',
       r'$n=\dfrac{(101.0\times10^{3})(50.0\times10^{-6})}{8.31\times293}$ \quad 1M\\$=%s$ mol \quad 1A' % sci(n20),
       r'$n=\dfrac{(101.0\times10^{3})(50.0\times10^{-6})}{8.31\times293}$ \quad 1M\\$=%s$ mol \quad 1A' % sci(n20), '1M+1A'),
     P(1, 2, r'寫出一項令讀數準確的實驗步驟。', r'State one step to make the readings accurate.',
       r'每次改變水溫後，等待一段時間並攪拌，讓空氣與水達至相同溫度才讀數（或連接感應器的管要短） \quad 1',
       r'After each change of water temperature, stir and wait so that the air reaches the water temperature before taking the reading (or use a short tube to the sensor) \quad 1', '1')],
    fig_zh=tab20('zh'), fig_en=tab20('en')))

# SQ21 中：沼氣池
V_, p_, T1, T2 = 3.0, 1.2e5, 308, 293
n_ = p_ * V_ / (R * T1)
mm = 0.60 * n_ * 0.016
p2 = p_ * T2 / T1
Q.append(sq(2,
    gz(r'一個沼氣池頂部的密封儲氣空間容積為 3.0 m$^{3}$，內有壓強 $1.2\times10^{5}$ Pa、溫度 35 °C 的沼氣。沼氣中 60\% 的分子是甲烷分子。（一摩爾甲烷的質量 = $16\times10^{-3}$ kg）'),
    ge(r'The sealed gas space at the top of a biogas digester has a volume of 3.0 m$^{3}$ and contains biogas at a pressure of $1.2\times10^{5}$ Pa and a temperature of 35 °C. 60\% of the molecules in the biogas are methane molecules. (mass of one mole of methane = $16\times10^{-3}$ kg)'),
    [P(2, 3, r'求儲氣空間內沼氣的總摩爾數。', r'Find the total number of moles of biogas in the gas space.',
       r'$n=\dfrac{(1.2\times10^{5})(3.0)}{8.31\times308}$ \quad 1M\\$=%s$ mol \quad 1A' % sf(n_),
       r'$n=\dfrac{(1.2\times10^{5})(3.0)}{8.31\times308}$ \quad 1M\\$=%s$ mol \quad 1A' % sf(n_), '1M+1A'),
     P(2, 2, r'求儲氣空間內甲烷的質量。', r'Find the mass of methane in the gas space.',
       r'$n_\text{甲烷}=0.60\times%s=%s$ mol \quad 1M\\$m=%s\times0.016=%s$ kg \quad 1A' % (sf(n_), sf(0.6 * n_), sf(0.6 * n_), sf(mm)),
       r'$n_\text{methane}=0.60\times%s=%s$ mol \quad 1M\\$m=%s\times0.016=%s$ kg \quad 1A' % (sf(n_), sf(0.6 * n_), sf(0.6 * n_), sf(mm)), '1M+1A'),
     P(2, 3, r'晚上沼氣冷卻至 20 °C，沒有氣體進出，儲氣空間的容積不變。求沼氣的新壓強。', r'At night the biogas cools to 20 °C, with no gas entering or leaving and the volume of the gas space unchanged. Find the new pressure of the biogas.',
       r'$p_2=1.2\times10^{5}\times\dfrac{293}{308}$ \quad 1M\\$=%s$ Pa \quad 1A' % sci(p2),
       r'$p_2=1.2\times10^{5}\times\dfrac{293}{308}$ \quad 1M\\$=%s$ Pa \quad 1A' % sci(p2), '1M+1A')]))

# SQ22 中：噴霧罐的推進氣體
Vg1, p1, T_ = 150e-6, 8.0e5, 298
n_ = p1 * Vg1 / (R * T_)
p2 = p1 * 150 / 400
Q.append(sq(2,
    gz(r'一個容積 400 cm$^{3}$ 的噴霧罐內裝有液體產品，罐頂有 150 cm$^{3}$ 的氮氣作推進氣體，壓強為 $8.0\times10^{5}$ Pa，溫度為 25 °C。按下噴嘴時，氮氣把液體推出罐外，但氮氣本身不會離開罐。'),
    ge(r'An aerosol can of volume 400 cm$^{3}$ contains a liquid product, with 150 cm$^{3}$ of nitrogen above it as the propellant at a pressure of $8.0\times10^{5}$ Pa and a temperature of 25 °C. When the nozzle is pressed, the nitrogen pushes the liquid out of the can, but the nitrogen itself does not leave the can.'),
    [P(2, 3, r'求罐內氮氣的摩爾數。', r'Find the number of moles of nitrogen in the can.',
       r'$n=\dfrac{(8.0\times10^{5})(150\times10^{-6})}{8.31\times298}$ \quad 1M\\$=%s$ mol \quad 1A' % sci(n_),
       r'$n=\dfrac{(8.0\times10^{5})(150\times10^{-6})}{8.31\times298}$ \quad 1M\\$=%s$ mol \quad 1A' % sci(n_), '1M+1A'),
     P(2, 3, r'液體全部用完時，氮氣佔據整個罐。假設溫度不變，求這時氮氣的壓強。', r'When all the liquid has been used, the nitrogen fills the whole can. Assuming the temperature is unchanged, find the pressure of the nitrogen.',
       r'$n$、$T$ 不變：$p_2=8.0\times10^{5}\times\dfrac{150}{400}$ \quad 1M\\$=%s$ Pa \quad 1A' % sci(p2),
       r'$n$ and $T$ constant: $p_2=8.0\times10^{5}\times\dfrac{150}{400}$ \quad 1M\\$=%s$ Pa \quad 1A' % sci(p2), '1M+1A'),
     P(2, 3, r'罐上寫着「切勿放近熱源」。用 $pV=nRT$ 解釋原因。', r'The can is labelled "Keep away from heat". Use $pV=nRT$ to explain why.',
       r'罐的容積不變，$n$ 不變，$p\propto T$ \quad 1\\受熱時罐內壓強大增，罐可能爆裂 \quad 1',
       r'The volume of the can and $n$ are fixed, so $p\propto T$ \quad 1\\When heated, the pressure inside rises greatly and the can may burst \quad 1', '1+1')]))

# SQ23 中：天然氣巴士氣缸
V_, p1, T1, p2, T2, M_ = 0.12, 2.0e7, 300, 6.0e6, 290, 16e-3
n1 = p1 * V_ / (R * T1)
n2 = p2 * V_ / (R * T2)
Q.append(sq(2,
    gz(r'一輛天然氣巴士的燃料缸容積為 0.12 m$^{3}$。加氣後，缸內天然氣的壓強為 $2.0\times10^{7}$ Pa，溫度為 27 °C。把天然氣當作理想的甲烷氣體。（一摩爾甲烷的質量 = $16\times10^{-3}$ kg）'),
    ge(r'The fuel tank of a natural-gas bus has a volume of 0.12 m$^{3}$. After refuelling, the gas in the tank is at a pressure of $2.0\times10^{7}$ Pa and a temperature of 27 °C. Treat the natural gas as ideal methane gas. (mass of one mole of methane = $16\times10^{-3}$ kg)'),
    [P(2, 3, r'求缸內天然氣的摩爾數。', r'Find the number of moles of natural gas in the tank.',
       r'$n_1=\dfrac{(2.0\times10^{7})(0.12)}{8.31\times300}$ \quad 1M\\$=%s$ mol \quad 1A' % sf(n1),
       r'$n_1=\dfrac{(2.0\times10^{7})(0.12)}{8.31\times300}$ \quad 1M\\$=%s$ mol \quad 1A' % sf(n1), '1M+1A'),
     P(1, 2, r'求缸內天然氣的質量。', r'Find the mass of natural gas in the tank.',
       r'$m_1=%s\times0.016=%s$ kg \quad 1A' % (sf(n1), sf(n1 * M_)), r'$m_1=%s\times0.016=%s$ kg \quad 1A' % (sf(n1), sf(n1 * M_)), '1A'),
     P(3, 4, r'行車一天後，缸內壓強降至 $6.0\times10^{6}$ Pa，溫度為 17 °C。求這天用去的天然氣質量。', r'After a day of driving, the pressure in the tank has fallen to $6.0\times10^{6}$ Pa and the temperature is 17 °C. Find the mass of natural gas used during the day.',
       r'$n_2=\dfrac{(6.0\times10^{6})(0.12)}{8.31\times290}=%s$ mol \quad 1M\\用去 $\Delta n=%s-%s=%s$ mol \quad 1M\\$\Delta m=%s\times0.016=%s$ kg \quad 1A' % (sf(n2), sf(n1), sf(n2), sf(n1 - n2), sf(n1 - n2), sf((n1 - n2) * M_)),
       r'$n_2=\dfrac{(6.0\times10^{6})(0.12)}{8.31\times290}=%s$ mol \quad 1M\\Used: $\Delta n=%s-%s=%s$ mol \quad 1M\\$\Delta m=%s\times0.016=%s$ kg \quad 1A' % (sf(n2), sf(n1), sf(n2), sf(n1 - n2), sf(n1 - n2), sf((n1 - n2) * M_)), '1M+1M+1A')],
    fig_zh=cylinder('zh', r'天然氣\\0.12 m$^{3}$'), fig_en=cylinder('en', r'natural\\gas\\0.12 m$^{3}$')))

# SQ24 中：兩個相同的氣球
V_, p_, T_ = 3.0e-3, 1.02e5, 291
n_ = p_ * V_ / (R * T_)
Q.append(sq(2,
    gz(r'兩個大小相同的氣球，一個充有氦氣，另一個充有二氧化碳。兩個氣球的體積都是 3.0 L，氣體的壓強都是 $1.02\times10^{5}$ Pa，溫度都是 18 °C。（一摩爾氦的質量 = 4.0 g；一摩爾二氧化碳的質量 = 44 g）'),
    ge(r'Two balloons of the same size are filled, one with helium and the other with carbon dioxide. Both balloons have a volume of 3.0 L, and the gas in each is at $1.02\times10^{5}$ Pa and 18 °C. (mass of one mole of helium = 4.0 g; mass of one mole of carbon dioxide = 44 g)'),
    [P(1, 2, r'解釋為何兩個氣球內的氣體分子數目相同。', r'Explain why the two balloons contain the same number of gas molecules.',
       r'$p$、$V$、$T$ 都相同，由 $n=\dfrac{pV}{RT}$，摩爾數（分子數）相同，與氣體種類無關 \quad 1',
       r'$p$, $V$ and $T$ are all the same, so from $n=\dfrac{pV}{RT}$ the numbers of moles (molecules) are equal, whatever the gas \quad 1', '1'),
     P(2, 3, r'求每個氣球內氣體的摩爾數。', r'Find the number of moles of gas in each balloon.',
       r'$n=\dfrac{(1.02\times10^{5})(3.0\times10^{-3})}{8.31\times291}$ \quad 1M\\$=%s$ mol \quad 1A' % sf(n_),
       r'$n=\dfrac{(1.02\times10^{5})(3.0\times10^{-3})}{8.31\times291}$ \quad 1M\\$=%s$ mol \quad 1A' % sf(n_), '1M+1A'),
     P(2, 3, r'求兩個氣球內氣體的質量。', r'Find the mass of the gas in each balloon.',
       r'氦：$%s\times4.0=%s$ g \quad 1A\\二氧化碳：$%s\times44=%s$ g \quad 1A' % (sf(n_), sf(n_ * 4), sf(n_), sf(n_ * 44)),
       r'Helium: $%s\times4.0=%s$ g \quad 1A\\Carbon dioxide: $%s\times44=%s$ g \quad 1A' % (sf(n_), sf(n_ * 4), sf(n_), sf(n_ * 44)), '1A+1A')]))

# SQ25 難：分子間距
p_, T_ = 1.01e5, 273
nv = p_ * NA / (R * T_)
v1 = 1 / nv
d25 = v1 ** (1 / 3)
Q.append(sq(3,
    gz(r'在 0 °C 及 $1.01\times10^{5}$ Pa 下，把空氣當作理想氣體。空氣分子的直徑約為 $3\times10^{-10}$ m。', True),
    ge(r'Air at 0 °C and $1.01\times10^{5}$ Pa is treated as an ideal gas. The diameter of an air molecule is about $3\times10^{-10}$ m.', True),
    [P(2, 3, r'求每立方米空氣所含的分子數目。', r'Find the number of molecules in each cubic metre of air.',
       r'$\dfrac{N}{V}=\dfrac{pN_A}{RT}=\dfrac{(1.01\times10^{5})(6.02\times10^{23})}{8.31\times273}$ \quad 1M\\$=%s$ m$^{-3}$ \quad 1A' % sci(nv),
       r'$\dfrac{N}{V}=\dfrac{pN_A}{RT}=\dfrac{(1.01\times10^{5})(6.02\times10^{23})}{8.31\times273}$ \quad 1M\\$=%s$ m$^{-3}$ \quad 1A' % sci(nv), '1M+1A'),
     P(2, 3, r'假設每個分子佔據一個小立方體。估算相鄰分子之間的平均距離。', r'Assume each molecule occupies a small cube. Estimate the mean distance between neighbouring molecules.',
       r'每個分子所佔的體積 $=\dfrac{1}{%s}=%s$ m$^{3}$ \quad 1M\\距離 $\approx\sqrt[3]{%s}=%s$ m \quad 1A' % (sci(nv), sci(v1), sci(v1), sci(d25)),
       r'Volume per molecule $=\dfrac{1}{%s}=%s$ m$^{3}$ \quad 1M\\Distance $\approx\sqrt[3]{%s}=%s$ m \quad 1A' % (sci(nv), sci(v1), sci(v1), sci(d25)), '1M+1A'),
     P(2, 3, r'理想氣體模型假設分子本身的體積可略去不計。利用 (b) 的結果評論這假設。', r'The ideal gas model assumes that the volume of the molecules themselves is negligible. Comment on this assumption using the result of (b).',
       r'平均距離約為分子直徑的 %s 倍 \quad 1\\分子本身只佔氣體體積的極小部分（約 $(3\times10^{-10}/%s)^{3}\approx%s$），所以假設合理 \quad 1' % (sf(d25 / 3e-10, 2), sci(d25, 2), sci((3e-10 / d25) ** 3, 1)),
       r'The mean distance is about %s times the molecular diameter \quad 1\\The molecules occupy only a tiny fraction of the gas volume (about $(3\times10^{-10}/%s)^{3}\approx%s$), so the assumption is reasonable \quad 1' % (sf(d25 / 3e-10, 2), sci(d25, 2), sci((3e-10 / d25) ** 3, 1)), '1+1')]))

# SQ26 難：連通燒瓶，一個加熱
VX, VY, p0, T0, TY = 1.0e-3, 2.0e-3, 1.2e5, 300, 450
nt = p0 * (VX + VY) / (R * T0)
pf = nt * R / (VX / T0 + VY / TY)
nY0 = p0 * VY / (R * T0)
nY1 = pf * VY / (R * TY)
TH26 = {'zh': ('300 K 水浴', '450 K 油浴'), 'en': ('bath at 300 K', 'bath at 450 K')}
Q.append(sq(3,
    gz(r'燒瓶 X（容積 1.0 L）和燒瓶 Y（容積 2.0 L）以細管連接。起初兩者都在 300 K，瓶內空氣的壓強為 $1.2\times10^{5}$ Pa。然後把 Y 放入 450 K 的油浴中，X 仍保持在 300 K，如圖所示。細管的容積可略去不計。'),
    ge(r'Flask X (volume 1.0 L) and flask Y (volume 2.0 L) are connected by a narrow tube. Initially both are at 300 K and the air inside is at a pressure of $1.2\times10^{5}$ Pa. Y is then placed in an oil bath at 450 K while X is kept at 300 K, as shown. The volume of the tube is negligible.'),
    [P(2, 3, r'求兩個燒瓶內空氣的總摩爾數。', r'Find the total number of moles of air in the two flasks.',
       r'$n=\dfrac{(1.2\times10^{5})(3.0\times10^{-3})}{8.31\times300}$ \quad 1M\\$=%s$ mol \quad 1A' % sf(nt),
       r'$n=\dfrac{(1.2\times10^{5})(3.0\times10^{-3})}{8.31\times300}$ \quad 1M\\$=%s$ mol \quad 1A' % sf(nt), '1M+1A'),
     P(3, 4, r'求最後瓶內空氣的壓強。', r'Find the final pressure of the air.',
       r'兩瓶壓強相同：$\dfrac{pV_X}{RT_X}+\dfrac{pV_Y}{RT_Y}=n$ \quad 1M\\$p\left(\dfrac{1.0\times10^{-3}}{300}+\dfrac{2.0\times10^{-3}}{450}\right)=%s\times8.31$ \quad 1M\\$p=%s$ Pa \quad 1A' % (sf(nt), sci(pf)),
       r'The pressures are equal: $\dfrac{pV_X}{RT_X}+\dfrac{pV_Y}{RT_Y}=n$ \quad 1M\\$p\left(\dfrac{1.0\times10^{-3}}{300}+\dfrac{2.0\times10^{-3}}{450}\right)=%s\times8.31$ \quad 1M\\$p=%s$ Pa \quad 1A' % (sf(nt), sci(pf)), '1M+1M+1A'),
     P(2, 3, r'有多少摩爾空氣由 Y 流到 X？', r'How many moles of air flow from Y to X?',
       r'原來 $n_Y=\dfrac{(1.2\times10^{5})(2.0\times10^{-3})}{8.31\times300}=%s$ mol；最後 $n_Y=\dfrac{(%s)(2.0\times10^{-3})}{8.31\times450}=%s$ mol \quad 1M\\流到 X 的空氣 $=%s$ mol \quad 1A' % (sf(nY0), sci(pf), sf(nY1), sci(nY0 - nY1)),
       r'Initially $n_Y=\dfrac{(1.2\times10^{5})(2.0\times10^{-3})}{8.31\times300}=%s$ mol; finally $n_Y=\dfrac{(%s)(2.0\times10^{-3})}{8.31\times450}=%s$ mol \quad 1M\\Air flowing to X $=%s$ mol \quad 1A' % (sf(nY0), sci(pf), sf(nY1), sci(nY0 - nY1)), '1M+1A')],
    fig_zh=flasks('zh', '1.0 L', '2.0 L', valve=False, th=TH26['zh']), fig_en=flasks('en', '1.0 L', '2.0 L', valve=False, th=TH26['en'])))

# SQ27 難：抽氣機次數
Vc, Vp = 3.0, 0.50
f = Vc / (Vc + Vp)
p5 = 1.0e5 * f ** 5
kmin = math.ceil(math.log(0.01) / math.log(f))
assert f ** (kmin - 1) > 0.01 > f ** kmin
Q.append(sq(3,
    r'一個 3.0 L 的玻璃容器內有壓強 $1.0\times10^{5}$ Pa 的空氣。用手動抽氣機抽氣：每一次，抽氣機 0.50 L 的空汽缸先與容器接通，空氣擴散至容器及汽缸內；然後汽缸與容器隔開，汽缸內的空氣被排出。整個過程溫度不變。',
    r'A 3.0 L glass container holds air at a pressure of $1.0\times10^{5}$ Pa. A hand vacuum pump is used: in each stroke, the empty 0.50 L cylinder of the pump is first connected to the container and the air spreads into both; the cylinder is then closed off from the container and its air is expelled. The temperature stays constant throughout.',
    [P(2, 3, r'證明每抽氣一次，容器內的壓強變為抽氣前的 $\dfrac{6}{7}$。', r'Show that after each stroke, the pressure in the container becomes $\dfrac{6}{7}$ of its value before the stroke.',
       r'接通時 $n$、$T$ 不變：$p_\text{後}(3.0+0.50)=p_\text{前}(3.0)$ \quad 1M\\$p_\text{後}=\dfrac{3.0}{3.5}p_\text{前}=\dfrac{6}{7}p_\text{前}$；隔開後容器內的空氣不再改變 \quad 1',
       r'On connection $n$ and $T$ are constant: $p_\text{after}(3.0+0.50)=p_\text{before}(3.0)$ \quad 1M\\$p_\text{after}=\dfrac{3.0}{3.5}p_\text{before}=\dfrac{6}{7}p_\text{before}$; after closing off, the air in the container no longer changes \quad 1', '1M+1'),
     P(2, 2, r'求抽氣 5 次後容器內的壓強。', r'Find the pressure in the container after 5 strokes.',
       r'$p=1.0\times10^{5}\times\left(\dfrac{6}{7}\right)^{5}$ \quad 1M\\$=%s$ Pa \quad 1A' % sci(p5),
       r'$p=1.0\times10^{5}\times\left(\dfrac{6}{7}\right)^{5}$ \quad 1M\\$=%s$ Pa \quad 1A' % sci(p5), '1M+1A'),
     P(2, 3, r'最少要抽氣多少次，容器內的壓強才會低於 $1.0\times10^{3}$ Pa？', r'What is the minimum number of strokes needed for the pressure in the container to fall below $1.0\times10^{3}$ Pa?',
       r'$\left(\dfrac{6}{7}\right)^{k}<0.010$，$k>\dfrac{\log 0.010}{\log(6/7)}=%s$ \quad 1M\\最少 %d 次 \quad 1A' % (sf(math.log(0.01) / math.log(f)), kmin),
       r'$\left(\dfrac{6}{7}\right)^{k}<0.010$, $k>\dfrac{\log 0.010}{\log(6/7)}=%s$ \quad 1M\\At least %d strokes \quad 1A' % (sf(math.log(0.01) / math.log(f)), kmin), '1M+1A')]))

# SQ28 難：氦氧混合氣
V_, p_, T_, mt = 5.0e-3, 6.0e5, 300, 20.0
nt = p_ * V_ / (R * T_)
xHe = (32 * nt - mt) / 28
xO = nt - xHe
Q.append(sq(3,
    gz(r'潛水員有時使用氦和氧的混合氣體。一個 5.0 L 的氣缸內載有這種混合氣體，總質量為 20.0 g，壓強為 $6.0\times10^{5}$ Pa，溫度為 27 °C。兩種氣體都可當作理想氣體。（一摩爾氦的質量 = 4.0 g；一摩爾氧氣的質量 = 32 g）'),
    ge(r'Divers sometimes use a mixture of helium and oxygen. A 5.0 L cylinder contains such a mixture of total mass 20.0 g at a pressure of $6.0\times10^{5}$ Pa and a temperature of 27 °C. Both gases can be treated as ideal gases. (mass of one mole of helium = 4.0 g; mass of one mole of oxygen = 32 g)'),
    [P(2, 3, r'求缸內氣體的總摩爾數。', r'Find the total number of moles of gas in the cylinder.',
       r'$n=\dfrac{(6.0\times10^{5})(5.0\times10^{-3})}{8.31\times300}$ \quad 1M\\$=%s$ mol \quad 1A' % sf(nt),
       r'$n=\dfrac{(6.0\times10^{5})(5.0\times10^{-3})}{8.31\times300}$ \quad 1M\\$=%s$ mol \quad 1A' % sf(nt), '1M+1A'),
     P(3, 4, r'求缸內氦和氧氣各自的摩爾數。', r'Find the number of moles of helium and of oxygen in the cylinder.',
       r'設氦為 $x$ mol：$4.0x+32(%s-x)=20.0$ \quad 1M\\$x=%s$ mol（氦） \quad 1A\\氧氣 $=%s-%s=%s$ mol \quad 1A' % (sf(nt), sf(xHe), sf(nt), sf(xHe), sf(xO)),
       r'Let helium be $x$ mol: $4.0x+32(%s-x)=20.0$ \quad 1M\\$x=%s$ mol (helium) \quad 1A\\Oxygen $=%s-%s=%s$ mol \quad 1A' % (sf(nt), sf(xHe), sf(nt), sf(xHe), sf(xO)), '1M+1A+1A'),
     P(1, 2, r'缸內的分子中，氧分子佔百分之幾？', r'What percentage of the molecules in the cylinder are oxygen molecules?',
       r'$\dfrac{%s}{%s}\times100\%%=%s\%%$ \quad 1A' % (sf(xO), sf(nt), sf(xO / nt * 100, 2)),
       r'$\dfrac{%s}{%s}\times100\%%=%s\%%$ \quad 1A' % (sf(xO), sf(nt), sf(xO / nt * 100, 2)), '1A')]))

# SQ29 難：漏氣（p–t 線圖）
V_, T_ = 20e-3, 300
dn = 2.0e5 * V_ / (R * T_)
rate = dn * NA / (10 * 3600)
Q.append(sq(3,
    gz(r'一個 20 L 的剛性氣缸慢慢漏氣，缸內氣體的溫度一直保持在 300 K。下圖顯示缸內壓強 $p$ 在 10 小時內隨時間 $t$ 的變化。', True),
    ge(r'A rigid 20 L gas cylinder leaks slowly while the gas inside stays at 300 K. The graph shows how the pressure $p$ in the cylinder varies with time $t$ over 10 hours.', True),
    [P(2, 3, r'求這 10 小時內漏出的氣體摩爾數。', r'Find the number of moles of gas that leaked out in these 10 hours.',
       r'$\Delta n=\dfrac{\Delta p\,V}{RT}=\dfrac{(5.0-3.0)\times10^{5}\times(20\times10^{-3})}{8.31\times300}$ \quad 1M\\$=%s$ mol \quad 1A' % sf(dn),
       r'$\Delta n=\dfrac{\Delta p\,V}{RT}=\dfrac{(5.0-3.0)\times10^{5}\times(20\times10^{-3})}{8.31\times300}$ \quad 1M\\$=%s$ mol \quad 1A' % sf(dn), '1M+1A'),
     P(2, 3, r'求平均每秒漏出的氣體分子數目。', r'Find the average number of gas molecules leaking out per second.',
       r'$\dfrac{%s\times6.02\times10^{23}}{10\times3600}$ \quad 1M\\$=%s$ s$^{-1}$ \quad 1A' % (sf(dn), sci(rate)),
       r'$\dfrac{%s\times6.02\times10^{23}}{10\times3600}$ \quad 1M\\$=%s$ s$^{-1}$ \quad 1A' % (sf(dn), sci(rate)), '1M+1A'),
     P(2, 3, r'一名學生說：「若漏氣的速率不變，再過 15 小時缸內便沒有氣體。」評論這說法。', r'A student says, "If the leak continues at the same rate, there will be no gas left in the cylinder after another 15 hours." Comment on this statement.',
       r'依線圖每小時降 $0.2\times10^{5}$ Pa，15 小時後壓強為零，但當缸內壓強降至大氣壓強（約 $1.0\times10^{5}$ Pa）時氣體便不再漏出 \quad 1\\所以缸內仍會留有氣體，說法錯誤（實際上壓強差變小，漏氣亦會減慢） \quad 1',
       r'The graph falls by $0.2\times10^{5}$ Pa per hour, giving zero pressure after 15 hours, but gas stops leaking once the pressure falls to atmospheric pressure (about $1.0\times10^{5}$ Pa) \quad 1\\So gas remains in the cylinder and the statement is wrong (in fact the leak slows as the pressure difference falls) \quad 1', '1+1')],
    fig=gr([([(0, 5.0), (10, 3.0)], 'very thick')], 10, 2, 6.0, 1.0, '$t$ / h', r'$p$ / $10^{5}$ Pa', u_=0.85)))

# SQ30 難：房間加熱，空氣離開
V_, p_, T1, T2 = 6.0 * 5.0 * 3.0, 1.01e5, 285, 297
n1 = p_ * V_ / (R * T1)
n2 = p_ * V_ / (R * T2)
dm = (n1 - n2) * 0.029
Q.append(sq(3,
    gz(r'一間長 6.0 m、闊 5.0 m、高 3.0 m 的房間內的空氣由 12 °C 加熱至 24 °C。窗戶打開了一條小縫，所以房間內的空氣壓強一直等於室外的大氣壓強 $1.01\times10^{5}$ Pa。（一摩爾空氣的質量 = $29\times10^{-3}$ kg）'),
    ge(r'The air in a room 6.0 m long, 5.0 m wide and 3.0 m high is heated from 12 °C to 24 °C. A window is slightly open, so the pressure of the air in the room stays equal to the outside atmospheric pressure of $1.01\times10^{5}$ Pa. (mass of one mole of air = $29\times10^{-3}$ kg)'),
    [P(2, 3, r'求在 12 °C 時房間內空氣的摩爾數。', r'Find the number of moles of air in the room at 12 °C.',
       r'$V=6.0\times5.0\times3.0=90$ m$^{3}$，$n_1=\dfrac{(1.01\times10^{5})(90)}{8.31\times285}$ \quad 1M\\$=%s$ mol \quad 1A' % sf(n1),
       r'$V=6.0\times5.0\times3.0=90$ m$^{3}$, $n_1=\dfrac{(1.01\times10^{5})(90)}{8.31\times285}$ \quad 1M\\$=%s$ mol \quad 1A' % sf(n1), '1M+1A'),
     P(3, 4, r'求加熱期間經窗戶離開房間的空氣質量。', r'Find the mass of air that leaves the room through the window during the heating.',
       r'$n_2=\dfrac{(1.01\times10^{5})(90)}{8.31\times297}=%s$ mol \quad 1M\\$\Delta n=%s-%s=%s$ mol \quad 1M\\$\Delta m=%s\times0.029=%s$ kg \quad 1A' % (sf(n2), sf(n1), sf(n2), sf(n1 - n2), sf(n1 - n2), sf(dm)),
       r'$n_2=\dfrac{(1.01\times10^{5})(90)}{8.31\times297}=%s$ mol \quad 1M\\$\Delta n=%s-%s=%s$ mol \quad 1M\\$\Delta m=%s\times0.029=%s$ kg \quad 1A' % (sf(n2), sf(n1), sf(n2), sf(n1 - n2), sf(n1 - n2), sf(dm)), '1M+1M+1A'),
     P(1, 2, r'若窗戶完全關緊而房間是密封的，加熱後房間內的空氣壓強會怎樣？', r'If the window were tightly shut and the room sealed, what would happen to the air pressure in the room after heating?',
       r'壓強會上升（$n$、$V$ 不變，$p\propto T$），升至約 $%s$ Pa \quad 1' % sci(p_ * T2 / T1),
       r'The pressure would rise ($n$ and $V$ constant, $p\propto T$), to about $%s$ Pa \quad 1' % sci(p_ * T2 / T1), '1')]))

# =====================================================================
# S 短計算（20）
# =====================================================================
def S2(diff, marks, lines, zh, en, az, ae, nA=False):
    Q.append(s(diff, marks, lines, gz(zh, nA), ge(en, nA), az, ae))


# S1 易
n_ = 1.2e5 * 2.4e-3 / (R * 303)
S2(1, 2, 3, r'一個 2.4 L 的密封容器內有壓強 $1.2\times10^{5}$ Pa、溫度 30 °C 的氮氣。求氮氣的摩爾數。',
   r'A sealed 2.4 L container holds nitrogen at a pressure of $1.2\times10^{5}$ Pa and a temperature of 30 °C. Find the number of moles of nitrogen.',
   r'$n=\dfrac{(1.2\times10^{5})(2.4\times10^{-3})}{8.31\times303}$ \quad 1M\\$=%s$ mol \quad 1A' % sf(n_),
   r'$n=\dfrac{(1.2\times10^{5})(2.4\times10^{-3})}{8.31\times303}$ \quad 1M\\$=%s$ mol \quad 1A' % sf(n_))

# S2 易
N_ = 5.0 / 20 * NA
Q.append(s(1, 2, 3, r'一摩爾氖的質量為 20 g。5.0 g 氖含有多少個氖原子？（每個氖分子只有一個原子）' + r'\\' + NAZ,
           r'The mass of one mole of neon is 20 g. How many neon atoms are there in 5.0 g of neon? (Each neon molecule is a single atom.)' + r'\\' + NAE,
           r'$n=\dfrac{5.0}{20}=0.25$ mol \quad 1M\\$N=0.25\times6.02\times10^{23}=%s$ \quad 1A' % sci(N_),
           r'$n=\dfrac{5.0}{20}=0.25$ mol \quad 1M\\$N=0.25\times6.02\times10^{23}=%s$ \quad 1A' % sci(N_)))

# S3 易
V_ = 0.80 * R * 283 / 9.0e4
S2(1, 2, 3, r'求 0.80 mol 理想氣體在 90 kPa 及 10 °C 下所佔的體積，答案以 L 表示。',
   r'Find the volume, in L, occupied by 0.80 mol of an ideal gas at 90 kPa and 10 °C.',
   r'$V=\dfrac{nRT}{p}=\dfrac{0.80\times8.31\times283}{90\times10^{3}}$ \quad 1M\\$=%s$ m$^{3}$ $=%s$ L \quad 1A' % (sci(V_), sf(V_ * 1e3)),
   r'$V=\dfrac{nRT}{p}=\dfrac{0.80\times8.31\times283}{90\times10^{3}}$ \quad 1M\\$=%s$ m$^{3}$ $=%s$ L \quad 1A' % (sci(V_), sf(V_ * 1e3)))

# S4 易
T_ = 1.4e5 * 3.0e-3 / (0.15 * R)
S2(1, 2, 3, r'0.15 mol 理想氣體載於 3.0 L 的容器內，壓強為 $1.4\times10^{5}$ Pa。求氣體的溫度，答案以 °C 表示。',
   r'0.15 mol of an ideal gas is kept in a 3.0 L container at a pressure of $1.4\times10^{5}$ Pa. Find the temperature of the gas in °C.',
   r'$T=\dfrac{pV}{nR}=\dfrac{(1.4\times10^{5})(3.0\times10^{-3})}{0.15\times8.31}=%s$ K \quad 1M\\$\theta=%s-273=%s$ °C \quad 1A' % (sf(T_), sf(T_), sf(T_ - K0)),
   r'$T=\dfrac{pV}{nR}=\dfrac{(1.4\times10^{5})(3.0\times10^{-3})}{0.15\times8.31}=%s$ K \quad 1M\\$\theta=%s-273=%s$ °C \quad 1A' % (sf(T_), sf(T_), sf(T_ - K0)))

# S5 易
n_ = 2.0e24 / NA
Q.append(s(1, 2, 3, r'一摩爾二氧化碳的質量為 44 g。求 $2.0\times10^{24}$ 個二氧化碳分子的質量。' + r'\\' + NAZ,
           r'The mass of one mole of carbon dioxide is 44 g. Find the mass of $2.0\times10^{24}$ carbon dioxide molecules.' + r'\\' + NAE,
           r'$n=\dfrac{2.0\times10^{24}}{6.02\times10^{23}}=%s$ mol \quad 1M\\$m=%s\times44=%s$ g \quad 1A' % (sf(n_), sf(n_), sf(n_ * 44)),
           r'$n=\dfrac{2.0\times10^{24}}{6.02\times10^{23}}=%s$ mol \quad 1M\\$m=%s\times44=%s$ g \quad 1A' % (sf(n_), sf(n_), sf(n_ * 44))))

# S6 易
p_ = 0.10 * R * 298 / 750e-6
S2(1, 3, 4, r'把 3.2 g 氧氣載於一個 750 cm$^{3}$ 的密封容器內，溫度為 25 °C。求氧氣的壓強。（一摩爾氧氣的質量 = 32 g）',
   r'3.2 g of oxygen is kept in a sealed 750 cm$^{3}$ container at 25 °C. Find the pressure of the oxygen. (mass of one mole of oxygen = 32 g)',
   r'$n=\dfrac{3.2}{32}=0.10$ mol \quad 1M\\$p=\dfrac{0.10\times8.31\times298}{750\times10^{-6}}$ \quad 1M\\$=%s$ Pa \quad 1A' % sci(p_),
   r'$n=\dfrac{3.2}{32}=0.10$ mol \quad 1M\\$p=\dfrac{0.10\times8.31\times298}{750\times10^{-6}}$ \quad 1M\\$=%s$ Pa \quad 1A' % sci(p_))

# S7 中：氦的密度
rho = 1.0e5 * 4.0e-3 / (R * 273)
S2(2, 2, 3, r'求氦在 $1.0\times10^{5}$ Pa 及 0 °C 下的密度。（一摩爾氦的質量 = $4.0\times10^{-3}$ kg）',
   r'Find the density of helium at $1.0\times10^{5}$ Pa and 0 °C. (mass of one mole of helium = $4.0\times10^{-3}$ kg)',
   r'$\rho=\dfrac{pM}{RT}=\dfrac{(1.0\times10^{5})(4.0\times10^{-3})}{8.31\times273}$ \quad 1M\\$=%s$ kg m$^{-3}$ \quad 1A' % sf(rho),
   r'$\rho=\dfrac{pM}{RT}=\dfrac{(1.0\times10^{5})(4.0\times10^{-3})}{8.31\times273}$ \quad 1M\\$=%s$ kg m$^{-3}$ \quad 1A' % sf(rho))

# S8 中：每 cm3 分子數
nv = 1.0e5 * NA / (R * 293)
S2(2, 3, 4, r'求在 $1.0\times10^{5}$ Pa 及 20 °C 下，每立方厘米（cm$^{3}$）空氣所含的分子數目。',
   r'Find the number of molecules in each cubic centimetre (cm$^{3}$) of air at $1.0\times10^{5}$ Pa and 20 °C.',
   r'$\dfrac{N}{V}=\dfrac{pN_A}{RT}=\dfrac{(1.0\times10^{5})(6.02\times10^{23})}{8.31\times293}$ \quad 1M\\$=%s$ m$^{-3}$ \quad 1A\\每 cm$^{3}$：$%s$ \quad 1A' % (sci(nv), sci(nv * 1e-6)),
   r'$\dfrac{N}{V}=\dfrac{pN_A}{RT}=\dfrac{(1.0\times10^{5})(6.02\times10^{23})}{8.31\times293}$ \quad 1M\\$=%s$ m$^{-3}$ \quad 1A\\Per cm$^{3}$: $%s$ \quad 1A' % (sci(nv), sci(nv * 1e-6)), True)

# S9 中：開口玻璃瓶加熱
Q.append(s(2, 2, 3, r'一個開口的空玻璃瓶放在焗爐內，由 20 °C 加熱至 80 °C，瓶內空氣的壓強一直等於大氣壓強。玻璃瓶的膨脹可略去不計。加熱後瓶內的空氣質量是原來的多少倍？',
           r'An open empty glass bottle in an oven is heated from 20 °C to 80 °C, and the pressure of the air inside stays equal to the atmospheric pressure. The expansion of the bottle is negligible. What fraction of the original mass of air remains in the bottle after heating?',
           r'$p$、$V$ 不變，$n\propto\dfrac{1}{T}$ \quad 1M\\$\dfrac{m_2}{m_1}=\dfrac{293}{353}=%s$ \quad 1A' % sf(293 / 353),
           r'$p$ and $V$ constant, so $n\propto\dfrac{1}{T}$ \quad 1M\\$\dfrac{m_2}{m_1}=\dfrac{293}{353}=%s$ \quad 1A' % sf(293 / 353)))

# S10 中：錶壓強
n_ = 4.0e5 * 0.012 / (R * 291)
S2(2, 3, 4, r'一個 12 L 的氣缸在 18 °C 時，壓強計顯示缸內壓強比大氣壓強高 $3.0\times10^{5}$ Pa。大氣壓強為 $1.0\times10^{5}$ Pa。求缸內氣體的摩爾數。',
   r'A 12 L gas cylinder at 18 °C has a gauge showing that the pressure inside exceeds the atmospheric pressure by $3.0\times10^{5}$ Pa. The atmospheric pressure is $1.0\times10^{5}$ Pa. Find the number of moles of gas in the cylinder.',
   r'$p=3.0\times10^{5}+1.0\times10^{5}=4.0\times10^{5}$ Pa \quad 1A\\$n=\dfrac{(4.0\times10^{5})(12\times10^{-3})}{8.31\times291}$ \quad 1M\\$=%s$ mol \quad 1A' % sf(n_),
   r'$p=3.0\times10^{5}+1.0\times10^{5}=4.0\times10^{5}$ Pa \quad 1A\\$n=\dfrac{(4.0\times10^{5})(12\times10^{-3})}{8.31\times291}$ \quad 1M\\$=%s$ mol \quad 1A' % sf(n_))

# S11 中：求摩爾質量
n_ = 1.0e5 * 250e-6 / (R * 300)
M11 = 0.45 / n_
S2(2, 3, 4, r'一個 250 cm$^{3}$ 的燒瓶內有 0.45 g 某氣體，壓強為 $1.0\times10^{5}$ Pa，溫度為 27 °C。求這氣體的摩爾質量，答案以 g mol$^{-1}$ 表示。',
   r'A 250 cm$^{3}$ flask contains 0.45 g of a gas at a pressure of $1.0\times10^{5}$ Pa and a temperature of 27 °C. Find the molar mass of the gas in g mol$^{-1}$.',
   r'$n=\dfrac{(1.0\times10^{5})(250\times10^{-6})}{8.31\times300}$ \quad 1M\\$=%s$ mol \quad 1A\\$M=\dfrac{0.45}{%s}=%s$ g mol$^{-1}$ \quad 1A' % (sci(n_), sci(n_), sf(M11)),
   r'$n=\dfrac{(1.0\times10^{5})(250\times10^{-6})}{8.31\times300}$ \quad 1M\\$=%s$ mol \quad 1A\\$M=\dfrac{0.45}{%s}=%s$ g mol$^{-1}$ \quad 1A' % (sci(n_), sci(n_), sf(M11)))

# S12 中：分子數之比
rA, rB = 150 * 2.0 / 300, 80 * 5.0 / 400
assert close(rA, rB)
Q.append(s(2, 2, 3, r'容器 P 的容積為 2.0 L，載有 150 kPa、27 °C 的氣體；容器 Q 的容積為 5.0 L，載有 80 kPa、127 °C 的氣體。求 P 與 Q 內氣體分子數目之比。',
           r'Container P has a volume of 2.0 L and holds gas at 150 kPa and 27 °C; container Q has a volume of 5.0 L and holds gas at 80 kPa and 127 °C. Find the ratio of the number of gas molecules in P to that in Q.',
           r'$N\propto\dfrac{pV}{T}$：$\dfrac{N_P}{N_Q}=\dfrac{150\times2.0/300}{80\times5.0/400}$ \quad 1M\\$=\dfrac{1.0}{1.0}=1.0$，即 1 : 1 \quad 1A',
           r'$N\propto\dfrac{pV}{T}$: $\dfrac{N_P}{N_Q}=\dfrac{150\times2.0/300}{80\times5.0/400}$ \quad 1M\\$=\dfrac{1.0}{1.0}=1.0$, i.e. 1 : 1 \quad 1A'))

# S13 中：放出的氬氣質量
dn = 3.0e5 * 0.050 / (R * 293)
S2(2, 3, 4, r'一個 50 L 的氬氣缸在 20 °C 下放出部分氬氣，缸內壓強由 $1.2\times10^{6}$ Pa 降至 $9.0\times10^{5}$ Pa，溫度不變。求放出的氬氣質量。（一摩爾氬的質量 = $40\times10^{-3}$ kg）',
   r'Some argon is released from a 50 L argon cylinder at 20 °C, and the pressure inside falls from $1.2\times10^{6}$ Pa to $9.0\times10^{5}$ Pa with the temperature unchanged. Find the mass of argon released. (mass of one mole of argon = $40\times10^{-3}$ kg)',
   r'$\Delta n=\dfrac{\Delta p\,V}{RT}=\dfrac{(3.0\times10^{5})(50\times10^{-3})}{8.31\times293}$ \quad 1M\\$=%s$ mol \quad 1A\\$\Delta m=%s\times0.040=%s$ kg \quad 1A' % (sf(dn), sf(dn), sf(dn * 0.040)),
   r'$\Delta n=\dfrac{\Delta p\,V}{RT}=\dfrac{(3.0\times10^{5})(50\times10^{-3})}{8.31\times293}$ \quad 1M\\$=%s$ mol \quad 1A\\$\Delta m=%s\times0.040=%s$ kg \quad 1A' % (sf(dn), sf(dn), sf(dn * 0.040)))

# S14 中：真空保鮮盒內剩下的空氣質量（原為連通容器，與 MC40、SQ11 重複，改為不同情境）
m14 = 3.0e4 * 0.80e-3 * 0.029 / (R * 293)
S2(2, 2, 3, r'一個容積 0.80 L 的真空保鮮盒用手泵抽氣後，盒內剩下的空氣壓強為 $3.0\times10^{4}$ Pa，溫度為 20 °C。求盒內剩下的空氣質量。（一摩爾空氣的質量 = $29\times10^{-3}$ kg）',
   r'After air is pumped out of a 0.80 L vacuum food container with a hand pump, the air left inside is at a pressure of $3.0\times10^{4}$ Pa and a temperature of 20 °C. Find the mass of the air left in the container. (mass of one mole of air = $29\times10^{-3}$ kg)',
   r'$m=nM=\dfrac{pVM}{RT}=\dfrac{(3.0\times10^{4})(0.80\times10^{-3})(0.029)}{8.31\times293}$ \quad 1M\\$=%s$ kg（即 %s g） \quad 1A' % (sci(m14), sf(m14 * 1e3)),
   r'$m=nM=\dfrac{pVM}{RT}=\dfrac{(3.0\times10^{4})(0.80\times10^{-3})(0.029)}{8.31\times293}$ \quad 1M\\$=%s$ kg (i.e. %s g) \quad 1A' % (sci(m14), sf(m14 * 1e3)))

# S15 中：泵入的摩爾數
dn = 3.5e5 * 2.0e-3 / (R * 293)
S2(2, 2, 3, r'一條 2.0 L 的單車內胎起初有壓強 $1.0\times10^{5}$ Pa 的空氣。打氣後胎內壓強升至 $4.5\times10^{5}$ Pa。打氣前後空氣的溫度都是 20 °C，內胎的容積不變。求泵入了多少摩爾空氣。',
   r'A 2.0 L bicycle inner tube initially contains air at $1.0\times10^{5}$ Pa. After pumping, the pressure in the tube is $4.5\times10^{5}$ Pa. The air is at 20 °C before and after, and the volume of the tube is unchanged. Find the number of moles of air pumped in.',
   r'$\Delta n=\dfrac{(4.5-1.0)\times10^{5}\times(2.0\times10^{-3})}{8.31\times293}$ \quad 1M\\$=%s$ mol \quad 1A' % sf(dn),
   r'$\Delta n=\dfrac{(4.5-1.0)\times10^{5}\times(2.0\times10^{-3})}{8.31\times293}$ \quad 1M\\$=%s$ mol \quad 1A' % sf(dn))

# S16 中：潛水員呼出的氣泡
V2 = 1.5 * 4.0e5 / 1.0e5 * 293 / 277
Q.append(s(2, 2, 3, r'潛水員在水下呼出一個 1.5 cm$^{3}$ 的氣泡，該處的壓強為 $4.0\times10^{5}$ Pa，水溫為 4 °C。氣泡升至水面，水面的壓強為 $1.0\times10^{5}$ Pa，水溫為 20 °C。求氣泡在水面時的體積。',
           r'A diver breathes out a 1.5 cm$^{3}$ bubble under water, where the pressure is $4.0\times10^{5}$ Pa and the water temperature is 4 °C. The bubble rises to the surface, where the pressure is $1.0\times10^{5}$ Pa and the water temperature is 20 °C. Find the volume of the bubble at the surface.',
           r'$\dfrac{p_1V_1}{T_1}=\dfrac{p_2V_2}{T_2}$：$V_2=1.5\times\dfrac{4.0\times10^{5}}{1.0\times10^{5}}\times\dfrac{293}{277}$ \quad 1M\\$=%s$ cm$^{3}$ \quad 1A' % sf(V2),
           r'$\dfrac{p_1V_1}{T_1}=\dfrac{p_2V_2}{T_2}$: $V_2=1.5\times\dfrac{4.0\times10^{5}}{1.0\times10^{5}}\times\dfrac{293}{277}$ \quad 1M\\$=%s$ cm$^{3}$ \quad 1A' % sf(V2)))

# S17 難：由氣樽減輕的質量求新壓強（原為混合氣體，與 MC48、SQ28 重複，改為不同情境）
dn17 = 0.80 / 0.032
dp17 = dn17 * R * 293 / 0.040
p17 = 1.5e7 - dp17
S2(3, 3, 4, r'一個 40 L 的焊接用氧氣樽在 20 °C 時，樽內氧氣的壓強為 $1.5\times10^{7}$ Pa。使用一段時間後，把氧氣樽再秤一次，發現它的質量減少了 0.80 kg，樽內氧氣的溫度仍為 20 °C。求這時樽內氧氣的壓強。（一摩爾氧氣的質量 = $32\times10^{-3}$ kg）',
   r'A 40 L oxygen cylinder for welding contains oxygen at a pressure of $1.5\times10^{7}$ Pa at 20 °C. After some use, the cylinder is weighed again and its mass is found to have decreased by 0.80 kg, with the oxygen inside still at 20 °C. Find the pressure of the oxygen in the cylinder now. (mass of one mole of oxygen = $32\times10^{-3}$ kg)',
   r'用去的氧氣 $\Delta n=\dfrac{0.80}{0.032}=%s$ mol \quad 1M\\$\Delta p=\dfrac{\Delta n\,RT}{V}=\dfrac{%s\times8.31\times293}{40\times10^{-3}}=%s$ Pa \quad 1M\\$p=1.5\times10^{7}-%s=%s$ Pa \quad 1A' % (sf(dn17), sf(dn17), sci(dp17), sci(dp17), sci(p17)),
   r'Oxygen used: $\Delta n=\dfrac{0.80}{0.032}=%s$ mol \quad 1M\\$\Delta p=\dfrac{\Delta n\,RT}{V}=\dfrac{%s\times8.31\times293}{40\times10^{-3}}=%s$ Pa \quad 1M\\$p=1.5\times10^{7}-%s=%s$ Pa \quad 1A' % (sf(dn17), sf(dn17), sci(dp17), sci(dp17), sci(p17)))

# S18 難：等容燒瓶一個加熱
pf = 2 * 1.0e5 / (1 + 290 / 360)
Q.append(s(3, 3, 4, r'兩個各 1.5 L 的燒瓶以細管連接，起初都在 290 K，瓶內空氣的壓強為 $1.0\times10^{5}$ Pa。把其中一個燒瓶加熱至 360 K，另一個保持在 290 K。求最後瓶內空氣的壓強。細管的容積可略去不計。',
           r'Two flasks of 1.5 L each are connected by a narrow tube. Initially both are at 290 K and the air inside is at $1.0\times10^{5}$ Pa. One flask is heated to 360 K while the other is kept at 290 K. Find the final pressure of the air. The volume of the tube is negligible.',
           r'總摩爾數不變：$\dfrac{pV}{R(290)}+\dfrac{pV}{R(360)}=\dfrac{2(1.0\times10^{5})V}{R(290)}$ \quad 1M+1M\\$p=%s$ Pa \quad 1A' % sci(pf),
           r'Total moles unchanged: $\dfrac{pV}{R(290)}+\dfrac{pV}{R(360)}=\dfrac{2(1.0\times10^{5})V}{R(290)}$ \quad 1M+1M\\$p=%s$ Pa \quad 1A' % sci(pf)))

# S19 難：分子平均間距
v1 = R * 400 / (2.0e5 * NA)
S2(3, 3, 4, r'某理想氣體的壓強為 $2.0\times10^{5}$ Pa，溫度為 400 K。假設每個分子佔據一個小立方體，估算相鄰分子之間的平均距離。',
   r'An ideal gas is at a pressure of $2.0\times10^{5}$ Pa and a temperature of 400 K. Assuming each molecule occupies a small cube, estimate the mean distance between neighbouring molecules.',
   r'$\dfrac{V}{N}=\dfrac{RT}{pN_A}=\dfrac{8.31\times400}{(2.0\times10^{5})(6.02\times10^{23})}$ \quad 1M\\$=%s$ m$^{3}$ \quad 1A\\距離 $=\sqrt[3]{%s}=%s$ m \quad 1A' % (sci(v1), sci(v1), sci(v1 ** (1 / 3))),
   r'$\dfrac{V}{N}=\dfrac{RT}{pN_A}=\dfrac{8.31\times400}{(2.0\times10^{5})(6.02\times10^{23})}$ \quad 1M\\$=%s$ m$^{3}$ \quad 1A\\Distance $=\sqrt[3]{%s}=%s$ m \quad 1A' % (sci(v1), sci(v1), sci(v1 ** (1 / 3))), True)

# S20 難：火星與地球表面大氣的分子數密度之比（原為抽氣次數，與 MC43、SQ27 重複，改為不同情境）
r20 = (6.0e2 / 210) / (1.01e5 / 288)
assert 8.1e-3 < r20 < 8.2e-3
Q.append(s(3, 3, 4, r'火星表面大氣的壓強約為 $6.0\times10^{2}$ Pa，溫度約為 −63 °C；地球表面大氣的壓強為 $1.01\times10^{5}$ Pa，溫度為 15 °C。把兩者的大氣都當作理想氣體。火星表面每立方米大氣所含的分子數目是地球表面的多少倍？',
           r"At the surface of Mars, the atmospheric pressure is about $6.0\times10^{2}$ Pa and the temperature is about −63 °C; at the surface of the Earth, the atmospheric pressure is $1.01\times10^{5}$ Pa and the temperature is 15 °C. Treat both atmospheres as ideal gases. The number of molecules per cubic metre of atmosphere at the surface of Mars is how many times that at the Earth's surface?",
           r'$\dfrac{N}{V}=\dfrac{pN_A}{RT}\propto\dfrac{p}{T}$ \quad 1M\\$T_\text{火星}=-63+273=210$ K，$T_\text{地球}=15+273=288$ K；兩者之比 $=\dfrac{6.0\times10^{2}/210}{1.01\times10^{5}/288}$ \quad 1M\\$=%s$ 倍 \quad 1A' % sci(r20),
           r'$\dfrac{N}{V}=\dfrac{pN_A}{RT}\propto\dfrac{p}{T}$ \quad 1M\\$T_\text{Mars}=-63+273=210$ K, $T_\text{Earth}=15+273=288$ K; ratio $=\dfrac{6.0\times10^{2}/210}{1.01\times10^{5}/288}$ \quad 1M\\$=%s$ times \quad 1A' % sci(r20)))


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
                    assert len(set(q[k])) == 4, q[k]
        if q['kind'] == 'SQ':
            assert 2 <= sum(p['marks'] for p in q['parts']) <= 8 and 2 <= len(q['parts']) <= 4
        if q['kind'] == 'S':
            assert 2 <= q['marks'] <= 3
    kinds = Counter(q['kind'] for q in Q)
    assert kinds == {'MC': 50, 'SQ': 30, 'S': 20}, kinds
    dd = Counter(q['diff'] for q in Q)
    assert 25 <= dd[1] <= 35 and 45 <= dd[2] <= 55 and 15 <= dd[3] <= 25, dd
    assert sum(1 for q in Q if q['kind'] == 'SQ' and ('fig' in q or 'fig_zh' in q)) >= 15
    return kinds, dd, Counter(q['answer'] for q in Q if q['kind'] == 'MC')


_r = _selfcheck()
if __name__ == '__main__':
    print(_r)
