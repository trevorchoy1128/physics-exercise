# B5 新題批次 B5-b6：轉向與合力矩（dir）、重心與均勻桿（cg）、力矩的定義（moment）——以生活應用及米尺實驗為主
import math
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))

TOPICS = {
    'dir': {'zh': '轉向與合力矩', 'en': 'Sense of rotation and net moment'},
    'cg': {'zh': '重心與均勻桿', 'en': 'Centre of gravity and uniform rods'},
    'moment': {'zh': '力矩的定義', 'en': 'Moment of a force'},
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
DEG = r'$^\circ$'
W2 = {'zh': {'pot': '花盆的重量', 'table': '桌子', 'coin': '硬幣', 'edge': '桌邊', 'sand': '沙灘', 'light': '交通燈',
             'bucket': '水桶', 'handle': '手柄', 'drum': '轉鼓', 'tail': '尾翼', 'head': '箭頭', 'belt': '皮帶',
             'sign': '招牌', 'rule': '米尺', 'nonu': '（非均勻）'},
      'en': {'pot': 'weight of pot', 'table': 'table', 'coin': 'coin', 'edge': 'table edge', 'sand': 'sand', 'light': 'traffic light',
             'bucket': 'bucket', 'handle': 'handle', 'drum': 'drum', 'tail': 'tail fin', 'head': 'pointer', 'belt': 'belt',
             'sign': 'sign', 'rule': 'metre rule', 'nonu': '(non-uniform)'}}


def addx(fig, extra):
    return fig[:-len(END)] + extra + END


def tiltx(L, ang, Lc, tdim, flist, Llab, alab, base='hinge', side=1, Opos='below'):
    """斜桿（O 為轉軸），長度標示只到 tdim 比例處，放在角度弧的另一邊。"""
    s = PIC
    ex, ey = Lc * cosd(ang), Lc * sind(ang)
    if base == 'ground':
        s += ground(-0.8, ex + 1.0, 0)
    s += r'\draw[line width=2.4pt] (0,0) -- (%.3f,%.3f);' % (ex, ey)
    s += r'\draw[thick,fill=white] (0,0) circle (0.09); \node[%s,inner sep=3pt] at (0,0) {O};' % Opos
    s += r'\draw[dashed,gray] (0,0) -- (1.4,0);'
    s += angarc(0, 0, min(0, ang), max(0, ang), 0.8, alab, 1.15)
    for f in flist:
        t, fa, ln, lab = f[:4]
        pos = f[4] if len(f) > 4 else None
        s += dot(t * ex, t * ey) + arrp(t * ex, t * ey, fa, ln, lab, pos)
    ux, uy = -sind(ang) * 0.45 * side, cosd(ang) * 0.45 * side
    s += r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (%.3f,%.3f) -- (%.3f,%.3f) node[midway,%s,inner sep=2pt] {%s};' % (
        ux, uy, tdim * ex + ux, tdim * ey + uy, 'above left' if side > 0 else 'below left', Llab)
    return s + END


def mrule(L, piv=None, hangs=(), ups=(), sc=0.085, note=None):
    """米尺：0–100 cm（sc 每 cm 的長度）。piv：刀口位置（cm）；hangs：(cm, 標籤) 用線懸掛的砝碼；ups：(cm, 標籤) 向上的力。"""
    Wd = 100 * sc
    s = PIC + r'\filldraw[fill=gray!8,draw=black,thick] (0,-0.12) rectangle (%.3f,0.12);' % Wd
    upx = [u[0] for u in ups]
    for k in range(0, 101, 10):
        x = k * sc
        s += r'\draw (%.3f,0.12) -- (%.3f,0.0);' % (x, x)
        if k not in upx:
            s += r'\node[above,inner sep=1pt,font=\scriptsize] at (%.3f,0.12) {%d};' % (x, k)
    for k in range(5, 100, 10):
        x = k * sc
        s += r'\draw (%.3f,0.12) -- (%.3f,0.06);' % (x, x)
    s += r'\node[right,inner sep=1pt,font=\scriptsize] at (%.3f,0.22) {cm};' % (Wd + 0.3)
    if piv is not None:
        s += pivot(piv * sc, -0.12)
    for cm, lab in hangs:
        x = cm * sc
        s += r'\draw (%.3f,-0.12) -- (%.3f,-0.85);' % (x, x)
        s += r'\filldraw[fill=gray!40,draw=black] (%.3f,-0.85) rectangle (%.3f,-1.3);' % (x - 0.25, x + 0.25)
        s += r'\node[below,inner sep=2pt,font=\footnotesize] at (%.3f,-1.3) {%s};' % (x, lab)
    for cm, lab in ups:
        x = cm * sc
        s += arr(x, 0.12, 0, 1.0, lab, 'above')
    if note:
        s += r'\node[left,font=\footnotesize] at (-0.2,0) {%s};' % note
    return s + END


def lever(L, Lc, fang, Flab, Llab, alab, Olab='O'):
    """水平槓桿：O 為支點，力作用於末端，方向角 fang；alab 為力與桿的夾角。"""
    s = PIC + rod(0, Lc + 0.3, 0, 0.12)
    s += r'\filldraw[fill=gray!30,draw=black,thick] (0,-0.06) -- (-0.22,-0.45) -- (0.22,-0.45) -- cycle;'
    s += r'\node[above,inner sep=3pt] at (0,0.06) {%s};' % Olab
    s += dot(Lc, 0)
    s += r'\draw[dashed,gray] (%.3f,0) -- (%.3f,0);' % (Lc + 0.3, Lc + 1.4)
    s += arrp(Lc, 0, fang, 1.6, Flab)
    a1, a2 = sorted([0, fang])
    s += angarc(Lc, 0, a1, a2, 0.7, alab, 1.08)
    s += dimh(0, Lc, 0.6 if fang < 0 else -0.75, Llab, 'above' if fang < 0 else 'below')
    return s + END


def pole_rope(L, H, D, Tlab, sc=0.8):
    h, d = H * sc, D * sc
    s = PIC + ground(-1.0, d + 0.8, 0)
    s += r'\draw[line width=3pt] (0,0) -- (0,%.3f);' % h
    s += r'\draw[thick,fill=white] (0,0) circle (0.09); \node[below left,inner sep=2pt] at (-0.05,0) {O};'
    s += r'\draw[thick] (0,%.3f) -- (%.3f,0); \fill (%.3f,0) circle (1.8pt);' % (h, d, d)
    s += r'\node[above left,inner sep=2pt] at (0,%.3f) {P};' % h
    ln = 1.2
    ux, uy = d / math.hypot(d, h), -h / math.hypot(d, h)
    s += arr(0, h, ln * ux, ln * uy, None)
    s += r'\node[above right,inner sep=3pt] at (%.3f,%.3f) {%s};' % (ln * ux / 2, h + ln * uy / 2, Tlab)
    s += dimv(-0.6, 0, h, '%s m' % sf(H, 2), 'left')
    s += dimh(0, d, -0.5, '%s m' % sf(D, 2))
    return s + END


def lpole(L, H, A, sc=0.7):
    yw, a = H * sc, A * sc
    h = yw + 0.45
    s = PIC + ground(-1.2, a + 2.0, 0)
    s += r'\draw[line width=3pt] (0,0) -- (0,%.3f) -- (%.3f,%.3f);' % (h, a, h)
    s += r'\draw[thick,fill=white] (0,0) circle (0.09); \node[below right,inner sep=2pt] at (0.05,0) {O};'
    s += r'\filldraw[fill=gray!40,draw=black,thick] (%.3f,%.3f) rectangle (%.3f,%.3f);' % (a - 0.18, h - 0.05, a + 0.18, h - 0.85)
    s += r'\draw[->,very thick] (%.3f,%.3f) -- (%.3f,%.3f) node[below,inner sep=2pt] {200 N};' % (a, yw, a, yw - 1.3)
    s += r'\draw[->,very thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (a + 1.7, yw, a + 0.2, yw)
    s += r'\node[above,inner sep=2pt] at (%.3f,%.3f) {150 N};' % (a + 1.1, yw)
    s += r'\draw[gray,dashed] (-0.75,%.3f) -- (%.3f,%.3f);' % (yw, a - 0.2, yw)
    s += dimv(-0.6, 0, yw, '%s m' % sf(H, 2), 'left')
    s += dimh(0, a, h + 0.5, '%s m' % sf(A, 2), 'above')
    return s + END


def signfig(L, dx, dy, Wlab, sc=2.5):
    x, y = dx * sc, -dy * sc
    s = PIC + wall(0, y - 1.0, 0.9, 'left')
    s += r'\draw[line width=2.5pt] (0,0) -- (%.3f,0);' % (x + 0.7)
    s += r'\draw[thick,fill=white] (0,0) circle (0.09); \node[above right,inner sep=2pt] at (0.05,0.08) {O};'
    s += r'\draw (%.3f,0) -- (%.3f,%.3f) (%.3f,0) -- (%.3f,%.3f);' % (x - 0.5, x - 0.5, y + 0.6, x + 0.5, x + 0.5, y + 0.6)
    s += r'\filldraw[fill=gray!15,draw=black,thick] (%.3f,%.3f) rectangle (%.3f,%.3f);' % (x - 0.7, y + 0.6, x + 0.7, y - 0.6)
    s += r'\node[font=\footnotesize] at (%.3f,%.3f) {%s};' % (x - 0.3, y + 0.3, W2[L]['sign'])
    s += dot(x, y)
    s += r'\draw[->,very thick] (%.3f,%.3f) -- (%.3f,%.3f) node[below,inner sep=2pt] {%s};' % (x, y, x, y - 1.2, Wlab)
    s += dimh(0, x, 0.5, '%s m' % sf(dx, 2), 'above')
    s += r'\draw[gray,dashed] (%.3f,%.3f) -- (%.3f,%.3f);' % (x, y, x + 1.3, y)
    s += r'\draw[gray,dashed] (%.3f,0) -- (%.3f,0);' % (x + 0.7, x + 1.3)
    s += dimv(x + 1.2, y, 0, '%s m' % sf(dy, 2), 'right')
    return s + END


def spanner4(L, Lc=3.6):
    s = PIC
    hexa = ' -- '.join('(%.3f,%.3f)' % (0.38 * cosd(30 + 60 * k), 0.38 * sind(30 + 60 * k)) for k in range(6))
    s += r'\filldraw[fill=gray!30,draw=black,thick] %s -- cycle;' % hexa
    s += r'\filldraw[fill=gray!15,draw=black,thick] (0.5,0.16) -- (%.3f,0.16) -- (%.3f,-0.16) -- (0.5,-0.16) -- cycle;' % (Lc, Lc)
    s += dot(0, 0) + r'\node[below,inner sep=4pt] at (0,-0.33) {O};'
    s += arr(Lc, 0, 0, -1.4, 'P', 'below')
    s += arrp(Lc, 0, 45, 1.5, 'Q', 'above right')
    s += arr(Lc, 0, 0, 1.4, 'R', 'above')
    s += arr(Lc, 0, 1.4, 0, 'S', 'right')
    return s + END


def wheel(L, r_lab, Llab, Rlab, R=1.0):
    s = PIC + r'\filldraw[fill=gray!10,draw=black,thick] (0,0) circle (%.2f);' % R
    s += dot(0, 0) + r'\node[below,inner sep=3pt] at (0,0) {O};'
    s += r'\draw[thick] (%.2f,0) -- (%.2f,-2.2) (%.2f,0) -- (%.2f,-2.2);' % (-R, -R, R, R)
    s += arr(-R, -0.5, 0, -1.3, Llab, 'left') + arr(R, -0.5, 0, -1.3, Rlab, 'right')
    s += r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (0,0) -- (%.3f,%.3f);' % (R * cosd(50), R * sind(50))
    s += r'\node[above right,inner sep=2pt] at (%.3f,%.3f) {%s};' % (R * cosd(50), R * sind(50), r_lab)
    return s + END


def belt(L, r_lab, Tt, Tb, R=1.0):
    s = PIC + r'\filldraw[fill=gray!10,draw=black,thick] (0,0) circle (%.2f);' % R
    s += dot(0, 0) + r'\node[above left,inner sep=2pt] at (0,0) {O};'
    s += r'\draw[thick] (0,%.2f) -- (-3.6,%.2f) (0,%.2f) -- (-3.6,%.2f);' % (R, R, -R, -R)
    s += r'\node[left,font=\footnotesize] at (-3.6,0) {%s};' % W2[L]['belt']
    s += arr(-0.3, R, -1.6, 0, Tt, 'above') + arr(-0.3, -R, -1.6, 0, Tb, 'below')
    s += r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (0,0) -- (%.3f,%.3f);' % (R * cosd(-40), R * sind(-40))
    s += r'\node[below right,inner sep=2pt] at (%.3f,%.3f) {%s};' % (R * cosd(-40), R * sind(-40), r_lab)
    return s + END


def winch(L, Rlab, Hlab, Wlab, Flab, R=0.6, Hd=2.4):
    s = PIC + r'\filldraw[fill=gray!20,draw=black,thick] (0,0) circle (%.2f);' % R
    s += r'\draw[line width=2.5pt] (0,0) -- (%.3f,0);' % (-Hd)
    s += r'\filldraw[fill=gray!50,draw=black] (%.3f,0) circle (0.12);' % (-Hd)
    s += dot(0, 0) + r'\node[above left,inner sep=1pt] at (0,0) {O};'
    s += r'\draw[thick] (%.2f,0) -- (%.2f,-2.3);' % (R, R)
    s += r'\filldraw[fill=gray!40,draw=black,thick] (%.2f,-2.3) -- (%.2f,-2.3) -- (%.2f,-3.0) -- (%.2f,-3.0) -- cycle;' % (R - 0.4, R + 0.4, R + 0.3, R - 0.3)
    s += r'\node[right,inner sep=4pt,font=\footnotesize] at (%.2f,-2.65) {%s};' % (R + 0.35, W2[L]['bucket'])
    s += arr(R, -0.4, 0, -1.2, Wlab, 'right')
    s += arr(-Hd, 1.3, 0, -1.18, None) + r'\node[above,inner sep=2pt] at (%.3f,1.3) {%s};' % (-Hd, Flab)
    s += dimh(-Hd, 0, -0.95, Hlab)
    s += r'\draw[gray] (0,0) -- (0,-1.1);'
    s += r'\draw[{Stealth[length=1.4mm]}-{Stealth[length=1.4mm]}] (0,0) -- (%.3f,%.3f);' % (R * cosd(45), R * sind(45))
    s += r'\node[above right,inner sep=2pt,font=\footnotesize] at (%.3f,%.3f) {%s};' % (R * cosd(45), R * sind(45), Rlab)
    return s + END


def revdoor(L, Lw=2.2, c=1.2):
    s = PIC
    for x2, y2 in ((Lw, 0), (-Lw, 0), (0, Lw), (0, -Lw)):
        s += r'\draw[line width=2.4pt] (0,0) -- (%.2f,%.2f);' % (x2, y2)
    s += r'\draw[gray,dashed] (0,0) circle (%.2f);' % Lw
    s += r'\draw[thick,fill=white] (0,0) circle (0.09); \node[below right,inner sep=2pt] at (0.05,-0.05) {O};'
    s += dot(Lw, 0) + arr(Lw, 0, 0, 1.2, 'A', 'above')
    s += dot(-Lw, 0) + arr(-Lw, 0, 0, -1.2, 'B', 'below')
    s += dot(0, c) + arr(0, c, 1.2, 0, 'C', 'right')
    s += r'\node[font=\footnotesize] at (0,-3.0) {%s};' % ('（俯視圖）' if L == 'zh' else '(top view)')
    return s + END


def vane(L, a=0.40, b=0.30, sc=5.0):
    xa, xb = -a * sc, b * sc
    s = PIC + r'\draw[line width=2pt] (%.3f,0) -- (%.3f,0);' % (xa - 0.2, xb)
    s += r'\filldraw[fill=black] (%.3f,0.25) -- (%.3f,0) -- (%.3f,-0.25) -- cycle;' % (xb, xb + 0.5, xb)
    s += r'\filldraw[fill=gray!30,draw=black,thick] (%.3f,-0.55) rectangle (%.3f,0.55);' % (xa - 0.25, xa + 0.25)
    s += r'\draw[thick,fill=white] (0,0) circle (0.09); \node[below,inner sep=3pt] at (0,-0.05) {O};'
    s += r'\node[above,font=\footnotesize] at (%.3f,0.55) {%s};' % (xa, W2[L]['tail'])
    s += r'\node[above,font=\footnotesize] at (%.3f,0.3) {%s};' % (xb + 0.25, W2[L]['head'])
    s += arr(xa, -1.7, 0, 1.1, None) + r'\node[below,inner sep=2pt] at (%.3f,-1.7) {6.0 N};' % xa
    s += arr(xb, -1.4, 0, 1.1, None) + r'\node[below,inner sep=2pt] at (%.3f,-1.4) {2.0 N};' % xb
    s += dimh(xa, 0, 1.25, '%s m' % sf(a, 2), 'above') + dimh(0, xb, 1.25, '%s m' % sf(b, 2), 'above')
    s += r'\node[font=\footnotesize] at (0,-2.5) {%s};' % ('（俯視圖）' if L == 'zh' else '(top view)')
    return s + END


def overhang(L, tot, over, end, dimlab, mlab, sc, Glab=False):
    """桌面上的尺：長 tot（單位任意），伸出桌邊 over；end='coin' 硬幣放在外端，'hang' 掛在外端。"""
    x1 = over * sc
    x0 = x1 - tot * sc
    s = PIC + r'\filldraw[fill=gray!25,draw=black,thick] (%.3f,-0.3) rectangle (0,0);' % (x0 - 0.8)
    s += r'\draw[thick] (%.3f,-0.3) -- (%.3f,-1.6) (-0.4,-0.3) -- (-0.4,-1.6);' % (x0 - 0.4, x0 - 0.4)
    s += r'\node[font=\footnotesize] at (%.3f,-0.9) {%s};' % ((x0 - 0.4) / 2 - 0.2, W2[L]['table'])
    s += r'\filldraw[fill=gray!8,draw=black,thick] (%.3f,0) rectangle (%.3f,0.16);' % (x0, x1)
    s += r'\node[%s,inner sep=2pt,font=\footnotesize] at (0,-0.3) {E};' % ('below left' if end == 'coin' else 'below right')
    if end == 'coin':
        s += r'\filldraw[fill=gray!55,draw=black] (%.3f,0.16) rectangle (%.3f,0.3);' % (x1 - 0.5, x1)
        s += r'\node[above,inner sep=2pt,font=\footnotesize] at (%.3f,0.3) {%s};' % (x1 - 0.25, mlab)
    else:
        s += r'\draw (%.3f,0) -- (%.3f,-0.8);' % (x1 - 0.05, x1 - 0.05)
        s += r'\filldraw[fill=gray!40,draw=black] (%.3f,-0.8) rectangle (%.3f,-1.25);' % (x1 - 0.3, x1 + 0.2)
        s += r'\node[right,inner sep=3pt,font=\footnotesize] at (%.3f,-1.02) {%s};' % (x1 + 0.2, mlab)
    if end == 'coin':
        s += r'\draw[gray] (0,-0.3) -- (0,-0.8) (%.3f,0) -- (%.3f,-0.8);' % (x1, x1)
        s += r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (0,-0.7) -- (%.3f,-0.7) node[midway,below,inner sep=2pt] {%s};' % (x1, dimlab)
    else:
        s += r'\draw[gray] (0,0) -- (0,0.75);'
        s += r'\draw[gray] (%.3f,0.16) -- (%.3f,0.75);' % (x1, x1)
        s += r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (0,0.65) -- (%.3f,0.65) node[midway,above,inner sep=2pt] {%s};' % (x1, dimlab)
    return s + END


def vases(L):
    s = PIC + ground(-0.6, 5.2, 0)
    s += r'\filldraw[fill=gray!15,draw=black,thick] (0,0) rectangle (0.8,2.6);'
    s += dot(0.4, 1.3) + r'\node[right,inner sep=2pt] at (0.4,1.3) {G};' + r'\node[below,inner sep=6pt] at (0.4,-0.15) {X};'
    s += r'\filldraw[fill=gray!15,draw=black,thick] (2.6,0) rectangle (4.6,1.0);'
    s += dot(3.6, 0.5) + r'\node[right,inner sep=2pt] at (3.6,0.5) {G};' + r'\node[below,inner sep=6pt] at (3.6,-0.15) {Y};'
    return s + END



Q = []

# =====================================================================
# 力矩的定義（moment）：MC 16、SQ 10、S 6
# =====================================================================
T = 'moment'

# m1 易：車輪扳手（cm 換算）
F, dcm = 120, 35
M = F * dcm / 100
Q.append(mc(1, T,
    r'一名司機用車輪扳手扭鬆汽車車輪的螺帽。他在扳手臂上離螺帽中心 35 cm 處施加一個與扳手臂垂直、大小為 120 N 的力。這個力對螺帽中心的力矩是多少？',
    r'A driver uses a wheel brace to loosen a wheel nut of a car. He applies a force of 120 N perpendicular to the arm of the brace at 35 cm from the centre of the nut. What is the moment of the force about the centre of the nut?',
    NM(M), [NM(F * dcm, 2), NM(F / 0.35), NM(2 * M)], 'D',
    r'力與扳手臂垂直，力臂 = 0.35 m：力矩 $=120\times0.35=%s$ N m。4200 N m：沒有把 cm 換算成 m；343 N m：誤用 $F\div d$；84.0 N m：把距離加倍。' % sf(M, 3),
    r'The force is perpendicular to the arm, so the moment arm is 0.35 m: moment $=120\times0.35=%s$ N m. 4200 N m: cm not converted to m; 343 N m: $F\div d$ used; 84.0 N m: distance doubled.' % sf(M, 3)))
assert NM(F * dcm, 2) == '4200 N m'

# m2 易：門柄
F, d = 15, 0.12
M = F * d
Q.append(mc(1, T,
    r'一名學生向下按一個門柄，令門鎖的轉軸轉動。他施加的力為 15 N，與門柄垂直，作用點與轉軸相距 0.12 m。這個力對轉軸的力矩是多少？',
    r'A student presses down on a door handle to turn the spindle of the lock. The force is 15 N, perpendicular to the handle, and acts 0.12 m from the spindle. What is the moment of the force about the spindle?',
    sf(M, 2) + ' N m', [sf(F * 12, 3) + ' N m', sf(d / F * 100, 2) + ' N m', sf(F / d, 3) + ' N m'], 'A',
    r'力矩 $=Fd=15\times0.12=%s$ N m。180 N m：距離用了 cm；0.80 N m：把距離（cm）除以力；125 N m：誤用 $F\div d$。' % sf(M, 2),
    r'Moment $=Fd=15\times0.12=%s$ N m. 180 N m: distance in cm; 0.80 N m: distance (in cm) divided by force; 125 N m: $F\div d$ used.' % sf(M, 2)))

