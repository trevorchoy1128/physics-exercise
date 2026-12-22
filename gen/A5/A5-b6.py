# A5 新題 批次 A5-b6：以分子運動解釋（explain）、分子運動論公式（kinetic）
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
from figlib import thermometer, bulb  # noqa: F401
import math
import random

TOPICS = {'explain': {'zh': '以分子運動解釋', 'en': 'Molecular explanations'},
          'kinetic': {'zh': '分子運動論公式', 'en': 'Kinetic theory equation'}}
T = 'explain'
R, NA = 8.31, 6.02e23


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
        e += 1
        m = x / 10 ** e
    return r'%s\times10^{%d}' % ('%.*f' % (n - 1, m), e)


C = '\u00b0C'
PIC = r'\begin{tikzpicture}[font=\small,line cap=round,line join=round]'
END = r'\end{tikzpicture}'
AR = r'-{Stealth[length=2.2mm]}'
ARs = r'-{Stealth[length=1.5mm]}'
GIVEN_ZH = r'（$R=8.31$ J mol$^{-1}$ K$^{-1}$，$N_A=6.02\times10^{23}$ mol$^{-1}$）'
GIVEN_EN = r'($R=8.31$ J mol$^{-1}$ K$^{-1}$, $N_A=6.02\times10^{23}$ mol$^{-1}$)'
KE = r'$E_K=\dfrac{3RT}{2N_A}$'


def dimv(x, y1, y2, lab, side='right'):
    return (r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (%.3f,%.3f) -- (%.3f,%.3f) node[midway,%s,inner sep=2pt] {%s};'
            % (x, y1, x, y2, side, lab))


def dimh(x1, x2, y, lab, side='below'):
    return (r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (%.3f,%.3f) -- (%.3f,%.3f) node[midway,%s,inner sep=2pt] {%s};'
            % (x1, y, x2, y, side, lab))


def molecules(x0, y0, x1, y1, n, seed, arrows=True, r=0.055, dmin=0.42, alen=0.3):
    """在長方形內隨機放 n 個分子（小黑點）及速度箭咀。"""
    rnd = random.Random(seed)
    pts = []
    tries = 0
    while len(pts) < n and tries < 5000:
        tries += 1
        x = rnd.uniform(x0 + 0.18, x1 - 0.18)
        y = rnd.uniform(y0 + 0.18, y1 - 0.18)
        if all((x - a) ** 2 + (y - b) ** 2 > dmin ** 2 for a, b in pts):
            pts.append((x, y))
    s = ''
    for x, y in pts:
        s += r'\fill (%.3f,%.3f) circle (%.3f);' % (x, y, r)
        if arrows:
            l = alen * rnd.uniform(0.8, 1.1)
            for _ in range(200):
                a = rnd.uniform(0, 2 * math.pi)
                ex, ey = x + l * math.cos(a), y + l * math.sin(a)
                if x0 + 0.06 < ex < x1 - 0.06 and y0 + 0.06 < ey < y1 - 0.06:
                    break
            s += r'\draw[line width=0.4pt,%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (ARs, x, y, ex, ey)
    return s


def figs(fn, *a, **k):
    return {'fig_zh': fn('zh', *a, **k), 'fig_en': fn('en', *a, **k)}


# ---------------- 圖：方格坐標圖 ----------------
def graph(xr, yr, xlab, ylab, items='', s=0.5, xt=2, yt=2, xfmt='%g', yfmt='%g'):
    x0, x1, dx = xr
    y0, y1, dy = yr
    nx, ny = round((x1 - x0) / dx), round((y1 - y0) / dy)
    X = lambda v: (v - x0) / dx * s
    Y = lambda v: (v - y0) / dy * s
    W, H = nx * s, ny * s
    b = PIC
    b += r'\draw[gray!45,line width=0.25pt,step=%.3f] (0,0) grid (%.3f,%.3f);' % (s, W, H)
    b += r'\draw[thick,%s] (0,0) -- (%.3f,0) node[right] {%s};' % (AR, W + 0.45, xlab)
    b += r'\draw[thick,%s] (0,0) -- (0,%.3f) node[above] {%s};' % (AR, H + 0.45, ylab)
    for i in range(xt, nx + 1, xt):
        v = x0 + i * dx
        b += r'\draw (%.3f,0) -- ++(0,-0.08); \node[below,font=\footnotesize,inner sep=2pt] at (%.3f,-0.05) {%s};' % (X(v), X(v), xfmt % v)
    for j in range(yt, ny + 1, yt):
        v = y0 + j * dy
        b += r'\draw (0,%.3f) -- ++(-0.08,0); \node[left,font=\footnotesize,inner sep=2pt] at (-0.05,%.3f) {%s};' % (Y(v), Y(v), yfmt % v)
    b += r'\node[below left,font=\footnotesize,inner sep=1.5pt] at (0,0) {0};'
    b += items(X, Y) if callable(items) else items
    return b + END


def curve(X, Y, f, a, b_, n=60, opt='thick'):
    pts = ' -- '.join('(%.3f,%.3f)' % (X(a + (b_ - a) * i / n), Y(f(a + (b_ - a) * i / n))) for i in range(n + 1))
    return r'\draw[%s] %s;' % (opt, pts)


def dot(X, Y, x, y, lab=None, pos='above right'):
    s = r'\fill (%.3f,%.3f) circle (1.6pt);' % (X(x), Y(y))
    if lab:
        s += r'\node[%s,inner sep=2pt,fill=white] at (%.3f,%.3f) {%s};' % (pos, X(x), Y(y), lab)
    return s


# ---------------- 圖：表格 ----------------
def table(rows, hw=2.6, cw=1.3, rh=0.62):
    ncol = len(rows[0][1]) + 1
    W = hw + (ncol - 1) * cw
    H = rh * len(rows)
    b = PIC + r'\draw (0,0) rectangle (%.2f,%.2f);' % (W, -H)
    for r_ in range(1, len(rows)):
        b += r'\draw (0,%.2f) -- (%.2f,%.2f);' % (-r_ * rh, W, -r_ * rh)
    for c in range(ncol - 1):
        x = hw + c * cw
        b += r'\draw (%.2f,0) -- (%.2f,%.2f);' % (x, x, -H)
    for r_, (h, vals) in enumerate(rows):
        y = -(r_ + 0.5) * rh
        b += r'\node at (%.2f,%.2f) {%s};' % (hw / 2, y, h)
        for c, v in enumerate(vals):
            b += r'\node at (%.2f,%.2f) {%s};' % (hw + (c + 0.5) * cw, y, v)
    return b + END


def tab2(L, rows, **k):
    """rows: [((中標題, 英標題), [值...]), ...]"""
    i = 0 if L == 'zh' else 1
    return table([(h[i] if isinstance(h, tuple) else h, v) for h, v in rows], **k)


# ---------------- 圖：裝置 ----------------
def syringe(L, push=False, pull=False, n=12, seed=3, pos=3.6):
    """封口注射器（橫放），內有空氣分子。push/pull：活塞被推入／拉出的箭咀。"""
    t = {'zh': ('封口', '空氣', '活塞', '推', '拉'), 'en': ('sealed end', 'air', 'piston', 'push', 'pull')}[L]
    s = PIC
    s += r'\draw[thick] (0,-0.12) -- (0.6,-0.12) -- (0.6,-0.6) -- (5.4,-0.6) (0,0.12) -- (0.6,0.12) -- (0.6,0.6) -- (5.4,0.6);'
    s += r'\draw[thick,fill=black] (-0.12,-0.2) rectangle (0,0.2);'
    s += r'\node[left,inner sep=4pt] at (-0.12,0) {%s};' % t[0]
    s += molecules(0.6, -0.6, pos, 0.6, n, seed)
    s += r'\fill[gray!60] (%.2f,-0.58) rectangle (%.2f,0.58); \draw (%.2f,-0.58) rectangle (%.2f,0.58);' % (pos, pos + 0.2, pos, pos + 0.2)
    s += r'\draw[thick] (%.2f,-0.08) rectangle (%.2f,0.08); \draw[thick] (%.2f,-0.5) rectangle (%.2f,0.5);' % (pos + 0.2, pos + 2.6, pos + 2.6, pos + 2.75)
    s += r'\draw[thin] (%.2f,0.58) -- (%.2f,1.05) node[above,inner sep=1pt] {%s};' % (pos + 0.1, pos + 0.4, t[2])
    s += r'\node[below,inner sep=4pt] at (%.2f,-0.6) {%s};' % ((0.6 + pos) / 2, t[1])
    if push:
        s += r'\draw[very thick,%s] (%.2f,0) -- (%.2f,0) node[pos=0,right] {%s};' % (AR, pos + 3.7, pos + 2.9, t[3])
    if pull:
        s += r'\draw[very thick,%s] (%.2f,0) -- (%.2f,0) node[right] {%s};' % (AR, pos + 2.9, pos + 3.7, t[4])
    return s + END


def two_boxes(L, a, b_, wa=1.8, wb=2.6, n1=6, n2=12):
    """兩個密封容器 X、Y，旁邊標示數據。"""
    t = {'zh': ('容器 X', '容器 Y'), 'en': ('container X', 'container Y')}[L]
    s = PIC
    s += r'\draw[thick] (0,0) rectangle (%.2f,1.8);' % wa + molecules(0, 0, wa, 1.8, n1, 11)
    x2 = wa + 2.6
    s += r'\draw[thick] (%.2f,0) rectangle (%.2f,1.8);' % (x2, x2 + wb) + molecules(x2, 0, x2 + wb, 1.8, n2, 12)
    s += r'\node[below] at (%.2f,0) {%s}; \node[below] at (%.2f,0) {%s};' % (wa / 2, t[0], x2 + wb / 2, t[1])
    s += r'\node[align=left,anchor=west,font=\footnotesize] at (%.2f,0.9) {%s};' % (wa + 0.15, a)
    s += r'\node[align=left,anchor=west,font=\footnotesize] at (%.2f,0.9) {%s};' % (x2 + wb + 0.15, b_)
    return s + END


def wall_hit(L, angle=0, lab_in='$u$', lab_out='$u$', theta=None):
    """一個分子撞擊右邊器壁後反彈。angle：與法線的夾角（度）。"""
    t = {'zh': ('器壁', '撞擊前', '撞擊後', '法線'), 'en': ('wall', 'before', 'after', 'normal')}[L]
    s = PIC
    s += r'\draw[thick] (3.0,-1.5) -- (3.0,1.5);'
    for i in range(12):
        y = -1.5 + i * 0.25
        s += r'\draw[line width=0.4pt] (3.0,%.2f) -- (3.25,%.2f);' % (y, y + 0.25)
    s += r'\node[above] at (3.12,1.5) {%s};' % t[0]
    if angle == 0:
        s += r'\fill (2.85,0.45) circle (0.1); \draw[thick,%s] (0.9,0.45) -- (2.65,0.45) node[midway,above] {%s};' % (AR, lab_in)
        s += r'\node[left] at (0.9,0.45) {%s};' % t[1]
        s += r'\fill (2.85,-0.45) circle (0.1); \draw[thick,%s] (2.65,-0.45) -- (0.9,-0.45) node[midway,below] {%s};' % (AR, lab_out)
        s += r'\node[left] at (0.9,-0.45) {%s};' % t[2]
    else:
        a = math.radians(angle)
        Lr = 2.2
        px, py = 2.9, 0.0
        ix, iy = px - Lr * math.cos(a), py + Lr * math.sin(a)
        ox, oy = px - Lr * math.cos(a), py - Lr * math.sin(a)
        s += r'\draw[dashed] (1.0,0) -- (3.0,0) node[pos=0,left] {%s};' % t[3]
        s += r'\fill (%.3f,%.3f) circle (0.1);' % (px, py)
        s += r'\draw[thick,%s] (%.3f,%.3f) -- (%.3f,%.3f) node[midway,above right] {%s};' % (AR, ix, iy, px - 0.15 * math.cos(a), py + 0.15 * math.sin(a), lab_in)
        s += r'\draw[thick,%s] (%.3f,%.3f) -- (%.3f,%.3f) node[midway,below right] {%s};' % (AR, px - 0.15 * math.cos(a), py - 0.15 * math.sin(a), ox, oy, lab_out)
        s += r'\node[left] at (%.3f,%.3f) {%s};' % (ix, iy, t[1])
        s += r'\node[left] at (%.3f,%.3f) {%s};' % (ox, oy, t[2])
        if theta:
            s += r'\draw (%.3f,0) arc[start angle=180,end angle=%.2f,radius=0.75];' % (px - 0.75, 180 - angle)
            s += r'\node[font=\footnotesize] at (%.3f,%.3f) {%s};' % (px - 1.0 * math.cos(a / 2), 1.0 * math.sin(a / 2), theta)
    return s + END


def gas_cyl(L, gas, th=True, lab_t=None):
    """鋼氣瓶（及旁邊的溫度計）。"""
    if not gas:
        gas = {'zh': '氣體', 'en': 'gas'}[L]
    s = PIC
    s += r'\draw[thick,fill=gray!15] (0,0) -- (0,2.6) arc[start angle=180,end angle=0,radius=0.6] -- (1.2,0) -- cycle;'
    s += r'\draw[thick,fill=gray!50] (0.45,3.2) rectangle (0.75,3.55); \draw[thick] (0.75,3.42) -- (1.05,3.42);'
    s += r'\node[align=center] at (0.6,1.4) {%s};' % gas
    if th:
        s += thermometer(2.0, 0.3, length=2.4, level=0.5)
        if lab_t:
            s += r'\node[right] at (2.15,1.6) {%s};' % lab_t
    return s + END


def two_cyl(L, a, b_, th=None):
    """兩個相同的氣瓶。"""
    s = PIC
    for x0, g in ((0, a), (2.4, b_)):
        s += r'\draw[thick,fill=gray!15] (%.2f,0) -- (%.2f,2.2) arc[start angle=180,end angle=0,radius=0.7] -- (%.2f,0) -- cycle;' % (x0, x0, x0 + 1.4)
        s += r'\draw[thick,fill=gray!50] (%.2f,2.9) rectangle (%.2f,3.2);' % (x0 + 0.56, x0 + 0.84)
        s += r'\node[align=center,font=\footnotesize] at (%.2f,1.1) {%s};' % (x0 + 0.7, g)
    if th:
        s += thermometer(4.8, 0.3, length=2.3, level=0.45)
        s += r'\node[right] at (4.95,1.5) {%s};' % th
    return s + END


def brownian(L, seed=5):
    t = {'zh': ('起點', '終點', '煙粒的路徑'), 'en': ('start', 'end', 'path of a smoke particle')}[L]
    base = [(-1.2, -0.6), (-0.7, -0.2), (-0.9, 0.35), (-0.4, 0.6), (-0.55, 1.05), (0.0, 0.8), (0.3, 1.2),
            (0.55, 0.55), (0.1, 0.25), (0.45, -0.15), (0.0, -0.55), (0.5, -0.9), (0.95, -0.45), (1.25, 0.05), (0.85, 0.3)]
    pts = base if seed == 5 else [(-x, y) for x, y in base]
    s = PIC + r'\draw[thick] (0,0) circle (1.9);'
    s += r'\draw[thick] ' + ' -- '.join('(%.3f,%.3f)' % p for p in pts) + ';'
    for p in pts:
        s += r'\fill (%.3f,%.3f) circle (0.04);' % p
    s += r'\fill (%.3f,%.3f) circle (0.09); \node[below,font=\footnotesize,inner sep=3pt] at (%.3f,%.3f) {%s};' % (pts[0][0], pts[0][1], pts[0][0], pts[0][1], t[0])
    s += r'\fill (%.3f,%.3f) circle (0.09); \node[below,font=\footnotesize,inner sep=3pt] at (%.3f,%.3f) {%s};' % (pts[-1][0], pts[-1][1], pts[-1][0], pts[-1][1], t[1])
    s += r'\node[below] at (0,-1.9) {%s};' % t[2]
    return s + END


def diff_tube(L, ring=None, Llab=None):
    t = {'zh': ('浸有濃氨水的棉花', '浸有濃氫氯酸的棉花', '白色環', '玻璃管'),
         'en': (r'cotton wool soaked in\\conc.\ ammonia solution', r'cotton wool soaked in\\conc.\ hydrochloric acid', 'white ring', 'glass tube')}[L]
    s = PIC
    s += r'\draw[thick] (0,0) -- (8,0) (0,0.5) -- (8,0.5);'
    s += r'\draw[thick,fill=gray!30] (-0.3,0) rectangle (0.35,0.5); \draw[thick,fill=gray!30] (7.65,0) rectangle (8.3,0.5);'
    s += r'\draw[thin] (0.0,0.5) -- (0.3,1.2) node[above,align=center,font=\footnotesize] {%s};' % t[0]
    s += r'\draw[thin] (8.0,0.5) -- (7.7,1.2) node[above,align=center,font=\footnotesize] {%s};' % t[1]
    s += r'\node[below,inner sep=3pt] at (2.2,0) {%s};' % t[3]
    if ring is not None:
        x = 0.35 + ring * (7.65 - 0.35)
        s += r'\fill[gray!55] (%.2f,0.02) rectangle (%.2f,0.48); \draw[thin] (%.2f,0.48) -- (%.2f,1.15) node[above,font=\footnotesize] {%s};' % (x - 0.1, x + 0.1, x, x, t[2])
    if Llab:
        s += dimh(0.35, 7.65, -0.75, Llab)
    return s + END


def pump(L, quick=True):
    t = {'zh': ('出氣口被堵住', '空氣', '活塞', '迅速推入'), 'en': ('outlet blocked', 'air', 'piston', 'pushed in quickly')}[L]
    s = PIC
    s += r'\draw[thick] (0,0) rectangle (5.0,1.0);'
    s += r'\draw[thick] (5.0,0.38) -- (5.5,0.38) (5.0,0.62) -- (5.5,0.62); \draw[thick,fill=black] (5.5,0.3) rectangle (5.65,0.7);'
    s += r'\node[right,inner sep=3pt] at (5.65,0.5) {%s};' % t[0]
    s += molecules(1.4, 0, 5.0, 1.0, 7, 31, alen=0.25, dmin=0.4)
    s += r'\fill[gray!60] (1.2,0.02) rectangle (1.4,0.98);'
    s += r'\draw[thick] (1.2,0.42) -- (-1.0,0.42) (1.2,0.58) -- (-1.0,0.58); \draw[thick] (-1.15,-0.1) rectangle (-1.0,1.1);'
    s += r'\draw[thin] (1.3,0.98) -- (1.0,1.5) node[above] {%s};' % t[2]
    s += r'\node[below,inner sep=4pt] at (3.2,0) {%s};' % t[1]
    if quick:
        s += r'\draw[very thick,%s] (-2.3,0.5) -- (-1.3,0.5); \node[left,font=\footnotesize] at (-2.3,0.5) {%s};' % (AR, t[3])
    return s + END


def bath_syringe(L, lab_t=None):
    """直立注射器（封口向下）浸在水浴中，活塞可自由上下移動；溫度計在水中。"""
    t = {'zh': ('活塞（可自由移動）', '空氣', '水', '加熱', '封口'), 'en': ('piston (free to move)', 'air', 'water', 'heat', 'sealed end')}[L]
    s = PIC
    s += r'\fill[gray!15] (0,0) rectangle (4.6,2.6);'
    s += r'\draw[thick] (0,3.2) -- (0,0) -- (4.6,0) -- (4.6,3.2); \draw (0,2.6) -- (4.6,2.6);'
    s += r'\fill[white] (1.0,0.5) rectangle (1.9,2.1);'
    s += r'\draw[thick] (1.0,0.5) -- (1.0,3.6) (1.9,0.5) -- (1.9,3.6) (1.0,0.5) -- (1.35,0.5) -- (1.35,0.3) (1.9,0.5) -- (1.55,0.5) -- (1.55,0.3);'
    s += r'\draw[thick,fill=black] (1.3,0.2) rectangle (1.6,0.3);'
    s += molecules(1.0, 0.5, 1.9, 2.1, 5, 41, alen=0.22, dmin=0.32, r=0.045)
    s += r'\fill[gray!60] (1.02,2.1) rectangle (1.88,2.3); \draw (1.02,2.1) rectangle (1.88,2.3);'
    s += r'\draw[thick] (1.38,2.3) rectangle (1.52,3.9); \draw[thick] (1.1,3.9) rectangle (1.8,4.02);'
    s += r'\draw[thin] (1.88,2.2) -- (2.5,3.7) node[above right,inner sep=1pt] {%s};' % t[0]
    s += r'\draw[thin] (1.0,1.3) -- (0.45,1.9) node[above,inner sep=1pt] {%s};' % t[1]
    s += thermometer(3.2, 0.4, length=3.1, level=0.35)
    if lab_t:
        s += r'\node[right,font=\footnotesize] at (3.32,2.2) {%s};' % lab_t
    s += r'\node at (3.95,0.35) {%s};' % t[2]
    s += r'\draw[%s,thick] (2.3,-0.85) -- (2.3,-0.12); \node[right] at (2.3,-0.6) {%s};' % (AR, t[3])
    return s + END


def balloon(L):
    t = {'zh': ('熱空氣', '開口', '燃燒器', '吊籃'), 'en': ('hot air', 'opening', 'burner', 'basket')}[L]
    s = PIC
    s += r'\draw[thick] (-0.45,0) .. controls (-1.9,1.2) and (-1.6,3.6) .. (0,3.6) .. controls (1.6,3.6) and (1.9,1.2) .. (0.45,0);'
    s += r'\draw (-0.45,0) -- (0.45,0);'
    s += r'\node at (0,2.2) {%s};' % t[0]
    s += r'\draw[thin] (0.45,0) -- (1.4,0.3) node[right] {%s};' % t[1]
    s += r'\draw (-0.45,0) -- (-0.35,-1.1) (0.45,0) -- (0.35,-1.1);'
    s += r'\draw[thick,fill=gray!40] (-0.15,-0.55) rectangle (0.15,-0.35); \draw[thin] (0.15,-0.45) -- (1.4,-0.5) node[right] {%s};' % t[2]
    s += r'\draw[thick,fill=gray!20] (-0.45,-1.1) rectangle (0.45,-1.6); \draw[thin] (0.45,-1.35) -- (1.4,-1.35) node[right] {%s};' % t[3]
    return s + END


def drawing(L):
    """學生畫的「氣體分子」草圖（有錯）。"""
    t = {'zh': ('學生的草圖', '密封箱'), 'en': ("student's sketch", 'sealed box')}[L]
    s = PIC + r'\draw[thick] (0,0) rectangle (4.0,2.6);'
    rnd = random.Random(7)
    pts = [(0.4, 0.4), (1.2, 0.4), (2.0, 0.4), (0.8, 1.0), (1.6, 1.0), (0.4, 1.6), (1.2, 1.6)]
    for x, y in pts:
        s += r'\draw[thick,fill=gray!30] (%.2f,%.2f) circle (0.22);' % (x, y)
        s += r'\draw[%s] (%.2f,%.2f) -- (%.2f,%.2f);' % (ARs, x + 0.24, y, x + 0.46, y)
    s += r'\node[below] at (2.0,0) {%s};' % t[0]
    s += r'\node[above] at (2.0,2.6) {%s};' % t[1]
    return s + END


def cube(L):
    t = {'zh': ('面 A', '分子', '質量 $m$'), 'en': ('face A', 'molecule', 'mass $m$')}[L]
    a, dx, dy = 2.6, 1.0, 0.7
    s = PIC
    s += r'\fill[gray!25] (%.2f,0) -- (%.2f,%.2f) -- (%.2f,%.2f) -- (%.2f,%.2f) -- cycle;' % (a, a + dx, dy, a + dx, a + dy, a, a)
    s += r'\draw[thick] (0,0) rectangle (%.2f,%.2f);' % (a, a)
    s += r'\draw[thick] (0,%.2f) -- (%.2f,%.2f) -- (%.2f,%.2f) -- (%.2f,%.2f) -- (%.2f,%.2f) (%.2f,%.2f) -- (%.2f,%.2f);' % (
        a, dx, a + dy, a + dx, a + dy, a + dx, dy, a, 0, a, a, a + dx, a + dy)
    s += r'\draw[dashed] (0,0) -- (%.2f,%.2f) -- (%.2f,%.2f) (%.2f,%.2f) -- (%.2f,%.2f);' % (dx, dy, dx, a + dy, dx, dy, a + dx, dy)
    s += r'\draw[thin] (%.2f,%.2f) -- (%.2f,%.2f) node[right] {%s};' % (a + dx / 2, a / 2 + dy / 2 + 0.3, a + dx + 0.5, a / 2 + dy / 2 + 0.6, t[0])
    s += r'\fill (1.55,1.5) circle (0.08); \draw[thick,%s] (1.55,1.5) -- (2.4,1.5) node[below,pos=0.6] {$u$};' % AR
    s += r'\node[above,font=\footnotesize] at (1.6,1.58) {%s};' % t[2]
    s += dimh(0, a, -0.3, '$L$')
    s += dimv(-0.3, 0, a, '$L$', 'left')
    return s + END


