# B5 新題批次 B5-b3：重心與均勻桿（cg）、力矩原理（principle）
import math
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))

TOPICS = {
    'cg': {'zh': '重心與均勻桿', 'en': 'Centre of gravity and uniform rods'},
    'principle': {'zh': '力矩原理', 'en': 'Principle of moments'},
}

g = 9.81
D2R = math.pi / 180


def sind(a):
    return math.sin(a * D2R)


def cosd(a):
    return math.cos(a * D2R)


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


# ---------------- 圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round,>={Stealth[length=2.3mm]}]'
END = r'\end{tikzpicture}'
W = {'zh': {'wall': '牆', 'hinge': '鉸鏈', 'pivot': '支點', 'nut': '螺帽', 'axle': '軸', 'top': '俯視圖',
            'ground': '地面', 'rope': '繩', 'door': '門', 'sign': '招牌', 'post': '柱', 'wind': '風力',
            'gate': '閘門', 'pedal': '踏板', 'crank': '曲柄', 'lamp': '燈', 'rod': '桿'},
     'en': {'wall': 'wall', 'hinge': 'hinge', 'pivot': 'pivot', 'nut': 'nut', 'axle': 'axle', 'top': 'top view',
            'ground': 'ground', 'rope': 'rope', 'door': 'door', 'sign': 'sign', 'post': 'post', 'wind': 'wind',
            'gate': 'gate', 'pedal': 'pedal', 'crank': 'crank', 'lamp': 'lamp', 'rod': 'rod'}}


def ground(x1, x2, y=0.0):
    s = r'\draw[thick] (%.2f,%.2f) -- (%.2f,%.2f);' % (x1, y, x2, y)
    x = x1 + 0.1
    while x <= x2 + 1e-9:
        s += r'\draw[thin] (%.2f,%.2f) -- (%.2f,%.2f);' % (x, y, x - 0.15, y - 0.15)
        x += 0.25
    return s


def wall(x, y1, y2, side='left'):
    """豎直牆；side='left' 斜線畫在牆左邊。"""
    k = -1 if side == 'left' else 1
    s = r'\draw[thick] (%.2f,%.2f) -- (%.2f,%.2f);' % (x, y1, x, y2)
    y = y1 + 0.1
    while y <= y2 + 1e-9:
        s += r'\draw[thin] (%.2f,%.2f) -- (%.2f,%.2f);' % (x, y, x + 0.15 * k, y - 0.15)
        y += 0.25
    return s


def pivot(x, y, lab=None, pos='below'):
    s = r'\filldraw[fill=gray!30,draw=black,thick] (%.3f,%.3f) -- (%.3f,%.3f) -- (%.3f,%.3f) -- cycle;' % (
        x, y, x - 0.25, y - 0.45, x + 0.25, y - 0.45)
    s += ground(x - 0.55, x + 0.55, y - 0.45)
    if lab:
        s += r'\node[left,inner sep=3pt] at (%.3f,%.3f) {%s};' % (x - 0.2, y - 0.25, lab)
    return s


def rod(x1, x2, y=0.0, h=0.14):
    return r'\filldraw[fill=gray!15,draw=black,thick] (%.3f,%.3f) rectangle (%.3f,%.3f);' % (x1, y - h / 2, x2, y + h / 2)


def arr(x, y, dx, dy, lab=None, pos=None, opt='very thick'):
    if pos is None:
        if abs(dy) >= abs(dx):
            pos = 'above' if dy > 0 else 'below'
        else:
            pos = 'right' if dx > 0 else 'left'
    s = r'\draw[->,%s] (%.3f,%.3f) -- (%.3f,%.3f)' % (opt, x, y, x + dx, y + dy)
    if lab:
        s += r' node[%s,inner sep=2pt] {%s}' % (pos, lab)
    return s + ';'


def arrp(x, y, ang, ln, lab=None, pos=None):
    return arr(x, y, ln * cosd(ang), ln * sind(ang), lab, pos)


def dimh(x1, x2, y, lab, pos='below'):
    return (r'\draw[gray] (%.3f,%.3f) -- (%.3f,%.3f) (%.3f,%.3f) -- (%.3f,%.3f);' % (x1, y - 0.15, x1, y + 0.15, x2, y - 0.15, x2, y + 0.15) +
            r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (%.3f,%.3f) -- (%.3f,%.3f) node[midway,%s,inner sep=2pt] {%s};' % (x1, y, x2, y, pos, lab))


def dimv(x, y1, y2, lab, pos='right'):
    return (r'\draw[gray] (%.3f,%.3f) -- (%.3f,%.3f) (%.3f,%.3f) -- (%.3f,%.3f);' % (x - 0.15, y1, x + 0.15, y1, x - 0.15, y2, x + 0.15, y2) +
            r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (%.3f,%.3f) -- (%.3f,%.3f) node[midway,%s,inner sep=2pt] {%s};' % (x, y1, x, y2, pos, lab))


def dot(x, y, lab=None, pos='below left'):
    s = r'\fill (%.3f,%.3f) circle (1.8pt);' % (x, y)
    if lab:
        s += r'\node[%s,inner sep=2pt] at (%.3f,%.3f) {%s};' % (pos, x, y, lab)
    return s


def angarc(x, y, a1, a2, r, lab, lr=None):
    lr = lr or r + 0.3
    am = (a1 + a2) / 2
    return (r'\draw (%.3f,%.3f) arc[start angle=%.1f,end angle=%.1f,radius=%.3f];' % (x + r * cosd(a1), y + r * sind(a1), a1, a2, r) +
            r'\node at (%.3f,%.3f) {%s};' % (x + lr * cosd(am), y + lr * sind(am), lab))


def beam(L, x0, x1, piv=None, forces=(), dims=(), hingewall=None, Olab=None, h=0.14):
    """水平桿 x0..x1（cm 座標）。piv：支點 x；hingewall='left'/'right' 一端以鉸鏈連牆。
    forces: (x, 'u'/'d', 長度, 標籤)；dims: (x1, x2, 標籤, y)。"""
    s = PIC + rod(x0, x1, 0, h)
    if piv is not None:
        s += pivot(piv, -h / 2)
        if Olab:
            s += r'\node[above,inner sep=3pt] at (%.3f,%.3f) {%s};' % (piv, h / 2, Olab)
    if hingewall:
        xw = x0 if hingewall == 'left' else x1
        s += wall(xw, -1.0, 1.0, 'left' if hingewall == 'left' else 'right')
        s += r'\draw[thick,fill=white] (%.3f,0) circle (0.08);' % xw
        if Olab:
            s += r'\node[above %s,inner sep=2pt] at (%.3f,%.3f) {%s};' % ('right' if hingewall == 'left' else 'left', xw, h / 2, Olab)
    for f in forces:
        x, d, ln, lab = f[:4]
        pos = f[4] if len(f) > 4 else 'above'
        if d == 'd':
            s += r'\draw[->,very thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (x, h / 2 + ln, x, h / 2)
            if lab:
                s += r'\node[%s,inner sep=2pt] at (%.3f,%.3f) {%s};' % (pos, x, h / 2 + ln, lab)
        elif d == 'u':
            s += arr(x, h / 2, 0, ln, lab, pos)
        else:  # 角度（度），由作用點出發
            s += arrp(x, 0, d, ln, lab, pos)
    for d in dims:
        s += dimh(d[0], d[1], d[3], d[2])
    return s + END


def grid(nx, ny, O, forces, s=0.6, Olab='O', extra=''):
    """正方形方格（每格 s cm）。O=(i,j)；forces: (i, j, di, dj, 標籤, 位置)，箭咀由作用點出發。"""
    b = PIC + r'\draw[gray!55,step=%.2f] (0,0) grid (%.2f,%.2f);' % (s, nx * s, ny * s)
    ox, oy = O[0] * s, O[1] * s
    b += r'\draw[thick,fill=white] (%.3f,%.3f) circle (0.09);' % (ox, oy)
    b += r'\node[below left,inner sep=1pt,fill=white] at (%.3f,%.3f) {%s};' % (ox - 0.11, oy - 0.11, Olab)
    for f in forces:
        i, j, di, dj, lab = f[:5]
        pos = f[5] if len(f) > 5 else None
        b += r'\fill (%.3f,%.3f) circle (1.6pt);' % (i * s, j * s)
        b += r'\draw[->,very thick] (%.3f,%.3f) -- (%.3f,%.3f)' % (i * s, j * s, (i + di) * s, (j + dj) * s)
        if lab:
            if pos is None:
                pos = ('above' if dj > 0 else 'below') if abs(dj) >= abs(di) else ('right' if di > 0 else 'left')
            b += r' node[%s,inner sep=2pt,fill=white] {%s}' % (pos, lab)
        b += ';'
    return b + extra + END


def spanner(L, ang_rod, Lc, fang, Flab, Llab, alab=None, nutlab=True):
    """扳手：螺帽 O 在原點，手柄沿 ang_rod 方向長 Lc；力在末端，方向角 fang（絕對角）。alab：力與手柄夾角標示。"""
    s = PIC
    hexa = ' -- '.join('(%.3f,%.3f)' % (0.38 * cosd(30 + 60 * k), 0.38 * sind(30 + 60 * k)) for k in range(6))
    s += r'\filldraw[fill=gray!30,draw=black,thick] %s -- cycle;' % hexa
    ex, ey = Lc * cosd(ang_rod), Lc * sind(ang_rod)
    nx, ny = -sind(ang_rod) * 0.16, cosd(ang_rod) * 0.16
    sx, sy = 0.5 * cosd(ang_rod), 0.5 * sind(ang_rod)
    s += r'\filldraw[fill=gray!15,draw=black,thick] (%.3f,%.3f) -- (%.3f,%.3f) -- (%.3f,%.3f) -- (%.3f,%.3f) -- cycle;' % (
        sx + nx, sy + ny, ex + nx, ey + ny, ex - nx, ey - ny, sx - nx, sy - ny)
    s += dot(0, 0)
    s += r'\node[above,inner sep=3pt] at (0,0.33) {O};'
    if nutlab:
        s += r'\node[left,inner sep=4pt] at (-0.38,0) {%s};' % W[L]['nut']
    s += arrp(ex, ey, fang, 1.5, Flab)
    if alab:
        s += r'\draw[dashed,gray] (%.3f,%.3f) -- (%.3f,%.3f);' % (ex, ey, ex + 1.1 * cosd(ang_rod), ey + 1.1 * sind(ang_rod))
        a1, a2 = sorted([ang_rod, fang])
        s += angarc(ex, ey, a1, a2, 0.6, alab, 0.95)
    # 長度標示（平行於手柄，在另一邊）
    off = -0.55
    ux, uy = -sind(ang_rod) * off, cosd(ang_rod) * off
    s += r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (%.3f,%.3f) -- (%.3f,%.3f) node[midway,%s,inner sep=2pt] {%s};' % (
        ux, uy, ex + ux, ey + uy, 'below' if ang_rod < 45 else 'right', Llab)
    return s + END


def tiltrod(L, ang, Lc, flist, Llab, base='hinge', alab=None, wallside=None, extra=''):
    """以 O 為轉軸的斜桿，與水平成 ang。flist: (沿桿比例 t, 力方向角, 長度, 標籤, 位置)。base='hinge' 地面鉸鏈，'wall' 牆上鉸鏈。"""
    s = PIC
    ex, ey = Lc * cosd(ang), Lc * sind(ang)
    if base == 'ground':
        s += ground(-0.8, max(ex, 0) + 1.0, 0)
    elif base == 'wall':
        side = wallside or ('left' if ex > 0 else 'right')
        s += wall(0, -1.0, max(ey, 0) + 0.8, side)
    s += r'\draw[line width=2.4pt] (0,0) -- (%.3f,%.3f);' % (ex, ey)
    s += r'\draw[thick,fill=white] (0,0) circle (0.09); \node[%s,inner sep=3pt] at (0,0) {O};' % ('below right' if base == 'wall' else 'below')
    s += r'\draw[dashed,gray] (0,0) -- (%.3f,0);' % (1.4 if ex > 0 else -1.4)
    if alab:
        if ex > 0:
            s += angarc(0, 0, 0, ang, 0.8, alab, 1.15)
        else:
            s += angarc(0, 0, ang, 180, 0.8, alab, 1.15)
    for f in flist:
        t, fa, ln, lab = f[:4]
        pos = f[4] if len(f) > 4 else None
        px, py = t * ex, t * ey
        s += dot(px, py)
        s += arrp(px, py, fa, ln, lab, pos)
    # 長度標示（桿的上方）
    ux, uy = -sind(ang) * 0.45, cosd(ang) * 0.45
    if ex < 0:
        ux, uy = -ux, -uy
    s += r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (%.3f,%.3f) -- (%.3f,%.3f) node[midway,%s,inner sep=2pt] {%s};' % (
        ux, uy, ex + ux, ey + uy, 'above left' if ex > 0 else 'above right', Llab)
    return s + extra + END


def topdoor(L, Lc, forces, lab='door', dims=(), Hlab='H'):
    """俯視圖：門由鉸鏈 H 向右伸展 Lc。forces: (x, 方向角, 長度, 標籤, 位置)。"""
    s = PIC + wall(0, -1.4, 1.4, 'left')
    s += r'\filldraw[fill=gray!15,draw=black,thick] (0,-0.07) rectangle (%.3f,0.07);' % Lc
    s += r'\draw[thick,fill=white] (0,0) circle (0.09); \node[above right,inner sep=2pt] at (0.05,0.1) {%s};' % Hlab
    s += r'\node[above,inner sep=2pt] at (%.3f,0.1) {%s};' % (Lc * 0.25, W[L][lab])
    for f in forces:
        x, fa, ln, lb = f[:4]
        pos = f[4] if len(f) > 4 else None
        s += dot(x, 0)
        s += arrp(x, 0, fa, ln, lb, pos)
    for d in dims:
        s += dimh(d[0], d[1], d[3], d[2])
    s += r'\node[font=\footnotesize] at (%.3f,-2.3) {（%s）};' % (Lc / 2, W[L]['top']) if L == 'zh' else r'\node[font=\footnotesize] at (%.3f,-2.3) {(%s)};' % (Lc / 2, W[L]['top'])
    return s + END


def table(rows, cw=1.4, hw=2.6, rh=0.62):
    """rows: [(標題, [值...]), ...]。"""
    ncol = len(rows[0][1]) + 1
    Wd = hw + (ncol - 1) * cw
    H = rh * len(rows)
    b = PIC + r'\draw (0,0) rectangle (%.2f,%.2f);' % (Wd, -H)
    for r in range(1, len(rows)):
        b += r'\draw (0,%.2f) -- (%.2f,%.2f);' % (-r * rh, Wd, -r * rh)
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


def mc(diff, topic, zh, en, correct, wrong, letter, why_zh, why_en, **kw):
    pos = 'ABCD'.index(letter)
    opts = list(wrong)
    opts.insert(pos, correct)
    assert len(opts) == 4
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


def st(n):
    m = {'1': ('只有 (1)', '(1) only'), '2': ('只有 (2)', '(2) only'), '3': ('只有 (3)', '(3) only'),
         '12': ('只有 (1) 和 (2)', '(1) and (2) only'), '13': ('只有 (1) 和 (3)', '(1) and (3) only'),
         '23': ('只有 (2) 和 (3)', '(2) and (3) only'), '123': ('(1)、(2) 和 (3)', '(1), (2) and (3)')}
    return m[n]


def sq(diff, topic, zh, en, parts, **kw):
    d = {'kind': 'SQ', 'diff': diff, 'topic': topic, 'zh': zh, 'en': en, 'parts': parts}
    d.update(kw)
    return d


def P(marks, lines, zh, en, ms_zh, ms_en, mark, **kw):
    d = {'marks': marks, 'lines': lines, 'zh': zh, 'en': en, 'ms_zh': ms_zh, 'ms_en': ms_en, 'mark': mark}
    d.update(kw)
    return d


def s(diff, topic, marks, lines, zh, en, ans_zh, ans_en, **kw):
    d = {'kind': 'S', 'diff': diff, 'topic': topic, 'marks': marks, 'lines': lines, 'zh': zh, 'en': en,
         'ans_zh': ans_zh, 'ans_en': ans_en}
    d.update(kw)
    return d


def NM(x, n=3):
    return sf(x, n) + ' N m'


def cw(L, c):
    return {'zh': ('順時針' if c else '逆時針'), 'en': ('clockwise' if c else 'anticlockwise')}[L]


def mcw(x, c, n=2):
    """('4.0 N m（逆時針）', '4.0 N m anticlockwise')"""
    return ('%s N m（%s）' % (sf(x, n), cw('zh', c)), '%s N m %s' % (sf(x, n), cw('en', c)))


Q = []

# ---------------- 本批新圖件 ----------------
W['zh'].update({'steel': '鋼', 'wood': '木', 'table': '桌', 'roof': '屋頂', 'elbow': '肘', 'bus': '巴士',
                'handle': '手柄', 'head': '錘頭', 'wheel': '車輪', 'lamp': '燈', 'base': '底座'})
W['en'].update({'steel': 'steel', 'wood': 'wood', 'table': 'table', 'roof': 'roof', 'elbow': 'elbow', 'bus': 'bus',
                'handle': 'handle', 'head': 'head', 'wheel': 'wheel', 'lamp': 'lamp', 'base': 'base'})


def ceil(x1, x2, y):
    s = r'\draw[thick] (%.2f,%.2f) -- (%.2f,%.2f);' % (x1, y, x2, y)
    x = x1 + 0.1
    while x <= x2 + 1e-9:
        s += r'\draw[thin] (%.2f,%.2f) -- (%.2f,%.2f);' % (x, y, x + 0.15, y + 0.15)
        x += 0.25
    return s


def hang(x, ytop, lab, ln=0.55, side='right'):
    yb = ytop - ln
    s = r'\draw (%.3f,%.3f) -- (%.3f,%.3f);' % (x, ytop, x, yb)
    s += r'\filldraw[fill=gray!40,draw=black] (%.3f,%.3f) rectangle (%.3f,%.3f);' % (x - 0.22, yb, x + 0.22, yb - 0.4)
    if lab:
        s += r'\node[%s,inner sep=3pt] at (%.3f,%.3f) {%s};' % (side, x + (0.22 if side == 'right' else -0.22), yb - 0.2, lab)
    return s


def mrule(piv=None, loads=(), marks=(), sc=0.08, susp=None, ups=(), extra=''):
    """米尺（0–100 cm 刻度）。piv：刀口（cm）；susp：吊繩（cm）；loads：(cm, 標籤[, 'left'/'right'])；ups：(cm, 標籤)。"""
    Lx = 100 * sc
    s = PIC + rod(0, Lx, 0, 0.22)
    for k in range(0, 101, 10):
        s += r'\draw (%.3f,0.11) -- (%.3f,%.3f);' % (k * sc, k * sc, 0.11 - (0.12 if k % 50 == 0 else 0.07))
    for m in marks:
        an = 'above'
        if isinstance(m, tuple):
            m, an = m
        y = -0.11 if an.startswith('below') else 0.11
        s += r'\node[%s,inner sep=2pt,font=\footnotesize] at (%.3f,%.3f) {%s cm};' % (an, m * sc, y, '%g' % m)
    if piv is not None:
        s += pivot(piv * sc, -0.11)
    if susp is not None:
        x = susp * sc
        s += r'\draw[thick] (%.3f,0.11) -- (%.3f,1.3);' % (x, x) + ceil(x - 0.8, x + 0.8, 1.3)
    for f in loads:
        x, lab = f[:2]
        side = f[2] if len(f) > 2 else 'right'
        s += hang(x * sc, -0.11, lab, side=side)
    for f in ups:
        x, lab = f[:2]
        s += arr(x * sc, 0.11, 0, 0.9, lab, 'above')
    return s + extra + END


def hingerod(Lr, sc, strings=(), loads=(), dims=(), Olab='O', Alab=None, wh=1.5):
    """左端以鉸鏈連牆的水平桿。strings：(m, 標籤) 豎直繩；loads：(m, 標籤[, 長度]) 向下的力；dims：(m1, m2, y, 標籤)。"""
    x = Lr * sc
    s = PIC + wall(0, -1.3, wh + 0.2, 'left') + rod(0, x, 0)
    s += r'\draw[thick,fill=white] (0,0) circle (0.08); \node[above right,inner sep=3pt] at (0,0.05) {%s};' % Olab
    if Alab:
        s += r'\node[right,inner sep=3pt] at (%.3f,0) {%s};' % (x, Alab)
    for p, lab in strings:
        xs = p * sc
        s += r'\draw[thick] (%.3f,0.07) -- (%.3f,%.3f);' % (xs, xs, wh) + ceil(xs - 0.5, xs + 0.5, wh)
        if lab:
            s += r'\node[right,inner sep=2pt] at (%.3f,%.3f) {%s};' % (xs, wh * 0.55, lab)
    for f in loads:
        p, lab = f[:2]
        ln = f[2] if len(f) > 2 else 0.8
        xs = p * sc
        s += r'\draw[->,very thick] (%.3f,-0.07) -- (%.3f,%.3f) node[below,inner sep=2pt] {%s};' % (xs, xs, -0.07 - ln, lab)
    for d in dims:
        s += dimh(d[0] * sc, d[1] * sc, d[2], d[3])
    return s + END


def ledge(L, Lp, over, sc, loads=(), dims=(), what='wall', Elab='E'):
    """均勻木板放在牆／桌／屋頂上，伸出邊緣 E 的長度 over（m）。loads：(離 E 的位置 m, 標籤)；dims：(m1, m2, 標籤, y)。"""
    x0 = (over - Lp) * sc
    xe = over * sc
    wl = x0 - 0.4
    s = PIC + r'\filldraw[fill=gray!20,draw=black,thick] (%.3f,-1.5) rectangle (0,0);' % wl
    s += ground(wl - 0.3, xe + 0.6, -1.5)
    s += r'\node at (%.3f,-0.8) {%s};' % (wl / 2, W[L][what])
    s += rod(x0, xe, 0.07, 0.14)
    s += r'\fill (0,0) circle (1.6pt); \node[below right,inner sep=2pt] at (0,0) {%s};' % Elab
    for p, lab in loads:
        xs = p * sc
        s += r'\draw[->,very thick] (%.3f,%.3f) -- (%.3f,0.14); \node[above,inner sep=2pt] at (%.3f,%.3f) {%s};' % (xs, 0.94, xs, xs, 0.94, lab)
    for d in dims:
        s += dimh(d[0] * sc, d[1] * sc, d[3], d[2], 'above' if d[3] > 0 else 'below')
    return s + END


def _rot(x, y, th):
    c, s_ = cosd(th), sind(th)
    return (x * c + y * s_, -x * s_ + y * c)


def tblock(w, h, th, sc, cgh=None, x0=0.0, Glab='G', Plab='P', alab=None, wlab=None, hlab=None, name=None, inner=None):
    """均勻長方體以右下邊 P 為軸順時針傾側 th 度。回傳 TikZ 片段（不含 PIC）。"""
    cgh = h / 2 if cgh is None else cgh
    pts = [(0, 0), (-w, 0), (-w, h), (0, h)]
    P = [(x0 + _rot(a * sc, b * sc, th)[0], _rot(a * sc, b * sc, th)[1]) for a, b in pts]
    s = r'\filldraw[fill=gray!15,draw=black,thick] ' + ' -- '.join('(%.3f,%.3f)' % p for p in P) + ' -- cycle;'
    gx, gy = _rot(-w / 2 * sc, cgh * sc, th)
    s += r'\fill (%.3f,%.3f) circle (1.8pt); \node[above,inner sep=2pt,font=\footnotesize] at (%.3f,%.3f) {%s};' % (x0 + gx, gy, x0 + gx, gy, Glab)
    s += r'\fill (%.3f,0) circle (1.6pt); \node[below right,inner sep=1pt,fill=white] at (%.3f,-0.05) {%s};' % (x0, x0, Plab) if Plab else r'\fill (%.3f,0) circle (1.6pt);' % x0
    if alab:
        s += angarc(x0, 0, 180 - th, 180, 0.7, alab, 1.45)
    if wlab:
        # 闊度標在方塊內近底邊
        ix, iy = _rot(-w / 2 * sc, 0.25, th)
        s += r'\node[font=\footnotesize] at (%.3f,%.3f) {%s};' % (x0 + ix, iy, wlab)
    if hlab:
        ix, iy = _rot(-w * sc + 0.1, h * sc * 0.72, th)
        s += r'\node[right,font=\footnotesize] at (%.3f,%.3f) {%s};' % (x0 + ix, iy, hlab)
    if inner:
        ix, iy = _rot(-w / 2 * sc, h * sc * 0.78, th)
        s += r'\node at (%.3f,%.3f) {%s};' % (x0 + ix, iy, inner)
    if name:
        s += r'\node[below,inner sep=6pt] at (%.3f,-0.3) {%s};' % (x0 - w * sc / 2, name)
    return s


def lamps(L):
    s = PIC + ground(-1.6, 5.6, 0)
    for x0, bw, nm in ((0.0, 0.7, 'X'), (3.6, 1.7, 'Y')):
        s += r'\filldraw[fill=gray!40,draw=black,thick] (%.2f,0) rectangle (%.2f,0.16);' % (x0 - bw / 2, x0 + bw / 2)
        s += r'\draw[line width=1.6pt] (%.2f,0.16) -- (%.2f,2.6);' % (x0, x0)
        s += r'\filldraw[fill=gray!10,draw=black,thick] (%.2f,2.5) -- (%.2f,2.5) -- (%.2f,3.2) -- (%.2f,3.2) -- cycle;' % (
            x0 - 0.75, x0 + 0.75, x0 + 0.35, x0 - 0.35)
        s += r'\node[below,inner sep=6pt] at (%.2f,-0.1) {%s %s};' % (x0, W[L]['lamp'] if L == 'zh' else 'lamp', nm)
    return s + END


