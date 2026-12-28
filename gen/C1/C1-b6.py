# C1 新題 批次 C1-b6：平面鏡的應用、平面鏡成像特點
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import math, re
from decimal import Decimal, ROUND_HALF_UP
from figlib import thermometer, bulb

TOPICS = {'app': {'zh': '平面鏡的應用', 'en': 'Applications of plane mirrors'},
          'image': {'zh': '平面鏡成像特點', 'en': 'Images in a plane mirror'}}


# ---------------- 數字格式 ----------------
def sf(x, n=3):
    """x 取 n 位有效數字（四捨五入，保留尾 0）。"""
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


def dp(x, d=1):
    """x 取 d 位小數（四捨五入）。"""
    v = Decimal(repr(float('%.12g' % x))).quantize(Decimal(1).scaleb(-d), rounding=ROUND_HALF_UP)
    return '%.*f' % (d, v)


# ---------------- 圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round]'
END = r'\end{tikzpicture}'


def T(body, opt=''):
    return (r'\begin{tikzpicture}[font=\small,line cap=round%s]' % opt) + body + END


def ray(x1, y1, x2, y2, opt='thick'):
    """光線，箭咀在線中間。"""
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    return (r'\draw[%s,-{Stealth[length=2.4mm]}] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, x1, y1, mx, my) +
            r'\draw[%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, mx, my, x2, y2))


def dash(x1, y1, x2, y2):
    return r'\draw[dashed] (%.3f,%.3f) -- (%.3f,%.3f);' % (x1, y1, x2, y2)


def mirror(x1, y1, x2, y2, side=1, step=0.2, h=0.16, lw='1.3pt'):
    """平面鏡：實線為反射面，斜線為背面。side=+1 斜線在 p1→p2 方向的左邊，-1 在右邊。"""
    L = math.hypot(x2 - x1, y2 - y1)
    ux, uy = (x2 - x1) / L, (y2 - y1) / L
    nx, ny = -uy * side, ux * side
    s = r'\draw[line width=%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (lw, x1, y1, x2, y2)
    n = int(L / step + 1e-9)
    off = (L - n * step) / 2
    for i in range(n + 1):
        px, py = x1 + ux * (off + i * step), y1 + uy * (off + i * step)
        s += r'\draw[line width=0.4pt] (%.3f,%.3f) -- (%.3f,%.3f);' % (px, py, px + nx * h - ux * h * 0.8, py + ny * h - uy * h * 0.8)
    return s


def glass(x1, y1, x2, y2, w=0.07):
    """薄玻璃片（兩條平行細線）。"""
    L = math.hypot(x2 - x1, y2 - y1)
    nx, ny = -(y2 - y1) / L * w, (x2 - x1) / L * w
    return (r'\fill[gray!15] (%.3f,%.3f) -- (%.3f,%.3f) -- (%.3f,%.3f) -- (%.3f,%.3f) -- cycle;' % (
        x1 + nx, y1 + ny, x2 + nx, y2 + ny, x2 - nx, y2 - ny, x1 - nx, y1 - ny) +
        r'\draw[line width=0.5pt] (%.3f,%.3f) -- (%.3f,%.3f) (%.3f,%.3f) -- (%.3f,%.3f);' % (
        x1 + nx, y1 + ny, x2 + nx, y2 + ny, x1 - nx, y1 - ny, x2 - nx, y2 - ny))


def eye(x, y, ang=0, k=1.0):
    """眼睛（杏仁形，瞳孔實心）。"""
    return (r'\begin{scope}[shift={(%.3f,%.3f)},rotate=%.1f,scale=%.2f]' % (x, y, ang, k) +
            r'\draw[line width=0.7pt,fill=white] (-0.3,0) .. controls (-0.12,0.2) and (0.12,0.2) .. (0.3,0) .. controls (0.12,-0.2) and (-0.12,-0.2) .. (-0.3,0);'
            r'\fill (0,0) circle (0.085);\end{scope}')


def dimh(x1, x2, y, lab, pos='below', tick=True):
    s = r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (%.3f,%.3f) -- (%.3f,%.3f) node[midway,%s,inner sep=2pt] {%s};' % (x1, y, x2, y, pos, lab)
    if tick:
        s += r'\draw[gray,line width=0.3pt] (%.3f,%.3f) -- ++(0,0.3) (%.3f,%.3f) -- ++(0,0.3);' % (x1, y - 0.15, x2, y - 0.15)
    return s


def dimv(x, y1, y2, lab, pos='right', tick=True):
    s = r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (%.3f,%.3f) -- (%.3f,%.3f) node[midway,%s,inner sep=2pt] {%s};' % (x, y1, x, y2, pos, lab)
    if tick:
        s += r'\draw[gray,line width=0.3pt] (%.3f,%.3f) -- ++(0.3,0) (%.3f,%.3f) -- ++(0.3,0);' % (x - 0.15, y1, x - 0.15, y2)
    return s


def tab(rows, spec):
    s = r'{\renewcommand{\arraystretch}{1.3}\begin{tabular}{' + spec + r'}\hline '
    for r in rows:
        s += ' & '.join(r) + r'\\\hline '
    return s + r'\end{tabular}}'


def grid(x0, y0, x1, y1, s=0.5):
    """正方形方格（每格 s cm）。"""
    return r'\draw[gray!45,line width=0.3pt,step=%.2f] (%.2f,%.2f) grid (%.2f,%.2f);' % (s, x0, y0, x1, y1)


def figs(fn, *a, **k):
    return {'fig_zh': fn('zh', *a, **k), 'fig_en': fn('en', *a, **k)}


W = {'zh': {}, 'en': {}}


def w(key, zh, en):
    W['zh'][key] = zh
    W['en'][key] = en


w('mirror', '平面鏡', 'plane mirror'); w('eye', '眼睛', 'eye'); w('obj', '物體', 'object')
w('up', '上鏡', 'upper mirror'); w('low', '下鏡', 'lower mirror'); w('tube', '鏡筒', 'tube')
w('chart', '視力表', 'eye chart'); w('wallA', '牆', 'wall'); w('patient', '病人', 'patient')
w('glass', '玻璃片', 'glass plate'); w('monitor', '顯示屏', 'monitor'); w('camera', '攝影機', 'camera')
w('presenter', '主持人', 'presenter'); w('water', '水面', 'water surface'); w('lamp', '路燈', 'lamp post')
w('ceiling', '天花板', 'ceiling'); w('sun', '陽光', 'sunlight'); w('floor', '地面', 'floor')
w('smooth', '平滑表面', 'smooth surface'); w('rough', '粗糙表面', 'rough surface')
w('actor', '演員', 'actor'); w('aud', '觀眾', 'audience'); w('stage', '舞台', 'stage')
w('front', '前鏡（半透明）', 'front mirror (partially transparent)'); w('back', '後鏡', 'back mirror')
w('led', 'LED', 'LED'); w('normal', '法線', 'normal'); w('handm', '手鏡', 'hand mirror')
w('wallm', '牆上的鏡', 'wall mirror'); w('head', '頭', 'head'); w('shelf', '貨架', 'shelf')
w('fence', '圍牆', 'wall'); w('ground', '地面', 'ground'); w('card', '卡紙', 'card')


def periscope(L, H=3.2, d0=2.6, e=1.3, obj=True, path=True, dims=None, lab=True, low_rot=0.0, emerge=None):
    """側視潛望鏡。上鏡中心 (0.5,H)，下鏡中心 (0.5,0)，兩鏡平行、與鏡筒成 45°。
    dims=(物距文字, 兩鏡距離文字, 眼距文字)。low_rot：下鏡順時針轉的角度（只改下鏡的畫法）。"""
    t = W[L]
    b = ''
    # 鏡筒
    b += r'\draw[line width=0.8pt] (1,0.5) -- (1,%.2f) -- (0,%.2f);' % (H + 0.5, H + 0.5)
    b += r'\draw[line width=0.8pt] (0,%.2f) -- (0,-0.5) -- (1,-0.5);' % (H - 0.5)
    # 鏡
    b += mirror(0, H + 0.5, 1, H - 0.5, side=1)
    if low_rot:
        a = math.radians(-45 - low_rot)
        cx, cy, r = 0.5, 0.0, 0.62
        b += mirror(cx - r * math.cos(a), cy - r * math.sin(a), cx + r * math.cos(a), cy + r * math.sin(a), side=-1)
        b += r'\draw[dashed,gray] (0,0.5) -- (1,-0.5);'
    else:
        b += mirror(0, 0.5, 1, -0.5, side=-1)
    if lab:
        b += r'\node[right,inner sep=3pt] at (1.0,%.2f) {%s};' % (H + 0.35, t['up'])
        b += r'\node[left,inner sep=3pt] at (0,-0.35) {%s};' % t['low']
    if obj:
        b += r'\draw[line width=1.2pt,-{Stealth[length=2.6mm]}] (%.2f,%.2f) -- (%.2f,%.2f);' % (-d0, H - 0.45, -d0, H + 0.45)
        b += r'\node[left,inner sep=3pt] at (%.2f,%.2f) {O};' % (-d0, H)
    if path == 'in':
        b += ray(-d0, H, 0.0, H)
    elif path:
        b += ray(-d0, H, 0.5, H) + ray(0.5, H, 0.5, 0)
        if emerge is None:
            b += ray(0.5, 0, 0.5 + e - 0.35, 0)
    b += eye(0.5 + e, 0, 180)
    if dims:
        a1, a2, a3 = dims
        if a1:
            b += dimh(-d0, 0.5, H + 0.95, a1, 'above')
        if a2:
            b += dimv(-0.6, 0, H, a2, 'left')
        if a3:
            b += dimh(0.5, 0.5 + e, -1.0, a3, 'below')
    return T(b)


def surfaces(L):
    """(a) 平滑表面的鏡面反射；(b) 粗糙表面的漫反射。"""
    t = W[L]
    b = ''
    th = math.radians(35)
    # (a)
    b += r'\draw[line width=1.2pt] (0,0) -- (4,0);'
    for i, x in enumerate([1.1, 2.0, 2.9]):
        L0 = 1.9
        b += ray(x - L0 * math.sin(th), L0 * math.cos(th), x, 0)
        b += ray(x, 0, x + L0 * math.sin(th), L0 * math.cos(th))
    b += r'\node[below] at (2,-0.15) {(a) %s};' % t['smooth']
    # (b)
    ox = 5.2
    tilts = [-10, 20, -14, 5, 12, -12, 8]
    pts = [(ox, 0.0)]
    seg = 0.66
    for tl in tilts:
        x, y = pts[-1]
        pts.append((x + seg * math.cos(math.radians(tl)), y + seg * math.sin(math.radians(tl))))
    b += r'\draw[line width=1.2pt] ' + ' -- '.join('(%.3f,%.3f)' % p for p in pts) + ';'
    d = (math.sin(th), -math.cos(th))
    for k in (1, 3, 5):
        (xa, ya), (xb, yb) = pts[k], pts[k + 1]
        hx, hy = (xa + xb) / 2, (ya + yb) / 2
        ux, uy = (xb - xa) / seg, (yb - ya) / seg
        nx, ny = -uy, ux
        dn = d[0] * nx + d[1] * ny
        rx, ry = d[0] - 2 * dn * nx, d[1] - 2 * dn * ny
        L0 = 1.9
        b += ray(hx - L0 * d[0], hy - L0 * d[1], hx, hy)
        b += ray(hx, hy, hx + 1.5 * rx, hy + 1.5 * ry)
    b += r'\node[below] at (%.2f,-0.35) {(b) %s};' % (ox + 2.0, t['rough'])
    return T(b)


def eyeroom(L, room='3.2 m', pat=None, patx=1.6, Lr=6.0):
    """視力測試室俯視圖：視力表在左牆，平面鏡在右牆。pat=病人至鏡的距離文字。"""
    t = W[L]
    b = r'\draw[line width=0.6pt] (0,-1.3) rectangle (%.2f,1.3);' % Lr
    b += r'\fill (0,-0.45) rectangle (0.12,0.45); \node[right,align=left,inner sep=3pt,font=\footnotesize] at (0.12,0.95) {%s};' % t['chart']
    b += mirror(Lr, -0.8, Lr, 0.8, side=-1)
    b += r'\node[left,inner sep=3pt,font=\footnotesize] at (%.2f,0.98) {%s};' % (Lr, t['mirror'])
    b += r'\draw[line width=0.6pt] (%.2f,0) circle (0.28);' % (Lr - patx - 0.0)
    b += eye(Lr - patx + 0.22, 0, 90, 0.6)
    b += r'\node[below,inner sep=3pt,font=\footnotesize] at (%.2f,-0.3) {%s};' % (Lr - patx, t['patient'])
    b += dimh(0, Lr, -1.75, room)
    if pat:
        b += dimh(Lr - patx + 0.22, Lr, 0.0 + 1.75, pat, 'above')
    return T(b)


def teleprompter(L):
    t = W[L]
    b = glass(-1.1, -1.1, 1.1, 1.1)
    b += r'\node[right,inner sep=3pt] at (1.15,1.15) {%s};' % t['glass']
    # 顯示屏（平放、屏幕向上）
    b += r'\draw[line width=0.8pt,fill=gray!30] (-0.8,-2.3) rectangle (0.8,-2.05);'
    b += r'\node[below,inner sep=3pt] at (0,-2.3) {%s};' % t['monitor']
    b += ray(0, -2.05, 0, 0) + ray(0, 0, 2.9, 0)
    b += eye(3.2, 0, 180) + r'\node[below,inner sep=5pt] at (3.2,-0.2) {%s};' % t['presenter']
    # 攝影機
    b += r'\draw[line width=0.8pt] (-3.3,-0.35) rectangle (-2.4,0.35); \draw[line width=0.8pt] (-2.4,-0.2) -- (-2.0,-0.32) -- (-2.0,0.32) -- (-2.4,0.2);'
    b += r'\node[above,inner sep=3pt] at (-2.75,0.35) {%s};' % t['camera']
    return T(b)


def pepper(L, a='2.0 m'):
    """俯視圖：玻璃片與觀眾視線成 45°，演員在側面。"""
    t = W[L]
    b = glass(-1.3, -1.3, 1.3, 1.3)
    b += r'\node[above left,inner sep=2pt] at (-0.9,1.0) {%s};' % t['glass']
    b += r'\fill (0,-2.6) circle (0.09); \node[left,inner sep=3pt] at (0,-2.6) {%s A};' % t['actor']
    b += ray(0, -2.6, 0, 0) + ray(0, 0, 3.3, 0)
    b += eye(3.6, 0, 180) + r'\node[below,inner sep=5pt] at (3.6,-0.2) {%s};' % t['aud']
    b += dimv(0.35, -2.6, 0, a, 'right')
    b += r'\draw[dashed] (0,0) -- (-3.0,0);'
    for lab, x in (('P', -1.3), ('Q', -2.6)):
        b += r'\fill (%.2f,0) circle (0.06); \node[above,inner sep=3pt] at (%.2f,0) {%s};' % (x, x, lab)
    return T(b)


def lake(L, H='6.0 m', h='1.6 m', D='15.2 m', Hs=2.4, hs=0.9, Ds=6.0, xr=None):
    t = W[L]
    b = r'\fill[gray!12] (-0.6,-0.6) rectangle (%.2f,0);' % (Ds + 0.9)
    b += r'\draw[line width=0.8pt] (-0.6,0) -- (%.2f,0);' % (Ds + 0.9)
    b += r'\node[below left,inner sep=3pt] at (%.2f,0) {%s};' % (Ds + 0.9, t['water'])
    b += r'\draw[line width=1.6pt] (%.2f,0) -- (%.2f,%.2f) -- ++(-0.35,0);' % (Ds, Ds, Hs)
    b += r'\fill (%.2f,%.2f) circle (0.08); \node[above,inner sep=3pt] at (%.2f,%.2f) {%s L};' % (Ds - 0.35, Hs, Ds - 0.2, Hs + 0.05, t['lamp'])
    b += eye(0, hs, 0, 0.9) + r'\node[above,inner sep=3pt] at (0,%.2f) {E};' % (hs + 0.12)
    if xr is not None:
        b += ray(Ds - 0.35, Hs, xr, 0) + ray(xr, 0, 0.25, hs * (1 - 0.25 / xr))
    b += dimv(Ds + 0.55, 0, Hs, H, 'right')
    b += dimv(-0.75, 0, hs, h, 'left')
    b += dimh(0, Ds, -1.0, D)
    return T(b)


def infinity(L, d='4.0 cm', a=None, frac=0.5, Ds=4.0):
    t = W[L]
    b = mirror(0, -1.3, 0, 1.3, side=1)
    b += r'\draw[line width=1.0pt,dash pattern=on 4pt off 2pt] (%.2f,-1.3) -- (%.2f,1.3);' % (Ds, Ds)
    b += r'\node[above,inner sep=3pt] at (0,1.3) {%s};' % t['back']
    b += r'\node[above,inner sep=3pt] at (%.2f,1.3) {%s};' % (Ds + 0.4, t['front'])
    x = frac * Ds
    b += r'\fill (%.2f,0) circle (0.09); \node[above,inner sep=3pt] at (%.2f,0.05) {%s};' % (x, x, t['led'])
    b += eye(Ds + 1.6, 0, 180)
    b += dimh(0, Ds, -1.75, d)
    if a:
        b += dimh(0, x, -0.75, a, 'below')
    return T(b)


def sunfloor(L, ang=35, lab=r'$35^\circ$'):
    t = W[L]
    th = math.radians(ang)
    b = mirror(-1.6, 0, 1.6, 0, side=-1)
    b += r'\node[below,inner sep=9pt] at (0,0) {%s};' % t['mirror']
    b += r'\draw[line width=0.6pt] (-3.2,3.0) -- (3.2,3.0); \node[above,inner sep=3pt] at (-2.4,3.0) {%s};' % t['ceiling']
    Lr = 2.6
    b += ray(-Lr * math.cos(th), Lr * math.sin(th), 0, 0)
    b += r'\node[above left,inner sep=2pt] at (%.2f,%.2f) {%s};' % (-Lr * math.cos(th), Lr * math.sin(th), t['sun'])
    b += r'\draw[line width=0.5pt] (-0.9,0) arc[start angle=180,end angle=%.1f,radius=0.9];' % (180 - ang)
    b += r'\node[left,inner sep=2pt] at (%.2f,%.2f) {%s};' % (-0.95 * math.cos(th / 2), 0.95 * math.sin(th / 2) + 0.08, lab)
    return T(b)


def facet(L, tilt=20):
    """粗糙表面放大：一個與水平成 tilt 的小平面，豎直入射光線。"""
    t = W[L]
    a = math.radians(tilt)
    b = r'\draw[line width=0.5pt] (-2.6,0) -- (-0.9,0) (0.9,0) -- (2.6,0);'
    b += r'\draw[line width=1.3pt] (%.3f,%.3f) -- (%.3f,%.3f);' % (-1.3 * math.cos(a), -1.3 * math.sin(a), 1.3 * math.cos(a), 1.3 * math.sin(a))
    b += r'\draw[dotted,line width=0.6pt] (-1.5,0) -- (1.5,0);'
    b += r'\draw[line width=0.4pt] (1.0,0) arc[start angle=0,end angle=%.1f,radius=1.0]; \node[right,inner sep=2pt] at (1.0,%.2f) {$%d^\circ$};' % (tilt, 0.18, tilt)
    b += ray(0, 2.4, 0, 0)
    return T(b)


def letters(word, order='NLUB'):
    """四個寫法，按 order 排成 P、Q、R、S：N 正常、L 左右倒轉、U 上下倒轉、B 兩者皆是。"""
    b = ''
    F = {'N': r'\textsf{\Large %s}' % word, 'L': r'\reflectbox{\textsf{\Large %s}}' % word,
         'U': r'\scalebox{1}[-1]{\textsf{\Large %s}}' % word, 'B': r'\rotatebox{180}{\textsf{\Large %s}}' % word}
    forms = [(lab, F[c]) for lab, c in zip('PQRS', order)]
    for i, (lab, f) in enumerate(forms):
        x = i * 2.6
        b += r'\draw[line width=0.5pt] (%.2f,-0.45) rectangle (%.2f,0.45); \node at (%.2f,0) {%s};' % (x - 1.1, x + 1.1, x, f)
        b += r'\node[below,inner sep=3pt] at (%.2f,-0.45) {%s};' % (x, lab)
    return T(b)


def barber(L, a='0.30 m', hd='0.20 m', D='1.0 m'):
    """俯視圖：顧客在牆上的鏡前，後腦後面有手鏡。"""
    t = W[L]
    b = mirror(0, -1.2, 0, 1.2, side=1) + r'\node[above,inner sep=3pt] at (0,1.2) {%s};' % t['wallm']
    b += r'\draw[line width=0.7pt] (3.4,0) circle (0.5);' + eye(2.98, 0, 90, 0.55)
    b += r'\node[above,inner sep=3pt] at (3.4,0.5) {%s};' % t['head']
    b += mirror(4.8, -0.6, 4.8, 0.6, side=-1) + r'\node[above,inner sep=3pt] at (4.8,0.6) {%s};' % t['handm']
    b += r'\fill (3.9,0) circle (0.05);'
    b += dimh(0, 2.9, -1.5, D)
    b += dimh(2.9, 3.9, -2.1, hd)
    b += dimh(3.9, 4.8, -1.5, a)
    return T(b)


def periwall(L, Hw='2.2 m', he='1.5 m'):
    """側視：圍牆後的潛望鏡（只畫外形，不畫光線）。"""
    t = W[L]
    b = r'\draw[line width=0.8pt] (-3.5,0) -- (3.5,0); \node[below,inner sep=3pt] at (2.8,0) {%s};' % t['ground']
    b += r'\fill[gray!25] (0,0) rectangle (0.5,2.75); \draw (0,0) rectangle (0.5,2.75);'
    b += r'\node[above,inner sep=3pt] at (0.25,2.75) {%s};' % t['fence']
    b += dimv(-0.35, 0, 2.75, Hw, 'left')
    b += eye(1.9, 1.85, 180, 0.9) + dimv(2.6, 0, 1.85, he, 'right')
    b += r'\draw[dashed] (2.2,1.85) -- (2.6,1.85);'
    return T(b)


# ---------------- 題目 helper ----------------
Q = []
_FREE = []


def _num(o):
    s = o[0] if isinstance(o, tuple) else o
    m = re.search(r'-?\d+(\.\d+)?', s.replace('$', ''))
    return float(m.group(0))


ST = {'1': ('只有 (1)', '(1) only'), '2': ('只有 (2)', '(2) only'), '3': ('只有 (3)', '(3) only'),
      '12': ('只有 (1) 和 (2)', '(1) and (2) only'), '13': ('只有 (1) 和 (3)', '(1) and (3) only'),
      '23': ('只有 (2) 和 (3)', '(2) and (3) only'), '123': ('(1)、(2) 和 (3)', '(1), (2) and (3)')}
_ORDER = ['1', '2', '3', '12', '13', '23', '123']


def mc(topic, diff, zh, en, correct, wrong, why_zh, why_en, mode='free', **kw):
    """mode='num'：選項按數值由小至大；mode='st'：判斷題（correct、wrong 為 '12' 等）；mode='free'：答案位置之後平均分配。"""
    d = {'kind': 'MC', 'diff': diff, 'topic': topic, 'zh': zh, 'en': en, 'why_zh': why_zh, 'why_en': why_en}
    d.update(kw)
    if mode == 'st':
        keys = sorted([correct] + list(wrong), key=_ORDER.index)
        opts = [ST[k] for k in keys]
        d['_opts'] = opts
        d['_ci'] = keys.index(correct)
    elif mode == 'fixed':
        opts = [correct] + list(wrong)
        opts = sorted(opts)
        d['_opts'] = opts
        d['_ci'] = opts.index(correct)
    elif mode == 'num':
        opts = sorted([correct] + list(wrong), key=_num)
        d['_opts'] = opts
        d['_ci'] = opts.index(correct)
    else:
        d['_correct'] = correct
        d['_wrong'] = list(wrong)
        _FREE.append(d)
    Q.append(d)
    return d


def _finalize():
    from collections import Counter
    cnt = Counter('ABCD'[q['_ci']] for q in Q if q['kind'] == 'MC' and '_ci' in q)
    for i, q in enumerate(_FREE):
        L = min('ABCD', key=lambda c: (cnt[c], ('ABCD'.index(c) - i) % 4))
        pos = 'ABCD'.index(L)
        o = list(q['_wrong'])
        o.insert(pos, q['_correct'])
        q['_opts'] = o
        q['_ci'] = pos
        cnt[L] += 1
    for q in Q:
        if q['kind'] != 'MC':
            continue
        o = q.pop('_opts')
        ci = q.pop('_ci')
        q.pop('_correct', None); q.pop('_wrong', None)
        q['answer'] = 'ABCD'[ci]
        if any(isinstance(x, tuple) for x in o):
            q['opts_zh'] = [x[0] if isinstance(x, tuple) else x for x in o]
            q['opts_en'] = [x[1] if isinstance(x, tuple) else x for x in o]
        else:
            q['opts'] = o
        q['_chk_i'] = ci


def sq(topic, diff, zh, en, parts, **kw):
    d = {'kind': 'SQ', 'diff': diff, 'topic': topic, 'zh': zh, 'en': en, 'parts': parts}
    d.update(kw)
    Q.append(d)
    return d


def P(marks, lines, zh, en, ms_zh, ms_en, mark, **kw):
    d = {'marks': marks, 'lines': lines, 'zh': zh, 'en': en, 'ms_zh': ms_zh, 'ms_en': ms_en, 'mark': mark}
    d.update(kw)
    return d


def S(topic, diff, marks, lines, zh, en, az, ae, **kw):
    d = {'kind': 'S', 'diff': diff, 'topic': topic, 'marks': marks, 'lines': lines, 'zh': zh, 'en': en, 'ans_zh': az, 'ans_en': ae}
    d.update(kw)
    Q.append(d)
    return d


def m(x, n=3):
    """$x$ m 的數字字串（n 位有效數字）。"""
    return sf(x, n)


DEG = r'^\circ'


# =====================================================================
#                          應用：MC（33 題）
# =====================================================================
A = 'app'

mc(A, 1, r'一個簡單的潛望鏡由兩塊平面鏡組成。每塊平面鏡與鏡筒應成多少度，才可令水平射入的光線最後水平射出？',
   r'A simple periscope is made of two plane mirrors. At what angle to the tube should each mirror be fixed so that light entering horizontally finally leaves horizontally?',
   r'$45^\circ$', [r'$30^\circ$', r'$60^\circ$', r'$90^\circ$'],
   r'鏡與鏡筒成 $45^\circ$ 時，水平光線的入射角是 $45^\circ$，反射光線與入射光線成 $90^\circ$，光線轉向豎直向下；在下鏡再轉 $90^\circ$ 變回水平。用 $30^\circ$ 或 $60^\circ$ 時光線轉 $60^\circ$ 或 $120^\circ$，不能豎直地沿鏡筒傳播；$90^\circ$ 時鏡面與鏡筒垂直，光線不能沿鏡筒向下。',
   r'With each mirror at $45^\circ$ to the tube, a horizontal ray has an angle of incidence of $45^\circ$, so it is turned through $90^\circ$ and travels vertically down the tube; the lower mirror turns it through another $90^\circ$ so it leaves horizontally. At $30^\circ$ or $60^\circ$ the ray is turned through $60^\circ$ or $120^\circ$ and does not travel along the tube; at $90^\circ$ the light cannot be sent down the tube.', mode='num')

mc(A, 1, r'一個簡單潛望鏡中的兩塊平面鏡應怎樣放置？',
   r'How should the two plane mirrors in a simple periscope be arranged?',
   ('互相平行，反射面相對', 'parallel to each other, with reflecting surfaces facing each other'),
   [('互相垂直', 'perpendicular to each other'), ('互相平行，反射面向同一方向', 'parallel to each other, with reflecting surfaces facing the same way'),
    (r'互成 $45^\circ$', r'at $45^\circ$ to each other')],
   r'上鏡把光線反射向下，下鏡要把向下的光線反射向觀察者，所以兩鏡互相平行，反射面相對（都與鏡筒成 $45^\circ$）。若兩鏡互相垂直，光線最後會射回物體一方；反射面向同一方向時，光線射到下鏡的背面。',
   r'The upper mirror sends the light down the tube and the lower mirror must send it towards the observer, so the mirrors are parallel with their reflecting surfaces facing each other (each at $45^\circ$ to the tube). With perpendicular mirrors the light would return towards the object; if the reflecting surfaces faced the same way the light would hit the back of the lower mirror.')

mc(A, 2, r'一名學生透過一個由兩塊平面鏡組成的潛望鏡觀看一個物體。以下哪些有關他所看見的像的描述是正確的？\par (1) 像是正立的。\par (2) 像是虛像。\par (3) 像是左右倒轉的。',
   r'A student looks at an object through a periscope made of two plane mirrors. Which of the following descriptions of the image he sees is/are correct?\par (1) The image is upright.\par (2) The image is virtual.\par (3) The image is laterally inverted.',
   '12', ['1', '13', '123'],
   r'光線先後被兩塊平面鏡反射，每塊鏡都形成正立、等大的虛像；左右倒轉發生了兩次，互相抵消，所以最後的像正立、虛像，但沒有左右倒轉。以為 (3) 正確，是忘記了第二次反射令左右再倒轉一次。',
   r'The light is reflected by two plane mirrors; each forms an upright, virtual image of the same size. Lateral inversion happens twice and cancels, so the final image is upright and virtual but not laterally inverted. Choosing (3) forgets that the second reflection inverts the image again.', mode='st')

per_d, per_h, per_e = 12.0, 0.80, 0.05
per_I = per_d + per_h + per_e
mc(A, 2, r'一名士兵用潛望鏡從戰壕內觀看一個物體。物體在上鏡前 %s m（水平距離），兩塊平面鏡的中心相距 %s m（豎直距離），士兵的眼睛在下鏡前 %s m。士兵所見的像與他的眼睛相距多遠？' % (sf(per_d), sf(per_h, 2), sf(per_e, 1)),
   r'A soldier in a trench looks at an object through a periscope. The object is %s m (horizontally) in front of the upper mirror, the centres of the two plane mirrors are %s m apart (vertically) and the soldier’s eye is %s m in front of the lower mirror. How far is the image he sees from his eye?' % (sf(per_d), sf(per_h, 2), sf(per_e, 1)),
   '%s m' % dp(per_I, 2), ['%s m' % dp(per_d + per_e, 2), '%s m' % dp(per_d + 2 * per_h + per_e, 2), '%s m' % dp(2 * per_I, 2)],
   r'光由物體經上鏡、下鏡到眼睛的總路程 $=%s+%s+%s=%s$ m，最後的像在眼睛前這個距離。%s m 漏了兩鏡之間的距離；%s m 把兩鏡距離算了兩次；%s m 誤把距離加倍（把潛望鏡當成一塊平面鏡處理像距）。' % (sf(per_d), sf(per_h, 2), sf(per_e, 1), dp(per_I, 2), dp(per_d + per_e, 2), dp(per_d + 2 * per_h + per_e, 2), dp(2 * per_I, 2)),
   r'The total path from the object via the upper and lower mirrors to the eye $=%s+%s+%s=%s$ m; the final image is this distance in front of the eye. %s m omits the distance between the mirrors; %s m counts it twice; %s m wrongly doubles the distance.' % (sf(per_d), sf(per_h, 2), sf(per_e, 1), dp(per_I, 2), dp(per_d + per_e, 2), dp(per_d + 2 * per_h + per_e, 2), dp(2 * per_I, 2)), mode='num')

mc(A, 2, r'一名學生把他的潛望鏡的鏡筒加長，兩塊平面鏡仍與鏡筒成 $45^\circ$。以下哪些描述是正確的？\par (1) 他所見的像仍然是正立的。\par (2) 像的大小不變。\par (3) 像與他的眼睛的距離增加。',
   r'A student lengthens the tube of his periscope; the two plane mirrors are still at $45^\circ$ to the tube. Which of the following is/are correct?\par (1) The image he sees is still upright.\par (2) The size of the image is unchanged.\par (3) The distance between the image and his eye increases.',
   '123', ['12', '13', '3'],
   r'兩鏡的角度不變，像仍然正立、等大（平面鏡的像與物體大小相同）。像與眼睛的距離 = 物體至上鏡 + 兩鏡之間 + 下鏡至眼睛，鏡筒加長使兩鏡之間的距離增加，所以像距增加。像「看來較小」只因為較遠，像的實際大小不變。',
   r'The mirror angles are unchanged, so the image is still upright and the same size as the object (plane-mirror images are the same size). The image distance from the eye = object to upper mirror + between the mirrors + lower mirror to eye; a longer tube increases the middle term. The image only looks smaller because it is farther away; its actual size is unchanged.', mode='st')

mc(A, 3, r'一張卡紙上印有「EXIT」字樣。卡紙先被一塊豎直的平面鏡反射，一名學生再透過一個由兩塊平面鏡組成的潛望鏡觀看卡紙在該平面鏡中的像。圖中 P、Q、R、S 為四種寫法。學生最後看見的字樣是哪一種？',
   r'A card is printed with the word “EXIT”. The card is reflected by a vertical plane mirror, and a student looks at this image through a periscope made of two plane mirrors. P, Q, R and S in the figure show four forms of the word. Which form does the student finally see?',
   'S', ['P', 'Q', 'R'],
   r'光線共被三塊平面鏡反射（牆上的鏡一次、潛望鏡兩次），每次反射左右倒轉一次。三次即奇數次，結果仍是左右倒轉，但不會上下倒轉，所以看見 S。選 P 是只計算潛望鏡的兩次反射；Q 和 R 錯誤地以為平面鏡把像上下倒轉。',
   r'The light is reflected by three plane mirrors (once by the wall mirror and twice in the periscope); each reflection gives one lateral inversion. Three is odd, so the result is laterally inverted but not upside down: S. P counts only the two reflections in the periscope; Q and R wrongly assume that a plane mirror turns the image upside down.',
   mode='fixed', fig=letters('EXIT', 'NUBL'))

mc(A, 1, r'從一間房間的不同位置都可以看見枱上的一本書，主要原因是',
   r'A book on a table can be seen from different positions in a room. This is mainly because',
   ('書的表面粗糙，把照在它上面的光向各個方向反射。', 'the surface of the book is rough and reflects the light falling on it in all directions.'),
   [('書本身會發光。', 'the book gives out light itself.'),
    ('書的表面平滑，把光沿同一方向反射。', 'the surface of the book is smooth and reflects light in one direction.'),
    ('光從眼睛射向書，再反射回眼睛。', 'light travels from the eyes to the book and is reflected back to the eyes.')],
   r'書不是發光體。紙的表面粗糙，平行的光照在上面後被反射到各個方向（漫反射），所以各個位置都有反射光進入眼睛。平滑表面的鏡面反射只把光沿一個方向反射；光是由物體進入眼睛，不是由眼睛射出。',
   r'A book is not luminous. The paper surface is rough, so light falling on it is reflected in all directions (diffuse reflection) and some reflected light enters the eyes from every position. Specular reflection by a smooth surface sends the light in one direction only; light travels into the eye, not out of it.')

mc(A, 2, r'以下哪些有關漫反射的陳述是正確的？\par (1) 漫反射中每一條光線都遵守反射定律。\par (2) 一束平行光照在粗糙表面上，反射光線射向不同方向。\par (3) 粗糙表面不能形成清晰的像。',
   r'Which of the following statements about diffuse reflection is/are correct?\par (1) Every ray in diffuse reflection obeys the laws of reflection.\par (2) When a parallel beam falls on a rough surface, the reflected rays travel in different directions.\par (3) A rough surface cannot form a clear image.',
   '123', ['1', '23', '13'],
   r'粗糙表面由許多朝向不同的細小平面組成。每條光線在它射中的小平面上都遵守反射定律，但各小平面的法線方向不同，所以平行的入射光線被反射到不同方向，反射光線不會看來由同一點發出，因此不能形成清晰的像。以為 (1) 錯誤是常見誤解。',
   r'A rough surface consists of many tiny flat surfaces facing different directions. Each ray obeys the laws of reflection at the small surface it hits, but the normals point in different directions, so parallel incident rays are reflected in different directions. The reflected rays do not appear to come from one point, so no clear image is formed. Thinking (1) is wrong is a common misconception.', mode='st')

mc(A, 1, r'以下哪一項是漫反射的例子？', r'Which of the following is an example of diffuse reflection?',
   ('燈光照在一張白紙上', 'lamp light falling on a sheet of white paper'),
   [('在平靜的湖面看見山的倒影', 'seeing the reflection of a mountain on a calm lake'),
    ('在浴室的鏡中看見自己', 'seeing yourself in a bathroom mirror'),
    ('晚上在玻璃窗中看見室內燈的像', 'seeing the image of a room lamp in a window pane at night')],
   r'白紙表面粗糙，光被反射到各個方向，屬漫反射，看不見像。平靜的湖面、浴室的鏡和玻璃窗表面平滑，發生鏡面反射，所以能看見清晰的像。',
   r'The surface of white paper is rough, so the light is reflected in all directions: diffuse reflection, and no image is seen. A calm lake, a bathroom mirror and a window pane are smooth, so specular reflection occurs and clear images are seen.')

mc(A, 2, r'在漆黑的房間內，一名學生把激光筆射向牆壁。他看不見空氣中的激光光束，卻看見牆上的光點。以下哪一項是最佳解釋？',
   r'In a dark room, a student points a laser pointer at a wall. He cannot see the laser beam in the air, but he can see the spot of light on the wall. Which of the following is the best explanation?',
   ('牆面把激光向各個方向反射，有些反射光進入他的眼睛；光束中的光沒有射向他的眼睛。', 'The wall reflects the laser light in all directions and some of it enters his eyes; the light in the beam does not travel towards his eyes.'),
   [('激光只在射中牆壁後才會發光。', 'Laser light is only produced when it hits the wall.'),
    ('牆面發生鏡面反射，把光全部反射回激光筆。', 'The wall gives specular reflection and sends all the light back to the laser pointer.'),
    ('激光在空氣中的速率太快，眼睛來不及看見。', 'The laser light travels too fast in air for the eye to see.')],
   r'我們看見物體，是因為有光由物體進入眼睛。光束沿直線前進，沒有射向他的眼睛（空氣中幾乎沒有塵粒把光散開），所以看不見光束。牆面粗糙，發生漫反射，把光反射到各方向，其中一部分進入眼睛，所以看見光點。',
   r'We see something when light from it enters our eyes. The beam travels in a straight line and does not go towards his eyes (there is almost no dust to scatter it), so the beam is not seen. The rough wall gives diffuse reflection, sending light in all directions, and some enters his eyes, so the spot is seen.')

mc(A, 2, r'一塊光面白板在某些座位會出現「反光」，學生看不清白板上的字。以下哪些陳述是正確的？\par (1) 光面白板對燈光發生鏡面反射，把強光沿某一方向反射到某些座位。\par (2) 改用表面粗糙（啞面）的白板可以減少反光。\par (3) 反光是因為白板上的光不遵守反射定律。',
   r'A glossy whiteboard shows “glare” at some seats, so students there cannot read the writing. Which of the following statements is/are correct?\par (1) The glossy whiteboard gives specular reflection of the lamp light, sending strong light in one direction to some seats.\par (2) Using a whiteboard with a rough (matt) surface can reduce the glare.\par (3) The glare happens because the light on the whiteboard does not obey the laws of reflection.',
   '12', ['1', '2', '123'],
   r'光面白板平滑，燈光被鏡面反射，強烈的反射光只射向某些位置，那裏的學生看見燈的像而看不清字。啞面白板產生漫反射，光分散到各方向，反光減少。任何反射都遵守反射定律，所以 (3) 錯。',
   r'The glossy board is smooth and gives specular reflection; the strong reflected light goes to certain positions only, where students see an image of the lamp and cannot read. A matt board gives diffuse reflection, spreading the light in all directions and reducing glare. All reflection obeys the laws of reflection, so (3) is wrong.', mode='st')

mc(A, 2, r'下雨的晚上，司機覺得對面車輛的車頭燈在路面上的反光特別刺眼。以下哪一項是最佳解釋？',
   r'On a rainy night, a driver finds the reflection of the headlights of oncoming cars on the road surface especially dazzling. Which of the following is the best explanation?',
   ('路面的凹凸被一層水填平，表面變得平滑，車頭燈的光發生鏡面反射，強光集中射向司機。', 'A layer of water fills the uneven road surface and makes it smooth, so the headlight beam is specularly reflected and the strong light is concentrated towards the driver.'),
   [('水令路面變得粗糙，使漫反射增加。', 'The water makes the road surface rougher, increasing diffuse reflection.'),
    ('雨水令車頭燈的光速增加。', 'The rain increases the speed of the headlight beam.'),
    ('路面濕了以後不再反射光。', 'A wet road surface no longer reflects light.')],
   r'乾路面粗糙，光被漫反射到各方向，射向司機的光較弱。濕路面上的水層使表面平滑，發生鏡面反射，平行的光反射後仍集中在一個方向，若剛好射向司機便很刺眼。',
   r'A dry road is rough, so light is diffusely reflected in all directions and little reaches the driver. On a wet road the water layer makes the surface smooth, giving specular reflection: the reflected light stays concentrated in one direction, which is dazzling if it reaches the driver.')

mc(A, 1, r'電影院的銀幕表面做得粗糙而不是像鏡一樣平滑，主要是為了',
   r'A cinema screen has a rough surface rather than a mirror-like smooth surface. This is mainly so that',
   ('坐在不同位置的觀眾都能看見畫面。', 'audience members at different positions can all see the picture.'),
   [('令光在銀幕上反射得更快。', 'light is reflected faster by the screen.'),
    ('令銀幕形成虛像。', 'the screen forms a virtual image.'),
    ('令反射光全部射回放映機。', 'all the reflected light returns to the projector.')],
   r'粗糙銀幕產生漫反射，把投射在上面的光反射到各個方向，所以戲院內不同座位的觀眾都能看見畫面。若銀幕平滑，光會沿一個方向反射，只有某些位置的觀眾看到刺眼的光。',
   r'A rough screen gives diffuse reflection, sending the projected light in all directions, so the audience at all seats can see the picture. A smooth screen would reflect the light in one direction only, giving glare at a few seats.')

mc(A, 2, r'平靜的湖面上可以清楚看見對岸樹木的倒影。起風時湖面泛起漣漪，倒影便變得模糊甚至消失。以下哪一項是最佳解釋？',
   r'The reflection of the trees on the opposite bank can be seen clearly on a calm lake. When the wind makes ripples on the lake, the reflection becomes blurred or disappears. Which of the following is the best explanation?',
   ('水面不再平滑，各處法線方向不同，來自樹上同一點的反射光線不再看來由同一點發出。', 'The water surface is no longer smooth; the normals point in different directions, so reflected rays from one point of a tree no longer appear to come from one point.'),
   [('漣漪令水面停止反射光。', 'The ripples stop the water surface from reflecting light.'),
    ('漣漪中的光不遵守反射定律。', 'Light on the ripples does not obey the laws of reflection.'),
    ('風把光吹到其他方向。', 'The wind blows the light in other directions.')],
   r'平靜的水面像平面鏡，反射光線看來由同一個像點發出，所以見到清晰的倒影。有漣漪時水面變得凹凸不平，各處法線方向不同，反射光線射向不同方向（接近漫反射），不能形成清晰的像。光仍然被反射，而且仍遵守反射定律。',
   r'A calm water surface acts as a plane mirror: reflected rays appear to come from one image point, giving a clear reflection. Ripples make the surface uneven, with normals in different directions, so the reflected rays spread out (nearly diffuse reflection) and no clear image forms. Light is still reflected and still obeys the laws of reflection.')

mc(A, 2, r'在平靜的湖面上看見一棵樹的倒影。以下哪一項正確描述這個倒影？',
   r'The reflection of a tree is seen on a calm lake. Which of the following correctly describes this reflection (image)?',
   ('虛像，與樹等大，樹頂的像在最下面', 'virtual, the same size as the tree, with the image of the treetop at the bottom'),
   [('實像，與樹等大，樹頂的像在最上面', 'real, the same size as the tree, with the image of the treetop at the top'),
    ('虛像，比樹小，樹頂的像在最上面', 'virtual, smaller than the tree, with the image of the treetop at the top'),
    ('實像，比樹小，樹頂的像在最下面', 'real, smaller than the tree, with the image of the treetop at the bottom')],
   r'湖面是水平的平面鏡，像在水面下、與物體對稱。樹頂離水面最遠，它的像在水面下最深處，所以倒影「倒轉」；像是虛像，大小與樹相同。（平面鏡的像相對鏡面對稱：豎直的鏡令左右倒轉，水平的鏡令上下倒轉。）',
   r'The lake is a horizontal plane mirror; the image is below the surface, symmetrical with the object. The treetop is farthest above the water, so its image is deepest below: the reflection is “upside down”. The image is virtual and the same size as the tree. (A plane-mirror image is symmetrical about the mirror: a vertical mirror swaps left and right, a horizontal one swaps top and bottom.)')

lk_h, lk_H, lk_D = 1.5, 8.0, 19.0
lk_x = lk_D * lk_h / (lk_h + lk_H)
mc(A, 3, r'一盞路燈豎立在平靜的湖邊，燈泡在水面上 %s m。一名觀察者的眼睛在水面上 %s m，與路燈的水平距離是 %s m。他在湖面上看見燈泡的倒影。由燈泡發出、經水面反射進入他眼睛的光線，在水面上的反射點與他相距多遠（水平距離）？' % (sf(lk_H, 2), sf(lk_h, 2), sf(lk_D, 2)),
   r'A lamp post stands at the edge of a calm lake, with its bulb %s m above the water surface. An observer’s eye is %s m above the water surface, at a horizontal distance of %s m from the lamp post. He sees the reflection of the bulb on the lake. How far (horizontally) from him is the point on the water where the ray from the bulb is reflected into his eye?' % (sf(lk_H, 2), sf(lk_h, 2), sf(lk_D, 2)),
   '%s m' % sf(lk_x, 2), ['%s m' % sf(lk_D / 2, 2), '%s m' % sf(lk_D * lk_h / lk_H, 2), '%s m' % sf(lk_D - lk_x, 2)],
   r'燈泡的像在水面下 %s m。由眼睛到像的直線與水面相交之處就是反射點。用相似三角形：$\dfrac{x}{%s}=\dfrac{%s}{%s+%s}$，$x=%s$ m。%s m 以為反射點在正中；%s m 用了 $\dfrac{%s}{%s}$（漏了把兩個高度相加）；%s m 是反射點與路燈的距離。' % (
       sf(lk_H, 2), sf(lk_D, 2), sf(lk_h, 2), sf(lk_h, 2), sf(lk_H, 2), sf(lk_x, 2), sf(lk_D / 2, 2), sf(lk_D * lk_h / lk_H, 2), sf(lk_h, 2), sf(lk_H, 2), sf(lk_D - lk_x, 2)),
   r'The image of the bulb is %s m below the water. The reflection point is where the straight line from the eye to the image crosses the surface. Similar triangles: $\dfrac{x}{%s}=\dfrac{%s}{%s+%s}$, $x=%s$ m. %s m assumes the point is half-way; %s m uses $\dfrac{%s}{%s}$ (the two heights not added); %s m is the distance from the lamp post.' % (
       sf(lk_H, 2), sf(lk_D, 2), sf(lk_h, 2), sf(lk_h, 2), sf(lk_H, 2), sf(lk_x, 2), sf(lk_D / 2, 2), sf(lk_D * lk_h / lk_H, 2), sf(lk_h, 2), sf(lk_H, 2), sf(lk_D - lk_x, 2)), mode='num')

mc(A, 1, r'消防車車頭的「FIRE」字樣故意印成某種寫法，使在前面行駛的司機從（平面）倒後鏡中看見正常的「FIRE」。圖中 P、Q、R、S 為四種寫法。字樣應印成哪一種？',
   r'The word “FIRE” on the front of a fire engine is printed in a special form so that the driver of the car in front sees a normal “FIRE” in the (plane) rear-view mirror. P, Q, R and S in the figure show four forms. Which form should be printed?',
   'Q', ['P', 'R', 'S'],
   r'平面鏡的像左右倒轉。把字樣印成左右倒轉（Q），在倒後鏡中再倒轉一次便變回正常。P 在鏡中會變成左右倒轉；平面鏡不會令像上下倒轉，所以 R、S 不對。',
   r'A plane-mirror image is laterally inverted. Printing the word laterally inverted (Q) makes it normal after one more inversion in the mirror. P would appear laterally inverted; a plane mirror does not turn the image upside down, so R and S are wrong.',
   mode='fixed', fig=letters('FIRE'))

ec_c, ec_p = 2.4, 1.2
mc(A, 1, r'眼科診所把視力表掛在病人座位後面的牆上，病人望向對面牆上一塊平面鏡中視力表的像。視力表與平面鏡相距 %s m，病人的眼睛在鏡前 %s m。病人的眼睛與視力表的像相距多遠？' % (sf(ec_c, 2), sf(ec_p, 2)),
   r'In an eye clinic, an eye chart hangs on the wall behind the patient’s seat, and the patient looks at the image of the chart in a plane mirror on the opposite wall. The chart is %s m from the mirror and the patient’s eye is %s m in front of the mirror. How far is the patient’s eye from the image of the chart?' % (sf(ec_c, 2), sf(ec_p, 2)),
   '%s m' % sf(ec_c + ec_p, 2), ['%s m' % sf(ec_c - ec_p, 2), '%s m' % sf(ec_c, 2), '%s m' % sf(2 * ec_c, 2)],
   r'視力表的像在鏡後 %s m，眼睛在鏡前 %s m，兩者相距 $%s+%s=%s$ m。%s m 是眼睛與視力表本身的距離；%s m 是像與鏡的距離；%s m 是視力表與它的像的距離。' % (sf(ec_c, 2), sf(ec_p, 2), sf(ec_c, 2), sf(ec_p, 2), sf(ec_c + ec_p, 2), sf(ec_c - ec_p, 2), sf(ec_c, 2), sf(2 * ec_c, 2)),
   r'The image of the chart is %s m behind the mirror and the eye is %s m in front, so they are $%s+%s=%s$ m apart. %s m is the distance from the eye to the chart itself; %s m is from the image to the mirror; %s m is from the chart to its image.' % (sf(ec_c, 2), sf(ec_p, 2), sf(ec_c, 2), sf(ec_p, 2), sf(ec_c + ec_p, 2), sf(ec_c - ec_p, 2), sf(ec_c, 2), sf(2 * ec_c, 2)), mode='num')

ec2_req, ec2_room = 4.5, 2.6
mc(A, 2, r'視力測試要求病人與視力表相距 %s m。一間診所長 %s m，視力表掛在一面牆上，平面鏡掛在對面的牆上，病人背向視力表、望向鏡中視力表的像。病人的眼睛應在鏡前多遠？' % (sf(ec2_req, 2), sf(ec2_room, 2)),
   r'An eye test requires the patient to be %s m from the eye chart. A clinic room is %s m long; the chart hangs on one wall and a plane mirror on the opposite wall. The patient faces away from the chart and looks at its image in the mirror. How far in front of the mirror should the patient’s eye be?' % (sf(ec2_req, 2), sf(ec2_room, 2)),
   '%s m' % sf(ec2_req - ec2_room, 2), ['%s m' % sf(ec2_room - (ec2_req - ec2_room), 2), '%s m' % sf(ec2_req / 2, 2), '%s m' % sf(ec2_room, 2)],
   r'視力表的像在鏡後 %s m。設眼睛在鏡前 $x$：$x+%s=%s$，$x=%s$ m。%s m 是眼睛與視力表本身的距離；%s m 誤把所需距離除以 2。' % (sf(ec2_room, 2), sf(ec2_room, 2), sf(ec2_req, 2), sf(ec2_req - ec2_room, 2), sf(ec2_room - (ec2_req - ec2_room), 2), sf(ec2_req / 2, 2)),
   r'The image of the chart is %s m behind the mirror. With the eye $x$ in front: $x+%s=%s$, $x=%s$ m. %s m is the distance from the eye to the chart itself; %s m wrongly halves the required distance.' % (sf(ec2_room, 2), sf(ec2_room, 2), sf(ec2_req, 2), sf(ec2_req - ec2_room, 2), sf(ec2_room - (ec2_req - ec2_room), 2), sf(ec2_req / 2, 2)), mode='num')

mc(A, 2, r'診所用平面鏡做視力測試時（病人看鏡中視力表的像），視力表上的字母要印成左右倒轉。原因是',
   r'When a clinic uses a plane mirror for an eye test (the patient reads the image of the chart in the mirror), the letters on the chart are printed laterally inverted. This is because',
   ('平面鏡的像左右倒轉，印成倒轉的字母在鏡中便變回正常。', 'a plane-mirror image is laterally inverted, so letters printed inverted appear normal in the mirror.'),
   [('平面鏡的像上下倒轉。', 'a plane-mirror image is upside down.'),
    ('平面鏡的像比物體小，倒轉的字母較易看。', 'a plane-mirror image is smaller than the object, and inverted letters are easier to read.'),
    ('令視力表與病人的距離加倍。', 'it doubles the distance between the chart and the patient.')],
   r'平面鏡形成的像左右倒轉但不上下倒轉，大小與物體相同。字母預先左右倒轉，在鏡中再倒轉一次就變回正常寫法。距離加倍是因為用了鏡，與字母的寫法無關。',
   r'A plane mirror gives an image that is laterally inverted (not upside down) and the same size. Letters printed inverted are inverted again by the mirror and look normal. The extra distance comes from using the mirror, not from how the letters are printed.')

mc(A, 1, r'牙醫用一塊細小的平面口腔鏡觀看病人牙齒的背面。他在鏡中看見的像是',
   r'A dentist uses a small plane mouth mirror to look at the back of a patient’s teeth. The image he sees in the mirror is',
   ('正立的虛像', 'upright and virtual'),
   [('倒立的實像', 'inverted and real'), ('正立的實像', 'upright and real'), ('倒立的虛像', 'inverted and virtual')],
   r'平面鏡所成的像總是正立、等大的虛像（反射光線只是看來由鏡後的像發出，像不能投射在屏幕上）。',
   r'A plane mirror always forms an upright, virtual image of the same size (the reflected rays only appear to come from the image behind the mirror; it cannot be caught on a screen).')

dt_t, dt_e = 1.5, 25.0
mc(A, 2, r'牙醫的口腔鏡（平面鏡）放在一顆牙齒背面 %s cm 處，牙醫的眼睛在口腔鏡前 %s cm。牙齒背面的像與牙醫的眼睛相距多遠？' % (sf(dt_t, 2), sf(dt_e, 2)),
   r'A dentist’s mouth mirror (a plane mirror) is %s cm from the back of a tooth, and the dentist’s eye is %s cm in front of the mirror. How far is the image of the back of the tooth from the dentist’s eye?' % (sf(dt_t, 2), sf(dt_e, 2)),
   '%s cm' % sf(dt_e + dt_t, 3), ['%s cm' % sf(dt_e, 3), '%s cm' % sf(dt_e + 2 * dt_t, 3), '%s cm' % sf(2 * (dt_e + dt_t), 3)],
   r'牙齒背面的像在鏡後 %s cm，眼睛在鏡前 %s cm，相距 $%s+%s=%s$ cm。%s cm 只計眼睛到鏡；%s cm 是把牙齒與像的距離（%s cm）加上眼距；%s cm 錯誤地把整個距離加倍。' % (sf(dt_t, 2), sf(dt_e, 2), sf(dt_e, 2), sf(dt_t, 2), sf(dt_e + dt_t, 3), sf(dt_e, 3), sf(dt_e + 2 * dt_t, 3), sf(2 * dt_t, 2), sf(2 * (dt_e + dt_t), 3)),
   r'The image of the tooth is %s cm behind the mirror and the eye is %s cm in front, so they are $%s+%s=%s$ cm apart. %s cm is only the eye-to-mirror distance; %s cm adds the tooth-to-image distance (%s cm) to the eye distance; %s cm wrongly doubles the whole distance.' % (sf(dt_t, 2), sf(dt_e, 2), sf(dt_e, 2), sf(dt_t, 2), sf(dt_e + dt_t, 3), sf(dt_e, 3), sf(dt_e + 2 * dt_t, 3), sf(2 * dt_t, 2), sf(2 * (dt_e + dt_t), 3)), mode='num')

rv_b, rv_e = 8.0, 0.50
mc(A, 2, r'把汽車的倒後鏡視為一塊平面鏡。後面一輛車在倒後鏡後 %s m，司機的眼睛在倒後鏡前 %s m。司機在鏡中看見後車的像，像與他的眼睛相距多遠？' % (sf(rv_b, 2), sf(rv_e, 2)),
   r'Treat the rear-view mirror of a car as a plane mirror. A car behind is %s m behind the mirror, and the driver’s eye is %s m in front of the mirror. The driver sees the image of the car behind in the mirror. How far is the image from his eye?' % (sf(rv_b, 2), sf(rv_e, 2)),
   '%s m' % sf(rv_b + rv_e, 2), ['%s m' % sf(rv_b, 2), '%s m' % sf(2 * rv_b, 3), '%s m' % sf(2 * rv_b + rv_e, 3)],
   r'後車與鏡相距 %s m，所以它的像在鏡的另一面 %s m 處；眼睛在鏡的這一面 %s m，相距 $%s+%s=%s$ m。%s m 只計像距；%s m 是後車與它的像的距離；%s m 把像距加倍後再加眼距。' % (sf(rv_b, 2), sf(rv_b, 2), sf(rv_e, 2), sf(rv_b, 2), sf(rv_e, 2), sf(rv_b + rv_e, 2), sf(rv_b, 2), sf(2 * rv_b, 3), sf(2 * rv_b + rv_e, 3)),
   r'The car is %s m from the mirror, so its image is %s m on the other side of the mirror; the eye is %s m on this side, giving $%s+%s=%s$ m. %s m is only the image distance; %s m is the distance between the car and its image; %s m doubles the image distance and then adds the eye distance.' % (sf(rv_b, 2), sf(rv_b, 2), sf(rv_e, 2), sf(rv_b, 2), sf(rv_e, 2), sf(rv_b + rv_e, 2), sf(rv_b, 2), sf(2 * rv_b, 3), sf(2 * rv_b + rv_e, 3)), mode='num')

rv_v = 2.0
mc(A, 3, r'把汽車的倒後鏡視為一塊平面鏡。後面一輛車正以 %s m s$^{-1}$ 的速率（相對於前車）駛近前車。前車司機在倒後鏡中看見後車的像。相對於前車司機，這個像以多大的速率移近？' % sf(rv_v, 2),
   r'Treat the rear-view mirror of a car as a plane mirror. A car behind is approaching the car in front at %s m s$^{-1}$ (relative to the car in front). The driver of the front car sees the image of the car behind in the mirror. At what speed does the image approach the driver, relative to him?' % sf(rv_v, 2),
   r'%s m s$^{-1}$' % sf(rv_v, 2), [r'%s m s$^{-1}$' % sf(rv_v / 2, 2), r'%s m s$^{-1}$' % sf(2 * rv_v, 2), r'0 m s$^{-1}$'],
   r'倒後鏡和司機都在前車上，彼此沒有相對運動。相對於鏡，後車以 %s m s$^{-1}$ 移近，像亦以同一速率由鏡後移近鏡，所以相對於司機像以 %s m s$^{-1}$ 移近。%s m s$^{-1}$ 誤用了「人走向固定的鏡時，人與像以兩倍速率接近」的結果——那是人與他自己的像；這裏物體是後車，司機與鏡一起移動。' % (sf(rv_v, 2), sf(rv_v, 2), sf(2 * rv_v, 2)),
   r'The mirror and the driver are both in the front car, so they do not move relative to each other. Relative to the mirror the car behind approaches at %s m s$^{-1}$, so its image also approaches the mirror at that speed; relative to the driver the image approaches at %s m s$^{-1}$. %s m s$^{-1}$ misuses the result for a person walking towards a fixed mirror (the person and his own image close in at twice the speed); here the object is the other car and the driver moves with the mirror.' % (sf(rv_v, 2), sf(rv_v, 2), sf(2 * rv_v, 2)), mode='num')

mc(A, 2, r'電視台的讀稿機在攝影機鏡頭前放一塊與水平成 $45^\circ$ 的薄玻璃片，稿件顯示在玻璃片下方一個屏幕向上的顯示屏上。主持人從玻璃片中看見顯示屏上文字的像，攝影機則透過玻璃片拍攝主持人。（玻璃片反射射到它上面的部分光，其餘的光穿過玻璃片；它的反射可當作一塊平面鏡的反射。）顯示屏上的文字應怎樣顯示？',
   r'A teleprompter in a TV studio has a thin glass plate at $45^\circ$ to the horizontal in front of the camera lens. The script is shown on a monitor facing upwards below the plate. The presenter sees the image of the text in the glass plate, while the camera films the presenter through the plate. (The glass plate reflects part of the light falling on it and lets the rest pass through; its reflection can be treated as that of a plane mirror.) How should the text be shown on the monitor?',
   ('左右倒轉', 'laterally inverted'),
   [('正常顯示', 'normally'), ('放大一倍', 'enlarged to twice the size'), ('縮小一半', 'reduced to half the size')],
   r'玻璃片的作用如同一塊平面鏡：像左右倒轉，大小與物體相同。文字預先左右倒轉顯示，經玻璃片反射一次後，主持人便看見正常的文字。平面鏡的像與物體等大，不需要放大或縮小。',
   r'The glass plate acts as a plane mirror: the image is laterally inverted and the same size as the object. Showing the text laterally inverted means the presenter sees normal text after one reflection. The image is the same size, so no enlargement or reduction is needed.')

mc(A, 2, r'在一個「佩珀爾幻象」舞台效果中，觀眾透過一塊與他們視線成 $45^\circ$ 的大玻璃片觀看舞台。一名演員站在觀眾看不見的側台，玻璃片把他反射，觀眾看見台上出現「幽靈」。（玻璃片反射射到它上面的部分光，其餘的光穿過玻璃片；它的反射可當作一塊平面鏡的反射。）以下哪些陳述是正確的？\par (1)「幽靈」是演員的虛像。\par (2)「幽靈」的大小與演員相同。\par (3) 把屏幕放在「幽靈」的位置，屏幕上會出現演員的像。',
   r'In a “Pepper’s ghost” stage effect, the audience watches the stage through a large glass plate at $45^\circ$ to their line of sight. An actor stands in the wings, out of the audience’s view; the glass plate reflects him and the audience sees a “ghost” on the stage. (The glass plate reflects part of the light falling on it and lets the rest pass through; its reflection can be treated as that of a plane mirror.) Which of the following statements is/are correct?\par (1) The “ghost” is a virtual image of the actor.\par (2) The “ghost” is the same size as the actor.\par (3) If a screen is placed at the position of the “ghost”, an image of the actor appears on the screen.',
   '12', ['1', '13', '123'],
   r'玻璃片如同平面鏡，形成與物體等大的虛像。反射光線只是看來由「幽靈」的位置發出，並沒有光真正到達那裏，所以屏幕上不會出現像，(3) 錯。',
   r'The glass plate acts as a plane mirror, forming a virtual image of the same size. The reflected rays only appear to come from the position of the “ghost”; no light actually reaches there, so no image appears on a screen: (3) is wrong.', mode='st')

mc(A, 2, r'晚上，車廂內亮着燈，司機在前面的擋風玻璃上看見儀錶板燈光的像，日間卻不明顯。以下哪一項是最佳解釋？',
   r'At night, with the lights on inside the car, the driver sees an image of the dashboard lights in the windscreen; this is not noticeable in the daytime. Which of the following is the best explanation?',
   ('玻璃總會反射一部分光；晚上車外光線很暗，反射所成的像相對較明顯。', 'Glass always reflects part of the light; at night little light comes from outside, so the reflected image stands out.'),
   [('玻璃只在晚上才會反射光。', 'Glass only reflects light at night.'),
    ('晚上擋風玻璃變得粗糙，發生漫反射。', 'The windscreen becomes rough at night and gives diffuse reflection.'),
    ('日間的光不遵守反射定律。', 'Light in the daytime does not obey the laws of reflection.')],
   r'平滑的玻璃日夜都會反射一部分光，形成像（鏡面反射）。日間由車外穿過玻璃的光很強，蓋過了微弱的反射像；晚上車外很暗，反射像便很明顯。',
   r'Smooth glass reflects part of the light day and night, forming an image (specular reflection). In daytime the strong light from outside coming through the glass swamps the faint reflected image; at night the outside is dark, so the image stands out.')

mc(A, 2, r'一間商店在天花板的角落裝了一塊平面鏡，讓保安員監察貨架後面的顧客。以下哪些陳述是正確的？\par (1) 保安員看見的顧客的像是虛像。\par (2) 顧客的像是左右倒轉的。\par (3) 顧客的像形成在鏡面上。',
   r'A shop fixes a plane mirror at a corner of the ceiling so that the security guard can watch customers behind the shelves. Which of the following statements is/are correct?\par (1) The image of a customer seen by the guard is virtual.\par (2) The image of a customer is laterally inverted.\par (3) The image of a customer is formed on the surface of the mirror.',
   '12', ['1', '2', '13'],
   r'平面鏡形成的像是虛像、左右倒轉，(1)、(2) 正確。像在鏡後，與鏡的距離等於顧客與鏡的距離，不是在鏡面上，(3) 錯。',
   r'A plane mirror forms a virtual, laterally inverted image: (1) and (2) are correct. The image is behind the mirror, as far behind as the customer is in front; it is not on the mirror surface: (3) is wrong.', mode='st')

sg_a = 25
mc(A, 1, r'一名行山人士用一塊細小的平面鏡反射陽光，向救援直升機發出訊號。陽光與鏡面成 $%d^\circ$。入射光線與反射光線的夾角是多少？' % sg_a,
   r'A hiker uses a small plane mirror to reflect sunlight as a signal to a rescue helicopter. The sunlight makes $%d^\circ$ with the mirror surface. What is the angle between the incident and reflected rays?' % sg_a,
   r'$%d^\circ$' % (180 - 2 * sg_a), [r'$%d^\circ$' % (2 * sg_a), r'$%d^\circ$' % (90 - sg_a), r'$%d^\circ$' % sg_a],
   r'入射角 $=90^\circ-%d^\circ=%d^\circ$（由法線量起），反射角亦是 $%d^\circ$，夾角 $=2\times%d^\circ=%d^\circ$。$%d^\circ$ 是誤把 $%d^\circ$ 當作入射角再加倍；$%d^\circ$ 只是入射角。' % (sg_a, 90 - sg_a, 90 - sg_a, 90 - sg_a, 180 - 2 * sg_a, 2 * sg_a, sg_a, 90 - sg_a),
   r'Angle of incidence $=90^\circ-%d^\circ=%d^\circ$ (measured from the normal); the angle of reflection is also $%d^\circ$, so the angle between them $=2\times%d^\circ=%d^\circ$. $%d^\circ$ wrongly doubles the $%d^\circ$ measured from the mirror; $%d^\circ$ is only the angle of incidence.' % (sg_a, 90 - sg_a, 90 - sg_a, 90 - sg_a, 180 - 2 * sg_a, 2 * sg_a, sg_a, 90 - sg_a), mode='num')

sg_e = 40
sg_m = 90 - sg_e / 2
mc(A, 3, r'太陽在西面的天空，陽光與水平成 $%d^\circ$。一艘船在岸上一個人的正西面海面上。這人要用一塊平面鏡把陽光反射，使反射光線水平地向西行進，射到船上。（陽光、平面鏡和船在同一豎直平面內。）平面鏡應與水平成多少度？' % sg_e,
   r'The Sun is in the western sky and sunlight makes $%d^\circ$ with the horizontal. A ship is on the sea due west of a person on the shore. The person wants to use a plane mirror so that the reflected ray travels horizontally westwards to the ship. (The sunlight, the mirror and the ship lie in the same vertical plane.) At what angle to the horizontal should the mirror be?' % sg_e,
   r'$%d^\circ$' % sg_m, [r'$%d^\circ$' % (sg_e / 2), r'$%d^\circ$' % sg_e, r'$%d^\circ$' % (90 - sg_e)],
   r'入射光線的反方向（由鏡指向太陽：向西、在水平之上 $%d^\circ$）與反射光線（水平向西）的夾角是 $%d^\circ$，法線平分這個角，與水平成 $%d^\circ$。鏡面與法線垂直，所以鏡與水平成 $90^\circ-%d^\circ=%d^\circ$。$%d^\circ$ 是法線與水平的角，不是鏡的角；$%d^\circ$、$%d^\circ$ 未用法線平分夾角。' % (sg_e, sg_e, sg_e / 2, sg_e / 2, sg_m, sg_e / 2, sg_e, 90 - sg_e),
   r'The direction from the mirror towards the Sun (westwards, $%d^\circ$ above the horizontal) and the reflected ray (horizontally westwards) make $%d^\circ$; the normal bisects this angle, so it makes $%d^\circ$ with the horizontal. The mirror is perpendicular to the normal, so it makes $90^\circ-%d^\circ=%d^\circ$ with the horizontal. $%d^\circ$ is the angle of the normal, not the mirror; $%d^\circ$ and $%d^\circ$ do not bisect the angle with the normal.' % (sg_e, sg_e, sg_e / 2, sg_e / 2, sg_m, sg_e / 2, sg_e, 90 - sg_e), mode='num')

inf_d = 4.0
mc(A, 3, r'一件「無限鏡」擺設由兩塊互相平行、相距 %s cm 的平面鏡組成，一粒細小的 LED 放在兩鏡正中間。觀察者透過半透明的前鏡，看見後鏡後面有一連串 LED 的像。相鄰兩個像之間的距離是多少？' % sf(inf_d, 2),
   r'An “infinity mirror” ornament consists of two parallel plane mirrors %s cm apart, with a small LED exactly midway between them. Looking through the partially transparent front mirror, an observer sees a row of images of the LED behind the back mirror. What is the distance between neighbouring images?' % sf(inf_d, 2),
   '%s cm' % sf(2 * inf_d / 2, 2), ['%s cm' % sf(inf_d / 2, 2), '%s cm' % sf(1.5 * inf_d, 2), '%s cm' % sf(2 * inf_d, 2)],
   r'設後鏡在 $x=0$、前鏡在 $x=%s$ cm，LED 在 $x=%s$ cm。後鏡直接成像於 $-%s$ cm；LED 在前鏡的像在 $%s$ cm，它在後鏡的像在 $-%s$ cm；如此類推得 $-%s$、$-%s$、$-%s$ cm……，相鄰兩像相距 %s cm（等於兩鏡距離）。%s cm 是 LED 至鏡的距離；%s cm 是兩鏡距離的兩倍。' % (
       sf(inf_d, 2), sf(inf_d / 2, 2), sf(inf_d / 2, 2), sf(1.5 * inf_d, 2), sf(1.5 * inf_d, 2), sf(inf_d / 2, 2), sf(1.5 * inf_d, 2), sf(2.5 * inf_d, 2), sf(inf_d, 2), sf(inf_d / 2, 2), sf(2 * inf_d, 2)),
   r'Take the back mirror at $x=0$ and the front mirror at $x=%s$ cm, with the LED at $x=%s$ cm. The back mirror gives an image at $-%s$ cm; the image in the front mirror is at $%s$ cm and its image in the back mirror is at $-%s$ cm; and so on: $-%s$, $-%s$, $-%s$ cm, … Neighbouring images are %s cm apart (the mirror separation). %s cm is the LED-to-mirror distance; %s cm is twice the separation.' % (
       sf(inf_d, 2), sf(inf_d / 2, 2), sf(inf_d / 2, 2), sf(1.5 * inf_d, 2), sf(1.5 * inf_d, 2), sf(inf_d / 2, 2), sf(1.5 * inf_d, 2), sf(2.5 * inf_d, 2), sf(inf_d, 2), sf(inf_d / 2, 2), sf(2 * inf_d, 2)),
   mode='num', **figs(infinity, d='%s cm' % sf(inf_d, 2)))

cor_w, cor_a, cor_L = 3.0, 60, 12.0
cor_step = cor_w / math.tan(math.radians(cor_a))
cor_n = int(cor_L / cor_step)
cor_bad = int(cor_L / (cor_w * math.tan(math.radians(cor_a))))
cor_one = (cor_n + 1) // 2
assert (cor_n, cor_bad, cor_one) == (6, 2, 3)
mc(A, 3, r'博物館一條長 %s m 的走廊兩旁的牆上各裝有一塊與走廊一樣長的平面鏡，兩鏡互相平行，相距 %s m。在走廊一端，一束激光由一面鏡的邊緣射向對面的鏡，光束與鏡面成 $%d^\circ$（光束在水平面內）。光束到達走廊另一端之前，在兩面鏡上共反射多少次？' % (sf(cor_L, 3), sf(cor_w, 2), cor_a),
   r'A museum corridor %s m long has a plane mirror as long as the corridor on each side wall; the mirrors are parallel and %s m apart. At one end of the corridor, a laser beam is sent from the edge of one mirror towards the opposite mirror, making $%d^\circ$ with the mirror surface (the beam is in a horizontal plane). How many reflections does the beam make on the two mirrors before it reaches the other end of the corridor?' % (sf(cor_L, 3), sf(cor_w, 2), cor_a),
   '%d' % cor_n, ['%d' % cor_bad, '%d' % cor_one, '%d' % (cor_n + 1)],
   r'每次由一面鏡橫過到另一面鏡，光束沿走廊前進 $\dfrac{%s}{\tan %d^\circ}=%s$ m，每次到達對面的鏡便反射一次。$\dfrac{%s}{%s}=%s$，所以光束反射 %d 次後，餘下的路程不足以再到達對面的鏡（第 %d 次要到 $%d\times%s=%s$ m 處，已超出走廊）。%d：用 $%s\tan%d^\circ$ 計前進距離，把角度當作由法線量起；%d：只計算了對面那塊鏡上的反射；%d：把 %s 進位。' % (
       sf(cor_w, 2), cor_a, sf(cor_step, 3), sf(cor_L, 3), sf(cor_step, 3), sf(cor_L / cor_step, 3), cor_n, cor_n + 1, cor_n + 1, sf(cor_step, 3), sf((cor_n + 1) * cor_step, 3), cor_bad, sf(cor_w, 2), cor_a, cor_one, cor_n + 1, sf(cor_L / cor_step, 3)),
   r'Each crossing from one mirror to the other moves the beam $\dfrac{%s}{\tan %d^\circ}=%s$ m along the corridor, with one reflection at each arrival. $\dfrac{%s}{%s}=%s$, so after %d reflections the remaining length is not enough to reach the opposite mirror again (the next one would be at $%d\times%s=%s$ m, beyond the corridor). %d: uses $%s\tan%d^\circ$ for the advance, treating the angle as if measured from the normal; %d: counts only the reflections on the opposite mirror; %d: rounds %s up.' % (
       sf(cor_w, 2), cor_a, sf(cor_step, 3), sf(cor_L, 3), sf(cor_step, 3), sf(cor_L / cor_step, 3), cor_n, cor_n + 1, sf(cor_step, 3), sf((cor_n + 1) * cor_step, 3), cor_bad, sf(cor_w, 2), cor_a, cor_one, cor_n + 1, sf(cor_L / cor_step, 3)), mode='num')

per_figD = 9.0
pfig = periscope('zh', obj=True, path=True)
mc(A, 2, r'圖中顯示一個潛望鏡（側視圖），O 為物體。觀察者在 E 透過潛望鏡看見 O 的像。以下哪些陳述是正確的？\par (1) 最後的像與觀察者的眼睛在同一高度。\par (2) 光線在每塊平面鏡上的入射角都是 $45^\circ$。\par (3) 最後的像與眼睛的距離等於 O 與眼睛的直線距離。',
   r'The figure shows a periscope (side view); O is an object. An observer at E sees the image of O through the periscope. Which of the following statements is/are correct?\par (1) The final image is at the same height as the observer’s eye.\par (2) The angle of incidence on each plane mirror is $45^\circ$.\par (3) The distance between the final image and the eye equals the straight-line distance between O and the eye.',
   '12', ['1', '2', '123'],
   r'進入眼睛的光線水平地由下鏡射出，看來由下鏡後面、與眼睛同一高度的一點發出，(1) 正確。兩鏡與鏡筒成 $45^\circ$，水平或豎直的光線入射角都是 $45^\circ$，(2) 正確。像距等於光線所走的總路程（物體至上鏡 + 兩鏡之間 + 下鏡至眼），比 O 與眼睛的直線距離長，(3) 錯。',
   r'The ray entering the eye leaves the lower mirror horizontally and appears to come from a point behind the lower mirror at eye level: (1) is correct. The mirrors are at $45^\circ$ to the tube, so horizontal and vertical rays both have angles of incidence of $45^\circ$: (2) is correct. The image distance equals the total path length (object to upper mirror + between mirrors + lower mirror to eye), longer than the straight line from O to the eye: (3) is wrong.',
   mode='st', fig_zh=periscope('zh'), fig_en=periscope('en'))
for _q in Q[-1:]:
    _q['fig_zh'] = _q['fig_zh'].replace(r'\end{tikzpicture}', r'\node[below,inner sep=4pt] at (1.8,-0.2) {E};\end{tikzpicture}')
    _q['fig_en'] = _q['fig_en'].replace(r'\end{tikzpicture}', r'\node[below,inner sep=4pt] at (1.8,-0.2) {E};\end{tikzpicture}')

# =====================================================================
#                          應用：SQ（20 題）
# =====================================================================

# q1 潛望鏡光路
sq(A, 1, r'圖 1 顯示一個潛望鏡的側視圖。兩塊平面鏡互相平行，各與鏡筒成 $45^\circ$。由物體 O 發出的一條水平光線射向上鏡。',
   r'Figure 1 shows a side view of a periscope. The two plane mirrors are parallel and each is at $45^\circ$ to the tube. A horizontal ray from object O travels towards the upper mirror.',
   [P(2, 3, r'描述這條光線由上鏡到達眼睛的路徑。', r'Describe the path of this ray from the upper mirror to the eye.',
      r'光線在上鏡反射後豎直向下沿鏡筒傳播， \quad 1\\ 在下鏡再反射，水平地射入眼睛。 \quad 1',
      r'After reflection at the upper mirror the ray travels vertically down the tube, \quad 1\\ and after reflection at the lower mirror it travels horizontally into the eye. \quad 1', '1+1'),
    P(1, 2, r'寫出光線在上鏡的入射角。', r'State the angle of incidence of the ray at the upper mirror.',
      r'$45^\circ$ \quad 1', r'$45^\circ$ \quad 1', '1'),
    P(2, 3, r'寫出觀察者所見的像的兩項特點。', r'State two characteristics of the image seen by the observer.',
      r'任何兩項：正立／虛像／與物體等大／沒有左右倒轉 \quad 1+1',
      r'Any two: upright / virtual / same size as the object / not laterally inverted \quad 1+1', '1+1')],
   cap_zh='圖 1', cap_en='Figure 1', fig_zh=periscope('zh', path='in'), fig_en=periscope('en', path='in'))

# q2 潛望鏡距離
p2d, p2h, p2e, p2x = 15.0, 0.60, 0.04, 0.40
p2I = p2d + p2h + p2e
sq(A, 2, r'一名學生在人群後面用潛望鏡觀看舞台上的表演者。表演者在上鏡前 %s m（水平距離），兩塊平面鏡的中心相距 %s m，學生的眼睛在下鏡前 %s m（圖 2）。' % (sf(p2d, 3), sf(p2h, 2), sf(p2e, 1)),
   r'A student behind a crowd watches a performer on a stage through a periscope. The performer is %s m (horizontally) in front of the upper mirror, the centres of the two plane mirrors are %s m apart and the student’s eye is %s m in front of the lower mirror (Figure 2).' % (sf(p2d, 3), sf(p2h, 2), sf(p2e, 1)),
   [P(2, 3, r'求學生所見的表演者的像與他的眼睛的距離。', r'Find the distance between the image of the performer seen by the student and his eye.',
      r'像距 $=%s+%s+%s$ \quad 1M\\ $=%s$ m \quad 1A' % (sf(p2d, 3), sf(p2h, 2), sf(p2e, 1), dp(p2I, 2)),
      r'Image distance $=%s+%s+%s$ \quad 1M\\ $=%s$ m \quad 1A' % (sf(p2d, 3), sf(p2h, 2), sf(p2e, 1), dp(p2I, 2)), '1M+1A'),
    P(1, 2, r'學生把鏡筒加長 %s m（兩鏡角度不變）。像與他的眼睛的距離變成多少？' % sf(p2x, 2), r'The student lengthens the tube by %s m (mirror angles unchanged). What does the distance between the image and his eye become?' % sf(p2x, 2),
      r'$%s+%s=%s$ m \quad 1' % (dp(p2I, 2), sf(p2x, 2), dp(p2I + p2x, 2)), r'$%s+%s=%s$ m \quad 1' % (dp(p2I, 2), sf(p2x, 2), dp(p2I + p2x, 2)), '1'),
    P(2, 3, r'表演者舉起右手。解釋為何學生在潛望鏡中看見像中舉起的手與表演者舉起的手在同一邊（即像沒有左右倒轉）。', r'The performer raises his right hand. Explain why the student sees the raised hand of the image on the same side as the performer’s raised hand (i.e. the image is not laterally inverted).',
      r'光線被兩塊平面鏡各反射一次，每次反射令像左右倒轉一次， \quad 1\\ 倒轉兩次互相抵消，所以最後的像沒有左右倒轉。 \quad 1',
      r'The light is reflected once by each of the two plane mirrors; each reflection laterally inverts the image, \quad 1\\ and two inversions cancel, so the final image is not laterally inverted. \quad 1', '1+1')],
   cap_zh='圖 2', cap_en='Figure 2',
   fig_zh=periscope('zh', path=False, dims=('%s m' % sf(p2d, 3), '%s m' % sf(p2h, 2), '%s m' % sf(p2e, 1))),
   fig_en=periscope('en', path=False, dims=('%s m' % sf(p2d, 3), '%s m' % sf(p2h, 2), '%s m' % sf(p2e, 1))))

# q3 下鏡鬆脫
p3r = 4
sq(A, 3, r'在圖 3 的潛望鏡中，兩塊平面鏡原本互相平行、各與鏡筒成 $45^\circ$，由物體 O 射入的水平光線最後水平射出。後來下鏡鬆脫，繞它的中心按順時針方向轉了 $%d^\circ$（圖中實線為下鏡的新位置，虛線為原來位置；轉角已誇大，不按比例）。上鏡及入射光線不變。' % p3r,
   r'In the periscope in Figure 3, the two plane mirrors were originally parallel and each at $45^\circ$ to the tube, so a horizontal ray from object O finally leaves horizontally. Later the lower mirror becomes loose and turns clockwise through $%d^\circ$ about its centre (the solid line shows its new position, the dashed line its original position; the angle is exaggerated, not to scale). The upper mirror and the incident ray are unchanged.' % p3r,
   [P(1, 2, r'寫出光線在上鏡反射後的方向。', r'State the direction of the ray after reflection at the upper mirror.',
      r'豎直向下 \quad 1', r'Vertically downwards \quad 1', '1'),
    P(2, 3, r'求光線在下鏡的新入射角。', r'Find the new angle of incidence of the ray at the lower mirror.',
      r'鏡與豎直的角由 $45^\circ$ 變成 $%d^\circ$，法線亦轉 $%d^\circ$ \quad 1M\\ 入射角 $=45^\circ+%d^\circ=%d^\circ$ \quad 1A' % (45 - p3r, p3r, p3r, 45 + p3r),
      r'The mirror now makes $%d^\circ$ with the vertical, and the normal also turns through $%d^\circ$ \quad 1M\\ Angle of incidence $=45^\circ+%d^\circ=%d^\circ$ \quad 1A' % (45 - p3r, p3r, p3r, 45 + p3r), '1M+1A'),
    P(2, 3, r'由此求射出的光線與水平所成的角，並說明光線偏向水平之上還是之下。', r'Hence find the angle between the emerging ray and the horizontal, and state whether it is above or below the horizontal.',
      r'入射光線與反射光線夾角 $=2\times%d^\circ=%d^\circ$，射出光線與水平成 $%d^\circ-90^\circ=%d^\circ$ \quad 1M\\ 偏向水平之下 \quad 1A' % (45 + p3r, 90 + 2 * p3r, 90 + 2 * p3r, 2 * p3r),
      r'Angle between incident and reflected rays $=2\times%d^\circ=%d^\circ$, so the emerging ray makes $%d^\circ-90^\circ=%d^\circ$ with the horizontal \quad 1M\\ It is below the horizontal \quad 1A' % (45 + p3r, 90 + 2 * p3r, 90 + 2 * p3r, 2 * p3r), '1M+1A')],
   cap_zh='圖 3', cap_en='Figure 3', fig_zh=periscope('zh', low_rot=12, emerge=False), fig_en=periscope('en', low_rot=12, emerge=False))

# q4 鏡面反射與漫反射
sq(A, 1, r'圖 4 顯示一束平行光分別照在 (a) 平滑表面及 (b) 粗糙表面上的情況。',
   r'Figure 4 shows a parallel beam of light falling on (a) a smooth surface and (b) a rough surface.',
   [P(2, 2, r'寫出 (a) 及 (b) 中的反射各屬哪一種反射。', r'Name the type of reflection in (a) and in (b).',
      r'(a) 鏡面反射 \quad 1\\ (b) 漫反射 \quad 1', r'(a) specular (regular) reflection \quad 1\\ (b) diffuse reflection \quad 1', '1+1'),
    P(1, 2, r'哪一個表面能形成清晰的像？', r'Which surface can form a clear image?',
      r'(a) 平滑表面 \quad 1', r'(a), the smooth surface \quad 1', '1'),
    P(2, 3, r'課室內，坐在不同位置的學生都看得見牆上的海報。用 (b) 的反射解釋原因。', r'Students at different positions in a classroom can all see a poster on the wall. Explain this using the reflection in (b).',
      r'海報表面粗糙，發生漫反射， \quad 1\\ 光被反射到各個方向，所以每個位置都有反射光進入學生的眼睛。 \quad 1',
      r'The poster surface is rough, so diffuse reflection occurs; \quad 1\\ light is reflected in all directions, so reflected light enters the eyes of students at every position. \quad 1', '1+1')],
   cap_zh='圖 4', cap_en='Figure 4', **figs(surfaces))

# q5 粗糙表面上一個小平面
f5 = 20
sq(A, 2, r'粗糙表面可以看成由許多朝向不同的細小平面組成。圖 5 放大顯示其中一個小平面，它與水平成 $%d^\circ$。一條光線豎直向下射到這個小平面上。' % f5,
   r'A rough surface can be regarded as many tiny flat surfaces facing different directions. Figure 5 shows one of them magnified; it makes $%d^\circ$ with the horizontal. A ray travels vertically downwards onto this small surface.' % f5,
   [P(1, 2, r'求光線在這個小平面上的入射角。', r'Find the angle of incidence of the ray on this small surface.',
      r'法線與豎直成 $%d^\circ$，入射角 $=%d^\circ$ \quad 1' % (f5, f5), r'The normal makes $%d^\circ$ with the vertical, so angle of incidence $=%d^\circ$ \quad 1' % (f5, f5), '1'),
    P(2, 3, r'求反射光線與豎直所成的角。', r'Find the angle between the reflected ray and the vertical.',
      r'反射角 $=%d^\circ$ \quad 1M\\ 反射光線與豎直（入射光線）成 $2\times%d^\circ=%d^\circ$ \quad 1A' % (f5, f5, 2 * f5),
      r'Angle of reflection $=%d^\circ$ \quad 1M\\ The reflected ray makes $2\times%d^\circ=%d^\circ$ with the vertical (the incident ray) \quad 1A' % (f5, f5, 2 * f5), '1M+1A'),
    P(2, 3, r'旁邊另一條豎直光線射到一個水平的小平面上。比較兩條反射光線的方向，並由此解釋為何粗糙表面把平行光反射到不同方向。', r'Another vertical ray nearby falls on a horizontal small surface. Compare the directions of the two reflected rays, and hence explain why a rough surface reflects parallel light in different directions.',
      r'射到水平小平面的光線豎直向上反射，與第一條反射光線方向不同（相差 $%d^\circ$）。 \quad 1\\ 每條光線都遵守反射定律，但各小平面的法線方向不同，所以反射光線射向不同方向。 \quad 1' % (2 * f5),
      r'The ray on the horizontal surface is reflected vertically upwards, in a different direction from the first reflected ray (by $%d^\circ$). \quad 1\\ Every ray obeys the laws of reflection, but the normals of the small surfaces point in different directions, so the reflected rays go in different directions. \quad 1' % (2 * f5), '1+1')],
   cap_zh='圖 5', cap_en='Figure 5', **figs(facet, tilt=f5))

# q6 視力測試室
r6, p6, req6 = 3.2, 1.0, 6.0
sq(A, 2, r'圖 6 為一間視力測試室的俯視圖。房間長 %s m，視力表掛在左面的牆上，平面鏡掛在右面的牆上。病人坐着，背向視力表，眼睛在鏡前 %s m，望向鏡中視力表的像。' % (sf(r6, 2), sf(p6, 2)),
   r'Figure 6 is a top view of an eye-test room. The room is %s m long; the eye chart hangs on the left wall and a plane mirror on the right wall. The seated patient faces away from the chart with his eye %s m in front of the mirror, looking at the image of the chart in the mirror.' % (sf(r6, 2), sf(p6, 2)),
   [P(1, 2, r'視力表的像在鏡後多遠？', r'How far behind the mirror is the image of the chart?',
      r'%s m \quad 1' % sf(r6, 2), r'%s m \quad 1' % sf(r6, 2), '1'),
    P(1, 2, r'求病人的眼睛與視力表的像的距離。', r'Find the distance between the patient’s eye and the image of the chart.',
      r'$%s+%s=%s$ m \quad 1' % (sf(r6, 2), sf(p6, 2), sf(r6 + p6, 2)), r'$%s+%s=%s$ m \quad 1' % (sf(r6, 2), sf(p6, 2), sf(r6 + p6, 2)), '1'),
    P(2, 3, r'測試要求病人與視力表相距 %s m。病人的座位應向哪個方向移動多遠？' % sf(req6, 2), r'The test requires a distance of %s m between the patient and the chart. In which direction and how far should the patient’s seat be moved?' % sf(req6, 2),
      r'需要眼睛在鏡前 $%s-%s=%s$ m \quad 1M\\ 座位要移離鏡（移向視力表）$%s-%s=%s$ m \quad 1A' % (sf(req6, 2), sf(r6, 2), sf(req6 - r6, 2), sf(req6 - r6, 2), sf(p6, 2), sf(req6 - r6 - p6, 2)),
      r'The eye must be $%s-%s=%s$ m in front of the mirror \quad 1M\\ Move the seat away from the mirror (towards the chart) by $%s-%s=%s$ m \quad 1A' % (sf(req6, 2), sf(r6, 2), sf(req6 - r6, 2), sf(req6 - r6, 2), sf(p6, 2), sf(req6 - r6 - p6, 2)), '1M+1A'),
    P(1, 2, r'視力表上的字母要怎樣印？', r'How should the letters on the chart be printed?',
      r'左右倒轉（在鏡中便變回正常）。 \quad 1', r'Laterally inverted (so they appear normal in the mirror). \quad 1', '1')],
   cap_zh='圖 6', cap_en='Figure 6', **figs(eyeroom, room='%s m' % sf(r6, 2), pat='%s m' % sf(p6, 2), patx=6.0 * p6 / r6 + 0.22))

# q7 牙醫口腔鏡（方格圖）
def dentfig(L):
    t = W[L]
    b = grid(0, 0, 6, 3.5)
    b += mirror(4.0, 0.5, 4.0, 3.0, side=-1)
    b += r'\node[above,inner sep=3pt] at (4.0,3.0) {M};'
    b += r'\fill (3.0,2.5) circle (0.07); \node[above left,inner sep=2pt] at (3.0,2.5) {T};'
    b += eye(1.0, 1.0, 0, 0.8) + r'\node[below,inner sep=5pt] at (1.0,0.85) {E};'
    return T(b)


sq(A, 2, r'牙醫用一塊細小的平面口腔鏡 M 觀看牙齒背面的一點 T。圖 7 為簡化的光線圖（繪於方格上，每格代表 0.5 cm）；牙醫的眼睛在 E。',
   r'A dentist uses a small plane mouth mirror M to look at a point T on the back of a tooth. Figure 7 is a simplified diagram drawn on a grid (each square represents 0.5 cm); the dentist’s eye is at E.',
   [P(1, 2, r'T 的像 T$\,’$ 在鏡後多遠？', r'How far behind the mirror is the image T$\,’$ of T?',
      r'T 在鏡前 2 格 $=1.0$ cm，所以 T$\,’$ 在鏡後 1.0 cm。 \quad 1', r'T is 2 squares $=1.0$ cm in front of the mirror, so T$\,’$ is 1.0 cm behind it. \quad 1', '1'),
    P(2, 3, r'描述怎樣在圖上畫出由 T 經鏡反射進入眼睛 E 的光線。', r'Describe how to draw, on the figure, the ray from T that is reflected by the mirror into the eye E.',
      r'以直線連接 T$\,’$ 與 E，交鏡面於反射點（鏡後部分畫虛線）。 \quad 1\\ 由 T 畫實線到反射點，再由反射點畫實線到 E，箭咀在線中間指向 E。 \quad 1',
      r'Join T$\,’$ to E with a straight line; it meets the mirror at the point of reflection (the part behind the mirror dashed). \quad 1\\ Draw solid lines from T to this point and from this point to E, with arrows in the middle pointing towards E. \quad 1', '1+1'),
    P(2, 3, r'牙醫通常先把口腔鏡稍為加熱才放入口中。解釋原因。', r'A dentist usually warms the mouth mirror slightly before putting it into the mouth. Explain why.',
      r'口中呼出的水蒸氣遇到冷的鏡面會凝結成細小水點，鏡面變得不平滑， \quad 1\\ 光被散射到不同方向（類似漫反射），像便變得模糊。加熱可防止水點凝結。 \quad 1',
      r'Water vapour from the breath condenses into tiny droplets on a cold mirror, so the surface is no longer smooth; \quad 1\\ light is scattered in different directions (like diffuse reflection) and the image becomes blurred. Warming prevents condensation. \quad 1', '1+1')],
   cap_zh='圖 7', cap_en='Figure 7', **figs(dentfig))

# q8 倒後鏡
b8, e8, v8, t8 = 6.0, 0.50, 1.5, 2.0
sq(A, 2, r'一輛汽車停在交通燈前，車內的倒後鏡可視為一塊平面鏡。後面一輛車在倒後鏡後 %s m，司機的眼睛在倒後鏡前 %s m。' % (sf(b8, 2), sf(e8, 2)),
   r'A car is waiting at traffic lights; its rear-view mirror can be treated as a plane mirror. A car behind is %s m behind the mirror and the driver’s eye is %s m in front of the mirror.' % (sf(b8, 2), sf(e8, 2)),
   [P(1, 2, r'求後車的像與司機的眼睛的距離。', r'Find the distance between the image of the car behind and the driver’s eye.',
      r'$%s+%s=%s$ m \quad 1' % (sf(b8, 2), sf(e8, 2), sf(b8 + e8, 2)), r'$%s+%s=%s$ m \quad 1' % (sf(b8, 2), sf(e8, 2), sf(b8 + e8, 2)), '1'),
    P(2, 3, r'後車以 %s m s$^{-1}$ 的速率慢慢駛近。求 %s s 後像與司機的眼睛的距離。' % (sf(v8, 2), sf(t8, 2)), r'The car behind moves slowly closer at %s m s$^{-1}$. Find the distance between the image and the driver’s eye after %s s.' % (sf(v8, 2), sf(t8, 2)),
      r'後車與鏡的距離 $=%s-%s\times%s=%s$ m \quad 1M\\ 像與眼睛相距 $%s+%s=%s$ m \quad 1A' % (sf(b8, 2), sf(v8, 2), sf(t8, 2), sf(b8 - v8 * t8, 2), sf(b8 - v8 * t8, 2), sf(e8, 2), sf(b8 - v8 * t8 + e8, 2)),
      r'Distance of the car from the mirror $=%s-%s\times%s=%s$ m \quad 1M\\ Image to eye $=%s+%s=%s$ m \quad 1A' % (sf(b8, 2), sf(v8, 2), sf(t8, 2), sf(b8 - v8 * t8, 2), sf(b8 - v8 * t8, 2), sf(e8, 2), sf(b8 - v8 * t8 + e8, 2)), '1M+1A'),
    P(2, 3, r'後車是一輛救護車，車頭的「AMBULANCE」字樣印成左右倒轉。解釋這樣設計的原因。', r'The car behind is an ambulance, with the word “AMBULANCE” printed laterally inverted on its front. Explain the reason for this design.',
      r'平面鏡（倒後鏡）的像左右倒轉， \quad 1\\ 倒轉的字樣在鏡中再倒轉一次，前面的司機便看見正常的字，知道要讓路。 \quad 1',
      r'The image in a plane (rear-view) mirror is laterally inverted; \quad 1\\ the inverted word is inverted again, so the driver in front reads it normally and knows to give way. \quad 1', '1+1')])

# q9 讀稿機
tp_a = 45
assert 2 * tp_a == 90
sq(A, 2, r'圖 8 顯示電視台讀稿機的側視圖。一塊薄玻璃片與水平成 $45^\circ$，放在攝影機鏡頭前；顯示屏平放在玻璃片下方，屏幕向上。主持人從玻璃片中看見顯示屏上文字的像，攝影機則透過玻璃片拍攝主持人。玻璃片反射射到它上面的部分光，其餘的光穿過玻璃片；它的反射可當作一塊平面鏡的反射。',
   r'Figure 8 shows a side view of a teleprompter in a TV studio. A thin glass plate at $45^\circ$ to the horizontal is placed in front of the camera lens; a monitor lies flat below the plate with its screen facing up. The presenter sees the image of the text on the monitor in the glass plate, while the camera films the presenter through the plate. The glass plate reflects part of the light falling on it and lets the rest pass through; its reflection can be treated as that of a plane mirror.',
   [P(1, 2, r'主持人看見的文字的像是實像還是虛像？', r'Is the image of the text seen by the presenter real or virtual?',
      r'虛像（反射光線只是看來由玻璃片後的像發出）。 \quad 1', r'Virtual (the reflected rays only appear to come from the image behind the plate). \quad 1', '1'),
    P(2, 3, r'顯示屏與玻璃片中心相距 0.25 m。主持人看見文字的像在玻璃片後多遠？說明理由。', r'The monitor is 0.25 m from the centre of the glass plate. How far behind the plate does the presenter see the image of the text? Give a reason.',
      r'0.25 m \quad 1\\ 平面鏡的像距等於物距。 \quad 1', r'0.25 m \quad 1\\ For a plane mirror the image distance equals the object distance. \quad 1', '1+1'),
    P(2, 3, r'顯示屏是水平放置的，但主持人看見文字的像是豎直的，正對着他。解釋原因。', r'The monitor lies horizontally, but the presenter sees the image of the text standing vertically, facing him. Explain why.',
      r'像與物體對玻璃片（鏡面）對稱。 \quad 1\\ 玻璃片與水平成 $%d^\circ$，水平的顯示屏與玻璃片成 $%d^\circ$，它的像在玻璃片另一邊亦與玻璃片成 $%d^\circ$，即與水平成 $%d^\circ$（豎直）。 \quad 1' % (tp_a, tp_a, tp_a, 2 * tp_a),
      r'The image and the object are symmetrical about the glass plate (mirror). \quad 1\\ The plate is at $%d^\circ$ to the horizontal, so the horizontal monitor makes $%d^\circ$ with the plate; its image on the other side also makes $%d^\circ$ with the plate, i.e. $%d^\circ$ to the horizontal (vertical). \quad 1' % (tp_a, tp_a, tp_a, 2 * tp_a), '1+1'),
    P(1, 2, r'為何攝影機仍可拍攝到主持人？', r'Why can the camera still film the presenter?',
      r'玻璃片只反射一部分光，大部分來自主持人的光可以穿過玻璃片到達攝影機。 \quad 1', r'The plate reflects only part of the light; most of the light from the presenter passes through the plate to the camera. \quad 1', '1')],
   cap_zh='圖 8', cap_en='Figure 8', **figs(teleprompter))

# q10 佩珀爾幻象
a10 = 2.0
sq(A, 3, r'圖 9 為一個「佩珀爾幻象」舞台效果的俯視圖。一塊大玻璃片與觀眾視線成 $45^\circ$。演員 A 站在觀眾看不見的側台，與玻璃片相距 %s m。觀眾透過玻璃片看見台上出現演員的「幽靈」。玻璃片反射射到它上面的部分光，其餘的光穿過玻璃片；它的反射可當作一塊平面鏡的反射。' % sf(a10, 2),
   r'Figure 9 is a top view of a “Pepper’s ghost” stage effect. A large glass plate is at $45^\circ$ to the audience’s line of sight. Actor A stands in the wings, out of the audience’s view, %s m from the glass plate. Through the plate the audience sees a “ghost” of the actor on the stage. The glass plate reflects part of the light falling on it and lets the rest pass through; its reflection can be treated as that of a plane mirror.' % sf(a10, 2),
   [P(1, 2, r'「幽靈」出現在 P 還是 Q？', r'Does the “ghost” appear at P or at Q?',
      r'Q（玻璃片後 %s m） \quad 1' % sf(a10, 2), r'Q (%s m behind the plate) \quad 1' % sf(a10, 2), '1'),
    P(2, 3, r'解釋為何觀眾看見的「幽靈」是虛像。', r'Explain why the “ghost” seen by the audience is a virtual image.',
      r'由演員發出的光經玻璃片反射後，只是看來由 Q 發出， \quad 1\\ 並沒有光真正到達 Q（不能投射在屏幕上），所以是虛像。 \quad 1',
      r'Light from the actor reflected by the plate only appears to come from Q; \quad 1\\ no light actually reaches Q (it cannot be caught on a screen), so it is a virtual image. \quad 1', '1+1'),
    P(2, 3, r'導演想「幽靈」看來慢慢走遠離觀眾。演員應怎樣移動？', r'The director wants the “ghost” to appear to walk slowly away from the audience. How should the actor move?',
      r'演員要移離玻璃片（增加物距）， \quad 1\\ 因像距等於物距，像便在玻璃片後愈來愈遠。 \quad 1',
      r'The actor should move away from the glass plate (increasing the object distance), \quad 1\\ since the image distance equals the object distance, the image moves farther behind the plate. \quad 1', '1+1'),
    P(1, 2, r'為了令「幽靈」清楚，演員身上應照強光還是保持黑暗？', r'To make the “ghost” clear, should the actor be brightly lit or kept dark?',
      r'照強光（玻璃只反射小部分光，像才夠亮）。 \quad 1', r'Brightly lit (the glass reflects only a small fraction of the light, so the image must be bright enough). \quad 1', '1')],
   cap_zh='圖 9', cap_en='Figure 9', **figs(pepper, a='%s m' % sf(a10, 2)))

# q11 咖啡店的鏡
d11, p11, v11 = 5.0, 2.0, 0.50
sq(A, 2, r'一間咖啡店的一面牆裝了一塊大平面鏡。對面的牆與鏡相距 %s m。一名顧客站在鏡前 %s m。' % (sf(d11, 2), sf(p11, 2)),
   r'A café has a large plane mirror on one wall. The opposite wall is %s m from the mirror. A customer stands %s m in front of the mirror.' % (sf(d11, 2), sf(p11, 2)),
   [P(1, 2, r'求顧客與對面牆的像的距離。', r'Find the distance between the customer and the image of the opposite wall.',
      r'$%s+%s=%s$ m \quad 1' % (sf(d11, 2), sf(p11, 2), sf(d11 + p11, 2)), r'$%s+%s=%s$ m \quad 1' % (sf(d11, 2), sf(p11, 2), sf(d11 + p11, 2)), '1'),
    P(2, 3, r'顧客以 %s m s$^{-1}$ 的速率走向鏡。相對於顧客，他自己的像以多大的速率移近？' % sf(v11, 2), r'The customer walks towards the mirror at %s m s$^{-1}$. At what speed does his own image approach him, relative to him?' % sf(v11, 2),
      r'像以 %s m s$^{-1}$ 移向鏡，方向與顧客相反 \quad 1M\\ 相對速率 $=2\times%s=%s$ m s$^{-1}$ \quad 1A' % (sf(v11, 2), sf(v11, 2), sf(2 * v11, 2)),
      r'The image moves towards the mirror at %s m s$^{-1}$, opposite to the customer \quad 1M\\ Relative speed $=2\times%s=%s$ m s$^{-1}$ \quad 1A' % (sf(v11, 2), sf(v11, 2), sf(2 * v11, 2)), '1M+1A'),
    P(1, 2, r'解釋為何裝了鏡後咖啡店看來大了一倍。', r'Explain why the café looks twice as large with the mirror.',
      r'整間店在鏡後形成等大的像，像與鏡的距離等於店舖的深度，所以看來店舖延伸到鏡後同樣深的地方。 \quad 1',
      r'The whole shop forms a same-size image behind the mirror, as far behind as the shop is deep, so the shop appears to extend the same depth behind the mirror. \quad 1', '1')])

# q12 陽光照在地上的鏡
a12 = 35
sq(A, 1, r'一塊平面鏡平放在地上。陽光與鏡面成 $%d^\circ$ 射到鏡上，反射到粗糙的白色天花板上形成一個光斑（圖 10）。' % a12,
   r'A plane mirror lies flat on the floor. Sunlight falls on it at $%d^\circ$ to the mirror surface and is reflected onto the rough white ceiling, forming a patch of light (Figure 10).' % a12,
   [P(1, 2, r'求入射角。', r'Find the angle of incidence.',
      r'$90^\circ-%d^\circ=%d^\circ$ \quad 1' % (a12, 90 - a12), r'$90^\circ-%d^\circ=%d^\circ$ \quad 1' % (a12, 90 - a12), '1'),
    P(1, 2, r'求入射光線與反射光線的夾角。', r'Find the angle between the incident and reflected rays.',
      r'$2\times%d^\circ=%d^\circ$ \quad 1' % (90 - a12, 2 * (90 - a12)), r'$2\times%d^\circ=%d^\circ$ \quad 1' % (90 - a12, 2 * (90 - a12)), '1'),
    P(2, 3, r'房間內任何位置的人都看得見天花板上的光斑，但只有站在某些位置的人才會看見鏡中太陽刺眼的像。解釋這個分別。', r'People anywhere in the room can see the patch on the ceiling, but only people at certain positions see a dazzling image of the Sun in the mirror. Explain the difference.',
      r'天花板粗糙，發生漫反射，光斑的光射向各個方向，各處都有光進入眼睛。 \quad 1\\ 鏡面平滑，發生鏡面反射，反射光只沿一個方向，只有眼睛在反射光的路徑上才看見太陽的像。 \quad 1',
      r'The ceiling is rough and gives diffuse reflection, so light from the patch goes in all directions and reaches eyes everywhere. \quad 1\\ The mirror is smooth and gives specular reflection in one direction only, so only an eye in the path of the reflected light sees the Sun’s image. \quad 1', '1+1')],
   cap_zh='圖 10', cap_en='Figure 10', **figs(sunfloor, ang=a12, lab=r'$%d^\circ$' % a12))

# q13 湖面倒影
H13, h13, D13 = 6.0, 1.6, 15.2
x13 = D13 * h13 / (H13 + h13)
sq(A, 3, r'晚上，一名觀察者在平靜的湖邊看見對岸路燈 L 的倒影。L 在水面上 %s m，觀察者的眼睛 E 在水面上 %s m，兩者的水平距離是 %s m（圖 11，不按比例）。' % (sf(H13, 2), sf(h13, 2), sf(D13, 3)),
   r'At night, an observer at the edge of a calm lake sees the reflection of a lamp L on the opposite bank. L is %s m above the water, the observer’s eye E is %s m above the water and their horizontal distance apart is %s m (Figure 11, not to scale).' % (sf(H13, 2), sf(h13, 2), sf(D13, 3)),
   [P(1, 2, r'L 的像在哪裏？', r'Where is the image of L?',
      r'在 L 正下方、水面下 %s m。 \quad 1' % sf(H13, 2), r'Directly below L, %s m below the water surface. \quad 1' % sf(H13, 2), '1'),
    P(3, 4, r'求由 L 發出、經水面反射進入眼睛的光線的反射點與觀察者的水平距離。', r'Find the horizontal distance from the observer to the point where the ray from L is reflected into the eye.',
      r'反射點在 E 與 L 的像的連線上 \quad 1M\\ 相似三角形：$\dfrac{x}{%s}=\dfrac{%s}{%s+%s}$ \quad 1M\\ $x=%s$ m \quad 1A' % (sf(D13, 3), sf(h13, 2), sf(h13, 2), sf(H13, 2), sf(x13, 2)),
      r'The reflection point lies on the line joining E to the image of L \quad 1M\\ Similar triangles: $\dfrac{x}{%s}=\dfrac{%s}{%s+%s}$ \quad 1M\\ $x=%s$ m \quad 1A' % (sf(D13, 3), sf(h13, 2), sf(h13, 2), sf(H13, 2), sf(x13, 2)), '1M+1M+1A'),
    P(2, 3, r'起風時，觀察者看見倒影變成水面上一條長長的、閃爍的光帶。解釋這現象。', r'When the wind blows, the observer sees the reflection become a long, flickering streak of light on the water. Explain this.',
      r'水面有波浪，不再平滑，各處法線方向不斷改變， \quad 1\\ 水面上許多不同位置都有光被反射進入眼睛（而不只是一個反射點），所以看見一條光帶，並因波浪移動而閃爍。 \quad 1',
      r'The waves make the surface uneven, with normals pointing in constantly changing directions; \quad 1\\ light is reflected into the eye from many points on the water (not just one), giving a streak that flickers as the waves move. \quad 1', '1+1')],
   cap_zh='圖 11', cap_en='Figure 11', **figs(lake, H='%s m' % sf(H13, 2), h='%s m' % sf(h13, 2), D='%s m' % sf(D13, 3)))

# q14 理髮店：看後腦
D14, hd14, a14 = 1.0, 0.20, 0.30
I1 = 2 * a14  # 後腦的像在後腦後 0.60 m
d_front = D14 + hd14 + I1
d_eye = D14 + d_front
sq(A, 3, r'理髮師在顧客後面拿着一塊手鏡，讓顧客從牆上的鏡中看見自己的後腦。圖 12 為俯視圖：顧客的眼睛在牆上的鏡前 %s m，後腦在眼睛後 %s m，手鏡在後腦後 %s m。兩塊鏡互相平行。' % (sf(D14, 2), sf(hd14, 2), sf(a14, 2)),
   r'A barber holds a hand mirror behind a customer so that the customer can see the back of his head in the wall mirror. Figure 12 is a top view: the customer’s eyes are %s m in front of the wall mirror, the back of his head is %s m behind his eyes, and the hand mirror is %s m behind the back of his head. The two mirrors are parallel.' % (sf(D14, 2), sf(hd14, 2), sf(a14, 2)),
   [P(1, 2, r'手鏡把後腦成像。這個像在後腦後多遠？', r'The hand mirror forms an image of the back of the head. How far behind the back of the head is this image?',
      r'$2\times%s=%s$ m \quad 1' % (sf(a14, 2), sf(I1, 2)), r'$2\times%s=%s$ m \quad 1' % (sf(a14, 2), sf(I1, 2)), '1'),
    P(3, 4, r'顧客在牆上的鏡中看見的後腦的像，是手鏡所成的像再被牆上的鏡反射而成。求這個最後的像與顧客的眼睛的距離。', r'The image of the back of the head seen in the wall mirror is the image formed by the hand mirror, reflected again by the wall mirror. Find the distance between this final image and the customer’s eyes.',
      r'手鏡的像與牆上的鏡相距 $%s+%s+%s=%s$ m \quad 1M\\ 最後的像在牆上的鏡後 %s m \quad 1M\\ 與眼睛相距 $%s+%s=%s$ m \quad 1A' % (sf(D14, 2), sf(hd14, 2), sf(I1, 2), sf(d_front, 2), sf(d_front, 2), sf(D14, 2), sf(d_front, 2), sf(d_eye, 2)),
      r'The hand-mirror image is $%s+%s+%s=%s$ m from the wall mirror \quad 1M\\ The final image is %s m behind the wall mirror \quad 1M\\ Distance from the eyes $=%s+%s=%s$ m \quad 1A' % (sf(D14, 2), sf(hd14, 2), sf(I1, 2), sf(d_front, 2), sf(d_front, 2), sf(D14, 2), sf(d_front, 2), sf(d_eye, 2)), '1M+1M+1A'),
    P(1, 2, r'最後看見的後腦的像有沒有左右倒轉？說明理由。', r'Is the final image of the back of the head laterally inverted? Give a reason.',
      r'沒有；光線被兩塊鏡各反射一次，兩次左右倒轉互相抵消。 \quad 1', r'No; the light is reflected once by each mirror, and the two lateral inversions cancel. \quad 1', '1')],
   cap_zh='圖 12', cap_en='Figure 12', **figs(barber, a='%s m' % sf(a14, 2), hd='%s m' % sf(hd14, 2), D='%s m' % sf(D14, 2)))

# q15 激光照鏡與白卡（數據表）
sq(A, 2, r'在漆黑的實驗室內，一名學生把激光筆分別射向一塊平面鏡及一塊白色卡紙，入射角都是 $30^\circ$。他再站在三個不同位置觀察，結果記錄如下。',
   r'In a dark laboratory, a student points a laser pointer at a plane mirror and at a white card in turn, with an angle of incidence of $30^\circ$ each time. He then observes from three different positions and records the results below.',
   [P(2, 3, r'解釋為何在任何位置都看見白色卡紙上的光點。', r'Explain why the spot on the white card is seen from every position.',
      r'卡紙表面粗糙，發生漫反射， \quad 1\\ 光被反射到各個方向，每個位置都有光進入眼睛。 \quad 1',
      r'The card surface is rough, giving diffuse reflection; \quad 1\\ light is reflected in all directions, so some enters the eye at every position. \quad 1', '1+1'),
    P(2, 3, r'解釋為何只有在位置 Y 才看見平面鏡上的光點，並寫出由 Y 望向光點的方向與鏡的法線所成的角。', r'Explain why the spot on the plane mirror is seen only from position Y, and state the angle between the normal to the mirror and the direction from Y to the spot.',
      r'平面鏡發生鏡面反射，反射光只沿一個方向射出，只有 Y 在反射光的路徑上。 \quad 1\\ $30^\circ$（等於反射角） \quad 1',
      r'The mirror gives specular reflection, so the reflected light travels in one direction only, and only Y is in its path. \quad 1\\ $30^\circ$ (equal to the angle of reflection) \quad 1', '1+1'),
    P(1, 2, r'寫出一項做這個實驗時應採取的安全措施。', r'State one safety precaution for this experiment.',
      r'不要讓激光或其反射光直接射入眼睛。 \quad 1', r'Never let the laser beam or its reflection enter anyone’s eyes directly. \quad 1', '1')],
   fig_zh=tab([[r'\textbf{位置}', r'\textbf{平面鏡上的光點}', r'\textbf{白卡紙上的光點}'], ['X', '看不見', '看見'], ['Y', '看見（很刺眼）', '看見'], ['Z', '看不見', '看見']], '|c|c|c|'),
   fig_en=tab([[r'\textbf{Position}', r'\textbf{Spot on mirror}', r'\textbf{Spot on white card}'], ['X', 'not seen', 'seen'], ['Y', 'seen (dazzling)', 'seen'], ['Z', 'not seen', 'seen']], '|c|c|c|'))

# q16 商店防盜鏡（方格）
def shopfig(L):
    t = W[L]
    b = grid(0, 0, 6, 4, s=1.0)
    b += mirror(0.0, 4.0, 6.0, 4.0, side=1)
    b += r'\node[right,inner sep=3pt] at (6.0,4.0) {M};'
    b += r'\fill[gray!55] (2.5,0.5) rectangle (3.5,2.5); \node[below,inner sep=2pt,font=\footnotesize] at (3.0,0.5) {%s};' % t['shelf']
    b += r'\fill (5.0,1.0) circle (0.07); \node[right,inner sep=2pt] at (5.0,1.0) {C};'
    b += eye(1.0, 1.0, 90, 0.7) + r'\node[left,inner sep=5pt] at (0.85,1.0) {G};'
    return T(b)


sq(A, 2, r'圖 13 為一間便利店的俯視圖（繪於方格上，每格代表 1 m）。店的後牆上裝了一塊平面鏡 M。保安員的眼睛在 G，一名顧客站在 C，一個高貨架擋住了 G 直接望向 C 的視線。',
   r'Figure 13 is a top view of a convenience store drawn on a grid (each square represents 1 m). A plane mirror M is fixed on the back wall. The security guard’s eye is at G and a customer stands at C; a tall shelf blocks the direct line of sight from G to C.',
   [P(1, 2, r'C 的像 C$\,’$ 在哪裏？以 C 為參考點描述。', r'Where is the image C$\,’$ of C? Describe its position relative to C.',
      r'C 在鏡前 3 m，C$\,’$ 在鏡後 3 m，C 與 C$\,’$ 的連線垂直於鏡（兩者相距 6 m）。 \quad 1', r'C is 3 m in front of the mirror, so C$\,’$ is 3 m behind it, with CC$\,’$ perpendicular to the mirror (6 m apart). \quad 1', '1'),
    P(2, 3, r'保安員能否在鏡中看見顧客？用光線的路徑解釋。', r'Can the guard see the customer in the mirror? Explain using the path of the light.',
      r'能。 \quad 1\\ 由 C 發出的光射向鏡上 G 與 C$\,’$ 連線和鏡的交點，反射後進入 G；這條路徑不經過貨架。 \quad 1',
      r'Yes. \quad 1\\ Light from C travels to the point where the line GC$\,’$ meets the mirror and is reflected into G; this path passes beyond the shelf (does not cross it). \quad 1', '1+1'),
    P(1, 2, r'若顧客也望向鏡，他能否看見保安員？說明理由。', r'If the customer also looks at the mirror, can he see the guard? Give a reason.',
      r'能；光的路徑可逆，由 G 發出的光可沿同一路徑反方向進入 C。 \quad 1', r'Yes; light paths are reversible, so light from G can travel the same path in reverse into C. \quad 1', '1')],
   cap_zh='圖 13', cap_en='Figure 13', **figs(shopfig))

# q17 潛望鏡設計：越過圍牆
Hw17, he17, top17 = 2.2, 1.5, 0.20
sep17 = Hw17 + top17 - he17
sq(A, 2, r'一名學生站在一幅高 %s m 的圍牆後，眼睛離地 %s m（圖 14）。他要用兩塊平面鏡製作一個潛望鏡，越過圍牆觀看牆外的情況。' % (sf(Hw17, 2), sf(he17, 2)),
   r'A student stands behind a wall %s m high; his eye is %s m above the ground (Figure 14). He wants to build a periscope with two plane mirrors to see over the wall.' % (sf(Hw17, 2), sf(he17, 2)),
   [P(1, 2, r'每塊平面鏡應與鏡筒（豎直）成多少度？', r'At what angle to the (vertical) tube should each mirror be fixed?',
      r'$45^\circ$ \quad 1', r'$45^\circ$ \quad 1', '1'),
    P(2, 3, r'下鏡的中心與他的眼睛同高，上鏡的中心要比牆頂高 %s m。求兩鏡中心的距離。' % sf(top17, 2), r'The centre of the lower mirror is at eye level and the centre of the upper mirror must be %s m above the top of the wall. Find the distance between the centres of the mirrors.' % sf(top17, 2),
      r'上鏡中心離地 $%s+%s=%s$ m \quad 1M\\ 兩鏡相距 $%s-%s=%s$ m \quad 1A' % (sf(Hw17, 2), sf(top17, 2), sf(Hw17 + top17, 2), sf(Hw17 + top17, 2), sf(he17, 2), sf(sep17, 2)),
      r'Upper mirror centre is $%s+%s=%s$ m above the ground \quad 1M\\ Separation $=%s-%s=%s$ m \quad 1A' % (sf(Hw17, 2), sf(top17, 2), sf(Hw17 + top17, 2), sf(Hw17 + top17, 2), sf(he17, 2), sf(sep17, 2)), '1M+1A'),
    P(2, 3, r'另一名學生把兩塊鏡都裝成與鏡筒成 $30^\circ$（仍互相平行）。由牆外水平射入的光線會怎樣？', r'Another student fixes both mirrors at $30^\circ$ to the tube (still parallel). What happens to a horizontal ray entering from beyond the wall?',
      r'水平光線與上鏡鏡面成 $60^\circ$，入射角變為 $30^\circ$；反射光線與入射光線只成 $60^\circ$，即與豎直的鏡筒成 $30^\circ$，不再沿鏡筒豎直向下（會射到鏡筒壁上）， \quad 1\\ 所以光線不能經下鏡水平射入眼睛，看不見牆外的物體（或只能看見歪斜的景物）。 \quad 1',
      r'The horizontal ray makes $60^\circ$ with the upper mirror, so the angle of incidence becomes $30^\circ$; the reflected ray makes only $60^\circ$ with the incident ray, i.e. $30^\circ$ with the vertical tube, so it no longer travels vertically down the tube (it hits the tube wall); \quad 1\\ the light cannot reach the eye horizontally via the lower mirror, so objects beyond the wall are not seen properly. \quad 1', '1+1')],
   cap_zh='圖 14', cap_en='Figure 14', **figs(periwall, Hw='%s m' % sf(Hw17, 2), he='%s m' % sf(he17, 2)))

# q18 無限鏡
d18, a18 = 5.0, 1.5
img18 = [a18, 2 * d18 - a18, 2 * d18 + a18]  # 後鏡後的像：1.5, 8.5, 11.5
sq(A, 3, r'圖 15 顯示一件「無限鏡」擺設的側視圖。後鏡是普通平面鏡，前鏡是半透明的平面鏡（反射部分光、讓部分光穿過），兩鏡平行，相距 %s cm。一粒細小的 LED 放在後鏡前 %s cm。觀察者在前鏡外，看見後鏡後面有一連串 LED 的像。' % (sf(d18, 2), sf(a18, 2)),
   r'Figure 15 shows a side view of an “infinity mirror” ornament. The back mirror is an ordinary plane mirror and the front mirror is partially transparent (it reflects some light and lets some through). The mirrors are parallel and %s cm apart. A small LED is %s cm in front of the back mirror. The observer, outside the front mirror, sees a row of images of the LED behind the back mirror.' % (sf(d18, 2), sf(a18, 2)),
   [P(1, 2, r'最接近後鏡的像在後鏡後多遠？', r'How far behind the back mirror is the image nearest to it?',
      r'%s cm \quad 1' % sf(a18, 2), r'%s cm \quad 1' % sf(a18, 2), '1'),
    P(2, 3, r'LED 在前鏡中的像再被後鏡反射，形成第二個像。求第二個像在後鏡後多遠。', r'The image of the LED in the front mirror is reflected again by the back mirror, forming a second image. Find how far behind the back mirror the second image is.',
      r'LED 在前鏡前 $%s-%s=%s$ cm，前鏡的像在前鏡後 %s cm，即在後鏡前 $%s+%s=%s$ cm \quad 1M\\ 第二個像在後鏡後 %s cm \quad 1A' % (sf(d18, 2), sf(a18, 2), sf(d18 - a18, 2), sf(d18 - a18, 2), sf(d18, 2), sf(d18 - a18, 2), sf(2 * d18 - a18, 2), sf(2 * d18 - a18, 2)),
      r'The LED is $%s-%s=%s$ cm from the front mirror, so its image is %s cm behind the front mirror, i.e. $%s+%s=%s$ cm in front of the back mirror \quad 1M\\ The second image is %s cm behind the back mirror \quad 1A' % (sf(d18, 2), sf(a18, 2), sf(d18 - a18, 2), sf(d18 - a18, 2), sf(d18, 2), sf(d18 - a18, 2), sf(2 * d18 - a18, 2), sf(2 * d18 - a18, 2)), '1M+1A'),
    P(2, 3, r'愈遠的像愈暗。解釋原因。', r'The farther images are dimmer. Explain why.',
      r'愈遠的像由經過愈多次反射的光形成， \quad 1\\ 每次在半透明前鏡反射時都有部分光穿出（被吸收），所以光愈來愈弱。 \quad 1',
      r'Farther images are formed by light that has been reflected more times; \quad 1\\ at each reflection at the partially transparent front mirror some light passes out (or is absorbed), so the light becomes weaker. \quad 1', '1+1')],
   cap_zh='圖 15', cap_en='Figure 15', **figs(infinity, d='%s cm' % sf(d18, 2), a='%s cm' % sf(a18, 2), frac=a18 / d18))

# q19 手機屏幕：光面與啞面
sq(A, 2, r'一名學生比較兩款手機屏幕保護貼：光面保護貼表面非常平滑；啞面保護貼表面有許多微細的凹凸。',
   r'A student compares two kinds of phone screen protector: a glossy protector has a very smooth surface; a matt protector has many tiny bumps on its surface.',
   [P(2, 3, r'在室內用光面保護貼時，學生常在屏幕上看見天花燈的清晰影像。解釋原因。', r'With the glossy protector indoors, the student often sees a clear image of the ceiling lamp on the screen. Explain why.',
      r'光面表面平滑，發生鏡面反射， \quad 1\\ 來自燈的反射光線看來由同一點發出（如平面鏡），形成清晰的像。 \quad 1',
      r'The glossy surface is smooth and gives specular reflection; \quad 1\\ the reflected rays from the lamp appear to come from one point (as with a plane mirror), forming a clear image. \quad 1', '1+1'),
    P(2, 3, r'解釋為何啞面保護貼可以減少這種反光。', r'Explain why the matt protector reduces this glare.',
      r'啞面表面粗糙，發生漫反射， \quad 1\\ 燈光被反射到各個方向，不會集中射入眼睛，也不形成清晰的像。 \quad 1',
      r'The matt surface is rough and gives diffuse reflection; \quad 1\\ the lamp light is reflected in all directions, so it is not concentrated into the eye and no clear image is formed. \quad 1', '1+1'),
    P(1, 2, r'在啞面保護貼上，每條光線是否仍遵守反射定律？', r'On the matt protector, does each ray still obey the laws of reflection?',
      r'是（只是各處法線方向不同）。 \quad 1', r'Yes (only the normals at different points differ). \quad 1', '1')])

# q20 舞蹈室
w20, t20 = 3.0, 5.0
sq(A, 1, r'一間舞蹈室的一面牆全是平面鏡。一名學生站在鏡前 %s m，老師站在她後面，與鏡相距 %s m。' % (sf(w20, 2), sf(t20, 2)),
   r'One wall of a dance studio is entirely a plane mirror. A student stands %s m in front of the mirror; her teacher stands behind her, %s m from the mirror.' % (sf(w20, 2), sf(t20, 2)),
   [P(1, 2, r'學生與她自己的像相距多遠？', r'How far is the student from her own image?',
      r'$2\times%s=%s$ m \quad 1' % (sf(w20, 2), sf(2 * w20, 2)), r'$2\times%s=%s$ m \quad 1' % (sf(w20, 2), sf(2 * w20, 2)), '1'),
    P(1, 2, r'學生與老師的像相距多遠？', r'How far is the student from the teacher’s image?',
      r'$%s+%s=%s$ m \quad 1' % (sf(w20, 2), sf(t20, 2), sf(w20 + t20, 2)), r'$%s+%s=%s$ m \quad 1' % (sf(w20, 2), sf(t20, 2), sf(w20 + t20, 2)), '1'),
    P(1, 2, r'學生舉起左手。鏡中的像看來舉起哪一隻手？', r'The student raises her left hand. Which hand does her image appear to raise?',
      r'右手（像左右倒轉）。 \quad 1', r'The right hand (the image is laterally inverted). \quad 1', '1')])


# =====================================================================
#                          應用：S（13 題）
# =====================================================================
u1c, u1e = 2.9, 2.1
S(A, 1, 2, 3, r'診所的視力表掛在病人身後的牆上，與對面牆上的平面鏡相距 %s m。病人的眼睛在鏡前 %s m，望向鏡中視力表的像。求病人的眼睛與視力表的像的距離。' % (sf(u1c, 2), sf(u1e, 2)),
  r'In a clinic, an eye chart on the wall behind the patient is %s m from a plane mirror on the opposite wall. The patient’s eye is %s m in front of the mirror, looking at the image of the chart. Find the distance between the patient’s eye and the image of the chart.' % (sf(u1c, 2), sf(u1e, 2)),
  r'視力表的像在鏡後 %s m \quad 1M\\ 距離 $=%s+%s=%s$ m \quad 1A' % (sf(u1c, 2), sf(u1c, 2), sf(u1e, 2), sf(u1c + u1e, 2)),
  r'The image of the chart is %s m behind the mirror \quad 1M\\ Distance $=%s+%s=%s$ m \quad 1A' % (sf(u1c, 2), sf(u1c, 2), sf(u1e, 2), sf(u1c + u1e, 2)))

u2 = 1.2
S(A, 1, 2, 2, r'牙醫的平面口腔鏡放在一顆牙齒背面 %s cm 處。求牙齒背面與它的像的距離。' % sf(u2, 2),
  r'A dentist’s plane mouth mirror is %s cm from the back of a tooth. Find the distance between the back of the tooth and its image.' % sf(u2, 2),
  r'像在鏡後 %s cm \quad 1M\\ 距離 $=2\times%s=%s$ cm \quad 1A' % (sf(u2, 2), sf(u2, 2), sf(2 * u2, 2)),
  r'The image is %s cm behind the mirror \quad 1M\\ Distance $=2\times%s=%s$ cm \quad 1A' % (sf(u2, 2), sf(u2, 2), sf(2 * u2, 2)))

u3d, u3h, u3e = 8.5, 1.20, 0.06
S(A, 2, 2, 3, r'一艘潛艇的潛望鏡中，兩塊平行的平面鏡相距 %s m。一艘船在上鏡前 %s m（水平距離），觀察者的眼睛在下鏡前 %s m。求觀察者所見的船的像與他的眼睛的距離。' % (sf(u3h, 3), sf(u3d, 2), sf(u3e, 1)),
  r'In a submarine periscope, the two parallel plane mirrors are %s m apart. A ship is %s m (horizontally) in front of the upper mirror and the observer’s eye is %s m in front of the lower mirror. Find the distance between the image of the ship and the observer’s eye.' % (sf(u3h, 3), sf(u3d, 2), sf(u3e, 1)),
  r'像距 $=$ 光線所走的總路程 $=%s+%s+%s$ \quad 1M\\ $=%s$ m \quad 1A' % (sf(u3d, 2), sf(u3h, 3), sf(u3e, 1), dp(u3d + u3h + u3e, 2)),
  r'Image distance $=$ total path of the light $=%s+%s+%s$ \quad 1M\\ $=%s$ m \quad 1A' % (sf(u3d, 2), sf(u3h, 3), sf(u3e, 1), dp(u3d + u3h + u3e, 2)))

u4r, u4q = 3.4, 6.0
S(A, 2, 2, 3, r'視力測試要求病人與視力表相距 %s m。診所房間長 %s m，視力表掛在一面牆上，平面鏡掛在對面的牆上。病人望向鏡中視力表的像，他的眼睛應在鏡前多遠？' % (sf(u4q, 2), sf(u4r, 2)),
  r'An eye test requires the patient to be %s m from the chart. The clinic room is %s m long, with the chart on one wall and a plane mirror on the opposite wall. The patient looks at the image of the chart in the mirror. How far in front of the mirror should his eye be?' % (sf(u4q, 2), sf(u4r, 2)),
  r'像在鏡後 %s m；$x+%s=%s$ \quad 1M\\ $x=%s$ m \quad 1A' % (sf(u4r, 2), sf(u4r, 2), sf(u4q, 2), sf(u4q - u4r, 2)),
  r'Image is %s m behind the mirror; $x+%s=%s$ \quad 1M\\ $x=%s$ m \quad 1A' % (sf(u4r, 2), sf(u4r, 2), sf(u4q, 2), sf(u4q - u4r, 2)))

u5 = 32
S(A, 1, 2, 3, r'一名學生用平面鏡把陽光反射到課室的天花板上。陽光與鏡面成 $%d^\circ$。求入射光線與反射光線的夾角。' % u5,
  r'A student uses a plane mirror to reflect sunlight onto the classroom ceiling. The sunlight makes $%d^\circ$ with the mirror surface. Find the angle between the incident and reflected rays.' % u5,
  r'入射角 $=90^\circ-%d^\circ=%d^\circ$ \quad 1M\\ 夾角 $=2\times%d^\circ=%d^\circ$ \quad 1A' % (u5, 90 - u5, 90 - u5, 2 * (90 - u5)),
  r'Angle of incidence $=90^\circ-%d^\circ=%d^\circ$ \quad 1M\\ Angle between rays $=2\times%d^\circ=%d^\circ$ \quad 1A' % (u5, 90 - u5, 90 - u5, 2 * (90 - u5)))

u6I, u6v, u6t = 18.5, 3.0, 4.0
S(A, 2, 2, 3, r'一名司機在平面倒後鏡中看見後車的像，像與他的眼睛相距 %s m。後車以 %s m s$^{-1}$ 的速率（相對於前車）駛近。求 %s s 後像與他的眼睛的距離。' % (sf(u6I, 3), sf(u6v, 2), sf(u6t, 2)),
  r'A driver sees the image of the car behind in a plane rear-view mirror, %s m from his eye. The car behind approaches at %s m s$^{-1}$ (relative to the front car). Find the distance between the image and his eye after %s s.' % (sf(u6I, 3), sf(u6v, 2), sf(u6t, 2)),
  r'鏡和司機一起移動，像以 %s m s$^{-1}$ 移近司機 \quad 1M\\ 距離 $=%s-%s\times%s=%s$ m \quad 1A' % (sf(u6v, 2), sf(u6I, 3), sf(u6v, 2), sf(u6t, 2), sf(u6I - u6v * u6t, 2)),
  r'The mirror moves with the driver, so the image approaches him at %s m s$^{-1}$ \quad 1M\\ Distance $=%s-%s\times%s=%s$ m \quad 1A' % (sf(u6v, 2), sf(u6I, 3), sf(u6v, 2), sf(u6t, 2), sf(u6I - u6v * u6t, 2)))

u7w, u7a = 2.0, 50
u7s = 2 * u7w / math.tan(math.radians(u7a))
S(A, 3, 3, 4, r'一條走廊兩旁的牆上各裝有一塊長平面鏡，兩鏡互相平行，相距 %s m。一束激光在水平面內射向其中一面鏡，光束與鏡面成 $%d^\circ$，然後在兩鏡之間來回反射，沿走廊前進。求光束在同一面鏡上相鄰兩個反射點之間的距離。' % (sf(u7w, 2), u7a),
  r'Each side wall of a corridor has a long plane mirror; the mirrors are parallel and %s m apart. A laser beam in a horizontal plane is sent towards one mirror at $%d^\circ$ to the mirror surface, and is then reflected back and forth between the mirrors along the corridor. Find the distance between neighbouring reflection points on the same mirror.' % (sf(u7w, 2), u7a),
  r'反射角 = 入射角，每次反射後光束仍與鏡面成 $%d^\circ$ \quad 1M\\ 每橫過一次前進 $\dfrac{%s}{\tan%d^\circ}=%s$ m \quad 1M\\ 同一面鏡上相鄰反射點相距 $2\times%s=%s$ m \quad 1A' % (u7a, sf(u7w, 2), u7a, sf(u7s / 2, 3), sf(u7s / 2, 3), sf(u7s, 3)),
  r'Angle of reflection = angle of incidence, so the beam always makes $%d^\circ$ with the mirrors \quad 1M\\ Each crossing advances $\dfrac{%s}{\tan%d^\circ}=%s$ m \quad 1M\\ Neighbouring points on the same mirror are $2\times%s=%s$ m apart \quad 1A' % (u7a, sf(u7w, 2), u7a, sf(u7s / 2, 3), sf(u7s / 2, 3), sf(u7s, 3)))

u8 = 0.60
S(A, 2, 2, 2, r'一名舞蹈學生以 %s m s$^{-1}$ 的速率走向舞蹈室牆上的平面鏡。求她與自己的像互相接近的速率。' % sf(u8, 2),
  r'A dance student walks towards the plane mirror on the studio wall at %s m s$^{-1}$. Find the speed at which she and her image approach each other.' % sf(u8, 2),
  r'像以 %s m s$^{-1}$ 向相反方向移近鏡 \quad 1M\\ 接近速率 $=2\times%s=%s$ m s$^{-1}$ \quad 1A' % (sf(u8, 2), sf(u8, 2), sf(2 * u8, 2)),
  r'The image approaches the mirror at %s m s$^{-1}$ from the other side \quad 1M\\ Approach speed $=2\times%s=%s$ m s$^{-1}$ \quad 1A' % (sf(u8, 2), sf(u8, 2), sf(2 * u8, 2)))

u9D, u9p = 4.5, 1.8
S(A, 1, 2, 3, r'一間餐廳的後牆裝了一塊大平面鏡，餐廳門口在對面的牆上，與鏡相距 %s m。一名顧客坐在鏡前 %s m，從鏡中看見門口的像。求顧客與門口的像的距離。' % (sf(u9D, 2), sf(u9p, 2)),
  r'A restaurant has a large plane mirror on its back wall; the entrance is on the opposite wall, %s m from the mirror. A customer sits %s m in front of the mirror and sees the image of the entrance in it. Find the distance between the customer and the image of the entrance.' % (sf(u9D, 2), sf(u9p, 2)),
  r'門口的像在鏡後 %s m \quad 1M\\ 距離 $=%s+%s=%s$ m \quad 1A' % (sf(u9D, 2), sf(u9D, 2), sf(u9p, 2), sf(u9D + u9p, 2)),
  r'The image of the entrance is %s m behind the mirror \quad 1M\\ Distance $=%s+%s=%s$ m \quad 1A' % (sf(u9D, 2), sf(u9D, 2), sf(u9p, 2), sf(u9D + u9p, 2)))

u10I, u10h, u10e = 25.8, 0.75, 0.05
u10d = u10I - u10h - u10e
S(A, 2, 2, 3, r'一名學生透過潛望鏡觀看一棵樹，看見樹的像與他的眼睛相距 %s m。潛望鏡兩鏡中心相距 %s m，他的眼睛在下鏡前 %s m。求樹與上鏡的水平距離。' % (sf(u10I, 3), sf(u10h, 2), sf(u10e, 1)),
  r'A student looks at a tree through a periscope and sees its image %s m from his eye. The centres of the mirrors are %s m apart and his eye is %s m in front of the lower mirror. Find the horizontal distance between the tree and the upper mirror.' % (sf(u10I, 3), sf(u10h, 2), sf(u10e, 1)),
  r'像距 = 總路程：$%s=d+%s+%s$ \quad 1M\\ $d=%s$ m \quad 1A' % (sf(u10I, 3), sf(u10h, 2), sf(u10e, 1), sf(u10d, 3)),
  r'Image distance = total path: $%s=d+%s+%s$ \quad 1M\\ $d=%s$ m \quad 1A' % (sf(u10I, 3), sf(u10h, 2), sf(u10e, 1), sf(u10d, 3)))

u11 = 36
u11m = 90 - u11 / 2
S(A, 3, 3, 4, r'太陽在東面的天空，陽光與水平成 $%d^\circ$ 照射。一名學生要用平面鏡把陽光反射，使反射光線水平地向東行進。（陽光與反射光線在同一豎直平面內。）求平面鏡與水平所成的角。' % u11,
  r'The Sun is in the eastern sky and sunlight arrives at $%d^\circ$ to the horizontal. A student wants to use a plane mirror so that the reflected ray travels horizontally towards the east. (The sunlight and the reflected ray lie in the same vertical plane.) Find the angle between the mirror and the horizontal.' % u11,
  r'由鏡指向太陽的方向（向東、在水平之上）與反射光線（水平向東）的夾角 $=%d^\circ$ \quad 1M\\ 法線平分此角，與水平成 $%s^\circ$ \quad 1M\\ 鏡與法線垂直，鏡與水平成 $90^\circ-%s^\circ=%s^\circ$ \quad 1A' % (u11, sf(u11 / 2, 2), sf(u11 / 2, 2), sf(u11m, 2)),
  r'Angle between the direction from the mirror towards the Sun (eastwards, above the horizontal) and the reflected ray (horizontally eastwards) $=%d^\circ$ \quad 1M\\ The normal bisects it, making $%s^\circ$ with the horizontal \quad 1M\\ The mirror is perpendicular to the normal: $90^\circ-%s^\circ=%s^\circ$ to the horizontal \quad 1A' % (u11, sf(u11 / 2, 2), sf(u11 / 2, 2), sf(u11m, 2)))

u12 = 1.1
S(A, 1, 2, 2, r'理髮店的顧客坐在牆上的平面鏡前 %s m。求他與自己的像的距離。' % sf(u12, 2),
  r'A customer in a barber’s shop sits %s m in front of the plane mirror on the wall. Find the distance between him and his image.' % sf(u12, 2),
  r'像在鏡後 %s m \quad 1M\\ 距離 $=2\times%s=%s$ m \quad 1A' % (sf(u12, 2), sf(u12, 2), sf(2 * u12, 2)),
  r'The image is %s m behind the mirror \quad 1M\\ Distance $=2\times%s=%s$ m \quad 1A' % (sf(u12, 2), sf(u12, 2), sf(2 * u12, 2)))

u13d, u13a = 6.0, 2.0
u13 = 2 * u13d - u13a
S(A, 3, 3, 4, r'一件「無限鏡」擺設中，兩塊平行的平面鏡相距 %s cm，一粒 LED 在後鏡前 %s cm。LED 在前鏡中的像再被後鏡反射成像。求這個像在後鏡後多遠。' % (sf(u13d, 2), sf(u13a, 2)),
  r'In an “infinity mirror” ornament, two parallel plane mirrors are %s cm apart and an LED is %s cm in front of the back mirror. The image of the LED in the front mirror is reflected by the back mirror to form another image. Find how far behind the back mirror this image is.' % (sf(u13d, 2), sf(u13a, 2)),
  r'LED 與前鏡相距 $%s-%s=%s$ cm，前鏡的像在前鏡後 %s cm \quad 1M\\ 這個像在後鏡前 $%s+%s=%s$ cm \quad 1M\\ 後鏡所成的像在後鏡後 %s cm \quad 1A' % (sf(u13d, 2), sf(u13a, 2), sf(u13d - u13a, 2), sf(u13d - u13a, 2), sf(u13d, 2), sf(u13d - u13a, 2), sf(u13, 2), sf(u13, 2)),
  r'The LED is $%s-%s=%s$ cm from the front mirror, so its image is %s cm behind the front mirror \quad 1M\\ This image is $%s+%s=%s$ cm in front of the back mirror \quad 1M\\ The back mirror forms an image %s cm behind it \quad 1A' % (sf(u13d, 2), sf(u13a, 2), sf(u13d - u13a, 2), sf(u13d - u13a, 2), sf(u13d, 2), sf(u13d - u13a, 2), sf(u13, 2), sf(u13, 2)))


# =====================================================================
#                          成像特點：MC（17 題）
# =====================================================================
I = 'image'

mc(I, 1, r'以下哪一項<b>不是</b>平面鏡所成的像的特點？'.replace('<b>', r'\textbf{').replace('</b>', '}'),
   r'Which of the following is \textbf{not} a characteristic of the image formed by a plane mirror?',
   ('實像', 'real'), [('正立', 'upright'), ('與物體等大', 'same size as the object'), ('左右倒轉', 'laterally inverted')],
   r'平面鏡的像是正立、等大、左右倒轉的虛像，像距等於物距。反射光線只是看來由像發出，所以像是虛像，不是實像。',
   r'A plane mirror forms an upright, same-size, laterally inverted virtual image, with image distance equal to object distance. The reflected rays only appear to come from the image, so it is virtual, not real.')

i2 = 2.5
mc(I, 1, r'一名學生站在一塊豎直的平面鏡前 %s m。她與她的像相距多遠？' % sf(i2, 2),
   r'A student stands %s m in front of a vertical plane mirror. How far is she from her image?' % sf(i2, 2),
   '%s m' % sf(2 * i2, 2), ['%s m' % sf(i2, 2), '%s m' % sf(3 * i2, 2), '%s m' % sf(4 * i2, 3)],
   r'像在鏡後 %s m，與學生相距 $2\times%s=%s$ m。%s m 是像與鏡的距離。' % (sf(i2, 2), sf(i2, 2), sf(2 * i2, 2), sf(i2, 2)),
   r'The image is %s m behind the mirror, so it is $2\times%s=%s$ m from the student. %s m is the image-to-mirror distance.' % (sf(i2, 2), sf(i2, 2), sf(2 * i2, 2), sf(i2, 2)), mode='num')

i3 = 0.35
mc(I, 1, r'一個玩具機械人以 %s m s$^{-1}$ 的速率垂直走向一塊固定的平面鏡。相對於平面鏡，機械人的像以多大的速率移動？' % sf(i3, 2),
   r'A toy robot walks perpendicularly towards a fixed plane mirror at %s m s$^{-1}$. At what speed does the robot’s image move relative to the mirror?' % sf(i3, 2),
   r'%s m s$^{-1}$' % sf(i3, 2), [r'0 m s$^{-1}$', r'%s m s$^{-1}$' % sf(2 * i3, 2), r'%s m s$^{-1}$' % sf(4 * i3, 2)],
   r'像距時刻等於物距，機械人每秒移近鏡 %s m，像亦每秒移近鏡 %s m，所以像相對於鏡的速率是 %s m s$^{-1}$。%s m s$^{-1}$ 是像相對於機械人的速率；0 誤以為像固定在鏡中。' % (sf(i3, 2), sf(i3, 2), sf(i3, 2), sf(2 * i3, 2)),
   r'The image distance always equals the object distance, so the image also moves %s m closer to the mirror each second: %s m s$^{-1}$ relative to the mirror. %s m s$^{-1}$ is its speed relative to the robot; 0 wrongly assumes the image is fixed in the mirror.' % (sf(i3, 2), sf(i3, 2), sf(2 * i3, 2)), mode='num')

i4 = 0.25
mc(I, 2, r'一隻貓靜止坐在一塊平面鏡前。平面鏡以 %s m s$^{-1}$ 的速率垂直移離貓（鏡面保持與原來平行）。相對於地面，貓的像以多大的速率移動？' % sf(i4, 2),
   r'A cat sits still in front of a plane mirror. The mirror moves perpendicularly away from the cat at %s m s$^{-1}$ (staying parallel to its original position). At what speed does the cat’s image move relative to the ground?' % sf(i4, 2),
   r'%s m s$^{-1}$' % sf(2 * i4, 2), [r'%s m s$^{-1}$' % sf(i4, 2), r'%s m s$^{-1}$' % sf(i4 / 2, 3), r'0 m s$^{-1}$'],
   r'設貓與鏡相距 $d$，像與貓相距 $2d$。鏡每秒移遠 %s m，$d$ 每秒增加 %s m，$2d$ 每秒增加 %s m；貓不動，所以像相對於地面以 %s m s$^{-1}$ 移動。%s m s$^{-1}$ 誤以為像與鏡同速；0 誤以為物體不動像便不動。' % (sf(i4, 2), sf(i4, 2), sf(2 * i4, 2), sf(2 * i4, 2), sf(i4, 2)),
   r'With the cat at distance $d$ from the mirror, the image is $2d$ from the cat. $d$ increases by %s m each second, so $2d$ increases by %s m each second; the cat is still, so the image moves at %s m s$^{-1}$ relative to the ground. %s m s$^{-1}$ wrongly assumes the image moves with the mirror; 0 wrongly assumes the image is still because the cat is still.' % (sf(i4, 2), sf(2 * i4, 2), sf(2 * i4, 2), sf(i4, 2)), mode='num')

mc(I, 1, r'一名學生面向一塊平面鏡舉起右手。他的像看來舉起哪一隻手？',
   r'A student facing a plane mirror raises his right hand. Which hand does his image appear to raise?',
   ('左手', 'the left hand'), [('右手', 'the right hand'), ('兩隻手', 'both hands'), ('像不會舉手', 'the image does not raise a hand')],
   r'平面鏡的像左右倒轉：學生的右手在像中看來是像的左手。',
   r'A plane-mirror image is laterally inverted: the student’s right hand appears as the left hand of the image.')

mc(I, 2, r'以下哪些大楷字母在豎直的平面鏡中看來與原來的寫法完全相同？\par (1) A\par (2) H\par (3) Z',
   r'Which of the following capital letters look exactly the same in a vertical plane mirror?\par (1) A\par (2) H\par (3) Z',
   '12', ['1', '13', '123'],
   r'豎直的平面鏡令像左右倒轉。A 和 H 都以豎直線為對稱軸（左右對稱），左右倒轉後不變。Z 只是轉 $180^\circ$ 後不變，並不左右對稱，在鏡中會變成反寫的 Z，所以 (3) 錯。',
   r'A vertical plane mirror gives lateral inversion. A and H are symmetrical about a vertical axis, so they are unchanged. Z only looks the same after a $180^\circ$ rotation; it is not left-right symmetrical and appears reversed in the mirror, so (3) is wrong.', mode='st')

i7 = 40
mc(I, 2, r'一名學生拿着手機站在一塊平面鏡前，手機的鏡頭與鏡相距 %d cm，她用手機拍攝鏡中手機的像。手機鏡頭要對焦在多遠的位置？' % i7,
   r'A student holds her phone in front of a plane mirror, with the phone’s lens %d cm from the mirror, and takes a photo of the phone’s image in the mirror. At what distance must the lens focus?' % i7,
   '%d cm' % (2 * i7), ['%d cm' % i7, '%d cm' % (3 * i7), '%d cm' % (4 * i7)],
   r'手機的像在鏡後 %d cm，與鏡頭相距 $2\times%d=%d$ cm，所以要對焦在 %d cm。%d cm 誤以為像在鏡面上。' % (i7, i7, 2 * i7, 2 * i7, i7),
   r'The image of the phone is %d cm behind the mirror, i.e. $2\times%d=%d$ cm from the lens, so the lens must focus at %d cm. %d cm wrongly places the image on the mirror surface.' % (i7, i7, 2 * i7, 2 * i7, i7), mode='num')

mc(I, 2, r'以下哪些有關平面鏡所成的像的陳述是正確的？\par (1) 像與鏡的距離等於物體與鏡的距離。\par (2) 物體與它的像的連線垂直於鏡面。\par (3) 物體移離鏡時，像會變小。',
   r'Which of the following statements about the image formed by a plane mirror is/are correct?\par (1) The distance between the image and the mirror equals that between the object and the mirror.\par (2) The line joining the object and its image is perpendicular to the mirror.\par (3) The image becomes smaller as the object moves away from the mirror.',
   '12', ['1', '2', '123'],
   r'像與物體相對鏡面對稱：像距等於物距，連線垂直於鏡面，(1)、(2) 正確。像的大小總是與物體相同；物體移遠時像只是「看來」較小（因為較遠），實際大小不變，(3) 錯。',
   r'The image is symmetrical with the object about the mirror: equal distances, joining line perpendicular to the mirror, so (1) and (2) are correct. The image is always the same size as the object; it only looks smaller when farther away, so (3) is wrong.', mode='st')

i9 = 1.55
mc(I, 1, r'一名身高 %s m 的學生站在一塊平面鏡前 3.0 m。她的像有多高？' % sf(i9, 3),
   r'A student %s m tall stands 3.0 m in front of a plane mirror. How tall is her image?' % sf(i9, 3),
   '%s m' % sf(i9, 3), ['%s m' % sf(i9 / 2, 3), '%s m' % sf(i9 / 3, 3), '%s m' % sf(2 * i9, 3)],
   r'平面鏡的像與物體等大，與距離無關，所以像高 %s m。%s m 混淆了「全身鏡最短長度是身高的一半」；其他答案錯誤地以為像的大小隨距離改變。' % (sf(i9, 3), sf(i9 / 2, 3)),
   r'A plane-mirror image is the same size as the object whatever the distance, so it is %s m tall. %s m confuses this with the minimum length of a full-length mirror (half the height); the others wrongly assume the image size depends on distance.' % (sf(i9, 3), sf(i9 / 2, 3)), mode='num')

i10a, i10b = 3.0, 1.0
mc(I, 2, r'一名學生由平面鏡前 %s m 處走到鏡前 %s m 處。她與她的像之間的距離改變了多少？' % (sf(i10a, 2), sf(i10b, 2)),
   r'A student walks from %s m to %s m in front of a plane mirror. By how much does the distance between her and her image change?' % (sf(i10a, 2), sf(i10b, 2)),
   '%s m' % sf(2 * (i10a - i10b), 2), ['%s m' % sf(i10a - i10b, 2), '%s m' % sf(2 * i10a, 2), '%s m' % sf(2 * (i10a + i10b), 2)],
   r'起初相距 $2\times%s=%s$ m，後來相距 $2\times%s=%s$ m，改變了 %s m。%s m 只計算了她走過的距離。' % (sf(i10a, 2), sf(2 * i10a, 2), sf(i10b, 2), sf(2 * i10b, 2), sf(2 * (i10a - i10b), 2), sf(i10a - i10b, 2)),
   r'At first they are $2\times%s=%s$ m apart and later $2\times%s=%s$ m, a change of %s m. %s m is only the distance she walked.' % (sf(i10a, 2), sf(2 * i10a, 2), sf(i10b, 2), sf(2 * i10b, 2), sf(2 * (i10a - i10b), 2), sf(i10a - i10b, 2)), mode='num')

i11a, i11b, i11s = 1.0, 3.0, 3.0
i11 = math.hypot(i11a + i11b, i11s)
mc(I, 3, r'學生甲站在一塊大平面鏡前 %s m，學生乙站在鏡前 %s m。沿與鏡面平行的方向量度，兩人相距 %s m。甲在鏡中看見乙的像。甲與乙的像相距多遠？' % (sf(i11a, 2), sf(i11b, 2), sf(i11s, 2)),
   r'Student A stands %s m in front of a large plane mirror and student B stands %s m in front of it. Measured parallel to the mirror, they are %s m apart. A sees B’s image in the mirror. How far is A from B’s image?' % (sf(i11a, 2), sf(i11b, 2), sf(i11s, 2)),
   '%s m' % sf(i11, 2), ['%s m' % sf(math.hypot(i11b - i11a, i11s), 2), '%s m' % sf(i11a + i11b, 2), '%s m' % sf(i11a + i11b + i11s, 2)],
   r'乙的像在鏡後 %s m。垂直於鏡的距離 $=%s+%s=%s$ m，平行於鏡的距離 $=%s$ m，所以距離 $=\sqrt{%s^2+%s^2}=%s$ m。%s m 是甲與乙本人的距離（$\sqrt{2^2+3^2}$）；%s m 漏了平行方向的距離；%s m 把兩個分量直接相加。' % (
       sf(i11b, 2), sf(i11a, 2), sf(i11b, 2), sf(i11a + i11b, 2), sf(i11s, 2), sf(i11a + i11b, 2), sf(i11s, 2), sf(i11, 2), sf(math.hypot(i11b - i11a, i11s), 2), sf(i11a + i11b, 2), sf(i11a + i11b + i11s, 2)),
   r'B’s image is %s m behind the mirror. Perpendicular to the mirror: $%s+%s=%s$ m; parallel: $%s$ m; distance $=\sqrt{%s^2+%s^2}=%s$ m. %s m is the distance between A and B themselves ($\sqrt{2^2+3^2}$); %s m omits the parallel separation; %s m simply adds the two components.' % (
       sf(i11b, 2), sf(i11a, 2), sf(i11b, 2), sf(i11a + i11b, 2), sf(i11s, 2), sf(i11a + i11b, 2), sf(i11s, 2), sf(i11, 2), sf(math.hypot(i11b - i11a, i11s), 2), sf(i11a + i11b, 2), sf(i11a + i11b + i11s, 2)), mode='num')

sl_d, sl_m = 1.5, 30          # 學生離鏡 (m)、鏡沿牆平移 (cm)
mc(I, 2, r'一名學生站在一塊掛在牆上的寬闊平面鏡前 %s m。工人把鏡沿牆向右平移 %d cm（鏡面仍在同一平面上），學生不動。學生與他的像之間的距離' % (sf(sl_d, 2), sl_m),
   r'A student stands %s m in front of a wide plane mirror hanging on a wall. A worker slides the mirror %d cm to the right along the wall (the mirror surface stays in the same plane); the student does not move. The distance between the student and his image' % (sf(sl_d, 2), sl_m),
   ('仍然是 %s m。' % sf(2 * sl_d, 2), 'is still %s m.' % sf(2 * sl_d, 2)),
   [('增加 %d cm。' % sl_m, 'increases by %d cm.' % sl_m), ('增加 %d cm。' % (2 * sl_m), 'increases by %d cm.' % (2 * sl_m)),
    ('減少 %d cm。' % sl_m, 'decreases by %d cm.' % sl_m)],
   r'像在學生到鏡面所在平面的垂線上、鏡後 %s m 處。鏡沿牆平移時，鏡面所在的平面不變，學生與該平面的距離仍是 %s m，所以像不動，學生與像相距仍是 $2\times%s=%s$ m。以為距離增加 %d cm 或 %d cm，是誤把鏡沿牆的移動當作移離學生。' % (sf(sl_d, 2), sf(sl_d, 2), sf(sl_d, 2), sf(2 * sl_d, 2), sl_m, 2 * sl_m),
   r'The image lies on the perpendicular from the student to the plane of the mirror, %s m behind it. Sliding the mirror along the wall does not change that plane, and the student is still %s m from it, so the image does not move and the student-image distance is still $2\times%s=%s$ m. An increase of %d cm or %d cm wrongly treats the sideways slide as a movement away from the student.' % (sf(sl_d, 2), sf(sl_d, 2), sf(sl_d, 2), sf(2 * sl_d, 2), sl_m, 2 * sl_m))

i13v, i13a = 0.60, 30
i13 = 2 * i13v * math.sin(math.radians(i13a))
mc(I, 3, r'一架玩具車以 %s m s$^{-1}$ 的速率駛向一塊豎直的大平面鏡，行駛方向與鏡面成 $%d^\circ$。玩具車與它的像以多大的速率互相接近？' % (sf(i13v, 2), i13a),
   r'A toy car moves towards a large vertical plane mirror at %s m s$^{-1}$, its direction of motion making $%d^\circ$ with the mirror surface. At what speed do the toy car and its image approach each other?' % (sf(i13v, 2), i13a),
   r'%s m s$^{-1}$' % sf(i13, 2), [r'%s m s$^{-1}$' % sf(i13v * math.sin(math.radians(i13a)), 2), r'%s m s$^{-1}$' % sf(i13v * math.cos(math.radians(i13a)), 2), r'%s m s$^{-1}$' % sf(2 * i13v, 2)],
   r'只有垂直於鏡面的速度分量令車與像接近：垂直分量 $=%s\sin%d^\circ=%s$ m s$^{-1}$。像的垂直分量大小相同、方向相反，平行分量與車相同，所以接近速率 $=2\times%s=%s$ m s$^{-1}$。%s m s$^{-1}$ 只是車接近鏡的速率；%s m s$^{-1}$ 用錯了 cos；%s m s$^{-1}$ 把整個速度加倍。' % (
       sf(i13v, 2), i13a, sf(i13 / 2, 2), sf(i13 / 2, 2), sf(i13, 2), sf(i13 / 2, 2), sf(i13v * math.cos(math.radians(i13a)), 2), sf(2 * i13v, 2)),
   r'Only the velocity component perpendicular to the mirror brings the car and image together: $%s\sin%d^\circ=%s$ m s$^{-1}$. The image has an equal and opposite perpendicular component and the same parallel component, so the approach speed $=2\times%s=%s$ m s$^{-1}$. %s m s$^{-1}$ is only the car’s speed towards the mirror; %s m s$^{-1}$ uses cos wrongly; %s m s$^{-1}$ doubles the whole velocity.' % (
       sf(i13v, 2), i13a, sf(i13 / 2, 2), sf(i13 / 2, 2), sf(i13, 2), sf(i13 / 2, 2), sf(i13v * math.cos(math.radians(i13a)), 2), sf(2 * i13v, 2)), mode='num')

mc(I, 2, r'一個細小的物體 O 放在一塊平面鏡前，眼睛在鏡中看見 O 的像。若用一張黑色卡紙蓋住鏡的下半部（眼睛仍能從鏡的上半部看見 O 的像），以下哪些陳述是正確的？\par (1) 像的位置不變。\par (2) 像的大小變成原來的一半。\par (3) 像仍然是虛像。',
   r'A small object O is in front of a plane mirror and an eye sees the image of O in the mirror. If the lower half of the mirror is covered with black card (the eye can still see the image of O in the upper half), which of the following statements is/are correct?\par (1) The position of the image is unchanged.\par (2) The image becomes half its original size.\par (3) The image is still virtual.',
   '13', ['1', '12', '23'],
   r'像的位置只由物體與鏡面所在的平面決定，蓋住部分鏡面不改變像的位置及大小，像仍是虛像。蓋住鏡面只減少能反射光的範圍（影響可見範圍），像不會變小，(2) 錯。',
   r'The image position depends only on the object and the plane of the mirror, so covering part of the mirror changes neither its position nor its size, and it is still virtual. Covering only reduces the reflecting area (affecting the field of view); the image does not shrink, so (2) is wrong.', mode='st')

mc(I, 1, r'平面鏡所成的像是虛像，意思是',
   r'The image formed by a plane mirror is virtual. This means that',
   ('反射光線只是看來由像的位置發出，並沒有真正經過那裏。', 'the reflected rays only appear to come from the image position and do not actually pass through it.'),
   [('像比物體小。', 'the image is smaller than the object.'),
    ('像是倒立的。', 'the image is inverted.'),
    ('光線真正在鏡後會聚成像。', 'light rays actually meet behind the mirror to form the image.')],
   r'虛像的意思是光線並沒有真正會聚在像的位置，只是反射光線的延長線（鏡後的虛線）相交於該點，所以虛像不能投射在屏幕上。虛像與大小、正倒無關。',
   r'A virtual image means the light does not actually meet at the image; only the backward extensions of the reflected rays (dashed lines behind the mirror) meet there, so it cannot be caught on a screen. It says nothing about size or orientation.')

mc(I, 1, r'一件 T 恤上印有小寫字母「b」。穿着這件 T 恤的學生面向一塊平面鏡，他在鏡中看見 T 恤上的字母是',
   r'A T-shirt has the lower-case letter “b” printed on it. A student wearing the T-shirt faces a plane mirror. In the mirror he sees the letter on the T-shirt as',
   '“d”', ['“b”', '“p”', '“q”'],
   r'平面鏡的像左右倒轉，但不上下倒轉。「b」左右倒轉後變成「d」。「p」是上下倒轉，「q」是上下及左右都倒轉。',
   r'A plane-mirror image is laterally inverted but not upside down. “b” flipped left-right becomes “d”. “p” is “b” upside down and “q” is “b” both upside down and left-right reversed.')

i17p, i17m = 1.5, 0.5
i17 = i17p + 2 * i17m + i17p
mc(I, 3, r'一名學生以 %s m s$^{-1}$ 的速率走向一塊平面鏡，同時有人把平面鏡（裝在手推車上）以 %s m s$^{-1}$ 的速率推向學生，鏡面保持豎直並與原來平行。相對於學生，他的像以多大的速率移近？' % (sf(i17p, 2), sf(i17m, 1)),
   r'A student walks towards a plane mirror at %s m s$^{-1}$ while someone pushes the mirror (on a trolley) towards the student at %s m s$^{-1}$; the mirror stays vertical and parallel to its original position. At what speed does his image approach him, relative to him?' % (sf(i17p, 2), sf(i17m, 1)),
   r'%s m s$^{-1}$' % sf(i17, 2), [r'%s m s$^{-1}$' % sf(i17p + i17m, 2), r'%s m s$^{-1}$' % sf(2 * i17p, 2), r'%s m s$^{-1}$' % sf(i17p + 2 * i17m, 2)],
   r'學生與鏡的距離 $d$ 每秒減少 $%s+%s=%s$ m，學生與像相距 $2d$，每秒減少 $2\times%s=%s$ m，所以像以 %s m s$^{-1}$ 移近他。%s m s$^{-1}$ 未把距離加倍；%s m s$^{-1}$ 忽略了鏡的移動；%s m s$^{-1}$ 只把鏡的速率加倍，學生本身的移動卻沒有加倍。' % (
       sf(i17p, 2), sf(i17m, 1), sf(i17p + i17m, 2), sf(i17p + i17m, 2), sf(i17, 2), sf(i17, 2), sf(i17p + i17m, 2), sf(2 * i17p, 2), sf(i17p + 2 * i17m, 2)),
   r'The student-mirror distance $d$ decreases by $%s+%s=%s$ m each second; the student-image distance is $2d$, which decreases by $2\times%s=%s$ m each second, so the image approaches him at %s m s$^{-1}$. %s m s$^{-1}$ does not double; %s m s$^{-1}$ ignores the mirror’s motion; %s m s$^{-1}$ doubles only the mirror’s speed, not the student’s.' % (
       sf(i17p, 2), sf(i17m, 1), sf(i17p + i17m, 2), sf(i17p + i17m, 2), sf(i17, 2), sf(i17, 2), sf(i17p + i17m, 2), sf(2 * i17p, 2), sf(i17p + 2 * i17m, 2)), mode='num')


# =====================================================================
#                          成像特點：SQ（10 題）
# =====================================================================

def gridL(L):
    b = grid(0, 0, 8, 3.5)
    b += mirror(4.0, 0, 4.0, 3.5, side=-1)
    b += r'\node[above,inner sep=3pt] at (4.0,3.5) {M};'
    b += r'\draw[line width=1.6pt] (1.5,2.5) -- (1.5,1.0) -- (2.5,1.0);'
    for lab, x, y, pos in (('P', 1.5, 2.5, 'left'), ('Q', 1.5, 1.0, 'below left'), ('R', 2.5, 1.0, 'below')):
        b += r'\fill (%.2f,%.2f) circle (0.06); \node[%s,inner sep=2pt] at (%.2f,%.2f) {%s};' % (x, y, pos, x, y, lab)
    return T(b)


sq(I, 1, r'圖 16 繪於方格上，每格代表 1 cm。L 形物體 PQR 放在豎直平面鏡 M 前。',
   r'Figure 16 is drawn on a grid in which each square represents 1 cm. An L-shaped object PQR is placed in front of a vertical plane mirror M.',
   [P(2, 3, r'描述 P 的像 P$\,’$ 及 R 的像 R$\,’$ 的位置。', r'Describe the positions of the images P$\,’$ of P and R$\,’$ of R.',
      r'P$\,’$ 在鏡後 5 cm，與 P 同一高度 \quad 1\\ R$\,’$ 在鏡後 3 cm，與 R 同一高度 \quad 1',
      r'P$\,’$ is 5 cm behind the mirror, level with P \quad 1\\ R$\,’$ is 3 cm behind the mirror, level with R \quad 1', '1+1'),
    P(1, 2, r'在像中，L 形的「腳」QR 指向鏡還是遠離鏡？', r'In the image, does the “foot” QR of the L point towards or away from the mirror?',
      r'指向鏡（像與物體相對鏡面對稱：R$\,’$ 在鏡後 3 cm，比 Q$\,’$ 更接近鏡）。 \quad 1', r'Towards the mirror (the image is symmetrical to the object about the mirror: R$\,’$ is 3 cm behind the mirror, closer to it than Q$\,’$). \quad 1', '1'),
    P(2, 3, r'把物體向鏡移近 2 cm。求 P 與 P$\,’$ 的新距離。', r'The object is moved 2 cm towards the mirror. Find the new distance between P and P$\,’$.',
      r'P 在鏡前 $5-2=3$ cm \quad 1M\\ P 與 P$\,’$ 相距 $2\times3=6$ cm \quad 1A', r'P is $5-2=3$ cm in front of the mirror \quad 1M\\ PP$\,’=2\times3=6$ cm \quad 1A', '1M+1A')],
   cap_zh='圖 16', cap_en='Figure 16', fig=gridL('zh'))

tt = [0, 1, 2, 3]
dd = [4.0, 3.4, 2.8, 2.2]
v2 = (dd[0] - dd[-1]) / tt[-1]
sq(I, 1, r'一名學生垂直走向一塊固定的平面鏡。下表記錄了她在不同時間與鏡的距離。',
   r'A student walks perpendicularly towards a fixed plane mirror. The table shows her distance from the mirror at different times.',
   [P(1, 2, r'求學生的步行速率。', r'Find the walking speed of the student.',
      r'$\dfrac{%s-%s}{%d}=%s$ m s$^{-1}$ \quad 1' % (sf(dd[0], 2), sf(dd[-1], 2), tt[-1], sf(v2, 2)), r'$\dfrac{%s-%s}{%d}=%s$ m s$^{-1}$ \quad 1' % (sf(dd[0], 2), sf(dd[-1], 2), tt[-1], sf(v2, 2)), '1'),
    P(1, 2, r'求 $t=3$ s 時學生與她的像的距離。', r'Find the distance between the student and her image at $t=3$ s.',
      r'$2\times%s=%s$ m \quad 1' % (sf(dd[-1], 2), sf(2 * dd[-1], 2)), r'$2\times%s=%s$ m \quad 1' % (sf(dd[-1], 2), sf(2 * dd[-1], 2)), '1'),
    P(2, 3, r'求像相對於學生的速率。', r'Find the speed of the image relative to the student.',
      r'像以 %s m s$^{-1}$ 向相反方向移向鏡 \quad 1M\\ 相對速率 $=2\times%s=%s$ m s$^{-1}$ \quad 1A' % (sf(v2, 2), sf(v2, 2), sf(2 * v2, 2)),
      r'The image moves towards the mirror at %s m s$^{-1}$ in the opposite direction \quad 1M\\ Relative speed $=2\times%s=%s$ m s$^{-1}$ \quad 1A' % (sf(v2, 2), sf(v2, 2), sf(2 * v2, 2)), '1M+1A')],
   fig_zh=tab([[r'時間 $t$ / s'] + ['%d' % x for x in tt], [r'與鏡的距離 / m'] + [sf(x, 2) for x in dd]], '|c|c|c|c|c|'),
   fig_en=tab([[r'Time $t$ / s'] + ['%d' % x for x in tt], [r'Distance from mirror / m'] + [sf(x, 2) for x in dd]], '|c|c|c|c|c|'))

uu = [5.0, 10.0, 15.0, 20.0]
vv = [5.1, 9.9, 15.0, 20.2]
sq(I, 2, r'一名學生把一塊薄玻璃片豎直地放在白紙上。她在玻璃片前放一枚電池，再在玻璃片後移動另一枚相同的電池，直至從前面看來它與第一枚電池的像完全重合。她量度兩枚電池與玻璃片的距離，結果如下。',
   r'A student stands a thin glass plate vertically on a sheet of white paper. She places a battery in front of the plate and moves an identical battery behind the plate until, seen from the front, it exactly coincides with the image of the first battery. She measures the distances of both batteries from the plate; the results are shown below.',
   [P(1, 2, r'根據結果寫出結論。', r'State a conclusion from the results.',
      r'像距等於物距（在實驗誤差範圍內）。 \quad 1', r'The image distance equals the object distance (within experimental error). \quad 1', '1'),
    P(1, 2, r'為何用玻璃片而不用平面鏡？', r'Why is a glass plate used instead of a plane mirror?',
      r'玻璃片既反射光（形成像），又可透過它看見後面的電池，以找出像的位置。 \quad 1', r'The plate reflects light (forming an image) and also lets her see the battery behind it, so the image position can be located. \quad 1', '1'),
    P(1, 2, r'為何第二枚電池要與第一枚相同？', r'Why must the second battery be identical to the first?',
      r'像與物體等大，相同的電池才能與像完全重合（從而判斷像的位置）。 \quad 1', r'The image is the same size as the object, so only an identical battery can coincide exactly with it (to locate the image). \quad 1', '1'),
    P(1, 2, r'寫出一個實驗誤差的來源。', r'State one source of error in the experiment.',
      r'任何一項：玻璃片有厚度（兩面都反射）／玻璃片不完全豎直／判斷「重合」時的視差。 \quad 1', r'Any one: the plate has thickness (both faces reflect) / the plate is not exactly vertical / parallax when judging coincidence. \quad 1', '1')],
   fig_zh=tab([[r'物距 / cm'] + [sf(x, 3) if x >= 10 else sf(x, 2) for x in uu], [r'像距 / cm'] + [sf(x, 3) if x >= 10 else sf(x, 2) for x in vv]], '|c|c|c|c|c|'),
   fig_en=tab([[r'Object distance / cm'] + [sf(x, 3) if x >= 10 else sf(x, 2) for x in uu], [r'Image distance / cm'] + [sf(x, 3) if x >= 10 else sf(x, 2) for x in vv]], '|c|c|c|c|c|'))

c4, m4, vm4, t4 = 1.2, 0.30, 0.10, 5.0
sq(I, 2, r'一隻貓靜止坐在一塊豎直平面鏡前 %s m。' % sf(c4, 2),
   r'A cat sits still %s m in front of a vertical plane mirror.' % sf(c4, 2),
   [P(1, 2, r'求貓與它的像的距離。', r'Find the distance between the cat and its image.',
      r'$2\times%s=%s$ m \quad 1' % (sf(c4, 2), sf(2 * c4, 2)), r'$2\times%s=%s$ m \quad 1' % (sf(c4, 2), sf(2 * c4, 2)), '1'),
    P(2, 3, r'把鏡垂直移離貓 %s m（鏡面保持與原來平行）。求像移動了多少。' % sf(m4, 2), r'The mirror is moved %s m perpendicularly away from the cat (staying parallel). Find how far the image moves.' % sf(m4, 2),
      r'新像距 $=2\times(%s+%s)=%s$ m（由貓量起） \quad 1M\\ 像移動 $%s-%s=%s$ m（$=2\times%s$ m） \quad 1A' % (sf(c4, 2), sf(m4, 2), sf(2 * (c4 + m4), 2), sf(2 * (c4 + m4), 2), sf(2 * c4, 2), sf(2 * m4, 2), sf(m4, 2)),
      r'New image distance from the cat $=2\times(%s+%s)=%s$ m \quad 1M\\ The image moves $%s-%s=%s$ m ($=2\times%s$ m) \quad 1A' % (sf(c4, 2), sf(m4, 2), sf(2 * (c4 + m4), 2), sf(2 * (c4 + m4), 2), sf(2 * c4, 2), sf(2 * m4, 2), sf(m4, 2)), '1M+1A'),
    P(2, 3, r'另一次，鏡以 %s m s$^{-1}$ 的速率移離貓，歷時 %s s。求這段時間內像的平均速率（相對於地面）。' % (sf(vm4, 2), sf(t4, 2)), r'Another time, the mirror moves away from the cat at %s m s$^{-1}$ for %s s. Find the average speed of the image (relative to the ground) during this time.' % (sf(vm4, 2), sf(t4, 2)),
      r'鏡移動 $%s\times%s=%s$ m，像移動 $2\times%s=%s$ m \quad 1M\\ 像的速率 $=\dfrac{%s}{%s}=%s$ m s$^{-1}$ \quad 1A' % (sf(vm4, 2), sf(t4, 2), sf(vm4 * t4, 2), sf(vm4 * t4, 2), sf(2 * vm4 * t4, 2), sf(2 * vm4 * t4, 2), sf(t4, 2), sf(2 * vm4, 2)),
      r'The mirror moves $%s\times%s=%s$ m, so the image moves $2\times%s=%s$ m \quad 1M\\ Speed of image $=\dfrac{%s}{%s}=%s$ m s$^{-1}$ \quad 1A' % (sf(vm4, 2), sf(t4, 2), sf(vm4 * t4, 2), sf(vm4 * t4, 2), sf(2 * vm4 * t4, 2), sf(2 * vm4 * t4, 2), sf(t4, 2), sf(2 * vm4, 2)), '1M+1A')])


def gridAB(L):
    b = grid(0, 0, 6, 6, s=1.0)
    b += mirror(0, 4.0, 6, 4.0, side=1)
    b += r'\node[right,inner sep=3pt] at (6,4) {M};'
    b += r'\fill (1,2) circle (0.08); \node[below left,inner sep=2pt] at (1,2) {A};'
    b += r'\fill (5,3) circle (0.08); \node[below right,inner sep=2pt] at (5,3) {B};'
    return T(b)


Ax, Ay, Bx, By, My = 1, 2, 5, 3, 4
Bpy = 2 * My - By
dAB = math.hypot(Bx - Ax, Bpy - Ay)
dAB2 = math.hypot(Bx - Ax, Bpy - (Ay + 1.0))
sq(I, 3, r'圖 17 為俯視圖，繪於方格上，每格代表 1 m。M 為牆上的一塊大平面鏡，A 和 B 是兩名學生的位置。',
   r'Figure 17 is a top view drawn on a grid in which each square represents 1 m. M is a large plane mirror on a wall; A and B are the positions of two students.',
   [P(1, 2, r'描述 B 的像 B$\,’$ 的位置。', r'Describe the position of the image B$\,’$ of B.',
      r'B 在鏡前 %d m，B$\,’$ 在 B 對面、鏡後 %d m（BB$\,’$ 垂直於鏡）。 \quad 1' % (My - By, My - By), r'B is %d m in front of the mirror, so B$\,’$ is %d m behind the mirror directly opposite B (BB$\,’$ perpendicular to the mirror). \quad 1' % (My - By, My - By), '1'),
    P(2, 3, r'求 A 與 B$\,’$ 的距離。', r'Find the distance between A and B$\,’$.',
      r'垂直於鏡的距離 $=%d$ m，平行於鏡的距離 $=%d$ m \quad 1M\\ $\sqrt{%d^2+%d^2}=%s$ m \quad 1A' % (Bpy - Ay, Bx - Ax, Bpy - Ay, Bx - Ax, sf(dAB, 2)),
      r'Perpendicular separation $=%d$ m, parallel separation $=%d$ m \quad 1M\\ $\sqrt{%d^2+%d^2}=%s$ m \quad 1A' % (Bpy - Ay, Bx - Ax, Bpy - Ay, Bx - Ax, sf(dAB, 2)), '1M+1A'),
    P(2, 3, r'A 以 0.50 m s$^{-1}$ 的速率垂直走向鏡，B 不動。求 2.0 s 後 A 與 B$\,’$ 的距離。', r'A walks perpendicularly towards the mirror at 0.50 m s$^{-1}$ while B stays still. Find the distance between A and B$\,’$ after 2.0 s.',
      r'A 移近鏡 1.0 m，與 B$\,’$ 垂直距離 $=%s$ m \quad 1M\\ 距離 $=\sqrt{%s^2+%d^2}=%s$ m \quad 1A' % (sf(Bpy - Ay - 1.0, 2), sf(Bpy - Ay - 1.0, 2), Bx - Ax, sf(dAB2, 2)),
      r'A moves 1.0 m closer, so the perpendicular separation from B$\,’$ $=%s$ m \quad 1M\\ Distance $=\sqrt{%s^2+%d^2}=%s$ m \quad 1A' % (sf(Bpy - Ay - 1.0, 2), sf(Bpy - Ay - 1.0, 2), Bx - Ax, sf(dAB2, 2)), '1M+1A')],
   cap_zh='圖 17', cap_en='Figure 17', fig=gridAB('zh'))

sq(I, 1, r'一名學生拿着一張印有「PHYSICS」的卡紙，印字的一面向着一塊豎直的平面鏡。圖 18 中 P、Q、R、S 為四種寫法（以「PHYSICS」示範）。',
   r'A student holds a card printed with “PHYSICS”, with the printed side facing a vertical plane mirror. P, Q, R and S in Figure 18 show four forms of the word.',
   [P(1, 2, r'學生在鏡中看見哪一種寫法？', r'Which form does the student see in the mirror?',
      r'Q \quad 1', r'Q \quad 1', '1'),
    P(1, 2, r'甚麼是「左右倒轉」？', r'What is meant by “lateral inversion”?',
      r'像的左右兩邊與物體的左右兩邊互換（但上下不變）。 \quad 1', r'The left and right sides of the image are interchanged compared with the object (top and bottom unchanged). \quad 1', '1'),
    P(1, 2, r'寫出一個由三個或以上大楷字母組成、在鏡中看來與原來寫法完全相同的英文字。', r'Write an English word of three or more capital letters that looks exactly the same in the mirror.',
      r'例如 WOW、MUM、TOOT（字母次序前後對稱，而每個字母都左右對稱）。 \quad 1', r'e.g. WOW, MUM, TOOT (symmetrical letter order, and every letter left-right symmetrical). \quad 1', '1')],
   cap_zh='圖 18', cap_en='Figure 18', fig=letters('PHYSICS'))

h7 = 1.62
sq(I, 2, r'一名身高 %s m 的學生站在一塊大平面鏡前 2.0 m，然後慢慢退後至鏡前 4.0 m。' % sf(h7, 3),
   r'A student %s m tall stands 2.0 m in front of a large plane mirror and then slowly walks back to 4.0 m from the mirror.' % sf(h7, 3),
   [P(1, 2, r'學生在鏡前 2.0 m 時，她的像有多高？', r'How tall is her image when she is 2.0 m from the mirror?',
      r'%s m \quad 1' % sf(h7, 3), r'%s m \quad 1' % sf(h7, 3), '1'),
    P(1, 2, r'她退到鏡前 4.0 m 時，她的像的大小有沒有改變？', r'When she is 4.0 m from the mirror, has the size of her image changed?',
      r'沒有改變（仍是 %s m）。 \quad 1' % sf(h7, 3), r'No (still %s m). \quad 1' % sf(h7, 3), '1'),
    P(2, 3, r'她覺得退後時像「變小了」。解釋為何會有這個感覺。', r'She feels that her image “gets smaller” as she walks back. Explain why she has this feeling.',
      r'像與她的距離由 4.0 m 增至 8.0 m， \quad 1\\ 較遠的物體在眼睛所張的角度較小，所以看來較小，但像的實際大小不變。 \quad 1',
      r'The image distance from her increases from 4.0 m to 8.0 m; \quad 1\\ a farther object subtends a smaller angle at the eye, so it looks smaller, although the actual size of the image is unchanged. \quad 1', '1+1')])


def gridPQ(L):
    b = grid(0, 0, 8, 3, s=0.5)
    b += mirror(4.0, 0, 4.0, 3.0, side=-1)
    b += r'\node[above,inner sep=3pt] at (4.0,3.0) {M};'
    b += r'\fill (1.5,0.5) circle (0.06); \node[below,inner sep=2pt] at (1.5,0.5) {P};'
    b += r'\fill (3.0,2.0) circle (0.06); \node[above,inner sep=2pt] at (3.0,2.0) {Q};'
    b += r'\draw[-{Stealth[length=2.2mm]},line width=0.8pt] (1.62,0.62) -- (2.88,1.88);'
    return T(b)


sqr = 0.10
pq_perp = 3 * sqr
pq_par = 3 * sqr
pq_t = 2.0
sq(I, 3, r'圖 19 繪於方格上，每格代表 10 cm。一個細小的物體在 %s s 內由 P 沿直線移到 Q，M 為豎直的平面鏡。' % sf(pq_t, 2),
   r'Figure 19 is drawn on a grid in which each square represents 10 cm. A small object moves in a straight line from P to Q in %s s; M is a vertical plane mirror.' % sf(pq_t, 2),
   [P(2, 3, r'描述 P 的像 P$\,’$ 及 Q 的像 Q$\,’$ 的位置。', r'Describe the positions of the image P$\,’$ of P and the image Q$\,’$ of Q.',
      r'P$\,’$ 在鏡後 50 cm，與 P 同高 \quad 1\\ Q$\,’$ 在鏡後 20 cm，與 Q 同高 \quad 1', r'P$\,’$ is 50 cm behind the mirror, level with P \quad 1\\ Q$\,’$ is 20 cm behind the mirror, level with Q \quad 1', '1+1'),
    P(2, 3, r'求像的平均速率。', r'Find the average speed of the image.',
      r'像的位移 $=\sqrt{30^2+30^2}=%s$ cm \quad 1M\\ 速率 $=\dfrac{%s}{%s}=%s$ m s$^{-1}$ \quad 1A' % (sf(math.hypot(30, 30), 3), sf(math.hypot(pq_perp, pq_par), 3), sf(pq_t, 2), sf(math.hypot(pq_perp, pq_par) / pq_t, 2)),
      r'Displacement of image $=\sqrt{30^2+30^2}=%s$ cm \quad 1M\\ Speed $=\dfrac{%s}{%s}=%s$ m s$^{-1}$ \quad 1A' % (sf(math.hypot(30, 30), 3), sf(math.hypot(pq_perp, pq_par), 3), sf(pq_t, 2), sf(math.hypot(pq_perp, pq_par) / pq_t, 2)), '1M+1A'),
    P(2, 3, r'求物體與像之間的距離減少的平均速率。', r'Find the average rate at which the distance between the object and its image decreases.',
      r'物體與像的距離由 $2\times50=100$ cm 變為 $2\times20=40$ cm，減少 60 cm \quad 1M\\ 速率 $=\dfrac{0.60}{%s}=%s$ m s$^{-1}$ \quad 1A' % (sf(pq_t, 2), sf(2 * pq_perp / pq_t, 2)),
      r'The object-image distance changes from $2\times50=100$ cm to $2\times20=40$ cm, a decrease of 60 cm \quad 1M\\ Rate $=\dfrac{0.60}{%s}=%s$ m s$^{-1}$ \quad 1A' % (sf(pq_t, 2), sf(2 * pq_perp / pq_t, 2)), '1M+1A')],
   cap_zh='圖 19', cap_en='Figure 19', fig=gridPQ('zh'))


def raysfig(L):
    b = mirror(3.0, -0.3, 3.0, 3.3, side=-1)
    b += r'\fill (1.0,1.5) circle (0.07); \node[left,inner sep=3pt] at (1.0,1.5) {O};'
    b += ray(1.0, 1.5, 3.0, 2.5) + ray(3.0, 2.5, 0.6, 3.7)
    b += ray(1.0, 1.5, 3.0, 0.5) + ray(3.0, 0.5, 0.6, -0.7)
    b += dash(3.0, 2.5, 5.0, 1.5) + dash(3.0, 0.5, 5.0, 1.5)
    b += r'\node[above left,inner sep=2pt] at (3.0,2.55) {X}; \node[below left,inner sep=2pt] at (3.0,0.45) {Y};'
    b += r'\fill (5.0,1.5) circle (0.07); \node[right,inner sep=3pt] at (5.0,1.5) {I};'
    b += r'\draw[dotted] (1.0,1.5) -- (5.0,1.5); \node[below left,inner sep=2pt,font=\footnotesize] at (3.0,1.5) {N};'
    return T(b)


sq(I, 2, r'圖 20 中，由點物體 O 發出的兩條光線在平面鏡上的 X 和 Y 反射。虛線是反射光線向鏡後的延長線，相交於 I。N 是 OI 與鏡面的交點。',
   r'In Figure 20, two rays from a point object O are reflected at X and Y on a plane mirror. The dashed lines are the backward extensions of the reflected rays, which meet at I. N is the point where OI meets the mirror.',
   [P(2, 3, r'解釋為何 I 是虛像。', r'Explain why I is a virtual image.',
      r'反射光線只是看來由 I 發出， \quad 1\\ 並沒有光真正經過 I（只有延長線相交），所以 I 不能投射在屏幕上。 \quad 1',
      r'The reflected rays only appear to come from I; \quad 1\\ no light actually passes through I (only the extensions meet there), so it cannot be caught on a screen. \quad 1', '1+1'),
    P(2, 3, r'利用反射定律，說明為何 ON $=$ NI。', r'Using the laws of reflection, explain why ON $=$ NI.',
      r'入射角 = 反射角，所以 $\angle$OXN $=\angle$IXN（反射光線的延長線與鏡所成的角等於入射光線與鏡所成的角） \quad 1\\ 三角形 OXN 與 IXN 中 XN 共用、在 N 都是直角，兩三角形全等，所以 ON $=$ NI。 \quad 1',
      r'Angle of incidence = angle of reflection, so $\angle$OXN $=\angle$IXN (the extension of the reflected ray makes the same angle with the mirror as the incident ray) \quad 1\\ Triangles OXN and IXN share XN and both have a right angle at N, so they are congruent and ON $=$ NI. \quad 1', '1+1'),
    P(1, 2, r'一名學生在 I 放一塊屏幕。屏幕上會否出現 O 的像？', r'A student places a screen at I. Will an image of O appear on the screen?',
      r'不會（虛像不能投射在屏幕上；而且屏幕在鏡後，光到達不了）。 \quad 1', r'No (a virtual image cannot be formed on a screen; the screen is behind the mirror where the light does not reach). \quad 1', '1')],
   cap_zh='圖 20', cap_en='Figure 20', fig=raysfig('zh'))

s10 = 1.2
sq(I, 2, r'一名學生站在一塊平面鏡前 %s m，用手機（拿在臉前）拍攝鏡中自己的像。她的 T 恤上印有「LOVE」字樣。' % sf(s10, 2),
   r'A student stands %s m in front of a plane mirror and photographs her image in the mirror with a phone held in front of her face. Her T-shirt is printed with the word “LOVE”.' % sf(s10, 2),
   [P(1, 2, r'手機的鏡頭要對焦在多遠？', r'At what distance must the phone’s lens focus?',
      r'$2\times%s=%s$ m \quad 1' % (sf(s10, 2), sf(2 * s10, 2)), r'$2\times%s=%s$ m \quad 1' % (sf(s10, 2), sf(2 * s10, 2)), '1'),
    P(1, 2, r'照片中 T 恤上的字樣怎樣顯示？', r'How does the word on the T-shirt appear in the photo?',
      r'左右倒轉（「EVOL」且每個字母左右倒轉）。 \quad 1', r'Laterally inverted (reversed order, each letter flipped left-right). \quad 1', '1'),
    P(2, 3, r'她再向鏡走近 0.40 m。求鏡頭對焦距離的改變，並說明要調近還是調遠。', r'She then walks 0.40 m closer to the mirror. Find the change in the focusing distance and state whether it becomes nearer or farther.',
      r'新對焦距離 $=2\times(%s-0.40)=%s$ m \quad 1M\\ 調近 %s m \quad 1A' % (sf(s10, 2), sf(2 * (s10 - 0.40), 2), sf(0.80, 2)),
      r'New focusing distance $=2\times(%s-0.40)=%s$ m \quad 1M\\ Nearer by %s m \quad 1A' % (sf(s10, 2), sf(2 * (s10 - 0.40), 2), sf(0.80, 2)), '1M+1A')])


# =====================================================================
#                          成像特點：S（7 題）
# =====================================================================
t1 = 1.75
S(I, 1, 2, 2, r'一名學生站在一塊豎直平面鏡前 %s m。求她與她的像的距離。' % sf(t1, 3),
  r'A student stands %s m in front of a vertical plane mirror. Find the distance between her and her image.' % sf(t1, 3),
  r'像在鏡後 %s m \quad 1M\\ 距離 $=2\times%s=%s$ m \quad 1A' % (sf(t1, 3), sf(t1, 3), sf(2 * t1, 3)),
  r'The image is %s m behind the mirror \quad 1M\\ Distance $=2\times%s=%s$ m \quad 1A' % (sf(t1, 3), sf(t1, 3), sf(2 * t1, 3)))

t2o, t2m = 40, 12
S(I, 1, 2, 3, r'一枝蠟燭放在平面鏡前 %d cm。把鏡向蠟燭移近 %d cm（鏡面保持平行）。求蠟燭與它的像的新距離。' % (t2o, t2m),
  r'A candle is %d cm in front of a plane mirror. The mirror is moved %d cm towards the candle (staying parallel). Find the new distance between the candle and its image.' % (t2o, t2m),
  r'新物距 $=%d-%d=%d$ cm \quad 1M\\ 距離 $=2\times%d=%d$ cm \quad 1A' % (t2o, t2m, t2o - t2m, t2o - t2m, 2 * (t2o - t2m)),
  r'New object distance $=%d-%d=%d$ cm \quad 1M\\ Distance $=2\times%d=%d$ cm \quad 1A' % (t2o, t2m, t2o - t2m, t2o - t2m, 2 * (t2o - t2m)))

t3d, t3v, t3t = 5.0, 1.1, 2.0
S(I, 2, 2, 3, r'一名學生起初在平面鏡前 %s m，然後以 %s m s$^{-1}$ 的速率垂直走向鏡，歷時 %s s。求這時他與他的像的距離。' % (sf(t3d, 2), sf(t3v, 2), sf(t3t, 2)),
  r'A student is initially %s m in front of a plane mirror. He then walks perpendicularly towards it at %s m s$^{-1}$ for %s s. Find the distance between him and his image at this moment.' % (sf(t3d, 2), sf(t3v, 2), sf(t3t, 2)),
  r'與鏡距離 $=%s-%s\times%s=%s$ m \quad 1M\\ 與像距離 $=2\times%s=%s$ m \quad 1A' % (sf(t3d, 2), sf(t3v, 2), sf(t3t, 2), sf(t3d - t3v * t3t, 2), sf(t3d - t3v * t3t, 2), sf(2 * (t3d - t3v * t3t), 2)),
  r'Distance from mirror $=%s-%s\times%s=%s$ m \quad 1M\\ Distance from image $=2\times%s=%s$ m \quad 1A' % (sf(t3d, 2), sf(t3v, 2), sf(t3t, 2), sf(t3d - t3v * t3t, 2), sf(t3d - t3v * t3t, 2), sf(2 * (t3d - t3v * t3t), 2)))

t4p, t4m = 0.80, 0.30
t4i = t4p + 2 * t4m  # 像相對地面：x_i = 2x_m - x_p
S(I, 2, 2, 3, r'一塊平面鏡以 %s m s$^{-1}$ 的速率垂直移離一名學生，同時學生以 %s m s$^{-1}$ 的速率跟着鏡走（兩者同方向）。求學生的像相對於地面的速率。' % (sf(t4m, 2), sf(t4p, 2)),
  r'A plane mirror moves perpendicularly away from a student at %s m s$^{-1}$, while the student follows the mirror at %s m s$^{-1}$ (both in the same direction). Find the speed of the student’s image relative to the ground.' % (sf(t4m, 2), sf(t4p, 2)),
  r'像的位置 $=2\times$（鏡的位置）$-$（學生的位置），所以 $v_{\text{像}}=2\times%s-%s$ \quad 1M\\ $=%s$ m s$^{-1}$（與學生的方向相反） \quad 1A' % (sf(t4m, 2), sf(t4p, 2), sf(abs(2 * t4m - t4p), 2)),
  r'Position of image $=2\times$(position of mirror) $-$ (position of student), so $v_{\text{image}}=2\times%s-%s$ \quad 1M\\ $=%s$ m s$^{-1}$ (opposite to the student’s direction) \quad 1A' % (sf(t4m, 2), sf(t4p, 2), sf(abs(2 * t4m - t4p), 2)))

t5 = 0.35
S(I, 2, 2, 2, r'一名學生用手機拍攝鏡中手機自己的像，手機鏡頭在平面鏡前 %s m。鏡頭要對焦在多遠？' % sf(t5, 2),
  r'A student photographs the image of her phone in a plane mirror; the phone’s lens is %s m in front of the mirror. At what distance must the lens focus?' % sf(t5, 2),
  r'像在鏡後 %s m \quad 1M\\ 對焦距離 $=2\times%s=%s$ m \quad 1A' % (sf(t5, 2), sf(t5, 2), sf(2 * t5, 2)),
  r'The image is %s m behind the mirror \quad 1M\\ Focusing distance $=2\times%s=%s$ m \quad 1A' % (sf(t5, 2), sf(t5, 2), sf(2 * t5, 2)))

t6v, t6a = 0.80, 60
t6 = 2 * t6v * math.sin(math.radians(t6a))
S(I, 3, 3, 4, r'一個球以 %s m s$^{-1}$ 的速率在地上滾向一塊豎直的大平面鏡，滾動方向與鏡面成 $%d^\circ$。求球與它的像之間的距離減少的速率。' % (sf(t6v, 2), t6a),
  r'A ball rolls on the floor towards a large vertical plane mirror at %s m s$^{-1}$, its direction making $%d^\circ$ with the mirror surface. Find the rate at which the distance between the ball and its image decreases.' % (sf(t6v, 2), t6a),
  r'垂直於鏡的速度分量 $=%s\sin%d^\circ=%s$ m s$^{-1}$ \quad 1M\\ 像的垂直分量大小相同、方向相反（平行分量相同） \quad 1M\\ 距離減少的速率 $=2\times%s=%s$ m s$^{-1}$ \quad 1A' % (sf(t6v, 2), t6a, sf(t6 / 2, 3), sf(t6 / 2, 3), sf(t6, 3)),
  r'Velocity component perpendicular to the mirror $=%s\sin%d^\circ=%s$ m s$^{-1}$ \quad 1M\\ The image has an equal and opposite perpendicular component (same parallel component) \quad 1M\\ Rate of decrease $=2\times%s=%s$ m s$^{-1}$ \quad 1A' % (sf(t6v, 2), t6a, sf(t6 / 2, 3), sf(t6 / 2, 3), sf(t6, 3)))

t7a, t7b, t7s = 0.7, 1.7, 1.8
assert abs(math.hypot(t7a + t7b, t7s) - 3.0) < 1e-9
t7 = math.hypot(t7a + t7b, t7s)
S(I, 2, 2, 3, r'學生甲站在一塊大平面鏡前 %s m，學生乙站在鏡前 %s m，沿與鏡面平行的方向量度，兩人相距 %s m。求甲與乙的像的距離。' % (sf(t7a, 2), sf(t7b, 2), sf(t7s, 2)),
  r'Student A stands %s m in front of a large plane mirror and student B stands %s m in front of it; measured parallel to the mirror they are %s m apart. Find the distance between A and B’s image.' % (sf(t7a, 2), sf(t7b, 2), sf(t7s, 2)),
  r'垂直於鏡的距離 $=%s+%s=%s$ m \quad 1M\\ 距離 $=\sqrt{%s^2+%s^2}=%s$ m \quad 1A' % (sf(t7a, 2), sf(t7b, 2), sf(t7a + t7b, 2), sf(t7a + t7b, 2), sf(t7s, 2), sf(t7, 2)),
  r'Perpendicular separation $=%s+%s=%s$ m \quad 1M\\ Distance $=\sqrt{%s^2+%s^2}=%s$ m \quad 1A' % (sf(t7a, 2), sf(t7b, 2), sf(t7a + t7b, 2), sf(t7a + t7b, 2), sf(t7s, 2), sf(t7, 2)))


_finalize()


def _selfcheck():
    from collections import Counter
    assert len(Q) == 100, len(Q)
    cnt = Counter((q['topic'], q['kind']) for q in Q)
    assert cnt == Counter({('app', 'MC'): 33, ('app', 'SQ'): 20, ('app', 'S'): 13,
                           ('image', 'MC'): 17, ('image', 'SQ'): 10, ('image', 'S'): 7}), cnt
    for i, q in enumerate(Q):
        assert q['diff'] in (1, 2, 3)
        assert q['topic'] in TOPICS
        for k in ('zh', 'en'):
            assert '上題' not in q[k] and 'previous question' not in q[k], i
        if q['kind'] == 'MC':
            for L in ('zh', 'en'):
                o = q.get('opts_' + L) or q['opts']
                assert len(o) == 4 and len(set(o)) == 4, (i, o)
                for x in o:
                    assert '以上皆' not in x and 'All of the above' not in x
            assert q['answer'] == 'ABCD'[q.pop('_chk_i')]
        elif q['kind'] == 'SQ':
            assert 2 <= len(q['parts']) <= 4, i
            assert 2 <= sum(p['marks'] for p in q['parts']) <= 8, i
        else:
            assert 2 <= q['marks'] <= 3, i
    # 數值重算
    assert abs(per_I - 12.85) < 1e-9 and sf(lk_x, 2) == '3.0' and cor_n == 6
    assert sf(u7s, 3) == '3.36' and sf(x13, 2) == '3.2' and abs(d_eye - 2.8) < 1e-9
    assert sf(dAB, 2) == '5.0' and sf(i11, 2) == '5.0' and abs(i17 - 4.0) < 1e-9
    assert sf(i13, 2) == '0.60' and abs(sep17 - 0.9) < 1e-9 and abs(u13 - 10) < 1e-9
    d = Counter(q['diff'] for q in Q)
    a = Counter(q['answer'] for q in Q if q['kind'] == 'MC')
    figs_ = sum(1 for q in Q if q.get('fig') or q.get('fig_zh'))
    sqf = sum(1 for q in Q if q['kind'] == 'SQ' and (q.get('fig') or q.get('fig_zh')))
    return dict(diff=dict(sorted(d.items())), ans=dict(sorted(a.items())), figs=figs_, sq_with_fig=sqf)


_R = _selfcheck()
if __name__ == '__main__':
    print(_R)
