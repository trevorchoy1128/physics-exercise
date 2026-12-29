# D5 新題：批次 D5-b6（量度及研究磁場的實驗、影響磁場的因素）——以指南針偏轉、鐵屑及磁針作圖實驗、數據分析及誤差為主
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import math
from decimal import Decimal, ROUND_HALF_UP
from figlib import thermometer, bulb  # noqa: F401（本批未用溫度計／燈泡圖）

TOPICS = {'exp': {'zh': '量度及研究磁場的實驗', 'en': 'Experiments on magnetic fields'},
          'factors': {'zh': '影響磁場的因素', 'en': 'Factors affecting magnetic field'}}
MU = 4 * math.pi * 1e-7
K = MU / (2 * math.pi)   # 2e-7
MU0_ZH = r'（$\mu_0=4\pi\times10^{-7}$ T m A$^{-1}$）'
MU0_EN = r'($\mu_0=4\pi\times10^{-7}$ T m A$^{-1}$)'


# ---------------- 數字格式 ----------------
def _q(x, d):
    return Decimal(repr(float('%.12g' % x))).quantize(Decimal(1).scaleb(-d), rounding=ROUND_HALF_UP)


def sf(x, n=3):
    """x 取 n 位有效數字（ROUND_HALF_UP，保留尾 0）。"""
    if x == 0:
        return '0'
    ex = math.floor(math.log10(abs(float('%.12g' % x))))
    d = n - 1 - ex
    v = _q(x, d)
    if abs(v) >= Decimal(10) ** (ex + 1):
        d -= 1
        v = _q(x, d)
    if d < 0:
        return '%d' % int(v)
    return '%.*f' % (d, v)


def sci(x, n=3):
    """科學記數（不含 $）。"""
    e = math.floor(math.log10(abs(x)))
    m = _q(x / 10 ** e, n - 1)
    if abs(m) >= 10:
        e += 1
        m = _q(x / 10 ** e, n - 1)
    return r'%s\times10^{%d}' % ('%.*f' % (n - 1, m), e)


def S_(x, n=3):
    """$科學記數$"""
    return '$' + sci(x, n) + '$'


def mT(x, n=3):
    """T → mT 字串（有效數字 n）"""
    return sf(x * 1e3, n)


def ang(x):
    """角度取整數（ROUND_HALF_UP），數學模式。"""
    return r'$%d^\circ$' % int(_q(x, 0))


def angn(x):
    return '%d' % int(_q(x, 0))


def atand(x):
    return math.degrees(math.atan(x))


def tand(x):
    return math.tan(math.radians(x))


# ---------------- 圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round,line width=0.6pt,>={Stealth[length=2.2mm]}]'
END = r'\end{tikzpicture}'

LAB = {'zh': {'compass': '指南針', 'supply': '直流電源', 'card': '水平卡紙', 'N': '北', 'E': '東', 'W': '西', 'S': '南',
              'top': '俯視圖', 'sol': '螺線管'},
       'en': {'compass': 'compass', 'supply': 'd.c. supply', 'card': 'horizontal card', 'N': 'N', 'E': 'E', 'W': 'W', 'S': 'S',
              'top': 'top view', 'sol': 'solenoid'}}

def odot(x, y, r=0.16):
    return r'\draw[line width=0.7pt] (%.3f,%.3f) circle (%.3f); \fill (%.3f,%.3f) circle (%.3f);' % (x, y, r, x, y, r * 0.28)


def otimes(x, y, r=0.16):
    d = r * 0.7071
    return (r'\draw[line width=0.7pt] (%.3f,%.3f) circle (%.3f);' % (x, y, r) +
            r'\draw[line width=0.7pt] (%.3f,%.3f) -- (%.3f,%.3f) (%.3f,%.3f) -- (%.3f,%.3f);' % (x - d, y - d, x + d, y + d, x - d, y + d, x + d, y - d))


