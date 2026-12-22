# C6 新題批次 C6-b2：程差與亮紋暗紋（path）、單縫衍射（single）
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
from figlib import thermometer, bulb  # noqa: F401（本批次沒有用到溫度計及燈泡）
import math

TOPICS = {'path': {'zh': '程差與亮紋暗紋', 'en': 'Path difference and bright and dark fringes'},
          'single': {'zh': '單縫衍射', 'en': 'Single-slit diffraction'}}
CUR = 'path'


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
    e = math.floor(math.log10(abs(x)))
    m = x / 10 ** e
    if round(m, n - 1) >= 10:
        e += 1; m = x / 10 ** e
    return r'%s\times10^{%d}' % ('%.*f' % (n - 1, m), e)


def near(a, b, tol=1e-9):
    return abs(a - b) <= tol * max(1.0, abs(a), abs(b))


# ---------------- 題目 helper ----------------
CHECK = []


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


def P(marks, lines, zh, en, ms_zh, ms_en, mark):
    return {'marks': marks, 'lines': lines, 'zh': zh, 'en': en, 'ms_zh': ms_zh, 'ms_en': ms_en, 'mark': mark}


def s(diff, marks, lines, zh, en, ans_zh, ans_en, **kw):
    d = {'kind': 'S', 'diff': diff, 'topic': CUR, 'marks': marks, 'lines': lines, 'zh': zh, 'en': en,
         'ans_zh': ans_zh, 'ans_en': ans_en}
    d.update(kw)
    return d


def figs(fn, *a, **k):
    return {'fig_zh': fn('zh', *a, **k), 'fig_en': fn('en', *a, **k)}


# ---------------- 圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round]'
END = r'\end{tikzpicture}'
W = {'zh': {'gen': '信號發生器', 'walk': '收聽路線', 'rx': '接收器移動路徑', 'tank': '水波槽（俯視）',
            'crest': '波峰', 'trough': '波谷', 'screen': '屏幕', 'laser': '激光', 'slit': '單縫',
            'water': '水', 'pos': '位置', 'int': '強度', 'sig': '訊號強度', 'along': '沿 XY 的位置',
            'strip': '屏幕上的條紋（灰色部分為亮紋）', 'T': '發射器 T', 'R': '接收器 R', 'plate': '金屬板',
            'arc': 'R 的移動路徑', 'adj': '闊度可調的單縫', 'mic': '咪高峰'},
     'en': {'gen': 'signal\\\\generator', 'walk': 'listening path', 'rx': 'path of receiver', 'tank': 'ripple tank (top view)',
            'crest': 'crest', 'trough': 'trough', 'screen': 'screen', 'laser': 'laser', 'slit': 'single slit',
            'water': 'water', 'pos': 'position', 'int': 'intensity', 'sig': 'signal strength', 'along': 'position along XY',
            'strip': 'fringes on the screen (bright fringes shaded grey)', 'T': 'transmitter T', 'R': 'receiver R', 'plate': 'metal plate',
            'arc': 'path of R', 'adj': 'adjustable single slit', 'mic': 'microphone'}}


def ray(x1, y1, x2, y2, opt='thick'):
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    return (r'\draw[%s,-{Stealth[length=2.4mm]}] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, x1, y1, mx, my) +
            r'\draw[%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, mx, my, x2, y2))


def dimh(x1, x2, y, lab, pos='below'):
    return (r'\draw[{Stealth[length=1.8mm]}-{Stealth[length=1.8mm]}] (%.3f,%.3f) -- (%.3f,%.3f) node[midway,%s,inner sep=2pt] {%s};' % (x1, y, x2, y, pos, lab) +
            r'\draw[gray] (%.3f,%.3f) -- ++(0,0.25) (%.3f,%.3f) -- ++(0,0.25);' % (x1, y - 0.12, x2, y - 0.12))


def dimv(x, y1, y2, lab=None, pos='left'):
    b = r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (%.3f,%.3f) -- (%.3f,%.3f)' % (x, y1, x, y2)
    if lab:
        b += r' node[midway,%s,inner sep=2pt] {%s}' % (pos, lab)
    return b + ';'


def speaker(x, y, face=1):
    """揚聲器（盒 + 喇叭口），face=1 向右。回傳 (TikZ, 發聲點)。"""
    f = face
    b = r'\draw[thick,fill=white] (%.3f,%.3f) rectangle (%.3f,%.3f);' % (x - f * 0.34, y - 0.16, x - f * 0.06, y + 0.16)
    b += r'\draw[thick,fill=gray!25] (%.3f,%.3f) -- (%.3f,%.3f) -- (%.3f,%.3f) -- (%.3f,%.3f) -- cycle;' % (
        x - f * 0.06, y - 0.16, x + f * 0.18, y - 0.34, x + f * 0.18, y + 0.34, x - f * 0.06, y + 0.16)
    return b, (x + f * 0.18, y)


def horn(x, y, face=1):
    """微波發射器（盒 + 號角）。"""
    f = face
    b = r'\draw[thick,fill=white] (%.3f,%.3f) rectangle (%.3f,%.3f);' % (x - f * 0.62, y - 0.17, x - f * 0.12, y + 0.17)
    b += r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f) (%.3f,%.3f) -- (%.3f,%.3f) (%.3f,%.3f) -- (%.3f,%.3f);' % (
        x - f * 0.12, y + 0.17, x + f * 0.16, y + 0.32, x - f * 0.12, y - 0.17, x + f * 0.16, y - 0.32,
        x + f * 0.16, y + 0.32, x + f * 0.16, y - 0.32)
    return b, (x + f * 0.16, y)


def src2(L, kind, l1=None, l2=None, py=1.8, plab='P', O=True, gen=True, X=6.6, path=True,
         qpt=None, extra='', note=None):
    """兩個波源 S1（上）、S2（下）及一點 P。kind：'spk' 揚聲器、'mw' 微波發射器、'dip' 水波槽浸入器。
    qpt=(標籤, y)：再加一點（不畫連線）。"""
    t = W[L]
    b = PIC
    pts = {}
    for nm, y in (('1', 0.8), ('2', -0.8)):
        if kind == 'spk':
            g, e = speaker(0, y)
            b += g
        elif kind == 'mw':
            g, e = horn(0, y)
            b += g
        else:
            e = (0, y)
            b += r'\fill (0,%.2f) circle (2.2pt);' % y
        pts[nm] = e
    if kind == 'spk':
        b += r'\node[above,inner sep=2pt] at (-0.15,1.14) {S$_1$}; \node[below,inner sep=2pt] at (-0.15,-1.14) {S$_2$};'
    elif kind == 'mw':
        b += r'\node[left,inner sep=2pt] at (-0.62,0.8) {S$_1$}; \node[left,inner sep=2pt] at (-0.62,-0.8) {S$_2$};'
    else:
        b += r'\node[left,inner sep=3pt] at (0,0.8) {S$_1$}; \node[left,inner sep=3pt] at (0,-0.8) {S$_2$};'
        b += r'\draw[gray] (-0.9,-1.4) rectangle (%.2f,2.9);' % (X + 0.9)
        b += r'\node[below left,font=\footnotesize,inner sep=2pt] at (%.2f,2.9) {%s};' % (X + 0.9, t['tank'])
    if kind == 'spk' and gen:
        b += r'\draw[thick] (-3.3,-0.5) rectangle (-1.3,0.5); \node[font=\footnotesize,align=center] at (-2.3,0) {%s};' % t['gen']
        b += r'\draw (-1.3,0.15) -- (-0.8,0.15) -- (-0.8,0.8) -- (-0.34,0.8);'
        b += r'\draw (-1.3,-0.15) -- (-0.8,-0.15) -- (-0.8,-0.8) -- (-0.34,-0.8);'
    if path and kind != 'dip':
        b += r'\draw[dashed] (%.2f,-1.9) -- (%.2f,2.7); \node[above,font=\footnotesize] at (%.2f,2.7) {%s};' % (
            X, X, X, t['walk'] if kind == 'spk' else t['rx'])
    if O:
        b += r'\draw[densely dotted] (%.2f,0) -- (%.2f,0); \fill (%.2f,0) circle (1.8pt) node[right,inner sep=3pt] {O};' % (pts['1'][0] + 0.2, X, X)
    if plab:
        x1, y1 = pts['1']; x2, y2 = pts['2']
        b += r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f)%s;' % (x1, y1, X, py, (r' node[pos=0.45,above,sloped,inner sep=2pt] {%s}' % l1) if l1 else '')
        b += r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f)%s;' % (x2, y2, X, py, (r' node[pos=0.72,below,sloped,inner sep=2pt] {%s}' % l2) if l2 else '')
        b += r'\fill (%.2f,%.2f) circle (1.8pt) node[right,inner sep=3pt] {%s};' % (X, py, plab)
    if qpt:
        b += r'\fill (%.2f,%.2f) circle (1.8pt) node[right,inner sep=3pt] {%s};' % (X, qpt[1], qpt[0])
    if note:
        b += r'\node[below,font=\footnotesize,align=center] at (%.2f,-2.25) {%s};' % (X / 2 - 1.0, note[L] if isinstance(note, dict) else note)
    return b + extra + END


def pyfig(L, kind, d_lab, s1p_lab, plab='P', s2p_lab=None):
    """S1 在上，S2 在其正下方；P 在 S1 正前方（直角）。"""
    b = PIC
    g1, e1 = (speaker if kind == 'spk' else horn)(0, 0)
    g2, e2 = (speaker if kind == 'spk' else horn)(0, -2.2)
    b += g1 + g2
    X = 5.2
    b += r'\draw[densely dashed] (%.3f,0) -- (%.3f,-2.2);' % (e1[0], e1[0])
    b += r'\draw (%.3f,-0.25) -- (%.3f,-0.25) -- (%.3f,0);' % (e1[0], e1[0] + 0.25, e1[0] + 0.25)
    b += r'\draw[thick] (%.3f,0) -- (%.2f,0) node[midway,above,inner sep=2pt] {%s};' % (e1[0], X, s1p_lab)
    b += r'\draw[thick] (%.3f,-2.2) -- (%.2f,0)%s;' % (e2[0], X, (r' node[midway,below,sloped,inner sep=2pt] {%s}' % s2p_lab) if s2p_lab else '')
    b += r'\fill (%.2f,0) circle (1.8pt) node[right,inner sep=3pt] {%s};' % (X, plab)
    b += r'\draw[gray] (-0.75,0) -- (-1.25,0) (-0.75,-2.2) -- (-1.25,-2.2);' + dimv(-1.1, -2.2, 0, d_lab, 'left')
    b += r'\node[above,inner sep=3pt] at (-0.2,0.34) {S$_1$}; \node[below,inner sep=3pt] at (-0.2,-2.54) {S$_2$};'
    return b + END


def crest_fig(L, pts, lam=0.8, h=1.0, anti=False):
    """兩個點波源（水波），預設同相；anti=True 時 S2 與 S1 反相（S2 的波峰在 (k+0.5)λ）。
    實線圓：波峰；虛線圓：波谷。pts=[(r1/λ, r2/λ, 標籤)]。"""
    t = W[L]
    b = PIC + r'\begin{scope}\clip (0,-2.5) rectangle (4.6,2.5);'
    for c in (h, -h):
        sh = 0.5 if (anti and c < 0) else 0.0
        for k in range(1, 6):
            b += r'\draw (0,%.2f) circle (%.3f);' % (c, (k - sh) * lam)
        for k in range(0, 5):
            b += r'\draw[densely dashed,gray] (0,%.2f) circle (%.3f);' % (c, (k + 0.5 + sh) * lam)
    b += r'\end{scope}'
    b += r'\draw[thick] (0,-2.5) -- (0,2.5);'
    b += r'\fill (0,%.2f) circle (2.2pt) node[left,inner sep=3pt] {S$_1$}; \fill (0,%.2f) circle (2.2pt) node[left,inner sep=3pt] {S$_2$};' % (h, -h)
    for r1, r2, lab in pts:
        a1, a2 = r1 * lam, r2 * lam
        y = (a2 ** 2 - a1 ** 2) / (4 * h)
        x = math.sqrt(a1 ** 2 - (y - h) ** 2)
        b += r'\fill (%.3f,%.3f) circle (2.4pt); \node[fill=white,inner sep=1pt,right=3pt] at (%.3f,%.3f) {\textbf{%s}};' % (x, y, x, y, lab)
    b += r'\draw (0.3,-2.95) -- (1.0,-2.95); \node[right] at (1.0,-2.95) {%s};' % t['crest']
    b += r'\draw[densely dashed,gray] (2.3,-2.95) -- (3.0,-2.95); \node[right] at (3.0,-2.95) {%s};' % t['trough']
    return b + END


def strip_pts(L, nb, pts, sep=1.0):
    """雙縫條紋正面圖：亮紋在整數位置 -nb..nb；pts=[(位置, 標籤)]（暗紋用 x.5）。"""
    b = PIC
    w = 0.19
    b += r'\draw (%.2f,0) rectangle (%.2f,1.0);' % (-(nb + 0.7) * sep, (nb + 0.7) * sep)
    for k in range(-nb, nb + 1):
        b += r'\fill[gray!60] (%.3f,0.08) rectangle (%.3f,0.92);' % (k * sep - w, k * sep + w)
    for p, lab in pts:
        b += r'\draw[-{Stealth[length=1.6mm]}] (%.3f,1.55) -- (%.3f,1.04); \node[above,inner sep=1pt] at (%.3f,1.55) {%s};' % (p * sep, p * sep, p * sep, lab)
    b += r'\node[below,font=\footnotesize] at (0,-0.05) {%s};' % W[L]['strip']
    return b + END


def table(L, rows, hw=2.6, cw=1.6, rh=0.62):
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


def tsig(L, p=0.8, marks=()):
    """兩個同相微波源：接收器訊號強度隨沿 XY 位置的變化。marks=[(位置/p, 標籤)]。"""
    t = W[L]
    X = 3.6 * p
    b = PIC
    b += r'\draw[-{Stealth[length=1.8mm]}] (%.2f,0) -- (%.2f,0) node[right,inner sep=3pt,font=\footnotesize] {%s};' % (-X - 0.1, X + 0.6, t['along'])
    b += r'\draw[-{Stealth[length=1.8mm]}] (%.2f,0) -- (%.2f,2.2) node[right,inner sep=2pt,font=\footnotesize] {%s};' % (-X - 0.1, -X - 0.1, t['sig'])
    pts = []
    n = 400
    for i in range(n + 1):
        x = -X + 2 * X * i / n
        y = 0.18 + 1.55 * math.cos(math.pi * x / p) ** 2
        pts.append('(%.3f,%.3f)' % (x, y))
    b += r'\draw[thick] plot[smooth] coordinates {%s};' % ' '.join(pts)
    b += r'\draw[densely dotted] (0,0) -- (0,1.73); \node[below,inner sep=2pt] at (0,0) {O};'
    for q, lab in marks:
        x = q * p
        y = 0.18 + 1.55 * math.cos(math.pi * x / p) ** 2
        b += r'\draw[densely dotted] (%.3f,0) -- (%.3f,%.3f); \node[below,inner sep=2pt] at (%.3f,0) {%s};' % (x, x, max(y, 0.3), x, lab)
    return b + END


def line_fig(L, d_lab, x_lab):
    """兩個面對面的微波發射器，接收器 R 在兩者連線上。"""
    t = W[L]
    b = PIC
    g1, e1 = horn(0, 0, 1)
    g2, e2 = horn(7.0, 0, -1)
    b += g1 + g2
    b += r'\draw[dashed] (%.3f,0) -- (%.3f,0);' % (e1[0], e2[0])
    b += r'\draw[thick,fill=white] (2.55,-0.2) rectangle (2.95,0.2); \node[above,inner sep=3pt] at (2.75,0.2) {R};'
    b += r'\node[above,inner sep=4pt] at (-0.3,0.3) {S$_1$}; \node[above,inner sep=4pt] at (7.3,0.3) {S$_2$};'
    b += r'\draw[gray] (%.3f,-0.4) -- (%.3f,-1.5) (%.3f,-0.4) -- (%.3f,-1.5) (2.75,-0.4) -- (2.75,-0.9);' % (e1[0], e1[0], e2[0], e2[0])
    b += r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (%.3f,-0.8) -- (2.75,-0.8) node[midway,below,inner sep=2pt] {%s};' % (e1[0], x_lab)
    b += r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (%.3f,-1.4) -- (%.3f,-1.4) node[midway,below,inner sep=2pt] {%s};' % (e1[0], e2[0], d_lab)
    return b + END


# ---- 單縫用 ----
def single_humps(hw, h=1.0, side=(0.2, 0.1)):
    hs = [(0, hw, h)]
    for k, sd in enumerate(side):
        c = (1.5 + k) * hw
        hs += [(c, hw / 2, h * sd), (-c, hw / 2, h * sd)]
    return hs


def curve(humps, X=2.6, n=400):
    pts = []
    for i in range(n + 1):
        x = -X + 2 * X * i / n
        y = 0
        for c, hw, h in humps:
            if abs(x - c) <= hw:
                y += h * math.cos(math.pi * (x - c) / (2 * hw)) ** 2
        pts.append('(%.3f,%.3f)' % (x, y))
    return r'\draw[thick] plot[smooth] coordinates {%s};' % ' '.join(pts)


def panel(humps, ox, oy, lab, L, X=2.6, H=1.35):
    b = r'\begin{scope}[shift={(%.2f,%.2f)}]' % (ox, oy)
    b += r'\draw[-{Stealth[length=1.6mm]}] (%.2f,0) -- (%.2f,0) node[below left,inner sep=1pt,font=\scriptsize] {%s};' % (-X - 0.1, X + 0.35, W[L]['pos'])
    b += r'\draw[-{Stealth[length=1.6mm]}] (0,0) -- (0,%.2f) node[right,inner sep=2pt,font=\scriptsize] {%s};' % (H + 0.25, W[L]['int'])
    b += curve(humps, X=X)
    if lab:
        b += r'\node[font=\bfseries] at (%.2f,%.2f) {%s};' % (-X, H + 0.15, lab)
    return b + r'\end{scope}'


def one_panel(L, hw=0.8):
    return PIC + panel(single_humps(hw), 0, 0, '', L, X=3.0) + END


def two_panels(L, h1, h2, k1=0.85, k2=1.3):
    return PIC + panel(single_humps(h1, k1), 0, 0, 'X', L) + panel(single_humps(h2, k2), 6.8, 0, 'Y', L) + END


def sstrip(L, u, lab=None, side_dim=None, cent_dim=None, y0=0.0, xlab=None):
    """單縫圖樣正面圖：中央亮紋闊 2u，兩旁亮紋闊 u。"""
    m = 0.06
    b = r'\draw (%.3f,%.3f) rectangle (%.3f,%.3f);' % (-3.4 * u, y0, 3.4 * u, y0 + 1.0)
    b += r'\fill[gray!75] (%.3f,%.3f) rectangle (%.3f,%.3f);' % (-u + m, y0 + 0.08, u - m, y0 + 0.92)
    for k, g in ((1, 40), (2, 20)):
        for sgn in (1, -1):
            a1, a2 = sorted((sgn * (k * u + m), sgn * ((k + 1) * u - m)))
            b += r'\fill[gray!%d] (%.3f,%.3f) rectangle (%.3f,%.3f);' % (g, a1, y0 + 0.08, a2, y0 + 0.92)
    if side_dim:
        b += r'\draw[gray] (%.3f,%.3f) -- ++(0,0.38) (%.3f,%.3f) -- ++(0,0.38);' % (u, y0 + 1.0, 2 * u, y0 + 1.0)
        b += r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (%.3f,%.3f) -- (%.3f,%.3f) node[midway,above,inner sep=2pt] {%s};' % (u, y0 + 1.32, 2 * u, y0 + 1.32, side_dim)
    if cent_dim:
        b += r'\draw[gray] (%.3f,%.3f) -- ++(0,0.38) (%.3f,%.3f) -- ++(0,0.38);' % (-u, y0 + 1.0, u, y0 + 1.0)
        b += r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (%.3f,%.3f) -- (%.3f,%.3f) node[midway,above,inner sep=2pt] {%s};' % (-u, y0 + 1.32, u, y0 + 1.32, cent_dim)
    if xlab:
        b += r'\node[left,font=\bfseries] at (%.3f,%.3f) {%s};' % (-3.4 * u - 0.1, y0 + 0.5, xlab)
    return b


def ss_setup(L, D=None, medium=False, slit=None):
    t = W[L]
    b = PIC
    if medium:
        b += r'\fill[gray!12] (2.4,-1.9) rectangle (8.2,2.2); \draw (2.4,-1.9) rectangle (8.2,2.2); \node[above right,font=\footnotesize] at (2.4,-1.9) {%s};' % t['water']
    b += r'\draw[thick,fill=white] (0,-0.32) rectangle (1.4,0.32); \node at (0.7,0) {%s};' % t['laser']
    b += ray(1.4, 0, 3.0, 0)
    b += r'\draw[line width=1.3pt] (3.0,-1.5)--(3.0,-0.1) (3.0,0.1)--(3.0,1.5); \node[above] at (3.0,1.5) {%s};' % (slit or t['slit'])
    b += r'\draw[dashed,gray] (3.0,0) -- (7.6,1.0) (3.0,0) -- (7.6,-1.0);'
    b += r'\draw[line width=1.6pt] (7.6,-1.5)--(7.6,1.5); \node[above] at (7.6,1.5) {%s};' % t['screen']
    if D:
        b += dimh(3.0, 7.6, -2.3 if medium else -1.95, D)
    return b + END


def mw_gap(L, gap_lab):
    t = W[L]
    b = PIC
    g, e = horn(0.8, 0)
    b += g + r'\node[below,inner sep=3pt] at (0.5,-0.4) {%s};' % t['T']
    b += ray(e[0], 0, 2.9, 0)
    b += r'\draw[line width=1.8pt] (3.0,0.45) -- (3.0,1.7) (3.0,-0.45) -- (3.0,-1.7); \node[above] at (3.0,1.7) {%s};' % t['plate']
    b += r'\draw[gray] (3.0,0.45) -- (3.75,0.45) (3.0,-0.45) -- (3.75,-0.45);' + dimv(3.65, -0.45, 0.45) + r'\node[right,inner sep=2pt] at (3.75,0) {%s};' % gap_lab
    R = 3.6
    b += r'\draw[dashed] (%.3f,%.3f) arc[start angle=-55,end angle=55,radius=%.2f];' % (3.0 + R * math.cos(math.radians(-55)), R * math.sin(math.radians(-55)), R)
    ang = math.radians(28)
    rx, ry = 3.0 + R * math.cos(ang), R * math.sin(ang)
    b += r'\draw[thick,fill=white,rotate around={28:(%.3f,%.3f)}] (%.3f,%.3f) rectangle (%.3f,%.3f);' % (rx, ry, rx - 0.2, ry - 0.22, rx + 0.2, ry + 0.22)
    b += r'\node[right,inner sep=9pt] at (%.3f,%.3f) {%s};' % (rx, ry, t['R'])
    a2 = math.radians(-40)
    b += r'\node[right,font=\footnotesize] at (%.3f,%.3f) {%s};' % (3.0 + R * math.cos(a2), R * math.sin(a2), t['arc'])
    b += r'\draw[densely dotted] (5.0,0) -- (%.2f,0);' % (3.0 + R)
    return b + END