# ---------------- MC helper ----------------
CHECK = []
_rl = random.Random(606)
LETTERS = list('ABCD' * 13)[:50]
LETTERS = ['A'] * 13 + ['B'] * 13 + ['C'] * 12 + ['D'] * 12
_rl.shuffle(LETTERS)
_li = [0]


def _fill(s, mp):
    for k, v in mp.items():
        s = s.replace(k, v)
    return s


def mc(diff, zh, en, correct, wrong, why_zh, why_en, **kw):
    """why 文字中用 [C] 代表正確答案字母，[W1]、[W2]、[W3] 代表錯誤選項字母。"""
    letter = LETTERS[_li[0]]
    _li[0] += 1
    pos = 'ABCD'.index(letter)
    opts = list(wrong)
    opts.insert(pos, correct)
    assert len(opts) == 4
    order = [i for i in range(4) if i != pos]
    mp = {'[C]': letter}
    for j, i in enumerate(order):
        mp['[W%d]' % (j + 1)] = 'ABCD'[i]
    d = {'kind': 'MC', 'diff': diff, 'topic': T, 'zh': zh, 'en': en, 'answer': letter,
         'why_zh': _fill(why_zh, mp), 'why_en': _fill(why_en, mp)}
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


def crms(Tk, M):
    return math.sqrt(3 * R * Tk / M)


def ek(Tk):
    return 1.5 * R * Tk / NA


Q = []

# =====================================================================
# explain：MC（33）
# =====================================================================
T = 'explain'

# E1 易：理想氣體假設
Q.append(mc(1,
    r'下列哪一項是理想氣體分子運動模型的假設？',
    r'Which of the following is an assumption of the kinetic model of an ideal gas?',
    ('分子與器壁之間的碰撞是完全彈性的', 'Collisions between the molecules and the walls are perfectly elastic'),
    [('所有分子都以相同的速率運動', 'All molecules move with the same speed'),
     ('分子之間不斷互相吸引', 'The molecules attract one another all the time'),
     ('分子只沿三個互相垂直的方向運動', 'The molecules move only along three mutually perpendicular directions')],
    r'模型假設碰撞是完全彈性的（碰撞前後總動能不變）。[W1]：分子的速率各有不同，只是有一個方均根速率；[W2]：模型假設除碰撞期間外分子之間沒有作用力；[W3]：分子向所有方向作無規運動，「三個方向各佔三分之一」只是推導時的簡化。',
    r'The model assumes perfectly elastic collisions (total kinetic energy unchanged). [W1]: the molecules have a range of speeds; [W2]: the model assumes no forces between molecules except during collisions; [W3]: the molecules move randomly in all directions; "one third in each direction" is only a simplification in the derivation.'))

# E2 易：壓強的來源
Q.append(mc(1,
    r'一個脹滿了的氣球內有空氣。根據分子運動論，氣球內的空氣為何對氣球內壁施加壓強？',
    r'An inflated balloon contains air. According to the kinetic theory, why does the air exert a pressure on the inner surface of the balloon?',
    ('空氣分子撞擊內壁後反彈，動量改變，因此內壁受到分子施加的力', 'Air molecules rebound from the inner surface; their momentum changes, so the surface experiences a force from the molecules'),
    [('空氣分子的重量壓在氣球的底部', 'The weight of the air molecules presses on the bottom of the balloon'),
     ('空氣分子互相排斥，把氣球向外推', 'The air molecules repel one another and push the balloon outwards'),
     ('空氣分子互相碰撞時產生熱，令氣球膨脹', 'Heat produced when the air molecules collide with one another makes the balloon expand')],
    r'分子撞擊器壁時動量改變（$2mu$），器壁對分子施力，分子亦對器壁施力；大量分子不斷撞擊，便產生穩定的壓強。[W1]：氣體重量對壓強的影響極小，而且壓強作用於所有方向；[W2]：模型假設分子之間除碰撞外沒有作用力；[W3]：分子間的碰撞是彈性的，不會「產生熱」。',
    r'When a molecule hits the wall its momentum changes (by $2mu$), so the wall exerts a force on it and it exerts a force on the wall. Huge numbers of collisions give a steady pressure. [W1]: the weight of the gas has negligible effect, and pressure acts in all directions; [W2]: the model assumes no intermolecular forces except during collisions; [W3]: collisions are elastic and do not "produce heat".'))

# E3 易：慢慢推入封口注射器
Q.append(mc(1,
    r'如圖所示，一支封口注射器內困着一些空氣。把活塞慢慢推入，空氣的溫度保持不變。與推入前比較，空氣分子的平均速率，以及每秒撞擊注射器內壁單位面積的分子數目有何改變？',
    r'As shown, some air is trapped in a sealed syringe. The piston is pushed in slowly and the temperature of the air remains unchanged. Compared with before, how do the average speed of the air molecules and the number of molecules hitting unit area of the inner wall per second change?',
    ('平均速率不變；撞擊數目增加', 'Average speed unchanged; number of hits increases'),
    [('平均速率增加；撞擊數目增加', 'Average speed increases; number of hits increases'),
     ('平均速率不變；撞擊數目不變', 'Average speed unchanged; number of hits unchanged'),
     ('平均速率減少；撞擊數目增加', 'Average speed decreases; number of hits increases')],
    r'溫度不變，分子的平均動能及平均速率都不變。體積減少，單位體積的分子數目增加，所以每秒撞擊單位面積的分子數目增加，壓強增加。[W1]、[W3]：溫度不變，平均速率不會改變；[W2]：忽略了分子數密度增加。',
    r'The temperature is constant, so the average kinetic energy and average speed are unchanged. The volume decreases, so the number of molecules per unit volume increases and more molecules hit unit area per second; the pressure rises. [W1], [W3]: the average speed cannot change at constant temperature; [W2]: ignores the increase in number density.',
    **figs(syringe, push=True)))

# E4 易：剛性容器加熱
Q.append(mc(1,
    r'一個剛性密封容器內的氣體被加熱。下列哪些是氣體壓強增加的原因？\\(1) 分子的平均動能增加\\(2) 平均而言，分子每次撞擊器壁時的動量改變較大\\(3) 分子每秒撞擊器壁的次數增加',
    r'The gas in a rigid sealed container is heated. Which of the following are reasons why the pressure of the gas increases?\\(1) The average kinetic energy of the molecules increases.\\(2) On average, the change in momentum of a molecule in each collision with the wall is larger.\\(3) The molecules hit the walls more often per second.',
    st('123'), [st('12'), st('13'), st('3')],
    r'溫度上升，分子平均動能增加 (1)，分子平均速率增加：每次撞擊的動量改變（$2mu$）較大 (2)，而且分子在器壁之間來回所需的時間較短，每秒撞擊次數增加 (3)。三項同時令壓強增加。',
    r'As the temperature rises, the average KE increases (1) and the molecules move faster: each collision gives a larger momentum change ($2mu$) (2), and the molecules take less time to travel between walls, so they hit more often (3). All three lead to a higher pressure.'))

# E5 易：分子體積可以忽略
Q.append(mc(1,
    r'理想氣體分子運動模型假設「氣體分子本身的體積與容器的容積相比可以忽略」。下列哪一項最能支持這個假設？',
    r'The kinetic model of an ideal gas assumes that "the volume of the gas molecules themselves is negligible compared with the volume of the container". Which of the following best supports this assumption?',
    ('液體汽化成氣體時體積增大約一千倍，表示氣體分子之間的距離遠大於分子本身的大小', 'When a liquid vaporizes, its volume increases about a thousand times, so the spacing between gas molecules is much larger than the size of a molecule'),
    [('氣體分子的質量很小', 'The mass of a gas molecule is very small'),
     ('氣體分子運動得很快', 'Gas molecules move very fast'),
     ('氣體可以被壓縮，但壓縮後溫度上升', 'A gas can be compressed, but its temperature rises after compression')],
    r'液體中的分子差不多緊貼在一起；變成氣體後體積增大約 1000 倍，分子本身的體積只佔氣體體積很小的比例，所以可以忽略。[W1]、[W2]：質量和速率與分子所佔的體積無關；[W3]：壓縮時溫度上升與分子的體積無關。',
    r'In a liquid the molecules are almost touching. On vaporizing, the volume increases about 1000 times, so the molecules themselves occupy only a tiny fraction of the gas volume. [W1], [W2]: mass and speed say nothing about the space the molecules occupy; [W3]: the temperature rise on compression is unrelated to molecular volume.'))

# E6 易：彈性碰撞的意思
Q.append(mc(1,
    r'理想氣體分子運動模型假設分子之間及分子與器壁之間的碰撞是完全彈性的。這表示',
    r'The kinetic model of an ideal gas assumes that collisions between molecules, and between molecules and the walls, are perfectly elastic. This means that',
    ('碰撞前後分子的總動能不變。', 'the total kinetic energy of the molecules is the same before and after a collision.'),
    [('碰撞後分子黏在器壁上。', 'the molecules stick to the wall after a collision.'),
     ('碰撞前後每個分子的速度都不變。', 'the velocity of each molecule is unchanged by a collision.'),
     ('碰撞時分子不會改變運動方向。', 'the molecules do not change direction in a collision.')],
    r'完全彈性碰撞：總動能守恆，否則氣體的溫度和壓強會隨時間自動下降。[W1]：分子會反彈；[W2]、[W3]：碰撞時分子的速度（方向）會改變，只是總動能不變。',
    r'Perfectly elastic: total kinetic energy is conserved; otherwise the temperature and pressure of a gas would drop by themselves over time. [W1]: the molecules rebound; [W2], [W3]: the velocity (direction) of a molecule does change in a collision; only the total KE is unchanged.'))

# E7 易：絕對零度
Q.append(mc(1,
    r'根據理想氣體分子運動模型，當氣體的溫度降至絕對零度（0 K）時，',
    r'According to the kinetic model of an ideal gas, when the temperature of the gas falls to absolute zero (0 K),',
    ('分子的平均動能為零。', 'the average kinetic energy of the molecules is zero.'),
    [('分子的平均動能最大。', 'the average kinetic energy of the molecules is a maximum.'),
     ('分子的質量為零。', 'the mass of the molecules is zero.'),
     ('分子的平均動能等於 273 J。', 'the average kinetic energy of the molecules is 273 J.')],
    r'分子的平均動能與絕對溫度成正比（$E_K=\dfrac{3RT}{2N_A}$），$T=0$ K 時平均動能為零，壓強亦為零。[W1]：剛好相反；[W2]：質量與溫度無關；[W3]：混淆了 $-273$ °C 與能量。',
    r'The average KE is proportional to the absolute temperature ($E_K=\dfrac{3RT}{2N_A}$), so at $T=0$ K it is zero, and so is the pressure. [W1]: the opposite; [W2]: mass does not depend on temperature; [W3]: confuses $-273$ °C with an energy.'))

# E8 易：泵入更多氣體
Q.append(mc(1,
    r'在溫度不變下，把更多相同的氣體泵入一個剛性容器，容器內氣體的壓強增加。根據分子運動論，最主要的原因是',
    r'At constant temperature, more of the same gas is pumped into a rigid container and the pressure of the gas rises. According to the kinetic theory, the main reason is that',
    ('每秒撞擊器壁單位面積的分子數目增加。', 'more molecules hit unit area of the wall per second.'),
    [('每個分子撞擊器壁時更猛烈。', 'each molecule hits the wall harder.'),
     ('分子的平均速率增加。', 'the average speed of the molecules increases.'),
     ('分子之間的吸引力增加。', 'the attraction between the molecules increases.')],
    r'溫度不變，分子平均速率及每次撞擊的動量改變不變；分子數目增加，單位體積的分子數增加，每秒撞擊單位面積的次數增加。[W1]、[W2]：溫度不變，這兩項不變；[W3]：模型假設分子之間沒有作用力。',
    r'At constant temperature the average speed and the momentum change per collision are unchanged. More molecules means more molecules per unit volume, so more hits per unit area per second. [W1], [W2]: unchanged at constant temperature; [W3]: the model assumes no intermolecular forces.'))

# E9 易：氣體充滿容器
Q.append(mc(1,
    r'把少量氣體放入一個真空的密封容器，氣體很快便充滿整個容器。根據分子運動論，這是因為',
    r'A small amount of gas is let into an evacuated sealed container, and the gas quickly fills the whole container. According to the kinetic theory, this is because',
    ('分子不停地向各方向作無規運動，而且分子之間沒有吸引力。', 'the molecules move randomly in all directions all the time and there is no attraction between them.'),
    [('分子受器壁吸引而移向器壁。', 'the molecules are attracted towards the walls.'),
     ('分子互相排斥而散開。', 'the molecules repel one another and spread out.'),
     ('分子受熱膨脹，每個分子的體積增加。', 'the molecules expand when heated, so each molecule becomes bigger.')],
    r'氣體分子作快速的無規運動，除碰撞外不受其他力，因此會散開至整個容器。[W1]、[W2]：模型中分子與器壁或其他分子之間沒有作用力（碰撞除外）；[W3]：分子本身不會變大。',
    r'Gas molecules move rapidly and randomly and feel no forces except in collisions, so they spread throughout the container. [W1], [W2]: there are no forces on the molecules except during collisions; [W3]: molecules do not become bigger.'))

# E19 易：垂直撞擊的動量改變
Q.append(mc(1,
    r'如圖所示，一個質量為 $m$ 的氣體分子以速率 $u$ 垂直撞擊器壁，然後以相同速率反彈。分子的動量改變的大小及方向是甚麼？',
    r'As shown, a gas molecule of mass $m$ hits a wall perpendicularly with speed $u$ and rebounds with the same speed. What are the magnitude and direction of the change in momentum of the molecule?',
    (r'$2mu$，方向離開器壁', r'$2mu$, directed away from the wall'),
    [(r'$2mu$，方向指向器壁', r'$2mu$, directed towards the wall'),
     (r'$mu$，方向離開器壁', r'$mu$, directed away from the wall'),
     (r'零，因為速率不變', r'zero, because the speed is unchanged')],
    r'取離開器壁為正：$\Delta p=mu-(-mu)=2mu$，方向離開器壁（器壁對分子的力向外推）。[W1]：方向錯；[W2]：只計了一次 $mu$；[W3]：速率不變但速度方向改變，動量改變不為零。',
    r'Taking away from the wall as positive: $\Delta p=mu-(-mu)=2mu$, away from the wall (the wall pushes the molecule back). [W1]: wrong direction; [W2]: only one $mu$ counted; [W3]: the speed is unchanged but the velocity reverses, so the momentum does change.',
    **figs(wall_hit)))

# ---------- 中 ----------
# E10 中：各面壓強相同
Q.append(mc(2,
    r'一個密封箱內盛有氣體（忽略重力的影響）。氣體對箱內六個面施加的壓強都相同。根據分子運動論，這是因為',
    r'A sealed box contains a gas (ignore the effect of gravity). The gas exerts the same pressure on all six faces of the box. According to the kinetic theory, this is because',
    ('分子數目極多，而且向各方向運動的機會均等。', 'there are a huge number of molecules and they are equally likely to move in any direction.'),
    [('每個分子的速率都相同。', 'every molecule has the same speed.'),
     ('分子只會撞擊箱的頂部和底部。', 'the molecules hit only the top and bottom of the box.'),
     ('分子之間互相碰撞，令速率變得相同。', 'collisions between molecules make all their speeds equal.')],
    r'分子數目極多而且運動無規，平均而言撞擊每個面的情況相同，所以各面的壓強相同。[W1]、[W3]：分子的速率各不相同；[W2]：與事實不符。',
    r'With huge numbers of molecules moving randomly, on average each face is hit in the same way, so the pressure is the same on every face. [W1], [W3]: the molecules have a range of speeds; [W2]: not true.'))

# E11 中：定壓加熱（自由活塞）
Q.append(mc(2,
    r'一支注射器的出口已封住，活塞可無摩擦地自由移動。把注射器放入熱水中，注射器內的空氣慢慢受熱膨脹，空氣的壓強保持等於大氣壓強。下列哪些關於注射器內空氣的敘述是正確的？\\(1) 分子的平均動能增加。\\(2) 每秒撞擊注射器內壁單位面積的分子數目增加。\\(3) 單位體積的分子數目減少。',
    r'The outlet of a syringe is sealed and its piston can move freely without friction. The syringe is placed in hot water and the air inside is slowly heated and expands; its pressure stays equal to the atmospheric pressure. Which of the following statements about the air in the syringe are correct?\\(1) The average kinetic energy of the molecules increases.\\(2) The number of molecules hitting unit area of the inner wall per second increases.\\(3) The number of molecules per unit volume decreases.',
    st('13'), [st('12'), st('123'), st('3')],
    r'(1) 對：溫度上升。(3) 對：分子數目不變而體積增加。(2) 錯：每次撞擊的動量改變增加，但壓強不變，所以每秒撞擊單位面積的次數必須減少。',
    r'(1) Correct: the temperature rises. (3) Correct: same number of molecules in a larger volume. (2) Wrong: each collision gives a larger momentum change but the pressure is unchanged, so the number of hits per unit area per second must decrease.'))

# E12 中：等溫膨脹壓強下降
Q.append(mc(2,
    r'一些氣體被活塞困在氣缸內。把活塞慢慢拉出，令氣體的體積增加，而氣體的溫度保持不變。氣體的壓強下降，最主要的原因是',
    r'Some gas is trapped in a cylinder by a piston. The piston is pulled out slowly so that the volume of the gas increases while its temperature stays constant. The pressure of the gas falls mainly because',
    ('單位體積的分子數目減少，每秒撞擊器壁單位面積的分子數目減少。', 'the number of molecules per unit volume decreases, so fewer molecules hit unit area of the wall per second.'),
    [('分子的平均速率減少。', 'the average speed of the molecules decreases.'),
     ('每次撞擊時分子的動量改變減少。', 'the momentum change of a molecule in each collision decreases.'),
     ('氣缸內的分子數目減少。', 'the number of molecules in the cylinder decreases.')],
    r'溫度不變，平均速率及每次撞擊的動量改變都不變；分子分佈在較大的體積內，數密度減少，每秒撞擊單位面積的次數減少。[W1]、[W2]：溫度不變，這兩項不變；[W3]：沒有氣體漏出，分子數目不變。',
    r'At constant temperature the average speed and momentum change per collision are unchanged. The molecules spread over a larger volume, so the number density falls and fewer hit unit area per second. [W1], [W2]: unchanged at constant temperature; [W3]: no gas escapes.'))

# E13 中：He 與 O2 混合
Q.append(mc(2,
    r'一個密封容器內盛有氦氣和氧氣的混合物，溫度均勻。一個氧分子的質量是一個氦原子的 8 倍。下列哪些敘述是正確的？\\(1) 氦原子和氧分子的平均動能相同。\\(2) 每一個氦原子的速率都比每一個氧分子的速率大。\\(3) 平均而言，氧分子撞擊器壁時的動量改變比氦原子的大。',
    r'A sealed container holds a mixture of helium and oxygen at a uniform temperature. The mass of an oxygen molecule is 8 times that of a helium atom. Which of the following statements are correct?\\(1) Helium atoms and oxygen molecules have the same average kinetic energy.\\(2) Every helium atom moves faster than every oxygen molecule.\\(3) On average, an oxygen molecule has a larger change in momentum than a helium atom when it hits the wall.',
    st('13'), [st('1'), st('12'), st('123')],
    r'(1) 對：溫度相同，平均動能相同。(2) 錯：氦原子的方均根速率較大，但個別分子的速率有很大分佈，不是每一個都較快。(3) 對：$\frac{1}{2}mc^2$ 相同時動量 $mc=\sqrt{2m\cdot\frac{1}{2}mc^2}\propto\sqrt{m}$，氧分子的動量約為氦原子的 $\sqrt{8}$ 倍，撞擊時動量改變較大。',
    r'(1) Correct: same temperature, same average KE. (2) Wrong: helium has the larger r.m.s. speed, but individual speeds are widely spread. (3) Correct: for the same $\frac{1}{2}mc^2$, the momentum $mc=\sqrt{2m\cdot\frac{1}{2}mc^2}\propto\sqrt{m}$, so an oxygen molecule has about $\sqrt{8}$ times the momentum and a larger momentum change on hitting the wall.'))

# E14 中：迅速壓縮升溫
Q.append(mc(2,
    r'如圖所示，單車打氣筒的出氣口被堵住，把活塞迅速推入，打氣筒內空氣的溫度上升。根據分子運動論，下列哪一項最能解釋溫度上升？',
    r'As shown, the outlet of a bicycle pump is blocked and the piston is pushed in quickly. The temperature of the air in the pump rises. According to the kinetic theory, which of the following best explains the temperature rise?',
    ('分子與向內移動的活塞碰撞後，反彈的速率比碰撞前大，分子的平均動能增加', 'Molecules hitting the inward-moving piston rebound faster than before, so the average kinetic energy of the molecules increases'),
    [('分子之間的距離減少，互相摩擦而生熱', 'The molecules get closer and rub against one another, producing heat'),
     ('打氣筒內的分子數目增加', 'The number of molecules in the pump increases'),
     ('分子撞擊器壁更頻密，所以每個分子的質量增加', 'The molecules hit the walls more often, so the mass of each molecule increases')],
    r'活塞向內移動時，撞擊活塞的分子反彈得較快（活塞對分子作功），分子平均動能增加，溫度上升。[W1]：模型中分子之間沒有「摩擦」；[W2]：出氣口被堵住，分子數目不變；[W3]：分子質量不變。',
    r'When the piston moves in, molecules hitting it rebound faster (the piston does work on them), so the average KE and hence the temperature rise. [W1]: molecules do not "rub" in the model; [W2]: the outlet is blocked, so the number of molecules is unchanged; [W3]: the mass of a molecule does not change.',
    **figs(pump)))

# E15 中：迅速拉出活塞
Q.append(mc(2,
    r'一支封口注射器內困着一些空氣。把活塞迅速拉出，注射器內空氣的溫度下降。下列哪些敘述是正確的？\\(1) 注射器內空氣分子的數目減少。\\(2) 分子與向外移動的活塞碰撞後，反彈的速率比碰撞前小。\\(3) 分子的平均動能減少。',
    r'Some air is trapped in a sealed syringe. The piston is pulled out quickly and the temperature of the air in the syringe falls. Which of the following statements are correct?\\(1) The number of air molecules in the syringe decreases.\\(2) Molecules hitting the outward-moving piston rebound with a smaller speed than before.\\(3) The average kinetic energy of the molecules decreases.',
    st('23'), [st('2'), st('12'), st('123')],
    r'(1) 錯：注射器已封口，分子數目不變。(2) 對：活塞離開分子而去，分子反彈時速率較小。(3) 對：溫度下降表示分子平均動能減少。',
    r'(1) Wrong: the syringe is sealed, so the number of molecules is unchanged. (2) Correct: the piston is moving away, so molecules rebound more slowly. (3) Correct: a lower temperature means a lower average KE.'))