# m3 易：哪項改變不影響力矩
Q.append(mc(1, T,
    r'一個力作用於一塊可繞 O 點轉動的木板上。下列哪一項改變<strong>不會</strong>改變這個力對 O 的力矩？',
    r'A force acts on a board which can turn about point O. Which of the following changes will <strong>not</strong> change the moment of the force about O?',
    ('把作用點沿力的作用線移動', 'moving the point of application along the line of action of the force'),
    [('增加力的大小', 'increasing the magnitude of the force'),
     ('保持作用點不變，改變力的方向', 'changing the direction of the force while keeping the point of application unchanged'),
     ('把作用點移到離 O 較遠而力的方向不變', 'moving the point of application further from O without changing the direction of the force')], 'B',
    r'力矩 = 力 × O 至作用線的垂直距離。沿作用線移動作用點，作用線不變，垂直距離不變，力矩不變。改變力的大小或方向、或把作用點移離 O（作用線改變）都會改變力矩。',
    r'Moment = force × perpendicular distance from O to the line of action. Moving the point of application along the line of action leaves the line of action, and hence the perpendicular distance, unchanged. Changing the magnitude or direction, or moving the point away from O (which shifts the line of action), changes the moment.'))

# m4 易：花盆掛在牆架（要乘 g，cm 換算）
m, dcm = 0.80, 45
M = m * g * dcm / 100


def potfig(L):
    s = beam(L, 0, 5.0, hingewall='left', forces=[(4.5, 'd', 1.3, W2[L]['pot'], 'above')], dims=[(0, 4.5, '45 cm', -0.6)], Olab='O')
    return s


Q.append(mc(1, T,
    r'一個質量為 0.80 kg 的花盆掛在一枝水平牆架上，懸掛點與牆上的固定點 O 相距 45 cm，如圖所示。花盆的重量對 O 的力矩是多少？（取 $g=9.81$ m s$^{-2}$）',
    r'A flower pot of mass 0.80 kg hangs from a horizontal wall bracket at 45 cm from the fixing point O on the wall, as shown. What is the moment of the weight of the pot about O? (Take $g=9.81$ m s$^{-2}$.)',
    NM(M), [NM(m * dcm / 100), NM(m * g / 0.45), NM(m * g * dcm)], 'D',
    r'重量 $=0.80\times9.81=%s$ N，力矩 $=%s\times0.45=%s$ N m。0.360 N m：漏乘 $g$；17.4 N m：把重量除以距離；353 N m：距離用了 cm。' % (sf(m * g, 3), sf(m * g, 3), sf(M, 3)),
    r'Weight $=0.80\times9.81=%s$ N, moment $=%s\times0.45=%s$ N m. 0.360 N m: $g$ omitted; 17.4 N m: weight divided by distance; 353 N m: distance in cm.' % (sf(m * g, 3), sf(m * g, 3), sf(M, 3)),
    **figs(potfig)))

# m5 中：螺絲批撬油漆罐蓋（斜力）
F, d, a = 30, 0.20, 70
M = F * d * sind(a)
Q.append(mc(2, T,
    r'一名工人把螺絲批的尖端插在油漆罐蓋的邊下，螺絲批擱在罐邊 O 點上，可繞 O 轉動。他在離 O 20 cm 的手柄末端施加一個 30 N 的力，力與螺絲批成 70$^\circ$，如圖所示。這個力對 O 的力矩是多少？',
    r'A worker puts the tip of a screwdriver under the lid of a paint tin. The screwdriver rests on the rim of the tin at O and can turn about O. He applies a force of 30 N at the end of the handle, 20 cm from O, at 70$^\circ$ to the screwdriver, as shown. What is the moment of the force about O?',
    NM(M), [NM(F * d, 2), NM(F * d * cosd(a)), NM(F * 20 * sind(a))], 'C',
    r'力臂 $=0.20\sin70^\circ=%s$ m，力矩 $=30\times0.20\sin70^\circ=%s$ N m。6.0 N m：忽略了角度；2.05 N m：誤用 $\cos70^\circ$；564 N m：距離用了 cm。' % (sf(d * sind(a), 3), sf(M, 3)),
    r'Moment arm $=0.20\sin70^\circ=%s$ m, moment $=30\times0.20\sin70^\circ=%s$ N m. 6.0 N m: angle ignored; 2.05 N m: $\cos70^\circ$ used; 564 N m: distance in cm.' % (sf(d * sind(a), 3), sf(M, 3)),
    **figs(lever, 4.0, -70, '30 N', '20 cm', '70' + DEG)))

# m6 中：方格（判斷題）
Q.append(mc(2, T,
    r'一塊薄板可繞 O 點轉動。三個力 A、B 和 C 在薄板的平面內作用於薄板，如圖所示（每格代表 0.10 m）。A 和 B 的大小相同。下列哪些敘述是正確的？\par (1) A 和 B 對 O 的力矩大小相同。\par (2) C 對 O 的力矩為零。\par (3) A 和 B 使薄板向同一方向轉動。',
    r'A thin plate can turn about point O. Three forces A, B and C act on the plate in its plane, as shown (each square represents 0.10 m). A and B have the same magnitude. Which of the following statements are correct?\par (1) The moments of A and B about O have the same magnitude.\par (2) The moment of C about O is zero.\par (3) A and B tend to turn the plate in the same direction.',
    st('12'), [st('1'), st('13'), st('123')], 'B',
    r'A 的作用線（豎直）與 O 相距 3 格 = 0.30 m；B 的作用線（水平）與 O 也相距 0.30 m，所以力矩大小相同，(1) 正確。C 的作用線穿過 O，力矩為零，(2) 正確。A 使薄板逆時針轉，B 使薄板順時針轉，(3) 錯誤。',
    r'The (vertical) line of action of A is 3 squares = 0.30 m from O; the (horizontal) line of action of B is also 0.30 m from O, so the moments have equal magnitude: (1) is correct. The line of action of C passes through O, so its moment is zero: (2) is correct. A turns the plate anticlockwise but B clockwise: (3) is wrong.',
    fig=grid(7, 6, (2, 2), [(5, 2, 0, 1.4, 'A', 'right'), (2, 5, 1.3, 0, 'B', 'above'), (4, 4, 1.0, 1.0, 'C', 'right')])))

# m7 中：推門桿（逆算力）
M, d = 4.5, 0.75
Q.append(mc(2, T,
    r'要推開一道防煙門，需要對門鉸產生 4.5 N m 的力矩。一名學生在離門鉸 75 cm 處垂直地推門。他最少要施加多大的力？',
    r'A moment of 4.5 N m about the hinges is needed to push open a smoke door. A student pushes perpendicular to the door at 75 cm from the hinges. What is the minimum force he must apply?',
    sf(M / d, 2) + ' N', [sf(M / 75, 2) + ' N', sf(M * d, 2) + ' N', sf(d / M, 2) + ' N'], 'B',
    r'$F=\dfrac{M}{d}=\dfrac{4.5}{0.75}=%s$ N。0.060 N：距離用了 cm；3.4 N：把力矩乘以距離；0.17 N：把距離除以力矩。' % sf(M / d, 2),
    r'$F=\dfrac{M}{d}=\dfrac{4.5}{0.75}=%s$ N. 0.060 N: distance in cm; 3.4 N: moment multiplied by distance; 0.17 N: distance divided by moment.' % sf(M / d, 2)))

# m8 中：啞鈴，手臂斜向下
m, d, a = 5.0, 0.60, 40
M0 = m * g * d
M = M0 * cosd(a)
Q.append(mc(2, T,
    r'一名學生伸直手臂握着一個 5.0 kg 的啞鈴，啞鈴與肩關節 O 相距 0.60 m。手臂向下垂至與水平成 40$^\circ$，如圖所示。啞鈴的重量對 O 的力矩是多少？（取 $g=9.81$ m s$^{-2}$）',
    r'A student holds a 5.0 kg dumbbell with a straight arm. The dumbbell is 0.60 m from the shoulder joint O. The arm is lowered to 40$^\circ$ below the horizontal, as shown. What is the moment of the weight of the dumbbell about O? (Take $g=9.81$ m s$^{-2}$.)',
    NM(M), [NM(M0 * sind(a)), NM(M0), NM(m * d * cosd(a))], 'D',
    r'重量是豎直的，力臂是 O 與啞鈴的水平距離 $=0.60\cos40^\circ=%s$ m，力矩 $=5.0\times9.81\times%s=%s$ N m。18.9 N m：誤用 $\sin40^\circ$；29.4 N m：手臂水平時的力矩，忽略了角度；2.30 N m：漏乘 $g$。' % (sf(d * cosd(a), 3), sf(d * cosd(a), 3), sf(M, 3)),
    r'The weight is vertical, so the moment arm is the horizontal distance from O to the dumbbell $=0.60\cos40^\circ=%s$ m; moment $=5.0\times9.81\times%s=%s$ N m. 18.9 N m: $\sin40^\circ$ used; 29.4 N m: moment with the arm horizontal (angle ignored); 2.30 N m: $g$ omitted.' % (sf(d * cosd(a), 3), sf(d * cosd(a), 3), sf(M, 3)),
    **figs(tiltx, -40, 4.0, 1.0, [(1.0, -90, 1.2, '$mg$', 'below')], '0.60 m', '40' + DEG, side=-1, Opos='left')))

# m9 中：行李箱
F, d, a = 30, 0.90, 40
M = F * d * cosd(a)
Q.append(mc(2, T,
    r'一名旅客拉着一個行李箱，行李箱的輪軸 O 着地，箱身與地面成 40$^\circ$。他在沿箱身離 O 0.90 m 的手柄施加一個 30 N 的豎直向上的力，如圖所示。這個力對 O 的力矩是多少？',
    r'A traveller pulls a suitcase whose wheel axle O is on the ground. The suitcase makes 40$^\circ$ with the ground. He applies a vertical upward force of 30 N on the handle, 0.90 m from O along the suitcase, as shown. What is the moment of this force about O?',
    NM(M), [NM(F * d * sind(a)), NM(F * d), NM(F * d / cosd(a))], 'A',
    r'力是豎直的，力臂是手柄與 O 的水平距離 $=0.90\cos40^\circ=%s$ m，力矩 $=30\times%s=%s$ N m。17.4 N m：誤用 $\sin40^\circ$；27.0 N m：用沿箱身的距離；35.2 N m：誤把距離除以 $\cos40^\circ$。' % (sf(d * cosd(a), 3), sf(d * cosd(a), 3), sf(M, 3)),
    r'The force is vertical, so the moment arm is the horizontal distance from O to the handle $=0.90\cos40^\circ=%s$ m; moment $=30\times%s=%s$ N m. 17.4 N m: $\sin40^\circ$ used; 27.0 N m: distance along the suitcase used; 35.2 N m: distance divided by $\cos40^\circ$.' % (sf(d * cosd(a), 3), sf(d * cosd(a), 3), sf(M, 3)),
    **figs(tiltrod, 40, 4.0, [(1.0, 90, 1.2, '30 N', 'above')], '0.90 m', base='ground', alab='40' + DEG)))

# m10 易：力矩取決於甚麼
Q.append(mc(1, T,
    r'一個力對某轉軸的力矩取決於下列哪些因素？\par (1) 力的大小\par (2) 轉軸至力的作用線的垂直距離\par (3) 被轉動物體的質量',
    r'The moment of a force about a pivot depends on which of the following?\par (1) the magnitude of the force\par (2) the perpendicular distance from the pivot to the line of action of the force\par (3) the mass of the object being turned',
    st('12'), [st('1'), st('2'), st('123')], 'C',
    r'力矩 = 力 × 垂直距離，只取決於 (1) 和 (2)。物體的質量影響物體轉動得多快，但不影響這個力的力矩。',
    r'Moment = force × perpendicular distance, so it depends only on (1) and (2). The mass of the object affects how quickly it turns, not the moment of this force.'))

# m11 中：用繩拉豎直木柱
F, H, a = 200, 3.0, 30
M = F * H * cosd(a)


def postrope(L):
    s = tiltrod(L, 90, 4.0, [(1.0, -30, 1.5, '200 N', 'below')], '3.0 m', base='ground')
    ex = r'\draw[dashed,gray] (0,4.0) -- (1.8,4.0);' + angarc(0, 4.0, -30, 0, 0.9, '30' + DEG, 1.3)
    return addx(s, ex)


Q.append(mc(2, T,
    r'工人要拉倒一枝豎直的舊木柱，木柱的底部 O 可視為轉軸。一條繩繫於木柱上離地 3.0 m 處，工人沿繩施加 200 N 的拉力，繩向下與水平成 30$^\circ$，如圖所示。拉力對 O 的力矩是多少？',
    r'Workers want to pull down an old vertical wooden post whose base O can be treated as a pivot. A rope is tied to the post 3.0 m above the ground and is pulled with a force of 200 N. The rope makes 30$^\circ$ below the horizontal, as shown. What is the moment of the pull about O?',
    NM(F * H * cosd(a)), [NM(F * H * sind(a)), NM(F * H), NM(F * H / cosd(a))], 'C',
    r'O 至繩的垂直距離 $=3.0\cos30^\circ=%s$ m，力矩 $=200\times%s=%s$ N m。300 N m：誤用 $\sin30^\circ$；600 N m：忽略了角度；693 N m：誤把距離除以 $\cos30^\circ$。' % (sf(H * cosd(a), 3), sf(H * cosd(a), 3), sf(M, 3)),
    r'The perpendicular distance from O to the rope $=3.0\cos30^\circ=%s$ m, so the moment $=200\times%s=%s$ N m. 300 N m: $\sin30^\circ$ used; 600 N m: angle ignored; 693 N m: distance divided by $\cos30^\circ$.' % (sf(H * cosd(a), 3), sf(H * cosd(a), 3), sf(M, 3)),
    **figs(postrope)))

# m12 難：扭力扳手，斜力，求最短距離
M, Fmax, a = 60, 250, 60
dmin = M / (Fmax * sind(a))
Q.append(mc(3, T,
    r'要扭緊一顆螺栓需要 60 N m 的力矩。一名技工最多只能施加 250 N 的力，而且由於空間所限，力與扳手手柄只能成 60$^\circ$。施力點與螺栓中心的距離最少是多少？',
    r'A moment of 60 N m is needed to tighten a bolt. A mechanic can apply a force of at most 250 N and, because of limited space, the force can only make 60$^\circ$ with the handle of the spanner. What is the minimum distance between the point of application and the centre of the bolt?',
    sf(dmin, 3) + ' m', [sf(M / Fmax, 3) + ' m', sf(M / (Fmax * cosd(a)), 3) + ' m', sf(M / Fmax * sind(a), 3) + ' m'], 'B',
    r'$Fd\sin60^\circ=M$：$d=\dfrac{60}{250\sin60^\circ}=%s$ m。0.240 m：當作力與手柄垂直；0.480 m：誤用 $\cos60^\circ$；0.208 m：把 $\sin60^\circ$ 乘錯位置。' % sf(dmin, 3),
    r'$Fd\sin60^\circ=M$: $d=\dfrac{60}{250\sin60^\circ}=%s$ m. 0.240 m: force taken as perpendicular; 0.480 m: $\cos60^\circ$ used; 0.208 m: $\sin60^\circ$ multiplied instead of divided.' % sf(dmin, 3)))

# m13 中：停車場閘杆升起
Q.append(mc(2, T,
    r'停車場閘杆可繞一端的轉軸 P 轉動。閘杆由水平位置升至與水平成 60$^\circ$。與水平時比較，閘杆的重量對 P 的力矩有甚麼改變？',
    r'A car park barrier can turn about a pivot P at one end. The barrier is raised from the horizontal to 60$^\circ$ above the horizontal. Compared with the horizontal position, how does the moment of the weight of the barrier about P change?',
    ('減少至原來的一半', 'It is halved.'),
    [('不變', 'It is unchanged.'), ('減少至原來的 0.87 倍', 'It becomes 0.87 times the original value.'),
     ('增加至原來的兩倍', 'It is doubled.')], 'D',
    r'重量豎直向下，力臂是 P 與重心的水平距離 $=d\cos\theta$。$\theta=60^\circ$ 時力臂變為 $d\cos60^\circ=0.5d$，力矩減半。0.87 倍：誤用 $\sin60^\circ$；不變：誤以為力臂是沿閘杆的距離。',
    r'The weight acts vertically, so the moment arm is the horizontal distance from P to the centre of gravity, $d\cos\theta$. At $\theta=60^\circ$ it becomes $d\cos60^\circ=0.5d$, so the moment is halved. 0.87 times: $\sin60^\circ$ used; unchanged: the distance along the barrier wrongly taken as the moment arm.'))

# m14 中：沙灘傘，風力
F, d, a = 40, 1.8, 75
M = F * d * sind(a)
Q.append(mc(2, T,
    r'一把沙灘傘的傘柄插在沙中，傘柄的底部 O 可視為轉軸，傘柄與地面成 75$^\circ$。風對傘面施加一個 40 N 的水平力，作用點在沿傘柄離 O 1.8 m 處，如圖所示。風力對 O 的力矩是多少？',
    r'The pole of a beach umbrella is stuck in the sand; its bottom O can be treated as a pivot, and the pole makes 75$^\circ$ with the ground. The wind exerts a horizontal force of 40 N on the canopy at 1.8 m from O along the pole, as shown. What is the moment of the wind force about O?',
    NM(M), [NM(F * d * cosd(a)), NM(F * d), NM(F * d / sind(a))], 'A',
    r'風力水平，力臂是作用點離地的豎直高度 $=1.8\sin75^\circ=%s$ m，力矩 $=40\times%s=%s$ N m。18.6 N m：誤用 $\cos75^\circ$；72.0 N m：用沿傘柄的距離；74.5 N m：誤把距離除以 $\sin75^\circ$。' % (sf(d * sind(a), 3), sf(d * sind(a), 3), sf(M, 3)),
    r'The wind force is horizontal, so the moment arm is the vertical height of its point of application above O $=1.8\sin75^\circ=%s$ m; moment $=40\times%s=%s$ N m. 18.6 N m: $\cos75^\circ$ used; 72.0 N m: distance along the pole used; 74.5 N m: distance divided by $\sin75^\circ$.' % (sf(d * sind(a), 3), sf(d * sind(a), 3), sf(M, 3)),
    **figs(tiltrod, 75, 4.0, [(1.0, 0, 1.3, '40 N', 'right')], '1.8 m', base='ground', alab='75' + DEG)))

# m15 難：方格中的斜力
F = 20
M = (4 * 2 - 1 * (-1)) / math.sqrt(5) * 0.10 * F
OP = math.sqrt(17) * 0.10
Q.append(mc(3, T,
    r'一塊薄板可繞 O 點轉動。一個 20 N 的力作用於薄板上的 P 點，方向如圖所示（每格代表 0.10 m，力沿方格的對角方向：向左 1 格、向上 2 格）。這個力對 O 的力矩是多少？',
    r'A thin plate can turn about point O. A force of 20 N acts at point P on the plate in the direction shown (each square represents 0.10 m; the force is directed 1 square to the left for every 2 squares up). What is the moment of the force about O?',
    NM(M), [NM(OP * F), NM(7 / math.sqrt(5) * 0.10 * F), NM(0.2 * F, 2)], 'C',
    r'把力分解：水平分量 $20\times\frac{1}{\sqrt5}=8.94$ N（向左），豎直分量 $20\times\frac{2}{\sqrt5}=17.9$ N（向上）。P 在 O 右方 0.40 m、上方 0.10 m。豎直分量的力矩 $17.9\times0.40=7.16$ N m（逆時針），水平分量（向左，作用在 O 上方）的力矩 $8.94\times0.10=0.894$ N m（逆時針）。合共 $%s$ N m。8.25 N m：用 OP 長度作力臂；6.26 N m：把兩個分量的力矩相減；4.0 N m：只用了 0.20 m 作力臂。' % sf(M, 3),
    r'Resolve the force: horizontal component $20\times\frac{1}{\sqrt5}=8.94$ N (to the left), vertical component $20\times\frac{2}{\sqrt5}=17.9$ N (upwards). P is 0.40 m to the right of and 0.10 m above O. Moment of the vertical component $=17.9\times0.40=7.16$ N m (anticlockwise); moment of the horizontal component (leftwards, acting above O) $=8.94\times0.10=0.894$ N m (anticlockwise). Total $=%s$ N m. 8.25 N m: length OP used as the moment arm; 6.26 N m: the two moments subtracted; 4.0 N m: 0.20 m used as the moment arm.' % sf(M, 3),
    fig=grid(7, 5, (1, 1), [(5, 2, -1, 2, '20 N', 'left')], extra=r'\node[right,inner sep=3pt] at (3.0,1.2) {P};')))
assert sf(M, 3) == '8.05' and sf(OP * F, 3) == '8.25'

# m16 易：在門鉸附近推門很費力
Q.append(mc(1, T,
    r'一名學生在很接近門鉸的位置垂直地推門，發覺要用很大的力才能把門推開。下列哪一項是最佳的解釋？',
    r'A student pushes a door perpendicularly at a point very close to the hinges and finds that a very large force is needed to open it. Which of the following is the best explanation?',
    ('推力的力臂很小，要產生開門所需的力矩，須施加很大的力', 'The moment arm of the push is very small, so a very large force is needed to produce the moment required to open the door.'),
    [('門在靠近門鉸的部分較重', 'The door is heavier near the hinges.'),
     ('推力的作用線穿過門鉸，所以力矩為零', 'The line of action of the push passes through the hinges, so its moment is zero.'),
     ('在門鉸附近推門時，力矩與推力的大小無關', 'Near the hinges, the moment does not depend on the size of the push.')], 'A',
    r'力矩 = 力 × 垂直距離。開門需要一定的力矩；在門鉸附近施力，垂直距離很小，所以須用很大的力。推力與門垂直，作用線不穿過門鉸，力矩不是零；力矩與推力成正比；門的重量分布與推門無關。',
    r'Moment = force × perpendicular distance. A certain moment is needed to open the door; near the hinges the perpendicular distance is very small, so a very large force is needed. The push is perpendicular to the door, so its line of action does not pass through the hinges and the moment is not zero; the moment is proportional to the push; how the door’s weight is distributed does not matter here.'))

# ---------------- SQ：moment ----------------
# q1 易：車輪扳手
M, d1, d2 = 90, 0.30, 0.75
Q.append(sq(1, T,
    r'要扭鬆汽車車輪上一顆螺帽，需要對螺帽中心 O 產生 90 N m 的力矩。一名司機用扳手扭螺帽，他在扳手手柄上離 O 0.30 m 處施加一個與手柄垂直的力 $F$，如圖所示。',
    r'A moment of 90 N m about the centre O of a wheel nut is needed to loosen it. A driver uses a spanner and applies a force $F$ perpendicular to the handle at 0.30 m from O, as shown.',
    [P(2, 3, r'求 $F$ 的最小值。', r'Find the minimum value of $F$.',
       r'$F\times0.30=90$ (1M)，$F=%s$ N (1A)' % sf(M / d1, 3), r'$F\times0.30=90$ (1M), $F=%s$ N (1A)' % sf(M / d1, 3), '1M+1A'),
     P(2, 3, r'司機把一條鐵管套在手柄上，改在離 O 0.75 m 處垂直施力。所需的最小力是多少？', r'The driver slips a metal pipe over the handle and pushes perpendicularly at 0.75 m from O instead. What is the minimum force now needed?',
       r'$F\times0.75=90$ (1M)，$F=%s$ N (1A)' % sf(M / d2, 3), r'$F\times0.75=90$ (1M), $F=%s$ N (1A)' % sf(M / d2, 3), '1M+1A'),
     P(1, 2, r'解釋為何力應與手柄垂直。', r'Explain why the force should be perpendicular to the handle.',
       r'力與手柄垂直時，O 至作用線的垂直距離最大（等於 O 至作用點的距離），用相同的力可產生最大的力矩。(1)', r'When the force is perpendicular to the handle, the perpendicular distance from O to its line of action is the largest (equal to the distance to the point of application), so the same force gives the largest moment. (1)', '1')],
    **figs(spanner, 0, 4.2, -90, '$F$', '0.30 m')))

