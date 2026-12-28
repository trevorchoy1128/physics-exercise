# B9 新題 批次 B9-b6：角速度與周期（kin）＋ 水平圓周運動（horiz）＋ 垂直圓周運動（vert）
# 焦點：生活應用（遊樂設施、單車轉彎、單車齒輪）綜合題。
import math
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
from figlib import thermometer, bulb  # noqa: F401

TOPICS = {
    'kin': {'zh': '角速度與周期', 'en': 'Angular speed and period'},
    'horiz': {'zh': '水平圓周運動', 'en': 'Horizontal circular motion'},
    'vert': {'zh': '垂直圓周運動', 'en': 'Vertical circular motion'},
}
T = 'kin'
G = 9.81
PI = math.pi
GZ = r'取 $g=9.81$ m s$^{-2}$。'
GE = r'Take $g=9.81$ m s$^{-2}$.'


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
    s = '%.*f' % (max(d, 0), v)
    if s.startswith('-'):
        s = '$-$' + s[1:]
    return s


def sci(x, n=3):
    from decimal import Decimal, ROUND_HALF_UP
    e = math.floor(math.log10(abs(x)))
    m = Decimal(repr(x / 10 ** e)).quantize(Decimal(1).scaleb(-(n - 1)), rounding=ROUND_HALF_UP)
    if m >= 10:
        e += 1
        m = Decimal(repr(x / 10 ** e)).quantize(Decimal(1).scaleb(-(n - 1)), rounding=ROUND_HALF_UP)
    return r'%s\times10^{%d}' % ('%.*f' % (n - 1, m), e)


def deg(x):
    return math.degrees(x)


U = {'w': r' rad s$^{-1}$', 'v': r' m s$^{-1}$', 'a': r' m s$^{-2}$', 'N': ' N', 's': ' s', 'm': ' m',
     'deg': r'$^\circ$', 'rpm': '', 'kmh': r' km h$^{-1}$', '': ''}


# ---------------- 圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round,line join=round]'
END = r'\end{tikzpicture}'
ARW = r'-{Stealth[length=2.2mm]}'


def figs(fn, *a, **k):
    return {'fig_zh': fn('zh', *a, **k), 'fig_en': fn('en', *a, **k)}


def tx(L, zh, en):
    return zh if L == 'zh' else en


def farrow(x, y, dx, dy, lab='', pos='right'):
    s = r'\draw[thick,%s] (%.3f,%.3f) -- ++(%.3f,%.3f);' % (ARW, x, y, dx, dy)
    if lab:
        s += r'\node[%s,inner sep=2pt] at (%.3f,%.3f) {%s};' % (pos, x + dx, y + dy, lab)
    return s


def rot_arrow(x, y, r, a0=20, a1=80, ccw=True):
    """圓弧旋轉箭咀。"""
    if ccw:
        return r'\draw[%s] ([shift={(%.3f:%.3f)}]%.3f,%.3f) arc[start angle=%.1f,end angle=%.1f,radius=%.3f];' % (ARW, a0, r, x, y, a0, a1, r)
    return r'\draw[%s] ([shift={(%.3f:%.3f)}]%.3f,%.3f) arc[start angle=%.1f,end angle=%.1f,radius=%.3f];' % (ARW, a1, r, x, y, a1, a0, r)


def table(rows, cw=1.5, hw=3.0, rh=0.62):
    """數據表（TikZ）。rows=[(表頭, [值...]), ...]"""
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


def fig_drive(L, rc='', rs='', R=''):
    """單車傳動：前齒盤（連腳踏曲柄）、鏈條、後飛輪及後輪（側視）。"""
    b = PIC
    cx, sx = 4.2, 0.0
    Rc, Rs, Rw = 0.75, 0.32, 2.0
    b += r'\draw[thick] (%.2f,0) circle (%.2f);' % (sx, Rw)
    b += r'\draw[thin,gray] (%.2f,0) circle (%.2f);' % (sx, Rw - 0.12)
    for k in range(12):
        a = math.radians(k * 30)
        b += r'\draw[very thin,gray] (%.3f,%.3f) -- (%.3f,%.3f);' % (sx + Rs * math.cos(a), Rs * math.sin(a), sx + (Rw - 0.12) * math.cos(a), (Rw - 0.12) * math.sin(a))
    b += r'\draw[thick,fill=white] (%.2f,0) circle (%.2f);' % (sx, Rs)
    b += r'\draw[thick,fill=white] (%.2f,0) circle (%.2f);' % (cx, Rc)
    # 鏈條（外公切線）
    d = cx - sx
    ang = math.asin((Rc - Rs) / d)
    for sg in (1, -1):
        p1 = (sx - Rs * math.sin(ang), sg * Rs * math.cos(ang))
        p2 = (cx - Rc * math.sin(ang), sg * Rc * math.cos(ang))
        b += r'\draw[line width=1pt,dashed] (%.3f,%.3f) -- (%.3f,%.3f);' % (p1[0], p1[1], p2[0], p2[1])
    b += r'\fill (%.2f,0) circle (0.05) (%.2f,0) circle (0.05);' % (sx, cx)
    # 曲柄及腳踏
    a = math.radians(-60)
    px, py = cx + 1.25 * math.cos(a), 1.25 * math.sin(a)
    b += r'\draw[line width=2pt] (%.2f,0) -- (%.3f,%.3f);' % (cx, px, py)
    b += r'\draw[thick,fill=gray!40] (%.3f,%.3f) rectangle (%.3f,%.3f);' % (px - 0.3, py - 0.08, px + 0.3, py + 0.08)
    b += r'\node[right] at (%.3f,%.3f) {%s};' % (px + 0.3, py, tx(L, '腳踏', 'pedal'))
    b += rot_arrow(cx, 0, 1.05, 15, 65, True)
    b += r'\node[above] at (%.2f,%.2f) {%s};' % (cx, Rc + 0.4, tx(L, '前齒盤', 'chainring'))
    b += r'\node[above] at (%.2f,%.2f) {%s};' % (sx, Rw + 0.05, tx(L, '後輪', 'rear wheel'))
    b += r'\draw[thin] (%.2f,%.2f) -- (%.2f,%.2f) node[below right,inner sep=1pt] {%s};' % (sx + 0.15, -0.25, 1.1, -1.05, tx(L, '後飛輪', 'rear sprocket'))
    b += r'\draw[thin] (%.2f,%.2f) -- (%.2f,%.2f) node[above,inner sep=1pt] {%s};' % ((sx + cx) / 2 + 0.6, 0.62, (sx + cx) / 2 + 0.9, 1.25, tx(L, '鏈條', 'chain'))
    if rc:
        b += r'\draw[thin] (%.2f,0) -- (%.2f,%.2f);' % (cx, cx + Rc, 0)
        b += r'\node[right,inner sep=2pt] at (%.2f,%.2f) {%s};' % (cx + Rc, 0.0, rc)
    if R:
        b += r'\draw[thin] (%.2f,0) -- (%.2f,%.2f);' % (sx, sx - Rw * 0.7071, Rw * 0.7071)
        b += r'\node[fill=white,inner sep=1pt] at (%.2f,%.2f) {%s};' % (sx - 0.8, 0.85, R)
    if rs:
        b += r'\node[below,inner sep=2pt] at (%.2f,%.2f) {%s};' % (sx - 0.6, -0.35, rs)
    b += r'\draw (-2.3,%.2f) -- (2.3,%.2f);' % (-Rw, -Rw)
    return b + END


def fig_ferris(L, rlab='', marks=('P', 'Q'), ccw=True, n=8):
    """摩天輪（側視）：輪、車廂、支架、地面。marks：最高點及最低點標籤。"""
    R = 1.9
    b = PIC
    b += r'\draw[thick] (0,0) circle (%.2f);' % R
    for k in range(n):
        a = math.radians(90 + k * 360 / n)
        b += r'\draw[thin,gray] (0,0) -- (%.3f,%.3f);' % (R * math.cos(a), R * math.sin(a))
        b += r'\draw[fill=white] (%.3f,%.3f) rectangle (%.3f,%.3f);' % (R * math.cos(a) - 0.17, R * math.sin(a) - 0.32, R * math.cos(a) + 0.17, R * math.sin(a) - 0.04)
    b += r'\draw[thick] (0,0) -- (-1.1,-2.75) (0,0) -- (1.1,-2.75); \draw (-2.6,-2.75) -- (2.6,-2.75);'
    b += r'\fill (0,0) circle (0.06); \node[above left,inner sep=2pt] at (0,0) {O};'
    if marks:
        b += r'\node[right,inner sep=3pt] at (0.17,%.2f) {%s};' % (R - 0.15, marks[0])
        b += r'\node[right,inner sep=3pt] at (0.17,%.2f) {%s};' % (-R - 0.15, marks[1])
    if rlab:
        a = math.radians(30)
        b += r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (0,0) -- (%.3f,%.3f);' % (R * math.cos(a), R * math.sin(a))
        b += r'\node[below right,inner sep=1pt] at (%.3f,%.3f) {%s};' % (R * math.cos(a) * 0.55, R * math.sin(a) * 0.55, rlab)
    b += rot_arrow(0, 0, R + 0.35, 100, 150, ccw)
    return b + END


def fig_top(L, pts, ccw=True, Rdisc=2.0, lab_disc=None, wtxt=''):
    """俯視圖：轉盤，O 為轉軸。pts=[(名, 半徑比例, 角度deg, 半徑文字)]"""
    b = PIC + r'\draw[thick] (0,0) circle (%.2f);' % Rdisc
    angs = sorted(a_[2] % 360 for a_ in pts)
    gaps = [((angs[(i + 1) % len(angs)] - angs[i]) % 360 or 360, angs[i]) for i in range(len(angs))]
    g_, a0_ = max(gaps)
    oa = math.radians(a0_ + g_ / 2)
    b += r'\fill (0,0) circle (0.05); \node at (%.3f,%.3f) {O};' % (0.3 * math.cos(oa), 0.3 * math.sin(oa))
    for name, fr, ang, rt in pts:
        a = math.radians(ang)
        x, y = fr * Rdisc * math.cos(a), fr * Rdisc * math.sin(a)
        b += r'\fill (%.3f,%.3f) circle (0.07);' % (x, y)
        b += r'\node[%s,inner sep=3pt] at (%.3f,%.3f) {%s};' % ('above' if math.sin(a) >= 0 else 'below', x, y, name)
        if rt:
            b += r'\draw[thin] (0,0) -- (%.3f,%.3f);' % (x, y)
            sg = 1 if math.cos(a) >= 0 else -1
            b += r'\node[inner sep=1pt,font=\footnotesize] at (%.3f,%.3f) {%s};' % (x * 0.55 - sg * 0.3 * math.sin(a), y * 0.55 + sg * 0.3 * math.cos(a), rt)
    b += rot_arrow(0, 0, Rdisc + 0.3, 30, 75, ccw)
    if wtxt:
        b += r'\node[right] at (%.2f,%.2f) {%s};' % (Rdisc * 0.55, Rdisc + 0.55, wtxt)
    if lab_disc:
        b += r'\node[below] at (0,%.2f) {%s};' % (-Rdisc - 0.1, lab_disc)
    return b + END


def fig_lean(L, th=20, labels=True):
    """單車轉彎正視圖：單車連車手向圓心（左方）傾斜，畫 R（正向反作用力）、f（摩擦力）、W（重量）。"""
    b = PIC
    t = math.radians(th)
    b += r'\draw[thick] (-3.2,0) -- (2.4,0);'
    for k in range(14):
        b += r'\draw[thin] (%.2f,0) -- ++(-0.18,-0.18);' % (-3.0 + k * 0.4)
    H = 3.2
    ux, uy = -math.sin(t), math.cos(t)
    b += r'\draw[line width=3pt,gray!70] (0,0) -- (%.3f,%.3f);' % (ux * 1.25, uy * 1.25)
    b += r'\draw[line width=1.5pt] (%.3f,%.3f) -- (%.3f,%.3f);' % (ux * 1.25, uy * 1.25, ux * 2.85, uy * 2.85)
    b += r'\draw[thick,fill=white] (%.3f,%.3f) circle (0.2);' % (ux * 3.05, uy * 3.05)
    gx, gy = ux * 1.98, uy * 1.98
    b += r'\fill (%.3f,%.3f) circle (0.06); \node[right,inner sep=3pt] at (%.3f,%.3f) {G};' % (gx, gy, gx + 0.03, gy + 0.08)
    b += r'\draw[dashed,gray] (0,1.55) -- (0,2.9);'
    b += r'\draw (0,1.0) arc[start angle=90,end angle=%.2f,radius=1.0];' % (90 + th)
    b += r'\node at (%.3f,%.3f) {$\theta$};' % (-1.35 * math.sin(t / 2), 1.35 * math.cos(t / 2))
    if labels:
        b += farrow(0, 0, 0, 1.5, r'$R$', 'right')
        b += farrow(0, 0.0, -1.4, 0, r'$f$', 'above')
        wl = min(1.0, gy - 0.75)
        b += farrow(gx, gy, 0, -wl, r'$W$', 'left')
    b += r'\draw[%s] (-2.0,3.1) -- (-3.0,3.1); \node[above] at (-2.5,3.1) {%s};' % (ARW, tx(L, '往圓心', 'to centre'))
    return b + END


def fig_bank(L, th=35, lab=r'$\theta$', what='car'):
    """傾斜彎道橫切面（正視），圓心在左方。"""
    t = math.radians(th)
    b = PIC
    Lx = 4.2
    b += r'\fill[gray!20] (0,0) -- (%.3f,0) -- (%.3f,%.3f) -- cycle;' % (Lx, Lx, Lx * math.tan(t))
    b += r'\draw[thick] (0,0) -- (%.3f,%.3f); \draw (0,0) -- (%.3f,0);' % (Lx, Lx * math.tan(t), Lx)
    ra = 0.9 if th >= 20 else 1.4
    b += r'\draw (%.2f,0) arc[start angle=0,end angle=%.2f,radius=%.2f]; \node[right,inner sep=2pt] at (%.3f,%.3f) {%s};' % (ra, th, ra, ra * math.cos(t / 2), ra * math.sin(t / 2), lab)
    # 物件（矩形）貼在斜面
    s0 = 2.4
    x0, y0 = s0 * math.cos(t), s0 * math.sin(t)
    w, h = 1.1, 0.55 if what == 'car' else 0.9
    b += r'\begin{scope}[shift={(%.3f,%.3f)},rotate=%.2f]' % (x0, y0, th)
    if what == 'car':
        b += r'\draw[thick,fill=white] (%.2f,0.12) rectangle (%.2f,0.55); \draw[thick,fill=white] (%.2f,0.55) rectangle (%.2f,0.85);' % (-w / 2, w / 2, -w / 4, w / 4)
        b += r'\draw[fill=black] (%.2f,0.1) circle (0.1) (%.2f,0.1) circle (0.1);' % (-w / 3, w / 3)
    else:
        b += r'\draw[thick] (0,0) -- (0,0.95); \draw[thick,fill=white] (0,1.1) circle (0.15); \draw[line width=2pt,gray] (0,0) -- (0,0.45);'
    b += r'\end{scope}'
    b += r'\draw[%s] (-0.2,2.6) -- (-1.4,2.6); \node[above] at (-0.8,2.6) {%s};' % (ARW, tx(L, '往圓心', 'to centre'))
    return b + END


def fig_chair(L, th=35, arm='', chain='', ang=True):
    """飛椅（側視）：豎直中心柱、水平轉臂、鏈與豎直線成 θ、座椅。"""
    t = math.radians(th)
    b = PIC
    b += r'\draw[thick] (-0.2,-3.0) rectangle (0.2,1.4); \draw (-2.2,-3.0) -- (5.0,-3.0);'
    b += r'\draw[dashdotted,gray] (0,-3.3) -- (0,1.9);'
    b += r'\draw[line width=1.5pt] (0.2,1.2) -- (1.8,1.2);'
    b += r'\fill (1.8,1.2) circle (0.05);'
    Lc = 2.4
    ex, ey = 1.8 + Lc * math.sin(t), 1.2 - Lc * math.cos(t)
    b += r'\draw[thick] (1.8,1.2) -- (%.3f,%.3f);' % (ex, ey)
    b += r'\draw[thick,fill=gray!30] (%.3f,%.3f) rectangle (%.3f,%.3f);' % (ex - 0.25, ey - 0.12, ex + 0.25, ey + 0.05)
    b += r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (ex - 0.25, ey + 0.05, ex - 0.25, ey + 0.4)
    if ang:
        b += r'\draw[dashed,gray] (1.8,1.2) -- (1.8,-1.4);'
        b += r'\draw (1.8,0.35) arc[start angle=270,end angle=%.2f,radius=0.85]; \node at (%.3f,%.3f) {$\theta$};' % (270 + th, 1.8 + 1.1 * math.sin(t / 2), 1.2 - 1.1 * math.cos(t / 2))
    if arm:
        b += r'\node[above] at (1.0,1.2) {%s};' % arm
    if chain:
        b += r'\node[right,inner sep=3pt] at (%.3f,%.3f) {%s};' % ((1.8 + ex) / 2 + 0.05, (1.2 + ey) / 2 + 0.1, chain)
    b += r'\node[left] at (-0.2,0.2) {%s};' % tx(L, '中心柱', 'central pole')
    b += r'\draw[%s] (-0.6,1.75) arc[start angle=180,end angle=330,x radius=0.6,y radius=0.18];' % ARW
    return b + END


def fig_rotor(L, rlab=''):
    """轉筒（豎直切面）：圓筒內壁，乘客貼壁，地板已降下。"""
    b = PIC
    b += r'\draw[line width=1.6pt] (-2.0,-1.6) -- (-2.0,2.0) (2.0,-1.6) -- (2.0,2.0);'
    b += r'\draw[thick] (0,2.2) ellipse (2.0 and 0.3);'
    b += r'\draw[dashdotted,gray] (0,-1.9) -- (0,3.0); \node[above] at (0,3.0) {%s};' % tx(L, '轉軸', 'axis')
    # 乘客（簡化人形）貼右壁
    x = 1.85
    b += r'\draw[thick,fill=white] (%.2f,1.15) circle (0.16);' % (x - 0.05)
    b += r'\draw[line width=2pt] (%.2f,0.95) -- (%.2f,-0.2);' % (x - 0.05, x - 0.05)
    b += r'\draw[thick] (%.2f,0.75) -- (%.2f,0.25) (%.2f,-0.2) -- (%.2f,-1.0);' % (x - 0.05, x - 0.4, x - 0.05, x - 0.15)
    b += r'\draw[dashed] (-1.6,-1.7) -- (1.6,-1.7); \node[below] at (0,-1.7) {%s};' % tx(L, '已降下的地板', 'floor lowered')
    if rlab:
        b += r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (0,1.5) -- (2.0,1.5); \node[above] at (0.85,1.5) {%s};' % rlab
    b += r'\draw[%s] (-1.2,2.75) arc[start angle=200,end angle=320,x radius=1.2,y radius=0.25];' % ARW
    return b + END


def fig_loop(L, rlab='', P='P', Q='Q', side=None, h=None):
    """過山車豎直圓環（側視）。"""
    R = 1.6
    b = PIC
    b += r'\draw[thick] (0,%.2f) circle (%.2f);' % (R, R)
    b += r'\draw[thick] (-4.2,0) -- (2.8,0);'
    if h:
        b += r'\draw[thick] (-4.6,3.4) .. controls (-4.0,0.0) and (-3.0,0.0) .. (-2.2,0);'
        b += r'\draw[dashed] (-4.6,3.4) -- (-5.2,3.4);'
        b += r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (-5.0,0) -- (-5.0,3.4); \node[left] at (-5.0,1.7) {%s};' % h
        b += r'\draw[dashed] (-5.2,0) -- (-4.2,0);'
        b += r'\fill[gray] (-4.6,3.4) circle (0.09);'
    b += r'\fill (0,%.2f) circle (0.07) node[above,inner sep=3pt] {%s};' % (2 * R, P)
    b += r'\fill (0,0) circle (0.07) node[below,inner sep=3pt] {%s};' % Q
    if side:
        b += r'\fill (%.2f,%.2f) circle (0.07) node[right,inner sep=3pt] {%s};' % (R, R, side)
    b += r'\fill (0,%.2f) circle (0.04);' % R
    if rlab:
        b += r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (0,%.2f) -- (%.3f,%.3f);' % (R, -R * 0.7071, R + R * 0.7071)
        b += r'\node[below left,inner sep=1pt] at (%.3f,%.3f) {%s};' % (-R * 0.3, R + R * 0.3, rlab)
    return b + END


def _veh(y0, kind):
    if kind == 'car':
        b = r'\draw[thick,fill=white] (-0.6,%.3f) rectangle (0.6,%.3f); \draw[thick,fill=white] (-0.3,%.3f) rectangle (0.3,%.3f);' % (y0 + 0.12, y0 + 0.5, y0 + 0.5, y0 + 0.8)
        b += r'\draw[fill=black] (-0.38,%.3f) circle (0.12) (0.38,%.3f) circle (0.12);' % (y0 + 0.12, y0 + 0.12)
        return b
    if kind == 'rider':
        b = r'\draw[thick,fill=white] (0,%.3f) circle (0.13);' % (y0 + 0.75)
        b += r'\draw[line width=1.6pt] (0,%.3f) -- (-0.1,%.3f) -- (0.4,%.3f);' % (y0 + 0.62, y0 + 0.12, y0 + 0.1)
        return b
    b = r'\draw[thick] (-0.35,%.3f) circle (0.25) (0.35,%.3f) circle (0.25);' % (y0 + 0.25, y0 + 0.25)
    b += r'\draw[thick] (-0.35,%.3f) -- (0,%.3f) -- (0.35,%.3f) (0,%.3f) -- (0.05,%.3f);' % (y0 + 0.25, y0 + 0.55, y0 + 0.25, y0 + 0.55, y0 + 0.85)
    return b


def fig_road(L, hump=True, rlab='', kind='bike'):
    """路面上的駝峰（hump=True）或凹位（側視），車輛在最高點／最低點。kind：bike／car／rider。"""
    b = PIC
    R = 2.2
    a = math.radians(40)
    if hump:
        cy = -R * math.cos(a)
        b += r'\draw[thick] (-4,0) -- (%.3f,0);' % (-R * math.sin(a))
        b += r'\draw[thick] (%.3f,0) arc[start angle=%.2f,end angle=%.2f,radius=%.2f];' % (-R * math.sin(a), 130, 50, R)
        b += r'\draw[thick] (%.3f,0) -- (4,0);' % (R * math.sin(a))
        top = cy + R
        b += r'\draw[dashed,gray] (0,%.3f) -- (0,%.3f); \fill (0,%.3f) circle (0.04) node[below right,inner sep=1pt] {C};' % (cy, top, cy)
        if rlab:
            b += r'\node[left,inner sep=2pt] at (0,%.3f) {%s};' % ((cy + top) / 2, rlab)
        y0 = top
        b += _veh(y0, kind)
        b += r'\draw[%s] (0.8,%.3f) -- (1.6,%.3f);' % (ARW, y0 + 0.5, y0 + 0.5)
    else:
        cy = R * math.cos(a)
        b += r'\draw[thick] (-4,0) -- (%.3f,0);' % (-R * math.sin(a))
        b += r'\draw[thick] (%.3f,0) arc[start angle=%.2f,end angle=%.2f,radius=%.2f];' % (-R * math.sin(a), 230, 310, R)
        b += r'\draw[thick] (%.3f,0) -- (4,0);' % (R * math.sin(a))
        bot = cy - R
        b += r'\draw[dashed,gray] (0,%.3f) -- (0,%.3f); \fill (0,%.3f) circle (0.04) node[above right,inner sep=1pt] {C};' % (cy, bot + 1.05, cy)
        if rlab:
            b += r'\node[left,inner sep=2pt] at (0,%.3f) {%s};' % ((cy + bot + 1.05) / 2, rlab)
        y0 = bot + 0.03
        b += _veh(y0, kind)
        b += r'\draw[%s] (0.8,%.3f) -- (1.6,%.3f);' % (ARW, 0.35, 0.35)
    return b + END


def fig_pirate(L, arm='', th=60, hlab='', release=True):
    """海盜船（側視）：支點 O、轉臂、船在最低點，虛線為釋放位置。"""
    b = PIC
    Lr = 3.0
    t = math.radians(th)
    b += r'\draw[thick] (-0.15,0) -- (-2.7,-3.9) (0.15,0) -- (2.7,-3.9); \draw (-4.0,-3.9) -- (4.0,-3.9);'
    b += r'\fill (0,0) circle (0.07); \node[above] at (0,0.05) {O};'
    b += r'\draw[line width=1.4pt] (0,0) -- (0,%.2f);' % (-Lr)
    b += r'\draw[thick,fill=gray!25] (-1.0,%.2f) .. controls (-0.6,%.2f) and (0.6,%.2f) .. (1.0,%.2f) -- cycle;' % (-Lr + 0.15, -Lr - 0.45, -Lr - 0.45, -Lr + 0.15)
    ex, ey = -Lr * math.sin(t), -Lr * math.cos(t)
    if release:
        b += r'\draw[dashed] (0,0) -- (%.3f,%.3f);' % (ex, ey)
        b += r'\draw[dashed] (%.3f,%.3f) circle (0.15);' % (ex, ey)
    if release:
        b += r'\draw (0,-0.8) arc[start angle=270,end angle=%.2f,radius=0.8]; \node at (%.3f,%.3f) {%s};' % (270 - th, -1.1 * math.sin(t / 2), -1.1 * math.cos(t / 2), hlab or (r'$%d^\circ$' % th))
    if arm:
        b += r'\node[right] at (0.05,%.2f) {%s};' % (-Lr * 0.55, arm)
    b += r'\node[below] at (0,%.2f) {%s};' % (-Lr - 0.4, tx(L, '最低點', 'lowest point'))
    return b + END


def fig_string(L, rlab='', P='P', Q='Q'):
    """繫繩小球在豎直平面上作圓周運動。"""
    R = 1.5
    b = PIC + r'\draw[dashed] (0,0) circle (%.2f);' % R
    b += r'\fill (0,0) circle (0.05); \node[left] at (0,0) {O};'
    b += r'\draw[thick] (0,0) -- (0,%.2f); \fill (0,%.2f) circle (0.12); \node[above,inner sep=4pt] at (0,%.2f) {%s};' % (R, R, R, P)
    b += r'\fill (0,%.2f) circle (0.12); \node[below,inner sep=4pt] at (0,%.2f) {%s};' % (-R, -R, Q)
    if rlab:
        b += r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (0,0) -- (%.3f,%.3f); \node[below left,inner sep=1pt] at (%.3f,%.3f) {%s};' % (R * 0.866, -R * 0.5, R * 0.45, -R * 0.28, rlab)
    b += rot_arrow(0, 0, R + 0.3, 20, 70, True)
    return b + END


