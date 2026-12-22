# B5 新題批次 B5-b7：兩個平衡條件（two）、斜桿梯子吊橋（slant）、重心與均勻桿（cg）
import math
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))

TOPICS = {
    'two': {'zh': '兩個平衡條件', 'en': 'Two conditions for equilibrium'},
    'slant': {'zh': '斜桿、梯子與吊橋', 'en': 'Inclined rods, ladders and drawbridges'},
    'cg': {'zh': '重心與均勻桿', 'en': 'Centre of gravity and uniform rods'},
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


# ---------------- 本批次額外圖件 ----------------
W['zh'].update({'smooth': '光滑的牆', 'rough': '粗糙地面', 'roof': '屋頂', 'ledge': '平台', 'chain': '鏈',
                'tower': '塔', 'bridge': '吊橋', 'table': '桌面', 'crate': '木箱', 'floor': '地面', 'jib': '吊臂',
                'cable': '鋼纜', 'mast': '桅杆', 'door2': '活板門', 'incline': '斜面', 'block': '木塊', 'case': '書櫃'})
W['en'].update({'smooth': 'smooth wall', 'rough': 'rough ground', 'roof': 'roof', 'ledge': 'ledge', 'chain': 'chain',
                'tower': 'tower', 'bridge': 'drawbridge', 'table': 'table', 'crate': 'crate', 'floor': 'floor', 'jib': 'jib',
                'cable': 'cable', 'mast': 'mast', 'door2': 'trapdoor', 'incline': 'incline', 'block': 'block', 'case': 'bookcase'})


def hangbox(x, lab, y0=-0.08, ln=0.5):
    return (r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (x, y0, x, y0 - ln) +
            r'\node[draw,thick,fill=gray!10,minimum width=0.9cm,minimum height=0.5cm,anchor=north] at (%.3f,%.3f) {%s};' % (x, y0 - ln, lab))


def dimo(xa, xb, lab, y, side=None):
    """尺寸線；side='L'/'R' 時標籤放在尺寸線外（窄距離用）。"""
    if side is None:
        return dimh(xa, xb, y, lab)
    s = (r'\draw[gray] (%.3f,%.3f) -- (%.3f,%.3f) (%.3f,%.3f) -- (%.3f,%.3f);' % (xa, y - 0.15, xa, y + 0.15, xb, y - 0.15, xb, y + 0.15) +
         r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (%.3f,%.3f) -- (%.3f,%.3f);' % (xa, y, xb, y))
    if side == 'L':
        s += r'\node[left,inner sep=2pt] at (%.3f,%.3f) {%s};' % (xa - 0.05, y, lab)
    else:
        s += r'\node[right,inner sep=2pt] at (%.3f,%.3f) {%s};' % (xb + 0.05, y, lab)
    return s


def hbeam(x0, x1, sups=(), loads=(), ups=(), dims=(), labs=(), extra='', h=0.16):
    """水平桿。sups: (x, 標籤)；loads: (x, 標籤, 箭長) 向下；ups: (x, 標籤, 箭長) 向上（由桿頂出發）；
    dims: (xa, xb, 標籤, y)；labs: (x, y, 文字, 位置)。"""
    s = PIC + rod(x0, x1, 0, h)
    for x, lab in sups:
        s += pivot(x, -h / 2)
        if lab:
            s += r'\node[right,inner sep=2pt] at (%.3f,%.3f) {%s};' % (x + 0.22, -h / 2 - 0.25, lab)
    for x, lab, ln in loads:
        s += r'\draw[->,very thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (x, h / 2 + ln, x, h / 2)
        s += r'\node[above,inner sep=2pt] at (%.3f,%.3f) {%s};' % (x, h / 2 + ln, lab)
    for x, lab, ln in ups:
        s += arr(x, h / 2, 0, ln, lab, 'above')
    for d in dims:
        s += dimo(*d)
    for x, y, t, p in labs:
        s += r'\node[%s,inner sep=2pt] at (%.3f,%.3f) {%s};' % (p, x, y, t)
    return s + extra + END


def ladder(L, Lc, ang, Llab, alab, forces=(), marks=(), wall_word='smooth', ground_word='rough'):
    """梯子：腳在原點，頂靠右邊豎直牆。forces: (t, 方向角, 長度, 標籤, 位置)；marks: (t, 標籤, 位置)。"""
    ex, ey = Lc * cosd(ang), Lc * sind(ang)
    xw = ex + 0.1 * sind(ang)
    s = PIC + ground(-0.8, xw, 0) + wall(xw, 0, ey + 0.6, 'right')
    nx, ny = -sind(ang) * 0.1, cosd(ang) * 0.1
    s += r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (nx, ny, ex + nx, ey + ny)
    s += r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (-nx, -ny, ex - nx, ey - ny)
    t = 0.3
    while t < Lc - 0.1:
        px, py = t * cosd(ang), t * sind(ang)
        s += r'\draw (%.3f,%.3f) -- (%.3f,%.3f);' % (px + nx, py + ny, px - nx, py - ny)
        t += 0.35
    s += angarc(0, 0, 0, ang, 0.75, alab, 1.1)
    s += r'\node[right,inner sep=2pt,align=left] at (%.3f,%.3f) {%s};' % (xw + 0.25, ey * 0.55, W[L][wall_word])
    s += r'\node[below,inner sep=2pt] at (%.3f,%.3f) {%s};' % (ex * 0.35, -0.22, W[L][ground_word])
    if Llab:
        ux, uy = -sind(ang) * 0.5, cosd(ang) * 0.5
        s += r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (%.3f,%.3f) -- (%.3f,%.3f) node[midway,above left,inner sep=2pt] {%s};' % (
            ux, uy, ex + ux, ey + uy, Llab)
    for f in forces:
        tt, fa, ln, lab = f[:4]
        pos = f[4] if len(f) > 4 else None
        px, py = tt * ex, tt * ey
        s += arrp(px, py, fa, ln, lab, pos)
    for tt, lab, pos in marks:
        s += dot(tt * ex, tt * ey, lab, pos)
    return s + END


def signrod(L, Lc, ang, hangs=(), loads=(), Llab='', alab='', dims=(), Hlab='H', ropeword='rope'):
    """水平桿一端以鉸鏈 H 連牆（牆在左），繩由末端拉向牆，與桿成 ang。hangs: (x, 標籤) 掛物；loads: (x, 標籤, 箭長)。"""
    top = Lc * math.tan(ang * D2R)
    s = PIC + wall(0, -1.6, top + 0.4, 'left')
    s += rod(0, Lc, 0, 0.16)
    s += r'\draw[thick] (%.3f,0.08) -- (0,%.3f);' % (Lc, top)
    s += r'\node[above right,inner sep=2pt] at (%.3f,%.3f) {%s};' % (Lc * 0.5, top * 0.5 + 0.05, W[L][ropeword])
    s += r'\draw[thick,fill=white] (0,0) circle (0.09); \node[below right,inner sep=3pt] at (0,-0.08) {%s};' % Hlab
    s += angarc(Lc, 0.08, 180 - ang, 180, 0.7, alab, 1.05)
    for x, lab in hangs:
        s += r'\draw[thick] (%.3f,-0.08) -- (%.3f,-0.6);' % (x, x)
        s += r'\node[draw,thick,fill=gray!10,minimum width=0.9cm,minimum height=0.5cm,anchor=north] at (%.3f,-0.6) {%s};' % (x, lab)
    for x, lab, ln in loads:
        s += r'\draw[->,very thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (x, 0.08 + ln, x, 0.08)
        s += r'\node[above,inner sep=2pt] at (%.3f,%.3f) {%s};' % (x, 0.08 + ln, lab)
    for d in dims:
        s += dimh(d[0], d[1], d[3], d[2])
    return s + END


def pole(L, Lc, ang, alab, forces=(), Llab='', rope=None, ropelab='', wallword=None, ropeword=None):
    """均勻桿底端 O 以鉸鏈連地面，與水平成 ang（向右上傾）。rope='h'：頂端以水平繩連左方的牆。
    forces: (t, 方向角, 長度, 標籤, 位置)。"""
    ex, ey = Lc * cosd(ang), Lc * sind(ang)
    s = PIC
    xl = -1.4
    s += ground(xl if rope == 'h' else -1.0, ex + 1.0, 0)
    if rope == 'h':
        s += wall(xl, 0, ey + 0.8, 'left')
        s += r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f) node[midway,above,inner sep=2pt] {%s};' % (ex, ey, xl, ey, W[L][ropeword] if ropeword else ropelab)
        if wallword:
            s += r'\node[left,inner sep=4pt] at (%.3f,%.3f) {%s};' % (xl - 0.15, ey * 0.45, W[L][wallword])
    s += r'\draw[line width=2.6pt] (0,0) -- (%.3f,%.3f);' % (ex, ey)
    s += r'\draw[thick,fill=white] (0,0) circle (0.09); \node[below,inner sep=4pt] at (0,0) {O};'
    s += angarc(0, 0, 0, ang, 0.75, alab, 1.1)
    for f in forces:
        tt, fa, ln, lab = f[:4]
        pos = f[4] if len(f) > 4 else None
        px, py = tt * ex, tt * ey
        s += dot(px, py)
        if fa == -90:
            ln = min(ln, py - 0.25)
            pos = pos or 'right'
        s += arrp(px, py, fa, ln, lab, pos)
    if Llab:
        ux, uy = -sind(ang) * 0.45, cosd(ang) * 0.45
        s += r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (%.3f,%.3f) -- (%.3f,%.3f) node[midway,above left,inner sep=2pt] {%s};' % (
            ux, uy, ex + ux, ey + uy, Llab)
    return s + END


def table_fig(rows, cw=1.6, hw=3.0):
    return table(rows, cw, hw)


# ---------------- 統一 MC 解說格式 ----------------
Q = []

# =====================================================================
# 兩個平衡條件 two：MC 17、SQ 10、S 7
# =====================================================================
T = 'two'
K = 1.4  # 1 m = 1.4 cm（圖）

# two-MC1 易：輕木板兩端支架
L_, Wb, xb = 4.0, 600, 1.0
RB = Wb * xb / L_
RA = Wb - RB
Q.append(mc(1, T,
    r'一塊長 4.0 m 的輕木板兩端分別放在支架 A 和 B 上，木板保持水平。一個重 600 N 的箱子放在離 A 1.0 m 處，如圖所示。支架 B 對木板的支持力是多少？',
    r'A light plank of length 4.0 m rests horizontally on two supports A and B at its ends. A box of weight 600 N is placed 1.0 m from A, as shown. What is the supporting force on the plank by support B?',
    sf(RB, 3) + ' N', [sf(RA, 3) + ' N', '600 N', '300 N'], 'A',
    r'對 A 取力矩：$R_B\times4.0=600\times1.0$，$R_B=%s$ N。450 N 是 A 的支持力（$600-150$）；600 N 及 300 N 沒有用力矩原理。' % sf(RB, 3),
    r'Take moments about A: $R_B\times4.0=600\times1.0$, so $R_B=%s$ N. 450 N is the force at A ($600-150$); 600 N and 300 N ignore the principle of moments.' % sf(RB, 3),
    fig=hbeam(0, 4 * K, sups=[(0, 'A'), (4 * K, 'B')], loads=[(1 * K, '600 N', 1.0)],
              dims=[(0, 1 * K, '1.0 m', -1.0), (0, 4 * K, '4.0 m', -1.6)])))

# two-MC2 易：兩個平衡條件（判斷題）
Q.append(mc(1, T,
    r'一個物體在幾個平行力的作用下處於平衡狀態。下列哪些敘述必定正確？\par (1) 作用於物體的合力為零。\par (2) 這些力對任何一點的合力矩為零。\par (3) 所有力的大小都相同。',
    r'An object is in equilibrium under several parallel forces. Which of the following statements must be correct?\par (1) The net force on the object is zero.\par (2) The net moment of the forces about any point is zero.\par (3) All the forces have the same magnitude.',
    st('12'), [st('1'), st('2'), st('123')], 'C',
    r'平衡的兩個條件：合力為零及對任何一點的合力矩為零，所以 (1)、(2) 正確。各力大小不必相同（例如支持力可以大於負載），(3) 錯。',
    r'The two conditions for equilibrium are zero net force and zero net moment about any point, so (1) and (2) are correct. The forces need not be equal (e.g. a support force can exceed a load), so (3) is wrong.'))

# two-MC3 易：均勻樑中點加重物
Wbeam, Wc = 800, 200
Q.append(mc(1, T,
    r'一條重 800 N 的均勻樑兩端由支架承托，保持水平。一個重 200 N 的物體放在樑的中點。每個支架對樑的支持力是多少？',
    r'A uniform beam of weight 800 N is supported at both ends and stays horizontal. An object of weight 200 N is placed at the midpoint of the beam. What is the supporting force on the beam by each support?',
    sf((Wbeam + Wc) / 2, 3) + ' N', ['400 N', '600 N', '1000 N'], 'B',
    r'樑的重量及物體都作用於中點，兩支架對稱，各承受總重量一半：$\dfrac{800+200}{2}=500$ N。400 N 漏了物體；600 N 把物體的重量全加在一個支架；1000 N 是兩個支架合共的支持力。',
    r'The weight of the beam and the object both act at the midpoint, so by symmetry each support takes half the total: $\dfrac{800+200}{2}=500$ N. 400 N ignores the object; 600 N adds all of the object’s weight to one support; 1000 N is the total of both supports.'))

# two-MC4 易：兩人抬輕桿
Lp, Wl, xf = 1.8, 270, 0.6
Ff = Wl * (Lp - xf) / Lp
assert sf(Ff, 3) == '180' and sf(Wl - Ff, 2) == '90'
Q.append(mc(1, T,
    r'兩名工人用一枝長 1.8 m 的輕桿抬起一桶重 270 N 的油漆，兩人分別在桿的兩端施加豎直向上的力。油漆桶掛在離前面工人 0.60 m 處。前面工人施加的力是多少？',
    r'Two workers carry a can of paint of weight 270 N using a light pole of length 1.8 m. Each worker applies a vertical upward force at one end of the pole. The can hangs 0.60 m from the front worker. What force does the front worker apply?',
    sf(Ff, 3) + ' N', [sf(Wl - Ff, 2) + ' N', '135 N', '270 N'], 'D',
    r'對後面工人的手取力矩：$F\times1.8=270\times1.2$，$F=%s$ N。離重物較近的人承受較大的力。90 N 是後面工人的力；135 N 假設兩人平均分擔；270 N 把整個重量歸於一人。' % sf(Ff, 3),
    r'Take moments about the rear worker’s hand: $F\times1.8=270\times1.2$, $F=%s$ N. The worker nearer the load takes the larger force. 90 N is the rear worker’s force; 135 N assumes equal sharing; 270 N gives the whole weight to one worker.' % sf(Ff, 3)))

# two-MC5 易：取力矩的點
Q.append(mc(1, T,
    r'一塊均勻木板由支架 P 和 Q 承托，木板上放有一個箱子。若要只用一條方程求出 P 的支持力，而毋須知道 Q 的支持力，應該對哪一點取力矩？',
    r'A uniform plank is supported by supports P and Q, and a box is placed on the plank. To find the supporting force at P with one equation, without knowing the supporting force at Q, about which point should moments be taken?',
    ('Q', 'Q'), [('P', 'P'), ('木板的中點', 'the midpoint of the plank'), ('箱子所在的位置', 'the position of the box')], 'B',
    r'Q 的支持力穿過 Q 點，對 Q 的力矩為零，所以對 Q 取力矩便可消去這個未知力，直接求出 P 的支持力。對 P 取力矩反而會消去 P 的支持力。',
    r'The force at Q passes through Q, so its moment about Q is zero. Taking moments about Q eliminates this unknown and gives the force at P directly. Taking moments about P would eliminate the force at P instead.'))

# two-MC6 中：支架不在兩端的均勻木板
Lw, Ww, xA, xB = 5.0, 300, 0.5, 4.0
RA6 = Ww * (xB - Lw / 2) / (xB - xA)
RB6 = Ww - RA6
Q.append(mc(2, T,
    r'一塊長 5.0 m、重 300 N 的均勻木板水平放在兩個支架 A 和 B 上。A 離木板左端 0.50 m，B 離木板右端 1.0 m。A 對木板的支持力是多少？',
    r'A uniform plank of length 5.0 m and weight 300 N rests horizontally on two supports A and B. A is 0.50 m from the left end and B is 1.0 m from the right end. What is the supporting force on the plank by A?',
    sf(RA6, 3) + ' N', [sf(RB6, 3) + ' N', '150 N', sf(Ww * 1.5 / Lw, 3) + ' N'], 'A',
    r'重心在左端 2.5 m，即 B 左方 1.5 m；A 與 B 相距 3.5 m。對 B 取力矩：$R_A\times3.5=300\times1.5$，$R_A=%s$ N。171 N 是 B 的支持力；150 N 假設平均分擔；90.0 N 誤用木板全長 5.0 m 作 A 的力臂。' % sf(RA6, 3),
    r'The centre of gravity is 2.5 m from the left end, i.e. 1.5 m left of B; A and B are 3.5 m apart. Moments about B: $R_A\times3.5=300\times1.5$, $R_A=%s$ N. 171 N is the force at B; 150 N assumes equal sharing; 90.0 N wrongly uses the whole length 5.0 m as the moment arm of $R_A$.' % sf(RA6, 3),
    fig=hbeam(0, 5 * K, sups=[(0.5 * K, 'A'), (4.0 * K, 'B')],
              dims=[(0, 0.5 * K, '0.50 m', -1.0, 'R'), (4.0 * K, 5 * K, '1.0 m', -1.0), (0, 5 * K, '5.0 m', -1.6)])))

# two-MC7 中：人行出支架外，木板將要翻倒
Lw, Ww, Wm = 6.0, 400, 600
dmax = Ww * 1.5 / Wm
Q.append(mc(2, T,
    r'一塊長 6.0 m、重 400 N 的均勻木板水平放在兩個支架 A 和 B 上，兩支架各離木板一端 1.5 m。一名重 600 N 的工人由木板中點慢慢向右端行。工人最多可以走到 B 右方多遠而木板不會翻倒？',
    r'A uniform plank of length 6.0 m and weight 400 N rests horizontally on two supports A and B, each 1.5 m from one end of the plank. A worker of weight 600 N walks slowly from the midpoint of the plank towards the right end. How far to the right of B can the worker go without the plank tipping?',
    sf(dmax, 2) + ' m', ['1.5 m', sf(Wm * 1.5 / Ww, 3) + ' m', '0.50 m'], 'C',
    r'將要翻倒時 A 的支持力為零，木板繞 B 轉動。對 B 取力矩：$400\times1.5=600\times d$，$d=%s$ m。1.5 m 以為可以走到右端；2.25 m 倒轉了兩個重量的比；0.50 m 是工人離右端的距離，不是離 B 的距離。' % sf(dmax, 2),
    r'On the point of tipping the force at A is zero and the plank turns about B. Moments about B: $400\times1.5=600\times d$, $d=%s$ m. 1.5 m assumes the worker can reach the end; 2.25 m inverts the ratio of the two weights; 0.50 m is the worker’s distance from the right end, not from B.' % sf(dmax, 2),
    fig=hbeam(0, 6 * K, sups=[(1.5 * K, 'A'), (4.5 * K, 'B')],
              dims=[(0, 1.5 * K, '1.5 m', -1.0), (4.5 * K, 6 * K, '1.5 m', -1.0), (0, 6 * K, '6.0 m', -1.6)])))

# two-MC8 中：橋與貨車
Lbr, Wbr, Wt, xt = 20.0, 1.2e5, 4.0e4, 5.0
RP8 = (Wbr * 10 + Wt * (Lbr - xt)) / Lbr
RQ8 = Wbr + Wt - RP8
Q.append(mc(2, T,
    r'一條長 20 m、重 $1.2\times10^5$ N 的均勻橋兩端由橋墩 P 和 Q 承托。一輛重 $4.0\times10^4$ N 的貨車停在離 P 5.0 m 處。P 對橋的支持力是多少？',
    r'A uniform bridge of length 20 m and weight $1.2\times10^5$ N is supported at its ends by piers P and Q. A lorry of weight $4.0\times10^4$ N stops 5.0 m from P. What is the supporting force on the bridge by P?',
    r'$9.0\times10^4$ N', [r'$7.0\times10^4$ N', r'$8.0\times10^4$ N', r'$1.0\times10^5$ N'], 'B',
    r'對 Q 取力矩：$R_P\times20=1.2\times10^5\times10+4.0\times10^4\times15$，$R_P=9.0\times10^4$ N。$7.0\times10^4$ N 是 Q 的支持力（或力臂用錯）；$8.0\times10^4$ N 是總重量的一半；$1.0\times10^5$ N 把貨車的重量全部加在 P。',
    r'Moments about Q: $R_P\times20=1.2\times10^5\times10+4.0\times10^4\times15$, so $R_P=9.0\times10^4$ N. $7.0\times10^4$ N is the force at Q (wrong moment arm); $8.0\times10^4$ N is half the total weight; $1.0\times10^5$ N puts the whole lorry’s weight on P.'))
assert abs(RP8 - 9.0e4) < 1 and abs(RQ8 - 7.0e4) < 1

# two-MC9 中：逆向推算負載位置
d9 = 3.0
x9 = d9 / 3
Q.append(mc(2, T,
    r'一塊輕木板放在相距 3.0 m 的兩個支架 A 和 B 上。一個重物放在 A 與 B 之間，結果 A 的支持力是 B 的支持力的兩倍。重物離 A 多遠？',
    r'A light plank rests on two supports A and B which are 3.0 m apart. A load is placed between A and B, and the supporting force at A is then twice that at B. How far is the load from A?',
    sf(x9, 2) + ' m', ['2.0 m', '1.5 m', '0.75 m'], 'D',
    r'設重物重 $W$：$R_A+R_B=W$ 且 $R_A=2R_B$，故 $R_B=\frac{W}{3}$。對 A 取力矩：$R_B\times3.0=Wx$，$x=1.0$ m。重物較近 A，所以 A 承受較大的力。2.0 m 是離 B 的距離；1.5 m 是中點；0.75 m 把比例當作 1:3。',
    r'Let the load be $W$: $R_A+R_B=W$ and $R_A=2R_B$, so $R_B=\frac{W}{3}$. Moments about A: $R_B\times3.0=Wx$, $x=1.0$ m. The load is nearer A, so A takes the larger force. 2.0 m is the distance from B; 1.5 m is the midpoint; 0.75 m treats the ratio as 1:3.'))

# two-MC10 中：重物由 A 移向 B（判斷題）
Q.append(mc(2, T,
    r'一塊均勻木板由支架 A 和 B 承托。一個箱子由 A 慢慢推向 B（箱子一直在 A 與 B 之間）。在這過程中，下列哪些敘述正確？\par (1) A 的支持力減少。\par (2) B 的支持力增加。\par (3) A 和 B 的支持力之和不變。',
    r'A uniform plank is supported by supports A and B. A box is pushed slowly from A towards B (the box stays between A and B). Which of the following statements are correct during the process?\par (1) The supporting force at A decreases.\par (2) The supporting force at B increases.\par (3) The sum of the supporting forces at A and B stays the same.',
    st('123'), [st('12'), st('3'), st('2')], 'A',
    r'對 A 取力矩，箱子離 A 越遠，$R_B$ 越大；合力為零，$R_A+R_B$ 等於木板及箱子的總重量，保持不變，所以 $R_A$ 減少。三句都正確。',
    r'Taking moments about A, $R_B$ increases as the box moves away from A. Since the net force is zero, $R_A+R_B$ equals the total weight of the plank and box and stays constant, so $R_A$ decreases. All three are correct.'))