# E16 中：接近沸點時假設失效
Q.append(mc(2,
    r'把一種氣體在定壓下冷卻至接近其沸點，量得的體積比用理想氣體定律預測的小。理想氣體分子運動模型的哪一項假設在這情況下最不成立？',
    r'A gas is cooled at constant pressure to near its boiling point. Its measured volume is smaller than that predicted by the ideal gas law. Which assumption of the kinetic model of an ideal gas is least valid in this case?',
    ('除碰撞期間外，分子之間沒有作用力', 'There are no forces between molecules except during collisions'),
    [('分子作無規運動', 'The molecules move randomly'),
     ('碰撞所需的時間與兩次碰撞之間的時間相比可以忽略', 'The duration of a collision is negligible compared with the time between collisions'),
     ('分子與器壁之間的碰撞是完全彈性的', 'Collisions between molecules and walls are perfectly elastic')],
    r'溫度低時分子運動較慢、彼此較接近，分子之間的吸引力變得重要，分子被互相拉近，體積比預測的小（最終液化）。其餘三項與這現象無直接關係。',
    r'At low temperatures the molecules are slower and closer together, so the attraction between them becomes important; they are pulled closer, giving a smaller volume than predicted (and eventually liquefaction). The other three assumptions are not directly related to this.'))

# E17 中：泵入更多氣體 判斷
Q.append(mc(2,
    r'在溫度不變下，把空氣泵入一個容積固定的密封容器，令容器內的空氣分子數目加倍。下列哪些敘述是正確的？\\(1) 平均而言，每次撞擊器壁時對器壁的作用力加倍。\\(2) 每秒撞擊器壁單位面積的分子數目加倍。\\(3) 分子之間的平均距離減半。',
    r'At constant temperature, air is pumped into a sealed container of fixed volume so that the number of air molecules is doubled. Which of the following statements are correct?\\(1) On average, the force on the wall in each collision is doubled.\\(2) The number of molecules hitting unit area of the wall per second is doubled.\\(3) The average distance between molecules is halved.',
    st('2'), [st('12'), st('23'), st('123')],
    r'(1) 錯：溫度不變，每次撞擊的情況不變。(2) 對：數密度加倍。(3) 錯：每個分子所佔的體積減半，平均距離只變為 $\left(\frac{1}{2}\right)^{1/3}\approx0.79$ 倍，並非減半。',
    r'(1) Wrong: at constant temperature each collision is the same as before. (2) Correct: the number density doubles. (3) Wrong: the volume per molecule halves, so the average spacing becomes $\left(\frac{1}{2}\right)^{1/3}\approx0.79$ times, not half.'))

# E20 中：斜撞
Q.append(mc(2,
    r'如圖所示，一個質量為 $m$ 的氣體分子以速率 $u$ 撞擊器壁，入射方向與器壁的法線成 $\theta$ 角。分子以相同速率及相同角度反彈。分子的動量改變的大小是多少？',
    r'As shown, a gas molecule of mass $m$ hits a wall with speed $u$ at an angle $\theta$ to the normal of the wall. It rebounds with the same speed at the same angle. What is the magnitude of the change in momentum of the molecule?',
    r'$2mu\cos\theta$', [r'$2mu\sin\theta$', r'$2mu$', r'$0$'],
    r'只有垂直於器壁的分量 $u\cos\theta$ 反向，平行分量 $u\sin\theta$ 不變：$\Delta p=2mu\cos\theta$。[W1]：用錯分量；[W2]：當作垂直撞擊；[W3]：速率不變但速度方向改變，動量改變不為零。',
    r'Only the component perpendicular to the wall, $u\cos\theta$, is reversed; the parallel component $u\sin\theta$ is unchanged: $\Delta p=2mu\cos\theta$. [W1]: wrong component; [W2]: treated as a perpendicular collision; [W3]: the velocity changes direction, so the momentum change is not zero.',
    **figs(wall_hit, angle=40, theta=r'$\theta$')))

# E21 中：壓強穩定
Q.append(mc(2,
    r'每個氣體分子撞擊器壁只是一下短暫的衝擊，但我們量得的氣體壓強卻是穩定的。下列哪一項是最好的解釋？',
    r'Each gas molecule hits the wall only in a brief impact, yet the measured gas pressure is steady. Which of the following is the best explanation?',
    ('每秒撞擊器壁的分子數目極多，大量撞擊的平均效果是一個穩定的力', 'An enormous number of molecules hit the wall every second, and the average effect of so many impacts is a steady force'),
    [('每個分子撞擊器壁時對器壁施加一個恆力', 'Each molecule exerts a constant force on the wall when it hits it'),
     ('分子一直貼着器壁運動', 'The molecules keep moving along the wall'),
     ('分子之間的吸引力把器壁向外推', 'The attraction between molecules pushes the wall outwards')],
    r'單一撞擊的力短暫而不規則，但每秒有極大量的撞擊，平均起來便是穩定的力，即穩定的壓強。[W1]：單次撞擊的力並不恆定；[W2]：分子作無規運動；[W3]：模型中分子之間沒有吸引力。',
    r'A single impact is brief and irregular, but with an enormous number of impacts per second the average is a steady force, i.e. a steady pressure. [W1]: the force of one impact is not constant; [W2]: the molecules move randomly; [W3]: there is no intermolecular attraction in the model.'))

# E22 中：NH3 + HCl 白色環
Q.append(mc(2,
    r'如圖所示，把分別浸有濃氨水及濃氫氯酸的棉花同時放在一支玻璃管的兩端。氨氣與氯化氫氣體在管內相遇時形成白色環。白色環出現的位置較接近氫氯酸的一端。（一個氯化氫分子的質量比一個氨分子的大。）下列哪一項最能解釋這現象？',
    r'As shown, cotton wool soaked in concentrated ammonia solution and in concentrated hydrochloric acid are placed at the two ends of a glass tube at the same time. A white ring forms where ammonia gas and hydrogen chloride gas meet. The ring is nearer the hydrochloric acid end. (A hydrogen chloride molecule has a greater mass than an ammonia molecule.) Which of the following best explains this?',
    ('兩種分子的平均動能相同，氯化氫分子質量較大，方均根速率較小', 'Both kinds of molecules have the same average KE; hydrogen chloride molecules are heavier and so have a smaller r.m.s. speed'),
    [('氯化氫分子質量較大，所以平均動能較小', 'Hydrogen chloride molecules are heavier, so their average KE is smaller'),
     ('氨分子的平均動能較大', 'Ammonia molecules have a larger average KE'),
     ('氯化氫分子之間的吸引力較大，所以不會移動', 'The attraction between hydrogen chloride molecules is larger, so they do not move')],
    r'溫度相同，兩種分子的平均動能相同；$\frac{1}{2}mc^2$ 相同而 $m$ 較大，所以氯化氫的方均根速率較小，擴散得較慢，白色環較接近氫氯酸一端。[W1]、[W2]：同一溫度下平均動能相同；[W3]：氯化氫分子同樣作無規運動。',
    r'At the same temperature both have the same average KE; with $\frac{1}{2}mc^2$ the same and $m$ larger, hydrogen chloride has a smaller r.m.s. speed and diffuses more slowly, so the ring is nearer its end. [W1], [W2]: same temperature means same average KE; [W3]: hydrogen chloride molecules also move randomly.',
    **figs(diff_tube, ring=0.6)))

# E23 中：布朗運動
Q.append(mc(2,
    r'在煙霧盒內，透過顯微鏡看到細小的光點作無規的曲折運動，如圖所示。下列哪些敘述是正確的？\\(1) 光點的速率等於空氣分子的方均根速率。\\(2) 煙粒受空氣分子從各方向撞擊，而撞擊並不平衡。\\(3) 若煙粒較小，這種無規運動會較明顯。',
    r'In a smoke cell, tiny bright specks are seen through a microscope moving in random zigzag paths, as shown. Which of the following statements are correct?\\(1) The speed of a speck equals the r.m.s. speed of the air molecules.\\(2) The smoke particles are hit by air molecules from all directions and the impacts are unbalanced.\\(3) The random motion would be more noticeable if the smoke particles were smaller.',
    st('23'), [st('2'), st('12'), st('123')],
    r'(1) 錯：煙粒質量遠大於空氣分子，運動比空氣分子慢得多。(2) 對：任何時刻各方向的撞擊不平衡，淨力方向不斷改變。(3) 對：煙粒越小，不平衡的撞擊對它的影響越大。',
    r'(1) Wrong: a smoke particle is far more massive than an air molecule and moves much more slowly. (2) Correct: at any instant the impacts from different sides do not balance, and the net force keeps changing direction. (3) Correct: the smaller the particle, the greater the effect of unbalanced impacts.',
    **figs(brownian)))

# E24 中：定容 T 加倍
Q.append(mc(2,
    r'一個剛性密封容器內氣體的絕對溫度加倍。與加熱前比較，平均而言，分子每次撞擊器壁的動量改變，以及每個分子每秒撞擊器壁的次數各變為原來的多少倍？',
    r'The absolute temperature of a gas in a rigid sealed container is doubled. Compared with before, by what factor does the average change in momentum of a molecule in each collision with the wall change, and by what factor does the number of collisions of each molecule with the walls per second change?',
    (r'動量改變 $\times\sqrt{2}$；撞擊次數 $\times\sqrt{2}$', r'momentum change $\times\sqrt{2}$; number of collisions $\times\sqrt{2}$'),
    [(r'動量改變 $\times2$；撞擊次數 $\times2$', r'momentum change $\times2$; number of collisions $\times2$'),
     (r'動量改變 $\times2$；撞擊次數不變', r'momentum change $\times2$; number of collisions unchanged'),
     (r'動量改變不變；撞擊次數 $\times2$', r'momentum change unchanged; number of collisions $\times2$')],
    r'$T$ 加倍，平均動能加倍，方均根速率變為 $\sqrt{2}$ 倍。動量改變 $2mu\propto u$，撞擊次數 $\propto u$，兩者都變為 $\sqrt{2}$ 倍，所以壓強 $\propto\sqrt{2}\times\sqrt{2}=2$ 倍。[W1]：誤以為速率加倍（壓強會變 4 倍）；[W2]、[W3]：只考慮其中一個因素。',
    r'Doubling $T$ doubles the average KE, so the r.m.s. speed becomes $\sqrt{2}$ times. The momentum change $2mu\propto u$ and the collision rate $\propto u$, so each becomes $\sqrt{2}$ times, and the pressure becomes $\sqrt{2}\times\sqrt{2}=2$ times. [W1]: assumes the speed doubles (pressure would be 4 times); [W2], [W3]: only one factor considered.'))

# E25 中：300 K → 1200 K 撞擊次數
f = math.sqrt(1200 / 300)
Q.append(mc(2,
    r'一個鋼瓶內的氣體由 300 K 加熱至 1200 K，鋼瓶的容積不變。氣體分子每秒撞擊鋼瓶內壁的總次數變為原來的多少倍？',
    r'The gas in a steel cylinder is heated from 300 K to 1200 K; the volume of the cylinder is unchanged. By what factor does the total number of molecular collisions with the inner wall per second change?',
    sf(f, 2), [sf(4, 2), sf(16, 2), sf(math.sqrt(2), 3)],
    r'方均根速率 $\propto\sqrt{T}$：$\sqrt{\dfrac{1200}{300}}=2$。分子數目及體積不變，每秒撞擊次數 $\propto$ 速率，變為 2 倍。[W1]：這是壓強的倍數；[W2]：誤以為與 $T^2$ 成正比；[W3]：再開了一次方。',
    r'r.m.s. speed $\propto\sqrt{T}$: $\sqrt{\dfrac{1200}{300}}=2$. With the number of molecules and volume unchanged, the collision rate $\propto$ speed, so it doubles. [W1]: this is the factor for the pressure; [W2]: assumes proportional to $T^2$; [W3]: square-rooted twice.'))

# E26 中：等溫壓縮至 1/3
Q.append(mc(2,
    r'一支封口注射器內的空氣在溫度不變下被慢慢壓縮，體積由 45 cm$^3$ 減至 15 cm$^3$。每秒撞擊注射器內壁單位面積的分子數目變為原來的多少倍？',
    r'The air in a sealed syringe is compressed slowly at constant temperature from 45 cm$^3$ to 15 cm$^3$. By what factor does the number of molecules hitting unit area of the inner wall per second change?',
    '3', ['9', r'$\sqrt{3}$', r'$\dfrac{1}{3}$'],
    r'溫度不變，分子速率不變；數密度變為 $\dfrac{45}{15}=3$ 倍，所以每秒撞擊單位面積的分子數目變為 3 倍（壓強亦變為 3 倍）。[W1]：平方了；[W2]：誤以為速率改變；[W3]：比例倒轉。',
    r'At constant temperature the speeds are unchanged; the number density becomes $\dfrac{45}{15}=3$ times, so the hits per unit area per second become 3 times (as does the pressure). [W1]: squared; [W2]: assumes the speed changes; [W3]: ratio inverted.'))

# E29 中：碰撞時間可以忽略
Q.append(mc(2,
    r'理想氣體分子運動模型假設「碰撞所需的時間可以忽略」。這句話的意思是',
    r'The kinetic model of an ideal gas assumes that "the duration of collisions is negligible". This means that',
    ('分子與器壁或其他分子碰撞所需的時間，遠比分子在兩次碰撞之間運動的時間短。', 'the time a molecule spends colliding with the wall or another molecule is much shorter than the time it travels between collisions.'),
    [('分子在兩次碰撞之間運動的時間可以忽略。', 'the time a molecule travels between collisions is negligible.'),
     ('分子碰撞時速率不會改變。', 'the speed of a molecule does not change in a collision.'),
     ('分子之間從不碰撞。', 'the molecules never collide with one another.')],
    r'碰撞時間極短，分子差不多所有時間都在作勻速直線運動，可以用「來回時間 $\dfrac{2L}{u}$」計算撞擊次數。[W1]：剛好相反；[W2]：碰撞時速度會改變；[W3]：分子之間會碰撞。',
    r'Collisions are so brief that molecules spend almost all their time moving uniformly in straight lines, so the collision rate can be found from the round-trip time $\dfrac{2L}{u}$. [W1]: the opposite; [W2]: velocities do change in collisions; [W3]: molecules do collide with one another.'))

# E32 中：p 與平均動能的關係
Q.append(mc(2,
    r'一個容積固定的密封容器內盛有一定質量的理想氣體。若把氣體的壓強 $p$ 對分子的平均動能 $E_K$ 作圖，所得的線圖是',
    r'A fixed mass of ideal gas is in a sealed container of fixed volume. If the pressure $p$ of the gas is plotted against the average kinetic energy $E_K$ of the molecules, the graph is',
    ('一條通過原點的直線。', 'a straight line through the origin.'),
    [('一條不通過原點、在 $E_K$ 軸有負截距的直線。', 'a straight line not through the origin, with a negative intercept on the $E_K$-axis.'),
     (r'一條曲線，$p$ 與 $\sqrt{E_K}$ 成正比。', r'a curve, with $p$ proportional to $\sqrt{E_K}$.'),
     ('一條水平直線。', 'a horizontal straight line.')],
    r'$pV=\frac{1}{3}Nm\overline{c^2}=\frac{2}{3}N\left(\frac{1}{2}m\overline{c^2}\right)=\frac{2}{3}NE_K$，$N$、$V$ 固定，$p\propto E_K$，是通過原點的直線。[W1]：這是 $p$ 對攝氏溫度的線圖；[W2]：$p$ 與 $E_K$ 本身成正比；[W3]：$p$ 會隨 $E_K$ 改變。',
    r'$pV=\frac{1}{3}Nm\overline{c^2}=\frac{2}{3}N\left(\frac{1}{2}m\overline{c^2}\right)=\frac{2}{3}NE_K$; with $N$ and $V$ fixed, $p\propto E_K$: a straight line through the origin. [W1]: that is the graph of $p$ against Celsius temperature; [W2]: $p$ is proportional to $E_K$ itself; [W3]: $p$ does change with $E_K$.'))

# ---------- 難 ----------
# E18 難：兩容器比較
Q.append(mc(3,
    r'兩個密封容器 X 和 Y 盛着同一種理想氣體，數據如圖所示。下列哪些敘述是正確的？\\(1) Y 內氣體的壓強是 X 內的 2 倍。\\(2) Y 內分子的平均動能是 X 內的 2 倍。\\(3) 每秒撞擊器壁單位面積的分子數目，Y 是 X 的 2 倍。',
    r'Two sealed containers X and Y hold the same ideal gas, with the data shown. Which of the following statements are correct?\\(1) The pressure of the gas in Y is twice that in X.\\(2) The average KE of the molecules in Y is twice that in X.\\(3) The number of molecules hitting unit area of the wall per second in Y is twice that in X.',
    st('12'), [st('1'), st('13'), st('123')],
    r'(1) 對：$p\propto\dfrac{NT}{V}=\dfrac{2\times2}{2}=2$。(2) 對：$E_K\propto T$。(3) 錯：數密度 $\dfrac{N}{V}$ 相同，但速率是 $\sqrt{2}$ 倍，所以只是 $\sqrt{2}$ 倍（另外每次撞擊的動量改變亦是 $\sqrt{2}$ 倍，合共令壓強加倍）。',
    r'(1) Correct: $p\propto\dfrac{NT}{V}=\dfrac{2\times2}{2}=2$. (2) Correct: $E_K\propto T$. (3) Wrong: the number density $\dfrac{N}{V}$ is the same but the speed is $\sqrt{2}$ times, so the rate is only $\sqrt{2}$ times (the momentum change per hit is also $\sqrt{2}$ times, giving double the pressure).',
    **figs(two_boxes, r'體積 $V$\\$N$ 個分子\\溫度 $T$' if True else '', r'體積 $2V$\\$2N$ 個分子\\溫度 $2T$')))
Q[-1]['fig_en'] = two_boxes('en', r'volume $V$\\$N$ molecules\\temperature $T$', r'volume $2V$\\$2N$ molecules\\temperature $2T$')

# E27 難：定壓 300 → 400 K 撞擊率
r27 = (300 / 400) * math.sqrt(400 / 300)
Q.append(mc(3,
    r'一些氣體被一個可自由移動的活塞困在氣缸內，壓強保持不變。氣體由 300 K 加熱至 400 K。每秒撞擊氣缸內壁單位面積的分子數目變為原來的多少倍？',
    r'Some gas is trapped in a cylinder by a freely moving piston, so the pressure stays constant. The gas is heated from 300 K to 400 K. By what factor does the number of molecules hitting unit area of the inner wall per second change?',
    sf(r27, 3), [sf(math.sqrt(400 / 300), 3), '0.750', '1.00'],
    r'數密度 $\propto\dfrac{1}{V}\propto\dfrac{1}{T}$：變為 $\dfrac{300}{400}=0.75$ 倍；速率 $\propto\sqrt{T}$：變為 $\sqrt{\dfrac{400}{300}}=1.155$ 倍。撞擊率 $=0.75\times1.155=%s$ 倍。[W1]：只考慮速率；[W2]：只考慮數密度；[W3]：誤以為壓強不變則撞擊率不變。' % sf(r27, 3),
    r'Number density $\propto\dfrac{1}{V}\propto\dfrac{1}{T}$: becomes $\dfrac{300}{400}=0.75$ times; speed $\propto\sqrt{T}$: becomes $\sqrt{\dfrac{400}{300}}=1.155$ times. Rate $=0.75\times1.155=%s$ times. [W1]: speed only; [W2]: number density only; [W3]: assumes constant pressure means a constant rate.' % sf(r27, 3)))

# E28 難：房間加熱 窗打開
Q.append(mc(3,
    r'一個房間的窗打開了少許，房間內空氣的壓強一直等於室外的大氣壓強。用暖爐把房間內的空氣由 15 °C 加熱至 25 °C。下列哪些關於房間內空氣的敘述是正確的？\\(1) 房間內空氣分子的數目減少。\\(2) 分子的平均動能增加。\\(3) 房間內所有空氣分子的總動能增加。',
    r'The window of a room is slightly open, so the pressure of the air in the room always equals the atmospheric pressure outside. A heater warms the air in the room from 15 °C to 25 °C. Which of the following statements about the air in the room are correct?\\(1) The number of air molecules in the room decreases.\\(2) The average KE of the molecules increases.\\(3) The total KE of all the air molecules in the room increases.',
    st('12'), [st('2'), st('123'), st('23')],
    r'(1) 對：$p$、$V$ 不變，$N\propto\dfrac{1}{T}$，部分空氣從窗口流走。(2) 對：溫度上升。(3) 錯：總動能 $=N\times\dfrac{3}{2}\dfrac{RT}{N_A}=\dfrac{3}{2}pV$，$p$、$V$ 都不變，所以總動能不變。',
    r'(1) Correct: with $p$ and $V$ constant, $N\propto\dfrac{1}{T}$, so some air leaves through the window. (2) Correct: the temperature rises. (3) Wrong: total KE $=N\times\dfrac{3}{2}\dfrac{RT}{N_A}=\dfrac{3}{2}pV$, and $p$ and $V$ are unchanged, so the total KE is unchanged.'))

# E30 難：容器在火車上
Q.append(mc(3,
    r'一個密封容器內盛有氣體，放在火車上。火車由靜止加速，然後以 30 m s$^{-1}$ 勻速行駛。待容器內的氣體再次穩定後，與火車靜止時比較，氣體的溫度有何改變？（假設容器與外界之間沒有熱傳遞。）',
    r'A sealed container of gas is placed on a train. The train accelerates from rest and then moves at a steady 30 m s$^{-1}$. After the gas inside has settled again, how does the temperature of the gas compare with that when the train was at rest? (Assume no heat transfer between the container and the surroundings.)',
    ('不變，因為溫度只與分子相對於容器的無規運動有關', 'Unchanged, because temperature depends only on the random motion of the molecules relative to the container'),
    [('上升，因為每個分子的速率都增加了 30 m s$^{-1}$', 'It rises, because the speed of every molecule has increased by 30 m s$^{-1}$'),
     ('上升，因為整個容器的動能增加了', 'It rises, because the kinetic energy of the whole container has increased'),
     ('下降，因為分子都向後擠向容器的後壁', 'It falls, because the molecules all crowd towards the rear wall')],
    r'溫度量度的是分子相對於容器的無規運動的平均動能。整個容器一起勻速移動，只是加了一個共同的速度，並不改變無規運動，所以溫度不變。[W1]、[W2]：把整體運動誤當作無規運動；[W3]：勻速行駛時沒有這種效應。',
    r'Temperature measures the average KE of the random motion of the molecules relative to the container. Moving the whole container at a steady speed only adds a common velocity and does not change the random motion, so the temperature is unchanged. [W1], [W2]: bulk motion mistaken for random motion; [W3]: no such effect at steady speed.'))

# E31 難：相同質量 H2 與 O2
Q.append(mc(3,
    r'兩個相同的密封容器分別盛有質量相同的氫氣和氧氣，兩者的溫度相同。一個氧分子的質量是一個氫分子的 16 倍。氫氣的壓強與氧氣的壓強之比是多少？',
    r'Two identical sealed containers hold equal masses of hydrogen and oxygen respectively, at the same temperature. The mass of an oxygen molecule is 16 times that of a hydrogen molecule. What is the ratio of the pressure of the hydrogen to that of the oxygen?',
    '16 : 1', ['1 : 16', '4 : 1', '1 : 1'],
    r'質量相同，氫分子數目是氧分子的 16 倍。溫度相同，每個分子對壓強的平均貢獻相同（氫分子撞擊較頻密但每次動量改變較小，兩個因素抵消），所以 $p\propto N$，比為 16 : 1。[W1]：比例倒轉；[W2]：誤用方均根速率之比 $\sqrt{16}$；[W3]：誤以為質量相同則壓強相同。',
    r'Equal masses mean 16 times as many hydrogen molecules. At the same temperature each molecule contributes equally on average (hydrogen hits more often but with a smaller momentum change; the factors cancel), so $p\propto N$: 16 : 1. [W1]: inverted; [W2]: uses the r.m.s. speed ratio $\sqrt{16}$; [W3]: assumes equal masses give equal pressures.'))

