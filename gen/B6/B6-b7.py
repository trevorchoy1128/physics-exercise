# B6 新題批次 B6-b7：摩擦作功與能量損失（loss）、功率（power）、動能（ke）
# 綜合題及難題：多段過程、正比判斷、逆向推算
import math
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))

TOPICS = {
    'loss': {'zh': '摩擦作功與能量損失', 'en': 'Work against friction and energy loss'},
    'power': {'zh': '功率', 'en': 'Power'},
    'ke': {'zh': '動能', 'en': 'Kinetic energy'},
}

g = 9.81
G = r'（取 $g=9.81$ m s$^{-2}$）'
GE = r'(Take $g=9.81$ m s$^{-2}$.)'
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


def sci(x, n=3):
    """科學記數 a\\times10^{b}（不含 $），尾數四捨五入。"""
    e = math.floor(math.log10(abs(x)))
    m = sf(x / 10 ** e, n)
    if float(m) >= 10:
        e += 1
        m = sf(x / 10 ** e, n)
    return r'%s\times10^{%d}' % (m, e)


def S(x, n=3):
    """選項用：$a\\times10^{b}$。"""
    return '$' + sci(x, n) + '$'


# ---------------- 圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round,line join=round,>={Stealth[length=2.3mm]}]'
END = r'\end{tikzpicture}'
W = {'zh': {'car': '升降機廂', 'cw': '平衡重物', 'motor': '電動機', 'cable': '鋼纜', 'pulley': '滑輪',
            'res': '水塘', 'dam': '水壩', 'pipe': '水管', 'turb': '渦輪機及發電機', 'river': '河流',
            'ground': '地面', 'input': '輸入能量', 'useful': '有用輸出', 'heat': '內能（熱）', 'sound': '聲能',
            'tank': '水箱', 'pump': '水泵', 'well': '井', 'mass': '重物', 'rule': '米尺', 'bench': '實驗檯',
            'upper': '上水塘', 'lower': '下水塘', 'pt': '水泵／渦輪機', 'v': '速率 $v$ / m s$^{-1}$',
            't': '時間 $t$ / s', 'E': '能量 $E$ / J', 'h': '高度 $h$ / m', 'string': '繩'},
     'en': {'car': 'lift car', 'cw': 'counterweight', 'motor': 'motor', 'cable': 'cable', 'pulley': 'pulley',
            'res': 'reservoir', 'dam': 'dam', 'pipe': 'pipe', 'turb': 'turbine and generator', 'river': 'river',
            'ground': 'ground', 'input': 'energy input', 'useful': 'useful output', 'heat': 'internal energy\\\\(heat)',
            'sound': 'sound energy', 'tank': 'tank', 'pump': 'pump', 'well': 'well', 'mass': 'load', 'rule': 'metre rule',
            'bench': 'bench', 'upper': 'upper reservoir', 'lower': 'lower reservoir', 'pt': 'pump/turbine',
            'v': 'speed $v$ / m s$^{-1}$', 't': 'time $t$ / s', 'E': 'energy $E$ / J', 'h': 'height $h$ / m',
            'string': 'string'}}


def ground(x1, x2, y=0.0):
    s = r'\draw[thick] (%.2f,%.2f) -- (%.2f,%.2f);' % (x1, y, x2, y)
    x = x1 + 0.1
    while x <= x2 + 1e-9:
        s += r'\draw[thin] (%.2f,%.2f) -- (%.2f,%.2f);' % (x, y, x - 0.15, y - 0.15)
        x += 0.25
    return s