# two-MC11 中：兩條繩吊起均勻桿
Lr, Wr, x1 = 2.0, 50, 0.40
T1 = Wr * (Lr / 2) / (Lr - x1)
T2 = Wr - T1
Q.append(mc(2, T,
    r'一枝長 2.0 m、重 50 N 的均勻桿用兩條豎直繩吊起，保持水平。一條繩繫於離左端 0.40 m 處，另一條繩繫於右端。左邊繩的張力是多少？',
    r'A uniform rod of length 2.0 m and weight 50 N is held horizontal by two vertical strings. One string is tied 0.40 m from the left end, and the other is tied at the right end. What is the tension in the left string?',
    sf(T1, 3) + ' N', ['25.0 N', sf(T2, 3) + ' N', sf(Wr * Lr / (Lr - x1), 3) + ' N'], 'C',
    r'對右端取力矩：$T_1\times1.6=50\times1.0$，$T_1=%s$ N。25.0 N 假設平均分擔；18.8 N 是右邊繩的張力；62.5 N 誤把重量放在桿的左端。' % sf(T1, 3),
    r'Moments about the right end: $T_1\times1.6=50\times1.0$, $T_1=%s$ N. 25.0 N assumes equal sharing; 18.8 N is the tension in the right string; 62.5 N wrongly puts the weight at the left end.' % sf(T1, 3),
    fig=hbeam(0, 2 * K * 2, ups=[(0.4 * K * 2, '$T_1$', 0.9), (2 * K * 2, '$T_2$', 0.9)],
              dims=[(0, 0.4 * K * 2, '0.40 m', -0.6, 'R'), (0, 2 * K * 2, '2.0 m', -1.2)])))

# two-MC12 中：跳板（螺栓向下拉）
Lb, xs, Wd = 3.0, 1.0, 500
RBs = Wd * Lb / xs
FA = RBs - Wd
Q.append(mc(2, T,
    r'一塊長 3.0 m 的輕跳板水平裝置：左端 A 以螺栓固定，支架 B 在 A 右方 1.0 m。一名重 500 N 的跳水員站在跳板右端。螺栓 A 對跳板的力是多少？',
    r'A light diving board of length 3.0 m is fixed horizontally: its left end A is bolted down and a support B is 1.0 m to the right of A. A diver of weight 500 N stands at the right end of the board. What is the force on the board by the bolt at A?',
    ('1000 N，向下', '1000 N downwards'), [('1000 N，向上', '1000 N upwards'), ('1500 N，向下', '1500 N downwards'), ('500 N，向下', '500 N downwards')], 'B',
    r'對 A 取力矩：$R_B\times1.0=500\times3.0$，$R_B=1500$ N（向上）。合力為零：$F_A=1500-500=1000$ N。跳水員令跳板繞 B 順時針轉，A 端有向上翹的趨勢，所以螺栓的力向下。1500 N 是 B 的支持力；500 N 只是跳水員的重量，沒有用力矩原理。',
    r'Moments about A: $R_B\times1.0=500\times3.0$, $R_B=1500$ N (upwards). Zero net force: $F_A=1500-500=1000$ N. The diver tends to turn the board clockwise about B so end A tends to lift; the bolt therefore pulls downwards. 1500 N is the force at B; 500 N is just the diver’s weight, without using the principle of moments.',
    fig=hbeam(0, 3 * K * 1.4, sups=[(1 * K * 1.4, 'B')], loads=[(3 * K * 1.4, '500 N', 1.0)],
              labs=[(-0.05, 0.1, 'A', 'above left')],
              extra=r'\filldraw[fill=gray!45,draw=black,thick] (-0.3,-0.53) rectangle (0.3,-0.08);' + ground(-0.55, 0.55, -0.53) +
                    r'\draw[line width=1.6pt] (0,0.16) -- (0,-0.4); \draw[thick] (-0.1,0.16) -- (0.1,0.16);',
              dims=[(0, 1 * K * 1.4, '1.0 m', -1.0), (0, 3 * K * 1.4, '3.0 m', -1.6)])))

# two-MC13 難：兩個彈簧秤及米尺，逆向求懸掛位置
Wr13, w13, RB13 = 1.5, 2.0, 2.0
# 秤在 10 cm 和 90 cm；對 10 cm 取力矩：RB*0.80 = Wr*0.40 + w*(x-0.10)
x13 = (RB13 * 0.80 - Wr13 * 0.40) / w13 + 0.10
Q.append(mc(3, T,
    r'一把重 1.5 N 的均勻米尺用兩個豎直的彈簧秤在 10 cm 和 90 cm 刻度處吊起，保持水平。一個重 2.0 N 的砝碼掛在米尺某處後，90 cm 處的彈簧秤讀數是 2.0 N。砝碼掛在哪個刻度？',
    r'A uniform metre rule of weight 1.5 N is held horizontal by two vertical spring balances at the 10 cm and 90 cm marks. After a weight of 2.0 N is hung somewhere on the rule, the spring balance at the 90 cm mark reads 2.0 N. At which mark is the weight hung?',
    '%d cm' % round(x13 * 100), ['50 cm', '90 cm', '40 cm'], 'D',
    r'對 10 cm 刻度取力矩：$2.0\times0.80=1.5\times0.40+2.0\times(x-0.10)$，$x-0.10=0.50$ m，$x=60$ cm。（另一秤讀數 $=3.5-2.0=1.5$ N。）50 cm 是米尺重心位置；90 cm 漏了米尺本身的重量（$2.0\times0.80=2.0\times(x-0.10)$）；40 cm 把距離量錯方向（由 90 cm 刻度量 0.50 m）。',
    r'Moments about the 10 cm mark: $2.0\times0.80=1.5\times0.40+2.0\times(x-0.10)$, so $x-0.10=0.50$ m and $x=60$ cm. (The other balance reads $3.5-2.0=1.5$ N.) 50 cm is the centre of gravity of the rule; 90 cm ignores the weight of the rule ($2.0\times0.80=2.0\times(x-0.10)$); 40 cm measures in the wrong direction (0.50 m from the 90 cm mark).'))
assert abs(x13 - 0.60) < 1e-9

# two-MC14 中：汽車前後軸
Wc14, Lw14, Rf = 1.2e4, 2.5, 7.0e3
Rr = Wc14 - Rf
x14 = Rr * Lw14 / Wc14
Q.append(mc(2, T,
    r'一輛重 $1.2\times10^4$ N 的汽車停在水平路面上，前軸與後軸相距 2.5 m。前輪承受的總支持力是 $7.0\times10^3$ N。汽車的重心在前軸後方多遠？',
    r'A car of weight $1.2\times10^4$ N is parked on level ground. Its front and rear axles are 2.5 m apart. The total supporting force on the front wheels is $7.0\times10^3$ N. How far behind the front axle is the centre of gravity of the car?',
    sf(x14, 3) + ' m', [sf(Lw14 - x14, 3) + ' m', '1.25 m', sf(Rr * Lw14 / Rf, 3) + ' m'], 'A',
    r'後輪支持力 $=1.2\times10^4-7.0\times10^3=5.0\times10^3$ N。對前軸取力矩：$5.0\times10^3\times2.5=1.2\times10^4\times x$，$x=%s$ m。1.46 m 是重心離後軸的距離；1.25 m 假設重心在中間；1.79 m 誤把前輪支持力當作重量相除。' % sf(x14, 3),
    r'Force on rear wheels $=1.2\times10^4-7.0\times10^3=5.0\times10^3$ N. Moments about the front axle: $5.0\times10^3\times2.5=1.2\times10^4\times x$, $x=%s$ m. 1.46 m is the distance from the rear axle; 1.25 m assumes the midpoint; 1.79 m divides by the front-wheel force instead of the weight.' % sf(x14, 3)))

# two-MC15 難：箱子可放的範圍（翻倒極限）
L15, W15, xB15, Wbx = 4.0, 200, 3.0, 500
d15 = W15 * (xB15 - L15 / 2) / Wbx
Q.append(mc(3, T,
    r'一塊長 4.0 m、重 200 N 的均勻木板由兩個支架承托：支架 A 在左端，支架 B 在離左端 3.0 m 處。一個重 500 N 的小箱子放在木板上。若木板不翻倒，箱子離左端最遠可以是多少？',
    r'A uniform plank of length 4.0 m and weight 200 N is supported by two supports: A at the left end and B 3.0 m from the left end. A small box of weight 500 N is placed on the plank. What is the greatest distance of the box from the left end without the plank tipping?',
    sf(xB15 + d15, 2) + ' m', ['3.0 m', '4.0 m', sf(xB15 - d15, 2) + ' m'], 'C',
    r'箱子在 B 右方 $d$ 處、將要翻倒時 A 的支持力為零。對 B 取力矩：$200\times(3.0-2.0)=500d$，$d=0.40$ m，所以最遠離左端 $3.0+0.40=%s$ m。3.0 m 以為箱子不可越過 B；4.0 m 以為可放到右端；2.6 m 把 $d$ 量錯方向。' % sf(xB15 + d15, 2),
    r'With the box a distance $d$ to the right of B and the plank on the point of tipping, the force at A is zero. Moments about B: $200\times(3.0-2.0)=500d$, $d=0.40$ m, so the greatest distance is $3.0+0.40=%s$ m. 3.0 m assumes the box cannot pass B; 4.0 m assumes it can reach the end; 2.6 m measures $d$ the wrong way.' % sf(xB15 + d15, 2),
    fig=hbeam(0, 4 * K, sups=[(0, 'A'), (3 * K, 'B')],
              dims=[(0, 3 * K, '3.0 m', -1.0), (0, 4 * K, '4.0 m', -1.6)])))

# two-MC16 難：由支持力比求樑重
# 樑長 3.0 m 兩端 P、Q；240 N 小孩離 P 0.50 m；R_P = 1.5 R_Q
# R_Q*3 = 1.5W + 120 ; R_P = 1.5 R_Q ; R_P + R_Q = W + 240
Wx = (240 - 2.5 * 40) / (2.5 * 0.5 - 1)
Rq = 0.5 * Wx + 40
assert abs(1.5 * Rq + Rq - Wx - 240) < 1e-9
Q.append(mc(3, T,
    r'一條長 3.0 m 的均勻樑兩端由支架 P 和 Q 承托，保持水平。一名重 240 N 的小孩站在離 P 0.50 m 處，此時 P 的支持力是 Q 的支持力的 1.5 倍。樑的重量是多少？',
    r'A uniform beam of length 3.0 m is supported horizontally at its ends by supports P and Q. A child of weight 240 N stands 0.50 m from P, and the supporting force at P is then 1.5 times that at Q. What is the weight of the beam?',
    sf(Wx, 3) + ' N', ['480 N', '320 N', '800 N'], 'A',
    r'對 P 取力矩：$3.0R_Q=1.5W+240\times0.50$，$R_Q=0.5W+40$。合力為零：$2.5R_Q=W+240$，即 $1.25W+100=W+240$，$W=%s$ N。（$R_Q=320$ N，$R_P=480$ N。）480 N 是 P 的支持力；320 N 是 Q 的支持力；800 N 是兩個支持力之和（樑及小孩的總重量）。' % sf(Wx, 3),
    r'Moments about P: $3.0R_Q=1.5W+240\times0.50$, $R_Q=0.5W+40$. Zero net force: $2.5R_Q=W+240$, i.e. $1.25W+100=W+240$, $W=%s$ N. ($R_Q=320$ N, $R_P=480$ N.) 480 N is the force at P; 320 N is the force at Q; 800 N is the sum of the two forces (total weight of beam and child).' % sf(Wx, 3)))

# two-MC17 中：將要翻倒時的條件（判斷題）
Q.append(mc(2, T,
    r'一塊均勻木板由支架 A 和 B 承托。一個重物放在 B 外側（不在 A 與 B 之間），木板剛好將要繞 B 翻倒。下列哪些敘述正確？\par (1) A 對木板的支持力為零。\par (2) B 對木板的支持力等於重物的重量。\par (3) 木板重量對 B 的力矩等於重物重量對 B 的力矩。',
    r'A uniform plank is supported by supports A and B. A load is placed outside B (not between A and B), and the plank is just about to tip about B. Which of the following statements are correct?\par (1) The supporting force on the plank by A is zero.\par (2) The supporting force on the plank by B equals the weight of the load.\par (3) The moment of the weight of the plank about B equals the moment of the weight of the load about B.',
    st('13'), [st('12'), st('123'), st('1')], 'B',
    r'將要翻倒時木板剛離開 A，A 的支持力為零，(1) 正確。此時只有 B 的支持力向上，它等於木板及重物的總重量，(2) 錯。對 B 取力矩，兩個重量的力矩相等，(3) 正確。',
    r'On the point of tipping the plank just leaves A, so the force at A is zero: (1) is correct. B then provides the only upward force, equal to the total weight of plank and load, so (2) is wrong. Taking moments about B, the two weights have equal moments: (3) is correct.'))

# ---------------- two：SQ ----------------
# two-SQ1 易
w1, x1_, w2, x2_ = 240, 0.5, 360, 2.0
RB1 = (w1 * x1_ + w2 * x2_) / 3.0
RA1 = w1 + w2 - RB1
Q.append(sq(1, T,
    r'一塊長 3.0 m 的輕木板兩端放在支架 A 和 B 上，保持水平。一個重 240 N 的箱子放在離 A 0.50 m 處，另一個重 360 N 的箱子放在離 A 2.0 m 處，如圖所示。',
    r'A light plank of length 3.0 m rests horizontally on supports A and B at its ends. A box of weight 240 N is placed 0.50 m from A and another box of weight 360 N is placed 2.0 m from A, as shown.',
    [P(2, 2, r'寫出木板處於平衡的兩個條件。', r'State the two conditions for the plank to be in equilibrium.',
       r'作用於木板的合力為零 (1)；對任何一點的合力矩為零（順時針力矩之和 = 逆時針力矩之和）(1)',
       r'The net force on the plank is zero (1); the net moment about any point is zero (sum of clockwise moments = sum of anticlockwise moments) (1)', '1+1'),
     P(2, 3, r'求支架 B 對木板的支持力。', r'Find the supporting force on the plank by support B.',
       r'對 A 取力矩：$R_B\times3.0=240\times0.50+360\times2.0$ (1M)；$R_B=%s$ N (1A)' % sf(RB1, 3),
       r'Moments about A: $R_B\times3.0=240\times0.50+360\times2.0$ (1M); $R_B=%s$ N (1A)' % sf(RB1, 3), '1M+1A'),
     P(1, 2, r'由此求支架 A 對木板的支持力。', r'Hence find the supporting force on the plank by support A.',
       r'$R_A=240+360-%s=%s$ N (1A)' % (sf(RB1, 3), sf(RA1, 3)),
       r'$R_A=240+360-%s=%s$ N (1A)' % (sf(RB1, 3), sf(RA1, 3)), '1A')],
    fig=hbeam(0, 3 * K * 1.5, sups=[(0, 'A'), (3 * K * 1.5, 'B')],
              loads=[(0.5 * K * 1.5, '240 N', 1.0), (2.0 * K * 1.5, '360 N', 1.0)],
              dims=[(0, 0.5 * K * 1.5, '0.50 m', -1.0, 'R'), (0, 2.0 * K * 1.5, '2.0 m', -1.6), (0, 3 * K * 1.5, '3.0 m', -2.2)])))

# two-SQ2 易：兩人抬均勻桿及水桶
Lp2, Wp2, Wk, xk = 2.4, 120, 300, 0.80
Fr = (Wp2 * Lp2 / 2 + Wk * xk) / Lp2
Ffr = Wp2 + Wk - Fr
k2 = 2.2
Q.append(sq(1, T,
    r'兩名工人用一枝長 2.4 m、重 120 N 的均勻桿抬起一桶重 300 N 的水。前面的工人在桿的 X 端、後面的工人在桿的 Y 端各施加一個豎直向上的力，水桶掛在離 X 端 0.80 m 處，桿保持水平，如圖所示。',
    r'Two workers carry a bucket of water of weight 300 N using a uniform pole of length 2.4 m and weight 120 N. The front worker applies a vertical upward force at end X and the rear worker at end Y. The bucket hangs 0.80 m from end X and the pole stays horizontal, as shown.',
    [P(2, 3, r'求後面工人施加的力。', r'Find the force applied by the rear worker.',
       r'對 X 取力矩：$F_Y\times2.4=120\times1.2+300\times0.80$ (1M)；$F_Y=%s$ N (1A)' % sf(Fr, 3),
       r'Moments about X: $F_Y\times2.4=120\times1.2+300\times0.80$ (1M); $F_Y=%s$ N (1A)' % sf(Fr, 3), '1M+1A'),
     P(1, 2, r'求前面工人施加的力。', r'Find the force applied by the front worker.',
       r'$F_X=120+300-%s=%s$ N (1A)' % (sf(Fr, 3), sf(Ffr, 3)), r'$F_X=120+300-%s=%s$ N (1A)' % (sf(Fr, 3), sf(Ffr, 3)), '1A'),
     P(1, 2, r'若要兩名工人施加相同大小的力，水桶應掛在哪裏？試加以解釋。', r'Where should the bucket be hung so that the two workers apply forces of the same size? Explain briefly.',
       r'掛在桿的中點（離 X 1.2 m）：此時桿及水桶的重量都在中點，兩個力對中點的力矩要相等，力臂相同，所以兩力相等 (1)',
       r'At the midpoint of the pole (1.2 m from X): all weights then act at the midpoint, so for equal moments about it with equal moment arms the two forces must be equal (1)', '1')],
    fig=hbeam(0, Lp2 * k2, ups=[(0, '$F_X$', 0.9), (Lp2 * k2, '$F_Y$', 0.9)],
              labs=[(0, -0.1, 'X', 'below left'), (Lp2 * k2, -0.1, 'Y', 'below right'), ],
              extra=hangbox(xk * k2, '300 N') +
                    dimh(0, xk * k2, -1.6, '0.80 m') + dimh(0, Lp2 * k2, -2.2, '2.4 m'))))

# two-SQ3 易：兩個彈簧秤吊起米尺
Wr3, w3 = 1.2, 3.0
Qr = (Wr3 * 0.30 + w3 * 0.15) / 0.60
Pr = Wr3 + w3 - Qr
Qr2 = (Wr3 * 0.30 + w3 * 0.60) / 0.60
Pr2 = Wr3 + w3 - Qr2
k3 = 6.0
Q.append(sq(1, T,
    r'一把重 1.2 N 的均勻米尺用兩個豎直的彈簧秤 P 和 Q 吊起，P 繫於 20 cm 刻度，Q 繫於 80 cm 刻度，米尺保持水平。一個重 3.0 N 的砝碼掛在 35 cm 刻度處，如圖所示。',
    r'A uniform metre rule of weight 1.2 N is held horizontal by two vertical spring balances P and Q, attached at the 20 cm and 80 cm marks respectively. A weight of 3.0 N hangs at the 35 cm mark, as shown.',
    [P(3, 4, r'求 P 和 Q 的讀數。', r'Find the readings of P and Q.',
       r'對 20 cm 刻度取力矩：$Q\times0.60=1.2\times0.30+3.0\times0.15$ (1M)；$Q=%s$ N (1A)；$P=4.2-%s=%s$ N (1A)' % (sf(Qr, 3), sf(Qr, 3), sf(Pr, 3)),
       r'Moments about the 20 cm mark: $Q\times0.60=1.2\times0.30+3.0\times0.15$ (1M); $Q=%s$ N (1A); $P=4.2-%s=%s$ N (1A)' % (sf(Qr, 3), sf(Qr, 3), sf(Pr, 3)), '1M+1A+1A'),
     P(2, 3, r'砝碼移到 80 cm 刻度處。求 P 和 Q 的新讀數。', r'The weight is moved to the 80 cm mark. Find the new readings of P and Q.',
       r'$Q\times0.60=1.2\times0.30+3.0\times0.60$，$Q=%s$ N (1A)；$P=%s$ N (1A)' % (sf(Qr2, 2), sf(Pr2, 2)),
       r'$Q\times0.60=1.2\times0.30+3.0\times0.60$, $Q=%s$ N (1A); $P=%s$ N (1A)' % (sf(Qr2, 2), sf(Pr2, 2)), '1A+1A')],
    fig=hbeam(0, k3, ups=[(0.2 * k3, 'P', 0.9), (0.8 * k3, 'Q', 0.9)], loads=[],
              labs=[(0, -0.1, '0 cm', 'below'), (k3, -0.1, '100 cm', 'below')],
              extra=hangbox(0.35 * k3, '3.0 N') +
                    dimh(0, 0.2 * k3, -1.6, '20 cm') + dimh(0, 0.35 * k3, -2.2, '35 cm') + dimh(0, 0.8 * k3, -2.8, '80 cm'))))

# two-SQ4 中：貨車過橋
Lb4, Wb4, Wt4 = 30.0, 2.0e5, 6.0e4
RP4 = (Wb4 * 15 + Wt4 * 20) / Lb4
RQ4 = Wb4 + Wt4 - RP4
k4 = 0.2
Q.append(sq(2, T,
    r'一條長 30 m、重 $2.0\times10^5$ N 的均勻橋兩端由橋墩 P 和 Q 承托。一輛重 $6.0\times10^4$ N 的貨車由 P 駛向 Q，如圖所示。',
    r'A uniform bridge of length 30 m and weight $2.0\times10^5$ N is supported at its ends by piers P and Q. A lorry of weight $6.0\times10^4$ N travels from P towards Q, as shown.',
    [P(2, 3, r'貨車在離 P 10 m 處時，求 P 對橋的支持力。', r'When the lorry is 10 m from P, find the supporting force on the bridge by P.',
       r'對 Q 取力矩：$R_P\times30=2.0\times10^5\times15+6.0\times10^4\times20$ (1M)；$R_P=1.4\times10^5$ N (1A)',
       r'Moments about Q: $R_P\times30=2.0\times10^5\times15+6.0\times10^4\times20$ (1M); $R_P=1.4\times10^5$ N (1A)', '1M+1A'),
     P(1, 2, r'求此時 Q 對橋的支持力。', r'Find the supporting force on the bridge by Q at this moment.',
       r'$R_Q=2.6\times10^5-1.4\times10^5=1.2\times10^5$ N (1A)', r'$R_Q=2.6\times10^5-1.4\times10^5=1.2\times10^5$ N (1A)', '1A'),
     P(2, 3, r'描述貨車由 P 駛到 Q 期間，P 的支持力如何改變，並寫出它的最大值和最小值。', r'Describe how the supporting force by P changes as the lorry travels from P to Q, and state its maximum and minimum values.',
       r'隨貨車離 P 的距離均勻（線性）減少 (1)；最大值 $1.6\times10^5$ N（貨車在 P），最小值 $1.0\times10^5$ N（貨車在 Q）(1)',
       r'It decreases uniformly (linearly) with the lorry’s distance from P (1); maximum $1.6\times10^5$ N (lorry at P), minimum $1.0\times10^5$ N (lorry at Q) (1)', '1+1'),
     P(1, 2, r'解釋為何 P 和 Q 的支持力之和保持不變。', r'Explain why the sum of the supporting forces by P and Q stays constant.',
       r'橋處於平衡，合力為零，兩個支持力之和必須等於橋和貨車的總重量，而總重量不變 (1)',
       r'The bridge is in equilibrium, so the net force is zero and the sum of the two supporting forces must equal the total weight of the bridge and lorry, which does not change (1)', '1')],
    fig=hbeam(0, Lb4 * k4, sups=[(0, 'P'), (Lb4 * k4, 'Q')],
              extra=(r'\draw[thick,fill=gray!20] (%.3f,0.08) rectangle (%.3f,0.55); \draw[thick,fill=gray!20] (%.3f,0.08) rectangle (%.3f,0.75);' % (1.45, 2.15, 2.15, 2.55) +
                     r'\draw[thick,fill=white] (1.65,0.08) circle (0.09) (2.35,0.08) circle (0.09);' +
                     r'\draw[->,thick] (2.7,0.45) -- (3.4,0.45);' +
                     dimh(0, 2.0, -1.0, '10 m') + dimh(0, Lb4 * k4, -1.6, '30 m')))))

