# C2 新題 批次 C2-b5：臨界角（計算、比較兩介質臨界角）及全內反射的應用
import math
from decimal import Decimal, ROUND_HALF_UP
import sys as _sys, os as _os; _sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
from figlib import thermometer, bulb

TOPICS = {
    'crit': {'zh': '臨界角', 'en': 'Critical angle'},
    'app': {'zh': '全內反射的應用', 'en': 'Applications of total internal reflection'},
}


# ---------------- 數字格式 ----------------
def sf(x, n=3):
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


def d1(x):
    """角度：一位小數（四捨五入）。"""
    return str(Decimal(repr(float('%.12g' % x))).quantize(Decimal('0.1'), rounding=ROUND_HALF_UP))


def dg(x):
    return d1(x) + r'$^\circ$'


def sci(x, n=3):
    e = math.floor(math.log10(abs(x)))
    m = float(sf(x / 10 ** e, n))
    if m >= 10:
        e += 1
        m = float(sf(x / 10 ** e, n))
    return r'%s\times10^{%d}' % ('%.*f' % (n - 1, m), e)


def sind(x):
    return math.sin(math.radians(x))


def cosd(x):
    return math.cos(math.radians(x))


def tand(x):
    return math.tan(math.radians(x))


def asind(x):
    return math.degrees(math.asin(x))


def acosd(x):
    return math.degrees(math.acos(x))


def atand(x):
    return math.degrees(math.atan(x))


c0 = 3.0e8

# ---------------- 圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round]'
END = r'\end{tikzpicture}'
LAB = {
    'zh': {'glass': '玻璃', 'air': '空氣', 'water': '水', 'normal': '法線', 'core': '纖芯', 'clad': '包層',
           'plastic': '塑膠', 'liquid': '液體', 'eye': '眼睛', 'obj': '物體', 'finger': '濕手指', 'lamp': '燈',
           'disc': '不透光圓片', 'diamond': '寶石', 'prism': '玻璃稜鏡', 'notscale': '（不按比例）', 'fish': '魚的眼睛',
           'gem': '寶石樣本', 'hemi': '玻璃半球', 'oil': '油'},
    'en': {'glass': 'glass', 'air': 'air', 'water': 'water', 'normal': 'normal', 'core': 'core', 'clad': 'cladding',
           'plastic': 'plastic', 'liquid': 'liquid', 'eye': 'eye', 'obj': 'object', 'finger': 'wet finger', 'lamp': 'lamp',
           'disc': 'opaque disc', 'diamond': 'gem', 'prism': 'glass prism', 'notscale': '(not to scale)', 'fish': 'eye of fish',
           'gem': 'gem sample', 'hemi': 'glass hemisphere', 'oil': 'oil'},
}


def P2(a, r, cx=0.0, cy=0.0):
    return (cx + r * cosd(a), cy + r * sind(a))