# q2 中：門與彈簧秤的實驗（數據表）
ds = [0.25, 0.40, 0.50, 0.80]
Fs = [9.6, 6.0, 4.8, 3.0]
Mc = 2.4
assert all(abs(a * b - Mc) < 1e-9 for a, b in zip(ds, Fs))
Q.append(sq(2, T,
    r'一名學生研究推開一道門所需的力。她把彈簧秤鈎在門上離門鉸不同距離 $d$ 的位置，沿與門垂直的方向拉，記錄門剛開始轉動時彈簧秤的讀數 $F$。結果如下表所示。',
    r'A student investigates the force needed to open a door. She hooks a spring balance on the door at different distances $d$ from the hinges and pulls perpendicular to the door, recording the reading $F$ when the door just starts to turn. The results are shown in the table.',
    [P(2, 3, r'計算每次的 $F\times d$。', r'Calculate $F\times d$ for each trial.',
       r'四次都是 2.4 N m (2)（全對 2 分；兩至三個正確 1 分）', r'All four give 2.4 N m (2) (all correct 2 marks; two or three correct 1 mark)', '2'),
     P(1, 2, r'由此寫出結論。', r'State a conclusion.',
       r'要開門所需的力矩是固定的（約 2.4 N m），所以 $F$ 與 $d$ 成反比。(1)', r'The moment needed to open the door is constant (about 2.4 N m), so $F$ is inversely proportional to $d$. (1)', '1'),
     P(1, 2, r'預測在 $d=0.30$ m 處拉門時彈簧秤的讀數。', r'Predict the reading of the spring balance when the door is pulled at $d=0.30$ m.',
       r'$F=\dfrac{2.4}{0.30}=%s$ N (1A)' % sf(Mc / 0.30, 2), r'$F=\dfrac{2.4}{0.30}=%s$ N (1A)' % sf(Mc / 0.30, 2), '1A'),
     P(1, 2, r'解釋為何每次都要沿與門垂直的方向拉。', r'Explain why she must pull perpendicular to the door each time.',
       r'這樣力臂才等於 $d$；若斜拉，力臂小於 $d$，$F\times d$ 便不等於力矩。(1)', r'Only then is the moment arm equal to $d$; if she pulls at an angle the moment arm is less than $d$, and $F\times d$ would not equal the moment. (1)', '1')],
    fig=table([('$d$ / m', ['0.25', '0.40', '0.50', '0.80']), ('$F$ / N', ['9.6', '6.0', '4.8', '3.0'])])))

# q3 中：手持水樽，手臂角度
m, d, a = 2.0, 0.65, 30
W_ = m * g
M0 = W_ * d
M1 = M0 * cosd(a)
Q.append(sq(2, T,
    r'一名學生伸直手臂，手握一個 2.0 kg 的水樽，水樽與肩關節 O 相距 0.65 m。（取 $g=9.81$ m s$^{-2}$）',
    r'A student holds a 2.0 kg water bottle with a straight arm. The bottle is 0.65 m from the shoulder joint O. (Take $g=9.81$ m s$^{-2}$.)',
    [P(2, 3, r'手臂水平時，求水樽的重量對 O 的力矩。', r'Find the moment of the weight of the bottle about O when the arm is horizontal.',
       r'$W=2.0\times9.81=%s$ N (1M)；力矩 $=%s\times0.65=%s$ N m (1A)' % (sf(W_, 3), sf(W_, 3), sf(M0, 3)),
       r'$W=2.0\times9.81=%s$ N (1M); moment $=%s\times0.65=%s$ N m (1A)' % (sf(W_, 3), sf(W_, 3), sf(M0, 3)), '1M+1A'),
     P(2, 3, r'學生把手臂舉高至與水平成 30$^\circ$，如圖所示。求此時重量對 O 的力矩。', r'The student raises the arm to 30$^\circ$ above the horizontal, as shown. Find the moment of the weight about O now.',
       r'力臂 $=0.65\cos30^\circ=%s$ m (1M)；力矩 $=%s$ N m (1A)' % (sf(d * cosd(a), 3), sf(M1, 3)),
       r'Moment arm $=0.65\cos30^\circ=%s$ m (1M); moment $=%s$ N m (1A)' % (sf(d * cosd(a), 3), sf(M1, 3)), '1M+1A'),
     P(1, 2, r'在甚麼位置，手臂肌肉要承受的力矩最大？解釋你的答案。', r'In which position must the arm muscles counteract the largest moment? Explain your answer.',
       r'手臂水平時；此時水樽與 O 的水平距離（力臂）最大。(1)', r'When the arm is horizontal; the horizontal distance (moment arm) between the bottle and O is then the largest. (1)', '1')],
    **figs(tiltrod, 30, 4.0, [(1.0, -90, 1.2, '$W$', 'below')], '0.65 m', base='hinge', alab='30' + DEG)))

# q4 難：木柱與斜繩（幾何求垂直距離）
H, D, Tn = 4.0, 3.0, 250
Lr = math.hypot(H, D)
dp = H * D / Lr
Mt = Tn * dp
Q.append(sq(3, T,
    r'一枝豎直的旗桿 OP 高 4.0 m，底部 O 以鉸鏈連接地面。一條拉緊的鋼索把桿頂 P 連接至地面上離 O 3.0 m 的一點，鋼索的張力為 250 N，如圖所示。',
    r'A vertical flagpole OP is 4.0 m tall and is hinged to the ground at its base O. A taut steel cable connects the top P to a point on the ground 3.0 m from O. The tension in the cable is 250 N, as shown.',
    [P(1, 2, r'求鋼索的長度。', r'Find the length of the cable.',
       r'$\sqrt{4.0^2+3.0^2}=%s$ m (1A)' % sf(Lr, 2), r'$\sqrt{4.0^2+3.0^2}=%s$ m (1A)' % sf(Lr, 2), '1A'),
     P(2, 3, r'求 O 至鋼索的垂直距離。', r'Find the perpendicular distance from O to the cable.',
       r'用面積：$\frac12\times4.0\times3.0=\frac12\times%s\times d$ (1M)，$d=%s$ m (1A)' % (sf(Lr, 2), sf(dp, 2)),
       r'By area: $\frac12\times4.0\times3.0=\frac12\times%s\times d$ (1M), $d=%s$ m (1A)' % (sf(Lr, 2), sf(dp, 2)), '1M+1A'),
     P(1, 2, r'求張力對 O 的力矩。', r'Find the moment of the tension about O.',
       r'$250\times%s=%s$ N m (1A)' % (sf(dp, 2), sf(Mt, 3)), r'$250\times%s=%s$ N m (1A)' % (sf(dp, 2), sf(Mt, 3)), '1A'),
     P(2, 3, r'把張力分解為水平及豎直分量，用另一方法驗證 (c) 的答案。', r'Verify your answer to (c) by resolving the tension into horizontal and vertical components.',
       r'水平分量 $=250\times\frac{3.0}{5.0}=150$ N，力臂 4.0 m，力矩 600 N m；豎直分量的作用線穿過 O，力矩為零 (1M)。合共 600 N m，與 (c) 相同 (1A)',
       r'Horizontal component $=250\times\frac{3.0}{5.0}=150$ N with moment arm 4.0 m, giving 600 N m; the vertical component passes through O, so its moment is zero (1M). Total 600 N m, same as (c) (1A)', '1M+1A')],
    **figs(pole_rope, H, D, '250 N')))
assert sf(Mt, 3) == '600'

# q5 易：單車煞車掣
F, d1, d2 = 25, 0.070, 0.040
M = F * d1
Q.append(sq(1, T,
    r'一名單車手用手指按煞車掣。煞車掣可繞轉軸 O 轉動，手指在離 O 7.0 cm 處施加一個 25 N 的力，力與煞車掣垂直。',
    r'A cyclist pulls a brake lever with her fingers. The lever can turn about a pivot O, and her fingers apply a force of 25 N perpendicular to the lever at 7.0 cm from O.',
    [P(2, 3, r'求這個力對 O 的力矩。', r'Find the moment of the force about O.',
       r'$25\times0.070$ (1M) $=%s$ N m (1A)' % sf(M, 3), r'$25\times0.070$ (1M) $=%s$ N m (1A)' % sf(M, 3), '1M+1A'),
     P(2, 3, r'若她改在離 O 4.0 cm 處按掣，要產生相同的力矩，需要多大的力？', r'If she pulls the lever at 4.0 cm from O instead, what force is needed to produce the same moment?',
       r'$F\times0.040=%s$ (1M)，$F=%s$ N (1A)' % (sf(M, 3), sf(M / d2, 3)), r'$F\times0.040=%s$ (1M), $F=%s$ N (1A)' % (sf(M, 3), sf(M / d2, 3)), '1M+1A'),
     P(1, 2, r'由此建議手指應按在煞車掣的哪個位置。', r'Hence suggest where on the lever she should place her fingers.',
       r'離 O 最遠的末端，力臂最大，所需的力最小。(1)', r'At the end furthest from O, where the moment arm is largest and the force needed is smallest. (1)', '1')]))

# q6 中：方格三個力
Q.append(sq(2, T,
    r'一塊薄板可繞固定的轉軸 O 轉動。三個力 P（15 N）、Q（10 N）和 R（12 N）在薄板的平面內作用於薄板，如圖所示（每格代表 0.10 m）。',
    r'A thin plate can turn about a fixed pivot O. Three forces P (15 N), Q (10 N) and R (12 N) act on the plate in its plane, as shown (each square represents 0.10 m).',
    [P(2, 3, r'求 P 和 Q 各自對 O 的力矩的大小。', r'Find the magnitude of the moment of each of P and Q about O.',
       r'P：力臂 0.40 m，力矩 $15\times0.40=6.0$ N m (1)；Q：力臂 0.30 m，力矩 $10\times0.30=3.0$ N m (1)', r'P: moment arm 0.40 m, moment $15\times0.40=6.0$ N m (1); Q: moment arm 0.30 m, moment $10\times0.30=3.0$ N m (1)', '1+1'),
     P(2, 3, r'R 對 O 的力矩是多少？解釋你的答案。', r'What is the moment of R about O? Explain your answer.',
       r'零 (1)；R 的作用線穿過 O，垂直距離為零。(1)', r'Zero (1); the line of action of R passes through O, so the perpendicular distance is zero. (1)', '1+1'),
     P(2, 2, r'把 P 的作用點沿豎直方向向上移 2 格（P 的方向不變）。P 對 O 的力矩會否改變？解釋你的答案。', r'The point of application of P is moved 2 squares vertically upwards (direction of P unchanged). Will the moment of P about O change? Explain.',
       r'不會 (1)；作用點沿作用線移動，作用線不變，O 至作用線的垂直距離仍是 0.40 m。(1)', r'No (1); the point moves along the line of action, which is unchanged, so the perpendicular distance from O is still 0.40 m. (1)', '1+1')],
    fig=grid(8, 6, (2, 1), [(6, 1, 0, 1.6, 'P'), (2, 4, -1.6, 0, 'Q'), (5, 4, 1.1, 1.1, 'R', 'above left')])))

# q7 中：車門（俯視圖，斜力）
F, d, a = 40, 0.90, 60
Fp = F * sind(a)
M = Fp * d


def cardoor(L):
    s = topdoor(L, 4.0, [(3.6, 120, 1.5, '40 N', 'above')], dims=[(0, 3.6, '0.90 m', -0.6)])
    return addx(s, angarc(3.6, 0, 120, 180, 0.6, '60' + DEG, 0.95))


Q.append(sq(2, T,
    r'圖中所示為一道車門的俯視圖，車門可繞門鉸 H 轉動。一名乘客在離 H 0.90 m 的門柄施加一個 40 N 的水平拉力，拉力與車門成 60$^\circ$。',
    r'The figure shows the top view of a car door which can turn about its hinge H. A passenger pulls the handle, 0.90 m from H, with a horizontal force of 40 N at 60$^\circ$ to the door.',
    [P(2, 3, r'求拉力垂直於車門的分量。', r'Find the component of the pull perpendicular to the door.',
       r'$40\sin60^\circ$ (1M) $=%s$ N (1A)' % sf(Fp, 3), r'$40\sin60^\circ$ (1M) $=%s$ N (1A)' % sf(Fp, 3), '1M+1A'),
     P(1, 2, r'求拉力對 H 的力矩。', r'Find the moment of the pull about H.',
       r'$%s\times0.90=%s$ N m (1A)' % (sf(Fp, 3), sf(M, 3)), r'$%s\times0.90=%s$ N m (1A)' % (sf(Fp, 3), sf(M, 3)), '1A'),
     P(2, 3, r'若要用最小的力在門柄產生相同的力矩，乘客應向哪個方向拉？求這個最小的力。', r'To produce the same moment with the smallest force at the handle, in which direction should the passenger pull? Find this minimum force.',
       r'與車門垂直 (1)；$F=\dfrac{%s}{0.90}=%s$ N (1A)' % (sf(M, 3), sf(M / d, 3)), r'Perpendicular to the door (1); $F=\dfrac{%s}{0.90}=%s$ N (1A)' % (sf(M, 3), sf(M / d, 3)), '1+1A')],
    **figs(cardoor)))

# q8 易：釘書機
F, d = 30, 0.12
Q.append(sq(1, T,
    r'一名學生用釘書機釘紙。釘書機的上臂可繞後端的鉸鏈 O 轉動，他在離 O 12 cm 處向下垂直地按上臂，施力 30 N。',
    r'A student uses a stapler. The top arm of the stapler can turn about the hinge O at the back. He presses the arm perpendicularly downwards with a force of 30 N at 12 cm from O.',
    [P(2, 3, r'求這個力對 O 的力矩。', r'Find the moment of the force about O.',
       r'$30\times0.12$ (1M) $=%s$ N m (1A)' % sf(F * d, 2), r'$30\times0.12$ (1M) $=%s$ N m (1A)' % sf(F * d, 2), '1M+1A'),
     P(1, 2, r'解釋為何按在近鉸鏈的位置會較難把釘書釘壓下。', r'Explain why it is harder to staple when pressing near the hinge.',
       r'近鉸鏈處力臂較小，要產生相同的力矩便需要較大的力。(1)', r'Near the hinge the moment arm is smaller, so a larger force is needed for the same moment. (1)', '1')]))

# q9 難：停車場閘杆
Wb, dg, a = 150, 1.6, 50
M0 = Wb * dg
M1 = M0 * cosd(a)
Q.append(sq(3, T,
    r'停車場閘杆可繞轉軸 O 轉動。閘杆重 150 N，重量作用於沿閘杆離 O 1.6 m 的一點。圖中所示為閘杆升至與水平成 50$^\circ$ 時的情況。',
    r'A car park barrier can turn about a pivot O. The barrier weighs 150 N, and its weight acts at a point 1.6 m from O along the barrier. The figure shows the barrier raised to 50$^\circ$ above the horizontal.',
    [P(1, 2, r'閘杆水平時，求重量對 O 的力矩。', r'Find the moment of the weight about O when the barrier is horizontal.',
       r'$150\times1.6=%s$ N m (1A)' % sf(M0, 3), r'$150\times1.6=%s$ N m (1A)' % sf(M0, 3), '1A'),
     P(2, 3, r'求閘杆與水平成 50$^\circ$ 時重量對 O 的力矩。', r'Find the moment of the weight about O when the barrier is at 50$^\circ$ to the horizontal.',
       r'力臂 $=1.6\cos50^\circ=%s$ m (1M)；力矩 $=%s$ N m (1A)' % (sf(dg * cosd(a), 3), sf(M1, 3)),
       r'Moment arm $=1.6\cos50^\circ=%s$ m (1M); moment $=%s$ N m (1A)' % (sf(dg * cosd(a), 3), sf(M1, 3)), '1M+1A'),
     P(1, 2, r'閘杆升至豎直時，重量對 O 的力矩是多少？', r'What is the moment of the weight about O when the barrier is vertical?',
       r'零（重量的作用線穿過 O）(1)', r'Zero (the line of action of the weight passes through O) (1)', '1'),
     P(2, 3, r'閘杆由水平緩慢升至豎直。描述摩打須提供的力矩如何改變，並解釋。', r'The barrier is raised slowly from horizontal to vertical. Describe how the moment that the motor must provide changes, and explain.',
       r'逐漸減少至零 (1)；重量的力臂 $1.6\cos\theta$ 隨角度 $\theta$ 增加而減少，摩打的力矩須與重量的力矩大致相等。(1)', r'It decreases gradually to zero (1); the moment arm of the weight, $1.6\cos\theta$, decreases as $\theta$ increases, and the motor’s moment must roughly equal the moment of the weight. (1)', '1+1')],
    **figs(tiltx, 50, 4.8, 0.5, [(0.5, -90, 1.2, '150 N', 'right')], '1.6 m', '50' + DEG)))

# q10 中：扭力扳手，斜力
M, d, a = 45, 0.30, 70
F = M / d
M2 = F * d * sind(a)
Q.append(sq(2, T,
    r'一名技工用扭力扳手扭緊螺栓 O。扭力扳手會顯示對 O 施加的力矩。他的手在離 O 0.30 m 處施力。',
    r'A mechanic tightens a bolt O with a torque wrench, which displays the moment applied about O. His hand applies a force at 0.30 m from O.',
    [P(2, 3, r'扳手顯示 45 N m，而力與手柄垂直。求他施加的力。', r'The wrench reads 45 N m and the force is perpendicular to the handle. Find the force he applies.',
       r'$F\times0.30=45$ (1M)，$F=%s$ N (1A)' % sf(F, 3), r'$F\times0.30=45$ (1M), $F=%s$ N (1A)' % sf(F, 3), '1M+1A'),
     P(2, 3, r'他以相同大小的力在同一點施力，但力與手柄成 70$^\circ$，如圖所示。求扳手的讀數。', r'He applies a force of the same magnitude at the same point but at 70$^\circ$ to the handle, as shown. Find the reading of the wrench.',
       r'$%s\times0.30\sin70^\circ$ (1M) $=%s$ N m (1A)' % (sf(F, 3), sf(M2, 3)), r'$%s\times0.30\sin70^\circ$ (1M) $=%s$ N m (1A)' % (sf(F, 3), sf(M2, 3)), '1M+1A'),
     P(1, 2, r'解釋為何 (b) 的讀數較小。', r'Explain why the reading in (b) is smaller.',
       r'斜向施力時，O 至作用線的垂直距離（$0.30\sin70^\circ$）小於 0.30 m。(1)', r'With an inclined force, the perpendicular distance from O to the line of action ($0.30\sin70^\circ$) is less than 0.30 m. (1)', '1')],
    **figs(spanner, 0, 4.2, 70, '$F$', '0.30 m', alab='70' + DEG)))

# ---------------- S：moment ----------------
m, d = 3.0, 0.35
Q.append(s(1, T, 2, 3,
    r'一名學生前臂水平，手握一個 3.0 kg 的啞鈴，啞鈴與肘關節相距 0.35 m。求啞鈴的重量對肘關節的力矩。（取 $g=9.81$ m s$^{-2}$）',
    r'A student holds a 3.0 kg dumbbell with the forearm horizontal. The dumbbell is 0.35 m from the elbow joint. Find the moment of the weight of the dumbbell about the elbow. (Take $g=9.81$ m s$^{-2}$.)',
    r'$W=3.0\times9.81=%s$ N (1M)；力矩 $=%s\times0.35=%s$ N m (1A)' % (sf(m * g, 3), sf(m * g, 3), sf(m * g * d, 3)),
    r'$W=3.0\times9.81=%s$ N (1M); moment $=%s\times0.35=%s$ N m (1A)' % (sf(m * g, 3), sf(m * g, 3), sf(m * g * d, 3))))

Q.append(s(1, T, 2, 3,
    r'一個 36 N 的力對一個水龍頭手柄的轉軸產生 9.0 N m 的力矩。求轉軸至力的作用線的垂直距離，答案以 cm 表示。',
    r'A force of 36 N produces a moment of 9.0 N m about the spindle of a tap handle. Find the perpendicular distance from the spindle to the line of action of the force, in cm.',
    r'$d=\dfrac{9.0}{36}=0.25$ m (1M) $=25$ cm (1A)', r'$d=\dfrac{9.0}{36}=0.25$ m (1M) $=25$ cm (1A)'))

F, d, a = 20, 0.15, 50
M = F * d * sind(a)
Q.append(s(2, T, 2, 3,
    r'一個水龍頭的單柄長 15 cm，可繞一端的轉軸轉動。一名學生在手柄末端施加一個 20 N 的力，力與手柄成 50$^\circ$。求這個力對轉軸的力矩。',
    r'The single lever of a tap is 15 cm long and turns about a spindle at one end. A student applies a force of 20 N at the end of the lever at 50$^\circ$ to the lever. Find the moment of the force about the spindle.',
    r'力臂 $=0.15\sin50^\circ=%s$ m (1M)；力矩 $=20\times%s=%s$ N m (1A)' % (sf(d * sind(a), 3), sf(d * sind(a), 3), sf(M, 3)),
    r'Moment arm $=0.15\sin50^\circ=%s$ m (1M); moment $=20\times%s=%s$ N m (1A)' % (sf(d * sind(a), 3), sf(d * sind(a), 3), sf(M, 3))))

F, h1, h2 = 120, 2.5, 1.5
Q.append(s(2, T, 3, 4,
    r'一個路邊廣告牌由一枝豎直柱支撐，柱的底部 O 固定於地面。風對廣告牌施加一個 120 N 的水平力，作用點在 O 上方 2.5 m。(a) 求風力對 O 的力矩。(b) 若廣告牌降低至作用點在 O 上方 1.5 m，風力要多大才產生相同的力矩？',
    r'A roadside advertising board is supported by a vertical post whose base O is fixed to the ground. The wind exerts a horizontal force of 120 N on the board, acting 2.5 m above O. (a) Find the moment of the wind force about O. (b) If the board is lowered so that the force acts 1.5 m above O, what wind force would produce the same moment?',
    r'(a) $120\times2.5=%s$ N m (1A)　(b) $F\times1.5=%s$ (1M)，$F=%s$ N (1A)' % (sf(F * h1, 3), sf(F * h1, 3), sf(F * h1 / h2, 3)),
    r'(a) $120\times2.5=%s$ N m (1A)　(b) $F\times1.5=%s$ (1M), $F=%s$ N (1A)' % (sf(F * h1, 3), sf(F * h1, 3), sf(F * h1 / h2, 3))))

Q.append(s(2, T, 2, 3,
    r'一個力對轉軸產生 150 N cm 的力矩。(a) 把這個力矩以 N m 表示。(b) 若力臂是 6.0 cm，求力的大小。',
    r'A force produces a moment of 150 N cm about a pivot. (a) Express this moment in N m. (b) If the moment arm is 6.0 cm, find the magnitude of the force.',
    r'(a) $150\times0.01=1.5$ N m (1A)　(b) $F=\dfrac{1.5}{0.060}=25$ N (1A)', r'(a) $150\times0.01=1.5$ N m (1A)　(b) $F=\dfrac{1.5}{0.060}=25$ N (1A)'))