def comprod(L, a, b, sc, la, lb, wa, wb):
    s = PIC
    s += r'\filldraw[fill=gray!55,draw=black,thick] (0,-0.1) rectangle (%.3f,0.1);' % (a * sc)
    s += r'\filldraw[fill=gray!8,draw=black,thick] (%.3f,-0.1) rectangle (%.3f,0.1);' % (a * sc, (a + b) * sc)
    s += r'\node[above,inner sep=3pt] at (%.3f,0.1) {%s};' % (a * sc / 2, la)
    s += r'\node[above,inner sep=3pt] at (%.3f,0.1) {%s};' % ((a + b / 2) * sc, lb)
    s += r'\node[left,inner sep=3pt] at (0,0) {X};'
    s += dimh(0, a * sc, -0.5, wa) + dimh(a * sc, (a + b) * sc, -0.5, wb)
    return s + END


def lamina(rects, nx, ny, s=0.5, Olab='O'):
    """rects：[(x1, y1, x2, y2)] 方格單位；每格 1 cm。"""
    b = PIC + r'\draw[gray!50,step=%.2f] (0,0) grid (%.2f,%.2f);' % (s, nx * s, ny * s)
    for x1, y1, x2, y2 in rects:
        b += r'\fill[gray!35] (%.2f,%.2f) rectangle (%.2f,%.2f);' % (x1 * s, y1 * s, x2 * s, y2 * s)
    for x1, y1, x2, y2 in rects:
        b += r'\draw[gray!50,step=%.2f] (%.2f,%.2f) grid (%.2f,%.2f);' % (s, x1 * s, y1 * s, x2 * s, y2 * s)
    return b


def lamina_end(b, outline, nx, ny, s=0.5, Olab='O'):
    b += r'\draw[very thick] ' + ' -- '.join('(%.2f,%.2f)' % (x * s, y * s) for x, y in outline) + ' -- cycle;'
    for i in range(1, nx + 1):
        b += r'\node[below,font=\footnotesize,inner sep=2pt] at (%.2f,0) {%d};' % (i * s, i)
    for j in range(1, ny + 1):
        b += r'\node[left,font=\footnotesize,inner sep=2pt] at (0,%.2f) {%d};' % (j * s, j)
    b += r'\node[below left,inner sep=1pt] at (-0.15,-0.25) {%s};' % Olab
    b += r'\node[right] at (%.2f,0) {$x$ / cm}; \node[above] at (0,%.2f) {$y$ / cm};' % (nx * s + 0.15, ny * s + 0.1)
    return b + END


def barrow(L, dG, dH, sc, Wlab, Flab, dGlab, dHlab):
    r = 0.42
    s = PIC + ground(-0.8, dH * sc + 0.8, 0)
    s += r'\draw[thick] (0,%.2f) circle (%.2f); \fill (0,%.2f) circle (1.6pt);' % (r, r, r)
    hx, hy = dH * sc, 1.25
    s += r'\draw[line width=1.6pt] (0,%.2f) -- (%.3f,%.3f);' % (r, hx, hy)
    s += r'\filldraw[fill=gray!15,draw=black,thick] (0.25,0.75) -- (2.6,1.05) -- (3.0,1.95) -- (-0.35,1.95) -- cycle;'
    gx = dG * sc
    s += r'\fill (%.3f,1.45) circle (1.8pt); \node[above,inner sep=2pt] at (%.3f,1.5) {G};' % (gx, gx)
    s += r'\draw[->,very thick] (%.3f,1.45) -- (%.3f,0.55) node[below right,inner sep=1pt] {%s};' % (gx, gx, Wlab)
    s += arr(hx, hy, 0, 1.0, Flab, 'above')
    s += r'\draw[dashed,gray] (0,%.2f) -- (0,-0.3) (%.3f,0.55) -- (%.3f,-0.3) (%.3f,%.3f) -- (%.3f,-0.95);' % (r, gx, gx, hx, hy, hx)
    s += dimh(0, gx, -0.35, dGlab) + dimh(0, hx, -0.95, dHlab)
    return s + END


def forearm(L, dm, dw, db, sc, Flab, Wlab, Blab, l1, l2, l3):
    xe = db * sc + 0.35
    s = PIC + rod(0, xe, 0, 0.22)
    s += r'\draw[thick,fill=white] (0,0) circle (0.13); \node[left,inner sep=4pt] at (-0.13,0) {%s};' % W[L]['elbow']
    s += arr(dm * sc, 0.11, 0, 1.1, Flab, 'above')
    s += r'\draw[->,very thick] (%.3f,-0.11) -- (%.3f,-0.9) node[below,inner sep=2pt] {%s};' % (dw * sc, dw * sc, Wlab)
    s += r'\filldraw[fill=gray!40,draw=black] (%.3f,0.38) circle (0.26);' % (db * sc)
    s += r'\draw[->,very thick] (%.3f,-0.11) -- (%.3f,-0.9) node[below,inner sep=2pt] {%s};' % (db * sc, db * sc, Blab)
    s += r'\draw[dashed,gray] (0,-0.15) -- (0,-2.75);'
    s += dimh(0, dm * sc, -1.55, '') + r'\node[right,inner sep=3pt] at (%.3f,-1.55) {%s};' % (dm * sc, l1) + dimh(0, dw * sc, -2.05, l2) + dimh(0, db * sc, -2.55, l3)
    return s + END


# =====================================================================
# MC：重心與均勻桿（cg）33 題
# =====================================================================
T = 'cg'

# c1 易：均勻桿重量的力臂
Lr, dp = 1.8, 0.50
arm = Lr / 2 - dp
sc = 4.0
Q.append(mc(1, T,
    r'一條長 1.8 m 的均勻桿 AB 水平地放在支點上，支點離 A 端 0.50 m，如圖所示。桿的重量對支點的力臂是多少？',
    r'A uniform rod AB 1.8 m long rests horizontally on a pivot 0.50 m from end A, as shown. What is the moment arm of the weight of the rod about the pivot?',
    sf(arm, 2) + ' m', ['0.90 m', '0.50 m', sf(Lr - dp, 3) + ' m'], 'B',
    r'均勻桿的重量作用於中點，離 A 端 0.90 m，所以力臂 $=0.90-0.50=%s$ m。0.90 m：用了中點與 A 端的距離；0.50 m：用了支點與 A 端的距離；1.30 m：支點與 B 端的距離。' % sf(arm, 2),
    r'The weight of a uniform rod acts at its midpoint, 0.90 m from A, so the moment arm $=0.90-0.50=%s$ m. 0.90 m: distance of the midpoint from A; 0.50 m: distance of the pivot from A; 1.30 m: distance of the pivot from B.' % sf(arm, 2),
    fig=beam('zh', 0, Lr * sc, dp * sc, forces=[(0.9 * sc, 'd', 0.9, '$W$')], dims=[(0, dp * sc, '0.50 m', -0.85), (0, Lr * sc, '1.8 m', -1.45)])
    .replace(END, r'\node[left,inner sep=3pt] at (0,0) {A}; \node[right,inner sep=3pt] at (%.2f,0) {B};' % (Lr * sc) + END)))

# c2 易：米尺求掛物重量
Wr, pv, xl = 1.4, 25, 5
Wl = Wr * (50 - pv) / (pv - xl)
Q.append(mc(1, T,
    r'一把重 1.4 N 的均勻米尺以 25 cm 刻度處的刀口承托。一個重 $W$ 的物體掛在 5 cm 刻度處，米尺保持水平，如圖所示。$W$ 是多少？',
    r'A uniform metre rule of weight 1.4 N is supported by a knife-edge at the 25 cm mark. An object of weight $W$ is hung at the 5 cm mark and the rule stays horizontal, as shown. What is $W$?',
    sf(Wl, 3) + ' N', [sf(Wr * 50 / 20, 3) + ' N', sf(Wr * 20 / 25, 3) + ' N', sf(Wr * 25 / 5, 3) + ' N'], 'D',
    r'米尺的重量作用於 50 cm 處，力臂 $=50-25=25$ cm；$W$ 的力臂 $=25-5=20$ cm。$W\times20=1.4\times25$，$W=%s$ N。3.50 N：誤用 50 cm 作米尺重量的力臂；1.12 N：兩個力臂對調；7.00 N：$W$ 的力臂誤用 5 cm。' % sf(Wl, 3),
    r'The weight of the rule acts at the 50 cm mark, moment arm $=50-25=25$ cm; moment arm of $W=25-5=20$ cm. $W\times20=1.4\times25$, $W=%s$ N. 3.50 N: 50 cm used as the moment arm of the rule’s weight; 1.12 N: the two moment arms swapped; 7.00 N: 5 cm used as the moment arm of $W$.' % sf(Wl, 3),
    fig=mrule(piv=25, loads=[(5, '$W$')], marks=[5, 25, 50])))

# c3 易：枱燈穩定性（判斷）
Q.append(mc(1, T,
    r'以下哪些方法可以令一盞枱燈較難翻倒？\par (1) 加重枱燈的底座。\par (2) 把底座造得闊一點。\par (3) 把燈罩及燈泡裝高一點。',
    r'Which of the following methods can make a desk lamp less likely to topple?\par (1) Making the base of the lamp heavier.\par (2) Making the base wider.\par (3) Mounting the lampshade and bulb higher.',
    st('12'), [st('1'), st('13'), st('123')], 'A',
    r'(1) 加重底座令重心降低；(2) 底面較闊，燈要傾側較大角度，重量的作用線才會移出底面；兩者都令枱燈較穩定。(3) 把重的部分裝高會令重心升高，枱燈較易翻倒。',
    r'(1) A heavier base lowers the centre of gravity; (2) with a wider base the lamp must tilt through a larger angle before the line of action of its weight falls outside the base; both make the lamp more stable. (3) Mounting heavy parts higher raises the centre of gravity, so the lamp topples more easily.'))

# c4 易：重心的陳述（L 形角尺）
Q.append(mc(1, T,
    r'一把均勻的 L 形木角尺。以下哪些有關重心的陳述是正確的？\par (1) 物體的重心一定位於物體的物料之內。\par (2) 物體的重量可視為全部作用於其重心。\par (3) 把物體自由懸掛，靜止時其重心位於懸點的正下方。',
    r'Consider a uniform L-shaped wooden set square. Which of the following statements about the centre of gravity are correct?\par (1) The centre of gravity of a body must lie within the material of the body.\par (2) The weight of a body can be taken to act entirely at its centre of gravity.\par (3) When a body is freely suspended, its centre of gravity lies directly below the point of suspension at rest.',
    st('23'), [st('2'), st('12'), st('123')], 'C',
    r'(1) 錯：L 形角尺的重心在兩臂之間的空位，不在物料上。(2) 對：這是重心的定義。(3) 對：只有重心在懸點正下方時，重量對懸點的力矩才是零，物體才可靜止。',
    r'(1) Wrong: the centre of gravity of an L-shaped set square lies in the empty space between the two arms, not on the material. (2) Correct: this is what the centre of gravity means. (3) Correct: only when the centre of gravity is directly below the point of suspension is the moment of the weight about that point zero, so the body can be at rest.'))

# c5 易：鉛垂線法原理
Q.append(mc(1, T,
    r'一塊不規則形狀的薄紙板以一枝針穿過一個小孔自由懸掛，紙板靜止時，其重心位於針的正下方。這是因為',
    r'A thin irregular piece of cardboard is freely suspended by a pin through a small hole. When the cardboard comes to rest, its centre of gravity is directly below the pin. This is because',
    ('此時紙板的重量對針的力矩是零。', 'the moment of the weight of the cardboard about the pin is then zero.'),
    [('此時紙板的重量最小。', 'the weight of the cardboard is then the smallest.'),
     ('此時針對紙板的作用力是零。', 'the force of the pin on the cardboard is then zero.'),
     ('此時紙板的重量對針的力矩最大。', 'the moment of the weight of the cardboard about the pin is then the largest.')], 'C',
    r'若重心不在針的正下方，重量對針會產生力矩，令紙板轉動；只有重量的作用線通過針時，力矩才是零，紙板才可靜止。重量不會改變；針的作用力等於重量，不是零。',
    r'If the centre of gravity is not directly below the pin, the weight has a moment about the pin and turns the cardboard. Only when the line of action of the weight passes through the pin is the moment zero, so the cardboard can rest. The weight does not change, and the force of the pin equals the weight rather than zero.'))

# c6 易：抬起均勻橫樑的一端
Lb, Wb = 2.8, 360
F = Wb * (Lb / 2) / Lb
Q.append(mc(1, T,
    r'一條長 2.8 m、重 360 N 的均勻木樑平放在地上。一名工人在木樑的一端施加一個豎直向上的力 $F$，剛好把這一端稍為抬離地面，另一端仍留在地上。$F$ 是多少？',
    r'A uniform wooden beam 2.8 m long and of weight 360 N lies flat on the ground. A worker applies a vertical upward force $F$ at one end and just lifts that end slightly off the ground, while the other end stays on the ground. What is $F$?',
    sf(F, 3) + ' N', ['360 N', '90.0 N', '720 N'], 'A',
    r'對留在地上的一端取力矩：$F\times2.8=360\times1.4$，$F=%s$ N（即重量的一半）。360 N：以為要抬起整個重量；90.0 N：誤把力臂當作 $\tfrac{L}{4}$；720 N：力臂對調。' % sf(F, 3),
    r'Take moments about the end on the ground: $F\times2.8=360\times1.4$, $F=%s$ N (half the weight). 360 N: thinking the whole weight is lifted; 90.0 N: $\tfrac{L}{4}$ used as the moment arm; 720 N: moment arms swapped.' % sf(F, 3)))

# c7 易：重心定義
Q.append(mc(1, T,
    r'以下哪一項最能描述物體的重心？',
    r'Which of the following best describes the centre of gravity of a body?',
    ('整個物體的重量好像集中作用於的那一點', 'the point at which the whole weight of the body appears to act'),
    [('物體與地面接觸的那一點', 'the point at which the body touches the ground'),
     ('物體的幾何中心，不論物體是否均勻', 'the geometric centre of the body, whether or not the body is uniform'),
     ('物體上質量最大的部分所在的那一點', 'the point where the most massive part of the body is located')], 'D',
    r'重心是物體重量的作用點。只有均勻且對稱的物體，重心才在幾何中心；重心不一定在接觸點或最重的部分。',
    r'The centre of gravity is the point where the weight of the body acts. Only for a uniform, symmetrical body is it at the geometric centre; it is not necessarily at the point of contact or at the heaviest part.'))

# c8 易：均勻桿對一端的力矩
Lr, Wr = 2.4, 50
M = Wr * Lr / 2
Q.append(mc(1, T,
    r'一條長 2.4 m、重 50 N 的均勻桿一端以鉸鏈連接，桿保持水平。桿的重量對鉸鏈的力矩是多少？',
    r'A uniform rod 2.4 m long and of weight 50 N is hinged at one end and is held horizontal. What is the moment of the weight of the rod about the hinge?',
    NM(M, 2), [NM(Wr * Lr, 3), NM(Wr * Lr / 4, 2), NM(Wr / Lr, 3)], 'B',
    r'重量作用於中點，力臂 1.2 m，力矩 $=50\times1.2=%s$ N m。120 N m：用了整條桿的長度；30 N m：用了 $\tfrac{L}{4}$；20.8 N m：把重量除以長度。' % sf(M, 2),
    r'The weight acts at the midpoint, moment arm 1.2 m, moment $=50\times1.2=%s$ N m. 120 N m: the whole length used; 30 N m: $\tfrac{L}{4}$ used; 20.8 N m: weight divided by length.' % sf(M, 2)))

# c9 易：賽車低而闊
Q.append(mc(1, T,
    r'賽車的車身造得低而闊。這設計令賽車在急彎時較難翻側，主要原因是',
    r'A racing car has a low and wide body. The main reason this design makes the car less likely to overturn when turning sharply is that',
    ('重心低而底面闊，車身傾側時重量的作用線仍容易落在兩邊車輪之間。', 'with a low centre of gravity and a wide base, the line of action of the weight still easily falls between the wheels on the two sides when the car tilts.'),
    [('車身低令賽車的重量減少。', 'the low body reduces the weight of the car.'),
     ('闊的車身令重量對任何一點的力矩都是零。', 'the wide body makes the moment of the weight about any point zero.'),
     ('低的車身令賽車的質量集中在車頭。', 'the low body concentrates the mass of the car at the front.')], 'D',
    r'穩定性取決於重心高低及底面闊度：重心低、輪距闊，車身要傾側很大角度，重量的作用線才會移出外側車輪，所以較難翻側。車身高低不會改變重量；重量對外側車輪的力矩並非零，而是令車回正的力矩。',
    r'Stability depends on the height of the centre of gravity and the width of the base: with a low centre of gravity and a wide track, the car must tilt through a large angle before the line of action of its weight moves outside the outer wheels. The height of the body does not change the weight, and the moment of the weight about the outer wheels is not zero; it is a restoring moment.'))

# c10 易：支點不在中點，左端加力
Lp, dp, Wp = 2.5, 0.75, 150
Fv = Wp * (Lp / 2 - dp) / dp
Q.append(mc(1, T,
    r'一塊長 2.5 m、重 150 N 的均勻木板以離左端 0.75 m 的支點承托。要使木板保持水平，須在左端施加一個豎直向下的力 $F$，如圖所示。$F$ 是多少？',
    r'A uniform plank 2.5 m long and of weight 150 N is supported on a pivot 0.75 m from its left end. To keep the plank horizontal, a vertical downward force $F$ must be applied at the left end, as shown. What is $F$?',
    sf(Fv, 3) + ' N', [sf(Wp * 1.25 / 0.75, 3) + ' N', sf(Wp * 0.75 / 0.5, 3) + ' N', sf(Wp * 0.5 / 1.25, 3) + ' N'], 'A',
    r'重量作用於離左端 1.25 m，力臂 $=1.25-0.75=0.50$ m（順時針）。$F\times0.75=150\times0.50$，$F=%s$ N。250 N：用了 1.25 m 作重量的力臂；225 N：力臂對調；60.0 N：$F$ 的力臂誤用 1.25 m。' % sf(Fv, 3),
    r'The weight acts 1.25 m from the left end, moment arm $=1.25-0.75=0.50$ m (clockwise). $F\times0.75=150\times0.50$, $F=%s$ N. 250 N: 1.25 m used as the moment arm of the weight; 225 N: moment arms swapped; 60.0 N: 1.25 m used as the moment arm of $F$.' % sf(Fv, 3),
    fig=beam('zh', 0, 5.0, 1.5, forces=[(0, 'd', 0.9, '$F$'), (2.5, 'd', 0.9, '150 N')], dims=[(0, 1.5, '0.75 m', -0.85), (0, 5.0, '2.5 m', -1.45)])))

# c11 中：不均勻木頭抬兩端
Ll, FA, FB = 4.0, 300, 200
Wl = FA + FB
xA = Ll * FB / Wl
Q.append(mc(2, T,
    r'一條長 4.0 m 的不均勻木頭平放在地上。要把 A 端稍為抬離地面（B 端留在地上）須施加 300 N 的豎直向上的力；要把 B 端稍為抬離地面（A 端留在地上）則須施加 200 N 的豎直向上的力。木頭的重心在哪裏？',
    r'A non-uniform log 4.0 m long lies on the ground. A vertical upward force of 300 N is needed to just lift end A off the ground (with B on the ground), and a vertical upward force of 200 N is needed to just lift end B (with A on the ground). Where is the centre of gravity of the log?',
    ('離 A 端 %s m' % sf(xA, 2), '%s m from A' % sf(xA, 2)),
    [('離 A 端 2.4 m', '2.4 m from A'), ('離 A 端 2.0 m', '2.0 m from A'), ('離 A 端 2.7 m', '2.7 m from A')], 'C',
    r'重量 $W=300+200=500$ N。抬 A 端時對 B 取力矩：$300\times4.0=500\times d_B$，$d_B=2.4$ m，即重心離 A 端 %s m（抬起 A 端要較大的力，重心較近 A）。2.4 m：把離 B 的距離當作離 A；2.0 m：以為重心在中點；2.7 m：誤算 $4.0\times\frac{200}{300}$。' % sf(xA, 2),
    r'Weight $W=300+200=500$ N. Lifting A, take moments about B: $300\times4.0=500\times d_B$, $d_B=2.4$ m, so the centre of gravity is %s m from A (lifting A needs the larger force, so the centre of gravity is nearer A). 2.4 m: distance from B taken as distance from A; 2.0 m: assuming the midpoint; 2.7 m: $4.0\times\frac{200}{300}$ wrongly used.' % sf(xA, 2)))
assert Ll * 200 / 300 > 2.66 and sf(Ll * 200 / 300, 2) == '2.7'

# c12 中：兩個彈簧秤求重心
Lr, S1, S2 = 1.2, 7.5, 4.5
xg = Lr * S2 / (S1 + S2)
Q.append(mc(2, T,
    r'一條長 1.2 m 的不均勻桿 AB 以兩個豎直的彈簧秤分別吊在兩端而保持水平。A 端彈簧秤的讀數是 7.5 N，B 端的是 4.5 N，如圖所示。桿的重心離 A 端多遠？',
    r'A non-uniform rod AB 1.2 m long is held horizontal by two vertical spring balances attached to its two ends. The reading of the balance at A is 7.5 N and that at B is 4.5 N, as shown. How far is the centre of gravity of the rod from A?',
    sf(xg, 2) + ' m', ['0.75 m', '0.60 m', sf(Lr * S2 / S1, 2) + ' m'], 'A',
    r'重量 $=7.5+4.5=12$ N。對 A 取力矩：$4.5\times1.2=12\times x$，$x=%s$ m（重心較近讀數較大的 A 端）。0.75 m：把離 B 的距離當作離 A；0.60 m：以為重心在中點；0.72 m：誤用 $1.2\times\frac{4.5}{7.5}$。' % sf(xg, 2),
    r'Weight $=7.5+4.5=12$ N. Moments about A: $4.5\times1.2=12\times x$, $x=%s$ m (nearer A, which has the larger reading). 0.75 m: distance from B taken as from A; 0.60 m: assuming the midpoint; 0.72 m: $1.2\times\frac{4.5}{7.5}$ wrongly used.' % sf(xg, 2),
    fig=beam('zh', 0, 6.0, None, forces=[(0, 'u', 1.0, '7.5 N'), (6.0, 'u', 1.0, '4.5 N')], dims=[(0, 6.0, '1.2 m', -0.6)])
    .replace(END, r'\node[left,inner sep=3pt] at (0,0) {A}; \node[right,inner sep=3pt] at (6.0,0) {B};' + END)))

# c13 中：繩吊木條
Wr, ps = 6.0, 30
Wx = Wr * (50 - ps) / ps
Q.append(mc(2, T,
    r'一條長 1.00 m、重 6.0 N 的均勻木條上有由 0 cm 至 100 cm 的刻度。木條以一條豎直的繩吊在 30 cm 刻度處，一個重 $W$ 的物體掛在 0 cm 刻度處，木條保持水平，如圖所示。$W$ 是多少？',
    r'A uniform wooden strip 1.00 m long and of weight 6.0 N is marked from 0 cm to 100 cm. It is hung by a vertical string at the 30 cm mark. An object of weight $W$ is hung at the 0 cm mark and the strip stays horizontal, as shown. What is $W$?',
    sf(Wx, 2) + ' N', ['10 N', '9.0 N', '2.4 N'], 'A',
    r'對吊繩取力矩：木條重量作用於 50 cm，力臂 20 cm；$W$ 的力臂 30 cm。$W\times30=6.0\times20$，$W=%s$ N。10 N：用了 50 cm 作木條重量的力臂；9.0 N：兩個力臂對調；2.4 N：$W$ 的力臂誤用 50 cm。' % sf(Wx, 2),
    r'Take moments about the string: the weight of the strip acts at 50 cm, moment arm 20 cm; moment arm of $W$ is 30 cm. $W\times30=6.0\times20$, $W=%s$ N. 10 N: 50 cm used as the moment arm of the strip; 9.0 N: moment arms swapped; 2.4 N: 50 cm used as the moment arm of $W$.' % sf(Wx, 2),
    fig=mrule(susp=30, loads=[(0, '$W$')], marks=[(0, 'above'), (30, 'above right'), (50, 'above')])))

# c14 中：木板伸出牆邊，外端最大負載
Lp, Wp, ov = 4.0, 160, 1.2
inside = Lp / 2 - ov
Wmax = Wp * inside / ov
Q.append(mc(2, T,
    r'一塊長 4.0 m、重 160 N 的均勻木板平放在牆頂，有 1.2 m 伸出牆邊 E，如圖所示。在木板外端最多可放多重的物體，木板也不會翻側？',
    r'A uniform plank 4.0 m long and of weight 160 N lies flat on top of a wall, with 1.2 m projecting beyond the edge E of the wall, as shown. What is the greatest weight that can be placed at the outer end of the plank without the plank tipping over?',
    sf(Wmax, 3) + ' N', [sf(Wp * ov / inside, 3) + ' N', sf(Wp * 2.0 / ov, 3) + ' N', sf(Wp * inside / 2.0, 2) + ' N'], 'B',
    r'木板快要翻側時以 E 為支點。重心離木板外端 2.0 m，在 E 內側 $2.0-1.2=0.80$ m。$W\times1.2=160\times0.80$，$W=%s$ N。240 N：力臂對調；267 N：用了 2.0 m 作木板重量的力臂；64 N：重物的力臂誤用 2.0 m。' % sf(Wmax, 3),
    r'When about to tip, the plank turns about E. Its centre of gravity is 2.0 m from the outer end, i.e. $2.0-1.2=0.80$ m inside E. $W\times1.2=160\times0.80$, $W=%s$ N. 240 N: moment arms swapped; 267 N: 2.0 m used as the moment arm of the plank’s weight; 64 N: 2.0 m used as the moment arm of the load.' % sf(Wmax, 3),
    **figs(ledge, Lp, ov, 1.6, dims=[(0, ov, '1.2 m', -0.55), (ov - Lp, ov, '4.0 m', 1.25)])))

