# C6 新題 批次 C6-b5：以實驗為主（雙縫及光柵量度波長、數據表、線圖、誤差），另加雙縫與光柵綜合題
import math
import sys as _sys, os as _os; _sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
from figlib import thermometer, bulb

TOPICS = {
    'ds': {'zh': '楊氏雙縫實驗', 'en': "Young's double-slit experiment"},
    'grat': {'zh': '衍射光柵', 'en': 'Diffraction grating'},
    'exp': {'zh': '量度光波長的實驗', 'en': 'Experiments to measure wavelength'},
}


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


def deg(x):
    return math.degrees(x)


def asind(x):
    return math.degrees(math.asin(x))


def atand(x):
    return math.degrees(math.atan(x))


def sind(x):
    return math.sin(math.radians(x))


def tand(x):
    return math.tan(math.radians(x))


# ---------------- 圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round]'
END = r'\end{tikzpicture}'
LAB = {
    'zh': {'laser': '激光', 'ds': '雙縫', 'screen': '屏幕', 'grating': '衍射光柵', 'bright': '灰色部分\\\\為亮紋',
           'strip': '屏幕上的干涉條紋（灰色部分為亮紋）', 'photo': '照片上的條紋（灰色部分為亮紋）', 'lamp': '鎢絲燈泡',
           'filter': '紅色濾光片', 'not': '（不按比例）', 'gp': '方格紙（每小格 1 mm $\\times$ 1 mm；灰色部分為亮紋）',
           'prot': '量角器', 'normal': '法線', 'pos1': '位置 1', 'pos2': '位置 2'},
    'en': {'laser': 'laser', 'ds': 'double slit', 'screen': 'screen', 'grating': 'grating', 'bright': 'grey regions\\\\are bright',
           'strip': 'interference fringes on the screen (grey: bright fringes)', 'photo': 'fringes on the photograph (grey: bright fringes)',
           'lamp': 'tungsten lamp', 'filter': 'red filter', 'not': '(not to scale)',
           'gp': 'graph paper (each small square 1 mm $\\times$ 1 mm; grey: bright fringes)',
           'prot': 'protractor', 'normal': 'normal', 'pos1': 'position 1', 'pos2': 'position 2'},
}


