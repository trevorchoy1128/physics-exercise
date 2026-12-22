# A2 新題（批次 A2-b7）：傳導（cond）、輻射（rad）、傳熱率與能量計算（rate）
# 重點：設計公平測試實驗、控制變量、解釋異常結果（綜合題及難題）
import math
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
from figlib import thermometer, bulb  # noqa: F401

TOPICS = {
    'cond': {'zh': '傳導', 'en': 'Conduction'},
    'rad': {'zh': '輻射', 'en': 'Radiation'},
    'rate': {'zh': '傳熱率與能量計算', 'en': 'Rate of energy transfer'},
}
T = 'cond'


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
    """科學記數：a\\times10^{b}（不含 $）。"""
    e = math.floor(math.log10(abs(x)))
    m = x / 10 ** e
    if float(sf(m, n)) >= 10:
        e += 1
        m = x / 10 ** e
    return r'%s\times10^{%d}' % (sf(m, n), e)


def dp(x, n=1):
    return '%.*f' % (n, x + 1e-12 if x >= 0 else x - 1e-12)


# ---------------- 圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round,line join=round]'
END = r'\end{tikzpicture}'
ARW = r'-{Stealth[length=1.6mm]}'


def table(rows, hw=2.4, cw=1.6, rh=0.62, widths=None):
    """rows：[[格1, 格2, ...], ...]，第一列為標題列。"""
    ncol = len(rows[0])
    if widths is None:
        widths = [hw] + [cw] * (ncol - 1)
    xs = [0]
    for w in widths:
        xs.append(xs[-1] + w)
    W, H = xs[-1], rh * len(rows)
    b = PIC + r'\draw (0,0) rectangle (%.2f,%.2f);' % (W, -H)
    b += r'\draw (0,%.2f) -- (%.2f,%.2f);' % (-rh, W, -rh)
    for r in range(2, len(rows)):
        b += r'\draw[gray] (0,%.2f) -- (%.2f,%.2f);' % (-r * rh, W, -r * rh)
    for x in xs[1:-1]:
        b += r'\draw (%.2f,0) -- (%.2f,%.2f);' % (x, x, -H)
    for r, row in enumerate(rows):
        y = -(r + 0.5) * rh
        for c, v in enumerate(row):
            b += r'\node at (%.2f,%.2f) {%s};' % ((xs[c] + xs[c + 1]) / 2, y, v)
    return b + END


def graph(x0, x1, dx, y0, y1, dy, xl, yl, curves, c=0.45, xt=2, yt=2, extra='', pts=None):
    """方格線圖（方格為正方形，邊長 c cm）。curves：[(點列, tikz 選項, 標籤, 標籤位置(數據座標), anchor)]。"""
    nx, ny = round((x1 - x0) / dx), round((y1 - y0) / dy)
    W, H = nx * c, ny * c
    X = lambda v: (v - x0) / dx * c
    Y = lambda v: (v - y0) / dy * c
    b = PIC
    b += r'\draw[gray!40,line width=0.3pt] (0,0) grid[step=%.3f] (%.3f,%.3f);' % (c, W, H)
    b += r'\draw[-{Stealth[length=2mm]}] (0,0) -- (%.3f,0) node[right] {%s};' % (W + 0.35, xl)
    b += r'\draw[-{Stealth[length=2mm]}] (0,0) -- (0,%.3f) node[above] {%s};' % (H + 0.35, yl)
    for i in range(0, nx + 1, xt):
        b += r'\draw (%.3f,0) -- ++(0,-0.08) node[below,inner sep=2pt] {\footnotesize %g};' % (i * c, x0 + i * dx)
    for j in range(0, ny + 1, yt):
        b += r'\draw (0,%.3f) -- ++(-0.08,0) node[left,inner sep=2pt] {\footnotesize %g};' % (j * c, y0 + j * dy)
    for P_, opt, lab, lp, anc in curves:
        b += r'\draw[%s] plot[smooth] coordinates {%s};' % (opt, ' '.join('(%.3f,%.3f)' % (X(p), Y(q)) for p, q in P_))
        if lab:
            b += r'\node[%s,inner sep=2pt,fill=white] at (%.3f,%.3f) {%s};' % (anc, X(lp[0]), Y(lp[1]), lab)
    for p, q in (pts or []):
        b += r'\draw (%.3f,%.3f) +(-0.08,-0.08) -- +(0.08,0.08) +(-0.08,0.08) -- +(0.08,-0.08);' % (X(p), Y(q))
    b += extra
    return b + END


def samp(f, a, b, n=40):
    return [(a + (b - a) * i / n, f(a + (b - a) * i / n)) for i in range(n + 1)]


def cool(T0, Ta, k):
    return lambda t: Ta + (T0 - Ta) * math.exp(-k * t)


def flame(x, y, s=1.0):
    """本生燈火焰（尖端向上），(x,y) 為火焰底部中心。"""
    return (r'\draw[line width=0.6pt,fill=gray!20] (%.3f,%.3f) .. controls (%.3f,%.3f) and (%.3f,%.3f) .. (%.3f,%.3f) '
            r'.. controls (%.3f,%.3f) and (%.3f,%.3f) .. (%.3f,%.3f);') % (
        x - 0.18 * s, y, x - 0.28 * s, y + 0.3 * s, x - 0.05 * s, y + 0.45 * s, x, y + 0.75 * s,
        x + 0.05 * s, y + 0.45 * s, x + 0.28 * s, y + 0.3 * s, x + 0.18 * s, y) + \
        r'\draw[line width=0.6pt] (%.3f,%.3f) rectangle (%.3f,%.3f);' % (x - 0.12 * s, y, x + 0.12 * s, y - 0.9 * s)



def hatch(x0, y0, x1, y1, sp=0.12):
    """手畫斜線陰影（不用 patterns 庫）。"""
    b = r'\begin{scope}\clip (%.3f,%.3f) rectangle (%.3f,%.3f);' % (x0, y0, x1, y1)
    w, h = x1 - x0, y1 - y0
    n = int((w + h) / sp) + 1
    b += ''.join(r'\draw[gray,line width=0.3pt] (%.3f,%.3f) -- ++(%.3f,%.3f);' % (x0 - h + i * sp, y0, h, h) for i in range(n))
    return b + r'\end{scope}'


def beaker(x0, x1, y0, y1, wl, fill='gray!15'):
    b = r'\fill[%s] (%.3f,%.3f) rectangle (%.3f,%.3f);' % (fill, x0, y0, x1, wl)
    b += r'\draw[line width=0.8pt] (%.3f,%.3f) -- (%.3f,%.3f) -- (%.3f,%.3f) -- (%.3f,%.3f) -- (%.3f,%.3f) -- (%.3f,%.3f);' % (
        x0 - 0.1, y1, x0, y1 - 0.08, x0, y0, x1, y0, x1, y1 - 0.08, x1 + 0.1, y1)
    return b


def pin(x, y):
    """以蠟黏在棒底的圖釘：(x,y) 為棒底。"""
    return (r'\fill[gray!60] (%.3f,%.3f) ellipse (0.07 and 0.05);' % (x, y - 0.03) +
            r'\draw[line width=0.6pt] (%.3f,%.3f) -- (%.3f,%.3f);' % (x, y - 0.06, x, y - 0.36) +
            r'\draw[line width=0.6pt,fill=white] (%.3f,%.3f) ellipse (0.11 and 0.04);' % (x, y - 0.38))


def fig_trough(L, names=None, xs=(3, 6, 9, 12)):
    """熱水槽側壁伸出三枝棒，棒底以蠟黏住圖釘（距槽 3、6、9、12 cm）。"""
    t = {'zh': ('熱水', '蠟', '圖釘'), 'en': ('hot water', 'wax', 'drawing pin')}[L]
    names = names or {'zh': ('銅', '鐵', '玻璃'), 'en': ('copper', 'iron', 'glass')}[L]
    b = PIC
    b += r'\fill[gray!15] (0,0) rectangle (2.0,2.6);'
    b += r'\draw[line width=0.9pt] (0,3.0) -- (0,0) -- (2.0,0) -- (2.0,3.0);'
    b += r'\node at (1.0,0.3) {%s};' % t[0]
    k = 0.42  # 每 cm 的長度
    for i, (yy, nm) in enumerate(zip((2.25, 1.45, 0.65), names)):
        b += r'\fill[white] (1.2,%.3f) rectangle (%.3f,%.3f);' % (yy - 0.06, 2.0 + 13.5 * k, yy + 0.06)
        b += r'\draw[line width=0.6pt] (1.2,%.3f) rectangle (%.3f,%.3f);' % (yy - 0.06, 2.0 + 13.5 * k, yy + 0.06)
        b += r'\fill[gray!50] (1.95,%.3f) rectangle (2.05,%.3f);' % (yy - 0.12, yy + 0.12)
        for x in xs:
            b += pin(2.0 + x * k, yy - 0.06)
        b += r'\node[right] at (%.3f,%.3f) {%s};' % (2.05 + 13.5 * k, yy, nm)
    for x in xs:
        b += r'\node[above,inner sep=1pt,font=\footnotesize] at (%.3f,2.33) {%d cm};' % (2.0 + x * k, x)
    b += r'\draw[%s] (%.3f,-0.25) node[below,inner sep=1pt] {%s} -- (%.3f,0.56);' % (ARW, 2.0 + 4.5 * k, t[1], 2.0 + 3 * k - 0.05)
    b += r'\draw[%s] (%.3f,-0.25) node[below,inner sep=1pt] {%s} -- (%.3f,0.30);' % (ARW, 2.0 + 10.5 * k, t[2], 2.0 + 9 * k + 0.1)
    return b + END


def fig_paper_rod(L):
    t = {'zh': ('木', '黃銅', '紙', '火焰'), 'en': ('wood', 'brass', 'paper', 'flame')}[L]
    b = PIC
    b += r'\fill[gray!35] (0,0) rectangle (3,0.5); \fill[gray!8] (3,0) rectangle (6,0.5);'
    b += r'\draw[line width=0.7pt] (0,0) rectangle (6,0.5) (3,0) -- (3,0.5);'
    b += r'\draw[line width=0.5pt,dashed] (1.6,-0.08) rectangle (4.4,0.58);'
    b += r'\node[above] at (0.8,0.5) {%s}; \node[above] at (5.2,0.5) {%s};' % (t[0], t[1])
    b += r'\draw[%s] (3.0,1.25) node[above,inner sep=1pt] {%s} -- (3.4,0.62);' % (ARW, t[2])
    b += flame(3.0, -1.05, 1.0)
    b += r'\node[right] at (3.35,-0.85) {%s};' % t[3]
    return b + END


def fig_ice_blocks(L):
    t = {'zh': ('冰塊', '鋁塊', '膠塊', '桌面'), 'en': ('ice cube', 'aluminium block', 'plastic block', 'bench')}[L]
    b = PIC
    b += r'\draw[line width=0.8pt] (-0.4,0) -- (7.4,0);'
    b += r'\fill[gray!35] (0,0) rectangle (2.6,0.7); \draw[line width=0.7pt] (0,0) rectangle (2.6,0.7);'
    b += r'\fill[gray!8] (4.4,0) rectangle (7.0,0.7); \draw[line width=0.7pt] (4.4,0) rectangle (7.0,0.7);'
    for x in (1.3, 5.7):
        b += r'\draw[line width=0.6pt,fill=white] (%.2f,0.7) rectangle (%.2f,1.3);' % (x - 0.3, x + 0.3)
    b += r'\node[below] at (1.3,-0.05) {%s}; \node[below] at (5.7,-0.05) {%s};' % (t[1], t[2])
    b += r'\draw[%s] (3.5,1.6) node[above,inner sep=1pt] {%s} -- (1.65,1.15);' % (ARW, t[0])
    b += r'\draw[%s] (3.5,1.6) -- (5.35,1.15);' % ARW
    return b + END


def fig_testtube(L):
    t = {'zh': ('水在此沸騰', '冰（以鐵絲網壓住）', '火焰'), 'en': ('water boils here', 'ice (held down by wire gauze)', 'flame')}[L]
    b = PIC
    b += r'\begin{scope}[rotate=-30]'
    b += r'\fill[gray!15] (-0.3,0.0) rectangle (0.3,3.6); \fill[gray!15] (0,0) circle (0.3);'
    b += r'\draw[line width=0.8pt] (-0.3,4.3) -- (-0.3,0) arc[start angle=180,end angle=360,radius=0.3] -- (0.3,4.3);'
    b += r'\draw[line width=0.4pt,fill=white] (-0.22,-0.15) rectangle (0.2,0.35) (-0.2,0.45) rectangle (0.18,0.9);'
    b += r'\draw[line width=0.5pt] (-0.3,1.0) -- (0.3,1.1) (-0.3,1.1) -- (0.3,1.0);'
    b += r'\coordinate (TOP) at (0.3,3.0); \coordinate (BOT) at (0.3,0.4); \coordinate (FL) at (0,3.0);'
    b += r'\end{scope}'
    b += r'\draw[%s] (3.2,3.6) node[right,inner sep=1pt] {%s} -- (TOP);' % (ARW, t[0])
    b += r'\draw[%s] (2.4,0.0) node[right,inner sep=1pt] {%s} -- (BOT);' % (ARW, t[1])
    b += flame(1.95, 1.9, 0.9)
    b += r'\node[right] at (2.25,2.0) {%s};' % t[2]
    return b + END


def wrapped(x, lab, wrap=True, thick=0.18):
    """燒杯（外包一層物料）＋溫度計。x 為燒杯左邊。"""
    b = ''
    if wrap:
        b += hatch(x - thick, 0, x, 1.9) + hatch(x + 1.4, 0, x + 1.4 + thick, 1.9) + hatch(x - thick, -thick, x + 1.4 + thick, 0)
        b += r'\draw[line width=0.4pt] (%.3f,1.9) -- (%.3f,%.3f) -- (%.3f,%.3f) -- (%.3f,1.9);' % (x - thick, x - thick, -thick, x + 1.4 + thick, -thick, x + 1.4 + thick)
    b += beaker(x, x + 1.4, 0, 2.1, 1.5)
    b += thermometer(x + 0.7, 0.35, length=2.6, level=0.45)
    b += r'\node[below] at (%.3f,%.3f) {%s};' % (x + 0.7, -thick - 0.05, lab)
    return b


def fig_wrapped(L, labs):
    b = PIC
    for i, lab in enumerate(labs):
        b += wrapped(i * 2.4, lab)
    return b + END


def fig_pot(L):
    t = {'zh': ('銅底', '不銹鋼煲身', '膠柄', '火焰'), 'en': ('copper base', 'stainless steel body', 'plastic handle', 'flame')}[L]
    b = PIC
    b += r'\fill[gray!15] (0,0.15) rectangle (3,1.3);'
    b += r'\draw[line width=0.9pt] (0,1.8) -- (0,0) -- (3,0) -- (3,1.8);'
    b += r'\fill[gray!60] (0,0) rectangle (3,0.15);'
    b += r'\draw[line width=0.6pt,fill=gray!40] (3,1.45) -- (4.6,1.6) -- (4.6,1.3) -- (3,1.2) -- cycle;'
    b += r'\draw[%s] (-0.6,-0.5) node[below,inner sep=1pt] {%s} -- (0.4,0.07);' % (ARW, t[0])
    b += r'\draw[%s] (-0.8,1.9) node[above,inner sep=1pt] {%s} -- (-0.02,1.5);' % (ARW, t[1])
    b += r'\node[above] at (4.2,1.62) {%s};' % t[2]
    b += flame(1.5, -1.0, 1.0)
    b += r'\node[right] at (1.85,-0.8) {%s};' % t[3]
    return b + END


def fig_rod_sensors(L, lagged=False):
    t = {'zh': ('沸水', '銅棒', '溫度感應器', '冰水', '隔熱物料'), 'en': ('boiling water', 'copper rod', 'temperature sensors', 'ice water', 'insulating material')}[L]
    b = PIC
    b += beaker(0, 1.6, 0, 2.0, 1.6, fill='gray!25') + beaker(7.6, 9.2, 0, 2.0, 1.6, fill='gray!8')
    b += r'\node at (0.8,0.3) {%s}; \node at (8.4,0.3) {%s};' % (t[0], t[3])
    b += r'\fill[white] (0.8,1.15) rectangle (8.4,1.35); \draw[line width=0.6pt] (0.8,1.15) rectangle (8.4,1.35);'
    if lagged:
        b += hatch(1.7, 1.35, 7.5, 1.6) + hatch(1.7, 0.9, 7.5, 1.15)
        b += r'\draw[line width=0.4pt] (1.7,0.9) rectangle (7.5,1.6);'
        b += r'\draw[%s] (6.6,0.2) node[below,inner sep=1pt] {%s} -- (6.3,0.88);' % (ARW, t[4])
    for x, lab in zip((2.6, 3.9, 5.2, 6.5), 'PQRS'):
        b += r'\fill (%.2f,1.35) circle (0.07); \draw[line width=0.5pt] (%.2f,1.35) -- (%.2f,2.3);' % (x, x, x)
        b += r'\node[above,inner sep=1pt] at (%.2f,2.3) {%s};' % (x, lab)
    b += r'\node[above] at (4.55,2.65) {%s};' % t[2]
    if not lagged:
        b += r'\draw[%s] (4.55,0.3) node[below,inner sep=1pt] {%s} -- (4.55,1.12);' % (ARW, t[1])
    return b + END


# ---- 輻射用圖 ----
def can(x, w, h, lab, black, thermo=True, lid=True, level=0.5, water=True):
    """金屬罐剖面：外表面以粗線表示（啞黑：黑色粗邊；光亮：淺灰粗邊）。x 為左邊。"""
    b = ''
    if water:
        b += r'\fill[gray!12] (%.3f,0) rectangle (%.3f,%.3f);' % (x, x + w, h * 0.8)
    col = 'black' if black else 'gray!25'
    b += r'\draw[line width=3pt,%s] (%.3f,%.3f) -- (%.3f,0) -- (%.3f,0) -- (%.3f,%.3f);' % (col, x, h, x, x + w, x + w, h)
    b += r'\draw[line width=0.4pt] (%.3f,%.3f) -- (%.3f,%.3f) -- (%.3f,%.3f) -- (%.3f,%.3f);' % (
        x - 0.053, h, x - 0.053, -0.053, x + w + 0.053, -0.053, x + w + 0.053, h)
    if lid:
        b += r'\draw[line width=0.6pt,fill=white] (%.3f,%.3f) rectangle (%.3f,%.3f);' % (x - 0.12, h, x + w + 0.12, h + 0.12)
    if thermo:
        b += r'\fill[white] (%.3f,%.3f) rectangle (%.3f,%.3f);' % (x + w / 2 - 0.08, h, x + w / 2 + 0.08, h + 0.12) if lid else ''
        b += thermometer(x + w / 2, 0.35, length=h + 1.0, level=level)
    b += r'\node[below] at (%.3f,-0.1) {%s};' % (x + w / 2, lab)
    return b


