# B4 新題 批次 B4-b7：斜面（incline）、連接體（conn）、滑輪（pulley）——綜合題及難題
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import math
import random
from figlib import thermometer, bulb  # noqa: F401（本批次不需要溫度計／燈泡）

TOPICS = {'incline': {'zh': '斜面', 'en': 'Inclined planes'},
          'conn': {'zh': '連接體', 'en': 'Connected bodies'},
          'pulley': {'zh': '滑輪', 'en': 'Pulleys'}}
g = 9.81
rad = math.radians
deg = math.degrees
sin = lambda a: math.sin(rad(a))
cos = lambda a: math.cos(rad(a))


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
    """科學記數 a\\times10^{b}（不含 $），四捨五入。"""
    e = math.floor(math.log10(abs(x)))
    m = sf(x / 10 ** e, n)
    if float(m) >= 10:
        e += 1
        m = sf(x / 10 ** e, n)
    return r'%s\times10^{%d}' % (m, e)


def dg(a):
    return r'%s^\circ' % (('%g' % a) if a == int(a) else sf(a))


MS2 = r'm s$^{-2}$'
MS = r'm s$^{-1}$'
GZ = r'（取 $g=9.81$ m s$^{-2}$。）'
GE = r'(Take $g=9.81$ m s$^{-2}$.)'

# ---------------- 圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round,line join=round]'
END = r'\end{tikzpicture}'
ARR = '-{Stealth[length=2.6mm]}'
LAB = {'zh': {'smooth': '光滑', 'rough': '粗糙', 'table': '桌面', 'floor': '地面', 'ceiling': '天花板',
              'pulley': '光滑滑輪', 'ground': '地面', 'string': '輕繩', 'trolley': '小車', 'box': '箱子',
              'car': '汽車', 'trailer': '拖卡', 'bar': '拖桿', 'cable': '鋼纜', 'belt': '輸送帶',
              'sled': '雪橇', 'road': '水平路面', 'v': '速率 / m s$^{-1}$', 't': '時間 / s', 'motor': '摩打'},
       'en': {'smooth': 'smooth', 'rough': 'rough', 'table': 'table', 'floor': 'floor', 'ceiling': 'ceiling',
              'pulley': 'smooth pulley', 'ground': 'ground', 'string': 'light string', 'trolley': 'trolley',
              'box': 'box', 'car': 'car', 'trailer': 'trailer', 'bar': 'tow bar', 'cable': 'cable',
              'belt': 'conveyor belt', 'sled': 'sled', 'road': 'horizontal road', 'v': 'speed / m s$^{-1}$', 't': 'time / s',
              'motor': 'motor'}}


def P2(x, y):
    return '(%.3f,%.3f)' % (x, y)


def arrow(x1, y1, x2, y2, opt='very thick'):
    return r'\draw[%s,%s] %s -- %s;' % (opt, ARR, P2(x1, y1), P2(x2, y2))


def hatch(x1, x2, y=0.0, up=False):
    """地面／天花板（斜線在下方；up=True 時斜線在上方）。"""
    b = r'\draw[thick] %s -- %s;' % (P2(x1, y), P2(x2, y))
    x = x1 + 0.15
    d = 0.2 if up else -0.2
    while x < x2 - 0.05:
        b += r'\draw[gray] %s -- %s;' % (P2(x, y), P2(x - 0.2, y + d))
        x += 0.3
    return b


def dimv(x, y1, y2, lab, side='right'):
    return (r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] %s -- %s node[midway,%s,inner sep=2pt] {%s};'
            % (P2(x, y1), P2(x, y2), side, lab))


def blk(x, y, w, h, lab, ang=0.0, fill='gray!20'):
    """方塊：底邊中點 (x,y)，沿 ang 方向放置。"""
    return (r'\begin{scope}[shift={%s},rotate=%.3f]\draw[thick,fill=%s] (%.3f,0) rectangle (%.3f,%.3f);'
            r'\node[font=\footnotesize] at (0,%.3f) {%s};\end{scope}' % (P2(x, y), ang, fill, -w / 2, w / 2, h, h / 2, lab))


def pulley(x, y, r=0.3):
    return r'\draw[thick,fill=white] %s circle (%.3f); \fill %s circle (1.2pt);' % (P2(x, y), r, P2(x, y))


def incline_fig(L, ang, items, W=5.0, ropes=(), pullF=None, hang=None, anglab=None, vel=None, surf=None,
                bh=0.6, extra=''):
    """斜面（角在左下）。items: [(s, 標籤, 寬)]，s 為方塊中心沿斜面距底端的距離。
    ropes: [(i, j)] 方塊 i 前面至方塊 j 後面的繩。pullF: (標籤, 'up'/'down', 方塊序號)。
    hang: 懸掛物標籤（繩由最上方方塊經頂角滑輪）。vel: (標籤, 'up'/'down')。"""
    H = W * math.tan(rad(ang))
    ux, uy = cos(ang), sin(ang)
    nx, ny = -uy, ux
    b = PIC + r'\draw[thick,fill=gray!12] (0,0) -- %s -- %s -- cycle;' % (P2(W, 0), P2(W, H))
    b += hatch(-0.4, W + (1.6 if hang else 0.6))
    r0 = 1.0 if ang < 25 else 0.75
    b += r'\draw (%.3f,0) arc[start angle=0,end angle=%.2f,radius=%.3f];' % (r0, ang, r0)
    tx, ty = (r0 + 0.38) * cos(ang / 2), (r0 + 0.38) * sin(ang / 2)
    if ang < 15:
        tx, ty = r0 + 0.65, 0.16
    b += r'\node[font=\footnotesize] at %s {%s};' % (P2(tx + 0.12, ty), anglab or '$%s$' % dg(ang))
    if surf:
        b += r'\node[anchor=south east,font=\footnotesize] at %s {%s};' % (P2(W - 0.12, 0.08), LAB[L][surf] + ('斜面' if L == 'zh' else ' incline'))

    def pt(s, dn):
        return s * ux + dn * nx, s * uy + dn * ny
    for s, lab, w in items:
        x, y = pt(s, 0)
        b += blk(x, y, w, bh, lab, ang)
    for i, j in ropes:
        s1 = items[i][0] + items[i][2] / 2
        s2 = items[j][0] - items[j][2] / 2
        b += r'\draw[thick] %s -- %s;' % (P2(*pt(s1, bh / 2)), P2(*pt(s2, bh / 2)))
    if pullF:
        lab, d, i = pullF
        s, _, w = items[i]
        if d == 'up':
            s1, s2 = s + w / 2, s + w / 2 + 1.4
        else:
            s1, s2 = s - w / 2, s - w / 2 - 1.4
        x1, y1 = pt(s1, bh / 2)
        x2, y2 = pt(s2, bh / 2)
        b += arrow(x1, y1, x2, y2)
        lx, ly = pt(s2 + (0.35 if d == 'up' else -0.35), bh / 2 + 0.3)
        b += r'\node at %s {%s};' % (P2(lx, ly), lab)
    if vel:
        lab, d = vel
        s, _, w = items[0]
        sgn = 1 if d == 'up' else -1
        x1, y1 = pt(s - 0.5 * sgn, bh + 0.35)
        x2, y2 = pt(s + 0.5 * sgn, bh + 0.35)
        b += arrow(x1, y1, x2, y2, 'thick')
        b += r'\node[anchor=east] at %s {%s};' % (P2(x1 - 0.05, y1), lab)
    if hang:
        r = bh / 2
        L0 = W / ux
        s, _, w = items[-1]
        cx, cy = pt(L0 + 0.3, 0)
        b += r'\draw[thick] %s -- %s;' % (P2(W, H), P2(cx, cy))
        b += r'\draw[thick] %s -- %s;' % (P2(*pt(s + w / 2, bh / 2)), P2(*pt(L0 + 0.3, bh / 2)))
        b += r'\draw[thick] %s -- %s;' % (P2(cx + r, cy), P2(cx + r, H - 1.25))
        b += pulley(cx, cy, r)
        b += r'\draw[thick,fill=gray!20] %s rectangle %s; \node at %s {%s};' % (
            P2(cx + r - 0.27, H - 1.25), P2(cx + r + 0.27, H - 1.8), P2(cx + r, H - 1.525), hang)
    return b + extra + END


def dbl_incline_fig(L, a1, a2, labA, labB, H=2.2, bh=0.6, sA=1.6, sB=1.4):
    """兩個斜面在頂點相接，頂點有滑輪。A 在左斜面（角 a1），B 在右斜面（角 a2）。"""
    xl, xr = -H / math.tan(rad(a1)), H / math.tan(rad(a2))
    b = PIC + r'\draw[thick,fill=gray!12] %s -- %s -- %s -- cycle;' % (P2(xl, 0), P2(0, H), P2(xr, 0))
    b += hatch(xl - 0.4, xr + 0.4)
    r = bh / 2
    for (xa, a, s0, lab, side) in ((xl, a1, sA, labA, -1), (xr, a2, sB, labB, 1)):
        if side < 0:
            ux, uy, nx, ny, rot = cos(a), sin(a), -sin(a), cos(a), a
        else:
            ux, uy, nx, ny, rot = -cos(a), sin(a), sin(a), cos(a), -a
        bx, by = -ux * s0, H - uy * s0          # 方塊底邊中點（距頂點 s0）
        b += blk(bx, by, 0.7, bh, lab, rot)
        fx, fy = bx + ux * 0.35 + nx * r, by + uy * 0.35 + ny * r
        b += r'\draw[thick] %s -- %s;' % (P2(fx, fy), P2(nx * r, H + ny * r))
        ra = 1.0 if a < 45 else 0.65
        sa = 0 if side > 0 else 180
        ea = 180 - a if side > 0 else 180 + (-a) + 0
        if side < 0:
            b += r'\draw %s arc[start angle=0,end angle=%.2f,radius=%.3f];' % (P2(xa + ra, 0), a, ra)
            tx, ty = xa + (ra + 0.4) * cos(a / 2), (ra + 0.4) * sin(a / 2)
        else:
            b += r'\draw %s arc[start angle=180,end angle=%.2f,radius=%.3f];' % (P2(xa - ra, 0), 180 - a, ra)
            tx, ty = xa - (ra + 0.4) * cos(a / 2), (ra + 0.4) * sin(a / 2)
        b += r'\node[font=\footnotesize] at %s {$%s$};' % (P2(tx, ty), dg(a))
    b += pulley(0, H, r)
    return b + END


def table_fig(L, blocks, hang_r=None, hang_l=None, F=None, surf='smooth', W=5.0, bh=0.6, floor=None,
              bw=1.3, rope_lab=None):
    """桌面上的方塊（由左至右），以繩相連；右邊（及左邊）經桌角滑輪連接懸掛物。
    F: (標籤, 'left') 在最左方塊向左拉。floor: 懸掛物底與地面的距離標籤。"""
    b = PIC + r'\fill[gray!15] (0,-0.22) rectangle %s; \draw[thick] (0,0) -- %s;' % (P2(W, 0), P2(W, 0))
    b += r'\draw[thick] (0,-0.22) -- %s;' % P2(W, -0.22)
    b += r'\draw[thick] (0.35,-0.22) -- (0.35,-2.9) (%.3f,-0.22) -- (%.3f,-2.9);' % (W - 0.35, W - 0.35)
    n = len(blocks)
    gap = (W - n * bw) / (n + 1)
    xs = [gap + bw / 2 + i * (bw + gap) for i in range(n)]
    for x, lab in zip(xs, blocks):
        b += blk(x, 0, bw, bh, lab)
    for i in range(n - 1):
        b += r'\draw[thick] %s -- %s;' % (P2(xs[i] + bw / 2, bh / 2), P2(xs[i + 1] - bw / 2, bh / 2))
    r = bh / 2
    if hang_r:
        b += r'\draw[thick] %s -- %s; \draw[thick] %s -- %s;' % (P2(xs[-1] + bw / 2, r), P2(W, r), P2(W + r, 0), P2(W + r, -1.3))
        b += pulley(W, 0, r)
        b += r'\draw[thick,fill=gray!20] %s rectangle %s;' % (P2(W + r - 0.28, -1.3), P2(W + r + 0.28, -1.9))
        b += (r'\node at %s {%s};' % (P2(W + r, -1.6), hang_r)) if len(hang_r) <= 2 else (r'\node[right] at %s {%s};' % (P2(W + r + 0.3, -1.6), hang_r))
    if hang_l:
        b += r'\draw[thick] %s -- %s; \draw[thick] %s -- %s;' % (P2(xs[0] - bw / 2, r), P2(0, r), P2(-r, 0), P2(-r, -1.3))
        b += pulley(0, 0, r)
        b += r'\draw[thick,fill=gray!20] %s rectangle %s;' % (P2(-r - 0.28, -1.3), P2(-r + 0.28, -1.9))
        b += (r'\node at %s {%s};' % (P2(-r, -1.6), hang_l)) if len(hang_l) <= 2 else (r'\node[left] at %s {%s};' % (P2(-r - 0.3, -1.6), hang_l))
    if F:
        lab, d = F
        b += arrow(xs[0] - bw / 2, r, xs[0] - bw / 2 - 1.3, r) if not hang_l else ''
        b += r'\node[above] at %s {%s};' % (P2(xs[0] - bw / 2 - 0.9, r + 0.05), lab)
    if floor:
        b += hatch(-0.9 if hang_l else -0.2, W + 2.4, -2.9)
        b += r'\draw[gray] %s -- %s;' % (P2(W + r + 0.3, -1.9), P2(W + 2.25, -1.9))
        b += dimv(W + 2.1, -1.9, -2.9, floor)
    else:
        b += hatch(-0.9 if hang_l else -0.2, W + 1.1, -2.9)
    b += r'\node[below,font=\footnotesize] at %s {%s};' % (P2(W / 2, -0.24), (LAB[L][surf] + ' ' + LAB[L]['table']) if L == 'en' else LAB[L][surf] + LAB[L]['table'])
    return b + END


def atwood_fig(L, left, right, floor=None, hl=-2.6, hr=-2.6, sl='', sr='', bw=0.6, bh=0.6, stack_r=None):
    """天花板下的滑輪，兩邊懸掛物體。left/right：方塊內標籤；sl/sr：方塊旁文字；
    hl/hr：方塊頂的 y；floor=(標籤) 時畫地面及右方塊離地距離。stack_r：右方塊下面再掛一個方塊（標籤）。"""
    R = 0.5
    b = PIC + hatch(-1.3, 1.3, 0, up=True)
    b += r'\draw[thick] (0,0) -- (0,-0.8);'
    b += r'\draw[thick] %s -- %s %s -- %s;' % (P2(-R, -0.8), P2(-R, hl), P2(R, -0.8), P2(R, hr))
    b += pulley(0, -0.8, R)
    b += r'\draw[thick,fill=gray!20] %s rectangle %s; \node at %s {%s};' % (P2(-R - bw / 2, hl), P2(-R + bw / 2, hl - bh), P2(-R, hl - bh / 2), left)
    b += r'\draw[thick,fill=gray!20] %s rectangle %s; \node at %s {%s};' % (P2(R - bw / 2, hr), P2(R + bw / 2, hr - bh), P2(R, hr - bh / 2), right)
    if sl:
        b += r'\node[left] at %s {%s};' % (P2(-R - bw / 2 - 0.05, hl - bh / 2), sl)
    if sr:
        b += r'\node[right] at %s {%s};' % (P2(R + bw / 2 + 0.05, hr - bh / 2), sr)
    low = hr - bh
    if stack_r:
        b += r'\draw[thick] %s -- %s;' % (P2(R, hr - bh), P2(R, hr - bh - 0.5))
        b += r'\draw[thick,fill=gray!20] %s rectangle %s; \node at %s {%s};' % (P2(R - bw / 2, hr - bh - 0.5), P2(R + bw / 2, hr - 2 * bh - 0.5), P2(R, hr - 1.5 * bh - 0.5), stack_r[0])
        if stack_r[1]:
            b += r'\node[right] at %s {%s};' % (P2(R + bw / 2 + 0.05, hr - 1.5 * bh - 0.5), stack_r[1])
        low = hr - 2 * bh - 0.5
    if floor is not None:
        fy, dlab = floor
        b += hatch(-1.6, 2.2, fy)
        if dlab:
            xd = R + bw / 2 + 0.35 + (1.3 if sr else 0)
            b += r'\draw[gray] %s -- %s;' % (P2(R + bw / 2, low), P2(xd + 0.15, low))
            b += dimv(xd, low, fy, dlab)
    return b + END


def line_fig(L, blocks, joint='contact', push=None, pull=None, wheels=False, surf='smooth', h=0.8,
             jlab=None, ang=None):
    """地面上一排物體。blocks: [(標籤, 寬)]。joint: 'contact' 互相接觸／'rope' 以繩連接／'bar' 以拖桿連接。
    push: 標籤（在最左物體左面向右推）；pull: 標籤（在最右物體向右拉；ang 時拉繩與水平成 ang 向上）。"""
    gap = 0.0 if joint == 'contact' else 0.9
    x = 1.8 if push else 0.4
    xs = []
    y0 = 0.25 if wheels else 0.0
    b = PIC
    for lab, w in blocks:
        b += r'\draw[thick,fill=gray!20] %s rectangle %s; \node at %s {%s};' % (P2(x, y0), P2(x + w, y0 + h), P2(x + w / 2, y0 + h / 2), lab)
        if wheels:
            b += r'\draw[thick,fill=white] %s circle (0.2) %s circle (0.2);' % (P2(x + 0.3, 0.2), P2(x + w - 0.3, 0.2))
        xs.append((x, x + w))
        x += w + gap
    yr = y0 + h / 2
    for i in range(len(xs) - 1):
        st = 'line width=1.6pt' if joint == 'bar' else 'thick'
        b += r'\draw[%s] %s -- %s;' % (st, P2(xs[i][1], yr), P2(xs[i + 1][0], yr))
        if jlab:
            b += r'\node[above,font=\footnotesize] at %s {%s};' % (P2((xs[i][1] + xs[i + 1][0]) / 2, yr + 0.02), jlab)
    end = xs[-1][1]
    if push:
        b += arrow(xs[0][0] - 1.4, yr, xs[0][0], yr)
        b += r'\node[above] at %s {%s};' % (P2(xs[0][0] - 0.8, yr + 0.05), push)
    if pull:
        if ang:
            ex, ey = end + 1.8 * cos(ang), yr + 1.8 * sin(ang)
            b += arrow(end, yr, ex, ey)
            b += r'\draw[dashed] %s -- %s;' % (P2(end, yr), P2(end + 1.5, yr))
            b += r'\draw %s arc[start angle=0,end angle=%.2f,radius=0.9];' % (P2(end + 0.9, yr), ang)
            b += r'\node[font=\footnotesize] at %s {$%s$};' % (P2(end + 1.3 * cos(ang / 2) + 0.15, yr + 1.3 * sin(ang / 2)), dg(ang))
            b += r'\node[right] at %s {%s};' % (P2(ex, ey), pull)
            end = end + 1.6
        else:
            b += arrow(end, yr, end + 1.4, yr)
            b += r'\node[above] at %s {%s};' % (P2(end + 0.8, yr + 0.05), pull)
            end += 1.4
    b += hatch(min(0.0, xs[0][0] - (1.6 if push else 0.4)), end + 0.4)
    slab = LAB[L][surf] + (' ' if L == 'en' else '') + LAB[L]['ground'] if surf in ('smooth', 'rough') else LAB[L][surf]
    b += r'\node[below,font=\footnotesize] at %s {%s};' % (P2((xs[0][0] + end) / 2, -0.25), slab)
    return b + END


def trolley_fig(L, box, trolley, F=None, d='right', surf='smooth'):
    """箱子放在小車上，小車受水平力 F。"""
    b = PIC + r'\draw[thick,fill=gray!10] (0,0.25) rectangle (3.4,0.75); \node at (1.7,0.5) {%s};' % trolley
    b += r'\draw[thick,fill=white] (0.5,0.2) circle (0.2) (2.9,0.2) circle (0.2);'
    b += r'\draw[thick,fill=gray!25] (1.1,0.75) rectangle (2.3,1.45); \node at (1.7,1.1) {%s};' % box
    if F:
        if d == 'right':
            b += arrow(3.4, 0.5, 4.8, 0.5) + r'\node[above] at (4.2,0.55) {%s};' % F
        else:
            b += arrow(0, 0.5, -1.4, 0.5) + r'\node[above] at (-0.8,0.55) {%s};' % F
    b += hatch(-1.6 if d != 'right' else -0.4, 5.2 if d == 'right' else 3.8)
    b += r'\node[below,font=\footnotesize] at (1.7,-0.25) {%s};' % (LAB[L][surf] + (' ' if L == 'en' else '') + LAB[L]['ground'])
    return b + END


def crane_fig(L, top, bottom, mode='stack', Tlab='$T$'):
    """鋼纜吊起兩個物體：mode='stack'：P 放在 Q 上，鋼纜繫在 Q；'hang'：下面的物體以繩掛在上面物體下。"""
    b = PIC + r'\draw[thick] (0,3.6) -- (0,2.4);'
    b += r'\node[right] at (0.05,3.2) {%s};' % Tlab
    if mode == 'stack':
        b += r'\draw[thick] (0,2.4) -- (-1.0,1.4) (0,2.4) -- (1.0,1.4);'
        b += r'\draw[thick,fill=gray!20] (-1.1,0) rectangle (1.1,1.4); \node at (0,0.4) {%s};' % bottom
        b += r'\draw[thick,fill=gray!40] (-0.5,0.8) rectangle (0.5,1.4);'
        b += r'\node at (0,1.1) {%s};' % top
        b += r'\draw[thick,fill=white] (-1.1,0.8) -- (-1.1,1.4) (1.1,0.8) -- (1.1,1.4);'
    else:
        b += r'\draw[thick,fill=gray!20] (-0.8,1.4) rectangle (0.8,2.4); \node at (0,1.9) {%s};' % top
        b += r'\draw[thick] (0,1.4) -- (0,0.8);'
        b += r'\draw[thick,fill=gray!20] (-0.55,0) rectangle (0.55,0.8); \node at (0,0.4) {%s};' % bottom
    return b + END


def vt_fig(L, pts, xmax, ymax, xt, yt, xs=1.0, ys=0.15):
    """v–t 圖。pts: [(t, v)]；xt, yt：刻度值。"""
    b = PIC + r'\draw[-{Stealth[length=2mm]}] (0,0) -- (%.3f,0); \draw[-{Stealth[length=2mm]}] (0,0) -- (0,%.3f);' % (xmax * xs + 0.6, ymax * ys + 0.6)
    b += r'\node[below] at (%.3f,-0.45) {%s};' % (xmax * xs / 2 + 0.3, LAB[L]['t'])
    b += r'\node[above] at (0.3,%.3f) {%s};' % (ymax * ys + 0.6, LAB[L]['v'])
    for t in xt:
        b += r'\draw (%.3f,0) -- (%.3f,-0.08) node[below] {%s};' % (t * xs, t * xs, '%g' % t)
    for v in yt:
        b += r'\draw (0,%.3f) -- (-0.08,%.3f) node[left] {%s};' % (v * ys, v * ys, '%g' % v)
        b += r'\draw[gray!50,dashed] (0,%.3f) -- (%.3f,%.3f);' % (v * ys, xmax * xs, v * ys)
    b += r'\draw[very thick] ' + ' -- '.join(P2(t * xs, v * ys) for t, v in pts) + ';'
    b += r'\node[below left] at (0,0) {0};'
    return b + END


def sled_fig(L, front, rear, ang, flab):
    return line_fig(L, [(rear, 1.4), (front, 1.4)], joint='rope', pull=flab, ang=ang, surf='rough', h=0.6)


def table(L, rows, cw=1.5, hw=2.6):
    ncol = len(rows[0][1]) + 1
    rh = 0.62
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


def figs(fn, *a, **k):
    return {'fig_zh': fn('zh', *a, **k), 'fig_en': fn('en', *a, **k)}


# ---------------- 題目 helper ----------------
CHECK = []
_rng = random.Random(7707)
LETTERS = list('ABCD' * 13)[:50]
_rng.shuffle(LETTERS)
_li = [0]
ORDER = ['1', '2', '3', '12', '13', '23', '123']