# E33 難：評估三名學生的說法
Q.append(mc(3,
    r'一個剛性密封容器內氣體的絕對溫度變為原來的 4 倍。三名學生解釋壓強的改變：\\甲：分子的速率變為 4 倍，所以壓強變為 16 倍。\\乙：方均根速率變為 2 倍；每次撞擊的動量改變及每秒撞擊次數都變為 2 倍，所以壓強變為 4 倍。\\丙：方均根速率變為 2 倍，所以壓強變為 2 倍。\\誰的說法正確？',
    r'The absolute temperature of a gas in a rigid sealed container becomes 4 times the original. Three students explain the change in pressure:\\Student P: The speed of the molecules becomes 4 times, so the pressure becomes 16 times.\\Student Q: The r.m.s. speed doubles; the momentum change per collision and the number of collisions per second both double, so the pressure becomes 4 times.\\Student R: The r.m.s. speed doubles, so the pressure doubles.\\Whose explanation is correct?',
    ('只有乙', 'Q only'), [('只有甲', 'P only'), ('只有丙', 'R only'), ('乙和丙', 'Q and R')],
    r'$E_K\propto T$，所以 $\overline{c^2}$ 變 4 倍、方均根速率變 2 倍。動量改變 $\propto u$，撞擊次數 $\propto u$，壓強 $\propto u^2$，變 4 倍，與壓強定律 $p\propto T$ 一致。甲誤把速率當作與 $T$ 成正比；丙只考慮了一個因素。',
    r'$E_K\propto T$, so $\overline{c^2}$ becomes 4 times and the r.m.s. speed doubles. Momentum change $\propto u$ and collision rate $\propto u$, so $p\propto u^2$ becomes 4 times, agreeing with the pressure law $p\propto T$. P wrongly takes speed $\propto T$; R considers only one factor.'))

# =====================================================================
# kinetic：MC（17）
# =====================================================================
T = 'kinetic'

# K1 易：47 °C 平均動能
e1 = ek(320)
Q.append(mc(1,
    r'在炎熱的日子，汽車輪胎內空氣的溫度約為 47 °C。把空氣當作理想氣體，輪胎內空氣分子的平均動能是多少？' + GIVEN_ZH,
    r'On a hot day, the air inside a car tyre is at about 47 °C. Treating the air as an ideal gas, what is the average kinetic energy of the air molecules in the tyre? ' + GIVEN_EN,
    r'$%s$ J' % sci(e1), [r'$%s$ J' % sci(ek(47)), r'$%s$ J' % sci(e1 * 4 / 9), r'$%s$ J' % sci(1.5 * R * 320, 3)],
    r'$E_K=\dfrac{3RT}{2N_A}=\dfrac{3(8.31)(320)}{2(6.02\times10^{23})}=%s$ J。[W1]：用了 47 而不是 320 K；[W2]：把 $\frac{3}{2}$ 寫成 $\frac{2}{3}$；[W3]：漏除 $N_A$，得出的是每摩爾的動能。' % sci(e1),
    r'$E_K=\dfrac{3RT}{2N_A}=\dfrac{3(8.31)(320)}{2(6.02\times10^{23})}=%s$ J. [W1]: used 47 instead of 320 K; [W2]: $\frac{3}{2}$ written as $\frac{2}{3}$; [W3]: forgot to divide by $N_A$ (energy per mole).' % sci(e1)))
assert abs(ek(47) - e1 * 47 / 320) < 1e-30

# K2 易：四個分子的方均根速率（表）
v = [200, 400, 400, 600]
ms2 = sum(x * x for x in v) / 4
rms2 = math.sqrt(ms2)
Q.append(mc(1,
    r'某一刻，四個氣體分子的速率如下表所示。它們的方均根速率是多少？',
    r'At a certain instant, the speeds of four gas molecules are as shown in the table. What is their r.m.s. speed?',
    sf(rms2) + r' m s$^{-1}$', [sf(400) + r' m s$^{-1}$', sf(math.sqrt(sum(x * x for x in v))) + r' m s$^{-1}$', sf(math.sqrt(sum(x * x for x in v)) / 4) + r' m s$^{-1}$'],
    r'$c_{\text{rms}}=\sqrt{\dfrac{200^2+400^2+400^2+600^2}{4}}=\sqrt{%s}=%s$ m s$^{-1}$。[W1]：平均速率；[W2]：漏除 4；[W3]：開方後才除以 4。' % (sci(ms2), sf(rms2)),
    r'$c_{\text{rms}}=\sqrt{\dfrac{200^2+400^2+400^2+600^2}{4}}=\sqrt{%s}=%s$ m s$^{-1}$. [W1]: mean speed; [W2]: forgot to divide by 4; [W3]: divided by 4 after taking the square root.' % (sci(ms2), sf(rms2)),
    **figs(tab2, [(('分子', 'molecule'), ['1', '2', '3', '4']), (('速率 / m s$^{-1}$', 'speed / m s$^{-1}$'), [str(x) for x in v])])))

# K3 易：平均動能 ×3
Q.append(mc(1,
    r'一定質量的理想氣體被加熱，令分子的平均動能變為原來的 3 倍。分子的方均根速率變為原來的多少倍？',
    r'A fixed mass of ideal gas is heated so that the average kinetic energy of its molecules becomes 3 times the original. By what factor does the r.m.s. speed of the molecules change?',
    sf(math.sqrt(3)), ['3', '9', '1.50'],
    r'$E_K=\frac{1}{2}m\overline{c^2}$，$c_{\text{rms}}\propto\sqrt{E_K}$：變為 $\sqrt{3}=%s$ 倍。[W1]：忘了開方；[W2]：平方了；[W3]：把 3 除以 2。' % sf(math.sqrt(3)),
    r'$E_K=\frac{1}{2}m\overline{c^2}$, so $c_{\text{rms}}\propto\sqrt{E_K}$: $\sqrt{3}=%s$ times. [W1]: no square root; [W2]: squared; [W3]: divided 3 by 2.' % sf(math.sqrt(3))))

# K4 易：p = ⅓ρc²
rho, c = 1.25, 493
p4 = rho * c * c / 3
Q.append(mc(1,
    r'在 0 °C 時，氮氣的密度為 1.25 kg m$^{-3}$，氮分子的方均根速率為 493 m s$^{-1}$。利用 $p=\frac{1}{3}\rho\overline{c^2}$，求氮氣的壓強。',
    r'At 0 °C, nitrogen has a density of 1.25 kg m$^{-3}$ and its molecules have an r.m.s. speed of 493 m s$^{-1}$. Using $p=\frac{1}{3}\rho\overline{c^2}$, find the pressure of the nitrogen.',
    r'$%s$ Pa' % sci(p4), [r'$%s$ Pa' % sci(3 * p4), r'%s Pa' % sf(rho * c / 3), r'$%s$ Pa' % sci(rho * c * c / 2)],
    r'$p=\frac{1}{3}(1.25)(493)^2=%s$ Pa。[W1]：漏了 $\frac{1}{3}$；[W2]：速率沒有平方；[W3]：用了 $\frac{1}{2}$ 而不是 $\frac{1}{3}$。' % sci(p4),
    r'$p=\frac{1}{3}(1.25)(493)^2=%s$ Pa. [W1]: omitted $\frac{1}{3}$; [W2]: speed not squared; [W3]: used $\frac{1}{2}$ instead of $\frac{1}{3}$.' % sci(p4)))

# K5 易：He 與 Ne
r5 = math.sqrt(20 / 4)
Q.append(mc(1,
    r'一個霓虹燈管內盛有氖氣，另一個氣球內盛有氦氣，兩者的溫度相同。一個氖原子的質量是一個氦原子的 5 倍。氦原子的方均根速率與氖原子的方均根速率之比是多少？',
    r'A neon tube contains neon and a balloon contains helium, both at the same temperature. The mass of a neon atom is 5 times that of a helium atom. What is the ratio of the r.m.s. speed of the helium atoms to that of the neon atoms?',
    sf(r5), ['5.00', sf(1 / r5), '1.00'],
    r'溫度相同，平均動能相同：$\frac{1}{2}m\overline{c^2}$ 相同，$c_{\text{rms}}\propto\dfrac{1}{\sqrt{m}}$。比 $=\sqrt{5}=%s$。[W1]：沒有開方；[W2]：比例倒轉；[W3]：誤以為溫度相同則速率相同。' % sf(r5),
    r'Same temperature, same average KE: $\frac{1}{2}m\overline{c^2}$ equal, so $c_{\text{rms}}\propto\dfrac{1}{\sqrt{m}}$. Ratio $=\sqrt{5}=%s$. [W1]: no square root; [W2]: inverted; [W3]: assumes same temperature means same speed.' % sf(r5)))

# K6 中：由 p、V、N、m 求 c_rms
N6, m6, V6, p6 = 2.5e22, 5.31e-26, 1.2e-3, 8.6e4
c6 = math.sqrt(3 * p6 * V6 / (N6 * m6))
Q.append(mc(2,
    r'一個容積為 1.2 L 的密封容器內有 $2.5\times10^{22}$ 個氧分子，每個氧分子的質量為 $5.31\times10^{-26}$ kg。氣體的壓強為 $8.6\times10^4$ Pa。氧分子的方均根速率是多少？',
    r'A sealed container of volume 1.2 L holds $2.5\times10^{22}$ oxygen molecules, each of mass $5.31\times10^{-26}$ kg. The pressure of the gas is $8.6\times10^4$ Pa. What is the r.m.s. speed of the oxygen molecules?',
    sf(c6) + r' m s$^{-1}$', [sf(c6 / math.sqrt(1000)) + r' m s$^{-1}$', sf(c6 / math.sqrt(3)) + r' m s$^{-1}$', r'$%s$ m s$^{-1}$' % sci(c6 ** 2)],
    r'$\overline{c^2}=\dfrac{3pV}{Nm}=\dfrac{3(8.6\times10^4)(1.2\times10^{-3})}{(2.5\times10^{22})(5.31\times10^{-26})}$，$c_{\text{rms}}=%s$ m s$^{-1}$。[W1]：把 1.2 L 誤換算為 $1.2\times10^{-6}$ m$^3$；[W2]：漏了 3；[W3]：忘了開方。' % sf(c6),
    r'$\overline{c^2}=\dfrac{3pV}{Nm}=\dfrac{3(8.6\times10^4)(1.2\times10^{-3})}{(2.5\times10^{22})(5.31\times10^{-26})}$, $c_{\text{rms}}=%s$ m s$^{-1}$. [W1]: 1.2 L wrongly converted to $1.2\times10^{-6}$ m$^3$; [W2]: factor 3 omitted; [W3]: no square root.' % sf(c6)))

# K7 中：總動能 = 3/2 pV
p7, V7 = 1.5e5, 2.0e-3
E7 = 1.5 * p7 * V7
Q.append(mc(2,
    r'一個容積為 2.0 L 的氣瓶內盛有壓強為 $1.5\times10^5$ Pa 的理想氣體。瓶內所有氣體分子的總動能是多少？',
    r'A gas bottle of volume 2.0 L contains an ideal gas at a pressure of $1.5\times10^5$ Pa. What is the total kinetic energy of all the gas molecules in the bottle?',
    sf(E7) + ' J', [sf(p7 * V7) + ' J', sf(3 * p7 * V7) + ' J', r'$%s$ J' % sci(1.5 * p7 * 2.0)],
    r'$pV=\frac{1}{3}Nm\overline{c^2}=\frac{2}{3}N\left(\frac{1}{2}m\overline{c^2}\right)$，所以總動能 $=\frac{3}{2}pV=\frac{3}{2}(1.5\times10^5)(2.0\times10^{-3})=%s$ J。[W1]：只計 $pV$；[W2]：用了 $3pV$；[W3]：體積沒有由 L 換算成 m$^3$。' % sf(E7),
    r'$pV=\frac{1}{3}Nm\overline{c^2}=\frac{2}{3}N\left(\frac{1}{2}m\overline{c^2}\right)$, so total KE $=\frac{3}{2}pV=\frac{3}{2}(1.5\times10^5)(2.0\times10^{-3})=%s$ J. [W1]: $pV$ only; [W2]: used $3pV$; [W3]: volume not converted from L to m$^3$.' % sf(E7)))

# K8 中：CO2 何溫度與 0 °C 的 N2 方均根速率相同
T8 = 273 * 44 / 28
Q.append(mc(2,
    r'在甚麼溫度時，二氧化碳分子的方均根速率會等於 0 °C 時氮分子的方均根速率？（一摩爾二氧化碳的質量 = 44 g；一摩爾氮的質量 = 28 g）',
    r'At what temperature would the r.m.s. speed of carbon dioxide molecules equal that of nitrogen molecules at 0 °C? (Mass of one mole of carbon dioxide = 44 g; mass of one mole of nitrogen = 28 g)',
    '%s °C' % sf(T8 - 273), ['%s °C' % sf(T8), '%s °C' % sf(273 * 28 / 44 - 273, 2), '%s °C' % sf(273 * math.sqrt(44 / 28) - 273, 2)],
    r'$c_{\text{rms}}=\sqrt{\dfrac{3RT}{M}}$ 相等 $\Rightarrow\dfrac{T}{M}$ 相等：$T=273\times\dfrac{44}{28}=%s$ K $=%s$ °C。[W1]：忘了把 K 換回 °C；[W2]：比例倒轉；[W3]：多開了一次方。' % (sf(T8), sf(T8 - 273)),
    r'Equal $c_{\text{rms}}=\sqrt{\dfrac{3RT}{M}}$ means equal $\dfrac{T}{M}$: $T=273\times\dfrac{44}{28}=%s$ K $=%s$ °C. [W1]: not converted back to °C; [W2]: ratio inverted; [W3]: an extra square root.' % (sf(T8), sf(T8 - 273))))

# K9 中：27 → 627 °C
Q.append(mc(2,
    r'一個密封鋼容器內的氣體由 27 °C 加熱至 627 °C。分子的方均根速率變為原來的多少倍？',
    r'The gas in a sealed steel container is heated from 27 °C to 627 °C. By what factor does the r.m.s. speed of the molecules change?',
    sf(math.sqrt(900 / 300)), ['3.00', sf(math.sqrt(627 / 27)), sf(627 / 27)],
    r'$c_{\text{rms}}\propto\sqrt{T}$，$T$ 由 300 K 升至 900 K：$\sqrt{3}=%s$。[W1]：忘了開方；[W2]：用了攝氏溫度；[W3]：用攝氏溫度又沒有開方。' % sf(math.sqrt(3)),
    r'$c_{\text{rms}}\propto\sqrt{T}$, with $T$ from 300 K to 900 K: $\sqrt{3}=%s$. [W1]: no square root; [W2]: Celsius temperatures used; [W3]: Celsius and no square root.' % sf(math.sqrt(3))))

# K10 中：方均根速率的性質
Q.append(mc(2,
    r'下列哪些關於一群氣體分子的方均根速率 $c_{\text{rms}}$ 的敘述是正確的？\\(1) $c_{\text{rms}}$ 不會小於這群分子的平均速率。\\(2) 若每個分子的速率都加倍，$c_{\text{rms}}$ 亦加倍。\\(3) $c_{\text{rms}}$ 可以大於這群分子中最大的速率。',
    r'Which of the following statements about the r.m.s. speed $c_{\text{rms}}$ of a group of gas molecules are correct?\\(1) $c_{\text{rms}}$ is never smaller than the mean speed of the group.\\(2) If the speed of every molecule is doubled, $c_{\text{rms}}$ is also doubled.\\(3) $c_{\text{rms}}$ can be greater than the largest speed in the group.',
    st('12'), [st('1'), st('2'), st('123')],
    r'(1) 對：速率平方的平均總不小於平均速率的平方（例如 1、3 的平均是 2，方均根是 $\sqrt{5}$）。(2) 對：每個速率加倍，$\overline{c^2}$ 變 4 倍，$c_{\text{rms}}$ 加倍。(3) 錯：每個 $c^2$ 都不大於最大值的平方，平均亦然。',
    r'(1) Correct: the mean of the squares is never less than the square of the mean (e.g. for 1 and 3, mean 2, r.m.s. $\sqrt{5}$). (2) Correct: doubling each speed makes $\overline{c^2}$ 4 times, so $c_{\text{rms}}$ doubles. (3) Wrong: every $c^2$ is at most the largest value squared, so their mean is too.'))

# K11 中：平均動能的式子
Q.append(mc(2,
    r'把 $pV=\frac{1}{3}Nm\overline{c^2}$ 與 $pV=nRT$ 結合（$n$ 為摩爾數，$N=nN_A$），可得一個分子的平均動能 $\frac{1}{2}m\overline{c^2}$ 等於',
    r'Combining $pV=\frac{1}{3}Nm\overline{c^2}$ with $pV=nRT$ (where $n$ is the number of moles and $N=nN_A$), the average kinetic energy $\frac{1}{2}m\overline{c^2}$ of a molecule equals',
    r'$\dfrac{3RT}{2N_A}$', [r'$\dfrac{3RT}{2}$', r'$\dfrac{2RT}{3N_A}$', r'$\dfrac{3nRT}{2}$'],
    r'$\frac{1}{3}Nm\overline{c^2}=nRT\Rightarrow m\overline{c^2}=\dfrac{3nRT}{N}=\dfrac{3RT}{N_A}$，所以 $\frac{1}{2}m\overline{c^2}=\dfrac{3RT}{2N_A}$。[W1]：這是每摩爾的動能；[W2]：分數倒轉；[W3]：這是整團氣體的總動能。',
    r'$\frac{1}{3}Nm\overline{c^2}=nRT\Rightarrow m\overline{c^2}=\dfrac{3nRT}{N}=\dfrac{3RT}{N_A}$, so $\frac{1}{2}m\overline{c^2}=\dfrac{3RT}{2N_A}$. [W1]: KE per mole; [W2]: fraction inverted; [W3]: total KE of the whole sample.'))

# K13 中：727 °C 氫分子 c_rms
c13 = crms(1000, 0.002)
Q.append(mc(2,
    r'在一顆行星的大氣高處，溫度為 727 °C。那裏氫分子的方均根速率是多少？（一摩爾氫的質量 = 2.0 g，$R=8.31$ J mol$^{-1}$ K$^{-1}$）',
    r'High in the atmosphere of a planet the temperature is 727 °C. What is the r.m.s. speed of hydrogen molecules there? (Mass of one mole of hydrogen = 2.0 g, $R=8.31$ J mol$^{-1}$ K$^{-1}$)',
    sf(c13) + r' m s$^{-1}$', [sf(crms(1000, 2.0)) + r' m s$^{-1}$', sf(math.sqrt(R * 1000 / 0.002)) + r' m s$^{-1}$', sf(crms(727, 0.002)) + r' m s$^{-1}$'],
    r'$c_{\text{rms}}=\sqrt{\dfrac{3RT}{M}}=\sqrt{\dfrac{3(8.31)(1000)}{2.0\times10^{-3}}}=%s$ m s$^{-1}$。[W1]：摩爾質量用了 g；[W2]：漏了 3；[W3]：用了攝氏溫度 727。' % sf(c13),
    r'$c_{\text{rms}}=\sqrt{\dfrac{3RT}{M}}=\sqrt{\dfrac{3(8.31)(1000)}{2.0\times10^{-3}}}=%s$ m s$^{-1}$. [W1]: molar mass in g; [W2]: factor 3 omitted; [W3]: Celsius 727 used.' % sf(c13)))

# K17 中：He 方均根速率加倍的溫度
Q.append(mc(2,
    r'氦原子在 27 °C 時的方均根速率為 $c$。要把氦氣加熱至甚麼溫度，氦原子的方均根速率才會變為 $2c$？',
    r'Helium atoms have an r.m.s. speed $c$ at 27 °C. To what temperature must the helium be heated for the r.m.s. speed to become $2c$?',
    '927 °C', ['327 °C', '108 °C', '1200 °C'],
    r'$c_{\text{rms}}\propto\sqrt{T}$，速率加倍需 $T$ 變為 4 倍：$4\times300=1200$ K $=927$ °C。[W1]：只把 $T$ 加倍；[W2]：把攝氏溫度乘 4；[W3]：忘了換回 °C。',
    r'$c_{\text{rms}}\propto\sqrt{T}$, so doubling the speed needs 4 times $T$: $4\times300=1200$ K $=927$ °C. [W1]: $T$ only doubled; [W2]: Celsius value multiplied by 4; [W3]: not converted back to °C.'))

# K12 難：等摩爾 He 與 Ar 的總動能
Q.append(mc(3,
    r'一個密封容器內盛有摩爾數相同的氦氣和氬氣的混合物。一個氬原子的質量是一個氦原子的 10 倍。氦原子的總動能佔容器內所有氣體分子總動能的比例是多少？',
    r'A sealed container holds a mixture of helium and argon with equal numbers of moles. The mass of an argon atom is 10 times that of a helium atom. What fraction of the total kinetic energy of all the gas molecules in the container belongs to the helium atoms?',
    r'$\dfrac{1}{2}$', [r'$\dfrac{1}{11}$', r'$\dfrac{10}{11}$', r'$\dfrac{\sqrt{10}}{1+\sqrt{10}}$'],
    r'溫度相同，每個原子的平均動能相同（與質量無關）；兩種原子數目相同，所以各佔總動能的一半。[W1]：按質量分配；[W2]：按質量倒數分配；[W3]：按方均根速率分配。',
    r'At the same temperature each atom has the same average KE (independent of mass). There are equal numbers of each, so each gas has half of the total KE. [W1]: shared by mass; [W2]: shared by inverse mass; [W3]: shared by r.m.s. speed.'))

# K14 難：兩容器平均動能
Q.append(mc(3,
    r'容器 X 內有 $N$ 個理想氣體分子，每個分子的質量為 $m$，氣體的壓強為 $p$，體積為 $V$，分子的平均動能為 $E$。容器 Y 內有 $4N$ 個另一種理想氣體的分子，每個分子的質量為 $\frac{m}{2}$，氣體的壓強為 $2p$，體積為 $3V$。Y 內分子的平均動能是多少？',
    r'Container X holds $N$ molecules of an ideal gas, each of mass $m$; the pressure is $p$, the volume is $V$ and the average kinetic energy of the molecules is $E$. Container Y holds $4N$ molecules of another ideal gas, each of mass $\frac{m}{2}$; the pressure is $2p$ and the volume is $3V$. What is the average kinetic energy of the molecules in Y?',
    r'$1.5E$', [r'$3.0E$', r'$1.22E$', r'$0.75E$'],
    r'$pV=\frac{2}{3}N\left(\frac{1}{2}m\overline{c^2}\right)$，所以平均動能 $=\dfrac{3pV}{2N}\propto\dfrac{pV}{N}$，與分子質量無關：$\dfrac{2\times3}{4}=1.5$，即 $1.5E$。[W1]：誤除以 $\frac{m}{2}$ 的比；[W2]：多開了一次方（那是方均根速率的比例思路）；[W3]：誤乘以質量比。',
    r'$pV=\frac{2}{3}N\left(\frac{1}{2}m\overline{c^2}\right)$, so average KE $=\dfrac{3pV}{2N}\propto\dfrac{pV}{N}$, independent of molecular mass: $\dfrac{2\times3}{4}=1.5$, i.e. $1.5E$. [W1]: wrongly divided by the mass ratio; [W2]: an extra square root; [W3]: wrongly multiplied by the mass ratio.'))

# K15 難：p–V 圖 X → Y 的 c_rms
pX, VX, pY, VY = 1.2, 1.0, 0.8, 3.0
r15 = math.sqrt(pY * VY / (pX * VX))


def g15(L):
    lx = {'zh': '$V$ / L', 'en': '$V$ / L'}[L]
    ly = r'$p$ / $10^5$ Pa'
    return graph((0, 4.0, 0.5), (0, 1.4, 0.2), lx, ly,
                 lambda X, Y: r'\draw[thick,%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (AR, X(VX), Y(pX), X(VY), Y(pY))
                 + dot(X, Y, VX, pX, 'X', 'above right') + dot(X, Y, VY, pY, 'Y', 'above right'),
                 s=0.6, xt=2, yt=1, yfmt='%.1f')


Q.append(mc(3,
    r'一定質量的理想氣體由狀態 X 改變至狀態 Y，如 $p$–$V$ 線圖所示。在狀態 X 時，分子的方均根速率為 $v$。在狀態 Y 時，分子的方均根速率是多少？',
    r'A fixed mass of ideal gas changes from state X to state Y as shown in the $p$–$V$ graph. In state X the r.m.s. speed of the molecules is $v$. What is the r.m.s. speed in state Y?',
    r'$%s\,v$' % sf(r15), [r'$%s\,v$' % sf(r15 ** 2), r'$%s\,v$' % sf(math.sqrt(pY / pX)), r'$%s\,v$' % sf(VY / VX)],
    r'$\overline{c^2}=\dfrac{3pV}{Nm}\propto pV$：$\dfrac{(0.8)(3.0)}{(1.2)(1.0)}=2$，所以 $c_{\text{rms}}$ 變為 $\sqrt{2}=%s$ 倍。[W1]：忘了開方；[W2]：只考慮壓強；[W3]：只考慮體積，而且沒有開方。' % sf(r15),
    r'$\overline{c^2}=\dfrac{3pV}{Nm}\propto pV$: $\dfrac{(0.8)(3.0)}{(1.2)(1.0)}=2$, so $c_{\text{rms}}$ becomes $\sqrt{2}=%s$ times. [W1]: no square root; [W2]: pressure only; [W3]: volume only, with no square root.' % sf(r15),
    fig=g15('zh')))

