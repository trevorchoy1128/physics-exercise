# C3 新題 批次 C3-b6：眼睛與視覺缺陷、量度焦距及應用
import math
import random
import sys as _sys, os as _os; _sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
from figlib import thermometer, bulb  # noqa: F401

TOPICS = {
    'eye': {'zh': '眼睛與視覺缺陷', 'en': 'The eye and defects of vision'},
    'exp': {'zh': '量度焦距及應用', 'en': 'Measuring focal length and applications'},
}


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


def sg(x, n=3):
    """帶正負號（正數加 +）。"""
    return ('+' if x > 0 else '') + sf(x, n)


def lv(u, f):
    """由 u、f 求 v（實正虛負）。"""
    return 1.0 / (1.0 / f - 1.0 / u)


def lu(v, f):
    return 1.0 / (1.0 / f - 1.0 / v)


def lf(u, v):
    return 1.0 / (1.0 / u + 1.0 / v)


# ---------------- 圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round,line join=round]'
END = r'\end{tikzpicture}'
LAB = {
    'zh': {'lens': '晶狀體', 'retina': '視網膜', 'glasses': '眼鏡', 'eye': '眼睛', 'far': '遠點', 'near': '近點',
           'clear': '看得清楚的範圍', 'obj': '物體', 'screen': '屏幕', 'rule': '米尺', 'window': '遠處的窗',
           'L': '透鏡', 'lamp': '燈泡', 'cross': '有十字孔的物體', 'slide': '幻燈片', 'sensor': '感光元件',
           'image': '像', 'ns': '（不按比例）', 'cam': '照相機', 'pin': '大頭針', 'mirror': '平面鏡',
           'pos1': '位置 1', 'pos2': '位置 2', 'X': 'X'},
    'en': {'lens': 'eye lens', 'retina': 'retina', 'glasses': 'spectacle lens', 'eye': 'eye', 'far': 'far point',
           'near': 'near point', 'clear': 'range of clear vision', 'obj': 'object', 'screen': 'screen', 'rule': 'metre rule',
           'window': 'distant window', 'L': 'lens', 'lamp': 'lamp', 'cross': 'object with cross-wire',
           'slide': 'slide', 'sensor': 'image sensor', 'image': 'image', 'ns': '(not to scale)', 'cam': 'camera',
           'pin': 'pin', 'mirror': 'plane mirror', 'pos1': 'position 1', 'pos2': 'position 2', 'X': 'X'},
}