def st(n):
    m = {'1': ('只有 (1)', '(1) only'), '2': ('只有 (2)', '(2) only'), '3': ('只有 (3)', '(3) only'),
         '12': ('只有 (1) 和 (2)', '(1) and (2) only'), '13': ('只有 (1) 和 (3)', '(1) and (3) only'),
         '23': ('只有 (2) 和 (3)', '(2) and (3) only'), '123': ('(1)、(2) 和 (3)', '(1), (2) and (3)')}
    return m[n]


def _subst(why, letter, wl):
    for i in range(3):
        why = why.replace('<W%d>' % i, wl[i])
    return why.replace('<C>', letter)


def _mk(topic, diff, zh, en, opts, correct, letter, why_zh, why_en, kw):
    d = {'kind': 'MC', 'diff': diff, 'topic': topic, 'zh': zh, 'en': en, 'answer': letter,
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


def mc(topic, diff, zh, en, correct, wrong, why_zh, why_en, **kw):
    letter = LETTERS[_li[0]]
    _li[0] += 1
    pos = 'ABCD'.index(letter)
    opts = list(wrong)
    opts.insert(pos, correct)
    assert len(opts) == 4
    wl = [L for L in 'ABCD' if L != letter]
    return _mk(topic, diff, zh, en, opts, correct, letter, _subst(why_zh, letter, wl), _subst(why_en, letter, wl), kw)


def stmc(topic, diff, zh, en, code, why_zh, why_en, **kw):
    """判斷題：選項按 (1)…(1)(2)(3) 次序排列，正確答案落在預定字母。"""
    k = _li[0]
    ci = ORDER.index(code)
    others = [c for c in ORDER if c != code]
    for j in range(k, len(LETTERS)):
        pos = 'ABCD'.index(LETTERS[j])
        before = [c for c in others if ORDER.index(c) < ci]
        after = [c for c in others if ORDER.index(c) > ci]
        if len(before) >= pos and len(after) >= 3 - pos:
            LETTERS[k], LETTERS[j] = LETTERS[j], LETTERS[k]
            break
    else:
        raise ValueError(code)
    letter = LETTERS[k]
    _li[0] += 1
    pos = 'ABCD'.index(letter)
    before = [c for c in others if ORDER.index(c) < ci][-pos:] if pos else []
    after = [c for c in others if ORDER.index(c) > ci][:3 - pos]
    codes = before + [code] + after
    opts = [st(c) for c in codes]
    return _mk(topic, diff, zh, en, opts, st(code), letter, why_zh, why_en, kw)


def sq(topic, diff, zh, en, parts, **kw):
    d = {'kind': 'SQ', 'diff': diff, 'topic': topic, 'zh': zh, 'en': en, 'parts': parts}
    d.update(kw)
    return d


def P(marks, lines, zh, en, ms_zh, ms_en, mark):
    return {'marks': marks, 'lines': lines, 'zh': zh, 'en': en, 'ms_zh': ms_zh, 'ms_en': ms_en, 'mark': mark}


def s(topic, diff, marks, lines, zh, en, ans_zh, ans_en, **kw):
    d = {'kind': 'S', 'diff': diff, 'topic': topic, 'marks': marks, 'lines': lines, 'zh': zh, 'en': en,
         'ans_zh': ans_zh, 'ans_en': ans_en}
    d.update(kw)
    return d


Q = []

# =====================================================================
# 斜面 incline：MC 17、SQ 10、S 7
# =====================================================================
T = 'incline'

# i1
a = g * sin(22)
Q.append(mc(T, 1,
    r'一個方塊由靜止開始沿一個與水平成 $22^\circ$ 的光滑斜面滑下。方塊的加速度是多少？' + GZ,
    r'A block is released from rest on a smooth incline at $22^\circ$ to the horizontal. What is the acceleration of the block? ' + GE,
    '%s %s' % (sf(a), MS2), ['%s %s' % (sf(g * cos(22)), MS2), '%s %s' % (sf(g * math.tan(rad(22))), MS2), '9.81 ' + MS2],
    r'沿斜面只有重量分量 $mg\sin22^\circ$，故 $a=g\sin22^\circ=%s$ %s（<C>）。<W0> 誤用 $\cos$；<W1> 誤用 $\tan$；<W2> 誤以為物體自由下落。' % (sf(a), MS2),
    r'The only force along the slope is $mg\sin22^\circ$, so $a=g\sin22^\circ=%s$ %s (<C>). <W0> uses $\cos$; <W1> uses $\tan$; <W2> treats it as free fall.' % (sf(a), MS2),
    **figs(incline_fig, 22, [(2.6, '', 0.9)], surf='smooth')))

# i2
m = 35
f = m * g * sin(18)
Q.append(mc(T, 1,
    r'一個 35 kg 的木箱靜止在一條與水平成 $18^\circ$ 的粗糙斜道上。斜道施於木箱的摩擦力是多少？' + GZ,
    r'A 35 kg crate rests on a rough ramp inclined at $18^\circ$ to the horizontal. What is the friction acting on the crate by the ramp? ' + GE,
    '%s N' % sf(f), ['%s N' % sf(m * g * cos(18)), '%s N' % sf(m * g), '%s N' % sf(m * g * math.tan(rad(18)))],
    r'木箱靜止，沿斜面合力為零：$f=mg\sin18^\circ=35(9.81)\sin18^\circ=%s$ N（<C>）。<W0> 是垂直斜面的分量；<W1> 是整個重量；<W2> 誤用 $\tan$。' % sf(f),
    r'At rest, the net force along the slope is zero: $f=mg\sin18^\circ=35(9.81)\sin18^\circ=%s$ N (<C>). <W0> is the component normal to the slope; <W1> is the whole weight; <W2> uses $\tan$.' % sf(f)))

# i3
m, a = 4.0, 2.1
f = m * g * sin(30) - m * a
Q.append(mc(T, 2,
    r'一個 4.0 kg 的方塊沿一個與水平成 $30^\circ$ 的粗糙斜面滑下，加速度為 2.1 %s。作用於方塊的摩擦力是多少？' % MS2 + GZ,
    r'A 4.0 kg block slides down a rough incline at $30^\circ$ to the horizontal with an acceleration of 2.1 %s. What is the friction acting on the block? ' % MS2 + GE,
    '%s N' % sf(f), ['%s N' % sf(m * a), '%s N' % sf(m * g * sin(30) + m * a), '%s N' % sf(m * g * cos(30) - m * a)],
    r'沿斜面向下：$mg\sin30^\circ-f=ma$，$f=4.0(9.81)(0.5)-4.0(2.1)=%s$ N（<C>）。<W0> 只計 $ma$；<W1> 把 $ma$ 加上去；<W2> 誤用 $\cos$。' % sf(f),
    r'Down the slope: $mg\sin30^\circ-f=ma$, $f=4.0(9.81)(0.5)-4.0(2.1)=%s$ N (<C>). <W0> is $ma$ only; <W1> adds $ma$; <W2> uses $\cos$.' % sf(f)))

# i4
m, f = 1.5, 6.0
a = g * sin(25) + f / m
Q.append(mc(T, 2,
    r'一個 1.5 kg 的方塊以某初速沿一個與水平成 $25^\circ$ 的粗糙斜面向上滑。方塊所受的摩擦力為 6.0 N。方塊向上滑時減速度的量值是多少？' + GZ,
    r'A 1.5 kg block is projected up a rough incline at $25^\circ$ to the horizontal. The friction on the block is 6.0 N. What is the magnitude of the deceleration of the block as it slides up? ' + GE,
    '%s %s' % (sf(a), MS2), ['%s %s' % (sf(f / m), MS2), '%s %s' % (sf(g * sin(25) - f / m), MS2), '%s %s' % (sf(g * cos(25) + f / m), MS2)],
    r'向上滑時重量分量和摩擦力都沿斜面向下：$a=g\sin25^\circ+\dfrac{6.0}{1.5}=%s$ %s（<C>）。<W0> 漏了重量分量；<W1> 把摩擦力方向弄錯；<W2> 誤用 $\cos$。' % (sf(a), MS2),
    r'Going up, both the weight component and friction act down the slope: $a=g\sin25^\circ+\dfrac{6.0}{1.5}=%s$ %s (<C>). <W0> omits the weight component; <W1> takes friction in the wrong direction; <W2> uses $\cos$.' % (sf(a), MS2),
    **figs(incline_fig, 25, [(2.6, '', 0.9)], vel=('$v$', 'up'), surf='rough')))

# i5
Q.append(stmc(T, 2,
    r'一個方塊沿粗糙斜面向上滑，停下後再沿斜面滑回原處。以下哪些陳述是正確的？\\(1) 向上滑時加速度的量值大於向下滑時加速度的量值。\\(2) 向上滑和向下滑時，斜面施於方塊的法向反作用力相同。\\(3) 向上滑和向下滑時，摩擦力都沿斜面向下。',
    r'A block slides up a rough incline, stops, and then slides back down. Which of the following statements is/are correct?\\(1) The magnitude of the acceleration on the way up is greater than that on the way down.\\(2) The normal reaction on the block is the same on the way up and on the way down.\\(3) The friction acts down the slope both on the way up and on the way down.',
    '12',
    r'(1) 正確：向上時 $a=g\sin\theta+f/m$，向下時 $a=g\sin\theta-f/m$。(2) 正確：兩次都是 $R=mg\cos\theta$。(3) 錯誤：摩擦力與運動方向相反，向下滑時摩擦力沿斜面向上。',
    r'(1) Correct: up, $a=g\sin\theta+f/m$; down, $a=g\sin\theta-f/m$. (2) Correct: $R=mg\cos\theta$ in both cases. (3) Incorrect: friction opposes motion, so it acts up the slope on the way down.'))

# i6
s0, t0 = 3.0, 1.2
a = 2 * s0 / t0 ** 2
th = deg(math.asin(a / g))
Q.append(mc(T, 2,
    r'一個方塊由靜止開始沿光滑斜面滑下，1.2 s 內滑行了 3.0 m。斜面與水平所成的角是多少？' + GZ,
    r'A block is released from rest on a smooth incline and slides 3.0 m in 1.2 s. What is the angle between the incline and the horizontal? ' + GE,
    '$%s$' % dg(float(sf(th))), ['$%s$' % dg(float(sf(90 - th))), '$%s$' % dg(float(sf(deg(math.asin(s0 / t0 ** 2 / g))))), '$%s$' % dg(float(sf(deg(math.asin(s0 / t0 / t0 / g * 0 + (s0 / t0) / g)))))],
    r'$s=\frac12at^2$：$a=\dfrac{2(3.0)}{1.2^2}=%s$ %s；$\sin\theta=\dfrac{a}{g}$，$\theta=%s^\circ$（<C>）。<W0> 誤用 $\cos\theta=a/g$；<W1> 漏了 $\frac12$（$a=s/t^2$）；<W2> 把平均速率 $s/t$ 當作加速度。' % (sf(a), MS2, sf(th)),
    r'$s=\frac12at^2$: $a=\dfrac{2(3.0)}{1.2^2}=%s$ %s; $\sin\theta=\dfrac{a}{g}$, $\theta=%s^\circ$ (<C>). <W0> uses $\cos\theta=a/g$; <W1> omits the $\frac12$ ($a=s/t^2$); <W2> takes the average speed $s/t$ as the acceleration.' % (sf(a), MS2, sf(th))))

# i7
m, a = 2.5, 1.2
F = m * (a + g * sin(28))
Q.append(mc(T, 2,
    r'一個與斜面平行的力 $F$ 把一部 2.5 kg 的玩具車沿一個與水平成 $28^\circ$ 的光滑斜板向上拉，玩具車的加速度為 1.2 %s。求 $F$。' % MS2 + GZ,
    r'A force $F$ parallel to the slope pulls a 2.5 kg toy car up a smooth board inclined at $28^\circ$ to the horizontal. The acceleration of the car is 1.2 %s. Find $F$. ' % MS2 + GE,
    '%s N' % sf(F), ['%s N' % sf(m * a), '%s N' % sf(m * g * sin(28) - m * a), '%s N' % sf(m * (a + g * cos(28)))],
    r'$F-mg\sin28^\circ=ma$，$F=2.5(1.2+9.81\sin28^\circ)=%s$ N（<C>）。<W0> 漏了重量分量；<W1> 把 $ma$ 減去；<W2> 誤用 $\cos$。' % sf(F),
    r'$F-mg\sin28^\circ=ma$, $F=2.5(1.2+9.81\sin28^\circ)=%s$ N (<C>). <W0> omits the weight component; <W1> subtracts $ma$; <W2> uses $\cos$.' % sf(F),
    **figs(incline_fig, 28, [(2.4, '', 0.9)], pullF=('$F$', 'up', 0), surf='smooth')))

# i8
mA, mB, th8 = 4.0, 1.5, 15
a = (mB * g - mA * g * sin(th8)) / (mA + mB)
Q.append(mc(T, 2,
    r'方塊 A（4.0 kg）放在一個與水平成 $15^\circ$ 的光滑斜面上，以一條與斜面平行的輕繩跨過斜面頂端的光滑滑輪，連接懸掛着的方塊 B（1.5 kg），如圖所示。系統由靜止釋放。A 的加速度是多少？' + GZ,
    r'Block A (4.0 kg) is on a smooth incline at $15^\circ$ to the horizontal. A light string parallel to the incline passes over a smooth pulley at the top and is attached to a hanging block B (1.5 kg), as shown. The system is released from rest. What is the acceleration of A? ' + GE,
    '%s %s' % (sf(a), MS2), ['%s %s' % (sf(mB * g / (mA + mB)), MS2), '%s %s' % (sf((mB * g - mA * g * sin(th8)) / mB), MS2), '%s %s' % (sf((mB * g + mA * g * sin(th8)) / (mA + mB)), MS2)],
    r'整個系統：$a=\dfrac{m_Bg-m_Ag\sin15^\circ}{m_A+m_B}=\dfrac{%s-%s}{5.5}=%s$ %s（<C>）。<W0> 漏了 A 的重量分量；<W1> 只除以 B 的質量；<W2> 把 A 的重量分量加上去（方向錯）。' % (sf(mB * g, 4), sf(mA * g * sin(th8), 4), sf(a), MS2),
    r'Whole system: $a=\dfrac{m_Bg-m_Ag\sin15^\circ}{m_A+m_B}=\dfrac{%s-%s}{5.5}=%s$ %s (<C>). <W0> omits the weight component of A; <W1> divides by the mass of B only; <W2> adds the component of A (wrong direction).' % (sf(mB * g, 4), sf(mA * g * sin(th8), 4), sf(a), MS2),
    **figs(incline_fig, 15, [(5.2, 'A', 0.9)], W=7.6, hang='B', surf='smooth')))

# i9
mA, mB, f = 6.0, 1.5, 5.0
dA = mA * g * sin(35)
a = (dA - mB * g - f) / (mA + mB)
a0 = (dA - mB * g) / (mA + mB)
a2 = (dA - mB * g + f) / (mA + mB)
Q.append(mc(T, 3,
    r'方塊 A（6.0 kg）放在一個與水平成 $35^\circ$ 的粗糙斜面上，以一條與斜面平行的輕繩跨過斜面頂端的光滑滑輪，連接懸掛着的方塊 B（1.5 kg）。系統由靜止釋放後開始移動，A 所受的摩擦力為 5.0 N。以下哪項正確描述 A 的加速度？' + GZ,
    r'Block A (6.0 kg) is on a rough incline at $35^\circ$ to the horizontal. A light string parallel to the incline passes over a smooth pulley at the top and is attached to a hanging block B (1.5 kg). The system is released from rest and starts to move. The friction on A is 5.0 N. Which of the following correctly describes the acceleration of A? ' + GE,
    ('%s %s，沿斜面向下' % (sf(a), MS2), '%s %s, down the slope' % (sf(a), MS2)),
    [('%s %s，沿斜面向上' % (sf(a), MS2), '%s %s, up the slope' % (sf(a), MS2)),
     ('%s %s，沿斜面向下' % (sf(a0), MS2), '%s %s, down the slope' % (sf(a0), MS2)),
     ('%s %s，沿斜面向下' % (sf(a2), MS2), '%s %s, down the slope' % (sf(a2), MS2))],
    r'$m_Ag\sin35^\circ=%s$ N $>m_Bg+f=%s+5.0$ N，故 A 沿斜面向下滑，摩擦力沿斜面向上。$a=\dfrac{%s-%s-5.0}{7.5}=%s$ %s（<C>）。<W0> 方向錯；<W1> 漏了摩擦力；<W2> 把摩擦力方向弄錯。' % (sf(dA), sf(mB * g), sf(dA), sf(mB * g), sf(a), MS2),
    r'$m_Ag\sin35^\circ=%s$ N $>m_Bg+f=%s+5.0$ N, so A slides down and friction acts up the slope. $a=\dfrac{%s-%s-5.0}{7.5}=%s$ %s (<C>). <W0> has the wrong direction; <W1> ignores friction; <W2> takes friction in the wrong direction.' % (sf(dA), sf(mB * g), sf(dA), sf(mB * g), sf(a), MS2),
    **figs(incline_fig, 35, [(2.9, 'A', 0.8)], W=4.4, hang='B', surf='rough')))

# i10
r1 = sin(30) / sin(15)
Q.append(mc(T, 2,
    r'一個方塊由靜止開始沿光滑斜面滑下。若把斜面與水平所成的角由 $15^\circ$ 增至 $30^\circ$，方塊的加速度變為原來的多少倍？',
    r'A block is released from rest on a smooth incline. If the angle between the incline and the horizontal is increased from $15^\circ$ to $30^\circ$, by what factor does the acceleration of the block change?',
    sf(r1), ['2.00', sf(cos(30) / cos(15)), sf(math.tan(rad(30)) / math.tan(rad(15)))],
    r'$a=g\sin\theta$，比值 $=\dfrac{\sin30^\circ}{\sin15^\circ}=%s$（<C>）。<W0> 誤以為 $a$ 與角度成正比；<W1> 用了 $\cos$ 的比；<W2> 用了 $\tan$ 的比。' % sf(r1),
    r'$a=g\sin\theta$, ratio $=\dfrac{\sin30^\circ}{\sin15^\circ}=%s$ (<C>). <W0> assumes $a$ is proportional to the angle; <W1> uses the ratio of $\cos$; <W2> uses the ratio of $\tan$.' % sf(r1)))

# i11
m = 6.0
R = m * g * cos(40)
Q.append(mc(T, 1,
    r'一個 6.0 kg 的方塊放在一個與水平成 $40^\circ$ 的斜面上，沒有其他力垂直於斜面作用於方塊。斜面施於方塊的法向反作用力是多少？' + GZ,
    r'A 6.0 kg block is on an incline at $40^\circ$ to the horizontal. No other force acts on the block perpendicular to the incline. What is the normal reaction on the block by the incline? ' + GE,
    '%s N' % sf(R), ['%s N' % sf(m * g * sin(40)), '%s N' % sf(m * g), '%s N' % sf(m * g / cos(40))],
    r'垂直斜面合力為零：$R=mg\cos40^\circ=6.0(9.81)\cos40^\circ=%s$ N（<C>）。<W0> 是沿斜面的分量；<W1> 是整個重量；<W2> 錯把 $mg$ 除以 $\cos40^\circ$。' % sf(R),
    r'No net force normal to the slope: $R=mg\cos40^\circ=6.0(9.81)\cos40^\circ=%s$ N (<C>). <W0> is the component along the slope; <W1> is the whole weight; <W2> divides $mg$ by $\cos40^\circ$.' % sf(R)))

# i12
Q.append(stmc(T, 1,
    r'一輛汽車停泊在斜路上，保持靜止。以下哪些陳述是正確的？\\(1) 路面施於汽車的摩擦力沿斜路向上。\\(2) 路面施於汽車的法向反作用力等於汽車的重量。\\(3) 法向反作用力與摩擦力的合力豎直向上，量值等於汽車的重量。',
    r'A car is parked at rest on a sloping road. Which of the following statements is/are correct?\\(1) The friction on the car by the road acts up the slope.\\(2) The normal reaction on the car by the road equals the weight of the car.\\(3) The resultant of the normal reaction and the friction is vertically upward and equal in magnitude to the weight of the car.',
    '13',
    r'(1) 正確：摩擦力平衡重量沿斜路向下的分量。(2) 錯誤：$R=mg\cos\theta<mg$。(3) 正確：汽車只受重量、$R$ 和摩擦力，靜止時 $R$ 與摩擦力的合力必須與重量大小相等、方向相反。',
    r'(1) Correct: friction balances the component of weight down the slope. (2) Incorrect: $R=mg\cos\theta<mg$. (3) Correct: only weight, $R$ and friction act; at rest the resultant of $R$ and friction must be equal and opposite to the weight.'))

# i13
F, th = 30.0, 20
m = F / (2 * g * sin(th))
Q.append(mc(T, 3,
    r'一名學生用一個與斜面平行的 30 N 力，把一個箱子沿一個與水平成 $20^\circ$ 的粗糙斜面以勻速推上。後來發現，若不施力，箱子剛好能沿同一斜面以勻速滑下。假設兩種情況下摩擦力的量值相同，箱子的質量是多少？' + GZ,
    r'A student pushes a box up a rough incline at $20^\circ$ to the horizontal at constant velocity with a force of 30 N parallel to the incline. It is found that, with no applied force, the box can slide down the same incline at constant velocity. Assume the friction has the same magnitude in both cases. What is the mass of the box? ' + GE,
    '%s kg' % sf(m), ['%s kg' % sf(F / (g * sin(th))), '%s kg' % sf(F / (2 * g * cos(th))), '%s kg' % sf(F / (2 * g))],
    r'勻速滑下：$f=mg\sin20^\circ$；勻速推上：$30=mg\sin20^\circ+f=2mg\sin20^\circ$，$m=\dfrac{30}{2(9.81)\sin20^\circ}=%s$ kg（<C>）。<W0> 漏了摩擦力；<W1> 誤用 $\cos$；<W2> 漏了 $\sin20^\circ$。' % sf(m),
    r'Sliding down at constant velocity: $f=mg\sin20^\circ$. Pushed up at constant velocity: $30=mg\sin20^\circ+f=2mg\sin20^\circ$, $m=\dfrac{30}{2(9.81)\sin20^\circ}=%s$ kg (<C>). <W0> ignores friction; <W1> uses $\cos$; <W2> omits $\sin20^\circ$.' % sf(m)))

# i14
Q.append(mc(T, 1,
    r'一個方塊沿光滑斜面滑下。方塊的加速度的方向是怎樣的？',
    r'A block slides down a smooth incline. What is the direction of the acceleration of the block?',
    ('沿斜面向下', 'down the slope, parallel to the incline'),
    [('豎直向下', 'vertically downward'), ('垂直於斜面，指向斜面', 'perpendicular to the incline, into the incline'), ('水平', 'horizontal')],
    r'方塊受重量和法向反作用力；垂直斜面的力互相抵消，合力是 $mg\sin\theta$，沿斜面向下，故加速度沿斜面向下（<C>）。<W0> 是重量的方向，不是合力的方向。',
    r'The block is acted on by its weight and the normal reaction. Forces normal to the incline cancel; the resultant $mg\sin\theta$ acts down the slope, so the acceleration is down the slope (<C>). <W0> is the direction of the weight, not the resultant.'))

# i15
m, f = 70.0, 45.0
a = g * sin(12) - f / m
Q.append(mc(T, 1,
    r'一名滑雪者（連裝備共 70 kg）沿一個與水平成 $12^\circ$ 的雪坡滑下，所受的阻力共 45 N。滑雪者的加速度是多少？' + GZ,
    r'A skier (70 kg including equipment) slides down a snow slope at $12^\circ$ to the horizontal. The total resistive force on the skier is 45 N. What is the acceleration of the skier? ' + GE,
    '%s %s' % (sf(a), MS2), ['%s %s' % (sf(g * sin(12)), MS2), '%s %s' % (sf(g * sin(12) + f / m), MS2), '%s %s' % (sf(g * cos(12) - f / m), MS2)],
    r'$a=g\sin12^\circ-\dfrac{45}{70}=%s$ %s（<C>）。<W0> 漏了阻力；<W1> 阻力方向錯；<W2> 誤用 $\cos$。' % (sf(a), MS2),
    r'$a=g\sin12^\circ-\dfrac{45}{70}=%s$ %s (<C>). <W0> ignores the resistance; <W1> takes the resistance in the wrong direction; <W2> uses $\cos$.' % (sf(a), MS2)))

# i16
m, f = 0.80, 0.50
th = deg(math.asin(f / (m * g)))
Q.append(mc(T, 2,
    r'在實驗中，一輛 0.80 kg 的小車在跑道上運動時受到 0.50 N 的摩擦力。為了補償摩擦，把跑道一端墊高，使小車輕推後能沿跑道以勻速滑下。跑道與水平所成的角應是多少？' + GZ,
    r'In an experiment, a 0.80 kg trolley experiences a friction of 0.50 N when moving on a runway. To compensate for friction, one end of the runway is raised so that the trolley, once pushed, runs down at constant velocity. What should the angle between the runway and the horizontal be? ' + GE,
    '$%s$' % dg(float(sf(th))), ['$%s$' % dg(float(sf(90 - th))), '$%s$' % dg(float(sf(deg(math.asin(f / m))))), '$%s$' % dg(float(sf(deg(math.asin(f / g)))))],
    r'勻速：$mg\sin\theta=f$，$\sin\theta=\dfrac{0.50}{0.80(9.81)}$，$\theta=%s^\circ$（<C>）。<W0> 誤用 $\cos$；<W1> 漏了 $g$；<W2> 漏了質量。' % sf(th),
    r'Constant velocity: $mg\sin\theta=f$, $\sin\theta=\dfrac{0.50}{0.80(9.81)}$, $\theta=%s^\circ$ (<C>). <W0> uses $\cos$; <W1> omits $g$; <W2> omits the mass.' % sf(th)))

# i17
Q.append(mc(T, 3,
    r'方塊 P（2.0 kg）和方塊 Q（3.0 kg）互相接觸，放在一個與水平成 $30^\circ$ 的光滑斜面上，P 在 Q 的下方，如圖所示。兩個方塊由靜止釋放。在它們沿斜面滑下時，Q 施於 P 的力是多少？' + GZ,
    r'Blocks P (2.0 kg) and Q (3.0 kg) are in contact on a smooth incline at $30^\circ$ to the horizontal, with P below Q, as shown. The blocks are released from rest. What is the force exerted by Q on P as they slide down? ' + GE,
    '0', ['%s N' % sf(3.0 * g * sin(30)), '%s N' % sf(2.0 * g * sin(30)), '%s N' % sf(3.0 * g * cos(30))],
    r'若沒有接觸力，P 和 Q 各自的加速度都是 $g\sin30^\circ$，兩者不會互相擠壓，故接觸力為零（<C>）。<W0> 誤以為 Q 的重量分量全部推在 P 上；<W1> 是 P 自己的重量分量；<W2> 是 Q 垂直斜面的分量。',
    r'Without any contact force, P and Q would each have acceleration $g\sin30^\circ$, so they do not push on each other: the contact force is zero (<C>). <W0> assumes the whole component of the weight of Q pushes on P; <W1> is the component of P’s own weight; <W2> is the component of Q’s weight normal to the slope.',
    **figs(incline_fig, 30, [(2.0, 'P', 0.9), (2.9, 'Q', 0.9)], surf='smooth')))

# ---------------- 斜面 S ----------------
m = 12
Q.append(s(T, 1, 2, 3,
    r'一個 12 kg 的箱子放在一條與水平成 $15^\circ$ 的光滑斜道上。求箱子的重量沿斜道的分量及垂直斜道的分量。' + GZ,
    r'A 12 kg box is on a smooth ramp at $15^\circ$ to the horizontal. Find the components of the weight of the box along the ramp and perpendicular to the ramp. ' + GE,
    r'沿斜道：$mg\sin15^\circ=12(9.81)\sin15^\circ=%s$ N \quad 1A\\垂直斜道：$mg\cos15^\circ=%s$ N \quad 1A' % (sf(m * g * sin(15)), sf(m * g * cos(15))),
    r'Along the ramp: $mg\sin15^\circ=12(9.81)\sin15^\circ=%s$ N \quad 1A\\Perpendicular: $mg\cos15^\circ=%s$ N \quad 1A' % (sf(m * g * sin(15)), sf(m * g * cos(15)))))

m, Tn, f = 55.0, 150.0, 40.0
a = (Tn - f - m * g * sin(10)) / m
Q.append(s(T, 2, 2, 3,
    r'一個 55 kg 的雪橇被一條與雪坡平行的繩沿一個與水平成 $10^\circ$ 的雪坡向上拉。繩的張力為 150 N，雪橇所受的摩擦力為 40 N。求雪橇的加速度。' + GZ,
    r'A 55 kg sled is pulled up a snow slope at $10^\circ$ to the horizontal by a rope parallel to the slope. The tension in the rope is 150 N and the friction on the sled is 40 N. Find the acceleration of the sled. ' + GE,
    r'$150-40-55(9.81)\sin10^\circ=55a$ \quad 1M\\$a=%s$ %s（沿斜坡向上）\quad 1A' % (sf(a), MS2),
    r'$150-40-55(9.81)\sin10^\circ=55a$ \quad 1M\\$a=%s$ %s (up the slope) \quad 1A' % (sf(a), MS2)))

a = g * sin(32)
t = math.sqrt(2 * 3.2 / a)
Q.append(s(T, 2, 2, 3,
    r'一個方塊由靜止開始沿一個與水平成 $32^\circ$ 的光滑斜面滑下 3.2 m。求所需的時間。' + GZ,
    r'A block is released from rest and slides 3.2 m down a smooth incline at $32^\circ$ to the horizontal. Find the time taken. ' + GE,
    r'$a=g\sin32^\circ=%s$ %s \quad 1M\\$3.2=\frac12(%s)t^2$，$t=%s$ s \quad 1A' % (sf(a), MS2, sf(a), sf(t)),
    r'$a=g\sin32^\circ=%s$ %s \quad 1M\\$3.2=\frac12(%s)t^2$, $t=%s$ s \quad 1A' % (sf(a), MS2, sf(a), sf(t))))

m, u, d = 1.2, 5.0, 1.8
a = u ** 2 / (2 * d)
f = m * (a - g * sin(30))
Q.append(s(T, 3, 3, 4,
    r'一個 1.2 kg 的方塊以 5.0 %s 的初速沿一個與水平成 $30^\circ$ 的粗糙斜面向上滑，滑行 1.8 m 後停下。求方塊所受的摩擦力。' % MS + GZ,
    r'A 1.2 kg block is projected up a rough incline at $30^\circ$ to the horizontal with an initial speed of 5.0 %s. It stops after sliding 1.8 m. Find the friction acting on the block. ' % MS + GE,
    r'$0=5.0^2-2a(1.8)$，$a=%s$ %s \quad 1M\\$mg\sin30^\circ+f=ma$ \quad 1M\\$f=1.2(%s-4.905)=%s$ N \quad 1A' % (sf(a), MS2, sf(a), sf(f)),
    r'$0=5.0^2-2a(1.8)$, $a=%s$ %s \quad 1M\\$mg\sin30^\circ+f=ma$ \quad 1M\\$f=1.2(%s-4.905)=%s$ N \quad 1A' % (sf(a), MS2, sf(a), sf(f))))

a = g * sin(8)
Q.append(s(T, 1, 2, 2,
    r'一部玩具車沿一條與水平成 $8^\circ$ 的光滑斜板滑下。求玩具車的加速度。' + GZ,
    r'A toy car runs down a smooth board inclined at $8^\circ$ to the horizontal. Find the acceleration of the toy car. ' + GE,
    r'$a=g\sin8^\circ$ \quad 1M\\$=%s$ %s \quad 1A' % (sf(a), MS2),
    r'$a=g\sin8^\circ$ \quad 1M\\$=%s$ %s \quad 1A' % (sf(a), MS2)))

m = 62 / (g * sin(25))
Q.append(s(T, 2, 2, 3,
    r'一個木箱由一條與斜面平行的繩拉住，靜止在一個與水平成 $25^\circ$ 的光滑斜面上。繩的張力為 62 N。求木箱的質量。' + GZ,
    r'A crate is held at rest on a smooth incline at $25^\circ$ to the horizontal by a rope parallel to the incline. The tension in the rope is 62 N. Find the mass of the crate. ' + GE,
    r'$62=m(9.81)\sin25^\circ$ \quad 1M\\$m=%s$ kg \quad 1A' % sf(m),
    r'$62=m(9.81)\sin25^\circ$ \quad 1M\\$m=%s$ kg \quad 1A' % sf(m)))

m, a = 3.0, 2.0
f = m * g * sin(28) - m * a
F = m * g * sin(28) + f
Q.append(s(T, 3, 3, 4,
    r'一個 3.0 kg 的方塊沿一個與水平成 $28^\circ$ 的粗糙斜面滑下，加速度為 2.0 %s。若要用一個與斜面平行的力把方塊沿同一斜面以勻速推上，這個力須多大？假設摩擦力的量值不變。' % MS2 + GZ,
    r'A 3.0 kg block slides down a rough incline at $28^\circ$ to the horizontal with an acceleration of 2.0 %s. What force parallel to the incline is needed to push the block up the same incline at constant velocity? Assume the magnitude of friction is unchanged. ' % MS2 + GE,
    r'滑下：$f=mg\sin28^\circ-ma=%s-6.0=%s$ N \quad 1M\\勻速推上：$F=mg\sin28^\circ+f$ \quad 1M\\$F=%s$ N \quad 1A' % (sf(m * g * sin(28)), sf(f), sf(F)),
    r'Sliding down: $f=mg\sin28^\circ-ma=%s-6.0=%s$ N \quad 1M\\Pushed up at constant velocity: $F=mg\sin28^\circ+f$ \quad 1M\\$F=%s$ N \quad 1A' % (sf(m * g * sin(28)), sf(f), sf(F))))

# ---------------- 斜面 SQ ----------------
# isq1
m, Tn = 4.0, 30.0
W1 = m * g * sin(32)
f = Tn - W1
dec = (W1 + f) / m
Q.append(sq(T, 2,
    r'一個 4.0 kg 的方塊放在一個與水平成 $32^\circ$ 的粗糙斜面上，被一條與斜面平行的繩沿斜面向上拉，如圖所示。' + GZ,
    r'A 4.0 kg block on a rough incline at $32^\circ$ to the horizontal is pulled up the incline by a rope parallel to the incline, as shown. ' + GE,
    [P(2, 3, r'寫出作用於方塊的四個力，並指出各力的方向。', r'Name the four forces acting on the block and state the direction of each.',
       r'重量（豎直向下）；法向反作用力（垂直斜面向外）；繩的張力（沿斜面向上）；摩擦力（沿斜面向下）\quad 4 個力全對 2，對 2–3 個 1',
       r'Weight (vertically downward); normal reaction (perpendicular to the incline, outward); tension (up the slope); friction (down the slope) \quad all four 2, two or three 1', '2'),
     P(2, 3, r'張力為 30 N 時，方塊以勻速沿斜面向上移動。求方塊所受的摩擦力。', r'When the tension is 30 N, the block moves up the incline at constant velocity. Find the friction on the block.',
       r'$30=mg\sin32^\circ+f$ \quad 1M\\$f=30-%s=%s$ N \quad 1A' % (sf(W1), sf(f)),
       r'$30=mg\sin32^\circ+f$ \quad 1M\\$f=30-%s=%s$ N \quad 1A' % (sf(W1), sf(f)), '1M+1A'),
     P(2, 3, r'方塊向上移動時，繩突然斷了。求繩斷後一刻方塊的減速度。', r'While the block is moving up, the rope suddenly breaks. Find the deceleration of the block just after the rope breaks.',
       r'重量分量及摩擦力都沿斜面向下：$a=\dfrac{%s+%s}{4.0}$ \quad 1M\\$=%s$ %s \quad 1A' % (sf(W1), sf(f), sf(dec), MS2),
       r'Both the weight component and friction act down the slope: $a=\dfrac{%s+%s}{4.0}$ \quad 1M\\$=%s$ %s \quad 1A' % (sf(W1), sf(f), sf(dec), MS2), '1M+1A')],
    **figs(incline_fig, 32, [(2.4, '4.0 kg', 1.1)], pullF=('$T$', 'up', 0), surf='rough')))

# isq2
th = 6
a = g * sin(th)
ts = [0.4, 0.8, 1.2, 1.6]
ss = [0.5 * a * t * t for t in ts]
a_m = 2 * float(sf(ss[-1])) / 1.6 ** 2
th_m = deg(math.asin(a_m / g))
rows_zh = [('時間 $t$ / s', ['%.1f' % t for t in ts]), ('距離 $s$ / m', [sf(x) for x in ss])]
Q.append(sq(T, 2,
    r'一名學生把一輛小車放在傾斜的跑道上，由靜止釋放，並量度小車由起點滑行的距離 $s$ 與時間 $t$。結果如下表所示。假設摩擦力可忽略。' + GZ,
    r'A student releases a trolley from rest on an inclined runway and measures the distance $s$ travelled from the starting point at different times $t$. The results are shown in the table. Assume friction is negligible. ' + GE,
    [P(2, 3, r'用 $t=1.6$ s 的數據求小車的加速度。', r'Using the data at $t=1.6$ s, find the acceleration of the trolley.',
       r'$%s=\frac12a(1.6)^2$ \quad 1M\\$a=%s$ %s \quad 1A' % (sf(ss[-1]), sf(a_m), MS2),
       r'$%s=\frac12a(1.6)^2$ \quad 1M\\$a=%s$ %s \quad 1A' % (sf(ss[-1]), sf(a_m), MS2), '1M+1A'),
     P(2, 3, r'求跑道與水平所成的角。', r'Find the angle between the runway and the horizontal.',
       r'$a=g\sin\theta$ \quad 1M\\$\theta=%s^\circ$ \quad 1A' % sf(th_m),
       r'$a=g\sin\theta$ \quad 1M\\$\theta=%s^\circ$ \quad 1A' % sf(th_m), '1M+1A'),
     P(2, 3, r'事實上小車受到少量摩擦力。用 (b) 的方法算出的角度會比實際的角度大還是小？解釋你的答案。', r'In fact there is a small friction on the trolley. Would the angle calculated by the method in (b) be larger or smaller than the actual angle? Explain your answer.',
       r'有摩擦力時量得的加速度小於 $g\sin\theta$ \quad 1\\故算出的角度比實際的小 \quad 1',
       r'With friction, the measured acceleration is less than $g\sin\theta$ \quad 1\\so the calculated angle is smaller than the actual angle \quad 1', '1+1')],
    fig_zh=table('zh', rows_zh, cw=1.3, hw=2.4),
    fig_en=table('en', [('time $t$ / s', rows_zh[0][1]), ('distance $s$ / m', rows_zh[1][1])], cw=1.3, hw=2.6)))

# isq3
mA = 2.0
mB0 = mA * sin(35)
mB = 2.0
a = (mB * g - mA * g * sin(35)) / (mA + mB)
Tn = mB * (g - a)
Q.append(sq(T, 2,
    r'方塊 A（2.0 kg）放在一個與水平成 $35^\circ$ 的光滑斜面上，以一條與斜面平行的輕繩跨過斜面頂端的光滑滑輪，連接懸掛着的物體 B，如圖所示。' + GZ,
    r'Block A (2.0 kg) is on a smooth incline at $35^\circ$ to the horizontal. A light string parallel to the incline passes over a smooth pulley at the top and is attached to a hanging object B, as shown. ' + GE,
    [P(2, 3, r'若系統保持靜止，B 的質量是多少？', r'If the system stays at rest, what is the mass of B?',
       r'$m_Bg=m_Ag\sin35^\circ$ \quad 1M\\$m_B=%s$ kg \quad 1A' % sf(mB0),
       r'$m_Bg=m_Ag\sin35^\circ$ \quad 1M\\$m_B=%s$ kg \quad 1A' % sf(mB0), '1M+1A'),
     P(4, 5, r'把 B 換成一個 2.0 kg 的物體，然後由靜止釋放系統。求 A 的加速度及繩的張力。', r'B is replaced by a 2.0 kg object and the system is released from rest. Find the acceleration of A and the tension in the string.',
       r'$a=\dfrac{2.0(9.81)-2.0(9.81)\sin35^\circ}{2.0+2.0}$ \quad 1M\\$=%s$ %s（A 沿斜面向上）\quad 1A\\對 B：$2.0(9.81)-T=2.0a$ \quad 1M\\$T=%s$ N \quad 1A' % (sf(a), MS2, sf(Tn)),
       r'$a=\dfrac{2.0(9.81)-2.0(9.81)\sin35^\circ}{2.0+2.0}$ \quad 1M\\$=%s$ %s (A moves up the slope) \quad 1A\\For B: $2.0(9.81)-T=2.0a$ \quad 1M\\$T=%s$ N \quad 1A' % (sf(a), MS2, sf(Tn)), '1M+1A+1M+1A'),
     P(1, 2, r'解釋為何 (b) 中繩的張力小於 B 的重量。', r'Explain why the tension in (b) is less than the weight of B.',
       r'B 向下加速，作用於 B 的合力向下，故張力小於重量 \quad 1',
       r'B accelerates downward, so the net force on B is downward and the tension is less than its weight \quad 1', '1')],
    **figs(incline_fig, 35, [(2.7, 'A', 0.8)], W=4.4, hang='B', surf='smooth')))

# isq4
m, a, R = 1200.0, 0.50, 800.0
Wc = m * g * sin(6)
F = m * a + Wc + R
a2 = g * sin(6) - R / m
Q.append(sq(T, 2,
    r'一輛 1200 kg 的汽車沿一條與水平成 $6^\circ$ 的斜路向上行駛，汽車所受的阻力（包括空氣阻力及摩擦力）為 800 N。' + GZ,
    r'A 1200 kg car travels up a road inclined at $6^\circ$ to the horizontal. The total resistive force on the car (including air resistance and friction) is 800 N. ' + GE,
    [P(1, 2, r'求汽車的重量沿斜路的分量。', r'Find the component of the weight of the car along the road.',
       r'$mg\sin6^\circ=%s$ N \quad 1A' % sf(Wc), r'$mg\sin6^\circ=%s$ N \quad 1A' % sf(Wc), '1A'),
     P(2, 3, r'汽車以 0.50 %s 的加速度上斜。求引擎提供的推動力。' % MS2, r'The car accelerates up the slope at 0.50 %s. Find the driving force provided by the engine.' % MS2,
       r'$F-%s-800=1200(0.50)$ \quad 1M\\$F=%s$ N \quad 1A' % (sf(Wc), sf(F)),
       r'$F-%s-800=1200(0.50)$ \quad 1M\\$F=%s$ N \quad 1A' % (sf(Wc), sf(F)), '1M+1A'),
     P(2, 3, r'汽車到了斜路頂後掉頭，關掉引擎沿同一斜路滑下。假設阻力仍為 800 N，求汽車的加速度。', r'At the top the car turns round and rolls down the same road with the engine off. Assuming the resistive force is still 800 N, find the acceleration of the car.',
       r'$1200a=%s-800$ \quad 1M\\$a=%s$ %s（沿斜路向下）\quad 1A' % (sf(Wc), sf(a2), MS2),
       r'$1200a=%s-800$ \quad 1M\\$a=%s$ %s (down the road) \quad 1A' % (sf(Wc), sf(a2), MS2), '1M+1A')]))

# isq5
m, u, t1 = 0.80, 5.4, 0.80
a1 = u / t1
f = m * (a1 - g * sin(30))
a2 = g * sin(30) - f / m
d = u * t1 / 2
t2 = math.sqrt(2 * d / a2)
Q.append(sq(T, 3,
    r'一個 0.80 kg 的方塊以 5.4 %s 的初速沿一個與水平成 $30^\circ$ 的粗糙斜面向上滑，0.80 s 後停下，然後沿斜面滑回起點，如圖所示。假設摩擦力的量值不變。' % MS + GZ,
    r'A 0.80 kg block is projected up a rough incline at $30^\circ$ to the horizontal with an initial speed of 5.4 %s. It stops after 0.80 s and then slides back down to the starting point, as shown. Assume the magnitude of friction is constant. ' % MS + GE,
    [P(2, 3, r'求方塊向上滑時所受的摩擦力。', r'Find the friction on the block as it slides up.',
       r'$a=\dfrac{5.4}{0.80}=%s$ %s \quad 1M\\$f=0.80(%s-9.81\sin30^\circ)=%s$ N \quad 1A' % (sf(a1), MS2, sf(a1), sf(f)),
       r'$a=\dfrac{5.4}{0.80}=%s$ %s \quad 1M\\$f=0.80(%s-9.81\sin30^\circ)=%s$ N \quad 1A' % (sf(a1), MS2, sf(a1), sf(f)), '1M+1A'),
     P(2, 3, r'求方塊沿斜面滑下時的加速度。', r'Find the acceleration of the block as it slides down.',
       r'$0.80a=0.80(9.81)\sin30^\circ-%s$ \quad 1M\\$a=%s$ %s \quad 1A' % (sf(f), sf(a2), MS2),
       r'$0.80a=0.80(9.81)\sin30^\circ-%s$ \quad 1M\\$a=%s$ %s \quad 1A' % (sf(f), sf(a2), MS2), '1M+1A'),
     P(3, 4, r'求方塊滑回起點所需的時間（由停下的一刻起計），並解釋為何這段時間比 0.80 s 長。', r'Find the time taken for the block to slide back to the starting point (measured from the moment it stops), and explain why this time is longer than 0.80 s.',
       r'上滑距離 $=\frac12(5.4)(0.80)=%s$ m \quad 1M\\$%s=\frac12(%s)t^2$，$t=%s$ s \quad 1A\\下滑時加速度較小（摩擦力與重量分量方向相反），走同一距離需較長時間 \quad 1' % (sf(d), sf(d), sf(a2), sf(t2)),
       r'Distance up $=\frac12(5.4)(0.80)=%s$ m \quad 1M\\$%s=\frac12(%s)t^2$, $t=%s$ s \quad 1A\\The acceleration down is smaller (friction opposes the weight component), so it takes longer to cover the same distance \quad 1' % (sf(d), sf(d), sf(a2), sf(t2)), '1M+1A+1')],
    **figs(incline_fig, 30, [(1.6, '', 0.9)], vel=('5.4 m s$^{-1}$', 'up'), surf='rough')))

# isq6
a = g * sin(24)
t = math.sqrt(2 * 1.5 / a)
Q.append(sq(T, 1,
    r'一個質量為 $m$ 的方塊放在一個與水平成 $\theta$ 的光滑斜面上。' + GZ,
    r'A block of mass $m$ is on a smooth incline at an angle $\theta$ to the horizontal. ' + GE,
    [P(2, 3, r'證明方塊的加速度 $a=g\sin\theta$。', r'Show that the acceleration of the block is $a=g\sin\theta$.',
       r'沿斜面的合力 $=mg\sin\theta$ \quad 1\\$mg\sin\theta=ma \Rightarrow a=g\sin\theta$ \quad 1',
       r'Net force along the slope $=mg\sin\theta$ \quad 1\\$mg\sin\theta=ma \Rightarrow a=g\sin\theta$ \quad 1', '1+1'),
     P(2, 3, r'一個 0.20 kg 的方塊和一個 2.0 kg 的方塊在同一時間由同一位置沿同一光滑斜面由靜止滑下。哪一個先到達斜面底？解釋你的答案。', r'A 0.20 kg block and a 2.0 kg block are released from rest at the same time and the same position on the same smooth incline. Which one reaches the bottom first? Explain your answer.',
       r'兩者同時到達 \quad 1\\加速度 $g\sin\theta$ 與質量無關 \quad 1',
       r'They reach the bottom at the same time \quad 1\\since the acceleration $g\sin\theta$ does not depend on mass \quad 1', '1+1'),
     P(2, 3, r'斜面長 1.5 m，$\theta=24^\circ$。求方塊由頂端滑到底所需的時間。', r'The incline is 1.5 m long and $\theta=24^\circ$. Find the time for a block to slide from the top to the bottom.',
       r'$a=9.81\sin24^\circ=%s$ %s；$1.5=\frac12(%s)t^2$ \quad 1M\\$t=%s$ s \quad 1A' % (sf(a), MS2, sf(a), sf(t)),
       r'$a=9.81\sin24^\circ=%s$ %s; $1.5=\frac12(%s)t^2$ \quad 1M\\$t=%s$ s \quad 1A' % (sf(a), MS2, sf(a), sf(t)), '1M+1A')]))

# isq7
mP, mQ, F = 2.0, 3.0, 40.0
a = (F - (mP + mQ) * g * sin(25)) / (mP + mQ)
Tn = mP * (a + g * sin(25))
Q.append(sq(T, 3,
    r'方塊 P（2.0 kg）和方塊 Q（3.0 kg）以一條輕繩連接，放在一個與水平成 $25^\circ$ 的光滑斜面上。一個與斜面平行的 40 N 力 $F$ 把 Q 沿斜面向上拉，P 在 Q 的下方，如圖所示。' + GZ,
    r'Blocks P (2.0 kg) and Q (3.0 kg) are connected by a light string on a smooth incline at $25^\circ$ to the horizontal. A 40 N force $F$ parallel to the incline pulls Q up the incline, with P below Q, as shown. ' + GE,
    [P(2, 3, r'求兩個方塊的加速度。', r'Find the acceleration of the blocks.',
       r'$40-5.0(9.81)\sin25^\circ=5.0a$ \quad 1M\\$a=%s$ %s \quad 1A' % (sf(a), MS2),
       r'$40-5.0(9.81)\sin25^\circ=5.0a$ \quad 1M\\$a=%s$ %s \quad 1A' % (sf(a), MS2), '1M+1A'),
     P(2, 3, r'求連接 P 和 Q 的繩的張力。', r'Find the tension in the string connecting P and Q.',
       r'對 P：$T-2.0(9.81)\sin25^\circ=2.0a$ \quad 1M\\$T=%s$ N \quad 1A' % sf(Tn),
       r'For P: $T-2.0(9.81)\sin25^\circ=2.0a$ \quad 1M\\$T=%s$ N \quad 1A' % sf(Tn), '1M+1A'),
     P(2, 3, r'若把斜面的傾角增大（$F$ 不變，兩個方塊仍沿斜面向上加速），繩的張力會怎樣改變？解釋你的答案。', r'If the angle of the incline is increased ($F$ unchanged and the blocks still accelerate up the incline), how would the tension in the string change? Explain your answer.',
       r'$T=m_P(a+g\sin\theta)=m_P\cdot\dfrac{F}{m_P+m_Q}$ \quad 1\\與 $\theta$ 無關，故張力不變（仍為 %s N）\quad 1' % sf(Tn),
       r'$T=m_P(a+g\sin\theta)=m_P\cdot\dfrac{F}{m_P+m_Q}$ \quad 1\\which does not depend on $\theta$, so the tension is unchanged (still %s N) \quad 1' % sf(Tn), '1+1')],
    **figs(incline_fig, 25, [(1.9, 'P', 0.8), (3.4, 'Q', 0.8)], W=5.4, ropes=[(0, 1)], pullF=('$F$', 'up', 1), surf='smooth')))

# isq8
m = 2.0
f15, R15 = m * g * sin(15), m * g * cos(15)
fk = m * g * sin(31) - m * 1.2
Q.append(sq(T, 2,
    r'一個 2.0 kg 的方塊放在一塊粗糙木板上，木板一端慢慢被抬高，如圖所示。' + GZ,
    r'A 2.0 kg block is placed on a rough plank. One end of the plank is slowly raised, as shown. ' + GE,
    [P(2, 3, r'當木板與水平成 $15^\circ$ 時，方塊仍然靜止。求作用於方塊的摩擦力及法向反作用力。', r'When the plank is at $15^\circ$ to the horizontal, the block is still at rest. Find the friction and the normal reaction on the block.',
       r'$f=mg\sin15^\circ=%s$ N \quad 1A\\$R=mg\cos15^\circ=%s$ N \quad 1A' % (sf(f15), sf(R15)),
       r'$f=mg\sin15^\circ=%s$ N \quad 1A\\$R=mg\cos15^\circ=%s$ N \quad 1A' % (sf(f15), sf(R15)), '1A+1A'),
     P(2, 3, r'方塊仍然靜止時，若傾角增大，摩擦力和法向反作用力會怎樣改變？', r'While the block remains at rest, how do the friction and the normal reaction change as the angle increases?',
       r'摩擦力 $=mg\sin\theta$，增大 \quad 1\\法向反作用力 $=mg\cos\theta$，減小 \quad 1',
       r'Friction $=mg\sin\theta$ increases \quad 1\\Normal reaction $=mg\cos\theta$ decreases \quad 1', '1+1'),
     P(2, 3, r'當傾角為 $31^\circ$ 時，方塊開始沿木板滑下，加速度為 1.2 %s。求此時作用於方塊的摩擦力。' % MS2, r'At $31^\circ$, the block starts to slide down with an acceleration of 1.2 %s. Find the friction on the block at this moment.' % MS2,
       r'$mg\sin31^\circ-f=ma$ \quad 1M\\$f=%s-2.4=%s$ N \quad 1A' % (sf(m * g * sin(31)), sf(fk)),
       r'$mg\sin31^\circ-f=ma$ \quad 1M\\$f=%s-2.4=%s$ N \quad 1A' % (sf(m * g * sin(31)), sf(fk)), '1M+1A')],
    **figs(incline_fig, 15, [(3.0, '2.0 kg', 1.1)], W=5.4, anglab=r'$\theta$', surf='rough')))

# isq9
m, thc, ac = 15.0, 9, 0.60
f1 = m * g * sin(thc)
f2 = f1 + m * ac
Q.append(sq(T, 2,
    r'一個 15 kg 的箱子放在一條與水平成 $9^\circ$ 的輸送帶上，隨輸送帶向上移動，箱子沒有在輸送帶上滑動，如圖所示。' + GZ,
    r'A 15 kg box is on a conveyor belt inclined at $9^\circ$ to the horizontal. It moves up with the belt without slipping, as shown. ' + GE,
    [P(1, 2, r'指出輸送帶施於箱子的摩擦力的方向，並解釋。', r'State the direction of the friction on the box by the belt and explain.',
       r'沿輸送帶向上，以平衡重量沿輸送帶向下的分量（或提供向上的加速度）\quad 1',
       r'Up the belt, to balance the component of weight down the belt (or to provide the upward acceleration) \quad 1', '1'),
     P(2, 3, r'輸送帶以勻速移動。求摩擦力的量值。', r'The belt moves at constant velocity. Find the magnitude of the friction.',
       r'$f=mg\sin9^\circ$ \quad 1M\\$=%s$ N \quad 1A' % sf(f1), r'$f=mg\sin9^\circ$ \quad 1M\\$=%s$ N \quad 1A' % sf(f1), '1M+1A'),
     P(2, 3, r'輸送帶改以 0.60 %s 的加速度向上加速，箱子仍沒有滑動。求摩擦力的量值。' % MS2, r'The belt now accelerates upward at 0.60 %s and the box still does not slip. Find the magnitude of the friction.' % MS2,
       r'$f-mg\sin9^\circ=ma$ \quad 1M\\$f=%s+15(0.60)=%s$ N \quad 1A' % (sf(f1), sf(f2)),
       r'$f-mg\sin9^\circ=ma$ \quad 1M\\$f=%s+15(0.60)=%s$ N \quad 1A' % (sf(f1), sf(f2)), '1M+1A')],
    **figs(incline_fig, 9, [(3.2, '15 kg', 1.2)], W=6.0, vel=('', 'up'),
           extra='')))

# isq10
m = 50.0
T0 = m * g * sin(20)
a = (200 - T0) / m
Q.append(sq(T, 1,
    r'工人用一條與斜道平行的繩，把一個 50 kg 的箱子沿一條與水平成 $20^\circ$ 的光滑斜道向上拉，如圖所示。' + GZ,
    r'A worker pulls a 50 kg box up a smooth ramp inclined at $20^\circ$ to the horizontal using a rope parallel to the ramp, as shown. ' + GE,
    [P(2, 3, r'要使箱子以勻速沿斜道向上移動，繩的張力須多大？', r'What tension is needed to move the box up the ramp at constant velocity?',
       r'$T=mg\sin20^\circ$ \quad 1M\\$=%s$ N \quad 1A' % sf(T0), r'$T=mg\sin20^\circ$ \quad 1M\\$=%s$ N \quad 1A' % sf(T0), '1M+1A'),
     P(2, 3, r'若繩的張力為 200 N，求箱子的加速度。', r'If the tension is 200 N, find the acceleration of the box.',
       r'$200-%s=50a$ \quad 1M\\$a=%s$ %s \quad 1A' % (sf(T0), sf(a), MS2),
       r'$200-%s=50a$ \quad 1M\\$a=%s$ %s \quad 1A' % (sf(T0), sf(a), MS2), '1M+1A')],
    **figs(incline_fig, 20, [(2.8, '50 kg', 1.0)], pullF=('$T$', 'up', 0), surf='smooth')))

# =====================================================================
# 連接體 conn：MC 17、SQ 10、S 7
# =====================================================================
T = 'conn'

# c1
Q.append(mc(T, 1,
    r'一個 21 N 的水平力推着兩個互相接觸的方塊（3.0 kg 和 4.0 kg）在光滑水平面上移動，如圖所示。方塊的加速度是多少？',
    r'A horizontal force of 21 N pushes two blocks (3.0 kg and 4.0 kg) in contact along a smooth horizontal surface, as shown. What is the acceleration of the blocks?',
    '3.0 ' + MS2, ['7.0 ' + MS2, '5.3 ' + MS2, '6.0 ' + MS2],
    r'把兩個方塊當作一個物體：$a=\dfrac{21}{3.0+4.0}=3.0$ %s（<C>）。<W0> 只用 3.0 kg；<W1> 只用 4.0 kg；<W2> 把總質量當作 3.5 kg（取了平均）。' % MS2,
    r'Treat both blocks as one body: $a=\dfrac{21}{3.0+4.0}=3.0$ %s (<C>). <W0> uses 3.0 kg only; <W1> uses 4.0 kg only; <W2> uses the average mass 3.5 kg.' % MS2,
    **figs(line_fig, [('3.0 kg', 1.4), ('4.0 kg', 1.6)], push='21 N')))

# c2
F, m1, m2 = 24.0, 3.0, 5.0
a = F / (m1 + m2)
Nc = m2 * a
Q.append(mc(T, 2,
    r'一個 24 N 的水平力推着方塊 P（3.0 kg），P 再推着方塊 Q（5.0 kg）在光滑水平面上移動。P 施於 Q 的力是多少？',
    r'A horizontal force of 24 N pushes block P (3.0 kg), which in turn pushes block Q (5.0 kg) along a smooth horizontal surface. What is the force exerted by P on Q?',
    '%s N' % sf(Nc), ['24 N', '%s N' % sf(m1 * a), '%s N' % sf(F / 2)],
    r'$a=\dfrac{24}{8.0}=3.0$ %s；隔離 Q：$N=5.0(3.0)=%s$ N（<C>）。<W0> 誤以為整個推力傳到 Q；<W1> 用了 P 的質量；<W2> 把推力平分。' % (MS2, sf(Nc)),
    r'$a=\dfrac{24}{8.0}=3.0$ %s; isolating Q: $N=5.0(3.0)=%s$ N (<C>). <W0> assumes the whole push reaches Q; <W1> uses the mass of P; <W2> splits the force equally.' % (MS2, sf(Nc))))

# c3
Q.append(stmc(T, 2,
    r'兩個質量不同的方塊 X 和 Y 互相接觸，放在光滑水平面上。第一次用水平力 $F$ 從 X 的一邊推，第二次用同一個力 $F$ 從 Y 的一邊推。以下哪些陳述是正確的？\\(1) 兩次方塊的加速度相同。\\(2) 兩次 X 和 Y 之間的接觸力相同。\\(3) 兩次接觸力的總和等於 $F$。',
    r'Two blocks X and Y of different masses are in contact on a smooth horizontal surface. First, a horizontal force $F$ pushes from the side of X; then the same force $F$ pushes from the side of Y. Which of the following statements is/are correct?\\(1) The acceleration of the blocks is the same in both cases.\\(2) The contact force between X and Y is the same in both cases.\\(3) The sum of the contact forces in the two cases equals $F$.',
    '13',
    r'(1) 正確：$a=F/(m_X+m_Y)$。(2) 錯誤：從 X 推時接觸力 $=m_Ya$，從 Y 推時 $=m_Xa$，質量不同故不同。(3) 正確：$m_Ya+m_Xa=(m_X+m_Y)a=F$。',
    r'(1) Correct: $a=F/(m_X+m_Y)$. (2) Incorrect: pushing from X, contact force $=m_Ya$; from Y, it is $m_Xa$; the masses differ. (3) Correct: $m_Ya+m_Xa=(m_X+m_Y)a=F$.'))

# c4
mw, a = 2.0e4, 0.25
Q.append(mc(T, 2,
    r'一部火車頭拉着三卡相同的貨卡在水平路軌上以 0.25 %s 的加速度前進，每卡貨卡的質量為 $2.0\times10^4$ kg，摩擦力可忽略。第二卡與第三卡貨卡之間的連接器的張力是多少？' % MS2,
    r'A locomotive pulls three identical wagons along a horizontal track with an acceleration of 0.25 %s. Each wagon has a mass of $2.0\times10^4$ kg and friction is negligible. What is the tension in the coupling between the second and the third wagon?' % MS2,
    r'$%s$ N' % sci(mw * a), [r'$%s$ N' % sci(2 * mw * a), r'$%s$ N' % sci(3 * mw * a), r'$%s$ N' % sci(mw * a / 2)],
    r'這個連接器只拉第三卡：$T=2.0\times10^4(0.25)=%s$ N（<C>）。<W0> 是第一、二卡之間的張力；<W1> 是火車頭與第一卡之間的張力；<W2> 錯把結果減半。' % sci(mw * a),
    r'This coupling pulls only the third wagon: $T=2.0\times10^4(0.25)=%s$ N (<C>). <W0> is the tension between the first and second wagons; <W1> is that between the locomotive and the first wagon; <W2> halves the answer.' % sci(mw * a),
))

# c5
mc_, mt, F, fc, ft = 1300.0, 700.0, 3000.0, 400.0, 200.0
a = (F - fc - ft) / (mc_ + mt)
Tn = mt * a + ft
Q.append(mc(T, 3,
    r'一輛 1300 kg 的汽車以拖桿拖着一輛 700 kg 的拖卡在水平路上加速。引擎的推動力為 3000 N，汽車和拖卡所受的阻力分別為 400 N 和 200 N。拖桿的張力是多少？',
    r'A 1300 kg car tows a 700 kg trailer with a tow bar along a horizontal road. The driving force of the engine is 3000 N. The resistive forces on the car and the trailer are 400 N and 200 N respectively. What is the tension in the tow bar?',
    '%s N' % sf(Tn), ['%s N' % sf(mt * a), '%s N' % sf(F * mt / (mc_ + mt)), '%s N' % sf(mt * a + ft + fc)],
    r'整體：$a=\dfrac{3000-400-200}{2000}=%s$ %s；隔離拖卡：$T-200=700a$，$T=%s$ N（<C>）。<W0> 漏了拖卡的阻力；<W1> 按質量比分推動力，忽略阻力；<W2> 把汽車的阻力也加到拖卡上。' % (sf(a), MS2, sf(Tn)),
    r'Whole system: $a=\dfrac{3000-400-200}{2000}=%s$ %s; trailer alone: $T-200=700a$, $T=%s$ N (<C>). <W0> omits the resistance on the trailer; <W1> shares the driving force by mass and ignores resistances; <W2> also adds the resistance on the car.' % (sf(a), MS2, sf(Tn)),
    **figs(line_fig, [(r'700 kg', 1.6), (r'1300 kg', 2.0)], joint='bar', wheels=True, pull='3000 N', surf='road')))

# c6
mb, mt, F = 1.5, 6.0, 15.0
a = F / (mb + mt)
Q.append(mc(T, 2,
    r'一個 1.5 kg 的箱子放在一輛 6.0 kg 的小車上。一個 15 N 的水平力拉動小車在光滑水平面上移動，箱子與小車一起移動，沒有滑動，如圖所示。小車施於箱子的摩擦力是多少？',
    r'A 1.5 kg box rests on a 6.0 kg trolley. A horizontal force of 15 N pulls the trolley along a smooth horizontal surface and the box moves with the trolley without slipping, as shown. What is the friction on the box by the trolley?',
    '%s N' % sf(mb * a), ['15 N', '%s N' % sf(mt * a), '%s N' % sf(mb * F / mt)],
    r'$a=\dfrac{15}{7.5}=2.0$ %s；箱子只靠摩擦力加速：$f=1.5(2.0)=%s$ N（<C>）。<W0> 誤以為整個拉力作用於箱子；<W1> 是作用於小車的合力；<W2> 錯用小車的質量求 $a$。' % (MS2, sf(mb * a)),
    r'$a=\dfrac{15}{7.5}=2.0$ %s; friction alone accelerates the box: $f=1.5(2.0)=%s$ N (<C>). <W0> assumes the whole pull acts on the box; <W1> is the net force on the trolley; <W2> finds $a$ using the trolley mass only.' % (MS2, sf(mb * a)),
    **figs(trolley_fig, '1.5 kg', '6.0 kg', F='15 N')))

# c7
F, Nc, mA = 20.0, 8.0, 3.0
a = (F - Nc) / mA
mB = Nc / a
Q.append(mc(T, 2,
    r'一個 20 N 的水平力推着方塊 A（3.0 kg），A 再推着方塊 B 在光滑水平面上移動。A 施於 B 的力為 8.0 N。B 的質量是多少？',
    r'A horizontal force of 20 N pushes block A (3.0 kg), which in turn pushes block B along a smooth horizontal surface. The force exerted by A on B is 8.0 N. What is the mass of B?',
    '%s kg' % sf(mB), ['%s kg' % sf(mA * Nc / F), '%s kg' % sf(mA * (F - Nc) / Nc), '%s kg' % sf(Nc / mA)],
    r'隔離 A：$20-8.0=3.0a$，$a=4.0$ %s；隔離 B：$m_B=\dfrac{8.0}{4.0}=%s$ kg（<C>）。<W0> 錯以為 $a=F/m_A$；<W1> 把比例倒轉；<W2> 錯把 8.0 N 除以 A 的質量。' % (MS2, sf(mB)),
    r'Isolating A: $20-8.0=3.0a$, $a=4.0$ %s; isolating B: $m_B=\dfrac{8.0}{4.0}=%s$ kg (<C>). <W0> takes $a=F/m_A$; <W1> inverts the ratio; <W2> divides 8.0 N by the mass of A.' % (MS2, sf(mB))))

# c8
Q.append(mc(T, 1,
    r'一輛汽車拖着一輛拖卡在水平路上向前加速。以下哪項正確比較拖卡施於汽車的力 $F_1$ 與汽車施於拖卡的力 $F_2$？',
    r'A car tows a trailer and accelerates forward along a horizontal road. Which of the following correctly compares the force $F_1$ exerted by the trailer on the car with the force $F_2$ exerted by the car on the trailer?',
    ('$F_1$ 和 $F_2$ 量值相等，方向相反', '$F_1$ and $F_2$ are equal in magnitude and opposite in direction'),
    [('$F_2$ 大於 $F_1$，因為拖卡向前加速', '$F_2$ is greater than $F_1$ because the trailer accelerates forward'),
     ('$F_1$ 大於 $F_2$，因為汽車較重', '$F_1$ is greater than $F_2$ because the car is heavier'),
     ('$F_1$ 和 $F_2$ 量值相等，方向相同', '$F_1$ and $F_2$ are equal in magnitude and in the same direction')],
    r'$F_1$ 和 $F_2$ 是作用力與反作用力（牛頓第三定律），任何時候都量值相等、方向相反（<C>）。拖卡加速是因為 $F_2$ 大於作用於拖卡的阻力，而不是因為 $F_2>F_1$。',
    r'$F_1$ and $F_2$ are an action–reaction pair (Newton’s third law): always equal in magnitude and opposite in direction (<C>). The trailer accelerates because $F_2$ exceeds the resistance on the trailer, not because $F_2>F_1$.'))

# c9
F, m1, m2, f1, f2 = 50.0, 4.0, 6.0, 10.0, 10.0
a = (F - f1 - f2) / (m1 + m2)
Tn = m1 * a + f1
Q.append(mc(T, 2,
    r'方塊 X（4.0 kg）和方塊 Y（6.0 kg）以一條水平輕繩連接，放在粗糙水平地面上。一個 50 N 的水平力拉着 Y，使兩個方塊一起加速，X 在後面，如圖所示。X 和 Y 所受的摩擦力各為 10 N。繩的張力是多少？',
    r'Blocks X (4.0 kg) and Y (6.0 kg) are connected by a horizontal light string on a rough horizontal floor. A horizontal force of 50 N pulls Y so that both blocks accelerate, with X behind, as shown. The friction on each of X and Y is 10 N. What is the tension in the string?',
    '%s N' % sf(Tn), ['%s N' % sf(F * m1 / (m1 + m2)), '%s N' % sf(m1 * a), '%s N' % sf(m2 * a + f2)],
    r'整體：$a=\dfrac{50-20}{10}=3.0$ %s；隔離 X：$T-10=4.0(3.0)$，$T=%s$ N（<C>）。<W0> 按質量比分拉力（只在摩擦力與質量成正比時才成立）；<W1> 漏了 X 的摩擦力；<W2> 隔離了錯的方塊。' % (MS2, sf(Tn)),
    r'Whole system: $a=\dfrac{50-20}{10}=3.0$ %s; isolating X: $T-10=4.0(3.0)$, $T=%s$ N (<C>). <W0> shares the pull by mass ratio (valid only if friction were proportional to mass); <W1> omits the friction on X; <W2> isolates the wrong block.' % (MS2, sf(Tn)),
    **figs(line_fig, [('X', 1.3), ('Y', 1.6)], joint='rope', pull='50 N', surf='rough')))

# c10
Q.append(mc(T, 2,
    r'三個方塊 P（1.0 kg）、Q（2.0 kg）和 R（3.0 kg）排成一行，互相接觸，放在光滑水平面上。一個水平力推着 P，使三個方塊一起加速，如圖所示。P 與 Q 之間的接觸力和 Q 與 R 之間的接觸力之比是多少？',
    r'Three blocks P (1.0 kg), Q (2.0 kg) and R (3.0 kg) are placed in a row in contact on a smooth horizontal surface. A horizontal force pushes P so that the three blocks accelerate together, as shown. What is the ratio of the contact force between P and Q to that between Q and R?',
    '5 : 3', ['3 : 5', '1 : 2', '1 : 1'],
    r'P 與 Q 之間的力推動 Q 和 R：$N_1=(2.0+3.0)a$；Q 與 R 之間的力只推動 R：$N_2=3.0a$。$N_1:N_2=5:3$（<C>）。<W0> 比例倒轉；<W1> 用了 P 和 Q 的質量比；<W2> 誤以為力在各方塊之間不變。',
    r'The force between P and Q accelerates Q and R: $N_1=(2.0+3.0)a$; the force between Q and R accelerates R only: $N_2=3.0a$. $N_1:N_2=5:3$ (<C>). <W0> inverts the ratio; <W1> uses the mass ratio of P and Q; <W2> assumes the force is the same throughout.',
    **figs(line_fig, [('P', 1.0), ('Q', 1.3), ('R', 1.6)], push='$F$')))

# c11
T1, mb, Rb = 9.6e3, 8.0e3, 1.2e3
a = (T1 - 2 * Rb) / (2 * mb)
Q.append(mc(T, 2,
    r'一艘拖船以纜繩拖着兩艘相同的駁船在水中前進，兩艘駁船以另一條纜繩前後相連。每艘駁船的質量為 $8.0\times10^3$ kg，所受水的阻力為 $1.2\times10^3$ N。拖船與第一艘駁船之間纜繩的張力為 $9.6\times10^3$ N。駁船的加速度是多少？',
    r'A tug tows two identical barges in a line through the water with cables; the two barges are joined by another cable. Each barge has a mass of $8.0\times10^3$ kg and experiences a water resistance of $1.2\times10^3$ N. The tension in the cable between the tug and the first barge is $9.6\times10^3$ N. What is the acceleration of the barges?',
    '%s %s' % (sf(a, 2), MS2), ['%s %s' % (sf((T1 - Rb) / (2 * mb), 2), MS2), '%s %s' % (sf(T1 / (2 * mb), 2), MS2), '%s %s' % (sf((T1 - 2 * Rb) / mb, 2), MS2)],
    r'把兩艘駁船當作一個物體：$a=\dfrac{9.6\times10^3-2(1.2\times10^3)}{2(8.0\times10^3)}=%s$ %s（<C>）。<W0> 只減去一艘駁船的阻力；<W1> 漏了阻力；<W2> 只用一艘駁船的質量。' % (sf(a, 2), MS2),
    r'Treat both barges as one body: $a=\dfrac{9.6\times10^3-2(1.2\times10^3)}{2(8.0\times10^3)}=%s$ %s (<C>). <W0> subtracts the resistance on one barge only; <W1> ignores resistance; <W2> uses the mass of one barge only.' % (sf(a, 2), MS2)))

# c12
fmax, mb, mt = 6.0, 2.0, 8.0
Fm = fmax / mb * (mb + mt)
Q.append(mc(T, 3,
    r'一個 2.0 kg 的箱子放在一輛 8.0 kg 的小車上，小車在光滑水平面上。箱子與小車之間的摩擦力最大可達 6.0 N。用水平力拉動小車，要使箱子不在小車上滑動，拉力最大可以是多少？',
    r'A 2.0 kg box rests on an 8.0 kg trolley on a smooth horizontal surface. The friction between the box and the trolley can be at most 6.0 N. The trolley is pulled by a horizontal force. What is the maximum pulling force for which the box does not slip on the trolley?',
    '%s N' % sf(Fm, 2), ['6.0 N', '%s N' % sf(fmax / mb * mt, 2), '%s N' % sf(fmax / mt * (mb + mt), 2)],
    r'箱子的最大加速度 $=\dfrac{6.0}{2.0}=3.0$ %s；整體：$F=(2.0+8.0)(3.0)=%s$ N（<C>）。<W0> 誤以為拉力等於最大摩擦力；<W1> 只計小車的質量；<W2> 錯用小車的質量求最大加速度。' % (MS2, sf(Fm, 2)),
    r'Maximum acceleration of the box $=\dfrac{6.0}{2.0}=3.0$ %s; whole system: $F=(2.0+8.0)(3.0)=%s$ N (<C>). <W0> takes the pull equal to the maximum friction; <W1> uses the trolley mass only; <W2> uses the trolley mass to find the maximum acceleration.' % (MS2, sf(Fm, 2))))

# c13
Q.append(mc(T, 1,
    r'方塊 A（4.5 kg）和方塊 B（0.50 kg）以一條水平輕繩連接，放在光滑水平面上。一個 10 N 的水平力拉着 A，B 在後面跟着。繩的張力是多少？',
    r'Blocks A (4.5 kg) and B (0.50 kg) are connected by a horizontal light string on a smooth horizontal surface. A horizontal force of 10 N pulls A, with B following behind. What is the tension in the string?',
    '1.0 N', ['10 N', '9.0 N', '5.0 N'],
    r'$a=\dfrac{10}{5.0}=2.0$ %s；繩只拉 B：$T=0.50(2.0)=1.0$ N（<C>）。<W0> 誤以為張力等於拉力；<W1> 用了 A 的質量；<W2> 把拉力平分。' % MS2,
    r'$a=\dfrac{10}{5.0}=2.0$ %s; the string pulls B only: $T=0.50(2.0)=1.0$ N (<C>). <W0> takes the tension as the applied force; <W1> uses the mass of A; <W2> splits the force equally.' % MS2))

# c14
Q.append(mc(T, 2,
    r'方塊 A（2.0 kg）和方塊 B（6.0 kg）以一條水平輕繩連接，放在光滑水平面上。一個 16 N 的水平力拉着 A，B 在後面。若把兩個方塊的位置對調（拉力改為拉着 B，A 在後面），繩的張力變成多少？',
    r'Blocks A (2.0 kg) and B (6.0 kg) are connected by a horizontal light string on a smooth horizontal surface. A horizontal force of 16 N pulls A, with B behind. If the positions of the blocks are swapped (the force now pulls B, with A behind), what does the tension in the string become?',
    '4.0 N', ['12 N', '8.0 N', '16 N'],
    r'$a=\dfrac{16}{8.0}=2.0$ %s（兩次相同）。對調後繩只拉 A：$T=2.0(2.0)=4.0$ N（<C>）。<W0> 是對調前的張力；<W1> 把拉力平分；<W2> 誤以為張力等於拉力。' % MS2,
    r'$a=\dfrac{16}{8.0}=2.0$ %s (same in both cases). After the swap the string pulls A only: $T=2.0(2.0)=4.0$ N (<C>). <W0> is the tension before the swap; <W1> splits the force equally; <W2> takes the tension as the applied force.' % MS2))

# c15
Q.append(stmc(T, 3,
    r'一部火車頭拉着四卡相同的車卡在水平路軌上加速，摩擦力可忽略。車卡由前至後編號為 1、2、3、4。以下哪些陳述是正確的？\\(1) 第 1 卡與第 2 卡之間連接器的張力，是第 3 卡與第 4 卡之間連接器的張力的 3 倍。\\(2) 每一卡車卡所受的合力都相同。\\(3) 火車頭施於第 1 卡的力，是第 3 卡與第 4 卡之間連接器的張力的 4 倍。',
    r'A locomotive pulls four identical carriages along a horizontal track with acceleration; friction is negligible. The carriages are numbered 1, 2, 3, 4 from front to back. Which of the following statements is/are correct?\\(1) The tension in the coupling between carriages 1 and 2 is 3 times that between carriages 3 and 4.\\(2) The resultant force on each carriage is the same.\\(3) The force exerted by the locomotive on carriage 1 is 4 times the tension in the coupling between carriages 3 and 4.',
    '123',
    r'設每卡質量 $m$。1–2 之間的連接器拉 3 卡：$3ma$；3–4 之間只拉 1 卡：$ma$，(1) 正確。每卡質量和加速度相同，合力都是 $ma$，(2) 正確。火車頭拉 4 卡：$4ma$，(3) 正確。',
    r'Let each carriage have mass $m$. The coupling between 1 and 2 pulls 3 carriages: $3ma$; between 3 and 4 it pulls one: $ma$, so (1) is correct. Each carriage has the same mass and acceleration, so the resultant is $ma$ for each: (2) correct. The locomotive pulls 4 carriages: $4ma$, so (3) is correct.'))

# c16
F, m1, m2 = 36.0, 1.0, 2.0
a = (F - (m1 + m2) * g) / (m1 + m2)
Tn = m2 * (g + a)
Q.append(mc(T, 2,
    r'一個 2.0 kg 的方塊以一條輕繩掛在一個 1.0 kg 的方塊下面。另一條繫在上面方塊的輕繩以 36 N 的力把兩個方塊一起豎直向上拉，如圖所示。下面那條繩的張力是多少？' + GZ,
    r'A 2.0 kg block hangs below a 1.0 kg block by a light string. Another light string attached to the upper block pulls both blocks vertically upward with a force of 36 N, as shown. What is the tension in the lower string? ' + GE,
    '%s N' % sf(Tn), ['%s N' % sf(m2 * g), '%s N' % sf(F / 3), '%s N' % sf(m2 * a)],
    r'整體：$36-3.0(9.81)=3.0a$，$a=%s$ %s；隔離下面方塊：$T=2.0(9.81+a)=%s$ N（<C>）。<W0> 是下面方塊的重量（忽略加速）；<W1> 把拉力三等分；<W2> 漏了重量。' % (sf(a), MS2, sf(Tn)),
    r'Whole system: $36-3.0(9.81)=3.0a$, $a=%s$ %s; lower block: $T=2.0(9.81+a)=%s$ N (<C>). <W0> is the weight of the lower block (ignoring acceleration); <W1> divides the pull by three; <W2> omits the weight.' % (sf(a), MS2, sf(Tn)),
    **figs(crane_fig, '1.0 kg', '2.0 kg', mode='hang', Tlab='36 N')))

# c17
Q.append(mc(T, 1,
    r'用「兩步法」處理連接體時，第一步把整個系統當作一個物體求加速度。在這一步中，以下哪一個力不用考慮？',
    r'When handling connected bodies by the two-step method, the first step treats the whole system as one body to find the acceleration. Which of the following forces need NOT be considered in this step?',
    ('物體之間連接繩的張力', 'the tension in the string joining the bodies'),
    [('作用於系統的外加拉力', 'the external pulling force on the system'),
     ('地面施於各物體的摩擦力', 'the friction on each body by the ground'),
     ('作用於系統的空氣阻力', 'the air resistance on the system')],
    r'連接繩的張力是系統內部物體之間的力，成對出現、互相抵消，不影響整體的加速度（<C>）。其餘都是外力，必須計算。',
    r'The tension in the joining string is an internal force between bodies of the system; the pair cancel and do not affect the acceleration of the whole (<C>). The others are external forces and must be included.'))

# ---------------- 連接體 S ----------------
Q.append(s(T, 1, 2, 3,
    r'一個 60 N 的水平力推着兩個互相接觸的木箱（10 kg 和 20 kg）在光滑水平地面上移動，推力直接作用在 10 kg 的木箱上。求木箱的加速度及兩個木箱之間的接觸力。',
    r'A horizontal force of 60 N pushes two crates (10 kg and 20 kg) in contact along a smooth horizontal floor; the force acts directly on the 10 kg crate. Find the acceleration of the crates and the contact force between them.',
    r'$a=\dfrac{60}{30}=2.0$ %s \quad 1A\\接觸力 $=20(2.0)=40$ N \quad 1A' % MS2,
    r'$a=\dfrac{60}{30}=2.0$ %s \quad 1A\\Contact force $=20(2.0)=40$ N \quad 1A' % MS2))

Tn = 1200 * 0.80 + 300
Q.append(s(T, 1, 2, 3,
    r'一輛貨車以拖桿拖着一輛 1200 kg 的汽車，以 0.80 %s 的加速度在水平路上前進。汽車所受的阻力為 300 N。求拖桿的張力。' % MS2,
    r'A truck tows a 1200 kg car with a tow bar along a horizontal road with an acceleration of 0.80 %s. The resistive force on the car is 300 N. Find the tension in the tow bar.' % MS2,
    r'$T-300=1200(0.80)$ \quad 1M\\$T=%s$ N \quad 1A' % sf(Tn),
    r'$T-300=1200(0.80)$ \quad 1M\\$T=%s$ N \quad 1A' % sf(Tn)))

Q.append(s(T, 1, 2, 3,
    r'方塊 P（4.5 kg）和方塊 Q 以一條水平輕繩連接，放在光滑水平面上。一個 30 N 的水平力拉着 P，Q 在後面。繩的張力為 12 N。求 Q 的質量。',
    r'Block P (4.5 kg) and block Q are connected by a horizontal light string on a smooth horizontal surface. A horizontal force of 30 N pulls P, with Q behind. The tension in the string is 12 N. Find the mass of Q.',
    r'隔離 P：$30-12=4.5a$，$a=4.0$ %s \quad 1M\\$m_Q=\dfrac{12}{4.0}=3.0$ kg \quad 1A' % MS2,
    r'For P: $30-12=4.5a$, $a=4.0$ %s \quad 1M\\$m_Q=\dfrac{12}{4.0}=3.0$ kg \quad 1A' % MS2))

Q.append(s(T, 2, 3, 4,
    r'一輛貨車載着一個 80 kg 的木箱，在水平路上由 15 %s 剎車，5.0 s 內勻減速至靜止。木箱沒有在貨車上滑動。求貨車施於木箱的摩擦力的量值，並指出它的方向。' % MS,
    r'A lorry carrying an 80 kg crate brakes on a horizontal road, decelerating uniformly from 15 %s to rest in 5.0 s. The crate does not slide on the lorry. Find the magnitude of the friction on the crate by the lorry and state its direction.' % MS,
    r'$a=\dfrac{0-15}{5.0}=-3.0$ %s \quad 1M\\$f=80(3.0)=240$ N \quad 1A\\方向向後（與運動方向相反）\quad 1A' % MS2,
    r'$a=\dfrac{0-15}{5.0}=-3.0$ %s \quad 1M\\$f=80(3.0)=240$ N \quad 1A\\directed backward (opposite to the motion) \quad 1A' % MS2))

me, mw, F, R = 3000.0, 1500.0, 12000.0, 500.0
a = (F - 3 * R) / (me + 2 * mw)
Tn = mw * a + R
Q.append(s(T, 2, 3, 4,
    r'一部 3000 kg 的火車頭拉着兩卡各重 1500 kg 的車卡在水平路軌上加速。火車頭的推動力為 12000 N，火車頭和每卡車卡所受的阻力各為 500 N。求兩卡車卡之間連接器的張力。',
    r'A 3000 kg locomotive pulls two carriages of 1500 kg each along a horizontal track. The driving force of the locomotive is 12000 N, and the resistive force on the locomotive and on each carriage is 500 N. Find the tension in the coupling between the two carriages.',
    r'整體：$a=\dfrac{12000-3(500)}{6000}=%s$ %s \quad 1M\\隔離最後一卡：$T-500=1500a$ \quad 1M\\$T=%s$ N \quad 1A' % (sf(a), MS2, sf(Tn)),
    r'Whole system: $a=\dfrac{12000-3(500)}{6000}=%s$ %s \quad 1M\\Last carriage: $T-500=1500a$ \quad 1M\\$T=%s$ N \quad 1A' % (sf(a), MS2, sf(Tn))))

Tn = 100 * (g + 0.5)
Q.append(s(T, 2, 2, 3,
    r'起重機以鋼纜吊起一個 300 kg 的貨板，貨板下面以繩掛着一個 100 kg 的箱子。兩者一起以 0.50 %s 的加速度豎直向上加速。求掛着箱子的那條繩的張力。' % MS2 + GZ,
    r'A crane lifts a 300 kg pallet with a cable. A 100 kg box hangs from the pallet by a rope. They accelerate vertically upward together at 0.50 %s. Find the tension in the rope holding the box. ' % MS2 + GE,
    r'$T-100(9.81)=100(0.50)$ \quad 1M\\$T=%s$ N \quad 1A' % sf(Tn),
    r'$T-100(9.81)=100(0.50)$ \quad 1M\\$T=%s$ N \quad 1A' % sf(Tn)))

F, mA, mB, fA, fB = 40.0, 3.0, 5.0, 4.0, 6.0
a = (F - fA - fB) / (mA + mB)
Nc = mB * a + fB
Q.append(s(T, 3, 3, 4,
    r'一個 40 N 的水平力推着方塊 A（3.0 kg），A 再推着方塊 B（5.0 kg）在粗糙水平地面上移動。A 和 B 所受的摩擦力分別為 4.0 N 和 6.0 N。求 A 施於 B 的力。',
    r'A horizontal force of 40 N pushes block A (3.0 kg), which in turn pushes block B (5.0 kg) along a rough horizontal floor. The friction on A and B is 4.0 N and 6.0 N respectively. Find the force exerted by A on B.',
    r'整體：$a=\dfrac{40-4.0-6.0}{8.0}=%s$ %s \quad 1M\\隔離 B：$N-6.0=5.0a$ \quad 1M\\$N=%s$ N \quad 1A' % (sf(a), MS2, sf(Nc)),
    r'Whole system: $a=\dfrac{40-4.0-6.0}{8.0}=%s$ %s \quad 1M\\For B: $N-6.0=5.0a$ \quad 1M\\$N=%s$ N \quad 1A' % (sf(a), MS2, sf(Nc))))

# ---------------- 連接體 SQ ----------------
# csq1
mX, mY, F = 1.2, 0.8, 3.0
a = F / (mX + mY)
Tn = mX * a
a2 = F / (mX + mY + 0.4)
T2 = mX * a2
Q.append(sq(T, 2,
    r'小車 X（1.2 kg）和小車 Y（0.80 kg）以一條輕繩連接，放在已補償摩擦的跑道上。一名學生用測力計以 3.0 N 的水平力拉着 Y，X 在後面，如圖所示。',
    r'Trolley X (1.2 kg) and trolley Y (0.80 kg) are connected by a light string on a friction-compensated runway. A student pulls Y with a horizontal force of 3.0 N using a spring balance, with X behind, as shown.',
    [P(2, 3, r'求兩輛小車的加速度。', r'Find the acceleration of the trolleys.',
       r'$a=\dfrac{3.0}{1.2+0.80}$ \quad 1M\\$=%s$ %s \quad 1A' % (sf(a), MS2),
       r'$a=\dfrac{3.0}{1.2+0.80}$ \quad 1M\\$=%s$ %s \quad 1A' % (sf(a), MS2), '1M+1A'),
     P(2, 3, r'求繩的張力。', r'Find the tension in the string.',
       r'繩只拉 X：$T=1.2(%s)$ \quad 1M\\$=%s$ N \quad 1A' % (sf(a), sf(Tn)),
       r'The string pulls X only: $T=1.2(%s)$ \quad 1M\\$=%s$ N \quad 1A' % (sf(a), sf(Tn)), '1M+1A'),
     P(2, 3, r'把一個 0.40 kg 的砝碼放在 Y 上，拉力仍為 3.0 N。繩的張力會變成多少？', r'A 0.40 kg mass is placed on Y and the pull is still 3.0 N. What does the tension become?',
       r'$a=\dfrac{3.0}{2.4}=%s$ %s \quad 1M\\$T=1.2(%s)=%s$ N（減小）\quad 1A' % (sf(a2), MS2, sf(a2), sf(T2)),
       r'$a=\dfrac{3.0}{2.4}=%s$ %s \quad 1M\\$T=1.2(%s)=%s$ N (decreases) \quad 1A' % (sf(a2), MS2, sf(a2), sf(T2)), '1M+1A')],
    **figs(line_fig, [('X', 1.4), ('Y', 1.4)], joint='rope', wheels=True, pull='3.0 N', surf='smooth')))

# csq2
m, fmax = 50.0, 150.0
a = 20 / 4.0
need = m * a
ab = fmax / m
Q.append(sq(T, 3,
    r'一輛貨車載着一個 50 kg 的箱子在水平路上行駛。貨車剎車時的速率–時間圖如圖所示。箱子與貨車車斗之間的摩擦力最大為 150 N。',
    r'A lorry carrying a 50 kg box travels along a horizontal road. The speed–time graph of the lorry during braking is shown. The friction between the box and the floor of the lorry can be at most 150 N.',
    [P(1, 2, r'求貨車的減速度。', r'Find the deceleration of the lorry.',
       r'$a=\dfrac{20}{4.0}=%s$ %s \quad 1A' % (sf(a, 2), MS2), r'$a=\dfrac{20}{4.0}=%s$ %s \quad 1A' % (sf(a, 2), MS2), '1A'),
     P(2, 3, r'若箱子要與貨車一起減速，需要多大的摩擦力？', r'What friction would be needed for the box to decelerate together with the lorry?',
       r'$f=ma=50(%s)$ \quad 1M\\$=%s$ N \quad 1A' % (sf(a, 2), sf(need)),
       r'$f=ma=50(%s)$ \quad 1M\\$=%s$ N \quad 1A' % (sf(a, 2), sf(need)), '1M+1A'),
     P(2, 3, r'解釋為何箱子會在車斗上向前滑動。', r'Explain why the box slides forward on the floor of the lorry.',
       r'所需摩擦力 %s N 大於最大摩擦力 150 N \quad 1\\箱子的減速度小於貨車的減速度，故相對貨車向前滑 \quad 1' % sf(need),
       r'The friction needed (%s N) exceeds the maximum friction of 150 N \quad 1\\so the deceleration of the box is less than that of the lorry and it slides forward relative to the lorry \quad 1' % sf(need), '1+1'),
     P(1, 2, r'假設箱子滑動時摩擦力仍為 150 N，求箱子滑動時（相對地面）的減速度。', r'Assuming the friction is still 150 N while the box slides, find the deceleration of the box (relative to the ground) while it slides.',
       r'$a=\dfrac{150}{50}=%s$ %s \quad 1A' % (sf(ab, 2), MS2), r'$a=\dfrac{150}{50}=%s$ %s \quad 1A' % (sf(ab, 2), MS2), '1A')],
    **figs(vt_fig, [(0, 20), (4, 0)], 5, 20, [1, 2, 3, 4, 5], [5, 10, 15, 20])))

# csq3
mA, mB, F, fA, fB = 20.0, 30.0, 200.0, 40.0, 60.0
a = (F - fA - fB) / (mA + mB)
N1 = mB * a + fB
N2 = mA * a + fA
Q.append(sq(T, 2,
    r'一名工人用 200 N 的水平力推着箱子 A（20 kg），A 再推着箱子 B（30 kg）在粗糙水平地面上移動，如圖所示。A 和 B 所受的摩擦力分別為 40 N 和 60 N。',
    r'A worker pushes box A (20 kg) with a horizontal force of 200 N, and A in turn pushes box B (30 kg) along a rough horizontal floor, as shown. The friction on A and B is 40 N and 60 N respectively.',
    [P(2, 3, r'求箱子的加速度。', r'Find the acceleration of the boxes.',
       r'$a=\dfrac{200-40-60}{20+30}$ \quad 1M\\$=%s$ %s \quad 1A' % (sf(a, 2), MS2),
       r'$a=\dfrac{200-40-60}{20+30}$ \quad 1M\\$=%s$ %s \quad 1A' % (sf(a, 2), MS2), '1M+1A'),
     P(2, 3, r'求 A 施於 B 的力。', r'Find the force exerted by A on B.',
       r'$N-60=30(%s)$ \quad 1M\\$N=%s$ N \quad 1A' % (sf(a, 2), sf(N1)),
       r'$N-60=30(%s)$ \quad 1M\\$N=%s$ N \quad 1A' % (sf(a, 2), sf(N1)), '1M+1A'),
     P(2, 3, r'工人改為在另一邊用同樣大小的力推 B，使 B 推着 A。兩個箱子之間的接觸力變成多少？', r'The worker now pushes B from the other side with a force of the same size, so that B pushes A. What does the contact force between the boxes become?',
       r'加速度不變；隔離 A：$N-40=20(%s)$ \quad 1M\\$N=%s$ N \quad 1A' % (sf(a, 2), sf(N2)),
       r'The acceleration is unchanged; for A: $N-40=20(%s)$ \quad 1M\\$N=%s$ N \quad 1A' % (sf(a, 2), sf(N2)), '1M+1A')],
    **figs(line_fig, [('A', 1.3), ('B', 1.7)], push='200 N', surf='rough')))

# csq4
mt, at, Tb, mc_, Rc = 800.0, 0.60, 900.0, 1400.0, 600.0
ft = Tb - mt * at
F = mc_ * at + Rc + Tb
d = 2.0
push = mt * d - ft
Q.append(sq(T, 3,
    r'一輛 1400 kg 的汽車以拖桿拖着一輛 800 kg 的拖卡在水平路上行駛，如圖所示。拖桿上的感應器量度拖桿的力。汽車以 0.60 %s 的加速度前進時，拖桿的張力為 900 N，汽車所受的阻力為 600 N。' % MS2,
    r'A 1400 kg car tows an 800 kg trailer with a tow bar along a horizontal road, as shown. A sensor on the tow bar measures the force in it. When the car accelerates at 0.60 %s, the tension in the tow bar is 900 N and the resistive force on the car is 600 N.' % MS2,
    [P(2, 3, r'求拖卡所受的阻力。', r'Find the resistive force on the trailer.',
       r'$900-f=800(0.60)$ \quad 1M\\$f=%s$ N \quad 1A' % sf(ft),
       r'$900-f=800(0.60)$ \quad 1M\\$f=%s$ N \quad 1A' % sf(ft), '1M+1A'),
     P(2, 3, r'求汽車引擎的推動力。', r'Find the driving force of the car’s engine.',
       r'$F-600-900=1400(0.60)$ \quad 1M\\$F=%s$ N \quad 1A' % sf(F),
       r'$F-600-900=1400(0.60)$ \quad 1M\\$F=%s$ N \quad 1A' % sf(F), '1M+1A'),
     P(3, 4, r'汽車剎車，以 2.0 %s 的減速度減速，拖卡沒有剎車系統，所受阻力仍如 (a) 所求。拖桿此時是被拉伸還是被壓縮？求拖桿的力的量值。' % MS2, r'The car brakes and decelerates at 2.0 %s. The trailer has no brakes and its resistive force is still that found in (a). Is the tow bar now in tension or compression? Find the magnitude of the force in the tow bar.' % MS2,
       r'拖卡需要的向後合力 $=800(2.0)=1600$ N \quad 1M\\阻力只有 %s N，拖桿須向後推拖卡，故被壓縮 \quad 1\\力 $=1600-%s=%s$ N \quad 1A' % (sf(ft), sf(ft), sf(push)),
       r'Backward net force needed on the trailer $=800(2.0)=1600$ N \quad 1M\\The resistance is only %s N, so the bar must push the trailer backward: compression \quad 1\\Force $=1600-%s=%s$ N \quad 1A' % (sf(ft), sf(ft), sf(push)), '1M+1+1A')],
    **figs(line_fig, [('800 kg', 1.7), ('1400 kg', 2.1)], joint='bar', wheels=True, surf='road')))

# csq5
mcar, F = 2.0e4, 3.0e4
a = F / (3 * mcar)
T1, T2 = 2 * mcar * a, mcar * a
Q.append(sq(T, 1,
    r'一列電動火車由三卡相同的車卡組成，每卡質量為 $2.0\times10^4$ kg。只有第一卡（最前面）有摩打，提供 $3.0\times10^4$ N 的推動力。摩擦力及空氣阻力可忽略。',
    r'An electric train consists of three identical cars, each of mass $2.0\times10^4$ kg. Only the first (front) car has a motor, which provides a driving force of $3.0\times10^4$ N. Friction and air resistance are negligible.',
    [P(1, 2, r'求火車的加速度。', r'Find the acceleration of the train.',
       r'$a=\dfrac{3.0\times10^4}{6.0\times10^4}=%s$ %s \quad 1A' % (sf(a, 2), MS2), r'$a=\dfrac{3.0\times10^4}{6.0\times10^4}=%s$ %s \quad 1A' % (sf(a, 2), MS2), '1A'),
     P(2, 3, r'求第一、二卡之間及第二、三卡之間連接器的張力。', r'Find the tension in the coupling between the first and second cars, and that between the second and third cars.',
       r'第一、二卡之間：$T_1=2(2.0\times10^4)(%s)=%s$ N \quad 1A\\第二、三卡之間：$T_2=%s$ N \quad 1A' % (sf(a, 2), sci(T1, 2), sci(T2, 2)),
       r'Between the first and second: $T_1=2(2.0\times10^4)(%s)=%s$ N \quad 1A\\Between the second and third: $T_2=%s$ N \quad 1A' % (sf(a, 2), sci(T1, 2), sci(T2, 2)), '1A+1A'),
     P(2, 3, r'解釋為何越近火車前面的連接器，張力越大。', r'Explain why the tension is greater in couplings nearer the front of the train.',
       r'每個連接器要使它後面所有車卡加速 \quad 1\\越前面的連接器後面的總質量越大，所需的力越大（$T=Ma$）\quad 1',
       r'Each coupling has to accelerate all the cars behind it \quad 1\\nearer the front, the total mass behind is larger, so a larger force is needed ($T=Ma$) \quad 1', '1+1')]))

# csq6
mP, mQ, a = 200.0, 300.0, 0.80
Tc = (mP + mQ) * (g + a)
N1 = mP * (g + a)
N2 = mP * (g - a)
Q.append(sq(T, 2,
    r'起重機以鋼纜吊起一個 300 kg 的貨箱 Q，Q 的底部放着一個 200 kg 的機器 P，如圖所示。' + GZ,
    r'A crane lifts a 300 kg container Q with a cable. A 200 kg machine P rests on the floor of Q, as shown. ' + GE,
    [P(2, 3, r'Q 以 0.80 %s 的加速度豎直向上加速。求鋼纜的張力。' % MS2, r'Q accelerates vertically upward at 0.80 %s. Find the tension in the cable.' % MS2,
       r'$T-500(9.81)=500(0.80)$ \quad 1M\\$T=%s$ N \quad 1A' % sf(Tc),
       r'$T-500(9.81)=500(0.80)$ \quad 1M\\$T=%s$ N \quad 1A' % sf(Tc), '1M+1A'),
     P(2, 3, r'求此時 Q 施於 P 的法向反作用力。', r'Find the normal reaction on P by Q at this moment.',
       r'$R-200(9.81)=200(0.80)$ \quad 1M\\$R=%s$ N \quad 1A' % sf(N1),
       r'$R-200(9.81)=200(0.80)$ \quad 1M\\$R=%s$ N \quad 1A' % sf(N1), '1M+1A'),
     P(2, 3, r'貨箱接近目的地時仍向上移動，但以 0.80 %s 的減速度減速。法向反作用力變成多少？' % MS2, r'Near its destination the container is still moving upward but decelerates at 0.80 %s. What does the normal reaction become?' % MS2,
       r'$200(9.81)-R=200(0.80)$ \quad 1M\\$R=%s$ N（減小）\quad 1A' % sf(N2),
       r'$200(9.81)-R=200(0.80)$ \quad 1M\\$R=%s$ N (smaller) \quad 1A' % sf(N2), '1M+1A')],
    **figs(crane_fig, 'P', 'Q', mode='stack')))

# csq7
mb, mt = 1.0, 3.0
f12 = mb * 12 / (mb + mt)
fmax = mb * 18 / (mb + mt)
Q.append(sq(T, 2,
    r'一個 1.0 kg 的木塊放在一輛 3.0 kg 的小車上，小車在光滑水平面上。一名學生用水平力 $F$ 拉動小車，如圖所示。',
    r'A 1.0 kg wooden block rests on a 3.0 kg trolley on a smooth horizontal surface. A student pulls the trolley with a horizontal force $F$, as shown.',
    [P(1, 2, r'甚麼力使木塊隨小車一起加速？', r'What force makes the block accelerate together with the trolley?',
       r'小車施於木塊的（靜）摩擦力，方向向前 \quad 1', r'The (static) friction on the block by the trolley, acting forward \quad 1', '1'),
     P(2, 3, r'當 $F=12$ N 時，木塊沒有滑動。求作用於木塊的摩擦力。', r'When $F=12$ N, the block does not slip. Find the friction on the block.',
       r'$a=\dfrac{12}{4.0}=3.0$ %s \quad 1M\\$f=1.0(3.0)=%s$ N \quad 1A' % (MS2, sf(f12, 2)),
       r'$a=\dfrac{12}{4.0}=3.0$ %s \quad 1M\\$f=1.0(3.0)=%s$ N \quad 1A' % (MS2, sf(f12, 2)), '1M+1A'),
     P(2, 3, r'學生慢慢增大 $F$，發現 $F$ 超過 18 N 時木塊開始在小車上滑動。求木塊與小車之間的最大摩擦力。', r'The student slowly increases $F$ and finds that the block starts to slip when $F$ exceeds 18 N. Find the maximum friction between the block and the trolley.',
       r'剛要滑動時仍一起加速：$a=\dfrac{18}{4.0}=4.5$ %s \quad 1M\\$f_{\max}=1.0(4.5)=%s$ N \quad 1A' % (MS2, sf(fmax, 2)),
       r'Just before slipping they still move together: $a=\dfrac{18}{4.0}=4.5$ %s \quad 1M\\$f_{\max}=1.0(4.5)=%s$ N \quad 1A' % (MS2, sf(fmax, 2)), '1M+1A')],
    **figs(trolley_fig, '1.0 kg', '3.0 kg', F='$F$')))

# csq8
N1, N2, a = 6.0, 9.0, 3.0
F = N1 + N2
M = F / a
mR = N1 / a
mL = N2 / a
Q.append(sq(T, 3,
    r'兩個方塊 L 和 R 互相接觸，放在光滑水平面上，L 在左、R 在右。第一次用水平力 $F$ 從左邊推 L，兩個方塊之間的接觸力為 6.0 N；第二次用同一個力 $F$ 從右邊推 R，接觸力為 9.0 N。',
    r'Two blocks L and R are in contact on a smooth horizontal surface, L on the left and R on the right. First, a horizontal force $F$ pushes L from the left and the contact force between the blocks is 6.0 N. Then the same force $F$ pushes R from the right and the contact force is 9.0 N.',
    [P(2, 3, r'證明 $F=15$ N。', r'Show that $F=15$ N.',
       r'從左推：接觸力 $=m_Ra=6.0$；從右推：接觸力 $=m_La=9.0$ \quad 1\\$F=(m_L+m_R)a=6.0+9.0=15$ N \quad 1',
       r'Push from the left: contact force $=m_Ra=6.0$; from the right: $=m_La=9.0$ \quad 1\\$F=(m_L+m_R)a=6.0+9.0=15$ N \quad 1', '1+1'),
     P(1, 2, r'求 L 與 R 的質量之比。', r'Find the ratio of the mass of L to that of R.',
       r'$m_L:m_R=9.0:6.0=3:2$ \quad 1A', r'$m_L:m_R=9.0:6.0=3:2$ \quad 1A', '1A'),
     P(2, 3, r'已知方塊的加速度為 3.0 %s，求 L 和 R 的質量。' % MS2, r'Given that the acceleration of the blocks is 3.0 %s, find the masses of L and R.' % MS2,
       r'$m_L+m_R=\dfrac{15}{3.0}=%s$ kg \quad 1M\\$m_L=%s$ kg，$m_R=%s$ kg \quad 1A' % (sf(M, 2), sf(mL, 2), sf(mR, 2)),
       r'$m_L+m_R=\dfrac{15}{3.0}=%s$ kg \quad 1M\\$m_L=%s$ kg, $m_R=%s$ kg \quad 1A' % (sf(M, 2), sf(mL, 2), sf(mR, 2)), '1M+1A')]))

# csq9
F, th, mA, mB, fA, fB = 150.0, 30, 20.0, 15.0, 20.0, 20.0
Fx = F * cos(th)
a = (Fx - fA - fB) / (mA + mB)
Tn = mB * a + fB
Q.append(sq(T, 2,
    r'一名學生用一條與水平成 $30^\circ$ 的繩，以 150 N 的力拉着雪橇 A（20 kg）。A 以一條水平輕繩拉着後面的雪橇 B（15 kg），如圖所示。A 和 B 所受的摩擦力各為 20 N。',
    r'A student pulls sled A (20 kg) with a force of 150 N using a rope at $30^\circ$ to the horizontal. A pulls sled B (15 kg) behind it with a horizontal light rope, as shown. The friction on each of A and B is 20 N.',
    [P(1, 2, r'求拉力的水平分量。', r'Find the horizontal component of the pull.',
       r'$150\cos30^\circ=%s$ N \quad 1A' % sf(Fx), r'$150\cos30^\circ=%s$ N \quad 1A' % sf(Fx), '1A'),
     P(2, 3, r'求雪橇的加速度。', r'Find the acceleration of the sleds.',
       r'$%s-20-20=35a$ \quad 1M\\$a=%s$ %s \quad 1A' % (sf(Fx), sf(a), MS2),
       r'$%s-20-20=35a$ \quad 1M\\$a=%s$ %s \quad 1A' % (sf(Fx), sf(a), MS2), '1M+1A'),
     P(2, 3, r'求連接兩部雪橇的繩的張力。', r'Find the tension in the rope joining the two sleds.',
       r'對 B：$T-20=15a$ \quad 1M\\$T=%s$ N \quad 1A' % sf(Tn),
       r'For B: $T-20=15a$ \quad 1M\\$T=%s$ N \quad 1A' % sf(Tn), '1M+1A')],
    **figs(sled_fig, 'A', 'B', 30, '150 N')))

# csq10
Q.append(sq(T, 1,
    r'小車 P（0.50 kg）和小車 Q（1.5 kg）互相接觸，放在光滑水平面上。一個 4.0 N 的水平力推着 P，P 再推着 Q，如圖所示。',
    r'Trolley P (0.50 kg) and trolley Q (1.5 kg) are in contact on a smooth horizontal surface. A horizontal force of 4.0 N pushes P, which in turn pushes Q, as shown.',
    [P(1, 2, r'P 施力於 Q。根據牛頓第三定律，寫出與這個力對應的反作用力。', r'P exerts a force on Q. According to Newton’s third law, state the reaction to this force.',
       r'Q 施於 P 的力，量值相等、方向相反（向後）\quad 1', r'The force exerted by Q on P, equal in magnitude and opposite in direction (backward) \quad 1', '1'),
     P(3, 4, r'求小車的加速度及 P 施於 Q 的力。', r'Find the acceleration of the trolleys and the force exerted by P on Q.',
       r'$a=\dfrac{4.0}{2.0}=2.0$ %s \quad 1A\\$N=1.5(2.0)$ \quad 1M\\$=3.0$ N \quad 1A' % MS2,
       r'$a=\dfrac{4.0}{2.0}=2.0$ %s \quad 1A\\$N=1.5(2.0)$ \quad 1M\\$=3.0$ N \quad 1A' % MS2, '1A+1M+1A'),
     P(1, 2, r'若兩輛小車的質量改為各 1.0 kg（總質量不變），推力不變，P 施於 Q 的力變成多少？', r'If the trolleys are changed to 1.0 kg each (same total mass) with the same push, what does the force exerted by P on Q become?',
       r'$N=1.0(2.0)=2.0$ N \quad 1A', r'$N=1.0(2.0)=2.0$ N \quad 1A', '1A')],
    **figs(line_fig, [('P', 1.4), ('Q', 1.8)], push='4.0 N', wheels=True)))

# =====================================================================
# 滑輪 pulley：MC 16、SQ 10、S 6
# =====================================================================
T = 'pulley'

# p1
a = (3.6 - 1.4) * g / 5.0
Q.append(mc(T, 1,
    r'質量為 3.6 kg 和 1.4 kg 的兩個物體以一條輕繩跨過一個固定的光滑滑輪懸掛，由靜止釋放，如圖所示。物體的加速度是多少？' + GZ,
    r'Two objects of masses 3.6 kg and 1.4 kg hang from a light string passing over a fixed smooth pulley and are released from rest, as shown. What is the acceleration of the objects? ' + GE,
    '%s %s' % (sf(a), MS2), ['%s %s' % (sf(2.2 * g / 3.6), MS2), '%s %s' % (sf(3.6 * g / 5), MS2), '9.81 ' + MS2],
    r'$a=\dfrac{(3.6-1.4)(9.81)}{3.6+1.4}=%s$ %s（<C>）。<W0> 只除以 3.6 kg；<W1> 只用了重物的重量；<W2> 誤以為重物自由下落。' % (sf(a), MS2),
    r'$a=\dfrac{(3.6-1.4)(9.81)}{3.6+1.4}=%s$ %s (<C>). <W0> divides by 3.6 kg only; <W1> uses the weight of the heavier object only; <W2> treats it as free fall.' % (sf(a), MS2),
    **figs(atwood_fig, '', '', sl='3.6 kg', sr='1.4 kg', hl=-2.9, hr=-2.2)))

# p2
M, m = 1.6, 0.50
a = m * g / (M + m)
Q.append(mc(T, 1,
    r'一輛 1.6 kg 的小車放在光滑水平桌面上，以一條輕繩跨過桌邊的光滑滑輪連接一個 0.50 kg 的懸掛砝碼，如圖所示。系統由靜止釋放。小車的加速度是多少？' + GZ,
    r'A 1.6 kg trolley on a smooth horizontal table is connected by a light string over a smooth pulley at the edge of the table to a hanging 0.50 kg mass, as shown. The system is released from rest. What is the acceleration of the trolley? ' + GE,
    '%s %s' % (sf(a), MS2), ['%s %s' % (sf(m * g / M), MS2), '9.81 ' + MS2, '%s %s' % (sf(M * g / (M + m)), MS2)],
    r'$a=\dfrac{0.50(9.81)}{1.6+0.50}=%s$ %s（<C>）。<W0> 只除以小車的質量；<W1> 誤以為砝碼自由下落；<W2> 把兩個質量的角色對調。' % (sf(a), MS2),
    r'$a=\dfrac{0.50(9.81)}{1.6+0.50}=%s$ %s (<C>). <W0> divides by the trolley mass only; <W1> treats the mass as falling freely; <W2> swaps the roles of the two masses.' % (sf(a), MS2),
    **figs(table_fig, ['1.6 kg'], hang_r='0.50 kg', surf='smooth')))

# p3
M, m = 1.2, 0.40
a = m * g / (M + m)
Tn = M * a
Q.append(mc(T, 1,
    r'一輛 1.2 kg 的小車放在光滑水平桌面上，以一條輕繩跨過桌邊的光滑滑輪連接一個 0.40 kg 的懸掛砝碼。系統由靜止釋放後，繩的張力是多少？' + GZ,
    r'A 1.2 kg trolley on a smooth horizontal table is connected by a light string over a smooth pulley at the edge of the table to a hanging 0.40 kg mass. After the system is released from rest, what is the tension in the string? ' + GE,
    '%s N' % sf(Tn), ['%s N' % sf(m * g), '%s N' % sf(m * a), '%s N' % sf(m * g + m * a)],
    r'$a=\dfrac{0.40(9.81)}{1.2+0.40}=%s$ %s；繩拉動小車：$T=1.2a=%s$ N（<C>）。<W0> 是砝碼的重量（只在靜止時成立）；<W1> 是砝碼所受的合力；<W2> 把 $ma$ 加到重量上（方向錯）。' % (sf(a), MS2, sf(Tn)),
    r'$a=\dfrac{0.40(9.81)}{1.2+0.40}=%s$ %s; the string accelerates the trolley: $T=1.2a=%s$ N (<C>). <W0> is the weight of the mass (true only at rest); <W1> is the net force on the mass; <W2> adds $ma$ to the weight (wrong direction).' % (sf(a), MS2, sf(Tn))))

# p4
Q.append(stmc(T, 2,
    r'一輛小車放在光滑水平桌面上，以一條輕繩跨過桌邊的光滑滑輪連接一個懸掛砝碼。系統由靜止釋放。以下哪些陳述是正確的？\\(1) 繩的張力小於砝碼的重量。\\(2) 繩上各處的張力都相同。\\(3) 砝碼的加速度等於 $g$。',
    r'A trolley on a smooth horizontal table is connected by a light string over a smooth pulley at the edge of the table to a hanging mass. The system is released from rest. Which of the following statements is/are correct?\\(1) The tension in the string is less than the weight of the hanging mass.\\(2) The tension is the same throughout the string.\\(3) The acceleration of the hanging mass equals $g$.',
    '12',
    r'(1) 正確：砝碼向下加速，合力向下，$T<mg$。(2) 正確：輕繩及光滑滑輪下張力處處相同。(3) 錯誤：繩向上拉砝碼，$a=\dfrac{mg}{M+m}<g$。',
    r'(1) Correct: the mass accelerates downward, so the net force is downward and $T<mg$. (2) Correct: for a light string over a smooth pulley the tension is the same throughout. (3) Incorrect: the string pulls the mass up, so $a=\dfrac{mg}{M+m}<g$.'))

# p5
a0 = 2.45
mx = 2.0 * (g + a0) / (g - a0)
Q.append(mc(T, 3,
    r'一個 2.0 kg 的物體和一個質量為 $m$ 的物體以一條輕繩跨過一個固定的光滑滑輪懸掛。系統由靜止釋放後，2.0 kg 的物體以 2.45 %s 的加速度向上移動。求 $m$。' % MS2 + GZ,
    r'A 2.0 kg object and an object of mass $m$ hang from a light string over a fixed smooth pulley. After release from rest, the 2.0 kg object moves upward with an acceleration of 2.45 %s. Find $m$. ' % MS2 + GE,
    '%s kg' % sf(mx), ['%s kg' % sf(2.0 * (g - a0) / (g + a0)), '%s kg' % sf(2.0 * g / (g - a0)), '%s kg' % sf(2.0 + 2.0 * a0 / g)],
    r'2.0 kg 物體：$T=2.0(9.81+2.45)=%s$ N；物體 $m$：$mg-T=ma$，$m=\dfrac{T}{g-a}=%s$ kg（<C>）。<W0> 把兩個物體的運動方向弄錯；<W1> 漏了 2.0 kg 物體的加速；<W2> 錯把加速度當作與質量差成正比而忽略總質量。' % (sf(2.0 * (g + a0)), sf(mx)),
    r'For the 2.0 kg object: $T=2.0(9.81+2.45)=%s$ N; for $m$: $mg-T=ma$, $m=\dfrac{T}{g-a}=%s$ kg (<C>). <W0> takes the directions of motion the wrong way round; <W1> ignores the acceleration of the 2.0 kg object; <W2> wrongly takes the acceleration as proportional to the mass difference only, ignoring the total mass.' % (sf(2.0 * (g + a0)), sf(mx))))

# p6
M, m, a = 3.0, 1.0, 1.5
f = m * g - (M + m) * a
Q.append(mc(T, 2,
    r'一個 3.0 kg 的方塊放在粗糙水平桌面上，以一條輕繩跨過桌邊的光滑滑輪連接一個 1.0 kg 的懸掛物體。系統由靜止釋放後，以 1.5 %s 的加速度移動。方塊所受的摩擦力是多少？' % MS2 + GZ,
    r'A 3.0 kg block on a rough horizontal table is connected by a light string over a smooth pulley at the edge of the table to a hanging 1.0 kg object. After release from rest, the system moves with an acceleration of 1.5 %s. What is the friction on the block? ' % MS2 + GE,
    '%s N' % sf(f), ['%s N' % sf(m * g - M * a), '%s N' % sf(m * g - m * a), '%s N' % sf((M + m) * a)],
    r'整體：$1.0(9.81)-f=(3.0+1.0)(1.5)$，$f=%s$ N（<C>）。<W0> 只用方塊的質量；<W1> 只用懸掛物體的質量（那是繩的張力）；<W2> 是整個系統所受的合力。' % sf(f),
    r'Whole system: $1.0(9.81)-f=(3.0+1.0)(1.5)$, $f=%s$ N (<C>). <W0> uses the mass of the block only; <W1> uses the hanging mass only (this is the tension); <W2> is the net force on the system.' % sf(f),
    **figs(table_fig, ['3.0 kg'], hang_r='1.0 kg', surf='rough')))

# p7
mL, mQ, mR = 1.0, 2.0, 3.0
a = (mR - mL) * g / (mL + mQ + mR)
TL = mL * (g + a)
TR = mR * (g - a)
Q.append(mc(T, 3,
    r'方塊 Q（2.0 kg）放在光滑水平桌面上，兩邊各以一條輕繩跨過桌邊的光滑滑輪，左邊連接 1.0 kg 的懸掛物體，右邊連接 3.0 kg 的懸掛物體，如圖所示。系統由靜止釋放後，左邊那條繩的張力是多少？' + GZ,
    r'Block Q (2.0 kg) is on a smooth horizontal table. Light strings from its two sides pass over smooth pulleys at the edges of the table: the left one is attached to a hanging 1.0 kg object and the right one to a hanging 3.0 kg object, as shown. After the system is released from rest, what is the tension in the left string? ' + GE,
    '%s N' % sf(TL), ['%s N' % sf(TR), '9.81 N', '%s N' % sf((TL + TR) / 2)],
    r'整體：$a=\dfrac{(3.0-1.0)(9.81)}{6.0}=%s$ %s；左邊物體向上加速：$T_L=1.0(9.81+a)=%s$ N（<C>）。<W0> 是右邊繩的張力；<W1> 忽略了加速；<W2> 取了兩邊張力的平均。' % (sf(a), MS2, sf(TL)),
    r'Whole system: $a=\dfrac{(3.0-1.0)(9.81)}{6.0}=%s$ %s; the left object accelerates upward: $T_L=1.0(9.81+a)=%s$ N (<C>). <W0> is the tension in the right string; <W1> ignores the acceleration; <W2> averages the two tensions.' % (sf(a), MS2, sf(TL)),
    **figs(table_fig, ['Q'], hang_r='3.0 kg', hang_l='1.0 kg', surf='smooth', bw=1.2)))

# p8
m1, m2, h = 0.75, 0.45, 1.5
a = (m1 - m2) * g / (m1 + m2)
t = math.sqrt(2 * h / a)
Q.append(mc(T, 2,
    r'質量為 0.75 kg 和 0.45 kg 的兩個砝碼以一條輕繩跨過一個固定的光滑滑輪懸掛，由靜止釋放。0.75 kg 的砝碼下降 1.5 m 需時多少？' + GZ,
    r'Two masses of 0.75 kg and 0.45 kg hang from a light string over a fixed smooth pulley and are released from rest. How long does it take for the 0.75 kg mass to descend 1.5 m? ' + GE,
    '%s s' % sf(t), ['%s s' % sf(math.sqrt(2 * h / g)), '%s s' % sf(h / a), '%s s' % sf(math.sqrt(h / a))],
    r'$a=\dfrac{0.30(9.81)}{1.2}=%s$ %s；$1.5=\frac12at^2$，$t=%s$ s（<C>）。<W0> 誤以為砝碼自由下落；<W1> 錯用 $t=s/a$；<W2> 漏了 $\frac12$。' % (sf(a), MS2, sf(t)),
    r'$a=\dfrac{0.30(9.81)}{1.2}=%s$ %s; $1.5=\frac12at^2$, $t=%s$ s (<C>). <W0> treats it as free fall; <W1> uses $t=s/a$; <W2> omits the $\frac12$.' % (sf(a), MS2, sf(t))))

# p9
m1, m2 = 6.0, 4.0
a = (m1 - m2) * g / (m1 + m2)
Tn = m2 * (g + a)
Q.append(stmc(T, 3,
    r'一個輕的光滑滑輪以一條繩掛在天花板下。一條跨過滑輪的輕繩兩端分別掛着 6.0 kg 和 4.0 kg 的物體。系統由靜止釋放。以下哪些陳述是正確的？' + GZ + r'\\(1) 物體的加速度為 %s %s。\\(2) 掛着滑輪的繩的張力為 98.1 N。\\(3) 跨過滑輪的繩的張力為 %s N。' % (sf(a), MS2, sf(Tn)),
    r'A light smooth pulley hangs from the ceiling by a rope. A light string over the pulley carries objects of 6.0 kg and 4.0 kg at its ends. The system is released from rest. Which of the following statements is/are correct? ' + GE + r'\\(1) The acceleration of the objects is %s %s.\\(2) The tension in the rope holding the pulley is 98.1 N.\\(3) The tension in the string over the pulley is %s N.' % (sf(a), MS2, sf(Tn)),
    '13',
    r'(1) 正確：$a=\dfrac{2.0(9.81)}{10}=%s$ %s。(3) 正確：$T=4.0(9.81+a)=%s$ N。(2) 錯誤：滑輪是輕的，掛着滑輪的繩的張力 $=2T=%s$ N，小於總重量 98.1 N。因為較重物體向下加速、較輕物體向上加速，兩個物體所受合力的總和向下：$98.1-2T=6.0a-4.0a>0$。' % (sf(a), MS2, sf(Tn), sf(2 * Tn)),
    r'(1) Correct: $a=\dfrac{2.0(9.81)}{10}=%s$ %s. (3) Correct: $T=4.0(9.81+a)=%s$ N. (2) Incorrect: the pulley is light, so the rope holding it has tension $2T=%s$ N, less than the total weight 98.1 N. The heavier object accelerates downward and the lighter one upward, so the sum of the net forces on the two objects is downward: $98.1-2T=6.0a-4.0a>0$.' % (sf(a), MS2, sf(Tn), sf(2 * Tn))))

# p10
Q.append(mc(T, 1,
    r'兩個質量不同的物體以一條輕繩跨過一個固定的光滑滑輪懸掛，由靜止釋放。以下哪項正確比較較重物體上方的繩的張力 $T_1$ 和較輕物體上方的繩的張力 $T_2$？',
    r'Two objects of different masses hang from a light string over a fixed smooth pulley and are released from rest. Which of the following correctly compares the tension $T_1$ in the string above the heavier object with the tension $T_2$ above the lighter object?',
    ('$T_1=T_2$', '$T_1=T_2$'),
    [('$T_1>T_2$', '$T_1>T_2$'), ('$T_1<T_2$', '$T_1<T_2$'), ('視乎兩個物體的質量而定', 'It depends on the masses of the objects.')],
    r'輕繩跨過光滑滑輪，繩上各處張力相同，故 $T_1=T_2$（<C>）。兩個物體的加速度方向不同，是因為它們的重量不同，而不是張力不同。',
    r'For a light string over a smooth pulley the tension is the same throughout, so $T_1=T_2$ (<C>). The objects accelerate in opposite directions because their weights differ, not their tensions.'))

# p11
Mtot, m0, dm = 1.0, 0.20, 0.10
a1 = m0 * g / Mtot
a2 = (m0 + dm) * g / Mtot
Q.append(mc(T, 2,
    r'一輛小車放在已補償摩擦的跑道上，以輕繩跨過光滑滑輪連接一個砝碼架。小車（連車上砝碼）共 0.80 kg，砝碼架（連砝碼）共 0.20 kg。把小車上一個 0.10 kg 的砝碼移到砝碼架上，再由靜止釋放系統。小車的加速度變成多少？' + GZ,
    r'A trolley on a friction-compensated runway is connected by a light string over a smooth pulley to a mass hanger. The trolley (with masses on it) is 0.80 kg in total, and the hanger (with masses) is 0.20 kg. A 0.10 kg mass is moved from the trolley to the hanger, and the system is released from rest. What does the acceleration of the trolley become? ' + GE,
    '%s %s' % (sf(a2), MS2), ['%s %s' % (sf(a1), MS2), '%s %s' % (sf((m0 + dm) * g / 0.70), MS2), '%s %s' % (sf((m0 + dm) * g / 0.80), MS2)],
    r'總質量仍為 1.0 kg，懸掛的質量變成 0.30 kg：$a=\dfrac{0.30(9.81)}{1.0}=%s$ %s（<C>）。<W0> 是移動砝碼前的加速度；<W1> 只除以小車的新質量；<W2> 只除以小車原來的質量。' % (sf(a2), MS2),
    r'The total mass is still 1.0 kg and the hanging mass becomes 0.30 kg: $a=\dfrac{0.30(9.81)}{1.0}=%s$ %s (<C>). <W0> is the acceleration before the transfer; <W1> divides by the new trolley mass only; <W2> divides by the original trolley mass only.' % (sf(a2), MS2)))

# p12
M, m, h = 1.5, 0.30, 0.40
a = m * g / (M + m)
v = math.sqrt(2 * a * h)
Q.append(mc(T, 3,
    r'一輛 1.5 kg 的小車放在光滑水平桌面上，以一條輕繩跨過桌邊的光滑滑輪連接一個 0.30 kg 的懸掛物體。物體底部離地面 0.40 m，如圖所示。系統由靜止釋放。物體着地後 0.50 s，小車的速率是多少？（小車仍在桌面上。）' + GZ,
    r'A 1.5 kg trolley on a smooth horizontal table is connected by a light string over a smooth pulley at the edge of the table to a hanging 0.30 kg object. The bottom of the object is 0.40 m above the floor, as shown. The system is released from rest. What is the speed of the trolley 0.50 s after the object hits the floor? (The trolley is still on the table.) ' + GE,
    '%s %s' % (sf(v), MS), ['%s %s' % (sf(v + a * 0.5), MS), '%s %s' % (sf(math.sqrt(2 * g * h)), MS), '0'],
    r'$a=\dfrac{0.30(9.81)}{1.8}=%s$ %s；着地時 $v=\sqrt{2(%s)(0.40)}=%s$ %s。着地後繩鬆弛，小車在光滑桌面上不受水平力，以勻速前進，故速率仍為 %s %s（<C>）。<W0> 誤以為小車繼續加速；<W1> 把物體當作自由下落；<W2> 誤以為沒有拉力小車便會停下。' % (sf(a), MS2, sf(a), sf(v), MS, sf(v), MS),
    r'$a=\dfrac{0.30(9.81)}{1.8}=%s$ %s; on landing $v=\sqrt{2(%s)(0.40)}=%s$ %s. After landing the string goes slack and no horizontal force acts on the trolley on the smooth table, so it moves at constant velocity: still %s %s (<C>). <W0> assumes the trolley keeps accelerating; <W1> treats the object as falling freely; <W2> assumes the trolley stops without a pull.' % (sf(a), MS2, sf(a), sf(v), MS, sf(v), MS),
    **figs(table_fig, ['1.5 kg'], hang_r='0.30 kg', floor='0.40 m', bw=1.1)))

# p13
M, m = 2.5, 0.80
Q.append(mc(T, 1,
    r'一個 2.5 kg 的方塊放在粗糙水平桌面上，以一條輕繩跨過桌邊的光滑滑輪連接一個 0.80 kg 的懸掛物體。輕推方塊後，系統以勻速移動。方塊所受的摩擦力是多少？' + GZ,
    r'A 2.5 kg block on a rough horizontal table is connected by a light string over a smooth pulley at the edge of the table to a hanging 0.80 kg object. After a gentle push, the system moves at constant velocity. What is the friction on the block? ' + GE,
    '%s N' % sf(m * g), ['0', '%s N' % sf(M * g), '%s N' % sf((M + m) * g)],
    r'勻速：懸掛物體的合力為零，$T=mg$；方塊的合力為零，$f=T=0.80(9.81)=%s$ N（<C>）。<W0> 誤以為勻速時沒有摩擦力；<W1> 是方塊的重量；<W2> 是兩個物體的總重量。' % sf(m * g),
    r'Constant velocity: no net force on the hanging object, so $T=mg$; no net force on the block, so $f=T=0.80(9.81)=%s$ N (<C>). <W0> assumes no friction at constant velocity; <W1> is the weight of the block; <W2> is the total weight.' % sf(m * g)))

# p14
M, m = 1.6, 0.40
T0 = m * g
a = m * g / (M + m)
T1 = M * a
Q.append(mc(T, 2,
    r'一輛 1.6 kg 的小車放在光滑水平桌面上，以一條輕繩跨過桌邊的光滑滑輪連接一個 0.40 kg 的懸掛砝碼。起初小車被手按住不動，然後放手。以下哪項正確描述放手前後繩的張力？' + GZ,
    r'A 1.6 kg trolley on a smooth horizontal table is connected by a light string over a smooth pulley at the edge of the table to a hanging 0.40 kg mass. The trolley is first held at rest by hand and then released. Which of the following correctly describes the tension in the string before and after release? ' + GE,
    ('放手前 %s N，放手後 %s N' % (sf(T0), sf(T1)), 'before: %s N; after: %s N' % (sf(T0), sf(T1))),
    [('放手前 %s N，放手後 %s N' % (sf(T0), sf(T0)), 'before: %s N; after: %s N' % (sf(T0), sf(T0))),
     ('放手前 0，放手後 %s N' % sf(T1), 'before: 0; after: %s N' % sf(T1)),
     ('放手前 %s N，放手後 %s N' % (sf(T0), sf(m * a)), 'before: %s N; after: %s N' % (sf(T0), sf(m * a)))],
    r'放手前砝碼靜止：$T=mg=%s$ N。放手後 $a=\dfrac{0.40(9.81)}{2.0}=%s$ %s，$T=1.6a=%s$ N（<C>）。<W0> 誤以為張力不變；<W1> 誤以為小車被按住時繩沒有張力；<W2> 把砝碼所受的合力當作張力。' % (sf(T0), sf(a), MS2, sf(T1)),
    r'Before release the mass is at rest: $T=mg=%s$ N. After release $a=\dfrac{0.40(9.81)}{2.0}=%s$ %s and $T=1.6a=%s$ N (<C>). <W0> assumes the tension is unchanged; <W1> assumes no tension while the trolley is held; <W2> takes the net force on the mass as the tension.' % (sf(T0), sf(a), MS2, sf(T1))))

# p15
m, a = 0.30, 1.8
Mx = m * (g - a) / a
Q.append(mc(T, 2,
    r'一輛小車放在光滑水平桌面上，以一條輕繩跨過桌邊的光滑滑輪連接一個 0.30 kg 的懸掛砝碼。系統由靜止釋放後，量得小車的加速度為 1.8 %s。小車的質量是多少？' % MS2 + GZ,
    r'A trolley on a smooth horizontal table is connected by a light string over a smooth pulley at the edge of the table to a hanging 0.30 kg mass. After release from rest, the acceleration of the trolley is found to be 1.8 %s. What is the mass of the trolley? ' % MS2 + GE,
    '%s kg' % sf(Mx), ['%s kg' % sf(m * g / a), '%s kg' % sf(m * (g + a) / a), '%s kg' % sf(m * a / (g - a))],
    r'$a=\dfrac{mg}{M+m}$：$M+m=\dfrac{0.30(9.81)}{1.8}=%s$ kg，$M=%s$ kg（<C>）。<W0> 是總質量，忘了減去砝碼；<W1> 張力方向弄錯（$T=m(g+a)$）；<W2> 把式子倒轉。' % (sf(m * g / a), sf(Mx)),
    r'$a=\dfrac{mg}{M+m}$: $M+m=\dfrac{0.30(9.81)}{1.8}=%s$ kg, $M=%s$ kg (<C>). <W0> is the total mass (the hanging mass not subtracted); <W1> takes the tension the wrong way ($T=m(g+a)$); <W2> inverts the expression.' % (sf(m * g / a), sf(Mx))))

# p16
m1, m2 = 5.0, 3.0
Tn = 2 * m1 * m2 * g / (m1 + m2)
Q.append(mc(T, 2,
    r'質量為 5.0 kg 和 3.0 kg 的兩個物體以一條輕繩跨過一個固定的光滑滑輪懸掛，由靜止釋放。繩的張力是多少？' + GZ,
    r'Two objects of masses 5.0 kg and 3.0 kg hang from a light string over a fixed smooth pulley and are released from rest. What is the tension in the string? ' + GE,
    '%s N' % sf(Tn), ['%s N' % sf(m1 * g), '%s N' % sf(m2 * g), '%s N' % sf((m1 + m2) * g / 2)],
    r'$a=\dfrac{2.0(9.81)}{8.0}=%s$ %s；對 3.0 kg 物體：$T=3.0(9.81+a)=%s$ N（<C>），介乎兩個重量之間。<W0>、<W1> 分別是兩個物體的重量（忽略加速）；<W2> 是兩個重量的平均。' % (sf((m1 - m2) * g / 8), MS2, sf(Tn)),
    r'$a=\dfrac{2.0(9.81)}{8.0}=%s$ %s; for the 3.0 kg object: $T=3.0(9.81+a)=%s$ N (<C>), between the two weights. <W0> and <W1> are the weights of the objects (ignoring acceleration); <W2> is the average of the two weights.' % (sf((m1 - m2) * g / 8), MS2, sf(Tn))))

# ---------------- 滑輪 S ----------------
m1, m2 = 2.6, 1.4
a = (m1 - m2) * g / (m1 + m2)
Tn = m2 * (g + a)
Q.append(s(T, 1, 3, 4,
    r'質量為 2.6 kg 和 1.4 kg 的兩個物體以一條輕繩跨過一個固定的光滑滑輪懸掛，由靜止釋放。求物體的加速度及繩的張力。' + GZ,
    r'Two objects of masses 2.6 kg and 1.4 kg hang from a light string over a fixed smooth pulley and are released from rest. Find the acceleration of the objects and the tension in the string. ' + GE,
    r'$a=\dfrac{(2.6-1.4)(9.81)}{4.0}=%s$ %s \quad 1M+1A\\$T=1.4(9.81+%s)=%s$ N \quad 1A' % (sf(a), MS2, sf(a), sf(Tn)),
    r'$a=\dfrac{(2.6-1.4)(9.81)}{4.0}=%s$ %s \quad 1M+1A\\$T=1.4(9.81+%s)=%s$ N \quad 1A' % (sf(a), MS2, sf(a), sf(Tn))))

M, m = 3.5, 0.70
a = m * g / (M + m)
v = a * 0.80
Q.append(s(T, 2, 2, 3,
    r'一個 3.5 kg 的方塊放在光滑水平桌面上，以一條輕繩跨過桌邊的光滑滑輪連接一個 0.70 kg 的懸掛物體。系統由靜止釋放。求 0.80 s 後方塊的速率。' + GZ,
    r'A 3.5 kg block on a smooth horizontal table is connected by a light string over a smooth pulley at the edge of the table to a hanging 0.70 kg object. The system is released from rest. Find the speed of the block after 0.80 s. ' + GE,
    r'$a=\dfrac{0.70(9.81)}{4.2}=%s$ %s \quad 1M\\$v=%s(0.80)=%s$ %s \quad 1A' % (sf(a), MS2, sf(a), sf(v), MS),
    r'$a=\dfrac{0.70(9.81)}{4.2}=%s$ %s \quad 1M\\$v=%s(0.80)=%s$ %s \quad 1A' % (sf(a), MS2, sf(a), sf(v), MS)))

M, m = 1.5, 0.50
a = 2 * 0.80 / 1.0 ** 2
f = m * g - (M + m) * a
Q.append(s(T, 3, 3, 4,
    r'一個 1.5 kg 的方塊放在粗糙水平桌面上，以一條輕繩跨過桌邊的光滑滑輪連接一個 0.50 kg 的懸掛物體。系統由靜止釋放，方塊在 1.0 s 內移動了 0.80 m。求方塊所受的摩擦力。' + GZ,
    r'A 1.5 kg block on a rough horizontal table is connected by a light string over a smooth pulley at the edge of the table to a hanging 0.50 kg object. The system is released from rest and the block moves 0.80 m in 1.0 s. Find the friction on the block. ' + GE,
    r'$0.80=\frac12a(1.0)^2$，$a=%s$ %s \quad 1M\\$0.50(9.81)-f=(1.5+0.50)a$ \quad 1M\\$f=%s$ N \quad 1A' % (sf(a, 2), MS2, sf(f)),
    r'$0.80=\frac12a(1.0)^2$, $a=%s$ %s \quad 1M\\$0.50(9.81)-f=(1.5+0.50)a$ \quad 1M\\$f=%s$ N \quad 1A' % (sf(a, 2), MS2, sf(f))))

a = 24 / 2.0 - g
Q.append(s(T, 2, 2, 3,
    r'兩個物體以一條輕繩跨過一個固定的光滑滑輪懸掛，由靜止釋放。較輕的物體質量為 2.0 kg，繩的張力為 24 N。求較輕物體的加速度。' + GZ,
    r'Two objects hang from a light string over a fixed smooth pulley and are released from rest. The lighter object has a mass of 2.0 kg and the tension in the string is 24 N. Find the acceleration of the lighter object. ' + GE,
    r'$24-2.0(9.81)=2.0a$ \quad 1M\\$a=%s$ %s（向上）\quad 1A' % (sf(a), MS2),
    r'$24-2.0(9.81)=2.0a$ \quad 1M\\$a=%s$ %s (upward) \quad 1A' % (sf(a), MS2)))

a = 2 * 0.90 / 0.75 ** 2
dm = 3.0 * a / g
m1, m2 = (3.0 + dm) / 2, (3.0 - dm) / 2
Q.append(s(T, 3, 3, 4,
    r'兩個物體以一條輕繩跨過一個固定的光滑滑輪懸掛，總質量為 3.0 kg。系統由靜止釋放後，較重的物體在 0.75 s 內下降了 0.90 m。求兩個物體的質量。' + GZ,
    r'Two objects of total mass 3.0 kg hang from a light string over a fixed smooth pulley. After release from rest, the heavier object descends 0.90 m in 0.75 s. Find the masses of the two objects. ' + GE,
    r'$0.90=\frac12a(0.75)^2$，$a=%s$ %s \quad 1M\\$a=\dfrac{(m_1-m_2)g}{3.0}$，$m_1-m_2=%s$ kg \quad 1M\\$m_1=%s$ kg，$m_2=%s$ kg \quad 1A' % (sf(a, 2), MS2, sf(dm), sf(m1), sf(m2)),
    r'$0.90=\frac12a(0.75)^2$, $a=%s$ %s \quad 1M\\$a=\dfrac{(m_1-m_2)g}{3.0}$, $m_1-m_2=%s$ kg \quad 1M\\$m_1=%s$ kg, $m_2=%s$ kg \quad 1A' % (sf(a, 2), MS2, sf(dm), sf(m1), sf(m2))))

a = 0.10 * g / 1.0
Q.append(s(T, 1, 2, 3,
    r'一輛 0.90 kg 的小車放在已補償摩擦的跑道上，以一條輕繩跨過光滑滑輪連接一個 0.10 kg 的懸掛砝碼。求小車的加速度。' + GZ,
    r'A 0.90 kg trolley on a friction-compensated runway is connected by a light string over a smooth pulley to a hanging 0.10 kg mass. Find the acceleration of the trolley. ' + GE,
    r'$a=\dfrac{0.10(9.81)}{0.90+0.10}$ \quad 1M\\$=%s$ %s \quad 1A' % (sf(a), MS2),
    r'$a=\dfrac{0.10(9.81)}{0.90+0.10}$ \quad 1M\\$=%s$ %s \quad 1A' % (sf(a), MS2)))

# ---------------- 滑輪 SQ ----------------
# psq1
M, m = 0.80, 0.25
a = m * g / (M + m)
Tn = M * a
Q.append(sq(T, 1,
    r'一輛 0.80 kg 的小車放在光滑水平桌面上，以一條輕繩跨過桌邊的光滑滑輪連接一個 0.25 kg 的懸掛砝碼，如圖所示。系統由靜止釋放。' + GZ,
    r'A 0.80 kg trolley on a smooth horizontal table is connected by a light string over a smooth pulley at the edge of the table to a hanging 0.25 kg mass, as shown. The system is released from rest. ' + GE,
    [P(2, 3, r'求小車的加速度。', r'Find the acceleration of the trolley.',
       r'$a=\dfrac{0.25(9.81)}{0.80+0.25}$ \quad 1M\\$=%s$ %s \quad 1A' % (sf(a), MS2),
       r'$a=\dfrac{0.25(9.81)}{0.80+0.25}$ \quad 1M\\$=%s$ %s \quad 1A' % (sf(a), MS2), '1M+1A'),
     P(1, 2, r'求繩的張力。', r'Find the tension in the string.',
       r'$T=0.80a=%s$ N \quad 1A' % sf(Tn), r'$T=0.80a=%s$ N \quad 1A' % sf(Tn), '1A'),
     P(2, 3, r'一名學生說：「繩的張力等於砝碼的重量。」解釋為何這說法不正確。', r'A student says, ‘The tension in the string equals the weight of the hanging mass.’ Explain why this statement is incorrect.',
       r'砝碼向下加速，作用於砝碼的合力不為零，方向向下 \quad 1\\故 $T<mg$（$mg-T=ma$）\quad 1',
       r'The hanging mass accelerates downward, so the net force on it is not zero and acts downward \quad 1\\hence $T<mg$ ($mg-T=ma$) \quad 1', '1+1')],
    **figs(table_fig, ['0.80 kg'], hang_r='0.25 kg')))

# psq2
Mt = 1.5
ms_ = [0.10, 0.20, 0.30, 0.40]
as_ = [mm * g / Mt for mm in ms_]
slope = (float(sf(as_[-1])) - float(sf(as_[0]))) / (ms_[-1] - ms_[0])
Mf = g / slope
rz = [('懸掛質量 $m$ / kg', ['%.2f' % x for x in ms_]), ('加速度 $a$ / m s$^{-2}$', [sf(x) for x in as_])]
re_ = [('hanging mass $m$ / kg', rz[0][1]), ('acceleration $a$ / m s$^{-2}$', rz[1][1])]
Q.append(sq(T, 2,
    r'一名學生研究懸掛質量 $m$ 對小車加速度 $a$ 的影響。小車放在已補償摩擦的跑道上，以輕繩跨過光滑滑輪連接砝碼架。每次實驗，她把砝碼由小車移到砝碼架上，使小車、砝碼架及所有砝碼的總質量 $M$ 保持不變。結果如下表所示。' + GZ,
    r'A student investigates how the hanging mass $m$ affects the acceleration $a$ of a trolley. The trolley is on a friction-compensated runway and is connected by a light string over a smooth pulley to a mass hanger. In each trial she moves masses from the trolley to the hanger, so that the total mass $M$ of the trolley, hanger and all the masses is unchanged. The results are shown in the table. ' + GE,
    [P(2, 3, r'解釋為何要把砝碼由小車移到砝碼架上，而不是直接加砝碼到砝碼架上。', r'Explain why the masses are moved from the trolley to the hanger instead of simply adding masses to the hanger.',
       r'$a=\dfrac{mg}{M}$，要研究 $a$ 與 $m$ 的關係，須保持總質量 $M$ 不變 \quad 1\\直接加砝碼會同時改變 $M$（推動力和總質量都改變）\quad 1',
       r'$a=\dfrac{mg}{M}$; to study how $a$ depends on $m$, the total mass $M$ must be kept constant \quad 1\\adding masses would change $M$ as well (both the driving force and the total mass change) \quad 1', '1+1'),
     P(2, 3, r'用表中的數據求 $M$。', r'Use the data in the table to find $M$.',
       r'$a$ 與 $m$ 成正比，斜率 $=\dfrac{g}{M}=\dfrac{%s-%s}{0.40-0.10}=%s$ \quad 1M\\$M=\dfrac{9.81}{%s}=%s$ kg \quad 1A' % (sf(as_[-1]), sf(as_[0]), sf(slope), sf(slope), sf(Mf)),
       r'$a$ is proportional to $m$; slope $=\dfrac{g}{M}=\dfrac{%s-%s}{0.40-0.10}=%s$ \quad 1M\\$M=\dfrac{9.81}{%s}=%s$ kg \quad 1A' % (sf(as_[-1]), sf(as_[0]), sf(slope), sf(slope), sf(Mf)), '1M+1A'),
     P(2, 3, r'若跑道沒有補償摩擦（摩擦力不變），$a$ 對 $m$ 的線圖會有甚麼不同？', r'If the runway were not friction-compensated (with constant friction), how would the graph of $a$ against $m$ be different?',
       r'仍是直線，斜率不變 \quad 1\\但不通過原點，與 $m$ 軸相交於正值（$m$ 須大於某值小車才開始移動）\quad 1',
       r'Still a straight line with the same slope \quad 1\\but it does not pass through the origin; it cuts the $m$-axis at a positive value ($m$ must exceed a certain value before the trolley moves) \quad 1', '1+1')],
    fig_zh=table('zh', rz, cw=1.3, hw=3.2), fig_en=table('en', re_, cw=1.3, hw=4.2)))

# psq3
mP, mQ, mR, f = 1.0, 2.5, 2.0, 2.0
a = (mR * g - mP * g - f) / (mP + mQ + mR)
TR = mR * (g - a)
TP = mP * (g + a)
Q.append(sq(T, 3,
    r'方塊 Q（2.5 kg）放在粗糙水平桌面上，兩邊各以一條輕繩跨過桌邊的光滑滑輪，左邊連接懸掛着的物體 P（1.0 kg），右邊連接懸掛着的物體 R（2.0 kg），如圖所示。系統由靜止釋放後開始移動，Q 所受的摩擦力為 2.0 N。' + GZ,
    r'Block Q (2.5 kg) is on a rough horizontal table. Light strings from its two sides pass over smooth pulleys at the edges of the table: the left one is attached to a hanging object P (1.0 kg) and the right one to a hanging object R (2.0 kg), as shown. After release from rest the system starts to move; the friction on Q is 2.0 N. ' + GE,
    [P(1, 2, r'指出 Q 的移動方向。', r'State the direction of motion of Q.',
       r'向右（向 R 的一邊），因為 R 比 P 重 \quad 1', r'To the right (towards R), since R is heavier than P \quad 1', '1'),
     P(2, 3, r'求系統的加速度。', r'Find the acceleration of the system.',
       r'$2.0(9.81)-1.0(9.81)-2.0=5.5a$ \quad 1M\\$a=%s$ %s \quad 1A' % (sf(a), MS2),
       r'$2.0(9.81)-1.0(9.81)-2.0=5.5a$ \quad 1M\\$a=%s$ %s \quad 1A' % (sf(a), MS2), '1M+1A'),
     P(2, 3, r'求兩條繩的張力。', r'Find the tensions in the two strings.',
       r'右邊：$T_R=2.0(9.81-a)=%s$ N \quad 1A\\左邊：$T_P=1.0(9.81+a)=%s$ N \quad 1A' % (sf(TR), sf(TP)),
       r'Right: $T_R=2.0(9.81-a)=%s$ N \quad 1A\\Left: $T_P=1.0(9.81+a)=%s$ N \quad 1A' % (sf(TR), sf(TP)), '1A+1A'),
     P(2, 3, r'用 (c) 的答案驗證 Q 的運動符合牛頓第二定律。', r'Use your answers in (c) to verify that the motion of Q obeys Newton’s second law.',
       r'作用於 Q 的合力 $=T_R-T_P-f=%s-%s-2.0=%s$ N \quad 1\\$m_Qa=2.5(%s)=%s$ N，兩者相等 \quad 1' % (sf(TR, 4), sf(TP, 4), sf(TR - TP - f), sf(a, 4), sf(mQ * a)),
       r'Net force on Q $=T_R-T_P-f=%s-%s-2.0=%s$ N \quad 1\\$m_Qa=2.5(%s)=%s$ N, which agree \quad 1' % (sf(TR, 4), sf(TP, 4), sf(TR - TP - f), sf(a, 4), sf(mQ * a)), '1+1')],
    **figs(table_fig, ['Q'], hang_r='R', hang_l='P', surf='rough', bw=1.2)))

# psq4
mA, mB, h = 0.70, 1.10, 0.80
a = (mB - mA) * g / (mA + mB)
t = math.sqrt(2 * h / a)
v = a * t
hx = v ** 2 / (2 * g)
Q.append(sq(T, 2,
    r'物體 A（0.70 kg）和物體 B（1.10 kg）以一條輕繩跨過一個固定的光滑滑輪懸掛。起初 A 放在地面上，B 的底部離地面 0.80 m，繩剛好拉緊，如圖所示。系統由靜止釋放。' + GZ,
    r'Object A (0.70 kg) and object B (1.10 kg) hang from a light string over a fixed smooth pulley. Initially A rests on the floor and the bottom of B is 0.80 m above the floor, with the string just taut, as shown. The system is released from rest. ' + GE,
    [P(2, 3, r'求物體的加速度。', r'Find the acceleration of the objects.',
       r'$a=\dfrac{(1.10-0.70)(9.81)}{1.80}$ \quad 1M\\$=%s$ %s \quad 1A' % (sf(a), MS2),
       r'$a=\dfrac{(1.10-0.70)(9.81)}{1.80}$ \quad 1M\\$=%s$ %s \quad 1A' % (sf(a), MS2), '1M+1A'),
     P(2, 3, r'求 B 着地所需的時間及 B 着地前一刻的速率。', r'Find the time for B to reach the floor and the speed of B just before it lands.',
       r'$0.80=\frac12at^2$，$t=%s$ s \quad 1A\\$v=at=%s$ %s \quad 1A' % (sf(t), sf(v), MS),
       r'$0.80=\frac12at^2$, $t=%s$ s \quad 1A\\$v=at=%s$ %s \quad 1A' % (sf(t), sf(v), MS), '1A+1A'),
     P(3, 4, r'B 着地後繩變得鬆弛，A 繼續向上移動。求 A 離地面的最大高度。', r'After B lands the string becomes slack and A continues to move upward. Find the maximum height of A above the floor.',
       r'B 着地時 A 已上升 0.80 m \quad 1\\繩鬆弛後 A 只受重量，減速度 $=g$：$0=%s^2-2(9.81)s$，$s=%s$ m \quad 1M\\最大高度 $=0.80+%s=%s$ m \quad 1A' % (sf(v), sf(hx), sf(hx), sf(0.80 + hx)),
       r'When B lands, A has risen 0.80 m \quad 1\\With the string slack, only weight acts on A, deceleration $=g$: $0=%s^2-2(9.81)s$, $s=%s$ m \quad 1M\\Maximum height $=0.80+%s=%s$ m \quad 1A' % (sf(v), sf(hx), sf(hx), sf(0.80 + hx)), '1+1M+1A')],
    **figs(atwood_fig, 'A', 'B', sl='0.70 kg', sr='1.10 kg', hl=-3.6, hr=-1.6, floor=(-4.2, '0.80 m'))))

# psq5
mY, f, d, t1 = 1.2, 3.0, 1.0, 1.1
a = 2 * d / t1 ** 2
Tn = mY * (g - a)
mX = (Tn - f) / a
Q.append(sq(T, 2,
    r'方塊 X 放在粗糙水平桌面上，以一條輕繩跨過桌邊的光滑滑輪連接懸掛着的物體 Y（1.2 kg），如圖所示。X 所受的摩擦力為 3.0 N。系統由靜止釋放後，Y 在 1.1 s 內下降了 1.0 m。' + GZ,
    r'Block X on a rough horizontal table is connected by a light string over a smooth pulley at the edge of the table to a hanging object Y (1.2 kg), as shown. The friction on X is 3.0 N. After release from rest, Y descends 1.0 m in 1.1 s. ' + GE,
    [P(1, 2, r'求系統的加速度。', r'Find the acceleration of the system.',
       r'$1.0=\frac12a(1.1)^2$，$a=%s$ %s \quad 1A' % (sf(a), MS2), r'$1.0=\frac12a(1.1)^2$, $a=%s$ %s \quad 1A' % (sf(a), MS2), '1A'),
     P(2, 3, r'求繩的張力。', r'Find the tension in the string.',
       r'對 Y：$1.2(9.81)-T=1.2a$ \quad 1M\\$T=%s$ N \quad 1A' % sf(Tn),
       r'For Y: $1.2(9.81)-T=1.2a$ \quad 1M\\$T=%s$ N \quad 1A' % sf(Tn), '1M+1A'),
     P(2, 3, r'求 X 的質量。', r'Find the mass of X.',
       r'對 X：$T-3.0=m_Xa$ \quad 1M\\$m_X=\dfrac{%s-3.0}{%s}=%s$ kg \quad 1A' % (sf(Tn), sf(a), sf(mX)),
       r'For X: $T-3.0=m_Xa$ \quad 1M\\$m_X=\dfrac{%s-3.0}{%s}=%s$ kg \quad 1A' % (sf(Tn), sf(a), sf(mX)), '1M+1A')],
    **figs(table_fig, ['X'], hang_r='Y', surf='rough')))

# psq6
m, Tn = 40.0, 450.0
a = (Tn - m * g) / m
v = a * 2.5
Q.append(sq(T, 1,
    r'一部摩打把鋼纜繞過一個固定的光滑滑輪，把一個 40 kg 的重物由靜止豎直吊起，鋼纜的張力為 450 N。' + GZ,
    r'A motor winds a cable passing over a fixed smooth pulley to lift a 40 kg load vertically from rest. The tension in the cable is 450 N. ' + GE,
    [P(2, 3, r'求重物的加速度。', r'Find the acceleration of the load.',
       r'$450-40(9.81)=40a$ \quad 1M\\$a=%s$ %s \quad 1A' % (sf(a), MS2),
       r'$450-40(9.81)=40a$ \quad 1M\\$a=%s$ %s \quad 1A' % (sf(a), MS2), '1M+1A'),
     P(1, 2, r'求 2.5 s 後重物的速率。', r'Find the speed of the load after 2.5 s.',
       r'$v=%s(2.5)=%s$ %s \quad 1A' % (sf(a), sf(v), MS), r'$v=%s(2.5)=%s$ %s \quad 1A' % (sf(a), sf(v), MS), '1A'),
     P(2, 3, r'之後重物以勻速上升。這時鋼纜的張力是多少？解釋你的答案。', r'The load then rises at constant velocity. What is the tension in the cable now? Explain your answer.',
       r'勻速時合力為零 \quad 1\\$T=mg=%s$ N \quad 1A' % sf(m * g),
       r'At constant velocity the net force is zero \quad 1\\$T=mg=%s$ N \quad 1A' % sf(m * g), '1+1A')]))

# psq7
mk, d, t1 = 0.50, 0.60, 1.4
a = 2 * d / t1 ** 2
Tn = mk * (g + a)
mx = Tn / (g - a)
Q.append(sq(T, 2,
    r'一名學生用一個固定的光滑滑輪量度一個物體 X 的質量。她把 X 和一個 0.50 kg 的砝碼以一條輕繩跨過滑輪懸掛，由靜止釋放，發現 X 在 1.4 s 內下降了 0.60 m，如圖所示。' + GZ,
    r'A student uses a fixed smooth pulley to measure the mass of an object X. She hangs X and a 0.50 kg mass from a light string over the pulley and releases them from rest. X descends 0.60 m in 1.4 s, as shown. ' + GE,
    [P(2, 3, r'求 X 的加速度。', r'Find the acceleration of X.',
       r'$0.60=\frac12a(1.4)^2$ \quad 1M\\$a=%s$ %s \quad 1A' % (sf(a), MS2),
       r'$0.60=\frac12a(1.4)^2$ \quad 1M\\$a=%s$ %s \quad 1A' % (sf(a), MS2), '1M+1A'),
     P(2, 3, r'求繩的張力。', r'Find the tension in the string.',
       r'對 0.50 kg 砝碼：$T-0.50(9.81)=0.50a$ \quad 1M\\$T=%s$ N \quad 1A' % sf(Tn),
       r'For the 0.50 kg mass: $T-0.50(9.81)=0.50a$ \quad 1M\\$T=%s$ N \quad 1A' % sf(Tn), '1M+1A'),
     P(2, 3, r'求 X 的質量。', r'Find the mass of X.',
       r'對 X：$m_Xg-T=m_Xa$ \quad 1M\\$m_X=\dfrac{%s}{9.81-%s}=%s$ kg \quad 1A' % (sf(Tn), sf(a), sf(mx)),
       r'For X: $m_Xg-T=m_Xa$ \quad 1M\\$m_X=\dfrac{%s}{9.81-%s}=%s$ kg \quad 1A' % (sf(Tn), sf(a), sf(mx)), '1M+1A')],
    **figs(atwood_fig, 'X', '', sr='0.50 kg', hl=-2.9, hr=-2.0)))

# psq8
mA, mB, a1, a2 = 3.0, 2.0, 30, 60
FA, FB = mA * g * sin(a1), mB * g * sin(a2)
a = (FB - FA) / (mA + mB)
Tn = mA * (g * sin(a1) + a)
Q.append(sq(T, 3,
    r'方塊 A（3.0 kg）放在一個與水平成 $30^\circ$ 的光滑斜面上，方塊 B（2.0 kg）放在另一個與水平成 $60^\circ$ 的光滑斜面上。兩個方塊以一條輕繩跨過兩個斜面頂端的光滑滑輪相連，繩與兩個斜面平行，如圖所示。系統由靜止釋放。' + GZ,
    r'Block A (3.0 kg) is on a smooth incline at $30^\circ$ to the horizontal and block B (2.0 kg) is on another smooth incline at $60^\circ$ to the horizontal. The blocks are connected by a light string passing over a smooth pulley at the top of the two inclines, with the string parallel to both inclines, as shown. The system is released from rest. ' + GE,
    [P(2, 3, r'計算兩個方塊的重量沿各自斜面的分量，並由此判斷 B 沿斜面向上還是向下移動。', r'Calculate the component of the weight of each block along its incline, and hence determine whether B moves up or down its incline.',
       r'A：$3.0(9.81)\sin30^\circ=%s$ N；B：$2.0(9.81)\sin60^\circ=%s$ N \quad 1\\B 的分量較大，故 B 沿斜面向下移動 \quad 1' % (sf(FA), sf(FB)),
       r'A: $3.0(9.81)\sin30^\circ=%s$ N; B: $2.0(9.81)\sin60^\circ=%s$ N \quad 1\\The component for B is larger, so B moves down its incline \quad 1' % (sf(FA), sf(FB)), '1+1'),
     P(2, 3, r'求方塊的加速度。', r'Find the acceleration of the blocks.',
       r'$%s-%s=5.0a$ \quad 1M\\$a=%s$ %s \quad 1A' % (sf(FB), sf(FA), sf(a), MS2),
       r'$%s-%s=5.0a$ \quad 1M\\$a=%s$ %s \quad 1A' % (sf(FB), sf(FA), sf(a), MS2), '1M+1A'),
     P(2, 3, r'求繩的張力。', r'Find the tension in the string.',
       r'對 A：$T-%s=3.0a$ \quad 1M\\$T=%s$ N \quad 1A' % (sf(FA), sf(Tn)),
       r'For A: $T-%s=3.0a$ \quad 1M\\$T=%s$ N \quad 1A' % (sf(FA), sf(Tn)), '1M+1A')],
    **figs(dbl_incline_fig, 30, 60, 'A', 'B')))

# psq9
M, m, f = 2.0, 1.0, 4.0
a = (m * g - f) / (M + m)
Tn = m * (g - a)
d2 = (m * g + f) / (M + m)
Q.append(sq(T, 2,
    r'一個 2.0 kg 的方塊放在粗糙水平桌面上，以一條輕繩跨過桌邊的光滑滑輪連接一個 1.0 kg 的懸掛物體，如圖所示。方塊所受的摩擦力為 4.0 N。' + GZ,
    r'A 2.0 kg block on a rough horizontal table is connected by a light string over a smooth pulley at the edge of the table to a hanging 1.0 kg object, as shown. The friction on the block is 4.0 N. ' + GE,
    [P(2, 3, r'系統由靜止釋放。求系統的加速度。', r'The system is released from rest. Find the acceleration of the system.',
       r'$1.0(9.81)-4.0=3.0a$ \quad 1M\\$a=%s$ %s \quad 1A' % (sf(a), MS2),
       r'$1.0(9.81)-4.0=3.0a$ \quad 1M\\$a=%s$ %s \quad 1A' % (sf(a), MS2), '1M+1A'),
     P(2, 3, r'求繩的張力。', r'Find the tension in the string.',
       r'$1.0(9.81)-T=1.0a$ \quad 1M\\$T=%s$ N \quad 1A' % sf(Tn),
       r'$1.0(9.81)-T=1.0a$ \quad 1M\\$T=%s$ N \quad 1A' % sf(Tn), '1M+1A'),
     P(2, 3, r'另一次實驗中，方塊被推一下，以某初速向遠離滑輪的方向移動（繩保持拉緊）。求這時系統減速度的量值。', r'In another trial the block is given a push so that it moves away from the pulley with some initial speed (the string stays taut). Find the magnitude of the deceleration of the system.',
       r'摩擦力與懸掛物體的重量都使系統減速：$3.0a=1.0(9.81)+4.0$ \quad 1M\\$a=%s$ %s \quad 1A' % (sf(d2), MS2),
       r'Both the friction and the weight of the hanging object decelerate the system: $3.0a=1.0(9.81)+4.0$ \quad 1M\\$a=%s$ %s \quad 1A' % (sf(d2), MS2), '1M+1A')],
    **figs(table_fig, ['2.0 kg'], hang_r='1.0 kg', surf='rough')))

# psq10
m0, r_ = 2.0, 0.50
a = r_ * g / (2 * m0 + r_)
Tn = m0 * (g + a)
Q.append(sq(T, 1,
    r'兩個各重 2.0 kg 的物體 P 和 Q 以一條輕繩跨過一個固定的光滑滑輪懸掛，如圖所示。' + GZ,
    r'Two objects P and Q, each of mass 2.0 kg, hang from a light string over a fixed smooth pulley, as shown. ' + GE,
    [P(1, 2, r'系統靜止時，繩的張力是多少？', r'When the system is at rest, what is the tension in the string?',
       r'$T=2.0(9.81)=%s$ N \quad 1A' % sf(m0 * g), r'$T=2.0(9.81)=%s$ N \quad 1A' % sf(m0 * g), '1A'),
     P(2, 3, r'把一個 0.50 kg 的小砝碼掛在 Q 下面，然後由靜止釋放系統。求物體的加速度。', r'A 0.50 kg small mass is hung below Q and the system is released from rest. Find the acceleration of the objects.',
       r'$a=\dfrac{0.50(9.81)}{2.0+2.0+0.50}$ \quad 1M\\$=%s$ %s \quad 1A' % (sf(a), MS2),
       r'$a=\dfrac{0.50(9.81)}{2.0+2.0+0.50}$ \quad 1M\\$=%s$ %s \quad 1A' % (sf(a), MS2), '1M+1A'),
     P(2, 3, r'求這時跨過滑輪的繩的張力。', r'Find the tension in the string over the pulley now.',
       r'對 P：$T-2.0(9.81)=2.0a$ \quad 1M\\$T=%s$ N \quad 1A' % sf(Tn),
       r'For P: $T-2.0(9.81)=2.0a$ \quad 1M\\$T=%s$ N \quad 1A' % sf(Tn), '1M+1A')],
    **figs(atwood_fig, 'P', 'Q', sl='2.0 kg', sr='2.0 kg', hl=-2.4, hr=-2.4, stack_r=('', '0.50 kg'), bh=0.6)))


# ---------------- 修正 ----------------
def _fix(o):
    if isinstance(o, str):
        assert '$$' not in o, o
        return o
    if isinstance(o, list):
        return [_fix(x) for x in o]
    if isinstance(o, tuple):
        return tuple(_fix(x) for x in o)
    if isinstance(o, dict):
        return {k: _fix(v) for k, v in o.items()}
    return o


Q = [_fix(q) for q in Q]


# ---------------- 自我檢查 ----------------
def _selfcheck():
    for opts, cor, let in CHECK:
        assert opts['ABCD'.index(let)] == cor, (opts, cor, let)
        assert len(set(opts)) == 4, opts
    for q in Q:
        if q['kind'] == 'MC':
            for k in ('opts', 'opts_zh', 'opts_en'):
                if k in q:
                    assert len(set(q[k])) == 4, q[k]
            assert '<W' not in q['why_zh'] and '<W' not in q['why_en'] and '<C>' not in q['why_zh'] + q['why_en']
        if q['kind'] == 'SQ':
            tot = sum(p['marks'] for p in q['parts'])
            assert 2 <= tot <= 8 and 2 <= len(q['parts']) <= 4, (q['zh'][:20], tot)
        if q['kind'] == 'S':
            assert 2 <= q['marks'] <= 3
        txt = repr(q)
        for bad in ('上題', '參考上題', '<br>', '以上皆'):
            assert bad not in txt, bad
    cnt = {}
    for q in Q:
        cnt[(q['topic'], q['kind'])] = cnt.get((q['topic'], q['kind']), 0) + 1
    assert cnt == {('incline', 'MC'): 17, ('incline', 'SQ'): 10, ('incline', 'S'): 7,
                   ('conn', 'MC'): 17, ('conn', 'SQ'): 10, ('conn', 'S'): 7,
                   ('pulley', 'MC'): 16, ('pulley', 'SQ'): 10, ('pulley', 'S'): 6}, cnt
    n = len(Q)
    dd = [sum(1 for q in Q if q['diff'] == d) for d in (1, 2, 3)]
    assert n == 100 and 25 <= dd[0] <= 35 and 45 <= dd[1] <= 55 and 15 <= dd[2] <= 25, dd
    let = [q['answer'] for q in Q if q['kind'] == 'MC']
    assert all(10 <= let.count(L) <= 15 for L in 'ABCD'), let
    return dd, {L: let.count(L) for L in 'ABCD'}


_SC = _selfcheck()
if __name__ == '__main__':
    print(_SC, sum(1 for q in Q if 'fig' in q or 'fig_zh' in q or any('fig' in p for p in q.get('parts', []))))
