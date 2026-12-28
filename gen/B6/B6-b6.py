# B6 新題批次 B6-b6：機械能守恆（cons）、功率（power）、效率（eff）
# 以生活情境應用題為主（升降機、單車、水力發電）
import math
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))

TOPICS = {
    'cons': {'zh': '機械能守恆', 'en': 'Conservation of mechanical energy'},
    'power': {'zh': '功率', 'en': 'Power'},
    'eff': {'zh': '效率', 'en': 'Efficiency'},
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
    coords = [(-0.5, Y[0]), (0.05, Y[0])] + list(zip(X, Y)) + [(xend, Y[-1])]
    b = PIC + ground(-0.6, xend + 0.2)
    b += r'\draw[very thick] plot[smooth,tension=0.55] coordinates {%s};' % ' '.join('(%.3f,%.3f)' % c for c in coords)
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


Q = []

# =====================================================================
# 機械能守恆（cons）：MC 17、SQ 10、S 7
# =====================================================================
T = 'cons'

# c1 易：單車由靜止滑下山坡
h = 12.0
v = math.sqrt(2 * g * h)
Q.append(mc(1, T,
    r'一名單車手在山坡頂由靜止開始，不踩踏板沿坡滑下。坡頂比坡底高 12 m。若不計摩擦及空氣阻力，單車手到達坡底時的速率是多少？' + G,
    r'A cyclist starts from rest at the top of a hill and freewheels down without pedalling. The top of the hill is 12 m above the bottom. Neglecting friction and air resistance, what is the speed of the cyclist at the bottom? ' + GE,
    u(v, r'm s$^{-1}$'), [u(math.sqrt(g * h), r'm s$^{-1}$'), u(2 * g * h, r'm s$^{-1}$'), u(v / 2, r'm s$^{-1}$')], 'C',
    r'$mgh=\frac{1}{2}mv^2$，$v=\sqrt{2gh}=\sqrt{2(9.81)(12)}=%s$ m s$^{-1}$。%s：漏了 2；%s：忘記開方；%s：誤把 $v$ 除以 2。' % (sf(v), sf(math.sqrt(g * h)), sf(2 * g * h), sf(v / 2)),
    r'$mgh=\frac{1}{2}mv^2$, so $v=\sqrt{2gh}=\sqrt{2(9.81)(12)}=%s$ m s$^{-1}$. %s: the factor 2 is missing; %s: the square root is not taken; %s: $v$ wrongly halved.' % (sf(v), sf(math.sqrt(g * h)), sf(2 * g * h), sf(v / 2)),
    **figs(hill, '12 m')))

# c2 易：單車滑下時能量變化（概念）
Q.append(mc(1, T,
    r'一名單車手不踩踏板沿一個斜坡滑下。若不計摩擦及空氣阻力，下列哪一項正確描述他在滑下期間的能量變化？',
    r'A cyclist freewheels down a slope without pedalling. Neglecting friction and air resistance, which of the following correctly describes the energy changes as he moves down the slope?',
    ('重力勢能減少，動能增加，兩者之和不變', 'The gravitational potential energy decreases, the kinetic energy increases, and their sum stays constant'),
    [('重力勢能及動能都增加', 'Both the gravitational potential energy and the kinetic energy increase'),
     ('重力勢能減少，動能增加，兩者之和不斷增加', 'The gravitational potential energy decreases, the kinetic energy increases, and their sum keeps increasing'),
     ('重力勢能不變，因為單車手的質量不變', 'The gravitational potential energy is unchanged because the mass of the cyclist is unchanged')], 'A',
    r'下降時 $h$ 減小，重力勢能 $mgh$ 減少；速率增加，動能增加。沒有摩擦，機械能守恆，所以減少的勢能全部變成動能，兩者之和不變。重力勢能取決於高度，不只取決於質量。',
    r'As he goes down, $h$ decreases so $mgh$ decreases, while the speed and hence the kinetic energy increase. With no friction, mechanical energy is conserved: all the loss in PE becomes KE, so the sum is constant. PE depends on height, not only on mass.'))

# c3 易：水沿水管流下（概念）
Q.append(mc(1, T,
    r'在一座水力發電站，水塘的水沿一條很長的水管流下至渦輪機。若不計水管的摩擦，水沿水管下降期間，下列哪一項正確？',
    r'In a hydroelectric power station, water from a reservoir flows down a long pipe to the turbine. Neglecting friction in the pipe, which of the following is correct while the water moves down the pipe?',
    ('水所減少的重力勢能等於它所增加的動能', 'The loss in gravitational potential energy of the water equals its gain in kinetic energy'),
    [('水所增加的動能大於它所減少的重力勢能', 'The gain in kinetic energy of the water is greater than its loss in gravitational potential energy'),
     ('水的動能保持不變，因為水管的粗幼不變', 'The kinetic energy of the water stays constant because the pipe has a uniform width'),
     ('水的重力勢能轉為電能', 'The gravitational potential energy of the water is converted into electrical energy')], 'B',
    r'沒有摩擦時機械能守恆，減少的重力勢能 = 增加的動能。動能不可能多於減少的勢能（能量不會無故產生）。水在水管內只是把勢能轉為動能，到了渦輪機及發電機才轉為電能。',
    r'With no friction, mechanical energy is conserved: loss in PE = gain in KE. The KE gained cannot exceed the PE lost (energy is not created). In the pipe the PE only becomes KE; it is converted into electrical energy later in the turbine and generator.'))

# c4 中：不同質量的單車手（判斷題）
Q.append(mc(2, T,
    r'兩名單車手 X 和 Y 連單車的總質量分別為 60 kg 和 90 kg。他們先後由同一山坡頂由靜止開始，不踩踏板滑到坡底。不計摩擦及空氣阻力。下列哪些敘述正確？\\(1) X 和 Y 到達坡底時的速率相同。\\(2) Y 到達坡底時的動能比 X 的大。\\(3) Y 在滑下期間所減少的重力勢能比 X 的大。',
    r'Two cyclists X and Y, with total masses (including bicycles) of 60 kg and 90 kg respectively, each start from rest at the top of the same hill and freewheel to the bottom. Neglect friction and air resistance. Which of the following statements are correct?\\(1) X and Y reach the bottom with the same speed.\\(2) Y has a greater kinetic energy than X at the bottom.\\(3) The loss in gravitational potential energy of Y is greater than that of X.',
    st('123'), [st('1'), st('12'), st('23')], 'D',
    r'(1) $v=\sqrt{2gh}$ 與質量無關，正確。(3) 勢能減少 $=mgh$，Y 的質量較大，減少較多，正確。(2) 動能 = 減少的勢能，所以 Y 的動能也較大，正確。',
    r'(1) $v=\sqrt{2gh}$ is independent of mass: correct. (3) Loss in PE $=mgh$, larger for the heavier Y: correct. (2) KE gained = PE lost, so Y also has the larger KE: correct.'))

# c5 中：起始有速率
v0, h = 4.0, 9.0
v = math.sqrt(v0 ** 2 + 2 * g * h)
v2 = math.sqrt(2 * g * h)
Q.append(mc(2, T,
    r'一名單車手以 4.0 m s$^{-1}$ 的速率經過山坡頂後停止踩踏板，沿坡滑下至比坡頂低 9.0 m 的坡底。不計摩擦及空氣阻力，他到達坡底時的速率是多少？' + G,
    r'A cyclist passes the top of a hill at 4.0 m s$^{-1}$ and then stops pedalling, freewheeling down to the bottom which is 9.0 m below the top. Neglecting friction and air resistance, what is his speed at the bottom? ' + GE,
    u(v, r'm s$^{-1}$'), [u(v2, r'm s$^{-1}$'), u(v2 + v0, r'm s$^{-1}$'), u(math.sqrt(2 * g * h - v0 ** 2), r'm s$^{-1}$')], 'D',
    r'$\frac{1}{2}mv^2=\frac{1}{2}mu^2+mgh$，$v=\sqrt{4.0^2+2(9.81)(9.0)}=%s$ m s$^{-1}$。%s：漏了起始動能；%s：把速率直接相加（應把 $v^2$ 相加）；%s：誤把起始動能減去。' % (sf(v), sf(v2), sf(v2 + v0), sf(math.sqrt(2 * g * h - v0 ** 2))),
    r'$\frac{1}{2}mv^2=\frac{1}{2}mu^2+mgh$, $v=\sqrt{4.0^2+2(9.81)(9.0)}=%s$ m s$^{-1}$. %s: initial KE ignored; %s: speeds added directly (it is $v^2$ that adds); %s: initial KE subtracted.' % (sf(v), sf(v2), sf(v2 + v0), sf(math.sqrt(2 * g * h - v0 ** 2)))))

# c6 易：單車衝上斜坡可升多高
v0 = 8.0
h = v0 ** 2 / (2 * g)
Q.append(mc(1, T,
    r'一名單車手以 8.0 m s$^{-1}$ 的速率到達一個斜坡的坡底，然後停止踩踏板，靠慣性沿坡向上滑行。若不計摩擦及空氣阻力，他最多可上升多少豎直高度？' + G,
    r'A cyclist reaches the foot of a slope at 8.0 m s$^{-1}$ and then stops pedalling, coasting up the slope. Neglecting friction and air resistance, what is the maximum vertical height he can rise? ' + GE,
    u(h, 'm'), [u(v0 / (2 * g), 'm'), u(v0 ** 2 / g, 'm'), u(v0 ** 2 / 2, 'm')], 'D',
    r'$\frac{1}{2}mv^2=mgh$，$h=\dfrac{v^2}{2g}=\dfrac{8.0^2}{2(9.81)}=%s$ m。%s m：忘記把 $v$ 平方；%s m：漏了 $\frac{1}{2}$；%s m：漏除 $g$。' % (sf(h), sf(v0 / (2 * g)), sf(v0 ** 2 / g), sf(v0 ** 2 / 2)),
    r'$\frac{1}{2}mv^2=mgh$, $h=\dfrac{v^2}{2g}=\dfrac{8.0^2}{2(9.81)}=%s$ m. %s m: $v$ not squared; %s m: the $\frac{1}{2}$ is missing; %s m: not divided by $g$.' % (sf(h), sf(v0 / (2 * g)), sf(v0 ** 2 / g), sf(v0 ** 2 / 2))))

# c7 易：水管出口最大速率
h = 120
v = math.sqrt(2 * g * h)
Q.append(mc(1, T,
    r'一座水力發電站的水塘水面比水管出口高 120 m。若水由靜止開始流下，且不計所有能量損失，水到達水管出口時的速率是多少？' + G,
    r'The water surface of the reservoir of a hydroelectric power station is 120 m above the outlet of a pipe. If the water starts from rest and all energy losses are neglected, what is the speed of the water at the outlet? ' + GE,
    u(v, r'm s$^{-1}$'), [u(math.sqrt(2 * h), r'm s$^{-1}$'), u(math.sqrt(g * h), r'm s$^{-1}$'), u(2 * g * h, r'm s$^{-1}$')], 'D',
    r'$v=\sqrt{2gh}=\sqrt{2(9.81)(120)}=%s$ m s$^{-1}$。%s：漏了 $g$；%s：漏了 2；%s：沒有開方。' % (sf(v), sf(math.sqrt(2 * h)), sf(math.sqrt(g * h)), sf(2 * g * h)),
    r'$v=\sqrt{2gh}=\sqrt{2(9.81)(120)}=%s$ m s$^{-1}$. %s: $g$ omitted; %s: the factor 2 omitted; %s: square root not taken.' % (sf(v), sf(math.sqrt(2 * h)), sf(math.sqrt(g * h)), sf(2 * g * h)),
    **figs(dam, '120 m')))

# c8 中：過山車路軌 A→C
hA, hB, hC = 30, 5, 18
vC = math.sqrt(2 * g * (hA - hC))
Q.append(mc(2, T,
    r'一輛過山車由路軌上的 A 點由靜止開始滑下，經過 B 點後到達 C 點，如圖所示。圖中標示了各點離地面的高度。不計摩擦及空氣阻力，過山車經過 C 點時的速率是多少？' + G,
    r'A roller-coaster car starts from rest at point A on a track and passes B and then C, as shown. The heights of the points above the ground are marked. Neglecting friction and air resistance, what is the speed of the car at C? ' + GE,
    u(vC, r'm s$^{-1}$'), [u(math.sqrt(2 * g * hC), r'm s$^{-1}$'), u(math.sqrt(2 * g * (hA - hB)), r'm s$^{-1}$'), u(math.sqrt(2 * g * hA), r'm s$^{-1}$')], 'C',
    r'由 A 至 C 下降了 $30-18=12$ m：$v_C=\sqrt{2(9.81)(12)}=%s$ m s$^{-1}$。A、D：誤用 C 的高度 18 m 或 A 的高度 30 m 作下降高度；B：算了 B 點的速率。' % sf(vC),
    r'From A to C the car drops $30-18=12$ m: $v_C=\sqrt{2(9.81)(12)}=%s$ m s$^{-1}$. A, D: the height of C (18 m) or of A (30 m) used as the drop; B: the speed at B was found.' % sf(vC),
    **figs(track, [('A', hA), ('B', hB), ('C', hC)], xs=2.0)))

# c9 中：拆樓鐵球中途速率
h0, h1 = 1.8, 0.6
v = math.sqrt(2 * g * (h0 - h1))
Q.append(mc(2, T,
    r'一個用來拆卸建築物的鐵球以鋼纜懸掛在起重機上。鐵球被拉到比最低點高 1.8 m 的位置後由靜止釋放。不計空氣阻力，鐵球經過比最低點高 0.60 m 的位置時，速率是多少？' + G,
    r'A wrecking ball used for demolishing buildings hangs from a crane by a steel cable. The ball is pulled to a position 1.8 m above its lowest point and released from rest. Neglecting air resistance, what is the speed of the ball when it passes a position 0.60 m above the lowest point? ' + GE,
    u(v, r'm s$^{-1}$'), [u(math.sqrt(2 * g * h0), r'm s$^{-1}$'), u(math.sqrt(2 * g * h1), r'm s$^{-1}$'), u(math.sqrt(2 * g * (h0 + h1)), r'm s$^{-1}$')], 'C',
    r'下降高度 $=1.8-0.60=1.2$ m，$v=\sqrt{2(9.81)(1.2)}=%s$ m s$^{-1}$。A：最低點的速率；B：誤用 0.60 m 作下降高度；D：把兩個高度相加。' % sf(v),
    r'Height dropped $=1.8-0.60=1.2$ m, $v=\sqrt{2(9.81)(1.2)}=%s$ m s$^{-1}$. A: the speed at the lowest point; B: 0.60 m used as the drop; D: the two heights added.' % sf(v)))

# c10 中：判斷題，光滑斜面
Q.append(mc(2, T,
    r'一個物體由靜止開始沿一個光滑斜面滑下。設物體下降的豎直距離為 $d$。下列哪些敘述正確？\\(1) 物體的動能與 $d$ 成正比。\\(2) 物體的速率與 $d$ 成正比。\\(3) 物體的動能與重力勢能之和保持不變。',
    r'An object starts from rest and slides down a smooth slope. Let $d$ be the vertical distance it has descended. Which of the following statements are correct?\\(1) The kinetic energy of the object is directly proportional to $d$.\\(2) The speed of the object is directly proportional to $d$.\\(3) The sum of the kinetic energy and the gravitational potential energy of the object stays constant.',
    st('13'), [st('12'), st('3'), st('123')], 'B',
    r'動能 = 減少的勢能 $=mgd$，與 $d$ 成正比，(1) 正確。$v=\sqrt{2gd}$，$v$ 與 $\sqrt{d}$ 成正比而不是與 $d$ 成正比，(2) 錯。斜面光滑，機械能守恆，(3) 正確。',
    r'KE = PE lost $=mgd$, proportional to $d$: (1) correct. $v=\sqrt{2gd}$ is proportional to $\sqrt{d}$, not to $d$: (2) wrong. The slope is smooth, so mechanical energy is conserved: (3) correct.'))

# c11 中：滑板 U 形台
v0, h = 6.0, 1.5
v = math.sqrt(v0 ** 2 - 2 * g * h)
Q.append(mc(2, T,
    r'一名玩滑板的人以 6.0 m s$^{-1}$ 的速率經過一個 U 形滑板台的最低點，然後沿台的一邊向上滑。台邊比最低點高 1.5 m。不計摩擦及空氣阻力，他到達台邊時的速率是多少？' + G,
    r'A skateboarder passes the lowest point of a U-shaped ramp at 6.0 m s$^{-1}$ and then moves up one side. The rim of the ramp is 1.5 m above the lowest point. Neglecting friction and air resistance, what is his speed at the rim? ' + GE,
    u(v, r'm s$^{-1}$'), [u(math.sqrt(v0 ** 2 + 2 * g * h), r'm s$^{-1}$'), u(v0 - math.sqrt(2 * g * h), r'm s$^{-1}$'), u(v0 ** 2 - 2 * g * h, r'm s$^{-1}$')], 'D',
    r'$\frac{1}{2}v^2=\frac{1}{2}u^2-gh$，$v=\sqrt{6.0^2-2(9.81)(1.5)}=%s$ m s$^{-1}$。A：把勢能加入而不是減去；B：直接把速率相減；C：沒有開方。' % sf(v),
    r'$\frac{1}{2}v^2=\frac{1}{2}u^2-gh$, $v=\sqrt{6.0^2-2(9.81)(1.5)}=%s$ m s$^{-1}$. A: PE added instead of subtracted; B: speeds subtracted directly; C: square root not taken.' % sf(v)))

# c12 難：KE = 3 PE 的高度
H = 24.0
h = H / 4
Q.append(mc(3, T,
    r'一個花盆由一座大廈離地面 24 m 的窗台由靜止跌下。取地面的重力勢能為零，不計空氣阻力。花盆在離地面多高時，它的動能是其重力勢能的三倍？',
    r'A flower pot falls from rest from a window ledge 24 m above the ground. Take the gravitational potential energy at the ground to be zero and neglect air resistance. At what height above the ground is the kinetic energy of the pot three times its gravitational potential energy?',
    u(h, 'm', 2), [u(H / 3, 'm', 2), u(H / 2, 'm', 2), u(3 * H / 4, 'm', 2)], 'C',
    r'總機械能 $=mgH$。在高度 $h$：$\text{KE}=3\,\text{PE}$，所以 $mgH=\text{PE}+\text{KE}=4mgh$，$h=\dfrac{H}{4}=%s$ m。A：KE = 2 PE 的高度；B：KE = PE 的高度；D：誤把下降距離當作離地高度（此時 PE = 3 KE）。' % sf(h, 2),
    r'Total mechanical energy $=mgH$. At height $h$, $\text{KE}=3\,\text{PE}$, so $mgH=\text{PE}+\text{KE}=4mgh$ and $h=\dfrac{H}{4}=%s$ m. A: where KE = 2 PE; B: where KE = PE; D: the distance fallen taken as the height (there PE = 3 KE).' % sf(h, 2)))

# c13 中：單車手到坡底的動能
m, v0, h = 75, 3.0, 8.0
K = 0.5 * m * v0 ** 2 + m * g * h
Q.append(mc(2, T,
    r'一名單車手連單車的總質量為 75 kg。他以 3.0 m s$^{-1}$ 的速率經過坡頂後不踩踏板，滑到比坡頂低 8.0 m 的坡底。不計摩擦及空氣阻力，他在坡底的動能是多少？' + G,
    r'A cyclist with a total mass (including the bicycle) of 75 kg passes the top of a hill at 3.0 m s$^{-1}$ and freewheels to the bottom, 8.0 m below the top. Neglecting friction and air resistance, what is his kinetic energy at the bottom? ' + GE,
    u(K, 'J'), [u(m * g * h, 'J'), u(m * g * h - 0.5 * m * v0 ** 2, 'J'), u(m * g * h + m * v0 ** 2, 'J')], 'B',
    r'坡底動能 = 起始動能 + 減少的勢能 $=\frac{1}{2}(75)(3.0)^2+(75)(9.81)(8.0)=%s+%s=%s$ J。A：漏了起始動能；C：把起始動能減去；D：起始動能漏了 $\frac{1}{2}$。' % (sf(0.5 * m * v0 ** 2, 4), sf(m * g * h, 4), sf(K)),
    r'KE at the bottom = initial KE + PE lost $=\frac{1}{2}(75)(3.0)^2+(75)(9.81)(8.0)=%s+%s=%s$ J. A: initial KE ignored; C: initial KE subtracted; D: the $\frac{1}{2}$ missing in the initial KE.' % (sf(0.5 * m * v0 ** 2, 4), sf(m * g * h, 4), sf(K))))

# c14 難：升降機與平衡重物
mc_, mw, d = 750, 850, 2.5
dPE = (mw - mc_) * g * d
v = math.sqrt(2 * dPE / (mc_ + mw))
w1 = math.sqrt(2 * g * d)
w2 = math.sqrt(2 * dPE / mw)
w3 = math.sqrt(2 * dPE / mc_)
Q.append(mc(3, T,
    r'圖中的升降機廂（質量 750 kg）及平衡重物（質量 850 kg）由一條繞過頂部滑輪的鋼纜連接。在一次測試中，電動機關掉，制動器鬆開，系統由靜止開始運動。不計摩擦、空氣阻力及鋼纜和滑輪的質量。平衡重物下降 2.5 m 時，升降機廂的速率是多少？' + G,
    r'In the figure, a lift car (mass 750 kg) and a counterweight (mass 850 kg) are connected by a cable passing over a pulley at the top. In a test, the motor is switched off and the brake is released, so the system starts moving from rest. Neglect friction, air resistance and the masses of the cable and the pulley. What is the speed of the lift car when the counterweight has descended 2.5 m? ' + GE,
    u(v, r'm s$^{-1}$'), [u(w1, r'm s$^{-1}$'), u(w2, r'm s$^{-1}$'), u(w3, r'm s$^{-1}$')], 'C',
    r'系統減少的勢能 $=(850-750)(9.81)(2.5)=%s$ J，等於兩者增加的總動能 $\frac{1}{2}(750+850)v^2$，$v=%s$ m s$^{-1}$。A：當作單一物體自由下落；B：只計平衡重物的動能；D：只計升降機廂的動能。' % (sf(dPE, 4), sf(v)),
    r'PE lost by the system $=(850-750)(9.81)(2.5)=%s$ J, which equals the total KE gained $\frac{1}{2}(750+850)v^2$, so $v=%s$ m s$^{-1}$. A: treated as a single body falling freely; B: only the KE of the counterweight counted; D: only the KE of the car counted.' % (sf(dPE, 4), sf(v)),
    **figs(lift, cw=True, labs={'car': '750 kg', 'cw': '850 kg'})))

# c15 中：過山車判斷題
Q.append(mc(2, T,
    r'一輛過山車由光滑路軌上最高的 A 點由靜止開始滑下。不計空氣阻力。下列哪些敘述正確？\\(1) 過山車不能越過一個比 A 點高的山丘。\\(2) 過山車在路軌上某一點的速率只取決於該點比 A 點低多少。\\(3) 載客愈多，過山車到達最低點時的速率愈大。',
    r'A roller-coaster car starts from rest at the highest point A of a smooth track. Neglect air resistance. Which of the following statements are correct?\\(1) The car cannot pass over a hump higher than A.\\(2) The speed of the car at a point on the track depends only on how far that point is below A.\\(3) The more passengers there are, the greater the speed of the car at the lowest point.',
    st('12'), [st('1'), st('13'), st('23')], 'A',
    r'(1) 機械能守恆，過山車最多只能回到 A 的高度，正確。(2) $v=\sqrt{2g\Delta h}$，$\Delta h$ 為該點比 A 低的高度，與路徑形狀無關，正確。(3) 速率與質量無關，錯。',
    r'(1) Mechanical energy is conserved, so the car can rise at most to the height of A: correct. (2) $v=\sqrt{2g\Delta h}$ where $\Delta h$ is the height below A, independent of the track shape: correct. (3) The speed does not depend on the mass: wrong.'))

# c16 易：水塘為何建在高處
Q.append(mc(1, T,
    r'水力發電站的水塘通常建在比發電站高很多的地方。主要原因是甚麼？',
    r'The reservoir of a hydroelectric power station is usually built at a place much higher than the power station. What is the main reason?',
    ('每千克水下降到發電站時可減少較多重力勢能，轉為較多動能', 'Each kilogram of water loses more gravitational potential energy on its way down to the station, giving more kinetic energy'),
    [('高處的水溫度較低，內能較多', 'Water at a high place is colder and has more internal energy'),
     ('水在高處的質量較大', 'Water has a greater mass at a high place'),
     ('高處的水所受的重力較小，較易流動', 'Water at a high place experiences a smaller gravitational force, so it flows more easily')], 'A',
    r'每千克水減少的重力勢能 $=gh$，$h$ 愈大，水到達渦輪機時的動能愈大，可轉為的電能愈多。質量不隨高度改變；在地面附近 $g$ 可當作不變；水溫與此無關。',
    r'The PE lost per kilogram is $gh$; the larger $h$, the more KE the water has at the turbine and the more electrical energy can be produced. Mass does not change with height; $g$ is practically constant near the Earth’s surface; water temperature is irrelevant.'))

# c17 難：噴水嘴斜向噴出（與方向無關）
v0, h = 9.0, 2.5
v = math.sqrt(v0 ** 2 + 2 * g * h)
Q.append(mc(3, T,
    r'噴水池的一個噴嘴比池面高 2.5 m，把水以 9.0 m s$^{-1}$ 的速率向斜上方噴出。不計空氣阻力，水落到池面時的速率是多少？' + G,
    r'A nozzle of a fountain is 2.5 m above the surface of the pool. It shoots water obliquely upwards at 9.0 m s$^{-1}$. Neglecting air resistance, what is the speed of the water when it reaches the pool surface? ' + GE,
    u(v, r'm s$^{-1}$'), [u(v0 + math.sqrt(2 * g * h), r'm s$^{-1}$'), u(math.sqrt(v0 ** 2 - 2 * g * h), r'm s$^{-1}$'), ('須知道噴出方向與水平所成的角才可計算', 'It cannot be found without knowing the angle of projection')], 'B',
    r'能量是純量，與方向無關：$\frac{1}{2}v^2=\frac{1}{2}(9.0)^2+(9.81)(2.5)$，$v=%s$ m s$^{-1}$。A：把速率直接相加；C：把勢能減去；D：機械能守恆不需知道方向。' % sf(v),
    r'Energy is a scalar and does not depend on direction: $\frac{1}{2}v^2=\frac{1}{2}(9.0)^2+(9.81)(2.5)$, $v=%s$ m s$^{-1}$. A: speeds added directly; C: PE subtracted; D: conservation of energy does not need the direction.' % sf(v)))

# ---------------- cons SQ ----------------
# CS1 易：單車滑下山坡
m, h = 70, 15.0
dP = m * g * h
v = math.sqrt(2 * g * h)
Q.append(sq(1, T,
    r'一名單車手連單車的總質量為 70 kg。他在山坡頂 P 由靜止開始，不踩踏板滑至坡底 Q，P 比 Q 高 15 m，如圖所示。' + G,
    r'A cyclist with a total mass (including the bicycle) of 70 kg starts from rest at the top P of a hill and freewheels without pedalling to the bottom Q. P is 15 m above Q, as shown. ' + GE,
    [P(2, 2, r'求由 P 至 Q 單車手所減少的重力勢能。', r'Find the loss in gravitational potential energy of the cyclist from P to Q.',
       r'$\Delta\text{PE}=mgh=(70)(9.81)(15)$ \quad 1M\\$=%s$ J \quad 1A' % sf(dP),
       r'$\Delta\text{PE}=mgh=(70)(9.81)(15)$ \quad 1M\\$=%s$ J \quad 1A' % sf(dP), '1M+1A'),
     P(2, 2, r'假設沒有摩擦及空氣阻力，求單車手到達 Q 時的速率。', r'Assuming no friction and air resistance, find the speed of the cyclist at Q.',
       r'$\frac{1}{2}(70)v^2=%s$ \quad 1M\\$v=%s$ m s$^{-1}$ \quad 1A' % (sf(dP), sf(v)),
       r'$\frac{1}{2}(70)v^2=%s$ \quad 1M\\$v=%s$ m s$^{-1}$ \quad 1A' % (sf(dP), sf(v)), '1M+1A'),
     P(1, 2, r'實際上單車手在 Q 的速率比 (b) 的答案小。解釋原因。', r'In practice the speed of the cyclist at Q is smaller than the answer in (b). Explain why.',
       r'有摩擦及空氣阻力，部分重力勢能轉為內能（熱）及聲能，轉為動能的能量較少。 \quad 1',
       r'Friction and air resistance convert part of the PE into internal energy (heat) and sound, so less becomes KE. \quad 1', '1')],
    **figs(hill, '15 m')))

# CS2 中：過山車路軌
hA, hB, hC, hD = 35, 0, 20, 38
vB = math.sqrt(2 * g * hA)
vC = math.sqrt(2 * g * (hA - hC))
Q.append(sq(2, T,
    r'一輛過山車由路軌上的 A 點由靜止開始滑下，路軌上的 B、C、D 點及它們離地面的高度如圖所示。不計摩擦及空氣阻力。' + G,
    r'A roller-coaster car starts from rest at point A on a track. Points B, C and D on the track and their heights above the ground are shown. Neglect friction and air resistance. ' + GE,
    [P(2, 2, r'求過山車經過 B 點時的速率。', r'Find the speed of the car at B.',
       r'$\frac{1}{2}mv_B^2=mg(35)$ \quad 1M\\$v_B=%s$ m s$^{-1}$ \quad 1A' % sf(vB),
       r'$\frac{1}{2}mv_B^2=mg(35)$ \quad 1M\\$v_B=%s$ m s$^{-1}$ \quad 1A' % sf(vB), '1M+1A'),
     P(2, 2, r'求過山車經過 C 點時的速率。', r'Find the speed of the car at C.',
       r'$\frac{1}{2}mv_C^2=mg(35-20)$ \quad 1M\\$v_C=%s$ m s$^{-1}$ \quad 1A' % sf(vC),
       r'$\frac{1}{2}mv_C^2=mg(35-20)$ \quad 1M\\$v_C=%s$ m s$^{-1}$ \quad 1A' % sf(vC), '1M+1A'),
     P(2, 2, r'過山車能否到達 D 點？解釋你的答案。', r'Can the car reach D? Explain your answer.',
       r'不能。 \quad 1\\D 比 A 高，到達 D 所需的重力勢能大於過山車的總機械能（機械能守恆，最多只能升回 A 的高度）。 \quad 1',
       r'No. \quad 1\\D is higher than A; the PE needed at D exceeds the total mechanical energy of the car (energy is conserved, so it can rise at most to the height of A). \quad 1', '1+1')],
    **figs(track, [('A', hA), ('B', hB), ('C', hC), ('D', hD)], hlabs=['35 m', '', '20 m', '38 m'], xs=1.8)))

# CS3 中：單車滑下長斜路的數據表
ds = [5.0, 10.0, 15.0, 20.0]
vs = [9.6, 13.4, 16.2, 18.5]
vp = math.sqrt(2 * g * 20)
pct = 0.5 * 18.5 ** 2 / (g * 20) * 100
Q.append(sq(2, T,
    r'一名單車手由一條長斜路的頂端由靜止開始，不踩踏板沿路滑下。單車上的速度計記錄了他在不同位置的速率 $v$，下表列出這些位置比頂端低的豎直距離 $d$ 及對應的 $v$。' + G,
    r'A cyclist starts from rest at the top of a long sloping road and freewheels down without pedalling. The speedometer on the bicycle records his speed $v$ at different positions. The table lists the vertical distance $d$ of each position below the top and the corresponding $v$. ' + GE,
    [P(2, 2, r'若沒有任何阻力，求單車手在 $d=20.0$ m 時的速率。', r'If there were no resistance at all, find the speed of the cyclist at $d=20.0$ m.',
       r'$\frac{1}{2}mv^2=mgd$，$v=\sqrt{2(9.81)(20.0)}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % sf(vp),
       r'$\frac{1}{2}mv^2=mgd$, $v=\sqrt{2(9.81)(20.0)}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % sf(vp), '1M+1A'),
     P(2, 3, r'利用表中 $d=20.0$ m 的數據，求單車手減少的重力勢能中有多少百分率轉為動能。', r'Using the data for $d=20.0$ m in the table, find the percentage of the loss in gravitational potential energy of the cyclist that has become kinetic energy.',
       r'每千克：$\text{KE}=\frac{1}{2}(18.5)^2=%s$ J，$\Delta\text{PE}=(9.81)(20.0)=%s$ J \quad 1M\\百分率 $=%s%%$ \quad 1A' % (sf(0.5 * 18.5 ** 2, 4), sf(g * 20, 4), sf(pct)),
       r'Per kg: $\text{KE}=\frac{1}{2}(18.5)^2=%s$ J, $\Delta\text{PE}=(9.81)(20.0)=%s$ J \quad 1M\\Percentage $=%s%%$ \quad 1A' % (sf(0.5 * 18.5 ** 2, 4), sf(g * 20, 4), sf(pct)), '1M+1A'),
     P(1, 2, r'其餘的能量變成甚麼？寫出一種。', r'What has happened to the rest of the energy? State one form.',
       r'因空氣阻力及摩擦而變成內能（或聲能）。 \quad 1', r'It has become internal energy (or sound) due to air resistance and friction. \quad 1', '1')],
    **tablefig([('$d$ / m', ['%.1f' % x for x in ds]), (r'$v$ / m s$^{-1}$', ['%.1f' % x for x in vs])],
               [('$d$ / m', ['%.1f' % x for x in ds]), (r'$v$ / m s$^{-1}$', ['%.1f' % x for x in vs])], hw=2.4)))

# CS4 中：水力發電水管
h, va = 150, 45.0
vmax = math.sqrt(2 * g * h)
frac = 0.5 * va ** 2 / (g * h) * 100
Q.append(sq(2, T,
    r'在一座水力發電站，水塘水面比水管底部的渦輪機高 150 m，如圖所示。水在水塘水面時可視為靜止。' + G,
    r'In a hydroelectric power station, the water surface of the reservoir is 150 m above the turbine at the bottom of a pipe, as shown. The water at the reservoir surface may be taken to be at rest. ' + GE,
    [P(1, 1, r'水沿水管流下時，主要的能量轉換是甚麼？', r'What is the main energy conversion as the water flows down the pipe?',
       r'重力勢能轉為動能。 \quad 1', r'Gravitational potential energy is converted into kinetic energy. \quad 1', '1'),
     P(2, 2, r'若不計所有能量損失，求水到達渦輪機時的最大可能速率。', r'Neglecting all energy losses, find the maximum possible speed of the water when it reaches the turbine.',
       r'$v=\sqrt{2gh}=\sqrt{2(9.81)(150)}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % sf(vmax),
       r'$v=\sqrt{2gh}=\sqrt{2(9.81)(150)}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % sf(vmax), '1M+1A'),
     P(2, 3, r'實際上水到達渦輪機時的速率為 45.0 m s$^{-1}$。求每千克水所減少的重力勢能中，有多少百分率轉為水的動能。', r'In fact the water reaches the turbine at 45.0 m s$^{-1}$. Find the percentage of the loss in gravitational potential energy of each kilogram of water that becomes its kinetic energy.',
       r'每千克：$\text{KE}=\frac{1}{2}(45.0)^2=%s$ J，$\Delta\text{PE}=(9.81)(150)=%s$ J \quad 1M\\百分率 $=%s%%$ \quad 1A' % (sf(0.5 * va ** 2, 4), sf(g * h, 4), sf(frac)),
       r'Per kg: $\text{KE}=\frac{1}{2}(45.0)^2=%s$ J, $\Delta\text{PE}=(9.81)(150)=%s$ J \quad 1M\\Percentage $=%s%%$ \quad 1A' % (sf(0.5 * va ** 2, 4), sf(g * h, 4), sf(frac)), '1M+1A')],
    **figs(dam, '150 m')))

# CS5 難：升降機與平衡重物
mcar, mw, d = 600, 700, 3.0
dPE = (mw - mcar) * g * d
v = math.sqrt(2 * dPE / (mcar + mw))
Q.append(sq(3, T,
    r'一部升降機的升降機廂（質量 600 kg）及平衡重物（質量 700 kg）由一條繞過頂部滑輪的鋼纜連接，如圖所示。在一次維修測試中，電動機與滑輪分開，系統由靜止開始運動，升降機廂向上升。不計摩擦、空氣阻力及鋼纜和滑輪的質量。' + G,
    r'The lift car (mass 600 kg) and the counterweight (mass 700 kg) of a lift are connected by a cable passing over a pulley at the top, as shown. In a maintenance test, the motor is disconnected from the pulley and the system starts moving from rest, with the lift car rising. Neglect friction, air resistance and the masses of the cable and the pulley. ' + GE,
    [P(2, 3, r'當升降機廂上升 3.0 m 時，求整個系統的重力勢能的改變。', r'When the lift car has risen 3.0 m, find the change in gravitational potential energy of the whole system.',
       r'升降機廂增加 $(600)(9.81)(3.0)=%s$ J，平衡重物減少 $(700)(9.81)(3.0)=%s$ J \quad 1M\\系統的重力勢能減少 $%s$ J \quad 1A' % (sf(mcar * g * d, 4), sf(mw * g * d, 4), sf(dPE)),
       r'Car gains $(600)(9.81)(3.0)=%s$ J; counterweight loses $(700)(9.81)(3.0)=%s$ J \quad 1M\\The PE of the system decreases by $%s$ J \quad 1A' % (sf(mcar * g * d, 4), sf(mw * g * d, 4), sf(dPE)), '1M+1A'),
     P(2, 3, r'求此時升降機廂的速率。', r'Find the speed of the lift car at that moment.',
       r'$\frac{1}{2}(600+700)v^2=%s$ \quad 1M\\$v=%s$ m s$^{-1}$ \quad 1A' % (sf(dPE), sf(v)),
       r'$\frac{1}{2}(600+700)v^2=%s$ \quad 1M\\$v=%s$ m s$^{-1}$ \quad 1A' % (sf(dPE), sf(v)), '1M+1A'),
     P(2, 2, r'解釋為何升降機裝有平衡重物，可以減少電動機在載客上升時所需做的功。', r'Explain why fitting a counterweight reduces the work the motor has to do when carrying passengers upwards.',
       r'升降機廂上升時平衡重物下降，平衡重物減少的重力勢能提供了升降機廂增加的大部分重力勢能， \quad 1\\電動機只需提供兩者勢能改變的差額。 \quad 1',
       r'As the car rises, the counterweight falls; the PE lost by the counterweight supplies most of the PE gained by the car, \quad 1\\so the motor only needs to supply the difference. \quad 1', '1+1')],
    **figs(lift, cw=True, labs={'car': '600 kg', 'cw': '700 kg'})))

# CS6 中：單車衝上小山丘
v0, h = 9.0, 2.5
vQ = math.sqrt(v0 ** 2 - 2 * g * h)
vmin = math.sqrt(2 * g * h)
Q.append(sq(2, T,
    r'一名單車手以 9.0 m s$^{-1}$ 的速率經過水平路面上的 P 點，然後停止踩踏板，靠慣性駛上一個小山丘，山丘頂 Q 比路面高 2.5 m，如圖所示。不計摩擦及空氣阻力。' + G,
    r'A cyclist passes point P on a level road at 9.0 m s$^{-1}$ and then stops pedalling, coasting over a small hump. The top Q of the hump is 2.5 m above the road, as shown. Neglect friction and air resistance. ' + GE,
    [P(2, 2, r'求單車手經過 Q 時的速率。', r'Find the speed of the cyclist at Q.',
       r'$\frac{1}{2}v_Q^2=\frac{1}{2}(9.0)^2-(9.81)(2.5)$ \quad 1M\\$v_Q=%s$ m s$^{-1}$ \quad 1A' % sf(vQ),
       r'$\frac{1}{2}v_Q^2=\frac{1}{2}(9.0)^2-(9.81)(2.5)$ \quad 1M\\$v_Q=%s$ m s$^{-1}$ \quad 1A' % sf(vQ), '1M+1A'),
     P(2, 2, r'求單車手在 P 點所需的最低速率，才可剛好到達 Q。', r'Find the minimum speed at P for the cyclist to just reach Q.',
       r'到達 Q 時速率為零：$\frac{1}{2}v^2=(9.81)(2.5)$ \quad 1M\\$v=%s$ m s$^{-1}$ \quad 1A' % sf(vmin),
       r'Speed at Q is zero: $\frac{1}{2}v^2=(9.81)(2.5)$ \quad 1M\\$v=%s$ m s$^{-1}$ \quad 1A' % sf(vmin), '1M+1A'),
     P(2, 2, r'若單車手背上一個重背包（總質量增加），而在 P 點的速率仍是 9.0 m s$^{-1}$，他在 Q 點的速率會怎樣？解釋你的答案。', r'If the cyclist carries a heavy backpack (so the total mass increases) and his speed at P is still 9.0 m s$^{-1}$, how would his speed at Q change? Explain.',
       r'不變。 \quad 1\\能量方程 $\frac{1}{2}mv_Q^2=\frac{1}{2}mu^2-mgh$ 中每項都有 $m$，可以消去，速率與質量無關。 \quad 1',
       r'Unchanged. \quad 1\\Every term in $\frac{1}{2}mv_Q^2=\frac{1}{2}mu^2-mgh$ contains $m$, which cancels; the speed is independent of mass. \quad 1', '1+1')],
    **figs(hump, '2.5 m', '9.0 m s$^{-1}$')))

# CS7 中：滑雪跳台
H, hl = 50, 8.0
vb = math.sqrt(2 * g * H)
vt = math.sqrt(2 * g * (H - hl))
Q.append(sq(2, T,
    r'一名滑雪者由一條滑雪跳台的頂端由靜止開始滑下。跳台頂端比跳台最低點高 50 m；跳台末端的起跳點比最低點高 8.0 m。不計摩擦及空氣阻力。' + G,
    r'A ski jumper starts from rest at the top of a ski-jump ramp. The top is 50 m above the lowest point of the ramp; the take-off point at the end of the ramp is 8.0 m above the lowest point. Neglect friction and air resistance. ' + GE,
    [P(2, 2, r'求滑雪者到達跳台最低點時的速率。', r'Find the speed of the skier at the lowest point of the ramp.',
       r'$v=\sqrt{2(9.81)(50)}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % sf(vb),
       r'$v=\sqrt{2(9.81)(50)}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % sf(vb), '1M+1A'),
     P(2, 2, r'求滑雪者在起跳點的速率。', r'Find the speed of the skier at the take-off point.',
       r'由頂端下降 $50-8.0=42$ m \quad 1M\\$v=\sqrt{2(9.81)(42)}=%s$ m s$^{-1}$ \quad 1A' % sf(vt),
       r'Drop from the top $=50-8.0=42$ m \quad 1M\\$v=\sqrt{2(9.81)(42)}=%s$ m s$^{-1}$ \quad 1A' % sf(vt), '1M+1A'),
     P(1, 2, r'另一名較重的滑雪者由同一位置靜止開始滑下。他在起跳點的速率與 (b) 的答案比較會怎樣？', r'A heavier skier starts from rest at the same position. How does his speed at the take-off point compare with the answer to (b)?',
       r'相同，因為 $v=\sqrt{2gh}$ 與質量無關。 \quad 1', r'The same, since $v=\sqrt{2gh}$ is independent of mass. \quad 1', '1')]))

# CS8 難：繪畫能量–高度線圖
m, H = 60, 20
Et = m * g * H
hq = H - H / 4
Q.append(sq(3, T,
    r'一名單車手連單車的總質量為 60 kg。他由離坡底 20 m 高的坡頂由靜止開始，不踩踏板沿光滑的斜坡滑至坡底。取坡底的重力勢能為零，不計空氣阻力。' + G,
    r'A cyclist with a total mass (including the bicycle) of 60 kg starts from rest at the top of a slope 20 m above the bottom and freewheels down the smooth slope to the bottom. Take the gravitational potential energy at the bottom to be zero and neglect air resistance. ' + GE,
    [P(1, 1, r'求單車手的總機械能。', r'Find the total mechanical energy of the cyclist.',
       r'$E=mgH=(60)(9.81)(20)=%s$ J \quad 1A' % sf(Et), r'$E=mgH=(60)(9.81)(20)=%s$ J \quad 1A' % sf(Et), '1A'),
     P(3, 1, r'在下面的坐標上，繪畫線圖表示單車手的重力勢能 PE 及動能 KE 怎樣隨他離坡底的高度 $h$ 而變化（$h$ 由 0 至 20 m）。標示兩條線。',
       r'On the axes below, sketch graphs showing how the gravitational potential energy PE and the kinetic energy KE of the cyclist vary with his height $h$ above the bottom ($h$ from 0 to 20 m). Label the two lines.',
       r'PE：由原點 (0, 0) 至 (20 m, %s J) 的直線 \quad 1\\KE：由 (0, %s J) 至 (20 m, 0) 的直線 \quad 1\\兩線在 $h=10$ m 相交，且正確標示 \quad 1' % (sf(Et), sf(Et)),
       r'PE: straight line from (0, 0) to (20 m, %s J) \quad 1\\KE: straight line from (0, %s J) to (20 m, 0) \quad 1\\Lines cross at $h=10$ m and are labelled \quad 1' % (sf(Et), sf(Et)), '1+1+1',
       fig_zh=axes('zh', 20, 12000, 2, 1000, W['zh']['h'], W['zh']['E'], ylab_every=2, xlab_every=2, s=0.5),
       fig_en=axes('en', 20, 12000, 2, 1000, W['en']['h'], W['en']['E'], ylab_every=2, xlab_every=2, s=0.5)),
     P(2, 3, r'求單車手的速率等於他到達坡底時速率的一半時，他離坡底的高度。', r'Find the height of the cyclist above the bottom when his speed is half of his speed at the bottom.',
       r'速率減半，動能為最大值的 $\frac{1}{4}$，即只下降了 $\frac{20}{4}=5.0$ m \quad 1M\\$h=20-5.0=%s$ m \quad 1A' % sf(hq, 2),
       r'Half the speed means $\frac{1}{4}$ of the maximum KE, i.e. a drop of only $\frac{20}{4}=5.0$ m \quad 1M\\$h=20-5.0=%s$ m \quad 1A' % sf(hq, 2), '1M+1A')]))

# CS9 中：鞦韆
m, Lr, ang = 25, 3.0, 35
h = Lr * (1 - cosd(ang))
v = math.sqrt(2 * g * h)
Q.append(sq(2, T,
    r'一名小童坐在鞦韆上，鞦韆的繩長 3.0 m，懸於 O 點。小童被拉後至 A 點，繩與豎直成 $35^\circ$，然後由靜止釋放，經過最低點 B，如圖所示。把小童當作質點，不計空氣阻力。' + G,
    r'A child sits on a swing whose ropes are 3.0 m long and hang from O. The child is pulled back to A, where the ropes make $35^\circ$ with the vertical, and released from rest. The child passes the lowest point B, as shown. Treat the child as a particle and neglect air resistance. ' + GE,
    [P(2, 2, r'證明 A 比 B 高約 %s m。' % sf(h, 3), r'Show that A is about %s m above B.' % sf(h, 3),
       r'$h=L-L\cos35^\circ=3.0(1-\cos35^\circ)$ \quad 1M\\$=%s$ m \quad 1' % sf(h, 4),
       r'$h=L-L\cos35^\circ=3.0(1-\cos35^\circ)$ \quad 1M\\$=%s$ m \quad 1' % sf(h, 4), '1M+1'),
     P(2, 2, r'求小童經過 B 時的速率。', r'Find the speed of the child at B.',
       r'$v=\sqrt{2gh}=\sqrt{2(9.81)(%s)}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % (sf(h, 3), sf(v)),
       r'$v=\sqrt{2gh}=\sqrt{2(9.81)(%s)}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % (sf(h, 3), sf(v)), '1M+1A'),
     P(1, 2, r'小童在另一邊可擺到多高？說明理由。', r'How high does the child rise on the other side? Give a reason.',
       r'與 A 同高（比 B 高 %s m），因為機械能守恆，動能在最高點全部轉回重力勢能。 \quad 1' % sf(h, 3),
       r'To the same height as A (%s m above B), because mechanical energy is conserved and all the KE becomes PE again at the highest point. \quad 1' % sf(h, 3), '1')],
    **figs(swing, ang, Llab='3.0 m', alab=r'$35^\circ$', hlab='$h$')))

# CS10 易：升降機槽內跌下的鎚
m, h = 1.2, 18
K = m * g * h
v = math.sqrt(2 * g * h)
Q.append(sq(1, T,
    r'一名維修工人在升降機槽內不小心令一個質量為 1.2 kg 的鎚由靜止跌下，鎚下降了 18 m 才到達槽底。不計空氣阻力。' + G,
    r'A maintenance worker in a lift shaft accidentally lets a hammer of mass 1.2 kg fall from rest. The hammer falls 18 m to the bottom of the shaft. Neglect air resistance. ' + GE,
    [P(2, 2, r'求鎚剛到達槽底前的動能。', r'Find the kinetic energy of the hammer just before it reaches the bottom.',
       r'$\text{KE}=mgh=(1.2)(9.81)(18)$ \quad 1M\\$=%s$ J \quad 1A' % sf(K),
       r'$\text{KE}=mgh=(1.2)(9.81)(18)$ \quad 1M\\$=%s$ J \quad 1A' % sf(K), '1M+1A'),
     P(2, 2, r'求鎚剛到達槽底前的速率。', r'Find the speed of the hammer just before it reaches the bottom.',
       r'$\frac{1}{2}(1.2)v^2=%s$ \quad 1M\\$v=%s$ m s$^{-1}$ \quad 1A' % (sf(K), sf(v)),
       r'$\frac{1}{2}(1.2)v^2=%s$ \quad 1M\\$v=%s$ m s$^{-1}$ \quad 1A' % (sf(K), sf(v)), '1M+1A')]))

# ---------------- cons S ----------------
h = 25
v = math.sqrt(2 * g * h)
Q.append(s(1, T, 2, 3,
    r'一顆螺絲由大廈外牆離地面 25 m 高的棚架由靜止跌下。不計空氣阻力，求螺絲到達地面時的速率。' + G,
    r'A screw falls from rest from a scaffold 25 m above the ground on the outside of a building. Neglecting air resistance, find the speed of the screw when it reaches the ground. ' + GE,
    r'$mgh=\frac{1}{2}mv^2$，$v=\sqrt{2(9.81)(25)}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % sf(v),
    r'$mgh=\frac{1}{2}mv^2$, $v=\sqrt{2(9.81)(25)}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % sf(v)))

v0 = 5.5
h = v0 ** 2 / (2 * g)
Q.append(s(1, T, 2, 3,
    r'一部雪橇以 5.5 m s$^{-1}$ 的速率滑到一個光滑冰坡的底部，然後沿冰坡向上滑。不計摩擦及空氣阻力，求雪橇可上升的最大豎直高度。' + G,
    r'A sledge reaches the foot of a smooth icy slope at 5.5 m s$^{-1}$ and then slides up the slope. Neglecting friction and air resistance, find the maximum vertical height the sledge can rise. ' + GE,
    r'$\frac{1}{2}mv^2=mgh$，$h=\dfrac{5.5^2}{2(9.81)}$ \quad 1M\\$=%s$ m \quad 1A' % sf(h),
    r'$\frac{1}{2}mv^2=mgh$, $h=\dfrac{5.5^2}{2(9.81)}$ \quad 1M\\$=%s$ m \quad 1A' % sf(h)))

h = 85
E1 = g * h
v = math.sqrt(2 * g * h)
Q.append(s(1, T, 3, 4,
    r'在一座水力發電站，每千克水由水塘水面流到比水面低 85 m 的渦輪機。求每千克水減少的重力勢能；若不計能量損失，求水到達渦輪機時的速率。' + G,
    r'In a hydroelectric power station, water flows from the reservoir surface to a turbine 85 m below the surface. Find the loss in gravitational potential energy of each kilogram of water and, neglecting energy losses, the speed of the water at the turbine. ' + GE,
    r'$\Delta\text{PE}=(1)(9.81)(85)=%s$ J \quad 1A\\$\frac{1}{2}(1)v^2=%s$ \quad 1M\\$v=%s$ m s$^{-1}$ \quad 1A' % (sf(E1), sf(E1), sf(v)),
    r'$\Delta\text{PE}=(1)(9.81)(85)=%s$ J \quad 1A\\$\frac{1}{2}(1)v^2=%s$ \quad 1M\\$v=%s$ m s$^{-1}$ \quad 1A' % (sf(E1), sf(E1), sf(v))))

v0, h = 3.0, 6.0
v = math.sqrt(v0 ** 2 + 2 * g * h)
Q.append(s(2, T, 2, 3,
    r'一名單車手以 3.0 m s$^{-1}$ 的速率經過一個斜坡頂，然後不踩踏板滑到比坡頂低 6.0 m 的坡底。不計摩擦及空氣阻力，求他在坡底的速率。' + G,
    r'A cyclist passes the top of a slope at 3.0 m s$^{-1}$ and freewheels to the bottom, 6.0 m below the top. Neglecting friction and air resistance, find his speed at the bottom. ' + GE,
    r'$\frac{1}{2}v^2=\frac{1}{2}(3.0)^2+(9.81)(6.0)$ \quad 1M\\$v=%s$ m s$^{-1}$ \quad 1A' % sf(v),
    r'$\frac{1}{2}v^2=\frac{1}{2}(3.0)^2+(9.81)(6.0)$ \quad 1M\\$v=%s$ m s$^{-1}$ \quad 1A' % sf(v)))

v0, Lr = 2.1, 1.2
h = v0 ** 2 / (2 * g)
th = math.degrees(math.acos(1 - h / Lr))
Q.append(s(2, T, 3, 4,
    r'一個單擺的繩長 1.2 m。擺錘以 2.1 m s$^{-1}$ 的速率經過最低點。不計空氣阻力，求擺錘可上升的最大高度，以及此時繩與豎直所成的角。' + G,
    r'A simple pendulum has a string of length 1.2 m. Its bob passes the lowest point at 2.1 m s$^{-1}$. Neglecting air resistance, find the maximum height the bob rises and the angle the string then makes with the vertical. ' + GE,
    r'$h=\dfrac{v^2}{2g}=\dfrac{2.1^2}{2(9.81)}=%s$ m \quad 1M+1A\\$\cos\theta=1-\dfrac{%s}{1.2}$，$\theta=%s^\circ$ \quad 1A' % (sf(h), sf(h), sf(th)),
    r'$h=\dfrac{v^2}{2g}=\dfrac{2.1^2}{2(9.81)}=%s$ m \quad 1M+1A\\$\cos\theta=1-\dfrac{%s}{1.2}$, $\theta=%s^\circ$ \quad 1A' % (sf(h), sf(h), sf(th))))

vA, hA, hB = 18, 12, 25
vB = math.sqrt(vA ** 2 - 2 * g * (hB - hA))
Q.append(s(2, T, 2, 3,
    r'一輛過山車以 18 m s$^{-1}$ 的速率經過離地面 12 m 的 A 點，然後沿光滑路軌駛上離地面 25 m 的 B 點。不計空氣阻力，求過山車在 B 點的速率。' + G,
    r'A roller-coaster car passes point A, 12 m above the ground, at 18 m s$^{-1}$ and then moves up a smooth track to point B, 25 m above the ground. Neglecting air resistance, find the speed of the car at B. ' + GE,
    r'$\frac{1}{2}v_B^2=\frac{1}{2}(18)^2-(9.81)(25-12)$ \quad 1M\\$v_B=%s$ m s$^{-1}$ \quad 1A' % sf(vB),
    r'$\frac{1}{2}v_B^2=\frac{1}{2}(18)^2-(9.81)(25-12)$ \quad 1M\\$v_B=%s$ m s$^{-1}$ \quad 1A' % sf(vB)))

hq = 6.0
H = hq / (1 - 0.25)
Q.append(s(3, T, 3, 4,
    r'一塊石子由某高度 $H$ 由靜止落下。當它離地面 6.0 m 時，它的速率是它撞地時速率的一半。不計空氣阻力，求 $H$。',
    r'A stone falls from rest from a height $H$. When it is 6.0 m above the ground, its speed is half of its speed on hitting the ground. Neglecting air resistance, find $H$.',
    r'$v^2\propto$ 下降距離：$\dfrac{H-6.0}{H}=\left(\dfrac{1}{2}\right)^2$ \quad 1M+1M\\$H=%s$ m \quad 1A' % sf(H, 2),
    r'$v^2\propto$ distance fallen: $\dfrac{H-6.0}{H}=\left(\dfrac{1}{2}\right)^2$ \quad 1M+1M\\$H=%s$ m \quad 1A' % sf(H, 2)))

# =====================================================================
# 功率（power）：MC 17、SQ 10、S 7
# =====================================================================
T = 'power'


def kW(x, n=3):
    return sf(x / 1000, n) + ' kW'


# p1 易：升降機勻速上升 P = mgv
m, v = 1200, 2.5
Pw = m * g * v
Q.append(mc(1, T,
    r'一部升降機的升降機廂連乘客的總質量為 1200 kg，以 2.5 m s$^{-1}$ 的恆速率上升。不計摩擦，電動機的有用輸出功率是多少？' + G,
    r'The lift car of a lift, together with its passengers, has a total mass of 1200 kg and rises at a constant speed of 2.5 m s$^{-1}$. Neglecting friction, what is the useful output power of the motor? ' + GE,
    kW(Pw), [kW(m * v), kW(0.5 * m * v ** 2), kW(m * g / v)], 'D',
    r'勻速上升，拉力 $=mg$，$P=Fv=mgv=(1200)(9.81)(2.5)=%s$ W $=%s$。A：漏了 $g$；B：誤用動能 $\frac{1}{2}mv^2$；C：把 $mg$ 除以 $v$。' % (sf(Pw), kW(Pw)),
    r'At constant speed the tension $=mg$, so $P=Fv=mgv=(1200)(9.81)(2.5)=%s$ W $=%s$. A: $g$ omitted; B: KE $\frac{1}{2}mv^2$ used; C: $mg$ divided by $v$.' % (sf(Pw), kW(Pw))))

# p2 易：單車勻速 P = Fv
F, v = 22, 5.5
Q.append(mc(1, T,
    r'一名單車手在水平路上以 5.5 m s$^{-1}$ 的恆速率前進，他和單車所受的總阻力為 22 N。他的有用輸出功率是多少？',
    r'A cyclist moves along a level road at a constant speed of 5.5 m s$^{-1}$. The total resistive force on him and the bicycle is 22 N. What is his useful output power?',
    u(F * v, 'W'), [u(F / v, 'W'), u(v / F, 'W', 2), u(F * v ** 2, 'W')], 'A',
    r'勻速時推動力 = 阻力 = 22 N，$P=Fv=22\times5.5=%s$ W。B、C：把力和速率相除；D：誤把速率平方。' % sf(F * v),
    r'At constant speed, driving force = resistance = 22 N, $P=Fv=22\times5.5=%s$ W. B, C: force and speed divided; D: speed wrongly squared.' % sf(F * v)))

# p3 易：發電站一小時的能量
Pw, t = 12e6, 3600
E = Pw * t
Q.append(mc(1, T,
    r'一座小型水力發電站以 12 MW 的功率輸出電能。它在 1 小時內輸出多少電能？',
    r'A small hydroelectric power station delivers electrical energy at a power of 12 MW. How much electrical energy does it deliver in 1 hour?',
    S(E) + ' J', [S(Pw) + ' J', S(Pw * 60) + ' J', S(12e3 * t) + ' J'], 'C',
    r'$E=Pt=(12\times10^{6})(3600)=%s$ J。A：沒有乘時間；B：把 1 小時當作 60 s；D：MW 誤當作 kW。' % sci(E),
    r'$E=Pt=(12\times10^{6})(3600)=%s$ J. A: not multiplied by time; B: 1 hour taken as 60 s; D: MW taken as kW.' % sci(E)))

# p4 易：升降機 mgh/t
m, h, t = 900, 30, 15
Pw = m * g * h / t
Q.append(mc(1, T,
    r'一部升降機用 15 s 把總質量 900 kg 的升降機廂以恆速率升高 30 m。不計摩擦，電動機的有用輸出功率是多少？' + G,
    r'A lift raises its car of total mass 900 kg through 30 m at constant speed in 15 s. Neglecting friction, what is the useful output power of the motor? ' + GE,
    kW(Pw), [kW(m * h / t), kW(m * g * h), kW(m * g * h / (t / 2))], 'B',
    r'$P=\dfrac{mgh}{t}=\dfrac{(900)(9.81)(30)}{15}=%s$ W $=%s$。A：漏了 $g$；C：沒有除以時間（那是所做的功）；D：誤用了一半的時間。' % (sf(Pw), kW(Pw)),
    r'$P=\dfrac{mgh}{t}=\dfrac{(900)(9.81)(30)}{15}=%s$ W $=%s$. A: $g$ omitted; C: not divided by time (that is the work done); D: half the time used.' % (sf(Pw), kW(Pw))))

# p5 易：水力發電功率
r, h = 500, 60
Pw = r * g * h
Q.append(mc(1, T,
    r'在一座小型水力發電站，每秒有 500 kg 的水由水塘流下 60 m 的豎直高度到達渦輪機。水每秒減少的重力勢能（即可供轉換的功率）是多少？' + G,
    r'In a small hydroelectric power station, 500 kg of water flows each second from the reservoir through a vertical height of 60 m to the turbine. What is the loss in gravitational potential energy of the water per second (i.e. the power available for conversion)? ' + GE,
    kW(Pw), [kW(r * h), kW(Pw / 2), kW(r * g / h, 3)], 'A',
    r'$P=\dfrac{mgh}{t}=(500)(9.81)(60)=%s$ W $=%s$。B：漏了 $g$；C：誤加了 $\frac{1}{2}$；D：把 $h$ 放在分母。' % (sf(Pw), kW(Pw)),
    r'$P=\dfrac{mgh}{t}=(500)(9.81)(60)=%s$ W $=%s$. B: $g$ omitted; C: a factor $\frac{1}{2}$ wrongly added; D: $h$ put in the denominator.' % (sf(Pw), kW(Pw))))

# p6 中：汽車推動力 F = P/v
Pw, v = 45e3, 25
F = Pw / v
Q.append(mc(2, T,
    r'一輛汽車的引擎輸出功率為 45 kW，汽車在水平路上以 25 m s$^{-1}$ 的恆速率行駛。汽車所受的推動力是多少？',
    r'The engine of a car has an output power of 45 kW. The car travels at a constant speed of 25 m s$^{-1}$ on a level road. What is the driving force on the car?',
    u(F, 'N', 2), [u(45 / 25, 'N', 2), S(Pw * v, 3) + ' N', u(v / 45, 'N', 2)], 'C',
    r'$F=\dfrac{P}{v}=\dfrac{45\,000}{25}=%s$ N。A：kW 沒有換算成 W；B：把 $P$ 乘以 $v$；D：誤用 $\dfrac{v}{P}$。' % sf(F, 2),
    r'$F=\dfrac{P}{v}=\dfrac{45\,000}{25}=%s$ N. A: kW not converted to W; B: $P$ multiplied by $v$; D: $\dfrac{v}{P}$ used.' % sf(F, 2)))

# p7 中：單車上斜坡
m, v, sn = 85, 3.5, 0.04
Pw = m * g * v * sn
Q.append(mc(2, T,
    r'一名單車手連單車的總質量為 85 kg，以 3.5 m s$^{-1}$ 的恆速率沿一條斜路上山。斜路每前進 25 m（沿路面量度）便上升 1.0 m。不計空氣阻力及摩擦，單車手克服重力的功率是多少？' + G,
    r'A cyclist with a total mass (including the bicycle) of 85 kg rides up a sloping road at a constant speed of 3.5 m s$^{-1}$. The road rises 1.0 m for every 25 m travelled along the road. Neglecting air resistance and friction, what is the rate at which the cyclist does work against gravity? ' + GE,
    u(Pw, 'W'), [u(m * g * v, 'W'), u(m * v * sn, 'W', 2), u(0.5 * m * v ** 2, 'W')], 'B',
    r'每秒沿路前進 3.5 m，即每秒上升 $3.5\times\dfrac{1.0}{25}=0.14$ m。$P=mg\times0.14=(85)(9.81)(0.14)=%s$ W。A：把整個速率當作豎直上升速率；C：漏了 $g$；D：誤用動能。' % sf(Pw),
    r'Each second the cyclist moves 3.5 m along the road, rising $3.5\times\dfrac{1.0}{25}=0.14$ m. $P=mg\times0.14=(85)(9.81)(0.14)=%s$ W. A: the whole speed taken as the vertical speed; C: $g$ omitted; D: KE used.' % sf(Pw)))

# p8 中：由功率求升降機速率
m, Pw = 1100, 22e3
v = Pw / (m * g)
Q.append(mc(2, T,
    r'一部升降機的電動機有用輸出功率為 22 kW，把總質量 1100 kg 的升降機廂以恆速率吊起。不計摩擦，升降機廂上升的速率是多少？' + G,
    r'The motor of a lift has a useful output power of 22 kW and raises the lift car of total mass 1100 kg at constant speed. Neglecting friction, at what speed does the car rise? ' + GE,
    u(v, r'm s$^{-1}$'), [u(Pw / m, r'm s$^{-1}$'), u(22 / (m * g), r'm s$^{-1}$'), u(m * g / Pw, r'm s$^{-1}$')], 'D',
    r'$v=\dfrac{P}{mg}=\dfrac{22\,000}{(1100)(9.81)}=%s$ m s$^{-1}$。A：漏了 $g$；B：kW 沒有換算；C：把比例倒轉。' % sf(v),
    r'$v=\dfrac{P}{mg}=\dfrac{22\,000}{(1100)(9.81)}=%s$ m s$^{-1}$. A: $g$ omitted; B: kW not converted; C: ratio inverted.' % sf(v)))

# p9 中：判斷題 汽車勻速
Q.append(mc(2, T,
    r'一輛汽車以恆定的引擎輸出功率 $P$ 在水平路上以恆速度行駛。下列哪些敘述正確？\\(1) 汽車的推動力與阻力大小相等。\\(2) 汽車所受的合力以 $P$ 的速率做功。\\(3) 汽車的動能保持不變。',
    r'A car travels at constant velocity on a level road with a constant engine output power $P$. Which of the following statements are correct?\\(1) The driving force on the car is equal in magnitude to the resistive force.\\(2) The net force on the car does work at a rate of $P$.\\(3) The kinetic energy of the car stays constant.',
    st('13'), [st('12'), st('2'), st('123')], 'A',
    r'恆速度，合力為零，所以推動力 = 阻力，(1) 正確；合力為零，合力不做功，(2) 錯（以 $P$ 速率做功的是推動力，這些能量用來克服阻力）。速率不變，動能不變，(3) 正確。',
    r'Constant velocity means zero net force, so driving force = resistance: (1) correct. A zero net force does no work: (2) wrong (it is the driving force that does work at rate $P$, against the resistance). The speed is constant, so KE is constant: (3) correct.'))

# p10 中：單車加速的平均功率
m, v1, v2, t = 75, 2.0, 8.0, 6.0
Pw = 0.5 * m * (v2 ** 2 - v1 ** 2) / t
Q.append(mc(2, T,
    r'一名單車手連單車的總質量為 75 kg。他在水平路上用 6.0 s 把速率由 2.0 m s$^{-1}$ 增至 8.0 m s$^{-1}$。不計所有阻力，他在這段時間的平均有用輸出功率是多少？',
    r'A cyclist with a total mass (including the bicycle) of 75 kg speeds up from 2.0 m s$^{-1}$ to 8.0 m s$^{-1}$ in 6.0 s on a level road. Neglecting all resistance, what is his average useful output power during this time?',
    u(Pw, 'W'), [u(0.5 * m * (v2 - v1) ** 2 / t, 'W'), u(0.5 * m * v2 ** 2 / t, 'W'), u(m * (v2 - v1) / t * v2, 'W')], 'B',
    r'平均功率 $=\dfrac{\Delta\text{KE}}{t}=\dfrac{\frac{1}{2}(75)(8.0^2-2.0^2)}{6.0}=%s$ W。A：誤用 $(\Delta v)^2$；C：漏了起始動能；D：以末速率乘力（$Fv$ 中的 $v$ 應用平均速率）。' % sf(Pw),
    r'Average power $=\dfrac{\Delta\text{KE}}{t}=\dfrac{\frac{1}{2}(75)(8.0^2-2.0^2)}{6.0}=%s$ W. A: $(\Delta v)^2$ used; C: initial KE ignored; D: force multiplied by the final speed (the average speed should be used in $Fv$).' % sf(Pw)))

# p11 中：所需水流率
Pw, h = 50e6, 80
r = Pw / (g * h)
Q.append(mc(2, T,
    r'一座水力發電站的水由水塘流下 80 m 的豎直高度。若要從水所減少的重力勢能得到 50 MW 的功率（假設全部轉換），每秒需要多少質量的水流過渦輪機？' + G,
    r'Water in a hydroelectric power station falls through a vertical height of 80 m. To obtain a power of 50 MW from the loss in gravitational potential energy of the water (assuming complete conversion), what mass of water must pass through the turbines each second? ' + GE,
    S(r) + ' kg', [S(Pw / h) + ' kg', S(50 / (g * h)) + ' kg', S(Pw * g * h) + ' kg'], 'C',
    r'$P=\dfrac{m}{t}gh$，$\dfrac{m}{t}=\dfrac{50\times10^{6}}{(9.81)(80)}=%s$ kg s$^{-1}$。A：漏了 $g$；B：MW 沒有換算；D：把 $P$ 乘以 $gh$。' % sci(r),
    r'$P=\dfrac{m}{t}gh$, so $\dfrac{m}{t}=\dfrac{50\times10^{6}}{(9.81)(80)}=%s$ kg s$^{-1}$. A: $g$ omitted; B: MW not converted; D: $P$ multiplied by $gh$.' % sci(r)))

# p12 難：水離開渦輪機時仍有動能
r, h, ve = 400, 50, 6.0
Pw = r * (g * h - 0.5 * ve ** 2)
Q.append(mc(3, T,
    r'一座小型水力發電站每秒有 400 kg 的水由靜止的水塘水面流下 50 m 的豎直高度，經過渦輪機後以 6.0 m s$^{-1}$ 的速率流出。水每秒交給渦輪機的能量最多是多少？' + G,
    r'In a small hydroelectric power station, 400 kg of water each second flows from the still surface of a reservoir down a vertical height of 50 m. After passing through the turbine, the water leaves at 6.0 m s$^{-1}$. What is the maximum energy delivered to the turbine by the water per second? ' + GE,
    kW(Pw), [kW(r * g * h), kW(r * (g * h + 0.5 * ve ** 2)), kW(r * 0.5 * ve ** 2, 2)], 'D',
    r'每秒減少的重力勢能 $=(400)(9.81)(50)=196\,200$ J，但水離開時仍帶走動能 $\frac{1}{2}(400)(6.0)^2=7200$ J。交給渦輪機的能量最多 $=196\,200-7200=%s$ J，即功率 $%s$。A：忽略了流出水的動能；B：誤把動能加上；C：只計流出水的動能。' % (sf(Pw), kW(Pw)),
    r'PE lost per second $=(400)(9.81)(50)=196\,200$ J, but the leaving water still carries KE $\frac{1}{2}(400)(6.0)^2=7200$ J per second. Maximum energy to the turbine $=196\,200-7200=%s$ J per second, i.e. $%s$. A: KE of the leaving water ignored; B: KE wrongly added; C: only the KE of the leaving water.' % (sf(Pw), kW(Pw))))

# p13 中：學生跑樓梯（樓層數）
m, hf, n, t = 55, 3.2, 4, 40
Pw = m * g * hf * n / t
Q.append(mc(2, T,
    r'一名質量為 55 kg 的學生用 40 s 由地下（G/F）跑樓梯上 4 樓（4/F）。每層樓高 3.2 m。他克服重力的平均功率是多少？' + G,
    r'A student of mass 55 kg runs up the stairs from the ground floor (G/F) to the 4th floor (4/F) in 40 s. Each storey is 3.2 m high. What is his average power in doing work against gravity? ' + GE,
    u(Pw, 'W'), [u(m * g * hf * (n + 1) / t, 'W'), u(m * hf * n / t, 'W'), u(m * g * hf / t, 'W')], 'C',
    r'由地下至 4 樓共上升 4 層：$h=4\times3.2=12.8$ m。$P=\dfrac{mgh}{t}=\dfrac{(55)(9.81)(12.8)}{40}=%s$ W。A：誤當作 5 層；B：漏了 $g$；D：只計一層。' % sf(Pw),
    r'From G/F to 4/F is 4 storeys: $h=4\times3.2=12.8$ m. $P=\dfrac{mgh}{t}=\dfrac{(55)(9.81)(12.8)}{40}=%s$ W. A: taken as 5 storeys; B: $g$ omitted; D: only one storey counted.' % sf(Pw)))

# p14 中：升降機 v–t 圖
m, vv = 1000, 2.0
Pw = m * g * vv
H = 0.5 * 2 * 2 + 8 * 2 + 0.5 * 2 * 2
Q.append(mc(2, T,
    r'一部升降機的升降機廂連乘客的總質量為 1000 kg。下圖顯示它由靜止開始上升時的速率–時間線圖。不計摩擦，在升降機廂以恆速率上升期間，電動機的有用輸出功率是多少？' + G,
    r'The lift car of a lift, together with its passengers, has a total mass of 1000 kg. The figure shows the speed–time graph of the car as it rises from rest. Neglecting friction, what is the useful output power of the motor while the car rises at constant speed? ' + GE,
    kW(Pw), [kW(Pw / 2), kW(m * g * H / 12), kW(m * vv)], 'A',
    r'恆速率期間拉力 $=mg$，$P=mgv=(1000)(9.81)(2.0)=%s$。B：誤用平均速率 1.0 m s$^{-1}$；C：用全程的平均功率（$mgh/t$，$h=%s$ m，$t=12$ s）；D：漏了 $g$。' % (kW(Pw), sf(H, 2)),
    r'During the constant-speed stage the tension $=mg$, so $P=mgv=(1000)(9.81)(2.0)=%s$. B: average speed 1.0 m s$^{-1}$ used; C: the average power for the whole trip ($mgh/t$, $h=%s$ m, $t=12$ s); D: $g$ omitted.' % (kW(Pw), sf(H, 2)),
    fig_zh=axes('zh', 12, 3, 1, 0.5, W['zh']['t'], W['zh']['v'], pts=[(0, 0), (2, 2), (10, 2), (12, 0)], s=0.55, xlab_every=2, ylab_every=2),
    fig_en=axes('en', 12, 3, 1, 0.5, W['en']['t'], W['en']['v'], pts=[(0, 0), (2, 2), (10, 2), (12, 0)], s=0.55, xlab_every=2, ylab_every=2)))

# p15 難：升降機有平衡重物
mcar, mw, v = 1300, 1000, 1.8
Pw = (mcar - mw) * g * v
Q.append(mc(3, T,
    r'圖中的升降機廂連乘客的總質量為 1300 kg，平衡重物的質量為 1000 kg，兩者由繞過頂部滑輪的鋼纜連接。電動機帶動滑輪，令升降機廂以 1.8 m s$^{-1}$ 的恆速率上升。不計摩擦及空氣阻力，電動機的有用輸出功率是多少？' + G,
    r'In the figure, the lift car with its passengers has a total mass of 1300 kg and the counterweight has a mass of 1000 kg. They are connected by a cable over a pulley at the top. The motor drives the pulley so that the car rises at a constant speed of 1.8 m s$^{-1}$. Neglecting friction and air resistance, what is the useful output power of the motor? ' + GE,
    kW(Pw), [kW(mcar * g * v), kW((mcar + mw) * g * v), kW(mw * g * v)], 'B',
    r'平衡重物以相同速率下降。系統每秒增加的勢能 $=(1300-1000)(9.81)(1.8)=%s$ W $=%s$，動能不變。A：沒有考慮平衡重物；C：把兩者質量相加；D：只用平衡重物的質量。' % (sf(Pw), kW(Pw)),
    r'The counterweight falls at the same speed. The PE of the system increases at $(1300-1000)(9.81)(1.8)=%s$ W $=%s$, with KE constant. A: counterweight ignored; C: the two masses added; D: only the counterweight mass used.' % (sf(Pw), kW(Pw)),
    **figs(lift, cw=True, labs={'car': '1300 kg', 'cw': '1000 kg'}, vlab='1.8 m s$^{-1}$')))

# p16 難：汽車上斜坡的最高速率
Pm, Fr, m, sn = 75e3, 2500, 1200, 0.10
F = Fr + m * g * sn
v = Pm / F
Q.append(mc(3, T,
    r'一輛質量為 1200 kg 的汽車的最大引擎輸出功率為 75 kW，行駛時所受的阻力恆為 2500 N。汽車駛上一條斜路，斜路每前進 10 m（沿路面量度）上升 1.0 m。汽車在這條斜路上的最高速率是多少？' + G,
    r'A car of mass 1200 kg has a maximum engine output power of 75 kW and experiences a constant resistive force of 2500 N. The car goes up a road that rises 1.0 m for every 10 m travelled along the road. What is the maximum speed of the car on this road? ' + GE,
    u(v, r'm s$^{-1}$'), [u(Pm / Fr, r'm s$^{-1}$'), u(Pm / (m * g * sn), r'm s$^{-1}$'), u(Pm / (Fr + m * g), r'm s$^{-1}$')], 'A',
    r'最高速率時加速度為零，推動力 = 阻力 + 重量沿斜路的分量 $=2500+(1200)(9.81)(0.10)=%s$ N。$v=\dfrac{P}{F}=\dfrac{75\,000}{%s}=%s$ m s$^{-1}$。B：水平路上的最高速率；C：漏了阻力；D：用了整個重量。' % (sf(F, 4), sf(F, 4), sf(v)),
    r'At maximum speed the acceleration is zero: driving force = resistance + component of weight along the road $=2500+(1200)(9.81)(0.10)=%s$ N. $v=\dfrac{P}{F}=\dfrac{75\,000}{%s}=%s$ m s$^{-1}$. B: maximum speed on a level road; C: resistance ignored; D: the whole weight used.' % (sf(F, 4), sf(F, 4), sf(v))))

# p17 易：兩部升降機的功率比
Q.append(mc(1, T,
    r'兩部升降機 P 和 Q 各把相同總質量的升降機廂由地面以恆速率升到同一層樓。P 用了 20 s，Q 用了 30 s。不計摩擦，P 與 Q 的有用輸出功率之比是多少？',
    r'Two lifts P and Q each raise a lift car of the same total mass at constant speed from the ground floor to the same floor. P takes 20 s and Q takes 30 s. Neglecting friction, what is the ratio of the useful output power of P to that of Q?',
    '3 : 2', ['2 : 3', '1 : 1', '9 : 4'], 'A',
    r'兩者所做的功 $mgh$ 相同；$P=\dfrac{W}{t}\propto\dfrac{1}{t}$，$P_P:P_Q=\dfrac{1}{20}:\dfrac{1}{30}=3:2$。B：比例倒轉；C：只比較了所做的功；D：誤把比例平方。',
    r'Both do the same work $mgh$; $P=\dfrac{W}{t}\propto\dfrac{1}{t}$, so $P_P:P_Q=\dfrac{1}{20}:\dfrac{1}{30}=3:2$. B: ratio inverted; C: only the work compared; D: ratio wrongly squared.'))

# ---------------- power SQ ----------------
# PS1 易：升降機
m, v, h = 1400, 1.5, 45
Tn = m * g
Pw = Tn * v
t = h / v
Wd = m * g * h
Q.append(sq(1, T,
    r'一部升降機的升降機廂載着乘客，總質量為 1400 kg，以 1.5 m s$^{-1}$ 的恆速率上升，如圖所示。不計摩擦及空氣阻力。' + G,
    r'A lift car carrying passengers has a total mass of 1400 kg and rises at a constant speed of 1.5 m s$^{-1}$, as shown. Neglect friction and air resistance. ' + GE,
    [P(1, 1, r'求鋼纜的張力。', r'Find the tension in the cable.',
       r'勻速，$T=mg=(1400)(9.81)=%s$ N \quad 1A' % sf(Tn), r'Constant speed, $T=mg=(1400)(9.81)=%s$ N \quad 1A' % sf(Tn), '1A'),
     P(2, 2, r'求電動機的有用輸出功率。', r'Find the useful output power of the motor.',
       r'$P=Tv=(%s)(1.5)$ \quad 1M\\$=%s$ W（%s） \quad 1A' % (sf(Tn), sf(Pw), kW(Pw)),
       r'$P=Tv=(%s)(1.5)$ \quad 1M\\$=%s$ W (%s) \quad 1A' % (sf(Tn), sf(Pw), kW(Pw)), '1M+1A'),
     P(2, 3, r'升降機廂由地面上升 45 m。求所需的時間，以及電動機在這段時間內所做的有用功。', r'The car rises 45 m from the ground. Find the time taken and the useful work done by the motor during this time.',
       r'$t=\dfrac{45}{1.5}=%s$ s \quad 1A\\$W=Pt=mgh=%s$ J \quad 1A' % (sf(t, 2), sci(Wd)),
       r'$t=\dfrac{45}{1.5}=%s$ s \quad 1A\\$W=Pt=mgh=%s$ J \quad 1A' % (sf(t, 2), sci(Wd)), '1A+1A')],
    **figs(lift, vlab='1.5 m s$^{-1}$', labs={'car': '1400 kg'})))

# PS2 中：升降機到達各樓層的時間表
m = 1100
fl = ['5/F', '10/F', '15/F']
hs = [15.0, 30.0, 45.0]
ts = [12.0, 18.0, 24.0]
v = (hs[1] - hs[0]) / (ts[1] - ts[0])
Pc = m * g * v
Pav = m * g * hs[1] / ts[1]
Q.append(sq(2, T,
    r'一名學生量度一部升降機由地下（G/F）由靜止開始上升後，到達各樓層所需的時間，結果如下表所示。升降機廂連乘客的總質量為 1100 kg，每層樓高 3.0 m。升降機到達 5/F 前已達恆速率，並一直以恆速率上升至 15/F。不計摩擦。' + G,
    r'A student measures the time taken by a lift, starting from rest at the ground floor (G/F), to reach various floors. The results are shown in the table. The lift car with its passengers has a total mass of 1100 kg and each storey is 3.0 m high. The lift reaches a constant speed before 5/F and keeps this speed up to 15/F. Neglect friction. ' + GE,
    [P(2, 2, r'利用表中數據，求升降機的恆速率。', r'Using the data in the table, find the constant speed of the lift.',
       r'由 5/F 至 10/F：$v=\dfrac{30-15}{18.0-12.0}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % sf(v, 2),
       r'From 5/F to 10/F: $v=\dfrac{30-15}{18.0-12.0}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % sf(v, 2), '1M+1A'),
     P(2, 2, r'求升降機以恆速率上升時電動機的有用輸出功率。', r'Find the useful output power of the motor while the lift rises at constant speed.',
       r'$P=mgv=(1100)(9.81)(%s)$ \quad 1M\\$=%s$ W（%s） \quad 1A' % (sf(v, 2), sf(Pc), kW(Pc)),
       r'$P=mgv=(1100)(9.81)(%s)$ \quad 1M\\$=%s$ W (%s) \quad 1A' % (sf(v, 2), sf(Pc), kW(Pc)), '1M+1A'),
     P(2, 3, r'另一名學生用「$P=\dfrac{mgh}{t}$」計算由 G/F 至 10/F 的功率，得出較小的數值。計算這個數值，並解釋為何它比 (b) 的答案小。', r'Another student calculates the power from G/F to 10/F using "$P=\dfrac{mgh}{t}$" and gets a smaller value. Calculate this value and explain why it is smaller than the answer to (b).',
       r'$P=\dfrac{(1100)(9.81)(30)}{18.0}=%s$ W \quad 1A\\這是平均功率；起步時升降機速率由零開始增加，那段時間上升得較慢（功率較小），所以平均值較小。 \quad 1' % sf(Pav),
       r'$P=\dfrac{(1100)(9.81)(30)}{18.0}=%s$ W \quad 1A\\This is an average power; at the start the lift speeds up from rest and rises more slowly (lower power), so the average is smaller. \quad 1' % sf(Pav), '1A+1')],
    **tablefig([('樓層', fl), ('離地面高度 / m', [sf(x, 2) for x in hs]), ('時間 / s', [sf(x, 3) for x in ts])],
               [('floor', fl), ('height above ground / m', [sf(x, 2) for x in hs]), ('time / s', [sf(x, 3) for x in ts])], hw=4.6)))

# PS3 中：水力發電功率
mm, h = 3.5e5, 75
E = mm * g * h
Pw = E / 60
Q.append(sq(2, T,
    r'在一座水力發電站，每分鐘有 $3.5\times10^{5}$ kg 的水由水塘流下至渦輪機，水塘水面比渦輪機高 75 m，如圖所示。' + G,
    r'In a hydroelectric power station, $3.5\times10^{5}$ kg of water flows from the reservoir down to the turbine every minute. The reservoir surface is 75 m above the turbine, as shown. ' + GE,
    [P(2, 2, r'求每分鐘流下的水所減少的重力勢能。', r'Find the loss in gravitational potential energy of the water flowing down each minute.',
       r'$\Delta\text{PE}=mgh=(3.5\times10^{5})(9.81)(75)$ \quad 1M\\$=%s$ J \quad 1A' % sci(E),
       r'$\Delta\text{PE}=mgh=(3.5\times10^{5})(9.81)(75)$ \quad 1M\\$=%s$ J \quad 1A' % sci(E), '1M+1A'),
     P(2, 2, r'求水所減少的重力勢能的功率。', r'Find the rate at which the water loses gravitational potential energy.',
       r'$P=\dfrac{%s}{60}$ \quad 1M\\$=%s$ W \quad 1A' % (sci(E), sci(Pw)),
       r'$P=\dfrac{%s}{60}$ \quad 1M\\$=%s$ W \quad 1A' % (sci(E), sci(Pw)), '1M+1A'),
     P(2, 2, r'在乾旱季節，水塘水面下降了 15 m，但每分鐘流下的水量不變。功率會怎樣改變？解釋你的答案。', r'In a dry season, the reservoir surface drops by 15 m, but the mass of water flowing each minute is unchanged. How does the power change? Explain.',
       r'$P=\dfrac{m}{t}gh\propto h$，高度由 75 m 減至 60 m \quad 1\\功率減少至原來的 $\dfrac{60}{75}=0.8$ 倍（減少 20%%）。 \quad 1',
       r'$P=\dfrac{m}{t}gh\propto h$; the height drops from 75 m to 60 m \quad 1\\so the power falls to $\dfrac{60}{75}=0.8$ of the original (a 20%% decrease). \quad 1', '1+1')],
    **figs(dam, '75 m')))

# PS4 中：單車上斜路
m, hv, Ls, v, Fr = 85, 6.0, 120, 5.0, 25
t = Ls / v
Wg = m * g * hv
Wr = Fr * Ls
Pw = (Wg + Wr) / t
Q.append(sq(2, T,
    r'一名單車手連單車的總質量為 85 kg。他以 5.0 m s$^{-1}$ 的恆速率沿一條長 120 m 的斜路上山，斜路的頂端比底部高 6.0 m，如圖所示。他所受的空氣阻力及摩擦力共 25 N。' + G,
    r'A cyclist with a total mass (including the bicycle) of 85 kg rides at a constant speed of 5.0 m s$^{-1}$ up a sloping road 120 m long. The top of the road is 6.0 m above the bottom, as shown. The air resistance and friction on him total 25 N. ' + GE,
    [P(1, 1, r'求他騎上斜路所需的時間。', r'Find the time he takes to ride up the road.',
       r'$t=\dfrac{120}{5.0}=%s$ s \quad 1A' % sf(t, 2), r'$t=\dfrac{120}{5.0}=%s$ s \quad 1A' % sf(t, 2), '1A'),
     P(2, 2, r'求他克服重力所做的功。', r'Find the work he does against gravity.',
       r'$W=mgh=(85)(9.81)(6.0)$ \quad 1M\\$=%s$ J \quad 1A' % sf(Wg),
       r'$W=mgh=(85)(9.81)(6.0)$ \quad 1M\\$=%s$ J \quad 1A' % sf(Wg), '1M+1A'),
     P(1, 1, r'求他克服阻力所做的功。', r'Find the work he does against the resistive forces.',
       r'$W=Fs=25\times120=%s$ J \quad 1A' % sf(Wr), r'$W=Fs=25\times120=%s$ J \quad 1A' % sf(Wr), '1A'),
     P(2, 2, r'求他的平均有用輸出功率。', r'Find his average useful output power.',
       r'$P=\dfrac{%s+%s}{%s}$ \quad 1M\\$=%s$ W \quad 1A' % (sf(Wg), sf(Wr), sf(t, 2), sf(Pw)),
       r'$P=\dfrac{%s+%s}{%s}$ \quad 1M\\$=%s$ W \quad 1A' % (sf(Wg), sf(Wr), sf(t, 2), sf(Pw)), '1M+1A')],
    **figs(incline, 6.0, 1.6, slab='120 m', hlab='6.0 m', obj='bike')))

# PS5 難：升降機 v–t 圖，加速階段功率
m, vv, ta, tc = 800, 3.0, 3.0, 10.0
a = vv / ta
H = 0.5 * vv * ta + vv * tc + 0.5 * vv * ta
Pc = m * g * vv
Pmax = m * (g + a) * vv
Q.append(sq(3, T,
    r'一部升降機的升降機廂連乘客的總質量為 800 kg。升降機廂由靜止開始上升，其速率–時間線圖如下所示。不計摩擦及空氣阻力。' + G,
    r'The lift car of a lift, together with its passengers, has a total mass of 800 kg. The car rises from rest and its speed–time graph is shown below. Neglect friction and air resistance. ' + GE,
    [P(2, 2, r'求升降機廂在 16 s 內上升的總高度。', r'Find the total height risen by the car in the 16 s.',
       r'高度 = 線圖下的面積 $=\frac{1}{2}(3)(3.0)+(10)(3.0)+\frac{1}{2}(3)(3.0)$ \quad 1M\\$=%s$ m \quad 1A' % sf(H, 2),
       r'Height = area under the graph $=\frac{1}{2}(3)(3.0)+(10)(3.0)+\frac{1}{2}(3)(3.0)$ \quad 1M\\$=%s$ m \quad 1A' % sf(H, 2), '1M+1A'),
     P(2, 2, r'求升降機廂以恆速率上升期間電動機的有用輸出功率。', r'Find the useful output power of the motor while the car rises at constant speed.',
       r'$T=mg$，$P=mgv=(800)(9.81)(3.0)$ \quad 1M\\$=%s$ W \quad 1A' % sf(Pc),
       r'$T=mg$, $P=mgv=(800)(9.81)(3.0)$ \quad 1M\\$=%s$ W \quad 1A' % sf(Pc), '1M+1A'),
     P(3, 4, r'求在 $t=3.0$ s 前的一刻（加速階段結束前）電動機的有用輸出功率，並解釋為何它比 (b) 的答案大。', r'Find the useful output power of the motor just before $t=3.0$ s (at the end of the acceleration stage), and explain why it is greater than the answer to (b).',
       r'$a=\dfrac{3.0}{3.0}=1.0$ m s$^{-2}$，$T-mg=ma$，$T=800(9.81+1.0)=%s$ N \quad 1M\\$P=Tv=(%s)(3.0)=%s$ W \quad 1A\\加速時張力大於重量，而此刻速率與恆速階段相同，所以 $P=Tv$ 較大。 \quad 1' % (sf(m * (g + a), 4), sf(m * (g + a), 4), sf(Pmax)),
       r'$a=\dfrac{3.0}{3.0}=1.0$ m s$^{-2}$, $T-mg=ma$, $T=800(9.81+1.0)=%s$ N \quad 1M\\$P=Tv=(%s)(3.0)=%s$ W \quad 1A\\While accelerating the tension exceeds the weight, and at this instant the speed equals that in the constant-speed stage, so $P=Tv$ is larger. \quad 1' % (sf(m * (g + a), 4), sf(m * (g + a), 4), sf(Pmax)), '1M+1A+1')],
    fig_zh=axes('zh', 16, 4, 1, 0.5, W['zh']['t'], W['zh']['v'], pts=[(0, 0), (3, 3), (13, 3), (16, 0)], s=0.45, xlab_every=2, ylab_every=2),
    fig_en=axes('en', 16, 4, 1, 0.5, W['en']['t'], W['en']['v'], pts=[(0, 0), (3, 3), (13, 3), (16, 0)], s=0.45, xlab_every=2, ylab_every=2)))

# PS6 易：估算踏台階的功率
m, h, n, t = 50, 0.30, 40, 60
Pw = m * g * h * n / t
Q.append(sq(1, T,
    r'一名學生想估算自己做「踏台階」運動時的有用輸出功率：她反覆踏上一張矮凳再踏下，每次踏上時把整個身體升高。' + G,
    r'A student wants to estimate her useful output power when doing step-ups: she repeatedly steps up onto a low bench and back down, raising her whole body each time she steps up. ' + GE,
    [P(3, 3, r'寫出她需要量度的三個物理量，以及各用甚麼儀器量度。', r'State the three quantities she needs to measure and the instrument used for each.',
       r'她的質量，用磅秤 \quad 1\\矮凳的高度，用米尺 \quad 1\\踏上若干次所需的時間，用秒錶 \quad 1',
       r'Her mass, using bathroom scales \quad 1\\the height of the bench, using a metre rule \quad 1\\the time for a number of step-ups, using a stopwatch \quad 1', '1+1+1'),
     P(2, 2, r'她的質量為 50 kg，矮凳高 0.30 m，她在 60 s 內踏上 40 次。求她的平均有用輸出功率。', r'Her mass is 50 kg, the bench is 0.30 m high and she steps up 40 times in 60 s. Find her average useful output power.',
       r'$W=40mgh=40(50)(9.81)(0.30)=%s$ J \quad 1M\\$P=\dfrac{%s}{60}=%s$ W \quad 1A' % (sf(n * m * g * h), sf(n * m * g * h), sf(Pw)),
       r'$W=40mgh=40(50)(9.81)(0.30)=%s$ J \quad 1M\\$P=\dfrac{%s}{60}=%s$ W \quad 1A' % (sf(n * m * g * h), sf(n * m * g * h), sf(Pw)), '1M+1A')]))

# PS7 中：汽車水平及上斜
Pw, v, m, sn = 40e3, 20, 1000, 0.05
F = Pw / v
P2 = (F + m * g * sn) * v
Q.append(sq(2, T,
    r'一輛質量為 1000 kg 的汽車在水平路上以 20 m s$^{-1}$ 的恆速率行駛，引擎的輸出功率為 40 kW。' + G,
    r'A car of mass 1000 kg travels at a constant speed of 20 m s$^{-1}$ on a level road with an engine output power of 40 kW. ' + GE,
    [P(2, 2, r'求汽車的推動力。', r'Find the driving force on the car.',
       r'$F=\dfrac{P}{v}=\dfrac{40\,000}{20}$ \quad 1M\\$=%s$ N \quad 1A' % sf(F, 2),
       r'$F=\dfrac{P}{v}=\dfrac{40\,000}{20}$ \quad 1M\\$=%s$ N \quad 1A' % sf(F, 2), '1M+1A'),
     P(1, 1, r'汽車所受的阻力是多少？說明理由。', r'What is the resistive force on the car? Give a reason.',
       r'%s N，因為速度恆定，合力為零，阻力 = 推動力。 \quad 1' % sf(F, 2),
       r'%s N, because the velocity is constant, so the net force is zero and resistance = driving force. \quad 1' % sf(F, 2), '1'),
     P(2, 3, r'汽車隨後以相同速率駛上一條斜路，斜路每前進 20 m（沿路面量度）上升 1.0 m。假設阻力不變，求引擎所需的輸出功率。', r'The car then goes up a road at the same speed. The road rises 1.0 m for every 20 m along the road. Assuming the resistance is unchanged, find the engine output power required.',
       r'推動力 $=%s+(1000)(9.81)\left(\dfrac{1.0}{20}\right)=%s$ N \quad 1M\\$P=(%s)(20)=%s$ W（%s） \quad 1A' % (sf(F, 4), sf(F + m * g * sn, 4), sf(F + m * g * sn, 4), sf(P2), kW(P2)),
       r'Driving force $=%s+(1000)(9.81)\left(\dfrac{1.0}{20}\right)=%s$ N \quad 1M\\$P=(%s)(20)=%s$ W (%s) \quad 1A' % (sf(F, 4), sf(F + m * g * sn, 4), sf(F + m * g * sn, 4), sf(P2), kW(P2)), '1M+1A')]))

# PS8 難：單車阻力與 v² 成正比
P1, v1, P2 = 200, 8.0, 400
F1 = P1 / v1
k = F1 / v1 ** 2
v2 = v1 * (P2 / P1) ** (1 / 3)
Q.append(sq(3, T,
    r'一名單車手在水平路上以恆速率前進，他和單車所受的空氣阻力 $F$ 與速率 $v$ 的平方成正比，即 $F=kv^2$，其他阻力可忽略。當他的有用輸出功率為 200 W 時，速率為 8.0 m s$^{-1}$。',
    r'A cyclist rides at constant speed on a level road. The air resistance $F$ on him and the bicycle is proportional to the square of the speed $v$, i.e. $F=kv^2$; other resistance is negligible. When his useful output power is 200 W, his speed is 8.0 m s$^{-1}$.',
    [P(2, 2, r'求他以 8.0 m s$^{-1}$ 前進時所受的空氣阻力。', r'Find the air resistance on him at 8.0 m s$^{-1}$.',
       r'勻速，$F=\dfrac{P}{v}=\dfrac{200}{8.0}$ \quad 1M\\$=%s$ N \quad 1A' % sf(F1, 2),
       r'At constant speed, $F=\dfrac{P}{v}=\dfrac{200}{8.0}$ \quad 1M\\$=%s$ N \quad 1A' % sf(F1, 2), '1M+1A'),
     P(1, 1, r'求 $k$，並寫出單位。', r'Find $k$, with its unit.',
       r'$k=\dfrac{25}{8.0^2}=%s$ N s$^{2}$ m$^{-2}$（或 kg m$^{-1}$） \quad 1A' % sf(k),
       r'$k=\dfrac{25}{8.0^2}=%s$ N s$^{2}$ m$^{-2}$ (or kg m$^{-1}$) \quad 1A' % sf(k), '1A'),
     P(2, 3, r'若他把有用輸出功率增至 400 W，求他新的恆速率。', r'If he increases his useful output power to 400 W, find his new constant speed.',
       r'$P=Fv=kv^3$ \quad 1M\\$v=8.0\times2^{1/3}=%s$ m s$^{-1}$ \quad 1A' % sf(v2),
       r'$P=Fv=kv^3$ \quad 1M\\$v=8.0\times2^{1/3}=%s$ m s$^{-1}$ \quad 1A' % sf(v2), '1M+1A'),
     P(1, 2, r'解釋為何功率加倍，速率卻遠少於加倍。', r'Explain why doubling the power increases the speed by much less than double.',
       r'$P=kv^3$，速率增加時阻力亦增加得很快，速率只與 $P^{1/3}$ 成正比。 \quad 1',
       r'$P=kv^3$: the resistance rises rapidly with speed, so $v$ is only proportional to $P^{1/3}$. \quad 1', '1')]))

# PS9 中：斜輸送帶
m, v, sn, Fr = 600, 1.5, 0.25, 400
Fg = m * g * sn
Tn = Fg + Fr
Pw = Tn * v
Q.append(sq(2, T,
    r'在一個建築地盤，一條斜輸送帶以 1.5 m s$^{-1}$ 的恆速率把磚塊運上高處。輸送帶每前進 4.0 m（沿帶面量度）上升 1.0 m，如圖所示。任何時刻輸送帶上的磚塊總質量為 600 kg。輸送帶的機件因摩擦而須額外提供 400 N 的力。' + G,
    r'On a construction site, a sloping conveyor belt carries bricks upwards at a constant speed of 1.5 m s$^{-1}$. The belt rises 1.0 m for every 4.0 m along the belt, as shown. At any moment the total mass of bricks on the belt is 600 kg. Friction in the machinery requires an extra force of 400 N. ' + GE,
    [P(2, 2, r'求磚塊的總重量沿輸送帶的分量。', r'Find the component of the total weight of the bricks along the belt.',
       r'$mg\sin\theta=(600)(9.81)\left(\dfrac{1.0}{4.0}\right)$ \quad 1M\\$=%s$ N \quad 1A' % sf(Fg),
       r'$mg\sin\theta=(600)(9.81)\left(\dfrac{1.0}{4.0}\right)$ \quad 1M\\$=%s$ N \quad 1A' % sf(Fg), '1M+1A'),
     P(1, 1, r'求輸送帶須提供的總力。', r'Find the total force the belt must provide.',
       r'$F=%s+400=%s$ N \quad 1A' % (sf(Fg, 4), sf(Tn)), r'$F=%s+400=%s$ N \quad 1A' % (sf(Fg, 4), sf(Tn)), '1A'),
     P(2, 2, r'求推動輸送帶所需的功率。', r'Find the power needed to drive the belt.',
       r'$P=Fv=(%s)(1.5)$ \quad 1M\\$=%s$ W \quad 1A' % (sf(Tn), sf(Pw)),
       r'$P=Fv=(%s)(1.5)$ \quad 1M\\$=%s$ W \quad 1A' % (sf(Tn), sf(Pw)), '1M+1A')],
    **figs(incline, 5.0, 5.0 / math.sqrt(15), slab='4.0 m', hlab='1.0 m', obj='box', farrow='1.5 m s$^{-1}$')))

# PS10 中：電動單車上斜
Pw, Fr, m, sn = 250, 20, 90, 0.04
v1 = Pw / Fr
F2 = Fr + m * g * sn
v2 = Pw / F2
Q.append(sq(2, T,
    r'一部電動單車的電動機最大有用輸出功率為 250 W。騎單車者連單車的總質量為 90 kg，所受的阻力恆為 20 N。假設騎單車者不踩踏板。' + G,
    r'The motor of an electric bicycle has a maximum useful output power of 250 W. The total mass of the rider and the bicycle is 90 kg and the resistive force is constant at 20 N. Assume the rider does not pedal. ' + GE,
    [P(2, 2, r'求電動單車在水平路上的最高速率。', r'Find the maximum speed of the electric bicycle on a level road.',
       r'最高速率時推動力 = 阻力 = 20 N \quad 1M\\$v=\dfrac{250}{20}=%s$ m s$^{-1}$ \quad 1A' % sf(v1),
       r'At maximum speed, driving force = resistance = 20 N \quad 1M\\$v=\dfrac{250}{20}=%s$ m s$^{-1}$ \quad 1A' % sf(v1), '1M+1A'),
     P(2, 3, r'電動單車駛上一條斜路，斜路每前進 25 m（沿路面量度）上升 1.0 m。求它在這條斜路上的最高速率。', r'The electric bicycle goes up a road which rises 1.0 m for every 25 m along the road. Find its maximum speed on this road.',
       r'推動力 $=20+(90)(9.81)\left(\dfrac{1.0}{25}\right)=%s$ N \quad 1M\\$v=\dfrac{250}{%s}=%s$ m s$^{-1}$ \quad 1A' % (sf(F2), sf(F2), sf(v2)),
       r'Driving force $=20+(90)(9.81)\left(\dfrac{1.0}{25}\right)=%s$ N \quad 1M\\$v=\dfrac{250}{%s}=%s$ m s$^{-1}$ \quad 1A' % (sf(F2), sf(F2), sf(v2)), '1M+1A'),
     P(1, 2, r'解釋為何在斜路上的最高速率較低。', r'Explain why the maximum speed on the slope is lower.',
       r'上斜時推動力還要克服重量沿斜路的分量，所需的力較大；功率不變，$v=\dfrac{P}{F}$ 較小。 \quad 1',
       r'Going uphill the driving force must also balance the component of weight along the road, so a larger force is needed; with the same power, $v=\dfrac{P}{F}$ is smaller. \quad 1', '1')]))

# ---------------- power S ----------------
m, h, t = 950, 36, 18
Pw = m * g * h / t
Q.append(s(1, T, 2, 3,
    r'在建築地盤上，一部塔式起重機用 18 s 把一條質量 950 kg 的鋼樑以恆速率豎直吊高 36 m。不計摩擦，求起重機電動機的有用輸出功率。' + G,
    r'On a construction site, a tower crane lifts a steel beam of mass 950 kg vertically through 36 m at constant speed in 18 s. Neglecting friction, find the useful output power of the crane’s motor. ' + GE,
    r'$P=\dfrac{mgh}{t}=\dfrac{(950)(9.81)(36)}{18}$ \quad 1M\\$=%s$ W（%s） \quad 1A' % (sf(Pw), kW(Pw)),
    r'$P=\dfrac{mgh}{t}=\dfrac{(950)(9.81)(36)}{18}$ \quad 1M\\$=%s$ W (%s) \quad 1A' % (sf(Pw), kW(Pw))))

Pw, v = 180, 7.5
Q.append(s(1, T, 2, 3,
    r'一名單車手在水平路上以 7.5 m s$^{-1}$ 的恆速率前進，有用輸出功率為 180 W。求他和單車所受的總阻力。',
    r'A cyclist rides at a constant speed of 7.5 m s$^{-1}$ on a level road with a useful output power of 180 W. Find the total resistive force on him and the bicycle.',
    r'勻速，阻力 = 推動力 $=\dfrac{P}{v}=\dfrac{180}{7.5}$ \quad 1M\\$=%s$ N \quad 1A' % sf(Pw / v, 2),
    r'At constant speed, resistance = driving force $=\dfrac{P}{v}=\dfrac{180}{7.5}$ \quad 1M\\$=%s$ N \quad 1A' % sf(Pw / v, 2)))

r, h = 2.0e3, 50
Pw = r * g * h
Q.append(s(1, T, 2, 3,
    r'一條河流的水每秒有 $2.0\times10^{3}$ kg 流下一道 50 m 高的瀑布。求水減少重力勢能的功率。' + G,
    r'Each second, $2.0\times10^{3}$ kg of river water flows down a waterfall 50 m high. Find the rate at which the water loses gravitational potential energy. ' + GE,
    r'$P=\dfrac{m}{t}gh=(2.0\times10^{3})(9.81)(50)$ \quad 1M\\$=%s$ W \quad 1A' % sci(Pw),
    r'$P=\dfrac{m}{t}gh=(2.0\times10^{3})(9.81)(50)$ \quad 1M\\$=%s$ W \quad 1A' % sci(Pw)))

Pw, Fr = 55e3, 1800
v = Pw / Fr
Q.append(s(2, T, 3, 3,
    r'一輛汽車的最大引擎輸出功率為 55 kW，在水平路上所受的阻力恆為 1800 N。求汽車的最高速率，以 km h$^{-1}$ 表示。',
    r'A car has a maximum engine output power of 55 kW and the resistive force on it on a level road is constant at 1800 N. Find the maximum speed of the car in km h$^{-1}$.',
    r'最高速率時推動力 = 阻力，$v=\dfrac{55\,000}{1800}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A\\$=%s$ km h$^{-1}$ \quad 1A' % (sf(v), sf(v * 3.6)),
    r'At maximum speed, driving force = resistance, $v=\dfrac{55\,000}{1800}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A\\$=%s$ km h$^{-1}$ \quad 1A' % (sf(v), sf(v * 3.6))))

m, h, t = 50, 5.0, 8.0
Pw = m * g * h / t
Q.append(s(2, T, 2, 3,
    r'在體育課上，一名質量為 50 kg 的學生用 8.0 s 沿一條豎直的繩爬升了 5.0 m。求他克服重力的平均功率。' + G,
    r'In a PE lesson, a student of mass 50 kg climbs 5.0 m up a vertical rope in 8.0 s. Find his average power in doing work against gravity. ' + GE,
    r'$P=\dfrac{mgh}{t}=\dfrac{(50)(9.81)(5.0)}{8.0}$ \quad 1M\\$=%s$ W \quad 1A' % sf(Pw),
    r'$P=\dfrac{mgh}{t}=\dfrac{(50)(9.81)(5.0)}{8.0}$ \quad 1M\\$=%s$ W \quad 1A' % sf(Pw)))

m, Pw, h = 1000, 15e3, 30
t = m * g * h / Pw
Q.append(s(2, T, 2, 3,
    r'一部升降機電動機的有用輸出功率為 15 kW。它把總質量 1000 kg 的升降機廂以恆速率升高 30 m。不計摩擦，求所需的時間。' + G,
    r'The motor of a lift has a useful output power of 15 kW. It raises the lift car of total mass 1000 kg through 30 m at constant speed. Neglecting friction, find the time taken. ' + GE,
    r'$t=\dfrac{mgh}{P}=\dfrac{(1000)(9.81)(30)}{15\,000}$ \quad 1M\\$=%s$ s \quad 1A' % sf(t),
    r'$t=\dfrac{mgh}{P}=\dfrac{(1000)(9.81)(30)}{15\,000}$ \quad 1M\\$=%s$ s \quad 1A' % sf(t)))

Pw, v1, m, sn = 2.4e6, 40, 4.0e5, 0.01
Fr = Pw / v1
F2 = Fr + m * g * sn
v2 = Pw / F2
Q.append(s(3, T, 3, 4,
    r'一列質量為 $4.0\times10^{5}$ kg 的電動列車以 2.4 MW 的輸出功率在水平路軌上以 40 m s$^{-1}$ 的恆速率行駛。列車隨後駛上一段每前進 100 m（沿路軌量度）上升 1.0 m 的斜路，輸出功率及阻力都不變。求列車在斜路上的最終恆速率。' + G,
    r'An electric train of mass $4.0\times10^{5}$ kg travels at a constant speed of 40 m s$^{-1}$ on a level track with an output power of 2.4 MW. The train then goes up a gradient that rises 1.0 m for every 100 m along the track, with the output power and the resistance unchanged. Find the final constant speed of the train on the gradient. ' + GE,
    r'阻力 $=\dfrac{2.4\times10^{6}}{40}=%s$ N \quad 1A\\斜路上推動力 $=%s+(4.0\times10^{5})(9.81)(0.01)=%s$ N \quad 1M\\$v=\dfrac{2.4\times10^{6}}{%s}=%s$ m s$^{-1}$ \quad 1A' % (sci(Fr, 2), sci(Fr, 2), sci(F2, 4), sci(F2, 4), sf(v2)),
    r'Resistance $=\dfrac{2.4\times10^{6}}{40}=%s$ N \quad 1A\\Driving force on the gradient $=%s+(4.0\times10^{5})(9.81)(0.01)=%s$ N \quad 1M\\$v=\dfrac{2.4\times10^{6}}{%s}=%s$ m s$^{-1}$ \quad 1A' % (sci(Fr, 2), sci(Fr, 2), sci(F2, 4), sci(F2, 4), sf(v2))))

# =====================================================================
# 效率（eff）：MC 16、SQ 10、S 6
# =====================================================================
T = 'eff'


def pc(x, n=3):
    return sf(x, n) + '%'


# e1 易：效率定義
Q.append(mc(1, T,
    r'下列哪一項是一部機器的效率的定義？',
    r'Which of the following is the definition of the efficiency of a machine?',
    (r'$\dfrac{\text{有用輸出能量}}{\text{總輸入能量}}\times100\%$', r'$\dfrac{\text{useful energy output}}{\text{total energy input}}\times100\%$'),
    [(r'$\dfrac{\text{總輸入能量}}{\text{有用輸出能量}}\times100\%$', r'$\dfrac{\text{total energy input}}{\text{useful energy output}}\times100\%$'),
     (r'$\dfrac{\text{浪費的能量}}{\text{總輸入能量}}\times100\%$', r'$\dfrac{\text{energy wasted}}{\text{total energy input}}\times100\%$'),
     (r'$\dfrac{\text{有用輸出能量}}{\text{浪費的能量}}\times100\%$', r'$\dfrac{\text{useful energy output}}{\text{energy wasted}}\times100\%$')], 'B',
    r'效率 = 有用輸出能量 ÷ 總輸入能量 × 100%（亦可用功率計算）。A 是倒數，必定大於 100%；C 是浪費能量所佔的百分率；D 的分母不是總輸入能量。',
    r'Efficiency = useful energy output ÷ total energy input × 100% (powers may also be used). A is the reciprocal and would exceed 100%; C is the percentage wasted; D does not use the total input as the denominator.'))

# e2 易：升降機電動機效率
Ein, Eu = 50, 38
Q.append(mc(1, T,
    r'一部升降機的電動機在一次行程中獲得 50 kJ 的輸入能量，升降機廂增加了 38 kJ 的重力勢能。電動機及升降機系統的效率是多少？',
    r'In one trip, the motor of a lift receives 50 kJ of energy input and the lift car gains 38 kJ of gravitational potential energy. What is the efficiency of the motor and lift system?',
    pc(Eu / Ein * 100, 2), [pc((Ein - Eu) / Ein * 100, 2), pc(Ein / Eu * 100), pc(Eu / Ein, 2)], 'C',
    r'效率 $=\dfrac{38}{50}\times100\%%=%s$。A：浪費能量的百分率；B：比例倒轉；D：忘記乘 100%%。' % pc(Eu / Ein * 100, 2),
    r'Efficiency $=\dfrac{38}{50}\times100\%%=%s$. A: the percentage wasted; B: ratio inverted; D: not multiplied by 100%%.' % pc(Eu / Ein * 100, 2)))

# e3 易：能量流程圖
Ein, Eu, Eh = 500, 120, 300
Es = Ein - Eu - Eh
Q.append(mc(1, T,
    r'下圖是一部電動絞車在一段時間內的能量流程圖。絞車的效率是多少？',
    r'The figure shows the energy flow diagram of an electric winch over a period of time. What is the efficiency of the winch?',
    pc(Eu / Ein * 100, 2), [pc(Eu / Eh * 100, 2), pc(Eh / Ein * 100, 2), pc((Ein - Eu) / Ein * 100, 2)], 'D',
    r'效率 $=\dfrac{120}{500}\times100\%%=%s$。A：除以浪費的內能；B：內能所佔的百分率；C：所有浪費能量所佔的百分率。' % pc(Eu / Ein * 100, 2),
    r'Efficiency $=\dfrac{120}{500}\times100\%%=%s$. A: divided by the internal energy wasted; B: percentage that becomes internal energy; C: percentage of all wasted energy.' % pc(Eu / Ein * 100, 2),
    fig_zh=flow('zh', '500 J', [('useful', '120 J'), ('heat', '300 J'), ('sound', '80 J')], dev='電動絞車'),
    fig_en=flow('en', '500 J', [('useful', '120 J'), ('heat', '300 J'), ('sound', '80 J')], dev='electric\\\\winch')))

# e4 易：單車手上斜坡的能量轉換
Q.append(mc(1, T,
    r'一名單車手以恆速率騎單車上斜坡。下列哪一項最能描述這段時間內主要的能量轉換？',
    r'A cyclist rides up a slope at constant speed. Which of the following best describes the main energy conversion during this time?',
    ('肌肉的化學能 → 重力勢能 + 內能', 'chemical energy in muscles → gravitational potential energy + internal energy'),
    [('肌肉的化學能 → 動能 + 內能', 'chemical energy in muscles → kinetic energy + internal energy'),
     ('重力勢能 → 動能', 'gravitational potential energy → kinetic energy'),
     ('動能 → 重力勢能', 'kinetic energy → gravitational potential energy')], 'A',
    r'恆速率，動能不變（B、D 錯）；單車手上升，重力勢能增加，這些能量來自肌肉的化學能，部分化學能變成內能（身體發熱、克服摩擦）。C 是下坡時的轉換。',
    r'At constant speed the KE is unchanged (B and D wrong). The cyclist rises, so GPE increases; this energy comes from chemical energy in the muscles, part of which becomes internal energy (body heat, friction). C describes going downhill.'))

# e5 中：升降機輸入能量
eta, m, h = 0.80, 1000, 24
Eu = m * g * h
Ein = Eu / eta
Q.append(mc(2, T,
    r'一部升降機的效率為 80%。它把總質量 1000 kg 的升降機廂以恆速率升高 24 m。升降機所需的總輸入能量是多少？' + G,
    r'A lift has an efficiency of 80%. It raises its car of total mass 1000 kg through 24 m at constant speed. What is the total energy input to the lift? ' + GE,
    u(Ein / 1000, 'kJ'), [u(Eu * eta / 1000, 'kJ'), u(Eu / 1000, 'kJ'), u(m * h / eta / 1000, 'kJ')], 'B',
    r'有用輸出 $=mgh=(1000)(9.81)(24)=%s$ J；輸入 $=\dfrac{%s}{0.80}=%s$ J $=%s$ kJ。A：乘了效率而不是除；C：只計有用輸出；D：漏了 $g$。' % (sf(Eu), sf(Eu), sf(Ein), sf(Ein / 1000)),
    r'Useful output $=mgh=(1000)(9.81)(24)=%s$ J; input $=\dfrac{%s}{0.80}=%s$ J $=%s$ kJ. A: multiplied by the efficiency instead of dividing; C: only the useful output; D: $g$ omitted.' % (sf(Eu), sf(Eu), sf(Ein), sf(Ein / 1000))))

# e6 中：水力發電效率
r, h, Po = 2.0e4, 90, 15e6
Pin = r * g * h
eta = Po / Pin * 100
Q.append(mc(2, T,
    r'一座水力發電站每秒有 $2.0\times10^{4}$ kg 的水流下 90 m 的豎直高度，發電站的電功率輸出為 15 MW。發電站的效率是多少？' + G,
    r'In a hydroelectric power station, $2.0\times10^{4}$ kg of water falls through a vertical height of 90 m each second. The electrical power output of the station is 15 MW. What is the efficiency of the station? ' + GE,
    pc(eta), [pc(Pin / Po * 100), pc(100 - eta), pc(Po / (r * h) * 100)], 'A',
    r'輸入功率 $=(2.0\times10^{4})(9.81)(90)=%s$ W；效率 $=\dfrac{15\times10^{6}}{%s}\times100\%%=%s$。B：比例倒轉；C：浪費的百分率；D：漏了 $g$（效率不可能超過 100%%）。' % (sci(Pin), sci(Pin), pc(eta)),
    r'Input power $=(2.0\times10^{4})(9.81)(90)=%s$ W; efficiency $=\dfrac{15\times10^{6}}{%s}\times100\%%=%s$. B: ratio inverted; C: percentage wasted; D: $g$ omitted (efficiency cannot exceed 100%%).' % (sci(Pin), sci(Pin), pc(eta))))

# e7 中：單車手所需食物能量
eta, F, v, t = 0.25, 30, 5.0, 3600
Eu = F * v * t
Ein = Eu / eta
Q.append(mc(2, T,
    r'一名單車手以 5.0 m s$^{-1}$ 的恆速率在水平路上騎了 1 小時，他和單車所受的總阻力為 30 N。若人體把食物能量轉為有用功的效率為 25%，他在這段時間需消耗多少食物能量？',
    r'A cyclist rides at a constant speed of 5.0 m s$^{-1}$ on a level road for 1 hour. The total resistive force on him and the bicycle is 30 N. If the efficiency with which his body converts food energy into useful work is 25%, how much food energy does he use in this time?',
    S(Ein) + ' J', [S(Eu) + ' J', S(Eu * eta) + ' J', S(F * v * 60 / eta) + ' J'], 'D',
    r'有用功 $=Fs=Fvt=(30)(5.0)(3600)=%s$ J；食物能量 $=\dfrac{%s}{0.25}=%s$ J。A：只計有用功；B：乘了效率；C：把 1 小時當作 60 s。' % (sci(Eu), sci(Eu), sci(Ein)),
    r'Useful work $=Fs=Fvt=(30)(5.0)(3600)=%s$ J; food energy $=\dfrac{%s}{0.25}=%s$ J. A: useful work only; B: multiplied by the efficiency; C: 1 hour taken as 60 s.' % (sci(Eu), sci(Eu), sci(Ein))))

# e8 中：判斷題 效率
Q.append(mc(2, T,
    r'下列有關機器效率的敘述，哪些正確？\\(1) 兩部機器獲得相同的輸入能量時，效率較高的一部有用輸出能量較多。\\(2) 效率可以用有用輸出功率除以輸入功率計算。\\(3) 效率較高的機器所做的功一定較多。',
    r'Which of the following statements about the efficiency of machines are correct?\\(1) When two machines receive the same energy input, the one with the higher efficiency gives more useful energy output.\\(2) Efficiency can be calculated as useful output power divided by input power.\\(3) A machine with a higher efficiency must do more work.',
    st('12'), [st('1'), st('13'), st('123')], 'C',
    r'(1) 有用輸出 = 效率 × 輸入，輸入相同時效率高者輸出多，正確。(2) 功率 = 能量 ÷ 時間，同一段時間內兩者之比相同，正確。(3) 所做的功還取決於輸入能量多少（及運作時間），效率高不一定做功多，錯。',
    r'(1) Useful output = efficiency × input, so with the same input the more efficient machine gives more: correct. (2) Power = energy ÷ time; over the same time the ratio is the same: correct. (3) The work done also depends on how much energy is supplied (and for how long); higher efficiency does not mean more work: wrong.'))

# e9 中：登山纜車效率
Pin, m, v, sn = 30e3, 5000, 2.0, 0.20
Pu = m * g * v * sn
eta = Pu / Pin * 100
Q.append(mc(2, T,
    r'一輛登山纜車連乘客的總質量為 5000 kg，以 2.0 m s$^{-1}$ 的恆速率沿一條每前進 5.0 m（沿路軌量度）上升 1.0 m 的路軌上山。拉動纜車的電動機輸入功率為 30 kW。若只把纜車增加的重力勢能視為有用輸出，系統的效率是多少？' + G,
    r'A funicular car with its passengers has a total mass of 5000 kg and travels up a track at a constant speed of 2.0 m s$^{-1}$. The track rises 1.0 m for every 5.0 m along the track. The motor pulling the car has an input power of 30 kW. Taking only the gain in GPE of the car as useful output, what is the efficiency of the system? ' + GE,
    pc(eta), [pc(m * v * sn / Pin * 100), pc(Pin / Pu * 100), pc(100 - eta)], 'B',
    r'每秒上升 $2.0\times\dfrac{1.0}{5.0}=0.40$ m，有用輸出功率 $=(5000)(9.81)(0.40)=%s$ W；效率 $=\dfrac{%s}{30\,000}\times100\%%=%s$。A：漏了 $g$；C：比例倒轉；D：浪費的百分率。' % (sf(Pu), sf(Pu), pc(eta)),
    r'The car rises $2.0\times\dfrac{1.0}{5.0}=0.40$ m each second, so useful output power $=(5000)(9.81)(0.40)=%s$ W; efficiency $=\dfrac{%s}{30\,000}\times100\%%=%s$. A: $g$ omitted; C: ratio inverted; D: percentage wasted.' % (sf(Pu), sf(Pu), pc(eta))))

# e10 中：升降機速率（含效率）
eta, Pin, m = 0.65, 18e3, 1400
v = eta * Pin / (m * g)
Q.append(mc(2, T,
    r'一部升降機電動機的輸入功率為 18 kW，整個升降機系統的效率為 65%。它把總質量 1400 kg 的升降機廂以恆速率吊起。升降機廂上升的速率是多少？' + G,
    r'The motor of a lift has an input power of 18 kW and the efficiency of the whole lift system is 65%. It raises the lift car of total mass 1400 kg at constant speed. At what speed does the car rise? ' + GE,
    u(v, r'm s$^{-1}$'), [u(Pin / (m * g), r'm s$^{-1}$'), u(eta * Pin / m, r'm s$^{-1}$'), u(Pin / eta / (m * g), r'm s$^{-1}$')], 'A',
    r'有用輸出功率 $=0.65\times18\,000=11\,700$ W $=mgv$；$v=\dfrac{11\,700}{(1400)(9.81)}=%s$ m s$^{-1}$。B：沒有考慮效率；C：漏了 $g$；D：除以效率而不是乘。' % sf(v),
    r'Useful output power $=0.65\times18\,000=11\,700$ W $=mgv$; $v=\dfrac{11\,700}{(1400)(9.81)}=%s$ m s$^{-1}$. B: efficiency ignored; C: $g$ omitted; D: divided by the efficiency instead of multiplying.' % sf(v)))

# e11 中：升降機所需輸入功率
eta, m, h, t = 0.85, 800, 40, 50
Pu = m * g * h / t
Pin = Pu / eta
Q.append(mc(2, T,
    r'一部效率為 85% 的升降機用 50 s 把總質量 800 kg 的升降機廂以恆速率升高 40 m。電動機的輸入功率是多少？' + G,
    r'A lift of efficiency 85% raises its car of total mass 800 kg through 40 m at constant speed in 50 s. What is the input power to the motor? ' + GE,
    kW(Pin), [kW(Pu), kW(Pu * eta), kW(m * h / t / eta)], 'C',
    r'有用輸出功率 $=\dfrac{(800)(9.81)(40)}{50}=%s$ W；輸入功率 $=\dfrac{%s}{0.85}=%s$ W $=%s$。A：沒有考慮效率；B：乘了效率；D：漏了 $g$。' % (sf(Pu), sf(Pu), sf(Pin), kW(Pin)),
    r'Useful output power $=\dfrac{(800)(9.81)(40)}{50}=%s$ W; input power $=\dfrac{%s}{0.85}=%s$ W $=%s$. A: efficiency ignored; B: multiplied by the efficiency; D: $g$ omitted.' % (sf(Pu), sf(Pu), sf(Pin), kW(Pin))))

# e12 中：升降機功率流程圖
Pin, Ph, Pf = 40, 6, 4
Pu = Pin - Ph - Pf
Q.append(mc(2, T,
    r'下圖顯示一部升降機以恆速率上升時的功率流程圖：電動機的輸入功率為 40 kW，其中 6 kW 在電動機內變成內能，4 kW 因滑輪及路軌的摩擦而損失，其餘用來增加升降機廂的重力勢能。升降機系統的效率是多少？',
    r'The figure shows the power flow diagram of a lift rising at constant speed: the input power to the motor is 40 kW, of which 6 kW becomes internal energy in the motor, 4 kW is lost due to friction in the pulleys and guide rails, and the rest increases the GPE of the lift car. What is the efficiency of the lift system?',
    pc(Pu / Pin * 100, 2), [pc((Pin - Ph) / Pin * 100, 2), pc((Pin - Pf) / Pin * 100, 2), pc((Ph + Pf) / Pin * 100, 2)], 'D',
    r'有用輸出功率 $=40-6-4=30$ kW；效率 $=\dfrac{30}{40}\times100\%%=%s$。A：只減去電動機的損失；B：只減去摩擦損失；C：浪費的百分率。' % pc(Pu / Pin * 100, 2),
    r'Useful output power $=40-6-4=30$ kW; efficiency $=\dfrac{30}{40}\times100\%%=%s$. A: only the motor loss subtracted; B: only the friction loss subtracted; C: the percentage wasted.' % pc(Pu / Pin * 100, 2),
    fig_zh=flow('zh', '40 kW', [('增加重力勢能', '?'), ('電動機的內能', '6 kW'), ('摩擦損失', '4 kW')], dev='電動機及\\\\升降機', power=True),
    fig_en=flow('en', '40 kW', [('gain in GPE', '?'), ('internal energy\\\\in motor', '6 kW'), ('friction loss', '4 kW')], dev='motor\\\\and lift', power=True)))

# e13 難：抽水蓄能
Ein, ep, eg = 5.0e10, 0.80, 0.85
Eout = Ein * ep * eg
Q.append(mc(3, T,
    r'在一個抽水蓄能發電系統中，晚上用 $5.0\times10^{10}$ J 的電能把水由下水塘抽到上水塘，抽水的效率為 80%。日間讓水流回下水塘發電，發電的效率為 85%。日間可產生多少電能？',
    r'In a pumped-storage system, $5.0\times10^{10}$ J of electrical energy is used at night to pump water from a lower reservoir to an upper reservoir, with a pumping efficiency of 80%. In the daytime the water flows back down to generate electricity with an efficiency of 85%. How much electrical energy is generated in the daytime?',
    S(Eout) + ' J', [S(Ein * eg) + ' J', S(Ein * ep) + ' J', S(Ein * (ep + eg) / 2) + ' J'], 'B',
    r'儲存的重力勢能 $=0.80\times5.0\times10^{10}=4.0\times10^{10}$ J；產生的電能 $=0.85\times4.0\times10^{10}=%s$ J（整體效率 68%%）。A：只計發電效率；C：只計抽水效率；D：誤取兩個效率的平均值。' % sci(Eout),
    r'GPE stored $=0.80\times5.0\times10^{10}=4.0\times10^{10}$ J; electrical energy generated $=0.85\times4.0\times10^{10}=%s$ J (overall efficiency 68%%). A: only the generating efficiency used; C: only the pumping efficiency used; D: average of the two efficiencies.' % sci(Eout)))

# e14 難：單車上山的食物能量功率
eta, m, h, t = 0.22, 80, 150, 600
Pu = m * g * h / t
Pin = Pu / eta
Q.append(mc(3, T,
    r'一名單車手連單車的總質量為 80 kg，他用 10 分鐘以恆速率騎上一個山坡，豎直上升了 150 m。他的肌肉把食物能量轉為有用功的效率為 22%。不計空氣阻力及摩擦，他消耗食物能量的平均功率是多少？' + G,
    r'A cyclist with a total mass (including the bicycle) of 80 kg rides up a hill at constant speed in 10 minutes, rising 150 m vertically. His muscles convert food energy into useful work with an efficiency of 22%. Neglecting air resistance and friction, what is the average rate at which he uses food energy? ' + GE,
    u(Pin, 'W'), [u(Pu, 'W'), u(Pu * eta, 'W', 3), kW(m * g * h / 10 / eta)], 'A',
    r'有用功率 $=\dfrac{(80)(9.81)(150)}{600}=%s$ W；食物能量的功率 $=\dfrac{%s}{0.22}=%s$ W。B：只計有用功率；C：乘了效率；D：把 10 分鐘當作 10 s。' % (sf(Pu), sf(Pu), sf(Pin)),
    r'Useful power $=\dfrac{(80)(9.81)(150)}{600}=%s$ W; rate of using food energy $=\dfrac{%s}{0.22}=%s$ W. B: useful power only; C: multiplied by the efficiency; D: 10 minutes taken as 10 s.' % (sf(Pu), sf(Pu), sf(Pin))))

# e15 難：絞車拉車上斜坡的效率
m, Ls, h, f = 200, 50, 5.0, 150
Eu = m * g * h
Win = Eu + f * Ls
eta = Eu / Win * 100
Q.append(mc(3, T,
    r'一部絞車用一條與斜坡平行的繩，把一輛 200 kg 的手推車以恆速率沿一個長 50 m 的斜坡拉上，斜坡頂比底部高 5.0 m。手推車所受的摩擦力為 150 N。若把手推車增加的重力勢能視為有用輸出，繩對手推車做功的效率是多少？' + G,
    r'A winch uses a rope parallel to a slope to pull a 200 kg trolley at constant speed up a slope 50 m long. The top of the slope is 5.0 m above the bottom. The friction on the trolley is 150 N. Taking the gain in GPE of the trolley as the useful output, what is the efficiency of the work done by the rope on the trolley? ' + GE,
    pc(eta), [pc(f * Ls / Win * 100), pc(Eu / (f * Ls) * 100), pc(Eu / (Eu + f * h) * 100)], 'D',
    r'有用輸出 $=mgh=(200)(9.81)(5.0)=%s$ J；摩擦做功 $=150\times50=%s$ J；繩做的功 $=%s$ J。效率 $=\dfrac{%s}{%s}\times100\%%=%s$。A：摩擦損失所佔百分率；B：把勢能除以摩擦損失；C：摩擦力誤乘豎直高度。' % (sf(Eu, 4), sf(f * Ls, 4), sf(Win, 5), sf(Eu, 4), sf(Win, 5), pc(eta)),
    r'Useful output $=mgh=(200)(9.81)(5.0)=%s$ J; work against friction $=150\times50=%s$ J; work by the rope $=%s$ J. Efficiency $=\dfrac{%s}{%s}\times100\%%=%s$. A: percentage lost to friction; B: GPE divided by the friction loss; C: friction multiplied by the vertical height.' % (sf(Eu, 4), sf(f * Ls, 4), sf(Win, 5), sf(Eu, 4), sf(Win, 5), pc(eta))))

# e16 易：效率小於 100% 的原因
Q.append(mc(1, T,
    r'一部用電動機推動的扶手電梯的效率小於 100%。下列哪一項是主要原因？',
    r'An escalator driven by an electric motor has an efficiency of less than 100%. Which of the following is the main reason?',
    ('部分輸入能量因摩擦而變成內能及聲能', 'Part of the energy input becomes internal energy and sound due to friction'),
    [('部分輸入能量消失了', 'Part of the energy input disappears'),
     ('乘客的重力勢能增加了', 'The GPE of the passengers increases'),
     ('扶手電梯以恆速率運行，動能沒有增加', 'The escalator runs at constant speed, so there is no gain in KE')], 'B',
    r'能量不會消失（A 錯）。乘客增加的重力勢能正是有用輸出（C 錯）。效率低於 100% 是因為摩擦等令部分能量變成內能及聲能，這些不是有用輸出。動能不變與效率高低無關（D 錯）。',
    r'Energy cannot disappear (A wrong). The gain in GPE of the passengers is the useful output (C wrong). Efficiency is below 100% because friction etc. turns part of the energy into internal energy and sound, which are not useful. Constant KE has nothing to do with the efficiency (D wrong).'))

# ---------------- eff SQ ----------------
# ES1 易：升降機能量流程圖
Ein, Eh, Es, h = 60, 12, 3, 5.0
Eu = Ein - Eh - Es
eta = Eu / Ein * 100
mm = Eu * 1000 / (g * h)
Q.append(sq(1, T,
    r'下圖是一部升降機把升降機廂由地面升高 5.0 m 時的能量流程圖。' + G,
    r'The figure shows the energy flow diagram of a lift when it raises its car 5.0 m from the ground. ' + GE,
    [P(1, 1, r'求升降機廂增加的重力勢能 $E$。', r'Find the gain in GPE of the lift car, $E$.',
       r'$E=60-12-3=%s$ kJ \quad 1A' % sf(Eu, 2), r'$E=60-12-3=%s$ kJ \quad 1A' % sf(Eu, 2), '1A'),
     P(2, 2, r'求升降機的效率。', r'Find the efficiency of the lift.',
       r'效率 $=\dfrac{45}{60}\times100\%%$ \quad 1M\\$=%s$ \quad 1A' % pc(eta, 2),
       r'Efficiency $=\dfrac{45}{60}\times100\%%$ \quad 1M\\$=%s$ \quad 1A' % pc(eta, 2), '1M+1A'),
     P(2, 2, r'求升降機廂的質量。', r'Find the mass of the lift car.',
       r'$mgh=45\,000$，$m=\dfrac{45\,000}{(9.81)(5.0)}$ \quad 1M\\$=%s$ kg \quad 1A' % sf(mm),
       r'$mgh=45\,000$, $m=\dfrac{45\,000}{(9.81)(5.0)}$ \quad 1M\\$=%s$ kg \quad 1A' % sf(mm), '1M+1A')],
    fig_zh=flow('zh', '60 kJ', [('增加重力勢能 $E$', '?'), ('heat', '12 kJ'), ('sound', '3 kJ')], dev='升降機'),
    fig_en=flow('en', '60 kJ', [('gain in GPE $E$', '?'), ('heat', '12 kJ'), ('sound', '3 kJ')], dev='lift')))

# ES2 中：水力發電站數據表
h, r, Po = 110, 1.5e4, 13.5e6
Pin = r * g * h
eta = Po / Pin * 100
Q.append(sq(2, T,
    r'下表列出一座水力發電站的一些數據。' + G,
    r'The table lists some data of a hydroelectric power station. ' + GE,
    [P(2, 2, r'求水每秒減少的重力勢能。', r'Find the loss in GPE of the water per second.',
       r'$P=\dfrac{m}{t}gh=(1.5\times10^{4})(9.81)(110)$ \quad 1M\\$=%s$ W \quad 1A' % sci(Pin),
       r'$P=\dfrac{m}{t}gh=(1.5\times10^{4})(9.81)(110)$ \quad 1M\\$=%s$ W \quad 1A' % sci(Pin), '1M+1A'),
     P(2, 2, r'求發電站的效率。', r'Find the efficiency of the power station.',
       r'效率 $=\dfrac{13.5\times10^{6}}{%s}\times100\%%$ \quad 1M\\$=%s$ \quad 1A' % (sci(Pin), pc(eta)),
       r'Efficiency $=\dfrac{13.5\times10^{6}}{%s}\times100\%%$ \quad 1M\\$=%s$ \quad 1A' % (sci(Pin), pc(eta)), '1M+1A'),
     P(2, 2, r'在雨季，每秒流過渦輪機的水量增加了 20%，而高度及效率不變。求新的電功率輸出。', r'In the rainy season, the mass of water flowing through the turbine each second increases by 20%, while the height and efficiency are unchanged. Find the new electrical power output.',
       r'輸入功率 $\propto\dfrac{m}{t}$，輸出亦增加 20%% \quad 1M\\$P=1.2\times13.5=%s$ MW \quad 1A' % sf(1.2 * 13.5),
       r'Input power $\propto\dfrac{m}{t}$, so the output also rises by 20%% \quad 1M\\$P=1.2\times13.5=%s$ MW \quad 1A' % sf(1.2 * 13.5), '1M+1A')],
    **tablefig([('水塘水面至渦輪機的高度', ['110 m']), ('每秒流過渦輪機的水', [r'$1.5\times10^{4}$ kg']), ('電功率輸出', ['13.5 MW'])],
               [('height of reservoir surface above turbine', ['110 m']), ('mass of water through turbine per second', [r'$1.5\times10^{4}$ kg']), ('electrical power output', ['13.5 MW'])], hw=6.8, cw=2.4)))

# ES3 中：水泵由井抽水
h, mm, t, Pin = 8.0, 500, 60, 1.2e3
Pu = mm * g * h / t
eta = Pu / Pin * 100
Ew = Pin * t - mm * g * h
Q.append(sq(2, T,
    r'一部輸入功率為 1.2 kW 的水泵把井水抽到屋頂的水箱。水箱的入水口比井的水面高 8.0 m。水泵用 60 s 抽了 500 kg 的水。水的速率改變可忽略。' + G,
    r'A water pump with an input power of 1.2 kW pumps water from a well to a tank on a roof. The inlet of the tank is 8.0 m above the water surface in the well. The pump raises 500 kg of water in 60 s. The change in speed of the water is negligible. ' + GE,
    [P(2, 2, r'求水泵的有用輸出功率。', r'Find the useful output power of the pump.',
       r'$P=\dfrac{mgh}{t}=\dfrac{(500)(9.81)(8.0)}{60}$ \quad 1M\\$=%s$ W \quad 1A' % sf(Pu),
       r'$P=\dfrac{mgh}{t}=\dfrac{(500)(9.81)(8.0)}{60}$ \quad 1M\\$=%s$ W \quad 1A' % sf(Pu), '1M+1A'),
     P(2, 2, r'求水泵的效率。', r'Find the efficiency of the pump.',
       r'效率 $=\dfrac{%s}{1200}\times100\%%$ \quad 1M\\$=%s$ \quad 1A' % (sf(Pu), pc(eta)),
       r'Efficiency $=\dfrac{%s}{1200}\times100\%%$ \quad 1M\\$=%s$ \quad 1A' % (sf(Pu), pc(eta)), '1M+1A'),
     P(1, 2, r'求水泵在這 60 s 內浪費的能量。', r'Find the energy wasted by the pump in these 60 s.',
       r'$1200\times60-(500)(9.81)(8.0)=%s$ J \quad 1A' % sf(Ew), r'$1200\times60-(500)(9.81)(8.0)=%s$ J \quad 1A' % sf(Ew), '1A')]))

# ES4 中：單車手食物能量
eta, s_, v, F = 0.20, 15e3, 6.0, 25
Eu = F * s_
Ein = Eu / eta
Q.append(sq(2, T,
    r'一名單車手以 6.0 m s$^{-1}$ 的恆速率在水平路上騎了 15 km，她和單車所受的總阻力為 25 N。她的肌肉把食物能量轉為有用功的效率為 20%。',
    r'A cyclist rides 15 km on a level road at a constant speed of 6.0 m s$^{-1}$. The total resistive force on her and the bicycle is 25 N. Her muscles convert food energy into useful work with an efficiency of 20%.',
    [P(2, 2, r'求她所做的有用功。', r'Find the useful work she does.',
       r'推動力 = 阻力 = 25 N，$W=Fs=25\times15\,000$ \quad 1M\\$=%s$ J \quad 1A' % sci(Eu),
       r'Driving force = resistance = 25 N, $W=Fs=25\times15\,000$ \quad 1M\\$=%s$ J \quad 1A' % sci(Eu), '1M+1A'),
     P(2, 2, r'求她所消耗的食物能量。', r'Find the food energy she uses.',
       r'$E=\dfrac{%s}{0.20}$ \quad 1M\\$=%s$ J \quad 1A' % (sci(Eu), sci(Ein)),
       r'$E=\dfrac{%s}{0.20}$ \quad 1M\\$=%s$ J \quad 1A' % (sci(Eu), sci(Ein)), '1M+1A'),
     P(1, 2, r'其餘的食物能量變成甚麼？', r'What happens to the rest of the food energy?',
       r'主要變成她身體的內能（熱），經皮膚及呼吸散失到周圍環境。 \quad 1',
       r'It mainly becomes internal energy (heat) in her body, which is lost to the surroundings through the skin and breathing. \quad 1', '1')]))

# ES5 中：模型水力渦輪機實驗
r, H, m, v = 0.40, 2.5, 0.20, 1.2
Pin = r * g * H
Pu = m * g * v
eta = Pu / Pin * 100
Q.append(sq(2, T,
    r'一名學生用下圖的模型研究小型水力渦輪機的效率。水由水箱經水管流下，推動比水箱水面低 2.5 m 的小渦輪機，每秒流過 0.40 kg 的水。渦輪機的轉軸用一條繩把一個 0.20 kg 的重物以 1.2 m s$^{-1}$ 的恆速率豎直吊起。水箱的水面高度保持不變，水流出渦輪機時的動能可略去不計。' + G,
    r'A student uses the model shown to study the efficiency of a small water turbine. Water flows from a tank down a pipe and turns a small turbine 2.5 m below the water surface in the tank; 0.40 kg of water passes through each second. The axle of the turbine winds up a string, raising a 0.20 kg load vertically at a constant speed of 1.2 m s$^{-1}$. The water level in the tank is kept constant and the KE of the water leaving the turbine is negligible. ' + GE,
    [P(2, 2, r'求水每秒減少的重力勢能。', r'Find the loss in GPE of the water per second.',
       r'$P_\text{in}=\dfrac{m}{t}gh=(0.40)(9.81)(2.5)$ \quad 1M\\$=%s$ W \quad 1A' % sf(Pin),
       r'$P_\text{in}=\dfrac{m}{t}gh=(0.40)(9.81)(2.5)$ \quad 1M\\$=%s$ W \quad 1A' % sf(Pin), '1M+1A'),
     P(3, 3, r'求渦輪機吊起重物的有用輸出功率，以及這個模型的效率。', r'Find the useful output power of the turbine in raising the load, and the efficiency of the model.',
       r'$P_\text{out}=mgv=(0.20)(9.81)(1.2)$ \quad 1M\\$=%s$ W \quad 1A\\效率 $=\dfrac{%s}{%s}\times100\%%=%s$ \quad 1A' % (sf(Pu), sf(Pu), sf(Pin), pc(eta)),
       r'$P_\text{out}=mgv=(0.20)(9.81)(1.2)$ \quad 1M\\$=%s$ W \quad 1A\\Efficiency $=\dfrac{%s}{%s}\times100\%%=%s$ \quad 1A' % (sf(Pu), sf(Pu), sf(Pin), pc(eta)), '1M+1A+1A'),
     P(1, 2, r'提出一個方法提高這個模型的效率。', r'Suggest one way to improve the efficiency of this model.',
       r'在渦輪機轉軸加潤滑油以減少摩擦（或用較光滑的水管、令水流更準確地沖向葉片等）。 \quad 1',
       r'Lubricate the turbine axle to reduce friction (or use a smoother pipe, direct the water jet better onto the blades, etc.). \quad 1', '1')],
    **figs(lambda L: modelhydro(L))))

# ES6 難：有平衡重物的升降機效率
mcar, mw, v, Pin = 1200, 1000, 2.0, 9.0e3
Pu = (mcar - mw) * g * v
eta = Pu / Pin
Pin2 = mcar * g * v / eta
Q.append(sq(3, T,
    r'一部升降機的升降機廂連乘客的總質量為 1200 kg，平衡重物的質量為 1000 kg，兩者由繞過頂部滑輪的鋼纜連接，如圖所示。電動機的輸入功率為 9.0 kW，令升降機廂以 2.0 m s$^{-1}$ 的恆速率上升。' + G,
    r'The lift car of a lift with its passengers has a total mass of 1200 kg and the counterweight has a mass of 1000 kg. They are connected by a cable over a pulley at the top, as shown. The input power to the motor is 9.0 kW, and the car rises at a constant speed of 2.0 m s$^{-1}$. ' + GE,
    [P(2, 3, r'求系統的重力勢能增加的速率（即電動機的有用輸出功率）。', r'Find the rate of increase of the GPE of the system (i.e. the useful output power of the motor).',
       r'$P=(1200-1000)(9.81)(2.0)$ \quad 1M\\$=%s$ W \quad 1A' % sf(Pu),
       r'$P=(1200-1000)(9.81)(2.0)$ \quad 1M\\$=%s$ W \quad 1A' % sf(Pu), '1M+1A'),
     P(2, 2, r'求升降機系統的效率。', r'Find the efficiency of the lift system.',
       r'效率 $=\dfrac{%s}{9000}\times100\%%$ \quad 1M\\$=%s$ \quad 1A' % (sf(Pu), pc(eta * 100)),
       r'Efficiency $=\dfrac{%s}{9000}\times100\%%$ \quad 1M\\$=%s$ \quad 1A' % (sf(Pu), pc(eta * 100)), '1M+1A'),
     P(2, 3, r'若拆去平衡重物，而系統的效率不變，求電動機所需的輸入功率，並由此說明平衡重物的作用。', r'If the counterweight were removed and the efficiency of the system stayed the same, find the input power required, and hence state the use of the counterweight.',
       r'$P_\text{in}=\dfrac{(1200)(9.81)(2.0)}{%s}=%s$ W（約 %s） \quad 1A\\平衡重物大大減少電動機所需的輸入功率（及能量）。 \quad 1' % (sf(eta, 3), sf(Pin2), kW(Pin2)),
       r'$P_\text{in}=\dfrac{(1200)(9.81)(2.0)}{%s}=%s$ W (about %s) \quad 1A\\The counterweight greatly reduces the input power (and energy) needed by the motor. \quad 1' % (sf(eta, 3), sf(Pin2), kW(Pin2)), '1A+1')],
    **figs(lift, cw=True, labs={'car': '1200 kg', 'cw': '1000 kg'}, vlab='2.0 m s$^{-1}$')))

# ES7 中：電動單車上斜路
Pin, m, v, sn, Fr, Pp = 320, 100, 4.0, 0.05, 15, 60
F = Fr + m * g * sn
Pu = F * v
eta = Pu / Pin
v2 = (Pu + Pp) / F
Q.append(sq(2, T,
    r'一部電動單車連騎單車者的總質量為 100 kg，在電動機推動下以 4.0 m s$^{-1}$ 的恆速率駛上一條斜路，斜路每前進 20 m（沿路面量度）上升 1.0 m。單車所受的阻力為 15 N，騎單車者不踩踏板。電動機的輸入功率為 320 W。' + G,
    r'An electric bicycle with its rider has a total mass of 100 kg. Driven by its motor, it travels up a road at a constant speed of 4.0 m s$^{-1}$; the road rises 1.0 m for every 20 m along the road. The resistive force is 15 N and the rider does not pedal. The input power to the motor is 320 W. ' + GE,
    [P(2, 3, r'求電動機的有用輸出功率。', r'Find the useful output power of the motor.',
       r'推動力 $=15+(100)(9.81)\left(\dfrac{1.0}{20}\right)=%s$ N \quad 1M\\$P=Fv=(%s)(4.0)=%s$ W \quad 1A' % (sf(F, 4), sf(F, 4), sf(Pu)),
       r'Driving force $=15+(100)(9.81)\left(\dfrac{1.0}{20}\right)=%s$ N \quad 1M\\$P=Fv=(%s)(4.0)=%s$ W \quad 1A' % (sf(F, 4), sf(F, 4), sf(Pu)), '1M+1A'),
     P(1, 1, r'求電動機的效率。', r'Find the efficiency of the motor.',
       r'效率 $=\dfrac{%s}{320}\times100\%%=%s$ \quad 1A' % (sf(Pu), pc(eta * 100)),
       r'Efficiency $=\dfrac{%s}{320}\times100\%%=%s$ \quad 1A' % (sf(Pu), pc(eta * 100)), '1A'),
     P(2, 2, r'若騎單車者同時踩踏板，提供 60 W 的有用輸出功率，而電動機的情況不變，求單車在這條斜路上的新恆速率。', r'If the rider also pedals, providing a useful output power of 60 W, with the motor unchanged, find the new constant speed of the bicycle on this road.',
       r'總有用功率 $=%s+60=%s$ W \quad 1M\\$v=\dfrac{%s}{%s}=%s$ m s$^{-1}$ \quad 1A' % (sf(Pu), sf(Pu + Pp), sf(Pu + Pp), sf(F, 4), sf(v2)),
       r'Total useful power $=%s+60=%s$ W \quad 1M\\$v=\dfrac{%s}{%s}=%s$ m s$^{-1}$ \quad 1A' % (sf(Pu), sf(Pu + Pp), sf(Pu + Pp), sf(F, 4), sf(v2)), '1M+1A')]))

# ES8 中：水車磨坊
r, h, Pu, ve = 150, 3.0, 2.2e3, 2.0
Pin = r * g * h
eta = Pu / Pin * 100
Pk = 0.5 * r * ve ** 2
Q.append(sq(2, T,
    r'一座舊式磨坊用水車推動石磨。每秒有 150 kg 的水由靜止的引水槽落下 3.0 m 到達水車，水車推動石磨的有用輸出功率為 2.2 kW。水離開水車時的速率為 2.0 m s$^{-1}$。' + G,
    r'An old mill uses a water wheel to drive a millstone. Each second 150 kg of water falls 3.0 m from a still channel onto the wheel, and the useful output power of the wheel driving the millstone is 2.2 kW. The water leaves the wheel at 2.0 m s$^{-1}$. ' + GE,
    [P(2, 2, r'求水每秒減少的重力勢能。', r'Find the loss in GPE of the water per second.',
       r'$P=\dfrac{m}{t}gh=(150)(9.81)(3.0)$ \quad 1M\\$=%s$ W \quad 1A' % sf(Pin),
       r'$P=\dfrac{m}{t}gh=(150)(9.81)(3.0)$ \quad 1M\\$=%s$ W \quad 1A' % sf(Pin), '1M+1A'),
     P(1, 1, r'求水車的效率。', r'Find the efficiency of the water wheel.',
       r'效率 $=\dfrac{2200}{%s}\times100\%%=%s$ \quad 1A' % (sf(Pin), pc(eta)),
       r'Efficiency $=\dfrac{2200}{%s}\times100\%%=%s$ \quad 1A' % (sf(Pin), pc(eta)), '1A'),
     P(2, 2, r'求水離開水車時每秒帶走的動能，並指出其餘浪費的能量主要變成甚麼。', r'Find the KE carried away per second by the water leaving the wheel, and state what most of the remaining wasted energy becomes.',
       r'$\frac{1}{2}(150)(2.0)^2=%s$ J \quad 1A\\其餘主要因摩擦（水車軸、水花）變成內能及聲能。 \quad 1' % sf(Pk),
       r'$\frac{1}{2}(150)(2.0)^2=%s$ J \quad 1A\\The rest mainly becomes internal energy and sound due to friction (axle, splashing). \quad 1' % sf(Pk), '1A+1')]))

# ES9 難：抽水蓄能計劃
mm, h, ep, eg = 1.0e9, 400, 0.85, 0.90
E = mm * g * h
Ein = E / ep
Eout = E * eg
eta = Eout / Ein * 100
Q.append(sq(3, T,
    r'在一個抽水蓄能計劃中，上水塘比下水塘高 400 m，如圖所示。晚上用電能推動水泵，把 $1.0\times10^{9}$ kg 的水由下水塘抽到上水塘；日間讓水流回下水塘，推動渦輪機發電。抽水的效率為 85%，發電的效率為 90%。' + G,
    r'In a pumped-storage scheme, the upper reservoir is 400 m above the lower reservoir, as shown. At night electrical energy drives pumps to raise $1.0\times10^{9}$ kg of water from the lower to the upper reservoir; in the daytime the water flows back down through turbines to generate electricity. The pumping efficiency is 85% and the generating efficiency is 90%. ' + GE,
    [P(2, 2, r'求這些水增加的重力勢能。', r'Find the gain in GPE of the water.',
       r'$mgh=(1.0\times10^{9})(9.81)(400)$ \quad 1M\\$=%s$ J \quad 1A' % sci(E),
       r'$mgh=(1.0\times10^{9})(9.81)(400)$ \quad 1M\\$=%s$ J \quad 1A' % sci(E), '1M+1A'),
     P(2, 2, r'求抽水所需的電能。', r'Find the electrical energy used for pumping.',
       r'$E_\text{in}=\dfrac{%s}{0.85}$ \quad 1M\\$=%s$ J \quad 1A' % (sci(E), sci(Ein)),
       r'$E_\text{in}=\dfrac{%s}{0.85}$ \quad 1M\\$=%s$ J \quad 1A' % (sci(E), sci(Ein)), '1M+1A'),
     P(2, 2, r'求日間可產生的電能，以及整個計劃的整體效率。', r'Find the electrical energy generated in the daytime and the overall efficiency of the scheme.',
       r'$E_\text{out}=0.90\times%s=%s$ J \quad 1A\\整體效率 $=0.85\times0.90=%s$ \quad 1A' % (sci(E), sci(Eout), pc(eta)),
       r'$E_\text{out}=0.90\times%s=%s$ J \quad 1A\\Overall efficiency $=0.85\times0.90=%s$ \quad 1A' % (sci(E), sci(Eout), pc(eta)), '1A+1A'),
     P(2, 2, r'整個計劃會損失能量，但仍有發電公司使用。提出一個原因。', r'The scheme loses energy overall, yet power companies still use it. Suggest one reason.',
       r'晚上用電需求低，可把多餘的電能以重力勢能儲存， \quad 1\\日間用電高峰時迅速放水發電，應付需求。 \quad 1',
       r'At night demand is low, so surplus electrical energy can be stored as GPE; \quad 1\\during daytime peak demand the water can be released quickly to generate electricity. \quad 1', '1+1')],
    **figs(lambda L: pumpstore(L, '400 m'))))

# ES10 易：水力發電能量轉換
eta, Ein = 0.88, 50
Eo = eta * Ein
Q.append(sq(1, T,
    r'在一座水力發電站，水由水塘經水管流下，推動渦輪機，渦輪機再帶動發電機。',
    r'In a hydroelectric power station, water flows from the reservoir down a pipe and turns a turbine, which drives a generator.',
    [P(2, 2, r'寫出水由水塘流到水管底部時，以及水推動渦輪機時的主要能量轉換。', r'State the main energy conversion (i) as the water flows from the reservoir to the bottom of the pipe and (ii) as the water turns the turbine.',
       r'重力勢能 → 水的動能 \quad 1\\水的動能 → 渦輪機的動能 \quad 1',
       r'GPE → KE of water \quad 1\\KE of water → KE of turbine \quad 1', '1+1'),
     P(2, 2, r'發電站的整體效率為 88%。若水每秒減少 50 MJ 的重力勢能，求發電站每秒輸出的電能，以及每秒浪費的能量。', r'The overall efficiency of the station is 88%. If the water loses 50 MJ of GPE each second, find the electrical energy output per second and the energy wasted per second.',
       r'電能 $=0.88\times50=%s$ MJ \quad 1A\\浪費 $=50-%s=%s$ MJ \quad 1A' % (sf(Eo), sf(Eo), sf(Ein - Eo, 2)),
       r'Electrical energy $=0.88\times50=%s$ MJ \quad 1A\\Wasted $=50-%s=%s$ MJ \quad 1A' % (sf(Eo), sf(Eo), sf(Ein - Eo, 2)), '1A+1A')]))

# ---------------- eff S ----------------
Q.append(s(1, T, 2, 3,
    r'一部電動絞車獲得 500 J 的輸入能量，把一件貨物吊高，貨物增加了 350 J 的重力勢能。求絞車的效率及浪費的能量。',
    r'An electric winch receives 500 J of energy input and lifts a load, which gains 350 J of GPE. Find the efficiency of the winch and the energy wasted.',
    r'效率 $=\dfrac{350}{500}\times100\%=70\%$ \quad 1A\\浪費的能量 $=500-350=150$ J \quad 1A',
    r'Efficiency $=\dfrac{350}{500}\times100\%=70\%$ \quad 1A\\Energy wasted $=500-350=150$ J \quad 1A'))

eta, m, h = 0.55, 650, 12
Ein = m * g * h / eta
Q.append(s(1, T, 2, 3,
    r'一部效率為 55% 的升降機把總質量 650 kg 的升降機廂以恆速率升高 12 m。求升降機所需的輸入能量。' + G,
    r'A lift of efficiency 55% raises its car of total mass 650 kg through 12 m at constant speed. Find the energy input needed by the lift. ' + GE,
    r'有用輸出 $=(650)(9.81)(12)=%s$ J \quad 1M\\輸入 $=\dfrac{%s}{0.55}=%s$ J \quad 1A' % (sf(m * g * h), sf(m * g * h), sci(Ein)),
    r'Useful output $=(650)(9.81)(12)=%s$ J \quad 1M\\Input $=\dfrac{%s}{0.55}=%s$ J \quad 1A' % (sf(m * g * h), sf(m * g * h), sci(Ein))))

r, h, Po = 800, 40, 270e3
eta = Po / (r * g * h) * 100
Q.append(s(2, T, 2, 3,
    r'一座小型水力發電站每秒有 800 kg 的水流下 40 m 的豎直高度，電功率輸出為 270 kW。求發電站的效率。' + G,
    r'In a small hydroelectric power station, 800 kg of water falls through a vertical height of 40 m each second and the electrical power output is 270 kW. Find the efficiency of the station. ' + GE,
    r'輸入功率 $=(800)(9.81)(40)=%s$ W \quad 1M\\效率 $=\dfrac{270\,000}{%s}\times100\%%=%s$ \quad 1A' % (sf(r * g * h), sf(r * g * h), pc(eta)),
    r'Input power $=(800)(9.81)(40)=%s$ W \quad 1M\\Efficiency $=\dfrac{270\,000}{%s}\times100\%%=%s$ \quad 1A' % (sf(r * g * h), sf(r * g * h), pc(eta))))

Pin, eta, v = 400, 0.75, 5.0
F = eta * Pin / v
Q.append(s(2, T, 2, 3,
    r'一部電動滑板車的電動機輸入功率為 400 W，效率為 75%。滑板車在水平路上以 5.0 m s$^{-1}$ 的恆速率行駛。求滑板車所受的總阻力。',
    r'The motor of an electric scooter has an input power of 400 W and an efficiency of 75%. The scooter travels at a constant speed of 5.0 m s$^{-1}$ on a level road. Find the total resistive force on the scooter.',
    r'有用輸出功率 $=0.75\times400=300$ W \quad 1M\\阻力 $=\dfrac{300}{5.0}=%s$ N \quad 1A' % sf(F, 2),
    r'Useful output power $=0.75\times400=300$ W \quad 1M\\Resistance $=\dfrac{300}{5.0}=%s$ N \quad 1A' % sf(F, 2)))

eta, m, h = 0.24, 70, 300
Ein = m * g * h / eta
Q.append(s(2, T, 2, 3,
    r'一名單車手連單車的總質量為 70 kg，騎上一座山時豎直上升了 300 m。他的肌肉把食物能量轉為有用功的效率為 24%。不計阻力，求他在上山期間消耗的食物能量。' + G,
    r'A cyclist with a total mass (including the bicycle) of 70 kg rides up a mountain, rising 300 m vertically. His muscles convert food energy into useful work with an efficiency of 24%. Neglecting resistance, find the food energy he uses in the climb. ' + GE,
    r'有用功 $=(70)(9.81)(300)=%s$ J \quad 1M\\食物能量 $=\dfrac{%s}{0.24}=%s$ J \quad 1A' % (sf(m * g * h), sf(m * g * h), sci(Ein)),
    r'Useful work $=(70)(9.81)(300)=%s$ J \quad 1M\\Food energy $=\dfrac{%s}{0.24}=%s$ J \quad 1A' % (sf(m * g * h), sf(m * g * h), sci(Ein))))

eta, Pin, h = 0.65, 2.0e3, 15
mm = eta * Pin * 60 / (g * h)
Q.append(s(3, T, 3, 4,
    r'一部效率為 65% 的水泵輸入功率為 2.0 kW，把水抽高 15 m（水的速率改變可忽略）。求水泵每分鐘可抽起多少千克的水。' + G,
    r'A water pump of efficiency 65% has an input power of 2.0 kW and raises water through 15 m (the change in speed of the water is negligible). Find the mass of water the pump can raise per minute. ' + GE,
    r'有用輸出功率 $=0.65\times2000=1300$ W \quad 1M\\每分鐘有用能量 $=1300\times60=78\,000$ J \quad 1M\\$m=\dfrac{78\,000}{(9.81)(15)}=%s$ kg \quad 1A' % sf(mm),
    r'Useful output power $=0.65\times2000=1300$ W \quad 1M\\Useful energy per minute $=1300\times60=78\,000$ J \quad 1M\\$m=\dfrac{78\,000}{(9.81)(15)}=%s$ kg \quad 1A' % sf(mm)))


# ---------------- 自我檢查 ----------------
def _selfcheck():
    for opts, cor, let in CHECK:
        assert opts['ABCD'.index(let)] == cor, (opts, cor, let)
        assert len(set(opts)) == 4, opts
    from collections import Counter
    kinds = Counter((q['topic'], q['kind']) for q in Q)
    want = {('cons', 'MC'): 17, ('cons', 'SQ'): 10, ('cons', 'S'): 7,
            ('power', 'MC'): 17, ('power', 'SQ'): 10, ('power', 'S'): 7,
            ('eff', 'MC'): 16, ('eff', 'SQ'): 10, ('eff', 'S'): 6}
    assert dict(kinds) == want, kinds
    for q in Q:
        if q['kind'] == 'MC':
            for k in ('opts', 'opts_zh', 'opts_en'):
                if k in q:
                    assert len(set(q[k])) == 4, q[k]
        if q['kind'] == 'SQ':
            assert 2 <= len(q['parts']) <= 4 and 2 <= sum(p['marks'] for p in q['parts']) <= 8, q['zh'][:30]
        if q['kind'] == 'S':
            assert 2 <= q['marks'] <= 3
    d = Counter(q['diff'] for q in Q)
    n = len(Q)
    assert n == 100
    assert 0.25 <= d[1] / n <= 0.35 and 0.45 <= d[2] / n <= 0.55 and 0.15 <= d[3] / n <= 0.25, d
    a = Counter(q['answer'] for q in Q if q['kind'] == 'MC')
    assert min(a.values()) >= 10, a
    return d, a


# ---------------- 文字修正（審題 B6x3）：數學模式內 % 要寫 \%；單位 kW 放在 $ 外；%% 改 % ----------------
import re as _re


def _texfix(o):
    if isinstance(o, str):
        if 'tikzpicture' in o:
            return o
        o = o.replace('%%', '%')
        o = _re.sub(r'(?<![\\%])%\$', r'\\%$', o)
        o = _re.sub(r'(\d) kW\$', r'\1$ kW', o)
        return o
    if isinstance(o, list):
        return [_texfix(x) for x in o]
    if isinstance(o, dict):
        return {k: (v if k.startswith('opts') else _texfix(v)) for k, v in o.items()}
    return o


Q = [_texfix(q) for q in Q]


_RES = _selfcheck()
if __name__ == '__main__':
    print(_RES)
