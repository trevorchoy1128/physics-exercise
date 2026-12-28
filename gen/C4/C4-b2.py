# C4 新題批次 C4-b2：描述波的物理量（terms）—— 以 v = fλ 及單位換算（cm、ms、kHz）為主
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
from figlib import thermometer, bulb  # noqa: F401（本批次沒有用到溫度計及燈泡）
import math

TOPICS = {'terms': {'zh': '描述波的物理量', 'en': 'Wave quantities'}}
CUR = 'terms'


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


MS = r'm s$^{-1}$'
CMS = r'cm s$^{-1}$'

# ---------------- 題目 helper ----------------
CHECK = []
# MC 答案字母（預先排好，A–D 各 12–13 個）
_LET = list('BDACCABDDBCAADBCBACDDACBABDCCBADBADCACDBDACBDABCADCB')
_li = [0]


def mc(diff, zh, en, correct, wrong, why_zh, why_en, **kw):
    letter = _LET[_li[0]]
    _li[0] += 1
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
W = {'zh': {'dir': '傳播方向', 'disp': '位移 / cm', 'dist_cm': '距離 / cm', 'dist_m': '距離 / m',
            'time_ms': '時間 / ms', 'time_s': '時間 / s', 'vib': '振動器', 'pulley': '滑輪', 'wt': '重物',
            'dipper': '直起波器', 'crest': '波峰', 'top': '水波槽（俯視）', 'hand': '手', 'join': '接合處',
            'A': '繩 A', 'B': '繩 B', 'C': '密部', 'deep': '深水區', 'shallow': '淺水區', 'lam': '波長 / cm',
            'invf': r'$\dfrac{1}{f}$ / s', 'X': '弦線 X', 'Y': '弦線 Y', 'front': '波的前端', 'src': '波源',
            'R': '尺'},
     'en': {'dir': 'direction of travel', 'disp': 'displacement / cm', 'dist_cm': 'distance / cm', 'dist_m': 'distance / m',
            'time_ms': 'time / ms', 'time_s': 'time / s', 'vib': 'vibrator', 'pulley': 'pulley', 'wt': 'weight',
            'dipper': 'straight dipper', 'crest': 'crest', 'top': 'ripple tank (top view)', 'hand': 'hand', 'join': 'join',
            'A': 'rope A', 'B': 'rope B', 'C': 'compression', 'deep': 'deep region', 'shallow': 'shallow region',
            'lam': 'wavelength / cm', 'invf': r'$\dfrac{1}{f}$ / s', 'X': 'string X', 'Y': 'string Y',
            'front': 'wave front', 'src': 'source', 'R': 'ruler'}}

AR = r'{Stealth[length=1.7mm]}'


def _sine(x0, x1, lam, A, ph=0.0, ox=0.0, oy=0.0, n=None, opt='thick'):
    n = n or max(60, int((x1 - x0) / lam * 60))
    pts = ' '.join('(%.3f,%.3f)' % (ox + x0 + (x1 - x0) * i / n,
                                    oy + A * math.sin(2 * math.pi * ((x1 - x0) * i / n) / lam + ph)) for i in range(n + 1))
    return r'\draw[%s] plot[smooth] coordinates {%s};' % (opt, pts)


def hdim(x1, x2, y, lab, pos='below', ext=None):
    """水平尺寸箭咀；ext=(y_a, y_b) 時在兩端畫灰色引線由 y_a 到 y_b。"""
    b = ''
    if ext:
        for x, ya in ((x1, ext[0]), (x2, ext[1])):
            b += r'\draw[gray,thin] (%.3f,%.3f) -- (%.3f,%.3f);' % (x, ya, x, y + (0.12 if y < ya else -0.12))
    b += r'\draw[%s-%s] (%.3f,%.3f) -- (%.3f,%.3f) node[midway,%s,inner sep=2pt] {%s};' % (AR, AR, x1, y, x2, y, pos, lab)
    return b


def vdim(x, y1, y2, lab, pos='right'):
    return r'\draw[%s-%s] (%.3f,%.3f) -- (%.3f,%.3f) node[midway,%s,inner sep=2pt] {%s};' % (AR, AR, x, y1, x, y2, pos, lab)


def rope(L, cycles=2.0, lam=2.4, A=0.6, ph=0.0, dims=(), pts=(), arrow=True, hand=False):
    """一條繩上的波形（不按比例）。dims：('h', x1, x2, y, 文字) / ('v', x, y1, y2, 文字, pos)；pts：(x, 文字, pos)。"""
    t = W[L]
    X = cycles * lam
    f = lambda x: A * math.sin(2 * math.pi * x / lam + ph)
    b = PIC + r'\draw[dashed,gray] (-0.2,0) -- (%.3f,0);' % (X + 0.3)
    b += _sine(0, X, lam, A, ph)
    if hand:
        b += r'\node[left,inner sep=3pt] at (0,%.3f) {%s};' % (f(0), t['hand'])
    for dm in dims:
        if dm[0] == 'h':
            _, x1, x2, y, lab = dm[:5]
            b += hdim(x1, x2, y, lab, 'above' if y > 0 else 'below', ext=(f(x1), f(x2)))
        else:
            _, xa, xb, y1, y2, lab = dm[:6]
            xd = X + 0.55
            b += r'\draw[gray,thin] (%.3f,%.3f) -- (%.3f,%.3f);' % (xa + 0.1, y1, xd + 0.15, y1)
            b += r'\draw[gray,thin] (%.3f,%.3f) -- (%.3f,%.3f);' % (xb + 0.1, y2, xd + 0.15, y2)
            b += vdim(xd, y1, y2, lab, 'right')
    for x, lab, pos in pts:
        b += r'\fill (%.3f,%.3f) circle (1.7pt); \node[%s,inner sep=3pt] at (%.3f,%.3f) {%s};' % (x, f(x), pos, x, f(x), lab)
    if arrow:
        b += r'\draw[-%s,thick] (%.3f,%.3f) -- ++(1.3,0) node[right,inner sep=2pt] {%s};' % (AR, X - 2.0, A + 0.75, t['dir'])
    return b + END


def _grid(L, nx, ny, xt, yt, xlab, f, sq=0.5, ox=0.0, oy=0.0, ylab=None, title=None):
    """方格線圖（方格為正方形，每格 sq）。xt、yt：[(格數, 文字)]。f(u)：u 格 → 位移（格）。"""
    t = W[L]
    Xm, Ym = nx * sq, ny * sq
    b = r'\begin{scope}[shift={(%.3f,%.3f)}]' % (ox, oy)
    for i in range(nx + 1):
        b += r'\draw[gray!45,very thin] (%.3f,%.3f) -- (%.3f,%.3f);' % (i * sq, -Ym, i * sq, Ym)
    for j in range(-ny, ny + 1):
        b += r'\draw[gray!45,very thin] (0,%.3f) -- (%.3f,%.3f);' % (j * sq, Xm, j * sq)
    b += r'\draw[-%s] (0,0) -- (%.3f,0) node[right,inner sep=2pt] {%s};' % (AR, Xm + 0.45, xlab)
    b += r'\draw[-%s] (0,%.3f) -- (0,%.3f) node[above,inner sep=2pt] {%s};' % (AR, -Ym - 0.1, Ym + 0.45, ylab or t['disp'])
    for u, lab in xt:
        if u == 0:
            continue
        b += r'\node[below,inner sep=2pt,font=\footnotesize] at (%.3f,%.3f) {%s};' % (u * sq, -Ym, lab)
    b += r'\node[left,inner sep=2pt,font=\footnotesize] at (0,0) {0};'
    for u, lab in yt:
        b += r'\node[left,inner sep=2pt,font=\footnotesize] at (0,%.3f) {%s};' % (u * sq, lab)
    if f is not None:
        n = nx * 20
        pts = ' '.join('(%.3f,%.3f)' % (Xm * i / n, sq * f(nx * i / n)) for i in range(n + 1))
        b += r'\draw[thick] plot[smooth] coordinates {%s};' % pts
    if title:
        b += r'\node[below,inner sep=2pt] at (%.3f,%.3f) {%s};' % (Xm / 2, -Ym - 0.45, title)
    return b + r'\end{scope}'


def grid(L, *a, **k):
    return PIC + _grid(L, *a, **k) + END


def wave_f(lam_u, A_u, ph=0.0):
    return lambda u: A_u * math.sin(2 * math.pi * u / lam_u + ph)


def tank(L, n=7, gap=0.62, first=1, last=None, lab='', arrow=True, ruler=False):
    """水波槽俯視：直起波器及 n 條直線波峰，尺寸由第 first 條到第 last 條。"""
    t = W[L]
    last = last or n
    x0 = 1.1
    X = lambda i: x0 + (i - 1) * gap
    R = X(n) + 1.45
    b = PIC + r'\draw (0,-1.4) rectangle (%.3f,1.6);' % R
    b += r'\node[above left,inner sep=2pt,font=\footnotesize] at (%.3f,1.6) {%s};' % (R, t['top'])
    b += r'\fill[gray!70] (0.35,-1.1) rectangle (0.55,1.1); \node[above right,inner sep=1pt,font=\footnotesize] at (0.3,1.12) {%s};' % t['dipper']
    for i in range(1, n + 1):
        b += r'\draw[line width=1.1pt] (%.3f,-1.1) -- (%.3f,1.1);' % (X(i), X(i))
    b += r'\draw[-%s] (%.3f,1.32) -- (%.3f,1.13);' % (AR, X(n) + 0.45, X(n) + 0.05)
    b += r'\node[right,inner sep=1pt,font=\footnotesize] at (%.3f,1.32) {%s};' % (X(n) + 0.45, t['crest'])
    if arrow:
        b += r'\draw[-%s,thick] (%.3f,0) -- ++(0.55,0);' % (AR, X(n) + 0.12)
    b += r'\draw[gray,thin] (%.3f,-1.1) -- (%.3f,-1.95) (%.3f,-1.1) -- (%.3f,-1.95);' % (X(first), X(first), X(last), X(last))
    b += hdim(X(first), X(last), -1.8, lab)
    return b + END


def table(L, rows, hw=2.8, cw=1.45, rh=0.62):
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


def vibstring(L, cycles=3.0, lam_lab=None):
    """振動器帶動繩，繩繞過桌邊滑輪，末端掛重物。"""
    t = W[L]
    lam = 1.7
    x0, X = 1.2, 1.2 + cycles * lam
    b = PIC + r'\draw[thick,fill=gray!15] (0,-0.5) rectangle (1.2,0.5); \node[font=\footnotesize] at (0.6,0) {%s};' % t['vib']
    b += _sine(0, cycles * lam, lam, 0.38, ox=x0)
    b += r'\draw[thick] (%.3f,0) circle (0.28);' % (X + 0.28)
    b += r'\node[above,inner sep=4pt] at (%.3f,0.28) {%s};' % (X + 0.28, t['pulley'])
    b += r'\draw[thick] (%.3f,0) -- (%.3f,-1.5);' % (X + 0.56, X + 0.56)
    b += r'\draw[thick,fill=gray!40] (%.3f,-1.5) rectangle (%.3f,-2.1); \node[right,inner sep=3pt] at (%.3f,-1.8) {%s};' % (X + 0.36, X + 0.76, X + 0.76, t['wt'])
    b += r'\draw[line width=1.2pt] (-0.3,-0.5) -- (%.3f,-0.5);' % (X + 0.1)
    b += r'\draw (%.3f,-0.5) -- (%.3f,-0.25);' % (X + 0.1, X + 0.28)
    if lam_lab:
        xa, xb = x0 + 0.25 * lam, x0 + 1.25 * lam
        b += r'\draw[gray,thin] (%.3f,0.47) -- (%.3f,0.95) (%.3f,0.47) -- (%.3f,0.95);' % (xa, xa, xb, xb)
        b += hdim(xa, xb, 0.85, lam_lab, 'above')
    return b + END


def joined(L, lam1=1.8, c1=2.0, lam2=1.1, c2=2.5, lab1=None, lab2=None):
    """兩條繩在接合處相連，波由 A 傳入 B。"""
    t = W[L]
    X1 = lam1 * c1
    X2 = X1 + lam2 * c2
    b = PIC + r'\draw[dashed,gray] (-0.2,0) -- (%.3f,0);' % (X2 + 0.3)
    b += _sine(0, X1, lam1, 0.5) + _sine(0, lam2 * c2, lam2, 0.5, ox=X1, opt='line width=1.6pt')
    b += r'\fill (%.3f,0) circle (2pt); \node[below,inner sep=4pt] at (%.3f,-0.5) {%s};' % (X1, X1, t['join'])
    b += r'\node[above,inner sep=2pt] at (%.3f,0.75) {%s}; \node[above,inner sep=2pt] at (%.3f,0.75) {%s};' % (X1 / 2, t['A'], X1 + lam2 * c2 / 2, t['B'])
    b += r'\draw[-%s,thick] (%.3f,1.55) -- ++(1.3,0) node[right,inner sep=2pt] {%s};' % (AR, X1 - 0.65, t['dir'])
    if lab1:
        xa, xb = 0.25 * lam1, 1.25 * lam1
        b += r'\draw[gray,thin] (%.3f,-0.55) -- (%.3f,-1.0) (%.3f,-0.55) -- (%.3f,-1.0);' % (xa, xa, xb, xb)
        b += hdim(xa, xb, -0.9, lab1)
    if lab2:
        xa, xb = X1 + 0.25 * lam2, X1 + 1.25 * lam2
        b += r'\draw[gray,thin] (%.3f,-0.55) -- (%.3f,-1.0) (%.3f,-0.55) -- (%.3f,-1.0);' % (xa + lam2, xa + lam2, xb + lam2, xb + lam2)
        b += hdim(xa + lam2, xb + lam2, -0.9, lab2)
    return b + END


def slinky(L, ncomp=4, lam=2.0, lab=None, a=1, c=3, hand=True):
    """長彈簧上的縱波：線圈疏密，第 a 個至第 c 個密部中心的距離。"""
    t = W[L]
    X = ncomp * lam
    b = PIC
    # 線圈位置：平衡間距 0.1，位移 s = -k sin(...) 使 x = j*lam 為密部中心
    k = 0.2
    xs = [u + k * math.sin(2 * math.pi * u / lam) for u in [i * 0.1 for i in range(int(X / 0.1) + 1)]]
    for x in xs:
        b += r'\draw[line width=0.6pt] (%.3f,-0.45) -- (%.3f,0.45);' % (x, x)
    if hand:
        b += r'\node[left,inner sep=4pt] at (0,0) {%s};' % t['hand']
    cx = lambda j: (j - 0.5) * lam
    for j in range(1, ncomp + 1):
        b += r'\node[above,inner sep=2pt,font=\footnotesize] at (%.3f,0.5) {C$_%d$};' % (cx(j), j)
    if lab:
        b += r'\draw[gray,thin] (%.3f,-0.5) -- (%.3f,-1.1) (%.3f,-0.5) -- (%.3f,-1.1);' % (cx(a), cx(a), cx(c), cx(c))
        b += hdim(cx(a), cx(c), -1.0, lab)
    b += r'\draw[-%s,thick] (%.3f,1.15) -- ++(1.3,0) node[right,inner sep=2pt] {%s};' % (AR, X - 2.4, t['dir'])
    return b + END


def deepshallow(L, g1=0.9, g2=0.55, n1=4, n2=5, lab1='', lab2=''):
    """水波槽俯視：直線水波由深水區進入淺水區（垂直入射）。"""
    t = W[L]
    x0 = 0.9
    xs1 = [x0 + i * g1 for i in range(n1)]
    xb = xs1[-1] + g1 * 0.55
    xs2 = [xb + g1 * 0.45 * (g2 / g1) + i * g2 for i in range(n2)]
    R = xs2[-1] + 0.6
    b = PIC + r'\fill[gray!15] (%.3f,-1.3) rectangle (%.3f,1.3);' % (xb, R)
    b += r'\draw (0,-1.3) rectangle (%.3f,1.3); \draw[dashed] (%.3f,-1.3) -- (%.3f,1.3);' % (R, xb, xb)
    b += r'\fill[gray!70] (0.3,-1.05) rectangle (0.48,1.05);'
    b += r'\node[above,inner sep=2pt,font=\footnotesize] at (%.3f,1.3) {%s};' % ((xb) / 2 + 0.2, t['deep'])
    b += r'\node[above,inner sep=2pt,font=\footnotesize] at (%.3f,1.3) {%s};' % ((xb + R) / 2, t['shallow'])
    for x in xs1 + xs2:
        b += r'\draw[line width=1.1pt] (%.3f,-1.05) -- (%.3f,1.05);' % (x, x)
    b += r'\draw[gray,thin] (%.3f,-1.05) -- (%.3f,-1.75) (%.3f,-1.05) -- (%.3f,-1.75);' % (xs1[0], xs1[0], xs1[1], xs1[1])
    b += hdim(xs1[0], xs1[1], -1.62, lab1)
    b += r'\draw[gray,thin] (%.3f,-1.05) -- (%.3f,-1.75) (%.3f,-1.05) -- (%.3f,-1.75);' % (xs2[1], xs2[1], xs2[2], xs2[2])
    b += hdim(xs2[1], xs2[2], -1.62, lab2)
    return b + END


def front(L, nwaves=3, lam=1.6, lab=''):
    """由波源開始的繩波，前端位置；波源左方，前端右方的繩靜止。"""
    t = W[L]
    X = nwaves * lam
    b = PIC + r'\draw[dashed,gray] (0,0) -- (%.3f,0);' % (X + 2.0)
    b += _sine(0, X, lam, 0.5, ph=0.0)
    b += r'\draw[thick] (%.3f,0) -- (%.3f,0);' % (X, X + 2.0)
    b += r'\fill (0,0) circle (2pt); \node[left,inner sep=4pt] at (0,0) {%s};' % t['src']
    b += r'\draw[-%s] (%.3f,1.0) -- (%.3f,0.1); \node[above,inner sep=2pt] at (%.3f,1.0) {%s};' % (AR, X + 0.15, X + 0.02, X + 0.15, t['front'])
    b += r'\draw[gray,thin] (0,-0.55) -- (0,-1.1) (%.3f,-0.1) -- (%.3f,-1.1);' % (X, X)
    b += hdim(0, X, -1.0, lab)
    return b + END


def linegraph(L, pts, nx, ny, xt, yt, xlab, ylab, sq=0.5, line=None):
    """實驗數據點（×）及最佳擬合直線。pts、line 以格為單位。"""
    b = PIC + r'\draw[gray!45,very thin,step=%.3f] (0,0) grid (%.3f,%.3f);' % (sq, nx * sq, ny * sq)
    b += r'\draw[-%s] (0,0) -- (%.3f,0) node[right,inner sep=2pt] {%s};' % (AR, nx * sq + 0.45, xlab)
    b += r'\draw[-%s] (0,0) -- (0,%.3f) node[above,inner sep=2pt] {%s};' % (AR, ny * sq + 0.45, ylab)
    for u, lab in xt:
        b += r'\node[below,inner sep=2pt,font=\footnotesize] at (%.3f,0) {%s};' % (u * sq, lab)
    for u, lab in yt:
        b += r'\node[left,inner sep=2pt,font=\footnotesize] at (0,%.3f) {%s};' % (u * sq, lab)
    for x, y in pts:
        b += r'\draw[thick] (%.3f,%.3f) ++(-0.09,-0.09) -- ++(0.18,0.18) ++(-0.18,0) -- ++(0.18,-0.18);' % (x * sq, y * sq)
    if line:
        (x1, y1), (x2, y2) = line
        b += r'\draw (%.3f,%.3f) -- (%.3f,%.3f);' % (x1 * sq, y1 * sq, x2 * sq, y2 * sq)
    return b + END


Q = []


def ms(x, u=MS, n=3):
    return '%s %s' % (sf(x, n), u)


def wrong_st(cor, others):
    return [st(o) for o in others]


# =====================================================================
#                               MC
# =====================================================================
# ---- MC1 易：kHz、cm → v
f, lam = 2.5e3, 0.136
v = f * lam
Q.append(mc(1,
    r'一個揚聲器發出頻率為 2.5 kHz 的聲波，聲波在空氣中的波長為 13.6 cm。求聲波在空氣中的速率。',
    r'A loudspeaker emits a sound wave of frequency 2.5 kHz. The wavelength of the sound in air is 13.6 cm. Find the speed of the sound in air.',
    ms(v), [r'$%s$ %s' % (r'3.40\times10^{4}', MS), ms(2.5 * 0.136), ms(2500 / 13.6)],
    r'$v=f\lambda=(2.5\times10^{3})(0.136)=%s$ m s$^{-1}$。若忘記把 13.6 cm 化為 m，會得 $3.40\times10^{4}$ m s$^{-1}$；若忘記把 kHz 化為 Hz，會得 0.340 m s$^{-1}$；184 m s$^{-1}$ 是誤用 $f/\lambda$ 的結果。' % sf(v),
    r'$v=f\lambda=(2.5\times10^{3})(0.136)=%s$ m s$^{-1}$. Forgetting to change 13.6 cm into m gives $3.40\times10^{4}$ m s$^{-1}$; forgetting to change kHz into Hz gives 0.340 m s$^{-1}$; 184 m s$^{-1}$ comes from wrongly using $f/\lambda$.' % sf(v)))
assert sf(v) == '340'