# K16 難：漏氣
Q.append(mc(3,
    r'一個剛性氣瓶內的氣體慢慢漏走一半，瓶內氣體的溫度保持不變。與漏氣前比較，下列哪些關於瓶內餘下氣體的敘述是正確的？\\(1) 氣體的壓強減半。\\(2) 分子的方均根速率減半。\\(3) 瓶內所有分子的總動能減半。',
    r'Half of the gas in a rigid gas bottle leaks out slowly while the temperature of the gas inside stays constant. Compared with before the leak, which of the following statements about the gas remaining in the bottle are correct?\\(1) The pressure of the gas is halved.\\(2) The r.m.s. speed of the molecules is halved.\\(3) The total kinetic energy of all the molecules in the bottle is halved.',
    st('13'), [st('1'), st('12'), st('123')],
    r'(1) 對：$p=\dfrac{Nm\overline{c^2}}{3V}$，$N$ 減半而 $\overline{c^2}$ 不變。(2) 錯：溫度不變，方均根速率不變。(3) 對：總動能 $=\frac{3}{2}pV$，$p$ 減半。',
    r'(1) Correct: $p=\dfrac{Nm\overline{c^2}}{3V}$ with $N$ halved and $\overline{c^2}$ unchanged. (2) Wrong: at constant temperature the r.m.s. speed is unchanged. (3) Correct: total KE $=\frac{3}{2}pV$ and $p$ is halved.'))

# =====================================================================
# explain：SQ（20）
# =====================================================================
T = 'explain'

# ESQ1 易：封口注射器慢慢推入
Q.append(sq(1,
    r'一支注射器的出口已封住，內有一些空氣，如圖所示。一名學生把活塞慢慢推入，令空氣的體積減少。',
    r'The outlet of a syringe is sealed and some air is trapped inside, as shown. A student pushes the piston in slowly so that the volume of the air decreases.',
    [P(1, 2, r'為何要慢慢推入活塞？', r'Why should the piston be pushed in slowly?',
       r'讓空氣有足夠時間與外界交換熱，令溫度保持不變。 \quad 1', r'To give the air enough time to exchange heat with the surroundings so that its temperature stays constant. \quad 1', '1'),
     P(2, 3, r'以分子運動論解釋為何空氣的壓強增加。', r'Use the kinetic theory to explain why the pressure of the air increases.',
       r'溫度不變，分子的平均速率不變，每次撞擊器壁的動量改變不變。 \quad 1\\體積減少，單位體積的分子數目增加，每秒撞擊器壁單位面積的分子數目增加，所以壓強增加。 \quad 1',
       r'The temperature is constant, so the average speed and the momentum change per collision are unchanged. \quad 1\\The volume decreases, so there are more molecules per unit volume and more molecules hit unit area of the wall per second; hence the pressure rises. \quad 1', '1+1'),
     P(1, 1, r'空氣分子的平均動能有何改變？', r'How does the average kinetic energy of the air molecules change?',
       r'不變（溫度不變）。 \quad 1', r'Unchanged (the temperature is constant). \quad 1', '1')],
    **figs(syringe, push=True)))

# ESQ2 易：基本假設及分子體積
Q.append(sq(1,
    r'在 100 °C 及大氣壓強下，1.0 cm$^3$ 的水沸騰後變成約 1700 cm$^3$ 的水蒸氣。',
    r'At 100 °C and atmospheric pressure, 1.0 cm$^3$ of water boils to form about 1700 cm$^3$ of steam.',
    [P(2, 3, r'寫出理想氣體分子運動模型中，關於分子運動的兩個假設。', r'State two assumptions of the kinetic model of an ideal gas about the motion of the molecules.',
       r'任何兩項，每項 1 分：分子不停地作無規運動；分子之間及分子與器壁之間的碰撞是完全彈性的；碰撞所需的時間可以忽略；除碰撞期間外分子之間沒有作用力。 \quad 1+1',
       r'Any two, 1 mark each: molecules move randomly all the time; collisions between molecules and with the walls are perfectly elastic; the duration of collisions is negligible; there are no forces between molecules except during collisions. \quad 1+1', '1+1'),
     P(2, 3, r'利用以上數據，解釋為何可以假設氣體分子本身的體積與氣體所佔的體積相比可以忽略。', r'Using the data above, explain why it can be assumed that the volume of the gas molecules themselves is negligible compared with the volume occupied by the gas.',
       r'在水中分子差不多緊貼在一起，分子本身的體積約為 1.0 cm$^3$。 \quad 1\\水蒸氣的體積約為 1700 cm$^3$，分子本身只佔約 $\dfrac{1}{1700}$，所以可以忽略。 \quad 1',
       r'In water the molecules are almost touching, so the molecules themselves occupy about 1.0 cm$^3$. \quad 1\\The steam occupies about 1700 cm$^3$, so the molecules take up only about $\dfrac{1}{1700}$ of it, which is negligible. \quad 1', '1+1')]))

# ESQ3 易：氣瓶在陽光下
p3, t3a, t3b = 2.0e6, 20, 45
p3b = p3 * (t3b + 273) / (t3a + 273)
Q.append(sq(1,
    r'一個鋼氣瓶內的氣體壓強為 $2.0\times10^6$ Pa，溫度為 20 °C。氣瓶被放在陽光下，瓶內氣體的溫度升至 45 °C，如圖所示。氣瓶的容積不變。',
    r'The gas in a steel cylinder is at a pressure of $2.0\times10^6$ Pa and a temperature of 20 °C. The cylinder is left in the sun and the temperature of the gas rises to 45 °C, as shown. The volume of the cylinder does not change.',
    [P(3, 4, r'以分子運動論解釋為何瓶內氣體的壓強增加。', r'Use the kinetic theory to explain why the pressure of the gas increases.',
       r'溫度上升，分子的平均動能增加，分子運動得較快。 \quad 1\\分子每秒撞擊瓶壁的次數增加。 \quad 1\\每次撞擊時分子的動量改變較大（撞擊較猛烈），所以壓強增加。 \quad 1',
       r'The temperature rises, so the average KE of the molecules increases and they move faster. \quad 1\\The molecules hit the wall more often per second. \quad 1\\Each collision produces a larger momentum change (harder impacts), so the pressure increases. \quad 1', '1+1+1'),
     P(2, 3, r'求 45 °C 時瓶內氣體的壓強。', r'Find the pressure of the gas at 45 °C.',
       r'$p_2=p_1\times\dfrac{T_2}{T_1}=(2.0\times10^6)\times\dfrac{318}{293}$ \quad 1M\\$=%s$ Pa \quad 1A' % sci(p3b),
       r'$p_2=p_1\times\dfrac{T_2}{T_1}=(2.0\times10^6)\times\dfrac{318}{293}$ \quad 1M\\$=%s$ Pa \quad 1A' % sci(p3b), '1M+1A')],
    **figs(gas_cyl, '', lab_t='45 °C')))

# ESQ4 易：布朗運動
Q.append(sq(1,
    r'一名學生把一些煙困在煙霧盒內，用顯微鏡觀察，看到許多細小的光點。下圖顯示其中一個光點在一段時間內的路徑。',
    r'A student traps some smoke in a smoke cell and observes it through a microscope. Many tiny bright specks are seen. The figure shows the path of one speck over a period of time.',
    [P(1, 1, r'光點是甚麼？', r'What are the bright specks?',
       r'煙粒（反射光線）。 \quad 1', r'Smoke particles (reflecting light). \quad 1', '1'),
     P(2, 3, r'解釋為何光點作無規的曲折運動。', r'Explain why the specks move in random zigzag paths.',
       r'空氣分子作快速的無規運動，從各方向撞擊煙粒。 \quad 1\\任何時刻各方向的撞擊並不平衡，煙粒所受的淨力方向不斷改變，所以作無規運動。 \quad 1',
       r'Air molecules move rapidly and randomly, hitting the smoke particles from all directions. \quad 1\\At any instant the impacts are unbalanced, so the net force on a particle keeps changing direction, giving random motion. \quad 1', '1+1'),
     P(1, 2, r'若煙霧盒內空氣的溫度較高，光點的運動會有何不同？', r'How would the motion of the specks differ if the air in the smoke cell were at a higher temperature?',
       r'運動較劇烈（較快），因為空氣分子運動得較快，撞擊較猛烈。 \quad 1', r'More vigorous (faster), because the air molecules move faster and hit harder. \quad 1', '1')],
    **figs(brownian, seed=9)))

# ESQ5 易：垂直撞擊的動量改變
m5, u5 = 5.3e-26, 480
Q.append(sq(1,
    r'一個質量為 $5.3\times10^{-26}$ kg 的氧分子以 480 m s$^{-1}$ 的速率垂直撞擊器壁，然後以相同速率反彈，如圖所示。',
    r'An oxygen molecule of mass $5.3\times10^{-26}$ kg hits a wall perpendicularly at 480 m s$^{-1}$ and rebounds with the same speed, as shown.',
    [P(2, 3, r'求分子的動量改變的大小，並說明其方向。', r'Find the magnitude of the change in momentum of the molecule and state its direction.',
       r'$\Delta p=2mu=2(5.3\times10^{-26})(480)$ \quad 1M\\$=%s$ kg m s$^{-1}$，方向離開器壁 \quad 1A' % sci(2 * m5 * u5),
       r'$\Delta p=2mu=2(5.3\times10^{-26})(480)$ \quad 1M\\$=%s$ kg m s$^{-1}$, directed away from the wall \quad 1A' % sci(2 * m5 * u5), '1M+1A'),
     P(1, 2, r'每個分子對器壁的撞擊只是短暫的衝擊。為何容器內的氣體對器壁施加穩定的壓強？', r'Each molecule hits the wall only briefly. Why does the gas in a container exert a steady pressure on the wall?',
       r'每秒撞擊器壁的分子數目極多，平均效果是一個穩定的力。 \quad 1', r'An enormous number of molecules hit the wall every second, so on average the force is steady. \quad 1', '1'),
     P(1, 1, r'若分子撞擊器壁的速率加倍，動量改變變為原來的多少倍？', r'If the speed of the molecule hitting the wall were doubled, by what factor would the momentum change?',
       r'2 倍 \quad 1', r'2 times \quad 1', '1')],
    **figs(wall_hit, lab_in='480 m s$^{-1}$', lab_out='480 m s$^{-1}$')))

# ESQ6 易：輪胎打氣、行車後變熱
Q.append(sq(1,
    r'一名學生用打氣筒把空氣泵入單車輪胎。輪胎脹滿後，它的容積可當作不變。',
    r'A student uses a pump to put air into a bicycle tyre. Once the tyre is fully inflated, its volume can be taken as constant.',
    [P(2, 3, r'輪胎脹滿後再泵入空氣（溫度不變），胎內空氣的壓強增加。以分子運動論解釋。', r'After the tyre is fully inflated, more air is pumped in (at constant temperature) and the pressure of the air in the tyre increases. Explain this using the kinetic theory.',
       r'胎內分子數目增加，單位體積的分子數目增加。 \quad 1\\分子平均速率不變，但每秒撞擊胎壁單位面積的分子數目增加，所以壓強增加。 \quad 1',
       r'The number of molecules in the tyre, and hence per unit volume, increases. \quad 1\\The average speed is unchanged, but more molecules hit unit area of the tyre wall per second, so the pressure increases. \quad 1', '1+1'),
     P(2, 3, r'長途行車後輪胎變熱。解釋為何胎內空氣的壓強增加。', r'After a long ride the tyre becomes warm. Explain why the pressure of the air in the tyre increases.',
       r'溫度上升，分子平均速率增加，每秒撞擊胎壁的次數增加。 \quad 1\\每次撞擊的動量改變亦較大，所以壓強增加。 \quad 1',
       r'The temperature rises, so the molecules move faster and hit the wall more often per second. \quad 1\\Each collision also gives a larger momentum change, so the pressure increases. \quad 1', '1+1')]))

# ---------- 中 ----------
# ESQ7 中：水浴中的直立注射器（定壓）
V7a, t7a, t7b = 30.0, 20, 60
V7b = V7a * (t7b + 273) / (t7a + 273)
Q.append(sq(2,
    r'一支注射器的出口已封住，直立放在水浴中，如圖所示。活塞可無摩擦地自由上下移動，所以注射器內空氣的壓強保持不變。最初空氣的體積為 30.0 cm$^3$，水的溫度為 20 °C。把水慢慢加熱至 60 °C。',
    r'A syringe with its outlet sealed is placed upright in a water bath, as shown. The piston can move up and down freely without friction, so the pressure of the air in the syringe stays constant. Initially the air has a volume of 30.0 cm$^3$ and the water is at 20 °C. The water is slowly heated to 60 °C.',
    [P(3, 4, r'以分子運動論解釋為何空氣的體積增加。', r'Use the kinetic theory to explain why the volume of the air increases.',
       r'溫度上升，分子平均速率增加，撞擊活塞更頻密及更猛烈。 \quad 1\\空氣壓強會大於活塞上方的壓強，活塞被推上。 \quad 1\\體積增加令每秒撞擊單位面積的次數減少，直至壓強回復原值，活塞停在較高位置。 \quad 1',
       r'The temperature rises, so the molecules move faster and hit the piston more often and harder. \quad 1\\The air pressure would exceed the pressure above the piston, so the piston is pushed up. \quad 1\\The larger volume reduces the hits per unit area per second until the pressure returns to its original value, and the piston stops higher up. \quad 1', '1+1+1'),
     P(2, 3, r'與 20 °C 時比較，在 60 °C 時每秒撞擊注射器內壁單位面積的分子數目有何改變？解釋你的答案。', r'Compared with 20 °C, how does the number of molecules hitting unit area of the inner wall per second change at 60 °C? Explain your answer.',
       r'減少。 \quad 1\\每次撞擊的動量改變較大，但壓強不變，所以每秒撞擊單位面積的次數必須較少。 \quad 1',
       r'It decreases. \quad 1\\Each collision gives a larger momentum change, but the pressure is unchanged, so there must be fewer hits per unit area per second. \quad 1', '1+1'),
     P(2, 3, r'求 60 °C 時空氣的體積。', r'Find the volume of the air at 60 °C.',
       r'$V_2=30.0\times\dfrac{333}{293}$ \quad 1M\\$=%s$ cm$^3$ \quad 1A' % sf(V7b),
       r'$V_2=30.0\times\dfrac{333}{293}$ \quad 1M\\$=%s$ cm$^3$ \quad 1A' % sf(V7b), '1M+1A')],
    **figs(bath_syringe)))

# ESQ8 中：真實氣體偏差（表）
Q.append(sq(2,
    r'一名學生在 300 K 下量度某種氣體在不同壓強時的 $\dfrac{pV}{nRT}$ 值，結果如下表所示。理想氣體的 $\dfrac{pV}{nRT}$ 必定等於 1。',
    r'A student measures the value of $\dfrac{pV}{nRT}$ for a gas at different pressures at 300 K. The results are shown in the table. For an ideal gas, $\dfrac{pV}{nRT}$ is always 1.',
    [P(1, 1, r'在表中哪一個壓強下，這種氣體最接近理想氣體？', r'At which pressure in the table does the gas behave most like an ideal gas?',
       r'$1.0\times10^5$ Pa \quad 1', r'$1.0\times10^5$ Pa \quad 1', '1'),
     P(2, 3, r'在 $4.0\times10^7$ Pa 時，$\dfrac{pV}{nRT}$ 與 1 相差最大。指出理想氣體分子運動模型中一項在極高壓強下不成立的假設，並解釋原因。', r'At $4.0\times10^7$ Pa, $\dfrac{pV}{nRT}$ differs most from 1. State one assumption of the kinetic model of an ideal gas that is not valid at very high pressure, and explain why.',
       r'任何一項：分子本身的體積與容器的容積相比可以忽略；或除碰撞期間外分子之間沒有作用力。 \quad 1\\在極高壓強下分子非常擠迫、互相十分接近，分子本身的體積（或分子之間的作用力）不能再忽略。 \quad 1',
       r'Either: the volume of the molecules themselves is negligible compared with the volume of the container; or there are no forces between molecules except during collisions. \quad 1\\At very high pressure the molecules are packed very closely together, so their own volume (or the forces between them) can no longer be neglected. \quad 1', '1+1'),
     P(1, 2, r'在甚麼溫度和壓強的條件下，真實氣體最接近理想氣體？', r'Under what conditions of temperature and pressure does a real gas behave most like an ideal gas?',
       r'高溫及低壓。 \quad 1', r'High temperature and low pressure. \quad 1', '1')],
    **figs(tab2, [(('壓強 / Pa', 'pressure / Pa'), [r'$1.0\times10^5$', r'$1.0\times10^7$', r'$4.0\times10^7$']),
                  (r'$\dfrac{pV}{nRT}$', ['1.00', '0.98', '1.21'])], hw=2.6, cw=1.9, rh=1.0)))

# ESQ9 中：He 與 N2 兩氣瓶
Q.append(sq(2,
    r'兩個相同的氣瓶分別盛有氦氣和氮氣，兩者的壓強相同，並存放在同一個貯物室內，溫度相同，如圖所示。一個氮分子的質量是一個氦原子的 7 倍。',
    r'Two identical gas cylinders contain helium and nitrogen respectively, at the same pressure. They are kept in the same store room at the same temperature, as shown. The mass of a nitrogen molecule is 7 times that of a helium atom.',
    [P(2, 2, r'比較兩個氣瓶內氣體分子的數目。解釋你的答案。', r'Compare the numbers of gas molecules in the two cylinders. Explain your answer.',
       r'相同。 \quad 1\\$N=\dfrac{pVN_A}{RT}$，$p$、$V$、$T$ 都相同。 \quad 1', r'The same. \quad 1\\$N=\dfrac{pVN_A}{RT}$ and $p$, $V$, $T$ are all the same. \quad 1', '1+1'),
     P(1, 1, r'比較兩種分子的平均動能。', r'Compare the average kinetic energies of the two kinds of molecules.',
       r'相同（溫度相同）。 \quad 1', r'The same (same temperature). \quad 1', '1'),
     P(3, 4, r'氮分子的方均根速率比氦原子的小。解釋為何兩種氣體仍然產生相同的壓強。', r'Nitrogen molecules have a smaller r.m.s. speed than helium atoms. Explain why the two gases still produce the same pressure.',
       r'氮分子運動較慢，每秒撞擊瓶壁的次數較少。 \quad 1\\但氮分子質量較大，平均動能相同時動量較大（$mc\propto\sqrt{m}$），每次撞擊的動量改變較大。 \quad 1\\兩個因素互相抵消，分子數目又相同，所以壓強相同。 \quad 1',
       r'Nitrogen molecules move more slowly, so they hit the wall less often per second. \quad 1\\But they are heavier, and for the same average KE they have more momentum ($mc\propto\sqrt{m}$), so each collision gives a larger momentum change. \quad 1\\The two factors cancel, and the numbers of molecules are equal, so the pressures are equal. \quad 1', '1+1+1')],
    fig_zh=two_cyl('zh', '氦氣', '氮氣', th='20 °C'), fig_en=two_cyl('en', 'helium', 'nitrogen', th='20 °C')))

# ESQ10 中：打氣筒迅速推入
Q.append(sq(2,
    r'一名學生把單車打氣筒的出氣口堵住，然後把活塞迅速推入，如圖所示。打氣筒內空氣的溫度上升。',
    r'A student blocks the outlet of a bicycle pump and pushes the piston in quickly, as shown. The temperature of the air in the pump rises.',
    [P(2, 3, r'以分子運動論解釋為何空氣的溫度上升。', r'Use the kinetic theory to explain why the temperature of the air rises.',
       r'活塞向內移動，與活塞碰撞的分子反彈時速率比碰撞前大。 \quad 1\\分子的平均動能增加，所以溫度上升。 \quad 1',
       r'The piston moves inwards, so molecules hitting it rebound faster than before. \quad 1\\The average KE of the molecules increases, so the temperature rises. \quad 1', '1+1'),
     P(2, 3, r'學生把活塞固定在推入後的位置。過了一段時間，空氣的溫度回復至室溫。解釋為何這段時間內空氣的壓強下降。', r'The student holds the piston fixed in its pushed-in position. After some time the air cools back to room temperature. Explain why the pressure of the air falls during this time.',
       r'溫度下降，分子平均速率減少。 \quad 1\\體積不變，分子撞擊器壁較不頻密，每次撞擊的動量改變亦較小，所以壓強下降。 \quad 1',
       r'The temperature falls, so the average speed of the molecules decreases. \quad 1\\At constant volume the molecules hit the wall less often and with smaller momentum changes, so the pressure falls. \quad 1', '1+1')],
    **figs(pump)))

# ESQ11 中：NH3 + HCl 擴散管
Q.append(sq(2,
    r'把分別浸有濃氨水及濃氫氯酸的棉花同時放在一支長 1.0 m 的玻璃管兩端，如圖所示。氨氣與氯化氫氣體相遇時形成白色環。約 5 分鐘後才看見白色環。在室溫下，兩種分子的方均根速率都約為數百 m s$^{-1}$。（一個氯化氫分子的質量約為一個氨分子的 2.1 倍。）',
    r'Cotton wool soaked in concentrated ammonia solution and in concentrated hydrochloric acid are placed at the two ends of a glass tube 1.0 m long at the same time, as shown. A white ring forms where ammonia and hydrogen chloride gases meet. The ring appears only after about 5 minutes. At room temperature both kinds of molecules have r.m.s. speeds of several hundred m s$^{-1}$. (A hydrogen chloride molecule has about 2.1 times the mass of an ammonia molecule.)',
    [P(2, 3, r'解釋為何雖然分子運動得很快，白色環仍需數分鐘才出現。', r'Explain why the white ring takes several minutes to appear even though the molecules move very fast.',
       r'管內有空氣，氣體分子不斷與空氣分子碰撞，運動方向不斷改變。 \quad 1\\分子的路徑曲折，沿管方向的淨位移增加得很慢。 \quad 1',
       r'The tube contains air, so the gas molecules keep colliding with air molecules and changing direction. \quad 1\\Their paths zigzag, so their net displacement along the tube increases only slowly. \quad 1', '1+1'),
     P(2, 3, r'白色環會較接近哪一端？解釋你的答案。', r'Which end will the white ring be nearer? Explain your answer.',
       r'較接近氫氯酸一端。 \quad 1\\溫度相同，平均動能相同；氯化氫分子質量較大，方均根速率較小，擴散得較慢。 \quad 1',
       r'Nearer the hydrochloric acid end. \quad 1\\At the same temperature both have the same average KE; hydrogen chloride molecules are heavier, so they have a smaller r.m.s. speed and diffuse more slowly. \quad 1', '1+1'),
     P(1, 2, r'若把整支玻璃管加熱，白色環出現所需的時間會有何改變？', r'If the whole tube were heated, how would the time taken for the ring to appear change?',
       r'較短，因為分子運動得較快。 \quad 1', r'Shorter, because the molecules move faster. \quad 1', '1')],
    **figs(diff_tube, Llab='1.0 m')))