F, x, y = 50, 0.40, 0.30
Q.append(s(3, T, 3, 4,
    r'一塊薄板可繞 O 點轉動。一個 50 N 的力作用於薄板上的 P 點，P 在 O 右方 0.40 m、上方 0.30 m。(a) 若力水平向左，求它對 O 的力矩。(b) 若力的方向可以改變，力對 O 的力矩最大可以是多少？此時力的方向如何？',
    r'A thin plate can turn about point O. A force of 50 N acts at point P on the plate, which is 0.40 m to the right of and 0.30 m above O. (a) If the force acts horizontally to the left, find its moment about O. (b) If the direction of the force can be changed, what is the largest possible moment about O? State the direction of the force in this case.',
    r'(a) 力臂 = 0.30 m，力矩 $=50\times0.30=15$ N m (1A)　(b) 力與 OP 垂直時力臂最大 $=\sqrt{0.40^2+0.30^2}=0.50$ m (1M)；最大力矩 $=50\times0.50=25$ N m (1A)',
    r'(a) Moment arm = 0.30 m, moment $=50\times0.30=15$ N m (1A)　(b) The moment arm is largest when the force is perpendicular to OP: $\sqrt{0.40^2+0.30^2}=0.50$ m (1M); largest moment $=50\times0.50=25$ N m (1A)'))


# =====================================================================
# 轉向與合力矩（dir）：MC 17、SQ 10、S 7
# =====================================================================
T = 'dir'

# d1 易：輕桿三個力，哪些順時針
Q.append(mc(1, T,
    r'一枝輕桿可繞其中點 O 轉動。三個豎直的力 $F_1$、$F_2$ 和 $F_3$ 作用於桿上，如圖所示。哪些力對 O 產生順時針力矩？\par (1) $F_1$\par (2) $F_2$\par (3) $F_3$',
    r'A light rod can turn about its mid-point O. Three vertical forces $F_1$, $F_2$ and $F_3$ act on the rod, as shown. Which of the forces produce a clockwise moment about O?\par (1) $F_1$\par (2) $F_2$\par (3) $F_3$',
    st('23'), [st('1'), st('12'), st('13')], 'D',
    r'$F_1$ 在 O 左方向下，使桿逆時針轉；$F_2$ 在 O 左方向上，使桿順時針轉；$F_3$ 在 O 右方向下，使桿順時針轉。',
    r'$F_1$ acts downwards to the left of O, turning the rod anticlockwise; $F_2$ acts upwards to the left of O, turning it clockwise; $F_3$ acts downwards to the right of O, turning it clockwise.',
    **figs(beam, 0, 7.0, 3.5, [(1.0, 'd', 1.1, '$F_1$'), (2.3, 'u', 1.1, '$F_2$'), (6.0, 'd', 1.1, '$F_3$')], Olab='O')))

# d2 易：蹺蹺板合力矩
w1, d1, w2, d2 = 300, 1.5, 250, 2.0
net = w2 * d2 - w1 * d1
Q.append(mc(1, T,
    r'一塊輕蹺蹺板可繞中點的支點轉動。一名重 300 N 的小孩坐在支點左方 1.5 m 處，另一名重 250 N 的小孩坐在支點右方 2.0 m 處。兩名小孩的重量對支點的合力矩是多少？',
    r'A light seesaw can turn about a pivot at its mid-point. A child of weight 300 N sits 1.5 m to the left of the pivot, and another child of weight 250 N sits 2.0 m to the right of the pivot. What is the net moment of the weights of the two children about the pivot?',
    mcw(net, True), [mcw(net, False), mcw(w1 * d1 + w2 * d2, True), ('0', '0')], 'A',
    r'左方小孩：逆時針 $300\times1.5=450$ N m；右方小孩：順時針 $250\times2.0=500$ N m。合力矩 $=500-450=50$ N m，順時針（右方下沉）。950 N m：把兩個相反方向的力矩相加。',
    r'Left child: anticlockwise $300\times1.5=450$ N m; right child: clockwise $250\times2.0=500$ N m. Net moment $=500-450=50$ N m clockwise (the right side goes down). 950 N m: moments in opposite senses added.'))

# d3 易：用最小的力開門
Q.append(mc(1, T,
    r'一名學生想用最小的力推開一道門。他應在哪裏施力，力的方向又應如何？',
    r'A student wants to push open a door with the smallest force. Where should he push, and in what direction?',
    ('在離門鉸最遠的門邊，與門垂直', 'at the edge furthest from the hinges, perpendicular to the door'),
    [('在門的中間，與門垂直', 'at the middle of the door, perpendicular to the door'),
     ('在離門鉸最遠的門邊，沿門面指向門鉸', 'at the edge furthest from the hinges, along the door towards the hinges'),
     (r'在門鉸附近，與門成 45$^\circ$', r'near the hinges, at 45$^\circ$ to the door')], 'B',
    r'力矩 = 力 × 垂直距離。在最遠處垂直施力，力臂最大，所需的力最小。沿門面指向門鉸的力穿過轉軸，力矩為零。',
    r'Moment = force × perpendicular distance. Pushing perpendicularly at the furthest point gives the largest moment arm and hence the smallest force. A force along the door towards the hinges passes through the axis and has zero moment.'))

# d4 中：方格三個力合力矩
M1, M2, M3 = 10 * 0.3, 20 * 0.2, 15 * 0.2
net = M1 + M3 - M2
Q.append(mc(2, T,
    r'一塊薄板可繞 O 點轉動。三個力 $F_1=10$ N、$F_2=20$ N 和 $F_3=15$ N 在薄板的平面內作用於薄板，如圖所示（每格代表 0.10 m）。三個力對 O 的合力矩是多少？',
    r'A thin plate can turn about point O. Three forces $F_1=10$ N, $F_2=20$ N and $F_3=15$ N act on the plate in its plane, as shown (each square represents 0.10 m). What is the net moment of the three forces about O?',
    mcw(net, False), [mcw(net, True), mcw(M1 + M2 + M3, False), mcw(M2 - M1, True)], 'C',
    r'$F_1$：逆時針 $10\times0.30=3.0$ N m；$F_2$：順時針 $20\times0.20=4.0$ N m；$F_3$：逆時針 $15\times0.20=3.0$ N m。合力矩 $=3.0+3.0-4.0=2.0$ N m，逆時針。10 N m：沒有理會方向，全部相加；1.0 N m 順時針：漏了 $F_3$。',
    r'$F_1$: anticlockwise $10\times0.30=3.0$ N m; $F_2$: clockwise $20\times0.20=4.0$ N m; $F_3$: anticlockwise $15\times0.20=3.0$ N m. Net $=3.0+3.0-4.0=2.0$ N m anticlockwise. 10 N m: senses ignored; 1.0 N m clockwise: $F_3$ missed out.',
    fig=grid(8, 5, (3, 2), [(6, 2, 0, 1.6, '$F_1$', 'right'), (3, 4, 1.6, 0, '$F_2$'), (1, 2, 0, -1.6, '$F_3$')])))

# d5 中：旋轉門兩人
A, dA, B, dB = 60, 1.0, 40, 0.80
net = A * dA - B * dB
Q.append(mc(2, T,
    r'兩人同時推一道旋轉門的兩扇不同的門翼，兩個力都與門翼垂直。甲在離中心轉軸 1.0 m 處施力 60 N，乙在離轉軸 0.80 m 處施力 40 N，但乙推的方向令門向相反方向轉。兩個力對轉軸的合力矩是多少？',
    r'Two people push on two different wings of a revolving door at the same time, both perpendicular to the wings. Person X pushes with 60 N at 1.0 m from the central axis; person Y pushes with 40 N at 0.80 m from the axis, but in the sense that would turn the door the opposite way. What is the net moment of the two forces about the axis?',
    ('%s N m，與甲推門的轉向相同' % sf(net, 2), '%s N m, in the sense that X pushes' % sf(net, 2)),
    [('%s N m，與甲推門的轉向相同' % sf(A * dA + B * dB, 2), '%s N m, in the sense that X pushes' % sf(A * dA + B * dB, 2)),
     ('%s N m，與乙推門的轉向相同' % sf(net, 2), '%s N m, in the sense that Y pushes' % sf(net, 2)),
     ('%s N m，與甲推門的轉向相同' % sf((A - B) * dB, 2), '%s N m, in the sense that X pushes' % sf((A - B) * dB, 2))], 'A',
    r'甲：$60\times1.0=60$ N m；乙：$40\times0.80=32$ N m，方向相反。合力矩 $=60-32=28$ N m，與甲的轉向相同。92 N m：把相反方向的力矩相加；16 N m：先把兩力相減再乘以 0.80 m。',
    r'X: $60\times1.0=60$ N m; Y: $40\times0.80=32$ N m in the opposite sense. Net $=60-32=28$ N m in the sense of X. 92 N m: opposite moments added; 16 N m: forces subtracted first and multiplied by 0.80 m.'))

# d6 中：力沿桿移動，力矩如何改變
Q.append(mc(2, T,
    r'一枝水平輕桿可繞其中點 O 轉動。一個大小不變的豎直向下的力作用於桿上，作用點由桿的左端慢慢移至右端。這個力對 O 的力矩如何改變？',
    r'A light horizontal rod can turn about its mid-point O. A vertical downward force of constant magnitude acts on the rod, and its point of application is moved slowly from the left end to the right end. How does the moment of the force about O change?',
    ('逆時針力矩逐漸減少至零，然後變為順時針並逐漸增加', 'It is anticlockwise and decreases to zero, then becomes clockwise and increases.'),
    [('順時針力矩逐漸減少至零，然後變為逆時針並逐漸增加', 'It is clockwise and decreases to zero, then becomes anticlockwise and increases.'),
     ('一直是逆時針，並逐漸增加', 'It is always anticlockwise and increases.'),
     ('大小保持不變，只是方向改變', 'Its magnitude stays constant; only its sense changes.')], 'C',
    r'力在 O 左方向下時使桿逆時針轉，力臂隨作用點接近 O 而減少，到 O 時力矩為零；越過 O 後力使桿順時針轉，力臂逐漸增加。',
    r'To the left of O the downward force turns the rod anticlockwise, and the moment arm decreases as the point approaches O, giving zero at O. Beyond O the force turns the rod clockwise, with the moment arm increasing.'))

# d7 中：扳手四個方向（扭鬆 = 逆時針）
Q.append(mc(2, T,
    r'一名技工用扳手扭鬆螺帽 O。要扭鬆螺帽，扳手須沿圖中的逆時針方向轉動。他在扳手末端施加大小相同的力，方向可以是 P、Q、R 或 S（Q 與扳手成 45$^\circ$，S 沿扳手向外）。哪一個方向的力最有效扭鬆螺帽？',
    r'A mechanic loosens a nut O with a spanner. To loosen the nut, the spanner must turn anticlockwise as seen in the figure. He applies a force of the same magnitude at the end of the spanner in direction P, Q, R or S (Q is at 45$^\circ$ to the spanner and S is along the spanner outwards). Which direction is the most effective for loosening the nut?',
    'R', ['P', 'Q', 'S'], 'C',
    r'R 與扳手垂直，向上，產生逆時針力矩，力臂最大（等於扳手長度）。Q 也產生逆時針力矩，但力臂只有扳手長度 × $\sin45^\circ$；P 產生順時針力矩，會把螺帽扭得更緊；S 的作用線穿過 O，力矩為零。',
    r'R is perpendicular to the spanner and upwards, giving an anticlockwise moment with the largest moment arm (the full length). Q is also anticlockwise but its moment arm is only length × $\sin45^\circ$; P gives a clockwise moment, tightening the nut; S passes through O and has zero moment.',
    **figs(spanner4)))

# d8 中：交通燈柱（重量 + 風力）
Wl, A_, H_, Fw = 200, 2.5, 5.0, 150
Mw, Mf = Wl * A_, Fw * H_
net = Mf - Mw
Q.append(mc(2, T,
    r'一枝 L 形交通燈柱的底部 O 固定於地面。一個重 200 N 的交通燈掛在橫臂末端，其重量的作用線與柱相距 2.5 m。風由右方吹來，對交通燈施加一個 150 N 的水平力，作用線離地 5.0 m，如圖所示。兩個力對 O 的合力矩是多少？（忽略燈柱的重量。）',
    r'The base O of an L-shaped traffic-light pole is fixed to the ground. A traffic light of weight 200 N hangs at the end of the horizontal arm; the line of action of its weight is 2.5 m from the pole. Wind from the right exerts a horizontal force of 150 N on the light, whose line of action is 5.0 m above the ground, as shown. What is the net moment of the two forces about O? (Neglect the weight of the pole.)',
    mcw(net, False, 3), [mcw(Mw + Mf, True, 3), mcw(net, True, 3), mcw(Mw + Mf, False, 3)], 'B',
    r'重量：力臂 2.5 m，順時針 $200\times2.5=500$ N m；風力（向左，作用點在 O 上方 5.0 m）：逆時針 $150\times5.0=750$ N m。合力矩 $=750-500=250$ N m，逆時針。1250 N m：把方向相反的力矩相加。',
    r'Weight: moment arm 2.5 m, clockwise $200\times2.5=500$ N m; wind (to the left, acting 5.0 m above O): anticlockwise $150\times5.0=750$ N m. Net $=750-500=250$ N m anticlockwise. 1250 N m: opposite moments added.',
    **figs(lpole, H_, A_)))

# d9 中：改變力的方向
Q.append(mc(2, T,
    r'一個大小不變的力作用於扳手的末端，力與扳手手柄的夾角 $\theta$ 由 30$^\circ$ 慢慢增加至 150$^\circ$（力一直在同一平面內，作用點不變）。這個力對螺帽的力矩如何改變？',
    r'A force of constant magnitude acts at the end of a spanner. The angle $\theta$ between the force and the handle is increased slowly from 30$^\circ$ to 150$^\circ$ (the force stays in the same plane and the point of application is unchanged). How does the moment of the force about the nut change?',
    ('先增加，在 $\\theta=90^\\circ$ 時最大，然後減少', 'It increases, reaches a maximum at $\\theta=90^\\circ$, then decreases.'),
    [('一直增加', 'It increases all the time.'), ('一直減少', 'It decreases all the time.'),
     ('先減少，在 $\\theta=90^\\circ$ 時為零，然後增加', 'It decreases to zero at $\\theta=90^\\circ$, then increases.')], 'A',
    r'力矩 $=Fd\sin\theta$。$\sin\theta$ 由 0.5 增至 1（$\theta=90^\circ$），再減至 0.5（$\theta=150^\circ$），轉向不變。',
    r'Moment $=Fd\sin\theta$. $\sin\theta$ rises from 0.5 to 1 (at $\theta=90^\circ$) and falls back to 0.5 (at $\theta=150^\circ$); the sense does not change.'))

# d10 難：米尺順時針轉的範圍
m1, d1, m2 = 0.20, 0.20, 0.10
x = m1 * d1 / m2
assert abs(x - 0.40) < 1e-12
Q.append(mc(3, T,
    r'一把均勻米尺的兩端分別是 0 cm 及 100 cm 刻度（0 cm 一端在左），米尺以 50 cm 刻度處的刀口承托。一個 200 g 的砝碼掛在 30 cm 刻度處。一名學生把一個 100 g 的砝碼掛在 50 cm 刻度右方的某處。100 g 砝碼掛在哪個範圍內，米尺會順時針轉動（右端下沉）？',
    r'A uniform metre rule has its 0 cm and 100 cm marks at its two ends (0 cm end on the left) and is supported on a knife-edge at the 50 cm mark. A 200 g mass hangs at the 30 cm mark. A student hangs a 100 g mass somewhere to the right of the 50 cm mark. Within which range should the 100 g mass hang for the rule to turn clockwise (right end going down)?',
    ('90 cm 至 100 cm 刻度之間', 'between the 90 cm and 100 cm marks'),
    [('70 cm 至 100 cm 刻度之間', 'between the 70 cm and 100 cm marks'),
     ('50 cm 至 90 cm 刻度之間', 'between the 50 cm and 90 cm marks'),
     ('60 cm 至 100 cm 刻度之間', 'between the 60 cm and 100 cm marks')], 'D',
    r'米尺均勻，重量作用於 50 cm 處，對刀口沒有力矩。200 g 砝碼的逆時針力矩 $\propto200\times20=4000$ g cm。100 g 砝碼的順時針力矩須大於此值：$100\times d>4000$，$d>40$ cm，即掛在 90 cm 刻度以外（至 100 cm）。70 cm：誤以為兩邊距離相同；50–90 cm：那是米尺逆時針轉（左端下沉）的範圍；60 cm：把 200 g 與 100 g 對調計算。',
    r'The rule is uniform, so its weight acts at 50 cm and has no moment about the knife-edge. The anticlockwise moment of the 200 g mass $\propto200\times20=4000$ g cm. The clockwise moment of the 100 g mass must exceed this: $100\times d>4000$, $d>40$ cm, i.e. beyond the 90 cm mark (up to 100 cm). 70 cm: equal distances assumed; 50–90 cm: the range for anticlockwise rotation (left end going down); 60 cm: the two masses interchanged.'))

# d11 中：判斷題
Q.append(mc(2, T,
    r'下列有關力矩轉向的敘述，哪些是正確的？\par (1) 同一個力對某一點可產生順時針力矩，對另一點卻可產生逆時針力矩。\par (2) 若一個力的作用線穿過轉軸，它對轉軸的力矩為零。\par (3) 兩個大小相等、方向相反而作用線不同的平行力，對任何一點的合力矩都是零。',
    r'Which of the following statements about the sense of moments are correct?\par (1) The same force can have a clockwise moment about one point but an anticlockwise moment about another point.\par (2) If the line of action of a force passes through the pivot, its moment about the pivot is zero.\par (3) Two parallel forces of equal magnitude in opposite directions with different lines of action have zero net moment about any point.',
    st('12'), [st('2'), st('23'), st('123')], 'A',
    r'(1) 正確：轉向取決於力的作用線在該點的哪一邊。(2) 正確：垂直距離為零。(3) 錯誤：這是一對力偶，兩個力矩同向，合力矩 = 力 × 兩作用線的距離，不是零。',
    r'(1) Correct: the sense depends on which side of the point the line of action lies. (2) Correct: the perpendicular distance is zero. (3) Wrong: this is a couple; the two moments have the same sense, and the net moment = force × separation of the lines of action, which is not zero.'))

# d12 易：天平臂
Q.append(mc(1, T,
    r'一枝輕桿以中點懸掛，可自由轉動，起初保持水平。一名學生在桿的右半部掛上一個砝碼。從前面看，桿會怎樣轉動？',
    r'A light rod is suspended at its mid-point and can turn freely; it is initially horizontal. A student hangs a mass on the right half of the rod. Seen from the front, how will the rod turn?',
    ('順時針（右端下沉）', 'clockwise (right end goes down)'),
    [('逆時針（左端下沉）', 'anticlockwise (left end goes down)'), ('不會轉動', 'it will not turn'),
     ('視乎砝碼的質量而定', 'it depends on the mass of the mass hung')], 'B',
    r'砝碼的重量豎直向下，作用於轉軸右方，對轉軸產生順時針力矩；桿本身是輕的，沒有其他力矩，所以桿順時針轉，與砝碼質量無關。',
    r'The weight of the mass acts vertically downwards to the right of the pivot, giving a clockwise moment. The rod is light, so there is no other moment: it turns clockwise whatever the mass.'))

# d13 中：雙腳踩單車
F1, F2, c = 300, 60, 0.17
net = (F1 - F2) * c
Q.append(mc(2, T,
    r'單車的曲柄水平時，前腳在前方踏板施加 300 N 的豎直向下的力，後腳仍放在後方踏板上，施加 60 N 的豎直向下的力。兩個踏板與轉軸的距離都是 0.17 m。兩個力對轉軸的合力矩是多少？',
    r'When the cranks of a bicycle are horizontal, the front foot exerts a vertical downward force of 300 N on the front pedal, while the rear foot, still on the rear pedal, exerts a vertical downward force of 60 N. Both pedals are 0.17 m from the axle. What is the net moment of the two forces about the axle?',
    NM(net), [NM((F1 + F2) * c), NM(F1 * c), '0 N m'], 'D',
    r'兩個踏板在轉軸兩邊，向下的力產生相反方向的力矩：$300\times0.17=51.0$ N m 與 $60\times0.17=10.2$ N m。合力矩 $=51.0-10.2=%s$ N m（使前方踏板向下的方向）。61.2 N m：把力矩相加；51.0 N m：忽略了後腳。' % sf(net, 3),
    r'The pedals are on opposite sides of the axle, so the downward forces give moments in opposite senses: $300\times0.17=51.0$ N m and $60\times0.17=10.2$ N m. Net $=51.0-10.2=%s$ N m (in the sense driving the front pedal down). 61.2 N m: moments added; 51.0 N m: rear foot ignored.' % sf(net, 3)))

# d14 難：斜桿，向上拉力與重量
Fu, W_, Lr, a = 50, 40, 2.0, 30
Mu = Fu * Lr * cosd(a)
Mw = W_ * Lr / 2 * cosd(a)
net = Mu - Mw
Q.append(mc(3, T,
    r'一枝長 2.0 m、重 40 N 的均勻桿 OA 的下端 O 以鉸鏈連接地面，桿與水平成 30$^\circ$。一個 50 N 的豎直向上的力作用於上端 A，如圖所示。兩個力對 O 的合力矩是多少？',
    r'A uniform rod OA, 2.0 m long and of weight 40 N, is hinged to the ground at its lower end O and makes 30$^\circ$ with the horizontal. A vertical upward force of 50 N acts at the upper end A, as shown. What is the net moment of the two forces about O?',
    mcw(net, False, 3), [mcw((Fu * Lr - W_ * Lr / 2) * sind(a), False, 3), mcw(Fu * Lr - W_ * Lr / 2, False, 3), mcw(net, True, 3)], 'B',
    r'兩個力都是豎直的，力臂是水平距離。50 N：力臂 $2.0\cos30^\circ=1.73$ m，逆時針 $%s$ N m；重量作用於中點：力臂 $1.0\cos30^\circ=0.866$ m，順時針 $%s$ N m。合力矩 $=%s$ N m，逆時針。30.0 N m：誤用 $\sin30^\circ$；60.0 N m：忽略了角度。' % (sf(Mu, 3), sf(Mw, 3), sf(net, 3)),
    r'Both forces are vertical, so the moment arms are horizontal distances. 50 N: moment arm $2.0\cos30^\circ=1.73$ m, anticlockwise $%s$ N m; weight at the mid-point: moment arm $1.0\cos30^\circ=0.866$ m, clockwise $%s$ N m. Net $=%s$ N m anticlockwise. 30.0 N m: $\sin30^\circ$ used; 60.0 N m: angle ignored.' % (sf(Mu, 3), sf(Mw, 3), sf(net, 3)),
    **figs(tiltrod, 30, 4.4, [(1.0, 90, 1.2, '50 N', 'above'), (0.5, -90, 0.8, '40 N', 'right')], '2.0 m', base='ground', alab='30' + DEG)))
assert sf((Fu * Lr - W_ * Lr / 2) * sind(a), 3) == '30.0'