# c15 中：放砝碼後平衡點移動，求米尺質量
m0, x0, xb = 50, 10, 40
Mr = m0 * (xb - x0) / (50 - xb)
Q.append(mc(2, T,
    r'一把均勻米尺單獨放在 50 cm 刻度處的刀口上剛好平衡。把一個 50 g 的砝碼放在 10 cm 刻度處後，須把刀口移到 40 cm 刻度處，米尺才再次平衡。米尺的質量是多少？',
    r'A uniform metre rule balances on its own on a knife-edge at the 50 cm mark. After a 50 g mass is placed at the 10 cm mark, the knife-edge must be moved to the 40 cm mark for the rule to balance again. What is the mass of the metre rule?',
    sf(Mr, 3) + ' g', ['200 g', '16.7 g', '37.5 g'], 'D',
    r'對 40 cm 處取力矩：砝碼力臂 30 cm，米尺重量力臂 10 cm。$M\times10=50\times30$，$M=%s$ g。200 g：砝碼力臂誤用 40 cm；16.7 g：力臂對調；37.5 g：誤算 $50\times\frac{30}{40}$。' % sf(Mr, 3),
    r'Moments about the 40 cm mark: arm of the mass 30 cm, arm of the rule’s weight 10 cm. $M\times10=50\times30$, $M=%s$ g. 200 g: 40 cm used as the arm of the mass; 16.7 g: arms swapped; 37.5 g: $50\times\frac{30}{40}$ wrongly used.' % sf(Mr, 3)))

# c16 中：鋸去一段，平衡點移動
Q.append(mc(2, T,
    r'一條長 1.20 m 的均勻桿放在其中點下的刀口上平衡。若把桿的左端鋸去 0.20 m，刀口要向右移多遠，餘下的桿才可再次平衡？',
    r'A uniform rod 1.20 m long balances on a knife-edge under its midpoint. If 0.20 m is sawn off the left end of the rod, how far must the knife-edge be moved to the right for the remaining rod to balance again?',
    '0.10 m', ['0.20 m', '0.050 m', '0.40 m'], 'B',
    r'餘下的桿長 1.00 m，仍然均勻，重心在其中點，即離原來左端 $0.20+0.50=0.70$ m；原來的平衡點在 0.60 m，所以刀口要向右移 0.10 m。0.20 m：以為重心移動的距離等於鋸去的長度；0.050 m：再多除以 2；0.40 m：誤以為新重心在離原來左端 1.00 m 處（餘下的桿長），$1.00-0.60=0.40$ m。',
    r'The remaining rod is 1.00 m long and still uniform, so its centre of gravity is at its midpoint, $0.20+0.50=0.70$ m from the original left end; the original balance point was at 0.60 m, so the knife-edge moves 0.10 m to the right. 0.20 m: assuming the shift equals the length cut off; 0.050 m: halved again wrongly; 0.40 m: the new centre of gravity wrongly taken as 1.00 m (the remaining length) from the original left end, $1.00-0.60=0.40$ m.'))

# c17 中：巴士傾側測試（判斷）
Q.append(mc(2, T,
    r'雙層巴士在傾側測試中須在上層放滿沙包，模擬載滿乘客。以下哪些陳述是正確的？\par (1) 上層載滿乘客令巴士的重心升高。\par (2) 巴士傾側時，只要其重量的作用線仍落在車輪與路面接觸的範圍以內，巴士便不會翻側。\par (3) 把巴士左右兩邊車輪的距離收窄，可令巴士更穩定。',
    r'In a tilt test, a double-decker bus has its upper deck loaded with sandbags to simulate a full load of passengers. Which of the following statements are correct?\par (1) A full upper deck raises the centre of gravity of the bus.\par (2) When the bus tilts, it will not overturn as long as the line of action of its weight still falls within the region where its wheels touch the road.\par (3) Making the distance between the left and right wheels smaller makes the bus more stable.',
    st('12'), [st('2'), st('23'), st('123')], 'D',
    r'(1) 對：上層加重，重心升高。(2) 對：重量的作用線仍在底面以內時，重量對外側車輪產生令巴士回正的力矩。(3) 錯：輪距收窄令底面變窄，巴士傾側較小角度便會翻側。',
    r'(1) Correct: extra mass on the upper deck raises the centre of gravity. (2) Correct: while the line of action of the weight is within the base, the weight gives a restoring moment about the outer wheels. (3) Wrong: a narrower track makes the base narrower, so the bus overturns at a smaller angle of tilt.'))

# c18 中：鉸鏈桿，豎直繩在 3/4 處
Lr, Wr, ps = 1.2, 45, 0.90
Tn = Wr * (Lr / 2) / ps
Q.append(mc(2, T,
    r'一條長 1.2 m、重 45 N 的均勻桿 OA 以鉸鏈連接牆上 O 點。一條豎直的繩繫在離 O 點 0.90 m 處，把桿吊成水平，如圖所示。繩的張力 $T$ 是多少？',
    r'A uniform rod OA 1.2 m long and of weight 45 N is hinged to a wall at O. A vertical string tied 0.90 m from O holds the rod horizontal, as shown. What is the tension $T$ in the string?',
    sf(Tn, 2) + ' N', [sf(Wr * ps / (Lr / 2), 3) + ' N', sf(Wr / 2, 3) + ' N', '45 N'], 'C',
    r'對 O 取力矩：重量作用於離 O 0.60 m 處。$T\times0.90=45\times0.60$，$T=%s$ N。67.5 N：力臂對調；22.5 N：以為繩在 A 端；45 N：以為張力等於重量。' % sf(Tn, 2),
    r'Moments about O: the weight acts 0.60 m from O. $T\times0.90=45\times0.60$, $T=%s$ N. 67.5 N: moment arms swapped; 22.5 N: assuming the string is at end A; 45 N: assuming the tension equals the weight.' % sf(Tn, 2),
    fig=hingerod(1.2, 5.0, strings=[(0.90, '$T$')], loads=[(0.60, '45 N')], dims=[(0, 0.90, -1.6, '0.90 m'), (0, 1.2, -2.2, '1.2 m')], Alab='A')))

# c19 中：米尺支點在 60 cm
Fl, pv, xl = 0.80, 60, 90
Wm = Fl * (xl - pv) / (pv - 50)
Q.append(mc(2, T,
    r'一把均勻米尺以 60 cm 刻度處的刀口承托。一個 0.80 N 的重物掛在 90 cm 刻度處時，米尺剛好保持水平，如圖所示。米尺的重量是多少？',
    r'A uniform metre rule is supported by a knife-edge at the 60 cm mark. When a 0.80 N weight is hung at the 90 cm mark, the rule just stays horizontal, as shown. What is the weight of the metre rule?',
    sf(Wm, 2) + ' N', [sf(Fl * 10 / 30, 2) + ' N', sf(Fl * 90 / 50, 3) + ' N', sf(Fl * 60 / 50, 2) + ' N'], 'B',
    r'米尺的重量作用於 50 cm 處，在刀口左方 10 cm（逆時針）；重物在刀口右方 30 cm（順時針）。$W\times10=0.80\times30$，$W=%s$ N。0.27 N：力臂對調；1.44 N：用了 90 cm 及 50 cm；0.96 N：用了 60 cm 及 50 cm。' % sf(Wm, 2),
    r'The weight of the rule acts at 50 cm, 10 cm to the left of the knife-edge (anticlockwise); the load is 30 cm to the right (clockwise). $W\times10=0.80\times30$, $W=%s$ N. 0.27 N: arms swapped; 1.44 N: 90 cm and 50 cm used; 0.96 N: 60 cm and 50 cm used.' % sf(Wm, 2),
    fig=mrule(piv=60, loads=[(90, '0.80 N')], marks=[(50, 'above left'), (60, 'above right'), 90])))

# c20 中：不倒翁
Q.append(mc(2, T,
    r'一個不倒翁玩具的底部是一個載有重物的半球。把它推側後放手，它會回復直立。以下哪一項是最好的解釋？',
    r'A self-righting toy has a weighted hemisphere at its bottom. When it is tilted and released, it returns to the upright position. Which of the following is the best explanation?',
    ('它的重心很低；傾側時，重量對接觸點產生的力矩令它轉回直立位置。', 'Its centre of gravity is very low; when tilted, the moment of its weight about the point of contact turns it back upright.'),
    [('傾側時它的重心升高到接觸點的正上方。', 'When tilted, its centre of gravity rises to a point directly above the point of contact.'),
     ('地面的支持力對接觸點產生的力矩令它轉回直立位置。', 'The moment of the normal reaction of the ground about the point of contact turns it back upright.'),
     ('它的重量作用於玩具的頂部。', 'Its weight acts at the top of the toy.')], 'A',
    r'不倒翁的重心很低（在半球之內）。傾側時，接觸點移到重心的一側，重量對接觸點產生的力矩方向與傾側方向相反，令它轉回直立。支持力通過接觸點，對該點的力矩是零；重量作用於重心而不是頂部。',
    r'The centre of gravity of the toy is very low (inside the hemisphere). When it tilts, the point of contact moves to one side of the centre of gravity, so the weight has a moment about the contact point opposite to the tilt, turning it upright. The normal reaction passes through the contact point and has zero moment about it; the weight acts at the centre of gravity, not at the top.'))

# c21 中：走鋼索的長竿
Q.append(mc(2, T,
    r'走鋼索的表演者手持一枝兩端向下彎的長竿，竿的兩端低於鋼索。長竿令表演者較容易保持平衡，主要因為',
    r'A tightrope walker holds a long pole whose two ends droop below the level of the rope. The main reason why the pole helps the walker to keep balance is that',
    ('人和竿整體的重心降低了。', 'the centre of gravity of the walker and the pole together is lowered.'),
    [('長竿令表演者的總重量減少。', 'the pole reduces the total weight of the walker.'),
     ('長竿令重量對鋼索的力矩永遠是零。', 'the pole makes the moment of the weight about the rope always zero.'),
     ('人和竿整體的重心升高了。', 'the centre of gravity of the walker and the pole together is raised.')], 'D',
    r'竿的兩端低於鋼索，令整體重心降低（甚至接近鋼索），人稍為傾側時重心偏離較少，較易回復平衡。總重量其實增加了；重量對鋼索的力矩在傾側時並不是零。',
    r'With the ends of the pole below the rope, the overall centre of gravity is lowered (close to the rope), so a slight tilt moves the centre of gravity sideways less and balance is easier to recover. The total weight actually increases, and the moment of the weight about the rope is not zero when tilting.'))

# c22 中：繩吊均勻桿，求另一重物位置
Lr, Wr, ps, Fa, Fb = 1.5, 20, 0.50, 30, 10
xb = (Fa * ps - Wr * (Lr / 2 - ps)) / Fb
Q.append(mc(2, T,
    r'一條長 1.5 m、重 20 N 的均勻桿以一條豎直的繩吊在離左端 0.50 m 處。一個 30 N 的重物掛在左端。另一個 10 N 的重物要掛在繩的右方多遠處，桿才可保持水平？',
    r'A uniform rod 1.5 m long and of weight 20 N is hung by a vertical string at 0.50 m from its left end. A 30 N load is hung at the left end. How far to the right of the string must another 10 N load be hung for the rod to stay horizontal?',
    sf(xb, 2) + ' m', ['1.5 m', '0.50 m', '2.0 m'], 'D',
    r'對繩取力矩：30 N 逆時針 $30\times0.50=15$ N m；桿重心在 0.75 m，在繩右方 0.25 m，順時針 $20\times0.25=5$ N m。$10x+5=15$，$x=%s$ m（即右端）。1.5 m：忽略桿的重量；0.50 m：以為兩邊距離相同；2.0 m：把桿重量的力矩加錯一邊。' % sf(xb, 2),
    r'Moments about the string: 30 N gives $30\times0.50=15$ N m anticlockwise; the rod’s centre of gravity at 0.75 m is 0.25 m right of the string, giving $20\times0.25=5$ N m clockwise. $10x+5=15$, $x=%s$ m (the right end). 1.5 m: rod’s weight ignored; 0.50 m: assuming equal distances; 2.0 m: rod’s moment put on the wrong side.' % sf(xb, 2),
    fig=PIC + rod(0, 6.0, 0) + r'\draw[thick] (2.0,0.07) -- (2.0,1.2);' + ceil(1.3, 2.7, 1.2) +
        hang(0, -0.07, '30 N') + r'\fill (3.0,0) circle (1.6pt); \node[above,inner sep=2pt] at (3.0,0.07) {G};' +
        dimh(0, 2.0, -1.4, '0.50 m') + dimh(0, 6.0, -2.0, '1.5 m') + END))

# c23 中：長方形板從一角自由懸掛
Q.append(mc(2, T,
    r'一塊 0.60 m $\times$ 0.40 m 的均勻長方形薄板在一角 P 自由懸掛，靜止後，板上哪一條直線是豎直的？',
    r'A uniform rectangular thin board 0.60 m $\times$ 0.40 m is freely suspended at one corner P. At rest, which line on the board is vertical?',
    ('通過 P 的對角線', 'the diagonal through P'),
    [('通過 P 的長邊', 'the longer side through P'), ('通過 P 的短邊', 'the shorter side through P'),
     ('由 P 至對面長邊中點的直線', 'the line from P to the midpoint of the opposite longer side')], 'C',
    r'靜止時重心在懸點 P 的正下方。均勻長方形的重心在兩條對角線的交點，所以通過 P 和重心的對角線是豎直的。其餘三條線都不通過重心。',
    r'At rest the centre of gravity is directly below P. The centre of gravity of a uniform rectangle is where the diagonals cross, so the diagonal through P is vertical. None of the other lines passes through the centre of gravity.'))

# c24 中：腳跟貼牆彎腰
Q.append(mc(2, T,
    r'一名學生雙腳腳跟貼着牆站立，然後嘗試彎腰用手觸摸腳趾，結果向前傾倒。以下哪一項是最好的解釋？',
    r'A student stands with both heels against a wall and tries to bend forward to touch the toes, but falls forward. Which of the following is the best explanation?',
    ('臀部不能向後移，重心移到腳掌（底面）以外，重量對腳尖產生令人向前倒的力矩。', 'The hips cannot move backwards, so the centre of gravity moves beyond the feet (the base), and the weight has a moment about the toes that tips the student forward.'),
    [('牆對人產生一個向前的推力。', 'The wall exerts a forward push on the student.'),
     ('彎腰令人的重量增加。', 'Bending forward increases the student’s weight.'),
     ('彎腰令重心升高。', 'Bending forward raises the centre of gravity.')], 'B',
    r'平時彎腰時臀部會向後移，令重心仍在腳掌上方。腳跟貼牆時臀部不能後移，上身前彎令重心移到腳尖之前，重量對腳尖產生向前的力矩，人便向前倒。牆不會向前推人；重量不變；彎腰其實令重心降低。',
    r'Normally the hips move back when bending, keeping the centre of gravity above the feet. With the heels against the wall the hips cannot move back, so bending moves the centre of gravity in front of the toes; the weight then has a forward moment about the toes. The wall does not push forward, the weight is unchanged and bending actually lowers the centre of gravity.'))

# c25 難：三個傾側木塊，哪些會倒下
blocks = [('X', 0.40, 0.60), ('Y', 0.30, 1.00), ('Z', 0.50, 1.60)]
th = 20
res = {nm: (-w / 2 * cosd(th) + h / 2 * sind(th)) > 0 for nm, w, h in blocks}
assert res == {'X': False, 'Y': True, 'Z': True}
fig25 = PIC + ground(-1.6, 7.6, 0)
for (nm, w, h), x0 in zip(blocks, (0.6, 3.6, 7.0)):
    fig25 += tblock(w, h, th, 2.0, x0=x0, Glab='G', Plab='', alab=None, name=nm)
fig25 += END
Q.append(mc(3, T,
    r'三塊均勻長方體木塊 X、Y、Z 各自以右下邊為軸傾側 20$^\circ$ 後放手，如圖所示（G 是重心）。各木塊的闊度及高度如下：X：0.40 m 及 0.60 m；Y：0.30 m 及 1.00 m；Z：0.50 m 及 1.60 m。放手後，哪些木塊會翻倒？',
    r'Three uniform rectangular blocks X, Y and Z are each tilted through 20$^\circ$ about their lower right edge and then released, as shown (G is the centre of gravity). Their widths and heights are: X: 0.40 m and 0.60 m; Y: 0.30 m and 1.00 m; Z: 0.50 m and 1.60 m. After release, which blocks will topple?',
    ('只有 Y 和 Z', 'Y and Z only'), [('只有 X', 'X only'), ('只有 Z', 'Z only'), ('X、Y 和 Z', 'X, Y and Z')], 'A',
    r'木塊傾側 $\theta$ 時，若重心的豎直線落在轉軸以外便會翻倒，條件是 $\tan\theta>\dfrac{\text{闊度}}{\text{高度}}$。$\tan20^\circ=0.364$；X：$0.40/0.60=0.667$，會回復直立；Y：$0.30/1.00=0.30$，翻倒；Z：$0.50/1.60=0.3125$，翻倒。只選 Z：以為只有最高的才會倒；X 闊而矮，重心低，最穩定。',
    r'A block tilted through $\theta$ topples if the vertical line through G falls outside the pivot edge, i.e. if $\tan\theta>\dfrac{\text{width}}{\text{height}}$. $\tan20^\circ=0.364$; X: $0.40/0.60=0.667$, falls back upright; Y: $0.30/1.00=0.30$, topples; Z: $0.50/1.60=0.3125$, topples. Choosing Z only: thinking only the tallest falls; X is wide and short with a low centre of gravity, so it is the most stable.',
    fig=fig25))

# c26 中：手推車上的箱
Q.append(mc(2, T,
    r'工人用手推車運送三個相同的均勻紙箱。手推車轉彎時，以下哪種擺放方法最不容易翻側？',
    r'A worker moves three identical uniform cartons on a trolley. Which of the following arrangements is least likely to topple when the trolley turns a corner?',
    ('三個紙箱並排平放在車板上', 'the three cartons placed side by side on the trolley base'),
    [('三個紙箱疊高放在車板中央', 'the three cartons stacked on top of one another at the centre of the base'),
     ('兩個紙箱並排，第三個疊在其中一個上', 'two cartons side by side with the third stacked on one of them'),
     ('三種方法一樣穩定，因為總重量相同', 'all three arrangements are equally stable since the total weight is the same')], 'B',
    r'並排平放時重心最低，傾側較大角度重量的作用線才會移出底面，所以最穩定。疊高令重心升高；總重量相同並不表示穩定性相同，穩定性取決於重心高低和底面闊度。',
    r'Side by side gives the lowest centre of gravity, so the trolley must tilt through a larger angle before the line of action of the weight leaves the base. Stacking raises the centre of gravity. Equal total weight does not mean equal stability, which depends on the height of the centre of gravity and the width of the base.'))

# c27 難：鋼木組合桿的重心
a, b, wa, wb = 0.60, 0.90, 12, 3.0
xg = (wa * a / 2 + wb * (a + b / 2)) / (wa + wb)
wrong = (wa * a / 2 + wb * b / 2) / (wa + wb)
Q.append(mc(3, T,
    r'一條長 0.60 m、重 12 N 的均勻鋼桿與一條長 0.90 m、重 3.0 N 的均勻木桿接成一條直桿，如圖所示。組合桿的重心離鋼桿的自由端 X 多遠？',
    r'A uniform steel rod 0.60 m long and of weight 12 N is joined end to end with a uniform wooden rod 0.90 m long and of weight 3.0 N to form a straight rod, as shown. How far is the centre of gravity of the combined rod from the free end X of the steel rod?',
    sf(xg, 2) + ' m', ['0.75 m', '0.60 m', sf(wrong, 2) + ' m'], 'C',
    r'對 X 取力矩：$15x=12\times0.30+3.0\times(0.60+0.45)=6.75$，$x=%s$ m。0.75 m：以為在組合桿的中點；0.60 m：以為在接口；0.33 m：木桿重心的位置漏了加 0.60 m。' % sf(xg, 2),
    r'Moments about X: $15x=12\times0.30+3.0\times(0.60+0.45)=6.75$, $x=%s$ m. 0.75 m: assuming the midpoint of the combined rod; 0.60 m: assuming the joint; 0.33 m: forgetting to add 0.60 m to the position of the wooden rod’s centre of gravity.' % sf(xg, 2),
    **figs(lambda L: comprod(L, a, b, 4.5, '%s 12 N' % W[L]['steel'], '%s 3.0 N' % W[L]['wood'], '0.60 m', '0.90 m'))))

# c28 難：伸出牆邊的最大長度（人行到盡頭）
Lp, Wp, Wm = 3.6, 240, 500
xo = Wp * (Lp / 2) / (Wp + Wm)
Q.append(mc(3, T,
    r'一塊長 3.6 m、重 240 N 的均勻木板平放在牆頂，部分伸出牆邊。一名重 500 N 的工人要沿木板行到伸出部分的外端而木板不翻側。木板最多可伸出牆邊多遠？',
    r'A uniform plank 3.6 m long and of weight 240 N lies flat on top of a wall with part of it projecting beyond the edge. A worker of weight 500 N wants to walk to the outer end of the projecting part without the plank tipping. What is the greatest length that can project beyond the edge?',
    sf(xo, 3) + ' m', [sf(Wp * 1.8 / Wm, 3) + ' m', sf(Wm * 1.8 / (Wp + Wm), 3) + ' m', sf(Wp * Lp / (Wp + Wm), 3) + ' m'], 'A',
    r'設伸出 $x$。快要翻側時對牆邊取力矩：木板重心在牆邊內 $(1.8-x)$，$500x=240(1.8-x)$，$740x=432$，$x=%s$ m。0.864 m：把木板重量的力臂當作 1.8 m；1.22 m：兩個重量對調；1.17 m：誤以為木板重心在離外端 3.6 m 處（用了板長而非一半），$500x=240(3.6-x)$。' % sf(xo, 3),
    r'Let the overhang be $x$. About the edge when on the point of tipping: the plank’s centre of gravity is $(1.8-x)$ inside the edge, $500x=240(1.8-x)$, $740x=432$, $x=%s$ m. 0.864 m: 1.8 m taken as the arm of the plank’s weight; 1.22 m: the two weights swapped; 1.17 m: the plank’s centre of gravity wrongly taken as 3.6 m (the full length, not half) from the outer end, $500x=240(3.6-x)$.' % sf(xo, 3)))

# c29 難：不均勻桿，加重後平衡點移動
x1, x2, F1, xF = 45, 55, 1.0, 90
Wr = F1 * (xF - x2) / (x2 - x1)
Q.append(mc(3, T,
    r'一條有 0 cm 至 100 cm 刻度的不均勻木桿單獨放在刀口上，刀口在 45 cm 刻度處時木桿剛好平衡。在 90 cm 刻度處掛上一個 1.0 N 的重物後，刀口要移到 55 cm 刻度處木桿才再次平衡。木桿的重量是多少？',
    r'A non-uniform wooden rod marked from 0 cm to 100 cm balances on its own on a knife-edge at the 45 cm mark. After a 1.0 N weight is hung at the 90 cm mark, the knife-edge must be moved to the 55 cm mark for the rod to balance again. What is the weight of the rod?',
    sf(Wr, 2) + ' N', ['4.5 N', '0.29 N', '1.6 N'], 'C',
    r'重心在 45 cm 處。對 55 cm 處取力矩：$W\times(55-45)=1.0\times(90-55)$，$W=%s$ N。4.5 N：用了 45 cm 作力臂；0.29 N：力臂對調；1.6 N：把刻度讀數直接當作力臂，$W\times55=1.0\times90$。' % sf(Wr, 2),
    r'The centre of gravity is at 45 cm. Moments about 55 cm: $W\times(55-45)=1.0\times(90-55)$, $W=%s$ N. 4.5 N: 45 cm used as an arm; 0.29 N: arms swapped; 1.6 N: the scale readings used directly as arms, $W\times55=1.0\times90$.' % sf(Wr, 2)))

# c30 難：桿伸出桌邊，外端有重物，最大伸出長度
Lr, Wr, Fe = 1.0, 2.0, 0.50
xo = Wr * (Lr / 2) / (Wr + Fe)
Q.append(mc(3, T,
    r'一條長 1.0 m、重 2.0 N 的均勻木條平放在桌面上，部分伸出桌邊。一個 0.50 N 的物體放在伸出部分的外端。木條最多可伸出桌邊多遠而不翻側？',
    r'A uniform wooden strip 1.0 m long and of weight 2.0 N lies flat on a table with part of it projecting beyond the edge. An object of weight 0.50 N is placed at the outer end of the projecting part. What is the greatest length that can project beyond the edge without the strip tipping?',
    sf(xo, 2) + ' m', ['0.50 m', '0.25 m', '0.67 m'], 'B',
    r'設伸出 $x$。對桌邊取力矩：$0.50x=2.0(0.50-x)$，$2.5x=1.0$，$x=%s$ m。0.50 m：忽略外端的物體；0.25 m：誤算 $0.50\times\frac{0.50}{1.0}$；0.67 m：把木條重心放錯在桌邊外。' % sf(xo, 2),
    r'Let the overhang be $x$. About the table edge: $0.50x=2.0(0.50-x)$, $2.5x=1.0$, $x=%s$ m. 0.50 m: the object ignored; 0.25 m: $0.50\times\frac{0.50}{1.0}$ wrongly used; 0.67 m: the strip’s centre of gravity wrongly placed outside the edge.' % sf(xo, 2)))