def fig_round(L, ri='', ro=''):
    """迴旋處俯視：汽車沿圓周行駛，內輪及外輪的路徑。"""
    b = PIC
    b += r'\fill (0,0) circle (0.05); \node[below left] at (0,0) {O};'
    b += r'\draw[thick,fill=gray!20] (0,0) circle (0.9);'
    b += r'\fill (0,0) circle (0.05); \node[below left,inner sep=2pt] at (0,0) {O};'
    Ri, Ro = 2.3, 3.0
    b += r'\draw[dashed] (%.2f,0) arc[start angle=0,end angle=120,radius=%.2f];' % (Ri, Ri)
    b += r'\draw[dashed] (%.2f,0) arc[start angle=0,end angle=120,radius=%.2f];' % (Ro, Ro)
    # 汽車在 60° 位置（俯視矩形，長邊沿切線）
    a = 60
    cx, cy = (Ri + Ro) / 2 * math.cos(math.radians(a)), (Ri + Ro) / 2 * math.sin(math.radians(a))
    b += r'\begin{scope}[shift={(%.3f,%.3f)},rotate=%.1f]' % (cx, cy, a)
    b += r'\draw[thick,fill=white] (-0.42,-0.7) rectangle (0.42,0.7);'
    b += r'\fill (-0.35,-0.45) rectangle (-0.25,-0.15) (0.25,-0.45) rectangle (0.35,-0.15) (-0.35,0.15) rectangle (-0.25,0.45) (0.25,0.15) rectangle (0.35,0.45);'
    b += r'\end{scope}'
    if ri:
        b += r'\draw[thin] (0,0) -- (%.3f,%.3f); \node[below,inner sep=2pt] at (%.3f,%.3f) {%s};' % (Ri * math.cos(math.radians(-5)), Ri * math.sin(math.radians(-5)), 1.6, -0.15, ri)
    if ro:
        b += r'\draw[thin] (0,0) -- (%.3f,%.3f); \node[left,inner sep=2pt] at (%.3f,%.3f) {%s};' % (Ro * math.cos(math.radians(120)), Ro * math.sin(math.radians(120)), Ro * 0.6 * math.cos(math.radians(120)), Ro * 0.6 * math.sin(math.radians(120)), ro)
    b += rot_arrow(0, 0, 3.4, 20, 50, True)
    return b + END


def fig_clock(L):
    b = PIC + r'\draw[thick] (0,0) circle (1.8); \fill (0,0) circle (0.06);'
    for k in range(12):
        a = math.radians(90 - 30 * k)
        b += r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (1.55 * math.cos(a), 1.55 * math.sin(a), 1.8 * math.cos(a), 1.8 * math.sin(a))
    b += r'\draw[line width=2.4pt] (0,0) -- (%.3f,%.3f);' % (0.95 * math.cos(math.radians(30)), 0.95 * math.sin(math.radians(30)))
    b += r'\draw[line width=1.3pt] (0,0) -- (0,1.45);'
    b += r'\draw[thin] (0,1.15) -- (-2.2,1.6) node[left] {%s}; \draw[thin] (0.65,0.38) -- (2.2,-0.5) node[right] {%s};' % (tx(L, '分針', 'minute hand'), tx(L, '時針', 'hour hand'))
    return b + END


# ---------------- MC／SQ／S helper ----------------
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


def mcn(diff, zh, en, vals, unit, letter, why_zh, why_en, n=3, **kw):
    """數值 MC：vals[0] 為正確值，其餘為錯誤值。"""
    f = [sf(v, n) + U[unit] for v in vals]
    return mc(diff, zh, en, f[0], f[1:], letter, why_zh, why_en, **kw)


def st(n):
    m = {'1': ('只有 (1)', '(1) only'), '2': ('只有 (2)', '(2) only'), '3': ('只有 (3)', '(3) only'),
         '12': ('只有 (1) 和 (2)', '(1) and (2) only'), '13': ('只有 (1) 和 (3)', '(1) and (3) only'),
         '23': ('只有 (2) 和 (3)', '(2) and (3) only'), '123': ('(1)、(2) 和 (3)', '(1), (2) and (3)')}
    return m[n]


def mst(diff, zh, en, cor, wrong, letter, why_zh, why_en, **kw):
    return mc(diff, zh, en, st(cor), [st(w) for w in wrong], letter, why_zh, why_en, **kw)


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


Q = []

# =====================================================================
# kin 角速度與周期：MC 17、SQ 10、S 7
# =====================================================================
T = 'kin'

# MC1 易 旋轉木馬 rpm → ω
n = 3
w = n * 2 * PI / 60
Q.append(mcn(1,
    r'遊樂場的旋轉木馬以勻速轉動，每分鐘轉 3 圈。旋轉木馬的角速度是多少？',
    r'A merry-go-round in an amusement park rotates uniformly, making 3 revolutions per minute. What is the angular speed of the merry-go-round?',
    [w, 3 / 60, 3 * 2 * PI, 3 * PI / 60], 'w', 'B',
    r'$\omega=\dfrac{3\times2\pi}{60}=%s$ rad s$^{-1}$。0.0500 是忘了乘 $2\pi$（只是每秒的轉數）；18.8 是沒有把「每分鐘」換成「每秒」；0.157 是誤以為一圈為 $\pi$ rad。' % sf(w),
    r'$\omega=\dfrac{3\times2\pi}{60}=%s$ rad s$^{-1}$. 0.0500 omits $2\pi$ (it is only revolutions per second); 18.8 does not convert “per minute” to “per second”; 0.157 takes one revolution as $\pi$ rad.' % sf(w)))

# MC2 易 觀景摩天輪速率
r, Tp = 55, 15 * 60
v = 2 * PI * r / Tp
Q.append(mcn(1,
    r'一座大型觀景摩天輪的半徑為 55 m，每 15 分鐘轉一圈。車廂的速率是多少？',
    r'A large observation wheel has a radius of 55 m and makes one revolution every 15 minutes. What is the speed of a capsule?',
    [v, 55 / Tp, 2 * PI * 55 / 15, PI * 55 / Tp], 'v', 'D',
    r'$v=\dfrac{2\pi r}{T}=\dfrac{2\pi(55)}{15\times60}=%s$ m s$^{-1}$。0.0611 漏了 $2\pi$；23.0 沒有把分鐘換成秒；0.192 用了 $\pi r$（半個圓周）。' % sf(v),
    r'$v=\dfrac{2\pi r}{T}=\dfrac{2\pi(55)}{15\times60}=%s$ m s$^{-1}$. 0.0611 omits $2\pi$; 23.0 does not change minutes into seconds; 0.192 uses $\pi r$ (half the circumference).' % sf(v)))

# MC3 易 單車車輪角速度
r, v = 0.34, 5.1
w = v / r
Q.append(mcn(1,
    r'一名學生以 5.1 m s$^{-1}$ 在直路上踏單車，車輪的半徑為 0.34 m，車輪沒有打滑。車輪的角速度是多少？',
    r'A student rides a bicycle along a straight road at 5.1 m s$^{-1}$. The radius of each wheel is 0.34 m and the wheels do not slip. What is the angular speed of a wheel?',
    [w, v * r, w / (2 * PI), v / (r / 2)], 'w', 'A',
    r'輪邊相對輪軸的速率等於單車速率：$\omega=\dfrac{v}{r}=\dfrac{5.1}{0.34}=%s$ rad s$^{-1}$。1.73 誤用 $vr$；2.39 是每秒轉數，不是角速度；30.0 把半徑當成 0.17 m（誤把 0.34 m 當直徑）。' % sf(w),
    r'The speed of the rim relative to the axle equals the speed of the bicycle: $\omega=\dfrac{v}{r}=\dfrac{5.1}{0.34}=%s$ rad s$^{-1}$. 1.73 uses $vr$; 2.39 is revolutions per second, not angular speed; 30.0 takes the radius as 0.17 m (treating 0.34 m as the diameter).' % sf(w)))

# MC4 易 旋轉木馬兩名小孩
Q.append(mst(1,
    r'兩名小孩坐在同一座勻速轉動的旋轉木馬上，小孩 X 與轉軸相距 2.0 m，小孩 Y 與轉軸相距 4.0 m。以下哪些陳述是正確的？\par (1) X 和 Y 的角速度相同。\par (2) X 和 Y 轉一圈所需的時間相同。\par (3) X 和 Y 的速率相同。',
    r'Two children sit on the same merry-go-round rotating uniformly. Child X is 2.0 m from the axis and child Y is 4.0 m from the axis. Which of the following statements is/are correct?\par (1) X and Y have the same angular speed.\par (2) X and Y take the same time to complete one revolution.\par (3) X and Y have the same speed.',
    '12', ['1', '23', '123'], 'C',
    r'同一轉盤上各點在相同時間轉過相同角度，所以 $\omega$ 及周期相同，(1)、(2) 正確。$v=r\omega$，Y 的半徑是 X 的 2 倍，速率也是 2 倍，(3) 錯。',
    r'All points on the same platform turn through the same angle in the same time, so $\omega$ and the period are the same: (1) and (2) are correct. $v=r\omega$; Y has twice the radius, so twice the speed: (3) is wrong.'))

# MC5 易 度換弧度
th = 135 * PI / 180
w = th / 1.5
Q.append(mcn(1,
    r'遊樂場一部機動遊戲的轉臂以勻角速度轉動，在 1.5 s 內轉過 $135^\circ$。轉臂的角速度是多少？',
    r'The arm of an amusement ride rotates at a constant angular speed and turns through $135^\circ$ in 1.5 s. What is the angular speed of the arm?',
    [w, 90, th * 1.5, 135 / 360 / 1.5], 'w', 'D',
    r'$135^\circ=135\times\dfrac{\pi}{180}=2.36$ rad，$\omega=\dfrac{2.36}{1.5}=%s$ rad s$^{-1}$。90.0 是度每秒，沒有換成弧度；3.53 把角度乘以時間；0.250 是每秒轉數。' % sf(w),
    r'$135^\circ=135\times\dfrac{\pi}{180}=2.36$ rad, $\omega=\dfrac{2.36}{1.5}=%s$ rad s$^{-1}$. 90.0 is in degrees per second, not converted to radians; 3.53 multiplies the angle by the time; 0.250 is revolutions per second.' % sf(w)))

# MC6 中 單車齒輪：腳踏 60 rpm
wc = 60 * 2 * PI / 60
rc, rs, R = 0.10, 0.040, 0.35
vch = wc * rc
ws = vch / rs
vb = ws * R
Q.append(mcn(2,
    r'一名單車手每分鐘踏 60 圈。前齒盤的半徑為 0.10 m，後飛輪的半徑為 0.040 m，後輪的半徑為 0.35 m。後飛輪與後輪一同轉動，鏈條與齒輪之間沒有打滑。單車的速率是多少？',
    r'A cyclist pedals at 60 revolutions per minute. The chainring has a radius of 0.10 m, the rear sprocket has a radius of 0.040 m and the rear wheel has a radius of 0.35 m. The rear sprocket turns together with the rear wheel, and the chain does not slip on the gears. What is the speed of the bicycle?',
    [vb, wc * R, vch, wc * (rs / rc) * R], 'v', 'B',
    r'$\omega_\text{前}=2\pi$ rad s$^{-1}$，鏈條速率 $=2\pi(0.10)=0.628$ m s$^{-1}$；$\omega_\text{後}=\dfrac{0.628}{0.040}=15.7$ rad s$^{-1}$；$v=15.7\times0.35=%s$ m s$^{-1}$。2.20 誤以為後輪與前齒盤角速度相同；0.628 只是鏈條速率；0.880 把齒輪半徑比倒轉了。' % sf(vb),
    r'$\omega_\text{chainring}=2\pi$ rad s$^{-1}$, chain speed $=2\pi(0.10)=0.628$ m s$^{-1}$; $\omega_\text{rear}=\dfrac{0.628}{0.040}=15.7$ rad s$^{-1}$; $v=15.7\times0.35=%s$ m s$^{-1}$. 2.20 assumes the rear wheel has the same angular speed as the chainring; 0.628 is only the chain speed; 0.880 inverts the ratio of the gear radii.' % sf(vb),
    **figs(fig_drive)))

# MC7 中 陶輪
w = 90 * 2 * PI / 60
v = w * 0.12
Q.append(mcn(2,
    r'陶藝班的拉坯轉盤以每分鐘 90 轉的轉速轉動。轉盤上的陶泥邊緣與轉軸相距 0.12 m。陶泥邊緣的速率是多少？',
    r'A potter’s wheel in a pottery class rotates at 90 revolutions per minute. The edge of the clay on the wheel is 0.12 m from the axis. What is the speed of the edge of the clay?',
    [v, 90 * 0.12, 1.5 * 0.12, 90 * 2 * PI * 0.12], 'v', 'C',
    r'$\omega=\dfrac{90\times2\pi}{60}=9.42$ rad s$^{-1}$，$v=r\omega=0.12\times9.42=%s$ m s$^{-1}$。10.8 直接用 rpm 乘半徑；0.180 用了每秒轉數而漏了 $2\pi$；67.9 用了每分鐘的角位移，沒有換成每秒。' % sf(v),
    r'$\omega=\dfrac{90\times2\pi}{60}=9.42$ rad s$^{-1}$, $v=r\omega=0.12\times9.42=%s$ m s$^{-1}$. 10.8 multiplies the rpm directly by the radius; 0.180 uses revolutions per second and omits $2\pi$; 67.9 uses the angle per minute instead of per second.' % sf(v)))

# MC8 中 木馬速率比
vo = 3.0
vi = vo * 2.4 / 4.0
Q.append(mcn(2,
    r'旋轉木馬上的木馬 X 和 Y 分別與轉軸相距 2.4 m 和 4.0 m。旋轉木馬勻速轉動時，Y 的速率為 3.0 m s$^{-1}$。X 的速率是多少？',
    r'Horses X and Y on a merry-go-round are 2.4 m and 4.0 m from the axis respectively. When the merry-go-round rotates uniformly, the speed of Y is 3.0 m s$^{-1}$. What is the speed of X?',
    [vi, vo * 4.0 / 2.4, vo, vo * (2.4 / 4.0) ** 2], 'v', 'A',
    r'$\omega$ 相同，$v\propto r$：$v_X=3.0\times\dfrac{2.4}{4.0}=%s$ m s$^{-1}$。5.00 把比例倒轉；3.00 誤以為速率相同；1.08 誤以為 $v\propto r^2$。' % sf(vi),
    r'$\omega$ is the same, so $v\propto r$: $v_X=3.0\times\dfrac{2.4}{4.0}=%s$ m s$^{-1}$. 5.00 inverts the ratio; 3.00 assumes equal speeds; 1.08 assumes $v\propto r^2$.' % sf(vi),
    **figs(fig_top, [('X', 0.48, 200, '2.4 m'), ('Y', 0.8, 40, '4.0 m')])))

# MC9 難 換大輪胎後的速度錶
r0, r1, vr = 0.30, 0.32, 60
va = vr * r1 / r0
Q.append(mcn(3,
    r'一輛汽車的速度錶量度車輪的角速度，再按原裝輪胎的半徑 0.30 m 換算為車速。車主換上半徑 0.32 m 的輪胎。當速度錶顯示 60 km h$^{-1}$ 時，汽車的實際速率是多少？',
    r'The speedometer of a car measures the angular speed of the wheels and converts it into the speed of the car using the original tyre radius of 0.30 m. The owner fits tyres of radius 0.32 m. When the speedometer reads 60 km h$^{-1}$, what is the actual speed of the car?',
    [va, vr * r0 / r1, vr, vr * (r1 / r0) ** 2], 'kmh', 'C',
    r'速度錶讀數對應的角速度 $\omega=\dfrac{v_\text{讀}}{0.30}$；實際 $v=0.32\,\omega=60\times\dfrac{0.32}{0.30}=%s$ km h$^{-1}$。56.3 把比例倒轉；60.0 忽略了半徑改變；68.3 誤以為 $v\propto r^2$。' % sf(va),
    r'The reading corresponds to $\omega=\dfrac{v_\text{read}}{0.30}$; the actual $v=0.32\,\omega=60\times\dfrac{0.32}{0.30}=%s$ km h$^{-1}$. 56.3 inverts the ratio; 60.0 ignores the change of radius; 68.3 assumes $v\propto r^2$.' % sf(va)))

# MC10 中 摩天輪轉半圈時間
w = 0.60
t = PI / w
Q.append(mcn(2,
    r'一部「大擺錘」機動遊戲的座位以勻角速度 0.60 rad s$^{-1}$ 繞水平軸轉動。座位由最低點轉到最高點需時多少？',
    r'The seats of a “giant swing” ride rotate about a horizontal axis at a constant angular speed of 0.60 rad s$^{-1}$. How long do the seats take to go from the lowest point to the highest point?',
    [t, 180 / w, 2 * PI / w, PI * w], 's', 'D',
    r'由最低點到最高點轉過 $\pi$ rad：$t=\dfrac{\pi}{0.60}=%s$ s。300 用了 $180^\circ$ 而沒有換成弧度；10.5 是轉一整圈的時間；1.88 誤把角度乘以角速度。' % sf(t),
    r'From the lowest to the highest point the seats turn through $\pi$ rad: $t=\dfrac{\pi}{0.60}=%s$ s. 300 uses $180^\circ$ without converting to radians; 10.5 is the time for a full revolution; 1.88 multiplies the angle by the angular speed.' % sf(t)))

# MC11 中 摩天輪車廂與輪軸中點
Q.append(mst(2,
    r'一個摩天輪以勻速轉動。P 是車廂所在的輪邊上的一點，Q 是 P 與輪軸之間連線的中點。以下哪些陳述是正確的？\par (1) P 的速率是 Q 的 2 倍。\par (2) Q 的周期是 P 的一半。\par (3) P 和 Q 在相同時間內轉過的角度相同。',
    r'A Ferris wheel rotates uniformly. P is a point on the rim where a cabin is attached, and Q is the midpoint of the line joining P and the axle. Which of the following statements is/are correct?\par (1) The speed of P is twice that of Q.\par (2) The period of Q is half that of P.\par (3) P and Q turn through the same angle in the same time.',
    '13', ['12', '2', '123'], 'B',
    r'P 和 Q 在同一轉動物體上，$\omega$ 及周期相同，(3) 正確、(2) 錯。$v=r\omega$，P 的半徑是 Q 的 2 倍，(1) 正確。',
    r'P and Q are on the same rotating body, so they have the same $\omega$ and period: (3) is correct and (2) is wrong. $v=r\omega$ and P has twice the radius of Q, so (1) is correct.'))

# MC12 中 單車碼錶距離
d = 0.66
dist = 500 * PI * d / 1000
Q.append(mcn(2,
    r'一部單車的車輪直徑為 0.66 m。單車在直路上行駛時，車輪轉了 500 圈，車輪沒有打滑。單車行駛了多遠？',
    r'The wheels of a bicycle have a diameter of 0.66 m. While the bicycle travels along a straight road, a wheel makes 500 revolutions without slipping. How far does the bicycle travel?',
    [dist, 500 * 2 * PI * d / 1000, 500 * d / 1000, 500 * d / 2 / 1000], 'm', 'A',
    r'車輪每轉一圈，單車前進一個圓周長 $\pi d$：距離 $=500\times\pi(0.66)=1040$ m $=%s$ km。2.07 km 把直徑當成半徑；0.330 km 只乘了直徑；0.165 km 只乘了半徑。' % sf(dist),
    r'For each revolution the bicycle moves forward one circumference $\pi d$: distance $=500\times\pi(0.66)=1040$ m $=%s$ km. 2.07 km treats the diameter as the radius; 0.330 km multiplies by the diameter only; 0.165 km multiplies by the radius only.' % sf(dist)))
Q[-1]['opts'] = [o.replace(' m', ' km') for o in Q[-1]['opts']]
CHECK[-1] = (Q[-1]['opts'], Q[-1]['opts'][0], 'A')

# MC13 中 角位移換度
w, t = 0.0070, 300
thr = w * t
Q.append(mc(2,
    r'一個摩天輪以勻角速度 0.0070 rad s$^{-1}$ 轉動。在 5.0 分鐘內，車廂繞輪軸轉過的角度是多少？',
    r'A Ferris wheel rotates at a constant angular speed of 0.0070 rad s$^{-1}$. Through what angle does a cabin turn about the axle in 5.0 minutes?',
    sf(deg(thr), 3) + r'$^\circ$', [sf(thr, 2) + r'$^\circ$', sf(w * 5, 2) + ' rad', sf(deg(thr) / 2, 3) + r'$^\circ$'], 'C',
    r'$\theta=\omega t=0.0070\times300=2.1$ rad $=2.1\times\dfrac{180^\circ}{\pi}=%s^\circ$。$2.1^\circ$ 沒有把弧度換成度；0.035 rad 沒有把分鐘換成秒；$60.2^\circ$ 只計了一半。' % sf(deg(thr), 3),
    r'$\theta=\omega t=0.0070\times300=2.1$ rad $=2.1\times\dfrac{180^\circ}{\pi}=%s^\circ$. $2.1^\circ$ does not convert radians to degrees; 0.035 rad does not convert minutes to seconds; $60.2^\circ$ is only half the angle.' % sf(deg(thr), 3)))

# MC14 難 轉換飛輪後速率增加
wc = 80 * 2 * PI / 60
rc, R = 0.090, 0.34
v1 = wc * rc / 0.050 * R
v2 = wc * rc / 0.035 * R
dv = v2 - v1
Q.append(mcn(3,
    r'一名單車手保持每分鐘踏 80 圈。前齒盤的半徑為 0.090 m，後輪的半徑為 0.34 m。他把後飛輪由半徑 0.050 m 的一片換到半徑 0.035 m 的一片，鏈條沒有打滑。單車的速率增加了多少？',
    r'A cyclist keeps pedalling at 80 revolutions per minute. The chainring has a radius of 0.090 m and the rear wheel has a radius of 0.34 m. He changes the rear sprocket from one of radius 0.050 m to one of radius 0.035 m. The chain does not slip. By how much does the speed of the bicycle increase?',
    [dv, wc * R * (0.050 - 0.035) / rc, v2, wc * rc * R / 0.015], 'v', 'B',
    r'$\omega_\text{前}=\dfrac{80\times2\pi}{60}=8.38$ rad s$^{-1}$；$v=\omega_\text{前}\times\dfrac{r_\text{前}}{r_\text{後}}\times R$：$v_1=%s$ m s$^{-1}$，$v_2=%s$ m s$^{-1}$，增加 $%s$ m s$^{-1}$。0.475 把半徑比倒轉；%s 是換後的速率而非增加量；17.1 直接用兩片飛輪的半徑差計算。' % (sf(v1), sf(v2), sf(dv), sf(v2)),
    r'$\omega_\text{chainring}=\dfrac{80\times2\pi}{60}=8.38$ rad s$^{-1}$; $v=\omega_\text{chainring}\times\dfrac{r_\text{chainring}}{r_\text{sprocket}}\times R$: $v_1=%s$ m s$^{-1}$, $v_2=%s$ m s$^{-1}$, increase $=%s$ m s$^{-1}$. 0.475 inverts the radius ratio; %s is the new speed, not the increase; 17.1 uses the difference in sprocket radii directly.' % (sf(v1), sf(v2), sf(dv), sf(v2))))

# MC15 中 波浪飛椅兩座位一分鐘路程差
dd = 2 * PI * 2.5 * 10
Q.append(mcn(2,
    r'一部機動遊戲以每分鐘 10 轉的轉速勻速轉動。座位 X 和 Y 分別與轉軸相距 6.0 m 和 8.5 m。在 1.0 分鐘內，Y 比 X 多走了多少路程？',
    r'An amusement ride rotates uniformly at 10 revolutions per minute. Seats X and Y are 6.0 m and 8.5 m from the axis respectively. In 1.0 minute, how much farther does Y travel than X?',
    [dd, 25, 2 * PI * 2.5, PI * 2.5 * 10], 'm', 'D',
    r'每圈多走 $2\pi(8.5-6.0)=15.7$ m，10 圈多走 $%s$ m。25.0 漏了 $2\pi$；15.7 m 只是一圈的差；78.5 用了 $\pi r$。' % sf(dd),
    r'Each revolution Y travels $2\pi(8.5-6.0)=15.7$ m more; in 10 revolutions it travels $%s$ m more. 25.0 omits $2\pi$; 15.7 m is the difference for one revolution only; 78.5 uses $\pi r$.' % sf(dd)))

# MC16 難 迴旋處：外輪的角速度
v_c, rcen, rout, rw = 9.0, 12.75, 13.5, 0.30
W = v_c / rcen
vo = W * rout
wo = vo / rw
Q.append(mcn(3,
    r'一輛汽車在迴旋處上沿圓形路徑勻速率行駛，汽車中心的路徑半徑為 12.75 m，速率為 9.0 m s$^{-1}$。內側及外側車輪的路徑半徑分別為 12.0 m 和 13.5 m，車輪的半徑為 0.30 m，車輪沒有打滑。外側車輪繞其輪軸轉動的角速度是多少？',
    r'A car travels at constant speed round a circular path on a roundabout. The centre of the car moves in a circle of radius 12.75 m at 9.0 m s$^{-1}$. The inner and outer wheels move in circles of radii 12.0 m and 13.5 m respectively. Each wheel has a radius of 0.30 m and does not slip. What is the angular speed of an outer wheel about its axle?',
    [wo, v_c / rw, W, v_c * rcen / rout / rw], 'w', 'A',
    r'汽車繞迴旋處的角速度 $\Omega=\dfrac{9.0}{12.75}=0.706$ rad s$^{-1}$；外輪速率 $=13.5\times0.706=%s$ m s$^{-1}$；$\omega=\dfrac{%s}{0.30}=%s$ rad s$^{-1}$。30.0 誤以為外輪與汽車中心速率相同；0.706 是汽車繞迴旋處的角速度；28.3 把半徑比倒轉了。' % (sf(vo), sf(vo), sf(wo)),
    r'The angular speed of the car about the roundabout is $\Omega=\dfrac{9.0}{12.75}=0.706$ rad s$^{-1}$; speed of outer wheels $=13.5\times0.706=%s$ m s$^{-1}$; $\omega=\dfrac{%s}{0.30}=%s$ rad s$^{-1}$. 30.0 assumes the outer wheels move at the same speed as the centre of the car; 0.706 is the angular speed about the roundabout; 28.3 inverts the radius ratio.' % (sf(vo), sf(vo), sf(wo)),
    **figs(fig_round, '12.0 m', '13.5 m')))

