# B5 新題批次 B5-b1：力矩的定義（moment）、轉向與合力矩（dir）
import math
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))

TOPICS = {
    'moment': {'zh': '力矩的定義', 'en': 'Moment of a force'},
    'dir': {'zh': '轉向與合力矩', 'en': 'Sense of rotation and net moment'},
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

# =====================================================================
# MC：力矩的定義（moment）33 題
# =====================================================================
T = 'moment'

# m1 易：扳手垂直施力（cm 換算）
F, d = 25, 0.40
M = F * d
Q.append(mc(1, T,
    r'一名學生用扳手扭緊螺帽 O。他在扳手末端施加一個與手柄垂直、大小為 25 N 的力，施力點與 O 相距 40 cm，如圖所示。這個力對 O 的力矩是多少？',
    r'A student tightens a nut O with a spanner. He applies a force of 25 N perpendicular to the handle at the end of the spanner, 40 cm from O, as shown. What is the moment of the force about O?',
    NM(M), [NM(F * 40), sf(F / d, 3) + ' N m', sf(d / F, 2) + ' N m'], 'B',
    r'力與手柄垂直，力臂 = 0.40 m：力矩 $=Fd=25\times0.40=%s$ N m。1000 N m：沒有把 40 cm 換算成 m；62.5 N m：誤用 $F\div d$；0.016 N m：誤用 $d\div F$。' % sf(M, 3),
    r'The force is perpendicular to the handle, so the moment arm is 0.40 m: moment $=Fd=25\times0.40=%s$ N m. 1000 N m: 40 cm not converted to m; 62.5 N m: $F\div d$ used; 0.016 N m: $d\div F$ used.' % sf(M, 3),
    **figs(spanner, 0, 4.2, -90, '25 N', '40 cm')))

# m2 易：單位
Q.append(mc(1, T,
    r'下列哪一個是力矩的國際單位制（SI）單位？',
    r'Which of the following is the SI unit of the moment of a force?',
    'N m', [r'N m$^{-1}$', 'N s', r'kg m s$^{-1}$'], 'A',
    r'力矩 = 力 × 垂直距離，單位是 N × m = N m。N m$^{-1}$ 是力除以距離；N s 是力乘以時間，kg m s$^{-1}$ 是質量乘以速率，都不是力矩的單位。',
    r'Moment = force × perpendicular distance, so its unit is N × m = N m. N m$^{-1}$ is force divided by distance; N s is force multiplied by time and kg m s$^{-1}$ is mass multiplied by speed, so neither is a unit of moment.'))

# m3 易：力臂的定義
Q.append(mc(1, T,
    r'計算一個力對轉軸 O 的力矩時，「力臂」是指甚麼？',
    r'When calculating the moment of a force about a pivot O, what is meant by the "moment arm"?',
    ('由 O 至力的作用線的垂直距離', 'the perpendicular distance from O to the line of action of the force'),
    [('由 O 至力的作用點的直線距離', 'the straight-line distance from O to the point of application of the force'),
     ('由 O 沿物體量度至力的作用點的距離', 'the distance from O to the point of application measured along the object'),
     ('力的作用點至地面的豎直距離', 'the vertical distance from the point of application to the ground')], 'C',
    r'力臂是轉軸至力的作用線的垂直距離。只有當力與 O 至作用點的連線垂直時，力臂才等於作用點與 O 的距離。',
    r'The moment arm is the perpendicular distance from the pivot to the line of action of the force. It equals the distance from O to the point of application only when the force is perpendicular to that line.'))

# m4 中：閘門俯視圖，四個力比較
Lg = 4.0
Q.append(mc(2, T,
    r'下圖是一道閘門的俯視圖，閘門可繞鉸鏈 H 轉動。四個大小相同的水平力 $F_1$、$F_2$、$F_3$ 和 $F_4$ 分別作用於閘門上：$F_1$ 及 $F_2$ 與閘門垂直，$F_1$ 作用於閘門中點，$F_2$ 作用於閘門末端；$F_3$ 作用於末端，沿閘門指向 H；$F_4$ 作用於末端，與閘門成 45$^\circ$。哪一個力對 H 的力矩最大？',
    r'The figure shows the top view of a gate which can turn about hinge H. Four horizontal forces $F_1$, $F_2$, $F_3$ and $F_4$ of the same magnitude act on the gate: $F_1$ and $F_2$ are perpendicular to the gate, with $F_1$ at the middle and $F_2$ at the far end; $F_3$ acts at the far end along the gate towards H; $F_4$ acts at the far end at 45$^\circ$ to the gate. Which force has the largest moment about H?',
    '$F_2$', ['$F_1$', '$F_3$', '$F_4$'], 'A',
    r'設閘門長 $L$、力的大小為 $F$：$F_1$ 力矩 $=F\times\frac{L}{2}$；$F_2$ 力矩 $=FL$；$F_3$ 的作用線穿過 H，力矩為零；$F_4$ 力矩 $=FL\sin45^\circ\approx0.71FL$。所以 $F_2$ 最大。',
    r'Let the gate length be $L$ and each force be $F$: moment of $F_1=F\times\frac{L}{2}$; $F_2$: $FL$; $F_3$ passes through H, so zero; $F_4$: $FL\sin45^\circ\approx0.71FL$. Hence $F_2$ is the largest.',
    **figs(topdoor, Lg, [(Lg / 2, -90, 1.2, '$F_1$', 'below'), (Lg, -90, 1.2, '$F_2$', 'below'),
                         (Lg, 180, 1.2, '$F_3$', 'above=3pt'), (Lg, 45, 1.2, '$F_4$', 'right')], lab='gate')))

# m5 易：cm 換算
F, dcm = 8.0, 25
M = F * dcm / 100
Q.append(mc(1, T,
    r'一個 8.0 N 的力與一枝槓桿垂直，作用點與支點相距 25 cm。這個力對支點的力矩是多少？',
    r'A force of 8.0 N acts perpendicular to a lever at a point 25 cm from the pivot. What is the moment of the force about the pivot?',
    sf(M, 2) + ' N m', [sf(F * dcm, 3) + ' N m', sf(F / dcm, 2) + ' N m', sf(dcm / F, 2) + ' N m'], 'D',
    r'力矩 $=8.0\times0.25=%s$ N m。200 N m：沒有把 cm 換算成 m；0.32 N m 及 3.1 N m：把力和距離相除。' % sf(M, 2),
    r'Moment $=8.0\times0.25=%s$ N m. 200 N m: cm not converted to m; 0.32 N m and 3.1 N m: force and distance divided instead of multiplied.' % sf(M, 2)))

# m6 易：掛物（要乘 g）
m, d = 2.5, 0.30
M = m * g * d
Q.append(mc(1, T,
    r'一個 2.5 kg 的袋子掛在一枝水平輕桿上，懸掛點與桿的轉軸相距 0.30 m。袋子的重量對轉軸的力矩是多少？（取 $g=9.81$ m s$^{-2}$）',
    r'A bag of mass 2.5 kg hangs from a light horizontal rod at 0.30 m from the pivot of the rod. What is the moment of the weight of the bag about the pivot? (Take $g=9.81$ m s$^{-2}$.)',
    NM(M), [NM(m * d), NM(m * g * 30), NM(m * g / d)], 'C',
    r'重量 $=mg=2.5\times9.81=%s$ N，力矩 $=%s\times0.30=%s$ N m。0.750 N m：漏乘 $g$，把質量當作力；736 N m：距離用了 cm；81.8 N m：把重量除以距離。' % (sf(m * g, 3), sf(m * g, 3), sf(M, 3)),
    r'Weight $=mg=2.5\times9.81=%s$ N, moment $=%s\times0.30=%s$ N m. 0.750 N m: $g$ omitted (mass used as force); 736 N m: distance in cm; 81.8 N m: weight divided by distance.' % (sf(m * g, 3), sf(m * g, 3), sf(M, 3))))

# m7 易：單車曲柄哪個位置力矩最大
Q.append(mc(1, T,
    r'一名單車手用腳在踏板上施加一個豎直向下的力，力的大小保持不變。曲柄在哪個位置時，這個力對曲柄轉軸的力矩最大？',
    r'A cyclist pushes vertically downwards on a pedal with a force of constant magnitude. In which position of the crank is the moment of this force about the crank axle the largest?',
    ('曲柄水平', 'the crank is horizontal'),
    [('曲柄豎直，踏板在最高點', 'the crank is vertical with the pedal at the top'),
     ('曲柄豎直，踏板在最低點', 'the crank is vertical with the pedal at the bottom'),
     (r'曲柄與水平成 45$^\circ$', r'the crank is at 45$^\circ$ to the horizontal')], 'B',
    r'力是豎直的，力臂是轉軸至踏板的水平距離。曲柄水平時水平距離等於曲柄長度，力臂最大，力矩最大；曲柄豎直時力的作用線穿過轉軸，力矩為零。',
    r'The force is vertical, so the moment arm is the horizontal distance from the axle to the pedal. It equals the crank length (maximum) when the crank is horizontal; when the crank is vertical the line of action passes through the axle and the moment is zero.'))

# m8 易：由力矩求力臂
M, F = 18, 45
Q.append(mc(1, T,
    r'一個 45 N 的力對轉軸 O 的力矩是 18 N m。由 O 至這個力的作用線的垂直距離是多少？',
    r'A force of 45 N has a moment of 18 N m about a pivot O. What is the perpendicular distance from O to the line of action of the force?',
    sf(M / F, 2) + ' m', [sf(F / M, 2) + ' m', sf(M * F, 3) + ' m', sf(M / F / 10, 2) + ' m'], 'D',
    r'$d=\dfrac{M}{F}=\dfrac{18}{45}=%s$ m。2.5 m：把力除以力矩；810 m：把兩者相乘；0.040 m：小數點位置錯。' % sf(M / F, 2),
    r'$d=\dfrac{M}{F}=\dfrac{18}{45}=%s$ m. 2.5 m: force divided by moment; 810 m: the two multiplied; 0.040 m: decimal place error.' % sf(M / F, 2)))

# m9 易：門柄位置
Q.append(mc(1, T,
    r'門柄通常裝在離門鉸最遠的一邊。這樣設計的主要原因是甚麼？',
    r'A door handle is usually fitted on the edge farthest from the hinges. What is the main reason for this design?',
    ('力臂較大，用較小的力便能產生開門所需的力矩', 'The moment arm is larger, so a smaller force can produce the moment needed to open the door'),
    [('門的重量會減小', 'The weight of the door is reduced'),
     ('施力的方向會穿過門鉸', 'The force applied passes through the hinges'),
     ('力矩與力臂無關，只是方便使用', 'The moment does not depend on the moment arm; it is just for convenience')], 'A',
    r'開門所需的力矩一定，力矩 $=F\times d$。$d$ 愈大，所需的 $F$ 愈小。若力的作用線穿過門鉸，力矩為零，門不能轉動。',
    r'The moment needed to open the door is fixed and moment $=F\times d$. The larger $d$ is, the smaller the force $F$ needed. A force whose line of action passes through the hinges gives zero moment.'))

# m10 易：加長手柄，所需力
F0, d0, d1 = 150, 0.20, 0.50
F1 = F0 * d0 / d1
Q.append(mc(1, T,
    r'一名技工用一枝長 0.20 m 的扳手，在末端垂直於手柄施加 150 N 的力，剛好能扭鬆一粒螺帽。若他在扳手上套一條鐵管，使施力點與螺帽相距 0.50 m，並仍垂直於手柄施力，剛好扭鬆同一粒螺帽所需的力是多少？',
    r'A mechanic applies a force of 150 N perpendicular to the handle at the end of a 0.20 m spanner and just loosens a nut. He then fits a pipe over the spanner so that the point of application is 0.50 m from the nut, still pushing perpendicular to the handle. What force is now just needed to loosen the same nut?',
    sf(F1, 2) + ' N', [sf(F0 * d1 / d0, 3) + ' N', '150 N', sf(F0 * d0 / (d0 + d1), 3) + ' N'], 'B',
    r'所需力矩不變：$150\times0.20=F\times0.50$，$F=%s$ N。375 N：比例倒轉；150 N：誤以為所需的力不變；42.9 N：誤把力臂當作 0.20 + 0.50 = 0.70 m。' % sf(F1, 2),
    r'The moment needed is unchanged: $150\times0.20=F\times0.50$, so $F=%s$ N. 375 N: ratio inverted; 150 N: force assumed unchanged; 42.9 N: moment arm wrongly taken as 0.20 + 0.50 = 0.70 m.' % sf(F1, 2)))

# m11 易：作用線穿過轉軸
Q.append(mc(1, T,
    r'一個力作用於一個車輪的邊緣，而力的作用線剛好穿過車輪的轉軸。這個力對轉軸的力矩是多少？',
    r'A force acts on the rim of a wheel and its line of action passes through the axle of the wheel. What is the moment of this force about the axle?',
    ('零', 'zero'),
    [('力 × 車輪半徑', 'force × radius of the wheel'),
     ('力 × 車輪直徑', 'force × diameter of the wheel'),
     ('視乎車輪的質量而定', 'it depends on the mass of the wheel')], 'C',
    r'作用線穿過轉軸，轉軸至作用線的垂直距離為零，所以力矩為零（這個力只會推動車輪的轉軸，不會令車輪轉動）。',
    r'The line of action passes through the axle, so the perpendicular distance from the axle to it is zero and the moment is zero.'))

# m12 中：扳手斜力 sin
F, Lw, a = 60, 0.25, 40
M = F * Lw * sind(a)
Q.append(mc(2, T,
    r'一名學生在一枝長 0.25 m 的扳手末端施加一個 60 N 的力，力與手柄成 40$^\circ$，如圖所示。這個力對螺帽 O 的力矩是多少？',
    r'A student applies a force of 60 N at the end of a spanner 0.25 m long. The force makes an angle of 40$^\circ$ with the handle, as shown. What is the moment of the force about the nut O?',
    NM(M), [NM(F * Lw * cosd(a)), NM(F * Lw), NM(F * Lw * math.tan(a * D2R))], 'C',
    r'力臂 $=0.25\sin40^\circ=%s$ m，力矩 $=60\times0.25\sin40^\circ=%s$ N m。11.5 N m：誤用 $\cos40^\circ$；15.0 N m：把手柄長度當作力臂；12.6 N m：誤用 $\tan40^\circ$。' % (sf(Lw * sind(a), 3), sf(M, 3)),
    r'Moment arm $=0.25\sin40^\circ=%s$ m, moment $=60\times0.25\sin40^\circ=%s$ N m. 11.5 N m: $\cos40^\circ$ used; 15.0 N m: handle length taken as the moment arm; 12.6 N m: $\tan40^\circ$ used.' % (sf(Lw * sind(a), 3), sf(M, 3)),
    **figs(spanner, 0, 4.2, -40, '60 N', '0.25 m', alab='40$^\\circ$')))

# m13 中：牆上斜臂掛燈
Lc, a, Wl = 1.6, 30, 20
dd = Lc * cosd(a)
Q.append(mc(2, T,
    r'一枝輕身斜臂以鉸鏈連接牆上 O 點，斜臂長 1.6 m，與水平成 30$^\circ$。一盞重 20 N 的燈掛在斜臂末端，如圖所示。燈的重量對 O 的力矩是多少？',
    r'A light inclined arm is hinged to a wall at O. The arm is 1.6 m long and makes 30$^\circ$ with the horizontal. A lamp of weight 20 N hangs from the end of the arm, as shown. What is the moment of the weight of the lamp about O?',
    NM(Wl * dd), [NM(Wl * Lc * sind(a)), NM(Wl * Lc), NM(Wl * Lc / cosd(a))], 'D',
    r'重量豎直向下，力臂是 O 至燈的水平距離 $=1.6\cos30^\circ=%s$ m，力矩 $=20\times%s=%s$ N m。16.0 N m：誤用 $\sin30^\circ$；32.0 N m：把斜臂長度當作力臂；37.0 N m：把 1.6 m 除以 $\cos30^\circ$。' % (sf(dd, 3), sf(dd, 3), sf(Wl * dd, 3)),
    r'The weight acts vertically, so the moment arm is the horizontal distance from O to the lamp $=1.6\cos30^\circ=%s$ m, and the moment $=20\times%s=%s$ N m. 16.0 N m: $\sin30^\circ$ used; 32.0 N m: arm length taken as the moment arm; 37.0 N m: 1.6 m divided by $\cos30^\circ$.' % (sf(dd, 3), sf(dd, 3), sf(Wl * dd, 3)),
    **figs(tiltrod, 30, 3.6, [(1.0, -90, 1.2, '20 N', 'below')], '1.6 m', base='wall', alab='30$^\\circ$')))

# m14 中：地面鉸鏈斜桿，頂部水平力
Lc, a, F = 2.0, 60, 50
dd = Lc * sind(a)
Q.append(mc(2, T,
    r'一枝長 2.0 m 的桿下端以鉸鏈連接地面上的 O 點，桿與地面成 60$^\circ$。一條繩在桿的頂端施加一個 50 N 的水平力，如圖所示。這個力對 O 的力矩是多少？',
    r'A rod 2.0 m long is hinged to the ground at its lower end O and makes 60$^\circ$ with the ground. A rope exerts a horizontal force of 50 N at the top of the rod, as shown. What is the moment of this force about O?',
    NM(F * dd), [NM(F * Lc * cosd(a)), NM(F * Lc), NM(F * Lc / math.tan(a * D2R))], 'A',
    r'力是水平的，力臂是 O 至頂端的豎直高度 $=2.0\sin60^\circ=%s$ m，力矩 $=50\times%s=%s$ N m。50.0 N m：誤用 $\cos60^\circ$（水平距離）；100 N m：用桿長作力臂；57.7 N m：誤用 $\tan$。' % (sf(dd, 3), sf(dd, 3), sf(F * dd, 3)),
    r'The force is horizontal, so the moment arm is the vertical height of the top above O $=2.0\sin60^\circ=%s$ m, and the moment $=50\times%s=%s$ N m. 50.0 N m: $\cos60^\circ$ (horizontal distance) used; 100 N m: rod length used; 57.7 N m: $\tan$ used.' % (sf(dd, 3), sf(dd, 3), sf(F * dd, 3)),
    **figs(tiltrod, 60, 3.0, [(1.0, 0, 1.4, '50 N', 'right')], '2.0 m', base='ground', alab='60$^\\circ$')))

# m15 中：判斷題
Q.append(mc(2, T,
    r'下列有關力矩的描述，哪些是正確的？\\(1) 同一個力對不同的點，力矩可以不同。\\(2) 把力加倍，同時把力臂減半，力矩不變。\\(3) 當力的作用線穿過轉軸時，力矩最大。',
    r'Which of the following statements about the moment of a force are correct?\\(1) The moment of the same force can be different about different points.\\(2) If the force is doubled and the moment arm is halved, the moment is unchanged.\\(3) The moment is the largest when the line of action of the force passes through the pivot.',
    st('12'), [st('1'), st('23'), st('123')], 'B',
    r'(1) 對：力臂由所選的點決定。(2) 對：$2F\times\frac{d}{2}=Fd$。(3) 錯：作用線穿過轉軸時力臂為零，力矩為零（最小）。',
    r'(1) Correct: the moment arm depends on the point chosen. (2) Correct: $2F\times\frac{d}{2}=Fd$. (3) Wrong: when the line of action passes through the pivot the moment arm is zero, so the moment is zero.'))

# m16 中：所需最小的力
M, Lw = 12, 0.30
Q.append(mc(2, T,
    r'要扭動一粒螺帽，需要對螺帽產生 12 N m 的力矩。若使用一枝長 0.30 m 的扳手，所需的力最小是多少？',
    r'A moment of 12 N m about a nut is needed to turn it. Using a spanner 0.30 m long, what is the minimum force needed?',
    sf(M / Lw, 2) + ' N', [sf(M * Lw, 2) + ' N', sf(M / (Lw * sind(60)), 3) + ' N', sf(M / (Lw / 2), 2) + ' N'], 'D',
    r'力在扳手末端、與手柄垂直時力臂最大（0.30 m），所需的力最小：$F=\dfrac{12}{0.30}=%s$ N。3.6 N：把力矩乘以長度；46.2 N：力與手柄成 60$^\circ$ 時所需的力，不是最小值；80 N：在手柄中點施力時所需的力。' % sf(M / Lw, 2),
    r'The force is smallest when applied at the end perpendicular to the handle (moment arm 0.30 m): $F=\dfrac{12}{0.30}=%s$ N. 3.6 N: moment multiplied by length; 46.2 N: force needed at 60$^\circ$ to the handle, not the minimum; 80 N: force needed at the middle of the handle.' % sf(M / Lw, 2)))

# m17 中：方格，豎直力（常見錯誤：用 OP）
sq_ = 0.05
F = 40
M = F * 3 * sq_
Q.append(mc(2, T,
    r'一塊薄板可繞 O 點轉動。一個 40 N 的豎直向下的力作用於板上的 P 點，如圖所示。圖中每格代表 5 cm。這個力對 O 的力矩是多少？',
    r'A thin plate can turn about point O. A vertical downward force of 40 N acts at point P on the plate, as shown. Each square in the figure represents 5 cm. What is the moment of the force about O?',
    sf(M, 2) + ' N m', [sf(F * math.hypot(3, 2) * sq_, 3) + ' N m', sf(F * 2 * sq_, 2) + ' N m', sf(F * 5 * sq_, 2) + ' N m'], 'A',
    r'力是豎直的，力臂是 O 至作用線的水平距離 = 3 格 = 0.15 m，力矩 $=40\times0.15=%s$ N m。7.21 N m：誤用 OP 的長度；4.0 N m：誤用豎直距離 2 格；10 N m：把水平和豎直距離相加。' % sf(M, 2),
    r'The force is vertical, so the moment arm is the horizontal distance from O to the line of action = 3 squares = 0.15 m; moment $=40\times0.15=%s$ N m. 7.21 N m: length OP used; 4.0 N m: vertical distance (2 squares) used; 10 N m: horizontal and vertical distances added.' % sf(M, 2),
    fig=grid(6, 5, (1, 1), [(4, 3, 0, -1.6, '40 N', 'right')], extra=r'\node[above right,inner sep=1pt,fill=white] at (2.4,1.8) {P};')))

# m18 中：單車曲柄斜放
F, Lc, a = 400, 0.17, 50
dd = Lc * cosd(a)
Q.append(mc(2, T,
    r'一架單車的曲柄長 0.17 m，與水平成 50$^\circ$（踏板在轉軸的前上方）。單車手在踏板上施加一個 400 N 的豎直向下的力。這個力對曲柄轉軸的力矩是多少？',
    r'The crank of a bicycle is 0.17 m long and makes 50$^\circ$ with the horizontal (the pedal is above and in front of the axle). The cyclist exerts a vertical downward force of 400 N on the pedal. What is the moment of this force about the crank axle?',
    NM(F * dd), [NM(F * Lc * sind(a)), NM(F * Lc), NM(F * Lc * math.tan(a * D2R))], 'B',
    r'力是豎直的，力臂是踏板與轉軸的水平距離 $=0.17\cos50^\circ=%s$ m，力矩 $=400\times%s=%s$ N m。52.1 N m：誤用 $\sin50^\circ$；68.0 N m：用曲柄長度作力臂；81.0 N m：誤用 $\tan50^\circ$。' % (sf(dd, 3), sf(dd, 3), sf(F * dd, 3)),
    r'The force is vertical, so the moment arm is the horizontal distance between the pedal and the axle $=0.17\cos50^\circ=%s$ m; moment $=400\times%s=%s$ N m. 52.1 N m: $\sin50^\circ$ used; 68.0 N m: crank length used; 81.0 N m: $\tan50^\circ$ used.' % (sf(dd, 3), sf(dd, 3), sf(F * dd, 3))))

# m19 中：水平桿 + 斜繩，求 O 至繩的垂直距離
Lr, a = 1.2, 35
dd = Lr * sind(a)


def rope_fig(L, Lr, a, Tlab, Llab, alab, sc=3.0):
    x = Lr * sc
    h = x * math.tan(a * D2R)
    s = PIC + wall(0, -0.9, h + 0.5, 'left')
    s += rod(0, x, 0)
    s += r'\draw[thick,fill=white] (0,0) circle (0.08); \node[below right,inner sep=3pt] at (0,-0.07) {O};'
    s += r'\node[above right,inner sep=2pt] at (%.3f,0.07) {A};' % (x - 0.05)
    s += r'\draw[thick] (%.3f,0.07) -- (0,%.3f); \fill (0,%.3f) circle (1.6pt); \node[left,inner sep=3pt] at (-0.15,%.3f) {B};' % (x, h, h, h)
    s += angarc(x, 0.07, 180 - a, 180, 0.7, alab, 1.05)
    if Tlab:
        mx, my = x * 0.55, 0.07 + (h - 0.07) * 0.45
        s += arr(x, 0.07, -0.9 * cosd(a), 0.9 * sind(a), None)
        s += r'\node[above right,inner sep=2pt] at (%.3f,%.3f) {%s};' % (mx, my, Tlab)
    s += dimh(0, x, -0.6, Llab)
    return s + END


Q.append(mc(2, T,
    r'一枝長 1.2 m 的水平桿 OA 以鉸鏈連接牆上 O 點，一條繩由 A 端連至牆上 B 點，繩與桿成 35$^\circ$，如圖所示。由 O 至繩的張力的作用線的垂直距離是多少？',
    r'A horizontal rod OA 1.2 m long is hinged to a wall at O. A rope connects end A to point B on the wall and makes 35$^\circ$ with the rod, as shown. What is the perpendicular distance from O to the line of action of the tension in the rope?',
    sf(dd, 3) + ' m', [sf(Lr * cosd(a), 3) + ' m', sf(Lr, 2) + ' m', sf(Lr / sind(a), 3) + ' m'], 'C',
    r'張力沿繩 AB 作用。由 O 向 AB 作垂線，垂直距離 $=\text{OA}\sin35^\circ=1.2\sin35^\circ=%s$ m。0.983 m：誤用 $\cos35^\circ$；1.2 m：用 OA 長度；2.09 m：誤用 $1.2\div\sin35^\circ$，不是力臂。' % sf(dd, 3),
    r'The tension acts along AB. The perpendicular from O to AB has length $\text{OA}\sin35^\circ=1.2\sin35^\circ=%s$ m. 0.983 m: $\cos35^\circ$ used; 1.2 m: length OA used; 2.09 m: $1.2\div\sin35^\circ$, not the moment arm.' % sf(dd, 3),
    fig=rope_fig('zh', 1.2, 35, None, '1.2 m', '35$^\\circ$')))
assert sf(Lr / sind(a), 3) == '2.09'

# m20 中：方向盤，一對力
Dm, F = 0.36, 20
M = F * Dm
Q.append(mc(2, T,
    r'一名司機用雙手轉動直徑 0.36 m 的方向盤。兩手分別在方向盤邊緣兩個相對的位置施力，每個力的大小都是 20 N，並與方向盤邊緣相切，兩力方向相反，令方向盤向同一方向轉動。兩個力對方向盤中心的總力矩是多少？',
    r'A driver turns a steering wheel of diameter 0.36 m with both hands. The hands push at two opposite points on the rim, each with a force of 20 N tangent to the rim; the two forces are in opposite directions and both tend to turn the wheel the same way. What is the total moment of the two forces about the centre of the wheel?',
    sf(M, 2) + ' N m', [sf(F * Dm / 2, 2) + ' N m', sf(2 * F * Dm, 3) + ' N m', '0'], 'B',
    r'每個力的力臂是半徑 0.18 m，兩個力矩方向相同：總力矩 $=2\times20\times0.18=%s$ N m。3.6 N m：只計一隻手；14.4 N m：每個力都用直徑作力臂；0：誤以為兩力方向相反便互相抵消。' % sf(M, 2),
    r'Each force has a moment arm equal to the radius, 0.18 m, and both moments are in the same sense: total $=2\times20\times0.18=%s$ N m. 3.6 N m: only one hand counted; 14.4 N m: diameter used for each force; 0: forces in opposite directions wrongly assumed to cancel.' % sf(M, 2)))

# m21 中：角度增大，力矩如何變
Q.append(mc(2, T,
    r'一個大小不變的力 $F$ 作用於一枝可繞 O 轉動的桿的末端。力與桿的夾角 $\theta$ 由 10$^\circ$ 逐漸增大至 90$^\circ$。在這過程中，$F$ 對 O 的力矩如何改變？',
    r'A force $F$ of constant magnitude acts at the end of a rod which can turn about O. The angle $\theta$ between the force and the rod increases gradually from 10$^\circ$ to 90$^\circ$. How does the moment of $F$ about O change during the process?',
    ('一直增大', 'it increases throughout'),
    [('一直減小', 'it decreases throughout'), ('先增大後減小', 'it first increases and then decreases'), ('保持不變', 'it remains unchanged')], 'A',
    r'力矩 $=FL\sin\theta$。$\theta$ 由 10$^\circ$ 增至 90$^\circ$ 時 $\sin\theta$ 一直增大，所以力矩一直增大，在 90$^\circ$（力與桿垂直）時最大。',
    r'Moment $=FL\sin\theta$. As $\theta$ increases from 10$^\circ$ to 90$^\circ$, $\sin\theta$ increases throughout, so the moment increases and is the largest at 90$^\circ$ (force perpendicular to the rod).'))

# m22 難：拉門柄，力與門面成角
Mn, Lh, a = 9.0, 0.75, 40
F = Mn / (Lh * sind(a))
Q.append(mc(3, T,
    r'要拉開一扇門，需要對門鉸產生 9.0 N m 的力矩。門柄與門鉸相距 0.75 m。一名學生拉門柄時，拉力是水平的，但與門面只成 40$^\circ$。他最少要用多大的力才能拉開門？',
    r'A moment of 9.0 N m about the hinges is needed to pull a door open. The handle is 0.75 m from the hinges. A student pulls the handle horizontally, but the pull makes only 40$^\circ$ with the plane of the door. What is the minimum force he must apply to open the door?',
    sf(F, 3) + ' N', [sf(Mn / Lh, 3) + ' N', sf(Mn / (Lh * cosd(a)), 3) + ' N', sf(Mn * Lh / sind(a), 3) + ' N'], 'D',
    r'力臂 $=0.75\sin40^\circ=%s$ m；$F=\dfrac{9.0}{0.75\sin40^\circ}=%s$ N。12.0 N：當作垂直於門施力；15.7 N：誤用 $\cos40^\circ$；10.5 N：誤把力矩乘以距離再除以 $\sin40^\circ$。' % (sf(Lh * sind(a), 3), sf(F, 3)),
    r'Moment arm $=0.75\sin40^\circ=%s$ m; $F=\dfrac{9.0}{0.75\sin40^\circ}=%s$ N. 12.0 N: force taken as perpendicular to the door; 15.7 N: $\cos40^\circ$ used; 10.5 N: moment wrongly multiplied by the distance and divided by $\sin40^\circ$.' % (sf(Lh * sind(a), 3), sf(F, 3))))

# m23 中：車輪三個力判斷
Q.append(mc(2, T,
    r'一個車輪可繞其中心的轉軸轉動。下列哪些作用於車輪邊緣的力會對轉軸產生力矩？\\(1) 與邊緣相切的力\\(2) 沿半徑指向轉軸的力\\(3) 與半徑成 45$^\circ$ 的力',
    r'A wheel can rotate about an axle at its centre. Which of the following forces acting on the rim of the wheel produce a moment about the axle?\\(1) a force tangent to the rim\\(2) a force along a radius towards the axle\\(3) a force at 45$^\circ$ to the radius',
    st('13'), [st('1'), st('12'), st('123')], 'C',
    r'(1) 力臂等於半徑，有力矩。(2) 作用線穿過轉軸，力臂為零，沒有力矩。(3) 力臂 $=r\sin45^\circ$，不是零，有力矩。',
    r'(1) The moment arm equals the radius, so there is a moment. (2) The line of action passes through the axle, so the moment arm and the moment are zero. (3) The moment arm is $r\sin45^\circ\neq0$, so there is a moment.'))

# m24 難：施力角度限制，求扳手最短長度
Mn, F, a = 75, 250, 30
Lmin = Mn / (F * sind(a))
Q.append(mc(3, T,
    r'要扭鬆汽車車輪的一粒螺帽，需要 75 N m 的力矩。由於空間所限，一名技工只能以與扳手手柄成 30$^\circ$ 的方向施力，而他最大只能施加 250 N 的力。他在手柄末端施力，扳手最少要有多長？',
    r'A moment of 75 N m is needed to loosen a wheel nut of a car. Because of limited space, a mechanic can only push at 30$^\circ$ to the handle of the spanner, and the largest force he can exert is 250 N. He pushes at the end of the handle. What is the minimum length of the spanner?',
    sf(Lmin, 2) + ' m', [sf(Mn / F, 2) + ' m', sf(Mn / (F * cosd(a)), 3) + ' m', sf(F * sind(a) / Mn, 2) + ' m'], 'A',
    r'力臂 $=L\sin30^\circ$：$250\times L\sin30^\circ=75$，$L=%s$ m。0.30 m：忽略角度，當作垂直施力；0.346 m：誤用 $\cos30^\circ$；1.7 m：把算式倒轉。' % sf(Lmin, 2),
    r'Moment arm $=L\sin30^\circ$: $250\times L\sin30^\circ=75$, so $L=%s$ m. 0.30 m: angle ignored (force taken as perpendicular); 0.346 m: $\cos30^\circ$ used; 1.7 m: expression inverted.' % sf(Lmin, 2)))

# m25 中：力旋轉成 30°，力矩變一半
Q.append(mc(2, T,
    r'一個力 $F$ 垂直作用於桿上的 P 點，對轉軸 O 的力矩是 $M$。若 $F$ 的大小和作用點不變，但方向改為與 OP 成 30$^\circ$，新的力矩是多少？',
    r'A force $F$ acting perpendicular to a rod at point P has a moment $M$ about the pivot O. If the magnitude and the point of application of $F$ are unchanged but its direction is changed to 30$^\circ$ to OP, what is the new moment?',
    r'$0.5M$', [r'$M$', r'$0.87M$', r'$0.33M$'], 'B',
    r'新力臂 $=\text{OP}\sin30^\circ=0.5\,\text{OP}$，所以新力矩 $=0.5M$。$0.87M$：誤用 $\cos30^\circ$；$M$：誤以為力矩只與力的大小和作用點有關；$0.33M$：把 30$^\circ$ 當作 90$^\circ$ 的三分之一。',
    r'New moment arm $=\text{OP}\sin30^\circ=0.5\,\text{OP}$, so the new moment $=0.5M$. $0.87M$: $\cos30^\circ$ used; $M$: moment wrongly thought to depend only on the magnitude and point of application; $0.33M$: 30$^\circ$ taken as one third of 90$^\circ$.'))

# m26 中：方格三個力判斷
sq_ = 0.1
MP = 20 * 3 * sq_
MQ = 30 * 2 * sq_
Q.append(mc(2, T,
    r'三個力 P、Q 和 R 作用於一塊可繞 O 點轉動的薄板上，如圖所示。P = 20 N（豎直），Q = 30 N（水平），R = 25 N。圖中每格代表 0.1 m。下列哪些描述是正確的？\\(1) P 對 O 的力矩是 6.0 N m。\\(2) Q 對 O 的力矩的大小與 P 的相同。\\(3) R 對 O 的力矩是零。',
    r'Three forces P, Q and R act on a thin plate which can turn about point O, as shown. P = 20 N (vertical), Q = 30 N (horizontal) and R = 25 N. Each square in the figure represents 0.1 m. Which of the following statements are correct?\\(1) The moment of P about O is 6.0 N m.\\(2) The moment of Q about O has the same magnitude as that of P.\\(3) The moment of R about O is zero.',
    st('123'), [st('12'), st('13'), st('3')], 'D',
    r'(1) P 的力臂是水平距離 3 格 = 0.3 m：$20\times0.3=%s$ N m，對。(2) Q 的力臂是豎直距離 2 格 = 0.2 m：$30\times0.2=%s$ N m，對。(3) R 的作用線穿過 O，力矩為零，對。' % (sf(MP, 2), sf(MQ, 2)),
    r'(1) The moment arm of P is the horizontal distance 3 squares = 0.3 m: $20\times0.3=%s$ N m, correct. (2) The moment arm of Q is the vertical distance 2 squares = 0.2 m: $30\times0.2=%s$ N m, correct. (3) The line of action of R passes through O, so its moment is zero, correct.' % (sf(MP, 2), sf(MQ, 2)),
    fig=grid(7, 6, (2, 1), [(5, 4, 0, 1.4, 'P', 'right'), (0, 3, 1.6, 0, 'Q', 'above'), (4, 3, 1.2, 1.2, 'R', 'right')])))

# m27 中：一對力（水龍頭）間接情境 —— 用克計質量
mg_, dcm = 400, 60
M = mg_ / 1000 * g * dcm / 100
Q.append(mc(2, T,
    r'一枝長 60 cm 的水平輕桿一端以鉸鏈連接牆上，另一端掛着一個 400 g 的砝碼。砝碼的重量對鉸鏈的力矩是多少？（取 $g=9.81$ m s$^{-2}$）',
    r'A light horizontal rod 60 cm long is hinged to a wall at one end, and a 400 g mass hangs from the other end. What is the moment of the weight of the mass about the hinge? (Take $g=9.81$ m s$^{-2}$.)',
    NM(M), [NM(0.4 * 0.6), NM(0.4 * g * 60), NM(400 * g * 0.6)], 'C',
    r'重量 $=0.400\times9.81=%s$ N，力矩 $=%s\times0.60=%s$ N m。0.240 N m：漏乘 $g$；235 N m：距離用 cm；2350 N m：質量用 g 而不是 kg。' % (sf(0.4 * g, 3), sf(0.4 * g, 3), sf(M, 3)),
    r'Weight $=0.400\times9.81=%s$ N, moment $=%s\times0.60=%s$ N m. 0.240 N m: $g$ omitted; 235 N m: distance in cm; 2350 N m: mass in g instead of kg.' % (sf(0.4 * g, 3), sf(0.4 * g, 3), sf(M, 3))))

# m28 中：活板門打開時豎直力的力臂
Ld, a, F = 0.90, 50, 50
Q.append(mc(2, T,
    r'一道寬 0.90 m 的活板門以鉸鏈 H 連接地面。一名學生把門的另一邊提起至與水平成 50$^\circ$，並在該邊施加一個 50 N 的豎直向上的力。這個力對 H 的力矩是多少？',
    r'A trapdoor 0.90 m wide is hinged to the floor at H. A student lifts the other edge of the door until the door makes 50$^\circ$ with the horizontal, and applies a vertical upward force of 50 N at that edge. What is the moment of this force about H?',
    NM(F * Ld * cosd(a)), [NM(F * Ld * sind(a)), NM(F * Ld), NM(F * Ld / cosd(a))], 'A',
    r'力是豎直的，力臂是 H 至該邊的水平距離 $=0.90\cos50^\circ=%s$ m，力矩 $=50\times%s=%s$ N m。34.5 N m：誤用 $\sin50^\circ$；45.0 N m：門水平時的力矩；70.0 N m：把 0.90 m 除以 $\cos50^\circ$。' % (sf(Ld * cosd(a), 3), sf(Ld * cosd(a), 3), sf(F * Ld * cosd(a), 3)),
    r'The force is vertical, so the moment arm is the horizontal distance from H to the edge $=0.90\cos50^\circ=%s$ m; moment $=50\times%s=%s$ N m. 34.5 N m: $\sin50^\circ$ used; 45.0 N m: moment when the door is horizontal; 70.0 N m: 0.90 m divided by $\cos50^\circ$.' % (sf(Ld * cosd(a), 3), sf(Ld * cosd(a), 3), sf(F * Ld * cosd(a), 3))))

# m29 難：方格斜力 45°
sq_ = 0.1
F = 20
dd = 4 * sq_ * sind(45)
Q.append(mc(3, T,
    r'一個 20 N 的力作用於一塊可繞 O 點轉動的薄板上的 P 點，力的方向與水平成 45$^\circ$，如圖所示。圖中每格代表 0.1 m。這個力對 O 的力矩是多少？',
    r'A force of 20 N acts at point P on a thin plate which can turn about point O. The force makes 45$^\circ$ with the horizontal, as shown. Each square in the figure represents 0.1 m. What is the moment of the force about O?',
    NM(F * dd), [NM(F * 4 * sq_), NM(F * 2 * sq_), NM(F * 4 * sq_ / sind(45))], 'C',
    r'OP = 0.4 m（水平），力與 OP 成 45$^\circ$，力臂 $=0.4\sin45^\circ=%s$ m，力矩 $=20\times%s=%s$ N m。8.00 N m：用 OP 作力臂；4.00 N m：只取 0.2 m；11.3 N m：把 0.4 m 除以 $\sin45^\circ$。' % (sf(dd, 3), sf(dd, 3), sf(F * dd, 3)),
    r'OP = 0.4 m (horizontal) and the force is at 45$^\circ$ to OP, so the moment arm $=0.4\sin45^\circ=%s$ m and the moment $=20\times%s=%s$ N m. 8.00 N m: OP used as the moment arm; 4.00 N m: 0.2 m used; 11.3 N m: 0.4 m divided by $\sin45^\circ$.' % (sf(dd, 3), sf(dd, 3), sf(F * dd, 3)),
    fig=grid(7, 4, (1, 1), [(5, 1, 1.3, 1.3, '20 N', 'right')], extra=r'\node[below,inner sep=2pt,fill=white] at (3.0,0.55) {P};')))

# m30 難：求角度使兩個力矩相同
F, d1, d2 = 30, 0.50, 0.80
th = math.degrees(math.asin(d1 / d2))
Q.append(mc(3, T,
    r'一枝桿可繞 O 轉動。一個 30 N 的力垂直作用於離 O 0.50 m 的一點。另一個同樣是 30 N 的力作用於離 O 0.80 m 的末端，而兩個力對 O 的力矩大小相同。第二個力與桿的夾角（小於 90$^\circ$）是多少？',
    r'A rod can turn about O. A force of 30 N acts perpendicular to the rod at 0.50 m from O. Another force, also 30 N, acts at the end of the rod, 0.80 m from O, and the two forces have moments of the same magnitude about O. What is the angle (less than 90$^\circ$) between the second force and the rod?',
    sf(th, 3) + r'$^\circ$', [sf(90 - th, 3) + r'$^\circ$', sf(math.degrees(math.atan(d1 / d2)), 3) + r'$^\circ$', r'62.5$^\circ$'], 'B',
    r'$30\times0.50=30\times0.80\sin\theta$，$\sin\theta=0.625$，$\theta=%s^\circ$。51.3$^\circ$：誤用 $\cos\theta$；32.0$^\circ$：誤用 $\tan\theta$；62.5$^\circ$：把比值 0.625 直接當作角度。' % sf(th, 3),
    r'$30\times0.50=30\times0.80\sin\theta$, $\sin\theta=0.625$, $\theta=%s^\circ$. 51.3$^\circ$: $\cos\theta$ used; 32.0$^\circ$: $\tan\theta$ used; 62.5$^\circ$: the ratio 0.625 taken as an angle.' % sf(th, 3)))
assert sf(90 - th, 3) == '51.3' and sf(math.degrees(math.atan(d1 / d2)), 3) == '32.0'

# m31 難：判斷題（作用線上移動、150°、作用線上的點）
Q.append(mc(3, T,
    r'一個力作用於一個可繞 O 轉動的物體上。下列哪些描述是正確的？\\(1) 把力的作用點沿力的作用線移動，力對 O 的力矩不變。\\(2) 力與桿的夾角由 30$^\circ$ 增至 150$^\circ$（作用點不變），力對 O 的力矩會增大。\\(3) 這個力對其作用線上任何一點的力矩都是零。',
    r'A force acts on a body which can turn about O. Which of the following statements are correct?\\(1) If the point of application is moved along the line of action of the force, the moment about O is unchanged.\\(2) If the angle between the force and the rod increases from 30$^\circ$ to 150$^\circ$ (same point of application), the moment about O increases.\\(3) The moment of this force about any point on its line of action is zero.',
    st('13'), [st('12'), st('23'), st('3')], 'A',
    r'(1) 對：作用線不變，O 至作用線的垂直距離不變。(2) 錯：$\sin30^\circ=\sin150^\circ$，力臂相同，力矩大小不變。(3) 對：作用線上的點至作用線的距離為零。',
    r'(1) Correct: the line of action is unchanged, so the perpendicular distance from O is unchanged. (2) Wrong: $\sin30^\circ=\sin150^\circ$, so the moment arm and the magnitude of the moment are the same. (3) Correct: a point on the line of action is at zero distance from it.'))

# m32 難：扳手斜力，求力
Mn, Lw, a = 24, 0.32, 55
F = Mn / (Lw * sind(a))
Q.append(mc(3, T,
    r'一枝長 0.32 m 的扳手，要對螺帽產生 24 N m 的力矩。若在扳手末端施力，而力與手柄成 55$^\circ$，所需的力是多少？',
    r'A moment of 24 N m about a nut is to be produced with a spanner 0.32 m long. If the force is applied at the end of the spanner at 55$^\circ$ to the handle, what force is needed?',
    sf(F, 3) + ' N', [sf(Mn / (Lw * cosd(a)), 3) + ' N', sf(Mn / Lw, 3) + ' N', sf(Mn / Lw * sind(a), 3) + ' N'], 'B',
    r'$24=F\times0.32\sin55^\circ$，$F=%s$ N。131 N：誤用 $\cos55^\circ$；75.0 N：忽略角度；61.4 N：把 $\sin55^\circ$ 乘上而不是除。' % sf(F, 3),
    r'$24=F\times0.32\sin55^\circ$, $F=%s$ N. 131 N: $\cos55^\circ$ used; 75.0 N: angle ignored; 61.4 N: multiplied by $\sin55^\circ$ instead of dividing.' % sf(F, 3)))

# m33 難：曲柄在甚麼角度時力矩是最大值的一半
Q.append(mc(3, T,
    r'單車手在踏板上施加一個大小不變的豎直向下的力。當曲柄與水平成角 $\theta$（踏板在轉軸前方）時，這個力對轉軸的力矩只有曲柄水平時的一半。$\theta$ 是多少？',
    r'A cyclist applies a vertical downward force of constant magnitude on a pedal. When the crank makes an angle $\theta$ with the horizontal (pedal in front of the axle), the moment of the force about the axle is only half of that when the crank is horizontal. What is $\theta$?',
    '60$^\\circ$', ['30$^\\circ$', '45$^\\circ$', '90$^\\circ$'], 'D',
    r'力臂 $=L\cos\theta$，曲柄水平時力臂 $=L$。$\cos\theta=0.5$，$\theta=60^\circ$。30$^\circ$：誤用 $\sin\theta=0.5$；45$^\circ$：誤以為角度一半；90$^\circ$：此時力矩為零。',
    r'Moment arm $=L\cos\theta$; when the crank is horizontal it is $L$. $\cos\theta=0.5$, so $\theta=60^\circ$. 30$^\circ$: $\sin\theta=0.5$ used; 45$^\circ$: half the angle; 90$^\circ$: the moment is then zero.'))

# =====================================================================
# MC：轉向與合力矩（dir）17 題
# =====================================================================
T = 'dir'
SC = 5.0  # 桿圖：每 m 5 cm


def X(m):
    return m * SC


def wheel_top(L, R, forces, extra=''):
    """俯視圖：圓形轉盤，中心 O；forces: (角度位置, 力方向角, 長度, 標籤, 位置)。"""
    s = PIC + r'\filldraw[fill=gray!12,draw=black,thick] (0,0) circle (%.3f);' % R
    s += r'\draw[thick,fill=white] (0,0) circle (0.09); \node[below right,inner sep=2pt] at (0,0) {O};'
    for f in forces:
        pa, fa, ln, lab = f[:4]
        pos = f[4] if len(f) > 4 else None
        px, py = R * cosd(pa), R * sind(pa)
        s += dot(px, py) + arrp(px, py, fa, ln, lab, pos)
    lab = '（俯視圖）' if L == 'zh' else '(top view)'
    s += r'\node[font=\footnotesize] at (0,%.3f) {%s};' % (-R - 0.45, lab)
    return s + extra + END


def signfig(L, Fw, Wt, h, xo, right=True, sc=1.6):
    """路牌：柱底 O，路牌中心高 h (m)，重量作用線在柱右方 xo (m)。"""
    hc, xc = h * sc, xo * sc
    s = PIC + ground(-1.4, 3.4, 0)
    s += r'\draw[line width=3pt] (0,0) -- (0,%.3f);' % (hc + 0.45)
    s += r'\draw[thick,fill=white] (0,0) circle (0.09); \node[below right,inner sep=3pt] at (0.05,-0.15) {O};'
    s += r'\filldraw[fill=gray!15,draw=black,thick] (0.06,%.3f) rectangle (%.3f,%.3f);' % (hc - 0.45, 2 * xc - 0.06, hc + 0.45)
    s += r'\node[font=\footnotesize] at (%.3f,%.3f) {%s};' % (xc, hc + 0.22, W[L]['sign'])
    s += dot(xc, hc)
    if right:
        s += arr(2 * xc - 0.06, hc, 1.3, 0, '%d N' % Fw, 'above')
    else:
        s += r'\draw[->,very thick] (%.3f,%.3f) -- (%.3f,%.3f) node[pos=0,above,inner sep=2pt] {%d N};' % (2 * xc + 1.24, hc, 2 * xc - 0.06, hc, Fw)
    s += arr(xc, hc - 0.45, 0, -1.1, '%d N' % Wt, 'right')
    s += dimv(-0.55, 0, hc, sf(h, 2) + ' m', 'left')
    s += r'\draw[dashed,gray] (%.3f,%.3f) -- (%.3f,%.3f);' % (xc, hc + 0.45, xc, hc + 0.85)
    s += dimh(0, xc, hc + 0.85, sf(xo, 2) + ' m', 'above=4pt')
    return s + END


# d1 易：中點支點，右端向下的力
Q.append(mc(1, T,
    r'一枝輕桿以中點 O 為支點。一個向下的力 $F$ 作用於桿的右端，如圖所示。$F$ 對 O 的力矩的方向是怎樣？',
    r'A light rod is pivoted at its mid-point O. A downward force $F$ acts at the right end of the rod, as shown. What is the sense of the moment of $F$ about O?',
    ('順時針', 'clockwise'), [('逆時針', 'anticlockwise'), ('沒有力矩，因為力是豎直的', 'no moment, because the force is vertical'), ('視乎桿的長度而定', 'it depends on the length of the rod')], 'C',
    r'力作用於支點右方並向下，會令桿的右端向下轉，即順時針。豎直的力只要作用線不穿過支點便有力矩；轉向與桿的長度無關。',
    r'The force acts to the right of the pivot and downwards, turning the right end down, i.e. clockwise. A vertical force has a moment as long as its line of action does not pass through the pivot; the sense does not depend on the length of the rod.',
    fig=beam('zh', -2.4, 2.4, piv=0, Olab='O', forces=[(2.4, 'd', 1.1, '$F$')])))

# d2 易：支點左方向上的力
Q.append(mc(1, T,
    r'一枝水平桿可繞支點 O 轉動。一個向上的力作用於 O 左方的一點。這個力對 O 的力矩的方向是怎樣？',
    r'A horizontal rod can turn about a pivot O. An upward force acts at a point to the left of O. What is the sense of the moment of this force about O?',
    ('順時針', 'clockwise'), [('逆時針', 'anticlockwise'), ('沒有力矩', 'there is no moment'), ('先順時針後逆時針', 'first clockwise, then anticlockwise')], 'A',
    r'向上的力把 O 左方的桿推上，桿的左端向上、右端向下，即順時針。',
    r'The upward force pushes the part of the rod to the left of O upwards, so the left end rises and the right end falls: clockwise.'))

# d3 易：扳手末端向上的力
Q.append(mc(1, T,
    r'下圖中，扳手的手柄由螺帽 O 水平伸向右方，一名學生在手柄末端施加一個豎直向上的力 $F$。從圖中所見，$F$ 對 O 的力矩的方向是怎樣？',
    r'In the figure, the handle of a spanner extends horizontally to the right of the nut O, and a student applies a vertical upward force $F$ at the end of the handle. As seen in the figure, what is the sense of the moment of $F$ about O?',
    ('逆時針', 'anticlockwise'), [('順時針', 'clockwise'), ('沒有力矩，因為 $F$ 與手柄垂直', 'no moment, because $F$ is perpendicular to the handle'), ('沒有力矩，因為 $F$ 是向上的', 'no moment, because $F$ acts upwards')], 'D',
    r'力在 O 的右方向上，令手柄末端向上轉，即逆時針。力與手柄垂直時力矩最大，而不是零。',
    r'The force acts upwards to the right of O, turning the end of the handle upwards, i.e. anticlockwise. A force perpendicular to the handle gives the largest moment, not zero.',
    **figs(spanner, 0, 4.0, 90, '$F$', '0.30 m')))

# d4 易：旋轉盤俯視
Q.append(mc(1, T,
    r'下圖是遊樂場一個旋轉盤的俯視圖，旋轉盤可繞中心 O 轉動。一名小孩在邊緣上的 P 點施加一個與邊緣相切、指向左方的力 $F$。從上方看，$F$ 令旋轉盤向哪個方向轉動？',
    r'The figure shows the top view of a roundabout in a playground, which can turn about its centre O. A child applies a force $F$ at point P on the rim, tangent to the rim and directed to the left. Seen from above, in which sense does $F$ tend to turn the roundabout?',
    ('逆時針', 'anticlockwise'), [('順時針', 'clockwise'), ('不會轉動，因為 $F$ 與半徑垂直', 'it does not turn, because $F$ is perpendicular to the radius'), ('視乎 $F$ 的大小而定', 'it depends on the magnitude of $F$')], 'D',
    r'P 在 O 的正上方（圖中），力指向左方，令旋轉盤由上方往左轉，即逆時針。與半徑垂直（相切）的力力臂最大；轉向與力的大小無關。',
    r'P is directly above O in the figure and the force points to the left, so the rim moves left at the top: anticlockwise. A tangential force has the largest moment arm; the sense does not depend on the magnitude.',
    **figs(wheel_top, 1.4, [(90, 180, 1.3, '$F$', 'above')], extra=r'\node[above right,inner sep=2pt] at (0.05,1.45) {P};')))

# d5 易：右端鉸鏈，左端掛重物
Q.append(mc(1, T,
    r'一枝水平的層板的右端以鉸鏈連接牆壁，層板的左端掛着一個重物。重物的重量對鉸鏈的力矩的方向是怎樣？',
    r'A horizontal shelf is hinged to a wall at its right end, and a load hangs from its left end. What is the sense of the moment of the weight of the load about the hinge?',
    ('逆時針', 'anticlockwise'), [('順時針', 'clockwise'), ('沒有力矩，因為重量是豎直的', 'no moment, because the weight is vertical'), ('沒有力矩，因為層板是水平的', 'no moment, because the shelf is horizontal')], 'C',
    r'重量向下作用於鉸鏈左方，令層板的左端向下轉，即逆時針。',
    r'The weight acts downwards to the left of the hinge, turning the left end down: anticlockwise.'))

# d6 中：兩個向下的力，合力矩
Ma, Mb = 20 * 0.50, 15 * 0.40
net = Ma - Mb
Q.append(mc(2, T,
    r'一枝輕桿可繞支點 O 轉動。一個 20 N 的力向下作用於 O 左方 0.50 m 處，一個 15 N 的力向下作用於 O 右方 0.40 m 處，如圖所示。兩個力對 O 的合力矩是多少？',
    r'A light rod can turn about a pivot O. A downward force of 20 N acts 0.50 m to the left of O, and a downward force of 15 N acts 0.40 m to the right of O, as shown. What is the net moment of the two forces about O?',
    mcw(net, False), [mcw(net, True), mcw(Ma + Mb, False), mcw(Ma + Mb, True)], 'B',
    r'20 N：逆時針力矩 $=20\times0.50=%s$ N m；15 N：順時針力矩 $=15\times0.40=%s$ N m。合力矩 $=10-6=%s$ N m，逆時針。16 N m：沒有考慮兩個力矩方向相反。' % (sf(Ma, 2), sf(Mb, 2), sf(net, 2)),
    r'20 N: anticlockwise moment $=20\times0.50=%s$ N m; 15 N: clockwise moment $=15\times0.40=%s$ N m. Net moment $=10-6=%s$ N m, anticlockwise. 16 N m: the opposite senses are ignored.' % (sf(Ma, 2), sf(Mb, 2), sf(net, 2)),
    fig=beam('zh', X(-0.65), X(0.55), piv=0, Olab='O', forces=[(X(-0.5), 'd', 1.1, '20 N'), (X(0.4), 'd', 1.1, '15 N')],
             dims=[(X(-0.5), 0, '0.50 m', -1.0), (0, X(0.4), '0.40 m', -1.0)])))

# d7 中：三個力（一個向上）
c1, c2, c3 = 12 * 0.6, 8 * 0.3, 10 * 0.8   # 逆、順、順
net = c2 + c3 - c1
Q.append(mc(2, T,
    r'一枝輕桿可繞支點 O 轉動。三個豎直的力作用於桿上：12 N 向下，在 O 左方 0.60 m；8.0 N 向上，在 O 左方 0.30 m；10 N 向下，在 O 右方 0.80 m，如圖所示。三個力對 O 的合力矩是多少？',
    r'A light rod can turn about a pivot O. Three vertical forces act on it: 12 N downwards at 0.60 m to the left of O; 8.0 N upwards at 0.30 m to the left of O; 10 N downwards at 0.80 m to the right of O, as shown. What is the net moment of the three forces about O?',
    mcw(net, True), [mcw(c1 + c2 - c3, False), mcw(c1 + c2 + c3, True), mcw(net, False)], 'C',
    r'12 N：逆時針 $7.2$ N m；8.0 N 向上作用於 O 左方：順時針 $2.4$ N m；10 N：順時針 $8.0$ N m。合力矩 $=2.4+8.0-7.2=%s$ N m，順時針。1.6 N m 逆時針：誤把向上的 8.0 N 當作逆時針；17.6 N m：沒有考慮方向。' % sf(net, 2),
    r'12 N: anticlockwise 7.2 N m; 8.0 N upwards to the left of O: clockwise 2.4 N m; 10 N: clockwise 8.0 N m. Net $=2.4+8.0-7.2=%s$ N m, clockwise. 1.6 N m anticlockwise: the upward 8.0 N wrongly taken as anticlockwise; 17.6 N m: senses ignored.' % sf(net, 2),
    fig=beam('zh', X(-0.75), X(0.9), piv=0, Olab='O',
             forces=[(X(-0.6), 'd', 1.1, '12 N'), (X(-0.3), 'u', 1.1, '8.0 N'), (X(0.8), 'd', 1.1, '10 N')],
             dims=[(X(-0.6), 0, '0.60 m', -1.0), (X(-0.3), 0, '0.30 m', -1.75), (0, X(0.8), '0.80 m', -1.0)])))

# d8 中：方格，哪些力產生順時針力矩
Q.append(mc(2, T,
    r'三個力 $F_1$、$F_2$ 和 $F_3$ 作用於一塊可繞 O 點轉動的薄板上，如圖所示。哪些力對 O 產生順時針力矩？',
    r'Three forces $F_1$, $F_2$ and $F_3$ act on a thin plate which can turn about point O, as shown. Which of the forces produce a clockwise moment about O?',
    ('只有 $F_1$ 和 $F_3$', '$F_1$ and $F_3$ only'),
    [('只有 $F_1$', '$F_1$ only'), ('只有 $F_2$', '$F_2$ only'), ('只有 $F_2$ 和 $F_3$', '$F_2$ and $F_3$ only')], 'D',
    r'$F_1$ 向右作用於 O 的上方，令板順時針轉；$F_2$ 向上作用於 O 的右方，令板逆時針轉；$F_3$ 向上作用於 O 的左方，令板順時針轉。',
    r'$F_1$ acts to the right above O, turning the plate clockwise; $F_2$ acts upwards to the right of O, turning it anticlockwise; $F_3$ acts upwards to the left of O, turning it clockwise.',
    fig=grid(7, 6, (3, 2), [(2, 5, 1.6, 0, '$F_1$', 'above'), (6, 2, 0, 1.6, '$F_2$', 'right'), (1, 1, 0, 1.6, '$F_3$', 'left')])))

# d9 中：在 P 施力，哪個方向逆時針力矩最大
Q.append(mc(2, T,
    r'一塊薄板可繞 O 點轉動。一名學生想在 P 點施加一個大小固定的力，對 O 產生最大的逆時針力矩，如圖所示。他應沿哪個方向施力？',
    r'A thin plate can turn about point O. A student wants to apply a force of fixed magnitude at point P to produce the largest anticlockwise moment about O, as shown. In which direction should he apply the force?',
    ('與 OP 垂直，指向左上方', 'perpendicular to OP, towards the upper left'),
    [('豎直向上', 'vertically upwards'), ('水平向左', 'horizontally to the left'), ('沿 PO 指向 O', 'along PO towards O')], 'A',
    r'力與 OP 垂直時，力臂等於 OP（5 格），是最大值。豎直向上時力臂只有 3 格；水平向左時只有 4 格；沿 PO 時力臂為零。',
    r'When the force is perpendicular to OP the moment arm equals OP (5 squares), the maximum. Vertically upwards the moment arm is only 3 squares; horizontally to the left only 4 squares; along PO it is zero.',
    fig=grid(6, 6, (1, 1), [], extra=r'\draw[dashed] (0.6,0.6) -- (2.4,3.0); \fill (2.4,3.0) circle (1.8pt); \node[right,inner sep=3pt,fill=white] at (2.45,3.0) {P};')))

# d10 中：反轉力的方向
Q.append(mc(2, T,
    r'一個力作用於一枝可繞 O 轉動的桿上，對 O 產生 6.0 N m 的順時針力矩。若力的大小和作用點不變，但方向反轉，下列哪些描述是正確的？\\(1) 力臂不變。\\(2) 力矩變為 6.0 N m 逆時針。\\(3) 力矩變為零。',
    r'A force acting on a rod which can turn about O produces a clockwise moment of 6.0 N m about O. If the magnitude and point of application are unchanged but the direction of the force is reversed, which of the following statements are correct?\\(1) The moment arm is unchanged.\\(2) The moment becomes 6.0 N m anticlockwise.\\(3) The moment becomes zero.',
    st('12'), [st('1'), st('2'), st('13')], 'C',
    r'反轉力的方向，作用線不變，力臂不變，力矩大小不變，但方向相反：6.0 N m 逆時針。所以 (1)、(2) 對，(3) 錯。',
    r'Reversing the force keeps the same line of action, so the moment arm and the magnitude of the moment are unchanged but the sense is reversed: 6.0 N m anticlockwise. (1) and (2) are correct; (3) is wrong.'))

# d11 難：一個向上的力 + 一個斜力
Mu = 30 * 0.8
Ms = 50 * 1.2 * sind(30)
net = Mu - Ms
Q.append(mc(3, T,
    r'一枝長 1.2 m 的輕桿左端以鉸鏈連接牆上 O 點，桿保持水平。一個 30 N 的豎直向上的力作用於離 O 0.80 m 處；一個 50 N 的力作用於桿的右端，方向指向右下方，與桿成 30$^\circ$，如圖所示。兩個力對 O 的合力矩是多少？',
    r'A light rod 1.2 m long is hinged to a wall at O at its left end and is horizontal. A vertical upward force of 30 N acts at 0.80 m from O; a force of 50 N acts at the right end, directed down to the right at 30$^\circ$ to the rod, as shown. What is the net moment of the two forces about O?',
    mcw(Ms - Mu, True), [mcw(Ms - Mu, False), mcw(50 * 1.2 * cosd(30) - Mu, True), mcw(50 * 1.2 - Mu, True)], 'A',
    r'30 N：逆時針 $30\times0.80=24$ N m；50 N：順時針 $50\times1.2\sin30^\circ=30$ N m。合力矩 $=30-24=6.0$ N m，順時針。6.0 N m（逆時針）：方向弄錯；27.96 N m（順時針）：誤用 $\cos30^\circ$；36 N m：忽略角度。'.replace('27.96', sf(50 * 1.2 * cosd(30) - 24, 2)),
    r'30 N: anticlockwise $30\times0.80=24$ N m; 50 N: clockwise $50\times1.2\sin30^\circ=30$ N m. Net $=30-24=6.0$ N m, clockwise. 6.0 N m anticlockwise: wrong sense; 28 N m: $\cos30^\circ$ used; 36 N m: angle ignored.',
    fig=beam('zh', 0, X(1.2) * 0.9, hingewall='left', Olab='O',
             forces=[(X(0.8) * 0.9, 'u', 1.1, '30 N'), (X(1.2) * 0.9, -30, 1.4, '50 N', 'below')],
             dims=[(0, X(0.8) * 0.9, '0.80 m', -1.0), (0, X(1.2) * 0.9, '1.2 m', -1.6)],
             ) .replace(END, angarc(X(1.2) * 0.9, 0, -30, 0, 0.7, '30$^\\circ$', 1.0) + r'\draw[dashed,gray] (%.3f,0) -- (%.3f,0);' % (X(1.2) * 0.9, X(1.2) * 0.9 + 1.0) + END)))

# d12 難：一對力，對不同點的合力矩
Q.append(mc(3, T,
    r'兩個大小都是 $F$ 的平行力作用於一枝桿上，兩力方向相反，作用線相距 $d$。下列哪些描述是正確的？\\(1) 兩個力的合力是零。\\(2) 兩個力對兩條作用線之間中點的合力矩是 $Fd$。\\(3) 兩個力對其中一個力的作用點的合力矩是零。',
    r'Two parallel forces, each of magnitude $F$, act on a rod in opposite directions. Their lines of action are a distance $d$ apart. Which of the following statements are correct?\\(1) The resultant of the two forces is zero.\\(2) The net moment of the two forces about the mid-point between their lines of action is $Fd$.\\(3) The net moment of the two forces about the point of application of one of the forces is zero.',
    st('12'), [st('1'), st('13'), st('123')], 'B',
    r'(1) 對：大小相等、方向相反。(2) 對：每個力力臂 $\frac{d}{2}$，兩個力矩同向，合共 $Fd$。(3) 錯：該力的力矩為零，但另一個力的力矩是 $Fd$，所以合力矩是 $Fd$。',
    r'(1) Correct: equal and opposite. (2) Correct: each moment arm is $\frac{d}{2}$ and both moments are in the same sense, giving $Fd$. (3) Wrong: that force has zero moment, but the other force has moment $Fd$, so the net moment is $Fd$.'))

# d13 中：路牌受風力及重量
Mw = 120 * 2.4
Mg = 80 * 0.50
Q.append(mc(2, T,
    r'一個路牌裝在一條豎直柱上，柱的底部 O 固定於地面。風對路牌施加一個 120 N 的水平力（向右），作用點在 O 上方 2.4 m。路牌重 80 N，其重量的作用線在柱的右方 0.50 m，如圖所示。兩個力對 O 的合力矩是多少？',
    r'A road sign is mounted on a vertical post whose base O is fixed to the ground. The wind exerts a horizontal force of 120 N (to the right) on the sign, acting 2.4 m above O. The sign weighs 80 N and the line of action of its weight is 0.50 m to the right of the post, as shown. What is the net moment of the two forces about O?',
    mcw(Mw + Mg, True, 3), [mcw(Mw - Mg, True, 3), mcw(Mw + Mg, False, 3), mcw(120 * 0.5 + 80 * 2.4, True, 3)], 'D',
    r'風力向右作用於 O 上方：順時針 $120\times2.4=%s$ N m；重量向下作用於 O 右方：順時針 $80\times0.50=%s$ N m。兩者同向，合力矩 $=%s$ N m，順時針。248 N m：誤以為兩個力矩方向相反；252 N m：把兩個力臂對調。' % (sf(Mw, 3), sf(Mg, 2), sf(Mw + Mg, 3)),
    r'The wind acts to the right above O: clockwise $120\times2.4=%s$ N m; the weight acts downwards to the right of O: clockwise $80\times0.50=%s$ N m. Same sense, so net $=%s$ N m clockwise. 248 N m: senses wrongly taken as opposite; 252 N m: the two moment arms interchanged.' % (sf(Mw, 3), sf(Mg, 2), sf(Mw + Mg, 3)),
    **figs(lambda L: signfig(L, 120, 80, 2.4, 0.5, right=True))))

# d14 中：單車兩隻腳
Q.append(mc(2, T,
    r'從單車的右邊看，兩邊曲柄都水平：右踏板在轉軸前方，左踏板在轉軸後方。單車手兩隻腳都向下壓踏板。下列哪些描述是正確的？\\(1) 右腳的力對轉軸產生順時針力矩（從右邊看，單車向右行）。\\(2) 左腳的力對轉軸產生逆時針力矩。\\(3) 若兩隻腳的力大小相同，合力矩為零。',
    r'Viewed from the right-hand side of a bicycle, both cranks are horizontal: the right pedal is in front of the axle and the left pedal is behind it. The cyclist pushes down on both pedals. Which of the following statements are correct?\\(1) The force of the right foot produces a clockwise moment about the axle (viewed from the right, the bicycle moving to the right).\\(2) The force of the left foot produces an anticlockwise moment.\\(3) If the two forces are equal in magnitude, the net moment is zero.',
    st('123'), [st('1'), st('12'), st('13')], 'D',
    r'右踏板在轉軸前方（右方）受向下的力：順時針。左踏板在轉軸後方（左方）受向下的力：逆時針。兩力相等、力臂相同時，兩個力矩互相抵消，合力矩為零。所以騎單車時要提起後面那隻腳，不要把重量壓在上面。',
    r'The right pedal is in front of (to the right of) the axle and pushed down: clockwise. The left pedal is behind (to the left of) the axle and pushed down: anticlockwise. With equal forces and equal moment arms the moments cancel, so the net moment is zero. This is why the rear foot should not press down.'))

# d15 中：作用於 O 右方的力
Q.append(mc(2, T,
    r'一枝水平桿可繞其左端 O 轉動。一個力作用於 O 右方的桿上 P 點。下列哪些力會對 O 產生逆時針力矩？\\(1) 豎直向上的力\\(2) 豎直向下的力\\(3) 沿桿水平指向 O 的力',
    r'A horizontal rod can turn about its left end O. A force acts at point P on the rod to the right of O. Which of the following forces produce an anticlockwise moment about O?\\(1) a vertical upward force\\(2) a vertical downward force\\(3) a horizontal force along the rod towards O',
    st('1'), [st('2'), st('3'), st('13')], 'A',
    r'(1) 向上的力在 O 右方，令桿逆時針轉。(2) 向下的力令桿順時針轉。(3) 沿桿的力作用線穿過 O，沒有力矩。',
    r'(1) An upward force to the right of O turns the rod anticlockwise. (2) A downward force turns it clockwise. (3) A force along the rod passes through O and has no moment.'))

# d16 難：已知合力矩求 F
Mcw = 25 * 0.40
net = 5.0
F = (Mcw + net) / 0.60
Q.append(mc(3, T,
    r'一枝輕桿可繞支點 O 轉動。一個 25 N 的力向下作用於 O 右方 0.40 m，另一個力 $F$ 向上作用於 O 右方 0.60 m。若兩個力對 O 的合力矩是 5.0 N m 逆時針，$F$ 是多少？',
    r'A light rod can turn about a pivot O. A force of 25 N acts downwards at 0.40 m to the right of O, and a force $F$ acts upwards at 0.60 m to the right of O. If the net moment of the two forces about O is 5.0 N m anticlockwise, what is $F$?',
    sf(F, 3) + ' N', [sf((Mcw - net) / 0.60, 3) + ' N', sf(Mcw / 0.60, 3) + ' N', sf((Mcw + net) / 0.40, 3) + ' N'], 'C',
    r'25 N：順時針 10 N m；$F$：逆時針 $0.60F$。$0.60F-10=5.0$，$F=%s$ N。8.33 N：把合力矩當作順時針；16.7 N：合力矩為零時的 $F$；37.5 N：力臂用錯。' % sf(F, 3),
    r'25 N: clockwise 10 N m; $F$: anticlockwise $0.60F$. $0.60F-10=5.0$, $F=%s$ N. 8.33 N: net moment taken as clockwise; 16.7 N: the value of $F$ for zero net moment; 37.5 N: wrong moment arm.' % sf(F, 3)))

# d17 難：方格三個力合力矩
sq_ = 0.1
m1_ = 10 * 2 * sq_      # 逆
m2_ = 20 * 3 * sq_      # 順
m3_ = 15 * 2 * sq_      # 逆
net = m2_ - m1_ - m3_
Q.append(mc(3, T,
    r'三個力作用於一塊可繞 O 點轉動的薄板上，如圖所示：$F_1=10$ N（豎直向上）、$F_2=20$ N（水平向右）、$F_3=15$ N（豎直向下）。圖中每格代表 0.1 m。三個力對 O 的合力矩是多少？',
    r'Three forces act on a thin plate which can turn about point O, as shown: $F_1=10$ N (vertically upwards), $F_2=20$ N (horizontally to the right) and $F_3=15$ N (vertically downwards). Each square in the figure represents 0.1 m. What is the net moment of the three forces about O?',
    mcw(net, True), [mcw(net, False), mcw(m1_ + m2_ + m3_, True), mcw(m1_ + m3_, False)], 'D',
    r'$F_1$：O 右方 2 格向上，逆時針 $10\times0.2=2.0$ N m；$F_2$：O 上方 3 格向右，順時針 $20\times0.3=6.0$ N m；$F_3$：O 左方 2 格向下，逆時針 $15\times0.2=3.0$ N m。合力矩 $=6.0-2.0-3.0=%s$ N m，順時針。11 N m：沒有考慮方向；5.0 N m 逆時針：漏了 $F_2$。' % sf(net, 2),
    r'$F_1$: 2 squares to the right of O, upwards: anticlockwise $10\times0.2=2.0$ N m; $F_2$: 3 squares above O, to the right: clockwise $20\times0.3=6.0$ N m; $F_3$: 2 squares to the left of O, downwards: anticlockwise $15\times0.2=3.0$ N m. Net $=6.0-2.0-3.0=%s$ N m, clockwise. 11 N m: senses ignored; 5.0 N m anticlockwise: $F_2$ omitted.' % sf(net, 2),
    fig=grid(7, 6, (3, 1), [(5, 1, 0, 1.4, '$F_1$', 'right'), (2, 4, 1.6, 0, '$F_2$', 'above'), (1, 2, 0, -1.4, '$F_3$', 'left')])))

# =====================================================================
# SQ：力矩的定義（moment）20 題
# =====================================================================
T = 'moment'

# q1 易：扳手
F, d = 35, 0.28
Q.append(sq(1, T,
    r'一名學生用扳手扭螺帽 O。他在扳手末端施加一個 35 N 的力，力與手柄垂直，施力點與 O 相距 0.28 m，如圖所示。',
    r'A student turns a nut O with a spanner. He applies a force of 35 N at the end of the spanner, perpendicular to the handle, 0.28 m from O, as shown.',
    [P(1, 2, r'寫出「力臂」的意思。', r'State what is meant by the "moment arm".',
       r'由轉軸（O）至力的作用線的垂直距離。', r'The perpendicular distance from the pivot (O) to the line of action of the force.', '1'),
     P(2, 3, r'求這個力對 O 的力矩。', r'Find the moment of the force about O.',
       r'力矩 $=Fd=35\times0.28$ (1M) $=%s$ N m (1A)' % sf(F * d, 3), r'Moment $=Fd=35\times0.28$ (1M) $=%s$ N m (1A)' % sf(F * d, 3), '1M+1A'),
     P(1, 2, r'若他在手柄中點施加相同的力（仍與手柄垂直），力矩變為多少？', r'If he applies the same force at the middle of the handle (still perpendicular), what will the moment become?',
       r'$35\times0.14=%s$ N m（力臂減半，力矩減半）(1A)' % sf(F * d / 2, 3), r'$35\times0.14=%s$ N m (moment arm halved, moment halved) (1A)' % sf(F * d / 2, 3), '1A')],
    **figs(spanner, 0, 4.2, -90, '35 N', '0.28 m')))

# q2 易：門
F, d = 15, 0.80
Q.append(sq(1, T,
    r'下圖是一扇門的俯視圖，門可繞門鉸 H 轉動。一名學生在離 H 0.80 m 的門邊施加一個 15 N 的水平力，力與門垂直。',
    r'The figure shows the top view of a door which can turn about its hinge H. A student applies a horizontal force of 15 N at the edge of the door 0.80 m from H, perpendicular to the door.',
    [P(2, 3, r'求這個力對 H 的力矩。', r'Find the moment of the force about H.',
       r'力矩 $=15\times0.80$ (1M) $=%s$ N m (1A)' % sf(F * d, 3), r'Moment $=15\times0.80$ (1M) $=%s$ N m (1A)' % sf(F * d, 3), '1M+1A'),
     P(2, 3, r'若改在離 H 0.20 m 處推門，要產生相同的力矩，所需的力是多少？', r'If the door is pushed at 0.20 m from H instead, what force is needed to produce the same moment?',
       r'$F\times0.20=12.0$ (1M)，$F=%s$ N (1A)' % sf(F * d / 0.2, 2), r'$F\times0.20=12.0$ (1M), $F=%s$ N (1A)' % sf(F * d / 0.2, 2), '1M+1A'),
     P(1, 2, r'由此解釋為何在近門鉸處推門會較吃力。', r'Hence explain why it is harder to push a door near its hinge.',
       r'近門鉸處力臂較小，要產生相同的力矩便要較大的力。(1)', r'Near the hinge the moment arm is smaller, so a larger force is needed for the same moment. (1)', '1')],
    **figs(topdoor, 4.0, [(4.0, -90, 1.2, '15 N', 'below')], dims=[(0, 4.0, '0.80 m', 0.6)])))

# q3 中：單車曲柄
F, Lc, a = 350, 0.17, 30
M0 = F * Lc
dd = Lc * cosd(a)


def crank(L, ang, Lc, Flab, Llab, alab, sc=10.0):
    ex, ey = Lc * sc * cosd(ang), Lc * sc * sind(ang)
    s = PIC + r'\draw[thick] (0,0) circle (0.45);'
    s += r'\draw[line width=3pt] (0,0) -- (%.3f,%.3f);' % (ex, ey)
    s += r'\draw[thick,fill=white] (0,0) circle (0.09); \node[above left,inner sep=3pt] at (0,0) {O};'
    s += r'\filldraw[fill=gray!40,draw=black] (%.3f,%.3f) rectangle (%.3f,%.3f);' % (ex - 0.35, ey - 0.08, ex + 0.35, ey + 0.08)
    s += r'\draw[dashed,gray] (0,0) -- (%.3f,0);' % (ex + 0.9)
    s += angarc(0, 0, min(0, ang), max(0, ang), 0.6, alab, 0.95)
    s += arr(ex, ey + 1.3, 0, -1.22, None)
    s += r'\node[above,inner sep=2pt] at (%.3f,%.3f) {%s};' % (ex, ey + 1.3, Flab)
    nx, ny = sind(ang) * 0.4, -cosd(ang) * 0.4
    s += r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (%.3f,%.3f) -- (%.3f,%.3f) node[midway,below left,inner sep=1pt] {%s};' % (-nx * 0 + nx, ny, ex + nx, ey + ny, Llab)
    s += r'\node[right,inner sep=4pt] at (%.3f,%.3f) {%s};' % (ex + 0.35, ey, W[L]['pedal'])
    return s + END


Q.append(sq(2, T,
    r'一架單車的曲柄長 0.17 m。單車手在踏板上施加一個 350 N 的豎直向下的力。圖中曲柄在轉軸 O 的前方，並在水平線下 30$^\circ$。',
    r'The crank of a bicycle is 0.17 m long. The cyclist applies a vertical downward force of 350 N on the pedal. In the figure the crank is in front of the axle O and 30$^\circ$ below the horizontal.',
    [P(1, 2, r'曲柄水平時，求這個力對 O 的力矩。', r'Find the moment of the force about O when the crank is horizontal.',
       r'$350\times0.17=%s$ N m (1A)' % sf(M0, 3), r'$350\times0.17=%s$ N m (1A)' % sf(M0, 3), '1A'),
     P(3, 4, r'在圖中的位置，求這個力的力臂及對 O 的力矩。', r'In the position shown, find the moment arm of the force and its moment about O.',
       r'力臂 = 水平距離 $=0.17\cos30^\circ$ (1M) $=%s$ m (1A)；力矩 $=350\times%s=%s$ N m (1A)' % (sf(dd, 3), sf(dd, 3), sf(F * dd, 3)),
       r'Moment arm = horizontal distance $=0.17\cos30^\circ$ (1M) $=%s$ m (1A); moment $=350\times%s=%s$ N m (1A)' % (sf(dd, 3), sf(dd, 3), sf(F * dd, 3)), '1M+1A+1A'),
     P(1, 2, r'曲柄在哪個位置時，這個豎直力的力矩是零？解釋你的答案。', r'In which position of the crank is the moment of this vertical force zero? Explain your answer.',
       r'曲柄豎直（踏板在最高點或最低點）時，力的作用線穿過 O，力臂為零。(1)', r'When the crank is vertical (pedal at the top or bottom), the line of action passes through O, so the moment arm is zero. (1)', '1')],
    **figs(crank, -30, 0.17, '350 N', '0.17 m', '30$^\\circ$')))

# q4 中：牆上斜臂掛燈
Lc, a, Wl = 1.8, 25, 45
d1 = Lc * cosd(a)
d2 = Lc * cosd(40)
Q.append(sq(2, T,
    r'一枝輕身斜臂以鉸鏈連接牆上 O 點，斜臂長 1.8 m，與水平成 25$^\circ$。一盞重 45 N 的燈掛在斜臂末端，如圖所示。',
    r'A light inclined arm is hinged to a wall at O. The arm is 1.8 m long and makes 25$^\circ$ with the horizontal. A lamp of weight 45 N hangs from the end of the arm, as shown.',
    [P(2, 3, r'求 O 至燈的重量的作用線的垂直距離。', r'Find the perpendicular distance from O to the line of action of the weight of the lamp.',
       r'重量豎直，垂直距離 = 水平距離 $=1.8\cos25^\circ$ (1M) $=%s$ m (1A)' % sf(d1, 3), r'The weight is vertical, so the distance is horizontal: $1.8\cos25^\circ$ (1M) $=%s$ m (1A)' % sf(d1, 3), '1M+1A'),
     P(1, 2, r'求燈的重量對 O 的力矩。', r'Find the moment of the weight of the lamp about O.',
       r'$45\times%s=%s$ N m (1A)' % (sf(d1, 3), sf(Wl * d1, 3)), r'$45\times%s=%s$ N m (1A)' % (sf(d1, 3), sf(Wl * d1, 3)), '1A'),
     P(2, 3, r'若把斜臂升高至與水平成 40$^\circ$，燈的重量對 O 的力矩會增大還是減小？計算新的力矩以支持你的答案。', r'If the arm is raised to 40$^\circ$ above the horizontal, will the moment of the weight of the lamp about O increase or decrease? Calculate the new moment to support your answer.',
       r'新力矩 $=45\times1.8\cos40^\circ=%s$ N m (1M)；減小，因為水平距離（力臂）變小。(1A)' % sf(Wl * d2, 3), r'New moment $=45\times1.8\cos40^\circ=%s$ N m (1M); it decreases because the horizontal distance (moment arm) becomes smaller. (1A)' % sf(Wl * d2, 3), '1M+1A')],
    **figs(tiltrod, 25, 4.0, [(1.0, -90, 1.2, '45 N', 'below')], '1.8 m', base='wall', alab='25$^\\circ$')))

# q5 中：方格，P、Q
sq_ = 0.1
MP, MQ = 25 * 4 * sq_, 18 * 3 * sq_
OQ = math.hypot(2, 3) * sq_
Q.append(sq(2, T,
    r'兩個力 P 和 Q 作用於一塊可繞 O 點轉動的薄板上，如圖所示。P = 25 N（豎直向下），Q = 18 N（水平向左）。圖中每格代表 0.1 m。',
    r'Two forces P and Q act on a thin plate which can turn about point O, as shown. P = 25 N (vertically downwards) and Q = 18 N (horizontally to the left). Each square in the figure represents 0.1 m.',
    [P(2, 3, r'求 P 對 O 的力矩。', r'Find the moment of P about O.',
       r'力臂 = 水平距離 4 格 = 0.4 m (1M)；力矩 $=25\times0.4=%s$ N m (1A)' % sf(MP, 2), r'Moment arm = horizontal distance 4 squares = 0.4 m (1M); moment $=25\times0.4=%s$ N m (1A)' % sf(MP, 2), '1M+1A'),
     P(2, 3, r'求 Q 對 O 的力矩。', r'Find the moment of Q about O.',
       r'力臂 = 豎直距離 3 格 = 0.3 m (1M)；力矩 $=18\times0.3=%s$ N m (1A)' % sf(MQ, 2), r'Moment arm = vertical distance 3 squares = 0.3 m (1M); moment $=18\times0.3=%s$ N m (1A)' % sf(MQ, 2), '1M+1A'),
     P(1, 2, r'一名學生以「Q × Q 的作用點與 O 的距離」計算 Q 的力矩，得出 %s N m。解釋他錯在哪裏。' % sf(18 * OQ, 3),
       r'A student calculates the moment of Q as "Q × distance from O to the point of application of Q" and gets %s N m. Explain his mistake.' % sf(18 * OQ, 3),
       r'力臂應是 O 至力的作用線的垂直距離，而不是 O 至作用點的距離（Q 與該連線不垂直）。(1)', r'The moment arm should be the perpendicular distance from O to the line of action, not the distance from O to the point of application (Q is not perpendicular to that line). (1)', '1')],
    fig=grid(7, 5, (1, 1), [(5, 3, 0, -1.4, 'P', 'right'), (3, 4, -1.6, 0, 'Q', 'above')])))

# q6 中：扳手斜力 60°
F, Lw, a = 80, 0.25, 60
Fp = F * sind(a)
dd = Lw * sind(a)
Q.append(sq(2, T,
    r'一名技工在一枝長 0.25 m 的扳手末端施加一個 80 N 的力，力與手柄成 60$^\circ$，如圖所示。',
    r'A mechanic applies a force of 80 N at the end of a spanner 0.25 m long. The force makes 60$^\circ$ with the handle, as shown.',
    [P(1, 2, r'求這個力垂直於手柄的分量。', r'Find the component of the force perpendicular to the handle.',
       r'$80\sin60^\circ=%s$ N (1A)' % sf(Fp, 3), r'$80\sin60^\circ=%s$ N (1A)' % sf(Fp, 3), '1A'),
     P(1, 2, r'由此求這個力對螺帽 O 的力矩。', r'Hence find the moment of the force about the nut O.',
       r'$%s\times0.25=%s$ N m（平行於手柄的分量穿過 O，沒有力矩）(1A)' % (sf(Fp, 3), sf(F * dd, 3)), r'$%s\times0.25=%s$ N m (the component along the handle passes through O and has no moment) (1A)' % (sf(Fp, 3), sf(F * dd, 3)), '1A'),
     P(2, 3, r'用另一個方法：先求 O 至力的作用線的垂直距離，再求力矩，以驗證 (b) 的答案。', r'Use another method: find the perpendicular distance from O to the line of action of the force first, and then the moment, to check the answer to (b).',
       r'垂直距離 $=0.25\sin60^\circ=%s$ m (1M)；力矩 $=80\times%s=%s$ N m，與 (b) 相同 (1A)' % (sf(dd, 3), sf(dd, 3), sf(F * dd, 3)),
       r'Perpendicular distance $=0.25\sin60^\circ=%s$ m (1M); moment $=80\times%s=%s$ N m, same as in (b) (1A)' % (sf(dd, 3), sf(dd, 3), sf(F * dd, 3)), '1M+1A')],
    **figs(spanner, 0, 4.2, -60, '80 N', '0.25 m', alab='60$^\\circ$')))

# q7 易：數據表
ds = [0.10, 0.20, 0.25, 0.40, 0.50]
Fs = [12.0, 6.0, 4.8, 3.0, 2.4]
prod = [a * b for a, b in zip(ds, Fs)]
assert all(abs(p - 1.2) < 1e-9 for p in prod)
Q.append(sq(1, T,
    r'一名學生在一扇可繞門鉸轉動的門上不同位置，用彈簧秤垂直於門拉動，記錄剛好能令門開始轉動的拉力 $F$ 及拉力作用點與門鉸的距離 $d$，結果如下表。',
    r'A student pulls a door, which can turn about its hinges, with a spring balance perpendicular to the door at different positions. He records the pull $F$ that just starts the door turning and the distance $d$ of the point of pull from the hinges. The results are shown in the table.',
    [P(2, 3, r'計算每組數據的 $F\times d$。', r'Calculate $F\times d$ for each set of data.',
       r'把每組的 $F$ 乘以 $d$，例如 $12.0\times0.10$ (1M)；每組都是 1.2 N m (1A)', r'Multiply $F$ by $d$ for each set, e.g. $12.0\times0.10$ (1M); each gives 1.2 N m (1A)', '1M+1A'),
     P(1, 2, r'從結果可得出甚麼結論？', r'What conclusion can be drawn from the results?',
       r'令門開始轉動所需的力矩是固定的（約 1.2 N m）／$F$ 與 $d$ 成反比。(1)', r'The moment needed to start the door turning is constant (about 1.2 N m) / $F$ is inversely proportional to $d$. (1)', '1'),
     P(1, 2, r'預測在離門鉸 0.30 m 處垂直拉門所需的力。', r'Predict the force needed when the door is pulled perpendicularly at 0.30 m from the hinges.',
       r'$F=\dfrac{1.2}{0.30}=%s$ N (1A)' % sf(1.2 / 0.3, 2), r'$F=\dfrac{1.2}{0.30}=%s$ N (1A)' % sf(1.2 / 0.3, 2), '1A')],
    fig=table([('$d$ / m', [sf(x, 2) for x in ds]), ('$F$ / N', ['12.0', '6.0', '4.8', '3.0', '2.4'])], cw=1.3, hw=1.6)))

# q8 中：水閘轉輪
R, F = 0.20, 30
Q.append(sq(2, T,
    r'一名工人用雙手轉動一個水閘的轉輪，轉輪半徑為 0.20 m。他的手在轉輪邊緣施力，力與邊緣相切。',
    r'A worker turns the wheel of a water valve with both hands. The radius of the wheel is 0.20 m. His hands push on the rim, tangent to the rim.',
    [P(1, 2, r'若他只用一隻手施加 30 N 的力，求這個力對轉輪中心的力矩。', r'If he uses only one hand to apply a force of 30 N, find the moment of this force about the centre of the wheel.',
       r'$30\times0.20=%s$ N m (1A)' % sf(F * R, 2), r'$30\times0.20=%s$ N m (1A)' % sf(F * R, 2), '1A'),
     P(2, 3, r'他改用雙手，在轉輪兩個相對的位置各施加 30 N 的力，兩力方向相反，並令轉輪向同一方向轉動。求兩個力對中心的總力矩。', r'He now uses both hands, each applying 30 N at two opposite points of the rim; the forces are in opposite directions and turn the wheel the same way. Find the total moment of the two forces about the centre.',
       r'兩個力矩方向相同 (1)；總力矩 $=2\times30\times0.20=%s$ N m (1A)' % sf(2 * F * R, 3), r'The two moments are in the same sense (1); total moment $=2\times30\times0.20=%s$ N m (1A)' % sf(2 * F * R, 3), '1+1A'),
     P(2, 3, r'解釋為何轉輪的半徑較大時，會較容易轉動。', r'Explain why it is easier to turn the wheel if its radius is larger.',
       r'半徑較大，力臂較大 (1)；用較小的力便能產生所需的力矩。(1)', r'A larger radius gives a larger moment arm (1), so a smaller force produces the moment needed. (1)', '1+1')]))

# q9 難：扭鬆螺帽
Mn, Lw, Fmax = 60, 0.25, 180
F1 = Mn / Lw
L2 = Mn / Fmax
M3 = Fmax * 0.40 * sind(70)
Q.append(sq(3, T,
    r'要扭鬆一粒生了鏽的螺帽，需要對螺帽產生 60 N m 的力矩。',
    r'A moment of 60 N m about a rusty nut is needed to loosen it.',
    [P(2, 3, r'用一枝長 0.25 m 的扳手，在末端垂直於手柄施力，所需的力最小是多少？', r'Using a spanner 0.25 m long and pushing perpendicular to the handle at its end, what is the minimum force needed?',
       r'$F\times0.25=60$ (1M)，$F=%s$ N (1A)' % sf(F1, 3), r'$F\times0.25=60$ (1M), $F=%s$ N (1A)' % sf(F1, 3), '1M+1A'),
     P(2, 3, r'一名學生最大只能施加 180 N 的力。若他垂直於手柄施力，施力點與螺帽最少要相距多遠？', r'A student can exert a force of at most 180 N. If he pushes perpendicular to the handle, what is the minimum distance between the point of application and the nut?',
       r'$180\times d=60$ (1M)，$d=%s$ m (1A)' % sf(L2, 3), r'$180\times d=60$ (1M), $d=%s$ m (1A)' % sf(L2, 3), '1M+1A'),
     P(3, 4, r'該學生改用一枝長 0.40 m 的扳手，但只能以與手柄成 70$^\circ$ 的方向在末端施加 180 N 的力。判斷他能否扭鬆螺帽，並列出計算。', r'The student now uses a spanner 0.40 m long, but he can only push at the end with 180 N at 70$^\circ$ to the handle. Determine whether he can loosen the nut, showing your calculation.',
       r'力臂 $=0.40\sin70^\circ=%s$ m (1M)；力矩 $=180\times%s=%s$ N m (1A)；大於 60 N m，所以能扭鬆螺帽。(1)' % (sf(0.4 * sind(70), 3), sf(0.4 * sind(70), 3), sf(M3, 3)),
       r'Moment arm $=0.40\sin70^\circ=%s$ m (1M); moment $=180\times%s=%s$ N m (1A); this is greater than 60 N m, so he can loosen the nut. (1)' % (sf(0.4 * sind(70), 3), sf(0.4 * sind(70), 3), sf(M3, 3)), '1M+1A+1')]))

# q10 中：斜放旗杆，頂部水平拉力
Lc, a, F = 3.0, 70, 60
d1 = Lc * sind(a)
Q.append(sq(2, T,
    r'一枝長 3.0 m 的旗杆底部以鉸鏈連接地面上的 O 點，旗杆與地面成 70$^\circ$。一條繩在旗杆頂端施加一個 60 N 的水平拉力，如圖所示。',
    r'A flagpole 3.0 m long is hinged to the ground at its base O and makes 70$^\circ$ with the ground. A rope exerts a horizontal pull of 60 N at the top of the pole, as shown.',
    [P(2, 3, r'求 O 至拉力的作用線的垂直距離。', r'Find the perpendicular distance from O to the line of action of the pull.',
       r'拉力水平，垂直距離 = 頂端的高度 $=3.0\sin70^\circ$ (1M) $=%s$ m (1A)' % sf(d1, 3), r'The pull is horizontal, so the distance is the height of the top: $3.0\sin70^\circ$ (1M) $=%s$ m (1A)' % sf(d1, 3), '1M+1A'),
     P(1, 2, r'求拉力對 O 的力矩。', r'Find the moment of the pull about O.',
       r'$60\times%s=%s$ N m (1A)' % (sf(d1, 3), sf(F * d1, 3)), r'$60\times%s=%s$ N m (1A)' % (sf(d1, 3), sf(F * d1, 3)), '1A'),
     P(2, 3, r'若改為垂直於旗杆拉，拉力大小不變，力矩變為多少？解釋為何這是 60 N 的力對 O 所能產生的最大力矩。', r'If the pull is instead perpendicular to the pole with the same magnitude, what is the moment? Explain why this is the largest moment that a 60 N force at the top can produce about O.',
       r'$60\times3.0=%s$ N m (1A)；力垂直於旗杆時，力臂等於旗杆長度，是最大的力臂。(1)' % sf(F * Lc, 3), r'$60\times3.0=%s$ N m (1A); when the force is perpendicular to the pole the moment arm equals the length of the pole, the largest possible. (1)' % sf(F * Lc, 3), '1A+1')],
    **figs(tiltrod, 70, 3.4, [(1.0, 0, 1.4, '60 N', 'right')], '3.0 m', base='ground', alab='70$^\\circ$')))

# q11 易：蹺蹺板上的小孩（只求力矩）
Wc, d1, d2 = 300, 1.8, 1.2
Q.append(sq(1, T,
    r'一名重 300 N 的小孩坐在蹺蹺板上，離支點 1.8 m。',
    r'A child of weight 300 N sits on a seesaw 1.8 m from the pivot.',
    [P(2, 2, r'寫出計算力矩的公式，並寫出力矩的單位。', r'Write down the formula for calculating a moment, and state the unit of moment.',
       r'力矩 = 力 × 支點至力的作用線的垂直距離 (1)；單位：N m (1)', r'Moment = force × perpendicular distance from the pivot to the line of action of the force (1); unit: N m (1)', '1+1'),
     P(1, 2, r'求小孩的重量對支點的力矩。', r'Find the moment of the weight of the child about the pivot.',
       r'$300\times1.8=%s$ N m (1A)' % sf(Wc * d1, 3), r'$300\times1.8=%s$ N m (1A)' % sf(Wc * d1, 3), '1A'),
     P(1, 2, r'小孩移至離支點 1.2 m 處，力矩變為多少？', r'The child moves to 1.2 m from the pivot. What does the moment become?',
       r'$300\times1.2=%s$ N m (1A)' % sf(Wc * d2, 3), r'$300\times1.2=%s$ N m (1A)' % sf(Wc * d2, 3), '1A')]))

# q12 中：手推車傾斜
Wl, d1, d2 = 500, 0.45, 0.38
Q.append(sq(2, T,
    r'一架手推車的車輪轉軸在 A 點。車上貨物重 500 N。手推車剛被提起時，貨物重量的作用線與 A 的水平距離為 0.45 m。',
    r'The wheel axle of a wheelbarrow is at A. The load in the wheelbarrow weighs 500 N. When the wheelbarrow is just lifted, the horizontal distance between the line of action of the weight of the load and A is 0.45 m.',
    [P(1, 2, r'求貨物的重量對 A 的力矩。', r'Find the moment of the weight of the load about A.',
       r'$500\times0.45=%s$ N m (1A)' % sf(Wl * d1, 3), r'$500\times0.45=%s$ N m (1A)' % sf(Wl * d1, 3), '1A'),
     P(1, 2, r'把手推車的把手再提高，貨物重量的作用線與 A 的水平距離變為 0.38 m。求新的力矩。', r'The handles are raised further and the horizontal distance becomes 0.38 m. Find the new moment.',
       r'$500\times0.38=%s$ N m (1A)' % sf(Wl * d2, 3), r'$500\times0.38=%s$ N m (1A)' % sf(Wl * d2, 3), '1A'),
     P(2, 3, r'貨物的重量沒有改變，解釋為何力矩會減小。', r'The weight of the load is unchanged. Explain why the moment decreases.',
       r'重量是豎直的，力臂是 A 至重量作用線的水平距離 (1)；把手提高後貨物的重心移近 A 的正上方，水平距離減小，所以力矩減小。(1)', r'The weight is vertical, so the moment arm is the horizontal distance from A to its line of action (1). Raising the handles moves the centre of gravity of the load closer to directly above A, so this distance and hence the moment decrease. (1)', '1+1')]))

# q13 中：水平桿 + 斜繩
Lr, a, Tn = 1.4, 40, 150
d1 = Lr * sind(a)
d2 = Lr * sind(55)
Q.append(sq(2, T,
    r'一個招牌架由一枝長 1.4 m 的水平桿 OA 及一條繩 AB 組成。OA 以鉸鏈連接牆上 O 點，繩由 A 端連至牆上 B 點，繩與桿成 40$^\circ$，繩的張力為 150 N，如圖所示。',
    r'A sign bracket consists of a horizontal rod OA 1.4 m long and a rope AB. OA is hinged to a wall at O, and the rope connects end A to point B on the wall. The rope makes 40$^\circ$ with the rod and the tension in it is 150 N, as shown.',
    [P(2, 3, r'求 O 至繩的垂直距離。', r'Find the perpendicular distance from O to the rope.',
       r'$1.4\sin40^\circ$ (1M) $=%s$ m (1A)' % sf(d1, 3), r'$1.4\sin40^\circ$ (1M) $=%s$ m (1A)' % sf(d1, 3), '1M+1A'),
     P(1, 2, r'求繩的張力對 O 的力矩。', r'Find the moment of the tension about O.',
       r'$150\times%s=%s$ N m (1A)' % (sf(d1, 3), sf(Tn * d1, 3)), r'$150\times%s=%s$ N m (1A)' % (sf(d1, 3), sf(Tn * d1, 3)), '1A'),
     P(2, 3, r'若把 B 點移高，使繩與桿成 55$^\circ$，而張力仍為 150 N，求張力對 O 的新力矩。', r'If B is moved higher so that the rope makes 55$^\circ$ with the rod and the tension is still 150 N, find the new moment of the tension about O.',
       r'$150\times1.4\sin55^\circ$ (1M) $=%s$ N m (1A)' % sf(Tn * d2, 3), r'$150\times1.4\sin55^\circ$ (1M) $=%s$ N m (1A)' % sf(Tn * d2, 3), '1M+1A')],
    fig=rope_fig('zh', 1.4, 40, '150 N', '1.4 m', '40$^\\circ$', sc=2.8)))

# q14 難：方格斜力
sq_ = 0.1
F1, F2 = 30, 20
d1 = 3 * sq_ / math.sqrt(2)
M1 = F1 * d1
M2 = F2 * 4 * sq_
Q.append(sq(3, T,
    r'兩個力 $F_1$ 和 $F_2$ 作用於一塊可繞 O 點轉動的薄板上，如圖所示。$F_1=30$ N，方向指向左上方，與水平成 45$^\circ$；$F_2=20$ N，豎直向上。圖中每格代表 0.1 m。',
    r'Two forces $F_1$ and $F_2$ act on a thin plate which can turn about point O, as shown. $F_1=30$ N, directed to the upper left at 45$^\circ$ to the horizontal; $F_2=20$ N, vertically upwards. Each square in the figure represents 0.1 m.',
    [P(2, 3, r'求 O 至 $F_1$ 的作用線的垂直距離。', r'Find the perpendicular distance from O to the line of action of $F_1$.',
       r'$F_1$ 的作用點在 O 右方 0.3 m，力與 O 至作用點的連線成 45$^\circ$ (1M)；垂直距離 $=0.3\sin45^\circ=%s$ m (1A)' % sf(d1, 3),
       r'$F_1$ acts at 0.3 m to the right of O and makes 45$^\circ$ with this line (1M); perpendicular distance $=0.3\sin45^\circ=%s$ m (1A)' % sf(d1, 3), '1M+1A'),
     P(1, 2, r'求 $F_1$ 對 O 的力矩。', r'Find the moment of $F_1$ about O.',
       r'$30\times%s=%s$ N m (1A)' % (sf(d1, 3), sf(M1, 3)), r'$30\times%s=%s$ N m (1A)' % (sf(d1, 3), sf(M1, 3)), '1A'),
     P(2, 3, r'一名學生說：「$F_1$ 比 $F_2$ 大，所以 $F_1$ 的力矩一定比 $F_2$ 的大。」通過計算判斷這說法是否正確。', r'A student says, "$F_1$ is larger than $F_2$, so the moment of $F_1$ must be larger than that of $F_2$." Determine whether this is correct by calculation.',
       r'$F_2$ 的力矩 $=20\times0.4=%s$ N m (1M)；比 $F_1$ 的 %s N m 大，所以這說法不正確：力矩由力和力臂共同決定。(1A)' % (sf(M2, 2), sf(M1, 3)),
       r'Moment of $F_2=20\times0.4=%s$ N m (1M); this is larger than %s N m for $F_1$, so the statement is incorrect: the moment depends on both the force and the moment arm. (1A)' % (sf(M2, 2), sf(M1, 3)), '1M+1A')],
    fig=grid(7, 5, (1, 1), [(4, 1, -1.2, 1.2, '$F_1$', 'left'), (5, 3, 0, 1.4, '$F_2$', 'right')])))

# q15 易：羊角錘
F, d = 60, 0.30
Q.append(sq(1, T,
    r'一名木匠用羊角錘拔釘。他在錘柄末端施加一個 60 N 的力，力與錘柄垂直，施力點與錘頭的支點相距 0.30 m。',
    r'A carpenter uses a claw hammer to pull out a nail. He applies a force of 60 N at the end of the handle, perpendicular to the handle, 0.30 m from the pivot at the hammer head.',
    [P(2, 2, r'求這個力對支點的力矩。', r'Find the moment of the force about the pivot.',
       r'$60\times0.30$ (1M) $=%s$ N m (1A)' % sf(F * d, 3), r'$60\times0.30$ (1M) $=%s$ N m (1A)' % sf(F * d, 3), '1M+1A'),
     P(2, 3, r'建議一個方法，在不增加力的大小的情況下增大力矩，並解釋你的答案。', r'Suggest a way to increase the moment without increasing the magnitude of the force. Explain your answer.',
       r'用柄較長的錘（在離支點更遠處施力）(1)；力臂增大，而力矩 = 力 × 力臂，所以力矩增大 (1)', r'Use a hammer with a longer handle (apply the force farther from the pivot) (1); the moment arm increases, and moment = force × moment arm, so the moment increases (1)', '1+1')]))

# q16 中：數據表，拉力角度
Ld = 0.70
angs = [30, 45, 60, 90]
Mn = 7.00
Fs = [Mn / (Ld * sind(x)) for x in angs]
F20 = Mn / (Ld * sind(20))
Q.append(sq(2, T,
    r'一名學生用彈簧秤在離門鉸 0.70 m 的門柄上水平拉門，拉力與門面成角 $\theta$。她記錄剛好能拉動門的拉力 $F$，結果如下表。',
    r'A student pulls a door horizontally with a spring balance at the handle, 0.70 m from the hinges. The pull makes an angle $\theta$ with the plane of the door. She records the pull $F$ that just moves the door. The results are shown in the table.',
    [P(1, 2, r'求 $\theta=90^\circ$ 時拉力對門鉸的力矩。', r'Find the moment of the pull about the hinges when $\theta=90^\circ$.',
       r'$10.0\times0.70=%s$ N m (1A)' % sf(Fs[3] * Ld, 3), r'$10.0\times0.70=%s$ N m (1A)' % sf(Fs[3] * Ld, 3), '1A'),
     P(2, 3, r'證明 $\theta=30^\circ$ 時拉力的力矩與 (a) 的相同。', r'Show that when $\theta=30^\circ$ the moment of the pull is the same as in (a).',
       r'力臂 $=0.70\sin30^\circ=0.35$ m (1M)；力矩 $=20.0\times0.35=7.00$ N m，與 (a) 相同 (1)', r'Moment arm $=0.70\sin30^\circ=0.35$ m (1M); moment $=20.0\times0.35=7.00$ N m, the same as (a) (1)', '1M+1'),
     P(2, 3, r'預測 $\theta=20^\circ$ 時所需的拉力。', r'Predict the pull needed when $\theta=20^\circ$.',
       r'$F\times0.70\sin20^\circ=7.00$ (1M)，$F=%s$ N (1A)' % sf(F20, 3), r'$F\times0.70\sin20^\circ=7.00$ (1M), $F=%s$ N (1A)' % sf(F20, 3), '1M+1A')],
    fig=table([(r'$\theta$', ['%d$^\\circ$' % x for x in angs]), ('$F$ / N', [sf(x, 3) for x in Fs])], cw=1.3, hw=1.6)))
assert [sf(x, 3) for x in Fs] == ['20.0', '14.1', '11.5', '10.0']

# q17 中：井的手搖曲柄
R, F = 0.25, 120
Q.append(sq(2, T,
    r'一名村民用手搖曲柄從井中吊起一桶水。曲柄長 0.25 m，她在曲柄末端施加一個 120 N 的豎直向下的力。',
    r'A villager uses a hand crank to raise a bucket of water from a well. The crank is 0.25 m long and she applies a vertical downward force of 120 N at the end of the crank.',
    [P(1, 2, r'曲柄水平時，求這個力對轉軸的力矩。', r'Find the moment of the force about the axle when the crank is horizontal.',
       r'$120\times0.25=%s$ N m (1A)' % sf(F * R, 3), r'$120\times0.25=%s$ N m (1A)' % sf(F * R, 3), '1A'),
     P(2, 3, r'曲柄轉至水平線上方 60$^\circ$ 時（力仍然豎直向下），求這個力的力矩。', r'Find the moment of the force when the crank has turned to 60$^\circ$ above the horizontal (the force is still vertically downwards).',
       r'力臂 $=0.25\cos60^\circ=0.125$ m (1M)；力矩 $=120\times0.125=%s$ N m (1A)' % sf(F * R * cosd(60), 3), r'Moment arm $=0.25\cos60^\circ=0.125$ m (1M); moment $=120\times0.125=%s$ N m (1A)' % sf(F * R * cosd(60), 3), '1M+1A'),
     P(1, 2, r'她應怎樣施力，才能在曲柄轉動時一直保持最大的力矩？', r'How should she apply the force so that the moment stays at its maximum as the crank turns?',
       r'施力的方向一直與曲柄垂直（沿轉動的切線方向）。(1)', r'Keep the force perpendicular to the crank at all times (along the tangent to its path). (1)', '1')]))

# q18 難：兩個力矩相同，求角度
F1, d1, F2, d2 = 24, 0.50, 40, 0.60
M1 = F1 * d1
th = math.degrees(math.asin(M1 / (F2 * d2)))
Q.append(sq(3, T,
    r'一枝桿可繞 O 轉動。一個 24 N 的力 $F_1$ 垂直作用於離 O 0.50 m 處；另一個 40 N 的力 $F_2$ 作用於離 O 0.60 m 處，與桿成角 $\theta$。',
    r'A rod can turn about O. A force $F_1$ of 24 N acts perpendicular to the rod at 0.50 m from O; another force $F_2$ of 40 N acts at 0.60 m from O at an angle $\theta$ to the rod.',
    [P(1, 2, r'求 $F_1$ 對 O 的力矩。', r'Find the moment of $F_1$ about O.',
       r'$24\times0.50=%s$ N m (1A)' % sf(M1, 3), r'$24\times0.50=%s$ N m (1A)' % sf(M1, 3), '1A'),
     P(2, 3, r'若 $F_2$ 對 O 的力矩大小與 $F_1$ 的相同，求 $\theta$（小於 90$^\circ$）。', r'If the moment of $F_2$ about O has the same magnitude as that of $F_1$, find $\theta$ (less than 90$^\circ$).',
       r'$40\times0.60\sin\theta=12.0$ (1M)，$\sin\theta=0.5$，$\theta=%s^\circ$ (1A)' % sf(th, 2), r'$40\times0.60\sin\theta=12.0$ (1M), $\sin\theta=0.5$, $\theta=%s^\circ$ (1A)' % sf(th, 2), '1M+1A'),
     P(2, 3, r'$\theta$ 還有另一個介乎 90$^\circ$ 與 180$^\circ$ 之間的值也能令兩個力矩大小相同。寫出這個值並加以解釋。', r'Another value of $\theta$ between 90$^\circ$ and 180$^\circ$ also gives moments of the same magnitude. State this value and explain.',
       r'$\theta=150^\circ$ (1A)；因為 $\sin150^\circ=\sin30^\circ$，力臂相同。(1)', r'$\theta=150^\circ$ (1A), because $\sin150^\circ=\sin30^\circ$, so the moment arm is the same. (1)', '1A+1')]))
assert sf(th, 2) == '30'

# q19 易：水平輕桿掛物
Wt, d1, d2 = 15, 0.65, 0.40
Q.append(sq(1, T,
    r'一枝水平輕桿的左端以鉸鏈連接牆上 O 點，一個重 15 N 的物體掛在離 O 0.65 m 處，如圖所示。',
    r'A light horizontal rod is hinged to a wall at its left end O. An object of weight 15 N hangs from the rod at 0.65 m from O, as shown.',
    [P(2, 3, r'求物體的重量對 O 的力矩。', r'Find the moment of the weight of the object about O.',
       r'$15\times0.65$ (1M) $=%s$ N m (1A)' % sf(Wt * d1, 3), r'$15\times0.65$ (1M) $=%s$ N m (1A)' % sf(Wt * d1, 3), '1M+1A'),
     P(1, 2, r'把物體移至離 O 0.40 m 處，求新的力矩。', r'The object is moved to 0.40 m from O. Find the new moment.',
       r'$15\times0.40=%s$ N m (1A)' % sf(Wt * d2, 3), r'$15\times0.40=%s$ N m (1A)' % sf(Wt * d2, 3), '1A')],
    fig=beam('zh', 0, 4.2, hingewall='left', Olab='O', forces=[],
             dims=[(0, 0.65 * 5.5, '0.65 m', -1.6)]).replace(END, r'\draw[->,very thick] (%.3f,-0.07) -- (%.3f,-1.17) node[right,inner sep=2pt] {15 N};' % (0.65 * 5.5, 0.65 * 5.5) + END)))

# q20 中：箱蓋（鉸鏈蓋，豎直力 vs 垂直力）
Ld, F, a = 0.60, 40, 35
M1 = F * Ld
am = Ld * cosd(a)
M2 = F * am


def trapdoor(L, ang, Ld, sc=3.5, Flab='50 N', perp=False):
    x = Ld * sc
    ex, ey = x * cosd(ang), x * sind(ang)
    s = PIC + ground(-0.8, x + 0.8, 0)
    s += r'\draw[line width=2.4pt] (0,0) -- (%.3f,%.3f);' % (ex, ey)
    s += r'\draw[thick,fill=white] (0,0) circle (0.09); \node[below,inner sep=4pt] at (0,-0.1) {H};'
    s += r'\draw[dashed,gray] (0,0) -- (%.3f,0);' % (x * 0.75)
    s += angarc(0, 0, 0, ang, 0.8, '%d$^\\circ$' % ang, 1.15)
    s += dot(ex, ey) + arr(ex, ey, 0, 1.3, Flab, 'above')
    ux, uy = -sind(ang) * 0.45, cosd(ang) * 0.45
    s += r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (%.3f,%.3f) -- (%.3f,%.3f) node[midway,above left,inner sep=2pt] {%s m};' % (ux, uy, ex + ux, ey + uy, sf(Ld, 2))
    return s + END


Q.append(sq(2, T,
    r'一個木箱的箱蓋寬 0.60 m，以鉸鏈 H 連接箱身。一名學生在箱蓋的另一邊施加一個 40 N 的豎直向上的力。圖中箱蓋已被打開至與水平成 35$^\circ$。',
    r'The lid of a wooden chest is 0.60 m wide and is hinged to the chest at H. A student applies a vertical upward force of 40 N at the other edge of the lid. In the figure the lid has been opened to 35$^\circ$ above the horizontal.',
    [P(1, 2, r'箱蓋仍是水平（關上）時，求這個力對 H 的力矩。', r'Find the moment of the force about H when the lid is still horizontal (closed).',
       r'$40\times0.60=%s$ N m (1A)' % sf(M1, 3), r'$40\times0.60=%s$ N m (1A)' % sf(M1, 3), '1A'),
     P(2, 3, r'箱蓋在圖中的位置時，求這個力對 H 的力矩。', r'Find the moment of the force about H when the lid is in the position shown.',
       r'力臂 $=0.60\cos35^\circ=%s$ m (1M)；力矩 $=40\times%s=%s$ N m (1A)' % (sf(am, 3), sf(am, 3), sf(M2, 3)),
       r'Moment arm $=0.60\cos35^\circ=%s$ m (1M); moment $=40\times%s=%s$ N m (1A)' % (sf(am, 3), sf(am, 3), sf(M2, 3)), '1M+1A'),
     P(2, 3, r'若學生改為垂直於箱蓋施加 40 N 的力，在圖中位置的力矩是多少？解釋為何這比 (b) 的答案大。', r'If the student instead applies the 40 N force perpendicular to the lid, what is the moment in the position shown? Explain why it is larger than the answer to (b).',
       r'$40\times0.60=%s$ N m (1A)；力垂直於箱蓋時力臂等於箱蓋的寬度，比水平距離大。(1)' % sf(M1, 3), r'$40\times0.60=%s$ N m (1A); with the force perpendicular to the lid the moment arm equals the width of the lid, which is larger than the horizontal distance. (1)' % sf(M1, 3), '1A+1')],
    fig=trapdoor('zh', 35, 0.60, sc=5.0, Flab='40 N')))
assert (sf(M1, 3), sf(am, 3), sf(M2, 3)) == ('24.0', '0.491', '19.7'), (sf(M1, 3), sf(am, 3), sf(M2, 3))

# =====================================================================
# SQ：轉向與合力矩（dir）10 題
# =====================================================================
T = 'dir'

# r1 易：三個力的轉向
Q.append(sq(1, T,
    r'一枝輕桿以支點 O 承托。三個豎直的力 P、Q 和 R 作用於桿上：P 向下，作用於 O 左方；Q 向上，作用於 O 右方；R 向下，作用線穿過 O，如圖所示。',
    r'A light rod is supported at a pivot O. Three vertical forces P, Q and R act on the rod: P acts downwards to the left of O; Q acts upwards to the right of O; R acts downwards with its line of action through O, as shown.',
    [P(1, 1, r'P 對 O 的力矩是順時針還是逆時針？', r'Is the moment of P about O clockwise or anticlockwise?',
       r'逆時針 (1)', r'Anticlockwise (1)', '1'),
     P(1, 1, r'Q 對 O 的力矩是順時針還是逆時針？', r'Is the moment of Q about O clockwise or anticlockwise?',
       r'逆時針（向上的力在 O 右方，令右端向上）(1)', r'Anticlockwise (an upward force to the right of O lifts the right end) (1)', '1'),
     P(1, 2, r'R 對 O 的力矩是多少？解釋你的答案。', r'What is the moment of R about O? Explain your answer.',
       r'零，因為 R 的作用線穿過 O，力臂為零。(1)', r'Zero, because the line of action of R passes through O, so the moment arm is zero. (1)', '1')],
    fig=beam('zh', -2.6, 2.6, piv=0, Olab=None, forces=[(-2.0, 'd', 1.1, 'P'), (1.8, 'u', 1.1, 'Q'), (0, 'd', 1.1, 'R', 'above')]).replace(END, r'\node[right,inner sep=3pt] at (0.2,-0.3) {O};' + END)))

# r2 易：蹺蹺板
A, B = 400 * 1.5, 350 * 2.0
Q.append(sq(1, T,
    r'兩名小孩坐在一塊輕身蹺蹺板上。重 400 N 的小孩坐在支點左方 1.5 m；重 350 N 的小孩坐在支點右方 2.0 m，如圖所示。',
    r'Two children sit on a light seesaw. The child of weight 400 N sits 1.5 m to the left of the pivot; the child of weight 350 N sits 2.0 m to the right of the pivot, as shown.',
    [P(2, 3, r'分別求兩名小孩的重量對支點的力矩，並註明方向。', r'Find the moment of the weight of each child about the pivot, stating its sense.',
       r'左邊：$400\times1.5=%s$ N m，逆時針 (1)；右邊：$350\times2.0=%s$ N m，順時針 (1)' % (sf(A, 3), sf(B, 3)), r'Left: $400\times1.5=%s$ N m, anticlockwise (1); right: $350\times2.0=%s$ N m, clockwise (1)' % (sf(A, 3), sf(B, 3)), '1+1'),
     P(2, 3, r'求合力矩，並說明蹺蹺板會向哪一邊傾側。', r'Find the net moment and state which side of the seesaw will go down.',
       r'合力矩 $=700-600=%s$ N m，順時針 (1)；右邊（350 N 的小孩那邊）向下。(1)' % sf(B - A, 3), r'Net moment $=700-600=%s$ N m, clockwise (1); the right side (the 350 N child) goes down. (1)' % sf(B - A, 3), '1+1')],
    fig=beam('zh', X(-1.9) * 0.4, X(2.3) * 0.4, piv=0, forces=[(X(-1.5) * 0.4, 'd', 1.1, '400 N'), (X(2.0) * 0.4, 'd', 1.1, '350 N')],
             dims=[(X(-1.5) * 0.4, 0, '1.5 m', -1.0), (0, X(2.0) * 0.4, '2.0 m', -1.0)])))

# r3 易：旋轉閘俯視
Ma, Mb = 40 * 0.60, 30 * 0.60
Q.append(sq(1, T,
    r'下圖是一個旋轉閘的俯視圖，閘可繞中心 O 轉動，每枝臂長 0.60 m。甲在一枝臂的末端施加一個 40 N 的力，乙在另一枝臂的末端施加一個 30 N 的力，兩力都與臂垂直，方向如圖所示。',
    r'The figure shows the top view of a turnstile which can turn about its centre O. Each arm is 0.60 m long. Person X applies a force of 40 N at the end of one arm, and person Y applies a force of 30 N at the end of another arm. Both forces are perpendicular to the arms, in the directions shown.',
    [P(2, 3, r'分別求兩個力對 O 的力矩，並註明方向（從上方看）。', r'Find the moment of each force about O and state its sense (seen from above).',
       r'40 N：$40\times0.60=%s$ N m，逆時針 (1)；30 N：$30\times0.60=%s$ N m，順時針 (1)' % (sf(Ma, 3), sf(Mb, 3)), r'40 N: $40\times0.60=%s$ N m, anticlockwise (1); 30 N: $30\times0.60=%s$ N m, clockwise (1)' % (sf(Ma, 3), sf(Mb, 3)), '1+1'),
     P(1, 2, r'求合力矩，並說明閘會向哪個方向轉動。', r'Find the net moment and state the sense in which the turnstile turns.',
       r'$24.0-18.0=%s$ N m，逆時針轉動 (1)' % sf(Ma - Mb, 2), r'$24.0-18.0=%s$ N m; it turns anticlockwise (1)' % sf(Ma - Mb, 2), '1')],
    ))


def turnstile(L):
    R = 2.0
    s = PIC
    for k in range(3):
        a = 90 + 120 * k
        s += r'\draw[line width=2.4pt] (0,0) -- (%.3f,%.3f);' % (R * cosd(a), R * sind(a))
    s += r'\draw[thick,fill=white] (0,0) circle (0.12); \node[above right,inner sep=2pt] at (0.1,0.1) {O};'
    # 甲：上方臂末端，向左（逆時針）
    s += dot(0, R) + arr(0, R, -1.3, 0, '40 N', 'above')
    # 乙：右下臂末端（-30°），垂直於臂，順時針方向
    a = -30
    px, py = R * cosd(a), R * sind(a)
    s += dot(px, py) + arrp(px, py, a - 90, 1.3, '30 N', 'right')
    s += r'\node[above right,inner sep=2pt] at (0.05,%.3f) {%s};' % (R, '甲' if L == 'zh' else 'X')
    s += r'\node[right,inner sep=4pt] at (%.3f,%.3f) {%s};' % (px, py, '乙' if L == 'zh' else 'Y')
    s += r'\node[font=\footnotesize] at (-0.6,-2.6) {%s};' % ('（俯視圖）' if L == 'zh' else '(top view)')
    return s + END


Q[-1].update(figs(turnstile))

# r4 中：方格三個力（含水平力；求令合力矩為零的力）
sq_ = 0.1
m1_ = 12 * 2 * sq_   # 豎直向上於 O 左方 2 格：順
m2_ = 25 * 2 * sq_   # 水平向左於 O 上方 2 格：逆
m3_ = 6.0 * 3 * sq_  # 豎直向下於 O 右方 3 格：順
net = m2_ - m1_ - m3_
F3z = (m2_ - m1_) / (3 * sq_)
Q.append(sq(2, T,
    r'三個力作用於一塊可繞 O 點轉動的薄板上，如圖所示：$F_1=12$ N（豎直向上）、$F_2=25$ N（水平向左）、$F_3=6.0$ N（豎直向下）。圖中每格代表 0.1 m。',
    r'Three forces act on a thin plate which can turn about point O, as shown: $F_1=12$ N (vertically upwards), $F_2=25$ N (horizontally to the left) and $F_3=6.0$ N (vertically downwards). Each square in the figure represents 0.1 m.',
    [P(3, 4, r'求每個力對 O 的力矩，並註明方向。', r'Find the moment of each force about O, stating its sense.',
       r'$F_1$：$12\times0.2=%s$ N m，順時針 (1)；$F_2$：$25\times0.2=%s$ N m，逆時針 (1)；$F_3$：$6.0\times0.3=%s$ N m，順時針 (1)' % (sf(m1_, 2), sf(m2_, 2), sf(m3_, 2)),
       r'$F_1$: $12\times0.2=%s$ N m, clockwise (1); $F_2$: $25\times0.2=%s$ N m, anticlockwise (1); $F_3$: $6.0\times0.3=%s$ N m, clockwise (1)' % (sf(m1_, 2), sf(m2_, 2), sf(m3_, 2)), '1+1+1'),
     P(1, 2, r'求三個力對 O 的合力矩。', r'Find the net moment of the three forces about O.',
       r'$5.0-2.4-1.8=%s$ N m，逆時針 (1A)' % sf(net, 2), r'$5.0-2.4-1.8=%s$ N m, anticlockwise (1A)' % sf(net, 2), '1A'),
     P(1, 2, r'若只改變 $F_3$ 的大小，要令合力矩為零，$F_3$ 須是多少？', r'If only the magnitude of $F_3$ is changed, what must $F_3$ be for the net moment to be zero?',
       r'$0.3F_3=5.0-2.4$，$F_3=%s$ N (1A)' % sf(F3z, 3), r'$0.3F_3=5.0-2.4$, $F_3=%s$ N (1A)' % sf(F3z, 3), '1A')],
    fig=grid(7, 5, (3, 1), [(1, 2, 0, 1.4, '$F_1$', 'left'), (4, 3, -1.6, 0, '$F_2$', 'above'), (6, 3, 0, -1.4, '$F_3$', 'right')])))
assert (sf(net, 2), sf(F3z, 3)) == ('0.80', '8.67'), (sf(net, 2), sf(F3z, 3))

# r5 中：左端鉸鏈，向上力 + 斜力
Mu = 40 * 0.5
Ms = 30 * 1.0 * sind(30)
Q.append(sq(2, T,
    r'一枝長 1.0 m 的輕桿左端以鉸鏈連接牆上 O 點，桿保持水平。一個 40 N 的豎直向上的力作用於離 O 0.50 m 處；一個 30 N 的力作用於桿的右端，指向右下方，與桿成 30$^\circ$，如圖所示。',
    r'A light rod 1.0 m long is hinged to a wall at its left end O and is horizontal. A vertical upward force of 40 N acts at 0.50 m from O; a force of 30 N acts at the right end, directed down to the right at 30$^\circ$ to the rod, as shown.',
    [P(1, 2, r'求 40 N 的力對 O 的力矩，並註明方向。', r'Find the moment of the 40 N force about O, stating its sense.',
       r'$40\times0.50=%s$ N m，逆時針 (1)' % sf(Mu, 3), r'$40\times0.50=%s$ N m, anticlockwise (1)' % sf(Mu, 3), '1'),
     P(2, 3, r'求 30 N 的力對 O 的力矩，並註明方向。', r'Find the moment of the 30 N force about O, stating its sense.',
       r'力臂 $=1.0\sin30^\circ=0.50$ m (1M)；力矩 $=30\times0.50=%s$ N m，順時針 (1A)' % sf(Ms, 3), r'Moment arm $=1.0\sin30^\circ=0.50$ m (1M); moment $=30\times0.50=%s$ N m, clockwise (1A)' % sf(Ms, 3), '1M+1A'),
     P(1, 2, r'求兩個力對 O 的合力矩。', r'Find the net moment of the two forces about O.',
       r'$20.0-15.0=%s$ N m，逆時針 (1A)' % sf(Mu - Ms, 2), r'$20.0-15.0=%s$ N m, anticlockwise (1A)' % sf(Mu - Ms, 2), '1A')],
    fig=beam('zh', 0, 4.0, hingewall='left', Olab='O',
             forces=[(2.0, 'u', 1.1, '40 N'), (4.0, -30, 1.4, '30 N', 'below')],
             dims=[(0, 2.0, '0.50 m', -1.0), (0, 4.0, '1.0 m', -1.6)]).replace(END, angarc(4.0, 0, -30, 0, 0.7, '30$^\\circ$', 1.0) + r'\draw[dashed,gray] (4.0,0) -- (5.0,0);' + END)))

# r6 中：單車兩隻腳
Lc = 0.17
Mr, Ml = 300 * Lc, 100 * Lc


def twopedal(L):
    R = 1.7
    s = PIC + r'\draw[thick] (0,0) circle (0.75);'
    s += r'\draw[line width=3pt] (%.3f,0) -- (%.3f,0);' % (-R, R)
    s += r'\draw[thick,fill=white] (0,0) circle (0.09); \node[below,inner sep=4pt] at (0,-0.75) {O};'
    for x in (-R, R):
        s += r'\filldraw[fill=gray!40,draw=black] (%.3f,-0.08) rectangle (%.3f,0.08);' % (x - 0.3, x + 0.3)
    s += arr(R, 1.4, 0, -1.3, None) + r'\node[above,inner sep=2pt] at (%.3f,1.4) {300 N};' % R
    s += arr(-R, 1.4, 0, -1.3, None) + r'\node[above,inner sep=2pt] at (%.3f,1.4) {100 N};' % (-R)
    s += r'\node[below,inner sep=4pt] at (%.3f,-0.1) {%s};' % (R, '右踏板' if L == 'zh' else 'right pedal')
    s += r'\node[below,inner sep=4pt] at (%.3f,-0.1) {%s};' % (-R, '左踏板' if L == 'zh' else 'left pedal')
    s += r'\draw[->,thin] (2.6,-1.25) -- (3.6,-1.25) node[midway,below,font=\footnotesize] {%s};' % ('前進方向' if L == 'zh' else 'forward')
    return s + END


Q.append(sq(2, T,
    r'下圖從右邊顯示一架單車的曲柄（每枝長 0.17 m），兩枝曲柄都水平：右踏板在轉軸 O 的前方，左踏板在 O 的後方。單車手右腳向下踩 300 N，左腳仍以 100 N 壓在左踏板上。兩個力都是豎直向下的。',
    r'The figure shows the cranks of a bicycle viewed from the right-hand side (each 0.17 m long). Both cranks are horizontal: the right pedal is in front of the axle O and the left pedal is behind O. The cyclist pushes down with 300 N on the right pedal while the left foot still presses down with 100 N on the left pedal. Both forces are vertically downwards.',
    [P(2, 3, r'分別寫出兩個力對 O 的力矩的方向（以圖中所見為準）。', r'State the sense of the moment of each force about O (as seen in the figure).',
       r'右腳（300 N）：順時針 (1)；左腳（100 N）：逆時針 (1)', r'Right foot (300 N): clockwise (1); left foot (100 N): anticlockwise (1)', '1+1'),
     P(2, 3, r'求兩個力對 O 的合力矩。', r'Find the net moment of the two forces about O.',
       r'$300\times0.17-100\times0.17$ (1M) $=%s$ N m，順時針 (1A)' % sf(Mr - Ml, 3), r'$300\times0.17-100\times0.17$ (1M) $=%s$ N m, clockwise (1A)' % sf(Mr - Ml, 3), '1M+1A'),
     P(1, 2, r'解釋為何單車手應把後面那隻腳的重量提起。', r'Explain why the cyclist should lift the weight off the rear foot.',
       r'後腳的力產生相反方向的力矩，減小合力矩；提起後腳可令合力矩較大。(1)', r'The rear foot produces a moment in the opposite sense, reducing the net moment; lifting it gives a larger net moment. (1)', '1')],
    **figs(twopedal)))

# r7 中：路牌，風向左
Mw, Mg = 150 * 2.0, 100 * 0.60
Q.append(sq(2, T,
    r'一個路牌裝在一條豎直柱上，柱的底部 O 固定於地面。風對路牌施加一個 150 N 的水平力（向左），作用點在 O 上方 2.0 m。路牌重 100 N，其重量的作用線在柱的右方 0.60 m，如圖所示。',
    r'A road sign is mounted on a vertical post whose base O is fixed to the ground. The wind exerts a horizontal force of 150 N (to the left) on the sign, acting 2.0 m above O. The sign weighs 100 N and the line of action of its weight is 0.60 m to the right of the post, as shown.',
    [P(2, 3, r'求風力對 O 的力矩，並註明方向。', r'Find the moment of the wind force about O, stating its sense.',
       r'$150\times2.0=%s$ N m (1)，逆時針 (1)' % sf(Mw, 3), r'$150\times2.0=%s$ N m (1), anticlockwise (1)' % sf(Mw, 3), '1+1'),
     P(2, 3, r'求路牌的重量對 O 的力矩，並註明方向。', r'Find the moment of the weight of the sign about O, stating its sense.',
       r'$100\times0.60=%s$ N m (1)，順時針 (1)' % sf(Mg, 2), r'$100\times0.60=%s$ N m (1), clockwise (1)' % sf(Mg, 2), '1+1'),
     P(1, 2, r'求兩個力對 O 的合力矩。', r'Find the net moment of the two forces about O.',
       r'$300-60=%s$ N m，逆時針 (1A)' % sf(Mw - Mg, 3), r'$300-60=%s$ N m, anticlockwise (1A)' % sf(Mw - Mg, 3), '1A')],
    **figs(lambda L: signfig(L, 150, 100, 2.0, 0.60, right=False))))

# r8 難：P 點不同方向的力
sq_ = 0.1
OP = 0.5
Q.append(sq(3, T,
    r'一塊薄板可繞 O 點轉動，P 是板上一點，位置如圖所示。圖中每格代表 0.1 m。一個大小為 20 N 的力作用於 P。',
    r'A thin plate can turn about point O, and P is a point on the plate as shown. Each square in the figure represents 0.1 m. A force of magnitude 20 N acts at P.',
    [P(1, 2, r'求 OP 的長度。', r'Find the length of OP.',
       r'$\sqrt{0.3^2+0.4^2}=%s$ m (1A)' % sf(OP, 2), r'$\sqrt{0.3^2+0.4^2}=%s$ m (1A)' % sf(OP, 2), '1A'),
     P(2, 3, r'若力豎直向下，求它對 O 的力矩，並註明方向。', r'If the force acts vertically downwards, find its moment about O and state its sense.',
       r'力臂 = 水平距離 0.3 m (1)；力矩 $=20\times0.3=6.0$ N m，順時針 (1)', r'Moment arm = horizontal distance 0.3 m (1); moment $=20\times0.3=6.0$ N m, clockwise (1)', '1+1'),
     P(2, 3, r'要對 O 產生最大的逆時針力矩，力應沿甚麼方向？求這個最大力矩。', r'In what direction should the force act to produce the largest anticlockwise moment about O? Find this largest moment.',
       r'與 OP 垂直，指向左上方 (1)；最大力矩 $=20\times0.5=10$ N m (1A)', r'Perpendicular to OP, towards the upper left (1); largest moment $=20\times0.5=10$ N m (1A)', '1+1A'),
     P(1, 2, r'力沿甚麼方向時，對 O 的力矩是零？', r'In what direction does the force have zero moment about O?',
       r'沿 OP 的直線（指向 O 或背離 O）。(1)', r'Along the line OP (towards or away from O). (1)', '1')],
    fig=grid(6, 6, (1, 1), [], extra=r'\draw[dashed] (0.6,0.6) -- (2.4,3.0); \fill (2.4,3.0) circle (1.8pt); \node[right,inner sep=3pt,fill=white] at (2.45,3.0) {P};')))

# r9 難：對兩個不同點的合力矩
Fa, Fm, Fb = 30, 50, 20
MA = Fb * 1.2 - Fm * 0.4      # 順為正
MB = Fm * 0.8 - Fa * 1.2      # 順為正
assert abs(MA - 4.0) < 1e-9 and abs(MB - 4.0) < 1e-9
Q.append(sq(3, T,
    r'一枝長 1.2 m 的輕桿 AB 水平放置。三個豎直的力作用於桿上：30 N 向下，作用於 A；50 N 向上，作用於離 A 0.40 m 處；20 N 向下，作用於 B，如圖所示。',
    r'A light rod AB 1.2 m long is horizontal. Three vertical forces act on it: 30 N downwards at A; 50 N upwards at 0.40 m from A; 20 N downwards at B, as shown.',
    [P(2, 3, r'求三個力對 A 的合力矩，並註明方向。', r'Find the net moment of the three forces about A, stating its sense.',
       r'50 N：逆時針 $50\times0.40=20$ N m；20 N：順時針 $20\times1.2=24$ N m (1M)；合力矩 $=4.0$ N m，順時針 (1A)', r'50 N: anticlockwise $50\times0.40=20$ N m; 20 N: clockwise $20\times1.2=24$ N m (1M); net moment $=4.0$ N m clockwise (1A)', '1M+1A'),
     P(2, 3, r'求三個力對 B 的合力矩，並註明方向。', r'Find the net moment of the three forces about B, stating its sense.',
       r'30 N：逆時針 $30\times1.2=36$ N m；50 N：順時針 $50\times0.80=40$ N m (1M)；合力矩 $=4.0$ N m，順時針 (1A)', r'30 N: anticlockwise $30\times1.2=36$ N m; 50 N: clockwise $50\times0.80=40$ N m (1M); net moment $=4.0$ N m clockwise (1A)', '1M+1A'),
     P(1, 2, r'一名學生說：「合力矩的大小一定與所選的點有關。」根據 (a) 和 (b) 的結果評論這句話。', r'A student says, "The net moment must depend on the point chosen." Comment on this statement using the results of (a) and (b).',
       r'不一定：這裏三個力的合力為零（向上 50 N = 向下 50 N），對 A 和 B 的合力矩相同。(1)', r'Not necessarily: here the resultant of the three forces is zero (50 N up = 50 N down), and the net moments about A and B are the same. (1)', '1')],
    fig=beam('zh', 0, 4.8, forces=[(0, 'd', 1.1, '30 N'), (1.6, 'u', 1.1, '50 N'), (4.8, 'd', 1.1, '20 N')],
             dims=[(0, 1.6, '0.40 m', -0.6), (0, 4.8, '1.2 m', -1.2)]).replace(END, r'\node[left,inner sep=3pt] at (0,0) {A}; \node[right,inner sep=3pt] at (4.8,0) {B};' + END)))

# r10 難：加一個向上的力改變合力矩
Mac, Mcw = 60 * 0.30, 25 * 0.50
net0 = Mac - Mcw
need = net0 + 1.5          # 要加的順時針力矩
xF = need / 20
Q.append(sq(3, T,
    r'一枝輕桿可繞支點 O 轉動。一個 60 N 的力向下作用於 O 左方 0.30 m；一個 25 N 的力向下作用於 O 右方 0.50 m，如圖所示。',
    r'A light rod can turn about a pivot O. A force of 60 N acts downwards at 0.30 m to the left of O; a force of 25 N acts downwards at 0.50 m to the right of O, as shown.',
    [P(2, 3, r'求兩個力對 O 的合力矩，並註明方向。', r'Find the net moment of the two forces about O, stating its sense.',
       r'逆時針 $60\times0.30=18.0$ N m，順時針 $25\times0.50=12.5$ N m (1M)；合力矩 $=%s$ N m，逆時針 (1A)' % sf(net0, 2), r'Anticlockwise $60\times0.30=18.0$ N m, clockwise $25\times0.50=12.5$ N m (1M); net $=%s$ N m anticlockwise (1A)' % sf(net0, 2), '1M+1A'),
     P(3, 4, r'一名學生在桿上加一個 20 N 的豎直向上的力，令合力矩變為 1.5 N m 順時針。這個力應作用於 O 的哪一邊？離 O 多遠？', r'A student adds a vertical upward force of 20 N on the rod so that the net moment becomes 1.5 N m clockwise. On which side of O should this force act, and how far from O?',
       r'需要額外的順時針力矩 $=5.5+1.5=7.0$ N m (1M)；向上的力在 O 左方才產生順時針力矩 (1)；$20\times d=7.0$，$d=%s$ m (1A)' % sf(xF, 2),
       r'Extra clockwise moment needed $=5.5+1.5=7.0$ N m (1M); an upward force produces a clockwise moment only to the left of O (1); $20\times d=7.0$, $d=%s$ m (1A)' % sf(xF, 2), '1M+1+1A')],
    fig=beam('zh', X(-0.45), X(0.65), piv=0, Olab='O', forces=[(X(-0.3), 'd', 1.1, '60 N'), (X(0.5), 'd', 1.1, '25 N')],
             dims=[(X(-0.3), 0, '0.30 m', -1.0), (0, X(0.5), '0.50 m', -1.0)])))
assert sf(xF, 2) == '0.35'

# =====================================================================
# S：力矩的定義（moment）13 題
# =====================================================================
T = 'moment'

F, d = 45, 0.36
Q.append(s(1, T, 2, 3,
    r'一個 45 N 的力垂直作用於一枝槓桿上，作用點與支點相距 0.36 m。求這個力對支點的力矩。',
    r'A force of 45 N acts perpendicular to a lever at 0.36 m from the pivot. Find the moment of the force about the pivot.',
    r'力矩 $=45\times0.36$ (1M) $=%s$ N m (1A)' % sf(F * d, 3), r'Moment $=45\times0.36$ (1M) $=%s$ N m (1A)' % sf(F * d, 3)))

M, d = 7.5, 0.25
Q.append(s(1, T, 2, 3,
    r'一名學生要對螺帽產生 7.5 N m 的力矩。他在離螺帽 25 cm 的扳手末端垂直於手柄施力。求所需的力。',
    r'A student needs to produce a moment of 7.5 N m about a nut. He pushes perpendicular to the handle at the end of a spanner, 25 cm from the nut. Find the force needed.',
    r'$F\times0.25=7.5$ (1M)，$F=%s$ N (1A)' % sf(M / d, 2), r'$F\times0.25=7.5$ (1M), $F=%s$ N (1A)' % sf(M / d, 2)))

m, d = 1.2, 0.85
Q.append(s(1, T, 2, 3,
    r'一個 1.2 kg 的鳥籠掛在一枝水平輕桿上，懸掛點與桿的轉軸相距 0.85 m。求鳥籠的重量對轉軸的力矩。（取 $g=9.81$ m s$^{-2}$）',
    r'A bird cage of mass 1.2 kg hangs from a light horizontal rod at 0.85 m from the pivot of the rod. Find the moment of the weight of the cage about the pivot. (Take $g=9.81$ m s$^{-2}$.)',
    r'重量 $=1.2\times9.81=%s$ N (1M)；力矩 $=%s\times0.85=%s$ N m (1A)' % (sf(m * g, 3), sf(m * g, 3), sf(m * g * d, 3)),
    r'Weight $=1.2\times9.81=%s$ N (1M); moment $=%s\times0.85=%s$ N m (1A)' % (sf(m * g, 3), sf(m * g, 3), sf(m * g * d, 3))))

F, d = 12, 0.78
Q.append(s(1, T, 2, 3,
    r'一扇門的門柄與門鉸相距 0.78 m。一名學生在門柄上施加一個 12 N 的力，力與門垂直。求這個力對門鉸的力矩。',
    r'The handle of a door is 0.78 m from the hinges. A student applies a force of 12 N at the handle, perpendicular to the door. Find the moment of the force about the hinges.',
    r'$12\times0.78$ (1M) $=%s$ N m (1A)' % sf(F * d, 3), r'$12\times0.78$ (1M) $=%s$ N m (1A)' % sf(F * d, 3)))

F, Lw, a = 70, 0.22, 35
Q.append(s(2, T, 2, 3,
    r'一個 70 N 的力作用於一枝長 0.22 m 的扳手末端，力與手柄成 35$^\circ$。求這個力對螺帽的力矩。',
    r'A force of 70 N acts at the end of a spanner 0.22 m long, at 35$^\circ$ to the handle. Find the moment of the force about the nut.',
    r'力臂 $=0.22\sin35^\circ$ (1M)；力矩 $=70\times0.22\sin35^\circ=%s$ N m (1A)' % sf(F * Lw * sind(a), 3),
    r'Moment arm $=0.22\sin35^\circ$ (1M); moment $=70\times0.22\sin35^\circ=%s$ N m (1A)' % sf(F * Lw * sind(a), 3)))

Lc, a, Wt = 1.5, 40, 60
dd = Lc * cosd(a)
Q.append(s(2, T, 3, 4,
    r'一枝長 1.5 m 的輕桿下端以鉸鏈連接於 O，桿與水平成 40$^\circ$ 向上斜。一個重 60 N 的物體掛在桿的上端。求物體的重量對 O 的力矩。',
    r'A light rod 1.5 m long is hinged at its lower end O and slopes upwards at 40$^\circ$ to the horizontal. An object of weight 60 N hangs from the upper end. Find the moment of the weight about O.',
    r'力臂 = 水平距離 $=1.5\cos40^\circ$ (1M) $=%s$ m (1A)；力矩 $=60\times%s=%s$ N m (1A)' % (sf(dd, 3), sf(dd, 3), sf(Wt * dd, 3)),
    r'Moment arm = horizontal distance $=1.5\cos40^\circ$ (1M) $=%s$ m (1A); moment $=60\times%s=%s$ N m (1A)' % (sf(dd, 3), sf(dd, 3), sf(Wt * dd, 3))))

Lc, a, F = 2.2, 65, 25
dd = Lc * sind(a)
Q.append(s(2, T, 3, 4,
    r'一枝長 2.2 m 的桿下端以鉸鏈連接地面上的 O 點，桿與地面成 65$^\circ$。一個 25 N 的水平力作用於桿的頂端。求這個力對 O 的力矩。',
    r'A rod 2.2 m long is hinged to the ground at its lower end O and makes 65$^\circ$ with the ground. A horizontal force of 25 N acts at the top of the rod. Find the moment of this force about O.',
    r'力臂 = 頂端高度 $=2.2\sin65^\circ$ (1M) $=%s$ m (1A)；力矩 $=25\times%s=%s$ N m (1A)' % (sf(dd, 3), sf(dd, 3), sf(F * dd, 3)),
    r'Moment arm = height of the top $=2.2\sin65^\circ$ (1M) $=%s$ m (1A); moment $=25\times%s=%s$ N m (1A)' % (sf(dd, 3), sf(dd, 3), sf(F * dd, 3))))

Mn, Lw, a = 45, 0.30, 60
F = Mn / (Lw * sind(a))
Q.append(s(2, T, 3, 4,
    r'扭鬆一粒螺帽需要 45 N m 的力矩。一名學生在一枝長 0.30 m 的扳手末端施力，力與手柄成 60$^\circ$。求所需的力。',
    r'A moment of 45 N m is needed to loosen a nut. A student pushes at the end of a spanner 0.30 m long, at 60$^\circ$ to the handle. Find the force needed.',
    r'力臂 $=0.30\sin60^\circ=%s$ m (1M)；$F\times%s=45$ (1M)；$F=%s$ N (1A)' % (sf(Lw * sind(a), 3), sf(Lw * sind(a), 3), sf(F, 3)),
    r'Moment arm $=0.30\sin60^\circ=%s$ m (1M); $F\times%s=45$ (1M); $F=%s$ N (1A)' % (sf(Lw * sind(a), 3), sf(Lw * sind(a), 3), sf(F, 3))))

F, Lt = 15, 0.12
Q.append(s(2, T, 2, 3,
    r'一個 T 形水龍頭手柄全長 0.12 m。一名學生用兩隻手指在手柄兩端各施加 15 N 的力，兩力與手柄垂直、方向相反，並令手柄向同一方向轉動。求兩個力對手柄中心的總力矩。',
    r'A T-shaped tap handle has a total length of 0.12 m. A student uses two fingers to apply 15 N at each end of the handle; the forces are perpendicular to the handle, in opposite directions, and turn it the same way. Find the total moment of the two forces about the centre of the handle.',
    r'每個力的力臂 = 0.06 m，兩個力矩同向 (1M)；總力矩 $=2\times15\times0.06=%s$ N m (1A)' % sf(2 * F * Lt / 2, 2),
    r'Each moment arm = 0.06 m and the two moments are in the same sense (1M); total $=2\times15\times0.06=%s$ N m (1A)' % sf(2 * F * Lt / 2, 2)))

F = 40
Q.append(s(2, T, 2, 3,
    r'一塊薄板可繞 O 點轉動。一個 40 N 的豎直向下的力作用於板上的 P 點，P 在 O 右方 0.30 m、上方 0.40 m。求這個力對 O 的力矩。',
    r'A thin plate can turn about point O. A vertical downward force of 40 N acts at point P on the plate, where P is 0.30 m to the right of and 0.40 m above O. Find the moment of the force about O.',
    r'力豎直，力臂 = 水平距離 0.30 m（不是 OP = 0.50 m）(1M)；力矩 $=40\times0.30=%s$ N m (1A)' % sf(F * 0.3, 3),
    r'The force is vertical, so the moment arm is the horizontal distance 0.30 m (not OP = 0.50 m) (1M); moment $=40\times0.30=%s$ N m (1A)' % sf(F * 0.3, 3)))

F, d, Mn = 50, 0.40, 12
th = math.degrees(math.asin(Mn / (F * d)))
Q.append(s(3, T, 3, 4,
    r'一個 50 N 的力作用於一枝桿上離轉軸 0.40 m 的一點，對轉軸的力矩是 12 N m。求力與桿之間的夾角。',
    r'A force of 50 N acts on a rod at a point 0.40 m from the pivot and has a moment of 12 N m about the pivot. Find the angle between the force and the rod.',
    r'$12=50\times0.40\sin\theta$ (1M)；$\sin\theta=0.6$ (1M)；$\theta=%s^\circ$（或 %s$^\circ$）(1A)' % (sf(th, 3), sf(180 - th, 3)),
    r'$12=50\times0.40\sin\theta$ (1M); $\sin\theta=0.6$ (1M); $\theta=%s^\circ$ (or %s$^\circ$) (1A)' % (sf(th, 3), sf(180 - th, 3))))

Lr, a, Mn = 1.6, 30, 120
Tn = Mn / (Lr * sind(a))
Q.append(s(3, T, 3, 4,
    r'一枝長 1.6 m 的水平桿 OA 以鉸鏈連接牆上 O 點，一條繩由 A 端斜向上連至牆上，繩與桿成 30$^\circ$。繩的張力對 O 的力矩是 120 N m。求繩的張力。',
    r'A horizontal rod OA 1.6 m long is hinged to a wall at O. A rope runs from end A up to the wall and makes 30$^\circ$ with the rod. The moment of the tension about O is 120 N m. Find the tension in the rope.',
    r'O 至繩的垂直距離 $=1.6\sin30^\circ=0.80$ m (1M)；$T\times0.80=120$ (1M)；$T=%s$ N (1A)' % sf(Tn, 3),
    r'Perpendicular distance from O to the rope $=1.6\sin30^\circ=0.80$ m (1M); $T\times0.80=120$ (1M); $T=%s$ N (1A)' % sf(Tn, 3)))

Lc, a, F = 0.175, 35, 420
dd = Lc * cosd(a)
Q.append(s(2, T, 3, 4,
    r'一架單車的曲柄長 0.175 m，在轉軸前方、水平線下 35$^\circ$。單車手在踏板上施加一個 420 N 的豎直向下的力。求這個力對轉軸的力矩。',
    r'The crank of a bicycle is 0.175 m long, in front of the axle and 35$^\circ$ below the horizontal. The cyclist applies a vertical downward force of 420 N on the pedal. Find the moment of this force about the axle.',
    r'力臂 = 水平距離 $=0.175\cos35^\circ$ (1M) $=%s$ m (1A)；力矩 $=420\times%s=%s$ N m (1A)' % (sf(dd, 3), sf(dd, 3), sf(F * dd, 3)),
    r'Moment arm = horizontal distance $=0.175\cos35^\circ$ (1M) $=%s$ m (1A); moment $=420\times%s=%s$ N m (1A)' % (sf(dd, 3), sf(dd, 3), sf(F * dd, 3))))

# =====================================================================
# S：轉向與合力矩（dir）7 題
# =====================================================================
T = 'dir'

A_, B_ = 30 * 0.4, 20 * 0.5
Q.append(s(1, T, 2, 3,
    r'一枝輕桿可繞支點 O 轉動。一個 30 N 的力向下作用於 O 左方 0.40 m，一個 20 N 的力向下作用於 O 右方 0.50 m。求兩個力對 O 的合力矩，並註明方向。',
    r'A light rod can turn about a pivot O. A force of 30 N acts downwards at 0.40 m to the left of O, and a force of 20 N acts downwards at 0.50 m to the right of O. Find the net moment of the two forces about O, stating its sense.',
    r'逆時針 $30\times0.40=12$ N m，順時針 $20\times0.50=10$ N m (1M)；合力矩 $=%s$ N m，逆時針 (1A)' % sf(A_ - B_, 2),
    r'Anticlockwise $30\times0.40=12$ N m, clockwise $20\times0.50=10$ N m (1M); net $=%s$ N m anticlockwise (1A)' % sf(A_ - B_, 2)))

A_, B_ = 450 * 1.2, 380 * 1.5
Q.append(s(1, T, 2, 3,
    r'一名重 450 N 的學生坐在輕身蹺蹺板支點左方 1.2 m，另一名重 380 N 的學生坐在支點右方 1.5 m。求合力矩，並說明蹺蹺板哪一邊會向下。',
    r'A student of weight 450 N sits 1.2 m to the left of the pivot of a light seesaw, and another student of weight 380 N sits 1.5 m to the right of the pivot. Find the net moment and state which side of the seesaw goes down.',
    r'逆時針 540 N m，順時針 570 N m (1M)；合力矩 $=%s$ N m，順時針，右邊向下 (1A)' % sf(B_ - A_, 2),
    r'Anticlockwise 540 N m, clockwise 570 N m (1M); net $=%s$ N m clockwise, the right side goes down (1A)' % sf(B_ - A_, 2)))

ac = 15 * 0.2 + 8 * 0.9
cwm = 10 * 0.6
Q.append(s(2, T, 3, 4,
    r'一枝水平輕桿可繞其左端 O 轉動。三個豎直的力作用於桿上：15 N 向上，離 O 0.20 m；10 N 向下，離 O 0.60 m；8.0 N 向上，離 O 0.90 m。求三個力對 O 的合力矩，並註明方向。',
    r'A light horizontal rod can turn about its left end O. Three vertical forces act on it: 15 N upwards at 0.20 m from O; 10 N downwards at 0.60 m from O; 8.0 N upwards at 0.90 m from O. Find the net moment of the three forces about O, stating its sense.',
    r'逆時針：$15\times0.20+8.0\times0.90=%s$ N m (1M)；順時針：$10\times0.60=6.0$ N m (1M)；合力矩 $=%s$ N m，逆時針 (1A)' % (sf(ac, 3), sf(ac - cwm, 2)),
    r'Anticlockwise: $15\times0.20+8.0\times0.90=%s$ N m (1M); clockwise: $10\times0.60=6.0$ N m (1M); net $=%s$ N m anticlockwise (1A)' % (sf(ac, 3), sf(ac - cwm, 2))))

Q.append(s(2, T, 2, 3,
    r'一塊薄板可繞 O 點轉動。一個 50 N 的水平力（向右）作用於 O 正上方 0.24 m 的一點；一個 30 N 的豎直向下的力作用於 O 正右方 0.50 m 的一點。求兩個力對 O 的合力矩，並註明方向。',
    r'A thin plate can turn about point O. A horizontal force of 50 N (to the right) acts at a point 0.24 m directly above O; a vertical downward force of 30 N acts at a point 0.50 m directly to the right of O. Find the net moment of the two forces about O, stating its sense.',
    r'兩個力矩都是順時針：$50\times0.24=12$ N m，$30\times0.50=15$ N m (1M)；合力矩 $=%s$ N m，順時針 (1A)' % sf(50 * 0.24 + 30 * 0.5, 2),
    r'Both moments are clockwise: $50\times0.24=12$ N m and $30\times0.50=15$ N m (1M); net $=%s$ N m clockwise (1A)' % sf(50 * 0.24 + 30 * 0.5, 2)))

Mw, Mg = 200 * 1.8, 90 * 0.40
Q.append(s(2, T, 3, 4,
    r'一個路牌裝在豎直柱上，柱的底部 O 固定於地面。風對路牌施加一個 200 N 的水平力（向左），作用點在 O 上方 1.8 m；路牌重 90 N，其重量的作用線在柱的右方 0.40 m。求兩個力對 O 的合力矩，並註明方向。',
    r'A road sign is mounted on a vertical post whose base O is fixed to the ground. The wind exerts a horizontal force of 200 N (to the left) acting 1.8 m above O; the sign weighs 90 N and the line of action of its weight is 0.40 m to the right of the post. Find the net moment of the two forces about O, stating its sense.',
    r'風力：逆時針 $200\times1.8=360$ N m (1M)；重量：順時針 $90\times0.40=36$ N m (1M)；合力矩 $=%s$ N m，逆時針 (1A)' % sf(Mw - Mg, 3),
    r'Wind: anticlockwise $200\times1.8=360$ N m (1M); weight: clockwise $90\times0.40=36$ N m (1M); net $=%s$ N m anticlockwise (1A)' % sf(Mw - Mg, 3)))

Md = 20 * 0.5
Ms = 40 * 0.8 * sind(30)
Q.append(s(3, T, 3, 4,
    r'一枝水平輕桿可繞其左端 O 轉動。一個 20 N 的豎直向下的力作用於離 O 0.50 m 處；一個 40 N 的力作用於離 O 0.80 m 的右端，指向右上方，與桿成 30$^\circ$。求兩個力對 O 的合力矩，並註明方向。',
    r'A light horizontal rod can turn about its left end O. A vertical downward force of 20 N acts at 0.50 m from O; a force of 40 N acts at the right end, 0.80 m from O, directed up to the right at 30$^\circ$ to the rod. Find the net moment of the two forces about O, stating its sense.',
    r'20 N：順時針 10 N m (1M)；40 N：力臂 $=0.80\sin30^\circ=0.40$ m，逆時針 $40\times0.40=16$ N m (1M)；合力矩 $=%s$ N m，逆時針 (1A)' % sf(Ms - Md, 2),
    r'20 N: clockwise 10 N m (1M); 40 N: moment arm $=0.80\sin30^\circ=0.40$ m, anticlockwise $40\times0.40=16$ N m (1M); net $=%s$ N m anticlockwise (1A)' % sf(Ms - Md, 2)))

Mac = 18 * 0.25
Fx = (Mac + 3.0) / 0.60
Q.append(s(3, T, 3, 4,
    r'一枝輕桿可繞支點 O 轉動。一個 18 N 的力向下作用於 O 左方 0.25 m，另一個力 $F$ 向下作用於 O 右方 0.60 m。若兩個力對 O 的合力矩是 3.0 N m 順時針，求 $F$。',
    r'A light rod can turn about a pivot O. A force of 18 N acts downwards at 0.25 m to the left of O, and another force $F$ acts downwards at 0.60 m to the right of O. If the net moment of the two forces about O is 3.0 N m clockwise, find $F$.',
    r'18 N：逆時針 $18\times0.25=4.5$ N m (1M)；$0.60F-4.5=3.0$ (1M)；$F=%s$ N (1A)' % sf(Fx, 3),
    r'18 N: anticlockwise $18\times0.25=4.5$ N m (1M); $0.60F-4.5=3.0$ (1M); $F=%s$ N (1A)' % sf(Fx, 3)))


# =====================================================================
def _selfcheck():
    from collections import Counter
    assert len(Q) == 100, len(Q)
    cnt = Counter((q['topic'], q['kind']) for q in Q)
    assert cnt == Counter({('moment', 'MC'): 33, ('moment', 'SQ'): 20, ('moment', 'S'): 13,
                           ('dir', 'MC'): 17, ('dir', 'SQ'): 10, ('dir', 'S'): 7}), cnt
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
    for opts, cor, let in CHECK:
        assert opts['ABCD'.index(let)] == cor, (opts, cor, let)
    # 重算幾個關鍵數值
    assert sf(60 * 0.25 * sind(40)) == '9.64' and sf(20 * 1.6 * cosd(30)) == '27.7'
    assert sf(400 * 0.17 * cosd(50)) == '43.7' and sf(9.0 / (0.75 * sind(40))) == '18.7'
    assert sf(24 / (0.32 * sind(55))) == '91.6' and sf(20 * 0.4 * sind(45)) == '5.66'
    d = Counter(q['diff'] for q in Q)
    a = Counter(q['answer'] for q in Q if q['kind'] == 'MC')
    nf = sum(1 for q in Q if q.get('fig') or q.get('fig_zh'))
    sqf = sum(1 for q in Q if q['kind'] == 'SQ' and (q.get('fig') or q.get('fig_zh')))
    return dict(diff=dict(sorted(d.items())), ans=dict(sorted(a.items())), figs=nf, sq_with_fig=sqf)


if __name__ == '__main__':
    print(_selfcheck())
else:
    _selfcheck()