# c31 難：L 形薄片重心（方格）
rects = [(0, 0, 6, 2), (0, 2, 2, 6)]
A = [(x2 - x1) * (y2 - y1) for x1, y1, x2, y2 in rects]
cx = sum(a * (r[0] + r[2]) / 2 for a, r in zip(A, rects)) / sum(A)
cy = sum(a * (r[1] + r[3]) / 2 for a, r in zip(A, rects)) / sum(A)
assert abs(cx - 2.2) < 1e-9 and abs(cy - 2.2) < 1e-9
figL = lamina_end(lamina(rects, 7, 7), [(0, 0), (6, 0), (6, 2), (2, 2), (2, 6), (0, 6)], 7, 7)
Q.append(mc(3, T,
    r'一塊均勻的 L 形薄片放在方格上，每格的邊長是 1 cm，如圖所示。薄片的重心的坐標 $(x, y)$ 是多少？',
    r'A uniform L-shaped thin sheet is drawn on a grid of 1 cm squares, as shown. What are the coordinates $(x, y)$ of its centre of gravity?',
    '(2.2 cm, 2.2 cm)', ['(2.0 cm, 2.5 cm)', '(3.0 cm, 3.0 cm)', '(2.5 cm, 2.0 cm)'], 'D',
    r'把薄片分成兩個長方形：底部 6 cm $\times$ 2 cm（面積 12 cm$^2$，重心 (3, 1)）及左上 2 cm $\times$ 4 cm（面積 8 cm$^2$，重心 (1, 4)）。重量與面積成正比：$x=\dfrac{12\times3+8\times1}{20}=2.2$ cm，$y=\dfrac{12\times1+8\times4}{20}=2.2$ cm。(2.0, 2.5)：直接平均兩個重心，沒有按重量加權；(3.0, 3.0)：外框正方形的中心；(2.5, 2.0)：把未加權的結果坐標對調。',
    r'Split the sheet into two rectangles: bottom 6 cm $\times$ 2 cm (area 12 cm$^2$, centre (3, 1)) and upper-left 2 cm $\times$ 4 cm (area 8 cm$^2$, centre (1, 4)). Weight is proportional to area: $x=\dfrac{12\times3+8\times1}{20}=2.2$ cm, $y=\dfrac{12\times1+8\times4}{20}=2.2$ cm. (2.0, 2.5): simple average of the two centres without weighting; (3.0, 3.0): centre of the bounding square; (2.5, 2.0): unweighted result with coordinates swapped.',
    fig=figL))

# c32 難：米尺上砝碼移位後的平衡點
m1, pv1 = 100, 30
Mr = m1 * pv1 / (50 - pv1)
xn = (m1 * 10 + Mr * 50) / (m1 + Mr)
Mw = m1 * pv1 / 50
xw = (m1 * 10 + Mw * 50) / (m1 + Mw)
Mw2 = 200
xw2 = (m1 * 10 + Mw2 * 50) / (m1 + Mw2)
Q.append(mc(3, T,
    r'一把均勻米尺在 0 cm 刻度處放了一個 100 g 的砝碼後，放在 30 cm 刻度處的刀口上剛好平衡。若把砝碼移到 10 cm 刻度處，刀口要放在哪個刻度，米尺才可平衡？',
    r'A uniform metre rule with a 100 g mass at its 0 cm mark just balances on a knife-edge at the 30 cm mark. If the mass is moved to the 10 cm mark, at which mark must the knife-edge be placed for the rule to balance?',
    sf(xn, 2) + ' cm', ['40 cm', sf(xw, 2) + ' cm', sf(xw2, 2) + ' cm'], 'A',
    r'先求米尺質量：$100\times30=M\times(50-30)$，$M=150$ g。設新平衡點 $x$：$100(x-10)=150(50-x)$，$250x=8500$，$x=%s$ cm。40 cm：以為刀口跟砝碼一樣移 10 cm；25 cm：誤以為 $M=100\times\frac{30}{50}=60$ g；37 cm：誤以為 $M=200$ g。' % sf(xn, 2),
    r'First the mass of the rule: $100\times30=M\times(50-30)$, $M=150$ g. Let the new balance point be $x$: $100(x-10)=150(50-x)$, $250x=8500$, $x=%s$ cm. 40 cm: moving the knife-edge 10 cm like the mass; 25 cm: taking $M=100\times\frac{30}{50}=60$ g; 37 cm: taking $M=200$ g.' % sf(xn, 2)))
assert sf(xw, 2) == '25' and sf(xw2, 2) == '37'

# c33 中：木塊穩定性（判斷）
Q.append(mc(2, T,
    r'一塊均勻長方體木塊豎立在水平地面上。以下哪些陳述是正確的？\par (1) 若木塊的質量加倍而尺寸不變，令它翻倒所需傾側的角度不變。\par (2) 底面闊度相同時，較高的木塊在較小的傾側角度便會翻倒。\par (3) 把木塊改為平放（較闊的一面着地），木塊較難翻倒。',
    r'A uniform rectangular block stands upright on level ground. Which of the following statements are correct?\par (1) If the mass of the block is doubled with the same dimensions, the angle of tilt needed to make it topple is unchanged.\par (2) For the same width of base, a taller block topples at a smaller angle of tilt.\par (3) If the block is laid flat (with a wider face on the ground), it is harder to topple.',
    st('123'), [st('12'), st('23'), st('3')], 'C',
    r'木塊翻倒的條件是重心的豎直線移出底面，只與重心高度和底面闊度有關。(1) 對：質量加倍，重心位置不變，翻倒角度不變。(2) 對：重心較高，傾側較小角度豎直線便移出底面。(3) 對：平放時重心較低、底面較闊。',
    r'A block topples when the vertical line through its centre of gravity moves outside the base; this depends only on the height of the centre of gravity and the width of the base. (1) Correct: doubling the mass does not move the centre of gravity. (2) Correct: a higher centre of gravity leaves the base at a smaller tilt. (3) Correct: laid flat, the centre of gravity is lower and the base wider.'))

# =====================================================================
# MC：力矩原理（principle）17 題
# =====================================================================
T = 'principle'

# p1 易：蹺蹺板
Wa, da, Wb = 280, 2.0, 350
db = Wa * da / Wb
Q.append(mc(1, T,
    r'一塊輕蹺蹺板在中點以支點承托。一名重 280 N 的小孩坐在支點左方 2.0 m 處。一名重 350 N 的小孩應坐在支點右方多遠處，蹺蹺板才可保持水平？',
    r'A light seesaw is pivoted at its midpoint. A child of weight 280 N sits 2.0 m to the left of the pivot. How far to the right of the pivot should a child of weight 350 N sit for the seesaw to stay horizontal?',
    sf(db, 2) + ' m', [sf(Wb * da / Wa, 2) + ' m', '2.0 m', '0.80 m'], 'A',
    r'$350\times d=280\times2.0$，$d=%s$ m。2.5 m：兩個重量對調；2.0 m：以為兩人要坐在相同距離；0.80 m：誤算 $2.0\times\frac{280}{700}$。' % sf(db, 2),
    r'$350\times d=280\times2.0$, $d=%s$ m. 2.5 m: weights swapped; 2.0 m: assuming equal distances; 0.80 m: $2.0\times\frac{280}{700}$ wrongly used.' % sf(db, 2),
    fig=beam('zh', 0, 8.0, 4.0, forces=[(0.8, 'd', 0.9, '280 N'), (4.0 + db * 1.6, 'd', 0.9, '350 N')], dims=[(0.8, 4.0, '2.0 m', -0.85), (4.0, 4.0 + db * 1.6, '$d$', -0.85)])))

# p2 易：力矩原理的敘述
Q.append(mc(1, T,
    r'以下哪一項是力矩原理的正確敘述？',
    r'Which of the following is a correct statement of the principle of moments?',
    ('物體平衡時，對任何一點，順時針力矩之和等於逆時針力矩之和。', 'When a body is in equilibrium, the sum of clockwise moments about any point equals the sum of anticlockwise moments about the same point.'),
    [('物體平衡時，使物體順時針轉動的力之和等於使物體逆時針轉動的力之和。', 'When a body is in equilibrium, the sum of the forces turning it clockwise equals the sum of the forces turning it anticlockwise.'),
     ('物體平衡時，只有對其重心取力矩，順時針力矩之和才等於逆時針力矩之和。', 'When a body is in equilibrium, the clockwise and anticlockwise moments balance only when moments are taken about its centre of gravity.'),
     ('物體平衡時，作用於物體的每一個力的力矩都是零。', 'When a body is in equilibrium, the moment of every force acting on it is zero.')], 'C',
    r'力矩原理比較的是力矩（力 $\times$ 垂直距離），不是力；而且對任何一點都成立。平衡時是合力矩為零，個別力的力矩不一定是零。',
    r'The principle compares moments (force $\times$ perpendicular distance), not forces, and it holds about any point. In equilibrium the net moment is zero, but individual moments need not be zero.'))

# p3 易：開瓶器
Fe, de, dl = 15, 9.0, 1.5
Fl = Fe * de / dl
Q.append(mc(1, T,
    r'用開瓶器開汽水瓶蓋時，開瓶器以瓶蓋頂的邊緣為支點。手在離支點 9.0 cm 處施加 15 N 的力（垂直於開瓶器），開瓶器在離支點 1.5 cm 處作用於瓶蓋。開瓶器作用於瓶蓋的力是多少？（假設各力都垂直於開瓶器。）',
    r'When a bottle opener is used to remove a bottle cap, it turns about the edge of the top of the cap. The hand applies a force of 15 N, perpendicular to the opener, at 9.0 cm from the pivot, and the opener acts on the cap at 1.5 cm from the pivot. What is the force exerted by the opener on the cap? (Assume all forces are perpendicular to the opener.)',
    sf(Fl, 2) + ' N', ['2.5 N', '135 N', sf(Fe * (de - dl) / dl, 2) + ' N'], 'B',
    r'$F\times1.5=15\times9.0$，$F=%s$ N。2.5 N：距離對調；135 N：那是力矩的數值（N cm）；75 N：誤用兩個作用點之間的距離 7.5 cm。' % sf(Fl, 2),
    r'$F\times1.5=15\times9.0$, $F=%s$ N. 2.5 N: distances swapped; 135 N: that is the moment in N cm; 75 N: the distance 7.5 cm between the two points wrongly used.' % sf(Fl, 2)))

# p4 易：米尺中點承托，求重物位置
F1, x1, F2 = 2.0, 15, 3.5
d2 = F1 * (50 - x1) / F2
Q.append(mc(1, T,
    r'一把均勻米尺以 50 cm 刻度處的刀口承托。一個 2.0 N 的重物掛在 15 cm 刻度處。另一個 3.5 N 的重物要掛在哪個刻度，米尺才可保持水平？',
    r'A uniform metre rule is supported by a knife-edge at the 50 cm mark. A 2.0 N weight is hung at the 15 cm mark. At which mark must a 3.5 N weight be hung for the rule to stay horizontal?',
    sf(50 + d2, 2) + ' cm', ['85 cm', '30 cm', '20 cm'], 'D',
    r'米尺重量作用於刀口，力矩是零。$3.5\times d=2.0\times35$，$d=20$ cm，在刀口右方，即 %s cm 刻度。85 cm：以為兩邊距離相同；30 cm：放錯在刀口同一邊；20 cm：把距離當作刻度。' % sf(50 + d2, 2),
    r'The rule’s weight acts at the knife-edge and has no moment. $3.5\times d=2.0\times35$, $d=20$ cm to the right of the knife-edge, i.e. the %s cm mark. 85 cm: assuming equal distances; 30 cm: placed on the same side; 20 cm: distance taken as the mark.' % sf(50 + d2, 2)))

# p5 易：吊飾輕桿
F1, d1, F2 = 0.40, 12, 0.30
d2 = F1 * d1 / F2
Q.append(mc(1, T,
    r'一個吊飾由一枝輕桿以一條繩在 X 點吊起。一個 0.40 N 的小鳥模型掛在 X 左方 12 cm 處，一個 0.30 N 的小魚模型要掛在 X 右方多遠處，輕桿才可保持水平？',
    r'A hanging decoration consists of a light rod hung by a string at point X. A model bird of weight 0.40 N hangs 12 cm to the left of X. How far to the right of X must a model fish of weight 0.30 N hang for the rod to stay horizontal?',
    sf(d2, 2) + ' cm', ['9.0 cm', '12 cm', '24 cm'], 'C',
    r'$0.30\times d=0.40\times12$，$d=%s$ cm。9.0 cm：重量對調；12 cm：以為距離相同；24 cm：誤以為距離要加倍。' % sf(d2, 2),
    r'$0.30\times d=0.40\times12$, $d=%s$ cm. 9.0 cm: weights swapped; 12 cm: assuming equal distances; 24 cm: wrongly doubling the distance.' % sf(d2, 2)))

# p6 中：前臂模型
dm, dw, db, Ww, Wb = 4.0, 15, 32, 15, 30
Fm = (Ww * dw + Wb * db) / dm
Q.append(mc(2, T,
    r'圖中所示為一名學生手持一個 30 N 的球、前臂保持水平的簡化模型。前臂可繞肘部轉動，重 15 N，重心離肘部 15 cm；球離肘部 32 cm；二頭肌在離肘部 4.0 cm 處豎直向上拉前臂。二頭肌的拉力 $F$ 是多少？',
    r'The figure shows a simplified model of a student holding a 30 N ball with the forearm horizontal. The forearm can turn about the elbow; it weighs 15 N with its centre of gravity 15 cm from the elbow; the ball is 32 cm from the elbow; the biceps pulls the forearm vertically upwards at 4.0 cm from the elbow. What is the pull $F$ of the biceps?',
    sf(Fm, 3) + ' N', ['240 N', '360 N', '45.0 N'], 'D',
    r'對肘部取力矩：$4.0F=15\times15+30\times32=1185$，$F=%s$ N。240 N：漏了前臂的重量；360 N：把前臂重量也放在 32 cm；45.0 N：以為拉力等於向下的力之和。' % sf(Fm, 3),
    r'Moments about the elbow: $4.0F=15\times15+30\times32=1185$, $F=%s$ N. 240 N: forearm weight left out; 360 N: forearm weight also placed at 32 cm; 45.0 N: assuming the pull equals the total downward force.' % sf(Fm, 3),
    **figs(lambda L: forearm(L, dm, dw, db, 0.2, '$F$', '15 N', '30 N', '4.0 cm', '15 cm', '32 cm'))))

# p7 中：手推車
Wt, dG, dH = 900, 0.40, 1.2
Fh = Wt * dG / dH
Q.append(mc(2, T,
    r'一架載了泥沙的獨輪手推車總重 900 N，重心 G 離車輪軸 0.40 m（水平距離）；手柄離車輪軸 1.2 m（水平距離）。工人在手柄施加一個豎直向上的力 $F$，使手推車的腳剛好離地，如圖所示。$F$ 是多少？',
    r'A wheelbarrow loaded with sand has a total weight of 900 N, with its centre of gravity G 0.40 m (horizontally) from the wheel axle; the handles are 1.2 m (horizontally) from the axle. A worker applies a vertical upward force $F$ at the handles so that the legs of the wheelbarrow just leave the ground, as shown. What is $F$?',
    sf(Fh, 3) + ' N', ['2700 N', '600 N', '450 N'], 'B',
    r'對車輪軸取力矩：$F\times1.2=900\times0.40$，$F=%s$ N。2700 N：距離對調；600 N：那是車輪承受的力；450 N：誤用 G 至手柄的距離 0.80 m。' % sf(Fh, 3),
    r'Moments about the axle: $F\times1.2=900\times0.40$, $F=%s$ N. 2700 N: distances swapped; 600 N: that is the force on the wheel; 450 N: the distance 0.80 m from G to the handles wrongly used.' % sf(Fh, 3),
    **figs(lambda L: barrow(L, dG, dH, 4.5, '900 N', '$F$', '0.40 m', '1.2 m'))))

# p8 中：胡桃夾
dn, dh, Fn = 2.5, 15, 180
Fh = Fn * dn / dh
Q.append(mc(2, T,
    r'一個胡桃夾由兩枝以鉸鏈連接的臂組成。胡桃放在離鉸鏈 2.5 cm 處，手在離鉸鏈 15 cm 處握着兩臂，向內施力。若要夾碎胡桃，兩臂各須對胡桃施加 180 N 的力，手對每一枝臂須施加多大的力？（假設各力都垂直於臂。）',
    r'A nutcracker consists of two arms joined by a hinge. A nut is placed 2.5 cm from the hinge, and the hand squeezes the arms at 15 cm from the hinge. To crack the nut, each arm must exert a force of 180 N on it. What force must the hand apply to each arm? (Assume all forces are perpendicular to the arms.)',
    sf(Fh, 2) + ' N', ['1080 N', '90 N', sf(Fn * dn / (dh - dn), 2) + ' N'], 'A',
    r'對鉸鏈取力矩（每一枝臂）：$F\times15=180\times2.5$，$F=%s$ N。1080 N：距離對調；90 N：以為兩臂平分 180 N 而沒有用力矩；36 N：誤用胡桃與手的距離 12.5 cm。' % sf(Fh, 2),
    r'Moments about the hinge (each arm): $F\times15=180\times2.5$, $F=%s$ N. 1080 N: distances swapped; 90 N: halving 180 N without using moments; 36 N: the distance 12.5 cm between nut and hand wrongly used.' % sf(Fh, 2)))

# p9 中：兩臂不等長的天平
a1, a2, ms = 10.0, 10.5, 500
mt = ms * a1 / a2
Q.append(mc(2, T,
    r'一個天平的橫桿兩臂不等長：左臂長 10.0 cm，右臂長 10.5 cm；兩個秤盤空置時橫桿保持水平。把一件貨物放在右盤，在左盤放 500 g 的砝碼，橫桿剛好水平。貨物的真正質量是多少？',
    r'The beam of a balance has unequal arms: the left arm is 10.0 cm long and the right arm 10.5 cm long; with both pans empty the beam stays horizontal. When a parcel is placed in the right pan, a 500 g standard mass in the left pan makes the beam just horizontal. What is the true mass of the parcel?',
    sf(mt, 3) + ' g', [sf(ms * a2 / a1, 3) + ' g', '500 g', sf(mt / 2, 3) + ' g'], 'C',
    r'$m\times10.5=500\times10.0$，$m=%s$ g（貨物在較長的臂，所以較輕便可平衡）。525 g：臂長對調；500 g：以為天平準確；238 g：再多除以 2。' % sf(mt, 3),
    r'$m\times10.5=500\times10.0$, $m=%s$ g (the parcel is on the longer arm, so a smaller mass balances). 525 g: arms swapped; 500 g: assuming the balance is accurate; 238 g: wrongly halved.' % sf(mt, 3)))

# p10 中：剪刀（判斷）
Q.append(mc(2, T,
    r'一名學生用剪刀剪一塊厚紙板。以下哪些陳述是正確的？\par (1) 把紙板放近剪刀的轉軸，所需的力較小。\par (2) 手柄較長的剪刀剪同一塊紙板時，手需要施加較大的力。\par (3) 手施加的力不變時，施力點離轉軸愈遠，手的力對轉軸的力矩愈大。',
    r'A student cuts a piece of thick cardboard with a pair of scissors. Which of the following statements are correct?\par (1) Placing the cardboard closer to the pivot of the scissors requires a smaller force.\par (2) A pair of scissors with longer handles requires a larger force from the hand to cut the same cardboard.\par (3) For the same force from the hand, the farther the point of application is from the pivot, the larger the moment of the hand’s force about the pivot.',
    st('13'), [st('1'), st('12'), st('23')], 'B',
    r'由力矩原理，手的力 $\times$ 手的力臂 = 紙板的阻力 $\times$ 紙板的力臂。(1) 對：紙板的力臂減小，所需的力較小。(2) 錯：手柄較長，手的力臂較大，所需的力較小。(3) 對：力矩 = 力 $\times$ 垂直距離。',
    r'By the principle of moments, hand force $\times$ its arm = resisting force $\times$ its arm. (1) Correct: the cardboard’s arm is smaller, so less force is needed. (2) Wrong: longer handles give a larger arm for the hand, so less force is needed. (3) Correct: moment = force $\times$ perpendicular distance.'))

# p11 中：蹺蹺板兩人向外移
Q.append(mc(2, T,
    r'一塊輕蹺蹺板在中點以支點承托。重 300 N 的小孩 A 坐在支點左方 2.0 m 處，重 400 N 的小孩 B 坐在支點右方 1.5 m 處，蹺蹺板保持水平。其後兩人各自向外（遠離支點）移 0.5 m。蹺蹺板會怎樣？',
    r'A light seesaw is pivoted at its midpoint. Child A of weight 300 N sits 2.0 m to the left of the pivot and child B of weight 400 N sits 1.5 m to the right, and the seesaw is horizontal. Each child then moves 0.5 m outwards (away from the pivot). What happens to the seesaw?',
    ('B 的一邊向下傾', 'B’s side tips down'),
    [('A 的一邊向下傾', 'A’s side tips down'), ('仍然保持水平', 'it stays horizontal'), ('要視乎蹺蹺板的長度才能決定', 'it depends on the length of the seesaw')], 'D',
    r'移動後：A 的力矩 $=300\times2.5=750$ N m（逆時針），B 的力矩 $=400\times2.0=800$ N m（順時針）。順時針力矩較大，B 的一邊向下傾。兩人移動相同距離，較重的 B 增加的力矩較多（$400\times0.5>300\times0.5$）。',
    r'After moving: moment of A $=300\times2.5=750$ N m (anticlockwise), moment of B $=400\times2.0=800$ N m (clockwise). The clockwise moment is larger, so B’s side tips down. For the same shift, the heavier B gains more moment ($400\times0.5>300\times0.5$).'))

# p12 中：釣魚竿
Fh2, dh2, Ff, df = None, 0.30, 6.0, 2.4
Fh2 = Ff * df / dh2
Q.append(mc(2, T,
    r'一名釣魚人一手握着一枝輕釣魚竿的末端（作為支點），另一手在離末端 0.30 m 處施加一個豎直向上的力 $F$，使竿保持水平。一條重 6.0 N 的魚吊在離末端 2.4 m 處。$F$ 是多少？',
    r'An angler holds the end of a light fishing rod with one hand (acting as the pivot), and the other hand applies a vertical upward force $F$ at 0.30 m from the end to keep the rod horizontal. A fish of weight 6.0 N hangs from the rod 2.4 m from the end. What is $F$?',
    sf(Fh2, 2) + ' N', ['0.75 N', '54 N', sf(Ff * (df - dh2) / dh2, 2) + ' N'], 'A',
    r'對末端取力矩：$F\times0.30=6.0\times2.4$，$F=%s$ N。0.75 N：距離對調；54 N：把魚的重量也加上；42 N：誤用魚與手的距離 2.1 m。' % sf(Fh2, 2),
    r'Moments about the end: $F\times0.30=6.0\times2.4$, $F=%s$ N. 0.75 N: distances swapped; 54 N: the fish’s weight added on; 42 N: the distance 2.1 m between fish and hand wrongly used.' % sf(Fh2, 2)))

# p13 中：輕桿三個重物
Fa, da, Fb, dbb, dc = 3.0, 0.20, 2.0, 0.10, 0.25
Wc = (Fa * da + Fb * dbb) / dc
Q.append(mc(2, T,
    r'一枝輕桿以一條繩在 X 點吊起。一個 3.0 N 的重物掛在 X 左方 0.20 m 處，一個 2.0 N 的重物掛在 X 左方 0.10 m 處，一個重 $W$ 的物體掛在 X 右方 0.25 m 處，輕桿保持水平，如圖所示。$W$ 是多少？',
    r'A light rod is hung by a string at point X. A 3.0 N weight hangs 0.20 m to the left of X, a 2.0 N weight hangs 0.10 m to the left of X, and an object of weight $W$ hangs 0.25 m to the right of X, so that the rod is horizontal, as shown. What is $W$?',
    sf(Wc, 2) + ' N', ['5.0 N', sf(Fa * da / dc, 2) + ' N', '1.6 N'], 'C',
    r'$0.25W=3.0\times0.20+2.0\times0.10=0.80$，$W=%s$ N。5.0 N：以為要等於左邊重量之和；2.4 N：漏了 2.0 N 的力矩；1.6 N：誤把 0.80 除以 0.50。' % sf(Wc, 2),
    r'$0.25W=3.0\times0.20+2.0\times0.10=0.80$, $W=%s$ N. 5.0 N: assuming it equals the total weight on the left; 2.4 N: the moment of the 2.0 N weight left out; 1.6 N: 0.80 wrongly divided by 0.50.' % sf(Wc, 2),
    fig=PIC + rod(0, 4.0, 0, 0.1) + r'\draw[thick] (1.8,0.05) -- (1.8,1.1);' + ceil(1.1, 2.5, 1.1) +
        r'\node[above left,inner sep=2pt] at (1.8,0.05) {X};' +
        hang(0, -0.05, '3.0 N', side='left') + hang(1.0, -0.05, '2.0 N') + hang(3.8, -0.05, '$W$') +
        dimh(0, 1.8, -1.3, '0.20 m') + dimh(1.0, 1.8, -1.85, '0.10 m') + dimh(1.8, 3.8, -1.3, '0.25 m') + END))