# MC17 易 公式
Q.append(mc(1,
    r'一個摩天輪的半徑為 $r$，周期為 $T$。坐在輪邊車廂內的乘客的速率是多少？',
    r'A Ferris wheel has radius $r$ and period $T$. What is the speed of a passenger in a cabin on the rim?',
    r'$\dfrac{2\pi r}{T}$', [r'$\dfrac{2\pi}{T}$', r'$\dfrac{r}{T}$', r'$2\pi rT$'], 'B',
    r'一個周期走一個圓周長：$v=\dfrac{2\pi r}{T}=r\omega$。$\dfrac{2\pi}{T}$ 是角速度，不是速率；$\dfrac{r}{T}$ 漏了 $2\pi$；$2\pi rT$ 把 $T$ 放錯位置。',
    r'In one period the passenger travels one circumference: $v=\dfrac{2\pi r}{T}=r\omega$. $\dfrac{2\pi}{T}$ is the angular speed, not the speed; $\dfrac{r}{T}$ omits $2\pi$; $2\pi rT$ puts $T$ in the wrong place.'))

# ---------------- kin SQ ----------------
# SQ1 易 單車傳動
rpm, rc, rs, R = 75, 0.10, 0.040, 0.33
wc = rpm * 2 * PI / 60
vch = wc * rc
ws = vch / rs
vb = ws * R
Q.append(sq(1,
    r'圖中所示為一部單車的傳動系統。前齒盤（半徑 0.10 m）與腳踏一同轉動，鏈條把前齒盤連接到後飛輪（半徑 0.040 m），後飛輪與後輪（半徑 0.33 m）一同轉動。一名學生每分鐘踏 75 圈，鏈條及車輪都沒有打滑。',
    r'The figure shows the drive system of a bicycle. The chainring (radius 0.10 m) turns with the pedals, and a chain connects the chainring to the rear sprocket (radius 0.040 m), which turns together with the rear wheel (radius 0.33 m). A student pedals at 75 revolutions per minute. The chain and the wheels do not slip.',
    [P(2, 2, r'求前齒盤的角速度。', r'Find the angular speed of the chainring.',
       r'$\omega=\dfrac{75\times2\pi}{60}$ \quad 1M\\$=%s$ rad s$^{-1}$ \quad 1A' % sf(wc),
       r'$\omega=\dfrac{75\times2\pi}{60}$ \quad 1M\\$=%s$ rad s$^{-1}$ \quad 1A' % sf(wc), '1M+1A'),
     P(1, 2, r'求鏈條的速率。', r'Find the speed of the chain.',
       r'$v=r\omega=0.10\times%s=%s$ m s$^{-1}$ \quad 1A' % (sf(wc), sf(vch)),
       r'$v=r\omega=0.10\times%s=%s$ m s$^{-1}$ \quad 1A' % (sf(wc), sf(vch)), '1A'),
     P(3, 3, r'求後輪的角速度及單車的速率。', r'Find the angular speed of the rear wheel and the speed of the bicycle.',
       r'鏈條速率相同：$\omega_\text{後}=\dfrac{%s}{0.040}$ \quad 1M\\$=%s$ rad s$^{-1}$ \quad 1A\\$v=0.33\times%s=%s$ m s$^{-1}$ \quad 1A' % (sf(vch), sf(ws), sf(ws), sf(vb)),
       r'Same chain speed: $\omega_\text{rear}=\dfrac{%s}{0.040}$ \quad 1M\\$=%s$ rad s$^{-1}$ \quad 1A\\$v=0.33\times%s=%s$ m s$^{-1}$ \quad 1A' % (sf(vch), sf(ws), sf(ws), sf(vb)), '1M+2A')],
    **figs(fig_drive, '0.10 m', '0.040 m', '0.33 m')))

# SQ2 易 摩天輪
r, Tm = 30, 12
w = 2 * PI / (Tm * 60)
v = w * r
Q.append(sq(1,
    r'一個摩天輪的半徑為 30 m，以勻速轉動，每 12 分鐘轉一圈。P 和 Q 分別為輪的最高點和最低點，O 為輪軸。',
    r'A Ferris wheel of radius 30 m rotates uniformly, making one revolution every 12 minutes. P and Q are the highest and lowest points of the wheel and O is the axle.',
    [P(2, 2, r'求摩天輪的角速度。', r'Find the angular speed of the wheel.',
       r'$\omega=\dfrac{2\pi}{12\times60}$ \quad 1M\\$=%s$ rad s$^{-1}$ \quad 1A' % sci(w),
       r'$\omega=\dfrac{2\pi}{12\times60}$ \quad 1M\\$=%s$ rad s$^{-1}$ \quad 1A' % sci(w), '1M+1A'),
     P(1, 2, r'求車廂的速率。', r'Find the speed of a cabin.',
       r'$v=r\omega=30\times(%s)=%s$ m s$^{-1}$ \quad 1A' % (sci(w), sf(v)),
       r'$v=r\omega=30\times(%s)=%s$ m s$^{-1}$ \quad 1A' % (sci(w), sf(v)), '1A'),
     P(1, 2, r'一個車廂由 Q 出發，經多少時間首次到達與 O 同高的位置？', r'A cabin starts from Q. How long does it take to first reach the level of O?',
       r'轉過四分之一圈：$t=\dfrac{12}{4}=3.0$ 分鐘（180 s） \quad 1A',
       r'It turns through a quarter of a revolution: $t=\dfrac{12}{4}=3.0$ minutes (180 s) \quad 1A', '1A'),
     P(2, 2, r'一名學生說：「P 的車廂位置較高，所以它的角速度比 Q 的大。」這說法是否正確？試解釋。', r'A student says, “The cabin at P is higher up, so its angular speed is greater than that of the cabin at Q.” Is this correct? Explain.',
       r'不正確。 \quad 1\\所有車廂與輪一同轉動，在相同時間內轉過相同角度，角速度相同（P 和 Q 與 O 的距離也相同）。 \quad 1',
       r'Incorrect. \quad 1\\All cabins rotate with the wheel and turn through the same angle in the same time, so their angular speeds are equal (P and Q are also the same distance from O). \quad 1', '1+1')],
    **figs(fig_ferris, '30 m')))

# SQ3 中 數據表：轉盤設定
times = [24.0, 15.0, 9.6]
wl = [10 * 2 * PI / t for t in times]
vl = [1.5 * x for x in wl]
Q.append(sq(2,
    r'一名學生量度遊樂場「旋轉咖啡杯」底盤在三個轉速設定下轉 10 圈所需的時間。咖啡杯與轉軸相距 1.5 m。結果如下表所示。',
    r'A student measures the time taken by the base of a “spinning teacups” ride to make 10 revolutions at three speed settings. A teacup is 1.5 m from the axis. The results are shown in the table.',
    [P(3, 4, r'求每個設定下底盤的角速度。', r'Find the angular speed of the base at each setting.',
       r'$\omega=\dfrac{10\times2\pi}{t}$ \quad 1M\\設定 1：%s rad s$^{-1}$；設定 2：%s rad s$^{-1}$ \quad 1A\\設定 3：%s rad s$^{-1}$ \quad 1A' % (sf(wl[0]), sf(wl[1]), sf(wl[2])),
       r'$\omega=\dfrac{10\times2\pi}{t}$ \quad 1M\\Setting 1: %s rad s$^{-1}$; setting 2: %s rad s$^{-1}$ \quad 1A\\Setting 3: %s rad s$^{-1}$ \quad 1A' % (sf(wl[0]), sf(wl[1]), sf(wl[2])), '1M+2A'),
     P(1, 2, r'求設定 3 下咖啡杯的速率。', r'Find the speed of a teacup at setting 3.',
       r'$v=1.5\times%s=%s$ m s$^{-1}$ \quad 1A' % (sf(wl[2]), sf(vl[2])),
       r'$v=1.5\times%s=%s$ m s$^{-1}$ \quad 1A' % (sf(wl[2]), sf(vl[2])), '1A'),
     P(2, 2, r'解釋為何量度轉 10 圈的時間，而不是只量度轉 1 圈的時間。', r'Explain why the time for 10 revolutions is measured instead of the time for just 1 revolution.',
       r'人手開動及停止秒錶有反應時間誤差。 \quad 1\\量度較長的時間可減低此誤差所佔的百分比，結果較準確。 \quad 1',
       r'Starting and stopping the stop-watch by hand involves a reaction-time error. \quad 1\\Timing a longer interval reduces the percentage error, giving a more accurate result. \quad 1', '1+1')],
    fig_zh=table([('設定', ['1', '2', '3']), ('轉 10 圈的時間 / s', ['24.0', '15.0', '9.6'])], hw=3.6),
    fig_en=table([('setting', ['1', '2', '3']), ('time for 10 rev / s', ['24.0', '15.0', '9.6'])], hw=3.6)))

# SQ4 中 旋轉木馬俯視
rpm = 5
w = rpm * 2 * PI / 60
Q.append(sq(2,
    r'圖中所示為旋轉木馬的俯視圖，它以勻速每分鐘轉 5 圈。木馬 X 和 Y 分別與轉軸 O 相距 3.0 m 和 5.0 m。',
    r'The figure shows the top view of a merry-go-round rotating uniformly at 5 revolutions per minute. Horses X and Y are 3.0 m and 5.0 m from the axis O respectively.',
    [P(2, 2, r'求旋轉木馬的角速度及周期。', r'Find the angular speed and the period of the merry-go-round.',
       r'$\omega=\dfrac{5\times2\pi}{60}=%s$ rad s$^{-1}$ \quad 1A\\$T=\dfrac{60}{5}=12$ s \quad 1A' % sf(w),
       r'$\omega=\dfrac{5\times2\pi}{60}=%s$ rad s$^{-1}$ \quad 1A\\$T=\dfrac{60}{5}=12$ s \quad 1A' % sf(w), '1A+1A'),
     P(2, 2, r'求 X 和 Y 的速率。', r'Find the speeds of X and Y.',
       r'$v_X=3.0\times%s=%s$ m s$^{-1}$ \quad 1A\\$v_Y=5.0\times%s=%s$ m s$^{-1}$ \quad 1A' % (sf(w), sf(3 * w), sf(w), sf(5 * w)),
       r'$v_X=3.0\times%s=%s$ m s$^{-1}$ \quad 1A\\$v_Y=5.0\times%s=%s$ m s$^{-1}$ \quad 1A' % (sf(w), sf(3 * w), sf(w), sf(5 * w)), '1A+1A'),
     P(2, 2, r'一名小孩想坐速率較高的木馬，但又想角速度較大。他應選 X 還是 Y？試解釋。', r'A child wants to ride a horse with a higher speed and also a greater angular speed. Should he choose X or Y? Explain.',
       r'選 Y 可得較高的速率（$v=r\omega$，$r$ 較大）。 \quad 1\\但兩匹木馬的角速度相同，選哪一匹角速度都不會較大。 \quad 1',
       r'Y gives the higher speed ($v=r\omega$ with larger $r$). \quad 1\\But both horses have the same angular speed, so neither choice gives a greater angular speed. \quad 1', '1+1')],
    **figs(fig_top, [('X', 0.6, 210, '3.0 m'), ('Y', 1.0, 30, '5.0 m')], Rdisc=2.0)))

# SQ5 中 單車碼錶
d, f = 0.70, 4.0
w = f * 2 * PI
v = w * d / 2
vkm = v * 3.6
vd = f * PI * 0.66 * 3.6
Q.append(sq(2,
    r'單車碼錶利用前叉上的感應器，數算裝在輻條上的磁石每秒經過的次數（即車輪每秒的轉數），再按使用者輸入的車輪直徑計算車速。一部單車的車輪直徑為 0.70 m，某時感應器錄得車輪每秒轉 4.0 圈。',
    r'A bicycle computer uses a sensor on the fork to count how many times per second a magnet on a spoke passes it (i.e. the number of revolutions of the wheel per second). It then calculates the speed using the wheel diameter entered by the user. A bicycle has wheels of diameter 0.70 m. At one moment the sensor records 4.0 revolutions per second.',
    [P(2, 3, r'求車輪的角速度及單車的速率（以 km h$^{-1}$ 表示）。', r'Find the angular speed of the wheel and the speed of the bicycle in km h$^{-1}$.',
       r'$\omega=4.0\times2\pi=%s$ rad s$^{-1}$ \quad 1A\\$v=0.35\times%s=%s$ m s$^{-1}$ $=%s$ km h$^{-1}$ \quad 1A' % (sf(w), sf(w), sf(v), sf(vkm)),
       r'$\omega=4.0\times2\pi=%s$ rad s$^{-1}$ \quad 1A\\$v=0.35\times%s=%s$ m s$^{-1}$ $=%s$ km h$^{-1}$ \quad 1A' % (sf(w), sf(w), sf(v), sf(vkm)), '1A+1A'),
     P(2, 2, r'若使用者錯誤輸入直徑為 0.66 m，碼錶會顯示多少車速（km h$^{-1}$）？', r'If the user wrongly enters a diameter of 0.66 m, what speed (in km h$^{-1}$) will the computer display?',
       r'$v^\prime=4.0\times\pi(0.66)$ \quad 1M\\$=%s$ m s$^{-1}$ $=%s$ km h$^{-1}$ \quad 1A' % (sf(vd / 3.6), sf(vd)),
       r'$v^\prime=4.0\times\pi(0.66)$ \quad 1M\\$=%s$ m s$^{-1}$ $=%s$ km h$^{-1}$ \quad 1A' % (sf(vd / 3.6), sf(vd)), '1M+1A'),
     P(2, 2, r'在 (b) 的情況下，碼錶記錄的行程距離會比實際距離長還是短？試解釋。', r'In the situation of (b), will the trip distance recorded by the computer be longer or shorter than the actual distance? Explain.',
       r'較短。 \quad 1\\碼錶以每轉一圈前進 $\pi(0.66)$ m 計算，比實際的 $\pi(0.70)$ m 少。 \quad 1',
       r'Shorter. \quad 1\\The computer counts $\pi(0.66)$ m per revolution, which is less than the actual $\pi(0.70)$ m. \quad 1', '1+1')]))

# SQ6 中 波浪飛椅俯視
r, Tp = 7.5, 6.0
w = 2 * PI / Tp
v = w * r
th2 = w * 2.0
Q.append(sq(2,
    r'圖中所示為遊樂場「波浪飛椅」的俯視圖。座椅 S 沿半徑 7.5 m 的水平圓周勻速運動，每 6.0 s 轉一圈。',
    r'The figure shows the top view of a “wave swinger” ride. Seat S moves uniformly along a horizontal circle of radius 7.5 m, making one revolution every 6.0 s.',
    [P(2, 2, r'求座椅的角速度。', r'Find the angular speed of the seat.',
       r'$\omega=\dfrac{2\pi}{6.0}$ \quad 1M\\$=%s$ rad s$^{-1}$ \quad 1A' % sf(w),
       r'$\omega=\dfrac{2\pi}{6.0}$ \quad 1M\\$=%s$ rad s$^{-1}$ \quad 1A' % sf(w), '1M+1A'),
     P(1, 2, r'求座椅的速率。', r'Find the speed of the seat.',
       r'$v=7.5\times%s=%s$ m s$^{-1}$ \quad 1A' % (sf(w), sf(v)),
       r'$v=7.5\times%s=%s$ m s$^{-1}$ \quad 1A' % (sf(w), sf(v)), '1A'),
     P(2, 3, r'在 2.0 s 內，座椅轉過的角度是多少度？它沿圓周走了多遠？', r'Through how many degrees does the seat turn in 2.0 s? How far does it travel along the circle?',
       r'$\theta=%s\times2.0=%s$ rad $=%s^\circ$ \quad 1A\\$s=r\theta=7.5\times%s=%s$ m \quad 1A' % (sf(w), sf(th2), sf(deg(th2), 3), sf(th2), sf(7.5 * th2)),
       r'$\theta=%s\times2.0=%s$ rad $=%s^\circ$ \quad 1A\\$s=r\theta=7.5\times%s=%s$ m \quad 1A' % (sf(w), sf(th2), sf(deg(th2), 3), sf(th2), sf(7.5 * th2)), '1A+1A')],
    **figs(fig_top, [('S', 1.0, 45, '7.5 m')])))

# SQ7 中 鐘樓
wm = 2 * PI / 3600
wh = 2 * PI / (12 * 3600)
vm, vh = 2.4 * wm, 1.6 * wh
Q.append(sq(2,
    r'一座鐘樓的大鐘分針長 2.4 m，時針長 1.6 m，兩者都以勻角速度轉動。',
    r'The minute hand of a clock tower is 2.4 m long and the hour hand is 1.6 m long. Both rotate at constant angular speeds.',
    [P(2, 3, r'求分針和時針的角速度。', r'Find the angular speeds of the minute hand and the hour hand.',
       r'$\omega_\text{分}=\dfrac{2\pi}{3600}=%s$ rad s$^{-1}$ \quad 1A\\$\omega_\text{時}=\dfrac{2\pi}{12\times3600}=%s$ rad s$^{-1}$ \quad 1A' % (sci(wm), sci(wh)),
       r'$\omega_\text{minute}=\dfrac{2\pi}{3600}=%s$ rad s$^{-1}$ \quad 1A\\$\omega_\text{hour}=\dfrac{2\pi}{12\times3600}=%s$ rad s$^{-1}$ \quad 1A' % (sci(wm), sci(wh)), '1A+1A'),
     P(2, 2, r'求分針尖端的速率與時針尖端的速率之比。', r'Find the ratio of the speed of the tip of the minute hand to that of the tip of the hour hand.',
       r'$\dfrac{v_\text{分}}{v_\text{時}}=\dfrac{2.4\times12}{1.6\times1}$ \quad 1M\\$=%s$ \quad 1A' % sf(vm / vh, 2),
       r'$\dfrac{v_\text{minute}}{v_\text{hour}}=\dfrac{2.4\times12}{1.6\times1}$ \quad 1M\\$=%s$ \quad 1A' % sf(vm / vh, 2), '1M+1A'),
     P(1, 2, r'由 12 時正開始，分針與時針第一次重疊前，分針比時針多轉了多少弧度？', r'Starting from 12 o’clock, how many more radians has the minute hand turned than the hour hand when they first overlap again?',
       r'分針剛好多轉一圈：$2\pi$ rad \quad 1A',
       r'The minute hand has turned exactly one more revolution: $2\pi$ rad \quad 1A', '1A')],
    **figs(fig_clock)))

# SQ8 難 單車變速組合（數據表）
rpm = 70
wc = rpm * 2 * PI / 60
R = 0.34
combos = [(0.10, 0.030), (0.10, 0.045), (0.080, 0.030), (0.080, 0.045)]
vs = [wc * a / b * R for a, b in combos]
best = min(range(4), key=lambda i: abs(vs[i] - 6.0))
Q.append(sq(3,
    r'一部變速單車有兩片前齒盤及兩片後飛輪，半徑如下表所示。後輪半徑為 0.34 m。一名單車手保持每分鐘踏 70 圈，鏈條沒有打滑。',
    r'A geared bicycle has two chainrings and two rear sprockets with radii as shown in the table. The rear wheel has a radius of 0.34 m. A cyclist keeps pedalling at 70 revolutions per minute and the chain does not slip.',
    [P(2, 3, r'證明單車的速率 $v=\omega_\text{踏}\times\dfrac{r_\text{齒盤}}{r_\text{飛輪}}\times R$，其中 $\omega_\text{踏}$ 為腳踏的角速度，$R$ 為後輪半徑。', r'Show that the speed of the bicycle is $v=\omega_\text{pedal}\times\dfrac{r_\text{chainring}}{r_\text{sprocket}}\times R$, where $\omega_\text{pedal}$ is the angular speed of the pedals and $R$ is the radius of the rear wheel.',
       r'鏈條速率 $=\omega_\text{踏}r_\text{齒盤}=\omega_\text{後}r_\text{飛輪}$ \quad 1\\$\omega_\text{後}=\omega_\text{踏}\dfrac{r_\text{齒盤}}{r_\text{飛輪}}$，$v=\omega_\text{後}R$，得證。 \quad 1',
       r'Chain speed $=\omega_\text{pedal}r_\text{chainring}=\omega_\text{rear}r_\text{sprocket}$ \quad 1\\$\omega_\text{rear}=\omega_\text{pedal}\dfrac{r_\text{chainring}}{r_\text{sprocket}}$ and $v=\omega_\text{rear}R$, as required. \quad 1', '1+1'),
     P(3, 4, r'求四種組合的單車速率。他想以約 6.0 m s$^{-1}$ 行駛，應選哪一個組合？', r'Find the speed of the bicycle for each of the four combinations. He wants to ride at about 6.0 m s$^{-1}$. Which combination should he choose?',
       r'$\omega_\text{踏}=\dfrac{70\times2\pi}{60}=%s$ rad s$^{-1}$ \quad 1M\\組合 1–4：%s、%s、%s、%s m s$^{-1}$ \quad 1A\\選組合 %d \quad 1A' % (sf(wc), sf(vs[0]), sf(vs[1]), sf(vs[2]), sf(vs[3]), best + 1),
       r'$\omega_\text{pedal}=\dfrac{70\times2\pi}{60}=%s$ rad s$^{-1}$ \quad 1M\\Combinations 1–4: %s, %s, %s, %s m s$^{-1}$ \quad 1A\\Choose combination %d \quad 1A' % (sf(wc), sf(vs[0]), sf(vs[1]), sf(vs[2]), sf(vs[3]), best + 1), '1M+2A'),
     P(2, 2, r'上斜時單車手要以較慢的速率行駛但仍想保持每分鐘踏 70 圈。他應選哪一個組合？試解釋。', r'When riding uphill, the cyclist wants to move more slowly while still pedalling at 70 revolutions per minute. Which combination should he choose? Explain.',
       r'組合 4（小齒盤、大飛輪）。 \quad 1\\$\dfrac{r_\text{齒盤}}{r_\text{飛輪}}$ 最小，同一踏速下後輪角速度最小，車速最慢。 \quad 1',
       r'Combination 4 (small chainring, large sprocket). \quad 1\\It has the smallest $\dfrac{r_\text{chainring}}{r_\text{sprocket}}$, so at the same pedalling rate the rear wheel turns slowest and the speed is lowest. \quad 1', '1+1')],
    fig_zh=table([('組合', ['1', '2', '3', '4']), ('前齒盤半徑 / m', ['0.10', '0.10', '0.080', '0.080']), ('後飛輪半徑 / m', ['0.030', '0.045', '0.030', '0.045'])], hw=3.4, cw=1.3),
    fig_en=table([('combination', ['1', '2', '3', '4']), ('chainring radius / m', ['0.10', '0.10', '0.080', '0.080']), ('sprocket radius / m', ['0.030', '0.045', '0.030', '0.045'])], hw=3.8, cw=1.3)))

# SQ9 難 迴旋處差速
vc, rcn = 8.0, 15.0
ri, ro = 14.25, 15.75
rw = 0.31
W = vc / rcn
vi, vo = W * ri, W * ro
wi, wo = vi / rw, vo / rw
Q.append(sq(3,
    r'一輛汽車在迴旋處上以勻速率沿圓形路徑行駛。汽車中心的路徑半徑為 15.0 m，速率為 8.0 m s$^{-1}$。內側車輪及外側車輪的路徑半徑分別為 14.25 m 和 15.75 m。每個車輪的半徑為 0.31 m，車輪沒有打滑。',
    r'A car travels at constant speed along a circular path on a roundabout. The centre of the car moves in a circle of radius 15.0 m at 8.0 m s$^{-1}$. The inner and outer wheels move in circles of radii 14.25 m and 15.75 m respectively. Each wheel has a radius of 0.31 m and does not slip.',
    [P(1, 2, r'求汽車繞迴旋處中心的角速度。', r'Find the angular speed of the car about the centre of the roundabout.',
       r'$\Omega=\dfrac{8.0}{15.0}=%s$ rad s$^{-1}$ \quad 1A' % sf(W),
       r'$\Omega=\dfrac{8.0}{15.0}=%s$ rad s$^{-1}$ \quad 1A' % sf(W), '1A'),
     P(2, 3, r'求內側車輪及外側車輪的速率。', r'Find the speeds of the inner and outer wheels.',
       r'$v_\text{內}=14.25\times%s=%s$ m s$^{-1}$ \quad 1A\\$v_\text{外}=15.75\times%s=%s$ m s$^{-1}$ \quad 1A' % (sf(W), sf(vi), sf(W), sf(vo)),
       r'$v_\text{inner}=14.25\times%s=%s$ m s$^{-1}$ \quad 1A\\$v_\text{outer}=15.75\times%s=%s$ m s$^{-1}$ \quad 1A' % (sf(W), sf(vi), sf(W), sf(vo)), '1A+1A'),
     P(2, 3, r'求外側車輪與內側車輪繞各自輪軸轉動的角速度之差。', r'Find the difference between the angular speeds of the outer and inner wheels about their own axles.',
       r'$\omega=\dfrac{v}{0.31}$：$\omega_\text{外}=%s$，$\omega_\text{內}=%s$ rad s$^{-1}$ \quad 1M\\差 $=%s$ rad s$^{-1}$ \quad 1A' % (sf(wo), sf(wi), sf(wo - wi)),
       r'$\omega=\dfrac{v}{0.31}$: $\omega_\text{outer}=%s$, $\omega_\text{inner}=%s$ rad s$^{-1}$ \quad 1M\\Difference $=%s$ rad s$^{-1}$ \quad 1A' % (sf(wo), sf(wi), sf(wo - wi)), '1M+1A'),
     P(1, 2, r'汽車的左右兩個驅動輪如果被一條硬軸連着、必須以相同角速度轉動，轉彎時會出現甚麼問題？', r'If the two driving wheels of the car were joined by a rigid axle so that they must turn at the same angular speed, what problem would occur when the car turns?',
       r'內外輪要走不同路程，相同角速度會令其中一個車輪在路面打滑（輪胎磨損、轉彎困難）。 \quad 1',
       r'The inner and outer wheels must cover different distances, so with equal angular speeds one wheel would have to slip on the road (tyre wear, difficult turning). \quad 1', '1')],
    **figs(fig_round, '14.25 m', '15.75 m')))