# ---- MC2 易：T 用 ms
T, lam = 40e-3, 0.60
v = lam / T
Q.append(mc(1,
    r'一列沿繩傳播的橫波的周期為 40 ms，波長為 0.60 m。該波的波速是多少？',
    r'A transverse wave travelling along a rope has a period of 40 ms and a wavelength of 0.60 m. What is the wave speed?',
    ms(v, n=2), [ms(0.60 / 40, n=2), ms(0.60 * 40, n=2), ms(0.60 * 0.040, n=2)],
    r'$f=\dfrac{1}{T}=\dfrac{1}{0.040}=25$ Hz，$v=f\lambda=\dfrac{\lambda}{T}=\dfrac{0.60}{0.040}=%s$ m s$^{-1}$。0.015 m s$^{-1}$ 是沒有把 40 ms 化為 0.040 s；24 及 0.024 m s$^{-1}$ 是誤把 $\lambda$ 乘以 $T$。' % sf(v, 2),
    r'$f=\dfrac{1}{T}=\dfrac{1}{0.040}=25$ Hz, $v=f\lambda=\dfrac{\lambda}{T}=\dfrac{0.60}{0.040}=%s$ m s$^{-1}$. 0.015 m s$^{-1}$ comes from not changing 40 ms into 0.040 s; 24 and 0.024 m s$^{-1}$ come from wrongly multiplying $\lambda$ by $T$.' % sf(v, 2)))

# ---- MC3 易：數振動求周期
T = 15 / 12
Q.append(mc(1,
    r'一個浮標隨水波上下振動，在 15 s 內完成了 12 次全振動。水波的周期是多少？',
    r'A buoy oscillates up and down on water waves. It completes 12 complete oscillations in 15 s. What is the period of the water waves?',
    '%s s' % sf(T), ['%s s' % sf(12 / 15), '180 s', '%s s' % sf(15 / 11)],
    r'$T=\dfrac{15}{12}=%s$ s。0.800 s 是頻率的數值（$12\div15$），不是周期；1.36 s 是誤把 12 次振動當作 11 個間隔。' % sf(T),
    r'$T=\dfrac{15}{12}=%s$ s. 0.800 s is the value of the frequency ($12\div15$), not the period; 1.36 s comes from wrongly treating 12 oscillations as 11 intervals.' % sf(T)))

# ---- MC4 易：波長定義
Q.append(mc(1,
    r'下列哪一項是一列行進波的波長的正確描述？',
    r'Which of the following correctly describes the wavelength of a travelling wave?',
    ('沿波的傳播方向，兩個相鄰而同相的粒子之間的距離', 'the distance between two adjacent particles that are in phase, along the direction of travel'),
    [('一個波峰與相鄰波谷之間的水平距離', 'the horizontal distance between a crest and the adjacent trough'),
     ('一個波峰與波谷之間的鉛垂距離', 'the vertical distance between a crest and a trough'),
     ('一個粒子在一個周期內行經的路程', 'the distance travelled by a particle in one period')],
    r'波長是相鄰兩個同相粒子（例如相鄰兩個波峰）之間的距離。波峰至相鄰波谷的水平距離只是半個波長；波峰至波谷的鉛垂距離是振幅的兩倍；粒子在一個周期內行經的路程是振幅的四倍。',
    r'The wavelength is the distance between two adjacent particles in phase (e.g. two adjacent crests). The horizontal distance from a crest to the adjacent trough is only half a wavelength; the vertical distance between a crest and a trough is twice the amplitude; the distance a particle travels in one period is four times the amplitude.'))

# ---- MC5 易：圖讀波長振幅
Q.append(mc(1,
    r'下圖顯示一列沿繩傳播的橫波在某一時刻的形狀。圖中標示了一個波峰與相鄰波谷之間的水平距離及鉛垂距離。這列波的波長和振幅分別是多少？',
    r'The figure shows the shape of a transverse wave on a rope at a certain instant. The horizontal and vertical distances between a crest and the adjacent trough are marked. What are the wavelength and the amplitude of the wave?',
    ('波長 0.90 m，振幅 9.0 cm', 'wavelength 0.90 m, amplitude 9.0 cm'),
    [('波長 0.45 m，振幅 18 cm', 'wavelength 0.45 m, amplitude 18 cm'),
     ('波長 0.90 m，振幅 18 cm', 'wavelength 0.90 m, amplitude 18 cm'),
     ('波長 0.45 m，振幅 9.0 cm', 'wavelength 0.45 m, amplitude 9.0 cm')],
    r'波峰至相鄰波谷的水平距離是半個波長：$\lambda=2\times0.45=0.90$ m；波峰至波谷的鉛垂距離是振幅的兩倍：$A=\dfrac{18}{2}=9.0$ cm。其他選項是忘記乘 2 或除 2。',
    r'The horizontal distance from a crest to the adjacent trough is half a wavelength: $\lambda=2\times0.45=0.90$ m; the vertical distance from a crest to a trough is twice the amplitude: $A=\dfrac{18}{2}=9.0$ cm. The other options come from forgetting to multiply or divide by 2.',
    **figs(lambda L: rope(L, cycles=2.0, lam=2.4, A=0.6, dims=[('h', 0.6, 1.8, -1.05, '0.45 m'), ('v', 3.0, 4.2, 0.6, -0.6, '18 cm')]))))

# ---- MC6 易：kHz → T (ms)
Q.append(mc(1,
    r'一列沿金屬線傳播的波的頻率為 2.0 kHz。它的周期是多少？',
    r'A wave travelling along a metal wire has a frequency of 2.0 kHz. What is its period?',
    '0.50 ms', ['2.0 ms', '0.50 s', '5.0 ms'],
    r'$T=\dfrac{1}{f}=\dfrac{1}{2.0\times10^{3}}=5.0\times10^{-4}$ s $=0.50$ ms。0.50 s 是沒有把 kHz 化為 Hz；2.0 ms 是誤以為 $T$ 的數值與 $f$ 相同；5.0 ms 是把 $10^{-4}$ s 錯當作 $10^{-3}$ s。',
    r'$T=\dfrac{1}{f}=\dfrac{1}{2.0\times10^{3}}=5.0\times10^{-4}$ s $=0.50$ ms. 0.50 s comes from not changing kHz into Hz; 2.0 ms comes from taking $T$ to have the same number as $f$; 5.0 ms comes from mistaking $10^{-4}$ s for $10^{-3}$ s.'))

# ---- MC7 易：提高頻率
Q.append(mc(1,
    r'一名學生用振動器在一條拉緊的繩上產生橫波。他提高振動器的頻率，而繩的張力保持不變。下列哪些陳述是正確的？\\(1) 波速不變。\\(2) 波長減少。\\(3) 周期增加。',
    r'A student uses a vibrator to produce transverse waves on a stretched rope. He increases the frequency of the vibrator while the tension of the rope remains unchanged. Which of the following statements are correct?\\(1) The wave speed is unchanged.\\(2) The wavelength decreases.\\(3) The period increases.',
    st('12'), [st('1'), st('13'), st('123')],
    r'波速由介質（繩及其張力）決定，所以不變；$\lambda=\dfrac{v}{f}$，$f$ 增加則 $\lambda$ 減少；$T=\dfrac{1}{f}$，$f$ 增加則 $T$ 減少，所以 (3) 錯。',
    r'The wave speed depends on the medium (the rope and its tension), so it is unchanged; $\lambda=\dfrac{v}{f}$, so $\lambda$ decreases when $f$ increases; $T=\dfrac{1}{f}$, so $T$ decreases when $f$ increases, hence (3) is wrong.'))

# ---- MC8 易：求波長 (cm)
v, f = 2.4, 16
lam = v / f
Q.append(mc(1,
    r'一列水波以 2.4 m s$^{-1}$ 的速率傳播，頻率為 16 Hz。它的波長是多少？',
    r'A water wave travels at 2.4 m s$^{-1}$ and has a frequency of 16 Hz. What is its wavelength?',
    '%s cm' % sf(lam * 100, 2), ['%s cm' % sf(v * f, 2), '%s cm' % sf(f / v, 2), '%s cm' % sf(lam * 10, 2)],
    r'$\lambda=\dfrac{v}{f}=\dfrac{2.4}{16}=0.15$ m $=15$ cm。%s cm 是誤用 $v\times f$；%s cm 是誤用 $f/v$；1.5 cm 是單位換算錯誤（0.15 m 不是 1.5 cm）。' % (sf(v * f, 2), sf(f / v, 2)),
    r'$\lambda=\dfrac{v}{f}=\dfrac{2.4}{16}=0.15$ m $=15$ cm. %s cm comes from wrongly using $v\times f$; %s cm comes from using $f/v$; 1.5 cm is a unit conversion error (0.15 m is not 1.5 cm).' % (sf(v * f, 2), sf(f / v, 2))))
assert sf(lam * 100, 2) == '15' and sf(lam * 10, 2) == '1.5'

# ---- MC9 易：頻率單位
Q.append(mc(1,
    r'頻率的單位赫茲（Hz）等於下列哪一個單位？',
    r'The unit of frequency, hertz (Hz), is equivalent to which of the following units?',
    r's$^{-1}$', ['s', r'm s$^{-1}$', r'm$^{-1}$'],
    r'頻率是每秒的全振動次數，$f=\dfrac{1}{T}$，所以 1 Hz $=1$ s$^{-1}$。s 是周期的單位，m s$^{-1}$ 是波速的單位，m$^{-1}$ 是 $\dfrac{1}{\lambda}$ 的單位。',
    r'Frequency is the number of complete oscillations per second, $f=\dfrac{1}{T}$, so 1 Hz $=1$ s$^{-1}$. s is the unit of period, m s$^{-1}$ is the unit of wave speed, and m$^{-1}$ is the unit of $\dfrac{1}{\lambda}$.'))

# ---- MC10 易：由波源決定
Q.append(mc(1,
    r'一列波由一種介質傳入另一種介質。下列哪一個物理量只由波源決定，因此保持不變？',
    r'A wave passes from one medium into another. Which of the following quantities is determined only by the source and therefore remains unchanged?',
    ('頻率', 'frequency'), [('波速', 'wave speed'), ('波長', 'wavelength'), ('波速及波長', 'wave speed and wavelength')],
    r'頻率由波源每秒振動的次數決定，進入另一介質後不變。波速由介質決定，會改變；$\lambda=\dfrac{v}{f}$，所以波長亦隨之改變。',
    r'The frequency is fixed by the number of oscillations of the source per second, so it does not change in the new medium. The wave speed depends on the medium and changes; since $\lambda=\dfrac{v}{f}$, the wavelength changes too.'))

# ---- MC11 中：水波槽，第 1 至第 9 條波峰
d, f = 20.0, 12
lam = d / 8
v = lam * f / 100
Q.append(mc(2,
    r'在水波槽中，直起波器以 12 Hz 的頻率產生直線水波。下圖顯示從上方看到的波峰，由第 1 條至第 9 條波峰的距離為 20 cm。水波的速率是多少？',
    r'In a ripple tank, a straight dipper produces straight water waves at a frequency of 12 Hz. The figure shows the crests seen from above. The distance from the 1st crest to the 9th crest is 20 cm. What is the speed of the water waves?',
    ms(v, n=2), [ms(20 / 9 * 12 / 100, n=2), ms(0.20 * 12, n=2), ms(20 / 10 * 12 / 100, n=2)],
    r'9 條波峰之間有 8 個波長：$\lambda=\dfrac{20}{8}=2.5$ cm $=0.025$ m，$v=f\lambda=12\times0.025=%s$ m s$^{-1}$。0.27 m s$^{-1}$ 是誤把 20 cm 除以 9；0.24 m s$^{-1}$ 是除以 10；2.4 m s$^{-1}$ 是誤把 20 cm 當作一個波長。' % sf(v, 2),
    r'There are 8 wavelengths between 9 crests: $\lambda=\dfrac{20}{8}=2.5$ cm $=0.025$ m, $v=f\lambda=12\times0.025=%s$ m s$^{-1}$. 0.27 m s$^{-1}$ comes from dividing 20 cm by 9; 0.24 m s$^{-1}$ from dividing by 10; 2.4 m s$^{-1}$ from taking 20 cm as one wavelength.' % sf(v, 2),
    **figs(lambda L: tank(L, n=9, gap=0.55, lab='20 cm'))))
assert sf(v, 2) == '0.30'

# ---- MC12 易：求周期
v, lam = 1.5, 0.30
T = lam / v
Q.append(mc(1,
    r'一列沿彈簧傳播的波的速率為 1.5 m s$^{-1}$，波長為 30 cm。這列波的周期是多少？',
    r'A wave travels along a spring at a speed of 1.5 m s$^{-1}$. Its wavelength is 30 cm. What is the period of the wave?',
    '0.20 s', ['5.0 s', '0.45 s', '20 s'],
    r'$T=\dfrac{\lambda}{v}=\dfrac{0.30}{1.5}=0.20$ s。5.0 s 是誤用 $\dfrac{v}{\lambda}$（這是頻率的數值）；0.45 s 是誤用 $v\lambda$；20 s 是沒有把 30 cm 化為 m。',
    r'$T=\dfrac{\lambda}{v}=\dfrac{0.30}{1.5}=0.20$ s. 5.0 s comes from using $\dfrac{v}{\lambda}$ (this is the value of the frequency); 0.45 s from using $v\lambda$; 20 s from not changing 30 cm into m.'))
assert sf(T, 2) == '0.20'

# ---- MC13 中：最高點到平衡位置 25 ms
T = 4 * 25e-3
f = 1 / T
Q.append(mc(2,
    r'一列橫波沿繩傳播。繩上一個粒子由最高點移動到平衡位置需時 25 ms。這列波的頻率是多少？',
    r'A transverse wave travels along a rope. A particle on the rope takes 25 ms to move from its highest point to its equilibrium position. What is the frequency of the wave?',
    '%s Hz' % sf(f, 2), ['40 Hz', '20 Hz', '0.010 Hz'],
    r'由最高點到平衡位置是四分之一個周期：$T=4\times25=100$ ms $=0.100$ s，$f=\dfrac{1}{0.100}=10$ Hz。40 Hz 是把 25 ms 當作周期；20 Hz 是把 25 ms 當作半個周期；0.010 Hz 是沒有把 ms 化為 s。',
    r'From the highest point to the equilibrium position is a quarter of a period: $T=4\times25=100$ ms $=0.100$ s, $f=\dfrac{1}{0.100}=10$ Hz. 40 Hz comes from taking 25 ms as the period; 20 Hz from taking 25 ms as half a period; 0.010 Hz from not changing ms into s.'))
assert sf(f, 2) == '10'

# ---- MC14 易：同一條繩上兩列波必定相同的量
Q.append(mc(1,
    r'在同一條拉緊的繩上（張力不變）先後產生兩列頻率不同的橫波。對這兩列波來說，下列哪些物理量必定相同？\\(1) 波速\\(2) 波長\\(3) 頻率',
    r'Two transverse waves of different frequencies are produced, one after the other, on the same stretched rope (the tension is unchanged). Which of the following quantities must be the same for the two waves?\\(1) wave speed\\(2) wavelength\\(3) frequency',
    st('1'), [st('2'), st('12'), st('13')],
    r'波速只由介質決定，同一條繩、張力不變，所以波速相同。頻率不同，由 $\lambda=\dfrac{v}{f}$，波長亦不同。',
    r'The wave speed depends only on the medium; the rope and its tension are the same, so the wave speed is the same. The frequencies are different, so by $\lambda=\dfrac{v}{f}$ the wavelengths are also different.'))

# ---- MC15 易：彈簧上的縱波，推拉距離加大
Q.append(mc(1,
    r'一名學生以固定的快慢把一條長彈簧的一端來回推拉，在彈簧上產生縱波。然後他把手推拉的距離加大，推拉的快慢不變。與之前比較，下列哪些量保持不變？\\(1) 相鄰兩個密部中心之間的距離\\(2) 一個密部由彈簧一端傳到另一端所需的時間\\(3) 每秒經過彈簧上某一點的密部數目',
    r'A student pushes and pulls one end of a long slinky spring back and forth at a fixed rate, producing a longitudinal wave on the spring. He then pushes and pulls his hand through a larger distance, keeping the rate unchanged. Compared with before, which of the following quantities remain unchanged?\\(1) the distance between adjacent centres of compression\\(2) the time taken for a compression to travel from one end of the spring to the other\\(3) the number of compressions passing a point on the spring per second',
    st('123'), [st('3'), st('23'), st('13')],
    r'推拉的距離加大只增加振幅。(1) 是波長，(2) 由波速決定，(3) 是頻率。波速由彈簧決定，不變，所以 (2) 不變；推拉的快慢不變，頻率不變，所以 (3) 不變；$\lambda=\dfrac{v}{f}$，所以 (1) 亦不變。',
    r'Pushing and pulling through a larger distance only increases the amplitude. (1) is the wavelength, (2) depends on the wave speed and (3) is the frequency. The wave speed depends on the spring and is unchanged, so (2) is unchanged; the rate is unchanged, so the frequency and hence (3) are unchanged; $\lambda=\dfrac{v}{f}$, so (1) is also unchanged.'))

# ---- MC16 易：kHz 聲波求波長
f, v = 1.7e3, 340
lam = v / f
Q.append(mc(1,
    r'一個蜂鳴器發出頻率為 1.7 kHz 的聲音。若聲音在空氣中的速率為 340 m s$^{-1}$，聲音在空氣中的波長是多少？',
    r'A buzzer emits a sound of frequency 1.7 kHz. If the speed of sound in air is 340 m s$^{-1}$, what is the wavelength of the sound in air?',
    '20 cm', ['0.20 cm', '5.0 cm', '200 cm'],
    r'$\lambda=\dfrac{v}{f}=\dfrac{340}{1.7\times10^{3}}=0.20$ m $=20$ cm。200 cm 是沒有把 kHz 化為 Hz（$340\div1.7=200$ m，再錯當作 cm）；0.20 cm 是 m 與 cm 換算錯誤；5.0 cm 是誤用 $f/v$。',
    r'$\lambda=\dfrac{v}{f}=\dfrac{340}{1.7\times10^{3}}=0.20$ m $=20$ cm. 200 cm comes from not changing kHz into Hz ($340\div1.7=200$, then mistaken as cm); 0.20 cm is an m–cm conversion error; 5.0 cm comes from using $f/v$.'))
assert sf(lam, 2) == '0.20'

# ---- MC17 中：同一條繩，兩列波
fX, lX, lY = 15, 40, 24
fY = fX * lX / lY
Q.append(mc(2,
    r'在一條拉緊的弦線上先後產生兩列橫波 X 和 Y，弦線的張力保持不變。X 的頻率為 15 Hz，波長為 40 cm；Y 的波長為 24 cm。Y 的頻率是多少？',
    r'Two transverse waves X and Y are produced, one after the other, on a stretched string. The tension of the string is unchanged. X has a frequency of 15 Hz and a wavelength of 40 cm; Y has a wavelength of 24 cm. What is the frequency of Y?',
    '%s Hz' % sf(fY, 2), ['%s Hz' % sf(fX * lY / lX, 2), '15 Hz', '0.60 Hz'],
    r'波速相同：$v=15\times0.40=6.0$ m s$^{-1}$，$f_Y=\dfrac{6.0}{0.24}=25$ Hz。9.0 Hz 是誤以為頻率與波長成正比；15 Hz 是誤以為頻率不變；0.60 Hz 只是兩個波長之比。',
    r'The wave speed is the same: $v=15\times0.40=6.0$ m s$^{-1}$, $f_Y=\dfrac{6.0}{0.24}=25$ Hz. 9.0 Hz comes from taking frequency to be proportional to wavelength; 15 Hz from assuming the frequency is unchanged; 0.60 Hz is just the ratio of the two wavelengths.'))
assert sf(fY, 2) == '25'

# ---- MC18 中：兩條繩相接
vA, lA, vB = 4.0, 0.50, 2.4
fB = vA / lA
lB = vB / fB
Q.append(mc(2,
    r'一條輕繩 A 與一條重繩 B 相接。一列頻率固定的橫波由 A 傳入 B。波在 A 中的速率為 4.0 m s$^{-1}$，波長為 0.50 m；在 B 中的速率為 2.4 m s$^{-1}$。波在 B 中的頻率和波長分別是多少？',
    r'A light rope A is joined to a heavy rope B. A transverse wave of fixed frequency passes from A into B. In A the wave speed is 4.0 m s$^{-1}$ and the wavelength is 0.50 m; in B the wave speed is 2.4 m s$^{-1}$. What are the frequency and the wavelength of the wave in B?',
    ('頻率 8.0 Hz，波長 0.30 m', 'frequency 8.0 Hz, wavelength 0.30 m'),
    [('頻率 4.8 Hz，波長 0.50 m', 'frequency 4.8 Hz, wavelength 0.50 m'),
     ('頻率 8.0 Hz，波長 0.83 m', 'frequency 8.0 Hz, wavelength 0.83 m'),
     ('頻率 4.8 Hz，波長 0.30 m', 'frequency 4.8 Hz, wavelength 0.30 m')],
    r'頻率由波源決定，不變：$f=\dfrac{4.0}{0.50}=8.0$ Hz；$\lambda_B=\dfrac{2.4}{8.0}=%s$ m。4.8 Hz 是誤以為波長不變而頻率改變；0.83 m 是把比例倒轉（$0.50\times\dfrac{4.0}{2.4}$）。' % sf(lB, 2),
    r'The frequency is fixed by the source and does not change: $f=\dfrac{4.0}{0.50}=8.0$ Hz; $\lambda_B=\dfrac{2.4}{8.0}=%s$ m. 4.8 Hz comes from assuming the wavelength stays the same and the frequency changes; 0.83 m comes from inverting the ratio ($0.50\times\dfrac{4.0}{2.4}$).' % sf(lB, 2)))