# p14 中：鉗剪鐵線
db_, dh_, Fh_ = 1.8, 12, 60
Fb_ = Fh_ * dh_ / db_
Q.append(mc(2, T,
    r'一名技工用鉗剪斷一條鐵線。鐵線在離鉗的轉軸 1.8 cm 處，手在離轉軸 12 cm 處對每一枝手柄施加 60 N 的力（垂直於手柄）。鉗口作用於鐵線的力是多少？',
    r'A technician cuts a wire with a pair of pliers. The wire is 1.8 cm from the pivot of the pliers, and the hand applies a force of 60 N to each handle (perpendicular to the handle) at 12 cm from the pivot. What is the force exerted by the jaws on the wire?',
    sf(Fb_, 3) + ' N', ['9.0 N', '460 N', sf(Fh_ * (dh_ - db_) / db_, 3) + ' N'], 'D',
    r'$F\times1.8=60\times12$，$F=%s$ N。9.0 N：距離對調；460 N：把手的力也加上；340 N：誤用手與鐵線之間的距離 10.2 cm。' % sf(Fb_, 3),
    r'$F\times1.8=60\times12$, $F=%s$ N. 9.0 N: distances swapped; 460 N: the hand’s force added on; 340 N: the distance 10.2 cm between hand and wire wrongly used.' % sf(Fb_, 3)))

# p15 難：不等臂天平兩邊各秤一次
m1, m2 = 250, 360
mt = math.sqrt(m1 * m2)
Q.append(mc(3, T,
    r'一個天平兩臂不等長，但兩個秤盤空置時橫桿保持水平。把一件物體放在左盤，須在右盤放 250 g 的砝碼才平衡；把同一物體改放在右盤，須在左盤放 360 g 的砝碼才平衡。物體的真正質量是多少？',
    r'A balance has arms of unequal length, but its beam is horizontal when both pans are empty. With an object in the left pan, 250 g of standard masses in the right pan balance it; with the same object in the right pan, 360 g in the left pan balance it. What is the true mass of the object?',
    sf(mt, 3) + ' g', ['250 g', '110 g', '610 g'], 'B',
    r'設左、右臂長 $a$、$b$。$m a=250b$，$360a=m b$。兩式相乘：$m^2ab=250\times360\,ab$，$m=\sqrt{250\times360}=%s$ g。250 g：只用了第一次的讀數，以為天平準確；110 g：兩個讀數之差；610 g：兩個讀數之和。' % sf(mt, 3),
    r'Let the left and right arms be $a$ and $b$. $ma=250b$ and $360a=mb$. Multiplying: $m^2ab=250\times360\,ab$, $m=\sqrt{250\times360}=%s$ g. 250 g: only the first reading used, as if the balance were accurate; 110 g: their difference; 610 g: their sum.' % sf(mt, 3)))

# p16 難：兩層吊飾
Wr_, ar, al = 0.60, 0.30, 0.20
Wlow = Wr_ * ar / al
p1_, p2_ = 0.10, 0.08
WA = Wlow * p2_ / (p1_ + p2_)
WB = Wlow - WA
assert abs(WA - 0.40) < 1e-9 and abs(WB - 0.50) < 1e-9


def mob(L):
    s = PIC + ceil(0.9, 2.3, 2.6) + r'\draw[thick] (1.6,2.6) -- (1.6,1.5);'
    s += rod(0.0, 4.2, 1.5, 0.08) + r'\node[below left,inner sep=2pt] at (1.6,1.46) {X};'
    s += r'\draw (0.0,1.46) -- (0.0,0.6);' + hang(4.2, 1.46, '0.60 N', 0.5)
    s += rod(-1.4, 1.12, 0.6, 0.08) + r'\node[above right,inner sep=2pt] at (0.0,0.64) {Y};'
    s += hang(-1.4, 0.56, '$P$', 0.5, 'left') + hang(1.12, 0.56, '$Q$', 0.5)
    s += r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (0,2.0) -- (1.6,2.0) node[midway,above,inner sep=1pt] {0.20 m};'
    s += r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (1.6,2.0) -- (4.2,2.0) node[midway,above,inner sep=1pt] {0.30 m};'
    s += dimh(-1.4, 0.0, -0.75, '0.10 m') + dimh(0.0, 1.12, -0.75, '0.08 m')
    return s + END


Q.append(mc(3, T,
    r'圖中所示的吊飾由兩枝輕桿組成。上桿以繩在 X 點吊起，左端（X 左方 0.20 m）吊着下桿的 Y 點，右端（X 右方 0.30 m）掛着一個 0.60 N 的物體。下桿的兩端分別掛着重 $P$（Y 左方 0.10 m）及 $Q$（Y 右方 0.08 m）的物體。兩枝桿都保持水平。$P$ 是多少？',
    r'The hanging decoration shown consists of two light rods. The upper rod is hung by a string at X; its left end (0.20 m to the left of X) supports the lower rod at Y, and its right end (0.30 m to the right of X) carries a 0.60 N object. The lower rod carries objects of weights $P$ (0.10 m to the left of Y) and $Q$ (0.08 m to the right of Y). Both rods are horizontal. What is $P$?',
    sf(WA, 2) + ' N', [sf(WB, 2) + ' N', sf(Wlow / 2, 2) + ' N', sf(Wlow * p2_ / p1_, 2) + ' N'], 'B',
    r'上桿對 X：下桿總重 $\times0.20=0.60\times0.30$，總重 $=P+Q=0.90$ N。下桿對 Y：$0.10P=0.08Q$。解得 $P=%s$ N，$Q=%s$ N。0.50 N：把 $P$、$Q$ 對調；0.45 N：以為平分；0.72 N：誤算 $0.90\times\frac{0.08}{0.10}$。' % (sf(WA, 2), sf(WB, 2)),
    r'Upper rod about X: total weight of lower part $\times0.20=0.60\times0.30$, so $P+Q=0.90$ N. Lower rod about Y: $0.10P=0.08Q$. Hence $P=%s$ N and $Q=%s$ N. 0.50 N: $P$ and $Q$ swapped; 0.45 N: assuming equal shares; 0.72 N: $0.90\times\frac{0.08}{0.10}$ wrongly used.' % (sf(WA, 2), sf(WB, 2)),
    **figs(mob)))

# p17 難：蹺蹺板（判斷）
Q.append(mc(3, T,
    r'一塊輕蹺蹺板在中點以支點承托。重 500 N 的 P 坐在支點左方 1.2 m 處，重 300 N 的 Q 坐在支點右方 2.0 m 處，蹺蹺板保持水平。以下哪些陳述是正確的？\par (1) 若兩人都向支點移近 0.5 m，P 的一邊會向下傾。\par (2) 若兩人都向外移 0.5 m，P 的一邊會向下傾。\par (3) 若 Q 手上多拿一個 50 N 的袋，P 須向外移 0.20 m，蹺蹺板才再次平衡。',
    r'A light seesaw is pivoted at its midpoint. P of weight 500 N sits 1.2 m to the left of the pivot and Q of weight 300 N sits 2.0 m to the right, and the seesaw is horizontal. Which of the following statements are correct?\par (1) If both move 0.5 m towards the pivot, P’s side tips down.\par (2) If both move 0.5 m outwards, P’s side tips down.\par (3) If Q also holds a 50 N bag, P must move 0.20 m outwards for the seesaw to balance again.',
    st('23'), [st('1'), st('2'), st('13')], 'D',
    r'(1) 錯：P $500\times0.7=350$ N m，Q $300\times1.5=450$ N m，Q 的一邊向下傾。(2) 對：P $500\times1.7=850$ N m，Q $300\times2.5=750$ N m，P 的一邊向下傾。(3) 對：$500d=350\times2.0$，$d=1.4$ m，向外移 0.20 m。',
    r'(1) Wrong: P $500\times0.7=350$ N m, Q $300\times1.5=450$ N m, so Q’s side tips down. (2) Correct: P $500\times1.7=850$ N m, Q $300\times2.5=750$ N m, so P’s side tips down. (3) Correct: $500d=350\times2.0$, $d=1.4$ m, i.e. 0.20 m outwards.'))

# =====================================================================
# SQ：重心與均勻桿（cg）20 題
# =====================================================================
T = 'cg'

# Q1 易：用砝碼求米尺重量
pv, xl, Fl = 28, 4, 0.50
Wr = Fl * (pv - xl) / (50 - pv)
Q.append(sq(1, T,
    r'一名學生用以下方法量度一把均勻米尺的重量：把米尺放在 28 cm 刻度處的刀口上，再把一個 0.50 N 的砝碼掛在 4 cm 刻度處，米尺剛好保持水平，如圖所示。',
    r'A student measures the weight of a uniform metre rule as follows: the rule is placed on a knife-edge at the 28 cm mark and a 0.50 N weight is hung at the 4 cm mark, so that the rule just stays horizontal, as shown.',
    [P(1, 2, r'米尺的重量作用於哪一點？它與刀口相距多遠？', r'At which point does the weight of the rule act? How far is it from the knife-edge?',
       r'50 cm 刻度處（中點），與刀口相距 22 cm', r'At the 50 cm mark (midpoint), 22 cm from the knife-edge', '1'),
     P(2, 3, r'求米尺的重量。', r'Find the weight of the rule.',
       r'$W\times22=0.50\times24$ (1M)；$W=%s$ N (1A)' % sf(Wr, 3), r'$W\times22=0.50\times24$ (1M); $W=%s$ N (1A)' % sf(Wr, 3), '1M+1A'),
     P(2, 3, r'另一名學生建議把刀口放在 50 cm 刻度處再做實驗。解釋為何這樣不能求出米尺的重量。', r'Another student suggests placing the knife-edge at the 50 cm mark instead. Explain why the weight of the rule cannot then be found.',
       r'米尺的重量作用於刀口，對刀口的力矩是零 (1)；方程中沒有米尺重量這一項，所以無法求出 (1)',
       r'The weight of the rule then acts at the knife-edge and its moment about the knife-edge is zero (1); the weight does not appear in the moment equation, so it cannot be found (1)', '1+1')],
    fig=mrule(piv=28, loads=[(4, '0.50 N')], marks=[4, 28, 50])))

# Q2 易：鉛垂線法
Q.append(sq(1, T,
    r'一名學生要找出一塊不規則形狀的薄紙板的重心。她有一枝針、一個固定在支架上的軟木塞、一條鉛垂線（一端繫有小重物的線）及一枝鉛筆。',
    r'A student wants to locate the centre of gravity of an irregular thin piece of cardboard. She has a pin, a cork clamped on a stand, a plumb line (a thread with a small weight at one end) and a pencil.',
    [P(3, 5, r'描述她應如何進行實驗。', r'Describe how she should carry out the experiment.',
       r'在紙板近邊緣處刺一個小孔，用針穿過小孔把紙板掛在軟木塞上，讓它自由擺動至靜止 (1)；把鉛垂線掛在針上，沿鉛垂線在紙板上畫一條直線 (1)；在另一位置刺孔重複步驟，兩條直線的交點便是重心 (1)',
       r'Make a small hole near the edge, hang the cardboard on the pin in the cork so that it can swing freely, and let it come to rest (1); hang the plumb line from the pin and draw a line along it on the cardboard (1); repeat with a hole at another position; the intersection of the two lines is the centre of gravity (1)', '1+1+1'),
     P(2, 3, r'解釋為何紙板的重心必定位於沿鉛垂線所畫的直線上。', r'Explain why the centre of gravity must lie on the line drawn along the plumb line.',
       r'紙板靜止時，合力矩為零，重量對懸點的力矩必須是零 (1)；所以重量的作用線（即通過重心的豎直線）必須通過懸點，重心在懸點正下方的豎直線上 (1)',
       r'At rest the net moment is zero, so the moment of the weight about the point of suspension must be zero (1); hence the line of action of the weight (the vertical line through the centre of gravity) passes through the point of suspension, so the centre of gravity lies on the vertical line below it (1)', '1+1'),
     P(1, 2, r'建議一個方法核對結果。', r'Suggest a way to check the result.',
       r'在第三個位置刺孔再懸掛，所畫的直線應通過同一交點 (1)', r'Hang the cardboard from a third hole; the line drawn should pass through the same intersection (1)', '1')]))

# Q3 易：抬起均勻木板一端
Lp, Wp = 3.2, 200
Mw = Wp * Lp / 2
F1 = Mw / Lp
F2 = Mw / 2.4
Q.append(sq(1, T,
    r'一塊長 3.2 m、重 200 N 的均勻木板平放在地上。一名工人在 B 端施加一個豎直向上的力 $F$，剛好把 B 端抬離地面，A 端仍留在地上，如圖所示。',
    r'A uniform plank 3.2 m long and of weight 200 N lies on the ground. A worker applies a vertical upward force $F$ at end B and just lifts B off the ground, while end A stays on the ground, as shown.',
    [P(2, 2, r'求木板的重量對 A 端的力矩。', r'Find the moment of the weight of the plank about end A.',
       r'力臂 $=1.6$ m (1M)；力矩 $=200\times1.6=%s$ N m (1A)' % sf(Mw, 3), r'Moment arm $=1.6$ m (1M); moment $=200\times1.6=%s$ N m (1A)' % sf(Mw, 3), '1M+1A'),
     P(2, 2, r'求 $F$。', r'Find $F$.',
       r'$F\times3.2=%s$ (1M)；$F=%s$ N (1A)' % (sf(Mw, 3), sf(F1, 3)), r'$F\times3.2=%s$ (1M); $F=%s$ N (1A)' % (sf(Mw, 3), sf(F1, 3)), '1M+1A'),
     P(2, 3, r'若工人改在離 A 端 2.4 m 處豎直向上施力，剛好把木板抬離地面（A 端仍在地上），所需的力是多少？解釋為何所需的力較大。', r'If instead the worker lifts vertically at 2.4 m from A, just raising the plank (with A still on the ground), what force is needed? Explain why the force is larger.',
       r'$F’=%s\div2.4=%s$ N (1A)；力臂較短，要產生相同的力矩須用較大的力 (1)' % (sf(Mw, 3), sf(F2, 3)),
       r'$F’=%s\div2.4=%s$ N (1A); the moment arm is shorter, so a larger force is needed to give the same moment (1)' % (sf(Mw, 3), sf(F2, 3)), '1A+1')],
    fig=PIC + ground(-0.6, 7.0, -0.07) + rod(0, 6.4, 0) + arr(6.4, 0.07, 0, 1.0, '$F$', 'above') +
        r'\draw[->,very thick] (3.2,1.0) -- (3.2,0.07); \node[above,inner sep=2pt] at (3.2,1.0) {200 N};' +
        r'\node[above,inner sep=3pt] at (0,0.07) {A}; \node[above left,inner sep=3pt] at (6.4,0.07) {B};' +
        dimh(0, 6.4, -0.75, '3.2 m') + END))

# Q4 易：兩盞枱燈
Q.append(sq(1, T,
    r'圖中所示為兩盞枱燈 X 和 Y。兩盞燈的高度、燈罩及燈柱都相同，底座的質量也相同，但 Y 的底座較闊。',
    r'The figure shows two desk lamps X and Y. They have the same height, lampshade and stem, and their bases have the same mass, but the base of Y is wider.',
    [P(2, 3, r'哪一盞燈較穩定？解釋你的答案。', r'Which lamp is more stable? Explain your answer.',
       r'Y (1)；Y 的底面較闊，要傾側較大的角度，重量的作用線才會移出底面 (1)',
       r'Y (1); its base is wider, so it must tilt through a larger angle before the line of action of its weight falls outside the base (1)', '1+1'),
     P(2, 3, r'把 Y 稍為推側後放手，它會回復直立。以力矩解釋。', r'Y is tilted slightly and released, and it returns upright. Explain in terms of moments.',
       r'Y 以底座的一邊為軸傾側，重量的作用線仍在該邊以內 (1)；重量對該邊產生的力矩方向與傾側方向相反，令燈轉回直立 (1)',
       r'Y tilts about one edge of its base, and the line of action of its weight still lies inside that edge (1); the moment of the weight about that edge is opposite to the tilt and turns the lamp back upright (1)', '1+1'),
     P(1, 2, r'在不改變底座闊度的情況下，建議另一個令 X 較穩定的方法。', r'Without changing the width of the base, suggest another way to make X more stable.',
       r'加重底座／令燈柱及燈罩輕一點，以降低重心 (1)', r'Make the base heavier, or the stem and shade lighter, to lower the centre of gravity (1)', '1')],
    **figs(lamps)))

# Q5 易：鉸鏈層板 + 豎直繩
Lr, Wr = 0.90, 24
Mw = Wr * Lr / 2
T0 = Mw / Lr
T1 = (Mw + 10 * 0.30) / Lr
Q.append(sq(1, T,
    r'一塊長 0.90 m、重 24 N 的均勻層板 OA 一端以鉸鏈連接牆上 O 點，A 端以一條豎直的繩吊着，層板保持水平，如圖所示。',
    r'A uniform shelf OA 0.90 m long and of weight 24 N is hinged to a wall at O, and end A is held by a vertical string so that the shelf is horizontal, as shown.',
    [P(2, 2, r'求層板的重量對 O 的力矩。', r'Find the moment of the weight of the shelf about O.',
       r'力臂 $=0.45$ m (1M)；力矩 $=24\times0.45=%s$ N m (1A)' % sf(Mw, 3), r'Moment arm $=0.45$ m (1M); moment $=24\times0.45=%s$ N m (1A)' % sf(Mw, 3), '1M+1A'),
     P(1, 2, r'求繩的張力 $T$。', r'Find the tension $T$ in the string.',
       r'$0.90T=%s$，$T=%s$ N (1A)' % (sf(Mw, 3), sf(T0, 2)), r'$0.90T=%s$, $T=%s$ N (1A)' % (sf(Mw, 3), sf(T0, 2)), '1A'),
     P(2, 3, r'把一本重 10 N 的書放在離 O 點 0.30 m 處。求新的張力。', r'A book of weight 10 N is placed 0.30 m from O. Find the new tension.',
       r'$0.90T’=%s+10\times0.30$ (1M)；$T’=%s$ N (1A)' % (sf(Mw, 3), sf(T1, 3)), r'$0.90T’=%s+10\times0.30$ (1M); $T’=%s$ N (1A)' % (sf(Mw, 3), sf(T1, 3)), '1M+1A')],
    fig=hingerod(0.90, 6.0, strings=[(0.90, '$T$')], loads=[(0.45, '24 N')], dims=[(0, 0.90, -1.6, '0.90 m')], Alab='A')))

# Q6 易：抬木頭兩端（數據表）
Ll, FP, FQ = 5.0, 420, 280
Wl = FP + FQ
dQ = FP * Ll / Wl
dP = Ll - dQ
Q.append(sq(1, T,
    r'一條長 5.0 m、重 700 N 的不均勻木頭平放在地上。一名學生分別量度把木頭每一端稍為抬離地面（另一端留在地上）所需的豎直向上的力，結果如下表。',
    r'A non-uniform log 5.0 m long and of weight 700 N lies on the ground. A student measures the vertical upward force needed to just lift each end off the ground (with the other end on the ground). The results are shown in the table.',
    [P(2, 2, r'木頭的重心較近 P 端還是 Q 端？解釋你的答案。', r'Is the centre of gravity of the log nearer end P or end Q? Explain your answer.',
       r'P 端 (1)；抬起 P 端所需的力較大，即重量對 Q 的力臂較大，重心離 Q 較遠 (1)',
       r'End P (1); lifting P needs the larger force, so the weight has a larger moment arm about Q, i.e. the centre of gravity is farther from Q (1)', '1+1'),
     P(2, 3, r'利用抬起 P 端的數據，求重心與 Q 端的距離。', r'Using the data for lifting end P, find the distance of the centre of gravity from end Q.',
       r'對 Q 取力矩：$420\times5.0=700\times d$ (1M)；$d=%s$ m (1A)' % sf(dQ, 2), r'Moments about Q: $420\times5.0=700\times d$ (1M); $d=%s$ m (1A)' % sf(dQ, 2), '1M+1A'),
     P(1, 2, r'利用抬起 Q 端的數據核對 (b) 的答案。', r'Use the data for lifting end Q to check the answer to (b).',
       r'$280\times5.0=700\times d’$，$d’=%s$ m 離 P，$%s+%s=5.0$ m，與 (b) 相符 (1)' % (sf(dP, 2), sf(dP, 2), sf(dQ, 2)),
       r'$280\times5.0=700\times d’$, $d’=%s$ m from P, and $%s+%s=5.0$ m, consistent with (b) (1)' % (sf(dP, 2), sf(dP, 2), sf(dQ, 2)), '1')],
    **figs(lambda L: table([(('被抬起的一端' if L == 'zh' else 'End lifted'), ['P', 'Q']), (('所需的力 / N' if L == 'zh' else 'Force needed / N'), ['420', '280'])], cw=1.6, hw=3.6))))

# Q7 中：兩個彈簧秤
Lr, S1, S2 = 1.5, 9.0, 6.0
Wr = S1 + S2
xg = Lr * S2 / Wr
S2n = (Wr * xg + 3.0 * Lr) / Lr
S1n = Wr + 3.0 - S2n
Q.append(sq(2, T,
    r'一條長 1.5 m 的不均勻桿 AB 以兩個豎直的彈簧秤分別吊在兩端，桿保持水平，如圖所示。A 端彈簧秤的讀數是 9.0 N，B 端的是 6.0 N。',
    r'A non-uniform rod AB 1.5 m long is held horizontal by two vertical spring balances attached at its ends, as shown. The balance at A reads 9.0 N and that at B reads 6.0 N.',
    [P(1, 1, r'桿的重量是多少？', r'What is the weight of the rod?', r'$9.0+6.0=%s$ N (1A)' % sf(Wr, 2), r'$9.0+6.0=%s$ N (1A)' % sf(Wr, 2), '1A'),
     P(2, 3, r'求桿的重心與 A 端的距離。', r'Find the distance of the centre of gravity from A.',
       r'對 A 取力矩：$6.0\times1.5=15x$ (1M)；$x=%s$ m (1A)' % sf(xg, 2), r'Moments about A: $6.0\times1.5=15x$ (1M); $x=%s$ m (1A)' % sf(xg, 2), '1M+1A'),
     P(3, 4, r'在 B 端再掛一個 3.0 N 的重物。預測兩個彈簧秤的新讀數。', r'A 3.0 N weight is now hung at end B. Predict the new readings of the two balances.',
       r'對 A 取力矩：$1.5S_B=15\times%s+3.0\times1.5$ (1M)；$S_B=%s$ N (1A)；$S_A=18-%s=%s$ N (1A)' % (sf(xg, 2), sf(S2n, 2), sf(S2n, 2), sf(S1n, 2)),
       r'Moments about A: $1.5S_B=15\times%s+3.0\times1.5$ (1M); $S_B=%s$ N (1A); $S_A=18-%s=%s$ N (1A)' % (sf(xg, 2), sf(S2n, 2), sf(S2n, 2), sf(S1n, 2)), '1M+1A+1A')],
    fig=beam('zh', 0, 6.0, None, forces=[(0, 'u', 1.0, '9.0 N'), (6.0, 'u', 1.0, '6.0 N')], dims=[(0, 6.0, '1.5 m', -0.6)])
    .replace(END, r'\node[left,inner sep=3pt] at (0,0) {A}; \node[right,inner sep=3pt] at (6.0,0) {B};' + END)))
assert sf(S2n, 2) == '9.0' and sf(S1n, 2) == '9.0'

# Q8 中：木板伸出桌邊，貓行出去
Lp, Wp, ov, Wc = 2.4, 150, 0.90, 80
inside = Lp / 2 - ov
Mp = Wp * inside
xc = Mp / Wc
Q.append(sq(2, T,
    r'一塊長 2.4 m、重 150 N 的均勻木板平放在桌面上，有 0.90 m 伸出桌邊 E，如圖所示。一隻重 80 N 的狗由 E 沿木板向外慢慢行。',
    r'A uniform plank 2.4 m long and of weight 150 N lies flat on a table with 0.90 m projecting beyond the edge E, as shown. A dog of weight 80 N walks slowly outwards along the plank from E.',
    [P(2, 2, r'求木板的重量對 E 的力矩。', r'Find the moment of the weight of the plank about E.',
       r'重心在 E 內側 $1.2-0.90=0.30$ m (1M)；力矩 $=150\times0.30=%s$ N m (1A)' % sf(Mp, 2),
       r'The centre of gravity is $1.2-0.90=0.30$ m inside E (1M); moment $=150\times0.30=%s$ N m (1A)' % sf(Mp, 2), '1M+1A'),
     P(2, 2, r'狗最多可行到 E 以外多遠，木板仍不會翻側？', r'How far beyond E can the dog walk before the plank tips?',
       r'$80x=%s$ (1M)；$x=%s$ m (1A)' % (sf(Mp, 2), sf(xc, 3)), r'$80x=%s$ (1M); $x=%s$ m (1A)' % (sf(Mp, 2), sf(xc, 3)), '1M+1A'),
     P(2, 3, r'解釋為何狗行過這位置後木板會翻側。', r'Explain why the plank tips if the dog goes beyond this position.',
       r'木板快要翻側時以 E 為支點，桌面對木板的支持力集中在 E (1)；狗的重量對 E 的順時針力矩大於木板重量的逆時針力矩，合力矩令木板繞 E 轉動 (1)',
       r'On the point of tipping the plank turns about E and the table’s reaction acts at E (1); the moment of the dog’s weight about E then exceeds the opposite moment of the plank’s weight, so the net moment turns the plank about E (1)', '1+1')],
    **figs(ledge, Lp, ov, 2.2, dims=[(0, ov, '0.90 m', -0.55), (ov - Lp, ov, '2.4 m', 0.6)], what='table')))