def wa_grid(L):
    """W 對 1/a 的線圖（正方形格）。"""
    c = 0.36
    nx, ny = 14, 18
    b = PIC
    b += r'\draw[gray!45,line width=0.3pt,step=%.2f] (0,0) grid (%.2f,%.2f);' % (c, nx * c, ny * c)
    b += r'\draw[gray!80,line width=0.5pt,step=%.2f] (0,0) grid (%.2f,%.2f);' % (2 * c, nx * c, ny * c)
    b += r'\draw[thick,-{Stealth[length=1.8mm]}] (0,0) -- (%.2f,0); \draw[thick,-{Stealth[length=1.8mm]}] (0,0) -- (0,%.2f);' % (nx * c + 0.4, ny * c + 0.4)
    for i in range(0, nx + 1, 2):
        b += r'\node[below,font=\footnotesize] at (%.2f,0) {%d};' % (i * c, i)
    for j in range(0, ny + 1, 2):
        b += r'\node[left,font=\footnotesize] at (0,%.2f) {%d};' % (j * c, j)
    if L == 'zh':
        b += r'\node[below,font=\footnotesize] at (%.2f,-0.45) {$\dfrac{1}{a}$ / mm$^{-1}$};' % (nx * c / 2)
        b += r'\node[above,font=\footnotesize] at (0,%.2f) {$W$ / mm};' % (ny * c + 0.4)
    else:
        b += r'\node[below,font=\footnotesize] at (%.2f,-0.45) {$\dfrac{1}{a}$ / mm$^{-1}$};' % (nx * c / 2)
        b += r'\node[above,font=\footnotesize] at (0,%.2f) {$W$ / mm};' % (ny * c + 0.4)
    for xv in (2.5, 5, 7.5, 10, 12.5):
        yv = 1.3 * xv
        b += r'\draw[thick] (%.3f,%.3f) -- ++(0.1,0.1) -- ++(-0.2,-0.2) -- ++(0.1,0.1) -- ++(0.1,-0.1) -- ++(-0.2,0.2);' % (xv * c, yv * c)
    b += r'\draw[thick] (0,0) -- (%.3f,%.3f);' % (13.6 * c, 1.3 * 13.6 * c)
    return b + END


def four_graphs(L):
    b = PIC
    pos = [(0, 0), (3.6, 0), (7.2, 0), (10.8, 0)]
    for (ox, oy), lab, k in zip(pos, 'ABCD', range(4)):
        b += r'\begin{scope}[shift={(%.2f,%.2f)}]' % (ox, oy)
        b += r'\draw[-{Stealth[length=1.6mm]}] (0,0) -- (2.6,0) node[below,inner sep=2pt] {$a$};'
        b += r'\draw[-{Stealth[length=1.6mm]}] (0,0) -- (0,2.3) node[left,inner sep=2pt] {$W$};'
        b += r'\node[below left,inner sep=1pt,font=\footnotesize] at (0,0) {0};'
        b += r'\node[font=\bfseries] at (1.3,2.5) {%s};' % lab
        if k == 0:
            b += r'\draw[thick] (0,0) -- (2.3,1.9);'
        elif k == 1:
            pts = ' '.join('(%.3f,%.3f)' % (x, 1.25 * math.sqrt(x)) for x in [0.0 + 0.023 * i for i in range(101)])
            b += r'\draw[thick] plot[smooth] coordinates {%s};' % pts
        elif k == 2:
            pts = ' '.join('(%.3f,%.3f)' % (x, 0.42 / x) for x in [0.21 + 0.02 * i for i in range(106)])
            b += r'\draw[thick] plot[smooth] coordinates {%s};' % pts
        else:
            b += r'\draw[thick] (0,1.2) -- (2.3,1.2);'
        b += r'\end{scope}'
    return b + END


Q = []

# =====================================================================
# 課題：程差與亮紋暗紋（path）
# =====================================================================
CUR = 'path'
v = 340.0

# ---------- MC1 易：揚聲器，程差 2.5λ ----------
lam, d = 0.50, 1.25
assert near(d / lam, 2.5)
Q.append(mc(1,
    r'兩個揚聲器連接到同一個信號發生器，同相地發出波長 0.50 m 的聲波。一名學生站在 P 點，兩個揚聲器至 P 點的程差為 1.25 m。學生在 P 點聽到的聲音是怎樣的？',
    r'Two loudspeakers connected to the same signal generator emit sound waves of wavelength 0.50 m in phase. A student stands at point P. The path difference from the two loudspeakers to P is 1.25 m. What does the student hear at P?',
    ('聲音較弱，因為兩列聲波反相相遇，發生相消干涉', 'A soft sound, because the two sound waves meet in antiphase and interfere destructively'),
    [('聲音較響，因為兩列聲波同相相遇，發生相長干涉', 'A loud sound, because the two sound waves meet in phase and interfere constructively'),
     ('聲音較響，因為兩個揚聲器同相發聲', 'A loud sound, because the two loudspeakers emit sound in phase'),
     ('聲音時響時弱，不斷交替', 'The sound alternates between loud and soft with time')], 'B',
    r'$\dfrac{1.25}{0.50}=2.5$，程差 $=(2+\tfrac12)\lambda$，兩列聲波在 P 點反相相遇，相消干涉，聲音較弱。C：波源同相不代表每一點都同相相遇，要看程差；D：P 點位置固定，程差不變，干涉結果不會隨時間改變。',
    r'$\dfrac{1.25}{0.50}=2.5$, so the path difference is $(2+\tfrac12)\lambda$. The waves meet in antiphase at P and interfere destructively: a soft sound. C: sources in phase do not mean the waves meet in phase everywhere; it depends on the path difference. D: P is fixed, so the path difference and the result do not change with time.'))

# ---------- MC2 易：水波槽，哪個程差是靜止點 ----------
lam = 1.2
opts = [2.4, 3.0, 3.6, 4.8]
assert [round(o / lam, 3) for o in opts] == [2.0, 2.5, 3.0, 4.0]
Q.append(mc(1,
    r'水波槽中兩個浸入器同相地振動，產生波長 1.2 cm 的水波。水面上某點與兩個浸入器的程差是下列哪一個數值時，該點的水面幾乎靜止？',
    r'In a ripple tank, two dippers vibrate in phase and produce water waves of wavelength 1.2 cm. For which of the following path differences from the two dippers would the water surface at a point be almost still?',
    '3.0 cm', ['2.4 cm', '3.6 cm', '4.8 cm'], 'C',
    r'水面靜止即相消干涉，程差 $=(n+\tfrac12)\lambda$。$\dfrac{3.0}{1.2}=2.5$，符合。2.4 cm、3.6 cm、4.8 cm 分別是 $2\lambda$、$3\lambda$、$4\lambda$，是相長干涉，振幅最大。',
    r'Still water means destructive interference: path difference $=(n+\tfrac12)\lambda$. $\dfrac{3.0}{1.2}=2.5$, which fits. 2.4 cm, 3.6 cm and 4.8 cm are $2\lambda$, $3\lambda$ and $4\lambda$: constructive interference with the largest amplitude.'))

# ---------- MC3 易：反相波源的相長條件 ----------
Q.append(mc(1,
    r'兩個相干波源\textbf{反相}地發出波長為 $\lambda$ 的波。在某點發生相長干涉的條件是：兩波源至該點的程差等於（$n=0,1,2,\ldots$）',
    r'Two coherent sources emit waves of wavelength $\lambda$ \textbf{in antiphase}. The condition for constructive interference at a point is that the path difference from the two sources to the point equals ($n=0,1,2,\ldots$)',
    r'$(n+\tfrac12)\lambda$', [r'$n\lambda$', r'$2n\lambda$', r'$\tfrac{n}{2}\lambda$'], 'A',
    r'反相波源本身已有半個周期的相差。程差為 $(n+\tfrac12)\lambda$ 時再多半個周期，兩波便同相到達，發生相長干涉。B 是同相波源的相長條件；C 只包括部分 $n\lambda$；D 同時包括相長和相消的位置。',
    r'Antiphase sources already differ by half a cycle. A path difference of $(n+\tfrac12)\lambda$ adds another half cycle, so the waves arrive in phase: constructive interference. B is the condition for sources in phase; C covers only some values of $n\lambda$; D includes both constructive and destructive positions.'))

# ---------- MC4 易：揚聲器圖，P 是第幾個最響位置 ----------
l1, l2, lam = 4.60, 5.30, 0.35
d = l2 - l1
assert near(d / lam, 2.0)
Q.append(mc(1,
    r'下圖中，兩個揚聲器 S$_1$ 和 S$_2$ 連接到同一個信號發生器，同相地發出波長 0.35 m 的聲波（不按比例）。O 點與兩個揚聲器等距。一名學生由 O 點沿收聽路線走到 P 點，S$_1$P 和 S$_2$P 的長度如圖所示。由 O 點起計（O 點不計），P 點是第幾個聲音最響的位置？',
    r'In the figure, loudspeakers S$_1$ and S$_2$ are connected to the same signal generator and emit sound waves of wavelength 0.35 m in phase (not to scale). O is equidistant from the two loudspeakers. A student walks from O along the listening path to P. The lengths S$_1$P and S$_2$P are shown. Counting from O (O not included), which position of loud sound is P?',
    ('第 2 個', 'the 2nd'), [('第 1 個', 'the 1st'), ('第 3 個', 'the 3rd'), ('第 4 個', 'the 4th')], 'D',
    r'程差 $=5.30-4.60=0.70$ m $=\dfrac{0.70}{0.35}\lambda=2\lambda$。最響位置的程差依次為 $\lambda$、$2\lambda$、$3\lambda$……，所以 P 是第 2 個。B：把 O 點也計算在內（O 點不應計算）；A、C 數錯了最響位置的次序。',
    r'Path difference $=5.30-4.60=0.70$ m $=\dfrac{0.70}{0.35}\lambda=2\lambda$. Loud positions have path differences $\lambda$, $2\lambda$, $3\lambda$, ..., so P is the 2nd. B counts O as well (O should not be counted); A and C miscount the order of the loud positions.',
    **figs(src2, 'spk', '4.60 m', '5.30 m', py=1.9)))

# ---------- MC5 易：700 nm，哪個程差是亮紋 ----------
lam = 700
vals = [1.05, 1.75, 2.45, 2.80]
assert [round(x * 1000 / lam, 3) for x in vals] == [1.5, 2.5, 3.5, 4.0]
Q.append(mc(1,
    r'在雙縫干涉實驗中，所用紅光的波長為 700 nm。屏幕上某點與兩條狹縫的程差是下列哪一個數值時，該點會出現亮紋？',
    r'In a double-slit interference experiment, red light of wavelength 700 nm is used. For which of the following path differences from the two slits would a point on the screen be a bright fringe?',
    r'2.80 $\upmu$m', [r'1.05 $\upmu$m', r'1.75 $\upmu$m', r'2.45 $\upmu$m'], 'D',
    r'亮紋：程差 $=n\lambda$。$\dfrac{2.80\times10^{-6}}{700\times10^{-9}}=4$，是整數倍波長。其餘三個分別是 $1.5\lambda$、$2.5\lambda$、$3.5\lambda$，是暗紋。',
    r'Bright fringe: path difference $=n\lambda$. $\dfrac{2.80\times10^{-6}}{700\times10^{-9}}=4$, a whole number of wavelengths. The other three are $1.5\lambda$, $2.5\lambda$ and $3.5\lambda$: dark fringes.'))

# ---------- MC6 易：O 點判斷 ----------
Q.append(mc(1,
    r'兩個揚聲器連接到同一個信號發生器，同相地發聲。O 點與兩個揚聲器的距離相等。下列哪些敘述正確？\\(1) 兩個揚聲器至 O 點的程差為零。\\(2) 在 O 點聽到的聲音較響。\\(3) 若把其中一個揚聲器的兩條接線對調，在 O 點聽到的聲音會變弱。',
    r'Two loudspeakers connected to the same signal generator emit sound in phase. Point O is equidistant from the two loudspeakers. Which of the following statements are correct?\\(1) The path difference from the two loudspeakers to O is zero.\\(2) A loud sound is heard at O.\\(3) If the two wires of one loudspeaker are interchanged, the sound heard at O becomes soft.',
    st('123'), [st('12'), st('13'), st('2')], 'D',
    r'(1) O 點等距，程差 $=0$。(2) 同相波源、程差為零，兩波同相相遇，相長干涉。(3) 接線對調後兩揚聲器反相，程差為零的 O 點變成反相相遇，相消干涉，聲音變弱。三句都正確。',
    r'(1) O is equidistant, so path difference $=0$. (2) In-phase sources and zero path difference: the waves meet in phase, constructive interference. (3) Interchanging the wires makes the loudspeakers antiphase, so at O (zero path difference) the waves meet in antiphase: destructive, soft sound. All three are correct.'))

# ---------- MC7 易：由 f 求 λ，第一個弱位置的程差 ----------
f = 680
lam = v / f
assert near(lam, 0.5)
Q.append(mc(1,
    r'兩個同相的揚聲器發出頻率 680 Hz 的聲音。聲音在空氣中的速率為 340 m s$^{-1}$。由兩個揚聲器的中垂線向一旁移動，第一個聲音最弱的位置與兩個揚聲器的程差是多少？',
    r'Two loudspeakers in phase emit sound of frequency 680 Hz. The speed of sound in air is 340 m s$^{-1}$. Moving from the perpendicular bisector of the loudspeakers towards one side, what is the path difference from the two loudspeakers to the first position of soft sound?',
    '0.25 m', ['0.50 m', '0.125 m', '1.0 m'], 'A',
    r'$\lambda=\dfrac{v}{f}=\dfrac{340}{680}=0.50$ m。第一個最弱位置的程差 $=\tfrac12\lambda=0.25$ m。B：誤用 $\lambda$（那是第一個最響位置）；C：誤用 $\tfrac14\lambda$；D：誤用 $2\lambda$。',
    r'$\lambda=\dfrac{v}{f}=\dfrac{340}{680}=0.50$ m. The first soft position has path difference $\tfrac12\lambda=0.25$ m. B: $\lambda$ (the first loud position); C: $\tfrac14\lambda$; D: $2\lambda$.'))

# ---------- MC8 易：沿路線行走時響弱交替的原因 ----------
Q.append(mc(1,
    r'兩個同相的揚聲器發出單一頻率的聲音。一名學生在揚聲器前方沿一條直線慢慢行走，聽到聲音時響時弱。下列哪一項最能解釋這個現象？',
    r'Two loudspeakers in phase emit sound of a single frequency. A student walks slowly along a straight line in front of the loudspeakers and hears the sound alternately loud and soft. Which of the following best explains this?',
    ('學生移動時，兩個揚聲器至學生的程差改變，交替出現相長干涉和相消干涉', 'As the student moves, the path difference from the loudspeakers changes, so constructive and destructive interference occur alternately'),
    [('揚聲器發出的聲音頻率不斷改變', 'The frequency of the sound from the loudspeakers keeps changing'),
     ('學生移動時，聲音的速率改變', 'The speed of sound changes as the student moves'),
     ('聲音只在地面反射後才到達學生', 'The sound reaches the student only after reflecting from the ground')], 'B',
    r'聲源頻率及聲速都不變。學生位置改變，兩個揚聲器至學生的距離差（程差）隨之改變：程差為 $n\lambda$ 時相長干涉（響），為 $(n+\tfrac12)\lambda$ 時相消干涉（弱），所以響弱交替。',
    r'The frequency and the speed of sound do not change. As the position changes, the path difference changes: $n\lambda$ gives constructive interference (loud) and $(n+\tfrac12)\lambda$ gives destructive interference (soft), so loud and soft alternate.'))

# ---------- MC9 易：節線上的水面 ----------
Q.append(mc(1,
    r'水波槽中兩個同相的浸入器產生干涉圖樣。在節線（相消干涉的位置）上，水面會怎樣？',
    r'Two dippers in phase produce an interference pattern in a ripple tank. On a nodal line (positions of destructive interference), what happens to the water surface?',
    ('幾乎靜止，振幅很小', 'It is almost still, with a very small amplitude'),
    [('以最大振幅上下振動', 'It vibrates up and down with the largest amplitude'),
     ('一直保持在波峰的位置', 'It stays at the crest position all the time'),
     ('水波在該處的速率較快', 'The water waves travel faster there')], 'C',
    r'節線上，兩列水波總是一個波峰配一個波谷（反相）相遇，互相抵消，所以水面幾乎靜止。A 描述的是腹線（相長干涉）；水波的速率只由水深決定，不會因干涉改變。',
    r'On a nodal line, a crest of one wave always meets a trough of the other (antiphase), so they cancel and the water is almost still. A describes an antinodal line (constructive); the wave speed depends only on the water depth and is not changed by interference.'))

# ---------- MC10 中：第 2 個最弱位置，求頻率 ----------
d = 0.90
lam = d / 1.5
f = v / lam
fw = [v / (d / 2), v / (d / 2.5), v / d]
assert sf(f) == '567'
Q.append(mc(2,
    r'兩個同相的揚聲器發出某頻率的聲音。由中垂線上的 O 點向一旁移動，P 點是第 2 個聲音最弱的位置，兩個揚聲器至 P 點的程差為 0.90 m。若聲速為 340 m s$^{-1}$，聲音的頻率是多少？',
    r'Two loudspeakers in phase emit sound of a certain frequency. Moving from point O on the perpendicular bisector towards one side, P is the 2nd position of soft sound. The path difference from the two loudspeakers to P is 0.90 m. If the speed of sound is 340 m s$^{-1}$, what is the frequency of the sound?',
    sf(f) + ' Hz', [sf(fw[0]) + ' Hz', sf(fw[1]) + ' Hz', sf(fw[2]) + ' Hz'], 'A',
    r'第 2 個最弱位置：程差 $=1.5\lambda=0.90$ m，$\lambda=0.60$ m；$f=\dfrac{v}{\lambda}=\dfrac{340}{0.60}=%s$ Hz。B：誤用 $2\lambda$；C：誤用 $2.5\lambda$（把第 2 個當作 $n=2$）；D：誤用 $\lambda$。' % sf(f),
    r'2nd soft position: path difference $=1.5\lambda=0.90$ m, so $\lambda=0.60$ m and $f=\dfrac{v}{\lambda}=\dfrac{340}{0.60}=%s$ Hz. B uses $2\lambda$; C uses $2.5\lambda$ (taking the 2nd as $n=2$); D uses $\lambda$.' % sf(f)))

# ---------- MC11 中：反相浸入器，哪些點加強 ----------
lam = 2.0
for dd, exp in ((3.0, 1.5), (4.0, 2.0), (5.0, 2.5)):
    assert near(dd / lam, exp)
Q.append(mc(2,
    r'水波槽中兩個浸入器由同一個馬達推動，但\textbf{反相}地振動，產生波長 2.0 cm 的水波。下列哪些點的水面以最大振幅振動？\\(1) 與兩浸入器程差為 3.0 cm 的 X 點\\(2) 與兩浸入器程差為 4.0 cm 的 Y 點\\(3) 與兩浸入器程差為 5.0 cm 的 Z 點',
    r'In a ripple tank, two dippers driven by the same motor vibrate \textbf{in antiphase} and produce water waves of wavelength 2.0 cm. At which of the following points does the water vibrate with the largest amplitude?\\(1) point X, with path difference 3.0 cm from the two dippers\\(2) point Y, with path difference 4.0 cm\\(3) point Z, with path difference 5.0 cm',
    st('13'), [st('2'), st('12'), st('123')], 'C',
    r'X：$1.5\lambda$；Y：$2\lambda$；Z：$2.5\lambda$。反相波源的相長條件是程差 $=(n+\tfrac12)\lambda$，所以 X 和 Z 振幅最大；Y 的程差是整數倍波長，反相波源在該處相消。B 是把同相波源的條件誤用於反相波源。',
    r'X: $1.5\lambda$; Y: $2\lambda$; Z: $2.5\lambda$. For antiphase sources, constructive interference needs path difference $=(n+\tfrac12)\lambda$, so X and Z have the largest amplitude. At Y (a whole number of wavelengths) antiphase sources interfere destructively. B applies the in-phase condition to antiphase sources.'))

# ---------- MC12 中：最低頻率令 P 聲音最弱 ----------
d = 0.85
f1 = v / (2 * d)
assert near(f1, 200)
Q.append(mc(2,
    r'兩個同相的揚聲器至 P 點的程差為 0.85 m。逐漸調高信號發生器的頻率（由很低的頻率開始）。在 P 點第一次聽到聲音最弱時，頻率是多少？（聲速 $=340$ m s$^{-1}$）',
    r'The path difference from two loudspeakers in phase to point P is 0.85 m. The frequency of the signal generator is gradually increased from a very low value. At what frequency is the sound at P soft for the first time? (Speed of sound $=340$ m s$^{-1}$)',
    '200 Hz', ['400 Hz', '100 Hz', '600 Hz'], 'B',
    r'頻率最低即波長最長。程差最小的最弱條件是 $0.85=\tfrac12\lambda$，$\lambda=1.70$ m，$f=\dfrac{340}{1.70}=200$ Hz。A：用 $0.85=\lambda$（是最響的條件）；C：用 $0.85=\tfrac14\lambda$；D：$0.85=1.5\lambda$，是第二次最弱的頻率。',
    r'The lowest frequency means the longest wavelength. The soft condition with the smallest multiple is $0.85=\tfrac12\lambda$, giving $\lambda=1.70$ m and $f=\dfrac{340}{1.70}=200$ Hz. A uses $0.85=\lambda$ (a loud condition); C uses $0.85=\tfrac14\lambda$; D, $0.85=1.5\lambda$, is the second frequency for a soft sound.'))

# ---------- MC13 中：由 O 移到 P 途經多少個最弱位置 ----------
lam, d = 3.0, 9.0
n_min = sum(1 for k in range(10) if (k + 0.5) * lam < d)
assert n_min == 3
Q.append(mc(2,
    r'兩個同相的微波發射器發出波長 3.0 cm 的微波。接收器由 O 點（與兩發射器等距）沿直線移動到 P 點，兩發射器至 P 點的程差為 9.0 cm。接收器由 O 點移到 P 點期間，共經過多少個訊號最弱的位置？',
    r'Two microwave transmitters in phase emit microwaves of wavelength 3.0 cm. A receiver moves along a straight line from O (equidistant from the transmitters) to P. The path difference from the transmitters to P is 9.0 cm. How many positions of minimum signal does the receiver pass while moving from O to P?',
    '3', ['2', '4', '6'], 'D',
    r'P 點程差 $=\dfrac{9.0}{3.0}\lambda=3\lambda$（最強）。程差由 0 增至 $3\lambda$，途經最弱位置的程差為 $0.5\lambda$、$1.5\lambda$、$2.5\lambda$，共 3 個。B：把 P 點也當作最弱；C：誤把每半個波長都當作一個最弱位置。',
    r'At P the path difference is $\dfrac{9.0}{3.0}\lambda=3\lambda$ (maximum). As it increases from 0 to $3\lambda$, minima occur at $0.5\lambda$, $1.5\lambda$ and $2.5\lambda$: 3 in total. B also counts P as a minimum; C counts every half wavelength as a minimum.'))

# ---------- MC14 中：同側第 2 條亮紋與第 4 條暗紋程差之差 ----------
lam = 640
dif = (3.5 - 2) * lam
assert near(dif, 960)
Q.append(mc(2,
    r'在雙縫干涉實驗中，所用光的波長為 640 nm。在中央亮紋的同一側，第 2 條亮紋與第 4 條暗紋（中央亮紋不計）的程差相差多少？',
    r'In a double-slit interference experiment, light of wavelength 640 nm is used. On the same side of the central bright fringe, by how much do the path differences at the 2nd bright fringe and the 4th dark fringe differ (central fringe not counted)?',
    '960 nm', ['640 nm', '1280 nm', '3520 nm'], 'A',
    r'第 2 條亮紋：$2\lambda$；第 4 條暗紋：$3.5\lambda$。相差 $1.5\lambda=1.5\times640=960$ nm。B：把第 4 條暗紋當作 $3\lambda$；C：當作 $4\lambda$；D：把兩者相加（當作在中央亮紋兩側）。',
    r'2nd bright fringe: $2\lambda$; 4th dark fringe: $3.5\lambda$. The difference is $1.5\lambda=1.5\times640=960$ nm. B takes the 4th dark fringe as $3\lambda$; C as $4\lambda$; D adds the two (as if on opposite sides).'))

# ---------- MC15 中：波峰波谷圖判斷 ----------
fz = {'fig_zh': crest_fig('zh', [(3, 4, 'P'), (3.5, 3.5, 'Q'), (2.5, 3, 'R')]),
      'fig_en': crest_fig('en', [(3, 4, 'P'), (3.5, 3.5, 'Q'), (2.5, 3, 'R')])}