# d15 中：滑輪兩邊繩
T1, T2, r = 12, 8.0, 0.050
net = (T1 - T2) * r
Q.append(mc(2, T,
    r'一個半徑為 5.0 cm 的滑輪可繞中心軸 O 轉動。兩條繩繞在滑輪上，分別在左邊及右邊豎直向下拉，拉力為 12 N 及 8.0 N，如圖所示。兩個拉力對 O 的合力矩是多少？',
    r'A pulley of radius 5.0 cm can turn about its central axle O. Two strings wrapped round the pulley pull vertically downwards on its left and right sides with forces of 12 N and 8.0 N, as shown. What is the net moment of the two forces about O?',
    mcw(net, False), [mcw(net, True), mcw((T1 + T2) * r, False), mcw((T1 - T2) * 5, False)], 'C',
    r'左邊 12 N 產生逆時針力矩 $12\times0.050=0.60$ N m；右邊 8.0 N 產生順時針力矩 $8.0\times0.050=0.40$ N m。合力矩 $=0.20$ N m，逆時針。1.0 N m：把兩個力矩相加；20 N m：半徑用了 cm。',
    r'The 12 N on the left gives an anticlockwise moment $12\times0.050=0.60$ N m; the 8.0 N on the right gives a clockwise moment $8.0\times0.050=0.40$ N m. Net $=0.20$ N m anticlockwise. 1.0 N m: moments added; 20 N m: radius in cm.',
    **figs(wheel, '5.0 cm', '12 N', '8.0 N')))

# d16 易：兩人在門的兩邊推
F1, F2, d = 30, 20, 0.80
Q.append(mc(1, T,
    r'兩名小孩在同一道門的兩面推門，兩人都在離門鉸 0.80 m 處垂直地推。一人施力 30 N 要把門推開，另一人施力 20 N 要把門關上。兩個力對門鉸的合力矩是多少？',
    r'Two children push on opposite faces of the same door, both perpendicular to the door at 0.80 m from the hinges. One pushes with 30 N to open the door; the other pushes with 20 N to close it. What is the net moment of the two forces about the hinges?',
    ('%s N m，使門打開' % sf((F1 - F2) * d, 2), '%s N m, tending to open the door' % sf((F1 - F2) * d, 2)),
    [('%s N m，使門打開' % sf((F1 + F2) * d, 2), '%s N m, tending to open the door' % sf((F1 + F2) * d, 2)),
     ('%s N m，使門關上' % sf((F1 - F2) * d, 2), '%s N m, tending to close the door' % sf((F1 - F2) * d, 2)),
     ('%s N m，使門打開' % sf(F1 - F2, 2), '%s N m, tending to open the door' % sf(F1 - F2, 2))], 'D',
    r'兩個力矩方向相反：$30\times0.80=24$ N m（打開）與 $20\times0.80=16$ N m（關上），合力矩 $=8.0$ N m，使門打開。40 N m：把力矩相加；10 N m：只把力相減而沒有乘以距離。',
    r'The two moments are in opposite senses: $30\times0.80=24$ N m (opening) and $20\times0.80=16$ N m (closing). Net $=8.0$ N m, tending to open the door. 40 N m: moments added; 10 N m: forces subtracted without multiplying by the distance.'))

# d17 難：加一個力令合力矩為零
Q.append(mc(3, T,
    r'一塊薄板可繞 O 點轉動。兩個 10 N 的力 $F_1$ 和 $F_2$ 作用於薄板，如圖所示（每格代表 0.10 m）。要在 X 點加一個豎直的力，令作用於薄板的合力矩為零。這個力應是',
    r'A thin plate can turn about point O. Two forces $F_1$ and $F_2$, each of 10 N, act on the plate as shown (each square represents 0.10 m). A vertical force is to be added at point X so that the net moment on the plate is zero. This force should be',
    ('30 N，向下', '30 N downwards'),
    [('30 N，向上', '30 N upwards'), ('20 N，向下', '20 N downwards'), ('15 N，向下', '15 N downwards')], 'A',
    r'$F_1$：逆時針 $10\times0.30=3.0$ N m；$F_2$（向左，作用在 O 上方 0.30 m）：逆時針 $10\times0.30=3.0$ N m。合共逆時針 6.0 N m。X 在 O 右方 0.20 m，所需的力要產生順時針 6.0 N m：向下，$F=\dfrac{6.0}{0.20}=30$ N。20 N：誤用 0.30 m；15 N：只抵消了 $F_1$。',
    r'$F_1$: anticlockwise $10\times0.30=3.0$ N m; $F_2$ (to the left, 0.30 m above O): anticlockwise $10\times0.30=3.0$ N m. Total 6.0 N m anticlockwise. X is 0.20 m to the right of O, so the force must give 6.0 N m clockwise: downwards, $F=\dfrac{6.0}{0.20}=30$ N. 20 N: 0.30 m used; 15 N: only $F_1$ balanced.',
    fig=grid(7, 6, (2, 2), [(5, 2, 0, 1.6, '$F_1$'), (2, 5, -1.6, 0, '$F_2$')],
             extra=r'\fill (2.4,1.2) circle (2pt); \node[below right,inner sep=2pt] at (2.4,1.2) {X};')))

# ---------------- SQ：dir ----------------
# k1 易：輕桿三力
Fa, da, Fb, db, Fc, dc = 6.0, 0.40, 4.0, 0.30, 5.0, 0.50
acw = Fa * da + Fc * dc
cwm = Fb * db
Q.append(sq(1, T,
    r'一枝輕桿可繞 O 點轉動。三個豎直的力作用於桿上：6.0 N 向下作用於 O 左方 0.40 m，4.0 N 向下作用於 O 右方 0.30 m，5.0 N 向上作用於 O 右方 0.50 m，如圖所示。',
    r'A light rod can turn about point O. Three vertical forces act on the rod: 6.0 N downwards at 0.40 m to the left of O, 4.0 N downwards at 0.30 m to the right of O, and 5.0 N upwards at 0.50 m to the right of O, as shown.',
    [P(2, 3, r'寫出每個力對 O 的力矩的轉向（順時針或逆時針）。', r'State the sense (clockwise or anticlockwise) of the moment of each force about O.',
       r'6.0 N：逆時針；4.0 N：順時針；5.0 N：逆時針 (2)（全對 2 分，兩個對 1 分）', r'6.0 N: anticlockwise; 4.0 N: clockwise; 5.0 N: anticlockwise (2) (all correct 2 marks, two correct 1 mark)', '2'),
     P(2, 3, r'求三個力對 O 的合力矩。', r'Find the net moment of the three forces about O.',
       r'逆時針：$6.0\times0.40+5.0\times0.50=%s$ N m；順時針：$4.0\times0.30=%s$ N m (1M)；合力矩 $=%s$ N m，逆時針 (1A)' % (sf(acw, 2), sf(cwm, 2), sf(acw - cwm, 2)),
       r'Anticlockwise: $6.0\times0.40+5.0\times0.50=%s$ N m; clockwise: $4.0\times0.30=%s$ N m (1M); net $=%s$ N m anticlockwise (1A)' % (sf(acw, 2), sf(cwm, 2), sf(acw - cwm, 2)), '1M+1A'),
     P(1, 1, r'桿開始時會向哪個方向轉動？', r'In which direction will the rod start to turn?',
       r'逆時針 (1)', r'Anticlockwise (1)', '1')],
    **figs(beam, 0, 7.0, 3.0, [(1.0, 'd', 1.1, '6.0 N'), (4.5, 'd', 1.1, '4.0 N'), (5.5, 'u', 1.1, '5.0 N')],
           dims=[(1.0, 3.0, '0.40 m', -0.9), (3.0, 4.5, '0.30 m', -0.9), (3.0, 5.5, '0.50 m', -1.5)], Olab='O')))

# k2 中：旋轉門三人
FA, FB, FC, dAB, dC = 50, 45, 70, 1.1, 0.60
MA, MB, MC_ = FA * dAB, FB * dAB, FC * dC
net = MA + MB - MC_
Q.append(sq(2, T,
    r'圖中所示為一道旋轉門的俯視圖，四扇門翼可繞中心轉軸 O 轉動。甲、乙兩人分別在兩扇門翼的外端（離 O 1.1 m）垂直地推門，力 A = 50 N、B = 45 N。丙在另一扇門翼上離 O 0.60 m 處垂直地推門，力 C = 70 N。',
    r'The figure shows the top view of a revolving door; the four wings can turn about the central axis O. Two people push perpendicularly at the outer ends of two wings (1.1 m from O) with forces A = 50 N and B = 45 N. A third person pushes perpendicularly on another wing at 0.60 m from O with force C = 70 N.',
    [P(2, 3, r'求 A、B 和 C 各自對 O 的力矩，並註明轉向。', r'Find the moment of each of A, B and C about O, stating its sense.',
       r'A：$%s$ N m 逆時針；B：$%s$ N m 逆時針；C：$%s$ N m 順時針 (2)' % (sf(MA, 2), sf(MB, 3), sf(MC_, 2)),
       r'A: $%s$ N m anticlockwise; B: $%s$ N m anticlockwise; C: $%s$ N m clockwise (2)' % (sf(MA, 2), sf(MB, 3), sf(MC_, 2)), '2'),
     P(2, 3, r'求合力矩，並指出門會向哪個方向轉動。', r'Find the net moment and state the direction in which the door turns.',
       r'$%s+%s-%s$ (1M) $=%s$ N m，逆時針，門逆時針轉 (1A)' % (sf(MA, 2), sf(MB, 3), sf(MC_, 2), sf(net, 3)),
       r'$%s+%s-%s$ (1M) $=%s$ N m anticlockwise; the door turns anticlockwise (1A)' % (sf(MA, 2), sf(MB, 3), sf(MC_, 2), sf(net, 3)), '1M+1A'),
     P(1, 2, r'丙想減少門所受的合力矩。不改變推力的大小及方向，建議他可以怎樣做，並解釋。', r'The third person wants to reduce the net moment on the door. Without changing the size or direction of his push, suggest what he could do and explain.',
       r'把推的位置移離 O（例如到門翼外端），增加力臂，使順時針力矩增大。(1)', r'Push further from O (e.g. at the outer end of the wing) to increase the moment arm and hence his clockwise moment. (1)', '1')],
    **figs(revdoor)))
assert sf(net, 3) == '62.5'

# k3 中：轆轤（手搖絞盤）
Wbk, r, Fh, Lh = 60, 0.10, 25, 0.30
Mb, Mh = Wbk * r, Fh * Lh
Q.append(sq(2, T,
    r'圖中所示為一個手搖絞盤。繩繞在半徑 0.10 m 的轉鼓上，繩的下端掛着一個重 60 N 的水桶。手柄長 0.30 m，一名工人在手柄末端施加一個 25 N 的豎直向下的力。轉鼓及手柄可繞軸 O 轉動。',
    r'The figure shows a hand winch. A rope is wound on a drum of radius 0.10 m, and a bucket of weight 60 N hangs from the lower end of the rope. The handle is 0.30 m long, and a worker applies a vertical downward force of 25 N at its end. The drum and handle can turn about the axle O.',
    [P(2, 3, r'分別求水桶重量及手的力對 O 的力矩，並註明轉向。', r'Find the moments about O of the weight of the bucket and of the hand’s force, stating their senses.',
       r'水桶：$60\times0.10=%s$ N m，順時針 (1)；手：$25\times0.30=%s$ N m，逆時針 (1)' % (sf(Mb, 2), sf(Mh, 2)),
       r'Bucket: $60\times0.10=%s$ N m clockwise (1); hand: $25\times0.30=%s$ N m anticlockwise (1)' % (sf(Mb, 2), sf(Mh, 2)), '1+1'),
     P(2, 3, r'求合力矩，並說明水桶會上升還是下降。', r'Find the net moment and state whether the bucket will rise or fall.',
       r'$%s-%s=%s$ N m，逆時針 (1A)；轉鼓逆時針轉，繩被捲起，水桶上升 (1)' % (sf(Mh, 2), sf(Mb, 2), sf(Mh - Mb, 2)),
       r'$%s-%s=%s$ N m anticlockwise (1A); the drum turns anticlockwise, winding up the rope, so the bucket rises (1)' % (sf(Mh, 2), sf(Mb, 2), sf(Mh - Mb, 2)), '1A+1'),
     P(1, 2, r'解釋為何手柄要比轉鼓的半徑長。', r'Explain why the handle is longer than the radius of the drum.',
       r'手柄的力臂較大，用比水桶重量小的力便可產生足夠的力矩。(1)', r'The handle gives a larger moment arm, so a force smaller than the weight of the bucket can produce enough moment. (1)', '1')],
    **figs(winch, '0.10 m', '0.30 m', '60 N', '25 N')))

# k4 中：米尺實驗，預測轉向
ms = [(0.100, 20), (0.050, 70), (0.060, 90)]
acw = 0.100 * g * 0.30
cwm = 0.050 * g * 0.20 + 0.060 * g * 0.40
net = cwm - acw
xnew = cwm / (0.100 * g)
Q.append(sq(2, T,
    r'在一個實驗中，一把均勻米尺以 50 cm 刻度處的刀口承托。學生把 100 g、50 g 和 60 g 的砝碼分別掛在 20 cm、70 cm 和 90 cm 刻度處，然後用手扶着米尺使它保持水平，如圖所示。（取 $g=9.81$ m s$^{-2}$）',
    r'In an experiment, a uniform metre rule is supported on a knife-edge at the 50 cm mark. A student hangs masses of 100 g, 50 g and 60 g at the 20 cm, 70 cm and 90 cm marks respectively, and holds the rule horizontal by hand, as shown. (Take $g=9.81$ m s$^{-2}$.)',
    [P(1, 2, r'解釋為何計算力矩時不用考慮米尺的重量。', r'Explain why the weight of the rule need not be considered when calculating moments.',
       r'米尺均勻，重量作用於 50 cm 處，即穿過刀口，力矩為零。(1)', r'The rule is uniform, so its weight acts at the 50 cm mark, through the knife-edge, and has zero moment. (1)', '1'),
     P(3, 4, r'求三個砝碼的重量對刀口的合力矩，並預測學生放手後米尺的轉動方向。', r'Find the net moment of the weights of the three masses about the knife-edge, and predict which way the rule turns when the student lets go.',
       r'逆時針：$0.100\times9.81\times0.30=%s$ N m；順時針：$0.050\times9.81\times0.20+0.060\times9.81\times0.40=%s$ N m (1M)；合力矩 $=%s$ N m，順時針 (1A)；米尺順時針轉（右端下沉）(1)' % (sf(acw, 3), sf(cwm, 3), sf(net, 2)),
       r'Anticlockwise: $0.100\times9.81\times0.30=%s$ N m; clockwise: $0.050\times9.81\times0.20+0.060\times9.81\times0.40=%s$ N m (1M); net $=%s$ N m clockwise (1A); the rule turns clockwise (right end down) (1)' % (sf(acw, 3), sf(cwm, 3), sf(net, 2)), '1M+1A+1'),
     P(2, 3, r'只移動 100 g 砝碼，應把它移到哪個刻度，米尺才可保持水平？', r'If only the 100 g mass is moved, to which mark should it be moved so that the rule stays horizontal?',
       r'$0.100\times9.81\times d=%s$ (1M)，$d=%s$ m，即 %s cm 刻度 (1A)' % (sf(cwm, 3), sf(xnew, 2), sf(50 - xnew * 100, 2)),
       r'$0.100\times9.81\times d=%s$ (1M), $d=%s$ m, i.e. the %s cm mark (1A)' % (sf(cwm, 3), sf(xnew, 2), sf(50 - xnew * 100, 2)), '1M+1A')],
    **figs(mrule, 50, [(20, '100 g'), (70, '50 g'), (90, '60 g')])))
assert sf(50 - xnew * 100, 2) == '16'

# k5 難：方格，求最小的力
Mnet = 8.0 * 0.4 + 6.0 * 0.3 - 10 * 0.2
OQ = 0.3 * math.sqrt(2)
Fmin = Mnet / OQ
Q.append(sq(3, T,
    r'一塊薄板可繞 O 點轉動。三個力 $F_1=8.0$ N、$F_2=6.0$ N 和 $F_3=10$ N 在薄板的平面內作用於薄板，如圖所示（每格代表 0.10 m）。',
    r'A thin plate can turn about point O. Three forces $F_1=8.0$ N, $F_2=6.0$ N and $F_3=10$ N act on the plate in its plane, as shown (each square represents 0.10 m).',
    [P(3, 4, r'求三個力對 O 的合力矩，並註明轉向。', r'Find the net moment of the three forces about O, stating its sense.',
       r'$F_1$：順時針 $8.0\times0.40=3.2$ N m；$F_2$：順時針 $6.0\times0.30=1.8$ N m；$F_3$：逆時針 $10\times0.20=2.0$ N m (2)；合力矩 $=%s$ N m，順時針 (1A)' % sf(Mnet, 2),
       r'$F_1$: clockwise $8.0\times0.40=3.2$ N m; $F_2$: clockwise $6.0\times0.30=1.8$ N m; $F_3$: anticlockwise $10\times0.20=2.0$ N m (2); net $=%s$ N m clockwise (1A)' % sf(Mnet, 2), '2+1A'),
     P(3, 4, r'要在 Q 點加一個力，令合力矩為零。求這個力的最小值，並描述它的方向。', r'A force is to be added at point Q to make the net moment zero. Find the minimum value of this force and describe its direction.',
       r'力與 OQ 垂直時力臂最大：$\text{OQ}=\sqrt{0.30^2+0.30^2}=%s$ m (1M)；$F=\dfrac{%s}{%s}=%s$ N (1A)；方向與 OQ 垂直，產生逆時針力矩（指向左上方）(1)' % (sf(OQ, 3), sf(Mnet, 2), sf(OQ, 3), sf(Fmin, 3)),
       r'The moment arm is largest when the force is perpendicular to OQ: $\text{OQ}=\sqrt{0.30^2+0.30^2}=%s$ m (1M); $F=\dfrac{%s}{%s}=%s$ N (1A); perpendicular to OQ, giving an anticlockwise moment (pointing up to the left) (1)' % (sf(OQ, 3), sf(Mnet, 2), sf(OQ, 3), sf(Fmin, 3)), '1M+1A+1')],
    fig=grid(8, 6, (2, 2), [(6, 2, 0, -1.6, '$F_1$'), (2, 5, 1.6, 0, '$F_2$'), (0, 2, 0, -1.6, '$F_3$')],
             extra=r'\fill (3.0,3.0) circle (1.8pt); \node[above right,inner sep=2pt,fill=white] at (3.0,3.0) {Q};')))

# k6 中：招牌支架 + 風
Ws, dx, dy, Fw = 60, 0.80, 0.50, 30
Mw = Ws * dx
Mf = Fw * dy
Q.append(sq(2, T,
    r'一個重 60 N 的招牌掛在一枝水平支架下，支架以螺栓在 O 點固定於牆上。招牌的重心在 O 右方 0.80 m、下方 0.50 m，如圖所示。（忽略支架的重量。）',
    r'A sign of weight 60 N hangs below a horizontal bracket which is bolted to a wall at O. The centre of gravity of the sign is 0.80 m to the right of and 0.50 m below O, as shown. (Neglect the weight of the bracket.)',
    [P(1, 2, r'求招牌的重量對 O 的力矩，並註明轉向。', r'Find the moment of the weight of the sign about O, stating its sense.',
       r'$60\times0.80=%s$ N m，順時針 (1)' % sf(Mw, 2), r'$60\times0.80=%s$ N m clockwise (1)' % sf(Mw, 2), '1'),
     P(2, 3, r'風對招牌施加一個 30 N 的水平力，作用於招牌的重心，方向指向牆壁（向左）。求重量和風力對 O 的合力矩。', r'The wind exerts a horizontal force of 30 N on the sign at its centre of gravity, towards the wall (to the left). Find the net moment of the weight and the wind force about O.',
       r'風力作用在 O 下方 0.50 m、向左：順時針 $30\times0.50=%s$ N m (1M)；合力矩 $=%s$ N m，順時針 (1A)' % (sf(Mf, 2), sf(Mw + Mf, 2)),
       r'The wind acts 0.50 m below O, to the left: clockwise $30\times0.50=%s$ N m (1M); net $=%s$ N m clockwise (1A)' % (sf(Mf, 2), sf(Mw + Mf, 2)), '1M+1A'),
     P(2, 3, r'若風改為向右吹（大小不變），合力矩變為多少？', r'If the wind blows to the right instead (same magnitude), what does the net moment become?',
       r'風力產生逆時針 %s N m (1M)；合力矩 $=%s$ N m，順時針 (1A)' % (sf(Mf, 2), sf(Mw - Mf, 2)),
       r'The wind gives an anticlockwise %s N m (1M); net $=%s$ N m clockwise (1A)' % (sf(Mf, 2), sf(Mw - Mf, 2)), '1M+1A')],
    **figs(signfig, dx, dy, '60 N')))

# k7 易：蹺蹺板三名小孩
w1, d1, w2, d2 = 350, 1.2, 280, 1.8
M1, M2 = w1 * d1, w2 * d2
Q.append(sq(1, T,
    r'一塊輕蹺蹺板可繞中點的支點轉動。重 350 N 的小孩甲坐在支點左方 1.2 m，重 280 N 的小孩乙坐在支點右方 1.8 m。',
    r'A light seesaw can turn about a pivot at its mid-point. Child X of weight 350 N sits 1.2 m to the left of the pivot, and child Y of weight 280 N sits 1.8 m to the right.',
    [P(2, 3, r'求兩名小孩的重量各自對支點的力矩，並註明轉向。', r'Find the moment of the weight of each child about the pivot, stating its sense.',
       r'甲：$350\times1.2=%s$ N m，逆時針 (1)；乙：$280\times1.8=%s$ N m，順時針 (1)' % (sf(M1, 3), sf(M2, 3)),
       r'X: $350\times1.2=%s$ N m anticlockwise (1); Y: $280\times1.8=%s$ N m clockwise (1)' % (sf(M1, 3), sf(M2, 3)), '1+1'),
     P(2, 2, r'求合力矩，並說明哪一邊會下沉。', r'Find the net moment and state which side goes down.',
       r'$%s-%s=%s$ N m，順時針 (1A)；乙的一邊（右方）下沉 (1)' % (sf(M2, 3), sf(M1, 3), sf(M2 - M1, 2)),
       r'$%s-%s=%s$ N m clockwise (1A); Y’s side (right) goes down (1)' % (sf(M2, 3), sf(M1, 3), sf(M2 - M1, 2)), '1A+1')]))

# k8 中：皮帶輪
Tt, Tb, R = 80, 30, 0.15
Mt, Mb = Tt * R, Tb * R
Q.append(sq(2, T,
    r'一個半徑 0.15 m 的皮帶輪可繞中心軸 O 轉動。皮帶的上段及下段都水平地向左拉，拉力分別為 80 N 及 30 N，如圖所示。',
    r'A belt pulley of radius 0.15 m can turn about its central axle O. The upper and lower parts of the belt both pull horizontally to the left, with tensions of 80 N and 30 N respectively, as shown.',
    [P(2, 3, r'分別求兩個拉力對 O 的力矩，並註明轉向。', r'Find the moment of each tension about O, stating its sense.',
       r'上段（在 O 上方，向左）：$80\times0.15=%s$ N m，逆時針 (1)；下段（在 O 下方，向左）：$30\times0.15=%s$ N m，順時針 (1)' % (sf(Mt, 2), sf(Mb, 2)),
       r'Upper (above O, to the left): $80\times0.15=%s$ N m anticlockwise (1); lower (below O, to the left): $30\times0.15=%s$ N m clockwise (1)' % (sf(Mt, 2), sf(Mb, 2)), '1+1'),
     P(2, 3, r'求合力矩。', r'Find the net moment.',
       r'$%s-%s$ (1M) $=%s$ N m，逆時針 (1A)' % (sf(Mt, 2), sf(Mb, 2), sf(Mt - Mb, 2)), r'$%s-%s$ (1M) $=%s$ N m anticlockwise (1A)' % (sf(Mt, 2), sf(Mb, 2), sf(Mt - Mb, 2)), '1M+1A'),
     P(1, 2, r'解釋為何兩個拉力的方向相同，產生的力矩轉向卻相反。', r'Explain why the two tensions act in the same direction but produce moments in opposite senses.',
       r'兩個拉力的作用線分別在 O 的上方和下方，所以使輪向相反方向轉。(1)', r'Their lines of action lie on opposite sides of O (above and below), so they tend to turn the wheel in opposite senses. (1)', '1')],
    **figs(belt, '0.15 m', '80 N', '30 N')))