assert sf(xc, 3) == '0.563'

# Q9 中：傾側木塊（圖）
w, h, th = 0.40, 1.0, 15
xg9 = -w / 2 * cosd(th) + h / 2 * sind(th)
xg9b = -w / 2 * cosd(th) + 1.0 * sind(th)
assert xg9 < 0 and xg9b > 0
Q.append(sq(2, T,
    r'一塊闊 0.40 m、高 1.0 m 的均勻長方體木塊以右下邊 P 為軸傾側 15$^\circ$，G 是木塊的重心，如圖所示。',
    r'A uniform rectangular block 0.40 m wide and 1.0 m high is tilted through 15$^\circ$ about its lower right edge P. G is the centre of gravity of the block, as shown.',
    [P(1, 2, r'在圖中畫出木塊重量的作用線。這條線在 P 的左方還是右方？', r'Draw the line of action of the weight of the block on the figure. Is this line to the left or right of P?',
       r'由 G 畫豎直向下的線，在 P 的左方 (1)', r'A vertical line downwards through G, to the left of P (1)', '1'),
     P(2, 3, r'放手後，木塊會回復直立還是翻倒？以力矩解釋。', r'When released, will the block fall back upright or topple? Explain in terms of moments.',
       r'回復直立 (1)；重量的作用線在 P 的左方，重量對 P 產生逆時針力矩，令木塊轉回 (1)',
       r'It falls back upright (1); the line of action of the weight is to the left of P, so the weight has an anticlockwise moment about P which turns the block back (1)', '1+1'),
     P(2, 3, r'另一塊底面相同但高 2.0 m 的均勻木塊同樣傾側 15$^\circ$。預測放手後的結果並解釋。', r'Another uniform block with the same base but 2.0 m high is also tilted through 15$^\circ$. Predict what happens when it is released and explain.',
       r'翻倒 (1)；重心較高，傾側相同角度時重心的豎直線移到 P 的右方，重量產生順時針力矩 (1)',
       r'It topples (1); its centre of gravity is higher, so at the same tilt the vertical line through G falls to the right of P and the weight gives a clockwise moment (1)', '1+1')],
    fig=PIC + ground(-2.0, 1.4, 0) + tblock(w, h, th, 3.2, alab='15$^\\circ$', wlab='0.40 m', hlab='1.0 m') + END))

# Q10 中：錘子的重心
lh, wh, wd = 0.30, 2.0, 6.0
xg10 = (wh * lh / 2 + wd * lh) / (wh + wd)
Mnet = wd * (lh - 0.20) - wh * (0.20 - lh / 2)
Q.append(sq(2, T,
    r'一個錘子由一條長 0.30 m、重 2.0 N 的均勻木手柄及一個重 6.0 N 的錘頭組成。錘頭的重心可視為在手柄的末端 B，手柄的另一端是 A。',
    r'A hammer consists of a uniform wooden handle 0.30 m long and of weight 2.0 N, and a head of weight 6.0 N. The centre of gravity of the head may be taken to be at end B of the handle; the other end of the handle is A.',
    [P(2, 3, r'求錘子的重心與 A 的距離。', r'Find the distance of the centre of gravity of the hammer from A.',
       r'$8.0x=2.0\times0.15+6.0\times0.30$ (1M)；$x=%s$ m (1A)' % sf(xg10, 3), r'$8.0x=2.0\times0.15+6.0\times0.30$ (1M); $x=%s$ m (1A)' % sf(xg10, 3), '1M+1A'),
     P(2, 3, r'把錘子水平放在一隻手指上，手指離 A 0.20 m。求錘子所受對手指的合力矩，並說明錘子會向哪一邊傾。', r'The hammer is placed horizontally on a finger 0.20 m from A. Find the net moment about the finger and state which way the hammer tips.',
       r'錘頭：$6.0\times0.10=0.60$ N m；手柄：$2.0\times0.05=0.10$ N m，方向相反 (1M)；合力矩 $=%s$ N m，錘頭一邊向下傾 (1A)' % sf(Mnet, 2),
       r'Head: $6.0\times0.10=0.60$ N m; handle: $2.0\times0.05=0.10$ N m in the opposite sense (1M); net moment $=%s$ N m, the head end tips down (1A)' % sf(Mnet, 2), '1M+1A'),
     P(2, 3, r'錘子可以錘頭着地直立，或以手柄末端 A 着地直立。哪一種較穩定？解釋你的答案。', r'The hammer can stand upright on its head or on end A of the handle. Which is more stable? Explain.',
       r'錘頭着地較穩定 (1)；重心離錘頭較近，錘頭着地時重心較低（而錘頭的底面也較闊），傾側較大角度才會翻倒 (1)',
       r'Standing on the head (1); the centre of gravity is near the head, so it is lower in this position (and the head gives a wider base), so a larger tilt is needed to topple it (1)', '1+1')],
    **figs(lambda L: (PIC + r'\filldraw[fill=gray!8,draw=black,thick] (0,-0.1) rectangle (4.5,0.1);' +
                      r'\filldraw[fill=gray!55,draw=black,thick] (4.3,-0.55) rectangle (4.9,0.55);' +
                      r'\node[left,inner sep=3pt] at (0,0) {A}; \fill (4.5,0) circle (1.6pt); \node[above left,inner sep=2pt] at (4.3,0.1) {B};' +
                      r'\node[above,inner sep=3pt] at (2.25,0.1) {%s 2.0 N};' % W[L]['handle'] +
                      r'\node[right,inner sep=4pt] at (4.9,0) {%s 6.0 N};' % W[L]['head'] +
                      dimh(0, 4.5, -0.9, '0.30 m') + END))))
assert sf(xg10, 3) == '0.263'

# Q11 中：米尺平衡點數據表
Mrule = 120
rows = [(m, 50 * Mrule / (m + Mrule)) for m in (50, 100, 150)]
xs = [sf(x, 3) for m, x in rows]
assert xs == ['35.3', '27.3', '22.2']
Mcal = 100 * 27.3 / (50 - 27.3)
x200 = 50 * Mrule / (200 + Mrule)
Q.append(sq(2, T,
    r'一名學生把質量 $m$ 的砝碼放在一把均勻米尺的 0 cm 刻度處，然後移動刀口，找出米尺平衡時刀口所在的刻度 $x$。結果如下表。',
    r'A student places a mass $m$ at the 0 cm mark of a uniform metre rule and moves a knife-edge to find the mark $x$ at which the rule balances. The results are shown in the table.',
    [P(2, 3, r'利用 $m=100$ g 的數據，求米尺的質量。', r'Using the data for $m=100$ g, find the mass of the metre rule.',
       r'$100\times27.3=M\times(50-27.3)$ (1M)；$M=%s$ g (1A)' % sf(Mcal, 3), r'$100\times27.3=M\times(50-27.3)$ (1M); $M=%s$ g (1A)' % sf(Mcal, 3), '1M+1A'),
     P(2, 3, r'預測 $m=200$ g 時的平衡點 $x$。', r'Predict the balance point $x$ when $m=200$ g.',
       r'$200x=120(50-x)$ (1M)；$x=%s$ cm (1A)' % sf(x200, 3), r'$200x=120(50-x)$ (1M); $x=%s$ cm (1A)' % sf(x200, 3), '1M+1A'),
     P(1, 2, r'解釋為何 $m$ 增加時，平衡點移近 0 cm 刻度。', r'Explain why the balance point moves towards the 0 cm mark as $m$ increases.',
       r'$m$ 增加，要用較短的力臂才可與米尺重量的力矩平衡（米尺重量的力臂同時增加）(1)',
       r'A larger $m$ needs a shorter arm to balance the moment of the rule’s weight (whose arm increases at the same time) (1)', '1')],
    **figs(lambda L: table([('$m$ / g', ['50', '100', '150']), ('$x$ / cm', xs)], cw=1.4, hw=2.0))))

# Q12 中：鉸鏈桿 + 繩不在末端
Lr, Wr, ps, Fe = 2.0, 40, 1.5, 25
T12 = (Wr * Lr / 2 + Fe * Lr) / ps
H12 = Wr + Fe - T12
Q.append(sq(2, T,
    r'一條長 2.0 m、重 40 N 的均勻桿 OA 以鉸鏈連接牆上 O 點。一條豎直的繩繫在離 O 點 1.5 m 處，一個 25 N 的重物掛在 A 端，桿保持水平，如圖所示。',
    r'A uniform rod OA 2.0 m long and of weight 40 N is hinged to a wall at O. A vertical string is tied 1.5 m from O and a 25 N weight hangs at end A, keeping the rod horizontal, as shown.',
    [P(2, 3, r'求繩的張力 $T$。', r'Find the tension $T$ in the string.',
       r'對 O：$1.5T=40\times1.0+25\times2.0$ (1M)；$T=%s$ N (1A)' % sf(T12, 2), r'About O: $1.5T=40\times1.0+25\times2.0$ (1M); $T=%s$ N (1A)' % sf(T12, 2), '1M+1A'),
     P(2, 3, r'求鉸鏈對桿的作用力的大小及方向。', r'Find the magnitude and direction of the force of the hinge on the rod.',
       r'向上的力 = 向下的力：$T+H=65$ (1M)；$H=%s$ N，向上 (1A)' % sf(H12, 2), r'Upward forces = downward forces: $T+H=65$ (1M); $H=%s$ N upwards (1A)' % sf(H12, 2), '1M+1A'),
     P(1, 2, r'若把繩改繫在 A 端，張力會增加還是減少？解釋。', r'If the string is tied at end A instead, will the tension increase or decrease? Explain.',
       r'減少；張力的力臂增加，而重量的力矩不變 (1)', r'Decrease; the moment arm of the tension increases while the moments of the weights are unchanged (1)', '1')],
    fig=hingerod(2.0, 3.0, strings=[(1.5, '$T$')], loads=[(1.0, '40 N'), (2.0, '25 N')], dims=[(0, 1.5, -1.6, '1.5 m'), (0, 2.0, -2.2, '2.0 m')], Alab='A')))
assert sf(H12, 2) == '5.0'

# Q13 中：巴士傾側測試（圖）
wb, hb, thb, cgb = 2.5, 4.4, 28, 1.9
xb13 = -wb / 2 * cosd(thb) + cgb * sind(thb)
assert xb13 < 0
Q.append(sq(2, T,
    r'圖中所示為一輛雙層巴士在傾側測試中站在傾側台上，台面與水平成 28$^\circ$。G 是巴士（連上層的沙包）的重心，P 是外側車輪與台面接觸的位置。',
    r'The figure shows a double-decker bus standing on a tilting platform during a tilt test, with the platform at 28$^\circ$ to the horizontal. G is the centre of gravity of the bus (including sandbags on the upper deck), and P is where the outer wheels touch the platform.',
    [P(2, 3, r'解釋為何測試時要在上層放滿沙包。', r'Explain why the upper deck is loaded with sandbags during the test.',
       r'模擬上層載滿乘客的情況 (1)；這時重心最高，巴士最容易翻側，所以要在最差情況下測試 (1)',
       r'To simulate a full upper deck of passengers (1); the centre of gravity is then highest and the bus is most likely to overturn, so the test covers the worst case (1)', '1+1'),
     P(2, 3, r'利用圖解釋為何巴士在此角度不會翻側。', r'Using the figure, explain why the bus does not overturn at this angle.',
       r'通過 G 的豎直線仍落在 P 的內側（底面以內）(1)；重量對 P 產生令巴士回正的力矩 (1)',
       r'The vertical line through G still falls inside P (within the base) (1); the weight therefore gives a moment about P that tends to turn the bus back (1)', '1+1'),
     P(1, 2, r'寫出一個令巴士較穩定的設計。', r'State one design feature that makes a bus more stable.',
       r'把重的部件（引擎、油缸）裝在車底／加闊輪距 (1)', r'Mount heavy parts (engine, fuel tank) low / use a wider track (1)', '1')],
    **figs(lambda L: PIC + ground(-2.8, 1.2, 0) + r'\draw[dashed,gray] (0,0) -- (-2.6,0);' +
           tblock(wb, hb, thb, 0.62, cgh=cgb, alab='28$^\\circ$', inner=W[L]['bus']) +
           r'\draw[dashed] (%.3f,%.3f) -- (%.3f,0);' % (_rot(-wb / 2 * 0.62, cgb * 0.62, thb)[0], _rot(-wb / 2 * 0.62, cgb * 0.62, thb)[1], _rot(-wb / 2 * 0.62, cgb * 0.62, thb)[0]) + END)))

# Q14 中：均勻木板蹺蹺板，求木板質量
Lp, pv, mc_ = 3.0, 1.0, 20
armp = Lp / 2 - pv
Mp = mc_ * pv / armp
Q.append(sq(2, T,
    r'一塊長 3.0 m 的均勻木板以離左端 1.0 m 的支點承托。一名質量 20 kg 的小孩坐在木板左端時，木板剛好保持水平，如圖所示。（取 $g=9.81$ m s$^{-2}$）',
    r'A uniform plank 3.0 m long is supported on a pivot 1.0 m from its left end. When a child of mass 20 kg sits at the left end, the plank is just horizontal, as shown. (Take $g=9.81$ m s$^{-2}$)',
    [P(1, 2, r'木板的重量對支點的力臂是多少？', r'What is the moment arm of the weight of the plank about the pivot?',
       r'$1.5-1.0=0.50$ m (1A)', r'$1.5-1.0=0.50$ m (1A)', '1A'),
     P(2, 3, r'求木板的質量及重量。', r'Find the mass and weight of the plank.',
       r'$M\times0.50=20\times1.0$，$M=%s$ kg (1A)；重量 $=40\times9.81=%s$ N (1A)' % (sf(Mp, 2), sf(Mp * g, 3)),
       r'$M\times0.50=20\times1.0$, $M=%s$ kg (1A); weight $=40\times9.81=%s$ N (1A)' % (sf(Mp, 2), sf(Mp * g, 3)), '1A+1A'),
     P(2, 3, r'小孩其後向支點移近 0.30 m。木板會怎樣轉動？解釋。', r'The child then moves 0.30 m towards the pivot. How will the plank turn? Explain.',
       r'木板順時針轉動，右端向下 (1)；小孩的逆時針力矩減小，木板重量的順時針力矩較大 (1)',
       r'The plank turns clockwise, the right end goes down (1); the anticlockwise moment of the child decreases, so the clockwise moment of the plank’s weight is larger (1)', '1+1')],
    **figs(lambda L: beam(L, 0, 6.0, 2.0, forces=[(0, 'd', 0.9, '小孩' if L == 'zh' else 'child'), (3.0, 'd', 0.9, '$W$')], dims=[(0, 2.0, '1.0 m', -0.85), (0, 6.0, '3.0 m', -1.45)]))))

# Q15 中：吊臂車的支腳
Q.append(sq(2, T,
    r'一輛吊臂車在吊起重物前，會把車身兩旁的支腳向外伸出並壓在地面上。',
    r'Before lifting a load, a truck-mounted crane extends outriggers from both sides of its body and presses them onto the ground.',
    [P(2, 3, r'解釋伸出支腳如何令吊臂車較難翻側。', r'Explain how extending the outriggers makes the crane less likely to overturn.',
       r'支腳令底面變闊 (1)；重物把吊臂車拉側時，整體重量的作用線較難移出支腳之外，重量對外側支腳仍產生令車回正的力矩 (1)',
       r'The outriggers widen the base (1); when the load pulls the crane sideways, the line of action of the total weight is less likely to move outside the outriggers, so the weight still gives a restoring moment about the outer outrigger (1)', '1+1'),
     P(2, 3, r'解釋為何吊臂伸得愈長（把重物吊得愈遠），吊臂車愈容易翻側。', r'Explain why the further the boom extends (the farther the load is from the truck), the more likely the crane is to overturn.',
       r'重物對外側支腳的力臂增加，令車翻側的力矩增加 (1)；整體重心也移向外側，當它的作用線移出支腳之外便會翻側 (1)',
       r'The moment arm of the load about the outer outrigger increases, so its overturning moment increases (1); the overall centre of gravity also moves outwards, and the crane overturns once its line of action passes beyond the outriggers (1)', '1+1')]))

# Q16 中：鋸下一段疊在上面
Lr, Wr, cut = 1.00, 5.0, 0.25
wcut = Wr * cut / Lr
wrem = Wr - wcut
rem = Lr - cut
xg16 = (wrem * rem / 2 + wcut * (rem - cut / 2)) / Wr
Q.append(sq(2, T,
    r'一條長 1.00 m、重 5.0 N 的均勻木條，把左端 0.25 m 鋸下，然後把鋸下的一段平放並黏在餘下部分的上面，兩者的右端對齊，如圖所示。',
    r'A uniform wooden strip 1.00 m long and of weight 5.0 N has 0.25 m sawn off its left end. The piece cut off is then laid flat and glued on top of the remaining part with their right ends level, as shown.',
    [P(1, 2, r'求兩段木條的重量。', r'Find the weights of the two pieces.',
       r'鋸下的一段 %s N，餘下的一段 %s N (1A)' % (sf(wcut, 3), sf(wrem, 3)), r'Piece cut off %s N, remaining part %s N (1A)' % (sf(wcut, 3), sf(wrem, 3)), '1A'),
     P(2, 3, r'求組合木條的重心與左端 X 的距離。', r'Find the distance of the centre of gravity of the combined strip from its left end X.',
       r'$5.0x=%s\times0.375+%s\times0.625$ (1M)；$x=%s$ m (1A)' % (sf(wrem, 3), sf(wcut, 3), sf(xg16, 3)),
       r'$5.0x=%s\times0.375+%s\times0.625$ (1M); $x=%s$ m (1A)' % (sf(wrem, 3), sf(wcut, 3), sf(xg16, 3)), '1M+1A'),
     P(1, 2, r'解釋為何重心不在 0.75 m 長木條的中點。', r'Explain why the centre of gravity is not at the midpoint of the 0.75 m strip.',
       r'疊上的一段在中點的右方，令右邊較重，重心移向右 (1)', r'The added piece lies to the right of the midpoint, making the right side heavier, so the centre of gravity shifts right (1)', '1')],
    fig=PIC + rod(0, 6.0, 0, 0.2) + r'\filldraw[fill=gray!45,draw=black,thick] (4.0,0.1) rectangle (6.0,0.3);' +
        r'\node[left,inner sep=3pt] at (0,0) {X};' + dimh(0, 6.0, -0.5, '0.75 m') + dimh(4.0, 6.0, 0.7, '0.25 m', 'above') + END))
assert sf(xg16, 3) == '0.438'

# Q17 難：不均勻桿兩次平衡
x1, x2, F1, xF = 42, 54, 0.60, 95
Wr = F1 * (xF - x2) / (x2 - x1)
xn = Wr * x1 / (Wr + F1)
Q.append(sq(3, T,
    r'一條有 0 cm 至 100 cm 刻度的不均勻木桿單獨放在刀口上時，刀口在 42 cm 刻度處木桿剛好平衡。在 95 cm 刻度處掛上一個 0.60 N 的重物後，刀口要移到 54 cm 刻度處，木桿才再次平衡，如圖所示。',
    r'A non-uniform rod marked from 0 cm to 100 cm balances on its own on a knife-edge at the 42 cm mark. After a 0.60 N weight is hung at the 95 cm mark, the knife-edge must be moved to the 54 cm mark for the rod to balance again, as shown.',
    [P(1, 2, r'木桿的重心在哪裏？解釋。', r'Where is the centre of gravity of the rod? Explain.',
       r'42 cm 刻度處；單獨平衡時重量對刀口的力矩必須是零，重心在刀口正上方 (1)', r'At the 42 cm mark; balancing alone, the weight must have zero moment about the knife-edge, so G is directly above it (1)', '1'),
     P(2, 3, r'求木桿的重量。', r'Find the weight of the rod.',
       r'$W\times(54-42)=0.60\times(95-54)$ (1M)；$W=%s$ N (1A)' % sf(Wr, 3), r'$W\times(54-42)=0.60\times(95-54)$ (1M); $W=%s$ N (1A)' % sf(Wr, 3), '1M+1A'),
     P(3, 4, r'若把 0.60 N 的重物改掛在 0 cm 刻度處，預測刀口要放在哪個刻度，木桿才可平衡。', r'If the 0.60 N weight is hung at the 0 cm mark instead, predict the mark at which the knife-edge must be placed for balance.',
       r'設刻度 $x$：$0.60x=%s(42-x)$ (1M)；$%s x=%s$ (1M)；$x=%s$ cm (1A)' % (sf(Wr, 3), sf(Wr + F1, 3), sf(Wr * x1, 3), sf(xn, 3)),
       r'Let the mark be $x$: $0.60x=%s(42-x)$ (1M); $%s x=%s$ (1M); $x=%s$ cm (1A)' % (sf(Wr, 3), sf(Wr + F1, 3), sf(Wr * x1, 3), sf(xn, 3)), '1M+1M+1A')],
    fig=mrule(piv=54, loads=[(95, '0.60 N', 'left')], marks=[42, 54, 95], extra=r'\fill (3.36,0) circle (1.6pt);')))
assert sf(Wr, 3) == '2.05'

# Q18 難：木板伸出屋頂，加平衡重
Lp, Wp, ov, Ww = 4.5, 270, 1.5, 650
inside = Lp / 2 - ov
Mp = Wp * inside
Ci = Lp - ov
C = (Ww * ov - Mp) / Ci
Q.append(sq(3, T,
    r'一塊長 4.5 m、重 270 N 的均勻木板平放在屋頂上，有 1.5 m 伸出屋頂邊緣 E。一名重 650 N 的工人要行到木板的外端工作。為免木板翻側，須在木板的內端放一個重物 $C$，如圖所示。',
    r'A uniform plank 4.5 m long and of weight 270 N lies flat on a roof with 1.5 m projecting beyond the edge E. A worker of weight 650 N needs to work at the outer end. To stop the plank tipping, a weight $C$ is placed at the inner end, as shown.',
    [P(1, 2, r'求木板的重量對 E 的力矩。', r'Find the moment of the weight of the plank about E.',
       r'$270\times(2.25-1.5)=%s$ N m (1A)' % sf(Mp, 3), r'$270\times(2.25-1.5)=%s$ N m (1A)' % sf(Mp, 3), '1A'),
     P(3, 4, r'求 $C$ 的最小值。', r'Find the minimum value of $C$.',
       r'工人的力矩 $=650\times1.5=975$ N m (1M)；$3.0C+%s=975$ (1M)；$C=%s$ N (1A)' % (sf(Mp, 3), sf(C, 3)),
       r'Moment of worker $=650\times1.5=975$ N m (1M); $3.0C+%s=975$ (1M); $C=%s$ N (1A)' % (sf(Mp, 3), sf(C, 3)), '1M+1M+1A'),
     P(2, 3, r'解釋為何重物要放在木板的內端，而不是放在近 E 處。', r'Explain why the weight should be placed at the inner end rather than near E.',
       r'放在內端，重物對 E 的力臂最大 (1)；用較輕的重物便可產生足夠的力矩抵消工人的力矩 (1)',
       r'At the inner end the weight has the largest moment arm about E (1); so a lighter weight gives enough moment to balance that of the worker (1)', '1+1')],
    **figs(ledge, Lp, ov, 1.4, loads=[(ov - Lp + 0.02, '$C$'), (ov - 0.02, '650 N')], dims=[(0, ov, '1.5 m', -0.55), (ov - Lp, ov, '4.5 m', 1.6)], what='roof')))
assert sf(C, 3) == '258'

# Q19 難：L 形薄片
rects = [(0, 0, 6, 2), (4, 2, 6, 6)]
A_ = [(x2 - x1) * (y2 - y1) for x1, y1, x2, y2 in rects]
cx = sum(a * (r[0] + r[2]) / 2 for a, r in zip(A_, rects)) / sum(A_)
cy = sum(a * (r[1] + r[3]) / 2 for a, r in zip(A_, rects)) / sum(A_)
ang = math.degrees(math.atan2(cy, cx))
assert abs(cx - 3.8) < 1e-9 and abs(cy - 2.2) < 1e-9
Q.append(sq(3, T,
    r'一塊均勻的 L 形薄卡紙放在方格上，每格的邊長是 1 cm，O 是卡紙的一角，如圖所示。',
    r'A uniform L-shaped piece of thin card is drawn on a grid of 1 cm squares; O is one corner of the card, as shown.',
    [P(3, 4, r'求卡紙的重心 G 的坐標。', r'Find the coordinates of the centre of gravity G of the card.',
       r'分成 6 cm $\times$ 2 cm（面積 12，重心 (3, 1)）及 2 cm $\times$ 4 cm（面積 8，重心 (5, 4)）(1M)；$x=\dfrac{12\times3+8\times5}{20}=3.8$ cm (1A)；$y=\dfrac{12\times1+8\times4}{20}=2.2$ cm (1A)',
       r'Split into 6 cm $\times$ 2 cm (area 12, centre (3, 1)) and 2 cm $\times$ 4 cm (area 8, centre (5, 4)) (1M); $x=\dfrac{12\times3+8\times5}{20}=3.8$ cm (1A); $y=\dfrac{12\times1+8\times4}{20}=2.2$ cm (1A)', '1M+1A+1A'),
     P(2, 3, r'把卡紙在 O 點自由懸掛。靜止時，邊 OA（沿 $x$ 軸的底邊）與豎直方向成多少度？', r'The card is freely suspended at O. At rest, what angle does edge OA (the bottom edge along the $x$-axis) make with the vertical?',
       r'OG 是豎直的 (1M)；OG 與 OA 的夾角 $=\tan^{-1}\dfrac{2.2}{3.8}=%s^\circ$，所以 OA 與豎直成 $%s^\circ$ (1A)' % (sf(ang, 3), sf(ang, 3)),
       r'OG is vertical (1M); the angle between OG and OA $=\tan^{-1}\dfrac{2.2}{3.8}=%s^\circ$, so OA makes $%s^\circ$ with the vertical (1A)' % (sf(ang, 3), sf(ang, 3)), '1M+1A'),
     P(1, 2, r'解釋為何靜止時 OG 是豎直的。', r'Explain why OG is vertical at rest.',
       r'靜止時重量對 O 的力矩必須是零，重量的作用線通過 O，G 在 O 的正下方 (1)', r'At rest the weight must have zero moment about O, so its line of action passes through O and G is directly below O (1)', '1')],
    fig=lamina_end(lamina(rects, 7, 7), [(0, 0), (6, 0), (6, 6), (4, 6), (4, 2), (0, 2)], 7, 7)
        .replace(END, r'\node[above right,inner sep=1pt] at (3.0,0.0) {A};' + END)))