Q.append(mc(2,
    r'下圖顯示水波槽中兩個同相的點波源 S$_1$ 和 S$_2$ 在某一刻產生的水波，實線表示波峰，虛線表示波谷。下列有關 P、Q、R 三點的敘述，哪些正確？\\(1) P 點發生相長干涉。\\(2) Q 點發生相消干涉。\\(3) R 點發生相消干涉。',
    r'The figure shows the water waves produced at an instant by two point sources S$_1$ and S$_2$ in phase in a ripple tank. Solid lines represent crests and dashed lines represent troughs. Which of the following statements about points P, Q and R are correct?\\(1) Constructive interference occurs at P.\\(2) Destructive interference occurs at Q.\\(3) Destructive interference occurs at R.',
    st('13'), [st('1'), st('12'), st('23')], 'B',
    r'P：波峰遇波峰（程差 $=4\lambda-3\lambda=\lambda$），相長。Q：波谷遇波谷（程差 $=0$），兩波同相，也是相長，所以 (2) 錯。R：波谷遇波峰（程差 $=3\lambda-2.5\lambda=0.5\lambda$），相消。',
    r'P: crest meets crest (path difference $=4\lambda-3\lambda=\lambda$), constructive. Q: trough meets trough (path difference $=0$), the waves are in phase, so it is also constructive; (2) is wrong. R: trough meets crest (path difference $=3\lambda-2.5\lambda=0.5\lambda$), destructive.',
    **fz))

# ---------- MC16 中：兩個頻率下 P 點的情況 ----------
d = 1.02
l1, l2 = v / 500, v / 1000
assert near(d / l1, 1.5) and near(d / l2, 3.0)
Q.append(mc(2,
    r'兩個同相的揚聲器至 P 點的程差為 1.02 m，聲速為 340 m s$^{-1}$。揚聲器先發出 500 Hz 的聲音，然後改為發出 1000 Hz 的聲音。在 P 點聽到的聲音分別是怎樣的？',
    r'The path difference from two loudspeakers in phase to point P is 1.02 m and the speed of sound is 340 m s$^{-1}$. The loudspeakers first emit sound of 500 Hz and then sound of 1000 Hz. What is heard at P in each case?',
    ('500 Hz：較弱；1000 Hz：較響', '500 Hz: soft; 1000 Hz: loud'),
    [('500 Hz：較響；1000 Hz：較弱', '500 Hz: loud; 1000 Hz: soft'),
     ('兩者都較弱', 'soft in both cases'),
     ('兩者都較響', 'loud in both cases')], 'D',
    r'500 Hz：$\lambda=\dfrac{340}{500}=0.68$ m，程差 $=\dfrac{1.02}{0.68}\lambda=1.5\lambda$，相消，較弱。1000 Hz：$\lambda=0.34$ m，程差 $=3\lambda$，相長，較響。頻率加倍令波長減半，程差相對於波長的倍數加倍。',
    r'500 Hz: $\lambda=\dfrac{340}{500}=0.68$ m, path difference $=\dfrac{1.02}{0.68}\lambda=1.5\lambda$, destructive, soft. 1000 Hz: $\lambda=0.34$ m, path difference $=3\lambda$, constructive, loud. Doubling the frequency halves the wavelength, doubling the number of wavelengths in the path difference.'))

# ---------- MC17 中：反相無線電天線 ----------
lam, d = 200, 300
assert near(d / lam, 1.5)
Q.append(mc(2,
    r'兩支天線由同一個發射機推動，但\textbf{反相}地發出波長 200 m 的無線電波。一部汽車停在 P 點，兩支天線至 P 點的程差為 300 m。車上收音機在 P 點收到的訊號是怎樣的？',
    r'Two aerials driven by the same transmitter emit radio waves of wavelength 200 m \textbf{in antiphase}. A car stops at point P. The path difference from the two aerials to P is 300 m. What signal does the car radio receive at P?',
    (r'最強，因為程差為 $1.5\lambda$，反相波源在該處同相相遇', r'Strongest, because the path difference is $1.5\lambda$ and the waves from antiphase sources meet in phase there'),
    [(r'最弱，因為程差為 $1.5\lambda$，兩波反相相遇', r'Weakest, because the path difference is $1.5\lambda$ and the waves meet in antiphase'),
     ('最弱，因為兩支天線反相地發射', 'Weakest, because the aerials emit in antiphase'),
     ('最強，因為程差大於一個波長', 'Strongest, because the path difference is greater than one wavelength')], 'C',
    r'程差 $=\dfrac{300}{200}\lambda=1.5\lambda$。若波源同相，兩波會反相相遇；但波源本身反相，多出的半個周期令兩波同相相遇，相長干涉，訊號最強。A 忘記波源反相；B 只看波源反相而忽略程差；D 的理由錯誤。',
    r'Path difference $=\dfrac{300}{200}\lambda=1.5\lambda$. For in-phase sources the waves would meet in antiphase, but the sources are in antiphase, so the extra half cycle makes the waves meet in phase: constructive, strongest signal. A forgets the sources are in antiphase; B ignores the path difference; D gives a wrong reason.'))

# ---------- MC18 難：水波槽中節線數目 ----------
sep, lam = 4.5, 2.0
nod = [k for k in range(-5, 6) if abs((k + 0.5) * lam) < sep]
assert len(nod) == 4
Q.append(mc(3,
    r'水波槽中兩個同相的點波源相距 4.5 cm，產生波長 2.0 cm 的水波。整個干涉圖樣中共有多少條節線？',
    r'In a ripple tank, two point sources in phase are 4.5 cm apart and produce water waves of wavelength 2.0 cm. How many nodal lines are there in the whole interference pattern?',
    '4', ['2', '3', '6'], 'B',
    r'任何一點與兩波源的程差都不可能大於兩波源的距離 4.5 cm。節線的程差 $=(n+\tfrac12)\lambda=1.0$、$3.0$、$5.0$ cm……，只有 1.0 cm 和 3.0 cm 小於 4.5 cm；中垂線兩旁各有 2 條，共 4 條。A：只計一旁；C：把中垂線也當作節線；D：誤把 5.0 cm 也計算在內。',
    r'The path difference at any point cannot exceed the source separation, 4.5 cm. Nodal lines have path differences $(n+\tfrac12)\lambda=1.0$, $3.0$, $5.0$ cm, ...; only 1.0 cm and 3.0 cm are less than 4.5 cm. There are 2 on each side of the perpendicular bisector: 4 in total. A counts one side only; C counts the bisector as a nodal line; D wrongly includes 5.0 cm.'))

# ---------- MC19 中：P 點聲音弱，判斷改動 ----------
Q.append(mc(2,
    r'兩個同相的揚聲器發出相同頻率的聲音。一名學生在 P 點聽到的聲音較弱。下列哪些敘述正確？\\(1) 若把其中一個揚聲器的兩條接線對調，P 點的聲音會變響。\\(2) 若關掉其中一個揚聲器，P 點的聲音會比原來響。\\(3) P 點聲音較弱，是因為兩個揚聲器的聲音都不能到達 P 點。',
    r'Two loudspeakers in phase emit sound of the same frequency. A student hears a soft sound at P. Which of the following statements are correct?\\(1) If the two wires of one loudspeaker are interchanged, the sound at P becomes loud.\\(2) If one loudspeaker is switched off, the sound at P becomes louder than before.\\(3) The sound at P is soft because the sound from neither loudspeaker can reach P.',
    st('12'), [st('1'), st('2'), st('123')], 'A',
    r'(1) 對調接線令兩波源反相，原本反相相遇的兩波變成同相相遇，相長，變響。(2) 原本兩波互相抵消；關掉一個後沒有另一列波抵消，P 點反而較響。(3) 錯：兩列聲波都到達 P 點，只是反相相遇而互相抵消。',
    r'(1) Interchanging the wires makes the sources antiphase, so waves that met in antiphase now meet in phase: constructive, loud. (2) The two waves were cancelling; with one switched off nothing cancels the other, so P becomes louder. (3) Wrong: both waves reach P but they meet in antiphase and cancel.'))

# ---------- MC20 中：程差 2.25λ ----------
lam, d = 520, 1170
assert near(d / lam, 2.25)
Q.append(mc(2,
    r'波長 520 nm 的光照射雙縫。屏幕上 P 點與兩條狹縫的程差為 1.17 $\upmu$m。P 點在甚麼位置？',
    r'Light of wavelength 520 nm illuminates a double slit. The path difference from the two slits to point P on the screen is 1.17 $\upmu$m. Where is P?',
    ('在一條亮紋與一條暗紋之間，既非最亮亦非最暗', 'Between a bright fringe and a dark fringe; neither brightest nor darkest'),
    [('在一條亮紋的中心', 'At the centre of a bright fringe'),
     ('在一條暗紋的中心', 'At the centre of a dark fringe'),
     ('在中央亮紋的中心', 'At the centre of the central bright fringe')], 'C',
    r'$\dfrac{1.17\times10^{-6}}{520\times10^{-9}}=2.25$。程差既不是整數倍波長，也不是 $(n+\tfrac12)\lambda$，所以 P 點既非亮紋中心亦非暗紋中心，而是介乎第 2 條亮紋（$2\lambda$）與第 3 條暗紋（$2.5\lambda$）之間。',
    r'$\dfrac{1.17\times10^{-6}}{520\times10^{-9}}=2.25$. This is neither a whole number of wavelengths nor $(n+\tfrac12)\lambda$, so P is neither at the centre of a bright nor a dark fringe; it lies between the 2nd bright fringe ($2\lambda$) and the 3rd dark fringe ($2.5\lambda$).'))

# ---------- MC21 難：600 nm 亮、480 nm 暗的最小程差 ----------
found = None
for n in range(1, 20):
    dd = n * 600
    if near(dd / 480 % 1, 0.5):
        found = dd; break
assert found == 1200
assert near(2400 / 480, 5.0)
Q.append(mc(3,
    r'屏幕上 P 點與雙縫兩條狹縫的程差固定。用波長 600 nm 的光時，P 點是亮紋；改用波長 480 nm 的光時，P 點是暗紋。P 點的程差最小可能是多少？',
    r'The path difference from the two slits of a double slit to point P on a screen is fixed. With light of wavelength 600 nm, P is a bright fringe; with light of wavelength 480 nm, P is a dark fringe. What is the smallest possible path difference at P?',
    r'1.20 $\upmu$m', [r'0.24 $\upmu$m', r'0.60 $\upmu$m', r'2.40 $\upmu$m'], 'D',
    r'要同時符合 $n(600)$ 及 $(m+\tfrac12)(480)$。試 $n=1$：$600/480=1.25$，不符；$n=2$：$1200/480=2.5$，符合。所以最小程差 $=1.20\ \upmu$m。A 只符合 480 nm 暗紋；B 只符合 600 nm 亮紋；C：$2400/480=5$，480 nm 時是亮紋。',
    r'We need $n(600)=(m+\tfrac12)(480)$. Try $n=1$: $600/480=1.25$, no; $n=2$: $1200/480=2.5$, yes. So the smallest path difference is $1.20\ \upmu$m. A fits only the 480 nm dark condition; B fits only the 600 nm bright condition; C: $2400/480=5$, which is bright for 480 nm.'))

# ---------- MC22 中：反相微波（圖） ----------
lam, l1, l2 = 4.0, 52.0, 58.0
assert near((l2 - l1) / lam, 1.5)
Q.append(mc(2,
    r'下圖中，兩個微波發射器 S$_1$ 和 S$_2$ 由同一個振盪器推動，但\textbf{反相}地發出波長 4.0 cm 的微波（不按比例）。S$_1$P 和 S$_2$P 的長度如圖所示。接收器在 O 點和 P 點分別探測到甚麼？（O 點與兩發射器等距）',
    r'In the figure, microwave transmitters S$_1$ and S$_2$ are driven by the same oscillator but emit microwaves of wavelength 4.0 cm \textbf{in antiphase} (not to scale). The lengths S$_1$P and S$_2$P are shown. What does the receiver detect at O and at P? (O is equidistant from the transmitters.)',
    ('O：最弱；P：最強', 'O: minimum; P: maximum'),
    [('O：最強；P：最弱', 'O: maximum; P: minimum'),
     ('O：最弱；P：最弱', 'O: minimum; P: minimum'),
     ('O：最強；P：最強', 'O: maximum; P: maximum')], 'B',
    r'O 點程差為 0，反相波源的兩波反相相遇，最弱。P 點程差 $=58.0-52.0=6.0$ cm $=1.5\lambda$，再加上波源本身反相，兩波同相相遇，最強。A 是同相波源的結果。',
    r'At O the path difference is 0, so waves from antiphase sources meet in antiphase: minimum. At P the path difference is $58.0-52.0=6.0$ cm $=1.5\lambda$; together with the antiphase sources the waves meet in phase: maximum. A is the result for in-phase sources.',
    **figs(src2, 'mw', '52.0 cm', '58.0 cm', py=1.9, gen=False)))

# ---------- MC23 中：由 f、v 求 λ，判斷水波槽 P 點 ----------
f, vw = 12, 30.0   # cm/s
lam = vw / f
l1, l2 = 10.0, 13.75
assert near(lam, 2.5) and near((l2 - l1) / lam, 1.5)
Q.append(mc(2,
    r'水波槽中兩個同相的浸入器以 12 Hz 的頻率振動，水波的速率為 0.30 m s$^{-1}$。水面上 P 點與兩個浸入器的距離分別為 10.0 cm 和 13.75 cm。下列哪一項正確？',
    r'In a ripple tank, two dippers in phase vibrate at 12 Hz and the speed of the water waves is 0.30 m s$^{-1}$. Point P on the water surface is 10.0 cm and 13.75 cm from the two dippers. Which of the following is correct?',
    ('波長為 2.5 cm；P 點的水面幾乎靜止', 'The wavelength is 2.5 cm; the water at P is almost still'),
    [('波長為 2.5 cm；P 點的水面以最大振幅振動', 'The wavelength is 2.5 cm; the water at P vibrates with the largest amplitude'),
     ('波長為 3.6 cm；P 點的水面以最大振幅振動', 'The wavelength is 3.6 cm; the water at P vibrates with the largest amplitude'),
     ('波長為 40 cm；P 點的水面幾乎靜止', 'The wavelength is 40 cm; the water at P is almost still')], 'A',
    r'$\lambda=\dfrac{v}{f}=\dfrac{0.30}{12}=0.025$ m $=2.5$ cm。程差 $=13.75-10.0=3.75$ cm $=1.5\lambda$，相消，水面幾乎靜止。C：誤用 $\lambda=vf$；D：誤用 $\lambda=\dfrac{f}{v}$。',
    r'$\lambda=\dfrac{v}{f}=\dfrac{0.30}{12}=0.025$ m $=2.5$ cm. Path difference $=13.75-10.0=3.75$ cm $=1.5\lambda$: destructive, almost still. C uses $\lambda=vf$; D uses $\lambda=\dfrac{f}{v}$.'))

# ---------- MC24 中：哪些改動令暗紋變亮紋 ----------
Q.append(mc(2,
    r'兩個同相的相干光源至屏幕上 P 點的程差為 $1.5\lambda$（$\lambda$ 為光的波長），P 點是暗紋。下列哪些改動（其他不變）會令 P 點變成亮紋？\\(1) 改用波長為 $\tfrac12\lambda$ 的光\\(2) 改用波長為 $2\lambda$ 的光\\(3) 令兩個光源反相',
    r'The path difference from two coherent light sources in phase to point P on a screen is $1.5\lambda$, where $\lambda$ is the wavelength. P is a dark fringe. Which of the following changes (all else unchanged) would make P a bright fringe?\\(1) using light of wavelength $\tfrac12\lambda$\\(2) using light of wavelength $2\lambda$\\(3) making the two sources antiphase',
    st('13'), [st('1'), st('12'), st('123')], 'C',
    r'(1) 程差 $=\dfrac{1.5\lambda}{0.5\lambda}=3$ 個波長，亮紋。(2) 程差 $=0.75$ 個新波長，既非亮紋亦非暗紋。(3) 反相波源時，程差 $(n+\tfrac12)\lambda$ 變成相長，亮紋。',
    r'(1) Path difference $=\dfrac{1.5\lambda}{0.5\lambda}=3$ wavelengths: bright. (2) It is $0.75$ of the new wavelength: neither bright nor dark. (3) For antiphase sources, $(n+\tfrac12)\lambda$ gives constructive interference: bright.'))

# ---------- MC25 難：直角三角形，揚聲器 ----------
sep, x1, f = 3.0, 4.0, 510
x2 = math.hypot(sep, x1)
lam = v / f
d = x2 - x1
assert near(x2, 5.0) and near(d / lam, 1.5)
Q.append(mc(3,
    r'下圖中，兩個同相的揚聲器 S$_1$ 和 S$_2$ 相距 3.0 m，發出頻率 510 Hz 的聲音。P 點在 S$_1$ 的正前方 4.0 m，S$_1$P 與 S$_1$S$_2$ 互相垂直。聲速為 340 m s$^{-1}$。下列哪一項正確？',
    r'In the figure, loudspeakers S$_1$ and S$_2$ in phase are 3.0 m apart and emit sound of frequency 510 Hz. Point P is 4.0 m directly in front of S$_1$, with S$_1$P perpendicular to S$_1$S$_2$. The speed of sound is 340 m s$^{-1}$. Which of the following is correct?',
    (r'程差 $=1.0$ m $=1.5\lambda$；P 點聲音較弱', r'Path difference $=1.0$ m $=1.5\lambda$; the sound at P is soft'),
    [(r'程差 $=1.0$ m $=1.5\lambda$；P 點聲音較響', r'Path difference $=1.0$ m $=1.5\lambda$; the sound at P is loud'),
     (r'程差 $=3.0$ m $=4.5\lambda$；P 點聲音較弱', r'Path difference $=3.0$ m $=4.5\lambda$; the sound at P is soft'),
     (r'程差 $=1.0$ m $\approx0.67\lambda$；P 點聲音既非最響亦非最弱', r'Path difference $=1.0$ m $\approx0.67\lambda$; the sound at P is neither loudest nor softest')], 'C',
    r'S$_2$P $=\sqrt{3.0^2+4.0^2}=5.0$ m，程差 $=5.0-4.0=1.0$ m。$\lambda=\dfrac{340}{510}=0.667$ m，程差 $=\dfrac{1.0}{0.667}\lambda=1.5\lambda$，相消，聲音較弱。A：條件弄錯；B：把兩揚聲器的距離當作程差；D：誤用 $\lambda=\dfrac{f}{v}=1.5$ m。',
    r'S$_2$P $=\sqrt{3.0^2+4.0^2}=5.0$ m, so the path difference is $5.0-4.0=1.0$ m. $\lambda=\dfrac{340}{510}=0.667$ m, so the path difference is $\dfrac{1.0}{0.667}\lambda=1.5\lambda$: destructive, soft. A uses the wrong condition; B takes the separation as the path difference; D wrongly uses $\lambda=\dfrac{f}{v}=1.5$ m.',
    **figs(pyfig, 'spk', '3.0 m', '4.0 m')))

# ---------- MC26 難：反相揚聲器，最低頻率令 P 響 ----------
d = 0.40
fl = v / (2 * d)
assert near(fl, 425)
Q.append(mc(3,
    r'兩個揚聲器連接到同一個信號發生器，但接線令它們\textbf{反相}地發聲。兩個揚聲器至 P 點的程差為 0.40 m，聲速為 340 m s$^{-1}$。能令 P 點聲音最響的最低頻率是多少？',
    r'Two loudspeakers are connected to the same signal generator but wired so that they emit sound \textbf{in antiphase}. The path difference from the loudspeakers to P is 0.40 m and the speed of sound is 340 m s$^{-1}$. What is the lowest frequency that gives a loud sound at P?',
    '425 Hz', ['213 Hz', '850 Hz', '1275 Hz'], 'B',
    r'反相波源的相長條件：程差 $=(n+\tfrac12)\lambda$。最低頻率對應最長波長：$0.40=\tfrac12\lambda$，$\lambda=0.80$ m，$f=\dfrac{340}{0.80}=425$ Hz。A：用 $0.40=\tfrac14\lambda$；C：用同相波源的條件 $0.40=\lambda$；D：$0.40=1.5\lambda$，是第二個令 P 點最響的頻率。',
    r'For antiphase sources, constructive interference needs path difference $=(n+\tfrac12)\lambda$. The lowest frequency means the longest wavelength: $0.40=\tfrac12\lambda$, $\lambda=0.80$ m, $f=\dfrac{340}{0.80}=425$ Hz. A uses $0.40=\tfrac14\lambda$; C uses the in-phase condition $0.40=\lambda$; D, $0.40=1.5\lambda$, is the second such frequency.'))

# ---------- MC27 難：頻率由 200 Hz 調至 1000 Hz，P 點變弱幾次 ----------
d = 0.68
soft = [(k + 0.5) * v / d for k in range(10) if 200 < (k + 0.5) * v / d < 1000]
assert [round(x) for x in soft] == [250, 750]
Q.append(mc(3,
    r'兩個同相的揚聲器至 P 點的程差為 0.68 m，聲速為 340 m s$^{-1}$。把信號發生器的頻率由 200 Hz 慢慢調高至 1000 Hz。在這期間，P 點的聲音有多少次變成最弱？',
    r'The path difference from two loudspeakers in phase to P is 0.68 m and the speed of sound is 340 m s$^{-1}$. The frequency of the signal generator is slowly increased from 200 Hz to 1000 Hz. How many times does the sound at P become softest during this process?',
    '2', ['1', '3', '4'], 'A',
    r'最弱條件 $0.68=(n+\tfrac12)\lambda=(n+\tfrac12)\dfrac{340}{f}$，即 $f=(n+\tfrac12)\times500$ Hz $=250$、$750$、$1250$ Hz……。在 200 Hz 至 1000 Hz 之間只有 250 Hz 和 750 Hz，共 2 次。C、D：把最響的頻率（500 Hz、1000 Hz）也計算在內。',
    r'Softest when $0.68=(n+\tfrac12)\lambda=(n+\tfrac12)\dfrac{340}{f}$, i.e. $f=(n+\tfrac12)\times500$ Hz $=250$, $750$, $1250$ Hz, .... Between 200 Hz and 1000 Hz only 250 Hz and 750 Hz qualify: 2 times. C, D also count the loud frequencies (500 Hz, 1000 Hz).'))

# ---------- MC28 中：程差的規律 ----------
Q.append(mc(2,
    r'在雙縫干涉實驗中，兩條狹縫是同相的相干光源，光的波長為 $\lambda$。下列哪些敘述正確？\\(1) 兩條相鄰亮紋的程差相差 $\lambda$。\\(2) 一條亮紋與相鄰暗紋的程差相差 $\tfrac12\lambda$。\\(3) 中央亮紋一旁的第 3 條暗紋，程差為 $3\lambda$。',
    r"In a double-slit interference experiment, the two slits are coherent sources in phase and the wavelength of the light is $\lambda$. Which of the following statements are correct?\\(1) The path differences at two adjacent bright fringes differ by $\lambda$.\\(2) The path differences at a bright fringe and an adjacent dark fringe differ by $\tfrac12\lambda$.\\(3) The 3rd dark fringe on one side of the central fringe has a path difference of $3\lambda$.",
    st('12'), [st('1'), st('13'), st('123')], 'D',
    r'亮紋程差 $0,\lambda,2\lambda,\ldots$，相鄰亮紋相差 $\lambda$；暗紋程差 $0.5\lambda,1.5\lambda,2.5\lambda,\ldots$，位於亮紋之間，與相鄰亮紋相差 $\tfrac12\lambda$。第 3 條暗紋的程差是 $2.5\lambda$，所以 (3) 錯。',
    r'Bright fringes: $0,\lambda,2\lambda,\ldots$, so adjacent bright fringes differ by $\lambda$. Dark fringes: $0.5\lambda,1.5\lambda,2.5\lambda,\ldots$, lying between bright fringes and differing from them by $\tfrac12\lambda$. The 3rd dark fringe has $2.5\lambda$, so (3) is wrong.'))