def ray(x1, y1, x2, y2, opt='thick', arrow=True):
    if not arrow:
        return r'\draw[%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, x1, y1, x2, y2)
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    return (r'\draw[%s,-{Stealth[length=2.2mm]}] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, x1, y1, mx, my) +
            r'\draw[%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, mx, my, x2, y2))


def dash(x1, y1, x2, y2):
    return r'\draw[dashed] (%.3f,%.3f) -- (%.3f,%.3f);' % (x1, y1, x2, y2)


def convex(x, h=1.0, lab=None, pos='above', y0=0.0):
    s = r'\draw[line width=1.1pt,{Stealth[length=2.2mm]}-{Stealth[length=2.2mm]}] (%.3f,%.3f) -- (%.3f,%.3f);' % (x, y0 - h, x, y0 + h)
    if lab:
        s += r'\node[%s,inner sep=2pt] at (%.3f,%.3f) {%s};' % (pos, x, y0 + h if pos == 'above' else y0 - h, lab)
    return s


def concave(x, h=1.0, lab=None, pos='above', y0=0.0):
    s = (r'\draw[line width=1.1pt,{Stealth[length=2.2mm,reversed]}-{Stealth[length=2.2mm,reversed]}] (%.3f,%.3f) -- (%.3f,%.3f);'
         % (x, y0 - h, x, y0 + h))
    if lab:
        s += r'\node[%s,inner sep=2pt] at (%.3f,%.3f) {%s};' % (pos, x, y0 + h if pos == 'above' else y0 - h, lab)
    return s


def dimh(x1, x2, y, lab=None, pos='below'):
    s = r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (%.3f,%.3f) -- (%.3f,%.3f)' % (x1, y, x2, y)
    if lab:
        s += r' node[midway,%s,inner sep=2pt] {%s}' % (pos, lab)
    return s + ';'


def tick(x, y, h=0.15):
    return r'\draw[gray] (%.3f,%.3f) -- (%.3f,%.3f);' % (x, y - h, x, y + h)


def arrow_obj(x, y0, h, opt='very thick', dashed=False):
    o = opt + (',dashed' if dashed else '')
    return r'\draw[%s,-{Stealth[length=2.4mm]}] (%.3f,%.3f) -- (%.3f,%.3f);' % (o, x, y0, x, y0 + h)


def eyeball(R=1.3, xl=-1.0, L='zh', labels=True, lens_lab_pos=(-1.0, 1.55)):
    """眼球：圓、晶狀體（橢圓）、視網膜（右邊粗弧）。"""
    t = LAB[L]
    s = r'\draw[line width=0.7pt] (0,0) circle (%.3f);' % R
    s += r'\draw[line width=2.2pt,gray!70] (%.3f,%.3f) arc[start angle=-55,end angle=55,radius=%.3f];' % (
        R * math.cos(math.radians(-55)), R * math.sin(math.radians(-55)), R)
    s += r'\draw[line width=0.7pt,fill=gray!15] (%.3f,0) ellipse (0.16 and 0.62);' % xl
    if labels:
        s += r'\draw[gray] (%.3f,0.5) -- (%.3f,%.3f) node[above,inner sep=1pt,text=black] {%s};' % (xl, lens_lab_pos[0], lens_lab_pos[1], t['lens'])
        s += r'\draw[gray] (%.3f,%.3f) -- (%.3f,%.3f) node[right,inner sep=1pt,text=black] {%s};' % (
            R * math.cos(math.radians(35)), R * math.sin(math.radians(35)), R + 0.45, 1.35, t['retina'])
    return s


def _hit_circle(x0, y0, dx, dy, R):
    """由 (x0,y0) 沿 (dx,dy) 方向（t>0）與圓 x²+y²=R² 的交點。"""
    a = dx * dx + dy * dy
    b = 2 * (x0 * dx + y0 * dy)
    c = x0 * x0 + y0 * y0 - R * R
    t = (-b + math.sqrt(b * b - 4 * a * c)) / (2 * a)
    return x0 + t * dx, y0 + t * dy


def eyefig(L, focus=1.3, src=None, glasses=None, gx=-2.6, labels=True, ylist=(0.45, -0.45), extra='', xstart=-4.4,
           mark=None):
    """眼睛光線圖。focus：光線在主軸上會聚的 x（視網膜在 x=1.3）。
    src=None：平行光（遠物）；src=x：由主軸上 x 處的點光源發出。
    glasses='concave'/'convex'：在 gx 放眼鏡，光線經眼鏡後再到晶狀體，最後會聚於 focus。"""
    R, xl = 1.3, -1.0
    s = PIC + eyeball(R, xl, L, labels)
    for y in ylist:
        if glasses:
            yg = y
            if src is None:
                s += ray(xstart, yg, gx, yg)
            else:
                yg = y * (gx - src) / (xl - src) * 0.75
                s += ray(src, 0, gx, yg)
            yl = y * (1.35 if glasses == 'concave' else 0.62)
            s += ray(gx, yg, xl, yl)
            y0 = yl
        else:
            if src is None:
                s += ray(xstart, y, xl, y)
            else:
                s += ray(src, 0, xl, y)
            y0 = y
        dx, dy = focus - xl, -y0
        if focus <= R:
            hx, hy = _hit_circle(xl, y0, dx, dy, R)
            s += r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (xl, y0, hx, hy)
        else:
            hx, hy = _hit_circle(xl, y0, dx, dy, R)
            s += r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (xl, y0, hx, hy)
            s += dash(hx, hy, focus, 0)
    if src is not None:
        s += r'\fill (%.3f,0) circle (1.6pt);' % src
    if glasses:
        s += (concave if glasses == 'concave' else convex)(gx, 1.0, LAB[L]['glasses'])
    if mark:
        s += r'\fill (%.3f,0) circle (1.5pt); \node[below,inner sep=3pt] at (%.3f,0) {%s};' % (focus, focus, mark)
    s += extra
    return s + END


def rangefig(L, pts, shade=None, shade_lab=True, W=9.0, eye_lab=True):
    """看得清楚的範圍示意圖（不按比例）：pts=[(x, 上標籤, 下標籤)]；shade=(x1,x2)；x2='inf' 表示延伸到右端。"""
    t = LAB[L]
    s = PIC
    s += r'\draw[thick,-{Stealth[length=2mm]}] (0,0) -- (%.2f,0);' % (W + 0.3)
    # 眼睛符號（望向右）
    s += r'\draw[line width=0.7pt] (-0.35,0.22) .. controls (-0.15,0.22) and (-0.03,0.09) .. (0,0) .. controls (-0.03,-0.09) and (-0.15,-0.22) .. (-0.35,-0.22);'
    s += r'\draw[line width=0.6pt] (-0.07,0.1) arc[start angle=30,end angle=-30,radius=0.2]; \fill (-0.09,0) circle (0.04);'
    if eye_lab:
        s += r'\node[below,inner sep=2pt] at (-0.2,-0.3) {%s};' % t['eye']
    if shade:
        x1, x2 = shade
        x2v = W if x2 == 'inf' else x2
        s += r'\fill[gray!30] (%.3f,0.1) rectangle (%.3f,0.35);' % (x1, x2v)
        if shade_lab:
            s += r'\node[above,inner sep=2pt,font=\footnotesize] at (%.3f,0.35) {%s};' % ((x1 + x2v) / 2, t['clear'])
    for x, up, dn in pts:
        s += r'\draw[thick] (%.3f,-0.12) -- (%.3f,0.12);' % (x, x)
        if up:
            s += r'\node[above,inner sep=2pt] at (%.3f,%.3f) {%s};' % (x, 0.85 if shade else 0.12, up)
        if dn:
            s += r'\node[below,inner sep=3pt,align=center] at (%.3f,-0.12) {%s};' % (x, dn)
    return s + END


def table(rows, hw=3.0, cw=1.5, rh=0.62):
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


def grid_graph(nx, ny, xper, yper, xlab, ylab, pts=(), lines=(), xfmt='%.0f', yfmt='%.0f', labels=(), xstep=1, ystep=1):
    """方格紙：1 cm 大格、0.2 cm 小格（正方形）。"""
    b = r'\begin{tikzpicture}[font=\small]'
    b += r'\draw[step=0.2,gray!35,very thin] (0,0) grid (%d,%d);' % (nx, ny)
    b += r'\draw[step=1,gray!80,thin] (0,0) grid (%d,%d);' % (nx, ny)
    b += r'\draw[thick,-{Stealth[length=2mm]}] (0,0) -- (%.1f,0); \draw[thick,-{Stealth[length=2mm]}] (0,0) -- (0,%.1f);' % (nx + 0.6, ny + 0.6)
    b += r'\node[below left,font=\scriptsize] at (0,0) {0};'
    for i in range(xstep, nx + 1, xstep):
        b += r'\draw (%d,0) -- (%d,-0.1) node[below,font=\scriptsize] {%s};' % (i, i, xfmt % (i * xper))
    for j in range(ystep, ny + 1, ystep):
        b += r'\draw (0,%d) -- (-0.1,%d) node[left,font=\scriptsize] {%s};' % (j, j, yfmt % (j * yper))
    b += r'\node[below] at (%.1f,-0.6) {%s};' % (nx / 2, xlab)
    b += r'\node[above right] at (0,%.1f) {%s};' % (ny + 0.6, ylab)
    for x, y in pts:
        X, Y = x / xper, y / yper
        b += r'\draw[thick] (%.3f,%.3f) -- ++(0.1,0.1) (%.3f,%.3f) -- ++(-0.1,0.1) (%.3f,%.3f) -- ++(0.1,-0.1) (%.3f,%.3f) -- ++(-0.1,-0.1);' % ((X, Y) * 4)
    for (x1, y1), (x2, y2) in lines:
        b += r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (x1 / xper, y1 / yper, x2 / xper, y2 / yper)
    for x, y, lab in labels:
        b += r'\node[fill=white,inner sep=1.5pt] at (%.3f,%.3f) {%s};' % (x / xper, y / yper, lab)
    return b + r'\end{tikzpicture}'


def rule_bar(x1, x2, y=-1.55):
    s = r'\draw[fill=gray!10] (%.3f,%.3f) rectangle (%.3f,%.3f);' % (x1, y - 0.18, x2, y + 0.18)
    n = int((x2 - x1) / 0.25)
    for i in range(n + 1):
        x = x1 + i * 0.25
        s += r'\draw[very thin] (%.3f,%.3f) -- (%.3f,%.3f);' % (x, y + 0.18, x, y + (0.02 if i % 4 else -0.05))
    return s


def bench(L, u_lab=None, v_lab=None, xo=1.3, xl=4.6, xs=8.6, show_rule=True, image=True, lens_lab='L'):
    """u–v 實驗：燈泡＋十字孔物體、凸透鏡、屏幕、米尺。"""
    t = LAB[L]
    s = PIC + bulb(0.35, 0.15, 0.9)
    s += r'\node[left,inner sep=2pt] at (-0.1,0.15) {%s};' % t['lamp']
    s += r'\draw[thick,fill=gray!25] (%.3f,-0.75) rectangle (%.3f,0.95);' % (xo - 0.05, xo + 0.05)
    s += r'\draw (%.3f,0.15) circle (0.22); \draw (%.3f,-0.07) -- (%.3f,0.37) (%.3f,0.15) -- (%.3f,0.15);' % (xo, xo, xo, xo - 0.22, xo + 0.22)
    s += r'\node[above,inner sep=2pt,align=center] at (%.3f,0.95) {%s};' % (xo, t['cross'])
    s += r'\draw[dashed,gray] (%.3f,0.15) -- (%.3f,0.15);' % (xo, xs)
    s += convex(xl, 1.0, lens_lab, y0=0.15)
    s += r'\draw[line width=2.4pt] (%.3f,-0.9) -- (%.3f,1.2); \node[above,inner sep=2pt] at (%.3f,1.2) {%s};' % (xs, xs, xs, t['screen'])
    if image:
        s += r'\draw[very thick,-{Stealth[length=2mm]}] (%.3f,0.15) -- (%.3f,-0.45);' % (xs - 0.12, xs - 0.12)
    if show_rule:
        s += rule_bar(0.0, 9.2, -1.35)
        s += r'\node[right,inner sep=2pt] at (9.2,-1.35) {%s};' % t['rule']
    y = -1.95 if show_rule else -1.2
    if u_lab:
        s += r'\draw[gray] (%.3f,-0.8) -- (%.3f,%.3f) (%.3f,-1.0) -- (%.3f,%.3f);' % (xo, xo, y - 0.15, xl, xl, y - 0.15)
        s += dimh(xo, xl, y, u_lab)
    if v_lab:
        s += r'\draw[gray] (%.3f,-1.0) -- (%.3f,%.3f);' % (xs, xs, y - 0.15)
        s += dimh(xl, xs, y, v_lab)
    return s + END


def distant(L, v_lab=None, rule=True):
    """遠物法：遠處的窗、凸透鏡、屏幕上倒立的像。"""
    t = LAB[L]
    s = PIC
    s += r'\draw[thick] (0,-0.7) rectangle (1.2,1.1); \draw (0.6,-0.7) -- (0.6,1.1) (0,0.2) -- (1.2,0.2);'
    s += r'\node[above,inner sep=2pt] at (0.6,1.1) {%s};' % t['window']
    s += r'\draw[dashed,gray] (1.2,0.2) -- (8.4,0.2);'
    s += r'\draw[thick] (2.25,0.05) -- (2.45,0.35) (2.45,0.05) -- (2.65,0.35);'
    s += convex(5.2, 1.0, 'L', y0=0.2)
    s += r'\draw[line width=2.4pt] (8.4,-0.8) -- (8.4,1.2); \node[above,inner sep=2pt] at (8.4,1.2) {%s};' % t['screen']
    s += r'\draw (8.22,-0.25) rectangle (8.32,0.45); \draw (8.22,0.1) -- (8.32,0.1);'
    s += r'\node[right,inner sep=3pt,font=\footnotesize] at (8.5,0.1) {%s};' % t['image']
    if rule:
        s += rule_bar(3.6, 9.2, -1.35)
    if v_lab:
        s += r'\draw[gray] (5.2,-0.85) -- (5.2,-2.05) (8.4,-0.85) -- (8.4,-2.05);'
        s += dimh(5.2, 8.4, -1.95, v_lab)
    return s + END


def projector(L, u_lab=None, v_lab=None, notscale=True):
    t = LAB[L]
    s = PIC + bulb(0.0, 0.15, 0.9)
    s += r'\node[left,inner sep=2pt] at (-0.45,0.15) {%s};' % t['lamp']
    s += r'\draw[thick,fill=gray!15] (0.85,-0.55) rectangle (0.95,0.85);'
    s += arrow_obj(0.9, 0.15, 0.55, 'thick')
    s += r'\node[below,inner sep=2pt] at (0.9,-0.55) {%s};' % t['slide']
    s += r'\draw[dashed,gray] (0.9,0.15) -- (8.6,0.15);'
    s += convex(2.4, 0.9, 'L', y0=0.15)
    s += r'\draw[thick] (4.0,0.0) -- (4.2,0.3) (4.2,0.0) -- (4.4,0.3);'
    s += r'\draw[line width=2.4pt] (8.6,-1.5) -- (8.6,1.8); \node[above,inner sep=2pt] at (8.6,1.8) {%s};' % t['screen']
    s += r'\draw[very thick,-{Stealth[length=2.4mm]}] (8.45,0.15) -- (8.45,-1.3);'
    if u_lab:
        s += r'\draw[gray] (0.9,-1.05) -- (0.9,-1.9) (2.4,-0.85) -- (2.4,-1.9) (8.6,-1.6) -- (8.6,-1.9);'
        s += dimh(0.9, 2.4, -1.8, u_lab)
    if v_lab:
        s += dimh(2.4, 8.6, -1.8, v_lab)
    if notscale:
        s += r'\node[right,font=\footnotesize] at (4.6,1.5) {%s};' % t['ns']
    return s + END


def camera(L, u_lab=None, v_lab=None, notscale=True):
    t = LAB[L]
    s = PIC
    s += arrow_obj(0.3, 0.0, 1.6, 'very thick')
    s += r'\node[below,inner sep=2pt] at (0.3,0) {%s};' % t['obj']
    s += r'\draw[thick] (1.6,0.5) -- (1.8,0.8) (1.8,0.5) -- (2.0,0.8);'
    s += r'\draw[dashed,gray] (0,0) -- (7.5,0);'
    s += r'\draw[thick] (5.0,-1.0) rectangle (7.4,1.0);'
    s += r'\node[above,inner sep=2pt] at (6.2,1.0) {%s};' % t['cam']
    s += convex(5.0, 0.85, None)
    s += r'\node[left,inner sep=2pt] at (4.95,0.9) {L};'
    s += r'\draw[line width=2.4pt,gray!70] (7.25,-0.85) -- (7.25,0.85);'
    s += r'\draw[very thick,-{Stealth[length=2mm]}] (7.1,0) -- (7.1,-0.45);'
    s += r'\draw[gray] (7.25,0.85) -- (7.9,1.3) node[right,inner sep=1pt,text=black] {%s};' % t['sensor']
    if u_lab:
        s += r'\draw[gray] (0.3,-0.45) -- (0.3,-1.65) (5.0,-1.0) -- (5.0,-1.65);'
        s += dimh(0.3, 5.0, -1.55, u_lab)
    if v_lab:
        s += r'\draw[gray] (7.25,-1.0) -- (7.25,-1.65);'
        s += dimh(5.0, 7.25, -1.55, v_lab)
    if notscale:
        s += r'\node[right,font=\footnotesize] at (1.0,1.85) {%s};' % t['ns']
    return s + END


def magnifier(L, u, f, h=0.6, scale=0.18, eye=True, show_F=True):
    """放大鏡：物體在 F 內，虛像（虛線）在左，光線及反向延長線（按比例 scale cm/單位... 以圖單位計）。"""
    t = LAB[L]
    v = lv(u, f)  # 負
    m = -v / u
    X0 = 6.0  # 透鏡 x
    xo, xi, xf = X0 - u * scale, X0 + v * scale, X0 - f * scale
    hi = h * m
    s = PIC
    s += r'\draw[dashed,gray] (%.3f,0) -- (%.3f,0);' % (min(xi, xf) - 0.4, X0 + 3.0)
    s += convex(X0, max(1.0, hi + 0.3), 'L')
    s += arrow_obj(xo, 0, h, 'very thick')
    s += arrow_obj(xi, 0, hi, 'thick', dashed=True)
    s += r'\node[left,inner sep=2pt] at (%.3f,%.3f) {I};' % (xi, hi * 0.6)
    s += r'\node[below,inner sep=2pt] at (%.3f,0) {O};' % xo
    if show_F:
        for xx in (xf, X0 + f * scale):
            s += r'\fill (%.3f,0) circle (1.4pt);' % xx
        s += r'\node[below,inner sep=3pt] at (%.3f,0) {F};' % xf
        s += r'\node[below,inner sep=3pt] at (%.3f,0) {F$^\prime$};' % (X0 + f * scale)
    # 光線 1：平行主軸 → 經 F'
    xF2 = X0 + f * scale
    s += ray(xo, h, X0, h)
    ex = X0 + 2.6
    ey = h + (0 - h) / (xF2 - X0) * (ex - X0)
    s += ray(X0, h, ex, ey)
    s += dash(X0, h, xi, hi)
    # 光線 2：經光心
    s += ray(xo, h, X0, 0)
    s += ray(X0, 0, ex, -h / (X0 - xo) * (ex - X0))
    s += dash(X0, 0, xi, hi)
    if eye:
        s += r'\begin{scope}[shift={(%.3f,%.3f)}]' % (X0 + 3.0, -0.25)
        s += r'\draw[line width=0.7pt] (0.35,0.22) .. controls (0.15,0.22) and (0.03,0.09) .. (0,0) .. controls (0.03,-0.09) and (0.15,-0.22) .. (0.35,-0.22);'
        s += r'\draw[line width=0.6pt] (0.07,0.1) arc[start angle=150,end angle=210,radius=0.2]; \fill (0.09,0) circle (0.04);'
        s += r'\node[below,inner sep=2pt] at (0.2,-0.25) {E};'
        s += r'\end{scope}'
    return s + END


def figs(fn, *a, **k):
    return {'fig_zh': fn('zh', *a, **k), 'fig_en': fn('en', *a, **k)}


# ---------------- 題目 helper ----------------
Q = []
CHECK = []
_RNG = random.Random(3606)
_USED = {'A': 0, 'B': 0, 'C': 0, 'D': 0}
STORD = ['1', '2', '3', '12', '13', '23', '123']


def _pick():
    m = min(_USED.values())
    c = [k for k in 'ABCD' if _USED[k] == m]
    return _RNG.choice(c)


def st(n):
    m = {'1': ('只有 (1)', '(1) only'), '2': ('只有 (2)', '(2) only'), '3': ('只有 (3)', '(3) only'),
         '12': ('只有 (1) 和 (2)', '(1) and (2) only'), '13': ('只有 (1) 和 (3)', '(1) and (3) only'),
         '23': ('只有 (2) 和 (3)', '(2) and (3) only'), '123': ('(1)、(2) 和 (3)', '(1), (2) and (3)')}
    return m[n]


def mc(T, diff, zh, en, correct, wrong, why_zh, why_en, stmt=False, letter=None, **kw):
    """correct / wrong：字串或 (中, 英)。stmt=True：判斷題，選項按 (1)(2)(3) 次序排列。"""
    if stmt:
        keys = [correct] + list(wrong)
        keys.sort(key=STORD.index)
        opts = [st(k) for k in keys]
        letter = 'ABCD'[keys.index(correct)]
        correct = st(correct)
    else:
        letter = letter or _pick()
        opts = list(wrong)
        opts.insert('ABCD'.index(letter), correct)
    _USED[letter] += 1
    assert len(opts) == 4
    d = {'kind': 'MC', 'diff': diff, 'topic': T, 'zh': zh, 'en': en, 'answer': letter, 'why_zh': why_zh, 'why_en': why_en}
    if any(isinstance(o, tuple) for o in opts):
        d['opts_zh'] = [o[0] if isinstance(o, tuple) else o for o in opts]
        d['opts_en'] = [o[1] if isinstance(o, tuple) else o for o in opts]
        CHECK.append((d['opts_zh'], correct[0] if isinstance(correct, tuple) else correct, letter))
        CHECK.append((d['opts_en'], correct[1] if isinstance(correct, tuple) else correct, letter))
    else:
        d['opts'] = opts
        CHECK.append((opts, correct, letter))
    d.update(kw)
    Q.append(d)
    return d


def sq(T, diff, zh, en, parts, **kw):
    d = {'kind': 'SQ', 'diff': diff, 'topic': T, 'zh': zh, 'en': en, 'parts': parts}
    d.update(kw)
    Q.append(d)
    return d


def P(marks, lines, zh, en, ms_zh, ms_en, mark, **kw):
    d = {'marks': marks, 'lines': lines, 'zh': zh, 'en': en, 'ms_zh': ms_zh, 'ms_en': ms_en, 'mark': mark}
    d.update(kw)
    return d


def s(T, diff, marks, lines, zh, en, ans_zh, ans_en, **kw):
    d = {'kind': 'S', 'diff': diff, 'topic': T, 'marks': marks, 'lines': lines, 'zh': zh, 'en': en,
         'ans_zh': ans_zh, 'ans_en': ans_en}
    d.update(kw)
    Q.append(d)
    return d


def cm(x, n=3):
    return sf(x, n) + ' cm'


# =====================================================================
# 眼睛與視覺缺陷：MC（33）
# =====================================================================
T = 'eye'

# 1
mc(T, 1, r'正常眼睛看着遠處的一座大廈時，大廈在視網膜上所成的像有甚麼性質？',
   r'A normal eye looks at a distant building. What is the nature of the image of the building formed on the retina?',
   ('實像、倒立、縮小', 'real, inverted and diminished'),
   [('虛像、正立、縮小', 'virtual, erect and diminished'), ('實像、正立、縮小', 'real, erect and diminished'),
    ('實像、倒立、放大', 'real, inverted and magnified')],
   r'晶狀體相當於凸透鏡，物距遠大於 $2f$，所以在視網膜（屏）上形成倒立、縮小的實像。像能落在視網膜上，必定是實像；我們覺得景物「正立」只是大腦的詮釋。',
   r'The eye lens acts as a convex lens and the object distance is much greater than $2f$, so a real, inverted, diminished image is formed on the retina (a screen). An image on the retina must be real; we perceive things as upright only because of the brain’s interpretation.')

# 2
mc(T, 1, r'一名近視的人不戴眼鏡看遠處的路牌。路牌的像在哪裏形成？原因可能是甚麼？',
   r'A short-sighted person looks at a distant road sign without spectacles. Where is the image of the sign formed, and what is a possible cause?',
   ('在視網膜前方；眼球太長', 'in front of the retina; the eyeball is too long'),
   [('在視網膜前方；眼球太短', 'in front of the retina; the eyeball is too short'),
    ('在視網膜後方；眼球太長', 'behind the retina; the eyeball is too long'),
    ('在視網膜後方；晶狀體太厚', 'behind the retina; the eye lens is too thick')],
   r'近視：遠物的光線經晶狀體後太早會聚，像落在視網膜前方。原因是眼球太長或晶狀體會聚能力太強（太厚）。眼球太短或晶狀體太薄則是遠視的成因。',
   r'Short sight: light from a distant object converges too early and the image falls in front of the retina. Causes: the eyeball is too long or the eye lens is too strong (too thick). A short eyeball or a thin lens causes long sight.')

# 3
mc(T, 1, r'一名遠視的人看眼前 25 cm 的書本時看不清楚。書本的像在哪裏形成？應配戴哪一種透鏡糾正？',
   r'A long-sighted person cannot see a book 25 cm in front of the eye clearly. Where is the image of the book formed, and which type of lens should be used to correct the defect?',
   ('在視網膜後方；凸透鏡', 'behind the retina; convex lens'),
   [('在視網膜後方；凹透鏡', 'behind the retina; concave lens'), ('在視網膜前方；凸透鏡', 'in front of the retina; convex lens'),
    ('在視網膜前方；凹透鏡', 'in front of the retina; concave lens')],
   r'遠視的眼睛會聚能力不足，近物的像落在視網膜後方。凸透鏡先把光線會聚一些，令像前移到視網膜上。',
   r'A long-sighted eye does not converge light enough, so the image of a near object falls behind the retina. A convex lens adds convergence and brings the image forward onto the retina.')

# 4
mc(T, 1, r'一般而言，正常眼睛的近點及遠點分別在哪裏？',
   r'In general, where are the near point and the far point of a normal eye?',
   ('眼前 25 cm；無窮遠處', '25 cm in front of the eye; at infinity'),
   [('眼前 25 cm；眼前 25 m', '25 cm in front of the eye; 25 m in front of the eye'),
    ('眼前 2.5 cm；無窮遠處', '2.5 cm in front of the eye; at infinity'),
    ('晶狀體的焦點；無窮遠處', 'the focal point of the eye lens; at infinity')],
   r'正常眼睛的近點約在眼前 25 cm（最近能看清楚的位置），遠點在無窮遠處。2.5 cm 只是晶狀體與視網膜的距離數量級。',
   r'For a normal eye the near point is about 25 cm in front of the eye (the nearest point seen clearly) and the far point is at infinity. 2.5 cm is only the order of the lens–retina distance.')

# 5
mc(T, 1, r'一名學生由望着窗外遠處的山改為望着桌上的書本。在這過程中，他的晶狀體的形狀和焦距如何改變？',
   r'A student changes from looking at a distant hill outside the window to looking at a book on the desk. How do the shape and the focal length of the eye lens change?',
   ('變厚；焦距變短', 'becomes thicker; focal length decreases'),
   [('變厚；焦距變長', 'becomes thicker; focal length increases'), ('變薄；焦距變短', 'becomes thinner; focal length decreases'),
    ('變薄；焦距變長', 'becomes thinner; focal length increases')],
   r'晶狀體與視網膜的距離（像距）固定。物體移近時 $u$ 減小，由 $\dfrac{1}{f}=\dfrac{1}{u}+\dfrac{1}{v}$，$v$ 不變而 $\dfrac{1}{u}$ 增大，所以 $f$ 要變短，晶狀體變厚（會聚能力增強）。',
   r'The lens–retina distance (image distance) is fixed. When the object comes closer, $u$ decreases; with $v$ fixed, $\dfrac{1}{f}=\dfrac{1}{u}+\dfrac{1}{v}$ increases, so $f$ must decrease and the lens becomes thicker (more converging).')

# 6
mc(T, 2, r'考慮以下有關一名近視的人的敘述：\\ (1) 他的遠點比正常眼睛的遠點近。\\ (2) 他的眼球可能比正常的短。\\ (3) 配戴凹透鏡可以糾正這個缺陷。\\ 以上哪些敘述正確？',
   r'Consider the following statements about a short-sighted person:\\ (1) His far point is nearer than that of a normal eye.\\ (2) His eyeball may be shorter than normal.\\ (3) The defect can be corrected by a concave lens.\\ Which of the statements are correct?',
   '13', ['12', '23', '123'],
   r'(1) 正確：近視的遠點不在無窮遠，而在眼前有限距離。(2) 錯誤：眼球太長才會令像落在視網膜前方；太短是遠視。(3) 正確：凹透鏡令光線先發散，像後移到視網膜上。',
   r'(1) Correct: the far point of a short-sighted eye is at a finite distance, not at infinity. (2) Wrong: an eyeball that is too long puts the image in front of the retina; a short eyeball causes long sight. (3) Correct: a concave lens diverges the light so the image moves back onto the retina.',
   stmt=True)

# 7
mc(T, 1, r'小明戴着眼鏡。從正面看，他的眼睛透過鏡片看起來比實際大，而且正立。小明最可能有哪種視覺缺陷？他的鏡片是哪一種透鏡？',
   r'Siu Ming wears spectacles. Seen from the front, his eyes look larger than they really are and erect through the lenses. Which defect of vision does Siu Ming most likely have, and what type of lens is used?',
   ('遠視；凸透鏡', 'long sight; convex lens'),
   [('近視；凸透鏡', 'short sight; convex lens'), ('遠視；凹透鏡', 'long sight; concave lens'), ('近視；凹透鏡', 'short sight; concave lens')],
   r'眼睛在鏡片的焦距以內，透過凸透鏡看會見到正立、放大的虛像（像放大鏡）。凹透鏡只會成正立、縮小的虛像。凸透鏡用來糾正遠視（或老花）。',
   r'The eyes are within the focal length of the lens; a convex lens then gives an erect, magnified virtual image (like a magnifying glass). A concave lens always gives an erect, diminished image. Convex lenses correct long sight (or presbyopia).')

# 8
FP = 160.0
f_ = -FP
wrong_n = lf(25.0, -FP)
mc(T, 2, r'一名近視的人的遠點在眼前 160 cm。要令他看清楚遠處的景物，他應配戴哪一種眼鏡？（假設眼鏡緊貼眼睛。）',
   r'The far point of a short-sighted person is 160 cm in front of his eye. Which spectacles should he wear so that he can see distant objects clearly? (Assume the spectacles are very close to the eye.)',
   ('焦距 160 cm 的凹透鏡', 'concave lens of focal length 160 cm'),
   [('焦距 160 cm 的凸透鏡', 'convex lens of focal length 160 cm'),
    ('焦距 80 cm 的凹透鏡', 'concave lens of focal length 80 cm'),
    ('焦距 %s cm 的凸透鏡' % sf(wrong_n), 'convex lens of focal length %s cm' % sf(wrong_n))],
   r'遠處景物 $u=\infty$，鏡片要在遠點形成虛像，$v=-160$ cm，所以 $\dfrac{1}{f}=0+\dfrac{1}{-160}$，$f=-160$ cm（凹透鏡，焦距 160 cm）。選 %s cm 凸透鏡的是誤把「近點糾正至 25 cm」的公式套用。' % sf(wrong_n),
   r'For a distant object $u=\infty$; the lens must form a virtual image at the far point, $v=-160$ cm. So $\dfrac{1}{f}=0+\dfrac{1}{-160}$, $f=-160$ cm (a concave lens of focal length 160 cm). The convex %s cm option comes from wrongly using the near-point correction to 25 cm.' % sf(wrong_n))

# 9
NP = 75.0
f9 = 1 / (1 / 25.0 - 1 / NP)
mc(T, 2, r'一名遠視的人的近點在眼前 75 cm。他要配戴眼鏡，令近點糾正至眼前 25 cm。所需鏡片的焦距是多少？（假設眼鏡緊貼眼睛。）',
   r'The near point of a long-sighted person is 75 cm in front of the eye. He wears spectacles so that his near point is corrected to 25 cm. What is the focal length of the lens needed? (Assume the spectacles are very close to the eye.)',
   '$+%s$ cm' % sf(f9), ['$+%s$ cm' % sf(lf(25.0, 75.0)), '$%s$ cm' % sf(-f9), '$+50.0$ cm'],
   r'書本 $u=25$ cm，鏡片在近點形成虛像 $v=-75$ cm：$\dfrac{1}{f}=\dfrac{1}{25}+\dfrac{1}{-75}$，$f=+%s$ cm。$+%s$ cm 是漏了虛像的負號；$%s$ cm 符號錯；$+50.0$ cm 是把 75 減 25。' % (sf(f9), sf(lf(25.0, 75.0)), sf(-f9)),
   r'Book at $u=25$ cm; the lens forms a virtual image at the near point, $v=-75$ cm: $\dfrac{1}{f}=\dfrac{1}{25}+\dfrac{1}{-75}$, $f=+%s$ cm. $+%s$ cm omits the minus sign of the virtual image; $%s$ cm has the wrong sign; $+50.0$ cm is just $75-25$.' % (sf(f9), sf(lf(25.0, 75.0)), sf(-f9)))

# 10
mc(T, 2, r'一名近視的人的遠點在眼前 40 cm。他所需眼鏡的焦強（以屈光度 D 表示，焦強 $=\dfrac{1}{f}$，$f$ 以 m 計）是多少？',
   r'The far point of a short-sighted person is 40 cm in front of the eye. What is the power of the spectacle lens he needs (in dioptres D, where power $=\dfrac{1}{f}$ with $f$ in m)?',
   r'$-2.5$ D', [r'$+2.5$ D', r'$-0.025$ D', r'$-40$ D'],
   r'$f=-40$ cm $=-0.40$ m，焦強 $=\dfrac{1}{-0.40}=-2.5$ D。$-0.025$ D 是用了 cm；$-40$ D 是把焦距當作焦強；$+2.5$ D 是凸透鏡，會令近視更差。',
   r'$f=-40$ cm $=-0.40$ m, power $=\dfrac{1}{-0.40}=-2.5$ D. $-0.025$ D uses cm instead of m; $-40$ D confuses focal length with power; $+2.5$ D is a convex lens which makes short sight worse.')

# 11
P11 = -3.0
mc(T, 2, r'一名近視的人看遠處景物時，配戴焦強為 $-3.00$ D 的眼鏡便剛好看得清楚。他不戴眼鏡時的遠點在眼前多遠？（假設眼鏡緊貼眼睛。）',
   r'A short-sighted person can just see distant objects clearly when wearing spectacles of power $-3.00$ D. How far in front of the eye is his far point without spectacles? (Assume the spectacles are very close to the eye.)',
   '%s cm' % sf(100 / 3.0), ['300 cm', '3.00 cm', '%s cm' % sf(100 / 3.0 * 2)],
   r'$f=\dfrac{1}{-3.00}$ m $=-0.333$ m $=-33.3$ cm。遠物經鏡片在遠點成虛像，遠點距離 $=|f|=33.3$ cm。300 cm 是把 D 當作 cm 的倒數；3.00 cm 是直接用數值；66.7 cm 是誤以為像在 $2f$。',
   r'$f=\dfrac{1}{-3.00}$ m $=-0.333$ m $=-33.3$ cm. A distant object is imaged at the far point, so the far point is $|f|=33.3$ cm away. 300 cm treats D as 1/cm; 3.00 cm uses the number directly; 66.7 cm wrongly puts the image at $2f$.')

# 12
r12, u12 = 2.4, 60.0
f12 = lf(u12, r12)
mc(T, 2, r'把眼睛看成一塊凸透鏡（晶狀體）和一塊屏（視網膜），兩者相距 2.4 cm。眼睛看清楚眼前 60 cm 的物體時，晶狀體的焦距是多少？',
   r'An eye is modelled as a convex lens (the eye lens) and a screen (the retina) 2.4 cm apart. When the eye sees an object 60 cm away clearly, what is the focal length of the eye lens?',
   '%s cm' % sf(f12), ['%s cm' % sf(1 / (1 / r12 - 1 / u12)), '2.40 cm', '1.20 cm'],
   r'像落在視網膜上，$v=2.4$ cm：$\dfrac{1}{f}=\dfrac{1}{60}+\dfrac{1}{2.4}$，$f=%s$ cm。%s cm 是把兩項相減；2.40 cm 是以為焦距等於像距（只適用於遠物）；1.20 cm 是誤以為像在 $2f$。' % (sf(f12), sf(1 / (1 / r12 - 1 / u12))),
   r'The image is on the retina, $v=2.4$ cm: $\dfrac{1}{f}=\dfrac{1}{60}+\dfrac{1}{2.4}$, $f=%s$ cm. %s cm subtracts the terms; 2.40 cm assumes $f$ equals the image distance (true only for distant objects); 1.20 cm wrongly puts the image at $2f$.' % (sf(f12), sf(1 / (1 / r12 - 1 / u12))))

# 13
r13 = 2.2
fmin = lf(25.0, r13)
fwrong = 1 / (1 / r13 - 1 / 25.0)
mc(T, 2, r'某人的眼睛正常，近點在眼前 25 cm，遠點在無窮遠處。他的晶狀體與視網膜相距 2.2 cm。他的晶狀體的焦距可以在哪個範圍內改變？',
   r'A person has normal vision: the near point is 25 cm in front of the eye and the far point is at infinity. The distance between his eye lens and retina is 2.2 cm. Within what range can the focal length of his eye lens vary?',
   ('%s cm 至 2.20 cm' % sf(fmin), '%s cm to 2.20 cm' % sf(fmin)),
   [('2.20 cm 至 %s cm' % sf(fwrong), '2.20 cm to %s cm' % sf(fwrong)),
    ('%s cm 至無窮大' % sf(fmin), '%s cm to infinity' % sf(fmin)),
    ('1.10 cm 至 2.20 cm', '1.10 cm to 2.20 cm')],
   r'看遠物（$u=\infty$）：$f=v=2.20$ cm（最長）。看近點（$u=25$ cm）：$\dfrac{1}{f}=\dfrac{1}{25}+\dfrac{1}{2.2}$，$f=%s$ cm（最短）。2.20–%s cm 是把 $\dfrac{1}{u}$ 減去；1.10 cm 是誤用 $f=\dfrac{v}{2}$。' % (sf(fmin), sf(fwrong)),
   r'Distant object ($u=\infty$): $f=v=2.20$ cm (longest). Object at the near point ($u=25$ cm): $\dfrac{1}{f}=\dfrac{1}{25}+\dfrac{1}{2.2}$, $f=%s$ cm (shortest). 2.20–%s cm subtracts $\dfrac{1}{u}$; 1.10 cm wrongly uses $f=\dfrac{v}{2}$.' % (sf(fmin), sf(fwrong)))

# 14
H14, u14, r14 = 180.0, 300.0, 2.0
h14 = H14 * r14 / u14
mc(T, 2, r'一名身高 1.8 m 的學生站在小明眼前 3.0 m。小明的晶狀體與視網膜相距 2.0 cm。這名學生在小明視網膜上的像高約是多少？',
   r'A student of height 1.8 m stands 3.0 m in front of Siu Ming. The distance between Siu Ming’s eye lens and retina is 2.0 cm. What is the approximate height of the image of the student on Siu Ming’s retina?',
   '%s cm' % sf(h14, 2), ['%s cm' % sf(h14 / 2, 2), '%s cm' % sf(h14 / 10, 2), '2.0 cm'],
   r'放大率 $m=\dfrac{v}{u}=\dfrac{2.0}{300}$，像高 $=180\times\dfrac{2.0}{300}=%s$ cm。%s cm 是單位換算錯（把 3.0 m 當 3000 cm）；%s cm 多除了 2；2.0 cm 是把像距當作像高。' % (sf(h14, 2), sf(h14 / 10, 2), sf(h14 / 2, 2)),
   r'Magnification $m=\dfrac{v}{u}=\dfrac{2.0}{300}$, image height $=180\times\dfrac{2.0}{300}=%s$ cm. %s cm comes from a unit error (3.0 m taken as 3000 cm); %s cm divides by 2 wrongly; 2.0 cm confuses image distance with image height.' % (sf(h14, 2), sf(h14 / 10, 2), sf(h14 / 2, 2)))

# 15
fg15, np15 = -50.0, 12.0
u15 = lu(-np15, fg15)
mc(T, 3, r'一名近視的人不戴眼鏡時，近點在眼前 12 cm。他配戴焦距為 50 cm 的凹透鏡眼鏡（眼鏡緊貼眼睛）。戴上眼鏡後，他的近點在眼前多遠？',
   r'Without spectacles, the near point of a short-sighted person is 12 cm in front of the eye. He wears concave spectacle lenses of focal length 50 cm (very close to the eye). Where is his near point when wearing the spectacles?',
   '%s cm' % sf(u15), ['%s cm' % sf(1 / (1 / 12.0 + 1 / 50.0)), '12.0 cm', '62.0 cm'],
   r'物體在新近點 $u$，鏡片在原近點成虛像 $v=-12$ cm：$\dfrac{1}{u}=\dfrac{1}{f}-\dfrac{1}{v}=\dfrac{1}{-50}+\dfrac{1}{12}$，$u=%s$ cm。戴上凹透鏡後近點稍為移遠。%s cm 是 $f$ 用了正號；12.0 cm 以為近點不變；62.0 cm 是把兩距離相加。' % (sf(u15), sf(1 / (1 / 12.0 + 1 / 50.0))),
   r'The object at the new near point $u$ must give a virtual image at the old near point, $v=-12$ cm: $\dfrac{1}{u}=\dfrac{1}{f}-\dfrac{1}{v}=\dfrac{1}{-50}+\dfrac{1}{12}$, $u=%s$ cm. The concave lens moves the near point slightly farther. %s cm uses $f$ as positive; 12.0 cm assumes no change; 62.0 cm just adds the distances.' % (sf(u15), sf(1 / (1 / 12.0 + 1 / 50.0))))

# 16
mc(T, 2, r'考慮以下有關老花眼的敘述：\\ (1) 年紀愈大，近點一般會移得愈遠。\\ (2) 成因是晶狀體變得不易變厚，令最短焦距變長。\\ (3) 可以用凹透鏡糾正。\\ 以上哪些敘述正確？',
   r'Consider the following statements about presbyopia:\\ (1) The near point generally moves farther away with age.\\ (2) It is caused by the eye lens becoming less able to thicken, so that its shortest focal length becomes longer.\\ (3) It can be corrected by a concave lens.\\ Which of the statements are correct?',
   '12', ['13', '23', '123'],
   r'(1)(2) 正確：年長後晶狀體彈性減弱，不能變得夠厚，最短焦距變長，近點移遠。(3) 錯誤：老花與遠視一樣看不清近物，要用凸透鏡（老花眼鏡）。',
   r'(1)(2) Correct: with age the eye lens loses elasticity and cannot become thick enough, so its shortest focal length increases and the near point recedes. (3) Wrong: like long sight, near objects are blurred and a convex lens (reading glasses) is needed.',
   stmt=True)

# 17
mc(T, 2, r'一名近視的人配戴合適的凹透鏡眼鏡看遠處的大廈。眼鏡所成的大廈的像有甚麼性質？在哪裏？',
   r'A short-sighted person wears suitable concave spectacles to look at a distant building. What is the nature and position of the image of the building formed by the spectacle lens?',
   ('正立、縮小的虛像，在他的遠點', 'erect, diminished virtual image at his far point'),
   [('倒立、縮小的實像，在他的遠點', 'inverted, diminished real image at his far point'),
    ('正立、縮小的虛像，在他的近點', 'erect, diminished virtual image at his near point'),
    ('倒立、縮小的實像，在視網膜上', 'inverted, diminished real image on the retina')],
   r'凹透鏡只能成正立、縮小的虛像。合適的鏡片令遠物的虛像落在遠點，眼睛再看這個像。視網膜上的倒立實像是晶狀體所成的，不是眼鏡所成的。',
   r'A concave lens can only form an erect, diminished virtual image. Suitable spectacles put this virtual image at the far point, and the eye then views the image. The inverted real image on the retina is formed by the eye lens, not by the spectacles.')

# 18
mc(T, 2, r'某人同時有近視及老花，配戴雙焦點眼鏡：鏡片上半部用來看遠處，下半部用來看書。以下哪一項正確描述鏡片的上半部和下半部？',
   r'A person who is both short-sighted and presbyopic wears bifocal spectacles: the upper part of each lens is for distant vision and the lower part is for reading. Which of the following correctly describes the upper and lower parts?',
   ('上半部：凹透鏡；下半部：凸透鏡', 'upper part: concave; lower part: convex'),
   [('上半部：凸透鏡；下半部：凹透鏡', 'upper part: convex; lower part: concave'),
    ('上半部：凹透鏡；下半部：凹透鏡（焦距較短）', 'upper part: concave; lower part: concave of shorter focal length'),
    ('上半部：凸透鏡；下半部：凸透鏡（焦距較短）', 'upper part: convex; lower part: convex of shorter focal length')],
   r'看遠處時要糾正近視（遠點太近），用凹透鏡；看書時近點太遠，要用凸透鏡把近物的虛像移到近點以外。焦距較短的凹透鏡只會令近物更看不清。',
   r'For distant vision the short sight (far point too near) is corrected by a concave lens; for reading the near point is too far, so a convex lens is needed to put the virtual image of the page beyond the near point. A stronger concave lens would make reading even harder.')

# 19（圖：近視）
mc(T, 2, r'圖中顯示由遠處物體射入某人眼睛的光線。這個人有哪種視覺缺陷？應用哪一種透鏡糾正？',
   r'The figure shows rays from a distant object entering a person’s eye. What defect of vision does the person have, and which type of lens can correct it?',
   ('近視；凹透鏡', 'short sight; concave lens'),
   [('近視；凸透鏡', 'short sight; convex lens'), ('遠視；凹透鏡', 'long sight; concave lens'), ('遠視；凸透鏡', 'long sight; convex lens')],
   r'遠物的平行光在視網膜前方會聚，是近視。凹透鏡先令光線發散，會聚點後移到視網膜上。',
   r'Parallel rays from a distant object converge in front of the retina, which is short sight. A concave lens diverges the rays first so the image moves back onto the retina.',
   **figs(eyefig, focus=0.45))

# 20（圖：遠視）
mc(T, 2, r'圖中顯示由眼前 25 cm 的點 P 發出、射入某人眼睛的光線。虛線顯示光線延長後的會聚點。這個人有哪種視覺缺陷？要令 P 的像落在視網膜上，應在眼前加上哪一種透鏡？',
   r'The figure shows rays from point P, 25 cm in front of a person’s eye, entering the eye. The dashed lines show where the rays would meet. What defect of vision does the person have, and which lens should be placed in front of the eye so that the image of P falls on the retina?',
   ('遠視；凸透鏡', 'long sight; convex lens'),
   [('遠視；凹透鏡', 'long sight; concave lens'), ('近視；凸透鏡', 'short sight; convex lens'), ('近視；凹透鏡', 'short sight; concave lens')],
   r'近物的光線在視網膜後方才會聚，眼睛的會聚能力不足，是遠視。凸透鏡增加會聚，令像前移到視網膜上。',
   r'Rays from the near object would meet behind the retina; the eye is not converging enough, which is long sight. A convex lens adds convergence and brings the image forward onto the retina.',
   fig_zh=eyefig('zh', focus=2.1, src=-4.4).replace(END, r'\node[above,inner sep=3pt] at (-4.4,0) {P};' + END),
   fig_en=eyefig('en', focus=2.1, src=-4.4).replace(END, r'\node[above,inner sep=3pt] at (-4.4,0) {P};' + END))

# 21
mc(T, 1, r'一名學生看書時覺得字很清楚，但看黑板上的字卻很模糊。他有哪種視覺缺陷？',
   r'A student can read a book clearly, but the writing on the blackboard looks blurred. Which defect of vision does he have?',
   ('近視', 'short sight'), [('遠視', 'long sight'), ('老花', 'presbyopia'), ('沒有缺陷，因為黑板太遠', 'no defect, because the blackboard is too far')],
   r'看得清近物但看不清遠物，表示遠點太近，是近視。遠視和老花都是看不清近物。正常眼睛的遠點在無窮遠，看得清黑板。',
   r'Near objects are clear but distant ones are blurred, so the far point is too near: short sight. Long sight and presbyopia make near objects blurred. A normal eye has its far point at infinity and can read the blackboard.')

# 22
fg22 = -1 / 1.75 * 100
mc(T, 2, r'在香港，眼鏡的「度數」等於焦強（以 D 計）乘以 100。小明有 175 度近視。他的鏡片的焦距是多少？',
   r'In Hong Kong, the “degree” of a spectacle lens equals its power (in D) multiplied by 100. Siu Ming has short sight of 175 degrees. What is the focal length of his spectacle lens?',
   '$%s$ cm' % sf(fg22), ['$+%s$ cm' % sf(-fg22), '$%s$ cm' % sf(-175.0), '$%s$ cm' % sf(fg22 / 10)],
   r'焦強 $=-1.75$ D，$f=\dfrac{1}{-1.75}$ m $=-0.571$ m $=%s$ cm（凹透鏡）。$+%s$ cm 漏了近視用凹透鏡的負號；$-175$ cm 把度數當作焦距；$%s$ cm 是 m 與 cm 換算錯。' % (sf(fg22), sf(-fg22), sf(fg22 / 10)),
   r'Power $=-1.75$ D, $f=\dfrac{1}{-1.75}$ m $=-0.571$ m $=%s$ cm (concave). $+%s$ cm misses the negative sign of a concave lens; $-175$ cm takes the degree as the focal length; $%s$ cm has a m/cm conversion error.' % (sf(fg22), sf(-fg22), sf(fg22 / 10)))

# 23
f23, N23 = 50.0, 100.0
u23 = lu(-N23, f23)
mc(T, 3, r'一名遠視的人不戴眼鏡時，近點在眼前 100 cm。他配戴焦距為 50 cm 的凸透鏡眼鏡（緊貼眼睛）。戴上眼鏡後，他的近點在眼前多遠？',
   r'Without spectacles, the near point of a long-sighted person is 100 cm in front of the eye. He wears convex spectacle lenses of focal length 50 cm (very close to the eye). Where is his near point when wearing the spectacles?',
   '%s cm' % sf(u23), ['100 cm', '50.0 cm', '25.0 cm'],
   r'物體在新近點 $u$，鏡片在原近點成虛像 $v=-100$ cm：$\dfrac{1}{u}=\dfrac{1}{50}+\dfrac{1}{100}$，$u=%s$ cm。100 cm 是把 $v$ 當作 $+100$ cm；50.0 cm 以為近點在焦點；25.0 cm 是以為眼鏡必定糾正至 25 cm。' % sf(u23),
   r'Object at the new near point $u$, virtual image at the old near point, $v=-100$ cm: $\dfrac{1}{u}=\dfrac{1}{50}+\dfrac{1}{100}$, $u=%s$ cm. 100 cm takes $v=+100$ cm; 50.0 cm assumes the near point is at the focus; 25.0 cm assumes every pair of glasses corrects to exactly 25 cm.' % sf(u23))

# 24
mc(T, 3, r'一名老花的人的遠點在無窮遠處。他戴上焦距為 40 cm 的老花眼鏡（凸透鏡，緊貼眼睛）後，看遠處的景物變得模糊。戴着這副眼鏡時，他能看清楚的最遠距離約是多少？',
   r'A presbyopic person has his far point at infinity. When he wears reading glasses (convex lenses of focal length 40 cm, very close to the eye), distant objects become blurred. With these glasses on, what is the farthest distance at which he can see clearly?',
   '40 cm', ['80 cm', '25 cm', ('無窮遠', 'infinity')],
   r'眼睛放鬆時只能看清楚由無窮遠來的平行光（遠點在 $\infty$）。透過凸透鏡，只有放在焦點的物體，其光線經鏡片後才變成平行光（像在 $\infty$）。所以最遠只能看清楚 40 cm 處的物體。80 cm 是 $2f$；25 cm 是正常近點。',
   r'The relaxed eye only focuses parallel light (far point at infinity). Through the convex lens, only an object at the focal point gives parallel light after the lens (image at infinity). So the farthest object seen clearly is 40 cm away. 80 cm is $2f$; 25 cm is the normal near point.')

# 25
mc(T, 2, r'考慮以下有關一名不戴眼鏡的近視的人的敘述：\\ (1) 他放鬆眼睛時，可以看清楚在他遠點的物體。\\ (2) 他的近點通常比 25 cm 近。\\ (3) 遠處物體的像在視網膜後方形成。\\ 以上哪些敘述正確？',
   r'Consider the following statements about a short-sighted person without spectacles:\\ (1) With the eye relaxed, he can see an object at his far point clearly.\\ (2) His near point is usually nearer than 25 cm.\\ (3) The image of a distant object is formed behind the retina.\\ Which of the statements are correct?',
   '12', ['1', '13', '23'],
   r'(1) 正確：遠點是眼睛放鬆（晶狀體最薄）時看得清楚的最遠位置。(2) 正確：近視的眼睛會聚能力較強，近點一般比正常的近。(3) 錯誤：近視的人遠物的像在視網膜前方。',
   r'(1) Correct: the far point is the farthest point seen clearly with the eye relaxed (thinnest lens). (2) Correct: a short-sighted eye converges strongly, so its near point is usually nearer than normal. (3) Wrong: for short sight the image of a distant object is in front of the retina.',
   stmt=True)

# 26
mc(T, 2, r'一名學生望着一隻由 5 m 外慢慢走近至 30 cm 的小貓，並一直看得清楚。在這過程中，晶狀體的焦距及像距（晶狀體至像的距離）如何改變？',
   r'A student watches a kitten walking slowly towards him from 5 m away to 30 cm away, and sees it clearly all the time. How do the focal length of the eye lens and the image distance (eye lens to image) change?',
   ('焦距減小；像距不變', 'focal length decreases; image distance unchanged'),
   [('焦距不變；像距增大', 'focal length unchanged; image distance increases'),
    ('焦距增大；像距不變', 'focal length increases; image distance unchanged'),
    ('焦距減小；像距減小', 'focal length decreases; image distance decreases')],
   r'像必須落在視網膜上，像距固定。物距減小時，$\dfrac{1}{f}=\dfrac{1}{u}+\dfrac{1}{v}$ 增大，所以焦距減小。照相機是改變像距（移動鏡頭），眼睛則是改變焦距。',
   r'The image must stay on the retina, so the image distance is fixed. As $u$ decreases, $\dfrac{1}{f}=\dfrac{1}{u}+\dfrac{1}{v}$ increases, so $f$ decreases. A camera changes the image distance (moves the lens); the eye changes its focal length.')

# 27
mc(T, 2, r'考慮以下有關眼睛和照相機的敘述：\\ (1) 兩者都在屏（視網膜／感光元件）上形成倒立的實像。\\ (2) 照相機改變鏡頭與感光元件的距離來對焦，眼睛則改變晶狀體的焦距來對焦。\\ (3) 拍攝或觀看遠處的景物時，兩者所成的像都是縮小的。\\ 以上哪些敘述正確？',
   r'Consider the following statements about the eye and a camera:\\ (1) Both form an inverted real image on a screen (retina / image sensor).\\ (2) A camera focuses by changing the lens–sensor distance, while the eye focuses by changing the focal length of the eye lens.\\ (3) For distant objects, both form diminished images.\\ Which of the statements are correct?',
   '123', ['12', '13', '23'],
   r'三句都正確。兩者都是凸透鏡把遠物在焦點附近成倒立、縮小的實像；分別在於對焦方法：照相機移動鏡頭（改變 $v$），眼睛改變晶狀體厚度（改變 $f$）。',
   r'All three are correct. Both use a convex lens to form an inverted, diminished real image of a distant object near the focal plane. The difference is in focusing: a camera moves its lens (changes $v$); the eye changes the lens thickness (changes $f$).',
   stmt=True)

# 28
r28, fa, fb = 2.0, 1.90, 2.00
N28 = lu(r28, fa)
mc(T, 3, r'某人的晶狀體與視網膜相距 2.00 cm，晶狀體的焦距可以在 1.90 cm 至 2.00 cm 之間改變。他的近點在哪裏？他應配戴哪一種眼鏡看書？',
   r'The distance between a person’s eye lens and retina is 2.00 cm. The focal length of his eye lens can vary between 1.90 cm and 2.00 cm. Where is his near point, and which type of spectacles should he wear for reading?',
   ('眼前 %s cm；凸透鏡' % sf(N28), '%s cm in front of the eye; convex lens' % sf(N28)),
   [('眼前 %s cm；凹透鏡' % sf(N28), '%s cm in front of the eye; concave lens' % sf(N28)),
    ('眼前 %s cm；凸透鏡' % sf(lf(fa, r28)), '%s cm in front of the eye; convex lens' % sf(lf(fa, r28))),
    ('眼前 25 cm；不用眼鏡', '25 cm in front of the eye; no spectacles needed')],
   r'看近點時焦距最短，$f=1.90$ cm，$v=2.00$ cm：$\dfrac{1}{u}=\dfrac{1}{1.90}-\dfrac{1}{2.00}$，$u=%s$ cm，比 25 cm 遠，看書要用凸透鏡。%s cm 是把兩項相加。最長焦距等於 2.00 cm，表示遠點在無窮遠。' % (sf(N28), sf(lf(fa, r28))),
   r'At the near point the focal length is shortest, $f=1.90$ cm, $v=2.00$ cm: $\dfrac{1}{u}=\dfrac{1}{1.90}-\dfrac{1}{2.00}$, $u=%s$ cm, farther than 25 cm, so a convex lens is needed for reading. %s cm adds the two terms. The longest focal length equals 2.00 cm, so the far point is at infinity.' % (sf(N28), sf(lf(fa, r28))))

# 29
r29, f29 = 2.40, 2.35
FP29 = lu(r29, f29)
mc(T, 3, r'某人的晶狀體與視網膜相距 2.40 cm。他的眼睛完全放鬆時，晶狀體的焦距是 2.35 cm。要看清楚遠處的景物，他應配戴的眼鏡（緊貼眼睛）的焦距是多少？',
   r'The distance between a person’s eye lens and retina is 2.40 cm. When his eye is fully relaxed, the focal length of the eye lens is 2.35 cm. What should be the focal length of his spectacle lens (very close to the eye) so that he can see distant objects clearly?',
   '$%s$ cm' % sf(-FP29), ['$+%s$ cm' % sf(FP29), '$-2.35$ cm', '$%s$ cm' % sf(-lf(f29, r29))],
   r'先求遠點：$\dfrac{1}{u}=\dfrac{1}{2.35}-\dfrac{1}{2.40}$，$u=%s$ cm。凹透鏡要把遠物成虛像於遠點，$f=%s$ cm。$+%s$ cm 符號錯（近視要用凹透鏡）；$-2.35$ cm 是把晶狀體焦距當作答案；$%s$ cm 是計遠點時把兩項相加。' % (sf(FP29), sf(-FP29), sf(FP29), sf(-lf(f29, r29))),
   r'Far point: $\dfrac{1}{u}=\dfrac{1}{2.35}-\dfrac{1}{2.40}$, $u=%s$ cm. The concave lens must image a distant object at the far point, so $f=%s$ cm. $+%s$ cm has the wrong sign (short sight needs a concave lens); $-2.35$ cm uses the eye lens focal length; $%s$ cm adds the two terms when finding the far point.' % (sf(FP29), sf(-FP29), sf(FP29), sf(-lf(f29, r29))))

# 30
mc(T, 1, r'以下哪一項是眼睛「近點」的正確定義？',
   r'Which of the following is the correct definition of the “near point” of an eye?',
   ('眼睛能看清楚的最近位置', 'the nearest position at which the eye can see an object clearly'),
   [('晶狀體的焦點', 'the focal point of the eye lens'), ('眼睛放鬆時能看清楚的位置', 'the position seen clearly with the eye relaxed'),
    ('眼前 25 cm 的位置', 'the position 25 cm in front of the eye')],
   r'近點是晶狀體最厚（最強）時能看清楚的最近位置。眼睛放鬆時看清楚的是遠點。25 cm 只是正常眼睛近點的典型值，不同人的近點不同。',
   r'The near point is the nearest position seen clearly, with the eye lens at its thickest (strongest). The point seen with the eye relaxed is the far point. 25 cm is only the typical value for a normal eye; it differs from person to person.')

# 31
mc(T, 2, r'一名遠視的人戴上合適的凸透鏡眼鏡，看眼前 25 cm 的報紙。眼鏡所成的報紙的像有甚麼性質？在哪裏？',
   r'A long-sighted person wears suitable convex spectacles to read a newspaper 25 cm in front of the eye. What is the nature and position of the image of the newspaper formed by the spectacles?',
   ('正立、放大的虛像，在他的近點', 'erect, magnified virtual image at his near point'),
   [('倒立、放大的實像，在他的近點', 'inverted, magnified real image at his near point'),
    ('正立、縮小的虛像，在他的近點', 'erect, diminished virtual image at his near point'),
    ('倒立、縮小的實像，在視網膜上', 'inverted, diminished real image on the retina')],
   r'報紙在凸透鏡的焦距以內（$u<f$），鏡片成正立、放大的虛像，像比報紙遠，剛好落在近點，眼睛便看得清楚。視網膜上的實像由晶狀體形成。',
   r'The newspaper is within the focal length of the convex lens ($u<f$), so the lens forms an erect, magnified virtual image farther away, at the near point, which the eye can then see clearly. The real image on the retina is formed by the eye lens.')

# 32
mc(T, 1, r'眼睛怎樣令不同距離的物體都在視網膜上形成清晰的像？',
   r'How does the eye form sharp images on the retina for objects at different distances?',
   ('改變晶狀體的厚度，從而改變焦距', 'by changing the thickness, and hence the focal length, of the eye lens'),
   [('把晶狀體前後移動', 'by moving the eye lens forwards and backwards'),
    ('改變眼球的長度', 'by changing the length of the eyeball'),
    ('改變瞳孔的大小', 'by changing the size of the pupil')],
   r'這叫「調節」：晶狀體變厚或變薄來改變焦距，晶狀體至視網膜的距離不變。瞳孔大小只控制進入眼睛的光量。',
   r'This is accommodation: the eye lens becomes thicker or thinner to change its focal length, while the lens–retina distance stays the same. The pupil only controls the amount of light entering.')

# 33（圖：凹透鏡糾正）
mc(T, 1, r'圖中顯示某人戴上眼鏡後，由遠處物體射入眼睛的光線剛好會聚於視網膜上。他有哪種視覺缺陷？',
   r'The figure shows that, with spectacles, rays from a distant object entering a person’s eye converge exactly on the retina. What defect of vision does he have?',
   ('近視', 'short sight'), [('遠視', 'long sight'), ('老花', 'presbyopia'), ('沒有缺陷', 'no defect')],
   r'鏡片令平行光發散（中間薄、邊緣厚的凹透鏡，符號的箭咀向內），所以他的眼睛本身會聚能力太強，是近視。',
   r'The spectacle lens makes the parallel rays diverge (a concave lens, symbol with inward arrowheads), so his eye on its own converges too strongly: short sight.',
   **figs(eyefig, focus=1.3, glasses='concave'))


# =====================================================================
# 眼睛與視覺缺陷：SQ（20）
# =====================================================================

# SQ1 近視光線圖
sq(T, 1, r'圖中顯示由遠處物體射入一名學生眼睛的光線。',
   r'The figure shows rays from a distant object entering the eye of a student.',
   [P(1, 1, r'這名學生有哪種視覺缺陷？', r'What defect of vision does the student have?',
      r'近視。', r'Short sight.', '1A'),
    P(2, 3, r'解釋為何他看遠處的物體時看到模糊的像。', r'Explain why he sees a blurred image of the distant object.',
      r'光線在視網膜前方會聚成像 \quad 1\\ 到達視網膜時光線已再分開，在視網膜上形成一個模糊的光斑而不是一點 \quad 1',
      r'The rays meet (form the image) in front of the retina \quad 1\\ They have spread out again when they reach the retina, giving a blurred patch instead of a point \quad 1', '1+1'),
    P(1, 1, r'他應配戴哪一種透鏡糾正這個缺陷？', r'Which type of lens should he wear to correct the defect?',
      r'凹透鏡。', r'Concave lens.', '1A')],
   **figs(eyefig, focus=0.4, mark='X'))

# SQ2 近視配鏡
FP2 = 125.0
sq(T, 1, r'一名近視的人的遠點在眼前 1.25 m。假設眼鏡緊貼眼睛。',
   r'The far point of a short-sighted person is 1.25 m in front of the eye. Assume the spectacles are very close to the eye.',
   [P(2, 2, r'求他所需鏡片的焦距。', r'Find the focal length of the spectacle lens needed.',
      r'$u=\infty$，$v=-125$ cm \quad 1M\\ $f=-125$ cm（凹透鏡，焦距 1.25 m） \quad 1A',
      r'$u=\infty$, $v=-125$ cm \quad 1M\\ $f=-125$ cm (concave lens of focal length 1.25 m) \quad 1A', '1M+1A'),
    P(1, 1, r'求鏡片的焦強（以 D 表示）。', r'Find the power of the lens in D.',
      r'焦強 $=\dfrac{1}{-1.25}=-0.80$ D \quad 1A', r'Power $=\dfrac{1}{-1.25}=-0.80$ D \quad 1A', '1A'),
    P(2, 2, r'鏡片所成遠處一棵樹的像在哪裏？寫出像的性質。',
      r'Where is the image of a distant tree formed by the lens? State the nature of the image.',
      r'在眼前 1.25 m（他的遠點） \quad 1\\ 正立、縮小的虛像 \quad 1',
      r'1.25 m in front of the eye (at his far point) \quad 1\\ Erect, diminished and virtual \quad 1', '1+1')])

# SQ3 遠視，看得清楚範圍圖
NP3 = 60.0
f3 = 1 / (1 / 25.0 - 1 / NP3)
sq(T, 2, r'圖中顯示一名遠視的人不戴眼鏡時看得清楚的範圍（不按比例）。他的近點在眼前 60 cm。他想戴眼鏡把近點糾正至眼前 25 cm。假設眼鏡緊貼眼睛。',
   r'The figure shows the range of clear vision of a long-sighted person without spectacles (not to scale). His near point is 60 cm in front of the eye. He wants spectacles that correct his near point to 25 cm. Assume the spectacles are very close to the eye.',
   [P(3, 3, r'求所需鏡片的焦距。', r'Find the focal length of the lens needed.',
      r'$u=25$ cm，$v=-60$ cm \quad 1M\\ $\dfrac{1}{f}=\dfrac{1}{25}+\dfrac{1}{-60}$ \quad 1M\\ $f=+%s$ cm（凸透鏡） \quad 1A' % sf(f3),
      r'$u=25$ cm, $v=-60$ cm \quad 1M\\ $\dfrac{1}{f}=\dfrac{1}{25}+\dfrac{1}{-60}$ \quad 1M\\ $f=+%s$ cm (convex) \quad 1A' % sf(f3), '2M+1A'),
    P(2, 3, r'解釋這塊鏡片怎樣令他看清楚眼前 25 cm 的書本。', r'Explain how the lens enables him to see a book 25 cm in front of the eye clearly.',
      r'書本在鏡片的焦距以內，鏡片形成正立、放大的虛像 \quad 1\\ 虛像在眼前 60 cm（他的近點），在他看得清楚的範圍內 \quad 1',
      r'The book is within the focal length; the lens forms an erect, magnified virtual image \quad 1\\ The image is 60 cm in front of the eye (his near point), within his range of clear vision \quad 1', '1+1')],
   **{'fig_zh': rangefig('zh', [(1.3, None, r'25 cm'), (4.2, LAB['zh']['near'], r'60 cm')], shade=(4.2, 'inf')),
       'fig_en': rangefig('en', [(1.3, None, r'25 cm'), (4.2, LAB['en']['near'], r'60 cm')], shade=(4.2, 'inf'))})

# SQ4 近視：近點及遠點都要考慮
N4, F4 = 18.0, 90.0
f4 = -F4
u4 = lu(-N4, f4)
sq(T, 3, r'一名近視的人不戴眼鏡時，近點在眼前 18 cm，遠點在眼前 90 cm（見圖，不按比例）。他配戴眼鏡（緊貼眼睛），令他能看清楚遠處的景物。',
   r'Without spectacles, the near point of a short-sighted person is 18 cm and his far point is 90 cm in front of the eye (see the figure, not to scale). He wears spectacles (very close to the eye) so that he can see distant objects clearly.',
   [P(2, 2, r'求鏡片的焦距。', r'Find the focal length of the lens.',
      r'$u=\infty$，$v=-90$ cm \quad 1M\\ $f=-90$ cm \quad 1A', r'$u=\infty$, $v=-90$ cm \quad 1M\\ $f=-90$ cm \quad 1A', '1M+1A'),
    P(3, 3, r'戴上眼鏡後，他的近點在眼前多遠？', r'With the spectacles on, how far in front of the eye is his near point?',
      r'物體經鏡片在原近點成虛像，$v=-18$ cm \quad 1M\\ $\dfrac{1}{u}=\dfrac{1}{-90}-\dfrac{1}{-18}$ \quad 1M\\ $u=%s$ cm \quad 1A' % sf(u4),
      r'The lens forms a virtual image at the old near point, $v=-18$ cm \quad 1M\\ $\dfrac{1}{u}=\dfrac{1}{-90}-\dfrac{1}{-18}$ \quad 1M\\ $u=%s$ cm \quad 1A' % sf(u4), '2M+1A'),
    P(1, 1, r'戴上眼鏡後，他看得清楚的範圍是怎樣的？', r'With the spectacles on, what is his range of clear vision?',
      r'由眼前 %s cm 至無窮遠 \quad 1A' % sf(u4), r'From %s cm in front of the eye to infinity \quad 1A' % sf(u4), '1A')],
   fig_zh=rangefig('zh', [(1.8, LAB['zh']['near'], '18 cm'), (5.0, LAB['zh']['far'], '90 cm')], shade=(1.8, 5.0)),
   fig_en=rangefig('en', [(1.8, LAB['en']['near'], '18 cm'), (5.0, LAB['en']['far'], '90 cm')], shade=(1.8, 5.0)))

# SQ5 眼睛模型
r5 = 2.2
f5n = lf(25.0, r5)
sq(T, 2, r'圖中顯示一隻正常的眼睛看着遠處物體的情況。晶狀體與視網膜相距 2.2 cm。這隻眼睛的近點在眼前 25 cm。',
   r'The figure shows a normal eye looking at a distant object. The distance between the eye lens and the retina is 2.2 cm. The near point of this eye is 25 cm in front of it.',
   [P(1, 1, r'眼睛看着遠處物體時，晶狀體的焦距是多少？', r'What is the focal length of the eye lens when the eye looks at a distant object?',
      r'$f=2.2$ cm（像在焦點，即視網膜上） \quad 1A', r'$f=2.2$ cm (the image is at the focal point, on the retina) \quad 1A', '1A'),
    P(2, 2, r'求眼睛看着近點的物體時，晶狀體的焦距。', r'Find the focal length of the eye lens when the eye looks at an object at the near point.',
      r'$\dfrac{1}{f}=\dfrac{1}{25}+\dfrac{1}{2.2}$ \quad 1M\\ $f=%s$ cm \quad 1A' % sf(f5n),
      r'$\dfrac{1}{f}=\dfrac{1}{25}+\dfrac{1}{2.2}$ \quad 1M\\ $f=%s$ cm \quad 1A' % sf(f5n), '1M+1A'),
    P(2, 2, r'由此說明眼睛看近物時，晶狀體的形狀怎樣改變，以及為何要這樣改變。',
      r'Hence describe how the shape of the eye lens changes when the eye looks at a near object, and why.',
      r'晶狀體變厚 \quad 1\\ 像距（晶狀體至視網膜）固定，物距減小時焦距須變短，像才落在視網膜上 \quad 1',
      r'The eye lens becomes thicker \quad 1\\ The image distance (lens to retina) is fixed; when $u$ decreases, $f$ must decrease so that the image stays on the retina \quad 1', '1+1')],
   **figs(eyefig, focus=1.3))

# SQ6 老花：戴眼鏡後最近閱讀距離
fg6, N6 = 40.0, 120.0
u6 = lu(-N6, fg6)
sq(T, 2, r'一名老花的人的近點在眼前 1.20 m，遠點在無窮遠處。他配戴焦強為 $+2.5$ D 的老花眼鏡（緊貼眼睛）看書。',
   r'A presbyopic person has his near point 1.20 m in front of the eye and his far point at infinity. He reads with reading glasses of power $+2.5$ D (very close to the eye).',
   [P(1, 1, r'求鏡片的焦距。', r'Find the focal length of the lens.',
      r'$f=\dfrac{1}{2.5}=0.40$ m $=+40$ cm \quad 1A', r'$f=\dfrac{1}{2.5}=0.40$ m $=+40$ cm \quad 1A', '1A'),
    P(2, 3, r'戴上眼鏡後，書本最近可以放在眼前多遠仍看得清楚？', r'With the glasses on, what is the nearest distance from the eye at which a book can be read clearly?',
      r'$v=-120$ cm：$\dfrac{1}{u}=\dfrac{1}{40}-\dfrac{1}{-120}$ \quad 1M\\ $u=%s$ cm \quad 1A' % sf(u6),
      r'$v=-120$ cm: $\dfrac{1}{u}=\dfrac{1}{40}-\dfrac{1}{-120}$ \quad 1M\\ $u=%s$ cm \quad 1A' % sf(u6), '1M+1A'),
    P(2, 3, r'解釋為何他看遠處的景物時要除下眼鏡。', r'Explain why he has to take off the glasses when looking at distant objects.',
      r'遠處物體的光線經凸透鏡後會聚（不再是平行光），在鏡片後約 40 cm 處成實像／眼睛要看的光線好像來自眼後 \quad 1\\ 眼睛放鬆時只能把平行光聚焦在視網膜上，戴眼鏡時最遠只能看清 40 cm 處的物體，遠物模糊 \quad 1',
      r'Light from a distant object is made convergent by the convex lens (no longer parallel); it would meet about 40 cm behind the lens \quad 1\\ The relaxed eye can only focus parallel light; with the glasses he can see clearly only up to 40 cm, so distant objects are blurred \quad 1', '1+1')])

# SQ7 三人數據表
rows7 = [(r'學生', ['A', 'B', 'C']),
         (r'近點 / cm', ['25', '12', '80']),
         (r'遠點', [r'$\infty$', '2.0 m', r'$\infty$'])]
rows7e = [(r'Student', ['A', 'B', 'C']), (r'Near point / cm', ['25', '12', '80']), (r'Far point', [r'$\infty$', '2.0 m', r'$\infty$'])]
fC = 1 / (1 / 25.0 - 1 / 80.0)
sq(T, 2, r'下表列出三名學生 A、B、C 不戴眼鏡時的近點及遠點（由眼睛量起）。假設眼鏡緊貼眼睛。',
   r'The table shows the near points and far points (measured from the eye) of three students A, B and C without spectacles. Assume spectacles are very close to the eye.',
   [P(1, 1, r'哪名學生的視力正常？', r'Which student has normal vision?', r'A \quad 1A', r'A \quad 1A', '1A'),
    P(2, 2, r'哪名學生需要配戴凹透鏡？求所需鏡片的焦距。', r'Which student needs concave lenses? Find the focal length needed.',
      r'B（遠點只有 2.0 m） \quad 1\\ $f=-2.0$ m $=-200$ cm \quad 1A', r'B (far point only 2.0 m) \quad 1\\ $f=-2.0$ m $=-200$ cm \quad 1A', '1+1A'),
    P(3, 3, r'哪名學生需要配戴凸透鏡看書？求令他的近點糾正至 25 cm 所需鏡片的焦距。',
      r'Which student needs convex lenses for reading? Find the focal length needed to correct his near point to 25 cm.',
      r'C \quad 1\\ $\dfrac{1}{f}=\dfrac{1}{25}+\dfrac{1}{-80}$ \quad 1M\\ $f=+%s$ cm \quad 1A' % sf(fC),
      r'C \quad 1\\ $\dfrac{1}{f}=\dfrac{1}{25}+\dfrac{1}{-80}$ \quad 1M\\ $f=+%s$ cm \quad 1A' % sf(fC), '1+1M+1A')],
   fig_zh=table(rows7, hw=2.4), fig_en=table(rows7e, hw=3.2))


# SQ8 眼睛模型實驗（凸透鏡＋屏）
def model8(L):
    t = LAB[L]
    s = PIC
    for y in (0.5, -0.5):
        s += ray(-2.5, y, 0, y)
        s += r'\draw[thick] (0,%.2f) -- (4.2,%.2f);' % (y, -y * (4.2 - 3.5) / 3.5)
    s += r'\draw[dashed,gray] (-2.5,0) -- (5.2,0);'
    s += convex(0, 1.0, 'L')
    s += r'\draw[line width=2.4pt] (4.2,-1.0) -- (4.2,1.1); \node[above,inner sep=2pt] at (4.2,1.1) {%s};' % t['screen']
    s += r'\fill (3.5,0) circle (1.5pt); \node[above,inner sep=4pt] at (3.5,0) {X};'
    s += r'\draw[gray] (0,-1.1) -- (0,-1.55) (4.2,-1.1) -- (4.2,-1.55);'
    s += dimh(0, 4.2, -1.45, '12 cm')
    return s + END


ux8 = lu(12.0, 10.0)
sq(T, 3, r'一名學生用一塊焦距為 10 cm 的凸透鏡 L 和一塊屏製作一個眼睛模型，屏與 L 相距 12 cm（見圖，不按比例）。由遠處物體射來的平行光經 L 後會聚於 X 點。',
   r'A student makes a model eye using a convex lens L of focal length 10 cm and a screen 12 cm behind L (see the figure, not to scale). Parallel light from a distant object converges at point X after passing through L.',
   [P(2, 2, r'X 與 L 相距多遠？這個模型代表哪一種視覺缺陷？', r'How far is X from L? Which defect of vision does the model represent?',
      r'10 cm（焦點） \quad 1\\ 近視（像在屏／視網膜前方） \quad 1', r'10 cm (the focal point) \quad 1\\ Short sight (image in front of the screen/retina) \quad 1', '1+1'),
    P(2, 3, r'在不移動 L 和屏的情況下，若把一個物體放在 L 前某處，它的像會清楚地落在屏上。求這個物距。這個距離代表模型眼睛的甚麼？',
      r'Without moving L or the screen, an object placed at a certain distance in front of L gives a sharp image on the screen. Find this object distance. What does this distance represent for the model eye?',
      r'$\dfrac{1}{u}=\dfrac{1}{10}-\dfrac{1}{12}$，$u=%s$ cm \quad 1A\\ 代表遠點 \quad 1' % sf(ux8),
      r'$\dfrac{1}{u}=\dfrac{1}{10}-\dfrac{1}{12}$, $u=%s$ cm \quad 1A\\ It represents the far point \quad 1' % sf(ux8), '1A+1'),
    P(2, 3, r'把一塊凹透鏡緊貼放在 L 前面，遠處物體的像便清楚地落在屏上。求凹透鏡的焦距，並解釋。',
      r'A concave lens is placed right in front of L, and the image of a distant object is then sharp on the screen. Find the focal length of the concave lens and explain.',
      r'凹透鏡要把遠物成虛像於 L 前 %s cm（模型的遠點），L 再把這個像成在屏上 \quad 1\\ $f=-%s$ cm \quad 1A' % (sf(ux8), sf(ux8)),
      r'The concave lens must form a virtual image of the distant object %s cm in front of L (the far point), which L then images on the screen \quad 1\\ $f=-%s$ cm \quad 1A' % (sf(ux8), sf(ux8)), '1+1A')],
   **figs(model8))


# SQ9 凹透鏡成像於遠點
F9 = 80.0
v9 = lv(800.0, -F9)
sq(T, 2, r'一名近視的人的遠點在眼前 80 cm，近點在眼前 15 cm。他配戴合適的凹透鏡眼鏡（緊貼眼睛）看遠處的景物。',
   r'A short-sighted person has his far point 80 cm and his near point 15 cm in front of the eye. He wears suitable concave spectacles (very close to the eye) for distant vision.',
   [P(1, 1, r'寫出鏡片的焦距。', r'Write down the focal length of the lens.', r'$f=-80$ cm \quad 1A', r'$f=-80$ cm \quad 1A', '1A'),
    P(2, 2, r'他戴着眼鏡看眼前 8.0 m 的一部汽車。求鏡片所成汽車的像與眼睛的距離。',
      r'With the spectacles on, he looks at a car 8.0 m in front of him. Find the distance between the eye and the image of the car formed by the lens.',
      r'$\dfrac{1}{v}=\dfrac{1}{-80}-\dfrac{1}{800}$ \quad 1M\\ $v=%s$ cm，即像在眼前 %s cm \quad 1A' % (sf(v9), sf(-v9)),
      r'$\dfrac{1}{v}=\dfrac{1}{-80}-\dfrac{1}{800}$ \quad 1M\\ $v=%s$ cm, i.e. the image is %s cm in front of the eye \quad 1A' % (sf(v9), sf(-v9)), '1M+1A'),
    P(1, 2, r'他能否看清楚這部汽車？解釋你的答案。', r'Can he see the car clearly? Explain your answer.',
      r'能，因為像在眼前 %s cm，在 15 cm 與 80 cm 之間（他看得清楚的範圍內） \quad 1' % sf(-v9),
      r'Yes, because the image is %s cm from the eye, between 15 cm and 80 cm (within his range of clear vision) \quad 1' % sf(-v9), '1')])

# SQ10 遠視光線圖
f10 = 1 / (1 / 25.0 - 1 / 50.0)
sq(T, 2, r'圖中顯示由點 P 發出、射入一名學生眼睛的光線，P 在眼前 25 cm。虛線顯示光線延長後的會聚點。',
   r'The figure shows rays from point P, 25 cm in front of a student’s eye, entering the eye. The dashed lines show where the rays would meet.',
   [P(1, 1, r'P 的像在哪裏形成？', r'Where is the image of P formed?', r'在視網膜後方 \quad 1', r'Behind the retina \quad 1', '1'),
    P(2, 2, r'建議一種可以糾正這個缺陷的透鏡，並解釋它的作用。', r'Suggest a type of lens that corrects the defect and explain how it works.',
      r'凸透鏡 \quad 1\\ 光線進入眼睛前先被會聚一些，令像前移到視網膜上 \quad 1',
      r'A convex lens \quad 1\\ It converges the rays before they enter the eye so the image moves forward onto the retina \quad 1', '1+1'),
    P(2, 2, r'這名學生的近點在眼前 50 cm。求令近點糾正至 25 cm 所需鏡片的焦距。（假設鏡片緊貼眼睛。）',
      r'The near point of the student is 50 cm in front of the eye. Find the focal length of the lens that corrects the near point to 25 cm. (Assume the lens is very close to the eye.)',
      r'$\dfrac{1}{f}=\dfrac{1}{25}+\dfrac{1}{-50}$ \quad 1M\\ $f=+%s$ cm \quad 1A' % sf(f10),
      r'$\dfrac{1}{f}=\dfrac{1}{25}+\dfrac{1}{-50}$ \quad 1M\\ $f=+%s$ cm \quad 1A' % sf(f10), '1M+1A')],
   fig_zh=eyefig('zh', focus=2.2, src=-4.4).replace(END, r'\node[above,inner sep=3pt] at (-4.4,0) {P};' + END),
   fig_en=eyefig('en', focus=2.2, src=-4.4).replace(END, r'\node[above,inner sep=3pt] at (-4.4,0) {P};' + END))

# SQ11 視網膜上的像
sq(T, 1, r'一名學生看着前面一棵樹，樹在他的視網膜上形成清晰的像。',
   r'A student looks at a tree in front of him, and a sharp image of the tree is formed on his retina.',
   [P(2, 2, r'寫出視網膜上的像的兩個性質。', r'State two properties of the image on the retina.',
      r'實像、倒立、縮小（任何兩項） \quad 1+1', r'Real, inverted, diminished (any two) \quad 1+1', '1+1'),
    P(2, 2, r'這名學生走近這棵樹，並一直看得清楚。晶狀體的焦距怎樣改變？晶狀體與視網膜的距離又怎樣？',
      r'The student walks towards the tree and keeps seeing it clearly. How does the focal length of his eye lens change? What about the distance between the eye lens and the retina?',
      r'焦距減小（晶狀體變厚） \quad 1\\ 距離不變 \quad 1', r'The focal length decreases (lens becomes thicker) \quad 1\\ The distance stays the same \quad 1', '1+1')])

# SQ12 雙焦點眼鏡
F12, N12 = 300.0, 40.0
f12b = 1 / (1 / 25.0 - 1 / N12)
sq(T, 3, r'一名中年人的遠點在眼前 3.0 m，近點在眼前 40 cm（見圖，不按比例）。他配戴雙焦點眼鏡：鏡片上半部用來看遠處，下半部用來看眼前 25 cm 的書本。假設鏡片緊貼眼睛。',
   r'A middle-aged person has his far point 3.0 m and his near point 40 cm in front of the eye (see the figure, not to scale). He wears bifocal spectacles: the upper part of each lens is for distant vision and the lower part is for reading a book 25 cm in front of the eye. Assume the lenses are very close to the eye.',
   [P(2, 2, r'求鏡片上半部的焦距。', r'Find the focal length of the upper part of the lens.',
      r'$u=\infty$，$v=-300$ cm \quad 1M\\ $f=-300$ cm \quad 1A', r'$u=\infty$, $v=-300$ cm \quad 1M\\ $f=-300$ cm \quad 1A', '1M+1A'),
    P(2, 2, r'求鏡片下半部的焦距。', r'Find the focal length of the lower part of the lens.',
      r'$\dfrac{1}{f}=\dfrac{1}{25}+\dfrac{1}{-40}$ \quad 1M\\ $f=+%s$ cm \quad 1A' % sf(f12b),
      r'$\dfrac{1}{f}=\dfrac{1}{25}+\dfrac{1}{-40}$ \quad 1M\\ $f=+%s$ cm \quad 1A' % sf(f12b), '1M+1A'),
    P(2, 3, r'解釋為何單一塊透鏡不能同時讓他看清楚遠處和書本。', r'Explain why a single lens cannot let him see both distant objects and the book clearly.',
      r'看遠處要用凹透鏡令遠物的虛像落在 3.0 m 處；看書要用凸透鏡令書本的虛像落在 40 cm 以外 \quad 1\\ 兩者所需的透鏡種類（焦距）不同 \quad 1',
      r'Distant vision needs a concave lens to put the virtual image at 3.0 m; reading needs a convex lens to put the virtual image beyond 40 cm \quad 1\\ The two require different types of lens (focal lengths) \quad 1', '1+1')],
   fig_zh=rangefig('zh', [(2.4, LAB['zh']['near'], '40 cm'), (6.6, LAB['zh']['far'], '3.0 m')], shade=(2.4, 6.6)),
   fig_en=rangefig('en', [(2.4, LAB['en']['near'], '40 cm'), (6.6, LAB['en']['far'], '3.0 m')], shade=(2.4, 6.6)))

# SQ13 年齡與近點數據
ages = [10, 20, 30, 40, 50, 60]
nps = [7, 10, 14, 22, 40, 100]
f13 = 1 / (1 / 25.0 - 1 / 40.0)
sq(T, 2, r'下表顯示一般人在不同年齡時的近點距離。',
   r'The table shows the typical near-point distance of people at different ages.',
   [P(1, 1, r'描述近點隨年齡的變化。', r'Describe how the near point changes with age.',
      r'年齡愈大，近點愈遠（40 歲後增加得特別快） \quad 1', r'The near point moves farther away with age (especially fast after 40) \quad 1', '1'),
    P(2, 3, r'一名 50 歲的人想看清楚眼前 25 cm 的書本。求他所需老花眼鏡的焦距。（假設鏡片緊貼眼睛。）',
      r'A 50-year-old person wants to read a book 25 cm in front of the eye. Find the focal length of the reading glasses he needs. (Assume the lenses are very close to the eye.)',
      r'$\dfrac{1}{f}=\dfrac{1}{25}+\dfrac{1}{-40}$ \quad 1M\\ $f=+%s$ cm \quad 1A' % sf(f13),
      r'$\dfrac{1}{f}=\dfrac{1}{25}+\dfrac{1}{-40}$ \quad 1M\\ $f=+%s$ cm \quad 1A' % sf(f13), '1M+1A'),
    P(1, 2, r'不戴眼鏡時，60 歲的人看報紙常把報紙拿得很遠。用上表解釋。', r'Without glasses, 60-year-old people often hold a newspaper far away when reading it. Explain using the table.',
      r'60 歲時近點約在 100 cm，報紙要放在近點以外才看得清楚 \quad 1',
      r'At 60 the near point is about 100 cm; the newspaper must be beyond the near point to be seen clearly \quad 1', '1')],
   fig_zh=table([('年齡 / 歲', [str(a) for a in ages]), ('近點 / cm', [str(n) for n in nps])], hw=2.4, cw=1.1),
   fig_en=table([('Age / years', [str(a) for a in ages]), ('Near point / cm', [str(n) for n in nps])], hw=3.0, cw=1.1))

# SQ14 兩塊鏡片
fX, fY = 50.0, -1 / 1.5 * 100
NX = 1 / (1 / 25.0 - 1 / fX)
sq(T, 2, r'兩副眼鏡的鏡片 X 和 Y 的焦強分別為 $+2.0$ D 和 $-1.5$ D。每副眼鏡都剛好糾正其主人的視覺缺陷。假設鏡片緊貼眼睛。',
   r'The lenses of two pairs of spectacles, X and Y, have powers $+2.0$ D and $-1.5$ D respectively. Each pair exactly corrects its owner’s defect of vision. Assume the lenses are very close to the eye.',
   [P(1, 1, r'哪副眼鏡屬於近視的人？', r'Which pair belongs to a short-sighted person?', r'Y（凹透鏡，焦強為負） \quad 1', r'Y (concave lens, negative power) \quad 1', '1'),
    P(2, 2, r'求 Y 的主人不戴眼鏡時的遠點。', r'Find the far point of Y’s owner without spectacles.',
      r'$f=\dfrac{1}{-1.5}$ m $=%s$ cm \quad 1M\\ 遠點在眼前 %s cm \quad 1A' % (sf(fY), sf(-fY)),
      r'$f=\dfrac{1}{-1.5}$ m $=%s$ cm \quad 1M\\ Far point is %s cm in front of the eye \quad 1A' % (sf(fY), sf(-fY)), '1M+1A'),
    P(2, 3, r'X 把主人的近點糾正至 25 cm。求他不戴眼鏡時的近點。', r'X corrects its owner’s near point to 25 cm. Find his near point without spectacles.',
      r'$f=+50$ cm，$\dfrac{1}{v}=\dfrac{1}{50}-\dfrac{1}{25}$ \quad 1M\\ $v=%s$ cm，近點在眼前 %s cm \quad 1A' % (sf(-NX), sf(NX)),
      r'$f=+50$ cm, $\dfrac{1}{v}=\dfrac{1}{50}-\dfrac{1}{25}$ \quad 1M\\ $v=%s$ cm, near point %s cm in front of the eye \quad 1A' % (sf(-NX), sf(NX)), '1M+1A')])

# SQ15 眼鏡度數不足
fw, Fp = -200.0, 100.0
u15 = lu(-Fp, fw)
sq(T, 3, r'一名近視的人的遠點在眼前 1.0 m。他配戴一副焦距為 $-2.0$ m 的舊眼鏡（緊貼眼睛）。',
   r'The far point of a short-sighted person is 1.0 m in front of the eye. He wears an old pair of spectacles of focal length $-2.0$ m (very close to the eye).',
   [P(2, 3, r'解釋為何他戴着這副眼鏡看遠處的景物仍然模糊。', r'Explain why distant objects are still blurred with these spectacles on.',
      r'鏡片把遠物成虛像於眼前 2.0 m（焦點） \quad 1\\ 2.0 m 比他的遠點 1.0 m 遠，在看得清楚的範圍以外 \quad 1',
      r'The lens forms the virtual image of a distant object 2.0 m in front of the eye (at its focus) \quad 1\\ 2.0 m is beyond his far point of 1.0 m, outside his range of clear vision \quad 1', '1+1'),
    P(1, 1, r'他應配戴焦距是多少的鏡片？', r'What focal length should his new lenses have?', r'$f=-1.0$ m \quad 1A', r'$f=-1.0$ m \quad 1A', '1A'),
    P(2, 3, r'戴着舊眼鏡時，他能看清楚的最遠距離是多少？', r'With the old spectacles, what is the farthest distance at which he can see clearly?',
      r'像要在遠點，$v=-100$ cm：$\dfrac{1}{u}=\dfrac{1}{-200}-\dfrac{1}{-100}$ \quad 1M\\ $u=%s$ cm $=%s$ m \quad 1A' % (sf(u15), sf(u15 / 100, 2)),
      r'Image at the far point, $v=-100$ cm: $\dfrac{1}{u}=\dfrac{1}{-200}-\dfrac{1}{-100}$ \quad 1M\\ $u=%s$ cm $=%s$ m \quad 1A' % (sf(u15), sf(u15 / 100, 2)), '1M+1A')])


# SQ16 眼睛與照相機
def eyecam(L):
    t = LAB[L]
    s = PIC + eyeball(1.3, -1.0, L, labels=False)
    s += r'\draw[gray] (-1.0,0.5) -- (-1.6,1.5) node[above,inner sep=1pt,text=black] {P};'
    s += r'\draw[gray] (%.3f,%.3f) -- (1.9,1.4) node[right,inner sep=1pt,text=black] {Q};' % (1.3 * math.cos(math.radians(30)), 1.3 * math.sin(math.radians(30)))
    for y in (0.45, -0.45):
        s += ray(-4.0, y, -1.0, y)
        s += r'\draw[thick] (-1.0,%.2f) -- (1.3,0);' % y
    return s + END


sq(T, 1, r'圖中顯示眼睛的簡化結構。P 和 Q 是眼睛的兩個部分。眼睛與照相機的成像原理相似。',
   r'The figure shows a simplified structure of the eye. P and Q are two parts of the eye. The eye forms images in a similar way to a camera.',
   [P(2, 2, r'寫出 P 和 Q 的名稱。', r'Name P and Q.', r'P：晶狀體 \quad 1\\ Q：視網膜 \quad 1', r'P: eye lens \quad 1\\ Q: retina \quad 1', '1+1'),
    P(1, 1, r'照相機中哪一部分的作用相當於 Q？', r'Which part of a camera has the same function as Q?', r'感光元件（菲林） \quad 1', r'The image sensor (film) \quad 1', '1'),
    P(2, 3, r'比較照相機和眼睛把不同距離的物體對焦的方法。', r'Compare how a camera and the eye focus on objects at different distances.',
      r'照相機：鏡頭焦距不變，移動鏡頭改變鏡頭與感光元件的距離 \quad 1\\ 眼睛：晶狀體至視網膜的距離不變，改變晶狀體的厚度（焦距） \quad 1',
      r'Camera: focal length fixed; the lens is moved to change the lens–sensor distance \quad 1\\ Eye: lens–retina distance fixed; the thickness (focal length) of the eye lens changes \quad 1', '1+1')],
   **figs(eyecam))

# SQ17 近視者不戴／戴眼鏡看書
F17, N17 = 60.0, 12.0
v17 = lv(30.0, -F17)
sq(T, 2, r'一名近視的人的近點在眼前 12 cm，遠點在眼前 60 cm（見圖，不按比例）。他有一副剛好糾正遠點的眼鏡（緊貼眼睛）。',
   r'A short-sighted person has his near point 12 cm and his far point 60 cm in front of the eye (see the figure, not to scale). He has a pair of spectacles that exactly corrects his far point (very close to the eye).',
   [P(1, 1, r'不戴眼鏡時，他能否看清楚眼前 30 cm 的書本？', r'Without spectacles, can he read a book 30 cm in front of the eye clearly?',
      r'能，30 cm 在 12 cm 與 60 cm 之間 \quad 1', r'Yes, 30 cm is between 12 cm and 60 cm \quad 1', '1'),
    P(2, 2, r'他戴上眼鏡看同一本書（仍在眼前 30 cm）。求鏡片所成書本的像的位置。',
      r'He puts on the spectacles and looks at the same book (still 30 cm in front of the eye). Find the position of the image of the book formed by the lens.',
      r'$f=-60$ cm，$\dfrac{1}{v}=\dfrac{1}{-60}-\dfrac{1}{30}$ \quad 1M\\ $v=%s$ cm，像在眼前 %s cm \quad 1A' % (sf(v17), sf(-v17)),
      r'$f=-60$ cm, $\dfrac{1}{v}=\dfrac{1}{-60}-\dfrac{1}{30}$ \quad 1M\\ $v=%s$ cm, image %s cm in front of the eye \quad 1A' % (sf(v17), sf(-v17)), '1M+1A'),
    P(1, 2, r'戴上眼鏡後他仍能看清楚這本書嗎？解釋。', r'Can he still read the book clearly with the spectacles on? Explain.',
      r'能，像在眼前 %s cm，仍在 12 cm 至 60 cm 的範圍內 \quad 1' % sf(-v17), r'Yes, the image is %s cm away, still within 12 cm to 60 cm \quad 1' % sf(-v17), '1')],
   fig_zh=rangefig('zh', [(1.6, LAB['zh']['near'], '12 cm'), (5.6, LAB['zh']['far'], '60 cm')], shade=(1.6, 5.6)),
   fig_en=rangefig('en', [(1.6, LAB['en']['near'], '12 cm'), (5.6, LAB['en']['far'], '60 cm')], shade=(1.6, 5.6)))

# SQ18 正常眼睛基本
sq(T, 1, r'圖中顯示一隻正常眼睛看得清楚的範圍（不按比例）。',
   r'The figure shows the range of clear vision of a normal eye (not to scale).',
   [P(2, 2, r'寫出正常眼睛的近點及遠點的位置。', r'State the positions of the near point and the far point of a normal eye.',
      r'近點：眼前約 25 cm \quad 1\\ 遠點：無窮遠處 \quad 1', r'Near point: about 25 cm in front of the eye \quad 1\\ Far point: at infinity \quad 1', '1+1'),
    P(2, 2, r'另一名學生的遠點在眼前 1.5 m，近點在眼前 15 cm。他有哪種視覺缺陷？應配戴哪一種透鏡？',
      r'Another student has his far point 1.5 m and his near point 15 cm in front of the eye. Which defect of vision does he have, and which type of lens should he wear?',
      r'近視 \quad 1\\ 凹透鏡 \quad 1', r'Short sight \quad 1\\ Concave lens \quad 1', '1+1')],
   fig_zh=rangefig('zh', [(1.8, LAB['zh']['near'], '25 cm')], shade=(1.8, 'inf')).replace(END, r'\node[above,inner sep=2pt] at (8.6,0.85) {%s};' % LAB['zh']['far'] + r'\node[below,inner sep=3pt] at (8.6,-0.12) {$\infty$};' + END),
   fig_en=rangefig('en', [(1.8, LAB['en']['near'], '25 cm')], shade=(1.8, 'inf')).replace(END, r'\node[above,inner sep=2pt] at (8.6,0.85) {%s};' % LAB['en']['far'] + r'\node[below,inner sep=3pt] at (8.6,-0.12) {$\infty$};' + END))

# SQ19 由焦距範圍求近點遠點
r19, fl1, fl2 = 2.10, 2.00, 2.08
FP19 = lu(r19, fl2)
NP19 = lu(r19, fl1)
sq(T, 3, r'某人的晶狀體與視網膜相距 2.10 cm。他的晶狀體的焦距可以在 2.00 cm 至 2.08 cm 之間改變。',
   r'The distance between a person’s eye lens and retina is 2.10 cm. The focal length of his eye lens can vary between 2.00 cm and 2.08 cm.',
   [P(2, 2, r'求他的遠點。', r'Find his far point.',
      r'焦距最長 2.08 cm：$\dfrac{1}{u}=\dfrac{1}{2.08}-\dfrac{1}{2.10}$ \quad 1M\\ $u=%s$ cm（約 %s m） \quad 1A' % (sf(FP19), sf(FP19 / 100, 2)),
      r'Longest focal length 2.08 cm: $\dfrac{1}{u}=\dfrac{1}{2.08}-\dfrac{1}{2.10}$ \quad 1M\\ $u=%s$ cm (about %s m) \quad 1A' % (sf(FP19), sf(FP19 / 100, 2)), '1M+1A'),
    P(2, 2, r'求他的近點。', r'Find his near point.',
      r'焦距最短 2.00 cm：$\dfrac{1}{u}=\dfrac{1}{2.00}-\dfrac{1}{2.10}$ \quad 1M\\ $u=%s$ cm \quad 1A' % sf(NP19),
      r'Shortest focal length 2.00 cm: $\dfrac{1}{u}=\dfrac{1}{2.00}-\dfrac{1}{2.10}$ \quad 1M\\ $u=%s$ cm \quad 1A' % sf(NP19), '1M+1A'),
    P(2, 3, r'由此指出他有哪些視覺問題，並說明理由。', r'Hence state the vision problems he has, with reasons.',
      r'遠點不在無窮遠（只有約 %s m），有近視 \quad 1\\ 近點 %s cm 比 25 cm 遠，看書有困難（老花） \quad 1' % (sf(FP19 / 100, 2), sf(NP19)),
      r'The far point is not at infinity (only about %s m): short sight \quad 1\\ The near point (%s cm) is farther than 25 cm: difficulty in reading (presbyopia) \quad 1' % (sf(FP19 / 100, 2), sf(NP19)), '1+1')])

# SQ20 老花眼鏡成像放大
fg20, u20 = 30.0, 24.0
v20 = lv(u20, fg20)
sq(T, 2, r'一名老花的人的近點在眼前 1.20 m。他戴上焦距為 30 cm 的凸透鏡眼鏡（緊貼眼睛），看眼前 24 cm 的一張藥物標籤。',
   r'A presbyopic person has his near point 1.20 m in front of the eye. He wears convex spectacles of focal length 30 cm (very close to the eye) to read a medicine label 24 cm in front of the eye.',
   [P(2, 2, r'證明鏡片所成標籤的像剛好在他的近點。', r'Show that the image of the label formed by the lens is just at his near point.',
      r'$\dfrac{1}{v}=\dfrac{1}{30}-\dfrac{1}{24}$ \quad 1M\\ $v=%s$ cm，像在眼前 120 cm $=1.20$ m（近點） \quad 1A' % sf(v20),
      r'$\dfrac{1}{v}=\dfrac{1}{30}-\dfrac{1}{24}$ \quad 1M\\ $v=%s$ cm, the image is 120 cm $=1.20$ m in front of the eye (near point) \quad 1A' % sf(v20), '1M+1A'),
    P(1, 1, r'求像的放大率。', r'Find the magnification of the image.',
      r'$m=\dfrac{120}{24}=%s$ \quad 1A' % sf(-v20 / u20, 2), r'$m=\dfrac{120}{24}=%s$ \quad 1A' % sf(-v20 / u20, 2), '1A'),
    P(1, 1, r'寫出這個像的性質。', r'State the nature of this image.', r'正立、放大的虛像 \quad 1', r'Erect, magnified, virtual \quad 1', '1')])


# =====================================================================
# 眼睛與視覺缺陷：S（13）
# =====================================================================
s(T, 1, 2, 2, r'一名近視的人的遠點在眼前 2.5 m。求他所需鏡片（緊貼眼睛）的焦距，並指出它是哪一種透鏡。',
  r'The far point of a short-sighted person is 2.5 m in front of the eye. Find the focal length of the lens he needs (very close to the eye) and state the type of lens.',
  r'$u=\infty$，$v=-2.5$ m，$f=-2.5$ m \quad 1M\\ 凹透鏡，焦距 2.5 m \quad 1A', r'$u=\infty$, $v=-2.5$ m, $f=-2.5$ m \quad 1M\\ A concave lens of focal length 2.5 m \quad 1A')

fS2 = 1 / (1 / 25.0 - 1 / 40.0)
s(T, 1, 2, 2, r'一名遠視的人的近點在眼前 40 cm。求把近點糾正至 25 cm 所需鏡片（緊貼眼睛）的焦距。',
  r'The near point of a long-sighted person is 40 cm in front of the eye. Find the focal length of the lens (very close to the eye) needed to correct the near point to 25 cm.',
  r'$\dfrac{1}{f}=\dfrac{1}{25}+\dfrac{1}{-40}$ \quad 1M\\ $f=+%s$ cm \quad 1A' % sf(fS2), r'$\dfrac{1}{f}=\dfrac{1}{25}+\dfrac{1}{-40}$ \quad 1M\\ $f=+%s$ cm \quad 1A' % sf(fS2))

s(T, 1, 2, 2, r'一名近視的人配戴焦強為 $-1.25$ D 的眼鏡（緊貼眼睛）後，剛好能看清楚遠處的景物。求他不戴眼鏡時的遠點。',
  r'A short-sighted person can just see distant objects clearly with spectacles of power $-1.25$ D (very close to the eye). Find his far point without spectacles.',
  r'$f=\dfrac{1}{-1.25}=-0.80$ m \quad 1M\\ 遠點在眼前 0.80 m（80 cm） \quad 1A', r'$f=\dfrac{1}{-1.25}=-0.80$ m \quad 1M\\ Far point 0.80 m (80 cm) in front of the eye \quad 1A')

NS4 = 1 / (1 / 25.0 - 1.5 / 100)
s(T, 2, 3, 3, r'一名遠視的人戴上焦強為 $+1.5$ D 的眼鏡（緊貼眼睛）後，近點糾正至眼前 25 cm。求他不戴眼鏡時的近點。',
  r'A long-sighted person wears spectacles of power $+1.5$ D (very close to the eye), which correct his near point to 25 cm. Find his near point without spectacles.',
  r'$f=\dfrac{1}{1.5}$ m $=%s$ cm \quad 1M\\ $\dfrac{1}{v}=\dfrac{1}{%s}-\dfrac{1}{25}$ \quad 1M\\ $v=%s$ cm，近點在眼前 %s cm \quad 1A' % (sf(100 / 1.5), sf(100 / 1.5), sf(-NS4), sf(NS4)),
  r'$f=\dfrac{1}{1.5}$ m $=%s$ cm \quad 1M\\ $\dfrac{1}{v}=\dfrac{1}{%s}-\dfrac{1}{25}$ \quad 1M\\ $v=%s$ cm, near point %s cm in front of the eye \quad 1A' % (sf(100 / 1.5), sf(100 / 1.5), sf(-NS4), sf(NS4)))

fS5 = lf(40.0, 2.3)
s(T, 2, 2, 2, r'某人的晶狀體與視網膜相距 2.3 cm。他看清楚眼前 40 cm 的一枝筆時，晶狀體的焦距是多少？',
  r'The distance between a person’s eye lens and retina is 2.3 cm. What is the focal length of his eye lens when he sees a pen 40 cm in front of the eye clearly?',
  r'$\dfrac{1}{f}=\dfrac{1}{40}+\dfrac{1}{2.3}$ \quad 1M\\ $f=%s$ cm \quad 1A' % sf(fS5), r'$\dfrac{1}{f}=\dfrac{1}{40}+\dfrac{1}{2.3}$ \quad 1M\\ $f=%s$ cm \quad 1A' % sf(fS5))

hS6 = 150 * lv(600.0, lf(600.0, 2.3)) / 600.0
s(T, 2, 2, 2, r'一名學生的晶狀體與視網膜相距 2.3 cm。他望着 6.0 m 外一扇高 1.5 m 的門。求門在他視網膜上的像高（以 mm 表示）。',
  r'The distance between a student’s eye lens and retina is 2.3 cm. He looks at a door of height 1.5 m that is 6.0 m away. Find the height of the image of the door on his retina in mm.',
  r'$m=\dfrac{v}{u}=\dfrac{2.3}{600}$ \quad 1M\\ 像高 $=150\times\dfrac{2.3}{600}=%s$ cm $=%s$ mm \quad 1A' % (sf(hS6), sf(hS6 * 10)),
  r'$m=\dfrac{v}{u}=\dfrac{2.3}{600}$ \quad 1M\\ Image height $=150\times\dfrac{2.3}{600}=%s$ cm $=%s$ mm \quad 1A' % (sf(hS6), sf(hS6 * 10)))

uS7 = lu(-100.0, 40.0)
s(T, 2, 3, 3, r'一名老花的人的近點在眼前 1.0 m。他配戴焦強為 $+2.5$ D 的眼鏡（緊貼眼睛）。戴上眼鏡後，他最近可以看清楚眼前多遠的物體？',
  r'A presbyopic person has his near point 1.0 m in front of the eye. He wears spectacles of power $+2.5$ D (very close to the eye). With the spectacles on, what is the nearest distance from the eye at which he can see an object clearly?',
  r'$f=\dfrac{1}{2.5}$ m $=40$ cm \quad 1M\\ $v=-100$ cm：$\dfrac{1}{u}=\dfrac{1}{40}-\dfrac{1}{-100}$ \quad 1M\\ $u=%s$ cm \quad 1A' % sf(uS7),
  r'$f=\dfrac{1}{2.5}$ m $=40$ cm \quad 1M\\ $v=-100$ cm: $\dfrac{1}{u}=\dfrac{1}{40}-\dfrac{1}{-100}$ \quad 1M\\ $u=%s$ cm \quad 1A' % sf(uS7))

fS8 = 1 / (1 / 35.0 - 1 / 90.0)
s(T, 2, 2, 2, r'一名老花的人的近點在眼前 90 cm。他習慣把書本放在眼前 35 cm 閱讀。求他所需老花眼鏡（緊貼眼睛）的焦距。',
  r'A presbyopic person has his near point 90 cm in front of the eye. He likes to read with the book 35 cm in front of the eye. Find the focal length of the reading glasses (very close to the eye) he needs.',
  r'$\dfrac{1}{f}=\dfrac{1}{35}+\dfrac{1}{-90}$ \quad 1M\\ $f=+%s$ cm \quad 1A' % sf(fS8), r'$\dfrac{1}{f}=\dfrac{1}{35}+\dfrac{1}{-90}$ \quad 1M\\ $f=+%s$ cm \quad 1A' % sf(fS8))

FS9 = lu(2.5, 2.44)
s(T, 3, 3, 3, r'某近視的人的晶狀體與視網膜相距 2.50 cm。他的眼睛完全放鬆時，晶狀體的焦距是 2.44 cm。求他的遠點，以及他看遠處景物時所需鏡片（緊貼眼睛）的焦距。',
  r'The distance between the eye lens and the retina of a short-sighted person is 2.50 cm. When his eye is fully relaxed, the focal length of the eye lens is 2.44 cm. Find his far point and the focal length of the lens (very close to the eye) he needs for distant vision.',
  r'$\dfrac{1}{u}=\dfrac{1}{2.44}-\dfrac{1}{2.50}$ \quad 1M\\ 遠點 $u=%s$ cm \quad 1A\\ 鏡片 $f=%s$ cm \quad 1A' % (sf(FS9), sf(-FS9)),
  r'$\dfrac{1}{u}=\dfrac{1}{2.44}-\dfrac{1}{2.50}$ \quad 1M\\ Far point $u=%s$ cm \quad 1A\\ Lens $f=%s$ cm \quad 1A' % (sf(FS9), sf(-FS9)))

fS10 = lf(100.0, 2.0)
s(T, 2, 2, 2, r'某人的晶狀體與視網膜相距 2.0 cm，遠點在眼前 1.0 m。求他的晶狀體的最長焦距。',
  r'The distance between a person’s eye lens and retina is 2.0 cm and his far point is 1.0 m in front of the eye. Find the longest focal length of his eye lens.',
  r'看遠點時焦距最長：$\dfrac{1}{f}=\dfrac{1}{100}+\dfrac{1}{2.0}$ \quad 1M\\ $f=%s$ cm \quad 1A' % sf(fS10),
  r'Longest focal length when looking at the far point: $\dfrac{1}{f}=\dfrac{1}{100}+\dfrac{1}{2.0}$ \quad 1M\\ $f=%s$ cm \quad 1A' % sf(fS10))

NS11 = 1 / (1 / 25.0 - 1 / 40.0)
s(T, 2, 3, 3, r'眼鏡的「度數」等於焦強（以 D 計）乘以 100。一名遠視的人配戴 250 度的遠視眼鏡（緊貼眼睛），近點糾正至眼前 25 cm。求他不戴眼鏡時的近點。',
  r'The “degree” of a spectacle lens equals its power (in D) multiplied by 100. A long-sighted person wears spectacles of 250 degrees (very close to the eye), which correct his near point to 25 cm. Find his near point without spectacles.',
  r'焦強 $=+2.5$ D，$f=40$ cm \quad 1M\\ $\dfrac{1}{v}=\dfrac{1}{40}-\dfrac{1}{25}$ \quad 1M\\ $v=%s$ cm，近點在眼前 %s cm \quad 1A' % (sf(-NS11), sf(NS11)),
  r'Power $=+2.5$ D, $f=40$ cm \quad 1M\\ $\dfrac{1}{v}=\dfrac{1}{40}-\dfrac{1}{25}$ \quad 1M\\ $v=%s$ cm, near point %s cm in front of the eye \quad 1A' % (sf(-NS11), sf(NS11)))

s(T, 1, 2, 2, r'一塊鏡片的焦強是 $-4.0$ D。求它的焦距（以 cm 表示），並指出它可用來糾正哪一種視覺缺陷。',
  r'A lens has a power of $-4.0$ D. Find its focal length in cm and state which defect of vision it can correct.',
  r'$f=\dfrac{1}{-4.0}$ m $=-25$ cm \quad 1A\\ 凹透鏡，糾正近視 \quad 1A', r'$f=\dfrac{1}{-4.0}$ m $=-25$ cm \quad 1A\\ Concave lens, corrects short sight \quad 1A')

NS13 = lu(-15.0, -120.0)
s(T, 3, 3, 3, r'一名近視的人不戴眼鏡時，近點在眼前 15 cm，遠點在眼前 1.2 m。他配戴剛好糾正遠點的眼鏡（緊貼眼睛）。求戴上眼鏡後他看得清楚的範圍。',
  r'Without spectacles, the near point of a short-sighted person is 15 cm and his far point is 1.2 m in front of the eye. He wears spectacles (very close to the eye) that exactly correct his far point. Find his range of clear vision with the spectacles on.',
  r'$f=-120$ cm \quad 1M\\ $\dfrac{1}{u}=\dfrac{1}{-120}-\dfrac{1}{-15}$，$u=%s$ cm \quad 1M\\ 範圍：由眼前 %s cm 至無窮遠 \quad 1A' % (sf(NS13), sf(NS13)),
  r'$f=-120$ cm \quad 1M\\ $\dfrac{1}{u}=\dfrac{1}{-120}-\dfrac{1}{-15}$, $u=%s$ cm \quad 1M\\ Range: from %s cm in front of the eye to infinity \quad 1A' % (sf(NS13), sf(NS13)))


# =====================================================================
# 量度焦距及應用：MC（17）
# =====================================================================
T = 'exp'

# 1
mc(T, 1, r'一名學生用遠物法量度一塊凸透鏡的焦距。他把遠處大廈的清晰的像投射到屏上，此時透鏡與屏相距 15.2 cm。透鏡的焦距約是多少？',
   r'A student measures the focal length of a convex lens by the distant-object method. A sharp image of a distant building is formed on a screen when the lens is 15.2 cm from the screen. What is the approximate focal length of the lens?',
   '15.2 cm', ['7.6 cm', '30.4 cm', ('無法求得，因為不知道物距', 'cannot be found because the object distance is unknown')],
   r'物體很遠，$u\approx\infty$，$\dfrac{1}{v}\approx\dfrac{1}{f}$，像在焦平面上，所以 $f\approx15.2$ cm。7.6 cm 和 30.4 cm 是把距離錯誤地減半或加倍。',
   r'The object is very far away, $u\approx\infty$, so $\dfrac{1}{v}\approx\dfrac{1}{f}$ and the image lies in the focal plane: $f\approx15.2$ cm. 7.6 cm and 30.4 cm wrongly halve or double the distance.')

# 2
mc(T, 1, r'用遠物法量度凸透鏡的焦距時，為何要選用很遠的物體？',
   r'In the distant-object method for measuring the focal length of a convex lens, why must a very distant object be used?',
   ('由物體射到透鏡的光線差不多互相平行，像形成於焦點附近', 'rays from the object reaching the lens are nearly parallel, so the image is formed near the focal point'),
   [('遠處的物體較光，像較清楚', 'a distant object is brighter, so the image is clearer'),
    ('像會是正立的，較易量度', 'the image is erect, so it is easier to measure'),
    ('像會是放大的，較易對焦', 'the image is magnified, so it is easier to focus')],
   r'物距很大時，射到透鏡的光線近乎平行，經凸透鏡後會聚於焦點，像距 $v\approx f$。遠物的像是倒立、縮小的實像，不是正立或放大。',
   r'When $u$ is very large, the rays reaching the lens are nearly parallel and converge at the focal point, so $v\approx f$. The image is real, inverted and diminished, not erect or magnified.')

# 3
mc(T, 2, r'一個發光物體放在凸透鏡前 30 cm，屏上在透鏡後 20 cm 處得到清晰的像。透鏡的焦距是多少？',
   r'An illuminated object is 30 cm in front of a convex lens, and a sharp image is obtained on a screen 20 cm behind the lens. What is the focal length of the lens?',
   '12.0 cm', ['50.0 cm', '25.0 cm', '60.0 cm'],
   r'$\dfrac{1}{f}=\dfrac{1}{30}+\dfrac{1}{20}$，$f=12.0$ cm。50.0 cm 是 $u+v$；25.0 cm 是兩者的平均；60.0 cm 是把兩項相減（$\dfrac{1}{20}-\dfrac{1}{30}$）。',
   r'$\dfrac{1}{f}=\dfrac{1}{30}+\dfrac{1}{20}$, $f=12.0$ cm. 50.0 cm is $u+v$; 25.0 cm is the average; 60.0 cm subtracts the terms ($\dfrac{1}{20}-\dfrac{1}{30}$).')

# 4（圖：1/v–1/u）
pts4 = [(1 / u, 1 / lv(u, 20.0)) for u in (25.0, 30.0, 40.0, 60.0, 100.0)]
g4z = grid_graph(6, 6, 0.01, 0.01, r'$\dfrac{1}{u}$ / cm$^{-1}$', r'$\dfrac{1}{v}$ / cm$^{-1}$', pts=pts4, lines=[((0, 0.05), (0.05, 0))], xfmt='%.2f', yfmt='%.2f')
mc(T, 2, r'一名學生用凸透鏡進行實驗，量度不同物距 $u$ 的像距 $v$，並畫出 $\dfrac{1}{v}$ 對 $\dfrac{1}{u}$ 的線圖（見圖）。透鏡的焦距是多少？',
   r'A student does an experiment with a convex lens, measures the image distance $v$ for different object distances $u$, and plots $\dfrac{1}{v}$ against $\dfrac{1}{u}$ (see the figure). What is the focal length of the lens?',
   '20 cm', ['0.050 cm', '10 cm', '40 cm'],
   r'由 $\dfrac{1}{u}+\dfrac{1}{v}=\dfrac{1}{f}$，兩軸的截距都等於 $\dfrac{1}{f}=0.050$ cm$^{-1}$，$f=\dfrac{1}{0.050}=20$ cm。0.050 cm 是忘記取倒數；10 cm 和 40 cm 是錯把截距的倒數減半或加倍。',
   r'From $\dfrac{1}{u}+\dfrac{1}{v}=\dfrac{1}{f}$, both intercepts equal $\dfrac{1}{f}=0.050$ cm$^{-1}$, so $f=\dfrac{1}{0.050}=20$ cm. 0.050 cm forgets to take the reciprocal; 10 cm and 40 cm halve or double the result wrongly.',
   fig=g4z)

# 5
mc(T, 2, r'以凸透鏡形成實像的數據畫出 $\dfrac{1}{v}$ 對 $\dfrac{1}{u}$ 的線圖，得到一條直線。這條直線的斜率是多少？',
   r'Using data for real images formed by a convex lens, a graph of $\dfrac{1}{v}$ against $\dfrac{1}{u}$ is a straight line. What is the slope of the line?',
   r'$-1$', [r'$+1$', r'$f$', r'$\dfrac{1}{f}$'],
   r'$\dfrac{1}{v}=-\dfrac{1}{u}+\dfrac{1}{f}$，形式為 $y=mx+c$，斜率 $m=-1$，$y$ 截距 $c=\dfrac{1}{f}$。$\dfrac{1}{f}$ 是截距，不是斜率。',
   r'$\dfrac{1}{v}=-\dfrac{1}{u}+\dfrac{1}{f}$ has the form $y=mx+c$ with slope $m=-1$ and $y$-intercept $c=\dfrac{1}{f}$. $\dfrac{1}{f}$ is the intercept, not the slope.')

# 6
mc(T, 2, r'用一塊焦距為 $f$ 的凸透鏡形成實像。當物距 $u$ 由很大逐漸減小至接近 $f$ 時，像距 $v$ 如何改變？',
   r'A convex lens of focal length $f$ forms a real image. As the object distance $u$ decreases from a very large value towards $f$, how does the image distance $v$ change?',
   ('由約 $f$ 開始增大，並變得很大', 'increases from about $f$ and becomes very large'),
   [('由約 $f$ 開始減小至零', 'decreases from about $f$ to zero'), ('保持等於 $f$', 'remains equal to $f$'),
    ('先增大，至 $u=2f$ 後再減小', 'increases first, then decreases after $u=2f$')],
   r'$u\to\infty$ 時 $v\to f$；$u$ 減小時 $\dfrac{1}{v}=\dfrac{1}{f}-\dfrac{1}{u}$ 減小，$v$ 一直增大；$u\to f$ 時 $v\to\infty$。$u=2f$ 時 $v=2f$，只是經過的一點，不是轉折點。',
   r'As $u\to\infty$, $v\to f$; as $u$ decreases, $\dfrac{1}{v}=\dfrac{1}{f}-\dfrac{1}{u}$ decreases, so $v$ keeps increasing; as $u\to f$, $v\to\infty$. At $u=2f$, $v=2f$ is just one point on the way, not a turning point.')

# 7
D7, f7 = 72.0, 16.0
disc = math.sqrt(D7 * D7 - 4 * D7 * f7)
u7a, u7b = (D7 - disc) / 2, (D7 + disc) / 2
assert (u7a, u7b) == (24.0, 48.0) and abs(1 / u7a + 1 / (D7 - u7a) - 1 / f7) < 1e-12
mc(T, 3, r'一個發光物體與一塊屏固定在相距 72 cm 的位置。一塊焦距為 16 cm 的凸透鏡放在兩者之間並沿主軸移動。透鏡在哪些位置時屏上會出現清晰的像？（物距 $u$ 由物體量起。）',
   r'An illuminated object and a screen are fixed 72 cm apart. A convex lens of focal length 16 cm is placed between them and moved along the principal axis. At which positions does a sharp image appear on the screen? (Object distance $u$ is measured from the object.)',
   ('$u=%s$ cm 和 $u=%s$ cm' % (sf(u7a, 2), sf(u7b, 2)), '$u=%s$ cm and $u=%s$ cm' % (sf(u7a, 2), sf(u7b, 2))),
   [('$u=16$ cm 和 $u=56$ cm', '$u=16$ cm and $u=56$ cm'), ('$u=32$ cm 和 $u=40$ cm', '$u=32$ cm and $u=40$ cm'),
    ('只有 $u=36$ cm', '$u=36$ cm only')],
   r'$u+v=72$，$\dfrac{1}{u}+\dfrac{1}{72-u}=\dfrac{1}{16}$，即 $u^2-72u+1152=0$，$u=24$ cm 或 48 cm。核對：$\dfrac{1}{24}+\dfrac{1}{48}=\dfrac{1}{16}$。$u=36$ cm 時 $u=v=36$ cm，要 $f=18$ cm 才成立；$u=16$ cm 時像在無窮遠；$u=32$ cm（$2f$）時像距應為 32 cm，不是 40 cm。',
   r'$u+v=72$ and $\dfrac{1}{u}+\dfrac{1}{72-u}=\dfrac{1}{16}$, i.e. $u^2-72u+1152=0$, so $u=24$ cm or 48 cm. Check: $\dfrac{1}{24}+\dfrac{1}{48}=\dfrac{1}{16}$. $u=v=36$ cm would need $f=18$ cm; at $u=16$ cm the image is at infinity; at $u=32$ cm ($2f$) the image distance would be 32 cm, not 40 cm.')

# 8
f8 = 16
assert 60 < 4 * f8 and all(d >= 4 * f8 for d in (64, 80, 100))
mc(T, 2, r'一塊凸透鏡的焦距是 16 cm。一個物體和一塊屏的距離固定，透鏡放在兩者之間。若物體與屏的距離是以下哪一個，無論把透鏡放在哪裏都不能在屏上得到清晰的像？',
   r'A convex lens has a focal length of 16 cm. An object and a screen are a fixed distance apart, with the lens placed between them. For which of the following object–screen distances can no sharp image be obtained on the screen, wherever the lens is placed?',
   '60 cm', ['64 cm', '80 cm', '100 cm'],
   r'實像的物體至像距離 $u+v$ 最少是 $4f=64$ cm（$u=v=2f$ 時）。60 cm 小於 64 cm，所以不能成清晰的像；64 cm 剛好可以（$u=v=32$ cm）；80 cm、100 cm 各有兩個透鏡位置。',
   r'For a real image the object–image distance $u+v$ is at least $4f=64$ cm (when $u=v=2f$). 60 cm is less than 64 cm, so no sharp image is possible; 64 cm just works ($u=v=32$ cm); 80 cm and 100 cm each have two lens positions.')

# 9
mc(T, 1, r'一名學生想用一塊透鏡作放大鏡，看到正立、放大得最多的像。以下哪一塊透鏡最合適？',
   r'A student wants to use a lens as a magnifying glass that gives an erect image with the largest magnification. Which of the following lenses is the most suitable?',
   ('焦距 5 cm 的凸透鏡', 'convex lens of focal length 5 cm'),
   [('焦距 50 cm 的凸透鏡', 'convex lens of focal length 50 cm'), ('焦距 5 cm 的凹透鏡', 'concave lens of focal length 5 cm'),
    ('焦距 50 cm 的凹透鏡', 'concave lens of focal length 50 cm')],
   r'放大鏡要用凸透鏡（物體在焦距以內，成正立、放大的虛像）。凹透鏡只成縮小的像。像在近點 25 cm 時，$m=1+\dfrac{25}{f}$，焦距愈短放大率愈大。',
   r'A magnifying glass must be a convex lens (object within the focal length gives an erect, magnified virtual image). A concave lens only gives diminished images. With the image at 25 cm, $m=1+\dfrac{25}{f}$, so a shorter focal length gives a larger magnification.')

# 10
mc(T, 2, r'一部投影機在屏上形成幻燈片的清晰的像。現把投影機移離屏幕，要在屏上再次得到清晰的像，幻燈片應如何移動？屏上的像會變得怎樣？',
   r'A projector forms a sharp image of a slide on a screen. The projector is now moved farther away from the screen. How should the slide be moved to obtain a sharp image again, and how does the image on the screen change?',
   ('移近透鏡；像變大', 'towards the lens; the image becomes larger'),
   [('移離透鏡；像變大', 'away from the lens; the image becomes larger'), ('移近透鏡；像變小', 'towards the lens; the image becomes smaller'),
    ('移離透鏡；像變小', 'away from the lens; the image becomes smaller')],
   r'像距 $v$ 增大，由 $\dfrac{1}{u}=\dfrac{1}{f}-\dfrac{1}{v}$，$\dfrac{1}{u}$ 增大，$u$ 要減小（幻燈片移近透鏡，但仍在 $f$ 以外）。放大率 $\dfrac{v}{u}$ 增大，像變大。',
   r'The image distance $v$ increases; from $\dfrac{1}{u}=\dfrac{1}{f}-\dfrac{1}{v}$, $\dfrac{1}{u}$ increases, so $u$ must decrease (slide towards the lens, still beyond $f$). The magnification $\dfrac{v}{u}$ increases, so the image becomes larger.')

# 11
v11 = lv(200.0, 5.0)
mc(T, 2, r'一部照相機的鏡頭可看成一塊焦距為 5.0 cm 的凸透鏡。拍攝鏡頭前 2.0 m 的一個人時，鏡頭與感光元件的距離應是多少？',
   r'The lens of a camera can be regarded as a convex lens of focal length 5.0 cm. When photographing a person 2.0 m in front of the lens, what should be the distance between the lens and the image sensor?',
   '%s cm' % sf(v11), ['5.00 cm', '%s cm' % sf(1 / (1 / 5.0 + 1 / 200.0)), '%s cm' % sf(lv(20.0, 5.0))],
   r'$\dfrac{1}{v}=\dfrac{1}{5.0}-\dfrac{1}{200}$，$v=%s$ cm，比 $f$ 稍大。5.00 cm 只適用於很遠的物體；%s cm 是把兩項相加；%s cm 是把 2.0 m 當作 20 cm。' % (sf(v11), sf(1 / (1 / 5.0 + 1 / 200.0)), sf(lv(20.0, 5.0))),
   r'$\dfrac{1}{v}=\dfrac{1}{5.0}-\dfrac{1}{200}$, $v=%s$ cm, slightly more than $f$. 5.00 cm applies only to very distant objects; %s cm adds the two terms; %s cm takes 2.0 m as 20 cm.' % (sf(v11), sf(1 / (1 / 5.0 + 1 / 200.0)), sf(lv(20.0, 5.0))))

# 12
m12 = 180 / 3.6
u12 = 500 / m12
f12 = lf(u12, 500.0)
mc(T, 3, r'一部投影機把一張高 3.6 cm 的幻燈片，在距離鏡頭 5.0 m 的屏上形成高 1.8 m 的清晰的像。鏡頭可看成一塊凸透鏡。它的焦距是多少？',
   r'A projector forms a sharp image 1.8 m tall of a slide 3.6 cm tall on a screen 5.0 m from the lens. The lens can be regarded as a convex lens. What is its focal length?',
   '%s cm' % sf(f12), ['10.0 cm', '%s cm' % sf(1 / (1 / u12 - 1 / 500.0)), '%s cm' % sf(f12 / 2)],
   r'$m=\dfrac{180}{3.6}=50$，$u=\dfrac{500}{50}=10.0$ cm，$\dfrac{1}{f}=\dfrac{1}{10.0}+\dfrac{1}{500}$，$f=%s$ cm。10.0 cm 是物距，不是焦距；%s cm 是把兩項相減；%s cm 是多除了 2。' % (sf(f12), sf(1 / (1 / u12 - 1 / 500.0)), sf(f12 / 2)),
   r'$m=\dfrac{180}{3.6}=50$, $u=\dfrac{500}{50}=10.0$ cm, $\dfrac{1}{f}=\dfrac{1}{10.0}+\dfrac{1}{500}$, $f=%s$ cm. 10.0 cm is the object distance, not the focal length; %s cm subtracts the terms; %s cm wrongly divides by 2.' % (sf(f12), sf(1 / (1 / u12 - 1 / 500.0)), sf(f12 / 2)))

# 13
mc(T, 1, r'考慮以下有關用遠物法量度凸透鏡焦距的敘述：\\ (1) 所得的焦距是一個近似值。\\ (2) 要前後移動屏，直至屏上的像最清晰。\\ (3) 屏上的像是正立的。\\ 以上哪些敘述正確？',
   r'Consider the following statements about measuring the focal length of a convex lens by the distant-object method:\\ (1) The focal length obtained is an approximate value.\\ (2) The screen is moved back and forth until the image on it is sharpest.\\ (3) The image on the screen is erect.\\ Which of the statements are correct?',
   '12', ['1', '13', '123'],
   r'(1) 正確：物距不是真正無窮大，$v$ 比 $f$ 稍大。(2) 正確。(3) 錯誤：屏上的是倒立、縮小的實像。',
   r'(1) Correct: the object is not truly at infinity, so $v$ is slightly larger than $f$. (2) Correct. (3) Wrong: the image on the screen is real, inverted and diminished.',
   stmt=True)

# 14（數據表：找出錯誤讀數）
us14 = [15.0, 20.0, 25.0, 30.0, 40.0]
vs14 = [lv(u, 10.0) for u in us14]
vs14_shown = [sf(v) for v in vs14]
vs14_shown[2] = '19.0'
mc(T, 2, r'一名學生用一塊凸透鏡量度不同物距 $u$ 的像距 $v$，結果如下表所示。其中一組讀數明顯錯誤。是哪一組？',
   r'A student measures the image distance $v$ for different object distances $u$ using a convex lens. The results are shown in the table. One set of readings is clearly wrong. Which one?',
   '$u=25.0$ cm', ['$u=15.0$ cm', '$u=30.0$ cm', '$u=40.0$ cm'],
   r'由其餘各組，$\dfrac{1}{f}=\dfrac{1}{15}+\dfrac{1}{30}=\dfrac{1}{20}+\dfrac{1}{20}=\dfrac{1}{10}$，$f=10.0$ cm。$u=25.0$ cm 時應得 $v=%s$ cm，但記錄為 19.0 cm，代入得 $f=%s$ cm，與其他不符。' % (sf(vs14[2]), sf(lf(25.0, 19.0))),
   r'From the other readings, $\dfrac{1}{f}=\dfrac{1}{15}+\dfrac{1}{30}=\dfrac{1}{20}+\dfrac{1}{20}=\dfrac{1}{10}$, $f=10.0$ cm. For $u=25.0$ cm, $v$ should be %s cm, but 19.0 cm was recorded, giving $f=%s$ cm, which does not agree.' % (sf(vs14[2]), sf(lf(25.0, 19.0))),
   fig_zh=table([('$u$ / cm', [sf(u) for u in us14]), ('$v$ / cm', vs14_shown)], hw=1.6, cw=1.3),
   fig_en=table([('$u$ / cm', [sf(u) for u in us14]), ('$v$ / cm', vs14_shown)], hw=1.6, cw=1.3))

# 15
mc(T, 3, r'由透鏡公式可得 $uv=f(u+v)$。一名學生用凸透鏡成實像的數據畫出 $uv$ 對 $(u+v)$ 的線圖，得到一條通過原點的直線，斜率是 12.0 cm。透鏡的焦距是多少？',
   r'From the lens formula, $uv=f(u+v)$. A student plots $uv$ against $(u+v)$ using data for real images formed by a convex lens and obtains a straight line through the origin with slope 12.0 cm. What is the focal length of the lens?',
   '12.0 cm', ['%s cm' % sf(1 / 12.0), '24.0 cm', '6.00 cm'],
   r'$uv=f(u+v)$ 的形式是 $y=mx$，斜率 $m=f=12.0$ cm。0.0833 cm 是誤把斜率當作 $\dfrac{1}{f}$；24.0 cm 和 6.00 cm 是誤乘或誤除 2。',
   r'$uv=f(u+v)$ has the form $y=mx$ with slope $m=f=12.0$ cm. 0.0833 cm wrongly treats the slope as $\dfrac{1}{f}$; 24.0 cm and 6.00 cm wrongly multiply or divide by 2.')

# 16
mc(T, 1, r'一名學生在課室內用一塊凸透鏡，把窗外遠處的景物在白色的牆上形成清晰的像。牆上的像有甚麼性質？',
   r'In a classroom, a student uses a convex lens to form a sharp image of the distant scene outside the window on a white wall. What is the nature of the image on the wall?',
   ('倒立、縮小的實像', 'real, inverted and diminished'),
   [('正立、縮小的實像', 'real, erect and diminished'), ('倒立、放大的實像', 'real, inverted and magnified'), ('正立、縮小的虛像', 'virtual, erect and diminished')],
   r'物距遠大於 $2f$，凸透鏡成倒立、縮小的實像；能投射在牆上的必定是實像。',
   r'The object distance is much greater than $2f$, so the convex lens forms a real, inverted, diminished image. An image that can be cast on a wall must be real.')


# 17（圖：平面鏡法）
def mirror_method(L):
    t = LAB[L]
    s = PIC
    s += r'\draw[dashed,gray] (-0.6,0) -- (5.0,0);'
    s += r'\draw[very thick] (0,0) -- (0,1.0); \fill (0,1.0) circle (1.6pt);'
    s += r'\draw[very thick,dashed] (0.06,0) -- (0.06,-1.0);'
    s += r'\node[left,inner sep=3pt] at (0,0.75) {%s};' % t['pin']
    s += r'\node[right,inner sep=3pt,font=\footnotesize] at (0.06,-0.8) {%s};' % t['image']
    s += convex(3.0, 1.3, 'L')
    s += r'\draw[line width=1.6pt] (4.2,-1.4) -- (4.2,1.4);'
    for i in range(8):
        y = -1.3 + i * 0.36
        s += r'\draw (4.2,%.2f) -- (4.42,%.2f);' % (y, y + 0.2)
    s += r'\node[above,inner sep=2pt] at (4.2,1.4) {%s};' % t['mirror']
    s += r'\draw[gray] (0,-1.15) -- (0,-1.75) (3.0,-1.35) -- (3.0,-1.75);'
    s += dimh(0, 3.0, -1.65, '18.0 cm')
    return s + END


mc(T, 2, r'圖中顯示另一種量度凸透鏡焦距的方法。一塊平面鏡放在透鏡後面。移動大頭針，直至大頭針與它的倒立像的尖端重合，而且兩者之間沒有視差。此時大頭針與透鏡相距 18.0 cm。透鏡的焦距是多少？',
   r'The figure shows another method of measuring the focal length of a convex lens. A plane mirror is placed behind the lens. A pin is moved until the tip of the pin coincides with the tip of its inverted image with no parallax. The pin is then 18.0 cm from the lens. What is the focal length of the lens?',
   '18.0 cm', ['9.0 cm', '36.0 cm', ('視乎平面鏡與透鏡的距離', 'depends on the distance between the mirror and the lens')],
   r'大頭針在焦點時，光線經透鏡後變成平行光，垂直射到平面鏡後沿原路反射，再經透鏡會聚回焦點，像與大頭針重合。所以 $f=18.0$ cm，與平面鏡的位置無關。',
   r'When the pin is at the focal point, light becomes parallel after the lens, strikes the mirror normally, is reflected back along its path and is focused back at the focal point, so the image coincides with the pin. So $f=18.0$ cm, independent of the mirror position.',
   **figs(mirror_method))


# =====================================================================
# 量度焦距及應用：SQ（10）
# =====================================================================

# XSQ1 1/v–1/u 線圖
fq1 = 12.5
pts_q1 = [(1 / u, 1 / lv(u, fq1)) for u in (16.7, 20.0, 25.0, 30.0, 40.0)]
pts_q1 = [(x, y + d) for (x, y), d in zip(pts_q1, (0.0012, -0.0010, 0.0008, -0.0006, 0.0009))]
gq1 = grid_graph(5, 5, 0.02, 0.02, r'$\dfrac{1}{u}$ / cm$^{-1}$', r'$\dfrac{1}{v}$ / cm$^{-1}$', pts=pts_q1, lines=[((0, 0.08), (0.08, 0))], xfmt='%.2f', yfmt='%.2f')
sq(T, 2, r'一名學生用一塊凸透鏡、一個發光物體和一塊屏進行實驗。對不同物距 $u$，他移動屏直至屏上有清晰的像，並量度像距 $v$。他根據結果畫出 $\dfrac{1}{v}$ 對 $\dfrac{1}{u}$ 的線圖及最佳擬合直線（見圖）。',
   r'A student does an experiment with a convex lens, an illuminated object and a screen. For different object distances $u$, he moves the screen until a sharp image is formed and measures the image distance $v$. He plots $\dfrac{1}{v}$ against $\dfrac{1}{u}$ and draws the best-fit line (see the figure).',
   [P(1, 1, r'由線圖讀出直線在 $\dfrac{1}{v}$ 軸的截距。', r'Read the intercept of the line on the $\dfrac{1}{v}$-axis from the graph.',
      r'0.080 cm$^{-1}$ \quad 1A', r'0.080 cm$^{-1}$ \quad 1A', '1A'),
    P(2, 2, r'由此求透鏡的焦距。', r'Hence find the focal length of the lens.',
      r'截距 $=\dfrac{1}{f}$ \quad 1M\\ $f=\dfrac{1}{0.080}=12.5$ cm \quad 1A', r'Intercept $=\dfrac{1}{f}$ \quad 1M\\ $f=\dfrac{1}{0.080}=12.5$ cm \quad 1A', '1M+1A'),
    P(1, 2, r'為何用最佳擬合直線的截距求焦距，比只用一組 $u$、$v$ 讀數計算更好？', r'Why is using the intercept of the best-fit line better than calculating $f$ from a single pair of $u$ and $v$?',
      r'直線用了所有數據，可以減少個別讀數的隨機誤差的影響 \quad 1', r'The line uses all the data, reducing the effect of random errors in individual readings \quad 1', '1')],
   fig=gq1)

# XSQ2 遠物法描述
sq(T, 1, r'圖中顯示用遠物法量度凸透鏡 L 的焦距的裝置。',
   r'The figure shows the set-up for measuring the focal length of a convex lens L by the distant-object method.',
   [P(3, 4, r'描述量度焦距的步驟。', r'Describe the procedure for measuring the focal length.',
      r'把 L 對着遠處的物體（例如窗外的大廈） \quad 1\\ 前後移動屏，直至屏上出現最清晰的像 \quad 1\\ 用米尺量度 L 與屏的距離，就是焦距的近似值 \quad 1',
      r'Point L towards a distant object (e.g. a building outside the window) \quad 1\\ Move the screen back and forth until the sharpest image is formed \quad 1\\ Measure the distance between L and the screen with the metre rule; this is approximately the focal length \quad 1', '1+1+1'),
    P(1, 2, r'為何這樣得到的焦距只是一個近似值？', r'Why is the focal length obtained only an approximate value?',
      r'物體不是真正在無窮遠，像距會比焦距稍大 \quad 1', r'The object is not really at infinity, so the image distance is slightly larger than $f$ \quad 1', '1')],
   **figs(distant, v_lab='$v$'))

# XSQ3 數據表求平均焦距
us3 = [20.0, 25.0, 30.0, 40.0]
vs3_true = [lv(u, 15.0) for u in us3]
vs3 = [59.2, 37.8, 30.4, 23.8]
fs3 = [lf(u, v) for u, v in zip(us3, vs3)]
favg3 = sum(float(sf(x)) for x in fs3) / 4
sq(T, 2, r'一名學生用凸透鏡、發光物體和屏進行實驗，結果如下表所示。',
   r'A student does an experiment with a convex lens, an illuminated object and a screen. The results are shown in the table.',
   [P(3, 4, r'用透鏡公式由每組數據計算焦距，並求它們的平均值。', r'Use the lens formula to calculate the focal length from each set of data, and find the average.',
      r'$f=\dfrac{uv}{u+v}$ \quad 1M\\ 各組：%s cm \quad 1A\\ 平均 $f=%s$ cm \quad 1A' % ('、'.join(sf(x) for x in fs3), sf(favg3)),
      r'$f=\dfrac{uv}{u+v}$ \quad 1M\\ Each set: %s cm \quad 1A\\ Average $f=%s$ cm \quad 1A' % (', '.join(sf(x) for x in fs3), sf(favg3)), '1M+2A'),
    P(1, 2, r'指出這個實驗中一個誤差的來源。', r'State one source of error in this experiment.',
      r'難以判斷像在甚麼位置最清晰／透鏡的光心位置不確定（任何合理答案） \quad 1',
      r'It is hard to judge the position of the sharpest image / the position of the optical centre is uncertain (any reasonable answer) \quad 1', '1')],
   fig_zh=table([('$u$ / cm', [sf(u) for u in us3]), ('$v$ / cm', [sf(v) for v in vs3])], hw=1.6, cw=1.4),
   fig_en=table([('$u$ / cm', [sf(u) for u in us3]), ('$v$ / cm', [sf(v) for v in vs3])], hw=1.6, cw=1.4))

# XSQ4 投影機
fq4, vq4 = 12.0, 300.0
uq4 = lu(vq4, fq4)
sq(T, 2, r'一部投影機的鏡頭可看成一塊焦距為 12.0 cm 的凸透鏡 L。L 在距離它 3.00 m 的屏上形成幻燈片的清晰的像（見圖，不按比例）。',
   r'The lens of a projector can be regarded as a convex lens L of focal length 12.0 cm. L forms a sharp image of a slide on a screen 3.00 m away from it (see the figure, not to scale).',
   [P(2, 2, r'求幻燈片與 L 的距離。', r'Find the distance between the slide and L.',
      r'$\dfrac{1}{u}=\dfrac{1}{12.0}-\dfrac{1}{300}$ \quad 1M\\ $u=%s$ cm \quad 1A' % sf(uq4), r'$\dfrac{1}{u}=\dfrac{1}{12.0}-\dfrac{1}{300}$ \quad 1M\\ $u=%s$ cm \quad 1A' % sf(uq4), '1M+1A'),
    P(1, 1, r'求像的放大率。', r'Find the magnification of the image.', r'$m=\dfrac{300}{%s}=%s$ \quad 1A' % (sf(uq4), sf(300 / uq4)), r'$m=\dfrac{300}{%s}=%s$ \quad 1A' % (sf(uq4), sf(300 / uq4)), '1A'),
    P(2, 3, r'屏移遠了一些。要在屏上再次得到清晰的像，L 應移近還是移離幻燈片？屏上的像會怎樣改變？',
      r'The screen is moved a little farther away. To get a sharp image again, should L be moved towards or away from the slide? How does the image on the screen change?',
      r'$v$ 增大，$u$ 須減小：L 移近幻燈片 \quad 1\\ 像變大 \quad 1', r'$v$ increases, so $u$ must decrease: move L towards the slide \quad 1\\ The image becomes larger \quad 1', '1+1')],
   **figs(projector, u_lab='$u$', v_lab='3.00 m'))

# XSQ5 照相機
fq5 = 5.0
vq5 = lv(100.0, fq5)
sq(T, 2, r'一部簡單照相機的鏡頭 L 可看成一塊焦距為 5.0 cm 的凸透鏡。L 可前後移動，在感光元件上形成清晰的像（見圖，不按比例）。',
   r'The lens L of a simple camera can be regarded as a convex lens of focal length 5.0 cm. L can be moved back and forth to form a sharp image on the image sensor (see the figure, not to scale).',
   [P(1, 1, r'拍攝很遠的山時，L 與感光元件的距離應是多少？', r'When photographing a very distant mountain, what should be the distance between L and the sensor?',
      r'5.0 cm \quad 1A', r'5.0 cm \quad 1A', '1A'),
    P(2, 2, r'拍攝 L 前 1.0 m 的一朵花時，L 與感光元件的距離應是多少？', r'When photographing a flower 1.0 m in front of L, what should be the distance between L and the sensor?',
      r'$\dfrac{1}{v}=\dfrac{1}{5.0}-\dfrac{1}{100}$ \quad 1M\\ $v=%s$ cm \quad 1A' % sf(vq5), r'$\dfrac{1}{v}=\dfrac{1}{5.0}-\dfrac{1}{100}$ \quad 1M\\ $v=%s$ cm \quad 1A' % sf(vq5), '1M+1A'),
    P(1, 2, r'由山改為拍攝花時，L 應移近還是移離感光元件？', r'When changing from the mountain to the flower, should L be moved towards or away from the sensor?',
      r'移離感光元件（像距增大） \quad 1', r'Away from the sensor (image distance increases) \quad 1', '1')],
   **figs(camera, u_lab='$u$', v_lab='$v$'))

# XSQ6 放大鏡
fq6 = 8.0
uq6 = lu(-25.0, fq6)
sq(T, 2, r'一名學生用一塊焦距為 8.0 cm 的凸透鏡 L 作放大鏡觀看一隻螞蟻 O。他看到的虛像 I 在 L 前 25 cm 處（見圖，不按比例）。',
   r'A student uses a convex lens L of focal length 8.0 cm as a magnifying glass to look at an ant O. The virtual image I he sees is 25 cm in front of L (see the figure, not to scale).',
   [P(2, 2, r'求螞蟻與 L 的距離。', r'Find the distance between the ant and L.',
      r'$v=-25$ cm：$\dfrac{1}{u}=\dfrac{1}{8.0}-\dfrac{1}{-25}$ \quad 1M\\ $u=%s$ cm \quad 1A' % sf(uq6), r'$v=-25$ cm: $\dfrac{1}{u}=\dfrac{1}{8.0}-\dfrac{1}{-25}$ \quad 1M\\ $u=%s$ cm \quad 1A' % sf(uq6), '1M+1A'),
    P(1, 1, r'求像的放大率。', r'Find the magnification of the image.', r'$m=\dfrac{25}{%s}=%s$ \quad 1A' % (sf(uq6), sf(25 / uq6)), r'$m=\dfrac{25}{%s}=%s$ \quad 1A' % (sf(uq6), sf(25 / uq6)), '1A'),
    P(1, 2, r'為何螞蟻必須放在 L 的焦距以內？', r'Why must the ant be placed within the focal length of L?',
      r'只有 $u<f$ 時凸透鏡才形成正立、放大的虛像（否則成倒立的實像） \quad 1', r'Only when $u<f$ does a convex lens form an erect, magnified virtual image (otherwise an inverted real image is formed) \quad 1', '1')],
   **figs(magnifier, uq6, fq6, 0.4, 0.3))


# XSQ7 v–u 曲線
def vu_graph(L):
    pts = [(u, lv(u, 10.0)) for u in (12.0, 15.0, 20.0, 30.0, 40.0, 50.0)]
    g = grid_graph(6, 6, 10, 10, '$u$ / cm', '$v$ / cm', pts=pts)
    cur = ' '.join('(%.3f,%.3f)' % (u / 10, lv(u, 10.0) / 10) for u in [12.0 + i * 0.4 for i in range(10)] + [16 + i * 2 for i in range(18)])
    g = g.replace(r'\end{tikzpicture}', r'\draw[thick] plot[smooth] coordinates {%s};' % cur + r'\draw[dashed] (0,0) -- (6,6);' + r'\end{tikzpicture}')
    return g


sq(T, 2, r'一名學生用一塊凸透鏡形成實像，量度不同物距 $u$ 的像距 $v$，畫出 $v$ 對 $u$ 的線圖（見圖）。虛線代表 $v=u$。',
   r'A student forms real images with a convex lens, measures the image distance $v$ for different object distances $u$, and plots $v$ against $u$ (see the figure). The dashed line represents $v=u$.',
   [P(2, 2, r'曲線與虛線相交於 $u=v=20$ cm。由此求透鏡的焦距。', r'The curve meets the dashed line at $u=v=20$ cm. Hence find the focal length of the lens.',
      r'$u=v=2f$ \quad 1M\\ $f=10$ cm \quad 1A', r'$u=v=2f$ \quad 1M\\ $f=10$ cm \quad 1A', '1M+1A'),
    P(1, 1, r'描述 $u$ 增大時 $v$ 的變化。', r'Describe how $v$ changes as $u$ increases.',
      r'$v$ 減小，並趨向 10 cm（焦距） \quad 1', r'$v$ decreases and approaches 10 cm (the focal length) \quad 1', '1'),
    P(2, 2, r'解釋為何線圖上沒有 $u$ 小於 10 cm 的數據點。', r'Explain why there are no data points with $u$ less than 10 cm on the graph.',
      r'$u<f$ 時凸透鏡形成虛像 \quad 1\\ 虛像不能在屏上出現，所以不能量度 $v$ \quad 1', r'When $u<f$ the convex lens forms a virtual image \quad 1\\ A virtual image cannot be formed on a screen, so $v$ cannot be measured \quad 1', '1+1')],
   fig=vu_graph('zh'))

# XSQ8 u–v 實驗步驟
sq(T, 1, r'圖中顯示用凸透鏡 L 驗證透鏡公式的裝置。燈泡照亮一個有十字孔的物體，屏用來接收像。',
   r'The figure shows a set-up for verifying the lens formula with a convex lens L. A lamp illuminates an object with a cross-wire, and a screen is used to receive the image.',
   [P(3, 4, r'描述如何取得一組 $u$ 和 $v$ 的讀數。', r'Describe how a set of readings of $u$ and $v$ is obtained.',
      r'把物體放在 L 前某距離（大於焦距），量度物距 $u$ \quad 1\\ 前後移動屏，直至屏上的像最清晰 \quad 1\\ 用米尺量度 L 與屏的距離，即像距 $v$ \quad 1',
      r'Place the object at a distance (greater than $f$) in front of L and measure the object distance $u$ \quad 1\\ Move the screen back and forth until the sharpest image is formed \quad 1\\ Measure the distance between L and the screen with the metre rule as the image distance $v$ \quad 1', '1+1+1'),
    P(1, 2, r'建議一個可以提高準確度的方法。', r'Suggest one way to improve the accuracy.',
      r'在暗室進行／重複量度並取平均值／由像的兩邊移近屏找最清晰的位置（任何合理答案） \quad 1',
      r'Do the experiment in a dark room / repeat and take the average / approach the sharpest position from both sides (any reasonable answer) \quad 1', '1')],
   **figs(bench, u_lab='$u$', v_lab='$v$'))


# XSQ9 位移法
def disp_fig(L):
    t = LAB[L]
    s = PIC
    s += r'\draw[dashed,gray] (-0.3,0) -- (9.3,0);'
    s += arrow_obj(0, 0, 0.8, 'very thick')
    s += r'\node[left,inner sep=3pt] at (0,0.4) {%s};' % t['obj']
    s += convex(2.25, 1.0, t['pos1'])
    s += r'\draw[line width=1.1pt,dashed] (6.75,-1.0) -- (6.75,1.0); \node[above,inner sep=2pt] at (6.75,1.0) {%s};' % t['pos2']
    s += r'\draw[line width=2.4pt] (9.0,-1.1) -- (9.0,1.1); \node[above,inner sep=2pt] at (9.0,1.1) {%s};' % t['screen']
    s += r'\draw[gray] (0,-0.1) -- (0,-1.95) (2.25,-1.05) -- (2.25,-1.35) (6.75,-1.05) -- (6.75,-1.35) (9.0,-1.2) -- (9.0,-1.95);'
    s += dimh(2.25, 6.75, -1.25, '48 cm', 'above')
    s += dimh(0, 9.0, -1.85, '96 cm')
    return s + END


Dq9, dq9 = 96.0, 48.0
u9a = (Dq9 - dq9) / 2
v9a = Dq9 - u9a
f9q = lf(u9a, v9a)
assert (u9a, v9a) == (24.0, 72.0) and abs(f9q - 18.0) < 1e-12
sq(T, 3, r'一個發光物體與一塊屏固定在相距 96 cm 的位置。把一塊凸透鏡放在兩者之間，發現透鏡在位置 1 和位置 2 時屏上都有清晰的像，兩個位置相距 48 cm（見圖，不按比例）。位置 1 較近物體。',
   r'An illuminated object and a screen are fixed 96 cm apart. A convex lens placed between them gives a sharp image on the screen at position 1 and at position 2, which are 48 cm apart (see the figure, not to scale). Position 1 is nearer the object.',
   [P(2, 3, r'由對稱性，透鏡在位置 2 時的物距等於在位置 1 時的像距。求透鏡在位置 1 時的物距和像距。',
      r'By symmetry, the object distance at position 2 equals the image distance at position 1. Find the object distance and the image distance when the lens is at position 1.',
      r'$u+v=96$，$v-u=48$ \quad 1M\\ $u=%s$ cm，$v=%s$ cm \quad 1A' % (sf(u9a, 2), sf(v9a, 2)), r'$u+v=96$, $v-u=48$ \quad 1M\\ $u=%s$ cm, $v=%s$ cm \quad 1A' % (sf(u9a, 2), sf(v9a, 2)), '1M+1A'),
    P(2, 2, r'求透鏡的焦距。', r'Find the focal length of the lens.',
      r'$\dfrac{1}{f}=\dfrac{1}{24}+\dfrac{1}{72}$ \quad 1M\\ $f=%s$ cm \quad 1A' % sf(f9q, 2), r'$\dfrac{1}{f}=\dfrac{1}{24}+\dfrac{1}{72}$ \quad 1M\\ $f=%s$ cm \quad 1A' % sf(f9q, 2), '1M+1A'),
    P(2, 2, r'比較透鏡在兩個位置時屏上的像的大小。', r'Compare the sizes of the images on the screen for the two lens positions.',
      r'位置 1：$m=\dfrac{72}{24}=3$（放大）；位置 2：$m=\dfrac{24}{72}=\dfrac{1}{3}$（縮小） \quad 1\\ 位置 1 的像是位置 2 的 9 倍高 \quad 1',
      r'Position 1: $m=\dfrac{72}{24}=3$ (magnified); position 2: $m=\dfrac{24}{72}=\dfrac{1}{3}$ (diminished) \quad 1\\ The image at position 1 is 9 times as tall as that at position 2 \quad 1', '1+1')],
   **figs(disp_fig))

# XSQ10 m–v 線圖
fq10 = 8.0
pts10 = [(v, v / fq10 - 1) for v in (12.0, 16.0, 24.0, 32.0, 40.0)]
g10 = grid_graph(8, 5, 5, 1, '$v$ / cm', '$m$', pts=pts10, lines=[((8.0, 0.0), (40.0, 4.0))], xstep=1)
sq(T, 3, r'一名學生用凸透鏡形成實像，量度不同像距 $v$ 時像的放大率 $m$，並畫出 $m$ 對 $v$ 的線圖（見圖）。',
   r'A student forms real images with a convex lens and measures the magnification $m$ of the image for different image distances $v$. He plots $m$ against $v$ (see the figure).',
   [P(2, 3, r'由透鏡公式及 $m=\dfrac{v}{u}$，證明 $m=\dfrac{v}{f}-1$。', r'Using the lens formula and $m=\dfrac{v}{u}$, show that $m=\dfrac{v}{f}-1$.',
      r'把透鏡公式乘以 $v$：$\dfrac{v}{u}+1=\dfrac{v}{f}$ \quad 1M\\ 所以 $m=\dfrac{v}{f}-1$ \quad 1',
      r'Multiply the lens formula by $v$: $\dfrac{v}{u}+1=\dfrac{v}{f}$ \quad 1M\\ So $m=\dfrac{v}{f}-1$ \quad 1', '1M+1'),
    P(2, 3, r'由線圖求透鏡的焦距。', r'Find the focal length of the lens from the graph.',
      r'斜率 $=\dfrac{4-0}{40-8}=0.125$ cm$^{-1}$ $=\dfrac{1}{f}$ \quad 1M\\ $f=8.0$ cm（亦可由 $v$ 軸截距 $=f$ 得出） \quad 1A',
      r'Slope $=\dfrac{4-0}{40-8}=0.125$ cm$^{-1}$ $=\dfrac{1}{f}$ \quad 1M\\ $f=8.0$ cm (or from the $v$-intercept $=f$) \quad 1A', '1M+1A')],
   fig=g10)


# =====================================================================
# 量度焦距及應用：S（7）
# =====================================================================
s(T, 1, 2, 2, r'一個發光物體放在凸透鏡前 40 cm，屏上在透鏡後 24 cm 處得到清晰的像。求透鏡的焦距。',
  r'An illuminated object is 40 cm in front of a convex lens and a sharp image is formed on a screen 24 cm behind the lens. Find the focal length of the lens.',
  r'$\dfrac{1}{f}=\dfrac{1}{40}+\dfrac{1}{24}$ \quad 1M\\ $f=%s$ cm \quad 1A' % sf(lf(40.0, 24.0)), r'$\dfrac{1}{f}=\dfrac{1}{40}+\dfrac{1}{24}$ \quad 1M\\ $f=%s$ cm \quad 1A' % sf(lf(40.0, 24.0)))

vX2 = lv(6.0, 10.0)
assert abs(vX2 + 15.0) < 1e-9
s(T, 2, 3, 3, r'一塊焦距為 10 cm 的凸透鏡用作放大鏡，郵票放在透鏡前 6.0 cm。求像的位置及放大率。',
  r'A convex lens of focal length 10 cm is used as a magnifying glass, with a stamp 6.0 cm in front of the lens. Find the position of the image and the magnification.',
  r'$\dfrac{1}{v}=\dfrac{1}{10}-\dfrac{1}{6.0}$ \quad 1M\\ $v=%s$ cm，虛像在透鏡前 %s cm \quad 1A\\ $m=\dfrac{%s}{6.0}=%s$ \quad 1A' % (sf(vX2, 2), sf(-vX2, 2), sf(-vX2, 2), sf(-vX2 / 6.0, 2)),
  r'$\dfrac{1}{v}=\dfrac{1}{10}-\dfrac{1}{6.0}$ \quad 1M\\ $v=%s$ cm, a virtual image %s cm in front of the lens \quad 1A\\ $m=\dfrac{%s}{6.0}=%s$ \quad 1A' % (sf(vX2, 2), sf(-vX2, 2), sf(-vX2, 2), sf(-vX2 / 6.0, 2)))

vX3 = lv(8.2, 8.0)
s(T, 1, 2, 2, r'投影機鏡頭的焦距為 8.0 cm，幻燈片放在鏡頭前 8.2 cm。屏要放在鏡頭後多遠才得到清晰的像？',
  r'The lens of a projector has a focal length of 8.0 cm, and the slide is 8.2 cm in front of the lens. How far behind the lens must the screen be placed to get a sharp image?',
  r'$\dfrac{1}{v}=\dfrac{1}{8.0}-\dfrac{1}{8.2}$ \quad 1M\\ $v=%s$ cm（約 %s m） \quad 1A' % (sf(vX3), sf(vX3 / 100)),
  r'$\dfrac{1}{v}=\dfrac{1}{8.0}-\dfrac{1}{8.2}$ \quad 1M\\ $v=%s$ cm (about %s m) \quad 1A' % (sf(vX3), sf(vX3 / 100)))

vX4 = 1 / (0.040 - 0.010)
s(T, 2, 3, 3, r'一名學生畫出凸透鏡的 $\dfrac{1}{v}$ 對 $\dfrac{1}{u}$ 線圖，直線在 $\dfrac{1}{v}$ 軸的截距是 0.040 cm$^{-1}$。求透鏡的焦距，以及物距為 100 cm 時的像距。',
  r'A student plots $\dfrac{1}{v}$ against $\dfrac{1}{u}$ for a convex lens. The intercept of the line on the $\dfrac{1}{v}$-axis is 0.040 cm$^{-1}$. Find the focal length of the lens and the image distance when the object distance is 100 cm.',
  r'$f=\dfrac{1}{0.040}=25$ cm \quad 1A\\ $\dfrac{1}{v}=0.040-0.010=0.030$ cm$^{-1}$ \quad 1M\\ $v=%s$ cm \quad 1A' % sf(vX4),
  r'$f=\dfrac{1}{0.040}=25$ cm \quad 1A\\ $\dfrac{1}{v}=0.040-0.010=0.030$ cm$^{-1}$ \quad 1M\\ $v=%s$ cm \quad 1A' % sf(vX4))

vX5 = lv(1400.0, 35.0)
s(T, 2, 3, 3, r'一部照相機鏡頭的焦距是 35 mm。由拍攝很遠的景物改為拍攝鏡頭前 1.4 m 的一個人時，鏡頭要移離感光元件多少？',
  r'The lens of a camera has a focal length of 35 mm. When changing from photographing a very distant scene to photographing a person 1.4 m in front of the lens, by how much must the lens be moved away from the image sensor?',
  r'遠景：$v=35$ mm \quad 1M\\ $\dfrac{1}{v}=\dfrac{1}{35}-\dfrac{1}{1400}$，$v=%s$ mm \quad 1M\\ 移動 $=%s-35=%s$ mm \quad 1A' % (sf(vX5), sf(vX5), sf(vX5 - 35, 2)),
  r'Distant scene: $v=35$ mm \quad 1M\\ $\dfrac{1}{v}=\dfrac{1}{35}-\dfrac{1}{1400}$, $v=%s$ mm \quad 1M\\ Distance moved $=%s-35=%s$ mm \quad 1A' % (sf(vX5), sf(vX5), sf(vX5 - 35, 2)))

D6, f6x = 160.0, 30.0
dsc6 = math.sqrt(D6 * D6 - 4 * D6 * f6x)
ua6, ub6 = (D6 - dsc6) / 2, (D6 + dsc6) / 2
assert abs(ua6 - 40) < 1e-9 and abs(ub6 - 120) < 1e-9
s(T, 3, 3, 4, r'一個發光物體與一塊屏相距 %d cm，一塊焦距為 %d cm 的凸透鏡在兩者之間移動。求屏上出現清晰的像時，透鏡兩個位置之間的距離。' % (D6, f6x),
  r'An illuminated object and a screen are %d cm apart, and a convex lens of focal length %d cm is moved between them. Find the distance between the two lens positions at which a sharp image appears on the screen.' % (D6, f6x),
  r'$\dfrac{1}{u}+\dfrac{1}{%d-u}=\dfrac{1}{%d}$，$u^2-%du+%d=0$ \quad 1M\\ $u=%s$ cm 或 %s cm \quad 1A\\ 距離 $=%s-%s=%s$ cm \quad 1A' % (D6, f6x, D6, D6 * f6x, sf(ua6, 2), sf(ub6, 3), sf(ub6, 3), sf(ua6, 2), sf(ub6 - ua6, 2)),
  r'$\dfrac{1}{u}+\dfrac{1}{%d-u}=\dfrac{1}{%d}$, $u^2-%du+%d=0$ \quad 1M\\ $u=%s$ cm or %s cm \quad 1A\\ Distance $=%s-%s=%s$ cm \quad 1A' % (D6, f6x, D6, D6 * f6x, sf(ua6, 2), sf(ub6, 3), sf(ub6, 3), sf(ua6, 2), sf(ub6 - ua6, 2)))

fX7 = lf(600.0, 10.2)
s(T, 2, 2, 2, r'一名學生用遠物法量度凸透鏡的焦距。窗在透鏡前 6.0 m，窗的清晰的像在透鏡後 10.2 cm。用透鏡公式求焦距的準確值，並與遠物法的結果比較。',
  r'A student measures the focal length of a convex lens by the distant-object method. The window is 6.0 m in front of the lens and its sharp image is 10.2 cm behind the lens. Use the lens formula to find the exact focal length, and compare it with the result of the distant-object method.',
  r'$\dfrac{1}{f}=\dfrac{1}{600}+\dfrac{1}{10.2}$，$f=%s$ cm \quad 1A\\ 遠物法得 10.2 cm，只比準確值大約 %s cm，是很好的近似 \quad 1' % (sf(fX7), sf(10.2 - fX7, 1)),
  r'$\dfrac{1}{f}=\dfrac{1}{600}+\dfrac{1}{10.2}$, $f=%s$ cm \quad 1A\\ The distant-object method gives 10.2 cm, only about %s cm larger, a good approximation \quad 1' % (sf(fX7), sf(10.2 - fX7, 1)))


# =====================================================================
def _selfcheck():
    from collections import Counter
    for opts, corr, letter in CHECK:
        assert len(opts) == 4 and len(set(opts)) == 4, opts
        assert opts['ABCD'.index(letter)] == corr
    kinds = Counter((q['topic'], q['kind']) for q in Q)
    want = {('eye', 'MC'): 33, ('eye', 'SQ'): 20, ('eye', 'S'): 13, ('exp', 'MC'): 17, ('exp', 'SQ'): 10, ('exp', 'S'): 7}
    assert dict(kinds) == want, kinds
    assert len(Q) == 100
    diff = Counter(q['diff'] for q in Q)
    assert 25 <= diff[1] <= 35 and 45 <= diff[2] <= 55 and 15 <= diff[3] <= 25, diff
    ans = Counter(q['answer'] for q in Q if q['kind'] == 'MC')
    assert max(ans.values()) - min(ans.values()) <= 3, ans
    for q in Q:
        if q['kind'] == 'SQ':
            assert 2 <= sum(p['marks'] for p in q['parts']) <= 8 and 2 <= len(q['parts']) <= 4, q['zh'][:30]
        if q['kind'] == 'S':
            assert 2 <= q['marks'] <= 3
        txt = repr(q)
        assert '<br' not in txt and '上題' not in txt
    nfig = sum(1 for q in Q if (q.get('fig') or q.get('fig_zh') or any(p.get('fig') or p.get('fig_zh') for p in q.get('parts', []))))
    nsqfig = sum(1 for q in Q if q['kind'] == 'SQ' and (q.get('fig') or q.get('fig_zh')))
    return diff, ans, nfig, nsqfig


_DIFF, _ANS, _NFIG, _NSQFIG = _selfcheck()
if __name__ == '__main__':
    print('題數', len(Q), '難度', dict(_DIFF), 'MC 答案', dict(_ANS), '有圖題', _NFIG, 'SQ 有圖', _NSQFIG)