# two-SQ5 中：行出支架
L5, W5, Wm5 = 5.0, 250, 500
RA5 = (W5 * 1.5 + Wm5 * 0.5) / 3.0
RB5 = W5 + Wm5 - RA5
d5 = W5 * 1.5 / Wm5
Q.append(sq(2, T,
    r'一塊長 5.0 m、重 250 N 的均勻木板水平放在兩個支架 A 和 B 上，A 離左端 1.0 m，B 離右端 1.0 m。一名重 500 N 的工人站在木板上，如圖所示。',
    r'A uniform plank of length 5.0 m and weight 250 N rests horizontally on two supports A and B; A is 1.0 m from the left end and B is 1.0 m from the right end. A worker of weight 500 N stands on the plank, as shown.',
    [P(1, 2, r'工人站在木板中點。寫出 A 的支持力並解釋。', r'The worker stands at the midpoint of the plank. State the supporting force by A and explain.',
       r'375 N；所有重量都在中點，而中點到 A 和 B 的距離相等，兩支架平均分擔 750 N (1)',
       r'375 N; all the weights act at the midpoint, which is equidistant from A and B, so the supports share 750 N equally (1)', '1'),
     P(3, 4, r'工人站在離左端 3.5 m 處。求 A 和 B 的支持力。', r'The worker stands 3.5 m from the left end. Find the supporting forces by A and B.',
       r'對 B 取力矩：$R_A\times3.0=250\times1.5+500\times0.5$ (1M)；$R_A=%s$ N (1A)；$R_B=750-%s=%s$ N (1A)' % (sf(RA5, 3), sf(RA5, 3), sf(RB5, 3)),
       r'Moments about B: $R_A\times3.0=250\times1.5+500\times0.5$ (1M); $R_A=%s$ N (1A); $R_B=750-%s=%s$ N (1A)' % (sf(RA5, 3), sf(RA5, 3), sf(RB5, 3)), '1M+1A+1A'),
     P(2, 3, r'工人繼續向右行。求他最多可以走到 B 右方多遠而木板不會翻倒。', r'The worker continues to walk to the right. Find how far to the right of B he can go without the plank tipping.',
       r'將要翻倒時 $R_A=0$：$250\times1.5=500d$ (1M)；$d=%s$ m (1A)' % sf(d5, 2),
       r'On the point of tipping $R_A=0$: $250\times1.5=500d$ (1M); $d=%s$ m (1A)' % sf(d5, 2), '1M+1A'),
     P(1, 2, r'工人能否安全站在木板右端？試加以解釋。', r'Can the worker stand safely at the right end of the plank? Explain.',
       r'不能；右端在 B 右方 1.0 m，大於 0.75 m，木板會繞 B 翻倒 (1)',
       r'No; the right end is 1.0 m to the right of B, which is more than 0.75 m, so the plank tips about B (1)', '1')],
    fig=hbeam(0, 5 * K, sups=[(1 * K, 'A'), (4 * K, 'B')],
              dims=[(0, 1 * K, '1.0 m', -1.0), (4 * K, 5 * K, '1.0 m', -1.0), (0, 5 * K, '5.0 m', -1.6)])))

# two-SQ6 中：汽車過磅
Ff6, Fr6, Lw6, Wp6, xp6 = 6.5e3, 5.5e3, 2.6, 900, 1.6
W6 = Ff6 + Fr6
xg6 = Fr6 * Lw6 / W6
Ff6n = (W6 * (Lw6 - xg6) + Wp6 * (Lw6 - xp6)) / Lw6
Fr6n = W6 + Wp6 - Ff6n
Q.append(sq(2, T,
    r'一輛汽車的前輪和後輪分別停在兩個磅上，汽車保持水平，前軸與後軸相距 2.6 m。兩個磅的讀數如下表所示。',
    r'A car is parked level with its front wheels on one weighing scale and its rear wheels on another. The front and rear axles are 2.6 m apart. The readings of the two scales are shown in the table.',
    [P(1, 1, r'求汽車的重量。', r'Find the weight of the car.',
       r'$6.5\times10^3+5.5\times10^3=1.2\times10^4$ N (1A)', r'$6.5\times10^3+5.5\times10^3=1.2\times10^4$ N (1A)', '1A'),
     P(2, 3, r'求汽車重心在前軸後方多遠。', r'Find how far behind the front axle the centre of gravity of the car is.',
       r'對前軸取力矩：$5.5\times10^3\times2.6=1.2\times10^4\times x$ (1M)；$x=%s$ m (1A)' % sf(xg6, 3),
       r'Moments about the front axle: $5.5\times10^3\times2.6=1.2\times10^4\times x$ (1M); $x=%s$ m (1A)' % sf(xg6, 3), '1M+1A'),
     P(3, 4, r'一名重 900 N 的乘客坐進車內，他的重心在前軸後方 1.6 m。求兩個磅的新讀數。', r'A passenger of weight 900 N sits in the car with his centre of gravity 1.6 m behind the front axle. Find the new readings of the two scales.',
       r'對後軸取力矩：$F\times2.6=1.2\times10^4\times%s+900\times1.0$ (1M)；前磅 $F=%s\times10^3$ N (1A)；後磅 $=1.29\times10^4-F=%s\times10^3$ N (1A)' % (sf(Lw6 - xg6, 3), sf(Ff6n / 1e3, 3), sf(Fr6n / 1e3, 3)),
       r'Moments about the rear axle: $F\times2.6=1.2\times10^4\times%s+900\times1.0$ (1M); front scale $F=%s\times10^3$ N (1A); rear scale $=1.29\times10^4-F=%s\times10^3$ N (1A)' % (sf(Lw6 - xg6, 3), sf(Ff6n / 1e3, 3), sf(Fr6n / 1e3, 3)), '1M+1A+1A')],
    fig_zh=table([('磅', ['前輪', '後輪']), ('讀數 / N', [r'$6.5\times10^3$', r'$5.5\times10^3$'])], 2.2, 2.4),
    fig_en=table([('Scale', ['front', 'rear']), ('Reading / N', [r'$6.5\times10^3$', r'$5.5\times10^3$'])], 2.2, 2.6)))

# two-SQ7 中：書架
L7, W7, xP7, xQ7, Wb7 = 1.5, 60, 0.30, 1.20, 50
RQ7 = (W7 * (L7 / 2 - xP7) - Wb7 * xP7) / (xQ7 - xP7)
RP7 = W7 + Wb7 - RQ7
Wmax7 = W7 * (L7 / 2 - xP7) / xP7
k7 = 4.0
Q.append(sq(2, T,
    r'一塊長 1.5 m、重 60 N 的均勻木板放在兩個支架 P 和 Q 上作為書架，P 離左端 0.30 m，Q 離左端 1.20 m。一疊重 50 N 的書放在木板的左端，如圖所示。',
    r'A uniform plank of length 1.5 m and weight 60 N rests on two brackets P and Q to form a shelf; P is 0.30 m and Q is 1.20 m from the left end. A pile of books of weight 50 N is placed at the left end of the plank, as shown.',
    [P(3, 4, r'求 P 和 Q 對木板的支持力。', r'Find the supporting forces on the plank by P and Q.',
       r'對 P 取力矩：$R_Q\times0.90+50\times0.30=60\times0.45$ (1M)；$R_Q=%s$ N (1A)；$R_P=110-%s=%s$ N (1A)' % (sf(RQ7, 3), sf(RQ7, 3), sf(RP7, 3)),
       r'Moments about P: $R_Q\times0.90+50\times0.30=60\times0.45$ (1M); $R_Q=%s$ N (1A); $R_P=110-%s=%s$ N (1A)' % (sf(RQ7, 3), sf(RQ7, 3), sf(RP7, 3)), '1M+1A+1A'),
     P(2, 3, r'在左端可放的書最重是多少，木板才不會翻倒？', r'What is the greatest weight of books that can be placed at the left end without the plank tipping?',
       r'將要繞 P 翻倒時 $R_Q=0$：$W\times0.30=60\times0.45$ (1M)；$W=%s$ N (1A)' % sf(Wmax7, 2),
       r'On the point of tipping about P, $R_Q=0$: $W\times0.30=60\times0.45$ (1M); $W=%s$ N (1A)' % sf(Wmax7, 2), '1M+1A'),
     P(1, 2, r'解釋為何木板會繞 P 而不是繞 Q 翻倒。', r'Explain why the plank would tip about P rather than about Q.',
       r'書在 P 的左方（支架外側），書的力矩令木板繞 P 逆時針轉，Q 端向上翹離支架 (1)',
       r'The books are to the left of P (outside the brackets), so their moment turns the plank anticlockwise about P and the end at Q lifts off its bracket (1)', '1')],
    fig=hbeam(0, L7 * k7, sups=[(xP7 * k7, 'P'), (xQ7 * k7, 'Q')], loads=[(0.12, '50 N', 0.9)],
              dims=[(0, xP7 * k7, '0.30 m', -1.0, 'L'), (0, xQ7 * k7, '1.20 m', -1.6), (0, L7 * k7, '1.5 m', -2.2)])))

# two-SQ8 中：吊船
L8, w8a, x8a, w8b, x8b, Tmax8 = 6.0, 700, 1.5, 800, 4.0, 1000
TR8 = (w8a * x8a + w8b * x8b) / L8
TL8 = w8a + w8b - TR8
# T_L = (700*4.5 + 800*(6-x))/6 <= 1000
x8min = (w8a * (L8 - x8a) + w8b * L8 - Tmax8 * L8) / w8b
k8 = 1.0
Q.append(sq(2, T,
    r'一個長 6.0 m 的輕吊船平台由兩端的豎直鋼纜 X 和 Y 吊起，保持水平。兩名工人站在平台上：重 700 N 的工人離 X 端 1.5 m，重 800 N 的工人離 X 端 4.0 m，如圖所示。',
    r'A light gondola platform of length 6.0 m is held horizontal by vertical cables X and Y at its ends. Two workers stand on it: a worker of weight 700 N is 1.5 m from end X, and a worker of weight 800 N is 4.0 m from end X, as shown.',
    [P(3, 4, r'求鋼纜 X 和 Y 的張力。', r'Find the tensions in cables X and Y.',
       r'對 X 取力矩：$T_Y\times6.0=700\times1.5+800\times4.0$ (1M)；$T_Y=%s$ N (1A)；$T_X=1500-%s=%s$ N (1A)' % (sf(TR8, 3), sf(TR8, 3), sf(TL8, 3)),
       r'Moments about X: $T_Y\times6.0=700\times1.5+800\times4.0$ (1M); $T_Y=%s$ N (1A); $T_X=1500-%s=%s$ N (1A)' % (sf(TR8, 3), sf(TR8, 3), sf(TL8, 3)), '1M+1A+1A'),
     P(3, 4, r'每條鋼纜最多可承受 1000 N 的張力。重 700 N 的工人留在原位，重 800 N 的工人向 X 端行。求他最近可以走到離 X 端多遠。', r'Each cable can withstand a tension of at most 1000 N. The 700 N worker stays where he is while the 800 N worker walks towards end X. Find the shortest distance from end X that he can reach.',
       r'設他離 X 端 $x$。對 Y 取力矩：$T_X\times6.0=700\times4.5+800(6.0-x)$ (1M)；令 $T_X=1000$ N (1M)；$x=%s$ m (1A)' % sf(x8min, 3),
       r'Let his distance from X be $x$. Moments about Y: $T_X\times6.0=700\times4.5+800(6.0-x)$ (1M); set $T_X=1000$ N (1M); $x=%s$ m (1A)' % sf(x8min, 3), '1M+1M+1A')],
    fig=hbeam(0, 6, ups=[(0, 'X', 0.9), (6, 'Y', 0.9)], loads=[(1.5, '700 N', 0.9), (4.0, '800 N', 0.9)],
              dims=[(0, 1.5, '1.5 m', -0.6), (0, 4.0, '4.0 m', -1.2), (0, 6.0, '6.0 m', -1.8)])))

# two-SQ9 難：箱子壓住一端，小孩站另一端
L9, W9, xA9, xB9, Wb9, Wc9 = 4.0, 300, 0.8, 2.8, 200, 400
mB = Wb9 * xB9 + W9 * (xB9 - L9 / 2)   # 對 B 逆時針（向左）力矩
RA9 = mB / (xB9 - xA9)
RB9 = Wb9 + W9 - RA9
arm_c = L9 - xB9
RA9b = (mB - Wc9 * arm_c) / (xB9 - xA9)
RB9b = Wb9 + W9 + Wc9 - RA9b
Wcmax = mB / arm_c
Q.append(sq(3, T,
    r'一塊長 4.0 m、重 300 N 的均勻木板水平放在兩個支架 A 和 B 上，A 離左端 0.80 m，B 離左端 2.8 m。一個重 200 N 的箱子放在木板左端，如圖所示。',
    r'A uniform plank of length 4.0 m and weight 300 N rests horizontally on supports A and B; A is 0.80 m and B is 2.8 m from the left end. A box of weight 200 N is placed at the left end of the plank, as shown.',
    [P(2, 3, r'求 A 和 B 對木板的支持力。', r'Find the supporting forces on the plank by A and B.',
       r'對 B 取力矩：$R_A\times2.0=200\times2.8+300\times0.8$ (1M)；$R_A=%s$ N，$R_B=%s$ N (1A)' % (sf(RA9, 3), sf(RB9, 3)),
       r'Moments about B: $R_A\times2.0=200\times2.8+300\times0.8$ (1M); $R_A=%s$ N, $R_B=%s$ N (1A)' % (sf(RA9, 3), sf(RB9, 3)), '1M+1A'),
     P(2, 3, r'一名重 400 N 的小孩站在木板右端。求 A 和 B 的新支持力。', r'A child of weight 400 N stands at the right end of the plank. Find the new supporting forces by A and B.',
       r'$R_A\times2.0+400\times1.2=800$ (1M)；$R_A=%s$ N，$R_B=%s$ N (1A)' % (sf(RA9b, 3), sf(RB9b, 3)),
       r'$R_A\times2.0+400\times1.2=800$ (1M); $R_A=%s$ N, $R_B=%s$ N (1A)' % (sf(RA9b, 3), sf(RB9b, 3)), '1M+1A'),
     P(2, 3, r'求站在右端而木板不會翻倒的小孩的最大重量。', r'Find the greatest weight of a child who can stand at the right end without the plank tipping.',
       r'將要繞 B 翻倒時 $R_A=0$：$W\times1.2=800$ (1M)；$W=%s$ N (1A)' % sf(Wcmax, 3),
       r'On the point of tipping about B, $R_A=0$: $W\times1.2=800$ (1M); $W=%s$ N (1A)' % sf(Wcmax, 3), '1M+1A'),
     P(1, 2, r'解釋為何左端的箱子令較重的小孩也可以站在右端。', r'Explain why the box at the left end allows a heavier child to stand at the right end.',
       r'箱子對 B 產生逆時針力矩，抵消小孩對 B 的順時針力矩，所以小孩要更重才會令木板翻倒 (1)',
       r'The box produces an anticlockwise moment about B which opposes the clockwise moment of the child about B, so a heavier child is needed to tip the plank (1)', '1')],
    fig=hbeam(0, 4 * K, sups=[(0.8 * K, 'A'), (2.8 * K, 'B')], loads=[(0.15, '200 N', 0.9)],
              dims=[(0, 0.8 * K, '0.80 m', -1.0, 'L'), (0, 2.8 * K, '2.8 m', -1.6), (0, 4 * K, '4.0 m', -2.2)])))
assert abs(RA9 - 400) < 1e-9 and abs(RA9b - 160) < 1e-9

# two-SQ10 難：由數據求砝碼及米尺重量
B1, x1t, B2, x2t = 1.4, 0.20, 2.6, 0.80
w10 = (B2 - B1) / (x2t - x1t)
Wr10 = 2 * (B1 - w10 * x1t)
B30 = Wr10 / 2 + w10 * 0.30
A30 = Wr10 + w10 - B30
Q.append(sq(3, T,
    r'一把均勻米尺用兩個豎直的彈簧秤 A 和 B 吊起，A 繫於 0 cm 刻度，B 繫於 100 cm 刻度，米尺保持水平。一個砝碼掛在米尺上離 0 cm 刻度 $x$ 處。下表是兩個 $x$ 值下 B 的讀數。',
    r'A uniform metre rule is held horizontal by two vertical spring balances A and B, attached at the 0 cm and 100 cm marks respectively. A weight is hung on the rule at a distance $x$ from the 0 cm mark. The table shows the reading of B for two values of $x$.',
    [P(1, 2, r'解釋為何 A 和 B 的讀數之和不受 $x$ 影響。', r'Explain why the sum of the readings of A and B does not depend on $x$.',
       r'米尺平衡，合力為零，兩讀數之和等於米尺和砝碼的總重量，與砝碼位置無關 (1)',
       r'The rule is in equilibrium, so the net force is zero and the sum of the readings equals the total weight of rule and weight, whatever the position (1)', '1'),
     P(4, 5, r'求砝碼的重量 $w$ 及米尺的重量 $W$。', r'Find the weight $w$ of the hung weight and the weight $W$ of the rule.',
       r'對 0 cm 刻度取力矩：$B\times1.00=W\times0.50+wx$ (1M)；$1.4=0.50W+0.20w$，$2.6=0.50W+0.80w$ (1M)；$w=%s$ N (1A)；$W=%s$ N (1A)' % (sf(w10, 2), sf(Wr10, 2)),
       r'Moments about the 0 cm mark: $B\times1.00=W\times0.50+wx$ (1M); $1.4=0.50W+0.20w$, $2.6=0.50W+0.80w$ (1M); $w=%s$ N (1A); $W=%s$ N (1A)' % (sf(w10, 2), sf(Wr10, 2)), '1M+1M+1A+1A'),
     P(1, 2, r'預測 $x=30$ cm 時 A 的讀數。', r'Predict the reading of A when $x=30$ cm.',
       r'$B=1.0+2.0\times0.30=%s$ N，$A=4.0-%s=%s$ N (1A)' % (sf(B30, 2), sf(B30, 2), sf(A30, 2)),
       r'$B=1.0+2.0\times0.30=%s$ N, $A=4.0-%s=%s$ N (1A)' % (sf(B30, 2), sf(B30, 2), sf(A30, 2)), '1A')],
    fig_zh=table([('$x$ / cm', ['20', '80']), ('B 的讀數 / N', ['1.4', '2.6'])], 1.6, 2.8),
    fig_en=table([('$x$ / cm', ['20', '80']), ('Reading of B / N', ['1.4', '2.6'])], 1.6, 3.2)))
assert abs(w10 - 2.0) < 1e-9 and abs(Wr10 - 2.0) < 1e-9

# ---------------- two：S ----------------
RB_ = 80 * 0.40 / 1.6
Q.append(s(1, T, 3, 3,
    r'一枝長 1.6 m 的輕桿兩端放在支架 A 和 B 上，保持水平。一個重 80 N 的物體放在離 A 0.40 m 處。求 A 和 B 對桿的支持力。',
    r'A light rod of length 1.6 m rests horizontally on supports A and B at its ends. An object of weight 80 N is placed 0.40 m from A. Find the supporting forces on the rod by A and B.',
    r'對 A 取力矩：$R_B\times1.6=80\times0.40$ (1M)；$R_B=%s$ N (1A)；$R_A=80-%s=%s$ N (1A)' % (sf(RB_, 2), sf(RB_, 2), sf(80 - RB_, 2)),
    r'Moments about A: $R_B\times1.6=80\times0.40$ (1M); $R_B=%s$ N (1A); $R_A=80-%s=%s$ N (1A)' % (sf(RB_, 2), sf(RB_, 2), sf(80 - RB_, 2))))

RL_ = (90 * 1.0 + 30 * 1.5) / 2.0
Q.append(s(1, T, 3, 3,
    r'一條長 2.0 m、重 90 N 的均勻樑兩端由支架承托，保持水平。一盞重 30 N 的燈掛在離左端 0.50 m 處。求左右兩個支架對樑的支持力。',
    r'A uniform beam of length 2.0 m and weight 90 N is supported horizontally at both ends. A lamp of weight 30 N hangs 0.50 m from the left end. Find the supporting forces on the beam by the left and right supports.',
    r'對右端取力矩：$R_L\times2.0=90\times1.0+30\times1.5$ (1M)；$R_L=%s$ N (1A)；$R_R=120-%s=%s$ N (1A)' % (sf(RL_, 3), sf(RL_, 3), sf(120 - RL_, 3)),
    r'Moments about the right end: $R_L\times2.0=90\times1.0+30\times1.5$ (1M); $R_L=%s$ N (1A); $R_R=120-%s=%s$ N (1A)' % (sf(RL_, 3), sf(RL_, 3), sf(120 - RL_, 3))))

Fh_ = 650 * 1.3 / 2.2
Q.append(s(2, T, 2, 3,
    r'兩名救護員用一副長 2.2 m 的輕擔架抬起一名重 650 N 的傷者，兩人分別在擔架兩端施加豎直向上的力。傷者的重心離頭端 0.90 m。求頭端救護員施加的力。',
    r'Two paramedics carry a patient of weight 650 N on a light stretcher of length 2.2 m, each applying a vertical upward force at one end. The centre of gravity of the patient is 0.90 m from the head end. Find the force applied by the paramedic at the head end.',
    r'對腳端取力矩：$F\times2.2=650\times(2.2-0.90)$ (1M)；$F=%s$ N (1A)' % sf(Fh_, 3),
    r'Moments about the foot end: $F\times2.2=650\times(2.2-0.90)$ (1M); $F=%s$ N (1A)' % sf(Fh_, 3)))

Q.append(s(2, T, 3, 3,
    r'一輛重 $8.0\times10^4$ N 的貨車停在水平路面上，前軸與後軸相距 4.0 m，重心在前軸後方 1.5 m。求前軸和後軸各承受的支持力。',
    r'A lorry of weight $8.0\times10^4$ N is parked on level ground. Its front and rear axles are 4.0 m apart and its centre of gravity is 1.5 m behind the front axle. Find the supporting force on each axle.',
    r'對前軸取力矩：$R_r\times4.0=8.0\times10^4\times1.5$ (1M)；$R_r=3.0\times10^4$ N (1A)；$R_f=8.0\times10^4-3.0\times10^4=5.0\times10^4$ N (1A)',
    r'Moments about the front axle: $R_r\times4.0=8.0\times10^4\times1.5$ (1M); $R_r=3.0\times10^4$ N (1A); $R_f=8.0\times10^4-3.0\times10^4=5.0\times10^4$ N (1A)'))

x_s5 = 500 * 2.5 / 800
Q.append(s(2, T, 3, 4,
    r'一塊輕木板放在相距 2.5 m 的支架 A 和 B 上。一個重物放在 A 與 B 之間後，A 的支持力是 300 N，B 的支持力是 500 N。求重物的重量及它離 A 的距離。',
    r'A light plank rests on supports A and B, which are 2.5 m apart. After a load is placed between A and B, the supporting forces are 300 N at A and 500 N at B. Find the weight of the load and its distance from A.',
    r'$W=300+500=800$ N (1A)；對 A 取力矩：$500\times2.5=800x$ (1M)；$x=%s$ m (1A)' % sf(x_s5, 3),
    r'$W=300+500=800$ N (1A); moments about A: $500\times2.5=800x$ (1M); $x=%s$ m (1A)' % sf(x_s5, 3)))

Q.append(s(3, T, 2, 3,
    r'一塊長 3.0 m、重 150 N 的均勻木板水平放在兩個支架上，兩支架各離木板一端 0.50 m。一個重物放在木板的一端。要令木板不會翻倒，重物最重可以是多少？',
    r'A uniform plank of length 3.0 m and weight 150 N rests horizontally on two supports, each 0.50 m from one end of the plank. A load is placed at one end of the plank. What is the greatest weight of the load without the plank tipping?',
    r'將要繞較近的支架翻倒時，另一支架的支持力為零：$W\times0.50=150\times1.0$ (1M)；$W=%s$ N (1A)' % sf(150 * 1.0 / 0.5, 3),
    r'On the point of tipping about the nearer support, the other support exerts no force: $W\times0.50=150\times1.0$ (1M); $W=%s$ N (1A)' % sf(150 * 1.0 / 0.5, 3)))