# ---------- MC29 難：水變淺（v 減半，f 不變） ----------
Q.append(mc(3,
    r'水波槽中兩個同相的浸入器產生干涉圖樣。P 點在中垂線一旁的第 1 條節線上。現把水變淺，令水波的速率減半，而浸入器的頻率不變。下列哪些敘述正確？\\(1) 水波的波長減半。\\(2) P 點變成在一條腹線上。\\(3) 干涉圖樣中的節線數目增加。',
    r'Two dippers in phase produce an interference pattern in a ripple tank. Point P lies on the 1st nodal line on one side of the perpendicular bisector. The water is made shallower so that the wave speed is halved, while the frequency of the dippers is unchanged. Which of the following statements are correct?\\(1) The wavelength of the water waves is halved.\\(2) P now lies on an antinodal line.\\(3) The number of nodal lines in the pattern increases.',
    st('123'), [st('1'), st('12'), st('13')], 'C',
    r'(1) $\lambda=\dfrac{v}{f}$，$v$ 減半而 $f$ 不變，$\lambda$ 減半。(2) P 點程差不變，原本 $=\tfrac12\lambda$，等於新波長 $\lambda^{\prime}$ 的 1 倍，所以 P 點變成相長干涉，在腹線上。(3) 程差不可大於兩波源的距離；波長減半，符合 $(n+\tfrac12)\lambda^{\prime}$ 而小於波源距離的值增多，節線數目增加。',
    r"(1) $\lambda=\dfrac{v}{f}$; halving $v$ with $f$ unchanged halves $\lambda$. (2) The path difference at P is unchanged: it was $\tfrac12\lambda$, which equals one new wavelength $\lambda'$, so P becomes constructive: on an antinodal line. (3) The path difference cannot exceed the source separation; with a shorter wavelength more values of $(n+\tfrac12)\lambda'$ fit, so there are more nodal lines."))

# ---------- MC30 中：直角三角形，微波，哪個波長令 P 最強 ----------
sep, x1 = 20.0, 21.0
x2 = math.hypot(sep, x1)
d = x2 - x1
assert near(x2, 29.0) and near(d, 8.0)
for lm, r in ((2.0, 4.0), (3.2, 2.5)):
    assert near(d / lm, r)
Q.append(mc(2,
    r'兩個同相的微波發射器 S$_1$ 和 S$_2$ 相距 20.0 cm。P 點在 S$_1$ 的正前方 21.0 cm，S$_1$P 與 S$_1$S$_2$ 互相垂直（如圖，不按比例）。發射器發出下列哪一個波長的微波時，接收器在 P 點探測到最強的訊號？',
    r'Two microwave transmitters S$_1$ and S$_2$ in phase are 20.0 cm apart. Point P is 21.0 cm directly in front of S$_1$, with S$_1$P perpendicular to S$_1$S$_2$ (see the figure, not to scale). For which of the following wavelengths does a receiver at P detect a maximum signal?',
    '2.0 cm', ['2.4 cm', '3.2 cm', '4.8 cm'], 'A',
    r'S$_2$P $=\sqrt{20.0^2+21.0^2}=29.0$ cm，程差 $=29.0-21.0=8.0$ cm。最強時程差 $=n\lambda$：$\dfrac{8.0}{2.0}=4$，符合。$\dfrac{8.0}{2.4}=3.33$、$\dfrac{8.0}{4.8}=1.67$ 都不是整數；$\dfrac{8.0}{3.2}=2.5$，是最弱。',
    r'S$_2$P $=\sqrt{20.0^2+21.0^2}=29.0$ cm, so the path difference is $29.0-21.0=8.0$ cm. A maximum needs $n\lambda$: $\dfrac{8.0}{2.0}=4$, which fits. $\dfrac{8.0}{2.4}=3.33$ and $\dfrac{8.0}{4.8}=1.67$ are not whole numbers; $\dfrac{8.0}{3.2}=2.5$ gives a minimum.',
    **figs(pyfig, 'mw', '20.0 cm', '21.0 cm')))

# ---------------- path SQ ----------------
# SQ1 易：揚聲器 + 信號發生器
f, l1, l2 = 850, 6.30, 6.50
lam = v / f
assert near(lam, 0.40) and near((l2 - l1) / lam, 0.5)
Q.append(sq(1,
    r'下圖中，兩個揚聲器 S$_1$ 和 S$_2$ 連接到同一個信號發生器，發出頻率 850 Hz 的聲音（不按比例）。O 點與兩個揚聲器等距。一名學生沿收聽路線行走，在 P 點停下。S$_1$P 和 S$_2$P 的長度如圖所示。聲速為 340 m s$^{-1}$。',
    r'In the figure, loudspeakers S$_1$ and S$_2$ are connected to the same signal generator and emit sound of frequency 850 Hz (not to scale). O is equidistant from the two loudspeakers. A student walks along the listening path and stops at P. The lengths S$_1$P and S$_2$P are shown. The speed of sound is 340 m s$^{-1}$.',
    [P(1, 2, r'為甚麼兩個揚聲器要連接到同一個信號發生器？',
       r'Why are the two loudspeakers connected to the same signal generator?',
       r'令兩個揚聲器成為相干波源（頻率相同、相位差恆定）。\quad 1',
       r'To make the loudspeakers coherent sources (same frequency and constant phase difference). \quad 1', '1'),
     P(2, 2, r'求聲波的波長。', r'Find the wavelength of the sound.',
       r'$\lambda=\dfrac{v}{f}=\dfrac{340}{850}$ \quad 1M\\$=0.40$ m \quad 1A',
       r'$\lambda=\dfrac{v}{f}=\dfrac{340}{850}$ \quad 1M\\$=0.40$ m \quad 1A', '1M+1A'),
     P(2, 3, r'學生在 P 點聽到的聲音較響還是較弱？寫出計算。',
       r'Is the sound heard at P loud or soft? Show your working.',
       r'程差 $=6.50-6.30=0.20$ m $=\tfrac12\lambda$ \quad 1M\\兩列聲波反相相遇，相消干涉，聲音較弱。\quad 1A',
       r'Path difference $=6.50-6.30=0.20$ m $=\tfrac12\lambda$ \quad 1M\\The waves meet in antiphase and interfere destructively: soft. \quad 1A', '1M+1A')],
    **figs(src2, 'spk', '6.30 m', '6.50 m', py=1.6)))

# SQ2 易：反相波源的波峰波谷圖 A、B、C
pts31 = [(4, 3.5, 'A'), (3, 3, 'B'), (2.5, 3, 'C')]


def _kind(r, src2):
    """S1 同 S2（反相）在半徑 r（以 λ 計）的線是波峰還是波谷"""
    frac = (r + (0.5 if src2 else 0.0)) % 1
    assert frac in (0.0, 0.5)
    return 'crest' if frac == 0.0 else 'trough'


_res = {}
for r1, r2, lab in pts31:
    k1, k2 = _kind(r1, False), _kind(r2, True)
    _res[lab] = (k1, k2, 'con' if k1 == k2 else 'des')
assert [_res[x][2] for x in 'ABC'] == ['con', 'des', 'con']
assert _res['A'][:2] == ('crest', 'crest') and _res['B'][:2] == ('crest', 'trough') and _res['C'][:2] == ('trough', 'trough')
fz = {'fig_zh': crest_fig('zh', pts31, anti=True),
      'fig_en': crest_fig('en', pts31, anti=True)}
Q.append(sq(1,
    r'下圖顯示水波槽中兩個\textbf{反相}的點波源 S$_1$ 和 S$_2$ 在某一刻產生的水波（S$_1$ 產生波峰時，S$_2$ 產生波谷）。實線表示波峰，虛線表示波谷。B 點與 S$_1$、S$_2$ 的距離相等。',
    r'The figure shows the water waves produced at an instant by two point sources S$_1$ and S$_2$ \textbf{in antiphase} in a ripple tank (when S$_1$ produces a crest, S$_2$ produces a trough). Solid lines represent crests and dashed lines represent troughs. Point B is equidistant from S$_1$ and S$_2$.',
    [P(3, 3, r'指出 A、B、C 三點各發生相長干涉還是相消干涉。',
       r'State whether constructive or destructive interference occurs at each of A, B and C.',
       r'A：相長干涉（波峰遇波峰） \quad 1\\B：相消干涉（波峰遇波谷） \quad 1\\C：相長干涉（波谷遇波谷） \quad 1',
       r'A: constructive (crest meets crest) \quad 1\\B: destructive (crest meets trough) \quad 1\\C: constructive (trough meets trough) \quad 1', '1+1+1'),
     P(2, 3, r'B 點與兩個波源的距離相等，但 B 點並沒有發生相長干涉。解釋原因。',
       r'B is equidistant from the two sources, yet constructive interference does not occur at B. Explain why.',
       r'兩波由波源到 B 點所走的距離相同（程差為零），但兩個波源本身反相，所以兩波到達 B 點時仍然反相 \quad 1\\一列波的波峰與另一列波的波谷相遇，互相抵消，B 點水面幾乎靜止，發生相消干涉 \quad 1',
       r'The two waves travel the same distance to B (zero path difference), but the sources themselves are in antiphase, so the waves are still in antiphase when they reach B \quad 1\\A crest of one wave meets a trough of the other and they cancel; the water at B is almost still and destructive interference occurs \quad 1', '1+1')],
    **fz))

# SQ3 易：640 nm，條紋圖
lam = 640
Q.append(sq(1,
    r'波長 640 nm 的激光照射雙縫，屏幕上形成干涉條紋，如下圖所示。O 是中央亮紋的中心，P 是 O 點右方第 1 條暗紋的中心，Q 是 O 點左方第 2 條亮紋的中心（中央亮紋不計）。',
    r'Laser light of wavelength 640 nm illuminates a double slit and forms the interference fringes shown on a screen. O is the centre of the central bright fringe, P is the centre of the 1st dark fringe to the right of O, and Q is the centre of the 2nd bright fringe to the left of O (central fringe not counted).',
    [P(1, 2, r'寫出暗紋的程差條件。', r'State the condition on path difference for a dark fringe.',
       r'程差 $=(n+\tfrac12)\lambda$，$n=0,1,2,\ldots$ \quad 1',
       r'Path difference $=(n+\tfrac12)\lambda$, $n=0,1,2,\ldots$ \quad 1', '1'),
     P(2, 3, r'求兩條狹縫至 P 點及至 Q 點的程差。', r'Find the path differences from the two slits to P and to Q.',
       r'P：$\tfrac12\lambda=320$ nm \quad 1\\Q：$2\lambda=1280$ nm（$=1.28\ \upmu$m）\quad 1',
       r'P: $\tfrac12\lambda=320$ nm \quad 1\\Q: $2\lambda=1280$ nm ($=1.28\ \upmu$m) \quad 1', '1+1'),
     P(2, 3, r'解釋為何 P 點是暗紋。', r'Explain why P is a dark fringe.',
       r'兩列光波到達 P 點時反相（相差半個周期）。\quad 1\\發生相消干涉，互相抵消。\quad 1',
       r'The two light waves arrive at P in antiphase (half a cycle out of step). \quad 1\\Destructive interference occurs and they cancel. \quad 1', '1+1')],
    **figs(strip_pts, 4, [(0.5, 'P'), (0, 'O'), (-2, 'Q')], sep=0.9)))

# SQ4 易：禮堂揚聲器（無圖）
f = 500
lam = v / f
assert near(lam, 0.68)
Q.append(sq(1,
    r'禮堂台上兩個揚聲器連接到同一個擴音器，同相地發出頻率 500 Hz 的聲音。一名學生在台前沿一條直線行走，發現聲音時響時弱。聲速為 340 m s$^{-1}$。',
    r'Two loudspeakers on a stage are connected to the same amplifier and emit sound of frequency 500 Hz in phase. A student walks along a straight line in front of the stage and finds that the sound is alternately loud and soft. The speed of sound is 340 m s$^{-1}$.',
    [P(1, 1, r'寫出這個現象的名稱。', r'Name this phenomenon.',
       r'（聲波的）干涉 \quad 1', r'Interference (of sound waves) \quad 1', '1'),
     P(2, 3, r'求在學生聽到聲音最弱、而又最接近中垂線的位置，兩個揚聲器至該處的程差。',
       r'Find the path difference from the two loudspeakers to the soft position nearest to the perpendicular bisector.',
       r'$\lambda=\dfrac{340}{500}=0.68$ m \quad 1M\\程差 $=\tfrac12\lambda=0.34$ m \quad 1A',
       r'$\lambda=\dfrac{340}{500}=0.68$ m \quad 1M\\Path difference $=\tfrac12\lambda=0.34$ m \quad 1A', '1M+1A'),
     P(1, 2, r'在聲音最弱的位置，學生仍然聽到少許聲音。寫出一個原因。',
       r'At the soft positions the student can still hear some sound. Give one reason.',
       r'兩個揚聲器至該處的距離不同，兩列聲波的振幅不相等，不能完全抵消。／聲音經牆壁反射。（任何一項）\quad 1',
       r'The distances from the two loudspeakers are different, so the amplitudes are unequal and the waves do not cancel completely. / Sound is reflected by the walls. (any one) \quad 1', '1')]))

# SQ5 易：水波槽 8.0 Hz（圖）
f, lam, l1, l2 = 8.0, 1.5, 6.0, 10.5
assert near((l2 - l1) / lam, 3.0)
Q.append(sq(1,
    r'下圖是水波槽的俯視圖（不按比例）。兩個同相的浸入器 S$_1$ 和 S$_2$ 以 8.0 Hz 的頻率振動，產生波長 1.5 cm 的水波。X 點與 S$_1$、S$_2$ 的距離如圖所示。',
    r'The figure shows the top view of a ripple tank (not to scale). Two dippers S$_1$ and S$_2$ in phase vibrate at 8.0 Hz and produce water waves of wavelength 1.5 cm. The distances of point X from S$_1$ and S$_2$ are shown.',
    [P(2, 2, r'求水波的速率。', r'Find the speed of the water waves.',
       r'$v=f\lambda=8.0\times0.015$ \quad 1M\\$=0.12$ m s$^{-1}$ \quad 1A',
       r'$v=f\lambda=8.0\times0.015$ \quad 1M\\$=0.12$ m s$^{-1}$ \quad 1A', '1M+1A'),
     P(2, 3, r'X 點發生相長干涉還是相消干涉？寫出計算。', r'Does constructive or destructive interference occur at X? Show your working.',
       r'程差 $=10.5-6.0=4.5$ cm $=3\lambda$ \quad 1M\\相長干涉 \quad 1A',
       r'Path difference $=10.5-6.0=4.5$ cm $=3\lambda$ \quad 1M\\Constructive interference \quad 1A', '1M+1A'),
     P(1, 2, r'描述 X 點水面的運動。', r'Describe the motion of the water surface at X.',
       r'以最大振幅（兩列波振幅之和）上下振動。\quad 1',
       r'It vibrates up and down with the largest amplitude (sum of the two amplitudes). \quad 1', '1')],
    **figs(src2, 'dip', '6.0 cm', '10.5 cm', py=1.7, O=False, plab='X')))

# SQ6 中：反相微波（圖）
lam, l1, l2 = 2.8, 36.4, 43.4
assert near((l2 - l1) / lam, 2.5)
Q.append(sq(2,
    r'下圖中，兩個微波發射器 S$_1$ 和 S$_2$ 由同一個振盪器推動，但接線令它們\textbf{反相}地發出波長 2.8 cm 的微波（不按比例）。O 點與兩發射器等距。接收器沿虛線移動，X 點與兩發射器的距離如圖所示。',
    r'In the figure, microwave transmitters S$_1$ and S$_2$ are driven by the same oscillator but wired to emit microwaves of wavelength 2.8 cm \textbf{in antiphase} (not to scale). O is equidistant from the transmitters. A receiver moves along the dashed line; the distances of X from the transmitters are shown.',
    [P(2, 2, r'以波長的倍數表示兩發射器至 X 點的程差。', r'Express the path difference from the transmitters to X in terms of the wavelength.',
       r'程差 $=43.4-36.4=7.0$ cm \quad 1M\\$=\dfrac{7.0}{2.8}\lambda=2.5\lambda$ \quad 1A',
       r'Path difference $=43.4-36.4=7.0$ cm \quad 1M\\$=\dfrac{7.0}{2.8}\lambda=2.5\lambda$ \quad 1A', '1M+1A'),
     P(2, 3, r'接收器在 X 點探測到最強還是最弱的訊號？解釋你的答案。', r'Does the receiver detect a maximum or a minimum signal at X? Explain your answer.',
       r'程差 $2.5\lambda$ 本身令兩波相差半個周期，加上波源反相（再差半個周期），兩波同相到達。\quad 1\\相長干涉，訊號最強。\quad 1',
       r'A path difference of $2.5\lambda$ gives half a cycle; with the sources in antiphase (another half cycle) the waves arrive in phase. \quad 1\\Constructive interference: maximum signal. \quad 1', '1+1'),
     P(2, 2, r'若把接線改正，令兩發射器同相，接收器在 O 點和 X 點分別探測到甚麼？',
       r'If the wiring is corrected so that the transmitters are in phase, what does the receiver detect at O and at X?',
       r'O：最強 \quad 1\\X：最弱 \quad 1', r'O: maximum \quad 1\\X: minimum \quad 1', '1+1')],
    **figs(src2, 'mw', '36.4 cm', '43.4 cm', py=1.9, gen=False, plab='X')))

# SQ7 中：調頻（無圖）
d = 0.51
l1 = v / 1000
fl = v / d
l3 = v / 2000
assert near(d / l1, 1.5) and near(d / l3, 3.0)
Q.append(sq(2,
    r'兩個同相的揚聲器至 P 點的程差為 0.51 m。聲速為 340 m s$^{-1}$。',
    r'The path difference from two loudspeakers in phase to point P is 0.51 m. The speed of sound is 340 m s$^{-1}$.',
    [P(3, 3, r'揚聲器發出 1000 Hz 的聲音。P 點的聲音較響還是較弱？寫出計算。', r'The loudspeakers emit sound of 1000 Hz. Is the sound at P loud or soft? Show your working.',
       r'$\lambda=\dfrac{340}{1000}=0.34$ m \quad 1M\\程差 $=\dfrac{0.51}{0.34}\lambda=1.5\lambda$ \quad 1M\\相消干涉，較弱 \quad 1A',
       r'$\lambda=\dfrac{340}{1000}=0.34$ m \quad 1M\\Path difference $=\dfrac{0.51}{0.34}\lambda=1.5\lambda$ \quad 1M\\Destructive: soft \quad 1A', '1M+1M+1A'),
     P(2, 3, r'求能令 P 點聲音最響的最低頻率。', r'Find the lowest frequency that makes the sound at P loud.',
       r'最長波長：$\lambda=0.51$ m（程差 $=\lambda$）\quad 1M\\$f=\dfrac{340}{0.51}=%s$ Hz \quad 1A' % sf(fl),
       r'Longest wavelength: $\lambda=0.51$ m (path difference $=\lambda$) \quad 1M\\$f=\dfrac{340}{0.51}=%s$ Hz \quad 1A' % sf(fl), '1M+1A'),
     P(2, 2, r'若頻率改為 2000 Hz，P 點的聲音較響還是較弱？解釋你的答案。', r'If the frequency is changed to 2000 Hz, is the sound at P loud or soft? Explain your answer.',
       r'$\lambda=0.17$ m，程差 $=3\lambda$ \quad 1\\兩波同相相遇，相長，較響 \quad 1',
       r'$\lambda=0.17$ m, path difference $=3\lambda$ \quad 1\\The waves meet in phase: constructive, loud \quad 1', '1+1')]))

# SQ8 中：直角三角形揚聲器
sep, x1 = 2.4, 3.2
x2 = math.hypot(sep, x1)
d = x2 - x1
f = 1275
lam = v / f
fs = v / (2 * d)
assert near(x2, 4.0) and near(d / lam, 3.0)
Q.append(sq(2,
    r'下圖中，兩個同相的揚聲器 S$_1$ 和 S$_2$ 相距 2.4 m。一個咪高峰放在 S$_1$ 正前方 3.2 m 的 P 點，S$_1$P 與 S$_1$S$_2$ 互相垂直。聲速為 340 m s$^{-1}$。',
    r'In the figure, loudspeakers S$_1$ and S$_2$ in phase are 2.4 m apart. A microphone is placed at P, 3.2 m directly in front of S$_1$, with S$_1$P perpendicular to S$_1$S$_2$. The speed of sound is 340 m s$^{-1}$.',
    [P(2, 3, r'求 S$_2$P 的長度及兩個揚聲器至 P 點的程差。', r'Find the length S$_2$P and the path difference from the loudspeakers to P.',
       r'S$_2$P $=\sqrt{2.4^2+3.2^2}=4.0$ m \quad 1A\\程差 $=4.0-3.2=0.80$ m \quad 1A',
       r'S$_2$P $=\sqrt{2.4^2+3.2^2}=4.0$ m \quad 1A\\Path difference $=4.0-3.2=0.80$ m \quad 1A', '1A+1A'),
     P(2, 3, r'揚聲器發出 1275 Hz 的聲音。咪高峰在 P 點收到的聲音較響還是較弱？寫出計算。', r'The loudspeakers emit sound of 1275 Hz. Does the microphone at P pick up a loud or a soft sound? Show your working.',
       r'$\lambda=\dfrac{340}{1275}=%s$ m，程差 $=\dfrac{0.80}{%s}\lambda=3\lambda$ \quad 1M\\相長干涉，較響 \quad 1A' % (sf(lam), sf(lam)),
       r'$\lambda=\dfrac{340}{1275}=%s$ m, path difference $=\dfrac{0.80}{%s}\lambda=3\lambda$ \quad 1M\\Constructive: loud \quad 1A' % (sf(lam), sf(lam)), '1M+1A'),
     P(2, 3, r'求能令 P 點聲音最弱的最低頻率。', r'Find the lowest frequency that makes the sound at P soft.',
       r'$0.80=\tfrac12\lambda$，$\lambda=1.6$ m \quad 1M\\$f=\dfrac{340}{1.6}=%s$ Hz \quad 1A' % sf(fs),
       r'$0.80=\tfrac12\lambda$, $\lambda=1.6$ m \quad 1M\\$f=\dfrac{340}{1.6}=%s$ Hz \quad 1A' % sf(fs), '1M+1A')],
    **figs(pyfig, 'spk', '2.4 m', '3.2 m')))

# SQ9 中：條紋圖 O、P、Q
lam = 600e-9
dq = 3 * lam
darks = [k + 0.5 for k in range(-3, 4) if -1.5 < k + 0.5 < 3]
assert len(darks) == 4
Q.append(sq(2,
    r'在雙縫干涉實驗中，所用光的波長為 600 nm。下圖顯示屏幕上的條紋：O 是中央亮紋的中心，P 是 O 點左方第 2 條暗紋的中心，Q 是 O 點右方第 3 條亮紋的中心（中央亮紋不計）。',
    r'In a double-slit interference experiment, light of wavelength 600 nm is used. The figure shows the fringes on the screen: O is the centre of the central bright fringe, P is the centre of the 2nd dark fringe to the left of O, and Q is the centre of the 3rd bright fringe to the right of O (central fringe not counted).',
    [P(2, 2, r'以 $\lambda$ 表示兩條狹縫至 P 點及至 Q 點的程差。', r'Express the path differences from the two slits to P and to Q in terms of $\lambda$.',
       r'P：$1.5\lambda$ \quad 1\\Q：$3\lambda$ \quad 1', r'P: $1.5\lambda$ \quad 1\\Q: $3\lambda$ \quad 1', '1+1'),
     P(1, 2, r'求兩條狹縫至 Q 點的程差，答案以 m 表示。', r'Find the path difference from the two slits to Q in m.',
       r'$3\times600\times10^{-9}=%s$ m \quad 1A' % sci(dq, 2), r'$3\times600\times10^{-9}=%s$ m \quad 1A' % sci(dq, 2), '1A'),
     P(2, 3, r'P 點與 Q 點之間（P 點不計）共有多少條暗紋？解釋你的答案。', r'How many dark fringes are there between P and Q (P not counted)? Explain your answer.',
       r'O 點左方第 1 條暗紋及右方第 1、2、3 條暗紋都在 P、Q 之間 \quad 1\\共 4 條 \quad 1A',
       r'The 1st dark fringe to the left of O and the 1st, 2nd and 3rd dark fringes to the right of O lie between P and Q \quad 1\\4 in total \quad 1A', '1+1A')],
    **figs(strip_pts, 4, [(-1.5, 'P'), (0, 'O'), (3, 'Q')], sep=0.9)))