assert sf(ang, 3) == '30.1'

# Q20 難：木塊翻倒角度
w, h, hl = 0.30, 0.90, 0.30
a1 = math.degrees(math.atan((w / 2) / (h / 2)))
a2 = math.degrees(math.atan((w / 2) / hl))
Q.append(sq(3, T,
    r'一塊闊 0.30 m、高 0.90 m 的均勻長方體木塊豎立在粗糙的地面上。把木塊以右下邊 P 為軸慢慢傾側，如圖所示。',
    r'A uniform rectangular block 0.30 m wide and 0.90 m high stands on rough ground. It is tilted slowly about its lower right edge P, as shown.',
    [P(2, 3, r'求木塊傾側多少度時剛好開始翻倒。', r'Find the angle of tilt at which the block just begins to topple.',
       r'翻倒時 G 剛好在 P 的正上方，$\tan\theta=\dfrac{0.15}{0.45}$ (1M)；$\theta=%s^\circ$ (1A)' % sf(a1, 3),
       r'It topples when G is directly above P, $\tan\theta=\dfrac{0.15}{0.45}$ (1M); $\theta=%s^\circ$ (1A)' % sf(a1, 3), '1M+1A'),
     P(2, 3, r'在木塊底部嵌入一塊鋼板後，重心降至離地 0.30 m（仍在木塊的中線上）。求新的翻倒角度。', r'A steel plate is fixed in the bottom of the block, lowering the centre of gravity to 0.30 m above the ground (still on the centre line). Find the new toppling angle.',
       r'$\tan\theta’=\dfrac{0.15}{0.30}$ (1M)；$\theta’=%s^\circ$ (1A)' % sf(a2, 3), r'$\tan\theta’=\dfrac{0.15}{0.30}$ (1M); $\theta’=%s^\circ$ (1A)' % sf(a2, 3), '1M+1A'),
     P(2, 3, r'一名學生說：「加鋼板令木塊變重，所以較難翻倒。」評論這說法。', r'A student says, ‘The steel plate makes the block heavier, so it is harder to topple.’ Comment on this statement.',
       r'不正確／不完整 (1)；翻倒角度只取決於重心高度和底面闊度，與重量無關；木塊較難翻倒是因為重心降低了 (1)',
       r'Incorrect / incomplete (1); the toppling angle depends only on the height of G and the width of the base, not on the weight; the block is harder to topple because G is lower (1)', '1+1')],
    fig=PIC + ground(-1.6, 1.0, 0) + tblock(w, h, 12, 3.4, alab='$\\theta$') + END))
assert sf(a1, 3) == '18.4' and sf(a2, 3) == '26.6'

# =====================================================================
# SQ：力矩原理（principle）10 題
# =====================================================================
T = 'principle'

# R1 易：蹺蹺板
Wa, da, Wb = 320, 1.5, 400
Ma = Wa * da
db = Ma / Wb
db2 = Wa * (da - 0.5) / Wb
Q.append(sq(1, T,
    r'一塊輕蹺蹺板在中點以支點承托。重 320 N 的小孩 A 坐在支點左方 1.5 m 處，重 400 N 的小孩 B 坐在支點右方，蹺蹺板保持水平，如圖所示。',
    r'A light seesaw is pivoted at its midpoint. Child A of weight 320 N sits 1.5 m to the left of the pivot and child B of weight 400 N sits to the right, and the seesaw is horizontal, as shown.',
    [P(2, 2, r'求 A 的重量對支點的力矩，並註明方向。', r'Find the moment of A’s weight about the pivot, stating its sense.',
       r'$320\times1.5=%s$ N m (1M)，逆時針 (1A)' % sf(Ma, 3), r'$320\times1.5=%s$ N m (1M), anticlockwise (1A)' % sf(Ma, 3), '1M+1A'),
     P(2, 2, r'求 B 與支點的距離 $d$。', r'Find the distance $d$ of B from the pivot.',
       r'$400d=%s$ (1M)；$d=%s$ m (1A)' % (sf(Ma, 3), sf(db, 2)), r'$400d=%s$ (1M); $d=%s$ m (1A)' % (sf(Ma, 3), sf(db, 2)), '1M+1A'),
     P(2, 3, r'A 向支點移近 0.5 m。B 應坐在離支點多遠處，蹺蹺板才可再次平衡？', r'A moves 0.5 m towards the pivot. How far from the pivot should B sit for the seesaw to balance again?',
       r'$400d’=320\times1.0$ (1M)；$d’=%s$ m (1A)' % sf(db2, 2), r'$400d’=320\times1.0$ (1M); $d’=%s$ m (1A)' % sf(db2, 2), '1M+1A')],
    fig=beam('zh', 0, 8.0, 4.0, forces=[(1.0, 'd', 0.9, 'A 320 N'), (4.0 + db * 2.0, 'd', 0.9, 'B 400 N')], dims=[(1.0, 4.0, '1.5 m', -0.85), (4.0, 4.0 + db * 2.0, '$d$', -0.85)])))

# R2 易：驗證力矩原理實驗（數據表）
data = [(2.0, 30, 3.0, 20), (1.5, 40, 2.5, 24), (3.5, 20, 2.0, 35)]
for a_, b_, c_, d_ in data:
    assert abs(a_ * b_ - c_ * d_) < 1e-9
Q.append(sq(1, T,
    r'一名學生把一把均勻米尺放在 50 cm 刻度處的刀口上，在刀口兩邊掛上不同的重物，調校位置至米尺保持水平。$F_1$、$d_1$ 是刀口左方的重物及其與刀口的距離，$F_2$、$d_2$ 是右方的。結果如下表。',
    r'A student places a uniform metre rule on a knife-edge at the 50 cm mark, hangs different weights on the two sides and adjusts their positions until the rule is horizontal. $F_1$ and $d_1$ are the weight on the left and its distance from the knife-edge; $F_2$ and $d_2$ are those on the right. The results are shown in the table.',
    [P(1, 2, r'為何刀口要放在米尺的 50 cm 刻度處？', r'Why is the knife-edge placed at the 50 cm mark of the rule?',
       r'米尺的重量作用於刀口，對刀口沒有力矩，不用考慮米尺的重量 (1)', r'The weight of the rule then acts at the knife-edge and has no moment about it, so it need not be considered (1)', '1'),
     P(2, 3, r'計算每次實驗的 $F_1d_1$ 及 $F_2d_2$。', r'Calculate $F_1d_1$ and $F_2d_2$ for each trial.',
       r'60 N cm 及 60 N cm；60 N cm 及 60 N cm (1)；70 N cm 及 70 N cm (1)', r'60 N cm and 60 N cm; 60 N cm and 60 N cm (1); 70 N cm and 70 N cm (1)', '1+1'),
     P(1, 2, r'從結果可得出甚麼結論？', r'What conclusion can be drawn from the results?',
       r'米尺平衡時，順時針力矩等於逆時針力矩（力矩原理）(1)', r'When the rule balances, the clockwise moment equals the anticlockwise moment (principle of moments) (1)', '1')],
    **figs(lambda L: table([('$F_1$ / N', ['2.0', '1.5', '3.5']), ('$d_1$ / cm', ['30', '40', '20']),
                            ('$F_2$ / N', ['3.0', '2.5', '2.0']), ('$d_2$ / cm', ['20', '24', '35'])], cw=1.3, hw=2.0))))

# R3 易：羊角錘拔釘
Fh, dh, dn = 80, 0.30, 0.050
Fn = Fh * dh / dn
Q.append(sq(1, T,
    r'一名工人用羊角錘拔釘。錘子以錘頭與木板接觸的一點 P 為支點；釘子在離 P 0.050 m 處，手在離 P 0.30 m 處施加 80 N 的力。圖中為簡化的示意圖，假設各力都垂直於錘柄。',
    r'A worker uses a claw hammer to pull out a nail. The hammer turns about point P where its head touches the board; the nail is 0.050 m from P and the hand applies a force of 80 N at 0.30 m from P. The figure is a simplified diagram; assume all forces are perpendicular to the handle.',
    [P(2, 3, r'求錘子作用於釘子的力。', r'Find the force exerted by the hammer on the nail.',
       r'$F\times0.050=80\times0.30$ (1M)；$F=%s$ N (1A)' % sf(Fn, 3), r'$F\times0.050=80\times0.30$ (1M); $F=%s$ N (1A)' % sf(Fn, 3), '1M+1A'),
     P(2, 3, r'解釋為何用較長錘柄的羊角錘拔同一口釘較省力。', r'Explain why a claw hammer with a longer handle makes it easier to pull out the same nail.',
       r'手的力臂增加 (1)；產生相同力矩所需的力較小 (1)', r'The moment arm of the hand’s force increases (1); a smaller force gives the same moment (1)', '1+1')],
    fig=beam('zh', -1.0, 6.0, 0, forces=[(-1.0, 'd', 0.9, '$F$'), (6.0, 'd', 0.9, '80 N')], dims=[(0, 6.0, '0.30 m', -0.85)], Olab='P').replace(END, dimh(-1.0, 0, -1.25, '') + r'\node[left,inner sep=3pt] at (-1.0,-1.25) {0.050 m};' + END)))

# R4 中：前臂模型（圖）
dm, dw, db, Ww, Wb = 3.5, 14, 32, 18, 50
Fm = (Ww * dw + Wb * db) / dm
Q.append(sq(2, T,
    r'圖中所示為一名學生手持一個 50 N 的啞鈴、前臂保持水平的簡化模型。前臂可繞肘部轉動，重 18 N，重心離肘部 14 cm；啞鈴離肘部 32 cm；二頭肌在離肘部 3.5 cm 處豎直向上拉前臂。',
    r'The figure shows a simplified model of a student holding a 50 N dumbbell with the forearm horizontal. The forearm can turn about the elbow; it weighs 18 N with its centre of gravity 14 cm from the elbow; the dumbbell is 32 cm from the elbow; the biceps pulls the forearm vertically upwards at 3.5 cm from the elbow.',
    [P(3, 4, r'求二頭肌的拉力 $F$。', r'Find the pull $F$ of the biceps.',
       r'順時針力矩 $=18\times14+50\times32=1852$ N cm (1M)；$3.5F=1852$ (1M)；$F=%s$ N (1A)' % sf(Fm, 3),
       r'Clockwise moment $=18\times14+50\times32=1852$ N cm (1M); $3.5F=1852$ (1M); $F=%s$ N (1A)' % sf(Fm, 3), '1M+1M+1A'),
     P(2, 3, r'解釋為何二頭肌的拉力比啞鈴的重量大很多。', r'Explain why the pull of the biceps is much larger than the weight of the dumbbell.',
       r'二頭肌的力臂（3.5 cm）比啞鈴的力臂（32 cm）短得多 (1)；要產生相同的力矩，拉力須大很多 (1)',
       r'The moment arm of the biceps (3.5 cm) is much shorter than that of the dumbbell (32 cm) (1); so a much larger pull is needed to give the same moment (1)', '1+1'),
     P(1, 2, r'若啞鈴移近肘部，$F$ 會怎樣改變？', r'How would $F$ change if the dumbbell were moved nearer the elbow?',
       r'$F$ 減小 (1)', r'$F$ decreases (1)', '1')],
    **figs(lambda L: forearm(L, dm, dw, db, 0.2, '$F$', '18 N', '50 N', '3.5 cm', '14 cm', '32 cm'))))

# R5 中：手推車（兩個重量）
Wbw, dbw, Wld, dld, dH = 150, 0.50, 600, 0.35, 1.4
F5 = (Wbw * dbw + Wld * dld) / dH
F5b = (Wbw * dbw + Wld * 0.70) / dH
Q.append(sq(2, T,
    r'一架獨輪手推車本身重 150 N，重心離車輪軸 0.50 m（水平距離）。車內載有 600 N 的磚頭，磚頭的重心離車輪軸 0.35 m。手柄離車輪軸 1.4 m。工人在手柄豎直向上施力 $F$，使手推車的腳剛好離地，如圖所示。',
    r'A wheelbarrow weighs 150 N with its centre of gravity 0.50 m (horizontally) from the wheel axle. It carries 600 N of bricks whose centre of gravity is 0.35 m from the axle. The handles are 1.4 m from the axle. A worker applies a vertical upward force $F$ at the handles so that the legs just leave the ground, as shown.',
    [P(3, 4, r'求 $F$。', r'Find $F$.',
       r'對車輪軸：$1.4F=150\times0.50+600\times0.35$ (1M+1M)；$F=%s$ N (1A)' % sf(F5, 3),
       r'About the axle: $1.4F=150\times0.50+600\times0.35$ (1M+1M); $F=%s$ N (1A)' % sf(F5, 3), '1M+1M+1A'),
     P(2, 3, r'若磚頭堆向手柄一邊，令其重心離車輪軸 0.70 m，求新的 $F$。', r'If the bricks are piled towards the handles so that their centre of gravity is 0.70 m from the axle, find the new $F$.',
       r'$1.4F’=75+600\times0.70$ (1M)；$F’=%s$ N (1A)' % sf(F5b, 3), r'$1.4F’=75+600\times0.70$ (1M); $F’=%s$ N (1A)' % sf(F5b, 3), '1M+1A'),
     P(1, 2, r'根據以上結果，給工人一個建議。', r'Based on the results, give the worker one piece of advice.',
       r'把重物放近車輪，可用較小的力抬起手推車 (1)', r'Load the heavy bricks near the wheel so that a smaller force is needed (1)', '1')],
    **figs(lambda L: barrow(L, 0.35, 1.4, 4.0, '600 N', '$F$', '0.35 m', '1.4 m'))))
assert sf(F5, 3) == '204' and sf(F5b, 3) == '354'

# R6 中：兩層吊飾（圖）
def mob2(L):
    s = PIC + ceil(1.6, 3.0, 2.6) + r'\draw[thick] (2.3,2.6) -- (2.3,1.5);'
    s += rod(0.0, 4.5, 1.5, 0.08) + r'\node[below left,inner sep=2pt] at (2.3,1.46) {X};'
    s += hang(0.0, 1.46, '1.2 N', 0.5, 'left') + r'\draw (4.5,1.46) -- (4.5,0.6);'
    s += rod(3.3, 6.3, 0.6, 0.08) + r'\node[above left,inner sep=2pt] at (4.5,0.64) {Y};'
    s += hang(3.3, 0.56, '$P$', 0.5, 'left') + hang(6.3, 0.56, '0.40 N', 0.5)
    s += r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (0,2.0) -- (2.3,2.0) node[midway,above,inner sep=1pt] {0.15 m};'
    s += r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (2.3,2.0) -- (4.5,2.0) node[midway,above,inner sep=1pt] {$d$};'
    s += dimh(3.3, 4.5, -0.75, '0.12 m') + dimh(4.5, 6.3, -0.75, '0.18 m')
    return s + END


Pm = 0.40 * 0.18 / 0.12
dX = 1.2 * 0.15 / (Pm + 0.40)
Q.append(sq(2, T,
    r'圖中所示的吊飾由兩枝輕桿組成。下桿以繩在 Y 點吊着，兩端分別掛着重 $P$ 的物體（Y 左方 0.12 m）及 0.40 N 的物體（Y 右方 0.18 m）。上桿以繩在 X 點吊起，左端（X 左方 0.15 m）掛着一個 1.2 N 的物體，右端（X 右方 $d$）吊着下桿。兩枝桿都保持水平。',
    r'The hanging decoration shown consists of two light rods. The lower rod is hung at Y, carrying an object of weight $P$ (0.12 m to the left of Y) and a 0.40 N object (0.18 m to the right of Y). The upper rod is hung at X; its left end (0.15 m to the left of X) carries a 1.2 N object and its right end (a distance $d$ to the right of X) supports the lower rod. Both rods are horizontal.',
    [P(2, 3, r'求 $P$。', r'Find $P$.',
       r'對 Y：$0.12P=0.40\times0.18$ (1M)；$P=%s$ N (1A)' % sf(Pm, 2), r'About Y: $0.12P=0.40\times0.18$ (1M); $P=%s$ N (1A)' % sf(Pm, 2), '1M+1A'),
     P(1, 2, r'上桿右端的繩的張力是多少？', r'What is the tension in the string at the right end of the upper rod?',
       r'$%s+0.40=%s$ N (1A)' % (sf(Pm, 2), sf(Pm + 0.40, 2)), r'$%s+0.40=%s$ N (1A)' % (sf(Pm, 2), sf(Pm + 0.40, 2)), '1A'),
     P(2, 3, r'求 $d$。', r'Find $d$.',
       r'對 X：$%s d=1.2\times0.15$ (1M)；$d=%s$ m (1A)' % (sf(Pm + 0.40, 2), sf(dX, 3)), r'About X: $%s d=1.2\times0.15$ (1M); $d=%s$ m (1A)' % (sf(Pm + 0.40, 2), sf(dX, 3)), '1M+1A')],
    **figs(mob2)))
assert sf(Pm, 2) == '0.60' and sf(dX, 3) == '0.180'

# R7 中：塔式起重機的活動平衡重
Wc, Ld, dL = 20e3, 6.0e3, 15
dc = Ld * dL / Wc
Lmax = Wc * 6.0 / dL
Q.append(sq(2, T,
    r'一部塔式起重機的水平吊臂以塔頂 P 點承托，吊臂的重量可忽略。一個 20 kN 的平衡重可在 P 點左方的路軌上移動，最遠可移到離 P 點 6.0 m 處。貨物吊在 P 點右方 15 m 處。',
    r'The horizontal jib of a tower crane is supported at the top of the tower P; the weight of the jib may be neglected. A 20 kN counterweight can move along a track to the left of P, up to 6.0 m from P. The load hangs 15 m to the right of P.',
    [P(2, 3, r'吊起 6.0 kN 的貨物時，平衡重應放在離 P 點多遠處，吊臂才平衡？', r'When a 6.0 kN load is lifted, how far from P should the counterweight be for the jib to balance?',
       r'$20d=6.0\times15$ (1M)；$d=%s$ m (1A)' % sf(dc, 2), r'$20d=6.0\times15$ (1M); $d=%s$ m (1A)' % sf(dc, 2), '1M+1A'),
     P(2, 3, r'在 15 m 處最重可吊起多重的貨物而吊臂仍可平衡？', r'What is the heaviest load that can be lifted at 15 m with the jib still balanced?',
       r'$15W=20\times6.0$ (1M)；$W=%s$ kN (1A)' % sf(Lmax / 1e3, 2), r'$15W=20\times6.0$ (1M); $W=%s$ kN (1A)' % sf(Lmax / 1e3, 2), '1M+1A'),
     P(2, 3, r'解釋為何平衡重要設計成可以移動。', r'Explain why the counterweight is designed to be movable.',
       r'貨物的重量及位置會改變，所產生的力矩也不同 (1)；移動平衡重可改變其力臂，令兩邊的力矩保持相等，起重機不會傾側 (1)',
       r'The weight and position of the load change, so its moment changes (1); moving the counterweight changes its moment arm so that the two moments stay equal and the crane does not tip (1)', '1+1')]))
assert sf(dc, 2) == '4.5' and sf(Lmax / 1e3, 2) == '8.0'

# R8 中：螺絲批撬油漆罐蓋
Ll, dp, Fl = 20, 1.0, 150
Fh = Fl * dp / (Ll - dp)
Q.append(sq(2, T,
    r'一名學生用一枝長 20 cm 的螺絲批撬開油漆罐的蓋。螺絲批的尖端插在蓋邊之下，以罐口邊緣為支點，支點離尖端 1.0 cm；手在螺絲批的另一端施力。要撬起罐蓋，尖端須對罐蓋施加 150 N 的力。假設各力都垂直於螺絲批。',
    r'A student uses a screwdriver 20 cm long to prise open the lid of a paint tin. The tip is placed under the edge of the lid and the screwdriver turns about the rim of the tin, which is 1.0 cm from the tip; the hand pushes at the other end. To lift the lid, the tip must exert a force of 150 N on it. Assume all forces are perpendicular to the screwdriver.',
    [P(2, 3, r'求手須施加的最小的力。', r'Find the minimum force the hand must apply.',
       r'手的力臂 $=20-1.0=19$ cm (1M)；$19F=150\times1.0$，$F=%s$ N (1A)' % sf(Fh, 3),
       r'Arm of the hand $=20-1.0=19$ cm (1M); $19F=150\times1.0$, $F=%s$ N (1A)' % sf(Fh, 3), '1M+1A'),
     P(2, 3, r'另一名學生握着螺絲批的中間施力。解釋為何他須用較大的力。', r'Another student pushes at the middle of the screwdriver. Explain why he needs a larger force.',
       r'手的力臂減少（約 9 cm）(1)；罐蓋所需的力矩不變，所以手的力要增加 (1)', r'The moment arm of the hand decreases (to about 9 cm) (1); the moment needed on the lid is the same, so the force must increase (1)', '1+1')]))

# R9 難：複合槓桿（圖）
F0, d0, d1, d2, d3 = 20, 30, 6, 25, 5
Fmid = F0 * d0 / d1
Fout = Fmid * d2 / d3


def cmpd(L):
    s_ = 0.2
    s = PIC
    # 下桿：Q 在 x=0
    s += r'\filldraw[fill=gray!15,draw=black,thick] (0,-0.06) rectangle (%.2f,0.06);' % (27 * s_)
    s += r'\draw[thick] (0,-0.06) -- (0,-0.8);' + ground(-0.5, 0.5, -0.8)
    s += r'\draw[thick,fill=white] (0,0) circle (0.08); \node[above left,inner sep=3pt] at (0,0.05) {Q};'
    s += r'\filldraw[fill=gray!40,draw=black] (%.2f,-0.06) rectangle (%.2f,-0.8);' % (d3 * s_ - 0.3, d3 * s_ + 0.3)
    s += ground(d3 * s_ - 0.6, d3 * s_ + 0.6, -0.8)
    # 上桿：P 在 x=19 cm
    xp = (d2 - d1) * s_
    yu = 0.9
    s += r'\filldraw[fill=gray!15,draw=black,thick] (%.2f,%.2f) rectangle (%.2f,%.2f);' % (xp, yu - 0.06, xp + 32 * s_, yu + 0.06)
    s += r'\draw[thick] (%.2f,%.2f) -- (%.2f,%.2f);' % (xp, yu + 0.06, xp, yu + 0.8) + ceil(xp - 0.5, xp + 0.5, yu + 0.8)
    s += r'\draw[thick,fill=white] (%.2f,%.2f) circle (0.08); \node[left,inner sep=4pt] at (%.2f,%.2f) {P};' % (xp, yu, xp, yu)
    s += r'\draw[line width=1.6pt] (%.2f,0.06) -- (%.2f,%.2f);' % (d2 * s_, d2 * s_, yu - 0.06)
    xe = xp + d0 * s_
    s += r'\draw[->,very thick] (%.2f,%.2f) -- (%.2f,%.2f); \node[above,inner sep=2pt] at (%.2f,%.2f) {20 N};' % (xe, yu + 1.0, xe, yu + 0.06, xe, yu + 1.0)
    s += r'\draw[dashed,gray] (%.2f,%.2f) -- (%.2f,%.2f);' % (xp, yu + 0.06, xp, yu + 0.0)
    s += dimh(0, d3 * s_, -1.25, '5 cm') + dimh(0, d2 * s_, -1.8, '25 cm')
    s += r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (%.2f,%.2f) -- (%.2f,%.2f) node[midway,above,inner sep=1pt] {6 cm};' % (xp, yu + 0.35, d2 * s_, yu + 0.35)
    s += r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (%.2f,%.2f) -- (%.2f,%.2f) node[midway,above,inner sep=1pt] {30 cm};' % (xp, yu + 0.75, xe, yu + 0.75)
    s += r'\node[right,inner sep=3pt] at (%.2f,-0.45) {%s};' % (d3 * s_ + 0.3, '物件' if L == 'zh' else 'object')
    return s + END