d_s7 = 240 * 1.0 / 720
Q.append(s(3, T, 3, 4,
    r'一塊長 4.0 m、重 240 N 的均勻棚架木板放在兩個工作架上：一個在木板左端，另一個離左端 3.0 m。一名重 720 N 的油漆工人由左端沿木板向右行。他最多可以走到離木板右端多近而木板不會翻倒？',
    r'A uniform scaffold board of length 4.0 m and weight 240 N rests on two trestles: one at the left end and the other 3.0 m from the left end. A painter of weight 720 N walks from the left end along the board towards the right. How close to the right end can he get without the board tipping?',
    r'將要繞右邊工作架翻倒時，左邊支持力為零：$240\times1.0=720d$ (1M)；$d=%s$ m（在工作架右方）(1A)；離右端 $1.0-%s=%s$ m (1A)' % (sf(d_s7, 3), sf(d_s7, 3), sf(1.0 - d_s7, 3)),
    r'On the point of tipping about the right trestle, the left trestle exerts no force: $240\times1.0=720d$ (1M); $d=%s$ m beyond the trestle (1A); distance from the right end $=1.0-%s=%s$ m (1A)' % (sf(d_s7, 3), sf(d_s7, 3), sf(1.0 - d_s7, 3))))

# =====================================================================
# 斜桿、梯子與吊橋 slant：MC 17、SQ 10、S 7
# =====================================================================
T = 'slant'
DEG = r'$^\circ$'

# slant-MC1 易：地面對梯腳的合力方向
Q.append(mc(1, T,
    r'一把梯子斜靠在光滑的豎直牆上，梯腳放在粗糙的水平地面上，梯子保持靜止。地面對梯腳的合力（法向反作用力與摩擦力的合力）是甚麼方向？',
    r'A ladder leans against a smooth vertical wall with its foot on rough horizontal ground, and the ladder stays at rest. What is the direction of the resultant force on the foot of the ladder by the ground (the resultant of the normal reaction and the friction)?',
    ('斜向上，偏向牆的一方', 'upwards and inclined towards the wall'),
    [('豎直向上', 'vertically upwards'), ('水平，指向牆', 'horizontal, towards the wall'), ('斜向上，偏離牆的一方', 'upwards and inclined away from the wall')], 'D',
    r'地面的法向反作用力豎直向上；牆的力水平離開牆，所以地面的摩擦力要水平指向牆。兩者的合力斜向上並偏向牆。「豎直向上」漏了摩擦力；「水平，指向牆」漏了法向反作用力；「偏離牆」把摩擦力的方向弄錯。',
    r'The normal reaction from the ground is vertically upwards. The wall force is horizontal and away from the wall, so the friction from the ground must be horizontal and towards the wall. Their resultant points upwards and is inclined towards the wall. "Vertically upwards" ignores the friction; "horizontal, towards the wall" ignores the normal reaction; "away from the wall" takes the wrong direction for the friction.'))

# slant-MC2 易：斜桿重量的力矩
M2 = 60 * 1.0 * cosd(30)
Q.append(mc(1, T,
    r'一枝長 2.0 m、重 60 N 的均勻桿 OP 的下端 O 以鉸鏈連接地面，桿與水平成 30' + DEG + r'，如圖所示。桿的重量對 O 的力矩是多少？',
    r'A uniform rod OP of length 2.0 m and weight 60 N is hinged to the ground at its lower end O and makes an angle of 30' + DEG + r' with the horizontal, as shown. What is the moment of the weight of the rod about O?',
    NM(M2), ['60.0 N m', '30.0 N m', NM(60 * 2.0 * cosd(30))], 'A',
    r'重量作用於中點，離 O 1.0 m；重量豎直向下，力臂是水平距離 $1.0\cos30^\circ$ m。力矩 $=60\times1.0\cos30^\circ=%s$ N m。60.0 N m 用了沿桿的距離；30.0 N m 誤用 $\sin30^\circ$；104 N m 把重量放在桿端。' % sf(M2, 3),
    r'The weight acts at the midpoint, 1.0 m from O. It is vertical, so the moment arm is the horizontal distance $1.0\cos30^\circ$ m. Moment $=60\times1.0\cos30^\circ=%s$ N m. 60.0 N m uses the distance along the rod; 30.0 N m uses $\sin30^\circ$; 104 N m puts the weight at the end of the rod.' % sf(M2, 3),
    fig=pole('zh', 3.6, 30, '30' + DEG, forces=[(0.5, -90, 1.0, '60 N', 'right')], Llab='2.0 m').replace(r'\node[below,inner sep=4pt] at (0,0) {O};', r'\node[below,inner sep=4pt] at (0,0) {O};\node[above right,inner sep=2pt] at (%.3f,%.3f) {P};' % (3.6 * cosd(30), 3.6 * sind(30)))))

# slant-MC3 易：繩對鉸鏈的力矩
M3 = 200 * 1.5 * sind(30)
Q.append(mc(1, T,
    r'一枝長 1.5 m 的水平輕桿一端以鉸鏈 H 連接牆壁，另一端由一條繩拉着，繩與桿成 30' + DEG + r'，如圖所示。繩的張力是 200 N。張力對 H 的力矩是多少？',
    r'A light horizontal rod of length 1.5 m is hinged to a wall at H, and its other end is held by a rope making an angle of 30' + DEG + r' with the rod, as shown. The tension in the rope is 200 N. What is the moment of the tension about H?',
    NM(M3), [NM(200 * 1.5 * cosd(30)), '300 N m', '75.0 N m'], 'C',
    r'由 H 至繩的垂直距離是 $1.5\sin30^\circ=0.75$ m，力矩 $=200\times0.75=%s$ N m。260 N m 誤用 $\cos30^\circ$；300 N m 用了沿桿的距離；75.0 N m 把力臂再減半。' % sf(M3, 3),
    r'The perpendicular distance from H to the rope is $1.5\sin30^\circ=0.75$ m, so the moment $=200\times0.75=%s$ N m. 260 N m uses $\cos30^\circ$; 300 N m uses the distance along the rod; 75.0 N m halves the moment arm again.' % sf(M3, 3),
    **figs(signrod, 3.6, 30, Llab='1.5 m', alab='30' + DEG, dims=[(0, 3.6, '1.5 m', -0.6)])))

# slant-MC4 易：招牌掛在輕桿末端（判斷題）
Q.append(mc(1, T,
    r'一個招牌掛在一枝水平輕桿的末端，桿的另一端以鉸鏈連接牆壁，桿的末端由一條斜繩拉向牆上一點，桿保持平衡。下列哪些敘述正確？\par (1) 繩的張力大於招牌的重量。\par (2) 鉸鏈對桿的力的水平分量指離牆。\par (3) 繩的張力的豎直分量大於招牌的重量。',
    r'A sign hangs from the end of a light horizontal rod. The other end of the rod is hinged to a wall, and the end of the rod is held by an inclined rope tied to a point on the wall. The rod is in equilibrium. Which of the following statements are correct?\par (1) The tension in the rope is greater than the weight of the sign.\par (2) The horizontal component of the force on the rod by the hinge points away from the wall.\par (3) The vertical component of the tension in the rope is greater than the weight of the sign.',
    st('12'), [st('1'), st('2'), st('123')], 'B',
    r'設繩與桿成 $\theta$、桿長 $L$。對鉸鏈取力矩：$TL\sin\theta=WL$，所以 $T\sin\theta=W$，即張力的豎直分量等於招牌的重量，(3) 錯；而 $T=\dfrac{W}{\sin\theta}>W$，(1) 正確。繩的水平分量把桿拉向牆，所以鉸鏈的水平分力指離牆，(2) 正確。',
    r'Let the rope make $\theta$ with the rod of length $L$. Moments about the hinge: $TL\sin\theta=WL$, so $T\sin\theta=W$: the vertical component of the tension equals the weight, so (3) is wrong; and $T=\dfrac{W}{\sin\theta}>W$, so (1) is correct. The horizontal component of the rope pulls the rod towards the wall, so the horizontal hinge force points away from the wall: (2) is correct.'))

# slant-MC5 易：防止梯子滑動的力
Q.append(mc(1, T,
    r'一把均勻梯子斜靠在光滑的豎直牆上，梯腳放在粗糙的水平地面上，梯子保持靜止。哪一個力阻止梯腳向外滑動？',
    r'A uniform ladder leans against a smooth vertical wall with its foot on rough horizontal ground, and the ladder stays at rest. Which force prevents the foot of the ladder from sliding outwards?',
    ('地面對梯腳的摩擦力', 'the friction on the foot by the ground'),
    [('地面對梯腳的法向反作用力', 'the normal reaction on the foot by the ground'), ('牆對梯子的法向反作用力', 'the normal reaction on the ladder by the wall'),
     ('梯子的重量', 'the weight of the ladder')], 'A',
    r'牆的力水平向外推梯子頂端；要令水平合力為零，地面要對梯腳施加一個指向牆的摩擦力。法向反作用力及重量都是豎直的，不能平衡水平方向的力。',
    r'The wall pushes the top of the ladder horizontally outwards. For zero horizontal net force, the ground must exert friction on the foot towards the wall. The normal reaction from the ground and the weight are vertical and cannot balance a horizontal force.'))

# slant-MC6 中：牆的反作用力
R6 = 210 / (2 * math.tan(56 * D2R))
R6_swap = 210 * math.tan(56 * D2R) / 2       # sin 與 cos 對調
R6_top = 210 / math.tan(56 * D2R)            # 重量放在梯頂
Q.append(mc(2, T,
    r'一把長 4.5 m、重 210 N 的均勻梯子斜靠在光滑的豎直牆上，梯子與地面成 56' + DEG + r'，如圖所示。牆對梯子的力是多少？',
    r'A uniform ladder of length 4.5 m and weight 210 N leans against a smooth vertical wall, making an angle of 56' + DEG + r' with the ground, as shown. What is the force on the ladder by the wall?',
    sf(R6, 3) + ' N', [sf(R6_swap, 3) + ' N', '105 N', sf(R6_top, 3) + ' N'], 'C',
    r'對梯腳取力矩：$R\times4.5\sin56^\circ=210\times2.25\cos56^\circ$，$R=%s$ N。%s N 把 sin 與 cos 對調；105 N 沒有用力矩，只把重量減半；%s N 把重量放在梯子頂端。' % (sf(R6, 3), sf(R6_swap, 3), sf(R6_top, 3)),
    r'Moments about the foot: $R\times4.5\sin56^\circ=210\times2.25\cos56^\circ$, $R=%s$ N. %s N swaps sin and cos; 105 N just halves the weight without using moments; %s N puts the weight at the top of the ladder.' % (sf(R6, 3), sf(R6_swap, 3), sf(R6_top, 3)),
    **figs(ladder, 4.0, 56, '4.5 m', '56' + DEG)))

# slant-MC7 中：地面的摩擦力及法向力
f7 = 250 / (2 * math.tan(70 * D2R))
Q.append(mc(2, T,
    r'一把長 5.0 m、重 250 N 的均勻梯子斜靠在光滑的豎直牆上，梯子與地面成 70' + DEG + r'。地面對梯腳的摩擦力和法向反作用力分別是多少？',
    r'A uniform ladder of length 5.0 m and weight 250 N leans against a smooth vertical wall, making an angle of 70' + DEG + r' with the ground. What are the friction and the normal reaction on the foot of the ladder by the ground?',
    ('摩擦力 %s N，法向力 250 N' % sf(f7, 3), 'friction %s N, normal reaction 250 N' % sf(f7, 3)),
    [('摩擦力 125 N，法向力 250 N', 'friction 125 N, normal reaction 250 N'),
     ('摩擦力 %s N，法向力 250 N' % sf(250 / math.tan(70 * D2R), 3), 'friction %s N, normal reaction 250 N' % sf(250 / math.tan(70 * D2R), 3)),
     ('摩擦力 %s N，法向力 %s N' % (sf(f7, 3), sf(250 - f7, 3)), 'friction %s N, normal reaction %s N' % (sf(f7, 3), sf(250 - f7, 3)))], 'A',
    r'對梯腳取力矩：$R\times5.0\sin70^\circ=250\times2.5\cos70^\circ$，$R=%s$ N。水平方向平衡：摩擦力 $=R=%s$ N；豎直方向平衡：法向力 $=250$ N（牆光滑，不提供豎直力）。125 N 沒有用力矩，只把重量減半；%s N 把重量放在梯子頂端；法向力 %s N 誤把重量減去摩擦力。' % (sf(f7, 3), sf(f7, 3), sf(250 / math.tan(70 * D2R), 3), sf(250 - f7, 3)),
    r'Moments about the foot: $R\times5.0\sin70^\circ=250\times2.5\cos70^\circ$, $R=%s$ N. Horizontal balance: friction $=R=%s$ N; vertical balance: normal reaction $=250$ N (the smooth wall gives no vertical force). 125 N just halves the weight without using moments; %s N puts the weight at the top of the ladder; a normal reaction of %s N wrongly subtracts the friction from the weight.' % (sf(f7, 3), sf(f7, 3), sf(250 / math.tan(70 * D2R), 3), sf(250 - f7, 3))))

# slant-MC8 中：梯子受力（判斷題）
Q.append(mc(2, T,
    r'一把重 $W$ 的均勻梯子斜靠在光滑的豎直牆上，梯腳放在粗糙的水平地面上，梯上沒有人，梯子保持靜止。下列哪些敘述正確？\par (1) 地面對梯腳的摩擦力與牆對梯子的力大小相等。\par (2) 地面對梯腳的法向反作用力等於 $W$。\par (3) 地面對梯腳的摩擦力為零。',
    r'A uniform ladder of weight $W$ leans against a smooth vertical wall with its foot on rough horizontal ground. There is nobody on the ladder and it stays at rest. Which of the following statements are correct?\par (1) The friction on the foot by the ground is equal in magnitude to the force on the ladder by the wall.\par (2) The normal reaction on the foot by the ground equals $W$.\par (3) The friction on the foot by the ground is zero.',
    st('12'), [st('1'), st('13'), st('123')], 'D',
    r'水平方向合力為零：摩擦力與牆的力大小相等，(1) 正確。光滑的牆不提供豎直力，豎直方向合力為零：法向反作用力 $=W$，(2) 正確。對梯腳取力矩：$R\times L\sin\theta=W\times\frac{L}{2}\cos\theta$，$R=\dfrac{W}{2\tan\theta}$，不為零，所以摩擦力（$=R$）也不為零，(3) 錯。',
    r'Zero horizontal net force: the friction equals the wall force in magnitude, so (1) is correct. The smooth wall gives no vertical force, so for zero vertical net force the normal reaction $=W$: (2) is correct. Moments about the foot: $R\times L\sin\theta=W\times\frac{L}{2}\cos\theta$, $R=\dfrac{W}{2\tan\theta}$, which is not zero, so the friction ($=R$) is not zero either: (3) is wrong.'))

# slant-MC9 中：吊橋，鏈與橋垂直
T9 = 6.0e3 * 4 * cosd(30) / 8
Q.append(mc(2, T,
    r'一條長 8.0 m、重 $6.0\times10^3$ N 的均勻吊橋可繞下端的鉸鏈 O 轉動。吊橋末端繫有一條鏈，鏈與橋垂直。吊橋與水平成 30' + DEG + r' 時保持靜止，如圖所示。鏈的張力是多少？',
    r'A uniform drawbridge of length 8.0 m and weight $6.0\times10^3$ N can turn about a hinge O at its lower end. A chain is attached to the far end, perpendicular to the bridge. The bridge is held at rest at 30' + DEG + r' to the horizontal, as shown. What is the tension in the chain?',
    r'$%s\times10^3$ N' % sf(T9 / 1e3, 3), [r'$3.00\times10^3$ N', r'$1.50\times10^3$ N', r'$5.20\times10^3$ N'], 'B',
    r'鏈與橋垂直，力臂 = 8.0 m；重量的力臂 $=4.0\cos30^\circ$ m。$T\times8.0=6.0\times10^3\times4.0\cos30^\circ$，$T=%s\times10^3$ N。$3.00\times10^3$ N 沒有乘 $\cos30^\circ$；$1.50\times10^3$ N 誤用 $\sin30^\circ$；$5.20\times10^3$ N 把重量放在橋端。' % sf(T9 / 1e3, 3),
    r'The chain is perpendicular to the bridge, so its moment arm is 8.0 m; the moment arm of the weight is $4.0\cos30^\circ$ m. $T\times8.0=6.0\times10^3\times4.0\cos30^\circ$, $T=%s\times10^3$ N. $3.00\times10^3$ N omits $\cos30^\circ$; $1.50\times10^3$ N uses $\sin30^\circ$; $5.20\times10^3$ N puts the weight at the far end.' % sf(T9 / 1e3, 3),
    fig=pole('zh', 4.0, 30, '30' + DEG, forces=[(1.0, 120, 1.3, '$T$', 'above'), (0.5, -90, 1.0, r'$6.0\times10^3$ N', 'right')], Llab='8.0 m')))

# slant-MC10 中：燈掛在桿端
T10 = 50 / sind(40)
Q.append(mc(2, T,
    r'一枝水平輕桿一端以鉸鏈 H 連接牆壁，另一端由一條繩拉向牆，繩與桿成 40' + DEG + r'。一盞重 50 N 的燈掛在桿的末端，如圖所示。繩的張力是多少？',
    r'A light horizontal rod is hinged to a wall at H, and its other end is held by a rope tied to the wall, making an angle of 40' + DEG + r' with the rod. A lamp of weight 50 N hangs from the end of the rod, as shown. What is the tension in the rope?',
    sf(T10, 3) + ' N', [sf(50 / cosd(40), 3) + ' N', sf(50 * sind(40), 3) + ' N', sf(50 / math.tan(40 * D2R), 3) + ' N'], 'D',
    r'設桿長 $L$，對 H 取力矩：$T\times L\sin40^\circ=50\times L$，$T=\dfrac{50}{\sin40^\circ}=%s$ N（桿長抵消）。65.3 N 誤用 $\cos40^\circ$；32.1 N 把 50 乘以 $\sin40^\circ$；59.6 N 是鉸鏈的水平分力。' % sf(T10, 3),
    r'Let the rod length be $L$. Moments about H: $T\times L\sin40^\circ=50\times L$, $T=\dfrac{50}{\sin40^\circ}=%s$ N (the length cancels). 65.3 N uses $\cos40^\circ$; 32.1 N multiplies 50 by $\sin40^\circ$; 59.6 N is the horizontal component of the hinge force.' % sf(T10, 3),
    **figs(signrod, 3.4, 40, hangs=[(3.4, '50 N')], alab='40' + DEG)))

# slant-MC11 中：均勻桿＋掛物
T11 = (40 * 0.6 + 30 * 0.8) / (1.2 * sind(35))
Q.append(mc(2, T,
    r'一枝長 1.2 m、重 40 N 的均勻桿一端以鉸鏈 H 連接牆壁，另一端由一條繩拉向牆，繩與桿成 35' + DEG + r'，桿保持水平。一個重 30 N 的物體掛在離 H 0.80 m 處，如圖所示。繩的張力是多少？',
    r'A uniform rod of length 1.2 m and weight 40 N is hinged to a wall at H. Its other end is held by a rope tied to the wall, making an angle of 35' + DEG + r' with the rod, and the rod is horizontal. An object of weight 30 N hangs 0.80 m from H, as shown. What is the tension in the rope?',
    sf(T11, 3) + ' N', [sf(48 / (1.2 * cosd(35)), 3) + ' N', sf(24 / (1.2 * sind(35)), 3) + ' N', '40.0 N'], 'A',
    r'對 H 取力矩：$T\times1.2\sin35^\circ=40\times0.60+30\times0.80=48$ N m，$T=%s$ N。48.8 N 誤用 $\cos35^\circ$；34.9 N 漏了桿的重量；40.0 N 把 48 除以 1.2，沒有用垂直距離。' % sf(T11, 3),
    r'Moments about H: $T\times1.2\sin35^\circ=40\times0.60+30\times0.80=48$ N m, $T=%s$ N. 48.8 N uses $\cos35^\circ$; 34.9 N omits the weight of the rod; 40.0 N divides 48 by 1.2 without using the perpendicular distance.' % sf(T11, 3),
    **figs(signrod, 4.2, 35, hangs=[(4.2 * 0.8 / 1.2, '30 N')], alab='35' + DEG, dims=[(0, 2.8, '0.80 m', -1.6), (0, 4.2, '1.2 m', -2.2)])))

# slant-MC12 中：鉸鏈的水平分力
H12 = 120 * cosd(30)
Q.append(mc(2, T,
    r'一枝水平輕桿一端以鉸鏈連接牆壁，另一端由一條與桿成 30' + DEG + r' 的繩拉向牆，桿上掛有重物，保持平衡。繩的張力是 120 N。鉸鏈對桿的力的水平分量是多少？',
    r'A light horizontal rod is hinged to a wall at one end, and its other end is held by a rope tied to the wall at 30' + DEG + r' to the rod. A load hangs from the rod and the rod is in equilibrium. The tension in the rope is 120 N. What is the horizontal component of the force on the rod by the hinge?',
    sf(H12, 3) + ' N', ['60.0 N', '120 N', '0 N'], 'C',
    r'水平方向合力為零：鉸鏈的水平分力與繩張力的水平分量大小相等、方向相反，$=120\cos30^\circ=%s$ N（指離牆）。60.0 N 是繩張力的豎直分量；120 N 把整個張力當作水平；0 N 忽略了繩的水平分量。' % sf(H12, 3),
    r'Zero horizontal net force: the horizontal hinge force balances the horizontal component of the tension, $120\cos30^\circ=%s$ N (away from the wall). 60.0 N is the vertical component of the tension; 120 N treats the whole tension as horizontal; 0 N ignores the horizontal component of the rope.' % sf(H12, 3)))

# slant-MC13 中：水平力頂住斜桿
P13 = 150 * 1.5 * cosd(60) / (3.0 * sind(60))
Q.append(mc(2, T,
    r'一枝長 3.0 m、重 150 N 的均勻桿下端 O 以鉸鏈連接地面，桿與水平成 60' + DEG + r'。一個水平力 $P$ 作用於桿的頂端，令桿保持靜止，如圖所示。$P$ 的大小是多少？',
    r'A uniform pole of length 3.0 m and weight 150 N is hinged to the ground at its lower end O and makes an angle of 60' + DEG + r' with the horizontal. A horizontal force $P$ acts at the top of the pole and keeps it at rest, as shown. What is the magnitude of $P$?',
    sf(P13, 3) + ' N', [sf(75 * math.tan(60 * D2R), 3) + ' N', '75.0 N', sf(150 / math.tan(60 * D2R), 3) + ' N'], 'B',
    r'對 O 取力矩：$P\times3.0\sin60^\circ=150\times1.5\cos60^\circ$，$P=%s$ N。130 N 把 sin 與 cos 對調；75.0 N 沒有考慮角度；86.6 N 把重量放在桿的頂端。' % sf(P13, 3),
    r'Moments about O: $P\times3.0\sin60^\circ=150\times1.5\cos60^\circ$, $P=%s$ N. 130 N swaps sin and cos; 75.0 N ignores the angle; 86.6 N puts the weight at the top of the pole.' % sf(P13, 3),
    fig=pole('zh', 3.6, 60, '60' + DEG, forces=[(1.0, 180, 1.2, '$P$', 'above'), (0.5, -90, 0.6, '150 N', 'right')])))