# SQ10 中：水波槽節線 N（圖）
l1, l2 = 9.0, 12.0
lam = (l2 - l1) / 1.5
vw = 10 * lam / 100
lam2 = vw * 100 / 20
assert near(lam, 2.0) and near(vw, 0.20) and near((l2 - l1) / lam2, 3.0)
Q.append(sq(2,
    r'下圖是水波槽的俯視圖（不按比例）。兩個同相的浸入器 S$_1$ 和 S$_2$ 以 10 Hz 的頻率振動。N 點在中垂線一旁的第 2 條節線上，N 點與 S$_1$、S$_2$ 的距離如圖所示。',
    r'The figure shows the top view of a ripple tank (not to scale). Two dippers S$_1$ and S$_2$ in phase vibrate at 10 Hz. Point N lies on the 2nd nodal line on one side of the perpendicular bisector. The distances of N from S$_1$ and S$_2$ are shown.',
    [P(2, 3, r'求水波的波長。', r'Find the wavelength of the water waves.',
       r'第 2 條節線：程差 $=1.5\lambda$ \quad 1M\\$1.5\lambda=12.0-9.0=3.0$ cm，$\lambda=2.0$ cm \quad 1A',
       r'2nd nodal line: path difference $=1.5\lambda$ \quad 1M\\$1.5\lambda=12.0-9.0=3.0$ cm, $\lambda=2.0$ cm \quad 1A', '1M+1A'),
     P(1, 2, r'求水波的速率。', r'Find the speed of the water waves.',
       r'$v=f\lambda=10\times0.020=0.20$ m s$^{-1}$ \quad 1A', r'$v=f\lambda=10\times0.020=0.20$ m s$^{-1}$ \quad 1A', '1A'),
     P(2, 3, r'把頻率調高至 20 Hz（水波速率不變）。N 點的水面會怎樣？寫出計算。', r'The frequency is increased to 20 Hz (wave speed unchanged). What happens to the water at N? Show your working.',
       r'新波長 $=\dfrac{0.20}{20}=0.010$ m $=1.0$ cm；程差 $=3.0$ cm $=3\lambda$ \quad 1M\\相長干涉，N 點以最大振幅振動（在腹線上）\quad 1A',
       r'New wavelength $=\dfrac{0.20}{20}=0.010$ m $=1.0$ cm; path difference $=3.0$ cm $=3\lambda$ \quad 1M\\Constructive: N vibrates with the largest amplitude (on an antinodal line) \quad 1A', '1M+1A'),
     P(1, 1, r'頻率調高後，相鄰節線之間的距離會增加、減少還是不變？', r'After the frequency is increased, does the separation between adjacent nodal lines increase, decrease or stay the same?',
       r'減少 \quad 1', r'It decreases. \quad 1', '1')],
    **figs(src2, 'dip', '9.0 cm', '12.0 cm', py=1.9, O=False, plab='N')))

# SQ11 中：無線電天線（無圖）
f = 1.5e6
lam = 3e8 / f
assert near(lam, 200) and near(500 / lam, 2.5)
Q.append(sq(2,
    r'一個電台用兩支天線同相地發出頻率 1.5 MHz 的無線電波。一部汽車在附近的公路上行駛，車上的收音機收到的訊號時強時弱。（$c=3.0\times10^{8}$ m s$^{-1}$）',
    r'A radio station uses two aerials to emit radio waves of frequency 1.5 MHz in phase. A car travels along a nearby road and the signal received by its radio becomes alternately strong and weak. ($c=3.0\times10^{8}$ m s$^{-1}$)',
    [P(2, 2, r'求無線電波的波長。', r'Find the wavelength of the radio waves.',
       r'$\lambda=\dfrac{c}{f}=\dfrac{3.0\times10^{8}}{1.5\times10^{6}}$ \quad 1M\\$=200$ m \quad 1A',
       r'$\lambda=\dfrac{c}{f}=\dfrac{3.0\times10^{8}}{1.5\times10^{6}}$ \quad 1M\\$=200$ m \quad 1A', '1M+1A'),
     P(2, 2, r'汽車在 R 點時，兩支天線至 R 點的程差為 500 m。收音機在 R 點收到的訊號強還是弱？寫出計算。', r'At point R the path difference from the two aerials is 500 m. Is the signal at R strong or weak? Show your working.',
       r'程差 $=\dfrac{500}{200}\lambda=2.5\lambda$ \quad 1M\\相消干涉，訊號弱 \quad 1A',
       r'Path difference $=\dfrac{500}{200}\lambda=2.5\lambda$ \quad 1M\\Destructive: weak signal \quad 1A', '1M+1A'),
     P(2, 3, r'解釋為何汽車行駛時，收到的訊號時強時弱。', r'Explain why the signal becomes alternately strong and weak as the car moves.',
       r'汽車位置改變，兩支天線至汽車的程差不斷改變。\quad 1\\程差為 $n\lambda$ 時相長（強），為 $(n+\tfrac12)\lambda$ 時相消（弱），兩者交替出現。\quad 1',
       r'As the car moves, the path difference from the two aerials keeps changing. \quad 1\\It is alternately $n\lambda$ (constructive, strong) and $(n+\tfrac12)\lambda$ (destructive, weak). \quad 1', '1+1')]))

# SQ12 中：反相揚聲器 O、Q（圖）
lam = 0.50
assert near(0.75 / lam, 1.5)
nt = {'zh': '（S$_2$ 的接線已對調，兩揚聲器反相）', 'en': '(the wires of S$_2$ are interchanged: the loudspeakers are in antiphase)'}
Q.append(sq(2,
    r'下圖中，兩個揚聲器 S$_1$ 和 S$_2$ 連接到同一個信號發生器，但 S$_2$ 的兩條接線對調了，令兩個揚聲器\textbf{反相}地發出波長 0.50 m 的聲音。O 點與兩個揚聲器等距。',
    r'In the figure, loudspeakers S$_1$ and S$_2$ are connected to the same signal generator, but the two wires of S$_2$ are interchanged so that the loudspeakers emit sound of wavelength 0.50 m \textbf{in antiphase}. O is equidistant from the two loudspeakers.',
    [P(2, 3, r'一名學生在 O 點聽到的聲音較響還是較弱？解釋你的答案。', r'Does a student at O hear a loud or a soft sound? Explain your answer.',
       r'O 點程差為零，但兩波源反相，兩列聲波反相到達 O 點。\quad 1\\相消干涉，聲音較弱。\quad 1',
       r'The path difference at O is zero, but the sources are in antiphase, so the waves arrive at O in antiphase. \quad 1\\Destructive interference: soft. \quad 1', '1+1'),
     P(1, 2, r'學生由 O 點沿收聽路線移動。在第一個聲音最響的位置，兩個揚聲器的程差是多少？', r'The student moves from O along the listening path. What is the path difference at the first position of loud sound?',
       r'$\tfrac12\lambda=0.25$ m \quad 1A', r'$\tfrac12\lambda=0.25$ m \quad 1A', '1A'),
     P(2, 2, r'兩個揚聲器至 Q 點的程差為 0.75 m。學生在 Q 點聽到的聲音較響還是較弱？寫出計算。', r'The path difference from the loudspeakers to Q is 0.75 m. Is the sound at Q loud or soft? Show your working.',
       r'程差 $=\dfrac{0.75}{0.50}\lambda=1.5\lambda$ \quad 1M\\波源反相，程差 $(n+\tfrac12)\lambda$ 時相長，較響 \quad 1A',
       r'Path difference $=\dfrac{0.75}{0.50}\lambda=1.5\lambda$ \quad 1M\\With antiphase sources, $(n+\tfrac12)\lambda$ gives constructive interference: loud \quad 1A', '1M+1A')],
    **figs(src2, 'spk', None, None, plab=None, qpt=('Q', 1.7), note=nt)))

# SQ13 中：數據表
f = 850
lam = v / f
rows_d = [('K', 5.00, 5.00), ('L', 5.20, 5.40), ('M', 5.35, 6.15), ('N', 6.10, 5.50)]
res = []
for nm, a1, a2 in rows_d:
    r = abs(a2 - a1) / lam
    res.append(r)
assert [round(x, 3) for x in res] == [0.0, 0.5, 2.0, 1.5]
assert all(abs(abs(a2 - a1) / (lam / 2) - round(abs(a2 - a1) / (lam / 2))) < 1e-6 for _, a1, a2 in rows_d)
tb = lambda L: table(L, [({'zh': '位置', 'en': 'position'}, [r[0] for r in rows_d]),
                         ({'zh': '與 S$_1$ 的距離 / m', 'en': 'distance from S$_1$ / m'}, ['%.2f' % r[1] for r in rows_d]),
                         ({'zh': '與 S$_2$ 的距離 / m', 'en': 'distance from S$_2$ / m'}, ['%.2f' % r[2] for r in rows_d])], hw=3.4, cw=1.4)
Q.append(sq(2,
    r'兩個同相的揚聲器 S$_1$ 和 S$_2$ 發出頻率 850 Hz 的聲音。一名學生用咪高峰在 K、L、M、N 四個位置量度聲音，各位置與兩個揚聲器的距離列於下表。聲速為 340 m s$^{-1}$。',
    r'Two loudspeakers S$_1$ and S$_2$ in phase emit sound of frequency 850 Hz. A student measures the sound with a microphone at four positions K, L, M and N. The distances of each position from the loudspeakers are listed in the table. The speed of sound is 340 m s$^{-1}$.',
    [P(1, 2, r'求聲波的波長。', r'Find the wavelength of the sound.',
       r'$\lambda=\dfrac{340}{850}=0.40$ m \quad 1A', r'$\lambda=\dfrac{340}{850}=0.40$ m \quad 1A', '1A'),
     P(4, 5, r'求每個位置的程差，並指出咪高峰在該處收到的聲音較響還是較弱。', r'Find the path difference at each position and state whether the sound picked up there is loud or soft.',
       r'K：0，較響 \quad 1\\L：0.20 m $=0.5\lambda$，較弱 \quad 1\\M：0.80 m $=2\lambda$，較響 \quad 1\\N：0.60 m $=1.5\lambda$，較弱 \quad 1',
       r'K: 0, loud \quad 1\\L: 0.20 m $=0.5\lambda$, soft \quad 1\\M: 0.80 m $=2\lambda$, loud \quad 1\\N: 0.60 m $=1.5\lambda$, soft \quad 1', '1+1+1+1'),
     P(2, 3, r'若把頻率調高至 1700 Hz，哪些位置的聲音較響？解釋你的答案。', r'If the frequency is increased to 1700 Hz, at which positions is the sound loud? Explain your answer.',
       r'新波長 $=0.20$ m，四個程差 0、0.20、0.80、0.60 m 都是新波長的整數倍 \quad 1\\K、L、M、N 全部較響 \quad 1A',
       r'New wavelength $=0.20$ m; the path differences 0, 0.20, 0.80 and 0.60 m are all whole numbers of the new wavelength \quad 1\\K, L, M and N are all loud \quad 1A', '1+1A')],
    fig_zh=tb('zh'), fig_en=tb('en')))

# SQ14 中：訊號強度圖
lam = 3.0
Q.append(sq(2,
    r'兩個同相的微波發射器發出波長 3.0 cm 的微波。接收器沿直線 XY 移動，O 點與兩個發射器等距。下圖顯示接收器的訊號強度隨位置的變化。J 是 O 點右方第 2 個訊號最弱的位置，K 是 O 點左方第 3 個訊號最強的位置（O 點不計）。',
    r'Two microwave transmitters in phase emit microwaves of wavelength 3.0 cm. A receiver moves along a straight line XY; O is equidistant from the transmitters. The graph shows how the signal strength varies with position. J is the 2nd position of minimum signal to the right of O, and K is the 3rd position of maximum signal to the left of O (O not counted).',
    [P(1, 1, r'兩個發射器至 O 點的程差是多少？', r'What is the path difference from the transmitters to O?',
       r'0 \quad 1', r'0 \quad 1', '1'),
     P(2, 2, r'求兩個發射器至 J 點的程差。', r'Find the path difference from the transmitters to J.',
       r'$1.5\lambda$ \quad 1M\\$=1.5\times3.0=4.5$ cm \quad 1A', r'$1.5\lambda$ \quad 1M\\$=1.5\times3.0=4.5$ cm \quad 1A', '1M+1A'),
     P(1, 1, r'求兩個發射器至 K 點的程差。', r'Find the path difference from the transmitters to K.',
       r'$3\lambda=9.0$ cm \quad 1A', r'$3\lambda=9.0$ cm \quad 1A', '1A'),
     P(1, 2, r'圖中最弱位置的訊號強度不是零。寫出一個原因。', r'The signal strength at the minima in the graph is not zero. Give one reason.',
       r'兩個發射器至該點的距離不同，兩列波的振幅不相等，不能完全抵消。／微波經四周物件反射。（任何一項）\quad 1',
       r'The distances from the two transmitters are different, so the amplitudes are unequal and the waves do not cancel completely. / Microwaves are reflected by nearby objects. (any one) \quad 1', '1')],
    **figs(tsig, 0.8, [(1.5, 'J'), (-3, 'K')])))

# SQ15 難：調頻，第一次最弱在 170 Hz
f1 = 170
lam1 = v / f1
d = lam1 / 2
f2 = 1.5 * v / d
f3 = v / d
assert near(d, 1.0) and near(f2, 510) and near(f3, 340)
Q.append(sq(3,
    r'兩個同相的揚聲器連接到同一個信號發生器。一名學生站在 P 點。把頻率由很低的數值慢慢調高，學生發現頻率為 170 Hz 時，P 點的聲音第一次變成最弱。聲速為 340 m s$^{-1}$。',
    r'Two loudspeakers in phase are connected to the same signal generator. A student stands at P. The frequency is slowly increased from a very low value, and the student finds that the sound at P first becomes softest at 170 Hz. The speed of sound is 340 m s$^{-1}$.',
    [P(2, 3, r'求兩個揚聲器至 P 點的程差。', r'Find the path difference from the loudspeakers to P.',
       r'$\lambda=\dfrac{340}{170}=2.0$ m；第一次最弱，程差 $=\tfrac12\lambda$ \quad 1M\\程差 $=1.0$ m \quad 1A',
       r'$\lambda=\dfrac{340}{170}=2.0$ m; first softest, so path difference $=\tfrac12\lambda$ \quad 1M\\Path difference $=1.0$ m \quad 1A', '1M+1A'),
     P(2, 3, r'頻率繼續調高。求 P 點的聲音第二次變成最弱時的頻率。', r'The frequency is increased further. Find the frequency at which the sound at P becomes softest for the second time.',
       r'$1.0=1.5\lambda$，$\lambda=0.667$ m \quad 1M\\$f=\dfrac{340}{0.667}=510$ Hz \quad 1A',
       r'$1.0=1.5\lambda$, $\lambda=0.667$ m \quad 1M\\$f=\dfrac{340}{0.667}=510$ Hz \quad 1A', '1M+1A'),
     P(1, 2, r'在這兩個頻率之間，P 點的聲音在哪一個頻率最響？', r'At what frequency between these two is the sound at P loudest?',
       r'程差 $=\lambda=1.0$ m，$f=340$ Hz \quad 1A', r'Path difference $=\lambda=1.0$ m, $f=340$ Hz \quad 1A', '1A'),
     P(2, 3, r'若把其中一個揚聲器的接線對調，再把頻率調回 170 Hz，P 點的聲音會怎樣？解釋你的答案。', r'If the wires of one loudspeaker are interchanged and the frequency is set back to 170 Hz, what happens to the sound at P? Explain your answer.',
       r'兩揚聲器變成反相，程差 $\tfrac12\lambda$ 再加上波源的半個周期相差，兩波同相到達 \quad 1\\相長干涉，聲音最響 \quad 1',
       r'The loudspeakers become antiphase; the path difference of $\tfrac12\lambda$ plus the half-cycle difference of the sources makes the waves arrive in phase \quad 1\\Constructive interference: loudest \quad 1', '1+1')]))

# SQ16 難：量度聲速（圖）
f, l1, l2 = 1500, 4.62, 5.20
d = l2 - l1
lam = d / 2.5
vs = f * lam
assert near(lam, 0.232) and sf(vs) == '348'
Q.append(sq(3,
    r'一名學生用下圖的裝置量度聲速（不按比例）。兩個揚聲器 S$_1$ 和 S$_2$ 連接到同一個信號發生器，同相地發出頻率 1500 Hz 的聲音。O 點與兩個揚聲器等距。學生把咪高峰由 O 點沿收聽路線移動，在 R 點找到第 3 個聲音最弱的位置（O 點不計），並量得 S$_1$R 和 S$_2$R 的長度，如圖所示。',
    r'A student measures the speed of sound with the set-up shown (not to scale). Loudspeakers S$_1$ and S$_2$ are connected to the same signal generator and emit sound of frequency 1500 Hz in phase. O is equidistant from the loudspeakers. The student moves a microphone from O along the listening path and finds the 3rd soft position R (O not counted). The lengths S$_1$R and S$_2$R are measured as shown.',
    [P(1, 1, r'以 $\lambda$ 表示兩個揚聲器至 R 點的程差。', r'Express the path difference from the loudspeakers to R in terms of $\lambda$.',
       r'$2.5\lambda$ \quad 1', r'$2.5\lambda$ \quad 1', '1'),
     P(3, 4, r'求聲波的波長及聲速。', r'Find the wavelength of the sound and the speed of sound.',
       r'$2.5\lambda=5.20-4.62=0.58$ m \quad 1M\\$\lambda=%s$ m \quad 1A\\$v=f\lambda=1500\times%s=%s$ m s$^{-1}$ \quad 1A' % (sf(lam), sf(lam), sf(vs)),
       r'$2.5\lambda=5.20-4.62=0.58$ m \quad 1M\\$\lambda=%s$ m \quad 1A\\$v=f\lambda=1500\times%s=%s$ m s$^{-1}$ \quad 1A' % (sf(lam), sf(lam), sf(vs)), '1M+1A+1A'),
     P(1, 2, r'為甚麼用第 3 個最弱位置，比用第 1 個最弱位置所得的結果較準確？', r'Why does using the 3rd soft position give a more accurate result than using the 1st soft position?',
       r'程差較大，量度距離的誤差所佔的百分比較小。\quad 1', r'The path difference is larger, so the measurement error in the lengths is a smaller percentage of it. \quad 1', '1'),
     P(1, 2, r'實驗最好在空曠的地方進行。為甚麼？', r'The experiment is best done in an open space. Why?',
       r'避免聲音被牆壁等反射，影響最弱位置的判斷。\quad 1', r'To avoid sound reflected from walls etc., which would affect locating the soft positions. \quad 1', '1')],
    **figs(src2, 'spk', '4.62 m', '5.20 m', py=1.9, plab='R')))

# SQ17 難：把 S2 向後移
f = 680
lam = v / f
assert near(lam, 0.5)
Q.append(sq(3,
    r'下圖中，兩個揚聲器 S$_1$ 和 S$_2$ 連接到同一個信號發生器，同相地發出頻率 680 Hz 的聲音。O 點與兩個揚聲器等距，學生在 O 點聽到響亮的聲音。聲速為 340 m s$^{-1}$。學生留在 O 點，另一名同學把 S$_2$ 沿 S$_2$O 的方向慢慢向後移離 O 點。',
    r'In the figure, loudspeakers S$_1$ and S$_2$ are connected to the same signal generator and emit sound of frequency 680 Hz in phase. O is equidistant from the loudspeakers and a student hears a loud sound at O. The speed of sound is 340 m s$^{-1}$. The student stays at O while a classmate slowly moves S$_2$ backwards, away from O along the line S$_2$O.',
    [P(1, 2, r'求聲波的波長。', r'Find the wavelength of the sound.',
       r'$\lambda=\dfrac{340}{680}=0.50$ m \quad 1A', r'$\lambda=\dfrac{340}{680}=0.50$ m \quad 1A', '1A'),
     P(2, 3, r'S$_2$ 向後移了 0.25 m。學生在 O 點聽到的聲音會怎樣？解釋你的答案。', r'S$_2$ has moved back 0.25 m. What does the student hear at O? Explain your answer.',
       r'程差 $=0.25$ m $=\tfrac12\lambda$，兩波反相到達 O 點 \quad 1\\相消干涉，聲音變弱 \quad 1',
       r'Path difference $=0.25$ m $=\tfrac12\lambda$; the waves arrive at O in antiphase \quad 1\\Destructive interference: the sound becomes soft \quad 1', '1+1'),
     P(1, 2, r'S$_2$ 由原來位置最少要向後移多遠，學生才會再次聽到響亮的聲音？', r'What is the least distance S$_2$ must be moved back from its original position for the student to hear a loud sound again?',
       r'程差 $=\lambda=0.50$ m \quad 1A', r'Path difference $=\lambda=0.50$ m \quad 1A', '1A'),
     P(2, 3, r'不移動揚聲器，只改動接線，也可以得到 (b) 的結果。說明做法並加以解釋。', r'The result in (b) can also be obtained by changing only the wiring, without moving the loudspeakers. Describe how and explain.',
       r'把其中一個揚聲器的兩條接線對調 \quad 1\\兩揚聲器變成反相，O 點程差為零，兩波反相到達，相消 \quad 1',
       r'Interchange the two wires of one loudspeaker \quad 1\\The loudspeakers become antiphase; with zero path difference at O the waves arrive in antiphase: destructive \quad 1', '1+1')],
    **figs(src2, 'spk', None, None, plab=None, extra=r'\draw[thick,-{Stealth[length=2.2mm]}] (-0.6,-1.45) -- (-1.5,-1.45);')))

# SQ18 難：兩個面對面的發射器，連線上的最弱點
sep, lam = 7.5, 3.0
mins_in = [k for k in range(-5, 5) if abs((k + 0.5) * lam) < sep]
mins_anti = [k for k in range(-5, 6) if abs(k * lam) < sep]
assert len(mins_in) == 4 and len(mins_anti) == 5
Q.append(sq(3,
    r'下圖中，兩個微波發射器 S$_1$ 和 S$_2$ 面對面放置，相距 7.5 cm，發出波長 3.0 cm 的微波。接收器 R 在兩個發射器的連線上，與 S$_1$ 相距 $x$。',
    r'In the figure, two microwave transmitters S$_1$ and S$_2$ face each other 7.5 cm apart and emit microwaves of wavelength 3.0 cm. A receiver R is on the line joining the transmitters, at a distance $x$ from S$_1$.',
    [P(1, 2, r'以 $x$ 表示兩個發射器至 R 的程差。', r'Express the path difference from the transmitters to R in terms of $x$.',
       r'程差 $=|(7.5-x)-x|=|7.5-2x|$（cm）\quad 1', r'Path difference $=|(7.5-x)-x|=|7.5-2x|$ (cm) \quad 1', '1'),
     P(2, 3, r'若兩個發射器同相，在兩者之間的連線上共有多少個訊號最弱的位置？寫出計算。', r'If the transmitters are in phase, how many positions of minimum signal are there on the line between them? Show your working.',
       r'最弱：程差 $=(n+\tfrac12)\lambda=1.5$、$4.5$、$7.5$ cm……；程差必須小於 7.5 cm \quad 1M\\程差 1.5 cm 和 4.5 cm 各對應中點兩旁的兩個位置，共 4 個 \quad 1A',
       r'Minimum: path difference $=(n+\tfrac12)\lambda=1.5$, $4.5$, $7.5$ cm, ...; it must be less than 7.5 cm \quad 1M\\1.5 cm and 4.5 cm each occur at two positions, one on each side of the midpoint: 4 in total \quad 1A', '1M+1A'),
     P(2, 3, r'若兩個發射器改為反相，訊號最弱的位置有多少個？', r'If the transmitters are made antiphase, how many positions of minimum signal are there?',
       r'最弱：程差 $=n\lambda=0$、$3.0$、$6.0$ cm \quad 1M\\0 在中點（1 個），3.0 cm 和 6.0 cm 各 2 個，共 5 個 \quad 1A',
       r'Minimum: path difference $=n\lambda=0$, $3.0$, $6.0$ cm \quad 1M\\0 at the midpoint (1 position); 3.0 cm and 6.0 cm give 2 each: 5 in total \quad 1A', '1M+1A'),
     P(1, 2, r'解釋為何把兩個發射器由同相改為反相後，連線中點由最強變成最弱。', r'Explain why the midpoint of the line changes from a maximum to a minimum when the transmitters are changed from in phase to antiphase.',
       r'中點程差為零；波源反相時兩波反相到達，相消。\quad 1', r'The path difference at the midpoint is zero; with antiphase sources the waves arrive in antiphase and cancel. \quad 1', '1')],
    **figs(line_fig, '7.5 cm', '$x$')))