def arrow_mid(x1, y1, x2, y2, opt='thick'):
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    return (r'\draw[%s,-{Stealth[length=2.4mm]}] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, x1, y1, mx, my) +
            r'\draw[%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, mx, my, x2, y2))



def _ammeter(x1, y1, x2, y2):
    """由 (x1,y1) 至 (x2,y2) 的直線段中間畫安培計（圓圈內寫 A）。"""
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    L = math.hypot(x2 - x1, y2 - y1); ux, uy = (x2 - x1) / L, (y2 - y1) / L
    r = 0.28
    return (r'\draw (%.3f,%.3f) -- (%.3f,%.3f) (%.3f,%.3f) -- (%.3f,%.3f);' % (x1, y1, mx - r * ux, my - r * uy, mx + r * ux, my + r * uy, x2, y2) +
            r'\draw[fill=white] (%.3f,%.3f) circle (%.3f); \node[font=\footnotesize] at (%.3f,%.3f) {A};' % (mx, my, r, mx, my))


def _rheostat(x1, y1, x2, y2):
    """直線段中間畫可變電阻器（長方形加斜箭咀）。"""
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    L = math.hypot(x2 - x1, y2 - y1); ux, uy = (x2 - x1) / L, (y2 - y1) / L
    h, w = 0.4, 0.14
    px, py = -uy, ux
    b = r'\draw (%.3f,%.3f) -- (%.3f,%.3f) (%.3f,%.3f) -- (%.3f,%.3f);' % (x1, y1, mx - h * ux, my - h * uy, mx + h * ux, my + h * uy, x2, y2)
    b += r'\draw[fill=white] (%.3f,%.3f) -- (%.3f,%.3f) -- (%.3f,%.3f) -- (%.3f,%.3f) -- cycle;' % (
        mx - h * ux - w * px, my - h * uy - w * py, mx + h * ux - w * px, my + h * uy - w * py,
        mx + h * ux + w * px, my + h * uy + w * py, mx - h * ux + w * px, my - h * uy + w * py)
    b += r'\draw[-{Stealth[length=1.8mm]}] (%.3f,%.3f) -- (%.3f,%.3f);' % (mx - 0.5 * ux - 0.32 * px, my - 0.5 * uy - 0.32 * py, mx + 0.5 * ux + 0.32 * px, my + 0.5 * uy + 0.32 * py)
    return b





def needle(x, y, R, a):
    """指南針指針：a 為由北（向上）順時針量的角度（度）。N 半黑色。"""
    s, c = math.sin(math.radians(a)), math.cos(math.radians(a))
    L, w = 0.82 * R, 0.13 * R
    tn = (x + L * s, y + L * c)
    ts = (x - L * s, y - L * c)
    p1 = (x + w * c, y - w * s)
    p2 = (x - w * c, y + w * s)
    b = r'\fill (%.3f,%.3f) -- (%.3f,%.3f) -- (%.3f,%.3f) -- cycle;' % (tn + p1 + p2)
    b += r'\draw[fill=white] (%.3f,%.3f) -- (%.3f,%.3f) -- (%.3f,%.3f) -- cycle;' % (ts + p1 + p2)
    b += r'\fill (%.3f,%.3f) circle (%.3f);' % (x, y, 0.05 * R + 0.02)
    return b


def compass(x, y, R, a, fill=True):
    b = r'\draw[thick%s] (%.3f,%.3f) circle (%.3f);' % (',fill=white' if fill else '', x, y, R)
    return b + needle(x, y, R, a)


def northarrow(x, y, lang, L=0.9):
    return r'\draw[->,thick] (%.3f,%.3f) -- (%.3f,%.3f) node[above,inner sep=2pt] {%s};' % (x, y, x, y + L, LAB[lang]['N'])


def wire_compass(lang, rlab='$r$', up=True):
    """側視：豎直長直導線穿過水平卡紙，指南針放在卡紙上導線正北 r 處。左面為電路。"""
    t = LAB[lang]
    b = PIC
    xw = 0.4
    b += r'\draw[fill=gray!10] (-1.8,-0.45) -- (3.6,-0.45) -- (4.4,0.35) -- (-1.0,0.35) -- cycle;'
    b += r'\node[font=\footnotesize,anchor=north west] at (0.65,-0.5) {%s};' % t['card']
    b += r'\draw[line width=1.5pt] (%.3f,-0.05) -- (%.3f,2.4);' % (xw, xw)
    b += r'\draw[line width=1.5pt] (%.3f,-0.45) -- (%.3f,-2.1);' % (xw, xw)
    b += r'\fill (%.3f,-0.05) ellipse (0.09 and 0.04);' % xw
    if up:
        b += r'\draw[-{Stealth[length=2.6mm]},thick] (%.3f,1.1) -- (%.3f,1.9);' % (xw + 0.3, xw + 0.3)
    else:
        b += r'\draw[-{Stealth[length=2.6mm]},thick] (%.3f,1.9) -- (%.3f,1.1);' % (xw + 0.3, xw + 0.3)
    b += r'\node[right] at (%.3f,1.5) {$I$};' % (xw + 0.35)
    xc = 2.2
    b += r'\draw[thick,fill=white] (%.3f,-0.05) ellipse (0.5 and 0.2);' % xc
    b += r'\fill (%.3f,-0.05) -- (%.3f,-0.01) -- (%.3f,-0.09) -- cycle;' % (xc + 0.4, xc, xc)
    b += r'\draw[fill=white] (%.3f,-0.05) -- (%.3f,-0.01) -- (%.3f,-0.09) -- cycle;' % (xc - 0.4, xc, xc)
    b += r'\node[above,font=\footnotesize] at (%.3f,0.75) {%s};' % (xc + 1.9, t['compass'])
    b += r'\draw[gray] (%.3f,0.78) -- (%.3f,0.12);' % (xc + 1.6, xc + 0.3)
    b += r'\draw[->,thick] (3.0,0.15) -- (3.75,0.15) node[right,inner sep=2pt,font=\footnotesize] {%s};' % t['N']
    b += r'\draw[gray] (%.3f,0.1) -- (%.3f,1.0) (%.3f,0.2) -- (%.3f,1.0);' % (xw, xw, xc, xc)
    b += r'\draw[{Stealth[length=1.8mm]}-{Stealth[length=1.8mm]}] (%.3f,0.85) -- (%.3f,0.85) node[midway,above,inner sep=2pt] {%s};' % (xw, xc, rlab)
    b += r'\draw (%.3f,2.4) -- (-3.0,2.4);' % xw + _ammeter(-3.0, 2.4, -3.0, 0.8) + _rheostat(-3.0, 0.8, -3.0, -0.8)
    b += r'\draw[thick,fill=white] (-3.95,-1.5) rectangle (-2.05,-0.8); \node[font=\footnotesize] at (-3.0,-1.15) {%s};' % t['supply']
    b += r'\draw (-3.0,-1.5) -- (-3.0,-2.1) -- (%.3f,-2.1);' % xw
    return b + END


def compass_top(lang, th, vec=True, side='E'):
    """俯視指南針：指針由北偏向東（side='E'）或西 th 度；右面畫磁場向量圖。"""
    t = LAB[lang]
    R = 1.1
    a = th if side == 'E' else -th
    b = PIC
    b += r'\draw[dashed,gray] (0,-1.45) -- (0,1.45);'
    b += r'\node[above,inner sep=2pt] at (0,1.45) {%s};' % t['N']
    for k in range(0, 360, 30):
        s, c = math.sin(math.radians(k)), math.cos(math.radians(k))
        b += r'\draw[gray] (%.3f,%.3f) -- (%.3f,%.3f);' % (0.92 * R * s, 0.92 * R * c, R * s, R * c)
    b += compass(0, 0, R, a, fill=False)
    sgn = 1 if side == 'E' else -1
    b += r'\draw[thin] (0,0.6) arc[start angle=90,end angle=%.2f,radius=0.6];' % (90 - a)
    b += r'\node at (%.3f,%.3f) {$\theta$};' % (sgn * 0.75 * math.sin(math.radians(abs(a) / 2)) + sgn * 0.08, 0.75 * math.cos(math.radians(abs(a) / 2)) + 0.05)
    if vec:
        x0, y0, Lh = 2.6, -1.0, 1.6
        Lb = Lh * math.tan(math.radians(th))
        b += r'\draw[->,thick] (%.3f,%.3f) -- (%.3f,%.3f) node[midway,left,inner sep=2pt] {$B_{\mathrm{H}}$};' % (x0, y0, x0, y0 + Lh)
        b += r'\draw[->,thick] (%.3f,%.3f) -- (%.3f,%.3f) node[midway,above,inner sep=2pt] {$B$};' % (x0, y0 + Lh, x0 + sgn * Lb, y0 + Lh)
        b += r'\draw[->,dashed] (%.3f,%.3f) -- (%.3f,%.3f);' % (x0, y0, x0 + sgn * Lb, y0 + Lh)
    return b + END


def sol_top(lang, arrow='left', circuit=True, turns=14, ends=None, comp=True, a=0):
    """俯視：螺線管軸沿東西方向，指南針放在管內中央（a 為指針由北偏轉角）。"""
    t = LAB[lang]
    b = PIC
    p, x0, R = 0.38, 0.2, 0.75
    xe = x0 + turns * p
    xc = (x0 + xe) / 2
    b += r'\draw[gray] (0,%.3f) -- (%.3f,%.3f) (0,%.3f) -- (%.3f,%.3f);' % (R, xe + 0.2, R, -R, xe + 0.2, -R)
    for i in range(turns):
        xi = x0 + i * p
        b += r'\draw[gray,dashed] (%.3f,%.3f) -- (%.3f,%.3f);' % (xi + p / 2, R, xi + p, -R)
    for i in range(turns):
        xi = x0 + i * p
        b += r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (xi, -R, xi + p / 2, R)
    if comp:
        b += compass(xc, 0, 0.5, a)
    if ends:
        b += r'\node[left] at (-0.05,0) {%s}; \node[right] at (%.3f,0) {%s};' % (ends[0], xe + 0.25, ends[1])
    b += northarrow(xe + 1.9, 0.2, lang)
    b += r'\node[font=\footnotesize] at (%.3f,%.3f) {(%s)};' % (xe + 1.9, -0.3, t['top'])
    if circuit:
        b += r'\draw (%.3f,%.3f) -- (%.3f,-2.4);' % (x0, -R, x0) + _ammeter(x0, -2.4, 1.9, -2.4) + _rheostat(1.9, -2.4, 3.5, -2.4)
        b += r'\draw[thick,fill=white] (3.5,-2.75) rectangle (5.4,-2.05); \node[font=\footnotesize] at (4.45,-2.4) {%s};' % t['supply']
        b += r'\draw (5.4,-2.4) -- (%.3f,-2.4) -- (%.3f,%.3f);' % (xe, xe, -R)
    else:
        b += r'\draw (%.3f,%.3f) -- (%.3f,-1.4) (%.3f,%.3f) -- (%.3f,-1.4);' % (x0, -R, x0, xe, -R, xe)
    if arrow == 'left':
        b += r'\draw[-{Stealth[length=2.4mm]},thick] (%.3f,-1.6) -- (%.3f,-1.0); \node[left] at (%.3f,-1.3) {$I$};' % (x0 - 0.2, x0 - 0.2, x0 - 0.2)
    return b + END


def filings(lang, cur='out'):
    """俯視：豎直載電流導線穿過水平卡紙，卡紙上鐵屑排成同心圓。"""
    b = PIC + r'\draw (-2.3,-2.3) rectangle (2.3,2.3);'
    import random
    rnd = random.Random(5)
    for r in (0.6, 0.95, 1.35, 1.8):
        n = int(2 * math.pi * r / 0.16)
        for k in range(n):
            a0 = 2 * math.pi * (k + rnd.random() * 0.3) / n
            rr = r + (rnd.random() - 0.5) * 0.08
            da = (0.06 + 0.06 * rnd.random()) / rr
            b += r'\draw[line width=0.9pt,gray!70!black] (%.3f,%.3f) -- (%.3f,%.3f);' % (rr * math.cos(a0), rr * math.sin(a0), rr * math.cos(a0 + da), rr * math.sin(a0 + da))
    b += odot(0, 0, 0.2) if cur == 'out' else otimes(0, 0, 0.2)
    return b + END


def pcompasses(lang, cur, pts, northa=True):
    """俯視：導線在 O，數個小磁針（只畫圓圈及標籤）。"""
    b = PIC + (odot(0, 0, 0.2) if cur == 'out' else otimes(0, 0, 0.2))
    b += r'\node[below left,inner sep=6pt] at (0,0) {O};'
    for x, y, lab, pos in pts:
        b += r'\draw[thick,fill=white] (%.3f,%.3f) circle (0.3); \node[%s,inner sep=11pt] at (%.3f,%.3f) {%s};' % (x, y, pos, x, y, lab)
    if northa:
        b += northarrow(2.8, 0.6, lang)
    return b + END


def neutral_fig(lang, cur='out', d=None):
    t = LAB[lang]
    b = PIC + r'\draw[dashed,gray] (-3.0,0) -- (3.0,0);'
    b += r'\node[left] at (-3.0,0) {%s}; \node[right] at (3.0,0) {%s};' % (t['W'], t['E'])
    b += (odot(0, 0, 0.2) if cur == 'out' else otimes(0, 0, 0.2))
    b += r'\node[below,inner sep=9pt] at (0,0) {O};'
    b += northarrow(3.4, 0.5, lang)
    return b + END



def _tick(v):
    s = ('%.6f' % v).rstrip('0').rstrip('.')
    return s if s not in ('-0', '') else '0'


def graph(xlab, ylab, nx, ny, xstep, ystep, xmaj=2, ymaj=2, pts=(), lines=(), curve=None, u=0.45, labs=(), ofs=None):
    """方格紙線圖：nx×ny 方格（每格 u cm，正方形），每格代表 xstep、ystep。pts：數據點（×）。
    lines：[(x1,y1,x2,y2,標籤)] 直線（數據單位）。curve：[(x,y),...] 光滑曲線。labs：[(x,y,文字,方位)]。"""
    X = lambda v: v / xstep * u
    Y = lambda v: v / ystep * u
    W, H = nx * u, ny * u
    b = PIC
    b += r'\draw[gray!35,line width=0.3pt,step=%.3f] (0,0) grid (%.3f,%.3f);' % (u, W, H)
    b += r'\draw[gray!70,line width=0.45pt,xstep=%.3f,ystep=%.3f] (0,0) grid (%.3f,%.3f);' % (u * xmaj, u * ymaj, W, H)
    b += r'\draw[->] (0,0) -- (%.3f,0) node[right] {%s};' % (W + 0.5, xlab)
    b += r'\draw[->] (0,0) -- (0,%.3f) node[above] {%s};' % (H + 0.5, ylab)
    dx = max(0, -math.floor(math.log10(xstep * xmaj) + 1e-9))
    dy = max(0, -math.floor(math.log10(ystep * ymaj) + 1e-9))
    for i in range(0, nx + 1, xmaj):
        b += r'\node[below,font=\footnotesize] at (%.3f,0) {%s};' % (i * u, '0' if i == 0 else '%.*f' % (dx, i * xstep))
    for j in range(ymaj, ny + 1, ymaj):
        b += r'\node[left,font=\footnotesize] at (0,%.3f) {%s};' % (j * u, '%.*f' % (dy, j * ystep))
    for x, y in pts:
        px, py = X(x), Y(y)
        b += r'\draw[line width=0.8pt] (%.3f,%.3f) -- (%.3f,%.3f) (%.3f,%.3f) -- (%.3f,%.3f);' % (px - 0.09, py - 0.09, px + 0.09, py + 0.09, px - 0.09, py + 0.09, px + 0.09, py - 0.09)
    for ln in lines:
        x1, y1, x2, y2 = ln[:4]
        b += r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (X(x1), Y(y1), X(x2), Y(y2))
        if len(ln) > 4 and ln[4]:
            b += r'\node[above left,inner sep=2pt] at (%.3f,%.3f) {%s};' % (X(x2), Y(y2), ln[4])
    if curve:
        b += r'\draw[thick] plot[smooth] coordinates {%s};' % ' '.join('(%.3f,%.3f)' % (X(x), Y(y)) for x, y in curve)
    for x, y, s, pos in labs:
        b += r'\node[%s,inner sep=2pt] at (%.3f,%.3f) {%s};' % (pos, X(x), Y(y), s)
    return b + END


def table(rows, hw=2.6, cw=1.5, rh=0.62):
    """rows: [(標題, [值...]), ...]，每行一列。"""
    ncol = len(rows[0][1]) + 1
    Wd = hw + (ncol - 1) * cw
    Ht = rh * len(rows)
    b = PIC + r'\draw (0,0) rectangle (%.2f,%.2f);' % (Wd, -Ht)
    for r in range(1, len(rows)):
        b += r'\draw (0,%.2f) -- (%.2f,%.2f);' % (-r * rh, Wd, -r * rh)
    for c in range(ncol - 1):
        x = hw + c * cw
        b += r'\draw (%.2f,0) -- (%.2f,%.2f);' % (x, x, -Ht)
    for r, (h, vals) in enumerate(rows):
        y = -(r + 0.5) * rh
        b += r'\node[font=\footnotesize] at (%.2f,%.2f) {%s};' % (hw / 2, y, h)
        for c, v in enumerate(vals):
            b += r'\node[font=\footnotesize] at (%.2f,%.2f) {%s};' % (hw + (c + 0.5) * cw, y, v)
    return b + END


def F(fz, fe):
    return {'fig_zh': fz, 'fig_en': fe}


def FL(fn, *a, **k):
    return {'fig_zh': fn('zh', *a, **k), 'fig_en': fn('en', *a, **k)}


# ---------------- 題目 helper ----------------
Q = []
CHECK = []


def mc(diff, topic, zh, en, correct, wrong, letter, why_zh, why_en, **kw):
    pos = 'ABCD'.index(letter)
    opts = list(wrong)
    opts.insert(pos, correct)
    assert len(opts) == 4
    d = {'kind': 'MC', 'diff': diff, 'topic': topic, 'zh': zh, 'en': en, 'answer': letter,
         'why_zh': why_zh, 'why_en': why_en,
         '_c': (correct[0], correct[1]) if isinstance(correct, tuple) else (correct, correct)}
    if any(isinstance(o, tuple) for o in opts):
        oz = [o[0] if isinstance(o, tuple) else o for o in opts]
        oe = [o[1] if isinstance(o, tuple) else o for o in opts]
        d['opts_zh'], d['opts_en'] = oz, oe
        CHECK.append((len(Q), oz, correct[0] if isinstance(correct, tuple) else correct, letter))
        CHECK.append((len(Q), oe, correct[1] if isinstance(correct, tuple) else correct, letter))
    else:
        d['opts'] = opts
        CHECK.append((len(Q), opts, correct, letter))
    d.update(kw)
    Q.append(d)


def st(k):
    m = {'1': ('只有 (1)', '(1) only'), '2': ('只有 (2)', '(2) only'), '3': ('只有 (3)', '(3) only'),
         '12': ('只有 (1) 和 (2)', '(1) and (2) only'), '13': ('只有 (1) 和 (3)', '(1) and (3) only'),
         '23': ('只有 (2) 和 (3)', '(2) and (3) only'), '123': ('(1)、(2) 和 (3)', '(1), (2) and (3)')}
    return m[k]


def sq(diff, topic, zh, en, parts, **kw):
    d = {'kind': 'SQ', 'diff': diff, 'topic': topic, 'zh': zh, 'en': en, 'parts': parts}
    d.update(kw)
    Q.append(d)


def P(marks, lines, zh, en, ms_zh, ms_en, mark, **kw):
    d = {'marks': marks, 'lines': lines, 'zh': zh, 'en': en, 'ms_zh': ms_zh, 'ms_en': ms_en, 'mark': mark}
    d.update(kw)
    return d


def s_calc(diff, topic, marks, lines, zh, en, az, ae, **kw):
    d = {'kind': 'S', 'diff': diff, 'topic': topic, 'marks': marks, 'lines': lines, 'zh': zh, 'en': en,
         'ans_zh': az, 'ans_en': ae}
    d.update(kw)
    Q.append(d)


EX, FA = 'exp', 'factors'


SETUP_ZH = '一名學生用圖示裝置研究一條豎直長直導線所產生的磁場。導線穿過一張水平卡紙，一個小指南針放在卡紙上、導線的正北方，指南針中心與導線相距 $r$。未接通電流時，指南針指向北。'
SETUP_EN = 'A student uses the set-up shown to study the magnetic field produced by a long straight vertical wire. The wire passes through a horizontal card, and a small compass is placed on the card due north of the wire, with its centre a distance $r$ from the wire. Before the current is switched on, the compass points north.'
SOL_ZH = '一個長螺線管水平放置，其軸沿東西方向。一個小指南針放在螺線管內的中央（如圖，俯視）。未接通電流時，指南針指向北。'
SOL_EN = 'A long solenoid is placed horizontally with its axis along the east–west direction. A small compass is placed at the centre inside the solenoid (top view shown). Before the current is switched on, the compass points north.'


def BH_(v):
    return r'$B_{\mathrm{H}}=%s$ T' % sci(v, 2)


BHZ = '地磁場的水平分量 '
BHE = 'The horizontal component of the Earth’s field is '
TAN_ZH = '（導線的磁場與地磁場水平分量互相垂直）'
TAN_EN = ' (the field of the wire is perpendicular to the horizontal component of the Earth’s field)'

# ======================================================================
# MC：量度及研究磁場的實驗（33 題）
# ======================================================================

# m1 易：鐵屑圖樣（有圖）
mc(1, EX, '一條豎直長直導線穿過一張水平卡紙，導線載有穩定電流。在卡紙上撒上鐵屑並輕敲卡紙，得到圖示的圖樣（俯視）。由圖樣可知導線周圍的磁場線是怎樣的？',
   'A long straight vertical wire carrying a steady current passes through a horizontal card. Iron filings are sprinkled on the card and the card is tapped gently, giving the pattern shown (top view). What does the pattern show about the field lines around the wire?',
   ('以導線為圓心的同心圓', 'concentric circles centred on the wire'),
   [('由導線向外輻射的直線', 'straight lines radiating out from the wire'),
    ('互相平行的直線', 'parallel straight lines'),
    ('由導線一邊指向另一邊的曲線', 'curves going from one side of the wire to the other')],
   'A',
   '鐵屑沿磁場線排列，圖中鐵屑排成以導線為圓心的同心圓，所以磁場線是同心圓。',
   'Iron filings line up along the field lines; here they form concentric circles centred on the wire, so the field lines are concentric circles.',
   **FL(filings))

# m2 易：鐵屑不能顯示方向
mc(1, EX, '用鐵屑顯示一個載電流螺線管周圍的磁場圖樣。鐵屑圖樣不能顯示下列哪一項？',
   'Iron filings are used to show the magnetic field pattern around a current-carrying solenoid. Which of the following can the iron filing pattern NOT show?',
   ('磁場的方向', 'the direction of the field'),
   [('磁場線的形狀', 'the shape of the field lines'),
    ('管內磁場大致均勻', 'that the field inside is roughly uniform'),
    ('磁場在哪些地方較強（鐵屑較密）', 'where the field is stronger (filings more crowded)')],
   'B',
   '鐵屑只會沿磁場線排列，兩端沒有 N、S 之分，不能顯示磁場方向；要用小磁針（作圖指南針）才能找出方向。',
   'Filings only line up along field lines and have no N or S end, so they cannot show the direction; plotting compasses are needed for that.')
Q[-1]['opts_zh'] = ['磁場線的形狀', '磁場的方向', '管內磁場大致均勻', '磁場在哪些地方較強（鐵屑較密）']
Q[-1]['opts_en'] = ['the shape of the field lines', 'the direction of the field', 'that the field inside is roughly uniform', 'where the field is stronger (filings more crowded)']

# m3 易：輕敲卡紙
mc(1, EX, '用鐵屑顯示磁場圖樣時，撒上鐵屑後要輕敲卡紙。這樣做的目的是甚麼？',
   'When iron filings are used to show a field pattern, the card is tapped gently after sprinkling the filings. What is the purpose of this?',
   ('令鐵屑克服與卡紙之間的摩擦，沿磁場線排列', 'to help the filings overcome friction with the card and line up along the field lines'),
   [('令鐵屑磁化得更強', 'to magnetise the filings more strongly'),
    ('令磁場增強', 'to make the field stronger'),
    ('令鐵屑分佈得更平均，蓋住整張卡紙', 'to spread the filings evenly over the whole card')],
   'C',
   '磁場對鐵屑的作用很弱，鐵屑與卡紙之間的摩擦會阻止它們轉動；輕敲令鐵屑稍為跳起，便可沿磁場線排列。輕敲不會令磁場增強。',
   'The magnetic forces on the filings are weak and friction with the card stops them turning; tapping lets them jump slightly and line up along the field lines. Tapping does not strengthen the field.')
Q[-1]['opts_zh'] = ['令鐵屑磁化得更強', '令磁場增強', '令鐵屑克服與卡紙之間的摩擦，沿磁場線排列', '令鐵屑分佈得更平均，蓋住整張卡紙']
Q[-1]['opts_en'] = ['to magnetise the filings more strongly', 'to make the field stronger', 'to help the filings overcome friction with the card and line up along the field lines', 'to spread the filings evenly over the whole card']

# m4 易：導線沿南北
mc(1, EX, '一名學生把一條水平長直導線放在一個指南針的正上方，用指南針的偏轉研究導線的磁場。導線應沿哪個方向放置？為甚麼？',
   'A student places a horizontal long straight wire just above a compass and uses the deflection of the compass to study the field of the wire. In which direction should the wire be laid, and why?',
   ('南北方向，令導線在指南針處的磁場沿東西方向，與地磁場水平分量垂直', 'north–south, so that the field of the wire at the compass is east–west, perpendicular to the horizontal component of the Earth’s field'),
   [('東西方向，令導線的磁場沿南北方向，與地磁場同向', 'east–west, so that the field of the wire is north–south, along the Earth’s field'),
    ('東西方向，令指南針不受地磁場影響', 'east–west, so that the compass is not affected by the Earth’s field'),
    ('任何方向都可以，偏轉角不變', 'any direction, since the deflection is the same')],
   'D',
   '導線沿南北放置時，導線正下方的磁場沿東西方向，與地磁場水平分量 $B_{\\mathrm{H}}$ 垂直，便可用 $\\tan\\theta=\\dfrac{B}{B_{\\mathrm{H}}}$。若導線沿東西方向，其磁場沿南北，指南針不會偏轉（或只會反轉）。',
   'With the wire north–south, the field just below it is east–west, perpendicular to $B_{\\mathrm{H}}$, so $\\tan\\theta=\\dfrac{B}{B_{\\mathrm{H}}}$ can be used. With the wire east–west, its field is north–south and the compass does not deflect sideways (it may only reverse).')
Q[-1]['opts_zh'] = [Q[-1]['opts_zh'][i] for i in (0, 1, 2, 3)]

# m5 易：沒有電流時指向北
mc(1, EX, SETUP_ZH + '接通電流後，指南針偏轉了一個角度 $\\theta$，然後靜止。指南針所指的方向是',
   SETUP_EN + ' After the current is switched on, the compass deflects through an angle $\\theta$ and comes to rest. The compass points along',
   ('導線的磁場與地磁場水平分量的合磁場方向', 'the direction of the resultant of the field of the wire and the horizontal component of the Earth’s field'),
   [('導線的磁場方向', 'the direction of the field of the wire'),
    ('地磁場水平分量的方向', 'the direction of the horizontal component of the Earth’s field'),
    ('由導線指向指南針的方向', 'the direction from the wire to the compass')],
   'A',
   '指南針沿它所在位置的合磁場方向指向。合磁場由導線的磁場（東西方向）與地磁場水平分量（向北）合成，所以指南針偏離北方 $\\theta$，$\\tan\\theta=\\dfrac{B}{B_{\\mathrm{H}}}$。',
   'A compass points along the resultant field at its position: the resultant of the wire’s field (east–west) and the horizontal Earth’s field (north), so it is deflected by $\\theta$ from north with $\\tan\\theta=\\dfrac{B}{B_{\\mathrm{H}}}$.',
   **FL(wire_compass))

# m6 中：45° → B = BH
mc(2, EX, '一個指南針放在一條沿南北方向的水平長直導線正下方。接通電流後，指南針偏轉 $45^\\circ$。' + BHZ + BH_(4.0e-5) + '。導線在指南針處所產生的磁場是多少？',
   'A compass is placed just below a horizontal long straight wire lying north–south. When the current is switched on, the compass deflects by $45^\\circ$. ' + BHE + BH_(4.0e-5) + '. What is the field due to the wire at the compass?',
   '$4.0\\times10^{-5}$ T', ['$2.8\\times10^{-5}$ T', '$5.7\\times10^{-5}$ T', '$8.0\\times10^{-5}$ T'], 'B',
   r'$B=B_{\mathrm{H}}\tan45^\circ=4.0\times10^{-5}$ T。$2.8\times10^{-5}$ 誤用 $\sin45^\circ$；$5.7\times10^{-5}$ 誤用 $\dfrac{B_{\mathrm{H}}}{\cos45^\circ}$（合磁場）；$8.0\times10^{-5}$ 把兩者相加。',
   r'$B=B_{\mathrm{H}}\tan45^\circ=4.0\times10^{-5}$ T. $2.8\times10^{-5}$ uses $\sin45^\circ$; $5.7\times10^{-5}$ is the resultant $\dfrac{B_{\mathrm{H}}}{\cos45^\circ}$; $8.0\times10^{-5}$ adds the two.')
Q[-1]['opts'] = ['$2.8\\times10^{-5}$ T', '$4.0\\times10^{-5}$ T', '$5.7\\times10^{-5}$ T', '$8.0\\times10^{-5}$ T']

# m7 中：tanθ–I 圖
mc(2, EX, '用指南針偏轉法研究長直導線的磁場：指南針與導線的距離固定，改變電流 $I$，記錄偏轉角 $\\theta$' + TAN_ZH + '。下列哪一個線圖應是經過原點的直線？',
   'The compass deflection method is used to study the field of a long straight wire: the distance between the compass and the wire is fixed, the current $I$ is varied and the deflection $\\theta$ is recorded' + TAN_EN + '. Which graph should be a straight line through the origin?',
   ('$\\tan\\theta$ 對 $I$', '$\\tan\\theta$ against $I$'),
   [('$\\theta$ 對 $I$', '$\\theta$ against $I$'),
    ('$\\sin\\theta$ 對 $I$', '$\\sin\\theta$ against $I$'),
    ('$\\tan\\theta$ 對 $\\dfrac{1}{I}$', '$\\tan\\theta$ against $\\dfrac{1}{I}$')],
   'C',
   r'$\tan\theta=\dfrac{B}{B_{\mathrm{H}}}=\dfrac{\mu_0 I}{2\pi rB_{\mathrm{H}}}\propto I$，所以 $\tan\theta$ 對 $I$ 是經過原點的直線；$\theta$ 本身不與 $I$ 成正比。',
   r'$\tan\theta=\dfrac{B}{B_{\mathrm{H}}}=\dfrac{\mu_0 I}{2\pi rB_{\mathrm{H}}}\propto I$, so $\tan\theta$ against $I$ is a straight line through the origin; $\theta$ itself is not proportional to $I$.')
Q[-1]['opts_zh'] = ['$\\theta$ 對 $I$', '$\\sin\\theta$ 對 $I$', '$\\tan\\theta$ 對 $I$', '$\\tan\\theta$ 對 $\\dfrac{1}{I}$']
Q[-1]['opts_en'] = ['$\\theta$ against $I$', '$\\sin\\theta$ against $I$', '$\\tan\\theta$ against $I$', '$\\tan\\theta$ against $\\dfrac{1}{I}$']

# m8 中：指南針放在哪裏不會向東或向西偏轉
mc(2, EX, '一條豎直長直導線穿過一張水平卡紙，導線載有穩定電流。未接通電流時，放在卡紙上的小指南針指向北。指南針與導線的距離固定，接通電流後，指南針放在導線的哪一方時，其 N 極不會向東或向西偏轉？（只考慮地磁場的水平分量。）',
   'A long straight vertical wire passes through a horizontal card and carries a steady current. Before the current is switched on, a small compass on the card points north. With the distance between the compass and the wire fixed, on which side of the wire should the compass be placed so that, after the current is switched on, its N-pole is NOT deflected towards the east or the west? (Consider only the horizontal component of the Earth’s field.)',
   ('導線的正東或正西', 'due east or due west of the wire'),
   [('導線的正北或正南', 'due north or due south of the wire'),
    ('導線的東北或西南', 'north-east or south-west of the wire'),
    ('只有導線的正南', 'due south of the wire only')],
   'D',
   r'導線的磁場線是以導線為圓心的同心圓，某點的磁場方向與「導線至該點」的連線垂直。在導線正東或正西，導線的磁場沿南北方向，與地磁場水平分量在同一直線上，合磁場仍沿南北方向，所以指南針不會向東或向西偏轉（只是合磁場變強或變弱）。在正北或正南，導線的磁場沿東西方向，指南針偏轉最大；在東北或西南，導線的磁場有東西分量，指南針也會偏轉。',
   r'The field lines of the wire are concentric circles centred on the wire, so the field at a point is perpendicular to the line from the wire to that point. Due east or due west of the wire, the wire’s field is north–south, along the same line as the horizontal Earth’s field, so the resultant is still north–south and the compass is not deflected east or west (the resultant only becomes stronger or weaker). Due north or due south, the wire’s field is east–west and the deflection is greatest; north-east or south-west, the wire’s field has an east–west component, so the compass is also deflected.')

# m9 中：電流反向
mc(2, EX, SETUP_ZH + '接通電流後，指南針由北向東偏轉 $35^\\circ$。若把電流反向（量值不變），指南針會怎樣？',
   SETUP_EN + ' When the current is switched on, the compass deflects $35^\\circ$ from north towards the east. If the current is reversed (same magnitude), what happens to the compass?',
   ('由北向西偏轉 $35^\\circ$', 'It deflects $35^\\circ$ from north towards the west.'),
   [('由北向東偏轉 $35^\\circ$', 'It deflects $35^\\circ$ from north towards the east.'),
    ('指向南', 'It points south.'),
    ('由北向西偏轉 $55^\\circ$', 'It deflects $55^\\circ$ from north towards the west.')],
   'A',
   '電流反向，導線的磁場量值不變但方向相反（由向東變為向西），與向北的地磁場合成後，指南針向西偏轉同一角度。',
   'Reversing the current reverses the wire’s field (east becomes west) without changing its magnitude, so combined with the northward Earth’s field the compass deflects by the same angle towards the west.',
   **FL(wire_compass, up=False))

# m10 難：兩方向偏轉不同
mc(3, EX, '用指南針偏轉法研究一條長直導線的磁場時，電流向一方向流動時指南針向東偏轉 $48^\\circ$；把電流反向（量值不變）後，指南針向西偏轉 $40^\\circ$。下列哪些可能是兩個偏轉角不同的原因？\\\\(1) 導線沒有準確地放在指南針的正北（或沿南北方向）\\\\(2) 附近有鐵製的物件\\\\(3) 電流太小',
   'When the compass deflection method is used to study the field of a long straight wire, the compass deflects $48^\\circ$ towards the east with the current in one direction, and $40^\\circ$ towards the west after the current is reversed (same magnitude). Which of the following are possible reasons for the different deflections?\\\\(1) the wire is not placed exactly due north of the compass (or along north–south)\\\\(2) there is an iron object nearby\\\\(3) the current is too small',
   st('12'), [st('1'), st('3'), st('123')], 'B',
   '(1) 導線的磁場不再與地磁場垂直，一個方向偏轉較多、另一方向較少。(2) 鐵製物件令指南針原來不是準確地受地磁場作用，同樣造成不對稱。(3) 電流小只會令兩個偏轉角都較小，不會令兩者不同。取兩個偏轉角的平均值可減少這類誤差。',
   '(1) The wire’s field is no longer perpendicular to the Earth’s field, so the deflection is larger one way and smaller the other. (2) An iron object disturbs the field at the compass and causes a similar asymmetry. (3) A small current makes both deflections small but not different. Averaging the two deflections reduces such errors.')
Q[-1]['opts_zh'] = [st('1')[0], st('12')[0], st('3')[0], st('123')[0]]
Q[-1]['opts_en'] = [st('1')[1], st('12')[1], st('3')[1], st('123')[1]]

# m11 易：移走鐵器
mc(1, EX, '用指南針研究導線的磁場時，鐵架、剪刀等鐵製物件應遠離指南針。原因是甚麼？',
   'When a compass is used to study the field of a wire, iron objects such as iron stands and scissors should be kept away from the compass. Why?',
   ('鐵製物件會改變指南針附近的磁場，影響偏轉', 'iron objects change the field near the compass and affect its deflection'),
   [('鐵製物件會令導線中的電流減少', 'iron objects reduce the current in the wire'),
    ('鐵製物件會令指南針失去磁性', 'iron objects demagnetise the compass'),
    ('鐵製物件會遮擋學生觀看指南針', 'iron objects block the student’s view of the compass')],
   'C',
   '鐵會被磁化，改變附近的磁場，所以指南針所指的方向不只由導線的磁場及地磁場決定。',
   'Iron becomes magnetised and changes the field nearby, so the compass direction is no longer determined only by the wire’s field and the Earth’s field.')
Q[-1]['opts_zh'] = ['鐵製物件會令導線中的電流減少', '鐵製物件會令指南針失去磁性', '鐵製物件會改變指南針附近的磁場，影響偏轉', '鐵製物件會遮擋學生觀看指南針']
Q[-1]['opts_en'] = ['iron objects reduce the current in the wire', 'iron objects demagnetise the compass', 'iron objects change the field near the compass and affect its deflection', 'iron objects block the student’s view of the compass']

# m12 中：避免接近 90°
mc(2, EX, '用指南針偏轉法量度磁場時，通常選用令偏轉角約在 $30^\\circ$ 至 $60^\\circ$ 之間的電流，而不用令偏轉角接近 $90^\\circ$ 的電流。主要原因是甚麼？',
   'When the compass deflection method is used to measure a field, the current is usually chosen so that the deflection is between about $30^\\circ$ and $60^\\circ$, not close to $90^\\circ$. What is the main reason?',
   ('$\\theta$ 接近 $90^\\circ$ 時，讀角度的小誤差會令 $\\tan\\theta$ 有很大的誤差', 'near $90^\\circ$, a small error in reading the angle gives a large error in $\\tan\\theta$'),
   [('$\\theta$ 接近 $90^\\circ$ 時，指南針會失去磁性', 'near $90^\\circ$ the compass loses its magnetism'),
    ('$\\theta$ 接近 $90^\\circ$ 時，地磁場會改變', 'near $90^\\circ$ the Earth’s field changes'),
    ('$\\theta$ 不可能大於 $45^\\circ$', '$\\theta$ cannot be larger than $45^\\circ$')],
   'D',
   r'$\tan\theta$ 在接近 $90^\circ$ 時增加得很快：例如 $\tan85^\circ\approx11.4$，$\tan86^\circ\approx14.3$，相差 $1^\circ$ 已差了約 $25\%$。偏轉角在 $45^\circ$ 左右時誤差的百分比最小。',
   r'$\tan\theta$ rises very quickly near $90^\circ$: e.g. $\tan85^\circ\approx11.4$ and $\tan86^\circ\approx14.3$, so $1^\circ$ gives about $25\%$ difference. The percentage error is smallest for deflections around $45^\circ$.')
Q[-1]['opts_zh'] = ['$\\theta$ 接近 $90^\\circ$ 時，指南針會失去磁性', '$\\theta$ 接近 $90^\\circ$ 時，地磁場會改變', '$\\theta$ 不可能大於 $45^\\circ$', '$\\theta$ 接近 $90^\\circ$ 時，讀角度的小誤差會令 $\\tan\\theta$ 有很大的誤差']
Q[-1]['opts_en'] = ['near $90^\\circ$ the compass loses its magnetism', 'near $90^\\circ$ the Earth’s field changes', '$\\theta$ cannot be larger than $45^\\circ$', 'near $90^\\circ$, a small error in reading the angle gives a large error in $\\tan\\theta$']

# m13 中：螺線管求 θ（有圖）
B_m13 = MU * 100 * 0.50
th_m13 = atand(B_m13 / 4.0e-5)
mc(2, EX, SOL_ZH + '螺線管每米有 100 匝，電流為 0.50 A，' + BHZ + BH_(4.0e-5) + '。指南針的偏轉角約為多少？' + MU0_ZH,
   SOL_EN + ' The solenoid has 100 turns per metre and the current is 0.50 A. ' + BHE + BH_(4.0e-5) + '. What is the deflection of the compass roughly? ' + MU0_EN,
   ang(th_m13), [ang(90 - th_m13), ang(atand(K * 100 * 0.50 / 4.0e-5)), ang(B_m13 / 4.0e-5)], 'A',
   r'$B=\mu_0 nI=4\pi\times10^{-7}\times100\times0.50=%s$ T，$\tan\theta=\dfrac{%s}{4.0\times10^{-5}}=%s$，$\theta\approx%s^\circ$。%s 把比例倒轉；%s 誤用 $\dfrac{\mu_0}{2\pi}$；%s 把 $\tan\theta$ 的數值當作角度。' % (sci(B_m13, 3), sci(B_m13, 3), sf(B_m13 / 4e-5, 3), angn(th_m13), ang(90 - th_m13), ang(atand(K * 50 / 4e-5)), ang(B_m13 / 4e-5)),
   r'$B=\mu_0 nI=4\pi\times10^{-7}\times100\times0.50=%s$ T, $\tan\theta=\dfrac{%s}{4.0\times10^{-5}}=%s$, $\theta\approx%s^\circ$. %s inverts the ratio; %s uses $\dfrac{\mu_0}{2\pi}$; %s takes the value of $\tan\theta$ as an angle.' % (sci(B_m13, 3), sci(B_m13, 3), sf(B_m13 / 4e-5, 3), angn(th_m13), ang(90 - th_m13), ang(atand(K * 50 / 4e-5)), ang(B_m13 / 4e-5)),
   **FL(sol_top, arrow=None, circuit=False))
Q[-1]['opts'] = [ang(th_m13), ang(90 - th_m13), ang(atand(K * 50 / 4.0e-5)), '$%s^\\circ$' % sf(B_m13 / 4e-5, 2)]
Q[-1]['_c'] = (ang(th_m13), ang(th_m13))

# m14 中：求 BH
B_m14 = K * 4.0 / 0.020
BH_m14 = B_m14 / tand(40)
mc(2, EX, SETUP_ZH + '$r=2.0$ cm，導線載有 4.0 A 的電流時，指南針偏轉 $40^\\circ$。由此求得地磁場的水平分量是多少？' + MU0_ZH,
   SETUP_EN + ' With $r=2.0$ cm and a current of 4.0 A, the compass deflects by $40^\\circ$. What value of the horizontal component of the Earth’s field is obtained? ' + MU0_EN,
   r'$%s$ T' % sci(BH_m14, 2), [r'$%s$ T' % sci(B_m14 * tand(40), 2), r'$%s$ T' % sci(B_m14 / math.sin(math.radians(40)), 2), r'$%s$ T' % sci(B_m14 * math.cos(math.radians(40)), 2)], 'B',
   r'$B=\dfrac{4\pi\times10^{-7}\times4.0}{2\pi\times0.020}=4.0\times10^{-5}$ T，$B_{\mathrm{H}}=\dfrac{B}{\tan40^\circ}=%s$ T。乘 $\tan40^\circ$ 得 $%s$；用 $\sin$ 或 $\cos$ 得其餘選項。' % (sci(BH_m14, 2), sci(B_m14 * tand(40), 2)),
   r'$B=\dfrac{4\pi\times10^{-7}\times4.0}{2\pi\times0.020}=4.0\times10^{-5}$ T, $B_{\mathrm{H}}=\dfrac{B}{\tan40^\circ}=%s$ T. Multiplying by $\tan40^\circ$ gives $%s$; using $\sin$ or $\cos$ gives the others.' % (sci(BH_m14, 2), sci(B_m14 * tand(40), 2)),
   **FL(wire_compass))

# m15 易：小磁針作圖，電流反向
mc(1, EX, '數個小磁針放在一條豎直載電流長直導線周圍的水平卡紙上。導線的磁場比地磁場強得多。若把電流反向，各小磁針會怎樣？',
   'Several plotting compasses are placed on a horizontal card around a long straight vertical current-carrying wire. The field of the wire is much stronger than the Earth’s field. If the current is reversed, what happens to the plotting compasses?',
   ('全部轉向相反方向（轉動約 $180^\\circ$）', 'They all turn round to point the opposite way (about $180^\\circ$).'),
   [('全部不動', 'They do not move.'),
    ('全部轉動 $90^\\circ$', 'They all turn through $90^\\circ$.'),
    ('全部指向北', 'They all point north.')],
   'C',
   '電流反向，磁場線仍是同心圓，但方向相反，所以各小磁針轉動約 $180^\\circ$。',
   'Reversing the current keeps the field lines as concentric circles but reverses their direction, so each compass turns through about $180^\\circ$.')
Q[-1]['opts_zh'] = ['全部不動', '全部轉動 $90^\\circ$', '全部轉向相反方向（轉動約 $180^\\circ$）', '全部指向北']
Q[-1]['opts_en'] = ['They do not move.', 'They all turn through $90^\\circ$.', 'They all turn round to point the opposite way (about $180^\\circ$).', 'They all point north.']

# m16 難：中性點（有圖）
r_m16 = K * 10 / 4.0e-5
mc(3, EX, '一條豎直長直導線載有 10 A 向上的電流（流出紙面，俯視如圖）。' + BHZ + BH_(4.0e-5) + '，指向北。在導線所在的水平面上，合磁場為零的中性點在哪裏？' + MU0_ZH,
   'A long straight vertical wire carries an upward current of 10 A (out of the paper in the top view shown). ' + BHE + BH_(4.0e-5) + ', pointing north. Where is the neutral point (zero resultant field) in the horizontal plane of the wire? ' + MU0_EN,
   ('導線正西 %s cm' % sf(r_m16 * 100, 2), '%s cm due west of the wire' % sf(r_m16 * 100, 2)),
   [('導線正東 %s cm' % sf(r_m16 * 100, 2), '%s cm due east of the wire' % sf(r_m16 * 100, 2)),
    ('導線正西 %s cm' % sf(r_m16 * 50, 2), '%s cm due west of the wire' % sf(r_m16 * 50, 2)),
    ('導線正北 %s cm' % sf(r_m16 * 100, 2), '%s cm due north of the wire' % sf(r_m16 * 100, 2))],
   'D',
   r'中性點處導線的磁場與 $B_{\mathrm{H}}$ 等大反向：$\dfrac{\mu_0 I}{2\pi r}=4.0\times10^{-5}$，$r=\dfrac{2\times10^{-7}\times10}{4.0\times10^{-5}}=0.050$ m。電流流出紙面，磁場逆時針；導線正西的磁場指向南，與向北的 $B_{\mathrm{H}}$ 相反，所以中性點在導線正西 5.0 cm。正東的磁場指向北，兩者相加。',
   r'At the neutral point the wire’s field is equal and opposite to $B_{\mathrm{H}}$: $\dfrac{\mu_0 I}{2\pi r}=4.0\times10^{-5}$, $r=\dfrac{2\times10^{-7}\times10}{4.0\times10^{-5}}=0.050$ m. With current out of the paper the field is anticlockwise; due west of the wire it points south, opposite to $B_{\mathrm{H}}$, so the neutral point is 5.0 cm due west. Due east the field points north and adds.',
   **FL(neutral_fig, cur='out'))
Q[-1]['opts_zh'] = ['導線正東 %s cm' % sf(r_m16 * 100, 2), '導線正西 %s cm' % sf(r_m16 * 50, 2), '導線正北 %s cm' % sf(r_m16 * 100, 2), '導線正西 %s cm' % sf(r_m16 * 100, 2)]
Q[-1]['opts_en'] = ['%s cm due east of the wire' % sf(r_m16 * 100, 2), '%s cm due west of the wire' % sf(r_m16 * 50, 2), '%s cm due north of the wire' % sf(r_m16 * 100, 2), '%s cm due west of the wire' % sf(r_m16 * 100, 2)]

# m17 中：誤差來源
mc(2, EX, '用指南針偏轉法研究長直導線的磁場 $B$ 與距離 $r$ 的關係。下列哪些會造成誤差？\\\\(1) 指南針的指針有一定長度，指針各部分與導線的距離不同\\\\(2) 導線發熱令電流慢慢下降\\\\(3) 導線比 $r$ 長很多',
   'The compass deflection method is used to study how the field $B$ of a long straight wire depends on the distance $r$. Which of the following cause errors?\\\\(1) the needle has a finite length, so different parts of it are at different distances from the wire\\\\(2) the wire heats up so that the current falls slowly\\\\(3) the wire is much longer than $r$',
   st('12'), [st('2'), st('13'), st('123')], 'A',
   '(1) $r$ 小時，指針兩端的磁場差別很大，偏轉不能代表中心的磁場。(2) 電流改變令 $B$ 改變。(3) 導線比 $r$ 長很多正是公式 $B=\\dfrac{\\mu_0 I}{2\\pi r}$ 的條件，不會造成誤差。',
   '(1) At small $r$ the field differs a lot between the ends of the needle, so the deflection does not represent the field at the centre. (2) A changing current changes $B$. (3) A wire much longer than $r$ is exactly the condition for $B=\\dfrac{\\mu_0 I}{2\\pi r}$, so no error.')

# m18 易：螺線管內鐵屑
mc(1, EX, '在一張穿過一個載電流螺線管軸的水平卡紙上撒上鐵屑。螺線管內的鐵屑排列成怎樣的圖樣？',
   'Iron filings are sprinkled on a horizontal card passing along the axis of a current-carrying solenoid. What pattern do the filings form inside the solenoid?',
   ('與軸平行、間距均勻的直線', 'straight lines parallel to the axis and evenly spaced'),
   [('以軸為中心的同心圓', 'concentric circles centred on the axis'),
    ('由管中央向外輻射的直線', 'straight lines radiating from the centre of the tube'),
    ('與軸垂直的直線', 'straight lines perpendicular to the axis')],
   'B',
   '長螺線管內的磁場均勻，沿軸方向，所以鐵屑排成與軸平行、間距均勻的直線；管外的圖樣與棒磁鐵相似。',
   'The field inside a long solenoid is uniform and along the axis, so the filings form evenly spaced lines parallel to the axis; outside the pattern resembles that of a bar magnet.')
Q[-1]['opts_zh'] = ['以軸為中心的同心圓', '與軸平行、間距均勻的直線', '由管中央向外輻射的直線', '與軸垂直的直線']
Q[-1]['opts_en'] = ['concentric circles centred on the axis', 'straight lines parallel to the axis and evenly spaced', 'straight lines radiating from the centre of the tube', 'straight lines perpendicular to the axis']

# m19 中：異常數據（表）
I_m19 = [1.0, 2.0, 3.0, 4.0, 5.0]
th_m19 = [atand(0.25 * i) for i in I_m19]
ths_m19 = [angn(x) for x in th_m19]
ths_m19[3] = '52'
tb_m19 = [('$I$ / A', [sf(i, 2) for i in I_m19]), ('$\\theta$', ['$%s^\\circ$' % x for x in ths_m19])]
mc(2, EX, '一名學生用指南針偏轉法研究一條長直導線的磁場，指南針與導線的距離固定' + TAN_ZH + '。結果如下表。哪一組數據最可能記錄錯誤？',
   'A student uses the compass deflection method to study the field of a long straight wire, with the distance between the compass and the wire fixed' + TAN_EN + '. The results are shown in the table. Which set of data is most likely recorded wrongly?',
   '$I=4.0$ A', ['$I=1.0$ A', '$I=2.0$ A', '$I=5.0$ A'], 'C',
   r'$\dfrac{\tan\theta}{I}$ 應為常數：$\dfrac{\tan14^\circ}{1.0}\approx0.25$、$\dfrac{\tan27^\circ}{2.0}\approx0.25$、$\dfrac{\tan37^\circ}{3.0}\approx0.25$、$\dfrac{\tan51^\circ}{5.0}\approx0.25$，但 $\dfrac{\tan52^\circ}{4.0}\approx0.32$。$I=4.0$ A 時應約為 $45^\circ$。',
   r'$\dfrac{\tan\theta}{I}$ should be constant: $\dfrac{\tan14^\circ}{1.0}\approx0.25$, $\dfrac{\tan27^\circ}{2.0}\approx0.25$, $\dfrac{\tan37^\circ}{3.0}\approx0.25$, $\dfrac{\tan51^\circ}{5.0}\approx0.25$, but $\dfrac{\tan52^\circ}{4.0}\approx0.32$. At $I=4.0$ A it should be about $45^\circ$.',
   **F(table(tb_m19, hw=1.6, cw=1.2), table(tb_m19, hw=1.6, cw=1.2)))

# m20 中：tanθ–I 斜率求 BH（有圖）
k_m20 = 0.25
BH_m20 = K / 0.020 / k_m20
pts_m20 = [(1.0, 0.25), (2.0, 0.49), (3.0, 0.76), (4.0, 1.00), (5.0, 1.24)]
mc(2, EX, '用指南針偏轉法研究一條長直導線的磁場，指南針與導線相距 2.0 cm' + TAN_ZH + '。圖示 $\\tan\\theta$ 對電流 $I$ 的線圖。地磁場的水平分量是多少？' + MU0_ZH,
   'The compass deflection method is used to study the field of a long straight wire, with the compass 2.0 cm from the wire' + TAN_EN + '. The figure shows the graph of $\\tan\\theta$ against the current $I$. What is the horizontal component of the Earth’s field? ' + MU0_EN,
   r'$%s$ T' % sci(BH_m20, 2), [r'$%s$ T' % sci(K / 0.020 * k_m20, 2), r'$%s$ T' % sci(MU / 0.020 / k_m20, 2), r'$%s$ T' % sci(K / 2.0 / k_m20, 2)], 'D',
   r'斜率 $=\dfrac{1.00}{4.0}=0.25$ A$^{-1}$ $=\dfrac{\mu_0}{2\pi rB_{\mathrm{H}}}$，$B_{\mathrm{H}}=\dfrac{2\times10^{-7}}{0.020\times0.25}=%s$ T。乘斜率而不是除得 $%s$；漏了 $2\pi$ 得 $%s$；$r$ 未化為 m 得 $%s$。' % (sci(BH_m20, 2), sci(K / 0.020 * k_m20, 2), sci(MU / 0.020 / k_m20, 2), sci(K / 2.0 / k_m20, 2)),
   r'Slope $=\dfrac{1.00}{4.0}=0.25$ A$^{-1}$ $=\dfrac{\mu_0}{2\pi rB_{\mathrm{H}}}$, $B_{\mathrm{H}}=\dfrac{2\times10^{-7}}{0.020\times0.25}=%s$ T. Multiplying by the slope gives $%s$; omitting $2\pi$ gives $%s$; not converting $r$ to m gives $%s$.' % (sci(BH_m20, 2), sci(K / 0.020 * k_m20, 2), sci(MU / 0.020 / k_m20, 2), sci(K / 2.0 / k_m20, 2)),
   fig=graph('$I$ / A', r'$\tan\theta$', 12, 8, 0.5, 0.2, 2, 1, pts=pts_m20, lines=[(0, 0, 5.6, 0.25 * 5.6)]))

# m21 難：tanθ–1/r 斜率求 I（有圖）
s_m21 = 0.050
I_m21 = s_m21 * 4.0e-5 / K
pts_m21 = [(10, 0.50), (20, 1.00), (30, 1.51), (40, 2.00)]
mc(3, EX, '用指南針偏轉法研究一條長直導線的磁場，電流固定，改變指南針與導線的距離 $r$' + TAN_ZH + '。圖示 $\\tan\\theta$ 對 $\\dfrac{1}{r}$ 的線圖。' + BHZ + BH_(4.0e-5) + '。導線中的電流是多少？' + MU0_ZH,
   'The compass deflection method is used to study the field of a long straight wire; the current is fixed and the distance $r$ between the compass and the wire is varied' + TAN_EN + '. The figure shows the graph of $\\tan\\theta$ against $\\dfrac{1}{r}$. ' + BHE + BH_(4.0e-5) + '. What is the current in the wire? ' + MU0_EN,
   '%s A' % sf(I_m21, 2), ['%s A' % sf(s_m21 / 4.0e-5 * K, 2), '%s A' % sf(s_m21 * 4.0e-5 / MU, 2), '%s A' % sf(I_m21 * 2, 2)], 'A',
   r'斜率 $=\dfrac{2.00}{40}=0.050$ m $=\dfrac{\mu_0 I}{2\pi B_{\mathrm{H}}}$，$I=\dfrac{0.050\times4.0\times10^{-5}}{2\times10^{-7}}=%s$ A。用 $\mu_0$ 代替 $\dfrac{\mu_0}{2\pi}$ 得 %s A；乘除顛倒得極小的數值。' % (sf(I_m21, 2), sf(s_m21 * 4.0e-5 / MU, 2)),
   r'Slope $=\dfrac{2.00}{40}=0.050$ m $=\dfrac{\mu_0 I}{2\pi B_{\mathrm{H}}}$, $I=\dfrac{0.050\times4.0\times10^{-5}}{2\times10^{-7}}=%s$ A. Using $\mu_0$ instead of $\dfrac{\mu_0}{2\pi}$ gives %s A; inverting the operations gives a tiny value.' % (sf(I_m21, 2), sf(s_m21 * 4.0e-5 / MU, 2)),
   fig=graph(r'$\dfrac{1}{r}$ / m$^{-1}$', r'$\tan\theta$', 10, 10, 5, 0.25, 2, 2, pts=pts_m21, lines=[(0, 0, 45, s_m21 * 45)]))
Q[-1]['opts'] = ['%s A' % sf(I_m21, 2), '%s A' % sf(s_m21 * 4.0e-5 / MU, 2), '%s A' % sf(I_m21 * 2, 2), r'$%s$ A' % sci(s_m21 / 4.0e-5 * K, 2)]
Q[-1]['_c'] = ('%s A' % sf(I_m21, 2),) * 2

# m22 中：由 θ 求 B
B_m22 = 3.8e-5 * tand(30)
mc(2, EX, '一個指南針放在一條沿南北方向的水平長直導線正下方，接通電流後偏轉 $30^\\circ$。' + BHZ + BH_(3.8e-5) + '。導線在指南針處所產生的磁場是多少？',
   'A compass is placed just below a horizontal long straight wire lying north–south. When the current is switched on, it deflects by $30^\\circ$. ' + BHE + BH_(3.8e-5) + '. What is the field due to the wire at the compass?',
   r'$%s$ T' % sci(B_m22, 2), [r'$%s$ T' % sci(3.8e-5 / tand(30), 2), r'$%s$ T' % sci(3.8e-5 * 0.5, 2), r'$%s$ T' % sci(3.8e-5 * math.cos(math.radians(30)), 2)], 'B',
   r'$B=B_{\mathrm{H}}\tan30^\circ=3.8\times10^{-5}\times0.577=%s$ T。除以 $\tan30^\circ$ 得 $%s$；用 $\sin30^\circ$、$\cos30^\circ$ 得其餘選項。' % (sci(B_m22, 2), sci(3.8e-5 / tand(30), 2)),
   r'$B=B_{\mathrm{H}}\tan30^\circ=3.8\times10^{-5}\times0.577=%s$ T. Dividing by $\tan30^\circ$ gives $%s$; $\sin30^\circ$ and $\cos30^\circ$ give the others.' % (sci(B_m22, 2), sci(3.8e-5 / tand(30), 2)))

# m23 易：增加電流
mc(1, EX, SETUP_ZH + '若逐步增加電流，指南針的偏轉角會怎樣？',
   SETUP_EN + ' If the current is increased step by step, what happens to the deflection of the compass?',
   ('增加，但永遠小於 $90^\\circ$', 'It increases but always stays below $90^\\circ$.'),
   [('與電流成正比地增加', 'It increases in proportion to the current.'),
    ('減少', 'It decreases.'),
    ('增加至 $180^\\circ$', 'It increases up to $180^\\circ$.')],
   'C',
   r'$\tan\theta=\dfrac{B}{B_{\mathrm{H}}}$，$B$ 增加則 $\theta$ 增加；但只要 $B_{\mathrm{H}}$ 存在，$\tan\theta$ 有限，$\theta$ 永遠小於 $90^\circ$。是 $\tan\theta$ 而不是 $\theta$ 與電流成正比。',
   r'$\tan\theta=\dfrac{B}{B_{\mathrm{H}}}$: as $B$ increases $\theta$ increases, but $\tan\theta$ is finite so $\theta$ is always below $90^\circ$. It is $\tan\theta$, not $\theta$, that is proportional to the current.',
   **FL(wire_compass))
Q[-1]['opts_zh'] = ['與電流成正比地增加', '減少', '增加，但永遠小於 $90^\\circ$', '增加至 $180^\\circ$']
Q[-1]['opts_en'] = ['It increases in proportion to the current.', 'It decreases.', 'It increases but always stays below $90^\\circ$.', 'It increases up to $180^\\circ$.']

# m24 中：電流加倍
th_m24 = atand(2 * tand(30))
mc(2, EX, '用指南針偏轉法研究一條長直導線的磁場' + TAN_ZH + '。電流為 2.0 A 時偏轉 $30^\\circ$。指南針位置不變，電流增至 4.0 A 時偏轉角約為多少？',
   'The compass deflection method is used to study the field of a long straight wire' + TAN_EN + '. With a current of 2.0 A the deflection is $30^\\circ$. With the compass in the same place, what is the deflection roughly when the current is 4.0 A?',
   ang(th_m24), ['$60^\\circ$', '$15^\\circ$', ang(atand(4 * tand(30)))], 'D',
   r'$\tan\theta\propto I$：$\tan\theta=2\times\tan30^\circ=1.155$，$\theta\approx%s^\circ$。$60^\circ$ 誤以為 $\theta\propto I$；$15^\circ$ 方向錯了；%s 誤用 $I^2$。' % (angn(th_m24), ang(atand(4 * tand(30)))),
   r'$\tan\theta\propto I$: $\tan\theta=2\times\tan30^\circ=1.155$, $\theta\approx%s^\circ$. $60^\circ$ assumes $\theta\propto I$; $15^\circ$ goes the wrong way; %s uses $I^2$.' % (angn(th_m24), ang(atand(4 * tand(30)))))
Q[-1]['opts'] = ['$60^\\circ$', '$15^\\circ$', ang(atand(4 * tand(30))), ang(th_m24)]

# m25 中：控制變量
mc(2, EX, '用指南針偏轉法研究長直導線的磁場與電流的關係。實驗中必須保持下列哪些不變？\\\\(1) 指南針與導線的距離\\\\(2) 導線與南北方向的相對位置\\\\(3) 安培計的讀數',
   'The compass deflection method is used to study how the field of a long straight wire depends on the current. Which of the following must be kept constant?\\\\(1) the distance between the compass and the wire\\\\(2) the position of the wire relative to the north–south direction\\\\(3) the ammeter reading',
   st('12'), [st('1'), st('3'), st('123')], 'A',
   '電流（安培計讀數）是要改變的自變量；距離及導線的方位都會影響偏轉，必須保持不變。',
   'The current (ammeter reading) is the independent variable that is changed; the distance and the orientation of the wire both affect the deflection and must be kept constant.')

# m26 中：螺線管求 n
n_m26 = 4.0e-5 * tand(45) / (MU * 0.80)
mc(2, EX, SOL_ZH + '電流為 0.80 A 時，指南針偏轉 $45^\\circ$。' + BHZ + BH_(4.0e-5) + '。螺線管每米長度的匝數約為多少？' + MU0_ZH,
   SOL_EN + ' With a current of 0.80 A the compass deflects by $45^\\circ$. ' + BHE + BH_(4.0e-5) + '. Roughly how many turns per metre does the solenoid have? ' + MU0_EN,
   sf(n_m26, 2), [sf(n_m26 * 2, 2), sf(n_m26 / 2, 2), sf(4.0e-5 / (K * 0.80), 3)], 'B',
   r'$45^\circ$ 時 $B=B_{\mathrm{H}}=4.0\times10^{-5}$ T，$n=\dfrac{B}{\mu_0 I}=\dfrac{4.0\times10^{-5}}{4\pi\times10^{-7}\times0.80}\approx%s$ m$^{-1}$。用 $\dfrac{\mu_0}{2\pi}$ 得 %s。' % (sf(n_m26, 2), sf(4.0e-5 / (K * 0.80), 3)),
   r'At $45^\circ$, $B=B_{\mathrm{H}}=4.0\times10^{-5}$ T, $n=\dfrac{B}{\mu_0 I}=\dfrac{4.0\times10^{-5}}{4\pi\times10^{-7}\times0.80}\approx%s$ m$^{-1}$. Using $\dfrac{\mu_0}{2\pi}$ gives %s.' % (sf(n_m26, 2), sf(4.0e-5 / (K * 0.80), 3)),
   **FL(sol_top, arrow=None, circuit=False))
Q[-1]['opts'] = [sf(n_m26 * 2, 2), sf(n_m26, 2), sf(n_m26 / 2, 2), sf(4.0e-5 / (K * 0.80), 3)]

# m27 難：螺線管軸沿南北
mc(3, EX, '一個長螺線管水平放置，其軸沿南北方向。一個指南針放在管內中央。接通電流後，管內的磁場為 $6.0\\times10^{-5}$ T，指向南。' + BHZ + BH_(4.0e-5) + '，指向北。指南針會指向哪方？',
   'A long solenoid is placed horizontally with its axis north–south. A compass is placed at the centre inside it. When the current is switched on, the field inside is $6.0\\times10^{-5}$ T pointing south. ' + BHE + BH_(4.0e-5) + ', pointing north. In which direction does the compass point?',
   ('南', 'south'), [('北', 'north'), ('北偏東 $56^\\circ$', 'N $56^\\circ$ E'), ('東', 'east')], 'C',
   r'兩個磁場在同一直線上：合磁場 $=6.0\times10^{-5}-4.0\times10^{-5}=2.0\times10^{-5}$ T，指向南，所以指南針指向南。$56^\circ$ 誤把兩者當作互相垂直。這說明用偏轉法時，軸必須沿東西方向。',
   r'The two fields are along the same line: resultant $=6.0\times10^{-5}-4.0\times10^{-5}=2.0\times10^{-5}$ T, pointing south, so the compass points south. $56^\circ$ wrongly treats them as perpendicular. This is why the axis must be east–west in the deflection method.')
Q[-1]['opts_zh'] = ['北', '北偏東 $56^\\circ$', '南', '東']
Q[-1]['opts_en'] = ['north', 'N $56^\\circ$ E', 'south', 'east']

# m28 中：為何要大電流、近距離
mc(2, EX, '用指南針偏轉法研究長直導線的磁場時，通常要用數安培的電流，並把指南針放在離導線數厘米內。主要原因是甚麼？',
   'When the compass deflection method is used to study the field of a long straight wire, a current of several amperes is usually used and the compass is placed within a few centimetres of the wire. What is the main reason?',
   ('導線的磁場很弱，要與地磁場水平分量相若，偏轉角才夠大，便於準確量度', 'the field of the wire is weak; it must be comparable with the horizontal Earth’s field to give a deflection large enough to measure accurately'),
   [('令導線的電阻減少', 'to reduce the resistance of the wire'),
    ('令地磁場減弱', 'to weaken the Earth’s field'),
    ('距離較遠時，指南針會指向導線', 'at larger distances the compass would point towards the wire')],
   'D',
   r'例如 $I=5$ A、$r=5$ cm 時 $B=2\times10^{-5}$ T，約為地磁場水平分量的一半，偏轉約 $27^\circ$；距離太遠或電流太小，偏轉角太小，誤差的百分比很大。',
   r'For example, with $I=5$ A and $r=5$ cm, $B=2\times10^{-5}$ T, about half of $B_{\mathrm{H}}$, giving about $27^\circ$; with larger distances or smaller currents the deflection is too small and the percentage error is large.')
Q[-1]['opts_zh'] = ['令導線的電阻減少', '令地磁場減弱', '距離較遠時，指南針會指向導線', '導線的磁場很弱，要與地磁場水平分量相若，偏轉角才夠大，便於準確量度']
Q[-1]['opts_en'] = ['to reduce the resistance of the wire', 'to weaken the Earth’s field', 'at larger distances the compass would point towards the wire', 'the field of the wire is weak; it must be comparable with the horizontal Earth’s field to give a deflection large enough to measure accurately']

# m29 難：改善方法
mc(3, EX, '一名學生用指南針偏轉法量度一條長直導線的磁場，所得結果誤差頗大。下列哪些做法可以改善實驗？\\\\(1) 改用較小的指南針\\\\(2) 把電流反向再量一次，取兩個偏轉角的平均值\\\\(3) 增加電流，令偏轉角接近 $90^\\circ$',
   'A student uses the compass deflection method to measure the field of a long straight wire and the results have rather large errors. Which of the following would improve the experiment?\\\\(1) using a smaller compass\\\\(2) repeating with the current reversed and taking the mean of the two deflections\\\\(3) increasing the current so that the deflection is close to $90^\\circ$',
   st('12'), [st('1'), st('23'), st('123')], 'B',
   '(1) 小指南針的指針短，指針各部分的磁場差別較小。(2) 取兩方向偏轉的平均值可減少導線方位不準及附近鐵器造成的誤差。(3) 偏轉角接近 $90^\\circ$ 時 $\\tan\\theta$ 的誤差很大，反而更差。',
   '(1) A shorter needle means less variation of field along it. (2) Averaging the deflections for both directions reduces errors from misalignment and nearby iron. (3) Near $90^\\circ$ the error in $\\tan\\theta$ becomes very large, which is worse.')
Q[-1]['opts_zh'] = [st('1')[0], st('12')[0], st('23')[0], st('123')[0]]
Q[-1]['opts_en'] = [st('1')[1], st('12')[1], st('23')[1], st('123')[1]]

# m30 中：管端
th_m30 = atand(tand(60) / 2)
mc(2, EX, SOL_ZH + '指南針在螺線管中央時偏轉 $60^\\circ$。把指南針沿軸移到螺線管的一端（剛在管口），偏轉角約為多少？（管口軸上的磁場約為中央的一半）',
   SOL_EN + ' With the compass at the centre the deflection is $60^\\circ$. The compass is moved along the axis to one end of the solenoid (just at the opening). What is the deflection roughly? (The field on the axis at the end is about half that at the centre.)',
   ang(th_m30), ['$30^\\circ$', '$60^\\circ$', ang(atand(tand(60) / 4))], 'C',
   r'$\tan\theta=\dfrac{\tan60^\circ}{2}=0.866$，$\theta\approx%s^\circ$。$30^\circ$ 誤把角度減半。' % angn(th_m30),
   r'$\tan\theta=\dfrac{\tan60^\circ}{2}=0.866$, $\theta\approx%s^\circ$. $30^\circ$ wrongly halves the angle.' % angn(th_m30),
   **FL(sol_top, arrow=None, circuit=False, a=60))
Q[-1]['opts'] = ['$30^\\circ$', '$60^\\circ$', ang(th_m30), ang(atand(tand(60) / 4))]

# m31 易：不影響偏轉
mc(1, EX, SETUP_ZH + '下列哪一項不會影響指南針的偏轉角？',
   SETUP_EN + ' Which of the following does NOT affect the deflection of the compass?',
   ('導線絕緣外層的顏色', 'the colour of the insulation of the wire'),
   [('導線中的電流', 'the current in the wire'),
    ('指南針與導線的距離', 'the distance between the compass and the wire'),
    ('附近有沒有鐵製物件', 'whether there are iron objects nearby')],
   'D',
   '偏轉由導線的磁場（與 $I$、$r$ 有關）、地磁場及附近鐵器決定；絕緣外層的顏色與磁場無關。',
   'The deflection depends on the wire’s field (which depends on $I$ and $r$), the Earth’s field and nearby iron; the colour of the insulation has nothing to do with it.',
   **FL(wire_compass))

# m32 難：由 30° 至 60° 所需電流
mc(3, EX, '用指南針偏轉法研究一條長直導線的磁場' + TAN_ZH + '。電流為 $I$ 時，指南針偏轉 $30^\\circ$。指南針位置不變，要令偏轉角變為 $60^\\circ$，電流應為多少？',
   'The compass deflection method is used to study the field of a long straight wire' + TAN_EN + '. With current $I$ the compass deflects by $30^\\circ$. With the compass in the same place, what current gives a deflection of $60^\\circ$?',
   '$3I$', ['$2I$', '$\\sqrt{3}I$', '$1.5I$'], 'A',
   r'$\dfrac{I_2}{I}=\dfrac{\tan60^\circ}{\tan30^\circ}=\dfrac{1.732}{0.577}=3$，所以是 $3I$。$2I$ 誤以為 $\theta\propto I$；$\sqrt{3}I$ 只用了 $\tan60^\circ$。',
   r'$\dfrac{I_2}{I}=\dfrac{\tan60^\circ}{\tan30^\circ}=\dfrac{1.732}{0.577}=3$, so $3I$. $2I$ assumes $\theta\propto I$; $\sqrt{3}I$ uses only $\tan60^\circ$.')

# m33 易：沿導線移動
mc(1, EX, '一個指南針放在一條沿南北方向的水平長直導線正下方 2.0 cm 處，接通電流後偏轉 $40^\\circ$。若把指南針沿導線方向向北移動 10 cm（仍在導線正下方 2.0 cm，遠離導線兩端），偏轉角會怎樣？',
   'A compass is 2.0 cm directly below a horizontal long straight wire lying north–south, and deflects by $40^\\circ$ when the current is switched on. If the compass is moved 10 cm northwards along the wire (still 2.0 cm directly below it, far from the ends), what happens to the deflection?',
   ('不變', 'It stays the same.'),
   [('增加', 'It increases.'), ('減少', 'It decreases.'), ('變為零', 'It becomes zero.')],
   'B',
   '長直導線的磁場只取決於 $I$ 及與導線的距離；沿導線移動，距離不變，偏轉角不變。',
   'The field of a long straight wire depends only on $I$ and the distance from it; moving along the wire keeps the distance, so the deflection is unchanged.')
Q[-1]['opts_zh'] = ['增加', '不變', '減少', '變為零']
Q[-1]['opts_en'] = ['It increases.', 'It stays the same.', 'It decreases.', 'It becomes zero.']


# ======================================================================
# MC：影響磁場的因素（17 題）
# ======================================================================

# f1 易
mc(1, FA, '一條長直導線在距離 $r$ 處的磁場為 $B$。若電流加倍，並在距離 $\\dfrac{r}{2}$ 處量度，磁場變為多少？',
   'The field of a long straight wire at distance $r$ is $B$. If the current is doubled and the field is measured at distance $\\dfrac{r}{2}$, what is the field?',
   '$4B$', ['$B$', '$2B$', '$8B$'], 'A',
   r'$B\propto\dfrac{I}{r}$：$\dfrac{2}{1/2}=4$，所以是 $4B$。$B$ 誤以為兩個改變互相抵銷。',
   r'$B\propto\dfrac{I}{r}$: $\dfrac{2}{1/2}=4$, so $4B$. $B$ wrongly assumes the two changes cancel.')
Q[-1]['opts'] = ['$4B$', '$B$', '$2B$', '$8B$']

# f2 易
mc(1, FA, '一個長螺線管內的磁場為 $B$。若把匝數加倍，但螺線管的長度及電流不變，管內磁場變為多少？',
   'The field inside a long solenoid is $B$. If the number of turns is doubled while the length and current are unchanged, what is the field inside?',
   '$2B$', ['$\\dfrac{B}{2}$', '$B$', '$4B$'], 'C',
   r'$B=\dfrac{\mu_0 NI}{l}\propto N$，所以是 $2B$。',
   r'$B=\dfrac{\mu_0 NI}{l}\propto N$, so $2B$.')
Q[-1]['opts'] = ['$\\dfrac{B}{2}$', '$B$', '$2B$', '$4B$']

# f3 易：匝數及長度同時加倍
mc(1, FA, '兩個長螺線管 P 和 Q 載有相同的電流。Q 的匝數及長度都是 P 的兩倍。若 P 內的磁場為 $B$，Q 內的磁場是多少？',
   'Two long solenoids P and Q carry the same current. Q has twice the number of turns and twice the length of P. If the field inside P is $B$, what is the field inside Q?',
   '$B$', ['$\\dfrac{B}{2}$', '$2B$', '$4B$'], 'A',
   r'$B=\mu_0\dfrac{N}{l}I$：$N$ 和 $l$ 都加倍，每單位長度的匝數 $n=\dfrac{N}{l}$ 不變，所以仍是 $B$。$\dfrac{B}{2}$ 只考慮長度加倍；$2B$ 只考慮匝數加倍；$4B$ 誤以為兩個改變都令磁場加倍。',
   r'$B=\mu_0\dfrac{N}{l}I$: both $N$ and $l$ double, so the turns per unit length $n=\dfrac{N}{l}$ is unchanged and the field is still $B$. $\dfrac{B}{2}$ considers only the doubled length; $2B$ considers only the doubled turns; $4B$ wrongly takes both changes as doubling the field.')

# f4 中：同長度導線繞在細管
mc(2, FA, '一名學生用一段固定長度的漆包線，緊密地繞在一條膠管上成為長螺線管，管內磁場為 $B$。他改用直徑只有一半的膠管，用同一段漆包線緊密地重繞成兩層，令螺線管的長度與原來相同，電流不變。管內磁場變為多少？',
   'A student winds a fixed length of enamelled wire tightly on a plastic tube to make a long solenoid; the field inside is $B$. He rewinds the same wire tightly in two layers on a tube of half the diameter, so that the solenoid has the same length as before, with the same current. What is the field inside now?',
   '$2B$', ['$\\dfrac{B}{2}$', '$B$', '$4B$'], 'D',
   r'每匝周長減半，同一段導線可繞的匝數加倍；兩層的總長度與原來相同，$n$ 加倍，$B=\mu_0 nI$ 加倍。截面積本身不影響 $B$，但匝數改變了。',
   r'Each turn has half the circumference, so the same wire makes twice as many turns; in two layers the length is the same as before, so $n$ doubles and $B=\mu_0 nI$ doubles. The area itself does not matter, but the number of turns changes.')
Q[-1]['opts'] = ['$\\dfrac{B}{2}$', '$B$', '$4B$', '$2B$']

# f5 中：兩條 B–1/r 線（有圖）
pts5x = (25, 50, 75, 100)
kX5, kY5 = 0.0016, 0.0006
mc(2, FA, '圖示兩條長直導線 X 和 Y 的磁場 $B$ 對 $\\dfrac{1}{r}$ 的線圖，$r$ 為與導線的距離。X 中的電流與 Y 中的電流之比是多少？',
   'The figure shows graphs of the field $B$ against $\\dfrac{1}{r}$ for two long straight wires X and Y, where $r$ is the distance from the wire. What is the ratio of the current in X to that in Y?',
   '8 : 3', ['3 : 8', '64 : 9', '4 : 3'], 'B',
   r'斜率 $=\dfrac{\mu_0 I}{2\pi}\propto I$。X：$\dfrac{0.16}{100}$，Y：$\dfrac{0.06}{100}$，比例 $=0.16:0.06=8:3$。3 : 8 把比例倒轉。',
   r'Slope $=\dfrac{\mu_0 I}{2\pi}\propto I$. X: $\dfrac{0.16}{100}$, Y: $\dfrac{0.06}{100}$, ratio $=0.16:0.06=8:3$. 3 : 8 inverts the ratio.',
   fig=graph(r'$\dfrac{1}{r}$ / m$^{-1}$', '$B$ / mT', 10, 8, 10, 0.02, 2, 2, lines=[(0, 0, 100, kX5 * 100, 'X'), (0, 0, 100, kY5 * 100, 'Y')]))
Q[-1]['opts'] = ['3 : 8', '8 : 3', '64 : 9', '4 : 3']

# f6 中：兩螺線管 B–I（有圖）
kP6, kQ6 = 2.0, 1.25  # mT/A
lP6 = 0.20
mc(2, FA, '圖示兩個長螺線管 P 和 Q 內的磁場 $B$ 對電流 $I$ 的線圖。P 和 Q 都有 320 匝，P 長 0.20 m。Q 的長度是多少？',
   'The figure shows graphs of the field $B$ inside two long solenoids P and Q against the current $I$. P and Q both have 320 turns, and P is 0.20 m long. What is the length of Q?',
   '0.32 m', ['0.13 m', '0.20 m', '0.51 m'], 'C',
   r'斜率 $=\dfrac{\mu_0 N}{l}\propto\dfrac{1}{l}$（$N$ 相同）。P 的斜率 $=\dfrac{8.0}{4.0}=2.0$ mT A$^{-1}$，Q 的斜率 $=\dfrac{5.0}{4.0}=1.25$ mT A$^{-1}$。$l_Q=0.20\times\dfrac{2.0}{1.25}=0.32$ m。0.13 m 把比例倒轉；0.20 m 以為長度相同；0.51 m 誤以為斜率與 $l^2$ 成反比。',
   r'Slope $=\dfrac{\mu_0 N}{l}\propto\dfrac{1}{l}$ (same $N$). Slope of P $=\dfrac{8.0}{4.0}=2.0$ mT A$^{-1}$, slope of Q $=\dfrac{5.0}{4.0}=1.25$ mT A$^{-1}$. $l_Q=0.20\times\dfrac{2.0}{1.25}=0.32$ m. 0.13 m inverts the ratio; 0.20 m assumes the same length; 0.51 m wrongly takes the slope as inversely proportional to $l^2$.',
   fig=graph('$I$ / A', '$B$ / mT', 8, 10, 0.5, 1.0, 2, 2, lines=[(0, 0, 4.0, kP6 * 4.0, 'P'), (0, 0, 4.0, kQ6 * 4.0, 'Q')]))

# f7 中
B7 = 0.040 * (9 / 6) * (3 / 5)
mc(2, FA, '一條載 6.0 A 電流的長直導線在距離 3.0 cm 處的磁場為 0.040 mT。若電流增至 9.0 A，在距離 5.0 cm 處的磁場是多少？',
   'A long straight wire carrying 6.0 A produces a field of 0.040 mT at a distance of 3.0 cm. If the current is increased to 9.0 A, what is the field at a distance of 5.0 cm?',
   '%s mT' % sf(B7, 2), ['%s mT' % sf(0.040 * 1.5 * 25 / 9 / 5 * 3 / 1.0 * 0 + 0.040 * 1.5 * (3 / 5) ** 2, 3), '%s mT' % sf(0.040 * 1.5 * 5 / 3, 2), '%s mT' % sf(0.040 * (6 / 9) * (3 / 5), 3)], 'D',
   r'$B=0.040\times\dfrac{9.0}{6.0}\times\dfrac{3.0}{5.0}=%s$ mT。0.0216 mT 誤用 $B\propto\dfrac{1}{r^2}$；0.10 mT 把距離比例倒轉；0.016 mT 把電流比例倒轉。' % sf(B7, 2),
   r'$B=0.040\times\dfrac{9.0}{6.0}\times\dfrac{3.0}{5.0}=%s$ mT. 0.0216 mT wrongly uses $B\propto\dfrac{1}{r^2}$; 0.10 mT inverts the distance ratio; 0.016 mT inverts the current ratio.' % sf(B7, 2))
Q[-1]['opts'] = ['0.0216 mT', '0.10 mT', '0.016 mT', '%s mT' % sf(B7, 2)]
CHECK[-1] = (len(Q) - 1, Q[-1]['opts'], '%s mT' % sf(B7, 2), 'D')

# f8 中：哪些線圖是過原點直線
mc(2, FA, '對於一條長直導線，$B$ 是距離導線 $r$ 處的磁場，$I$ 是電流。下列哪些線圖是經過原點的直線？\\\\(1) $r$ 不變時，$B$ 對 $I$\\\\(2) $I$ 不變時，$B$ 對 $r$\\\\(3) $I$ 不變時，$B$ 對 $\\dfrac{1}{r}$',
   'For a long straight wire, $B$ is the field at distance $r$ from the wire and $I$ is the current. Which of the following graphs are straight lines through the origin?\\\\(1) $B$ against $I$, with $r$ constant\\\\(2) $B$ against $r$, with $I$ constant\\\\(3) $B$ against $\\dfrac{1}{r}$, with $I$ constant',
   st('13'), [st('1'), st('12'), st('123')], 'C',
   r'$B=\dfrac{\mu_0 I}{2\pi r}$：$B\propto I$ 及 $B\propto\dfrac{1}{r}$，所以 (1)、(3) 正確；$B$ 對 $r$ 是曲線（雙曲線）。',
   r'$B=\dfrac{\mu_0 I}{2\pi r}$: $B\propto I$ and $B\propto\dfrac{1}{r}$, so (1) and (3) are correct; $B$ against $r$ is a curve (hyperbola).')
Q[-1]['opts_zh'] = [st('1')[0], st('12')[0], st('13')[0], st('123')[0]]
Q[-1]['opts_en'] = [st('1')[1], st('12')[1], st('13')[1], st('123')[1]]

# f9 中：彈簧螺線管拉長
mc(2, FA, '一條軟彈簧水平地固定在兩個絕緣支架之間，接到直流電源成為一個長螺線管，長度為 0.40 m，管內磁場為 2.4 mT。把一個支架移開，令彈簧拉長至 0.60 m，電流保持不變。管內磁場變為多少？',
   'A slinky spring is fixed horizontally between two insulating stands and connected to a d.c. supply to form a long solenoid of length 0.40 m. The field inside is 2.4 mT. One stand is moved so that the spring is stretched to 0.60 m, with the current unchanged. What is the field inside now?',
   '1.6 mT', ['3.6 mT', '2.4 mT', '1.1 mT'], 'A',
   r'匝數不變，$B=\dfrac{\mu_0 NI}{l}\propto\dfrac{1}{l}$：$2.4\times\dfrac{0.40}{0.60}=1.6$ mT。3.6 mT 把比例倒轉；1.1 mT 誤用 $\dfrac{1}{l^2}$。',
   r'$N$ is unchanged, so $B=\dfrac{\mu_0 NI}{l}\propto\dfrac{1}{l}$: $2.4\times\dfrac{0.40}{0.60}=1.6$ mT. 3.6 mT inverts the ratio; 1.1 mT wrongly uses $\dfrac{1}{l^2}$.')

# f10 難：固定電壓，管徑加倍
mc(3, FA, '一個長螺線管接到一個電壓固定、內阻可略的電源。另一個螺線管用同一種導線繞成，匝數及長度都和第一個相同，但膠管的直徑是第一個的兩倍，接到同一電源。兩者都可當作長螺線管。第二個螺線管內的磁場與第一個的比是多少？（連接導線的電阻可略）',
   'A long solenoid is connected to a supply of fixed voltage and negligible internal resistance. A second solenoid is wound from the same type of wire with the same number of turns and the same length as the first, but on a tube of twice the diameter. It is connected to the same supply. Both can be treated as long solenoids. What is the ratio of the field inside the second solenoid to that inside the first? (The resistance of the connecting leads is negligible.)',
   '1 : 2', ['1 : 1', '2 : 1', '1 : 4'], 'B',
   r'每匝周長加倍，導線總長度加倍，電阻 $R\propto$ 長度也加倍，電流 $I=\dfrac{V}{R}$ 減半；匝數及長度不變，$n$ 不變。$B=\mu_0 nI$ 減半，比例為 1 : 2。1 : 1 只記得 $B$ 與截面積無關而忽略了電流的改變；2 : 1 把比例倒轉；1 : 4 誤以為電阻與直徑的平方成正比。',
   r'Each turn has twice the circumference, so the total length of wire doubles; the resistance $R\propto$ length doubles and the current $I=\dfrac{V}{R}$ halves. The number of turns and the length are unchanged, so $n$ is unchanged. $B=\mu_0 nI$ halves: ratio 1 : 2. 1 : 1 remembers only that $B$ does not depend on the area and ignores the change in current; 2 : 1 inverts the ratio; 1 : 4 wrongly takes the resistance as proportional to the square of the diameter.')

# f11 易
mc(1, FA, '一條長直導線在距離 2.0 cm 處的磁場為 $B$。在距離導線多遠處的磁場是 $2.5B$？',
   'The field of a long straight wire at a distance of 2.0 cm is $B$. At what distance from the wire is the field $2.5B$?',
   '0.80 cm', ['5.0 cm', '1.3 cm', '0.32 cm'], 'C',
   r'$B\propto\dfrac{1}{r}$：磁場變為 2.5 倍，距離變為 $\dfrac{1}{2.5}$，$r=\dfrac{2.0}{2.5}=0.80$ cm。5.0 cm 把比例倒轉（$2.0\times2.5$）；1.3 cm 誤用 $\dfrac{1}{r^2}$（$\dfrac{2.0}{\sqrt{2.5}}$）；0.32 cm 誤以為 $B\propto\dfrac{1}{\sqrt{r}}$（$\dfrac{2.0}{2.5^2}$）。',
   r'$B\propto\dfrac{1}{r}$: for 2.5 times the field the distance becomes $\dfrac{1}{2.5}$ of its value, $r=\dfrac{2.0}{2.5}=0.80$ cm. 5.0 cm inverts the ratio ($2.0\times2.5$); 1.3 cm wrongly uses $\dfrac{1}{r^2}$ ($\dfrac{2.0}{\sqrt{2.5}}$); 0.32 cm wrongly assumes $B\propto\dfrac{1}{\sqrt{r}}$ ($\dfrac{2.0}{2.5^2}$).')

# f12 中：B–r 曲線讀數（有圖）
I12 = 5.0
cur12 = [(r, K * I12 / (r / 100) * 1e3) for r in [0.7 + 0.1 * i for i in range(0, 94)]]
mc(2, FA, '圖示一條長直導線的磁場 $B$ 隨距離 $r$ 的變化。在距離多遠處的磁場是 0.020 mT？',
   'The figure shows how the field $B$ of a long straight wire varies with the distance $r$. At what distance is the field 0.020 mT?',
   '5.0 cm', ['2.5 cm', '4.0 cm', '10 cm'], 'B',
   r'讀線圖：$r=1.0$ cm 時 $B=0.10$ mT。$B\propto\dfrac{1}{r}$，$Br=0.10\times1.0=0.10$ mT cm，$r=\dfrac{0.10}{0.020}=5.0$ cm。',
   r'From the graph, $B=0.10$ mT at $r=1.0$ cm. $B\propto\dfrac{1}{r}$, so $Br=0.10\times1.0=0.10$ mT cm and $r=\dfrac{0.10}{0.020}=5.0$ cm.',
   fig=graph('$r$ / cm', '$B$ / mT', 20, 14, 0.5, 0.01, 2, 2, curve=[(r, b) for r, b in cur12 if b <= 0.14], pts=[(1.0, 0.10), (2.0, 0.05)]))
Q[-1]['opts'] = ['2.5 cm', '5.0 cm', '4.0 cm', '10 cm']

# f13 中：兩螺線管的 B–I 線圖斜率求匝數
nX_f13 = 600 / 0.40
NY_f13 = 1.5 * nX_f13 * 0.30
mc(2, FA, '改變電流 $I$，兩個長螺線管 X 和 Y 內的磁場 $B$ 對 $I$ 的線圖都是通過原點的直線，Y 的線圖的斜率是 X 的 1.5 倍。X 有 600 匝，長 0.40 m；Y 長 0.30 m。Y 有多少匝？',
   'When the current $I$ is varied, the graphs of the field $B$ inside two long solenoids X and Y against $I$ are both straight lines through the origin, and the slope for Y is 1.5 times that for X. X has 600 turns and is 0.40 m long; Y is 0.30 m long. How many turns does Y have?',
   '%d' % round(NY_f13), ['%d' % round(600 * 1.5), '%d' % round(600 / 1.5 * 0.30 / 0.40), '%d' % round(600 * 1.5 * 0.40 / 0.30)], 'D',
   r'$B=\mu_0\dfrac{N}{l}I$，斜率 $=\mu_0\dfrac{N}{l}$，所以 Y 每米的匝數是 X 的 1.5 倍：$\dfrac{N_Y}{0.30}=1.5\times\dfrac{600}{0.40}=%d$ m$^{-1}$，$N_Y=%d$。900 是漏了兩者長度不同；300 是把斜率比倒轉；1200 是把長度比倒轉。' % (round(1.5 * nX_f13), round(NY_f13)),
   r'$B=\mu_0\dfrac{N}{l}I$, so the slope is $\mu_0\dfrac{N}{l}$ and Y has 1.5 times the turns per metre of X: $\dfrac{N_Y}{0.30}=1.5\times\dfrac{600}{0.40}=%d$ m$^{-1}$, $N_Y=%d$. 900 ignores the different lengths; 300 inverts the slope ratio; 1200 inverts the length ratio.' % (round(1.5 * nX_f13), round(NY_f13)))
assert abs(NY_f13 - 675) < 1e-9

# f14 難：電流增加 50%，要磁場不變的距離
mc(3, FA, '一條長直導線在距離 4.0 cm 的 P 點產生的磁場為 $B$。導線中的電流增加 $50\\%$。在距離導線多遠處的磁場仍是 $B$？',
   'A long straight wire produces a field $B$ at point P, 4.0 cm from the wire. The current in the wire is increased by $50\\%$. At what distance from the wire is the field still $B$?',
   '6.0 cm', ['2.7 cm', '4.9 cm', '8.0 cm'], 'D',
   r'$B\propto\dfrac{I}{r}$，$I$ 變為 1.5 倍，$r$ 也要變為 1.5 倍：$4.0\times1.5=6.0$ cm。2.7 cm 方向錯了；4.9 cm 誤用 $\dfrac{1}{r^2}$；8.0 cm 誤以為電流加倍。',
   r'$B\propto\dfrac{I}{r}$; $I$ becomes 1.5 times, so $r$ must become 1.5 times: $4.0\times1.5=6.0$ cm. 2.7 cm goes the wrong way; 4.9 cm wrongly uses $\dfrac{1}{r^2}$; 8.0 cm assumes the current doubles.')
Q[-1]['opts'] = ['2.7 cm', '4.9 cm', '8.0 cm', '6.0 cm']

# f15 難：固定電壓，截去一半
mc(3, FA, '一個長螺線管接到一個電壓固定、內阻可略的電源，管內磁場為 $B$。把螺線管截去一半（餘下一半的匝數及長度都是原來的一半，線圈疏密不變），再接到同一電源。管內磁場變為多少？',
   'A long solenoid connected to a supply of fixed voltage and negligible internal resistance has a field $B$ inside. Half of the solenoid is cut off (the remaining half has half the turns and half the length, with the same spacing of turns) and it is connected to the same supply. What is the field inside now?',
   '$2B$', ['$\\dfrac{B}{2}$', '$B$', '$4B$'], 'C',
   r'每單位長度匝數 $n$ 不變。導線長度減半，電阻減半，電流加倍，所以 $B=\mu_0 nI$ 加倍。$B$ 只考慮 $n$ 不變而忽略電流的改變。',
   r'The turns per unit length $n$ is unchanged. The wire is half as long, so the resistance halves and the current doubles; $B=\mu_0 nI$ doubles. $B$ considers only $n$ and ignores the change in current.')
Q[-1]['opts'] = ['$\\dfrac{B}{2}$', '$B$', '$2B$', '$4B$']

# f16 中：不改變 B
mc(2, FA, '下列哪一項改變不會改變一個載電流長螺線管內中部的磁場？',
   'Which of the following changes would NOT change the field near the middle inside a long current-carrying solenoid?',
   ('改用較粗的導線繞成，匝數、長度及電流都不變', 'using thicker wire, with the same number of turns, length and current'),
   [('在管內放入軟鐵芯', 'putting a soft-iron core inside'),
    ('把線圈壓縮至較短的長度', 'compressing the coil to a shorter length'),
    ('增加電流', 'increasing the current')],
   'A',
   r'$B=\dfrac{\mu_0 NI}{l}$ 只取決於 $N$、$I$、$l$；導線粗幼不在其中（只要 $N$、$l$、$I$ 不變）。軟鐵芯會令磁場大大增強；壓縮線圈令 $n$ 增加；增加電流令 $B$ 增加。',
   r'$B=\dfrac{\mu_0 NI}{l}$ depends only on $N$, $I$ and $l$; the thickness of the wire does not appear (as long as $N$, $l$, $I$ stay the same). A soft-iron core greatly increases the field; compressing increases $n$; more current increases $B$.')

# f17 難：r 三倍，tanθ–I 斜率
mc(3, FA, '一個指南針放在一條豎直長直導線正北 $r$ 處，導線的磁場與地磁場水平分量互相垂直。改變電流 $I$，繪畫偏轉角的 $\\tan\\theta$ 對 $I$ 的線圖，得到斜率為 $k$ 的直線。若把指南針移至導線正北 $3r$ 處再做實驗，新線圖的斜率是多少？',
   'A compass is placed a distance $r$ due north of a long straight vertical wire, so that the field of the wire is perpendicular to the horizontal component of the Earth’s field. The current $I$ is varied and $\\tan\\theta$ of the deflection is plotted against $I$, giving a straight line of slope $k$. If the compass is moved to $3r$ due north of the wire and the experiment repeated, what is the slope of the new graph?',
   '$\\dfrac{k}{3}$', ['$3k$', '$k$', '$\\dfrac{k}{9}$'], 'D',
   r'$\tan\theta=\dfrac{B}{B_{\mathrm{H}}}=\dfrac{\mu_0 I}{2\pi rB_{\mathrm{H}}}$，斜率 $\propto\dfrac{1}{r}$，變為 $\dfrac{k}{3}$。$B_{\mathrm{H}}$ 不變。$\dfrac{k}{9}$ 誤用 $\dfrac{1}{r^2}$；$3k$ 把比例倒轉。',
   r'$\tan\theta=\dfrac{B}{B_{\mathrm{H}}}=\dfrac{\mu_0 I}{2\pi rB_{\mathrm{H}}}$, so the slope $\propto\dfrac{1}{r}$ and becomes $\dfrac{k}{3}$. $B_{\mathrm{H}}$ is unchanged. $\dfrac{k}{9}$ wrongly uses $\dfrac{1}{r^2}$; $3k$ inverts the ratio.')


# ======================================================================
# SQ：量度及研究磁場的實驗（20 題）
# ======================================================================

# q1 中
B_q1 = K * 6.0 / 0.030
sq(2, EX, SETUP_ZH + '導線載有 6.0 A 的電流，$r=3.0$ cm。' + BHZ + BH_(4.0e-5) + '。' + MU0_ZH,
   SETUP_EN + ' The wire carries 6.0 A and $r=3.0$ cm. ' + BHE + BH_(4.0e-5) + '. ' + MU0_EN,
   [P(1, 2, '解釋為何指南針要放在導線的正北（或正南）。', 'Explain why the compass is placed due north (or due south) of the wire.',
      '這樣導線在指南針處的磁場沿東西方向，與地磁場水平分量垂直，可用 $\\tan\\theta=\\dfrac{B}{B_{\\mathrm{H}}}$。', 'Then the field of the wire at the compass is east–west, perpendicular to the horizontal Earth’s field, so $\\tan\\theta=\\dfrac{B}{B_{\\mathrm{H}}}$ can be used.', '1'),
    P(2, 3, '計算導線在指南針處的磁場及指南針的偏轉角。', 'Calculate the field of the wire at the compass and the deflection of the compass.',
      r'$B=\dfrac{4\pi\times10^{-7}\times6.0}{2\pi\times0.030}=%s$ T \quad 1M\\$\tan\theta=\dfrac{%s}{4.0\times10^{-5}}=1$，$\theta=45^\circ$ \quad 1A' % (sci(B_q1, 2), sci(B_q1, 2)),
      r'$B=\dfrac{4\pi\times10^{-7}\times6.0}{2\pi\times0.030}=%s$ T \quad 1M\\$\tan\theta=\dfrac{%s}{4.0\times10^{-5}}=1$, $\theta=45^\circ$ \quad 1A' % (sci(B_q1, 2), sci(B_q1, 2)), '1M+1A'),
    P(1, 2, '若把電流反向，指南針會怎樣？', 'What happens to the compass if the current is reversed?',
      '向另一邊偏轉 $45^\\circ$。', 'It deflects $45^\\circ$ to the other side.', '1'),
    P(1, 2, '寫出實驗中的一項預防措施。', 'State one precaution in the experiment.',
      '把鐵製物件移離指南針；或連接電源的引線遠離指南針；或讀數後立即關掉電流以免導線發熱。（任何一項）', 'Keep iron objects away from the compass; or keep the leads to the supply away from it; or switch off right after each reading to avoid heating. (any one)', '1')],
   **FL(wire_compass))

# q2 中：tanθ/I 表求 BH
r_q2 = 0.020
I_q2 = [2.0, 4.0, 6.0, 8.0]
th_q2 = ['28', '47', '58', '65']
rt_q2 = [tand(float(t)) / i for t, i in zip(th_q2, I_q2)]
avg_q2 = sum(rt_q2) / 4
BH_q2 = K / r_q2 / avg_q2
tb_q2 = [('$I$ / A', [sf(i, 2) for i in I_q2]), ('$\\theta$', ['$%s^\\circ$' % t for t in th_q2])]
sq(2, EX, '一名學生用指南針偏轉法研究一條豎直長直導線的磁場。指南針放在導線正北 2.0 cm 處' + TAN_ZH + '。改變電流 $I$，記錄偏轉角 $\\theta$，結果如下表。' + MU0_ZH,
   'A student uses the compass deflection method to study the field of a long straight vertical wire. The compass is 2.0 cm due north of the wire' + TAN_EN + '. The current $I$ is varied and the deflection $\\theta$ is recorded, as shown in the table. ' + MU0_EN,
   [P(2, 3, '計算每組數據的 $\\dfrac{\\tan\\theta}{I}$，並由此寫出導線的磁場 $B$ 與 $I$ 的關係。', 'Calculate $\\dfrac{\\tan\\theta}{I}$ for each set of data and hence state the relation between the field $B$ of the wire and $I$.',
      r'$\dfrac{\tan\theta}{I}$：%s A$^{-1}$（差不多相同）\quad 1A\\$B=B_{\mathrm{H}}\tan\theta$，所以 $B\propto I$ \quad 1' % ('、'.join(sf(x, 3) for x in rt_q2)),
      r'$\dfrac{\tan\theta}{I}$: %s A$^{-1}$ (roughly the same) \quad 1A\\$B=B_{\mathrm{H}}\tan\theta$, so $B\propto I$ \quad 1' % (', '.join(sf(x, 3) for x in rt_q2)), '1A+1'),
    P(2, 3, '用 $\\dfrac{\\tan\\theta}{I}$ 的平均值，求地磁場的水平分量 $B_{\\mathrm{H}}$。', 'Use the mean value of $\\dfrac{\\tan\\theta}{I}$ to find the horizontal component $B_{\\mathrm{H}}$ of the Earth’s field.',
      r'$\dfrac{\tan\theta}{I}=\dfrac{\mu_0}{2\pi rB_{\mathrm{H}}}$ \quad 1M\\$B_{\mathrm{H}}=\dfrac{2\times10^{-7}}{0.020\times%s}=%s$ T \quad 1A' % (sf(avg_q2, 3), sci(BH_q2, 2)),
      r'$\dfrac{\tan\theta}{I}=\dfrac{\mu_0}{2\pi rB_{\mathrm{H}}}$ \quad 1M\\$B_{\mathrm{H}}=\dfrac{2\times10^{-7}}{0.020\times%s}=%s$ T \quad 1A' % (sf(avg_q2, 3), sci(BH_q2, 2)), '1M+1A'),
    P(1, 2, '為何學生沒有使用令偏轉角接近 $90^\\circ$ 的大電流？', 'Why did the student not use large currents that make the deflection close to $90^\\circ$?',
      '接近 $90^\\circ$ 時，讀角度的小誤差會令 $\\tan\\theta$ 有很大的誤差（大電流亦令導線發熱）。', 'Near $90^\\circ$ a small error in the angle gives a large error in $\\tan\\theta$ (a large current also heats the wire).', '1')],
   **F(table(tb_q2, hw=1.6, cw=1.2), table(tb_q2, hw=1.6, cw=1.2)))

# q3 易：鐵屑、小磁針（有圖）
sq(1, EX, '一條豎直長直導線穿過一張水平卡紙，電流流出紙面（向上）。在卡紙上撒上鐵屑並輕敲卡紙，得到圖示的圖樣（俯視）。',
   'A long straight vertical wire passes through a horizontal card, with the current out of the paper (upwards). Iron filings are sprinkled on the card and the card is tapped gently, giving the pattern shown (top view).',
   [P(1, 2, '描述磁場線的形狀。', 'Describe the shape of the field lines.', '以導線為圓心的同心圓。', 'Concentric circles centred on the wire.', '1'),
    P(1, 2, '鐵屑圖樣不能顯示磁場的方向。寫出如何找出磁場的方向。', 'The filings cannot show the direction of the field. State how the direction can be found.',
      '把小磁針（作圖指南針）放在卡紙上，其 N 極所指的方向便是磁場方向。', 'Place plotting compasses on the card; the direction in which the N-pole points is the field direction.', '1'),
    P(1, 1, '由上方俯視，磁場線沿順時針還是逆時針方向？', 'Viewed from above, are the field lines clockwise or anticlockwise?', '逆時針', 'Anticlockwise', '1'),
    P(1, 2, '離導線較遠處的鐵屑排列得較疏鬆。這表示甚麼？', 'Further from the wire the filings are arranged less clearly. What does this show?',
      '離導線越遠，磁場越弱。', 'The field becomes weaker further from the wire.', '1')],
   **FL(filings))

# q4 易：螺線管鐵屑及極性（有圖）
sq(1, EX, '圖示一個載電流螺線管的俯視圖，箭咀表示電流由左面的引線流入。X 和 Y 是螺線管的兩端。一名學生在一張沿螺線管軸放置的水平卡紙上撒上鐵屑。',
   'The figure shows a top view of a current-carrying solenoid; the arrow shows that the current enters through the lead on the left. X and Y are the two ends of the solenoid. A student sprinkles iron filings on a horizontal card placed along the axis of the solenoid.',
   [P(1, 2, '描述螺線管內鐵屑的圖樣，並寫出這顯示了甚麼。', 'Describe the pattern of the filings inside the solenoid and state what it shows.',
      '與軸平行、間距均勻的直線；管內磁場均勻。', 'Evenly spaced lines parallel to the axis; the field inside is uniform.', '1'),
    P(1, 2, '螺線管外的鐵屑圖樣與哪一種磁鐵的相似？', 'The pattern outside the solenoid is similar to that of which kind of magnet?', '棒磁鐵', 'A bar magnet', '1'),
    P(1, 2, '從上方俯視，線圈前面（較接近觀看者）的部分以實線表示。X 端和 Y 端哪一端是 N 極？', 'In the top view, the parts of the turns nearer the viewer are drawn as solid lines. Which end, X or Y, is the N-pole?',
      'X 端', 'End X', '1')],
   **FL(sol_top, arrow='left', circuit=True, ends=('X', 'Y'), comp=False))

# q5 中：螺線管表（有圖）
n_q5 = 200
I_q5 = [0.10, 0.20, 0.30, 0.40]
th_q5 = [angn(atand(MU * n_q5 * i / 4.0e-5)) for i in I_q5]
rt_q5 = [tand(float(t)) / i for t, i in zip(th_q5, I_q5)]
n_q5c = tand(float(th_q5[1])) * 4.0e-5 / (MU * 0.20)
tb_q5 = [('$I$ / A', [sf(i, 2) for i in I_q5]), ('$\\theta$', ['$%s^\\circ$' % t for t in th_q5])]
sq(2, EX, SOL_ZH + '改變電流 $I$，記錄指南針的偏轉角 $\\theta$，結果列於 (b) 部的表中。' + BHZ + BH_(4.0e-5) + '。' + MU0_ZH,
   SOL_EN + ' The current $I$ is varied and the deflection $\\theta$ of the compass is recorded, as shown in the table in part (b). ' + BHE + BH_(4.0e-5) + '. ' + MU0_EN,
   [P(1, 2, '為何螺線管的軸要沿東西方向？', 'Why should the axis of the solenoid be along the east–west direction?',
      '管內磁場沿軸（東西），與地磁場水平分量（南北）垂直。', 'The field inside is along the axis (east–west), perpendicular to the horizontal Earth’s field (north–south).', '1'),
    P(2, 3, '計算每組數據的 $\\dfrac{\\tan\\theta}{I}$，並說明管內磁場與 $I$ 的關係。', 'Calculate $\\dfrac{\\tan\\theta}{I}$ for each set of data and state the relation between the field inside and $I$.',
      r'%s A$^{-1}$ \quad 1A\\差不多相同，所以 $B\propto I$ \quad 1' % ('、'.join(sf(x, 3) for x in rt_q5)),
      r'%s A$^{-1}$ \quad 1A\\roughly the same, so $B\propto I$ \quad 1' % (', '.join(sf(x, 3) for x in rt_q5)), '1A+1',
      fig=table(tb_q5, hw=1.6, cw=1.2)),
    P(2, 3, '用 $I=0.20$ A 的數據，求螺線管每米長度的匝數。', 'Use the data for $I=0.20$ A to find the number of turns per metre of the solenoid.',
      r'$B=4.0\times10^{-5}\times\tan%s^\circ=%s$ T \quad 1M\\$n=\dfrac{B}{\mu_0 I}\approx%s$ m$^{-1}$ \quad 1A' % (th_q5[1], sci(tand(float(th_q5[1])) * 4e-5, 3), sf(n_q5c, 2)),
      r'$B=4.0\times10^{-5}\times\tan%s^\circ=%s$ T \quad 1M\\$n=\dfrac{B}{\mu_0 I}\approx%s$ m$^{-1}$ \quad 1A' % (th_q5[1], sci(tand(float(th_q5[1])) * 4e-5, 3), sf(n_q5c, 2)), '1M+1A')],
   **FL(sol_top, arrow=None, circuit=False))

# q6 難：中性點（有圖）
I_q6 = 3.0
r_q6 = K * I_q6 / 4.0e-5
rE_q6 = 2 * r_q6
BE_q6 = K * I_q6 / rE_q6
sq(3, EX, '圖示一條豎直長直導線的俯視圖，導線載有 3.0 A 向上的電流（流出紙面）。' + BHZ + BH_(4.0e-5) + '，指向北。' + MU0_ZH,
   'The figure shows a top view of a long straight vertical wire carrying an upward current of 3.0 A (out of the paper). ' + BHE + BH_(4.0e-5) + ', pointing north. ' + MU0_EN,
   [P(2, 3, '求中性點（合磁場為零之處）與導線的距離。', 'Find the distance between the neutral point (where the resultant field is zero) and the wire.',
      r'$\dfrac{4\pi\times10^{-7}\times3.0}{2\pi r}=4.0\times10^{-5}$ \quad 1M\\$r=%s$ m \quad 1A' % sf(r_q6, 2),
      r'$\dfrac{4\pi\times10^{-7}\times3.0}{2\pi r}=4.0\times10^{-5}$ \quad 1M\\$r=%s$ m \quad 1A' % sf(r_q6, 2), '1M+1A'),
    P(1, 2, '中性點在導線的哪一方？解釋你的答案。', 'On which side of the wire is the neutral point? Explain your answer.',
      '正西；電流流出紙面，磁場逆時針，導線正西的磁場指向南，與地磁場相反。', 'Due west; with current out of the paper the field is anticlockwise, so due west of the wire it points south, opposite to the Earth’s field.', '1'),
    P(2, 3, '求導線正東 %s m 處的合磁場的量值及方向。' % sf(rE_q6, 2), 'Find the magnitude and direction of the resultant field at %s m due east of the wire.' % sf(rE_q6, 2),
      r'導線的磁場向北，$B=\dfrac{4\pi\times10^{-7}\times3.0}{2\pi\times%s}=%s$ T，與地磁場同向 \quad 1M\\合磁場 $=%s$ T，指向北 \quad 1A' % (sf(rE_q6, 2), sci(BE_q6, 2), sci(BE_q6 + 4.0e-5, 2)),
      r'The wire’s field there points north, $B=\dfrac{4\pi\times10^{-7}\times3.0}{2\pi\times%s}=%s$ T, same as the Earth’s field \quad 1M\\Resultant $=%s$ T, pointing north \quad 1A' % (sf(rE_q6, 2), sci(BE_q6, 2), sci(BE_q6 + 4.0e-5, 2)), '1M+1A'),
    P(1, 2, '把一個小指南針放在中性點，它會怎樣？', 'What happens to a small compass placed at the neutral point?',
      '沒有固定的指向（可停在任何方向）。', 'It has no definite direction (it can stay pointing in any direction).', '1')],
   **FL(neutral_fig, cur='out'))

# q7 中：tanθ–I 圖求 BH（有圖）
pts_q7 = [(1.0, 0.21), (2.0, 0.40), (3.0, 0.61), (4.0, 0.80), (5.0, 0.99)]
sq(2, EX, '一名學生用指南針偏轉法研究一條長直導線的磁場，指南針與導線相距 2.5 cm' + TAN_ZH + '。圖示 $\\tan\\theta$ 對電流 $I$ 的線圖及最佳擬合直線。' + MU0_ZH,
   'A student uses the compass deflection method to study the field of a long straight wire, with the compass 2.5 cm from the wire' + TAN_EN + '. The figure shows the graph of $\\tan\\theta$ against the current $I$ with the best-fit line. ' + MU0_EN,
   [P(2, 3, '求直線的斜率。', 'Find the slope of the line.',
      r'例如用 $(0,\ 0)$ 及 $(5.0,\ 1.00)$：斜率 $=\dfrac{1.00}{5.0}$ \quad 1M\\$=0.20$ A$^{-1}$（接受 0.19–0.21）\quad 1A',
      r'e.g. using $(0,\ 0)$ and $(5.0,\ 1.00)$: slope $=\dfrac{1.00}{5.0}$ \quad 1M\\$=0.20$ A$^{-1}$ (accept 0.19–0.21) \quad 1A', '1M+1A'),
    P(2, 3, '由此求地磁場的水平分量。', 'Hence find the horizontal component of the Earth’s field.',
      r'斜率 $=\dfrac{\mu_0}{2\pi rB_{\mathrm{H}}}$ \quad 1M\\$B_{\mathrm{H}}=\dfrac{2\times10^{-7}}{0.025\times0.20}=4.0\times10^{-5}$ T \quad 1A',
      r'Slope $=\dfrac{\mu_0}{2\pi rB_{\mathrm{H}}}$ \quad 1M\\$B_{\mathrm{H}}=\dfrac{2\times10^{-7}}{0.025\times0.20}=4.0\times10^{-5}$ T \quad 1A', '1M+1A'),
    P(1, 2, '為何繪畫 $\\tan\\theta$ 對 $I$ 而不是 $\\theta$ 對 $I$ 的線圖？', 'Why is $\\tan\\theta$, rather than $\\theta$, plotted against $I$?',
      r'$\tan\theta=\dfrac{B}{B_{\mathrm{H}}}\propto I$，可得經過原點的直線；$\theta$ 與 $I$ 不成正比。', r'$\tan\theta=\dfrac{B}{B_{\mathrm{H}}}\propto I$ gives a straight line through the origin; $\theta$ is not proportional to $I$.', '1')],
   fig=graph('$I$ / A', r'$\tan\theta$', 12, 6, 0.5, 0.2, 2, 1, pts=pts_q7, lines=[(0, 0, 5.6, 0.2 * 5.6)]))

# q8 易：描述步驟（有圖）
sq(1, EX, SETUP_ZH + '他要用這裝置研究導線的磁場 $B$ 與電流 $I$ 的關係。',
   SETUP_EN + ' He wants to use the set-up to study how the field $B$ of the wire depends on the current $I$.',
   [P(3, 5, '描述實驗步驟及如何處理數據。', 'Describe the procedure and how the data are processed.',
      '未接通電流時，確定指南針指向北，並在導線正北固定的距離 $r$ 處放置指南針 \\quad 1\\\\用變阻器把電流調至不同的值，記錄安培計讀數及偏轉角 $\\theta$ \\quad 1\\\\繪畫 $\\tan\\theta$ 對 $I$ 的線圖，若為經過原點的直線，則 $B\\propto I$（因 $B=B_{\\mathrm{H}}\\tan\\theta$）\\quad 1',
      'With the current off, check that the compass points north and place it at a fixed distance $r$ due north of the wire \\quad 1\\\\Use the rheostat to set different currents; record the ammeter reading and the deflection $\\theta$ \\quad 1\\\\Plot $\\tan\\theta$ against $I$; a straight line through the origin shows $B\\propto I$ (since $B=B_{\\mathrm{H}}\\tan\\theta$) \\quad 1', '1+1+1'),
    P(1, 2, '寫出一項預防措施。', 'State one precaution.',
      '移走附近的鐵製物件；或每次讀數後關掉電流；或輕敲卡紙令指針不受摩擦影響。', 'Remove nearby iron objects; or switch off after each reading; or tap the card so that the needle is not held by friction.', '1')],
   **FL(wire_compass))

# q9 難：tanθ–1/r 圖（有圖）
I_q9 = 6.0
s_q9 = K * I_q9 / 4.0e-5
pts_q9 = [(20, 0.60), (40, 1.20), (60, 1.79), (80, 2.41), (100, 2.62)]
sq(3, EX, '一名學生用指南針偏轉法研究一條長直導線的磁場，電流固定，改變指南針中心與導線的距離 $r$' + TAN_ZH + '。圖示 $\\tan\\theta$ 對 $\\dfrac{1}{r}$ 的線圖，直線是根據首四個數據點畫出的。' + BHZ + BH_(4.0e-5) + '。' + MU0_ZH,
   'A student uses the compass deflection method to study the field of a long straight wire; the current is fixed and the distance $r$ between the centre of the compass and the wire is varied' + TAN_EN + '. The figure shows the graph of $\\tan\\theta$ against $\\dfrac{1}{r}$; the line is drawn through the first four points. ' + BHE + BH_(4.0e-5) + '. ' + MU0_EN,
   [P(2, 3, '求直線的斜率。', 'Find the slope of the line.',
      r'斜率 $=\dfrac{2.40}{80}$ \quad 1M\\$=0.030$ m \quad 1A', r'Slope $=\dfrac{2.40}{80}$ \quad 1M\\$=0.030$ m \quad 1A', '1M+1A'),
    P(2, 3, '由此求導線中的電流。', 'Hence find the current in the wire.',
      r'斜率 $=\dfrac{\mu_0 I}{2\pi B_{\mathrm{H}}}$ \quad 1M\\$I=\dfrac{0.030\times4.0\times10^{-5}}{2\times10^{-7}}=%s$ A \quad 1A' % sf(s_q9 * 4e-5 / K, 2),
      r'Slope $=\dfrac{\mu_0 I}{2\pi B_{\mathrm{H}}}$ \quad 1M\\$I=\dfrac{0.030\times4.0\times10^{-5}}{2\times10^{-7}}=%s$ A \quad 1A' % sf(s_q9 * 4e-5 / K, 2), '1M+1A'),
    P(1, 3, '$r$ 最小（$\\dfrac{1}{r}=100$ m$^{-1}$）的數據點不在直線上。提出一個原因。', 'The point at the smallest $r$ ($\\dfrac{1}{r}=100$ m$^{-1}$) is not on the line. Suggest a reason.',
      '$r$ 很小時，指針兩端與導線的距離差別很大，磁場沿指針變化大；而且偏轉角接近 $70^\\circ$，$\\tan\\theta$ 的誤差較大。（任何一項）', 'At small $r$ the ends of the needle are at very different distances, so the field varies a lot along the needle; also the deflection is near $70^\\circ$ so the error in $\\tan\\theta$ is larger. (any one)', '1')],
   fig=graph(r'$\dfrac{1}{r}$ / m$^{-1}$', r'$\tan\theta$', 11, 12, 10, 0.25, 2, 2, pts=pts_q9, lines=[(0, 0, 100, s_q9 * 100)]))

# q10 中：指南針俯視圖（有圖）
th_q10 = 35
B_q10 = 4.0e-5 * tand(th_q10)
sq(2, EX, '一條沿南北方向的水平長直導線放在一個指南針的正上方。接通電流後，指南針由北向東偏轉 $35^\\circ$（俯視如圖）。' + BHZ + BH_(4.0e-5) + '。',
   'A horizontal long straight wire lying north–south is placed just above a compass. When the current is switched on, the compass deflects $35^\\circ$ from north towards the east (top view shown). ' + BHE + BH_(4.0e-5) + '.',
   [P(1, 1, '導線在指南針處的磁場指向哪方？', 'In which direction is the field of the wire at the compass?', '東', 'East', '1'),
    P(2, 3, '計算導線在指南針處的磁場。', 'Calculate the field of the wire at the compass.',
      r'$B=B_{\mathrm{H}}\tan35^\circ$ \quad 1M\\$=%s$ T \quad 1A' % sci(B_q10, 2), r'$B=B_{\mathrm{H}}\tan35^\circ$ \quad 1M\\$=%s$ T \quad 1A' % sci(B_q10, 2), '1M+1A'),
    P(1, 2, '導線中的電流向北還是向南流？', 'Does the current in the wire flow northwards or southwards?',
      '向南（導線在指南針上方，用右手握拳定則）。', 'Southwards (the wire is above the compass; right-hand grip rule).', '1')],
   **FL(compass_top, th_q10))

# q11 中
B_q11 = K * 5.0 / 0.025
th_q11b = atand(B_q11 / 2 / 4.0e-5)
sq(2, EX, SETUP_ZH + '導線載有 5.0 A 的電流。' + BHZ + BH_(4.0e-5) + '。' + MU0_ZH,
   SETUP_EN + ' The wire carries 5.0 A. ' + BHE + BH_(4.0e-5) + '. ' + MU0_EN,
   [P(2, 3, '求 $r=2.5$ cm 時指南針的偏轉角。', 'Find the deflection of the compass when $r=2.5$ cm.',
      r'$B=\dfrac{4\pi\times10^{-7}\times5.0}{2\pi\times0.025}=4.0\times10^{-5}$ T \quad 1M\\$\tan\theta=1$，$\theta=45^\circ$ \quad 1A',
      r'$B=\dfrac{4\pi\times10^{-7}\times5.0}{2\pi\times0.025}=4.0\times10^{-5}$ T \quad 1M\\$\tan\theta=1$, $\theta=45^\circ$ \quad 1A', '1M+1A'),
    P(1, 2, '求 $r=5.0$ cm 時指南針的偏轉角。', 'Find the deflection when $r=5.0$ cm.',
      r'$\tan\theta=0.50$，$\theta\approx%s^\circ$' % angn(th_q11b), r'$\tan\theta=0.50$, $\theta\approx%s^\circ$' % angn(th_q11b), '1A'),
    P(1, 2, '解釋為何把指南針放在離導線很遠處（例如 50 cm），偏轉便難以量度。', 'Explain why the deflection is hard to measure when the compass is very far from the wire (e.g. 50 cm).',
      '導線的磁場與 $r$ 成反比，遠處的磁場比地磁場小得多，偏轉角很小。', 'The field is inversely proportional to $r$; far away it is much smaller than the Earth’s field, so the deflection is very small.', '1')],
   **FL(wire_compass))

# q12 中：誤差分析（文字）
pe_q12 = (5.5e-5 - 4.0e-5) / 4.0e-5 * 100
sq(2, EX, '一名學生用指南針偏轉法量度地磁場的水平分量，得到 $5.5\\times10^{-5}$ T；當地的公認值為 $4.0\\times10^{-5}$ T。',
   'A student uses the compass deflection method to measure the horizontal component of the Earth’s field and obtains $5.5\\times10^{-5}$ T; the accepted local value is $4.0\\times10^{-5}$ T.',
   [P(1, 2, '求實驗值的百分誤差。', 'Find the percentage error of the experimental value.',
      r'$\dfrac{5.5-4.0}{4.0}\times100\%%=%s\%%$' % sf(pe_q12, 2), r'$\dfrac{5.5-4.0}{4.0}\times100\%%=%s\%%$' % sf(pe_q12, 2), '1A'),
    P(2, 4, '提出兩個可能的誤差來源。', 'Suggest two possible sources of error.',
      '附近有鐵製物件或其他磁鐵／載電流導線 \\quad 1\\\\導線沒有準確地沿南北放置；或讀角度不準確；或導線發熱令電流改變 \\quad 1（任何兩項）', 'Iron objects or other magnets / current-carrying leads nearby \\quad 1\\\\The wire not exactly north–south; or inaccurate reading of the angle; or the current changing as the wire heats \\quad 1 (any two)', '1+1'),
    P(1, 2, '建議一項改善方法。', 'Suggest one improvement.',
      '把電流反向再量一次，取兩個偏轉角的平均值；或移走鐵器；或選用令偏轉角約為 $45^\\circ$ 的電流。', 'Reverse the current and take the mean of the two deflections; or remove iron objects; or choose currents giving deflections of about $45^\\circ$.', '1')])

# q13 中：螺線管中央與管端（有圖）
B_q13 = 4.0e-5 * tand(60)
th_q13 = 41
sq(2, EX, SOL_ZH + '指南針在螺線管中央時偏轉 $60^\\circ$；把指南針沿軸移到管口時偏轉 $41^\\circ$。' + BHZ + BH_(4.0e-5) + '。',
   SOL_EN + ' With the compass at the centre the deflection is $60^\\circ$; when it is moved along the axis to the opening the deflection is $41^\\circ$. ' + BHE + BH_(4.0e-5) + '.',
   [P(2, 3, '計算螺線管中央的磁場。', 'Calculate the field at the centre of the solenoid.',
      r'$B=B_{\mathrm{H}}\tan60^\circ$ \quad 1M\\$=%s$ T \quad 1A' % sci(B_q13, 2), r'$B=B_{\mathrm{H}}\tan60^\circ$ \quad 1M\\$=%s$ T \quad 1A' % sci(B_q13, 2), '1M+1A'),
    P(1, 2, '求管口磁場與中央磁場之比。', 'Find the ratio of the field at the opening to that at the centre.',
      r'$\dfrac{\tan41^\circ}{\tan60^\circ}=\dfrac{%s}{1.73}\approx%s$' % (sf(tand(41), 3), sf(tand(41) / tand(60), 2)),
      r'$\dfrac{\tan41^\circ}{\tan60^\circ}=\dfrac{%s}{1.73}\approx%s$' % (sf(tand(41), 3), sf(tand(41) / tand(60), 2)), '1A'),
    P(1, 2, '由 (b) 可得出甚麼結論？', 'What can be concluded from (b)?',
      '管口的磁場約為中央的一半。', 'The field at the end is about half that at the centre.', '1')],
   **FL(sol_top, arrow=None, circuit=False, a=60))

# q14 難：兩方向偏轉不同
th_q14 = (50 + 40) / 2
B_q14 = 4.0e-5 * tand(th_q14)
I_q14 = B_q14 * 0.020 / K
sq(3, EX, '一名學生用指南針偏轉法研究一條豎直長直導線的磁場，指南針在導線北面 2.0 cm 處。電流向上時指南針向西偏轉 $50^\\circ$；把電流反向（量值不變）後，向東偏轉 $40^\\circ$。' + BHZ + BH_(4.0e-5) + '。' + MU0_ZH,
   'A student uses the compass deflection method to study the field of a long straight vertical wire, with the compass 2.0 cm north of the wire. With the current upwards the compass deflects $50^\\circ$ towards the west; after the current is reversed (same magnitude) it deflects $40^\\circ$ towards the east. ' + BHE + BH_(4.0e-5) + '. ' + MU0_EN,
   [P(1, 2, '提出一個令兩個偏轉角不同的原因。', 'Suggest a reason why the two deflections are different.',
      '指南針不是準確地在導線正北（導線的磁場不與地磁場垂直）；或附近有鐵製物件。', 'The compass is not exactly due north of the wire (the wire’s field is not perpendicular to the Earth’s field); or there is iron nearby.', '1'),
    P(1, 1, '學生取兩個偏轉角的平均值。寫出這個平均值。', 'The student takes the mean of the two deflections. State this mean.', r'$45^\circ$', r'$45^\circ$', '1A'),
    P(2, 3, '用平均偏轉角求導線中的電流。', 'Use the mean deflection to find the current in the wire.',
      r'$B=4.0\times10^{-5}\times\tan45^\circ=4.0\times10^{-5}$ T \quad 1M\\$I=\dfrac{2\pi rB}{\mu_0}=\dfrac{0.020\times4.0\times10^{-5}}{2\times10^{-7}}=%s$ A \quad 1A' % sf(I_q14, 2),
      r'$B=4.0\times10^{-5}\times\tan45^\circ=4.0\times10^{-5}$ T \quad 1M\\$I=\dfrac{2\pi rB}{\mu_0}=\dfrac{0.020\times4.0\times10^{-5}}{2\times10^{-7}}=%s$ A \quad 1A' % sf(I_q14, 2), '1M+1A'),
    P(1, 2, '建議一個方法，確保指南針在導線的正北。', 'Suggest a method to make sure that the compass is due north of the wire.',
      '未接通電流時，移動指南針，令其指針（南北方向）的延長線穿過導線。', 'With the current off, move the compass until the line of its needle (north–south) passes through the wire.', '1')])

# q15 易：小磁針（有圖）
sq(1, EX, '一條豎直長直導線穿過水平卡紙，電流流入紙面（俯視如圖）。四個小磁針 A、B、C、D 分別放在導線的正北、正東、正南及正西。導線的磁場比地磁場強得多。',
   'A long straight vertical wire passes through a horizontal card, with the current into the paper (top view shown). Four plotting compasses A, B, C and D are placed due north, east, south and west of the wire. The field of the wire is much stronger than the Earth’s field.',
   [P(1, 2, '寫出小磁針 A 和 B 的 N 極所指的方向。', 'State the directions in which the N-poles of compasses A and B point.',
      'A：東；B：南（磁場順時針）', 'A: east; B: south (the field is clockwise)', '1'),
    P(1, 1, '寫出小磁針 C 的 N 極所指的方向。', 'State the direction in which the N-pole of compass C points.', '西', 'West', '1'),
    P(1, 2, '關掉電流後，四個小磁針會怎樣？', 'What happens to the four compasses when the current is switched off?',
      '全部指向北（只受地磁場作用）。', 'They all point north (only the Earth’s field acts).', '1')],
   **FL(pcompasses, 'in', [(0, 1.5, 'A', 'right'), (1.5, 0, 'B', 'below'), (0, -1.5, 'C', 'right'), (-1.5, 0, 'D', 'below')]))

# q16 中：彈簧螺線管（有圖）
B_q16 = MU * 60 / 0.30 * 0.20
th_q16 = atand(B_q16 / 4.0e-5)
th_q16b = atand(B_q16 / 2 / 4.0e-5)
sq(2, EX, SOL_ZH + '螺線管由一條 60 匝的軟彈簧拉開至 0.30 m 而成，電流為 0.20 A。' + BHZ + BH_(4.0e-5) + '。' + MU0_ZH,
   SOL_EN + ' The solenoid is a slinky spring of 60 turns stretched to 0.30 m, carrying 0.20 A. ' + BHE + BH_(4.0e-5) + '. ' + MU0_EN,
   [P(2, 3, '計算管內中央的磁場。', 'Calculate the field at the centre inside.',
      r'$B=\dfrac{4\pi\times10^{-7}\times60\times0.20}{0.30}$ \quad 1M\\$=%s$ T \quad 1A' % sci(B_q16, 3), r'$B=\dfrac{4\pi\times10^{-7}\times60\times0.20}{0.30}$ \quad 1M\\$=%s$ T \quad 1A' % sci(B_q16, 3), '1M+1A'),
    P(1, 2, '求指南針的偏轉角。', 'Find the deflection of the compass.',
      r'$\tan\theta=\dfrac{%s}{4.0\times10^{-5}}$，$\theta\approx%s^\circ$' % (sci(B_q16, 3), angn(th_q16)), r'$\tan\theta=\dfrac{%s}{4.0\times10^{-5}}$, $\theta\approx%s^\circ$' % (sci(B_q16, 3), angn(th_q16)), '1A'),
    P(1, 2, '若把彈簧拉長至 0.60 m（電流不變），偏轉角變為多少？', 'If the spring is stretched to 0.60 m (same current), what is the deflection?',
      r'$B$ 減半，$\tan\theta=%s$，$\theta\approx%s^\circ$' % (sf(B_q16 / 2 / 4e-5, 3), angn(th_q16b)), r'$B$ halves, $\tan\theta=%s$, $\theta\approx%s^\circ$' % (sf(B_q16 / 2 / 4e-5, 3), angn(th_q16b)), '1A')],
   **FL(sol_top, arrow=None, circuit=False, a=round(th_q16)))

# q17 易：儀器作用（有圖）
sq(1, EX, SETUP_ZH, SETUP_EN,
   [P(1, 2, '安培計的作用是甚麼？它應怎樣連接？', 'What is the ammeter for? How should it be connected?',
      '量度導線中的電流；與導線串聯。', 'To measure the current in the wire; in series with the wire.', '1'),
    P(1, 1, '變阻器的作用是甚麼？', 'What is the rheostat for?', '改變（調節）電流。', 'To vary (adjust) the current.', '1'),
    P(1, 2, '為何連接電源的引線要遠離指南針？', 'Why should the leads to the supply be kept away from the compass?',
      '引線中的電流也產生磁場，會令指南針偏轉。', 'The current in the leads also produces a field which would deflect the compass.', '1')],
   **FL(wire_compass))

# q18 難：兩個電流的偏轉
th1_q18, I1_q18, th2_q18 = 31, 3.0, 50
I2_q18 = I1_q18 * tand(th2_q18) / tand(th1_q18)
BH_q18 = K * I1_q18 / 0.020 / tand(th1_q18)
sq(3, EX, '一名學生用指南針偏轉法研究一條長直導線的磁場，指南針在導線正北 2.0 cm 處。電流為 3.0 A 時偏轉 $31^\\circ$。' + MU0_ZH,
   'A student uses the compass deflection method to study the field of a long straight wire, with the compass 2.0 cm due north of the wire. With 3.0 A the deflection is $31^\\circ$. ' + MU0_EN,
   [P(1, 2, '說明為何 $\\tan\\theta$ 與電流成正比。', 'Explain why $\\tan\\theta$ is proportional to the current.',
      r'$\tan\theta=\dfrac{B}{B_{\mathrm{H}}}$，$B_{\mathrm{H}}$ 不變而 $B\propto I$。', r'$\tan\theta=\dfrac{B}{B_{\mathrm{H}}}$; $B_{\mathrm{H}}$ is constant and $B\propto I$.', '1'),
    P(2, 3, '電流改為多少時，偏轉角為 $50^\\circ$？', 'What current gives a deflection of $50^\\circ$?',
      r'$I_2=3.0\times\dfrac{\tan50^\circ}{\tan31^\circ}$ \quad 1M\\$\approx%s$ A \quad 1A' % sf(I2_q18, 2), r'$I_2=3.0\times\dfrac{\tan50^\circ}{\tan31^\circ}$ \quad 1M\\$\approx%s$ A \quad 1A' % sf(I2_q18, 2), '1M+1A'),
    P(2, 3, '求地磁場的水平分量。', 'Find the horizontal component of the Earth’s field.',
      r'$B=\dfrac{4\pi\times10^{-7}\times3.0}{2\pi\times0.020}=3.0\times10^{-5}$ T \quad 1M\\$B_{\mathrm{H}}=\dfrac{3.0\times10^{-5}}{\tan31^\circ}=%s$ T \quad 1A' % sci(BH_q18, 2),
      r'$B=\dfrac{4\pi\times10^{-7}\times3.0}{2\pi\times0.020}=3.0\times10^{-5}$ T \quad 1M\\$B_{\mathrm{H}}=\dfrac{3.0\times10^{-5}}{\tan31^\circ}=%s$ T \quad 1A' % sci(BH_q18, 2), '1M+1A')])

# q19 中：θ 與 r 表
r_q19 = [2.0, 3.0, 4.0, 6.0]
th_q19 = [angn(atand(K * 8.0 / (r / 100) / 4.0e-5)) for r in r_q19]
pr_q19 = [tand(float(t)) * r for t, r in zip(th_q19, r_q19)]
th_q19p = atand(4.0 / 8.0)
tb_q19 = [('$r$ / cm', [sf(r, 2) for r in r_q19]), ('$\\theta$', ['$%s^\\circ$' % t for t in th_q19])]
sq(2, EX, '一名學生用指南針偏轉法研究一條載 8.0 A 電流的長直導線的磁場，改變指南針與導線的距離 $r$，記錄偏轉角 $\\theta$' + TAN_ZH + '，結果如下表。',
   'A student uses the compass deflection method to study the field of a long straight wire carrying 8.0 A; the distance $r$ between the compass and the wire is varied and the deflection $\\theta$ recorded' + TAN_EN + ', as shown in the table.',
   [P(2, 3, '計算每組數據的 $r\\tan\\theta$（單位：cm）。', 'Calculate $r\\tan\\theta$ (in cm) for each set of data.',
      r'%s \quad 1M+1A' % '、'.join(sf(x, 2) for x in pr_q19), r'%s \quad 1M+1A' % ', '.join(sf(x, 2) for x in pr_q19), '1M+1A'),
    P(1, 2, '由此寫出導線的磁場 $B$ 與 $r$ 的關係。', 'Hence state the relation between the field $B$ of the wire and $r$.',
      r'$r\tan\theta$ 差不多不變，$B\propto\tan\theta$，所以 $B\propto\dfrac{1}{r}$。', r'$r\tan\theta$ is roughly constant and $B\propto\tan\theta$, so $B\propto\dfrac{1}{r}$.', '1'),
    P(1, 2, '預測 $r=8.0$ cm 時的偏轉角。', 'Predict the deflection when $r=8.0$ cm.',
      r'$\tan\theta=\dfrac{4.0}{8.0}=0.50$，$\theta\approx%s^\circ$' % angn(th_q19p), r'$\tan\theta=\dfrac{4.0}{8.0}=0.50$, $\theta\approx%s^\circ$' % angn(th_q19p), '1A')],
   **F(table(tb_q19, hw=1.6, cw=1.2), table(tb_q19, hw=1.6, cw=1.2)))

# q20 易：螺線管預測（有圖）
sq(1, EX, SOL_ZH + '接通電流後，指南針向東偏轉 $40^\\circ$。',
   SOL_EN + ' When the current is switched on, the compass deflects $40^\\circ$ towards the east.',
   [P(1, 1, '若把電流反向，指南針會怎樣？', 'What happens to the compass if the current is reversed?', '向西偏轉 $40^\\circ$。', 'It deflects $40^\\circ$ towards the west.', '1'),
    P(1, 1, '關掉電流後，指南針指向哪方？', 'Where does the compass point when the current is switched off?', '北', 'North', '1'),
    P(1, 2, '改用每米匝數較多的螺線管（電流不變），偏轉角會怎樣？', 'If a solenoid with more turns per metre is used (same current), what happens to the deflection?',
      '增加（管內磁場較強）。', 'It increases (the field inside is stronger).', '1')],
   **FL(sol_top, arrow=None, circuit=False, a=40))

# ======================================================================
# SQ：影響磁場的因素（10 題）
# ======================================================================

# g1 易
sq(1, FA, '一條長直導線載有 6.0 A 的電流，在距離 2.0 cm 處的磁場為 0.060 mT。求以下各情況中的磁場。',
   'A long straight wire carrying 6.0 A produces a field of 0.060 mT at a distance of 2.0 cm. Find the field in each of the following cases.',
   [P(1, 1, '電流增至 12 A，距離仍為 2.0 cm。', 'The current is increased to 12 A, the distance still 2.0 cm.', '0.12 mT', '0.12 mT', '1A'),
    P(1, 1, '電流仍為 6.0 A，距離為 6.0 cm。', 'The current is still 6.0 A, the distance is 6.0 cm.', '0.020 mT', '0.020 mT', '1A'),
    P(1, 2, '電流減至 3.0 A，距離為 1.0 cm。', 'The current is reduced to 3.0 A, the distance is 1.0 cm.',
      r'$0.060\times\dfrac{3.0}{6.0}\times\dfrac{2.0}{1.0}=0.060$ mT', r'$0.060\times\dfrac{3.0}{6.0}\times\dfrac{2.0}{1.0}=0.060$ mT', '1A')])

# g2 易
sq(1, FA, '一名學生想增強一個長螺線管內的磁場。',
   'A student wants to increase the field inside a long solenoid.',
   [P(2, 3, '在不改變電流的情況下，寫出兩個方法。', 'State two ways of doing this without changing the current.',
      '增加匝數而長度不變 \\quad 1\\\\把線圈壓縮至較短（每單位長度匝數增加）；或在管內放入軟鐵芯 \\quad 1', 'Increase the number of turns with the same length \\quad 1\\\\Compress the coil to a shorter length (more turns per unit length); or put a soft-iron core inside \\quad 1', '1+1'),
    P(1, 2, '他又建議把線圈拉長至原來長度的兩倍（匝數不變），同時把電流加倍。這樣能否增強管內磁場？解釋你的答案。', 'He also suggests stretching the coil to twice its original length (same number of turns) and doubling the current at the same time. Would this increase the field inside? Explain your answer.',
      r'不能；$B=\dfrac{\mu_0 NI}{l}$，$I$ 加倍而 $l$ 也加倍，磁場不變。', r'No; $B=\dfrac{\mu_0 NI}{l}$, and doubling $I$ while doubling $l$ leaves the field unchanged.', '1')])

# g3 中：彈簧螺線管，指南針偏轉表
N_g3, I_g3, BH_g3 = 50, 0.25, 4.0e-5
L_g3 = [0.30, 0.40, 0.50, 0.60]
th_g3 = [angn(atand(MU * N_g3 * I_g3 / L / BH_g3)) for L in L_g3]
BL_g3 = [tand(float(t)) * L for t, L in zip(th_g3, L_g3)]
tbz_g3 = [('彈簧長度 $L$ / m', [sf(L, 2) for L in L_g3]), ('$\\theta$', ['$%s^\\circ$' % t for t in th_g3])]
tbe_g3 = [('length $L$ / m', [sf(L, 2) for L in L_g3]), ('$\\theta$', ['$%s^\\circ$' % t for t in th_g3])]
avg_g3 = sum(BL_g3) / 4
N_g3c = BH_g3 * avg_g3 / (MU * I_g3)
sq(2, FA, '一條共 50 匝的軟彈簧水平地固定在兩個絕緣支架之間，軸沿東西方向，載有 0.25 A 的電流，成為一個螺線管。一個小指南針放在彈簧中部的軸上，未接通電流時指向北。改變彈簧的長度 $L$（電流不變），記錄指南針的偏轉角 $\\theta$，結果如下表。' + BHZ + BH_(BH_g3) + '。（彈簧可當作長螺線管。）',
   'A slinky spring of 50 turns is fixed horizontally between two insulating stands with its axis east–west, and carries a current of 0.25 A, forming a solenoid. A small compass is placed on the axis near the middle of the spring; with no current it points north. The length $L$ of the spring is varied (same current) and the deflection $\\theta$ of the compass is recorded, as shown in the table. ' + BHE + BH_(BH_g3) + '. (The spring can be treated as a long solenoid.)',
   [P(2, 3, '計算每組數據的 $L\\tan\\theta$，並由此說明管內磁場 $B\\propto\\dfrac{1}{L}$。', 'Calculate $L\\tan\\theta$ for each set of data, and hence show that the field inside $B\\propto\\dfrac{1}{L}$.',
      r'$L\tan\theta$：%s m \quad 1M\\差不多相同；$B=B_{\mathrm{H}}\tan\theta$，所以 $BL$ 不變，$B\propto\dfrac{1}{L}$ \quad 1' % ('、'.join(sf(x, 2) for x in BL_g3)),
      r'$L\tan\theta$: %s m \quad 1M\\roughly the same; $B=B_{\mathrm{H}}\tan\theta$, so $BL$ is constant and $B\propto\dfrac{1}{L}$ \quad 1' % (', '.join(sf(x, 2) for x in BL_g3)), '1M+1'),
    P(2, 3, '用 $L\\tan\\theta$ 的平均值驗證彈簧的匝數。' + MU0_ZH, 'Use the mean value of $L\\tan\\theta$ to verify the number of turns of the spring. ' + MU0_EN,
      r'$N=\dfrac{BL}{\mu_0 I}=\dfrac{4.0\times10^{-5}\times%s}{4\pi\times10^{-7}\times0.25}$ \quad 1M\\$\approx%d$ \quad 1A' % (sf(avg_g3, 2), round(N_g3c)),
      r'$N=\dfrac{BL}{\mu_0 I}=\dfrac{4.0\times10^{-5}\times%s}{4\pi\times10^{-7}\times0.25}$ \quad 1M\\$\approx%d$ \quad 1A' % (sf(avg_g3, 2), round(N_g3c)), '1M+1A'),
    P(1, 2, '為何不應把彈簧拉得太長？', 'Why should the spring not be stretched too much?',
      '各匝相距太遠，不再像長螺線管，管內磁場不均勻（不再符合 $B=\\dfrac{\\mu_0 NI}{L}$）；而且偏轉角太小，誤差的百分比較大。', 'The turns become too far apart, so it no longer behaves as a long solenoid and the field inside is not uniform (no longer $B=\\dfrac{\\mu_0 NI}{L}$); also the deflection becomes small, giving a large percentage error.', '1')],
   **F(table(tbz_g3, hw=2.8, cw=1.3), table(tbe_g3, hw=2.8, cw=1.3)))

# g4 中：兩個螺線管比較（表）
tbz_g4 = [('螺線管', ['A', 'B']), ('匝數', ['500', '300']), ('長度 / m', ['0.25', '0.10']), ('電流 / A', ['1.2', '0.80'])]
tbe_g4 = [('solenoid', ['A', 'B']), ('turns', ['500', '300']), ('length / m', ['0.25', '0.10']), ('current / A', ['1.2', '0.80'])]
BA4 = MU * 500 / 0.25 * 1.2
BB4 = MU * 300 / 0.10 * 0.80
sq(2, FA, '下表列出兩個長螺線管 A 和 B 的資料。',
   'The table shows information about two long solenoids A and B.',
   [P(2, 3, '求 A 內磁場與 B 內磁場之比。', 'Find the ratio of the field inside A to that inside B.',
      r'$B\propto\dfrac{NI}{l}$：$\dfrac{500\times1.2/0.25}{300\times0.80/0.10}$ \quad 1M\\$=\dfrac{2400}{2400}=1:1$ \quad 1A',
      r'$B\propto\dfrac{NI}{l}$: $\dfrac{500\times1.2/0.25}{300\times0.80/0.10}$ \quad 1M\\$=\dfrac{2400}{2400}=1:1$ \quad 1A', '1M+1A'),
    P(1, 2, '計算 A 內的磁場。' + MU0_ZH, 'Calculate the field inside A. ' + MU0_EN,
      r'$B=4\pi\times10^{-7}\times2000\times1.2=%s$ mT' % mT(BA4, 3), r'$B=4\pi\times10^{-7}\times2000\times1.2=%s$ mT' % mT(BA4, 3), '1A'),
    P(1, 2, '若在 A 內放入軟鐵芯，A 內的磁場會怎樣？', 'If a soft-iron core is put inside A, what happens to the field inside A?',
      '大大增強。', 'It increases greatly.', '1')],
   **F(table(tbz_g4, hw=2.0, cw=1.3), table(tbe_g4, hw=2.4, cw=1.3)))

# g5 中：兩條 B–1/r（4.0 A 及未知）
k_g5a = K * 5.0 * 1e3   # mT m
k_g5b = K * 10.0 * 1e3
mu_g5 = 2 * math.pi * (0.080e-3 / 80) / 5.0
sq(2, FA, '圖示兩條長直導線的磁場 $B$ 對 $\\dfrac{1}{r}$ 的線圖。導線 X 載有 5.0 A 的電流，導線 Y 的電流未知。',
   'The figure shows graphs of the field $B$ against $\\dfrac{1}{r}$ for two long straight wires. Wire X carries 5.0 A; the current in wire Y is unknown.',
   [P(2, 3, '求 X 的線圖的斜率，答案以 T m 表示。', 'Find the slope of the graph for X in T m.',
      r'斜率 $=\dfrac{0.080\times10^{-3}}{80}$ \quad 1M\\$=1.0\times10^{-6}$ T m \quad 1A', r'Slope $=\dfrac{0.080\times10^{-3}}{80}$ \quad 1M\\$=1.0\times10^{-6}$ T m \quad 1A', '1M+1A'),
    P(2, 3, '由此求 $\\mu_0$。', 'Hence find $\\mu_0$.',
      r'斜率 $=\dfrac{\mu_0 I}{2\pi}$ \quad 1M\\$\mu_0=\dfrac{2\pi\times1.0\times10^{-6}}{5.0}=%s$ T m A$^{-1}$ \quad 1A' % sci(mu_g5, 3),
      r'Slope $=\dfrac{\mu_0 I}{2\pi}$ \quad 1M\\$\mu_0=\dfrac{2\pi\times1.0\times10^{-6}}{5.0}=%s$ T m A$^{-1}$ \quad 1A' % sci(mu_g5, 3), '1M+1A'),
    P(1, 2, '求 Y 中的電流。', 'Find the current in Y.',
      r'$I_Y=5.0\times\dfrac{0.16}{0.080}=10$ A', r'$I_Y=5.0\times\dfrac{0.16}{0.080}=10$ A', '1A')],
   fig=graph(r'$\dfrac{1}{r}$ / m$^{-1}$', '$B$ / mT', 8, 8, 10, 0.02, 2, 2, lines=[(0, 0, 80, k_g5a * 80, 'X'), (0, 0, 80, k_g5b * 80, 'Y')]))

# g6 難：固定電壓，重繞
V6, N6, l6, R6 = 6.0, 200, 0.10, 3.0
I6a = V6 / R6
B6a = MU * N6 / l6 * I6a
I6b = V6 / (2 * R6)
B6b = MU * 2 * N6 / l6 * I6b
sq(3, FA, '一個長 0.10 m、共 200 匝的螺線管，線圈電阻為 3.0 $\\Omega$，接到一個 6.0 V、內阻可略的直流電源。' + MU0_ZH,
   'A solenoid of length 0.10 m with 200 turns has a coil resistance of 3.0 $\\Omega$. It is connected to a 6.0 V d.c. supply of negligible internal resistance. ' + MU0_EN,
   [P(2, 3, '計算管內的磁場。', 'Calculate the field inside the solenoid.',
      r'$I=\dfrac{6.0}{3.0}=2.0$ A \quad 1M\\$B=4\pi\times10^{-7}\times\dfrac{200}{0.10}\times2.0=%s$ mT \quad 1A' % mT(B6a, 3),
      r'$I=\dfrac{6.0}{3.0}=2.0$ A \quad 1M\\$B=4\pi\times10^{-7}\times\dfrac{200}{0.10}\times2.0=%s$ mT \quad 1A' % mT(B6a, 3), '1M+1A'),
    P(2, 3, '用同一種導線在同一條管上加繞一層，令匝數變為 400（長度仍為 0.10 m，導線總長度加倍），接到同一電源。計算管內的磁場。', 'Another layer of the same wire is wound on the same tube so that there are 400 turns (length still 0.10 m, total length of wire doubled). It is connected to the same supply. Calculate the field inside.',
      r'電阻 $=6.0$ $\Omega$，$I=1.0$ A \quad 1M\\$B=4\pi\times10^{-7}\times\dfrac{400}{0.10}\times1.0=%s$ mT \quad 1A' % mT(B6b, 3),
      r'Resistance $=6.0$ $\Omega$, $I=1.0$ A \quad 1M\\$B=4\pi\times10^{-7}\times\dfrac{400}{0.10}\times1.0=%s$ mT \quad 1A' % mT(B6b, 3), '1M+1A'),
    P(2, 3, '解釋為何匝數加倍卻不能增強磁場，並建議一個在使用同一電源下增強磁場的方法。', 'Explain why doubling the number of turns does not increase the field, and suggest a way to increase the field using the same supply.',
      '導線長度加倍，電阻加倍，電流減半，$nI$ 不變 \\quad 1\\\\改用較粗（電阻較小）的導線繞成；或在管內放入軟鐵芯 \\quad 1', 'The length of wire doubles so the resistance doubles and the current halves; $nI$ is unchanged \\quad 1\\\\Use thicker wire (lower resistance); or put a soft-iron core inside \\quad 1', '1+1')])

# g7 中：設計螺線管
B7g, l7g, I7g = 8.0e-3, 0.30, 3.0
N7g = B7g * l7g / (MU * I7g)
I7g2 = B7g * l7g / (MU * 700)
sq(2, FA, '一名技術員要製作一個長 0.30 m 的螺線管，令管內產生 8.0 mT 的磁場。電源最多只能提供 3.0 A 的電流。' + MU0_ZH,
   'A technician wants to make a solenoid of length 0.30 m that produces a field of 8.0 mT inside. The supply can provide at most 3.0 A. ' + MU0_EN,
   [P(2, 3, '求螺線管最少要有多少匝。', 'Find the minimum number of turns of the solenoid.',
      r'$N=\dfrac{Bl}{\mu_0 I}=\dfrac{8.0\times10^{-3}\times0.30}{4\pi\times10^{-7}\times3.0}=%s$ \quad 1M\\最少 %d 匝 \quad 1A' % (sf(N7g, 3), math.ceil(N7g)),
      r'$N=\dfrac{Bl}{\mu_0 I}=\dfrac{8.0\times10^{-3}\times0.30}{4\pi\times10^{-7}\times3.0}=%s$ \quad 1M\\at least %d turns \quad 1A' % (sf(N7g, 3), math.ceil(N7g)), '1M+1A'),
    P(1, 2, '若螺線管共繞 700 匝，需要多大的電流？', 'If the solenoid has 700 turns, what current is needed?',
      r'$I=\dfrac{8.0\times10^{-3}\times0.30}{4\pi\times10^{-7}\times700}=%s$ A' % sf(I7g2, 2), r'$I=\dfrac{8.0\times10^{-3}\times0.30}{4\pi\times10^{-7}\times700}=%s$ A' % sf(I7g2, 2), '1A'),
    P(1, 2, '若把 700 匝的螺線管壓縮至 0.20 m，所需電流變為多少？', 'If the 700-turn solenoid is compressed to 0.20 m, what current is needed now?',
      r'$I\propto l$：$%s\times\dfrac{0.20}{0.30}=%s$ A' % (sf(I7g2, 2), sf(I7g2 * 2 / 3, 2)), r'$I\propto l$: $%s\times\dfrac{0.20}{0.30}=%s$ A' % (sf(I7g2, 2), sf(I7g2 * 2 / 3, 2)), '1A')])

# g8 易：B–I 線圖讀數
k_g8 = 1.5
sq(1, FA, '圖示一個長螺線管內的磁場 $B$ 對電流 $I$ 的線圖。',
   'The figure shows the graph of the field $B$ inside a long solenoid against the current $I$.',
   [P(1, 1, '電流為 2.0 A 時，管內的磁場是多少？', 'What is the field inside when the current is 2.0 A?', '3.0 mT', '3.0 mT', '1A'),
    P(1, 2, '預測電流為 5.0 A 時的磁場。', 'Predict the field when the current is 5.0 A.', r'$1.5\times5.0=7.5$ mT', r'$1.5\times5.0=7.5$ mT', '1A'),
    P(1, 2, '若把螺線管壓縮至原來長度的一半（匝數不變），電流為 2.0 A 時的磁場是多少？', 'If the solenoid is compressed to half its original length (same number of turns), what is the field when the current is 2.0 A?',
      r'$B\propto\dfrac{1}{l}$：$3.0\times2=6.0$ mT', r'$B\propto\dfrac{1}{l}$: $3.0\times2=6.0$ mT', '1A')],
   fig=graph('$I$ / A', '$B$ / mT', 8, 12, 0.5, 0.5, 2, 2, lines=[(0, 0, 4.0, k_g8 * 4.0)], pts=[(1.0, 1.5), (2.0, 3.0), (3.0, 4.5), (4.0, 6.0)]))

# g9 難：1/r 還是 1/r²
tb_g9 = [('$r$ / cm', ['1.0', '2.0', '4.0']), ('$B$ / mT', ['0.24', '0.12', '0.060'])]
I_g9 = 0.24e-3 * 0.010 / K
sq(3, FA, '下表顯示一條長直導線的電流在不同距離 $r$ 處所產生的磁場 $B$。甲同學認為 $B\\propto\\dfrac{1}{r^2}$，乙同學認為 $B\\propto\\dfrac{1}{r}$。',
   'The table shows the field $B$ produced by the current in a long straight wire at different distances $r$. Student A thinks that $B\\propto\\dfrac{1}{r^2}$, while student B thinks that $B\\propto\\dfrac{1}{r}$.',
   [P(2, 3, '用表中數據判斷哪一位同學正確。', 'Use the data to decide which student is correct.',
      r'$Br$：$0.24\times1.0=0.12\times2.0=0.060\times4.0=0.24$（不變）\quad 1M\\$Br^2$ 不是常數，所以乙同學正確 \quad 1',
      r'$Br$: $0.24\times1.0=0.12\times2.0=0.060\times4.0=0.24$ (constant) \quad 1M\\$Br^2$ is not constant, so student B is correct \quad 1', '1M+1'),
    P(2, 3, '求導線中的電流。' + MU0_ZH, 'Find the current in the wire. ' + MU0_EN,
      r'$I=\dfrac{2\pi rB}{\mu_0}=\dfrac{0.010\times0.24\times10^{-3}}{2\times10^{-7}}$ \quad 1M\\$=%s$ A \quad 1A' % sf(I_g9, 2),
      r'$I=\dfrac{2\pi rB}{\mu_0}=\dfrac{0.010\times0.24\times10^{-3}}{2\times10^{-7}}$ \quad 1M\\$=%s$ A \quad 1A' % sf(I_g9, 2), '1M+1A'),
    P(1, 2, '在距離導線多遠處的磁場是 0.030 mT？', 'At what distance from the wire is the field 0.030 mT?',
      r'$r=\dfrac{0.24}{0.030}=8.0$ cm', r'$r=\dfrac{0.24}{0.030}=8.0$ cm', '1A')],
   **F(table(tb_g9, hw=1.8, cw=1.3), table(tb_g9, hw=1.8, cw=1.3)))

# g10 中：固定長度導線繞管
Lw10, d10, l10, I10 = 30.0, 0.025, 0.30, 1.5
N10 = Lw10 / (math.pi * d10)
N10r = round(N10)
B10 = MU * N10r / l10 * I10
sq(2, FA, '把 30 m 長的絕緣銅線單層繞在一條直徑 2.5 cm 的膠管上，成為一個長 0.30 m 的螺線管，並通以 1.5 A 的電流。' + MU0_ZH,
   'A 30 m length of insulated copper wire is wound in a single layer on a plastic tube of diameter 2.5 cm to form a solenoid of length 0.30 m, carrying a current of 1.5 A. ' + MU0_EN,
   [P(1, 2, '求螺線管的匝數。', 'Find the number of turns of the solenoid.',
      r'$N=\dfrac{30}{\pi\times0.025}\approx%d$' % N10r, r'$N=\dfrac{30}{\pi\times0.025}\approx%d$' % N10r, '1A'),
    P(2, 3, '計算管內的磁場。', 'Calculate the field inside the solenoid.',
      r'$B=\dfrac{4\pi\times10^{-7}\times%d\times1.5}{0.30}$ \quad 1M\\$=%s$ mT \quad 1A' % (N10r, mT(B10, 3)),
      r'$B=\dfrac{4\pi\times10^{-7}\times%d\times1.5}{0.30}$ \quad 1M\\$=%s$ mT \quad 1A' % (N10r, mT(B10, 3)), '1M+1A'),
    P(1, 2, '若改把同一段銅線繞在直徑 5.0 cm 的膠管上，螺線管長度及電流不變，管內磁場變為多少？', 'If the same wire is wound on a tube of diameter 5.0 cm instead, with the same solenoid length and current, what is the field inside?',
      r'匝數減半，$B=%s$ mT' % mT(B10 / 2, 3), r'The number of turns halves, $B=%s$ mT' % mT(B10 / 2, 3), '1A')])



# ======================================================================
# S：量度及研究磁場的實驗（13 題）
# ======================================================================
M0 = MU0_ZH
M0e = MU0_EN

# v1 易：求導線在指南針處的磁場及偏轉方向
B_v1 = K * 4.5 / 0.015
s_calc(1, EX, 2, 3, '一條豎直長直導線穿過一張水平卡紙，載有 4.5 A 向上的電流。一個小指南針放在卡紙上導線正北 1.5 cm 處，未接通電流時指向北。求電流在指南針處所產生的磁場，並指出接通電流後指南針的 N 極向東還是向西偏轉。' + M0,
       'A long straight vertical wire passes through a horizontal card and carries an upward current of 4.5 A. A small compass is on the card 1.5 cm due north of the wire and points north before the current is switched on. Find the field produced by the current at the compass, and state whether the N-pole of the compass is deflected towards the east or the west after the current is switched on. ' + M0e,
       r'$B=\dfrac{4\pi\times10^{-7}\times4.5}{2\pi\times0.015}=%s$ T \quad 1A\\俯視時電流流出紙面，磁場逆時針；導線正北的磁場指向西，所以 N 極向西偏轉 \quad 1A' % sci(B_v1, 2),
       r'$B=\dfrac{4\pi\times10^{-7}\times4.5}{2\pi\times0.015}=%s$ T \quad 1A\\Seen from above the current is out of the paper and the field is anticlockwise; due north of the wire the field points west, so the N-pole is deflected towards the west \quad 1A' % sci(B_v1, 2))

# v2 易
B_v2 = 3.5e-5 * tand(60)
s_calc(1, EX, 2, 3, '一個指南針放在一個軸沿東西方向的長螺線管內的中央。接通電流後，指南針偏轉 $60^\\circ$。' + BHZ + BH_(3.5e-5) + '。求管內的磁場。',
       'A compass is at the centre inside a long solenoid whose axis is east–west. When the current is switched on, the compass deflects by $60^\\circ$. ' + BHE + BH_(3.5e-5) + '. Find the field inside the solenoid.',
       r'$B=B_{\mathrm{H}}\tan60^\circ$ \quad 1M\\$=3.5\times10^{-5}\times1.73=%s$ T \quad 1A' % sci(B_v2, 2),
       r'$B=B_{\mathrm{H}}\tan60^\circ$ \quad 1M\\$=3.5\times10^{-5}\times1.73=%s$ T \quad 1A' % sci(B_v2, 2))

# v3 中
B_v3 = K * 2.0 / 0.015
th_v3 = atand(B_v3 / 4.0e-5)
s_calc(2, EX, 2, 3, '一個指南針放在一條豎直長直導線正北 1.5 cm 處，導線載有 2.0 A 的電流。' + BHZ + BH_(4.0e-5) + '。求指南針的偏轉角。' + M0,
       'A compass is 1.5 cm due north of a long straight vertical wire carrying 2.0 A. ' + BHE + BH_(4.0e-5) + '. Find the deflection of the compass. ' + M0e,
       r'$B=\dfrac{4\pi\times10^{-7}\times2.0}{2\pi\times0.015}=%s$ T \quad 1M\\$\tan\theta=\dfrac{%s}{4.0\times10^{-5}}$，$\theta\approx%s^\circ$ \quad 1A' % (sci(B_v3, 3), sci(B_v3, 3), angn(th_v3)),
       r'$B=\dfrac{4\pi\times10^{-7}\times2.0}{2\pi\times0.015}=%s$ T \quad 1M\\$\tan\theta=\dfrac{%s}{4.0\times10^{-5}}$, $\theta\approx%s^\circ$ \quad 1A' % (sci(B_v3, 3), sci(B_v3, 3), angn(th_v3)))

# v4 中：由合磁場分解求 BH 及電流
BR_v4 = 6.0e-5
BH_v4 = BR_v4 * math.cos(math.radians(40))
B_v4 = BR_v4 * math.sin(math.radians(40))
I_v4 = B_v4 * 0.025 / K
s_calc(2, EX, 2, 3, '一個小指南針放在一條豎直長直導線正北 2.5 cm 處，導線的磁場與地磁場的水平分量互相垂直。接通電流後，指南針處的水平合磁場為 $6.0\\times10^{-5}$ T，指南針靜止時偏離北方 $40^\\circ$。求地磁場的水平分量及導線中的電流。' + M0,
       'A small compass is 2.5 cm due north of a long straight vertical wire, where the field of the wire is perpendicular to the horizontal component of the Earth’s field. With the current switched on, the resultant horizontal field at the compass is $6.0\\times10^{-5}$ T and the compass comes to rest at $40^\\circ$ from north. Find the horizontal component of the Earth’s field and the current in the wire. ' + M0e,
       r'$B_{\mathrm{H}}=6.0\times10^{-5}\cos40^\circ=%s$ T \quad 1A\\$B=6.0\times10^{-5}\sin40^\circ=%s$ T，$I=\dfrac{2\pi rB}{\mu_0}=\dfrac{0.025\times%s}{2\times10^{-7}}=%s$ A \quad 1A' % (sci(BH_v4, 2), sci(B_v4, 3), sci(B_v4, 3), sf(I_v4, 2)),
       r'$B_{\mathrm{H}}=6.0\times10^{-5}\cos40^\circ=%s$ T \quad 1A\\$B=6.0\times10^{-5}\sin40^\circ=%s$ T, $I=\dfrac{2\pi rB}{\mu_0}=\dfrac{0.025\times%s}{2\times10^{-7}}=%s$ A \quad 1A' % (sci(BH_v4, 2), sci(B_v4, 3), sci(B_v4, 3), sf(I_v4, 2)))

# v5 中：換螺線管（n 及 I 都改變）後的偏轉角
t_v5 = tand(30) * 1.5 * (0.30 / 0.20)
th_v5 = atand(t_v5)
s_calc(2, EX, 2, 3, '一個長螺線管的軸沿東西方向，一個指南針放在管內中央。電流為 0.20 A 時，指南針偏轉 $30^\\circ$。把它換成一個每米匝數是原來 1.5 倍的長螺線管（放法相同，指南針仍在管內中央），電流改為 0.30 A。求指南針新的偏轉角。',
       'A compass is at the centre inside a long solenoid whose axis is east–west. With a current of 0.20 A the compass deflects by $30^\\circ$. The solenoid is replaced by a long solenoid with 1.5 times as many turns per metre (placed in the same way, with the compass still at its centre), and the current is changed to 0.30 A. Find the new deflection of the compass.',
       r'$\tan\theta\propto B\propto nI$：$\tan\theta=\tan30^\circ\times1.5\times\dfrac{0.30}{0.20}=%s$ \quad 1M\\$\theta\approx%s^\circ$ \quad 1A' % (sf(t_v5, 3), angn(th_v5)),
       r'$\tan\theta\propto B\propto nI$: $\tan\theta=\tan30^\circ\times1.5\times\dfrac{0.30}{0.20}=%s$ \quad 1M\\$\theta\approx%s^\circ$ \quad 1A' % (sf(t_v5, 3), angn(th_v5)))

# v6 中
BH_v6 = K / 0.030 / 0.16
s_calc(2, EX, 2, 3, '用指南針偏轉法研究一條長直導線的磁場，指南針與導線相距 3.0 cm' + TAN_ZH + '。$\\tan\\theta$ 對電流 $I$ 的線圖是斜率為 0.16 A$^{-1}$ 的直線。求地磁場的水平分量。' + M0,
       'The compass deflection method is used to study the field of a long straight wire, with the compass 3.0 cm from the wire' + TAN_EN + '. The graph of $\\tan\\theta$ against the current $I$ is a straight line of slope 0.16 A$^{-1}$. Find the horizontal component of the Earth’s field. ' + M0e,
       r'斜率 $=\dfrac{\mu_0}{2\pi rB_{\mathrm{H}}}$ \quad 1M\\$B_{\mathrm{H}}=\dfrac{2\times10^{-7}}{0.030\times0.16}=%s$ T \quad 1A' % sci(BH_v6, 2),
       r'Slope $=\dfrac{\mu_0}{2\pi rB_{\mathrm{H}}}$ \quad 1M\\$B_{\mathrm{H}}=\dfrac{2\times10^{-7}}{0.030\times0.16}=%s$ T \quad 1A' % sci(BH_v6, 2))

# v7 難：中性點
r_v7 = K * 10 / 4.0e-5
s_calc(3, EX, 3, 4, '一條豎直長直導線載有 10 A 的電流，其中性點在導線正西。' + BHZ + BH_(4.0e-5) + '，指向北。(i) 求中性點與導線的距離。(ii) 若電流加倍，原來中性點處的合磁場是多少？' + M0,
       'A long straight vertical wire carries 10 A and its neutral point is due west of the wire. ' + BHE + BH_(4.0e-5) + ', pointing north. (i) Find the distance between the neutral point and the wire. (ii) If the current is doubled, what is the resultant field at the original neutral point? ' + M0e,
       r'(i) $\dfrac{4\pi\times10^{-7}\times10}{2\pi r}=4.0\times10^{-5}$，$r=%s$ m \quad 1M+1A\\(ii) 導線的磁場變為 $8.0\times10^{-5}$ T（向南），合磁場 $=4.0\times10^{-5}$ T，指向南 \quad 1A' % sf(r_v7, 2),
       r'(i) $\dfrac{4\pi\times10^{-7}\times10}{2\pi r}=4.0\times10^{-5}$, $r=%s$ m \quad 1M+1A\\(ii) The wire’s field becomes $8.0\times10^{-5}$ T (south); resultant $=4.0\times10^{-5}$ T, pointing south \quad 1A' % sf(r_v7, 2))

# v8 易：指南針由導線正北移到正南
s_calc(1, EX, 2, 3, '一條豎直長直導線載有穩定電流。一個小指南針放在導線正北某處，接通電流後，N 極轉到北偏西 $30^\\circ$。把指南針移到導線正南、與導線距離相同之處（電流不變）。指南針的 N 極會指向哪個方向？解釋你的答案。',
       'A long straight vertical wire carries a steady current. A small compass placed somewhere due north of the wire has its N-pole turned to N $30^\\circ$ W when the current is switched on. The compass is moved to a point due south of the wire at the same distance (current unchanged). In which direction will the N-pole of the compass point? Explain your answer.',
       r'在正南，導線的磁場量值相同，但方向相反（指向東），仍與地磁場水平分量垂直 \quad 1M\\所以 N 極指向北偏東 $30^\circ$ \quad 1A',
       r'Due south, the wire’s field has the same magnitude but the opposite direction (pointing east), still perpendicular to the horizontal Earth’s field \quad 1M\\So the N-pole points N $30^\circ$ E \quad 1A')

# v9 中
I_v9 = 0.040 * 4.0e-5 / K
s_calc(2, EX, 2, 3, '用指南針偏轉法研究一條長直導線的磁場，電流固定' + TAN_ZH + '。$\\tan\\theta$ 對 $\\dfrac{1}{r}$ 的線圖是斜率為 0.040 m 的直線。' + BHZ + BH_(4.0e-5) + '。求導線中的電流。' + M0,
       'The compass deflection method is used to study the field of a long straight wire with a fixed current' + TAN_EN + '. The graph of $\\tan\\theta$ against $\\dfrac{1}{r}$ is a straight line of slope 0.040 m. ' + BHE + BH_(4.0e-5) + '. Find the current in the wire. ' + M0e,
       r'斜率 $=\dfrac{\mu_0 I}{2\pi B_{\mathrm{H}}}$ \quad 1M\\$I=\dfrac{0.040\times4.0\times10^{-5}}{2\times10^{-7}}=%s$ A \quad 1A' % sf(I_v9, 2),
       r'Slope $=\dfrac{\mu_0 I}{2\pi B_{\mathrm{H}}}$ \quad 1M\\$I=\dfrac{0.040\times4.0\times10^{-5}}{2\times10^{-7}}=%s$ A \quad 1A' % sf(I_v9, 2))

# v10 難：兩個位置偏轉角相同，求距離及 BH
r_v10 = 4.0 * 1.0 / (6.0 - 4.0)          # cm：4/r = 6/(r+1)
BH_v10 = K * 4.0 / (r_v10 / 100) / tand(50)
s_calc(3, EX, 3, 4, '一個小指南針放在一條豎直長直導線正北某處，導線的磁場與地磁場的水平分量互相垂直。電流為 4.0 A 時，指南針偏轉 $50^\\circ$。把指南針沿同一方向移遠 1.0 cm，並把電流增至 6.0 A，指南針的偏轉角仍是 $50^\\circ$。求指南針原來與導線的距離，以及地磁場的水平分量。' + M0,
       'A small compass is placed somewhere due north of a long straight vertical wire, where the field of the wire is perpendicular to the horizontal component of the Earth’s field. With a current of 4.0 A the compass deflects by $50^\\circ$. The compass is moved 1.0 cm further away along the same direction and the current is increased to 6.0 A; the deflection is still $50^\\circ$. Find the original distance between the compass and the wire, and the horizontal component of the Earth’s field. ' + M0e,
       r'偏轉角相同，導線的磁場相同，$\dfrac{I}{r}$ 不變：$\dfrac{4.0}{r}=\dfrac{6.0}{r+1.0}$ \quad 1M\\$r=%s$ cm \quad 1A\\$B_{\mathrm{H}}=\dfrac{B}{\tan50^\circ}=\dfrac{(2\times10^{-7})(4.0)}{(0.020)\tan50^\circ}=%s$ T \quad 1A' % (sf(r_v10, 2), sci(BH_v10, 2)),
       r'Same deflection, so the same field of the wire and $\dfrac{I}{r}$ is unchanged: $\dfrac{4.0}{r}=\dfrac{6.0}{r+1.0}$ \quad 1M\\$r=%s$ cm \quad 1A\\$B_{\mathrm{H}}=\dfrac{B}{\tan50^\circ}=\dfrac{(2\times10^{-7})(4.0)}{(0.020)\tan50^\circ}=%s$ T \quad 1A' % (sf(r_v10, 2), sci(BH_v10, 2)))

# v11 中
n_v11 = 4.0e-5 * tand(40) / (MU * 0.25)
s_calc(2, EX, 2, 3, '一個長螺線管的軸沿東西方向，載有 0.25 A 的電流。放在管內中央的指南針偏轉 $40^\\circ$。' + BHZ + BH_(4.0e-5) + '。求螺線管每米長度的匝數。' + M0,
       'A long solenoid with its axis east–west carries 0.25 A. A compass at the centre inside it deflects by $40^\\circ$. ' + BHE + BH_(4.0e-5) + '. Find the number of turns per metre of the solenoid. ' + M0e,
       r'$B=4.0\times10^{-5}\times\tan40^\circ=%s$ T \quad 1M\\$n=\dfrac{B}{\mu_0 I}\approx%s$ m$^{-1}$ \quad 1A' % (sci(4e-5 * tand(40), 3), sf(n_v11, 3)),
       r'$B=4.0\times10^{-5}\times\tan40^\circ=%s$ T \quad 1M\\$n=\dfrac{B}{\mu_0 I}\approx%s$ m$^{-1}$ \quad 1A' % (sci(4e-5 * tand(40), 3), sf(n_v11, 3)))

# v12 易：指南針在導線正西，導線磁場與地磁場反向
B_v12 = K * 7.0 / 0.050
s_calc(1, EX, 2, 3, '一條豎直長直導線穿過一張水平卡紙，載有 7.0 A 向上的電流。一個小指南針放在卡紙上導線正西 5.0 cm 處。' + BHZ + BH_(4.0e-5) + '，指向北。求指南針處的水平合磁場的量值及方向。' + M0,
       'A long straight vertical wire passes through a horizontal card and carries an upward current of 7.0 A. A small compass is on the card 5.0 cm due west of the wire. ' + BHE + BH_(4.0e-5) + ', pointing north. Find the magnitude and direction of the resultant horizontal field at the compass. ' + M0e,
       r'$B=\dfrac{4\pi\times10^{-7}\times7.0}{2\pi\times0.050}=%s$ T，在導線正西指向南 \quad 1M\\合磁場 $=4.0\times10^{-5}-%s=%s$ T，指向北（指南針仍指向北）\quad 1A' % (sci(B_v12, 2), sci(B_v12, 2), sci(4.0e-5 - B_v12, 2)),
       r'$B=\dfrac{4\pi\times10^{-7}\times7.0}{2\pi\times0.050}=%s$ T, pointing south due west of the wire \quad 1M\\Resultant $=4.0\times10^{-5}-%s=%s$ T, pointing north (the compass still points north) \quad 1A' % (sci(B_v12, 2), sci(B_v12, 2), sci(4.0e-5 - B_v12, 2)))

# v13 難
I_v13 = 2.0 * tand(55) / tand(25)
s_calc(3, EX, 3, 4, '用指南針偏轉法研究一條長直導線的磁場' + TAN_ZH + '。電流為 2.0 A 時偏轉 $25^\\circ$。指南針位置不變，要令偏轉角為 $55^\\circ$，電流應為多少？',
       'The compass deflection method is used to study the field of a long straight wire' + TAN_EN + '. With 2.0 A the deflection is $25^\\circ$. With the compass in the same place, what current gives a deflection of $55^\\circ$?',
       r'$\tan\theta\propto I$ \quad 1M\\$I=2.0\times\dfrac{\tan55^\circ}{\tan25^\circ}=2.0\times\dfrac{1.428}{0.466}$ \quad 1M\\$\approx%s$ A \quad 1A' % sf(I_v13, 2),
       r'$\tan\theta\propto I$ \quad 1M\\$I=2.0\times\dfrac{\tan55^\circ}{\tan25^\circ}=2.0\times\dfrac{1.428}{0.466}$ \quad 1M\\$\approx%s$ A \quad 1A' % sf(I_v13, 2))

# ======================================================================
# S：影響磁場的因素（7 題）
# ======================================================================

# u1 易
s_calc(1, FA, 2, 3, '一條長直導線在距離 3.0 cm 處的磁場為 0.090 mT。電流不變，求距離 4.5 cm 處的磁場。',
       'The field of a long straight wire at a distance of 3.0 cm is 0.090 mT. With the same current, find the field at a distance of 4.5 cm.',
       r'$B\propto\dfrac{1}{r}$ \quad 1M\\$B=0.090\times\dfrac{3.0}{4.5}=0.060$ mT \quad 1A',
       r'$B\propto\dfrac{1}{r}$ \quad 1M\\$B=0.090\times\dfrac{3.0}{4.5}=0.060$ mT \quad 1A')

# u2 易
s_calc(1, FA, 2, 3, '一個長螺線管內的磁場為 3.0 mT。把匝數加倍（長度不變），並把電流減至原來的 $\\dfrac{3}{4}$。求管內的新磁場。',
       'The field inside a long solenoid is 3.0 mT. The number of turns is doubled (same length) and the current is reduced to $\\dfrac{3}{4}$ of its value. Find the new field inside.',
       r'$B\propto NI$ \quad 1M\\$B=3.0\times2\times\dfrac{3}{4}=4.5$ mT \quad 1A',
       r'$B\propto NI$ \quad 1M\\$B=3.0\times2\times\dfrac{3}{4}=4.5$ mT \quad 1A')

# u3 中
B_u3 = 0.60 * (1.2 / 0.80) * (3.0 / 2.0)
s_calc(2, FA, 2, 3, '一條軟彈簧螺線管長 1.2 m，載有 2.0 A 的電流，管內磁場為 0.60 mT。把彈簧壓縮至 0.80 m（匝數不變），並把電流增至 3.0 A。求管內的新磁場。',
       'A slinky-spring solenoid of length 1.2 m carries 2.0 A and the field inside is 0.60 mT. The spring is compressed to 0.80 m (same number of turns) and the current is increased to 3.0 A. Find the new field inside.',
       r'$B\propto\dfrac{I}{l}$ \quad 1M\\$B=0.60\times\dfrac{1.2}{0.80}\times\dfrac{3.0}{2.0}=%s$ mT \quad 1A' % sf(B_u3, 3),
       r'$B\propto\dfrac{I}{l}$ \quad 1M\\$B=0.60\times\dfrac{1.2}{0.80}\times\dfrac{3.0}{2.0}=%s$ mT \quad 1A' % sf(B_u3, 3))

# u4 中
r_u4 = 4.0 * (7.5 / 5.0) * (0.050 / 0.025)
s_calc(2, FA, 2, 3, '一條長直導線載有 5.0 A 的電流時，在距離 4.0 cm 處的磁場為 0.050 mT。若電流增至 7.5 A，在距離導線多遠處的磁場是 0.025 mT？',
       'When a long straight wire carries 5.0 A, the field at a distance of 4.0 cm is 0.050 mT. If the current is increased to 7.5 A, at what distance from the wire is the field 0.025 mT?',
       r'$r\propto\dfrac{I}{B}$ \quad 1M\\$r=4.0\times\dfrac{7.5}{5.0}\times\dfrac{0.050}{0.025}=%s$ cm \quad 1A' % sf(r_u4, 2),
       r'$r\propto\dfrac{I}{B}$ \quad 1M\\$r=4.0\times\dfrac{7.5}{5.0}\times\dfrac{0.050}{0.025}=%s$ cm \quad 1A' % sf(r_u4, 2))

# u5 中
BY_u5 = 3.0 * (900 / 0.60) / (400 / 0.20)
s_calc(2, FA, 2, 3, '兩個長螺線管 X 和 Y 串聯。X 有 400 匝，長 0.20 m；Y 有 900 匝，長 0.60 m。X 內的磁場為 3.0 mT。求 Y 內的磁場。',
       'Two long solenoids X and Y are connected in series. X has 400 turns and length 0.20 m; Y has 900 turns and length 0.60 m. The field inside X is 3.0 mT. Find the field inside Y.',
       r'電流相同，$B\propto\dfrac{N}{l}$：$\dfrac{400}{0.20}=2000$ m$^{-1}$，$\dfrac{900}{0.60}=1500$ m$^{-1}$ \quad 1M\\$B_Y=3.0\times\dfrac{1500}{2000}=%s$ mT \quad 1A' % sf(BY_u5, 3),
       r'Same current, $B\propto\dfrac{N}{l}$: $\dfrac{400}{0.20}=2000$ m$^{-1}$, $\dfrac{900}{0.60}=1500$ m$^{-1}$ \quad 1M\\$B_Y=3.0\times\dfrac{1500}{2000}=%s$ mT \quad 1A' % sf(BY_u5, 3))

# u6 中
Bw_u6 = K * 20 / 0.020
I_u6 = Bw_u6 / (MU * 1000)
s_calc(2, FA, 3, 4, '一條載 20 A 電流的長直導線在距離 2.0 cm 處產生某磁場。一個每米有 1000 匝的長螺線管要在管內產生相同量值的磁場，所需的電流是多少？' + M0,
       'A long straight wire carrying 20 A produces a certain field at a distance of 2.0 cm. What current is needed in a long solenoid with 1000 turns per metre to produce a field of the same magnitude inside? ' + M0e,
       r'$B=\dfrac{4\pi\times10^{-7}\times20}{2\pi\times0.020}=%s$ T \quad 1M\\$%s=4\pi\times10^{-7}\times1000\times I$ \quad 1M\\$I=%s$ A \quad 1A' % (sci(Bw_u6, 2), sci(Bw_u6, 2), sf(I_u6, 2)),
       r'$B=\dfrac{4\pi\times10^{-7}\times20}{2\pi\times0.020}=%s$ T \quad 1M\\$%s=4\pi\times10^{-7}\times1000\times I$ \quad 1M\\$I=%s$ A \quad 1A' % (sci(Bw_u6, 2), sci(Bw_u6, 2), sf(I_u6, 2)))

# u7 難
B_u7 = 4.5 * 1.5
s_calc(3, FA, 3, 4, '一個長螺線管接到一個電壓固定、內阻可略的電源，管內磁場為 4.5 mT。把螺線管截短，只保留原來長度的 $\\dfrac{2}{3}$（線圈疏密不變），再接到同一電源。求管內的新磁場。',
       'A long solenoid connected to a supply of fixed voltage and negligible internal resistance has a field of 4.5 mT inside. The solenoid is shortened to $\\dfrac{2}{3}$ of its original length (same spacing of turns) and connected to the same supply. Find the new field inside.',
       r'$n$ 不變；導線長度變為 $\dfrac{2}{3}$，電阻變為 $\dfrac{2}{3}$ \quad 1M\\電流變為 $\dfrac{3}{2}$ 倍 \quad 1M\\$B=4.5\times\dfrac{3}{2}=%s$ mT \quad 1A' % sf(B_u7, 3),
       r'$n$ is unchanged; the wire becomes $\dfrac{2}{3}$ as long, so the resistance becomes $\dfrac{2}{3}$ \quad 1M\\the current becomes $\dfrac{3}{2}$ times \quad 1M\\$B=4.5\times\dfrac{3}{2}=%s$ mT \quad 1A' % sf(B_u7, 3))




# ======================================================================
def _selfcheck():
    from collections import Counter
    assert len(Q) == 100, len(Q)
    cnt = Counter((q['topic'], q['kind']) for q in Q)
    assert cnt == Counter({('exp', 'MC'): 33, ('exp', 'SQ'): 20, ('exp', 'S'): 13,
                           ('factors', 'MC'): 17, ('factors', 'SQ'): 10, ('factors', 'S'): 7}), cnt
    for i, q in enumerate(Q):
        assert q['diff'] in (1, 2, 3)
        if q['kind'] == 'MC':
            idx = 'ABCD'.index(q['answer'])
            for j, L in enumerate(('zh', 'en')):
                o = q.get('opts_' + L) or q['opts']
                assert len(o) == 4 and len(set(o)) == 4, (i, o)
                assert o[idx] == q['_c'][j], (i, L, o[idx], q['_c'][j])
        elif q['kind'] == 'SQ':
            assert 2 <= len(q['parts']) <= 4, i
            assert 2 <= sum(p['marks'] for p in q['parts']) <= 8, i
        else:
            assert 2 <= q['marks'] <= 3, i
    # 重算主要數值
    assert abs(B_q1 - 4.0e-5) < 1e-15 and abs(r_m16 - 0.05) < 1e-12 and abs(r_q6 - 0.015) < 1e-12 and abs(BE_q6 - 2.0e-5) < 1e-15
    assert abs(BH_m20 - 4.0e-5) < 1e-15 and abs(I_m21 - 10) < 1e-9 and abs(I_q14 - 4.0) < 1e-9
    assert abs(B_v1 - 6.0e-5) < 1e-15 and abs(r_v10 - 2.0) < 1e-12 and abs(B_v12 - 2.8e-5) < 1e-15 and abs(I_v9 - 8.0) < 1e-9 and abs(s_q9 - 0.030) < 1e-12
    assert abs(B7 - 0.036) < 1e-12 and abs(B6a - B6b) < 1e-15 and abs(BA4 - BB4) < 1e-15 and abs(I_g9 - 12) < 1e-9
    assert angn(th_m13) == '58' and angn(th_m24) == '49'
    d = Counter(q['diff'] for q in Q)
    dk = {k: dict(sorted(Counter(q['diff'] for q in Q if q['kind'] == k).items())) for k in ('MC', 'SQ', 'S')}
    a = Counter(q['answer'] for q in Q if q['kind'] == 'MC')
    figs = sum(1 for q in Q if q.get('fig') or q.get('fig_zh'))
    sqf = sum(1 for q in Q if q['kind'] == 'SQ' and (q.get('fig') or q.get('fig_zh')))
    return dict(diff=dict(sorted(d.items())), by_kind=dk, ans=dict(sorted(a.items())), figs=figs, sq_with_fig=sqf)


if __name__ == '__main__':
    print(_selfcheck())
else:
    _selfcheck()