assert sf(lB, 2) == '0.30' and sf(0.50 * 4 / 2.4, 2) == '0.83'

# ---- MC19 中：位移–距離圖（方格），x 以 cm
f = 25
lam = 0.16
v = f * lam
_dx = lambda L: grid(L, 20, 4, [(0, '0'), (4, '8'), (8, '16'), (12, '24'), (16, '32')],
                     [(4, '4'), (2, '2'), (-2, '$-2$'), (-4, '$-4$')], W[L]['dist_cm'], wave_f(8, 3), sq=0.4)
Q.append(mc(2,
    r'頻率為 25 Hz 的振動器在一條長繩上產生一列橫波。下圖是該波在某一時刻的位移–距離關係線圖。這列波的波速是多少？',
    r'A vibrator of frequency 25 Hz produces a transverse wave on a long rope. The figure is the displacement–distance graph of the wave at a certain instant. What is the wave speed?',
    ms(v, n=2), [ms(f * 0.08, n=2), ms(f * 16, n=2), ms(f * 0.03, n=2)],
    r'由圖，相鄰兩個波峰相距 16 cm，$\lambda=0.16$ m，$v=f\lambda=25\times0.16=%s$ m s$^{-1}$。2.0 m s$^{-1}$ 是誤把波峰至相鄰波谷（8 cm）當作波長；400 m s$^{-1}$ 是沒有把 cm 化為 m；0.75 m s$^{-1}$ 是誤用振幅 3 cm。' % sf(v, 2),
    r'From the graph, two adjacent crests are 16 cm apart, so $\lambda=0.16$ m and $v=f\lambda=25\times0.16=%s$ m s$^{-1}$. 2.0 m s$^{-1}$ comes from taking crest-to-adjacent-trough (8 cm) as the wavelength; 400 m s$^{-1}$ from not changing cm into m; 0.75 m s$^{-1}$ from using the amplitude 3 cm.' % sf(v, 2),
    **figs(_dx)))
assert sf(v, 2) == '4.0'

# ---- MC20 中：位移–時間圖（ms）
T = 8e-3
lam = 1.2
v = lam / T
_dt = lambda L: grid(L, 20, 4, [(0, '0'), (4, '4'), (8, '8'), (12, '12'), (16, '16')],
                     [(4, '2'), (2, '1'), (-2, '$-1$'), (-4, '$-2$')], W[L]['time_ms'], wave_f(8, 3), sq=0.4)
Q.append(mc(2,
    r'一列波長為 1.2 m 的橫波沿一條拉緊的金屬線傳播。下圖是金屬線上一個粒子的位移–時間關係線圖。這列波的波速是多少？',
    r'A transverse wave of wavelength 1.2 m travels along a stretched metal wire. The figure is the displacement–time graph of a particle on the wire. What is the wave speed?',
    ms(v), [ms(1.2 / 8), ms(1.2 / 4e-3), ms(1.2 * 8, n=2)],
    r'由圖，周期 $T=8$ ms $=0.008$ s，$v=\dfrac{\lambda}{T}=\dfrac{1.2}{0.008}=%s$ m s$^{-1}$。0.150 m s$^{-1}$ 是沒有把 ms 化為 s；300 m s$^{-1}$ 是誤把半個周期（4 ms）當作周期；9.6 m s$^{-1}$ 是誤把 $\lambda$ 乘以 $T$。' % sf(v),
    r'From the graph, the period is $T=8$ ms $=0.008$ s, so $v=\dfrac{\lambda}{T}=\dfrac{1.2}{0.008}=%s$ m s$^{-1}$. 0.150 m s$^{-1}$ comes from not changing ms into s; 300 m s$^{-1}$ from taking half a period (4 ms) as the period; 9.6 m s$^{-1}$ from multiplying $\lambda$ by $T$.' % sf(v),
    **figs(_dt)))
assert sf(v) == '150'

# ---- MC21 中：判斷題
Q.append(mc(2,
    r'一列水波的頻率為 50 Hz，波長為 8.0 cm。下列哪些陳述是正確的？\\(1) 波速為 4.0 m s$^{-1}$。\\(2) 周期為 20 ms。\\(3) 水面上一個粒子在一個周期內向前移動 8.0 cm。',
    r'A water wave has a frequency of 50 Hz and a wavelength of 8.0 cm. Which of the following statements are correct?\\(1) The wave speed is 4.0 m s$^{-1}$.\\(2) The period is 20 ms.\\(3) A particle on the water surface moves forward by 8.0 cm in one period.',
    st('12'), [st('1'), st('23'), st('123')],
    r'(1) $v=50\times0.080=4.0$ m s$^{-1}$，正確。(2) $T=\dfrac{1}{50}=0.020$ s $=20$ ms，正確。(3) 錯：粒子只在平衡位置附近振動，不會隨波前進；在一個周期內向前移動一個波長的是波形。',
    r'(1) $v=50\times0.080=4.0$ m s$^{-1}$, correct. (2) $T=\dfrac{1}{50}=0.020$ s $=20$ ms, correct. (3) Wrong: the particle only oscillates about its equilibrium position and does not travel with the wave; it is the waveform that moves forward by one wavelength in one period.'))

# ---- MC22 中：第 1 至第 5 條波峰（cm s^-1）
d, f = 18, 6.0
lam = d / 4
v = lam * f
Q.append(mc(2,
    r'一個以 6.0 Hz 振動的直起波器在水波槽中產生直線水波。從上方看，第 1 條波峰至第 5 條波峰相距 18 cm。水波的速率是多少？',
    r'A straight dipper vibrating at 6.0 Hz produces straight water waves in a ripple tank. Seen from above, the 1st crest and the 5th crest are 18 cm apart. What is the speed of the water waves?',
    ms(v, CMS, 2), [ms(18 / 5 * 6, CMS, 2), ms(18 * 6, CMS), ms(4.5 / 6, CMS, 2)],
    r'5 條波峰之間有 4 個波長：$\lambda=\dfrac{18}{4}=4.5$ cm，$v=f\lambda=6.0\times4.5=%s$ cm s$^{-1}$。22 cm s$^{-1}$ 是誤把 18 cm 除以 5；108 cm s$^{-1}$ 是把 18 cm 當作一個波長；0.75 cm s$^{-1}$ 是誤用 $\lambda/f$。' % sf(v, 2),
    r'There are 4 wavelengths between 5 crests: $\lambda=\dfrac{18}{4}=4.5$ cm, $v=f\lambda=6.0\times4.5=%s$ cm s$^{-1}$. 22 cm s$^{-1}$ comes from dividing 18 cm by 5; 108 cm s$^{-1}$ from taking 18 cm as one wavelength; 0.75 cm s$^{-1}$ from using $\lambda/f$.' % sf(v, 2)))
assert sf(v, 2) == '27'

# ---- MC23 易：弦線 400 Hz
v, f = 240, 400
lam = v / f
Q.append(mc(1,
    r'一條結他弦線以 400 Hz 的頻率振動，弦線上的橫波以 240 m s$^{-1}$ 的速率傳播。弦線上的波的波長是多少？',
    r'A guitar string vibrates at a frequency of 400 Hz. Transverse waves travel along the string at 240 m s$^{-1}$. What is the wavelength of the waves on the string?',
    '0.60 m', ['1.7 m', r'$9.6\times10^{4}$ m', '0.060 m'],
    r'$\lambda=\dfrac{v}{f}=\dfrac{240}{400}=0.60$ m。1.7 m 是誤用 $f/v$ 的倒數關係（$400\div240$）；$9.6\times10^{4}$ m 是誤用 $vf$；0.060 m 是小數點位置錯誤。',
    r'$\lambda=\dfrac{v}{f}=\dfrac{240}{400}=0.60$ m. 1.7 m comes from using $400\div240$; $9.6\times10^{4}$ m from using $vf$; 0.060 m is a decimal-point error.'))

# ---- MC24 中：0.50 s 內 3 次振動
f = 3 / 0.50
lam = 0.20
v = f * lam
Q.append(mc(2,
    r'海邊一個浮標在 0.50 s 內完成 3 次全振動，相鄰兩個波峰相距 20 cm。水波的速率是多少？',
    r'A float near the shore makes 3 complete oscillations in 0.50 s. Two adjacent crests are 20 cm apart. What is the speed of the water waves?',
    ms(v, n=2), [ms(0.20 / 0.50, n=2), ms(0.20 * 3, n=2), ms(20 * 6, n=3)],
    r'$f=\dfrac{3}{0.50}=6.0$ Hz，$v=f\lambda=6.0\times0.20=%s$ m s$^{-1}$。0.40 m s$^{-1}$ 是誤把 0.50 s 當作周期；0.60 m s$^{-1}$ 是誤把 3 當作頻率；120 m s$^{-1}$ 是沒有把 cm 化為 m。' % sf(v, 2),
    r'$f=\dfrac{3}{0.50}=6.0$ Hz, $v=f\lambda=6.0\times0.20=%s$ m s$^{-1}$. 0.40 m s$^{-1}$ comes from taking 0.50 s as the period; 0.60 m s$^{-1}$ from taking 3 as the frequency; 120 m s$^{-1}$ from not changing cm into m.' % sf(v, 2)))

# ---- MC25 中：頻率 10 → 15 Hz
l2 = 36 * 10 / 15
Q.append(mc(2,
    r'一個振動器以 10 Hz 在一條繩上產生波長為 36 cm 的橫波。把頻率調高至 15 Hz，繩的張力不變。新的波長是多少？',
    r'A vibrator produces transverse waves of wavelength 36 cm on a rope at 10 Hz. The frequency is increased to 15 Hz with the tension of the rope unchanged. What is the new wavelength?',
    '%s cm' % sf(l2, 2), ['54 cm', '36 cm', '18 cm'],
    r'波速不變：$v=10\times0.36=3.6$ m s$^{-1}$，$\lambda=\dfrac{3.6}{15}=0.24$ m $=24$ cm。54 cm 是誤以為波長與頻率成正比；36 cm 是誤以為波長不變；18 cm 是誤以為頻率增加波長便減半。',
    r'The wave speed is unchanged: $v=10\times0.36=3.6$ m s$^{-1}$, $\lambda=\dfrac{3.6}{15}=0.24$ m $=24$ cm. 54 cm comes from taking wavelength to be proportional to frequency; 36 cm from assuming the wavelength is unchanged; 18 cm from thinking that any increase in frequency halves the wavelength.'))
assert sf(l2, 2) == '24'

# ---- MC26 中：張力增加，波速 ×1.5
l2 = 40 * 1.5
Q.append(mc(2,
    r'一條繩上有一列波長為 40 cm 的橫波。把繩拉得更緊，使波速增至原來的 1.5 倍，而振動器的頻率不變。新的波長是多少？',
    r'A transverse wave of wavelength 40 cm travels on a rope. The rope is pulled tighter so that the wave speed becomes 1.5 times the original value, while the frequency of the vibrator is unchanged. What is the new wavelength?',
    '60 cm', ['%s cm' % sf(40 / 1.5, 2), '40 cm', '90 cm'],
    r'頻率不變，$\lambda=\dfrac{v}{f}\propto v$：新波長 $=1.5\times40=60$ cm。27 cm 是誤以為波長與波速成反比；40 cm 是誤以為波長不變；90 cm 是乘了兩次 1.5。',
    r'The frequency is unchanged, so $\lambda=\dfrac{v}{f}\propto v$: new wavelength $=1.5\times40=60$ cm. 27 cm comes from taking wavelength to be inversely proportional to speed; 40 cm from assuming no change; 90 cm from multiplying by 1.5 twice.'))

# ---- MC27 中：波峰走過 4.8 m 繩所需時間
f, lam, Lr = 2.5, 0.80, 4.8
v = f * lam
t = Lr / v
Q.append(mc(2,
    r'一名學生以 2.5 Hz 的頻率擺動一條長 4.8 m 的繩的一端，產生波長為 0.80 m 的橫波。一個波峰由繩的一端傳到另一端需時多少？',
    r'A student shakes one end of a 4.8 m long rope at a frequency of 2.5 Hz, producing transverse waves of wavelength 0.80 m. How long does a crest take to travel from one end of the rope to the other?',
    '%s s' % sf(t, 2), ['9.6 s', '6.0 s', '1.9 s'],
    r'$v=f\lambda=2.5\times0.80=2.0$ m s$^{-1}$，$t=\dfrac{4.8}{2.0}=2.4$ s。9.6 s 是誤用 $4.8\times2.0$；6.0 s 是 $4.8\div0.80$，只是繩上的波數；1.9 s 是誤用 $4.8\div2.5$。',
    r'$v=f\lambda=2.5\times0.80=2.0$ m s$^{-1}$, $t=\dfrac{4.8}{2.0}=2.4$ s. 9.6 s comes from $4.8\times2.0$; 6.0 s is $4.8\div0.80$, which is only the number of waves on the rope; 1.9 s comes from $4.8\div2.5$.'))
assert sf(t, 2) == '2.4'

# ---- MC28 中：金屬線上的完整波數（kHz）
v, f, Lw = 180, 1.2e3, 0.90
lam = v / f
n = Lw / lam
Q.append(mc(2,
    r'橫波以 180 m s$^{-1}$ 的速率沿一條金屬線傳播，波的頻率為 1.2 kHz。在長 0.90 m 的一段金屬線上有多少個完整的波？',
    r'Transverse waves travel along a metal wire at 180 m s$^{-1}$. The frequency of the waves is 1.2 kHz. How many complete waves are there on a 0.90 m length of the wire?',
    '6', ['3', '12', '0.0060'],
    r'$\lambda=\dfrac{180}{1.2\times10^{3}}=0.15$ m，波數 $=\dfrac{0.90}{0.15}=6$。12 是誤把半個波長（波峰至相鄰波谷）當作一個波長；3 是誤把波長當作 0.30 m；0.0060 是沒有把 kHz 化為 Hz（$\lambda=150$ m）。',
    r'$\lambda=\dfrac{180}{1.2\times10^{3}}=0.15$ m, number of waves $=\dfrac{0.90}{0.15}=6$. 12 comes from taking half a wavelength (crest to adjacent trough) as one wavelength; 3 from taking the wavelength as 0.30 m; 0.0060 from not changing kHz into Hz ($\lambda=150$ m).'))
assert near(n, 6)

# ---- MC29 中：通過平衡位置 20 次
f = 20 / 2 / 4.0
Q.append(mc(2,
    r'一列橫波沿繩傳播。繩上一個粒子在 4.0 s 內通過平衡位置 20 次。這列波的頻率是多少？',
    r'A transverse wave travels along a rope. A particle on the rope passes through its equilibrium position 20 times in 4.0 s. What is the frequency of the wave?',
    '2.5 Hz', ['5.0 Hz', '0.40 Hz', '0.20 Hz'],
    r'在每次全振動中，粒子通過平衡位置兩次，所以 4.0 s 內有 10 次全振動：$f=\dfrac{10}{4.0}=2.5$ Hz。5.0 Hz 是把每次通過平衡位置都當作一次全振動；0.40 Hz 是周期的數值；0.20 Hz 是 $4.0\div20$。',
    r'In each complete oscillation the particle passes through the equilibrium position twice, so there are 10 complete oscillations in 4.0 s: $f=\dfrac{10}{4.0}=2.5$ Hz. 5.0 Hz comes from counting each pass as one complete oscillation; 0.40 Hz is the value of the period; 0.20 Hz is $4.0\div20$.'))
assert near(f, 2.5)

# ---- MC30 中：波峰至相鄰波谷 15 cm，周期 60 ms
lam, T = 0.30, 60e-3
v = lam / T
Q.append(mc(2,
    r'一列橫波沿繩傳播。一個波峰與相鄰波谷之間的水平距離為 15 cm，波的周期為 60 ms。這列波的波速是多少？',
    r'A transverse wave travels along a rope. The horizontal distance between a crest and the adjacent trough is 15 cm, and the period of the wave is 60 ms. What is the wave speed?',
    ms(v, n=2), [ms(0.15 / 0.060, n=2), ms(0.30 / 60, n=2), ms(0.30 * 60, n=2)],
    r'$\lambda=2\times15=30$ cm $=0.30$ m，$v=\dfrac{\lambda}{T}=\dfrac{0.30}{0.060}=%s$ m s$^{-1}$。2.5 m s$^{-1}$ 是誤把 15 cm 當作波長；0.0050 m s$^{-1}$ 是沒有把 ms 化為 s；18 m s$^{-1}$ 是誤用 $\lambda\times T$。' % sf(v, 2),
    r'$\lambda=2\times15=30$ cm $=0.30$ m, $v=\dfrac{\lambda}{T}=\dfrac{0.30}{0.060}=%s$ m s$^{-1}$. 2.5 m s$^{-1}$ comes from taking 15 cm as the wavelength; 0.0050 m s$^{-1}$ from not changing ms into s; 18 m s$^{-1}$ from using $\lambda\times T$.' % sf(v, 2)))
assert sf(v, 2) == '5.0'

# ---- MC31 中：λ 對 1/f 的線圖斜率
Q.append(mc(2,
    r'一名學生改變振動器的頻率 $f$，量度同一條拉緊的繩上橫波的波長 $\lambda$，然後繪畫 $\lambda$ 對 $\dfrac{1}{f}$ 的線圖，得出一條通過原點的直線。這條直線的斜率代表甚麼？',
    r'A student changes the frequency $f$ of a vibrator and measures the wavelength $\lambda$ of the transverse waves on the same stretched rope. He then plots a graph of $\lambda$ against $\dfrac{1}{f}$ and obtains a straight line through the origin. What does the slope of the line represent?',
    ('波速', 'the wave speed'), [('周期', 'the period'), ('振幅', 'the amplitude'), ('波速的倒數', 'the reciprocal of the wave speed')],
    r'$\lambda=v\times\dfrac{1}{f}$，與 $y=mx$ 比較，斜率 $m=v$。周期是 $\dfrac{1}{f}$，即橫軸的量，不是斜率；若繪畫 $\dfrac{1}{f}$ 對 $\lambda$，斜率才是 $\dfrac{1}{v}$。',
    r'$\lambda=v\times\dfrac{1}{f}$. Comparing with $y=mx$, the slope $m=v$. The period is $\dfrac{1}{f}$, which is the quantity on the horizontal axis, not the slope; the slope would be $\dfrac{1}{v}$ only if $\dfrac{1}{f}$ were plotted against $\lambda$.'))

# ---- MC32 中：同一介質兩列波
Q.append(mc(2,
    r'兩列水波 P 和 Q 在同一個水深均勻的水波槽中傳播。P 的頻率是 Q 的兩倍。下列哪些陳述是正確的？\\(1) P 的波長是 Q 的一半。\\(2) P 和 Q 的波速相同。\\(3) P 的周期是 Q 的兩倍。',
    r'Two water waves P and Q travel in the same ripple tank of uniform depth. The frequency of P is twice that of Q. Which of the following statements are correct?\\(1) The wavelength of P is half that of Q.\\(2) P and Q have the same wave speed.\\(3) The period of P is twice that of Q.',
    st('12'), [st('2'), st('13'), st('123')],
    r'同一介質，波速相同，(2) 正確；$\lambda=\dfrac{v}{f}$，頻率加倍則波長減半，(1) 正確；$T=\dfrac{1}{f}$，P 的周期是 Q 的一半，(3) 錯。',
    r'In the same medium the wave speed is the same, so (2) is correct; $\lambda=\dfrac{v}{f}$, so doubling the frequency halves the wavelength, (1) is correct; $T=\dfrac{1}{f}$, so the period of P is half that of Q, (3) is wrong.'))

# ---- MC33 中：水波進入淺水區（cm s^-1）
v1, l1, v2 = 20, 2.5, 12
f = v1 / l1
l2 = v2 / f
Q.append(mc(2,
    r'一列直線水波在水波槽的深水區中以 20 cm s$^{-1}$ 的速率傳播，波長為 2.5 cm。水波垂直進入淺水區後，速率變為 12 cm s$^{-1}$。水波在淺水區的波長是多少？',
    r'Straight water waves travel in the deep region of a ripple tank at 20 cm s$^{-1}$ with a wavelength of 2.5 cm. After entering the shallow region at right angles, their speed becomes 12 cm s$^{-1}$. What is the wavelength in the shallow region?',
    '1.5 cm', ['2.5 cm', '4.2 cm', '0.60 cm'],
    r'頻率不變：$f=\dfrac{20}{2.5}=8.0$ Hz，$\lambda=\dfrac{12}{8.0}=1.5$ cm。2.5 cm 是誤以為波長不變；4.2 cm 是把比例倒轉（$2.5\times\dfrac{20}{12}$）；0.60 cm 只是兩個速率之比。',
    r'The frequency is unchanged: $f=\dfrac{20}{2.5}=8.0$ Hz, $\lambda=\dfrac{12}{8.0}=1.5$ cm. 2.5 cm comes from assuming the wavelength is unchanged; 4.2 cm from inverting the ratio ($2.5\times\dfrac{20}{12}$); 0.60 cm is just the ratio of the two speeds.'))
assert sf(l2, 2) == '1.5' and sf(2.5 * 20 / 12, 2) == '4.2'