# slant-MC14 難：工人最多爬多高
x14s = (250 * 7.0 * sind(64) - 280 * 3.5 * cosd(64)) / (750 * cosd(64))
x14_noW = 250 * 7.0 * sind(64) / (750 * cosd(64))          # 漏了梯子的重量
x14_top = (250 * 7.0 * sind(64) - 280 * 7.0 * cosd(64)) / (750 * cosd(64))   # 把梯子重量放在梯頂
x14_hor = x14s * cosd(64)                                  # 水平距離
Q.append(mc(3, T,
    r'一把長 7.0 m、重 280 N 的均勻梯子斜靠在光滑的豎直牆上，與地面成 64' + DEG + r'。地面對梯腳的摩擦力最大只可以是 250 N。一名重 750 N 的工人沿梯子向上爬，他最多可以沿梯子爬多遠而梯子不會滑動？',
    r'A uniform ladder of length 7.0 m and weight 280 N leans against a smooth vertical wall at 64' + DEG + r' to the ground. The friction on the foot by the ground can be at most 250 N. A worker of weight 750 N climbs up the ladder. How far along the ladder can he climb without the ladder slipping?',
    sf(x14s, 3) + ' m', [sf(x14_noW, 3) + ' m', sf(x14_hor, 3) + ' m', sf(x14_top, 3) + ' m'], 'C',
    r'將要滑動時牆的力 $R=$ 摩擦力 $=250$ N。對梯腳取力矩：$250\times7.0\sin64^\circ=280\times3.5\cos64^\circ+750\,x\cos64^\circ$，$x=\dfrac{250\times7.0\sin64^\circ-280\times3.5\cos64^\circ}{750\cos64^\circ}=%s$ m。%s m 漏了梯子的重量；%s m 是工人離梯腳的水平距離 $x\cos64^\circ$，不是沿梯子的距離；%s m 把梯子的重量放在梯頂（力臂誤用 $7.0\cos64^\circ$）。' % (sf(x14s, 3), sf(x14_noW, 3), sf(x14_hor, 3), sf(x14_top, 3)),
    r'On the point of slipping, wall force $R=$ friction $=250$ N. Moments about the foot: $250\times7.0\sin64^\circ=280\times3.5\cos64^\circ+750\,x\cos64^\circ$, so $x=\dfrac{250\times7.0\sin64^\circ-280\times3.5\cos64^\circ}{750\cos64^\circ}=%s$ m. %s m omits the ladder’s weight; %s m is the horizontal distance $x\cos64^\circ$ of the worker from the foot, not the distance along the ladder; %s m puts the ladder’s weight at the top (moment arm $7.0\cos64^\circ$).' % (sf(x14s, 3), sf(x14_noW, 3), sf(x14_hor, 3), sf(x14_top, 3)),
    **figs(ladder, 4.2, 64, '7.0 m', '64' + DEG)))

# slant-MC15 難：繩固定點移高（判斷題）
Q.append(mc(3, T,
    r'一枝水平輕桿一端以鉸鏈連接牆壁，一個重物掛在桿的末端，末端由一條斜繩拉向牆上一點。現把繩在牆上的固定點移高（換用較長的繩），桿仍然水平。下列哪些敘述正確？\par (1) 繩的張力減少。\par (2) 鉸鏈對桿的力的水平分量減少。\par (3) 繩的張力對鉸鏈的力矩增加。',
    r'A light horizontal rod is hinged to a wall at one end. A load hangs from its other end, which is held by an inclined rope tied to a point on the wall. The tie point on the wall is moved higher (a longer rope is used) and the rod stays horizontal. Which of the following statements are correct?\par (1) The tension in the rope decreases.\par (2) The horizontal component of the force on the rod by the hinge decreases.\par (3) The moment of the tension about the hinge increases.',
    st('12'), [st('123'), st('1'), st('23')], 'A',
    r'設繩與桿成 $\theta$：$TL\sin\theta=WL$，$T=\dfrac{W}{\sin\theta}$，$\theta$ 增大，$T$ 減少，(1) 正確。鉸鏈水平分力 $=T\cos\theta=\dfrac{W}{\tan\theta}$，減少，(2) 正確。張力的力矩一定等於 $WL$，不變，(3) 錯。',
    r'Let the rope make $\theta$ with the rod: $TL\sin\theta=WL$, $T=\dfrac{W}{\sin\theta}$, which decreases as $\theta$ increases: (1) correct. Horizontal hinge force $=T\cos\theta=\dfrac{W}{\tan\theta}$, which decreases: (2) correct. The moment of the tension always equals $WL$, which is unchanged: (3) wrong.'))

# slant-MC16 難：鏈最大張力 → 吊橋最小角度
th16 = math.degrees(math.atan(8.0e3 / (2 * 6.0e3)))
Q.append(mc(3, T,
    r'一條長 10 m、重 $8.0\times10^3$ N 的均勻吊橋下端以鉸鏈 O 連接地面。橋的頂端以一條水平的鏈連接到後方的塔，如圖所示。鏈最多可承受 $6.0\times10^3$ N 的張力。吊橋與水平所成的角最小可以是多少？',
    r'A uniform drawbridge of length 10 m and weight $8.0\times10^3$ N is hinged to the ground at its lower end O. Its top end is connected to a tower behind it by a horizontal chain, as shown. The chain can withstand a tension of at most $6.0\times10^3$ N. What is the smallest angle the bridge can make with the horizontal?',
    sf(th16, 3) + DEG, [sf(math.degrees(math.atan(8 / 6)), 3) + DEG, sf(math.degrees(math.asin(8 / 12)), 3) + DEG, sf(math.degrees(math.acos(8 / 12)), 3) + DEG], 'D',
    r'對 O 取力矩：$T\times10\sin\theta=8.0\times10^3\times5\cos\theta$，$T=\dfrac{8.0\times10^3}{2\tan\theta}$。角越小 $T$ 越大；令 $T=6.0\times10^3$ N：$\tan\theta=\dfrac{8.0}{12}$，$\theta=%s^\circ$。53.1$^\circ$ 漏了重量在中點的 $\frac{1}{2}$；41.8$^\circ$ 及 48.2$^\circ$ 誤用 sin 或 cos。' % sf(th16, 3),
    r'Moments about O: $T\times10\sin\theta=8.0\times10^3\times5\cos\theta$, so $T=\dfrac{8.0\times10^3}{2\tan\theta}$. The smaller the angle, the larger $T$; set $T=6.0\times10^3$ N: $\tan\theta=\dfrac{8.0}{12}$, $\theta=%s^\circ$. 53.1$^\circ$ omits the factor $\frac{1}{2}$ (weight at the midpoint); 41.8$^\circ$ and 48.2$^\circ$ use sin or cos wrongly.' % sf(th16, 3),
    **figs(pole, 3.6, 40, r'$\theta$', forces=[(0.5, -90, 1.0, r'$8.0\times10^3$ N', 'right')], rope='h', ropeword='chain', wallword='tower')))

# slant-MC17 難：由摩擦力逆向求梯子重量
W17 = 2 * 84 * math.tan(50 * D2R)
Q.append(mc(2, T,
    r'一把均勻梯子斜靠在光滑的豎直牆上，與地面成 50' + DEG + r'。地面對梯腳的摩擦力是 84 N。梯子的重量是多少？',
    r'A uniform ladder leans against a smooth vertical wall at 50' + DEG + r' to the ground. The friction on the foot by the ground is 84 N. What is the weight of the ladder?',
    sf(W17, 3) + ' N', [sf(2 * 84 / math.tan(50 * D2R), 3) + ' N', '168 N', sf(84 * math.tan(50 * D2R), 3) + ' N'], 'B',
    r'摩擦力 = 牆的力 $R$。設梯長 $L$，對梯腳取力矩：$84\times L\sin50^\circ=W\times\frac{L}{2}\cos50^\circ$，$W=2\times84\tan50^\circ=%s$ N。141 N 把 tan 倒轉；168 N 漏了角度；100 N 漏了 2（以為重量作用於梯頂）。' % sf(W17, 3),
    r'Friction = wall force $R$. Let the length be $L$; moments about the foot: $84\times L\sin50^\circ=W\times\frac{L}{2}\cos50^\circ$, $W=2\times84\tan50^\circ=%s$ N. 141 N inverts tan; 168 N ignores the angle; 100 N omits the factor 2 (weight taken at the top).' % sf(W17, 3)))


def tower_bridge(L, ang=0):
    """吊橋 OB 長 4（代表 12 m），鉸鏈 O 在塔腳；鏈由 B 連到塔上 C（OC = OB）。"""
    s = PIC
    s += r'\filldraw[fill=gray!20,draw=black,thick] (-1.0,0) rectangle (0,4.6);'
    s += r'\node[rotate=90] at (-0.5,2.3) {%s};' % W[L]['tower']
    s += ground(-1.3, 0, 0)
    bx, by = 4 * cosd(ang), 4 * sind(ang)
    s += r'\filldraw[fill=gray!15,draw=black,thick] (0,-0.08) -- (%.3f,%.3f) -- (%.3f,%.3f) -- (0,0.08) -- cycle;' % (bx, by - 0.08, bx, by + 0.08)
    s += r'\draw[thick,dashed] (0,0) -- (4.6,0);' if ang else ''
    s += r'\draw[thick] (%.3f,%.3f) -- (0,4) node[midway,above right,inner sep=2pt] {%s};' % (bx, by + 0.08, W[L]['chain'])
    s += r'\fill (0,4) circle (1.8pt); \node[above left,inner sep=2pt] at (0,4) {C};'
    s += r'\draw[thick,fill=white] (0,0) circle (0.09); \node[below left,inner sep=3pt] at (0,0) {O};'
    s += r'\node[below right,inner sep=2pt] at (%.3f,%.3f) {B};' % (bx, by)
    s += r'\draw[gray] (4.0,-0.15) -- (4.0,-0.6);'
    s += dimh(0, 4.0, -0.45, '12 m')
    s += dimv(-1.3, 0, 4.0, '12 m', 'left')
    s += angarc(4.0, 0.08, 135, 180, 0.7, '45' + DEG, 1.05)
    return s + END


# ---------------- slant：SQ ----------------
R1 = 300 * 2.5 * cosd(65) / (5.0 * sind(65))
Q.append(sq(1, T,
    r'一把長 5.0 m、重 300 N 的均勻梯子斜靠在光滑的豎直牆上，梯腳放在粗糙的水平地面上，梯子與地面成 65' + DEG + r'，如圖所示。',
    r'A uniform ladder of length 5.0 m and weight 300 N leans against a smooth vertical wall with its foot on rough horizontal ground. The ladder makes an angle of 65' + DEG + r' with the ground, as shown.',
    [P(2, 3, r'寫出作用於梯子的四個力及各力的方向。', r'Name the four forces acting on the ladder and state the direction of each.',
       r'重量，豎直向下（作用於中點）；牆的法向反作用力，水平離開牆；地面的法向反作用力，豎直向上；地面的摩擦力，水平指向牆。（全對 2 分，答對兩至三個 1 分）',
       r'Weight, vertically downwards (at the midpoint); normal reaction from the wall, horizontal and away from the wall; normal reaction from the ground, vertically upwards; friction from the ground, horizontal towards the wall. (All correct 2; two or three correct 1)', '2'),
     P(2, 3, r'求牆對梯子的力。', r'Find the force on the ladder by the wall.',
       r'對梯腳取力矩：$R\times5.0\sin65^\circ=300\times2.5\cos65^\circ$ (1M)；$R=%s$ N (1A)' % sf(R1, 3),
       r'Moments about the foot: $R\times5.0\sin65^\circ=300\times2.5\cos65^\circ$ (1M); $R=%s$ N (1A)' % sf(R1, 3), '1M+1A'),
     P(2, 2, r'求地面對梯腳的摩擦力和法向反作用力。', r'Find the friction and the normal reaction on the foot of the ladder by the ground.',
       r'摩擦力 $=%s$ N（指向牆）(1A)；法向反作用力 $=300$ N (1A)' % sf(R1, 3),
       r'Friction $=%s$ N (towards the wall) (1A); normal reaction $=300$ N (1A)' % sf(R1, 3), '1A+1A')],
    **figs(ladder, 4.0, 65, '5.0 m', '65' + DEG)))

T2 = 80 * 0.9 / (1.2 * sind(30))
Q.append(sq(1, T,
    r'一枝長 1.2 m 的水平輕桿一端以鉸鏈 H 連接牆壁，另一端由一條繩拉向牆，繩與桿成 30' + DEG + r'。一個重 80 N 的招牌掛在離 H 0.90 m 處，如圖所示。',
    r'A light horizontal rod of length 1.2 m is hinged to a wall at H. Its other end is held by a rope tied to the wall, making an angle of 30' + DEG + r' with the rod. A sign of weight 80 N hangs 0.90 m from H, as shown.',
    [P(1, 2, r'求招牌的重量對 H 的力矩。', r'Find the moment of the weight of the sign about H.',
       r'$80\times0.90=72$ N m (1A)', r'$80\times0.90=72$ N m (1A)', '1A'),
     P(2, 3, r'求繩的張力。', r'Find the tension in the rope.',
       r'$T\times1.2\sin30^\circ=72$ (1M)；$T=%s$ N (1A)' % sf(T2, 3), r'$T\times1.2\sin30^\circ=72$ (1M); $T=%s$ N (1A)' % sf(T2, 3), '1M+1A'),
     P(1, 2, r'解釋為何把繩固定在牆上較高的位置，可以減少繩的張力。', r'Explain why tying the rope higher up on the wall reduces the tension in the rope.',
       r'繩與桿的夾角增大，由 H 至繩的垂直距離（力臂）增大，要產生相同的力矩所需的張力較小 (1)',
       r'The angle between rope and rod increases, so the perpendicular distance from H to the rope (moment arm) increases and a smaller tension gives the same moment (1)', '1')],
    **figs(signrod, 4.0, 30, hangs=[(3.0, '80 N')], alab='30' + DEG, dims=[(0, 3.0, '0.90 m', -1.6), (0, 4.0, '1.2 m', -2.2)])))

a3 = 1.2 * cosd(55)
b3 = 2.4 * sind(55)
T3 = 90 * a3 / b3
Q.append(sq(1, T,
    r'一枝長 2.4 m、重 90 N 的均勻桿下端 O 以鉸鏈連接地面，桿的頂端以一條水平繩連接牆壁，桿與水平成 55' + DEG + r'，如圖所示。',
    r'A uniform pole of length 2.4 m and weight 90 N is hinged to the ground at its lower end O. Its top is tied to a wall by a horizontal rope, and the pole makes an angle of 55' + DEG + r' with the horizontal, as shown.',
    [P(1, 2, r'求由 O 至桿重量的作用線的垂直距離。', r'Find the perpendicular distance from O to the line of action of the weight of the pole.',
       r'$1.2\cos55^\circ=%s$ m (1A)' % sf(a3, 3), r'$1.2\cos55^\circ=%s$ m (1A)' % sf(a3, 3), '1A'),
     P(1, 2, r'求由 O 至繩的垂直距離。', r'Find the perpendicular distance from O to the rope.',
       r'$2.4\sin55^\circ=%s$ m (1A)' % sf(b3, 3), r'$2.4\sin55^\circ=%s$ m (1A)' % sf(b3, 3), '1A'),
     P(2, 3, r'求繩的張力。', r'Find the tension in the rope.',
       r'$T\times2.4\sin55^\circ=90\times1.2\cos55^\circ$ (1M)；$T=%s$ N (1A)' % sf(T3, 3),
       r'$T\times2.4\sin55^\circ=90\times1.2\cos55^\circ$ (1M); $T=%s$ N (1A)' % sf(T3, 3), '1M+1A'),
     P(1, 2, r'若桿與水平的角增大（繩仍然水平），繩的張力會增加、減少還是不變？', r'If the angle between the pole and the horizontal is increased (the rope stays horizontal), will the tension increase, decrease or stay the same?',
       r'減少：重量的力臂減少，而繩的力臂增加 (1)', r'Decrease: the moment arm of the weight decreases while that of the rope increases (1)', '1')],
    **figs(pole, 3.4, 55, '55' + DEG, forces=[(0.5, -90, 0.5, '90 N', 'right')], Llab='2.4 m', rope='h', ropeword='rope')))

T4a = 9.0e3 * 6 / (12 * sind(45))
T4b = 9.0e3 * 6 * cosd(30) / (12 * sind(60))
Q.append(sq(2, T,
    r'一條長 12 m、重 $9.0\times10^3$ N 的均勻吊橋 OB 以鉸鏈 O 連接塔腳。一條鏈由橋端 B 連到塔上的 C 點，C 在 O 正上方 12 m。吊橋水平時，鏈與橋成 45' + DEG + r'，如圖所示。',
    r'A uniform drawbridge OB of length 12 m and weight $9.0\times10^3$ N is hinged at O at the foot of a tower. A chain connects the end B to point C on the tower, 12 m directly above O. When the bridge is horizontal, the chain makes an angle of 45' + DEG + r' with the bridge, as shown.',
    [P(2, 3, r'吊橋水平時，求鏈的張力。', r'Find the tension in the chain when the bridge is horizontal.',
       r'$T\times12\sin45^\circ=9.0\times10^3\times6$ (1M)；$T=%s\times10^3$ N (1A)' % sf(T4a / 1e3, 3),
       r'$T\times12\sin45^\circ=9.0\times10^3\times6$ (1M); $T=%s\times10^3$ N (1A)' % sf(T4a / 1e3, 3), '1M+1A'),
     P(3, 4, r'吊橋被慢慢拉起至與水平成 30' + DEG + r'。證明此時鏈與橋成 60' + DEG + r'，並求鏈的張力。', r'The bridge is slowly raised to 30' + DEG + r' above the horizontal. Show that the chain now makes 60' + DEG + r' with the bridge, and find the tension in the chain.',
       r'$\angle$BOC $=60^\circ$ 且 OB = OC，三角形 OBC 是等邊三角形，所以鏈與橋成 $60^\circ$ (1)；$T\times12\sin60^\circ=9.0\times10^3\times6\cos30^\circ$ (1M)；$T=%s\times10^3$ N (1A)' % sf(T4b / 1e3, 3),
       r'$\angle$BOC $=60^\circ$ and OB = OC, so triangle OBC is equilateral and the chain makes $60^\circ$ with the bridge (1); $T\times12\sin60^\circ=9.0\times10^3\times6\cos30^\circ$ (1M); $T=%s\times10^3$ N (1A)' % sf(T4b / 1e3, 3), '1+1M+1A'),
     P(1, 2, r'解釋為何吊橋升起時鏈的張力減少。', r'Explain why the tension in the chain decreases as the bridge is raised.',
       r'重量的力臂（水平距離）減少，而 O 至鏈的垂直距離增加，所以所需張力減少 (1)',
       r'The moment arm of the weight (horizontal distance) decreases while the perpendicular distance from O to the chain increases, so less tension is needed (1)', '1')],
    **figs(tower_bridge)))

num5 = (220 * 2.75 + 720 * 3.5) * cosd(58)
R5 = num5 / (5.5 * sind(58))
R5top = (220 * 2.75 + 720 * 5.5) * cosd(58) / (5.5 * sind(58))
Q.append(sq(2, T,
    r'一把長 5.5 m、重 220 N 的均勻梯子斜靠在光滑的豎直牆上，與地面成 58' + DEG + r'。一名重 720 N 的工人站在梯子上，離梯腳 3.5 m（沿梯子量度），如圖所示。',
    r'A uniform ladder of length 5.5 m and weight 220 N leans against a smooth vertical wall at 58' + DEG + r' to the ground. A worker of weight 720 N stands on the ladder 3.5 m from its foot (measured along the ladder), as shown.',
    [P(2, 3, r'求牆對梯子的力。', r'Find the force on the ladder by the wall.',
       r'對梯腳取力矩：$R\times5.5\sin58^\circ=220\times2.75\cos58^\circ+720\times3.5\cos58^\circ$ (1M)；$R=%s$ N (1A)' % sf(R5, 3),
       r'Moments about the foot: $R\times5.5\sin58^\circ=220\times2.75\cos58^\circ+720\times3.5\cos58^\circ$ (1M); $R=%s$ N (1A)' % sf(R5, 3), '1M+1A'),
     P(2, 2, r'求地面對梯腳的摩擦力和法向反作用力。', r'Find the friction and the normal reaction on the foot by the ground.',
       r'摩擦力 $=%s$ N (1A)；法向反作用力 $=220+720=940$ N (1A)' % sf(R5, 3),
       r'Friction $=%s$ N (1A); normal reaction $=220+720=940$ N (1A)' % sf(R5, 3), '1A+1A'),
     P(2, 3, r'地面對梯腳的摩擦力最大只可以是 450 N。工人能否安全爬到梯子頂端？試以計算支持你的答案。', r'The friction on the foot by the ground can be at most 450 N. Can the worker climb safely to the top of the ladder? Support your answer with a calculation.',
       r'工人在頂端時：$R\times5.5\sin58^\circ=(220\times2.75+720\times5.5)\cos58^\circ$，$R=%s$ N (1M)；大於 450 N，梯子會滑動，不能安全爬到頂端 (1A)' % sf(R5top, 3),
       r'With the worker at the top: $R\times5.5\sin58^\circ=(220\times2.75+720\times5.5)\cos58^\circ$, $R=%s$ N (1M); this exceeds 450 N, so the ladder would slip and he cannot climb safely to the top (1A)' % sf(R5top, 3), '1M+1A')],
    **figs(ladder, 4.2, 58, '', '58' + DEG, marks=[(3.5 / 5.5, '720 N', 'left=5pt')])))

T6 = (30 * 0.5 + 20 * 1.0) / sind(40)
H6 = T6 * cosd(40)
V6 = 50 - T6 * sind(40)
Q.append(sq(2, T,
    r'一枝長 1.0 m、重 30 N 的均勻桿一端以鉸鏈 H 連接牆壁，另一端由一條繩拉向牆，繩與桿成 40' + DEG + r'，桿保持水平。一個重 20 N 的物體掛在桿的末端，如圖所示。',
    r'A uniform rod of length 1.0 m and weight 30 N is hinged to a wall at H. Its other end is held by a rope tied to the wall at 40' + DEG + r' to the rod, and the rod is horizontal. An object of weight 20 N hangs from the end of the rod, as shown.',
    [P(2, 3, r'求繩的張力。', r'Find the tension in the rope.',
       r'對 H 取力矩：$T\times1.0\sin40^\circ=30\times0.50+20\times1.0$ (1M)；$T=%s$ N (1A)' % sf(T6, 3),
       r'Moments about H: $T\times1.0\sin40^\circ=30\times0.50+20\times1.0$ (1M); $T=%s$ N (1A)' % sf(T6, 3), '1M+1A'),
     P(3, 4, r'求鉸鏈對桿的力的水平分量和豎直分量，並寫出各自的方向。', r'Find the horizontal and vertical components of the force on the rod by the hinge, stating the direction of each.',
       r'水平：$T\cos40^\circ=%s$ N，指離牆 (1M+1A)；豎直：$50-T\sin40^\circ=%s$ N，向上 (1A)' % (sf(H6, 3), sf(V6, 3)),
       r'Horizontal: $T\cos40^\circ=%s$ N, away from the wall (1M+1A); vertical: $50-T\sin40^\circ=%s$ N, upwards (1A)' % (sf(H6, 3), sf(V6, 3)), '1M+1A+1A')],
    **figs(signrod, 4.0, 40, hangs=[(4.0, '20 N')], alab='40' + DEG, dims=[(0, 4.0, '1.0 m', -1.6)])))

F7 = 60 * 0.45 * cosd(40) / 0.90
F7v = 60 * 0.45 * cosd(40) / (0.90 * cosd(40))
Q.append(sq(2, T,
    r'一塊長 0.90 m、重 60 N 的均勻活板門以鉸鏈 O 連接地面。一名學生在門的邊緣施力，令門保持在與水平成 40' + DEG + r' 的位置，如圖所示。',
    r'A uniform trapdoor of length 0.90 m and weight 60 N is hinged to the floor at O. A student applies a force at its edge to hold the door at 40' + DEG + r' to the horizontal, as shown.',
    [P(2, 3, r'學生施加的力 $F$ 與門垂直。求 $F$。', r'The force $F$ applied by the student is perpendicular to the door. Find $F$.',
       r'$F\times0.90=60\times0.45\cos40^\circ$ (1M)；$F=%s$ N (1A)' % sf(F7, 3),
       r'$F\times0.90=60\times0.45\cos40^\circ$ (1M); $F=%s$ N (1A)' % sf(F7, 3), '1M+1A'),
     P(2, 3, r'若學生改為在門的邊緣施加一個豎直向上的力 $F^\prime$，求 $F^\prime$。', r'If the student instead applies a vertical upward force $F^\prime$ at the edge, find $F^\prime$.',
       r'$F^\prime\times0.90\cos40^\circ=60\times0.45\cos40^\circ$ (1M)；$F^\prime=%s$ N (1A)' % sf(F7v, 3),
       r'$F^\prime\times0.90\cos40^\circ=60\times0.45\cos40^\circ$ (1M); $F^\prime=%s$ N (1A)' % sf(F7v, 3), '1M+1A'),
     P(1, 2, r'解釋為何 $F$ 比 $F^\prime$ 小。', r'Explain why $F$ is smaller than $F^\prime$.',
       r'$F$ 與門垂直，它的力臂是整個門長 0.90 m，是邊緣施力時最大的力臂，所以所需的力最小 (1)',
       r'$F$ is perpendicular to the door, so its moment arm is the full length 0.90 m, the largest possible for a force at the edge; hence the force needed is smallest (1)', '1')],
    **figs(pole, 3.2, 40, '40' + DEG, forces=[(1.0, 130, 1.1, '$F$', 'above'), (0.5, -90, 0.45, '60 N', 'right')], Llab='0.90 m')))