# SQ10 易 旋轉餐廳
Tp = 66 * 60
w = 2 * PI / Tp
v = w * 18
th = w * 600
Q.append(sq(1,
    r'一座高樓頂層的旋轉餐廳，地板繞中心豎直軸勻速轉動，每 66 分鐘轉一圈。一張餐桌與轉軸相距 18 m。',
    r'The floor of a revolving restaurant at the top of a tall building rotates uniformly about a vertical axis through its centre, making one revolution every 66 minutes. A table is 18 m from the axis.',
    [P(2, 2, r'求地板的角速度。', r'Find the angular speed of the floor.',
       r'$\omega=\dfrac{2\pi}{66\times60}$ \quad 1M\\$=%s$ rad s$^{-1}$ \quad 1A' % sci(w),
       r'$\omega=\dfrac{2\pi}{66\times60}$ \quad 1M\\$=%s$ rad s$^{-1}$ \quad 1A' % sci(w), '1M+1A'),
     P(1, 2, r'求餐桌的速率。', r'Find the speed of the table.',
       r'$v=18\times(%s)=%s$ m s$^{-1}$ \quad 1A' % (sci(w), sci(v)),
       r'$v=18\times(%s)=%s$ m s$^{-1}$ \quad 1A' % (sci(w), sci(v)), '1A'),
     P(2, 2, r'一名食客用膳 10 分鐘，期間餐桌轉過多少度？', r'A diner eats for 10 minutes. Through how many degrees does the table turn in this time?',
       r'$\theta=\dfrac{10}{66}\times360^\circ$ \quad 1M\\$=%s^\circ$ \quad 1A' % sf(10 / 66 * 360, 3),
       r'$\theta=\dfrac{10}{66}\times360^\circ$ \quad 1M\\$=%s^\circ$ \quad 1A' % sf(10 / 66 * 360, 3), '1M+1A')]))

# ---------------- kin S ----------------
w = 6 * 2 * PI / 60
Q.append(s(1, 2, 3,
    r'一座兒童旋轉木馬每分鐘轉 6 圈。求它的角速度及周期。',
    r'A children’s merry-go-round makes 6 revolutions per minute. Find its angular speed and period.',
    r'$\omega=\dfrac{6\times2\pi}{60}=%s$ rad s$^{-1}$ \quad 1A\\$T=\dfrac{60}{6}=10$ s \quad 1A' % sf(w),
    r'$\omega=\dfrac{6\times2\pi}{60}=%s$ rad s$^{-1}$ \quad 1A\\$T=\dfrac{60}{6}=10$ s \quad 1A' % sf(w)))