# ESQ13 中：壓強定律數據（表）
th13 = [0, 20, 40, 60, 80]
p13 = [100 * (273 + x) / 273 for x in th13]
Q.append(sq(2,
    r'一個密封燒瓶內困着一些空氣，燒瓶浸在水浴中。一名學生在不同溫度 $\theta$ 下量度空氣的壓強 $p$，結果如下表所示。燒瓶的容積可當作不變。',
    r'Some air is trapped in a sealed flask immersed in a water bath. A student measures the pressure $p$ of the air at different temperatures $\theta$. The results are shown in the table. The volume of the flask can be taken as constant.',
    [P(3, 4, r'以分子運動論解釋為何壓強隨溫度上升而增加。', r'Use the kinetic theory to explain why the pressure increases as the temperature rises.',
       r'溫度上升，分子平均動能及平均速率增加。 \quad 1\\體積不變，分子每秒撞擊瓶壁的次數增加。 \quad 1\\每次撞擊的動量改變亦增加，所以壓強增加。 \quad 1',
       r'As the temperature rises, the average KE and average speed of the molecules increase. \quad 1\\At constant volume the molecules hit the wall more often per second. \quad 1\\The momentum change per collision also increases, so the pressure increases. \quad 1', '1+1+1'),
     P(2, 3, r'根據理想氣體分子運動模型，若把空氣冷卻至 $-273$ °C，壓強會是多少？解釋你的答案。', r'According to the kinetic model of an ideal gas, what would the pressure be if the air were cooled to $-273$ °C? Explain your answer.',
       r'零。 \quad 1\\$-273$ °C 即 0 K，分子的平均動能為零，不會撞擊瓶壁。 \quad 1',
       r'Zero. \quad 1\\$-273$ °C is 0 K, where the average KE of the molecules is zero, so they do not hit the wall. \quad 1', '1+1'),
     P(1, 2, r'為何真實的空氣不能被冷卻至這溫度而仍保持氣態？', r'Why can real air not be cooled to this temperature and remain a gas?',
       r'在較低溫度時分子之間的吸引力變得重要，空氣會先液化。 \quad 1', r'At low temperatures the attraction between molecules becomes important, so the air liquefies first. \quad 1', '1')],
    **figs(tab2, [(('$\\theta$ / °C', '$\\theta$ / °C'), [str(x) for x in th13]), (('$p$ / kPa', '$p$ / kPa'), [sf(x, 4) for x in p13])], hw=1.8, cw=1.3)))

# ESQ14 中：波義耳定律數據（表）
V14 = [40, 32, 25, 20]
p14 = [100, 125, 160, 200]
Q.append(sq(2,
    r'一名學生用一支連接壓強計的封口注射器研究定溫下空氣的壓強 $p$ 與體積 $V$ 的關係，結果如下表所示。',
    r'A student uses a sealed syringe connected to a pressure gauge to study how the pressure $p$ of some air varies with its volume $V$ at constant temperature. The results are shown in the table.',
    [P(1, 2, r'利用表中數據，證明 $pV$ 是一個常數。', r'Use the data in the table to show that $pV$ is a constant.',
       r'每組數據 $pV=4000$ kPa cm$^3$。 \quad 1', r'Each pair gives $pV=4000$ kPa cm$^3$. \quad 1', '1'),
     P(2, 3, r'以分子運動論解釋為何體積減少時壓強增加。', r'Use the kinetic theory to explain why the pressure increases when the volume decreases.',
       r'溫度不變，分子平均速率不變，每次撞擊的動量改變不變。 \quad 1\\體積減少，數密度增加，每秒撞擊單位面積的分子數目增加，壓強增加。 \quad 1',
       r'At constant temperature the average speed and momentum change per collision are unchanged. \quad 1\\The smaller volume means a higher number density and more hits per unit area per second, so the pressure rises. \quad 1', '1+1'),
     P(1, 1, r'體積由 40 cm$^3$ 減至 20 cm$^3$ 時，每秒撞擊單位面積的分子數目變為原來的多少倍？', r'When the volume decreases from 40 cm$^3$ to 20 cm$^3$, by what factor does the number of molecules hitting unit area per second change?',
       r'2 倍 \quad 1', r'2 times \quad 1', '1'),
     P(1, 2, r'為何每次改變體積後都要等一會才讀取壓強？', r'Why should the student wait a while after each change of volume before reading the pressure?',
       r'讓空氣的溫度回復至室溫（保持溫度不變）。 \quad 1', r'To let the air return to room temperature (keep the temperature constant). \quad 1', '1')],
    **figs(tab2, [(('$V$ / cm$^3$', '$V$ / cm$^3$'), [str(x) for x in V14]), (('$p$ / kPa', '$p$ / kPa'), [str(x) for x in p14])], hw=1.9, cw=1.3)))
assert all(a * b == 4000 for a, b in zip(V14, p14))

# ESQ15 中：氣球放入冰櫃
V15 = 3.0 * (273 - 18) / (273 + 25)
Q.append(sq(2,
    r'一個沒有脹滿的密封氣球內有 3.0 L 空氣，溫度為 25 °C。把氣球放入 $-18$ °C 的冰櫃內，氣球縮小。氣球內空氣的壓強一直等於大氣壓強，沒有空氣漏出。',
    r'A sealed balloon that is not fully inflated contains 3.0 L of air at 25 °C. The balloon is put into a freezer at $-18$ °C and it shrinks. The pressure of the air in the balloon always equals the atmospheric pressure, and no air escapes.',
    [P(3, 4, r'以分子運動論解釋為何氣球縮小。', r'Use the kinetic theory to explain why the balloon shrinks.',
       r'溫度下降，分子平均速率減少。 \quad 1\\分子撞擊氣球內壁較不頻密及較不猛烈，內部壓強小於外面的大氣壓強。 \quad 1\\氣球被壓縮，數密度增加，直至內部壓強再等於大氣壓強。 \quad 1',
       r'The temperature falls, so the molecules move more slowly. \quad 1\\They hit the inside of the balloon less often and less hard, so the pressure inside becomes less than atmospheric. \quad 1\\The balloon is squeezed smaller, raising the number density, until the inside pressure equals atmospheric again. \quad 1', '1+1+1'),
     P(2, 3, r'求氣球在冰櫃內的體積。', r'Find the volume of the balloon in the freezer.',
       r'$V_2=3.0\times\dfrac{255}{298}$ \quad 1M\\$=%s$ L \quad 1A' % sf(V15),
       r'$V_2=3.0\times\dfrac{255}{298}$ \quad 1M\\$=%s$ L \quad 1A' % sf(V15), '1M+1A')]))

# ESQ16 中：熱氣球
f16 = 293 / 373
dm16 = 2800 * 1.20 * (1 - f16)
Q.append(sq(2,
    r'一個熱氣球的氣囊容積為 2800 m$^3$，底部有開口，所以氣囊內空氣的壓強一直等於大氣壓強，如圖所示。燃燒器把氣囊內的空氣由 20 °C 加熱至 100 °C。20 °C 時空氣的密度為 1.20 kg m$^{-3}$。氣囊的容積不變。',
    r'The envelope of a hot-air balloon has a volume of 2800 m$^3$ and an opening at the bottom, so the pressure of the air inside always equals the atmospheric pressure, as shown. The burner heats the air in the envelope from 20 °C to 100 °C. The density of air at 20 °C is 1.20 kg m$^{-3}$. The volume of the envelope does not change.',
    [P(2, 3, r'以分子運動論解釋為何加熱時有部分空氣從開口離開氣囊。', r'Use the kinetic theory to explain why some air leaves the envelope through the opening when it is heated.',
       r'溫度上升，分子運動得較快，撞擊較頻密及較猛烈，氣囊內壓強會高於外面。 \quad 1\\部分分子被推出開口，直至每秒撞擊的分子數目減少至壓強再等於大氣壓強。 \quad 1',
       r'As the temperature rises, the molecules move faster and hit more often and harder, so the pressure inside would exceed that outside. \quad 1\\Some molecules are pushed out of the opening until fewer molecules hit per second and the pressure again equals atmospheric. \quad 1', '1+1'),
     P(2, 3, r'求 100 °C 時氣囊內空氣的質量與 20 °C 時的比。', r'Find the ratio of the mass of air in the envelope at 100 °C to that at 20 °C.',
       r'$p$、$V$ 不變，$N\propto\dfrac{1}{T}$ \quad 1M\\比 $=\dfrac{293}{373}=%s$ \quad 1A' % sf(f16),
       r'With $p$ and $V$ constant, $N\propto\dfrac{1}{T}$ \quad 1M\\Ratio $=\dfrac{293}{373}=%s$ \quad 1A' % sf(f16), '1M+1A'),
     P(2, 3, r'求加熱期間離開氣囊的空氣質量。', r'Find the mass of air that leaves the envelope during the heating.',
       r'20 °C 時質量 $=2800\times1.20=3360$ kg \quad 1M\\離開的質量 $=3360\times(1-%s)=%s$ kg \quad 1A' % (sf(f16), sf(dm16)),
       r'Mass at 20 °C $=2800\times1.20=3360$ kg \quad 1M\\Mass leaving $=3360\times(1-%s)=%s$ kg \quad 1A' % (sf(f16), sf(dm16)), '1M+1A')],
    **figs(balloon)))

# ESQ17 中：學生的草圖
Q.append(sq(2,
    r'一名學生畫了一幅草圖，表示一個密封箱內的氣體分子，如圖所示。圖中的箭咀表示分子的運動方向。',
    r'A student draws a sketch to represent the gas molecules in a sealed box, as shown. The arrows show the directions of motion of the molecules.',
    [P(2, 3, r'指出草圖中兩個與理想氣體分子運動模型不符的地方。', r'Point out two features of the sketch that do not agree with the kinetic model of an ideal gas.',
       r'任何兩項，每項 1 分：分子畫得太大、互相太接近（分子本身的體積應可忽略，間距遠大於分子大小）；分子聚集在箱的一角（應散佈整個箱）；所有分子都向同一方向運動（應作無規運動，向各方向運動）。 \quad 1+1',
       r'Any two, 1 mark each: the molecules are too large and too close together (their volume should be negligible, with spacing much larger than their size); the molecules are bunched in one corner (they should fill the box); all molecules move in the same direction (motion should be random, in all directions). \quad 1+1', '1+1'),
     P(2, 3, r'另一名學生說：「箱頂不會受到氣體的壓強，因為分子的重量向下。」解釋為何這說法錯誤。', r'Another student says, "The top of the box feels no pressure from the gas, because the weight of the molecules acts downwards." Explain why this is wrong.',
       r'分子作無規運動，向各方向運動的機會均等，同樣會撞擊箱頂。 \quad 1\\氣體壓強來自分子撞擊時的動量改變，分子重量的影響可以忽略，所以箱頂受到的壓強與其他面相同。 \quad 1',
       r'The molecules move randomly in all directions with equal chance, so they hit the top just as often. \quad 1\\Gas pressure comes from the momentum change in collisions; the weight of the molecules is negligible, so the top feels the same pressure as the other faces. \quad 1', '1+1')],
    **figs(drawing)))

# ---------- 難 ----------
# ESQ12 難：房間加熱，窗打開
V12, p12 = 60, 1.01e5
fr12 = 1 - 288 / 298
E12 = 1.5 * p12 * V12
Q.append(sq(3,
    r'一個房間的容積為 60 m$^3$，窗打開了少許，所以房間內空氣的壓強一直等於大氣壓強 $1.01\times10^5$ Pa。暖爐把房間內的空氣由 15 °C 加熱至 25 °C。把空氣當作理想氣體。',
    r'A room has a volume of 60 m$^3$. Its window is slightly open, so the pressure of the air in the room always equals the atmospheric pressure of $1.01\times10^5$ Pa. A heater warms the air in the room from 15 °C to 25 °C. Treat the air as an ideal gas.',
    [P(2, 3, r'以分子運動論解釋為何房間內空氣分子的數目減少。', r'Use the kinetic theory to explain why the number of air molecules in the room decreases.',
       r'溫度上升，分子撞擊牆壁更猛烈及更頻密，室內壓強會高於室外。 \quad 1\\部分分子從窗口離開，直至室內壓強再等於大氣壓強，所以分子數目減少。 \quad 1',
       r'As the temperature rises, the molecules hit the walls harder and more often, so the pressure inside would exceed that outside. \quad 1\\Some molecules leave through the window until the inside pressure equals atmospheric again, so the number of molecules decreases. \quad 1', '1+1'),
     P(2, 3, r'求離開房間的空氣分子佔原來分子數目的比例。', r'Find the fraction of the original air molecules that leave the room.',
       r'$N\propto\dfrac{1}{T}$：$\dfrac{N_2}{N_1}=\dfrac{288}{298}$ \quad 1M\\離開的比例 $=1-\dfrac{288}{298}=%s$ \quad 1A' % sf(fr12),
       r'$N\propto\dfrac{1}{T}$: $\dfrac{N_2}{N_1}=\dfrac{288}{298}$ \quad 1M\\Fraction leaving $=1-\dfrac{288}{298}=%s$ \quad 1A' % sf(fr12), '1M+1A'),
     P(2, 3, r'證明房間內空氣分子的總動能在加熱前後相同，並求其數值。', r'Show that the total kinetic energy of the air molecules in the room is the same before and after heating, and find its value.',
       r'總動能 $=N\times\dfrac{3RT}{2N_A}=\dfrac{3}{2}nRT=\dfrac{3}{2}pV$，$p$、$V$ 都不變，所以總動能不變。 \quad 1\\總動能 $=\dfrac{3}{2}(1.01\times10^5)(60)=%s$ J \quad 1A' % sci(E12),
       r'Total KE $=N\times\dfrac{3RT}{2N_A}=\dfrac{3}{2}nRT=\dfrac{3}{2}pV$; $p$ and $V$ are unchanged, so the total KE is unchanged. \quad 1\\Total KE $=\dfrac{3}{2}(1.01\times10^5)(60)=%s$ J \quad 1A' % sci(E12), '1+1A')]))

# ESQ18 難：兩步過程
Q.append(sq(3,
    r'一些理想氣體被活塞困在氣缸內。氣體經過以下兩個步驟：\\步驟 1：把活塞鎖住，氣體由 300 K 加熱至 600 K。\\步驟 2：在 600 K 下慢慢放鬆活塞，令氣體的體積增至原來的 2 倍。',
    r'Some ideal gas is trapped in a cylinder by a piston. The gas goes through two steps:\\Step 1: With the piston locked, the gas is heated from 300 K to 600 K.\\Step 2: At 600 K the piston is released slowly so that the volume of the gas increases to twice the original.',
    [P(2, 3, r'在步驟 1 中，平均而言，分子每次撞擊器壁的動量改變，以及每秒撞擊器壁單位面積的分子數目，各變為原來的多少倍？', r'In step 1, by what factor does (i) the average momentum change of a molecule per collision with the wall, and (ii) the number of molecules hitting unit area of the wall per second, change?',
       r'方均根速率變為 $\sqrt{2}$ 倍。\\(i) $\sqrt{2}$ 倍 \quad 1\\(ii) $\sqrt{2}$ 倍 \quad 1',
       r'The r.m.s. speed becomes $\sqrt{2}$ times.\\(i) $\sqrt{2}$ times \quad 1\\(ii) $\sqrt{2}$ times \quad 1', '1+1'),
     P(2, 3, r'在步驟 2 中，上述兩個量各有何改變？解釋你的答案。', r'In step 2, how does each of these two quantities change? Explain your answer.',
       r'每次撞擊的動量改變不變，因為溫度不變。 \quad 1\\每秒撞擊單位面積的分子數目減半，因為數密度減半。 \quad 1',
       r'The momentum change per collision is unchanged, because the temperature is constant. \quad 1\\The number hitting unit area per second is halved, because the number density is halved. \quad 1', '1+1'),
     P(2, 3, r'比較氣體最後的壓強與最初的壓強。', r'Compare the final pressure of the gas with its initial pressure.',
       r'壓強 $\propto$（動量改變）$\times$（撞擊率）$=\sqrt{2}\times\sqrt{2}\times\dfrac{1}{2}=1$ \quad 1M\\最後的壓強等於最初的壓強。 \quad 1A',
       r'Pressure $\propto$ (momentum change) $\times$ (rate) $=\sqrt{2}\times\sqrt{2}\times\dfrac{1}{2}=1$ \quad 1M\\The final pressure equals the initial pressure. \quad 1A', '1M+1A')]))

# ESQ19 難：定壓 300 → 450 K
n19 = 300 / 450
c19 = math.sqrt(450 / 300)
z19 = n19 * c19
Q.append(sq(3,
    r'一些理想氣體被一個可自由移動的無摩擦活塞困在氣缸內，所以氣體的壓強保持不變。氣體由 300 K 慢慢加熱至 450 K。',
    r'Some ideal gas is trapped in a cylinder by a freely moving frictionless piston, so the pressure of the gas stays constant. The gas is heated slowly from 300 K to 450 K.',
    [P(1, 2, r'求單位體積的分子數目變為原來的多少倍。', r'Find the factor by which the number of molecules per unit volume changes.',
       r'$V\propto T$，數密度 $\propto\dfrac{1}{T}$：$\dfrac{300}{450}=%s$ 倍 \quad 1A' % sf(n19),
       r'$V\propto T$, so number density $\propto\dfrac{1}{T}$: $\dfrac{300}{450}=%s$ times \quad 1A' % sf(n19), '1A'),
     P(1, 2, r'求分子的方均根速率變為原來的多少倍。', r'Find the factor by which the r.m.s. speed of the molecules changes.',
       r'$\sqrt{\dfrac{450}{300}}=%s$ 倍 \quad 1A' % sf(c19), r'$\sqrt{\dfrac{450}{300}}=%s$ times \quad 1A' % sf(c19), '1A'),
     P(2, 3, r'求每秒撞擊器壁單位面積的分子數目變為原來的多少倍。', r'Find the factor by which the number of molecules hitting unit area of the wall per second changes.',
       r'撞擊率 $\propto$ 數密度 $\times$ 速率 \quad 1M\\$=%s\times%s=%s$ 倍 \quad 1A' % (sf(n19), sf(c19), sf(z19)),
       r'Rate $\propto$ number density $\times$ speed \quad 1M\\$=%s\times%s=%s$ times \quad 1A' % (sf(n19), sf(c19), sf(z19)), '1M+1A'),
     P(2, 3, r'以你的答案解釋為何氣體的壓強保持不變。', r'Use your answers to explain why the pressure of the gas stays constant.',
       r'每次撞擊的動量改變變為 %s 倍，撞擊率變為 %s 倍。 \quad 1\\兩者相乘 $=%s\times%s=1$，所以壓強不變。 \quad 1' % (sf(c19), sf(z19), sf(c19), sf(z19)),
       r'The momentum change per collision becomes %s times and the rate becomes %s times. \quad 1\\Their product $=%s\times%s=1$, so the pressure is unchanged. \quad 1' % (sf(c19), sf(z19), sf(c19), sf(z19)), '1+1')]))
assert abs(c19 * z19 - 1) < 1e-9

# ESQ20 難：評估學生說法
Q.append(sq(3,
    r'兩名學生嘗試以分子運動論解釋氣體的行為。',
    r'Two students try to explain the behaviour of gases using the kinetic theory.',
    [P(2, 3, r'學生甲說：「在定溫下壓縮氣體，壓強增加是因為分子之間互相碰撞得更頻密。」評論這說法。', r'Student A says, "When a gas is compressed at constant temperature, the pressure rises because the molecules collide with one another more often." Comment on this statement.',
       r'說法錯誤／不完整：分子之間的碰撞是彈性的，不會令分子對器壁的總作用增加。 \quad 1\\壓強增加是因為數密度增加，每秒撞擊器壁單位面積的分子數目增加。 \quad 1',
       r'Wrong/incomplete: collisions between molecules are elastic and do not increase the total effect on the walls. \quad 1\\The pressure rises because the number density increases, so more molecules hit unit area of the wall per second. \quad 1', '1+1'),
     P(3, 4, r'學生乙說：「把剛性容器內氣體的絕對溫度加倍，分子的速率便加倍，每次撞擊的動量改變和撞擊次數都加倍，所以壓強變為 4 倍。」指出乙的錯誤，並以正確的推理得出壓強的改變。', r'Student B says, "If the absolute temperature of a gas in a rigid container is doubled, the speed of the molecules doubles, so the momentum change per collision and the number of collisions both double, and the pressure becomes 4 times." Point out the mistake of Student B and use correct reasoning to find the change in pressure.',
       r'錯誤：絕對溫度與平均動能成正比，不是與速率成正比。 \quad 1\\$T$ 加倍，$\overline{c^2}$ 加倍，方均根速率只變為 $\sqrt{2}$ 倍。 \quad 1\\動量改變及撞擊次數各變為 $\sqrt{2}$ 倍，壓強變為 2 倍。 \quad 1',
       r'Mistake: the absolute temperature is proportional to the average KE, not to the speed. \quad 1\\Doubling $T$ doubles $\overline{c^2}$, so the r.m.s. speed becomes only $\sqrt{2}$ times. \quad 1\\The momentum change and the collision rate each become $\sqrt{2}$ times, so the pressure doubles. \quad 1', '1+1+1')]))

# =====================================================================
# explain：S（13）
# =====================================================================
T = 'explain'

# ES1 易
m, u = 5.31e-26, 450
Q.append(s(1, 2, 3,
    r'一個質量為 $5.31\times10^{-26}$ kg 的氧分子以 450 m s$^{-1}$ 的速率垂直撞擊容器壁，然後以相同速率反彈。求分子的動量改變的大小。',
    r'An oxygen molecule of mass $5.31\times10^{-26}$ kg hits a container wall perpendicularly at 450 m s$^{-1}$ and rebounds with the same speed. Find the magnitude of the change in momentum of the molecule.',
    r'$\Delta p=mu-(-mu)=2mu=2(5.31\times10^{-26})(450)$ \quad 1M\\$=%s$ kg m s$^{-1}$ \quad 1A' % sci(2 * m * u),
    r'$\Delta p=mu-(-mu)=2mu=2(5.31\times10^{-26})(450)$ \quad 1M\\$=%s$ kg m s$^{-1}$ \quad 1A' % sci(2 * m * u)))

# ES2 易
Q.append(s(1, 2, 3,
    r'一個剛性密封容器內氣體的溫度由 300 K 升至 600 K。求 (i) 平均而言，分子每次撞擊器壁的動量改變變為原來的多少倍；(ii) 氣體的壓強變為原來的多少倍。',
    r'The temperature of a gas in a rigid sealed container rises from 300 K to 600 K. Find (i) the factor by which the average momentum change of a molecule per collision with the wall changes; (ii) the factor by which the pressure of the gas changes.',
    r'(i) $c_{\text{rms}}\propto\sqrt{T}$：$\sqrt{2}=%s$ 倍 \quad 1A\\(ii) 撞擊率亦變為 $\sqrt{2}$ 倍，壓強 $=\sqrt{2}\times\sqrt{2}=2$ 倍 \quad 1A' % sf(math.sqrt(2)),
    r'(i) $c_{\text{rms}}\propto\sqrt{T}$: $\sqrt{2}=%s$ times \quad 1A\\(ii) The collision rate is also $\sqrt{2}$ times, so the pressure is $\sqrt{2}\times\sqrt{2}=2$ times \quad 1A' % sf(math.sqrt(2))))

# ES3 易
Q.append(s(1, 2, 3,
    r'一支封口注射器內的空氣在溫度不變下由 60 cm$^3$ 被壓縮至 20 cm$^3$，最初的壓強為 100 kPa。求 (i) 每秒撞擊注射器內壁單位面積的分子數目變為原來的多少倍；(ii) 壓縮後空氣的壓強。',
    r'The air in a sealed syringe is compressed at constant temperature from 60 cm$^3$ to 20 cm$^3$; the initial pressure is 100 kPa. Find (i) the factor by which the number of molecules hitting unit area of the inner wall per second changes; (ii) the pressure of the air after compression.',
    r'(i) 數密度變為 $\dfrac{60}{20}=3$ 倍，速率不變，所以是 3 倍 \quad 1A\\(ii) $p=3\times100=300$ kPa \quad 1A',
    r'(i) The number density becomes $\dfrac{60}{20}=3$ times and the speed is unchanged, so 3 times \quad 1A\\(ii) $p=3\times100=300$ kPa \quad 1A'))

# ES4 易
k4 = 690 ** (1 / 3)
Q.append(s(1, 2, 3,
    r'在室溫及大氣壓強下，1.0 cm$^3$ 的液態氮汽化後變成約 690 cm$^3$ 的氮氣。假設在液態氮中分子差不多緊貼在一起，估算氮氣中分子之間的平均距離是液態氮中的多少倍。',
    r'At room temperature and atmospheric pressure, 1.0 cm$^3$ of liquid nitrogen vaporizes to form about 690 cm$^3$ of nitrogen gas. Assuming that the molecules in liquid nitrogen are almost touching, estimate how many times the average distance between molecules in the gas is that in the liquid.',
    r'每個分子所佔的體積變為 690 倍，距離 $\propto$（體積）$^{1/3}$ \quad 1M\\$690^{1/3}=%s$ 倍（約 9 倍） \quad 1A' % sf(k4),
    r'The volume per molecule becomes 690 times, and distance $\propto$ (volume)$^{1/3}$ \quad 1M\\$690^{1/3}=%s$ times (about 9 times) \quad 1A' % sf(k4)))