def ray(x1, y1, x2, y2, opt='thick'):
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    return (r'\draw[%s,-{Stealth[length=2.4mm]}] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, x1, y1, mx, my) +
            r'\draw[%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, mx, my, x2, y2))


def arc(cx, cy, a1, a2, r, lab=None, lr=None, fs=''):
    s = r'\draw (%.3f,%.3f) arc[start angle=%.3f,end angle=%.3f,radius=%.3f];' % (cx + r * cosd(a1), cy + r * sind(a1), a1, a2, r)
    if lab:
        am = (a1 + a2) / 2
        lr = lr or r + 0.38
        s += r'\node[inner sep=1pt%s] at (%.3f,%.3f) {%s};' % (fs, cx + lr * cosd(am), cy + lr * sind(am), lab)
    return s


def dimh(x1, x2, y, lab, pos='below'):
    return (r'\draw[{Stealth[length=1.8mm]}-{Stealth[length=1.8mm]}] (%.3f,%.3f) -- (%.3f,%.3f) node[midway,%s,inner sep=2pt] {%s};' % (x1, y, x2, y, pos, lab))


def dimv(x, y1, y2, lab=None, pos='right'):
    s = r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (%.3f,%.3f) -- (%.3f,%.3f)' % (x, y1, x, y2)
    if lab:
        s += r' node[midway,%s,inner sep=2pt] {%s}' % (pos, lab)
    return s + ';'


def semi(L, i, r=None, refl=True, ilab=None, rlab=None, reflab=None, med=None, air=None, graze=False, both=None):
    """半圓形透明塊（俯視），平面在 x=0，O 為圓心。光線沿半徑射向 O，入射角 i。
    r：折射角（None 不畫折射光線）；graze：折射光線沿平面；both：標示入射光線與反射光線的夾角。"""
    t = LAB[L]
    R = 2.2
    b = PIC
    b += r'\draw[thick,fill=gray!12] (0,%.2f) arc[start angle=90,end angle=270,radius=%.2f] -- cycle;' % (R, R)
    b += r'\draw[dashed] (%.2f,0) -- (2.6,0); \node[right,font=\footnotesize] at (2.6,0) {%s};' % (-R - 0.5, t['normal'])
    sx, sy = P2(180 + i, R + 1.1)
    b += ray(sx, sy, 0, 0)
    if refl:
        ex, ey = P2(180 - i, R + 0.9)
        b += ray(0, 0, ex, ey, 'thick' if refl is True else refl)
    if r is not None:
        ex, ey = P2(r, 2.5)
        b += ray(0, 0, ex, ey)
    if graze:
        b += ray(0.04, 0, 0.04, 2.6)
    b += r'\fill (0,0) circle (1.3pt); \node[below right,inner sep=2pt] at (0,0) {O};'
    if ilab:
        b += arc(0, 0, 180, 180 + i, 0.75, ilab, 1.2, ',fill=gray!12')
    if reflab:
        b += arc(0, 0, 180 - i, 180, 0.95, reflab, 1.35)
    if both:
        b += arc(0, 0, 180 - i, 180 + i, 0.6, both, 1.2, ',fill=gray!12')
    if rlab and r is not None:
        b += arc(0, 0, 0, r, 0.75, rlab)
    b += r'\node at (-0.6,%.2f) {%s};' % (-1.72 if i < 60 else 1.72, med or t['glass'])
    b += r'\node at (1.6,-1.3) {%s};' % (air or t['air'])
    return b + END


def fibre(L, ang, n1=None, n2=None, hits=4, lab_i=None, lab_ax=None, leak=None, Lx=8.6):
    """直光纖（側視）：纖芯 |y|<0.6，包層 0.6<|y|<1.0。光線與軸成 ang 角，由 (0.3,0) 開始。
    lab_i：第一個反射點的入射角標籤；lab_ax：光線與軸的夾角標籤；leak：在第一點畫折射入包層的角度。"""
    t = LAB[L]
    h, H = 0.6, 1.0
    b = PIC
    b += r'\fill[gray!25] (0,%.2f) rectangle (%.2f,%.2f) (0,%.2f) rectangle (%.2f,%.2f);' % (h, Lx, H, -H, Lx, -h)
    b += r'\fill[gray!8] (0,%.2f) rectangle (%.2f,%.2f);' % (-h, Lx, h)
    b += r'\draw (0,%.2f) -- (%.2f,%.2f) (0,%.2f) -- (%.2f,%.2f);' % (h, Lx, h, -h, Lx, -h)
    b += r'\draw[thick] (0,%.2f) -- (%.2f,%.2f) (0,%.2f) -- (%.2f,%.2f);' % (H, Lx, H, -H, Lx, -H)
    x, y, sgn = 0.3, 0.0, 1
    pts = [(x, y)]
    dx = 2 * h / tand(ang)
    x1 = x + h / tand(ang)
    pts.append((x1, h))
    k = 1
    while len(pts) < hits + 1 and pts[-1][0] + dx < Lx - 0.2:
        k = -k
        pts.append((pts[-1][0] + dx, k * h))
    if leak is not None:
        pts = pts[:2]
    for (a1, b1), (a2, b2) in zip(pts, pts[1:]):
        b += ray(a1, b1, a2, b2)
    if leak is None and pts[-1][0] < Lx - 0.3:
        lx, ly = pts[-1]
        sg = -1 if ly > 0 else 1
        ex = min(Lx - 0.1, lx + (h / tand(ang)) * 0.9)
        b += ray(lx, ly, ex, ly + sg * (ex - lx) * tand(ang))
    px, py = pts[1]
    if lab_i:
        b += r'\draw[dashed] (%.3f,%.3f) -- (%.3f,%.3f);' % (px, py - 1.1, px, py + 0.5)
        b += arc(px, py, 180 + ang, 270, 0.6, lab_i, 0.95, ',fill=gray!8')
    if leak is not None:
        ex, ey = px + 0.9 * sind(leak), py + 0.9 * cosd(leak)
        b += ray(px, py, ex, ey)
        ex2, ey2 = px + 1.6 / tand(ang) * 0.7, py - 1.6 * 0.7 * 0.6
        b += ray(px, py, px + 0.7 * h / tand(ang), py - 0.7 * h, 'thick,dashed')
    if lab_ax:
        b += r'\draw[dotted] (0.3,0) -- (%.2f,0);' % (Lx - 0.2)
        b += arc(0.3, 0, 0, ang, 0.9, lab_ax, 1.3, ',fill=gray!8')
    if n1:
        b += r'\node[fill=gray!8,inner sep=1.5pt] at (%.2f,-0.32) {%s %s};' % (Lx - 1.5, t['core'], n1)
    if n2:
        b += r'\node[inner sep=1pt] at (%.2f,%.2f) {%s %s};' % (Lx - 1.5, (h + H) / 2, t['clad'], n2)
        b += r'\node[inner sep=1pt] at (%.2f,%.2f) {%s};' % (Lx - 1.5, -(h + H) / 2, t['clad'])
    return b + END


def fibre_end(L, i, n1, n2, r, ilab, show_inner=None, Lx=7.0):
    """光纖左端（側視）：空氣中的光線以入射角 i 射到端面中心，折射角 r。show_inner：在纖芯–包層界面的入射角標籤。"""
    t = LAB[L]
    h, H = 0.7, 1.1
    b = PIC
    b += r'\fill[gray!25] (0,%.2f) rectangle (%.2f,%.2f) (0,%.2f) rectangle (%.2f,%.2f);' % (h, Lx, H, -H, Lx, -h)
    b += r'\fill[gray!8] (0,%.2f) rectangle (%.2f,%.2f);' % (-h, Lx, h)
    b += r'\draw (0,%.2f) -- (%.2f,%.2f) (0,%.2f) -- (%.2f,%.2f);' % (h, Lx, h, -h, Lx, -h)
    b += r'\draw[thick] (0,%.2f) -- (%.2f,%.2f) (0,%.2f) -- (%.2f,%.2f) (0,%.2f) -- (0,%.2f);' % (H, Lx, H, -H, Lx, -H, -H, H)
    b += r'\draw[dashed] (-2.4,0) -- (1.0,0);'
    sx, sy = P2(180 + i, 2.3)
    b += ray(sx, sy, 0, 0)
    x1 = h / tand(r)
    b += ray(0, 0, x1, h)
    x2 = x1 + 0.8 * x1
    b += ray(x1, h, x2, h - 0.8 * h * 2)
    b += arc(0, 0, 180, 180 + i, 0.8, ilab)
    if show_inner:
        b += r'\draw[dashed] (%.3f,%.3f) -- (%.3f,%.3f);' % (x1, h + 0.35, x1, -0.3)
        b += arc(x1, h, 180 + r, 270, 0.55, show_inner, 0.9, ',fill=gray!8')
    b += r'\node[left] at (-0.2,1.2) {%s};' % t['air']
    b += r'\node[fill=gray!8,inner sep=1.5pt] at (%.2f,-0.35) {%s %s};' % (Lx - 1.3, t['core'], n1)
    b += r'\node[inner sep=1pt] at (%.2f,%.2f) {%s %s};' % (Lx - 1.3, (h + H) / 2, t['clad'], n2)
    return b + END


def periscope(L, lab45=None):
    t = LAB[L]
    b = PIC
    b += r'\draw[thick,fill=gray!12] (0,3.6) -- (0,2.4) -- (1.2,2.4) -- cycle;'
    b += r'\draw[thick,fill=gray!12] (0,0.6) -- (1.2,0.6) -- (1.2,-0.6) -- cycle;'
    b += ray(-1.9, 3.0, 0.6, 3.0) + ray(0.6, 3.0, 0.6, 0.0) + ray(0.6, 0.0, 2.9, 0.0)
    b += r'\node[left] at (-1.9,3.0) {%s};' % t['obj']
    b += r'\node[right] at (2.9,0.0) {%s};' % t['eye']
    b += r'\draw[dashed] (0.6,3.0) -- ++(0.55,0.55) (0.6,3.0) -- ++(-0.45,-0.45);'
    if lab45:
        b += arc(0.6, 3.0, 180, 225, 0.4, lab45, 0.95)
    b += r'\node at (0.98,3.08) {P}; \node at (0.3,-0.32) {Q};'
    b += r'\node[right,font=\footnotesize] at (1.3,2.5) {%s};' % t['prism']
    return b + END


def prism_base(L, lowlab, lowfill='white', i_lab=r'45$^\circ$'):
    """直角等腰稜鏡，斜面在下面；光線垂直射入左面，在斜面上的 X 點反射，由右面射出。斜面下是 lowlab。"""
    t = LAB[L]
    b = PIC
    b += r'\fill[%s] (-0.6,-0.9) rectangle (3.6,0);' % lowfill
    b += r'\draw[gray] (-0.6,-0.9) rectangle (3.6,0);'
    b += r'\node at (3.0,-0.45) {%s};' % lowlab
    b += r'\draw[thick,fill=gray!12] (0,0) -- (3,0) -- (1.5,1.5) -- cycle;'
    b += ray(-0.3, 1.5, 1.2, 0) + ray(1.2, 0, 2.2, 1.0)
    b += ray(2.2, 1.0, 3.0, 1.8)
    b += r'\draw[dashed] (1.2,0) -- (1.2,1.1);'
    b += arc(1.2, 0, 90, 135, 0.35, i_lab, 0.66, ',font=\\footnotesize')
    b += r'\node[below,fill=%s,inner sep=1pt] at (1.2,-0.05) {X};' % lowfill
    b += r'\node[font=\footnotesize] at (1.5,1.85) {%s};' % t['prism']
    return b + END


def isect(p, d, a, bb):
    """射線 p+t d 與線段 a-bb 的交點（t>1e-6）。"""
    ex, ey = bb[0] - a[0], bb[1] - a[1]
    den = d[0] * (-ey) - d[1] * (-ex)
    if abs(den) < 1e-12:
        return None
    rx, ry = a[0] - p[0], a[1] - p[1]
    tt = (rx * (-ey) - ry * (-ex)) / den
    u = (d[0] * ry - d[1] * rx) / den
    if tt > 1e-6 and -1e-9 <= u <= 1 + 1e-9:
        return tt
    return None


def gem(L, alpha=40.0, W=2.4, n=2.42, glab=None, ilabs=None, x0=1.3):
    """寶石切面（簡化）：頂面水平，底部兩斜面與水平成 alpha 角。光線垂直射入頂面，在右斜面 P、左斜面 Q 反射，由頂面射出。"""
    t = LAB[L]
    h = W * tand(alpha)
    A, B_, C_ = (-W, 0.0), (W, 0.0), (0.0, -h)
    b = PIC
    b += r'\draw[thick,fill=gray!12] (%.3f,0) -- (%.3f,0) -- (0,%.3f) -- cycle;' % (-W, W, -h)
    P1 = (x0, -h * (1 - x0 / W))
    a1 = 2 * alpha + 90  # 第一次反射後方向
    d1_ = (cosd(a1), sind(a1))
    tt = isect(P1, d1_, C_, A)
    P2_ = (P1[0] + tt * d1_[0], P1[1] + tt * d1_[1])
    # 左斜面方向角 180-alpha（由 C 到 A），反射
    phi = 180 - alpha
    a2 = 2 * phi - a1
    d2_ = (cosd(a2), sind(a2))
    tt = isect(P2_, d2_, A, B_)
    P3 = (P2_[0] + tt * d2_[0], P2_[1] + tt * d2_[1])
    inc3 = a2 - 90
    r3 = asind(min(1.0, n * sind(abs(inc3))))
    out = 90 + (r3 if inc3 > 0 else -r3)
    b += ray(x0, 1.3, x0, 0) + ray(x0, 0, P1[0], P1[1])
    b += ray(P1[0], P1[1], P2_[0], P2_[1]) + ray(P2_[0], P2_[1], P3[0], P3[1])
    b += ray(P3[0], P3[1], P3[0] + 1.3 * cosd(out), P3[1] + 1.3 * sind(out))
    i1_ = 90 + alpha  # 右斜面向內法線
    i2_ = 90 - alpha  # 左斜面向內法線
    b += r'\draw[dashed] (%.3f,%.3f) -- (%.3f,%.3f);' % (P1[0] - 0.4 * cosd(i1_), P1[1] - 0.4 * sind(i1_), P1[0] + 0.9 * cosd(i1_), P1[1] + 0.9 * sind(i1_))
    b += r'\draw[dashed] (%.3f,%.3f) -- (%.3f,%.3f);' % (P2_[0] - 0.4 * cosd(i2_), P2_[1] - 0.4 * sind(i2_), P2_[0] + 0.9 * cosd(i2_), P2_[1] + 0.9 * sind(i2_))
    if ilabs:
        b += arc(P1[0], P1[1], 90, i1_, 0.45, ilabs[0], 0.78, ',fill=gray!12,font=\\footnotesize')
        b += arc(P2_[0], P2_[1], a1 - 180, i2_, 0.4, ilabs[1], 0.72, ',fill=gray!12,font=\\footnotesize')
    b += r'\node[right,inner sep=2pt] at (%.3f,%.3f) {P};' % (P1[0] + 0.05, P1[1] - 0.1)
    b += r'\node[left,inner sep=2pt] at (%.3f,%.3f) {Q};' % (P2_[0] - 0.02, P2_[1] - 0.32)
    b += r'\node[below] at (0,%.3f) {%s};' % (-h - 0.05, glab or t['diamond'])
    return b + END


def cube(L, i, n, ilab=r'$50^\circ$', slab=r'$\theta$', S=3.0, x0=1.8):
    """正方形玻璃塊，光線由空氣以入射角 i 射到頂面，射到右面時入射角 θ。"""
    t = LAB[L]
    r = asind(sind(i) / n)
    b = PIC
    b += r'\draw[thick,fill=gray!12] (0,0) rectangle (%.2f,%.2f);' % (S, S)
    sx, sy = x0 - 1.4 * tand(i), S + 1.4
    b += ray(sx, sy, x0, S)
    drop = (S - x0) / tand(r)
    yb = S - drop
    b += ray(x0, S, S, yb)
    # 反射後
    b += ray(S, yb, S - yb * tand(r), 0)
    b += r'\draw[dashed] (%.2f,%.2f) -- (%.2f,%.2f);' % (x0, S + 1.0, x0, S - 1.0)
    b += r'\draw[dashed] (%.2f,%.3f) -- (%.2f,%.3f);' % (S - 1.0, yb, S + 0.9, yb)
    b += arc(x0, S, 90, 90 + i, 0.6, ilab, 0.98)
    b += arc(S, yb, 90 + r, 180, 0.55, slab, 0.85, ',fill=gray!12')
    b += r'\node at (0.7,0.45) {%s};' % t['glass']
    b += r'\node at (%.2f,%.2f) {%s};' % (S + 0.6, S + 0.5, t['air'])
    b += r'\node[above right,inner sep=1pt] at (%.2f,%.2f) {P};' % (x0, S)
    b += r'\node[right,inner sep=2pt] at (%.2f,%.3f) {Q};' % (S, yb + 0.22)
    return b + END


def pool(L, depth_lab, disc_lab, C=47.0, D=2.0):
    """液體缸：燈在缸底，液面浮着不透光圓片剛好遮住燈。"""
    t = LAB[L]
    R = D * tand(C)
    W = R + 1.6
    b = PIC
    b += r'\fill[gray!12] (%.2f,0) rectangle (%.2f,%.2f);' % (-W, W, D)
    b += r'\draw[thick] (%.2f,%.2f) -- (%.2f,0) -- (%.2f,0) -- (%.2f,%.2f);' % (-W, D + 0.4, -W, W, W, D + 0.4)
    b += r'\draw (%.2f,%.2f) -- (%.2f,%.2f);' % (-W, D, W, D)
    b += r'\draw[line width=2.5pt] (%.3f,%.2f) -- (%.3f,%.2f);' % (-R, D + 0.03, R, D + 0.03)
    b += bulb(0, 0.45, 0.5)
    b += ray(0, 0.45, R, D) + ray(0, 0.45, -R, D)
    b += ray(R, D, R + 1.3, D + 0.02)
    b += r'\draw[dashed] (%.3f,%.2f) -- (%.3f,%.2f);' % (R, D - 0.9, R, D + 0.8)
    b += arc(R, D, 270 - C, 270, 0.6, r'$C$', 0.9, ',fill=gray!12')
    b += r'\draw[gray] (0,%.2f) -- (0,%.2f) (%.3f,%.2f) -- (%.3f,%.2f);' % (D + 0.08, D + 0.6, R, D + 0.08, R, D + 0.6)
    b += dimh(0, R, D + 0.45, disc_lab, 'above')
    b += r'\node[above,font=\footnotesize] at (%.3f,%.2f) {%s};' % (-R / 2, D + 0.05, t['disc'])
    b += dimv(-W + 0.4, 0.45, D, depth_lab)
    b += r'\draw[gray] (%.2f,0.45) -- (-0.35,0.45);' % (-W + 0.25)
    b += r'\node[right,font=\footnotesize] at (0.3,0.25) {%s};' % t['lamp']
    b += r'\node at (%.2f,1.0) {%s};' % (W - 0.8, t['liquid'])
    return b + END


def fishwin(L, C, D=1.8, dlab=None):
    """魚在水面下：所有來自水面上的光，都在半角 C 的錐體內到達眼睛。"""
    t = LAB[L]
    R = D * tand(C)
    W = R + 1.7
    b = PIC
    b += r'\fill[gray!12] (%.2f,%.2f) rectangle (%.2f,%.2f);' % (-W, -0.6, W, D)
    b += r'\draw[thick] (%.2f,%.2f) -- (%.2f,%.2f);' % (-W, D, W, D)
    E = (0, 0)
    b += r'\fill (0,0) circle (2pt); \node[below,inner sep=3pt] at (0,0) {%s};' % t['fish']
    for s_ in (1, -1):
        b += ray(s_ * (R + 1.5), D + 0.02, s_ * R, D)
        b += ray(s_ * R, D, 0, 0)
    b += ray(-0.9, D + 1.1, -0.9 * 0.0 - 0.9 + 0.9 * 1.1 * 0.0, D, 'thick') if False else ''
    b += r'\draw[dashed] (0,0) -- (0,%.2f);' % (D + 0.9)
    b += arc(0, 0, 90, 90 - C, 0.9, r'$C$', 1.25, ',fill=gray!12')
    b += r'\draw[dashed] (%.3f,%.2f) -- (%.3f,%.2f);' % (R, D - 0.6, R, D + 0.7)
    if dlab:
        b += dimv(-W + 0.4, 0, D, dlab)
        b += r'\draw[gray] (%.2f,0) -- (-0.15,0);' % (-W + 0.25)
    b += r'\node at (%.2f,%.2f) {%s};' % (W - 0.6, D + 0.5, t['air'])
    b += r'\node at (%.2f,-0.3) {%s};' % (W - 0.6, t['water'])
    return b + END


def plate(L, i, lab=r'$60^\circ$'):
    """觸控屏玻璃板：光線在板內以入射角 i 來回全內反射；濕手指按在頂面 Y 點。"""
    t = LAB[L]
    T_ = 0.8
    adv = T_ * tand(i)
    b = PIC
    Lx = 0.3 + 4 * adv + 0.6
    b += r'\draw[thick,fill=gray!12] (0,0) rectangle (%.2f,%.2f);' % (Lx, T_)
    pts = [(0.3, 0.0)]
    for k in range(1, 5):
        pts.append((0.3 + k * adv, T_ if k % 2 else 0.0))
    for (a1, b1), (a2, b2) in zip(pts[:3], pts[1:4]):
        b += ray(a1, b1, a2, b2)
    xX = pts[1][0]
    b += r'\draw[dashed] (%.3f,%.2f) -- (%.3f,%.2f);' % (xX, T_ + 0.4, xX, -0.2)
    b += arc(xX, T_, 270 - i, 270, 0.45, lab, 0.75, ',fill=gray!12')
    b += r'\node[above,inner sep=2pt] at (%.3f,%.2f) {X};' % (xX - 0.25, T_)
    xY = pts[3][0]
    b += r'\draw[fill=white] (%.3f,%.2f) .. controls (%.3f,%.2f) and (%.3f,%.2f) .. (%.3f,%.2f) -- (%.3f,%.2f) .. controls (%.3f,%.2f) and (%.3f,%.2f) .. (%.3f,%.2f);' % (
        xY - 0.5, T_ + 1.3, xY - 0.55, T_ + 0.15, xY - 0.3, T_ + 0.02, xY, T_ + 0.02, xY, T_ + 0.02, xY + 0.3, T_ + 0.02, xY + 0.55, T_ + 0.15, xY + 0.5, T_ + 1.3)
    b += r'\node[right] at (%.3f,%.2f) {%s};' % (xY + 0.55, T_ + 0.9, t['finger'])
    b += r'\node[below,inner sep=2pt] at (%.3f,%.2f) {Y};' % (xY, T_ - 0.02)
    b += r'\node[below] at (%.3f,0) {%s};' % (Lx / 2 + 0.9, t['glass'] + ' $n=1.50$')
    b += r'\node at (%.2f,%.2f) {%s};' % (0.6, T_ + 0.4, t['air'])
    return b + END


def layers(L, th, lab=r'$\theta$', ng='1.50', nw='1.33'):
    """玻璃塊上有一層水，水面上是空氣。玻璃內光線以入射角 θ 射到玻璃–水界面。"""
    t = LAB[L]
    b = PIC
    b += r'\fill[gray!25] (0,0) rectangle (6,1.6); \fill[gray!8] (0,1.6) rectangle (6,2.6);'
    b += r'\draw (0,1.6) -- (6,1.6); \draw (0,2.6) -- (6,2.6); \draw (0,0) -- (6,0);'
    X = 2.6
    b += ray(X - 1.6 * tand(th), 0, X, 1.6)
    b += r'\draw[dashed] (%.2f,0.6) -- (%.2f,2.4);' % (X, X)
    b += arc(X, 1.6, 270 - th, 270, 0.55, lab, 0.9, ',fill=gray!25')
    b += r'\node[above left,inner sep=1pt] at (%.2f,1.6) {P};' % (X - 0.05)
    b += r'\node[right] at (6.1,0.8) {%s $n=%s$};' % (t['glass'], ng)
    b += r'\node[right] at (6.1,2.1) {%s $n=%s$};' % (t['water'], nw)
    b += r'\node[right] at (6.1,3.0) {%s};' % t['air']
    return b + END


def hemi(L, C, glab, hlab):
    """折射計：玻璃半球（平面向上），寶石樣本放在平面上；光線沿半徑射向 O，入射角 C 時折射光線沿界面。"""
    t = LAB[L]
    R = 2.2
    b = PIC
    b += r'\draw[thick,fill=gray!12] (%.2f,0) arc[start angle=180,end angle=360,radius=%.2f] -- cycle;' % (-R, R)
    b += r'\draw[thick,fill=gray!35] (-1.2,0) rectangle (1.2,0.55);'
    b += r'\node at (0,0.85) {%s};' % glab
    sx, sy = P2(270 - C, R + 1.0)
    b += ray(sx, sy, 0, 0)
    ex, ey = P2(270 + C, R + 0.9)
    b += ray(0, 0, ex, ey)
    b += ray(0, 0.03, 1.15, 0.03)
    b += r'\draw[dashed] (0,%.2f) -- (0,0);' % (-R + 0.3)
    b += arc(0, 0, 270 - C, 270, 0.8, r'$\theta$', 1.15)
    b += r'\node[inner sep=1pt] at (-0.22,0.2) {O};'
    b += r'\node at (0,%.2f) {%s};' % (-R - 0.35, hlab)
    return b + END


def sensor(L, i=60.0, lowlab=None):
    """感應器：玻璃稜鏡，光線在底面 X 點的入射角 i；底面下是待測液體。"""
    t = LAB[L]
    b = PIC
    b += r'\fill[gray!8] (-0.6,-0.9) rectangle (4.6,0); \draw[gray] (-0.6,-0.9) rectangle (4.6,0);'
    b += r'\node at (3.6,-0.45) {%s};' % (lowlab or t['liquid'])
    # 等腰梯形稜鏡
    b += r'\draw[thick,fill=gray!12] (0,0) -- (4,0) -- (3.1,1.56) -- (0.9,1.56) -- cycle;'
    X = 2.0
    d = 1.2
    sx, sy = X - d * sind(i), d * cosd(i)
    b += ray(sx - 1.0 * sind(i), sy + 1.0 * cosd(i), X, 0)
    ex, ey = X + d * sind(i), d * cosd(i)
    b += ray(X, 0, ex + 1.0 * sind(i), ey + 1.0 * cosd(i))
    b += r'\draw[dashed] (%.2f,0) -- (%.2f,1.3);' % (X, X)
    b += arc(X, 0, 90, 90 + i, 0.55, r'%s$^\circ$' % ('%g' % i), 0.95)
    b += r'\node[below,fill=gray!8,inner sep=1pt] at (%.2f,-0.05) {X};' % X
    b += r'\node[font=\footnotesize,above] at (2.0,1.56) {%s};' % (t['prism'])
    b += r'\node[left,font=\footnotesize] at (%.2f,%.2f) {LED};' % (sx - 1.0 * sind(i), sy + 1.0 * cosd(i))
    b += r'\node[right,font=\footnotesize] at (%.2f,%.2f) {%s};' % (ex + 1.0 * sind(i), ey + 1.0 * cosd(i), '光感應器' if L == 'zh' else 'light sensor')
    return b + END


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


def grid_graph(nx, ny, xper, yper, xlab, ylab, pts=(), lines=(), xfmt='%.1f', yfmt='%.1f'):
    """方格紙：1 cm 大格、0.2 cm 小格（正方形）。"""
    b = r'\begin{tikzpicture}[font=\small]'
    b += r'\draw[step=0.2,gray!35,very thin] (0,0) grid (%d,%d);' % (nx, ny)
    b += r'\draw[step=1,gray!80,thin] (0,0) grid (%d,%d);' % (nx, ny)
    b += r'\draw[thick,-{Stealth[length=2mm]}] (0,0) -- (%.1f,0); \draw[thick,-{Stealth[length=2mm]}] (0,0) -- (0,%.1f);' % (nx + 0.6, ny + 0.6)
    for i in range(0, nx + 1):
        b += r'\draw (%d,0) -- (%d,-0.1) node[below,font=\scriptsize] {%s};' % (i, i, xfmt % (i * xper))
    for j in range(1, ny + 1):
        b += r'\draw (0,%d) -- (-0.1,%d) node[left,font=\scriptsize] {%s};' % (j, j, yfmt % (j * yper))
    b += r'\node[below] at (%.1f,-0.55) {%s};' % (nx / 2, xlab)
    b += r'\node[above right] at (0,%.1f) {%s};' % (ny + 0.6, ylab)
    for x, y in pts:
        X, Y = x / xper, y / yper
        b += r'\draw[thick] (%.3f,%.3f) -- ++(0.12,0.12) (%.3f,%.3f) -- ++(-0.12,0.12) (%.3f,%.3f) -- ++(0.12,-0.12) (%.3f,%.3f) -- ++(-0.12,-0.12);' % ((X, Y) * 4)
    for (x1, y1), (x2, y2) in lines:
        b += r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (x1 / xper, y1 / yper, x2 / xper, y2 / yper)
    return b + r'\end{tikzpicture}'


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


def sts(ans, others):
    return st(ans), [st(o) for o in others]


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

# === QUESTIONS ===
# =====================================================================
# crit 臨界角：MC 33
# =====================================================================
T = 'crit'

# crit-MC1 易：由 n 求 C（熔融石英）
n = 1.46
C = asind(1 / n)
Q.append(mc(T, 1,
    r'熔融石英的折射率為 1.46。熔融石英–空氣界面的臨界角是多少？',
    r'The refractive index of fused silica is 1.46. What is the critical angle of the fused silica–air boundary?',
    dg(C), [dg(acosd(1 / n)), dg(atand(1 / n)), dg(atand(n))], 'A',
    r'$\sin C=\dfrac{1}{n}=\dfrac{1}{1.46}$，$C=%s^\circ$。B：用了 $\cos C=\dfrac{1}{n}$；C：用了 $\tan C=\dfrac{1}{n}$；D：用了 $\tan C=n$。' % d1(C),
    r'$\sin C=\dfrac{1}{n}=\dfrac{1}{1.46}$, $C=%s^\circ$. B: $\cos C=\dfrac{1}{n}$ used; C: $\tan C=\dfrac{1}{n}$ used; D: $\tan C=n$ used.' % d1(C)))

# crit-MC2 易：由 C 求 n（弧度模式陷阱）
C = 47.0
n = 1 / sind(C)
Q.append(mc(T, 1,
    r'某種透明液體與空氣界面的臨界角為 $%s^\circ$。這種液體的折射率是多少？' % d1(C),
    r'The critical angle of the boundary between a transparent liquid and air is $%s^\circ$. What is the refractive index of the liquid?' % d1(C),
    sf(n), [sf(sind(C)), sf(1 / cosd(C)), sf(1 / math.sin(C))], 'B',
    r'$n=\dfrac{1}{\sin C}=\dfrac{1}{\sin%s^\circ}=%s$。A：只計了 $\sin%s^\circ$（折射率不可能小於 1）；C：用了 $\dfrac{1}{\cos C}$；D：計算機設定為弧度模式。' % (d1(C), sf(n), d1(C)),
    r'$n=\dfrac{1}{\sin C}=\dfrac{1}{\sin%s^\circ}=%s$. A: only $\sin%s^\circ$ found (a refractive index cannot be less than 1); C: $\dfrac{1}{\cos C}$ used; D: the calculator was in radian mode.' % (d1(C), sf(n), d1(C))))

# crit-MC3 易：哪一種物料臨界角最大
mats = [('冰', 'ice', 1.31), ('亞克力', 'acrylic', 1.49), ('藍寶石', 'sapphire', 1.77), ('金紅石', 'rutile', 2.61)]
Q.append(mc(T, 1,
    r'四種透明物料的折射率如下：冰 1.31、亞克力 1.49、藍寶石 1.77、金紅石 2.61。哪一種物料與空氣界面的臨界角最大？',
    r'The refractive indices of four transparent materials are: ice 1.31, acrylic 1.49, sapphire 1.77, rutile 2.61. Which material has the largest critical angle with air?',
    ('冰', 'Ice'), [('亞克力', 'Acrylic'), ('藍寶石', 'Sapphire'), ('金紅石', 'Rutile')], 'A',
    r'$\sin C=\dfrac{1}{n}$，$n$ 愈小，$C$ 愈大。冰的 $n$ 最小，$C=%s^\circ$；金紅石的 $n$ 最大，$C$ 最小（$%s^\circ$）。選 D 是把 $n$ 與 $C$ 的關係弄反。' % (d1(asind(1 / 1.31)), d1(asind(1 / 2.61))),
    r'$\sin C=\dfrac{1}{n}$: the smaller $n$, the larger $C$. Ice has the smallest $n$, $C=%s^\circ$; rutile has the largest $n$ and the smallest $C$ ($%s^\circ$). Choosing D reverses the relation between $n$ and $C$.' % (d1(asind(1 / 1.31)), d1(asind(1 / 2.61)))))

# crit-MC4 易：n 增大時 C 的變化（概念）
Q.append(mc(T, 1,
    r'一種透明物料放在空氣中。若改用折射率較大的物料，物料–空氣界面的臨界角會怎樣改變？光線在物料內是否較易發生全內反射？',
    r'A transparent material is placed in air. If a material of larger refractive index is used instead, how does the critical angle of the material–air boundary change? Is total internal reflection more likely to occur for light inside the material?',
    ('臨界角變小；較易發生全內反射', 'The critical angle decreases; total internal reflection is more likely'),
    [('臨界角變大；較易發生全內反射', 'The critical angle increases; total internal reflection is more likely'),
     ('臨界角變大；較難發生全內反射', 'The critical angle increases; total internal reflection is less likely'),
     ('臨界角不變；臨界角只取決於空氣', 'The critical angle is unchanged; it depends only on the air')], 'C',
    r'$\sin C=\dfrac{1}{n}$，$n$ 增大則 $C$ 減小。入射角只要大於較小的 $C$ 便會全內反射，所以較易發生。A、B：把 $n$ 與 $C$ 的關係弄反；D：臨界角取決於兩種介質的折射率。',
    r'$\sin C=\dfrac{1}{n}$: as $n$ increases, $C$ decreases. The angle of incidence only needs to exceed a smaller $C$, so total internal reflection is more likely. A, B: relation between $n$ and $C$ reversed; D: the critical angle depends on the refractive indices of both media.'))

# crit-MC5 中：玻璃–酒精界面
ng, na = 1.58, 1.36
C = asind(na / ng)
Q.append(mc(T, 2,
    r'一塊折射率為 1.58 的玻璃浸在酒精（折射率 1.36）中。玻璃內的光線射到玻璃–酒精界面時，臨界角是多少？',
    r'A glass block of refractive index 1.58 is immersed in alcohol (refractive index 1.36). For light in the glass reaching the glass–alcohol boundary, what is the critical angle?',
    dg(C), [dg(asind(1 / ng)), dg(asind(1 / na)), dg(90 - C)], 'D',
    r'$\sin C=\dfrac{n_{\text{酒精}}}{n_{\text{玻璃}}}=\dfrac{1.36}{1.58}$，$C=%s^\circ$。A：當作玻璃–空氣界面（$\sin C=\dfrac{1}{1.58}$）；B：當作酒精–空氣界面；C：把角由界面量起。' % d1(C),
    r'$\sin C=\dfrac{n_{\text{alcohol}}}{n_{\text{glass}}}=\dfrac{1.36}{1.58}$, $C=%s^\circ$. A: treated as a glass–air boundary ($\sin C=\dfrac{1}{1.58}$); B: treated as an alcohol–air boundary; C: angle measured from the boundary.' % d1(C)))

# crit-MC6 中：由光速求 C
v = 1.94e8
C = asind(v / c0)
Q.append(mc(T, 2,
    r'光在某種透明液體中的速率為 $%s$ m s$^{-1}$。液體–空氣界面的臨界角是多少？（空氣中光速 $=3.00\times10^{8}$ m s$^{-1}$）' % sci(v),
    r'The speed of light in a transparent liquid is $%s$ m s$^{-1}$. What is the critical angle of the liquid–air boundary? (Speed of light in air $=3.00\times10^{8}$ m s$^{-1}$)' % sci(v),
    dg(C), [dg(acosd(v / c0)), dg(atand(v / c0)), dg(atand(c0 / v))], 'B',
    r'$n=\dfrac{c}{v}$，所以 $\sin C=\dfrac{1}{n}=\dfrac{v}{c}=\dfrac{%s}{3.00}$，$C=%s^\circ$。A：用了 $\cos$；C：用了 $\tan C=\dfrac{v}{c}$；D：用了 $\tan C=\dfrac{c}{v}$。' % (sf(v / 1e8), d1(C)),
    r'$n=\dfrac{c}{v}$, so $\sin C=\dfrac{1}{n}=\dfrac{v}{c}=\dfrac{%s}{3.00}$, $C=%s^\circ$. A: $\cos$ used; C: $\tan C=\dfrac{v}{c}$ used; D: $\tan C=\dfrac{c}{v}$ used.' % (sf(v / 1e8), d1(C))))

# crit-MC7 中：判斷題 玻璃–水與玻璃–空氣
ng, nw = 1.50, 1.33
Cgw, Cga = asind(nw / ng), asind(1 / ng)
c_, w_ = sts('13', ['1', '2', '23'])
Q.append(mc(T, 2,
    r'玻璃和水的折射率分別為 1.50 和 1.33。下列哪些敘述正確？\\(1) 玻璃–水界面的臨界角大於玻璃–空氣界面的臨界角。\\(2) 光由水射向玻璃時，入射角夠大便會發生全內反射。\\(3) 玻璃內的光線以入射角 $50^\circ$ 射到玻璃–空氣界面，會發生全內反射。',
    r'The refractive indices of glass and water are 1.50 and 1.33 respectively. Which of the following statements are correct?\\(1) The critical angle of the glass–water boundary is larger than that of the glass–air boundary.\\(2) For light travelling from water towards glass, total internal reflection occurs if the angle of incidence is large enough.\\(3) A ray in the glass reaching the glass–air boundary at an angle of incidence of $50^\circ$ undergoes total internal reflection.',
    c_, w_, 'C',
    r'(1) 正確：玻璃–水 $C=\sin^{-1}\dfrac{1.33}{1.50}=%s^\circ$，玻璃–空氣 $C=%s^\circ$。(2) 錯誤：水的折射率較小，光由光疏射向光密介質，不會全內反射。(3) 正確：$50^\circ>%s^\circ$。' % (d1(Cgw), d1(Cga), d1(Cga)),
    r'(1) Correct: glass–water $C=\sin^{-1}\dfrac{1.33}{1.50}=%s^\circ$; glass–air $C=%s^\circ$. (2) Wrong: water has the smaller refractive index; light going from a less dense to a denser medium cannot undergo total internal reflection. (3) Correct: $50^\circ>%s^\circ$.' % (d1(Cgw), d1(Cga), d1(Cga))))

# crit-MC8 中：由纖芯 n 及臨界角求包層 n
n1, C = 1.55, 72.0
n2 = n1 * sind(C)
Q.append(mc(T, 2,
    r'一條光纖的纖芯折射率為 1.55，纖芯–包層界面的臨界角為 $72.0^\circ$。包層的折射率是多少？',
    r'The refractive index of the core of an optical fibre is 1.55, and the critical angle of the core–cladding boundary is $72.0^\circ$. What is the refractive index of the cladding?',
    sf(n2), [sf(n1 / sind(C)), sf(sind(C) / n1), sf(n1 * cosd(C))], 'A',
    r'$\sin C=\dfrac{n_{\text{包層}}}{n_{\text{纖芯}}}$，$n_{\text{包層}}=1.55\sin72.0^\circ=%s$。B：把比例倒轉（包層折射率不能大於纖芯）；C：寫成 $\dfrac{\sin C}{n_{\text{纖芯}}}$；D：用了 $\cos72.0^\circ$。' % sf(n2),
    r'$\sin C=\dfrac{n_{\text{cladding}}}{n_{\text{core}}}$, $n_{\text{cladding}}=1.55\sin72.0^\circ=%s$. B: ratio inverted (the cladding cannot have a larger index than the core); C: $\dfrac{\sin C}{n_{\text{core}}}$ written; D: $\cos72.0^\circ$ used.' % sf(n2)))

# crit-MC9 中：由兩個臨界角求光速比
CX, CY = 28.0, 41.0
ratio = sind(CX) / sind(CY)
Q.append(mc(T, 2,
    r'介質 X 和介質 Y 與空氣界面的臨界角分別為 $28.0^\circ$ 和 $41.0^\circ$。光在 X 中的速率與光在 Y 中的速率之比 $\dfrac{v_X}{v_Y}$ 是多少？',
    r'The critical angles of the boundaries of medium X and medium Y with air are $28.0^\circ$ and $41.0^\circ$ respectively. What is the ratio of the speed of light in X to that in Y, $\dfrac{v_X}{v_Y}$?',
    sf(ratio), [sf(1 / ratio), sf(CX / CY), sf(cosd(CX) / cosd(CY))], 'D',
    r'$\sin C=\dfrac{1}{n}=\dfrac{v}{c}$，所以 $\dfrac{v_X}{v_Y}=\dfrac{\sin28.0^\circ}{\sin41.0^\circ}=%s$。A：把比例倒轉（即 $\dfrac{n_X}{n_Y}$）；B：直接用角度相除；C：用了 $\cos$。' % sf(ratio),
    r'$\sin C=\dfrac{1}{n}=\dfrac{v}{c}$, so $\dfrac{v_X}{v_Y}=\dfrac{\sin28.0^\circ}{\sin41.0^\circ}=%s$. A: ratio inverted (that is $\dfrac{n_X}{n_Y}$); B: the angles divided directly; C: $\cos$ used.' % sf(ratio)))

# crit-MC10 難：液體折射率最少要多大，光才能射出
ng, i = 1.60, 50.0
nmin = ng * sind(i)
Q.append(mc(T, 3,
    r'一塊折射率為 1.60 的玻璃浸在某液體中。玻璃內的一條光線以入射角 $50.0^\circ$ 射到玻璃–液體界面。要光線能折射進入液體（不發生全內反射），液體的折射率最少要大於多少？',
    r'A glass block of refractive index 1.60 is immersed in a liquid. A ray in the glass reaches the glass–liquid boundary at an angle of incidence of $50.0^\circ$. For the ray to be refracted into the liquid (no total internal reflection), what is the minimum refractive index of the liquid?',
    sf(nmin), [sf(ng * cosd(i)), sf(ng / sind(i)), sf(1 / sind(i))], 'B',
    r'不發生全內反射，需 $50.0^\circ<C$，即 $\sin50.0^\circ<\dfrac{n_{\ell}}{1.60}$，$n_{\ell}>1.60\sin50.0^\circ=%s$。A：用了 $\cos$；C：把比例倒轉；D：當作玻璃放在空氣中求玻璃的折射率。' % sf(nmin),
    r'No total internal reflection requires $50.0^\circ<C$, i.e. $\sin50.0^\circ<\dfrac{n_{\ell}}{1.60}$, so $n_{\ell}>1.60\sin50.0^\circ=%s$. A: $\cos$ used; C: ratio inverted; D: found the index of a glass in air instead.' % sf(nmin)))

# crit-MC11 中：由 C 求光速
C = 40.5
v = c0 * sind(C)
Q.append(mc(T, 2,
    r'某種玻璃與空氣界面的臨界角為 $40.5^\circ$。光在這種玻璃中的速率是多少？（空氣中光速 $=3.00\times10^{8}$ m s$^{-1}$）',
    r'The critical angle of the boundary between a type of glass and air is $40.5^\circ$. What is the speed of light in this glass? (Speed of light in air $=3.00\times10^{8}$ m s$^{-1}$)',
    r'$%s$ m s$^{-1}$' % sci(v), [r'$%s$ m s$^{-1}$' % sci(c0 / sind(C)), r'$%s$ m s$^{-1}$' % sci(c0 * cosd(C)), r'$%s$ m s$^{-1}$' % sci(c0 * tand(C))], 'C',
    r'$n=\dfrac{1}{\sin40.5^\circ}$，$v=\dfrac{c}{n}=c\sin C=(3.00\times10^{8})\sin40.5^\circ=%s$ m s$^{-1}$。A：寫成 $\dfrac{c}{\sin C}$（光在玻璃中不可能比在空氣中快）；B：用了 $\cos$；D：用了 $\tan$。' % sci(v),
    r'$n=\dfrac{1}{\sin40.5^\circ}$, $v=\dfrac{c}{n}=c\sin C=(3.00\times10^{8})\sin40.5^\circ=%s$ m s$^{-1}$. A: $\dfrac{c}{\sin C}$ written (light cannot be faster in glass than in air); B: $\cos$ used; D: $\tan$ used.' % sci(v)))

# crit-MC12 易：sin C = n2/n1 中 n1 是甚麼
Q.append(mc(T, 1,
    r'光由介質 1 射向介質 2 時，臨界角 $C$ 可用 $\sin C=\dfrac{n_2}{n_1}$ 計算。下列哪一項正確？',
    r'For light travelling from medium 1 towards medium 2, the critical angle $C$ can be found by $\sin C=\dfrac{n_2}{n_1}$. Which of the following is correct?',
    ('$n_1$ 是光原本所在介質的折射率，而且 $n_1>n_2$', '$n_1$ is the refractive index of the medium the light is originally in, and $n_1>n_2$'),
    [('$n_1$ 是光進入的介質的折射率，而且 $n_1>n_2$', '$n_1$ is the refractive index of the medium the light enters, and $n_1>n_2$'),
     ('$n_1$ 是光原本所在介質的折射率，而且 $n_1<n_2$', '$n_1$ is the refractive index of the medium the light is originally in, and $n_1<n_2$'),
     ('兩種介質的折射率可以任意對調', 'The two refractive indices can be interchanged freely')], 'D',
    r'光必須由光密介質（$n_1$ 較大）射向光疏介質（$n_2$ 較小），$\dfrac{n_2}{n_1}<1$ 才有臨界角。A：把兩種介質弄反；B、C：若 $n_1<n_2$，$\sin C>1$，沒有臨界角。',
    r'Light must travel from the denser medium (larger $n_1$) towards the less dense medium (smaller $n_2$) so that $\dfrac{n_2}{n_1}<1$ and a critical angle exists. A: the two media swapped; B, C: if $n_1<n_2$, $\sin C>1$ and there is no critical angle.'))

# crit-MC13 中：塑膠飾物嵌在冰雕中
Cp, Ci = 39.0, 49.8
C = asind(sind(Cp) / sind(Ci))
Q.append(mc(T, 2,
    r'某種塑膠與空氣界面的臨界角為 $39.0^\circ$，冰與空氣界面的臨界角為 $49.8^\circ$。一件塑膠飾物嵌在冰雕內。塑膠內的光線射到塑膠–冰界面時，臨界角是多少？',
    r'The critical angle of the plastic–air boundary is $39.0^\circ$ and that of the ice–air boundary is $49.8^\circ$. A plastic ornament is embedded in an ice sculpture. For light in the plastic reaching the plastic–ice boundary, what is the critical angle?',
    dg(C), [dg(Ci - Cp), dg(asind(Cp / Ci)), dg(90 - C)], 'A',
    r'$n_p=\dfrac{1}{\sin39.0^\circ}$，$n_i=\dfrac{1}{\sin49.8^\circ}$，$\sin C=\dfrac{n_i}{n_p}=\dfrac{\sin39.0^\circ}{\sin49.8^\circ}$，$C=%s^\circ$。B：兩個角相減；C：用角度之比代替正弦之比；D：把角由界面量起。' % d1(C),
    r'$n_p=\dfrac{1}{\sin39.0^\circ}$, $n_i=\dfrac{1}{\sin49.8^\circ}$, $\sin C=\dfrac{n_i}{n_p}=\dfrac{\sin39.0^\circ}{\sin49.8^\circ}$, $C=%s^\circ$. B: the two angles subtracted; C: ratio of angles used instead of ratio of sines; D: angle measured from the boundary.' % d1(C)))

# crit-MC14 中：表列三種液體，判斷題（有圖）
liq = [('X', 1.36), ('Y', 1.47), ('Z', 1.63)]
tb = {'fig_zh': table([('液體', [l[0] for l in liq]), ('折射率', ['%.2f' % l[1] for l in liq])], hw=2.0, cw=1.4),
      'fig_en': table([('liquid', [l[0] for l in liq]), ('refractive index', ['%.2f' % l[1] for l in liq])], hw=3.0, cw=1.4)}
CXa, CZa = asind(1 / 1.36), asind(1 / 1.63)
CZY = asind(1.47 / 1.63)
c_, w_ = sts('12', ['1', '13', '23'])
Q.append(mc(T, 2,
    r'下表列出三種透明液體 X、Y 和 Z 的折射率。下列哪些敘述正確？',
    r'The table shows the refractive indices of three transparent liquids X, Y and Z. Which of the following statements are correct?',
    c_, w_, 'B',
    r'(1) 正確：Z 的 $n$ 最大，$C$ 最小（$%s^\circ$）。(2) 正確：X–空氣 $C=\sin^{-1}\dfrac{1}{1.36}=%s^\circ$，$45^\circ<%s^\circ$，光線會射出。(3) 錯誤：Z–Y 界面 $C=\sin^{-1}\dfrac{1.47}{1.63}=%s^\circ$，比 Z–空氣的臨界角大。' % (d1(CZa), d1(CXa), d1(CXa), d1(CZY)),
    r'(1) Correct: Z has the largest $n$ and so the smallest $C$ ($%s^\circ$). (2) Correct: X–air $C=\sin^{-1}\dfrac{1}{1.36}=%s^\circ$; $45^\circ<%s^\circ$, so the ray emerges. (3) Wrong: the Z–Y boundary has $C=\sin^{-1}\dfrac{1.47}{1.63}=%s^\circ$, larger than that of Z–air.' % (d1(CZa), d1(CXa), d1(CXa), d1(CZY)),
    zh_after=r'(1) 三種液體之中，Z 與空氣界面的臨界角最小。\\(2) X 內的光線以入射角 $45^\circ$ 射到 X–空氣界面，光線會折射進入空氣。\\(3) 一層 Z 浮在 Y 上（兩者不相混），Z 內的光線射到 Z–Y 界面時的臨界角，比射到 Z–空氣界面時的臨界角小。',
    en_after=r'(1) Among the three liquids, Z has the smallest critical angle with air.\\(2) A ray in X reaching the X–air boundary at an angle of incidence of $45^\circ$ is refracted into air.\\(3) A layer of Z floats on Y (they do not mix). For a ray in Z, the critical angle at the Z–Y boundary is smaller than that at the Z–air boundary.',
    **tb))

# crit-MC15 難：增大 n，入射角 42° 不變
i = 42.0
r14 = asind(1.40 * sind(i))
c_, w_ = sts('123', ['12', '13', '23'])
Q.append(mc(T, 3,
    r'一條光線在透明塊內以入射角 $42.0^\circ$ 射到透明塊–空氣界面。透明塊先用折射率 1.40 的物料，再換成折射率 1.60 的物料，入射角不變。下列哪些敘述正確？\\(1) 用折射率 1.40 的物料時，折射角約為 $%s^\circ$。\\(2) 用折射率 1.60 的物料時，光線發生全內反射。\\(3) 換物料後，反射光線變得較光亮。' % d1(r14),
    r'A ray in a transparent block reaches the block–air boundary at an angle of incidence of $42.0^\circ$. The block is first made of a material of refractive index 1.40 and then of a material of refractive index 1.60, with the angle of incidence unchanged. Which of the following statements are correct?\\(1) With the material of index 1.40, the angle of refraction is about $%s^\circ$.\\(2) With the material of index 1.60, the ray undergoes total internal reflection.\\(3) After changing the material, the reflected ray becomes brighter.' % d1(r14),
    c_, w_, 'D',
    r'$n=1.40$：$C=%s^\circ>42.0^\circ$，光線折射，$\sin r=1.40\sin42.0^\circ$，$r=%s^\circ$，(1) 正確。$n=1.60$：$C=%s^\circ<42.0^\circ$，全內反射，(2) 正確。全內反射時所有光能都被反射，反射光線較原來（部分反射）光亮，(3) 正確。' % (d1(asind(1 / 1.4)), d1(r14), d1(asind(1 / 1.6))),
    r'$n=1.40$: $C=%s^\circ>42.0^\circ$, the ray refracts, $\sin r=1.40\sin42.0^\circ$, $r=%s^\circ$, so (1) is correct. $n=1.60$: $C=%s^\circ<42.0^\circ$, total internal reflection, so (2) is correct. In total internal reflection all the light energy is reflected, so the reflected ray is brighter than before (partial reflection); (3) is correct.' % (d1(asind(1 / 1.4)), d1(r14), d1(asind(1 / 1.6)))))

# crit-MC16 中：C = 30° 的介質中的波長
lam = 600
Q.append(mc(T, 2,
    r'某介質與空氣界面的臨界角為 $30.0^\circ$。波長 600 nm（在空氣中）的單色光進入該介質後，波長是多少？',
    r'The critical angle of the boundary between a medium and air is $30.0^\circ$. Monochromatic light of wavelength 600 nm (in air) enters the medium. What is its wavelength in the medium?',
    '300 nm', ['1200 nm', '520 nm', '600 nm'], 'A',
    r'$n=\dfrac{1}{\sin30.0^\circ}=2.00$，頻率不變，$\lambda_{\text{介質}}=\dfrac{\lambda}{n}=\dfrac{600}{2.00}=300$ nm。B：乘以 $n$；C：用了 $\lambda\cos30^\circ$；D：誤以為波長不變（不變的是頻率）。',
    r'$n=\dfrac{1}{\sin30.0^\circ}=2.00$. The frequency is unchanged, $\lambda_{\text{medium}}=\dfrac{\lambda}{n}=\dfrac{600}{2.00}=300$ nm. B: multiplied by $n$; C: $\lambda\cos30^\circ$ used; D: thought the wavelength is unchanged (it is the frequency that is unchanged).'))

# crit-MC17 難：玻璃上有一層液體，求光線不能射出空氣的最小 θ
ng, nl = 1.55, 1.36
th = asind(1 / ng)
Cgl, Cl = asind(nl / ng), asind(1 / nl)
Q.append(mc(T, 3,
    r'一塊玻璃（折射率 1.55）的頂面上有一層液體（折射率 1.36），液面上是空氣，各界面互相平行。玻璃內的一條光線以入射角 $\theta$ 射到玻璃–液體界面。若沒有光能由液面射出空氣，$\theta$ 最小是多少？',
    r'A layer of liquid (refractive index 1.36) lies on the top surface of a glass block (refractive index 1.55), with air above the liquid. All boundaries are parallel. A ray in the glass reaches the glass–liquid boundary at an angle of incidence $\theta$. If no light emerges from the liquid surface into air, what is the minimum value of $\theta$?',
    dg(th), [dg(Cgl), dg(Cl), dg(90 - th)], 'B',
    r'設光線在液體中的折射角為 $\phi$，它亦是液面上的入射角。$1.55\sin\theta=1.36\sin\phi$。光線在液面剛好不能射出時 $1.36\sin\phi=1$，所以 $1.55\sin\theta=1$，$\theta=%s^\circ$（與液體的折射率無關）。A：玻璃–液體臨界角（此時光線未進入液體）；C：液體–空氣臨界角，但這是 $\phi$ 不是 $\theta$；D：把角由界面量起。' % d1(th),
    r'Let $\phi$ be the angle of refraction in the liquid, which is also the angle of incidence at the liquid surface. $1.55\sin\theta=1.36\sin\phi$. When the ray just cannot emerge at the liquid surface, $1.36\sin\phi=1$, so $1.55\sin\theta=1$ and $\theta=%s^\circ$ (independent of the liquid). A: glass–liquid critical angle (light would not even enter the liquid); C: the liquid–air critical angle, but that is $\phi$, not $\theta$; D: angle measured from the boundary.' % d1(th)))

# crit-MC18 中：入射光線與反射光線夾角 84°，折射光線沿平面（有圖）
ang = 84.0
C = ang / 2
n = 1 / sind(C)
Q.append(mc(T, 2,
    r'一名學生把一條光線沿半徑射向半圓形塑膠塊的圓心 O，並調校入射方向，直至折射光線剛好沿塑膠塊的平面射出。此時入射光線與反射光線的夾角為 $84.0^\circ$，如圖所示。塑膠的折射率是多少？',
    r'A student directs a ray along a radius towards the centre O of a semicircular plastic block and adjusts its direction until the refracted ray just travels along the flat surface. The angle between the incident ray and the reflected ray is then $84.0^\circ$, as shown. What is the refractive index of the plastic?',
    sf(n), [sf(1 / sind(ang)), sf(1 / sind(90 - C)), sf(1 / sind(90 - ang))], 'C',
    r'入射角 $=$ 反射角，所以臨界角 $C=\dfrac{84.0^\circ}{2}=%s^\circ$，$n=\dfrac{1}{\sin42.0^\circ}=%s$。A：把 $84.0^\circ$ 當作臨界角；B：用了 $90^\circ-42.0^\circ$；D：用了 $90^\circ-84.0^\circ$。' % (d1(C), sf(n)),
    r'Angle of incidence $=$ angle of reflection, so the critical angle $C=\dfrac{84.0^\circ}{2}=%s^\circ$ and $n=\dfrac{1}{\sin42.0^\circ}=%s$. A: $84.0^\circ$ taken as the critical angle; B: $90^\circ-42.0^\circ$ used; D: $90^\circ-84.0^\circ$ used.' % (d1(C), sf(n)),
    **{'fig_zh': semi('zh', C, graze=True, both=r'$84.0^\circ$', med=LAB['zh']['plastic']),
       'fig_en': semi('en', C, graze=True, both=r'$84.0^\circ$', med=LAB['en']['plastic'])}))

# crit-MC19 難：兩介質判斷題（臨界角 40°、50°）
CA, CB = 40.0, 50.0
CAB = asind(sind(CA) / sind(CB))
c_, w_ = sts('13', ['1', '12', '23'])
Q.append(mc(T, 3,
    r'介質 A 和介質 B 與空氣界面的臨界角分別為 $40.0^\circ$ 和 $50.0^\circ$。下列哪些敘述正確？\\(1) 光在 B 中的速率比在 A 中大。\\(2) 光由 B 射向 A 時，入射角夠大便會發生全內反射。\\(3) 光由 A 射向 B 時，臨界角大於 $50.0^\circ$。',
    r'The critical angles of the boundaries of medium A and medium B with air are $40.0^\circ$ and $50.0^\circ$ respectively. Which of the following statements are correct?\\(1) Light travels faster in B than in A.\\(2) For light travelling from B towards A, total internal reflection occurs if the angle of incidence is large enough.\\(3) For light travelling from A towards B, the critical angle is larger than $50.0^\circ$.',
    c_, w_, 'C',
    r'B 的臨界角較大，所以 $n_B<n_A$，光在 B 中較快，(1) 正確。光由 B（光疏）射向 A（光密）不會全內反射，(2) 錯誤。$\sin C_{AB}=\dfrac{n_B}{n_A}=\dfrac{\sin40.0^\circ}{\sin50.0^\circ}$，$C_{AB}=%s^\circ>50.0^\circ$，(3) 正確。' % d1(CAB),
    r'B has the larger critical angle, so $n_B<n_A$ and light is faster in B; (1) is correct. Light going from B (less dense) to A (denser) cannot undergo total internal reflection; (2) is wrong. $\sin C_{AB}=\dfrac{n_B}{n_A}=\dfrac{\sin40.0^\circ}{\sin50.0^\circ}$, $C_{AB}=%s^\circ>50.0^\circ$; (3) is correct.' % d1(CAB)))

# crit-MC20 易：水中氣泡
nw = 1.33
C = asind(1 / nw)
Q.append(mc(T, 1,
    r'水的折射率為 1.33。水中有一個氣泡，水中的一條光線射到氣泡的表面。下列哪一項正確？',
    r'The refractive index of water is 1.33. There is an air bubble in water, and a ray in the water reaches the surface of the bubble. Which of the following is correct?',
    (r'入射角大於 $%s^\circ$ 時，光線在氣泡表面發生全內反射' % d1(C), r'Total internal reflection occurs at the bubble surface when the angle of incidence is greater than $%s^\circ$' % d1(C)),
    [(r'入射角小於 $%s^\circ$ 時，光線在氣泡表面發生全內反射' % d1(C), r'Total internal reflection occurs at the bubble surface when the angle of incidence is less than $%s^\circ$' % d1(C)),
     ('光由水射入空氣是由光疏射向光密介質，不會發生全內反射', 'Light from water into air goes from a less dense to a denser medium, so total internal reflection cannot occur'),
     (r'入射角大於 $%s^\circ$ 時，光線在氣泡表面發生全內反射' % d1(90 - C), r'Total internal reflection occurs at the bubble surface when the angle of incidence is greater than $%s^\circ$' % d1(90 - C))], 'B',
    r'光由水（光密）射向氣泡內的空氣（光疏），$C=\sin^{-1}\dfrac{1}{1.33}=%s^\circ$，入射角大於 $C$ 時全內反射。A：條件弄反；C：弄錯光密與光疏；D：把角由界面量起。' % d1(C),
    r'Light goes from water (denser) to the air in the bubble (less dense). $C=\sin^{-1}\dfrac{1}{1.33}=%s^\circ$; total internal reflection occurs when the angle of incidence exceeds $C$. A: condition reversed; C: denser and less dense media confused; D: angle measured from the boundary.' % d1(C)))

# crit-MC21 中：玻璃棒浸在同折射率液體中
Q.append(mc(T, 2,
    r'一枝玻璃棒（折射率 1.47）浸在甘油（折射率 1.47）中，玻璃棒幾乎看不見。甘油中的玻璃棒內的光線射到玻璃–甘油界面時，下列哪一項正確？',
    r'A glass rod (refractive index 1.47) immersed in glycerol (refractive index 1.47) becomes almost invisible. For a ray inside the glass rod reaching the glass–glycerol boundary, which of the following is correct?',
    ('光線不偏折地穿過界面，不論入射角多大都不會全內反射', 'The ray passes through the boundary without bending and never undergoes total internal reflection, whatever the angle of incidence'),
    [(r'臨界角為 $42.9^\circ$，入射角大於此值便全內反射', r'The critical angle is $42.9^\circ$; total internal reflection occurs above this angle'),
     (r'臨界角為 $0^\circ$，所有光線都全內反射', r'The critical angle is $0^\circ$, so all rays undergo total internal reflection'),
     ('光線一定沿界面前進', 'The ray must travel along the boundary')], 'A',
    r'兩者折射率相同，$\sin r=\dfrac{1.47}{1.47}\sin i$，$r=i$，光線不偏折，也沒有臨界角（$\sin C=1$ 只對應 $90^\circ$ 掠射）。所以玻璃棒幾乎看不見。B：當作玻璃–空氣界面（$\sin^{-1}\dfrac{1}{1.47}$）；C、D：沒有根據。',
    r'The indices are equal, so $\sin r=\dfrac{1.47}{1.47}\sin i$ and $r=i$: the ray does not bend and there is no critical angle ($\sin C=1$ corresponds only to grazing at $90^\circ$). Hence the rod is almost invisible. B: treated as a glass–air boundary ($\sin^{-1}\dfrac{1}{1.47}$); C, D: no basis.'))

# crit-MC22 中：sin r 對 sin i 圖（光由空氣進入介質）求 C（有圖）
n = 1.60
xs = [0.2, 0.4, 0.6, 0.8, 1.0]
g = grid_graph(5, 4, 0.2, 0.2, r'$\sin i$（空氣）', r'$\sin r$（介質）', pts=[(x, x / n) for x in xs], lines=[((0, 0), (1.0, 1.0 / n))])
g_en = grid_graph(5, 4, 0.2, 0.2, r'$\sin i$ (air)', r'$\sin r$ (medium)', pts=[(x, x / n) for x in xs], lines=[((0, 0), (1.0, 1.0 / n))])
C = asind(1 / n)
Q.append(mc(T, 2,
    r'光由空氣射入某透明介質。一名學生量度不同入射角 $i$ 的折射角 $r$，畫出 $\sin r$ 對 $\sin i$ 的線圖如下。該介質與空氣界面的臨界角是多少？',
    r'Light travels from air into a transparent medium. A student measures the angle of refraction $r$ for different angles of incidence $i$ and plots $\sin r$ against $\sin i$ as shown. What is the critical angle of the medium–air boundary?',
    dg(C), [dg(asind(0.5)), dg(acosd(1 / n)), dg(atand(1 / n))], 'D',
    r'斜率 $=\dfrac{\sin r}{\sin i}=\dfrac{0.625}{1.0}=\dfrac{1}{n}$，所以 $n=1.60$。$\sin C=\dfrac{1}{n}=$ 斜率 $=0.625$，$C=%s^\circ$。A：讀錯數值；B：用了 $\cos$；C：用了 $\tan$。' % d1(C),
    r'Slope $=\dfrac{\sin r}{\sin i}=\dfrac{0.625}{1.0}=\dfrac{1}{n}$, so $n=1.60$. $\sin C=\dfrac{1}{n}=$ slope $=0.625$, $C=%s^\circ$. A: wrong reading; B: $\cos$ used; C: $\tan$ used.' % d1(C),
    fig_zh=g, fig_en=g_en))

# crit-MC23 中：介質內 30° 入射、空氣中 50° 折射，求 C
i, r = 30.0, 50.0
C = asind(sind(i) / sind(r))
Q.append(mc(T, 2,
    r'一條光線在某透明介質內以入射角 $30.0^\circ$ 射到介質–空氣界面，在空氣中的折射角為 $50.0^\circ$。該介質與空氣界面的臨界角是多少？',
    r'A ray in a transparent medium reaches the medium–air boundary at an angle of incidence of $30.0^\circ$. The angle of refraction in air is $50.0^\circ$. What is the critical angle of the medium–air boundary?',
    dg(C), [dg(asind(i / r)), dg(90 - C), dg(r - i)], 'B',
    r'$n=\dfrac{\sin50.0^\circ}{\sin30.0^\circ}=%s$，$\sin C=\dfrac{1}{n}=\dfrac{\sin30.0^\circ}{\sin50.0^\circ}$，$C=%s^\circ$。A：用角度之比；C：把角由界面量起；D：兩個角相減。' % (sf(sind(r) / sind(i)), d1(C)),
    r'$n=\dfrac{\sin50.0^\circ}{\sin30.0^\circ}=%s$, $\sin C=\dfrac{1}{n}=\dfrac{\sin30.0^\circ}{\sin50.0^\circ}$, $C=%s^\circ$. A: ratio of angles used; C: angle measured from the boundary; D: the two angles subtracted.' % (sf(sind(r) / sind(i)), d1(C))))

# crit-MC24 難：紅光、紫光臨界角不同
nr, nv = 1.51, 1.53
Cr, Cv = asind(1 / nr), asind(1 / nv)
i = 41.0
Q.append(mc(T, 3,
    r'某種玻璃對紅光和紫光的折射率分別為 1.51 和 1.53。一束由紅光和紫光組成的狹窄光束在玻璃內以入射角 $41.0^\circ$ 射到玻璃–空氣界面。下列哪一項正確？',
    r'The refractive indices of a type of glass for red light and violet light are 1.51 and 1.53 respectively. A narrow beam of red and violet light in the glass reaches the glass–air boundary at an angle of incidence of $41.0^\circ$. Which of the following is correct?',
    ('只有紅光射出空氣，紫光發生全內反射', 'Only red light emerges into air; violet light undergoes total internal reflection'),
    [('只有紫光射出空氣，紅光發生全內反射', 'Only violet light emerges into air; red light undergoes total internal reflection'),
     ('兩種光都射出空氣', 'Both colours emerge into air'),
     ('兩種光都發生全內反射', 'Both colours undergo total internal reflection')], 'C',
    r'紅光 $C=\sin^{-1}\dfrac{1}{1.51}=%s^\circ>41.0^\circ$，射出；紫光 $C=\sin^{-1}\dfrac{1}{1.53}=%s^\circ<41.0^\circ$，全內反射。A：以為折射率大的臨界角也大；B、D：沒有分別計算兩個臨界角。' % (d1(Cr), d1(Cv)),
    r'Red: $C=\sin^{-1}\dfrac{1}{1.51}=%s^\circ>41.0^\circ$, emerges; violet: $C=\sin^{-1}\dfrac{1}{1.53}=%s^\circ<41.0^\circ$, total internal reflection. A: thought a larger index gives a larger critical angle; B, D: the two critical angles were not found separately.' % (d1(Cr), d1(Cv))))

# crit-MC25 易：由光速比較臨界角
Q.append(mc(T, 1,
    r'光在三種透明物料 P、Q 和 R 中的速率分別為 $2.25\times10^{8}$、$1.95\times10^{8}$ 和 $2.10\times10^{8}$ m s$^{-1}$。哪一種物料與空氣界面的臨界角最小？',
    r'The speeds of light in three transparent materials P, Q and R are $2.25\times10^{8}$, $1.95\times10^{8}$ and $2.10\times10^{8}$ m s$^{-1}$ respectively. Which material has the smallest critical angle with air?',
    'Q', ['P', 'R', ('三者相同', 'They are all the same')], 'D',
    r'$\sin C=\dfrac{1}{n}=\dfrac{v}{c}$，$v$ 愈小，$C$ 愈小。Q 中的光速最小，所以 Q 的臨界角最小（$%s^\circ$）。選 P 是把關係弄反。' % d1(asind(1.95 / 3.0)),
    r'$\sin C=\dfrac{1}{n}=\dfrac{v}{c}$: the smaller $v$, the smaller $C$. Light is slowest in Q, so Q has the smallest critical angle ($%s^\circ$). Choosing P reverses the relation.' % d1(asind(1.95 / 3.0))))

# crit-MC26 中：C = 45° 的介質，入射角 30° 的折射角
n = 1 / sind(45.0)
r = asind(n * sind(30.0))
Q.append(mc(T, 2,
    r'某透明介質與空氣界面的臨界角為 $45.0^\circ$。介質內的一條光線以入射角 $30.0^\circ$ 射到介質–空氣界面。光線在空氣中的折射角是多少？',
    r'The critical angle of the boundary between a transparent medium and air is $45.0^\circ$. A ray in the medium reaches the medium–air boundary at an angle of incidence of $30.0^\circ$. What is the angle of refraction in air?',
    dg(r), [dg(asind(sind(30) / n)), dg(30.0), ('光線全內反射，沒有折射光線', 'The ray undergoes total internal reflection; there is no refracted ray')], 'A',
    r'$n=\dfrac{1}{\sin45.0^\circ}=%s$。$\sin r=n\sin30.0^\circ=%s\times0.5$，$r=%s^\circ$。B：把 $n$ 放錯位置（當作由空氣射入介質）；C：以為光線不偏折；D：$30.0^\circ<45.0^\circ$，不會全內反射。' % (sf(n), sf(n), d1(r)),
    r'$n=\dfrac{1}{\sin45.0^\circ}=%s$. $\sin r=n\sin30.0^\circ=%s\times0.5$, $r=%s^\circ$. B: $n$ put in the wrong place (as if from air into the medium); C: assumed the ray does not bend; D: $30.0^\circ<45.0^\circ$, so no total internal reflection.' % (sf(n), sf(n), d1(r)),
))

# crit-MC27 易：哪一組有臨界角
Q.append(mc(T, 1,
    r'水、玻璃和鑽石的折射率分別為 1.33、1.50 和 2.42。光由第一種介質射向第二種介質時，哪一種情況存在臨界角？',
    r'The refractive indices of water, glass and diamond are 1.33, 1.50 and 2.42 respectively. For light travelling from the first medium towards the second, in which case does a critical angle exist?',
    ('由玻璃射向水', 'From glass to water'),
    [('由空氣射向水', 'From air to water'), ('由水射向玻璃', 'From water to glass'), ('由玻璃射向鑽石', 'From glass to diamond')], 'C',
    r'臨界角只在光由折射率較大的介質射向折射率較小的介質時存在。只有「玻璃（1.50）$\to$ 水（1.33）」符合，$C=\sin^{-1}\dfrac{1.33}{1.50}=%s^\circ$。其餘三項都是由光疏射向光密介質。' % d1(asind(1.33 / 1.5)),
    r'A critical angle exists only when light goes from a medium of larger refractive index to one of smaller refractive index. Only glass (1.50) $\to$ water (1.33) satisfies this, $C=\sin^{-1}\dfrac{1.33}{1.50}=%s^\circ$. The other three are from a less dense to a denser medium.' % d1(asind(1.33 / 1.5))))

# crit-MC28 易：立方氧化鋯
n = 2.15
C = asind(1 / n)
Q.append(mc(T, 1,
    r'立方氧化鋯常用來仿製鑽石，它的折射率為 2.15。立方氧化鋯–空氣界面的臨界角是多少？',
    r'Cubic zirconia, often used to imitate diamond, has a refractive index of 2.15. What is the critical angle of the cubic zirconia–air boundary?',
    dg(C), [dg(90 - C), dg(atand(1 / n)), dg(math.degrees(1 / n))], 'D',
    r'$\sin C=\dfrac{1}{2.15}$，$C=%s^\circ$。A：把角由界面量起（或用了 $\cos$）；B：用了 $\tan$；C：把 $\dfrac{1}{2.15}$ 當作弧度再化成角度。' % d1(C),
    r'$\sin C=\dfrac{1}{2.15}$, $C=%s^\circ$. A: angle measured from the boundary (or $\cos$ used); B: $\tan$ used; C: $\dfrac{1}{2.15}$ treated as an angle in radians and converted to degrees.' % d1(C)))

# crit-MC29 中：要在入射角 40° 時發生全內反射，n 最少多大
i = 40.0
nmin = 1 / sind(i)
Q.append(mc(T, 2,
    r'設計師要一件放在空氣中的透明飾物內的光線，在入射角為 $40.0^\circ$ 時於飾物–空氣界面發生全內反射。飾物物料的折射率最少要大於多少？',
    r'A designer wants a ray inside a transparent ornament in air to undergo total internal reflection at the ornament–air boundary when the angle of incidence is $40.0^\circ$. What is the minimum refractive index of the material?',
    sf(nmin), [sf(1 / cosd(i)), sf(1 / tand(i)), sf(sind(i) + 1)], 'A',
    r'需 $C<40.0^\circ$，即 $\dfrac{1}{n}<\sin40.0^\circ$，$n>\dfrac{1}{\sin40.0^\circ}=%s$。B：用了 $\cos$；C：用了 $\tan$；D：沒有根據的計算。' % sf(nmin),
    r'We need $C<40.0^\circ$, i.e. $\dfrac{1}{n}<\sin40.0^\circ$, so $n>\dfrac{1}{\sin40.0^\circ}=%s$. B: $\cos$ used; C: $\tan$ used; D: calculation with no basis.' % sf(nmin)))

# crit-MC30 難：觸控屏 —— 水膜令全內反射受阻
ng, nw, i = 1.50, 1.33, 60.0
Cga, Cgw = asind(1 / ng), asind(nw / ng)
rw = asind(ng * sind(i) / nw)
c_, w_ = sts('12', ['1', '3', '123'])
Q.append(mc(T, 3,
    r'一塊玻璃板（折射率 1.50）放在空氣中。板內的一條光線以入射角 $60.0^\circ$ 射到頂面。現在頂面某處沾了一層水（折射率 1.33），光線在該處射到玻璃–水界面，入射角仍是 $60.0^\circ$。下列哪些敘述正確？\\(1) 沾水前，光線在頂面發生全內反射。\\(2) 沾水後，光線在該處有部分折射進入水中。\\(3) 沾水後，光線在水中的折射角小於 $60.0^\circ$。',
    r'A glass plate (refractive index 1.50) is in air. A ray in the plate reaches the top surface at an angle of incidence of $60.0^\circ$. Now a layer of water (refractive index 1.33) covers part of the top surface, and the ray reaches the glass–water boundary there, still at an angle of incidence of $60.0^\circ$. Which of the following statements are correct?\\(1) Before the water is added, the ray undergoes total internal reflection at the top surface.\\(2) After the water is added, part of the ray is refracted into the water at that place.\\(3) After the water is added, the angle of refraction in the water is less than $60.0^\circ$.',
    c_, w_, 'B',
    r'玻璃–空氣 $C=%s^\circ<60.0^\circ$，全內反射，(1) 正確。玻璃–水 $C=\sin^{-1}\dfrac{1.33}{1.50}=%s^\circ>60.0^\circ$，光線部分折射進入水，(2) 正確。水的折射率較小，光線偏離法線，$\sin r=\dfrac{1.50\sin60.0^\circ}{1.33}$，$r=%s^\circ>60.0^\circ$，(3) 錯誤。' % (d1(Cga), d1(Cgw), d1(rw)),
    r'Glass–air $C=%s^\circ<60.0^\circ$: total internal reflection, so (1) is correct. Glass–water $C=\sin^{-1}\dfrac{1.33}{1.50}=%s^\circ>60.0^\circ$: part of the ray is refracted into water, so (2) is correct. Water has the smaller index, so the ray bends away from the normal: $\sin r=\dfrac{1.50\sin60.0^\circ}{1.33}$, $r=%s^\circ>60.0^\circ$; (3) is wrong.' % (d1(Cga), d1(Cgw), d1(rw))))

# crit-MC31 中：由一組 i、r 數據判斷 45° 時會否全內反射
i, r = 25.0, 40.0
C = asind(sind(i) / sind(r))
Q.append(mc(T, 2,
    r'一條光線在某液體中以入射角 $25.0^\circ$ 射到液面，在空氣中的折射角為 $40.0^\circ$。若同一液體中的另一條光線以入射角 $45.0^\circ$ 射到液面，會怎樣？',
    r'A ray in a liquid reaches the liquid surface at an angle of incidence of $25.0^\circ$, and the angle of refraction in air is $40.0^\circ$. If another ray in the same liquid reaches the surface at an angle of incidence of $45.0^\circ$, what happens?',
    (r'發生全內反射，因為 $45.0^\circ$ 大於臨界角 $%s^\circ$' % d1(C), r'Total internal reflection occurs since $45.0^\circ$ is greater than the critical angle $%s^\circ$' % d1(C)),
    [(r'折射進入空氣，因為 $45.0^\circ$ 小於 $90^\circ$', r'It is refracted into air since $45.0^\circ$ is less than $90^\circ$'),
     (r'折射進入空氣，折射角為 $72.0^\circ$', r'It is refracted into air with an angle of refraction of $72.0^\circ$'),
     (r'折射光線剛好沿液面前進', r'The refracted ray just travels along the surface')], 'C',
    r'$n=\dfrac{\sin40.0^\circ}{\sin25.0^\circ}=%s$，$C=\sin^{-1}\dfrac{1}{n}=%s^\circ$。$45.0^\circ>C$，發生全內反射。A：沒有考慮臨界角；B：以為角度成正比（$25:40=45:72$）；D：只在入射角等於 $C$ 時才會沿液面前進。' % (sf(sind(r) / sind(i)), d1(C)),
    r'$n=\dfrac{\sin40.0^\circ}{\sin25.0^\circ}=%s$, $C=\sin^{-1}\dfrac{1}{n}=%s^\circ$. $45.0^\circ>C$, so total internal reflection occurs. A: the critical angle not considered; B: assumed the angles are proportional ($25:40=45:72$); D: this happens only when the angle of incidence equals $C$.' % (sf(sind(r) / sind(i)), d1(C))))

# crit-MC32 中：由兩介質中光速求界面臨界角
vX, vY = 1.80e8, 2.20e8
C = asind(vX / vY)
Q.append(mc(T, 2,
    r'光在介質 X 中的速率為 $1.80\times10^{8}$ m s$^{-1}$，在介質 Y 中的速率為 $2.20\times10^{8}$ m s$^{-1}$。光由 X 射向 X–Y 界面時，臨界角是多少？',
    r'The speed of light in medium X is $1.80\times10^{8}$ m s$^{-1}$ and in medium Y is $2.20\times10^{8}$ m s$^{-1}$. For light travelling in X towards the X–Y boundary, what is the critical angle?',
    dg(C), [dg(acosd(vX / vY)), dg(asind(vX / c0)), dg(asind(vY / c0))], 'D',
    r'$\sin C=\dfrac{n_Y}{n_X}=\dfrac{c/v_Y}{c/v_X}=\dfrac{v_X}{v_Y}=\dfrac{1.80}{2.20}$，$C=%s^\circ$。A：用了 $\cos$；B：當作 X–空氣界面；C：當作 Y–空氣界面。' % d1(C),
    r'$\sin C=\dfrac{n_Y}{n_X}=\dfrac{c/v_Y}{c/v_X}=\dfrac{v_X}{v_Y}=\dfrac{1.80}{2.20}$, $C=%s^\circ$. A: $\cos$ used; B: treated as the X–air boundary; C: treated as the Y–air boundary.' % d1(C)))

# crit-MC33 中：sin C 對 1/n 的線圖形狀
Q.append(mc(T, 2,
    r'一名學生找出多種透明物料與空氣界面的臨界角 $C$，然後以 $\sin C$ 為縱軸、$\dfrac{1}{n}$ 為橫軸作圖（$n$ 為物料的折射率）。所得的線圖是怎樣的？',
    r'A student finds the critical angles $C$ of the boundaries between various transparent materials and air, and plots $\sin C$ (vertical axis) against $\dfrac{1}{n}$ (horizontal axis), where $n$ is the refractive index of the material. What is the graph like?',
    ('一條穿過原點、斜率為 1 的直線', 'A straight line through the origin with slope 1'),
    [('一條穿過原點、斜率為 $n$ 的直線', 'A straight line through the origin with slope $n$'),
     ('一條斜率為 $-1$ 的直線', 'A straight line with slope $-1$'),
     ('一條向下彎的曲線，因 $C$ 隨 $n$ 增大而減小', 'A curve bending downwards, since $C$ decreases as $n$ increases')], 'A',
    r'$\sin C=\dfrac{1}{n}$，即 $y=x$：穿過原點、斜率為 1 的直線。B：斜率不會因物料而改變；C：$\sin C$ 隨 $\dfrac{1}{n}$ 增大而增大，不是減小；D：$C$ 隨 $n$ 減小是事實，但縱軸是 $\sin C$、橫軸是 $\dfrac{1}{n}$，圖是直線。',
    r'$\sin C=\dfrac{1}{n}$, i.e. $y=x$: a straight line through the origin with slope 1. B: the slope does not depend on the material; C: $\sin C$ increases with $\dfrac{1}{n}$; D: $C$ does decrease as $n$ increases, but with $\sin C$ against $\dfrac{1}{n}$ the graph is a straight line.'))

# =====================================================================
# app 全內反射的應用：MC 17
# =====================================================================
T = 'app'

# app-MC1 易：纖芯與包層折射率
Q.append(mc(T, 1,
    r'光纖由纖芯及包圍纖芯的包層組成。要光在光纖內藉全內反射傳播，下列哪一項必須正確？',
    r'An optical fibre consists of a core surrounded by cladding. For light to travel along the fibre by total internal reflection, which of the following must be true?',
    ('纖芯的折射率大於包層的折射率', 'The refractive index of the core is greater than that of the cladding'),
    [('纖芯的折射率小於包層的折射率', 'The refractive index of the core is less than that of the cladding'),
     ('纖芯與包層的折射率相同', 'The core and the cladding have the same refractive index'),
     ('包層的外表面必須鍍上銀', 'The outer surface of the cladding must be silvered')], 'A',
    r'全內反射只在光由光密介質射向光疏介質時發生，所以纖芯的折射率必須大於包層。B：弄反了光密和光疏；C：折射率相同時光線不偏折，不會全內反射；D：光纖靠全內反射，不是靠鍍銀的鏡面。',
    r'Total internal reflection occurs only when light goes from a denser to a less dense medium, so the core must have the larger refractive index. B: denser and less dense reversed; C: with equal indices the ray does not bend and cannot be totally internally reflected; D: a fibre works by total internal reflection, not by a silvered mirror surface.'))

# app-MC2 中：光纖 1.48/1.46，入射角 78°
n1, n2, i = 1.48, 1.46, 78.0
C = asind(n2 / n1)
Q.append(mc(T, 2,
    r'一條光纖的纖芯折射率為 1.48，包層折射率為 1.46。纖芯內的一條光線以入射角 $78.0^\circ$ 射到纖芯–包層界面。下列哪一項正確？',
    r'The core of an optical fibre has refractive index 1.48 and the cladding has refractive index 1.46. A ray in the core reaches the core–cladding boundary at an angle of incidence of $78.0^\circ$. Which of the following is correct?',
    (r'臨界角為 $%s^\circ$，光線有部分折射進入包層' % d1(C), r'The critical angle is $%s^\circ$; part of the ray is refracted into the cladding' % d1(C)),
    [(r'臨界角為 $%s^\circ$，光線發生全內反射' % d1(C), r'The critical angle is $%s^\circ$; the ray undergoes total internal reflection' % d1(C)),
     (r'臨界角為 $%s^\circ$，光線發生全內反射' % d1(asind(1 / n1)), r'The critical angle is $%s^\circ$; the ray undergoes total internal reflection' % d1(asind(1 / n1))),
     (r'臨界角為 $%s^\circ$，光線有部分折射進入包層' % d1(90 - C), r'The critical angle is $%s^\circ$; part of the ray is refracted into the cladding' % d1(90 - C))], 'B',
    r'$\sin C=\dfrac{1.46}{1.48}$，$C=%s^\circ$。$78.0^\circ<C$，不符合全內反射條件，光線部分折射進入包層。A：沒有比較入射角與臨界角；C：用了纖芯–空氣界面的臨界角；D：把角由界面量起。' % d1(C),
    r'$\sin C=\dfrac{1.46}{1.48}$, $C=%s^\circ$. $78.0^\circ<C$, so total internal reflection does not occur and part of the ray enters the cladding. A: angle of incidence not compared with the critical angle; C: core–air critical angle used; D: angle measured from the boundary.' % d1(C)))

# app-MC3 中：光線與軸的最大夾角
n1, n2 = 1.50, 1.40
C = asind(n2 / n1)
Q.append(mc(T, 2,
    r'一條筆直光纖的纖芯折射率為 1.50，包層折射率為 1.40。纖芯內的光線與光纖的軸成 $\alpha$ 角。要光線在纖芯–包層界面發生全內反射，$\alpha$ 最大是多少？',
    r'A straight optical fibre has a core of refractive index 1.50 and cladding of refractive index 1.40. A ray in the core makes an angle $\alpha$ with the axis of the fibre. For total internal reflection at the core–cladding boundary, what is the maximum value of $\alpha$?',
    dg(90 - C), [dg(C), dg(90 - asind(1 / n1)), dg(asind(1 / n1))], 'C',
    r'入射角 $=90^\circ-\alpha$。需 $90^\circ-\alpha>C=\sin^{-1}\dfrac{1.40}{1.50}=%s^\circ$，所以 $\alpha<%s^\circ$。A：臨界角本身（那是入射角，不是與軸的夾角）；B、D：用了纖芯–空氣界面的臨界角。' % (d1(C), d1(90 - C)),
    r'The angle of incidence is $90^\circ-\alpha$. We need $90^\circ-\alpha>C=\sin^{-1}\dfrac{1.40}{1.50}=%s^\circ$, so $\alpha<%s^\circ$. A: the critical angle itself (an angle of incidence, not the angle with the axis); B, D: core–air critical angle used.' % (d1(C), d1(90 - C))))

# app-MC4 難：端面最大入射角
n1, n2 = 1.52, 1.42
C = asind(n2 / n1)
rm = 90 - C
im = asind(n1 * sind(rm))
Q.append(mc(T, 3,
    r'一條光纖的纖芯折射率為 1.52，包層折射率為 1.42。空氣中的光線射到光纖的平端面（端面與光纖的軸垂直）。要進入纖芯的光線在纖芯–包層界面發生全內反射，光線在端面的入射角最大是多少？',
    r'An optical fibre has a core of refractive index 1.52 and cladding of refractive index 1.42. Rays in air strike the flat end face of the fibre (perpendicular to the axis). For a ray entering the core to undergo total internal reflection at the core–cladding boundary, what is the maximum angle of incidence at the end face?',
    dg(im), [dg(rm), dg(C), dg(asind(sind(rm) / n1))], 'D',
    r'纖芯–包層 $C=\sin^{-1}\dfrac{1.42}{1.52}=%s^\circ$，端面的折射角最大為 $90^\circ-C=%s^\circ$。$\sin i=1.52\sin%s^\circ$，$i=%s^\circ$。A：只求出纖芯內的折射角；B：臨界角本身；C：在端面把折射率放錯位置。' % (d1(C), d1(rm), d1(rm), d1(im)),
    r'Core–cladding $C=\sin^{-1}\dfrac{1.42}{1.52}=%s^\circ$; the maximum angle of refraction at the end face is $90^\circ-C=%s^\circ$. $\sin i=1.52\sin%s^\circ$, $i=%s^\circ$. A: only the angle of refraction in the core; B: the critical angle itself; C: refractive index put in the wrong place at the end face.' % (d1(C), d1(rm), d1(rm), d1(im))))

# app-MC5 易：潛望鏡稜鏡可用的物料
c_, w_ = sts('23', ['1', '2', '123'])
Q.append(mc(T, 1,
    r'稜鏡潛望鏡內有兩塊直角等腰稜鏡（角為 $45^\circ$、$45^\circ$、$90^\circ$），光線垂直射入稜鏡後，以入射角 $45^\circ$ 射到斜面並發生全內反射。下列哪些物料可以用來造這些稜鏡（稜鏡在空氣中）？\\(1) 冰（折射率 1.31）\\(2) 亞克力（折射率 1.49）\\(3) 冕牌玻璃（折射率 1.52）',
    r'A prism periscope contains two right-angled isosceles prisms ($45^\circ$, $45^\circ$, $90^\circ$). A ray enters a prism normally and strikes the hypotenuse at an angle of incidence of $45^\circ$, where it is totally internally reflected. Which of the following materials can be used to make the prisms (in air)?\\(1) Ice (refractive index 1.31)\\(2) Acrylic (refractive index 1.49)\\(3) Crown glass (refractive index 1.52)',
    c_, w_, 'B',
    r'需 $C<45^\circ$，即 $n>\dfrac{1}{\sin45^\circ}=%s$。冰：$C=%s^\circ>45^\circ$，不可；亞克力：$C=%s^\circ$；冕牌玻璃：$C=%s^\circ$，兩者都可。' % (sf(1 / sind(45)), d1(asind(1 / 1.31)), d1(asind(1 / 1.49)), d1(asind(1 / 1.52))),
    r'We need $C<45^\circ$, i.e. $n>\dfrac{1}{\sin45^\circ}=%s$. Ice: $C=%s^\circ>45^\circ$, not suitable; acrylic: $C=%s^\circ$; crown glass: $C=%s^\circ$; both are suitable.' % (sf(1 / sind(45)), d1(asind(1 / 1.31)), d1(asind(1 / 1.49)), d1(asind(1 / 1.52)))))

# app-MC6 易：稜鏡代替平面鏡的優點
c_, w_ = sts('123', ['12', '13', '2'])
Q.append(mc(T, 1,
    r'潛望鏡用兩塊直角稜鏡代替兩塊背面鍍銀的平面鏡。下列哪些是用稜鏡的好處？\\(1) 全內反射把差不多所有光都反射，所以像較光亮。\\(2) 不會因玻璃前表面和背面鍍銀層都反射而形成多個像。\\(3) 反射面不會因銀層氧化或剝落而失效。',
    r'A periscope uses two right-angled prisms instead of two plane mirrors silvered at the back. Which of the following are advantages of using the prisms?\\(1) Total internal reflection reflects almost all the light, so the image is brighter.\\(2) No multiple images are formed by reflections at both the front glass surface and the silvered back.\\(3) The reflecting surface does not fail because of the silver layer tarnishing or peeling off.',
    c_, w_, 'A',
    r'三項都正確。全內反射幾乎反射全部光能 (1)；只有一個反射面，不會有前表面與鍍銀面造成的多個像 (2)；反射靠全內反射，不需要鍍銀 (3)。',
    r'All three are correct. Total internal reflection reflects nearly all the light energy (1); there is only one reflecting surface, so no multiple images from the front surface and the silvered back (2); reflection relies on total internal reflection and needs no silvering (3).'))

# app-MC7 中：鑽石閃爍判斷題
nd, nw = 2.42, 1.33
Cd, Cdw = asind(1 / nd), asind(nw / nd)
c_, w_ = sts('12', ['1', '13', '123'])
Q.append(mc(T, 2,
    r'鑽石的折射率為 2.42。下列哪些敘述正確？\\(1) 鑽石–空氣界面的臨界角很小，約為 $%s^\circ$。\\(2) 進入鑽石的光較易在鑽石內多次全內反射，然後才由頂部射出，所以鑽石看來閃爍。\\(3) 把鑽石浸在水（折射率 1.33）中，鑽石內的光線射到鑽石–水界面時的臨界角比在空氣中小。' % d1(Cd),
    r'The refractive index of diamond is 2.42. Which of the following statements are correct?\\(1) The critical angle of the diamond–air boundary is very small, about $%s^\circ$.\\(2) Light entering a diamond is more likely to be totally internally reflected several times before leaving through the top, so the diamond sparkles.\\(3) When the diamond is immersed in water (refractive index 1.33), the critical angle at the diamond–water boundary is smaller than in air.' % d1(Cd),
    c_, w_, 'C',
    r'(1) 正確：$C=\sin^{-1}\dfrac{1}{2.42}=%s^\circ$。(2) 正確：臨界角小，光線射到各個切面時入射角多數大於 $C$。(3) 錯誤：$\sin C=\dfrac{1.33}{2.42}$，$C=%s^\circ$，比在空氣中大，所以鑽石在水中沒有那麼閃爍。' % (d1(Cd), d1(Cdw)),
    r'(1) Correct: $C=\sin^{-1}\dfrac{1}{2.42}=%s^\circ$. (2) Correct: with a small critical angle, most rays meet the facets at angles of incidence greater than $C$. (3) Wrong: $\sin C=\dfrac{1.33}{2.42}$, $C=%s^\circ$, larger than in air, so the diamond sparkles less in water.' % (d1(Cd), d1(Cdw))))

# app-MC8 中：真鑽石與玻璃仿製品，入射角 35°
nd, ng, i = 2.42, 1.52, 35.0
Cd, Cg = asind(1 / nd), asind(1 / ng)
Q.append(mc(T, 2,
    r'一顆鑽石（折射率 2.42）和一顆形狀相同的玻璃仿製品（折射率 1.52）放在空氣中。兩者內的一條光線都以入射角 $35.0^\circ$ 射到底部的同一切面。下列哪一項正確？',
    r'A diamond (refractive index 2.42) and a glass imitation of the same shape (refractive index 1.52) are in air. In each, a ray strikes the same bottom facet at an angle of incidence of $35.0^\circ$. Which of the following is correct?',
    ('鑽石內的光線全內反射；玻璃內的光線有部分由底部射出', 'The ray in the diamond is totally internally reflected; part of the ray in the glass leaves through the bottom'),
    [('兩者內的光線都全內反射', 'The rays in both are totally internally reflected'),
     ('兩者內的光線都有部分由底部射出', 'Part of the ray leaves through the bottom in both'),
     ('玻璃內的光線全內反射；鑽石內的光線有部分由底部射出', 'The ray in the glass is totally internally reflected; part of the ray in the diamond leaves through the bottom')], 'D',
    r'鑽石 $C=%s^\circ<35.0^\circ$，全內反射；玻璃 $C=%s^\circ>35.0^\circ$，光線部分折射射出。所以仿製品的底部會漏光，看來沒有那麼閃爍。C：把兩者弄反。' % (d1(Cd), d1(Cg)),
    r'Diamond: $C=%s^\circ<35.0^\circ$, total internal reflection; glass: $C=%s^\circ>35.0^\circ$, part of the ray is refracted out. So light leaks from the bottom of the imitation and it sparkles less. C: the two reversed.' % (d1(Cd), d1(Cg))))

# app-MC9 中：內窺鏡判斷題
c_, w_ = sts('13', ['1', '12', '123'])
Q.append(mc(T, 2,
    r'醫生用內窺鏡觀察病人的胃部。內窺鏡內有兩束光纖：一束把光送進胃部，另一束把影像傳回目鏡。下列哪些敘述正確？\\(1) 光在每條光纖內藉全內反射傳播。\\(2) 光纖可以彎成任意小的弧度，光也不會漏出。\\(3) 傳送影像的那束光纖，每條光纖在兩端的排列次序必須相同。',
    r'A doctor uses an endoscope to look inside a patient’s stomach. The endoscope contains two bundles of optical fibres: one carries light into the stomach and the other carries the image back to the eyepiece. Which of the following statements are correct?\\(1) Light travels along each fibre by total internal reflection.\\(2) The fibres can be bent into a curve of any small radius without any light leaking out.\\(3) In the image-carrying bundle, the fibres must be arranged in the same order at both ends.',
    c_, w_, 'B',
    r'(1) 正確。(2) 錯誤：彎得太急時，光線在外壁的入射角會小於臨界角，光線會漏出。(3) 正確：每條光纖只傳送影像的一小點，兩端排列相同影像才不會打亂。',
    r'(1) Correct. (2) Wrong: if the bend is too sharp, the angle of incidence at the outer wall becomes smaller than the critical angle and light leaks out. (3) Correct: each fibre carries one small part of the image, so the arrangement must be the same at both ends for the image not to be scrambled.'))

# app-MC10 中：50 km 光纖的傳播時間
Lf, n = 50e3, 1.46
tt = Lf * n / c0
Q.append(mc(T, 2,
    r'一條長 50 km 的通訊光纖，纖芯的折射率為 1.46。一個光脈衝沿光纖的軸傳播，由一端到另一端需時多久？（空氣中光速 $=3.00\times10^{8}$ m s$^{-1}$）',
    r'A communication optical fibre is 50 km long, and its core has refractive index 1.46. How long does a light pulse travelling along the axis take to go from one end to the other? (Speed of light in air $=3.00\times10^{8}$ m s$^{-1}$)',
    r'$%s$ s' % sci(tt), [r'$%s$ s' % sci(Lf / c0), r'$%s$ s' % sci(Lf / (n * c0)), r'$%s$ s' % sci(50 * n / c0)], 'A',
    r'$v=\dfrac{c}{n}=\dfrac{3.00\times10^{8}}{1.46}$，$t=\dfrac{L}{v}=\dfrac{(50\times10^{3})(1.46)}{3.00\times10^{8}}=%s$ s。B：用了空氣中的光速；C：把光速乘以 $n$；D：沒有把 km 化成 m。' % sci(tt),
    r'$v=\dfrac{c}{n}=\dfrac{3.00\times10^{8}}{1.46}$, $t=\dfrac{L}{v}=\dfrac{(50\times10^{3})(1.46)}{3.00\times10^{8}}=%s$ s. B: speed in air used; C: speed multiplied by $n$; D: km not converted to m.' % sci(tt)))

# app-MC11 中：光纖彎得太急
Q.append(mc(T, 2,
    r'一盞裝飾燈內的塑膠光纖原本筆直，光線在纖芯內全內反射。把其中一條光纖彎成很急的弧形後，彎曲處有光漏出。最好的解釋是甚麼？',
    r'The plastic fibres in a decorative lamp are originally straight, and the rays in the core are totally internally reflected. When one fibre is bent into a very sharp curve, light leaks out at the bend. What is the best explanation?',
    ('在彎曲處外側，光線的入射角變得小於臨界角', 'On the outer side of the bend, the angle of incidence of the rays becomes smaller than the critical angle'),
    [('在彎曲處外側，光線的入射角變得大於臨界角', 'On the outer side of the bend, the angle of incidence of the rays becomes larger than the critical angle'),
     ('彎曲令纖芯的折射率變得小於包層', 'Bending makes the refractive index of the core smaller than that of the cladding'),
     (r'彎曲處的臨界角變成 $0^\circ$', r'The critical angle at the bend becomes $0^\circ$')], 'C',
    r'彎曲處外壁的法線方向改變，光線射到外壁時與法線的夾角變小。入射角小於臨界角時便不能全內反射，光線部分折射漏出。A：入射角大於臨界角會全內反射，不會漏光；B、D：彎曲不會改變物料的折射率，亦不改變臨界角。',
    r'At the bend the normal to the outer wall changes direction, so the rays meet the outer wall at a smaller angle to the normal. When the angle of incidence is smaller than the critical angle, total internal reflection fails and some light is refracted out. A: an angle larger than the critical angle gives total internal reflection, not leakage; B, D: bending does not change the refractive indices or the critical angle.'))

# app-MC12 易：光線在光纖內傳播的條件
Q.append(mc(T, 1,
    r'光線在一條光纖的纖芯內傳播，每次射到纖芯–包層界面都發生全內反射。每次反射時，下列哪一項必定正確？',
    r'A ray travels in the core of an optical fibre and is totally internally reflected every time it reaches the core–cladding boundary. At each reflection, which of the following must be true?',
    ('入射角大於纖芯–包層界面的臨界角', 'The angle of incidence is greater than the critical angle of the core–cladding boundary'),
    [('入射角小於纖芯–包層界面的臨界角', 'The angle of incidence is less than the critical angle of the core–cladding boundary'),
     ('入射角大於纖芯–空氣界面的臨界角便足夠', 'It is enough that the angle of incidence is greater than the critical angle of the core–air boundary'),
     ('光線與光纖的軸平行', 'The ray is parallel to the axis of the fibre')], 'D',
    r'光線在纖芯–包層界面反射，所以要比較的是纖芯–包層界面的臨界角（比纖芯–空氣的大）。A：條件弄反；B：纖芯–空氣的臨界角較小，大於它不一定大於纖芯–包層的臨界角；C：光線與軸平行時根本不會射到界面。',
    r'The reflection is at the core–cladding boundary, so the relevant critical angle is that of the core–cladding boundary (larger than that of core–air). A: condition reversed; B: the core–air critical angle is smaller, so exceeding it does not guarantee exceeding the core–cladding one; C: a ray parallel to the axis would never reach the boundary.'))

# app-MC13 易：光線垂直射入稜鏡斜面，偏轉 180°
Q.append(mc(T, 1,
    r'一條光線垂直射入一塊直角等腰玻璃稜鏡的斜面（最長的面），然後在另外兩個面各發生一次全內反射，再由斜面射出。射出的光線與原來入射光線的方向相差多少？',
    r'A ray enters the hypotenuse (longest face) of a right-angled isosceles glass prism normally. It is then totally internally reflected once at each of the other two faces and leaves through the hypotenuse. By how much does the direction of the emergent ray differ from that of the original incident ray?',
    r'$180^\circ$', [r'$45^\circ$', r'$90^\circ$', r'$135^\circ$'], 'B',
    r'每次在 $45^\circ$ 入射時反射，光線轉向 $90^\circ$；兩次共轉 $180^\circ$，光線沿相反方向射回（雙筒望遠鏡及車尾反光片都利用這原理）。C：只計了一次反射；A、D：沒有根據。',
    r'Each reflection at an angle of incidence of $45^\circ$ turns the ray through $90^\circ$; two reflections turn it through $180^\circ$, so it returns in the opposite direction (used in binoculars and rear reflectors). C: only one reflection counted; A, D: no basis.'))

# app-MC14 難：n = 1.38 的直角稜鏡
n = 1.38
C = asind(1 / n)
r = asind(n * sind(45))
c_, w_ = sts('12', ['1', '2', '123'])
Q.append(mc(T, 3,
    r'一塊直角等腰稜鏡用折射率 1.38 的塑膠造成，放在空氣中。一條光線垂直射入稜鏡的一個短面，然後以入射角 $45^\circ$ 射到斜面。下列哪些敘述正確？\\(1) 光線有部分由斜面折射射出。\\(2) 在斜面射出的光線，折射角約為 $%s^\circ$。\\(3) 把稜鏡浸在水（折射率 1.33）中，光線便會在斜面全內反射。' % d1(r),
    r'A right-angled isosceles prism is made of plastic of refractive index 1.38 and placed in air. A ray enters one of the shorter faces normally and then strikes the hypotenuse at an angle of incidence of $45^\circ$. Which of the following statements are correct?\\(1) Part of the ray is refracted out through the hypotenuse.\\(2) The angle of refraction of the ray leaving the hypotenuse is about $%s^\circ$.\\(3) If the prism is immersed in water (refractive index 1.33), the ray will be totally internally reflected at the hypotenuse.' % d1(r),
    c_, w_, 'C',
    r'$C=\sin^{-1}\dfrac{1}{1.38}=%s^\circ>45^\circ$，不能全內反射，(1) 正確。$\sin r=1.38\sin45^\circ$，$r=%s^\circ$，(2) 正確。浸在水中，$\sin C=\dfrac{1.33}{1.38}$，$C=%s^\circ$，更大，更不能全內反射，(3) 錯誤。' % (d1(C), d1(r), d1(asind(1.33 / 1.38))),
    r'$C=\sin^{-1}\dfrac{1}{1.38}=%s^\circ>45^\circ$, so there is no total internal reflection; (1) is correct. $\sin r=1.38\sin45^\circ$, $r=%s^\circ$; (2) is correct. In water, $\sin C=\dfrac{1.33}{1.38}$, $C=%s^\circ$, even larger, so total internal reflection is even less possible; (3) is wrong.' % (d1(C), d1(r), d1(asind(1.33 / 1.38)))))

# app-MC15 難：光線不是垂直射入潛望鏡稜鏡
n, i = 1.50, 10.0
r = asind(sind(i) / n)
inc = 45 - r
n2 = 1.65
r2 = asind(sind(i) / n2)
c_, w_ = sts('123', ['1', '12', '23'])
Q.append(mc(T, 3,
    r'潛望鏡內一塊直角等腰玻璃稜鏡（折射率 1.50）。一條光線不是垂直射入，而是以入射角 $10.0^\circ$ 射到稜鏡的短面，進入稜鏡後射到斜面時的入射角為 $(45^\circ-r)$，其中 $r$ 是光線在短面的折射角。下列哪些敘述正確？\\(1) $r$ 約為 $%s^\circ$。\\(2) 光線在斜面不能全內反射，有部分光由斜面射出。\\(3) 若改用折射率 1.65 的玻璃（其他不變），光線便會在斜面全內反射。' % d1(r),
    r'A right-angled isosceles glass prism (refractive index 1.50) is used in a periscope. A ray does not enter normally but strikes a shorter face at an angle of incidence of $10.0^\circ$. Inside the prism, it strikes the hypotenuse at an angle of incidence of $(45^\circ-r)$, where $r$ is the angle of refraction at the shorter face. Which of the following statements are correct?\\(1) $r$ is about $%s^\circ$.\\(2) The ray cannot be totally internally reflected at the hypotenuse; part of the light leaves through it.\\(3) If glass of refractive index 1.65 is used instead (all else unchanged), the ray will be totally internally reflected at the hypotenuse.' % d1(r),
    c_, w_, 'B',
    r'(1) $\sin r=\dfrac{\sin10.0^\circ}{1.50}$，$r=%s^\circ$，正確。(2) 斜面上入射角 $=45^\circ-%s^\circ=%s^\circ<C=%s^\circ$，正確。(3) $n=1.65$：$r=%s^\circ$，入射角 $=%s^\circ$，$C=%s^\circ$，入射角大於 $C$，正確。' % (d1(r), d1(r), d1(inc), d1(asind(1 / n)), d1(r2), d1(45 - r2), d1(asind(1 / n2))),
    r'(1) $\sin r=\dfrac{\sin10.0^\circ}{1.50}$, $r=%s^\circ$: correct. (2) Angle of incidence at the hypotenuse $=45^\circ-%s^\circ=%s^\circ<C=%s^\circ$: correct. (3) With $n=1.65$: $r=%s^\circ$, angle of incidence $=%s^\circ$, $C=%s^\circ$; the angle of incidence exceeds $C$: correct.' % (d1(r), d1(r), d1(inc), d1(asind(1 / n)), d1(r2), d1(45 - r2), d1(asind(1 / n2)))))

# app-MC16 易：哪一項沒有利用全內反射
Q.append(mc(T, 1,
    r'下列哪一項\textbf{沒有}利用全內反射？',
    r'Which of the following does \textbf{not} make use of total internal reflection?',
    ('梳妝台上背面鍍銀的平面鏡', 'A plane mirror silvered at the back on a dressing table'),
    [('醫生用的內窺鏡', 'An endoscope used by doctors'), ('雙筒望遠鏡內的直角稜鏡', 'The right-angled prisms in binoculars'),
     ('鑽石的閃爍', 'The sparkle of a diamond')], 'D',
    r'平面鏡靠鍍銀層反射光，不是全內反射。內窺鏡內的光纖、雙筒望遠鏡的稜鏡和鑽石的閃爍都利用全內反射。',
    r'A plane mirror reflects light with its silver coating, not by total internal reflection. The fibres in an endoscope, the prisms in binoculars and the sparkle of a diamond all make use of total internal reflection.'))

# app-MC17 中：包層的作用（判斷題）
n1, n2 = 1.52, 1.48
c_, w_ = sts('12', ['1', '2', '13'])
Q.append(mc(T, 2,
    r'一條光纖的纖芯折射率為 1.52，包層折射率為 1.48。下列哪些敘述正確？\\(1) 若沒有包層（纖芯直接接觸空氣），纖芯–空氣界面的臨界角比纖芯–包層界面的臨界角小。\\(2) 包層保護纖芯的表面，避免光纖互相接觸或表面沾污時光由纖芯漏出。\\(3) 包層的折射率必須大於纖芯的折射率。',
    r'An optical fibre has a core of refractive index 1.52 and cladding of refractive index 1.48. Which of the following statements are correct?\\(1) Without the cladding (core in contact with air), the critical angle of the core–air boundary would be smaller than that of the core–cladding boundary.\\(2) The cladding protects the core surface, preventing light from leaking out of the core when fibres touch each other or the surface gets dirty.\\(3) The refractive index of the cladding must be greater than that of the core.',
    c_, w_, 'A',
    r'(1) 正確：纖芯–空氣 $C=%s^\circ$，纖芯–包層 $C=%s^\circ$。(2) 正確。(3) 錯誤：包層的折射率必須較小，光才能由光密射向光疏介質而全內反射。' % (d1(asind(1 / n1)), d1(asind(n2 / n1))),
    r'(1) Correct: core–air $C=%s^\circ$, core–cladding $C=%s^\circ$. (2) Correct. (3) Wrong: the cladding must have the smaller index so that light goes from a denser to a less dense medium and can be totally internally reflected.' % (d1(asind(1 / n1)), d1(asind(n2 / n1)))))

# =====================================================================
# crit 臨界角：SQ 20
# =====================================================================
T = 'crit'

# crit-SQ1 中：半圓形玻璃塊 i=35°, r=62°
i, r = 35.0, 62.0
n = sind(r) / sind(i)
C = asind(1 / n)
Q.append(sq(T, 2,
    r'一名學生把一條光線沿半徑射向半圓形玻璃塊的圓心 O。光線在 O 點的入射角為 $35.0^\circ$，射出空氣後的折射角為 $62.0^\circ$，如圖所示。',
    r'A student directs a ray along a radius towards the centre O of a semicircular glass block. The angle of incidence at O is $35.0^\circ$ and the angle of refraction in air is $62.0^\circ$, as shown.',
    [P(2, 3, r'求玻璃的折射率。', r'Find the refractive index of the glass.',
       r'$n=\dfrac{\sin62.0^\circ}{\sin35.0^\circ}$ \quad 1M\\ $=%s$ \quad 1A' % sf(n),
       r'$n=\dfrac{\sin62.0^\circ}{\sin35.0^\circ}$ \quad 1M\\ $=%s$ \quad 1A' % sf(n), '1M+1A'),
     P(2, 3, r'求玻璃–空氣界面的臨界角。', r'Find the critical angle of the glass–air boundary.',
       r'$\sin C=\dfrac{1}{n}=\dfrac{1}{%s}$ \quad 1M\\ $C=%s^\circ$ \quad 1A' % (sf(n), d1(C)),
       r'$\sin C=\dfrac{1}{n}=\dfrac{1}{%s}$ \quad 1M\\ $C=%s^\circ$ \quad 1A' % (sf(n), d1(C)), '1M+1A'),
     P(2, 3, r'學生把入射角增至 $45.0^\circ$。描述光線在 O 點的情況，並寫出反射角。', r'The student increases the angle of incidence to $45.0^\circ$. Describe what happens to the ray at O and state the angle of reflection.',
       r'$45.0^\circ>C$（$%s^\circ$），光線發生全內反射，沒有光射出空氣。 \quad 1\\ 反射角 $=45.0^\circ$ \quad 1' % d1(C),
       r'$45.0^\circ>C$ ($%s^\circ$), so the ray undergoes total internal reflection and no light emerges into air. \quad 1\\ Angle of reflection $=45.0^\circ$ \quad 1' % d1(C), '1+1')],
    **{'fig_zh': semi('zh', i, r, refl='thin', ilab=r'$35.0^\circ$', rlab=r'$62.0^\circ$'),
       'fig_en': semi('en', i, r, refl='thin', ilab=r'$35.0^\circ$', rlab=r'$62.0^\circ$')}))

# crit-SQ2 中：魚眼看到的「窗口」
nw, D = 1.33, 0.60
C = asind(1 / nw)
R = D * tand(C)
Q.append(sq(T, 2,
    r'一條魚在平靜的水面下 0.60 m 處向上望。水的折射率為 1.33。魚只能經水面上一個圓形範圍看見水面以上的景物，圖中顯示由空氣中貼着水面射來（入射角接近 $90^\circ$）的光線射到魚眼的路徑。',
    r'A fish 0.60 m below a calm water surface looks upwards. The refractive index of water is 1.33. The fish can see objects above the water only through a circular region of the surface. The figure shows the paths to the eye of the fish of rays in air travelling along the surface (angle of incidence close to $90^\circ$).',
    [P(1, 2, r'求水–空氣界面的臨界角 $C$。', r'Find the critical angle $C$ of the water–air boundary.',
       r'$C=\sin^{-1}\dfrac{1}{1.33}=%s^\circ$ \quad 1A' % d1(C), r'$C=\sin^{-1}\dfrac{1}{1.33}=%s^\circ$ \quad 1A' % d1(C), '1A'),
     P(2, 3, r'解釋為何由空氣進入水中的光線，在水中的折射角不會大於 $C$。', r'Explain why the angle of refraction in water of rays entering from air cannot be larger than $C$.',
       r'光線由空氣進入水時，入射角最大為 $90^\circ$。 \quad 1\\ $1\times\sin90^\circ=1.33\sin r$，$\sin r=\dfrac{1}{1.33}$，所以最大折射角等於 $C$。 \quad 1',
       r'The largest possible angle of incidence for rays entering water from air is $90^\circ$. \quad 1\\ $1\times\sin90^\circ=1.33\sin r$, $\sin r=\dfrac{1}{1.33}$, so the largest angle of refraction equals $C$. \quad 1', '1+1'),
     P(2, 3, r'求魚看見水面以上景物的圓形範圍的半徑。', r'Find the radius of the circular region through which the fish sees objects above the water.',
       r'半徑 $=0.60\tan%s^\circ$ \quad 1M\\ $=%s$ m \quad 1A' % (d1(C), sf(R)),
       r'Radius $=0.60\tan%s^\circ$ \quad 1M\\ $=%s$ m \quad 1A' % (d1(C), sf(R)), '1M+1A')],
    **{'fig_zh': fishwin('zh', C, dlab='0.60 m'), 'fig_en': fishwin('en', C, dlab='0.60 m')}))

# crit-SQ3 易：三種物料的臨界角（表）
mats = [('乙醇', 'ethanol', 1.36), ('火石玻璃', 'flint glass', 1.65), ('立方氧化鋯', 'cubic zirconia', 2.15)]
Cs = [asind(1 / m_[2]) for m_ in mats]
tz = table([('物料', [m_[0] for m_ in mats]), ('折射率', ['%.2f' % m_[2] for m_ in mats]), ('臨界角', ['?'] * 3)], hw=1.8, cw=2.1)
te = table([('material', [m_[1] for m_ in mats]), ('refractive index', ['%.2f' % m_[2] for m_ in mats]), ('critical angle', ['?'] * 3)], hw=3.0, cw=2.6)
Q.append(sq(T, 1,
    r'下表列出三種透明物料的折射率。',
    r'The table shows the refractive indices of three transparent materials.',
    [P(3, 4, r'求每種物料與空氣界面的臨界角。', r'Find the critical angle of the boundary between each material and air.',
       r'乙醇：$\sin^{-1}\dfrac{1}{1.36}=%s^\circ$ \quad 1\\ 火石玻璃：$\sin^{-1}\dfrac{1}{1.65}=%s^\circ$ \quad 1\\ 立方氧化鋯：$\sin^{-1}\dfrac{1}{2.15}=%s^\circ$ \quad 1' % tuple(d1(c) for c in Cs),
       r'Ethanol: $\sin^{-1}\dfrac{1}{1.36}=%s^\circ$ \quad 1\\ Flint glass: $\sin^{-1}\dfrac{1}{1.65}=%s^\circ$ \quad 1\\ Cubic zirconia: $\sin^{-1}\dfrac{1}{2.15}=%s^\circ$ \quad 1' % tuple(d1(c) for c in Cs), '1+1+1'),
     P(2, 3, r'在每種物料內，一條光線以入射角 $40^\circ$ 射到物料–空氣界面。在哪些物料中光線會發生全內反射？試加以解釋。', r'In each material, a ray reaches the material–air boundary at an angle of incidence of $40^\circ$. In which material(s) does total internal reflection occur? Explain.',
       r'火石玻璃和立方氧化鋯 \quad 1\\ 因為 $40^\circ$ 大於它們的臨界角（$%s^\circ$、$%s^\circ$），但小於乙醇的臨界角 $%s^\circ$。 \quad 1' % (d1(Cs[1]), d1(Cs[2]), d1(Cs[0])),
       r'Flint glass and cubic zirconia \quad 1\\ because $40^\circ$ is larger than their critical angles ($%s^\circ$, $%s^\circ$) but smaller than that of ethanol, $%s^\circ$. \quad 1' % (d1(Cs[1]), d1(Cs[2]), d1(Cs[0])), '1+1')],
    fig_zh=tz, fig_en=te))

# crit-SQ4 難：觸控屏
ng, nw, i = 1.50, 1.33, 60.0
Cga, Cgw = asind(1 / ng), asind(nw / ng)
Q.append(sq(T, 3,
    r'某種觸控屏內有一塊玻璃板（折射率 1.50）。紅外線在板內以入射角 $60^\circ$ 來回反射，傳到板另一端的感應器。手指的皮膚表面有一層薄水（折射率 1.33）。圖中手指按在頂面的 Y 點。',
    r'A type of touch screen contains a glass plate (refractive index 1.50). Infrared rays are reflected back and forth inside the plate at an angle of incidence of $60^\circ$ and reach a sensor at the other end. The skin of a finger is covered by a thin layer of water (refractive index 1.33). In the figure, a finger touches the top surface at Y.',
    [P(1, 2, r'求玻璃–空氣界面的臨界角。', r'Find the critical angle of the glass–air boundary.',
       r'$C=\sin^{-1}\dfrac{1}{1.50}=%s^\circ$ \quad 1A' % d1(Cga), r'$C=\sin^{-1}\dfrac{1}{1.50}=%s^\circ$ \quad 1A' % d1(Cga), '1A'),
     P(1, 2, r'解釋為何光線在 X 點不會射出玻璃板。', r'Explain why the ray does not leave the plate at X.',
       r'光由玻璃（光密）射向空氣（光疏），入射角 $60^\circ$ 大於臨界角，發生全內反射。 \quad 1',
       r'Light goes from glass (denser) to air (less dense) and the angle of incidence $60^\circ$ is greater than the critical angle, so total internal reflection occurs. \quad 1', '1'),
     P(2, 3, r'求玻璃–水界面的臨界角。', r'Find the critical angle of the glass–water boundary.',
       r'$\sin C=\dfrac{1.33}{1.50}$ \quad 1M\\ $C=%s^\circ$ \quad 1A' % d1(Cgw), r'$\sin C=\dfrac{1.33}{1.50}$ \quad 1M\\ $C=%s^\circ$ \quad 1A' % d1(Cgw), '1M+1A'),
     P(2, 3, r'解釋觸控屏如何知道手指按在 Y 點。', r'Explain how the touch screen detects that the finger touches Y.',
       r'在 Y 點，$60^\circ$ 小於玻璃–水臨界角，不能全內反射，部分紅外線折射進入手指。 \quad 1\\ 到達感應器的紅外線變弱，感應器便知道該處被按。 \quad 1',
       r'At Y, $60^\circ$ is smaller than the glass–water critical angle, so there is no total internal reflection and part of the infrared is refracted into the finger. \quad 1\\ The infrared reaching the sensor becomes weaker, so the sensor detects the touch. \quad 1', '1+1')],
    **figs(plate, 60)))

# crit-SQ5 中：sin r 對 sin i 線圖（光由介質射向空氣）
n = 1.47
xs = [0.1, 0.2, 0.3, 0.4, 0.5, 0.6]
gz = grid_graph(8, 5, 0.1, 0.2, r'$\sin i$（介質內）', r'$\sin r$（空氣中）', pts=[(x, n * x) for x in xs], lines=[((0, 0), (1 / n, 1.0))])
ge = grid_graph(8, 5, 0.1, 0.2, r'$\sin i$ (in medium)', r'$\sin r$ (in air)', pts=[(x, n * x) for x in xs], lines=[((0, 0), (1 / n, 1.0))])
C = asind(1 / n)
Q.append(sq(T, 2,
    r'光由某透明介質射向空氣。一名學生量度介質內的入射角 $i$ 及空氣中的折射角 $r$，畫出 $\sin r$ 對 $\sin i$ 的線圖如下。',
    r'Light travels from a transparent medium into air. A student measures the angle of incidence $i$ in the medium and the angle of refraction $r$ in air, and plots $\sin r$ against $\sin i$ as shown.',
    [P(2, 3, r'由線圖求介質的折射率。', r'Use the graph to find the refractive index of the medium.',
       r'$n=$ 斜率 $=\dfrac{0.882-0}{0.60-0}$（或其他合適的兩點） \quad 1M\\ $=%s$ \quad 1A' % sf(n),
       r'$n=$ slope $=\dfrac{0.882-0}{0.60-0}$ (or any suitable two points) \quad 1M\\ $=%s$ \quad 1A' % sf(n), '1M+1A'),
     P(2, 3, r'在線圖上 $\sin r=1.0$ 時，$\sin i$ 是多少？由此求介質–空氣界面的臨界角。', r'What is $\sin i$ on the line when $\sin r=1.0$? Hence find the critical angle of the medium–air boundary.',
       r'$\sin i\approx%s$（%s–%s 均可） \quad 1\\ $C=\sin^{-1}%s\approx%s^\circ$（$%s^\circ$–$%s^\circ$ 均可） \quad 1' % (sf(1 / n), sf(1 / n - 0.01), sf(1 / n + 0.01), sf(1 / n), d1(asind(float(sf(1 / n)))), d1(asind(float(sf(1 / n - 0.01)))), d1(asind(float(sf(1 / n + 0.01))))),
       r'$\sin i\approx%s$ (%s–%s accepted) \quad 1\\ $C=\sin^{-1}%s\approx%s^\circ$ ($%s^\circ$–$%s^\circ$ accepted) \quad 1' % (sf(1 / n), sf(1 / n - 0.01), sf(1 / n + 0.01), sf(1 / n), d1(asind(float(sf(1 / n)))), d1(asind(float(sf(1 / n - 0.01)))), d1(asind(float(sf(1 / n + 0.01))))), '1+1'),
     P(1, 2, r'學生發現 $i$ 大於某個角度時便量不到 $r$。解釋原因。', r'The student finds that $r$ cannot be measured when $i$ exceeds a certain angle. Explain why.',
       r'$i$ 大於臨界角時光線發生全內反射，沒有折射光線射出空氣。 \quad 1',
       r'When $i$ is greater than the critical angle, the ray undergoes total internal reflection and there is no refracted ray in air. \quad 1', '1')],
    fig_zh=gz, fig_en=ge))

# crit-SQ6 中：兩介質臨界角 36°、48°
CX, CY = 36.0, 48.0
nX, nY = 1 / sind(CX), 1 / sind(CY)
CXY = asind(nY / nX)
Q.append(sq(T, 2,
    r'介質 X 和介質 Y 與空氣界面的臨界角分別為 $36.0^\circ$ 和 $48.0^\circ$。',
    r'The critical angles of the boundaries of medium X and medium Y with air are $36.0^\circ$ and $48.0^\circ$ respectively.',
    [P(2, 2, r'哪一種介質的折射率較大？試加以解釋。', r'Which medium has the larger refractive index? Explain.',
       r'X \quad 1\\ $\sin C=\dfrac{1}{n}$，臨界角較小的介質折射率較大。 \quad 1',
       r'X \quad 1\\ $\sin C=\dfrac{1}{n}$, so the medium with the smaller critical angle has the larger refractive index. \quad 1', '1+1'),
     P(2, 3, r'求 X 和 Y 的折射率。', r'Find the refractive indices of X and Y.',
       r'$n_X=\dfrac{1}{\sin36.0^\circ}=%s$ \quad 1\\ $n_Y=\dfrac{1}{\sin48.0^\circ}=%s$ \quad 1' % (sf(nX), sf(nY)),
       r'$n_X=\dfrac{1}{\sin36.0^\circ}=%s$ \quad 1\\ $n_Y=\dfrac{1}{\sin48.0^\circ}=%s$ \quad 1' % (sf(nX), sf(nY)), '1+1'),
     P(2, 3, r'X 和 Y 緊貼在一起。求光線由 X 射向 X–Y 界面時的臨界角。', r'X and Y are in contact. Find the critical angle for light in X travelling towards the X–Y boundary.',
       r'$\sin C=\dfrac{n_Y}{n_X}=\dfrac{\sin36.0^\circ}{\sin48.0^\circ}$ \quad 1M\\ $C=%s^\circ$ \quad 1A' % d1(CXY),
       r'$\sin C=\dfrac{n_Y}{n_X}=\dfrac{\sin36.0^\circ}{\sin48.0^\circ}$ \quad 1M\\ $C=%s^\circ$ \quad 1A' % d1(CXY), '1M+1A'),
     P(1, 2, r'光由 Y 射向 X–Y 界面時，會否發生全內反射？試加以解釋。', r'Can total internal reflection occur for light in Y travelling towards the X–Y boundary? Explain.',
       r'不會，因為光由光疏介質（Y）射向光密介質（X）。 \quad 1',
       r'No, because light goes from the less dense medium (Y) to the denser medium (X). \quad 1', '1')]))

# crit-SQ7 中：三種物料中的光速（表）
vs = [('P', 2.26e8), ('Q', 1.88e8), ('R', 2.04e8)]
tz = table([('物料', [v_[0] for v_ in vs]), (r'光速 / $10^{8}$ m s$^{-1}$', ['%.2f' % (v_[1] / 1e8) for v_ in vs])], hw=3.4, cw=1.4)
te = table([('material', [v_[0] for v_ in vs]), (r'speed / $10^{8}$ m s$^{-1}$', ['%.2f' % (v_[1] / 1e8) for v_ in vs])], hw=3.4, cw=1.4)
CQ = asind(1.88 / 3.0)
CQP = asind(1.88 / 2.26)
Q.append(sq(T, 2,
    r'下表列出光在三種透明物料 P、Q 和 R 中的速率。空氣中光速 $=3.00\times10^{8}$ m s$^{-1}$。',
    r'The table shows the speed of light in three transparent materials P, Q and R. Speed of light in air $=3.00\times10^{8}$ m s$^{-1}$.',
    [P(2, 2, r'哪一種物料與空氣界面的臨界角最小？試加以解釋。', r'Which material has the smallest critical angle with air? Explain.',
       r'Q \quad 1\\ 光在 Q 中最慢，$n=\dfrac{c}{v}$ 最大，$\sin C=\dfrac{1}{n}$ 最小。 \quad 1',
       r'Q \quad 1\\ Light is slowest in Q, so $n=\dfrac{c}{v}$ is the largest and $\sin C=\dfrac{1}{n}$ is the smallest. \quad 1', '1+1'),
     P(2, 3, r'求 Q 與空氣界面的臨界角。', r'Find the critical angle of the Q–air boundary.',
       r'$\sin C=\dfrac{v}{c}=\dfrac{1.88}{3.00}$ \quad 1M\\ $C=%s^\circ$ \quad 1A' % d1(CQ),
       r'$\sin C=\dfrac{v}{c}=\dfrac{1.88}{3.00}$ \quad 1M\\ $C=%s^\circ$ \quad 1A' % d1(CQ), '1M+1A'),
     P(2, 3, r'一層 P 緊貼在一塊 Q 上面。求 Q 內的光線射到 Q–P 界面時的臨界角。', r'A layer of P is in contact with a block of Q. Find the critical angle for a ray in Q reaching the Q–P boundary.',
       r'$\sin C=\dfrac{n_P}{n_Q}=\dfrac{v_Q}{v_P}=\dfrac{1.88}{2.26}$ \quad 1M\\ $C=%s^\circ$ \quad 1A' % d1(CQP),
       r'$\sin C=\dfrac{n_P}{n_Q}=\dfrac{v_Q}{v_P}=\dfrac{1.88}{2.26}$ \quad 1M\\ $C=%s^\circ$ \quad 1A' % d1(CQP), '1M+1A')],
    fig_zh=tz, fig_en=te))

# crit-SQ8 難：正方玻璃塊，光線不能由側面射出
n, i = 1.50, 50.0
r = asind(sind(i) / n)
th = 90 - r
C = asind(1 / n)
Q.append(sq(T, 3,
    r'一條光線由空氣以入射角 $50^\circ$ 射到一塊正方形玻璃塊（折射率 1.50）頂面的 P 點，然後射到右面的 Q 點，如圖所示。',
    r'A ray in air strikes point P on the top face of a square glass block (refractive index 1.50) at an angle of incidence of $50^\circ$, and then reaches point Q on the right face, as shown.',
    [P(2, 3, r'求光線在 P 點的折射角。', r'Find the angle of refraction at P.',
       r'$\sin r=\dfrac{\sin50^\circ}{1.50}$ \quad 1M\\ $r=%s^\circ$ \quad 1A' % d1(r), r'$\sin r=\dfrac{\sin50^\circ}{1.50}$ \quad 1M\\ $r=%s^\circ$ \quad 1A' % d1(r), '1M+1A'),
     P(2, 3, r'求光線在 Q 點的入射角 $\theta$，並說明光線在 Q 點會否射出玻璃塊。', r'Find the angle of incidence $\theta$ at Q, and state whether the ray leaves the block at Q.',
       r'$\theta=90^\circ-%s^\circ=%s^\circ$ \quad 1\\ $C=%s^\circ$，$\theta>C$，光線全內反射，不會射出。 \quad 1' % (d1(r), d1(th), d1(C)),
       r'$\theta=90^\circ-%s^\circ=%s^\circ$ \quad 1\\ $C=%s^\circ$; $\theta>C$, so the ray is totally internally reflected and does not leave. \quad 1' % (d1(r), d1(th), d1(C)), '1+1'),
     P(2, 3, r'證明不論光線在頂面的入射角多大，由頂面進入的光線都不能由右面射出。', r'Show that, whatever the angle of incidence at the top face, a ray entering through the top face cannot leave through the right face.',
       r'頂面的折射角最大等於 $C=%s^\circ$（入射角 $90^\circ$ 時）。 \quad 1\\ 所以右面的入射角最少為 $90^\circ-%s^\circ=%s^\circ>C$，一定全內反射。 \quad 1' % (d1(C), d1(C), d1(90 - C)),
       r'The largest angle of refraction at the top face equals $C=%s^\circ$ (for an angle of incidence of $90^\circ$). \quad 1\\ So the angle of incidence at the right face is at least $90^\circ-%s^\circ=%s^\circ>C$; total internal reflection always occurs. \quad 1' % (d1(C), d1(C), d1(90 - C)), '1+1')],
    **figs(cube, i, n)))

# crit-SQ9 難：紅光與藍光
nr, nb, i = 1.514, 1.528, 41.1
Cr, Cb = asind(1 / nr), asind(1 / nb)
Q.append(sq(T, 3,
    r'一束由紅光和藍光組成的狹窄光束沿半徑射向半圓形玻璃塊的圓心 O，在 O 點的入射角為 $41.1^\circ$，如圖所示。玻璃對紅光和藍光的折射率分別為 1.514 和 1.528。',
    r'A narrow beam of red and blue light is directed along a radius towards the centre O of a semicircular glass block. The angle of incidence at O is $41.1^\circ$, as shown. The refractive indices of the glass for red and blue light are 1.514 and 1.528 respectively.',
    [P(2, 3, r'求玻璃對紅光和藍光的臨界角。', r'Find the critical angles of the glass for red light and blue light.',
       r'紅光：$\sin^{-1}\dfrac{1}{1.514}=%s^\circ$ \quad 1\\ 藍光：$\sin^{-1}\dfrac{1}{1.528}=%s^\circ$ \quad 1' % (d1(Cr), d1(Cb)),
       r'Red: $\sin^{-1}\dfrac{1}{1.514}=%s^\circ$ \quad 1\\ Blue: $\sin^{-1}\dfrac{1}{1.528}=%s^\circ$ \quad 1' % (d1(Cr), d1(Cb)), '1+1'),
     P(2, 3, r'在 O 點，哪一種顏色的光會射出空氣？試加以解釋。', r'At O, which colour emerges into air? Explain.',
       r'紅光 \quad 1\\ $41.1^\circ$ 小於紅光的臨界角，但大於藍光的臨界角，藍光發生全內反射。 \quad 1',
       r'Red light \quad 1\\ $41.1^\circ$ is smaller than the critical angle for red light but larger than that for blue light, so blue light is totally internally reflected. \quad 1', '1+1'),
     P(2, 3, r'把入射角由 $38^\circ$ 慢慢增至 $43^\circ$。描述射出空氣的光的變化。', r'The angle of incidence is slowly increased from $38^\circ$ to $43^\circ$. Describe how the light emerging into air changes.',
       r'射出的光漸暗（反射光漸亮），折射光線漸向界面靠近。 \quad 1\\ 入射角約 $%s^\circ$ 時藍光先消失，約 $%s^\circ$ 時紅光亦消失，之後沒有光射出。 \quad 1' % (d1(Cb), d1(Cr)),
       r'The emerging light becomes dimmer (the reflected light brighter) and the refracted rays move towards the boundary. \quad 1\\ Blue light disappears first at about $%s^\circ$, then red light at about $%s^\circ$; after that no light emerges. \quad 1' % (d1(Cb), d1(Cr)), '1+1')],
    **{'fig_zh': semi('zh', i, None, refl=False, ilab=r'$41.1^\circ$'), 'fig_en': semi('en', i, None, refl=False, ilab=r'$41.1^\circ$')}))

# crit-SQ10 中：量度臨界角的實驗
C = 43.0
n = 1 / sind(C)
Q.append(sq(T, 2,
    r'一名學生用光線箱、半圓形塑膠塊、白紙及量角器量度塑膠–空氣界面的臨界角。圖中顯示光線沿半徑射向圓心 O，折射光線剛好沿平面射出時的情況。',
    r'A student uses a ray box, a semicircular plastic block, a sheet of white paper and a protractor to measure the critical angle of the plastic–air boundary. The figure shows a ray directed along a radius towards the centre O when the refracted ray just travels along the flat surface.',
    [P(3, 5, r'描述學生如何找出臨界角。', r'Describe how the student finds the critical angle.',
       r'把塑膠塊放在白紙上，描出它的輪廓，在 O 點畫平面的法線。 \quad 1\\ 光線沿半徑射向 O，慢慢增大入射角，直至折射光線剛好沿平面射出。 \quad 1\\ 在紙上標出入射光線，移走塑膠塊，用量角器量度入射光線與法線的夾角 $\theta$，即臨界角。 \quad 1',
       r'Place the block on the white paper, trace its outline and draw the normal to the flat surface at O. \quad 1\\ Direct the ray along a radius towards O and slowly increase the angle of incidence until the refracted ray just travels along the flat surface. \quad 1\\ Mark the incident ray, remove the block and measure the angle $\theta$ between the incident ray and the normal with the protractor; this is the critical angle. \quad 1', '1+1+1'),
     P(2, 3, r'學生量得 $\theta=43.0^\circ$。求塑膠的折射率。', r'The student obtains $\theta=43.0^\circ$. Find the refractive index of the plastic.',
       r'$n=\dfrac{1}{\sin43.0^\circ}$ \quad 1M\\ $=%s$ \quad 1A' % sf(n), r'$n=\dfrac{1}{\sin43.0^\circ}$ \quad 1M\\ $=%s$ \quad 1A' % sf(n), '1M+1A'),
     P(1, 2, r'為何光線要對準圓心 O？', r'Why must the ray be directed at the centre O?',
       r'光線沿半徑射入，在曲面上的入射角為 $0^\circ$，不會偏折，所以只在平面 O 點折射。 \quad 1',
       r'A ray along a radius meets the curved surface along the normal and does not bend there, so refraction happens only at O on the flat surface. \quad 1', '1')],
    **{'fig_zh': semi('zh', C, graze=True, refl='thin', ilab=r'$\theta$', med=LAB['zh']['plastic']),
       'fig_en': semi('en', C, graze=True, refl='thin', ilab=r'$\theta$', med=LAB['en']['plastic'])}))

# crit-SQ11 難：浮在液面的圓片剛好遮住燈
Dp, Rd = 0.28, 0.30
C = atand(Rd / Dp)
n = 1 / sind(C)
Q.append(sq(T, 3,
    r'一盞細小的燈放在一缸透明液體的底部，燈與液面相距 0.28 m。在燈的正上方，一塊半徑為 0.30 m 的不透光圓片浮在液面上。從液面上方任何位置都剛好看不見燈發出的光，如圖所示。',
    r'A small lamp is at the bottom of a tank of transparent liquid, 0.28 m below the surface. An opaque disc of radius 0.30 m floats on the surface directly above the lamp. From any position above the surface, light from the lamp just cannot be seen, as shown.',
    [P(2, 3, r'解釋為何射到圓片以外液面的光都不能射出液面。', r'Explain why light reaching the surface outside the disc cannot emerge.',
       r'射到圓片以外的光線，入射角大於射到圓片邊緣的光線的入射角。 \quad 1\\ 射到圓片邊緣的入射角剛好等於臨界角，所以圓片以外的光線入射角都大於臨界角，全內反射。 \quad 1',
       r'Rays reaching the surface outside the disc have larger angles of incidence than the ray reaching the edge of the disc. \quad 1\\ The angle of incidence at the edge just equals the critical angle, so rays outside the disc have angles greater than the critical angle and are totally internally reflected. \quad 1', '1+1'),
     P(2, 3, r'求液體–空氣界面的臨界角 $C$。', r'Find the critical angle $C$ of the liquid–air boundary.',
       r'$\tan C=\dfrac{0.30}{0.28}$ \quad 1M\\ $C=%s^\circ$ \quad 1A' % d1(C), r'$\tan C=\dfrac{0.30}{0.28}$ \quad 1M\\ $C=%s^\circ$ \quad 1A' % d1(C), '1M+1A'),
     P(1, 2, r'求液體的折射率。', r'Find the refractive index of the liquid.',
       r'$n=\dfrac{1}{\sin%s^\circ}=%s$ \quad 1A' % (d1(C), sf(n)), r'$n=\dfrac{1}{\sin%s^\circ}=%s$ \quad 1A' % (d1(C), sf(n)), '1A'),
     P(2, 3, r'若改用折射率較大的液體（深度不變），圓片的半徑要較大還是較小才剛好遮住燈光？試加以解釋。', r'If a liquid of larger refractive index is used (same depth), should the disc be larger or smaller to just block the light? Explain.',
       r'較小 \quad 1\\ 折射率較大，臨界角較小，半徑 $=0.28\tan C$ 較小。 \quad 1',
       r'Smaller \quad 1\\ A larger refractive index gives a smaller critical angle, so the radius $=0.28\tan C$ is smaller. \quad 1', '1+1')],
    **figs(pool, '0.28 m', '0.30 m', C=C)))

# crit-SQ12 易：玻璃浸在液體中，臨界角 65°
ng, C = 1.56, 65.0
nl = ng * sind(C)
v = c0 / nl
Q.append(sq(T, 1,
    r'一塊折射率為 1.56 的玻璃浸在某液體中。學生量得玻璃–液體界面的臨界角為 $65.0^\circ$。空氣中光速 $=3.00\times10^{8}$ m s$^{-1}$。',
    r'A glass block of refractive index 1.56 is immersed in a liquid. A student finds that the critical angle of the glass–liquid boundary is $65.0^\circ$. Speed of light in air $=3.00\times10^{8}$ m s$^{-1}$.',
    [P(2, 3, r'求液體的折射率。', r'Find the refractive index of the liquid.',
       r'$\sin65.0^\circ=\dfrac{n_\ell}{1.56}$ \quad 1M\\ $n_\ell=%s$ \quad 1A' % sf(nl), r'$\sin65.0^\circ=\dfrac{n_\ell}{1.56}$ \quad 1M\\ $n_\ell=%s$ \quad 1A' % sf(nl), '1M+1A'),
     P(2, 3, r'求光在液體中的速率。', r'Find the speed of light in the liquid.',
       r'$v=\dfrac{c}{n_\ell}=\dfrac{3.00\times10^{8}}{%s}$ \quad 1M\\ $=%s$ m s$^{-1}$（用未捨入的 $n_\ell$ 計得 $%s$ m s$^{-1}$ 亦可） \quad 1A' % (sf(nl), sci(c0 / float(sf(nl))), sci(v)),
       r'$v=\dfrac{c}{n_\ell}=\dfrac{3.00\times10^{8}}{%s}$ \quad 1M\\ $=%s$ m s$^{-1}$ (accept $%s$ m s$^{-1}$ using the unrounded $n_\ell$) \quad 1A' % (sf(nl), sci(c0 / float(sf(nl))), sci(v)), '1M+1A')]))

# crit-SQ13 易：n = 1.40，不同入射角（表）
n = 1.40
C = asind(1 / n)
ii = [20.0, 40.0, 50.0]
rr = [asind(n * sind(x)) for x in ii[:2]]
tz = table([(r'入射角 $i$', ['%.0f$^\\circ$' % x for x in ii]), (r'折射角 $r$', ['?', '?', '?'])], hw=2.2, cw=1.5)
te = table([(r'angle of incidence $i$', ['%.0f$^\\circ$' % x for x in ii]), (r'angle of refraction $r$', ['?', '?', '?'])], hw=4.0, cw=1.5)
Q.append(sq(T, 1,
    r'一塊透明塑膠的折射率為 1.40。塑膠內的光線以下表的入射角射到塑膠–空氣界面。',
    r'A transparent plastic has a refractive index of 1.40. Rays in the plastic reach the plastic–air boundary at the angles of incidence in the table.',
    [P(1, 2, r'求塑膠–空氣界面的臨界角。', r'Find the critical angle of the plastic–air boundary.',
       r'$C=\sin^{-1}\dfrac{1}{1.40}=%s^\circ$ \quad 1A' % d1(C), r'$C=\sin^{-1}\dfrac{1}{1.40}=%s^\circ$ \quad 1A' % d1(C), '1A'),
     P(2, 3, r'求入射角為 $20^\circ$ 及 $40^\circ$ 時的折射角。', r'Find the angles of refraction for angles of incidence of $20^\circ$ and $40^\circ$.',
       r'$\sin r=1.40\sin20^\circ$，$r=%s^\circ$ \quad 1\\ $\sin r=1.40\sin40^\circ$，$r=%s^\circ$ \quad 1' % (d1(rr[0]), d1(rr[1])),
       r'$\sin r=1.40\sin20^\circ$, $r=%s^\circ$ \quad 1\\ $\sin r=1.40\sin40^\circ$, $r=%s^\circ$ \quad 1' % (d1(rr[0]), d1(rr[1])), '1+1'),
     P(2, 2, r'入射角為 $50^\circ$ 時會怎樣？試加以解釋。', r'What happens when the angle of incidence is $50^\circ$? Explain.',
       r'光線發生全內反射，沒有折射光線。 \quad 1\\ 因為 $50^\circ$ 大於臨界角 $%s^\circ$（光由光密射向光疏介質）。 \quad 1' % d1(C),
       r'The ray undergoes total internal reflection; there is no refracted ray. \quad 1\\ because $50^\circ$ is greater than the critical angle $%s^\circ$ (light from a denser to a less dense medium). \quad 1' % d1(C), '1+1')],
    fig_zh=tz, fig_en=te))

# crit-SQ14 難：玻璃上的一層水
ng, nw, th = 1.50, 1.33, 55.0
Cgw = asind(nw / ng)
rw = asind(ng * sind(th) / nw)
Cw = asind(1 / nw)
thmin = asind(1 / ng)
Q.append(sq(T, 3,
    r'一塊玻璃（折射率 1.50）的頂面上有一層水（折射率 1.33），水面上是空氣，各界面互相平行。玻璃內的一條光線以入射角 $\theta=55.0^\circ$ 射到玻璃–水界面上的 P 點，如圖所示。',
    r'A layer of water (refractive index 1.33) lies on top of a glass block (refractive index 1.50), with air above the water. All boundaries are parallel. A ray in the glass strikes the glass–water boundary at P at an angle of incidence $\theta=55.0^\circ$, as shown.',
    [P(1, 2, r'求玻璃–水界面的臨界角。', r'Find the critical angle of the glass–water boundary.',
       r'$C=\sin^{-1}\dfrac{1.33}{1.50}=%s^\circ$ \quad 1A' % d1(Cgw), r'$C=\sin^{-1}\dfrac{1.33}{1.50}=%s^\circ$ \quad 1A' % d1(Cgw), '1A'),
     P(2, 3, r'求光線在水中的折射角。', r'Find the angle of refraction in the water.',
       r'$1.50\sin55.0^\circ=1.33\sin\phi$ \quad 1M\\ $\phi=%s^\circ$ \quad 1A' % d1(rw), r'$1.50\sin55.0^\circ=1.33\sin\phi$ \quad 1M\\ $\phi=%s^\circ$ \quad 1A' % d1(rw), '1M+1A'),
     P(2, 3, r'光線會否由水面射出空氣？試加以解釋。', r'Will the ray emerge from the water surface into air? Explain.',
       r'水面的入射角 $=%s^\circ$，水–空氣臨界角 $=%s^\circ$。 \quad 1\\ 入射角大於臨界角，光線全內反射，不會射出。 \quad 1' % (d1(rw), d1(Cw)),
       r'Angle of incidence at the water surface $=%s^\circ$; water–air critical angle $=%s^\circ$. \quad 1\\ The angle of incidence exceeds the critical angle, so the ray is totally internally reflected and does not emerge. \quad 1' % (d1(rw), d1(Cw)), '1+1'),
     P(2, 3, r'求 $\theta$ 的最小值，使沒有光能由水面射出空氣。', r'Find the minimum value of $\theta$ for which no light can emerge from the water surface into air.',
       r'剛好不能射出時，$1.33\sin\phi=1$，所以 $1.50\sin\theta=1.33\sin\phi=1$ \quad 1M\\ $\theta=%s^\circ$ \quad 1A' % d1(thmin),
       r'When the ray just cannot emerge, $1.33\sin\phi=1$, so $1.50\sin\theta=1.33\sin\phi=1$ \quad 1M\\ $\theta=%s^\circ$ \quad 1A' % d1(thmin), '1M+1A')],
    **figs(layers, th)))

# crit-SQ15 易：液體中光源發出三條光線
n = 1.45
C = asind(1 / n)
rP = asind(n * sind(30))
Q.append(sq(T, 1,
    r'一個細小光源放在一缸液體（折射率 1.45）的底部。光源發出的三條光線 P、Q 和 R 射到液面，入射角分別為 $30.0^\circ$、$%s^\circ$ 和 $55.0^\circ$。' % d1(C),
    r'A small light source is at the bottom of a tank of liquid (refractive index 1.45). Three rays P, Q and R from the source reach the liquid surface at angles of incidence of $30.0^\circ$, $%s^\circ$ and $55.0^\circ$ respectively.' % d1(C),
    [P(1, 2, r'求液體–空氣界面的臨界角。', r'Find the critical angle of the liquid–air boundary.',
       r'$C=\sin^{-1}\dfrac{1}{1.45}=%s^\circ$ \quad 1A' % d1(C), r'$C=\sin^{-1}\dfrac{1}{1.45}=%s^\circ$ \quad 1A' % d1(C), '1A'),
     P(2, 3, r'求光線 P 在空氣中的折射角。', r'Find the angle of refraction of ray P in air.',
       r'$\sin r=1.45\sin30.0^\circ$ \quad 1M\\ $r=%s^\circ$ \quad 1A' % d1(rP), r'$\sin r=1.45\sin30.0^\circ$ \quad 1M\\ $r=%s^\circ$ \quad 1A' % d1(rP), '1M+1A'),
     P(2, 3, r'描述光線 Q 和光線 R 射到液面後的情況。', r'Describe what happens to rays Q and R at the liquid surface.',
       r'Q：入射角等於臨界角，折射光線沿液面前進（另有較強的反射光線）。 \quad 1\\ R：入射角大於臨界角，發生全內反射。 \quad 1',
       r'Q: the angle of incidence equals the critical angle, so the refracted ray travels along the surface (with a strong reflected ray). \quad 1\\ R: the angle of incidence is greater than the critical angle, so it is totally internally reflected. \quad 1', '1+1')]))

# crit-SQ16 易：光速 1.90×10^8
v, lam = 1.90e8, 589
n = c0 / v
C = asind(v / c0)
Q.append(sq(T, 1,
    r'光在某種玻璃中的速率為 $1.90\times10^{8}$ m s$^{-1}$。空氣中光速 $=3.00\times10^{8}$ m s$^{-1}$。',
    r'The speed of light in a type of glass is $1.90\times10^{8}$ m s$^{-1}$. Speed of light in air $=3.00\times10^{8}$ m s$^{-1}$.',
    [P(2, 3, r'求玻璃的折射率。', r'Find the refractive index of the glass.',
       r'$n=\dfrac{c}{v}=\dfrac{3.00\times10^{8}}{1.90\times10^{8}}$ \quad 1M\\ $=%s$ \quad 1A' % sf(n),
       r'$n=\dfrac{c}{v}=\dfrac{3.00\times10^{8}}{1.90\times10^{8}}$ \quad 1M\\ $=%s$ \quad 1A' % sf(n), '1M+1A'),
     P(1, 2, r'求玻璃–空氣界面的臨界角。', r'Find the critical angle of the glass–air boundary.',
       r'$C=\sin^{-1}\dfrac{1}{n}=%s^\circ$ \quad 1A' % d1(C), r'$C=\sin^{-1}\dfrac{1}{n}=%s^\circ$ \quad 1A' % d1(C), '1A'),
     P(2, 3, r'空氣中波長為 589 nm 的黃光進入玻璃。求它在玻璃中的波長。', r'Yellow light of wavelength 589 nm in air enters the glass. Find its wavelength in the glass.',
       r'頻率不變，$\lambda_g=\dfrac{\lambda}{n}=\dfrac{589}{%s}$ \quad 1M\\ $=%s$ nm \quad 1A' % (sf(n), sf(lam * v / c0)),
       r'The frequency is unchanged, $\lambda_g=\dfrac{\lambda}{n}=\dfrac{589}{%s}$ \quad 1M\\ $=%s$ nm \quad 1A' % (sf(n), sf(lam * v / c0)), '1M+1A')]))

# crit-SQ17 中：寶石折射計
nh, th = 1.85, 56.4
ngem = nh * sind(th)
Q.append(sq(T, 2,
    r'寶石鑑定師用折射計找出寶石的折射率。寶石樣本放在一個玻璃半球（折射率 1.85）的平面上。光線沿半徑射向圓心 O，調校入射角 $\theta$，直至折射光線剛好沿玻璃–寶石界面前進，此時 $\theta=56.4^\circ$，如圖所示。下表是幾種寶石的折射率：螢石 1.43、石英 1.54、黃玉 1.62、石榴石 1.76。',
    r'A gemmologist uses a refractometer to find the refractive index of a gem. The gem sample is placed on the flat face of a glass hemisphere (refractive index 1.85). A ray is directed along a radius towards the centre O, and the angle of incidence $\theta$ is adjusted until the refracted ray just travels along the glass–gem boundary. Then $\theta=56.4^\circ$, as shown. The refractive indices of some gems are: fluorite 1.43, quartz 1.54, topaz 1.62, garnet 1.76.',
    [P(2, 3, r'為何玻璃半球的折射率必須大於寶石的折射率？', r'Why must the refractive index of the hemisphere be greater than that of the gem?',
       r'要光由玻璃射向寶石時有臨界角， \quad 1\\ 光必須由光密介質射向光疏介質，即玻璃的折射率較大。 \quad 1',
       r'For a critical angle to exist for light going from the glass to the gem, \quad 1\\ light must go from a denser to a less dense medium, i.e. the glass must have the larger refractive index. \quad 1', '1+1'),
     P(2, 3, r'求寶石的折射率，並由此判斷它是哪一種寶石。', r'Find the refractive index of the gem and hence identify it.',
       r'$n_{\text{寶石}}=1.85\sin56.4^\circ=%s$ \quad 1M\\ 石英 \quad 1A' % sf(ngem),
       r'$n_{\text{gem}}=1.85\sin56.4^\circ=%s$ \quad 1M\\ Quartz \quad 1A' % sf(ngem), '1M+1A'),
     P(1, 2, r'這個折射計能否量度鑽石（折射率 2.42）的折射率？試加以解釋。', r'Can this refractometer measure the refractive index of diamond (refractive index 2.42)? Explain.',
       r'不能，鑽石的折射率大於玻璃，光由玻璃射向鑽石不會有臨界角。 \quad 1',
       r'No. Diamond has a larger index than the glass, so there is no critical angle for light going from the glass to diamond. \quad 1', '1')],
    **{'fig_zh': hemi('zh', th, LAB['zh']['gem'], LAB['zh']['hemi'] + ' $n=1.85$'), 'fig_en': hemi('en', th, LAB['en']['gem'], LAB['en']['hemi'] + ' $n=1.85$')}))

# crit-SQ18 中：液體數據表
n = 1.36
ii = [10, 20, 30, 40, 50]
rr = [asind(n * sind(x)) if n * sind(x) < 1 else None for x in ii]
rs = [d1(x) + '$^\\circ$' if x else '—' for x in rr]
nest = sind(float(d1(rr[2]))) / sind(30)
Cest = asind(1 / float(sf(nest)))
tz = table([(r'液體中的入射角 $i$', ['%d$^\\circ$' % x for x in ii]), (r'空氣中的折射角 $r$', rs)], hw=3.6, cw=1.3)
te = table([(r'angle of incidence $i$ in liquid', ['%d$^\\circ$' % x for x in ii]), (r'angle of refraction $r$ in air', rs)], hw=5.0, cw=1.3)
Q.append(sq(T, 2,
    r'一名學生把一條光線射進一個壁很薄的半圓形容器內的液體，量度光線由液體射出空氣時的入射角 $i$ 及折射角 $r$，結果如下表。入射角為 $50^\circ$ 時，空氣中沒有折射光線。',
    r'A student shines a ray into a liquid in a thin-walled semicircular container and measures the angle of incidence $i$ and the angle of refraction $r$ as the ray leaves the liquid into air. The results are shown in the table. When the angle of incidence is $50^\circ$, there is no refracted ray in air.',
    [P(2, 3, r'用 $i=30^\circ$ 的數據求液體的折射率。', r'Use the data for $i=30^\circ$ to find the refractive index of the liquid.',
       r'$n=\dfrac{\sin%s^\circ}{\sin30^\circ}$ \quad 1M\\ $=%s$ \quad 1A' % (d1(rr[2]), sf(nest)),
       r'$n=\dfrac{\sin%s^\circ}{\sin30^\circ}$ \quad 1M\\ $=%s$ \quad 1A' % (d1(rr[2]), sf(nest)), '1M+1A'),
     P(2, 3, r'求液體–空氣界面的臨界角。', r'Find the critical angle of the liquid–air boundary.',
       r'$\sin C=\dfrac{1}{%s}$ \quad 1M\\ $C=%s^\circ$ \quad 1A' % (sf(nest), d1(Cest)),
       r'$\sin C=\dfrac{1}{%s}$ \quad 1M\\ $C=%s^\circ$ \quad 1A' % (sf(nest), d1(Cest)), '1M+1A'),
     P(1, 2, r'解釋為何 $i=50^\circ$ 時沒有折射光線。', r'Explain why there is no refracted ray when $i=50^\circ$.',
       r'$50^\circ$ 大於臨界角，光線在液面發生全內反射。 \quad 1', r'$50^\circ$ is greater than the critical angle, so the ray is totally internally reflected at the surface. \quad 1', '1')],
    fig_zh=tz, fig_en=te))

# crit-SQ19 中：A 與 B 之間掠射
nA, i = 1.62, 58.0
nB = nA * sind(i)
vB = c0 / nB
rA = asind(nB * sind(i) / nA)
Q.append(sq(T, 2,
    r'介質 A 的折射率為 1.62。A 內的一條光線以入射角 $58.0^\circ$ 射到 A 與另一介質 B 的界面時，折射光線剛好沿界面前進。空氣中光速 $=3.00\times10^{8}$ m s$^{-1}$。',
    r'Medium A has a refractive index of 1.62. When a ray in A strikes the boundary between A and another medium B at an angle of incidence of $58.0^\circ$, the refracted ray just travels along the boundary. Speed of light in air $=3.00\times10^{8}$ m s$^{-1}$.',
    [P(2, 3, r'求 B 的折射率。', r'Find the refractive index of B.',
       r'$\sin58.0^\circ=\dfrac{n_B}{1.62}$ \quad 1M\\ $n_B=%s$ \quad 1A' % sf(nB), r'$\sin58.0^\circ=\dfrac{n_B}{1.62}$ \quad 1M\\ $n_B=%s$ \quad 1A' % sf(nB), '1M+1A'),
     P(2, 3, r'求光在 B 中的速率。', r'Find the speed of light in B.',
       r'$v=\dfrac{3.00\times10^{8}}{%s}$ \quad 1M\\ $=%s$ m s$^{-1}$（用未捨入的 $n_B$ 計得 $%s$ m s$^{-1}$ 亦可） \quad 1A' % (sf(nB), sci(c0 / float(sf(nB))), sci(vB)),
       r'$v=\dfrac{3.00\times10^{8}}{%s}$ \quad 1M\\ $=%s$ m s$^{-1}$ (accept $%s$ m s$^{-1}$ using the unrounded $n_B$) \quad 1A' % (sf(nB), sci(c0 / float(sf(nB))), sci(vB)), '1M+1A'),
     P(2, 3, r'另一條光線在 B 內以入射角 $58.0^\circ$ 射到同一界面。求它在 A 內的折射角。', r'Another ray in B strikes the same boundary at an angle of incidence of $58.0^\circ$. Find its angle of refraction in A.',
       r'$n_B\sin58.0^\circ=1.62\sin r$，其中 $n_B=1.62\sin58.0^\circ$，所以 $\sin r=\sin^2 58.0^\circ$ \quad 1M\\ $r=%s^\circ$（用捨入後的 $n_B=%s$ 計得 $%s^\circ$ 亦可） \quad 1A' % (d1(rA), sf(nB), d1(asind(float(sf(nB)) * sind(i) / nA))),
       r'$n_B\sin58.0^\circ=1.62\sin r$, where $n_B=1.62\sin58.0^\circ$, so $\sin r=\sin^2 58.0^\circ$ \quad 1M\\ $r=%s^\circ$ (accept $%s^\circ$ using the rounded $n_B=%s$) \quad 1A' % (d1(rA), d1(asind(float(sf(nB)) * sind(i) / nA)), sf(nB)), '1M+1A')]))

# crit-SQ20 中：冰在水中
ni, nw = 1.31, 1.33
C = asind(ni / nw)
Q.append(sq(T, 2,
    r'冰的折射率為 1.31，水的折射率為 1.33。一塊透明的冰浮在一杯水中。',
    r'The refractive index of ice is 1.31 and that of water is 1.33. A clear block of ice floats in a glass of water.',
    [P(2, 2, r'在冰–水界面，光由冰射向水或由水射向冰，哪一個方向可能發生全內反射？試加以解釋。', r'At the ice–water boundary, for which direction (ice to water, or water to ice) can total internal reflection occur? Explain.',
       r'由水射向冰 \quad 1\\ 水的折射率較大，光由光密射向光疏介質才可能全內反射。 \quad 1',
       r'From water to ice \quad 1\\ Water has the larger index; total internal reflection is possible only from a denser to a less dense medium. \quad 1', '1+1'),
     P(2, 3, r'求冰–水界面的臨界角。', r'Find the critical angle of the ice–water boundary.',
       r'$\sin C=\dfrac{1.31}{1.33}$ \quad 1M\\ $C=%s^\circ$ \quad 1A' % d1(C), r'$\sin C=\dfrac{1.31}{1.33}$ \quad 1M\\ $C=%s^\circ$ \quad 1A' % d1(C), '1M+1A'),
     P(2, 3, r'在水中的冰塊邊界不容易看見。試加以解釋。', r'The edges of the ice block in the water are hard to see. Explain.',
       r'冰與水的折射率非常接近，光線經過界面時幾乎不偏折， \quad 1\\ 而且臨界角很大，很少全內反射，反射的光很弱，所以界面不明顯。 \quad 1',
       r'The refractive indices of ice and water are very close, so rays hardly bend at the boundary, \quad 1\\ and the critical angle is very large, so there is little total internal reflection and very weak reflection; the boundary is not obvious. \quad 1', '1+1')]))

# =====================================================================
# crit 臨界角：S 13
# =====================================================================
T = 'crit'

n = 1.38
C = asind(1 / n)
Q.append(s(T, 1, 2, 3,
    r'某種透明膠的折射率為 1.38。求膠–空氣界面的臨界角。',
    r'A transparent gel has a refractive index of 1.38. Find the critical angle of the gel–air boundary.',
    r'$\sin C=\dfrac{1}{1.38}$ \quad 1M\\ $C=%s^\circ$ \quad 1A' % d1(C),
    r'$\sin C=\dfrac{1}{1.38}$ \quad 1M\\ $C=%s^\circ$ \quad 1A' % d1(C)))

C = 33.0
n = 1 / sind(C)
Q.append(s(T, 1, 2, 3,
    r'某種晶體與空氣界面的臨界角為 $33.0^\circ$。求晶體的折射率。',
    r'The critical angle of the boundary between a crystal and air is $33.0^\circ$. Find the refractive index of the crystal.',
    r'$n=\dfrac{1}{\sin33.0^\circ}$ \quad 1M\\ $=%s$ \quad 1A' % sf(n),
    r'$n=\dfrac{1}{\sin33.0^\circ}$ \quad 1M\\ $=%s$ \quad 1A' % sf(n)))

v = 1.66e8
C = asind(v / c0)
Q.append(s(T, 1, 2, 3,
    r'光在某種玻璃中的速率為 $1.66\times10^{8}$ m s$^{-1}$。求玻璃–空氣界面的臨界角。（空氣中光速 $=3.00\times10^{8}$ m s$^{-1}$）',
    r'The speed of light in a type of glass is $1.66\times10^{8}$ m s$^{-1}$. Find the critical angle of the glass–air boundary. (Speed of light in air $=3.00\times10^{8}$ m s$^{-1}$)',
    r'$\sin C=\dfrac{1}{n}=\dfrac{v}{c}=\dfrac{1.66}{3.00}$ \quad 1M\\ $C=%s^\circ$ \quad 1A' % d1(C),
    r'$\sin C=\dfrac{1}{n}=\dfrac{v}{c}=\dfrac{1.66}{3.00}$ \quad 1M\\ $C=%s^\circ$ \quad 1A' % d1(C)))

C = 44.0
v = c0 * sind(C)
Q.append(s(T, 2, 2, 3,
    r'某種塑膠與空氣界面的臨界角為 $44.0^\circ$。求光在這種塑膠中的速率。（空氣中光速 $=3.00\times10^{8}$ m s$^{-1}$）',
    r'The critical angle of the boundary between a plastic and air is $44.0^\circ$. Find the speed of light in the plastic. (Speed of light in air $=3.00\times10^{8}$ m s$^{-1}$)',
    r'$v=\dfrac{c}{n}=c\sin C=(3.00\times10^{8})\sin44.0^\circ$ \quad 1M\\ $=%s$ m s$^{-1}$ \quad 1A' % sci(v),
    r'$v=\dfrac{c}{n}=c\sin C=(3.00\times10^{8})\sin44.0^\circ$ \quad 1M\\ $=%s$ m s$^{-1}$ \quad 1A' % sci(v)))

n1, n2 = 1.58, 1.51
C = asind(n2 / n1)
Q.append(s(T, 1, 2, 3,
    r'一條光纖的纖芯折射率為 1.58，包層折射率為 1.51。求纖芯–包層界面的臨界角。',
    r'An optical fibre has a core of refractive index 1.58 and cladding of refractive index 1.51. Find the critical angle of the core–cladding boundary.',
    r'$\sin C=\dfrac{1.51}{1.58}$ \quad 1M\\ $C=%s^\circ$ \quad 1A' % d1(C),
    r'$\sin C=\dfrac{1.51}{1.58}$ \quad 1M\\ $C=%s^\circ$ \quad 1A' % d1(C)))

ng, C = 1.54, 66.0
nl = ng * sind(C)
Q.append(s(T, 2, 2, 3,
    r'一塊折射率為 1.54 的玻璃浸在某油中，玻璃–油界面的臨界角為 $66.0^\circ$。求油的折射率。',
    r'A glass block of refractive index 1.54 is immersed in an oil. The critical angle of the glass–oil boundary is $66.0^\circ$. Find the refractive index of the oil.',
    r'$\sin66.0^\circ=\dfrac{n_{\text{油}}}{1.54}$ \quad 1M\\ $n_{\text{油}}=%s$ \quad 1A' % sf(nl),
    r'$\sin66.0^\circ=\dfrac{n_{\text{oil}}}{1.54}$ \quad 1M\\ $n_{\text{oil}}=%s$ \quad 1A' % sf(nl)))

CX, CY = 38.0, 52.0
C = asind(sind(CX) / sind(CY))
Q.append(s(T, 2, 3, 4,
    r'介質 X 和介質 Y 與空氣界面的臨界角分別為 $38.0^\circ$ 和 $52.0^\circ$。求光由 X 射向 X–Y 界面時的臨界角。',
    r'The critical angles of the boundaries of medium X and medium Y with air are $38.0^\circ$ and $52.0^\circ$ respectively. Find the critical angle for light in X travelling towards the X–Y boundary.',
    r'$n_X=\dfrac{1}{\sin38.0^\circ}=%s$，$n_Y=\dfrac{1}{\sin52.0^\circ}=%s$ \quad 1M\\ $\sin C=\dfrac{n_Y}{n_X}=\dfrac{\sin38.0^\circ}{\sin52.0^\circ}$ \quad 1M\\ $C=%s^\circ$ \quad 1A' % (sf(1 / sind(CX)), sf(1 / sind(CY)), d1(C)),
    r'$n_X=\dfrac{1}{\sin38.0^\circ}=%s$, $n_Y=\dfrac{1}{\sin52.0^\circ}=%s$ \quad 1M\\ $\sin C=\dfrac{n_Y}{n_X}=\dfrac{\sin38.0^\circ}{\sin52.0^\circ}$ \quad 1M\\ $C=%s^\circ$ \quad 1A' % (sf(1 / sind(CX)), sf(1 / sind(CY)), d1(C))))

i, r = 24.0, 37.0
n = sind(r) / sind(i)
C = asind(1 / n)
Q.append(s(T, 2, 3, 4,
    r'一條光線在某透明物料內以入射角 $24.0^\circ$ 射到物料–空氣界面，在空氣中的折射角為 $37.0^\circ$。求物料–空氣界面的臨界角。',
    r'A ray in a transparent material reaches the material–air boundary at an angle of incidence of $24.0^\circ$, and the angle of refraction in air is $37.0^\circ$. Find the critical angle of the material–air boundary.',
    r'$n=\dfrac{\sin37.0^\circ}{\sin24.0^\circ}=%s$ \quad 1M\\ $\sin C=\dfrac{1}{n}$ \quad 1M\\ $C=%s^\circ$ \quad 1A' % (sf(n), d1(C)),
    r'$n=\dfrac{\sin37.0^\circ}{\sin24.0^\circ}=%s$ \quad 1M\\ $\sin C=\dfrac{1}{n}$ \quad 1M\\ $C=%s^\circ$ \quad 1A' % (sf(n), d1(C))))

nw, D = 1.33, 1.2
C = asind(1 / nw)
R = D * tand(C)
A = math.pi * R ** 2
Q.append(s(T, 3, 3, 4,
    r'一盞細小的燈放在水池（水的折射率 1.33）底部，燈與平靜的水面相距 1.2 m。燈光只能經水面上燈正上方的一個圓形範圍射出空氣。求這個圓形範圍的面積。',
    r'A small lamp is at the bottom of a pond (refractive index of water 1.33), 1.2 m below the calm surface. Light from the lamp can emerge into air only through a circular region of the surface directly above the lamp. Find the area of this region.',
    r'$C=\sin^{-1}\dfrac{1}{1.33}=%s^\circ$ \quad 1M\\ 半徑 $=1.2\tan%s^\circ=%s$ m \quad 1M\\ 面積 $=\pi R^2=%s$ m$^2$（用 $R=%s$ m 計得 $%s$ m$^2$ 亦可） \quad 1A' % (d1(C), d1(C), sf(R), sf(A), sf(R), sf(math.pi * float(sf(R)) ** 2)),
    r'$C=\sin^{-1}\dfrac{1}{1.33}=%s^\circ$ \quad 1M\\ Radius $=1.2\tan%s^\circ=%s$ m \quad 1M\\ Area $=\pi R^2=%s$ m$^2$ (accept $%s$ m$^2$ using $R=%s$ m) \quad 1A' % (d1(C), d1(C), sf(R), sf(A), sf(math.pi * float(sf(R)) ** 2), sf(R))))

C, lam = 40.0, 589
lg = lam * sind(C)
Q.append(s(T, 2, 2, 3,
    r'某種玻璃與空氣界面的臨界角為 $40.0^\circ$。空氣中波長為 589 nm 的光進入玻璃。求光在玻璃中的波長。',
    r'The critical angle of the boundary between a type of glass and air is $40.0^\circ$. Light of wavelength 589 nm in air enters the glass. Find its wavelength in the glass.',
    r'$n=\dfrac{1}{\sin40.0^\circ}$，頻率不變 \quad 1M\\ $\lambda_g=\dfrac{589}{n}=589\sin40.0^\circ=%s$ nm \quad 1A' % sf(lg),
    r'$n=\dfrac{1}{\sin40.0^\circ}$, frequency unchanged \quad 1M\\ $\lambda_g=\dfrac{589}{n}=589\sin40.0^\circ=%s$ nm \quad 1A' % sf(lg)))

C, i = 42.0, 30.0
r = asind(sind(i) / sind(C))
Q.append(s(T, 2, 2, 3,
    r'某透明物料與空氣界面的臨界角為 $42.0^\circ$。物料內的一條光線以入射角 $30.0^\circ$ 射到物料–空氣界面。求空氣中的折射角。',
    r'The critical angle of the boundary between a transparent material and air is $42.0^\circ$. A ray in the material reaches the material–air boundary at an angle of incidence of $30.0^\circ$. Find the angle of refraction in air.',
    r'$n=\dfrac{1}{\sin42.0^\circ}$，$\sin r=n\sin30.0^\circ=\dfrac{\sin30.0^\circ}{\sin42.0^\circ}$ \quad 1M\\ $r=%s^\circ$ \quad 1A' % d1(r),
    r'$n=\dfrac{1}{\sin42.0^\circ}$, $\sin r=n\sin30.0^\circ=\dfrac{\sin30.0^\circ}{\sin42.0^\circ}$ \quad 1M\\ $r=%s^\circ$ \quad 1A' % d1(r)))

ng, nw, i = 1.52, 1.33, 55.0
C = asind(nw / ng)
r = asind(ng * sind(i) / nw)
Q.append(s(T, 3, 3, 4,
    r'魚缸玻璃壁（折射率 1.52）內的一條光線以入射角 $55.0^\circ$ 射到玻璃–水界面（水的折射率 1.33）。判斷光線會否發生全內反射；若不會，求它在水中的折射角。',
    r'A ray in the glass wall of a fish tank (refractive index 1.52) strikes the glass–water boundary (refractive index of water 1.33) at an angle of incidence of $55.0^\circ$. Determine whether total internal reflection occurs; if not, find the angle of refraction in the water.',
    r'$C=\sin^{-1}\dfrac{1.33}{1.52}=%s^\circ$ \quad 1M\\ $55.0^\circ<C$，不會全內反射 \quad 1\\ $1.52\sin55.0^\circ=1.33\sin r$，$r=%s^\circ$ \quad 1A' % (d1(C), d1(r)),
    r'$C=\sin^{-1}\dfrac{1.33}{1.52}=%s^\circ$ \quad 1M\\ $55.0^\circ<C$, so no total internal reflection \quad 1\\ $1.52\sin55.0^\circ=1.33\sin r$, $r=%s^\circ$ \quad 1A' % (d1(C), d1(r))))

n = 1.92
C = asind(1 / n)
Q.append(s(T, 1, 2, 3,
    r'鋯石是一種寶石，它的折射率為 %s。求鋯石–空氣界面的臨界角。' % sf(n),
    r'Zircon is a gemstone with a refractive index of %s. Find the critical angle of the zircon–air boundary.' % sf(n),
    r'$\sin C=\dfrac{1}{%s}$ \quad 1M\\ $C=%s^\circ$ \quad 1A' % (sf(n), d1(C)),
    r'$\sin C=\dfrac{1}{%s}$ \quad 1M\\ $C=%s^\circ$ \quad 1A' % (sf(n), d1(C))))

# =====================================================================
# app 全內反射的應用：SQ 10
# =====================================================================
T = 'app'

# app-SQ1 易：光纖 1.50/1.46，入射角 80°
n1, n2, i = 1.50, 1.46, 80.0
C = asind(n2 / n1)
Q.append(sq(T, 1,
    r'圖中所示為一條筆直光纖的一部分。纖芯的折射率為 1.50，包層的折射率為 1.46。纖芯內的一條光線以入射角 $80.0^\circ$ 射到纖芯–包層界面。',
    r'The figure shows part of a straight optical fibre. The core has refractive index 1.50 and the cladding has refractive index 1.46. A ray in the core strikes the core–cladding boundary at an angle of incidence of $80.0^\circ$.',
    [P(2, 3, r'求纖芯–包層界面的臨界角。', r'Find the critical angle of the core–cladding boundary.',
       r'$\sin C=\dfrac{1.46}{1.50}$ \quad 1M\\ $C=%s^\circ$ \quad 1A' % d1(C), r'$\sin C=\dfrac{1.46}{1.50}$ \quad 1M\\ $C=%s^\circ$ \quad 1A' % d1(C), '1M+1A'),
     P(1, 2, r'光線會否發生全內反射？試加以解釋。', r'Will the ray undergo total internal reflection? Explain.',
       r'會，因為 $80.0^\circ$ 大於臨界角，且光由光密射向光疏介質。 \quad 1', r'Yes, because $80.0^\circ$ is greater than the critical angle and light goes from a denser to a less dense medium. \quad 1', '1'),
     P(2, 3, r'有人說：「纖芯直接接觸空氣時臨界角較小，所以不需要包層。」指出這說法的問題。', r'Someone says, “The critical angle is smaller when the core is in direct contact with air, so the cladding is not needed.” Point out the problem with this statement.',
       r'沒有包層時，光纖互相接觸、沾上油污或刮花的地方，界面另一邊的物質改變， \quad 1\\ 光線在該處可能不能全內反射而漏出；包層保護纖芯表面，確保界面情況不變。 \quad 1',
       r'Without cladding, where fibres touch each other, get dirty or scratched, the material on the other side of the boundary changes, \quad 1\\ so the ray may not be totally internally reflected there and leaks out; the cladding protects the core surface and keeps the boundary unchanged. \quad 1', '1+1')],
    **figs(fibre, 90 - i, '$n=1.50$', '$n=1.46$', lab_i=r'$80.0^\circ$')))

# app-SQ2 難：光纖端面
n1, n2, i = 1.55, 1.45, 30.0
r = asind(sind(i) / n1)
inc = 90 - r
C = asind(n2 / n1)
rm = 90 - C
im = asind(n1 * sind(rm))
Q.append(sq(T, 3,
    r'空氣中的一條光線以入射角 $30^\circ$ 射到一條光纖平端面的中心，如圖所示。纖芯的折射率為 1.55，包層的折射率為 1.45，端面與光纖的軸垂直。',
    r'A ray in air strikes the centre of the flat end face of an optical fibre at an angle of incidence of $30^\circ$, as shown. The core has refractive index 1.55 and the cladding has refractive index 1.45. The end face is perpendicular to the axis.',
    [P(2, 3, r'求光線在端面的折射角。', r'Find the angle of refraction at the end face.',
       r'$\sin30^\circ=1.55\sin r$ \quad 1M\\ $r=%s^\circ$ \quad 1A' % d1(r), r'$\sin30^\circ=1.55\sin r$ \quad 1M\\ $r=%s^\circ$ \quad 1A' % d1(r), '1M+1A'),
     P(1, 2, r'求光線在纖芯–包層界面的入射角 $\theta$。', r'Find the angle of incidence $\theta$ at the core–cladding boundary.',
       r'$\theta=90^\circ-%s^\circ=%s^\circ$ \quad 1A' % (d1(r), d1(inc)), r'$\theta=90^\circ-%s^\circ=%s^\circ$ \quad 1A' % (d1(r), d1(inc)), '1A'),
     P(2, 3, r'求纖芯–包層界面的臨界角，並判斷光線會否發生全內反射。', r'Find the critical angle of the core–cladding boundary and determine whether total internal reflection occurs.',
       r'$C=\sin^{-1}\dfrac{1.45}{1.55}=%s^\circ$ \quad 1\\ $\theta>C$，會發生全內反射 \quad 1' % d1(C),
       r'$C=\sin^{-1}\dfrac{1.45}{1.55}=%s^\circ$ \quad 1\\ $\theta>C$, so total internal reflection occurs \quad 1' % d1(C), '1+1'),
     P(2, 3, r'求在端面的最大入射角，使進入纖芯的光線仍能在纖芯–包層界面全內反射。', r'Find the maximum angle of incidence at the end face for which the ray entering the core can still be totally internally reflected at the core–cladding boundary.',
       r'端面的最大折射角 $=90^\circ-%s^\circ=%s^\circ$ \quad 1M\\ $\sin i=1.55\sin%s^\circ$，$i=%s^\circ$ \quad 1A' % (d1(C), d1(rm), d1(rm), d1(im)),
       r'Maximum angle of refraction at the end face $=90^\circ-%s^\circ=%s^\circ$ \quad 1M\\ $\sin i=1.55\sin%s^\circ$, $i=%s^\circ$ \quad 1A' % (d1(C), d1(rm), d1(rm), d1(im)), '1M+1A')],
    **figs(fibre_end, i, '$n=1.55$', '$n=1.45$', r, r'$30^\circ$', show_inner=r'$\theta$')))

# app-SQ3 易：稜鏡潛望鏡
Q.append(sq(T, 1,
    r'圖中所示為一個稜鏡潛望鏡，內有兩塊直角等腰玻璃稜鏡。來自物體的光線垂直射入上面的稜鏡，在 P 點反射後向下射到下面的稜鏡，在 Q 點再反射後射到眼睛。',
    r'The figure shows a prism periscope containing two right-angled isosceles glass prisms. A ray from an object enters the upper prism normally, is reflected at P down to the lower prism, and is reflected again at Q to the eye.',
    [P(1, 2, r'光線在 P 點的入射角是多少？', r'What is the angle of incidence at P?',
       r'$45^\circ$ \quad 1', r'$45^\circ$ \quad 1', '1'),
     P(2, 3, r'要光線在 P 點發生全內反射，玻璃的折射率最少是多少？', r'What is the minimum refractive index of the glass for total internal reflection at P?',
       r'需 $C<45^\circ$，$\dfrac{1}{n}<\sin45^\circ$ \quad 1M\\ $n>%s$ \quad 1A' % sf(1 / sind(45)), r'Need $C<45^\circ$, $\dfrac{1}{n}<\sin45^\circ$ \quad 1M\\ $n>%s$ \quad 1A' % sf(1 / sind(45)), '1M+1A'),
     P(2, 3, r'寫出用稜鏡代替平面鏡的兩個好處。', r'State two advantages of using prisms instead of plane mirrors.',
       r'任何兩項：全內反射幾乎反射所有光，像較光亮；不會形成多個像；不需鍍銀，反射面不會變壞。 \quad 1+1',
       r'Any two: total internal reflection reflects almost all the light, so the image is brighter; no multiple images are formed; no silvering is needed, so the reflecting surface does not deteriorate. \quad 1+1', '1+1')],
    **figs(periscope)))

# app-SQ4 中：鑽石與玻璃仿製品
nd, ng, a = 2.42, 1.52, 40.0
Cd, Cg = asind(1 / nd), asind(1 / ng)
Q.append(sq(T, 2,
    r'圖中所示為一顆寶石的簡化切面。一條光線垂直射入頂面，然後以入射角 $40^\circ$ 射到底部的切面 P，若在 P 點全內反射，便會以入射角 $60^\circ$ 射到另一切面 Q。寶石可能是鑽石（折射率 2.42）或玻璃仿製品（折射率 1.52）。',
    r'The figure shows a simplified cross-section of a gem. A ray enters the top face normally and strikes the bottom facet P at an angle of incidence of $40^\circ$. If it is totally internally reflected at P, it strikes another facet Q at an angle of incidence of $60^\circ$. The gem may be a diamond (refractive index 2.42) or a glass imitation (refractive index 1.52).',
    [P(2, 3, r'分別求鑽石和玻璃與空氣界面的臨界角。', r'Find the critical angles of diamond and of glass with air.',
       r'鑽石：$\sin^{-1}\dfrac{1}{2.42}=%s^\circ$ \quad 1\\ 玻璃：$\sin^{-1}\dfrac{1}{1.52}=%s^\circ$ \quad 1' % (d1(Cd), d1(Cg)),
       r'Diamond: $\sin^{-1}\dfrac{1}{2.42}=%s^\circ$ \quad 1\\ Glass: $\sin^{-1}\dfrac{1}{1.52}=%s^\circ$ \quad 1' % (d1(Cd), d1(Cg)), '1+1'),
     P(2, 3, r'描述兩種寶石內的光線在 P 點的情況。', r'Describe what happens to the ray at P in each gem.',
       r'鑽石：$40^\circ>%s^\circ$，全內反射。 \quad 1\\ 玻璃：$40^\circ<%s^\circ$，光線有部分由底部折射射出（漏光）。 \quad 1' % (d1(Cd), d1(Cg)),
       r'Diamond: $40^\circ>%s^\circ$, total internal reflection. \quad 1\\ Glass: $40^\circ<%s^\circ$, part of the ray is refracted out through the bottom (light leaks). \quad 1' % (d1(Cd), d1(Cg)), '1+1'),
     P(1, 2, r'由此解釋為何由頂部看，鑽石比玻璃仿製品明亮閃爍。', r'Hence explain why a diamond looks brighter and sparkles more than the glass imitation when viewed from the top.',
       r'鑽石內的光線在 P、Q 都全內反射，大部分光由頂部射出；玻璃仿製品的光有部分由底部漏走。 \quad 1',
       r'In the diamond the ray is totally internally reflected at both P and Q and most light leaves through the top, while in the imitation some light leaks out through the bottom. \quad 1', '1')],
    **figs(gem, a, ilabs=[r'$40^\circ$', r'$60^\circ$'])))

# app-SQ5 易：內窺鏡
Q.append(sq(T, 1,
    r'醫生用內窺鏡檢查病人的胃部。內窺鏡內有兩束可彎曲的光纖。',
    r'A doctor examines a patient’s stomach with an endoscope. The endoscope contains two bundles of flexible optical fibres.',
    [P(2, 3, r'說明兩束光纖各自的用途。', r'State the function of each bundle of fibres.',
       r'一束把光源的光送進胃部照明。 \quad 1\\ 另一束把胃部的影像傳回目鏡（或攝影機）。 \quad 1',
       r'One bundle carries light from the source into the stomach for illumination. \quad 1\\ The other carries the image of the stomach back to the eyepiece (or camera). \quad 1', '1+1'),
     P(2, 3, r'光在光纖內如何由一端傳到另一端？', r'How does light travel from one end of a fibre to the other?',
       r'光線在纖芯–包層界面的入射角大於臨界角， \quad 1\\ 不斷發生全內反射，沿光纖前進。 \quad 1',
       r'The angle of incidence at the core–cladding boundary is greater than the critical angle, \quad 1\\ so the light is totally internally reflected again and again along the fibre. \quad 1', '1+1'),
     P(2, 3, r'解釋為何內窺鏡不可彎得太急。', r'Explain why the endoscope must not be bent too sharply.',
       r'彎得太急時，光線射到外壁的入射角變小，可能小於臨界角， \quad 1\\ 光線不能全內反射，部分光漏出，影像變暗。 \quad 1',
       r'If bent too sharply, the angle of incidence at the outer wall becomes smaller and may be less than the critical angle, \quad 1\\ so total internal reflection fails, some light leaks out and the image becomes dim. \quad 1', '1+1')]))

# app-SQ6 難：光脈衝在通訊光纖中的時間差
Lf, n1, n2 = 5.0e3, 1.48, 1.46
C = asind(n2 / n1)
t1 = Lf * n1 / c0
t2 = t1 * n1 / n2
dt = t2 - t1
Q.append(sq(T, 3,
    r'一條長 5.0 km 的筆直通訊光纖，纖芯折射率為 1.48，包層折射率為 1.46。一個光脈衝內，有些光沿光纖的軸前進，有些光以剛好等於臨界角 $C$ 的入射角在界面來回全內反射，如圖所示（不按比例）。空氣中光速 $=3.00\times10^{8}$ m s$^{-1}$。',
    r'A straight communication optical fibre is 5.0 km long. The core has refractive index 1.48 and the cladding 1.46. In a light pulse, some light travels along the axis while some is totally internally reflected back and forth with an angle of incidence just equal to the critical angle $C$, as shown (not to scale). Speed of light in air $=3.00\times10^{8}$ m s$^{-1}$.',
    [P(1, 2, r'求臨界角 $C$。', r'Find the critical angle $C$.',
       r'$C=\sin^{-1}\dfrac{1.46}{1.48}=%s^\circ$ \quad 1A' % d1(C), r'$C=\sin^{-1}\dfrac{1.46}{1.48}=%s^\circ$ \quad 1A' % d1(C), '1A'),
     P(2, 3, r'求沿軸前進的光通過光纖所需的時間。', r'Find the time taken by the light travelling along the axis to pass through the fibre.',
       r'$v=\dfrac{3.00\times10^{8}}{1.48}$ \quad 1M\\ $t=\dfrac{5.0\times10^{3}}{v}=%s$ s \quad 1A' % sci(t1),
       r'$v=\dfrac{3.00\times10^{8}}{1.48}$ \quad 1M\\ $t=\dfrac{5.0\times10^{3}}{v}=%s$ s \quad 1A' % sci(t1), '1M+1A'),
     P(2, 3, r'以入射角 $C$ 反射的光，實際走過的路程是 $\dfrac{5.0\ \text{km}}{\sin C}$。求兩部分光到達另一端的時間差。', r'The light reflected at angle of incidence $C$ actually travels a distance of $\dfrac{5.0\ \text{km}}{\sin C}$. Find the difference in arrival times of the two parts of the light.',
       r'$t^{\prime}=\dfrac{%s}{\sin C}=%s$ s \quad 1M\\ 時間差 $=%s$ s \quad 1A' % (sci(t1), sci(t2), sci(dt)),
       r'$t^{\prime}=\dfrac{%s}{\sin C}=%s$ s \quad 1M\\ Time difference $=%s$ s \quad 1A' % (sci(t1), sci(t2), sci(dt)), '1M+1A'),
     P(1, 2, r'若包層的折射率更接近纖芯的折射率，時間差會增大還是減小？', r'If the refractive index of the cladding were closer to that of the core, would the time difference increase or decrease?',
       r'減小（臨界角更接近 $90^\circ$，反射光的路程更接近軸的長度）。 \quad 1', r'Decrease (the critical angle is closer to $90^\circ$, so the path of the reflected light is closer to the axial length). \quad 1', '1')],
    **figs(fibre, 90 - C, '$n=1.48$', '$n=1.46$', lab_i=r'$C$')))

# app-SQ7 中：亞克力導光棒
n, iP, iQ = 1.49, 50.0, 38.0
C = asind(1 / n)
rQ = asind(n * sind(iQ))
Q.append(sq(T, 2,
    r'某廣告牌用一枝亞克力棒（折射率 1.49）把 LED 的光引到字母上，亞克力棒四周是空氣。棒內的一條光線先以入射角 $50^\circ$ 射到棒壁上的 P 點；在棒彎曲的地方，光線以入射角 $38^\circ$ 射到棒壁上的 Q 點。',
    r'A sign uses an acrylic rod (refractive index 1.49), surrounded by air, to guide light from an LED to the letters. A ray in the rod first strikes the wall at P at an angle of incidence of $50^\circ$; where the rod is bent, the ray strikes the wall at Q at an angle of incidence of $38^\circ$.',
    [P(1, 2, r'求亞克力–空氣界面的臨界角。', r'Find the critical angle of the acrylic–air boundary.',
       r'$C=\sin^{-1}\dfrac{1}{1.49}=%s^\circ$ \quad 1A' % d1(C), r'$C=\sin^{-1}\dfrac{1}{1.49}=%s^\circ$ \quad 1A' % d1(C), '1A'),
     P(1, 2, r'光線在 P 點會怎樣？', r'What happens to the ray at P?',
       r'$50^\circ>C$，發生全內反射。 \quad 1', r'$50^\circ>C$, so it is totally internally reflected. \quad 1', '1'),
     P(2, 3, r'光線在 Q 點有部分射出空氣。求它的折射角。', r'Part of the ray emerges into air at Q. Find its angle of refraction.',
       r'$\sin r=1.49\sin38^\circ$ \quad 1M\\ $r=%s^\circ$ \quad 1A' % d1(rQ), r'$\sin r=1.49\sin38^\circ$ \quad 1M\\ $r=%s^\circ$ \quad 1A' % d1(rQ), '1M+1A'),
     P(1, 2, r'建議一個方法減少光在彎曲處漏出。', r'Suggest one way to reduce the light leaking out at the bend.',
       r'把棒彎得較平緩（彎曲半徑較大），或用折射率較大的物料。 \quad 1', r'Bend the rod more gently (larger radius of curvature), or use a material of larger refractive index. \quad 1', '1')]))

# app-SQ8 中：水平儀內的直角稜鏡
n, nw = 1.45, 1.33
C = asind(1 / n)
Cw = asind(nw / n)
rw = asind(n * sind(45) / nw)
Q.append(sq(T, 2,
    r'一部激光水平儀用一塊直角等腰稜鏡（折射率 1.45）把激光轉向。激光垂直射入稜鏡的一個短面，然後以入射角 $45^\circ$ 射到斜面上的 X 點，如圖所示。斜面下面原本是空氣。',
    r'A laser level uses a right-angled isosceles prism (refractive index 1.45) to turn a laser beam. The beam enters one shorter face normally and strikes the hypotenuse at X at an angle of incidence of $45^\circ$, as shown. Below the hypotenuse there is air.',
    [P(1, 2, r'求稜鏡–空氣界面的臨界角。', r'Find the critical angle of the prism–air boundary.',
       r'$C=\sin^{-1}\dfrac{1}{1.45}=%s^\circ$ \quad 1A' % d1(C), r'$C=\sin^{-1}\dfrac{1}{1.45}=%s^\circ$ \quad 1A' % d1(C), '1A'),
     P(2, 2, r'解釋為何激光在 X 點全內反射，並寫出激光被轉向的角度。', r'Explain why the beam is totally internally reflected at X, and state the angle through which the beam is turned.',
       r'$45^\circ>C$，且光由光密射向光疏介質。 \quad 1\\ 轉向 $90^\circ$ \quad 1', r'$45^\circ>C$ and light goes from a denser to a less dense medium. \quad 1\\ Turned through $90^\circ$ \quad 1', '1+1'),
     P(2, 3, r'水平儀不小心跌進水中，斜面下面變成水（折射率 1.33）。求激光在 X 點進入水中的折射角。', r'The level accidentally falls into water, so there is water (refractive index 1.33) below the hypotenuse. Find the angle of refraction of the beam entering the water at X.',
       r'玻璃–水 $C=\sin^{-1}\dfrac{1.33}{1.45}=%s^\circ>45^\circ$，不會全內反射。 \quad 1M\\ $1.45\sin45^\circ=1.33\sin r$，$r=%s^\circ$ \quad 1A' % (d1(Cw), d1(rw)),
       r'Prism–water $C=\sin^{-1}\dfrac{1.33}{1.45}=%s^\circ>45^\circ$, so no total internal reflection. \quad 1M\\ $1.45\sin45^\circ=1.33\sin r$, $r=%s^\circ$ \quad 1A' % (d1(Cw), d1(rw)), '1M+1A')],
    **{'fig_zh': prism_base('zh', LAB['zh']['air']), 'fig_en': prism_base('en', LAB['en']['air'])}))

# app-SQ9 難：兩種光纖設計（表）
designs = [('X', 1.50, 1.48), ('Y', 1.50, 1.40)]
Cs = [asind(d_[2] / d_[1]) for d_ in designs]
tz = table([('光纖', ['X', 'Y']), ('纖芯折射率', ['1.50', '1.50']), ('包層折射率', ['1.48', '1.40'])], hw=2.6, cw=1.4)
te = table([('fibre', ['X', 'Y']), ('core index', ['1.50', '1.50']), ('cladding index', ['1.48', '1.40'])], hw=2.8, cw=1.4)
Q.append(sq(T, 3,
    r'工程師比較兩種光纖設計 X 和 Y，資料如下表。',
    r'An engineer compares two optical fibre designs X and Y, as shown in the table.',
    [P(2, 3, r'求每種設計的纖芯–包層界面的臨界角。', r'Find the critical angle of the core–cladding boundary for each design.',
       r'X：$\sin^{-1}\dfrac{1.48}{1.50}=%s^\circ$ \quad 1\\ Y：$\sin^{-1}\dfrac{1.40}{1.50}=%s^\circ$ \quad 1' % (d1(Cs[0]), d1(Cs[1])),
       r'X: $\sin^{-1}\dfrac{1.48}{1.50}=%s^\circ$ \quad 1\\ Y: $\sin^{-1}\dfrac{1.40}{1.50}=%s^\circ$ \quad 1' % (d1(Cs[0]), d1(Cs[1])), '1+1'),
     P(2, 3, r'求每種設計中，纖芯內光線與光纖的軸所成的最大角度（仍能全內反射）。', r'For each design, find the largest angle a ray in the core can make with the axis and still be totally internally reflected.',
       r'X：$90^\circ-%s^\circ=%s^\circ$ \quad 1\\ Y：$90^\circ-%s^\circ=%s^\circ$ \quad 1' % (d1(Cs[0]), d1(90 - Cs[0]), d1(Cs[1]), d1(90 - Cs[1])),
       r'X: $90^\circ-%s^\circ=%s^\circ$ \quad 1\\ Y: $90^\circ-%s^\circ=%s^\circ$ \quad 1' % (d1(Cs[0]), d1(90 - Cs[0]), d1(Cs[1]), d1(90 - Cs[1])), '1+1'),
     P(2, 3, r'長距離通訊時，同一光脈衝內走不同路徑的光到達時間不同，令脈衝變闊。哪一種設計較適合？試加以解釋。', r'In long-distance communication, light in the same pulse taking different paths arrives at different times, broadening the pulse. Which design is more suitable? Explain.',
       r'X \quad 1\\ X 只容許與軸成很小角度的光線傳播，各路徑長度差別較小，到達時間差較小。 \quad 1',
       r'X \quad 1\\ X only allows rays at small angles to the axis, so the path lengths differ less and the arrival times differ less. \quad 1', '1+1')],
    fig_zh=tz, fig_en=te))

# app-SQ10 中：液體感應器
ng, i = 1.60, 60.0
C = asind(1 / ng)
nmin = ng * sind(i)
Q.append(sq(T, 2,
    r'某液體感應器內有一塊玻璃稜鏡（折射率 1.60）。LED 發出的光垂直射入稜鏡，以入射角 $60^\circ$ 射到底面的 X 點，反射後射到光感應器，如圖所示。底面下面可能是空氣或某種液體。',
    r'A liquid sensor contains a glass prism (refractive index 1.60). Light from an LED enters the prism normally and strikes the bottom face at X at an angle of incidence of $60^\circ$, then is reflected to a light sensor, as shown. Below the bottom face there may be air or a liquid.',
    [P(1, 2, r'求玻璃–空氣界面的臨界角。', r'Find the critical angle of the glass–air boundary.',
       r'$C=\sin^{-1}\dfrac{1}{1.60}=%s^\circ$ \quad 1A' % d1(C), r'$C=\sin^{-1}\dfrac{1}{1.60}=%s^\circ$ \quad 1A' % d1(C), '1A'),
     P(2, 3, r'液體的折射率最少要大於多少，光才會在 X 點折射進入液體，令光感應器的讀數明顯下降？', r'What is the minimum refractive index of a liquid for light to be refracted into it at X, so that the reading of the light sensor drops markedly?',
       r'需 $60^\circ<C$，即 $\sin60^\circ<\dfrac{n_\ell}{1.60}$ \quad 1M\\ $n_\ell>%s$ \quad 1A' % sf(nmin),
       r'Need $60^\circ<C$, i.e. $\sin60^\circ<\dfrac{n_\ell}{1.60}$ \quad 1M\\ $n_\ell>%s$ \quad 1A' % sf(nmin), '1M+1A'),
     P(2, 3, r'底面下面分別是水（1.33）、乙醇（1.36）及甘油（1.47）。哪一種液體會令讀數明顯下降？試加以解釋。', r'Below the bottom face there is water (1.33), ethanol (1.36) or glycerol (1.47) in turn. Which liquid makes the reading drop markedly? Explain.',
       r'甘油 \quad 1\\ 只有甘油的折射率大於 %s；水和乙醇時光線仍在 X 點全內反射。 \quad 1' % sf(nmin),
       r'Glycerol \quad 1\\ Only glycerol has a refractive index greater than %s; with water or ethanol the light is still totally internally reflected at X. \quad 1' % sf(nmin), '1+1')],
    **figs(sensor, i)))

# =====================================================================
# app 全內反射的應用：S 7
# =====================================================================
n = 1.48
C = asind(1 / n)
Q.append(s(T, 2, 2, 3,
    r'一塊直角等腰稜鏡用折射率 1.48 的玻璃造成，放在空氣中。光線垂直射入一個短面後以入射角 $45^\circ$ 射到斜面。以計算說明光線會在斜面發生全內反射。',
    r'A right-angled isosceles prism is made of glass of refractive index 1.48 and placed in air. A ray enters a shorter face normally and strikes the hypotenuse at an angle of incidence of $45^\circ$. Show by calculation that the ray is totally internally reflected at the hypotenuse.',
    r'$C=\sin^{-1}\dfrac{1}{1.48}=%s^\circ$ \quad 1M\\ $45^\circ>%s^\circ$，所以發生全內反射 \quad 1A' % (d1(C), d1(C)),
    r'$C=\sin^{-1}\dfrac{1}{1.48}=%s^\circ$ \quad 1M\\ $45^\circ>%s^\circ$, so total internal reflection occurs \quad 1A' % (d1(C), d1(C))))

n1, n2 = 1.53, 1.47
C = asind(n2 / n1)
Q.append(s(T, 2, 2, 3,
    r'一條筆直光纖的纖芯折射率為 1.53，包層折射率為 1.47。纖芯內的光線與光纖的軸所成的角最大是多少，光線仍能全內反射？',
    r'A straight optical fibre has a core of refractive index 1.53 and cladding of refractive index 1.47. What is the largest angle a ray in the core can make with the axis and still be totally internally reflected?',
    r'$C=\sin^{-1}\dfrac{1.47}{1.53}=%s^\circ$ \quad 1M\\ 最大角 $=90^\circ-%s^\circ=%s^\circ$ \quad 1A' % (d1(C), d1(C), d1(90 - C)),
    r'$C=\sin^{-1}\dfrac{1.47}{1.53}=%s^\circ$ \quad 1M\\ Largest angle $=90^\circ-%s^\circ=%s^\circ$ \quad 1A' % (d1(C), d1(C), d1(90 - C))))

Lf, n = 12e3, 1.47
tt = Lf * n / c0
Q.append(s(T, 1, 2, 3,
    r'一條長 12 km 的光纖，纖芯折射率為 1.47。求光沿軸由一端傳到另一端所需的時間。（空氣中光速 $=3.00\times10^{8}$ m s$^{-1}$）',
    r'An optical fibre is 12 km long and its core has refractive index 1.47. Find the time for light to travel along the axis from one end to the other. (Speed of light in air $=3.00\times10^{8}$ m s$^{-1}$)',
    r'$v=\dfrac{3.00\times10^{8}}{1.47}=%s$ m s$^{-1}$ \quad 1M\\ $t=\dfrac{12\times10^{3}}{v}=%s$ s \quad 1A' % (sci(c0 / n), sci(tt)),
    r'$v=\dfrac{3.00\times10^{8}}{1.47}=%s$ m s$^{-1}$ \quad 1M\\ $t=\dfrac{12\times10^{3}}{v}=%s$ s \quad 1A' % (sci(c0 / n), sci(tt))))

n1, n2 = 1.49, 1.41
C = asind(n2 / n1)
rm = 90 - C
im = asind(n1 * sind(rm))
Q.append(s(T, 3, 3, 4,
    r'一條光纖的纖芯折射率為 1.49，包層折射率為 1.41，端面平而且與軸垂直。空氣中的光線射到端面，求端面的最大入射角，使進入纖芯的光線仍能在纖芯–包層界面全內反射。',
    r'An optical fibre has a core of refractive index 1.49 and cladding of refractive index 1.41; its end face is flat and perpendicular to the axis. Rays in air strike the end face. Find the maximum angle of incidence at the end face for a ray entering the core to be totally internally reflected at the core–cladding boundary.',
    r'$C=\sin^{-1}\dfrac{1.41}{1.49}=%s^\circ$ \quad 1M\\ 端面最大折射角 $=90^\circ-C=%s^\circ$ \quad 1M\\ $\sin i=1.49\sin%s^\circ$，$i=%s^\circ$ \quad 1A' % (d1(C), d1(rm), d1(rm), d1(im)),
    r'$C=\sin^{-1}\dfrac{1.41}{1.49}=%s^\circ$ \quad 1M\\ Maximum angle of refraction at the end face $=90^\circ-C=%s^\circ$ \quad 1M\\ $\sin i=1.49\sin%s^\circ$, $i=%s^\circ$ \quad 1A' % (d1(C), d1(rm), d1(rm), d1(im))))

n, i = 2.42, 30.0
C = asind(1 / n)
Q.append(s(T, 2, 2, 3,
    r'鑽石的折射率為 2.42。鑽石內的一條光線以入射角 $30.0^\circ$ 射到鑽石的一個切面（外面是空氣）。以計算判斷光線會否由該切面射出。',
    r'The refractive index of diamond is 2.42. A ray inside a diamond strikes a facet (with air outside) at an angle of incidence of $30.0^\circ$. Determine by calculation whether the ray leaves through this facet.',
    r'$C=\sin^{-1}\dfrac{1}{2.42}=%s^\circ$ \quad 1M\\ $30.0^\circ>C$，全內反射，不會射出 \quad 1A' % d1(C),
    r'$C=\sin^{-1}\dfrac{1}{2.42}=%s^\circ$ \quad 1M\\ $30.0^\circ>C$, total internal reflection, so it does not leave \quad 1A' % d1(C)))

n = 1.50
v = c0 / n
dist = v * 1e-3
Q.append(s(T, 1, 2, 3,
    r'一條通訊光纖的纖芯折射率為 1.50。求光在纖芯中的速率，以及光在 1.0 ms 內沿軸傳播的距離。（空氣中光速 $=3.00\times10^{8}$ m s$^{-1}$）',
    r'The core of a communication fibre has refractive index 1.50. Find the speed of light in the core and the distance light travels along the axis in 1.0 ms. (Speed of light in air $=3.00\times10^{8}$ m s$^{-1}$)',
    r'$v=\dfrac{3.00\times10^{8}}{1.50}=%s$ m s$^{-1}$ \quad 1A\\ 距離 $=(%s)(1.0\times10^{-3})=%s$ m（%s km） \quad 1A' % (sci(v), sci(v), sci(dist, 2), sf(dist / 1e3, 2)),
    r'$v=\dfrac{3.00\times10^{8}}{1.50}=%s$ m s$^{-1}$ \quad 1A\\ Distance $=(%s)(1.0\times10^{-3})=%s$ m (%s km) \quad 1A' % (sci(v), sci(v), sci(dist, 2), sf(dist / 1e3, 2))))

n1, a = 1.50, 15.0
n2max = n1 * sind(90 - a)
Q.append(s(T, 2, 2, 3,
    r'一條光纖的纖芯折射率為 1.50。纖芯內的一條光線與光纖的軸成 $15.0^\circ$ 角。要光線在纖芯–包層界面全內反射，包層的折射率最大可以是多少？',
    r'The core of an optical fibre has refractive index 1.50. A ray in the core makes an angle of $15.0^\circ$ with the axis. For the ray to be totally internally reflected at the core–cladding boundary, what is the maximum refractive index of the cladding?',
    r'入射角 $=90^\circ-15.0^\circ=75.0^\circ$，需 $C<75.0^\circ$ \quad 1M\\ $n_2<1.50\sin75.0^\circ=%s$ \quad 1A' % sf(n2max),
    r'Angle of incidence $=90^\circ-15.0^\circ=75.0^\circ$; need $C<75.0^\circ$ \quad 1M\\ $n_2<1.50\sin75.0^\circ=%s$ \quad 1A' % sf(n2max)))


# =====================================================================
# 自我檢查
# =====================================================================
def _selfcheck():
    from collections import Counter
    for opts, corr, letter in CHECK:
        assert len(opts) == 4 and len(set(opts)) == 4, opts
        assert opts['ABCD'.index(letter)] == corr
    kinds = Counter((q['topic'], q['kind']) for q in Q)
    want = {('crit', 'MC'): 33, ('crit', 'SQ'): 20, ('crit', 'S'): 13, ('app', 'MC'): 17, ('app', 'SQ'): 10, ('app', 'S'): 7}
    assert dict(kinds) == want, kinds
    assert len(Q) == 100
    diff = Counter(q['diff'] for q in Q)
    assert 27 <= diff[1] <= 33 and 47 <= diff[2] <= 53 and 17 <= diff[3] <= 23, diff
    ans = Counter(q['answer'] for q in Q if q['kind'] == 'MC')
    assert max(ans.values()) - min(ans.values()) <= 2, ans
    for q in Q:
        if q['kind'] == 'SQ':
            assert 2 <= sum(p['marks'] for p in q['parts']) <= 8 and 2 <= len(q['parts']) <= 4, q['zh'][:30]
        if q['kind'] == 'S':
            assert 2 <= q['marks'] <= 3
        for k in ('zh', 'en'):
            assert '<br' not in q[k]
    nfig = sum(1 for q in Q if q['kind'] == 'SQ' and (q.get('fig') or q.get('fig_zh') or any(p.get('fig') or p.get('fig_zh') for p in q['parts'])))
    assert nfig >= 15
    return diff, ans, nfig


_DIFF, _ANS, _NFIG = _selfcheck()
if __name__ == '__main__':
    print('題數', len(Q), '難度', dict(_DIFF), 'MC 答案', dict(_ANS), 'SQ 有圖', _NFIG)