# ---- MC34 中：圖中 P（波峰）至 Q（波谷）54 cm
f = 20
lam = 0.54 / 1.5
v = f * lam
Q.append(mc(2,
    r'頻率為 20 Hz 的振動器在一條繩上產生橫波。下圖顯示某一時刻繩的形狀，P 位於一個波峰，Q 位於一個波谷，P 與 Q 的水平距離為 54 cm。這列波的波速是多少？',
    r'A vibrator of frequency 20 Hz produces transverse waves on a rope. The figure shows the shape of the rope at a certain instant. P is at a crest and Q is at a trough. The horizontal distance between P and Q is 54 cm. What is the wave speed?',
    ms(v, n=2), [ms(20 * 0.54, n=3), ms(20 * 0.27, n=2), ms(20 * 1.08, n=3)],
    r'由圖，P 至 Q 是 1.5 個波長：$\lambda=\dfrac{54}{1.5}=36$ cm，$v=20\times0.36=%s$ m s$^{-1}$。10.8 m s$^{-1}$ 是把 54 cm 當作一個波長；5.4 m s$^{-1}$ 是把 54 cm 當作兩個波長；21.6 m s$^{-1}$ 是把 54 cm 當作半個波長。' % sf(v, 2),
    r'From the figure, P to Q is 1.5 wavelengths: $\lambda=\dfrac{54}{1.5}=36$ cm, $v=20\times0.36=%s$ m s$^{-1}$. 10.8 m s$^{-1}$ comes from taking 54 cm as one wavelength; 5.4 m s$^{-1}$ from taking it as two wavelengths; 21.6 m s$^{-1}$ from taking it as half a wavelength.' % sf(v, 2),
    **figs(lambda L: rope(L, cycles=2.0, lam=2.4, A=0.6, dims=[('h', 0.6, 4.2, -1.05, '54 cm')],
                          pts=[(0.6, 'P', 'above'), (4.2, 'Q', 'below')]))))
assert sf(v, 2) == '7.2'

# ---- MC35 中：+A 到 −A 15 ms
T = 30e-3
v = 0.24 / T
Q.append(mc(2,
    r'一列波長為 0.24 m 的橫波沿一條弦線傳播。弦線上一個粒子的位移由 $+A$ 變為 $-A$ 需時 15 ms，其中 $A$ 是振幅。這列波的波速是多少？',
    r'A transverse wave of wavelength 0.24 m travels along a string. A particle on the string takes 15 ms for its displacement to change from $+A$ to $-A$, where $A$ is the amplitude. What is the wave speed?',
    ms(v, n=2), [ms(0.24 / 0.015, n=2), ms(0.24 / 0.060, n=2), ms(0.24 / 30, n=2)],
    r'由 $+A$ 至 $-A$ 是半個周期：$T=30$ ms $=0.030$ s，$v=\dfrac{0.24}{0.030}=%s$ m s$^{-1}$。16 m s$^{-1}$ 是把 15 ms 當作周期；4.0 m s$^{-1}$ 是把 15 ms 當作四分之一個周期；0.0080 m s$^{-1}$ 是沒有把 ms 化為 s。' % sf(v, 2),
    r'From $+A$ to $-A$ is half a period: $T=30$ ms $=0.030$ s, $v=\dfrac{0.24}{0.030}=%s$ m s$^{-1}$. 16 m s$^{-1}$ comes from taking 15 ms as the period; 4.0 m s$^{-1}$ from taking 15 ms as a quarter of a period; 0.0080 m s$^{-1}$ from not changing ms into s.' % sf(v, 2)))
assert sf(v, 2) == '8.0'

# ---- MC36 中：兩條弦線同一振動器，波長比
Q.append(mc(2,
    r'同一個振動器同時帶動兩條不同的弦線 X 和 Y。波在 X 上的速率為 6.0 m s$^{-1}$，在 Y 上的速率為 9.0 m s$^{-1}$。X 與 Y 上的波的波長之比 $\lambda_X:\lambda_Y$ 是多少？',
    r'The same vibrator drives two different strings X and Y at the same time. The wave speed on X is 6.0 m s$^{-1}$ and that on Y is 9.0 m s$^{-1}$. What is the ratio of the wavelengths $\lambda_X:\lambda_Y$?',
    '2 : 3', ['3 : 2', '4 : 9', '1 : 1'],
    r'頻率相同，$\lambda=\dfrac{v}{f}\propto v$：$\lambda_X:\lambda_Y=6.0:9.0=2:3$。3 : 2 是誤以為波長與波速成反比；4 : 9 是誤把比例平方；1 : 1 是誤以為波長只由振動器決定。',
    r'The frequency is the same, so $\lambda=\dfrac{v}{f}\propto v$: $\lambda_X:\lambda_Y=6.0:9.0=2:3$. 3 : 2 comes from taking wavelength to be inversely proportional to speed; 4 : 9 from squaring the ratio; 1 : 1 from thinking the wavelength depends only on the vibrator.'))

# ---- MC37 中：彈簧縱波，C1 至 C4
d, f = 1.2, 2.0
lam = d / 3
v = f * lam
Q.append(mc(2,
    r'一名學生以 2.0 Hz 的頻率前後推拉一條長彈簧的一端，產生一列縱波。下圖顯示某一時刻彈簧的情況，C$_1$ 至 C$_4$ 是相鄰的密部中心，C$_1$ 與 C$_4$ 相距 1.2 m。這列波的波速是多少？',
    r'A student pushes and pulls one end of a long spring at a frequency of 2.0 Hz, producing a longitudinal wave. The figure shows the spring at a certain instant. C$_1$ to C$_4$ are the centres of adjacent compressions, and C$_1$ and C$_4$ are 1.2 m apart. What is the wave speed?',
    ms(v, n=2), [ms(2.0 * 0.30, n=2), ms(2.0 * 1.2, n=2), ms(2.0 * 0.60, n=2)],
    r'C$_1$ 至 C$_4$ 有 3 個波長：$\lambda=\dfrac{1.2}{3}=0.40$ m，$v=2.0\times0.40=%s$ m s$^{-1}$。0.60 m s$^{-1}$ 是誤把 1.2 m 除以 4；1.2 m s$^{-1}$ 是除以 2；2.4 m s$^{-1}$ 是把 1.2 m 當作一個波長。' % sf(v, 2),
    r'There are 3 wavelengths from C$_1$ to C$_4$: $\lambda=\dfrac{1.2}{3}=0.40$ m, $v=2.0\times0.40=%s$ m s$^{-1}$. 0.60 m s$^{-1}$ comes from dividing 1.2 m by 4; 1.2 m s$^{-1}$ from dividing by 2; 2.4 m s$^{-1}$ from taking 1.2 m as one wavelength.' % sf(v, 2),
    **figs(lambda L: slinky(L, ncomp=4, lam=2.0, lab='1.2 m', a=1, c=4))))
assert sf(v, 2) == '0.80'

# ---- MC38 中：10 s 內 25 個波經過
f = 25 / 10
v = f * 1.6
Q.append(mc(2,
    r'一名學生站在碼頭上觀察海浪，發現在 10 s 內有 25 個波峰經過一條柱。相鄰兩個波峰相距 1.6 m。海浪的速率是多少？',
    r'A student standing on a pier observes that 25 crests pass a post in 10 s. Two adjacent crests are 1.6 m apart. What is the speed of the waves?',
    ms(v, n=2), [ms(1.6 / 2.5, n=2), ms(25 * 1.6, n=2), ms(10 * 1.6, n=2)],
    r'$f=\dfrac{25}{10}=2.5$ Hz，$v=f\lambda=2.5\times1.6=%s$ m s$^{-1}$。0.64 m s$^{-1}$ 是誤用 $\lambda/f$；40 m s$^{-1}$ 是把 25 當作頻率；16 m s$^{-1}$ 是誤用 $10\times1.6$。' % sf(v, 2),
    r'$f=\dfrac{25}{10}=2.5$ Hz, $v=f\lambda=2.5\times1.6=%s$ m s$^{-1}$. 0.64 m s$^{-1}$ comes from using $\lambda/f$; 40 m s$^{-1}$ from taking 25 as the frequency; 16 m s$^{-1}$ from $10\times1.6$.' % sf(v, 2)))
assert sf(v, 2) == '4.0'

# ---- MC39 中：判斷題（固定的繩）
Q.append(mc(2,
    r'橫波在一條張力固定的繩上傳播。改變振動器的頻率 $f$ 時，下列哪些陳述是正確的？（$\lambda$：波長；$T$：周期；$v$：波速）\\(1) $v$ 與 $f$ 無關。\\(2) $\lambda$ 與 $f$ 成反比。\\(3) $T$ 與 $\lambda$ 成正比。',
    r'Transverse waves travel on a rope of fixed tension. When the frequency $f$ of the vibrator is changed, which of the following statements are correct? ($\lambda$: wavelength; $T$: period; $v$: wave speed)\\(1) $v$ is independent of $f$.\\(2) $\lambda$ is inversely proportional to $f$.\\(3) $T$ is directly proportional to $\lambda$.',
    st('123'), [st('1'), st('12'), st('23')],
    r'(1) 波速由繩決定，正確。(2) $\lambda=\dfrac{v}{f}$，$v$ 不變，正確。(3) $T=\dfrac{1}{f}=\dfrac{\lambda}{v}$，$v$ 不變，所以 $T\propto\lambda$，正確。',
    r'(1) The wave speed depends on the rope, correct. (2) $\lambda=\dfrac{v}{f}$ with $v$ constant, correct. (3) $T=\dfrac{1}{f}=\dfrac{\lambda}{v}$ with $v$ constant, so $T\propto\lambda$, correct.'))

# ---- MC40 中：特定題（長度相同的弦線上的波數）
lX = 2.4 / 3
lY = 1.5 * lX
nY = 2.4 / lY
Q.append(mc(2,
    r'兩條長 2.4 m 的弦線 X 和 Y 由同一個振動器帶動。某一時刻，X 上剛好有 3 個完整的波。波在 Y 上的速率是在 X 上的 1.5 倍。Y 上有多少個完整的波？',
    r'Two strings X and Y, each 2.4 m long, are driven by the same vibrator. At a certain instant there are exactly 3 complete waves on X. The wave speed on Y is 1.5 times that on X. How many complete waves are there on Y?',
    '2', ['4.5', '3', '1.3'],
    r'頻率相同，$\lambda\propto v$：$\lambda_X=\dfrac{2.4}{3}=0.80$ m，$\lambda_Y=1.5\times0.80=1.2$ m，波數 $=\dfrac{2.4}{1.2}=2$。4.5 是誤以為波長變短；3 是誤以為波數不變；1.3 是把 1.5 除了兩次。',
    r'The frequency is the same, so $\lambda\propto v$: $\lambda_X=\dfrac{2.4}{3}=0.80$ m, $\lambda_Y=1.5\times0.80=1.2$ m, number of waves $=\dfrac{2.4}{1.2}=2$. 4.5 comes from thinking the wavelength becomes shorter; 3 from assuming the number of waves is unchanged; 1.3 from dividing by 1.5 twice.'))
assert near(nY, 2)

# ---- MC41 難：頻率增加 4 Hz，波長 60 → 45 cm
# f1(0.60) = (f1+4)(0.45)
f1 = 4 * 0.45 / (0.60 - 0.45)
v = f1 * 0.60
Q.append(mc(3,
    r'在一條張力不變的繩上，振動器的頻率增加 4.0 Hz 後，繩上橫波的波長由 60 cm 減至 45 cm。繩上的波速是多少？',
    r'On a rope of constant tension, when the frequency of the vibrator is increased by 4.0 Hz, the wavelength of the transverse waves on the rope decreases from 60 cm to 45 cm. What is the wave speed on the rope?',
    ms(v, n=2), [ms(4 * 0.15, n=2), ms(4 * 0.60, n=2), ms(f1 * 0.45, n=2)],
    r'波速不變：$f_1(0.60)=(f_1+4.0)(0.45)$，$0.15f_1=1.8$，$f_1=12$ Hz，$v=12\times0.60=%s$ m s$^{-1}$。0.60 m s$^{-1}$ 是誤用 $4.0\times(0.60-0.45)$；2.4 m s$^{-1}$ 是把 4.0 Hz 當作原來的頻率；5.4 m s$^{-1}$ 是把原來的頻率配上新的波長。' % sf(v, 2),
    r'The wave speed is unchanged: $f_1(0.60)=(f_1+4.0)(0.45)$, $0.15f_1=1.8$, $f_1=12$ Hz, $v=12\times0.60=%s$ m s$^{-1}$. 0.60 m s$^{-1}$ comes from $4.0\times(0.60-0.45)$; 2.4 m s$^{-1}$ from taking 4.0 Hz as the original frequency; 5.4 m s$^{-1}$ from pairing the original frequency with the new wavelength.' % sf(v, 2)))
assert near(f1, 12) and sf(v, 2) == '7.2'

# ---- MC42 難：由平衡位置升至波峰 0.15 s
T = 4 * 0.15
v = 2.4 / T
Q.append(mc(3,
    r'一個浮在海面的皮球由平衡位置上升至最高點需時 0.15 s。海浪相鄰兩個波峰相距 2.4 m。海浪的速率是多少？',
    r'A ball floating on the sea takes 0.15 s to rise from its equilibrium position to its highest point. Two adjacent crests of the waves are 2.4 m apart. What is the speed of the waves?',
    ms(v, n=2), [ms(2.4 / 0.15, n=2), ms(2.4 / 0.30, n=2), ms(1.2 / 0.60, n=2)],
    r'由平衡位置至最高點是四分之一個周期：$T=4\times0.15=0.60$ s，$v=\dfrac{2.4}{0.60}=%s$ m s$^{-1}$。16 m s$^{-1}$ 是把 0.15 s 當作周期；8.0 m s$^{-1}$ 是把 0.15 s 當作半個周期；2.0 m s$^{-1}$ 是誤以為波長只有 1.2 m。' % sf(v, 2),
    r'From the equilibrium position to the highest point is a quarter of a period: $T=4\times0.15=0.60$ s, $v=\dfrac{2.4}{0.60}=%s$ m s$^{-1}$. 16 m s$^{-1}$ comes from taking 0.15 s as the period; 8.0 m s$^{-1}$ from taking 0.15 s as half a period; 2.0 m s$^{-1}$ from thinking the wavelength is only 1.2 m.' % sf(v, 2)))
assert sf(v, 2) == '4.0'

# ---- MC43 難：一個波峰與其後第 3 個波谷相距 1.5 m
lam = 1.5 / 2.5
f = 2.4 / lam
Q.append(mc(3,
    r'一列橫波以 2.4 m s$^{-1}$ 的速率沿繩傳播。某一時刻，繩上一個波峰與它前方的第 3 個波谷之間的水平距離為 1.5 m。這列波的頻率是多少？',
    r'A transverse wave travels along a rope at 2.4 m s$^{-1}$. At a certain instant, the horizontal distance between a crest and the 3rd trough in front of it is 1.5 m. What is the frequency of the wave?',
    '%s Hz' % sf(f, 2), ['%s Hz' % sf(2.4 / 0.5, 2), '%s Hz' % sf(2.4 / 0.75, 2), '%s Hz' % sf(2.4 / 1.5, 2)],
    r'波峰至前方第 1、2、3 個波谷分別相距 $0.5\lambda$、$1.5\lambda$、$2.5\lambda$：$\lambda=\dfrac{1.5}{2.5}=0.60$ m，$f=\dfrac{2.4}{0.60}=4.0$ Hz。4.8 Hz 是以為 1.5 m 是 3 個波長；3.2 Hz 是以為是 2 個波長；1.6 Hz 是把 1.5 m 當作一個波長。',
    r'From a crest, the 1st, 2nd and 3rd troughs in front are $0.5\lambda$, $1.5\lambda$ and $2.5\lambda$ away: $\lambda=\dfrac{1.5}{2.5}=0.60$ m, $f=\dfrac{2.4}{0.60}=4.0$ Hz. 4.8 Hz comes from taking 1.5 m as 3 wavelengths; 3.2 Hz from taking it as 2 wavelengths; 1.6 Hz from taking 1.5 m as one wavelength.'))
assert sf(f, 2) == '4.0'

# ---- MC44 難：繩 A (6.0) → 繩 B (4.0)，λ_B = 20 cm
vA, vB, lB = 6.0, 4.0, 0.20
f = vB / lB
lA = vA / f
Q.append(mc(3,
    r'一列橫波由繩 A 傳入繩 B。波在 A 和 B 中的速率分別為 6.0 m s$^{-1}$ 及 4.0 m s$^{-1}$。量得波在 B 中的波長為 20 cm。波在 A 中的波長及頻率分別是多少？',
    r'A transverse wave passes from rope A into rope B. The wave speeds in A and B are 6.0 m s$^{-1}$ and 4.0 m s$^{-1}$ respectively. The wavelength in B is measured to be 20 cm. What are the wavelength and the frequency of the wave in A?',
    ('波長 30 cm，頻率 20 Hz', 'wavelength 30 cm, frequency 20 Hz'),
    [('波長 13 cm，頻率 20 Hz', 'wavelength 13 cm, frequency 20 Hz'),
     ('波長 30 cm，頻率 30 Hz', 'wavelength 30 cm, frequency 30 Hz'),
     ('波長 20 cm，頻率 30 Hz', 'wavelength 20 cm, frequency 30 Hz')],
    r'$f=\dfrac{4.0}{0.20}=20$ Hz，在 A 中頻率不變；$\lambda_A=\dfrac{6.0}{20}=0.30$ m $=30$ cm。13 cm 是把比例倒轉；30 Hz 是誤以為波長不變（$6.0\div0.20$），頻率便改變。',
    r'$f=\dfrac{4.0}{0.20}=20$ Hz, and the frequency is the same in A; $\lambda_A=\dfrac{6.0}{20}=0.30$ m $=30$ cm. 13 cm comes from inverting the ratio; 30 Hz comes from assuming the wavelength is unchanged ($6.0\div0.20$), so that the frequency changes.'))
assert near(lA, 0.30) and sf(0.20 * 4 / 6 * 100, 2) == '13'

# ---- MC45 難：λ 對 T 的關係，求新波長
v = 0.12 / 40e-3
l2 = v / 50
Q.append(mc(3,
    r'一個振動器在一條張力固定的弦線上產生橫波。當振動器的周期為 40 ms 時，波長為 12 cm。若把振動器的頻率改為 50 Hz，波長會變為多少？',
    r'A vibrator produces transverse waves on a string of fixed tension. When the period of the vibrator is 40 ms, the wavelength is 12 cm. If the frequency of the vibrator is changed to 50 Hz, what will the wavelength become?',
    '%s cm' % sf(l2 * 100, 2), ['24 cm', '12 cm', '60 cm'],
    r'$v=\dfrac{\lambda}{T}=\dfrac{0.12}{0.040}=3.0$ m s$^{-1}$，波速不變；$\lambda=\dfrac{3.0}{50}=0.060$ m $=6.0$ cm（原來頻率 25 Hz，頻率加倍，波長減半）。24 cm 是誤以為波長與頻率成正比；12 cm 是誤以為波長不變；60 cm 是單位換算錯誤。',
    r'$v=\dfrac{\lambda}{T}=\dfrac{0.12}{0.040}=3.0$ m s$^{-1}$, and the wave speed is unchanged; $\lambda=\dfrac{3.0}{50}=0.060$ m $=6.0$ cm (the original frequency is 25 Hz; doubling it halves the wavelength). 24 cm comes from taking wavelength to be proportional to frequency; 12 cm from assuming no change; 60 cm is a unit conversion error.'))
assert sf(l2 * 100, 2) == '6.0'

# ---- MC46 難：判斷題（波形 vs 粒子）
Q.append(mc(3,
    r'一列連續橫波沿一條長繩傳播。下列哪些陳述是正確的？\\(1) 繩上的粒子在一個周期內沿傳播方向移動一個波長。\\(2) 波形在一個周期內沿傳播方向移動一個波長。\\(3) 若在同一條繩上改用較高的頻率，周期和波長都會減少。',
    r'A continuous transverse wave travels along a long rope. Which of the following statements are correct?\\(1) A particle on the rope moves one wavelength along the direction of travel in one period.\\(2) The waveform moves one wavelength along the direction of travel in one period.\\(3) If a higher frequency is used on the same rope, both the period and the wavelength decrease.',
    st('23'), [st('12'), st('2'), st('123')],
    r'(1) 錯：粒子只在平衡位置附近上下振動。(2) 正確：$v=\dfrac{\lambda}{T}$，波形每個周期前進一個波長。(3) 正確：$T=\dfrac{1}{f}$ 減少；波速不變，$\lambda=\dfrac{v}{f}$ 亦減少。',
    r'(1) Wrong: a particle only oscillates up and down about its equilibrium position. (2) Correct: $v=\dfrac{\lambda}{T}$, so the waveform advances one wavelength every period. (3) Correct: $T=\dfrac{1}{f}$ decreases; the wave speed is unchanged, so $\lambda=\dfrac{v}{f}$ also decreases.'))