# k9 難：力沿桿移動的範圍
F1, a1, F2, Lr_ = 15, 0.40, 10, 0.80
x0 = F1 * a1 / F2
Q.append(sq(3, T,
    r'一枝長 1.20 m 的水平輕桿以離左端 0.40 m 的支點 O 承托。一個 15 N 的豎直向下的力作用於桿的左端。另一個 10 N 的豎直的力可作用於桿上任何一點。',
    r'A light horizontal rod 1.20 m long is supported on a pivot O 0.40 m from its left end. A vertical downward force of 15 N acts at the left end. Another vertical force of 10 N can act at any point on the rod.',
    [P(2, 3, r'若 10 N 的力向下，它應作用於何處，桿的合力矩才是零？', r'If the 10 N force acts downwards, where should it act so that the net moment on the rod is zero?',
       r'$10\times x=15\times0.40$ (1M)，$x=%s$ m，在 O 右方 (1A)' % sf(x0, 2), r'$10\times x=15\times0.40$ (1M), $x=%s$ m to the right of O (1A)' % sf(x0, 2), '1M+1A'),
     P(1, 2, r'在 (a) 的情況下，10 N 的力作用於哪個範圍內，桿會順時針轉？', r'In the case of (a), within what range should the 10 N force act for the rod to turn clockwise?',
       r'O 右方 0.60 m 至 0.80 m（桿的右端）之間 (1)', r'Between 0.60 m and 0.80 m (the right end) to the right of O (1)', '1'),
     P(2, 3, r'若 10 N 的力改為向上，能否令合力矩為零？解釋你的答案。', r'If the 10 N force acts upwards instead, can the net moment be made zero? Explain your answer.',
       r'不能 (1)。向上的力要產生順時針力矩，必須作用在 O 左方，所需距離 $=\dfrac{6.0}{10}=0.60$ m，但 O 左方的桿只有 0.40 m；即使在左端，順時針力矩只有 4.0 N m，小於 6.0 N m。(1)',
       r'No (1). An upward force gives a clockwise moment only if it acts to the left of O, and the distance needed is $\dfrac{6.0}{10}=0.60$ m, but the rod extends only 0.40 m to the left of O; even at the left end the clockwise moment is only 4.0 N m, less than 6.0 N m. (1)', '1+1')],
    **figs(beam, 0, 7.2, 2.4, [(0, 'd', 1.1, '15 N', 'above right')], dims=[(0, 2.4, '0.40 m', -0.9), (2.4, 7.2, '0.80 m', -0.9)], Olab='O')))

# k10 中：風向標
Ft, a, Fh, b = 6.0, 0.40, 2.0, 0.30
Mt_, Mh_ = Ft * a, Fh * b
Q.append(sq(2, T,
    r'圖中所示為一個風向標的俯視圖，風向標可繞豎直軸 O 轉動。一陣風從圖的下方吹來，對尾翼施加 6.0 N 的力，作用點在 O 後方 0.40 m；對箭頭施加 2.0 N 的力，作用點在 O 前方 0.30 m。兩個力都與風向標垂直。',
    r'The figure shows the top view of a weather vane which can turn about a vertical axis O. A gust of wind blows from the bottom of the figure. It exerts a force of 6.0 N on the tail fin, 0.40 m behind O, and a force of 2.0 N on the pointer, 0.30 m in front of O. Both forces are perpendicular to the vane.',
    [P(2, 3, r'分別求兩個力對 O 的力矩，並註明轉向。', r'Find the moment of each force about O, stating its sense.',
       r'尾翼：$6.0\times0.40=%s$ N m，順時針 (1)；箭頭：$2.0\times0.30=%s$ N m，逆時針 (1)' % (sf(Mt_, 2), sf(Mh_, 2)),
       r'Tail fin: $6.0\times0.40=%s$ N m clockwise (1); pointer: $2.0\times0.30=%s$ N m anticlockwise (1)' % (sf(Mt_, 2), sf(Mh_, 2)), '1+1'),
     P(1, 2, r'求合力矩。', r'Find the net moment.',
       r'$%s$ N m，順時針 (1A)' % sf(Mt_ - Mh_, 2), r'$%s$ N m clockwise (1A)' % sf(Mt_ - Mh_, 2), '1A'),
     P(2, 3, r'風向標轉動後，箭頭會指向哪一方？解釋為何尾翼要做得比箭頭大，並裝在離軸較遠處。', r'After the vane turns, which way will the pointer face? Explain why the tail fin is made larger than the pointer and placed further from the axis.',
       r'箭頭指向風吹來的方向（圖的下方）(1)；尾翼受的力較大、力臂較長，令尾翼的力矩一定較大，風向標便會轉至箭頭迎風。(1)',
       r'The pointer faces the direction the wind comes from (the bottom of the figure) (1); the larger force and longer moment arm make the tail fin’s moment always the larger one, so the vane turns until the pointer faces into the wind. (1)', '1+1')],
    **figs(vane)))

# ---------------- S：dir ----------------
M59a, M59c = 16 * 0.35, 9.0 * 0.70
Q.append(s(1, T, 2, 3,
    r'一枝輕桿可繞 O 點轉動。一個 16 N 的力向下作用於 O 左方 0.35 m，一個 9.0 N 的力向下作用於 O 右方 0.70 m。求兩個力對 O 的合力矩，並註明轉向。',
    r'A light rod can turn about point O. A force of 16 N acts downwards at 0.35 m to the left of O, and a force of 9.0 N acts downwards at 0.70 m to the right of O. Find the net moment of the two forces about O, stating its sense.',
    r'逆時針 $16\times0.35=%s$ N m；順時針 $9.0\times0.70=%s$ N m (1M)；合力矩 $=%s$ N m，順時針 (1A)' % (sf(M59a, 2), sf(M59c, 2), sf(M59c - M59a, 2)),
    r'Anticlockwise $16\times0.35=%s$ N m; clockwise $9.0\times0.70=%s$ N m (1M); net $=%s$ N m clockwise (1A)' % (sf(M59a, 2), sf(M59c, 2), sf(M59c - M59a, 2))))
assert (sf(M59a, 2), sf(M59c, 2), sf(M59c - M59a, 2)) == ('5.6', '6.3', '0.70')

Q.append(s(1, T, 2, 3,
    r'兩名小孩在一道門的兩面推門，兩人都在離門鉸 0.70 m 處垂直地推。一人施力 25 N 要開門，另一人施力 18 N 要關門。求合力矩，並說明門會打開還是關上。',
    r'Two children push on opposite faces of a door, both perpendicular to it at 0.70 m from the hinges. One pushes with 25 N to open it and the other with 18 N to close it. Find the net moment and state whether the door opens or closes.',
    r'$(25-18)\times0.70$ (1M) $=%s$ N m，門會打開 (1A)' % sf(7 * 0.70, 2), r'$(25-18)\times0.70$ (1M) $=%s$ N m; the door opens (1A)' % sf(7 * 0.70, 2)))

Q.append(s(1, T, 2, 3,
    r'一把均勻米尺以 50 cm 刻度處的刀口承托。一個 0.50 N 的重物掛在 20 cm 刻度處，一個 0.30 N 的重物掛在 80 cm 刻度處。求兩個重物對刀口的合力矩，並註明轉向。',
    r'A uniform metre rule is supported on a knife-edge at the 50 cm mark. A weight of 0.50 N hangs at the 20 cm mark and a weight of 0.30 N hangs at the 80 cm mark. Find the net moment of the two weights about the knife-edge, stating its sense.',
    r'逆時針 $0.50\times0.30=0.15$ N m；順時針 $0.30\times0.30=0.090$ N m (1M)；合力矩 $=%s$ N m，逆時針 (1A)' % sf(0.15 - 0.09, 2),
    r'Anticlockwise $0.50\times0.30=0.15$ N m; clockwise $0.30\times0.30=0.090$ N m (1M); net $=%s$ N m anticlockwise (1A)' % sf(0.15 - 0.09, 2)))

Q.append(s(2, T, 2, 3,
    r'一名技工用扳手扭鬆一顆生鏽的螺帽。他在離螺帽中心 0.25 m 處垂直地施加 40 N 的力，產生逆時針力矩；鐵鏽的摩擦對螺帽產生 6.0 N m 的順時針力矩。求作用於螺帽的合力矩。',
    r'A mechanic loosens a rusty nut with a spanner. He applies a force of 40 N perpendicular to the spanner at 0.25 m from the centre of the nut, giving an anticlockwise moment; friction from the rust exerts a clockwise moment of 6.0 N m on the nut. Find the net moment on the nut.',
    r'$40\times0.25=10$ N m（逆時針）(1M)；合力矩 $=10-6.0=4.0$ N m，逆時針 (1A)', r'$40\times0.25=10$ N m anticlockwise (1M); net $=10-6.0=4.0$ N m anticlockwise (1A)'))

Q.append(s(2, T, 2, 3,
    r'一個半徑 8.0 cm 的滑輪可繞中心軸轉動。繩在滑輪左邊豎直向下拉 25 N，在右邊豎直向下拉 40 N。求兩個拉力對軸的合力矩，並註明轉向。',
    r'A pulley of radius 8.0 cm can turn about its central axle. A string pulls vertically downwards with 25 N on the left side of the pulley and 40 N on the right side. Find the net moment of the two forces about the axle, stating its sense.',
    r'$(40-25)\times0.080$ (1M) $=%s$ N m，順時針 (1A)' % sf(15 * 0.08, 2), r'$(40-25)\times0.080$ (1M) $=%s$ N m clockwise (1A)' % sf(15 * 0.08, 2)))

Q.append(s(2, T, 2, 3,
    r'一塊長 2.0 m 的輕木板以中點的支點承托。一名重 250 N 的小孩坐在支點左方 0.80 m，一名家長在支點右方 1.0 m 處用手向上托起木板，施力 100 N。求兩個力對支點的合力矩，並註明轉向。',
    r'A light plank 2.0 m long is supported on a pivot at its mid-point. A child of weight 250 N sits 0.80 m to the left of the pivot, and a parent pushes the plank upwards with a force of 100 N at 1.0 m to the right of the pivot. Find the net moment of the two forces about the pivot, stating its sense.',
    r'兩個力都產生逆時針力矩：$250\times0.80=200$ N m，$100\times1.0=100$ N m (1M)；合力矩 $=300$ N m，逆時針 (1A)',
    r'Both forces give anticlockwise moments: $250\times0.80=200$ N m and $100\times1.0=100$ N m (1M); net $=300$ N m anticlockwise (1A)'))

Fx = (2.0 + 30 * 0.20) / (0.50 * sind(30))
Q.append(s(3, T, 3, 4,
    r'一枝水平輕桿可繞 O 點轉動。一個 30 N 的豎直向上的力作用於 O 左方 0.20 m。另一個力 $F$ 作用於 O 右方 0.50 m，指向右上方，與桿成 30$^\circ$。若兩個力對 O 的合力矩是 2.0 N m 逆時針，求 $F$。',
    r'A light horizontal rod can turn about point O. A vertical upward force of 30 N acts at 0.20 m to the left of O. Another force $F$ acts at 0.50 m to the right of O, directed up to the right at 30$^\circ$ to the rod. If the net moment of the two forces about O is 2.0 N m anticlockwise, find $F$.',
    r'30 N：順時針 $30\times0.20=6.0$ N m (1M)；$F$：逆時針 $0.50F\sin30^\circ=0.25F$；$0.25F-6.0=2.0$ (1M)；$F=%s$ N (1A)' % sf(Fx, 2),
    r'30 N: clockwise $30\times0.20=6.0$ N m (1M); $F$: anticlockwise $0.50F\sin30^\circ=0.25F$; $0.25F-6.0=2.0$ (1M); $F=%s$ N (1A)' % sf(Fx, 2)))
assert sf(Fx, 2) == '32'


# =====================================================================
# 重心與均勻桿（cg）：MC 17、SQ 10、S 7
# =====================================================================
T = 'cg'

# c1 易：刀口不在 50 cm 時米尺重量的處理
Q.append(mc(1, T,
    r'在驗證力矩原理的實驗中，一名學生把一把均勻米尺放在 40 cm 刻度處的刀口上，而不是放在 50 cm 刻度處。他計算對刀口的力矩時，應怎樣處理米尺的重量？',
    r'In an experiment to verify the principle of moments, a student places a uniform metre rule on a knife-edge at the 40 cm mark instead of the 50 cm mark. How should he deal with the weight of the rule when taking moments about the knife-edge?',
    ('視為作用於 50 cm 刻度處，對刀口的力臂為 10 cm', 'Take it as acting at the 50 cm mark, with a moment arm of 10 cm about the knife-edge.'),
    [('可以不理會，因為米尺是均勻的', 'Ignore it, because the rule is uniform.'),
     ('視為作用於 40 cm 刻度處，對刀口的力矩為零', 'Take it as acting at the 40 cm mark, so its moment about the knife-edge is zero.'),
     ('視為作用於 0 cm 刻度處，對刀口的力臂為 40 cm', 'Take it as acting at the 0 cm mark, with a moment arm of 40 cm about the knife-edge.')], 'C',
    r'均勻米尺的重心在中點（50 cm 處），重量就作用於那裏。刀口在 40 cm 時，重量的作用線不穿過刀口，力臂 $=50-40=10$ cm，必須計算這個力矩。只有刀口放在 50 cm 時才可不理會米尺的重量；重量不是作用於刀口或米尺末端。',
    r'The centre of gravity of a uniform rule is at its mid-point (the 50 cm mark), so its weight acts there. With the knife-edge at 40 cm, the line of action of the weight does not pass through the knife-edge; the moment arm is $50-40=10$ cm and this moment must be included. The weight can be ignored only when the knife-edge is at 50 cm; it does not act at the knife-edge or at the end of the rule.'))

# c2 易：米尺質量（支點 25 cm，150 g 在 2 cm）
mk, xk, p = 150, 2, 25
mr = mk * (p - xk) / (50 - p)
Q.append(mc(1, T,
    r'一把均勻米尺以 25 cm 刻度處的刀口承托。把一個 150 g 的砝碼掛在 2 cm 刻度處時，米尺剛好水平平衡，如圖所示。米尺的質量是多少？',
    r'A uniform metre rule is supported on a knife-edge at the 25 cm mark. When a 150 g mass is hung at the 2 cm mark, the rule just balances horizontally, as shown. What is the mass of the rule?',
    sf(mr, 3) + ' g', [sf(mk * (50 - p) / (p - xk), 3) + ' g', sf(mk * (p - xk) / 50, 3) + ' g', '150 g'], 'A',
    r'米尺的重量作用於 50 cm 處，與刀口相距 25 cm；砝碼與刀口相距 23 cm。$m\times25=150\times23$，$m=%s$ g。163 g：把兩個距離對調；69.0 g：用 50 cm 作米尺重量的力臂；150 g：誤以為兩者質量相同。' % sf(mr, 3),
    r'The weight of the rule acts at 50 cm, 25 cm from the knife-edge; the mass is 23 cm from the knife-edge. $m\times25=150\times23$, $m=%s$ g. 163 g: the two distances interchanged; 69.0 g: 50 cm used as the moment arm of the rule’s weight; 150 g: masses assumed equal.' % sf(mr, 3),
    **figs(mrule, 25, [(2, '150 g')])))
assert sf(mr, 3) == '138'

# c3 中：用米尺求未知質量（米尺質量已知，重量與砝碼同邊）
mr, p, mk, xk, xu = 110, 60, 200, 20, 90
mu = (mk * (p - xk) + mr * (p - 50)) / (xu - p)
Q.append(mc(2, T,
    r'一把質量為 110 g 的均勻米尺以 60 cm 刻度處的刀口承托。一個 200 g 的砝碼掛在 20 cm 刻度處，一個質量未知的物體 X 掛在 90 cm 刻度處，米尺水平平衡，如圖所示。X 的質量是多少？',
    r'A uniform metre rule of mass 110 g is supported on a knife-edge at the 60 cm mark. A 200 g mass hangs at the 20 cm mark and an object X of unknown mass hangs at the 90 cm mark. The rule balances horizontally, as shown. What is the mass of X?',
    sf(mu, 3) + ' g', [sf(mk * (p - xk) / (xu - p), 3) + ' g', sf((mk * (p - xk) - mr * (p - 50)) / (xu - p), 3) + ' g', sf(mk * (p - xk) / (xu - 50), 3) + ' g'], 'B',
    r'米尺的重量作用於 50 cm 處，在刀口左方 10 cm，與 200 g 砝碼同樣產生逆時針力矩（以質量 × 距離計，$g$ 可約去）：$200\times40+110\times10=9100$；X 產生順時針力矩 $m\times30$。$m=\dfrac{9100}{30}=%s$ g。267 g：漏了米尺的重量；230 g：把米尺的力矩放錯一邊；200 g：用 X 與 50 cm 的距離作力臂。' % sf(mu, 3),
    r'The weight of the rule acts at 50 cm, 10 cm to the left of the knife-edge, giving an anticlockwise moment like the 200 g mass (using mass × distance, since $g$ cancels): $200\times40+110\times10=9100$; X gives a clockwise moment $m\times30$. $m=\dfrac{9100}{30}=%s$ g. 267 g: the rule’s weight omitted; 230 g: the rule’s moment put on the wrong side; 200 g: the distance of X from 50 cm used.' % sf(mu, 3),
    **figs(mrule, 60, [(20, '200 g'), (90, 'X')])))
assert sf(mu, 3) == '303'

# c4 易：穩定性判斷題
Q.append(mc(1, T,
    r'下列哪些改變可以令一個放在水平地面上的物體更穩定（較難翻倒）？\par (1) 降低物體的重心\par (2) 增大物體的底面積\par (3) 把重物放在物體的頂部',
    r'Which of the following changes make an object standing on level ground more stable (harder to topple)?\par (1) lowering its centre of gravity\par (2) increasing its base area\par (3) putting heavy items on its top',
    st('12'), [st('1'), st('2'), st('123')], 'D',
    r'重心越低、底面積越大，物體要傾斜更大的角度，重心的豎直線才會落在底面以外，所以較穩定。把重物放在頂部會提高重心，令物體較不穩定。',
    r'With a lower centre of gravity and a larger base, the object must tilt through a larger angle before the vertical line through its centre of gravity falls outside the base, so it is more stable. Heavy items on top raise the centre of gravity and make it less stable.'))

# c5 易：均勻木板的重量對一端的力矩
Wp, Lp = 180, 2.4
Q.append(mc(1, T,
    r'一塊長 2.4 m、重 180 N 的均勻木板保持水平。木板的重量對它其中一端的力矩是多少？',
    r'A uniform plank 2.4 m long and of weight 180 N is held horizontal. What is the moment of the weight of the plank about one of its ends?',
    NM(Wp * Lp / 2), [NM(Wp * Lp), NM(Wp / (Lp / 2)), '0 N m'], 'B',
    r'均勻木板的重量作用於中點，與一端相距 1.2 m：力矩 $=180\times1.2=%s$ N m。432 N m：用了整塊木板的長度；150 N m：把重量除以距離；0：誤以為重量作用於該端。' % sf(Wp * Lp / 2, 3),
    r'The weight of a uniform plank acts at its mid-point, 1.2 m from an end: moment $=180\times1.2=%s$ N m. 432 N m: whole length used; 150 N m: weight divided by distance; 0: weight wrongly taken to act at that end.' % sf(Wp * Lp / 2, 3)))

# c6 中：鉛垂線法
Q.append(mc(2, T,
    r'一名學生用針和鉛垂線找一塊不規則紙板的重心。她先在紙板的一個小孔把紙板掛在針上，沿鉛垂線在紙板上畫一條線；然後在另一個小孔再掛一次，畫第二條線。為何要掛兩次？',
    r'A student uses a pin and a plumb line to find the centre of gravity of an irregular piece of cardboard. She hangs the card on the pin through one small hole and draws a line along the plumb line; she then hangs it through another hole and draws a second line. Why must she hang it twice?',
    ('重心在每條線上，兩條線的交點才可確定重心的位置', 'The centre of gravity lies on each line, so only the intersection of the two lines fixes its position.'),
    [('第二次是用來檢查紙板有沒有擺動', 'The second time is to check whether the card is swinging.'),
     ('第一條線只標示了紙板最重的部分', 'The first line only marks the heaviest part of the card.'),
     ('兩條線的中點就是重心', 'The mid-point between the two lines is the centre of gravity.')], 'A',
    r'紙板靜止時，重心在懸掛點的正下方，即在鉛垂線上。一條線只告訴我們重心在線上某處；兩條線相交於一點，那就是重心。',
    r'When the card hangs at rest, its centre of gravity is vertically below the point of suspension, i.e. on the plumb line. One line only shows that the centre of gravity is somewhere on it; two lines intersect at a single point, which is the centre of gravity.'))