# ---------------- path S ----------------
f = 425; lam = v / f
assert near(lam, 0.8) and near(2.0 / lam, 2.5)
Q.append(s(1, 2, 3,
    r'兩個同相的揚聲器發出頻率 425 Hz 的聲音，聲速為 340 m s$^{-1}$。兩個揚聲器至 P 點的程差為 2.0 m。P 點的聲音較響還是較弱？',
    r'Two loudspeakers in phase emit sound of frequency 425 Hz; the speed of sound is 340 m s$^{-1}$. The path difference from the loudspeakers to P is 2.0 m. Is the sound at P loud or soft?',
    r'$\lambda=\dfrac{340}{425}=0.80$ m，程差 $=\dfrac{2.0}{0.80}\lambda=2.5\lambda$ \quad 1M\\相消干涉，較弱 \quad 1A',
    r'$\lambda=\dfrac{340}{425}=0.80$ m, path difference $=\dfrac{2.0}{0.80}\lambda=2.5\lambda$ \quad 1M\\Destructive: soft \quad 1A'))

Q.append(s(1, 2, 2,
    r'波長 580 nm 的黃光照射雙縫。求兩條狹縫至中央亮紋一旁第 3 條暗紋的程差。',
    r'Yellow light of wavelength 580 nm illuminates a double slit. Find the path difference from the two slits to the 3rd dark fringe on one side of the central fringe.',
    r'第 3 條暗紋：程差 $=2.5\lambda$ \quad 1M\\$=2.5\times580=1450$ nm \quad 1A',
    r'3rd dark fringe: path difference $=2.5\lambda$ \quad 1M\\$=2.5\times580=1450$ nm \quad 1A'))
assert near(2.5 * 580, 1450)

assert near(5.4 / 1.8, 3)
Q.append(s(1, 2, 2,
    r'水波槽中兩個同相的浸入器產生波長 1.8 cm 的水波。水面上 Y 點與兩個浸入器的程差為 5.4 cm。Y 點的水面幾乎靜止，還是以最大振幅振動？',
    r'Two dippers in phase produce water waves of wavelength 1.8 cm in a ripple tank. The path difference from the dippers to point Y is 5.4 cm. Is the water at Y almost still or vibrating with the largest amplitude?',
    r'程差 $=\dfrac{5.4}{1.8}\lambda=3\lambda$ \quad 1M\\相長干涉，以最大振幅振動 \quad 1A',
    r'Path difference $=\dfrac{5.4}{1.8}\lambda=3\lambda$ \quad 1M\\Constructive: vibrates with the largest amplitude \quad 1A'))

lam = 3e8 / 12e9
assert near(lam, 0.025)
Q.append(s(1, 3, 3,
    r'兩個同相的微波發射器發出頻率 12 GHz 的微波。求兩發射器至中垂線一旁第 2 個訊號最強位置（中垂線上的位置不計）的程差。（$c=3.0\times10^{8}$ m s$^{-1}$）',
    r'Two microwave transmitters in phase emit microwaves of frequency 12 GHz. Find the path difference from the transmitters to the 2nd maximum on one side of the perpendicular bisector (the position on the bisector not counted). ($c=3.0\times10^{8}$ m s$^{-1}$)',
    r'$\lambda=\dfrac{3.0\times10^{8}}{12\times10^{9}}=0.025$ m $=2.5$ cm \quad 1M\\第 2 個最強：程差 $=2\lambda$ \quad 1M\\$=5.0$ cm \quad 1A',
    r'$\lambda=\dfrac{3.0\times10^{8}}{12\times10^{9}}=0.025$ m $=2.5$ cm \quad 1M\\2nd maximum: path difference $=2\lambda$ \quad 1M\\$=5.0$ cm \quad 1A'))

Q.append(s(2, 2, 3,
    r'兩個揚聲器\textbf{反相}地發出波長 0.60 m 的聲音。由兩者的中垂線向一旁移動，求第 2 個聲音最響的位置與兩個揚聲器的程差。',
    r'Two loudspeakers emit sound of wavelength 0.60 m \textbf{in antiphase}. Moving from their perpendicular bisector towards one side, find the path difference at the 2nd position of loud sound.',
    r'反相：最響時程差 $=(n+\tfrac12)\lambda$，第 2 個為 $1.5\lambda$ \quad 1M\\$=1.5\times0.60=0.90$ m \quad 1A',
    r'Antiphase: loud when path difference $=(n+\tfrac12)\lambda$; the 2nd is $1.5\lambda$ \quad 1M\\$=1.5\times0.60=0.90$ m \quad 1A'))

lam = 2.70e-6 / 5
fq = 3e8 / lam
assert near(lam, 540e-9)
Q.append(s(2, 3, 4,
    r'在雙縫干涉實驗中，中央亮紋一旁第 5 條亮紋（中央亮紋不計）與兩條狹縫的程差為 2.70 $\upmu$m。求光的波長及頻率。（$c=3.0\times10^{8}$ m s$^{-1}$）',
    r'In a double-slit interference experiment, the path difference from the two slits to the 5th bright fringe on one side of the central fringe (central fringe not counted) is 2.70 $\upmu$m. Find the wavelength and the frequency of the light. ($c=3.0\times10^{8}$ m s$^{-1}$)',
    r'$5\lambda=2.70\times10^{-6}$ \quad 1M\\$\lambda=5.40\times10^{-7}$ m（540 nm）\quad 1A\\$f=\dfrac{3.0\times10^{8}}{5.40\times10^{-7}}=%s$ Hz \quad 1A' % sci(fq),
    r'$5\lambda=2.70\times10^{-6}$ \quad 1M\\$\lambda=5.40\times10^{-7}$ m (540 nm) \quad 1A\\$f=\dfrac{3.0\times10^{8}}{5.40\times10^{-7}}=%s$ Hz \quad 1A' % sci(fq)))

x2 = math.hypot(30, 40)
assert near(x2, 50) and near((x2 - 40) / 2.0, 5)
Q.append(s(2, 3, 4,
    r'兩個同相的微波發射器 S$_1$ 和 S$_2$ 相距 30 cm，發出波長 2.0 cm 的微波。接收器放在 S$_1$ 正前方 40 cm 的 P 點，S$_1$P 與 S$_1$S$_2$ 互相垂直。接收器在 P 點探測到最強還是最弱的訊號？',
    r'Two microwave transmitters S$_1$ and S$_2$ in phase are 30 cm apart and emit microwaves of wavelength 2.0 cm. A receiver is placed at P, 40 cm directly in front of S$_1$, with S$_1$P perpendicular to S$_1$S$_2$. Does the receiver at P detect a maximum or a minimum signal?',
    r'S$_2$P $=\sqrt{30^2+40^2}=50$ cm \quad 1M\\程差 $=50-40=10$ cm $=5\lambda$ \quad 1M\\最強 \quad 1A',
    r'S$_2$P $=\sqrt{30^2+40^2}=50$ cm \quad 1M\\Path difference $=50-40=10$ cm $=5\lambda$ \quad 1M\\Maximum \quad 1A'))

lam = 2 * 0.34
assert near(v / lam, 500)
Q.append(s(2, 2, 3,
    r'兩個同相的揚聲器發出單一頻率的聲音。由中垂線向一旁移動，第 1 個聲音最弱的位置與兩個揚聲器的程差為 0.34 m。聲速為 340 m s$^{-1}$。求聲音的頻率。',
    r'Two loudspeakers in phase emit sound of a single frequency. Moving from the perpendicular bisector towards one side, the path difference at the 1st soft position is 0.34 m. The speed of sound is 340 m s$^{-1}$. Find the frequency of the sound.',
    r'$\tfrac12\lambda=0.34$ m，$\lambda=0.68$ m \quad 1M\\$f=\dfrac{340}{0.68}=500$ Hz \quad 1A',
    r'$\tfrac12\lambda=0.34$ m, $\lambda=0.68$ m \quad 1M\\$f=\dfrac{340}{0.68}=500$ Hz \quad 1A'))

lam = 7.6 - 5.2
vw = 9.0 * lam / 100
assert near(lam, 2.4) and near(vw, 0.216)
Q.append(s(2, 3, 4,
    r'水波槽中兩個同相的浸入器以 9.0 Hz 的頻率振動。Q 點在中垂線一旁的第 1 條腹線上（中垂線不計），Q 點與兩個浸入器的距離分別為 7.6 cm 和 5.2 cm。求水波的速率。',
    r'In a ripple tank, two dippers in phase vibrate at 9.0 Hz. Point Q lies on the 1st antinodal line on one side of the perpendicular bisector (bisector not counted). Q is 7.6 cm and 5.2 cm from the two dippers. Find the speed of the water waves.',
    r'第 1 條腹線：程差 $=\lambda$ \quad 1M\\$\lambda=7.6-5.2=2.4$ cm \quad 1M\\$v=f\lambda=9.0\times0.024=%s$ m s$^{-1}$ \quad 1A' % sf(vw),
    r'1st antinodal line: path difference $=\lambda$ \quad 1M\\$\lambda=7.6-5.2=2.4$ cm \quad 1M\\$v=f\lambda=9.0\times0.024=%s$ m s$^{-1}$ \quad 1A' % sf(vw)))

assert near(450 / 300, 1.5)
Q.append(s(2, 2, 3,
    r'兩支天線\textbf{反相}地發出波長 300 m 的無線電波。汽車在 P 點時，兩支天線至 P 點的程差為 450 m。收音機在 P 點收到的訊號強還是弱？',
    r'Two aerials emit radio waves of wavelength 300 m \textbf{in antiphase}. When a car is at P, the path difference from the aerials to P is 450 m. Is the signal received at P strong or weak?',
    r'程差 $=\dfrac{450}{300}\lambda=1.5\lambda$ \quad 1M\\波源反相，程差 $(n+\tfrac12)\lambda$ 時相長，訊號強 \quad 1A',
    r'Path difference $=\dfrac{450}{300}\lambda=1.5\lambda$ \quad 1M\\With antiphase sources, $(n+\tfrac12)\lambda$ gives constructive interference: strong \quad 1A'))

d = 1.5
fs_ = [n * v / d for n in (1, 2)]
Q.append(s(3, 3, 4,
    r'兩個同相的揚聲器至 P 點的程差為 1.5 m，聲速為 340 m s$^{-1}$。求能令 P 點聲音最響的兩個最低頻率。',
    r'The path difference from two loudspeakers in phase to P is 1.5 m; the speed of sound is 340 m s$^{-1}$. Find the two lowest frequencies that give a loud sound at P.',
    r'最響：$1.5=n\lambda=n\dfrac{340}{f}$，$f=\dfrac{340n}{1.5}$ \quad 1M\\$n=1$：$f=%s$ Hz \quad 1A\\$n=2$：$f=%s$ Hz \quad 1A' % (sf(fs_[0]), sf(fs_[1])),
    r'Loud: $1.5=n\lambda=n\dfrac{340}{f}$, so $f=\dfrac{340n}{1.5}$ \quad 1M\\$n=1$: $f=%s$ Hz \quad 1A\\$n=2$: $f=%s$ Hz \quad 1A' % (sf(fs_[0]), sf(fs_[1]))))
assert sf(fs_[0]) == '227' and sf(fs_[1]) == '453'

lam = 4.5 / 1.5
assert near(lam, 3.0)
Q.append(s(3, 3, 4,
    r'水波槽中兩個同相的浸入器產生干涉圖樣。R 點在中垂線一旁的第 2 條節線上，R 點與兩個浸入器的程差為 4.5 cm。(i) 求水波的波長。(ii) 若令兩個浸入器\textbf{反相}振動（頻率不變），R 點會在節線還是腹線上？由中垂線起計是第幾條？',
    r'Two dippers in phase produce an interference pattern in a ripple tank. Point R lies on the 2nd nodal line on one side of the perpendicular bisector; its path difference from the dippers is 4.5 cm. (i) Find the wavelength. (ii) If the dippers vibrate \textbf{in antiphase} (same frequency), does R lie on a nodal or an antinodal line, and which one counting from the bisector?',
    r'(i) $1.5\lambda=4.5$ cm，$\lambda=3.0$ cm \quad 1A\\(ii) 反相時，程差 $(n+\tfrac12)\lambda$ 為相長，R 點在腹線上 \quad 1\\腹線的程差依次為 $0.5\lambda$、$1.5\lambda$……，R 點在第 2 條腹線上 \quad 1',
    r'(i) $1.5\lambda=4.5$ cm, $\lambda=3.0$ cm \quad 1A\\(ii) With antiphase sources, $(n+\tfrac12)\lambda$ is constructive: R lies on an antinodal line \quad 1\\Antinodal lines have $0.5\lambda$, $1.5\lambda$, ..., so R is on the 2nd antinodal line \quad 1'))

# =====================================================================
# 課題：單縫衍射（single）
# =====================================================================
CUR = 'single'

# E1 易：為何窗口不見衍射
Q.append(mc(1,
    r'陽光穿過課室的窗口，在地上形成邊緣清晰的光斑，看不到明顯的衍射。下列哪一項是主要原因？',
    r'Sunlight passes through a classroom window and forms a patch with sharp edges on the floor; no obvious diffraction is seen. Which of the following is the main reason?',
    ('光的波長比窗口的闊度小得多', 'The wavelength of light is much smaller than the width of the window'),
    [('陽光不是單色光', 'Sunlight is not monochromatic'),
     ('光只會反射，不會衍射', 'Light can only be reflected, not diffracted'),
     ('陽光的強度太大', 'Sunlight is too intense')], 'D',
    r'開口闊度與波長相若時，衍射才明顯。可見光波長約 $10^{-7}$ m，窗口闊約 1 m，大得多，所以衍射極不明顯。光是波，會衍射，所以 B 錯；衍射是否明顯與光是否單色或強度無關。',
    r'Diffraction is obvious only when the gap width is comparable with the wavelength. Visible light has a wavelength of about $10^{-7}$ m, while a window is about 1 m wide, so diffraction is negligible. Light is a wave and does diffract, so B is wrong; whether diffraction is obvious does not depend on monochromaticity or intensity.'))

# E2 易：微波通過哪個闊度的開口散開最多
Q.append(mc(1,
    r'波長 3 cm 的微波通過金屬板上的開口。開口闊度是下列哪一個數值時，微波通過後散開得最廣？',
    r'Microwaves of wavelength 3 cm pass through a gap in a metal plate. For which gap width do the microwaves spread out the most after passing through?',
    '2 cm', ['5 cm', '10 cm', '20 cm'], 'A',
    r'開口越窄（越接近或小於波長），衍射越明顯，波散開得越廣。四個開口中 2 cm 最窄，所以散開最廣。',
    r'The narrower the gap (closer to or smaller than the wavelength), the more obvious the diffraction and the more the waves spread. 2 cm is the narrowest of the four, so the spreading is greatest.'))

# E3 易：圖樣的對稱、顏色及縫寬條件
Q.append(mc(1,
    r'一束紅色激光通過一條狹窄的單縫，在屏幕上形成衍射圖樣。下列哪些敘述正確？\\(1) 圖樣以中央亮紋的中心為準，左右對稱。\\(2) 屏幕上的亮紋都是紅色的。\\(3) 若把單縫加闊至數厘米，衍射圖樣會更明顯。',
    r'A beam of red laser light passes through a narrow single slit and forms a diffraction pattern on a screen. Which of the following statements are correct?\\(1) The pattern is symmetrical about the centre of the central bright fringe.\\(2) All the bright fringes on the screen are red.\\(3) If the slit is widened to several centimetres, the diffraction pattern becomes more obvious.',
    st('12'), [st('1'), st('13'), st('123')], 'B',
    r'(1) 對：光在單縫兩旁散開的情況相同，圖樣左右對稱。(2) 對：衍射不改變光的頻率，所以亮紋仍是激光的紅色。(3) 錯：縫寬遠大於光的波長時，衍射極不明顯，屏幕上只見一條與縫差不多闊的光帶。',
    r'(1) Correct: light spreads out in the same way on both sides of the slit, so the pattern is symmetrical. (2) Correct: diffraction does not change the frequency of light, so the bright fringes are still the red of the laser. (3) Wrong: when the slit is much wider than the wavelength, diffraction is hardly noticeable and only a bright band about as wide as the slit is seen.'))

# E4 易：縫加闊
Q.append(mc(1,
    r'激光通過一條單縫，在屏幕上形成衍射圖樣。若把單縫加闊（其他不變），中央亮紋會怎樣？',
    r'Laser light passes through a single slit and forms a diffraction pattern on a screen. If the slit is made wider (all else unchanged), what happens to the central fringe?',
    ('變窄，亦變亮', 'It becomes narrower and brighter'),
    [('變闊，亦變亮', 'It becomes wider and brighter'),
     ('變闊，但變暗', 'It becomes wider but dimmer'),
     ('變窄，但變暗', 'It becomes narrower but dimmer')], 'C',
    r'縫加闊，衍射較不明顯，光散開較少，中央亮紋變窄；同時較多光通過單縫，而且集中在較窄的範圍，所以中央亮紋變亮。',
    r'A wider slit makes diffraction less obvious, so the light spreads less and the central fringe becomes narrower. More light also passes through and is concentrated in a narrower region, so it becomes brighter.'))

# E5 易：哪項不影響中央亮紋闊度
Q.append(mc(1,
    r'激光通過一條單縫射到屏幕上。下列哪一項改變\textbf{不會}影響屏幕上中央亮紋的闊度？',
    r'Laser light passes through a single slit onto a screen. Which of the following changes would \textbf{not} affect the width of the central fringe on the screen?',
    ('改用功率較大、但波長相同的激光', 'Using a laser of higher power but the same wavelength'),
    [('改用闊度不同的單縫', 'Using a slit of a different width'),
     ('改用波長不同的激光', 'Using a laser of a different wavelength'),
     ('改變單縫與屏幕的距離', 'Changing the distance between the slit and the screen')], 'D',
    r'中央亮紋的闊度由波長、縫寬及屏幕距離決定。激光功率較大只令圖樣較亮，散開的程度不變。',
    r'The width of the central fringe depends on the wavelength, the slit width and the screen distance. A more powerful laser only makes the pattern brighter; the amount of spreading is unchanged.'))

# E6 易：水波通過開口
Q.append(mc(1,
    r'水波槽中的直線水波通過兩塊障礙物之間的開口。若把開口收窄，下列哪些敘述正確？\\(1) 通過開口後的水波波長不變。\\(2) 水波通過開口後散開得更廣。\\(3) 通過開口後的水波頻率減少。',
    r'Straight water waves in a ripple tank pass through a gap between two barriers. If the gap is made narrower, which of the following statements are correct?\\(1) The wavelength of the waves after the gap is unchanged.\\(2) The waves spread out more after passing through the gap.\\(3) The frequency of the waves after the gap decreases.',
    st('12'), [st('2'), st('13'), st('123')], 'A',
    r'衍射不改變波的頻率、波速和波長，所以 (1) 對、(3) 錯。開口越窄，衍射越明顯，水波散開越廣，(2) 對。光通過單縫的情況相同：縫越窄，光散開越廣。',
    r'Diffraction does not change the frequency, speed or wavelength, so (1) is correct and (3) is wrong. A narrower gap gives more obvious diffraction and more spreading, so (2) is correct. Light through a single slit behaves the same way: the narrower the slit, the more the light spreads.'))

# M1 中：兩條不同闊度的單縫（定性）
Q.append(mc(2,
    r'用同一束激光先後照射闊 0.10 mm 的單縫 X 和闊 0.16 mm 的單縫 Y，屏幕位置不變。下列有關兩個衍射圖樣的中央亮紋的敘述，哪一項正確？',
    r'The same laser beam illuminates single slit X of width 0.10 mm and then single slit Y of width 0.16 mm, with the screen fixed. Which of the following about the central fringes of the two diffraction patterns is correct?',
    ('X 的中央亮紋較闊；Y 的中央亮紋較亮', 'The central fringe of X is wider; that of Y is brighter'),
    [('X 的中央亮紋較闊，亦較亮', 'The central fringe of X is wider and also brighter'),
     ('兩者的中央亮紋一樣闊', 'The two central fringes are equally wide'),
     ('Y 的中央亮紋較闊，亦較亮', 'The central fringe of Y is wider and also brighter')], 'B',
    r'縫越窄，衍射越明顯，光散開越廣，所以較窄的 X 的中央亮紋較闊。較闊的 Y 讓較多光通過，而且光集中在較窄的範圍，所以 Y 的中央亮紋較亮。A：較窄的縫通過的光較少，又散開到較闊的範圍，不會較亮；C：以為縫寬不影響闊度；D：把縫寬的影響弄反。',
    r'The narrower the slit, the more obvious the diffraction and the more the light spreads, so the narrower slit X gives the wider central fringe. The wider slit Y lets more light through and concentrates it in a narrower region, so its central fringe is brighter. A: a narrower slit lets less light through and spreads it more, so it is not brighter; C assumes the slit width has no effect; D gets the effect of slit width the wrong way round.'))

# M2 中：改用紫光（定性）
Q.append(mc(2,
    r'紅色激光通過一條單縫，在屏幕上形成衍射圖樣。改用紫色激光（單縫及屏幕位置不變），中央亮紋會怎樣？',
    r'Red laser light passes through a single slit and forms a diffraction pattern on a screen. A violet laser is used instead (same slit and screen position). What happens to the central fringe?',
    ('變窄，因為紫光的波長較短，衍射較不明顯', 'It becomes narrower, because violet light has a shorter wavelength and diffracts less'),
    [('變闊，因為紫光的頻率較高', 'It becomes wider, because violet light has a higher frequency'),
     ('不變，因為單縫的闊度不變', 'It is unchanged, because the slit width is unchanged'),
     ('變窄，因為紫光在空氣中的速率較慢', 'It becomes narrower, because violet light travels more slowly in air')], 'C',
    r'波長越長，衍射越明顯。紫光的波長比紅光短，經過同一條單縫時衍射較不明顯，所以中央亮紋變窄。A：頻率較高即波長較短，衍射反而較不明顯；B：衍射程度亦取決於波長；D：各種顏色的光在空氣中的速率相同。',
    r'The longer the wavelength, the more obvious the diffraction. Violet light has a shorter wavelength than red light, so it diffracts less through the same slit and the central fringe becomes narrower. A: a higher frequency means a shorter wavelength, which diffracts less; B: the amount of diffraction also depends on the wavelength; D: all colours of light travel at the same speed in air.'))

# M3 中：哪一組改動必定令中央亮紋變闊（定性）
Q.append(mc(2,
    r'激光通過一條單縫射到屏幕上。下列哪一組改動\textbf{必定}會令屏幕上的中央亮紋變闊？',
    r'Laser light passes through a single slit onto a screen. Which of the following pairs of changes would \textbf{certainly} make the central fringe on the screen wider?',
    ('把單縫收窄，並把屏幕移離單縫', 'Narrowing the slit and moving the screen farther from the slit'),
    [('把單縫加闊，並把屏幕移離單縫', 'Widening the slit and moving the screen farther from the slit'),
     ('把單縫加闊，並由藍色激光改用紅色激光', 'Widening the slit and changing from a blue laser to a red laser'),
     ('把單縫收窄，並把屏幕移近單縫', 'Narrowing the slit and moving the screen closer to the slit')], 'D',
    r'縫較窄令衍射較明顯，光散開較廣；屏幕較遠時，散開的光在屏幕上覆蓋較闊的範圍。D 的兩項改動都令中央亮紋變闊。A、B：縫加闊令中央亮紋變窄，與另一項改動的效果相反，不能確定結果；C：縫收窄令它變闊，屏幕移近令它變窄，亦不能確定。',
    r'A narrower slit gives more obvious diffraction, so the light spreads more; with the screen farther away the spreading light covers a wider region on the screen. Both changes in D widen the central fringe. A and B: widening the slit narrows the central fringe, opposing the other change, so the result is uncertain; C: narrowing the slit widens it but moving the screen closer narrows it, so the result is also uncertain.'))