T8 = 5.0e3 / math.tan(60 * D2R)
Q.append(sq(2, T,
    r'一部起重機的輕吊臂長 8.0 m，下端以鉸鏈 O 連接地面，吊臂與水平成 60' + DEG + r'。一個重 $5.0\times10^3$ N 的貨物掛在吊臂頂端，頂端以一條水平鋼纜連接桅杆，如圖所示。',
    r'A light jib of a crane is 8.0 m long and is hinged to the ground at its lower end O, making an angle of 60' + DEG + r' with the horizontal. A load of weight $5.0\times10^3$ N hangs from the top of the jib, and the top is connected to a mast by a horizontal cable, as shown.',
    [P(2, 3, r'求鋼纜的張力。', r'Find the tension in the cable.',
       r'$T\times8.0\sin60^\circ=5.0\times10^3\times8.0\cos60^\circ$ (1M)；$T=%s\times10^3$ N (1A)' % sf(T8 / 1e3, 3),
       r'$T\times8.0\sin60^\circ=5.0\times10^3\times8.0\cos60^\circ$ (1M); $T=%s\times10^3$ N (1A)' % sf(T8 / 1e3, 3), '1M+1A'),
     P(2, 3, r'求鉸鏈對吊臂的力的水平分量和豎直分量。', r'Find the horizontal and vertical components of the force on the jib by the hinge.',
       r'水平：$%s\times10^3$ N（指離桅杆）(1A)；豎直：$5.0\times10^3$ N（向上）(1A)' % sf(T8 / 1e3, 3),
       r'Horizontal: $%s\times10^3$ N (away from the mast) (1A); vertical: $5.0\times10^3$ N (upwards) (1A)' % sf(T8 / 1e3, 3), '1A+1A'),
     P(2, 3, r'吊臂降至與水平成 45' + DEG + r'（鋼纜仍然水平）。求鋼纜的新張力，並說明張力如何改變。', r'The jib is lowered to 45' + DEG + r' to the horizontal (the cable stays horizontal). Find the new tension in the cable and state how the tension changes.',
       r'$T=\dfrac{5.0\times10^3}{\tan45^\circ}=5.0\times10^3$ N (1A)；張力增加 (1)',
       r'$T=\dfrac{5.0\times10^3}{\tan45^\circ}=5.0\times10^3$ N (1A); the tension increases (1)', '1A+1')],
    **figs(pole, 3.6, 60, '60' + DEG, forces=[(1.0, -90, 1.0, r'$5.0\times10^3$ N', 'right')], Llab='8.0 m', rope='h', wallword='mast')))

th9 = math.degrees(math.atan(280 * 3.0 / (6.0 * 100)))
R9c = (280 * 3.0 + 600 * 6.0) * cosd(70) / (6.0 * sind(70))
assert sf(th9) == '54.5' and sf(R9c) == '269'
Q.append(sq(3, T,
    r'一把長 6.0 m、重 280 N 的均勻梯子斜靠在光滑的豎直牆上，梯子與地面成 $\theta$。地面對梯腳的摩擦力最大只可以是 100 N。',
    r'A uniform ladder of length 6.0 m and weight 280 N leans against a smooth vertical wall at an angle $\theta$ to the ground. The friction on the foot by the ground can be at most 100 N.',
    [P(2, 3, r'證明牆對梯子的力 $R=\dfrac{140}{\tan\theta}$ N。', r'Show that the force on the ladder by the wall is $R=\dfrac{140}{\tan\theta}$ N.',
       r'對梯腳取力矩：$R\times6.0\sin\theta=280\times3.0\cos\theta$ (1M)；$R=\dfrac{840\cos\theta}{6.0\sin\theta}=\dfrac{140}{\tan\theta}$ (1)',
       r'Moments about the foot: $R\times6.0\sin\theta=280\times3.0\cos\theta$ (1M); $R=\dfrac{840\cos\theta}{6.0\sin\theta}=\dfrac{140}{\tan\theta}$ (1)', '1M+1'),
     P(2, 3, r'求 $\theta$ 的最小值，令梯子不會滑動。', r'Find the smallest value of $\theta$ for which the ladder does not slip.',
       r'摩擦力 $=R\le100$：$\tan\theta\ge\dfrac{140}{100}$ (1M)；$\theta\ge%s^\circ$ (1A)' % sf(th9, 3),
       r'Friction $=R\le100$: $\tan\theta\ge\dfrac{140}{100}$ (1M); $\theta\ge%s^\circ$ (1A)' % sf(th9, 3), '1M+1A'),
     P(2, 3, r'梯子放在 $\theta=70^\circ$。一名重 600 N 的工人能否安全站在梯子頂端？試以計算支持你的答案。', r'The ladder is placed at $\theta=70^\circ$. Can a worker of weight 600 N stand safely at the top of the ladder? Support your answer with a calculation.',
       r'$R\times6.0\sin70^\circ=(280\times3.0+600\times6.0)\cos70^\circ$，$R=%s$ N (1M)；所需摩擦力大於 100 N，梯子會滑動，不安全 (1A)' % sf(R9c, 3),
       r'$R\times6.0\sin70^\circ=(280\times3.0+600\times6.0)\cos70^\circ$, $R=%s$ N (1M); the friction needed exceeds 100 N, so the ladder slips and it is not safe (1A)' % sf(R9c, 3), '1M+1A')]))

T10a = (200 * 1.5 + 300 * 1.0) / (3.0 * sind(30))
x10 = (700 * 3.0 * sind(30) - 200 * 1.5) / 300
H10 = 700 * cosd(30)
V10 = 500 - 700 * sind(30)
Q.append(sq(3, T,
    r'一條長 3.0 m、重 200 N 的均勻樑一端以鉸鏈 H 連接牆壁，另一端由一條繩拉向牆，繩與樑成 30' + DEG + r'，樑保持水平。一個重 300 N 的貨物放在樑上離 H $x$ 處，如圖所示。繩最多可承受 700 N 的張力。',
    r'A uniform beam of length 3.0 m and weight 200 N is hinged to a wall at H. Its other end is held by a rope tied to the wall at 30' + DEG + r' to the beam, and the beam is horizontal. A load of weight 300 N is placed on the beam at a distance $x$ from H, as shown. The rope can withstand a tension of at most 700 N.',
    [P(2, 3, r'當 $x=1.0$ m 時，求繩的張力。', r'Find the tension in the rope when $x=1.0$ m.',
       r'$T\times3.0\sin30^\circ=200\times1.5+300\times1.0$ (1M)；$T=%s$ N (1A)' % sf(T10a, 3),
       r'$T\times3.0\sin30^\circ=200\times1.5+300\times1.0$ (1M); $T=%s$ N (1A)' % sf(T10a, 3), '1M+1A'),
     P(2, 3, r'求 $x$ 的最大值，令繩不會斷。', r'Find the greatest value of $x$ for which the rope does not break.',
       r'$700\times3.0\sin30^\circ=200\times1.5+300x$ (1M)；$x=%s$ m (1A)' % sf(x10, 2),
       r'$700\times3.0\sin30^\circ=200\times1.5+300x$ (1M); $x=%s$ m (1A)' % sf(x10, 2), '1M+1A'),
     P(2, 3, r'在 (b) 的情況下，求鉸鏈對樑的力的水平分量和豎直分量。', r'In the situation of (b), find the horizontal and vertical components of the force on the beam by the hinge.',
       r'水平：$700\cos30^\circ=%s$ N（指離牆）(1A)；豎直：$500-700\sin30^\circ=%s$ N（向上）(1A)' % (sf(H10, 3), sf(V10, 3)),
       r'Horizontal: $700\cos30^\circ=%s$ N (away from the wall) (1A); vertical: $500-700\sin30^\circ=%s$ N (upwards) (1A)' % (sf(H10, 3), sf(V10, 3)), '1A+1A')],
    **figs(signrod, 4.5, 30, loads=[(1.8, '300 N', 0.9)], alab='30' + DEG, dims=[(0, 1.8, '$x$', -0.6), (0, 4.5, '3.0 m', -1.2)])))

# ---------------- slant：S ----------------
M_s1 = 100 * 1.0 * cosd(25)
Q.append(s(1, T, 2, 3,
    r'一塊長 2.0 m、重 100 N 的均勻木板下端以鉸鏈連接地面，木板與水平成 25' + DEG + r'。求木板的重量對鉸鏈的力矩。',
    r'A uniform plank of length 2.0 m and weight 100 N is hinged to the ground at its lower end and makes an angle of 25' + DEG + r' with the horizontal. Find the moment of the weight of the plank about the hinge.',
    r'力臂 $=1.0\cos25^\circ$ m (1M)；力矩 $=100\times1.0\cos25^\circ=%s$ N m (1A)' % sf(M_s1, 3),
    r'Moment arm $=1.0\cos25^\circ$ m (1M); moment $=100\times1.0\cos25^\circ=%s$ N m (1A)' % sf(M_s1, 3)))

M_s2 = 80 * 0.60 * sind(50)
Q.append(s(1, T, 3, 4,
    r'一枝長 0.60 m 的水平輕桿一端以鉸鏈連接牆壁，另一端由一條與桿成 50' + DEG + r' 的繩拉着，繩的張力是 80 N。求 (i) 張力對鉸鏈的力矩；(ii) 掛在桿末端的物體的重量。',
    r'A light horizontal rod of length 0.60 m is hinged to a wall at one end, and its other end is held by a rope at 50' + DEG + r' to the rod. The tension in the rope is 80 N. Find (i) the moment of the tension about the hinge; (ii) the weight of the object hanging from the end of the rod.',
    r'(i) $80\times0.60\sin50^\circ$ (1M) $=%s$ N m (1A)；(ii) $W\times0.60=%s$，$W=%s$ N (1A)' % (sf(M_s2, 3), sf(M_s2, 3), sf(M_s2 / 0.6, 3)),
    r'(i) $80\times0.60\sin50^\circ$ (1M) $=%s$ N m (1A); (ii) $W\times0.60=%s$, $W=%s$ N (1A)' % (sf(M_s2, 3), sf(M_s2, 3), sf(M_s2 / 0.6, 3))))

R_s3 = 180 * 1.8 * cosd(72) / (3.6 * sind(72))
Q.append(s(2, T, 2, 3,
    r'一把長 3.6 m、重 180 N 的均勻梯子斜靠在光滑的豎直牆上，與地面成 72' + DEG + r'。求牆對梯子的力。',
    r'A uniform ladder of length 3.6 m and weight 180 N leans against a smooth vertical wall at 72' + DEG + r' to the ground. Find the force on the ladder by the wall.',
    r'$R\times3.6\sin72^\circ=180\times1.8\cos72^\circ$ (1M)；$R=%s$ N (1A)' % sf(R_s3, 3),
    r'$R\times3.6\sin72^\circ=180\times1.8\cos72^\circ$ (1M); $R=%s$ N (1A)' % sf(R_s3, 3)))

T_s4 = 5.0e3 * 3.75 * cosd(35) / 7.5
Q.append(s(2, T, 2, 3,
    r'一條長 7.5 m、重 $5.0\times10^3$ N 的均勻吊橋下端以鉸鏈連接地面。橋端繫有一條與橋垂直的鏈，令吊橋保持在與水平成 35' + DEG + r' 的位置。求鏈的張力。',
    r'A uniform drawbridge of length 7.5 m and weight $5.0\times10^3$ N is hinged to the ground at its lower end. A chain attached to its far end, perpendicular to the bridge, holds the bridge at 35' + DEG + r' to the horizontal. Find the tension in the chain.',
    r'$T\times7.5=5.0\times10^3\times3.75\cos35^\circ$ (1M)；$T=%s\times10^3$ N (1A)' % sf(T_s4 / 1e3, 3),
    r'$T\times7.5=5.0\times10^3\times3.75\cos35^\circ$ (1M); $T=%s\times10^3$ N (1A)' % sf(T_s4 / 1e3, 3)))

T_s5 = 24 * 0.40 / (0.80 * sind(60))
Q.append(s(2, T, 2, 3,
    r'一枝長 0.80 m、重 24 N 的均勻桿一端以鉸鏈連接牆壁，另一端由一條與桿成 60' + DEG + r' 的繩拉向牆，桿保持水平。求繩的張力。',
    r'A uniform rod of length 0.80 m and weight 24 N is hinged to a wall at one end. Its other end is held by a rope tied to the wall at 60' + DEG + r' to the rod, and the rod is horizontal. Find the tension in the rope.',
    r'$T\times0.80\sin60^\circ=24\times0.40$ (1M)；$T=%s$ N (1A)' % sf(T_s5, 3),
    r'$T\times0.80\sin60^\circ=24\times0.40$ (1M); $T=%s$ N (1A)' % sf(T_s5, 3)))

x_s6 = (240 * 4.2 * sind(62) - 210 * 2.1 * cosd(62)) / (680 * cosd(62))
assert sf(x_s6) == '2.14'
Q.append(s(3, T, 3, 4,
    r'一把長 4.2 m、重 210 N 的均勻梯子斜靠在光滑的豎直牆上，與地面成 62' + DEG + r'。一名重 680 N 的工人站在梯子上時，牆對梯子的力是 240 N。求工人離梯腳多遠（沿梯子量度）。',
    r'A uniform ladder of length 4.2 m and weight 210 N leans against a smooth vertical wall at 62' + DEG + r' to the ground. When a worker of weight 680 N stands on the ladder, the force on the ladder by the wall is 240 N. Find the distance of the worker from the foot of the ladder (measured along the ladder).',
    r'對梯腳取力矩：$240\times4.2\sin62^\circ=210\times2.1\cos62^\circ+680x\cos62^\circ$ (1M)；$890=207+319x$ (1M)；$x=%s$ m (1A)' % sf(x_s6, 3),
    r'Moments about the foot: $240\times4.2\sin62^\circ=210\times2.1\cos62^\circ+680x\cos62^\circ$ (1M); $890=207+319x$ (1M); $x=%s$ m (1A)' % sf(x_s6, 3)))

th_s7 = math.degrees(math.atan(120 / (2 * 50)))
Q.append(s(3, T, 3, 4,
    r'一枝重 120 N 的均勻桿下端以鉸鏈連接地面，頂端以一條水平繩拉着，桿保持靜止。繩的張力是 50 N。求桿與水平所成的角。',
    r'A uniform pole of weight 120 N is hinged to the ground at its lower end, and its top is held by a horizontal rope so that the pole is at rest. The tension in the rope is 50 N. Find the angle between the pole and the horizontal.',
    r'設桿長 $L$、與水平成 $\theta$：$50\times L\sin\theta=120\times\frac{L}{2}\cos\theta$ (1M)；$\tan\theta=\dfrac{120}{2\times50}=1.2$ (1M)；$\theta=%s^\circ$ (1A)' % sf(th_s7, 3),
    r'Let the length be $L$ and the angle $\theta$: $50\times L\sin\theta=120\times\frac{L}{2}\cos\theta$ (1M); $\tan\theta=\dfrac{120}{2\times50}=1.2$ (1M); $\theta=%s^\circ$ (1A)' % sf(th_s7, 3)))


# ---------------- cg 圖件 ----------------
def incline_block(L, ang, bw, bh, wlab, hlab, show_g=True):
    """斜面上的長方體木塊（寬 bw、高 bh，cm 圖座標），斜面角 ang。"""
    s = PIC
    X = 5.0
    s += r'\draw[thick] (0,0) -- (%.3f,0) -- (%.3f,%.3f) -- cycle;' % (X, X, X * math.tan(ang * D2R))
    s += ground(-0.3, X + 0.3, 0)
    s += angarc(0, 0, 0, ang, 0.9, r'$\theta$', 1.2)
    x0 = 2.2
    s += r'\begin{scope}[rotate=%.2f]' % ang
    s += r'\filldraw[fill=gray!20,draw=black,thick] (%.3f,0) rectangle (%.3f,%.3f);' % (x0, x0 + bw, bh)
    s += r'\node[above,inner sep=3pt] at (%.3f,%.3f) {%s};' % (x0 + bw / 2, bh, wlab)
    s += r'\node[right,inner sep=3pt] at (%.3f,%.3f) {%s};' % (x0 + bw, bh * 0.6, hlab)
    s += r'\end{scope}'
    if show_g:
        gx, gy = x0 + bw / 2, bh / 2
        Gx, Gy = gx * cosd(ang) - gy * sind(ang), gx * sind(ang) + gy * cosd(ang)
        s += r'\fill (%.3f,%.3f) circle (1.8pt); \node[above left,inner sep=2pt] at (%.3f,%.3f) {G};' % (Gx, Gy, Gx, Gy)
    return s + END


def overhang(L, Lp, Lout, base='roof', k=1.2, extra='', Elab='E', loads=()):
    """平台／屋頂（在左），木板長 Lp m，伸出邊緣 Lout m。"""
    s = PIC
    xin = -(Lp - Lout) * k
    xout = Lout * k
    s += r'\filldraw[fill=gray!25,draw=black,thick] (%.3f,-1.2) rectangle (0,-0.08);' % (xin - 0.6)
    s += r'\node at (%.3f,-0.65) {%s};' % ((xin - 0.6) / 2, W[L][base])
    s += rod(xin, xout, 0, 0.16)
    s += r'\node[below right,inner sep=2pt] at (0,-0.08) {%s};' % Elab
    for x, lab, ln in loads:
        s += r'\draw[->,very thick] (%.3f,%.3f) -- (%.3f,0.08);' % (x * k, 0.08 + ln, x * k)
        s += r'\node[above,inner sep=2pt] at (%.3f,%.3f) {%s};' % (x * k, 0.08 + ln, lab)
    s += dimh(xin, 0, 0.9 if not loads else 1.7, '%s m' % sf(Lp - Lout, 2), 'above')
    s += dimh(0, xout, 0.9 if not loads else 1.7, '%s m' % sf(Lout, 2), 'above')
    return s + extra + END


def crate(L, k=2.5, h=1.2, w=0.6, yP=1.2, Plab='$P$'):
    s = PIC + ground(-1.8, w * k + 1.0, 0)
    s += r'\filldraw[fill=gray!15,draw=black,thick] (0,0) rectangle (%.3f,%.3f);' % (w * k, h * k)
    s += r'\node at (%.3f,%.3f) {%s};' % (w * k / 2, h * k * 0.75, W[L]['crate'])
    s += r'\fill (%.3f,%.3f) circle (1.8pt); \node[right,inner sep=2pt] at (%.3f,%.3f) {G};' % (w * k / 2, h * k / 2, w * k / 2, h * k / 2)
    s += r'\draw[->,very thick] (-1.3,%.3f) -- (0,%.3f) node[pos=0,left,inner sep=2pt] {%s};' % (yP * k, yP * k, Plab)
    s += r'\node[below right,inner sep=2pt] at (%.3f,0) {X};' % (w * k)
    s += dimh(0, w * k, -0.6, '%s m' % sf(w, 2))
    s += dimv(w * k + 0.5, 0, h * k, '%s m' % sf(h, 2))
    return s + END



# =====================================================================
# 重心與均勻桿 cg：MC 16、SQ 10、S 6
# =====================================================================
T = 'cg'
KR = 6.0  # 米尺圖：1 m = 6 cm

# cg-MC1 易
Q.append(mc(1, T,
    r'計算力矩時，一枝均勻桿的重量可以當作作用於哪一點？',
    r'When calculating moments, the weight of a uniform rod can be taken to act at which point?',
    ('桿的中點', 'the midpoint of the rod'),
    [('桿較接近支點的一端', 'the end of the rod nearer the pivot'), ('支點', 'the pivot'), ('桿的兩端，各佔一半', 'both ends of the rod, half at each')], 'B',
    r'均勻桿的質量平均分佈，重心在中點，整枝桿的重量可當作作用於中點。重心不一定在支點；把重量分在兩端並不等同於作用於中點的效果（例如支點不在中點時）。',
    r'A uniform rod has its mass evenly distributed, so its centre of gravity is at the midpoint and its whole weight can be taken to act there. The c.g. is not necessarily at the pivot.'))

# cg-MC2 易：米尺平衡求重量
W2 = 1.0 * 0.30 / 0.20
Q.append(mc(1, T,
    r'一把均勻米尺以 30 cm 刻度處的刀口承托。在 0 cm 刻度處掛上一個 1.0 N 的砝碼後，米尺剛好水平平衡，如圖所示。米尺的重量是多少？',
    r'A uniform metre rule is supported on a knife-edge at the 30 cm mark. When a 1.0 N weight is hung at the 0 cm mark, the rule just balances horizontally, as shown. What is the weight of the rule?',
    sf(W2, 2) + ' N', [sf(0.20 / 0.30, 2) + ' N', '1.0 N', '2.5 N'], 'D',
    r'米尺的重量作用於 50 cm 刻度，離刀口 0.20 m。$W\times0.20=1.0\times0.30$，$W=%s$ N。0.67 N 把比例倒轉；1.0 N 以為兩邊重量相等；2.5 N 誤用 0.50 m（重心至 0 cm）作力臂。' % sf(W2, 2),
    r'The weight of the rule acts at the 50 cm mark, 0.20 m from the knife-edge. $W\times0.20=1.0\times0.30$, $W=%s$ N. 0.67 N inverts the ratio; 1.0 N assumes equal weights; 2.5 N uses 0.50 m as the moment arm.' % sf(W2, 2),
    fig=hbeam(0, KR, sups=[(0.3 * KR, '')], labs=[(0, 0.1, '0 cm', 'above'), (KR, 0.1, '100 cm', 'above')],
              extra=hangbox(0.03, '1.0 N') + dimh(0, 0.3 * KR, -1.8, '30 cm'))))

# cg-MC3 易：穩定性（判斷題）
Q.append(mc(1, T,
    r'一個花瓶放在水平桌面上。下列哪些做法可以令花瓶較難被推倒？\par (1) 在瓶底放一些沙。\par (2) 把花瓶放在一塊傾斜的木板上。\par (3) 在瓶口插上一大束較重的花。',
    r'A vase stands on a horizontal table. Which of the following would make the vase harder to knock over?\par (1) Putting some sand at the bottom of the vase.\par (2) Placing the vase on an inclined board.\par (3) Putting a large, heavy bunch of flowers in the mouth of the vase.',
    st('1'), [st('12'), st('13'), st('123')], 'A',
    r'瓶底的沙令重心降低，花瓶要傾側較大角度，穿過重心的豎直線才會越出底面，所以較穩定，(1) 正確。放在斜板上時，豎直線已偏向底面較低的邊緣，再傾側較小的角度便會翻倒，(2) 錯。瓶口的重花令重心升高，較易推倒，(3) 錯。',
    r'Sand at the bottom lowers the c.g., so the vase must tilt further before the vertical line through the c.g. passes outside the base: (1) is correct. On an inclined board the vertical line is already shifted towards the lower edge of the base, so a smaller extra tilt makes it topple: (2) is wrong. Heavy flowers at the mouth raise the c.g., making it easier to knock over: (3) is wrong.'))

# cg-MC4 易：翻倒條件
Q.append(mc(1, T,
    r'一個物體放在水平面上並被慢慢推側。物體會在甚麼時候翻倒？',
    r'An object standing on a horizontal surface is slowly tilted. When will it topple over?',
    ('穿過重心的豎直線越出物體的底面', 'when the vertical line through its centre of gravity passes outside its base'),
    [('物體傾側超過 45' + DEG, 'when it is tilted by more than 45' + DEG),
     ('重心升到最高點之前', 'before its centre of gravity reaches its highest point'),
     ('物體的重量大於地面的支持力', 'when its weight becomes greater than the supporting force from the ground')], 'C',
    r'物體繞底面邊緣轉動。只要穿過重心的豎直線仍在底面之內，重量的力矩會令它轉回原位；豎直線越出底面後，重量的力矩令它繼續傾倒。翻倒的角度視乎物體形狀，不一定是 45$^\circ$。',
    r'The object turns about the edge of its base. While the vertical line through the c.g. is within the base, the moment of the weight turns it back; once the line passes outside the base, the moment of the weight makes it fall over. The angle depends on the shape, not necessarily 45$^\circ$.'))