Q.append(sq(3, T,
    r'圖中所示為一個由兩枝輕桿組成的壓碎器。上桿可繞 P 轉動，手在離 P 30 cm 處施加 20 N 的豎直向下的力；上桿在離 P 6 cm 處透過一枝短豎桿向下壓下桿。下桿可繞 Q 轉動，短豎桿在離 Q 25 cm 處；物件在離 Q 5 cm 處被下桿壓着。兩枝桿都保持水平。',
    r'The figure shows a crusher made of two light levers. The upper lever can turn about P; the hand applies a vertical downward force of 20 N at 30 cm from P, and the upper lever pushes down on the lower lever through a short vertical rod at 6 cm from P. The lower lever can turn about Q; the short rod is 25 cm from Q, and an object is pressed by the lower lever at 5 cm from Q. Both levers are horizontal.',
    [P(2, 3, r'求短豎桿對下桿施加的力。', r'Find the force exerted by the short rod on the lower lever.',
       r'上桿對 P：$F_1\times6=20\times30$ (1M)；$F_1=%s$ N (1A)' % sf(Fmid, 3), r'Upper lever about P: $F_1\times6=20\times30$ (1M); $F_1=%s$ N (1A)' % sf(Fmid, 3), '1M+1A'),
     P(2, 3, r'求下桿對物件施加的力。', r'Find the force exerted by the lower lever on the object.',
       r'下桿對 Q：$F_2\times5=%s\times25$ (1M)；$F_2=%s$ N (1A)' % (sf(Fmid, 3), sf(Fout, 3)), r'Lower lever about Q: $F_2\times5=%s\times25$ (1M); $F_2=%s$ N (1A)' % (sf(Fmid, 3), sf(Fout, 3)), '1M+1A'),
     P(1, 2, r'建議一個方法，在手的力不變的情況下增加對物件的壓力。', r'Suggest one way to increase the force on the object without changing the force of the hand.',
       r'把物件放近 Q／手在離 P 更遠處施力／把短豎桿移近 P（上桿）或遠離 Q（下桿）(1)', r'Place the object nearer Q / push farther from P / move the short rod nearer P (upper) or farther from Q (lower) (1)', '1')],
    **figs(cmpd)))
assert sf(Fout, 3) == '500'

# R10 難：蹺蹺板三個小孩
WA, dA, WB, dB, WC = 400, 2.0, 250, 1.0, 500
dCn = (WA * dA + WB * dB) / WC
dBr = (WA * dA - WC * 1.2) / WB
Q.append(sq(3, T,
    r'一塊長 4.0 m 的輕蹺蹺板在中點以支點承托。重 400 N 的 A 坐在左端，重 250 N 的 B 坐在支點左方 1.0 m 處。重 500 N 的 C 想坐在支點的右方令蹺蹺板平衡。',
    r'A light seesaw 4.0 m long is pivoted at its midpoint. A of weight 400 N sits at the left end and B of weight 250 N sits 1.0 m to the left of the pivot. C of weight 500 N wants to sit to the right of the pivot to balance the seesaw.',
    [P(2, 3, r'證明 C 坐在任何位置都不能令蹺蹺板平衡。', r'Show that C cannot balance the seesaw at any position.',
       r'逆時針力矩 $=400\times2.0+250\times1.0=1050$ N m (1M)；C 須坐在 $1050\div500=%s$ m 處，超出蹺蹺板右端（2.0 m）(1)' % sf(dCn, 2),
       r'Anticlockwise moment $=400\times2.0+250\times1.0=1050$ N m (1M); C would need to sit at $1050\div500=%s$ m, beyond the right end (2.0 m) (1)' % sf(dCn, 2), '1M+1'),
     P(3, 4, r'B 於是移到支點的右方，C 坐在支點右方 1.2 m 處。B 應坐在支點右方多遠處，蹺蹺板才可平衡？', r'B then moves to the right of the pivot and C sits 1.2 m to the right of the pivot. How far to the right of the pivot should B sit for balance?',
       r'逆時針力矩 $=400\times2.0=800$ N m (1M)；$500\times1.2+250x=800$ (1M)；$x=%s$ m (1A)' % sf(dBr, 2),
       r'Anticlockwise moment $=400\times2.0=800$ N m (1M); $500\times1.2+250x=800$ (1M); $x=%s$ m (1A)' % sf(dBr, 2), '1M+1M+1A'),
     P(1, 2, r'在 (b) 的情況下，支點對蹺蹺板的作用力是多少？', r'In the situation of (b), what is the force of the pivot on the seesaw?',
       r'$400+250+500=1150$ N，向上 (1A)', r'$400+250+500=1150$ N upwards (1A)', '1A')]))
assert sf(dBr, 2) == '0.80'

# =====================================================================
# S：重心與均勻桿（cg）13 題
# =====================================================================
T = 'cg'

# s1 易
Lr, Wr, dp = 1.6, 40, 0.40
F = Wr * (Lr / 2 - dp) / dp
Q.append(s(1, T, 2, 3,
    r'一條長 1.6 m、重 40 N 的均勻桿以離左端 0.40 m 的支點承托。要使桿保持水平，須在左端施加多大的豎直向下的力？',
    r'A uniform rod 1.6 m long and of weight 40 N is supported on a pivot 0.40 m from its left end. What vertical downward force must be applied at the left end to keep the rod horizontal?',
    r'重量的力臂 $=0.80-0.40=0.40$ m (1M)；$0.40F=40\times0.40$，$F=%s$ N (1A)' % sf(F, 2),
    r'Arm of weight $=0.80-0.40=0.40$ m (1M); $0.40F=40\times0.40$, $F=%s$ N (1A)' % sf(F, 2)))

# s2 易
pv, xl, Fl = 32, 2, 0.45
Wm = Fl * (pv - xl) / (50 - pv)
Q.append(s(1, T, 2, 3,
    r'一把均勻米尺以 32 cm 刻度處的刀口承托。一個 0.45 N 的重物掛在 2 cm 刻度處時，米尺剛好保持水平。求米尺的重量。',
    r'A uniform metre rule is supported by a knife-edge at the 32 cm mark. When a 0.45 N weight is hung at the 2 cm mark, the rule is just horizontal. Find the weight of the rule.',
    r'$W\times(50-32)=0.45\times(32-2)$ (1M)；$W=%s$ N (1A)' % sf(Wm, 2),
    r'$W\times(50-32)=0.45\times(32-2)$ (1M); $W=%s$ N (1A)' % sf(Wm, 2)))
assert sf(Wm, 2) == '0.75'

# s3 易
Ls, Ws, Wpt, dpt = 0.80, 30, 20, 0.60
Ts = (Ws * Ls / 2 + Wpt * dpt) / Ls
Q.append(s(1, T, 3, 4,
    r'一塊長 0.80 m、重 30 N 的均勻層板一端以鉸鏈連接牆壁，另一端以一條豎直的繩吊着，層板保持水平。一個重 20 N 的花盆放在離鉸鏈 0.60 m 處。求繩的張力。',
    r'A uniform shelf 0.80 m long and of weight 30 N is hinged to a wall at one end and held horizontal by a vertical string at the other end. A flower pot of weight 20 N is placed 0.60 m from the hinge. Find the tension in the string.',
    r'對鉸鏈取力矩：$0.80T=30\times0.40+20\times0.60$ (1M+1M)；$T=%s$ N (1A)' % sf(Ts, 2),
    r'Moments about the hinge: $0.80T=30\times0.40+20\times0.60$ (1M+1M); $T=%s$ N (1A)' % sf(Ts, 2)))

# s4 易
mp = 15
F4 = mp * g / 2
Q.append(s(1, T, 2, 3,
    r'一枝質量 15 kg 的均勻鐵通平放在地上。一名工人在一端施加一個豎直向上的力，剛好把這一端抬離地面。求這個力。（取 $g=9.81$ m s$^{-2}$）',
    r'A uniform iron pipe of mass 15 kg lies on the ground. A worker applies a vertical upward force at one end and just lifts that end off the ground. Find this force. (Take $g=9.81$ m s$^{-2}$)',
    r'對另一端取力矩：$F\times L=15\times9.81\times\dfrac{L}{2}$ (1M)；$F=%s$ N (1A)' % sf(F4, 3),
    r'Moments about the other end: $F\times L=15\times9.81\times\dfrac{L}{2}$ (1M); $F=%s$ N (1A)' % sf(F4, 3)))

# s5 中
Ll, FX, FY = 3.0, 260, 390
Wl = FX + FY
dY = FX * Ll / Wl
Q.append(s(2, T, 3, 4,
    r'一條長 3.0 m 的不均勻樹幹平放在地上。要把 X 端稍為抬離地面須用 260 N 的豎直向上的力，要把 Y 端稍為抬離地面則須用 390 N。求樹幹的重量及其重心與 X 端的距離。',
    r'A non-uniform tree trunk 3.0 m long lies on the ground. A vertical upward force of 260 N just lifts end X off the ground and 390 N just lifts end Y. Find the weight of the trunk and the distance of its centre of gravity from X.',
    r'$W=260+390=%s$ N (1A)；抬 X 時對 Y：$260\times3.0=650d_Y$，$d_Y=%s$ m (1M)；重心離 X $%s$ m (1A)' % (sf(Wl, 3), sf(dY, 2), sf(Ll - dY, 2)),
    r'$W=260+390=%s$ N (1A); lifting X, about Y: $260\times3.0=650d_Y$, $d_Y=%s$ m (1M); G is %s m from X (1A)' % (sf(Wl, 3), sf(dY, 2), sf(Ll - dY, 2))))

# s6 中
S1, S2, x1, x2 = 1.8, 0.6, 10, 90
W6 = S1 + S2
xg6 = x1 + S2 * (x2 - x1) / W6
Q.append(s(2, T, 3, 4,
    r'一把不均勻的米尺以兩個豎直的彈簧秤分別吊在 10 cm 及 90 cm 刻度處，米尺保持水平，兩個讀數分別是 1.8 N 及 0.60 N。求米尺的重量及其重心所在的刻度。',
    r'A non-uniform metre rule is held horizontal by two vertical spring balances attached at the 10 cm and 90 cm marks, reading 1.8 N and 0.60 N respectively. Find the weight of the rule and the mark at which its centre of gravity lies.',
    r'$W=1.8+0.60=%s$ N (1A)；對 10 cm 處：$0.60\times80=2.4(x-10)$ (1M)；$x=%s$ cm (1A)' % (sf(W6, 2), sf(xg6, 2)),
    r'$W=1.8+0.60=%s$ N (1A); about the 10 cm mark: $0.60\times80=2.4(x-10)$ (1M); $x=%s$ cm (1A)' % (sf(W6, 2), sf(xg6, 2))))
assert sf(xg6, 2) == '30'

# s7 中
Lh, Wh, Wd = 1.2, 4.0, 8.0
xg7 = (Wh * Lh / 2 + Wd * Lh) / (Wh + Wd)
Q.append(s(2, T, 2, 3,
    r'一把掃帚由一條長 1.2 m、重 4.0 N 的均勻木柄及一個重 8.0 N 的掃頭組成，掃頭的重心可視為在木柄的末端。要把掃帚水平地平放在一隻手指上，手指應放在離木柄另一端多遠處？',
    r'A broom consists of a uniform handle 1.2 m long and of weight 4.0 N, and a head of weight 8.0 N whose centre of gravity may be taken to be at the end of the handle. How far from the other end of the handle should a finger be placed to balance the broom horizontally?',
    r'$12x=4.0\times0.60+8.0\times1.2$ (1M)；$x=%s$ m (1A)' % sf(xg7, 2),
    r'$12x=4.0\times0.60+8.0\times1.2$ (1M); $x=%s$ m (1A)' % sf(xg7, 2)))
assert sf(xg7, 2) == '1.0'

# s8 中
Lb, Wb, ov = 2.0, 60, 0.60
Wmax = Wb * (Lb / 2 - ov) / ov
Q.append(s(2, T, 3, 4,
    r'一塊長 2.0 m、重 60 N 的均勻木板平放在桌面上，有 0.60 m 伸出桌邊。在伸出部分的外端最多可掛多重的物體，木板也不會翻側？',
    r'A uniform board 2.0 m long and of weight 60 N lies flat on a table with 0.60 m projecting beyond the edge. What is the greatest weight that can be hung at the outer end without the board tipping?',
    r'以桌邊為支點；重心在桌邊內 $1.0-0.60=0.40$ m (1M)；$0.60W=60\times0.40$ (1M)；$W=%s$ N (1A)' % sf(Wmax, 2),
    r'Pivot at the table edge; G is $1.0-0.60=0.40$ m inside the edge (1M); $0.60W=60\times0.40$ (1M); $W=%s$ N (1A)' % sf(Wmax, 2)))

# s9 中
Q.append(s(2, T, 2, 3,
    r'一條長 1.50 m 的均勻木條在其中點下的刀口上平衡。把木條的一端鋸去 0.30 m 後，刀口要移動多遠，餘下的木條才可再次平衡？向哪一端移？',
    r'A uniform wooden strip 1.50 m long balances on a knife-edge under its midpoint. After 0.30 m is sawn off one end, how far must the knife-edge be moved for the remaining strip to balance again, and towards which end?',
    r'餘下 1.20 m，新的重心離未鋸的一端 0.60 m，原來的在 0.75 m (1M)；移動 0.15 m，移向未鋸的一端 (1A)',
    r'1.20 m remains, with its centre of gravity 0.60 m from the uncut end; originally 0.75 m (1M); move 0.15 m towards the uncut end (1A)'))

# s10 中
m0, x0, xb = 40, 5, 20
M10 = m0 * (xb - x0) / (50 - xb)
Q.append(s(2, T, 2, 3,
    r'一個 40 g 的砝碼放在一把均勻米尺的 5 cm 刻度處，米尺放在 20 cm 刻度處的刀口上剛好平衡。求米尺的質量。',
    r'A 40 g mass is placed at the 5 cm mark of a uniform metre rule, and the rule just balances on a knife-edge at the 20 cm mark. Find the mass of the rule.',
    r'$M\times(50-20)=40\times(20-5)$ (1M)；$M=%s$ g (1A)' % sf(M10, 2),
    r'$M\times(50-20)=40\times(20-5)$ (1M); $M=%s$ g (1A)' % sf(M10, 2)))
assert sf(M10, 2) == '20'

# s11 難
Lp, Wp, Ww = 3.0, 180, 600
x11 = Wp * Lp / 2 / (Wp + Ww)
Q.append(s(3, T, 3, 4,
    r'一塊長 3.0 m、重 180 N 的均勻木板平放在平台上，部分伸出平台邊。一名重 600 N 的工人要行到伸出部分的外端而木板不翻側。木板最多可伸出平台邊多遠？',
    r'A uniform plank 3.0 m long and of weight 180 N lies flat on a platform with part of it projecting beyond the edge. A worker of weight 600 N wants to walk to the outer end of the projecting part without the plank tipping. What is the greatest length that can project?',
    r'設伸出 $x$；對平台邊：$600x=180(1.5-x)$ (1M+1M)；$x=%s$ m (1A)' % sf(x11, 3),
    r'Let the overhang be $x$; about the edge: $600x=180(1.5-x)$ (1M+1M); $x=%s$ m (1A)' % sf(x11, 3)))
assert sf(x11, 3) == '0.346'

# s12 難
x1, x2, F1, xF = 58, 50, 0.40, 10
W12 = F1 * (x2 - xF) / (x1 - x2)
Q.append(s(3, T, 3, 4,
    r'一條有 0 cm 至 100 cm 刻度的不均勻木桿單獨放在 58 cm 刻度處的刀口上剛好平衡。在 10 cm 刻度處掛上一個 0.40 N 的重物後，刀口要移到 50 cm 刻度處，木桿才再次平衡。求木桿的重量。',
    r'A non-uniform rod marked from 0 cm to 100 cm just balances on its own on a knife-edge at the 58 cm mark. After a 0.40 N weight is hung at the 10 cm mark, the knife-edge must be moved to the 50 cm mark for the rod to balance again. Find the weight of the rod.',
    r'重心在 58 cm 處 (1M)；對 50 cm 處：$W\times8=0.40\times40$ (1M)；$W=%s$ N (1A)' % sf(W12, 2),
    r'G is at the 58 cm mark (1M); about the 50 cm mark: $W\times8=0.40\times40$ (1M); $W=%s$ N (1A)' % sf(W12, 2)))
assert sf(W12, 2) == '2.0'

# s13 難
Lr, Wr, ps, Fe = 4.0, 300, 1.0, 100
F13 = (Wr * (Lr / 2 - ps) + Fe * (Lr - ps)) / ps
Q.append(s(3, T, 3, 4,
    r'一條長 4.0 m、重 300 N 的均勻橫樑以一條豎直的鋼纜吊在離左端 1.0 m 處。一個 100 N 的重物掛在右端。要使橫樑保持水平，須在左端掛多重的物體？',
    r'A uniform beam 4.0 m long and of weight 300 N is hung by a vertical cable at 1.0 m from its left end. A 100 N load hangs at the right end. What weight must be hung at the left end to keep the beam horizontal?',
    r'對鋼纜：橫樑重量的力臂 1.0 m，100 N 的力臂 3.0 m (1M)；$1.0F=300\times1.0+100\times3.0$ (1M)；$F=%s$ N (1A)' % sf(F13, 2),
    r'About the cable: arm of the beam’s weight 1.0 m, arm of 100 N 3.0 m (1M); $1.0F=300\times1.0+100\times3.0$ (1M); $F=%s$ N (1A)' % sf(F13, 2)))

# =====================================================================
# S：力矩原理（principle）7 題
# =====================================================================
T = 'principle'

# t1 易
Wa, da, Wb = 450, 1.8, 540
Q.append(s(1, T, 2, 3,
    r'一塊輕蹺蹺板在中點以支點承托。一名重 450 N 的學生坐在支點左方 1.8 m 處。另一名重 540 N 的學生應坐在支點右方多遠處，蹺蹺板才可保持水平？',
    r'A light seesaw is pivoted at its midpoint. A student of weight 450 N sits 1.8 m to the left of the pivot. How far to the right of the pivot should another student of weight 540 N sit for the seesaw to stay horizontal?',
    r'$540d=450\times1.8$ (1M)；$d=%s$ m (1A)' % sf(Wa * da / Wb, 2),
    r'$540d=450\times1.8$ (1M); $d=%s$ m (1A)' % sf(Wa * da / Wb, 2)))

# t2 易
Fh, dh, dc = 18, 12, 2.0
Q.append(s(1, T, 2, 3,
    r'用開瓶器開瓶蓋時，手在離支點 12 cm 處施加 18 N 的力，開瓶器在離支點 2.0 cm 處作用於瓶蓋。假設各力都垂直於開瓶器，求開瓶器作用於瓶蓋的力。',
    r'When a bottle opener is used, the hand applies a force of 18 N at 12 cm from the pivot, and the opener acts on the cap at 2.0 cm from the pivot. Assuming all forces are perpendicular to the opener, find the force exerted on the cap.',
    r'$F\times2.0=18\times12$ (1M)；$F=%s$ N (1A)' % sf(Fh * dh / dc, 3),
    r'$F\times2.0=18\times12$ (1M); $F=%s$ N (1A)' % sf(Fh * dh / dc, 3)))

# t3 中
dm, Wb, db, Ww, dw = 5.0, 25, 35, 16, 16
Ft3 = (Wb * db + Ww * dw) / dm
Q.append(s(2, T, 3, 4,
    r'一名學生手持一個 25 N 的球，前臂保持水平。前臂重 16 N，重心離肘部 16 cm；球離肘部 35 cm；二頭肌在離肘部 5.0 cm 處豎直向上拉前臂。求二頭肌的拉力。',
    r'A student holds a 25 N ball with the forearm horizontal. The forearm weighs 16 N with its centre of gravity 16 cm from the elbow; the ball is 35 cm from the elbow; the biceps pulls vertically upwards on the forearm at 5.0 cm from the elbow. Find the pull of the biceps.',
    r'對肘部：$5.0F=25\times35+16\times16$ (1M+1M)；$F=%s$ N (1A)' % sf(Ft3, 3),
    r'About the elbow: $5.0F=25\times35+16\times16$ (1M+1M); $F=%s$ N (1A)' % sf(Ft3, 3)))
assert sf(Ft3, 3) == '226'

# t4 中
Wt, dG, dH = 750, 0.36, 1.35
Ft4 = Wt * dG / dH
Q.append(s(2, T, 2, 3,
    r'一名園丁推一架載滿泥土的獨輪手推車。手推車連泥土總重 750 N，重心與車輪軸的水平距離為 0.36 m；手柄與車輪軸的水平距離為 1.35 m。園丁要剛好把手推車的腳抬離地面，須在手柄施加多大的豎直向上的力？',
    r'A gardener pushes a wheelbarrow full of soil. The wheelbarrow and soil have a total weight of 750 N, with the centre of gravity 0.36 m horizontally from the wheel axle; the handles are 1.35 m horizontally from the axle. What vertical upward force must the gardener apply at the handles to just lift the legs off the ground?',
    r'對車輪軸：$1.35F=750\times0.36$ (1M)；$F=%s$ N (1A)' % sf(Ft4, 3),
    r'About the axle: $1.35F=750\times0.36$ (1M); $F=%s$ N (1A)' % sf(Ft4, 3)))
assert sf(Ft4, 3) == '200'

# t5 中
Fa, da, Fb, dbb, dc = 5.0, 0.40, 3.0, 0.20, 0.35
Wt5 = (Fa * da - Fb * dbb) / dc
Q.append(s(2, T, 3, 4,
    r'一枝輕桿以一條繩在 X 點吊起。一個 5.0 N 的重物掛在 X 左方 0.40 m 處，一個 3.0 N 的重物掛在 X 右方 0.20 m 處。要使輕桿保持水平，須在 X 右方 0.35 m 處掛多重的物體？',
    r'A light rod is hung by a string at X. A 5.0 N weight hangs 0.40 m to the left of X and a 3.0 N weight hangs 0.20 m to the right of X. What weight must be hung 0.35 m to the right of X to keep the rod horizontal?',
    r'逆時針力矩 $=5.0\times0.40=%s$ N m (1M)；$0.35W+3.0\times0.20=%s$ (1M)；$W=%s$ N (1A)' % (sf(Fa * da, 2), sf(Fa * da, 2), sf(Wt5, 2)),
    r'Anticlockwise moment $=5.0\times0.40=%s$ N m (1M); $0.35W+3.0\times0.20=%s$ (1M); $W=%s$ N (1A)' % (sf(Fa * da, 2), sf(Fa * da, 2), sf(Wt5, 2))))
assert (sf(Fa * da, 2), sf(Wt5, 2)) == ('2.0', '4.0')

# t6 中
db_, dh_, Fb_ = 2.0, 15, 450
Q.append(s(2, T, 2, 3,
    r'要剪斷一條鐵線，鉗口須對鐵線施加 450 N 的力。鐵線在離鉗的轉軸 2.0 cm 處，手在離轉軸 15 cm 處握着手柄。假設各力都垂直於手柄，手對每一枝手柄須施加多大的力？',
    r'To cut a wire, the jaws of a pair of pliers must exert a force of 450 N on it. The wire is 2.0 cm from the pivot and the hand holds the handles 15 cm from the pivot. Assuming all forces are perpendicular to the handles, what force must the hand apply to each handle?',
    r'$15F=450\times2.0$ (1M)；$F=%s$ N (1A)' % sf(Fb_ * db_ / dh_, 2),
    r'$15F=450\times2.0$ (1M); $F=%s$ N (1A)' % sf(Fb_ * db_ / dh_, 2)))

# t7 難
m1, m2 = 0.90, 1.60
Q.append(s(3, T, 3, 4,
    r'一個天平兩臂不等長，但兩個秤盤空置時橫桿保持水平。把一袋米放在左盤，須在右盤放 0.90 kg 的砝碼才平衡；改放在右盤，則須在左盤放 1.60 kg 的砝碼才平衡。求這袋米的真正質量。',
    r'A balance has arms of unequal length but is horizontal when both pans are empty. A bag of rice in the left pan is balanced by 0.90 kg in the right pan; in the right pan it is balanced by 1.60 kg in the left pan. Find the true mass of the bag of rice.',
    r'設左、右臂長 $a$、$b$：$ma=0.90b$，$1.60a=mb$ (1M)；相乘得 $m^2=0.90\times1.60$ (1M)；$m=%s$ kg (1A)' % sf(math.sqrt(m1 * m2), 3),
    r'Let the arms be $a$ (left) and $b$ (right): $ma=0.90b$, $1.60a=mb$ (1M); multiplying, $m^2=0.90\times1.60$ (1M); $m=%s$ kg (1A)' % sf(math.sqrt(m1 * m2), 3)))
assert sf(math.sqrt(m1 * m2), 3) == '1.20'


# =====================================================================
def _selfcheck():
    from collections import Counter
    assert len(Q) == 100, len(Q)
    cnt = Counter((q['topic'], q['kind']) for q in Q)
    assert cnt == Counter({('cg', 'MC'): 33, ('cg', 'SQ'): 20, ('cg', 'S'): 13,
                           ('principle', 'MC'): 17, ('principle', 'SQ'): 10, ('principle', 'S'): 7}), cnt
    for i, q in enumerate(Q):
        assert q['diff'] in (1, 2, 3)
        assert q['topic'] in TOPICS
        if q['kind'] == 'MC':
            for L in ('zh', 'en'):
                o = q.get('opts_' + L) or q['opts']
                assert len(o) == 4 and len(set(o)) == 4, (i, o)
                assert not any(x.startswith('-') for x in o), (i, o)
        elif q['kind'] == 'SQ':
            assert 2 <= len(q['parts']) <= 4, i
            assert 2 <= sum(p['marks'] for p in q['parts']) <= 8, i
        else:
            assert 2 <= q['marks'] <= 3, i
        txt = repr(q)
        assert '上題' not in txt and 'previous question' not in txt
    for opts, cor, let in CHECK:
        assert opts['ABCD'.index(let)] == cor, (opts, cor, let)
    d = Counter(q['diff'] for q in Q)
    a = Counter(q['answer'] for q in Q if q['kind'] == 'MC')
    nf = sum(1 for q in Q if q.get('fig') or q.get('fig_zh'))
    sqf = sum(1 for q in Q if q['kind'] == 'SQ' and (q.get('fig') or q.get('fig_zh')))
    return dict(diff=dict(sorted(d.items())), ans=dict(sorted(a.items())), figs=nf, sq_with_fig=sqf)


if __name__ == '__main__':
    print(_selfcheck())
else:
    _selfcheck()