# c7 難：非均勻木柱
L_, FA, FB = 4.5, 360, 240
Wl = FA + FB
xB = FA * L_ / Wl
Q.append(mc(3, T,
    r'一根長 4.5 m 的非均勻木柱平放在地上。要把 A 端剛好抬離地面（B 端留在地上），需要 360 N 的豎直向上的力；要把 B 端剛好抬離地面（A 端留在地上），需要 240 N 的豎直向上的力。木柱的重量及重心的位置是',
    r'A non-uniform wooden pole 4.5 m long lies on the ground. A vertical upward force of 360 N is needed to just lift end A off the ground (end B stays on the ground), and a vertical upward force of 240 N is needed to just lift end B (end A stays on the ground). The weight of the pole and the position of its centre of gravity are',
    ('%d N，離 B 端 %s m' % (Wl, sf(xB, 2)), '%d N, %s m from end B' % (Wl, sf(xB, 2))),
    [('%d N，離 B 端 %s m' % (Wl, sf(L_ - xB, 2)), '%d N, %s m from end B' % (Wl, sf(L_ - xB, 2))),
     ('%d N，離 B 端 %s m' % (Wl // 2, sf(xB, 2)), '%d N, %s m from end B' % (Wl // 2, sf(xB, 2))),
     ('%d N，離 B 端 %s m' % (FA, sf(FB * L_ / FA, 2)), '%d N, %s m from end B' % (FA, sf(FB * L_ / FA, 2)))], 'C',
    r'抬 A 端時對 B 取力矩：$360\times4.5=W x_B$；抬 B 端時對 A 取力矩：$240\times4.5=W(4.5-x_B)$。兩式相加得 $W=%d$ N，$x_B=\dfrac{1620}{%d}=%s$ m。重心靠近 A 端（抬 A 端要較大的力）。%s m：重心位置弄反；%d N：把兩個力取平均；%d N：誤以為重量等於較大的力。' % (Wl, Wl, sf(xB, 2), sf(L_ - xB, 2), Wl // 2, FA),
    r'Lifting A, take moments about B: $360\times4.5=Wx_B$; lifting B, take moments about A: $240\times4.5=W(4.5-x_B)$. Adding gives $W=%d$ N, and $x_B=\dfrac{1620}{%d}=%s$ m. The centre of gravity is nearer end A (which needs the larger force). %s m: position reversed; %d N: the two forces averaged; %d N: weight taken as the larger force.' % (Wl, Wl, sf(xB, 2), sf(L_ - xB, 2), Wl // 2, FA)))
assert (Wl, sf(xB, 2), sf(L_ - xB, 2), sf(FB * L_ / FA, 2)) == (600, '2.7', '1.8', '3.0')

# c8 難：間尺伸出桌邊，外端放硬幣
Lr_, mr_, mc_ = 30, 25, 10
xmax = mr_ * (Lr_ / 2) / (mr_ + mc_)
Q.append(mc(3, T,
    r'一把長 30 cm、質量 25 g 的均勻間尺平放在桌上，一部分伸出桌邊 E。一枚 10 g 的硬幣放在間尺伸出部分的末端，如圖所示。間尺伸出桌邊的長度 $x$ 最大可以是多少而不會翻倒？',
    r'A uniform ruler 30 cm long and of mass 25 g lies on a table with part of it beyond the edge E. A 10 g coin is placed at the end of the overhanging part, as shown. What is the largest overhang $x$ without the ruler toppling?',
    sf(xmax, 3) + ' cm', ['15.0 cm', sf(15 * mc_ / mr_, 2) + ' cm', sf(15 * mc_ / (mr_ + mc_), 2) + ' cm'], 'D',
    r'剛要翻倒時，桌子只在 E 支持間尺，對 E 取力矩。間尺的重心在中點，與 E 相距 $(15-x)$ cm（在桌上）；硬幣與 E 相距 $x$。$25(15-x)=10x$，$x=\dfrac{375}{35}=%s$ cm。15.0 cm：沒有硬幣時的答案；6.0 cm：誤寫成 $25x=10\times15$；4.3 cm：誤寫成 $10(15-x)=25x$（兩個質量對調）。' % sf(xmax, 3),
    r'When about to topple, the table supports the ruler only at E; take moments about E. The ruler’s centre of gravity is at its mid-point, $(15-x)$ cm from E (on the table side); the coin is $x$ from E. $25(15-x)=10x$, $x=\dfrac{375}{35}=%s$ cm. 15.0 cm: answer without the coin; 6.0 cm: $25x=10\times15$ wrongly written; 4.3 cm: $10(15-x)=25x$ wrongly written (the two masses interchanged).' % sf(xmax, 3),
    **figs(overhang, 30, 7.0, 'coin', '$x$', '10 g', 0.22)))  # 圖中伸出長度只作示意，不按答案比例
assert sf(xmax, 3) == '10.7'

# c9 中：抬起均勻木板一端
F, Lp = 120, 3.0
Q.append(mc(2, T,
    r'一塊長 3.0 m 的均勻木板平放在地上。一名工人用一個豎直向上的力把木板的一端剛好抬離地面，另一端留在地上，所需的力為 120 N。木板的重量是多少？',
    r'A uniform plank 3.0 m long lies on the ground. A worker just lifts one end off the ground with a vertical upward force, the other end staying on the ground. The force needed is 120 N. What is the weight of the plank?',
    '240 N', ['120 N', '60 N', '360 N'], 'C',
    r'對着地的一端取力矩：$120\times3.0=W\times1.5$，$W=240$ N。重量作用於中點，力臂只有工人施力的一半，所以 $W=2F$。120 N：誤以為力等於重量；60 N：把力臂比例弄反。',
    r'Take moments about the end on the ground: $120\times3.0=W\times1.5$, $W=240$ N. The weight acts at the mid-point with half the moment arm of the worker’s force, so $W=2F$. 120 N: force taken as equal to the weight; 60 N: ratio of moment arms reversed.'))

# c10 難：非均勻米尺
p0, mk, xk, p1 = 48.0, 50, 90.0, 60.0
mr = mk * (xk - p1) / (p1 - p0)
Q.append(mc(3, T,
    r'一把非均勻米尺單獨放在刀口上時，在 48.0 cm 刻度處平衡。把一個 50 g 的砝碼掛在 90.0 cm 刻度處後，須把刀口移至 60.0 cm 刻度處，米尺才再次水平平衡。米尺的質量是多少？',
    r'A non-uniform metre rule on its own balances on a knife-edge at the 48.0 cm mark. When a 50 g mass is hung at the 90.0 cm mark, the knife-edge has to be moved to the 60.0 cm mark for the rule to balance horizontally again. What is the mass of the rule?',
    sf(mr, 3) + ' g', [sf(mk * (xk - p1) / (p1 - 50), 3) + ' g', sf(mk * (xk - p0) / (p1 - p0), 3) + ' g', sf(mk * (xk - p1) / (p1 - p0) * 2, 3) + ' g'], 'A',
    r'米尺單獨在 48.0 cm 平衡，所以重心在 48.0 cm 處。刀口在 60.0 cm 時，重量的力臂 $=12.0$ cm，砝碼的力臂 $=30.0$ cm：$m\times12.0=50\times30.0$，$m=%s$ g。150 g：誤以為重心在 50 cm；175 g：砝碼的力臂用了 90.0 − 48.0；250 g：計算時多乘了 2。' % sf(mr, 3),
    r'The rule alone balances at 48.0 cm, so its centre of gravity is at 48.0 cm. With the knife-edge at 60.0 cm, the moment arm of the weight is 12.0 cm and that of the mass is 30.0 cm: $m\times12.0=50\times30.0$, $m=%s$ g. 150 g: centre of gravity taken at 50 cm; 175 g: 90.0 − 48.0 used for the mass; 250 g: an extra factor of 2.' % sf(mr, 3)))
assert sf(mr, 3) == '125'

# c11 易：賽車
Q.append(mc(1, T,
    r'賽車的車身通常設計得又低又闊。這樣設計的主要目的是甚麼？',
    r'Racing cars are usually designed to be low and wide. What is the main purpose of this design?',
    ('降低重心及增大底面積，令賽車急轉彎時不易翻側', 'to lower the centre of gravity and widen the base, so that the car does not easily overturn when cornering'),
    [('減少賽車的質量', 'to reduce the mass of the car'), ('增加賽車的重量', 'to increase the weight of the car'),
     ('令重心移至車頂', 'to move the centre of gravity to the roof')], 'B',
    r'重心低、底面闊的物體較穩定，要傾斜很大的角度，重心的豎直線才會落在輪胎之外。車身低闊並不會改變賽車的質量或重量。',
    r'An object with a low centre of gravity and a wide base is more stable: it must tilt a lot before the vertical line through its centre of gravity falls outside the wheels. Being low and wide does not change the mass or weight of the car.'))

# c12 中：雙層巴士上層不准企
Q.append(mc(2, T,
    r'雙層巴士的上層不准乘客站立。從穩定性的角度，最主要的原因是甚麼？',
    r'Passengers are not allowed to stand on the upper deck of a double-decker bus. From the point of view of stability, what is the main reason?',
    ('上層站立的乘客會提高巴士連乘客的重心，巴士傾側時較易翻倒', 'Standing passengers upstairs raise the centre of gravity of the bus and passengers, so the bus overturns more easily when it tilts.'),
    [('上層站立的乘客會增加巴士的底面積', 'Standing passengers upstairs increase the base area of the bus.'),
     ('上層站立的乘客會令巴士的重心降低', 'Standing passengers upstairs lower the centre of gravity of the bus.'),
     ('上層站立的乘客會令巴士的總重量減少', 'Standing passengers upstairs reduce the total weight of the bus.')], 'C',
    r'乘客站立時他們的重心較高，令巴士連乘客的整體重心升高。巴士傾側時，重心的豎直線較早落在車輪支撐範圍之外，巴士便較易翻倒。',
    r'Standing passengers have a higher centre of gravity, raising the overall centre of gravity of the bus and passengers. When the bus tilts, the vertical line through the centre of gravity falls outside the wheel base sooner, so it overturns more easily.'))

# c13 中：求米尺質量（支點 38 cm，40 g 在 8 cm）
mk, xk, p = 40, 8, 38
mr = mk * (p - xk) / (50 - p)
Q.append(mc(2, T,
    r'為了求一把均勻米尺的質量，一名學生把米尺放在 38 cm 刻度處的刀口上，並把一個 40 g 的砝碼掛在 8 cm 刻度處，米尺剛好水平平衡，如圖所示。米尺的質量是多少？',
    r'To find the mass of a uniform metre rule, a student places the rule on a knife-edge at the 38 cm mark and hangs a 40 g mass at the 8 cm mark. The rule just balances horizontally, as shown. What is the mass of the rule?',
    sf(mr, 3) + ' g', [sf(mk * (50 - p) / (p - xk), 3) + ' g', sf(mk * (p - xk) / 50, 3) + ' g', sf(mk * p / (50 - p), 3) + ' g'], 'D',
    r'米尺重量作用於 50 cm，力臂 12 cm；砝碼力臂 30 cm。$m\times12=40\times30$，$m=%s$ g。16.0 g：兩個力臂對調；24.0 g：用 50 cm 作力臂；127 g：用 38 cm 作砝碼的力臂。' % sf(mr, 3),
    r'The rule’s weight acts at 50 cm with moment arm 12 cm; the mass has moment arm 30 cm. $m\times12=40\times30$, $m=%s$ g. 16.0 g: moment arms interchanged; 24.0 g: 50 cm used as a moment arm; 127 g: 38 cm used as the moment arm of the mass.' % sf(mr, 3),
    **figs(mrule, 38, [(8, '40 g')])))
assert sf(mr, 3) == '100'

# c14 中：自由懸掛物體（懸掛點、鉛垂線、重心位置）
Q.append(mc(2, T,
    r'一塊形狀不規則的紙板用一條繩由 P 點自由懸掛並保持靜止。下列哪些敘述是正確的？\par (1) 紙板的重心在穿過 P 的豎直線上。\par (2) 若改由紙板上另一點懸掛，紙板的重心在紙板上的位置會改變。\par (3) 紙板的重量對 P 的力矩為零。',
    r'An irregular piece of card is freely suspended by a string from point P and is at rest. Which of the following statements are correct?\par (1) The centre of gravity of the card lies on the vertical line through P.\par (2) If the card is hung from another point on it, the position of the centre of gravity on the card changes.\par (3) The moment of the weight of the card about P is zero.',
    st('13'), [st('1'), st('23'), st('123')], 'B',
    r'(1) 正確：紙板靜止時，重心在懸掛點的正下方。(3) 正確：重量的作用線穿過 P，力臂為零，所以力矩為零，紙板才不會轉動。(2) 錯誤：重心在物體上的位置是固定的，與從哪一點懸掛無關；改變的只是紙板懸掛的方位。',
    r'(1) Correct: at rest, the centre of gravity is vertically below the point of suspension. (3) Correct: the line of action of the weight passes through P, so the moment arm and the moment are zero and the card does not turn. (2) Wrong: the position of the centre of gravity on a body is fixed, whichever point it is hung from; only the orientation of the hanging card changes.'))

# c15 難：均勻桿一端加重物，求平衡點
Lr_, mrod, mload = 1.5, 2.0, 3.0
x = mrod * (Lr_ / 2) / (mrod + mload)
Q.append(mc(3, T,
    r'一枝長 1.5 m、質量 2.0 kg 的均勻桿的一端掛着一個 3.0 kg 的重物。要把桿放在一個支點上保持水平平衡，支點應離掛着重物的一端多遠？',
    r'A uniform rod 1.5 m long and of mass 2.0 kg has a 3.0 kg load hanging at one end. The rod is to balance horizontally on a single pivot. How far from the loaded end should the pivot be?',
    sf(x, 2) + ' m', [sf(mload * (Lr_ / 2) / (mrod + mload), 2) + ' m', sf(Lr_ * mload / (mrod + mload), 2) + ' m', sf(Lr_ * mrod / (mrod + mload), 2) + ' m'], 'C',
    r'設支點離重物端 $x$：重物 $3.0\times x$；桿的重量作用於中點，力臂 $(0.75-x)$：$3.0x=2.0(0.75-x)$，$x=%s$ m。0.45 m：誤把支點離中點的距離當作答案；0.60 m：誤把桿的重量放在桿的另一端；0.90 m：同樣把桿的重量放在另一端，並把兩個質量對調。' % sf(x, 2),
    r'Let the pivot be $x$ from the loaded end: load $3.0\times x$; the rod’s weight acts at the mid-point with moment arm $(0.75-x)$: $3.0x=2.0(0.75-x)$, $x=%s$ m. 0.45 m: the distance from the mid-point given instead; 0.60 m: the rod’s weight wrongly placed at its other end; 0.90 m: the rod’s weight placed at the other end and the two masses interchanged.' % sf(x, 2)))
assert sf(x, 2) == '0.30'

# c16 中：米尺一端支點、另一端彈簧秤
F = 0.55
Wr = 2 * F
mrg = Wr / g * 1000
Q.append(mc(2, T,
    r'一把均勻米尺的 0 cm 一端擱在一個支點上，100 cm 一端用一個豎直的彈簧秤吊着，米尺保持水平。彈簧秤的讀數為 0.55 N。米尺的質量是多少？（取 $g=9.81$ m s$^{-2}$）',
    r'A uniform metre rule rests on a pivot at its 0 cm end, and its 100 cm end is held by a vertical spring balance so that the rule is horizontal. The reading of the spring balance is 0.55 N. What is the mass of the rule? (Take $g=9.81$ m s$^{-2}$.)',
    sf(mrg, 3) + ' g', [sf(F / g * 1000, 3) + ' g', sf(2 * mrg, 3) + ' g', sf(mrg / 10, 3) + ' g'], 'A',
    r'對支點取力矩：$0.55\times1.00=W\times0.50$，$W=1.10$ N，$m=\dfrac{1.10}{9.81}=0.112$ kg $=%s$ g。56.1 g：誤以為讀數等於重量；224 g：多乘了 2；11.2 g：單位換算錯。' % sf(mrg, 3),
    r'Moments about the pivot: $0.55\times1.00=W\times0.50$, $W=1.10$ N, $m=\dfrac{1.10}{9.81}=0.112$ kg $=%s$ g. 56.1 g: reading taken as the weight; 224 g: an extra factor of 2; 11.2 g: unit conversion error.' % sf(mrg, 3),
    **figs(mrule, 0, (), ups=[(100, '0.55 N')])))

# c17 中：實驗注意事項
Q.append(mc(2, T,
    r'在用米尺及已知質量的砝碼求一個物體的質量的實驗中，下列哪些是合理的做法？\par (1) 用線圈把砝碼和物體掛在米尺上，方便讀出懸掛點的位置。\par (2) 讀數前確保米尺水平平衡。\par (3) 刀口必須放在 50 cm 刻度處，否則無法計算。',
    r'In an experiment to find the mass of an object using a metre rule and masses of known value, which of the following are sensible practices?\par (1) Hang the masses and the object on the rule with thread loops so that the positions of suspension can be read easily.\par (2) Make sure the rule balances horizontally before taking readings.\par (3) The knife-edge must be placed at the 50 cm mark, otherwise the calculation cannot be done.',
    st('12'), [st('1'), st('2'), st('123')], 'D',
    r'(1) 及 (2) 正確：米尺水平時，懸掛點與刀口沿米尺的距離就是力臂。(3) 錯誤：刀口可放在其他位置，只要把米尺重量（作用於重心）的力矩也計算在內。',
    r'(1) and (2) are correct: when the rule is horizontal, the distances along the rule from the knife-edge are the moment arms. (3) is wrong: the knife-edge can be elsewhere as long as the moment of the rule’s weight (acting at its centre of gravity) is included.'))

# ---------------- SQ：cg ----------------
# g1 中：求米尺質量的實驗
mk, xk, p = 90, 15.0, 35.0
mr = mk * (p - xk) / (50 - p)
Q.append(sq(2, T,
    r'一名學生用以下方法求一把均勻米尺的質量：把米尺放在 35.0 cm 刻度處的刀口上，再把一個 90 g 的砝碼用線圈掛在 15.0 cm 刻度處，調整至米尺水平平衡，如圖所示。',
    r'A student finds the mass of a uniform metre rule as follows: the rule is placed on a knife-edge at the 35.0 cm mark, and a 90 g mass is hung with a thread loop at the 15.0 cm mark, adjusted until the rule balances horizontally, as shown.',
    [P(1, 2, r'米尺的重量作用於哪一點？解釋你的答案。', r'Where does the weight of the rule act? Explain your answer.',
       r'50.0 cm 刻度處，因為米尺是均勻的，重心在中點。(1)', r'At the 50.0 cm mark, because the rule is uniform and its centre of gravity is at its mid-point. (1)', '1'),
     P(2, 3, r'求米尺的質量。', r'Find the mass of the rule.',
       r'$m\times(50.0-35.0)=90\times(35.0-15.0)$ (1M)，$m=%s$ g (1A)' % sf(mr, 2), r'$m\times(50.0-35.0)=90\times(35.0-15.0)$ (1M), $m=%s$ g (1A)' % sf(mr, 2), '1M+1A'),
     P(1, 2, r'學生怎樣知道米尺已經平衡？', r'How does the student know that the rule is balanced?',
       r'放手後米尺保持水平靜止，不會向任何一邊轉動。(1)', r'When released, the rule stays horizontal and at rest without turning either way. (1)', '1'),
     P(1, 2, r'建議一個方法令結果更可靠。', r'Suggest a way to make the result more reliable.',
       r'把刀口放在其他位置（或用其他砝碼）重複實驗，取平均值。(1)', r'Repeat with the knife-edge at other positions (or with other masses) and take the average. (1)', '1')],
    **figs(mrule, 35, [(15, '90 g')])))
assert sf(mr, 2) == '120'

# g2 中：用米尺求未知質量（數據表）
Ms = [50, 100, 150, 200]
dsx = [36.0, 18.0, 12.0, 9.0]
mu = Ms[0] * dsx[0] / 30
assert all(abs(a * b / 30 - mu) < 1e-9 for a, b in zip(Ms, dsx))
d120 = mu * 30 / 120
Q.append(sq(2, T,
    r'一名學生用一把均勻米尺求一塊石頭 X 的質量。米尺以 50.0 cm 刻度處的刀口承托，X 用線掛在 20.0 cm 刻度處。學生把不同質量 $M$ 的砝碼掛在刀口右方，調整砝碼與刀口的距離 $d$ 至米尺水平平衡。結果如下表所示。',
    r'A student uses a uniform metre rule to find the mass of a stone X. The rule is supported on a knife-edge at the 50.0 cm mark, and X hangs by a thread at the 20.0 cm mark. Masses $M$ of different values are hung to the right of the knife-edge, and the distance $d$ from the knife-edge is adjusted until the rule balances horizontally. The results are shown in the table.',
    [P(1, 2, r'解釋為何把刀口放在 50.0 cm 刻度處可以簡化計算。', r'Explain why placing the knife-edge at the 50.0 cm mark simplifies the calculation.',
       r'米尺的重量作用於 50.0 cm，穿過刀口，力矩為零，不用知道米尺的質量。(1)', r'The rule’s weight acts at 50.0 cm, through the knife-edge, so it has zero moment and the rule’s mass need not be known. (1)', '1'),
     P(2, 3, r'用表中任何一組數據求 X 的質量。', r'Use any one set of data in the table to find the mass of X.',
       r'例如 $m\times30.0=50\times36.0$ (1M)，$m=%s$ g (1A)' % sf(mu, 2), r'e.g. $m\times30.0=50\times36.0$ (1M), $m=%s$ g (1A)' % sf(mu, 2), '1M+1A'),
     P(2, 3, r'預測用 120 g 砝碼時 $d$ 的值，並寫出砝碼應掛在哪個刻度。', r'Predict the value of $d$ when a 120 g mass is used, and state the mark at which it should hang.',
       r'$120\times d=%s\times30.0$，$d=%s$ cm (1A)；掛在 %s cm 刻度 (1A)' % (sf(mu, 2), sf(d120, 3), sf(50 + d120, 3)),
       r'$120\times d=%s\times30.0$, $d=%s$ cm (1A); at the %s cm mark (1A)' % (sf(mu, 2), sf(d120, 3), sf(50 + d120, 3)), '1A+1A'),
     P(1, 2, r'學生建議以 $d$ 對 $\dfrac{1}{M}$ 作圖。這幅圖應是怎樣的？', r'The student suggests plotting $d$ against $\dfrac{1}{M}$. What should the graph look like?',
       r'一條穿過原點的直線（$d=\dfrac{30.0m}{M}$，斜率 $=30.0m$）。(1)', r'A straight line through the origin ($d=\dfrac{30.0m}{M}$, slope $=30.0m$). (1)', '1')],
    fig=table([('$M$ / g', ['50', '100', '150', '200']), ('$d$ / cm', ['36.0', '18.0', '12.0', '9.0'])])))

# g3 難：非均勻木條的重心及質量
p0, mk, xk, p1 = 35.0, 150, 5.0, 22.0
mr = mk * (p1 - xk) / (p0 - p1)
Q.append(sq(3, T,
    r'一枝非均勻的木條上印有 0 cm 至 100 cm 的刻度。一名學生先把木條單獨放在刀口上，發現刀口在 35.0 cm 刻度處時木條水平平衡。然後他把一個 150 g 的砝碼掛在 5.0 cm 刻度處，並把刀口移至 22.0 cm 刻度處，木條再次水平平衡，如圖所示。',
    r'A non-uniform wooden strip is marked from 0 cm to 100 cm. A student first places the strip alone on a knife-edge and finds that it balances horizontally with the knife-edge at the 35.0 cm mark. He then hangs a 150 g mass at the 5.0 cm mark and moves the knife-edge to the 22.0 cm mark, where the strip balances horizontally again, as shown.',
    [P(1, 2, r'木條的重心在哪裏？解釋你的答案。', r'Where is the centre of gravity of the strip? Explain.',
       r'35.0 cm 刻度處；木條單獨平衡時，重量的作用線必須穿過刀口（否則有力矩）。(1)', r'At the 35.0 cm mark; when the strip balances alone, the line of action of its weight must pass through the knife-edge (otherwise there would be a moment). (1)', '1'),
     P(3, 4, r'求木條的質量。', r'Find the mass of the strip.',
       r'重量的力臂 $=35.0-22.0=13.0$ cm；砝碼的力臂 $=22.0-5.0=17.0$ cm (1M)；$m\times13.0=150\times17.0$ (1M)；$m=%s$ g (1A)' % sf(mr, 3),
       r'Moment arm of the weight $=35.0-22.0=13.0$ cm; of the mass $=22.0-5.0=17.0$ cm (1M); $m\times13.0=150\times17.0$ (1M); $m=%s$ g (1A)' % sf(mr, 3), '1M+1M+1A'),
     P(2, 3, r'另一名學生沒有做第一步，直接假設重心在 50.0 cm。他求得的質量是多少？這個假設為何不合理？', r'Another student skips the first step and assumes the centre of gravity is at 50.0 cm. What mass would he obtain? Why is this assumption unreasonable?',
       r'$m=\dfrac{150\times17.0}{28.0}=%s$ g (1A)；木條非均勻，重心不一定在中點。(1)' % sf(mk * (p1 - xk) / (50 - p1), 3),
       r'$m=\dfrac{150\times17.0}{28.0}=%s$ g (1A); the strip is non-uniform, so its centre of gravity need not be at the mid-point. (1)' % sf(mk * (p1 - xk) / (50 - p1), 3), '1A+1')],
    **figs(mrule, 22, [(5, '150 g')], note=None)))
assert sf(mr, 3) == '196'

# g4 易：抬起均勻木板
Lp, mp = 3.2, 45
Wp = mp * g
Fl = Wp / 2
Q.append(sq(1, T,
    r'一塊長 3.2 m、質量 45 kg 的均勻木板平放在地上。一名工人用一個豎直向上的力 $F$ 把木板的一端 B 剛好抬離地面，另一端 A 留在地上，如圖所示。（取 $g=9.81$ m s$^{-2}$）',
    r'A uniform plank 3.2 m long and of mass 45 kg lies on the ground. A worker just lifts end B off the ground with a vertical upward force $F$, while end A stays on the ground, as shown. (Take $g=9.81$ m s$^{-2}$.)',
    [P(1, 2, r'木板的重量作用於哪一點？與 A 相距多遠？', r'At which point does the weight of the plank act? How far is it from A?',
       r'木板的中點，與 A 相距 1.6 m (1)', r'At the mid-point of the plank, 1.6 m from A (1)', '1'),
     P(2, 3, r'求木板的重量對 A 的力矩。', r'Find the moment of the weight of the plank about A.',
       r'$W=45\times9.81=%s$ N (1M)；力矩 $=%s\times1.6=%s$ N m (1A)' % (sf(Wp, 3), sf(Wp, 3), sf(Wp * 1.6, 3)),
       r'$W=45\times9.81=%s$ N (1M); moment $=%s\times1.6=%s$ N m (1A)' % (sf(Wp, 3), sf(Wp, 3), sf(Wp * 1.6, 3)), '1M+1A'),
     P(2, 3, r'求 $F$。', r'Find $F$.',
       r'$F\times3.2=%s$ (1M)，$F=%s$ N (1A)' % (sf(Wp * 1.6, 3), sf(Fl, 3)), r'$F\times3.2=%s$ (1M), $F=%s$ N (1A)' % (sf(Wp * 1.6, 3), sf(Fl, 3)), '1M+1A')],
    **figs(beam, 0, 6.4, 0, [(6.4, 'u', 1.2, '$F$'), (3.2, 'd', 1.2, '$W$')], dims=[(0, 6.4, '3.2 m', -0.95)])))


def beam_ab(fig):
    return addx(fig, r'\node[above left,inner sep=2pt] at (0,0.07) {A}; \node[below right,inner sep=2pt] at (6.4,-0.07) {B};')


Q[-1]['fig_zh'] = beam_ab(Q[-1]['fig_zh'])
Q[-1]['fig_en'] = beam_ab(Q[-1]['fig_en'])

# g5 中：穩定性（花瓶）
Q.append(sq(2, T,
    r'圖中所示為兩個質量相同的花瓶 X 和 Y 放在水平桌面上，G 是各自的重心。X 高而窄，Y 矮而闊。',
    r'The figure shows two vases X and Y of the same mass standing on a level table; G is the centre of gravity of each. X is tall and narrow, Y is short and wide.',
    [P(2, 3, r'哪一個花瓶較穩定？用重心及底面解釋你的答案。', r'Which vase is more stable? Explain your answer in terms of the centre of gravity and the base.',
       r'Y (1)；Y 的重心較低、底面較闊，要傾斜較大的角度，重心的豎直線才會落在底面以外。(1)', r'Y (1); Y has a lower centre of gravity and a wider base, so it must tilt through a larger angle before the vertical line through G falls outside the base. (1)', '1+1'),
     P(2, 3, r'把 X 稍為推斜後放手。解釋在甚麼情況下 X 會回到原來的位置，在甚麼情況下會翻倒。', r'X is tilted slightly and released. Explain when X returns to its original position and when it topples.',
       r'若重心的豎直線仍在底面範圍之內，重量對底邊的力矩使 X 轉回原位 (1)；若重心的豎直線已落在底面以外，重量的力矩使 X 繼續轉動而翻倒。(1)',
       r'If the vertical line through G is still within the base, the moment of the weight about the bottom edge turns X back (1); if it falls outside the base, the moment of the weight turns X further and it topples. (1)', '1+1'),
     P(1, 2, r'建議一個方法令 X 較難翻倒，而不改變它的形狀。', r'Suggest a way to make X harder to topple without changing its shape.',
       r'在瓶底放沙或石（重物），降低重心。(1)', r'Put sand or stones (a heavy load) at the bottom of the vase to lower its centre of gravity. (1)', '1')],
    **figs(vases)))

# g6 難：非均勻木頭
L_, FA, FB = 5.0, 450, 750
Wl = FA + FB
xB = FA * L_ / Wl
Q.append(sq(3, T,
    r'一根長 5.0 m 的非均勻木頭 AB 平放在地上。要把 A 端剛好抬離地面（B 端留在地上），須在 A 施加 450 N 的豎直向上的力，如圖所示。要把 B 端剛好抬離地面（A 端留在地上），則須在 B 施加 750 N 的豎直向上的力。',
    r'A non-uniform log AB, 5.0 m long, lies on the ground. To just lift end A off the ground (B stays on the ground), a vertical upward force of 450 N is needed at A, as shown. To just lift end B off the ground (A stays on the ground), a vertical upward force of 750 N is needed at B.',
    [P(2, 3, r'設木頭的重量為 $W$，重心與 B 相距 $x$。對兩種情況分別寫出力矩方程。', r'Let the weight of the log be $W$ and its centre of gravity be $x$ from B. Write a moment equation for each case.',
       r'抬 A：對 B 取力矩，$450\times5.0=Wx$ (1)；抬 B：對 A 取力矩，$750\times5.0=W(5.0-x)$ (1)', r'Lifting A, moments about B: $450\times5.0=Wx$ (1); lifting B, moments about A: $750\times5.0=W(5.0-x)$ (1)', '1+1'),
     P(2, 3, r'求 $W$ 及 $x$。', r'Find $W$ and $x$.',
       r'兩式相加：$5.0W=6000$，$W=%s$ N (1A)；$x=\dfrac{2250}{1200}=%s$ m (1A)' % (sf(Wl, 3), sf(xB, 3)),
       r'Adding: $5.0W=6000$, $W=%s$ N (1A); $x=\dfrac{2250}{1200}=%s$ m (1A)' % (sf(Wl, 3), sf(xB, 3)), '1A+1A'),
     P(1, 2, r'木頭較粗的一端是 A 還是 B？解釋你的答案。', r'Is the thicker end A or B? Explain.',
       r'B；重心較接近 B（1.88 m < 2.5 m），即較多質量集中在 B 端。(1)', r'B; the centre of gravity is nearer B (1.88 m < 2.5 m), so more mass is concentrated at end B. (1)', '1')],
    **figs(beam, 0, 6.0, 6.0, [(0, 'u', 1.2, '450 N')], dims=[(0, 6.0, '5.0 m', -0.95)])))
assert sf(xB, 3) == '1.88'


def log_ab(fig):
    return addx(fig, r'\node[above left,inner sep=2pt] at (0,0.07) {A}; \node[above right,inner sep=2pt] at (6.0,0.07) {B};')


Q[-1]['fig_zh'] = log_ab(Q[-1]['fig_zh'])
Q[-1]['fig_en'] = log_ab(Q[-1]['fig_en'])

# g7 中：米尺伸出桌邊，外端掛砝碼
mr, e, m1 = 150, 70, None
mmax = mr * (e - 50) / (100 - e)
e2 = 60
mmax2 = mr * (e2 - 50) / (100 - e2)
Q.append(sq(2, T,
    r'一把質量 150 g 的均勻米尺平放在桌上，桌邊 E 對着 70 cm 刻度，米尺有 30 cm 伸出桌外。一個砝碼用線掛在米尺的 100 cm 一端，如圖所示。',
    r'A uniform metre rule of mass 150 g lies on a table with the table edge E at the 70 cm mark, so that 30 cm of the rule overhangs. A mass hangs by a thread from the 100 cm end of the rule, as shown.',
    [P(1, 2, r'當米尺剛要翻倒時，桌子對米尺的支持力作用於哪裏？', r'When the rule is just about to topple, where does the support force of the table act on the rule?',
       r'桌邊 E（70 cm 刻度處）(1)', r'At the table edge E (the 70 cm mark) (1)', '1'),
     P(2, 3, r'求米尺不翻倒時可掛的砝碼的最大質量。', r'Find the largest mass that can hang without the rule toppling.',
       r'對 E 取力矩：$m\times30=150\times20$ (1M)，$m=%s$ g (1A)' % sf(mmax, 3), r'Moments about E: $m\times30=150\times20$ (1M), $m=%s$ g (1A)' % sf(mmax, 3), '1M+1A'),
     P(2, 3, r'若把米尺推出至桌邊對着 60 cm 刻度，最大質量變為多少？', r'If the rule is pushed out until the table edge is at the 60 cm mark, what does the largest mass become?',
       r'$m\times40=150\times10$ (1M)，$m=%s$ g (1A)' % sf(mmax2, 3), r'$m\times40=150\times10$ (1M), $m=%s$ g (1A)' % sf(mmax2, 3), '1M+1A')],
    **figs(overhang, 100, 30, 'hang', '30 cm', '$m$', 0.075)))

# g8 中：槓鈴
Lb, mb, mL, mR = 2.0, 20, 10, 15
xbal = (mb * Lb / 2 + mR * Lb) / (mb + mL + mR)
Q.append(sq(2, T,
    r'一枝長 2.0 m、質量 20 kg 的均勻槓鈴桿 PQ，P 端裝了 10 kg 的槓鈴片，Q 端裝了 15 kg 的槓鈴片（槓鈴片的重量可視為作用於桿的兩端）。',
    r'A uniform barbell bar PQ, 2.0 m long and of mass 20 kg, has 10 kg of plates at end P and 15 kg of plates at end Q (the weights of the plates may be taken to act at the ends of the bar).',
    [P(1, 2, r'槓鈴桿本身的重量作用於哪一點？', r'At which point does the weight of the bar itself act?',
       r'桿的中點，離 P 1.0 m (1)', r'At the mid-point of the bar, 1.0 m from P (1)', '1'),
     P(3, 4, r'一名學生想用一隻手在桿上某點把整枝槓鈴水平地托起。這一點應離 P 多遠？', r'A student wants to support the whole barbell horizontally with one hand at a single point on the bar. How far from P should this point be?',
       r'設離 P $x$，對該點取力矩：$10x=20(1.0-x)+15(2.0-x)$ (1M+1M)；$x=\dfrac{50}{45}=%s$ m (1A)' % sf(xbal, 3),
       r'Let it be $x$ from P; moments about that point: $10x=20(1.0-x)+15(2.0-x)$ (1M+1M); $x=\dfrac{50}{45}=%s$ m (1A)' % sf(xbal, 3), '1M+1M+1A'),
     P(1, 2, r'解釋為何這一點不在桿的中點。', r'Explain why this point is not at the mid-point of the bar.',
       r'Q 端較重，整體的重心偏向 Q，手須在重心的正下方。(1)', r'End Q is heavier, so the overall centre of gravity is shifted towards Q, and the hand must be directly below it. (1)', '1')]))
assert sf(xbal, 3) == '1.11'

# g9 難：兩次平衡求米尺及未知物體的質量
X_, mr_, add = 80, 120, 40
p1 = 50 * mr_ / (X_ + mr_)
p2 = 50 * mr_ / (X_ + add + mr_)
assert abs(p1 - 30) < 1e-9 and abs(p2 - 25) < 1e-9
Q.append(sq(3, T,
    r'一名學生不知道一把均勻米尺的質量 $m$，也不知道一個物體 Y 的質量 $M$。他把 Y 用線掛在米尺的 0 cm 一端，發現刀口在 30.0 cm 刻度處時米尺水平平衡，如圖所示。然後他在 0 cm 一端再加掛一個 40 g 的砝碼，刀口須移至 25.0 cm 刻度處，米尺才再次平衡。',
    r'A student knows neither the mass $m$ of a uniform metre rule nor the mass $M$ of an object Y. He hangs Y by a thread at the 0 cm end of the rule and finds that the rule balances horizontally with the knife-edge at the 30.0 cm mark, as shown. He then hangs an additional 40 g mass at the 0 cm end, and the knife-edge has to be moved to the 25.0 cm mark for the rule to balance again.',
    [P(2, 3, r'寫出兩次平衡的力矩方程。', r'Write a moment equation for each balance.',
       r'第一次：$M\times30.0=m\times20.0$ (1)；第二次：$(M+40)\times25.0=m\times25.0$ (1)', r'First: $M\times30.0=m\times20.0$ (1); second: $(M+40)\times25.0=m\times25.0$ (1)', '1+1'),
     P(2, 3, r'求 $M$ 及 $m$。', r'Find $M$ and $m$.',
       r'由第二式 $m=M+40$；代入：$30M=20(M+40)$，$M=%s$ g (1A)；$m=%s$ g (1A)' % (sf(X_, 2), sf(mr_, 3)),
       r'From the second, $m=M+40$; substituting: $30M=20(M+40)$, $M=%s$ g (1A); $m=%s$ g (1A)' % (sf(X_, 2), sf(mr_, 3)), '1A+1A'),
     P(1, 2, r'解釋第二次為何要把刀口移向 0 cm 一端。', r'Explain why the knife-edge had to be moved towards the 0 cm end the second time.',
       r'0 cm 一端的負載增加，其力矩增加；刀口移近該端可減少負載的力臂、增加米尺重量的力臂，使兩邊力矩再次相等。(1)', r'The load at the 0 cm end increased, so its moment increased; moving the knife-edge towards that end shortens the load’s moment arm and lengthens that of the rule’s weight, so the moments balance again. (1)', '1')],
    **figs(mrule, 30, [(0, 'Y')])))

# g10 易：書架層板
F1, Wb_ = 15, 20
Q.append(sq(1, T,
    r'一塊均勻的書架層板 OA 的一端 O 以鉸鏈連接牆壁，另一端 A 用一個豎直的彈簧秤吊着，層板保持水平，如圖所示。彈簧秤的讀數為 15 N。',
    r'A uniform shelf board OA is hinged to a wall at end O, and end A is held by a vertical spring balance so that the board is horizontal, as shown. The reading of the spring balance is 15 N.',
    [P(2, 3, r'求層板的重量。', r'Find the weight of the board.',
       r'設長度為 $L$，對 O 取力矩：$15\times L=W\times\dfrac{L}{2}$ (1M)，$W=30$ N (1A)', r'Let the length be $L$; moments about O: $15\times L=W\times\dfrac{L}{2}$ (1M), $W=30$ N (1A)', '1M+1A'),
     P(2, 3, r'把一本重 20 N 的書放在層板的中點。求彈簧秤的新讀數。', r'A book of weight 20 N is placed at the mid-point of the board. Find the new reading of the spring balance.',
       r'$F\times L=(30+20)\times\dfrac{L}{2}$ (1M)，$F=25$ N (1A)', r'$F\times L=(30+20)\times\dfrac{L}{2}$ (1M), $F=25$ N (1A)', '1M+1A')],
    **figs(beam, 0, 5.0, None, [(5.0, 'u', 1.2, '15 N')], hingewall='left', Olab='O')))


def shelf_a(fig):
    return addx(fig, r'\node[below left,inner sep=2pt] at (5.0,-0.07) {A};')


Q[-1]['fig_zh'] = shelf_a(Q[-1]['fig_zh'])
Q[-1]['fig_en'] = shelf_a(Q[-1]['fig_en'])

# ---------------- S：cg ----------------
Q.append(s(1, T, 2, 3,
    r'一根長 4.0 m、質量 60 kg 的均勻鐵樑保持水平。求鐵樑的重量對其一端的力矩。（取 $g=9.81$ m s$^{-2}$）',
    r'A uniform steel beam 4.0 m long and of mass 60 kg is held horizontal. Find the moment of the weight of the beam about one of its ends. (Take $g=9.81$ m s$^{-2}$.)',
    r'重量作用於中點，力臂 2.0 m (1M)；力矩 $=60\times9.81\times2.0=%s$ N m (1A)' % sf(60 * g * 2.0, 3),
    r'The weight acts at the mid-point, moment arm 2.0 m (1M); moment $=60\times9.81\times2.0=%s$ N m (1A)' % sf(60 * g * 2.0, 3)))

Q.append(s(1, T, 2, 3,
    r'一把均勻米尺以 40 cm 刻度處的刀口承托。把一個 30 g 的砝碼掛在 15 cm 刻度處時，米尺水平平衡。求米尺的質量。',
    r'A uniform metre rule is supported on a knife-edge at the 40 cm mark. When a 30 g mass hangs at the 15 cm mark, the rule balances horizontally. Find the mass of the rule.',
    r'$m\times10=30\times25$ (1M)，$m=%s$ g (1A)' % sf(30 * 25 / 10, 2), r'$m\times10=30\times25$ (1M), $m=%s$ g (1A)' % sf(30 * 25 / 10, 2)))

Q.append(s(2, T, 2, 3,
    r'一把均勻米尺以 50 cm 刻度處的刀口承托。一個質量未知的物體掛在 15 cm 刻度處，一個 100 g 的砝碼掛在 78 cm 刻度處時，米尺水平平衡。求物體的質量。',
    r'A uniform metre rule is supported on a knife-edge at the 50 cm mark. An object of unknown mass hangs at the 15 cm mark, and the rule balances horizontally when a 100 g mass hangs at the 78 cm mark. Find the mass of the object.',
    r'米尺重量穿過刀口，沒有力矩；$m\times35=100\times28$ (1M)，$m=%s$ g (1A)' % sf(100 * 28 / 35, 2),
    r'The rule’s weight passes through the knife-edge (no moment); $m\times35=100\times28$ (1M), $m=%s$ g (1A)' % sf(100 * 28 / 35, 2)))

Q.append(s(2, T, 2, 3,
    r'一塊均勻木板平放在地上。一名工人用一個 270 N 的豎直向上的力把木板的一端剛好抬離地面。求木板的質量。（取 $g=9.81$ m s$^{-2}$）',
    r'A uniform plank lies on the ground. A worker just lifts one end off the ground with a vertical upward force of 270 N. Find the mass of the plank. (Take $g=9.81$ m s$^{-2}$.)',
    r'對着地一端取力矩：$270\times L=W\times\dfrac{L}{2}$，$W=540$ N (1M)；$m=\dfrac{540}{9.81}=%s$ kg (1A)' % sf(540 / g, 3),
    r'Moments about the end on the ground: $270\times L=W\times\dfrac{L}{2}$, $W=540$ N (1M); $m=\dfrac{540}{9.81}=%s$ kg (1A)' % sf(540 / g, 3)))

Q.append(s(2, T, 2, 3,
    r'一枝長 1.2 m 的均勻桿的一端掛着一個 0.50 kg 的物體。把桿放在離該端 0.40 m 的手指上時，桿剛好水平平衡。求桿的質量。',
    r'A uniform rod 1.2 m long has a 0.50 kg object hanging at one end. The rod just balances horizontally on a finger placed 0.40 m from that end. Find the mass of the rod.',
    r'桿的重量作用於中點，離手指 $0.60-0.40=0.20$ m (1M)；$m\times0.20=0.50\times0.40$，$m=%s$ kg (1A)' % sf(0.5 * 0.4 / 0.2, 2),
    r'The rod’s weight acts at its mid-point, $0.60-0.40=0.20$ m from the finger (1M); $m\times0.20=0.50\times0.40$, $m=%s$ kg (1A)' % sf(0.5 * 0.4 / 0.2, 2)))

FA2, FB2, L2 = 60, 90, 2.0
W2_ = FA2 + FB2
xA2 = FB2 * L2 / W2_
Q.append(s(3, T, 3, 4,
    r'一枝長 2.0 m 的非均勻竹竿 AB 平放在地上。用豎直的彈簧秤把 A 端剛好提起時（B 端着地），讀數為 60 N；把 B 端剛好提起時（A 端着地），讀數為 90 N。求竹竿的重量及其重心與 A 的距離。',
    r'A non-uniform bamboo pole AB, 2.0 m long, lies on the ground. When end A is just lifted with a vertical spring balance (B on the ground), the reading is 60 N; when end B is just lifted (A on the ground), the reading is 90 N. Find the weight of the pole and the distance of its centre of gravity from A.',
    r'對 B：$60\times2.0=W(2.0-x)$；對 A：$90\times2.0=Wx$ (1M)；相加得 $W=%s$ N (1A)；$x=\dfrac{180}{150}=%s$ m (1A)' % (sf(W2_, 3), sf(xA2, 2)),
    r'About B: $60\times2.0=W(2.0-x)$; about A: $90\times2.0=Wx$ (1M); adding gives $W=%s$ N (1A); $x=\dfrac{180}{150}=%s$ m (1A)' % (sf(W2_, 3), sf(xA2, 2))))

Fsb = (0.20 * 0.20 - 0.12 * 0.20) * g / 0.60
Q.append(s(3, T, 3, 4,
    r'一把質量 0.12 kg 的均勻米尺以 30 cm 刻度處的刀口承托。一個 0.20 kg 的砝碼掛在 10 cm 刻度處，一個豎直的彈簧秤在 90 cm 刻度處向下拉米尺，使米尺保持水平。求彈簧秤的讀數。（取 $g=9.81$ m s$^{-2}$）',
    r'A uniform metre rule of mass 0.12 kg is supported on a knife-edge at the 30 cm mark. A 0.20 kg mass hangs at the 10 cm mark, and a vertical spring balance pulls the rule downwards at the 90 cm mark to keep it horizontal. Find the reading of the spring balance. (Take $g=9.81$ m s$^{-2}$.)',
    r'對刀口取力矩：逆時針 $0.20\times9.81\times0.20$；順時針 $0.12\times9.81\times0.20+F\times0.60$ (1M+1M)；$F=%s$ N (1A)' % sf(Fsb, 3),
    r'Moments about the knife-edge: anticlockwise $0.20\times9.81\times0.20$; clockwise $0.12\times9.81\times0.20+F\times0.60$ (1M+1M); $F=%s$ N (1A)' % sf(Fsb, 3)))


# =====================================================================
def _selfcheck():
    from collections import Counter
    assert len(Q) == 100, len(Q)
    cnt = Counter((q['topic'], q['kind']) for q in Q)
    assert cnt == Counter({('moment', 'MC'): 16, ('moment', 'SQ'): 10, ('moment', 'S'): 6,
                           ('dir', 'MC'): 17, ('dir', 'SQ'): 10, ('dir', 'S'): 7,
                           ('cg', 'MC'): 17, ('cg', 'SQ'): 10, ('cg', 'S'): 7}), cnt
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
    d = Counter(q['diff'] for q in Q)
    a = Counter(q['answer'] for q in Q if q['kind'] == 'MC')
    nf = sum(1 for q in Q if q.get('fig') or q.get('fig_zh') or any(p.get('fig') for p in q.get('parts', [])))
    sqf = sum(1 for q in Q if q['kind'] == 'SQ' and (q.get('fig') or q.get('fig_zh')))
    return dict(diff=dict(sorted(d.items())), ans=dict(sorted(a.items())), figs=nf, sq_with_fig=sqf)


if __name__ == '__main__':
    print(_selfcheck())
else:
    _selfcheck()