# cg-MC5 易
F5 = 120 * 0.5 / 1.0
Q.append(mc(1, T,
    r'一塊長 3.0 m、重 120 N 的均勻木板以離左端 1.0 m 的支點承托。要令木板保持水平，需要在左端施加多大的豎直向下的力？',
    r'A uniform plank of length 3.0 m and weight 120 N is supported on a pivot 1.0 m from its left end. What vertical downward force must be applied at the left end to keep the plank horizontal?',
    sf(F5, 2) + ' N', ['120 N', '240 N', '40 N'], 'A',
    r'重量作用於中點，在支點右方 $1.5-1.0=0.5$ m。$F\times1.0=120\times0.5$，$F=%s$ N。120 N 漏了力臂；240 N 把力臂倒轉；40 N 誤把重量平均分成三份。' % sf(F5, 2),
    r'The weight acts at the midpoint, $1.5-1.0=0.5$ m to the right of the pivot. $F\times1.0=120\times0.5$, $F=%s$ N. 120 N ignores the moment arms; 240 N inverts them; 40 N wrongly divides the weight into three.' % sf(F5, 2)))

# cg-MC6 中：非均勻桿重心
xB6 = 12 * 1.5 / 30
Q.append(mc(2, T,
    r'一枝長 1.5 m、重 30 N 的非均勻桿 AB 平放在地上。要把 A 端剛好提起（B 端仍留在地上），需要一個 12 N 的豎直向上的力。桿的重心在哪裏？',
    r'A non-uniform rod AB of length 1.5 m and weight 30 N lies on the ground. A vertical upward force of 12 N is needed to just lift end A (with end B still on the ground). Where is the centre of gravity of the rod?',
    ('離 A %s m' % sf(1.5 - xB6, 2), '%s m from A' % sf(1.5 - xB6, 2)),
    [('離 A %s m' % sf(xB6, 2), '%s m from A' % sf(xB6, 2)), ('離 A 0.75 m', '0.75 m from A'), ('離 A 0.40 m', '0.40 m from A')], 'C',
    r'提起 A 時桿繞 B 轉動：$12\times1.5=30\times x$，$x=%s$ m（離 B），即離 A $%s$ m。0.60 m 是離 B 的距離；0.75 m 以為桿是均勻的；0.40 m 把力與重量的比當作距離。' % (sf(xB6, 2), sf(1.5 - xB6, 2)),
    r'When A is lifted the rod turns about B: $12\times1.5=30\times x$, $x=%s$ m from B, i.e. %s m from A. 0.60 m is the distance from B; 0.75 m assumes the rod is uniform; 0.40 m treats the force-to-weight ratio as a distance.' % (sf(xB6, 2), sf(1.5 - xB6, 2))))

# cg-MC7 中：斜面上木塊翻倒
th7 = math.degrees(math.atan(10 / 30))
Q.append(mc(2, T,
    r'一塊高 30 cm、底闊 10 cm 的均勻長方體木塊豎直放在一塊木板上。把木板的一端慢慢抬起，木塊不會滑動。木板與水平所成的角 $\theta$ 最大是多少時木塊仍不會翻倒？',
    r'A uniform rectangular block 30 cm tall with a base 10 cm wide stands upright on a board. One end of the board is slowly raised and the block does not slide. What is the largest angle $\theta$ between the board and the horizontal before the block topples?',
    sf(th7, 3) + DEG, [sf(90 - th7, 3) + DEG, sf(math.degrees(math.asin(1 / 3)), 3) + DEG, sf(90 - math.degrees(math.asin(1 / 3)), 3) + DEG], 'B',
    r'將要翻倒時，穿過重心的豎直線剛好穿過木塊下方的邊緣：$\tan\theta=\dfrac{10/2}{30/2}=\dfrac{1}{3}$，$\theta=%s^\circ$。71.6$^\circ$ 把高與闊對調；19.5$^\circ$ 及 70.5$^\circ$ 誤用 sin。' % sf(th7, 3),
    r'On the point of toppling, the vertical line through the c.g. passes through the lower edge of the block: $\tan\theta=\dfrac{10/2}{30/2}=\dfrac{1}{3}$, $\theta=%s^\circ$. 71.6$^\circ$ swaps height and width; 19.5$^\circ$ and 70.5$^\circ$ use sin wrongly.' % sf(th7, 3),
    **figs(incline_block, 18.4, 0.6, 1.8, '10 cm', '30 cm')))

# cg-MC8 中：桿伸出桌邊
Wm8 = 18 * 0.20 / 0.40
Q.append(mc(2, T,
    r'一枝長 1.2 m、重 18 N 的均勻桿平放在水平桌面上，其中 0.40 m 伸出桌邊。在伸出的一端最多可以掛多重的物體而桿不會翻倒？',
    r'A uniform rod of length 1.2 m and weight 18 N lies on a horizontal table with 0.40 m of it sticking out beyond the edge. What is the greatest weight that can hang from the end sticking out without the rod tipping?',
    sf(Wm8, 2) + ' N', [sf(18 * 0.6 / 0.4, 3) + ' N', '18 N', '6.0 N'], 'D',
    r'桿的重心離桌邊 $0.60-0.40=0.20$ m（在桌上）。將要繞桌邊翻倒：$W\times0.40=18\times0.20$，$W=%s$ N。27.0 N 誤用 0.60 m 作重量的力臂；18 N 以為兩邊重量相等；6.0 N 把力臂比例倒轉。' % sf(Wm8, 2),
    r'The c.g. of the rod is $0.60-0.40=0.20$ m from the edge (over the table). On the point of tipping about the edge: $W\times0.40=18\times0.20$, $W=%s$ N. 27.0 N uses 0.60 m as the moment arm of the weight; 18 N assumes equal weights; 6.0 N inverts the ratio of moment arms.' % sf(Wm8, 2),
    **figs(overhang, 1.2, 0.4, base='table', k=3.0, Elab='')))

# cg-MC9 中：兩枝桿接成一枝
x9c = (20 * 0.5 + 60 * 1.5) / 80
Q.append(mc(2, T,
    r'一枝長 1.0 m、重 20 N 的均勻木桿與一枝長 1.0 m、重 60 N 的均勻鐵桿頭尾相接，成為一枝長 2.0 m 的直桿。整枝桿的重心離木桿的自由端多遠？',
    r'A uniform wooden rod of length 1.0 m and weight 20 N is joined end to end with a uniform iron rod of length 1.0 m and weight 60 N to form a straight rod 2.0 m long. How far is the centre of gravity of the combined rod from the free end of the wooden rod?',
    sf(x9c, 3) + ' m', ['1.00 m', '1.50 m', '0.750 m'], 'A',
    r'對木桿自由端取力矩：$80x=20\times0.50+60\times1.50$，$x=%s$ m（在鐵桿上）。1.00 m 是接口；1.50 m 是鐵桿的中點；0.750 m 量錯了端點。' % sf(x9c, 3),
    r'Moments about the free end of the wooden rod: $80x=20\times0.50+60\times1.50$, $x=%s$ m (on the iron rod). 1.00 m is the joint; 1.50 m is the midpoint of the iron rod; 0.750 m is measured from the wrong end.' % sf(x9c, 3)))

# cg-MC10 中：支點位置
x10 = 200 * 2.0 / (200 + 300)
Q.append(mc(2, T,
    r'一塊長 4.0 m、重 200 N 的均勻木板上，一名重 300 N 的小孩坐在左端。要令木板水平平衡，支點應放在離左端多遠？',
    r'A child of weight 300 N sits at the left end of a uniform plank of length 4.0 m and weight 200 N. How far from the left end should the pivot be placed for the plank to balance horizontally?',
    sf(x10, 2) + ' m', [sf(300 * 2.0 / 500, 2) + ' m', '2.0 m', sf(4.0 - x10, 2) + ' m'], 'C',
    r'設支點離左端 $x$：$300x=200(2.0-x)$，$500x=400$，$x=%s$ m。1.2 m 把兩個重量對調；2.0 m 是中點（沒有小孩時）；3.2 m 是離右端的距離。' % sf(x10, 2),
    r'Let the pivot be $x$ from the left end: $300x=200(2.0-x)$, $500x=400$, $x=%s$ m. 1.2 m swaps the two weights; 2.0 m is the midpoint (no child); 3.2 m is the distance from the right end.' % sf(x10, 2)))

# cg-MC11 中：貨車側傾
th11 = math.degrees(math.atan(1.0 / 1.5))
Q.append(mc(2, T,
    r'一輛貨車的左右車輪相距 2.0 m，重心在路面上方 1.5 m，位於左右車輪的正中。貨車停在一條橫向傾斜的路上。路面與水平所成的角最大是多少時貨車仍不會側翻？',
    r'The left and right wheels of a lorry are 2.0 m apart, and its centre of gravity is 1.5 m above the road, midway between the wheels. The lorry is parked on a road that slopes sideways. What is the largest angle the road can make with the horizontal before the lorry topples sideways?',
    sf(th11, 3) + DEG, [sf(90 - th11, 3) + DEG, sf(math.degrees(math.asin(1 / 1.5)), 3) + DEG, sf(math.degrees(math.atan(2 / 1.5)), 3) + DEG], 'D',
    r'將要側翻時穿過重心的豎直線穿過較低一邊的車輪：$\tan\theta=\dfrac{1.0}{1.5}$，$\theta=%s^\circ$。56.3$^\circ$ 把分子分母對調；41.8$^\circ$ 誤用 sin；53.1$^\circ$ 用了整個輪距 2.0 m 而不是一半。' % sf(th11, 3),
    r'On the point of toppling, the vertical line through the c.g. passes through the lower wheels: $\tan\theta=\dfrac{1.0}{1.5}$, $\theta=%s^\circ$. 56.3$^\circ$ inverts the ratio; 41.8$^\circ$ uses sin; 53.1$^\circ$ uses the full track 2.0 m instead of half.' % sf(th11, 3)))

# cg-MC12 中：兩個磅秤求非均勻木板重心
x12 = 90 * 3.0 / 240
Q.append(mc(2, T,
    r'一塊長 3.0 m 的非均勻木板兩端分別放在兩個磅秤上，木板保持水平。P 端磅秤的讀數是 150 N，Q 端磅秤的讀數是 90 N。木板的重心離 P 端多遠？',
    r'A non-uniform plank of length 3.0 m rests horizontally with its two ends on two weighing scales. The scale at end P reads 150 N and the scale at end Q reads 90 N. How far is the centre of gravity of the plank from end P?',
    sf(x12, 3) + ' m', [sf(3.0 - x12, 3) + ' m', '1.50 m', sf(90 * 3.0 / 150, 3) + ' m'], 'B',
    r'重量 $=150+90=240$ N。對 P 取力矩：$90\times3.0=240x$，$x=%s$ m。重心較接近讀數較大的 P 端。1.88 m 是離 Q 的距離；1.50 m 以為是均勻木板；1.80 m 除以了 150 N 而不是總重量。' % sf(x12, 3),
    r'Weight $=150+90=240$ N. Moments about P: $90\times3.0=240x$, $x=%s$ m. The c.g. is nearer P, which has the larger reading. 1.88 m is the distance from Q; 1.50 m assumes a uniform plank; 1.80 m divides by 150 N instead of the total weight.' % sf(x12, 3)))

# cg-MC13 中：中點支撐（判斷題）
Q.append(mc(2, T,
    r'一枝均勻桿以中點的支點承托，水平平衡。下列哪些敘述正確？\par (1) 支點對桿的力等於桿的重量。\par (2) 桿的重量對支點的力矩為零。\par (3) 若支點改放在離一端四分之一桿長處，桿仍可水平平衡。',
    r'A uniform rod is supported at its midpoint on a pivot and balances horizontally. Which of the following statements are correct?\par (1) The force on the rod by the pivot equals the weight of the rod.\par (2) The moment of the weight of the rod about the pivot is zero.\par (3) If the pivot were moved to one quarter of the length from one end, the rod would still balance horizontally.',
    st('12'), [st('2'), st('123'), st('13')], 'A',
    r'只有兩個力（重量及支點的力），合力為零，所以兩者相等，(1) 正確。重量作用於中點，穿過支點，力矩為零，(2) 正確。支點移離中點後，重量對支點有力矩而沒有力矩抵消，桿會轉動，(3) 錯。',
    r'Only two forces act (weight and pivot force), so for zero net force they are equal: (1) correct. The weight acts at the midpoint, through the pivot, so its moment is zero: (2) correct. With the pivot away from the midpoint, the weight has an unbalanced moment and the rod turns: (3) wrong.'))

# cg-MC14 難：注水入瓶，重心先降後升
Q.append(mc(3, T,
    r'一個輕身空膠樽豎直放在桌上，然後慢慢注水直至注滿。在注水過程中，膠樽連水的重心高度如何改變？',
    r'A light empty plastic bottle stands upright on a table and water is poured in slowly until it is full. How does the height of the centre of gravity of the bottle and water change during the process?',
    ('先下降，然後上升', 'it first falls, then rises'),
    [('一直下降', 'it keeps falling'), ('一直上升', 'it keeps rising'), ('先上升，然後下降', 'it first rises, then falls')], 'D',
    r'空樽的重心在樽身中間。開始注水時，少量的水在樽底，令整體重心下降；當水面升到與整體重心同高後，再加的水在重心之上，重心便上升；注滿時重心回到樽身中間附近。所以先下降後上升。',
    r'The empty bottle has its c.g. near the middle. The first water collects at the bottom and lowers the combined c.g.; once the water level reaches the combined c.g., further water is added above it and the c.g. rises; when full the c.g. is back near the middle. So it first falls, then rises.'))

# cg-MC15 難：木板伸出屋頂，箱子壓住
d15c = (300 * 3.0 + 400 * 0.5) / 600
Q.append(mc(3, T,
    r'一塊長 5.0 m、重 400 N 的均勻木板平放在平坦的屋頂上，其中 2.0 m 伸出屋頂邊緣 E。一個重 300 N 的箱子放在木板留在屋頂上的那一端。一名重 600 N 的工人沿木板向外行，他最多可以走到 E 外多遠而木板不會翻倒？',
    r'A uniform plank of length 5.0 m and weight 400 N lies on a flat roof with 2.0 m of it sticking out beyond the edge E. A box of weight 300 N is placed on the end of the plank that is on the roof. A worker of weight 600 N walks outwards along the plank. How far beyond E can he go without the plank tipping?',
    sf(d15c, 3) + ' m', [sf(300 * 3.0 / 600, 3) + ' m', sf(400 * 0.5 / 600, 3) + ' m', '2.00 m'], 'C',
    r'木板重心離 E $2.5-2.0=0.5$ m（在屋頂上），箱子離 E 3.0 m。將要繞 E 翻倒：$600d=300\times3.0+400\times0.5$，$d=%s$ m。1.50 m 漏了木板的重量；0.333 m 漏了箱子；2.00 m 以為可以走到末端。' % sf(d15c, 3),
    r'The c.g. of the plank is $2.5-2.0=0.5$ m from E (over the roof) and the box is 3.0 m from E. On the point of tipping about E: $600d=300\times3.0+400\times0.5$, $d=%s$ m. 1.50 m omits the plank’s weight; 0.333 m omits the box; 2.00 m assumes he can reach the end.' % sf(d15c, 3),
    **figs(overhang, 5.0, 2.0, base='roof', k=1.0, loads=[(-3.0, '300 N', 0.8)])))

# cg-MC16 難：由平衡點移動求重量
W16 = 0.50 * (0.35 - 0.05) / (0.45 - 0.35)
Q.append(mc(3, T,
    r'一把米尺（不一定均勻）單獨放在刀口上時，在 45 cm 刻度處平衡。在 5 cm 刻度處掛上一個 0.50 N 的砝碼後，要把刀口移到 35 cm 刻度處米尺才再次平衡。米尺的重量是多少？',
    r'A metre rule (not necessarily uniform) balances on a knife-edge at the 45 cm mark on its own. When a 0.50 N weight is hung at the 5 cm mark, the knife-edge must be moved to the 35 cm mark for the rule to balance again. What is the weight of the rule?',
    sf(W16, 2) + ' N', [sf(0.5 * 0.40 / 0.10, 2) + ' N', sf(0.15 / 0.45, 3) + ' N', sf(0.5 * 0.35 / 0.10, 3) + ' N'], 'B',
    r'米尺的重心在 45 cm 刻度。刀口在 35 cm 時：$W\times(0.45-0.35)=0.50\times(0.35-0.05)$，$W=%s$ N。2.0 N 用了砝碼至重心的距離；0.333 N 用了 0 cm 至重心的距離；1.75 N 用了 0 cm 至刀口的距離。' % sf(W16, 2),
    r'The c.g. of the rule is at the 45 cm mark. With the knife-edge at 35 cm: $W\times(0.45-0.35)=0.50\times(0.35-0.05)$, $W=%s$ N. 2.0 N uses the distance from the weight to the c.g.; 0.333 N uses the distance from 0 cm to the c.g.; 1.75 N uses the distance from 0 cm to the knife-edge.' % sf(W16, 2)))


def log_fig(L):
    s = PIC + ground(-0.5, 6.0, 0)
    s += r'\begin{scope}[rotate around={%.2f:(5.0,0)}]' % -8
    s += r'\filldraw[fill=gray!25,draw=black,thick] (0,0) rectangle (5.0,0.5);'
    s += r'\fill (2.0,0.25) circle (1.8pt); \node[above,inner sep=2pt] at (2.0,0.25) {G};'
    s += r'\draw[->,very thick] (0,0.5) -- (0,1.6) node[above,inner sep=2pt] {$F$};'
    s += r'\node[left,inner sep=3pt] at (0,0.25) {A}; \node[right,inner sep=4pt] at (5.0,0.25) {B};'
    s += r'\end{scope}'
    return s + END


def bookcase(L):
    k = 2.0
    s = PIC + ground(-0.6, 2.4, 0)
    s += r'\filldraw[fill=gray!15,draw=black,thick] (0,0) rectangle (%.3f,%.3f);' % (0.4 * k, 2.0 * k)
    for y in (1.0, 2.0, 3.0):
        s += r'\draw (0,%.2f) -- (%.3f,%.2f);' % (y, 0.4 * k, y)
    s += r'\draw[line width=2pt] (%.3f,1.0) -- (%.3f,1.0);' % (0.4 * k, (0.4 + 0.35) * k)
    s += r'\draw[->,very thick] (%.3f,1.0) -- (%.3f,0.25) node[right,inner sep=2pt] {250 N};' % ((0.4 + 0.35) * k, (0.4 + 0.35) * k)
    s += r'\fill (%.3f,%.3f) circle (1.8pt);' % (0.2 * k, 1.0 * k)
    s += r'\draw[->,very thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (0.2 * k, 1.0 * k, 0.2 * k, 1.0 * k - 0.75)
    s += r'\node[left,inner sep=3pt] at (0,%.3f) {400 N};' % (1.0 * k - 0.5)
    s += r'\node[above right,inner sep=2pt] at (%.3f,0) {P};' % (0.4 * k)
    s += dimh(0, 0.4 * k, -0.7, '0.40 m')
    s += dimh(0.4 * k, 0.75 * k, -1.35, '0.35 m')
    s += dimv(-1.4, 0, 2.0 * k, '2.0 m', 'left')
    s += r'\node[above,inner sep=2pt] at (%.3f,%.3f) {%s};' % (0.2 * k, 2.0 * k, W[L]['case'])
    return s + END


def hammer(L):
    k = 10.0
    s = PIC
    s += r'\filldraw[fill=gray!10,draw=black,thick] (0,-0.1) rectangle (%.3f,0.1);' % (0.30 * k)
    s += r'\filldraw[fill=gray!45,draw=black,thick] (%.3f,-0.35) rectangle (%.3f,0.75);' % (0.28 * k, 0.34 * k)
    s += r'\draw[dashed] (%.3f,-0.6) -- (%.3f,1.0);' % (0.31 * k, 0.31 * k)
    s += dimh(0, 0.30 * k, -0.9, '0.30 m')
    s += dimh(0, 0.31 * k, -1.5, '0.31 m')
    s += r'\node[left,inner sep=3pt] at (0,0) {X};'
    return s + END


# ---------------- cg：SQ ----------------
W1c = 1.5 * 0.15 / 0.30
d1c = W1c * 0.10 / 1.5
assert sf(W1c, 2) == '0.75' and abs(d1c - 0.05) < 1e-9
Q.append(sq(1, T,
    r'一名學生用以下方法量度一把均勻米尺的重量：把米尺放在 20 cm 刻度處的刀口上，在 5 cm 刻度處掛上一個 1.5 N 的砝碼，米尺剛好水平平衡，如圖所示。',
    r'A student measures the weight of a uniform metre rule as follows: the rule is placed on a knife-edge at the 20 cm mark and a 1.5 N weight is hung at the 5 cm mark, so that the rule just balances horizontally, as shown.',
    [P(1, 2, r'米尺的重量作用於哪一點？為甚麼？', r'At which point does the weight of the rule act? Why?',
       r'50 cm 刻度（中點），因為米尺是均勻的 (1)', r'At the 50 cm mark (midpoint), because the rule is uniform (1)', '1'),
     P(2, 3, r'求米尺的重量。', r'Find the weight of the rule.',
       r'$W\times(0.50-0.20)=1.5\times(0.20-0.05)$ (1M)；$W=%s$ N (1A)' % sf(W1c, 2),
       r'$W\times(0.50-0.20)=1.5\times(0.20-0.05)$ (1M); $W=%s$ N (1A)' % sf(W1c, 2), '1M+1A'),
     P(1, 2, r'刀口改放在 40 cm 刻度處。1.5 N 的砝碼應掛在哪個刻度，米尺才水平平衡？', r'The knife-edge is moved to the 40 cm mark. At which mark should the 1.5 N weight be hung for the rule to balance horizontally?',
       r'$%s\times(0.50-0.40)=1.5d$，$d=0.050$ m，即 35 cm 刻度 (1A)' % sf(W1c, 2),
       r'$%s\times(0.50-0.40)=1.5d$, $d=0.050$ m, i.e. the 35 cm mark (1A)' % sf(W1c, 2), '1A')],
    fig=hbeam(0, KR, sups=[(0.2 * KR, '')], labs=[(0, 0.1, '0 cm', 'above'), (KR, 0.1, '100 cm', 'above')],
              extra=hangbox(0.05 * KR, '1.5 N') + dimo(0, 0.05 * KR, '5 cm', -1.7, 'R') + dimh(0, 0.2 * KR, -2.3, '20 cm'))))

Q.append(sq(1, T,
    r'穩定性與物體的重心位置及底面大小有關。',
    r'The stability of an object depends on the position of its centre of gravity and the size of its base.',
    [P(2, 3, r'賽車的車身很低，左右車輪相距很闊。解釋這設計如何令賽車在急彎時較不容易翻側。', r'A racing car has a very low body and its left and right wheels are far apart. Explain how this design makes the car less likely to overturn when it takes a sharp bend.',
       r'重心低及底面闊 (1)；賽車要傾側一個較大的角度，穿過重心的豎直線才會越出車輪之外，所以較穩定 (1)',
       r'Low c.g. and wide base (1); the car must tilt through a larger angle before the vertical line through its c.g. passes outside the wheels, so it is more stable (1)', '1+1'),
     P(1, 2, r'雙層巴士的上層一般不准乘客站立。從穩定性解釋原因。', r'Standing passengers are usually not allowed on the upper deck of a double-decker bus. Explain in terms of stability.',
       r'上層站立的乘客會令巴士的重心升高，巴士較容易翻側 (1)', r'Passengers standing upstairs raise the c.g. of the bus, making it easier to overturn (1)', '1'),
     P(1, 2, r'檯燈的底座通常又闊又重。說明一個原因。', r'The base of a desk lamp is usually wide and heavy. State one reason.',
       r'重的底座令重心降低（或闊底座令底面增大），檯燈較難被推倒 (1)', r'A heavy base lowers the c.g. (or a wide base enlarges the base area), so the lamp is harder to knock over (1)', '1')]))