# ES5 中：STP 分子間距
v5 = R * 273 / (1.01e5 * NA)
d5 = v5 ** (1 / 3)
Q.append(s(2, 3, 4,
    r'在 0 °C 及 $1.01\times10^5$ Pa 下，空氣中每個分子平均所佔的體積是多少？由此估算分子之間的平均距離，並與分子的大小（直徑約 $3\times10^{-10}$ m）比較。' + GIVEN_ZH,
    r'At 0 °C and $1.01\times10^5$ Pa, what is the average volume occupied by each molecule in air? Hence estimate the average distance between molecules and compare it with the size of a molecule (diameter about $3\times10^{-10}$ m). ' + GIVEN_EN,
    r'$\dfrac{V}{N}=\dfrac{RT}{pN_A}=\dfrac{(8.31)(273)}{(1.01\times10^5)(6.02\times10^{23})}=%s$ m$^3$ \quad 1M+1A\\平均距離 $\approx\left(\dfrac{V}{N}\right)^{1/3}=%s$ m，約為分子直徑的 %s 倍 \quad 1A' % (sci(v5), sci(d5), sf(d5 / 3e-10, 2)),
    r'$\dfrac{V}{N}=\dfrac{RT}{pN_A}=\dfrac{(8.31)(273)}{(1.01\times10^5)(6.02\times10^{23})}=%s$ m$^3$ \quad 1M+1A\\Average distance $\approx\left(\dfrac{V}{N}\right)^{1/3}=%s$ m, about %s times the molecular diameter \quad 1A' % (sci(v5), sci(d5), sf(d5 / 3e-10, 2))))

# ES6 中：高壓下分子所佔比例
v6 = R * 300 / (2.0e7 * NA)
f6 = (3.0e-10) ** 3 / v6
Q.append(s(2, 3, 4,
    r'一個高壓氣瓶內的氮氣壓強為 $2.0\times10^7$ Pa，溫度為 300 K。把每個氮分子當作邊長 $3.0\times10^{-10}$ m 的小立方體，估算分子本身的體積佔氣體體積的比例，並說明「分子體積可以忽略」這假設在這情況下是否合理。' + GIVEN_ZH,
    r'The nitrogen in a high-pressure cylinder is at $2.0\times10^7$ Pa and 300 K. Treating each nitrogen molecule as a small cube of side $3.0\times10^{-10}$ m, estimate the fraction of the gas volume occupied by the molecules themselves, and state whether the assumption "the volume of molecules is negligible" is reasonable here. ' + GIVEN_EN,
    r'每個分子所佔體積 $=\dfrac{RT}{pN_A}=\dfrac{(8.31)(300)}{(2.0\times10^7)(6.02\times10^{23})}=%s$ m$^3$ \quad 1M\\比例 $=\dfrac{(3.0\times10^{-10})^3}{%s}=%s$ \quad 1A\\分子佔去約一成體積，假設不太合理。 \quad 1' % (sci(v6), sci(v6), sf(f6, 2)),
    r'Volume per molecule $=\dfrac{RT}{pN_A}=\dfrac{(8.31)(300)}{(2.0\times10^7)(6.02\times10^{23})}=%s$ m$^3$ \quad 1M\\Fraction $=\dfrac{(3.0\times10^{-10})^3}{%s}=%s$ \quad 1A\\The molecules take up about a tenth of the volume, so the assumption is not very reasonable. \quad 1' % (sci(v6), sci(v6), sf(f6, 2))))

# ES7 中
Q.append(s(2, 2, 3,
    r'一些氣體被一個可自由移動的活塞困在氣缸內，壓強保持不變。氣體由 27 °C 加熱至 127 °C。求單位體積的分子數目變為原來的多少倍。',
    r'Some gas is trapped in a cylinder by a freely moving piston, so its pressure stays constant. The gas is heated from 27 °C to 127 °C. Find the factor by which the number of molecules per unit volume changes.',
    r'定壓下 $V\propto T$，數密度 $\propto\dfrac{1}{T}$ \quad 1M\\$\dfrac{300}{400}=0.75$ 倍 \quad 1A',
    r'At constant pressure $V\propto T$, so number density $\propto\dfrac{1}{T}$ \quad 1M\\$\dfrac{300}{400}=0.75$ times \quad 1A'))

# ES8 中：由撞擊率求壓強（簡化模型）
n8, m8, u8 = 2.0e27, 5.3e-26, 480
p8 = n8 * 2 * m8 * u8
Q.append(s(2, 3, 4,
    r'在一個簡化模型中，每秒有 $2.0\times10^{27}$ 個氧分子垂直撞擊 1.0 m$^2$ 的器壁，每個分子的質量為 $5.3\times10^{-26}$ kg，撞擊前後的速率都是 480 m s$^{-1}$。求氣體對器壁施加的壓強。',
    r'In a simplified model, $2.0\times10^{27}$ oxygen molecules hit 1.0 m$^2$ of a wall perpendicularly every second. Each molecule has a mass of $5.3\times10^{-26}$ kg and a speed of 480 m s$^{-1}$ before and after the impact. Find the pressure exerted by the gas on the wall.',
    r'每次撞擊 $\Delta p=2mu=2(5.3\times10^{-26})(480)=%s$ kg m s$^{-1}$ \quad 1M\\作用力 $=$ 每秒動量改變 $=(2.0\times10^{27})(%s)=%s$ N \quad 1M\\壓強 $=\dfrac{F}{A}=%s$ Pa \quad 1A' % (sci(2 * m8 * u8), sci(2 * m8 * u8), sci(p8), sci(p8)),
    r'Each impact: $\Delta p=2mu=2(5.3\times10^{-26})(480)=%s$ kg m s$^{-1}$ \quad 1M\\Force $=$ momentum change per second $=(2.0\times10^{27})(%s)=%s$ N \quad 1M\\Pressure $=\dfrac{F}{A}=%s$ Pa \quad 1A' % (sci(2 * m8 * u8), sci(2 * m8 * u8), sci(p8), sci(p8))))

# ES9 中：單一分子在盒內來回
L9, u9, m9 = 0.25, 500, 6.6e-27
f9 = u9 / (2 * L9)
F9 = f9 * 2 * m9 * u9
Q.append(s(2, 3, 4,
    r'一個質量為 $6.6\times10^{-27}$ kg 的氦原子在一個長 0.25 m 的盒內，以 500 m s$^{-1}$ 沿盒的長度方向在兩端之間來回運動，每次與端壁的碰撞都是彈性的。求 (i) 氦原子每秒撞擊其中一端的次數；(ii) 氦原子對該端施加的平均作用力。',
    r'A helium atom of mass $6.6\times10^{-27}$ kg moves to and fro along the length of a box 0.25 m long at 500 m s$^{-1}$, colliding elastically with the end walls. Find (i) the number of times per second it hits one particular end; (ii) the average force it exerts on that end.',
    r'(i) 來回一次的時間 $=\dfrac{2L}{u}=\dfrac{2(0.25)}{500}$，每秒 $%s$ 次 \quad 1A\\(ii) $F=(\text{次數})\times2mu=%s\times2(6.6\times10^{-27})(500)$ \quad 1M\\$=%s$ N \quad 1A' % (sf(f9, 4), sf(f9, 4), sci(F9)),
    r'(i) Round-trip time $=\dfrac{2L}{u}=\dfrac{2(0.25)}{500}$, so $%s$ hits per second \quad 1A\\(ii) $F=(\text{rate})\times2mu=%s\times2(6.6\times10^{-27})(500)$ \quad 1M\\$=%s$ N \quad 1A' % (sf(f9, 4), sf(f9, 4), sci(F9))))

# ES10 中
Q.append(s(2, 2, 3,
    r'一個剛性密封容器內的氣體被加熱，壓強由 $1.00\times10^5$ Pa 增至 $1.44\times10^5$ Pa。求分子每秒撞擊器壁的次數變為原來的多少倍。',
    r'The gas in a rigid sealed container is heated and its pressure rises from $1.00\times10^5$ Pa to $1.44\times10^5$ Pa. Find the factor by which the number of molecular collisions with the walls per second changes.',
    r'定容下 $p\propto T$，$T$ 變為 1.44 倍；$c_{\text{rms}}\propto\sqrt{T}$ \quad 1M\\撞擊次數 $\propto c_{\text{rms}}$：$\sqrt{1.44}=1.2$ 倍 \quad 1A',
    r'At constant volume $p\propto T$, so $T$ becomes 1.44 times; $c_{\text{rms}}\propto\sqrt{T}$ \quad 1M\\Collision rate $\propto c_{\text{rms}}$: $\sqrt{1.44}=1.2$ times \quad 1A'))

# ES11 難：定壓 c_rms ×1.2
z11 = 1.2 / 1.44
Q.append(s(3, 3, 4,
    r'一些理想氣體在定壓下被加熱，令分子的方均根速率變為原來的 1.2 倍。求 (i) 氣體的體積變為原來的多少倍；(ii) 每秒撞擊器壁單位面積的分子數目變為原來的多少倍。',
    r'Some ideal gas is heated at constant pressure so that the r.m.s. speed of its molecules becomes 1.2 times the original. Find (i) the factor by which the volume of the gas changes; (ii) the factor by which the number of molecules hitting unit area of the wall per second changes.',
    r'(i) $T\propto c_{\text{rms}}^2$：$T$ 變為 1.44 倍；定壓下 $V\propto T$，體積變為 1.44 倍 \quad 1A\\(ii) 撞擊率 $\propto$ 數密度 $\times$ 速率 $=\dfrac{1}{1.44}\times1.2$ \quad 1M\\$=%s$ 倍 \quad 1A' % sf(z11),
    r'(i) $T\propto c_{\text{rms}}^2$: $T$ becomes 1.44 times; at constant pressure $V\propto T$, so the volume becomes 1.44 times \quad 1A\\(ii) Rate $\propto$ number density $\times$ speed $=\dfrac{1}{1.44}\times1.2$ \quad 1M\\$=%s$ times \quad 1A' % sf(z11)))

# ES12 難：漏走 40% 並加熱
p12r = 0.6 * 400 / 300
z12 = 0.6 * math.sqrt(400 / 300)
Q.append(s(3, 3, 4,
    r'一個剛性鋼瓶內的氣體有 40\% 的分子漏走，同時瓶內餘下的氣體由 300 K 升溫至 400 K。求 (i) 氣體的壓強變為原來的多少倍；(ii) 每秒撞擊瓶壁單位面積的分子數目變為原來的多少倍。',
    r'40\% of the molecules of the gas in a rigid steel bottle leak out, and at the same time the remaining gas warms from 300 K to 400 K. Find (i) the factor by which the pressure of the gas changes; (ii) the factor by which the number of molecules hitting unit area of the wall per second changes.',
    r'(i) $p\propto NT$：$0.6\times\dfrac{400}{300}=%s$ 倍 \quad 1A\\(ii) 撞擊率 $\propto N\times c_{\text{rms}}$：$0.6\times\sqrt{\dfrac{400}{300}}$ \quad 1M\\$=%s$ 倍 \quad 1A' % (sf(p12r), sf(z12)),
    r'(i) $p\propto NT$: $0.6\times\dfrac{400}{300}=%s$ times \quad 1A\\(ii) Rate $\propto N\times c_{\text{rms}}$: $0.6\times\sqrt{\dfrac{400}{300}}$ \quad 1M\\$=%s$ times \quad 1A' % (sf(p12r), sf(z12))))

# ES13 難：擴散管白色環位置（簡化模型）
k13 = math.sqrt(36.5 / 17)
x13 = 1.20 * k13 / (1 + k13)
Q.append(s(3, 3, 4,
    r'一支長 1.20 m 的玻璃管兩端同時放入浸有濃氨水及濃氫氯酸的棉花。假設兩種氣體沿管擴散的速率與其分子的方均根速率成正比。一摩爾氨的質量 = 17 g，一摩爾氯化氫的質量 = 36.5 g，兩者溫度相同。估算白色環與氨水一端的距離。',
    r'Cotton wool soaked in concentrated ammonia solution and in concentrated hydrochloric acid are placed at the two ends of a glass tube 1.20 m long at the same time. Assume that each gas diffuses along the tube at a rate proportional to the r.m.s. speed of its molecules. Mass of one mole of ammonia = 17 g, mass of one mole of hydrogen chloride = 36.5 g; both are at the same temperature. Estimate the distance of the white ring from the ammonia end.',
    r'同一溫度 $c_{\text{rms}}\propto\dfrac{1}{\sqrt{M}}$：$\dfrac{c_{\text{NH}_3}}{c_{\text{HCl}}}=\sqrt{\dfrac{36.5}{17}}=%s$ \quad 1M\\兩者行走的時間相同，距離之比 $=%s:1$ \quad 1M\\距離 $=1.20\times\dfrac{%s}{%s+1}=%s$ m \quad 1A' % (sf(k13), sf(k13), sf(k13), sf(k13), sf(x13)),
    r'At the same temperature $c_{\text{rms}}\propto\dfrac{1}{\sqrt{M}}$: $\dfrac{c_{\text{NH}_3}}{c_{\text{HCl}}}=\sqrt{\dfrac{36.5}{17}}=%s$ \quad 1M\\Same travel time, so the distances are in the ratio $%s:1$ \quad 1M\\Distance $=1.20\times\dfrac{%s}{%s+1}=%s$ m \quad 1A' % (sf(k13), sf(k13), sf(k13), sf(k13), sf(x13))))

# =====================================================================
# kinetic：SQ（10）
# =====================================================================
T = 'kinetic'