def fig_cans_lamp(L, d1=2.4, d2=2.4, labs=None, show_d=True):
    """燈泡放在兩罐之間（不一定等距）。"""
    t = {'zh': ('啞黑罐 X', '光亮罐 Y', '燈泡'), 'en': ('dull black can X', 'shiny can Y', 'lamp')}[L]
    labs = labs or (t[0], t[1])
    w, h = 1.3, 1.8
    xl = 0
    xb = xl + w + d1
    xr = xb + d2
    b = PIC + can(xl, w, h, labs[0], True) + can(xr, w, h, labs[1], False)
    b += bulb(xb, 1.25, scale=0.9, rays=True)
    b += r'\draw[line width=0.6pt] (%.3f,0.43) -- (%.3f,0) (%.3f,0.43) -- (%.3f,0);' % (xb - 0.06, xb - 0.06, xb + 0.06, xb + 0.06)
    b += r'\node[above] at (%.3f,1.9) {%s};' % (xb, t[2])
    if show_d:
        def dm(a, c, lab):
            return (r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (%.3f,-0.85) -- (%.3f,-0.85) node[midway,below,inner sep=2pt] {%s};' % (a, c, lab))
        b += dm(xl + w + 0.06, xb, '%s cm' % sf(d1 * 10, 2)) + dm(xb, xr - 0.06, '%s cm' % sf(d2 * 10, 2))
    b += r'\draw[line width=0.8pt] (-0.4,-0.06) -- (%.3f,-0.06);' % (xr + w + 0.4)
    return b + END


def fig_lamp_thermo(L, d=2.2):
    """燈泡在中間；左邊溫度計玻璃泡塗黑，右邊玻璃泡包上光亮鋁箔。"""
    t = {'zh': ('P（玻璃泡塗上啞黑色）', 'Q（玻璃泡包上光亮鋁箔）', '燈泡'), 'en': ('P (bulb painted dull black)', 'Q (bulb wrapped in shiny foil)', 'lamp')}[L]
    b = PIC
    xb = d
    b += thermometer(0, 0.3, length=2.4, level=0.3)
    b += r'\fill (0,0.3) circle (0.19);'
    b += thermometer(2 * d, 0.3, length=2.4, level=0.3)
    b += r'\draw[line width=0.6pt,fill=gray!15] (%.3f,0.3) circle (0.19);' % (2 * d)
    b += bulb(xb, 0.75, scale=0.9, rays=True)
    b += r'\draw[line width=0.6pt] (%.3f,-0.06) -- (%.3f,-0.5) (%.3f,-0.06) -- (%.3f,-0.5);' % (xb - 0.06, xb - 0.06, xb + 0.06, xb + 0.06)
    b += r'\node[above] at (%.3f,1.45) {%s};' % (xb, t[2])
    b += r'\node[below,align=center,text width=2.6cm] at (0,-0.05) {%s};' % t[0]
    b += r'\node[below,align=center,text width=2.6cm] at (%.3f,-0.05) {%s};' % (2 * d, t[1])
    b += r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (0.25,0.3) -- (%.3f,0.3) node[midway,below,inner sep=2pt] {$d$};' % (xb - 0.5)
    b += r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (%.3f,0.3) -- (%.3f,0.3) node[midway,below,inner sep=2pt] {$d$};' % (xb + 0.5, 2 * d - 0.25)
    return b + END


def fig_leslie(L):
    t = {'zh': ('萊斯利立方體', '熱水', '紅外線探測器', '電錶'), 'en': ("Leslie's cube", 'hot water', 'infrared detector', 'meter')}[L]
    b = PIC
    b += r'\fill[gray!12] (0,0) rectangle (2.2,1.8);'
    b += r'\draw[line width=0.9pt] (0,0) rectangle (2.2,2.2);'
    b += r'\draw[line width=0.6pt,fill=white] (0.4,2.2) rectangle (1.0,2.35);'
    b += thermometer(0.7, 0.4, length=2.8, level=0.7)
    b += r'\node at (1.55,0.3) {\footnotesize %s};' % t[1]
    b += r'\node[below] at (1.1,-0.05) {%s};' % t[0]
    b += r'\draw[line width=0.7pt,fill=white] (4.0,0.8) -- (3.6,0.95) -- (3.6,1.25) -- (4.0,1.4) -- cycle;'
    b += r'\draw[line width=0.7pt,fill=white] (4.0,0.8) rectangle (5.0,1.4);'
    b += r'\node[below,align=center] at (4.4,0.75) {%s};' % t[2]
    b += r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (2.2,1.75) -- (3.6,1.75) node[midway,above,inner sep=2pt] {$d$};'
    b += r'\draw[gray] (3.6,1.3) -- (3.6,1.85);'
    b += r'\draw[line width=0.6pt] (5.0,1.25) -- (5.9,1.25) -- (5.9,1.6) (5.0,0.95) -- (6.7,0.95) -- (6.7,1.6);'
    b += r'\draw[line width=0.7pt,fill=white] (6.3,2.0) circle (0.42); \draw[line width=0.6pt,%s] (6.3,1.85) -- (6.55,2.25);' % ARW
    b += r'\draw[line width=0.6pt] (5.9,1.6) -- (6.0,1.72) (6.7,1.6) -- (6.6,1.72);'
    b += r'\node[above] at (6.3,2.42) {%s};' % t[3]
    return b + END


def fig_mugs(L):
    t = {'zh': ('白色光滑杯 W', '黑色粗糙杯 K'), 'en': ('smooth white mug W', 'rough black mug K')}[L]
    b = PIC
    for x, black, lab in ((0, False, t[0]), (3.2, True, t[1])):
        b += r'\fill[gray!12] (%.2f,0) rectangle (%.2f,1.3);' % (x, x + 1.4)
        b += r'\draw[line width=3pt,%s] (%.2f,1.7) -- (%.2f,0) -- (%.2f,0) -- (%.2f,1.7);' % ('black' if black else 'gray!20', x, x, x + 1.4, x + 1.4)
        b += r'\draw[line width=0.4pt] (%.3f,1.7) -- (%.3f,-0.053) -- (%.3f,-0.053) -- (%.3f,1.7);' % (x - 0.053, x - 0.053, x + 1.453, x + 1.453)
        b += r'\draw[line width=2.2pt,%s] (%.2f,1.3) arc[start angle=90,end angle=-90,radius=0.42];' % ('black' if black else 'gray!40', x + 1.45)
        b += thermometer(x + 0.7, 0.3, length=2.6, level=0.65)
        b += r'\node[below] at (%.2f,-0.1) {%s};' % (x + 0.7, lab)
    return b + END


def fig_heater(L):
    """隔熱燒杯內的浸沒式加熱器及溫度計。"""
    t = {'zh': ('加熱器（60 W）', '水', '隔熱物料', '接電源'), 'en': ('heater (60 W)', 'water', 'insulating material', 'to power supply')}[L]
    b = PIC
    b += hatch(-0.22, -0.22, 2.42, 2.0)
    b += r'\fill[white] (0,0) rectangle (2.2,2.1);'
    b += beaker(0, 2.2, 0, 2.2, 1.6)
    b += r'\draw[line width=0.4pt] (-0.22,2.0) -- (-0.22,-0.22) -- (2.42,-0.22) -- (2.42,2.0);'
    b += r'\draw[line width=0.7pt,fill=gray!50] (1.35,0.25) rectangle (1.6,2.6);'
    b += r'\draw[line width=0.6pt] (1.47,2.6) .. controls (1.5,3.1) and (2.4,3.1) .. (3.0,3.0);'
    b += r'\node[right] at (3.0,3.0) {%s};' % t[3]
    b += thermometer(0.6, 0.35, length=2.8, level=0.5)
    b += r'\draw[%s] (3.2,2.2) node[right,inner sep=1pt] {%s} -- (1.62,1.9);' % (ARW, t[0])
    b += r'\node at (1.9,0.3) {\footnotesize %s};' % t[1]
    b += r'\draw[%s] (3.2,0.4) node[right,inner sep=1pt] {%s} -- (2.36,0.5);' % (ARW, t[2])
    return b + END


def figs(fn, *a, **k):
    return {'fig_zh': fn('zh', *a, **k), 'fig_en': fn('en', *a, **k)}


def tfigs(rz, re_, **kw):
    return {'fig_zh': table(rz, **kw), 'fig_en': table(re_, **kw)}


# ---------------- 題目 helper ----------------
CHECK = []


def mc(diff, zh, en, correct, wrong, letter, why_zh, why_en, topic=None, **kw):
    pos = 'ABCD'.index(letter)
    opts = list(wrong)
    opts.insert(pos, correct)
    assert len(opts) == 4
    d = {'kind': 'MC', 'diff': diff, 'topic': topic or T, 'zh': zh, 'en': en, 'answer': letter,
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


def stm(diff, zh, en, s_zh, s_en, cor, wrong, letter, why_zh, why_en, **kw):
    """判斷題：題幹後列出 (1)(2)(3)。cor、wrong 用 '12' 等代號。"""
    zh = zh + r'\par ' + r'\par '.join('(%d) %s' % (i + 1, s) for i, s in enumerate(s_zh))
    en = en + r'\par ' + r'\par '.join('(%d) %s' % (i + 1, s) for i, s in enumerate(s_en))
    return mc(diff, zh, en, ST[cor], [ST[w] for w in wrong], letter, why_zh, why_en, **kw)


def sq(diff, zh, en, parts, topic=None, **kw):
    d = {'kind': 'SQ', 'diff': diff, 'topic': topic or T, 'zh': zh, 'en': en, 'parts': parts}
    d.update(kw)
    return d


def P(marks, lines, zh, en, ms_zh, ms_en, mark, **kw):
    d = {'marks': marks, 'lines': lines, 'zh': zh, 'en': en, 'ms_zh': ms_zh, 'ms_en': ms_en, 'mark': mark}
    d.update(kw)
    return d


def s(diff, marks, lines, zh, en, ans_zh, ans_en, topic=None, **kw):
    d = {'kind': 'S', 'diff': diff, 'topic': topic or T, 'marks': marks, 'lines': lines, 'zh': zh, 'en': en,
         'ans_zh': ans_zh, 'ans_en': ans_en}
    d.update(kw)
    return d


Q = []

# =====================================================================
# 傳導（cond）MC × 17
# =====================================================================
T = 'cond'

Q.append(mc(1,
    r'一名學生想研究銅棒的粗幼對傳導快慢的影響。他把三枝長度相同、粗幼不同的銅棒的一端放進同一槽沸水中，並記錄距水槽 10 cm 處的蠟熔化所需的時間。這實驗的自變量是甚麼？',
    r'A student wants to find out how the thickness of a copper rod affects the rate of conduction. He puts one end of each of three copper rods of the same length but different thicknesses into the same tank of boiling water, and records the time taken for the wax 10 cm from the tank to melt. What is the independent variable in this experiment?',
    ('銅棒的粗幼（截面積）', 'the thickness (cross-sectional area) of the copper rods'),
    [('棒的物料', 'the material of the rods'),
     ('蠟熔化所需的時間', 'the time taken for the wax to melt'),
     ('沸水的溫度', 'the temperature of the boiling water')], 'A',
    r'自變量是實驗者刻意改變的量，即銅棒的粗幼。物料（都是銅）和沸水的溫度是控制變量；蠟熔化所需的時間是要量度的應變量。',
    r'The independent variable is the quantity deliberately changed by the experimenter, i.e. the thickness of the copper rods. The material (all copper) and the temperature of the boiling water are control variables; the time for the wax to melt is the dependent variable being measured.'))

Q.append(mc(1,
    r'冬天早上，浴室的瓷磚地板和地氈在同一房間內放了一整晚。赤腳踏在瓷磚上覺得比踏在地氈上冷。以下哪一項是最佳的解釋？',
    r'On a winter morning, the tiled floor and a mat in a bathroom have been in the same room all night. Standing barefoot on the tiles feels colder than standing on the mat. Which of the following is the best explanation?',
    ('瓷磚是較好的導體，能較快地把能量由腳傳走', 'The tiles are a better conductor, so they conduct energy away from the feet faster'),
    [('瓷磚的溫度比地氈低', 'The tiles are at a lower temperature than the mat'),
     ('地氈把冷氣反射回空氣中', 'The mat reflects coldness back into the air'),
     ('兩者感覺一樣冷，因為兩者的溫度相同', 'Both feel equally cold because they are at the same temperature')], 'B',
    r'瓷磚和地氈放在同一房間很久，溫度相同（室溫）。瓷磚導熱較好，腳下的瓷磚受熱後，能量很快傳到四周，令腳每秒失去較多能量，所以覺得較冷；地氈是不良導體（又困住空氣），能量傳走得很慢。A 誤以為兩者溫度不同；C 「冷」不是一種可反射的能量；D 忽略了導熱能力的分別。',
    r'The tiles and the mat have been in the same room for a long time, so they are at the same (room) temperature. The tiles conduct better: energy from the feet is quickly conducted away into the rest of the floor, so the feet lose more energy per second and feel colder. The mat is a poor conductor (and traps air), so energy is carried away only slowly. A wrongly assumes the temperatures differ; C "coldness" is not a form of energy that can be reflected; D ignores the difference in conductivity.'))

Q.append(stm(2,
    r'一名學生用圖釘及蠟比較銅棒和鐵棒的導熱能力。他發現鐵棒上的圖釘比銅棒上的圖釘先跌下，與預期相反。以下哪些可能是原因？',
    r'A student compares the conduction of a copper rod and an iron rod using drawing pins and wax. He finds that the pins on the iron rod fall before those on the copper rod, which is opposite to what he expected. Which of the following could be the reason(s)?',
    ['銅棒浸在熱水中的長度比鐵棒的短。', '銅棒上用來黏圖釘的蠟比鐵棒上的多。', '鐵棒比銅棒長，所以它伸出熱水的部分較長。'],
    ['A shorter length of the copper rod was put in the hot water than the iron rod.', 'More wax was used to fix the pins on the copper rod than on the iron rod.', 'The iron rod is longer than the copper rod, so a longer part of it sticks out of the water.'],
    '12', ['1', '2', '123'], 'C',
    r'(1) 銅棒受熱的部分較少，每秒傳入的能量較少；(2) 較多的蠟要較多能量才熔化，兩者都令銅棒上的圖釘較遲跌下。(3) 圖釘與熱水的距離相同，棒伸出的總長度不影響這些位置的圖釘何時跌下（若有影響，也只令鐵棒的圖釘更遲）。',
    r'(1) Less of the copper rod is heated, so less energy enters it per second; (2) more wax needs more energy to melt. Both make the pins on the copper fall later. (3) The pins are at the same distances from the water, so the total length of the rod does not make the pins at these positions fall earlier (if anything, the iron pins would fall later).'))

Q.append(mc(2,
    r'在比較不同物料導熱能力的實驗中，把所有棒的一端浸在同一槽熱水中，而不是用三個本生燈分別加熱每枝棒。這主要是為了',
    r'In an experiment comparing the conduction of different materials, one end of every rod is put in the same tank of hot water instead of heating each rod with its own Bunsen burner. This is mainly to',
    ('令所有棒受熱一端的溫度相同', 'make the heated ends of all the rods reach the same temperature'),
    [('令棒較快變熱，縮短實驗時間', 'make the rods heat up faster so that the experiment takes less time'),
     ('防止熱以輻射方式傳到圖釘', 'prevent heat from reaching the pins by radiation'),
     ('令蠟較快熔化', 'make the wax melt faster')], 'D',
    r'三個火焰的大小及位置很難完全相同；同一槽熱水可確保每枝棒受熱的一端溫度相同，這是需要控制的變量。熱水比火焰冷，實驗反而較慢；熱水仍會發出輻射。',
    r'Three flames can hardly be made exactly the same in size and position. A single tank of hot water makes sure the heated end of every rod is at the same temperature, which is a control variable. Hot water is cooler than a flame, so the experiment is in fact slower; the hot water still emits radiation.'))

Q.append(mc(2,
    r'一個盛滿水的紙杯放在火焰上加熱，杯內的水最後沸騰，但紙杯盛着水的部分沒有燒着。下列哪一項是最佳的解釋？',
    r'A paper cup full of water is heated over a flame. The water finally boils, but the part of the cup containing water does not burn. Which of the following is the best explanation?',
    ('紙很薄，紙吸收的能量很快傳到水中，紙的溫度不會高於水溫太多，保持在燃點以下', 'The paper is thin, so the energy it absorbs is quickly passed to the water; the paper stays not much hotter than the water, below the temperature at which it burns'),
    [('水把火焰的輻射反射回去，紙吸收不到能量', 'The water reflects the radiation from the flame, so the paper absorbs no energy'),
     ('紙是良導體，把能量傳到杯的上方', 'Paper is a good conductor and conducts the energy to the top of the cup'),
     ('沸水的溫度比火焰高，能量由水傳到紙', 'Boiling water is hotter than the flame, so energy flows from the water to the paper')], 'A',
    r'紙杯壁很薄，紙吸收火焰的能量後，很快把能量傳給水（水再以對流把能量帶開）。水沸騰時溫度只有約 100 °C，所以紙的溫度保持在燃點以下。若杯是空的，紙的能量積聚，便會燒着。B 錯在紙確實吸收了火焰的能量；C 紙是不良導體；D 不可能，火焰比沸水熱得多。',
    r'The wall of the cup is thin, so the energy the paper absorbs from the flame is quickly passed to the water (and carried away by convection in the water). Boiling water stays at about 100 °C, so the paper stays below the temperature at which it burns. An empty cup would burn because energy would build up in the paper. B is wrong because the paper does absorb energy from the flame; C paper is a poor conductor; D is impossible, as the flame is much hotter than boiling water.'))

Q.append(stm(2,
    r'以下哪些關於傳導的敍述是正確的？',
    r'Which of the following statements about conduction are correct?',
    ['金屬是良導體，主要是因為金屬內的自由電子可以迅速地把能量傳到較冷的部分。', '在非金屬固體中，能量主要靠相鄰粒子的振動逐個傳遞。', '氣體是不良導體，因為氣體粒子之間的距離很大，碰撞較少。'],
    ['Metals are good conductors mainly because their free electrons can quickly carry energy to the colder parts.', 'In non-metallic solids, energy is passed on mainly by the vibration of neighbouring particles, one to the next.', 'Gases are poor conductors because the particles of a gas are far apart and collide less often.'],
    '123', ['12', '13', '23'], 'B',
    r'三句都正確。(1) 自由電子移動快，能把能量帶到遠處；(2) 非金屬沒有自由電子，只靠粒子振動傳遞，所以較慢；(3) 氣體粒子相距遠，能量很難由一粒子傳到另一粒子。',
    r'All three are correct. (1) Free electrons move fast and carry energy a long way; (2) non-metals have no free electrons and rely on particle vibrations only, which is slower; (3) gas particles are far apart, so energy is hard to pass from one to the next.'))

Q.append(mc(2,
    r'在寒冷的天氣，穿幾件薄衣服通常比只穿一件同樣總厚度的厚衣服更保暖。下列哪一項是最佳的解釋？',
    r'In cold weather, wearing several thin layers of clothing usually keeps a person warmer than one thick garment of the same total thickness. Which of the following is the best explanation?',
    ('衣服之間困住了空氣，而空氣是不良導體，減少經傳導散失的熱', 'Air is trapped between the layers, and air is a poor conductor, so less heat is lost by conduction'),
    [('多層薄衣把較多紅外輻射反射回身體', 'Several thin layers reflect more infrared radiation back to the body'),
     ('多層薄衣的溫度比一件厚衣高', 'Several thin layers are at a higher temperature than one thick garment'),
     ('空氣可在薄衣之間流動，以對流把熱帶回身體', 'Air can flow between the thin layers and carry heat back to the body by convection')], 'C',
    r'每層衣服之間困住一層空氣，空氣是不良導體，而且被困住不能流動，所以傳導及對流都減少。A 衣服不是光亮的反射面；B 衣服本身不會產生能量，溫度不是原因；D 若空氣能流動，對流反而會把熱帶離身體。',
    r'A layer of air is trapped between each pair of garments. Air is a poor conductor and, being trapped, cannot flow, so both conduction and convection are reduced. A clothes are not shiny reflecting surfaces; B the clothes produce no energy, so their temperature is not the reason; D if the air could flow, convection would carry heat away from the body instead.'))

wax = [('X', 9.6), ('Y', 4.2), ('Z', 1.1)]
Q.append(mc(1,
    r'三枝大小相同的棒 X、Y 和 Z 塗上一層相同厚度的蠟，一端同時放進同一槽沸水中。4 分鐘後，量度每枝棒上蠟熔化了的長度，結果如下：\par X：%s cm；Y：%s cm；Z：%s cm\par 哪一項按導熱能力由最好至最差排列？' % tuple(sf(v, 2) for _, v in wax),
    r'Three rods X, Y and Z of the same size are coated with the same thickness of wax, and one end of each is put into the same tank of boiling water at the same time. After 4 minutes, the length of wax melted on each rod is measured:\par X: %s cm; Y: %s cm; Z: %s cm\par Which of the following lists them from the best conductor to the poorest?' % tuple(sf(v, 2) for _, v in wax),
    'X, Y, Z', ['Z, Y, X', 'Y, X, Z', 'X, Z, Y'], 'A',
    r'導熱能力越好，同一時間內能量沿棒傳得越遠，蠟熔化的長度越長，所以 X 最好、Z 最差。B 把熔化長度誤當作「阻礙」傳熱。',
    r'The better the conductor, the further energy travels along the rod in the same time and the longer the melted length, so X is best and Z is poorest. B wrongly treats the melted length as a measure of resistance to heat flow.'))

Q.append(mc(3,
    r'一名學生想比較物料 M 和 N 的導熱能力。他把一枝 M 棒（長 20 cm）和一枝 N 棒（長 30 cm）的一端同時放進沸水中，並在每枝棒的另一端裝上溫度感應器。M 棒的另一端先升至 40 °C，所以他得出結論：「M 的導熱能力比 N 好」。對這結論的最佳評論是',
    r'A student wants to compare how well materials M and N conduct heat. He puts one end of an M rod (20 cm long) and one end of an N rod (30 cm long) into boiling water at the same time, with a temperature sensor at the other end of each rod. The far end of the M rod reaches 40 °C first, so he concludes: "M conducts better than N." The best comment on this conclusion is',
    ('結論不可靠，因為 M 棒較短，能量傳到另一端的距離較短', 'the conclusion is not reliable because the M rod is shorter, so energy has a shorter distance to travel to the far end'),
    [('結論正確，因為 M 棒的另一端先升溫', 'the conclusion is correct because the far end of the M rod warms up first'),
     ('結論不可靠，因為兩枝棒應放進溫度不同的水中', 'the conclusion is not reliable because the rods should be put into water at different temperatures'),
     ('結論正確，因為較長的棒向四周散失較多熱，這已計算在內', 'the conclusion is correct because the longer rod loses more heat to the surroundings, and this has been allowed for')], 'D',
    r'棒的長度沒有保持相同，不是公平測試：即使 M 和 N 導熱能力相同，較短的 M 棒另一端也會先升溫。應量度距熱水相同距離的位置，或用相同長度的棒。A 忽略了棒長這個沒有控制的變量；B 會令測試更不公平；C 的散熱正是令結果不公平的原因之一，並非「已計算在內」。',
    r'The length was not kept the same, so it is not a fair test: even if M and N conducted equally well, the far end of the shorter M rod would warm up first. The temperature should be measured at the same distance from the water, or rods of the same length should be used. A ignores the uncontrolled variable (rod length); B would make the test even less fair; the heat loss in C is one more reason the result is unfair, not something "allowed for".'))

Q.append(mc(2,
    r'兩個大小及厚度相同的煲，一個用銅造，一個用不銹鋼造，各盛 1 L 相同溫度的水，放在相同的火焰上加熱。銅煲內的水較快沸騰。下列哪一項是最佳的解釋？',
    r'Two pans of the same size and thickness, one made of copper and one of stainless steel, each contain 1 L of water at the same temperature and are heated on identical flames. The water in the copper pan boils sooner. Which of the following is the best explanation?',
    ('銅的導熱能力較好，每秒經煲底傳到水的能量較多', 'Copper conducts heat better, so more energy passes through the base into the water per second'),
    [('銅的溫度比火焰高', 'Copper becomes hotter than the flame'),
     ('不銹鋼煲內的水以對流散失較多能量', 'The water in the steel pan loses more energy by convection'),
     ('銅煲吸收火焰輻射的能力較差', 'The copper pan is a poorer absorber of radiation from the flame')], 'B',
    r'其他條件相同，只有物料不同。銅是較佳的導體，同一溫度差下每秒經煲底傳到水的能量較多，水較快沸騰。A 不可能；C 兩煲內的水對流情況相同；D 若成立反而令銅煲較慢。',
    r'All other conditions are the same; only the material differs. Copper is the better conductor, so for the same temperature difference more energy passes through the base per second and the water boils sooner. A is impossible; C convection in the water is the same in both pans; D, if true, would make the copper pan slower.'))

Q.append(stm(1,
    r'一名學生想比較發泡膠、羊毛和棉布的隔熱能力。他用三個相同的燒杯，每個以一種物料包裹，倒入熱水後記錄 10 分鐘內水溫的下降。以下哪些變量應保持相同？',
    r'A student wants to compare how well expanded polystyrene, wool and cotton cloth insulate. He uses three identical beakers, wraps each with one material, pours in hot water and records the fall in water temperature in 10 minutes. Which of the following variables should be kept the same?',
    ['每種物料的厚度', '水的初始溫度', '水的體積'],
    ['the thickness of each material', 'the initial temperature of the water', 'the volume of water'],
    '123', ['12', '23', '3'], 'C',
    r'三者都會影響水溫下降的多少，所以全部要保持相同；只有物料的種類是要改變的。',
    r'All three affect how much the water temperature falls, so all must be kept the same; only the type of material is changed.',
    **figs(fig_wrapped, ['A', 'B', 'C'])))

Q.append(mc(2,
    r'一名學生比較兩種物料的隔熱能力。燒杯 P 以厚羊毛包裹，燒杯 Q 以薄毛氈包裹，兩杯盛有相同體積、相同溫度的熱水。20 分鐘後，Q 內的水溫下降較少。後來他發現 Q 有蓋，P 沒有蓋。下列哪一項是最恰當的結論？',
    r'A student compares two insulating materials. Beaker P is wrapped with thick wool and beaker Q with thin felt; both contain the same volume of hot water at the same temperature. After 20 minutes, the water in Q has cooled less. Later he finds that Q had a lid but P did not. Which is the most appropriate conclusion?',
    ('不能作出結論，因為有蓋與否及物料厚度都沒有保持相同', 'No conclusion can be drawn, because neither the lid nor the thickness of the material was kept the same'),
    [('毛氈是較好的隔熱物料，因為 Q 的水冷卻得較少', 'Felt is the better insulator because the water in Q cooled less'),
     ('羊毛是較好的隔熱物料，因為它較厚', 'Wool is the better insulator because it is thicker'),
     ('蓋子只會減少傳導，所以對結果沒有影響', 'A lid only reduces conduction, so it has no effect on the result')], 'A',
    r'蓋子減少水面以對流及蒸發散失的熱，而物料厚度亦不同，兩個額外的變量都會影響結果，所以不能判斷哪種物料較好。B、C 都忽略了不公平的地方；D 錯在蓋子主要減少對流及蒸發。',
    r'The lid reduces heat loss from the water surface by convection and evaporation, and the thicknesses also differ. These extra variables both affect the result, so we cannot tell which material is better. B and C ignore what is unfair; D is wrong because the lid mainly reduces convection and evaporation.'))

Q.append(stm(3,
    r'玻璃纖維（很多幼細的玻璃絲，中間困住空氣）常用作屋頂的隔熱物料，比同樣厚度的實心玻璃更能減少熱傳遞。以下哪些是正確的解釋？',
    r'Glass fibre (many fine strands of glass with air trapped between them) is often used to insulate roofs. It reduces heat transfer more than solid glass of the same thickness. Which of the following are correct explanations?',
    ['玻璃纖維內大部分是空氣，而空氣是不良導體。', '空氣被困在纖維之間不能流動，所以對流也減少了。', '幼細的玻璃絲把大部分紅外線反射回去。'],
    ['Glass fibre consists mostly of air, which is a poor conductor.', 'The air is trapped between the fibres and cannot flow, so convection is reduced as well.', 'The fine glass strands reflect most of the infrared radiation back.'],
    '12', ['1', '13', '123'], 'B',
    r'(1)(2) 正確：困住的空氣導熱很差，又不能形成對流。(3) 錯：玻璃絲不是光亮的反射面，隔熱主要靠困住空氣。實心玻璃的導熱能力比空氣好得多，所以較差。',
    r'(1) and (2) are correct: trapped air conducts very poorly and cannot form convection currents. (3) is wrong: the glass strands are not shiny reflecting surfaces; the insulation is due mainly to trapped air. Solid glass conducts much better than air, so it is a poorer insulator.'))

Q.append(mc(3,
    r'兩枝相同的銅棒 X 和 Y，一端浸在沸水中，另一端浸在冰水中。X 的側面包上厚厚的隔熱物料，Y 沒有包上。經過一段長時間後，比較每秒經棒傳到冰水的能量，以下哪一項正確？',
    r'Two identical copper rods X and Y each have one end in boiling water and the other end in ice water. The sides of X are covered with thick insulating material; Y is uncovered. After a long time, how does the energy reaching the ice water per second compare?',
    ('X 較多，因為 X 側面散失到空氣的能量較少', 'More for X, because X loses less energy from its sides to the air'),
    [('Y 較多，因為 Y 的側面可吸收空氣的能量', 'More for Y, because the sides of Y can absorb energy from the air'),
     ('兩者相同，因為兩端的溫度相同', 'The same, because the end temperatures are the same'),
     ('X 較少，因為隔熱物料阻礙能量沿棒傳遞', 'Less for X, because the insulating material blocks energy flowing along the rod')], 'C',
    r'能量沿棒由熱端傳向冷端。棒的大部分溫度高於室溫，沒有包上的 Y 沿途經側面向空氣散失能量，到達冰水的能量較少。隔熱物料包在側面，不會阻礙沿棒的傳導，只減少側面散熱，所以 X 較多。A 錯在 Y 大部分比空氣熱，經側面只會散失而不會吸收能量；B 忽略了側面散熱；D 誤解隔熱物料的作用。',
    r'Energy flows along the rod from the hot end to the cold end. Most of the rod is above room temperature, so the uncovered rod Y loses energy through its sides along the way and less reaches the ice water. The insulation on the sides of X does not block conduction along the rod; it only cuts the loss from the sides, so X delivers more. A is wrong because most of Y is hotter than the air, so its sides lose energy rather than gain it; B ignores the side loss; D misunderstands what the insulation does.'))

Q.append(mc(1,
    r'以下哪一項觀察最能顯示金屬是比木更好的熱導體？',
    r'Which of the following observations best shows that metal is a better conductor of heat than wood?',
    ('把金屬匙羹和木匙羹放進同一碗熱湯中，一會兒後金屬匙羹的柄端較熱', 'A metal spoon and a wooden spoon are put in the same bowl of hot soup; after a while the handle of the metal spoon is hotter'),
    [('金屬在陽光下會發亮', 'Metal shines in sunlight'),
     ('木在火焰中會燃燒，金屬不會', 'Wood burns in a flame but metal does not'),
     ('金屬比木重', 'Metal is heavier than wood')], 'D',
    r'兩支匙羹在相同條件下受熱，金屬匙羹的柄端較熱，表示能量經金屬傳得較快。其他選項與導熱能力無關。',
    r'The two spoons are heated under the same conditions; the metal handle becomes hotter, showing that energy travels faster through metal. The other options have nothing to do with conduction.'))

Q.append(mc(2,
    r'一名學生把一支鋼匙和一支鋁匙放進同一杯熱水中，一分鐘後用手觸摸兩支匙的柄端，判斷哪一種金屬導熱較好。以下哪一項改進最能令結果更可靠？',
    r'A student puts a steel spoon and an aluminium spoon in the same cup of hot water. After one minute she touches the end of each handle to decide which metal conducts better. Which of the following improvements would make the result most reliable?',
    ('在每支匙柄上距水面相同距離處裝上溫度感應器，記錄溫度隨時間的變化', 'Attach a temperature sensor to each handle at the same distance from the water surface and record the temperature over time'),
    [('改用更熱的水', 'Use hotter water'),
     ('觸摸兩支匙的時間加長至五秒', 'Touch each spoon for five seconds instead'),
     ('改為觸摸匙羹浸在水中的部分', 'Touch the parts of the spoons that are in the water instead')], 'B',
    r'手的感覺受手的溫度及物料導熱快慢影響，不能可靠地量度溫度；用溫度感應器在相同距離處量度，可得到客觀數據。A、C 仍靠手感；D 浸在水中的部分溫度都接近水溫，不能比較。',
    r'What the hand feels depends on the hand’s own temperature and on how fast the material conducts, so it is not a reliable measure of temperature. Sensors at the same distance give objective data. A and C still rely on touch; in D both submerged parts are close to the water temperature, so they cannot be compared.'))

pin_cu = [20, 45, 80, 130]
pin_al = [30, 70, 125, 200]
Q.append(stm(3,
    r'一名學生把大小相同的銅棒及鋁棒一端放進同一槽沸水中，記錄棒底距水槽 2 cm、4 cm、6 cm 及 8 cm 處的圖釘跌下的時間，結果如下表。以下哪些敍述正確？',
    r'A student puts one end of a copper rod and an aluminium rod of the same size into the same tank of boiling water, and records the times at which pins 2 cm, 4 cm, 6 cm and 8 cm from the tank fall. The results are shown in the table. Which of the following statements are correct?',
    ['銅的導熱能力比鋁的好。', '相鄰兩枚圖釘跌下的時間相隔越來越長，原因之一是棒沿途經側面向四周散失能量。', '若兩枝棒的側面都包上隔熱物料，每枚圖釘跌下的時間會較短。'],
    ['Copper is a better conductor than aluminium.', 'The time between the falls of neighbouring pins gets longer and longer, partly because the rod loses energy through its sides along the way.', 'If the sides of both rods were covered with insulating material, each pin would fall sooner.'],
    '123', ['12', '13', '2'], 'D',
    r'(1) 每個位置銅棒的圖釘都先跌下。(2) 能量沿途散失，離熱水越遠的位置溫度升得越慢，所以時間間隔增大（%d、%d、%d s）。(3) 包上隔熱物料減少側面散熱，更多能量沿棒傳遞，蠟較快熔化。三句都正確。' % tuple(pin_cu[i + 1] - pin_cu[i] for i in range(3)),
    r'(1) At every position the copper pin falls first. (2) Energy is lost along the way, so points further from the water warm up more slowly and the intervals increase (%d, %d, %d s). (3) Insulating the sides cuts the side loss, so more energy flows along the rod and the wax melts sooner. All three are correct.' % tuple(pin_cu[i + 1] - pin_cu[i] for i in range(3)),
    **tfigs([['距離 / cm', '2', '4', '6', '8'], ['銅：時間 / s'] + ['%d' % v for v in pin_cu], ['鋁：時間 / s'] + ['%d' % v for v in pin_al]],
            [['distance / cm', '2', '4', '6', '8'], ['copper: time / s'] + ['%d' % v for v in pin_cu], ['aluminium: time / s'] + ['%d' % v for v in pin_al]],
            hw=3.2, cw=1.2)))

# =====================================================================
# 傳導（cond）SQ × 10
# =====================================================================
T = 'cond'

Q.append(sq(1,
    r'一名學生用圖示的裝置比較銅、鐵和玻璃的導熱能力。三枝棒穿過水槽側壁，一端浸在熱水中。每枝棒底距水槽 3 cm、6 cm、9 cm 及 12 cm 處以蠟黏住一枚圖釘。',
    r'A student uses the set-up shown to compare how well copper, iron and glass conduct heat. The three rods pass through the side of a tank so that one end of each is in hot water. A drawing pin is fixed with wax under each rod at 3 cm, 6 cm, 9 cm and 12 cm from the tank.',
    [P(1, 1, r'預測哪一枝棒上距水槽 12 cm 的圖釘最先跌下。', r'Predict on which rod the pin 12 cm from the tank falls first.',
       r'銅棒 \quad 1', r'The copper rod \quad 1', '1'),
     P(2, 2, r'寫出兩個在這實驗中必須保持相同的變量。', r'State two variables that must be kept the same in this experiment.',
       r'任何兩項：棒的粗幼（截面積）；棒浸在水中的長度；圖釘的位置；每枚圖釘用的蠟的份量 \quad 1+1',
       r'Any two: thickness (cross-sectional area) of the rods; length of each rod in the water; positions of the pins; amount of wax for each pin \quad 1+1', '1+1'),
     P(1, 2, r'10 分鐘後，玻璃棒上所有圖釘都沒有跌下。這是否表示沒有能量沿玻璃棒傳遞？解釋你的答案。', r'After 10 minutes, none of the pins on the glass rod has fallen. Does this mean that no energy travels along the glass rod? Explain your answer.',
       r'否；有能量沿玻璃棒傳遞，只是傳得很慢，蠟的溫度未升至熔點 \quad 1',
       r'No; energy does travel along the glass, but so slowly that the wax has not reached its melting point \quad 1', '1')],
    **figs(fig_trough)))

melt = [[8.4, 8.1, 8.6], [5.2, 3.1, 5.0], [2.3, 2.1, 2.2]]
avgY = (melt[1][0] + melt[1][2]) / 2
Q.append(sq(2,
    r'一名學生把三枝大小相同、塗上相同厚度的蠟的棒 X、Y 和 Z 的一端放進沸水中，記錄 3 分鐘內蠟熔化的長度。每枝棒重複做三次，結果如下表。',
    r'A student puts one end of each of three rods X, Y and Z (same size, coated with the same thickness of wax) into boiling water and records the length of wax melted in 3 minutes. Each rod is tested three times. The results are shown in the table.',
    [P(1, 1, r'指出表中哪一個讀數是異常的。', r'Identify the anomalous reading in the table.',
       r'Y 的第 2 次讀數 %s cm \quad 1' % sf(melt[1][1], 2), r'Trial 2 of Y, %s cm \quad 1' % sf(melt[1][1], 2), '1'),
     P(2, 2, r'略去異常讀數，計算 Y 的熔化長度的平均值。', r'Ignoring the anomalous reading, calculate the mean melted length for Y.',
       r'平均值 $=\dfrac{%s+%s}{2}$ \quad 1M\\$=%s$ cm \quad 1A' % (sf(melt[1][0], 2), sf(melt[1][2], 2), sf(avgY, 2)),
       r'Mean $=\dfrac{%s+%s}{2}$ \quad 1M\\$=%s$ cm \quad 1A' % (sf(melt[1][0], 2), sf(melt[1][2], 2), sf(avgY, 2)), '1M+1A'),
     P(1, 2, r'提出一個可能令該讀數異常的原因。', r'Suggest one possible reason for the anomalous reading.',
       r'任何一項：該次棒浸入沸水較遲／較淺；計時有誤；水已冷卻，不再沸騰；蠟塗得較厚 \quad 1',
       r'Any one: the rod was put in later or less deeply that time; timing error; the water had cooled and was no longer boiling; the wax was thicker \quad 1', '1'),
     P(1, 1, r'寫出三枝棒中哪一枝的物料導熱能力最差。', r'State which rod is made of the poorest conductor.',
       r'Z \quad 1', r'Z \quad 1', '1')],
    **tfigs([['棒', '第 1 次 / cm', '第 2 次 / cm', '第 3 次 / cm']] + [[n] + [sf(v, 2) for v in r] for n, r in zip('XYZ', melt)],
            [['rod', 'trial 1 / cm', 'trial 2 / cm', 'trial 3 / cm']] + [[n] + [sf(v, 2) for v in r] for n, r in zip('XYZ', melt)],
            hw=1.4, cw=2.2)))

Q.append(sq(2,
    r'一塊鋁塊和一塊膠塊大小相同，放在同一房間內很久。把兩粒相同的冰塊同時分別放在兩塊上面，如圖所示。',
    r'An aluminium block and a plastic block of the same size have been in the same room for a long time. Two identical ice cubes are placed on them at the same time, as shown.',
    [P(1, 1, r'預測哪一粒冰塊先完全熔化。', r'Predict which ice cube melts completely first.',
       r'鋁塊上的冰塊 \quad 1', r'The one on the aluminium block \quad 1', '1'),
     P(2, 3, r'解釋你在 (a) 的預測。', r'Explain your prediction in (a).',
       r'兩塊物體溫度相同，但鋁是良導體 \quad 1\\冰塊下的鋁變冷後，能量很快由鋁塊其他部分傳導到冰塊，所以冰塊每秒得到的能量較多 \quad 1',
       r'The blocks are at the same temperature, but aluminium is a good conductor \quad 1\\As the metal under the ice cools, energy is quickly conducted to the ice from the rest of the block, so the ice receives more energy per second \quad 1', '1+1'),
     P(2, 2, r'一名同學說：「這實驗顯示鋁塊比膠塊冷。」他用手觸摸兩塊物體，覺得鋁塊較冷。寫出一個方法驗證他的說法，並寫出你預期的結果。', r'A classmate says, "This experiment shows that the aluminium block is colder than the plastic block." He touches the blocks and the aluminium feels colder. Describe a way to test his claim and state the result you expect.',
       r'在冰塊放上之前，用溫度計／溫度感應器分別量度兩塊物體的溫度 \quad 1\\兩者讀數相同（都等於室溫），所以他的說法錯誤 \quad 1',
       r'Before the ice is added, measure the temperature of each block with a thermometer or temperature sensor \quad 1\\Both readings are the same (room temperature), so his claim is wrong \quad 1', '1+1')],
    **figs(fig_ice_blocks)))

Q.append(sq(2,
    r'一名學生把一小塊冰以鐵絲網壓在一支盛滿水的試管底部，然後用火焰加熱試管近頂部的位置，如圖所示。',
    r'A student holds a small piece of ice at the bottom of a test tube full of water using wire gauze, and heats the tube near the top, as shown.',
    [P(1, 1, r'頂部的水開始沸騰時，冰塊有甚麼變化？', r'What happens to the ice when the water at the top begins to boil?',
       r'冰塊仍未熔化（只熔化了很少） \quad 1', r'The ice has not melted (or has melted only a little) \quad 1', '1'),
     P(1, 2, r'這實驗顯示水有甚麼性質？', r'What property of water does this experiment show?',
       r'水是不良導體 \quad 1', r'Water is a poor conductor of heat \quad 1', '1'),
     P(2, 3, r'解釋為何要加熱試管的頂部而不是底部。', r'Explain why the top of the tube, rather than the bottom, is heated.',
       r'受熱的水膨脹，密度變小，留在頂部 \quad 1\\不會形成對流把能量帶到冰塊，能量只能經水傳導下去 \quad 1',
       r'The heated water expands, becomes less dense and stays at the top \quad 1\\No convection current carries energy down to the ice, so energy can reach it only by conduction through the water \quad 1', '1+1'),
     P(1, 2, r'為何要用鐵絲網壓住冰塊？', r'Why is the ice held down by wire gauze?',
       r'冰的密度比水小，會浮到頂部（受熱的地方） \quad 1', r'Ice is less dense than water and would otherwise float up to the heated part \quad 1', '1')],
    **figs(fig_testtube)))

mats = [('棉花', 'cotton wool', 14.5), ('毛氈', 'felt', 11.0), ('報紙', 'newspaper', 18.5), ('沒有包裹', 'no wrapping', 26.0)]
Q.append(sq(2,
    r'一名學生用四個相同的燒杯比較三種物料的隔熱能力。燒杯 A、B、C 分別以棉花、毛氈及報紙包裹，燒杯 D 沒有包裹。每杯倒入 150 cm$^3$ 的 80 °C 熱水，20 分鐘後記錄水溫的下降，結果如下表。',
    r'A student uses four identical beakers to compare three insulating materials. Beakers A, B and C are wrapped with cotton wool, felt and newspaper respectively; beaker D is not wrapped. 150 cm$^3$ of hot water at 80 °C is poured into each, and the fall in temperature after 20 minutes is recorded. The results are shown in the table.',
    [P(1, 1, r'根據結果，哪一種物料的隔熱能力最好？', r'According to the results, which material is the best insulator?',
       r'毛氈 \quad 1', r'Felt \quad 1', '1'),
     P(1, 2, r'燒杯 D 在這實驗中有甚麼作用？', r'What is the purpose of beaker D in this experiment?',
       r'作對照：顯示沒有包裹時水溫的下降，以比較每種物料減少了多少散熱 \quad 1',
       r'As a control: it shows the fall in temperature with no wrapping, so that the reduction by each material can be judged \quad 1', '1'),
     P(2, 3, r'後來發現學生用了厚厚的一層毛氈，但棉花和報紙都只有很薄的一層。解釋為何 (a) 的結論不可靠，並提出改善方法。', r'It is later found that the student used a thick layer of felt but only thin layers of cotton wool and newspaper. Explain why the conclusion in (a) is not reliable and suggest an improvement.',
       r'物料的厚度也會影響散熱，不是公平測試（不能確定是物料還是厚度的影響） \quad 1\\三種物料用相同的厚度（重複實驗取平均值） \quad 1',
       r'The thickness also affects heat loss, so it is not a fair test (we cannot tell whether the material or the thickness caused the result) \quad 1\\Use the same thickness of each material (and repeat to take averages) \quad 1', '1+1')],
    **tfigs([['燒杯', '物料', '水溫下降 / °C']] + [[l, a, sf(v, 3)] for l, (a, b_, v) in zip('ABCD', mats)],
            [['beaker', 'material', 'fall in temperature / °C']] + [[l, b_, sf(v, 3)] for l, (a, b_, v) in zip('ABCD', mats)],
            widths=[1.6, 3.0, 3.8])))

Q.append(sq(1,
    r'圖示一個放在火焰上的煲。煲底用銅造，煲身用不銹鋼造，煲柄用膠造。',
    r'The figure shows a pan on a flame. Its base is made of copper, its body of stainless steel and its handle of plastic.',
    [P(1, 2, r'為何煲底用銅造？', r'Why is the base made of copper?',
       r'銅是良導體，能把火焰的能量迅速傳導到食物 \quad 1', r'Copper is a good conductor, so it quickly conducts energy from the flame to the food \quad 1', '1'),
     P(1, 2, r'為何煲柄用膠造？', r'Why is the handle made of plastic?',
       r'膠是不良導體，經煲柄傳到手的能量很少，手不會被燙傷 \quad 1', r'Plastic is a poor conductor, so very little energy is conducted to the hand and it is not burnt \quad 1', '1'),
     P(1, 2, r'金屬導熱比膠快。用粒子的概念解釋原因。', r'Metals conduct heat faster than plastic. Explain why in terms of particles.',
       r'金屬內有自由電子，能迅速移動把能量帶到較冷的部分（膠只靠粒子振動逐個傳遞） \quad 1',
       r'Metals have free electrons that move quickly and carry energy to colder parts (plastic relies only on particles vibrating and passing energy on) \quad 1', '1')],
    **figs(fig_pot)))

rodT = [86.0, 71.5, 58.0, 45.5]
rodTL = [91.0, 78.0, 64.5, 51.0]
Q.append(sq(2,
    r'一枝銅棒一端浸在沸水中，另一端浸在冰水中。棒上 P、Q、R、S 四處相距相等，各裝有一個溫度感應器，如圖所示。經過一段長時間後，讀數不再改變，結果如下表。',
    r'One end of a copper rod is in boiling water and the other end in ice water. Temperature sensors are fixed at four equally spaced points P, Q, R and S on the rod, as shown. After a long time the readings stop changing. The results are shown in the table.',
    [P(1, 2, r'描述溫度沿棒的變化。', r'Describe how the temperature changes along the rod.',
       r'由 P 至 S 溫度逐漸下降（離沸水越遠溫度越低） \quad 1', r'The temperature falls steadily from P to S (the further from the boiling water, the lower the temperature) \quad 1', '1'),
     P(2, 3, r'讀數不再改變，但仍有能量沿棒傳遞。解釋為何能量仍會沿棒由 P 傳向 S。', r'The readings no longer change, but energy still flows along the rod. Explain why energy still flows from P towards S.',
       r'P 與 S 之間仍有溫度差 \quad 1\\能量由溫度較高處傳向溫度較低處（傳到冰水），而沸水持續供應能量，所以各點溫度保持不變 \quad 1',
       r'There is still a temperature difference between P and S \quad 1\\Energy flows from higher to lower temperature (into the ice water) while the boiling water keeps supplying energy, so each point stays at a constant temperature \quad 1', '1+1'),
     P(2, 3, r'若把棒的側面包上隔熱物料再重做實驗，S 的穩定讀數會較高還是較低？解釋你的答案。', r'If the sides of the rod are covered with insulating material and the experiment is repeated, will the steady reading at S be higher or lower? Explain your answer.',
       r'較高 \quad 1\\側面向空氣散失的能量減少，較多能量沿棒到達 S 附近 \quad 1',
       r'Higher \quad 1\\Less energy is lost from the sides to the air, so more energy flows along the rod to the region near S \quad 1', '1+1')],
    fig_zh=fig_rod_sensors('zh'), fig_en=fig_rod_sensors('en')))
Q[-1]['parts'][0]['fig_zh'] = table([['位置', 'P', 'Q', 'R', 'S'], ['溫度 / °C'] + [sf(v, 3) for v in rodT]], hw=2.0, cw=1.3)
Q[-1]['parts'][0]['fig_en'] = table([['position', 'P', 'Q', 'R', 'S'], ['temperature / °C'] + [sf(v, 3) for v in rodT]], hw=3.0, cw=1.3)

Q.append(sq(3,
    r'一名學生認為：「包在熱水瓶外面的羊毛層越厚，瓶內熱水冷卻得越慢。」你可以使用：幾個相同的金屬罐（附蓋）、溫度計、秒錶、量筒、熱水，以及足夠的羊毛層（每層厚度相同）。',
    r'A student claims: "The thicker the layer of wool wrapped round a bottle of hot water, the more slowly the water cools." You are given several identical metal cans with lids, thermometers, a stopwatch, a measuring cylinder, hot water and plenty of layers of wool (each layer of the same thickness).',
    [P(4, 6, r'描述一個實驗驗證這說法，須寫出步驟及要量度的量。', r'Describe an experiment to test this claim, giving the steps and the quantities to be measured.',
       r'把不同層數（例如 0、1、2、3、4 層）的羊毛包在各罐外 \quad 1\\用量筒在每罐倒入相同體積、相同初始溫度的熱水，蓋上蓋 \quad 1\\用溫度計量度初始溫度，並在相同時間（例如 15 分鐘）後再量度溫度 \quad 1\\計算每罐的溫度下降，比較溫度下降與羊毛層數的關係 \quad 1',
       r'Wrap different numbers of layers of wool (e.g. 0, 1, 2, 3, 4) round the cans \quad 1\\Use the measuring cylinder to pour the same volume of hot water at the same initial temperature into each can, and put on the lids \quad 1\\Measure the initial temperature and the temperature after the same time (e.g. 15 minutes) \quad 1\\Find the fall in temperature for each can and compare it with the number of layers \quad 1', '1+1+1+1'),
     P(1, 2, r'寫出一個除 (a) 所述以外須保持相同的變量。', r'State one variable, other than those in (a), that must be kept the same.',
       r'任何一項：室溫；罐放置的位置（避免風吹／陽光）；罐底所放的墊 \quad 1', r'Any one: room temperature; where the cans are placed (away from draughts or sunlight); the mat under each can \quad 1', '1'),
     P(1, 2, r'寫出若說法正確，預期會得到甚麼結果。', r'State the result expected if the claim is correct.',
       r'羊毛層數越多，相同時間內水溫下降越少 \quad 1', r'The more layers of wool, the smaller the fall in temperature in the same time \quad 1', '1')]))

Q.append(sq(1,
    r'一枝棒的左半部是木，右半部是黃銅。把一張紙緊緊包住接合處，然後用火焰在接合處下方加熱數秒，如圖所示。',
    r'A rod is made of wood on the left half and brass on the right half. A sheet of paper is wrapped tightly round the joint, and the joint is heated from below by a flame for a few seconds, as shown.',
    [P(1, 1, r'哪一部分的紙會先變焦？', r'Which part of the paper is scorched first?',
       r'包住木的部分 \quad 1', r'The part over the wood \quad 1', '1'),
     P(2, 3, r'解釋你在 (a) 的答案。', r'Explain your answer to (a).',
       r'黃銅是良導體，把紙吸收的能量迅速傳導開去，紙的溫度升得很慢 \quad 1\\木是不良導體，能量積聚在紙中，紙的溫度很快升至燃點 \quad 1',
       r'Brass is a good conductor and quickly conducts away the energy absorbed by the paper, so the paper warms slowly \quad 1\\Wood is a poor conductor, so energy builds up in the paper and it soon reaches the temperature at which it burns \quad 1', '1+1')],
    **figs(fig_paper_rod)))


def fig_flame_rods(L):
    t = {'zh': ('銅', '鐵', '火焰'), 'en': ('copper', 'iron', 'flame')}[L]
    b = PIC
    b += r'\fill[white] (0,1.2) rectangle (5,1.32); \draw[line width=0.6pt] (0,1.2) rectangle (5,1.32);'
    b += r'\fill[white] (0,0.45) rectangle (5,0.57); \draw[line width=0.6pt] (0,0.45) rectangle (5,0.57);'
    b += r'\node[right] at (5.05,1.26) {%s}; \node[right] at (5.05,0.51) {%s};' % (t[0], t[1])
    for x in (1.8, 3.0, 4.2):
        b += pin(x, 1.2) + pin(x, 0.45)
    b += flame(0.35, -0.3, 1.6)
    b += r'\node[left] at (0.0,0.0) {%s};' % t[2]
    return b + END


Q.append(sq(2,
    r'一名學生把一枝銅棒和一枝鐵棒（大小相同）上下平放，用同一個火焰加熱兩枝棒的左端，如圖所示。銅棒在鐵棒上方。棒底以蠟黏住圖釘。結果銅棒上的圖釘只比鐵棒上的稍早跌下，比預期的差距小得多。',
    r'A student places a copper rod and an iron rod (of the same size) one above the other and heats their left ends with the same flame, as shown. The copper rod is above the iron rod. Drawing pins are fixed under the rods with wax. The pins on the copper rod fall only slightly earlier than those on the iron rod, a much smaller difference than expected.',
    [P(2, 3, r'解釋為何這不是一個公平測試。', r'Explain why this is not a fair test.',
       r'銅棒在上方，離火焰較遠（或鐵棒擋住部分火焰），兩枝棒受熱一端的溫度不同 \quad 1\\鐵棒受熱較多，縮小了兩者的差距 \quad 1',
       r'The copper rod is higher and further from the flame (or the iron rod shields it), so the heated ends are not at the same temperature \quad 1\\The iron rod receives more energy, which reduces the difference between them \quad 1', '1+1'),
     P(1, 2, r'火焰上升的熱空氣亦會令圖釘附近的棒變熱。寫出這是哪一種熱傳遞方式，並說明它為何影響結果。', r'Hot air rising from the flame also warms the rods near the pins. Name this mode of heat transfer and state why it affects the result.',
       r'對流；圖釘不是只靠沿棒的傳導而跌下 \quad 1', r'Convection; the pins then fall not only because of conduction along the rods \quad 1', '1'),
     P(2, 3, r'提出兩項改善方法。', r'Suggest two improvements.',
       r'任何兩項：把兩枝棒的一端放進同一槽熱水中（受熱溫度相同）；把棒放在同一高度；在火焰與圖釘之間放隔熱板，減少對流及輻射的影響；重複實驗 \quad 1+1',
       r'Any two: put one end of both rods into the same tank of hot water (same heating temperature); place the rods at the same height; put an insulating screen between the flame and the pins to reduce convection and radiation; repeat the experiment \quad 1+1', '1+1')],
    **figs(fig_flame_rods)))

# =====================================================================
# 傳導（cond）S × 7
# =====================================================================
P1, t1h = 85, 2.5
E1 = P1 * t1h * 3600
Q.append(s(1, 2, 3,
    r'在冬天晚上，能量以 %d W 的速率經一扇窗傳導到室外。計算 %s 小時內經窗散失的能量，答案以 kJ 表示。' % (P1, sf(t1h, 2)),
    r'On a winter night, energy is conducted out through a window at a rate of %d W. Calculate the energy lost through the window in %s hours, in kJ.' % (P1, sf(t1h, 2)),
    r'$E=Pt=%d\times(%s\times3600)$ \quad 1M\\$=%s$ J $=%s$ kJ \quad 1A' % (P1, sf(t1h, 2), sci(E1, 3), sf(E1 / 1000, 3)),
    r'$E=Pt=%d\times(%s\times3600)$ \quad 1M\\$=%s$ J $=%s$ kJ \quad 1A' % (P1, sf(t1h, 2), sci(E1, 3), sf(E1 / 1000, 3))))

d1, d2, ta, tb = 4, 12, 20, 96
v12 = (d2 - d1) / (tb - ta)
Q.append(s(1, 2, 3,
    r'在一枝塗上蠟的銅棒上，距熱端 %d cm 處的蠟在 %d s 時熔化，距熱端 %d cm 處的蠟在 %d s 時熔化。求熔化位置在這兩點之間移動的平均速率，答案以 cm s$^{-1}$ 表示。' % (d1, ta, d2, tb),
    r'On a copper rod coated with wax, the wax %d cm from the hot end melts at %d s and the wax %d cm from the hot end melts at %d s. Find the average speed at which the melting point moves between these two points, in cm s$^{-1}$.' % (d1, ta, d2, tb),
    r'速率 $=\dfrac{%d-%d}{%d-%d}$ \quad 1M\\$=%s$ cm s$^{-1}$ \quad 1A' % (d2, d1, tb, ta, sf(v12, 3)),
    r'Speed $=\dfrac{%d-%d}{%d-%d}$ \quad 1M\\$=%s$ cm s$^{-1}$ \quad 1A' % (d2, d1, tb, ta, sf(v12, 3))))

Pa, dTa, dTb = 360, 12, 20
Pb = Pa * dTb / dTa
Eb = Pb * 3600
Q.append(s(2, 3, 4,
    r'經一幅牆傳導的能量速率與室內外的溫度差成正比。溫度差為 %d °C 時，速率為 %d W。若溫度差增至 %d °C，計算 1 小時內經牆傳導的能量。' % (dTa, Pa, dTb),
    r'The rate of energy conducted through a wall is directly proportional to the temperature difference between inside and outside. When the temperature difference is %d °C, the rate is %d W. If the difference rises to %d °C, calculate the energy conducted through the wall in 1 hour.' % (dTa, Pa, dTb),
    r'新速率 $=%d\times\dfrac{%d}{%d}=%d$ W \quad 1M+1A\\$E=%d\times3600=%s$ J \quad 1A' % (Pa, dTb, dTa, Pb, Pb, sci(Eb, 3)),
    r'New rate $=%d\times\dfrac{%d}{%d}=%d$ W \quad 1M+1A\\$E=%d\times3600=%s$ J \quad 1A' % (Pa, dTb, dTa, Pb, Pb, sci(Eb, 3))))

Pw, frac, hrs = 150, 0.40, 10
Psave = Pw * (1 - frac)
Esave = Psave * hrs * 3600
Q.append(s(2, 3, 4,
    r'一個舊雪櫃的櫃壁以 %d W 的速率把能量由四周傳導到櫃內。換上較厚的發泡膠隔熱層後，這速率減至原來的 %d%%。計算換上隔熱層後，每 %d 小時少傳入櫃內多少能量，答案以 MJ 表示。' % (Pw, round(frac * 100), hrs),
    r'Energy is conducted from the surroundings into an old refrigerator through its walls at a rate of %d W. After a thicker layer of expanded polystyrene insulation is fitted, this rate falls to %d%% of the original. Calculate how much less energy enters the refrigerator in every %d hours after the change, in MJ.' % (Pw, round(frac * 100), hrs),
    r'減少的速率 $=%d\times(1-%s)=%d$ W \quad 1M\\能量 $=%d\times%d\times3600$ \quad 1M\\$=%s$ J $=%s$ MJ \quad 1A' % (Pw, sf(frac, 2), Psave, Psave, hrs, sci(Esave, 3), sf(Esave / 1e6, 3)),
    r'Reduction in rate $=%d\times(1-%s)=%d$ W \quad 1M\\Energy $=%d\times%d\times3600$ \quad 1M\\$=%s$ J $=%s$ MJ \quad 1A' % (Pw, sf(frac, 2), Psave, Psave, hrs, sci(Esave, 3), sf(Esave / 1e6, 3))))

Pin, Pout = 30.0, 18.0
loss = Pin - Pout
pct = loss / Pin * 100
Q.append(s(2, 2, 3,
    r'一枝金屬棒一端以 %s W 的速率吸收能量，另一端以 %s W 的速率把能量傳到冰水中，各點溫度保持不變。棒每秒經側面散失的能量佔吸收能量的百分之幾？' % (sf(Pin, 3), sf(Pout, 3)),
    r'One end of a metal rod absorbs energy at a rate of %s W and the other end passes energy into ice water at %s W; the temperature at each point stays constant. What percentage of the energy absorbed is lost through the sides of the rod?' % (sf(Pin, 3), sf(Pout, 3)),
    r'側面散失 $=%s-%s=%s$ W \quad 1M\\百分比 $=\dfrac{%s}{%s}\times100\%%=%s\%%$ \quad 1A' % (sf(Pin, 3), sf(Pout, 3), sf(loss, 3), sf(loss, 3), sf(Pin, 3), sf(pct, 2)),
    r'Loss through sides $=%s-%s=%s$ W \quad 1M\\Percentage $=\dfrac{%s}{%s}\times100\%%=%s\%%$ \quad 1A' % (sf(Pin, 3), sf(Pout, 3), sf(loss, 3), sf(loss, 3), sf(Pin, 3), sf(pct, 2))))

Emelt, Pal, Ppl = 3340, 5.2, 0.65
tal, tpl = Emelt / Pal, Emelt / Ppl
Q.append(s(3, 3, 4,
    r'把一粒冰塊熔化需要 %d J 能量。冰塊放在鋁塊上時，平均每秒得到 %s J；放在膠塊上時，平均每秒得到 %s J。冰塊放在膠塊上完全熔化所需的時間比放在鋁塊上長多少分鐘？' % (Emelt, sf(Pal, 2), sf(Ppl, 2)),
    r'Melting an ice cube needs %d J of energy. On an aluminium block the ice receives %s J per second on average; on a plastic block it receives %s J per second. How many minutes longer does the ice take to melt completely on the plastic block than on the aluminium block?' % (Emelt, sf(Pal, 2), sf(Ppl, 2)),
    r'鋁：$t=\dfrac{%d}{%s}=%s$ s \quad 1M\\膠：$t=\dfrac{%d}{%s}=%s$ s \quad 1M\\相差 $=%s$ s $=%s$ min \quad 1A' % (Emelt, sf(Pal, 2), sf(tal, 3), Emelt, sf(Ppl, 2), sf(tpl, 3), sf(tpl - tal, 3), sf((tpl - tal) / 60, 3)),
    r'Aluminium: $t=\dfrac{%d}{%s}=%s$ s \quad 1M\\Plastic: $t=\dfrac{%d}{%s}=%s$ s \quad 1M\\Difference $=%s$ s $=%s$ min \quad 1A' % (Emelt, sf(Pal, 2), sf(tal, 3), Emelt, sf(Ppl, 2), sf(tpl, 3), sf(tpl - tal, 3), sf((tpl - tal) / 60, 3))))

kbox, Tout, Tin, Eice = 6.0, 32, 4, 5.0e5
Pbox = kbox * (Tout - Tin)
tbox = Eice / Pbox
Q.append(s(3, 3, 4,
    r'能量經一個保冷箱的箱壁傳入箱內，速率為每 1 °C 溫度差 %s W。箱外是 %d °C，箱內保持在 %d °C。箱內的冰袋吸收 $%s$ J 能量後便完全熔化。估計冰袋可維持多少分鐘。' % (sf(kbox, 2), Tout, Tin, sci(Eice, 2)),
    r'Energy is conducted into a cool box through its walls at a rate of %s W for every 1 °C of temperature difference. The outside is at %d °C and the inside stays at %d °C. The ice pack inside melts completely after absorbing $%s$ J. Estimate how many minutes the ice pack lasts.' % (sf(kbox, 2), Tout, Tin, sci(Eice, 2)),
    r'速率 $=%s\times(%d-%d)=%d$ W \quad 1M\\$t=\dfrac{%s}{%d}=%s$ s \quad 1M\\$=%s$ min \quad 1A' % (sf(kbox, 2), Tout, Tin, Pbox, sci(Eice, 2), Pbox, sf(tbox, 3), sf(tbox / 60, 3)),
    r'Rate $=%s\times(%d-%d)=%d$ W \quad 1M\\$t=\dfrac{%s}{%d}=%s$ s \quad 1M\\$=%s$ min \quad 1A' % (sf(kbox, 2), Tout, Tin, Pbox, sci(Eice, 2), Pbox, sf(tbox, 3), sf(tbox / 60, 3))))

# =====================================================================
# 輻射（rad）MC × 17
# =====================================================================
T = 'rad'

Q.append(mc(1,
    r'萊斯利立方體內注滿熱水，四個豎直面分別是啞黑色、光亮黑色、啞白色及光亮銀色。把一個紅外線探測器放在與每一個面相同距離處，哪一個面令探測器的讀數最大？',
    r"A Leslie's cube is filled with hot water. Its four vertical faces are dull black, shiny black, dull white and shiny silver. An infrared detector is placed at the same distance from each face in turn. Which face gives the largest detector reading?",
    ('啞黑色', 'dull black'), [('光亮黑色', 'shiny black'), ('啞白色', 'dull white'), ('光亮銀色', 'shiny silver')], 'A',
    r'暗啞及深色的表面是最佳的輻射發射體。光亮銀色是最差的發射體，讀數最小。',
    r'Dull, dark surfaces are the best emitters of radiation. Shiny silver is the poorest emitter and gives the smallest reading.',
    **figs(fig_leslie)))

Q.append(mc(1,
    r'一名學生用一盞燈比較啞黑罐和光亮罐吸收輻射的能力，兩罐盛有相同質量、相同初溫的水。以下哪一項必須保持相同？',
    r'A student uses a lamp to compare how well a dull black can and a shiny can absorb radiation. The cans contain the same mass of water at the same initial temperature. Which of the following must also be kept the same?',
    ('每個罐與燈的距離', 'the distance of each can from the lamp'),
    [('罐的表面顏色', 'the colour of the surface of the cans'),
     ('每個罐內水溫上升的多少', 'the rise in water temperature in each can'),
     ('燈的顏色', 'the colour of the lamp')], 'B',
    r'離燈越近，每秒接收的輻射越多，所以距離是要控制的變量。表面顏色是自變量；水溫上升是應變量；燈的顏色不是要比較的因素，兩罐共用同一盞燈已自然相同。',
    r'The nearer a can is to the lamp, the more radiation it receives per second, so distance is a control variable. The surface colour is the independent variable; the temperature rise is the dependent variable; both cans share the same lamp, so its colour is the same anyway.'))

Q.append(mc(2,
    r'一名學生把啞黑罐 X 放在離燈泡 %s cm 處，光亮罐 Y 放在離燈泡 %s cm 處，如圖所示。10 分鐘後，X 內的水溫上升較多，於是他得出結論：「啞黑表面吸收輻射較好。」這結論為何不可靠？' % (sf(15, 2), sf(30, 2)),
    r'A student places a dull black can X %s cm from a lamp and a shiny can Y %s cm from the lamp, as shown. After 10 minutes, the water in X has warmed up more, so he concludes: "Dull black surfaces are better absorbers of radiation." Why is this conclusion not reliable?' % (sf(15, 2), sf(30, 2)),
    ('X 較接近燈泡，每秒接收較多輻射，即使兩罐表面相同 X 也會升溫較多', 'X is nearer the lamp and receives more radiation per second, so X would warm up more even if the two surfaces were the same'),
    [('Y 的光亮表面會把輻射反射到 X', 'The shiny surface of Y reflects radiation onto X'),
     ('10 分鐘太長，兩罐都已達到相同溫度', 'Ten minutes is too long; both cans have reached the same temperature'),
     ('燈泡應放在兩罐上方', 'The lamp should be placed above both cans')], 'C',
    r'距離不同，兩個變量（表面及距離）同時改變，不能確定溫度差是由表面造成。應把兩罐放在與燈泡相同距離處。A 即使有少量反射也不是主要問題；B 若兩罐已達相同溫度，X 便不會升溫較多；D 燈泡的位置不是問題，問題是兩罐與燈泡的距離不同。',
    r'The distances differ, so two variables (surface and distance) change together and we cannot tell that the surface caused the difference. Both cans should be the same distance from the lamp. A any such reflection is small and not the main problem; B if both cans had reached the same temperature, X would not have warmed up more; D the position of the lamp is not the issue; the unequal distances are.',
    **figs(fig_cans_lamp, d1=1.5, d2=3.0)))

Q.append(mc(2,
    r'兩塊相同的金屬片 P 和 Q，P 塗上啞黑色，Q 打磨得光亮。兩者並排放在陽光下一段時間，然後一同移到陰涼處。以下哪一項正確描述兩塊金屬片的溫度變化？',
    r'Two identical metal plates P and Q: P is painted dull black and Q is polished shiny. They are placed side by side in sunlight for some time and then moved together into the shade. Which of the following correctly describes how their temperatures change?',
    ('在陽光下 P 升溫較快；在陰涼處 P 降溫較快', 'In sunlight P warms up faster; in the shade P cools down faster'),
    [('在陽光下 P 升溫較快；在陰涼處 Q 降溫較快', 'In sunlight P warms up faster; in the shade Q cools down faster'),
     ('在陽光下 Q 升溫較快；在陰涼處 Q 降溫較快', 'In sunlight Q warms up faster; in the shade Q cools down faster'),
     ('在陽光下兩者升溫一樣快，因為接收的陽光相同', 'In sunlight both warm up equally fast because they receive the same sunlight')], 'D',
    r'啞黑表面既是較好的吸收體，也是較好的發射體：在陽光下 P 吸收輻射較快而升溫較快；在陰涼處 P 發射輻射較快而降溫較快。A 誤以為好的吸收體是差的發射體；B 把光亮表面當作較好的吸收體及發射體；C 忽略了兩者吸收輻射的能力不同。',
    r'A dull black surface is both a better absorber and a better emitter: in sunlight P absorbs radiation faster and warms up faster; in the shade P emits faster and cools down faster. A wrongly assumes that a good absorber is a poor emitter; B treats the shiny surface as the better absorber and emitter; C ignores the difference in how well they absorb radiation.'))

Q.append(stm(2,
    r'一名學生用萊斯利立方體及紅外線探測器比較四種表面發射輻射的能力。以下哪些做法可令結果更可靠？',
    r"A student uses a Leslie's cube and an infrared detector to compare how well four surfaces emit radiation. Which of the following would make the results more reliable?",
    ['每次量度時，探測器與面的距離保持相同。', '每次轉動立方體後，等待讀數穩定才記錄。', '盡快完成四次量度，或在每次量度前把水加熱回相同溫度。'],
    ['Keep the distance between the detector and the face the same for every reading.', 'After turning the cube each time, wait for the reading to become steady before recording it.', 'Take the four readings quickly, or reheat the water to the same temperature before each reading.'],
    '123', ['12', '13', '1'], 'A',
    r'(1) 距離影響接收的輻射；(2) 探測器需要時間反應；(3) 水會冷卻，若溫度下降，後量的面讀數會偏低。三項都令比較更公平。',
    r'(1) The distance affects the radiation received; (2) the detector needs time to respond; (3) the water cools, so faces measured later would give lower readings. All three make the comparison fairer.'))

Q.append(stm(3,
    r'一名學生把熱水倒進一個啞黑罐和一個光亮罐，放在桌上冷卻。結果光亮罐內的水冷卻得較快，與預期相反。以下哪些可能是原因？',
    r'A student pours hot water into a dull black can and a shiny can and lets them cool on a bench. The water in the shiny can cools faster, which is opposite to what was expected. Which of the following could be the reason(s)?',
    ['光亮罐內的水較少。', '光亮罐放在打開了的窗旁，有風吹過。', '光亮的表面是較好的輻射發射體。'],
    ['There was less water in the shiny can.', 'The shiny can was placed beside an open window in a draught.', 'Shiny surfaces are better emitters of radiation.'],
    '12', ['2', '23', '123'], 'B',
    r'(1) 水較少，散失相同能量時溫度下降較多；(2) 風令經對流散失的熱增加。兩者都是沒有控制好的變量。(3) 錯：光亮表面是較差的發射體。',
    r'(1) With less water, the same energy loss gives a bigger temperature drop; (2) the draught increases heat loss by convection. Both are uncontrolled variables. (3) is wrong: shiny surfaces are poorer emitters.'))

Q.append(mc(2,
    r'在比較啞黑罐和光亮罐冷卻快慢的實驗中，兩罐都放在軟木墊上，而不是直接放在金屬枱面上。這主要是為了',
    r'In an experiment comparing the cooling of a dull black can and a shiny can, both cans are placed on cork mats instead of directly on a metal bench. This is mainly to',
    ('減少經罐底以傳導散失的熱，令兩罐冷卻的分別主要由輻射造成', 'reduce heat loss by conduction through the base, so that the difference in cooling is due mainly to radiation'),
    [('減少罐的輻射', 'reduce the radiation from the cans'),
     ('令罐內的水產生對流', 'set up convection currents in the water'),
     ('令兩罐較快冷卻，縮短實驗時間', 'make the cans cool faster and shorten the experiment')], 'C',
    r'金屬枱面是良導體，會經罐底傳導帶走大量熱，掩蓋了輻射的分別。軟木是不良導體，可減少傳導。軟木墊不會減少罐壁的輻射，亦會令冷卻較慢。',
    r'A metal bench is a good conductor and would conduct a lot of heat away through the base, hiding the difference due to radiation. Cork is a poor conductor and reduces conduction. The mat does not reduce radiation from the walls, and it makes cooling slower, not faster.'))

Q.append(mc(1,
    r'把一支溫度計和一個小電熱器放在一個鐘罩內，然後把鐘罩內的空氣抽走。開動電熱器後，溫度計的讀數上升。能量主要以哪一種方式由電熱器傳到溫度計？',
    r'A thermometer and a small electric heater are placed inside a bell jar, and the air in the bell jar is pumped out. When the heater is switched on, the thermometer reading rises. By which mode is energy mainly transferred from the heater to the thermometer?',
    ('輻射', 'Radiation'), [('傳導', 'Conduction'), ('對流', 'Convection'), ('蒸發', 'Evaporation')], 'D',
    r'鐘罩內是真空，沒有介質，傳導和對流都不能發生；只有輻射可以在真空中傳遞。',
    r'There is a vacuum in the bell jar, so with no medium neither conduction nor convection can occur; only radiation can travel through a vacuum.'))

Q.append(mc(2,
    r'一個啞黑色的金屬散熱器以輻射方式向房間散熱。以下哪一項改變會令它每秒發射的輻射增加？',
    r'A dull black metal radiator gives out heat to a room by radiation. Which of the following changes would increase the radiation it emits per second?',
    ('在散熱器上加裝多塊薄片，增加表面面積', 'Adding thin fins to the radiator to increase its surface area'),
    [('把散熱器的表面打磨光亮', 'Polishing the surface of the radiator'),
     ('降低散熱器的溫度', 'Lowering the temperature of the radiator'),
     ('把房間的空氣抽成真空', 'Removing the air from the room')], 'A',
    r'表面面積越大、溫度越高、表面越暗啞，每秒發射的輻射越多。打磨光亮及降溫都會令輻射減少；輻射不需要介質，有沒有空氣不影響輻射。',
    r'The larger the surface area, the higher the temperature and the duller the surface, the more radiation is emitted per second. Polishing or cooling reduces the radiation; radiation needs no medium, so removing the air does not affect it.'))

sunB = [24.0, 30.5, 35.0, 38.0]
sunS = [24.0, 26.5, 28.5, 30.0]
Q.append(stm(3,
    r'兩個相同的罐分別塗上啞黑色及光亮銀色，盛有相同質量的水，並排放在陽光下。下表顯示水溫的記錄。以下哪些敍述正確？',
    r'Two identical cans, one painted dull black and one shiny silver, contain the same mass of water and are placed side by side in sunlight. The table shows the water temperatures recorded. Which of the following statements are correct?',
    ['啞黑罐吸收太陽輻射的速率較高。', '每 10 分鐘的升溫越來越少，原因之一是水溫越高，罐向四周散失熱的速率越高。', '若繼續記錄，兩罐的溫度最終都會不再上升，而啞黑罐的最終溫度較高。'],
    ['The dull black can absorbs solar radiation at a higher rate.', 'The rise in each 10 minutes gets smaller, partly because the hotter the water, the faster the can loses heat to the surroundings.', 'If recording continues, both temperatures will eventually stop rising, and the final temperature of the dull black can will be higher.'],
    '123', ['12', '13', '2'], 'D',
    r'(1) 黑罐每段時間升溫較多（%s °C 對 %s °C）。(2) 溫度越高，與四周的溫度差越大，散熱越快，淨升溫減少。(3) 當吸收速率等於散熱速率時溫度不再上升；黑罐吸收較快，要到較高溫度散熱才追得上，所以最終溫度較高。' % (sf(sunB[1] - sunB[0], 2), sf(sunS[1] - sunS[0], 2)),
    r'(1) The black can rises more in each interval (%s °C vs %s °C). (2) The hotter the water, the larger the temperature difference with the surroundings and the faster the loss, so the net rise falls. (3) The temperature stops rising when the rate of absorption equals the rate of loss; the black can absorbs faster, so it must reach a higher temperature before the loss catches up.' % (sf(sunB[1] - sunB[0], 2), sf(sunS[1] - sunS[0], 2)),
    **tfigs([['時間 / min', '0', '10', '20', '30'], ['啞黑罐 / °C'] + [sf(v, 3) for v in sunB], ['光亮罐 / °C'] + [sf(v, 3) for v in sunS]],
            [['time / min', '0', '10', '20', '30'], ['dull black / °C'] + [sf(v, 3) for v in sunB], ['shiny / °C'] + [sf(v, 3) for v in sunS]],
            hw=2.8, cw=1.2)))

les = [('啞黑色', 'dull black', 48), ('光亮黑色', 'shiny black', 40), ('啞白色', 'dull white', 36), ('光亮銀色', 'shiny silver', 6)]
Q.append(mc(2,
    r'用萊斯利立方體及紅外線探測器量得以下讀數：\par 啞黑色 %d；光亮黑色 %d；啞白色 %d；光亮銀色 %d\par 要研究「表面是否光亮」（而不是顏色）對輻射的影響，應比較哪兩個面的讀數？' % tuple(v for *_, v in les),
    r"The following readings are obtained using a Leslie's cube and an infrared detector:\par dull black %d; shiny black %d; dull white %d; shiny silver %d\par To study the effect of whether a surface is shiny (rather than its colour) on radiation, which two faces should be compared?" % tuple(v for *_, v in les),
    ('啞黑色和光亮黑色', 'dull black and shiny black'),
    [('啞黑色和光亮銀色', 'dull black and shiny silver'),
     ('啞黑色和啞白色', 'dull black and dull white'),
     ('啞白色和光亮銀色', 'dull white and shiny silver')], 'B',
    r'只改變一個變量：啞黑色和光亮黑色顏色相同，只有光亮程度不同。A 及 D 顏色和光亮程度都不同；C 只改變顏色。',
    r'Only one variable should change: dull black and shiny black have the same colour and differ only in shininess. A and D differ in both colour and shininess; C differs only in colour.'))

Q.append(mc(1,
    r'一名學生研究罐的表面顏色會否影響罐內熱水冷卻的快慢。以下哪一項是這實驗的應變量？',
    r'A student investigates whether the colour of the surface of a can affects how fast the hot water in it cools. Which of the following is the dependent variable in this experiment?',
    ('在固定時間內水溫的下降', 'the fall in water temperature in a fixed time'),
    [('罐的表面顏色', 'the colour of the surface of the can'),
     ('水的初始溫度', 'the initial temperature of the water'),
     ('罐的大小', 'the size of the can')], 'C',
    r'應變量是要量度、隨自變量改變的量，即水溫的下降。表面顏色是自變量；初始溫度及罐的大小是控制變量。',
    r'The dependent variable is the quantity measured, which changes with the independent variable: the fall in water temperature. The colour is the independent variable; the initial temperature and the size of the can are control variables.'))

Q.append(mc(3,
    r'兩個相同的罐，一個塗上啞黑色，一個塗上光亮銀色，各盛有相同質量的 5 °C 冷水，放在 25 °C 的房間內。以下哪一項正確？',
    r'Two identical cans, one painted dull black and one shiny silver, each contain the same mass of cold water at 5 °C and are placed in a room at 25 °C. Which of the following is correct?',
    ('啞黑罐內的水較快升溫至接近 25 °C', 'The water in the dull black can warms up to nearly 25 °C faster'),
    [('光亮罐內的水較快升溫，因為光亮表面發射較少輻射', 'The water in the shiny can warms up faster because a shiny surface emits less radiation'),
     ('兩罐升溫一樣快，因為房間內沒有熱源', 'Both warm up equally fast because there is no heat source in the room'),
     ('啞黑罐內的水最終會升至高於 25 °C', 'The water in the dull black can will eventually rise above 25 °C')], 'D',
    r'房間內的物體都會發出紅外輻射。冷罐吸收的輻射多於發射的，淨吸收能量；啞黑表面是較好的吸收體，所以升溫較快。冷罐發射本來就少，B 的理由不能令它較快升溫；C 錯在以為沒有熱源便沒有輻射；最終兩罐都只會達到室溫，不會高於 25 °C。',
    r'All objects in the room emit infrared radiation. The cold cans absorb more radiation than they emit, so they gain energy; dull black is the better absorber, so it warms faster. The cold cans emit little anyway, so B’s reason cannot make the shiny can warm faster; C wrongly assumes no radiation without a heat source; both cans can only reach room temperature, not above 25 °C.'))

Q.append(stm(3,
    r'一名學生用萊斯利立方體依次量度四個面的輻射，先量光亮銀色面，最後量啞黑色面。他得到啞黑色面的讀數比光亮黑色面的低，與課本所述相反。以下哪些可能是原因？',
    r"A student measures the radiation from the four faces of a Leslie's cube in turn, the shiny silver face first and the dull black face last. He finds that the reading for the dull black face is lower than that for the shiny black face, contrary to the textbook. Which of the following could be the reason(s)?",
    ['量啞黑色面時，立方體內的水已冷卻了不少。', '量啞黑色面時，探測器放得較遠。', '啞黑色面的發射能力實際上比光亮黑色面差。'],
    ['By the time the dull black face was measured, the water in the cube had cooled considerably.', 'The detector was placed further away when the dull black face was measured.', 'The dull black face is actually a poorer emitter than the shiny black face.'],
    '12', ['1', '2', '123'], 'A',
    r'(1) 水溫下降，面的溫度較低，發射的輻射減少；(2) 距離較遠，探測器接收的輻射減少。兩者都是實驗誤差。(3) 與已確立的結果矛盾，應先檢查實驗步驟，而不是推翻結論。',
    r'(1) A lower water temperature means a cooler face that emits less radiation; (2) a larger distance means less radiation reaches the detector. Both are experimental errors. (3) contradicts well-established results; the procedure should be checked first rather than rejecting the conclusion.'))

Q.append(mc(2,
    r'以下哪一項關於熱輻射的敍述是正確的？',
    r'Which of the following statements about thermal radiation is correct?',
    ('所有物體都會發射紅外輻射，溫度越高發射越多', 'All objects emit infrared radiation, and the hotter they are, the more they emit'),
    [('只有溫度比四周高的物體才會發射輻射', 'Only objects hotter than their surroundings emit radiation'),
     ('輻射需要空氣作介質才能傳遞', 'Radiation needs air as a medium to travel'),
     ('光亮的表面是良好的輻射吸收體', 'Shiny surfaces are good absorbers of radiation')], 'B',
    r'任何溫度的物體都發射紅外輻射，只是溫度越高發射越多。比四周冷的物體同樣發射，只是吸收得比發射多。輻射可在真空中傳遞；光亮表面是較差的吸收體。',
    r'Objects at any temperature emit infrared radiation; the hotter, the more. Objects colder than their surroundings also emit, but they absorb more than they emit. Radiation can travel through a vacuum; shiny surfaces are poor absorbers.'))

Q.append(mc(1,
    r'兩支相同的溫度計放在陽光下，其中一支的玻璃泡塗上了黑色。一段時間後，塗黑的溫度計讀數較高。這是因為',
    r'Two identical thermometers are placed in sunlight, one with its bulb painted black. After some time, the blackened thermometer gives a higher reading. This is because',
    ('黑色的玻璃泡吸收太陽輻射較多', 'the black bulb absorbs more solar radiation'),
    [('黑色的玻璃泡反射太陽輻射較多', 'the black bulb reflects more solar radiation'),
     ('黑色的玻璃泡發射輻射較少', 'the black bulb emits less radiation'),
     ('黑色油漆是良導體', 'black paint is a good conductor')], 'C',
    r'深色表面是良好的吸收體，吸收較多輻射而升溫較多。黑色表面反射較少、發射較多；油漆的導熱能力不是原因。',
    r'Dark surfaces are good absorbers, so the black bulb absorbs more radiation and warms more. A black surface reflects less and emits more; the conductivity of the paint is not the reason.'))

Q.append(mc(2,
    r'一名學生把兩塊相同的金屬板豎立在電熱器兩旁，一塊塗黑，一塊鍍銀，每塊板背面以蠟黏住一枚硬幣。為了比較兩塊板吸收輻射的能力，以下哪一項做法會令實驗變得不公平？',
    r'A student stands two identical metal plates on either side of an electric heater, one painted black and one silvered. A coin is fixed with wax to the back of each plate. To compare how well the plates absorb radiation, which of the following would make the experiment unfair?',
    ('把電熱器移近鍍銀的板', 'Moving the heater closer to the silvered plate'),
    [('兩枚硬幣用相同份量的蠟黏上', 'Using the same amount of wax for each coin'),
     ('兩塊板與電熱器的距離相同', 'Keeping both plates the same distance from the heater'),
     ('同時開始計時', 'Starting the timing for both plates at the same moment')], 'D',
    r'電熱器移近鍍銀的板會令它接收較多輻射，距離成為另一個改變了的變量。其餘三項都是公平測試應有的做法。',
    r'Moving the heater closer to the silvered plate makes it receive more radiation, so distance becomes a second changing variable. The other three are proper features of a fair test.'))

# =====================================================================
# 輻射（rad）SQ × 10
# =====================================================================
T = 'rad'

Q.append(sq(1,
    r'一名學生用圖示的裝置比較萊斯利立方體四個面（啞黑色、光亮黑色、啞白色、光亮銀色）發射輻射的能力。紅外線探測器每秒接收的輻射越多，電錶的讀數越大。',
    r"A student uses the set-up shown to compare how well the four faces of a Leslie's cube (dull black, shiny black, dull white, shiny silver) emit radiation. The more radiation the infrared detector receives per second, the larger the meter reading.",
    [P(1, 1, r'哪一個面令電錶的讀數最小？', r'Which face gives the smallest meter reading?',
       r'光亮銀色 \quad 1', r'Shiny silver \quad 1', '1'),
     P(2, 2, r'寫出兩個在量度四個面時須保持相同的變量。', r'State two variables that must be kept the same when measuring the four faces.',
       r'任何兩項：探測器與面的距離 $d$；水的溫度（面的溫度）；探測器對準面的中央／角度相同 \quad 1+1',
       r'Any two: the distance $d$ between the detector and the face; the water (face) temperature; the detector aimed at the centre of the face at the same angle \quad 1+1', '1+1'),
     P(1, 2, r'為何每次轉動立方體後，要等一會兒才記錄讀數？', r'Why should the student wait a while after turning the cube before recording each reading?',
       r'探測器需要時間反應，讀數穩定後才記錄 \quad 1', r'The detector takes time to respond; record only when the reading is steady \quad 1', '1')],
    **figs(fig_leslie)))

Q.append(sq(2,
    r'溫度計 P 的玻璃泡塗上啞黑色，溫度計 Q 的玻璃泡包上光亮鋁箔。兩者放在燈泡兩旁相同距離 $d$ 處，如圖所示。開始時兩者讀數都是室溫。',
    r'Thermometer P has its bulb painted dull black and thermometer Q has its bulb wrapped in shiny aluminium foil. They are placed at the same distance $d$ on either side of a lamp, as shown. Both initially read room temperature.',
    [P(1, 1, r'開燈後，哪一支溫度計的讀數上升得較快？', r'After the lamp is switched on, which thermometer reading rises faster?',
       r'P \quad 1', r'P \quad 1', '1'),
     P(2, 3, r'解釋你在 (a) 的答案。', r'Explain your answer to (a).',
       r'兩者每秒接收的輻射相同（距離相同） \quad 1\\啞黑表面是較好的吸收體，光亮表面把大部分輻射反射，所以 P 每秒吸收較多能量 \quad 1',
       r'Both receive the same radiation per second (same distance) \quad 1\\A dull black surface is a better absorber, while a shiny surface reflects most of the radiation, so P absorbs more energy per second \quad 1', '1+1'),
     P(2, 2, r'讀數上升了一段時間後關燈。預測哪一支溫度計的讀數下降得較快，並說明原因。', r'After the readings have risen for some time, the lamp is switched off. Predict which reading falls faster and give a reason.',
       r'P \quad 1\\啞黑表面也是較好的輻射發射體 \quad 1', r'P \quad 1\\A dull black surface is also a better emitter of radiation \quad 1', '1+1')],
    **figs(fig_lamp_thermo)))

tt = [0, 2, 4, 6, 8, 10]
cb = [80.0, 74.5, 69.5, 59.0, 61.0, 57.5]
cs = [80.0, 77.5, 75.0, 72.5, 70.5, 68.5]
Q.append(sq(2,
    r'一名學生把相同質量的 80 °C 熱水倒進一個啞黑罐和一個光亮罐，每 2 分鐘記錄一次水溫，結果如下表。',
    r'A student pours the same mass of hot water at 80 °C into a dull black can and a shiny can, and records the water temperatures every 2 minutes. The results are shown in the table.',
    [P(1, 1, r'指出表中哪一個讀數是異常的。', r'Identify the anomalous reading in the table.',
       r'啞黑罐在 6 min 的讀數 %s °C \quad 1' % sf(cb[3], 3), r'The dull black can at 6 min, %s °C \quad 1' % sf(cb[3], 3), '1'),
     P(1, 1, r'估計該讀數的合理數值。', r'Estimate a reasonable value for that reading.',
       r'約 65 °C（63–67 °C） \quad 1', r'About 65 °C (63–67 °C) \quad 1', '1'),
     P(1, 2, r'提出一個可能引致這異常讀數的原因。', r'Suggest one possible cause of this anomalous reading.',
       r'任何一項：讀錯刻度／視差；記錄錯誤；溫度計未放回水中便讀數；當時有風吹過 \quad 1',
       r'Any one: misreading the scale or parallax error; recording mistake; reading taken with the thermometer out of the water; a draught at that moment \quad 1', '1'),
     P(2, 3, r'根據結果，哪一個罐冷卻得較快？解釋原因。', r'According to the results, which can cools faster? Explain why.',
       r'啞黑罐 \quad 1\\啞黑表面是較好的輻射發射體，每秒以輻射散失較多能量 \quad 1',
       r'The dull black can \quad 1\\A dull black surface is a better emitter, so it loses more energy per second by radiation \quad 1', '1+1')],
    **tfigs([['時間 / min'] + ['%d' % v for v in tt], ['啞黑罐 / °C'] + [sf(v, 3) for v in cb], ['光亮罐 / °C'] + [sf(v, 3) for v in cs]],
            [['time / min'] + ['%d' % v for v in tt], ['dull black / °C'] + [sf(v, 3) for v in cb], ['shiny / °C'] + [sf(v, 3) for v in cs]],
            hw=2.8, cw=1.05)))


def fig_cans_sun(L):
    t = {'zh': ('啞黑罐 X（盛 200 g 水）', '光亮罐 Y（盛 300 g 水）', '陽光', '沒有蓋'), 'en': ('dull black can X (200 g water)', 'shiny can Y (300 g water)', 'sunlight', 'no lid')}[L]
    b = PIC
    b += can(0, 1.3, 1.8, '', True) + can(4.0, 1.3, 1.8, '', False, lid=False)
    b += r'\node[below,align=center,text width=3.2cm] at (0.65,-0.1) {%s};' % t[0]
    b += r'\node[below,align=center,text width=3.2cm] at (4.65,-0.1) {%s};' % t[1]
    b += r'\draw[line width=0.8pt] (-0.5,-0.06) -- (5.8,-0.06);'
    for x in (1.6, 2.4, 3.2):
        b += r'\draw[line width=0.6pt,%s] (%.2f,4.2) -- (%.2f,3.0);' % (ARW, x + 0.5, x)
    b += r'\node[above] at (2.9,4.2) {%s};' % t[2]
    b += r'\draw[%s] (6.3,2.4) node[right,inner sep=1pt] {%s} -- (5.35,1.85);' % (ARW, t[3])
    return b + END


Q.append(sq(2,
    r'一名學生想研究罐的表面對罐吸收太陽輻射的影響。他把一個啞黑罐 X 和一個光亮罐 Y 放在陽光下，如圖所示。X 盛有 200 g 水並有蓋，Y 盛有 300 g 水而沒有蓋。30 分鐘後，X 內的水溫上升較多。',
    r'A student wants to study how the surface of a can affects its absorption of solar radiation. He puts a dull black can X and a shiny can Y in sunlight, as shown. X contains 200 g of water and has a lid; Y contains 300 g of water and has no lid. After 30 minutes, the water in X has warmed up more.',
    [P(2, 3, r'指出這實驗兩處不公平的地方，並解釋每一處如何影響結果。', r'Point out two ways in which this experiment is not fair, and explain how each affects the result.',
       r'水的質量不同：Y 的水較多，吸收相同能量時升溫較少 \quad 1\\Y 沒有蓋：經對流／蒸發散失較多熱，升溫較少 \quad 1',
       r'Different masses of water: Y has more water, so the same energy gives a smaller temperature rise \quad 1\\Y has no lid: it loses more heat by convection or evaporation, so it warms less \quad 1', '1+1'),
     P(2, 3, r'描述應如何改善這實驗。', r'Describe how the experiment should be improved.',
       r'兩罐盛相同質量、相同初溫的水，都蓋上相同的蓋 \quad 1\\並排放在同一位置，同時受陽光照射相同時間（重複實驗） \quad 1',
       r'Use the same mass of water at the same initial temperature in both cans, both with the same kind of lid \quad 1\\Place them side by side so they receive the same sunlight for the same time (and repeat) \quad 1', '1+1'),
     P(1, 2, r'改善後，預期哪一個罐內的水溫上升較多？', r'After the improvement, which can is expected to show the larger temperature rise?',
       r'X（啞黑表面是較好的吸收體） \quad 1', r'X (a dull black surface is the better absorber) \quad 1', '1')],
    **figs(fig_cans_sun)))

Q.append(sq(1,
    r'一名學生把相同體積的 85 °C 熱茶倒進兩隻大小相同的杯，一隻是白色光滑的杯 W，一隻是黑色粗糙的杯 K，如圖所示。',
    r'A student pours the same volume of tea at 85 °C into two mugs of the same size: a smooth white mug W and a rough black mug K, as shown.',
    [P(1, 1, r'預測哪一隻杯內的茶冷卻得較快。', r'Predict in which mug the tea cools faster.',
       r'K \quad 1', r'K \quad 1', '1'),
     P(1, 2, r'解釋你的預測。', r'Explain your prediction.',
       r'黑色粗糙的表面是較好的輻射發射體，每秒以輻射散失較多能量 \quad 1', r'A rough black surface is a better emitter of radiation, so K loses more energy per second by radiation \quad 1', '1'),
     P(1, 2, r'寫出一個須保持相同的變量（題目已提及的除外）。', r'State one variable that must be kept the same (other than those already mentioned).',
       r'任何一項：杯的物料及杯壁厚度；有沒有蓋；放置位置／室溫 \quad 1', r'Any one: material and wall thickness of the mugs; whether lids are used; position or room temperature \quad 1', '1')],
    **figs(fig_mugs)))

kB, kS, T0, Ta = 0.045, 0.025, 80, 25
fB, fS = cool(T0, Ta, kB), cool(T0, Ta, kS)
r10 = (T0 - fB(10)) / 10


def g_cans(L):
    yl = r'溫度 / °C' if L == 'zh' else r'temperature / °C'
    xl = r'時間 / min' if L == 'zh' else r'time / min'
    return graph(0, 30, 2, 20, 80, 5, xl, yl,
                 [(samp(fB, 0, 30), 'thick', 'X', (24, fB(24)), 'below left'),
                  (samp(fS, 0, 30), 'thick,dashed', 'Y', (24, fS(24)), 'above right')], c=0.45, xt=1, yt=2)


Q.append(sq(2,
    r'一個啞黑罐和一個光亮罐盛有相同質量的 80 °C 熱水，放在 25 °C 的房間內冷卻。圖示兩罐水溫隨時間的變化，曲線 X 和 Y 分別代表其中一個罐。',
    r'A dull black can and a shiny can contain the same mass of hot water at 80 °C and cool in a room at 25 °C. The graph shows how the water temperatures change with time. Curves X and Y each represent one of the cans.',
    [P(1, 2, r'哪一條曲線代表啞黑罐？說明原因。', r'Which curve represents the dull black can? Give a reason.',
       r'X；它冷卻得較快，因為啞黑表面是較好的發射體 \quad 1', r'X; it cools faster because a dull black surface is a better emitter \quad 1', '1'),
     P(2, 2, r'由圖求 X 在首 10 分鐘內的平均冷卻率（°C min$^{-1}$）。', r'Using the graph, find the average rate of cooling of X in the first 10 minutes (in °C min$^{-1}$).',
       r'10 min 時 $\approx %s$ °C \quad 1M\\平均冷卻率 $=\dfrac{80-%s}{10}\approx %s$ °C min$^{-1}$（1.8–2.2） \quad 1A' % (sf(fB(10), 2), sf(fB(10), 2), sf(r10, 2)),
       r'At 10 min, $\approx %s$ °C \quad 1M\\Average rate $=\dfrac{80-%s}{10}\approx %s$ °C min$^{-1}$ (1.8–2.2) \quad 1A' % (sf(fB(10), 2), sf(fB(10), 2), sf(r10, 2)), '1M+1A'),
     P(2, 3, r'解釋為何兩條曲線都越來越平。', r'Explain why both curves become less and less steep.',
       r'水溫下降，與房間的溫度差越來越小 \quad 1\\溫度差越小，散熱的速率越低，所以溫度下降得越來越慢 \quad 1',
       r'As the water cools, the temperature difference with the room becomes smaller \quad 1\\The smaller the difference, the lower the rate of heat loss, so the temperature falls more and more slowly \quad 1', '1+1')],
    fig_zh=g_cans('zh'), fig_en=g_cans('en')))

Q.append(sq(3,
    r'一名學生想研究「物體的表面面積會否影響它以輻射散失能量的快慢」。她可以使用：兩塊相同厚度、相同物料的啞黑色金屬板（一塊面積是另一塊的兩倍）、一個焗爐、溫度感應器及數據記錄器、軟木墊。',
    r'A student wants to find out whether the surface area of an object affects how fast it loses energy by radiation. She is given two dull black metal plates of the same material and thickness (one with twice the area of the other), an oven, temperature sensors with a data logger, and cork mats.',
    [P(3, 5, r'描述她應如何進行實驗。', r'Describe how she should carry out the experiment.',
       r'把兩塊板放進焗爐加熱至相同溫度 \quad 1\\取出後放在軟木墊上（同一房間，避免風吹），各接上溫度感應器 \quad 1\\用數據記錄器記錄兩塊板的溫度隨時間的變化，比較冷卻快慢 \quad 1',
       r'Heat both plates in the oven to the same temperature \quad 1\\Take them out and put them on cork mats (in the same room, away from draughts), each with a temperature sensor attached \quad 1\\Use the data logger to record how the temperature of each plate changes with time and compare the cooling \quad 1', '1+1+1'),
     P(1, 2, r'為何要把板放在軟木墊上？', r'Why should the plates be placed on cork mats?',
       r'軟木是不良導體，減少經傳導散失到枱面的熱 \quad 1', r'Cork is a poor conductor, which reduces heat loss by conduction to the bench \quad 1', '1'),
     P(2, 3, r'較大的板以輻射散失能量的速率較高，但兩塊板的溫度可能下降得差不多快。解釋原因。', r'The larger plate loses energy by radiation at a higher rate, yet the temperatures of the two plates may fall at about the same rate. Explain why.',
       r'較大的板質量也是較小的兩倍 \quad 1\\要散失兩倍的能量才下降相同溫度，所以應比較每秒散失的能量，而不只是溫度下降 \quad 1',
       r'The larger plate also has twice the mass \quad 1\\It must lose twice as much energy for the same fall in temperature, so the energy lost per second, not just the temperature fall, should be compared \quad 1', '1+1')]))

dist = [10, 20, 30, 40, 50]
rd = [72, 38, 52, 14, 9]
Q.append(sq(2,
    r'一名學生把紅外線探測器放在萊斯利立方體的啞黑色面前不同距離處，記錄電錶的讀數，結果如下表。',
    r"A student places an infrared detector at different distances in front of the dull black face of a Leslie's cube and records the meter readings. The results are shown in the table.",
    [P(1, 2, r'描述讀數與距離的關係（略去異常讀數）。', r'Describe how the reading varies with the distance (ignore any anomalous reading).',
       r'距離越大，讀數越小 \quad 1', r'The larger the distance, the smaller the reading \quad 1', '1'),
     P(2, 3, r'指出異常讀數，並提出一個可能的原因。', r'Identify the anomalous reading and suggest a possible cause.',
       r'30 cm 時的讀數 %d \quad 1\\任何一項：學生站在探測器前方，身體的輻射被探測到；探測器對準了另一個面或熱源；讀數未穩定 \quad 1' % rd[2],
       r'The reading %d at 30 cm \quad 1\\Any one: the student stood in front of the detector and his body’s radiation was detected; the detector faced another face or heat source; the reading was not yet steady \quad 1' % rd[2], '1+1'),
     P(1, 2, r'根據結果，說明比較四個面時為何必須保持距離相同。', r'Using the results, explain why the distance must be kept the same when comparing the four faces.',
       r'讀數受距離影響很大，距離不同便不能分辨讀數的分別是否由表面造成 \quad 1',
       r'The reading depends strongly on distance, so if the distances differed we could not tell whether a difference was caused by the surface \quad 1', '1')],
    **tfigs([['距離 / cm'] + ['%d' % v for v in dist], ['讀數'] + ['%d' % v for v in rd]],
            [['distance / cm'] + ['%d' % v for v in dist], ['reading'] + ['%d' % v for v in rd]], hw=2.4, cw=1.1)))

carB = [31, 49, 58, 62]
carW = [31, 39, 43, 45]
Q.append(sq(1,
    r'一輛黑色汽車和一輛白色汽車並排停泊在陽光下。下表顯示兩車車廂內的溫度。',
    r'A black car and a white car are parked side by side in sunlight. The table shows the temperatures inside the two cars.',
    [P(1, 1, r'一小時後，兩車車廂內的溫度相差多少？', r'What is the difference between the temperatures inside the two cars after one hour?',
       r'$%d-%d=%d$ °C \quad 1' % (carB[-1], carW[-1], carB[-1] - carW[-1]), r'$%d-%d=%d$ °C \quad 1' % (carB[-1], carW[-1], carB[-1] - carW[-1]), '1'),
     P(2, 3, r'解釋為何黑色汽車的車廂較熱。', r'Explain why the black car becomes hotter inside.',
       r'黑色表面是較好的輻射吸收體 \quad 1\\車身每秒吸收較多太陽輻射，再傳到車廂 \quad 1',
       r'A black surface is a better absorber of radiation \quad 1\\The body absorbs more solar radiation per second and passes it to the inside \quad 1', '1+1'),
     P(1, 2, r'司機在擋風玻璃後放一塊遮陽板。遮陽板應用哪一種表面？', r'A driver puts a sunshade behind the windscreen. What kind of surface should the sunshade have?',
       r'光亮銀色（反射太陽輻射） \quad 1', r'Shiny silver (to reflect solar radiation) \quad 1', '1')],
    **tfigs([['時間 / min', '0', '20', '40', '60'], ['黑色汽車 / °C'] + ['%d' % v for v in carB], ['白色汽車 / °C'] + ['%d' % v for v in carW]],
            [['time / min', '0', '20', '40', '60'], ['black car / °C'] + ['%d' % v for v in carB], ['white car / °C'] + ['%d' % v for v in carW]],
            hw=3.0, cw=1.1)))

Q.append(sq(2,
    r'一名學生把手放在一個熱電熨斗底板旁邊約 3 cm 處（不在熨斗上方），感到溫暖。',
    r'A student holds his hand about 3 cm to the side of the hot base of an electric iron (not above it) and feels warm.',
    [P(1, 2, r'寫出能量主要以哪一種方式傳到手。為何不是對流？', r'Name the main mode by which energy reaches the hand. Why is it not convection?',
       r'輻射；受熱的空氣向上升，不會流向旁邊的手 \quad 1', r'Radiation; heated air rises and does not flow sideways to the hand \quad 1', '1'),
     P(2, 3, r'他在手與熨斗之間放一塊光亮的鋁片，手不再感到那麼溫暖。解釋原因。', r'He places a shiny aluminium sheet between his hand and the iron, and his hand no longer feels so warm. Explain why.',
       r'光亮的鋁片把大部分紅外輻射反射回熨斗 \quad 1\\鋁片吸收及發射的輻射都很少，到達手的輻射減少 \quad 1',
       r'The shiny sheet reflects most of the infrared radiation back towards the iron \quad 1\\It absorbs and emits very little radiation, so less radiation reaches the hand \quad 1', '1+1'),
     P(1, 2, r'若改用一塊同樣大小、塗上啞黑色的鋁片，一段時間後手會感到較暖還是較冷（與光亮鋁片比較）？', r'If a dull black aluminium sheet of the same size is used instead, will the hand feel warmer or cooler after a while (compared with the shiny sheet)?',
       r'較暖（黑片吸收較多輻射而變熱，再向手發射較多輻射） \quad 1', r'Warmer (the black sheet absorbs more radiation, gets hotter and emits more towards the hand) \quad 1', '1')]))

# =====================================================================
# 輻射（rad）S × 7
# =====================================================================
Ph, tm = 800, 45
Eh = Ph * tm * 60
Q.append(s(1, 2, 3,
    r'一個 %d W 的輻射式暖爐開動了 %d 分鐘。計算它在這段時間內輸出的能量，答案以 MJ 表示。' % (Ph, tm),
    r'An %d W radiant heater is switched on for %d minutes. Calculate the energy it gives out in this time, in MJ.' % (Ph, tm),
    r'$E=Pt=%d\times(%d\times60)$ \quad 1M\\$=%s$ J $=%s$ MJ \quad 1A' % (Ph, tm, sci(Eh, 3), sf(Eh / 1e6, 3)),
    r'$E=Pt=%d\times(%d\times60)$ \quad 1M\\$=%s$ J $=%s$ MJ \quad 1A' % (Ph, tm, sci(Eh, 3), sf(Eh / 1e6, 3))))

a0, a1, tmin = 24.0, 37.5, 15
Q.append(s(1, 2, 3,
    r'一個放在陽光下的啞黑罐內的水溫在 %d 分鐘內由 %s °C 升至 %s °C。求水溫上升的平均速率，答案以 °C min$^{-1}$ 表示。' % (tmin, sf(a0, 3), sf(a1, 3)),
    r'The temperature of the water in a dull black can in sunlight rises from %s °C to %s °C in %d minutes. Find the average rate of temperature rise in °C min$^{-1}$.' % (sf(a0, 3), sf(a1, 3), tmin),
    r'速率 $=\dfrac{%s-%s}{%d}$ \quad 1M\\$=%s$ °C min$^{-1}$ \quad 1A' % (sf(a1, 3), sf(a0, 3), tmin, sf((a1 - a0) / tmin, 2)),
    r'Rate $=\dfrac{%s-%s}{%d}$ \quad 1M\\$=%s$ °C min$^{-1}$ \quad 1A' % (sf(a1, 3), sf(a0, 3), tmin, sf((a1 - a0) / tmin, 2))))

dB, dS = 13.5, 6.0
Q.append(s(2, 2, 3,
    r'兩個相同的罐盛有相同質量的水，放在陽光下 15 分鐘。啞黑罐的水溫上升了 %s °C，光亮罐的水溫上升了 %s °C。啞黑罐的平均升溫速率是光亮罐的多少倍？若光亮罐的水每秒吸收 %s J 的能量，估計啞黑罐的水每秒吸收多少能量。（假設兩罐散失的熱可略去不計。）' % (sf(dB, 3), sf(dS, 2), sf(1.6, 2)),
    r'Two identical cans contain the same mass of water and are left in sunlight for 15 minutes. The water in the dull black can rises by %s °C and that in the shiny can by %s °C. How many times the shiny can’s average rate of rise is the black can’s? If the water in the shiny can absorbs %s J per second, estimate the energy absorbed per second by the water in the black can. (Assume heat losses from the cans are negligible.)' % (sf(dB, 3), sf(dS, 2), sf(1.6, 2)),
    r'倍數 $=\dfrac{%s}{%s}=%s$ \quad 1A\\每秒吸收 $=%s\times%s=%s$ J \quad 1A' % (sf(dB, 3), sf(dS, 2), sf(dB / dS, 3), sf(dB / dS, 3), sf(1.6, 2), sf(dB / dS * 1.6, 2)),
    r'Ratio $=\dfrac{%s}{%s}=%s$ \quad 1A\\Energy per second $=%s\times%s=%s$ J \quad 1A' % (sf(dB, 3), sf(dS, 2), sf(dB / dS, 3), sf(dB / dS, 3), sf(1.6, 2), sf(dB / dS * 1.6, 2))))

I, Ac, ab = 900, 2.0, 0.85
Esol = I * Ac * ab * 3600
Q.append(s(2, 3, 4,
    r'陽光照射在一塊太陽能熱水器的啞黑色吸熱板上，每 1 m$^2$ 每秒接收 %d J 的能量。吸熱板面積為 %s m$^2$，吸收所接收能量的 %d%%。計算吸熱板在 1 小時內吸收的能量。' % (I, sf(Ac, 2), round(ab * 100)),
    r'Sunlight falls on the dull black absorber panel of a solar water heater, delivering %d J per second to each 1 m$^2$. The panel has an area of %s m$^2$ and absorbs %d%% of the energy it receives. Calculate the energy absorbed by the panel in 1 hour.' % (I, sf(Ac, 2), round(ab * 100)),
    r'每秒接收 $=%d\times%s=%d$ J \quad 1M\\每秒吸收 $=%d\times%s=%d$ W \quad 1M\\$E=%d\times3600=%s$ J \quad 1A' % (I, sf(Ac, 2), I * Ac, I * Ac, sf(ab, 2), I * Ac * ab, I * Ac * ab, sci(Esol, 3)),
    r'Received per second $=%d\times%s=%d$ J \quad 1M\\Absorbed per second $=%d\times%s=%d$ W \quad 1M\\$E=%d\times3600=%s$ J \quad 1A' % (I, sf(Ac, 2), I * Ac, I * Ac, sf(ab, 2), I * Ac * ab, I * Ac * ab, sci(Esol, 3))))

rB, PB, rS = 52, 0.26, 7
PS = PB * rS / rB
Q.append(s(2, 3, 4,
    r'紅外線探測器的讀數與它每秒接收的輻射能量成正比。對着萊斯利立方體的啞黑色面時讀數為 %d，相當於每秒接收 %s J；對着光亮銀色面時（距離相同）讀數為 %d。計算探測器在 2 分鐘內從光亮銀色面接收的能量。' % (rB, sf(PB, 2), rS),
    r"The reading of an infrared detector is directly proportional to the radiation energy it receives per second. Facing the dull black face of a Leslie's cube, the reading is %d, which corresponds to %s J per second. Facing the shiny silver face (at the same distance), the reading is %d. Calculate the energy the detector receives from the shiny silver face in 2 minutes." % (rB, sf(PB, 2), rS),
    r'每秒接收 $=%s\times\dfrac{%d}{%d}=%s$ J \quad 1M+1A\\$E=%s\times120=%s$ J \quad 1A' % (sf(PB, 2), rS, rB, sf(PS, 3), sf(PS, 3), sf(PS * 120, 3)),
    r'Energy per second $=%s\times\dfrac{%d}{%d}=%s$ J \quad 1M+1A\\$E=%s\times120=%s$ J \quad 1A' % (sf(PB, 2), rS, rB, sf(PS, 3), sf(PS, 3), sf(PS * 120, 3))))

Psat, fg, tsun = 350, 0.08, 60
saved = Psat * (1 - fg) * tsun * 60
Q.append(s(3, 3, 4,
    r'一枚人造衛星在每圈軌道中有 %d 分鐘受陽光照射。沒有包上金色薄膜時，它每秒吸收 %d J 的太陽輻射；包上光亮的金色薄膜後，吸收的能量只有原來的 %d%%。計算包上薄膜後，每圈軌道少吸收多少能量。' % (tsun, Psat, round(fg * 100)),
    r'A satellite is in sunlight for %d minutes in each orbit. Without a gold film it absorbs %d J of solar radiation per second; with a shiny gold film it absorbs only %d%% of this. Calculate how much less energy it absorbs in each orbit with the film.' % (tsun, Psat, round(fg * 100)),
    r'每秒少吸收 $=%d\times(1-%s)=%s$ W \quad 1M\\時間 $=%d\times60=%d$ s \quad 1M\\少吸收 $=%s\times%d=%s$ J \quad 1A' % (Psat, sf(fg, 1), sf(Psat * (1 - fg), 3), tsun, tsun * 60, sf(Psat * (1 - fg), 3), tsun * 60, sci(saved, 3)),
    r'Reduction per second $=%d\times(1-%s)=%s$ W \quad 1M\\Time $=%d\times60=%d$ s \quad 1M\\Energy saved $=%s\times%d=%s$ J \quad 1A' % (Psat, sf(fg, 1), sf(Psat * (1 - fg), 3), tsun, tsun * 60, sf(Psat * (1 - fg), 3), tsun * 60, sci(saved, 3))))

Pk, red, hk = 380, 0.12, 8
dE = Pk * red * hk * 3600
Q.append(s(3, 3, 4,
    r'一塊漆上啞黑色的散熱板以 %d W 的速率發射輻射。若改漆成光滑的白色，在相同溫度下發射輻射的速率會減少 %d%%。計算改色後，散熱板在 %d 小時內以輻射發出的能量少了多少，答案以 MJ 表示。' % (Pk, round(red * 100), hk),
    r'A radiator panel painted dull black emits radiation at %d W. If it is repainted gloss white, the rate of emission at the same temperature falls by %d%%. Calculate how much less energy it gives out by radiation in %d hours after repainting, in MJ.' % (Pk, round(red * 100), hk),
    r'減少的速率 $=%d\times%s=%s$ W \quad 1M\\$\Delta E=%s\times%d\times3600$ \quad 1M\\$=%s$ J $=%s$ MJ \quad 1A' % (Pk, sf(red, 2), sf(Pk * red, 3), sf(Pk * red, 3), hk, sci(dE, 3), sf(dE / 1e6, 3)),
    r'Reduction in rate $=%d\times%s=%s$ W \quad 1M\\$\Delta E=%s\times%d\times3600$ \quad 1M\\$=%s$ J $=%s$ MJ \quad 1A' % (Pk, sf(red, 2), sf(Pk * red, 3), sf(Pk * red, 3), hk, sci(dE, 3), sf(dE / 1e6, 3))))

# =====================================================================
# 傳熱率與能量計算（rate）MC × 16
# =====================================================================
T = 'rate'

P1, t1 = 2000, 5
Q.append(mc(1,
    r'一個 2.0 kW 的電暖爐開動了 %d 分鐘。它輸出了多少能量？' % t1,
    r'A 2.0 kW electric heater is switched on for %d minutes. How much energy does it give out?' % t1,
    '%s kJ' % sf(P1 * t1 * 60 / 1000, 3), ['%s kJ' % sf(P1 * t1 / 1000, 2), '%s J' % sf(P1 * t1, 3), '%s kJ' % sf(P1 * t1 * 60, 3)], 'A',
    r'$E=Pt=2000\times(%d\times60)=%s$ J $=%s$ kJ。B 沒有把分鐘換成秒；C 同樣漏了換算，並以 J 表示；D 把 kW 當作 W 再換算為 kJ，大了 1000 倍。' % (t1, sci(P1 * t1 * 60, 2), sf(P1 * t1 * 60 / 1000, 3)),
    r'$E=Pt=2000\times(%d\times60)=%s$ J $=%s$ kJ. B forgets to change minutes to seconds; C makes the same mistake and gives the answer in J; D is 1000 times too large because it mixes up kJ and J.' % (t1, sci(P1 * t1 * 60, 2), sf(P1 * t1 * 60 / 1000, 3))))

Pk2, E2 = 2000, 360e3
t2 = E2 / Pk2
Q.append(mc(1,
    r'一個 %d W 的電熱水壺要供應 %d kJ 能量才可把壺內的水煮沸。假設沒有能量散失，所需時間是多少？' % (Pk2, E2 / 1000),
    r'A %d W electric kettle must supply %d kJ of energy to boil the water in it. Assuming no energy is lost, how long does it take?' % (Pk2, E2 / 1000),
    '%d min' % (t2 / 60), ['%s s' % sf(E2 / 1000 / Pk2, 2), '%d min' % t2, '%s s' % sf(Pk2 / (E2 / 1000), 2)], 'B',
    r'$t=\dfrac{E}{P}=\dfrac{%s}{%d}=%d$ s $=%d$ min。A 沒有把 kJ 換成 J；C 把秒當作分鐘；D 把公式倒轉，用了 $P\div E$（$%d\div%d$）。' % (sci(E2, 2), Pk2, t2, t2 / 60, Pk2, E2 / 1000),
    r'$t=\dfrac{E}{P}=\dfrac{%s}{%d}=%d$ s $=%d$ min. A forgets to change kJ to J; C treats seconds as minutes; D inverts the formula and uses $P\div E$ ($%d\div%d$).' % (sci(E2, 2), Pk2, t2, t2 / 60, Pk2, E2 / 1000)))

kX, kY = math.log(2) / 6, math.log(2) / 15
fX, fY = cool(80, 20, kX), cool(80, 20, kY)


def g_rate(L, lab=('X', 'Y')):
    yl = r'溫度 / °C' if L == 'zh' else r'temperature / °C'
    xl = r'時間 / min' if L == 'zh' else r'time / min'
    return graph(0, 30, 3, 20, 80, 5, xl, yl,
                 [(samp(fX, 0, 30), 'thick', lab[0], (12, fX(12)), 'below left'),
                  (samp(fY, 0, 30), 'thick,dashed', lab[1], (21, fY(21)), 'above right')], c=0.5, xt=1, yt=2)


Q.append(mc(1,
    r'把相同質量的 80 °C 熱水倒進兩個不同的保溫杯 X 和 Y，放在同一房間內。圖示水溫隨時間的變化。以下哪一項正確？',
    r'The same mass of hot water at 80 °C is poured into two different insulated cups X and Y, which are kept in the same room. The graph shows how the water temperatures change with time. Which of the following is correct?',
    ('Y 的保溫能力較好，因為 Y 內的水冷卻得較慢', 'Y keeps the water hot better, because the water in Y cools more slowly'),
    [('X 的保溫能力較好，因為 X 的曲線較陡', 'X keeps the water hot better, because its curve is steeper'),
     ('X 的保溫能力較好，因為 X 內的水較快到達室溫', 'X keeps the water hot better, because its water reaches room temperature sooner'),
     ('兩者保溫能力相同，因為最終都會到達室溫', 'They are equally good, because both eventually reach room temperature')], 'C',
    r'曲線越平，水溫下降越慢，即每秒散失的能量越少，保溫能力越好。曲線陡表示冷卻快；較快到達室溫亦表示保溫差。',
    r'The flatter the curve, the more slowly the water cools, i.e. the less energy is lost per second, so the better the cup keeps water hot. A steep curve means fast cooling; reaching room temperature sooner also means poorer insulation.',
    fig_zh=g_rate('zh'), fig_en=g_rate('en')))

a0, a1, at = 78.0, 64.0, 7
ra = (a0 - a1) / at
Q.append(mc(2,
    r'一杯熱水在 %d 分鐘內由 %s °C 冷卻至 %s °C。在這段時間內的平均冷卻率是多少？' % (at, sf(a0, 3), sf(a1, 3)),
    r'A cup of hot water cools from %s °C to %s °C in %d minutes. What is its average rate of cooling in this time?' % (sf(a0, 3), sf(a1, 3), at),
    '%s °C min$^{-1}$' % sf(ra, 2),
    ['%s °C min$^{-1}$' % sf(a1 / at, 3), '%s °C min$^{-1}$' % sf(a0 - a1, 2), '%s °C s$^{-1}$' % sf(ra, 2)], 'D',
    r'平均冷卻率 $=\dfrac{%s-%s}{%d}=%s$ °C min$^{-1}$。A 用了最終溫度除以時間；B 只是溫度下降，沒有除以時間；C 單位錯了（應為每分鐘，不是每秒）。' % (sf(a0, 3), sf(a1, 3), at, sf(ra, 2)),
    r'Average rate $=\dfrac{%s-%s}{%d}=%s$ °C min$^{-1}$. A divides the final temperature by the time; B is only the temperature drop, not divided by time; C has the wrong unit (per minute, not per second).' % (sf(a0, 3), sf(a1, 3), at, sf(ra, 2))))

Pt5, h5 = 150, 2
E5 = Pt5 * h5 * 3600
Q.append(mc(2,
    r'一個水族箱的加熱器（%d W）一直開着，水溫保持在 26 °C 不變。在 %d 小時內，水族箱向四周散失了多少能量？' % (Pt5, h5),
    r'The %d W heater of a fish tank stays switched on and the water temperature stays constant at 26 °C. How much energy does the tank lose to the surroundings in %d hours?' % (Pt5, h5),
    '%s MJ' % sf(E5 / 1e6, 3), ['%s kJ' % sf(Pt5 * h5 * 60 / 1000, 2), '0', '%s J' % sf(Pt5 * h5, 3)], 'A',
    r'水溫不變，表示加熱器供應能量的速率等於散失的速率（%d W）。$E=%d\times%d\times3600=%s$ J $=%s$ MJ。B 只換算了分鐘；C 誤以為溫度不變便沒有能量轉移；D 沒有把小時換成秒。' % (Pt5, Pt5, h5, sci(E5, 3), sf(E5 / 1e6, 3)),
    r'The temperature is constant, so energy is supplied at the same rate as it is lost (%d W). $E=%d\times%d\times3600=%s$ J $=%s$ MJ. B converts only to minutes; C wrongly thinks no energy is transferred when the temperature is constant; D does not change hours to seconds.' % (Pt5, Pt5, h5, sci(E5, 3), sf(E5 / 1e6, 3))))

Q.append(mc(2,
    r'一杯熱咖啡放在桌上冷卻。它的溫度–時間線圖越來越平。下列哪一項是最佳的解釋？',
    r'A cup of hot coffee cools on a table. Its temperature–time graph becomes less and less steep. Which of the following is the best explanation?',
    ('咖啡與四周的溫度差越來越小，所以散熱的速率越來越低', 'The temperature difference between the coffee and the surroundings becomes smaller, so the rate of heat loss falls'),
    [('咖啡內的熱越來越少', 'The coffee contains less and less heat'),
     ('杯的導熱能力隨時間變差', 'The cup becomes a poorer conductor with time'),
     ('四周的空氣越來越熱', 'The surrounding air gets hotter and hotter')], 'B',
    r'散熱的速率隨物體與四周的溫度差減少而降低，所以溫度下降得越來越慢。A 用了「物體含有熱」的錯誤說法；C 杯的物料沒有改變；D 房間很大，室溫幾乎不變。',
    r'The rate of heat loss decreases as the temperature difference with the surroundings decreases, so the temperature falls more and more slowly. A uses the wrong idea that an object "contains heat"; C the cup material does not change; D the room is large and its temperature hardly changes.'))

Q.append(stm(2,
    r'一名學生比較兩個飯壺的保溫能力。她把熱水倒進兩個飯壺，記錄 30 分鐘內水溫的下降。以下哪些做法會令比較不公平？',
    r'A student compares how well two lunch boxes keep food hot. She pours hot water into each box and records the fall in temperature in 30 minutes. Which of the following would make the comparison unfair?',
    ['一個飯壺倒入 300 cm$^3$ 的水，另一個倒入 500 cm$^3$ 的水。', '一個飯壺放在冷氣機出風口下面。', '兩個飯壺都用同一支溫度計量度。'],
    ['300 cm$^3$ of water is poured into one box and 500 cm$^3$ into the other.', 'One box is placed under the outlet of an air-conditioner.', 'The same thermometer is used for both boxes.'],
    '12', ['1', '2', '123'], 'C',
    r'(1) 水量較少的飯壺，散失相同能量時溫度下降較多；(2) 冷風令散熱增加。兩者都會影響結果。(3) 用同一支溫度計反而可減少儀器誤差，不會令比較不公平。',
    r'(1) The box with less water falls more in temperature for the same energy lost; (2) the cold draught increases heat loss. Both affect the result. (3) Using the same thermometer actually reduces instrument error; it does not make the test unfair.'))

Q.append(mc(2,
    r'圖示兩個保溫杯 X 和 Y 內熱水的冷卻曲線。水溫由 80 °C 降至 50 °C，Y 所需的時間是 X 的多少倍？',
    r'The graph shows the cooling curves of hot water in two insulated cups X and Y. For the water to cool from 80 °C to 50 °C, how many times as long does Y take as X?',
    sf(15 / 6, 2), [sf(6 / 15, 2), '9.0', '1.5'], 'D',
    r'由圖讀得 X 需時 6 min，Y 需時 15 min。倍數 $=\dfrac{15}{6}=%s$。A 把比例倒轉；B 是兩者時間之差（min）；C 是兩者時間之差除以 X 的時間（$\dfrac{9}{6}$）。' % sf(15 / 6, 2),
    r'From the graph, X takes 6 min and Y takes 15 min. Ratio $=\dfrac{15}{6}=%s$. A inverts the ratio; B is the difference in time (in min); C divides the difference in time by the time for X ($\dfrac{9}{6}$).' % sf(15 / 6, 2),
    fig_zh=g_rate('zh'), fig_en=g_rate('en')))

P9, Tin9, To1, To2 = 2.0, 22, 10, 4
P9b = P9 * (Tin9 - To2) / (Tin9 - To1)
Q.append(mc(3,
    r'一個房間散失能量的速率與室內外的溫度差成正比。室外 %d °C 時，一個 %s kW 的暖爐剛好令室內保持在 %d °C。若室外溫度降至 %d °C，要保持室內 %d °C，暖爐的功率須為多少？' % (To1, sf(P9, 2), Tin9, To2, Tin9),
    r'The rate at which a room loses energy is directly proportional to the temperature difference between inside and outside. When it is %d °C outside, a %s kW heater just keeps the room at %d °C. If the outside temperature falls to %d °C, what power must the heater have to keep the room at %d °C?' % (To1, sf(P9, 2), Tin9, To2, Tin9),
    '%s kW' % sf(P9b, 2), ['%s kW' % sf(P9 * To1 / To2, 2), '%s kW' % sf(P9 * (Tin9 - To1) / (Tin9 - To2), 2), '%s kW' % sf(P9 * Tin9 / Tin9, 2)], 'A',
    r'溫度差由 $%d-%d=%d$ °C 增至 $%d-%d=%d$ °C。功率 $=%s\times\dfrac{%d}{%d}=%s$ kW。B 用了室外溫度之比；C 把比例倒轉；D 忽略了溫度差的改變。' % (Tin9, To1, Tin9 - To1, Tin9, To2, Tin9 - To2, sf(P9, 2), Tin9 - To2, Tin9 - To1, sf(P9b, 2)),
    r'The temperature difference rises from $%d-%d=%d$ °C to $%d-%d=%d$ °C. Power $=%s\times\dfrac{%d}{%d}=%s$ kW. B uses the ratio of outside temperatures; C inverts the ratio; D ignores the change in temperature difference.' % (Tin9, To1, Tin9 - To1, Tin9, To2, Tin9 - To2, sf(P9, 2), Tin9 - To2, Tin9 - To1, sf(P9b, 2))))

Q.append(stm(2,
    r'一個 100 W 的浸沒式加熱器放在一燒杯水中，燒杯沒有包上任何物料。開動後水溫上升，最後保持在 55 °C 不變（加熱器仍開着）。以下哪些敍述正確？',
    r'A 100 W immersion heater is placed in a beaker of water; the beaker is not wrapped. After the heater is switched on, the water temperature rises and finally stays constant at 55 °C (with the heater still on). Which of the following statements are correct?',
    ['溫度不變時，水向四周散失能量的速率是 100 W。', '溫度不變時，水不再從加熱器得到能量。', '若把燒杯包上隔熱物料，水的最終溫度會高於 55 °C。'],
    ['When the temperature is constant, the water loses energy to the surroundings at 100 W.', 'When the temperature is constant, the water no longer receives energy from the heater.', 'If the beaker is wrapped with insulating material, the final water temperature will be higher than 55 °C.'],
    '13', ['1', '12', '23'], 'B',
    r'(1) 溫度不變表示得到能量的速率等於散失的速率。(2) 錯：加熱器仍不斷供應能量，只是同時以相同速率散失。(3) 隔熱後每 1 °C 溫度差散失較少，要到更高溫度散熱才等於 100 W。',
    r'(1) A constant temperature means energy is gained and lost at the same rate. (2) is wrong: the heater still supplies energy, but it is lost at the same rate. (3) With insulation, less energy is lost per degree of temperature difference, so a higher temperature is needed before the loss reaches 100 W.'))

tt11 = [0, 2, 4, 6, 8, 10]
TT11 = [90.0, 82.0, 75.0, 74.5, 63.5, 58.5]
Q.append(mc(2,
    r'一名學生每 2 分鐘記錄一杯熱水的溫度，結果如下表。哪一個時刻的讀數最可能是異常的？',
    r'A student records the temperature of a cup of hot water every 2 minutes. The results are shown in the table. At which time is the reading most likely to be anomalous?',
    '6 min', ['2 min', '4 min', '10 min'], 'C',
    r'溫度下降應越來越慢：每 2 分鐘下降 8.0、7.0、0.5、11.0、5.0 °C。6 min 時只下降 0.5 °C，之後卻下降 11.0 °C，所以 6 min 的讀數不合趨勢（合理值約 69 °C）。',
    r'The fall should become smaller and smaller: 8.0, 7.0, 0.5, 11.0, 5.0 °C in each 2 min. At 6 min the fall is only 0.5 °C and then 11.0 °C, so the reading at 6 min does not fit the trend (a reasonable value is about 69 °C).',
    **tfigs([['時間 / min'] + ['%d' % v for v in tt11], ['溫度 / °C'] + [sf(v, 3) for v in TT11]],
            [['time / min'] + ['%d' % v for v in tt11], ['temperature / °C'] + [sf(v, 3) for v in TT11]], hw=2.8, cw=1.05)))

Q.append(mc(1,
    r'傳熱率（能量轉移率）的單位是',
    r'The unit of the rate of energy transfer is',
    'W', ['J', '°C', 'J °C$^{-1}$'], 'D',
    r'傳熱率是每秒轉移的能量，單位是 J s$^{-1}$，即 W。J 是能量的單位；°C 是溫度的單位。',
    r'The rate of energy transfer is the energy transferred per second, in J s$^{-1}$, i.e. W. J is the unit of energy; °C is the unit of temperature.'))

P13, t13, lost13 = 500, 4, 0.15
E13 = P13 * t13 * 60
Eg13 = E13 * (1 - lost13)
Q.append(mc(2,
    r'一個 %d W 的浸沒式加熱器在水中開動 %s 分鐘，其中 %d%% 的能量散失到四周。水得到多少能量？' % (P13, sf(t13, 2), round(lost13 * 100)),
    r'A %d W immersion heater is switched on in water for %s minutes, and %d%% of the energy is lost to the surroundings. How much energy does the water gain?' % (P13, sf(t13, 2), round(lost13 * 100)),
    '%s kJ' % sf(Eg13 / 1000, 3), ['%s kJ' % sf(E13 / 1000, 3), '%s kJ' % sf(E13 * lost13 / 1000, 2), '%s kJ' % sf(P13 * t13 * (1 - lost13) / 1000, 2)], 'A',
    r'總能量 $=%d\times%d=%s$ J；水得到 $%s\times%s=%s$ J $=%s$ kJ。B 沒有扣除散失的能量；C 是散失的能量；D 沒有把分鐘換成秒。' % (P13, t13 * 60, sci(E13, 3), sci(E13, 3), sf(1 - lost13, 2), sci(Eg13, 3), sf(Eg13 / 1000, 3)),
    r'Total energy $=%d\times%d=%s$ J; the water gains $%s\times%s=%s$ J $=%s$ kJ. B does not subtract the loss; C is the energy lost; D does not change minutes to seconds.' % (P13, t13 * 60, sci(E13, 3), sci(E13, 3), sf(1 - lost13, 2), sci(Eg13, 3), sf(Eg13 / 1000, 3))))

PX14, PY14, t14 = 12, 5, 10
dE14 = (PX14 - PY14) * t14 * 60
Q.append(mc(3,
    r'在 %d 分鐘內，杯 X 內的熱湯平均以 %d W 的速率散失能量，杯 Y 內的熱湯平均以 %d W 的速率散失能量。在這段時間內，X 比 Y 多散失多少能量？' % (t14, PX14, PY14),
    r'Over %d minutes, the hot soup in cup X loses energy at an average rate of %d W, and that in cup Y at %d W. How much more energy does X lose than Y in this time?' % (t14, PX14, PY14),
    '%s J' % sf(dE14, 2), ['%d J' % ((PX14 - PY14) * t14), '%s J' % sf((PX14 + PY14) * t14 * 60, 3), '%s J' % sf(PX14 / PY14 * t14 * 60, 3)], 'B',
    r'多散失的能量 $=(%d-%d)\times(%d\times60)=%s$ J。A 沒有把分鐘換成秒；C 把兩者相加；D 錯用了速率之比。' % (PX14, PY14, t14, sf(dE14, 2)),
    r'Extra energy $=(%d-%d)\times(%d\times60)=%s$ J. A does not change minutes to seconds; C adds the two rates; D wrongly uses the ratio of the rates.' % (PX14, PY14, t14, sf(dE14, 2))))

Q.append(stm(3,
    r'一名學生比較兩個保溫壺 A 和 B。A 內水的初溫是 90 °C，B 內水的初溫是 70 °C，室溫是 25 °C。10 分鐘後，A 的水溫下降了 12 °C，B 的水溫下降了 8 °C。學生得出結論：「B 的保溫能力較好。」以下哪些敍述正確？',
    r'A student compares two flasks A and B. The water in A starts at 90 °C and that in B at 70 °C; the room is at 25 °C. After 10 minutes, the water in A has fallen by 12 °C and that in B by 8 °C. The student concludes: "B keeps water hot better." Which of the following statements are correct?',
    ['A 的水與室溫的溫度差較大，即使兩壺相同，A 的水也會冷卻得較快。', '根據這些數據，不能可靠地判斷哪一個壺保溫較好。', '應讓兩壺的水由相同的初溫開始，再比較相同時間內的溫度下降。'],
    ['The water in A has a larger temperature difference with the room, so even if the flasks were identical, the water in A would cool faster.', 'From these data, we cannot reliably tell which flask keeps water hot better.', 'The water in both flasks should start at the same temperature, and the falls in the same time should then be compared.'],
    '123', ['12', '13', '3'], 'C',
    r'初溫不同：A 的溫度差是 %d °C，B 的是 %d °C，比例 $\dfrac{12}{8}=1.5$ 與 $\dfrac{%d}{%d}\approx%s$ 相近，所以兩壺的保溫能力可能差不多。(1)(2)(3) 都正確。' % (90 - 25, 70 - 25, 90 - 25, 70 - 25, sf(65 / 45, 2)),
    r'The starting temperatures differ: the temperature difference is %d °C for A and %d °C for B. The ratio $\dfrac{12}{8}=1.5$ is close to $\dfrac{%d}{%d}\approx%s$, so the flasks may be about equally good. (1), (2) and (3) are all correct.' % (90 - 25, 70 - 25, 90 - 25, 70 - 25, sf(65 / 45, 2))))

Q.append(mc(1,
    r'一名學生用溫度計和秒錶研究一杯熱水冷卻的快慢。她應計算以下哪一個量來表示冷卻率？',
    r'A student uses a thermometer and a stopwatch to study how fast a cup of hot water cools. Which quantity should she calculate to represent the rate of cooling?',
    ('每分鐘水溫的下降', 'the fall in water temperature per minute'),
    [('水的最終溫度', 'the final water temperature'),
     ('實驗所用的總時間', 'the total time of the experiment'),
     ('水的初溫與室溫之和', 'the sum of the initial water temperature and room temperature')], 'D',
    r'「率」指每單位時間的改變，所以冷卻率是每分鐘（或每秒）的溫度下降。其餘選項都不是「每單位時間」的量。',
    r'A "rate" is a change per unit time, so the rate of cooling is the fall in temperature per minute (or per second). None of the other options is a quantity per unit time.'))

# =====================================================================
# 傳熱率與能量計算（rate）SQ × 10
# =====================================================================
T = 'rate'

k1 = 0.08
f1 = cool(85, 25, k1)
r1 = (85 - f1(10)) / 10


def g_one(L):
    yl = r'溫度 / °C' if L == 'zh' else r'temperature / °C'
    xl = r'時間 / min' if L == 'zh' else r'time / min'
    return graph(0, 30, 2, 20, 90, 5, xl, yl, [(samp(f1, 0, 30), 'thick', '', None, '')], c=0.42, xt=1, yt=2)


Q.append(sq(1,
    r'把一杯 85 °C 的熱茶放在 25 °C 的房間內。圖示茶的溫度隨時間的變化。',
    r'A cup of tea at 85 °C is left in a room at 25 °C. The graph shows how the temperature of the tea changes with time.',
    [P(1, 1, r'由圖讀出 $t=10$ min 時茶的溫度。', r'Read from the graph the temperature of the tea at $t=10$ min.',
       r'約 %s °C（%d–%d °C） \quad 1' % (sf(f1(10), 2), round(f1(10)) - 1, round(f1(10)) + 1), r'About %s °C (%d–%d °C) \quad 1' % (sf(f1(10), 2), round(f1(10)) - 1, round(f1(10)) + 1), '1'),
     P(2, 2, r'計算首 10 分鐘內的平均冷卻率。', r'Calculate the average rate of cooling in the first 10 minutes.',
       r'平均冷卻率 $=\dfrac{85-%s}{10}$ \quad 1M\\$\approx%s$ °C min$^{-1}$ \quad 1A' % (sf(f1(10), 2), sf(r1, 2)),
       r'Average rate $=\dfrac{85-%s}{10}$ \quad 1M\\$\approx%s$ °C min$^{-1}$ \quad 1A' % (sf(f1(10), 2), sf(r1, 2)), '1M+1A'),
     P(1, 2, r'第 20 至 30 分鐘的平均冷卻率比首 10 分鐘的大還是小？說明原因。', r'Is the average rate of cooling from 20 to 30 minutes larger or smaller than in the first 10 minutes? Give a reason.',
       r'較小；茶與室溫的溫度差較小，散熱較慢 \quad 1', r'Smaller; the temperature difference between the tea and the room is smaller, so heat is lost more slowly \quad 1', '1')],
    fig_zh=g_one('zh'), fig_en=g_one('en')))

ins = [('泡泡膠紙', 'bubble wrap', [12.0, 12.6, 12.3]), ('鋁箔', 'aluminium foil', [17.5, 18.1, 11.2]), ('毛氈', 'felt', [9.4, 9.0, 9.2])]
mfoil = (17.5 + 18.1) / 2
Q.append(sq(2,
    r'一名學生把三個相同的燒杯分別以三種物料包裹，倒入相同體積的 80 °C 熱水，量度 15 分鐘內水溫的下降。每種物料重複三次，結果如下表。',
    r'A student wraps three identical beakers with three different materials, pours the same volume of hot water at 80 °C into each, and measures the fall in temperature in 15 minutes. Each material is tested three times. The results are shown in the table.',
    [P(1, 1, r'指出異常讀數。', r'Identify the anomalous reading.',
       r'鋁箔第 3 次的 %s °C \quad 1' % sf(11.2, 3), r'Trial 3 of aluminium foil, %s °C \quad 1' % sf(11.2, 3), '1'),
     P(2, 2, r'略去異常讀數，計算以鋁箔包裹時的平均冷卻率（°C min$^{-1}$）。', r'Ignoring the anomalous reading, calculate the average rate of cooling with aluminium foil (in °C min$^{-1}$).',
       r'平均下降 $=\dfrac{17.5+18.1}{2}=%s$ °C \quad 1M\\冷卻率 $=\dfrac{%s}{15}=%s$ °C min$^{-1}$ \quad 1A' % (sf(mfoil, 3), sf(mfoil, 3), sf(mfoil / 15, 2)),
       r'Mean fall $=\dfrac{17.5+18.1}{2}=%s$ °C \quad 1M\\Rate $=\dfrac{%s}{15}=%s$ °C min$^{-1}$ \quad 1A' % (sf(mfoil, 3), sf(mfoil, 3), sf(mfoil / 15, 2)), '1M+1A'),
     P(1, 1, r'哪一種物料保溫最好？', r'Which material keeps the water hot best?',
       r'毛氈 \quad 1', r'Felt \quad 1', '1'),
     P(1, 2, r'為何每種物料要重複做三次？', r'Why is each material tested three times?',
       r'可找出異常讀數，並取平均值令結果更可靠 \quad 1', r'To spot anomalous readings and take an average, making the result more reliable \quad 1', '1')],
    **tfigs([['物料', '第 1 次 / °C', '第 2 次 / °C', '第 3 次 / °C']] + [[a] + ['%.1f' % v for v in r] for a, b_, r in ins],
            [['material', 'trial 1 / °C', 'trial 2 / °C', 'trial 3 / °C']] + [[b_] + ['%.1f' % v for v in r] for a, b_, r in ins],
            widths=[2.9, 2.2, 2.2, 2.2])))

fH = lambda t: 20 + 28 * (1 - math.exp(-0.1 * t))


def g_heat(L):
    yl = r'溫度 / °C' if L == 'zh' else r'temperature / °C'
    xl = r'時間 / min' if L == 'zh' else r'time / min'
    return graph(0, 50, 5, 10, 60, 5, xl, yl, [(samp(fH, 0, 50), 'thick', '', None, '')], c=0.5, xt=1, yt=2,
                 extra=r'\draw[dashed,gray] (0,%.3f) -- (5,%.3f);' % ((48 - 10) / 5 * 0.5, (48 - 10) / 5 * 0.5))


E3 = 60 * 600
Q.append(sq(2,
    r'一個 60 W 的浸沒式加熱器放在一燒杯水中，燒杯外包有隔熱物料，如圖所示。開動加熱器後，水溫的變化如線圖所示，最後保持在 48 °C。',
    r'A 60 W immersion heater is placed in a beaker of water. The beaker is wrapped with insulating material, as shown. After the heater is switched on, the water temperature changes as shown in the graph and finally stays at 48 °C.',
    [P(2, 3, r'解釋為何水溫最後保持不變，雖然加熱器仍然開着。', r'Explain why the water temperature finally stays constant although the heater is still on.',
       r'水溫越高，向四周散失能量的速率越高 \quad 1\\到 48 °C 時散失的速率等於加熱器供應的速率（60 W），淨得能量為零 \quad 1',
       r'The hotter the water, the faster it loses energy to the surroundings \quad 1\\At 48 °C the rate of loss equals the rate of supply (60 W), so there is no net gain of energy \quad 1', '1+1'),
     P(2, 2, r'計算水溫保持在 48 °C 時，10 分鐘內散失到四周的能量。', r'Calculate the energy lost to the surroundings in 10 minutes while the temperature stays at 48 °C.',
       r'$E=60\times(10\times60)$ \quad 1M\\$=%s$ J \quad 1A' % sci(E3, 2), r'$E=60\times(10\times60)$ \quad 1M\\$=%s$ J \quad 1A' % sci(E3, 2), '1M+1A'),
     P(2, 3, r'若在燒杯上加一個蓋再重做實驗，最終溫度會有甚麼改變？解釋你的答案。', r'If a lid is put on the beaker and the experiment is repeated, how will the final temperature change? Explain your answer.',
       r'最終溫度較高 \quad 1\\蓋子減少經水面的對流及蒸發散熱，要到較高溫度散熱速率才等於 60 W \quad 1',
       r'The final temperature is higher \quad 1\\The lid reduces heat loss from the surface by convection and evaporation, so a higher temperature is needed before the rate of loss reaches 60 W \quad 1', '1+1')],
    fig_zh=fig_heater('zh'), fig_en=fig_heater('en')))
Q[-1]['parts'][0]['fig_zh'] = g_heat('zh')
Q[-1]['parts'][0]['fig_en'] = g_heat('en')

Pk4, Ek4 = 2200, 330e3
tk4 = Ek4 / Pk4
Q.append(sq(1,
    r'一個 %d W 的電熱水壺要供應 %d kJ 能量給壺內的水，水才會沸騰。' % (Pk4, Ek4 / 1000),
    r'A %d W electric kettle must supply %d kJ of energy to the water in it before the water boils.' % (Pk4, Ek4 / 1000),
    [P(2, 2, r'假設沒有能量散失，計算把水煮沸所需的時間。', r'Assuming no energy is lost, calculate the time needed to boil the water.',
       r'$t=\dfrac{E}{P}=\dfrac{%s}{%d}$ \quad 1M\\$=%d$ s \quad 1A' % (sci(Ek4, 2), Pk4, tk4),
       r'$t=\dfrac{E}{P}=\dfrac{%s}{%d}$ \quad 1M\\$=%d$ s \quad 1A' % (sci(Ek4, 2), Pk4, tk4), '1M+1A'),
     P(1, 2, r'實際所需時間比 (a) 的答案長。寫出一個原因。', r'The actual time is longer than the answer to (a). Give one reason.',
       r'部分能量用來加熱水壺本身，或散失到四周空氣 \quad 1', r'Some energy is used to heat the kettle itself or is lost to the surrounding air \quad 1', '1'),
     P(1, 2, r'提出一個方法縮短煮沸時間（不改用另一個水壺）。', r'Suggest one way to shorten the boiling time (without using another kettle).',
       r'任何一項：蓋上蓋；只煮所需份量的水；用預熱過的水 \quad 1', r'Any one: keep the lid on; boil only the water needed; start with warmer water \quad 1', '1')]))

Q.append(sq(2,
    r'一名學生比較兩個飯壺 A 和 B 的保溫能力。她把熱水倒進飯壺，30 分鐘後再量度水溫，結果如下表。室溫是 25 °C。她得出結論：「B 的保溫能力較好，因為 B 的水溫下降較少。」',
    r'A student compares how well two lunch boxes A and B keep food hot. She pours hot water into each and measures the temperature again after 30 minutes. The results are shown in the table. The room is at 25 °C. She concludes: "B is better because its water temperature fell less."',
    [P(2, 2, r'計算每個飯壺在 30 分鐘內的平均冷卻率。', r'Calculate the average rate of cooling for each lunch box over the 30 minutes.',
       r'A：$\dfrac{75-55}{30}=%s$ °C min$^{-1}$ \quad 1A\\B：$\dfrac{60-46}{30}=%s$ °C min$^{-1}$ \quad 1A' % (sf(20 / 30, 2), sf(14 / 30, 2)),
       r'A: $\dfrac{75-55}{30}=%s$ °C min$^{-1}$ \quad 1A\\B: $\dfrac{60-46}{30}=%s$ °C min$^{-1}$ \quad 1A' % (sf(20 / 30, 2), sf(14 / 30, 2)), '1A+1A'),
     P(2, 3, r'解釋為何她的結論不可靠。', r'Explain why her conclusion is not reliable.',
       r'兩個飯壺的初溫不同 \quad 1\\A 的水與室溫的溫度差較大，即使兩個飯壺相同，A 也會冷卻得較快 \quad 1',
       r'The starting temperatures are different \quad 1\\The water in A has a larger temperature difference with the room, so A would cool faster even if the boxes were identical \quad 1', '1+1'),
     P(1, 2, r'提出一項改善方法。', r'Suggest one improvement.',
       r'兩個飯壺倒入相同體積、相同初溫的熱水，再比較相同時間內的溫度下降 \quad 1', r'Pour the same volume of water at the same starting temperature into both and compare the falls in the same time \quad 1', '1')],
    **tfigs([['飯壺', '初溫 / °C', '30 min 後 / °C'], ['A', '75', '55'], ['B', '60', '46']],
            [['lunch box', 'initial / °C', 'after 30 min / °C'], ['A', '75', '55'], ['B', '60', '46']], widths=[2.2, 2.6, 3.4])))

Q.append(sq(3,
    r'一間公司要為冬季外套選擇內層物料，有物料 M 和 N 可供選擇。你可以使用：兩個相同的熱水袋、熱水、溫度感應器及數據記錄器、量筒，以及足夠的 M 和 N。',
    r'A company must choose an inner material for a winter jacket from materials M and N. You are given two identical hot-water bottles, hot water, temperature sensors with a data logger, a measuring cylinder and plenty of M and N.',
    [P(4, 6, r'描述一個實驗比較 M 和 N 的保溫能力。須寫出步驟、要量度的量及如何判斷結果。', r'Describe an experiment to compare how well M and N keep things warm. Give the steps, the quantities to be measured and how to judge the result.',
       r'用量筒把相同體積、相同初溫的熱水倒進兩個熱水袋 \quad 1\\分別以相同厚度的 M 和 N 包裹，每個熱水袋插入溫度感應器 \quad 1\\放在同一處（相同室溫，沒有風），用數據記錄器記錄溫度隨時間的變化 \quad 1\\在相同時間內溫度下降較少（冷卻曲線較平）的物料保溫較好 \quad 1',
       r'Use the measuring cylinder to put the same volume of hot water at the same temperature into both bottles \quad 1\\Wrap them with the same thickness of M and N, with a temperature sensor in each bottle \quad 1\\Keep them in the same place (same room temperature, no draught) and record the temperature against time with the data logger \quad 1\\The material with the smaller fall in the same time (flatter cooling curve) is the better insulator \quad 1', '1+1+1+1'),
     P(1, 2, r'為何用數據記錄器比用溫度計和秒錶好？', r'Why is a data logger better than a thermometer and a stopwatch?',
       r'可同時、連續及準確地記錄兩者的溫度，避免讀數時的人為誤差 \quad 1', r'It records both temperatures simultaneously, continuously and accurately, avoiding human reading errors \quad 1', '1'),
     P(2, 3, r'外套的物料要在人體約 34 °C 的皮膚溫度下使用。學生建議改用 90 °C 的水，令溫度下降較明顯。評論這建議。', r'The jacket will be used against skin at about 34 °C. A student suggests using water at 90 °C instead to make the temperature fall more obvious. Comment on this suggestion.',
       r'較高溫度令溫度差較大，結果較易分辨 \quad 1\\但不能反映實際使用時的情況（溫度差較小時，對流／輻射的影響比例可能不同），所以最好也在接近 34 °C 時比較 \quad 1',
       r'A higher temperature gives a larger temperature difference, so the results are easier to tell apart \quad 1\\But it does not match real use (at small temperature differences the relative effects of convection and radiation may differ), so a test near 34 °C is also desirable \quad 1', '1+1')]))

kL, kN = -math.log(0.6) / 12, -math.log(0.6) / 6
fL, fN = cool(70, 20, kL), cool(70, 20, kN)


def g_lid(L):
    yl = r'溫度 / °C' if L == 'zh' else r'temperature / °C'
    xl = r'時間 / min' if L == 'zh' else r'time / min'
    lab = ('有蓋', '沒有蓋') if L == 'zh' else ('with lid', 'without lid')
    return graph(0, 24, 2, 20, 70, 5, xl, yl,
                 [(samp(fL, 0, 24), 'thick', lab[0], (18, fL(18)), 'above right'),
                  (samp(fN, 0, 24), 'thick,dashed', lab[1], (12, fN(12)), 'below left')], c=0.5, xt=1, yt=2)


Q.append(sq(2,
    r'兩個相同的燒杯盛有相同體積的 70 °C 熱水，其中一個加上蓋。圖示兩杯水溫隨時間的變化。',
    r'Two identical beakers contain the same volume of hot water at 70 °C. One of them has a lid. The graph shows how the water temperatures change with time.',
    [P(2, 2, r'由圖讀出每杯水由 70 °C 降至 50 °C 所需的時間。', r'Read from the graph the time for each to cool from 70 °C to 50 °C.',
       r'有蓋：12 min \quad 1\\沒有蓋：6 min \quad 1', r'With lid: 12 min \quad 1\\Without lid: 6 min \quad 1', '1+1'),
     P(2, 3, r'解釋為何有蓋的燒杯冷卻得較慢。', r'Explain why the beaker with a lid cools more slowly.',
       r'蓋子阻止水面的熱空氣上升離開，減少對流散熱 \quad 1\\亦減少蒸發散熱 \quad 1',
       r'The lid stops warm air above the water rising away, reducing heat loss by convection \quad 1\\It also reduces heat loss by evaporation \quad 1', '1+1'),
     P(1, 2, r'寫出一個在這實驗中須保持相同的變量（題目已提及的除外）。', r'State one variable that must be kept the same in this experiment (other than those already mentioned).',
       r'任何一項：室溫；燒杯放置的位置；燒杯下的墊 \quad 1', r'Any one: room temperature; position of the beakers; the mat under each beaker \quad 1', '1')],
    fig_zh=g_lid('zh'), fig_en=g_lid('en')))

Ploss, Pheat = 2400, 3000
Eday = Ploss * 24 * 3600
Q.append(sq(1,
    r'在一個寒冷的日子，一間屋以平均 %s kW 的速率向室外散失能量，屋內溫度保持不變。' % sf(Ploss / 1000, 2),
    r'On a cold day, a house loses energy to the outside at an average rate of %s kW, and the temperature inside stays constant.' % sf(Ploss / 1000, 2),
    [P(1, 1, r'暖爐每秒須平均供應多少能量？', r'On average, how much energy must the heaters supply per second?',
       r'%d J（%s kW） \quad 1' % (Ploss, sf(Ploss / 1000, 2)), r'%d J (%s kW) \quad 1' % (Ploss, sf(Ploss / 1000, 2)), '1'),
     P(2, 2, r'計算一天（24 小時）內散失的能量，答案以 MJ 表示。', r'Calculate the energy lost in one day (24 hours), in MJ.',
       r'$E=%d\times24\times3600$ \quad 1M\\$=%s$ J $=%s$ MJ \quad 1A' % (Ploss, sci(Eday, 3), sf(Eday / 1e6, 3)),
       r'$E=%d\times24\times3600$ \quad 1M\\$=%s$ J $=%s$ MJ \quad 1A' % (Ploss, sci(Eday, 3), sf(Eday / 1e6, 3)), '1M+1A'),
     P(1, 2, r'屋內只有一個 %s kW 的暖爐，由恆溫器控制開關。它開着的時間佔總時間的百分之幾？' % sf(Pheat / 1000, 2), r'The house has a single %s kW heater switched on and off by a thermostat. For what percentage of the time is it on?' % sf(Pheat / 1000, 2),
       r'$\dfrac{%s}{%s}\times100\%%=%d\%%$ \quad 1' % (sf(Ploss / 1000, 2), sf(Pheat / 1000, 2), round(Ploss / Pheat * 100)), r'$\dfrac{%s}{%s}\times100\%%=%d\%%$ \quad 1' % (sf(Ploss / 1000, 2), sf(Pheat / 1000, 2), round(Ploss / Pheat * 100)), '1')]))

Pa9, Tw9, Tr9 = 30, 50, 20
k9 = Pa9 / (Tw9 - Tr9)
Pb9 = k9 * (80 - Tr9)
Tc9 = Tr9 + Pa9 / (k9 / 2)
Q.append(sq(3,
    r'一個 %d W 的加熱器令一缸水的溫度保持在 %d °C，室溫是 %d °C。水缸散失能量的速率與水溫和室溫的溫度差成正比。' % (Pa9, Tw9, Tr9),
    r'A %d W heater keeps a tank of water at %d °C. The room is at %d °C. The rate at which the tank loses energy is directly proportional to the temperature difference between the water and the room.' % (Pa9, Tw9, Tr9),
    [P(1, 2, r'水缸每 1 °C 溫度差散失能量的速率是多少？', r'At what rate does the tank lose energy for each 1 °C of temperature difference?',
       r'$\dfrac{%d}{%d-%d}=%s$ W °C$^{-1}$ \quad 1' % (Pa9, Tw9, Tr9, sf(k9, 2)), r'$\dfrac{%d}{%d-%d}=%s$ W °C$^{-1}$ \quad 1' % (Pa9, Tw9, Tr9, sf(k9, 2)), '1'),
     P(2, 2, r'要令水溫保持在 80 °C，加熱器的功率須為多少？', r'What heater power is needed to keep the water at 80 °C?',
       r'$P=%s\times(80-%d)$ \quad 1M\\$=%d$ W \quad 1A' % (sf(k9, 2), Tr9, Pb9), r'$P=%s\times(80-%d)$ \quad 1M\\$=%d$ W \quad 1A' % (sf(k9, 2), Tr9, Pb9), '1M+1A'),
     P(2, 3, r'水缸包上隔熱物料後，每 1 °C 溫度差散失能量的速率減半。若仍用原來的 %d W 加熱器，水溫最終會保持在多少？' % Pa9, r'After the tank is wrapped with insulating material, the rate of loss for each 1 °C of temperature difference is halved. If the original %d W heater is still used, at what temperature will the water finally stay?' % Pa9,
       r'溫度差 $=\dfrac{%d}{%s}=%d$ °C \quad 1M\\最終溫度 $=%d+%d=%d$ °C \quad 1A' % (Pa9, sf(k9 / 2, 2), Tc9 - Tr9, Tr9, Tc9 - Tr9, Tc9),
       r'Temperature difference $=\dfrac{%d}{%s}=%d$ °C \quad 1M\\Final temperature $=%d+%d=%d$ °C \quad 1A' % (Pa9, sf(k9 / 2, 2), Tc9 - Tr9, Tr9, Tc9 - Tr9, Tc9), '1M+1A'),
     P(1, 2, r'解釋為何在 (c) 中水溫不會無限地上升。', r'Explain why in (c) the water temperature does not rise without limit.',
       r'水溫升高時散失能量的速率增加，直至等於 %d W，水溫便不再上升 \quad 1' % Pa9, r'As the water warms, the rate of loss increases until it equals %d W, and then the temperature stops rising \quad 1' % Pa9, '1')]))

t10 = [0, 2, 4, 6, 8]
T10 = [90.0, 78.0, 68.0, 60.0, 53.5]
drops = [T10[i] - T10[i + 1] for i in range(4)]
Q.append(sq(2,
    r'一名學生用溫度感應器每 2 分鐘記錄一杯熱水的溫度，室溫是 25 °C，結果如下表。',
    r'A student uses a temperature sensor to record the temperature of a cup of hot water every 2 minutes. The room is at 25 °C. The results are shown in the table.',
    [P(2, 2, r'計算每 2 分鐘的溫度下降，並描述其變化趨勢。', r'Calculate the fall in temperature in each 2-minute interval and describe the trend.',
       r'%s、%s、%s、%s °C \quad 1\\溫度下降越來越少（冷卻越來越慢） \quad 1' % tuple(sf(v, 2) for v in drops),
       r'%s, %s, %s, %s °C \quad 1\\The falls become smaller and smaller (cooling slows down) \quad 1' % tuple(sf(v, 2) for v in drops), '1+1'),
     P(2, 3, r'解釋 (a) 的趨勢。', r'Explain the trend in (a).',
       r'水溫下降，與室溫的溫度差減少 \quad 1\\散熱的速率隨溫度差減少而降低 \quad 1',
       r'As the water cools, its temperature difference with the room decreases \quad 1\\The rate of heat loss decreases as the temperature difference decreases \quad 1', '1+1'),
     P(1, 2, r'另一杯相同的水由 30 °C 開始冷卻。它在首 2 分鐘的溫度下降會比 %s °C 大還是小？' % sf(drops[0], 2), r'An identical cup of water starts cooling from 30 °C. Will its fall in the first 2 minutes be larger or smaller than %s °C?' % sf(drops[0], 2),
       r'小得多（溫度差只有 5 °C） \quad 1', r'Much smaller (the temperature difference is only 5 °C) \quad 1', '1')],
    **tfigs([['時間 / min'] + ['%d' % v for v in t10], ['溫度 / °C'] + [sf(v, 3) for v in T10]],
            [['time / min'] + ['%d' % v for v in t10], ['temperature / °C'] + [sf(v, 3) for v in T10]], hw=2.8, cw=1.1)))

# =====================================================================
# 傳熱率與能量計算（rate）S × 6
# =====================================================================
Pm, tm1 = 800, 150
Q.append(s(1, 2, 3,
    r'一部 %d W 的微波爐開動了 2 分 30 秒。計算它在這段時間內輸出的能量，答案以 kJ 表示。' % Pm,
    r'An %d W microwave oven is switched on for 2 minutes 30 seconds. Calculate the energy it gives out in this time, in kJ.' % Pm,
    r'$t=2\times60+30=%d$ s \quad 1M\\$E=%d\times%d=%s$ J $=%s$ kJ \quad 1A' % (tm1, Pm, tm1, sci(Pm * tm1, 2), sf(Pm * tm1 / 1000, 3)),
    r'$t=2\times60+30=%d$ s \quad 1M\\$E=%d\times%d=%s$ J $=%s$ kJ \quad 1A' % (tm1, Pm, tm1, sci(Pm * tm1, 2), sf(Pm * tm1 / 1000, 3))))

Es2, ts2 = 270e3, 3
Q.append(s(1, 2, 3,
    r'一個電熱器在 %d 分鐘內輸出 %d kJ 能量。求它的功率。' % (ts2, Es2 / 1000),
    r'An electric heater gives out %d kJ of energy in %d minutes. Find its power.' % (Es2 / 1000, ts2),
    r'$P=\dfrac{E}{t}=\dfrac{%s}{%d\times60}$ \quad 1M\\$=%d$ W \quad 1A' % (sci(Es2, 2), ts2, Es2 / (ts2 * 60)),
    r'$P=\dfrac{E}{t}=\dfrac{%s}{%d\times60}$ \quad 1M\\$=%d$ W \quad 1A' % (sci(Es2, 2), ts2, Es2 / (ts2 * 60))))

b0, b1, bm = 85.0, 61.0, 8.0
Q.append(s(2, 2, 3,
    r'一杯熱水在 %s 分鐘內由 %s °C 冷卻至 %s °C。求平均冷卻率，答案以 °C s$^{-1}$ 表示。' % (sf(bm, 2), sf(b0, 3), sf(b1, 3)),
    r'A cup of hot water cools from %s °C to %s °C in %s minutes. Find the average rate of cooling in °C s$^{-1}$.' % (sf(b0, 3), sf(b1, 3), sf(bm, 2)),
    r'時間 $=%s\times60=%d$ s \quad 1M\\冷卻率 $=\dfrac{%s-%s}{%d}=%s$ °C s$^{-1}$ \quad 1A' % (sf(bm, 2), bm * 60, sf(b0, 3), sf(b1, 3), bm * 60, sf((b0 - b1) / (bm * 60), 2)),
    r'Time $=%s\times60=%d$ s \quad 1M\\Rate $=\dfrac{%s-%s}{%d}=%s$ °C s$^{-1}$ \quad 1A' % (sf(bm, 2), bm * 60, sf(b0, 3), sf(b1, 3), bm * 60, sf((b0 - b1) / (bm * 60), 2))))

Ps4, ts4, ls4 = 1800, 4, 0.25
Eu4 = Ps4 * ts4 * 60 * (1 - ls4)
Q.append(s(2, 3, 4,
    r'一個 %s kW 的電熱水壺開動了 %d 分鐘，其中 %d%% 的能量散失到四周。計算水得到的能量，答案以 kJ 表示。' % (sf(Ps4 / 1000, 2), ts4, round(ls4 * 100)),
    r'A %s kW electric kettle is switched on for %d minutes, and %d%% of the energy is lost to the surroundings. Calculate the energy gained by the water, in kJ.' % (sf(Ps4 / 1000, 2), ts4, round(ls4 * 100)),
    r'總能量 $=%d\times(%d\times60)=%s$ J \quad 1M\\水得到 $=%s\times(1-%s)$ \quad 1M\\$=%s$ J $=%s$ kJ \quad 1A' % (Ps4, ts4, sci(Ps4 * ts4 * 60, 3), sci(Ps4 * ts4 * 60, 3), sf(ls4, 2), sci(Eu4, 3), sf(Eu4 / 1000, 3)),
    r'Total energy $=%d\times(%d\times60)=%s$ J \quad 1M\\Energy gained $=%s\times(1-%s)$ \quad 1M\\$=%s$ J $=%s$ kJ \quad 1A' % (Ps4, ts4, sci(Ps4 * ts4 * 60, 3), sci(Ps4 * ts4 * 60, 3), sf(ls4, 2), sci(Eu4, 3), sf(Eu4 / 1000, 3))))

Ph5, fr5 = 2000, 0.40
Pav5 = Ph5 * fr5
Q.append(s(2, 3, 4,
    r'一個 %s kW 的暖爐由恆溫器控制，令房間溫度保持不變。長時間觀察發現暖爐只有 %d%% 的時間開着。求房間散失能量的平均速率，以及每小時散失的能量。' % (sf(Ph5 / 1000, 2), round(fr5 * 100)),
    r'A %s kW heater controlled by a thermostat keeps a room at a constant temperature. Over a long time, the heater is found to be on for only %d%% of the time. Find the average rate at which the room loses energy, and the energy lost per hour.' % (sf(Ph5 / 1000, 2), round(fr5 * 100)),
    r'平均速率 $=%d\times%s=%d$ W \quad 1M+1A\\每小時 $=%d\times3600=%s$ J \quad 1A' % (Ph5, sf(fr5, 2), Pav5, Pav5, sci(Pav5 * 3600, 3)),
    r'Average rate $=%d\times%s=%d$ W \quad 1M+1A\\Per hour $=%d\times3600=%s$ J \quad 1A' % (Ph5, sf(fr5, 2), Pav5, Pav5, sci(Pav5 * 3600, 3))))

T6a, Tr6, r6a, T6b = 70, 20, 2.5, 45
r6b = r6a * (T6b - Tr6) / (T6a - Tr6)
Q.append(s(3, 3, 4,
    r'一杯熱水的冷卻率與水溫和室溫的溫度差成正比。室溫是 %d °C。水溫為 %d °C 時，冷卻率是 %s °C min$^{-1}$。估計水溫由 46 °C 降至 44 °C 所需的時間。' % (Tr6, T6a, sf(r6a, 2), ),
    r'The rate of cooling of a cup of hot water is directly proportional to the temperature difference between the water and the room. The room is at %d °C. When the water is at %d °C, the rate of cooling is %s °C min$^{-1}$. Estimate the time taken for the water to cool from 46 °C to 44 °C.' % (Tr6, T6a, sf(r6a, 2)),
    r'約 %d °C 時溫度差 $=%d-%d=%d$ °C \quad 1M\\冷卻率 $=%s\times\dfrac{%d}{%d}=%s$ °C min$^{-1}$ \quad 1M\\時間 $=\dfrac{2}{%s}=%s$ min \quad 1A' % (T6b, T6b, Tr6, T6b - Tr6, sf(r6a, 2), T6b - Tr6, T6a - Tr6, sf(r6b, 3), sf(r6b, 3), sf(2 / r6b, 2)),
    r'At about %d °C, temperature difference $=%d-%d=%d$ °C \quad 1M\\Rate $=%s\times\dfrac{%d}{%d}=%s$ °C min$^{-1}$ \quad 1M\\Time $=\dfrac{2}{%s}=%s$ min \quad 1A' % (T6b, T6b, Tr6, T6b - Tr6, sf(r6a, 2), T6b - Tr6, T6a - Tr6, sf(r6b, 3), sf(r6b, 3), sf(2 / r6b, 2))))


# =====================================================================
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
            m = sum(p['marks'] for p in q['parts'])
            assert 2 <= m <= 8 and 2 <= len(q['parts']) <= 4, (m, q['zh'][:30])
        if q['kind'] == 'S':
            assert 2 <= q['marks'] <= 3
    c = Counter((q['topic'], q['kind']) for q in Q)
    assert c == Counter({('cond', 'MC'): 17, ('cond', 'SQ'): 10, ('cond', 'S'): 7,
                         ('rad', 'MC'): 17, ('rad', 'SQ'): 10, ('rad', 'S'): 7,
                         ('rate', 'MC'): 16, ('rate', 'SQ'): 10, ('rate', 'S'): 6}), c
    d = Counter(q['diff'] for q in Q)
    assert d[1] == 30 and d[2] == 50 and d[3] == 20, d
    a = Counter(q['answer'] for q in Q if q['kind'] == 'MC')
    assert max(a.values()) - min(a.values()) <= 3, a
    # 數值重算
    assert abs(E1 - 765000) < 1e-6 and abs(Pb - 600) < 1e-9 and abs(Esave - 3.24e6) < 1e-3
    assert abs(Eg13 - 102000) < 1e-6 and abs(dE14 - 4200) < 1e-9 and abs(P9b - 3.0) < 1e-9
    assert abs(Pb9 - 60) < 1e-9 and abs(Tc9 - 80) < 1e-9 and abs(r6b - 1.25) < 1e-9
    assert abs(fX(6) - 50) < 1e-9 and abs(fY(15) - 50) < 1e-9 and abs(fL(12) - 50) < 1e-9 and abs(fN(6) - 50) < 1e-9
    return d, a


_selfcheck()