def dimv(x, y1, y2, lab, pos='right'):
    return (r'\draw[gray] (%.3f,%.3f) -- (%.3f,%.3f) (%.3f,%.3f) -- (%.3f,%.3f);' % (x - 0.15, y1, x + 0.15, y1, x - 0.15, y2, x + 0.15, y2) +
            r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (%.3f,%.3f) -- (%.3f,%.3f) node[midway,%s,inner sep=2pt] {%s};' % (x, y1, x, y2, pos, lab))


def dimh(x1, x2, y, lab, pos='below'):
    return (r'\draw[gray] (%.3f,%.3f) -- (%.3f,%.3f) (%.3f,%.3f) -- (%.3f,%.3f);' % (x1, y - 0.15, x1, y + 0.15, x2, y - 0.15, x2, y + 0.15) +
            r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (%.3f,%.3f) -- (%.3f,%.3f) node[midway,%s,inner sep=2pt] {%s};' % (x1, y, x2, y, pos, lab))


def dot(x, y, lab=None, pos='above'):
    s = r'\fill (%.3f,%.3f) circle (1.8pt);' % (x, y)
    if lab:
        s += r'\node[%s,inner sep=3pt] at (%.3f,%.3f) {%s};' % (pos, x, y, lab)
    return s


def track(L, pts, hlabs=None, scale=0.11, car=True, xs=1.6):
    """過山車／滑道路軌。pts: [(標籤, 高度 m)]；按次序畫平滑曲線，每點畫豎直虛線及高度。"""
    n = len(pts)
    X = [0.6 + i * xs for i in range(n)]
    Y = [h * scale for _, h in pts]
    xend = X[-1] + 0.8
    # 各標示點的切線水平（三次貝茲曲線），首尾水平直線，避免 plot[smooth] 在末端出現小鈎
    path = '(-0.5,%.3f) -- (%.3f,%.3f)' % (Y[0], X[0], Y[0])
    for i in range(1, n):
        dx = X[i] - X[i - 1]
        path += ' .. controls (%.3f,%.3f) and (%.3f,%.3f) .. (%.3f,%.3f)' % (X[i - 1] + 0.45 * dx, Y[i - 1], X[i] - 0.45 * dx, Y[i], X[i], Y[i])
    path += ' -- (%.3f,%.3f)' % (xend, Y[-1])
    b = PIC + ground(-0.6, xend + 0.2)
    b += r'\draw[very thick] %s;' % path
    for i, (lab, h) in enumerate(pts):
        b += r'\draw[dashed,gray] (%.3f,0) -- (%.3f,%.3f);' % (X[i], X[i], Y[i])
        b += dot(X[i], Y[i], lab, 'above right' if i == 0 and car else 'above')
        hl = (hlabs[i] if hlabs else '%s m' % sf(h, 2))
        if hl:
            b += r'\node[fill=white,inner sep=1pt,font=\footnotesize] at (%.3f,%.3f) {%s};' % (X[i], Y[i] / 2 if Y[i] > 0.5 else Y[i] + 0.9, hl)
    if car:
        b += r'\filldraw[fill=gray!40,rotate around={0:(%.3f,%.3f)}] (%.3f,%.3f) rectangle (%.3f,%.3f);' % (X[0], Y[0], X[0] - 0.6, Y[0] + 0.03, X[0] - 0.2, Y[0] + 0.3)
    return b + END


def lift(L, cw=False, labs=None, vlab=None):
    """升降機槽：頂部電動機（滑輪），鋼纜吊住升降機廂；cw=True 時另一邊有平衡重物。labs: {'car':..., 'cw':...} 質量文字。"""
    t = W[L]
    labs = labs or {}
    b = PIC
    b += r'\draw[thick] (-0.3,5.7) -- (3.3,5.7); \draw[thick] (-0.3,0) -- (3.3,0);'
    b += r'\draw (-0.3,0) -- (-0.3,5.7) (3.3,0) -- (3.3,5.7);'
    b += r'\draw[thick,fill=gray!15] (0.95,5.0) rectangle (2.5,5.55); \node at (1.72,5.27) {%s};' % t['motor']
    b += r'\draw[thick] (1.72,4.0) -- (1.72,5.0);'
    b += r'\draw[thick,fill=white] (1.72,4.0) circle (0.92); \fill (1.72,4.0) circle (1.5pt); \node[font=\footnotesize] at (1.72,3.6) {%s};' % t['pulley']
    b += r'\draw[thick] (0.8,4.0) -- (0.8,3.2);'
    b += r'\draw[thick,fill=white] (0.05,1.4) rectangle (1.55,3.2);'
    b += r'\node[align=center,font=\footnotesize] at (0.8,2.3) {%s%s};' % (t['car'], ('\\\\' + labs['car']) if 'car' in labs else '')
    if vlab:
        b += r'\draw[->,very thick] (-0.65,1.9) -- (-0.65,2.9) node[midway,left,inner sep=2pt] {%s};' % vlab
    if cw:
        b += r'\draw[thick] (2.64,4.0) -- (2.64,2.6);'
        b += r'\draw[thick,fill=gray!45] (2.34,1.6) rectangle (2.94,2.6);'
        b += r'\node[right,align=left,font=\footnotesize] at (3.35,2.1) {%s%s};' % (t['cw'], ('\\\\' + labs['cw']) if 'cw' in labs else '')
    b += r'\node[left,font=\footnotesize] at (0.8,3.45) {%s};' % t['cable']
    return b + END


def dam(L, hlab, flow=None):
    """水力發電：水塘、水壩、水管通往渦輪機及發電機；hlab 為水面至渦輪機的高度。"""
    t = W[L]
    b = PIC
    b += r'\fill[gray!20] (0,1.0) -- (0,3.6) -- (2.6,3.6) -- (2.6,1.0) -- cycle;'
    b += r'\draw[thick] (0,3.6) -- (2.6,3.6);'
    b += r'\node at (1.2,2.4) {%s};' % t['res']
    b += r'\filldraw[fill=gray!55,thick] (2.6,1.0) -- (2.6,4.0) -- (3.1,4.0) -- (3.9,1.0) -- cycle;'
    b += r'\node[above] at (2.85,4.0) {%s};' % t['dam']
    b += ground(0, 2.6, 1.0) + r'\draw[thick] (3.9,1.0) -- (4.5,0.05);'
    b += r'\draw[line width=4.5pt,gray!70] (2.4,1.6) -- (3.6,1.6) -- (5.0,0.5);'
    b += r'\draw[->,thick] (4.05,1.55) -- (4.65,1.08);'
    b += r'\node[above right,font=\footnotesize] at (4.3,1.2) {%s};' % t['pipe']
    b += r'\draw[thick,fill=white] (4.9,0.05) rectangle (7.0,0.95); \node[align=center,font=\footnotesize] at (5.95,0.5) {%s};' % t['turb'].replace('及', '及\\\\').replace(' and ', '\\\\and ')
    b += ground(4.5, 7.9, 0.05)
    b += r'\draw[dashed,gray] (2.6,3.6) -- (7.8,3.6) (7.0,0.5) -- (7.8,0.5);'
    b += dimv(7.65, 0.5, 3.6, hlab)
    if flow:
        b += r'\node[align=center,font=\footnotesize] at (1.3,0.55) {%s};' % flow
    return b + END


def flow(L, inp, outs, unit='J', dev=None, power=False):
    """能量流程圖（箭咀寬度不按比例）：左邊輸入，右邊有用輸出，下面浪費。outs: [(類別鍵或文字, 數值文字)] 第一個為有用輸出。"""
    t = W[L]
    lab = lambda k: t.get(k, k)
    inl = ('輸入功率' if L == 'zh' else 'power input') if power else lab('input')
    b = PIC
    b += r'\draw[thick,fill=gray!15] (2.4,-0.6) rectangle (4.6,0.6); \node[align=center,font=\footnotesize] at (3.5,0) {%s};' % (dev or '')
    b += r'\draw[-{Stealth[length=3mm]},line width=2.2pt] (0,0) -- (2.4,0);'
    b += r'\node[above,align=center,font=\footnotesize] at (1.15,0.1) {%s\\%s};' % (inl, inp)
    k0, v0 = outs[0]
    b += r'\draw[-{Stealth[length=3mm]},line width=1.6pt] (4.6,0) -- (7.0,0);'
    b += r'\node[above,align=center,font=\footnotesize] at (5.8,0.1) {%s\\%s};' % (lab(k0), v0)
    ws = outs[1:]
    for i, (k, v) in enumerate(ws):
        if len(ws) == 1:
            x, anc = 3.5, 'north'
        else:
            x, anc = (2.8, 'north east') if i == 0 else (4.2, 'north west')
        b += r'\draw[-{Stealth[length=2.6mm]},line width=1.1pt] (%.2f,-0.6) -- (%.2f,-1.7);' % (x, x)
        b += r'\node[anchor=%s,align=center,font=\footnotesize] at (%.2f,-1.75) {%s\\%s};' % (anc, x + (0.35 if anc == 'north east' else (-0.35 if anc == 'north west' else 0)), lab(k), v)
    return b + END


def incline(L, base, height, slab=None, hlab=None, obj='cart', farrow=None, ang=None):
    """斜面（直角三角形）：底長 base、高 height（圖中單位）。slab 沿斜面標示長度，hlab 標示高度。"""
    th = math.degrees(math.atan2(height, base))
    b = PIC + ground(-0.4, base + 0.6)
    b += r'\filldraw[fill=gray!12,thick] (0,0) -- (%.3f,0) -- (%.3f,%.3f) -- cycle;' % (base, base, height)
    # 物件放在斜面約 40% 處
    f = 0.42
    px, py = base * f, height * f
    if obj == 'cart':
        b += r'\begin{scope}[shift={(%.3f,%.3f)},rotate=%.2f]' % (px, py, th)
        b += r'\filldraw[fill=gray!45,thick] (-0.45,0.12) rectangle (0.45,0.55); \draw[fill=white] (-0.27,0.1) circle (0.1) (0.27,0.1) circle (0.1);'
        if farrow:
            b += r'\draw[->,very thick] (0.45,0.33) -- (1.35,0.33) node[above,inner sep=2pt] {%s};' % farrow
        b += r'\end{scope}'
    elif obj == 'bike':
        b += r'\begin{scope}[shift={(%.3f,%.3f)},rotate=%.2f]' % (px, py, th)
        b += r'\draw[thick] (-0.35,0.22) circle (0.22) (0.35,0.22) circle (0.22); \draw[thick] (-0.35,0.22) -- (-0.05,0.55) -- (0.35,0.22) (-0.05,0.55) -- (0.25,0.62);'
        b += r'\end{scope}'
    elif obj == 'box':
        b += r'\begin{scope}[shift={(%.3f,%.3f)},rotate=%.2f]' % (px, py, th)
        b += r'\filldraw[fill=gray!45,thick] (-0.4,0) rectangle (0.4,0.6);'
        if farrow:
            b += r'\draw[->,very thick] (0.4,0.3) -- (1.3,0.3) node[above,inner sep=2pt] {%s};' % farrow
        b += r'\end{scope}'
    if slab:
        o = 1.25
        nx, ny = -sind(th) * o, cosd(th) * o
        b += r'\draw[gray] (0,0) -- (%.3f,%.3f) (%.3f,%.3f) -- (%.3f,%.3f);' % (nx * 1.1, ny * 1.1, base, height, base + nx * 1.1, height + ny * 1.1)
        b += r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (%.3f,%.3f) -- (%.3f,%.3f) node[midway,above,sloped,inner sep=2pt] {%s};' % (nx, ny, base + nx, height + ny, slab)
    if hlab:
        b += dimv(base + 0.4, 0, height, hlab)
    if ang:
        b += r'\draw (1.0,0) arc[start angle=0,end angle=%.2f,radius=1.0]; \node at (%.3f,%.3f) {%s};' % (th, 1.35 * cosd(th / 2), 1.35 * sind(th / 2), ang)
    return b + END


def swing(L, ang, Llab=None, hlab=None, alab=None, mid=None):
    """單擺／鞦韆：O 為懸點，繩長 3 單位，拉到與豎直成 ang 度。"""
    R = 3.0
    ox, oy = 0, 3.4
    bx, by = ox + R * sind(ang), oy - R * cosd(ang)
    lx, ly = ox, oy - R
    b = PIC + r'\draw[thick] (-1.0,3.4) -- (1.0,3.4);' + ''.join(r'\draw[thin] (%.2f,3.4) -- (%.2f,3.6);' % (x / 100, x / 100 + 0.15) for x in range(-95, 100, 25))
    b += r'\draw[dashed] (%.3f,%.3f) -- (%.3f,%.3f);' % (ox, oy, lx, ly - 0.1)
    b += r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (ox, oy, bx, by)
    b += r'\draw[dotted] (%.3f,%.3f) arc[start angle=%.2f,end angle=%.2f,radius=%.3f];' % (bx, by, -90 + ang, -90 - ang, R)
    b += r'\filldraw[fill=gray!50] (%.3f,%.3f) circle (0.17);' % (bx, by)
    b += r'\draw[fill=white] (%.3f,%.3f) circle (0.17);' % (lx, ly)
    b += r'\node[below,inner sep=4pt] at (%.3f,%.3f) {B};' % (lx, ly - 0.12)
    b += r'\node[above right,inner sep=2pt] at (%.3f,%.3f) {A};' % (bx + 0.1, by + 0.1)
    if mid:
        mx, my = ox + R * sind(mid[1]), oy - R * cosd(mid[1])
        b += dot(mx, my, mid[0], 'below right')
    if Llab:
        b += r'\node[above right,inner sep=1pt] at (%.3f,%.3f) {%s};' % ((ox + bx) / 2, (oy + by) / 2, Llab)
    if alab:
        b += r'\draw (0,2.6) arc[start angle=-90,end angle=%.2f,radius=0.8]; \node at (%.3f,%.3f) {%s};' % (-90 + ang, 1.15 * sind(ang / 2), 3.4 - 1.15 * cosd(ang / 2), alab)
    if hlab:
        b += r'\draw[dashed,gray] (%.3f,%.3f) -- (%.3f,%.3f) (%.3f,%.3f) -- (%.3f,%.3f);' % (lx + 0.2, ly, bx + 0.9, ly, bx + 0.2, by, bx + 0.9, by)
        b += dimv(bx + 0.75, ly, by, hlab)
    return b + 'O' * 0 + r'\node[left] at (-0.05,3.25) {O};' + END


def axes(L, xmax, ymax, xstep, ystep, xl, yl, pts=None, s=0.55, xlab_every=1, ylab_every=1, yfmt=None, xfmt=None):
    """正方形方格線圖。pts: 線段點列 [(x,y)...]。每格 s cm。"""
    nx, ny = int(round(xmax / xstep)), int(round(ymax / ystep))
    b = PIC + r'\draw[gray!45,very thin,step=%.3f] (0,0) grid (%.3f,%.3f);' % (s, nx * s, ny * s)
    b += r'\draw[->,thick] (0,0) -- (%.3f,0) node[below left,inner sep=2pt,yshift=-12pt] {%s};' % (nx * s + 0.5, xl)
    b += r'\draw[->,thick] (0,0) -- (0,%.3f) node[above,inner sep=3pt] {%s};' % (ny * s + 0.5, yl)
    for i in range(0, nx + 1, xlab_every):
        v = i * xstep
        if xfmt:
            lab = xfmt(v)
        elif not v:
            lab = '0'
        else:
            lab = sf(v, 3)
            if '.' in lab:  # 只刪小數部分的尾 0（100 不可變成 1）
                lab = lab.rstrip('0').rstrip('.')
        b += r'\node[below,font=\footnotesize] at (%.3f,0) {%s};' % (i * s, lab)
    for j in range(ylab_every, ny + 1, ylab_every):
        v = j * ystep
        b += r'\node[left,font=\footnotesize] at (0,%.3f) {%s};' % (j * s, yfmt(v) if yfmt else ('%g' % v))
    if pts:
        b += r'\draw[very thick] %s;' % ' -- '.join('(%.3f,%.3f)' % (x / xstep * s, y / ystep * s) for x, y in pts)
    return b + END


def table(rows, cw=1.45, hw=3.0, rh=0.62):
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


def tablefig(rows_zh, rows_en, **k):
    return {'fig_zh': table(rows_zh, **k), 'fig_en': table(rows_en, **k)}


def hump(L, hlab, vlab=None):
    """水平路面上的小山丘（單車）。"""
    b = PIC + ground(-0.3, 8.3)
    b += r'\draw[very thick] (-0.3,0) -- (2.2,0) .. controls (3.2,0) and (3.3,1.8) .. (4.0,1.8) .. controls (4.7,1.8) and (4.8,0) .. (5.8,0) -- (8.3,0);'
    b += dot(0.8, 0, 'P', 'below=3pt')
    b += dot(4.0, 1.8, 'Q', 'above')
    b += r'\draw[dashed,gray] (4.0,1.8) -- (6.6,1.8);'
    b += dimv(6.4, 0, 1.8, hlab)
    # 單車（簡化）
    b += r'\draw[thick] (0.45,0.22) circle (0.22) (1.15,0.22) circle (0.22); \draw[thick] (0.45,0.22) -- (0.75,0.55) -- (1.15,0.22) (0.75,0.55) -- (1.05,0.62);'
    if vlab:
        b += r'\draw[->,very thick] (1.5,0.45) -- (2.3,0.45) node[above,inner sep=2pt] {%s};' % vlab
    return b + END


def hill(L, hlab, Plab='P', Qlab='Q'):
    b = PIC + ground(-0.3, 7.6)
    b += r'\draw[very thick] (-0.3,3.0) -- (0.8,3.0) .. controls (2.4,3.0) and (3.6,0) .. (5.6,0) -- (7.6,0);'
    b += dot(0.8, 3.0, Plab, 'below=2pt')
    b += dot(5.6, 0, Qlab, 'below=3pt')
    b += r'\fill[gray!20] (-0.3,0) rectangle (0.0,0);'
    b += r'\draw[dashed,gray] (0.8,3.0) -- (7.0,3.0);'
    b += dimv(6.8, 0, 3.0, hlab)
    b += r'\draw[thick] (0.1,3.22) circle (0.22) (0.8,3.22) circle (0.22); \draw[thick] (0.1,3.22) -- (0.4,3.55) -- (0.8,3.22) (0.4,3.55) -- (0.7,3.62);'
    return b + END



def motorfig(L):
    t = W[L]
    jm = '焦耳計' if L == 'zh' else 'joulemeter'
    b = PIC + ground(-0.3, 5.6)
    # 實驗檯
    b += r'\filldraw[fill=gray!15,thick] (-0.3,3.3) rectangle (3.0,3.6); \draw[thick] (0.0,0) -- (0.0,3.3) (2.7,0) -- (2.7,3.3);'
    b += r'\node[font=\footnotesize] at (1.35,3.05) {%s};' % t['bench']
    # 電動機
    b += r'\draw[thick,fill=white] (1.9,3.6) rectangle (2.9,4.3); \node[font=\footnotesize] at (2.4,3.95) {%s};' % t['motor']
    b += r'\draw[thick] (2.9,3.95) -- (3.25,3.95); \draw[thick,fill=gray!40] (3.25,3.95) circle (0.12);'
    # 焦耳計
    b += r'\draw[thick,fill=white] (-0.3,3.6) rectangle (1.45,4.2); \node[font=\footnotesize] at (0.575,3.9) {%s};' % jm
    b += r'\draw (1.45,3.8) -- (1.9,3.8) (1.45,4.05) -- (1.9,4.05);'
    # 繩及重物
    b += r'\draw (3.37,3.95) -- (3.37,1.25); \node[right,font=\footnotesize] at (3.37,2.4) {%s};' % t['string']
    b += r'\filldraw[fill=gray!55,thick] (3.12,0.65) rectangle (3.62,1.25); \node[right,font=\footnotesize] at (3.64,0.95) {0.50 kg};'
    # 米尺
    b += r'\draw[thick,fill=white] (5.0,0) rectangle (5.25,3.2);'
    for i in range(17):
        y = i * 0.2
        if y <= 3.2:
            b += r'\draw[thin] (5.0,%.2f) -- (%.2f,%.2f);' % (y, 5.0 + (0.13 if i % 5 == 0 else 0.07), y)
    b += r'\node[right,font=\footnotesize] at (5.3,1.6) {%s};' % t['rule']
    return b + END


def pumpstore(L, hlab):
    t = W[L]
    b = PIC + ground(-0.3, 8.4)
    # 上水塘（在山上）
    b += r'\filldraw[fill=gray!35,thick] (-0.3,3.0) -- (-0.3,0) -- (3.6,0) -- (2.6,3.0) -- cycle;'
    b += r'\fill[gray!12] (0.0,3.0) rectangle (2.3,3.5); \draw[thick] (0.0,3.0) -- (0.0,3.55) (2.3,3.0) -- (2.3,3.55);'
    b += r'\draw[thick] (0.0,3.5) -- (2.3,3.5); \node[above,font=\footnotesize] at (1.15,3.6) {%s};' % t['upper']
    # 水管
    b += r'\draw[line width=4pt,gray!70] (2.1,3.1) -- (4.9,0.6);'
    # 水泵／渦輪機
    b += r'\draw[thick,fill=white] (4.4,0.05) rectangle (6.4,0.75); \node[font=\footnotesize] at (5.4,0.4) {%s};' % t['pt']
    # 下水塘
    b += r'\fill[gray!12] (6.6,0.05) rectangle (8.2,0.5); \draw[thick] (6.6,0.5) -- (8.2,0.5) (6.6,0.05) -- (6.6,0.6) (8.2,0.05) -- (8.2,0.6);'
    b += r'\node[above,font=\footnotesize] at (7.4,0.6) {%s};' % t['lower']
    b += r'\draw (6.4,0.3) -- (6.6,0.3);'
    b += r'\draw[dashed,gray] (2.3,3.5) -- (8.9,3.5) (8.2,0.5) -- (8.9,0.5);'
    b += dimv(8.75, 0.5, 3.5, hlab)
    return b + END


def modelhydro(L):
    t = W[L]
    tk = '水箱' if L == 'zh' else 'tank'
    tb = '渦輪機' if L == 'zh' else 'turbine'
    b = PIC + ground(-0.3, 6.2)
    # 水箱（架高）
    b += r'\draw[thick] (0.0,3.3) -- (0.0,4.4) (1.6,3.3) -- (1.6,4.4); \draw[thick] (0.0,3.3) -- (1.6,3.3);'
    b += r'\fill[gray!20] (0.02,3.32) rectangle (1.58,4.1); \draw (0.0,4.1) -- (1.6,4.1); \node[font=\footnotesize] at (0.8,3.7) {%s};' % tk
    b += r'\draw[thick] (0.2,0) -- (0.2,3.3) (1.4,0) -- (1.4,3.3);'
    # 水管
    b += r'\draw[line width=3pt,gray!70] (1.6,3.5) -- (2.1,3.5) -- (2.1,1.6) -- (2.55,1.6);'
    # 渦輪機
    b += r'\draw[thick,fill=white] (2.95,1.6) circle (0.4); \fill (2.95,1.6) circle (1.5pt);'
    b += r'\draw (2.95,1.2) -- (2.95,2.0) (2.55,1.6) -- (3.35,1.6);'
    b += r'\node[above,font=\footnotesize] at (2.95,2.0) {%s};' % tb
    b += r'\draw[->,thick] (3.1,1.15) -- (3.4,0.6);'
    # 軸及繩
    b += r'\draw[thick] (2.95,1.6) -- (4.3,1.6); \draw[thick,fill=gray!40] (4.3,1.6) circle (0.12);'
    b += r'\draw (4.42,1.6) -- (4.42,0.9); \filldraw[fill=gray!55,thick] (4.17,0.4) rectangle (4.67,0.9); \node[right,font=\footnotesize] at (4.7,0.65) {0.20 kg};'
    b += r'\draw[dashed,gray] (1.6,4.1) -- (5.9,4.1) (3.35,1.6) -- (3.8,1.6);'
    b += r'\draw[dashed,gray] (4.55,1.6) -- (5.9,1.6);'
    b += dimv(5.75, 1.6, 4.1, '2.5 m')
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


def u(x, unit, n=3):
    return sf(x, n) + ' ' + unit




# ---------------- 本批次新增圖 helper ----------------
def gfig(xmax, ymax, xstep, ystep, xl, yl, pts=None, extra='', **k):
    """正方形方格線圖（中英軸名不同）。xl, yl = (中, 英)。extra 為額外 TikZ（方格座標以 cm 計）。"""
    return {'fig_zh': axes('zh', xmax, ymax, xstep, ystep, xl[0], yl[0], pts, **k).replace(END, extra + END),
            'fig_en': axes('en', xmax, ymax, xstep, ystep, xl[1], yl[1], pts, **k).replace(END, extra + END)}


VT = (r'時間 $t$ / s', r'time $t$ / s')
VV = (r'速率 $v$ / m s$^{-1}$', r'speed $v$ / m s$^{-1}$')


def hatch(x1, x2, y=0.0, h=0.18):
    s = r'\fill[gray!25] (%.2f,%.2f) rectangle (%.2f,%.2f);' % (x1, y - h, x2, y)
    return s


def floor2(L, lab1, lab2=None, varrow=None):
    """木塊在兩段不同的水平地面上滑行：第一段 l1（圖長 3.2），第二段（地氈，圖長 4.0）。"""
    t = {'zh': ('石屎地面', '地氈'), 'en': ('concrete floor', 'carpet')}[L]
    b = PIC + ground(-0.3, 8.0)
    b += r'\fill[gray!35] (3.6,0) rectangle (8.0,0.12); \draw (3.6,0) -- (3.6,0.12) -- (8.0,0.12);'
    b += r'\filldraw[fill=gray!55,thick] (0.0,0) rectangle (0.8,0.55);'
    if varrow:
        b += r'\draw[->,very thick] (0.85,0.3) -- (1.75,0.3) node[above,inner sep=2pt] {%s};' % varrow
    b += dot(0.4, 0, 'P', 'below=4pt') + dot(3.6, 0, 'Q', 'below=4pt')
    b += r'\node[above,font=\footnotesize] at (2.6,0.05) {%s};' % t[0]
    b += r'\node[above,font=\footnotesize] at (5.8,0.15) {%s};' % t[1]
    b += dimh(0.4, 3.6, -0.75, lab1)
    if lab2:
        b += dimh(3.6, 7.6, -0.75, lab2)
    return b + END


def bench(L, mlab, Mlab, hlab):
    """實驗檯上的小車，經檯邊滑輪以繩連着懸掛的砝碼。"""
    t = {'zh': ('小車', '砝碼', '滑輪', '地面'), 'en': ('trolley', 'mass', 'pulley', 'floor')}[L]
    b = PIC
    b += r'\filldraw[fill=gray!12,thick] (0,3.0) rectangle (5.0,3.3); \draw[thick] (0.3,0) -- (0.3,3.0) (4.7,0) -- (4.7,3.0);'
    b += ground(-0.4, 6.8)
    b += r'\filldraw[fill=gray!45,thick] (1.0,3.42) rectangle (2.4,4.0); \draw[fill=white] (1.3,3.42) circle (0.12) (2.1,3.42) circle (0.12);'
    b += r'\node[above,font=\footnotesize] at (1.7,4.0) {%s %s};' % (t[0], Mlab)
    b += r'\draw[thick] (5.0,3.3) -- (5.35,3.62); \draw[thick,fill=white] (5.35,3.62) circle (0.3); \fill (5.35,3.62) circle (1.2pt);'
    b += r'\node[above right,font=\footnotesize,inner sep=1pt] at (5.55,3.85) {%s};' % t[2]
    b += r'\draw (2.4,3.71) -- (5.35,3.92); \draw (5.65,3.62) -- (5.65,2.2);'
    b += r'\filldraw[fill=gray!60,thick] (5.4,1.6) rectangle (5.9,2.2); \node[right,font=\footnotesize] at (5.95,1.9) {%s %s};' % (t[1], mlab)
    b += r'\draw[dashed,gray] (5.9,1.6) -- (6.6,1.6);'
    b += dimv(6.45, 0, 1.6, hlab)
    return b + END


def waterslide(L, hlab):
    t = {'zh': ('滑梯', '水道', '起點 A', 'B'), 'en': ('slide', 'water channel', 'start A', 'B')}[L]
    b = PIC + ground(-0.4, 9.2)
    b += r'\draw[thick] (-0.2,0) -- (-0.2,3.2) (0.4,0) -- (0.4,3.2); \draw[thick] (-0.35,3.2) -- (0.9,3.2);'
    b += r'\draw[very thick] (0.9,3.2) .. controls (2.4,3.2) and (2.6,0.3) .. (4.0,0.3) -- (4.3,0.3);'
    b += r'\fill[gray!25] (4.3,0) rectangle (9.0,0.3); \draw[thick] (4.3,0.3) -- (4.3,0) (9.0,0.3) -- (9.0,0);'
    b += r'\node[font=\footnotesize] at (6.65,0.15) {%s};' % t[1]
    b += dot(0.9, 3.2, t[2], 'above') + dot(4.3, 0.3, t[3], 'above right')
    b += r'\node[font=\footnotesize] at (3.1,1.9) {%s};' % t[0]
    b += r'\draw[dashed,gray] (0.9,3.2) -- (5.4,3.2) (4.3,0.3) -- (5.4,0.3);'
    b += dimv(5.25, 0.3, 3.2, hlab)
    return b + END


def turbine(L):
    t = {'zh': ('風', '扇葉掃過的面積', '風速 $v$'), 'en': ('wind', 'area swept by blades', 'wind speed $v$')}[L]
    b = PIC
    b += r'\draw[thick] (4.0,-2.6) -- (4.0,0) ; \draw[thick] (3.75,-2.6) -- (4.25,-2.6);'
    b += r'\draw[dashed] (4.0,0) ellipse (0.45 and 1.9);'
    b += r'\filldraw[fill=gray!40] (4.0,0) -- (3.9,1.85) -- (4.1,1.85) -- cycle;'
    b += r'\filldraw[fill=gray!40] (4.0,0) -- (3.75,-0.85) -- (3.95,-0.95) -- cycle;'
    b += r'\filldraw[fill=gray!40] (4.0,0) -- (4.3,-0.8) -- (4.1,-0.9) -- cycle;'
    b += r'\fill (4.0,0) circle (2pt);'
    for y in (1.2, 0.4, -0.4, -1.2):
        b += r'\draw[-{Stealth[length=2.4mm]},thick] (0.6,%.2f) -- (1.6,%.2f); \draw[thick] (1.6,%.2f) -- (2.6,%.2f);' % (y, y, y, y)
    b += r'\node[above] at (1.6,1.35) {%s};' % t[2]
    b += r'\draw[->] (5.6,1.3) node[right,font=\footnotesize] {%s} -- (4.45,0.5);' % t[1]
    return b + END


def rampcar(L, slab, hlab, farrow=None):
    return incline(L, 5.2, 1.3, slab=slab, hlab=hlab, obj='cart', farrow=farrow)


def gfigs(fn, *a, **k):
    return figs(fn, *a, **k)


def kW(x, n=3):
    return sf(x / 1000, n) + ' kW'


def pc(x, n=3):
    return sf(x, n) + '%'


def ms(x, n=3):
    return sf(x, n) + r' m s$^{-1}$'


MS = r'm s$^{-1}$'


Q = []

# =====================================================================
# 摩擦作功與能量損失（loss）：MC 17、SQ 10、S 7
# =====================================================================
T = 'loss'

# L1 易：冰壺滑行距離
m, v, f = 19, 3.0, 1.9
KE = 0.5 * m * v ** 2
s1 = KE / f
Q.append(mc(1, T,
    r'一塊質量為 19 kg 的冰壺以 3.0 m s$^{-1}$ 的速率開始在水平冰面上滑行，所受的摩擦力恆為 1.9 N。冰壺滑行多遠後停下？',
    r'A curling stone of mass 19 kg starts to slide on a horizontal ice surface at 3.0 m s$^{-1}$. The friction acting on it is constant at 1.9 N. How far does the stone slide before it stops?',
    u(s1, 'm', 2), [u(2 * s1, 'm', 2), u(m * v / f, 'm', 2), u(v ** 2 / f, 'm', 2)], 'A',
    r'動能 $=\frac12(19)(3.0)^2=%s$ J，全部用來克服摩擦：$s=\dfrac{%s}{1.9}=%s$ m。%s m：漏了 $\frac12$；%s m：用了 $mv$ 而非 $\frac12mv^2$；%s m：漏了質量。' % (sf(KE), sf(KE), sf(s1, 2), sf(2 * s1, 2), sf(m * v / f, 2), sf(v ** 2 / f, 2)),
    r'KE $=\frac12(19)(3.0)^2=%s$ J, all used to do work against friction: $s=\dfrac{%s}{1.9}=%s$ m. %s m: the $\frac12$ is missing; %s m: $mv$ used instead of $\frac12mv^2$; %s m: the mass is left out.' % (sf(KE), sf(KE), sf(s1, 2), sf(2 * s1, 2), sf(m * v / f, 2), sf(v ** 2 / f, 2))))

# L2 易：包裹沿滑槽勻速滑下（判斷題）
Q.append(mc(1, T,
    r'一個包裹沿一條粗糙的斜滑槽以恆速率滑下。下列哪些敘述正確？\\(1) 包裹的動能不變。\\(2) 包裹損失的重力勢能等於它克服摩擦所作的功。\\(3) 包裹的機械能守恆。',
    r'A parcel slides down a rough inclined chute at constant speed. Which of the following statements are correct?\\(1) The kinetic energy of the parcel is unchanged.\\(2) The loss in gravitational potential energy of the parcel equals the work done against friction.\\(3) The mechanical energy of the parcel is conserved.',
    st('12'), [st('1'), st('13'), st('123')], 'B',
    r'速率不變，所以動能不變，(1) 正確。動能不變，損失的重力勢能全部用來克服摩擦，變成內能，(2) 正確。機械能（勢能 + 動能）不斷減少，(3) 錯誤。',
    r'The speed is constant, so the KE is unchanged: (1) is correct. Since the KE does not change, all the GPE lost is used to do work against friction and becomes internal energy: (2) is correct. The mechanical energy (PE + KE) keeps decreasing, so (3) is wrong.'))

# L3 中：狗拉雪橇（結合 s = vt）
F, v, t = 40, 1.5, 120
W = F * v * t
Q.append(mc(2, T,
    r'一隻雪橇犬用一條水平繩拉動雪橇，使雪橇在水平雪地上以 1.5 m s$^{-1}$ 的恆速率前進 2.0 分鐘，繩的張力為 40 N。在這段時間內，有多少能量因摩擦而轉為內能？',
    r'A sled dog pulls a sledge with a horizontal rope so that the sledge moves at a constant speed of 1.5 m s$^{-1}$ on horizontal snow for 2.0 minutes. The tension in the rope is 40 N. How much energy is converted into internal energy by friction during this time?',
    u(W, 'J', 2), [u(F * v, 'J', 2), u(F * t, 'J', 2), u(F * v * 2, 'J', 2)], 'C',
    r'勻速，所以摩擦力 $=$ 張力 $=40$ N。距離 $=1.5\times120=180$ m，轉為內能的能量 $=40\times180=%s$ J。60 J：沒有乘時間；4800 J：用時間代替距離；120 J：時間沒有轉為秒。' % sf(W, 2),
    r'At constant speed, friction $=$ tension $=40$ N. Distance $=1.5\times120=180$ m, so the energy converted $=40\times180=%s$ J. 60 J: not multiplied by the time; 4800 J: the time is used in place of the distance; 120 J: the time is not changed to seconds.' % sf(W, 2)))

# L4 中：每次反彈損失 20%
h0 = 2.0
h2 = h0 * 0.8 ** 2
Q.append(mc(2, T,
    r'一個球由離地 2.0 m 處靜止釋放。每次撞地時，球都損失它撞地前機械能的 20%。不計空氣阻力，球第二次反彈後最高能升到離地多高？',
    r'A ball is released from rest at 2.0 m above the ground. Each time it hits the ground, the ball loses 20% of the mechanical energy it has just before the impact. Neglecting air resistance, what is the maximum height reached by the ball after the second bounce?',
    u(h2, 'm'), [u(h0 * 0.8, 'm'), u(h0 * 0.6, 'm'), u(h0 * 0.4, 'm')], 'D',
    r'最高點的機械能 $=mgh$，與 $h$ 成正比。每次反彈保留 80%%：$h=2.0\times0.8\times0.8=%s$ m。1.60 m：只計一次反彈；1.20 m：把兩次損失相加成 40%%；0.800 m：誤以為每次減少 0.6 m。' % sf(h2),
    r'The mechanical energy at the highest point is $mgh$, proportional to $h$. Each bounce keeps 80%%: $h=2.0\times0.8\times0.8=%s$ m. 1.60 m: only one bounce counted; 1.20 m: the two losses added as 40%%; 0.800 m: wrongly taken as a 0.6 m drop each time.' % sf(h2)))

# L5 中：小童坐雪橇沿雪坡滑下，求平均摩擦力
m, h, L, v = 40, 12, 60, 12
dPE = m * g * h
KE = 0.5 * m * v ** 2
loss = dPE - KE
f = loss / L
Q.append(mc(2, T,
    r'一名小童坐在雪橇上，由靜止開始沿一條長 60 m 的粗糙雪坡滑下，期間下降了 12 m 的豎直高度，到達坡底時的速率為 12 m s$^{-1}$。小童連雪橇的總質量為 40 kg。雪坡對雪橇的平均摩擦力是多少？' + G,
    r'A child sitting on a sledge starts from rest and slides down a rough snow slope 60 m long, dropping through a vertical height of 12 m. The speed at the bottom of the slope is 12 m s$^{-1}$. The total mass of the child and the sledge is 40 kg. What is the average friction acting on the sledge? ' + GE,
    u(f, 'N'), [u(dPE / L, 'N'), u(KE / L, 'N'), u(loss / h, 'N')], 'A',
    r'損失的勢能 $=(40)(9.81)(12)=%s$ J，所得動能 $=\frac12(40)(12)^2=%s$ J，損失的機械能 $=%s$ J。$f=\dfrac{%s}{60}=%s$ N。%s N：沒有減去動能；%s N：用動能代替損失；%s N：除以豎直高度而非沿坡距離。' % (sf(dPE), sf(KE), sf(loss), sf(loss), sf(f), sf(dPE / L), sf(KE / L), sf(loss / h)),
    r'GPE lost $=(40)(9.81)(12)=%s$ J, KE gained $=\frac12(40)(12)^2=%s$ J, so mechanical energy lost $=%s$ J. $f=\dfrac{%s}{60}=%s$ N. %s N: the KE is not subtracted; %s N: the KE is used as the loss; %s N: divided by the vertical height instead of the distance along the slope.' % (sf(dPE), sf(KE), sf(loss), sf(loss), sf(f), sf(dPE / L), sf(KE / L), sf(loss / h))))

# L6 中：正比判斷——質量加倍、速率減半
Q.append(mc(2, T,
    r'一輛汽車以速率 $v$ 行駛，剎車後在距離 $d$ 內停下。現汽車載滿貨物，總質量變為原來的 2 倍，並以速率 $\frac12v$ 行駛。若平均剎車力不變，汽車的剎車距離是多少？',
    r'A car travelling at speed $v$ stops in a distance $d$ after the brakes are applied. The car is now fully loaded so that its total mass becomes 2 times the original, and it travels at speed $\frac12v$. If the average braking force is unchanged, what is the braking distance of the car?',
    r'$\frac12d$', [r'$\frac14d$', r'$d$', r'$2d$'], 'B',
    r'$Fd=\frac12mv^2$，所以 $d\propto mv^2$。新距離 $=d\times2\times(\frac12)^2=\frac12d$。$\frac14d$：漏了質量的影響；$d$：誤以為 $d\propto mv$；$2d$：漏了速率的影響。',
    r'$Fd=\frac12mv^2$, so $d\propto mv^2$. New distance $=d\times2\times(\frac12)^2=\frac12d$. $\frac14d$: the effect of mass is missed; $d$: wrongly taking $d\propto mv$; $2d$: the effect of speed is missed.'))

# L7 難：木塊沿斜面上滑後滑回（逆向推算）
K0, K1 = 20.0, 8.0
lw = (K0 - K1) / 2
PEtop = K0 - lw
Q.append(mc(3, T,
    r'一個木塊在一個粗糙斜面的底部以 20 J 的動能沿斜面向上滑，到達某一點後瞬時靜止，然後滑回底部，回到底部時的動能為 8.0 J。假設木塊上滑和下滑時所受的摩擦力大小相同。木塊在最高點時比在底部多了多少重力勢能？',
    r'A block at the bottom of a rough incline slides up the incline with 20 J of kinetic energy. It comes to rest momentarily at a certain point and then slides back to the bottom, where its kinetic energy is 8.0 J. Assume that the friction on the block has the same magnitude when it moves up and down. How much more gravitational potential energy does the block have at the highest point than at the bottom?',
    u(PEtop, 'J', 2), [u(lw, 'J', 2), u(K1, 'J', 2), u(K0 - K1, 'J', 2)], 'C',
    r'上滑和下滑的距離相同，摩擦力相同，所以每程損失的能量相同。來回共損失 $20-8.0=12$ J，每程 6.0 J。最高點的勢能 $=20-6.0=14$ J（亦可由 $8.0+6.0$ 驗算）。12 J：把來回的損失當作勢能；8.0 J：忘記下滑時也有損失；6.0 J：這只是每程的損失。',
    r'The distances up and down are equal and the friction is the same, so the energy lost on each trip is the same. Total loss $=20-8.0=12$ J, i.e. 6.0 J each way. GPE at the top $=20-6.0=14$ J (check: $8.0+6.0$). 12 J: the round-trip loss is taken as the PE; 8.0 J: the loss on the way down is forgotten; 6.0 J: this is only the loss on one trip.'))

# L8 易：單車手停止踏單車滑上斜坡
m, v, h = 80, 8.0, 2.5
KE = 0.5 * m * v ** 2
PE = m * g * h
Q.append(mc(1, T,
    r'一名騎單車者以 8.0 m s$^{-1}$ 的速率到達一個斜坡的坡底時停止踏單車，單車沿斜坡向上滑行，在比坡底高 2.5 m 的位置停下。騎單車者連單車的總質量為 80 kg。在上坡期間，有多少機械能因阻力而損失？' + G,
    r'A cyclist reaches the bottom of a slope at 8.0 m s$^{-1}$ and stops pedalling. The bicycle rolls up the slope and stops at a point 2.5 m higher than the bottom. The total mass of the cyclist and the bicycle is 80 kg. How much mechanical energy is lost due to resistance during the climb? ' + GE,
    u(KE - PE, 'J'), [u(KE, 'J'), u(PE, 'J'), u(KE + PE, 'J')], 'D',
    r'損失 $=\frac12mv^2-mgh=\frac12(80)(8.0)^2-(80)(9.81)(2.5)=%s-%s=%s$ J。其他選項分別只計動能、只計勢能或把兩者相加。' % (sf(KE), sf(PE), sf(KE - PE)),
    r'Loss $=\frac12mv^2-mgh=\frac12(80)(8.0)^2-(80)(9.81)(2.5)=%s-%s=%s$ J. The other options use only the KE, only the PE, or add the two.' % (sf(KE), sf(PE), sf(KE - PE))))

# L9 中：兩段地面
K0, l1, f1, f2 = 90, 3.0, 12, 30
x = (K0 - f1 * l1) / f2
Q.append(mc(2, T,
    r'一個木塊在 P 點以 90 J 的動能開始沿水平地面滑行。PQ 段是石屎地面，長 3.0 m，木塊在這段所受的摩擦力為 12 N；過了 Q 點後是地氈，木塊在地氈上所受的摩擦力為 30 N，如圖所示。木塊在地氈上滑行多遠後停下？',
    r'A block starts to slide along horizontal ground at P with 90 J of kinetic energy. Section PQ is a concrete floor 3.0 m long, on which the friction on the block is 12 N. Beyond Q there is a carpet, on which the friction on the block is 30 N, as shown. How far does the block slide on the carpet before it stops?',
    u(x, 'm', 2), [u(K0 / f2, 'm', 2), u(x + l1, 'm', 2), u(K0 / (f1 + f2), 'm', 2)], 'A',
    r'在 PQ 損失 $12\times3.0=36$ J，到 Q 時動能 $=90-36=54$ J。在地氈上：$30x=54$，$x=%s$ m。3.0 m：忘記 PQ 段的損失；4.8 m：把 PQ 的長度也計入；2.1 m：把兩個摩擦力相加。' % sf(x, 2),
    r'Loss on PQ $=12\times3.0=36$ J, so KE at Q $=90-36=54$ J. On the carpet: $30x=54$, $x=%s$ m. 3.0 m: the loss on PQ is forgotten; 4.8 m: PQ is included as well; 2.1 m: the two frictions are added.' % sf(x, 2),
    **figs(floor2, '3.0 m', None)))

# L10 中：有空氣阻力的下落
m, h, F = 0.50, 20, 0.40
v = math.sqrt(2 * (m * g - F) * h / m)
Q.append(mc(2, T,
    r'一個質量為 0.50 kg 的球由離地 20 m 處靜止落下，下落期間受到 0.40 N 的恆定空氣阻力。球到達地面時的速率是多少？' + G,
    r'A ball of mass 0.50 kg is released from rest at 20 m above the ground. During the fall it experiences a constant air resistance of 0.40 N. What is the speed of the ball when it reaches the ground? ' + GE,
    ms(v), [ms(math.sqrt(2 * g * h)), ms(math.sqrt(2 * (g - F) * h)), ms(math.sqrt((m * g - F) * h / m))], 'B',
    r'$\frac12mv^2=mgh-Fh=(0.50)(9.81)(20)-(0.40)(20)=%s$ J，$v=%s$ m s$^{-1}$。%s：沒有阻力；%s：把阻力 0.40 N 直接從 $g$ 減去（漏了除以質量）；%s：漏了 $\frac12$ 中的 2。' % (sf((m * g - F) * h), sf(v), sf(math.sqrt(2 * g * h)), sf(math.sqrt(2 * (g - F) * h)), sf(math.sqrt((m * g - F) * h / m))),
    r'$\frac12mv^2=mgh-Fh=(0.50)(9.81)(20)-(0.40)(20)=%s$ J, so $v=%s$ m s$^{-1}$. %s: no resistance; %s: 0.40 N subtracted from $g$ directly (not divided by the mass); %s: the factor 2 is lost.' % (sf((m * g - F) * h), sf(v), sf(math.sqrt(2 * g * h)), sf(math.sqrt(2 * (g - F) * h)), sf(math.sqrt((m * g - F) * h / m)))))

# L11 難：避險車道（上斜）
m, v, L = 1.0e4, 25, 50
h = L / 10
KE = 0.5 * m * v ** 2
PE = m * g * h
f = (KE - PE) / L
Q.append(mc(3, T,
    r'一輛質量為 $1.0\times10^{4}$ kg 的貨車剎車失靈，以 25 m s$^{-1}$ 駛入一條鋪滿碎石的避險車道。車道沿路面每 10 m 上升 1 m，貨車沿車道駛了 50 m 後停下。碎石對貨車的平均阻力是多少？' + G,
    r'The brakes of a lorry of mass $1.0\times10^{4}$ kg fail and it enters a gravel-filled escape ramp at 25 m s$^{-1}$. The ramp rises 1 m for every 10 m along the road. The lorry stops after travelling 50 m along the ramp. What is the average resistive force exerted by the gravel on the lorry? ' + GE,
    S(f) + ' N', [S(KE / L) + ' N', S((KE + PE) / L) + ' N', S((2 * KE - PE) / L) + ' N'], 'C',
    r'上升高度 $=50\div10=5.0$ m。動能 $=\frac12(1.0\times10^4)(25)^2=%s$ J，所得勢能 $=(1.0\times10^4)(9.81)(5.0)=%s$ J。克服碎石阻力的功 $=%s$ J，$f=%s\div50=%s$ N。$%s$：忘記勢能增加；$%s$：把勢能加上去；$%s$：動能漏了 $\frac12$。' % (sci(KE), sci(PE), sci(KE - PE), sci(KE - PE), sci(f), sci(KE / L), sci((KE + PE) / L), sci((2 * KE - PE) / L)),
    r'Height gained $=50\div10=5.0$ m. KE $=\frac12(1.0\times10^4)(25)^2=%s$ J, GPE gained $=(1.0\times10^4)(9.81)(5.0)=%s$ J. Work against the gravel $=%s$ J, so $f=%s\div50=%s$ N. $%s$: the gain in GPE is forgotten; $%s$: the GPE is added; $%s$: the $\frac12$ in KE is missing.' % (sci(KE), sci(PE), sci(KE - PE), sci(KE - PE), sci(f), sci(KE / L), sci((KE + PE) / L), sci((2 * KE - PE) / L))))

# L12 易：汽車勻速行駛（判斷題）
Q.append(mc(1, T,
    r'一輛汽車在水平路面上以恆速率行駛。下列哪些敘述正確？\\(1) 引擎的驅動力等於汽車所受的總阻力。\\(2) 作用於汽車的合力所作的功為零。\\(3) 驅動力所作的功最終轉為內能等其他形式的能量。',
    r'A car travels at constant speed on a level road. Which of the following statements are correct?\\(1) The driving force of the engine equals the total resistance on the car.\\(2) The work done by the net force on the car is zero.\\(3) The work done by the driving force eventually becomes internal energy and other forms of energy.',
    st('123'), [st('1'), st('12'), st('13')], 'D',
    r'勻速，合力為零，所以驅動力 $=$ 阻力，(1) 正確；合力為零，合力作的功為零（動能不變），(2) 正確；動能和勢能都不變，驅動力作的功全部用來克服阻力，變成內能及聲能等，(3) 正確。',
    r'At constant speed the net force is zero, so driving force $=$ resistance: (1) is correct. The net force is zero, so its work is zero (KE unchanged): (2) is correct. Neither KE nor PE changes, so all the work done by the driving force is used against resistance and becomes internal energy, sound, etc.: (3) is correct.'))

# L13 難：冰球經過 P、Q 兩點（逆向推算，免計質量）
vP, vQ, dPQ = 6.0, 4.0, 12
x = dPQ * vQ ** 2 / (vP ** 2 - vQ ** 2)
Q.append(mc(3, T,
    r'一個冰球在水平冰面上滑行，所受的摩擦力恆定。冰球經過 P 點時的速率為 6.0 m s$^{-1}$，再滑行 12 m 經過 Q 點時的速率為 4.0 m s$^{-1}$。冰球過了 Q 點後再滑行多遠才停下？',
    r'An ice puck slides on a horizontal ice surface and the friction on it is constant. It passes point P at 6.0 m s$^{-1}$ and, after sliding a further 12 m, passes point Q at 4.0 m s$^{-1}$. How much farther does the puck slide beyond Q before it stops?',
    u(x, 'm'), [u(dPQ * 4.0 / 2.0, 'm'), u(dPQ, 'm'), u(x + dPQ, 'm')], 'A',
    r'摩擦力恆定，損失的動能與滑行距離成正比，而動能 $\propto v^2$。P 至 Q：$v^2$ 由 36 減至 16，減少 20，用了 12 m；由 16 減至 0 需 $12\times\dfrac{16}{20}=%s$ m。24.0 m：誤以為速率隨距離均勻減少；12.0 m：以為每段距離相同；21.6 m：這是由 P 點起計的總距離。' % sf(x),
    r'With constant friction, the KE lost is proportional to the distance, and KE $\propto v^2$. P to Q: $v^2$ falls from 36 to 16, a drop of 20, over 12 m. Falling from 16 to 0 needs $12\times\dfrac{16}{20}=%s$ m. 24.0 m: wrongly assuming the speed drops uniformly with distance; 12.0 m: assuming equal distances; 21.6 m: this is the total distance from P.' % sf(x)))

# L14 易：質量不同、速率相同、摩擦力相同
Q.append(mc(1, T,
    r'木塊 X 和 Y 的質量分別為 $m$ 和 $2m$。兩者以相同的速率在同一水平面上開始滑行，所受的摩擦力大小相同。X 與 Y 停下前所滑行的距離之比是多少？',
    r'Blocks X and Y have masses $m$ and $2m$ respectively. They start to slide on the same horizontal surface at the same speed, and the frictions on them have the same magnitude. What is the ratio of the distance slid by X to that slid by Y before they stop?',
    '1 : 2', ['2 : 1', '1 : 4', '1 : 1'], 'B',
    r'$fs=\frac12mv^2$，$f$ 和 $v$ 相同，所以 $s\propto m$，$s_X:s_Y=1:2$。2 : 1：倒轉了；1 : 4：誤以為 $s\propto m^2$；1 : 1：忽略了質量（動能不同）。',
    r'$fs=\frac12mv^2$ with the same $f$ and $v$, so $s\propto m$ and $s_X:s_Y=1:2$. 2 : 1: inverted; 1 : 4: wrongly taking $s\propto m^2$; 1 : 1: the mass is ignored (the KEs differ).'))

# L15 中：過山車由 A 到 B（有初速）
m, hA, vA, hB, vB = 500, 30, 2.0, 12, 15
dPE = m * g * (hA - hB)
dKE = 0.5 * m * (vB ** 2 - vA ** 2)
loss = dPE - dKE
Q.append(mc(2, T,
    r'一架質量為 500 kg 的過山車以 2.0 m s$^{-1}$ 的速率經過離地 30 m 的 A 點，然後沿路軌駛到離地 12 m 的 B 點，在 B 點的速率為 15 m s$^{-1}$，如圖所示。由 A 到 B 期間，過山車損失了多少機械能？' + G,
    r'A roller-coaster car of mass 500 kg passes point A, 30 m above the ground, at 2.0 m s$^{-1}$. It then moves along the track to point B, 12 m above the ground, where its speed is 15 m s$^{-1}$, as shown. How much mechanical energy is lost by the car from A to B? ' + GE,
    S(loss) + ' J', [S(dPE - 0.5 * m * vB ** 2) + ' J', S(m * g * hB - dKE) + ' J', S(m * g * hA - dKE) + ' J'], 'C',
    r'損失的勢能 $=(500)(9.81)(30-12)=%s$ J；增加的動能 $=\frac12(500)(15^2-2.0^2)=%s$ J；損失的機械能 $=%s$ J。$%s$：忘記 A 點已有動能；$%s$：用了 B 的高度而非高度差；$%s$：用了 A 的高度而非高度差。' % (sf(dPE), sf(dKE), sci(loss), sci(dPE - 0.5 * m * vB ** 2), sci(m * g * hB - dKE), sci(m * g * hA - dKE)),
    r'GPE lost $=(500)(9.81)(30-12)=%s$ J; KE gained $=\frac12(500)(15^2-2.0^2)=%s$ J; mechanical energy lost $=%s$ J. $%s$: the KE at A is forgotten; $%s$: the height of B is used instead of the height difference; $%s$: the height of A is used instead of the height difference.' % (sf(dPE), sf(dKE), sci(loss), sci(dPE - 0.5 * m * vB ** 2), sci(m * g * hB - dKE), sci(m * g * hA - dKE)),
    **figs(track, [('A', 30), ('B', 12)], hlabs=['30 m', '12 m'], scale=0.11, xs=4.0)))

# L16 難：打樁機（下陷時仍有勢能轉換）
m, h, d = 200, 3.0, 0.15
F = m * g * (h + d) / d
Q.append(mc(3, T,
    r'打樁機把一個質量為 200 kg 的重錘提升至一枝樁柱頂部以上 3.0 m 處，然後由靜止釋放。重錘擊中樁柱後與樁柱一起移動，把樁柱打入地下 0.15 m 後停下。樁柱的質量可略去不計。地面對樁柱的平均阻力是多少？' + G,
    r'A pile driver raises a hammer of mass 200 kg to 3.0 m above the top of a pile and releases it from rest. After hitting the pile, the hammer moves together with the pile and drives it 0.15 m into the ground before stopping. The mass of the pile is negligible. What is the average resistive force of the ground on the pile? ' + GE,
    S(F) + ' N', [S(m * g * h / d) + ' N', S(m * g * (h - d) / d) + ' N', S(m * g) + ' N'], 'D',
    r'重錘由釋放至停下共下降 $3.0+0.15=3.15$ m，而開始和最後都靜止，所以 $F(0.15)=(200)(9.81)(3.15)$，$F=%s$ N。$%s$ N：忘記打入地下的 0.15 m 也損失勢能；$%s$ N：把 0.15 m 減去；$%s$ N：只是重錘的重量。' % (sci(F), sci(m * g * h / d), sci(m * g * (h - d) / d), sci(m * g)),
    r'From release to rest the hammer falls $3.0+0.15=3.15$ m, and it is at rest at both ends, so $F(0.15)=(200)(9.81)(3.15)$, $F=%s$ N. $%s$ N: the GPE lost during the 0.15 m penetration is forgotten; $%s$ N: 0.15 m is subtracted instead; $%s$ N: this is just the weight of the hammer.' % (sci(F), sci(m * g * h / d), sci(m * g * (h - d) / d), sci(m * g))))

# L17 中：逆向求所需拉力
m, L, h, f = 40, 5.0, 1.5, 60
F = (m * g * h + f * L) / L
Q.append(mc(2, T,
    r'一名工人用一條與斜台平行的繩，把一個質量為 40 kg 的箱子沿一個長 5.0 m、高 1.5 m 的粗糙斜台以恆速率拉上。箱子所受的摩擦力為 60 N。繩的拉力是多少？' + G,
    r'A worker uses a rope parallel to a ramp to pull a box of mass 40 kg at constant speed up a rough ramp 5.0 m long and 1.5 m high. The friction on the box is 60 N. What is the pulling force in the rope? ' + GE,
    u(F, 'N'), [u(m * g * h / L, 'N'), u(f, 'N'), u(m * g + f, 'N')], 'A',
    r'勻速，拉力作的功 $=$ 勢能增加 $+$ 克服摩擦的功：$F(5.0)=(40)(9.81)(1.5)+60(5.0)=%s$ J，$F=%s$ N。%s N：漏了摩擦；60 N：只有摩擦；%s N：把重量直接加上摩擦。' % (sf(F * L), sf(F), sf(m * g * h / L), sf(m * g + f)),
    r'At constant speed, work by the pull $=$ gain in GPE $+$ work against friction: $F(5.0)=(40)(9.81)(1.5)+60(5.0)=%s$ J, $F=%s$ N. %s N: friction is left out; 60 N: friction only; %s N: the weight is simply added to the friction.' % (sf(F * L), sf(F), sf(m * g * h / L), sf(m * g + f))))


# ---------------- loss SQ ----------------
# LSQ1 中：反彈實驗數據表
H1 = [0.50, 1.00, 1.50, 2.00]
H2 = [0.35, 0.70, 1.05, 1.40]
r = H2[0] / H1[0]
n = 1
while 2.00 * r ** n >= 0.20:
    n += 1
Q.append(sq(2, T,
    r'一名學生把一個網球由不同高度 $h_1$ 靜止釋放，量度它第一次反彈後升到的最高高度 $h_2$。結果記錄於表 1。空氣阻力可略去不計。',
    r'A student releases a tennis ball from rest at different heights $h_1$ and measures the maximum height $h_2$ it reaches after the first bounce. The results are recorded in Table 1. Air resistance is negligible.',
    [P(2, 3, r'利用表 1 的數據，求球每次撞地時損失了它原有機械能的百分之幾。',
       r'Using the data in Table 1, find the percentage of its original mechanical energy that the ball loses in each impact.',
       r'最高點的機械能 $=mgh$，保留的比例 $=\dfrac{mgh_2}{mgh_1}=\dfrac{0.35}{0.50}=0.70$ \quad 1M\\損失 $=30\%$（各組數據相同） \quad 1A',
       r'Mechanical energy at the top $=mgh$; fraction kept $=\dfrac{mgh_2}{mgh_1}=\dfrac{0.35}{0.50}=0.70$ \quad 1M\\Loss $=30\%$ (the same for every set) \quad 1A', '1M+1A'),
     P(2, 3, r'該學生說：「無論由多高釋放，球每次撞地損失的能量都相同。」利用表 1 評論這說法。',
       r'The student says, ‘The ball loses the same amount of energy in each impact, whatever the height of release.’ Comment on this statement using Table 1.',
       r'說法錯誤。\quad 1\\損失的能量 $=mg(h_1-h_2)$，$h_1-h_2$ 由 0.15 m 增至 0.60 m，即損失隨 $h_1$ 增加（與 $h_1$ 成正比，損失的是固定百分比）。\quad 1',
       r'The statement is wrong. \quad 1\\Energy lost $=mg(h_1-h_2)$; $h_1-h_2$ rises from 0.15 m to 0.60 m, so the loss increases with $h_1$ (it is proportional to $h_1$; a fixed percentage is lost). \quad 1', '1+1'),
     P(2, 3, r'球由 2.00 m 處靜止釋放，並不斷反彈。求球最少要反彈多少次後，反彈高度才首次低於 0.20 m。',
       r'The ball is released from rest at 2.00 m and keeps bouncing. Find the minimum number of bounces after which the rebound height first falls below 0.20 m.',
       r'第 $n$ 次反彈後高度 $=2.00\times0.70^n$ \quad 1M\\$2.00\times0.70^6=%s$ m，$2.00\times0.70^7=%s$ m，所以 %d 次 \quad 1A' % (sf(2 * r ** (n - 1)), sf(2 * r ** n), n),
       r'Height after the $n$th bounce $=2.00\times0.70^n$ \quad 1M\\$2.00\times0.70^6=%s$ m, $2.00\times0.70^7=%s$ m, so %d bounces \quad 1A' % (sf(2 * r ** (n - 1)), sf(2 * r ** n), n), '1M+1A'),
     P(1, 2, r'球撞地時損失的機械能變成了甚麼形式的能量？',
       r'Into what forms of energy is the mechanical energy lost in the impact converted?',
       r'球和地面的內能（溫度上升）及聲能 \quad 1',
       r'Internal energy of the ball and the ground (temperature rise) and sound energy \quad 1', '1')],
    **tablefig([(r'$h_1$ / m', ['%.2f' % x for x in H1]), (r'$h_2$ / m', ['%.2f' % x for x in H2])],
               [(r'$h_1$ / m', ['%.2f' % x for x in H1]), (r'$h_2$ / m', ['%.2f' % x for x in H2])], cw=1.5, hw=1.8),
    cap_zh='表 1', cap_en='Table 1'))

# LSQ2 中：滑板場
m, hP, vQ = 55, 4.0, 8.4
PE = m * g * hP
KE = 0.5 * m * vQ ** 2
loss = PE - KE
hR = (KE - loss) / (m * g)
Q.append(sq(2, T,
    r'一名滑板手（連滑板總質量 55 kg）在滑板場斜道上的 P 點由靜止滑下。P 比最低點 Q 高 4.0 m，滑板手經過 Q 點時的速率為 8.4 m s$^{-1}$，然後沿另一邊的斜道向上滑，在 R 點瞬時靜止，如圖 1 所示。滑板手沒有用腳撐地。' + G,
    r'A skateboarder (total mass with the skateboard 55 kg) starts from rest at point P on a ramp in a skate park. P is 4.0 m above the lowest point Q. The skateboarder passes Q at 8.4 m s$^{-1}$, then moves up the ramp on the other side and comes to rest momentarily at R, as shown in Figure 1. The skateboarder does not push with the feet. ' + GE,
    [P(2, 3, r'求由 P 到 Q 期間損失的機械能。', r'Find the mechanical energy lost from P to Q.',
       r'損失 $=mgh-\frac12mv^2=(55)(9.81)(4.0)-\frac12(55)(8.4)^2$ \quad 1M\\$=%s-%s=%s$ J \quad 1A' % (sf(PE), sf(KE), sf(loss)),
       r'Loss $=mgh-\frac12mv^2=(55)(9.81)(4.0)-\frac12(55)(8.4)^2$ \quad 1M\\$=%s-%s=%s$ J \quad 1A' % (sf(PE), sf(KE), sf(loss)), '1M+1A'),
     P(2, 3, r'假設由 Q 到 R 期間損失的機械能與 (a) 的答案相同，求 R 比 Q 高多少。',
       r'Assume that the mechanical energy lost from Q to R is the same as the answer to (a). Find the height of R above Q.',
       r'$mgh_R=%s-%s=%s$ J \quad 1M\\$h_R=\dfrac{%s}{(55)(9.81)}=%s$ m \quad 1A' % (sf(KE), sf(loss), sf(KE - loss), sf(KE - loss), sf(hR)),
       r'$mgh_R=%s-%s=%s$ J \quad 1M\\$h_R=\dfrac{%s}{(55)(9.81)}=%s$ m \quad 1A' % (sf(KE), sf(loss), sf(KE - loss), sf(KE - loss), sf(hR)), '1M+1A'),
     P(1, 2, r'滑板手由 R 滑回 P 那一邊。解釋為何他不可能再到達 P 點（不用腳撐地）。',
       r'The skateboarder slides back from R towards P. Explain why he cannot reach P again (without pushing with his feet).',
       r'每次移動都要克服摩擦／空氣阻力，機械能不斷減少，所以總機械能小於在 P 點時的 $mgh_P$，不能升到同一高度。\quad 1',
       r'He does work against friction/air resistance all the time, so his mechanical energy keeps decreasing and is less than $mgh_P$; he cannot rise to the same height. \quad 1', '1')],
    **figs(track, [('P', 4.0), ('Q', 0.0), ('R', hR)], hlabs=['4.0 m', '', '$h_R$'], scale=0.55, xs=2.6),
    cap_zh='圖 1', cap_en='Figure 1'))

# LSQ3 易：v–t 線圖求摩擦力
m, v0, t0 = 4.0, 3.0, 1.5
s_ = 0.5 * v0 * t0
KE = 0.5 * m * v0 ** 2
f = KE / s_
Q.append(sq(1, T,
    r'一個質量為 4.0 kg 的箱子被推一下後，在粗糙水平地面上滑行至停下。圖 1 顯示箱子放手後的速度–時間線圖。',
    r'A box of mass 4.0 kg is given a push and then slides on rough horizontal ground until it stops. Figure 1 shows the velocity–time graph of the box after it is released.',
    [P(1, 2, r'利用圖 1 求箱子滑行的距離。', r'Use Figure 1 to find the distance slid by the box.',
       r'距離 $=$ 線下面積 $=\frac12(3.0)(1.5)=%s$ m \quad 1A' % sf(s_),
       r'Distance $=$ area under the graph $=\frac12(3.0)(1.5)=%s$ m \quad 1A' % sf(s_), '1A'),
     P(1, 2, r'求箱子損失的動能。', r'Find the kinetic energy lost by the box.',
       r'$\frac12(4.0)(3.0)^2=%s$ J \quad 1A' % sf(KE, 2), r'$\frac12(4.0)(3.0)^2=%s$ J \quad 1A' % sf(KE, 2), '1A'),
     P(2, 3, r'利用能量的概念，求地面對箱子的摩擦力。', r'Using the idea of energy, find the friction acting on the box by the ground.',
       r'$f\times%s=%s$ \quad 1M\\$f=%s$ N \quad 1A' % (sf(s_), sf(KE, 2), sf(f, 2)),
       r'$f\times%s=%s$ \quad 1M\\$f=%s$ N \quad 1A' % (sf(s_), sf(KE, 2), sf(f, 2)), '1M+1A'),
     P(1, 2, r'利用圖 1 的斜率及牛頓第二定律驗證 (c) 的答案。', r'Verify the answer to (c) using the slope of Figure 1 and Newton’s second law.',
       r'$a=\dfrac{3.0}{1.5}=2.0$ m s$^{-2}$，$f=ma=(4.0)(2.0)=8.0$ N，與 (c) 相同 \quad 1',
       r'$a=\dfrac{3.0}{1.5}=2.0$ m s$^{-2}$, $f=ma=(4.0)(2.0)=8.0$ N, the same as in (c) \quad 1', '1')],
    **gfig(2.0, 3.5, 0.25, 0.5, VT, (r'速度 $v$ / m s$^{-1}$', r'velocity $v$ / m s$^{-1}$'), [(0, 3.0), (1.5, 0)], s=0.6, xlab_every=2),
    cap_zh='圖 1', cap_en='Figure 1'))

# LSQ4 中：沿粗糙斜面推上箱子
m, F, L, h, f = 2.5, 30, 1.6, 0.80, 6.0
WF = F * L
PE = m * g * h
Wf = f * L
KE = WF - PE - Wf
v = math.sqrt(2 * KE / m)
Q.append(sq(2, T,
    r'一個質量為 2.5 kg 的箱子原本靜止在一個粗糙斜面的底部。一個與斜面平行、大小為 30 N 的恆力把箱子沿斜面推上 1.6 m，期間箱子升高了 0.80 m，所受的摩擦力恆為 6.0 N，如圖 1 所示。' + G,
    r'A box of mass 2.5 kg is initially at rest at the bottom of a rough incline. A constant force of 30 N parallel to the incline pushes the box 1.6 m up the incline, during which the box rises 0.80 m. The friction on the box is constant at 6.0 N, as shown in Figure 1. ' + GE,
    [P(1, 2, r'求推力所作的功。', r'Find the work done by the pushing force.',
       r'$W=30\times1.6=%s$ J \quad 1A' % sf(WF, 2), r'$W=30\times1.6=%s$ J \quad 1A' % sf(WF, 2), '1A'),
     P(1, 2, r'求箱子增加的重力勢能。', r'Find the gain in gravitational potential energy of the box.',
       r'$(2.5)(9.81)(0.80)=%s$ J \quad 1A' % sf(PE), r'$(2.5)(9.81)(0.80)=%s$ J \quad 1A' % sf(PE), '1A'),
     P(3, 4, r'求箱子被推了 1.6 m 時的速率。', r'Find the speed of the box when it has been pushed 1.6 m.',
       r'克服摩擦的功 $=6.0\times1.6=%s$ J \quad 1M\\動能 $=%s-%s-%s=%s$ J \quad 1M\\$v=\sqrt{\dfrac{2(%s)}{2.5}}=%s$ m s$^{-1}$ \quad 1A' % (sf(Wf, 2), sf(WF, 2), sf(PE), sf(Wf, 2), sf(KE), sf(KE), sf(v)),
       r'Work against friction $=6.0\times1.6=%s$ J \quad 1M\\KE $=%s-%s-%s=%s$ J \quad 1M\\$v=\sqrt{\dfrac{2(%s)}{2.5}}=%s$ m s$^{-1}$ \quad 1A' % (sf(Wf, 2), sf(WF, 2), sf(PE), sf(Wf, 2), sf(KE), sf(KE), sf(v)), '1M+1M+1A')],
    **figs(incline, 4.0, 2.0, slab='1.6 m', hlab='0.80 m', obj='box', farrow='30 N'),
    cap_zh='圖 1', cap_en='Figure 1'))

# LSQ5 難：連接體（小車＋懸掛砝碼）
M, mh, h, f = 1.0, 0.20, 0.80, 0.50
PE = mh * g * h
Wf = f * h
KEt = PE - Wf
v = math.sqrt(2 * KEt / (M + mh))
KEc = 0.5 * M * v ** 2
x = KEc / f
Q.append(sq(3, T,
    r'一架質量為 1.0 kg 的小車放在水平實驗檯上，一條輕繩繞過檯邊的光滑滑輪，連着一個質量為 0.20 kg 的砝碼。砝碼離地 0.80 m，整個系統由靜止釋放，如圖 1 所示。小車所受的摩擦力恆為 0.50 N。實驗檯足夠長。' + G,
    r'A trolley of mass 1.0 kg is placed on a horizontal bench. A light string passes over a smooth pulley at the edge of the bench and is attached to a mass of 0.20 kg. The mass is 0.80 m above the floor, and the system is released from rest, as shown in Figure 1. The friction on the trolley is constant at 0.50 N. The bench is long enough. ' + GE,
    [P(1, 2, r'求砝碼落到地面時所損失的重力勢能。', r'Find the loss in gravitational potential energy of the mass when it reaches the floor.',
       r'$(0.20)(9.81)(0.80)=%s$ J \quad 1A' % sf(PE), r'$(0.20)(9.81)(0.80)=%s$ J \quad 1A' % sf(PE), '1A'),
     P(2, 3, r'求砝碼剛到達地面時的速率。', r'Find the speed of the mass just before it reaches the floor.',
       r'$%s-(0.50)(0.80)=\frac12(1.0+0.20)v^2$ \quad 1M\\$v=%s$ m s$^{-1}$ \quad 1A' % (sf(PE), sf(v)),
       r'$%s-(0.50)(0.80)=\frac12(1.0+0.20)v^2$ \quad 1M\\$v=%s$ m s$^{-1}$ \quad 1A' % (sf(PE), sf(v)), '1M+1A'),
     P(2, 3, r'砝碼着地後停下，繩變鬆。求小車其後再滑行多遠才停下。', r'The mass stops when it lands and the string becomes slack. Find how much farther the trolley slides before it stops.',
       r'小車的動能 $=\frac12(1.0)(%s)^2=%s$ J \quad 1M\\距離 $=\dfrac{%s}{0.50}=%s$ m \quad 1A' % (sf(v), sf(KEc), sf(KEc), sf(x)),
       r'KE of trolley $=\frac12(1.0)(%s)^2=%s$ J \quad 1M\\Distance $=\dfrac{%s}{0.50}=%s$ m \quad 1A' % (sf(v), sf(KEc), sf(KEc), sf(x)), '1M+1A'),
     P(1, 2, r'有學生在 (b) 中寫「$mgh=\frac12mv^2$，$v=\sqrt{2gh}$」。指出他犯的兩個錯誤。', r'In (b), a student writes ‘$mgh=\frac12mv^2$, $v=\sqrt{2gh}$’. Point out the two mistakes.',
       r'忽略了摩擦所作的功；忽略了小車也有動能（應用總質量 1.2 kg）\quad 1',
       r'The work done against friction is ignored; the KE of the trolley is ignored (the total mass 1.2 kg should be used) \quad 1', '1')],
    **figs(bench, '0.20 kg', '1.0 kg', '0.80 m'),
    cap_zh='圖 1', cap_en='Figure 1'))

# LSQ6 中：水上樂園滑梯
m, h, v, F = 50, 8.0, 11, 450
PE = m * g * h
KE = 0.5 * m * v ** 2
loss = PE - KE
x = KE / F
Q.append(sq(2, T,
    r'一名質量為 50 kg 的遊客在水上樂園的滑梯頂 A 由靜止滑下。A 比滑梯底部 B 高 8.0 m，遊客到達 B 時的速率為 11 m s$^{-1}$，然後進入一條水平的水道，水對他的平均阻力為 450 N，如圖 1 所示。' + G,
    r'A visitor of mass 50 kg starts from rest at the top A of a water slide in a water park. A is 8.0 m above the bottom B of the slide. The visitor reaches B at 11 m s$^{-1}$ and then enters a horizontal water channel, where the average resistance of the water on him is 450 N, as shown in Figure 1. ' + GE,
    [P(2, 3, r'求遊客在滑梯上損失的機械能。', r'Find the mechanical energy lost by the visitor on the slide.',
       r'$(50)(9.81)(8.0)-\frac12(50)(11)^2$ \quad 1M\\$=%s-%s=%s$ J \quad 1A' % (sf(PE), sf(KE), sf(loss)),
       r'$(50)(9.81)(8.0)-\frac12(50)(11)^2$ \quad 1M\\$=%s-%s=%s$ J \quad 1A' % (sf(PE), sf(KE), sf(loss)), '1M+1A'),
     P(2, 3, r'求遊客在水道中移動多遠後停下。', r'Find how far the visitor moves in the water channel before he stops.',
       r'$450x=%s$ \quad 1M\\$x=%s$ m \quad 1A' % (sf(KE), sf(x)), r'$450x=%s$ \quad 1M\\$x=%s$ m \quad 1A' % (sf(KE), sf(x)), '1M+1A'),
     P(2, 3, r'若滑梯改得較長、較彎，但 A 的高度不變，而滑梯表面的情況相同，預測遊客到達 B 時的速率會怎樣改變。解釋你的答案。',
       r'Suppose the slide is made longer and more winding, with the height of A unchanged and the same surface. Predict how the speed of the visitor at B will change. Explain your answer.',
       r'速率會減少。\quad 1\\損失的勢能不變，但滑行路程較長，克服摩擦的功較多，轉為動能的部分較少。\quad 1',
       r'The speed will decrease. \quad 1\\The GPE lost is the same, but the path is longer, so more work is done against friction and less energy becomes KE. \quad 1', '1+1')],
    **figs(waterslide, '8.0 m'),
    cap_zh='圖 1', cap_en='Figure 1'))

# LSQ7 易：拉行李箱勻速前進
v, t, f = 1.2, 50, 20
d = v * t
Q.append(sq(1, T,
    r'一名學生拉着一個有輪的行李箱，沿水平路面以 1.2 m s$^{-1}$ 的恆速率走了 50 s。行李箱所受的總阻力恆為 20 N，拉力是水平的。',
    r'A student pulls a wheeled suitcase along a level path at a constant speed of 1.2 m s$^{-1}$ for 50 s. The total resistance on the suitcase is constant at 20 N, and the pull is horizontal.',
    [P(1, 2, r'求行李箱移動的距離。', r'Find the distance moved by the suitcase.',
       r'$1.2\times50=%s$ m \quad 1A' % sf(d, 2), r'$1.2\times50=%s$ m \quad 1A' % sf(d, 2), '1A'),
     P(1, 2, r'求學生在這段時間內克服阻力所作的功。', r'Find the work done by the student against the resistance during this time.',
       r'拉力 $=$ 阻力 $=20$ N，$W=20\times%s=%s$ J \quad 1A' % (sf(d, 2), sf(20 * d, 2)),
       r'Pull $=$ resistance $=20$ N, $W=20\times%s=%s$ J \quad 1A' % (sf(d, 2), sf(20 * d, 2)), '1A'),
     P(1, 2, r'學生對行李箱作了功，但行李箱的動能沒有增加。解釋原因。', r'The student does work on the suitcase, but its kinetic energy does not increase. Explain why.',
       r'合力為零（拉力 $=$ 阻力），學生作的功全部用來克服阻力，轉為內能（及聲能），所以動能不變。\quad 1',
       r'The net force is zero (pull $=$ resistance); all the work done by the student is used against resistance and becomes internal energy (and sound), so the KE is unchanged. \quad 1', '1'),
     P(1, 2, r'若學生改以 2.4 m s$^{-1}$ 的恆速率把行李箱拉過相同距離，而阻力不變，他克服阻力所作的功會怎樣？',
       r'If the student instead pulls the suitcase over the same distance at a constant 2.4 m s$^{-1}$ with the same resistance, what happens to the work done against the resistance?',
       r'不變（仍為 %s J），因為功 $=$ 力 $\times$ 距離，與速率無關。\quad 1' % sf(20 * d, 2),
       r'Unchanged (still %s J), since work $=$ force $\times$ distance, independent of the speed. \quad 1' % sf(20 * d, 2), '1')]))

# LSQ8 中：KE–s 線圖（兩種表面）
m = 2.0
f1 = (40 - 28) / 4
f2 = 28 / 4
v4 = math.sqrt(2 * 28 / m)
x = 40 / f1
Q.append(sq(2, T,
    r'一個質量為 2.0 kg 的冰球在水平面上滑行。由 $s=0$ 至 $s=4.0$ m 是表面 X，之後是表面 Y。圖 1 顯示冰球的動能 KE 隨滑行距離 $s$ 的變化。',
    r'A puck of mass 2.0 kg slides on a horizontal surface. From $s=0$ to $s=4.0$ m it is on surface X, and after that it is on surface Y. Figure 1 shows the variation of the kinetic energy KE of the puck with the distance $s$ it has slid.',
    [P(2, 3, r'求冰球在表面 X 和表面 Y 上所受的摩擦力。', r'Find the friction on the puck on surface X and on surface Y.',
       r'摩擦力 $=$ 線的斜率（大小）\quad 1M\\X：$\dfrac{40-28}{4.0}=%s$ N；Y：$\dfrac{28}{4.0}=%s$ N \quad 1A' % (sf(f1, 2), sf(f2, 2)),
       r'Friction $=$ magnitude of the slope \quad 1M\\X: $\dfrac{40-28}{4.0}=%s$ N; Y: $\dfrac{28}{4.0}=%s$ N \quad 1A' % (sf(f1, 2), sf(f2, 2)), '1M+1A'),
     P(1, 2, r'求冰球在 $s=4.0$ m 時的速率。', r'Find the speed of the puck at $s=4.0$ m.',
       r'$\frac12(2.0)v^2=28$，$v=%s$ m s$^{-1}$ \quad 1A' % sf(v4), r'$\frac12(2.0)v^2=28$, $v=%s$ m s$^{-1}$ \quad 1A' % sf(v4), '1A'),
     P(2, 3, r'若整段路面都是表面 X，冰球會在哪裏停下？在圖 1 上畫出相應的線，並寫出答案。', r'If the whole path were surface X, where would the puck stop? Draw the corresponding line on Figure 1 and state the answer.',
       r'由 (4.0, 28) 以相同斜率延長至 KE $=0$ \quad 1\\$s=\dfrac{40}{3.0}=%s$ m \quad 1A' % sf(x),
       r'Extend the line from (4.0, 28) with the same slope to KE $=0$ \quad 1\\$s=\dfrac{40}{3.0}=%s$ m \quad 1A' % sf(x), '1+1A')],
    **gfig(14, 45, 1, 5, (r'$s$ / m', r'$s$ / m'), (r'KE / J', r'KE / J'), [(0, 40), (4, 28), (8, 0)], s=0.45, xlab_every=2, ylab_every=1),
    cap_zh='圖 1', cap_en='Figure 1'))

# LSQ9 難：有空氣阻力的上拋及回落
m, u0, H = 0.15, 12, 6.5
KE0 = 0.5 * m * u0 ** 2
PE = m * g * H
lossu = KE0 - PE
F = lossu / H
KEb = PE - lossu
vb = math.sqrt(2 * KEb / m)
Q.append(sq(3, T,
    r'一個質量為 0.15 kg 的球由地面以 12 m s$^{-1}$ 的速率豎直向上拋出，最高升到離地 6.5 m。假設空氣阻力的平均值在上升和下降時相同。' + G,
    r'A ball of mass 0.15 kg is thrown vertically upwards from the ground at 12 m s$^{-1}$ and rises to a maximum height of 6.5 m. Assume that the average air resistance is the same during the upward and downward journeys. ' + GE,
    [P(2, 3, r'求球上升期間損失的機械能。', r'Find the mechanical energy lost by the ball as it rises.',
       r'$\frac12(0.15)(12)^2-(0.15)(9.81)(6.5)$ \quad 1M\\$=%s-%s=%s$ J \quad 1A' % (sf(KE0), sf(PE), sf(lossu)),
       r'$\frac12(0.15)(12)^2-(0.15)(9.81)(6.5)$ \quad 1M\\$=%s-%s=%s$ J \quad 1A' % (sf(KE0), sf(PE), sf(lossu)), '1M+1A'),
     P(1, 2, r'求平均空氣阻力。', r'Find the average air resistance.',
       r'$F=\dfrac{%s}{6.5}=%s$ N \quad 1A' % (sf(lossu), sf(F)), r'$F=\dfrac{%s}{6.5}=%s$ N \quad 1A' % (sf(lossu), sf(F)), '1A'),
     P(2, 3, r'求球落回地面時的速率。', r'Find the speed of the ball when it falls back to the ground.',
       r'$\frac12mv^2=%s-%s=%s$ J \quad 1M\\$v=%s$ m s$^{-1}$ \quad 1A' % (sf(PE), sf(lossu), sf(KEb), sf(vb)),
       r'$\frac12mv^2=%s-%s=%s$ J \quad 1M\\$v=%s$ m s$^{-1}$ \quad 1A' % (sf(PE), sf(lossu), sf(KEb), sf(vb)), '1M+1A'),
     P(1, 2, r'不用計算，解釋為何球落回地面時的速率一定小於 12 m s$^{-1}$。', r'Without calculation, explain why the speed of the ball when it returns to the ground must be less than 12 m s$^{-1}$.',
       r'整個來回球都要克服空氣阻力作功，回到相同高度時勢能相同，所以動能（速率）一定比拋出時小。\quad 1',
       r'Work is done against air resistance during the whole trip; at the same height the PE is the same, so the KE (speed) must be smaller than at the start. \quad 1', '1')]))

# LSQ10 中：貨車勻速落斜，剎車碟發熱（用 A3 的比熱容）
m, v, h, eta, md, c = 1.2e4, 15, 30, 0.60, 40, 450
E = m * g * h
dT = eta * E / (md * c)
Q.append(sq(2, T,
    r'一輛質量為 $1.2\times10^{4}$ kg 的貨車用剎車令自己沿一條長斜路以 15 m s$^{-1}$ 的恆速率駛下，期間下降了 30 m 的豎直高度。假設損失的機械能有 60% 變成剎車碟的內能。剎車碟的總質量為 40 kg，比熱容為 450 J kg$^{-1}$ $^\circ$C$^{-1}$。' + G,
    r'A lorry of mass $1.2\times10^{4}$ kg uses its brakes to travel down a long slope at a constant speed of 15 m s$^{-1}$, dropping through a vertical height of 30 m. Assume that 60% of the mechanical energy lost becomes internal energy of the brake discs. The brake discs have a total mass of 40 kg and a specific heat capacity of 450 J kg$^{-1}$ $^\circ$C$^{-1}$. ' + GE,
    [P(2, 3, r'描述貨車駛下斜路期間的能量轉換，並說明為何它的動能不變。', r'Describe the energy conversion as the lorry travels down the slope, and state why its kinetic energy does not change.',
       r'重力勢能轉為內能（剎車、輪胎、空氣等）及聲能 \quad 1\\速率不變，所以動能不變 \quad 1',
       r'GPE is converted into internal energy (brakes, tyres, air, etc.) and sound \quad 1\\The speed is constant, so the KE is unchanged \quad 1', '1+1'),
     P(1, 2, r'求貨車損失的機械能。', r'Find the mechanical energy lost by the lorry.',
       r'$(1.2\times10^4)(9.81)(30)=%s$ J \quad 1A' % sci(E), r'$(1.2\times10^4)(9.81)(30)=%s$ J \quad 1A' % sci(E), '1A'),
     P(2, 3, r'若剎車碟沒有散失熱量，求剎車碟的溫度上升。', r'If no heat is lost from the brake discs, find their rise in temperature.',
       r'$0.60\times%s=(40)(450)\Delta T$ \quad 1M\\$\Delta T=%s$ $^\circ$C \quad 1A' % (sci(E), sf(dT)),
       r'$0.60\times%s=(40)(450)\Delta T$ \quad 1M\\$\Delta T=%s$ $^\circ$C \quad 1A' % (sci(E), sf(dT)), '1M+1A')]))

# ---------------- loss S ----------------
K0, K1, d = 250, 175, 5.0
f = (K0 - K1) / d
Q.append(s(1, T, 3, 4,
    r'一架雪橇在水平雪地上滑行，滑行 5.0 m 期間動能由 250 J 減至 175 J。求雪地對雪橇的摩擦力；若摩擦力不變，求雪橇再滑行多遠才停下。',
    r'A sledge slides on horizontal snow. Over 5.0 m its kinetic energy decreases from 250 J to 175 J. Find the friction on the sledge. If the friction stays constant, find how much farther the sledge slides before it stops.',
    r'$f=\dfrac{250-175}{5.0}=%s$ N \quad 1M+1A\\距離 $=\dfrac{175}{%s}=%s$ m \quad 1A' % (sf(f, 2), sf(f, 2), sf(K1 / f)),
    r'$f=\dfrac{250-175}{5.0}=%s$ N \quad 1M+1A\\Distance $=\dfrac{175}{%s}=%s$ m \quad 1A' % (sf(f, 2), sf(f, 2), sf(K1 / f))))

m, h = 8.0, 3.0
Q.append(s(1, T, 2, 3,
    r'一個質量為 8.0 kg 的包裹沿一條粗糙滑槽以恆速率滑下，期間下降了 3.0 m 的豎直高度。求有多少能量因摩擦轉為內能。' + G,
    r'A parcel of mass 8.0 kg slides down a rough chute at constant speed, dropping through a vertical height of 3.0 m. Find the energy converted into internal energy by friction. ' + GE,
    r'動能不變，損失的勢能全部轉為內能 \quad 1M\\$(8.0)(9.81)(3.0)=%s$ J \quad 1A' % sf(m * g * h),
    r'The KE is unchanged, so all the GPE lost becomes internal energy \quad 1M\\$(8.0)(9.81)(3.0)=%s$ J \quad 1A' % sf(m * g * h)))

h0 = 1.8
h3 = h0 * 0.7 ** 3
Q.append(s(2, T, 2, 3,
    r'一個球由 1.8 m 高處靜止落下。每次撞地時，球都損失撞地前機械能的 30%。不計空氣阻力，求球第三次反彈後所升到的最高高度。',
    r'A ball is dropped from rest at a height of 1.8 m. Each time it hits the ground, it loses 30% of the mechanical energy it has just before the impact. Neglecting air resistance, find the maximum height reached after the third bounce.',
    r'每次反彈高度變為原來的 0.70 倍 \quad 1M\\$h=1.8\times0.70^3=%s$ m \quad 1A' % sf(h3),
    r'Each bounce the height becomes 0.70 times \quad 1M\\$h=1.8\times0.70^3=%s$ m \quad 1A' % sf(h3)))

m, v1, v2, d = 1500, 20, 15, 250
F = 0.5 * m * (v1 ** 2 - v2 ** 2) / d
Q.append(s(2, T, 2, 3,
    r'一輛質量為 1500 kg 的汽車在水平路上行駛，司機把引擎關掉（不剎車），汽車滑行 250 m 期間速率由 20 m s$^{-1}$ 減至 15 m s$^{-1}$。求汽車所受的平均阻力。',
    r'A car of mass 1500 kg travels on a level road. The driver switches off the engine (without braking) and the car coasts 250 m, during which its speed falls from 20 m s$^{-1}$ to 15 m s$^{-1}$. Find the average resistive force on the car.',
    r'損失的動能 $=\frac12(1500)(20^2-15^2)=%s$ J \quad 1M\\$F=\dfrac{%s}{250}=%s$ N \quad 1A' % (sf(F * d), sf(F * d), sf(F)),
    r'KE lost $=\frac12(1500)(20^2-15^2)=%s$ J \quad 1M\\$F=\dfrac{%s}{250}=%s$ N \quad 1A' % (sf(F * d), sf(F * d), sf(F))))

f, d, m = 2.0, 45, 3.0
v = math.sqrt(2 * f * d / m)
Q.append(s(1, T, 2, 3,
    r'一塊質量為 3.0 kg 的石塊在水平冰面上滑行 45 m 後停下，所受的摩擦力恆為 2.0 N。求石塊開始滑行時的速率。',
    r'A stone of mass 3.0 kg slides 45 m on a horizontal ice surface before it stops. The friction on it is constant at 2.0 N. Find the initial speed of the stone.',
    r'$\frac12(3.0)v^2=2.0\times45=90$ J \quad 1M\\$v=%s$ m s$^{-1}$ \quad 1A' % sf(v),
    r'$\frac12(3.0)v^2=2.0\times45=90$ J \quad 1M\\$v=%s$ m s$^{-1}$ \quad 1A' % sf(v)))

m, h, L = 2.0, 0.90, 3.0
f = m * g * h / L
Fup = 2 * f
Q.append(s(3, T, 3, 4,
    r'一個質量為 2.0 kg 的木塊被推一下後，沿一塊長 3.0 m、一端比另一端高 0.90 m 的粗糙木板以恆速率滑下。現要用一個與木板平行的力，把木塊沿木板以恆速率推上。假設摩擦力的大小不變，求所需的推力。' + G,
    r'A block of mass 2.0 kg, after a small push, slides down a rough plank at constant speed. The plank is 3.0 m long and one end is 0.90 m higher than the other. A force parallel to the plank is now used to push the block up the plank at constant speed. Assuming the friction has the same magnitude, find the pushing force needed.' + ' ' + GE,
    r'滑下時勻速：$f\times3.0=(2.0)(9.81)(0.90)$，$f=%s$ N \quad 1M\\推上時：$F(3.0)=mgh+f(3.0)$ \quad 1M\\$F=%s$ N \quad 1A' % (sf(f), sf(Fup)),
    r'Sliding down at constant speed: $f\times3.0=(2.0)(9.81)(0.90)$, $f=%s$ N \quad 1M\\Pushing up: $F(3.0)=mgh+f(3.0)$ \quad 1M\\$F=%s$ N \quad 1A' % (sf(f), sf(Fup))))

v1, d1, d2 = 54, 18, 30
v2 = v1 * math.sqrt(d2 / d1)
Q.append(s(2, T, 2, 3,
    r'一輛汽車以 54 km h$^{-1}$ 行駛時，剎車後在 18 m 內停下。若剎車力不變，要在 30 m 內停下，汽車開始剎車時的最高速率是多少 km h$^{-1}$？',
    r'A car travelling at 54 km h$^{-1}$ stops within 18 m after braking. With the same braking force, what is the maximum speed, in km h$^{-1}$, at which the car can start braking and still stop within 30 m?',
    r'$Fd=\frac12mv^2$，所以 $v\propto\sqrt{d}$ \quad 1M\\$v=54\sqrt{\dfrac{30}{18}}=%s$ km h$^{-1}$ \quad 1A' % sf(v2),
    r'$Fd=\frac12mv^2$, so $v\propto\sqrt{d}$ \quad 1M\\$v=54\sqrt{\dfrac{30}{18}}=%s$ km h$^{-1}$ \quad 1A' % sf(v2)))


# =====================================================================
# 功率（power）：MC 17、SQ 10、S 7
# =====================================================================
T = 'power'

# P1 易：功率的意義
Q.append(mc(1, T,
    r'一部機器的輸出功率為 500 W。這表示',
    r'The output power of a machine is 500 W. This means that',
    ('機器每秒輸出 500 J 的能量。', 'the machine gives out 500 J of energy every second.'),
    [('機器每秒施出 500 N 的力。', 'the machine exerts a force of 500 N every second.'),
     ('機器總共只能輸出 500 J 的能量。', 'the machine can give out only 500 J of energy in total.'),
     ('機器每移動 1 m 輸出 500 J 的能量。', 'the machine gives out 500 J of energy for every metre it moves.')], 'A',
    r'功率是作功（或能量轉換）的速率，1 W $=1$ J s$^{-1}$，所以 500 W 即每秒輸出 500 J。功率不是力，也與總能量或距離無關。',
    r'Power is the rate of doing work (or converting energy): 1 W $=1$ J s$^{-1}$, so 500 W means 500 J every second. Power is not a force, and it is not the total energy or energy per metre.'))

# P2 易：攀石
m, h, t = 60, 12, 120
P_ = m * g * h / t
Q.append(mc(1, T,
    r'一名質量為 60 kg 的攀石者在 2.0 分鐘內沿一幅豎直石牆向上攀爬了 12 m。他克服重力作功的平均功率是多少？' + G,
    r'A rock climber of mass 60 kg climbs 12 m up a vertical rock wall in 2.0 minutes. What is his average power in doing work against gravity? ' + GE,
    u(P_, 'W'), [u(m * g * h, 'W'), u(m * h / t, 'W'), u(m * g * h / 2, 'W')], 'C',
    r'$P=\dfrac{mgh}{t}=\dfrac{(60)(9.81)(12)}{120}=%s$ W。%s W：沒有除以時間；%s W：漏了 $g$；%s W：時間沒有轉為秒。' % (sf(P_), sf(m * g * h), sf(m * h / t), sf(m * g * h / 2)),
    r'$P=\dfrac{mgh}{t}=\dfrac{(60)(9.81)(12)}{120}=%s$ W. %s W: not divided by the time; %s W: $g$ is missing; %s W: the time is not changed to seconds.' % (sf(P_), sf(m * g * h), sf(m * h / t), sf(m * g * h / 2))))

# P3 中：km/h 換算
R, vk = 700, 90
v = vk / 3.6
Q.append(mc(2, T,
    r'一輛汽車在水平公路上以 90 km h$^{-1}$ 的恆速率行駛，所受的總阻力為 700 N。引擎的輸出功率是多少？',
    r'A car travels at a constant speed of 90 km h$^{-1}$ on a level highway. The total resistance on it is 700 N. What is the output power of the engine?',
    kW(R * v), [kW(R * vk), kW(R * vk * 3.6), kW(R * v / 2)], 'B',
    r'勻速，驅動力 $=$ 阻力 $=700$ N；$v=90\div3.6=25$ m s$^{-1}$；$P=Fv=700\times25=%s$ W。%s：速率沒有轉為 m s$^{-1}$；%s：誤把速率乘以 3.6；%s：多除了 2。' % (sf(R * v), kW(R * vk), kW(R * vk * 3.6), kW(R * v / 2)),
    r'At constant speed, driving force $=$ resistance $=700$ N; $v=90\div3.6=25$ m s$^{-1}$; $P=Fv=700\times25=%s$ W. %s: the speed is not changed to m s$^{-1}$; %s: the speed is wrongly multiplied by 3.6; %s: wrongly divided by 2.' % (sf(R * v), kW(R * vk), kW(R * vk * 3.6), kW(R * v / 2))))

# P4 中：阻力 ∝ v²，功率 ∝ v³
P1, v1, v2 = 120, 6.0, 9.0
k = (v2 / v1)
Q.append(mc(2, T,
    r'一名單車手在水平路面上以恆速率前進，所受的阻力只有空氣阻力，而空氣阻力與速率的平方成正比。單車手以 6.0 m s$^{-1}$ 前進時的輸出功率為 120 W。若他改以 9.0 m s$^{-1}$ 的恆速率前進，所需的輸出功率是多少？',
    r'A cyclist moves at constant speed on a level road. The only resistance is air resistance, which is proportional to the square of the speed. At 6.0 m s$^{-1}$ the output power of the cyclist is 120 W. What output power is needed for him to move at a constant 9.0 m s$^{-1}$?',
    u(P1 * k ** 3, 'W'), [u(P1 * k, 'W'), u(P1 * k ** 2, 'W'), u(P1 * k ** 4, 'W')], 'D',
    r'勻速：$F=R\propto v^2$，$P=Fv\propto v^3$。$P=120\times(\frac{9.0}{6.0})^3=%s$ W。180 W：誤以為 $P\propto v$；270 W：只計阻力的增加，漏了 $P=Fv$ 中的 $v$；608 W：多乘了一次。' % sf(P1 * k ** 3),
    r'At constant speed $F=R\propto v^2$, so $P=Fv\propto v^3$. $P=120\times(\frac{9.0}{6.0})^3=%s$ W. 180 W: wrongly $P\propto v$; 270 W: only the increase in resistance is counted, the $v$ in $P=Fv$ is missed; 608 W: one extra factor.' % sf(P1 * k ** 3)))

# P5 中：輸送帶
n, m, h = 30, 12, 4.0
P_ = n * m * g * h / 60
Q.append(mc(2, T,
    r'一條傾斜的輸送帶每分鐘把 30 個箱子由地面送上 4.0 m 高的平台，每個箱子的質量為 12 kg。箱子在輸送帶上以恆速率移動。輸送帶增加箱子重力勢能的功率是多少？' + G,
    r'An inclined conveyor belt carries 30 boxes per minute from the ground up to a platform 4.0 m high. Each box has a mass of 12 kg, and the boxes move at constant speed on the belt. At what rate does the belt increase the gravitational potential energy of the boxes? ' + GE,
    u(P_, 'W'), [u(m * g * h / 60, 'W'), u(n * m * g * h, 'W'), u(n * m * h / 60, 'W')], 'A',
    r'每分鐘增加的勢能 $=30(12)(9.81)(4.0)=%s$ J，$P=%s\div60=%s$ W。%s W：只計一個箱子；%s W：沒有除以 60 s；%s W：漏了 $g$。' % (sf(n * m * g * h), sf(n * m * g * h), sf(P_), sf(m * g * h / 60), sf(n * m * g * h), sf(n * m * h / 60)),
    r'GPE gained per minute $=30(12)(9.81)(4.0)=%s$ J, so $P=%s\div60=%s$ W. %s W: one box only; %s W: not divided by 60 s; %s W: $g$ is missing.' % (sf(n * m * g * h), sf(n * m * g * h), sf(P_), sf(m * g * h / 60), sf(n * m * g * h), sf(n * m * h / 60))))

# P6 中：恆定功率由斜路駛上平路（判斷題）
Q.append(mc(2, T,
    r'一輛汽車的引擎以恆定的輸出功率工作。汽車先以恆速率駛上一條斜路，然後駛到一段水平路面。假設汽車所受的阻力在兩段路上相同。下列哪些敘述正確？\\(1) 在斜路上的驅動力大於阻力。\\(2) 汽車剛駛上平路時會加速。\\(3) 汽車在平路上的最高速率大於在斜路上的速率。',
    r'The engine of a car works at a constant output power. The car first moves up a slope at constant speed and then reaches a level road. Assume that the resistance on the car is the same on both parts of the road. Which of the following statements are correct?\\(1) On the slope, the driving force is greater than the resistance.\\(2) The car accelerates just after it reaches the level road.\\(3) The maximum speed of the car on the level road is greater than its speed on the slope.',
    st('123'), [st('12'), st('13'), st('3')], 'C',
    r'斜路上勻速：驅動力 $=$ 阻力 $+$ 重量沿斜路的分量，所以大於阻力，(1) 正確。剛到平路時速率未變，$F=P/v$ 不變，仍大於阻力，所以加速，(2) 正確。平路最高速率 $=P/R$，大於斜路上的 $P/(R+mg\sin\theta)$，(3) 正確。',
    r'On the slope at constant speed: driving force $=$ resistance $+$ component of weight along the slope, so it is larger than the resistance: (1) correct. Just after reaching the level road the speed is unchanged, so $F=P/v$ is unchanged and still exceeds the resistance; the car accelerates: (2) correct. Maximum speed on the level $=P/R$, greater than $P/(R+mg\sin\theta)$ on the slope: (3) correct.'))

# P7 中：噴泉
rate, h = 2.0, 5.0
P_ = rate * g * h
Q.append(mc(2, T,
    r'一個噴泉的噴嘴每秒把 2.0 kg 的水豎直向上噴出，水柱升到噴嘴以上 5.0 m。不計空氣阻力，水泵在噴嘴處給予水動能的最低功率是多少？' + G,
    r'The nozzle of a fountain shoots 2.0 kg of water vertically upwards every second, and the water rises to 5.0 m above the nozzle. Neglecting air resistance, what is the minimum power with which the pump gives kinetic energy to the water at the nozzle? ' + GE,
    u(P_, 'W'), [u(P_ / 2, 'W'), u(2 * P_, 'W'), u(rate * h, 'W')], 'B',
    r'水離開噴嘴時的動能全部轉為最高點的勢能：每秒動能 $=mgh=(2.0)(9.81)(5.0)=%s$ J，所以功率 $=%s$ W。%s W：多除了 2；%s W：把動能和勢能重複計算；10.0 W：漏了 $g$。' % (sf(P_), sf(P_), sf(P_ / 2), sf(2 * P_)),
    r'The KE of the water leaving the nozzle all becomes GPE at the top: KE per second $=mgh=(2.0)(9.81)(5.0)=%s$ J, so the power $=%s$ W. %s W: wrongly halved; %s W: KE and PE counted twice; 10.0 W: $g$ is missing.' % (sf(P_), sf(P_), sf(P_ / 2), sf(2 * P_))))

# P8 難：瞬時功率與平均功率
m, v, t = 60, 10, 4.0
a = v / t
F = m * a
Pi = F * v
Q.append(mc(3, T,
    r'一名質量為 60 kg 的短跑運動員由靜止起跑，在 4.0 s 內以勻加速度加速至 10 m s$^{-1}$。不計阻力，在 $t=4.0$ s 那一刻，他推動自己前進的瞬時功率是多少？',
    r'A sprinter of mass 60 kg starts from rest and accelerates uniformly to 10 m s$^{-1}$ in 4.0 s. Neglecting resistance, what is the instantaneous power with which he drives himself forward at the instant $t=4.0$ s?',
    u(Pi, 'W'), [u(Pi / 2, 'W'), u(2 * Pi, 'W'), u(F, 'W')], 'D',
    r'$a=\dfrac{10}{4.0}=2.5$ m s$^{-2}$，$F=ma=150$ N，瞬時功率 $P=Fv=150\times10=%s$ W。%s W：這是 4.0 s 內的平均功率（$\frac12mv^2/t$）；%s W：用了 $mv^2/t$；150 W：只計了力。' % (sf(Pi), sf(Pi / 2), sf(2 * Pi)),
    r'$a=\dfrac{10}{4.0}=2.5$ m s$^{-2}$, $F=ma=150$ N, instantaneous power $P=Fv=150\times10=%s$ W. %s W: this is the average power over 4.0 s ($\frac12mv^2/t$); %s W: $mv^2/t$ used; 150 W: only the force.' % (sf(Pi), sf(Pi / 2), sf(2 * Pi))))

# P9 中：拖拉機拉拖卡上斜路
m, Pm, f = 300, 2000, 400
Fd = m * g * 0.2 + f
v = Pm / Fd
Q.append(mc(2, T,
    r'一部輸出功率為 2.0 kW 的電動絞車用一條與斜路平行的鋼纜，把一架質量為 300 kg 的手推車沿斜路勻速拉上。斜路沿路面每 5 m 上升 1 m，手推車所受的摩擦力為 400 N。手推車上升時的速率是多少？' + G,
    r'An electric winch of output power 2.0 kW uses a cable parallel to a slope to pull a cart of mass 300 kg up the slope at constant speed. The slope rises 1 m for every 5 m along it, and the friction on the cart is 400 N. What is the speed of the cart? ' + GE,
    ms(v), [ms(Pm / (m * g * 0.2)), ms(Pm / (m * g + f)), ms(Pm / f)], 'C',
    r'鋼纜拉力 $=mg\times\dfrac15+f=(300)(9.81)(0.2)+400=%s$ N，$v=\dfrac{P}{F}=\dfrac{2000}{%s}=%s$ m s$^{-1}$。%s：漏了摩擦；%s：用了整個重量；%s：漏了重量的分量。' % (sf(Fd), sf(Fd), sf(v), sf(Pm / (m * g * 0.2)), sf(Pm / (m * g + f)), sf(Pm / f)),
    r'Tension $=mg\times\dfrac15+f=(300)(9.81)(0.2)+400=%s$ N, $v=\dfrac{P}{F}=\dfrac{2000}{%s}=%s$ m s$^{-1}$. %s: friction left out; %s: the whole weight used; %s: the weight component left out.' % (sf(Fd), sf(Fd), sf(v), sf(Pm / (m * g * 0.2)), sf(Pm / (m * g + f)), sf(Pm / f))))

# P10 易：走樓梯與跑樓梯
Q.append(mc(1, T,
    r'一名學生先步行上一條樓梯，再用較短的時間跑上同一條樓梯。跑上樓梯時，下列哪一個物理量較大？',
    r'A student first walks up a flight of stairs and then runs up the same stairs in a shorter time. Which of the following quantities is larger when he runs up?',
    ('他克服重力作功的功率', 'His power in doing work against gravity'),
    [('他克服重力所作的功', 'The work he does against gravity'),
     ('他增加的重力勢能', 'The gain in his gravitational potential energy'),
     ('他的重量', 'His weight')], 'B',
    r'兩次上升的高度和重量都相同，所以作的功和增加的勢能相同。跑上樓梯所需時間較短，$P=W/t$ 較大。',
    r'The height and his weight are the same both times, so the work done and the gain in PE are the same. Running takes less time, so $P=W/t$ is larger.'))

# P11 易：勻速推箱時內能產生的速率
f, v = 80, 0.50
Q.append(mc(1, T,
    r'一名工人用水平力推一個箱子，使它在粗糙水平地面上以 0.50 m s$^{-1}$ 的恆速率前進，地面對箱子的摩擦力為 80 N。摩擦產生內能的速率是多少？',
    r'A worker pushes a box with a horizontal force so that it moves at a constant speed of 0.50 m s$^{-1}$ on rough horizontal ground. The friction on the box from the ground is 80 N. At what rate is internal energy produced by friction?',
    u(f * v, 'W', 2), [u(f / v, 'W', 2), u(f, 'W', 2), u(0.5 * f * v, 'W', 2)], 'A',
    r'勻速，推力作的功全部變成內能。速率 $=Fv=80\times0.50=40$ W。160 W：誤用 $F/v$；80 W：只是力的數值；20 W：誤加了 $\frac12$。',
    r'At constant speed, all the work done by the push becomes internal energy. Rate $=Fv=80\times0.50=40$ W. 160 W: $F/v$ used; 80 W: just the force; 20 W: a wrong factor $\frac12$.'))

# P12 難：流線型設計（阻力減半），P 不變求最高速率
v0 = 40
v1 = v0 * 2 ** (1 / 3)
Q.append(mc(3, T,
    r'一輛跑車以最大輸出功率在水平路面上行駛，最高速率為 40 m s$^{-1}$。跑車所受的阻力 $R=kv^2$，其中 $k$ 是常數。工程師改良車身的設計，令 $k$ 減至原來的一半，而最大輸出功率不變。跑車新的最高速率是多少？',
    r'A sports car runs on a level road at its maximum output power and its top speed is 40 m s$^{-1}$. The resistance on the car is $R=kv^2$, where $k$ is a constant. Engineers improve the body design so that $k$ is halved, while the maximum output power is unchanged. What is the new top speed of the car?',
    ms(v1), [ms(2 * v0, 2), ms(v0 * math.sqrt(2)), ms(v0 * 2 ** 0.25)], 'B',
    r'最高速率時 $F=R$，$P=Rv=kv^3$。$P$ 不變：$kv_0^3=\frac12kv^3$，$v=40\times\sqrt[3]{2}=%s$ m s$^{-1}$。80：誤以為 $v\propto1/k$；%s：誤以為 $P=kv^2$；%s：開錯了方。' % (sf(v1), sf(v0 * math.sqrt(2)), sf(v0 * 2 ** 0.25)),
    r'At top speed $F=R$, so $P=Rv=kv^3$. With $P$ unchanged: $kv_0^3=\frac12kv^3$, $v=40\times\sqrt[3]{2}=%s$ m s$^{-1}$. 80: wrongly $v\propto1/k$; %s: wrongly $P=kv^2$; %s: the wrong root.' % (sf(v1), sf(v0 * math.sqrt(2)), sf(v0 * 2 ** 0.25))))

# P13 中：逆向求升降機質量
Pm, v, f = 12000, 1.5, 1000
m = (Pm / v - f) / g
Q.append(mc(2, T,
    r'一部升降機的電動機以 12 kW 的輸出功率，把升降機廂（連乘客）以 1.5 m s$^{-1}$ 的恆速率吊起。升降機廂所受的摩擦力為 1000 N。升降機廂連乘客的總質量是多少？' + G,
    r'The motor of a lift, working at an output power of 12 kW, raises the lift car (with passengers) at a constant speed of 1.5 m s$^{-1}$. The friction on the lift car is 1000 N. What is the total mass of the lift car and the passengers? ' + GE,
    u(m, 'kg'), [u(Pm / v / g, 'kg'), u((Pm / v + f) / g, 'kg'), u((Pm * v - f) / g, 'kg')], 'D',
    r'拉力 $=\dfrac{P}{v}=\dfrac{12000}{1.5}=8000$ N。勻速：$8000=mg+1000$，$m=\dfrac{7000}{9.81}=%s$ kg。%s kg：忘記摩擦；%s kg：把摩擦加錯方向；%s kg：誤用 $Pv$。' % (sf(m), sf(Pm / v / g), sf((Pm / v + f) / g), sf((Pm * v - f) / g)),
    r'Tension $=\dfrac{P}{v}=\dfrac{12000}{1.5}=8000$ N. At constant speed: $8000=mg+1000$, $m=\dfrac{7000}{9.81}=%s$ kg. %s kg: friction forgotten; %s kg: friction taken in the wrong direction; %s kg: $Pv$ used wrongly.' % (sf(m), sf(Pm / v / g), sf((Pm / v + f) / g), sf((Pm * v - f) / g))))

# P14 難：升降機運行時哪一刻功率最大（v–t 圖概念）
Q.append(mc(3, T,
    r'一部升降機由靜止開始向上加速，然後以恆速率上升，最後減速至停下。升降機的速度–時間線圖如下所示。不計摩擦，鋼纜拉力作功的功率在哪一刻最大？',
    r'A lift starts from rest and accelerates upwards, then rises at constant speed, and finally decelerates to rest. The velocity–time graph of the lift is shown below. Neglecting friction, at which instant is the power of the tension in the cable the greatest?',
    ('加速階段剛結束前的一刻（$t$ 略小於 2 s）', 'Just before the end of the acceleration stage ($t$ slightly less than 2 s)'),
    [('加速階段剛開始的一刻（$t=0$）', 'At the start of the acceleration stage ($t=0$)'),
     ('恆速階段中的任何一刻', 'At any instant during the constant-speed stage'),
     ('減速階段剛開始的一刻（$t$ 略大於 8 s）', 'Just after the start of the deceleration stage ($t$ slightly more than 8 s)')], 'A',
    r'$P=Tv$。加速時 $T=m(g+a)>mg$；恆速時 $T=mg$；減速時 $T=m(g-a)<mg$。加速階段結束前一刻 $T$ 最大，而 $v$ 已達最大值，所以 $Tv$ 最大。$t=0$ 時 $v=0$，功率為零。',
    r'$P=Tv$. While accelerating $T=m(g+a)>mg$; at constant speed $T=mg$; while decelerating $T=m(g-a)<mg$. Just before the end of acceleration, $T$ is the largest and $v$ has reached its maximum, so $Tv$ is the largest. At $t=0$, $v=0$ and the power is zero.',
    **gfig(10, 2.5, 1, 0.5, VT, (r'速度 $v$ / m s$^{-1}$', r'velocity $v$ / m s$^{-1}$'), [(0, 0), (2, 2.0), (8, 2.0), (10, 0)], s=0.5, ylab_every=1)))

# P15 中：吊機效率（逆向求速率）
eta, Pin, m = 0.60, 5000, 900
v = eta * Pin / (m * g)
Q.append(mc(2, T,
    r'一部吊機的電動機輸入功率為 5.0 kW，效率為 60%，用來把一件質量為 900 kg 的貨物以恆速率吊起。貨物上升的速率是多少？' + G,
    r'The motor of a crane has an input power of 5.0 kW and an efficiency of 60%. It raises a load of mass 900 kg at constant speed. What is the speed of the load? ' + GE,
    ms(v), [ms(Pin / (m * g)), ms(Pin / (eta * m * g)), ms(eta * Pin / m)], 'C',
    r'有用輸出功率 $=0.60\times5000=3000$ W，$v=\dfrac{3000}{(900)(9.81)}=%s$ m s$^{-1}$。%s：沒有考慮效率；%s：把效率除錯了；%s：漏了 $g$。' % (sf(v), sf(Pin / (m * g)), sf(Pin / (eta * m * g)), sf(eta * Pin / m)),
    r'Useful output power $=0.60\times5000=3000$ W, $v=\dfrac{3000}{(900)(9.81)}=%s$ m s$^{-1}$. %s: efficiency ignored; %s: divided by the efficiency instead; %s: $g$ missing.' % (sf(v), sf(Pin / (m * g)), sf(Pin / (eta * m * g)), sf(eta * Pin / m))))

# P16 易：功率的單位
Q.append(mc(1, T,
    r'下列哪一項的單位與功率的單位相同？（$F$：力，$s$：位移，$v$：速度，$t$：時間）',
    r'Which of the following has the same unit as power? ($F$: force, $s$: displacement, $v$: velocity, $t$: time)',
    r'$Fv$', [r'$Fs$', r'$\dfrac{F}{v}$', r'$Ft$'], 'D',
    r'$P=\dfrac{W}{t}=\dfrac{Fs}{t}=Fv$，單位為 N m s$^{-1}=$ J s$^{-1}=$ W。$Fs$ 是功（J）；$F/v$ 和 $Ft$ 都不是功率。',
    r'$P=\dfrac{W}{t}=\dfrac{Fs}{t}=Fv$, with unit N m s$^{-1}=$ J s$^{-1}=$ W. $Fs$ is work (J); $F/v$ and $Ft$ are not power.'))

# P17 中：恆定功率吊重物（判斷題）
Q.append(mc(2, T,
    r'一部電動機以恆定的輸出功率 $P$ 把貨物勻速吊起。不計摩擦，下列哪些敘述正確？\\(1) 若貨物的質量加倍，上升速率會減半。\\(2) 把貨物吊高 $h$ 所需的時間與貨物的質量無關。\\(3) 把貨物吊高 $h$ 所作的功與上升速率無關。',
    r'A motor with a constant output power $P$ raises loads at constant speed. Neglecting friction, which of the following statements are correct?\\(1) If the mass of the load is doubled, the speed of rise is halved.\\(2) The time needed to raise a load through a height $h$ is independent of the mass of the load.\\(3) The work done in raising a load through a height $h$ is independent of the speed of rise.',
    st('13'), [st('12'), st('23'), st('123')], 'B',
    r'$P=mgv$，$P$ 不變時 $v\propto\dfrac1m$，(1) 正確。$t=\dfrac{mgh}{P}\propto m$，(2) 錯誤。功 $=mgh$，與速率無關，(3) 正確。',
    r'$P=mgv$; with $P$ fixed, $v\propto\dfrac1m$: (1) correct. $t=\dfrac{mgh}{P}\propto m$: (2) wrong. Work $=mgh$, independent of the speed: (3) correct.'))


# ---------------- power SQ ----------------
# PSQ1 中：升降機 v–t 線圖
m = 800
a = 1.0
T0 = m * g
P0 = T0 * 2.0
T1 = m * (g + a)
P1 = T1 * 2.0
H = 0.5 * 2 * 2 + 2.0 * 8 + 0.5 * 2 * 2
Pav = m * g * H / 12
Q.append(sq(2, T,
    r'一部升降機廂（連乘客）的總質量為 800 kg，由地面由靜止開始上升。圖 1 顯示升降機廂的速度–時間線圖。不計摩擦及鋼纜的質量。' + G,
    r'A lift car (with passengers) of total mass 800 kg rises from rest at the ground floor. Figure 1 shows the velocity–time graph of the lift car. Neglect friction and the mass of the cable. ' + GE,
    [P(2, 3, r'求鋼纜在升降機廂以恆速率上升期間的拉力及其功率。', r'Find the tension in the cable and its power while the lift car rises at constant speed.',
       r'$T=mg=(800)(9.81)=%s$ N \quad 1M\\$P=Tv=%s\times2.0=%s$ W \quad 1A' % (sf(T0), sf(T0), sf(P0)),
       r'$T=mg=(800)(9.81)=%s$ N \quad 1M\\$P=Tv=%s\times2.0=%s$ W \quad 1A' % (sf(T0), sf(T0), sf(P0)), '1M+1A'),
     P(2, 3, r'求鋼纜拉力在整個行程中的最大功率。', r'Find the maximum power of the tension in the cable during the whole journey.',
       r'加速時 $a=\dfrac{2.0}{2.0}=1.0$ m s$^{-2}$，$T=m(g+a)=%s$ N \quad 1M\\最大功率在 $t=2.0$ s：$P=%s\times2.0=%s$ W \quad 1A' % (sf(T1), sf(T1), sf(P1)),
       r'While accelerating $a=\dfrac{2.0}{2.0}=1.0$ m s$^{-2}$, $T=m(g+a)=%s$ N \quad 1M\\Maximum power at $t=2.0$ s: $P=%s\times2.0=%s$ W \quad 1A' % (sf(T1), sf(T1), sf(P1)), '1M+1A'),
     P(1, 2, r'利用圖 1 求升降機廂上升的總高度。', r'Use Figure 1 to find the total height risen by the lift car.',
       r'面積 $=\frac12(2)(2.0)+(8)(2.0)+\frac12(2)(2.0)=%s$ m \quad 1A' % sf(H, 2),
       r'Area $=\frac12(2)(2.0)+(8)(2.0)+\frac12(2)(2.0)=%s$ m \quad 1A' % sf(H, 2), '1A'),
     P(1, 2, r'求這 12 s 內升降機廂重力勢能增加的平均速率。', r'Find the average rate of increase of the GPE of the lift car over these 12 s.',
       r'$\dfrac{(800)(9.81)(%s)}{12}=%s$ W \quad 1A' % (sf(H, 2), sf(Pav)),
       r'$\dfrac{(800)(9.81)(%s)}{12}=%s$ W \quad 1A' % (sf(H, 2), sf(Pav)), '1A')],
    **gfig(12, 2.5, 1, 0.5, VT, (r'速度 $v$ / m s$^{-1}$', r'velocity $v$ / m s$^{-1}$'), [(0, 0), (2, 2.0), (10, 2.0), (12, 0)], s=0.5, xlab_every=2),
    cap_zh='圖 1', cap_en='Figure 1'))

# PSQ2 易：量度自己跑樓梯的功率
m, n, hs, t = 52, 20, 0.16, 4.0
H = n * hs
W = m * g * H
Q.append(sq(1, T,
    r'一名學生想估算自己跑上樓梯時的輸出功率。表 1 是她記錄的數據。' + G,
    r'A student wants to estimate her output power when running up a flight of stairs. Table 1 shows the data she recorded. ' + GE,
    [P(2, 3, r'描述她應如何量度樓梯的豎直高度及所需的時間。', r'Describe how she should measure the vertical height of the stairs and the time taken.',
       r'用米尺量度一級樓梯的高度，乘以級數（或直接量度總豎直高度）\quad 1\\請同學用停表量度由起跑至到達頂部的時間，重複數次取平均值 \quad 1',
       r'Measure the height of one step with a metre rule and multiply by the number of steps (or measure the total vertical height) \quad 1\\A classmate times her with a stopwatch from the start to the top; repeat and take the average \quad 1', '1+1'),
     P(1, 2, r'求她克服重力所作的功。', r'Find the work she does against gravity.',
       r'$h=20\times0.16=%s$ m，$W=(52)(9.81)(%s)=%s$ J \quad 1A' % (sf(H, 2), sf(H, 2), sf(W)),
       r'$h=20\times0.16=%s$ m, $W=(52)(9.81)(%s)=%s$ J \quad 1A' % (sf(H, 2), sf(H, 2), sf(W)), '1A'),
     P(1, 2, r'求她的平均輸出功率。', r'Find her average output power.',
       r'$P=\dfrac{%s}{4.0}=%s$ W \quad 1A' % (sf(W), sf(W / t)), r'$P=\dfrac{%s}{4.0}=%s$ W \quad 1A' % (sf(W), sf(W / t)), '1A'),
     P(1, 2, r'解釋為何她肌肉實際的輸出功率比 (c) 的答案大。', r'Explain why the actual power output of her muscles is greater than the answer to (c).',
       r'她的身體亦獲得動能、擺動手腳，並有能量轉為內能（肌肉效率不是 100%），這些都沒有計算在內。\quad 1',
       r'Her body also gains KE and she swings her arms and legs, and some energy becomes internal energy (muscles are not 100% efficient); these are not included. \quad 1', '1')],
    **tablefig([('學生的質量', ['52 kg']), ('樓梯級數', ['20']), ('每級高度', ['0.16 m']), ('所需時間', ['4.0 s'])],
               [('mass of student', ['52 kg']), ('number of steps', ['20']), ('height of each step', ['0.16 m']), ('time taken', ['4.0 s'])], cw=1.8, hw=3.6),
    cap_zh='表 1', cap_en='Table 1'))

# PSQ3 難：恆定功率，斜路與平路
m, Pm, R = 1200, 30e3, 1000
vL = Pm / R
Fs = R + m * g / 20
vS = Pm / Fs
a0 = (Pm / vS - R) / m
Q.append(sq(3, T,
    r'一輛質量為 1200 kg 的汽車的引擎以 30 kW 的恆定輸出功率工作。汽車所受的阻力恆為 1000 N。圖 1 顯示汽車駛上一條斜路，斜路沿路面每 20 m 上升 1 m（不按比例）。' + G,
    r'The engine of a car of mass 1200 kg works at a constant output power of 30 kW. The resistance on the car is constant at 1000 N. Figure 1 shows the car moving up a slope that rises 1 m for every 20 m along the road (not to scale). ' + GE,
    [P(1, 2, r'求汽車在水平路面上的最高速率。', r'Find the top speed of the car on a level road.',
       r'$v=\dfrac{P}{R}=\dfrac{30\,000}{1000}=%s$ m s$^{-1}$ \quad 1A' % sf(vL, 2),
       r'$v=\dfrac{P}{R}=\dfrac{30\,000}{1000}=%s$ m s$^{-1}$ \quad 1A' % sf(vL, 2), '1A'),
     P(2, 3, r'求汽車駛上該斜路的最高恆定速率。', r'Find the maximum constant speed of the car up the slope.',
       r'驅動力 $=1000+(1200)(9.81)\times\dfrac{1}{20}=%s$ N \quad 1M\\$v=\dfrac{30\,000}{%s}=%s$ m s$^{-1}$ \quad 1A' % (sf(Fs), sf(Fs), sf(vS)),
       r'Driving force $=1000+(1200)(9.81)\times\dfrac{1}{20}=%s$ N \quad 1M\\$v=\dfrac{30\,000}{%s}=%s$ m s$^{-1}$ \quad 1A' % (sf(Fs), sf(Fs), sf(vS)), '1M+1A'),
     P(2, 3, r'汽車以 (b) 的速率到達斜路頂，然後駛上水平路面，輸出功率不變。求汽車剛駛上水平路面時的加速度。',
       r'The car reaches the top of the slope at the speed in (b) and then moves onto a level road with the same output power. Find the acceleration of the car just after it reaches the level road.',
       r'驅動力仍為 $\dfrac{30\,000}{%s}=%s$ N \quad 1M\\$a=\dfrac{%s-1000}{1200}=%s$ m s$^{-2}$ \quad 1A' % (sf(vS), sf(Fs), sf(Fs), sf(a0)),
       r'The driving force is still $\dfrac{30\,000}{%s}=%s$ N \quad 1M\\$a=\dfrac{%s-1000}{1200}=%s$ m s$^{-2}$ \quad 1A' % (sf(vS), sf(Fs), sf(Fs), sf(a0)), '1M+1A'),
     P(1, 2, r'描述汽車其後在水平路面上的運動。', r'Describe the subsequent motion of the car on the level road.',
       r'速率增加，驅動力 $P/v$ 減小，所以加速度逐漸減小，直至速率達 %s m s$^{-1}$ 後保持恆速。\quad 1' % sf(vL, 2),
       r'As the speed increases, the driving force $P/v$ decreases, so the acceleration decreases until the speed reaches %s m s$^{-1}$; then the speed stays constant. \quad 1' % sf(vL, 2), '1')],
    **figs(rampcar, '20 m', '1 m'),
    cap_zh='圖 1', cap_en='Figure 1'))

# PSQ4 中：風力發電機（P ∝ v³）
rho, A, v = 1.2, 50, 8.0
mr = rho * A * v
Pk = 0.5 * mr * v ** 2
P12 = Pk * (12 / 8) ** 3
Q.append(sq(3, T,
    r'風以 $v=8.0$ m s$^{-1}$ 的速率吹向一部風力發電機，扇葉掃過的面積為 50 m$^2$，如圖 1 所示。空氣的密度為 1.2 kg m$^{-3}$。每秒穿過扇葉面積的空氣，可視為一段長 $v\times1$ s、截面積 50 m$^2$ 的空氣柱。',
    r'Wind blows at a speed $v=8.0$ m s$^{-1}$ towards a wind turbine. The area swept by its blades is 50 m$^2$, as shown in Figure 1. The density of air is 1.2 kg m$^{-3}$. The air passing through the swept area each second can be treated as a column of air of length $v\times1$ s and cross-sectional area 50 m$^2$.',
    [P(1, 2, r'求每秒穿過扇葉面積的空氣質量。', r'Find the mass of air passing through the swept area each second.',
       r'$m=\rho Av=(1.2)(50)(8.0)=%s$ kg \quad 1A' % sf(mr), r'$m=\rho Av=(1.2)(50)(8.0)=%s$ kg \quad 1A' % sf(mr), '1A'),
     P(2, 3, r'求這些空氣每秒帶來的動能，即風的功率。', r'Find the kinetic energy brought by this air each second, i.e. the power of the wind.',
       r'$\frac12(%s)(8.0)^2$ \quad 1M\\$=%s$ W \quad 1A' % (sf(mr), sci(Pk)), r'$\frac12(%s)(8.0)^2$ \quad 1M\\$=%s$ W \quad 1A' % (sf(mr), sci(Pk)), '1M+1A'),
     P(2, 3, r'證明風的功率與 $v^3$ 成正比，並求風速增至 12 m s$^{-1}$ 時風的功率。', r'Show that the power of the wind is proportional to $v^3$, and find the power of the wind when the wind speed rises to 12 m s$^{-1}$.',
       r'$P=\frac12(\rho Av)v^2=\frac12\rho Av^3\propto v^3$（$\rho$、$A$ 不變）\quad 1\\$P=\frac12(1.2)(50)(12)^3=%s$ W（或 $%s\times(\frac{12}{8.0})^3$）\quad 1A' % (sci(P12), sci(Pk)),
       r'$P=\frac12(\rho Av)v^2=\frac12\rho Av^3\propto v^3$ ($\rho$ and $A$ constant) \quad 1\\$P=\frac12(1.2)(50)(12)^3=%s$ W (or $%s\times(\frac{12}{8.0})^3$) \quad 1A' % (sci(P12), sci(Pk)), '1+1A'),
     P(1, 2, r'發電機只能把風功率的 40% 轉為電能。求風速為 12 m s$^{-1}$ 時的輸出功率。', r'The turbine converts only 40% of the power of the wind into electrical energy. Find its output power when the wind speed is 12 m s$^{-1}$.',
       r'$0.40\times%s=%s$ W \quad 1A' % (sci(P12), sci(0.4 * P12)), r'$0.40\times%s=%s$ W \quad 1A' % (sci(P12), sci(0.4 * P12)), '1A')],
    **figs(turbine),
    cap_zh='圖 1', cap_en='Figure 1'))

# PSQ5 易：馬拉車
F, v, t = 600, 2.5, 600
Q.append(sq(1, T,
    r'一匹馬用水平的力拉動一架馬車，使馬車在水平路面上以 2.5 m s$^{-1}$ 的恆速率前進，拉力為 600 N。',
    r'A horse pulls a cart with a horizontal force so that the cart moves at a constant speed of 2.5 m s$^{-1}$ on a level road. The pulling force is 600 N.',
    [P(1, 2, r'求馬的輸出功率。', r'Find the output power of the horse.',
       r'$P=Fv=600\times2.5=%s$ W \quad 1A' % sf(F * v, 2), r'$P=Fv=600\times2.5=%s$ W \quad 1A' % sf(F * v, 2), '1A'),
     P(1, 2, r'求馬在 10 分鐘內所作的功。', r'Find the work done by the horse in 10 minutes.',
       r'$W=Pt=%s\times600=%s$ J \quad 1A' % (sf(F * v, 2), sci(F * v * t, 2)), r'$W=Pt=%s\times600=%s$ J \quad 1A' % (sf(F * v, 2), sci(F * v * t, 2)), '1A'),
     P(2, 3, r'馬車所受的總阻力是多少？解釋你的答案。', r'What is the total resistance on the cart? Explain your answer.',
       r'600 N \quad 1A\\馬車以恆速率前進，合力為零，所以阻力等於拉力。\quad 1',
       r'600 N \quad 1A\\The cart moves at constant speed, so the net force is zero and the resistance equals the pull. \quad 1', '1A+1')]))

# PSQ6 中：三輛汽車的最高速率（數據表）
cars = [('X', 60, 40), ('Y', 90, 45), ('Z', 45, 36)]
Rs = [p * 1000 / v for _, p, v in cars]
R30 = Rs[0] * (30 / 40) ** 2
P30 = R30 * 30
Q.append(sq(2, T,
    r'表 1 列出三輛汽車 X、Y 和 Z 在水平路面上以最大輸出功率行駛時的最高速率。',
    r'Table 1 lists the top speeds of three cars X, Y and Z on a level road when running at their maximum output power.',
    [P(2, 3, r'求每輛汽車在最高速率時所受的阻力，並指出哪一輛所受的阻力最大。', r'Find the resistance on each car at its top speed, and state which car has the largest resistance.',
       r'$R=\dfrac{P}{v}$：X %s N，Y %s N，Z %s N \quad 1M\\Y 最大 \quad 1A' % tuple(sf(x) for x in Rs),
       r'$R=\dfrac{P}{v}$: X %s N, Y %s N, Z %s N \quad 1M\\Y is the largest \quad 1A' % tuple(sf(x) for x in Rs), '1M+1A'),
     P(1, 2, r'解釋為何汽車在驅動力等於阻力時便達到最高速率。', r'Explain why a car reaches its top speed when the driving force equals the resistance.',
       r'此時合力為零，加速度為零，速率不再增加。\quad 1', r'The net force is then zero, so the acceleration is zero and the speed no longer increases. \quad 1', '1'),
     P(2, 3, r'汽車 X 所受的阻力與速率的平方成正比。求 X 以 30 m s$^{-1}$ 的恆速率行駛時所需的輸出功率。', r'The resistance on car X is proportional to the square of its speed. Find the output power needed for X to travel at a constant 30 m s$^{-1}$.',
       r'$R=%s\times(\frac{30}{40})^2=%s$ N \quad 1M\\$P=%s\times30=%s$ \quad 1A' % (sf(Rs[0]), sf(R30), sf(R30), kW(P30)),
       r'$R=%s\times(\frac{30}{40})^2=%s$ N \quad 1M\\$P=%s\times30=%s$ \quad 1A' % (sf(Rs[0]), sf(R30), sf(R30), kW(P30)), '1M+1A')],
    **tablefig([('汽車', ['X', 'Y', 'Z']), ('最大輸出功率 / kW', ['60', '90', '45']), (r'最高速率 / m s$^{-1}$', ['40', '45', '36'])],
               [('car', ['X', 'Y', 'Z']), ('maximum output power / kW', ['60', '90', '45']), (r'top speed / m s$^{-1}$', ['40', '45', '36'])], cw=1.3, hw=4.8),
    cap_zh='表 1', cap_en='Table 1'))

# PSQ7 中：爬繩
m, h, t, m2 = 58, 4.5, 7.5, 68
W = m * g * h
Pw = W / t
t2 = m2 * g * h / Pw
Q.append(sq(2, T,
    r'在體育課上，一名質量為 58 kg 的學生在 7.5 s 內沿一條豎直的繩爬高 4.5 m，速率大致恆定。' + G,
    r'In a PE lesson, a student of mass 58 kg climbs 4.5 m up a vertical rope in 7.5 s at a roughly constant speed. ' + GE,
    [P(1, 2, r'求學生克服重力所作的功。', r'Find the work done by the student against gravity.',
       r'$(58)(9.81)(4.5)=%s$ J \quad 1A' % sf(W), r'$(58)(9.81)(4.5)=%s$ J \quad 1A' % sf(W), '1A'),
     P(1, 2, r'求學生的平均輸出功率。', r'Find the average output power of the student.',
       r'$\dfrac{%s}{7.5}=%s$ W \quad 1A' % (sf(W), sf(Pw)), r'$\dfrac{%s}{7.5}=%s$ W \quad 1A' % (sf(W), sf(Pw)), '1A'),
     P(2, 3, r'另一名質量為 68 kg 的學生以相同的平均輸出功率爬同一條繩。求他爬高 4.5 m 所需的時間。', r'Another student of mass 68 kg climbs the same rope with the same average output power. Find the time he needs to climb 4.5 m.',
       r'$t=\dfrac{mgh}{P}$，$t\propto m$ \quad 1M\\$t=7.5\times\dfrac{68}{58}=%s$ s \quad 1A' % sf(t2),
       r'$t=\dfrac{mgh}{P}$, so $t\propto m$ \quad 1M\\$t=7.5\times\dfrac{68}{58}=%s$ s \quad 1A' % sf(t2), '1M+1A')]))

# PSQ8 中：汽車 v–t 線圖，功率突然下降
m, R = 1000, 800
a = 2.0
F = m * a + R
Q.append(sq(2, T,
    r'一輛質量為 1000 kg 的汽車在水平路面上由靜止開始行駛，所受的阻力恆為 800 N。圖 1 顯示汽車的速度–時間線圖。',
    r'A car of mass 1000 kg starts from rest on a level road. The resistance on it is constant at 800 N. Figure 1 shows the velocity–time graph of the car.',
    [P(2, 3, r'求首 10 s 內的驅動力。', r'Find the driving force in the first 10 s.',
       r'$a=\dfrac{20}{10}=2.0$ m s$^{-2}$；$F-800=(1000)(2.0)$ \quad 1M\\$F=%s$ N \quad 1A' % sf(F, 2),
       r'$a=\dfrac{20}{10}=2.0$ m s$^{-2}$; $F-800=(1000)(2.0)$ \quad 1M\\$F=%s$ N \quad 1A' % sf(F, 2), '1M+1A'),
     P(2, 3, r'求引擎的輸出功率 (i) 在 $t$ 剛小於 10 s 時；(ii) 在 $t=12$ s 時。', r'Find the output power of the engine (i) just before $t=10$ s; (ii) at $t=12$ s.',
       r'(i) $P=%s\times20=%s$ \quad 1A\\(ii) 勻速，$F=800$ N，$P=800\times20=%s$ \quad 1A' % (sf(F, 2), kW(F * 20), kW(R * 20)),
       r'(i) $P=%s\times20=%s$ \quad 1A\\(ii) Constant speed, $F=800$ N, $P=800\times20=%s$ \quad 1A' % (sf(F, 2), kW(F * 20), kW(R * 20)), '1A+1A'),
     P(1, 2, r'解釋為何輸出功率在 $t=10$ s 時突然下降。', r'Explain why the output power drops suddenly at $t=10$ s.',
       r'汽車不再加速，驅動力由 %s N 降至等於阻力 800 N，速率不變，所以 $P=Fv$ 下降。\quad 1' % sf(F, 2),
       r'The car stops accelerating; the driving force falls from %s N to the resistance 800 N while the speed is unchanged, so $P=Fv$ drops. \quad 1' % sf(F, 2), '1'),
     P(1, 2, r'求引擎在首 10 s 內的平均輸出功率。', r'Find the average output power of the engine in the first 10 s.',
       r'驅動力恆定，平均速率 $=10$ m s$^{-1}$，$\bar P=%s\times10=%s$ \quad 1A' % (sf(F, 2), kW(F * 10)),
       r'The driving force is constant and the average speed is 10 m s$^{-1}$, so $\bar P=%s\times10=%s$ \quad 1A' % (sf(F, 2), kW(F * 10)), '1A')],
    **gfig(16, 25, 2, 5, VT, (r'速度 $v$ / m s$^{-1}$', r'velocity $v$ / m s$^{-1}$'), [(0, 0), (10, 20), (16, 20)], s=0.55),
    cap_zh='圖 1', cap_en='Figure 1'))

# PSQ9 難：滑雪吊椅
L, H, v, n, m = 1200, 300, 2.0, 400, 70
E = n * m * g * H
Pm = E / 3600
tl = L / v
N = n / 3600 * tl
Fc = m * g * H / L
Pchk = N * Fc * v
Q.append(sq(3, T,
    r'一條滑雪吊椅纜車沿一條長 1200 m 的雪坡把滑雪人士以 2.0 m s$^{-1}$ 的恆速率送上山，期間上升 300 m 的豎直高度。纜車每小時運送 400 名滑雪人士，每人連裝備的質量為 70 kg。摩擦及吊椅本身的能量變化可略去不計。' + G,
    r'A ski chairlift carries skiers up a snow slope 1200 m long at a constant speed of 2.0 m s$^{-1}$, rising through a vertical height of 300 m. It carries 400 skiers per hour, each of mass 70 kg including equipment. Friction and the energy changes of the chairs themselves are negligible. ' + GE,
    [P(1, 2, r'求滑雪人士每小時增加的重力勢能。', r'Find the gain in GPE of the skiers per hour.',
       r'$400(70)(9.81)(300)=%s$ J \quad 1A' % sci(E), r'$400(70)(9.81)(300)=%s$ J \quad 1A' % sci(E), '1A'),
     P(1, 2, r'求電動機所需的平均輸出功率。', r'Find the average output power needed from the motor.',
       r'$\dfrac{%s}{3600}=%s$ W \quad 1A' % (sci(E), sci(Pm)), r'$\dfrac{%s}{3600}=%s$ W \quad 1A' % (sci(E), sci(Pm)), '1A'),
     P(2, 3, r'求每名滑雪人士留在纜車上的時間，以及任何時刻纜車上的平均人數。', r'Find the time each skier spends on the lift, and the average number of skiers on the lift at any moment.',
       r'$t=\dfrac{1200}{2.0}=%s$ s \quad 1A\\人數 $=\dfrac{400}{3600}\times%s=%s$ \quad 1A' % (sf(tl), sf(tl), sf(N)),
       r'$t=\dfrac{1200}{2.0}=%s$ s \quad 1A\\Number $=\dfrac{400}{3600}\times%s=%s$ \quad 1A' % (sf(tl), sf(tl), sf(N)), '1A+1A'),
     P(2, 3, r'利用 (c) 的答案及 $P=Fv$，驗證 (b) 的答案。', r'Using the answer to (c) and $P=Fv$, verify the answer to (b).',
       r'每人重量沿雪坡的分量 $=(70)(9.81)\times\dfrac{300}{1200}=%s$ N \quad 1M\\$P=%s\times%s\times2.0=%s$ W，與 (b) 相同 \quad 1' % (sf(Fc), sf(N), sf(Fc), sci(Pchk)),
       r'Component of each skier’s weight along the slope $=(70)(9.81)\times\dfrac{300}{1200}=%s$ N \quad 1M\\$P=%s\times%s\times2.0=%s$ W, the same as (b) \quad 1' % (sf(Fc), sf(N), sf(Fc), sci(Pchk)), '1M+1')]))

# PSQ10 中：F–v 曲線（恆定功率）
Pm, m, R = 60e3, 1250, 1500
pts = [(v_, Pm / v_) for v_ in [10 + 0.5 * i for i in range(61)]]
a15 = (Pm / 15 - R) / m
Q.append(sq(2, T,
    r'一輛質量為 1250 kg 的汽車以恆定的輸出功率在水平路面上行駛。圖 1 顯示引擎的驅動力 $F$ 隨速率 $v$ 的變化。汽車所受的阻力恆為 1500 N。',
    r'A car of mass 1250 kg runs at a constant output power on a level road. Figure 1 shows how the driving force $F$ of the engine varies with its speed $v$. The resistance on the car is constant at 1500 N.',
    [P(1, 2, r'利用圖 1 求引擎的輸出功率。', r'Use Figure 1 to find the output power of the engine.',
       r'例如 $v=20$ m s$^{-1}$ 時 $F=3000$ N，$P=Fv=%s$ \quad 1A' % kW(Pm, 2),
       r'e.g. at $v=20$ m s$^{-1}$, $F=3000$ N, $P=Fv=%s$ \quad 1A' % kW(Pm, 2), '1A'),
     P(1, 2, r'求汽車的最高速率。', r'Find the top speed of the car.',
       r'$F=R=1500$ N 時，$v=\dfrac{60\,000}{1500}=%s$ m s$^{-1}$ \quad 1A' % sf(Pm / R, 2),
       r'When $F=R=1500$ N, $v=\dfrac{60\,000}{1500}=%s$ m s$^{-1}$ \quad 1A' % sf(Pm / R, 2), '1A'),
     P(2, 3, r'求汽車速率為 15 m s$^{-1}$ 時的加速度。', r'Find the acceleration of the car when its speed is 15 m s$^{-1}$.',
       r'$F=4000$ N；$a=\dfrac{4000-1500}{1250}$ \quad 1M\\$=%s$ m s$^{-2}$ \quad 1A' % sf(a15, 2),
       r'$F=4000$ N; $a=\dfrac{4000-1500}{1250}$ \quad 1M\\$=%s$ m s$^{-2}$ \quad 1A' % sf(a15, 2), '1M+1A'),
     P(1, 2, r'解釋為何汽車的加速度隨速率增加而減小。', r'Explain why the acceleration of the car decreases as its speed increases.',
       r'功率恆定，$F=P/v$ 隨 $v$ 增加而減小，而阻力不變，所以合力及加速度減小。\quad 1',
       r'With constant power, $F=P/v$ decreases as $v$ increases while the resistance is unchanged, so the net force and the acceleration decrease. \quad 1', '1')],
    **gfig(45, 7000, 5, 500, ((r'$v$ / m s$^{-1}$'), (r'$v$ / m s$^{-1}$')), (r'$F$ / N', r'$F$ / N'), pts, s=0.42, ylab_every=2, xlab_every=2, xfmt=lambda x: '%g' % x),
    cap_zh='圖 1', cap_en='Figure 1'))

# ---------------- power S ----------------
n, m, h, t = 20, 2.5, 3.0, 60
Q.append(s(1, T, 2, 3,
    r'一名工人在 60 s 內把 20 塊磚由地面搬上 3.0 m 高的棚架，每塊磚的質量為 2.5 kg。求他增加磚塊重力勢能的平均功率。' + G,
    r'A worker carries 20 bricks, each of mass 2.5 kg, from the ground up to a scaffold 3.0 m high in 60 s. Find his average power in increasing the GPE of the bricks. ' + GE,
    r'$W=20(2.5)(9.81)(3.0)=%s$ J \quad 1M\\$P=\dfrac{%s}{60}=%s$ W \quad 1A' % (sf(n * m * g * h), sf(n * m * g * h), sf(n * m * g * h / t)),
    r'$W=20(2.5)(9.81)(3.0)=%s$ J \quad 1M\\$P=\dfrac{%s}{60}=%s$ W \quad 1A' % (sf(n * m * g * h), sf(n * m * g * h), sf(n * m * g * h / t))))

Q.append(s(1, T, 2, 3,
    r'一艘快艇以 8.0 m s$^{-1}$ 的恆速率前進，引擎的輸出功率為 24 kW。求水對快艇的阻力。',
    r'A motor boat moves at a constant speed of 8.0 m s$^{-1}$ and the output power of its engine is 24 kW. Find the resistance of the water on the boat.',
    r'勻速，驅動力 $=$ 阻力 \quad 1M\\$R=\dfrac{24\,000}{8.0}=3000$ N \quad 1A',
    r'At constant speed, driving force $=$ resistance \quad 1M\\$R=\dfrac{24\,000}{8.0}=3000$ N \quad 1A'))

Q.append(s(1, T, 2, 3,
    r'一部電動絞車以 1.2 kW 的輸出功率工作。求它作功 54 kJ 所需的時間。',
    r'An electric winch works at an output power of 1.2 kW. Find the time it needs to do 54 kJ of work.',
    r'$t=\dfrac{W}{P}=\dfrac{54\,000}{1200}$ \quad 1M\\$=45$ s \quad 1A',
    r'$t=\dfrac{W}{P}=\dfrac{54\,000}{1200}$ \quad 1M\\$=45$ s \quad 1A'))

m, vk, t = 220, 100, 4.0
v = vk / 3.6
Pav = 0.5 * m * v ** 2 / t
Q.append(s(2, T, 3, 4,
    r'一輛電單車（連騎手）的總質量為 220 kg，在水平路面上由靜止加速至 100 km h$^{-1}$，需時 4.0 s。不計阻力，求引擎在這段時間內的平均輸出功率。',
    r'A motorcycle (with rider) of total mass 220 kg accelerates from rest to 100 km h$^{-1}$ on a level road in 4.0 s. Neglecting resistance, find the average output power of the engine during this time.',
    r'$v=100\div3.6=%s$ m s$^{-1}$ \quad 1M\\動能 $=\frac12(220)(%s)^2=%s$ J \quad 1M\\$\bar P=\dfrac{%s}{4.0}=%s$ \quad 1A' % (sf(v), sf(v), sci(0.5 * m * v ** 2), sci(0.5 * m * v ** 2), kW(Pav)),
    r'$v=100\div3.6=%s$ m s$^{-1}$ \quad 1M\\KE $=\frac12(220)(%s)^2=%s$ J \quad 1M\\$\bar P=\dfrac{%s}{4.0}=%s$ \quad 1A' % (sf(v), sf(v), sci(0.5 * m * v ** 2), sci(0.5 * m * v ** 2), kW(Pav))))

m, v = 5.0e-5, 7.0
Q.append(s(2, T, 2, 3,
    r'一顆質量為 0.050 g 的雨點以 7.0 m s$^{-1}$ 的終端速度（恆速率）豎直落下。求雨點克服空氣阻力作功的功率。' + G,
    r'A raindrop of mass 0.050 g falls vertically at its terminal velocity (constant speed) of 7.0 m s$^{-1}$. Find the rate at which the raindrop does work against air resistance. ' + GE,
    r'勻速，空氣阻力 $=mg=(5.0\times10^{-5})(9.81)$ N \quad 1M\\$P=mgv=%s$ W \quad 1A' % sci(m * g * v),
    r'At constant speed, air resistance $=mg=(5.0\times10^{-5})(9.81)$ N \quad 1M\\$P=mgv=%s$ W \quad 1A' % sci(m * g * v)))

Pm, m, v = 4500, 450, 0.80
f = Pm / v - m * g
Q.append(s(3, T, 3, 4,
    r'一部輸出功率為 4.5 kW 的吊機把一件質量為 450 kg 的貨物以 0.80 m s$^{-1}$ 的恆速率吊起。貨物沿一條導軌上升，導軌對貨物有摩擦力。求摩擦力的大小。' + G,
    r'A hoist of output power 4.5 kW raises a load of mass 450 kg at a constant speed of 0.80 m s$^{-1}$. The load rises along a guide rail, which exerts friction on it. Find the magnitude of the friction. ' + GE,
    r'拉力 $=\dfrac{4500}{0.80}=5625$ N \quad 1M\\勻速：$5625=mg+f=(450)(9.81)+f$ \quad 1M\\$f=%s$ N \quad 1A' % sci(f),
    r'Tension $=\dfrac{4500}{0.80}=5625$ N \quad 1M\\Constant speed: $5625=mg+f=(450)(9.81)+f$ \quad 1M\\$f=%s$ N \quad 1A' % sci(f)))

m, vl, vs = 1200, 35, 25
comp = m * g / 20
R = comp * vs / (vl - vs)
Q.append(s(3, T, 3, 4,
    r'一輛質量為 1200 kg 的汽車以最大輸出功率行駛時，在水平路面上的最高速率為 35 m s$^{-1}$，駛上一條沿路面每 20 m 上升 1 m 的斜路時，最高速率為 25 m s$^{-1}$。假設兩種情況的阻力相同而且恆定，求汽車所受的阻力。' + G,
    r'When running at its maximum output power, a car of mass 1200 kg has a top speed of 35 m s$^{-1}$ on a level road, and a top speed of 25 m s$^{-1}$ up a slope that rises 1 m for every 20 m along the road. Assuming the resistance is constant and the same in both cases, find the resistance on the car. ' + GE,
    r'重量沿斜路的分量 $=(1200)(9.81)\div20=%s$ N \quad 1M\\$P=35R=25(R+%s)$ \quad 1M\\$R=%s$ N \quad 1A' % (sf(comp), sf(comp), sci(R)),
    r'Component of weight along the slope $=(1200)(9.81)\div20=%s$ N \quad 1M\\$P=35R=25(R+%s)$ \quad 1M\\$R=%s$ N \quad 1A' % (sf(comp), sf(comp), sci(R))))


# =====================================================================
# 動能（ke）：MC 16、SQ 10、S 6
# =====================================================================
T = 'ke'


def fsneg(L):
    """合力–位移線圖，含負值部分（正方形方格，每格 0.6 cm；x 每格 1 m，y 每格 2 N）。"""
    s_ = 0.6
    xl = r'$s$ / m'
    yl = r'$F$ / N'
    b = PIC + r'\draw[gray!45,very thin,step=%.2f] (0,%.2f) grid (%.2f,%.2f);' % (s_, -3 * s_, 6 * s_, 4 * s_)
    b += r'\draw[->,thick] (0,0) -- (%.2f,0) node[right,inner sep=2pt] {%s};' % (6 * s_ + 0.4, xl)
    b += r'\draw[->,thick] (0,%.2f) -- (0,%.2f) node[above,inner sep=3pt] {%s};' % (-3 * s_, 4 * s_ + 0.4, yl)
    for i in range(1, 7):
        b += r'\node[above right,font=\footnotesize,inner sep=2.5pt] at (%.2f,0) {%d};' % (i * s_, i)
    for j in range(-3, 5):
        b += r'\node[left,font=\footnotesize] at (0,%.2f) {$%d$};' % (j * s_, 2 * j)
    b += r'\draw[very thick] (0,%.2f) -- (%.2f,%.2f) -- (%.2f,%.2f) -- (%.2f,%.2f) -- (%.2f,0);' % (4 * s_, 2 * s_, 4 * s_, 2 * s_, -2 * s_, 5 * s_, -2 * s_, 5 * s_)
    return b + END


def ropebox(L, Tlab, ang):
    b = PIC + ground(-0.3, 6.0)
    b += r'\filldraw[fill=gray!45,thick] (1.0,0) rectangle (2.2,0.8);'
    b += r'\draw[thick] (2.2,0.6) -- (4.2,1.755);'
    b += r'\draw[->,very thick] (4.2,1.755) -- (4.9,2.159) node[right,inner sep=2pt] {%s};' % Tlab
    b += r'\draw[dashed,gray] (2.2,0.6) -- (4.0,0.6);'
    b += r'\draw (3.0,0.6) arc[start angle=0,end angle=30,radius=0.8]; \node at (3.25,0.82) {%s};' % ang
    return b + END


# K1 易：km/h 換算
m, vk = 0.060, 144
v = vk / 3.6
KE = 0.5 * m * v ** 2
Q.append(mc(1, T,
    r'一個質量為 60 g 的網球以 144 km h$^{-1}$ 的速率飛行。網球的動能是多少？',
    r'A tennis ball of mass 60 g flies at 144 km h$^{-1}$. What is the kinetic energy of the ball?',
    u(KE, 'J', 2), [u(0.5 * m * vk ** 2, 'J'), u(0.5 * m * v, 'J', 2), u(m * v ** 2, 'J', 2)], 'C',
    r'$m=0.060$ kg，$v=144\div3.6=40$ m s$^{-1}$，KE $=\frac12(0.060)(40)^2=%s$ J。%s J：速率沒有轉為 m s$^{-1}$；1.2 J：忘記把速率平方；96 J：漏了 $\frac12$。' % (sf(KE, 2), sf(0.5 * m * vk ** 2)),
    r'$m=0.060$ kg, $v=144\div3.6=40$ m s$^{-1}$, KE $=\frac12(0.060)(40)^2=%s$ J. %s J: the speed is not changed to m s$^{-1}$; 1.2 J: the speed is not squared; 96 J: the $\frac12$ is missing.' % (sf(KE, 2), sf(0.5 * m * vk ** 2))))

# K2 中：貨車與汽車動能之比
Q.append(mc(2, T,
    r'一輛貨車的質量是一輛汽車的 10 倍，而汽車的速率是貨車的 3 倍。汽車的動能與貨車的動能之比是多少？',
    r'The mass of a lorry is 10 times that of a car, while the speed of the car is 3 times that of the lorry. What is the ratio of the kinetic energy of the car to that of the lorry?',
    '9 : 10', ['3 : 10', '10 : 9', '9 : 1'], 'D',
    r'$\dfrac{KE_{\text{car}}}{KE_{\text{lorry}}}=\dfrac{m(3v)^2}{(10m)v^2}=\dfrac{9}{10}$。3 : 10：忘記速率要平方；10 : 9：倒轉了；9 : 1：忽略了質量。',
    r'$\dfrac{KE_{\text{car}}}{KE_{\text{lorry}}}=\dfrac{m(3v)^2}{(10m)v^2}=\dfrac{9}{10}$. 3 : 10: the speed is not squared; 10 : 9: inverted; 9 : 1: the mass is ignored.'))

# K3 易：怎樣令動能加倍
Q.append(mc(1, T,
    r'下列哪一項改變會令一件物件的動能變為原來的 2 倍？',
    r'Which of the following changes makes the kinetic energy of an object become 2 times the original?',
    ('質量加倍，速率不變', 'Doubling its mass while keeping its speed unchanged'),
    [('速率加倍，質量不變', 'Doubling its speed while keeping its mass unchanged'),
     ('質量和速率都加倍', 'Doubling both its mass and its speed'),
     ('質量加倍，速率減半', 'Doubling its mass and halving its speed')], 'A',
    r'KE $=\frac12mv^2$。質量加倍 → 2 倍；速率加倍 → 4 倍；兩者都加倍 → 8 倍；質量加倍、速率減半 → $2\times\frac14=\frac12$ 倍。',
    r'KE $=\frac12mv^2$. Doubling $m$ → 2 times; doubling $v$ → 4 times; doubling both → 8 times; doubling $m$ and halving $v$ → $2\times\frac14=\frac12$ times.'))

# K4 易：由動能及速率求質量
KE, v = 1.8, 6.0
m = 2 * KE / v ** 2
Q.append(mc(1, T,
    r'一個以 6.0 m s$^{-1}$ 移動的小球的動能為 1.8 J。小球的質量是多少？',
    r'A small ball moving at 6.0 m s$^{-1}$ has a kinetic energy of 1.8 J. What is the mass of the ball?',
    u(m, 'kg', 2), [u(KE / v, 'kg', 2), u(KE / v ** 2, 'kg', 2), u(2 * KE / v, 'kg', 2)], 'B',
    r'$m=\dfrac{2KE}{v^2}=\dfrac{2(1.8)}{6.0^2}=%s$ kg。0.30 kg：除以 $v$ 而非 $v^2$；0.050 kg：漏了 2；0.60 kg：漏了平方。' % sf(m, 2),
    r'$m=\dfrac{2KE}{v^2}=\dfrac{2(1.8)}{6.0^2}=%s$ kg. 0.30 kg: divided by $v$ not $v^2$; 0.050 kg: the 2 is missing; 0.60 kg: the square is missing.' % sf(m, 2)))

# K5 中：斜拉的繩（功–能定理＋力的分解）
m, Tn, ang, d = 5.0, 20, 40, 6.0
W = Tn * cosd(ang) * d
v = math.sqrt(2 * W / m)
Q.append(mc(2, T,
    r'一架質量為 5.0 kg 的雪橇原本靜止在光滑的水平冰面上。一條與水平成 $40^\circ$ 的繩以 20 N 的張力拉動雪橇前進 6.0 m。雪橇的末速率是多少？',
    r'A sledge of mass 5.0 kg is initially at rest on smooth horizontal ice. A rope at $40^\circ$ to the horizontal pulls it with a tension of 20 N through 6.0 m. What is the final speed of the sledge?',
    ms(v), [ms(math.sqrt(2 * Tn * d / m)), ms(math.sqrt(2 * Tn * sind(ang) * d / m)), ms(math.sqrt(W / m))], 'C',
    r'張力作的功 $=20\cos40^\circ\times6.0=%s$ J $=\frac12(5.0)v^2$，$v=%s$ m s$^{-1}$。%s：用了整個張力；%s：用了 $\sin40^\circ$；%s：漏了 $\frac12$。' % (sf(W), sf(v), sf(math.sqrt(2 * Tn * d / m)), sf(math.sqrt(2 * Tn * sind(ang) * d / m)), sf(math.sqrt(W / m))),
    r'Work done by the tension $=20\cos40^\circ\times6.0=%s$ J $=\frac12(5.0)v^2$, so $v=%s$ m s$^{-1}$. %s: the whole tension used; %s: $\sin40^\circ$ used; %s: the $\frac12$ is missing.' % (sf(W), sf(v), sf(math.sqrt(2 * Tn * d / m)), sf(math.sqrt(2 * Tn * sind(ang) * d / m)), sf(math.sqrt(W / m)))))

# K6 中：速率增加 20%
Q.append(mc(2, T,
    r'一件物件的速率增加了 20%，質量不變。它的動能增加了百分之幾？',
    r'The speed of an object increases by 20% while its mass is unchanged. By what percentage does its kinetic energy increase?',
    '44%', ['20%', '40%', '144%'], 'D',
    r'KE $\propto v^2$：$(1.2)^2=1.44$，即增加 44%。20%：誤以為 KE $\propto v$；40%：把 20% 乘 2；144%：這是新動能佔原來的百分比，不是增加的百分比。',
    r'KE $\propto v^2$: $(1.2)^2=1.44$, an increase of 44%. 20%: wrongly KE $\propto v$; 40%: 20% times 2; 144%: this is the new KE as a percentage of the old one, not the increase.'))

# K7 中：v–t 線圖，合力作負功
m = 2.0
W = 0.5 * m * (4.0 ** 2 - 8.0 ** 2)
Q.append(mc(2, T,
    r'一件質量為 2.0 kg 的物件沿直線運動，它的速度–時間線圖如下所示。由 $t=0$ 至 $t=4.0$ s，作用於物件的合力所作的功是多少？',
    r'An object of mass 2.0 kg moves along a straight line. Its velocity–time graph is shown below. What is the work done by the net force on the object from $t=0$ to $t=4.0$ s?',
    r'$-48$ J', ['48 J', r'$-16$ J', r'$-64$ J'], 'A',
    r'合力作的功 $=$ 動能的改變 $=\frac12(2.0)(4.0^2-8.0^2)=-48$ J。由 2 s 至 4 s 速度不變，合力不作功。48 J：漏了負號；$-16$ J：用了 $\frac12m(\Delta v)^2$；$-64$ J：以為物件最後停下。',
    r'Work done by the net force $=$ change in KE $=\frac12(2.0)(4.0^2-8.0^2)=-48$ J. From 2 s to 4 s the velocity is constant and the net force does no work. 48 J: the sign is missed; $-16$ J: $\frac12m(\Delta v)^2$ used; $-64$ J: assuming the object stops.',
    **gfig(4, 10, 0.5, 1, VT, (r'速度 $v$ / m s$^{-1}$', r'velocity $v$ / m s$^{-1}$'), [(0, 8.0), (2, 4.0), (4, 4.0)], s=0.45, xlab_every=2, ylab_every=2)))

# K8 中：F–s 線圖有負值部分
m = 1.5
W = 8 * 2 - 4 * 3
v = math.sqrt(2 * W / m)
Q.append(mc(2, T,
    r'一件質量為 1.5 kg 的物件原本靜止在光滑水平面上。作用於物件的合力 $F$ 隨位移 $s$ 的變化如下圖所示（向前為正）。物件在 $s=5.0$ m 時的速率是多少？',
    r'An object of mass 1.5 kg is initially at rest on a smooth horizontal surface. The net force $F$ on it varies with its displacement $s$ as shown below (forward is positive). What is the speed of the object at $s=5.0$ m?',
    ms(v), [ms(math.sqrt(2 * 28 / m)), ms(math.sqrt(2 * 16 / m)), ms(math.sqrt(W / m))], 'B',
    r'合力作的功 $=$ 線下面積 $=8\times2-4\times3=4.0$ J（$s=2$ 至 5 m 的面積為負）。$\frac12(1.5)v^2=4.0$，$v=%s$ m s$^{-1}$。%s：把負面積當正數相加；%s：只計首 2 m；%s：漏了 $\frac12$。' % (sf(v), sf(math.sqrt(2 * 28 / m)), sf(math.sqrt(2 * 16 / m)), sf(math.sqrt(W / m))),
    r'Work done by the net force $=$ area under the graph $=8\times2-4\times3=4.0$ J (the area from $s=2$ to 5 m is negative). $\frac12(1.5)v^2=4.0$, $v=%s$ m s$^{-1}$. %s: the negative area is added as positive; %s: only the first 2 m counted; %s: the $\frac12$ is missing.' % (sf(v), sf(math.sqrt(2 * 28 / m)), sf(math.sqrt(2 * 16 / m)), sf(math.sqrt(W / m))),
    **figs(fsneg)))

# K9 難：相同的力推動不同質量（判斷題）
Q.append(mc(3, T,
    r'小車 P 和 Q 的質量分別為 1.0 kg 和 4.0 kg，原本都靜止在光滑水平面上。兩車分別受相同的水平恆力推動，移動了相同的距離。下列哪些敘述正確？\\(1) 兩車最後的動能相同。\\(2) P 最後的速率是 Q 的 2 倍。\\(3) 兩車移動這段距離所需的時間相同。',
    r'Trolleys P and Q, of masses 1.0 kg and 4.0 kg respectively, are both initially at rest on a smooth horizontal surface. Each is pushed by the same constant horizontal force through the same distance. Which of the following statements are correct?\\(1) The final kinetic energies of the two trolleys are the same.\\(2) The final speed of P is 2 times that of Q.\\(3) The two trolleys take the same time to move this distance.',
    st('12'), [st('1'), st('13'), st('123')], 'C',
    r'作的功 $Fs$ 相同，所以動能相同，(1) 正確。$\frac12mv^2$ 相同，$v\propto\dfrac{1}{\sqrt m}$，$v_P:v_Q=\sqrt4:1=2:1$，(2) 正確。P 的加速度較大，所需時間較短，(3) 錯誤。',
    r'The work $Fs$ is the same, so the KEs are the same: (1) correct. With equal $\frac12mv^2$, $v\propto\dfrac{1}{\sqrt m}$, so $v_P:v_Q=\sqrt4:1=2:1$: (2) correct. P has the larger acceleration and takes less time: (3) wrong.'))

# K10 難：反向恆力令小車停下後折返（判斷題）
m, v, F = 2.0, 3.0, 4.0
d = 0.5 * m * v ** 2 / F
Q.append(mc(3, T,
    r'一架質量為 2.0 kg 的小車以 3.0 m s$^{-1}$ 在光滑水平面上向右移動。由某一刻起，一個 4.0 N 的向左恆力一直作用於小車。下列哪些敘述正確？\\(1) 小車向右再移動 %s m 後瞬時靜止。\\(2) 小車回到力開始作用的位置時，速率為 3.0 m s$^{-1}$。\\(3) 由力開始作用至小車回到該位置，這個力所作的總功為零。' % sf(d),
    r'A trolley of mass 2.0 kg moves to the right at 3.0 m s$^{-1}$ on a smooth horizontal surface. From a certain instant, a constant force of 4.0 N to the left acts on the trolley all the time. Which of the following statements are correct?\\(1) The trolley moves a further %s m to the right before coming to rest momentarily.\\(2) When the trolley returns to the position where the force started to act, its speed is 3.0 m s$^{-1}$.\\(3) From the instant the force starts to act until the trolley returns to that position, the total work done by this force is zero.' % sf(d),
    st('123'), [st('1'), st('12'), st('3')], 'D',
    r'(1)：$4.0d=\frac12(2.0)(3.0)^2=9.0$ J，$d=%s$ m，正確。(3)：去程力作負功 $-9.0$ J，回程作正功 $+9.0$ J，總功為零，正確。(2)：總功為零，動能回復 9.0 J，速率為 3.0 m s$^{-1}$（向左），正確。' % sf(d),
    r'(1): $4.0d=\frac12(2.0)(3.0)^2=9.0$ J, $d=%s$ m: correct. (3): the force does $-9.0$ J on the way out and $+9.0$ J on the way back, so the total is zero: correct. (2): with zero total work the KE returns to 9.0 J, so the speed is 3.0 m s$^{-1}$ (to the left): correct.' % sf(d)))

# K11 中：卸貨後的剎車距離
m1, m2, d1 = 8000, 5000, 50
d2 = d1 * m2 / m1
Q.append(mc(2, T,
    r'一輛滿載的貨車總質量為 8000 kg，以 20 m s$^{-1}$ 行駛時剎車，在 50 m 內停下。卸下 3000 kg 貨物後，貨車以相同的速率行駛，並以相同的剎車力剎車。它的剎車距離是多少？',
    r'A fully loaded lorry of total mass 8000 kg brakes at 20 m s$^{-1}$ and stops within 50 m. After 3000 kg of goods are unloaded, the lorry travels at the same speed and brakes with the same braking force. What is its braking distance?',
    u(d2, 'm'), [u(d1 * m1 / m2, 'm'), u(d1, 'm', 2), u(d1 * (m2 / m1) ** 2, 'm')], 'B',
    r'$Fd=\frac12mv^2$，$F$、$v$ 不變，$d\propto m$：$d=50\times\dfrac{5000}{8000}=%s$ m。80.0 m：把比例倒轉；50 m：以為與質量無關；%s m：誤以為 $d\propto m^2$。' % (sf(d2), sf(d1 * (m2 / m1) ** 2)),
    r'$Fd=\frac12mv^2$ with the same $F$ and $v$, so $d\propto m$: $d=50\times\dfrac{5000}{8000}=%s$ m. 80.0 m: the ratio is inverted; 50 m: assuming no dependence on mass; %s m: wrongly $d\propto m^2$.' % (sf(d2), sf(d1 * (m2 / m1) ** 2))))

# K12 中：踢球
m, F, d = 0.50, 300, 0.10
W = F * d
v = math.sqrt(2 * W / m)
Q.append(mc(2, T,
    r'一名足球員踢一個原本靜止、質量為 0.50 kg 的足球。腳與球接觸期間，腳對球的平均力為 300 N，球在接觸期間移動了 10 cm。不計其他力，球離開腳時的速率是多少？',
    r'A footballer kicks a football of mass 0.50 kg that is initially at rest. While the foot is in contact with the ball, the average force on the ball is 300 N and the ball moves 10 cm. Neglecting other forces, what is the speed of the ball as it leaves the foot?',
    ms(v), [ms(math.sqrt(W / m)), ms(math.sqrt(2 * F * 10 / m)), ms(W / m * 2, 2)], 'A',
    r'$W=300\times0.10=30$ J $=\frac12(0.50)v^2$，$v=%s$ m s$^{-1}$。%s：漏了 $\frac12$ 中的 2；%s：距離沒有轉為 m；120：忘記開方。' % (sf(v), sf(math.sqrt(W / m)), sf(math.sqrt(2 * F * 10 / m))),
    r'$W=300\times0.10=30$ J $=\frac12(0.50)v^2$, $v=%s$ m s$^{-1}$. %s: the 2 is lost; %s: the distance is not changed to m; 120: the square root is not taken.' % (sf(v), sf(math.sqrt(W / m)), sf(math.sqrt(2 * F * 10 / m)))))

# K13 難：由動能比及質量比求速率比（逆向）
Q.append(mc(3, T,
    r'汽車 A 的動能是汽車 B 的 3 倍，而 A 的質量是 B 的 $\frac34$。A 與 B 的速率之比 $v_A:v_B$ 是多少？',
    r'The kinetic energy of car A is 3 times that of car B, and the mass of A is $\frac34$ of that of B. What is the ratio of their speeds $v_A:v_B$?',
    '2 : 1', ['4 : 1', '1 : 2', '3 : 2'], 'C',
    r'$\dfrac{v_A^2}{v_B^2}=\dfrac{KE_A}{KE_B}\times\dfrac{m_B}{m_A}=3\times\dfrac43=4$，$v_A:v_B=2:1$。4 : 1：忘記開方；1 : 2：倒轉了；3 : 2：把質量比乘了而不是除。',
    r'$\dfrac{v_A^2}{v_B^2}=\dfrac{KE_A}{KE_B}\times\dfrac{m_B}{m_A}=3\times\dfrac43=4$, so $v_A:v_B=2:1$. 4 : 1: the square root is not taken; 1 : 2: inverted; 3 : 2: multiplied by the mass ratio instead of dividing.'))

# K14 難：力加倍、速率加倍，求距離
Q.append(mc(3, T,
    r'一個恆定的水平合力 $F$ 把一件原本靜止的物件推動距離 $d$，物件的速率增至 $v$。若要用一個 $2F$ 的恆定合力把同一物件由靜止推至速率 $2v$，所需的距離是多少？',
    r'A constant horizontal net force $F$ pushes an object, initially at rest, through a distance $d$, and its speed becomes $v$. If a constant net force $2F$ is used to push the same object from rest to a speed of $2v$, what distance is needed?',
    r'$2d$', [r'$d$', r'$4d$', r'$\sqrt2\,d$'], 'D',
    r'$Fd=\frac12mv^2$。新情況：$(2F)d^\prime=\frac12m(2v)^2=4(\frac12mv^2)=4Fd$，$d^\prime=2d$。$d$：以為力加倍便抵消速率加倍；$4d$：忘記力加倍；$\sqrt2\,d$：錯把 $d\propto v$。',
    r'$Fd=\frac12mv^2$. New case: $(2F)d^\prime=\frac12m(2v)^2=4(\frac12mv^2)=4Fd$, so $d^\prime=2d$. $d$: assuming doubling $F$ cancels doubling $v$; $4d$: the doubled force is forgotten; $\sqrt2\,d$: wrongly $d\propto v$.'))

# K15 易：影響動能的因素
Q.append(mc(1, T,
    r'下列哪些因素會影響一件移動物件的動能？\\(1) 物件的質量\\(2) 物件的速率\\(3) 物件的運動方向',
    r'Which of the following factors affect the kinetic energy of a moving object?\\(1) the mass of the object\\(2) the speed of the object\\(3) the direction of motion of the object',
    st('12'), [st('1'), st('2'), st('123')], 'C',
    r'KE $=\frac12mv^2$，只取決於質量和速率。動能是純量，與運動方向無關。',
    r'KE $=\frac12mv^2$ depends only on mass and speed. KE is a scalar and does not depend on the direction of motion.'))

# K16 中：速度反向但速率不變，合力作功為零
Q.append(mc(2, T,
    r'一個質量為 0.20 kg 的球以 5.0 m s$^{-1}$ 向右移動，撞向一幅牆後以 5.0 m s$^{-1}$ 向左反彈。在撞牆期間，牆對球的合力所作的功是多少？',
    r'A ball of mass 0.20 kg moving to the right at 5.0 m s$^{-1}$ hits a wall and rebounds to the left at 5.0 m s$^{-1}$. What is the work done by the net force on the ball during the impact?',
    '0 J', ['2.5 J', '5.0 J', r'$-5.0$ J'], 'D',
    r'合力作的功 $=$ 動能的改變。撞牆前後速率相同，動能都是 $\frac12(0.20)(5.0)^2=2.5$ J，所以功為零。動能是純量，與方向無關；其他選項誤把速度的方向改變當作動能改變。',
    r'Work done by the net force $=$ change in KE. The speed is the same before and after, so the KE is $\frac12(0.20)(5.0)^2=2.5$ J both times and the work is zero. KE is a scalar and does not depend on direction; the other options wrongly treat the change in direction as a change in KE.'))


# ---------------- ke SQ ----------------
# KSQ1 中：列車 v–t 線圖
m = 2.0e5
KEm = 0.5 * m * 20 ** 2
s1 = 0.5 * 40 * 20
F1 = KEm / s1
s3 = 0.5 * 50 * 20
F3 = KEm / s3
Q.append(sq(2, T,
    r'一列質量為 $2.0\times10^{5}$ kg 的列車在兩個車站之間沿直路軌行駛。圖 1 顯示列車的速度–時間線圖。',
    r'A train of mass $2.0\times10^{5}$ kg travels along a straight track between two stations. Figure 1 shows the velocity–time graph of the train.',
    [P(1, 2, r'求列車的最大動能。', r'Find the maximum kinetic energy of the train.',
       r'$\frac12(2.0\times10^5)(20)^2=%s$ J \quad 1A' % sci(KEm, 2), r'$\frac12(2.0\times10^5)(20)^2=%s$ J \quad 1A' % sci(KEm, 2), '1A'),
     P(2, 3, r'利用功–能定理，求首 40 s 內作用於列車的平均合力。', r'Using the work–energy theorem, find the average net force on the train in the first 40 s.',
       r'距離 $=\frac12(40)(20)=%s$ m \quad 1M\\$F=\dfrac{%s}{%s}=%s$ N \quad 1A' % (sf(s1, 2), sci(KEm, 2), sf(s1, 2), sci(F1, 2)),
       r'Distance $=\frac12(40)(20)=%s$ m \quad 1M\\$F=\dfrac{%s}{%s}=%s$ N \quad 1A' % (sf(s1, 2), sci(KEm, 2), sf(s1, 2), sci(F1, 2)), '1M+1A'),
     P(2, 3, r'求列車的剎車距離及平均剎車力。', r'Find the braking distance and the average braking force of the train.',
       r'剎車距離 $=\frac12(50)(20)=%s$ m \quad 1A\\$F=\dfrac{%s}{%s}=%s$ N \quad 1A' % (sf(s3, 2), sci(KEm, 2), sf(s3, 2), sci(F3, 2)),
       r'Braking distance $=\frac12(50)(20)=%s$ m \quad 1A\\$F=\dfrac{%s}{%s}=%s$ N \quad 1A' % (sf(s3, 2), sci(KEm, 2), sf(s3, 2), sci(F3, 2)), '1A+1A'),
     P(1, 2, r'由 $t=40$ s 至 $t=100$ s，合力對列車所作的功是多少？解釋你的答案。', r'What is the work done by the net force on the train from $t=40$ s to $t=100$ s? Explain your answer.',
       r'零；速率不變，動能沒有改變（合力為零）。\quad 1', r'Zero; the speed is constant, so the KE does not change (net force is zero). \quad 1', '1')],
    **gfig(160, 25, 10, 5, VT, (r'速度 $v$ / m s$^{-1}$', r'velocity $v$ / m s$^{-1}$'), [(0, 0), (40, 20), (100, 20), (150, 0)], s=0.42, xlab_every=2, xfmt=lambda x: '%g' % x),
    cap_zh='圖 1', cap_en='Figure 1'))

# KSQ2 中：玩具槍射出不同質量的飛鏢（數據表）
ms_ = [0.010, 0.020, 0.040]
vs_ = [8.0, 5.7, 4.0]
KEs = [0.5 * a * b ** 2 for a, b in zip(ms_, vs_)]
KEm = 0.32
v15 = math.sqrt(2 * KEm / 0.015)
Q.append(sq(2, T,
    r'一支玩具槍每次把彈簧壓縮相同的長度，然後射出一枝原本靜止的飛鏢。一名學生用不同質量的飛鏢做實驗，量度飛鏢離開槍口時的速率。結果記錄於表 1。',
    r'A toy gun compresses its spring by the same amount each time and then fires a dart that is initially at rest. A student uses darts of different masses and measures the speed of each dart as it leaves the gun. The results are recorded in Table 1.',
    [P(2, 3, r'計算每枝飛鏢離開槍口時的動能，並就結果作出評論。', r'Calculate the kinetic energy of each dart as it leaves the gun, and comment on the results.',
       r'%s J、%s J、%s J \quad 1A\\三者大致相同（約 0.32 J）\quad 1' % tuple(sf(x, 2) for x in KEs),
       r'%s J, %s J, %s J \quad 1A\\They are roughly the same (about 0.32 J) \quad 1' % tuple(sf(x, 2) for x in KEs), '1A+1'),
     P(1, 2, r'解釋為何各飛鏢的動能大致相同。', r'Explain why the kinetic energies of the darts are roughly the same.',
       r'彈簧每次壓縮相同長度，對飛鏢所作的功相同，全部變成飛鏢的動能。\quad 1', r'The spring is compressed by the same amount each time, so it does the same work on each dart, which all becomes the KE of the dart. \quad 1', '1'),
     P(2, 3, r'預測一枝 15 g 的飛鏢離開槍口時的速率。', r'Predict the speed of a 15 g dart as it leaves the gun.',
       r'$\frac12(0.015)v^2=0.32$ \quad 1M\\$v=%s$ m s$^{-1}$ \quad 1A' % sf(v15), r'$\frac12(0.015)v^2=0.32$ \quad 1M\\$v=%s$ m s$^{-1}$ \quad 1A' % sf(v15), '1M+1A')],
    **tablefig([('飛鏢的質量 / g', ['10', '20', '40']), (r'速率 / m s$^{-1}$', ['8.0', '5.7', '4.0'])],
               [('mass of dart / g', ['10', '20', '40']), (r'speed / m s$^{-1}$', ['8.0', '5.7', '4.0'])], cw=1.3, hw=3.6),
    cap_zh='表 1', cap_en='Table 1'))

# KSQ3 中：防撞沙桶
m, v, d, md, dd = 1100, 18, 4.5, 65, 4.8
KE = 0.5 * m * v ** 2
F = KE / d
Fd = 0.5 * md * v ** 2 / dd
Q.append(sq(2, T,
    r'在一項安全測試中，一輛質量為 1100 kg 的汽車以 18 m s$^{-1}$ 撞向一排裝滿沙的防撞桶，汽車在 4.5 m 內停下。',
    r'In a safety test, a car of mass 1100 kg moving at 18 m s$^{-1}$ crashes into a row of sand-filled crash barrels and stops within 4.5 m.',
    [P(1, 2, r'求汽車撞擊前的動能。', r'Find the kinetic energy of the car before the crash.',
       r'$\frac12(1100)(18)^2=%s$ J \quad 1A' % sci(KE), r'$\frac12(1100)(18)^2=%s$ J \quad 1A' % sci(KE), '1A'),
     P(1, 2, r'求防撞桶對汽車的平均力。', r'Find the average force exerted by the barrels on the car.',
       r'$F=\dfrac{%s}{4.5}=%s$ N \quad 1A' % (sci(KE), sci(F)), r'$F=\dfrac{%s}{4.5}=%s$ N \quad 1A' % (sci(KE), sci(F)), '1A'),
     P(2, 3, r'車內一個質量為 65 kg 的假人繫上安全帶，由開始撞擊至停下，假人相對地面移動了 4.8 m。求安全帶對假人的平均力。', r'A dummy of mass 65 kg in the car wears a seat belt. From the start of the crash until it stops, the dummy moves 4.8 m relative to the ground. Find the average force of the seat belt on the dummy.',
       r'$F(4.8)=\frac12(65)(18)^2$ \quad 1M\\$F=%s$ N \quad 1A' % sci(Fd), r'$F(4.8)=\frac12(65)(18)^2$ \quad 1M\\$F=%s$ N \quad 1A' % sci(Fd), '1M+1A'),
     P(2, 3, r'利用功–能定理，解釋為何防撞桶和安全帶可減輕傷害。', r'Using the work–energy theorem, explain why crash barrels and seat belts reduce injuries.',
       r'要移除的動能 $\frac12mv^2$ 不變，$Fd=\frac12mv^2$ \quad 1\\它們令停下的距離 $d$ 增加，所以作用力 $F$ 減小。\quad 1',
       r'The KE to be removed, $\frac12mv^2$, is fixed and $Fd=\frac12mv^2$ \quad 1\\They increase the stopping distance $d$, so the force $F$ is reduced. \quad 1', '1+1')]))

# KSQ4 中：電動小型賽車 F–s 線圖
m = 200
W1 = 400 * 10
W2 = 0.5 * 400 * 20
vmax = math.sqrt(2 * (W1 + W2) / m)
Q.append(sq(2, T,
    r'一架質量為 200 kg 的電動小型賽車（連車手）由靜止開始在直路上行駛。圖 1 顯示作用於賽車的合力 $F$ 隨位移 $s$ 的變化。',
    r'An electric go-kart of mass 200 kg (with driver) starts from rest on a straight track. Figure 1 shows how the net force $F$ on the go-kart varies with its displacement $s$.',
    [P(1, 2, r'求合力在首 10 m 內所作的功。', r'Find the work done by the net force in the first 10 m.',
       r'$400\times10=%s$ J \quad 1A' % sf(W1, 2), r'$400\times10=%s$ J \quad 1A' % sf(W1, 2), '1A'),
     P(1, 2, r'求合力由 $s=0$ 至 $s=30$ m 所作的總功。', r'Find the total work done by the net force from $s=0$ to $s=30$ m.',
       r'$4000+\frac12(400)(20)=%s$ J \quad 1A' % sf(W1 + W2, 2), r'$4000+\frac12(400)(20)=%s$ J \quad 1A' % sf(W1 + W2, 2), '1A'),
     P(2, 3, r'求賽車的最高速率。', r'Find the maximum speed of the go-kart.',
       r'$\frac12(200)v^2=%s$ \quad 1M\\$v=%s$ m s$^{-1}$ \quad 1A' % (sf(W1 + W2, 2), sf(vmax)), r'$\frac12(200)v^2=%s$ \quad 1M\\$v=%s$ m s$^{-1}$ \quad 1A' % (sf(W1 + W2, 2), sf(vmax)), '1M+1A'),
     P(1, 2, r'有學生說：「賽車在 $s=10$ m 時速率最高，因為之後合力減小。」指出這說法的錯誤。', r'A student says, ‘The go-kart has its maximum speed at $s=10$ m because the net force decreases after that.’ Point out the mistake in this statement.',
       r'由 10 m 至 30 m 合力雖減小，但仍向前，仍作正功，動能繼續增加，所以速率在 $s=30$ m 時才最高。\quad 1',
       r'From 10 m to 30 m the net force decreases but is still forward and still does positive work, so the KE keeps increasing; the speed is greatest at $s=30$ m. \quad 1', '1')],
    **gfig(35, 500, 5, 100, (r'$s$ / m', r'$s$ / m'), (r'$F$ / N', r'$F$ / N'), [(0, 400), (10, 400), (30, 0)], s=0.6),
    cap_zh='圖 1', cap_en='Figure 1'))

# KSQ5 易：板球
m, v, d = 0.16, 30, 0.12
KE = 0.5 * m * v ** 2
Q.append(sq(1, T,
    r'一個質量為 0.16 kg 的板球以 30 m s$^{-1}$ 的速率飛向守門員。',
    r'A cricket ball of mass 0.16 kg flies towards a wicket-keeper at 30 m s$^{-1}$.',
    [P(1, 2, r'求板球的動能。', r'Find the kinetic energy of the ball.',
       r'$\frac12(0.16)(30)^2=%s$ J \quad 1A' % sf(KE, 2), r'$\frac12(0.16)(30)^2=%s$ J \quad 1A' % sf(KE, 2), '1A'),
     P(2, 3, r'守門員接球時把手向後拉，令球在 0.12 m 內停下。求手套對球的平均力。', r'The wicket-keeper pulls his hands back while catching, so that the ball stops within 0.12 m. Find the average force of the gloves on the ball.',
       r'$F(0.12)=%s$ \quad 1M\\$F=%s$ N \quad 1A' % (sf(KE, 2), sf(KE / d)), r'$F(0.12)=%s$ \quad 1M\\$F=%s$ N \quad 1A' % (sf(KE, 2), sf(KE / d)), '1M+1A'),
     P(1, 2, r'若板球的速率增加 10%，它的動能增加百分之幾？', r'If the speed of the ball increases by 10%, by what percentage does its kinetic energy increase?',
       r'$(1.1)^2=1.21$，增加 21% \quad 1A', r'$(1.1)^2=1.21$, an increase of 21% \quad 1A', '1A')]))

# KSQ6 中：貨車與汽車剎車（數據表）
mL, vLk, FL = 2.0e4, 70, 1.2e5
mC, vCk, FC = 1500, 110, 9000
vL, vC = vLk / 3.6, vCk / 3.6
KL, KC = 0.5 * mL * vL ** 2, 0.5 * mC * vC ** 2
Q.append(sq(2, T,
    r'表 1 列出一輛貨車和一輛汽車在公路上行駛的資料。兩車剎車時的剎車力恆定。',
    r'Table 1 gives data on a lorry and a car travelling on a highway. The braking force of each vehicle is constant.',
    [P(2, 3, r'求兩車的動能。', r'Find the kinetic energy of each vehicle.',
       r'貨車：$v=70\div3.6=%s$ m s$^{-1}$，KE $=%s$ J \quad 1A\\汽車：$v=110\div3.6=%s$ m s$^{-1}$，KE $=%s$ J \quad 1A' % (sf(vL), sci(KL), sf(vC), sci(KC)),
       r'Lorry: $v=70\div3.6=%s$ m s$^{-1}$, KE $=%s$ J \quad 1A\\Car: $v=110\div3.6=%s$ m s$^{-1}$, KE $=%s$ J \quad 1A' % (sf(vL), sci(KL), sf(vC), sci(KC)), '1A+1A'),
     P(2, 3, r'求兩車的剎車距離。', r'Find the braking distance of each vehicle.',
       r'$d=\dfrac{KE}{F}$ \quad 1M\\貨車 %s m；汽車 %s m \quad 1A' % (sf(KL / FL), sf(KC / FC)),
       r'$d=\dfrac{KE}{F}$ \quad 1M\\Lorry %s m; car %s m \quad 1A' % (sf(KL / FL), sf(KC / FC)), '1M+1A'),
     P(1, 2, r'有學生說：「動能較大的車輛，剎車距離一定較長。」利用以上結果評論這說法。', r'A student says, ‘The vehicle with the larger kinetic energy must have the longer braking distance.’ Comment on this statement using the results above.',
       r'不正確：剎車距離亦取決於剎車力；貨車的動能較大，但剎車力大得多，剎車距離反而較短。\quad 1',
       r'Incorrect: the braking distance also depends on the braking force; the lorry has more KE but a much larger braking force, so its braking distance is shorter. \quad 1', '1')],
    **tablefig([('', ['貨車', '汽車']), ('質量 / kg', [r'$2.0\times10^4$', '1500']), (r'速率 / km h$^{-1}$', ['70', '110']), ('剎車力 / N', [r'$1.2\times10^5$', '9000'])],
               [('', ['lorry', 'car']), ('mass / kg', [r'$2.0\times10^4$', '1500']), (r'speed / km h$^{-1}$', ['70', '110']), ('braking force / N', [r'$1.2\times10^5$', '9000'])], cw=2.0, hw=3.8),
    cap_zh='表 1', cap_en='Table 1'))

# KSQ7 易：雪橇推出
m, F, f, d, m2 = 210, 1200, 100, 40, 180
Wn = (F - f) * d
v = math.sqrt(2 * Wn / m)
v2 = math.sqrt(2 * Wn / m2)
Q.append(sq(1, T,
    r'在雪橇比賽開始時，隊員在冰道上推動一架原本靜止的雪橇（連隊員總質量 210 kg），平均推力為 1200 N，推了 40 m。冰道對雪橇的摩擦力恆為 100 N。',
    r'At the start of a bobsleigh race, the team pushes a bobsleigh (total mass with the team 210 kg), initially at rest, along the ice track with an average force of 1200 N for 40 m. The friction from the track is constant at 100 N.',
    [P(2, 3, r'求作用於雪橇的合力及合力所作的功。', r'Find the net force on the bobsleigh and the work done by the net force.',
       r'合力 $=1200-100=1100$ N \quad 1A\\功 $=1100\times40=%s$ J \quad 1A' % sf(Wn, 2), r'Net force $=1200-100=1100$ N \quad 1A\\Work $=1100\times40=%s$ J \quad 1A' % sf(Wn, 2), '1A+1A'),
     P(1, 2, r'求雪橇在 40 m 處的速率。', r'Find the speed of the bobsleigh at 40 m.',
       r'$\frac12(210)v^2=%s$，$v=%s$ m s$^{-1}$ \quad 1A' % (sf(Wn, 2), sf(v)), r'$\frac12(210)v^2=%s$, $v=%s$ m s$^{-1}$ \quad 1A' % (sf(Wn, 2), sf(v)), '1A'),
     P(1, 2, r'若另一隊的總質量為 180 kg，推力及摩擦力相同，求他們在 40 m 處的速率。', r'If another team has a total mass of 180 kg with the same pushing force and friction, find their speed at 40 m.',
       r'$v=\sqrt{\dfrac{2(%s)}{180}}=%s$ m s$^{-1}$ \quad 1A' % (sf(Wn, 2), sf(v2)), r'$v=\sqrt{\dfrac{2(%s)}{180}}=%s$ m s$^{-1}$ \quad 1A' % (sf(Wn, 2), sf(v2)), '1A')]))

# KSQ8 難：斜拉後放手，摩擦力改變
m, Tn, d, f1, f2 = 3.0, 25, 4.0, 6.9, 12.0
WT = Tn * cosd(30) * d
KE = WT - f1 * d
v = math.sqrt(2 * KE / m)
x = KE / f2
Q.append(sq(3, T,
    r'一個質量為 3.0 kg 的箱子原本靜止在粗糙水平地面上。一條與水平成 $30^\circ$ 的繩以 25 N 的張力拉動箱子前進 4.0 m，期間箱子所受的摩擦力為 6.9 N，如圖 1 所示。然後繩被放開，箱子繼續滑行，此時所受的摩擦力為 12 N。',
    r'A box of mass 3.0 kg is initially at rest on rough horizontal ground. A rope at $30^\circ$ to the horizontal pulls the box with a tension of 25 N through 4.0 m, during which the friction on the box is 6.9 N, as shown in Figure 1. The rope is then released and the box slides on, now with a friction of 12 N.',
    [P(1, 2, r'求繩的張力所作的功。', r'Find the work done by the tension in the rope.',
       r'$25\cos30^\circ\times4.0=%s$ J \quad 1A' % sf(WT), r'$25\cos30^\circ\times4.0=%s$ J \quad 1A' % sf(WT), '1A'),
     P(2, 3, r'求箱子在繩放開時的速率。', r'Find the speed of the box when the rope is released.',
       r'KE $=%s-6.9\times4.0=%s$ J \quad 1M\\$v=\sqrt{\dfrac{2(%s)}{3.0}}=%s$ m s$^{-1}$ \quad 1A' % (sf(WT), sf(KE), sf(KE), sf(v)),
       r'KE $=%s-6.9\times4.0=%s$ J \quad 1M\\$v=\sqrt{\dfrac{2(%s)}{3.0}}=%s$ m s$^{-1}$ \quad 1A' % (sf(WT), sf(KE), sf(KE), sf(v)), '1M+1A'),
     P(1, 2, r'求繩放開後箱子再滑行的距離。', r'Find the distance slid by the box after the rope is released.',
       r'$\dfrac{%s}{12}=%s$ m \quad 1A' % (sf(KE), sf(x)), r'$\dfrac{%s}{12}=%s$ m \quad 1A' % (sf(KE), sf(x)), '1A'),
     P(1, 2, r'解釋為何繩放開後摩擦力會增大。', r'Explain why the friction increases after the rope is released.',
       r'拉動時繩的張力有向上的分量，令地面對箱子的法向反作用力較小；放開後法向反作用力增至等於重量，所以摩擦力增大。\quad 1',
       r'While pulling, the tension has an upward component, which reduces the normal reaction from the ground; after release the normal reaction increases to the weight, so the friction increases. \quad 1', '1')],
    **figs(ropebox, '25 N', r'$30^\circ$'),
    cap_zh='圖 1', cap_en='Figure 1'))

# KSQ9 易：拖車
m, v, d, R = 1000, 10, 50, 300
KE = 0.5 * m * v ** 2
WT = KE + R * d
Q.append(sq(1, T,
    r'一輛拖車用一條水平的拖繩，把一輛質量為 1000 kg、原本靜止的私家車沿水平路面拖行 50 m，私家車的速率增至 10 m s$^{-1}$。私家車所受的阻力恆為 300 N。',
    r'A tow truck uses a horizontal tow rope to tow a car of mass 1000 kg, initially at rest, 50 m along a level road, and the speed of the car increases to 10 m s$^{-1}$. The resistance on the car is constant at 300 N.',
    [P(1, 2, r'求私家車增加的動能。', r'Find the gain in kinetic energy of the car.',
       r'$\frac12(1000)(10)^2=%s$ J \quad 1A' % sci(KE, 2), r'$\frac12(1000)(10)^2=%s$ J \quad 1A' % sci(KE, 2), '1A'),
     P(2, 3, r'求拖繩張力所作的功。', r'Find the work done by the tension in the tow rope.',
       r'$W=\Delta KE+$ 克服阻力的功 $=%s+300\times50$ \quad 1M\\$=%s$ J \quad 1A' % (sci(KE, 2), sci(WT, 2)),
       r'$W=\Delta KE+$ work against resistance $=%s+300\times50$ \quad 1M\\$=%s$ J \quad 1A' % (sci(KE, 2), sci(WT, 2)), '1M+1A'),
     P(1, 2, r'求拖繩的平均張力。', r'Find the average tension in the tow rope.',
       r'$\dfrac{%s}{50}=%s$ N \quad 1A' % (sci(WT, 2), sf(WT / d, 2)), r'$\dfrac{%s}{50}=%s$ N \quad 1A' % (sci(WT, 2), sf(WT / d, 2)), '1A'),
     P(1, 2, r'私家車以 10 m s$^{-1}$ 行駛時拖繩突然斷開。求私家車其後滑行至停下的距離。', r'The tow rope suddenly breaks when the car is moving at 10 m s$^{-1}$. Find the distance the car then coasts before stopping.',
       r'$\dfrac{%s}{300}=%s$ m \quad 1A' % (sci(KE, 2), sf(KE / R)), r'$\dfrac{%s}{300}=%s$ m \quad 1A' % (sci(KE, 2), sf(KE / R)), '1A')]))

# KSQ10 中：剎車距離 d 對 v² 線圖
m, k = 75, 0.25
F = m / (2 * k)
d7 = k * 49
Q.append(sq(2, T,
    r'一名學生研究一輛單車（連騎手總質量 75 kg）在不同速率 $v$ 時的剎車距離 $d$，每次的剎車力都相同。圖 1 顯示 $d$ 對 $v^2$ 的線圖。',
    r'A student investigates the braking distance $d$ of a bicycle (total mass with rider 75 kg) at different speeds $v$, with the same braking force each time. Figure 1 shows the graph of $d$ against $v^2$.',
    [P(2, 3, r'利用功–能定理，解釋為何線圖是一條穿過原點的直線。', r'Using the work–energy theorem, explain why the graph is a straight line through the origin.',
       r'$Fd=\frac12mv^2$ \quad 1\\$F$ 和 $m$ 不變，$d=\dfrac{m}{2F}v^2$，所以 $d\propto v^2$ \quad 1',
       r'$Fd=\frac12mv^2$ \quad 1\\With $F$ and $m$ constant, $d=\dfrac{m}{2F}v^2$, so $d\propto v^2$ \quad 1', '1+1'),
     P(2, 3, r'利用線圖的斜率求剎車力。', r'Use the slope of the graph to find the braking force.',
       r'斜率 $=\dfrac{16}{64}=0.25$ s$^2$ m$^{-1}$ $=\dfrac{m}{2F}$ \quad 1M\\$F=\dfrac{75}{2(0.25)}=%s$ N \quad 1A' % sf(F),
       r'Slope $=\dfrac{16}{64}=0.25$ s$^2$ m$^{-1}$ $=\dfrac{m}{2F}$ \quad 1M\\$F=\dfrac{75}{2(0.25)}=%s$ N \quad 1A' % sf(F), '1M+1A'),
     P(1, 2, r'預測單車以 7.0 m s$^{-1}$ 行駛時的剎車距離。', r'Predict the braking distance when the bicycle travels at 7.0 m s$^{-1}$.',
       r'$v^2=49$，$d=0.25\times49=%s$ m \quad 1A' % sf(d7), r'$v^2=49$, $d=0.25\times49=%s$ m \quad 1A' % sf(d7), '1A')],
    **gfig(70, 18, 10, 2, (r'$v^2$ / m$^2$ s$^{-2}$', r'$v^2$ / m$^2$ s$^{-2}$'), (r'$d$ / m', r'$d$ / m'), [(0, 0), (68, 17)], s=0.5, ylab_every=1,
           extra=''.join(r'\fill (%.3f,%.3f) circle (1.8pt);' % (x / 10 * 0.5, 0.25 * x / 2 * 0.5) for x in (16, 32, 48, 64))),
    cap_zh='圖 1', cap_en='Figure 1'))

# ---------------- ke S ----------------
m, v = 0.27, 30
Q.append(s(1, T, 2, 3,
    r'一名排球員扣球，令一個質量為 0.27 kg、瞬時靜止的排球以 30 m s$^{-1}$ 的速率飛出。求球員的手對排球所作的功。',
    r'A volleyball player spikes a volleyball of mass 0.27 kg, momentarily at rest, so that it flies off at 30 m s$^{-1}$. Find the work done by the player’s hand on the ball.',
    r'功 $=$ 動能的增加 \quad 1M\\$=\frac12(0.27)(30)^2=%s$ J \quad 1A' % sf(0.5 * m * v ** 2),
    r'Work $=$ gain in KE \quad 1M\\$=\frac12(0.27)(30)^2=%s$ J \quad 1A' % sf(0.5 * m * v ** 2)))

Q.append(s(1, T, 2, 3,
    r'一名女孩站在滑板上，女孩連滑板的總質量為 50 kg，動能為 225 J。求她的速率。',
    r'A girl stands on a skateboard. The total mass of the girl and the skateboard is 50 kg and their kinetic energy is 225 J. Find her speed.',
    r'$\frac12(50)v^2=225$ \quad 1M\\$v=%s$ m s$^{-1}$ \quad 1A' % sf(math.sqrt(2 * 225 / 50), 2),
    r'$\frac12(50)v^2=225$ \quad 1M\\$v=%s$ m s$^{-1}$ \quad 1A' % sf(math.sqrt(2 * 225 / 50), 2)))

Q.append(s(1, T, 2, 3,
    r'一名跑手的速率原本是 4.0 m s$^{-1}$。他加速後，動能變為原來的 2.25 倍。求他的新速率。',
    r'A runner’s speed is originally 4.0 m s$^{-1}$. After he speeds up, his kinetic energy becomes 2.25 times the original. Find his new speed.',
    r'KE $\propto v^2$，$v^\prime=4.0\times\sqrt{2.25}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % sf(4 * 1.5, 2),
    r'KE $\propto v^2$, $v^\prime=4.0\times\sqrt{2.25}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % sf(4 * 1.5, 2)))

m, u0, F, d = 25, 2.0, 50, 9.0
v = math.sqrt(u0 ** 2 + 2 * F * d / m)
Q.append(s(2, T, 3, 4,
    r'一架質量為 25 kg 的手推車以 2.0 m s$^{-1}$ 在光滑水平面上移動。一個 50 N 的水平恆力沿運動方向推動手推車 9.0 m。求手推車的末速率。',
    r'A cart of mass 25 kg moves at 2.0 m s$^{-1}$ on a smooth horizontal surface. A constant horizontal force of 50 N pushes the cart 9.0 m in its direction of motion. Find the final speed of the cart.',
    r'最初動能 $=\frac12(25)(2.0)^2=50$ J；功 $=50\times9.0=450$ J \quad 1M\\$\frac12(25)v^2=50+450=500$ \quad 1M\\$v=%s$ m s$^{-1}$ \quad 1A' % sf(v),
    r'Initial KE $=\frac12(25)(2.0)^2=50$ J; work $=50\times9.0=450$ J \quad 1M\\$\frac12(25)v^2=50+450=500$ \quad 1M\\$v=%s$ m s$^{-1}$ \quad 1A' % sf(v)))

m, u0 = 0.80, 3.0
KE = 0.5 * m * u0 ** 2 + 2.0 * 1.5 - 3.0 * 1.0
v = math.sqrt(2 * KE / m)
Q.append(s(3, T, 3, 4,
    r'一架質量為 0.80 kg 的小車以 3.0 m s$^{-1}$ 在光滑水平路軌上移動。一個 2.0 N 的力沿運動方向作用於小車 1.5 m，然後一個 3.0 N、與運動方向相反的力作用於小車 1.0 m。求小車最後的速率。',
    r'A trolley of mass 0.80 kg moves at 3.0 m s$^{-1}$ on a smooth horizontal track. A force of 2.0 N acts on it in the direction of motion for 1.5 m, and then a force of 3.0 N opposite to the motion acts on it for 1.0 m. Find the final speed of the trolley.',
    r'最初動能 $=\frac12(0.80)(3.0)^2=3.6$ J \quad 1M\\合力作的總功 $=2.0(1.5)-3.0(1.0)=0$ \quad 1M\\動能不變，$v=%s$ m s$^{-1}$ \quad 1A' % sf(v, 2),
    r'Initial KE $=\frac12(0.80)(3.0)^2=3.6$ J \quad 1M\\Total work done $=2.0(1.5)-3.0(1.0)=0$ \quad 1M\\KE unchanged, so $v=%s$ m s$^{-1}$ \quad 1A' % sf(v, 2)))

mL, vL, mC = 12000, 20, 1500
vC = vL * math.sqrt(mL / mC)
Q.append(s(2, T, 2, 3,
    r'一輛質量為 12000 kg 的貨車以 20 m s$^{-1}$ 行駛。一輛質量為 1500 kg 的汽車要以多少 km h$^{-1}$ 的速率行駛，才會有與貨車相同的動能？',
    r'A lorry of mass 12000 kg travels at 20 m s$^{-1}$. At what speed, in km h$^{-1}$, must a car of mass 1500 kg travel to have the same kinetic energy as the lorry?',
    r'$\frac12(12000)(20)^2=\frac12(1500)v^2$，$v=%s$ m s$^{-1}$ \quad 1M\\$v=%s\times3.6=%s$ km h$^{-1}$ \quad 1A' % (sf(vC), sf(vC), sf(vC * 3.6)),
    r'$\frac12(12000)(20)^2=\frac12(1500)v^2$, $v=%s$ m s$^{-1}$ \quad 1M\\$v=%s\times3.6=%s$ km h$^{-1}$ \quad 1A' % (sf(vC), sf(vC), sf(vC * 3.6))))


# ---------------- 自我檢查 ----------------
def _selfcheck():
    for opts, cor, let in CHECK:
        assert opts['ABCD'.index(let)] == cor, (opts, cor, let)
        assert len(set(opts)) == 4, opts
    from collections import Counter
    kinds = Counter((q['topic'], q['kind']) for q in Q)
    want = {('loss', 'MC'): 17, ('loss', 'SQ'): 10, ('loss', 'S'): 7,
            ('power', 'MC'): 17, ('power', 'SQ'): 10, ('power', 'S'): 7,
            ('ke', 'MC'): 16, ('ke', 'SQ'): 10, ('ke', 'S'): 6}
    assert dict(kinds) == want, kinds
    for q in Q:
        if q['kind'] == 'MC':
            for k in ('opts', 'opts_zh', 'opts_en'):
                if k in q:
                    assert len(set(q[k])) == 4, q[k]
        if q['kind'] == 'SQ':
            assert 2 <= len(q['parts']) <= 4 and 2 <= sum(p['marks'] for p in q['parts']) <= 8, q['zh'][:30]
        if q['kind'] == 'S':
            assert 2 <= q['marks'] <= 3, q['zh'][:30]
    d = Counter(q['diff'] for q in Q)
    n = len(Q)
    assert n == 100
    assert 0.25 <= d[1] / n <= 0.35 and 0.45 <= d[2] / n <= 0.55 and 0.15 <= d[3] / n <= 0.25, d
    a = Counter(q['answer'] for q in Q if q['kind'] == 'MC')
    assert min(a.values()) >= 10, a
    nsq = [q for q in Q if q['kind'] == 'SQ']
    assert sum(1 for q in nsq if 'fig' in q or 'fig_zh' in q) * 2 >= len(nsq)
    return d, a


_RES = _selfcheck()
if __name__ == '__main__':
    print(_RES)