v = 0.0145 * 42
Q.append(s(1, 2, 3,
    r'一個摩天輪以勻角速度 0.0145 rad s$^{-1}$ 轉動，車廂與輪軸相距 42 m。求車廂的速率。',
    r'A Ferris wheel rotates at a constant angular speed of 0.0145 rad s$^{-1}$. The cabins are 42 m from the axle. Find the speed of a cabin.',
    r'$v=r\omega=42\times0.0145$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % sf(v),
    r'$v=r\omega=42\times0.0145$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % sf(v)))

v = 18 / 3.6
w = v / 0.34
rpm = w * 60 / (2 * PI)
Q.append(s(2, 3, 4,
    r'一名學生以 18 km h$^{-1}$ 踏單車，車輪直徑為 0.68 m，車輪沒有打滑。求車輪每分鐘的轉數。',
    r'A student rides a bicycle at 18 km h$^{-1}$. The wheels have a diameter of 0.68 m and do not slip. Find the number of revolutions made by a wheel per minute.',
    r'$v=\dfrac{18}{3.6}=5.0$ m s$^{-1}$ \quad 1M\\$\omega=\dfrac{5.0}{0.34}=%s$ rad s$^{-1}$ \quad 1M\\每分鐘轉數 $=\dfrac{%s\times60}{2\pi}=%s$ \quad 1A' % (sf(w), sf(w), sf(rpm)),
    r'$v=\dfrac{18}{3.6}=5.0$ m s$^{-1}$ \quad 1M\\$\omega=\dfrac{5.0}{0.34}=%s$ rad s$^{-1}$ \quad 1M\\Revolutions per minute $=\dfrac{%s\times60}{2\pi}=%s$ \quad 1A' % (sf(w), sf(w), sf(rpm))))

w = 1.5 / 0.15
rpm = w * 60 / (2 * PI)
Q.append(s(2, 2, 3,
    r'拉坯轉盤上陶泥邊緣與轉軸相距 0.15 m，速率為 1.5 m s$^{-1}$。求轉盤每分鐘的轉數。',
    r'The edge of the clay on a potter’s wheel is 0.15 m from the axis and moves at 1.5 m s$^{-1}$. Find the number of revolutions of the wheel per minute.',
    r'$\omega=\dfrac{1.5}{0.15}=10$ rad s$^{-1}$ \quad 1M\\每分鐘轉數 $=\dfrac{10\times60}{2\pi}=%s$ \quad 1A' % sf(rpm),
    r'$\omega=\dfrac{1.5}{0.15}=10$ rad s$^{-1}$ \quad 1M\\Revolutions per minute $=\dfrac{10\times60}{2\pi}=%s$ \quad 1A' % sf(rpm)))

th = 150 * PI / 180
w = th / 4.0
Q.append(s(2, 3, 4,
    r'「旋轉咖啡杯」的底盤在 4.0 s 內勻速轉過 $150^\circ$。一隻咖啡杯與轉軸相距 3.2 m。求底盤的角速度及咖啡杯的速率。',
    r'The base of a “spinning teacups” ride turns uniformly through $150^\circ$ in 4.0 s. A teacup is 3.2 m from the axis. Find the angular speed of the base and the speed of the teacup.',
    r'$150^\circ=%s$ rad \quad 1M\\$\omega=\dfrac{%s}{4.0}=%s$ rad s$^{-1}$ \quad 1A\\$v=3.2\times%s=%s$ m s$^{-1}$ \quad 1A' % (sf(th), sf(th), sf(w), sf(w), sf(3.2 * w)),
    r'$150^\circ=%s$ rad \quad 1M\\$\omega=\dfrac{%s}{4.0}=%s$ rad s$^{-1}$ \quad 1A\\$v=3.2\times%s=%s$ m s$^{-1}$ \quad 1A' % (sf(th), sf(th), sf(w), sf(w), sf(3.2 * w))))

w = (3.6 - 2.4) / 1.5
Q.append(s(3, 3, 4,
    r'旋轉木馬上，同一條半徑線上的兩匹木馬 X 和 Y 的速率分別為 2.4 m s$^{-1}$ 和 3.6 m s$^{-1}$，Y 比 X 離轉軸遠 1.5 m。求旋轉木馬的角速度及 X 與轉軸的距離。',
    r'On a merry-go-round, two horses X and Y on the same radial line have speeds of 2.4 m s$^{-1}$ and 3.6 m s$^{-1}$ respectively. Y is 1.5 m farther from the axis than X. Find the angular speed of the merry-go-round and the distance of X from the axis.',
    r'$v_Y-v_X=\omega(r_Y-r_X)$ \quad 1M\\$\omega=\dfrac{1.2}{1.5}=%s$ rad s$^{-1}$ \quad 1A\\$r_X=\dfrac{2.4}{%s}=%s$ m \quad 1A' % (sf(w, 2), sf(w, 2), sf(2.4 / w, 2)),
    r'$v_Y-v_X=\omega(r_Y-r_X)$ \quad 1M\\$\omega=\dfrac{1.2}{1.5}=%s$ rad s$^{-1}$ \quad 1A\\$r_X=\dfrac{2.4}{%s}=%s$ m \quad 1A' % (sf(w, 2), sf(w, 2), sf(2.4 / w, 2))))

w = 3.0 / 0.025
rpm = w * 60 / (2 * PI)
Q.append(s(2, 2, 3,
    r'健身室跑步機的跑帶以 3.0 m s$^{-1}$ 運行，帶動半徑 0.025 m 的滾筒轉動，跑帶在滾筒上沒有打滑。求滾筒的角速度及每分鐘的轉數。',
    r'The belt of a treadmill in a gym moves at 3.0 m s$^{-1}$ and turns a roller of radius 0.025 m without slipping. Find the angular speed of the roller and its number of revolutions per minute.',
    r'$\omega=\dfrac{3.0}{0.025}=%s$ rad s$^{-1}$ \quad 1A\\每分鐘轉數 $=\dfrac{%s\times60}{2\pi}=%s$ \quad 1A' % (sf(w), sf(w), sf(rpm)),
    r'$\omega=\dfrac{3.0}{0.025}=%s$ rad s$^{-1}$ \quad 1A\\Revolutions per minute $=\dfrac{%s\times60}{2\pi}=%s$ \quad 1A' % (sf(w), sf(w), sf(rpm))))

# =====================================================================
# horiz 水平圓周運動：MC 17、SQ 10、S 7
# =====================================================================
T = 'horiz'

# MC1 易 汽車駛經迴旋處
Q.append(mst(1,
    r'一輛汽車以勻速率駛經一個水平的迴旋處（俯視圖如下）。以下哪些陳述是正確的？\par (1) 路面對輪胎的摩擦力指向圓心。\par (2) 若汽車以兩倍速率沿同一圓周行駛，所需的摩擦力變為原來的四倍。\par (3) 車內乘客受到一個向外的離心力，所以覺得被推向車門。',
    r'A car travels round a level roundabout at constant speed (top view below). Which of the following statements is/are correct?\par (1) The friction from the road on the tyres points towards the centre of the circle.\par (2) If the car goes round the same circle at twice the speed, the friction needed becomes four times as large.\par (3) The passengers in the car are acted on by an outward centrifugal force, so they feel pushed towards the door.',
    '12', ['1', '13', '123'], 'A',
    r'路面水平，只有摩擦力是水平的，它指向圓心並提供向心力，(1) 正確。所需摩擦力 $f=\dfrac{mv^2}{r}$，$v$ 加倍時 $f$ 變為四倍，(2) 正確。並沒有離心力；乘客因慣性傾向沿切線直行，車門向內推乘客才使他們轉彎，(3) 錯。',
    r'The road is level, so friction is the only horizontal force; it points towards the centre and provides the centripetal force, so (1) is correct. The friction needed is $f=\dfrac{mv^2}{r}$, so doubling $v$ makes $f$ four times as large: (2) is correct. There is no centrifugal force; because of inertia the passengers tend to move straight on along the tangent, and the door pushes them inwards to make them turn, so (3) is wrong.',
    **figs(fig_round)))

# MC2 易 汽車轉彎所需摩擦力
m, v, r = 1100, 12, 40
F = m * v ** 2 / r
Q.append(mcn(1,
    r'一輛質量為 1100 kg 的旅遊巴士接駁車以 12 m s$^{-1}$ 駛過一條半徑 40 m 的水平彎道。路面須對輪胎提供多大的摩擦力？',
    r'A shuttle vehicle of mass 1100 kg travels round a level bend of radius 40 m at 12 m s$^{-1}$. What friction must the road provide on the tyres?',
    [F, m * v / r, m * v ** 2 / 80, F + m * G], 'N', 'C',
    r'$F=\dfrac{mv^2}{r}=\dfrac{1100(12)^2}{40}=%s$ N。330 N 漏了平方；1980 N 把 40 m 當直徑；14800 N 錯誤地把重量加入向心力。' % sf(F),
    r'$F=\dfrac{mv^2}{r}=\dfrac{1100(12)^2}{40}=%s$ N. 330 N omits the square; 1980 N treats 40 m as the diameter; 14800 N wrongly adds the weight to the centripetal force.' % sf(F)))

# MC3 易 飛椅向心力來源
Q.append(mc(1,
    r'遊樂場「飛椅」的座椅以鏈懸掛在轉臂上，在水平面上作勻速圓周運動，鏈與豎直線成一角度。座椅（連乘客）所需的向心力由甚麼提供？',
    r'In a “chair-o-plane” ride, each seat hangs from a rotating arm by a chain and moves uniformly in a horizontal circle, with the chain at an angle to the vertical. What provides the centripetal force needed by the seat (with passenger)?',
    ('鏈的張力的水平分量', 'the horizontal component of the tension in the chain'),
    [('鏈的張力的豎直分量', 'the vertical component of the tension in the chain'),
     ('座椅（連乘客）的重量', 'the weight of the seat (with passenger)'),
     ('重量與離心力的合力', 'the resultant of the weight and the centrifugal force')], 'D',
    r'張力的豎直分量與重量平衡，水平分量指向圓心，提供向心力。重量豎直向下，沒有水平分量；「離心力」並不存在。',
    r'The vertical component of the tension balances the weight, and the horizontal component points towards the centre, providing the centripetal force. The weight is vertical with no horizontal component; there is no “centrifugal force”.',
    **figs(fig_chair, 35)))

# MC4 易 半徑加倍最高速率
Q.append(mc(1,
    r'一名單車手在某水平彎道上不打滑的最高速率為 $v$。另一條彎道的半徑是它的 2 倍，路面可提供的最大摩擦力相同。單車手在這條彎道上不打滑的最高速率是多少？',
    r'The maximum speed at which a cyclist can take a level bend without skidding is $v$. Another bend has twice the radius, and the road can provide the same maximum friction. What is the maximum speed at which the cyclist can take this bend without skidding?',
    r'$\sqrt{2}\,v$', [r'$\dfrac{v}{\sqrt{2}}$', r'$2v$', r'$4v$'], 'B',
    r'$f_\text{max}=\dfrac{mv^2}{r}$，$f_\text{max}$ 及 $m$ 不變，$v\propto\sqrt{r}$，所以最高速率為 $\sqrt{2}\,v$。$2v$ 誤以為 $v\propto r$；$4v$ 誤以為 $v\propto r^2$；$\dfrac{v}{\sqrt{2}}$ 把關係倒轉。',
    r'$f_\text{max}=\dfrac{mv^2}{r}$ with $f_\text{max}$ and $m$ unchanged, so $v\propto\sqrt{r}$ and the maximum speed is $\sqrt{2}\,v$. $2v$ assumes $v\propto r$; $4v$ assumes $v\propto r^2$; $\dfrac{v}{\sqrt{2}}$ inverts the relation.'))

# MC5 中 單車傾角
v, r = 6.0, 12
tt = v ** 2 / (r * G)
th = deg(math.atan(tt))
Q.append(mc(2,
    r'一名單車手以 6.0 m s$^{-1}$ 在水平路面上沿半徑 12 m 的彎道轉彎。要保持平衡，路面對單車的合力（正向反作用力與摩擦力的合力）必須通過單車連車手的重心。單車應向彎內傾斜，與豎直線成多大的角度？' + GZ,
    r'A cyclist rides round a bend of radius 12 m on a level road at 6.0 m s$^{-1}$. To stay balanced, the resultant force from the road on the bicycle (the resultant of the normal reaction and friction) must pass through the centre of gravity of the bicycle and rider. At what angle to the vertical should the bicycle lean towards the inside of the bend? ' + GE,
    sf(th, 3) + r'$^\circ$', [sf(90 - th, 3) + r'$^\circ$', sf(deg(math.atan(v / (r * G))), 3) + r'$^\circ$', sf(deg(math.asin(tt)), 3) + r'$^\circ$'], 'A',
    r'摩擦力 $f$ 提供向心力，$f=\dfrac{mv^2}{r}$；豎直方向平衡，$R=mg$。路面的合力通過重心，即沿單車方向，與豎直線成 $\theta$，所以 $\tan\theta=\dfrac{f}{R}=\dfrac{mv^2/r}{mg}=\dfrac{v^2}{rg}=\dfrac{36}{12\times9.81}=%s$，$\theta=%s^\circ$。$%s^\circ$ 是與水平所成的角；$%s^\circ$ 漏了平方；$%s^\circ$ 錯用了 $\sin$。' % (sf(tt), sf(th, 3), sf(90 - th, 3), sf(deg(math.atan(v / (r * G))), 3), sf(deg(math.asin(tt)), 3)),
    r'Friction $f$ provides the centripetal force, $f=\dfrac{mv^2}{r}$; vertically $R=mg$. The resultant road force passes through the centre of gravity, i.e. it lies along the bicycle at $\theta$ to the vertical, so $\tan\theta=\dfrac{f}{R}=\dfrac{mv^2/r}{mg}=\dfrac{v^2}{rg}=\dfrac{36}{12\times9.81}=%s$, $\theta=%s^\circ$. $%s^\circ$ is the angle to the horizontal; $%s^\circ$ omits the square; $%s^\circ$ wrongly uses $\sin$.' % (sf(tt), sf(th, 3), sf(90 - th, 3), sf(deg(math.atan(v / (r * G))), 3), sf(deg(math.asin(tt)), 3)),
    **figs(fig_lean, 17)))

# MC6 中 場地單車賽道
th, r = 40, 25
t = math.radians(th)
v = math.sqrt(r * G * math.tan(t))
Q.append(mcn(2,
    r'場地單車館的彎道賽道與水平成 $40^\circ$，單車手沿半徑 25 m 的水平圓周行駛。若賽道不需要提供沿斜面的摩擦力，單車手的速率應是多少？' + GZ,
    r'The banked bend of a velodrome is inclined at $40^\circ$ to the horizontal, and a cyclist rides along a horizontal circle of radius 25 m. If no friction along the slope is needed from the track, what should the speed of the cyclist be? ' + GE,
    [v, math.sqrt(r * G * math.sin(t)), math.sqrt(r * G / math.tan(t)), r * G * math.tan(t)], 'v', 'C',
    r'$R\cos\theta=mg$，$R\sin\theta=\dfrac{mv^2}{r}$，$\tan\theta=\dfrac{v^2}{rg}$：$v=\sqrt{25(9.81)\tan40^\circ}=%s$ m s$^{-1}$。12.6 錯用 $\sin$；17.1 把 $\tan$ 倒轉；206 忘了開方。' % sf(v),
    r'$R\cos\theta=mg$ and $R\sin\theta=\dfrac{mv^2}{r}$, so $\tan\theta=\dfrac{v^2}{rg}$: $v=\sqrt{25(9.81)\tan40^\circ}=%s$ m s$^{-1}$. 12.6 wrongly uses $\sin$; 17.1 inverts $\tan$; 206 forgets the square root.' % sf(v),
    **figs(fig_bank, 40, r'$40^\circ$', 'rider')))

# MC7 中 飛椅速率
th, r = 35, 6.0
t = math.radians(th)
v = math.sqrt(r * G * math.tan(t))
Q.append(mcn(2,
    r'「飛椅」的座椅沿半徑 6.0 m 的水平圓周勻速運動，懸掛座椅的鏈與豎直線成 $35^\circ$。座椅的速率是多少？（鏈的質量可略去不計。）' + GZ,
    r'A seat of a “chair-o-plane” moves uniformly along a horizontal circle of radius 6.0 m. The chain holding the seat makes $35^\circ$ with the vertical. What is the speed of the seat? (Neglect the mass of the chain.) ' + GE,
    [v, math.sqrt(r * G * math.sin(t)), math.sqrt(r * G / math.tan(t)), r * G * math.tan(t)], 'v', 'D',
    r'$T\cos35^\circ=mg$，$T\sin35^\circ=\dfrac{mv^2}{r}$，$v=\sqrt{rg\tan35^\circ}=\sqrt{6.0(9.81)(0.700)}=%s$ m s$^{-1}$。5.81 錯用 $\sin$；9.17 把 $\tan$ 倒轉；41.2 忘了開方。' % sf(v),
    r'$T\cos35^\circ=mg$ and $T\sin35^\circ=\dfrac{mv^2}{r}$, so $v=\sqrt{rg\tan35^\circ}=\sqrt{6.0(9.81)(0.700)}=%s$ m s$^{-1}$. 5.81 wrongly uses $\sin$; 9.17 inverts $\tan$; 41.2 forgets the square root.' % sf(v),
    **figs(fig_chair, 35)))

# MC8 中 轉筒：摩擦力大小
m, r = 50, 2.2
w = 25 * 2 * PI / 60
N = m * r * w ** 2
Q.append(mcn(2,
    r'在遊樂場的「轉筒」中，半徑 2.2 m 的圓筒繞豎直軸以每分鐘 25 轉的轉速轉動。地板降下後，一名質量 50 kg 的遊客緊貼在豎直內壁上而沒有滑下。內壁對遊客的摩擦力是多少？' + GZ,
    r'In a “rotor” ride, a cylinder of radius 2.2 m rotates about a vertical axis at 25 revolutions per minute. After the floor is lowered, a visitor of mass 50 kg stays pressed against the vertical wall without sliding down. What is the friction from the wall on the visitor? ' + GE,
    [m * G, N, 0, N + m * G], 'N', 'A',
    r'遊客沒有豎直方向的加速度，摩擦力（向上）與重量平衡：$f=mg=50(9.81)=%s$ N。%s N 是內壁的正向反作用力（提供向心力），不是摩擦力；0 忽略了重量需要平衡；%s N 把兩者錯誤相加。' % (sf(m * G), sf(N), sf(N + m * G)),
    r'The visitor has no vertical acceleration, so the (upward) friction balances the weight: $f=mg=50(9.81)=%s$ N. %s N is the normal reaction from the wall (which provides the centripetal force), not the friction; 0 ignores that the weight must be balanced; %s N wrongly adds the two.' % (sf(m * G), sf(N), sf(N + m * G)),
    **figs(fig_rotor, '2.2 m')))
Q[-1]['opts'][2] = '0 N'
CHECK[-1] = (Q[-1]['opts'], Q[-1]['opts'][0], 'A')

# MC9 中 單車最高速率
fm, m, r = 400, 80, 15
v = math.sqrt(fm * r / m)
Q.append(mcn(2,
    r'一名單車手連單車的總質量為 80 kg，在水平的公園單車徑上沿半徑 15 m 的彎道轉彎。路面對輪胎可提供的最大摩擦力為 400 N。單車手不打滑的最高速率是多少？',
    r'A cyclist and bicycle have a total mass of 80 kg and take a bend of radius 15 m on a level cycle track in a park. The road can provide a maximum friction of 400 N on the tyres. What is the maximum speed at which the cyclist can take the bend without skidding?',
    [v, fm * r / m, math.sqrt(fm / (m * r)), math.sqrt(fm * r / (m * G))], 'v', 'B',
    r'$f_\text{max}=\dfrac{mv^2}{r}$：$v=\sqrt{\dfrac{400\times15}{80}}=%s$ m s$^{-1}$。75.0 忘了開方；0.577 把 $r$ 放錯位置；2.77 錯誤地除以 $g$。' % sf(v),
    r'$f_\text{max}=\dfrac{mv^2}{r}$: $v=\sqrt{\dfrac{400\times15}{80}}=%s$ m s$^{-1}$. 75.0 forgets the square root; 0.577 puts $r$ in the wrong place; 2.77 wrongly divides by $g$.' % sf(v)))

# MC10 中 光滑傾斜彎道判斷
Q.append(mst(2,
    r'一輛汽車以設計速率駛過一條光滑的傾斜彎道，沒有沿斜面向上或向下滑動。以下哪些陳述是正確的？\par (1) 正向反作用力的水平分量提供向心力。\par (2) 正向反作用力大於汽車的重量。\par (3) 較重的汽車須以較高的速率行駛才不會滑動。',
    r'A car takes a smooth banked bend at the design speed without sliding up or down the slope. Which of the following statements is/are correct?\par (1) The horizontal component of the normal reaction provides the centripetal force.\par (2) The normal reaction is greater than the weight of the car.\par (3) A heavier car must travel at a higher speed to avoid sliding.',
    '12', ['1', '23', '123'], 'D',
    r'$R\sin\theta=\dfrac{mv^2}{r}$，(1) 正確。$R\cos\theta=mg$，所以 $R=\dfrac{mg}{\cos\theta}>mg$，(2) 正確。$\tan\theta=\dfrac{v^2}{rg}$ 與質量無關，(3) 錯。',
    r'$R\sin\theta=\dfrac{mv^2}{r}$, so (1) is correct. $R\cos\theta=mg$, so $R=\dfrac{mg}{\cos\theta}>mg$: (2) is correct. $\tan\theta=\dfrac{v^2}{rg}$ does not depend on mass, so (3) is wrong.',
    **figs(fig_bank, 25)))

# MC11 中 飛椅加速
Q.append(mst(2,
    r'「飛椅」機動遊戲的轉速逐漸增加，最後在較高的轉速下勻速轉動。與加速前相比，以下哪些陳述是正確的？\par (1) 鏈與豎直線所成的角度較大。\par (2) 鏈的張力較大。\par (3) 鏈的張力的豎直分量仍等於座椅（連乘客）的重量。',
    r'The rotation of a “chair-o-plane” ride gradually speeds up, and the ride then rotates uniformly at a higher rate. Compared with before, which of the following statements is/are correct?\par (1) The angle between the chain and the vertical is larger.\par (2) The tension in the chain is larger.\par (3) The vertical component of the tension in the chain is still equal to the weight of the seat (with passenger).',
    '123', ['1', '12', '13'], 'C',
    r'座椅沒有豎直加速度，$T\cos\theta=mg$ 不變，(3) 正確。轉速增加需要更大的向心力 $T\sin\theta$，座椅向外擺高，$\theta$ 增大，(1) 正確；$T=\dfrac{mg}{\cos\theta}$ 隨 $\theta$ 增大而增大，(2) 正確。',
    r'The seat has no vertical acceleration, so $T\cos\theta=mg$ stays the same: (3) is correct. A higher rate needs a larger centripetal force $T\sin\theta$, so the seat swings out and $\theta$ increases: (1) is correct. $T=\dfrac{mg}{\cos\theta}$ increases as $\theta$ increases: (2) is correct.'))

# MC12 中 向心加速度
v, r = 7.0, 20
a = v ** 2 / r
Q.append(mcn(2,
    r'一名學生在運動場的水平彎道上以勻速率 7.0 m s$^{-1}$ 踏單車，彎道半徑為 20 m。單車的加速度的量值是多少？',
    r'A student rides a bicycle at a constant speed of 7.0 m s$^{-1}$ round a level bend of radius 20 m at a sports ground. What is the magnitude of the acceleration of the bicycle?',
    [a, v / r, v ** 2 * r, 2 * a], 'a', 'A',
    r'速率不變但方向改變，有向心加速度 $a=\dfrac{v^2}{r}=\dfrac{49}{20}=%s$ m s$^{-2}$。0.350 漏了平方；980 把 $r$ 乘上去；4.90 把 20 m 當直徑。' % sf(a),
    r'The speed is constant but the direction changes, so there is a centripetal acceleration $a=\dfrac{v^2}{r}=\dfrac{49}{20}=%s$ m s$^{-2}$. 0.350 omits the square; 980 multiplies by $r$; 4.90 treats 20 m as the diameter.' % sf(a)))

# MC13 中 單車轉彎摩擦力
m, v, r = 75, 5.0, 10
F = m * v ** 2 / r
Q.append(mcn(2,
    r'一名送遞員連單車的總質量為 75 kg，以 5.0 m s$^{-1}$ 在水平路面上沿半徑 10 m 的彎道轉彎。路面對輪胎的摩擦力是多少？' + GZ,
    r'A delivery rider and his bicycle have a total mass of 75 kg and take a bend of radius 10 m on a level road at 5.0 m s$^{-1}$. What is the friction from the road on the tyres? ' + GE,
    [F, m * v / r, m * v ** 2 / 20, m * G], 'N', 'D',
    r'$f=\dfrac{mv^2}{r}=\dfrac{75(5.0)^2}{10}=%s$ N。37.5 N 漏了平方；93.8 N 把 10 m 當直徑；736 N 是重量，與向心力無關。' % sf(F),
    r'$f=\dfrac{mv^2}{r}=\dfrac{75(5.0)^2}{10}=%s$ N. 37.5 N omits the square; 93.8 N treats 10 m as the diameter; 736 N is the weight, which is not the centripetal force.' % sf(F)))

# MC14 難 公路傾斜彎道
r, vd = 200, 25
thd = deg(math.atan(vd ** 2 / (r * G)))
Q.append(mst(3,
    r'公路上一條半徑 200 m 的彎道設計為傾斜路面，使以 25 m s$^{-1}$ 行駛的汽車不需要沿斜面的摩擦力。以下哪些陳述是正確的？\par (1) 路面與水平所成的角約為 %s$^\circ$。\par (2) 汽車以 30 m s$^{-1}$ 行駛時，路面對汽車的摩擦力沿斜面向下。\par (3) 汽車以 20 m s$^{-1}$ 行駛時，路面對汽車的摩擦力沿斜面向上。' % sf(thd, 3) + GZ,
    r'A bend of radius 200 m on a highway is banked so that a car travelling at 25 m s$^{-1}$ needs no friction along the slope. Which of the following statements is/are correct?\par (1) The road makes an angle of about %s$^\circ$ with the horizontal.\par (2) When a car travels at 30 m s$^{-1}$, the friction from the road on the car acts down the slope.\par (3) When a car travels at 20 m s$^{-1}$, the friction from the road on the car acts up the slope. ' % sf(thd, 3) + GE,
    '123', ['1', '12', '23'], 'B',
    r'$\tan\theta=\dfrac{25^2}{200(9.81)}=%s$，$\theta=%s^\circ$，(1) 正確。速率較高時 $R$ 的水平分量不足，汽車有向上滑的趨勢，摩擦力沿斜面向下以增加向心力，(2) 正確。速率較低時汽車有向下滑的趨勢，摩擦力沿斜面向上，(3) 正確。' % (sf(vd ** 2 / (r * G)), sf(thd, 3)),
    r'$\tan\theta=\dfrac{25^2}{200(9.81)}=%s$, $\theta=%s^\circ$: (1) is correct. At a higher speed the horizontal component of $R$ is not enough; the car tends to slide up, so friction acts down the slope to add to the centripetal force: (2) is correct. At a lower speed the car tends to slide down, so friction acts up the slope: (3) is correct.' % (sf(vd ** 2 / (r * G)), sf(thd, 3))))

# MC15 難 飛椅：空椅與坐滿的椅
Q.append(mc(3,
    r'「飛椅」的兩張相同座椅以相同長度的鏈懸掛在轉臂的相同位置。一張是空椅，另一張坐了一名成年人。機動遊戲勻速轉動時，兩條鏈與豎直線所成的角度有甚麼關係？（鏈的質量可略去不計。）',
    r'Two identical seats of a “chair-o-plane” hang from the same position on the arms by chains of the same length. One seat is empty and the other carries an adult. When the ride rotates uniformly, how do the angles between the two chains and the vertical compare? (Neglect the mass of the chains.)',
    ('兩個角度相同', 'The two angles are equal.'),
    [('坐了人的座椅的角度較大', 'The angle for the occupied seat is larger.'),
     ('空椅的角度較大', 'The angle for the empty seat is larger.'),
     ('坐了人的座椅的鏈保持豎直', 'The chain of the occupied seat stays vertical.')], 'C',
    r'$T\cos\theta=mg$，$T\sin\theta=mr\omega^2$，得 $\tan\theta=\dfrac{r\omega^2}{g}$，其中 $r$ 只由 $\theta$ 及鏈長決定，與質量無關。兩張座椅的 $\omega$ 相同，所以角度相同。較重的座椅所需向心力較大，但鏈的張力也按比例較大。',
    r'$T\cos\theta=mg$ and $T\sin\theta=mr\omega^2$ give $\tan\theta=\dfrac{r\omega^2}{g}$, where $r$ depends only on $\theta$ and the chain length, not on mass. Both seats have the same $\omega$, so the angles are equal. The heavier seat needs a larger centripetal force, but the tension is larger in the same proportion.'))

# MC16 難 最高速率時的傾角
fm, m, r = 530, 90, 8.0
tt = fm / (m * G)
th = deg(math.atan(tt))
Q.append(mc(3,
    r'一名單車手連單車的總質量為 90 kg，在水平路面上沿半徑 8.0 m 的彎道轉彎。路面可提供的最大摩擦力為 530 N。當他以不打滑的最高速率轉彎時，單車與豎直線所成的傾角是多少？（路面對單車的合力通過重心。）' + GZ,
    r'A cyclist and bicycle have a total mass of 90 kg and take a bend of radius 8.0 m on a level road. The road can provide a maximum friction of 530 N. When he takes the bend at the maximum speed without skidding, what is the angle between the bicycle and the vertical? (The resultant force from the road on the bicycle passes through the centre of gravity.) ' + GE,
    sf(th, 3) + r'$^\circ$', [sf(90 - th, 3) + r'$^\circ$', sf(deg(math.asin(tt)), 3) + r'$^\circ$', sf(deg(math.acos(tt)), 3) + r'$^\circ$'], 'A',
    r'最高速率時 $f=f_\text{max}=530$ N，$R=mg=883$ N。路面的合力通過重心，即沿單車方向，與豎直線成 $\theta$，所以 $\tan\theta=\dfrac{f}{R}=\dfrac{530}{90(9.81)}=%s$，$\theta=%s^\circ$（不需先求速率）。$%s^\circ$ 是與水平所成的角；$%s^\circ$ 錯用 $\sin$；$%s^\circ$ 錯用 $\cos$。' % (sf(tt), sf(th, 3), sf(90 - th, 3), sf(deg(math.asin(tt)), 3), sf(deg(math.acos(tt)), 3)),
    r'At the maximum speed $f=f_\text{max}=530$ N and $R=mg=883$ N. The resultant road force passes through the centre of gravity, i.e. it lies along the bicycle at $\theta$ to the vertical, so $\tan\theta=\dfrac{f}{R}=\dfrac{530}{90(9.81)}=%s$, $\theta=%s^\circ$ (the speed is not needed). $%s^\circ$ is the angle to the horizontal; $%s^\circ$ wrongly uses $\sin$; $%s^\circ$ wrongly uses $\cos$.' % (sf(tt), sf(th, 3), sf(90 - th, 3), sf(deg(math.asin(tt)), 3), sf(deg(math.acos(tt)), 3))))

# MC17 易 質量加倍
Q.append(mc(1,
    r'一輛貨車空載時以速率 $v$ 駛過某水平彎道。貨車載貨後總質量加倍，以相同速率駛過同一彎道。路面須提供的摩擦力變為原來的多少倍？',
    r'An empty van takes a level bend at speed $v$. After loading, its total mass is doubled and it takes the same bend at the same speed. By what factor does the friction that the road must provide change?',
    ('2 倍', '2 times'), [('$\\dfrac{1}{2}$ 倍', '$\\dfrac{1}{2}$ times'), ('不變', 'unchanged'), ('4 倍', '4 times')], 'D',
    r'$f=\dfrac{mv^2}{r}$，$v$、$r$ 不變，$f\propto m$，所以變為 2 倍。4 倍是把 $m$ 錯當平方；「不變」以為向心力與質量無關。',
    r'$f=\dfrac{mv^2}{r}$ with $v$ and $r$ unchanged, so $f\propto m$: it doubles. 4 times wrongly squares $m$; “unchanged” assumes the centripetal force does not depend on mass.'))

# ---------------- horiz SQ ----------------
# SQ1 中 單車傾斜轉彎
m, r, v = 70, 15, 6.0
f = m * v ** 2 / r
R = m * G
th = deg(math.atan(f / R))
Q.append(sq(2,
    r'一名學生連單車的總質量為 70 kg，以 6.0 m s$^{-1}$ 在水平路面上沿半徑 15 m 的彎道轉彎，單車向彎內傾斜，與豎直線成 $\theta$。圖中所示為單車的正視圖，G 為重心，$R$、$f$ 和 $W$ 分別為正向反作用力、摩擦力和重量。' + GZ,
    r'A student and bicycle have a total mass of 70 kg and take a bend of radius 15 m on a level road at 6.0 m s$^{-1}$. The bicycle leans towards the inside of the bend at $\theta$ to the vertical. The figure shows the front view, where G is the centre of gravity and $R$, $f$ and $W$ are the normal reaction, friction and weight respectively. ' + GE,
    [P(1, 1, r'哪一個力提供所需的向心力？', r'Which force provides the centripetal force needed?',
       r'摩擦力 $f$ \quad 1', r'The friction $f$ \quad 1', '1'),
     P(2, 2, r'求 $f$ 及 $R$ 的量值。', r'Find the magnitudes of $f$ and $R$.',
       r'$f=\dfrac{mv^2}{r}=\dfrac{70(6.0)^2}{15}=%s$ N \quad 1A\\$R=mg=%s$ N \quad 1A' % (sf(f), sf(R)),
       r'$f=\dfrac{mv^2}{r}=\dfrac{70(6.0)^2}{15}=%s$ N \quad 1A\\$R=mg=%s$ N \quad 1A' % (sf(f), sf(R)), '1A+1A'),
     P(2, 2, r'$R$ 和 $f$ 的合力須沿單車方向通過 G。求 $\theta$。', r'The resultant of $R$ and $f$ must act along the bicycle through G. Find $\theta$.',
       r'$R$ 與 $f$ 的合力通過 G，即沿單車方向，與豎直線成 $\theta$：$\tan\theta=\dfrac{f}{R}=\dfrac{%s}{%s}$ \quad 1M\\$\theta=%s^\circ$ \quad 1A' % (sf(f), sf(R), sf(th, 3)),
       r'The resultant of $R$ and $f$ passes through G, i.e. along the bicycle at $\theta$ to the vertical: $\tan\theta=\dfrac{f}{R}=\dfrac{%s}{%s}$ \quad 1M\\$\theta=%s^\circ$ \quad 1A' % (sf(f), sf(R), sf(th, 3)), '1M+1A'),
     P(2, 2, r'解釋若單車手轉彎時保持單車豎直，會發生甚麼事。', r'Explain what would happen if the cyclist kept the bicycle upright while turning.',
       r'$f$ 作用於輪胎底部，對 G 產生力矩。 \quad 1\\力矩使單車向彎外翻倒（傾斜時 $R$ 與 $f$ 的合力通過 G，沒有淨力矩）。 \quad 1',
       r'$f$ acts at the bottom of the tyre and produces a moment about G. \quad 1\\This moment would topple the bicycle outwards (when leaning, the resultant of $R$ and $f$ passes through G, so there is no net moment). \quad 1', '1+1')],
    **figs(fig_lean, 14)))

# SQ2 中 場地單車館
th, r = 42, 28
t = math.radians(th)
v = math.sqrt(r * G * math.tan(t))
Q.append(sq(2,
    r'場地單車館的彎道賽道很陡，與水平成 $42^\circ$。一名單車手沿半徑 28 m 的水平圓周行駛。圖中所示為賽道的橫切面，圓心在左方。' + GZ,
    r'The bends of a velodrome are steeply banked at $42^\circ$ to the horizontal. A cyclist rides along a horizontal circle of radius 28 m. The figure shows a cross-section of the track with the centre of the circle on the left. ' + GE,
    [P(2, 3, r'若賽道沒有對單車提供沿斜面的摩擦力，寫出單車（連車手）在豎直及水平方向的方程，並以此求單車手的速率。', r'If the track exerts no friction along the slope, write down the equations for the bicycle (with rider) in the vertical and horizontal directions, and hence find the speed of the cyclist.',
       r'$R\cos42^\circ=mg$，$R\sin42^\circ=\dfrac{mv^2}{r}$ \quad 1M\\$v=\sqrt{rg\tan42^\circ}=\sqrt{28(9.81)\tan42^\circ}=%s$ m s$^{-1}$ \quad 1A' % sf(v),
       r'$R\cos42^\circ=mg$, $R\sin42^\circ=\dfrac{mv^2}{r}$ \quad 1M\\$v=\sqrt{rg\tan42^\circ}=\sqrt{28(9.81)\tan42^\circ}=%s$ m s$^{-1}$ \quad 1A' % sf(v), '1M+1A'),
     P(2, 2, r'解釋為何場地單車館的彎道要造得這麼陡。', r'Explain why the bends of a velodrome are built so steeply.',
       r'單車手在彎道上速率很高，所需的向心力很大。 \quad 1\\斜度大時 $R$ 的水平分量大，不需依靠輪胎的摩擦力便可提供向心力。 \quad 1',
       r'Cyclists ride the bends at high speed, so a large centripetal force is needed. \quad 1\\With a steep bank the horizontal component of $R$ is large and can provide the centripetal force without relying on tyre friction. \quad 1', '1+1'),
     P(2, 2, r'一名初學者以遠低於 (a) 的速率在同一位置行駛。他有甚麼滑動趨勢？賽道對他的摩擦力指向哪方？', r'A beginner rides at the same position at a speed much lower than that in (a). Which way does he tend to slide? In which direction does the friction from the track act on him?',
       r'有沿斜面向下（向圓心）滑的趨勢。 \quad 1\\摩擦力沿斜面向上。 \quad 1',
       r'He tends to slide down the slope (towards the centre). \quad 1\\Friction acts up the slope. \quad 1', '1+1')],
    **figs(fig_bank, 42, r'$42^\circ$', 'rider')))

# SQ3 中 飛椅
arm, Lc, th = 3.0, 4.0, 30
t = math.radians(th)
r = arm + Lc * math.sin(t)
v = math.sqrt(r * G * math.tan(t))
Tp = 2 * PI * r / v
m = 60
Tn = m * G / math.cos(t)
Q.append(sq(2,
    r'「飛椅」的轉臂長 3.0 m（由中心柱的轉軸量起），座椅以長 4.0 m 的鏈懸掛在轉臂末端。機動遊戲勻速轉動時，鏈與豎直線成 $30^\circ$。座椅連乘客的質量為 60 kg，鏈的質量可略去不計。' + GZ,
    r'The arm of a “chair-o-plane” is 3.0 m long (measured from the axis of the central pole), and a seat hangs from the end of the arm by a chain 4.0 m long. When the ride rotates uniformly, the chain makes $30^\circ$ with the vertical. The seat and passenger have a mass of 60 kg; neglect the mass of the chain. ' + GE,
    [P(1, 2, r'求座椅作圓周運動的半徑。', r'Find the radius of the circle in which the seat moves.',
       r'$r=3.0+4.0\sin30^\circ=%s$ m \quad 1A' % sf(r, 2),
       r'$r=3.0+4.0\sin30^\circ=%s$ m \quad 1A' % sf(r, 2), '1A'),
     P(2, 3, r'求鏈的張力。', r'Find the tension in the chain.',
       r'$T\cos30^\circ=mg$ \quad 1M\\$T=\dfrac{60(9.81)}{\cos30^\circ}=%s$ N \quad 1A' % sf(Tn),
       r'$T\cos30^\circ=mg$ \quad 1M\\$T=\dfrac{60(9.81)}{\cos30^\circ}=%s$ N \quad 1A' % sf(Tn), '1M+1A'),
     P(3, 3, r'求座椅的速率及機動遊戲的周期。', r'Find the speed of the seat and the period of the ride.',
       r'$T\sin30^\circ=\dfrac{mv^2}{r}$，$\tan30^\circ=\dfrac{v^2}{rg}$ \quad 1M\\$v=\sqrt{5.0(9.81)\tan30^\circ}=%s$ m s$^{-1}$ \quad 1A\\周期 $=\dfrac{2\pi(5.0)}{%s}=%s$ s \quad 1A' % (sf(v), sf(v), sf(Tp)),
       r'$T\sin30^\circ=\dfrac{mv^2}{r}$, $\tan30^\circ=\dfrac{v^2}{rg}$ \quad 1M\\$v=\sqrt{5.0(9.81)\tan30^\circ}=%s$ m s$^{-1}$ \quad 1A\\Period $=\dfrac{2\pi(5.0)}{%s}=%s$ s \quad 1A' % (sf(v), sf(v), sf(Tp)), '1M+2A')],
    **figs(fig_chair, 30, '3.0 m', '4.0 m')))

# SQ4 難 轉筒
r, Tp, m = 2.5, 1.8, 60
v = 2 * PI * r / Tp
N = m * v ** 2 / r
wmin = math.sqrt(2 * G / r)
Q.append(sq(3,
    r'遊樂場「轉筒」的圓筒半徑為 2.5 m，繞豎直軸轉動，每 1.8 s 轉一圈。地板降下後，一名質量 60 kg 的遊客緊貼在豎直內壁上，沒有滑下。' + GZ,
    r'The cylinder of a “rotor” ride has a radius of 2.5 m and rotates about a vertical axis, making one revolution every 1.8 s. After the floor is lowered, a visitor of mass 60 kg stays pressed against the vertical wall without sliding down. ' + GE,
    [P(1, 2, r'求遊客的速率。', r'Find the speed of the visitor.',
       r'$v=\dfrac{2\pi(2.5)}{1.8}=%s$ m s$^{-1}$ \quad 1A' % sf(v),
       r'$v=\dfrac{2\pi(2.5)}{1.8}=%s$ m s$^{-1}$ \quad 1A' % sf(v), '1A'),
     P(2, 2, r'求內壁對遊客的正向反作用力。', r'Find the normal reaction from the wall on the visitor.',
       r'$R=\dfrac{mv^2}{r}=\dfrac{60(%s)^2}{2.5}$ \quad 1M\\$=%s$ N \quad 1A' % (sf(v), sf(N)),
       r'$R=\dfrac{mv^2}{r}=\dfrac{60(%s)^2}{2.5}$ \quad 1M\\$=%s$ N \quad 1A' % (sf(v), sf(N)), '1M+1A'),
     P(1, 2, r'寫出內壁對遊客的摩擦力的量值及方向。', r'State the magnitude and direction of the friction from the wall on the visitor.',
       r'$f=mg=%s$ N，豎直向上 \quad 1A' % sf(m * G),
       r'$f=mg=%s$ N, vertically upwards \quad 1A' % sf(m * G), '1A'),
     P(3, 3, r'內壁可提供的最大摩擦力是正向反作用力的 0.50 倍。求遊客不滑下時圓筒的最小角速度，並解釋為何這個值對任何質量的遊客都相同。', r'The maximum friction that the wall can provide is 0.50 times the normal reaction. Find the minimum angular speed of the cylinder for the visitor not to slide down, and explain why this value is the same for visitors of any mass.',
       r'$0.50\,mr\omega^2=mg$ \quad 1M\\$\omega=\sqrt{\dfrac{9.81}{0.50(2.5)}}=%s$ rad s$^{-1}$ \quad 1A\\方程兩邊都有 $m$，可以消去，所以與質量無關。 \quad 1' % sf(wmin),
       r'$0.50\,mr\omega^2=mg$ \quad 1M\\$\omega=\sqrt{\dfrac{9.81}{0.50(2.5)}}=%s$ rad s$^{-1}$ \quad 1A\\$m$ appears on both sides and cancels, so it does not depend on mass. \quad 1' % sf(wmin), '1M+1A+1')],
    **figs(fig_rotor, '2.5 m')))

# SQ5 易 數據表：迴旋處
m, r = 1000, 30
vs = [5.0, 10.0, 15.0, 20.0]
Fs = [m * x ** 2 / r for x in vs]
fmax = 8000
vmax = math.sqrt(fmax * r / m)
Q.append(sq(1,
    r'一輛質量 1000 kg 的汽車在半徑 30 m 的水平迴旋處上行駛。下表列出汽車以不同速率行駛時所需的向心力，其中兩格尚未填上。路面對輪胎可提供的最大摩擦力為 8000 N。',
    r'A car of mass 1000 kg travels round a level roundabout of radius 30 m. The table lists the centripetal force needed at different speeds; two entries are missing. The road can provide a maximum friction of 8000 N on the tyres.',
    [P(2, 2, r'求表中 $X$ 和 $Y$ 的值。', r'Find the values of $X$ and $Y$ in the table.',
       r'$X=\dfrac{1000(10.0)^2}{30}=%s$ N \quad 1A\\$Y=\dfrac{1000(20.0)^2}{30}=%s$ N \quad 1A' % (sf(Fs[1]), sf(Fs[3])),
       r'$X=\dfrac{1000(10.0)^2}{30}=%s$ N \quad 1A\\$Y=\dfrac{1000(20.0)^2}{30}=%s$ N \quad 1A' % (sf(Fs[1]), sf(Fs[3])), '1A+1A'),
     P(2, 2, r'求汽車在迴旋處上不打滑的最高速率。', r'Find the maximum speed at which the car can travel round the roundabout without skidding.',
       r'$8000=\dfrac{1000v^2}{30}$ \quad 1M\\$v=%s$ m s$^{-1}$ \quad 1A' % sf(vmax),
       r'$8000=\dfrac{1000v^2}{30}$ \quad 1M\\$v=%s$ m s$^{-1}$ \quad 1A' % sf(vmax), '1M+1A'),
     P(2, 2, r'描述並解釋汽車以 20.0 m s$^{-1}$ 駛入迴旋處時的情況。', r'Describe and explain what happens if the car enters the roundabout at 20.0 m s$^{-1}$.',
       r'所需向心力（%s N）大於最大摩擦力 8000 N。 \quad 1\\汽車無法沿原來的圓周行駛，會沿較大半徑的路徑向迴旋處外側滑出。 \quad 1' % sf(Fs[3]),
       r'The centripetal force needed (%s N) is greater than the maximum friction of 8000 N. \quad 1\\The car cannot follow the circle and skids outwards along a path of larger radius. \quad 1' % sf(Fs[3]), '1+1')],
    fig_zh=table([('速率 / m s$^{-1}$', ['5.0', '10.0', '15.0', '20.0']), ('所需向心力 / N', [sf(Fs[0]), r'$X$', sf(Fs[2]), r'$Y$'])], hw=3.4, cw=1.4),
    fig_en=table([('speed / m s$^{-1}$', ['5.0', '10.0', '15.0', '20.0']), ('centripetal force / N', [sf(Fs[0]), r'$X$', sf(Fs[2]), r'$Y$'])], hw=3.8, cw=1.4)))

# SQ6 難 公路傾斜彎道（有摩擦）
r, thd, m, v = 150, 12, 1200, 25
t = math.radians(thd)
v0 = math.sqrt(r * G * math.tan(t))
ac = v ** 2 / r
fr = m * (ac * math.cos(t) - G * math.sin(t))
Nn = m * (G * math.cos(t) + ac * math.sin(t))
Q.append(sq(3,
    r'公路上一條半徑 150 m 的彎道路面向彎內傾斜，與水平成 $12^\circ$。一輛質量 1200 kg 的汽車在彎道上行駛。' + GZ,
    r'A bend of radius 150 m on a highway is banked towards the inside at $12^\circ$ to the horizontal. A car of mass 1200 kg travels round the bend. ' + GE,
    [P(2, 2, r'求汽車不需要沿斜面摩擦力的速率（設計速率）。', r'Find the speed at which the car needs no friction along the slope (the design speed).',
       r'$\tan12^\circ=\dfrac{v^2}{rg}$ \quad 1M\\$v=\sqrt{150(9.81)\tan12^\circ}=%s$ m s$^{-1}$ \quad 1A' % sf(v0),
       r'$\tan12^\circ=\dfrac{v^2}{rg}$ \quad 1M\\$v=\sqrt{150(9.81)\tan12^\circ}=%s$ m s$^{-1}$ \quad 1A' % sf(v0), '1M+1A'),
     P(4, 5, r'汽車以 25 m s$^{-1}$ 行駛而沒有滑動。路面對汽車的摩擦力 $f$ 沿斜面指向哪方？求 $f$ 及正向反作用力 $R$ 的量值。', r'The car travels at 25 m s$^{-1}$ without sliding. In which direction along the slope does the friction $f$ from the road act? Find the magnitudes of $f$ and the normal reaction $R$.',
       r'25 m s$^{-1}$ 高於設計速率，$f$ 沿斜面向下。 \quad 1\\豎直：$R\cos12^\circ-f\sin12^\circ=mg$；水平：$R\sin12^\circ+f\cos12^\circ=\dfrac{mv^2}{r}$ \quad 1M\\（或沿斜面及垂直於斜面分解：$f+mg\sin12^\circ=\dfrac{mv^2}{r}\cos12^\circ$，$R-mg\cos12^\circ=\dfrac{mv^2}{r}\sin12^\circ$）\\解得 $f=m\left(\dfrac{v^2}{r}\cos12^\circ-g\sin12^\circ\right)=%s$ N \quad 1A\\$R=m\left(g\cos12^\circ+\dfrac{v^2}{r}\sin12^\circ\right)=%s$ N \quad 1A' % (sf(fr), sf(Nn)),
       r'25 m s$^{-1}$ is above the design speed, so $f$ acts down the slope. \quad 1\\Vertical: $R\cos12^\circ-f\sin12^\circ=mg$; horizontal: $R\sin12^\circ+f\cos12^\circ=\dfrac{mv^2}{r}$ \quad 1M\\(or resolving along and perpendicular to the slope: $f+mg\sin12^\circ=\dfrac{mv^2}{r}\cos12^\circ$, $R-mg\cos12^\circ=\dfrac{mv^2}{r}\sin12^\circ$)\\Solving: $f=m\left(\dfrac{v^2}{r}\cos12^\circ-g\sin12^\circ\right)=%s$ N \quad 1A\\$R=m\left(g\cos12^\circ+\dfrac{v^2}{r}\sin12^\circ\right)=%s$ N \quad 1A' % (sf(fr), sf(Nn)), '1+1M+2A'),
     P(1, 2, r'解釋為何把彎道造成傾斜可令汽車在雨天較安全。', r'Explain why banking the bend makes it safer for cars on rainy days.',
       r'正向反作用力的水平分量提供部分（或全部）向心力，汽車較少依靠雨天時減少了的摩擦力，較不易打滑。 \quad 1',
       r'The horizontal component of the normal reaction provides part (or all) of the centripetal force, so the car relies less on friction, which is reduced in the rain, and is less likely to skid. \quad 1', '1')],
    **figs(fig_bank, 12, r'$12^\circ$')))

# SQ7 中 小型賽車場
m, fm = 200, 2600
r1, r2 = 12, 25
v1, v2 = math.sqrt(fm * r1 / m), math.sqrt(fm * r2 / m)
t1 = PI * r1 / v1
Q.append(sq(2,
    r'一條小型賽車（go-kart）跑道在水平地面上，有兩個彎位，可視為半徑 12 m 和 25 m 的圓弧。賽車連車手的質量為 200 kg，路面對輪胎可提供的最大摩擦力為 2600 N。',
    r'A go-kart track on level ground has two bends that can be treated as circular arcs of radii 12 m and 25 m. The go-kart and driver have a mass of 200 kg, and the road can provide a maximum friction of 2600 N on the tyres.',
    [P(3, 3, r'求賽車在兩個彎位上不打滑的最高速率。', r'Find the maximum speeds at which the go-kart can take the two bends without skidding.',
       r'$f_\text{max}=\dfrac{mv^2}{r}$ \quad 1M\\12 m：$v=\sqrt{\dfrac{2600\times12}{200}}=%s$ m s$^{-1}$ \quad 1A\\25 m：$v=%s$ m s$^{-1}$ \quad 1A' % (sf(v1), sf(v2)),
       r'$f_\text{max}=\dfrac{mv^2}{r}$ \quad 1M\\12 m: $v=\sqrt{\dfrac{2600\times12}{200}}=%s$ m s$^{-1}$ \quad 1A\\25 m: $v=%s$ m s$^{-1}$ \quad 1A' % (sf(v1), sf(v2)), '1M+2A'),
     P(2, 2, r'車手在直路上以 17 m s$^{-1}$ 行駛，之後駛入 12 m 的彎位。解釋他為何要在入彎前減速。', r'The driver travels at 17 m s$^{-1}$ on a straight section before entering the 12 m bend. Explain why he must slow down before entering the bend.',
       r'以 17 m s$^{-1}$ 轉 12 m 的彎所需的向心力大於 2600 N（超過最高速率 %s m s$^{-1}$）。 \quad 1\\摩擦力不足以提供向心力，賽車會向彎外滑出。 \quad 1' % sf(v1),
       r'Taking the 12 m bend at 17 m s$^{-1}$ needs a centripetal force greater than 2600 N (above the maximum speed of %s m s$^{-1}$). \quad 1\\Friction cannot provide this, so the go-kart would skid outwards. \quad 1' % sf(v1), '1+1'),
     P(1, 2, r'12 m 的彎位是半個圓周。求賽車以最高速率通過這個彎位所需的時間。', r'The 12 m bend is a semicircle. Find the time taken to go round it at the maximum speed.',
       r'$t=\dfrac{\pi(12)}{%s}=%s$ s \quad 1A' % (sf(v1), sf(t1)),
       r'$t=\dfrac{\pi(12)}{%s}=%s$ s \quad 1A' % (sf(v1), sf(t1)), '1A')]))

# SQ8 易 兒童轉盤
rpm, m = 10, 32
w = rpm * 2 * PI / 60
f2 = m * 2.0 * w ** 2
f3 = m * 3.0 * w ** 2
Q.append(sq(1,
    r'公園的兒童轉盤以每分鐘 10 轉的轉速在水平面上勻速轉動。一名質量 32 kg 的小孩坐在轉盤上的 A 點，與轉軸 O 相距 2.0 m，相對轉盤沒有滑動。轉盤對小孩可提供的最大摩擦力為 100 N。圖中所示為俯視圖。',
    r'A children’s roundabout in a park rotates uniformly in a horizontal plane at 10 revolutions per minute. A child of mass 32 kg sits at point A on it, 2.0 m from the axis O, without slipping. The roundabout can provide a maximum friction of 100 N on the child. The figure shows the top view.',
    [P(1, 2, r'求轉盤的角速度。', r'Find the angular speed of the roundabout.',
       r'$\omega=\dfrac{10\times2\pi}{60}=%s$ rad s$^{-1}$ \quad 1A' % sf(w),
       r'$\omega=\dfrac{10\times2\pi}{60}=%s$ rad s$^{-1}$ \quad 1A' % sf(w), '1A'),
     P(2, 2, r'求轉盤對小孩的摩擦力。', r'Find the friction from the roundabout on the child.',
       r'$f=mr\omega^2=32(2.0)(%s)^2$ \quad 1M\\$=%s$ N \quad 1A' % (sf(w), sf(f2)),
       r'$f=mr\omega^2=32(2.0)(%s)^2$ \quad 1M\\$=%s$ N \quad 1A' % (sf(w), sf(f2)), '1M+1A'),
     P(2, 2, r'小孩移到與 O 相距 3.0 m 的 B 點。轉速不變，他會否滑動？試以計算說明。', r'The child moves to point B, 3.0 m from O. The rate of rotation is unchanged. Will he slip? Show your calculation.',
       r'所需 $f=32(3.0)(%s)^2=%s$ N \quad 1A\\大於 100 N，摩擦力不足，小孩會滑動。 \quad 1' % (sf(w), sf(f3)),
       r'Required $f=32(3.0)(%s)^2=%s$ N \quad 1A\\This exceeds 100 N, so friction is not enough and the child will slip. \quad 1' % (sf(w), sf(f3)), '1A+1')],
    **figs(fig_top, [('A', 0.6, 200, '2.0 m'), ('B', 0.9, 30, '3.0 m')], Rdisc=2.0)))

# SQ9 難 波浪飛椅：由角度求周期
th, r, m = 50, 8.0, 70
t = math.radians(th)
w = math.sqrt(G * math.tan(t) / r)
Tp = 2 * PI / w
Tn = m * G / math.cos(t)
Q.append(sq(3,
    r'一名學生乘坐「波浪飛椅」時，用手機程式量得懸掛座椅的鏈與豎直線成 $50^\circ$，座椅沿半徑 8.0 m 的水平圓周勻速運動。座椅連學生的質量為 70 kg，鏈的質量可略去不計。' + GZ,
    r'While riding a “wave swinger”, a student uses a mobile phone app to measure that the chain holding the seat makes $50^\circ$ with the vertical. The seat moves uniformly along a horizontal circle of radius 8.0 m. The seat and student have a mass of 70 kg; neglect the mass of the chain. ' + GE,
    [P(2, 3, r'求鏈的張力。', r'Find the tension in the chain.',
       r'$T\cos50^\circ=mg$ \quad 1M\\$T=\dfrac{70(9.81)}{\cos50^\circ}=%s$ N \quad 1A' % sf(Tn),
       r'$T\cos50^\circ=mg$ \quad 1M\\$T=\dfrac{70(9.81)}{\cos50^\circ}=%s$ N \quad 1A' % sf(Tn), '1M+1A'),
     P(3, 3, r'求機動遊戲的角速度及周期。', r'Find the angular speed and the period of the ride.',
       r'$T\sin50^\circ=mr\omega^2$，$\tan50^\circ=\dfrac{r\omega^2}{g}$ \quad 1M\\$\omega=\sqrt{\dfrac{9.81\tan50^\circ}{8.0}}=%s$ rad s$^{-1}$ \quad 1A\\周期 $=\dfrac{2\pi}{%s}=%s$ s \quad 1A' % (sf(w), sf(w), sf(Tp)),
       r'$T\sin50^\circ=mr\omega^2$, $\tan50^\circ=\dfrac{r\omega^2}{g}$ \quad 1M\\$\omega=\sqrt{\dfrac{9.81\tan50^\circ}{8.0}}=%s$ rad s$^{-1}$ \quad 1A\\Period $=\dfrac{2\pi}{%s}=%s$ s \quad 1A' % (sf(w), sf(w), sf(Tp)), '1M+2A'),
     P(2, 2, r'學生發現旁邊的空座椅的鏈也與豎直線成 $50^\circ$。解釋原因。', r'The student notices that the chain of an empty seat next to her also makes $50^\circ$ with the vertical. Explain why.',
       r'由 (b)，$\tan\theta=\dfrac{r\omega^2}{g}$，式中沒有質量。 \quad 1\\兩張座椅的 $\omega$ 相同、懸掛方式相同，所以角度相同。 \quad 1',
       r'From (b), $\tan\theta=\dfrac{r\omega^2}{g}$, which does not contain the mass. \quad 1\\Both seats have the same $\omega$ and hang in the same way, so the angles are equal. \quad 1', '1+1')],
    **figs(fig_chair, 50)))

# SQ10 中 電單車賽傾角
th, r, m = 45, 40, 250
v = math.sqrt(r * G * math.tan(math.radians(th)))
f = m * G * math.tan(math.radians(th))
Q.append(sq(2,
    r'在電單車賽中，車手在水平彎道上轉彎時，車身與豎直線的傾角可達 $45^\circ$。設彎道半徑為 40 m，電單車連車手的質量為 250 kg，路面對電單車的合力通過重心。' + GZ,
    r'In motorcycle racing, a rider can lean at up to $45^\circ$ to the vertical when taking a level bend. The bend has a radius of 40 m, the motorcycle and rider have a mass of 250 kg, and the resultant force from the road on the motorcycle passes through the centre of gravity. ' + GE,
    [P(2, 3, r'求以 $45^\circ$ 傾角轉彎時電單車的速率。', r'Find the speed of the motorcycle when it leans at $45^\circ$.',
       r'摩擦力提供向心力 $f=\dfrac{mv^2}{r}$，$R=mg$；合力通過重心，即沿車身方向：$\tan45^\circ=\dfrac{f}{R}=\dfrac{v^2}{rg}$ \quad 1M\\$v=\sqrt{40(9.81)(1)}=%s$ m s$^{-1}$ \quad 1A' % sf(v),
       r'Friction provides the centripetal force, $f=\dfrac{mv^2}{r}$, and $R=mg$; the resultant passes through the centre of gravity, i.e. along the motorcycle: $\tan45^\circ=\dfrac{f}{R}=\dfrac{v^2}{rg}$ \quad 1M\\$v=\sqrt{40(9.81)(1)}=%s$ m s$^{-1}$ \quad 1A' % sf(v), '1M+1A'),
     P(2, 2, r'求路面須提供的摩擦力，並與正向反作用力比較。', r'Find the friction that the road must provide, and compare it with the normal reaction.',
       r'$f=mg\tan45^\circ=%s$ N \quad 1A\\$R=mg=%s$ N，摩擦力與正向反作用力相等。 \quad 1A' % (sf(f), sf(m * G)),
       r'$f=mg\tan45^\circ=%s$ N \quad 1A\\$R=mg=%s$ N, so the friction equals the normal reaction. \quad 1A' % (sf(f), sf(m * G)), '1A+1A'),
     P(1, 2, r'在濕滑的路面上，車手為何不能以相同的傾角轉彎？', r'Why can the rider not lean at the same angle on a wet road?',
       r'濕滑路面可提供的最大摩擦力較小，不足以提供這麼大的向心力，電單車會打滑。 \quad 1',
       r'A wet road can provide a smaller maximum friction, which is not enough for such a large centripetal force, so the motorcycle would skid. \quad 1', '1')],
    **figs(fig_lean, 45)))

# ---------------- horiz S ----------------
m, v, r = 85, 4.0, 6.0
f = m * v ** 2 / r
Q.append(s(1, 2, 3,
    r'一名單車手連單車的總質量為 85 kg，以 4.0 m s$^{-1}$ 在水平路面上沿半徑 6.0 m 的彎道轉彎。求路面對輪胎的摩擦力。',
    r'A cyclist and bicycle with a total mass of 85 kg take a bend of radius 6.0 m on a level road at 4.0 m s$^{-1}$. Find the friction from the road on the tyres.',
    r'$f=\dfrac{mv^2}{r}=\dfrac{85(4.0)^2}{6.0}$ \quad 1M\\$=%s$ N \quad 1A' % sf(f),
    r'$f=\dfrac{mv^2}{r}=\dfrac{85(4.0)^2}{6.0}$ \quad 1M\\$=%s$ N \quad 1A' % sf(f)))

r = 1500 * 15 ** 2 / 5000
Q.append(s(1, 2, 3,
    r'一輛質量 1500 kg 的汽車以 15 m s$^{-1}$ 在水平彎道上行駛，路面對輪胎的摩擦力為 5000 N。求彎道的半徑。',
    r'A car of mass 1500 kg travels round a level bend at 15 m s$^{-1}$. The friction from the road on the tyres is 5000 N. Find the radius of the bend.',
    r'$5000=\dfrac{1500(15)^2}{r}$ \quad 1M\\$r=%s$ m \quad 1A' % sf(r),
    r'$5000=\dfrac{1500(15)^2}{r}$ \quad 1M\\$r=%s$ m \quad 1A' % sf(r)))

v = math.sqrt(20 * G * math.tan(math.radians(45)))
Q.append(s(2, 2, 3,
    r'單車館的光滑彎道與水平成 $45^\circ$。單車手沿半徑 20 m 的水平圓周行駛，賽道沒有提供沿斜面的摩擦力。求單車手的速率。' + GZ,
    r'The smooth bend of a velodrome is banked at $45^\circ$ to the horizontal. A cyclist rides along a horizontal circle of radius 20 m and the track provides no friction along the slope. Find the speed of the cyclist. ' + GE,
    r'$\tan45^\circ=\dfrac{v^2}{rg}$ \quad 1M\\$v=\sqrt{20(9.81)}=%s$ m s$^{-1}$ \quad 1A' % sf(v),
    r'$\tan45^\circ=\dfrac{v^2}{rg}$ \quad 1M\\$v=\sqrt{20(9.81)}=%s$ m s$^{-1}$ \quad 1A' % sf(v)))

tt = 7.0 ** 2 / (7.5 * G)
th = deg(math.atan(tt))
Q.append(s(2, 2, 3,
    r'「飛椅」的座椅以 7.0 m s$^{-1}$ 沿半徑 7.5 m 的水平圓周勻速運動。求懸掛座椅的鏈與豎直線所成的角度（鏈的質量可略去不計）。' + GZ,
    r'A “chair-o-plane” seat moves uniformly at 7.0 m s$^{-1}$ along a horizontal circle of radius 7.5 m. Find the angle between the chain holding the seat and the vertical (neglect the mass of the chain). ' + GE,
    r'$\tan\theta=\dfrac{v^2}{rg}=\dfrac{7.0^2}{7.5(9.81)}=%s$ \quad 1M\\$\theta=%s^\circ$ \quad 1A' % (sf(tt), sf(th, 3)),
    r'$\tan\theta=\dfrac{v^2}{rg}=\dfrac{7.0^2}{7.5(9.81)}=%s$ \quad 1M\\$\theta=%s^\circ$ \quad 1A' % (sf(tt), sf(th, 3))))

w = math.sqrt(120 / (25 * 1.5))
rpm = w * 60 / (2 * PI)
Q.append(s(2, 3, 4,
    r'一名質量 25 kg 的小孩坐在兒童轉盤上，與轉軸相距 1.5 m。轉盤對小孩可提供的最大摩擦力為 120 N。求小孩不滑動時轉盤的最大角速度，並以每分鐘的轉數表示。',
    r'A child of mass 25 kg sits on a children’s roundabout, 1.5 m from the axis. The roundabout can provide a maximum friction of 120 N on the child. Find the maximum angular speed of the roundabout for the child not to slip, and express it in revolutions per minute.',
    r'$120=25(1.5)\omega^2$ \quad 1M\\$\omega=%s$ rad s$^{-1}$ \quad 1A\\$=\dfrac{%s\times60}{2\pi}=%s$ 轉每分鐘 \quad 1A' % (sf(w), sf(w), sf(rpm)),
    r'$120=25(1.5)\omega^2$ \quad 1M\\$\omega=%s$ rad s$^{-1}$ \quad 1A\\$=\dfrac{%s\times60}{2\pi}=%s$ revolutions per minute \quad 1A' % (sf(w), sf(w), sf(rpm))))

v = math.sqrt(18 * G * math.tan(math.radians(20)))
Q.append(s(3, 3, 4,
    r'一名單車手在水平路面上轉彎時，單車與豎直線成 $20^\circ$，路面對單車的合力通過重心。彎道半徑為 18 m。求單車的速率。' + GZ,
    r'A cyclist takes a bend on a level road with the bicycle at $20^\circ$ to the vertical; the resultant force from the road on the bicycle passes through the centre of gravity. The radius of the bend is 18 m. Find the speed of the bicycle. ' + GE,
    r'合力通過重心，即沿單車方向；摩擦力 $f=\dfrac{mv^2}{r}$，$R=mg$：$\tan20^\circ=\dfrac{f}{R}=\dfrac{mv^2/r}{mg}$ \quad 1M\\$v^2=18(9.81)\tan20^\circ$ \quad 1M\\$v=%s$ m s$^{-1}$ \quad 1A' % sf(v),
    r'The resultant passes through the centre of gravity, i.e. along the bicycle; friction $f=\dfrac{mv^2}{r}$ and $R=mg$: $\tan20^\circ=\dfrac{f}{R}=\dfrac{mv^2/r}{mg}$ \quad 1M\\$v^2=18(9.81)\tan20^\circ$ \quad 1M\\$v=%s$ m s$^{-1}$ \quad 1A' % sf(v)))

w = math.sqrt(900 / (60 * 2.4))
Q.append(s(2, 2, 3,
    r'在「轉筒」中，一名質量 60 kg 的遊客緊貼在半徑 2.4 m 的豎直內壁上，內壁對他的正向反作用力為 900 N。求圓筒的角速度及周期。',
    r'In a “rotor” ride, a visitor of mass 60 kg is pressed against the vertical wall of radius 2.4 m. The normal reaction from the wall on him is 900 N. Find the angular speed and the period of the cylinder.',
    r'$900=60(2.4)\omega^2$，$\omega=%s$ rad s$^{-1}$ \quad 1A\\周期 $=\dfrac{2\pi}{%s}=%s$ s \quad 1A' % (sf(w), sf(w), sf(2 * PI / w)),
    r'$900=60(2.4)\omega^2$, $\omega=%s$ rad s$^{-1}$ \quad 1A\\Period $=\dfrac{2\pi}{%s}=%s$ s \quad 1A' % (sf(w), sf(w), sf(2 * PI / w))))

# =====================================================================
# vert 垂直圓周運動：MC 16、SQ 10、S 6
# =====================================================================
T = 'vert'

# MC1 易 水桶頂點（水）
Q.append(mc(1,
    r'一名學生用繩把一桶水在豎直平面上揮動。水桶經過最高點時桶口向下，但水沒有流出來。在最高點，桶內的水所需的向心力由甚麼提供？',
    r'A student swings a bucket of water on a rope in a vertical circle. When the bucket passes the top, its open end faces downwards but the water does not fall out. At the top, what provides the centripetal force needed by the water in the bucket?',
    ('水的重量與桶底對水的作用力的合力', 'the resultant of the weight of the water and the force from the base of the bucket on the water'),
    [('只有桶底對水的作用力', 'the force from the base of the bucket on the water only'),
     ('水的重量減去桶底對水的作用力', 'the weight of the water minus the force from the base of the bucket'),
     ('把水向外推的離心力', 'a centrifugal force pushing the water outwards')], 'C',
    r'在最高點，水的重量向下，桶底在水的上方，桶底對水的作用力也向下（指向圓心），兩者相加提供向心力：$R+mg=\dfrac{mv^2}{r}$。只計桶底的力漏了重量；兩者方向相同，不應相減；離心力並不存在，水沒有流出是因為重量不足以單獨提供所需的向心力。',
    r'At the top the weight of the water acts downwards, and the base of the bucket is above the water so its force on the water also acts downwards (towards the centre). Together they provide the centripetal force: $R+mg=\dfrac{mv^2}{r}$. Using the base force alone omits the weight; both act in the same direction so they should not be subtracted; there is no centrifugal force — the water stays in because its weight alone is not enough to provide the centripetal force needed.'))

# MC2 易 海盜船最低點
Q.append(mc(1,
    r'遊樂場的「海盜船」來回擺動。船經過最低點時，座位對乘客的正向反作用力 $R$ 與乘客的重量 $mg$ 有甚麼關係？',
    r'The “pirate ship” in an amusement park swings to and fro. When the ship passes its lowest point, how does the normal reaction $R$ from the seat on a passenger compare with the weight $mg$ of the passenger?',
    r'$R>mg$', [r'$R=mg$', r'$R<mg$', r'$R=0$'], 'A',
    r'在最低點乘客作圓周運動，合力須向上指向圓心：$R-mg=\dfrac{mv^2}{r}>0$，所以 $R>mg$，乘客感到自己變重了。',
    r'At the lowest point the passenger moves in a circle, so the resultant force must point upwards to the centre: $R-mg=\dfrac{mv^2}{r}>0$, so $R>mg$ and the passenger feels heavier.'))

# MC3 易 圓環頂點最低速率
r = 6.0
v = math.sqrt(G * r)
Q.append(mcn(1,
    r'過山車豎直圓環的半徑為 6.0 m。車廂要在圓環內側經過最高點而不離開路軌，在最高點的最低速率是多少？' + GZ,
    r'The vertical loop of a roller coaster has a radius of 6.0 m. What is the minimum speed of a car at the top of the loop for it to pass the top on the inside of the track without leaving it? ' + GE,
    [v, G * r, math.sqrt(2 * G * r), math.sqrt(G * r / 2)], 'v', 'B',
    r'最低速率時 $R=0$，只有重量提供向心力：$mg=\dfrac{mv^2}{r}$，$v=\sqrt{gr}=\sqrt{9.81(6.0)}=%s$ m s$^{-1}$。58.9 忘了開方；10.8 錯用 $\sqrt{2gr}$；5.42 錯用 $\sqrt{gr/2}$。' % sf(v),
    r'At the minimum speed $R=0$ and only the weight provides the centripetal force: $mg=\dfrac{mv^2}{r}$, $v=\sqrt{gr}=\sqrt{9.81(6.0)}=%s$ m s$^{-1}$. 58.9 forgets the square root; 10.8 wrongly uses $\sqrt{2gr}$; 5.42 wrongly uses $\sqrt{gr/2}$.' % sf(v)))

# MC4 易 摩天輪哪處感覺最重
Q.append(mc(1,
    r'一名乘客坐在勻速轉動的摩天輪的車廂內。他在哪個位置時座位對他的正向反作用力最大？',
    r'A passenger sits in a cabin of a Ferris wheel rotating uniformly. At which position is the normal reaction from the seat on him greatest?',
    ('最低點', 'the lowest point'),
    [('最高點', 'the highest point'), ('與輪軸同高的位置', 'the position level with the axle'), ('在任何位置都相同', 'the same at all positions')], 'D',
    r'最低點：$R-mg=\dfrac{mv^2}{r}$，$R=mg+\dfrac{mv^2}{r}$，最大；最高點：$R=mg-\dfrac{mv^2}{r}$，最小；與輪軸同高時豎直方向 $R=mg$。所以在最低點最大。',
    r'At the lowest point $R-mg=\dfrac{mv^2}{r}$, so $R=mg+\dfrac{mv^2}{r}$, the greatest. At the top $R=mg-\dfrac{mv^2}{r}$, the smallest. Level with the axle the vertical force from the seat is $mg$. So it is greatest at the lowest point.',
    **figs(fig_ferris, '', None)))

# MC5 中 單車越過駝峰
m, v, r = 80, 6.0, 10
N = m * (G - v ** 2 / r)
Q.append(mcn(2,
    r'一名單車手連單車的總質量為 80 kg，以 6.0 m s$^{-1}$ 駛過單車徑上一個駝峰的最高點，駝峰頂部可視為半徑 10 m 的圓弧。路面對單車的正向反作用力是多少？' + GZ,
    r'A cyclist and bicycle with a total mass of 80 kg pass the top of a hump on a cycle track at 6.0 m s$^{-1}$. The top of the hump can be treated as a circular arc of radius 10 m. What is the normal reaction from the road on the bicycle? ' + GE,
    [N, m * (G + v ** 2 / r), m * v ** 2 / r, m * G], 'N', 'C',
    r'在最高點合力向下：$mg-R=\dfrac{mv^2}{r}$，$R=80(9.81-3.6)=%s$ N。1070 N 用了最低點的式（相加）；288 N 只是向心力；785 N 是重量，忽略了圓周運動。' % sf(N),
    r'At the top the resultant force is downwards: $mg-R=\dfrac{mv^2}{r}$, $R=80(9.81-3.6)=%s$ N. 1070 N uses the equation for a lowest point (adding); 288 N is only the centripetal force; 785 N is the weight, ignoring the circular motion.' % sf(N),
    **figs(fig_road, True)))

# MC6 中 越野單車剛好離地
v = 7.0
r = v ** 2 / G
Q.append(mcn(2,
    r'一名越野單車手以 7.0 m s$^{-1}$ 駛過一個土丘的頂部時，單車剛好開始離開地面。土丘頂部可視為圓弧，其半徑是多少？' + GZ,
    r'When a BMX rider passes the top of a mound at 7.0 m s$^{-1}$, the bicycle just begins to leave the ground. The top of the mound can be treated as a circular arc. What is its radius? ' + GE,
    [r, v / G, v ** 2 / (2 * G), 2 * v ** 2 / G], 'm', 'B',
    r'剛好離地時 $R=0$：$mg=\dfrac{mv^2}{r}$，$r=\dfrac{v^2}{g}=\dfrac{49}{9.81}=%s$ m。0.714 m 漏了平方；2.50 m 和 9.99 m 錯誤地多除或多乘了 2。' % sf(r),
    r'When it just leaves the ground $R=0$: $mg=\dfrac{mv^2}{r}$, $r=\dfrac{v^2}{g}=\dfrac{49}{9.81}=%s$ m. 0.714 m omits the square; 2.50 m and 9.99 m wrongly divide or multiply by 2.' % sf(r)))

# MC7 中 圓環頂點座位的力
m, v, r = 60, 12, 8.0
N = m * (v ** 2 / r - G)
Q.append(mcn(2,
    r'一名質量 60 kg 的乘客坐在過山車上，以 12 m s$^{-1}$ 經過半徑 8.0 m 的豎直圓環的最高點，此時乘客頭向下。座位對乘客的力是多少？' + GZ,
    r'A passenger of mass 60 kg on a roller coaster passes the top of a vertical loop of radius 8.0 m at 12 m s$^{-1}$, upside down. What is the force from the seat on the passenger? ' + GE,
    [N, m * (v ** 2 / r + G), m * v ** 2 / r, m * G], 'N', 'A',
    r'頂點：$R+mg=\dfrac{mv^2}{r}$，$R=60\left(\dfrac{144}{8.0}-9.81\right)=%s$ N。1670 N 錯把重量加上去；1080 N 只是向心力；589 N 是重量。' % sf(N),
    r'At the top: $R+mg=\dfrac{mv^2}{r}$, $R=60\left(\dfrac{144}{8.0}-9.81\right)=%s$ N. 1670 N wrongly adds the weight; 1080 N is only the centripetal force; 589 N is the weight.' % sf(N)))

# MC8 中 海盜船最低點
m, v, r = 55, 9.0, 12
N = m * (G + v ** 2 / r)
Q.append(mcn(2,
    r'「海盜船」的轉臂長 12 m（由支點量至乘客）。船經過最低點時乘客的速率為 9.0 m s$^{-1}$。座位對一名質量 55 kg 的乘客的正向反作用力是多少？' + GZ,
    r'The arm of a “pirate ship” is 12 m long (measured from the pivot to the passengers). When the ship passes its lowest point the passengers move at 9.0 m s$^{-1}$. What is the normal reaction from the seat on a passenger of mass 55 kg? ' + GE,
    [N, m * v ** 2 / r, m * G, abs(m * v ** 2 / r - m * G)], 'N', 'D',
    r'最低點：$R-mg=\dfrac{mv^2}{r}$，$R=55\left(9.81+\dfrac{81}{12}\right)=%s$ N。371 N 只是向心力；540 N 是重量；168 N 用了頂點的式（相減）。' % sf(N),
    r'At the lowest point: $R-mg=\dfrac{mv^2}{r}$, $R=55\left(9.81+\dfrac{81}{12}\right)=%s$ N. 371 N is only the centripetal force; 540 N is the weight; 168 N uses the equation for a top point (subtracting).' % sf(N),
    **figs(fig_pirate, '12 m', 55, '', False)))

# MC9 難 最低釋放高度
Q.append(mcn(3,
    r'一架玩具過山車由靜止從光滑路軌上某高度 $h$ 釋放，然後進入半徑 5.0 m 的豎直圓環（高度由圓環最低點量起）。要使車剛好能在圓環內側經過最高點，$h$ 最少是多少？忽略摩擦。',
    r'A roller-coaster car is released from rest at a height $h$ on a smooth track and then enters a vertical loop of radius 5.0 m (height measured from the bottom of the loop). What is the minimum $h$ for the car just to pass the top on the inside of the loop? Neglect friction.',
    [12.5, 10.0, 7.5, 15.0], 'm', 'C',
    r'最高點最低速率 $v^2=gr$。能量守恆：$mgh=mg(2r)+\tfrac{1}{2}m(gr)$，$h=2.5r=12.5$ m。10.0 m 忽略了車在最高點仍需要速率；7.50 m 和 15.0 m 用錯了能量式。',
    r'At the top the minimum speed gives $v^2=gr$. Conservation of energy: $mgh=mg(2r)+\tfrac{1}{2}m(gr)$, so $h=2.5r=12.5$ m. 10.0 m ignores that the car still needs speed at the top; 7.50 m and 15.0 m use wrong energy equations.',
    **figs(fig_loop, '5.0 m', 'P', 'Q', None, '$h$')))

# MC10 中 托盤上的杯
r = 0.70
Tm = 2 * PI * math.sqrt(r / G)
Q.append(mcn(2,
    r'一名學生示範「水杯不倒」：他把一杯水放在托盤上，托盤以繩懸着，在豎直平面上作半徑 0.70 m 的圓周運動。假設托盤以勻速率轉動，要使杯在最高點不離開托盤，托盤轉一圈所需的時間最長是多少？' + GZ,
    r'A student demonstrates a “cup that does not fall”: a cup of water is placed on a tray hung by strings, and the tray is swung in a vertical circle of radius 0.70 m. Assuming the tray moves at constant speed, what is the longest time for one revolution so that the cup does not leave the tray at the top? ' + GE,
    [Tm, Tm / 2, 1 / math.sqrt(G / r), math.sqrt(G / r)], 's', 'B',
    r'在最高點最低條件 $mg=mr\omega^2$，$\omega=\sqrt{\dfrac{9.81}{0.70}}=3.74$ rad s$^{-1}$，最長周期 $T=\dfrac{2\pi}{3.74}=%s$ s。0.839 s 只是半圈；0.267 s 漏了 $2\pi$；3.74 是角速度的數值。' % sf(Tm),
    r'At the top the limiting condition is $mg=mr\omega^2$, $\omega=\sqrt{\dfrac{9.81}{0.70}}=3.74$ rad s$^{-1}$, so the longest period is $T=\dfrac{2\pi}{3.74}=%s$ s. 0.839 s is only half a revolution; 0.267 s omits $2\pi$; 3.74 is the value of the angular speed.' % sf(Tm)))

# MC11 中 摩天輪判斷
Q.append(mst(2,
    r'一名乘客坐在勻速轉動的摩天輪車廂內。以下哪些陳述是正確的？\par (1) 作用於乘客的合力在任何位置大小都相同。\par (2) 在最高點，座位對乘客的正向反作用力小於乘客的重量。\par (3) 車廂與輪軸同高時，座位對乘客的力只有豎直分量。',
    r'A passenger sits in a cabin of a Ferris wheel rotating uniformly. Which of the following statements is/are correct?\par (1) The resultant force on the passenger has the same magnitude at all positions.\par (2) At the top, the normal reaction from the seat on the passenger is less than his weight.\par (3) When the cabin is level with the axle, the force from the seat on the passenger has only a vertical component.',
    '12', ['2', '13', '123'], 'D',
    r'勻速圓周運動的合力 $\dfrac{mv^2}{r}$ 大小不變，(1) 正確。最高點 $R=mg-\dfrac{mv^2}{r}<mg$，(2) 正確。與輪軸同高時合力水平指向輪軸，重量是豎直的，所以座位的力必須有水平分量（摩擦力）提供向心力，(3) 錯。',
    r'For uniform circular motion the resultant force $\dfrac{mv^2}{r}$ is constant in magnitude: (1) is correct. At the top $R=mg-\dfrac{mv^2}{r}<mg$: (2) is correct. Level with the axle the resultant force is horizontal towards the axle; the weight is vertical, so the seat must exert a horizontal component (friction) to provide the centripetal force: (3) is wrong.'))

# MC12 中 鞦韆兩條繩
m, L, v = 32, 3.0, 4.5
Tt = m * (G + v ** 2 / L)
Q.append(mcn(2,
    r'一名質量 32 kg 的小孩坐在鞦韆上，鞦韆座以兩條長 3.0 m 的平行繩懸掛。小孩經過最低點時的速率為 4.5 m s$^{-1}$。忽略鞦韆座和繩的質量，每條繩的張力是多少？' + GZ,
    r'A child of mass 32 kg sits on a swing whose seat hangs from two parallel ropes, each 3.0 m long. The child passes the lowest point at 4.5 m s$^{-1}$. Neglecting the mass of the seat and ropes, what is the tension in each rope? ' + GE,
    [Tt / 2, Tt, m * G / 2, m * v ** 2 / L / 2], 'N', 'A',
    r'兩條繩的總張力 $2T-mg=\dfrac{mv^2}{r}$：$2T=32\left(9.81+\dfrac{4.5^2}{3.0}\right)=%s$ N，$T=%s$ N。%s N 是總張力；%s N 忽略了圓周運動；%s N 只計向心力。' % (sf(Tt), sf(Tt / 2), sf(Tt), sf(m * G / 2), sf(m * v ** 2 / L / 2)),
    r'For both ropes $2T-mg=\dfrac{mv^2}{r}$: $2T=32\left(9.81+\dfrac{4.5^2}{3.0}\right)=%s$ N, so $T=%s$ N. %s N is the total tension; %s N ignores the circular motion; %s N counts only the centripetal force.' % (sf(Tt), sf(Tt / 2), sf(Tt), sf(m * G / 2), sf(m * v ** 2 / L / 2))))

# MC13 中 凹位最低點「幾多個 g」
v, r = 20, 10
k = 1 + v ** 2 / (r * G)
Q.append(mcn(2,
    r'過山車以 20 m s$^{-1}$ 駛過路軌一個凹位的最低點，路軌在該處可視為半徑 10 m 的圓弧。座位對乘客的正向反作用力是乘客重量的多少倍？' + GZ,
    r'A roller coaster passes the lowest point of a dip in the track at 20 m s$^{-1}$. The track there can be treated as a circular arc of radius 10 m. How many times the weight of a passenger is the normal reaction from the seat on him? ' + GE,
    [k, k - 1, v ** 2 / r, 1 + v ** 2 / (0.5 * r * G)], '', 'C',
    r'$R-mg=\dfrac{mv^2}{r}$，$\dfrac{R}{mg}=1+\dfrac{v^2}{rg}=1+\dfrac{400}{98.1}=%s$。4.08 漏了重量那部分；40.0 是向心加速度的數值（漏了除以 $g$）；%s 把 10 m 當作直徑，誤用半徑 5.0 m。' % (sf(k), sf(1 + v ** 2 / (0.5 * r * G))),
    r'$R-mg=\dfrac{mv^2}{r}$, so $\dfrac{R}{mg}=1+\dfrac{v^2}{rg}=1+\dfrac{400}{98.1}=%s$. 4.08 leaves out the part due to the weight; 40.0 is the value of the centripetal acceleration (not divided by $g$); %s treats 10 m as the diameter, using a radius of 5.0 m.' % (sf(k), sf(1 + v ** 2 / (0.5 * r * G)))))

# MC14 難 圓環：能量＋頂點
m, vb, r = 50, 18, 6.0
vt2 = vb ** 2 - 4 * G * r
N = m * (vt2 / r - G)
Q.append(mcn(3,
    r'過山車車廂以 18 m s$^{-1}$ 進入半徑 6.0 m 的豎直圓環的最低點，並沿圓環內側行駛。忽略摩擦及空氣阻力。車廂經過最高點時，座位對一名質量 50 kg 的乘客的力是多少？' + GZ,
    r'A roller-coaster car enters the bottom of a vertical loop of radius 6.0 m at 18 m s$^{-1}$ and moves on the inside of the loop. Neglect friction and air resistance. When the car passes the top, what is the force from the seat on a passenger of mass 50 kg? ' + GE,
    [N, m * (vb ** 2 / r - G), m * (vt2 / r + G), m * vt2 / r], 'N', 'B',
    r'能量守恆：$v_\text{頂}^2=18^2-2g(2r)=324-235.4=%s$ m$^2$ s$^{-2}$。頂點：$R+mg=\dfrac{mv^2}{r}$，$R=50\left(\dfrac{%s}{6.0}-9.81\right)=%s$ N。2210 N 誤用了最低點的速率；1230 N 錯把重量加上去；738 N 只是向心力。' % (sf(vt2), sf(vt2), sf(N)),
    r'Conservation of energy: $v_\text{top}^2=18^2-2g(2r)=324-235.4=%s$ m$^2$ s$^{-2}$. At the top: $R+mg=\dfrac{mv^2}{r}$, $R=50\left(\dfrac{%s}{6.0}-9.81\right)=%s$ N. 2210 N wrongly uses the speed at the bottom; 1230 N wrongly adds the weight; 738 N is only the centripetal force.' % (sf(vt2), sf(vt2), sf(N))))

# MC15 難 海盜船：由釋放角求最低點 R/mg
th = 70
c = math.cos(math.radians(th))
k = 1 + 2 * (1 - c)
Q.append(mcn(3,
    r'「海盜船」由靜止從轉臂與豎直線成 $70^\circ$ 的位置釋放。忽略摩擦及空氣阻力。船經過最低點時，座位對乘客的正向反作用力是乘客重量的多少倍？',
    r'A “pirate ship” is released from rest with its arm at $70^\circ$ to the vertical. Neglect friction and air resistance. When the ship passes its lowest point, how many times the weight of a passenger is the normal reaction from the seat on him?',
    [k, 1 + (1 - c), 3.0, 2 * (1 - c)], '', 'D',
    r'下降高度 $h=L(1-\cos70^\circ)$，$v^2=2gL(1-\cos70^\circ)$。最低點：$\dfrac{R}{mg}=1+\dfrac{v^2}{gL}=1+2(1-\cos70^\circ)=%s$（與轉臂長度無關）。1.66 漏了 $v^2=2gh$ 的 2；3.00 誤以為由水平位置釋放；1.32 漏了重量那部分。' % sf(k),
    r'The drop in height is $h=L(1-\cos70^\circ)$, so $v^2=2gL(1-\cos70^\circ)$. At the lowest point: $\dfrac{R}{mg}=1+\dfrac{v^2}{gL}=1+2(1-\cos70^\circ)=%s$ (independent of the arm length). 1.66 omits the 2 in $v^2=2gh$; 3.00 assumes release from the horizontal; 1.32 leaves out the part due to the weight.' % sf(k),
    **figs(fig_pirate, '', 70)))

# MC16 易 條件
Q.append(mc(1,
    r'一名雜技員騎電單車在半徑為 $r$ 的豎直圓形軌道內側行駛。要經過最高點而不離開軌道，電單車在最高點的速率 $v$ 須符合甚麼條件？',
    r'A stunt rider rides a motorcycle on the inside of a vertical circular track of radius $r$. To pass the top without leaving the track, what condition must the speed $v$ at the top satisfy?',
    r'$v\geq\sqrt{gr}$', [r'$v\geq\sqrt{2gr}$', r'$v\geq gr$', r'$v\geq\sqrt{\dfrac{g}{r}}$'], 'A',
    r'頂點 $R+mg=\dfrac{mv^2}{r}$，要保持接觸須 $R\geq0$，即 $\dfrac{mv^2}{r}\geq mg$，$v\geq\sqrt{gr}$。其他選項的單位或係數不正確。',
    r'At the top $R+mg=\dfrac{mv^2}{r}$. To stay in contact $R\geq0$, so $\dfrac{mv^2}{r}\geq mg$ and $v\geq\sqrt{gr}$. The other options have wrong units or factors.'))

# ---------------- vert SQ ----------------
# SQ1 中 過山車圓環
r, m, vt = 7.5, 500, 10
Nt = m * (vt ** 2 / r - G)
vmin = math.sqrt(G * r)
Q.append(sq(2,
    r'過山車的豎直圓環半徑為 7.5 m。一個車廂連乘客的總質量為 500 kg，在圓環內側以 10 m s$^{-1}$ 經過最高點 P。Q 為圓環的最低點。' + GZ,
    r'The vertical loop of a roller coaster has a radius of 7.5 m. A car with passengers has a total mass of 500 kg and passes the top P of the loop on the inside at 10 m s$^{-1}$. Q is the lowest point of the loop. ' + GE,
    [P(1, 2, r'寫出車廂在 P 點所受的力及其方向。', r'State the forces acting on the car at P and their directions.',
       r'重量（向下）及路軌的正向反作用力（向下，指向圓心） \quad 1',
       r'Weight (downwards) and the normal reaction from the track (downwards, towards the centre) \quad 1', '1'),
     P(2, 2, r'求路軌在 P 點對車廂的正向反作用力。', r'Find the normal reaction from the track on the car at P.',
       r'$R+mg=\dfrac{mv^2}{r}$ \quad 1M\\$R=500\left(\dfrac{100}{7.5}-9.81\right)=%s$ N \quad 1A' % sf(Nt),
       r'$R+mg=\dfrac{mv^2}{r}$ \quad 1M\\$R=500\left(\dfrac{100}{7.5}-9.81\right)=%s$ N \quad 1A' % sf(Nt), '1M+1A'),
     P(2, 2, r'求車廂在 P 點不離開路軌的最低速率。', r'Find the minimum speed of the car at P for it not to leave the track.',
       r'$R=0$：$mg=\dfrac{mv^2}{r}$ \quad 1M\\$v=\sqrt{9.81(7.5)}=%s$ m s$^{-1}$ \quad 1A' % sf(vmin),
       r'$R=0$: $mg=\dfrac{mv^2}{r}$ \quad 1M\\$v=\sqrt{9.81(7.5)}=%s$ m s$^{-1}$ \quad 1A' % sf(vmin), '1M+1A'),
     P(1, 2, r'乘客在 Q 點感到被「壓」向座位，比平時重。試解釋。', r'At Q the passengers feel “pressed” into their seats and heavier than usual. Explain.',
       r'在 Q 點合力須向上：$R=mg+\dfrac{mv^2}{r}>mg$，座位對乘客的力大於重量。 \quad 1',
       r'At Q the resultant force must be upwards: $R=mg+\dfrac{mv^2}{r}>mg$, so the seat pushes on the passengers with a force larger than their weight. \quad 1', '1')],
    **figs(fig_loop, '7.5 m')))

# SQ2 中 駝峰與凹位
m, r, v = 75, 5.0, 5.0
Nh = m * (G - v ** 2 / r)
Nd = m * (G + v ** 2 / r)
Q.append(sq(2,
    r'公園單車徑上有一個駝峰和一個凹位，兩者頂部及底部都可視為半徑 5.0 m 的圓弧。一名學生連單車的總質量為 75 kg，以 5.0 m s$^{-1}$ 先後駛過駝峰的最高點（如圖所示）和凹位的最低點。' + GZ,
    r'A cycle track in a park has a hump and a dip; the top of the hump and the bottom of the dip can both be treated as circular arcs of radius 5.0 m. A student and bicycle have a total mass of 75 kg and pass the top of the hump (as shown) and then the bottom of the dip, both at 5.0 m s$^{-1}$. ' + GE,
    [P(2, 2, r'求路面在駝峰最高點對單車的正向反作用力。', r'Find the normal reaction from the road on the bicycle at the top of the hump.',
       r'$mg-R=\dfrac{mv^2}{r}$ \quad 1M\\$R=75(9.81-5.0)=%s$ N \quad 1A' % sf(Nh),
       r'$mg-R=\dfrac{mv^2}{r}$ \quad 1M\\$R=75(9.81-5.0)=%s$ N \quad 1A' % sf(Nh), '1M+1A'),
     P(2, 2, r'求路面在凹位最低點對單車的正向反作用力。', r'Find the normal reaction from the road on the bicycle at the bottom of the dip.',
       r'$R-mg=\dfrac{mv^2}{r}$ \quad 1M\\$R=75(9.81+5.0)=%s$ N \quad 1A' % sf(Nd),
       r'$R-mg=\dfrac{mv^2}{r}$ \quad 1M\\$R=75(9.81+5.0)=%s$ N \quad 1A' % sf(Nd), '1M+1A'),
     P(2, 2, r'學生說在駝峰上「身體好像輕了」。解釋原因，並說明若他駛得太快會發生甚麼事。', r'The student says he “feels lighter” on the hump. Explain why, and state what would happen if he rode too fast.',
       r'在駝峰頂部路面對他的支持力小於重量（部分重量用來提供向心力）。 \quad 1\\若速率大於 $\sqrt{gr}$，重量不足以提供所需向心力，單車會離開路面。 \quad 1',
       r'At the top of the hump the supporting force from the road is less than his weight (part of the weight provides the centripetal force). \quad 1\\If his speed exceeds $\sqrt{gr}$, the weight cannot provide the centripetal force needed and the bicycle leaves the road. \quad 1', '1+1')],
    **figs(fig_road, True, '5.0 m')))

# SQ3 中 海盜船
Lr, v, m = 15, 11, 60
N = m * (G + v ** 2 / Lr)
h = v ** 2 / (2 * G)
th = deg(math.acos(1 - h / Lr))
Q.append(sq(2,
    r'「海盜船」的轉臂長 15 m（由支點 O 量至乘客）。船由靜止從轉臂與豎直線成 $\theta$ 的位置釋放，經過最低點時乘客的速率為 11 m s$^{-1}$。一名乘客的質量為 60 kg。忽略摩擦及空氣阻力。' + GZ,
    r'The arm of a “pirate ship” is 15 m long (from the pivot O to the passengers). The ship is released from rest with the arm at $\theta$ to the vertical, and the passengers move at 11 m s$^{-1}$ at the lowest point. A passenger has a mass of 60 kg. Neglect friction and air resistance. ' + GE,
    [P(2, 2, r'求座位在最低點對乘客的正向反作用力。', r'Find the normal reaction from the seat on the passenger at the lowest point.',
       r'$R-mg=\dfrac{mv^2}{r}$ \quad 1M\\$R=60\left(9.81+\dfrac{121}{15}\right)=%s$ N \quad 1A' % sf(N),
       r'$R-mg=\dfrac{mv^2}{r}$ \quad 1M\\$R=60\left(9.81+\dfrac{121}{15}\right)=%s$ N \quad 1A' % sf(N), '1M+1A'),
     P(1, 2, r'這個力是乘客重量的多少倍？', r'How many times the weight of the passenger is this force?',
       r'$\dfrac{%s}{60(9.81)}=%s$ \quad 1A' % (sf(N), sf(N / (m * G))),
       r'$\dfrac{%s}{60(9.81)}=%s$ \quad 1A' % (sf(N), sf(N / (m * G))), '1A'),
     P(3, 3, r'利用能量守恆，求釋放時乘客比最低點高多少，並求 $\theta$。', r'Using conservation of energy, find how much higher the passenger is at release than at the lowest point, and find $\theta$.',
       r'$mgh=\tfrac{1}{2}mv^2$，$h=\dfrac{11^2}{2(9.81)}=%s$ m \quad 1M+1A\\$\cos\theta=1-\dfrac{%s}{15}$，$\theta=%s^\circ$ \quad 1A' % (sf(h), sf(h), sf(th, 3)),
       r'$mgh=\tfrac{1}{2}mv^2$, $h=\dfrac{11^2}{2(9.81)}=%s$ m \quad 1M+1A\\$\cos\theta=1-\dfrac{%s}{15}$, $\theta=%s^\circ$ \quad 1A' % (sf(h), sf(h), sf(th, 3)), '1M+2A')],
    **figs(fig_pirate, '15 m', 54, r'$\theta$')))

# SQ4 易 摩天輪
r, Tp, m = 25, 180, 50
v = 2 * PI * r / Tp
F = m * v ** 2 / r
Q.append(sq(1,
    r'一個摩天輪的半徑為 25 m，以勻速轉動，每 3.0 分鐘轉一圈。一名質量 50 kg 的乘客坐在車廂內。P 和 Q 分別為輪的最高點和最低點。' + GZ,
    r'A Ferris wheel of radius 25 m rotates uniformly, making one revolution every 3.0 minutes. A passenger of mass 50 kg sits in a cabin. P and Q are the highest and lowest points of the wheel. ' + GE,
    [P(1, 2, r'求乘客的速率。', r'Find the speed of the passenger.',
       r'$v=\dfrac{2\pi(25)}{180}=%s$ m s$^{-1}$ \quad 1A' % sf(v),
       r'$v=\dfrac{2\pi(25)}{180}=%s$ m s$^{-1}$ \quad 1A' % sf(v), '1A'),
     P(1, 2, r'求乘客所需的向心力。', r'Find the centripetal force needed by the passenger.',
       r'$F=\dfrac{50(%s)^2}{25}=%s$ N \quad 1A' % (sf(v), sf(F)),
       r'$F=\dfrac{50(%s)^2}{25}=%s$ N \quad 1A' % (sf(v), sf(F)), '1A'),
     P(2, 3, r'求座位在 P 點及 Q 點對乘客的正向反作用力。', r'Find the normal reaction from the seat on the passenger at P and at Q.',
       r'P：$R=mg-F=%s$ N \quad 1A\\Q：$R=mg+F=%s$ N \quad 1A' % (sf(m * G - F), sf(m * G + F)),
       r'P: $R=mg-F=%s$ N \quad 1A\\Q: $R=mg+F=%s$ N \quad 1A' % (sf(m * G - F), sf(m * G + F)), '1A+1A'),
     P(1, 2, r'解釋為何乘客在摩天輪上幾乎感覺不到「變輕」或「變重」。', r'Explain why passengers on the Ferris wheel hardly feel “lighter” or “heavier”.',
       r'速率很低，所需向心力（約 %s N）比重量（%s N）小得多，正向反作用力幾乎等於重量。 \quad 1' % (sf(F), sf(m * G)),
       r'The speed is very low, so the centripetal force needed (about %s N) is much smaller than the weight (%s N); the normal reaction is almost equal to the weight. \quad 1' % (sf(F), sf(m * G)), '1')],
    **figs(fig_ferris, '25 m')))

# SQ5 難 小滑塊軌道
r, m = 0.35, 0.060
vmin = math.sqrt(G * r)
Hmin = 2.5 * r
H = 1.10
vt2 = 2 * G * (H - 2 * r)
N = m * (vt2 / r - G)
Q.append(sq(3,
    r'一個質量 %s kg 的小滑塊由靜止從路軌上高度 $H$ 處釋放，沿路軌滑下後進入半徑 %s m 的豎直圓環（高度由圓環最低點 Q 量起），P 為圓環的最高點。忽略摩擦及空氣阻力，小滑塊可視為質點。' % (sf(m, 2), sf(r, 2)) + GZ,
    r'A small block of mass %s kg is released from rest at a height $H$ on a track. It slides down and enters a vertical loop of radius %s m (height measured from the lowest point Q of the loop); P is the top of the loop. Neglect friction and air resistance, and treat the block as a particle. ' % (sf(m, 2), sf(r, 2)) + GE,
    [P(1, 2, r'求小滑塊在 P 點不離開路軌的最低速率。', r'Find the minimum speed of the block at P for it not to leave the track.',
       r'$v=\sqrt{gr}=\sqrt{9.81(%s)}=%s$ m s$^{-1}$ \quad 1A' % (sf(r, 2), sf(vmin)),
       r'$v=\sqrt{gr}=\sqrt{9.81(%s)}=%s$ m s$^{-1}$ \quad 1A' % (sf(r, 2), sf(vmin)), '1A'),
     P(2, 3, r'求 $H$ 的最小值。', r'Find the minimum value of $H$.',
       r'$mgH=mg(2r)+\tfrac{1}{2}mv^2$，$v^2=gr$ \quad 1M\\$H=2.5r=%s$ m \quad 1A' % sf(Hmin),
       r'$mgH=mg(2r)+\tfrac{1}{2}mv^2$ with $v^2=gr$ \quad 1M\\$H=2.5r=%s$ m \quad 1A' % sf(Hmin), '1M+1A'),
     P(3, 4, r'若小滑塊由 $H=%s$ m 處釋放，求路軌在 P 點對它的正向反作用力。' % sf(H), r'If the block is released from $H=%s$ m, find the normal reaction from the track on it at P.' % sf(H),
       r'$v_P^2=2g(%s-%s)=%s$ m$^2$ s$^{-2}$ \quad 1M\\$R+mg=\dfrac{mv_P^2}{r}$ \quad 1M\\$R=%s\left(\dfrac{%s}{%s}-9.81\right)=%s$ N \quad 1A' % (sf(H), sf(2 * r, 2), sf(vt2), sf(m, 2), sf(vt2), sf(r, 2), sf(N)),
       r'$v_P^2=2g(%s-%s)=%s$ m$^2$ s$^{-2}$ \quad 1M\\$R+mg=\dfrac{mv_P^2}{r}$ \quad 1M\\$R=%s\left(\dfrac{%s}{%s}-9.81\right)=%s$ N \quad 1A' % (sf(H), sf(2 * r, 2), sf(vt2), sf(m, 2), sf(vt2), sf(r, 2), sf(N)), '2M+1A'),
     P(1, 2, r'實際上由 (b) 的高度釋放時，小滑塊未能經過 P 點。提出一個原因。', r'In practice, the block fails to pass P when released from the height found in (b). Suggest a reason.',
       r'有摩擦力及空氣阻力，部分能量變成內能，小滑塊在 P 點的速率低於 $\sqrt{gr}$。 \quad 1',
       r'Friction and air resistance convert some energy into internal energy, so the speed at P is less than $\sqrt{gr}$. \quad 1', '1')],
    **figs(fig_loop, '%s m' % sf(r, 2), 'P', 'Q', None, '$H$')))

# SQ6 中 數據表：張力感應器
m0, r0 = 0.20, 0.50
vs = [2.0, 3.0, 4.0]
Ts = [float(sf(m0 * (G + x ** 2 / r0), 3)) for x in vs]
k = (Ts[1] - Ts[0]) / (vs[1] ** 2 - vs[0] ** 2)  # m/r
mm = (Ts[0] - k * vs[0] ** 2) / G
rr = mm / k
Q.append(sq(2,
    r'一名學生把小球繫於輕繩的一端，繩的另一端連接固定的張力感應器，使小球在豎直平面上作圓周運動。他記錄小球經過最低點時的速率及繩的張力，結果如下表。' + GZ,
    r'A student ties a small ball to one end of a light string; the other end is attached to a fixed tension sensor, and the ball moves in a vertical circle. He records the speed of the ball and the tension in the string as the ball passes the lowest point. The results are shown in the table. ' + GE,
    [P(1, 2, r'寫出小球在最低點時張力 $T$、速率 $v$、小球質量 $m$ 及圓周半徑 $r$ 的關係。', r'Write down the relation between the tension $T$, the speed $v$, the mass $m$ of the ball and the radius $r$ of the circle at the lowest point.',
       r'$T-mg=\dfrac{mv^2}{r}$ \quad 1', r'$T-mg=\dfrac{mv^2}{r}$ \quad 1', '1'),
     P(3, 4, r'利用表中首兩組數據，求 $m$ 和 $r$。', r'Using the first two sets of data in the table, find $m$ and $r$.',
       r'相減：$%s-%s=\dfrac{m}{r}(3.0^2-2.0^2)$，$\dfrac{m}{r}=%s$ kg m$^{-1}$ \quad 1M\\$%s=9.81m+%s(2.0^2)$，$m=%s$ kg \quad 1A\\$r=\dfrac{%s}{%s}=%s$ m \quad 1A' % (sf(Ts[1]), sf(Ts[0]), sf(k, 2), sf(Ts[0]), sf(k, 2), sf(mm), sf(mm, 4), sf(k, 2), sf(rr)),
       r'Subtracting: $%s-%s=\dfrac{m}{r}(3.0^2-2.0^2)$, $\dfrac{m}{r}=%s$ kg m$^{-1}$ \quad 1M\\$%s=9.81m+%s(2.0^2)$, $m=%s$ kg \quad 1A\\$r=\dfrac{%s}{%s}=%s$ m \quad 1A' % (sf(Ts[1]), sf(Ts[0]), sf(k, 2), sf(Ts[0]), sf(k, 2), sf(mm), sf(mm, 4), sf(k, 2), sf(rr)), '1M+2A'),
     P(2, 2, r'求小球在最高點時繩仍保持拉緊的最低速率。', r'Find the minimum speed of the ball at the top for the string to remain taut.',
       r'$mg=\dfrac{mv^2}{r}$ \quad 1M\\$v=\sqrt{9.81(%s)}=%s$ m s$^{-1}$ \quad 1A' % (sf(rr), sf(math.sqrt(G * rr))),
       r'$mg=\dfrac{mv^2}{r}$ \quad 1M\\$v=\sqrt{9.81(%s)}=%s$ m s$^{-1}$ \quad 1A' % (sf(rr), sf(math.sqrt(G * rr))), '1M+1A')],
    fig_zh=table([('最低點速率 $v$ / m s$^{-1}$', ['2.0', '3.0', '4.0']), ('張力 $T$ / N', [sf(x) for x in Ts])], hw=4.2),
    fig_en=table([('speed at lowest point $v$ / m s$^{-1}$', ['2.0', '3.0', '4.0']), ('tension $T$ / N', [sf(x) for x in Ts])], hw=5.6)))

# SQ7 中 水上滑梯凹位
m, h, r = 45, 4.0, 6.0
v = math.sqrt(2 * G * h)
N = m * (G + v ** 2 / r)
Q.append(sq(2,
    r'一名質量 45 kg 的遊客由靜止從水上滑梯頂部滑下，下降 4.0 m 後經過滑梯一個凹位的最低點，凹位可視為半徑 6.0 m 的圓弧。忽略摩擦及空氣阻力。' + GZ,
    r'A visitor of mass 45 kg slides from rest down a water slide and, after descending 4.0 m, passes the lowest point of a dip in the slide. The dip can be treated as a circular arc of radius 6.0 m. Neglect friction and air resistance. ' + GE,
    [P(2, 2, r'求遊客在凹位最低點的速率。', r'Find the speed of the visitor at the lowest point of the dip.',
       r'$mgh=\tfrac{1}{2}mv^2$ \quad 1M\\$v=\sqrt{2(9.81)(4.0)}=%s$ m s$^{-1}$ \quad 1A' % sf(v),
       r'$mgh=\tfrac{1}{2}mv^2$ \quad 1M\\$v=\sqrt{2(9.81)(4.0)}=%s$ m s$^{-1}$ \quad 1A' % sf(v), '1M+1A'),
     P(2, 2, r'求滑梯在最低點對遊客的正向反作用力。', r'Find the normal reaction from the slide on the visitor at the lowest point.',
       r'$R-mg=\dfrac{mv^2}{r}$ \quad 1M\\$R=45\left(9.81+\dfrac{2(9.81)(4.0)}{6.0}\right)=%s$ N \quad 1A' % sf(N),
       r'$R-mg=\dfrac{mv^2}{r}$ \quad 1M\\$R=45\left(9.81+\dfrac{2(9.81)(4.0)}{6.0}\right)=%s$ N \quad 1A' % sf(N), '1M+1A'),
     P(2, 2, r'若凹位的半徑較小而下降高度不變，遊客在最低點的感覺有何不同？試解釋。', r'If the radius of the dip were smaller but the drop in height were the same, how would the visitor’s feeling at the lowest point differ? Explain.',
       r'感覺被壓得更重。 \quad 1\\速率不變，$r$ 較小時 $\dfrac{mv^2}{r}$ 較大，$R=mg+\dfrac{mv^2}{r}$ 較大。 \quad 1',
       r'He would feel pressed down more strongly (heavier). \quad 1\\The speed is the same, so with smaller $r$, $\dfrac{mv^2}{r}$ is larger and $R=mg+\dfrac{mv^2}{r}$ is larger. \quad 1', '1+1')],
    **figs(fig_road, False, '6.0 m', 'rider')))

# SQ8 難 淚滴形圓環
rb, rt, Hh, vb, m = 12, 5.0, 18, 22, 60
vt2 = vb ** 2 - 2 * G * Hh
Nt = m * (vt2 / rt - G)
Nb = m * (G + vb ** 2 / rb)
Nb9 = m * (G + vb ** 2 / 9)
Q.append(sq(3,
    r'現代過山車的翻圈多造成「淚滴形」：底部的曲率半徑較大，頂部的曲率半徑較小。某翻圈底部的曲率半徑為 12 m，頂部的曲率半徑為 5.0 m，翻圈高 18 m。車廂以 22 m s$^{-1}$ 進入底部。一名乘客的質量為 60 kg。忽略摩擦及空氣阻力。' + GZ,
    r'Modern roller-coaster loops are often “teardrop-shaped”: the radius of curvature is larger at the bottom and smaller at the top. In one loop the radius of curvature is 12 m at the bottom and 5.0 m at the top, and the loop is 18 m high. A car enters the bottom at 22 m s$^{-1}$. A passenger has a mass of 60 kg. Neglect friction and air resistance. ' + GE,
    [P(2, 3, r'求車廂在頂部的速率。', r'Find the speed of the car at the top.',
       r'$\tfrac{1}{2}mv_\text{底}^2=\tfrac{1}{2}mv_\text{頂}^2+mg(18)$ \quad 1M\\$v_\text{頂}=\sqrt{22^2-2(9.81)(18)}=%s$ m s$^{-1}$ \quad 1A' % sf(math.sqrt(vt2)),
       r'$\tfrac{1}{2}mv_\text{bottom}^2=\tfrac{1}{2}mv_\text{top}^2+mg(18)$ \quad 1M\\$v_\text{top}=\sqrt{22^2-2(9.81)(18)}=%s$ m s$^{-1}$ \quad 1A' % sf(math.sqrt(vt2)), '1M+1A'),
     P(2, 3, r'求座位在頂部和底部對乘客的力。', r'Find the force from the seat on the passenger at the top and at the bottom.',
       r'頂部：$R=60\left(\dfrac{%s}{5.0}-9.81\right)=%s$ N \quad 1A\\底部：$R=60\left(9.81+\dfrac{22^2}{12}\right)=%s$ N \quad 1A' % (sf(vt2, 4), sf(Nt), sf(Nb)),
       r'Top: $R=60\left(\dfrac{%s}{5.0}-9.81\right)=%s$ N \quad 1A\\Bottom: $R=60\left(9.81+\dfrac{22^2}{12}\right)=%s$ N \quad 1A' % (sf(vt2, 4), sf(Nt), sf(Nb)), '1A+1A'),
     P(3, 3, r'若改用高 18 m 的圓形翻圈（半徑 9.0 m），車廂以相同速率進入底部，求座位在底部對乘客的力，並以此解釋淚滴形設計的好處。', r'If a circular loop 18 m high (radius 9.0 m) were used instead, with the car entering the bottom at the same speed, find the force from the seat on the passenger at the bottom, and hence explain the advantage of the teardrop design.',
       r'$R=60\left(9.81+\dfrac{22^2}{9.0}\right)=%s$ N \quad 1A\\圓形翻圈底部的力約為重量的 %s 倍，淚滴形只有 %s 倍，乘客較安全舒適。 \quad 1\\頂部半徑小，不離開路軌所需的最低速率 $\sqrt{gr}$ 較低，所以車廂在頂部速率較低時仍能貼着路軌，入圈速率不必太高。 \quad 1' % (sf(Nb9), sf(Nb9 / (m * G), 2), sf(Nb / (m * G), 2)),
       r'$R=60\left(9.81+\dfrac{22^2}{9.0}\right)=%s$ N \quad 1A\\At the bottom of the circular loop the force is about %s times the weight, but only %s times for the teardrop, so it is safer and more comfortable. \quad 1\\The small radius at the top lowers the minimum speed $\sqrt{gr}$ needed to stay on the track, so the car stays on the track even with a lower speed at the top, and the entry speed need not be so high. \quad 1' % (sf(Nb9), sf(Nb9 / (m * G), 2), sf(Nb / (m * G), 2)), '1A+1+1')]))

# SQ9 易 繫繩小球
m, r = 0.15, 0.60
Tt = m * (3.5 ** 2 / r - G)
Tb = m * (6.0 ** 2 / r + G)
Q.append(sq(1,
    r'一名學生把一個質量 0.15 kg 的小球繫於長 0.60 m 的輕繩的一端，手持另一端 O，使小球在豎直平面上作圓周運動。小球經過最高點 P 時的速率為 3.5 m s$^{-1}$，經過最低點 Q 時的速率為 6.0 m s$^{-1}$。' + GZ,
    r'A student ties a ball of mass 0.15 kg to one end of a light string 0.60 m long and holds the other end O, so that the ball moves in a vertical circle. The ball passes the top P at 3.5 m s$^{-1}$ and the bottom Q at 6.0 m s$^{-1}$. ' + GE,
    [P(2, 2, r'求小球在 P 點時繩的張力。', r'Find the tension in the string when the ball is at P.',
       r'$T+mg=\dfrac{mv^2}{r}$ \quad 1M\\$T=0.15\left(\dfrac{3.5^2}{0.60}-9.81\right)=%s$ N \quad 1A' % sf(Tt),
       r'$T+mg=\dfrac{mv^2}{r}$ \quad 1M\\$T=0.15\left(\dfrac{3.5^2}{0.60}-9.81\right)=%s$ N \quad 1A' % sf(Tt), '1M+1A'),
     P(2, 2, r'求小球在 Q 點時繩的張力。', r'Find the tension in the string when the ball is at Q.',
       r'$T-mg=\dfrac{mv^2}{r}$ \quad 1M\\$T=0.15\left(\dfrac{6.0^2}{0.60}+9.81\right)=%s$ N \quad 1A' % sf(Tb),
       r'$T-mg=\dfrac{mv^2}{r}$ \quad 1M\\$T=0.15\left(\dfrac{6.0^2}{0.60}+9.81\right)=%s$ N \quad 1A' % sf(Tb), '1M+1A'),
     P(1, 2, r'若繩不夠堅韌，最可能在哪一點斷掉？試解釋。', r'If the string is not strong enough, at which point is it most likely to break? Explain.',
       r'Q 點：該處速率最大，而且張力要同時抵消重量並提供向心力，張力最大。 \quad 1',
       r'At Q: the speed is greatest there and the tension must both balance the weight and provide the centripetal force, so the tension is greatest. \quad 1', '1')],
    **figs(fig_string, '0.60 m')))

# SQ10 中 越野車越過坡頂
r, m, v = 25, 1400, 12
vmax = math.sqrt(G * r)
N = m * (G - v ** 2 / r)
Q.append(sq(2,
    r'一輛質量 1400 kg 的越野車駛過一條山路的坡頂，坡頂可視為半徑 25 m 的圓弧。' + GZ,
    r'An off-road vehicle of mass 1400 kg drives over the crest of a hill road. The crest can be treated as a circular arc of radius 25 m. ' + GE,
    [P(2, 2, r'求車以 12 m s$^{-1}$ 經過坡頂時路面對車的正向反作用力。', r'Find the normal reaction from the road on the vehicle when it passes the crest at 12 m s$^{-1}$.',
       r'$mg-R=\dfrac{mv^2}{r}$ \quad 1M\\$R=1400\left(9.81-\dfrac{144}{25}\right)=%s$ N \quad 1A' % sf(N),
       r'$mg-R=\dfrac{mv^2}{r}$ \quad 1M\\$R=1400\left(9.81-\dfrac{144}{25}\right)=%s$ N \quad 1A' % sf(N), '1M+1A'),
     P(2, 2, r'求車經過坡頂而不離開路面的最高速率。', r'Find the maximum speed at which the vehicle can pass the crest without leaving the road.',
       r'$R=0$：$mg=\dfrac{mv^2}{r}$ \quad 1M\\$v=\sqrt{9.81(25)}=%s$ m s$^{-1}$ \quad 1A' % sf(vmax),
       r'$R=0$: $mg=\dfrac{mv^2}{r}$ \quad 1M\\$v=\sqrt{9.81(25)}=%s$ m s$^{-1}$ \quad 1A' % sf(vmax), '1M+1A'),
     P(2, 2, r'車上載滿乘客後總質量增加。(b) 的答案會否改變？在坡頂高速行駛為何危險？', r'With more passengers the total mass increases. Will the answer to (b) change? Why is it dangerous to drive fast over the crest?',
       r'不會，$v=\sqrt{gr}$ 與質量無關。 \quad 1\\車速越接近此值，路面對輪胎的正向反作用力越小，摩擦力也越小，難以轉向及煞車。 \quad 1',
       r'No, $v=\sqrt{gr}$ does not depend on mass. \quad 1\\As the speed approaches this value, the normal reaction on the tyres becomes small, so the friction is also small, making steering and braking difficult. \quad 1', '1+1')],
    **figs(fig_road, True, '25 m', 'car')))

# ---------------- vert S ----------------
v = math.sqrt(G * 5.2)
Q.append(s(1, 2, 3,
    r'電單車雜技員在半徑 5.2 m 的豎直「死亡之球」鐵籠內側行駛。求電單車經過最高點而不脫離籠壁的最低速率。' + GZ,
    r'A motorcycle stunt rider rides on the inside of a vertical “globe of death” cage of radius 5.2 m. Find the minimum speed for the motorcycle to pass the top without leaving the cage. ' + GE,
    r'$mg=\dfrac{mv^2}{r}$ \quad 1M\\$v=\sqrt{9.81(5.2)}=%s$ m s$^{-1}$ \quad 1A' % sf(v),
    r'$mg=\dfrac{mv^2}{r}$ \quad 1M\\$v=\sqrt{9.81(5.2)}=%s$ m s$^{-1}$ \quad 1A' % sf(v)))

N = 28 * (G + 3.0 ** 2 / 2.0)
Q.append(s(1, 2, 3,
    r'一名質量 28 kg 的小孩盪鞦韆，鞦韆繩長 2.0 m。小孩經過最低點時的速率為 3.0 m s$^{-1}$。求鞦韆座對小孩的正向反作用力。' + GZ,
    r'A child of mass 28 kg is on a swing with ropes 2.0 m long. The child passes the lowest point at 3.0 m s$^{-1}$. Find the normal reaction from the seat on the child. ' + GE,
    r'$R-mg=\dfrac{mv^2}{r}$ \quad 1M\\$R=28\left(9.81+\dfrac{9.0}{2.0}\right)=%s$ N \quad 1A' % sf(N),
    r'$R-mg=\dfrac{mv^2}{r}$ \quad 1M\\$R=28\left(9.81+\dfrac{9.0}{2.0}\right)=%s$ N \quad 1A' % sf(N)))

k = 1 + 15 ** 2 / (12 * G)
Q.append(s(2, 2, 3,
    r'過山車以 15 m s$^{-1}$ 經過路軌一個凹位的最低點，該處可視為半徑 12 m 的圓弧。座位對乘客的正向反作用力是乘客重量的多少倍？' + GZ,
    r'A roller coaster passes the lowest point of a dip at 15 m s$^{-1}$; the track there can be treated as a circular arc of radius 12 m. How many times the weight of a passenger is the normal reaction from the seat on him? ' + GE,
    r'$R-mg=\dfrac{mv^2}{r}$，$\dfrac{R}{mg}=1+\dfrac{v^2}{rg}$ \quad 1M\\$=1+\dfrac{225}{12(9.81)}=%s$ \quad 1A' % sf(k),
    r'$R-mg=\dfrac{mv^2}{r}$, $\dfrac{R}{mg}=1+\dfrac{v^2}{rg}$ \quad 1M\\$=1+\dfrac{225}{12(9.81)}=%s$ \quad 1A' % sf(k)))

v = math.sqrt(G * 18 / 2)
Q.append(s(2, 3, 4,
    r'一名單車手駛過一個駝峰的最高點，駝峰頂部可視為半徑 18 m 的圓弧。若路面對單車的正向反作用力只有單車連車手重量的一半，求單車的速率。' + GZ,
    r'A cyclist passes the top of a hump which can be treated as a circular arc of radius 18 m. If the normal reaction from the road on the bicycle is only half the weight of the bicycle and rider, find the speed of the bicycle. ' + GE,
    r'$mg-R=\dfrac{mv^2}{r}$，$R=\tfrac{1}{2}mg$ \quad 1M\\$\tfrac{1}{2}g=\dfrac{v^2}{18}$ \quad 1M\\$v=%s$ m s$^{-1}$ \quad 1A' % sf(v),
    r'$mg-R=\dfrac{mv^2}{r}$ with $R=\tfrac{1}{2}mg$ \quad 1M\\$\tfrac{1}{2}g=\dfrac{v^2}{18}$ \quad 1M\\$v=%s$ m s$^{-1}$ \quad 1A' % sf(v)))

mb, rb, vb = 0.30, 1.1, 4.5
Tt = mb * (vb ** 2 / rb - G)
Q.append(s(2, 2, 3,
    r'一個質量 %s kg 的空水桶以繩在豎直平面上揮動，圓周半徑為 %s m。水桶以 %s m s$^{-1}$ 經過最高點。求此時繩的張力。' % (sf(mb, 2), sf(rb, 2), sf(vb, 2)) + GZ,
    r'An empty bucket of mass %s kg is swung on a rope in a vertical circle of radius %s m. The bucket passes the top at %s m s$^{-1}$. Find the tension in the rope at this moment. ' % (sf(mb, 2), sf(rb, 2), sf(vb, 2)) + GE,
    r'$T+mg=\dfrac{mv^2}{r}$ \quad 1M\\$T=%s\left(\dfrac{%s^2}{%s}-9.81\right)=%s$ N \quad 1A' % (sf(mb, 2), sf(vb, 2), sf(rb, 2), sf(Tt)),
    r'$T+mg=\dfrac{mv^2}{r}$ \quad 1M\\$T=%s\left(\dfrac{%s^2}{%s}-9.81\right)=%s$ N \quad 1A' % (sf(mb, 2), sf(vb, 2), sf(rb, 2), sf(Tt))))

v = math.sqrt(5 * G * 3.0)
Q.append(s(3, 3, 4,
    r'玩具車在光滑的豎直圓環路軌內側行駛，圓環半徑為 3.0 m。求玩具車在最低點最少要有多大的速率，才能經過最高點而不離開路軌。' + GZ,
    r'A toy car moves on the inside of a smooth vertical circular loop of radius 3.0 m. Find the minimum speed that the car must have at the bottom in order to pass the top without leaving the track. ' + GE,
    r'最高點：$v_\text{頂}^2=gr$ \quad 1M\\$\tfrac{1}{2}mv^2=\tfrac{1}{2}m(gr)+mg(2r)$，$v^2=5gr$ \quad 1M\\$v=\sqrt{5(9.81)(3.0)}=%s$ m s$^{-1}$ \quad 1A' % sf(v),
    r'At the top: $v_\text{top}^2=gr$ \quad 1M\\$\tfrac{1}{2}mv^2=\tfrac{1}{2}m(gr)+mg(2r)$, so $v^2=5gr$ \quad 1M\\$v=\sqrt{5(9.81)(3.0)}=%s$ m s$^{-1}$ \quad 1A' % sf(v)))


# ---------------- 自我檢查 ----------------
def _selfcheck():
    for opts, cor, let in CHECK:
        assert opts['ABCD'.index(let)] == cor, (opts, cor, let)
        assert len(set(opts)) == 4, opts
    for q in Q:
        if q['kind'] == 'MC':
            for k_ in ('opts', 'opts_zh', 'opts_en'):
                if k_ in q:
                    assert len(set(q[k_])) == 4, q[k_]
    from collections import Counter
    c = Counter((q['topic'], q['kind']) for q in Q)
    want = {('kin', 'MC'): 17, ('kin', 'SQ'): 10, ('kin', 'S'): 7, ('horiz', 'MC'): 17, ('horiz', 'SQ'): 10,
            ('horiz', 'S'): 7, ('vert', 'MC'): 16, ('vert', 'SQ'): 10, ('vert', 'S'): 6}
    assert dict(c) == want, c
    for q in Q:
        if q['kind'] == 'SQ':
            assert 2 <= len(q['parts']) <= 4 and 2 <= sum(p['marks'] for p in q['parts']) <= 8, q['zh'][:30]
        if q['kind'] == 'S':
            assert 2 <= q['marks'] <= 3
    d = Counter(q['diff'] for q in Q)
    assert 25 <= d[1] <= 35 and 42 <= d[2] <= 58 and 15 <= d[3] <= 25, d
    return d


_selfcheck()

if __name__ == '__main__':
    from collections import Counter
    print('diff', sorted(Counter(q['diff'] for q in Q).items()))
    print('ans', sorted(Counter(q['answer'] for q in Q if q['kind'] == 'MC').items()))
    print('fig', sum(1 for q in Q if any(k in q for k in ('fig', 'fig_zh'))))
    print('SQ fig', sum(1 for q in Q if q['kind'] == 'SQ' and any(k in q for k in ('fig', 'fig_zh'))))