# ---- MC47 難：波的前端
t, d, nw = 0.90, 2.7, 4.5
f = nw / t
Q.append(mc(3,
    r'一名學生在 $t=0$ 開始以固定頻率上下擺動一條長繩的一端。在 $t=0.90$ s，波的前端已傳到離手 2.7 m 處，手與前端之間剛好有 4.5 個完整的波。擺動的頻率是多少？',
    r'A student starts moving one end of a long rope up and down at a fixed frequency at $t=0$. At $t=0.90$ s, the wave front has reached 2.7 m from the hand, and there are exactly 4.5 complete waves between the hand and the front. What is the frequency of the motion?',
    '5.0 Hz', ['3.0 Hz', '1.7 Hz', '0.20 Hz'],
    r'$v=\dfrac{2.7}{0.90}=3.0$ m s$^{-1}$，$\lambda=\dfrac{2.7}{4.5}=0.60$ m，$f=\dfrac{3.0}{0.60}=5.0$ Hz（亦可直接用 $\dfrac{4.5}{0.90}$：每個周期產生一個波）。3.0 Hz 是波速的數值；1.7 Hz 是誤用 $\dfrac{1.5}{0.90}$；0.20 Hz 是周期的數值。',
    r'$v=\dfrac{2.7}{0.90}=3.0$ m s$^{-1}$, $\lambda=\dfrac{2.7}{4.5}=0.60$ m, $f=\dfrac{3.0}{0.60}=5.0$ Hz (or directly $\dfrac{4.5}{0.90}$: one wave is produced every period). 3.0 Hz is the value of the wave speed; 1.7 Hz comes from $\dfrac{1.5}{0.90}$; 0.20 Hz is the value of the period.'))
assert near(f, 5)

# ---- MC48 難：ms 與 kHz
T = 0.40e-3
v = 0.50 / 1.0e-3
lam = v * T
Q.append(mc(3,
    r'一列橫波沿一條拉緊的鋼線傳播。鋼線上每個粒子每 0.40 ms 完成一次全振動，而波形在 1.0 ms 內前進 0.50 m。這列波的波長是多少？',
    r'A transverse wave travels along a stretched steel wire. Each particle on the wire completes one oscillation every 0.40 ms, and the waveform advances 0.50 m in 1.0 ms. What is the wavelength of the wave?',
    '%s cm' % sf(lam * 100, 2), ['50 cm', '8.0 cm', '125 cm'],
    r'$v=\dfrac{0.50}{1.0\times10^{-3}}=500$ m s$^{-1}$，$f=\dfrac{1}{0.40\times10^{-3}}=2.5$ kHz，$\lambda=\dfrac{v}{f}=vT=500\times0.40\times10^{-3}=0.20$ m $=20$ cm。50 cm 是把 1.0 ms 當作周期；8.0 cm 是誤用 $0.20\times0.40$；125 cm 是誤用 $0.50\div0.40$。',
    r'$v=\dfrac{0.50}{1.0\times10^{-3}}=500$ m s$^{-1}$, $f=\dfrac{1}{0.40\times10^{-3}}=2.5$ kHz, $\lambda=\dfrac{v}{f}=vT=500\times0.40\times10^{-3}=0.20$ m $=20$ cm. 50 cm comes from taking 1.0 ms as the period; 8.0 cm from $0.20\times0.40$; 125 cm from $0.50\div0.40$.'))
assert sf(lam * 100, 2) == '20'

# ---- MC49 難：判斷題（水波槽量度）
Q.append(mc(3,
    r'在一個水深均勻的水波槽中，直起波器以 8.0 Hz 振動，第 1 條波峰與第 6 條波峰相距 30 cm。下列哪些陳述是正確的？\\(1) 水波的波長為 6.0 cm。\\(2) 水波的速率為 48 cm s$^{-1}$。\\(3) 若把頻率改為 12 Hz，第 1 條與第 6 條波峰的距離會變為 20 cm。',
    r'In a ripple tank of uniform depth, a straight dipper vibrates at 8.0 Hz. The 1st and 6th crests are 30 cm apart. Which of the following statements are correct?\\(1) The wavelength of the water waves is 6.0 cm.\\(2) The speed of the water waves is 48 cm s$^{-1}$.\\(3) If the frequency is changed to 12 Hz, the distance between the 1st and 6th crests will become 20 cm.',
    st('123'), [st('12'), st('1'), st('13')],
    r'(1) 6 條波峰之間有 5 個波長，$\lambda=\dfrac{30}{5}=6.0$ cm，正確。(2) $v=8.0\times6.0=48$ cm s$^{-1}$，正確。(3) 波速不變，$\lambda=\dfrac{48}{12}=4.0$ cm，$5\lambda=20$ cm，正確。',
    r'(1) There are 5 wavelengths between 6 crests, $\lambda=\dfrac{30}{5}=6.0$ cm, correct. (2) $v=8.0\times6.0=48$ cm s$^{-1}$, correct. (3) The speed is unchanged, $\lambda=\dfrac{48}{12}=4.0$ cm and $5\lambda=20$ cm, correct.'))

# ---- MC50 難：兩條等長弦線上的波數比
Q.append(mc(3,
    r'兩條等長的弦線 P 和 Q 由同一個振動器帶動。波在 P 上的速率與在 Q 上的速率之比為 3 : 2。在同一時刻，P 上的完整波數與 Q 上的完整波數之比是多少？',
    r'Two strings P and Q of equal length are driven by the same vibrator. The ratio of the wave speed on P to that on Q is 3 : 2. At the same instant, what is the ratio of the number of complete waves on P to that on Q?',
    '2 : 3', ['3 : 2', '1 : 1', '4 : 9'],
    r'頻率相同，$\lambda\propto v$，$\lambda_P:\lambda_Q=3:2$；長度相同，波數 $=\dfrac{\text{長度}}{\lambda}\propto\dfrac{1}{\lambda}$，所以波數之比 $=2:3$。3 : 2 是誤以為波數與波速成正比；1 : 1 是誤以為波數由振動器決定；4 : 9 是誤把比例平方。',
    r'The frequency is the same, so $\lambda\propto v$ and $\lambda_P:\lambda_Q=3:2$; the lengths are equal, so number of waves $=\dfrac{\text{length}}{\lambda}\propto\dfrac{1}{\lambda}$, giving a ratio of $2:3$. 3 : 2 comes from taking the number of waves to be proportional to speed; 1 : 1 from thinking it is fixed by the vibrator; 4 : 9 from squaring the ratio.'))


def tworopes(L, nX=3, nY=4, lab='2.4 m'):
    """兩條等長的弦線 X、Y 的波形（上下排列）。"""
    t = W[L]
    X = 7.2
    b = PIC
    for k, (n, nm, y0) in enumerate(((nX, t['X'], 1.6), (nY, t['Y'], 0.0))):
        b += r'\draw[dashed,gray] (0,%.2f) -- (%.2f,%.2f);' % (y0, X, y0)
        b += _sine(0, X, X / n, 0.45, oy=y0)
        b += r'\fill (0,%.2f) circle (1.6pt) (%.2f,%.2f) circle (1.6pt);' % (y0, X, y0)
        b += r'\node[left,inner sep=6pt] at (0,%.2f) {%s};' % (y0, nm)
    b += r'\draw[gray,thin] (0,-0.5) -- (0,-1.0) (%.2f,-0.5) -- (%.2f,-1.0);' % (X, X)
    b += hdim(0, X, -0.9, lab)
    return b + END