# M4 中：兩幅強度圖 X → Y
fz = {'fig_zh': two_panels('zh', 0.95, 0.55), 'fig_en': two_panels('en', 0.95, 0.55)}
Q.append(mc(2,
    r'單色光通過一條單縫，屏幕上光的強度隨位置的變化如圖 X 所示。只作出一項改動後，圖樣變成圖 Y（兩圖用相同標度）。下列哪些改動有可能做到這個效果？\\(1) 改用較闊的單縫\\(2) 改用波長較短的單色光\\(3) 把屏幕移近單縫',
    r'Monochromatic light passes through a single slit; the variation of intensity with position on the screen is shown in graph X. After one change is made, the pattern becomes graph Y (both drawn to the same scale). Which of the following changes could produce this effect?\\(1) using a wider slit\\(2) using monochromatic light of a shorter wavelength\\(3) moving the screen closer to the slit',
    st('123'), [st('1'), st('12'), st('13')], 'A',
    r'圖 Y 的中央亮紋較窄，即光散開較少。縫較闊或波長較短都令衍射較不明顯；屏幕移近單縫時光在較短距離內散開，屏上的圖樣亦較窄。三項都有可能。',
    r'The central fringe in Y is narrower, i.e. the light spreads less on the screen. A wider slit or a shorter wavelength makes diffraction less obvious; moving the screen closer means the spreading light covers a smaller width on the screen. All three are possible.',
    **fz))

# M5 中：雙縫與單縫圖樣比較
Q.append(mc(2,
    r'用同一束單色激光分別照射一對雙縫和一條單縫。下列有關兩個圖樣的敘述，哪些正確？\\(1) 兩個圖樣的形成都涉及光的衍射。\\(2) 雙縫圖樣中，中央部分的亮紋大致等距。\\(3) 兩個圖樣的中央亮紋都比其他亮紋闊得多。',
    r'The same monochromatic laser beam illuminates a double slit and a single slit in turn. Which of the following statements about the two patterns are correct?\\(1) The formation of both patterns involves diffraction of light.\\(2) In the double-slit pattern, the bright fringes near the centre are roughly equally spaced.\\(3) In both patterns the central fringe is much wider than the other fringes.',
    st('12'), [st('2'), st('13'), st('123')], 'B',
    r'(1) 雙縫實驗中光要先在每條縫衍射散開，兩束光才會重疊而干涉；單縫圖樣由衍射形成。(2) 雙縫條紋間距 $\Delta y=\dfrac{\lambda D}{a}$ 是定值，條紋等距。(3) 錯：只有單縫圖樣的中央亮紋特別闊（約兩倍），雙縫圖樣中央部分的亮紋大致等闊。',
    r'(1) In the double-slit experiment the light must diffract at each slit so that the two beams overlap and interfere; the single-slit pattern is formed by diffraction. (2) The double-slit fringe separation $\Delta y=\dfrac{\lambda D}{a}$ is constant, so the fringes are equally spaced. (3) Wrong: only the single-slit central fringe is especially wide (about twice); the double-slit fringes near the centre have about the same width.'))

# M6 中：圖樣正面圖，改用較窄的單縫（定性）
fz = {'fig_zh': PIC + sstrip('zh', 0.75) + r'\node[below,font=\footnotesize] at (0,-0.05) {屏幕上的單縫衍射圖樣（正面看）};' + END,
      'fig_en': PIC + sstrip('en', 0.75) + r'\node[below,font=\footnotesize] at (0,-0.05) {single-slit diffraction pattern on the screen (front view)};' + END}
Q.append(mc(2,
    r'下圖顯示紅色激光通過一條單縫後在屏幕上形成的衍射圖樣。若改用較窄的單縫（其他不變），下列哪一項最能描述新的圖樣？',
    r'The figure shows the diffraction pattern formed on a screen by red laser light passing through a single slit. If a narrower slit is used (all else unchanged), which of the following best describes the new pattern?',
    ('所有條紋都變闊，中央亮紋仍然是最闊和最亮的', 'All the fringes become wider; the central fringe is still the widest and brightest'),
    [('所有條紋都變窄，中央亮紋仍然是最闊的', 'All the fringes become narrower; the central fringe is still the widest'),
     ('只有中央亮紋變闊，旁邊亮紋的闊度不變', 'Only the central fringe becomes wider; the side fringes keep the same width'),
     ('中央亮紋變闊，並且變得比旁邊亮紋暗', 'The central fringe becomes wider and becomes dimmer than the side fringes')], 'C',
    r'縫較窄，衍射較明顯，整個圖樣向兩旁散開，所有條紋都變闊；圖樣的特徵不變，中央亮紋仍然最闊（約為旁邊亮紋的兩倍）亦最亮。A：把縫寬的影響弄反；B：整個圖樣一起散開，不只中央亮紋；D：雖然整體變暗，中央亮紋仍比旁邊亮紋亮。',
    r'A narrower slit gives more obvious diffraction, so the whole pattern spreads out and all the fringes become wider. The features of the pattern are unchanged: the central fringe is still the widest (about twice the side fringes) and the brightest. A gets the effect of slit width the wrong way round; B: the whole pattern spreads, not only the central fringe; D: although the pattern is dimmer overall, the central fringe is still brighter than the side fringes.',
    **fz))

# M7 中：單縫轉為水平
Q.append(mc(2,
    r'激光通過一條豎直的單縫，衍射圖樣在屏幕上沿水平方向散開。若把單縫轉 $90^\circ$ 變成水平，屏幕上的圖樣會怎樣？',
    r'Laser light passes through a vertical single slit and the diffraction pattern spreads out horizontally on the screen. If the slit is turned through $90^\circ$ so that it is horizontal, what happens to the pattern on the screen?',
    ('圖樣改為沿豎直方向散開', 'The pattern now spreads out vertically'),
    [('圖樣仍然沿水平方向散開', 'The pattern still spreads out horizontally'),
     ('圖樣向所有方向散開，形成圓形', 'The pattern spreads out in all directions, forming a circle'),
     ('衍射圖樣消失', 'The diffraction pattern disappears')], 'D',
    r'光在單縫較窄的方向衍射得最明顯。單縫豎直時，窄的方向是水平，所以圖樣水平散開；轉成水平後，窄的方向變成豎直，圖樣沿豎直方向散開。',
    r'Light diffracts most in the direction in which the slit is narrow. A vertical slit is narrow horizontally, so the pattern spreads horizontally; when the slit is horizontal it is narrow vertically, so the pattern spreads vertically.'))

# M8 中：浸入水中（定性）
Q.append(mc(2,
    r'單縫衍射實驗在空氣中進行，屏幕上出現衍射圖樣。把整套裝置浸入水中（其他不變），中央亮紋會怎樣？為甚麼？',
    r'A single-slit diffraction experiment is carried out in air and a diffraction pattern appears on the screen. The whole set-up is immersed in water (all else unchanged). What happens to the central fringe, and why?',
    ('變窄，因為光在水中的波長較短', 'It becomes narrower, because the wavelength of light in water is shorter'),
    [('變窄，因為光在水中的頻率較低', 'It becomes narrower, because the frequency of light in water is lower'),
     ('不變，因為光的頻率不變', 'It is unchanged, because the frequency of light is unchanged'),
     ('變闊，因為光在水中的速率較慢', 'It becomes wider, because light travels more slowly in water')], 'A',
    r'光進入水中時頻率不變，速率變慢，所以波長變短（$\lambda_w=\dfrac{\lambda}{n}$）。波長較短，衍射較不明顯，中央亮紋變窄。B：頻率不變；C：衍射取決於波長，不是頻率；D：速率較慢令波長變短，衍射反而較不明顯。',
    r'When light enters water its frequency is unchanged and its speed decreases, so its wavelength becomes shorter ($\lambda_w=\dfrac{\lambda}{n}$). A shorter wavelength diffracts less, so the central fringe becomes narrower. B: the frequency is unchanged; C: diffraction depends on the wavelength, not the frequency; D: the lower speed shortens the wavelength, so diffraction is less obvious.'))

# M9 中：W 對 a 的線圖（定性趨勢）
fz = {'fig_zh': four_graphs('zh'), 'fig_en': four_graphs('en')}
Q.append(mc(2,
    r'用同一束激光照射不同闊度 $a$ 的單縫，屏幕位置不變，量度中央亮紋的闊度 $W$。下列哪一幅線圖最能顯示 $W$ 隨 $a$ 的變化？',
    r'The same laser illuminates single slits of different widths $a$, with the screen fixed, and the width $W$ of the central fringe is measured. Which graph best shows how $W$ varies with $a$?',
    'C', ['A', 'B', 'D'], 'C',
    r'縫越闊，衍射越不明顯，中央亮紋越窄，所以 $W$ 隨 $a$ 增大而減小，只有 C 符合。A 和 B 表示 $W$ 隨 $a$ 增大而增大（把縫寬的影響弄反）；D 表示 $W$ 與 $a$ 無關。',
    r'The wider the slit, the less obvious the diffraction and the narrower the central fringe, so $W$ decreases as $a$ increases; only C shows this. A and B show $W$ increasing with $a$ (the effect of slit width the wrong way round); D shows $W$ independent of $a$.',
    **fz))

# M10 中：三條縫由闊至窄排列（定性）
Q.append(mc(2,
    r'同一束激光先後通過闊 0.04 mm 的單縫 X、闊 0.08 mm 的單縫 Y 和闊 0.12 mm 的單縫 Z，屏幕位置不變。把三個圖樣的中央亮紋按闊度由最闊至最窄排列。',
    r'The same laser beam passes in turn through single slit X of width 0.04 mm, single slit Y of width 0.08 mm and single slit Z of width 0.12 mm, with the screen fixed. Arrange the central fringes of the three patterns in order of width, from widest to narrowest.',
    ('X、Y、Z', 'X, Y, Z'),
    [('Z、Y、X', 'Z, Y, X'), ('Y、X、Z', 'Y, X, Z'), ('三者一樣闊', 'All three are equally wide')], 'B',
    r'縫越窄，衍射越明顯，中央亮紋越闊。X 最窄，Z 最闊，所以由最闊至最窄是 X、Y、Z。A：把縫寬的影響弄反；D：以為縫寬不影響闊度。',
    r'The narrower the slit, the more obvious the diffraction and the wider the central fringe. X is the narrowest and Z the widest, so from widest to narrowest the order is X, Y, Z. A gets the effect the wrong way round; D assumes the slit width has no effect.'))

# H1 難：白光通過單縫，中央亮紋邊緣的顏色（定性）
Q.append(mc(3,
    r'一束白光通過一條單縫射到屏幕上。中央亮紋的中間部分是白色的，但邊緣帶有顏色。中央亮紋最外的邊緣是甚麼顏色？為甚麼？',
    r'A beam of white light passes through a single slit onto a screen. The middle of the central bright region is white, but its edges are coloured. What is the colour at the outermost edges of the central bright region, and why?',
    ('紅色，因為紅光的波長最長，衍射最明顯', 'Red, because red light has the longest wavelength and diffracts the most'),
    [('紫色，因為紫光的波長最短，衍射最明顯', 'Violet, because violet light has the shortest wavelength and diffracts the most'),
     ('紫色，因為紫光的頻率最高，散開最廣', 'Violet, because violet light has the highest frequency and spreads the most'),
     ('白色，因為各種顏色的光衍射的程度相同', 'White, because all colours diffract by the same amount')], 'D',
    r'白光由不同波長的光組成。波長越長，衍射越明顯，該顏色的中央亮紋越闊。紅光波長最長，它的中央亮紋最闊，所以中央亮紋最外的邊緣只有紅光到達，呈紅色；中間各種顏色重疊，呈白色。A：波長較短的衍射較不明顯；B：頻率最高即波長最短，散開最少；C：不同波長的衍射程度不同，所以邊緣才帶有顏色。',
    r'White light consists of different wavelengths. The longer the wavelength, the more obvious the diffraction and the wider that colour’s central fringe. Red light has the longest wavelength and the widest central fringe, so only red light reaches the outermost edges, which appear red; in the middle all colours overlap to give white. A: shorter wavelengths diffract less; B: the highest frequency means the shortest wavelength, which spreads the least; C: different wavelengths diffract by different amounts, which is why the edges are coloured.'))

# H2 難：紅光闊縫與藍光窄縫（定性）
Q.append(mc(3,
    r'實驗一：紅光通過一條較闊的單縫。實驗二：藍光通過一條較窄的單縫。兩個實驗的屏幕與單縫距離相同。比較兩個實驗屏幕上中央亮紋的闊度，下列哪一項正確？',
    r'Experiment 1: red light passes through a wider single slit. Experiment 2: blue light passes through a narrower single slit. The slit-to-screen distance is the same in both. Which of the following correctly compares the widths of the central fringes?',
    ('單憑這些資料，不能確定哪一個中央亮紋較闊', 'From this information alone, it cannot be decided which central fringe is wider'),
    [('紅光的中央亮紋較闊，因為紅光波長較長', 'The red central fringe is wider, because red light has a longer wavelength'),
     ('藍光的中央亮紋較闊，因為藍光的縫較窄', 'The blue central fringe is wider, because its slit is narrower'),
     ('兩者的中央亮紋必定一樣闊', 'The two central fringes must be equally wide')], 'A',
    r'波長較長令衍射較明顯，縫較窄亦令衍射較明顯。紅光波長較長但縫較闊；藍光波長較短但縫較窄，兩個因素的影響方向相反，單憑「較闊」「較窄」不能判斷哪一個中央亮紋較闊。B、C 只考慮了其中一個因素；D：沒有理由斷定兩者必定一樣闊。',
    r'A longer wavelength gives more obvious diffraction, and so does a narrower slit. Red light has the longer wavelength but the wider slit; blue light has the shorter wavelength but the narrower slit. The two factors act in opposite directions, so "wider" and "narrower" alone cannot decide which central fringe is wider. B and C consider only one factor; D: there is no reason why they must be equally wide.'))

# H3 難：屏幕移遠，令闊度不變（定性）
Q.append(mc(3,
    r'激光通過一條單縫射到屏幕上。把屏幕移離單縫。要令屏幕上的中央亮紋回復原來的闊度，可作出下列哪一項改動？',
    r'Laser light passes through a single slit onto a screen. The screen is moved farther from the slit. Which of the following changes could make the central fringe on the screen return to its original width?',
    ('改用較闊的單縫', 'Using a wider slit'),
    [('改用較窄的單縫', 'Using a narrower slit'),
     ('用同一條單縫，但改用波長較長的激光', 'Using the same slit but a laser of longer wavelength'),
     ('用同一條單縫，但改用功率較大的激光', 'Using the same slit but a laser of higher power')], 'B',
    r'屏幕移遠，散開的光在屏幕上覆蓋較闊的範圍，中央亮紋變闊。要令它變回較窄，須減少衍射：改用較闊的單縫（或波長較短的光）。A、C：縫較窄或波長較長都令衍射更明顯，中央亮紋更闊；D：功率只影響亮度，不影響闊度。',
    r'Moving the screen away makes the spreading light cover a wider region, so the central fringe becomes wider. To make it narrower again, diffraction must be reduced: use a wider slit (or light of shorter wavelength). A and C: a narrower slit or a longer wavelength gives more diffraction and a wider central fringe; D: the power affects only the brightness, not the width.'))

# H4 難：判斷題
Q.append(mc(3,
    r'激光通過一條闊度可調的單縫射到屏幕上。下列哪些敘述正確？\\(1) 把單縫收窄，中央亮紋會變暗。\\(2) 把單縫加闊，中央亮紋會變闊，因為有更多光通過。\\(3) 當縫寬比光的波長大得多時，屏幕上只見一條與單縫差不多闊的光帶，看不到明顯的衍射圖樣。',
    r'Laser light passes through an adjustable single slit onto a screen. Which of the following statements are correct?\\(1) Narrowing the slit makes the central fringe dimmer.\\(2) Widening the slit makes the central fringe wider, because more light passes through.\\(3) When the slit width is much larger than the wavelength, only a band of light about as wide as the slit is seen, with no obvious diffraction pattern.',
    st('13'), [st('1'), st('12'), st('123')], 'C',
    r'(1) 縫較窄，通過的光較少，又散開到較闊的範圍，所以變暗。(2) 錯：縫加闊令衍射較不明顯，中央亮紋變窄；通過的光多只令它變亮，不會令它變闊。(3) 縫寬遠大於波長時衍射極不明顯，光差不多沿直線前進。',
    r'(1) A narrower slit lets less light through and spreads it over a wider region, so it is dimmer. (2) Wrong: widening the slit makes diffraction less obvious, so the central fringe becomes narrower; more light makes it brighter, not wider. (3) When the slit is much wider than the wavelength, diffraction is negligible and the light travels almost in straight lines.'))

# ---------------- single SQ ----------------
# E1 易：微波通過開口（圖）
Q.append(sq(1,
    r'下圖是一個微波衍射實驗的俯視圖（不按比例）。發射器 T 發出波長 2.8 cm 的微波，射向兩塊金屬板之間闊 3.0 cm 的開口。接收器 R 沿以開口為圓心的弧線移動。',
    r'The figure shows the top view of a microwave diffraction experiment (not to scale). Transmitter T emits microwaves of wavelength 2.8 cm towards a gap 3.0 cm wide between two metal plates. Receiver R moves along an arc centred on the gap.',
    [P(1, 2, r'接收器由正對開口的位置沿弧線移向一旁，訊號強度會怎樣改變？', r'As the receiver moves along the arc from the position directly opposite the gap towards one side, how does the signal strength change?',
       r'在正對開口處最強，移向一旁時逐漸減弱（但在很大的角度範圍內仍收到訊號）。\quad 1',
       r'It is strongest directly opposite the gap and decreases gradually towards the side (but a signal is still received over a wide range of angles). \quad 1', '1'),
     P(1, 1, r'若把開口收窄至 2.0 cm，接收器能收到訊號的範圍會變大還是變小？', r'If the gap is narrowed to 2.0 cm, does the range over which the receiver picks up a signal become larger or smaller?',
       r'變大 \quad 1', r'Larger \quad 1', '1'),
     P(1, 1, r'微波通過開口後，波長會怎樣？', r'What happens to the wavelength of the microwaves after passing through the gap?',
       r'不變 \quad 1', r'It is unchanged. \quad 1', '1'),
     P(2, 3, r'以可見光照射同一個 3.0 cm 的開口，卻看不到明顯的散開。解釋原因。', r'Visible light shone on the same 3.0 cm gap shows no obvious spreading. Explain why.',
       r'可見光的波長（約 $10^{-7}$ m）比 3.0 cm 小得多。\quad 1\\開口闊度遠大於波長時，衍射極不明顯。\quad 1',
       r'The wavelength of visible light (about $10^{-7}$ m) is much smaller than 3.0 cm. \quad 1\\When the gap is much wider than the wavelength, diffraction is negligible. \quad 1', '1+1')],
    **figs(mw_gap, '3.0 cm')))

# E2 易：強度圖（圖）
Q.append(sq(1,
    r'紅色激光通過一條單縫，下圖顯示屏幕上光的強度隨位置的變化。',
    r'Red laser light passes through a single slit. The graph shows how the intensity of light on the screen varies with position.',
    [P(2, 2, r'描述中央亮紋的闊度及亮度與其他亮紋比較有何不同。', r'Describe how the width and brightness of the central fringe compare with those of the other bright fringes.',
       r'中央亮紋最闊（約為其他亮紋的兩倍）\quad 1\\中央亮紋最亮 \quad 1',
       r'The central fringe is the widest (about twice as wide as the others) \quad 1\\The central fringe is the brightest \quad 1', '1+1'),
     P(2, 3, r'寫出這個圖樣與雙縫干涉圖樣的兩個分別。', r'State two differences between this pattern and a double-slit interference pattern.',
       r'雙縫圖樣中央部分的亮紋大致等闊；單縫的中央亮紋特別闊。\quad 1\\雙縫圖樣中央部分的亮紋亮度相近；單縫圖樣旁邊的亮紋暗得多。\quad 1',
       r'Double-slit fringes near the centre are about equally wide; the single-slit central fringe is especially wide. \quad 1\\Double-slit fringes near the centre are of similar brightness; the single-slit side fringes are much dimmer. \quad 1', '1+1'),
     P(1, 1, r'這個實驗顯示光具有甚麼性質？', r'What property of light does this experiment show?',
       r'光是波（會發生衍射）。\quad 1', r'Light is a wave (it diffracts). \quad 1', '1')],
    **figs(one_panel, 0.8)))

# E3 易：手指縫看街燈（無圖）
Q.append(sq(1,
    r'一名學生在晚上把兩隻手指靠攏，留下一條很窄的縫，透過指縫看遠處的街燈。',
    r'At night, a student puts two fingers close together, leaving a very narrow gap, and looks at a distant street lamp through the gap.',
    [P(1, 2, r'學生會看到甚麼？', r'What would the student see?',
       r'燈光沿與指縫垂直的方向散開，並出現明暗相間的條紋。\quad 1',
       r'The light spreads out in the direction perpendicular to the gap, with alternate bright and dark bands. \quad 1', '1'),
     P(1, 1, r'若把手指再靠近一些，看到的圖樣會怎樣改變？', r'How does the pattern change if the fingers are moved closer together?',
       r'散開得更廣（中央亮紋變闊）。\quad 1', r'It spreads out more (the central band becomes wider). \quad 1', '1'),
     P(2, 2, r'學生先後透過紅色和藍色濾光片看同一盞燈。哪一種顏色的圖樣散開得較廣？解釋你的答案。', r'The student looks at the lamp through a red filter and then a blue filter. With which colour does the pattern spread out more? Explain your answer.',
       r'紅色 \quad 1\\紅光的波長較長，衍射較明顯。\quad 1', r'Red \quad 1\\Red light has a longer wavelength, so it diffracts more. \quad 1', '1+1')]))

# E4 易：數據表（圖）
aa = [0.05, 0.10, 0.15, 0.20]
k = 1.30
ww = [k / x for x in aa]
assert [sf(x, 2) for x in ww] == ['26', '13', '8.7', '6.5']
tb = lambda L: table(L, [({'zh': '縫寬 $a$ / mm', 'en': 'slit width $a$ / mm'}, ['%.2f' % x for x in aa]),
                         ({'zh': '中央亮紋闊度 $W$ / mm', 'en': 'width of central fringe $W$ / mm'}, [sf(x, 2) for x in ww])], hw=4.8, cw=1.4)
Q.append(sq(1,
    r'一名學生用紅色激光照射不同闊度的單縫，屏幕位置不變，量度中央亮紋的闊度。結果如下表。',
    r'A student shines a red laser on single slits of different widths, with the screen fixed, and measures the width of the central fringe. The results are shown in the table.',
    [P(1, 2, r'描述 $W$ 隨 $a$ 改變的趨勢。', r'Describe how $W$ varies with $a$.',
       r'$a$ 增大時 $W$ 減小。\quad 1', r'$W$ decreases as $a$ increases. \quad 1', '1'),
     P(2, 3, r'若改用闊 0.25 mm 的單縫，$W$ 會大於還是小於 6.5 mm？用衍射解釋你的答案。', r'If a slit 0.25 mm wide is used, would $W$ be greater or less than 6.5 mm? Explain your answer in terms of diffraction.',
       r'小於 6.5 mm \quad 1\\縫較闊，衍射較不明顯，光散開較少。\quad 1', r'Less than 6.5 mm \quad 1\\The slit is wider, so diffraction is less obvious and the light spreads less. \quad 1', '1+1'),
     P(1, 1, r'若把屏幕移離單縫，用 0.10 mm 的單縫時，$W$ 會大於、等於還是小於 13 mm？', r'If the screen is moved farther from the slit, would $W$ with the 0.10 mm slit be greater than, equal to or less than 13 mm?',
       r'大於 13 mm \quad 1', r'Greater than 13 mm \quad 1', '1')],
    fig_zh=tb('zh'), fig_en=tb('en')))