# KSQ1 易：氧氣瓶
e290 = ek(290)
c290 = crms(290, 0.032)
c310 = c290 * math.sqrt(310 / 290)
Q.append(sq(1,
    r'醫院的一個氧氣瓶存放在 17 °C 的房間內，如圖所示。把氧氣當作理想氣體。（一摩爾氧的質量 = 32 g）' + GIVEN_ZH,
    r'An oxygen cylinder in a hospital is kept in a room at 17 °C, as shown. Treat the oxygen as an ideal gas. (Mass of one mole of oxygen = 32 g) ' + GIVEN_EN,
    [P(2, 3, r'求氧分子的平均動能。', r'Find the average kinetic energy of the oxygen molecules.',
       r'$E_K=\dfrac{3RT}{2N_A}=\dfrac{3(8.31)(290)}{2(6.02\times10^{23})}$ \quad 1M\\$=%s$ J \quad 1A' % sci(e290),
       r'$E_K=\dfrac{3RT}{2N_A}=\dfrac{3(8.31)(290)}{2(6.02\times10^{23})}$ \quad 1M\\$=%s$ J \quad 1A' % sci(e290), '1M+1A'),
     P(2, 3, r'求氧分子的方均根速率。', r'Find the r.m.s. speed of the oxygen molecules.',
       r'$c_{\text{rms}}=\sqrt{\dfrac{3RT}{M}}=\sqrt{\dfrac{3(8.31)(290)}{0.032}}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % sf(c290),
       r'$c_{\text{rms}}=\sqrt{\dfrac{3RT}{M}}=\sqrt{\dfrac{3(8.31)(290)}{0.032}}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % sf(c290), '1M+1A'),
     P(2, 3, r'氧氣瓶被搬到 37 °C 的病房。求瓶內氧分子新的方均根速率。', r'The cylinder is moved to a ward at 37 °C. Find the new r.m.s. speed of the oxygen molecules.',
       r'$c_{\text{rms}}\propto\sqrt{T}$：$%s\times\sqrt{\dfrac{310}{290}}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % (sf(c290), sf(c310)),
       r'$c_{\text{rms}}\propto\sqrt{T}$: $%s\times\sqrt{\dfrac{310}{290}}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % (sf(c290), sf(c310)), '1M+1A')],
    **figs(gas_cyl, '', lab_t='17 °C')))
Q[-1]['fig_zh'] = gas_cyl('zh', '氧氣', lab_t='17 °C')
Q[-1]['fig_en'] = gas_cyl('en', 'oxygen', lab_t='17 °C')

# KSQ2 易：六個分子的速率（表）
v2 = [300, 400, 400, 500, 600, 800]
mean2 = sum(v2) / 6
msq2 = sum(x * x for x in v2) / 6
Q.append(sq(1,
    r'某一刻，六個氣體分子的速率如下表所示。',
    r'At a certain instant, the speeds of six gas molecules are as shown in the table.',
    [P(1, 1, r'求它們的平均速率。', r'Find their mean speed.',
       r'$\dfrac{3000}{6}=%s$ m s$^{-1}$ \quad 1A' % sf(mean2), r'$\dfrac{3000}{6}=%s$ m s$^{-1}$ \quad 1A' % sf(mean2), '1A'),
     P(1, 2, r'求它們的方均速率 $\overline{c^2}$。', r'Find their mean square speed $\overline{c^2}$.',
       r'$\overline{c^2}=\dfrac{300^2+400^2+400^2+500^2+600^2+800^2}{6}=%s$ m$^2$ s$^{-2}$ \quad 1A' % sci(msq2),
       r'$\overline{c^2}=\dfrac{300^2+400^2+400^2+500^2+600^2+800^2}{6}=%s$ m$^2$ s$^{-2}$ \quad 1A' % sci(msq2), '1A'),
     P(1, 1, r'求它們的方均根速率。', r'Find their r.m.s. speed.',
       r'$c_{\text{rms}}=\sqrt{%s}=%s$ m s$^{-1}$ \quad 1A' % (sci(msq2), sf(math.sqrt(msq2))),
       r'$c_{\text{rms}}=\sqrt{%s}=%s$ m s$^{-1}$ \quad 1A' % (sci(msq2), sf(math.sqrt(msq2))), '1A'),
     P(1, 2, r'為何在 $pV=\frac{1}{3}Nm\overline{c^2}$ 中要用方均速率，而不是平均速率的平方？', r'Why is the mean square speed, rather than the square of the mean speed, used in $pV=\frac{1}{3}Nm\overline{c^2}$?',
       r'每個分子對壓強的貢獻與其速率的平方成正比（動量改變 $\propto c$，撞擊率 $\propto c$），所以要把各分子的 $c^2$ 平均。 \quad 1',
       r'Each molecule contributes to the pressure in proportion to the square of its speed (momentum change $\propto c$, collision rate $\propto c$), so the values of $c^2$ must be averaged. \quad 1', '1')],
    **figs(tab2, [(('分子', 'molecule'), ['1', '2', '3', '4', '5', '6']), (('速率 / m s$^{-1}$', 'speed / m s$^{-1}$'), [str(x) for x in v2])], hw=2.6, cw=1.0)))

# KSQ3 易：p = ⅓ρc²
c3 = math.sqrt(3 * 1.01e5 / 0.0899)
Q.append(sq(1,
    r'分子運動論得出理想氣體的方程 $pV=\frac{1}{3}Nm\overline{c^2}$。',
    r'The kinetic theory gives the equation $pV=\frac{1}{3}Nm\overline{c^2}$ for an ideal gas.',
    [P(2, 2, r'寫出 $N$、$m$ 及 $\overline{c^2}$ 各代表甚麼。', r'State what $N$, $m$ and $\overline{c^2}$ each represent.',
       r'$N$：分子的數目；$m$：一個分子的質量 \quad 1\\$\overline{c^2}$：分子的方均速率（速率平方的平均值） \quad 1',
       r'$N$: number of molecules; $m$: mass of one molecule \quad 1\\$\overline{c^2}$: mean square speed of the molecules (mean of the squares of the speeds) \quad 1', '1+1'),
     P(1, 2, r'證明 $p=\frac{1}{3}\rho\overline{c^2}$，其中 $\rho$ 是氣體的密度。', r'Show that $p=\frac{1}{3}\rho\overline{c^2}$, where $\rho$ is the density of the gas.',
       r'$Nm$ 是氣體的總質量，$\rho=\dfrac{Nm}{V}$，所以 $p=\dfrac{1}{3}\dfrac{Nm}{V}\overline{c^2}=\frac{1}{3}\rho\overline{c^2}$ \quad 1',
       r'$Nm$ is the total mass of the gas, $\rho=\dfrac{Nm}{V}$, so $p=\dfrac{1}{3}\dfrac{Nm}{V}\overline{c^2}=\frac{1}{3}\rho\overline{c^2}$ \quad 1', '1'),
     P(2, 3, r'在 0 °C 及 $1.01\times10^5$ Pa 下，氫氣的密度為 0.0899 kg m$^{-3}$。求氫分子的方均根速率。', r'At 0 °C and $1.01\times10^5$ Pa, the density of hydrogen is 0.0899 kg m$^{-3}$. Find the r.m.s. speed of the hydrogen molecules.',
       r'$c_{\text{rms}}=\sqrt{\dfrac{3p}{\rho}}=\sqrt{\dfrac{3(1.01\times10^5)}{0.0899}}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % sf(c3),
       r'$c_{\text{rms}}=\sqrt{\dfrac{3p}{\rho}}=\sqrt{\dfrac{3(1.01\times10^5)}{0.0899}}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % sf(c3), '1M+1A')]))

# KSQ4 中：立方體推導
Q.append(sq(2,
    r'一個邊長為 $L$ 的立方體容器內有一個質量為 $m$ 的氣體分子，以速率 $u$ 沿垂直於面 A 的方向在面 A 與對面之間來回運動，如圖所示。所有碰撞都是彈性的。',
    r'A cubical container of side $L$ contains one gas molecule of mass $m$, which moves to and fro between face A and the opposite face with speed $u$, perpendicular to face A, as shown. All collisions are elastic.',
    [P(1, 1, r'寫出分子每次撞擊面 A 時動量改變的大小。', r'Write down the magnitude of the change in momentum of the molecule each time it hits face A.',
       r'$2mu$ \quad 1', r'$2mu$ \quad 1', '1'),
     P(1, 2, r'分子連續兩次撞擊面 A 相隔多少時間？', r'What is the time between two successive collisions of the molecule with face A?',
       r'$\dfrac{2L}{u}$ \quad 1', r'$\dfrac{2L}{u}$ \quad 1', '1'),
     P(2, 3, r'證明分子對面 A 施加的平均作用力為 $\dfrac{mu^2}{L}$。', r'Show that the average force exerted by the molecule on face A is $\dfrac{mu^2}{L}$.',
       r'平均作用力 $=\dfrac{\text{動量改變}}{\text{時間}}$ \quad 1M\\$=\dfrac{2mu}{2L/u}=\dfrac{mu^2}{L}$ \quad 1',
       r'Average force $=\dfrac{\text{momentum change}}{\text{time}}$ \quad 1M\\$=\dfrac{2mu}{2L/u}=\dfrac{mu^2}{L}$ \quad 1', '1M+1'),
     P(1, 2, r'若容器內有 $N$ 個分子向各方向作無規運動，解釋為何公式 $pV=\frac{1}{3}Nm\overline{c^2}$ 中有因數 $\frac{1}{3}$。', r'If the container holds $N$ molecules moving randomly in all directions, explain why the factor $\frac{1}{3}$ appears in $pV=\frac{1}{3}Nm\overline{c^2}$.',
       r'分子向各方向運動的機會均等，速率平方的平均值平均分配在三個互相垂直的方向，垂直於面 A 的分量只佔 $\frac{1}{3}$（$\overline{u^2}=\frac{1}{3}\overline{c^2}$）。 \quad 1',
       r'The motion is equally likely in all directions, so the mean square speed is shared equally among three perpendicular directions; the component perpendicular to face A is only $\frac{1}{3}$ of it ($\overline{u^2}=\frac{1}{3}\overline{c^2}$). \quad 1', '1')],
    **figs(cube)))

# KSQ5 中：雙層玻璃內的氪氣
n5, V5, T5, M5 = 0.10, 3.0e-3, 293, 0.084
p5 = n5 * R * T5 / V5
c5 = math.sqrt(3 * p5 * V5 / (n5 * M5))
Q.append(sq(2,
    r'一塊雙層玻璃窗的兩層玻璃之間封有 8.4 g 氪氣，氣體的體積為 3.0 L，溫度為 20 °C。氪是單原子氣體。（一摩爾氪的質量 = 84 g）' + GIVEN_ZH,
    r'The gap between the two panes of a double-glazed window is sealed with 8.4 g of krypton. The gas has a volume of 3.0 L and a temperature of 20 °C. Krypton is a monatomic gas. (Mass of one mole of krypton = 84 g) ' + GIVEN_EN,
    [P(2, 3, r'求氪氣的壓強。', r'Find the pressure of the krypton.',
       r'$n=\dfrac{8.4}{84}=0.10$ mol；$p=\dfrac{nRT}{V}=\dfrac{(0.10)(8.31)(293)}{3.0\times10^{-3}}$ \quad 1M\\$=%s$ Pa \quad 1A' % sci(p5),
       r'$n=\dfrac{8.4}{84}=0.10$ mol; $p=\dfrac{nRT}{V}=\dfrac{(0.10)(8.31)(293)}{3.0\times10^{-3}}$ \quad 1M\\$=%s$ Pa \quad 1A' % sci(p5), '1M+1A'),
     P(2, 3, r'利用 $pV=\frac{1}{3}Nm\overline{c^2}$，求氪原子的方均根速率。', r'Using $pV=\frac{1}{3}Nm\overline{c^2}$, find the r.m.s. speed of the krypton atoms.',
       r'$Nm=8.4\times10^{-3}$ kg；$\overline{c^2}=\dfrac{3pV}{Nm}=\dfrac{3(%s)(3.0\times10^{-3})}{8.4\times10^{-3}}$ \quad 1M\\$c_{\text{rms}}=%s$ m s$^{-1}$ \quad 1A' % (sci(p5), sf(c5)),
       r'$Nm=8.4\times10^{-3}$ kg; $\overline{c^2}=\dfrac{3pV}{Nm}=\dfrac{3(%s)(3.0\times10^{-3})}{8.4\times10^{-3}}$ \quad 1M\\$c_{\text{rms}}=%s$ m s$^{-1}$ \quad 1A' % (sci(p5), sf(c5)), '1M+1A'),
     P(1, 2, r'求所有氪原子的總動能。', r'Find the total kinetic energy of all the krypton atoms.',
       r'$\frac{3}{2}pV=\frac{3}{2}nRT=%s$ J \quad 1A' % sf(1.5 * n5 * R * T5),
       r'$\frac{3}{2}pV=\frac{3}{2}nRT=%s$ J \quad 1A' % sf(1.5 * n5 * R * T5), '1A')]))

# KSQ6 中：c² 對 T 的線圖
M6 = 0.040
k6 = 3 * R / M6
Td = [100, 200, 300, 400, 500]


def g6(L):
    return graph((0, 500, 50), (0, 3.5, 0.25), '$T$ / K', r'$\overline{c^2}$ / $10^5$ m$^2$ s$^{-2}$',
                 lambda X, Y: r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (X(0), Y(0), X(500), Y(k6 * 500 / 1e5))
                 + ''.join(r'\fill (%.3f,%.3f) circle (1.6pt);' % (X(t_), Y(k6 * t_ / 1e5)) for t_ in Td),
                 s=0.4, xt=2, yt=2, yfmt='%.1f')


slope6 = k6
Q.append(sq(2,
    r'一名學生利用電腦模擬，求得某種單原子氣體在不同絕對溫度 $T$ 時分子的方均速率 $\overline{c^2}$，並繪出下圖。' + GIVEN_ZH,
    r'Using a computer simulation, a student finds the mean square speed $\overline{c^2}$ of the atoms of a monatomic gas at different absolute temperatures $T$ and plots the graph below. ' + GIVEN_EN,
    [P(1, 2, r'解釋為何線圖是一條通過原點的直線。', r'Explain why the graph is a straight line through the origin.',
       r'$\frac{1}{2}m\overline{c^2}=\dfrac{3RT}{2N_A}$，所以 $\overline{c^2}\propto T$。 \quad 1', r'$\frac{1}{2}m\overline{c^2}=\dfrac{3RT}{2N_A}$, so $\overline{c^2}\propto T$. \quad 1', '1'),
     P(2, 3, r'求線圖的斜率。', r'Find the slope of the graph.',
       r'斜率 $=\dfrac{%s\times10^5}{500}$ \quad 1M\\$=%s$ m$^2$ s$^{-2}$ K$^{-1}$（容許 600–650） \quad 1A' % (sf(k6 * 500 / 1e5), sf(slope6)),
       r'Slope $=\dfrac{%s\times10^5}{500}$ \quad 1M\\$=%s$ m$^2$ s$^{-2}$ K$^{-1}$ (accept 600–650) \quad 1A' % (sf(k6 * 500 / 1e5), sf(slope6)), '1M+1A'),
     P(2, 3, r'已知斜率 $=\dfrac{3R}{M}$（$M$ 為一摩爾氣體的質量），求 $M$，並由下列氣體中選出這種氣體：氦（4 g）、氖（20 g）、氬（40 g）、氪（84 g）。', r'Given that the slope $=\dfrac{3R}{M}$ (where $M$ is the mass of one mole of the gas), find $M$ and identify the gas from: helium (4 g), neon (20 g), argon (40 g), krypton (84 g).',
       r'$M=\dfrac{3(8.31)}{%s}=%s$ kg \quad 1M\\這種氣體是氬。 \quad 1A' % (sf(slope6), sf(3 * R / slope6, 2)),
       r'$M=\dfrac{3(8.31)}{%s}=%s$ kg \quad 1M\\The gas is argon. \quad 1A' % (sf(slope6), sf(3 * R / slope6, 2)), '1M+1A')],
    fig=g6('zh')))

# KSQ7 中：He 與 O2 在 27 °C
e300 = ek(300)
cHe = crms(300, 0.004)
Q.append(sq(2,
    r'一個氦氣球及一瓶氧氣存放在同一個 27 °C 的房間內。（一摩爾氦的質量 = 4.0 g，一摩爾氧的質量 = 32 g）' + GIVEN_ZH,
    r'A helium balloon and a bottle of oxygen are kept in the same room at 27 °C. (Mass of one mole of helium = 4.0 g, mass of one mole of oxygen = 32 g) ' + GIVEN_EN,
    [P(2, 3, r'求氦原子的平均動能。', r'Find the average kinetic energy of the helium atoms.',
       r'$E_K=\dfrac{3(8.31)(300)}{2(6.02\times10^{23})}$ \quad 1M\\$=%s$ J \quad 1A' % sci(e300),
       r'$E_K=\dfrac{3(8.31)(300)}{2(6.02\times10^{23})}$ \quad 1M\\$=%s$ J \quad 1A' % sci(e300), '1M+1A'),
     P(2, 3, r'求氦原子的方均根速率。', r'Find the r.m.s. speed of the helium atoms.',
       r'$c_{\text{rms}}=\sqrt{\dfrac{3(8.31)(300)}{4.0\times10^{-3}}}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % sf(cHe),
       r'$c_{\text{rms}}=\sqrt{\dfrac{3(8.31)(300)}{4.0\times10^{-3}}}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % sf(cHe), '1M+1A'),
     P(1, 2, r'不用再代入數據，寫出氧分子的方均根速率。', r'Without substituting values again, write down the r.m.s. speed of the oxygen molecules.',
       r'$c\propto\dfrac{1}{\sqrt{M}}$：$\dfrac{%s}{\sqrt{8}}=%s$ m s$^{-1}$ \quad 1A' % (sf(cHe, 4), sf(cHe / math.sqrt(8))),
       r'$c\propto\dfrac{1}{\sqrt{M}}$: $\dfrac{%s}{\sqrt{8}}=%s$ m s$^{-1}$ \quad 1A' % (sf(cHe, 4), sf(cHe / math.sqrt(8))), '1A')]))

# KSQ8 中：籃球內空氣
V8, p8b, T8b = 7.1e-3, 1.6e5, 293
n8b = p8b * V8 / (R * T8b)
Q.append(sq(2,
    r'一個籃球內空氣的體積為 7.1 L，壓強為 $1.6\times10^5$ Pa，溫度為 20 °C。把空氣當作理想氣體。' + GIVEN_ZH,
    r'The air in a basketball has a volume of 7.1 L, a pressure of $1.6\times10^5$ Pa and a temperature of 20 °C. Treat the air as an ideal gas. ' + GIVEN_EN,
    [P(2, 3, r'求籃球內空氣的摩爾數。', r'Find the number of moles of air in the basketball.',
       r'$n=\dfrac{pV}{RT}=\dfrac{(1.6\times10^5)(7.1\times10^{-3})}{(8.31)(293)}$ \quad 1M\\$=%s$ mol \quad 1A' % sf(n8b),
       r'$n=\dfrac{pV}{RT}=\dfrac{(1.6\times10^5)(7.1\times10^{-3})}{(8.31)(293)}$ \quad 1M\\$=%s$ mol \quad 1A' % sf(n8b), '1M+1A'),
     P(2, 3, r'求籃球內所有空氣分子的總動能。', r'Find the total kinetic energy of all the air molecules in the basketball.',
       r'總動能 $=\frac{3}{2}pV=\frac{3}{2}(1.6\times10^5)(7.1\times10^{-3})$ \quad 1M\\$=%s$ J \quad 1A' % sf(1.5 * p8b * V8),
       r'Total KE $=\frac{3}{2}pV=\frac{3}{2}(1.6\times10^5)(7.1\times10^{-3})$ \quad 1M\\$=%s$ J \quad 1A' % sf(1.5 * p8b * V8), '1M+1A'),
     P(1, 2, r'求籃球內空氣分子的數目。', r'Find the number of air molecules in the basketball.',
       r'$N=nN_A=%s\times6.02\times10^{23}=%s$ \quad 1A' % (sf(n8b), sci(n8b * NA)),
       r'$N=nN_A=%s\times6.02\times10^{23}=%s$ \quad 1A' % (sf(n8b), sci(n8b * NA)), '1A')]))

# KSQ9 難：p–V 圖 A→B→C
pA, VA, TA, cA = 3.0, 1.0, 300, 480
pB, VB = 1.0, 3.0
pC, VC = 2.0, 3.0
TB = TA * pB * VB / (pA * VA)
TC = TA * pC * VC / (pA * VA)
cC = cA * math.sqrt(TC / TA)


def g9(L):
    return graph((0, 3.5, 0.5), (0, 3.5, 0.5), '$V$ / L', r'$p$ / $10^5$ Pa',
                 lambda X, Y: curve(X, Y, lambda v_: 3.0 / v_, 1.0, 3.0)
                 + r'\draw[thick,%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (AR, X(1.95), Y(3.0 / 1.95), X(2.0), Y(1.5))
                 + r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (X(3.0), Y(1.0), X(3.0), Y(2.0))
                 + r'\draw[thick,%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (AR, X(3.0), Y(1.0), X(3.0), Y(1.6))
                 + dot(X, Y, VA, pA, 'A', 'above right') + dot(X, Y, VB, pB, 'B', 'below right') + dot(X, Y, VC, pC, 'C', 'above right'),
                 s=0.6, xt=2, yt=2, xfmt='%.1f', yfmt='%.1f')


Q.append(sq(3,
    r'一定質量的理想氣體由狀態 A 在定溫下改變至狀態 B，再在定容下改變至狀態 C，如 $p$–$V$ 線圖所示。在狀態 A 時，氣體的溫度為 300 K，分子的方均根速率為 480 m s$^{-1}$。',
    r'A fixed mass of ideal gas changes from state A to state B at constant temperature, and then from B to state C at constant volume, as shown in the $p$–$V$ graph. In state A the temperature of the gas is 300 K and the r.m.s. speed of the molecules is 480 m s$^{-1}$.',
    [P(2, 3, r'求氣體在狀態 B 及狀態 C 時的溫度。', r'Find the temperature of the gas in state B and in state C.',
       r'$T_B=300$ K（定溫） \quad 1A\\$T_C=300\times\dfrac{2.0}{1.0}=%s$ K \quad 1A' % sf(TC),
       r'$T_B=300$ K (constant temperature) \quad 1A\\$T_C=300\times\dfrac{2.0}{1.0}=%s$ K \quad 1A' % sf(TC), '1A+1A'),
     P(2, 3, r'求分子在狀態 C 時的方均根速率。', r'Find the r.m.s. speed of the molecules in state C.',
       r'$c_{\text{rms}}\propto\sqrt{T}$：$480\times\sqrt{\dfrac{%s}{300}}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % (sf(TC), sf(cC)),
       r'$c_{\text{rms}}\propto\sqrt{T}$: $480\times\sqrt{\dfrac{%s}{300}}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % (sf(TC), sf(cC)), '1M+1A'),
     P(2, 3, r'以分子運動論解釋為何由 A 至 B 氣體的壓強下降。', r'Use the kinetic theory to explain why the pressure of the gas falls from A to B.',
       r'溫度不變，分子平均速率及每次撞擊的動量改變不變。 \quad 1\\體積增加，數密度減少，每秒撞擊器壁單位面積的分子數目減少，所以壓強下降。 \quad 1',
       r'The temperature is constant, so the average speed and momentum change per collision are unchanged. \quad 1\\The volume increases, so the number density falls and fewer molecules hit unit area of the wall per second; the pressure falls. \quad 1', '1+1')],
    fig=g9('zh')))
assert TB == 300

# KSQ10 難：抽走 1/4 分子再加熱
T10 = 300 / 0.75
Q.append(sq(3,
    r'一個剛性密封容器內有 $N$ 個理想氣體分子，溫度為 300 K，壓強為 $p$。把四分之一的分子抽走，然後把餘下的氣體加熱，直至壓強回復至 $p$。',
    r'A rigid sealed container holds $N$ molecules of an ideal gas at 300 K and pressure $p$. One quarter of the molecules are removed, and the remaining gas is then heated until the pressure returns to $p$.',
    [P(2, 3, r'求氣體最後的溫度。', r'Find the final temperature of the gas.',
       r'$p\propto NT$（$V$ 不變）：$N\times300=\frac{3}{4}N\times T$ \quad 1M\\$T=%s$ K \quad 1A' % sf(T10),
       r'$p\propto NT$ ($V$ constant): $N\times300=\frac{3}{4}N\times T$ \quad 1M\\$T=%s$ K \quad 1A' % sf(T10), '1M+1A'),
     P(1, 2, r'求分子最後的方均根速率與最初的比。', r'Find the ratio of the final r.m.s. speed of the molecules to the initial r.m.s. speed.',
       r'$\sqrt{\dfrac{400}{300}}=%s$ \quad 1A' % sf(math.sqrt(4 / 3)), r'$\sqrt{\dfrac{400}{300}}=%s$ \quad 1A' % sf(math.sqrt(4 / 3)), '1A'),
     P(2, 3, r'比較容器內所有分子最後的總動能與最初的總動能。解釋你的答案。', r'Compare the final total kinetic energy of all the molecules in the container with the initial total kinetic energy. Explain your answer.',
       r'相同。 \quad 1\\總動能 $=\frac{3}{2}pV$，$p$ 及 $V$ 都與最初相同（或：分子數目變為 $\frac{3}{4}$，每個分子的平均動能變為 $\frac{4}{3}$ 倍）。 \quad 1',
       r'The same. \quad 1\\Total KE $=\frac{3}{2}pV$, and $p$ and $V$ are both the same as at first (or: the number of molecules becomes $\frac{3}{4}$ and the average KE per molecule becomes $\frac{4}{3}$ times). \quad 1', '1+1')]))

# =====================================================================
# kinetic：S（7）
# =====================================================================
e373 = ek(373)
Q.append(s(1, 2, 3,
    r'求 100 °C 時水蒸氣分子的平均動能。把水蒸氣當作理想氣體。' + GIVEN_ZH,
    r'Find the average kinetic energy of water vapour molecules at 100 °C. Treat the water vapour as an ideal gas. ' + GIVEN_EN,
    r'$E_K=\dfrac{3RT}{2N_A}=\dfrac{3(8.31)(373)}{2(6.02\times10^{23})}$ \quad 1M\\$=%s$ J \quad 1A' % sci(e373),
    r'$E_K=\dfrac{3RT}{2N_A}=\dfrac{3(8.31)(373)}{2(6.02\times10^{23})}$ \quad 1M\\$=%s$ J \quad 1A' % sci(e373)))

Q.append(s(1, 2, 3,
    r'一個容器內盛有氫氣和氧氣的混合物，溫度均勻。一摩爾氫的質量 = 2 g，一摩爾氧的質量 = 32 g。求氫分子的方均根速率與氧分子的方均根速率之比。',
    r'A container holds a mixture of hydrogen and oxygen at a uniform temperature. Mass of one mole of hydrogen = 2 g, mass of one mole of oxygen = 32 g. Find the ratio of the r.m.s. speed of the hydrogen molecules to that of the oxygen molecules.',
    r'溫度相同，$c_{\text{rms}}\propto\dfrac{1}{\sqrt{M}}$ \quad 1M\\比 $=\sqrt{\dfrac{32}{2}}=4$ \quad 1A',
    r'Same temperature, so $c_{\text{rms}}\propto\dfrac{1}{\sqrt{M}}$ \quad 1M\\Ratio $=\sqrt{\dfrac{32}{2}}=4$ \quad 1A'))

cco2 = crms(293, 0.044)
Q.append(s(2, 2, 3,
    r'求 20 °C 時二氧化碳分子的方均根速率。（一摩爾二氧化碳的質量 = 44 g，$R=8.31$ J mol$^{-1}$ K$^{-1}$）',
    r'Find the r.m.s. speed of carbon dioxide molecules at 20 °C. (Mass of one mole of carbon dioxide = 44 g, $R=8.31$ J mol$^{-1}$ K$^{-1}$)',
    r'$c_{\text{rms}}=\sqrt{\dfrac{3RT}{M}}=\sqrt{\dfrac{3(8.31)(293)}{44\times10^{-3}}}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % sf(cco2),
    r'$c_{\text{rms}}=\sqrt{\dfrac{3RT}{M}}=\sqrt{\dfrac{3(8.31)(293)}{44\times10^{-3}}}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % sf(cco2)))

T4 = 600 ** 2 * 0.028 / (3 * R)
Q.append(s(2, 2, 3,
    r'在甚麼溫度（以 °C 表示）時，氮分子的方均根速率為 600 m s$^{-1}$？（一摩爾氮的質量 = 28 g，$R=8.31$ J mol$^{-1}$ K$^{-1}$）',
    r'At what temperature (in °C) is the r.m.s. speed of nitrogen molecules 600 m s$^{-1}$? (Mass of one mole of nitrogen = 28 g, $R=8.31$ J mol$^{-1}$ K$^{-1}$)',
    r'$T=\dfrac{Mc_{\text{rms}}^2}{3R}=\dfrac{(0.028)(600)^2}{3(8.31)}=%s$ K \quad 1M\\$=%s$ °C \quad 1A' % (sf(T4), sf(T4 - 273)),
    r'$T=\dfrac{Mc_{\text{rms}}^2}{3R}=\dfrac{(0.028)(600)^2}{3(8.31)}=%s$ K \quad 1M\\$=%s$ °C \quad 1A' % (sf(T4), sf(T4 - 273))))

pAr = 1.78 * 413 ** 2 / 3
Q.append(s(2, 2, 3,
    r'某溫度下，氬氣的密度為 1.78 kg m$^{-3}$，氬原子的方均根速率為 413 m s$^{-1}$。求氬氣的壓強。',
    r'At a certain temperature, argon has a density of 1.78 kg m$^{-3}$ and its atoms have an r.m.s. speed of 413 m s$^{-1}$. Find the pressure of the argon.',
    r'$p=\frac{1}{3}\rho\overline{c^2}=\frac{1}{3}(1.78)(413)^2$ \quad 1M\\$=%s$ Pa \quad 1A' % sci(pAr),
    r'$p=\frac{1}{3}\rho\overline{c^2}=\frac{1}{3}(1.78)(413)^2$ \quad 1M\\$=%s$ Pa \quad 1A' % sci(pAr)))

Nhe = 3 * 1.1e5 * 4.0e-3 / (6.64e-27 * 1350 ** 2)
Q.append(s(2, 3, 4,
    r'一個氦氣球內氦氣的體積為 4.0 L，壓強為 $1.1\times10^5$ Pa，氦原子的方均根速率為 1350 m s$^{-1}$。每個氦原子的質量為 $6.64\times10^{-27}$ kg。求氣球內氦原子的數目。',
    r'The helium in a balloon has a volume of 4.0 L and a pressure of $1.1\times10^5$ Pa; the r.m.s. speed of the helium atoms is 1350 m s$^{-1}$. Each helium atom has a mass of $6.64\times10^{-27}$ kg. Find the number of helium atoms in the balloon.',
    r'$N=\dfrac{3pV}{m\overline{c^2}}$ \quad 1M\\$=\dfrac{3(1.1\times10^5)(4.0\times10^{-3})}{(6.64\times10^{-27})(1350)^2}$ \quad 1M\\$=%s$ \quad 1A' % sci(Nhe),
    r'$N=\dfrac{3pV}{m\overline{c^2}}$ \quad 1M\\$=\dfrac{3(1.1\times10^5)(4.0\times10^{-3})}{(6.64\times10^{-27})(1350)^2}$ \quad 1M\\$=%s$ \quad 1A' % sci(Nhe)))

r7 = (500 / 400) ** 2
Q.append(s(3, 3, 4,
    r'一個剛性密封容器內氣體的壓強為 $1.0\times10^5$ Pa，溫度為 27 °C，分子的方均根速率為 400 m s$^{-1}$。氣體被加熱至分子的方均根速率變為 500 m s$^{-1}$。求氣體新的壓強及新的溫度（以 °C 表示）。',
    r'The gas in a rigid sealed container has a pressure of $1.0\times10^5$ Pa and a temperature of 27 °C, and the r.m.s. speed of its molecules is 400 m s$^{-1}$. The gas is heated until the r.m.s. speed becomes 500 m s$^{-1}$. Find the new pressure and the new temperature (in °C) of the gas.',
    r'$p\propto\overline{c^2}$（$N$、$m$、$V$ 不變）：$p=(1.0\times10^5)\left(\dfrac{500}{400}\right)^2=%s$ Pa \quad 1M+1A\\$T\propto\overline{c^2}$：$T=300\times\left(\dfrac{500}{400}\right)^2=%s$ K $=%s$ °C \quad 1A' % (sci(1e5 * r7), sf(300 * r7), sf(300 * r7 - 273)),
    r'$p\propto\overline{c^2}$ ($N$, $m$, $V$ constant): $p=(1.0\times10^5)\left(\dfrac{500}{400}\right)^2=%s$ Pa \quad 1M+1A\\$T\propto\overline{c^2}$: $T=300\times\left(\dfrac{500}{400}\right)^2=%s$ K $=%s$ °C \quad 1A' % (sci(1e5 * r7), sf(300 * r7), sf(300 * r7 - 273))))


# ---------------- 自我檢查 ----------------
def _selfcheck():
    from collections import Counter
    assert _li[0] == 50, _li[0]
    for opts, cor, let in CHECK:
        assert opts['ABCD'.index(let)] == cor, (opts, cor, let)
        assert len(set(opts)) == 4, opts
    for q in Q:
        if q['kind'] == 'MC':
            for k in ('opts', 'opts_zh', 'opts_en'):
                if k in q:
                    assert len(set(q[k])) == 4, q[k]
        if q['kind'] == 'SQ':
            assert 2 <= len(q['parts']) <= 4
            assert 2 <= sum(p_['marks'] for p_ in q['parts']) <= 8
        if q['kind'] == 'S':
            assert 2 <= q['marks'] <= 3
    cnt = Counter((q['topic'], q['kind']) for q in Q)
    want = {('explain', 'MC'): 33, ('explain', 'SQ'): 20, ('explain', 'S'): 13,
            ('kinetic', 'MC'): 17, ('kinetic', 'SQ'): 10, ('kinetic', 'S'): 7}
    assert dict(cnt) == want, cnt
    dc = Counter(q['diff'] for q in Q)
    assert 25 <= dc[1] <= 35 and 45 <= dc[2] <= 55 and 15 <= dc[3] <= 25, dc
    return cnt, dc, Counter(q['answer'] for q in Q if q['kind'] == 'MC')


_SC = _selfcheck()
if __name__ == '__main__':
    print(_SC)