# =====================================================================
#                               SQ
# =====================================================================
# ---- SQ1 易：繩波圖
lam, A, f = 0.60, 8.0, 3.0
v = f * lam
Q.append(sq(1,
    r'一名學生以 3.0 Hz 的頻率上下擺動一條長繩的一端，產生一列向右傳播的橫波。下圖顯示某一時刻繩的形狀，圖中標示了兩個完整波的水平長度及波峰至波谷的鉛垂距離。',
    r'A student moves one end of a long rope up and down at a frequency of 3.0 Hz, producing a transverse wave travelling to the right. The figure shows the shape of the rope at a certain instant. The horizontal length of two complete waves and the vertical distance from a crest to a trough are marked.',
    [P(2, 2, r'寫出這列波的波長和振幅。', r'Write down the wavelength and the amplitude of the wave.',
       r'波長 $=\dfrac{1.2}{2}=0.60$ m \quad 1\\振幅 $=\dfrac{16}{2}=8.0$ cm \quad 1',
       r'Wavelength $=\dfrac{1.2}{2}=0.60$ m \quad 1\\Amplitude $=\dfrac{16}{2}=8.0$ cm \quad 1', '1+1'),
     P(2, 2, r'求這列波的波速。', r'Find the wave speed.',
       r'$v=f\lambda=3.0\times0.60$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % sf(v, 2),
       r'$v=f\lambda=3.0\times0.60$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % sf(v, 2), '1M+1A'),
     P(1, 2, r'該學生以相同頻率擺動，但擺動的幅度加倍。波速會怎樣改變？', r'The student moves the rope at the same frequency but with twice the size of movement. How does the wave speed change?',
       r'不變（波速只由繩決定，與振幅無關）\quad 1', r'Unchanged (the wave speed depends only on the rope, not on the amplitude) \quad 1', '1')],
    **figs(lambda L: rope(L, cycles=2.0, lam=2.4, A=0.6, ph=0.0, hand=True,
                          dims=[('h', 0.0, 4.8, -1.1, '1.2 m'), ('v', 3.0, 4.2, 0.6, -0.6, '16 cm')]))))

# ---- SQ2 易：水波槽 7 條波峰
d, f = 24, 10
lam = d / 6
v = lam * f
Q.append(sq(1,
    r'在水波槽中，直起波器以 10 Hz 的頻率振動，產生直線水波。下圖顯示從上方看到的 7 條相鄰波峰，第 1 條與第 7 條相距 24 cm。',
    r'In a ripple tank, a straight dipper vibrates at a frequency of 10 Hz and produces straight water waves. The figure shows 7 adjacent crests seen from above. The 1st and the 7th crests are 24 cm apart.',
    [P(2, 2, r'求水波的波長。', r'Find the wavelength of the water waves.',
       r'7 條波峰之間有 6 個波長 \quad 1M\\$\lambda=\dfrac{24}{6}=4.0$ cm \quad 1A',
       r'There are 6 wavelengths between 7 crests \quad 1M\\$\lambda=\dfrac{24}{6}=4.0$ cm \quad 1A', '1M+1A'),
     P(2, 2, r'求水波的速率，以 m s$^{-1}$ 為單位。', r'Find the speed of the water waves in m s$^{-1}$.',
       r'$v=f\lambda=10\times0.040$ \quad 1M\\$=0.40$ m s$^{-1}$ \quad 1A',
       r'$v=f\lambda=10\times0.040$ \quad 1M\\$=0.40$ m s$^{-1}$ \quad 1A', '1M+1A'),
     P(1, 2, r'解釋為何量度多條波峰之間的距離，比只量度相鄰兩條波峰的距離好。', r'Explain why measuring the distance across many crests is better than measuring the distance between two adjacent crests only.',
       r'量度較長的距離可減少量度的百分誤差（求得的波長較準確）\quad 1',
       r'Measuring a longer distance reduces the percentage error of the measurement (the wavelength found is more accurate) \quad 1', '1')],
    **figs(lambda L: tank(L, n=7, gap=0.62, lab='24 cm'))))
assert sf(v / 100, 2) == '0.40'

# ---- SQ3 中：表：頻率與波長
fs = [10, 15, 20, 25, 30]
ls = [72, 48, 36, 28.8, 24]
for a_, b_ in zip(fs, ls):
    assert near(a_ * b_ / 100, 7.2)
l40 = 7.2 / 40 * 100
rows = [({'zh': '頻率 $f$ / Hz', 'en': 'frequency $f$ / Hz'}, [str(x) for x in fs]),
        ({'zh': r'波長 $\lambda$ / cm', 'en': r'wavelength $\lambda$ / cm'}, ['72', '48', '36', '28.8', '24'])]
Q.append(sq(2,
    r'一名學生用振動器在一條拉緊的繩上產生橫波。她保持繩的張力不變，改變振動器的頻率 $f$，並量度繩上波的波長 $\lambda$，結果如下表所示。',
    r'A student uses a vibrator to produce transverse waves on a stretched rope. Keeping the tension unchanged, she varies the frequency $f$ of the vibrator and measures the wavelength $\lambda$ of the waves on the rope. The results are shown in the table.',
    [P(3, 3, r'計算 $f=20$ Hz 時的波速，並由表中數據說明波速不隨頻率改變。', r'Calculate the wave speed when $f=20$ Hz, and use the data in the table to show that the wave speed does not change with frequency.',
       r'$v=f\lambda=20\times0.36$ \quad 1M\\$=7.2$ m s$^{-1}$ \quad 1A\\其他各組的 $f\lambda$ 亦為 7.2 m s$^{-1}$（例如 $10\times0.72$、$25\times0.288$），所以波速不變 \quad 1',
       r'$v=f\lambda=20\times0.36$ \quad 1M\\$=7.2$ m s$^{-1}$ \quad 1A\\$f\lambda$ for the other sets is also 7.2 m s$^{-1}$ (e.g. $10\times0.72$, $25\times0.288$), so the wave speed is unchanged \quad 1', '1M+1A+1'),
     P(2, 2, r'預測振動器頻率為 40 Hz 時的波長。', r'Predict the wavelength when the frequency of the vibrator is 40 Hz.',
       r'$\lambda=\dfrac{7.2}{40}$ \quad 1M\\$=0.18$ m $=18$ cm \quad 1A', r'$\lambda=\dfrac{7.2}{40}$ \quad 1M\\$=0.18$ m $=18$ cm \quad 1A', '1M+1A'),
     P(1, 2, r'解釋為何改變頻率不會改變波速。', r'Explain why changing the frequency does not change the wave speed.',
       r'波速只由介質（繩的物料及張力）決定，與波源的頻率無關 \quad 1',
       r'The wave speed is determined only by the medium (the material and tension of the rope), not by the frequency of the source \quad 1', '1')],
    **figs(lambda L: table(L, rows, hw=3.0, cw=1.25))))
assert sf(l40, 2) == '18'

# ---- SQ4 中：位移–時間圖 (ms)
T = 8e-3
f = 1 / T
v = 0.40 * f
_dt2 = lambda L: grid(L, 20, 5, [(0, '0'), (4, '4'), (8, '8'), (12, '12'), (16, '16'), (20, '20')],
                      [(4, '2.0'), (2, '1.0'), (-2, '$-1.0$'), (-4, '$-2.0$')], W[L]['time_ms'],
                      wave_f(8, 4, ph=math.pi / 2), sq=0.4)
Q.append(sq(2,
    r'一列橫波沿一條拉緊的弦線傳播。下圖是弦線上一個粒子 X 的位移–時間關係線圖。',
    r'A transverse wave travels along a stretched string. The figure is the displacement–time graph of a particle X on the string.',
    [P(2, 2, r'由線圖寫出這列波的周期和振幅。', r'Write down the period and the amplitude of the wave from the graph.',
       r'周期 $=8.0$ ms \quad 1\\振幅 $=2.0$ cm \quad 1', r'Period $=8.0$ ms \quad 1\\Amplitude $=2.0$ cm \quad 1', '1+1'),
     P(2, 2, r'求這列波的頻率。', r'Find the frequency of the wave.',
       r'$f=\dfrac{1}{T}=\dfrac{1}{8.0\times10^{-3}}$ \quad 1M\\$=%s$ Hz \quad 1A' % sf(f),
       r'$f=\dfrac{1}{T}=\dfrac{1}{8.0\times10^{-3}}$ \quad 1M\\$=%s$ Hz \quad 1A' % sf(f), '1M+1A'),
     P(2, 2, r'這列波的波長為 40 cm。求波速。', r'The wavelength of the wave is 40 cm. Find the wave speed.',
       r'$v=f\lambda=125\times0.40$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % sf(v, 2),
       r'$v=f\lambda=125\times0.40$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % sf(v, 2), '1M+1A')],
    **figs(_dt2)))
assert sf(f) == '125' and sf(v, 2) == '50'

# ---- SQ5 中：位移–距離圖 (cm)，T = 0.25 s
lam, A, T = 0.30, 3, 0.25
v = lam / T
_dx2 = lambda L: grid(L, 15, 4, [(0, '0'), (3, '15'), (6, '30'), (9, '45'), (12, '60'), (15, '75')],
                      [(3, '3'), (2, '2'), (1, '1'), (-1, '$-1$'), (-2, '$-2$'), (-3, '$-3$')], W[L]['dist_cm'],
                      wave_f(6, 3, ph=math.pi), sq=0.45)
Q.append(sq(2,
    r'一列周期為 0.25 s 的橫波沿一條長繩傳播。下圖是該波在某一時刻的位移–距離關係線圖。',
    r'A transverse wave of period 0.25 s travels along a long rope. The figure is the displacement–distance graph of the wave at a certain instant.',
    [P(2, 2, r'由線圖寫出這列波的波長和振幅。', r'Write down the wavelength and the amplitude of the wave from the graph.',
       r'波長 $=30$ cm \quad 1\\振幅 $=3$ cm \quad 1', r'Wavelength $=30$ cm \quad 1\\Amplitude $=3$ cm \quad 1', '1+1'),
     P(2, 2, r'求波速。', r'Find the wave speed.',
       r'$v=\dfrac{\lambda}{T}=\dfrac{0.30}{0.25}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % sf(v, 2),
       r'$v=\dfrac{\lambda}{T}=\dfrac{0.30}{0.25}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % sf(v, 2), '1M+1A'),
     P(2, 2, r'把擺動的頻率減半，繩不變。寫出新的波速及新的波長。', r'The frequency of the motion is halved, and the rope is unchanged. Write down the new wave speed and the new wavelength.',
       r'波速不變，仍是 1.2 m s$^{-1}$ \quad 1\\波長加倍，為 60 cm \quad 1',
       r'The wave speed is unchanged, still 1.2 m s$^{-1}$ \quad 1\\The wavelength is doubled to 60 cm \quad 1', '1+1')],
    **figs(_dx2)))
assert sf(v, 2) == '1.2'

# ---- SQ6 中：兩條繩相接
f, lA, vB = 2.0, 1.2, 1.6
vA = f * lA
lB = vB / f
Q.append(sq(2,
    r'繩 A 與繩 B 相接。一名學生以 2.0 Hz 的頻率擺動繩 A 的左端，產生的橫波經接合處傳入繩 B。下圖顯示某一時刻兩條繩的形狀，波在 A 中的波長為 1.2 m。已知波在 B 中的速率為 1.6 m s$^{-1}$。',
    r'Rope A is joined to rope B. A student moves the left end of rope A at a frequency of 2.0 Hz, and the transverse wave produced passes through the join into rope B. The figure shows the shape of the two ropes at a certain instant. The wavelength in A is 1.2 m. The wave speed in B is 1.6 m s$^{-1}$.',
    [P(2, 2, r'求波在繩 A 中的速率。', r'Find the wave speed in rope A.',
       r'$v_A=f\lambda_A=2.0\times1.2$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % sf(vA, 2),
       r'$v_A=f\lambda_A=2.0\times1.2$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % sf(vA, 2), '1M+1A'),
     P(2, 2, r'波由 A 傳入 B 時，頻率、波速及波長之中哪一個不變？解釋你的答案。', r'When the wave passes from A into B, which one of the frequency, the wave speed and the wavelength is unchanged? Explain your answer.',
       r'頻率不變 \quad 1\\頻率由波源（學生的手）決定；接合處每秒振動的次數與 A 相同，所以 B 中的波頻率相同 \quad 1',
       r'The frequency is unchanged \quad 1\\The frequency is set by the source (the student’s hand); the join vibrates the same number of times per second as A, so the wave in B has the same frequency \quad 1', '1+1'),
     P(2, 2, r'求波在繩 B 中的波長。', r'Find the wavelength in rope B.',
       r'$\lambda_B=\dfrac{v_B}{f}=\dfrac{1.6}{2.0}$ \quad 1M\\$=%s$ m \quad 1A' % sf(lB, 2),
       r'$\lambda_B=\dfrac{v_B}{f}=\dfrac{1.6}{2.0}$ \quad 1M\\$=%s$ m \quad 1A' % sf(lB, 2), '1M+1A')],
    **figs(lambda L: joined(L, lam1=1.8, c1=2.0, lam2=1.2, c2=2.5, lab1='1.2 m'))))

# ---- SQ7 中：振動器、滑輪、重物
f1, l1 = 50, 0.32
v1 = f1 * l1
l2 = v1 / 80
v3 = 80 * 0.25
Q.append(sq(2,
    r'如下圖所示，振動器帶動一條弦線，弦線繞過滑輪，末端掛着一個重物。振動器的頻率為 50 Hz 時，弦線上橫波的波長為 0.32 m。',
    r'As shown in the figure, a vibrator drives a string which passes over a pulley and has a weight hanging at its end. When the frequency of the vibrator is 50 Hz, the wavelength of the transverse waves on the string is 0.32 m.',
    [P(2, 2, r'求弦線上的波速。', r'Find the wave speed on the string.',
       r'$v=f\lambda=50\times0.32$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % sf(v1, 2),
       r'$v=f\lambda=50\times0.32$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % sf(v1, 2), '1M+1A'),
     P(2, 2, r'把振動器的頻率調至 80 Hz，重物不變。求新的波長。', r'The frequency of the vibrator is changed to 80 Hz with the same weight. Find the new wavelength.',
       r'波速不變：$\lambda=\dfrac{16}{80}$ \quad 1M\\$=%s$ m \quad 1A' % sf(l2, 2),
       r'The wave speed is unchanged: $\lambda=\dfrac{16}{80}$ \quad 1M\\$=%s$ m \quad 1A' % sf(l2, 2), '1M+1A'),
     P(2, 2, r'頻率保持 80 Hz，改掛一個較重的重物，量得波長變為 0.25 m。求新的波速，並解釋波速為何改變。', r'Keeping the frequency at 80 Hz, a heavier weight is hung and the wavelength becomes 0.25 m. Find the new wave speed and explain why the wave speed changes.',
       r'$v=80\times0.25=%s$ m s$^{-1}$ \quad 1A\\較重的重物令弦線的張力增加；波速由介質（弦線及其張力）決定，所以波速增加 \quad 1' % sf(v3, 2),
       r'$v=80\times0.25=%s$ m s$^{-1}$ \quad 1A\\The heavier weight increases the tension in the string; the wave speed depends on the medium (the string and its tension), so it increases \quad 1' % sf(v3, 2), '1A+1')],
    **figs(lambda L: vibstring(L, cycles=3.0))))
assert sf(v1, 2) == '16' and sf(l2, 2) == '0.20' and sf(v3, 2) == '20'

# ---- SQ8 中：彈簧縱波
d = 1.0
lam = d / 2
f = 5 / 2.0
v = f * lam
Q.append(sq(2,
    r'一名學生前後推拉一條長彈簧的一端，在 2.0 s 內完成 5 次全振動，在彈簧上產生縱波。下圖顯示某一時刻的彈簧，C$_1$、C$_2$、C$_3$ 是相鄰的密部中心，C$_1$ 與 C$_3$ 相距 1.0 m。',
    r'A student pushes and pulls one end of a long spring, completing 5 complete oscillations in 2.0 s, and produces a longitudinal wave on the spring. The figure shows the spring at a certain instant. C$_1$, C$_2$ and C$_3$ are the centres of adjacent compressions, and C$_1$ and C$_3$ are 1.0 m apart.',
    [P(2, 2, r'求這列縱波的波長。', r'Find the wavelength of the longitudinal wave.',
       r'C$_1$ 至 C$_3$ 有 2 個波長 \quad 1M\\$\lambda=\dfrac{1.0}{2}=0.50$ m \quad 1A',
       r'There are 2 wavelengths from C$_1$ to C$_3$ \quad 1M\\$\lambda=\dfrac{1.0}{2}=0.50$ m \quad 1A', '1M+1A'),
     P(1, 1, r'求波的頻率。', r'Find the frequency of the wave.',
       r'$f=\dfrac{5}{2.0}=2.5$ Hz \quad 1A', r'$f=\dfrac{5}{2.0}=2.5$ Hz \quad 1A', '1A'),
     P(2, 2, r'求波速。', r'Find the wave speed.',
       r'$v=f\lambda=2.5\times0.50$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % sf(v),
       r'$v=f\lambda=2.5\times0.50$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % sf(v), '1M+1A')],
    **figs(lambda L: slinky(L, ncomp=3, lam=2.4, lab='1.0 m', a=1, c=3))))
assert sf(v) == '1.25'

# ---- SQ9 易：海浪與小艇
T = 2 * 3.0
v = 36 / T
t = 540 / v
Q.append(sq(1,
    r'一艘停泊的小艇隨海浪上下移動，由最高點下降至最低點需時 3.0 s。相鄰兩個波峰相距 36 m。',
    r'An anchored boat moves up and down on sea waves. It takes 3.0 s to move from its highest point to its lowest point. Two adjacent crests are 36 m apart.',
    [P(1, 1, r'寫出海浪的周期。', r'Write down the period of the waves.',
       r'$T=2\times3.0=6.0$ s \quad 1', r'$T=2\times3.0=6.0$ s \quad 1', '1'),
     P(2, 2, r'求海浪的速率。', r'Find the speed of the waves.',
       r'$v=\dfrac{\lambda}{T}=\dfrac{36}{6.0}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % sf(v, 2),
       r'$v=\dfrac{\lambda}{T}=\dfrac{36}{6.0}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % sf(v, 2), '1M+1A'),
     P(2, 2, r'一個波峰要多少時間才能傳到 540 m 外的海灘？', r'How long does a crest take to reach a beach 540 m away?',
       r'$t=\dfrac{540}{6.0}$ \quad 1M\\$=%s$ s \quad 1A' % sf(t, 2), r'$t=\dfrac{540}{6.0}$ \quad 1M\\$=%s$ s \quad 1A' % sf(t, 2), '1M+1A')]))
assert sf(t, 2) == '90'

# ---- SQ10 中：聲波由空氣進入水中（kHz）
f = 2.0e3
la, lw = 340 / f, 1500 / f
Q.append(sq(2,
    r'一個警報器發出頻率為 2.0 kHz 的聲音。聲音由空氣傳入水中。聲音在空氣中及水中的速率分別為 340 m s$^{-1}$ 及 1500 m s$^{-1}$。',
    r'An alarm emits a sound of frequency 2.0 kHz. The sound passes from air into water. The speeds of sound in air and in water are 340 m s$^{-1}$ and 1500 m s$^{-1}$ respectively.',
    [P(2, 2, r'求聲音在空氣中的波長，以 cm 為單位。', r'Find the wavelength of the sound in air, in cm.',
       r'$\lambda=\dfrac{340}{2.0\times10^{3}}$ \quad 1M\\$=0.17$ m $=17$ cm \quad 1A',
       r'$\lambda=\dfrac{340}{2.0\times10^{3}}$ \quad 1M\\$=0.17$ m $=17$ cm \quad 1A', '1M+1A'),
     P(2, 2, r'求聲音在水中的波長。', r'Find the wavelength of the sound in water.',
       r'頻率不變，$\lambda=\dfrac{1500}{2.0\times10^{3}}$ \quad 1M\\$=0.75$ m \quad 1A',
       r'The frequency is unchanged, $\lambda=\dfrac{1500}{2.0\times10^{3}}$ \quad 1M\\$=0.75$ m \quad 1A', '1M+1A'),
     P(1, 2, r'一名學生說：「聲音進入水中後速率增加，所以頻率亦增加。」指出這句話的錯誤。', r'A student says, ‘The sound speeds up in water, so its frequency also increases.’ Point out the mistake in this statement.',
       r'頻率由波源決定，進入水中後不變；改變的是波長 \quad 1',
       r'The frequency is set by the source and does not change in water; it is the wavelength that changes \quad 1', '1')]))
assert sf(la, 2) == '0.17' and sf(lw, 2) == '0.75'

# ---- SQ11 難：頻率增加 5 Hz，波長 40 → 32 cm
f1 = 5 * 0.32 / (0.40 - 0.32)
v = f1 * 0.40
Q.append(sq(3,
    r'一個振動器在一條張力固定的繩上產生橫波，波長為 40 cm。把振動器的頻率增加 5.0 Hz 後，波長變為 32 cm。',
    r'A vibrator produces transverse waves of wavelength 40 cm on a rope of fixed tension. After the frequency of the vibrator is increased by 5.0 Hz, the wavelength becomes 32 cm.',
    [P(1, 2, r'解釋為何改變頻率前後的波速相同。', r'Explain why the wave speed is the same before and after the frequency is changed.',
       r'波速只由介質決定；同一條繩、張力不變，所以波速不變 \quad 1',
       r'The wave speed depends only on the medium; the rope and its tension are the same, so the speed is unchanged \quad 1', '1'),
     P(2, 3, r'求原來的頻率。', r'Find the original frequency.',
       r'$f(0.40)=(f+5.0)(0.32)$ \quad 1M\\$0.08f=1.6$，$f=%s$ Hz \quad 1A' % sf(f1, 2),
       r'$f(0.40)=(f+5.0)(0.32)$ \quad 1M\\$0.08f=1.6$, $f=%s$ Hz \quad 1A' % sf(f1, 2), '1M+1A'),
     P(2, 2, r'求繩上的波速。', r'Find the wave speed on the rope.',
       r'$v=20\times0.40$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % sf(v, 2), r'$v=20\times0.40$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % sf(v, 2), '1M+1A')]))
assert sf(f1, 2) == '20' and sf(v, 2) == '8.0'

# ---- SQ12 中：表：三條弦線
f = 25
spans = {'X': 1.6, 'Y': 2.4, 'Z': 1.2}
lams = {k: d / 4 for k, d in spans.items()}
vs = {k: f * l for k, l in lams.items()}
rows = [({'zh': '弦線', 'en': 'string'}, ['X', 'Y', 'Z']),
        ({'zh': '4 個完整波的長度 / m', 'en': 'length of 4 waves / m'}, ['1.6', '2.4', '1.2'])]
Q.append(sq(2,
    r'三條以相同物料造成、粗幼相同的弦線 X、Y、Z 被拉緊至不同的張力，並由同一個 25 Hz 的振動器帶動。一名學生量度每條弦線上 4 個完整波的長度，結果如下表所示。',
    r'Three strings X, Y and Z, made of the same material and of the same thickness, are stretched to different tensions and driven by the same 25 Hz vibrator. A student measures the length of 4 complete waves on each string. The results are shown in the table.',
    [P(2, 2, r'求每條弦線上的波的波長。', r'Find the wavelength of the waves on each string.',
       r'$\lambda=\dfrac{\text{長度}}{4}$ \quad 1M\\X：0.40 m；Y：0.60 m；Z：0.30 m \quad 1A',
       r'$\lambda=\dfrac{\text{length}}{4}$ \quad 1M\\X: 0.40 m; Y: 0.60 m; Z: 0.30 m \quad 1A', '1M+1A'),
     P(2, 2, r'求每條弦線上的波速。', r'Find the wave speed on each string.',
       r'$v=f\lambda=25\lambda$ \quad 1M\\X：10 m s$^{-1}$；Y：15 m s$^{-1}$；Z：7.5 m s$^{-1}$ \quad 1A',
       r'$v=f\lambda=25\lambda$ \quad 1M\\X: 10 m s$^{-1}$; Y: 15 m s$^{-1}$; Z: 7.5 m s$^{-1}$ \quad 1A', '1M+1A'),
     P(1, 2, r'哪一條弦線的張力最大？試加以解釋。', r'Which string has the greatest tension? Explain.',
       r'Y：弦線物料及粗幼相同，張力愈大，波速愈高；Y 的波速最高 \quad 1',
       r'Y: the strings are of the same material and thickness, so a greater tension gives a higher wave speed; Y has the highest wave speed \quad 1', '1')],
    **figs(lambda L: table(L, rows, hw=4.6, cw=1.2))))
assert near(vs['X'], 10) and near(vs['Y'], 15) and near(vs['Z'], 7.5)

# ---- SQ13 難：λ 對 1/f 線圖
xs = [0.02, 0.04, 0.06, 0.08, 0.10]
ys = [12, 24, 36, 48, 60]
grad = (ys[-1] - ys[0]) / 100 / (xs[-1] - xs[0])
fq = grad / 0.15
_lg = lambda L: linegraph(L, [(x * 100, y / 6) for x, y in zip(xs, ys)], 12, 11,
                          [(0, '0'), (2, '0.02'), (4, '0.04'), (6, '0.06'), (8, '0.08'), (10, '0.10'), (12, '0.12')],
                          [(2, '12'), (4, '24'), (6, '36'), (8, '48'), (10, '60')],
                          W[L]['invf'], W[L]['lam'], sq=0.5, line=((0, 0), (11.5, 11.5)))
Q.append(sq(3,
    r'一名學生改變振動器的頻率 $f$，量度同一條拉緊的繩上橫波的波長 $\lambda$，然後繪畫 $\lambda$ 對 $\dfrac{1}{f}$ 的線圖，如下圖所示。',
    r'A student varies the frequency $f$ of a vibrator and measures the wavelength $\lambda$ of the transverse waves on the same stretched rope. She then plots a graph of $\lambda$ against $\dfrac{1}{f}$ as shown.',
    [P(1, 2, r'解釋為何線圖是一條通過原點的直線。', r'Explain why the graph is a straight line through the origin.',
       r'$\lambda=v\times\dfrac{1}{f}$，而同一條繩上 $v$ 是常數，所以 $\lambda\propto\dfrac{1}{f}$ \quad 1',
       r'$\lambda=v\times\dfrac{1}{f}$ and $v$ is constant on the same rope, so $\lambda\propto\dfrac{1}{f}$ \quad 1', '1'),
     P(2, 3, r'由線圖的斜率求繩上的波速。', r'Find the wave speed on the rope from the slope of the graph.',
       r'斜率 $=\dfrac{(60-12)\times10^{-2}}{0.10-0.02}$ \quad 1M\\$v=%s$ m s$^{-1}$ \quad 1A' % sf(grad, 2),
       r'Slope $=\dfrac{(60-12)\times10^{-2}}{0.10-0.02}$ \quad 1M\\$v=%s$ m s$^{-1}$ \quad 1A' % sf(grad, 2), '1M+1A'),
     P(2, 2, r'振動器的頻率要調至多少，才可得到 15 cm 的波長？', r'What frequency of the vibrator is needed to obtain a wavelength of 15 cm?',
       r'$f=\dfrac{v}{\lambda}=\dfrac{6.0}{0.15}$ \quad 1M\\$=%s$ Hz \quad 1A' % sf(fq, 2),
       r'$f=\dfrac{v}{\lambda}=\dfrac{6.0}{0.15}$ \quad 1M\\$=%s$ Hz \quad 1A' % sf(fq, 2), '1M+1A')],
    **figs(_lg)))
assert sf(grad, 2) == '6.0' and sf(fq, 2) == '40'

# ---- SQ14 中：描述量度水波頻率
f = 20 / 8.0
v = f * 3.6
Q.append(sq(2,
    r'一名學生想量度水缸中水波的速率。她有一個浮在水面的小木塊、一個秒錶及一張水面的照片（照片中有一把米尺，可量出波長）。',
    r'A student wants to measure the speed of water waves in a tank. She has a small wooden block floating on the water, a stopwatch, and a photograph of the water surface (with a metre rule in the photograph so that the wavelength can be measured).',
    [P(2, 3, r'描述她怎樣用木塊及秒錶求水波的頻率。', r'Describe how she can find the frequency of the water waves using the block and the stopwatch.',
       r'用秒錶量度木塊完成多次（例如 20 次）全振動所需的時間 \quad 1\\頻率 $=\dfrac{\text{振動次數}}{\text{所需時間}}$ \quad 1',
       r'Use the stopwatch to measure the time for the block to make many (e.g. 20) complete oscillations \quad 1\\Frequency $=\dfrac{\text{number of oscillations}}{\text{time taken}}$ \quad 1', '1+1'),
     P(2, 2, r'木塊在 8.0 s 內完成 20 次全振動，由照片量得波長為 3.6 cm。求水波的速率。', r'The block makes 20 complete oscillations in 8.0 s, and the wavelength measured from the photograph is 3.6 cm. Find the speed of the water waves.',
       r'$f=\dfrac{20}{8.0}=2.5$ Hz \quad 1M\\$v=f\lambda=2.5\times3.6=%s$ cm s$^{-1}$ \quad 1A' % sf(v, 2),
       r'$f=\dfrac{20}{8.0}=2.5$ Hz \quad 1M\\$v=f\lambda=2.5\times3.6=%s$ cm s$^{-1}$ \quad 1A' % sf(v, 2), '1M+1A'),
     P(1, 2, r'為何她量度 20 次振動的時間，而不只量度 1 次振動的時間？', r'Why does she time 20 oscillations instead of just 1 oscillation?',
       r'量度較長的時間可減少反應時間所引致的百分誤差 \quad 1',
       r'Timing a longer interval reduces the percentage error caused by reaction time \quad 1', '1')]))
assert sf(v, 2) == '9.0'

# ---- SQ15 難：地震波
f = 2.0
lP = 6.0 / f
lS = 3.5 / f
dt = 140 / 3.5 - 140 / 6.0
Q.append(sq(3,
    r'地震時，震源同時發出 P 波及 S 波，兩者的頻率均為 2.0 Hz。P 波在地殼中的速率為 6.0 km s$^{-1}$，S 波的速率為 3.5 km s$^{-1}$。一個地震觀測站離震源 140 km。',
    r'In an earthquake, P-waves and S-waves are sent out from the source at the same time, both with a frequency of 2.0 Hz. The speed of P-waves in the Earth’s crust is 6.0 km s$^{-1}$ and that of S-waves is 3.5 km s$^{-1}$. A seismic station is 140 km from the source.',
    [P(2, 2, r'求 P 波的波長，以 km 為單位。', r'Find the wavelength of the P-waves in km.',
       r'$\lambda=\dfrac{v}{f}=\dfrac{6.0}{2.0}$ \quad 1M\\$=3.0$ km \quad 1A', r'$\lambda=\dfrac{v}{f}=\dfrac{6.0}{2.0}$ \quad 1M\\$=3.0$ km \quad 1A', '1M+1A'),
     P(1, 1, r'求 S 波的波長。', r'Find the wavelength of the S-waves.',
       r'$\lambda=\dfrac{3.5}{2.0}=%s$ km \quad 1A' % sf(lS), r'$\lambda=\dfrac{3.5}{2.0}=%s$ km \quad 1A' % sf(lS), '1A'),
     P(2, 3, r'觀測站先收到 P 波，再收到 S 波。求兩者到達的時間相差多少。', r'The station receives the P-waves first and then the S-waves. Find the time between their arrivals.',
       r'$\Delta t=\dfrac{140}{3.5}-\dfrac{140}{6.0}=40-23.3$ \quad 1M\\$=%s$ s \quad 1A' % sf(dt),
       r'$\Delta t=\dfrac{140}{3.5}-\dfrac{140}{6.0}=40-23.3$ \quad 1M\\$=%s$ s \quad 1A' % sf(dt), '1M+1A')]))
assert sf(lS) == '1.75' and sf(dt) == '16.7'

# ---- SQ16 易：繩上 P、Q、R、S
lam, f = 0.50, 4.0
v = f * lam
Q.append(sq(1,
    r'一列橫波沿一條繩向右傳播，頻率為 4.0 Hz。下圖顯示某一時刻繩的形狀。P 和 R 是相鄰的兩個波峰，Q 是兩者之間的波谷，S 是位於平衡位置的一點。P 與 R 的水平距離為 50 cm。',
    r'A transverse wave of frequency 4.0 Hz travels to the right along a rope. The figure shows the shape of the rope at a certain instant. P and R are two adjacent crests, Q is the trough between them, and S is a point at the equilibrium position. The horizontal distance between P and R is 50 cm.',
    [P(1, 1, r'寫出這列波的波長。', r'Write down the wavelength of the wave.',
       r'$\lambda=50$ cm（相鄰兩個波峰的距離）\quad 1', r'$\lambda=50$ cm (the distance between adjacent crests) \quad 1', '1'),
     P(2, 2, r'求這列波的波速。', r'Find the wave speed.',
       r'$v=f\lambda=4.0\times0.50$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % sf(v, 2),
       r'$v=f\lambda=4.0\times0.50$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % sf(v, 2), '1M+1A'),
     P(1, 1, r'P 與 Q 的水平距離是多少？', r'What is the horizontal distance between P and Q?',
       r'25 cm（半個波長）\quad 1', r'25 cm (half a wavelength) \quad 1', '1')],
    **figs(lambda L: rope(L, cycles=2.0, lam=2.4, A=0.6,
                          dims=[('h', 0.6, 3.0, 1.05, '50 cm')],
                          pts=[(0.6, 'P', 'above left'), (1.8, 'Q', 'above'), (3.0, 'R', 'above left'), (3.6, 'S', 'above right')], arrow=False))))

# ---- SQ17 易：周期 25 ms
T, v = 25e-3, 6.0
f = 1 / T
lam = v / f
n = 1.8 / lam
Q.append(sq(1,
    r'一個振動器每 25 ms 完成一次全振動，在一條繩上產生橫波，波速為 6.0 m s$^{-1}$。',
    r'A vibrator completes one oscillation every 25 ms and produces transverse waves on a rope. The wave speed is 6.0 m s$^{-1}$.',
    [P(2, 2, r'求波的頻率。', r'Find the frequency of the waves.',
       r'$f=\dfrac{1}{25\times10^{-3}}$ \quad 1M\\$=%s$ Hz \quad 1A' % sf(f, 2), r'$f=\dfrac{1}{25\times10^{-3}}$ \quad 1M\\$=%s$ Hz \quad 1A' % sf(f, 2), '1M+1A'),
     P(2, 2, r'求波長，以 cm 為單位。', r'Find the wavelength in cm.',
       r'$\lambda=\dfrac{6.0}{40}$ \quad 1M\\$=0.15$ m $=15$ cm \quad 1A', r'$\lambda=\dfrac{6.0}{40}$ \quad 1M\\$=0.15$ m $=15$ cm \quad 1A', '1M+1A'),
     P(1, 1, r'長 1.8 m 的一段繩上有多少個完整的波？', r'How many complete waves are there on a 1.8 m length of the rope?',
       r'$\dfrac{1.8}{0.15}=12$ \quad 1', r'$\dfrac{1.8}{0.15}=12$ \quad 1', '1')]))
assert near(n, 12)

# ---- SQ18 易：kHz 金屬線
f, lam = 2.4e3, 0.085
v = f * lam
T = 1 / f
Q.append(sq(1,
    r'一列頻率為 2.4 kHz 的橫波沿一條拉緊的金屬線傳播，波長為 8.5 cm。',
    r'A transverse wave of frequency 2.4 kHz travels along a stretched metal wire. Its wavelength is 8.5 cm.',
    [P(2, 2, r'求波速。', r'Find the wave speed.',
       r'$v=(2.4\times10^{3})(0.085)$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % sf(v), r'$v=(2.4\times10^{3})(0.085)$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % sf(v), '1M+1A'),
     P(2, 2, r'求波的周期，以 ms 為單位。', r'Find the period of the wave in ms.',
       r'$T=\dfrac{1}{2.4\times10^{3}}$ \quad 1M\\$=%s$ ms \quad 1A' % sf(T * 1e3), r'$T=\dfrac{1}{2.4\times10^{3}}$ \quad 1M\\$=%s$ ms \quad 1A' % sf(T * 1e3), '1M+1A'),
     P(1, 1, r'把頻率改為 1.2 kHz，金屬線的張力不變。新的波長是多少？', r'The frequency is changed to 1.2 kHz with the tension unchanged. What is the new wavelength?',
       r'17 cm（頻率減半，波長加倍）\quad 1', r'17 cm (halving the frequency doubles the wavelength) \quad 1', '1')]))
assert sf(v) == '204' and sf(T * 1e3) == '0.417'

# ---- SQ19 中：兩條弦線 X、Y
lX, lY = 2.4 / 3, 2.4 / 4
vX, vY = 6.0 * lX, 10 * lY
lY6 = vY / 6.0
Q.append(sq(2,
    r'兩條長 2.4 m 的弦線 X 和 Y 分別由兩個振動器帶動。X 的振動器頻率為 6.0 Hz，Y 的振動器頻率為 10 Hz。下圖顯示某一時刻兩條弦線的形狀。',
    r'Two strings X and Y, each 2.4 m long, are driven by two vibrators. The vibrator for X has a frequency of 6.0 Hz and that for Y has a frequency of 10 Hz. The figure shows the shapes of the two strings at a certain instant.',
    [P(2, 2, r'求 X 和 Y 上的波的波長。', r'Find the wavelengths of the waves on X and on Y.',
       r'$\lambda_X=\dfrac{2.4}{3}=0.80$ m \quad 1\\$\lambda_Y=\dfrac{2.4}{4}=0.60$ m \quad 1',
       r'$\lambda_X=\dfrac{2.4}{3}=0.80$ m \quad 1\\$\lambda_Y=\dfrac{2.4}{4}=0.60$ m \quad 1', '1+1'),
     P(2, 2, r'哪一條弦線上的波速較高？試以計算支持你的答案。', r'On which string is the wave speed higher? Support your answer with calculations.',
       r'$v_X=6.0\times0.80=4.8$ m s$^{-1}$，$v_Y=10\times0.60=6.0$ m s$^{-1}$ \quad 1M\\Y 的波速較高 \quad 1A',
       r'$v_X=6.0\times0.80=4.8$ m s$^{-1}$, $v_Y=10\times0.60=6.0$ m s$^{-1}$ \quad 1M\\The wave speed on Y is higher \quad 1A', '1M+1A'),
     P(1, 2, r'若 Y 的振動器改以 6.0 Hz 振動，Y 上的波長會是多少？', r'If the vibrator for Y vibrates at 6.0 Hz instead, what will the wavelength on Y be?',
       r'$\lambda=\dfrac{6.0}{6.0}=1.0$ m \quad 1', r'$\lambda=\dfrac{6.0}{6.0}=1.0$ m \quad 1', '1')],
    **figs(lambda L: tworopes(L))))
assert near(vX, 4.8) and near(vY, 6.0) and near(lY6, 1.0)

# ---- SQ20 中：深水區與淺水區
f, l1, l2 = 15, 1.2, 0.80
v1, v2 = f * l1, f * l2
Q.append(sq(2,
    r'直起波器以 15 Hz 的頻率在水波槽中產生直線水波。水波由深水區垂直進入淺水區。下圖從上方顯示水波槽中的波峰，圖中標示了兩個區域中相鄰波峰的距離。',
    r'A straight dipper produces straight water waves at 15 Hz in a ripple tank. The waves pass from a deep region into a shallow region at right angles. The figure shows the crests in the tank seen from above, with the distance between adjacent crests in each region marked.',
    [P(2, 2, r'求水波在深水區的速率。', r'Find the speed of the water waves in the deep region.',
       r'$v=f\lambda=15\times1.2$ \quad 1M\\$=%s$ cm s$^{-1}$ \quad 1A' % sf(v1, 2), r'$v=f\lambda=15\times1.2$ \quad 1M\\$=%s$ cm s$^{-1}$ \quad 1A' % sf(v1, 2), '1M+1A'),
     P(1, 1, r'求水波在淺水區的速率。', r'Find the speed of the water waves in the shallow region.',
       r'$v=15\times0.80=%s$ cm s$^{-1}$ \quad 1A' % sf(v2, 2), r'$v=15\times0.80=%s$ cm s$^{-1}$ \quad 1A' % sf(v2, 2), '1A'),
     P(1, 2, r'解釋為何兩個區域中水波的頻率相同。', r'Explain why the frequency of the water waves is the same in the two regions.',
       r'頻率由直起波器決定，水波進入淺水區時不會改變 \quad 1', r'The frequency is set by the dipper and does not change when the waves enter the shallow region \quad 1', '1')],
    **figs(lambda L: deepshallow(L, g1=1.05, g2=0.7, n1=4, n2=5, lab1='1.2 cm', lab2='0.80 cm'))))
assert sf(v1, 2) == '18' and sf(v2, 2) == '12'

# ---- SQ21 中：位移–距離圖 (cm) + 周期 40 ms
lam, T = 0.20, 40e-3
v = lam / T
_dx3 = lambda L: grid(L, 15, 3, [(0, '0'), (5, '20'), (10, '40'), (15, '60')],
                      [(3, '3'), (2, '2'), (1, '1'), (-1, '$-1$'), (-2, '$-2$'), (-3, '$-3$')], W[L]['dist_cm'],
                      wave_f(5, 2), sq=0.45)
Q.append(sq(2,
    r'一列橫波沿一條弦線傳播。弦線上每個粒子每 40 ms 完成一次全振動。下圖是該波在某一時刻的位移–距離關係線圖。',
    r'A transverse wave travels along a string. Each particle on the string completes one oscillation every 40 ms. The figure is the displacement–distance graph of the wave at a certain instant.',
    [P(2, 2, r'由線圖寫出波長和振幅。', r'Write down the wavelength and the amplitude from the graph.',
       r'波長 $=20$ cm \quad 1\\振幅 $=2$ cm \quad 1', r'Wavelength $=20$ cm \quad 1\\Amplitude $=2$ cm \quad 1', '1+1'),
     P(2, 2, r'求波速。', r'Find the wave speed.',
       r'$v=\dfrac{\lambda}{T}=\dfrac{0.20}{0.040}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % sf(v, 2),
       r'$v=\dfrac{\lambda}{T}=\dfrac{0.20}{0.040}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % sf(v, 2), '1M+1A'),
     P(1, 1, r'在 40 ms 內，一個波峰沿弦線移動了多少距離？', r'How far does a crest move along the string in 40 ms?',
       r'20 cm（一個周期內波形前進一個波長）\quad 1', r'20 cm (the waveform advances one wavelength in one period) \quad 1', '1')],
    **figs(_dx3)))
assert sf(v, 2) == '5.0'

# ---- SQ22 中：波的前端
t, d, n = 1.2, 2.4, 3
lam = d / n
v = d / t
f = v / lam
Q.append(sq(2,
    r'在 $t=0$，一個波源開始以固定頻率上下振動，在一條長繩上產生橫波。下圖顯示 $t=1.2$ s 時繩的形狀：波源與波的前端之間剛好有 3 個完整的波，前端離波源 2.4 m。',
    r'At $t=0$, a source starts to vibrate up and down at a fixed frequency, producing transverse waves on a long rope. The figure shows the shape of the rope at $t=1.2$ s: there are exactly 3 complete waves between the source and the wave front, which is 2.4 m from the source.',
    [P(1, 1, r'寫出波長。', r'Write down the wavelength.',
       r'$\lambda=\dfrac{2.4}{3}=0.80$ m \quad 1', r'$\lambda=\dfrac{2.4}{3}=0.80$ m \quad 1', '1'),
     P(2, 2, r'求波速。', r'Find the wave speed.',
       r'$v=\dfrac{2.4}{1.2}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % sf(v, 2), r'$v=\dfrac{2.4}{1.2}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % sf(v, 2), '1M+1A'),
     P(2, 2, r'求波源的頻率，並用另一個方法驗證你的答案。', r'Find the frequency of the source, and check your answer by another method.',
       r'$f=\dfrac{v}{\lambda}=\dfrac{2.0}{0.80}=2.5$ Hz \quad 1A\\驗證：1.2 s 內產生 3 個波，$f=\dfrac{3}{1.2}=2.5$ Hz \quad 1',
       r'$f=\dfrac{v}{\lambda}=\dfrac{2.0}{0.80}=2.5$ Hz \quad 1A\\Check: 3 waves are produced in 1.2 s, $f=\dfrac{3}{1.2}=2.5$ Hz \quad 1', '1A+1')],
    **figs(lambda L: front(L, nwaves=3, lam=1.6, lab='2.4 m'))))
assert near(f, 2.5) and near(3 / 1.2, 2.5)

# ---- SQ23 難：表中異常數據
fs = [8, 12, 16, 20, 24]
ls = [45, 30, 18, 18, 15]
good = [a_ * b_ / 100 for a_, b_ in zip(fs, ls)]
assert [sf(x, 2) for x in good] == ['3.6', '3.6', '2.9', '3.6', '3.6']
l16 = 3.6 / 16 * 100
rows = [({'zh': '頻率 $f$ / Hz', 'en': 'frequency $f$ / Hz'}, [str(x) for x in fs]),
        ({'zh': r'波長 $\lambda$ / cm', 'en': r'wavelength $\lambda$ / cm'}, [str(x) for x in ls])]
Q.append(sq(3,
    r'一名學生在一條張力固定的繩上，用不同頻率 $f$ 產生橫波，並量度波長 $\lambda$，結果如下表所示。其中一個讀數記錄錯誤。',
    r'A student produces transverse waves of different frequencies $f$ on a rope of fixed tension and measures the wavelength $\lambda$. The results are shown in the table. One of the readings was recorded wrongly.',
    [P(2, 3, r'計算每組數據的 $f\lambda$，並指出哪一個讀數錯誤。', r'Calculate $f\lambda$ for each set of data, and identify the wrong reading.',
       r'$f\lambda$ 依次為 3.6、3.6、2.9、3.6、3.6 m s$^{-1}$ \quad 1M\\$f=16$ Hz 時的波長（18 cm）錯誤 \quad 1A',
       r'$f\lambda$ is 3.6, 3.6, 2.9, 3.6, 3.6 m s$^{-1}$ respectively \quad 1M\\The wavelength at $f=16$ Hz (18 cm) is wrong \quad 1A', '1M+1A'),
     P(2, 2, r'求 $f=16$ Hz 時的正確波長。', r'Find the correct wavelength at $f=16$ Hz.',
       r'$\lambda=\dfrac{3.6}{16}$ \quad 1M\\$=%s$ cm \quad 1A' % sf(l16), r'$\lambda=\dfrac{3.6}{16}$ \quad 1M\\$=%s$ cm \quad 1A' % sf(l16), '1M+1A'),
     P(1, 2, r'建議一個方法，使波長的量度更準確。', r'Suggest one way to make the measurement of the wavelength more accurate.',
       r'量度多個完整波的總長度，再除以波的數目（或拍照後在照片上量度）\quad 1',
       r'Measure the total length of several complete waves and divide by the number of waves (or measure on a photograph) \quad 1', '1')],
    **figs(lambda L: table(L, rows, hw=3.0, cw=1.2))))
assert sf(l16) == '22.5'

# ---- SQ24 中：解釋學生的錯誤說法
f1, l1 = 8.0, 0.50
v = f1 * l1
Q.append(sq(2,
    r'一名學生說：「根據 $v=f\lambda$，如果把振動器的頻率加倍，繩上的波速也會加倍。」繩的張力保持不變。',
    r'A student says, ‘According to $v=f\lambda$, if the frequency of the vibrator is doubled, the wave speed on the rope will also be doubled.’ The tension of the rope is kept unchanged.',
    [P(2, 3, r'解釋為何這個說法是錯誤的。', r'Explain why this statement is wrong.',
       r'波速由介質（繩及其張力）決定，頻率改變時波速不變 \quad 1\\頻率加倍時，波長減半，$f\lambda$ 保持不變 \quad 1',
       r'The wave speed is determined by the medium (the rope and its tension), so it does not change when the frequency changes \quad 1\\When the frequency is doubled the wavelength is halved, so $f\lambda$ stays the same \quad 1', '1+1'),
     P(2, 2, r'原來的頻率為 8.0 Hz，波長為 0.50 m。頻率改為 16 Hz 後，寫出波速及波長。', r'The original frequency is 8.0 Hz and the wavelength is 0.50 m. After the frequency is changed to 16 Hz, write down the wave speed and the wavelength.',
       r'波速 $=8.0\times0.50=4.0$ m s$^{-1}$（不變）\quad 1\\波長 $=\dfrac{4.0}{16}=0.25$ m \quad 1',
       r'Wave speed $=8.0\times0.50=4.0$ m s$^{-1}$ (unchanged) \quad 1\\Wavelength $=\dfrac{4.0}{16}=0.25$ m \quad 1', '1+1')]))

# ---- SQ25 易：手擺動繩
A = 30 / 2
T = 2 * 0.20
f = 1 / T
v = f * 1.6
Q.append(sq(1,
    r'一名學生上下擺動一條長繩的一端，手由最高點移到最低點需時 0.20 s，最高點與最低點的鉛垂距離為 30 cm。繩上相鄰兩個波峰相距 1.6 m，如下圖所示。',
    r'A student moves one end of a long rope up and down. His hand takes 0.20 s to move from the highest point to the lowest point, and the vertical distance between the highest and lowest points is 30 cm. Two adjacent crests on the rope are 1.6 m apart, as shown in the figure.',
    [P(1, 1, r'寫出波的振幅。', r'Write down the amplitude of the wave.',
       r'$A=\dfrac{30}{2}=15$ cm \quad 1', r'$A=\dfrac{30}{2}=15$ cm \quad 1', '1'),
     P(2, 2, r'求波的頻率。', r'Find the frequency of the wave.',
       r'$T=2\times0.20=0.40$ s \quad 1M\\$f=\dfrac{1}{0.40}=2.5$ Hz \quad 1A', r'$T=2\times0.20=0.40$ s \quad 1M\\$f=\dfrac{1}{0.40}=2.5$ Hz \quad 1A', '1M+1A'),
     P(2, 2, r'求波速。', r'Find the wave speed.',
       r'$v=f\lambda=2.5\times1.6$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % sf(v, 2), r'$v=f\lambda=2.5\times1.6$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % sf(v, 2), '1M+1A')],
    **figs(lambda L: rope(L, cycles=2.0, lam=2.4, A=0.6, ph=0.0, hand=True,
                          dims=[('h', 0.6, 3.0, 1.05, '1.6 m'), ('v', 3.0, 4.2, 0.6, -0.6, '30 cm')]))))
assert sf(v, 2) == '4.0'

# ---- SQ26 中：海嘯
v, T = 200, 15 * 60
f = 1 / T
lam = v * T
t = 1200e3 / v / 3600
Q.append(sq(2,
    r'一列海嘯在深海中以 200 m s$^{-1}$ 的速率傳播，周期為 15 分鐘。',
    r'A tsunami travels in the deep ocean at 200 m s$^{-1}$. Its period is 15 minutes.',
    [P(2, 2, r'求海嘯的頻率。', r'Find the frequency of the tsunami.',
       r'$T=15\times60=900$ s \quad 1M\\$f=\dfrac{1}{900}=1.11\times10^{-3}$ Hz \quad 1A',
       r'$T=15\times60=900$ s \quad 1M\\$f=\dfrac{1}{900}=1.11\times10^{-3}$ Hz \quad 1A', '1M+1A'),
     P(2, 2, r'求海嘯的波長，以 km 為單位。', r'Find the wavelength of the tsunami in km.',
       r'$\lambda=vT=200\times900$ \quad 1M\\$=1.8\times10^{5}$ m $=180$ km \quad 1A',
       r'$\lambda=vT=200\times900$ \quad 1M\\$=1.8\times10^{5}$ m $=180$ km \quad 1A', '1M+1A'),
     P(2, 2, r'海嘯要多少小時才能傳到 1200 km 外的海岸？（假設速率不變）', r'How many hours does the tsunami take to reach a coast 1200 km away? (Assume the speed is constant.)',
       r'$t=\dfrac{1200\times10^{3}}{200}=6000$ s \quad 1M\\$=%s$ h \quad 1A' % sf(t),
       r'$t=\dfrac{1200\times10^{3}}{200}=6000$ s \quad 1M\\$=%s$ h \quad 1A' % sf(t), '1M+1A')]))
assert sf(f) == '0.00111' and sf(t) == '1.67'

# ---- SQ27 難：位移–距離圖 (m)，波峰移動
lam = 1.2
v = (1.5 - 0.6) / 0.30
f = v / lam
T = 1 / f
_dx4 = lambda L: grid(L, 24, 3, [(0, '0'), (6, '0.6'), (12, '1.2'), (18, '1.8'), (24, '2.4')],
                      [(2, '4'), (-2, '$-4$')], W[L]['dist_m'],
                      wave_f(12, 2, ph=-math.pi / 2 + 2 * math.pi * 6 / 12 - math.pi), sq=0.3)
Q.append(sq(3,
    r'一列橫波沿一條長繩向右傳播。下圖是該波在 $t=0$ 時的位移–距離關係線圖，此時在 $x=0.6$ m 處有一個波峰。在 $t=0.30$ s，這個波峰移到 $x=1.5$ m 處。',
    r'A transverse wave travels to the right along a long rope. The figure is the displacement–distance graph of the wave at $t=0$, when there is a crest at $x=0.6$ m. At $t=0.30$ s, this crest has moved to $x=1.5$ m.',
    [P(2, 2, r'求波速。', r'Find the wave speed.',
       r'$v=\dfrac{1.5-0.6}{0.30}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % sf(v, 2), r'$v=\dfrac{1.5-0.6}{0.30}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % sf(v, 2), '1M+1A'),
     P(2, 2, r'由線圖寫出波長，並求波的頻率。', r'Write down the wavelength from the graph and find the frequency of the wave.',
       r'$\lambda=1.2$ m \quad 1\\$f=\dfrac{3.0}{1.2}=2.5$ Hz \quad 1', r'$\lambda=1.2$ m \quad 1\\$f=\dfrac{3.0}{1.2}=2.5$ Hz \quad 1', '1+1'),
     P(1, 1, r'求波的周期，以 ms 為單位。', r'Find the period of the wave in ms.',
       r'$T=\dfrac{1}{2.5}=0.40$ s $=400$ ms \quad 1', r'$T=\dfrac{1}{2.5}=0.40$ s $=400$ ms \quad 1', '1')],
    **figs(_dx4)))
assert sf(v, 2) == '3.0' and near(f, 2.5)

# ---- SQ28 易：定義
Q.append(sq(1,
    r'下列分題關於描述波的物理量。',
    r'The following parts are about the quantities used to describe a wave.',
    [P(1, 2, r'寫出波的頻率的定義。', r'State the definition of the frequency of a wave.',
       r'波源（或介質中每個粒子）每秒完成的全振動次數 \quad 1', r'The number of complete oscillations made by the source (or by each particle of the medium) per second \quad 1', '1'),
     P(1, 2, r'寫出波長的定義。', r'State the definition of wavelength.',
       r'沿傳播方向，兩個相鄰而同相的粒子之間的距離（例如相鄰兩個波峰的距離）\quad 1',
       r'The distance between two adjacent particles in phase along the direction of travel (e.g. the distance between two adjacent crests) \quad 1', '1'),
     P(2, 2, r'一列波的頻率為 0.40 kHz，波長為 85 cm。求它的波速。', r'A wave has a frequency of 0.40 kHz and a wavelength of 85 cm. Find its speed.',
       r'$v=(0.40\times10^{3})(0.85)$ \quad 1M\\$=340$ m s$^{-1}$ \quad 1A', r'$v=(0.40\times10^{3})(0.85)$ \quad 1M\\$=340$ m s$^{-1}$ \quad 1A', '1M+1A')]))
assert near(400 * 0.85, 340)

# ---- SQ29 難：兩幅位移–距離圖（同一振動器，弦線 X、Y）
lX, lY, vX = 0.20, 0.30, 3.0
f = vX / lX
vY = f * lY


def _two(L):
    t = W[L]
    xt = [(0, '0'), (4, '20'), (8, '40'), (12, '60')]
    yt = [(2, '2'), (-2, '$-2$')]
    b = PIC + _grid(L, 12, 3, xt, yt, t['dist_cm'], wave_f(4, 2), sq=0.4, ox=0, oy=0, title=t['X'])
    b += _grid(L, 12, 3, xt, yt, t['dist_cm'], wave_f(6, 2), sq=0.4, ox=8.6, oy=0, title=t['Y'])
    return b + END


Q.append(sq(3,
    r'同一個振動器同時帶動兩條不同的弦線 X 和 Y。下圖是兩條弦線上的波在同一時刻的位移–距離關係線圖。已知波在 X 上的速率為 3.0 m s$^{-1}$。',
    r'The same vibrator drives two different strings X and Y at the same time. The figure shows the displacement–distance graphs of the waves on the two strings at the same instant. The wave speed on X is 3.0 m s$^{-1}$.',
    [P(2, 2, r'由圖求振動器的頻率。', r'Find the frequency of the vibrator from the figure.',
       r'$\lambda_X=20$ cm \quad 1M\\$f=\dfrac{3.0}{0.20}=%s$ Hz \quad 1A' % sf(f, 2), r'$\lambda_X=20$ cm \quad 1M\\$f=\dfrac{3.0}{0.20}=%s$ Hz \quad 1A' % sf(f, 2), '1M+1A'),
     P(2, 2, r'求波在 Y 上的速率。', r'Find the wave speed on Y.',
       r'$\lambda_Y=30$ cm \quad 1M\\$v_Y=15\times0.30=%s$ m s$^{-1}$ \quad 1A' % sf(vY, 2), r'$\lambda_Y=30$ cm \quad 1M\\$v_Y=15\times0.30=%s$ m s$^{-1}$ \quad 1A' % sf(vY, 2), '1M+1A'),
     P(1, 2, r'解釋為何兩條弦線上的波頻率相同，波長卻不同。', r'Explain why the waves on the two strings have the same frequency but different wavelengths.',
       r'頻率由同一個振動器決定；兩條弦線的波速不同，由 $\lambda=\dfrac{v}{f}$，波長便不同 \quad 1',
       r'The frequency is set by the same vibrator; the wave speeds on the two strings are different, so by $\lambda=\dfrac{v}{f}$ the wavelengths are different \quad 1', '1')],
    **figs(_two)))
assert sf(f, 2) == '15' and sf(vY, 2) == '4.5'

# ---- SQ30 易：周期 50 ms 的直起波器
T = 50e-3
f = 1 / T
lam = 35 / 10
v = f * lam
Q.append(sq(1,
    r'在水波槽中，直起波器每 50 ms 完成一次全振動。下圖從上方顯示水波的波峰，第 1 條至第 11 條波峰相距 35 cm。',
    r'In a ripple tank, a straight dipper completes one oscillation every 50 ms. The figure shows the crests of the water waves seen from above. The 1st crest and the 11th crest are 35 cm apart.',
    [P(1, 1, r'求水波的頻率。', r'Find the frequency of the water waves.',
       r'$f=\dfrac{1}{0.050}=20$ Hz \quad 1', r'$f=\dfrac{1}{0.050}=20$ Hz \quad 1', '1'),
     P(2, 2, r'求水波的波長。', r'Find the wavelength of the water waves.',
       r'11 條波峰之間有 10 個波長 \quad 1M\\$\lambda=\dfrac{35}{10}=3.5$ cm \quad 1A',
       r'There are 10 wavelengths between 11 crests \quad 1M\\$\lambda=\dfrac{35}{10}=3.5$ cm \quad 1A', '1M+1A'),
     P(2, 2, r'求水波的速率。', r'Find the speed of the water waves.',
       r'$v=f\lambda=20\times3.5$ \quad 1M\\$=%s$ cm s$^{-1}$ \quad 1A' % sf(v, 2), r'$v=f\lambda=20\times3.5$ \quad 1M\\$=%s$ cm s$^{-1}$ \quad 1A' % sf(v, 2), '1M+1A')],
    **figs(lambda L: tank(L, n=11, gap=0.48, lab='35 cm'))))
assert sf(v, 2) == '70'


# =====================================================================
#                               S
# =====================================================================
def S2(diff, marks, zh, en, az, ae, lines=3, **kw):
    Q.append(s(diff, marks, lines, zh, en, az, ae, **kw))


# S1 易
v = 250 * 0.88
S2(1, 2, r'一條拉緊的弦線以 250 Hz 的頻率振動，弦線上橫波的波長為 0.88 m。求弦線上的波速。',
   r'A stretched string vibrates at a frequency of 250 Hz. The wavelength of the transverse waves on the string is 0.88 m. Find the wave speed on the string.',
   r'$v=f\lambda=250\times0.88$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % sf(v), r'$v=f\lambda=250\times0.88$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % sf(v))
assert sf(v) == '220'

# S2 易
lam = 1.5 / 6.0
S2(1, 2, r'一列水波以 1.5 m s$^{-1}$ 的速率傳播，頻率為 6.0 Hz。求水波的波長，以 cm 為單位。',
   r'A water wave travels at 1.5 m s$^{-1}$ with a frequency of 6.0 Hz. Find its wavelength in cm.',
   r'$\lambda=\dfrac{1.5}{6.0}=0.25$ m \quad 1M\\$=25$ cm \quad 1A', r'$\lambda=\dfrac{1.5}{6.0}=0.25$ m \quad 1M\\$=25$ cm \quad 1A')
assert near(lam, 0.25)

# S3 易
v = 0.36 / 16e-3
S2(1, 2, r'一列沿彈簧傳播的縱波的周期為 16 ms，波長為 0.36 m。求波速。',
   r'A longitudinal wave travelling along a spring has a period of 16 ms and a wavelength of 0.36 m. Find the wave speed.',
   r'$v=\dfrac{\lambda}{T}=\dfrac{0.36}{16\times10^{-3}}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % sf(v),
   r'$v=\dfrac{\lambda}{T}=\dfrac{0.36}{16\times10^{-3}}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % sf(v))
assert sf(v) == '22.5'

# S4 易
lam = 1480 / 4.0e3
S2(1, 2, r'一部水底發聲器發出頻率為 4.0 kHz 的聲音，聲音在水中的速率為 1480 m s$^{-1}$。求聲音在水中的波長，以 cm 為單位。',
   r'An underwater sound source emits sound of frequency 4.0 kHz. The speed of sound in water is 1480 m s$^{-1}$. Find the wavelength of the sound in water in cm.',
   r'$\lambda=\dfrac{1480}{4.0\times10^{3}}$ \quad 1M\\$=0.37$ m $=37$ cm \quad 1A', r'$\lambda=\dfrac{1480}{4.0\times10^{3}}$ \quad 1M\\$=0.37$ m $=37$ cm \quad 1A')
assert sf(lam, 2) == '0.37'

# S5 中
lam = 27 / 9
v = 8 * lam
S2(2, 3, r'在水波槽中，直起波器以 8.0 Hz 振動。從上方看，第 1 條至第 10 條波峰相距 27 cm。求水波的速率，以 cm s$^{-1}$ 為單位。',
   r'In a ripple tank, a straight dipper vibrates at 8.0 Hz. Seen from above, the 1st crest and the 10th crest are 27 cm apart. Find the speed of the water waves in cm s$^{-1}$.',
   r'$\lambda=\dfrac{27}{9}=3.0$ cm \quad 1M\\$v=8.0\times3.0$ \quad 1M\\$=%s$ cm s$^{-1}$ \quad 1A' % sf(v, 2),
   r'$\lambda=\dfrac{27}{9}=3.0$ cm \quad 1M\\$v=8.0\times3.0$ \quad 1M\\$=%s$ cm s$^{-1}$ \quad 1A' % sf(v, 2))
assert sf(v, 2) == '24'

# S6 中
f = 15 / 6.0
v = f * 0.48
S2(2, 3, r'池塘中一個軟木塞在 6.0 s 內完成 15 次全振動，相鄰兩個波峰相距 0.48 m。求水波的速率。',
   r'A cork on a pond makes 15 complete oscillations in 6.0 s. Two adjacent crests are 0.48 m apart. Find the speed of the water waves.',
   r'$f=\dfrac{15}{6.0}=2.5$ Hz \quad 1M\\$v=2.5\times0.48$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % sf(v, 2),
   r'$f=\dfrac{15}{6.0}=2.5$ Hz \quad 1M\\$v=2.5\times0.48$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % sf(v, 2))
assert sf(v, 2) == '1.2'

# S7 中
lB = 1.8 / 4.0
S2(2, 2, r'一列頻率為 4.0 Hz 的橫波在繩 P 中的波長為 0.75 m。波經接合處傳入繩 Q 後，速率變為 1.8 m s$^{-1}$。求波在繩 Q 中的波長。',
   r'A transverse wave of frequency 4.0 Hz has a wavelength of 0.75 m in rope P. After passing through a join into rope Q, its speed becomes 1.8 m s$^{-1}$. Find the wavelength in rope Q.',
   r'頻率不變，$\lambda=\dfrac{1.8}{4.0}$ \quad 1M\\$=%s$ m \quad 1A' % sf(lB, 2), r'The frequency is unchanged, $\lambda=\dfrac{1.8}{4.0}$ \quad 1M\\$=%s$ m \quad 1A' % sf(lB, 2))
assert sf(lB, 2) == '0.45'

# S8 中
l2 = 16 * 0.45 / 40
S2(2, 2, r'振動器以 16 Hz 在一條繩上產生波長為 0.45 m 的橫波。把頻率調高至 40 Hz，繩的張力不變。求新的波長。',
   r'A vibrator produces transverse waves of wavelength 0.45 m on a rope at 16 Hz. The frequency is increased to 40 Hz with the tension unchanged. Find the new wavelength.',
   r'$v=16\times0.45=7.2$ m s$^{-1}$（不變）\quad 1M\\$\lambda=\dfrac{7.2}{40}=%s$ m \quad 1A' % sf(l2, 2),
   r'$v=16\times0.45=7.2$ m s$^{-1}$ (unchanged) \quad 1M\\$\lambda=\dfrac{7.2}{40}=%s$ m \quad 1A' % sf(l2, 2))
assert sf(l2, 2) == '0.18'

# S9 易
f = 2.4 / 0.16
S2(1, 2, r'一列橫波以 2.4 m s$^{-1}$ 的速率沿繩傳播。一個波峰與相鄰波谷之間的水平距離為 8.0 cm。求波的頻率。',
   r'A transverse wave travels along a rope at 2.4 m s$^{-1}$. The horizontal distance between a crest and the adjacent trough is 8.0 cm. Find the frequency of the wave.',
   r'$\lambda=2\times8.0=16$ cm \quad 1M\\$f=\dfrac{2.4}{0.16}=%s$ Hz \quad 1A' % sf(f, 2), r'$\lambda=2\times8.0=16$ cm \quad 1M\\$f=\dfrac{2.4}{0.16}=%s$ Hz \quad 1A' % sf(f, 2))
assert sf(f, 2) == '15'

# S10 中
T = 2 * 12e-3
v = 0.48 / T
S2(2, 3, r'弦線上一個粒子由最高點移到最低點需時 12 ms。弦線上的波的波長為 0.48 m。求波速。',
   r'A particle on a string takes 12 ms to move from its highest point to its lowest point. The wavelength of the wave on the string is 0.48 m. Find the wave speed.',
   r'$T=2\times12=24$ ms \quad 1M\\$v=\dfrac{0.48}{0.024}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % sf(v, 2),
   r'$T=2\times12=24$ ms \quad 1M\\$v=\dfrac{0.48}{0.024}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % sf(v, 2))
assert sf(v, 2) == '20'

# S11 中
lam = 9.0 * 12
t = 2700 / 9.0
S2(2, 3, r'遠洋的湧浪以 9.0 m s$^{-1}$ 的速率傳播，周期為 12 s。求湧浪的波長，以及一個波峰傳播 2.7 km 所需的時間。',
   r'Ocean swell travels at 9.0 m s$^{-1}$ with a period of 12 s. Find the wavelength of the swell and the time for a crest to travel 2.7 km.',
   r'$\lambda=vT=9.0\times12=%s$ m \quad 1M+1A\\$t=\dfrac{2700}{9.0}=%s$ s \quad 1A' % (sf(lam), sf(t)),
   r'$\lambda=vT=9.0\times12=%s$ m \quad 1M+1A\\$t=\dfrac{2700}{9.0}=%s$ s \quad 1A' % (sf(lam), sf(t)))
assert sf(lam) == '108' and sf(t) == '300'

# S12 易
v = 0.50e3 * 2.9
S2(1, 2, r'一列頻率為 0.50 kHz 的縱波在某液體中傳播，波長為 2.9 m。求波在該液體中的速率。',
   r'A longitudinal wave of frequency 0.50 kHz travels in a liquid with a wavelength of 2.9 m. Find the speed of the wave in the liquid.',
   r'$v=(0.50\times10^{3})(2.9)$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % sf(v), r'$v=(0.50\times10^{3})(2.9)$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % sf(v))
assert sf(v) == '1450'

# S13 難
f = 30 / 2 / 5.0
v = f * 1.2
S2(3, 3, r'一列橫波沿繩傳播，波長為 1.2 m。繩上一個粒子在 5.0 s 內通過平衡位置 30 次。求波速。',
   r'A transverse wave of wavelength 1.2 m travels along a rope. A particle on the rope passes through its equilibrium position 30 times in 5.0 s. Find the wave speed.',
   r'每次全振動通過平衡位置兩次，共 15 次全振動 \quad 1M\\$f=\dfrac{15}{5.0}=3.0$ Hz \quad 1M\\$v=3.0\times1.2=%s$ m s$^{-1}$ \quad 1A' % sf(v, 2),
   r'The particle passes the equilibrium position twice per oscillation, so there are 15 oscillations \quad 1M\\$f=\dfrac{15}{5.0}=3.0$ Hz \quad 1M\\$v=3.0\times1.2=%s$ m s$^{-1}$ \quad 1A' % sf(v, 2))
assert sf(v, 2) == '3.6'

# S14 中
lam = 3.2 / 6.0
n = 2.0 / lam
S2(2, 3, r'一條長 2.0 m 的繩被一個 6.0 Hz 的振動器帶動，繩上的波速為 3.2 m s$^{-1}$。繩上同一時刻有多少個波？',
   r'A rope of length 2.0 m is driven by a 6.0 Hz vibrator. The wave speed on the rope is 3.2 m s$^{-1}$. How many waves are there on the rope at any instant?',
   r'$\lambda=\dfrac{3.2}{6.0}=0.533$ m \quad 1M\\波數 $=\dfrac{2.0}{0.533}$ \quad 1M\\$=%s$ \quad 1A' % sf(n),
   r'$\lambda=\dfrac{3.2}{6.0}=0.533$ m \quad 1M\\Number of waves $=\dfrac{2.0}{0.533}$ \quad 1M\\$=%s$ \quad 1A' % sf(n))
assert sf(n) == '3.75'

# S15 中
v = 16 / 5.0
t = 480 / v
S2(2, 3, r'在碼頭觀察，每 5.0 s 便有一個波峰經過碼頭的一條柱，海浪的波長為 16 m。一個波峰要多少時間才能傳播 0.48 km？',
   r'At a pier, a crest passes a post every 5.0 s. The wavelength of the waves is 16 m. How long does a crest take to travel 0.48 km?',
   r'$v=\dfrac{\lambda}{T}=\dfrac{16}{5.0}=%s$ m s$^{-1}$ \quad 1M+1A\\$t=\dfrac{480}{%s}=%s$ s \quad 1A' % (sf(v, 2), sf(v, 2), sf(t, 2)),
   r'$v=\dfrac{\lambda}{T}=\dfrac{16}{5.0}=%s$ m s$^{-1}$ \quad 1M+1A\\$t=\dfrac{480}{%s}=%s$ s \quad 1A' % (sf(v, 2), sf(v, 2), sf(t, 2)))
assert sf(v, 2) == '3.2' and sf(t, 2) == '150'

# S16 難
f1 = 3 * 0.40 / (0.50 - 0.40)
v = f1 * 0.50
S2(3, 3, r'在一條張力固定的弦線上，把振動器的頻率增加 3.0 Hz 後，波長由 50 cm 減至 40 cm。求原來的頻率及弦線上的波速。',
   r'On a string of fixed tension, when the frequency of the vibrator is increased by 3.0 Hz, the wavelength decreases from 50 cm to 40 cm. Find the original frequency and the wave speed on the string.',
   r'$f(0.50)=(f+3.0)(0.40)$ \quad 1M\\$f=%s$ Hz \quad 1A\\$v=12\times0.50=%s$ m s$^{-1}$ \quad 1A' % (sf(f1, 2), sf(v, 2)),
   r'$f(0.50)=(f+3.0)(0.40)$ \quad 1M\\$f=%s$ Hz \quad 1A\\$v=12\times0.50=%s$ m s$^{-1}$ \quad 1A' % (sf(f1, 2), sf(v, 2)))
assert sf(f1, 2) == '12' and sf(v, 2) == '6.0'

# S17 難
lam = 1.8 / 3
v = 1.8 / 0.60
f = v / lam
S2(3, 3, r'某一時刻，繩上一個波峰與它前方的第 4 個波峰（中間還有兩個波峰）相距 1.8 m。這個波峰需時 0.60 s 才傳到該第 4 個波峰原來的位置。求波的頻率。',
   r'At a certain instant, a crest on a rope is 1.8 m from the 4th crest in front of it (there are two crests in between). The crest takes 0.60 s to reach the original position of that 4th crest. Find the frequency of the wave.',
   r'$\lambda=\dfrac{1.8}{3}=0.60$ m \quad 1M\\$v=\dfrac{1.8}{0.60}=3.0$ m s$^{-1}$ \quad 1M\\$f=\dfrac{3.0}{0.60}=%s$ Hz \quad 1A' % sf(f, 2),
   r'$\lambda=\dfrac{1.8}{3}=0.60$ m \quad 1M\\$v=\dfrac{1.8}{0.60}=3.0$ m s$^{-1}$ \quad 1M\\$f=\dfrac{3.0}{0.60}=%s$ Hz \quad 1A' % sf(f, 2))
assert sf(f, 2) == '5.0'

# S18 中
f = 5.0 / 0.20
vB = f * 0.12
S2(2, 2, r'一列波在介質 A 中的速率為 5.0 m s$^{-1}$，波長為 20 cm。它進入介質 B 後，波長變為 12 cm。求波在 B 中的速率。',
   r'A wave travels in medium A at 5.0 m s$^{-1}$ with a wavelength of 20 cm. After entering medium B, its wavelength becomes 12 cm. Find the wave speed in B.',
   r'$f=\dfrac{5.0}{0.20}=25$ Hz（不變）\quad 1M\\$v_B=25\times0.12=%s$ m s$^{-1}$ \quad 1A' % sf(vB, 2),
   r'$f=\dfrac{5.0}{0.20}=25$ Hz (unchanged) \quad 1M\\$v_B=25\times0.12=%s$ m s$^{-1}$ \quad 1A' % sf(vB, 2))
assert sf(vB, 2) == '3.0'

# S19 中
f = 0.80e3
lam = 5000 / f
T = 1 / f
S2(2, 3, r'一列頻率為 0.80 kHz 的縱波在一條鋁棒中以 5000 m s$^{-1}$ 的速率傳播。求波長，以及波的周期（以 ms 為單位）。',
   r'A longitudinal wave of frequency 0.80 kHz travels along an aluminium rod at 5000 m s$^{-1}$. Find the wavelength and the period of the wave (in ms).',
   r'$\lambda=\dfrac{5000}{0.80\times10^{3}}$ \quad 1M\\$=%s$ m \quad 1A\\$T=\dfrac{1}{800}=%s$ ms \quad 1A' % (sf(lam), sf(T * 1e3)),
   r'$\lambda=\dfrac{5000}{0.80\times10^{3}}$ \quad 1M\\$=%s$ m \quad 1A\\$T=\dfrac{1}{800}=%s$ ms \quad 1A' % (sf(lam), sf(T * 1e3)))
assert sf(lam) == '6.25' and sf(T * 1e3) == '1.25'

# S20 難
v = 36 / 1.5
lam = v / 6.0
n = 36 / lam
S2(3, 3, r'在 $t=0$，直起波器開始以 6.0 Hz 在靜止的水面上振動。在 $t=1.5$ s，水波的前端離直起波器 36 cm。求水波的波長，以及此時直起波器與前端之間有多少個完整的波。',
   r'At $t=0$, a straight dipper starts to vibrate at 6.0 Hz on still water. At $t=1.5$ s, the front of the water waves is 36 cm from the dipper. Find the wavelength of the water waves and the number of complete waves between the dipper and the front at this moment.',
   r'$v=\dfrac{36}{1.5}=24$ cm s$^{-1}$ \quad 1M\\$\lambda=\dfrac{24}{6.0}=4.0$ cm \quad 1A\\波數 $=\dfrac{36}{4.0}=9$（或 $6.0\times1.5=9$）\quad 1A',
   r'$v=\dfrac{36}{1.5}=24$ cm s$^{-1}$ \quad 1M\\$\lambda=\dfrac{24}{6.0}=4.0$ cm \quad 1A\\Number of waves $=\dfrac{36}{4.0}=9$ (or $6.0\times1.5=9$) \quad 1A')
assert near(n, 9)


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
        for k, v in q.items():
            if isinstance(v, str):
                assert '<br' not in v and '上題' not in v
    cnt = Counter((q['topic'], q['kind']) for q in Q)
    assert cnt == {('terms', 'MC'): 50, ('terms', 'SQ'): 30, ('terms', 'S'): 20}, cnt
    dd = Counter(q['diff'] for q in Q)
    assert len(Q) == 100 and 25 <= dd[1] <= 35 and 45 <= dd[2] <= 55 and 15 <= dd[3] <= 25, dd
    ans = Counter(q['answer'] for q in Q if q['kind'] == 'MC')
    assert all(11 <= ans[x] <= 14 for x in 'ABCD'), ans
    return dd, ans


_selfcheck()