# M1 中：屏幕距離及縫寬（圖，定性）
Q.append(sq(2,
    r'下圖中，紅色激光通過闊 0.090 mm 的單縫，射到距離單縫 1.5 m 的屏幕上，中央亮紋闊 24 mm（不按比例）。',
    r'In the figure, red laser light passes through a single slit 0.090 mm wide onto a screen 1.5 m from the slit; the central fringe is 24 mm wide (not to scale).',
    [P(2, 2, r'把屏幕移至距離單縫 2.5 m。中央亮紋的闊度會大於、等於還是小於 24 mm？解釋你的答案。', r'The screen is moved to 2.5 m from the slit. Would the width of the central fringe be greater than, equal to or less than 24 mm? Explain your answer.',
       r'大於 24 mm \quad 1\\光通過單縫後向兩旁散開，屏幕越遠，散開的光在屏幕上覆蓋的範圍越闊。\quad 1',
       r'Greater than 24 mm \quad 1\\The light spreads out after the slit; the farther the screen, the wider the region the spreading light covers on it. \quad 1', '1+1'),
     P(2, 2, r'屏幕留在 2.5 m 處。要令中央亮紋回復 24 mm 闊，應改用較闊還是較窄的單縫？解釋你的答案。', r'With the screen kept at 2.5 m, should a wider or a narrower slit be used to make the central fringe 24 mm wide again? Explain your answer.',
       r'較闊的單縫 \quad 1\\縫較闊，衍射較不明顯，光散開較少，中央亮紋變窄。\quad 1',
       r'A wider slit \quad 1\\With a wider slit diffraction is less obvious, so the light spreads less and the central fringe becomes narrower. \quad 1', '1+1'),
     P(1, 2, r'與 (b) 之前比較，改用新單縫後中央亮紋較亮還是較暗？寫出理由。', r'Compared with before the change in (b), is the central fringe brighter or dimmer with the new slit? Give a reason.',
       r'較亮；單縫較闊，有較多光通過，並集中在較窄的範圍。\quad 1', r'Brighter; the wider slit lets more light through and it is concentrated in a narrower region. \quad 1', '1')],
    **figs(ss_setup, D='1.5 m')))

# M2 中：W 對 1/a 線圖（正方形格）
Q.append(sq(2,
    r'一名學生用紅色激光照射不同闊度 $a$ 的單縫，屏幕位置不變，量度中央亮紋的闊度 $W$，並把 $W$ 對 $\dfrac{1}{a}$ 作圖，如下圖所示。',
    r'A student shines a red laser on single slits of different widths $a$, with the screen fixed, measures the width $W$ of the central fringe, and plots $W$ against $\dfrac{1}{a}$ as shown.',
    [P(2, 2, r'由線圖可得出 $W$ 與 $a$ 有甚麼關係？寫出理由。', r'What relationship between $W$ and $a$ can be deduced from the graph? Give a reason.',
       r'$W$ 與 $a$ 成反比（$W\propto\dfrac{1}{a}$）\quad 1\\因為 $W$ 對 $\dfrac{1}{a}$ 的線圖是一條穿過原點的直線 \quad 1',
       r'$W$ is inversely proportional to $a$ ($W\propto\dfrac{1}{a}$) \quad 1\\because the graph of $W$ against $\dfrac{1}{a}$ is a straight line through the origin \quad 1', '1+1'),
     P(2, 2, r'學生想得到較闊的中央亮紋，應選用線圖右方（$\dfrac{1}{a}$ 較大）還是左方的單縫？這些單縫較闊還是較窄？', r'To obtain a wider central fringe, should the student choose a slit towards the right of the graph (larger $\dfrac{1}{a}$) or towards the left? Are these slits wider or narrower?',
       r'右方（$\dfrac{1}{a}$ 較大）\quad 1\\即較窄的單縫 \quad 1',
       r'Towards the right (larger $\dfrac{1}{a}$) \quad 1\\i.e. narrower slits \quad 1', '1+1'),
     P(1, 2, r'若改用紫色激光重做實驗，所得直線的斜率會較大還是較小？解釋你的答案。', r'If the experiment is repeated with a violet laser, would the gradient of the line be larger or smaller? Explain your answer.',
       r'較小；紫光波長較短，同一縫寬下衍射較不明顯，$W$ 較小。\quad 1', r'Smaller; violet light has a shorter wavelength, so for the same slit width it diffracts less and $W$ is smaller. \quad 1', '1')],
    **figs(wa_grid)))

# M3 中：紅綠混合光（定性）
Q.append(sq(2,
    r'一束由波長 650 nm 的紅光和波長 520 nm 的綠光混合而成的光通過一條單縫，射到屏幕上。',
    r'A beam consisting of red light of wavelength 650 nm and green light of wavelength 520 nm passes through a single slit onto a screen.',
    [P(1, 1, r'哪一種顏色的中央亮紋較闊？', r'Which colour has the wider central fringe?',
       r'紅色 \quad 1', r'Red \quad 1', '1'),
     P(2, 3, r'描述在屏幕上中央亮紋的中間部分和邊緣部分看到的顏色，並解釋。', r'Describe the colours seen in the middle and at the edges of the central bright region on the screen, and explain.',
       r'中間：紅光和綠光重疊，呈黃色 \quad 1\\邊緣：只有較闊的紅色中央亮紋到達，呈紅色 \quad 1',
       r'Middle: red and green overlap, appearing yellow \quad 1\\Edges: only the wider red central fringe reaches there, appearing red \quad 1', '1+1'),
     P(2, 2, r'現只用綠光。要令綠光的中央亮紋與原來紅光的一樣闊（屏幕位置不變），應改用較闊還是較窄的單縫？解釋你的答案。', r'Now only the green light is used. To make the green central fringe as wide as the original red one (screen fixed), should a wider or a narrower slit be used? Explain your answer.',
       r'較窄的單縫 \quad 1\\綠光波長較短，衍射較不明顯；縫較窄可令衍射較明顯，中央亮紋變闊。\quad 1',
       r'A narrower slit \quad 1\\Green light has a shorter wavelength and diffracts less; a narrower slit makes diffraction more obvious and widens the central fringe. \quad 1', '1+1')]))

# M4 中：兩個條紋圖 X、Y（定性）
fz = {}
for L in ('zh', 'en'):
    fz['fig_' + L] = (PIC + sstrip(L, 0.6, cent_dim=r'8.0 mm', y0=2.4, xlab='X') + sstrip(L, 0.9, cent_dim=r'12.0 mm', y0=0, xlab='Y') +
                      r'\node[below,font=\footnotesize] at (0,-0.05) {%s};' % ('兩個圖樣按相同比例繪畫（正面看）' if L == 'zh' else 'both patterns drawn to the same scale (front view)') + END)
Q.append(sq(2,
    r'紅色激光通過單縫，屏幕上形成圖樣 X。只作出一項改動後，得到圖樣 Y。兩個圖樣的中央亮紋闊度如圖所示，屏幕位置不變。',
    r'Red laser light passes through a single slit and forms pattern X on a screen. After one change, pattern Y is obtained. The widths of the central fringes are shown; the screen is not moved.',
    [P(2, 3, r'若改動的是縫寬，新的單縫較闊還是較窄？解釋你的答案。', r'If the change was in the slit width, is the new slit wider or narrower? Explain your answer.',
       r'較窄 \quad 1\\Y 的中央亮紋較闊，即衍射較明顯，所以縫較窄。\quad 1', r'Narrower \quad 1\\The central fringe of Y is wider, i.e. diffraction is more obvious, so the slit is narrower. \quad 1', '1+1'),
     P(1, 1, r'在 (a) 的情況下，哪一個圖樣的中央亮紋較暗？', r'In the case of (a), which pattern has the dimmer central fringe?',
       r'Y \quad 1', r'Y \quad 1', '1'),
     P(2, 3, r'若單縫不變，而 X 改用綠色激光，所得中央亮紋比 X 的較闊還是較窄？解釋你的答案。', r'If the slit is unchanged and a green laser is used instead for X, would the central fringe be wider or narrower than that of X? Explain your answer.',
       r'較窄 \quad 1\\綠光的波長比紅光短，衍射較不明顯。\quad 1',
       r'Narrower \quad 1\\Green light has a shorter wavelength than red light, so it diffracts less. \quad 1', '1+1')],
    **fz))

# M5 中：逐漸收窄單縫（無圖）
Q.append(sq(2,
    r'激光垂直射向一條闊度可調的單縫。一名學生把縫寬由 1 mm 慢慢收窄至 0.05 mm，同時觀察屏幕上的光斑。',
    r'A laser beam is directed normally at an adjustable single slit. A student slowly narrows the slit from 1 mm to 0.05 mm while watching the patch of light on the screen.',
    [P(2, 3, r'描述光斑闊度的變化。', r'Describe how the width of the patch changes.',
       r'起初光斑隨縫寬收窄而變窄（大致與縫一樣闊）\quad 1\\縫很窄時，光斑反而變闊，並出現明暗相間的條紋 \quad 1',
       r'At first the patch becomes narrower with the slit (about as wide as the slit) \quad 1\\When the slit is very narrow, the patch becomes wider instead, with bright and dark fringes \quad 1', '1+1'),
     P(1, 2, r'解釋為何縫很窄時光斑會變闊。', r'Explain why the patch becomes wider when the slit is very narrow.',
       r'縫寬接近光的波長時，衍射變得明顯，光散開。\quad 1', r'When the slit width approaches the wavelength of light, diffraction becomes obvious and the light spreads out. \quad 1', '1'),
     P(1, 2, r'縫寬收窄至 0.05 mm 時，光斑的亮度有何變化？寫出理由。', r'How does the brightness of the patch change when the slit is narrowed to 0.05 mm? Give a reason.',
       r'變暗；通過單縫的光較少，又散開到較闊的範圍。\quad 1', r'Dimmer; less light passes through and it is spread over a wider region. \quad 1', '1')]))

# M6 中：浸入水中（圖）
lam, n = 633, 1.33
lw = lam / n
assert sf(lw) == '476'
Q.append(sq(2,
    r'下圖中，波長 633 nm（在空氣中）的激光通過單縫射到屏幕上，整套裝置浸在水中（水的折射率 = 1.33）。在空氣中做同一實驗時，中央亮紋闊 8.0 mm。',
    r'In the figure, laser light of wavelength 633 nm (in air) passes through a single slit onto a screen, with the whole set-up immersed in water (refractive index of water = 1.33). In air the same experiment gives a central fringe 8.0 mm wide.',
    [P(2, 2, r'求激光在水中的波長。', r'Find the wavelength of the laser light in water.',
       r'$\lambda_w=\dfrac{633}{1.33}$ \quad 1M\\$=%s$ nm \quad 1A' % sf(lw), r'$\lambda_w=\dfrac{633}{1.33}$ \quad 1M\\$=%s$ nm \quad 1A' % sf(lw), '1M+1A'),
     P(2, 2, r'在水中，中央亮紋的闊度會大於、等於還是小於 8.0 mm？解釋你的答案。', r'In water, would the width of the central fringe be greater than, equal to or less than 8.0 mm? Explain your answer.',
       r'小於 8.0 mm \quad 1\\光在水中的波長較短，衍射較不明顯。\quad 1', r'Less than 8.0 mm \quad 1\\The wavelength in water is shorter, so diffraction is less obvious. \quad 1', '1+1'),
     P(1, 1, r'激光的頻率在水中會怎樣？', r'What happens to the frequency of the laser light in water?',
       r'不變 \quad 1', r'It is unchanged. \quad 1', '1')],
    **figs(ss_setup, medium=True)))

# H1 難：設計（無圖，定性）
Q.append(sq(3,
    r'用波長 650 nm 的紅色激光照射闊 0.10 mm 的單縫，在距離單縫 1.0 m 的屏幕上，中央亮紋闊 13 mm。',
    r'A red laser of wavelength 650 nm illuminates a single slit 0.10 mm wide; on a screen 1.0 m from the slit the central fringe is 13 mm wide.',
    [P(1, 2, r'若把屏幕移至 3.0 m 外，中央亮紋會變闊還是變窄？', r'If the screen is moved to 3.0 m away, does the central fringe become wider or narrower?',
       r'變闊 \quad 1', r'Wider \quad 1', '1'),
     P(2, 3, r'屏幕放回 1.0 m 外。若改用波長 450 nm 的藍色激光（單縫不變），中央亮紋會變闊還是變窄？解釋你的答案。', r'The screen is put back at 1.0 m. If a blue laser of wavelength 450 nm is used (same slit), does the central fringe become wider or narrower? Explain your answer.',
       r'變窄 \quad 1\\藍光的波長較短，衍射較不明顯，光散開較少。\quad 1', r'Narrower \quad 1\\Blue light has a shorter wavelength, so diffraction is less obvious and the light spreads less. \quad 1', '1+1'),
     P(2, 3, r'用藍色激光時，要令中央亮紋回復 13 mm 闊而不移動屏幕，應怎樣改變單縫？解釋你的答案。', r'With the blue laser, how should the slit be changed so that the central fringe is 13 mm wide again without moving the screen? Explain your answer.',
       r'改用較窄的單縫 \quad 1\\縫較窄，衍射較明顯，可抵消波長較短的影響，令中央亮紋變闊。\quad 1', r'Use a narrower slit \quad 1\\A narrower slit makes diffraction more obvious, offsetting the effect of the shorter wavelength and widening the central fringe. \quad 1', '1+1'),
     P(1, 2, r'有同學建議用極窄的單縫，令中央亮紋盡量闊。指出這樣做的一個缺點。', r'A classmate suggests using an extremely narrow slit to make the central fringe as wide as possible. State one disadvantage of this.',
       r'通過的光太少，圖樣很暗，難以看清及量度。\quad 1', r'Too little light passes through, so the pattern is very dim and hard to see and measure. \quad 1', '1')]))

# H2 難：紅光與藍光要得到相同闊度（定性）
Q.append(sq(3,
    r'實驗一：波長 633 nm 的紅色激光通過闊 0.10 mm 的單縫，在距離單縫 2.0 m 的屏幕上，中央亮紋闊 25 mm。實驗二改用波長 445 nm 的藍色激光，兩支激光的功率相同。',
    r'Experiment 1: a red laser of wavelength 633 nm passes through a single slit 0.10 mm wide; on a screen 2.0 m from the slit the central fringe is 25 mm wide. Experiment 2 uses a blue laser of wavelength 445 nm of the same power.',
    [P(1, 2, r'若把紅色激光換成功率較大、但波長相同的激光，中央亮紋的闊度會否改變？', r'If the red laser is replaced by one of higher power but the same wavelength, would the width of the central fringe change?',
       r'不會（只會較亮）\quad 1', r'No (it only becomes brighter) \quad 1', '1'),
     P(2, 2, r'屏幕仍在 2.0 m 外。要令藍光的中央亮紋同樣闊 25 mm，應用比 0.10 mm 闊還是窄的單縫？解釋你的答案。', r'With the screen still 2.0 m away, should the slit for the blue laser be wider or narrower than 0.10 mm so that its central fringe is also 25 mm wide? Explain your answer.',
       r'較窄 \quad 1\\藍光波長較短，衍射較不明顯；要用較窄的單縫令衍射較明顯。\quad 1',
       r'Narrower \quad 1\\Blue light has a shorter wavelength and diffracts less, so a narrower slit is needed to make diffraction more obvious. \quad 1', '1+1'),
     P(1, 2, r'在 (b) 中，藍光的中央亮紋比紅光的較亮還是較暗？寫出理由。', r'In (b), is the blue central fringe brighter or dimmer than the red one? Give a reason.',
       r'較暗；縫較窄，通過的光較少，而光散開的闊度相同。\quad 1', r'Dimmer; the narrower slit lets less light through, while the light spreads over the same width. \quad 1', '1'),
     P(2, 2, r'若藍光仍用 0.10 mm 的單縫，屏幕應移近還是移離單縫，中央亮紋才同樣闊 25 mm？解釋你的答案。', r'If the blue laser still uses the 0.10 mm slit, should the screen be moved closer to or farther from the slit for the central fringe to be 25 mm wide? Explain your answer.',
       r'移離單縫 \quad 1\\用 0.10 mm 的單縫時藍光的中央亮紋較窄；屏幕越遠，散開的光在屏幕上覆蓋的範圍越闊。\quad 1',
       r'Farther from the slit \quad 1\\With the 0.10 mm slit the blue central fringe is narrower; the farther the screen, the wider the region the spreading light covers. \quad 1', '1+1')]))

# ---------------- single S ----------------
Q.append(s(1, 2, 2,
    r'激光通過闊 0.20 mm 的單縫，在屏幕上形成衍射圖樣。改用闊 0.10 mm 的單縫（其他不變），中央亮紋的闊度和亮度會怎樣改變？',
    r'Laser light passes through a single slit 0.20 mm wide and forms a diffraction pattern on a screen. A slit 0.10 mm wide is used instead (all else unchanged). How do the width and brightness of the central fringe change?',
    r'變闊（縫較窄，衍射較明顯）\quad 1\\變暗（通過的光較少，又散開到較闊的範圍）\quad 1',
    r'It becomes wider (narrower slit, more obvious diffraction) \quad 1\\It becomes dimmer (less light passes through and it spreads over a wider region) \quad 1'))

Q.append(s(1, 2, 2,
    r'波長 500 nm 的光通過一條單縫，在屏幕上形成衍射圖樣。改用波長 600 nm 的光（其他不變），中央亮紋會變闊還是變窄？解釋你的答案。',
    r'Light of wavelength 500 nm passes through a single slit and forms a diffraction pattern on a screen. Light of wavelength 600 nm is used instead (all else unchanged). Does the central fringe become wider or narrower? Explain your answer.',
    r'變闊 \quad 1\\波長較長，衍射較明顯。\quad 1', r'Wider \quad 1\\The wavelength is longer, so diffraction is more obvious. \quad 1'))

Q.append(s(2, 2, 2,
    r'激光通過一條單縫，射到距離單縫 1.2 m 的屏幕上。把屏幕移至距離單縫 2.0 m（其他不變），中央亮紋的闊度會怎樣改變？解釋你的答案。',
    r'Laser light passes through a single slit onto a screen 1.2 m away. The screen is moved to 2.0 m from the slit (all else unchanged). How does the width of the central fringe change? Explain your answer.',
    r'變闊 \quad 1\\光通過單縫後向兩旁散開，屏幕越遠，散開的光在屏幕上覆蓋的範圍越闊。\quad 1',
    r'It becomes wider \quad 1\\The light spreads out after the slit; the farther the screen, the wider the region the spreading light covers. \quad 1'))

Q.append(s(2, 2, 2,
    r'激光通過闊 0.30 mm 的單縫射到屏幕上。要令中央亮紋變闊（激光及屏幕位置不變），應改用較闊還是較窄的單縫？解釋你的答案。',
    r'Laser light passes through a single slit 0.30 mm wide onto a screen. To make the central fringe wider (same laser and screen position), should a wider or a narrower slit be used? Explain your answer.',
    r'較窄的單縫 \quad 1\\縫越窄，衍射越明顯，光散開越廣。\quad 1', r'A narrower slit \quad 1\\The narrower the slit, the more obvious the diffraction and the more the light spreads. \quad 1'))

Q.append(s(2, 2, 2,
    r'用同一條單縫及同一屏幕位置，波長 640 nm 的紅光產生闊 12.8 mm 的中央亮紋；另一種單色光產生闊 9.0 mm 的中央亮紋。該單色光的波長比 640 nm 長還是短？它較可能是藍光還是紅外線？',
    r'With the same slit and screen position, red light of wavelength 640 nm gives a central fringe 12.8 mm wide, while another monochromatic light gives one 9.0 mm wide. Is the wavelength of the other light longer or shorter than 640 nm? Is it more likely to be blue light or infrared?',
    r'較短（中央亮紋較窄，衍射較不明顯）\quad 1\\藍光 \quad 1', r'Shorter (narrower central fringe, less diffraction) \quad 1\\Blue light \quad 1'))

Q.append(s(2, 2, 3,
    r'波長 600 nm 的光通過一條單縫，在屏幕上形成衍射圖樣。一名同學同時改用波長 450 nm 的光及闊度為原來一半的單縫（屏幕位置不變）。他能否只憑這兩項改動的方向，斷定中央亮紋變闊還是變窄？解釋你的答案。',
    r'Light of wavelength 600 nm passes through a single slit and forms a diffraction pattern on a screen. A student changes to light of wavelength 450 nm and, at the same time, to a slit of half the original width (screen fixed). Can he decide, from the directions of these two changes alone, whether the central fringe becomes wider or narrower? Explain your answer.',
    r'不能 \quad 1\\波長變短令衍射較不明顯（中央亮紋變窄），縫變窄卻令衍射較明顯（中央亮紋變闊），兩個效果方向相反。\quad 1',
    r'No \quad 1\\The shorter wavelength makes diffraction less obvious (narrower central fringe), but the narrower slit makes it more obvious (wider central fringe); the two effects act in opposite directions. \quad 1'))

lq = 633 / 1.33
assert sf(lq) == '476'
Q.append(s(3, 3, 4,
    r'波長 633 nm（在空氣中）的激光通過單縫射到屏幕上。把整套裝置浸入折射率為 1.33 的液體中。求激光在液體中的波長，並指出屏幕上的中央亮紋會變闊還是變窄。',
    r'Laser light of wavelength 633 nm (in air) passes through a single slit onto a screen. The whole set-up is immersed in a liquid of refractive index 1.33. Find the wavelength of the light in the liquid, and state whether the central fringe on the screen becomes wider or narrower.',
    r'$\lambda_\text{液}=\dfrac{633}{1.33}$ \quad 1M\\$=%s$ nm \quad 1A\\波長較短，衍射較不明顯，中央亮紋變窄 \quad 1' % sf(lq),
    r'$\lambda_\text{liquid}=\dfrac{633}{1.33}$ \quad 1M\\$=%s$ nm \quad 1A\\The wavelength is shorter, so diffraction is less obvious and the central fringe becomes narrower \quad 1' % sf(lq)))

lm = 3.0e8 / 10e9
assert near(lm, 0.030)
Q.append(s(3, 3, 4,
    r'頻率 10 GHz 的微波射向兩塊金屬板之間闊 3.0 cm 的開口。求微波的波長，並由此判斷微波通過開口後的衍射是否明顯。（$c=3.0\times10^{8}$ m s$^{-1}$）',
    r'Microwaves of frequency 10 GHz are directed at a gap 3.0 cm wide between two metal plates. Find the wavelength of the microwaves, and hence decide whether their diffraction through the gap is obvious. ($c=3.0\times10^{8}$ m s$^{-1}$)',
    r'$\lambda=\dfrac{c}{f}=\dfrac{3.0\times10^{8}}{10\times10^{9}}$ \quad 1M\\$=0.030$ m $=3.0$ cm \quad 1A\\開口闊度與波長相若，衍射明顯（微波通過後散開得很廣）\quad 1',
    r'$\lambda=\dfrac{c}{f}=\dfrac{3.0\times10^{8}}{10\times10^{9}}$ \quad 1M\\$=0.030$ m $=3.0$ cm \quad 1A\\The gap width is comparable with the wavelength, so diffraction is obvious (the microwaves spread out widely) \quad 1'))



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
        if q['kind'] == 'SQ':
            assert 2 <= sum(p['marks'] for p in q['parts']) <= 8, q['zh'][:30]
            assert 2 <= len(q['parts']) <= 4
        if q['kind'] == 'S':
            assert 2 <= q['marks'] <= 3
    cnt = Counter((q['topic'], q['kind']) for q in Q)
    assert cnt == {('path', 'MC'): 30, ('path', 'SQ'): 18, ('path', 'S'): 12,
                   ('single', 'MC'): 20, ('single', 'SQ'): 12, ('single', 'S'): 8}, cnt
    dd = Counter(q['diff'] for q in Q)
    assert len(Q) == 100 and 25 <= dd[1] <= 35 and 45 <= dd[2] <= 55 and 15 <= dd[3] <= 25, dd
    return dd, Counter(q['answer'] for q in Q if q['kind'] == 'MC')


_selfcheck()