Wch = 150 * 0.5 / 1.0
net3 = 150 * 0.5 - Wch * 0.6
Q.append(sq(1, T,
    r'一塊長 3.0 m、重 150 N 的均勻木板以離左端 1.0 m 的支點 O 承托。一名小孩坐在木板的左端，木板剛好水平平衡，如圖所示。',
    r'A uniform plank of length 3.0 m and weight 150 N is supported on a pivot O 1.0 m from its left end. A child sits at the left end and the plank just balances horizontally, as shown.',
    [P(2, 3, r'求小孩的重量。', r'Find the weight of the child.',
       r'$W\times1.0=150\times0.50$ (1M)；$W=%s$ N (1A)' % sf(Wch, 2), r'$W\times1.0=150\times0.50$ (1M); $W=%s$ N (1A)' % sf(Wch, 2), '1M+1A'),
     P(2, 3, r'小孩沿木板向 O 移近 0.40 m。求木板所受的合力矩，並說明木板哪一端向下。', r'The child moves 0.40 m along the plank towards O. Find the net moment on the plank and state which end goes down.',
       r'小孩的力矩 $=75\times0.60=45$ N m，木板重量的力矩 $=75$ N m (1M)；合力矩 $=%s$ N m（順時針），右端向下 (1A)' % sf(net3, 2),
       r'Moment of child $=75\times0.60=45$ N m, moment of plank’s weight $=75$ N m (1M); net moment $=%s$ N m (clockwise), the right end goes down (1A)' % sf(net3, 2), '1M+1A')],
    fig=hbeam(0, 3 * 1.6, sups=[(1.0 * 1.6, 'O')], loads=[(0.12, '$W$', 0.9)],
              dims=[(0, 1.6, '1.0 m', -1.0), (0, 4.8, '3.0 m', -1.6)])))

Wlog = (600 + 400)
xlog = 400 * 4.0 / Wlog
Q.append(sq(2, T,
    r'一條長 4.0 m 的非均勻木頭 AB 平放在地上。要把 A 端剛好提起（B 端仍在地上）需要一個豎直向上的力 600 N；要把 B 端剛好提起（A 端仍在地上）則需要 400 N。圖中顯示 A 端被提起的情況。',
    r'A non-uniform log AB of length 4.0 m lies on the ground. A vertical upward force of 600 N is needed to just lift end A (with B on the ground), and 400 N is needed to just lift end B (with A on the ground). The figure shows end A being lifted.',
    [P(1, 2, r'解釋為何提起兩端所需的力不同。', r'Explain why different forces are needed to lift the two ends.',
       r'木頭的重心不在中點，較接近 A；提起 A 時重量的力臂較長，所需的力較大 (1)',
       r'The c.g. of the log is not at the midpoint but nearer A; when A is lifted the moment arm of the weight is longer, so a larger force is needed (1)', '1'),
     P(2, 3, r'證明木頭的重量是 1000 N。', r'Show that the weight of the log is 1000 N.',
       r'提起 A：$600\times4.0=W(4.0-x)$；提起 B：$400\times4.0=Wx$ (1M)；兩式相加：$4.0W=4000$，$W=1000$ N (1)',
       r'Lifting A: $600\times4.0=W(4.0-x)$; lifting B: $400\times4.0=Wx$ (1M); adding: $4.0W=4000$, $W=1000$ N (1)', '1M+1'),
     P(2, 3, r'求重心離 A 端多遠。', r'Find the distance of the centre of gravity from end A.',
       r'$400\times4.0=1000x$ (1M)；$x=%s$ m (1A)' % sf(xlog, 2), r'$400\times4.0=1000x$ (1M); $x=%s$ m (1A)' % sf(xlog, 2), '1M+1A')],
    fig=log_fig('zh')))

Pt = 500 * 0.30 / 1.2
Pm = 500 * 0.30 / 0.6
Q.append(sq(2, T,
    r'一個高 1.2 m、底闊 0.60 m、重 500 N 的均勻木箱放在水平地面上。一名工人在木箱的頂邊施加一個水平力 $P$，如圖所示。假設木箱不會滑動。',
    r'A uniform crate 1.2 m tall with a base 0.60 m wide and weight 500 N stands on horizontal ground. A worker applies a horizontal force $P$ at the top edge of the crate, as shown. Assume that the crate does not slide.',
    [P(1, 1, r'木箱開始翻倒時會繞哪一點轉動？', r'About which point will the crate turn when it starts to tip?',
       r'底部前方的邊緣 X (1)', r'The bottom front edge X (1)', '1'),
     P(2, 3, r'求令木箱開始翻倒所需的最小 $P$。', r'Find the minimum $P$ needed to start tipping the crate.',
       r'對 X 取力矩：$P\times1.2=500\times0.30$ (1M)；$P=%s$ N (1A)' % sf(Pt, 3),
       r'Moments about X: $P\times1.2=500\times0.30$ (1M); $P=%s$ N (1A)' % sf(Pt, 3), '1M+1A'),
     P(1, 2, r'若改為在離地 0.60 m 處施加水平力，求所需的最小力。', r'If the horizontal force is applied 0.60 m above the ground instead, find the minimum force needed.',
       r'$F\times0.60=150$，$F=%s$ N (1A)' % sf(Pm, 3), r'$F\times0.60=150$, $F=%s$ N (1A)' % sf(Pm, 3), '1A'),
     P(1, 2, r'解釋為何在較高位置推木箱較容易令它翻倒。', r'Explain why pushing higher up makes it easier to tip the crate.',
       r'作用點越高，力對 X 的力臂越長，產生相同力矩所需的力較小 (1)', r'The higher the point of application, the longer the moment arm about X, so a smaller force gives the same moment (1)', '1')],
    **figs(crate)))

th6a = math.degrees(math.atan(16 / 40))
th6b = math.degrees(math.atan(40 / 16))
Q.append(sq(2, T,
    r'一塊高 40 cm、底闊 16 cm 的均勻長方體木塊豎直放在一塊木板上，G 是木塊的重心。木板一端被慢慢抬起，與水平成 $\theta$，如圖所示。木塊不會滑動。',
    r'A uniform rectangular block 40 cm tall with a base 16 cm wide stands upright on a board; G is its centre of gravity. One end of the board is slowly raised so that it makes an angle $\theta$ with the horizontal, as shown. The block does not slide.',
    [P(1, 2, r'寫出木塊將要翻倒時的條件。', r'State the condition when the block is about to topple.',
       r'穿過 G 的豎直線剛好穿過木塊底面較低的邊緣 (1)', r'The vertical line through G just passes through the lower edge of the base (1)', '1'),
     P(2, 3, r'求木塊將要翻倒時的 $\theta$。', r'Find $\theta$ when the block is about to topple.',
       r'$\tan\theta=\dfrac{8}{20}$ (1M)；$\theta=%s^\circ$ (1A)' % sf(th6a, 3), r'$\tan\theta=\dfrac{8}{20}$ (1M); $\theta=%s^\circ$ (1A)' % sf(th6a, 3), '1M+1A'),
     P(1, 2, r'若木塊改為側放（高 16 cm、底闊 40 cm），求將要翻倒時的 $\theta$。', r'If the block is laid on its side instead (16 cm tall, base 40 cm wide), find $\theta$ when it is about to topple.',
       r'$\tan\theta=\dfrac{20}{8}$，$\theta=%s^\circ$ (1A)' % sf(th6b, 3), r'$\tan\theta=\dfrac{20}{8}$, $\theta=%s^\circ$ (1A)' % sf(th6b, 3), '1A'),
     P(1, 2, r'哪一種放法較穩定？試加以解釋。', r'Which way of placing the block is more stable? Explain.',
       r'側放較穩定：重心較低、底面較闊，要傾側較大的角度才會翻倒 (1)', r'Laid on its side: the c.g. is lower and the base wider, so it must tilt through a larger angle before toppling (1)', '1')],
    **figs(incline_block, 22, 0.64, 1.6, '16 cm', '40 cm')))

d7 = 300 * 0.5 / 200
Wbrick = (200 * 1.5 - 300 * 0.5) / 2.5
Q.append(sq(2, T,
    r'一塊長 4.0 m、重 300 N 的均勻木板平放在平坦的屋頂上，其中 1.5 m 伸出屋頂邊緣 E，如圖所示。',
    r'A uniform plank of length 4.0 m and weight 300 N lies on a flat roof with 1.5 m of it sticking out beyond the edge E of the roof, as shown.',
    [P(1, 2, r'木板的重心在 E 的哪一邊？離 E 多遠？', r'On which side of E is the centre of gravity of the plank, and how far from E?',
       r'在屋頂上（E 的內側），離 E $2.0-1.5=0.50$ m (1)', r'Over the roof (inside E), $2.0-1.5=0.50$ m from E (1)', '1'),
     P(2, 3, r'一個重 200 N 的箱子放在木板伸出的部分。求箱子最多可以放在 E 外多遠而木板不會翻倒。', r'A box of weight 200 N is placed on the part of the plank sticking out. Find how far beyond E the box can be placed without the plank tipping.',
       r'$200d=300\times0.50$ (1M)；$d=%s$ m (1A)' % sf(d7, 2), r'$200d=300\times0.50$ (1M); $d=%s$ m (1A)' % sf(d7, 2), '1M+1A'),
     P(2, 3, r'要把箱子放在木板伸出的末端，需在木板留在屋頂上的一端放一塊磚。求磚的最小重量。', r'To place the box at the outer end of the plank, a brick is placed on the end of the plank on the roof. Find the minimum weight of the brick.',
       r'$W_b\times2.5+300\times0.50=200\times1.5$ (1M)；$W_b=%s$ N (1A)' % sf(Wbrick, 2), r'$W_b\times2.5+300\times0.50=200\times1.5$ (1M); $W_b=%s$ N (1A)' % sf(Wbrick, 2), '1M+1A')],
    **figs(overhang, 4.0, 1.5, base='roof', k=1.2)))

xh = (3.0 * 0.15 + 9.0 * 0.31) / 12.0
Fh = 12.0 * (xh - 0.20) / 0.20
Q.append(sq(2, T,
    r'一把錘子由一枝長 0.30 m、重 3.0 N 的均勻木柄和一個重 9.0 N 的錘頭組成。錘頭的重心在離木柄末端 X 0.31 m 處，如圖所示。',
    r'A hammer consists of a uniform wooden handle of length 0.30 m and weight 3.0 N and a head of weight 9.0 N. The centre of gravity of the head is 0.31 m from the end X of the handle, as shown.',
    [P(2, 3, r'求整把錘子的重心離 X 多遠。', r'Find the distance of the centre of gravity of the whole hammer from X.',
       r'$12x=3.0\times0.15+9.0\times0.31$ (1M)；$x=%s$ m (1A)' % sf(xh, 2), r'$12x=3.0\times0.15+9.0\times0.31$ (1M); $x=%s$ m (1A)' % sf(xh, 2), '1M+1A'),
     P(1, 2, r'要把錘子水平地平衡在一隻手指上，手指應放在哪裏？', r'Where should a finger be placed to balance the hammer horizontally on it?',
       r'在重心的正下方，即離 X %s m 處 (1)' % sf(xh, 2), r'Directly below the c.g., i.e. %s m from X (1)' % sf(xh, 2), '1'),
     P(2, 3, r'錘子水平地放在離 X 0.20 m 的支點上。要令錘子保持水平，需要在 X 施加多大的豎直向下的力？', r'The hammer rests horizontally on a pivot 0.20 m from X. What vertical downward force must be applied at X to keep the hammer horizontal?',
       r'$F\times0.20=12\times(%s-0.20)$ (1M)；$F=%s$ N (1A)' % (sf(xh, 2), sf(Fh, 2)), r'$F\times0.20=12\times(%s-0.20)$ (1M); $F=%s$ N (1A)' % (sf(xh, 2), sf(Fh, 2)), '1M+1A')],
    fig=hammer('zh')))

Wp9 = 20 * 0.60 / (0.80 - 0.60)
d9 = Wp9 * (1.00 - 0.80) / 20
Q.append(sq(3, T,
    r'一塊長 2.0 m 的非均勻木板 AB 單獨放在支點上時，支點要在離 A 0.80 m 處木板才水平平衡。在 A 端放一個 20 N 的重物後，支點要移到離 A 0.60 m 處木板才再次平衡。',
    r'A non-uniform plank AB of length 2.0 m balances horizontally on its own when the pivot is 0.80 m from A. When a 20 N weight is placed at end A, the pivot must be moved to 0.60 m from A for the plank to balance again.',
    [P(1, 2, r'解釋為何放了重物後支點要移向 A。', r'Explain why the pivot must be moved towards A after the weight is added.',
       r'重物在 A 端產生逆時針力矩；支點移向 A，重物的力臂減少，而木板重量的力臂增加，兩個力矩才可相等 (1)',
       r'The weight at A produces an extra moment on the A side; moving the pivot towards A shortens its moment arm and lengthens that of the plank’s weight so that the two moments can balance (1)', '1'),
     P(2, 3, r'求木板的重量。', r'Find the weight of the plank.',
       r'$W\times(0.80-0.60)=20\times0.60$ (1M)；$W=%s$ N (1A)' % sf(Wp9, 2), r'$W\times(0.80-0.60)=20\times0.60$ (1M); $W=%s$ N (1A)' % sf(Wp9, 2), '1M+1A'),
     P(2, 3, r'現把支點放在離 A 1.00 m 處，並把 20 N 的重物移到另一位置，令木板平衡。求重物離 A 多遠。', r'The pivot is now placed 1.00 m from A and the 20 N weight is moved to another position so that the plank balances. Find the distance of the weight from A.',
       r'木板重量在支點的 A 側，力矩 $=60\times0.20=12$ N m；重物要放在支點的 B 側：$20d=12$，$d=0.60$ m (1M)；離 A $%s$ m (1A)' % sf(1.00 + d9, 3),
       r'The plank’s weight is on the A side of the pivot with moment $60\times0.20=12$ N m; the weight must be on the B side: $20d=12$, $d=0.60$ m (1M); distance from A $=%s$ m (1A)' % sf(1.00 + d9, 3), '1M+1A')]))

Mbc = 400 * 0.20
Mch = 250 * 0.35
Q.append(sq(3, T,
    r'一個高 2.0 m、深 0.40 m、重 400 N 的均勻書櫃放在水平地面上，P 是書櫃底部前方的邊緣。書櫃的一塊門板打開成水平，一名重 250 N 的小孩吊在門板上，他的重量作用線在 P 前方 0.35 m，如圖所示。',
    r'A uniform bookcase 2.0 m tall, 0.40 m deep and of weight 400 N stands on horizontal ground; P is the bottom front edge. A door panel of the bookcase is opened to a horizontal position and a child of weight 250 N hangs on it, with the line of action of his weight 0.35 m in front of P, as shown.',
    [P(2, 3, r'求書櫃的重量對 P 的力矩。', r'Find the moment of the weight of the bookcase about P.',
       r'力臂 $=\dfrac{0.40}{2}=0.20$ m (1M)；力矩 $=400\times0.20=%s$ N m (1A)' % sf(Mbc, 2),
       r'Moment arm $=\dfrac{0.40}{2}=0.20$ m (1M); moment $=400\times0.20=%s$ N m (1A)' % sf(Mbc, 2), '1M+1A'),
     P(2, 3, r'判斷書櫃會否向前翻倒，並以計算支持你的答案。', r'Determine whether the bookcase will topple forwards. Support your answer with a calculation.',
       r'小孩對 P 的力矩 $=250\times0.35=%s$ N m (1M)；大於 80 N m，書櫃會繞 P 向前翻倒 (1A)' % sf(Mch, 3),
       r'Moment of the child about P $=250\times0.35=%s$ N m (1M); this exceeds 80 N m, so the bookcase topples forwards about P (1A)' % sf(Mch, 3), '1M+1A'),
     P(2, 3, r'建議兩個防止書櫃翻倒的方法。', r'Suggest two ways to prevent the bookcase from toppling.',
       r'任何兩項：把書櫃固定在牆上；在底層放重物（增加重量對 P 的力矩及降低重心）；用較深（底面較闊）的書櫃；不讓小孩吊在門板上 (1+1)',
       r'Any two: fix the bookcase to the wall; put heavy items on the bottom shelf (larger restoring moment about P, lower c.g.); use a deeper bookcase (wider base); do not let children hang on the door (1+1)', '1+1')],
    **figs(bookcase)))

# ---------------- cg：S ----------------
Ws1 = 0.40 * 0.30 / 0.15
assert sf(Ws1, 2) == '0.80'
Q.append(s(1, T, 2, 3,
    r'一把均勻米尺以 65 cm 刻度處的刀口承托。在 95 cm 刻度處掛上一個 0.40 N 的砝碼後，米尺水平平衡。求米尺的重量。',
    r'A uniform metre rule is supported on a knife-edge at the 65 cm mark. When a 0.40 N weight is hung at the 95 cm mark, the rule balances horizontally. Find the weight of the rule.',
    r'$W\times(0.65-0.50)=0.40\times(0.95-0.65)$ (1M)；$W=%s$ N (1A)' % sf(Ws1, 2),
    r'$W\times(0.65-0.50)=0.40\times(0.95-0.65)$ (1M); $W=%s$ N (1A)' % sf(Ws1, 2)))

Q.append(s(1, T, 2, 3,
    r'一條長 6.0 m、重 900 N 的均勻樑以離左端 2.0 m 的支點承托。要令樑保持水平，需在左端施加多大的豎直向下的力？',
    r'A uniform beam of length 6.0 m and weight 900 N is supported on a pivot 2.0 m from its left end. What vertical downward force must be applied at the left end to keep the beam horizontal?',
    r'重量在支點右方 $3.0-2.0=1.0$ m：$F\times2.0=900\times1.0$ (1M)；$F=%s$ N (1A)' % sf(450, 3),
    r'The weight is $3.0-2.0=1.0$ m to the right of the pivot: $F\times2.0=900\times1.0$ (1M); $F=%s$ N (1A)' % sf(450, 3)))

xs3 = 90 * 3.0 / 150
Q.append(s(2, T, 3, 3,
    r'一枝長 3.0 m、重 150 N 的非均勻桿 AB 平放在地上。要把 A 端剛好提起（B 端仍在地上）需要一個 90 N 的豎直向上的力。求桿的重心離 A 多遠。',
    r'A non-uniform pole AB of length 3.0 m and weight 150 N lies on the ground. A vertical upward force of 90 N is needed to just lift end A (with B on the ground). Find the distance of the centre of gravity from A.',
    r'對 B 取力矩：$90\times3.0=150x$ (1M)；$x=%s$ m（離 B）(1A)；離 A $=%s$ m (1A)' % (sf(xs3, 2), sf(3.0 - xs3, 2)),
    r'Moments about B: $90\times3.0=150x$ (1M); $x=%s$ m from B (1A); distance from A $=%s$ m (1A)' % (sf(xs3, 2), sf(3.0 - xs3, 2))))

ths4 = math.degrees(math.atan(4.0 / 12.5))
Q.append(s(2, T, 2, 3,
    r'一個高 25 cm、底闊 8.0 cm 的均勻長方體放在一塊木板上。把木板慢慢傾斜，長方體不會滑動。求木板與水平所成的角最大是多少時長方體仍不會翻倒。',
    r'A uniform rectangular block 25 cm tall with a base 8.0 cm wide stands on a board. The board is slowly tilted and the block does not slide. Find the largest angle between the board and the horizontal before the block topples.',
    r'$\tan\theta=\dfrac{4.0}{12.5}$ (1M)；$\theta=%s^\circ$ (1A)' % sf(ths4, 3),
    r'$\tan\theta=\dfrac{4.0}{12.5}$ (1M); $\theta=%s^\circ$ (1A)' % sf(ths4, 3)))

ths5 = math.degrees(math.atan(1.2 / 2.0))
Q.append(s(2, T, 2, 3,
    r'一輛旅遊巴士的左右車輪相距 2.4 m，重心在路面上方 2.0 m，位於左右車輪的正中。在測試中，巴士停在一個可以側傾的平台上。求平台與水平所成的角最大是多少時巴士仍不會側翻。',
    r'The left and right wheels of a coach are 2.4 m apart, and its centre of gravity is 2.0 m above the road, midway between the wheels. In a test the coach stands on a platform that can be tilted sideways. Find the largest angle the platform can make with the horizontal before the coach topples sideways.',
    r'$\tan\theta=\dfrac{1.2}{2.0}$ (1M)；$\theta=%s^\circ$ (1A)' % sf(ths5, 3),
    r'$\tan\theta=\dfrac{1.2}{2.0}$ (1M); $\theta=%s^\circ$ (1A)' % sf(ths5, 3)))

ds6 = 240 * 0.6 / 400
Q.append(s(3, T, 3, 4,
    r'一塊長 3.6 m、重 240 N 的均勻木板平放在一個平台上，其中 1.2 m 伸出平台邊緣。一名重 400 N 的工人由平台沿木板向外行。他最多可以走到平台邊緣外多遠而木板不會翻倒？',
    r'A uniform plank of length 3.6 m and weight 240 N lies on a ledge with 1.2 m of it sticking out beyond the edge. A worker of weight 400 N walks outwards along the plank from the ledge. How far beyond the edge can he go without the plank tipping?',
    r'木板重心離邊緣 $1.8-1.2=0.60$ m（在平台上）(1M)；$400d=240\times0.60$ (1M)；$d=%s$ m (1A)' % sf(ds6, 2),
    r'The c.g. of the plank is $1.8-1.2=0.60$ m from the edge (over the ledge) (1M); $400d=240\times0.60$ (1M); $d=%s$ m (1A)' % sf(ds6, 2)))


# =====================================================================
def _selfcheck():
    from collections import Counter
    assert len(Q) == 100, len(Q)
    cnt = Counter((q['topic'], q['kind']) for q in Q)
    assert cnt == Counter({('two', 'MC'): 17, ('two', 'SQ'): 10, ('two', 'S'): 7,
                           ('slant', 'MC'): 17, ('slant', 'SQ'): 10, ('slant', 'S'): 7,
                           ('cg', 'MC'): 16, ('cg', 'SQ'): 10, ('cg', 'S'): 6}), cnt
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
        for k in ('zh', 'en'):
            assert '上題' not in q[k] and 'previous question' not in q[k]
    for opts, cor, let in CHECK:
        assert opts['ABCD'.index(let)] == cor, (opts, cor, let)
    # 重算關鍵數值
    assert sf(R6) == '70.8' and sf(f7) == '45.5' and sf(T9 / 1e3) == '2.60' and sf(T10) == '77.8'
    assert sf(T11) == '69.7' and sf(x14s) == '3.48' and sf(th16) == '33.7' and sf(W17) == '200'
    assert sf(T4a / 1e3) == '6.36' and abs(T4b - 4500) < 1e-6 and sf(R5) == '355' and sf(R5top) == '519'
    assert sf(xg6) == '1.19' and sf(Ff6n / 1e3) == '6.85' and sf(Fr6n / 1e3) == '6.05'
    assert sf(d15c) == '1.83' and sf(th7) == '18.4' and sf(Wm8, 2) == '9.0' and sf(x9c) == '1.25'
    assert sf(W16, 2) == '1.5' and sf(Fh, 2) == '4.2' and sf(xh, 2) == '0.27'
    d = Counter(q['diff'] for q in Q)
    a = Counter(q['answer'] for q in Q if q['kind'] == 'MC')
    nf = sum(1 for q in Q if q.get('fig') or q.get('fig_zh'))
    sqf = sum(1 for q in Q if q['kind'] == 'SQ' and (q.get('fig') or q.get('fig_zh')))
    return dict(diff=dict(sorted(d.items())), ans=dict(sorted(a.items())), figs=nf, sq_with_fig=sqf)


if __name__ == '__main__':
    print(_selfcheck())
else:
    _selfcheck()