def ray(x1, y1, x2, y2, opt='thick'):
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    return (r'\draw[%s,-{Stealth[length=2.4mm]}] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, x1, y1, mx, my) +
            r'\draw[%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, mx, my, x2, y2))


def dimh(x1, x2, y, lab, pos='below'):
    return (r'\draw[{Stealth[length=1.8mm]}-{Stealth[length=1.8mm]}] (%.3f,%.3f) -- (%.3f,%.3f) node[midway,%s,inner sep=2pt] {%s};' % (x1, y, x2, y, pos, lab) +
            r'\draw[gray] (%.3f,%.3f) -- ++(0,0.25) (%.3f,%.3f) -- ++(0,0.25);' % (x1, y - 0.12, x2, y - 0.12))


def dimv(x, y1, y2, lab=None, pos='right'):
    s = r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (%.3f,%.3f) -- (%.3f,%.3f)' % (x, y1, x, y2)
    if lab:
        s += r' node[midway,%s,inner sep=2pt] {%s}' % (pos, lab)
    return s + ';'


def setup(L, lam=None, a=None, D=None, dy=None, P=None, O=False):
    """雙縫裝置側視圖。"""
    t = LAB[L]
    b = PIC
    b += r'\draw[thick,fill=white] (0,-0.35) rectangle (1.4,0.35); \node at (0.7,0) {%s};' % t['laser']
    b += ray(1.4, 0, 2.7, 0)
    if lam:
        b += r'\node[above,inner sep=3pt] at (2.05,0) {%s};' % lam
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
        if O:
            b += r'\draw[gray] (8.6,%.3f) -- (9.6,%.3f) (8.6,0) -- (9.6,0);' % (py, py) + dimv(9.45, 0, py, P[2] if len(P) > 2 else None)
    if D:
        b += dimh(2.9, 8.6, -2.15, D)
    if dy:
        b += r'\fill[gray!60] (8.75,0.42) rectangle (8.95,0.78) (8.75,-0.18) rectangle (8.95,0.18) (8.75,-0.78) rectangle (8.95,-0.42);'
        b += r'\draw[gray] (8.95,0.6) -- (9.45,0.6) (8.95,0) -- (9.45,0);'
        b += dimv(9.35, 0, 0.6) + r'\node[right,inner sep=2pt] at (9.45,0.3) {%s};' % dy
        b += r'\node[right,align=left,font=\footnotesize] at (9.0,-0.65) {%s};' % t['bright']
    return b + END


def setupP(L, a, D, P, ylab):
    """雙縫裝置，屏幕上 O 及 P，標示 OP。"""
    t = LAB[L]
    b = PIC
    b += r'\draw[thick,fill=white] (0,-0.35) rectangle (1.4,0.35); \node at (0.7,0) {%s};' % t['laser']
    b += ray(1.4, 0, 2.7, 0)
    b += r'\draw[line width=1.3pt] (2.9,-1.5)--(2.9,-0.34) (2.9,-0.16)--(2.9,0.16) (2.9,0.34)--(2.9,1.5);'
    b += r'\node[above] at (2.9,1.5) {%s};' % t['ds']
    b += r'\draw[gray] (2.9,0.25) -- (3.55,0.25) (2.9,-0.25) -- (3.55,-0.25);'
    b += dimv(3.45, -0.25, 0.25) + r'\node[below right,inner sep=1pt] at (3.4,-0.3) {%s};' % a
    b += r'\draw[line width=1.6pt] (8.6,-1.7)--(8.6,1.7); \node[above] at (8.6,1.7) {%s};' % t['screen']
    b += r'\draw[dashed] (2.9,0) -- (8.6,0); \fill (8.6,0) circle (1.6pt); \node[below right,inner sep=2pt] at (8.6,0) {O};'
    b += r'\draw (2.9,0.25) -- (8.6,%.3f) (2.9,-0.25) -- (8.6,%.3f);' % (P, P)
    b += r'\fill (8.6,%.3f) circle (1.6pt); \node[above right,inner sep=2pt] at (8.6,%.3f) {P};' % (P, P)
    b += r'\draw[gray] (8.6,%.3f) -- (9.5,%.3f) (8.6,0) -- (9.5,0);' % (P, P) + dimv(9.35, 0, P)
    b += r'\node[right,inner sep=2pt] at (9.5,%.3f) {%s};' % (P / 2, ylab)
    b += dimh(2.9, 8.6, -2.15, D)
    return b + END


def strip(L, n, sep=1.2, dim=None, cap='strip'):
    w, x0 = 0.34, 0.75
    W = 2 * x0 + (n - 1) * sep
    X = lambda i: x0 + i * sep
    b = PIC + r'\draw (0,0) rectangle (%.2f,1.0);' % W
    for i in range(n):
        b += r'\fill[gray!60] (%.3f,0.08) rectangle (%.3f,0.92);' % (X(i) - w / 2, X(i) + w / 2)
    if dim:
        i, j, lab = dim
        b += r'\draw[gray] (%.3f,0.92) -- (%.3f,1.5) (%.3f,0.92) -- (%.3f,1.5);' % (X(i), X(i), X(j), X(j))
        b += (r'\draw[{Stealth[length=1.8mm]}-{Stealth[length=1.8mm]}] (%.3f,1.38) -- (%.3f,1.38) node[midway,above,inner sep=2pt] {%s};'
              % (X(i), X(j), lab))
    if cap:
        b += r'\node[below,font=\footnotesize] at (%.2f,-0.05) {%s};' % (W / 2, LAB[L][cap])
    return b + END


def grid_graph(nx, ny, xper, yper, xlab, ylab, pts=(), lines=(), xfmt='%.1f', yfmt='%.1f', y0=0.0, labels=()):
    """方格紙：1 cm 大格、0.2 cm 小格（正方形）。lines=[((x1,y1),(x2,y2)), ...]（數據單位）。y0：y 軸起點數值。"""
    b = r'\begin{tikzpicture}[font=\small]'
    b += r'\draw[step=0.2,gray!35,very thin] (0,0) grid (%d,%d);' % (nx, ny)
    b += r'\draw[step=1,gray!80,thin] (0,0) grid (%d,%d);' % (nx, ny)
    b += r'\draw[thick,-{Stealth[length=2mm]}] (0,0) -- (%.1f,0); \draw[thick,-{Stealth[length=2mm]}] (0,0) -- (0,%.1f);' % (nx + 0.6, ny + 0.6)
    for i in range(0, nx + 1):
        b += r'\draw (%d,0) -- (%d,-0.1) node[below,font=\scriptsize] {%s};' % (i, i, xfmt % (i * xper))
    for j in range(0, ny + 1):
        if j == 0 and y0 == 0:
            continue
        b += r'\draw (0,%d) -- (-0.1,%d) node[left,font=\scriptsize] {%s};' % (j, j, yfmt % (y0 + j * yper))
    b += r'\node[below] at (%.1f,-0.55) {%s};' % (nx / 2, xlab)
    b += r'\node[above right] at (0,%.1f) {%s};' % (ny + 0.6, ylab)
    for x, y in pts:
        X, Y = x / xper, (y - y0) / yper
        b += r'\draw[thick] (%.3f,%.3f) -- ++(0.12,0.12) (%.3f,%.3f) -- ++(-0.12,0.12) (%.3f,%.3f) -- ++(0.12,-0.12) (%.3f,%.3f) -- ++(-0.12,-0.12);' % ((X, Y) * 4)
    for (x1, y1), (x2, y2) in lines:
        b += r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (x1 / xper, (y1 - y0) / yper, x2 / xper, (y2 - y0) / yper)
    for x, y, lab in labels:
        b += r'\node[fill=white,inner sep=1.5pt] at (%.3f,%.3f) {%s};' % (x / xper, (y - y0) / yper, lab)
    return b + r'\end{tikzpicture}'


def table(rows, hw=2.6, cw=1.5, rh=0.62):
    ncol = len(rows[0][1]) + 1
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
        b += r'\node at (%.2f,%.2f) {%s};' % (hw / 2, y, h)
        for c, v in enumerate(vals):
            b += r'\node at (%.2f,%.2f) {%s};' % (hw + (c + 0.5) * cw, y, v)
    return b + END


def gtop(L, glab=None, D=None, ang=14.0, orders=1, ylab=None, PPlab=None, theta=None, hyp=None, width=None, Ls=6.0, spots=True, plabels=True):
    """光柵俯視圖（不按比例）。ylab：O 至 P 的距離；PPlab：PP' 距離；theta：角標籤；hyp：GP 長度標籤；width：屏幕闊度標籤。"""
    t = LAB[L]
    b = PIC
    b += r'\draw[thick,fill=white] (-2.5,-0.32) rectangle (-1.1,0.32); \node at (-1.8,0) {%s};' % t['laser']
    b += ray(-1.1, 0, 0, 0)
    H = 2.3 if not width else 2.6
    b += r'\draw[line width=1.3pt] (0,-1.9) -- (0,1.9);'
    b += r'\node[above,align=center] at (0,1.9) {%s};' % (glab or t['grating'])
    b += r'\draw[line width=1.6pt] (%.2f,%.2f) -- (%.2f,%.2f); \node[above] at (%.2f,%.2f) {%s};' % (Ls, -H, Ls, H, Ls, H, t['screen'])
    b += ray(0, 0, Ls, 0)
    for n in range(1, orders + 1):
        Y = Ls * tand(ang)
        b += ray(0, 0, Ls, Y) + ray(0, 0, Ls, -Y)
        if spots:
            b += r'\fill (%.2f,%.2f) circle (1.8pt) (%.2f,%.2f) circle (1.8pt);' % (Ls, Y, Ls, -Y)
    Y1 = Ls * tand(ang)
    b += r'\fill (%.2f,0) circle (1.8pt);' % Ls
    if plabels:
        b += r'\node[below right,inner sep=2pt] at (%.2f,0) {O};' % Ls
        b += r'\node[right,inner sep=3pt] at (%.2f,%.2f) {P}; \node[right,inner sep=3pt] at (%.2f,%.2f) {P$^{\prime}$};' % (Ls, Y1, Ls, -Y1)
    if theta:
        b += r'\draw (1.3,0) arc[start angle=0,end angle=%.2f,radius=1.3]; \node at (%.3f,%.3f) {%s};' % (ang, 1.75 * math.cos(math.radians(ang / 2)), 1.75 * math.sin(math.radians(ang / 2)), theta)
    if ylab:
        b += r'\draw[gray] (%.2f,%.2f) -- ++(1.0,0) (%.2f,0) -- ++(1.0,0);' % (Ls, Y1, Ls)
        b += dimv(Ls + 0.85, 0, Y1) + r'\node[right,inner sep=2pt] at (%.2f,%.2f) {%s};' % (Ls + 0.95, Y1 / 2, ylab)
    if PPlab:
        b += r'\draw[gray] (%.2f,%.2f) -- ++(1.0,0) (%.2f,%.2f) -- ++(1.0,0);' % (Ls, Y1, Ls, -Y1)
        b += dimv(Ls + 0.85, -Y1, Y1) + r'\node[right,inner sep=2pt] at (%.2f,0.35) {%s};' % (Ls + 0.95, PPlab)
    if hyp:
        b += r'\node[below left,inner sep=2pt] at (0,-0.05) {G};'
        mx, my = Ls / 2, Y1 / 2
        nx, ny = -math.sin(math.radians(ang)), math.cos(math.radians(ang))
        b += r'\node[rotate=%.2f,inner sep=2pt] at (%.3f,%.3f) {%s};' % (ang, mx + 0.35 * nx, my + 0.35 * ny, hyp)
    if width:
        b += r'\draw[gray] (%.2f,%.2f) -- ++(1.0,0) (%.2f,%.2f) -- ++(1.0,0);' % (Ls, H, Ls, -H)
        b += dimv(Ls + 0.85, -H, H) + r'\node[right,inner sep=2pt] at (%.2f,-0.9) {%s};' % (Ls + 0.95, width)
    if D:
        b += dimh(0, Ls, -H - 0.45, D)
    return b + END


def gtop2(L, glab, d1lab, d2lab, y1lab, y2lab, ang=20.0):
    """光柵俯視圖：屏幕在兩個位置。"""
    t = LAB[L]
    b = PIC
    b += r'\draw[thick,fill=white] (-2.5,-0.32) rectangle (-1.1,0.32); \node at (-1.8,0) {%s};' % t['laser']
    b += ray(-1.1, 0, 0, 0)
    b += r'\draw[line width=1.3pt] (0,-1.2) -- (0,1.2); \node[above,align=center] at (0,1.2) {%s};' % glab
    L1, L2 = 4.5, 7.0
    Y1, Y2 = L1 * tand(ang), L2 * tand(ang)
    b += r'\draw[line width=1.6pt] (%.2f,-0.6) -- (%.2f,%.2f); \node[below] at (%.2f,-0.6) {%s};' % (L1, L1, Y1 + 0.6, L1, t['pos1'])
    b += r'\draw[line width=1.6pt] (%.2f,-0.6) -- (%.2f,%.2f); \node[below] at (%.2f,-0.6) {%s};' % (L2, L2, Y2 + 0.6, L2, t['pos2'])
    b += ray(0, 0, L1, 0) + ray(0, 0, L1, Y1)
    b += r'\draw[thick,dashed] (%.2f,0) -- (%.2f,0) (%.2f,%.2f) -- (%.2f,%.2f);' % (L1, L2, L1, Y1, L2, Y2)
    b += r'\fill (%.2f,%.2f) circle (1.8pt) (%.2f,%.2f) circle (1.8pt) (%.2f,0) circle (1.8pt) (%.2f,0) circle (1.8pt);' % (L1, Y1, L2, Y2, L1, L2)
    b += dimv(L1 + 0.3, 0, Y1) + r'\node[right,inner sep=2pt,fill=white] at (%.2f,%.2f) {%s};' % (L1 + 0.35, Y1 / 2 - 0.25, y1lab)
    b += r'\draw[gray] (%.2f,%.2f) -- ++(0.9,0) (%.2f,0) -- ++(0.9,0);' % (L2, Y2, L2)
    b += dimv(L2 + 0.75, 0, Y2) + r'\node[right,inner sep=2pt] at (%.2f,%.2f) {%s};' % (L2 + 0.85, Y2 / 2, y2lab)
    b += dimh(0, L1, -1.25, d1lab) + dimh(L1, L2, -1.25, d2lab)
    return b + END


def protractor(L, thL, thR, glab):
    """俯視圖：量角器圓心在光柵上，量度兩邊第一級光束與法線的角。"""
    t = LAB[L]
    R = 2.8
    b = PIC
    b += r'\draw[thick,fill=white] (-2.6,-0.32) rectangle (-1.2,0.32); \node at (-1.9,0) {%s};' % t['laser']
    b += ray(-1.2, 0, 0, 0)
    b += r'\draw[gray!70] (0,%.2f) arc[start angle=-90,end angle=90,radius=%.2f];' % (-R, R)
    for k in range(-90, 91, 10):
        c, s = math.cos(math.radians(k)), math.sin(math.radians(k))
        l = 0.25 if k % 30 == 0 else 0.14
        b += r'\draw[gray!70] (%.3f,%.3f) -- (%.3f,%.3f);' % (R * c, R * s, (R - l) * c, (R - l) * s)
    b += r'\node[gray,right] at (%.2f,%.2f) {%s};' % (R * math.cos(math.radians(-60)) + 0.1, R * math.sin(math.radians(-60)) - 0.1, t['prot'])
    b += r'\draw[line width=1.3pt] (0,-1.6) -- (0,1.6); \node[left,align=center] at (-0.1,1.9) {%s};' % glab
    b += ray(0, 0, 4.2, 0)
    b += r'\draw[dashed,gray] (4.2,0) -- (4.8,0); \node[right] at (4.8,0) {%s};' % t['normal']
    for a in (thL, -thR):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        b += ray(0, 0, 4.2 * c, 4.2 * s)
    b += r'\draw (1.5,0) arc[start angle=0,end angle=%.2f,radius=1.5];' % thL
    b += r'\draw (1.5,0) arc[start angle=0,end angle=%.2f,radius=1.5];' % (-thR)
    b += r'\node[right] at (%.3f,%.3f) {%.1f$^\circ$};' % (1.55 * math.cos(math.radians(thL / 2)) + 0.05, 1.55 * math.sin(math.radians(thL / 2)) + 0.12, thL)
    b += r'\node[right] at (%.3f,%.3f) {%.1f$^\circ$};' % (1.55 * math.cos(math.radians(thR / 2)) + 0.05, -1.55 * math.sin(math.radians(thR / 2)) - 0.12, thR)
    return b + END


def gpaper(L, pos, Wmm=40, Hmm=8, s=0.25, fw=0.9):
    """方格紙上的條紋：pos 為亮紋中心（mm）。"""
    b = PIC
    W, H = Wmm * s, Hmm * s
    for p in pos:
        b += r'\fill[gray!55] (%.3f,0) rectangle (%.3f,%.3f);' % ((p - fw / 2) * s, (p + fw / 2) * s, H)
    b += r'\draw[step=%.3f,gray!50,very thin] (0,0) grid (%.3f,%.3f);' % (s, W, H)
    for k in range(0, Wmm + 1, 10):
        b += r'\draw[gray!90] (%.3f,0) -- (%.3f,%.3f);' % (k * s, k * s, H)
        b += r'\node[below,font=\scriptsize] at (%.3f,0) {%d};' % (k * s, k)
    b += r'\draw[gray!90] (0,0) rectangle (%.3f,%.3f);' % (W, H)
    b += r'\node[right,font=\scriptsize] at (%.3f,-0.22) {mm};' % (W + 0.25)
    b += r'\node[below,font=\footnotesize] at (%.3f,-0.45) {%s};' % (W / 2, LAB[L]['gp'])
    return b + END


def lampsetup(L, glab):
    t = LAB[L]
    b = PIC
    b += bulb(0.0, 0.0, 1.0)
    b += r'\node[below] at (0,-1.0) {%s};' % t['lamp']
    b += ray(0.55, 0, 1.6, 0)
    b += r'\draw[fill=gray!40] (1.6,-0.7) rectangle (1.75,0.7); \node[above] at (1.68,0.7) {%s};' % t['filter']
    b += ray(1.75, 0, 3.4, 0)
    b += r'\draw[line width=1.3pt] (3.4,-1.5) -- (3.4,1.5); \node[above,align=center] at (3.4,1.5) {%s};' % glab
    b += ray(3.4, 0, 8.2, 0)
    Y = 4.8 * tand(14)
    b += ray(3.4, 0, 8.2, Y) + ray(3.4, 0, 8.2, -Y)
    b += r'\draw[line width=1.6pt] (8.2,-1.8) -- (8.2,1.8); \node[above] at (8.2,1.8) {%s};' % t['screen']
    return b + END


def figs(fn, *a, **k):
    return {'fig_zh': fn('zh', *a, **k), 'fig_en': fn('en', *a, **k)}


# ---------------- 題目 helper ----------------
CHECK = []


def mc(T, diff, zh, en, correct, wrong, letter, why_zh, why_en, **kw):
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


def sq(T, diff, zh, en, parts, **kw):
    d = {'kind': 'SQ', 'diff': diff, 'topic': T, 'zh': zh, 'en': en, 'parts': parts}
    d.update(kw)
    return d


def P(marks, lines, zh, en, ms_zh, ms_en, mark, **kw):
    d = {'marks': marks, 'lines': lines, 'zh': zh, 'en': en, 'ms_zh': ms_zh, 'ms_en': ms_en, 'mark': mark}
    d.update(kw)
    return d


def s(T, diff, marks, lines, zh, en, ans_zh, ans_en, **kw):
    d = {'kind': 'S', 'diff': diff, 'topic': T, 'marks': marks, 'lines': lines, 'zh': zh, 'en': en,
         'ans_zh': ans_zh, 'ans_en': ans_en}
    d.update(kw)
    return d


Q = []

# =====================================================================
# ds 楊氏雙縫實驗：MC 10
# =====================================================================
T = 'ds'
# ds-MC1 易：D 以 cm 表示
lam, a, D = 500e-9, 0.30e-3, 1.50
dy = lam * D / a
Q.append(mc(T, 1,
    r'在楊氏雙縫實驗中，波長 500 nm 的光照射縫距 0.30 mm 的雙縫，屏幕與雙縫相距 150 cm。條紋間距是多少？',
    r"In a Young's double-slit experiment, light of wavelength 500 nm falls on a double slit of slit separation 0.30 mm. The screen is 150 cm from the double slit. What is the fringe separation?",
    sf(dy * 1e3, 2) + ' mm', [sf(dy * 1e3 * 100, 2) + ' mm', sf(dy * 1e3 / 10, 2) + ' mm', sf(dy * 1e3 * 10, 2) + ' mm'], 'A',
    r'$\Delta y=\dfrac{\lambda D}{a}=\dfrac{(500\times10^{-9})(1.50)}{0.30\times10^{-3}}=%s$ m $=%s$ mm。B：把 150 cm 當作 150 m；C：把 0.30 mm 誤換成 $3.0\times10^{-3}$ m；D：把 0.30 mm 誤換成 $3.0\times10^{-5}$ m。' % (sci(dy, 2), sf(dy * 1e3, 2)),
    r'$\Delta y=\dfrac{\lambda D}{a}=\dfrac{(500\times10^{-9})(1.50)}{0.30\times10^{-3}}=%s$ m $=%s$ mm. B: 150 cm used as 150 m; C: 0.30 mm wrongly converted to $3.0\times10^{-3}$ m; D: 0.30 mm wrongly converted to $3.0\times10^{-5}$ m.' % (sci(dy, 2), sf(dy * 1e3, 2))))

# ds-MC2 易：兩條 Δy–D 線
kX, kY = 2.6, 1.8
g = grid_graph(5, 6, 0.4, 1.0, '$D$ / m', r'$\Delta y$ / mm',
               pts=[(d_, kX * d_) for d_ in (0.4, 0.8, 1.2, 1.6, 2.0)] + [(d_, kY * d_) for d_ in (0.4, 0.8, 1.2, 1.6, 2.0)],
               lines=[((0, 0), (2.0, kX * 2.0)), ((0, 0), (2.0, kY * 2.0))], yfmt='%.0f',
               labels=[(1.75, kX * 2.0 - 0.15, 'X'), (2.05, kY * 2.0 + 0.45, 'Y')])
Q.append(mc(T, 1,
    r'一名學生用同一支激光，先後用雙縫 X 和雙縫 Y 做楊氏雙縫實驗。他改變雙縫與屏幕的距離 $D$，量度條紋間距 $\Delta y$，得出下圖的兩條線。下列哪一項正確？',
    r"A student uses the same laser to carry out Young's double-slit experiments with double slit X and then double slit Y. He varies the distance $D$ between the double slit and the screen and measures the fringe separation $\Delta y$. The two lines in the graph are obtained. Which of the following is correct?",
    ('雙縫 Y 的縫距較大', 'Double slit Y has a larger slit separation'),
    [('雙縫 X 的縫距較大', 'Double slit X has a larger slit separation'),
     ('兩塊雙縫的縫距相同，但用雙縫 X 時條紋較光亮', 'The two double slits have the same slit separation, but the fringes are brighter with double slit X'),
     ('用雙縫 X 時激光的波長較長', 'The wavelength of the laser light is longer when double slit X is used')], 'B',
    r'$\Delta y=\dfrac{\lambda}{a}D$，線的斜率 $=\dfrac{\lambda}{a}$。同一支激光 $\lambda$ 相同，Y 的線斜率較小，所以 $a_Y>a_X$。A：把斜率與縫距的關係弄反（$\Delta y\propto\dfrac{1}{a}$）；C：光度不影響條紋間距；D：激光的波長不會因雙縫而改變。',
    r'$\Delta y=\dfrac{\lambda}{a}D$, so the slope is $\dfrac{\lambda}{a}$. The same laser gives the same $\lambda$; line Y has a smaller slope, so $a_Y>a_X$. A: the relation between slope and slit separation reversed ($\Delta y\propto\dfrac{1}{a}$); C: brightness does not affect the fringe separation; D: the wavelength of the laser does not depend on the double slit.',
    fig=g))

# ds-MC3 易：公式適用條件
Q.append(mc(T, 1,
    r'計算楊氏雙縫實驗的條紋間距時，用 $\Delta y=\dfrac{\lambda D}{a}$。這條公式成立的主要條件是甚麼？',
    r"The fringe separation in a Young's double-slit experiment is calculated by $\Delta y=\dfrac{\lambda D}{a}$. What is the main condition for this equation to hold?",
    ('雙縫與屏幕的距離 $D$ 遠大於縫距 $a$ 及條紋與中央的距離', 'The slit-to-screen distance $D$ is much larger than the slit separation $a$ and the distances of the fringes from the centre'),
    [('光源必須是激光', 'The light source must be a laser'),
     ('每條狹縫必須比光的波長窄', 'Each slit must be narrower than the wavelength of the light'),
     ('屏幕必須是白色的', 'The screen must be white')], 'C',
    r'推導 $\Delta y=\dfrac{\lambda D}{a}$ 時用了小角度近似（$\sin\theta\approx\tan\theta$），需要 $D\gg a$ 及 $D\gg y$。相干的單色光源不一定是激光；狹縫闊度及屏幕顏色不影響公式。',
    r'The derivation of $\Delta y=\dfrac{\lambda D}{a}$ uses the small-angle approximation ($\sin\theta\approx\tan\theta$), which needs $D\gg a$ and $D\gg y$. A coherent monochromatic source need not be a laser; the slit width and the colour of the screen do not affect the equation.'))

# ds-MC4 中：照片放大
mag, Lp, n_f, a, D = 3, 36.0, 7, 0.32e-3, 1.28
dy = Lp / mag / (n_f - 1) * 1e-3
lam = a * dy / D
assert abs(lam - 500e-9) < 1e-12
Q.append(mc(T, 2,
    r'在楊氏雙縫實驗中，縫距為 0.32 mm，屏幕與雙縫相距 1.28 m。學生把屏幕上的條紋拍照，照片是實際大小的 3 倍，如下圖所示。圖中標示了照片上第一條至最後一條亮紋中心的距離。光的波長是多少？',
    r"In a Young's double-slit experiment, the slit separation is 0.32 mm and the screen is 1.28 m from the double slit. A student takes a photograph of the fringes on the screen. The photograph is 3 times the actual size, as shown. The distance on the photograph between the centres of the first and the last bright fringes is marked. What is the wavelength of the light?",
    sf(lam * 1e9, 3) + ' nm', [sf(lam * 1e9 * 3, 3) + ' nm', sf(a * (Lp / 3 / 7 * 1e-3) / D * 1e9, 3) + ' nm', sf(lam * 1e9 * 9, 3) + ' nm'], 'D',
    r'實際距離 $=\dfrac{36.0}{3}=12.0$ mm；7 條亮紋有 6 個間距，$\Delta y=2.0$ mm。$\lambda=\dfrac{a\Delta y}{D}=\dfrac{(0.32\times10^{-3})(2.0\times10^{-3})}{1.28}=%s$ nm。A：沒有除以 3；B：除以 7；C：把放大倍數乘上去而不是除去。' % sf(lam * 1e9, 3),
    r'Actual distance $=\dfrac{36.0}{3}=12.0$ mm; 7 bright fringes give 6 spacings, so $\Delta y=2.0$ mm. $\lambda=\dfrac{a\Delta y}{D}=\dfrac{(0.32\times10^{-3})(2.0\times10^{-3})}{1.28}=%s$ nm. A: not divided by 3; B: divided by 7; C: multiplied by the magnification instead of dividing.' % sf(lam * 1e9, 3),
    **figs(strip, 7, 1.15, dim=(0, 6, '36.0 mm'), cap='photo')))

# ds-MC5 中：差值法
a, dD, ddy = 0.30e-3, 0.50, 0.95e-3
lam = a * ddy / dD
Q.append(mc(T, 2,
    r'在楊氏雙縫實驗中，縫距為 0.30 mm。學生不知道雙縫的準確位置，於是只量度屏幕移動的距離：把屏幕移離雙縫 0.50 m 後，條紋間距增加了 0.95 mm。光的波長是多少？',
    r"In a Young's double-slit experiment, the slit separation is 0.30 mm. The student does not know the exact position of the double slit, so he only measures how far the screen is moved. When the screen is moved 0.50 m farther from the double slit, the fringe separation increases by 0.95 mm. What is the wavelength of the light?",
    sf(lam * 1e9, 3) + ' nm', [sf(lam * 1e9 / 10, 3) + ' nm', sf(lam * 1e9 * 10, 3) + ' nm', sf(lam * 1e9 / 2, 3) + ' nm'], 'A',
    r'$\Delta y=\dfrac{\lambda}{a}D$，所以 $\Delta y$ 的改變 $=\dfrac{\lambda}{a}\times(D$ 的改變$)$：$\lambda=\dfrac{(0.30\times10^{-3})(0.95\times10^{-3})}{0.50}=%s$ m $=%s$ nm。B、C：0.30 mm 換算錯誤（差 10 倍）；D：誤把 $D$ 的改變當作 1.0 m。' % (sci(lam, 3), sf(lam * 1e9, 3)),
    r'$\Delta y=\dfrac{\lambda}{a}D$, so the change in $\Delta y=\dfrac{\lambda}{a}\times$ (change in $D$): $\lambda=\dfrac{(0.30\times10^{-3})(0.95\times10^{-3})}{0.50}=%s$ m $=%s$ nm. B, C: 0.30 mm converted wrongly (a factor of 10); D: the change in $D$ wrongly taken as 1.0 m.' % (sci(lam, 3), sf(lam * 1e9, 3))))

# ds-MC6 難：由雙縫求 λ，再求光柵亮點位置
a, D, dy = 0.30e-3, 2.0, 4.2e-3
lam = a * dy / D
N = 200e3
dg = 1 / N
th = asind(lam / dg)
y1 = D * tand(th)
y1s = D * sind(th)
Q.append(mc(T, 3,
    r'一支激光照射縫距 0.30 mm 的雙縫，在 2.0 m 外的屏幕上得到條紋間距 4.2 mm。之後把雙縫換成每 mm 有 200 條線的衍射光柵，屏幕位置不變。第一級亮點與中央亮點的距離是多少？',
    r'A laser beam falls on a double slit of slit separation 0.30 mm, giving a fringe separation of 4.2 mm on a screen 2.0 m away. The double slit is then replaced by a diffraction grating with 200 lines per mm, with the screen unchanged. What is the distance between the first-order bright spot and the central bright spot?',
    sf(y1, 3) + ' m', [sf(y1s, 3) + ' m', sf(y1 / 10, 3) + ' m', sf(2 * y1, 3) + ' m'], 'C',
    r'$\lambda=\dfrac{a\Delta y}{D}=\dfrac{(0.30\times10^{-3})(4.2\times10^{-3})}{2.0}=%s$ m。$d=\dfrac{1}{200}$ mm $=5.0\times10^{-6}$ m，$\sin\theta=\dfrac{\lambda}{d}$，$\theta=%s^\circ$；$y=D\tan\theta=%s$ m。A：用了 $D\sin\theta$；B：單位換算錯誤；D：求了兩個第一級亮點之間的距離。' % (sci(lam, 2), sf(th, 3), sf(y1, 3)),
    r'$\lambda=\dfrac{a\Delta y}{D}=\dfrac{(0.30\times10^{-3})(4.2\times10^{-3})}{2.0}=%s$ m. $d=\dfrac{1}{200}$ mm $=5.0\times10^{-6}$ m, $\sin\theta=\dfrac{\lambda}{d}$, $\theta=%s^\circ$; $y=D\tan\theta=%s$ m. A: $D\sin\theta$ used; B: unit error; D: the distance between the two first-order spots.' % (sci(lam, 2), sf(th, 3), sf(y1, 3))))

# ds-MC7 中：兩種光的亮紋重疊，求新波長
l1 = 520
l2 = 5 * l1 / 4
Q.append(mc(T, 2,
    r'在楊氏雙縫實驗中，先用波長 520 nm 的光。之後換上另一種單色光，其他條件不變，發現新光的第 4 條亮紋剛好在原來的第 5 條亮紋的位置（兩者都由中央亮紋數起，中央亮紋不計算在內）。新光的波長是多少？',
    r"In a Young's double-slit experiment, light of wavelength 520 nm is used first. It is then replaced by another monochromatic light with everything else unchanged. The 4th bright fringe of the new light is found at the position of the original 5th bright fringe (both counted from the central bright fringe, which is not counted). What is the wavelength of the new light?",
    sf(l2, 3) + ' nm', [sf(4 * l1 / 5, 3) + ' nm', sf(4 * l1 / 3, 3) + ' nm', sf(5 * l1 / 3.5, 3) + ' nm'], 'D',
    r'第 $n$ 條亮紋與中央的距離 $=n\Delta y\propto n\lambda$。$5(520)=4\lambda$，$\lambda=%s$ nm。A：比例倒轉；B：把中央亮紋算作第 1 條（$4(520)=3\lambda$）；C：誤用暗紋的程差 $3.5\lambda$。' % sf(l2, 3),
    r'The $n$th bright fringe is at $n\Delta y\propto n\lambda$ from the centre. $5(520)=4\lambda$, $\lambda=%s$ nm. A: ratio inverted; B: the central fringe counted as the 1st ($4(520)=3\lambda$); C: the dark-fringe path difference $3.5\lambda$ wrongly used.' % sf(l2, 3)))

# ds-MC8 中：找出計算錯誤
a, D, dy = 0.25e-3, 1.50, 3.8e-3
lam_true = a * dy / D
lam_wrong = a * dy / 150
Q.append(mc(T, 2,
    r'一名學生做楊氏雙縫實驗，量得 $D=150$ cm、$a=0.25$ mm、$\Delta y=3.8$ mm。他計算出光的波長為 $%s$ m，明顯不合理。他最可能犯了哪一個錯誤？' % sci(lam_wrong, 2),
    r"A student does a Young's double-slit experiment and measures $D=150$ cm, $a=0.25$ mm and $\Delta y=3.8$ mm. He calculates the wavelength of the light to be $%s$ m, which is clearly unreasonable. Which mistake did he most likely make?" % sci(lam_wrong, 2),
    ('把 $D$ 以 cm 為單位代入（即 $D=150$）', 'He substituted $D$ in cm (i.e. $D=150$)'),
    [('沒有把 $a$ 換算成 m', 'He did not convert $a$ into m'),
     ('沒有把 $a$ 和 $\\Delta y$ 換算成 m', 'He did not convert $a$ and $\\Delta y$ into m'),
     ('把 $\\Delta y$ 以 cm 為單位代入', 'He substituted $\\Delta y$ in cm')], 'B',
    r'正確答案：$\lambda=\dfrac{(0.25\times10^{-3})(3.8\times10^{-3})}{1.50}=%s$ m。若 $D=150$，所得結果小 100 倍，即 $%s$ m。A 得 $%s$ m；C 得 $%s$ m；D 得 $%s$ m。' % (sci(lam_true, 2), sci(lam_wrong, 2), sci(0.25 * 3.8e-3 / 1.5, 2), sf(0.25 * 3.8 / 1.5, 2), sci(0.25e-3 * 0.38 / 1.5, 2)),
    r'Correct value: $\lambda=\dfrac{(0.25\times10^{-3})(3.8\times10^{-3})}{1.50}=%s$ m. With $D=150$ the result is 100 times smaller, i.e. $%s$ m. A gives $%s$ m; C gives $%s$ m; D gives $%s$ m.' % (sci(lam_true, 2), sci(lam_wrong, 2), sci(0.25 * 3.8e-3 / 1.5, 2), sf(0.25 * 3.8 / 1.5, 2), sci(0.25e-3 * 0.38 / 1.5, 2))))

# ds-MC9 難：光柵第一級亮點距離與雙縫條紋間距之比
lam, N, a = 633e-9, 300e3, 0.30e-3
th = asind(lam * N)
ratio = tand(th) / (lam / a)
ratio_s = sind(th) / (lam / a)
Q.append(mc(T, 3,
    r'同一支波長 633 nm 的激光，先照射縫距 0.30 mm 的雙縫，再照射每 mm 有 300 條線的衍射光柵；兩次屏幕與雙縫（或光柵）的距離相同。光柵的第一級亮點與中央亮點的距離，是雙縫條紋間距的多少倍？',
    r'The same laser of wavelength 633 nm is directed first at a double slit of slit separation 0.30 mm and then at a diffraction grating with 300 lines per mm. The screen is at the same distance from the double slit (or the grating) each time. The distance between the first-order spot and the central spot of the grating is how many times the fringe separation of the double slit?',
    sf(ratio, 3), [sf(ratio_s, 3), sf(2 * ratio, 3), r'$%s$' % sci(1 / ratio, 3)], 'A',
    r'光柵：$\sin\theta=\dfrac{\lambda}{d}=(633\times10^{-9})(3.0\times10^{5})=%s$，$\theta=%s^\circ$，$y=D\tan\theta$。雙縫：$\Delta y=\dfrac{\lambda D}{a}$。比 $=\dfrac{\tan\theta}{\lambda/a}=\dfrac{%s}{%s}=%s$。B：用 $\sin\theta$ 代替 $\tan\theta$（$\theta$ 不算很小，兩者不可互換）；C：用了兩個第一級亮點的距離；D：比例倒轉。' % (sf(lam * N, 3), sf(th, 3), sf(tand(th), 3), sci(lam / a, 3), sf(ratio, 3)),
    r'Grating: $\sin\theta=\dfrac{\lambda}{d}=(633\times10^{-9})(3.0\times10^{5})=%s$, $\theta=%s^\circ$, $y=D\tan\theta$. Double slit: $\Delta y=\dfrac{\lambda D}{a}$. Ratio $=\dfrac{\tan\theta}{\lambda/a}=\dfrac{%s}{%s}=%s$. B: $\sin\theta$ used instead of $\tan\theta$ (not interchangeable as $\theta$ is not very small); C: distance between the two first-order spots; D: ratio inverted.' % (sf(lam * N, 3), sf(th, 3), sf(tand(th), 3), sci(lam / a, 3), sf(ratio, 3))))

# ds-MC10 中：由連續亮紋位置求 λ
xs = [12.0, 14.6, 17.1, 19.8, 22.4]
a, D = 0.25e-3, 1.25
dy = (xs[-1] - xs[0]) / 4 * 1e-3
lam = a * dy / D
Q.append(mc(T, 2,
    r'在楊氏雙縫實驗中，縫距為 0.25 mm，屏幕與雙縫相距 1.25 m。學生把米尺貼在屏幕上，讀出五條相鄰亮紋中心的位置：12.0 mm、14.6 mm、17.1 mm、19.8 mm、22.4 mm。由這些數據求得光的波長最接近多少？',
    r"In a Young's double-slit experiment, the slit separation is 0.25 mm and the screen is 1.25 m from the double slit. A student fixes a metre rule on the screen and reads the positions of the centres of five adjacent bright fringes: 12.0 mm, 14.6 mm, 17.1 mm, 19.8 mm and 22.4 mm. What is the wavelength of the light obtained from these data?",
    sf(lam * 1e9, 3) + ' nm', [sf(a * (10.4e-3 / 5) / D * 1e9, 3) + ' nm', sf(a * (10.4e-3 / 3) / D * 1e9, 3) + ' nm', sf(lam * 1e9 / 10, 3) + ' nm'], 'C',
    r'五條亮紋有 4 個間距：$\Delta y=\dfrac{22.4-12.0}{4}=2.6$ mm。$\lambda=\dfrac{a\Delta y}{D}=\dfrac{(0.25\times10^{-3})(2.6\times10^{-3})}{1.25}=%s$ nm。A：除以 5；B：除以 3；D：單位換算錯誤。' % sf(lam * 1e9, 3),
    r'Five bright fringes give 4 spacings: $\Delta y=\dfrac{22.4-12.0}{4}=2.6$ mm. $\lambda=\dfrac{a\Delta y}{D}=\dfrac{(0.25\times10^{-3})(2.6\times10^{-3})}{1.25}=%s$ nm. A: divided by 5; B: divided by 3; D: unit error.' % sf(lam * 1e9, 3)))

# =====================================================================
# ds SQ 6
# =====================================================================
# ds-SQ1 易
a, D, Ltot, nb = 0.18e-3, 2.40, 32.0, 5
dy = Ltot / (nb - 1) * 1e-3
lam = a * dy / D
Q.append(sq(T, 1,
    r'下圖顯示一個楊氏雙縫實驗的裝置（不按比例）。激光照射縫距 0.18 mm 的雙縫，屏幕與雙縫相距 2.40 m。',
    r"The figure shows the set-up of a Young's double-slit experiment (not to scale). A laser beam falls on a double slit of slit separation 0.18 mm, and the screen is 2.40 m from the double slit.",
    [P(2, 3, r'光通過每條狹縫後散開，然後在屏幕上形成明暗相間的條紋。分別寫出這兩個現象的名稱。',
       r'Light spreads out after passing through each slit, and then forms alternate bright and dark fringes on the screen. Name these two phenomena.',
       r'光通過狹縫後散開：衍射 \quad 1\\ 形成明暗條紋：干涉 \quad 1',
       r'Spreading out after the slits: diffraction \quad 1\\ Formation of bright and dark fringes: interference \quad 1', '1+1'),
     P(1, 2, r'屏幕上的條紋如下圖所示，圖中標示了第一條至最後一條亮紋中心的距離。求條紋間距。',
       r'The fringes on the screen are shown below. The distance between the centres of the first and the last bright fringes is marked. Find the fringe separation.',
       r'5 條亮紋有 4 個間距：$\Delta y=\dfrac{32.0}{4}=%s$ mm \quad 1A' % sf(dy * 1e3, 2),
       r'5 bright fringes give 4 spacings: $\Delta y=\dfrac{32.0}{4}=%s$ mm \quad 1A' % sf(dy * 1e3, 2), '1A',
       **figs(strip, 5, 1.5, dim=(0, 4, '32.0 mm'))),
     P(2, 3, r'求激光的波長，答案以 nm 表示。', r'Find the wavelength of the laser light in nm.',
       r'$\lambda=\dfrac{a\Delta y}{D}=\dfrac{(0.18\times10^{-3})(8.0\times10^{-3})}{2.40}$ \quad 1M\\ $=%s$ m $=%s$ nm \quad 1A' % (sci(lam, 2), sf(lam * 1e9, 3)),
       r'$\lambda=\dfrac{a\Delta y}{D}=\dfrac{(0.18\times10^{-3})(8.0\times10^{-3})}{2.40}$ \quad 1M\\ $=%s$ m $=%s$ nm \quad 1A' % (sci(lam, 2), sf(lam * 1e9, 3)), '1M+1A')],
    **figs(setup, a='0.18 mm', D='2.40 m')))

# ds-SQ2 難：P 點由亮紋變暗紋
a, D1, yP, dy1 = 0.30e-3, 1.20, 7.2e-3, 2.4e-3
lam = a * dy1 / D1
dy2 = yP / 2.5
D2 = dy2 * a / lam
Q.append(sq(T, 3,
    r'在楊氏雙縫實驗中，縫距為 0.30 mm，屏幕與雙縫相距 1.20 m，條紋間距為 2.4 mm。O 是中央亮紋，P 是屏幕上與 O 相距 7.2 mm 的一點（見下圖，不按比例）。',
    r"In a Young's double-slit experiment, the slit separation is 0.30 mm, the screen is 1.20 m from the double slit and the fringe separation is 2.4 mm. O is the central bright fringe and P is a point on the screen 7.2 mm from O (see the figure, not to scale).",
    [P(2, 3, r'P 是亮紋還是暗紋？寫出從兩條縫到 P 的程差（以波長 $\lambda$ 表示）。',
       r'Is P on a bright fringe or a dark fringe? Write down the path difference from the two slits to P in terms of the wavelength $\lambda$.',
       r'$\dfrac{7.2}{2.4}=3$，P 是 O 一邊的第 3 條亮紋（中央亮紋不計算在內）\quad 1\\ 程差 $=3\lambda$ \quad 1',
       r'$\dfrac{7.2}{2.4}=3$, so P is the 3rd bright fringe on one side of O (central fringe not counted) \quad 1\\ Path difference $=3\lambda$ \quad 1', '1+1'),
     P(2, 3, r'求光的波長。', r'Find the wavelength of the light.',
       r'$\lambda=\dfrac{a\Delta y}{D}=\dfrac{(0.30\times10^{-3})(2.4\times10^{-3})}{1.20}$ \quad 1M\\ $=%s$ m \quad 1A' % sci(lam, 2),
       r'$\lambda=\dfrac{a\Delta y}{D}=\dfrac{(0.30\times10^{-3})(2.4\times10^{-3})}{1.20}$ \quad 1M\\ $=%s$ m \quad 1A' % sci(lam, 2), '1M+1A'),
     P(3, 5, r'學生把屏幕慢慢移離雙縫（P 仍與 O 相距 7.2 mm）。求屏幕最少要移動多少距離，P 才第一次變成暗紋。',
       r'The student slowly moves the screen away from the double slit (P is still 7.2 mm from O). Find the minimum distance the screen must be moved for P to become a dark fringe for the first time.',
       r'屏幕移遠，$\Delta y$ 增大，P 的程差由 $3\lambda$ 減少，第一次暗紋時程差 $=2.5\lambda$，即 $7.2=2.5\Delta y^{\prime}$，$\Delta y^{\prime}=%s$ mm \quad 1M\\ $D^{\prime}=\dfrac{a\Delta y^{\prime}}{\lambda}=%s$ m \quad 1M\\ 移動距離 $=%s-1.20=%s$ m \quad 1A' % (sf(dy2 * 1e3, 3), sf(D2, 3), sf(D2, 3), sf(D2 - D1, 2)),
       r'Moving the screen away increases $\Delta y$, so the path difference at P decreases from $3\lambda$. The first dark fringe occurs when it is $2.5\lambda$: $7.2=2.5\Delta y^{\prime}$, $\Delta y^{\prime}=%s$ mm \quad 1M\\ $D^{\prime}=\dfrac{a\Delta y^{\prime}}{\lambda}=%s$ m \quad 1M\\ Distance moved $=%s-1.20=%s$ m \quad 1A' % (sf(dy2 * 1e3, 3), sf(D2, 3), sf(D2, 3), sf(D2 - D1, 2)), '1M+1M+1A')],
    fig_zh=setupP('zh', '0.30 mm', '1.20 m', 1.1, '7.2 mm'), fig_en=setupP('en', '0.30 mm', '1.20 m', 1.1, '7.2 mm')))
assert abs(D2 - 1.44) < 1e-9

# ds-SQ3 中：兩支激光的 Δy–D 線
lamX, kX, kY = 650e-9, 2.6e-3, 2.0e-3
aa = lamX / kX
lamY = kY * aa
g = grid_graph(5, 6, 0.4, 1.0, '$D$ / m', r'$\Delta y$ / mm',
               pts=[(d_, kX * 1e3 * d_) for d_ in (0.4, 0.8, 1.2, 1.6, 2.0)] + [(d_, kY * 1e3 * d_) for d_ in (0.4, 0.8, 1.2, 1.6, 2.0)],
               lines=[((0, 0), (2.0, kX * 2e3)), ((0, 0), (2.0, kY * 2e3))], yfmt='%.0f',
               labels=[(1.75, kX * 2e3 - 0.1, 'X'), (2.05, kY * 2e3 + 0.45, 'Y')])
Q.append(sq(T, 2,
    r'一名學生用同一塊雙縫，先後用激光 X（波長 650 nm）及激光 Y（波長未知）做楊氏雙縫實驗。他改變雙縫與屏幕的距離 $D$，量度條紋間距 $\Delta y$，結果如下圖所示。',
    r"A student uses the same double slit to carry out Young's double-slit experiments with laser X (wavelength 650 nm) and then laser Y (unknown wavelength). He varies the distance $D$ between the double slit and the screen and measures the fringe separation $\Delta y$. The results are shown in the graph.",
    [P(2, 3, r'由 X 的線求雙縫的縫距。', r'Use line X to find the slit separation of the double slit.',
       r'斜率 $=\dfrac{5.2\times10^{-3}}{2.0}=2.6\times10^{-3}=\dfrac{\lambda}{a}$ \quad 1M\\ $a=\dfrac{650\times10^{-9}}{2.6\times10^{-3}}=%s$ m $=%s$ mm \quad 1A' % (sci(aa, 2), sf(aa * 1e3, 2)),
       r'Slope $=\dfrac{5.2\times10^{-3}}{2.0}=2.6\times10^{-3}=\dfrac{\lambda}{a}$ \quad 1M\\ $a=\dfrac{650\times10^{-9}}{2.6\times10^{-3}}=%s$ m $=%s$ mm \quad 1A' % (sci(aa, 2), sf(aa * 1e3, 2)), '1M+1A'),
     P(2, 3, r'求激光 Y 的波長。', r'Find the wavelength of laser Y.',
       r'Y 的斜率 $=\dfrac{4.0\times10^{-3}}{2.0}=2.0\times10^{-3}$ \quad 1M\\ $\lambda_Y=(2.0\times10^{-3})(%s)=%s$ m（或 $650\times\dfrac{2.0}{2.6}$ nm）$=%s$ nm \quad 1A' % (sci(aa, 2), sci(lamY, 2), sf(lamY * 1e9, 3)),
       r'Slope of Y $=\dfrac{4.0\times10^{-3}}{2.0}=2.0\times10^{-3}$ \quad 1M\\ $\lambda_Y=(2.0\times10^{-3})(%s)=%s$ m (or $650\times\dfrac{2.0}{2.6}$ nm) $=%s$ nm \quad 1A' % (sci(aa, 2), sci(lamY, 2), sf(lamY * 1e9, 3)), '1M+1A'),
     P(1, 2, r'若改用縫距為原來兩倍的雙縫，重做激光 X 的實驗，新的線的斜率是多少？',
       r'If the experiment with laser X is repeated using a double slit of twice the original slit separation, what is the slope of the new line?',
       r'斜率 $=\dfrac{\lambda}{a}$，$a$ 加倍，斜率減半 $=1.3\times10^{-3}$（1.3 mm m$^{-1}$）\quad 1A',
       r'Slope $=\dfrac{\lambda}{a}$; doubling $a$ halves the slope: $1.3\times10^{-3}$ (1.3 mm m$^{-1}$) \quad 1A', '1A')],
    fig=g))

# ds-SQ4 中：預測改變
Q.append(sq(T, 2,
    r'在楊氏雙縫實驗中，綠色激光照射雙縫，屏幕上出現清晰的干涉條紋。下列各分題只作出所述的改變，其他條件不變。',
    r"In a Young's double-slit experiment, green laser light falls on a double slit and clear interference fringes are seen on the screen. In each part below, only the stated change is made.",
    [P(2, 3, r'換上另一塊雙縫，兩條狹縫的縫距相同，但每條狹縫較窄。描述條紋的改變。',
       r'The double slit is replaced by another one with the same slit separation, but each slit is narrower. Describe the change in the fringes.',
       r'條紋間距不變，因 $\lambda$、$D$、$a$ 都不變 \quad 1\\ 通過的光較少，亮紋較暗（衍射較顯著，圖樣伸展得較闊）\quad 1',
       r'The fringe separation is unchanged since $\lambda$, $D$ and $a$ are unchanged \quad 1\\ Less light passes through, so the bright fringes are dimmer (more diffraction, the pattern spreads wider) \quad 1', '1+1'),
     P(2, 4, r'用一塊黑色卡紙完全遮住其中一條狹縫。描述屏幕上的圖樣，並解釋原因。',
       r'One of the slits is completely covered with a piece of black card. Describe the pattern on the screen and explain why.',
       r'明暗相間的干涉條紋消失，屏幕上只見一片較闊的光（光經單縫衍射後散開）\quad 1\\ 只剩一個光源，沒有兩列相干波疊加，所以不會發生干涉 \quad 1',
       r'The interference fringes disappear; only a broad patch of light is seen (light spreads out after diffraction by the single slit) \quad 1\\ There is only one source, so there are no two coherent waves to superpose and no interference occurs \quad 1', '1+1'),
     P(1, 2, r'把綠色激光換成紫色激光。條紋間距怎樣改變？', r'The green laser is replaced by a violet laser. How does the fringe separation change?',
       r'紫光波長較短，$\Delta y\propto\lambda$，條紋間距減小 \quad 1',
       r'Violet light has a shorter wavelength and $\Delta y\propto\lambda$, so the fringe separation decreases \quad 1', '1')]))

# ds-SQ5 易：評論說法
dy0, a0, a1 = 3.0, 0.25, 0.50
dy1 = dy0 * a0 / a1
Q.append(sq(T, 1,
    r'一名學生做楊氏雙縫實驗，用縫距 0.25 mm 的雙縫時，條紋間距為 3.0 mm。他說：「要令條紋間距變大，應該換用縫距 0.50 mm 的雙縫。」',
    r"A student does a Young's double-slit experiment. With a double slit of slit separation 0.25 mm, the fringe separation is 3.0 mm. He says, 'To make the fringe separation larger, I should use a double slit of slit separation 0.50 mm.'",
    [P(2, 3, r'他的說法正確嗎？求換用 0.50 mm 雙縫後的條紋間距，以支持你的答案。',
       r'Is he correct? Find the fringe separation with the 0.50 mm double slit to support your answer.',
       r'$\Delta y\propto\dfrac{1}{a}$：$\Delta y^{\prime}=3.0\times\dfrac{0.25}{0.50}=%s$ mm \quad 1M\\ 條紋間距變小，說法不正確 \quad 1A' % sf(dy1, 2),
       r'$\Delta y\propto\dfrac{1}{a}$: $\Delta y^{\prime}=3.0\times\dfrac{0.25}{0.50}=%s$ mm \quad 1M\\ The fringe separation decreases, so he is incorrect \quad 1A' % sf(dy1, 2), '1M+1A'),
     P(2, 3, r'若用 0.50 mm 的雙縫時仍要得到 3.0 mm 的條紋間距，雙縫與屏幕的距離應怎樣改變？說明理由。',
       r'If a fringe separation of 3.0 mm is still required with the 0.50 mm double slit, how should the distance between the double slit and the screen be changed? Give a reason.',
       r'$\Delta y=\dfrac{\lambda D}{a}$，$a$ 加倍時 $D$ 也要加倍 \quad 1\\ 即把屏幕移至原來距離的 2 倍 \quad 1',
       r'$\Delta y=\dfrac{\lambda D}{a}$; when $a$ is doubled, $D$ must also be doubled \quad 1\\ i.e. move the screen to twice its original distance \quad 1', '1+1')]))

# ds-SQ6 中：雙縫與光柵綜合（百分誤差比較）
lam, a, N, D = 532e-9, 0.20e-3, 500e3, 1.50
dy = lam * D / a
th = asind(lam * N)
y1 = D * tand(th)
Q.append(sq(T, 2,
    r'波長 532 nm 的綠色激光照射縫距 0.20 mm 的雙縫，屏幕與雙縫相距 1.50 m。其後把雙縫換成每 mm 有 500 條線的衍射光柵，屏幕與光柵仍相距 1.50 m。',
    r'Green laser light of wavelength 532 nm falls on a double slit of slit separation 0.20 mm, with the screen 1.50 m from the double slit. The double slit is then replaced by a diffraction grating with 500 lines per mm, and the screen is still 1.50 m from the grating.',
    [P(2, 3, r'求雙縫形成的條紋間距。', r'Find the fringe separation produced by the double slit.',
       r'$\Delta y=\dfrac{\lambda D}{a}=\dfrac{(532\times10^{-9})(1.50)}{0.20\times10^{-3}}$ \quad 1M\\ $=%s$ m $=%s$ mm \quad 1A' % (sci(dy, 3), sf(dy * 1e3, 3)),
       r'$\Delta y=\dfrac{\lambda D}{a}=\dfrac{(532\times10^{-9})(1.50)}{0.20\times10^{-3}}$ \quad 1M\\ $=%s$ m $=%s$ mm \quad 1A' % (sci(dy, 3), sf(dy * 1e3, 3)), '1M+1A'),
     P(3, 4, r'求光柵的第一級亮點與中央亮點的距離。', r'Find the distance between the first-order spot and the central spot of the grating.',
       r'$d=\dfrac{1}{500}$ mm $=2.0\times10^{-6}$ m \quad 1M\\ $\sin\theta=\dfrac{532\times10^{-9}}{2.0\times10^{-6}}$，$\theta=%s^\circ$ \quad 1M\\ $y=D\tan\theta=1.50\tan%s^\circ=%s$ m \quad 1A' % (sf(th, 3), sf(th, 3), sf(y1, 3)),
       r'$d=\dfrac{1}{500}$ mm $=2.0\times10^{-6}$ m \quad 1M\\ $\sin\theta=\dfrac{532\times10^{-9}}{2.0\times10^{-6}}$, $\theta=%s^\circ$ \quad 1M\\ $y=D\tan\theta=1.50\tan%s^\circ=%s$ m \quad 1A' % (sf(th, 3), sf(th, 3), sf(y1, 3)), '1M+1M+1A'),
     P(2, 4, r'學生用米尺量度，讀數誤差約為 $\pm1$ mm。分別估算只量一個條紋間距及量度 (b) 的距離的百分誤差，並指出哪一個方法較適合量度波長。',
       r'The student uses a metre rule with a reading error of about $\pm1$ mm. Estimate the percentage errors in measuring one fringe separation and in measuring the distance in (b), and state which method is more suitable for measuring the wavelength.',
       r'雙縫：$\dfrac{1}{%s}\times100\%%\approx%s\%%$；光柵：$\dfrac{1}{%s}\times100\%%\approx%s\%%$ \quad 1\\ 光柵的百分誤差小得多，較適合 \quad 1' % (sf(dy * 1e3, 3), sf(100 / (dy * 1e3), 2), sf(y1 * 1e3, 3), sf(100 / (y1 * 1e3), 2)),
       r'Double slit: $\dfrac{1}{%s}\times100\%%\approx%s\%%$; grating: $\dfrac{1}{%s}\times100\%%\approx%s\%%$ \quad 1\\ The grating gives a much smaller percentage error, so it is more suitable \quad 1' % (sf(dy * 1e3, 3), sf(100 / (dy * 1e3), 2), sf(y1 * 1e3, 3), sf(100 / (y1 * 1e3), 2)), '1+1')]))

# =====================================================================
# ds S 4
# =====================================================================
a, D, L28 = 0.24e-3, 1.10, 15.0
dy = L28 / 6 * 1e-3
lam = a * dy / D
Q.append(s(T, 1, 3, 4,
    r'在楊氏雙縫實驗中，縫距為 0.24 mm，屏幕與雙縫相距 1.10 m。中央亮紋同一邊的第 2 條亮紋與第 8 條亮紋中心相距 15.0 mm。求光的波長。',
    r"In a Young's double-slit experiment, the slit separation is 0.24 mm and the screen is 1.10 m from the double slit. On the same side of the central fringe, the centres of the 2nd and the 8th bright fringes are 15.0 mm apart. Find the wavelength of the light.",
    r'第 2 至第 8 條亮紋有 6 個間距：$\Delta y=\dfrac{15.0}{6}=2.5$ mm \quad 1M\\ $\lambda=\dfrac{a\Delta y}{D}=\dfrac{(0.24\times10^{-3})(2.5\times10^{-3})}{1.10}$ \quad 1M\\ $=%s$ m \quad 1A' % sci(lam, 3),
    r'From the 2nd to the 8th bright fringe there are 6 spacings: $\Delta y=\dfrac{15.0}{6}=2.5$ mm \quad 1M\\ $\lambda=\dfrac{a\Delta y}{D}=\dfrac{(0.24\times10^{-3})(2.5\times10^{-3})}{1.10}$ \quad 1M\\ $=%s$ m \quad 1A' % sci(lam, 3)))

lam, D = 532e-9, 1.80
dy = 20.0e-3 / 10
a = lam * D / dy
Q.append(s(T, 2, 2, 3,
    r'一名學生用波長 532 nm 的激光做楊氏雙縫實驗，屏幕與雙縫相距 1.80 m。他希望屏幕上 10 個條紋間距剛好佔 2.00 cm。雙縫的縫距應是多少？',
    r"A student does a Young's double-slit experiment with a laser of wavelength 532 nm. The screen is 1.80 m from the double slit. He wants 10 fringe spacings to occupy exactly 2.00 cm on the screen. What should the slit separation be?",
    r'$\Delta y=\dfrac{2.00\text{ cm}}{10}=2.00$ mm \quad 1M\\ $a=\dfrac{\lambda D}{\Delta y}=\dfrac{(532\times10^{-9})(1.80)}{2.00\times10^{-3}}=%s$ m $=%s$ mm \quad 1A' % (sci(a, 3), sf(a * 1e3, 3)),
    r'$\Delta y=\dfrac{2.00\text{ cm}}{10}=2.00$ mm \quad 1M\\ $a=\dfrac{\lambda D}{\Delta y}=\dfrac{(532\times10^{-9})(1.80)}{2.00\times10^{-3}}=%s$ m $=%s$ mm \quad 1A' % (sci(a, 3), sf(a * 1e3, 3))))

dy1, dy2, dD, a = 1.80, 2.28, 0.40, 0.35e-3
D1 = dD * dy1 / (dy2 - dy1)
lam = a * dy1 * 1e-3 / D1
Q.append(s(T, 3, 3, 4,
    r'在楊氏雙縫實驗中，縫距為 0.35 mm，條紋間距為 1.80 mm。把屏幕移離雙縫 0.40 m 後，條紋間距變為 2.28 mm。求屏幕原來與雙縫的距離，並求光的波長。',
    r"In a Young's double-slit experiment, the slit separation is 0.35 mm and the fringe separation is 1.80 mm. After the screen is moved 0.40 m farther from the double slit, the fringe separation becomes 2.28 mm. Find the original distance between the screen and the double slit, and the wavelength of the light.",
    r'$\Delta y\propto D$：$\dfrac{D}{D+0.40}=\dfrac{1.80}{2.28}$ \quad 1M\\ $D=%s$ m \quad 1A\\ $\lambda=\dfrac{a\Delta y}{D}=\dfrac{(0.35\times10^{-3})(1.80\times10^{-3})}{%s}=%s$ m \quad 1A' % (sf(D1, 3), sf(D1, 3), sci(lam, 3)),
    r'$\Delta y\propto D$: $\dfrac{D}{D+0.40}=\dfrac{1.80}{2.28}$ \quad 1M\\ $D=%s$ m \quad 1A\\ $\lambda=\dfrac{a\Delta y}{D}=\dfrac{(0.35\times10^{-3})(1.80\times10^{-3})}{%s}=%s$ m \quad 1A' % (sf(D1, 3), sf(D1, 3), sci(lam, 3))))
assert abs(D1 - 1.5) < 1e-9

lam, a, D = 650e-9, 0.26e-3, 2.0
dy = lam * D / a
Q.append(s(T, 1, 2, 3,
    r'波長 650 nm 的紅光照射縫距 0.26 mm 的雙縫，屏幕與雙縫相距 2.0 m。求中央亮紋中心與它旁邊第 1 條暗紋中心的距離。',
    r'Red light of wavelength 650 nm falls on a double slit of slit separation 0.26 mm, and the screen is 2.0 m from the double slit. Find the distance between the centre of the central bright fringe and the centre of the 1st dark fringe next to it.',
    r'$\Delta y=\dfrac{\lambda D}{a}=\dfrac{(650\times10^{-9})(2.0)}{0.26\times10^{-3}}=%s$ mm \quad 1M\\ 第 1 條暗紋與中央相距 $\dfrac{\Delta y}{2}=%s$ mm \quad 1A' % (sf(dy * 1e3, 2), sf(dy * 1e3 / 2, 2)),
    r'$\Delta y=\dfrac{\lambda D}{a}=\dfrac{(650\times10^{-9})(2.0)}{0.26\times10^{-3}}=%s$ mm \quad 1M\\ The 1st dark fringe is $\dfrac{\Delta y}{2}=%s$ mm from the centre \quad 1A' % (sf(dy * 1e3, 2), sf(dy * 1e3 / 2, 2))))

# =====================================================================
# grat 衍射光柵：MC 10
# =====================================================================
T = 'grat'
# grat-MC1 易：由 d 求每 mm 線數
d = 2.5e-6
Q.append(mc(T, 1,
    r'一塊衍射光柵的縫距為 $2.5\ \mu$m。這塊光柵每 mm 有多少條線？',
    r'A diffraction grating has a slit separation of $2.5\ \mu$m. How many lines per mm does the grating have?',
    '400', [r'$4.0\times10^{5}$', '4000', '40'], 'D',
    r'$N=\dfrac{1}{d}=\dfrac{1}{2.5\times10^{-3}\text{ mm}}=400$ 條／mm。A：這是每 m 的線數；B：這是每 cm 的線數；C：把 $2.5\ \mu$m 誤當作 $25\ \mu$m。',
    r'$N=\dfrac{1}{d}=\dfrac{1}{2.5\times10^{-3}\text{ mm}}=400$ lines per mm. A: lines per m; B: lines per cm; C: $2.5\ \mu$m wrongly taken as $25\ \mu$m.'))

# grat-MC2 易：圖樣
Q.append(mc(T, 1,
    r'一束激光垂直射向一塊每 mm 有 300 條線的衍射光柵，在光柵後的屏幕上會看到甚麼？',
    r'A laser beam falls normally on a diffraction grating with 300 lines per mm. What is seen on a screen behind the grating?',
    ('數個清晰的亮點，彼此相距頗遠，亮點之間是黑暗的', 'A few sharp bright spots, widely separated, with darkness between them'),
    [('很多條緊密而等距的明暗條紋，與雙縫的條紋一樣', 'Many closely spaced, equally spaced bright and dark fringes, the same as those of a double slit'),
     ('一條連續的彩色光譜', 'A continuous spectrum of colours'),
     ('只有一個亮點，因為光柵的線太多，光不會衍射', 'Only one bright spot, because the grating has too many lines for light to diffract')], 'A',
    r'光柵有很多條等距的狹縫，只有在 $d\sin\theta=n\lambda$ 的方向才有相長干涉，形成數個清晰、光亮而分得很開的亮點，其他方向幾乎全部相消。單色激光不會形成連續光譜；光經狹縫必定衍射。',
    r'A grating has many equally spaced slits. Constructive interference occurs only in the directions given by $d\sin\theta=n\lambda$, producing a few sharp, bright and widely separated spots; in other directions there is almost complete cancellation. Monochromatic laser light does not give a continuous spectrum, and light passing through slits always diffracts.'))

# grat-MC3 易：由 d 及 θ 求 λ
d, th = 2.0e-6, 17.5
lam = d * sind(th)
Q.append(mc(T, 1,
    r'單色光垂直射向縫距 $2.0\ \mu$m 的衍射光柵，第一級亮紋的衍射角為 $17.5^\circ$。光的波長是多少？',
    r'Monochromatic light falls normally on a diffraction grating of slit separation $2.0\ \mu$m. The first-order diffraction angle is $17.5^\circ$. What is the wavelength of the light?',
    sf(lam * 1e9, 3) + ' nm', [sf(d * tand(th) * 1e9, 3) + ' nm', sf(lam * 1e9 / 2, 3) + ' nm', sf(d * math.cos(math.radians(th)) * 1e9, 3) + ' nm'], 'B',
    r'$\lambda=d\sin\theta=(2.0\times10^{-6})\sin17.5^\circ=%s$ m $=%s$ nm。A：用了 $\tan\theta$；C：誤當作第二級；D：用了 $\cos\theta$。' % (sci(lam, 3), sf(lam * 1e9, 3)),
    r'$\lambda=d\sin\theta=(2.0\times10^{-6})\sin17.5^\circ=%s$ m $=%s$ nm. A: $\tan\theta$ used; C: taken as second order; D: $\cos\theta$ used.' % (sci(lam, 3), sf(lam * 1e9, 3))))

# grat-MC4 中：遮去激光照到的一半光柵
Q.append(mc(T, 2,
    r'激光垂直射向一塊衍射光柵，在屏幕上形成數個亮點。學生用卡紙遮住光柵的一部分，使激光只照到原來一半數目的線（激光仍垂直射向光柵，光柵的縫距不變）。屏幕上的亮點會怎樣？',
    r'A laser beam falls normally on a diffraction grating and several bright spots are formed on a screen. A student covers part of the grating with a card so that the laser beam falls on only half the number of lines as before (the beam is still normal to the grating and the slit separation is unchanged). What happens to the bright spots on the screen?',
    ('亮點的位置不變，但較暗', 'The positions of the spots are unchanged, but the spots are dimmer'),
    [('亮點之間的距離減半', 'The separation between the spots is halved'),
     ('亮點的數目減半', 'The number of spots is halved'),
     ('亮點之間的距離加倍', 'The separation between the spots is doubled')], 'C',
    r'亮點的方向由 $d\sin\theta=n\lambda$ 決定，$d$ 和 $\lambda$ 都不變，所以衍射角、亮點位置及最高級別（亮點數目）都不變。照到的狹縫較少，通過的光較少，亮點較暗。A、D：誤以為照到的線數會改變縫距 $d$；B：亮點數目由 $\dfrac{d}{\lambda}$ 決定，與照到的線數無關。',
    r'The directions of the spots are given by $d\sin\theta=n\lambda$. Since $d$ and $\lambda$ are unchanged, the diffraction angles, the positions of the spots and the highest order (number of spots) are unchanged. Fewer slits are illuminated, so less light passes and the spots are dimmer. A, D: wrongly think that the number of lines illuminated changes the slit separation $d$; B: the number of spots depends on $\dfrac{d}{\lambda}$, not on the number of lines illuminated.'))

# grat-MC5 中：屏幕移遠
Q.append(mc(T, 2,
    r'激光垂直射向一塊衍射光柵，屏幕與光柵平行，相距 1.0 m。把屏幕移至與光柵相距 2.0 m。下列哪些敘述正確？\\(1) 第一級光束的衍射角不變。\\(2) 兩個第一級亮點之間的距離加倍。\\(3) 在一塊非常闊的屏幕上，亮點的總數不變。',
    r'A laser beam falls normally on a diffraction grating. The screen is parallel to the grating and 1.0 m from it. The screen is moved to 2.0 m from the grating. Which of the following statements are correct?\\(1) The diffraction angle of the first-order beam is unchanged.\\(2) The distance between the two first-order spots is doubled.\\(3) On a very wide screen, the total number of spots is unchanged.',
    st('123'), [st('1'), st('12'), st('13')], 'D',
    r'$d\sin\theta=n\lambda$ 與屏幕位置無關，衍射角及最高級別都不變，(1)、(3) 正確。亮點位置 $y=D\tan\theta$，$D$ 加倍則 $y$ 加倍，(2) 正確。',
    r'$d\sin\theta=n\lambda$ does not depend on the screen position, so the diffraction angles and the highest order are unchanged: (1) and (3) are correct. The spot position is $y=D\tan\theta$; doubling $D$ doubles $y$: (2) is correct.'))

# grat-MC6 中：由角求頻率
N, th = 600e3, 20.5
d = 1 / N
lam = d * sind(th)
f = 3e8 / lam
Q.append(mc(T, 2,
    r'激光垂直射向每 mm 有 600 條線的衍射光柵，第一級光束的衍射角為 $20.5^\circ$。激光的頻率是多少？（光速 $=3.00\times10^{8}$ m s$^{-1}$）',
    r'A laser beam falls normally on a diffraction grating with 600 lines per mm. The first-order diffraction angle is $20.5^\circ$. What is the frequency of the laser light? (speed of light $=3.00\times10^{8}$ m s$^{-1}$)',
    r'$%s$ Hz' % sci(f, 3), [r'$%s$ Hz' % sci(3e8 / (d * tand(th)), 3), r'$%s$ Hz' % sci(f / 10, 3), r'$%s$ Hz' % sci(f * 2, 3)], 'A',
    r'$d=\dfrac{1}{600}$ mm $=1.667\times10^{-6}$ m；$\lambda=d\sin20.5^\circ=%s$ m；$f=\dfrac{c}{\lambda}=%s$ Hz。B：用了 $\tan\theta$；C：把每 mm 線數當作每 cm；D：誤當作第二級（$\lambda$ 減半）。' % (sci(lam, 3), sci(f, 3)),
    r'$d=\dfrac{1}{600}$ mm $=1.667\times10^{-6}$ m; $\lambda=d\sin20.5^\circ=%s$ m; $f=\dfrac{c}{\lambda}=%s$ Hz. B: $\tan\theta$ used; C: lines per mm taken as lines per cm; D: taken as second order (halved $\lambda$).' % (sci(lam, 3), sci(f, 3))))

# grat-MC7 中：量度光柵至亮點的斜距
N, GP, OP = 500e3, 1.25, 0.40
d = 1 / N
lam = d * OP / GP
lam_t = d * sind(atand(OP / GP))
Q.append(mc(T, 2,
    r'激光垂直射向每 mm 有 500 條線的衍射光柵。下圖是俯視圖（不按比例），O 是中央亮點，P 是第一級亮點。學生量得光柵至 P 的距離 GP 為 1.25 m，O 至 P 的距離為 0.40 m。激光的波長是多少？',
    r'A laser beam falls normally on a diffraction grating with 500 lines per mm. The figure is a top view (not to scale); O is the central spot and P is a first-order spot. The student measures the distance GP from the grating to P as 1.25 m, and the distance from O to P as 0.40 m. What is the wavelength of the laser light?',
    sf(lam * 1e9, 3) + ' nm', [sf(lam_t * 1e9, 3) + ' nm', sf(lam * 1e9 / 2, 3) + ' nm', sf(lam * 1e10, 3) + ' nm'], 'B',
    r'GP 是斜邊，所以 $\sin\theta=\dfrac{0.40}{1.25}=0.32$。$\lambda=d\sin\theta=(2.0\times10^{-6})(0.32)=%s$ nm。A：誤用 $\tan\theta=\dfrac{0.40}{1.25}$；C：誤當作第二級；D：把每 mm 線數當作每 cm。' % sf(lam * 1e9, 3),
    r'GP is the hypotenuse, so $\sin\theta=\dfrac{0.40}{1.25}=0.32$. $\lambda=d\sin\theta=(2.0\times10^{-6})(0.32)=%s$ nm. A: $\tan\theta=\dfrac{0.40}{1.25}$ wrongly used; C: taken as second order; D: lines per mm taken as lines per cm.' % sf(lam * 1e9, 3),
    fig_zh=gtop('zh', glab='衍射光柵', ang=17, ylab='0.40 m', hyp='GP = 1.25 m'),
    fig_en=gtop('en', glab='grating', ang=17, ylab='0.40 m', hyp='GP = 1.25 m')))

# grat-MC8 中：換激光，亮點位置改變
l1, y1, y2, D = 450e-9, 0.230, 0.340, 1.00
d = l1 / sind(atand(y1 / D))
l2 = d * sind(atand(y2 / D))
Q.append(mc(T, 2,
    r'激光垂直射向一塊衍射光柵，屏幕與光柵相距 1.00 m。用波長 450 nm 的激光時，第一級亮點與中央亮點相距 0.230 m；換上另一支激光後，第一級亮點與中央亮點相距 0.340 m。第二支激光的波長是多少？',
    r'A laser beam falls normally on a diffraction grating, with the screen 1.00 m from the grating. With a laser of wavelength 450 nm, the first-order spot is 0.230 m from the central spot. With another laser, the first-order spot is 0.340 m from the central spot. What is the wavelength of the second laser?',
    sf(l2 * 1e9, 3) + ' nm', [sf(450 * 0.340 / 0.230, 3) + ' nm', sf(450 * 0.230 / 0.340, 3) + ' nm', sf(d * 1e9, 3) + ' nm'], 'C',
    r'$\theta_1=\tan^{-1}0.230=%s^\circ$，$d=\dfrac{450\times10^{-9}}{\sin\theta_1}=%s$ m；$\theta_2=\tan^{-1}0.340=%s^\circ$，$\lambda_2=d\sin\theta_2=%s$ nm。A：誤以為 $y\propto\lambda$（大角度時不成立）；B：比例倒轉；D：這是 $d$。' % (sf(atand(y1), 3), sci(d, 3), sf(atand(y2), 3), sf(l2 * 1e9, 3)),
    r'$\theta_1=\tan^{-1}0.230=%s^\circ$, $d=\dfrac{450\times10^{-9}}{\sin\theta_1}=%s$ m; $\theta_2=\tan^{-1}0.340=%s^\circ$, $\lambda_2=d\sin\theta_2=%s$ nm. A: $y\propto\lambda$ wrongly assumed (not true at large angles); B: ratio inverted; D: this is $d$.' % (sf(atand(y1), 3), sci(d, 3), sf(atand(y2), 3), sf(l2 * 1e9, 3))))

# grat-MC9 難：第一級與第二級夾角 15°，求每 mm 線數
lam, dth = 532e-9, 15.0
t1 = atand(sind(dth) / (2 - math.cos(math.radians(dth))))
d = lam / sind(t1)
Nc = 1 / d / 1e3
assert abs(sind(t1 + dth) - 2 * sind(t1)) < 1e-12
Nw1 = sind(15) / lam / 1e3          # 誤把 15° 當作 θ1
Nw2 = sind(15) / 2 / lam / 1e3
Nw3 = sind(7.5) / lam / 1e3
Q.append(mc(T, 3,
    r'波長 532 nm 的激光垂直射向一塊衍射光柵。同一邊的第一級與第二級光束之間的夾角為 $15.0^\circ$。這塊光柵每 mm 約有多少條線？',
    r'Laser light of wavelength 532 nm falls normally on a diffraction grating. The angle between the first-order and the second-order beams on the same side is $15.0^\circ$. About how many lines per mm does the grating have?',
    sf(Nc, 3), [sf(Nw1, 3), sf(Nw2, 3), sf(Nw3, 3)], 'D',
    r'設第一級衍射角為 $\theta$：$\sin(\theta+15^\circ)=2\sin\theta$，得 $\tan\theta=\dfrac{\sin15^\circ}{2-\cos15^\circ}$，$\theta=%s^\circ$。$d=\dfrac{\lambda}{\sin\theta}=%s$ m，每 mm 約 %s 條線。A：誤把 $15^\circ$ 當作第一級衍射角（即誤以為 $\theta_2=2\theta_1$）；B：誤把 $15^\circ$ 當作第二級衍射角；C：誤把 $15^\circ$ 當作兩邊第一級光束之間的夾角（$\theta=7.5^\circ$）。' % (sf(t1, 3), sci(d, 3), sf(Nc, 3)),
    r'Let the first-order angle be $\theta$: $\sin(\theta+15^\circ)=2\sin\theta$, so $\tan\theta=\dfrac{\sin15^\circ}{2-\cos15^\circ}$, $\theta=%s^\circ$. $d=\dfrac{\lambda}{\sin\theta}=%s$ m, i.e. about %s lines per mm. A: $15^\circ$ wrongly taken as the first-order angle (assuming $\theta_2=2\theta_1$); B: $15^\circ$ wrongly taken as the second-order angle; C: $15^\circ$ wrongly taken as the angle between the two first-order beams ($\theta=7.5^\circ$).' % (sf(t1, 3), sci(d, 3), sf(Nc, 3))))

# grat-MC10 難：兩個最高級別條件
def nmax(Nmm, lam):
    return math.floor((1 / (Nmm * 1e3)) / lam)
cands = [500, 600, 750, 800]
ok = [c for c in cands if nmax(c, 450e-9) == 3 and nmax(c, 650e-9) == 2]
assert ok == [600]
Q.append(mc(T, 3,
    r'一名學生需要一塊衍射光柵，使波長 450 nm 的光在非常闊的屏幕上可看到的最高級別是 3，而波長 650 nm 的光的最高級別是 2。他應選用下列哪一塊光柵？',
    r'A student needs a diffraction grating such that, on a very wide screen, the highest order seen is 3 for light of wavelength 450 nm and 2 for light of wavelength 650 nm. Which of the following gratings should he choose?',
    ('每 mm 600 條線', '600 lines per mm'), [('每 mm 500 條線', '500 lines per mm'), ('每 mm 750 條線', '750 lines per mm'), ('每 mm 800 條線', '800 lines per mm')], 'B',
    r'最高級別 $n$ 是小於 $\dfrac{d}{\lambda}$ 的最大整數。500 條：$d=2000$ nm，兩者分別為 4 和 3；600 條：$d=1667$ nm，$\dfrac{1667}{450}=3.70$、$\dfrac{1667}{650}=2.56$，即 3 和 2 ✓；750 條：$d=1333$ nm，2 和 2；800 條：$d=1250$ nm，2 和 1。',
    r'The highest order $n$ is the largest integer less than $\dfrac{d}{\lambda}$. 500 lines: $d=2000$ nm, giving 4 and 3; 600 lines: $d=1667$ nm, $\dfrac{1667}{450}=3.70$, $\dfrac{1667}{650}=2.56$, giving 3 and 2 ✓; 750 lines: $d=1333$ nm, 2 and 2; 800 lines: $d=1250$ nm, 2 and 1.'))

# =====================================================================
# grat SQ 6
# =====================================================================
# grat-SQ1 中：由已知波長求光柵線數
lam, D, PP = 650e-9, 0.90, 0.620
th = atand(PP / 2 / D)
d = lam / sind(th)
Nmm = 1 / d / 1e3
nm = math.floor(d / lam)
Q.append(sq(T, 2,
    r'一塊衍射光柵上的線數標籤已經脫落。學生用波長 650 nm 的激光垂直照射它，屏幕與光柵平行，相距 0.90 m。他量得兩個第一級亮點 P 和 P$^{\prime}$ 之間的距離為 0.620 m（見下圖，不按比例）。',
    r'The label showing the number of lines on a diffraction grating has come off. A student shines a laser of wavelength 650 nm normally on it. The screen is parallel to the grating and 0.90 m from it. He measures the distance between the two first-order spots P and P$^{\prime}$ as 0.620 m (see the figure, not to scale).',
    [P(2, 3, r'求第一級光束的衍射角。', r'Find the first-order diffraction angle.',
       r'$\tan\theta=\dfrac{0.620/2}{0.90}$ \quad 1M\\ $\theta=%s^\circ$ \quad 1A' % sf(th, 3),
       r'$\tan\theta=\dfrac{0.620/2}{0.90}$ \quad 1M\\ $\theta=%s^\circ$ \quad 1A' % sf(th, 3), '1M+1A'),
     P(2, 3, r'求光柵每 mm 的線數。', r'Find the number of lines per mm of the grating.',
       r'$d=\dfrac{\lambda}{\sin\theta}=\dfrac{650\times10^{-9}}{\sin%s^\circ}=%s$ m \quad 1M\\ 每 mm 線數 $=\dfrac{1}{d}\approx%s$ \quad 1A' % (sf(th, 3), sci(d, 3), sf(Nmm, 3)),
       r'$d=\dfrac{\lambda}{\sin\theta}=\dfrac{650\times10^{-9}}{\sin%s^\circ}=%s$ m \quad 1M\\ Lines per mm $=\dfrac{1}{d}\approx%s$ \quad 1A' % (sf(th, 3), sci(d, 3), sf(Nmm, 3)), '1M+1A'),
     P(2, 3, r'若屏幕非常闊，屏幕上共可看到多少個亮點？', r'If the screen is very wide, how many bright spots can be seen on it in total?',
       r'$n\le\dfrac{d}{\lambda}=%s$，最高級別 $=%d$ \quad 1M\\ 亮點總數 $=2(%d)+1=%d$ \quad 1A' % (sf(d / lam, 3), nm, nm, 2 * nm + 1),
       r'$n\le\dfrac{d}{\lambda}=%s$, highest order $=%d$ \quad 1M\\ Total number of spots $=2(%d)+1=%d$ \quad 1A' % (sf(d / lam, 3), nm, nm, 2 * nm + 1), '1M+1A')],
    fig_zh=gtop('zh', glab='衍射光柵', D='0.90 m', ang=19, PPlab='0.620 m'),
    fig_en=gtop('en', glab='grating', D='0.90 m', ang=19, PPlab='0.620 m')))

# grat-SQ2 易
lam, N, D = 532e-9, 300e3, 2.00
d = 1 / N
th = asind(lam / d)
PPd = 2 * D * tand(th)
Q.append(sq(T, 1,
    r'波長 532 nm 的綠色激光垂直射向每 mm 有 300 條線的衍射光柵，屏幕與光柵平行，相距 2.00 m。',
    r'Green laser light of wavelength 532 nm falls normally on a diffraction grating with 300 lines per mm. The screen is parallel to the grating and 2.00 m from it.',
    [P(1, 2, r'求光柵的縫距 $d$。', r'Find the slit separation $d$ of the grating.',
       r'$d=\dfrac{1}{300}$ mm $=%s$ m \quad 1A' % sci(d, 3), r'$d=\dfrac{1}{300}$ mm $=%s$ m \quad 1A' % sci(d, 3), '1A'),
     P(2, 3, r'求第一級光束的衍射角。', r'Find the first-order diffraction angle.',
       r'$\sin\theta=\dfrac{\lambda}{d}=\dfrac{532\times10^{-9}}{%s}$ \quad 1M\\ $\theta=%s^\circ$ \quad 1A' % (sci(d, 3), sf(th, 3)),
       r'$\sin\theta=\dfrac{\lambda}{d}=\dfrac{532\times10^{-9}}{%s}$ \quad 1M\\ $\theta=%s^\circ$ \quad 1A' % (sci(d, 3), sf(th, 3)), '1M+1A'),
     P(2, 3, r'求屏幕上兩個第一級亮點之間的距離。', r'Find the distance between the two first-order spots on the screen.',
       r'$y=D\tan\theta=2.00\tan%s^\circ=%s$ m \quad 1M\\ 距離 $=2y=%s$ m \quad 1A' % (sf(th, 3), sf(D * tand(th), 3), sf(PPd, 3)),
       r'$y=D\tan\theta=2.00\tan%s^\circ=%s$ m \quad 1M\\ Distance $=2y=%s$ m \quad 1A' % (sf(th, 3), sf(D * tand(th), 3), sf(PPd, 3)), '1M+1A')]))

# grat-SQ3 易：預測改變
Q.append(sq(T, 1,
    r'紅色激光垂直射向一塊衍射光柵，在平行於光柵的屏幕上形成數個亮點。下列各分題只作出所述的改變。',
    r'A red laser beam falls normally on a diffraction grating and forms several bright spots on a screen parallel to the grating. In each part below, only the stated change is made.',
    [P(2, 3, r'把紅色激光換成綠色激光。亮點的位置怎樣改變？用 $d\sin\theta=n\lambda$ 解釋。',
       r'The red laser is replaced by a green laser. How do the positions of the spots change? Explain using $d\sin\theta=n\lambda$.',
       r'綠光波長較短，$d$ 和 $n$ 不變時 $\sin\theta$ 較小 \quad 1\\ 衍射角較小，各亮點移近中央亮點 \quad 1',
       r'Green light has a shorter wavelength; with $d$ and $n$ unchanged, $\sin\theta$ is smaller \quad 1\\ The diffraction angles are smaller, so the spots move closer to the central spot \quad 1', '1+1'),
     P(2, 3, r'把光柵換成每 mm 線數較多的光柵。亮點之間的距離及亮點的總數怎樣改變？',
       r'The grating is replaced by one with more lines per mm. How do the distances between the spots and the total number of spots change?',
       r'$d$ 較小，$\sin\theta$ 較大，亮點分得較開 \quad 1\\ 最高級別 $\le\dfrac{d}{\lambda}$ 較小，亮點總數減少（或不變）\quad 1',
       r'$d$ is smaller, so $\sin\theta$ is larger and the spots are farther apart \quad 1\\ The highest order $\le\dfrac{d}{\lambda}$ is smaller, so the total number of spots decreases (or stays the same) \quad 1', '1+1'),
     P(1, 2, r'把屏幕移近光柵。第一級光束的衍射角會改變嗎？', r'The screen is moved closer to the grating. Does the first-order diffraction angle change?',
       r'不變，衍射角只由 $d$、$n$ 及 $\lambda$ 決定（亮點只是較近中央）\quad 1',
       r'No. The diffraction angle depends only on $d$, $n$ and $\lambda$ (the spots are just closer to the centre) \quad 1', '1')]))

# grat-SQ4 難：屏幕移動兩個位置求 θ
y1, y2, dD, N = 0.45, 0.65, 0.50, 600e3
tt = (y2 - y1) / dD
th = atand(tt)
lam = (1 / N) * sind(th)
D1 = y1 / tt
Q.append(sq(T, 3,
    r'激光垂直射向每 mm 有 600 條線的衍射光柵。學生不容易準確量度光柵與屏幕的距離，於是先把屏幕放在位置 1，量得第一級亮點與中央亮點相距 0.45 m；再把屏幕向後移 0.50 m 至位置 2，量得相距 0.65 m（見下圖，不按比例）。',
    r'A laser beam falls normally on a diffraction grating with 600 lines per mm. The student finds it hard to measure the grating-to-screen distance accurately. With the screen at position 1, the first-order spot is 0.45 m from the central spot. The screen is then moved back by 0.50 m to position 2, where the distance is 0.65 m (see the figure, not to scale).',
    [P(2, 3, r'證明第一級光束的 $\tan\theta=0.40$。', r'Show that $\tan\theta=0.40$ for the first-order beam.',
       r'$y=D\tan\theta$，所以 $y$ 的改變 $=(D$ 的改變$)\tan\theta$ \quad 1M\\ $\tan\theta=\dfrac{0.65-0.45}{0.50}=0.40$ \quad 1',
       r'$y=D\tan\theta$, so the change in $y=$ (change in $D$) $\tan\theta$ \quad 1M\\ $\tan\theta=\dfrac{0.65-0.45}{0.50}=0.40$ \quad 1', '1M+1'),
     P(2, 3, r'求激光的波長。', r'Find the wavelength of the laser light.',
       r'$\theta=\tan^{-1}0.40=%s^\circ$ \quad 1M\\ $\lambda=d\sin\theta=\dfrac{1}{600\times10^{3}}\sin%s^\circ=%s$ m \quad 1A' % (sf(th, 3), sf(th, 3), sci(lam, 3)),
       r'$\theta=\tan^{-1}0.40=%s^\circ$ \quad 1M\\ $\lambda=d\sin\theta=\dfrac{1}{600\times10^{3}}\sin%s^\circ=%s$ m \quad 1A' % (sf(th, 3), sf(th, 3), sci(lam, 3)), '1M+1A'),
     P(1, 2, r'求位置 1 與光柵的距離。', r'Find the distance of position 1 from the grating.',
       r'$D_1=\dfrac{0.45}{0.40}=%s$ m \quad 1A' % sf(D1, 3), r'$D_1=\dfrac{0.45}{0.40}=%s$ m \quad 1A' % sf(D1, 3), '1A'),
     P(1, 2, r'這方法有甚麼好處？', r'What is the advantage of this method?',
       r'只需量度屏幕移動的距離，不用知道光柵的準確位置（避免量度 $D$ 的誤差）\quad 1',
       r'Only the distance moved by the screen is needed; the exact position of the grating need not be known (avoiding the error in measuring $D$) \quad 1', '1')],
    fig_zh=gtop2('zh', '衍射光柵', '$D_1$', '0.50 m', '0.45 m', '0.65 m'),
    fig_en=gtop2('en', 'grating', '$D_1$', '0.50 m', '0.45 m', '0.65 m')))

# grat-SQ5 中：兩塊光柵
NP, thP = 300e3, 11.0
lam = (1 / NP) * sind(thP)
NQ = 2 * NP
nQ = math.floor((1 / NQ) / lam)
Q.append(sq(T, 2,
    r'同一支激光先後垂直射向光柵 P（每 mm 300 條線）及光柵 Q（線數未知）。用光柵 P 時，第一級光束的衍射角為 $11.0^\circ$。用光柵 Q 時，第一級光束的方向剛好與用光柵 P 時的第二級光束相同。',
    r'The same laser beam falls normally on grating P (300 lines per mm) and then on grating Q (unknown number of lines). With grating P, the first-order diffraction angle is $11.0^\circ$. With grating Q, the first-order beam is in exactly the same direction as the second-order beam with grating P.',
    [P(2, 3, r'求激光的波長。', r'Find the wavelength of the laser light.',
       r'$\lambda=d_P\sin\theta=\dfrac{1}{300\times10^{3}}\sin11.0^\circ$ \quad 1M\\ $=%s$ m \quad 1A' % sci(lam, 3),
       r'$\lambda=d_P\sin\theta=\dfrac{1}{300\times10^{3}}\sin11.0^\circ$ \quad 1M\\ $=%s$ m \quad 1A' % sci(lam, 3), '1M+1A'),
     P(2, 3, r'求光柵 Q 每 mm 的線數。', r'Find the number of lines per mm of grating Q.',
       r'同一角度：$d_Q\sin\theta=1\lambda$，$d_P\sin\theta=2\lambda$，所以 $d_Q=\dfrac{d_P}{2}$ \quad 1M\\ Q 每 mm 有 600 條線 \quad 1A',
       r'Same angle: $d_Q\sin\theta=1\lambda$ and $d_P\sin\theta=2\lambda$, so $d_Q=\dfrac{d_P}{2}$ \quad 1M\\ Q has 600 lines per mm \quad 1A', '1M+1A'),
     P(2, 3, r'用光柵 Q 時，在非常闊的屏幕上共可看到多少個亮點？', r'With grating Q, how many spots can be seen in total on a very wide screen?',
       r'$\dfrac{d_Q}{\lambda}=\dfrac{1.667\times10^{-6}}{%s}=%s$，最高級別 $=%d$ \quad 1M\\ 亮點總數 $=%d$ \quad 1A' % (sci(lam, 3), sf((1 / NQ) / lam, 3), nQ, 2 * nQ + 1),
       r'$\dfrac{d_Q}{\lambda}=\dfrac{1.667\times10^{-6}}{%s}=%s$, highest order $=%d$ \quad 1M\\ Total number of spots $=%d$ \quad 1A' % (sci(lam, 3), sf((1 / NQ) / lam, 3), nQ, 2 * nQ + 1), '1M+1A')]))

# grat-SQ6 中：有限闊度的屏幕
lam, N, D, W = 650e-9, 400e3, 0.80, 1.60
d = 1 / N
ths = [asind(n * lam / d) for n in (1, 2, 3)]
ys = [D * tand(t) for t in ths]
nmax_ = math.floor(d / lam)
assert ys[1] < W / 2 < ys[2] and nmax_ == 3
Q.append(sq(T, 2,
    r'波長 650 nm 的激光垂直射向每 mm 有 400 條線的衍射光柵。屏幕與光柵平行，相距 0.80 m；屏幕闊 1.60 m，中央對準激光束（見下圖，不按比例）。',
    r'Laser light of wavelength 650 nm falls normally on a diffraction grating with 400 lines per mm. The screen is parallel to the grating and 0.80 m from it. The screen is 1.60 m wide and its centre is in line with the laser beam (see the figure, not to scale).',
    [P(2, 3, r'求第一級、第二級及第三級光束的衍射角。', r'Find the diffraction angles of the first-, second- and third-order beams.',
       r'$d=2.5\times10^{-6}$ m，$\sin\theta_n=\dfrac{n\lambda}{d}$ \quad 1M\\ $\theta_1=%s^\circ$，$\theta_2=%s^\circ$，$\theta_3=%s^\circ$ \quad 1A' % (sf(ths[0], 3), sf(ths[1], 3), sf(ths[2], 3)),
       r'$d=2.5\times10^{-6}$ m, $\sin\theta_n=\dfrac{n\lambda}{d}$ \quad 1M\\ $\theta_1=%s^\circ$, $\theta_2=%s^\circ$, $\theta_3=%s^\circ$ \quad 1A' % (sf(ths[0], 3), sf(ths[1], 3), sf(ths[2], 3)), '1M+1A'),
     P(2, 4, r'哪些級別的亮點會落在屏幕上？試以計算說明。', r'Which orders of spots fall on the screen? Show your calculation.',
       r'$y_n=D\tan\theta_n$：$y_1=%s$ m，$y_2=%s$ m，$y_3=%s$ m \quad 1M\\ 屏幕每邊只闊 0.80 m，所以只有第 0、1、2 級在屏幕上，第三級落在屏幕外 \quad 1A' % (sf(ys[0], 3), sf(ys[1], 3), sf(ys[2], 3)),
       r'$y_n=D\tan\theta_n$: $y_1=%s$ m, $y_2=%s$ m, $y_3=%s$ m \quad 1M\\ Each side of the screen is only 0.80 m wide, so only orders 0, 1 and 2 fall on the screen; the third order misses it \quad 1A' % (sf(ys[0], 3), sf(ys[1], 3), sf(ys[2], 3)), '1M+1A'),
     P(2, 3, r'屏幕上共有多少個亮點？若換上一塊非常闊的屏幕，又會有多少個？',
       r'How many spots are there on the screen in total? How many would there be on a very wide screen?',
       r'屏幕上：$2(2)+1=5$ 個 \quad 1A\\ 非常闊的屏幕：$\dfrac{d}{\lambda}=%s$，最高級別 3，共 7 個 \quad 1A' % sf(d / lam, 3),
       r'On the screen: $2(2)+1=5$ \quad 1A\\ Very wide screen: $\dfrac{d}{\lambda}=%s$, highest order 3, so 7 spots \quad 1A' % sf(d / lam, 3), '1A+1A')],
    fig_zh=gtop('zh', glab='衍射光柵', D='0.80 m', ang=15.07, orders=0, width='1.60 m', plabels=False),
    fig_en=gtop('en', glab='grating', D='0.80 m', ang=15.07, orders=0, width='1.60 m', plabels=False)))

# =====================================================================
# grat S 4
# =====================================================================
lam, N = 532e-9, 250e3
th2 = asind(2 * lam * N)
Q.append(s(T, 1, 2, 3,
    r'波長 532 nm 的激光垂直射向每 mm 有 250 條線的衍射光柵。求第二級亮點的衍射角。',
    r'Laser light of wavelength 532 nm falls normally on a diffraction grating with 250 lines per mm. Find the diffraction angle of the second-order spot.',
    r'$d=\dfrac{1}{250}$ mm $=4.0\times10^{-6}$ m；$\sin\theta=\dfrac{2\lambda}{d}=\dfrac{2(532\times10^{-9})}{4.0\times10^{-6}}=%s$ \quad 1M\\ $\theta=%s^\circ$ \quad 1A' % (sf(2 * lam * N, 3), sf(th2, 3)),
    r'$d=\dfrac{1}{250}$ mm $=4.0\times10^{-6}$ m; $\sin\theta=\dfrac{2\lambda}{d}=\dfrac{2(532\times10^{-9})}{4.0\times10^{-6}}=%s$ \quad 1M\\ $\theta=%s^\circ$ \quad 1A' % (sf(2 * lam * N, 3), sf(th2, 3))))

lam, N = 450e-9, 1.0e5
d = 1 / N
nm = math.floor(d / lam)
Q.append(s(T, 2, 2, 3,
    r'波長 450 nm 的光垂直射向一塊每 m 有 $1.0\times10^{5}$ 條線的衍射光柵，屏幕非常闊。求屏幕上亮點的總數。',
    r'Light of wavelength 450 nm falls normally on a diffraction grating with $1.0\times10^{5}$ lines per m. The screen is very wide. Find the total number of bright spots on the screen.',
    r'$d=\dfrac{1}{1.0\times10^{5}}=1.0\times10^{-5}$ m；$n\le\dfrac{d}{\lambda}=%s$，最高級別 $=%d$ \quad 1M\\ 亮點總數 $=2(%d)+1=%d$ \quad 1A' % (sf(d / lam, 3), nm, nm, 2 * nm + 1),
    r'$d=\dfrac{1}{1.0\times10^{5}}=1.0\times10^{-5}$ m; $n\le\dfrac{d}{\lambda}=%s$, highest order $=%d$ \quad 1M\\ Total number of spots $=2(%d)+1=%d$ \quad 1A' % (sf(d / lam, 3), nm, nm, 2 * nm + 1)))

lam, y, D = 470e-9, 0.180, 1.00
th = atand(y / D)
d = lam / sind(th)
Q.append(s(T, 2, 3, 4,
    r'波長 470 nm 的藍光垂直射向一塊衍射光柵，屏幕與光柵平行，相距 1.00 m。第一級亮點與中央亮點相距 0.180 m。求光柵每 mm 的線數。',
    r'Blue light of wavelength 470 nm falls normally on a diffraction grating. The screen is parallel to the grating and 1.00 m from it. The first-order spot is 0.180 m from the central spot. Find the number of lines per mm of the grating.',
    r'$\tan\theta=\dfrac{0.180}{1.00}$，$\theta=%s^\circ$ \quad 1M\\ $d=\dfrac{\lambda}{\sin\theta}=%s$ m \quad 1M\\ 每 mm 線數 $=\dfrac{1}{d}\approx%s$ \quad 1A' % (sf(th, 3), sci(d, 3), sf(1 / d / 1e3, 3)),
    r'$\tan\theta=\dfrac{0.180}{1.00}$, $\theta=%s^\circ$ \quad 1M\\ $d=\dfrac{\lambda}{\sin\theta}=%s$ m \quad 1M\\ Lines per mm $=\dfrac{1}{d}\approx%s$ \quad 1A' % (sf(th, 3), sci(d, 3), sf(1 / d / 1e3, 3))))

N, D = 600e3, 0.60
tb, tr = asind(450e-9 * N), asind(650e-9 * N)
yb, yr = D * tand(tb), D * tand(tr)
Q.append(s(T, 3, 3, 4,
    r'一束只含波長 450 nm 及 650 nm 兩種光的光垂直射向每 mm 有 600 條線的衍射光柵，屏幕與光柵平行，相距 0.60 m。求屏幕上同一邊兩種光的第一級亮點之間的距離。',
    r'A beam containing only light of wavelengths 450 nm and 650 nm falls normally on a diffraction grating with 600 lines per mm. The screen is parallel to the grating and 0.60 m from it. Find the distance on the screen between the first-order spots of the two colours on the same side.',
    r'$\sin\theta=\lambda N$：$\theta_{450}=%s^\circ$，$\theta_{650}=%s^\circ$ \quad 1M\\ $y=D\tan\theta$：$%s$ m 及 $%s$ m \quad 1M\\ 距離 $=%s$ m \quad 1A' % (sf(tb, 3), sf(tr, 3), sf(yb, 3), sf(yr, 3), sf(yr - yb, 2)),
    r'$\sin\theta=\lambda N$: $\theta_{450}=%s^\circ$, $\theta_{650}=%s^\circ$ \quad 1M\\ $y=D\tan\theta$: $%s$ m and $%s$ m \quad 1M\\ Distance $=%s$ m \quad 1A' % (sf(tb, 3), sf(tr, 3), sf(yb, 3), sf(yr, 3), sf(yr - yb, 2))))

# =====================================================================
# exp 量度光波長的實驗：MC 30
# =====================================================================
T = 'exp'
# exp-MC1 易
Q.append(mc(T, 1,
    r'在雙縫干涉實驗中，雙縫與屏幕的距離 $D$ 約為 1.5 m。量度 $D$ 最適合用下列哪一種儀器？',
    r'In a double-slit interference experiment, the distance $D$ between the double slit and the screen is about 1.5 m. Which instrument is most suitable for measuring $D$?',
    ('米尺或捲尺', 'A metre rule or a measuring tape'),
    [('游標卡尺', 'A vernier caliper'), ('千分尺', 'A micrometer screw gauge'), ('量角器', 'A protractor')], 'A',
    r'約 1.5 m 的長度要用米尺或捲尺量度，量度誤差約 $\pm1$ mm，百分誤差很小。游標卡尺和千分尺只能量度幾 cm 以內的長度；量角器量度角度。',
    r'A length of about 1.5 m is measured with a metre rule or measuring tape; the error of about $\pm1$ mm gives a very small percentage error. A vernier caliper and a micrometer can only measure lengths up to a few cm; a protractor measures angles.'))

# exp-MC2 易
Q.append(mc(T, 1,
    r'做雙縫干涉實驗量度激光的波長時，通常會把實驗室的燈關掉。主要原因是甚麼？',
    r'When doing a double-slit interference experiment to measure the wavelength of laser light, the laboratory lights are usually switched off. What is the main reason?',
    ('令條紋與背景對比更明顯，容易看清楚及量度', 'To make the fringes stand out against the background so that they are easy to see and measure'),
    [('激光只在黑暗中才是相干的', 'Laser light is coherent only in the dark'),
     ('黑暗中條紋間距會變大', 'The fringe separation becomes larger in the dark'),
     ('室內燈光會改變激光的波長', 'Room light would change the wavelength of the laser')], 'C',
    r'室內燈光會照亮屏幕，令暗紋不夠暗，條紋不清楚。關燈後亮紋與暗紋對比明顯，方便找出亮紋中心。燈光不會改變激光的相干性、波長或條紋間距。',
    r'Room light illuminates the screen so that the dark fringes are not dark and the fringes are unclear. In the dark, bright and dark fringes contrast clearly, making it easier to locate the centres of the bright fringes. Room light does not change the coherence, the wavelength or the fringe separation.'))

# exp-MC3 易
Q.append(mc(T, 1,
    r'在雙縫干涉實驗中，屏幕通常放在離雙縫 1 m 以上的位置。這樣做的主要原因是甚麼？',
    r'In a double-slit interference experiment, the screen is usually placed more than 1 m from the double slit. What is the main reason?',
    ('$\\Delta y\\propto D$，條紋間距較大，量度的百分誤差較小', '$\\Delta y\\propto D$, so the fringe separation is larger and the percentage error in measuring it is smaller'),
    [('$D$ 較大時條紋較光亮', 'The fringes are brighter when $D$ is larger'),
     ('$D$ 較大時光的波長較長', 'The wavelength of the light is longer when $D$ is larger'),
     ('$D$ 較小時兩條狹縫的光不相干', 'The light from the two slits is not coherent when $D$ is small')], 'B',
    r'$\Delta y=\dfrac{\lambda D}{a}$，$D$ 大則 $\Delta y$ 大；尺的量度誤差不變，百分誤差便較小。$D$ 越大光散得越開，條紋反而較暗；波長及相干性與 $D$ 無關。',
    r'$\Delta y=\dfrac{\lambda D}{a}$, so a larger $D$ gives a larger $\Delta y$; with the same ruler error, the percentage error is smaller. A larger $D$ actually makes the fringes dimmer as the light spreads more; the wavelength and coherence do not depend on $D$.'))

# exp-MC4 易
Q.append(mc(T, 1,
    r'在雙縫干涉實驗中，學生改變雙縫與屏幕的距離 $D$，量度條紋間距 $\Delta y$，並畫出 $\Delta y$ 對 $D$ 的線圖，得到一條通過原點的直線。線的斜率等於甚麼？（$a$ 為縫距，$\lambda$ 為波長）',
    r'In a double-slit interference experiment, a student varies the slit-to-screen distance $D$, measures the fringe separation $\Delta y$ and plots a graph of $\Delta y$ against $D$. A straight line through the origin is obtained. What does the slope equal? ($a$ is the slit separation and $\lambda$ is the wavelength.)',
    r'$\dfrac{\lambda}{a}$', [r'$\lambda$', r'$\dfrac{a}{\lambda}$', r'$\lambda a$'], 'D',
    r'$\Delta y=\left(\dfrac{\lambda}{a}\right)D$，與 $y=mx$ 比較，斜率 $m=\dfrac{\lambda}{a}$，所以 $\lambda=$ 斜率 $\times a$。',
    r'$\Delta y=\left(\dfrac{\lambda}{a}\right)D$; comparing with $y=mx$, the slope $m=\dfrac{\lambda}{a}$, so $\lambda=$ slope $\times a$.'))

# exp-MC5 易
Q.append(mc(T, 1,
    r'在衍射光柵實驗中，學生用米尺量度兩個第一級亮點 P 和 P$^{\prime}$ 之間的距離，再除以 2，作為第一級亮點與中央亮點的距離 $y$，而不直接量度 $y$。這樣做的主要好處是甚麼？',
    r'In a diffraction grating experiment, a student uses a metre rule to measure the distance between the two first-order spots P and P$^{\prime}$ and then divides it by 2 to obtain the distance $y$ between a first-order spot and the central spot, instead of measuring $y$ directly. What is the main advantage of doing so?',
    ('量度的距離較長，百分誤差較小', 'A longer distance is measured, so the percentage error is smaller'),
    [('可以令衍射角加倍，亮點分得較開', 'It doubles the diffraction angle so the spots are farther apart'),
     ('中央亮點太暗，無法用來量度', 'The central spot is too dim to be used for measurement'),
     (r'公式 $d\sin\theta=n\lambda$ 只適用於 PP$^{\prime}$', r'The formula $d\sin\theta=n\lambda$ applies only to PP$^{\prime}$')], 'A',
    r'PP$^{\prime}=2y$，距離較長，而米尺的量度誤差不變，所以百分誤差較小（亦不用準確找出中央亮點的中心）。衍射角只由 $d$、$n$、$\lambda$ 決定；中央亮點是最亮的亮點；公式適用於每一級亮點。',
    r'PP$^{\prime}=2y$ is a longer distance while the error of the metre rule is the same, so the percentage error is smaller (and the centre of the central spot need not be located accurately). The diffraction angle depends only on $d$, $n$ and $\lambda$; the central spot is the brightest; the formula applies to every order.'))

# exp-MC6 易：安全
Q.append(mc(T, 1,
    r'在實驗室用激光做光柵實驗時，下列哪些是適當的安全措施？\\(1) 使激光束保持水平，並低於眼睛的高度。\\(2) 實驗前除下手錶等會反光的物件。\\(3) 用屏幕擋住光束，不讓光束射出實驗枱以外。',
    r'Which of the following are suitable safety precautions when doing a grating experiment with a laser in the laboratory?\\(1) Keep the laser beam horizontal and below eye level.\\(2) Remove reflective objects such as watches before the experiment.\\(3) Block the beam with a screen so that it does not travel beyond the bench.',
    st('123'), [st('12'), st('13'), st('23')], 'C',
    r'三項都可以減少激光直接或經反射射入眼睛的機會：光束低於眼睛高度、移走反光物件，以及在光束末端用屏幕擋住光。',
    r'All three reduce the chance of laser light entering the eyes directly or by reflection: keeping the beam below eye level, removing reflective objects and stopping the beam with a screen.'))

# exp-MC7 易
Q.append(mc(T, 1,
    r'學生用一塊已知每 mm 線數的衍射光柵量度激光的波長。他除了 $N$ 以外，最少還需要量度哪些量？',
    r'A student uses a diffraction grating with a known number of lines per mm to measure the wavelength of a laser. Apart from $N$, what is the minimum he needs to measure?',
    ('光柵與屏幕的距離，以及兩個第一級亮點之間的距離', 'The distance between the grating and the screen, and the distance between the two first-order spots'),
    [('只需光柵與屏幕的距離', 'Only the distance between the grating and the screen'),
     ('光柵的闊度及光柵與屏幕的距離', 'The width of the grating and the distance between the grating and the screen'),
     ('亮點的光度及光柵與屏幕的距離', 'The brightness of the spots and the distance between the grating and the screen')], 'B',
    r'由兩個第一級亮點的距離 $2y$ 及光柵與屏幕的距離 $D$，得 $\tan\theta=\dfrac{y}{D}$，再用 $d\sin\theta=\lambda$ 求波長。光柵闊度及亮點光度與計算無關。',
    r'From the distance $2y$ between the two first-order spots and the grating-to-screen distance $D$, $\tan\theta=\dfrac{y}{D}$; then $d\sin\theta=\lambda$ gives the wavelength. The width of the grating and the brightness of the spots are not needed.'))

# exp-MC8 易：控制變數
Q.append(mc(T, 1,
    r'一名學生想用雙縫研究條紋間距 $\Delta y$ 與光的波長 $\lambda$ 的關係，於是先後使用紅、綠、藍三支激光。為了公平測試，他應保持哪些量不變？',
    r"A student wants to use a double slit to investigate how the fringe separation $\Delta y$ depends on the wavelength $\lambda$ of light, so he uses red, green and blue lasers in turn. To make it a fair test, which quantities should he keep constant?",
    ('縫距 $a$ 及雙縫與屏幕的距離 $D$', 'The slit separation $a$ and the slit-to-screen distance $D$'),
    [('$\\lambda$ 及 $D$', '$\\lambda$ and $D$'), ('只需保持 $a$ 不變', 'Only $a$'), ('激光的功率及 $\\lambda$', 'The power of the laser and $\\lambda$')], 'D',
    r'$\lambda$ 是自變量，$\Delta y$ 是應變量；$\Delta y=\dfrac{\lambda D}{a}$ 還受 $a$ 和 $D$ 影響，所以 $a$ 和 $D$ 要保持不變。$\lambda$ 是要改變的量，不能保持不變。',
    r'$\lambda$ is the independent variable and $\Delta y$ the dependent variable. Since $\Delta y=\dfrac{\lambda D}{a}$ also depends on $a$ and $D$, these must be kept constant. $\lambda$ is the quantity being changed, so it cannot be kept constant.'))

# exp-MC9 易：隨機誤差
Q.append(mc(T, 1,
    r'在雙縫干涉實驗中量度條紋間距時，下列哪一項是隨機誤差的來源？',
    r'Which of the following is a source of random error when measuring the fringe separation in a double-slit interference experiment?',
    ('亮紋的邊緣模糊，每次判斷亮紋中心的位置都略有不同', 'The edges of the bright fringes are blurred, so the judged position of a fringe centre differs slightly each time'),
    [('米尺的零點有偏差', 'The metre rule has a zero error'),
     ('每次都由激光筆前端而不是由雙縫量度 $D$', '$D$ is always measured from the front of the laser pointer instead of from the double slit'),
     ('計算時用了錯誤的縫距數值', 'A wrong value of the slit separation is used in the calculation')], 'A',
    r'判斷模糊亮紋的中心，每次的偏差大小和方向都不同，屬隨機誤差，可用多次量度取平均減少。B、C、D 每次都令結果偏向同一方向，屬系統誤差。',
    r'Judging the centre of a blurred fringe gives deviations that vary in size and direction each time, which is a random error and can be reduced by averaging repeated readings. B, C and D shift the result in the same direction every time, so they are systematic errors.'))

# exp-MC10 中：sinθ–n 線圖
N, lam = 400e3, 600e-9
k = lam * N
assert abs(k - 0.24) < 1e-9
g = grid_graph(5, 8, 1, 0.1, '$n$', r'$\sin\theta$', pts=[(n, k * n) for n in (1, 2, 3)], lines=[((0, 0), (3.3, k * 3.3))], xfmt='%.0f', yfmt='%.1f')
Nmm = k / lam / 1e3
Q.append(mc(T, 2,
    r'波長 600 nm 的激光垂直射向一塊衍射光柵。學生量度各級亮點的衍射角 $\theta$，畫出 $\sin\theta$ 對級別 $n$ 的線圖如下。這塊光柵每 mm 有多少條線？',
    r'A laser beam of wavelength 600 nm falls normally on a diffraction grating. A student measures the diffraction angle $\theta$ of each order and plots $\sin\theta$ against the order $n$ as shown. How many lines per mm does the grating have?',
    '%.0f' % Nmm, [r'$%s$' % sci(Nmm * 1e3, 2), '%.0f' % (Nmm / 2), '%.0f' % (Nmm * 10)], 'B',
    r'斜率 $=\dfrac{0.72}{3}=0.24=\dfrac{\lambda}{d}$。$d=\dfrac{600\times10^{-9}}{0.24}=2.5\times10^{-6}$ m $=2.5\times10^{-3}$ mm，每 mm 線數 $=\dfrac{1}{d}=%.0f$。A：這是每 m 的線數；C：誤以為斜率是 $\dfrac{2\lambda}{d}$；D：把 600 nm 誤換成 $6.0\times10^{-8}$ m。' % Nmm,
    r'Slope $=\dfrac{0.72}{3}=0.24=\dfrac{\lambda}{d}$. $d=\dfrac{600\times10^{-9}}{0.24}=2.5\times10^{-6}$ m $=2.5\times10^{-3}$ mm, so the number of lines per mm $=\dfrac{1}{d}=%.0f$. A: this is the number of lines per m; C: slope wrongly taken as $\dfrac{2\lambda}{d}$; D: 600 nm wrongly converted to $6.0\times10^{-8}$ m.' % Nmm,
    fig=g))

# exp-MC11 中：Δy–D 線圖
pts7 = [(0.5, 1.05), (1.0, 1.95), (1.5, 3.05), (2.0, 3.95), (2.5, 5.0)]
g = grid_graph(5, 6, 0.5, 1.0, '$D$ / m', r'$\Delta y$ / mm', pts=pts7, lines=[((0, 0), (2.6, 5.2))], yfmt='%.0f')
lam = 640e-9
a_mm = lam / 2.0e-3 * 1e3
Q.append(mc(T, 2,
    r'學生用波長 640 nm 的激光做雙縫干涉實驗，以找出一塊雙縫的縫距。他改變雙縫與屏幕的距離 $D$，量度條紋間距 $\Delta y$，畫出下圖的最佳擬合直線。雙縫的縫距是多少？',
    r'A student uses a laser of wavelength 640 nm in a double-slit interference experiment to find the slit separation of a double slit. He varies the slit-to-screen distance $D$, measures the fringe separation $\Delta y$ and draws the best-fit line shown. What is the slit separation?',
    sf(a_mm, 2) + ' mm', [sf(a_mm / 10, 2) + ' mm', sf(a_mm * 10, 2) + ' mm', r'$%s$ mm' % sci(a_mm / 1e3, 2)], 'B',
    r'由線上兩點 (0, 0) 及 (2.5, 5.0)：斜率 $=\dfrac{5.0\times10^{-3}}{2.5}=2.0\times10^{-3}=\dfrac{\lambda}{a}$。$a=\dfrac{640\times10^{-9}}{2.0\times10^{-3}}=3.2\times10^{-4}$ m $=%s$ mm。A、C：單位換算錯誤（差 10 倍）；D：沒有把斜率的 mm 換算成 m（用了斜率 2.0）。' % sf(a_mm, 2),
    r'From the points (0, 0) and (2.5, 5.0) on the line: slope $=\dfrac{5.0\times10^{-3}}{2.5}=2.0\times10^{-3}=\dfrac{\lambda}{a}$. $a=\dfrac{640\times10^{-9}}{2.0\times10^{-3}}=3.2\times10^{-4}$ m $=%s$ mm. A, C: unit errors (a factor of 10); D: the mm in the slope not converted to m (slope 2.0 used).' % sf(a_mm, 2),
    fig=g))

# exp-MC12 中：sinθ1 對每 mm 線數
lam = 650e-9
g = grid_graph(5, 7, 100, 0.05, r'$N$ / mm$^{-1}$', r'$\sin\theta$', pts=[(n, lam * n * 1e3) for n in (100, 200, 300, 400, 500)],
               lines=[((0, 0), (520, lam * 520e3))], xfmt='%.0f', yfmt='%.2f')
Q.append(mc(T, 2,
    r'學生用同一支激光，先後照射每 mm 線數 $N$ 不同的五塊衍射光柵，量度第一級光束的衍射角 $\theta$，並畫出 $\sin\theta$ 對 $N$ 的線圖如下。激光的波長是多少？',
    r'A student directs the same laser at five diffraction gratings with different numbers of lines per mm, $N$, in turn. He measures the first-order diffraction angle $\theta$ and plots $\sin\theta$ against $N$ as shown. What is the wavelength of the laser light?',
    sf(lam * 1e9, 3) + ' nm', ['0.650 nm', r'$6.50\times10^{5}$ nm', r'$1.54\times10^{3}$ nm'], 'D',
    r'$\sin\theta=\dfrac{\lambda}{d}=\lambda N$，斜率 $=\lambda$。斜率 $=\dfrac{0.325}{500\text{ mm}^{-1}}=6.5\times10^{-4}$ mm $=650$ nm。A、B：斜率的單位（mm）換算錯誤；C：誤以為 $\lambda=\dfrac{1}{\text{斜率}}$。',
    r'$\sin\theta=\dfrac{\lambda}{d}=\lambda N$, so the slope $=\lambda$. Slope $=\dfrac{0.325}{500\text{ mm}^{-1}}=6.5\times10^{-4}$ mm $=650$ nm. A, B: the unit of the slope (mm) converted wrongly; C: $\lambda=\dfrac{1}{\text{slope}}$ wrongly assumed.',
    fig=g))

# exp-MC13 中：為何多次量度並繪圖
Q.append(mc(T, 2,
    r'在雙縫干涉實驗中，學生在五個不同的 $D$ 量度 $\Delta y$，並由 $\Delta y$ 對 $D$ 的線圖的斜率求波長，而不是只用一組讀數計算。這樣做的主要好處是甚麼？',
    r'In a double-slit interference experiment, a student measures $\Delta y$ at five different values of $D$ and finds the wavelength from the slope of the graph of $\Delta y$ against $D$, instead of calculating it from a single set of readings. What is the main advantage?',
    ('可減少隨機誤差的影響，並可檢查 $\\Delta y$ 是否與 $D$ 成正比', 'It reduces the effect of random errors and checks whether $\\Delta y$ is directly proportional to $D$'),
    [('可令條紋更光亮', 'It makes the fringes brighter'),
     ('不需要知道縫距 $a$', 'The slit separation $a$ need not be known'),
     ('可以消除光的衍射', 'It eliminates the diffraction of light')], 'A',
    r'最佳擬合直線平均了多組讀數，減少隨機誤差的影響，也可看出讀數是否符合 $\Delta y\propto D$ 及找出異常讀數。斜率 $=\dfrac{\lambda}{a}$，仍需要 $a$ 才能求 $\lambda$。',
    r'The best-fit line averages many readings, reducing the effect of random errors; it also shows whether the readings agree with $\Delta y\propto D$ and reveals anomalous readings. The slope is $\dfrac{\lambda}{a}$, so $a$ is still needed to find $\lambda$.'))

# exp-MC14 中：哪個量的百分誤差最大
tb = table([('量', ['$D$', '$a$', r'10 個條紋間距']), ('讀數', ['1.500 m', '0.300 mm', '24.0 mm']), ('誤差', [r'$\pm$0.002 m', r'$\pm$0.005 mm', r'$\pm$1.0 mm'])], hw=1.6, cw=2.8)
tbe = table([('Quantity', ['$D$', '$a$', r'10 spacings']), ('Reading', ['1.500 m', '0.300 mm', '24.0 mm']), ('Error', [r'$\pm$0.002 m', r'$\pm$0.005 mm', r'$\pm$1.0 mm'])], hw=1.8, cw=2.4)
pD, pa, py = 0.002 / 1.5 * 100, 0.005 / 0.3 * 100, 1.0 / 24 * 100
Q.append(mc(T, 2,
    r'在雙縫干涉實驗中，學生的讀數及其誤差如下表所示。哪一個量的百分誤差最大？',
    r"In a double-slit interference experiment, a student's readings and their errors are shown in the table. Which quantity has the largest percentage error?",
    ('10 個條紋間距的總距離', 'The total distance of 10 fringe spacings'),
    [('$D$', '$D$'), ('$a$', '$a$'), ('三者的百分誤差相同', 'All three have the same percentage error')], 'C',
    r'百分誤差：$D$：$\dfrac{0.002}{1.500}=%s\%%$；$a$：$\dfrac{0.005}{0.300}=%s\%%$；總距離：$\dfrac{1.0}{24.0}=%s\%%$，最大。所以要量度更多條紋，或令條紋間距更大。' % (sf(pD, 2), sf(pa, 2), sf(py, 2)),
    r'Percentage errors: $D$: $\dfrac{0.002}{1.500}=%s\%%$; $a$: $\dfrac{0.005}{0.300}=%s\%%$; total distance: $\dfrac{1.0}{24.0}=%s\%%$, the largest. So more fringes should be measured, or the fringe separation made larger.' % (sf(pD, 2), sf(pa, 2), sf(py, 2)),
    fig_zh=tb, fig_en=tbe))

# exp-MC15 中：暗紋計數
a, D, L = 0.20e-3, 0.80, 12.5e-3
lam = a * (L / 5) / D
Q.append(mc(T, 2,
    r'在雙縫干涉實驗中，縫距為 0.20 mm，屏幕與雙縫相距 0.80 m。暗紋比亮紋更易對準，所以學生量度第 1 條至第 6 條暗紋中心之間的距離，得 12.5 mm。光的波長是多少？',
    r'In a double-slit interference experiment, the slit separation is 0.20 mm and the screen is 0.80 m from the double slit. Since dark fringes are easier to locate, a student measures the distance between the centres of the 1st and the 6th dark fringes as 12.5 mm. What is the wavelength of the light?',
    sf(lam * 1e9, 3) + ' nm', [sf(a * (L / 6) / D * 1e9, 3) + ' nm', sf(a * (L / 5.5) / D * 1e9, 3) + ' nm', sf(a * (L / 4) / D * 1e9, 3) + ' nm'], 'B',
    r'相鄰暗紋的距離也是 $\Delta y$。第 1 至第 6 條暗紋有 5 個間距：$\Delta y=\dfrac{12.5}{5}=2.5$ mm；$\lambda=\dfrac{(0.20\times10^{-3})(2.5\times10^{-3})}{0.80}=%s$ nm。A：除以 6；C：除以 5.5；D：除以 4。' % sf(lam * 1e9, 3),
    r'Adjacent dark fringes are also $\Delta y$ apart. From the 1st to the 6th dark fringe there are 5 spacings: $\Delta y=\dfrac{12.5}{5}=2.5$ mm; $\lambda=\dfrac{(0.20\times10^{-3})(2.5\times10^{-3})}{0.80}=%s$ nm. A: divided by 6; C: divided by 5.5; D: divided by 4.' % sf(lam * 1e9, 3)))

# exp-MC16 中：光柵實驗中 D 的選擇
Q.append(mc(T, 2,
    r'學生用衍射光柵及米尺量度激光的波長。為了減少衍射角 $\theta$ 的百分誤差，他應怎樣選擇光柵與屏幕的距離 $D$？',
    r'A student uses a diffraction grating and a metre rule to measure the wavelength of a laser. To reduce the percentage error in the diffraction angle $\theta$, how should he choose the grating-to-screen distance $D$?',
    ('在第一級亮點仍落在屏幕上的情況下，$D$ 盡量大', 'Make $D$ as large as possible while the first-order spots still fall on the screen'),
    [('$D$ 盡量小，令亮點較光亮', 'Make $D$ as small as possible so that the spots are brighter'),
     ('$D$ 必須剛好是 1.00 m，方便計算', '$D$ must be exactly 1.00 m for easy calculation'),
     ('$D$ 不影響 $\\theta$ 的百分誤差，可隨意選擇', '$D$ does not affect the percentage error in $\\theta$ and can be chosen freely')], 'D',
    r'$\tan\theta=\dfrac{y}{D}$。$D$ 越大，$y$ 和 $D$ 越長，尺的量度誤差佔的百分比越小，$\theta$ 越準確；但 $D$ 太大時亮點會落在屏幕外。',
    r'$\tan\theta=\dfrac{y}{D}$. The larger $D$ is, the longer $y$ and $D$ are, so the ruler error is a smaller percentage and $\theta$ is more accurate; but if $D$ is too large the spots fall off the screen.'))

# exp-MC17 中：找出縫距的方法
Q.append(mc(T, 2,
    r'一塊雙縫的縫距約為 0.3 mm，但沒有準確數值。實驗室有一支已知波長的激光、米尺及游標卡尺。下列哪一個方法最適合找出這塊雙縫的縫距？',
    r'The slit separation of a double slit is about 0.3 mm, but its accurate value is not known. A laser of known wavelength, a metre rule and a vernier caliper are available. Which of the following methods is the most suitable for finding the slit separation?',
    (r'用該激光照射雙縫，量度 $D$ 及多個條紋間距的總距離，再用 $a=\dfrac{\lambda D}{\Delta y}$ 計算', r'Shine the laser on the double slit, measure $D$ and the total distance of many fringe spacings, then calculate $a=\dfrac{\lambda D}{\Delta y}$'),
    [('用米尺直接量度兩條狹縫中心之間的距離', 'Measure the distance between the centres of the two slits directly with the metre rule'),
     ('用游標卡尺的量爪對準兩條狹縫量度', 'Measure across the two slits with the jaws of the vernier caliper'),
     ('改用另一支不同顏色的激光，觀察條紋間距是否改變', 'Use a laser of another colour and see whether the fringe separation changes')], 'A',
    r'用已知 $\lambda$ 做實驗，$D$（約 1 m 以上）及多個條紋間距的總距離都是較長的距離，百分誤差小，可準確算出 $a$。米尺（最小刻度 1 mm）的誤差相對 0.3 mm 太大；游標卡尺（0.1 mm）的量爪亦無法對準兩條狹縫的中心；改用另一顏色只能顯示 $\Delta y$ 與 $\lambda$ 的關係，不能求 $a$。',
    r'With a known $\lambda$, both $D$ (over 1 m) and the total distance of many fringe spacings are long distances with small percentage errors, so $a$ can be found accurately. A metre rule (smallest division 1 mm) has an error too large compared with 0.3 mm; the jaws of a vernier caliper (0.1 mm) cannot be aligned with the centres of two slits; changing the colour only shows how $\Delta y$ depends on $\lambda$ and cannot give $a$.'))

# exp-MC18 中：屏幕太近
Q.append(mc(T, 2,
    r'學生做光柵實驗時，把屏幕放在離光柵只有 10 cm 的位置，結果所得的波長誤差很大。主要原因是甚麼？',
    r'In a grating experiment, a student places the screen only 10 cm from the grating, and the wavelength obtained has a large error. What is the main reason?',
    ('亮點與中央亮點的距離很小，量度的百分誤差很大', 'The distances of the spots from the central spot are small, so the percentage errors in measuring them are large'),
    [('屏幕太近令衍射角改變', 'The screen being too close changes the diffraction angles'),
     ('屏幕太近令亮點太光亮', 'The screen being too close makes the spots too bright'),
     ('屏幕太近令更多級別的亮點出現', 'The screen being too close makes more orders appear')], 'C',
    r'衍射角只由 $d$、$n$、$\lambda$ 決定，與屏幕位置無關，亮點數目也不變。$D$ 小則 $y=D\tan\theta$ 小，用尺量度的百分誤差大，所以 $\theta$ 及 $\lambda$ 不準確。',
    r'The diffraction angles depend only on $d$, $n$ and $\lambda$, not on the screen position, and the number of spots is unchanged. A small $D$ makes $y=D\tan\theta$ small, so the percentage error in measuring it with a ruler is large and $\theta$ and $\lambda$ are inaccurate.'))

# exp-MC19 中：光柵數據表
N = 500e3
d = 1 / N
thr = [17.2, 36.2, 62.3]
lams = [d * sind(t) / n for n, t in zip((1, 2, 3), thr)]
lm = sum(lams) / 3
w1 = d * sum(sind(t) for t in thr) / 3
w2 = d * tand(thr[0])
tb = table([('級別 $n$', ['1', '2', '3']), (r'$\theta$ / $^\circ$', ['17.2', '36.2', '62.3'])], hw=2.2, cw=1.5)
tbe = table([('order $n$', ['1', '2', '3']), (r'$\theta$ / $^\circ$', ['17.2', '36.2', '62.3'])], hw=2.2, cw=1.5)
Q.append(mc(T, 2,
    r'激光垂直射向每 mm 有 500 條線的衍射光柵。學生量得第一至第三級光束的衍射角，如下表所示。由這些數據求得激光波長的最佳估計值是多少？',
    r'A laser beam falls normally on a diffraction grating with 500 lines per mm. The student measures the diffraction angles of the first- to third-order beams, as shown in the table. What is the best estimate of the wavelength of the laser light from these data?',
    sf(lm * 1e9, 3) + ' nm', [sf(lm * 1e8, 3) + ' nm', sf(w1 * 1e9, 3) + ' nm', sf(w2 * 1e9, 3) + ' nm'], 'B',
    r'$d=2.0\times10^{-6}$ m，$\lambda=\dfrac{d\sin\theta}{n}$：三級分別得 %s nm、%s nm、%s nm，平均 $\approx%s$ nm。A：單位換算錯誤；C：計算 $d\sin\theta$ 時沒有除以 $n$；D：只用第一級並誤用 $\tan\theta$。' % (sf(lams[0] * 1e9, 3), sf(lams[1] * 1e9, 3), sf(lams[2] * 1e9, 3), sf(lm * 1e9, 3)),
    r'$d=2.0\times10^{-6}$ m, $\lambda=\dfrac{d\sin\theta}{n}$: the three orders give %s nm, %s nm and %s nm; mean $\approx%s$ nm. A: unit error; C: $d\sin\theta$ not divided by $n$; D: first order only with $\tan\theta$ wrongly used.' % (sf(lams[0] * 1e9, 3), sf(lams[1] * 1e9, 3), sf(lams[2] * 1e9, 3), sf(lm * 1e9, 3)),
    fig_zh=tb, fig_en=tbe))

# exp-MC20 中：為何用線數較多的光柵
Q.append(mc(T, 2,
    r'學生有兩塊衍射光柵，分別每 mm 有 100 條線及 600 條線。用來量度激光的波長時，為何每 mm 600 條線的光柵通常較好？',
    r'A student has two diffraction gratings with 100 and 600 lines per mm. When measuring the wavelength of a laser, why is the 600 lines per mm grating usually better?',
    ('衍射角較大，亮點分得較開，量度角度的百分誤差較小', 'The diffraction angles are larger and the spots are farther apart, so the percentage error in measuring the angles is smaller'),
    [('可以看到較多級別的亮點', 'More orders of spots can be seen'),
     ('光經過它時波長會變短，較易量度', 'The wavelength of light becomes shorter after passing through it, making it easier to measure'),
     ('它不會令光衍射，亮點較清晰', 'It does not diffract light, so the spots are sharper')], 'D',
    r'$d$ 較小，$\sin\theta=\dfrac{n\lambda}{d}$ 較大，亮點分得較開，量度的百分誤差較小。$d$ 較小時最高級別反而較低（亮點較少）；光柵不會改變光的波長，而亮點正是衍射及干涉的結果。',
    r'$d$ is smaller, so $\sin\theta=\dfrac{n\lambda}{d}$ is larger and the spots are farther apart, giving a smaller percentage error. A smaller $d$ actually gives a lower highest order (fewer spots); a grating does not change the wavelength, and the spots are the result of diffraction and interference.'))

# exp-MC21 中：D 偏小 5%
Q.append(mc(T, 2,
    r'在雙縫干涉實驗中，學生量度的 $D$ 比真正數值小了 5\%，其他量度都準確。他計算所得的波長會怎樣？',
    r'In a double-slit interference experiment, the value of $D$ measured by a student is 5\% smaller than the true value, while the other measurements are accurate. How will his calculated wavelength be affected?',
    ('偏大約 5\\%', 'About 5\\% too large'),
    [('偏小約 5\\%', 'About 5\\% too small'), ('不受影響', 'Not affected'), ('偏大約 10\\%', 'About 10\\% too large')], 'A',
    r'$\lambda=\dfrac{a\Delta y}{D}\propto\dfrac{1}{D}$。$D$ 偏小 5\%%，$\lambda$ 變為 $\dfrac{1}{0.95}=%s$ 倍，即偏大約 5\%%。' % sf(1 / 0.95, 3),
    r'$\lambda=\dfrac{a\Delta y}{D}\propto\dfrac{1}{D}$. With $D$ 5\%% too small, $\lambda$ becomes $\dfrac{1}{0.95}=%s$ times, i.e. about 5\%% too large.' % sf(1 / 0.95, 3)))

# exp-MC22 中：檢查光柵是否垂直於光束
Q.append(mc(T, 2,
    r'做光柵實驗時，激光束必須垂直射向光柵。學生怎樣可以簡單地檢查這一點？',
    r'In a grating experiment, the laser beam must be normal to the grating. How can the student check this simply?',
    ('檢查兩個第一級亮點與中央亮點的距離是否相等', 'Check whether the two first-order spots are at equal distances from the central spot'),
    [('檢查中央亮點是否最光亮', 'Check whether the central spot is the brightest'),
     ('檢查亮點的數目是否單數', 'Check whether the number of spots is odd'),
     ('檢查屏幕是否白色', 'Check whether the screen is white')], 'C',
    r'光束垂直於光柵時，圖樣左右對稱，兩邊同一級的亮點與中央亮點距離相等。中央亮點最亮及亮點數目為單數，即使光柵稍為傾斜也成立，不能用來檢查。',
    r'When the beam is normal to the grating, the pattern is symmetrical and spots of the same order on both sides are equidistant from the central spot. The central spot being brightest and the number of spots being odd remain true even if the grating is slightly tilted, so they cannot be used as checks.'))

# exp-MC23 中：量度條紋的對應點
Q.append(mc(T, 2,
    r'學生用米尺量度第 1 條至第 11 條亮紋之間的距離。下列哪一種量法正確？',
    r'A student uses a metre rule to measure the distance between the 1st and the 11th bright fringes. Which of the following methods is correct?',
    ('由第 1 條亮紋的中心量至第 11 條亮紋的中心', 'From the centre of the 1st bright fringe to the centre of the 11th bright fringe'),
    [('由第 1 條亮紋的左邊緣量至第 11 條亮紋的右邊緣', 'From the left edge of the 1st bright fringe to the right edge of the 11th bright fringe'),
     ('量度一條亮紋的闊度，再乘以 10', 'Measure the width of one bright fringe and multiply by 10'),
     ('由第 1 條暗紋的中心量至第 11 條亮紋的中心', 'From the centre of the 1st dark fringe to the centre of the 11th bright fringe')], 'B',
    r'要量度兩條亮紋上對應的點（中心至中心，或同一側邊緣至同一側邊緣），距離才等於 $10\Delta y$。A 多量了一條亮紋的闊度；C 量的不是條紋間距；D 多了或少了半個間距。',
    r'Corresponding points of the two fringes must be used (centre to centre, or the same edge to the same edge) so that the distance equals $10\Delta y$. A includes an extra fringe width; C is not the fringe separation; D is off by half a spacing.'))

# exp-MC24 中：選擇裝置
lam = 600e-9
opts = [(0.50, 2.0), (0.30, 1.2), (0.40, 1.8), (0.20, 1.2)]
dys = [lam * D_ / (a_ * 1e-3) * 1e3 for a_, D_ in opts]
assert [x >= 3.0 for x in dys] == [False, False, False, True]
Q.append(mc(T, 2,
    r'學生用波長約 600 nm 的激光做雙縫干涉實驗。為了方便量度，他要求條紋間距最少為 3.0 mm。下列哪一個組合可以做到？',
    r'A student does a double-slit interference experiment with a laser of wavelength about 600 nm. For easy measurement, he requires the fringe separation to be at least 3.0 mm. Which of the following combinations can achieve this?',
    ('縫距 0.20 mm，$D=1.2$ m', 'slit separation 0.20 mm, $D=1.2$ m'),
    [('縫距 0.50 mm，$D=2.0$ m', 'slit separation 0.50 mm, $D=2.0$ m'), ('縫距 0.30 mm，$D=1.2$ m', 'slit separation 0.30 mm, $D=1.2$ m'), ('縫距 0.40 mm，$D=1.8$ m', 'slit separation 0.40 mm, $D=1.8$ m')], 'D',
    r'$\Delta y=\dfrac{\lambda D}{a}$：A %s mm；B %s mm；C %s mm；D %s mm。只有 D 達到 3.0 mm。' % tuple(sf(x, 2) for x in dys),
    r'$\Delta y=\dfrac{\lambda D}{a}$: A %s mm; B %s mm; C %s mm; D %s mm. Only D reaches 3.0 mm.' % tuple(sf(x, 2) for x in dys)))

# exp-MC25 難：差值法的好處
Q.append(mc(T, 3,
    r'在雙縫干涉實驗中，學生先在某位置量度條紋間距 $\Delta y_1$，再把屏幕移遠一段準確量度的距離 $\Delta D$，量度 $\Delta y_2$，然後用 $\lambda=\dfrac{a(\Delta y_2-\Delta y_1)}{\Delta D}$ 計算波長。這方法的主要好處是甚麼？',
    r'In a double-slit interference experiment, a student measures the fringe separation $\Delta y_1$ at one position, then moves the screen farther away by an accurately measured distance $\Delta D$ and measures $\Delta y_2$. He then calculates the wavelength by $\lambda=\dfrac{a(\Delta y_2-\Delta y_1)}{\Delta D}$. What is the main advantage of this method?',
    ('不需要知道雙縫的準確位置，避免量度 $D$ 時的系統誤差', 'The exact position of the double slit need not be known, avoiding systematic error in measuring $D$'),
    [('不需要知道縫距 $a$', 'The slit separation $a$ need not be known'),
     ('條紋間距會變得較大', 'The fringe separation becomes larger'),
     ('可以完全消除隨機誤差', 'Random errors are completely eliminated')], 'A',
    r'$\Delta y=\dfrac{\lambda}{a}D$，所以 $\Delta y_2-\Delta y_1=\dfrac{\lambda}{a}\Delta D$，只需量度屏幕移動的距離。若量度 $D$ 時所用的起點不在雙縫（例如由激光筆量起），兩個 $D$ 的偏差相同，相減後抵消。計算仍要用 $a$；隨機誤差不能完全消除。',
    r'$\Delta y=\dfrac{\lambda}{a}D$, so $\Delta y_2-\Delta y_1=\dfrac{\lambda}{a}\Delta D$, and only the distance moved by the screen is needed. If $D$ is measured from a wrong starting point (e.g. the laser), both values of $D$ have the same offset, which cancels in the subtraction. $a$ is still needed; random errors cannot be completely eliminated.'))

# exp-MC26 難：最少要量多少條亮紋
dy, err, pct = 2.4, 0.5, 2.0
nsp = math.ceil(err / (pct / 100 * dy))
assert nsp == 11
Q.append(mc(T, 3,
    r'在雙縫干涉實驗中，條紋間距約為 2.4 mm。學生量度多條亮紋中心之間的總距離時，誤差為 $\pm0.5$ mm。若要條紋間距的百分誤差不超過 2\%，量度範圍最少要包括多少條亮紋？',
    r'In a double-slit interference experiment, the fringe separation is about 2.4 mm. When the student measures the total distance between the centres of several bright fringes, the error is $\pm0.5$ mm. If the percentage error in the fringe separation must not exceed 2\%, at least how many bright fringes must the measurement include?',
    '12', ['10', '11', '25'], 'C',
    r'總距離 $\ge\dfrac{0.5}{0.02}=25$ mm，間距數目 $\ge\dfrac{25}{2.4}=10.4$，即最少 11 個間距，需要 12 條亮紋。A：把 10.4 捨去；B：這是間距數目，不是亮紋數目；D：把 25 mm 誤當作數目。',
    r'Total distance $\ge\dfrac{0.5}{0.02}=25$ mm, number of spacings $\ge\dfrac{25}{2.4}=10.4$, so at least 11 spacings, i.e. 12 bright fringes. A: 10.4 rounded down; B: this is the number of spacings, not fringes; D: 25 mm wrongly taken as the number.'))

# exp-MC27 難：兩條線的斜率比
Q.append(mc(T, 3,
    r'學生用激光 X 及縫距為 $a$ 的雙縫做實驗，畫出 $\Delta y$ 對 $D$ 的線圖，斜率為 $k$。之後他改用激光 Y 及縫距為 $1.5a$ 的雙縫重做，所得線的斜率為 $0.80k$。激光 Y 與激光 X 的波長之比 $\dfrac{\lambda_Y}{\lambda_X}$ 是多少？',
    r'A student uses laser X and a double slit of slit separation $a$ and plots a graph of $\Delta y$ against $D$ with slope $k$. He repeats with laser Y and a double slit of slit separation $1.5a$, obtaining a line of slope $0.80k$. What is the ratio $\dfrac{\lambda_Y}{\lambda_X}$ of the wavelengths?',
    sf(0.8 * 1.5, 2), [sf(0.8 / 1.5, 2), '0.80', sf(1.5 / 0.8, 3)], 'B',
    r'斜率 $=\dfrac{\lambda}{a}$，$\lambda=$ 斜率 $\times a$。$\dfrac{\lambda_Y}{\lambda_X}=\dfrac{0.80k(1.5a)}{ka}=1.2$。A：除以 1.5 而不是乘以 1.5；C：忽略了縫距的改變；D：比例倒轉。',
    r'Slope $=\dfrac{\lambda}{a}$, so $\lambda=$ slope $\times a$. $\dfrac{\lambda_Y}{\lambda_X}=\dfrac{0.80k(1.5a)}{ka}=1.2$. A: divided by 1.5 instead of multiplying; C: change of slit separation ignored; D: ratio inverted.'))

# exp-MC28 難：哪一級的結果最準確
N, lam, err = 400e3, 640e-9, 0.5
thn = [asind(n * lam * N) for n in (1, 2, 3)]
pe = [math.radians(err) / math.tan(math.radians(t)) * 100 for t in thn]
assert pe[2] < pe[1] < pe[0]
Q.append(mc(T, 3,
    r'激光垂直射向每 mm 有 400 條線的衍射光柵。學生用量角器量得第一、二、三級光束的衍射角約為 $%s^\circ$、$%s^\circ$ 及 $%s^\circ$，每個讀數的誤差都是 $\pm0.5^\circ$。用哪一級的數據求得的波長，百分誤差最小？' % tuple(sf(t, 3) for t in thn),
    r'A laser beam falls normally on a diffraction grating with 400 lines per mm. Using a protractor, the student finds the diffraction angles of the first-, second- and third-order beams to be about $%s^\circ$, $%s^\circ$ and $%s^\circ$, each with an error of $\pm0.5^\circ$. Using the data of which order gives the wavelength with the smallest percentage error?' % tuple(sf(t, 3) for t in thn),
    ('第三級', 'Third order'), [('第一級，因為它最光亮', 'First order, because it is the brightest'), ('第二級', 'Second order'), ('三級的百分誤差相同', 'The percentage errors are the same for all three orders')], 'D',
    r'$\lambda=\dfrac{d\sin\theta}{n}$。角度誤差相同時，$\sin\theta$ 的百分誤差約為 $\dfrac{\Delta\theta}{\tan\theta}$，$\theta$ 越大越小：約 %s\%%、%s\%%、%s\%%。所以用第三級最準確；亮度與量度角度的誤差無關。' % tuple(sf(p, 2) for p in pe),
    r'$\lambda=\dfrac{d\sin\theta}{n}$. With the same angle error, the percentage error in $\sin\theta$ is about $\dfrac{\Delta\theta}{\tan\theta}$, which is smaller for larger $\theta$: about %s\%%, %s\%% and %s\%%. So the third order is the most accurate; brightness does not affect the error in measuring the angle.' % tuple(sf(p, 2) for p in pe)))

# exp-MC29 難：D 有固定偏差，求最佳 λ
a, D1, y1, D2, y2 = 0.30e-3, 1.00, 2.10e-3, 2.00, 4.40e-3
lam_best = a * (y2 - y1) / (D2 - D1)
l1, l2 = a * y1 / D1, a * y2 / D2
Q.append(mc(T, 3,
    r'在雙縫干涉實驗中，縫距為 0.30 mm。學生記錄的 $D$ 是由光具座上一個刻度量起，他懷疑這刻度與雙縫的位置不一致，令每個 $D$ 都差了同一個數值。他量得：$D=1.00$ m 時 $\Delta y=2.10$ mm；$D=2.00$ m 時 $\Delta y=4.40$ mm。光的波長的最佳估計值是多少？',
    r'In a double-slit interference experiment, the slit separation is 0.30 mm. The values of $D$ recorded by a student are measured from a mark on the optical bench. He suspects that the mark is not at the position of the double slit, so that every $D$ is off by the same amount. His readings are: $\Delta y=2.10$ mm when $D=1.00$ m, and $\Delta y=4.40$ mm when $D=2.00$ m. What is the best estimate of the wavelength of the light?',
    sf(lam_best * 1e9, 3) + ' nm', [sf(l1 * 1e9, 3) + ' nm', sf(l2 * 1e9, 3) + ' nm', sf((l1 + l2) / 2 * 1e9, 3) + ' nm'], 'C',
    r'兩個 $D$ 的偏差相同，相減後抵消：$\lambda=\dfrac{a(\Delta y_2-\Delta y_1)}{D_2-D_1}=\dfrac{(0.30\times10^{-3})(2.30\times10^{-3})}{1.00}=%s$ nm。A、B：只用一組讀數，受 $D$ 的偏差影響；D：兩者的平均仍受偏差影響。' % sf(lam_best * 1e9, 3),
    r'Both values of $D$ have the same offset, which cancels in the difference: $\lambda=\dfrac{a(\Delta y_2-\Delta y_1)}{D_2-D_1}=\dfrac{(0.30\times10^{-3})(2.30\times10^{-3})}{1.00}=%s$ nm. A, B: a single set of readings, affected by the offset in $D$; D: the average is still affected by the offset.' % sf(lam_best * 1e9, 3)))

# exp-MC30 難：兩個第二級光束之間的夾角
N, phi2 = 450e3, 62.0
d = 1 / N
lam = d * sind(phi2 / 2) / 2
Q.append(mc(T, 3,
    r'激光垂直射向每 mm 有 450 條線的衍射光柵。學生量得光柵兩旁的兩個第二級光束之間的夾角為 $62.0^\circ$。激光的波長是多少？',
    r'A laser beam falls normally on a diffraction grating with 450 lines per mm. The student finds that the angle between the two second-order beams on the two sides of the grating is $62.0^\circ$. What is the wavelength of the laser light?',
    sf(lam * 1e9, 3) + ' nm', [sf(d * sind(62) / 2 * 1e9, 3) + ' nm', sf(d * sind(31) * 1e9, 3) + ' nm', sf(d * sind(62) * 1e9, 3) + ' nm'], 'A',
    r'第二級衍射角 $\theta=\dfrac{62.0^\circ}{2}=31.0^\circ$，$d=\dfrac{1}{450}$ mm $=2.22\times10^{-6}$ m。$\lambda=\dfrac{d\sin\theta}{2}=%s$ nm。B：把 $62.0^\circ$ 當作衍射角；C：漏了 $n=2$；D：兩個錯誤都犯了。' % sf(lam * 1e9, 3),
    r'The second-order diffraction angle is $\theta=\dfrac{62.0^\circ}{2}=31.0^\circ$, $d=\dfrac{1}{450}$ mm $=2.22\times10^{-6}$ m. $\lambda=\dfrac{d\sin\theta}{2}=%s$ nm. B: $62.0^\circ$ taken as the diffraction angle; C: $n=2$ omitted; D: both mistakes made.' % sf(lam * 1e9, 3)))

# =====================================================================
# exp SQ 18
# =====================================================================
# exp-SQ1 中：量角器讀左右兩邊
thL, thR, N = 18.5, 19.3, 500e3
d = 1 / N
thm = (thL + thR) / 2
lam = d * sind(thm)
th2 = asind(2 * lam / d)
Q.append(sq(T, 2,
    r'一名學生把量角器的圓心對準衍射光柵（每 mm 500 條線），量度第一級光束與法線的夾角。他量得兩邊的讀數分別為 $18.5^\circ$ 及 $19.3^\circ$（見下圖，俯視圖，不按比例）。',
    r'A student places the centre of a protractor at a diffraction grating (500 lines per mm) and measures the angles between the first-order beams and the normal. The readings on the two sides are $18.5^\circ$ and $19.3^\circ$ (see the figure, top view, not to scale).',
    [P(1, 2, r'兩邊的讀數不相同。提出一個可能的原因，並說明他應怎樣處理這兩個讀數。',
       r'The two readings are different. Suggest a possible reason, and state how he should deal with the two readings.',
       r'光柵沒有完全垂直於激光束（或讀數有誤差），取兩者的平均值作衍射角 \quad 1',
       r'The grating is not exactly normal to the laser beam (or reading errors); take the average of the two as the diffraction angle \quad 1', '1'),
     P(2, 3, r'求激光的波長。', r'Find the wavelength of the laser light.',
       r'$\theta=\dfrac{18.5^\circ+19.3^\circ}{2}=%s^\circ$；$d=2.0\times10^{-6}$ m \quad 1M\\ $\lambda=d\sin\theta=%s$ m \quad 1A' % (sf(thm, 3), sci(lam, 3)),
       r'$\theta=\dfrac{18.5^\circ+19.3^\circ}{2}=%s^\circ$; $d=2.0\times10^{-6}$ m \quad 1M\\ $\lambda=d\sin\theta=%s$ m \quad 1A' % (sf(thm, 3), sci(lam, 3)), '1M+1A'),
     P(2, 3, r'預測第二級光束與法線的夾角。', r'Predict the angle between the second-order beam and the normal.',
       r'$\sin\theta_2=\dfrac{2\lambda}{d}=2\sin%s^\circ=%s$ \quad 1M\\ $\theta_2=%s^\circ$ \quad 1A' % (sf(thm, 3), sf(2 * sind(thm), 3), sf(th2, 3)),
       r'$\sin\theta_2=\dfrac{2\lambda}{d}=2\sin%s^\circ=%s$ \quad 1M\\ $\theta_2=%s^\circ$ \quad 1A' % (sf(thm, 3), sf(2 * sind(thm), 3), sf(th2, 3)), '1M+1A')],
    fig_zh=protractor('zh', thL, thR, '衍射光柵'), fig_en=protractor('en', thL, thR, 'grating')))

# exp-SQ2 中：不同光柵的 sinθ
lam = 532e-9
Ns = [100, 200, 300, 400, 500]
ths = [asind(lam * n * 1e3) for n in Ns]
thr = ['%.1f' % t for t in ths]
s500 = sind(float(thr[-1]))
lam500 = s500 / 500e3
tb = table([('每 mm 線數 $N$', [str(n) for n in Ns]), (r'$\theta$ / $^\circ$', thr)], hw=2.8, cw=1.3)
tbe = table([('lines per mm $N$', [str(n) for n in Ns]), (r'$\theta$ / $^\circ$', thr)], hw=2.8, cw=1.3)
Q.append(sq(T, 2,
    r'學生用同一支綠色激光，先後垂直照射五塊每 mm 線數 $N$ 不同的衍射光柵，量度第一級光束的衍射角 $\theta$，結果如下表所示。',
    r'A student directs the same green laser normally at five diffraction gratings with different numbers of lines per mm, $N$, and measures the first-order diffraction angle $\theta$. The results are shown in the table.',
    [P(2, 3, r'用 $d\sin\theta=n\lambda$ 解釋為何 $\sin\theta$ 應與 $N$ 成正比。', r'Use $d\sin\theta=n\lambda$ to explain why $\sin\theta$ should be directly proportional to $N$.',
       r'第一級 $n=1$，$\sin\theta=\dfrac{\lambda}{d}$ \quad 1\\ $d=\dfrac{1}{N}$，所以 $\sin\theta=\lambda N$，$\lambda$ 不變時 $\sin\theta\propto N$ \quad 1',
       r'For the first order $n=1$, $\sin\theta=\dfrac{\lambda}{d}$ \quad 1\\ $d=\dfrac{1}{N}$, so $\sin\theta=\lambda N$; with $\lambda$ constant, $\sin\theta\propto N$ \quad 1', '1+1'),
     P(2, 3, r'用 $N=500$ 的數據求激光的波長。', r'Use the data for $N=500$ to find the wavelength of the laser light.',
       r'$\sin%s^\circ=%s$ \quad 1M\\ $\lambda=\dfrac{\sin\theta}{N}=\dfrac{%s}{500\times10^{3}}=%s$ m \quad 1A' % (thr[-1], sf(s500, 3), sf(s500, 3), sci(lam500, 3)),
       r'$\sin%s^\circ=%s$ \quad 1M\\ $\lambda=\dfrac{\sin\theta}{N}=\dfrac{%s}{500\times10^{3}}=%s$ m \quad 1A' % (thr[-1], sf(s500, 3), sf(s500, 3), sci(lam500, 3)), '1M+1A'),
     P(1, 2, r'為何用 $N=100$ 的數據求波長最不可靠？', r'Why would the data for $N=100$ give the least reliable wavelength?',
       r'衍射角很小（約 $3^\circ$），量角器的誤差（如 $\pm0.5^\circ$）佔的百分比很大 \quad 1',
       r'The diffraction angle is very small (about $3^\circ$), so the protractor error (e.g. $\pm0.5^\circ$) is a large percentage of it \quad 1', '1')],
    fig_zh=tb, fig_en=tbe))

# exp-SQ3 易：雙縫實驗步驟
a, D, n_b, Lx = 0.30e-3, 2.00, 11, 40.0e-3
dy = Lx / (n_b - 1)
lam = a * dy / D
Q.append(sq(T, 1,
    r'下圖顯示用激光量度光波長的雙縫干涉實驗裝置（不按比例）。雙縫的縫距 $a$ 已知。',
    r'The figure shows the set-up of a double-slit interference experiment to measure the wavelength of laser light (not to scale). The slit separation $a$ of the double slit is known.',
    [P(3, 5, r'描述如何量度所需的量，以及如何由這些量求出波長。', r'Describe how to measure the required quantities and how to find the wavelength from them.',
       r'用米尺量度雙縫與屏幕的距離 $D$ \quad 1\\ 用尺量度多條（例如 11 條）亮紋中心之間的總距離，除以間距數目（10）得 $\Delta y$ \quad 1\\ 用 $\lambda=\dfrac{a\Delta y}{D}$ 計算 \quad 1',
       r'Measure the slit-to-screen distance $D$ with a metre rule \quad 1\\ Measure the total distance between the centres of many (e.g. 11) bright fringes with a ruler and divide by the number of spacings (10) to get $\Delta y$ \quad 1\\ Calculate $\lambda=\dfrac{a\Delta y}{D}$ \quad 1', '1+1+1'),
     P(1, 2, r'為何不可直視激光束？', r'Why must one never look directly into the laser beam?',
       r'激光能量集中，射入眼睛會灼傷視網膜，造成永久損害 \quad 1',
       r'Laser light is highly concentrated; entering the eye it can burn the retina and cause permanent damage \quad 1', '1'),
     P(2, 3, r'某次 $a=0.30$ mm、$D=2.00$ m，11 條亮紋中心之間的總距離為 40.0 mm。求激光的波長。',
       r'In one trial, $a=0.30$ mm, $D=2.00$ m, and the total distance between the centres of 11 bright fringes is 40.0 mm. Find the wavelength of the laser light.',
       r'$\Delta y=\dfrac{40.0}{10}=4.0$ mm \quad 1M\\ $\lambda=\dfrac{(0.30\times10^{-3})(4.0\times10^{-3})}{2.00}=%s$ m \quad 1A' % sci(lam, 2),
       r'$\Delta y=\dfrac{40.0}{10}=4.0$ mm \quad 1M\\ $\lambda=\dfrac{(0.30\times10^{-3})(4.0\times10^{-3})}{2.00}=%s$ m \quad 1A' % sci(lam, 2), '1M+1A')],
    **figs(setup, a='$a$', D='$D$')))

# exp-SQ4 易：重複量度
rd = [25.2, 24.8, 25.3]
mean = sum(rd) / 3
a, D = 0.28e-3, 1.10
dy = mean / 10 * 1e-3
lam = a * dy / D
tb = table([('次數', ['1', '2', '3']), ('10 個間距的總距離 / mm', ['%.1f' % x for x in rd])], hw=4.4, cw=1.4)
tbe = table([('Trial', ['1', '2', '3']), ('distance of 10 spacings / mm', ['%.1f' % x for x in rd])], hw=4.8, cw=1.4)
Q.append(sq(T, 1,
    r'在雙縫干涉實驗中，縫距為 0.28 mm，屏幕與雙縫相距 1.10 m。學生三次量度 10 個條紋間距的總距離，結果如下表所示。',
    r'In a double-slit interference experiment, the slit separation is 0.28 mm and the screen is 1.10 m from the double slit. The student measures the total distance of 10 fringe spacings three times. The results are shown in the table.',
    [P(2, 3, r'求條紋間距的平均值。', r'Find the mean fringe separation.',
       r'平均總距離 $=\dfrac{25.2+24.8+25.3}{3}=%s$ mm \quad 1M\\ $\Delta y=%s$ mm \quad 1A' % (sf(mean, 3), sf(mean / 10, 3)),
       r'Mean total distance $=\dfrac{25.2+24.8+25.3}{3}=%s$ mm \quad 1M\\ $\Delta y=%s$ mm \quad 1A' % (sf(mean, 3), sf(mean / 10, 3)), '1M+1A'),
     P(2, 3, r'求光的波長。', r'Find the wavelength of the light.',
       r'$\lambda=\dfrac{a\Delta y}{D}=\dfrac{(0.28\times10^{-3})(%s\times10^{-3})}{1.10}$ \quad 1M\\ $=%s$ m \quad 1A' % (sf(mean / 10, 3), sci(lam, 3)),
       r'$\lambda=\dfrac{a\Delta y}{D}=\dfrac{(0.28\times10^{-3})(%s\times10^{-3})}{1.10}$ \quad 1M\\ $=%s$ m \quad 1A' % (sf(mean / 10, 3), sci(lam, 3)), '1M+1A'),
     P(1, 2, r'為何要重複量度三次？', r'Why is the measurement repeated three times?',
       r'取平均值可減少隨機誤差 \quad 1', r'Taking the average reduces random errors \quad 1', '1')],
    fig_zh=tb, fig_en=tbe))

# exp-SQ5 中：光柵 y–D 線圖
N, lam = 300e3, 650e-9
th = asind(lam * N)
kk = tand(th)
Ds = [0.4, 0.8, 1.2, 1.6, 2.0]
noise = [0.004, -0.005, 0.003, -0.004, 0.002]
ptsy = [(D_, kk * D_ + e) for D_, e in zip(Ds, noise)]
g = grid_graph(5, 8, 0.4, 0.05, '$D$ / m', '$y$ / m', pts=ptsy, lines=[((0, 0), (2.1, kk * 2.1))], yfmt='%.2f')
th_g = atand(0.40 / 2.0)
lam_g = sind(th_g) / N
Q.append(sq(T, 2,
    r'激光垂直射向每 mm 有 300 條線的衍射光柵。學生改變光柵與屏幕的距離 $D$，量度第一級亮點與中央亮點的距離 $y$，並畫出下圖的最佳擬合直線。',
    r'A laser beam falls normally on a diffraction grating with 300 lines per mm. A student varies the grating-to-screen distance $D$, measures the distance $y$ between the first-order spot and the central spot, and draws the best-fit line shown.',
    [P(2, 3, r'求線的斜率。這斜率代表甚麼？', r'Find the slope of the line. What does the slope represent?',
       r'斜率 $\approx\dfrac{0.40}{2.0}=0.20$（接受 0.19 至 0.21）\quad 1A\\ 斜率 $=\dfrac{y}{D}=\tan\theta$ \quad 1',
       r'Slope $\approx\dfrac{0.40}{2.0}=0.20$ (accept 0.19 to 0.21) \quad 1A\\ Slope $=\dfrac{y}{D}=\tan\theta$ \quad 1', '1A+1'),
     P(3, 4, r'求激光的波長。', r'Find the wavelength of the laser light.',
       r'$\theta=\tan^{-1}0.20=%s^\circ$ \quad 1M\\ $d=\dfrac{1}{300}$ mm $=3.33\times10^{-6}$ m \quad 1M\\ $\lambda=d\sin\theta\approx%s$ nm（接受 620 至 680 nm）\quad 1A' % (sf(th_g, 3), sf(lam_g * 1e9, 3)),
       r'$\theta=\tan^{-1}0.20=%s^\circ$ \quad 1M\\ $d=\dfrac{1}{300}$ mm $=3.33\times10^{-6}$ m \quad 1M\\ $\lambda=d\sin\theta\approx%s$ nm (accept 620 to 680 nm) \quad 1A' % (sf(th_g, 3), sf(lam_g * 1e9, 3)), '1M+1M+1A'),
     P(1, 2, r'為何用線圖的斜率求 $\theta$，比只用一組讀數好？', r'Why is finding $\theta$ from the slope better than using a single set of readings?',
       r'最佳擬合直線平均了多組讀數，減少隨機誤差 \quad 1', r'The best-fit line averages several sets of readings, reducing random errors \quad 1', '1')],
    fig=g))

# exp-SQ6 難：光柵求 λ，再求雙縫縫距
N, th, D, dy5 = 250e3, 9.5, 1.20, 18.0e-3
lam = sind(th) / N
dy = dy5 / 6
a = lam * D / dy
Q.append(sq(T, 3,
    r'學生用同一支激光做兩個實驗。實驗一：激光垂直射向每 mm 有 250 條線的衍射光柵，第一級光束的衍射角為 $9.5^\circ$。實驗二：激光照射一塊縫距未知的雙縫，屏幕與雙縫相距 1.20 m，學生量得 6 個條紋間距的總距離為 18.0 mm。',
    r'A student does two experiments with the same laser. Experiment 1: the laser beam falls normally on a diffraction grating with 250 lines per mm, and the first-order diffraction angle is $9.5^\circ$. Experiment 2: the laser beam falls on a double slit of unknown slit separation; the screen is 1.20 m from the double slit and the total distance of 6 fringe spacings is 18.0 mm.',
    [P(2, 3, r'由實驗一求激光的波長。', r'Find the wavelength of the laser light from Experiment 1.',
       r'$d=\dfrac{1}{250}$ mm $=4.0\times10^{-6}$ m \quad 1M\\ $\lambda=d\sin9.5^\circ=%s$ m \quad 1A' % sci(lam, 3),
       r'$d=\dfrac{1}{250}$ mm $=4.0\times10^{-6}$ m \quad 1M\\ $\lambda=d\sin9.5^\circ=%s$ m \quad 1A' % sci(lam, 3), '1M+1A'),
     P(2, 3, r'求雙縫的縫距。', r'Find the slit separation of the double slit.',
       r'$\Delta y=\dfrac{18.0}{6}=3.0$ mm \quad 1M\\ $a=\dfrac{\lambda D}{\Delta y}=\dfrac{(%s)(1.20)}{3.0\times10^{-3}}=%s$ m \quad 1A' % (sci(lam, 3), sci(a, 3)),
       r'$\Delta y=\dfrac{18.0}{6}=3.0$ mm \quad 1M\\ $a=\dfrac{\lambda D}{\Delta y}=\dfrac{(%s)(1.20)}{3.0\times10^{-3}}=%s$ m \quad 1A' % (sci(lam, 3), sci(a, 3)), '1M+1A'),
     P(2, 4, r'學生的尺量度誤差為 $\pm1$ mm。估算實驗二中 18.0 mm 這讀數的百分誤差，並建議一個方法減少它（實驗儀器不變）。',
       r"The student's ruler has an error of $\pm1$ mm. Estimate the percentage error of the 18.0 mm reading in Experiment 2, and suggest a way to reduce it (with the same apparatus).",
       r'$\dfrac{1}{18.0}\times100\%%\approx%s\%%$ \quad 1\\ 量度更多個條紋間距（例如 10 個以上），或把屏幕移遠令 $\Delta y$ 增大 \quad 1' % sf(100 / 18.0, 2),
       r'$\dfrac{1}{18.0}\times100\%%\approx%s\%%$ \quad 1\\ Measure more fringe spacings (e.g. 10 or more), or move the screen farther away to increase $\Delta y$ \quad 1' % sf(100 / 18.0, 2), '1+1')]))

# exp-SQ7 中：百分誤差
L8, eL, D, eD, a = 20.0, 0.5, 1.600, 0.005, 0.40e-3
dy = L8 / 8 * 1e-3
lam = a * dy / D
Q.append(sq(T, 2,
    r'在雙縫干涉實驗中，縫距為 0.40 mm（準確已知）。學生量得 8 個條紋間距的總距離為 $20.0\pm0.5$ mm，雙縫與屏幕的距離為 $1.600\pm0.005$ m。',
    r'In a double-slit interference experiment, the slit separation is 0.40 mm (known accurately). A student measures the total distance of 8 fringe spacings as $20.0\pm0.5$ mm and the slit-to-screen distance as $1.600\pm0.005$ m.',
    [P(1, 2, r'求條紋間距。', r'Find the fringe separation.',
       r'$\Delta y=\dfrac{20.0}{8}=%s$ mm \quad 1A' % sf(dy * 1e3, 3), r'$\Delta y=\dfrac{20.0}{8}=%s$ mm \quad 1A' % sf(dy * 1e3, 3), '1A'),
     P(2, 3, r'求光的波長。', r'Find the wavelength of the light.',
       r'$\lambda=\dfrac{(0.40\times10^{-3})(2.50\times10^{-3})}{1.600}$ \quad 1M\\ $=%s$ m \quad 1A' % sci(lam, 3),
       r'$\lambda=\dfrac{(0.40\times10^{-3})(2.50\times10^{-3})}{1.600}$ \quad 1M\\ $=%s$ m \quad 1A' % sci(lam, 3), '1M+1A'),
     P(2, 3, r'分別求兩個讀數的百分誤差，並指出哪一個對波長的誤差影響較大。', r'Find the percentage error of each reading, and state which one affects the error in the wavelength more.',
       r'總距離：$\dfrac{0.5}{20.0}=2.5\%%$；$D$：$\dfrac{0.005}{1.600}\approx%s\%%$ \quad 1\\ 總距離（條紋量度）的影響較大 \quad 1' % sf(0.005 / 1.6 * 100, 2),
       r'Total distance: $\dfrac{0.5}{20.0}=2.5\%%$; $D$: $\dfrac{0.005}{1.600}\approx%s\%%$ \quad 1\\ The total distance (fringe measurement) affects it more \quad 1' % sf(0.005 / 1.6 * 100, 2), '1+1'),
     P(1, 2, r'建議一個方法，減少 (c) 中影響較大的誤差。', r'Suggest a way to reduce the larger error in (c).',
       r'量度更多個條紋間距，或增大 $D$ 令條紋間距較大 \quad 1', r'Measure more fringe spacings, or increase $D$ to make the fringe separation larger \quad 1', '1')]))

# exp-SQ8 易：變數
dy1, D1, D2 = 2.4, 1.2, 1.8
Q.append(sq(T, 1,
    r'一名學生用雙縫研究條紋間距 $\Delta y$ 與雙縫至屏幕距離 $D$ 的關係，激光及雙縫保持不變。',
    r'A student uses a double slit to investigate how the fringe separation $\Delta y$ depends on the slit-to-screen distance $D$. The laser and the double slit are unchanged.',
    [P(2, 3, r'寫出這實驗的自變量、應變量，以及一個控制變量。', r'State the independent variable, the dependent variable and one controlled variable of this experiment.',
       r'自變量：$D$；應變量：$\Delta y$ \quad 1\\ 控制變量：光的波長（同一支激光）或縫距 $a$ \quad 1',
       r'Independent variable: $D$; dependent variable: $\Delta y$ \quad 1\\ Controlled variable: the wavelength (same laser) or the slit separation $a$ \quad 1', '1+1'),
     P(1, 2, r'預測 $\Delta y$ 對 $D$ 的線圖的形狀。', r'Predict the shape of the graph of $\Delta y$ against $D$.',
       r'通過原點的直線（$\Delta y\propto D$）\quad 1', r'A straight line through the origin ($\Delta y\propto D$) \quad 1', '1'),
     P(1, 2, r'$D=1.2$ m 時 $\Delta y=2.4$ mm。預測 $D=1.8$ m 時的 $\Delta y$。', r'When $D=1.2$ m, $\Delta y=2.4$ mm. Predict $\Delta y$ when $D=1.8$ m.',
       r'$\Delta y=2.4\times\dfrac{1.8}{1.2}=%s$ mm \quad 1A' % sf(dy1 * D2 / D1, 2), r'$\Delta y=2.4\times\dfrac{1.8}{1.2}=%s$ mm \quad 1A' % sf(dy1 * D2 / D1, 2), '1A')]))

# exp-SQ9 中：縫距數值不準
D, dy, a_p, a_m = 1.50, 3.6e-3, 0.25e-3, 0.27e-3
lp, lm_ = a_p * dy / D, a_m * dy / D
Q.append(sq(T, 2,
    r'學生用雙縫量度激光的波長，量得 $D=1.50$ m、$\Delta y=3.6$ mm。他起初用雙縫上印着的縫距 0.25 mm 計算；後來老師用另一個準確的方法量得縫距其實是 0.27 mm。',
    r'A student uses a double slit to measure the wavelength of a laser and obtains $D=1.50$ m and $\Delta y=3.6$ mm. He first uses the slit separation 0.25 mm printed on the double slit; later his teacher measures the slit separation by another accurate method and finds that it is actually 0.27 mm.',
    [P(2, 3, r'用印着的縫距求波長。', r'Find the wavelength using the printed slit separation.',
       r'$\lambda=\dfrac{a\Delta y}{D}=\dfrac{(0.25\times10^{-3})(3.6\times10^{-3})}{1.50}$ \quad 1M\\ $=%s$ m \quad 1A' % sci(lp, 3),
       r'$\lambda=\dfrac{a\Delta y}{D}=\dfrac{(0.25\times10^{-3})(3.6\times10^{-3})}{1.50}$ \quad 1M\\ $=%s$ m \quad 1A' % sci(lp, 3), '1M+1A'),
     P(2, 3, r'用量得的縫距求波長，並求 (a) 的結果與此值相差的百分比。', r'Find the wavelength using the measured slit separation, and the percentage difference of the result in (a) from it.',
       r'$\lambda=%s$ m \quad 1A\\ 相差 $=\dfrac{0.27-0.25}{0.27}\times100\%%\approx%s\%%$（偏小）\quad 1A' % (sci(lm_, 3), sf((lm_ - lp) / lm_ * 100, 2)),
       r'$\lambda=%s$ m \quad 1A\\ Difference $=\dfrac{0.27-0.25}{0.27}\times100\%%\approx%s\%%$ (too small) \quad 1A' % (sci(lm_, 3), sf((lm_ - lp) / lm_ * 100, 2)), '1A+1A'),
     P(1, 2, r'用錯縫距所引起的是隨機誤差還是系統誤差？說明理由。', r'Is the error caused by using the wrong slit separation a random error or a systematic error? Give a reason.',
       r'系統誤差，因為每次計算都令結果偏小同一個比例，重複量度取平均不能減少 \quad 1',
       r'Systematic error, because every calculation is too small by the same proportion; averaging repeated readings cannot reduce it \quad 1', '1')]))

# exp-SQ10 中：異常讀數
a, lam = 0.25e-3, 640e-9
Ds = [0.60, 0.90, 1.20, 1.50, 1.80]
dys = [round(lam * D_ / a * 1e3, 2) for D_ in Ds]
dys[2] = 3.60
rat = [y_ / D_ for y_, D_ in zip(dys, Ds)]
good = [r_ for i, r_ in enumerate(rat) if i != 2]
kbar = sum(good) / 4
lam_b = kbar * 1e-3 * a
tb = table([('$D$ / m', ['%.2f' % x for x in Ds]), (r'$\Delta y$ / mm', ['%.2f' % x for x in dys])], hw=2.0, cw=1.3)
Q.append(sq(T, 2,
    r'在雙縫干涉實驗中，縫距為 0.25 mm。學生改變 $D$，每次量度第 1 條至第 8 條亮紋中心之間的距離，再求出條紋間距 $\Delta y$，結果如下表所示。',
    r'In a double-slit interference experiment, the slit separation is 0.25 mm. A student varies $D$, each time measuring the distance between the centres of the 1st and the 8th bright fringes and then finding the fringe separation $\Delta y$. The results are shown in the table.',
    [P(2, 3, r'計算每組數據的 $\dfrac{\Delta y}{D}$，並指出哪一組是異常讀數。', r'Calculate $\dfrac{\Delta y}{D}$ for each set of data, and identify the anomalous reading.',
       r'$\dfrac{\Delta y}{D}$（mm m$^{-1}$）：%s \quad 1\\ $D=1.20$ m 一組（3.00）與其他（約 2.56）不同，是異常讀數 \quad 1' % '、'.join(sf(r_, 3) for r_ in rat),
       r'$\dfrac{\Delta y}{D}$ (mm m$^{-1}$): %s \quad 1\\ The set at $D=1.20$ m (3.00) differs from the others (about 2.56), so it is anomalous \quad 1' % ', '.join(sf(r_, 3) for r_ in rat), '1+1'),
     P(2, 3, r'不計異常讀數，求光的波長。', r'Ignoring the anomalous reading, find the wavelength of the light.',
       r'平均 $\dfrac{\Delta y}{D}=%s\times10^{-3}=\dfrac{\lambda}{a}$ \quad 1M\\ $\lambda=(%s\times10^{-3})(0.25\times10^{-3})=%s$ m \quad 1A' % (sf(kbar, 3), sf(kbar, 3), sci(lam_b, 3)),
       r'Mean $\dfrac{\Delta y}{D}=%s\times10^{-3}=\dfrac{\lambda}{a}$ \quad 1M\\ $\lambda=(%s\times10^{-3})(0.25\times10^{-3})=%s$ m \quad 1A' % (sf(kbar, 3), sf(kbar, 3), sci(lam_b, 3)), '1M+1A'),
     P(1, 2, r'異常的 $\Delta y$ 約為預期值的 $\dfrac{7}{6}$ 倍。提出一個可能的原因。', r'The anomalous $\Delta y$ is about $\dfrac{7}{6}$ of the expected value. Suggest a possible cause.',
       r'第 1 至第 8 條亮紋有 7 個間距，學生誤除以 6（數錯間距數目）\quad 1',
       r'From the 1st to the 8th bright fringe there are 7 spacings; the student wrongly divided by 6 (miscounted the spacings) \quad 1', '1')],
    fig_zh=tb, fig_en=tb))
assert abs(rat[2] - 3.0) < 1e-9 and abs(3.0 / (lam * 1.2 / a * 1e3 / 1.2) - 7 / 6) < 0.01

# exp-SQ11 難：用已知激光校準光柵
l1, t1, t2 = 633e-9, 22.3, 18.6
d = l1 / sind(t1)
l2 = d * sind(t2)
nm2 = math.floor(d / l2)
Q.append(sq(T, 3,
    r'一塊衍射光柵的線數不清楚。學生先用波長 633 nm 的紅色激光垂直照射它，量得第一級衍射角為 $22.3^\circ$；再用一支波長未知的綠色激光照射同一塊光柵，量得第一級衍射角為 $18.6^\circ$。',
    r'The number of lines of a diffraction grating is not known. A student first shines a red laser of wavelength 633 nm normally on it and finds the first-order diffraction angle to be $22.3^\circ$. He then shines a green laser of unknown wavelength on the same grating and finds the first-order diffraction angle to be $18.6^\circ$.',
    [P(2, 3, r'求光柵的縫距及每 mm 的線數。', r'Find the slit separation and the number of lines per mm of the grating.',
       r'$d=\dfrac{\lambda}{\sin\theta}=\dfrac{633\times10^{-9}}{\sin22.3^\circ}=%s$ m \quad 1M\\ 每 mm 約 %s 條線 \quad 1A' % (sci(d, 3), sf(1 / d / 1e3, 3)),
       r'$d=\dfrac{\lambda}{\sin\theta}=\dfrac{633\times10^{-9}}{\sin22.3^\circ}=%s$ m \quad 1M\\ About %s lines per mm \quad 1A' % (sci(d, 3), sf(1 / d / 1e3, 3)), '1M+1A'),
     P(2, 3, r'求綠色激光的波長。', r'Find the wavelength of the green laser.',
       r'$\lambda_g=d\sin18.6^\circ$ \quad 1M\\ $=%s$ m \quad 1A' % sci(l2, 3), r'$\lambda_g=d\sin18.6^\circ$ \quad 1M\\ $=%s$ m \quad 1A' % sci(l2, 3), '1M+1A'),
     P(2, 3, r'證明 $\lambda_g=\lambda_r\dfrac{\sin18.6^\circ}{\sin22.3^\circ}$，並解釋為何即使光柵標示的線數不準確，這方法仍可得到準確的結果。',
       r'Show that $\lambda_g=\lambda_r\dfrac{\sin18.6^\circ}{\sin22.3^\circ}$, and explain why this method gives an accurate result even if the number of lines marked on a grating is inaccurate.',
       r'同一光柵 $d$ 相同：$d=\dfrac{\lambda_r}{\sin22.3^\circ}=\dfrac{\lambda_g}{\sin18.6^\circ}$ \quad 1\\ 結果只需已知波長及兩個角，不需要光柵標示的 $d$，所以標示的誤差不影響結果 \quad 1',
       r'The same grating has the same $d$: $d=\dfrac{\lambda_r}{\sin22.3^\circ}=\dfrac{\lambda_g}{\sin18.6^\circ}$ \quad 1\\ The result needs only the known wavelength and the two angles, not the marked $d$, so any error in the marking does not affect it \quad 1', '1+1'),
     P(1, 2, r'用綠色激光時，在非常闊的屏幕上可看到的最高級別是多少？', r'With the green laser, what is the highest order that can be seen on a very wide screen?',
       r'$\dfrac{d}{\lambda_g}=%s$，最高級別 $=%d$ \quad 1A' % (sf(d / l2, 3), nm2), r'$\dfrac{d}{\lambda_g}=%s$, highest order $=%d$ \quad 1A' % (sf(d / l2, 3), nm2), '1A')]))

# exp-SQ12 中：方格紙上的條紋
pos = [3.0 + 2.5 * k for k in range(15)]
a, D = 0.20e-3, 0.90
dy = 2.5e-3
lam = a * dy / D
D3 = 1.35
Q.append(sq(T, 2,
    r'在雙縫干涉實驗中，縫距為 0.20 mm，屏幕與雙縫相距 0.90 m。學生把一張方格紙貼在屏幕上，條紋如下圖所示（按實際大小的比例放大）。',
    r'In a double-slit interference experiment, the slit separation is 0.20 mm and the screen is 0.90 m from the double slit. A student sticks a piece of graph paper on the screen. The fringes are shown below (enlarged in proportion to the actual size).',
    [P(2, 3, r'利用盡量多的亮紋，求條紋間距。', r'Using as many bright fringes as possible, find the fringe separation.',
       r'第 1 條亮紋中心在 3.0 mm，第 15 條在 38.0 mm，有 14 個間距 \quad 1M\\ $\Delta y=\dfrac{38.0-3.0}{14}=2.5$ mm \quad 1A',
       r'The 1st bright fringe is centred at 3.0 mm and the 15th at 38.0 mm, giving 14 spacings \quad 1M\\ $\Delta y=\dfrac{38.0-3.0}{14}=2.5$ mm \quad 1A', '1M+1A'),
     P(2, 3, r'求光的波長。', r'Find the wavelength of the light.',
       r'$\lambda=\dfrac{(0.20\times10^{-3})(2.5\times10^{-3})}{0.90}$ \quad 1M\\ $=%s$ m \quad 1A' % sci(lam, 3),
       r'$\lambda=\dfrac{(0.20\times10^{-3})(2.5\times10^{-3})}{0.90}$ \quad 1M\\ $=%s$ m \quad 1A' % sci(lam, 3), '1M+1A'),
     P(1, 2, r'若把屏幕移至與雙縫相距 1.35 m，條紋間距會是多少？', r'If the screen is moved to 1.35 m from the double slit, what will the fringe separation be?',
       r'$\Delta y=2.5\times\dfrac{1.35}{0.90}=%s$ mm \quad 1A' % sf(2.5 * D3 / D, 3), r'$\Delta y=2.5\times\dfrac{1.35}{0.90}=%s$ mm \quad 1A' % sf(2.5 * D3 / D, 3), '1A')],
    **figs(gpaper, pos)))

# exp-SQ13 易：光柵在三個 D 的數據
N, lam = 600e3, 532e-9
th = asind(lam * N)
Ds = [0.50, 0.75, 1.00]
PPs = [2 * D_ * tand(th) for D_ in Ds]
PPr = ['%.3f' % x for x in PPs]
thc = atand(float(PPr[2]) / 2 / 1.00)
lc = sind(thc) / N
tb = table([('$D$ / m', ['0.50', '0.75', '1.00']), (r"PP$^{\prime}$ / m", PPr)], hw=2.0, cw=1.4)
Q.append(sq(T, 1,
    r"綠色激光垂直射向每 mm 有 600 條線的衍射光柵。學生在三個不同的光柵至屏幕距離 $D$，量度兩個第一級亮點 P 和 P$^{\prime}$ 之間的距離，結果如下表所示。",
    r"A green laser beam falls normally on a diffraction grating with 600 lines per mm. At three different grating-to-screen distances $D$, a student measures the distance between the two first-order spots P and P$^{\prime}$. The results are shown in the table.",
    [P(2, 3, r'用 $D=1.00$ m 的數據求第一級光束的衍射角。', r'Use the data for $D=1.00$ m to find the first-order diffraction angle.',
       r'$\tan\theta=\dfrac{%s/2}{1.00}$ \quad 1M\\ $\theta=%s^\circ$ \quad 1A' % (PPr[2], sf(thc, 3)),
       r'$\tan\theta=\dfrac{%s/2}{1.00}$ \quad 1M\\ $\theta=%s^\circ$ \quad 1A' % (PPr[2], sf(thc, 3)), '1M+1A'),
     P(2, 3, r'求激光的波長。', r'Find the wavelength of the laser light.',
       r'$d=\dfrac{1}{600}$ mm $=1.67\times10^{-6}$ m \quad 1M\\ $\lambda=d\sin\theta=%s$ m \quad 1A' % sci(lc, 3),
       r'$d=\dfrac{1}{600}$ mm $=1.67\times10^{-6}$ m \quad 1M\\ $\lambda=d\sin\theta=%s$ m \quad 1A' % sci(lc, 3), '1M+1A'),
     P(1, 2, r'為何選用 $D=1.00$ m 的數據最好？', r'Why is it best to use the data for $D=1.00$ m?',
       r'PP$^{\prime}$ 及 $D$ 最大，量度的百分誤差最小 \quad 1', r'PP$^{\prime}$ and $D$ are the largest, so the percentage errors are the smallest \quad 1', '1')],
    fig_zh=tb, fig_en=tb))

# exp-SQ14 難：選擇裝置
lam, D, W = 650e-9, 2.0, 1.0
dA, dB = lam * D / 0.20e-3, lam * D / 0.50e-3
th = asind(lam * 300e3)
yg = D * tand(th)
pA = 1 / (10 * dA * 1e3) * 100
pg = 1 / (2 * yg * 1e3) * 100
Q.append(sq(T, 3,
    r'學生要量度一支激光（波長約 650 nm）的波長。他有雙縫 A（縫距 0.20 mm）、雙縫 B（縫距 0.50 mm）及一塊每 mm 有 300 條線的衍射光柵。屏幕闊 1.0 m，最遠可放在離雙縫（或光柵）2.0 m 處；他用的米尺讀數誤差為 $\pm1$ mm。',
    r'A student wants to measure the wavelength of a laser (about 650 nm). He has double slit A (slit separation 0.20 mm), double slit B (slit separation 0.50 mm) and a diffraction grating with 300 lines per mm. The screen is 1.0 m wide and can be placed at most 2.0 m from the double slit (or grating). His metre rule has a reading error of $\pm1$ mm.',
    [P(2, 3, r'求 $D=2.0$ m 時，用雙縫 A 及雙縫 B 的條紋間距。', r'Find the fringe separations with double slits A and B when $D=2.0$ m.',
       r'$\Delta y=\dfrac{\lambda D}{a}$ \quad 1M\\ A：%s mm；B：%s mm \quad 1A' % (sf(dA * 1e3, 2), sf(dB * 1e3, 2)),
       r'$\Delta y=\dfrac{\lambda D}{a}$ \quad 1M\\ A: %s mm; B: %s mm \quad 1A' % (sf(dA * 1e3, 2), sf(dB * 1e3, 2)), '1M+1A'),
     P(2, 3, r'求 $D=2.0$ m 時，用光柵的兩個第一級亮點之間的距離，並判斷它們是否都落在屏幕上。', r'Find the distance between the two first-order spots with the grating when $D=2.0$ m, and determine whether both fall on the screen.',
       r'$\sin\theta=\lambda N=%s$，$\theta=%s^\circ$；$y=D\tan\theta=%s$ m \quad 1M\\ 兩點相距 $%s$ m $<1.0$ m，都落在屏幕上 \quad 1A' % (sf(lam * 300e3, 3), sf(th, 3), sf(yg, 3), sf(2 * yg, 3)),
       r'$\sin\theta=\lambda N=%s$, $\theta=%s^\circ$; $y=D\tan\theta=%s$ m \quad 1M\\ The spots are $%s$ m apart $<1.0$ m, so both fall on the screen \quad 1A' % (sf(lam * 300e3, 3), sf(th, 3), sf(yg, 3), sf(2 * yg, 3)), '1M+1A'),
     P(2, 4, r'若用雙縫 A 時量度 10 個條紋間距，用光柵時量度兩個第一級亮點之間的距離，估算兩者的百分誤差，並建議應選用哪一個裝置。',
       r'If 10 fringe spacings are measured with double slit A, and the distance between the two first-order spots is measured with the grating, estimate the two percentage errors and recommend which arrangement should be used.',
       r'雙縫 A：$\dfrac{1}{%s}\approx%s\%%$；光柵：$\dfrac{1}{%s}\approx%s\%%$ \quad 1\\ 光柵的百分誤差小得多（亮點亦較清晰光亮），應選用光柵 \quad 1' % (sf(10 * dA * 1e3, 2), sf(pA, 2), sf(2 * yg * 1e3, 3), sf(pg, 2)),
       r'Double slit A: $\dfrac{1}{%s}\approx%s\%%$; grating: $\dfrac{1}{%s}\approx%s\%%$ \quad 1\\ The grating gives a much smaller percentage error (and sharper, brighter spots), so the grating should be used \quad 1' % (sf(10 * dA * 1e3, 2), sf(pA, 2), sf(2 * yg * 1e3, 3), sf(pg, 2)), '1+1')]))

# exp-SQ15 易
a, D, dy = 0.40e-3, 1.60, 2.6e-3
lam = a * dy / D
Q.append(sq(T, 1,
    r'下圖顯示一個雙縫干涉實驗（不按比例），圖中標示了縫距、雙縫與屏幕的距離，以及相鄰兩條亮紋中心之間的距離。',
    r'The figure shows a double-slit interference experiment (not to scale). The slit separation, the distance between the double slit and the screen, and the distance between the centres of two adjacent bright fringes are marked.',
    [P(2, 3, r'求激光的波長。', r'Find the wavelength of the laser light.',
       r'$\lambda=\dfrac{a\Delta y}{D}=\dfrac{(0.40\times10^{-3})(2.6\times10^{-3})}{1.60}$ \quad 1M\\ $=%s$ m \quad 1A' % sci(lam, 2),
       r'$\lambda=\dfrac{a\Delta y}{D}=\dfrac{(0.40\times10^{-3})(2.6\times10^{-3})}{1.60}$ \quad 1M\\ $=%s$ m \quad 1A' % sci(lam, 2), '1M+1A'),
     P(1, 2, r'把激光換成綠色激光，條紋間距會怎樣改變？', r'The laser is replaced by a green laser. How will the fringe separation change?',
       r'綠光波長較短，條紋間距減小 \quad 1', r'Green light has a shorter wavelength, so the fringe separation decreases \quad 1', '1'),
     P(1, 2, r'為何屏幕上的條紋是等距的？', r'Why are the fringes on the screen equally spaced?',
       r'在同一裝置中 $\lambda$、$D$、$a$ 都不變，相鄰亮紋的距離 $\Delta y=\dfrac{\lambda D}{a}$ 是定值 \quad 1',
       r'For the same set-up $\lambda$, $D$ and $a$ are constant, so the distance between adjacent fringes $\Delta y=\dfrac{\lambda D}{a}$ is constant \quad 1', '1')],
    **figs(setup, a='0.40 mm', D='1.60 m', dy='2.6 mm')))

# exp-SQ16 中：燈泡 + 濾光片 + 光柵
N = 300e3
tlo, thi = asind(620e-9 * N), asind(680e-9 * N)
Q.append(sq(T, 2,
    r'學生用下圖的裝置觀察衍射光柵的光譜（俯視圖，不按比例）。鎢絲燈泡發出白光，光柵每 mm 有 300 條線。',
    r'A student uses the set-up in the figure to observe the spectrum produced by a diffraction grating (top view, not to scale). The tungsten lamp gives out white light and the grating has 300 lines per mm.',
    [P(2, 3, r'先不放濾光片。描述屏幕上第一級的圖樣，並說明中央是甚麼顏色。', r'First, without the filter, describe the first-order pattern on the screen and state the colour at the centre.',
       r'中央是白色（各色光在 $n=0$ 都相長干涉）\quad 1\\ 兩旁的第一級是連續光譜，紫色最近中央、紅色最遠 \quad 1',
       r'The centre is white (all colours interfere constructively at $n=0$) \quad 1\\ On each side the first order is a continuous spectrum, violet nearest the centre and red farthest \quad 1', '1+1'),
     P(2, 3, r'加上紅色濾光片後，只有波長 620 nm 至 680 nm 的光通過。求第一級紅色光帶兩端的衍射角。', r'With the red filter, only light of wavelengths 620 nm to 680 nm passes. Find the diffraction angles of the two ends of the first-order red band.',
       r'$\sin\theta=\lambda N$ \quad 1M\\ $\theta_{620}=%s^\circ$，$\theta_{680}=%s^\circ$ \quad 1A' % (sf(tlo, 3), sf(thi, 3)),
       r'$\sin\theta=\lambda N$ \quad 1M\\ $\theta_{620}=%s^\circ$, $\theta_{680}=%s^\circ$ \quad 1A' % (sf(tlo, 3), sf(thi, 3)), '1M+1A'),
     P(1, 2, r'為何用激光量度波長，比用燈泡加濾光片準確？', r'Why is a laser more accurate than a lamp with a filter for measuring wavelength?',
       r'激光只有單一波長，形成細小清晰的亮點，位置易準確量度（加濾光片的燈泡形成一條有闊度的光帶）\quad 1',
       r'A laser has a single wavelength and gives small sharp spots whose positions can be measured accurately (the filtered lamp gives a band of finite width) \quad 1', '1')],
    fig_zh=lampsetup('zh', '衍射光柵'), fig_en=lampsetup('en', 'grating')))

# exp-SQ17 中：Δy 對 λ 的線圖
D, a = 1.50, 0.30e-3
lams = [405, 450, 532, 635, 650]
kk = D / a  # Δy = λ D / a
pts = [(l, l * 1e-9 * kk * 1e3) for l in lams]
g = grid_graph(7, 7, 100, 0.5, r'$\lambda$ / nm', r'$\Delta y$ / mm', pts=pts, lines=[((0, 0), (700, 700e-9 * kk * 1e3))], xfmt='%.0f', yfmt='%.1f')
Q.append(sq(T, 2,
    r'學生用同一塊雙縫，屏幕與雙縫相距 1.50 m，先後用五支已知波長的激光，量度條紋間距 $\Delta y$，畫出 $\Delta y$ 對 $\lambda$ 的線圖如下。',
    r'Using the same double slit with the screen 1.50 m from it, a student uses five lasers of known wavelengths in turn, measures the fringe separation $\Delta y$ and plots $\Delta y$ against $\lambda$ as shown.',
    [P(1, 2, r'線圖顯示 $\Delta y$ 與 $\lambda$ 有甚麼關係？', r'What relationship between $\Delta y$ and $\lambda$ does the graph show?',
       r'通過原點的直線，$\Delta y$ 與 $\lambda$ 成正比 \quad 1', r'A straight line through the origin: $\Delta y$ is directly proportional to $\lambda$ \quad 1', '1'),
     P(2, 3, r'求線的斜率（$\Delta y$ 及 $\lambda$ 都用 m 為單位）。', r'Find the slope of the line (with $\Delta y$ and $\lambda$ both in m).',
       r'例如由 (0, 0) 及 (600 nm, 3.0 mm)：斜率 $=\dfrac{3.0\times10^{-3}}{600\times10^{-9}}$ \quad 1M\\ $=%s$（接受 4800 至 5200）\quad 1A' % sf(kk, 2),
       r'e.g. from (0, 0) and (600 nm, 3.0 mm): slope $=\dfrac{3.0\times10^{-3}}{600\times10^{-9}}$ \quad 1M\\ $=%s$ (accept 4800 to 5200) \quad 1A' % sf(kk, 2), '1M+1A'),
     P(2, 3, r'求雙縫的縫距。', r'Find the slit separation of the double slit.',
       r'斜率 $=\dfrac{D}{a}$ \quad 1M\\ $a=\dfrac{1.50}{%s}=%s$ m $=%s$ mm \quad 1A' % (sf(kk, 2), sci(a, 2), sf(a * 1e3, 2)),
       r'Slope $=\dfrac{D}{a}$ \quad 1M\\ $a=\dfrac{1.50}{%s}=%s$ m $=%s$ mm \quad 1A' % (sf(kk, 2), sci(a, 2), sf(a * 1e3, 2)), '1M+1A')],
    fig=g))

# exp-SQ18 難：亮紋位置對編號的線圖
k_ = [1, 2, 3, 4, 5, 6, 7]
xs = [12.0, 14.4, 16.6, 19.1, 21.4, 23.8, 26.1]
n_ = len(k_); mk = sum(k_) / n_; mx = sum(xs) / n_
slope = sum((k - mk) * (x - mx) for k, x in zip(k_, xs)) / sum((k - mk) ** 2 for k in k_)
icp = mx - slope * mk
a, D = 0.25e-3, 1.20
lam = a * slope * 1e-3 / D
g = grid_graph(8, 9, 1, 2.0, '$k$', '$x$ / mm', pts=list(zip(k_, xs)), lines=[((0.5, icp + 0.5 * slope), (7.6, icp + 7.6 * slope))], xfmt='%.0f', yfmt='%.0f', y0=10.0)
Q.append(sq(T, 3,
    r'在雙縫干涉實驗中，縫距為 0.25 mm，屏幕與雙縫相距 1.20 m。學生把米尺貼在屏幕上，由左至右把亮紋編號 $k=1,2,\dots,7$，讀出每條亮紋中心的位置 $x$，並畫出 $x$ 對 $k$ 的線圖及最佳擬合直線如下。',
    r"In a double-slit interference experiment, the slit separation is 0.25 mm and the screen is 1.20 m from the double slit. A student fixes a metre rule on the screen, numbers the bright fringes $k=1,2,\dots,7$ from left to right, reads the position $x$ of the centre of each fringe, and plots $x$ against $k$ with the best-fit line as shown.",
    [P(1, 2, r'解釋為何線的斜率等於條紋間距。', r'Explain why the slope of the line equals the fringe separation.',
       r'$k$ 每增加 1（下一條亮紋），$x$ 增加一個條紋間距，所以斜率 $=\Delta y$ \quad 1',
       r'Each increase of 1 in $k$ (the next bright fringe) increases $x$ by one fringe separation, so the slope $=\Delta y$ \quad 1', '1'),
     P(2, 3, r'求線的斜率。', r'Find the slope of the line.',
       r'在線上取兩點相距較遠，例如 $k=1$ 及 $k=7$ \quad 1M\\ 斜率 $\approx%s$ mm（接受 2.30 至 2.40 mm）\quad 1A' % sf(slope, 3),
       r'Take two widely separated points on the line, e.g. at $k=1$ and $k=7$ \quad 1M\\ Slope $\approx%s$ mm (accept 2.30 to 2.40 mm) \quad 1A' % sf(slope, 3), '1M+1A'),
     P(2, 3, r'求光的波長。', r'Find the wavelength of the light.',
       r'$\lambda=\dfrac{a\Delta y}{D}=\dfrac{(0.25\times10^{-3})(%s\times10^{-3})}{1.20}$ \quad 1M\\ $\approx%s$ m \quad 1A' % (sf(slope, 3), sci(lam, 3)),
       r'$\lambda=\dfrac{a\Delta y}{D}=\dfrac{(0.25\times10^{-3})(%s\times10^{-3})}{1.20}$ \quad 1M\\ $\approx%s$ m \quad 1A' % (sf(slope, 3), sci(lam, 3)), '1M+1A'),
     P(1, 2, r'與只用 $\dfrac{x_7-x_1}{6}$ 計算比較，用線圖有甚麼好處？', r'Compared with calculating $\dfrac{x_7-x_1}{6}$ only, what is the advantage of using the graph?',
       r'用了全部七個讀數，可減少個別讀數的隨機誤差，並可找出異常讀數 \quad 1',
       r'All seven readings are used, which reduces the random error of individual readings and reveals anomalous readings \quad 1', '1')],
    fig=g))

# =====================================================================
# exp S 12
# =====================================================================
m_, N = 0.38, 600e3
lam = m_ / N
Q.append(s(T, 1, 2, 3,
    r'在衍射光柵實驗中，學生畫出 $\sin\theta$ 對級別 $n$ 的線圖，得到一條通過原點的直線，斜率為 0.38。光柵每 mm 有 600 條線。求光的波長。',
    r'In a diffraction grating experiment, a student plots $\sin\theta$ against the order $n$ and obtains a straight line through the origin with slope 0.38. The grating has 600 lines per mm. Find the wavelength of the light.',
    r'斜率 $=\dfrac{\lambda}{d}$，$d=\dfrac{1}{600}$ mm $=1.67\times10^{-6}$ m \quad 1M\\ $\lambda=0.38\times1.67\times10^{-6}=%s$ m \quad 1A' % sci(lam, 2),
    r'Slope $=\dfrac{\lambda}{d}$, $d=\dfrac{1}{600}$ mm $=1.67\times10^{-6}$ m \quad 1M\\ $\lambda=0.38\times1.67\times10^{-6}=%s$ m \quad 1A' % sci(lam, 2)))

a, D, L12 = 0.30e-3, 1.25, 26.4
dy = L12 / 11 * 1e-3
lam = a * dy / D
Q.append(s(T, 1, 3, 4,
    r'在雙縫干涉實驗中，縫距為 0.30 mm，屏幕與雙縫相距 1.25 m。學生量得 12 條亮紋中，第一條至最後一條的中心相距 26.4 mm。求光的波長。',
    r'In a double-slit interference experiment, the slit separation is 0.30 mm and the screen is 1.25 m from the double slit. For 12 bright fringes, the student finds that the centres of the first and the last are 26.4 mm apart. Find the wavelength of the light.',
    r'12 條亮紋有 11 個間距：$\Delta y=\dfrac{26.4}{11}=%s$ mm \quad 1M\\ $\lambda=\dfrac{(0.30\times10^{-3})(%s\times10^{-3})}{1.25}$ \quad 1M\\ $=%s$ m \quad 1A' % (sf(dy * 1e3, 2), sf(dy * 1e3, 2), sci(lam, 3)),
    r'12 bright fringes give 11 spacings: $\Delta y=\dfrac{26.4}{11}=%s$ mm \quad 1M\\ $\lambda=\dfrac{(0.30\times10^{-3})(%s\times10^{-3})}{1.25}$ \quad 1M\\ $=%s$ m \quad 1A' % (sf(dy * 1e3, 2), sf(dy * 1e3, 2), sci(lam, 3))))

lam, k = 633e-9, 2.11e-3
a = lam / k
Q.append(s(T, 1, 2, 3,
    r'學生用波長 633 nm 的激光做雙縫干涉實驗，畫出條紋間距 $\Delta y$ 對雙縫至屏幕距離 $D$ 的線圖，得到通過原點的直線，斜率為 2.11 mm m$^{-1}$。求雙縫的縫距。',
    r'A student does a double-slit interference experiment with a laser of wavelength 633 nm and plots the fringe separation $\Delta y$ against the slit-to-screen distance $D$. A straight line through the origin with slope 2.11 mm m$^{-1}$ is obtained. Find the slit separation of the double slit.',
    r'斜率 $=\dfrac{\lambda}{a}=2.11\times10^{-3}$ \quad 1M\\ $a=\dfrac{633\times10^{-9}}{2.11\times10^{-3}}=%s$ m $=%s$ mm \quad 1A' % (sci(a, 3), sf(a * 1e3, 3)),
    r'Slope $=\dfrac{\lambda}{a}=2.11\times10^{-3}$ \quad 1M\\ $a=\dfrac{633\times10^{-9}}{2.11\times10^{-3}}=%s$ m $=%s$ mm \quad 1A' % (sci(a, 3), sf(a * 1e3, 3))))

lam, th = 532e-9, 15.4
d = lam / sind(th)
Q.append(s(T, 1, 2, 3,
    r'波長 532 nm 的激光垂直射向一塊衍射光柵，第一級光束的衍射角為 $15.4^\circ$。求光柵每 mm 的線數。',
    r'Laser light of wavelength 532 nm falls normally on a diffraction grating. The first-order diffraction angle is $15.4^\circ$. Find the number of lines per mm of the grating.',
    r'$d=\dfrac{\lambda}{\sin\theta}=\dfrac{532\times10^{-9}}{\sin15.4^\circ}=%s$ m \quad 1M\\ 每 mm 線數 $=\dfrac{1}{d}\approx%s$ \quad 1A' % (sci(d, 3), sf(1 / d / 1e3, 3)),
    r'$d=\dfrac{\lambda}{\sin\theta}=\dfrac{532\times10^{-9}}{\sin15.4^\circ}=%s$ m \quad 1M\\ Lines per mm $=\dfrac{1}{d}\approx%s$ \quad 1A' % (sci(d, 3), sf(1 / d / 1e3, 3))))

k2, N = 0.84, 600e3
th = atand(k2 / 2)
lam = sind(th) / N
Q.append(s(T, 2, 3, 4,
    r"在衍射光柵實驗中（每 mm 600 條線），學生改變光柵與屏幕的距離 $D$，量度兩個第一級亮點之間的距離 PP$^{\prime}$，畫出 PP$^{\prime}$ 對 $D$ 的線圖，得到通過原點的直線，斜率為 0.84。求激光的波長。",
    r"In a diffraction grating experiment (600 lines per mm), a student varies the grating-to-screen distance $D$ and measures the distance PP$^{\prime}$ between the two first-order spots. The graph of PP$^{\prime}$ against $D$ is a straight line through the origin with slope 0.84. Find the wavelength of the laser light.",
    r"PP$^{\prime}=2D\tan\theta$，斜率 $=2\tan\theta=0.84$，$\tan\theta=0.42$ \quad 1M\\ $\theta=%s^\circ$ \quad 1M\\ $\lambda=d\sin\theta=\dfrac{\sin%s^\circ}{600\times10^{3}}=%s$ m \quad 1A" % (sf(th, 3), sf(th, 3), sci(lam, 3)),
    r"PP$^{\prime}=2D\tan\theta$, so slope $=2\tan\theta=0.84$, $\tan\theta=0.42$ \quad 1M\\ $\theta=%s^\circ$ \quad 1M\\ $\lambda=d\sin\theta=\dfrac{\sin%s^\circ}{600\times10^{3}}=%s$ m \quad 1A" % (sf(th, 3), sf(th, 3), sci(lam, 3))))

k, D = 1.30e-6, 2.0
lam = k / D
Q.append(s(T, 2, 2, 3,
    r'學生用同一支激光，屏幕與雙縫相距 2.0 m，換上不同縫距 $a$ 的雙縫，畫出條紋間距 $\Delta y$ 對 $\dfrac{1}{a}$ 的線圖，得到通過原點的直線，斜率為 $1.30\times10^{-6}$ m$^{2}$。求激光的波長。',
    r'Using the same laser with the screen 2.0 m from the double slit, a student uses double slits of different slit separations $a$ and plots the fringe separation $\Delta y$ against $\dfrac{1}{a}$. A straight line through the origin with slope $1.30\times10^{-6}$ m$^{2}$ is obtained. Find the wavelength of the laser light.',
    r'$\Delta y=\lambda D\times\dfrac{1}{a}$，斜率 $=\lambda D$ \quad 1M\\ $\lambda=\dfrac{1.30\times10^{-6}}{2.0}=%s$ m \quad 1A' % sci(lam, 3),
    r'$\Delta y=\lambda D\times\dfrac{1}{a}$, so slope $=\lambda D$ \quad 1M\\ $\lambda=\dfrac{1.30\times10^{-6}}{2.0}=%s$ m \quad 1A' % sci(lam, 3)))

L, n_true, n_wrong = 21.6, 9, 10
pct = (n_true / n_wrong - 1) * 100
Q.append(s(T, 2, 2, 3,
    r'學生量得第 1 條至第 10 條亮紋中心相距 21.6 mm，但他把 21.6 mm 除以 10 作為條紋間距，再計算波長。求他所得的波長與正確值相差的百分比，並指出偏大還是偏小。',
    r'A student finds that the centres of the 1st and the 10th bright fringes are 21.6 mm apart, but he divides 21.6 mm by 10 to get the fringe separation and then calculates the wavelength. Find the percentage difference of his wavelength from the correct value, and state whether it is too large or too small.',
    r'正確 $\Delta y=\dfrac{21.6}{9}=2.40$ mm；他的 $\Delta y=2.16$ mm \quad 1M\\ $\lambda\propto\Delta y$，相差 $\dfrac{2.16-2.40}{2.40}\times100\%%=%s\%%$，偏小 10\%% \quad 1A' % sf(pct, 2),
    r'Correct $\Delta y=\dfrac{21.6}{9}=2.40$ mm; his $\Delta y=2.16$ mm \quad 1M\\ $\lambda\propto\Delta y$: difference $=\dfrac{2.16-2.40}{2.40}\times100\%%=%s\%%$, i.e. 10\%% too small \quad 1A' % sf(pct, 2)))

N, th3 = 400e3, 54.0
d = 1 / N
lam = d * sind(th3) / 3
Q.append(s(T, 2, 3, 4,
    r'單色光垂直射向每 mm 有 400 條線的衍射光柵，第三級光束的衍射角為 $54.0^\circ$。求光的波長，並求在非常闊的屏幕上可看到的最高級別。',
    r'Monochromatic light falls normally on a diffraction grating with 400 lines per mm. The third-order diffraction angle is $54.0^\circ$. Find the wavelength of the light and the highest order that can be seen on a very wide screen.',
    r'$\lambda=\dfrac{d\sin\theta}{3}=\dfrac{(2.5\times10^{-6})\sin54.0^\circ}{3}$ \quad 1M\\ $=%s$ m \quad 1A\\ $\dfrac{d}{\lambda}=%s$，最高級別 $=%d$ \quad 1A' % (sci(lam, 3), sf(d / lam, 3), math.floor(d / lam)),
    r'$\lambda=\dfrac{d\sin\theta}{3}=\dfrac{(2.5\times10^{-6})\sin54.0^\circ}{3}$ \quad 1M\\ $=%s$ m \quad 1A\\ $\dfrac{d}{\lambda}=%s$, highest order $=%d$ \quad 1A' % (sci(lam, 3), sf(d / lam, 3), math.floor(d / lam))))

N, th, a, D = 500e3, 18.4, 0.30e-3, 1.50
lam = sind(th) / N
dy = lam * D / a
Q.append(s(T, 2, 3, 4,
    r'一支激光垂直射向每 mm 有 500 條線的衍射光柵，第一級光束的衍射角為 $18.4^\circ$。同一支激光照射縫距 0.30 mm 的雙縫，屏幕與雙縫相距 1.50 m。求雙縫形成的條紋間距。',
    r'A laser beam falls normally on a diffraction grating with 500 lines per mm, and the first-order diffraction angle is $18.4^\circ$. The same laser illuminates a double slit of slit separation 0.30 mm, with the screen 1.50 m from the double slit. Find the fringe separation produced by the double slit.',
    r'$\lambda=d\sin\theta=(2.0\times10^{-6})\sin18.4^\circ=%s$ m \quad 1M\\ $\Delta y=\dfrac{\lambda D}{a}=\dfrac{(%s)(1.50)}{0.30\times10^{-3}}$ \quad 1M\\ $=%s$ mm \quad 1A' % (sci(lam, 3), sci(lam, 3), sf(dy * 1e3, 3)),
    r'$\lambda=d\sin\theta=(2.0\times10^{-6})\sin18.4^\circ=%s$ m \quad 1M\\ $\Delta y=\dfrac{\lambda D}{a}=\dfrac{(%s)(1.50)}{0.30\times10^{-3}}$ \quad 1M\\ $=%s$ mm \quad 1A' % (sci(lam, 3), sci(lam, 3), sf(dy * 1e3, 3))))

N, lam, W = 600e3, 650e-9, 0.60
th = asind(lam * N)
Dmax = (W / 2) / tand(th)
Q.append(s(T, 2, 3, 4,
    r'學生用波長 650 nm 的激光及每 mm 有 600 條線的衍射光柵做實驗。屏幕闊 0.60 m，中央對準激光束。要兩個第一級亮點都落在屏幕上，光柵與屏幕的距離最大是多少？',
    r'A student uses a laser of wavelength 650 nm and a diffraction grating with 600 lines per mm. The screen is 0.60 m wide with its centre in line with the laser beam. What is the maximum grating-to-screen distance for both first-order spots to fall on the screen?',
    r'$\sin\theta=\lambda N=0.39$，$\theta=%s^\circ$ \quad 1M\\ 每個亮點最多離中央 0.30 m：$D\tan\theta\le0.30$ \quad 1M\\ $D\le%s$ m \quad 1A' % (sf(th, 3), sf(Dmax, 3)),
    r'$\sin\theta=\lambda N=0.39$, $\theta=%s^\circ$ \quad 1M\\ Each spot can be at most 0.30 m from the centre: $D\tan\theta\le0.30$ \quad 1M\\ $D\le%s$ m \quad 1A' % (sf(th, 3), sf(Dmax, 3))))

dy, a, N, th = 2.8e-3, 0.25e-3, 600e3, 23.0
lam = sind(th) / N
D = a * dy / lam
Q.append(s(T, 3, 3, 4,
    r'一支激光垂直射向每 mm 有 600 條線的衍射光柵，第一級光束的衍射角為 $23.0^\circ$。同一支激光照射縫距 0.25 mm 的雙縫時，屏幕上的條紋間距為 2.8 mm。求雙縫與屏幕的距離。',
    r'A laser beam falls normally on a diffraction grating with 600 lines per mm, and the first-order diffraction angle is $23.0^\circ$. When the same laser illuminates a double slit of slit separation 0.25 mm, the fringe separation on the screen is 2.8 mm. Find the distance between the double slit and the screen.',
    r'$\lambda=d\sin\theta=\dfrac{\sin23.0^\circ}{600\times10^{3}}=%s$ m \quad 1M\\ $D=\dfrac{a\Delta y}{\lambda}=\dfrac{(0.25\times10^{-3})(2.8\times10^{-3})}{%s}$ \quad 1M\\ $=%s$ m \quad 1A' % (sci(lam, 3), sci(lam, 3), sf(D, 3)),
    r'$\lambda=d\sin\theta=\dfrac{\sin23.0^\circ}{600\times10^{3}}=%s$ m \quad 1M\\ $D=\dfrac{a\Delta y}{\lambda}=\dfrac{(0.25\times10^{-3})(2.8\times10^{-3})}{%s}$ \quad 1M\\ $=%s$ m \quad 1A' % (sci(lam, 3), sci(lam, 3), sf(D, 3))))

L, eL, D, eD, a = 24.0, 0.5, 1.20, 0.01, 0.30e-3
lam = a * (L / 10e3) / D
lmax = a * ((L + eL) / 10e3) / (D - eD)
lmin = a * ((L - eL) / 10e3) / (D + eD)
Q.append(s(T, 3, 3, 4,
    r'在雙縫干涉實驗中，縫距為 0.30 mm（準確已知）。學生量得 10 個條紋間距的總距離為 $24.0\pm0.5$ mm，雙縫與屏幕的距離為 $1.20\pm0.01$ m。求波長的數值，以及它可能的最大值和最小值。',
    r'In a double-slit interference experiment, the slit separation is 0.30 mm (known accurately). The student measures the total distance of 10 fringe spacings as $24.0\pm0.5$ mm and the slit-to-screen distance as $1.20\pm0.01$ m. Find the value of the wavelength and its possible maximum and minimum values.',
    r'$\lambda=\dfrac{(0.30\times10^{-3})(2.40\times10^{-3})}{1.20}=%s$ nm \quad 1A\\ 最大：$\dfrac{(0.30\times10^{-3})(2.45\times10^{-3})}{1.19}=%s$ nm \quad 1M\\ 最小：$\dfrac{(0.30\times10^{-3})(2.35\times10^{-3})}{1.21}=%s$ nm \quad 1A' % (sf(lam * 1e9, 3), sf(lmax * 1e9, 3), sf(lmin * 1e9, 3)),
    r'$\lambda=\dfrac{(0.30\times10^{-3})(2.40\times10^{-3})}{1.20}=%s$ nm \quad 1A\\ Maximum: $\dfrac{(0.30\times10^{-3})(2.45\times10^{-3})}{1.19}=%s$ nm \quad 1M\\ Minimum: $\dfrac{(0.30\times10^{-3})(2.35\times10^{-3})}{1.21}=%s$ nm \quad 1A' % (sf(lam * 1e9, 3), sf(lmax * 1e9, 3), sf(lmin * 1e9, 3))))


# =====================================================================
# 自我檢查
# =====================================================================
def _selfcheck():
    from collections import Counter
    import re
    for opts, corr, letter in CHECK:
        assert len(opts) == 4 and len(set(opts)) == 4, opts
        assert opts['ABCD'.index(letter)] == corr
    kinds = Counter((q['topic'], q['kind']) for q in Q)
    want = {('ds', 'MC'): 10, ('ds', 'SQ'): 6, ('ds', 'S'): 4, ('grat', 'MC'): 10, ('grat', 'SQ'): 6, ('grat', 'S'): 4,
            ('exp', 'MC'): 30, ('exp', 'SQ'): 18, ('exp', 'S'): 12}
    assert dict(kinds) == want, kinds
    assert len(Q) == 100
    diff = Counter(q['diff'] for q in Q)
    assert 25 <= diff[1] <= 35 and 45 <= diff[2] <= 55 and 15 <= diff[3] <= 25, diff
    ans = Counter(q['answer'] for q in Q if q['kind'] == 'MC')
    assert max(ans.values()) - min(ans.values()) <= 2, ans
    for q in Q:
        if q['kind'] == 'SQ':
            assert 2 <= sum(p['marks'] for p in q['parts']) <= 8 and 2 <= len(q['parts']) <= 4
        if q['kind'] == 'S':
            assert 2 <= q['marks'] <= 3
        for k in ('zh', 'en'):
            assert '<br' not in q[k]
    nfig = sum(1 for q in Q if q['kind'] == 'SQ' and (q.get('fig') or q.get('fig_zh') or any(p.get('fig') or p.get('fig_zh') for p in q['parts'])))
    return diff, ans, nfig


_DIFF, _ANS, _NFIG = _selfcheck()
if __name__ == '__main__':
    print('題數', len(Q), '難度', dict(_DIFF), 'MC 答案', dict(_ANS), 'SQ 有圖', _NFIG)
