# B10 新題（批次 B10-b4）：同步衞星（geo）及衞星運動（sat）
import math
from decimal import Decimal, ROUND_HALF_UP

TOPICS = {
    'geo': {'zh': '同步衛星', 'en': 'Geostationary satellites'},
    'sat': {'zh': '衛星運動', 'en': 'Satellite motion'},
}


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


def sci(x, n=3):
    """科學記數 a\\times10^{b}（不含 $），四捨五入。"""
    x = float('%.12g' % x)
    e = math.floor(math.log10(abs(x)))
    m = Decimal(repr(x / 10 ** e)).quantize(Decimal(1).scaleb(-(n - 1)), rounding=ROUND_HALF_UP)
    if abs(m) >= 10:
        e += 1
        m = Decimal(repr(x / 10 ** e)).quantize(Decimal(1).scaleb(-(n - 1)), rounding=ROUND_HALF_UP)
    return r'%s\times10^{%d}' % (m, e)


def S(x, n=3):
    return '$%s$' % sci(x, n)


# ---------------- 常數 ----------------
G, ME, RE = 6.67e-11, 5.97e24, 6.37e6
GM = G * ME
DAY = 24 * 3600
PI = math.pi
RG = (GM * DAY ** 2 / (4 * PI ** 2)) ** (1 / 3)   # 4.22e7
WG = 2 * PI / DAY

GZ = r'（已知：$G=6.67\times10^{-11}$ N m$^{2}$ kg$^{-2}$；地球質量 $=5.97\times10^{24}$ kg；地球半徑 $=6.37\times10^{6}$ m）'
GE = r' (Given: $G=6.67\times10^{-11}$ N m$^{2}$ kg$^{-2}$; mass of the Earth $=5.97\times10^{24}$ kg; radius of the Earth $=6.37\times10^{6}$ m)'
GZ2 = r'（已知：$G=6.67\times10^{-11}$ N m$^{2}$ kg$^{-2}$；地球質量 $=5.97\times10^{24}$ kg）'
GE2 = r' (Given: $G=6.67\times10^{-11}$ N m$^{2}$ kg$^{-2}$; mass of the Earth $=5.97\times10^{24}$ kg)'
GZ3 = r'（已知：$G=6.67\times10^{-11}$ N m$^{2}$ kg$^{-2}$）'
GE3 = r' (Given: $G=6.67\times10^{-11}$ N m$^{2}$ kg$^{-2}$)'

# ---------------- 圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round]'
END = r'\end{tikzpicture}'
AR = r'-{Stealth[length=2.2mm]}'
LAB = {
    'zh': {'earth': '地球', 'eq': '赤道', 'N': '北', 'S': '南', 'hk': '香港', 'axis': '自轉軸',
           'top': '從北極上空俯視（不按比例）', 'side': '側視（不按比例）', 'rot': '地球自轉方向'},
    'en': {'earth': 'Earth', 'eq': 'equator', 'N': 'N', 'S': 'S', 'hk': 'Hong Kong', 'axis': 'axis',
           'top': 'viewed from above the North Pole (not to scale)', 'side': 'side view (not to scale)',
           'rot': 'rotation of the Earth'},
}


def sat_mark(x, y):
    """衞星符號：小方塊加兩塊太陽能板。"""
    return r'\fill (%.3f,%.3f) rectangle (%.3f,%.3f);' % (x - 0.08, y - 0.08, x + 0.08, y + 0.08)


def earth_top(L, ro=2.4, sats=(), ground=(), rot=True, vel=(), O=True, radial=None, cap=True, orbit=True, extra=''):
    """從北極上空俯視。sats=[(角度, 標籤, 標籤位置)]；ground=[(角度, 標籤)] 在赤道地面；vel=[(角度, 方向±1)] 速度箭咀。"""
    t = LAB[L]
    b = PIC + r'\fill[gray!15] (0,0) circle (1.0); \draw[thick] (0,0) circle (1.0);'
    if O:
        b += r'\fill (0,0) circle (1.5pt); \node[below left,inner sep=2pt] at (0,0) {O};'
    if rot:
        b += r'\draw[%s] (60:0.62) arc (60:150:0.62);' % AR
    if orbit:
        b += r'\draw[dashed] (0,0) circle (%.2f);' % ro
    if radial is not None:
        b += r'\draw (0,0) -- (%.1f:%.2f);' % (radial, ro)
    for ang, lab, pos in sats:
        x, y = ro * math.cos(math.radians(ang)), ro * math.sin(math.radians(ang))
        b += sat_mark(x, y) + r'\node[%s,inner sep=4pt] at (%.3f,%.3f) {%s};' % (pos, x, y, lab)
    for ang, lab in ground:
        x, y = math.cos(math.radians(ang)), math.sin(math.radians(ang))
        b += r'\fill (%.3f,%.3f) circle (1.8pt);' % (x, y)
        b += r'\node[inner sep=1pt] at (%.3f,%.3f) {%s};' % (1.25 * math.cos(math.radians(ang - 11)), 1.25 * math.sin(math.radians(ang - 11)), lab)
    for ang, sgn in vel:
        a = math.radians(ang)
        x, y = ro * math.cos(a), ro * math.sin(a)
        b += r'\draw[thick,%s] (%.3f,%.3f) -- ++(%.3f,%.3f);' % (AR, x, y, -0.9 * sgn * math.sin(a), 0.9 * sgn * math.cos(a))
    b += extra
    if cap:
        if rot:
            extra2 = {'zh': '地球上的箭咀表示地球自轉方向', 'en': 'arrow on the Earth: direction of the Earth’s rotation'}[L]
            b += r'\node[font=\footnotesize,align=center] at (0,%.2f) {%s\\%s};' % (-ro - 0.7, t['top'], extra2)
        else:
            b += r'\node[font=\footnotesize] at (0,%.2f) {%s};' % (-ro - 0.5, t['top'])
    return b + END


def orbits_side(L):
    """四條軌道（側視）：A 赤道面；B 極地；C 傾斜；D 平行於赤道但不經地心。"""
    t = LAB[L]
    b = PIC + r'\fill[gray!15] (0,0) circle (1.0); \draw[thick] (0,0) circle (1.0);'
    b += r'\draw[dashed] (0,-1.25) -- (0,1.25);'
    b += r'\draw[gray] (0,0) ellipse (1.0 and 0.18);'
    b += r'\draw[thick] (0,0) ellipse (2.6 and 0.5); \node[right] at (2.6,0) {A};'
    b += r'\draw[thick] (0,0) ellipse (0.5 and 2.3); \node[above] at (0,2.3) {B};'
    b += r'\draw[thick,rotate=35] (0,0) ellipse (2.2 and 0.42); \node[right] at (%.3f,%.3f) {C};' % (2.2 * math.cos(math.radians(35)), 2.2 * math.sin(math.radians(35)))
    b += r'\draw[thick] (0,1.45) ellipse (1.55 and 0.3); \node[left] at (-1.55,1.45) {D};'
    b += r'\node[font=\footnotesize] at (0,-2.75) {%s};' % t['side']
    return b + END


def coverage(L, d=3.4):
    """同步衞星 S 覆蓋範圍：由 S 至地球的兩條切線。"""
    th = math.acos(1 / d)
    t1 = (math.cos(th), math.sin(th))
    b = PIC + r'\fill[gray!15] (0,0) circle (1.0); \draw[thick] (0,0) circle (1.0);'
    b += r'\fill (0,0) circle (1.5pt); \node[left,inner sep=3pt] at (0,0) {O};'
    b += sat_mark(d, 0) + r'\node[right,inner sep=6pt] at (%.2f,0) {S};' % d
    b += r'\draw (0,0) -- (%.2f,0);' % d
    b += r'\draw (%.3f,%.3f) -- (%.2f,0) -- (%.3f,%.3f);' % (t1[0], t1[1], d, t1[0], -t1[1])
    b += r'\draw (0,0) -- (%.3f,%.3f) (0,0) -- (%.3f,%.3f);' % (t1[0], t1[1], t1[0], -t1[1])
    b += r'\fill (%.3f,%.3f) circle (1.5pt) node[above left,inner sep=2pt] {P};' % t1
    b += r'\fill (%.3f,%.3f) circle (1.5pt) node[below left,inner sep=2pt] {Q};' % (t1[0], -t1[1])
    b += r'\draw (0.35,0) arc (0:%.1f:0.35); \node at (%.1f:0.55) {$\theta$};' % (math.degrees(th), math.degrees(th) / 2)
    b += r'\node[left,inner sep=2pt] at (%.3f,%.3f) {$R$};' % (t1[0] / 2, t1[1] / 2 + 0.05)
    b += r'\node[below,inner sep=3pt] at (%.2f,0) {$r$};' % (d * 0.62)
    # 直角號
    ux, uy = t1
    vx, vy = d - t1[0], -t1[1]
    n = math.hypot(vx, vy)
    vx, vy = vx / n * 0.15, vy / n * 0.15
    b += r'\draw (%.3f,%.3f) -- (%.3f,%.3f) -- (%.3f,%.3f);' % (ux * 0.85, uy * 0.85, ux * 0.85 + vx, uy * 0.85 + vy, ux + vx, uy + vy)
    b += r'\node[font=\footnotesize] at (1.4,-1.75) {%s};' % LAB[L]['top']
    return b + END


def hk_dish(L):
    """側視：香港（北緯約 22°）的碟形天線指向赤道上空的同步衞星。"""
    t = LAB[L]
    nlab, slab = {'zh': ('北', '南'), 'en': ('north', 'south')}[L]
    Rr, lat, d = 1.2, 22, 4.6
    hx, hy = Rr * math.cos(math.radians(lat)), Rr * math.sin(math.radians(lat))
    b = PIC + r'\fill[gray!15] (0,0) circle (%.2f); \draw[thick] (0,0) circle (%.2f);' % (Rr, Rr)
    b += r'\draw[dashed] (0,-1.55) -- (0,1.55); \node[above] at (0,1.55) {%s};' % nlab
    b += r'\node[below] at (0,-1.55) {%s};' % slab
    b += r'\draw[dashed] (-1.6,0) -- (%.2f,0); \node[left,font=\footnotesize] at (-1.6,0) {%s};' % (d, t['eq'])
    b += r'\fill (%.3f,%.3f) circle (1.8pt); \node[above right,inner sep=2pt] at (%.3f,%.3f) {%s};' % (hx, hy, hx, hy, t['hk'])
    b += r'\draw (%.3f,%.3f) -- (%.2f,0);' % (hx, hy, d)
    b += sat_mark(d, 0) + r'\node[above,inner sep=6pt] at (%.2f,0) {S};' % d
    b += r'\fill (0,0) circle (1.4pt); \node[below left,inner sep=2pt] at (0,0) {O};'
    b += r'\node[font=\footnotesize] at (1.6,-2.4) {%s};' % t['side']
    return b + END


def table(rows, cw=1.9, hw=2.6, rh=0.62):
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


def graph(xlab, ylab, xmax, ymax, nx, ny, pts, xt, yt, line=None):
    """方格紙線圖：方格為正方形（每格 0.5 單位）。xt、yt 為刻度標籤列表（每格一個）。"""
    s = 0.5
    W, H = nx * s, ny * s
    b = PIC + r'\draw[gray!40,step=%.2f] (0,0) grid (%.2f,%.2f);' % (s, W, H)
    b += r'\draw[thick,%s] (0,0) -- (%.2f,0); \draw[thick,%s] (0,0) -- (0,%.2f);' % (AR, W + 0.4, AR, H + 0.4)
    b += r'\node[right] at (%.2f,0) {%s}; \node[above] at (0,%.2f) {%s};' % (W + 0.4, xlab, H + 0.4, ylab)
    for i, v in xt:
        b += r'\node[below,font=\footnotesize] at (%.2f,0) {%s};' % (i * s, v)
    for i, v in yt:
        b += r'\node[left,font=\footnotesize] at (0,%.2f) {%s};' % (i * s, v)
    for x, y in pts:
        X, Y = x / xmax * W, y / ymax * H
        b += r'\draw (%.3f,%.3f) -- ++(0.1,0.1) (%.3f,%.3f) -- ++(0.1,-0.1) (%.3f,%.3f) -- ++(-0.1,0.1) (%.3f,%.3f) -- ++(-0.1,-0.1);' % ((X, Y) * 4)
    if line:
        (x1, y1), (x2, y2) = line
        b += r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (x1 / xmax * W, y1 / ymax * H, x2 / xmax * W, y2 / ymax * H)
    return b + END


def figs(fn, *a, **k):
    return {'fig_zh': fn('zh', *a, **k), 'fig_en': fn('en', *a, **k)}


# ---------------- 題目 helper ----------------
CHECK = []
Q = []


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
    Q.append(d)


def st(n):
    m = {'1': ('只有 (1)', '(1) only'), '2': ('只有 (2)', '(2) only'), '3': ('只有 (3)', '(3) only'),
         '12': ('只有 (1) 和 (2)', '(1) and (2) only'), '13': ('只有 (1) 和 (3)', '(1) and (3) only'),
         '23': ('只有 (2) 和 (3)', '(2) and (3) only'), '123': ('(1)、(2) 和 (3)', '(1), (2) and (3)')}
    return m[n]


def sq(T, diff, zh, en, parts, **kw):
    d = {'kind': 'SQ', 'diff': diff, 'topic': T, 'zh': zh, 'en': en, 'parts': parts}
    d.update(kw)
    Q.append(d)


def P(marks, lines, zh, en, ms_zh, ms_en, mark):
    return {'marks': marks, 'lines': lines, 'zh': zh, 'en': en, 'ms_zh': ms_zh, 'ms_en': ms_en, 'mark': mark}


def s(T, diff, marks, lines, zh, en, ans_zh, ans_en, **kw):
    d = {'kind': 'S', 'diff': diff, 'topic': T, 'marks': marks, 'lines': lines, 'zh': zh, 'en': en,
         'ans_zh': ans_zh, 'ans_en': ans_en}
    d.update(kw)
    Q.append(d)


def U(x, unit, n=3):
    return '%s %s' % (S(x, n), unit)


# =====================================================================
# MC：同步衞星（33 題）
# =====================================================================
g = 'geo'

# G1 易：運行方向（俯視圖）
mc(g, 1,
   r'下圖從北極上空俯視地球，箭咀表示地球自轉的方向。一顆同步衞星在虛線所示的圓形軌道上運行。以下哪一項正確描述該衞星的運動？',
   r'The figure shows the Earth viewed from above the North Pole. The arrow shows the direction of rotation of the Earth. A geostationary satellite moves along the circular orbit shown dotted. Which of the following correctly describes the motion of the satellite?',
   ('沿逆時針方向運行，周期為 24 小時', 'It moves anticlockwise with a period of 24 hours'),
   [('沿順時針方向運行，周期為 24 小時', 'It moves clockwise with a period of 24 hours'),
    ('沿逆時針方向運行，周期為 12 小時', 'It moves anticlockwise with a period of 12 hours'),
    ('沿順時針方向運行，周期為 12 小時', 'It moves clockwise with a period of 12 hours')], 'B',
   r'同步衞星與地球自轉方向相同（圖中為逆時針，即由西向東），周期等於地球自轉周期 24 小時，才可一直停留在赤道上同一點的上空。順時針運行的衞星會相對地面移動；12 小時的周期不等於地球自轉周期。',
   r'A geostationary satellite moves in the same direction as the Earth rotates (anticlockwise in the figure, i.e. from west to east) with a period equal to the Earth’s rotation period, 24 hours, so that it stays above the same point on the equator. A clockwise orbit would move relative to the ground; a 12-hour period does not match the Earth’s rotation.',
   **figs(earth_top, sats=[(40, 'S', 'above right')]))

# G2 易：哪條軌道可以是同步軌道（側視）
mc(g, 1,
   r'下圖（側視）顯示四條繞地球的圓形軌道 A、B、C 和 D。A 在赤道平面上；B 經過南北兩極；C 與赤道平面成一角度；D 與赤道平面平行，但在北半球上空，圓心不在地心。圖中虛線為地球的自轉軸，地球上的灰色橢圓為赤道。哪一條軌道可以是同步衞星的軌道？',
   r'The figure (side view) shows four circular orbits A, B, C and D around the Earth. A lies in the equatorial plane; B passes over the North and South Poles; C is inclined to the equatorial plane; D is parallel to the equatorial plane but lies above the northern hemisphere, with its centre not at the Earth’s centre. The dashed line is the Earth’s axis of rotation and the grey ellipse on the Earth is the equator. Which orbit could be the orbit of a geostationary satellite?',
   'A', ['B', 'C', 'D'], 'A',
   r'同步衞星須一直停留在地面同一點上空，所以要在赤道平面上運行，即 A。B、C 上的衞星會在南北方向來回移動。D 不可能是任何衞星的軌道：引力指向地心，圓形軌道的圓心必須在地心。',
   r'A geostationary satellite must stay above the same point on the ground, so its orbit must lie in the equatorial plane, i.e. A. Satellites in B or C would move north and south relative to the ground. D is impossible for any satellite: gravity points towards the Earth’s centre, so the centre of a circular orbit must be at the Earth’s centre.',
   **figs(orbits_side))

# G3 易：從香港看同步衞星
mc(g, 1,
   r'香港位於北半球（北緯約 $22^{\circ}$）。一名在香港的觀察者看一顆同步衞星，他會看見衞星',
   r'Hong Kong is in the northern hemisphere (latitude about $22^{\circ}$ N). An observer in Hong Kong looks at a geostationary satellite. He would see the satellite',
   ('一直停留在南面天空的同一位置。', 'stay at the same position in the southern sky.'),
   [('一直停留在頭頂正上方。', 'stay directly overhead.'),
    ('一直停留在北面天空的同一位置。', 'stay at the same position in the northern sky.'),
    ('每 24 小時由東至西橫過天空一次。', 'move across the sky from east to west once every 24 hours.')], 'C',
   r'同步衞星在赤道正上空運行，相對地面靜止。香港在赤道以北，所以要向南望才看到衞星，而且衞星位置不變。它不會在香港頭頂正上方（不在赤道上空），也不會在北面天空。',
   r'A geostationary satellite is directly above the equator and is stationary relative to the ground. Hong Kong is north of the equator, so the observer must look south to see it, and its position does not change. It cannot be directly overhead (Hong Kong is not on the equator) nor in the northern sky.')

# G4 易：用途
mc(g, 1,
   r'以下哪些是同步衞星的合適用途？\\(1) 轉播電視訊號給裝有固定碟形天線的家庭\\(2) 持續觀測同一地區的天氣變化\\(3) 每天拍攝南北兩極不同位置的近距離照片',
   r'Which of the following are suitable uses of geostationary satellites?\\(1) relaying TV signals to homes with fixed satellite dishes\\(2) monitoring the weather of the same region continuously\\(3) taking close-up photographs of different parts of the North and South Poles every day',
   st('12'), [st('1'), st('13'), st('123')], 'D',
   r'同步衞星相對地面靜止，固定天線可一直對準它；它也可長時間觀測同一地區，所以 (1)(2) 正確。它在赤道上空約 $3.6\times10^{7}$ m 處，離兩極很遠，而且不會移到兩極上空，所以 (3) 錯（這是極地軌道衞星的工作）。',
   r'A geostationary satellite is stationary relative to the ground, so fixed dishes can always point at it, and it can watch the same region all the time: (1) and (2) are correct. It stays about $3.6\times10^{7}$ m above the equator, far from the poles, and never passes over them, so (3) is wrong (that is a job for polar-orbit satellites).')

# G5 易：角速度比較
mc(g, 1,
   r'物體 X 靜止在赤道的地面上，物體 Y 靜止在香港的地面上，Z 是一顆同步衞星。以下哪些陳述是正確的？\\(1) X 和 Z 的角速度相同。\\(2) Y 和 Z 的角速度相同。\\(3) X 和 Z 的速率相同。',
   r'Object X is at rest on the ground at the equator, object Y is at rest on the ground in Hong Kong and Z is a geostationary satellite. Which of the following statements are correct?\\(1) X and Z have the same angular velocity.\\(2) Y and Z have the same angular velocity.\\(3) X and Z have the same speed.',
   st('12'), [st('1'), st('3'), st('123')], 'A',
   r'X、Y 隨地球自轉，Z 與地球自轉同步，三者每 24 小時都轉一周，角速度相同，所以 (1)(2) 正確。$v=\omega r$，Z 的轉動半徑遠大於 X 的，所以 Z 的速率較大，(3) 錯。',
   r'X and Y rotate with the Earth and Z keeps pace with the Earth’s rotation; all three turn once every 24 hours, so they have the same angular velocity: (1) and (2) are correct. Since $v=\omega r$ and Z’s radius is much larger than X’s, Z moves faster, so (3) is wrong.')

# G6 中：由 g 和 R 求同步軌道高度（不給 G、M）
g0 = 9.81
r6 = (g0 * RE ** 2 * DAY ** 2 / (4 * PI ** 2)) ** (1 / 3)
h6 = r6 - RE
w6b = r6                      # 給 r 而非 h
w6c = (g0 * RE ** 2 * 24 ** 2 / (4 * PI ** 2)) ** (1 / 3)   # T 用小時
w6d = (g0 * RE ** 2 * DAY ** 2 / (2 * PI) ** 1) ** (1 / 3) - RE  # 4π² 寫成 2π
mc(g, 3,
   r'地球表面的重力加速度為 9.81 m s$^{-2}$，地球半徑為 $6.37\times10^{6}$ m。不使用 $G$ 及地球質量的數值，估算同步衞星離地面的高度。',
   r'The acceleration due to gravity at the Earth’s surface is 9.81 m s$^{-2}$ and the radius of the Earth is $6.37\times10^{6}$ m. Without using the values of $G$ and the mass of the Earth, estimate the height of a geostationary satellite above the ground.',
   U(h6, 'm'), [U(w6b, 'm'), U(w6c, 'm'), U(w6d, 'm')], 'C',
   r'地面上 $mg=\dfrac{GMm}{R^2}$，所以 $GM=gR^2$。$\dfrac{GMm}{r^2}=mr\left(\dfrac{2\pi}{T}\right)^2$ 得 $r^3=\dfrac{gR^2T^2}{4\pi^2}$，$T=86\,400$ s，$r=%s$ m，高度 $h=r-R=%s$ m。A：沒有減去地球半徑；B：$T$ 用了小時；D：把 $4\pi^2$ 寫成 $2\pi$。' % (sci(r6), sci(h6)),
   r'At the surface $mg=\dfrac{GMm}{R^2}$, so $GM=gR^2$. From $\dfrac{GMm}{r^2}=mr\left(\dfrac{2\pi}{T}\right)^2$, $r^3=\dfrac{gR^2T^2}{4\pi^2}$ with $T=86\,400$ s, giving $r=%s$ m and $h=r-R=%s$ m. A: the Earth’s radius is not subtracted; B: $T$ taken in hours; D: $4\pi^2$ replaced by $2\pi$.' % (sci(r6), sci(h6)))

# G7 易：km 單位求高度
mc(g, 1,
   r'一顆同步衞星與地心相距 42 200 km，地球半徑為 6370 km。衞星離地面多高？',
   r'A geostationary satellite is 42 200 km from the centre of the Earth. The radius of the Earth is 6370 km. How high is the satellite above the ground?',
   '35 800 km', ['42 200 km', '48 600 km', '29 500 km'], 'D',
   r'$h=r-R=42\,200-6370=35\,830\approx35\,800$ km。A：把 $r$ 當作高度；B：錯把兩者相加；C：減去了兩倍地球半徑（誤以為要減直徑）。',
   r'$h=r-R=42\,200-6370=35\,830\approx35\,800$ km. A: $r$ taken as the height; B: the two values added; C: twice the radius (the diameter) subtracted.')
assert sf(42200 - 6370, 3) == '35800' and sf(42200 - 2 * 6370, 3) == '29500' and sf(42200 + 6370, 3) == '48600'

# G8 中：由高度求速率（陷阱：用 h）
h8 = 3.58e7
r8 = h8 + RE
v8 = 2 * PI * r8 / DAY
mc(g, 2,
   r'一顆同步衞星在離地面 $3.58\times10^{7}$ m 的高空運行。衞星的速率是多少？（地球半徑 $=6.37\times10^{6}$ m）',
   r'A geostationary satellite moves at a height of $3.58\times10^{7}$ m above the ground. What is the speed of the satellite? (Radius of the Earth $=6.37\times10^{6}$ m)',
   U(v8, 'm s$^{-1}$'), [U(2 * PI * h8 / DAY, 'm s$^{-1}$'), U(PI * r8 / DAY, 'm s$^{-1}$'), U(2 * PI * r8 / 3600, 'm s$^{-1}$')], 'B',
   r'$r=3.58\times10^{7}+6.37\times10^{6}=%s$ m，$v=\dfrac{2\pi r}{T}=\dfrac{2\pi(%s)}{86\,400}=%s$ m s$^{-1}$。A：用了高度作半徑；C：用 $\pi r$ 作一周的距離；D：$T$ 誤用 3600 s。' % (sci(r8), sci(r8), sci(v8)),
   r'$r=3.58\times10^{7}+6.37\times10^{6}=%s$ m, $v=\dfrac{2\pi r}{T}=\dfrac{2\pi(%s)}{86\,400}=%s$ m s$^{-1}$. A: the height is used as the radius; C: $\pi r$ used as the distance of one revolution; D: $T$ wrongly taken as 3600 s.' % (sci(r8), sci(r8), sci(v8)))

# G9 中：同步衞星與赤道上一點的速率比
rr = 4.22e7 / RE
mc(g, 2,
   r'同步衞星 S 的軌道半徑為 $4.22\times10^{7}$ m。P 是 S 正下方赤道上的一點。地球半徑為 $6.37\times10^{6}$ m。S 的速率是 P 的速率的多少倍？',
   r'A geostationary satellite S has an orbital radius of $4.22\times10^{7}$ m. P is the point on the equator directly below S. The radius of the Earth is $6.37\times10^{6}$ m. How many times is the speed of S compared to that of P?',
   sf(rr, 3), ['1', sf(rr ** 0.5, 3), sf(rr ** 2, 3)], 'C',
   r'S 與 P 的角速度相同，$v=\omega r$，所以 $\dfrac{v_S}{v_P}=\dfrac{r}{R}=\dfrac{4.22\times10^{7}}{6.37\times10^{6}}=%s$。A：誤以為兩者相對靜止便速率相同；B：誤用 $v\propto\sqrt{r}$；D：誤用 $v\propto r^2$。' % sf(rr),
   r'S and P have the same angular velocity and $v=\omega r$, so $\dfrac{v_S}{v_P}=\dfrac{r}{R}=\dfrac{4.22\times10^{7}}{6.37\times10^{6}}=%s$. A: being at rest relative to each other does not mean equal speeds; B: wrongly uses $v\propto\sqrt{r}$; D: wrongly uses $v\propto r^2$.' % sf(rr))

# G10 中：同步軌道上的引力場強度（以 g 及半徑比）
g10 = 9.81 * (RE / 4.22e7) ** 2
mc(g, 2,
   r'地球表面的引力場強度為 9.81 N kg$^{-1}$，地球半徑為 $6.37\times10^{6}$ m。同步衞星的軌道半徑為 $4.22\times10^{7}$ m。同步軌道上的引力場強度是多少？',
   r'The gravitational field strength at the Earth’s surface is 9.81 N kg$^{-1}$ and the radius of the Earth is $6.37\times10^{6}$ m. The orbital radius of a geostationary satellite is $4.22\times10^{7}$ m. What is the gravitational field strength at the geostationary orbit?',
   sf(g10, 3) + r' N kg$^{-1}$', [sf(9.81 * RE / 4.22e7, 3) + r' N kg$^{-1}$', sf(9.81 * (RE / 3.58e7) ** 2, 3) + r' N kg$^{-1}$', '9.81 N kg$^{-1}$'], 'A',
   r'$g\propto\dfrac{1}{r^2}$：$g^{\prime}=9.81\times\left(\dfrac{6.37\times10^{6}}{4.22\times10^{7}}\right)^2=%s$ N kg$^{-1}$。B：沒有取平方；C：用了高度 $3.58\times10^{7}$ m 代替軌道半徑；D：誤以為 $g$ 不隨高度改變。' % sf(g10),
   r'$g\propto\dfrac{1}{r^2}$: $g^{\prime}=9.81\times\left(\dfrac{6.37\times10^{6}}{4.22\times10^{7}}\right)^2=%s$ N kg$^{-1}$. B: the ratio is not squared; C: the height $3.58\times10^{7}$ m is used instead of the orbital radius; D: wrongly assumes $g$ does not change with height.' % sf(g10))

# G11 中：同步衞星所受引力（陷阱：用高度）
m11 = 1500
h11 = 3.58e7
F11 = GM * m11 / (h11 + RE) ** 2
mc(g, 2,
   r'一顆質量為 1500 kg 的同步衞星在離地面 $3.58\times10^{7}$ m 處運行。地球對衞星的引力是多少？' + GZ,
   r'A geostationary satellite of mass 1500 kg moves at a height of $3.58\times10^{7}$ m above the ground. What is the gravitational force exerted by the Earth on the satellite?' + GE,
   sf(F11, 3) + ' N', [sf(GM * m11 / h11 ** 2, 3) + ' N', '$%s$ N' % sci(GM * m11 / (h11 + RE)), sf(m11 * 9.81, 3) + ' N'], 'D',
   r'$r=h+R=%s$ m，$F=\dfrac{GMm}{r^2}=\dfrac{(6.67\times10^{-11})(5.97\times10^{24})(1500)}{(%s)^2}=%s$ N。A：以高度作 $r$；B：沒有把 $r$ 平方；C：誤用地面的重量 $mg$。' % (sci(h11 + RE), sci(h11 + RE), sf(F11)),
   r'$r=h+R=%s$ m, $F=\dfrac{GMm}{r^2}=\dfrac{(6.67\times10^{-11})(5.97\times10^{24})(1500)}{(%s)^2}=%s$ N. A: the height is used as $r$; B: $r$ is not squared; C: the weight at the surface $mg$ is used.' % (sci(h11 + RE), sci(h11 + RE), sf(F11)))

# G12 中：另一行星的同步軌道半徑
Mp, Tp, Rp = 1.90e27, 9.93, 7.15e7
r12 = (G * Mp * (Tp * 3600) ** 2 / (4 * PI ** 2)) ** (1 / 3)
mc(g, 2,
   r'某行星的質量為 $1.90\times10^{27}$ kg，自轉周期為 9.93 小時。一顆衞星要一直停留在該行星赤道上某點的正上空，它的軌道半徑應是多少？' + GZ3,
   r'A planet has a mass of $1.90\times10^{27}$ kg and a rotation period of 9.93 hours. A satellite is to stay directly above a point on the planet’s equator all the time. What should its orbital radius be?' + GE3,
   U(r12, 'm'), [U((G * Mp * 9.93 ** 2 / (4 * PI ** 2)) ** (1 / 3), 'm'), U((G * Mp * (Tp * 3600) ** 2 / (2 * PI)) ** (1 / 3), 'm'), U((G * Mp * (Tp * 3600) ** 2 / (4 * PI ** 2)) ** 0.5, 'm')], 'B',
   r'衞星周期須等於行星自轉周期：$T=9.93\times3600=%s$ s。$r^3=\dfrac{GMT^2}{4\pi^2}$，$r=%s$ m。A：$T$ 用了小時；C：把 $4\pi^2$ 寫成 $2\pi$；D：開平方而非開立方。' % (sci(Tp * 3600), sci(r12)),
   r'The period must equal the planet’s rotation period: $T=9.93\times3600=%s$ s. $r^3=\dfrac{GMT^2}{4\pi^2}$ gives $r=%s$ m. A: $T$ in hours; C: $4\pi^2$ replaced by $2\pi$; D: square root taken instead of cube root.' % (sci(Tp * 3600), sci(r12)))

# G13 難：自轉很快的小天體——不可能有同步衞星
Ma, Ra, Ta = 1.0e21, 1.0e6, 3.0
ra = (G * Ma * (Ta * 3600) ** 2 / (4 * PI ** 2)) ** (1 / 3)
assert ra < Ra
mc(g, 3,
   r'某小行星的質量為 $1.0\times10^{21}$ kg，半徑為 $1.0\times10^{6}$ m，自轉周期為 3.0 小時。以下哪些陳述是正確的？' + GZ3 + r'\\(1) 若有一顆衞星以 3.0 小時的周期繞它運行，其軌道半徑約為 $%s$ m。\\(2) 這小行星不可能有「同步衞星」。\\(3) 若小行星的自轉周期較長，便可能有同步衞星。' % sci(ra, 2),
   r'An asteroid has a mass of $1.0\times10^{21}$ kg, a radius of $1.0\times10^{6}$ m and a rotation period of 3.0 hours. Which of the following statements are correct?' + GE3 + r'\\(1) If a satellite orbits it with a period of 3.0 hours, its orbital radius would be about $%s$ m.\\(2) This asteroid cannot have a “synchronous satellite”.\\(3) If the asteroid rotated with a longer period, a synchronous satellite might be possible.' % sci(ra, 2),
   st('123'), [st('1'), st('12'), st('23')], 'C',
   r'$r^3=\dfrac{GMT^2}{4\pi^2}=\dfrac{(6.67\times10^{-11})(1.0\times10^{21})(10\,800)^2}{4\pi^2}$，$r=%s$ m，(1) 正確。這半徑比小行星的半徑還小，衞星須在小行星內部運行，所以不可能，(2) 正確。$r\propto T^{2/3}$，周期較長則 $r$ 較大，可大於小行星半徑，(3) 正確。' % sci(ra, 2),
   r'$r^3=\dfrac{GMT^2}{4\pi^2}=\dfrac{(6.67\times10^{-11})(1.0\times10^{21})(10\,800)^2}{4\pi^2}$, $r=%s$ m, so (1) is correct. This radius is smaller than the asteroid’s radius, so the satellite would have to be inside the asteroid: impossible, (2) is correct. Since $r\propto T^{2/3}$, a longer period gives a larger $r$, which could exceed the asteroid’s radius, so (3) is correct.' % sci(ra, 2))

# G14 中：一日變為 8 小時
k14 = (8 / 24) ** (2 / 3)
mc(g, 2,
   r'假設地球的質量不變，但自轉得較快，一日只有 8 小時。新的同步衞星軌道半徑是現時的多少倍？',
   r'Suppose the mass of the Earth stays the same but it rotates faster, so that one day lasts only 8 hours. How many times is the new orbital radius of a geostationary satellite compared to the present one?',
   sf(k14, 3), [sf(1 / 3, 3), sf((1 / 3) ** (1 / 3), 3), sf((1 / 3) ** 0.5, 3)], 'D',
   r'$r^3\propto T^2$，即 $r\propto T^{2/3}$：$\left(\dfrac{8}{24}\right)^{2/3}=%s$。A：誤用 $r\propto T$；B：誤用 $r\propto T^{1/3}$；C：誤用 $r\propto T^{1/2}$。' % sf(k14),
   r'$r^3\propto T^2$, i.e. $r\propto T^{2/3}$: $\left(\dfrac{8}{24}\right)^{2/3}=%s$. A: wrongly uses $r\propto T$; B: wrongly uses $r\propto T^{1/3}$; C: wrongly uses $r\propto T^{1/2}$.' % sf(k14))

# G15 難：若同步軌道貼地面，一日有多長
T15 = 2 * PI * (RE ** 3 / GM) ** 0.5
mc(g, 3,
   r'假設地球的質量及半徑不變，但自轉加快，使同步衞星的軌道剛好貼着地面（軌道半徑等於地球半徑）。這時地球一日約有多長？' + GZ,
   r'Suppose the mass and radius of the Earth stay the same but the Earth spins faster, so that the orbit of a geostationary satellite just skims the ground (orbital radius equal to the Earth’s radius). About how long would one day be?' + GE,
   sf(T15 / 60, 3) + r' 分鐘', [sf(T15 / 3600 * 60 / 2 / PI, 3) + r' 分鐘', sf(24 * 60 * (RE / 4.22e7), 3) + r' 分鐘', sf(24 * 60 * (RE / 4.22e7) ** 2, 3) + r' 分鐘'], 'A',
   r'$T=2\pi\sqrt{\dfrac{R^3}{GM}}=2\pi\sqrt{\dfrac{(6.37\times10^{6})^3}{(6.67\times10^{-11})(5.97\times10^{24})}}=%s$ s $=%s$ 分鐘。B：漏了 $2\pi$；C：誤用 $T\propto r$；D：誤用 $T\propto r^2$。' % (sci(T15), sf(T15 / 60)),
   r'$T=2\pi\sqrt{\dfrac{R^3}{GM}}=2\pi\sqrt{\dfrac{(6.37\times10^{6})^3}{(6.67\times10^{-11})(5.97\times10^{24})}}=%s$ s $=%s$ min. B: $2\pi$ omitted; C: wrongly uses $T\propto r$; D: wrongly uses $T\propto r^2$.' % (sci(T15), sf(T15 / 60)))
Q[-1]['opts_en'] = [o.replace(' 分鐘', ' min') for o in Q[-1]['opts']]
Q[-1]['opts_zh'] = Q[-1].pop('opts')
CHECK.append((Q[-1]['opts_en'], sf(T15 / 60, 3) + ' min', 'A'))

# G16 難：赤道面上周期 8 小時的衞星多久經過同一點上空一次
T16 = 1 / (1 / 8 - 1 / 24)
mc(g, 3,
   r'一顆衞星在赤道平面上沿地球自轉的方向運行，周期為 8.0 小時。對赤道上某一點的觀察者來說，衞星每隔多久經過他的正上空一次？',
   r'A satellite moves in the equatorial plane in the same direction as the Earth’s rotation, with a period of 8.0 hours. For an observer at a point on the equator, how often does the satellite pass directly overhead?',
   sf(T16, 2) + r' 小時', ['8.0 小時', '6.0 小時', '24 小時'], 'B',
   r'衞星每小時轉 $\dfrac{1}{8}$ 周，地面一點每小時轉 $\dfrac{1}{24}$ 周，衞星每小時比地面多轉 $\dfrac{1}{8}-\dfrac{1}{24}=\dfrac{1}{12}$ 周，所以每 12 小時經過一次。A：忽略了地球自轉；C：把兩個角速度相加（以為反方向運行）；D：誤以為與同步衞星相同。',
   r'The satellite turns $\dfrac{1}{8}$ revolution per hour and the ground point $\dfrac{1}{24}$ revolution per hour, so the satellite gains $\dfrac{1}{8}-\dfrac{1}{24}=\dfrac{1}{12}$ revolution per hour and passes overhead every 12 hours. A: the Earth’s rotation is ignored; C: the angular velocities are added (as if moving in opposite directions); D: wrongly assumed to behave like a geostationary satellite.')
Q[-1]['opts_zh'] = Q[-1].pop('opts')
Q[-1]['opts_en'] = [o.replace(' 小時', ' hours') for o in Q[-1]['opts_zh']]
CHECK.append((Q[-1]['opts_en'], '12 hours', 'B'))
assert sf(T16, 2) == '12'

# G17 易：同步衞星的受力及運動
mc(g, 1,
   r'以下哪些有關同步衞星的陳述是正確的？\\(1) 它的加速度指向地心。\\(2) 它須不斷開動引擎，才可留在軌道上。\\(3) 它的速率大於赤道上地面一點的速率。',
   r'Which of the following statements about a geostationary satellite are correct?\\(1) Its acceleration points towards the centre of the Earth.\\(2) It must keep its engines running in order to stay in orbit.\\(3) Its speed is greater than that of a point on the ground at the equator.',
   st('13'), [st('1'), st('12'), st('123')], 'B',
   r'衞星作勻速圓周運動，地球的引力提供向心力，加速度指向地心，(1) 正確；引力已足夠提供向心力，不用引擎，(2) 錯。兩者角速度相同，衞星半徑較大，$v=\omega r$ 較大，(3) 正確。',
   r'The satellite is in uniform circular motion; the Earth’s gravity provides the centripetal force, so the acceleration points to the Earth’s centre: (1) correct. Gravity alone provides the centripetal force, no engine is needed: (2) wrong. Both have the same angular velocity, the satellite has a larger radius, so $v=\omega r$ is larger: (3) correct.')

# G18 中：兩顆同步衞星的動能比
mc(g, 2,
   r'兩顆同步衞星 P 和 Q 的質量分別為 $m$ 和 $3m$。P 的動能與 Q 的動能之比是多少？',
   r'Two geostationary satellites P and Q have masses $m$ and $3m$ respectively. What is the ratio of the kinetic energy of P to that of Q?',
   '1 : 3', ['1 : 1', '1 : 9', r'1 : $\sqrt{3}$'], 'A',
   r'所有同步衞星的軌道半徑及速率都相同（與質量無關），$KE=\dfrac{1}{2}mv^2\propto m$，所以比為 1 : 3。B：只比較了速率；C：誤把質量比平方；D：誤以為速率與 $\sqrt{m}$ 有關。',
   r'All geostationary satellites have the same orbital radius and speed (independent of mass), so $KE=\dfrac{1}{2}mv^2\propto m$ and the ratio is 1 : 3. B: only the speeds are compared; C: the mass ratio is wrongly squared; D: wrongly assumes speed depends on $\sqrt{m}$.')

# G19 中：由同步軌道數據求地球質量
r19 = 4.22e7
M19 = 4 * PI ** 2 * r19 ** 3 / (G * DAY ** 2)
mc(g, 2,
   r'同步衞星的軌道半徑為 $4.22\times10^{7}$ m，周期為 24 小時。由此估算地球的質量。' + GZ3,
   r'A geostationary satellite has an orbital radius of $4.22\times10^{7}$ m and a period of 24 hours. Estimate the mass of the Earth from these data.' + GE3,
   U(M19, 'kg'), [U(4 * PI ** 2 * r19 ** 3 / (G * 24 ** 2), 'kg'), U(4 * PI ** 2 * r19 ** 2 / (G * DAY ** 2), 'kg'), U(2 * PI * r19 ** 3 / (G * DAY ** 2), 'kg')], 'C',
   r'$\dfrac{GMm}{r^2}=mr\dfrac{4\pi^2}{T^2}$，$M=\dfrac{4\pi^2r^3}{GT^2}=\dfrac{4\pi^2(4.22\times10^{7})^3}{(6.67\times10^{-11})(86\,400)^2}=%s$ kg。A：$T$ 用了小時；B：$r$ 只取平方；D：漏了一個 $2\pi$ 因子。' % sci(M19),
   r'$\dfrac{GMm}{r^2}=mr\dfrac{4\pi^2}{T^2}$, $M=\dfrac{4\pi^2r^3}{GT^2}=\dfrac{4\pi^2(4.22\times10^{7})^3}{(6.67\times10^{-11})(86\,400)^2}=%s$ kg. A: $T$ in hours; B: $r$ only squared; D: a factor of $2\pi$ is missing.' % sci(M19))

# G20 中：訊號往返時間
h20 = 3.58e7
c = 3.00e8
mc(g, 2,
   r'赤道上的地面站向正上方的同步衞星發出無線電訊號，衞星收到後立即把訊號送回地面站。同步衞星離地面 $3.58\times10^{7}$ m，無線電訊號的速率為 $3.00\times10^{8}$ m s$^{-1}$，地球半徑為 $6.37\times10^{6}$ m。由發出至收回訊號，最少需時多久？',
   r'A ground station on the equator sends a radio signal to the geostationary satellite directly above it. The satellite sends the signal back to the station immediately. The satellite is $3.58\times10^{7}$ m above the ground, the speed of radio signals is $3.00\times10^{8}$ m s$^{-1}$ and the radius of the Earth is $6.37\times10^{6}$ m. What is the minimum time from sending to receiving the signal?',
   sf(2 * h20 / c, 3) + ' s', [sf(h20 / c, 3) + ' s', sf(2 * (h20 + RE) / c, 3) + ' s', sf((h20 + RE) / c, 3) + ' s'], 'D',
   r'訊號往返距離 $=2h=2(3.58\times10^{7})$ m，$t=\dfrac{2h}{v}=%s$ s。A：只計單程；B：誤用軌道半徑（由地心起計）作距離；C：用軌道半徑及單程。' % sf(2 * h20 / c),
   r'Distance travelled $=2h=2(3.58\times10^{7})$ m, $t=\dfrac{2h}{v}=%s$ s. A: one way only; B: the orbital radius (measured from the Earth’s centre) is wrongly used; C: orbital radius and one way only.' % sf(2 * h20 / c))

# G21 難：月球周期 → 月球軌道半徑（與同步衞星比較）
Tm = 4.00
rm = 4.22e7 * Tm ** (2 / 3)
mc(g, 3,
   r'同步衞星的軌道半徑為 $4.22\times10^{7}$ m。一顆太空觀測衞星以圓形軌道繞地球運行，周期為 4.00 日。這顆衞星的軌道半徑約是多少？',
   r'The orbital radius of a geostationary satellite is $4.22\times10^{7}$ m. A space observatory satellite moves round the Earth in a circular orbit with a period of 4.00 days. What is the approximate orbital radius of this satellite?',
   U(rm, 'm'), [U(4.22e7 * Tm, 'm'), U(4.22e7 * Tm ** 1.5, 'm'), U(4.22e7 * Tm ** 0.5, 'm')], 'D',
   r'兩者都繞地球運行，$T^2\propto r^3$：$r=4.22\times10^{7}\times(4.00)^{2/3}=%s$ m（同步衞星周期為 1 日）。A：誤用 $r\propto T$；B：誤用 $r\propto T^{3/2}$；C：誤用 $r\propto T^{1/2}$。' % sci(rm),
   r'Both orbit the Earth, so $T^2\propto r^3$: $r=4.22\times10^{7}\times(4.00)^{2/3}=%s$ m (the geostationary period is 1 day). A: wrongly uses $r\propto T$; B: wrongly uses $r\propto T^{3/2}$; C: wrongly uses $r\propto T^{1/2}$.' % sci(rm))

# G22 易：6 小時內轉過的角度
mc(g, 1,
   r'一顆同步衞星在 6 小時內繞地心轉過的角度是多少？',
   r'Through what angle about the centre of the Earth does a geostationary satellite turn in 6 hours?',
   r'$\dfrac{\pi}{2}$ rad', [r'$\dfrac{\pi}{4}$ rad', r'$\pi$ rad', r'$2\pi$ rad'], 'C',
   r'同步衞星每 24 小時轉一周（$2\pi$ rad），6 小時轉 $\dfrac{6}{24}\times2\pi=\dfrac{\pi}{2}$ rad。A：誤以為周期為 48 小時；C：誤以為周期為 12 小時；D：誤以為周期為 6 小時。',
   r'A geostationary satellite turns one revolution ($2\pi$ rad) in 24 hours, so in 6 hours it turns $\dfrac{6}{24}\times2\pi=\dfrac{\pi}{2}$ rad. A: period taken as 48 hours; C: period taken as 12 hours; D: period taken as 6 hours.')
# 選項順序：A π/4, B π, C π/2, D 2π —— why 依此修正
Q[-1]['why_zh'] = r'同步衞星每 24 小時轉一周（$2\pi$ rad），6 小時轉 $\dfrac{6}{24}\times2\pi=\dfrac{\pi}{2}$ rad。A：誤以為周期為 48 小時；B：誤以為周期為 12 小時；D：誤以為周期為 6 小時。'
Q[-1]['why_en'] = r'A geostationary satellite turns one revolution ($2\pi$ rad) in 24 hours, so in 6 hours it turns $\dfrac{6}{24}\times2\pi=\dfrac{\pi}{2}$ rad. A: period taken as 48 hours; B: period taken as 12 hours; D: period taken as 6 hours.'

# G23 易：1 小時走過的路程
s23 = 2 * PI * 4.22e7 / 24
mc(g, 1,
   r'一顆同步衞星的軌道半徑為 $4.22\times10^{7}$ m。衞星在 1 小時內沿軌道走過的路程是多少？',
   r'A geostationary satellite has an orbital radius of $4.22\times10^{7}$ m. What distance does it travel along its orbit in 1 hour?',
   U(s23, 'm'), [U(4.22e7 / 24, 'm'), U(PI * 4.22e7 / 24, 'm'), U(2 * PI * 4.22e7, 'm')], 'D',
   r'一周路程 $2\pi r$ 需時 24 小時，1 小時走 $\dfrac{2\pi(4.22\times10^{7})}{24}=%s$ m。A：漏了 $2\pi$；B：用 $\pi r$ 作一周；C：一整周的路程。' % sci(s23),
   r'One revolution, $2\pi r$, takes 24 hours, so in 1 hour it travels $\dfrac{2\pi(4.22\times10^{7})}{24}=%s$ m. A: $2\pi$ omitted; B: $\pi r$ used for one revolution; C: the distance for a whole revolution.' % sci(s23))

# G24 中：把同步衞星升高後
mc(g, 2,
   r'一顆同步衞星被移到赤道上空一條半徑較大的圓形軌道上，運行方向不變。以下哪些陳述是正確的？\\(1) 衞星的周期變得大於 24 小時。\\(2) 從地面看，衞星會慢慢向西移動。\\(3) 衞星的速率增大。',
   r'A geostationary satellite is moved to a circular orbit of larger radius above the equator, moving in the same direction. Which of the following statements are correct?\\(1) The period of the satellite becomes longer than 24 hours.\\(2) Seen from the ground, the satellite slowly drifts westwards.\\(3) The speed of the satellite increases.',
   st('12'), [st('1'), st('13'), st('23')], 'C',
   r'$T^2\propto r^3$，半徑增大則周期大於 24 小時，(1) 正確。衞星轉得比地球慢，地面向東轉時衞星落後，看似向西移，(2) 正確。$v=\sqrt{\dfrac{GM}{r}}$，$r$ 增大則 $v$ 減小，(3) 錯。',
   r'$T^2\propto r^3$, so a larger radius gives a period longer than 24 hours: (1) correct. The satellite turns more slowly than the Earth, so it falls behind the eastward-rotating ground and appears to drift west: (2) correct. $v=\sqrt{\dfrac{GM}{r}}$ decreases as $r$ increases: (3) wrong.')

# G25 中：地球質量變為 4 倍
k25 = 4 ** (1 / 3)
mc(g, 2,
   r'假設地球的質量變為現時的 4 倍，但自轉周期不變。同步衞星的軌道半徑會變為現時的多少倍？',
   r'Suppose the mass of the Earth became 4 times its present value, while its rotation period stayed the same. How many times would the orbital radius of a geostationary satellite be compared to the present one?',
   sf(k25, 3), ['2', '4', sf(4 ** (2 / 3), 3)], 'A',
   r'$r^3=\dfrac{GMT^2}{4\pi^2}\propto M$（$T$ 不變），$r\propto M^{1/3}$：$4^{1/3}=%s$。B：誤用 $r\propto\sqrt{M}$；C：誤用 $r\propto M$；D：誤用 $r\propto M^{2/3}$。' % sf(k25),
   r'$r^3=\dfrac{GMT^2}{4\pi^2}\propto M$ (same $T$), so $r\propto M^{1/3}$: $4^{1/3}=%s$. B: wrongly uses $r\propto\sqrt{M}$; C: wrongly uses $r\propto M$; D: wrongly uses $r\propto M^{2/3}$.' % sf(k25))

# G26 中：同步衞星動能
m26 = 2400
v26 = 2 * PI * 4.22e7 / DAY
KE26 = 0.5 * m26 * v26 ** 2
mc(g, 2,
   r'一顆質量為 2400 kg 的同步衞星的軌道半徑為 $4.22\times10^{7}$ m。衞星的動能是多少？',
   r'A geostationary satellite of mass 2400 kg has an orbital radius of $4.22\times10^{7}$ m. What is the kinetic energy of the satellite?',
   U(KE26, 'J'), [U(m26 * v26 ** 2, 'J'), U(0.5 * m26 * v26, 'J'), U(0.5 * m26 * (2 * PI * 4.22e7 / 3600) ** 2, 'J')], 'B',
   r'$v=\dfrac{2\pi r}{T}=\dfrac{2\pi(4.22\times10^{7})}{86\,400}=%s$ m s$^{-1}$，$KE=\dfrac{1}{2}mv^2=%s$ J。A：漏了 $\dfrac{1}{2}$；C：$v$ 沒有平方；D：$T$ 誤用 3600 s。' % (sf(v26), sci(KE26)),
   r'$v=\dfrac{2\pi r}{T}=\dfrac{2\pi(4.22\times10^{7})}{86\,400}=%s$ m s$^{-1}$, $KE=\dfrac{1}{2}mv^2=%s$ J. A: the $\dfrac{1}{2}$ is omitted; C: $v$ not squared; D: $T$ wrongly taken as 3600 s.' % (sf(v26), sci(KE26)))

# G27 易：同步衞星高度約為地球半徑的倍數
mc(g, 1,
   r'同步衞星的軌道半徑約為 $4.22\times10^{7}$ m，地球半徑為 $6.37\times10^{6}$ m。同步衞星離地面的高度約為地球半徑的多少倍？',
   r'The orbital radius of a geostationary satellite is about $4.22\times10^{7}$ m and the radius of the Earth is $6.37\times10^{6}$ m. The height of the satellite above the ground is about how many times the Earth’s radius?',
   sf(4.22e7 / RE - 1, 2), [sf(4.22e7 / RE, 2), sf(4.22e7 / RE + 1, 2), sf(4.22e7 / RE / 2, 2)], 'B',
   r'$h=r-R$，$\dfrac{h}{R}=\dfrac{4.22\times10^{7}}{6.37\times10^{6}}-1=%s$。A：計算了 $\dfrac{r}{R}$；C：把 $R$ 加到 $r$；D：用了地球直徑。' % sf(4.22e7 / RE - 1, 2),
   r'$h=r-R$, $\dfrac{h}{R}=\dfrac{4.22\times10^{7}}{6.37\times10^{6}}-1=%s$. A: $\dfrac{r}{R}$ calculated; C: $R$ added to $r$; D: the Earth’s diameter is used.' % sf(4.22e7 / RE - 1, 2))

# G28 中：同步衞星與低軌道衞星比較
mc(g, 2,
   r'衞星 P 是同步衞星，衞星 Q 在離地面數百公里的圓形軌道上運行。以下哪些陳述是正確的？\\(1) Q 的速率較 P 的大。\\(2) Q 的周期較 P 的短。\\(3) Q 的向心加速度較 P 的小。',
   r'Satellite P is a geostationary satellite. Satellite Q moves in a circular orbit a few hundred kilometres above the ground. Which of the following statements are correct?\\(1) Q has a greater speed than P.\\(2) Q has a shorter period than P.\\(3) Q has a smaller centripetal acceleration than P.',
   st('12'), [st('1'), st('2'), st('123')], 'B',
   r'Q 的軌道半徑較小。$v=\sqrt{\dfrac{GM}{r}}$ 較大，(1) 正確；$T^2\propto r^3$，周期較短，(2) 正確；$a=\dfrac{GM}{r^2}$ 較大，(3) 錯。',
   r'Q has a smaller orbital radius. $v=\sqrt{\dfrac{GM}{r}}$ is larger: (1) correct. $T^2\propto r^3$, so its period is shorter: (2) correct. $a=\dfrac{GM}{r^2}$ is larger: (3) wrong.')
# 修正：選項 A=(1), B 答案, C=(2), D=(1)(2)(3)

# G29 中：周期 24 小時但軌道傾斜
mc(g, 2,
   r'一顆衞星的周期為 24 小時，沿地球自轉方向運行，但軌道平面與赤道平面成 $30^{\circ}$。以下哪些陳述是正確的？\\(1) 它的軌道半徑與同步衞星的相同。\\(2) 它不是同步衞星。\\(3) 從地面看，它在天空中的位置會在南北方向上來回移動。',
   r'A satellite has a period of 24 hours and moves in the direction of the Earth’s rotation, but its orbital plane makes an angle of $30^{\circ}$ with the equatorial plane. Which of the following statements are correct?\\(1) Its orbital radius is the same as that of a geostationary satellite.\\(2) It is not a geostationary satellite.\\(3) Seen from the ground, its position in the sky moves to and fro in the north-south direction.',
   st('123'), [st('12'), st('13'), st('23')], 'D',
   r'周期相同，由 $T^2=\dfrac{4\pi^2r^3}{GM}$ 可知軌道半徑相同，(1) 正確。軌道不在赤道平面，衞星一時在北半球上空、一時在南半球上空，不會停在同一點上空，所以不是同步衞星，(2)(3) 正確。',
   r'The same period means the same orbital radius from $T^2=\dfrac{4\pi^2r^3}{GM}$: (1) correct. The orbit is not in the equatorial plane, so the satellite is sometimes over the northern hemisphere and sometimes over the southern hemisphere; it does not stay above one point and is not geostationary: (2) and (3) correct.')

# G30 中：由 G、M 求同步軌道半徑（km）
r30 = RG
mc(g, 2,
   r'計算同步衞星的軌道半徑，答案以 km 表示。' + GZ2,
   r'Calculate the orbital radius of a geostationary satellite in km.' + GE2,
   U(r30 / 1e3, 'km'), [U(r30, 'km'), U((GM * DAY ** 2 / (4 * PI ** 2)) ** 0.5 / 1e3, 'km'), U((GM * DAY ** 2 / (4 * PI ** 2)) ** (1 / 3) / 1e3 - 6370, 'km')], 'A',
   r'$r^3=\dfrac{GMT^2}{4\pi^2}=\dfrac{(6.67\times10^{-11})(5.97\times10^{24})(86\,400)^2}{4\pi^2}$，$r=%s$ m $=%s$ km。B：把以 m 計的數值當作 km；C：開平方而非開立方；D：求出的是高度，不是軌道半徑。' % (sci(r30), sci(r30 / 1e3)),
   r'$r^3=\dfrac{GMT^2}{4\pi^2}=\dfrac{(6.67\times10^{-11})(5.97\times10^{24})(86\,400)^2}{4\pi^2}$, $r=%s$ m $=%s$ km. B: the value in m written as km; C: square root taken instead of cube root; D: this is the height, not the orbital radius.' % (sci(r30), sci(r30 / 1e3)))

# G31 中：同步衞星的向心加速度與赤道地面一點的比較
a_s = WG ** 2 * 4.22e7
a_p = WG ** 2 * RE
mc(g, 2,
   r'同步衞星 S 的軌道半徑為 $4.22\times10^{7}$ m。物體 X 靜止在赤道的地面上（地球半徑 $=6.37\times10^{6}$ m）。以下哪項正確？',
   r'A geostationary satellite S has an orbital radius of $4.22\times10^{7}$ m. Object X is at rest on the ground at the equator (radius of the Earth $=6.37\times10^{6}$ m). Which of the following is correct?',
   (r'S 的向心加速度約為 %s m s$^{-2}$，比 X 的大' % sf(a_s, 3), r'The centripetal acceleration of S is about %s m s$^{-2}$, greater than that of X' % sf(a_s, 3)),
   [(r'S 的向心加速度約為 %s m s$^{-2}$，比 X 的小' % sf(a_s, 3), r'The centripetal acceleration of S is about %s m s$^{-2}$, smaller than that of X' % sf(a_s, 3)),
    (r'S 的向心加速度約為 %s m s$^{-2}$，比 X 的大' % sf(WG * 4.22e7, 3), r'The centripetal acceleration of S is about %s m s$^{-2}$, greater than that of X' % sf(WG * 4.22e7, 3)),
    (r'S 和 X 的向心加速度都是 %s m s$^{-2}$' % sf(a_p, 3), r'S and X both have a centripetal acceleration of %s m s$^{-2}$' % sf(a_p, 3))], 'C',
   r'兩者角速度相同，$\omega=\dfrac{2\pi}{86\,400}=%s$ rad s$^{-1}$。$a=\omega^2r$：S 的 $a=%s$ m s$^{-2}$，X 的 $a=%s$ m s$^{-2}$，S 的較大。A：誤以為高處的向心加速度較小；B 項的數值是 $\omega r$，不是 $\omega^2r$；D：誤以為角速度相同便加速度相同。' % (sci(WG), sf(a_s), sf(a_p)),
   r'Both have the same angular velocity $\omega=\dfrac{2\pi}{86\,400}=%s$ rad s$^{-1}$. With $a=\omega^2r$: S has $a=%s$ m s$^{-2}$ and X has $a=%s$ m s$^{-2}$, so S’s is larger. A: wrongly assumes the higher object has a smaller centripetal acceleration; B: the value is $\omega r$, not $\omega^2r$; D: wrongly assumes equal angular velocity means equal acceleration.' % (sci(WG), sf(a_s), sf(a_p)))

# G32 易：判斷同步衞星「靜止」的意思
mc(g, 1,
   r'有人說：「同步衞星是靜止的。」以下哪一項最能說明這句話的意思？',
   r'Someone says, “A geostationary satellite is stationary.” Which of the following best explains what this means?',
   ('衞星相對地面靜止，但相對地心作圓周運動', 'It is at rest relative to the ground, but moves in a circle about the Earth’s centre'),
   [('衞星不受任何力，所以留在原處', 'No force acts on it, so it stays where it is'),
    ('衞星所受的引力與向心力互相抵消', 'The gravitational force on it cancels the centripetal force'),
    ('衞星離地球太遠，地球引力可以略去', 'It is so far away that the Earth’s gravity can be ignored')], 'A',
   r'同步衞星與地球自轉同步，所以相對地面靜止；但它其實在作勻速圓周運動，地球引力就是它的向心力（向心力不是另一個力，不會與引力抵消）。B、D：衞星仍受地球引力；C：向心力由引力提供，合力不為零。',
   r'A geostationary satellite keeps pace with the Earth’s rotation, so it is at rest relative to the ground; but it is actually in uniform circular motion, with the Earth’s gravity acting as the centripetal force (the centripetal force is not an extra force that cancels gravity). B, D: the satellite is still acted on by gravity; C: gravity provides the centripetal force, so the net force is not zero.')
# 選項順序 A 答案, B 不受力, C 抵消, D 略去 —— 修正 why
Q[-1]['why_zh'] = r'同步衞星與地球自轉同步，所以相對地面靜止；但它其實在作勻速圓周運動，地球引力就是它的向心力。B、D：衞星仍受地球引力；C：向心力不是另一個力，它由引力提供，合力不為零，不會互相抵消。'
Q[-1]['why_en'] = r'A geostationary satellite keeps pace with the Earth’s rotation, so it is at rest relative to the ground; but it is actually in uniform circular motion, with the Earth’s gravity acting as the centripetal force. B, D: the satellite is still acted on by gravity; C: the centripetal force is not an extra force; it is provided by gravity, so the net force is not zero and nothing cancels.'

# G33 難：周期 24 小時但向西運行
mc(g, 3,
   r'一顆衞星在赤道平面上運行，軌道半徑與同步衞星的相同，但運行方向與地球自轉方向相反。赤道上一名觀察者每隔多久看見衞星經過正上空一次？',
   r'A satellite moves in the equatorial plane with the same orbital radius as a geostationary satellite, but in the direction opposite to the Earth’s rotation. How often does an observer on the equator see the satellite pass directly overhead?',
   ('12 小時', '12 hours'), [('24 小時', '24 hours'), ('48 小時', '48 hours'), ('衞星一直在正上空', 'The satellite is always overhead')], 'B',
   r'軌道半徑相同，所以周期同樣是 24 小時。衞星向西、地面向東，兩者每小時共轉 $\dfrac{1}{24}+\dfrac{1}{24}=\dfrac{1}{12}$ 周，所以每 12 小時相遇一次。A：只考慮衞星的周期，忽略了地球自轉；C：誤把周期加倍；D：把兩個角速度相減（以為與地球同向），但這衞星與地球自轉方向相反，不是同步衞星。',
   r'The same orbital radius means the same period, 24 hours. The satellite moves west while the ground moves east, so together they cover $\dfrac{1}{24}+\dfrac{1}{24}=\dfrac{1}{12}$ revolution per hour and meet every 12 hours. A: only the satellite’s period is considered, ignoring the Earth’s rotation; C: the period is wrongly doubled; D: the angular velocities are subtracted (as if moving with the Earth), but this satellite moves opposite to the Earth’s rotation and is not geostationary.')
# 選項 A=24, B=12, C=48, D=always —— 與 why 一致

# =====================================================================
# MC：衞星運動（17 題）
# =====================================================================
g = 'sat'

# S1 易：r → 9r 速率
mc(g, 1,
   r'衞星 X 以速率 $v$ 在半徑 $r$ 的圓形軌道上繞地球運行。衞星 Y 的軌道半徑為 $9r$。Y 的速率是多少？',
   r'Satellite X moves around the Earth with speed $v$ in a circular orbit of radius $r$. Satellite Y has an orbital radius of $9r$. What is the speed of Y?',
   r'$\dfrac{v}{3}$', [r'$\dfrac{v}{9}$', r'$\dfrac{v}{81}$', r'$3v$'], 'A',
   r'$v=\sqrt{\dfrac{GM}{r}}\propto\dfrac{1}{\sqrt{r}}$，$r$ 變為 9 倍，$v$ 變為 $\dfrac{1}{3}$。B：誤用 $v\propto\dfrac{1}{r}$；C：誤用 $v\propto\dfrac{1}{r^2}$；D：方向弄反。',
   r'$v=\sqrt{\dfrac{GM}{r}}\propto\dfrac{1}{\sqrt{r}}$; $r$ becomes 9 times, so $v$ becomes $\dfrac{1}{3}$. B: wrongly uses $v\propto\dfrac{1}{r}$; C: wrongly uses $v\propto\dfrac{1}{r^2}$; D: the relation is inverted.')

# S2 易：r → 9r 周期
mc(g, 1,
   r'衞星 X 繞地球運行的周期為 $T$，軌道半徑為 $r$。衞星 Y 的軌道半徑為 $9r$。Y 的周期是多少？',
   r'Satellite X orbits the Earth with period $T$ and orbital radius $r$. Satellite Y has an orbital radius of $9r$. What is the period of Y?',
   r'$27T$', [r'$3T$', r'$9T$', r'$81T$'], 'D',
   r'$T^2\propto r^3$，$T\propto r^{3/2}$：$9^{3/2}=27$。A：誤用 $T\propto\sqrt{r}$；B：誤用 $T\propto r$；C：誤用 $T\propto r^2$。',
   r'$T^2\propto r^3$, $T\propto r^{3/2}$: $9^{3/2}=27$. A: wrongly uses $T\propto\sqrt{r}$; B: wrongly uses $T\propto r$; C: wrongly uses $T\propto r^2$.')

# S3 中：由同步衞星推導導航衞星周期
T3 = 24 * (3.00e7 / 4.22e7) ** 1.5
mc(g, 2,
   r'同步衞星的軌道半徑為 $4.22\times10^{7}$ m。一顆導航衞星的軌道半徑為 $3.00\times10^{7}$ m。導航衞星的周期是多少？',
   r'The orbital radius of a geostationary satellite is $4.22\times10^{7}$ m. A navigation satellite has an orbital radius of $3.00\times10^{7}$ m. What is the period of the navigation satellite?',
   sf(T3, 3) + ' h', [sf(24 * 3.00 / 4.22, 3) + ' h', sf(24 * (3.00 / 4.22) ** (2 / 3), 3) + ' h', sf(24 * (4.22 / 3.00) ** 1.5, 3) + ' h'], 'C',
   r'$\dfrac{T^2}{r^3}$ 對所有繞地球的衞星相同：$T=24\times\left(\dfrac{3.00}{4.22}\right)^{3/2}=%s$ h。A：誤用 $T\propto r$；B：指數用錯（$\dfrac{2}{3}$）；D：比例倒轉。' % sf(T3),
   r'$\dfrac{T^2}{r^3}$ is the same for all satellites of the Earth: $T=24\times\left(\dfrac{3.00}{4.22}\right)^{3/2}=%s$ h. A: wrongly uses $T\propto r$; B: wrong power ($\dfrac{2}{3}$); D: the ratio is inverted.' % sf(T3))

# S4 中：由高度求速率
h4 = 1.63e6
r4 = h4 + RE
v4 = (GM / r4) ** 0.5
mc(g, 2,
   r'一顆衞星在離地面 $1.63\times10^{6}$ m 處沿圓形軌道繞地球運行。衞星的速率是多少？' + GZ,
   r'A satellite moves in a circular orbit $1.63\times10^{6}$ m above the ground. What is the speed of the satellite?' + GE,
   U(v4, 'm s$^{-1}$'), [U((GM / h4) ** 0.5, 'm s$^{-1}$'), U(GM / r4, 'm s$^{-1}$'), U((GM / RE) ** 0.5, 'm s$^{-1}$')], 'B',
   r'$r=1.63\times10^{6}+6.37\times10^{6}=8.00\times10^{6}$ m，$v=\sqrt{\dfrac{GM}{r}}=%s$ m s$^{-1}$。A：用了高度作 $r$；C：沒有開方；D：用了地球半徑作 $r$。' % sci(v4),
   r'$r=1.63\times10^{6}+6.37\times10^{6}=8.00\times10^{6}$ m, $v=\sqrt{\dfrac{GM}{r}}=%s$ m s$^{-1}$. A: the height is used as $r$; C: square root not taken; D: the Earth’s radius is used as $r$.' % sci(v4))
# 選項 A=h, B 答, C=no sqrt, D=R —— 一致

# S5 中：低軌道周期（分鐘）
h5 = 6.0e5
r5 = h5 + RE
T5 = 2 * PI * (r5 ** 3 / GM) ** 0.5
mc(g, 2,
   r'一顆衞星在離地面 $6.0\times10^{5}$ m 處沿圓形軌道繞地球運行。衞星的周期約是多少？' + GZ,
   r'A satellite moves in a circular orbit $6.0\times10^{5}$ m above the ground. What is the approximate period of the satellite?' + GE,
   sf(T5 / 60, 2) + ' min', [sf(T5 / 60 / (2 * PI), 2) + ' min', sf(2 * PI * (RE ** 3 / GM) ** 0.5 / 60, 2) + ' min', sf(2 * PI * (h5 ** 3 / GM) ** 0.5 / 60, 2) + ' min'], 'D',
   r'$r=6.97\times10^{6}$ m，$T=2\pi\sqrt{\dfrac{r^3}{GM}}=%s$ s $\approx%s$ min。A：漏了 $2\pi$；B：用了地球半徑作 $r$；C：用了高度作 $r$。' % (sf(T5), sf(T5 / 60, 2)),
   r'$r=6.97\times10^{6}$ m, $T=2\pi\sqrt{\dfrac{r^3}{GM}}=%s$ s $\approx%s$ min. A: $2\pi$ omitted; B: the Earth’s radius is used as $r$; C: the height is used as $r$.' % (sf(T5), sf(T5 / 60, 2)))

# S6 易：哪個線圖是過原點直線
mc(g, 1,
   r'多顆衞星以不同半徑 $r$ 的圓形軌道繞地球運行，速率為 $v$。以下哪個線圖是一條通過原點的直線？',
   r'Several satellites move around the Earth in circular orbits of different radii $r$ with speeds $v$. Which of the following graphs is a straight line through the origin?',
   (r'$v^2$ 對 $\dfrac{1}{r}$', r'$v^2$ against $\dfrac{1}{r}$'),
   [(r'$v$ 對 $r$', r'$v$ against $r$'), (r'$v$ 對 $\dfrac{1}{r}$', r'$v$ against $\dfrac{1}{r}$'), (r'$v^2$ 對 $r$', r'$v^2$ against $r$')], 'C',
   r'$\dfrac{GMm}{r^2}=\dfrac{mv^2}{r}$ 得 $v^2=\dfrac{GM}{r}$，所以 $v^2$ 對 $\dfrac{1}{r}$ 的線圖是過原點的直線，斜率為 $GM$。其他組合都不成正比。',
   r'$\dfrac{GMm}{r^2}=\dfrac{mv^2}{r}$ gives $v^2=\dfrac{GM}{r}$, so $v^2$ against $\dfrac{1}{r}$ is a straight line through the origin with slope $GM$. The other combinations are not directly proportional.')

# S7 中：T²–r³ 線圖斜率求行星質量
kslope = 2.0e-16    # s^2 m^-3（某行星）
Mk = 4 * PI ** 2 / (G * kslope)
pts7 = [(1, kslope * 1e24 / 1e8), (2, kslope * 2e24 / 1e8), (3, kslope * 3e24 / 1e8), (4, kslope * 4e24 / 1e8)]
# r^3 以 10^24 m^3、T^2 以 10^8 s^2 為單位：T^2 = 2.0, 4.0, 6.0, 8.0
fig7 = graph(r'$r^3$ / $10^{24}$ m$^3$', r'$T^2$ / $10^{8}$ s$^2$', 5, 10, 10, 10, pts7,
             [(2 * i, str(i)) for i in range(0, 6)], [(2 * i, str(2 * i)) for i in range(1, 6)], line=((0, 0), (5, 10)))
mc(g, 2,
   r'下圖顯示某行星的幾顆衞星的 $T^2$ 對 $r^3$ 線圖，$T$ 為周期，$r$ 為軌道半徑。行星的質量是多少？' + GZ3,
   r'The graph shows $T^2$ against $r^3$ for several satellites of a planet, where $T$ is the period and $r$ is the orbital radius. What is the mass of the planet?' + GE3,
   U(Mk, 'kg'), [U(1 / (G * kslope), 'kg'), U(4 * PI ** 2 * kslope / G, 'kg'), U(4 * PI ** 2 / (G * kslope * 1e-8), 'kg')], 'A',
   r'$T^2=\dfrac{4\pi^2}{GM}r^3$，斜率 $=\dfrac{8.0\times10^{8}}{4\times10^{24}}=2.0\times10^{-16}$ s$^2$ m$^{-3}$。$M=\dfrac{4\pi^2}{G\times\text{斜率}}=%s$ kg。B：漏了 $4\pi^2$；C：斜率放錯位置；D：讀斜率時忘記坐標軸的 $10^{8}$。' % sci(Mk),
   r'$T^2=\dfrac{4\pi^2}{GM}r^3$; slope $=\dfrac{8.0\times10^{8}}{4\times10^{24}}=2.0\times10^{-16}$ s$^2$ m$^{-3}$. $M=\dfrac{4\pi^2}{G\times\text{slope}}=%s$ kg. B: $4\pi^2$ omitted; C: the slope put in the wrong place; D: the factor $10^{8}$ on the axis forgotten.' % sci(Mk),
   fig=fig7)

# S8 中：空氣阻力令衞星降至較低軌道
mc(g, 2,
   r'一顆低軌道衞星受稀薄空氣的阻力影響，慢慢降至一條半徑較小的圓形軌道。與原來比較，以下哪些陳述是正確的？\\(1) 速率較大\\(2) 周期較短\\(3) 向心加速度較小',
   r'A satellite in a low orbit is affected by the drag of the thin air and slowly moves into a circular orbit of smaller radius. Compared with before, which of the following statements are correct?\\(1) Its speed is greater.\\(2) Its period is shorter.\\(3) Its centripetal acceleration is smaller.',
   st('12'), [st('2'), st('13'), st('123')], 'B',
   r'$r$ 減小：$v=\sqrt{\dfrac{GM}{r}}$ 增大，(1) 正確；$T^2\propto r^3$，周期縮短，(2) 正確；$a=\dfrac{GM}{r^2}$ 增大，(3) 錯。',
   r'$r$ decreases: $v=\sqrt{\dfrac{GM}{r}}$ increases, (1) correct; $T^2\propto r^3$ so the period is shorter, (2) correct; $a=\dfrac{GM}{r^2}$ increases, (3) wrong.')

# S9 難：r_Y = 2r_X 比較
mc(g, 3,
   r'衞星 X 和 Y 繞地球作圓周運動，Y 的軌道半徑是 X 的 2 倍。以下哪些陳述是正確的？\\(1) $\dfrac{v_X}{v_Y}=\sqrt{2}$\\(2) $\dfrac{T_Y}{T_X}=2\sqrt{2}$\\(3) $\dfrac{a_X}{a_Y}=2$（$a$ 為向心加速度）',
   r'Satellites X and Y move in circles around the Earth. The orbital radius of Y is twice that of X. Which of the following statements are correct?\\(1) $\dfrac{v_X}{v_Y}=\sqrt{2}$\\(2) $\dfrac{T_Y}{T_X}=2\sqrt{2}$\\(3) $\dfrac{a_X}{a_Y}=2$ ($a$ is the centripetal acceleration)',
   st('12'), [st('1'), st('23'), st('123')], 'A',
   r'$v\propto r^{-1/2}$：$\dfrac{v_X}{v_Y}=\sqrt{2}$，(1) 正確。$T\propto r^{3/2}$：$\dfrac{T_Y}{T_X}=2^{3/2}=2\sqrt{2}$，(2) 正確。$a=\dfrac{GM}{r^2}$：$\dfrac{a_X}{a_Y}=4$，(3) 錯。',
   r'$v\propto r^{-1/2}$: $\dfrac{v_X}{v_Y}=\sqrt{2}$, (1) correct. $T\propto r^{3/2}$: $\dfrac{T_Y}{T_X}=2^{3/2}=2\sqrt{2}$, (2) correct. $a=\dfrac{GM}{r^2}$: $\dfrac{a_X}{a_Y}=4$, (3) wrong.')
# 選項 A 答, B=(1), C=(2)(3), D=all —— why 不依字母，OK

# S10 中：近地衞星速率 √(gR)
v10 = (9.81 * RE) ** 0.5
mc(g, 2,
   r'一顆衞星在緊貼地球表面的圓形軌道上運行（不計空氣阻力）。地球表面的重力加速度為 9.81 m s$^{-2}$，地球半徑為 $6.37\times10^{6}$ m。衞星的速率是多少？',
   r'A satellite moves in a circular orbit just above the Earth’s surface (air resistance neglected). The acceleration due to gravity at the surface is 9.81 m s$^{-2}$ and the radius of the Earth is $6.37\times10^{6}$ m. What is the speed of the satellite?',
   U(v10, 'm s$^{-1}$'), [U(9.81 * RE, 'm s$^{-1}$'), U((2 * 9.81 * RE) ** 0.5, 'm s$^{-1}$'), U((9.81 * RE) ** 0.5 / (2 * PI), 'm s$^{-1}$')], 'B',
   r'向心加速度 $=g$：$\dfrac{v^2}{R}=g$，$v=\sqrt{gR}=%s$ m s$^{-1}$。A：沒有開方；C：誤用了 $\sqrt{2gR}$（落體公式）；D：多除了 $2\pi$。' % sci(v10),
   r'The centripetal acceleration equals $g$: $\dfrac{v^2}{R}=g$, $v=\sqrt{gR}=%s$ m s$^{-1}$. A: square root not taken; C: $\sqrt{2gR}$ (a falling-body formula) wrongly used; D: wrongly divided by $2\pi$.' % sci(v10))

# S11 易：加速度方向（圖）
def accel_fig(L):
    b = PIC + r'\fill[gray!15] (0,0) circle (0.9); \draw[thick] (0,0) circle (0.9); \fill (0,0) circle (1.5pt);'
    b += r'\node[below left,inner sep=2pt] at (0,0) {O};'
    b += r'\draw[dashed] (0,0) circle (2.3);'
    x, y = 2.3 * math.cos(math.radians(45)), 2.3 * math.sin(math.radians(45))
    b += r'\fill (%.3f,%.3f) rectangle (%.3f,%.3f);' % (x - 0.08, y - 0.08, x + 0.08, y + 0.08) + r'\node[left,inner sep=6pt] at (%.3f,%.3f) {S};' % (x, y)
    b += r'\draw[thick,-{Stealth[length=2.2mm]}] (%.3f,%.3f) -- ++(%.3f,%.3f) node[left] {$v$};' % (x, y, -0.8, 0.8)
    # 四個箭咀 A–D
    b += r'\draw[thick,-{Stealth[length=2mm]}] (%.3f,%.3f) -- ++(%.3f,%.3f) node[below right,inner sep=1pt] {A};' % (x, y, -0.7, -0.7)
    b += r'\draw[thick,-{Stealth[length=2mm]}] (%.3f,%.3f) -- ++(%.3f,%.3f) node[right,inner sep=2pt] {B};' % (x, y, 0.7, 0.7)
    b += r'\draw[thick,-{Stealth[length=2mm]}] (%.3f,%.3f) -- ++(%.3f,%.3f) node[right,inner sep=2pt] {C};' % (x, y, 0.8, -0.8)
    b += r'\draw[thick,-{Stealth[length=2mm]}] (%.3f,%.3f) -- ++(0,-0.95) node[below,inner sep=1pt] {D};' % (x, y)
    return b + END

mc(g, 1,
   r'衞星 S 以速率 $v$ 沿圓形軌道繞地球（中心 O）運行，如圖所示。圖中哪一個箭咀表示 S 的加速度方向？',
   r'Satellite S moves around the Earth (centre O) in a circular orbit with speed $v$, as shown. Which arrow in the figure shows the direction of the acceleration of S?',
   'A', ['B', 'C', 'D'], 'A',
   r'衞星作勻速圓周運動，加速度（向心加速度）沿半徑指向圓心 O，即 A。B 指離圓心；C 與速度相反；D 是豎直向下，不指向 O。',
   r'The satellite is in uniform circular motion, so its (centripetal) acceleration points along the radius towards the centre O, i.e. A. B points away from the centre; C is opposite to the velocity; D is vertically downwards, not towards O.',
   **figs(accel_fig))

# S12 中：高度 R 與 3R 的加速度比
mc(g, 2,
   r'衞星 P 和 Q 分別在離地面高度 $R$ 和 $3R$ 處繞地球作圓周運動，$R$ 為地球半徑。P 的向心加速度與 Q 的向心加速度之比是多少？',
   r'Satellites P and Q move in circles around the Earth at heights $R$ and $3R$ above the ground respectively, where $R$ is the radius of the Earth. What is the ratio of the centripetal acceleration of P to that of Q?',
   '4 : 1', ['9 : 1', '3 : 1', '2 : 1'], 'D',
   r'P、Q 與地心的距離為 $2R$ 和 $4R$，$a=\dfrac{GM}{r^2}$：$\dfrac{a_P}{a_Q}=\left(\dfrac{4R}{2R}\right)^2=4$。A：用了高度 $R$ 和 $3R$ 計算；B：用高度且沒有平方；C：沒有平方。',
   r'P and Q are $2R$ and $4R$ from the Earth’s centre. $a=\dfrac{GM}{r^2}$: $\dfrac{a_P}{a_Q}=\left(\dfrac{4R}{2R}\right)^2=4$. A: the heights $R$ and $3R$ used; B: heights used and not squared; C: not squared.')

# S13 難：周期 2 小時的衞星高度（利用同步衞星數據）
r13 = 4.22e7 * (2 / 24) ** (2 / 3)
h13 = r13 - RE
mc(g, 3,
   r'同步衞星的軌道半徑為 $4.22\times10^{7}$ m。一顆偵察衞星繞地球運行的周期為 2.0 小時。地球半徑為 $6.37\times10^{6}$ m。偵察衞星離地面的高度約是多少？',
   r'The orbital radius of a geostationary satellite is $4.22\times10^{7}$ m. A reconnaissance satellite orbits the Earth with a period of 2.0 hours. The radius of the Earth is $6.37\times10^{6}$ m. What is the approximate height of the reconnaissance satellite above the ground?',
   U(h13, 'm'), [U(r13, 'm'), U(4.22e7 * (2 / 24) - 0, 'm'), U(4.22e7 * (2 / 24) ** 1.5, 'm')], 'C',
   r'$T^2\propto r^3$：$r=4.22\times10^{7}\times\left(\dfrac{2.0}{24}\right)^{2/3}=%s$ m，$h=r-R=%s$ m。A：沒有減去地球半徑；B：誤用 $r\propto T$；D：指數用錯（$\dfrac{3}{2}$）。' % (sci(r13), sci(h13)),
   r'$T^2\propto r^3$: $r=4.22\times10^{7}\times\left(\dfrac{2.0}{24}\right)^{2/3}=%s$ m, $h=r-R=%s$ m. A: the Earth’s radius not subtracted; B: wrongly uses $r\propto T$; D: wrong power ($\dfrac{3}{2}$).' % (sci(r13), sci(h13)))

# S14 易：哪些與衞星質量無關
mc(g, 1,
   r'一顆衞星在固定半徑的圓形軌道上繞地球運行。以下哪些物理量與衞星的質量無關？\\(1) 速率\\(2) 周期\\(3) 所需的向心力',
   r'A satellite moves around the Earth in a circular orbit of fixed radius. Which of the following quantities do NOT depend on the mass of the satellite?\\(1) speed\\(2) period\\(3) the centripetal force needed',
   st('12'), [st('1'), st('3'), st('123')], 'D',
   r'$\dfrac{GMm}{r^2}=\dfrac{mv^2}{r}$ 中 $m$ 消去，$v=\sqrt{\dfrac{GM}{r}}$、$T=\dfrac{2\pi r}{v}$ 都與 $m$ 無關，(1)(2) 正確。向心力 $=\dfrac{GMm}{r^2}\propto m$，(3) 錯。',
   r'In $\dfrac{GMm}{r^2}=\dfrac{mv^2}{r}$, $m$ cancels, so $v=\sqrt{\dfrac{GM}{r}}$ and $T=\dfrac{2\pi r}{v}$ do not depend on $m$: (1), (2) correct. The centripetal force $=\dfrac{GMm}{r^2}\propto m$: (3) wrong.')

# S15 中：角速度
r15 = 1.8e7
w15 = (GM / r15 ** 3) ** 0.5
mc(g, 2,
   r'一顆衞星以半徑 $1.8\times10^{7}$ m 的圓形軌道繞地球運行。衞星的角速度是多少？' + GZ2,
   r'A satellite moves around the Earth in a circular orbit of radius $1.8\times10^{7}$ m. What is the angular velocity of the satellite?' + GE2,
   U(w15, r'rad s$^{-1}$'), ['$%s$ rad s$^{-1}$' % sf((GM / r15 ** 2) ** 0.5), U(GM / r15 ** 3, r'rad s$^{-1}$'), U(w15 / (2 * PI), r'rad s$^{-1}$')], 'A',
   r'$\dfrac{GMm}{r^2}=m\omega^2r$，$\omega=\sqrt{\dfrac{GM}{r^3}}=%s$ rad s$^{-1}$。B：$r$ 的指數用錯；C：沒有開方；D：多除了 $2\pi$（那是每秒轉的圈數）。' % sci(w15),
   r'$\dfrac{GMm}{r^2}=m\omega^2r$, $\omega=\sqrt{\dfrac{GM}{r^3}}=%s$ rad s$^{-1}$. B: wrong power of $r$; C: square root not taken; D: wrongly divided by $2\pi$ (that is revolutions per second).' % sci(w15))

# S16 中：周期 64 倍 → 速率
mc(g, 2,
   r'衞星 P 繞地球運行的速率為 $v$。衞星 Q 的周期是 P 的 64 倍。Q 的速率是多少？',
   r'Satellite P orbits the Earth with speed $v$. The period of satellite Q is 64 times that of P. What is the speed of Q?',
   r'$\dfrac{v}{4}$', [r'$\dfrac{v}{64}$', r'$\dfrac{v}{16}$', r'$\dfrac{v}{8}$'], 'C',
   r'$T\propto r^{3/2}$，周期 64 倍則 $r$ 為 $64^{2/3}=16$ 倍；$v\propto\dfrac{1}{\sqrt{r}}$，所以 $v_Q=\dfrac{v}{4}$。A：誤以為 $v\propto\dfrac{1}{T}$；B：把 $r$ 的倍數當作 $v$ 的倍數；D：誤用 $r\propto T$（$r$ 為 64 倍）。',
   r'$T\propto r^{3/2}$, so 64 times the period means $r$ is $64^{2/3}=16$ times; $v\propto\dfrac{1}{\sqrt{r}}$, so $v_Q=\dfrac{v}{4}$. A: wrongly assumes $v\propto\dfrac{1}{T}$; B: the factor of $r$ used as the factor of $v$; D: wrongly uses $r\propto T$ ($r$ 64 times).')
Q[-1]['why_zh'] = r'$T\propto r^{3/2}$，周期 64 倍則 $r$ 為 $64^{2/3}=16$ 倍；$v\propto\dfrac{1}{\sqrt{r}}$，所以 $v_Q=\dfrac{v}{4}$。A：誤以為 $v\propto\dfrac{1}{T}$；B：把 $r$ 的倍數當作 $v$ 的倍數；D：誤用 $r\propto T$（$r$ 為 64 倍）。'
Q[-1]['why_en'] = r'$T\propto r^{3/2}$, so 64 times the period means $r$ is $64^{2/3}=16$ times; $v\propto\dfrac{1}{\sqrt{r}}$, so $v_Q=\dfrac{v}{4}$. A: wrongly assumes $v\propto\dfrac{1}{T}$; B: the factor of $r$ used as the factor of $v$; D: wrongly uses $r\propto T$ ($r$ 64 times).'

# S17 難：月球探測器周期
Mm_, Rm_ = 7.35e22, 1.74e6
r17 = Rm_ + 5.0e4
T17 = 2 * PI * (r17 ** 3 / (G * Mm_)) ** 0.5
mc(g, 3,
   r'一部探測器在月球表面上空 50 km 處沿圓形軌道繞月球運行。月球的質量為 $7.35\times10^{22}$ kg，半徑為 $1.74\times10^{6}$ m。探測器的周期約是多少？' + GZ3,
   r'A probe moves in a circular orbit 50 km above the surface of the Moon. The mass of the Moon is $7.35\times10^{22}$ kg and its radius is $1.74\times10^{6}$ m. What is the approximate period of the probe?' + GE3,
   sf(T17 / 60, 3) + ' min', [sf(2 * PI * ((5.0e4) ** 3 / (G * Mm_)) ** 0.5 / 60, 3) + ' min', sf(2 * PI * (r17 ** 3 / (G * Mm_ * 81)) ** 0.5 / 60, 3) + ' min', sf(2 * PI * ((Rm_ + 5.0e7) ** 3 / (G * Mm_)) ** 0.5 / 3600, 3) + ' h'], 'B',
   r'$r=1.74\times10^{6}+5.0\times10^{4}=1.79\times10^{6}$ m，$T=2\pi\sqrt{\dfrac{r^3}{GM}}=%s$ s $=%s$ min。A：以高度作 $r$；C：誤用了地球質量（約為月球的 81 倍）；D：把 50 km 換算成 $5.0\times10^{7}$ m。' % (sf(T17), sf(T17 / 60)),
   r'$r=1.74\times10^{6}+5.0\times10^{4}=1.79\times10^{6}$ m, $T=2\pi\sqrt{\dfrac{r^3}{GM}}=%s$ s $=%s$ min. A: the height used as $r$; C: the Earth’s mass (about 81 times the Moon’s) wrongly used; D: 50 km wrongly converted to $5.0\times10^{7}$ m.' % (sf(T17), sf(T17 / 60)))
# 選項 A=h, B 答, C=81M, D=單位錯 —— why 對應

# =====================================================================
# SQ：同步衞星（20 題）
# =====================================================================
g = 'geo'
t1 = DAY
r1 = RG
h1 = r1 - RE

# GQ1 易：條件 + r + h
sq(g, 1,
   r'通訊衞星通常是同步衞星。' + GZ,
   r'Communication satellites are usually geostationary satellites.' + GE,
   [P(2, 2, r'除了周期為 24 小時外，寫出同步衞星須符合的兩個條件。', r'Apart from having a period of 24 hours, state TWO conditions that a geostationary satellite must satisfy.',
      r'在赤道正上空（軌道在赤道平面上）運行 \quad 1\\運行方向與地球自轉方向相同（由西向東） \quad 1',
      r'It moves directly above the equator (orbit in the equatorial plane). \quad 1\\It moves in the same direction as the Earth’s rotation (west to east). \quad 1', '1+1'),
    P(3, 4, r'計算同步衞星的軌道半徑。', r'Calculate the orbital radius of a geostationary satellite.',
      r'$\dfrac{GMm}{r^2}=mr\left(\dfrac{2\pi}{T}\right)^2$ \quad 1M\\$r^3=\dfrac{(6.67\times10^{-11})(5.97\times10^{24})(86\,400)^2}{4\pi^2}$ \quad 1M\\$r=%s$ m \quad 1A' % sci(r1),
      r'$\dfrac{GMm}{r^2}=mr\left(\dfrac{2\pi}{T}\right)^2$ \quad 1M\\$r^3=\dfrac{(6.67\times10^{-11})(5.97\times10^{24})(86\,400)^2}{4\pi^2}$ \quad 1M\\$r=%s$ m \quad 1A' % sci(r1), '1M+1M+1A'),
    P(1, 2, r'求衞星離地面的高度，答案以 km 表示。', r'Find the height of the satellite above the ground in km.',
      r'$h=r-R=%s$ km \quad 1A' % sci(h1 / 1e3), r'$h=r-R=%s$ km \quad 1A' % sci(h1 / 1e3), '1A')])

# GQ2 中：地面站與衞星（俯視圖）
v2s = 2 * PI * 4.22e7 / DAY
v2g = 2 * PI * RE / DAY
r2n = 4.30e7
T2n = DAY * (4.30e7 / 4.22e7) ** 1.5
sq(g, 2,
   r'圖中從北極上空俯視地球（中心 O）。G 是赤道上的一個地面站，同步衞星 S 在 G 的正上空，軌道半徑為 $4.22\times10^{7}$ m。地球半徑為 $6.37\times10^{6}$ m。',
   r'The figure shows the Earth (centre O) viewed from above the North Pole. G is a ground station on the equator and the geostationary satellite S is directly above G. The orbital radius of S is $4.22\times10^{7}$ m. The radius of the Earth is $6.37\times10^{6}$ m.',
   [P(2, 3, r'計算 S 的速率。', r'Calculate the speed of S.',
      r'$v=\dfrac{2\pi r}{T}=\dfrac{2\pi(4.22\times10^{7})}{24\times3600}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % sci(v2s),
      r'$v=\dfrac{2\pi r}{T}=\dfrac{2\pi(4.22\times10^{7})}{24\times3600}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % sci(v2s), '1M+1A'),
    P(1, 2, r'計算 G 因地球自轉而具有的速率。', r'Calculate the speed of G due to the Earth’s rotation.',
      r'$v=\dfrac{2\pi(6.37\times10^{6})}{86\,400}=%s$ m s$^{-1}$ \quad 1A' % sf(v2g), r'$v=\dfrac{2\pi(6.37\times10^{6})}{86\,400}=%s$ m s$^{-1}$ \quad 1A' % sf(v2g), '1A'),
    P(3, 4, r'工程師把 S 移到半徑 $4.30\times10^{7}$ m 的赤道軌道上（運行方向不變）。G 的天線原本固定指向 S。預測天線是否仍可一直接收 S 的訊號而無須轉動。計算 S 的新周期以支持你的答案。',
      r'Engineers move S to an equatorial orbit of radius $4.30\times10^{7}$ m (same direction of motion). The antenna at G was fixed, pointing at S. Predict whether the antenna can still receive signals from S all the time without turning. Calculate the new period of S to support your answer.',
      r'$T^{\prime}=24\times\left(\dfrac{4.30}{4.22}\right)^{3/2}$ \quad 1M\\$=%s$ h \quad 1A\\周期大於 24 小時，S 相對地面向西漂移，不再停在 G 正上空，固定天線不能一直接收訊號。 \quad 1' % sf(T2n / 3600),
      r'$T^{\prime}=24\times\left(\dfrac{4.30}{4.22}\right)^{3/2}$ \quad 1M\\$=%s$ h \quad 1A\\The period is longer than 24 h, so S drifts westwards relative to the ground and no longer stays above G; the fixed antenna cannot receive signals all the time. \quad 1' % sf(T2n / 3600), '1M+1A+1')],
   **figs(earth_top, ro=2.4, sats=[(50, 'S', 'above right')], ground=[(50, 'G')], radial=50))

# GQ3 中：推導 + 計算 + 氣象衞星局限
sq(g, 2,
   r'一顆氣象衞星是同步衞星，質量為 $m$，在半徑為 $r$ 的圓形軌道上運行。地球的質量為 $M$，衞星的周期為 $T$。' + GZ,
   r'A weather satellite is a geostationary satellite of mass $m$ moving in a circular orbit of radius $r$. The mass of the Earth is $M$ and the period of the satellite is $T$.' + GE,
   [P(2, 3, r'證明 $r^3=\dfrac{GMT^2}{4\pi^2}$。', r'Show that $r^3=\dfrac{GMT^2}{4\pi^2}$.',
      r'引力提供向心力：$\dfrac{GMm}{r^2}=m\omega^2r$ \quad 1M\\$\omega=\dfrac{2\pi}{T}$，所以 $\dfrac{GM}{r^2}=\dfrac{4\pi^2r}{T^2}$，即 $r^3=\dfrac{GMT^2}{4\pi^2}$ \quad 1',
      r'Gravity provides the centripetal force: $\dfrac{GMm}{r^2}=m\omega^2r$ \quad 1M\\$\omega=\dfrac{2\pi}{T}$, so $\dfrac{GM}{r^2}=\dfrac{4\pi^2r}{T^2}$, i.e. $r^3=\dfrac{GMT^2}{4\pi^2}$ \quad 1', '1M+1'),
    P(2, 3, r'計算衞星離地面的高度。', r'Calculate the height of the satellite above the ground.',
      r'$r=\left[\dfrac{(6.67\times10^{-11})(5.97\times10^{24})(86\,400)^2}{4\pi^2}\right]^{1/3}=%s$ m \quad 1M\\$h=r-R=%s$ m \quad 1A' % (sci(RG), sci(RG - RE)),
      r'$r=\left[\dfrac{(6.67\times10^{-11})(5.97\times10^{24})(86\,400)^2}{4\pi^2}\right]^{1/3}=%s$ m \quad 1M\\$h=r-R=%s$ m \quad 1A' % (sci(RG), sci(RG - RE)), '1M+1A'),
    P(2, 3, r'解釋為何這顆衞星不適合用作觀測北極的天氣。', r'Explain why this satellite is not suitable for monitoring the weather at the North Pole.',
      r'同步衞星一直在赤道上空 \quad 1\\北極在很斜的角度上（接近或在衞星「地平線」之外），衞星看不清（或看不到）北極 \quad 1',
      r'A geostationary satellite always stays above the equator. \quad 1\\The North Pole is seen at a very oblique angle (near or beyond the satellite’s horizon), so it cannot be observed clearly (or at all). \quad 1', '1+1')])

# GQ4 中：數據表，找出同步衞星及填表
rows4 = [(r'衞星' if True else '', ['A', 'B', 'C'])]
rA, TA = 2.66e7, 24 * (2.66e7 / RG) ** 1.5
rC = RG * (36 / 24) ** (2 / 3)
def tab4(L):
    h = {'zh': ('衞星', '軌道半徑 / m', '周期 / h', '運行方向'), 'en': ('satellite', 'orbital radius / m', 'period / h', 'direction')}[L]
    dz = {'zh': ('由西向東', '由東向西', '由西向東'), 'en': ('west to east', 'east to west', 'west to east')}[L]
    return table([(h[0], ['P', 'Q', 'R']), (h[1], [S(2.66e7), S(4.22e7), r'$x$']), (h[2], ['12.0', '24.0', '36.0']), (h[3], list(dz))], cw=2.6, hw=3.0)
xR = 4.22e7 * (36 / 24) ** (2 / 3)
sq(g, 2,
   r'下表列出三顆在赤道平面上繞地球作圓周運動的衞星 P、Q 和 R 的數據。',
   r'The table shows data for three satellites P, Q and R moving in circles around the Earth in the equatorial plane.',
   [P(2, 2, r'這三顆衞星中有沒有同步衞星？解釋你的答案。', r'Is any of the three satellites a geostationary satellite? Explain your answer.',
      r'沒有。 \quad 1\\Q 的周期雖為 24 小時，但運行方向由東向西，與地球自轉方向相反，不能停在同一點上空；P、R 的周期不是 24 小時。 \quad 1',
      r'No. \quad 1\\Although Q has a period of 24 h, it moves from east to west, opposite to the Earth’s rotation, so it cannot stay above the same point; P and R do not have a period of 24 h. \quad 1', '1+1'),
    P(1, 2, r'利用 P 和 Q 的數據，證明 $\dfrac{T^2}{r^3}$ 對兩顆衞星大致相同。', r'Use the data for P and Q to show that $\dfrac{T^2}{r^3}$ is roughly the same for both satellites.',
      r'P：$\dfrac{12.0^2}{(2.66\times10^{7})^3}=%s$ h$^2$ m$^{-3}$；Q：$\dfrac{24.0^2}{(4.22\times10^{7})^3}=%s$ h$^2$ m$^{-3}$，兩者大致相同。 \quad 1' % (sci(144 / 2.66e7 ** 3), sci(576 / 4.22e7 ** 3)),
      r'P: $\dfrac{12.0^2}{(2.66\times10^{7})^3}=%s$ h$^2$ m$^{-3}$; Q: $\dfrac{24.0^2}{(4.22\times10^{7})^3}=%s$ h$^2$ m$^{-3}$, roughly the same. \quad 1' % (sci(144 / 2.66e7 ** 3), sci(576 / 4.22e7 ** 3)), '1'),
    P(2, 3, r'求表中的 $x$。', r'Find $x$ in the table.',
      r'$\dfrac{x^3}{(4.22\times10^{7})^3}=\left(\dfrac{36.0}{24.0}\right)^2$ \quad 1M\\$x=%s$ m \quad 1A' % sci(xR),
      r'$\dfrac{x^3}{(4.22\times10^{7})^3}=\left(\dfrac{36.0}{24.0}\right)^2$ \quad 1M\\$x=%s$ m \quad 1A' % sci(xR), '1M+1A')],
   **{'fig_zh': tab4('zh'), 'fig_en': tab4('en')})

# GQ5 難：某行星的同步軌道
M5, T5h, R5 = 1.02e26, 16.1, 2.48e7
r5 = (G * M5 * (T5h * 3600) ** 2 / (4 * PI ** 2)) ** (1 / 3)
h5 = r5 - R5
v5 = 2 * PI * r5 / (T5h * 3600)
vg5 = (G * M5 / r5) ** 0.5
sq(g, 3,
   r'某行星的質量為 $1.02\times10^{26}$ kg，半徑為 $2.48\times10^{7}$ m，自轉周期為 16.1 小時。科學家計劃發射一顆衞星，使它一直停留在該行星赤道上某點的正上空。' + GZ3,
   r'A planet has a mass of $1.02\times10^{26}$ kg, a radius of $2.48\times10^{7}$ m and a rotation period of 16.1 hours. Scientists plan to launch a satellite that stays directly above a point on the planet’s equator all the time.' + GE3,
   [P(3, 4, r'計算衞星的軌道半徑。', r'Calculate the orbital radius of the satellite.',
      r'$T=16.1\times3600=%s$ s \quad 1M\\$r^3=\dfrac{GMT^2}{4\pi^2}=\dfrac{(6.67\times10^{-11})(1.02\times10^{26})(%s)^2}{4\pi^2}$ \quad 1M\\$r=%s$ m \quad 1A' % (sci(T5h * 3600), sci(T5h * 3600), sci(r5)),
      r'$T=16.1\times3600=%s$ s \quad 1M\\$r^3=\dfrac{GMT^2}{4\pi^2}=\dfrac{(6.67\times10^{-11})(1.02\times10^{26})(%s)^2}{4\pi^2}$ \quad 1M\\$r=%s$ m \quad 1A' % (sci(T5h * 3600), sci(T5h * 3600), sci(r5)), '1M+1M+1A'),
    P(1, 2, r'求衞星離行星表面的高度。', r'Find the height of the satellite above the planet’s surface.',
      r'$h=%s-2.48\times10^{7}=%s$ m \quad 1A' % (sci(r5), sci(h5)), r'$h=%s-2.48\times10^{7}=%s$ m \quad 1A' % (sci(r5), sci(h5)), '1A'),
    P(2, 3, r'用兩種方法計算衞星的速率，並說明結果是否一致。', r'Calculate the speed of the satellite by two methods and state whether the results agree.',
      r'$v=\dfrac{2\pi r}{T}=%s$ m s$^{-1}$ \quad 1A\\$v=\sqrt{\dfrac{GM}{r}}=%s$ m s$^{-1}$，兩者一致 \quad 1A' % (sci(v5), sci(vg5)),
      r'$v=\dfrac{2\pi r}{T}=%s$ m s$^{-1}$ \quad 1A\\$v=\sqrt{\dfrac{GM}{r}}=%s$ m s$^{-1}$; they agree \quad 1A' % (sci(v5), sci(vg5)), '1A+1A')])
assert sci(v5) == sci(vg5)

# GQ6 難：覆蓋範圍（切線圖）
th6 = math.degrees(math.acos(RE / RG))
sq(g, 3,
   r'圖中從北極上空俯視地球（中心 O，半徑 $R=6.37\times10^{6}$ m）。同步衞星 S 的軌道半徑 $r=4.22\times10^{7}$ m。SP 和 SQ 是由 S 到地球表面的切線，P 和 Q 在赤道上。赤道上只有在 P 與 Q 之間（靠近 S 的一邊）的地方可以直接接收 S 的訊號。',
   r'The figure shows the Earth (centre O, radius $R=6.37\times10^{6}$ m) viewed from above the North Pole. The geostationary satellite S has an orbital radius $r=4.22\times10^{7}$ m. SP and SQ are tangents from S to the Earth’s surface, with P and Q on the equator. Only places on the equator between P and Q (on the side facing S) can receive signals from S directly.',
   [P(2, 3, r'求圖中的角 $\theta$。', r'Find the angle $\theta$ in the figure.',
      r'$\cos\theta=\dfrac{R}{r}=\dfrac{6.37\times10^{6}}{4.22\times10^{7}}$ \quad 1M\\$\theta=%s^\circ$ \quad 1A' % sf(th6),
      r'$\cos\theta=\dfrac{R}{r}=\dfrac{6.37\times10^{6}}{4.22\times10^{7}}$ \quad 1M\\$\theta=%s^\circ$ \quad 1A' % sf(th6), '1M+1A'),
    P(2, 3, r'要令赤道上每一處都可直接接收最少一顆同步衞星的訊號，最少需要多少顆同步衞星？解釋你的答案。', r'What is the minimum number of geostationary satellites needed so that every place on the equator can receive signals directly from at least one of them? Explain your answer.',
      r'每顆衞星覆蓋赤道 $2\theta=%s^\circ$ \quad 1M\\$\dfrac{360^\circ}{%s^\circ}=%s$，所以最少需要 3 顆 \quad 1A' % (sf(2 * th6), sf(2 * th6), sf(360 / (2 * th6))),
      r'Each satellite covers $2\theta=%s^\circ$ of the equator \quad 1M\\$\dfrac{360^\circ}{%s^\circ}=%s$, so at least 3 satellites are needed \quad 1A' % (sf(2 * th6), sf(2 * th6), sf(360 / (2 * th6))), '1M+1A'),
    P(1, 2, r'解釋為何同步衞星不能為南北兩極附近的地方提供訊號。', r'Explain why geostationary satellites cannot provide signals to places near the North and South Poles.',
      r'同步衞星都在赤道上空，兩極附近的地方在衞星的「地平線」以外（被地球本身擋住），訊號不能直接到達。 \quad 1',
      r'All geostationary satellites are above the equator; places near the poles lie beyond the satellites’ horizon (blocked by the Earth itself), so signals cannot reach them directly. \quad 1', '1')],
   **figs(coverage))
assert math.ceil(360 / (2 * th6)) == 3

# GQ7 中：訊號延遲
h7 = RG - RE
c7 = 3.00e8
t7 = 4 * float(sci(h7).replace(r'\times10^{', 'e').replace('}', '')) / c7
sq(g, 2,
   r'兩個在赤道上、相距不遠的地面站 X 和 Y 透過同一顆同步衞星通話：X 發出的無線電訊號先到達衞星，衞星再把訊號送到 Y。無線電訊號的速率為 $3.00\times10^{8}$ m s$^{-1}$。' + GZ,
   r'Two ground stations X and Y on the equator, not far apart, communicate through the same geostationary satellite: a radio signal from X goes up to the satellite, which sends it down to Y. The speed of radio signals is $3.00\times10^{8}$ m s$^{-1}$.' + GE,
   [P(2, 3, r'計算同步衞星離地面的高度。', r'Calculate the height of the geostationary satellite above the ground.',
      r'$r=\left[\dfrac{GMT^2}{4\pi^2}\right]^{1/3}=%s$ m \quad 1M\\$h=r-R=%s$ m \quad 1A' % (sci(RG), sci(h7)),
      r'$r=\left[\dfrac{GMT^2}{4\pi^2}\right]^{1/3}=%s$ m \quad 1M\\$h=r-R=%s$ m \quad 1A' % (sci(RG), sci(h7)), '1M+1A'),
    P(2, 3, r'X 的人說話，Y 的人回答，回答的聲音經同一途徑傳回 X。假設兩站都在衞星正下方附近，估算 X 的人說完話後最少要等多久才聽到回答（不計人反應所需的時間）。', r'A person at X speaks and a person at Y replies; the reply returns to X by the same route. Assuming both stations are almost directly below the satellite, estimate the minimum time a person at X must wait after speaking before hearing the reply (ignore the reaction time of the people).',
      r'訊號共走 4 次高度：$t=\dfrac{4h}{v}=\dfrac{4(%s)}{3.00\times10^{8}}$ \quad 1M\\$=%s$ s \quad 1A' % (sci(h7), sf(t7)),
      r'The signals travel the height 4 times: $t=\dfrac{4h}{v}=\dfrac{4(%s)}{3.00\times10^{8}}$ \quad 1M\\$=%s$ s \quad 1A' % (sci(h7), sf(t7)), '1M+1A'),
    P(1, 2, r'實際的等候時間比 (b) 的答案長。提出一個原因。', r'The actual waiting time is longer than the answer to (b). Suggest one reason.',
      r'地面站不在衞星正下方，訊號走的距離比高度長（或：訊號在地面網絡／器材中處理需時）。 \quad 1',
      r'The stations are not directly below the satellite, so the signal path is longer than the height (or: time is needed to process the signal in the equipment / ground network). \quad 1', '1')])

# GQ8 中：受力計算 + 解釋
m8 = 1200
a8 = WG ** 2 * RG
F8g = GM * m8 / RG ** 2
sq(g, 2,
   r'一顆質量為 1200 kg 的同步衞星在半徑 $4.22\times10^{7}$ m 的軌道上運行。' + GZ2,
   r'A geostationary satellite of mass 1200 kg moves in an orbit of radius $4.22\times10^{7}$ m.' + GE2,
   [P(1, 2, r'計算衞星的角速度。', r'Calculate the angular velocity of the satellite.',
      r'$\omega=\dfrac{2\pi}{86\,400}=%s$ rad s$^{-1}$ \quad 1A' % sci(WG), r'$\omega=\dfrac{2\pi}{86\,400}=%s$ rad s$^{-1}$ \quad 1A' % sci(WG), '1A'),
    P(2, 3, r'利用 (a) 的答案計算衞星所需的向心力。', r'Use the answer to (a) to calculate the centripetal force needed by the satellite.',
      r'$F=m\omega^2r=(1200)(%s)^2(4.22\times10^{7})$ \quad 1M\\$=%s$ N \quad 1A' % (sci(WG), sf(m8 * WG ** 2 * 4.22e7)),
      r'$F=m\omega^2r=(1200)(%s)^2(4.22\times10^{7})$ \quad 1M\\$=%s$ N \quad 1A' % (sci(WG), sf(m8 * WG ** 2 * 4.22e7)), '1M+1A'),
    P(1, 2, r'計算地球對衞星的引力。', r'Calculate the gravitational force of the Earth on the satellite.',
      r'$F=\dfrac{GMm}{r^2}=\dfrac{(6.67\times10^{-11})(5.97\times10^{24})(1200)}{(4.22\times10^{7})^2}=%s$ N \quad 1A' % sf(GM * m8 / 4.22e7 ** 2),
      r'$F=\dfrac{GMm}{r^2}=\dfrac{(6.67\times10^{-11})(5.97\times10^{24})(1200)}{(4.22\times10^{7})^2}=%s$ N \quad 1A' % sf(GM * m8 / 4.22e7 ** 2), '1A'),
    P(2, 2, r'比較 (b) 和 (c) 的答案。由此解釋為何衞星無須開動引擎也可留在軌道上。', r'Compare the answers to (b) and (c). Hence explain why the satellite can stay in orbit without using its engines.',
      r'兩者大致相等 \quad 1\\地球的引力剛好提供衞星作圓周運動所需的向心力，所以無須其他力。 \quad 1',
      r'They are approximately equal. \quad 1\\The Earth’s gravity provides exactly the centripetal force needed for the circular motion, so no other force is needed. \quad 1', '1+1')])

# GQ9 易：糾正錯誤觀念
sq(g, 1,
   r'一名學生說：「同步衞星停在天空中不動，所以它所受的合力為零。」',
   r'A student says, “A geostationary satellite stays still in the sky, so the net force acting on it is zero.”',
   [P(2, 2, r'解釋為何這名學生的說法不正確。', r'Explain why the student’s statement is incorrect.',
      r'衞星只是相對地面靜止，它其實繞地心作勻速圓周運動 \quad 1\\速度方向不斷改變，有向心加速度，所以合力不為零 \quad 1',
      r'The satellite is only at rest relative to the ground; it actually moves in uniform circular motion about the Earth’s centre. \quad 1\\The direction of its velocity keeps changing, so it has a centripetal acceleration and the net force is not zero. \quad 1', '1+1'),
    P(1, 1, r'衞星所受的合力由甚麼提供？合力指向哪裏？', r'What provides the net force on the satellite? In which direction does it act?',
      r'地球的引力，指向地心。 \quad 1', r'The gravitational force of the Earth, towards the Earth’s centre. \quad 1', '1'),
    P(1, 1, r'寫出同步衞星繞地球一周所需的時間，以秒表示。', r'State the time taken by a geostationary satellite to go round the Earth once, in seconds.',
      r'$24\times3600=86\,400$ s \quad 1', r'$24\times3600=86\,400$ s \quad 1', '1')])

# GQ10 中：由同步軌道求行星質量及密度（原為地球 4.22e7 m、24 h，與 B10-b4 MC 重複，改為行星 Y）
r10, T10, R10 = 3.00e7, 12.0 * 3600, 7.00e6
M10 = 4 * PI ** 2 * r10 ** 3 / (G * T10 ** 2)
rho10 = M10 / (4 / 3 * PI * R10 ** 3)
sq(g, 2,
   r'天文學家測得行星 Y 的同步衞星的軌道半徑為 $3.00\times10^{7}$ m，周期為 12.0 小時（等於 Y 的自轉周期）。行星 Y 的半徑為 $7.00\times10^{6}$ m。' + GZ3,
   r'Astronomers measure the orbital radius of a synchronous satellite of planet Y to be $3.00\times10^{7}$ m with a period of 12.0 hours (equal to the rotation period of Y). The radius of planet Y is $7.00\times10^{6}$ m.' + GE3,
   [P(3, 4, r'由這些數據計算行星 Y 的質量。', r'Calculate the mass of planet Y from these data.',
      r'$\dfrac{GMm}{r^2}=\dfrac{4\pi^2mr}{T^2}$ \quad 1M\\$M=\dfrac{4\pi^2r^3}{GT^2}=\dfrac{4\pi^2(3.00\times10^{7})^3}{(6.67\times10^{-11})(43\,200)^2}$ \quad 1M\\$=%s$ kg \quad 1A' % sci(M10),
      r'$\dfrac{GMm}{r^2}=\dfrac{4\pi^2mr}{T^2}$ \quad 1M\\$M=\dfrac{4\pi^2r^3}{GT^2}=\dfrac{4\pi^2(3.00\times10^{7})^3}{(6.67\times10^{-11})(43\,200)^2}$ \quad 1M\\$=%s$ kg \quad 1A' % sci(M10), '1M+1M+1A'),
    P(2, 3, r'把行星 Y 視為均勻球體，估算它的平均密度。（球體體積 $=\dfrac{4}{3}\pi R^3$）', r'Treating planet Y as a uniform sphere, estimate its average density. (Volume of a sphere $=\dfrac{4}{3}\pi R^3$)',
      r'$\rho=\dfrac{M}{\frac{4}{3}\pi R^3}=\dfrac{%s}{\frac{4}{3}\pi(7.00\times10^{6})^3}$ \quad 1M\\$=%s$ kg m$^{-3}$ \quad 1A' % (sci(M10), sci(rho10)),
      r'$\rho=\dfrac{M}{\frac{4}{3}\pi R^3}=\dfrac{%s}{\frac{4}{3}\pi(7.00\times10^{6})^3}$ \quad 1M\\$=%s$ kg m$^{-3}$ \quad 1A' % (sci(M10), sci(rho10)), '1M+1A'),
    P(1, 2, r'解釋為何計算行星 Y 的質量時不需要知道衞星的質量。', r'Explain why the mass of the satellite is not needed in calculating the mass of planet Y.',
      r'衞星質量 $m$ 在方程兩邊同時出現而消去。 \quad 1', r'The satellite’s mass $m$ appears on both sides of the equation and cancels. \quad 1', '1')])

# GQ11 難：略低於同步軌道的衞星漂移
r11 = 4.00e7
T11 = 24 * (r11 / 4.22e7) ** 1.5
Trel = 1 / (1 / T11 - 1 / 24)
sq(g, 3,
   r'一顆衞星在赤道平面上沿地球自轉方向運行，軌道半徑為 $4.00\times10^{7}$ m。同步衞星的軌道半徑為 $4.22\times10^{7}$ m。',
   r'A satellite moves in the equatorial plane in the direction of the Earth’s rotation, with an orbital radius of $4.00\times10^{7}$ m. The orbital radius of a geostationary satellite is $4.22\times10^{7}$ m.',
   [P(2, 3, r'計算這顆衞星的周期，答案以小時表示。', r'Calculate the period of this satellite in hours.',
      r'$\dfrac{T^2}{24^2}=\left(\dfrac{4.00}{4.22}\right)^3$ \quad 1M\\$T=%s$ h \quad 1A' % sf(T11),
      r'$\dfrac{T^2}{24^2}=\left(\dfrac{4.00}{4.22}\right)^3$ \quad 1M\\$T=%s$ h \quad 1A' % sf(T11), '1M+1A'),
    P(1, 2, r'從赤道上的地面看，衞星慢慢向東還是向西移動？解釋你的答案。', r'Seen from the ground at the equator, does the satellite slowly move east or west? Explain your answer.',
      r'向東：衞星的周期短於 24 小時，角速度比地球自轉的大，所以超前地面。 \quad 1',
      r'East: its period is shorter than 24 h, so its angular velocity is larger than the Earth’s and it gets ahead of the ground. \quad 1', '1'),
    P(3, 4, r'衞星某時刻在赤道上一點 X 的正上空。計算它要隔多久才再次在 X 的正上空。', r'At a certain moment the satellite is directly above a point X on the equator. Calculate how long it takes before it is directly above X again.',
      r'衞星每小時比地面多轉 $\dfrac{1}{T}-\dfrac{1}{24}$ 周 \quad 1M\\$t=\dfrac{1}{\frac{1}{%s}-\frac{1}{24}}$ \quad 1M\\$=%s$ h（約 %s 日）（答案對 $T$ 的捨入很敏感：用 $T=%s$ h 得約 %s h；接受 %s h 至 %s h） \quad 1A' % (sf(T11, 4), sf(Trel), sf(Trel / 24, 2), sf(T11), sf(1 / (1 / float(sf(T11)) - 1 / 24)), sf(1 / (1 / float(sf(T11)) - 1 / 24)), sf(Trel)),
      r'The satellite gains $\dfrac{1}{T}-\dfrac{1}{24}$ revolution per hour on the ground \quad 1M\\$t=\dfrac{1}{\frac{1}{%s}-\frac{1}{24}}$ \quad 1M\\$=%s$ h (about %s days) (the answer is very sensitive to the rounding of $T$: $T=%s$ h gives about %s h; accept %s h to %s h) \quad 1A' % (sf(T11, 4), sf(Trel), sf(Trel / 24, 2), sf(T11), sf(1 / (1 / float(sf(T11)) - 1 / 24)), sf(1 / (1 / float(sf(T11)) - 1 / 24)), sf(Trel)), '1M+1M+1A')])

# GQ12 易：香港的碟形天線（側視圖）
sq(g, 1,
   r'香港很多家庭用固定的碟形天線接收同步衞星 S 的電視訊號。圖中顯示香港、赤道及 S 的位置（側視，不按比例）。',
   r'Many homes in Hong Kong use fixed satellite dishes to receive TV signals from a geostationary satellite S. The figure shows the positions of Hong Kong, the equator and S (side view, not to scale).',
   [P(2, 2, r'解釋為何天線無須轉動也可一直接收 S 的訊號。', r'Explain why the dishes do not need to turn to receive signals from S all the time.',
      r'S 的周期與地球自轉周期相同（24 小時），方向相同 \quad 1\\所以 S 相對香港靜止，天線方向不用改變 \quad 1',
      r'S has the same period (24 h) and direction of motion as the Earth’s rotation, \quad 1\\so S is stationary relative to Hong Kong and the direction of the dish need not change. \quad 1', '1+1'),
    P(1, 2, r'香港的天線大多指向南方的天空，而不是指向正上方。參考圖解釋原因。', r'Most dishes in Hong Kong point to the southern sky rather than straight up. With reference to the figure, explain why.',
      r'S 在赤道上空，而香港在赤道以北，所以要向南望才指向 S。 \quad 1',
      r'S is above the equator while Hong Kong is north of the equator, so the dish must point south to face S. \quad 1', '1'),
    P(1, 2, r'所有同步衞星都在同一高度。解釋原因。', r'All geostationary satellites are at the same height. Explain why.',
      r'它們的周期都是 24 小時；由 $r^3=\dfrac{GMT^2}{4\pi^2}$，$r$ 只取決於 $M$ 和 $T$，與衞星質量無關，所以軌道半徑（高度）相同。 \quad 1',
      r'They all have a period of 24 h; from $r^3=\dfrac{GMT^2}{4\pi^2}$, $r$ depends only on $M$ and $T$, not on the satellite’s mass, so they have the same orbital radius (height). \quad 1', '1')],
   **figs(hk_dish))

# GQ13 中：同步衞星與月球比較
rM, TM = 3.84e8, 4.22e7
Tmoon = 24 * (3.84e8 / 4.22e7) ** 1.5 / 24
vr = (4.22e7 / 3.84e8) ** 0.5   # v_moon / v_geo
ar = (4.22e7 / 3.84e8) ** 2
sq(g, 2,
   r'同步衞星的軌道半徑為 $4.22\times10^{7}$ m。月球繞地球的軌道（視為圓形）半徑為 $3.84\times10^{8}$ m。',
   r'The orbital radius of a geostationary satellite is $4.22\times10^{7}$ m. The radius of the Moon’s orbit around the Earth (taken as circular) is $3.84\times10^{8}$ m.',
   [P(2, 3, r'利用 $T^2\propto r^3$ 估算月球繞地球的周期，答案以日表示。', r'Use $T^2\propto r^3$ to estimate the period of the Moon around the Earth in days.',
      r'$T_{\text{月}}=1\times\left(\dfrac{3.84\times10^{8}}{4.22\times10^{7}}\right)^{3/2}$ \quad 1M\\$=%s$ 日 \quad 1A' % sf(Tmoon),
      r'$T_{\text{Moon}}=1\times\left(\dfrac{3.84\times10^{8}}{4.22\times10^{7}}\right)^{3/2}$ \quad 1M\\$=%s$ days \quad 1A' % sf(Tmoon), '1M+1A'),
    P(2, 3, r'求月球的速率與同步衞星的速率之比。', r'Find the ratio of the speed of the Moon to that of a geostationary satellite.',
      r'$v\propto\dfrac{1}{\sqrt{r}}$ \quad 1M\\$\dfrac{v_{\text{月}}}{v_{\text{衞}}}=\sqrt{\dfrac{4.22\times10^{7}}{3.84\times10^{8}}}=%s$ \quad 1A' % sf(vr),
      r'$v\propto\dfrac{1}{\sqrt{r}}$ \quad 1M\\$\dfrac{v_{\text{Moon}}}{v_{\text{sat}}}=\sqrt{\dfrac{4.22\times10^{7}}{3.84\times10^{8}}}=%s$ \quad 1A' % sf(vr), '1M+1A'),
    P(1, 2, r'一名學生說：「月球也是一顆同步衞星，因為它一直繞地球運行。」這說法是否正確？解釋你的答案。', r'A student says, “The Moon is also a geostationary satellite because it keeps orbiting the Earth.” Is this correct? Explain your answer.',
      r'不正確：月球的周期（約 27 日）不等於 24 小時，它相對地面會移動（而且軌道不在赤道平面上）。 \quad 1',
      r'Incorrect: the Moon’s period (about 27 days) is not 24 h, so it moves relative to the ground (and its orbit is not in the equatorial plane). \quad 1', '1')])

# GQ14 中：數據表 T 與 r
rows14 = [(1.5, 6.70e6), (3.0, 1.06e7), (6.0, 1.68e7), (12.0, 2.66e7)]
k14s = [T ** 2 / r ** 3 for T, r in rows14]
kk = 144.0 / 2.66e7 ** 3
r14 = (576 / kk) ** (1 / 3)
def tab14(L):
    h = {'zh': ('周期 $T$ / h', '軌道半徑 $r$ / m'), 'en': ('period $T$ / h', 'orbital radius $r$ / m')}[L]
    return table([(h[0], [sf(T, 2) if T < 10 else sf(T, 3) for T, _ in rows14]), (h[1], [S(r) for _, r in rows14])], cw=2.0, hw=3.2)
sq(g, 2,
   r'下表列出四顆繞地球作圓周運動的衞星的周期 $T$ 及軌道半徑 $r$。地球半徑為 $6.37\times10^{6}$ m。',
   r'The table lists the period $T$ and orbital radius $r$ of four satellites moving in circles around the Earth. The radius of the Earth is $6.37\times10^{6}$ m.',
   [P(2, 3, r'利用周期為 1.5 h 及 12.0 h 的兩顆衞星的數據，驗證 $T^2\propto r^3$。', r'Use the data for the satellites with periods 1.5 h and 12.0 h to verify that $T^2\propto r^3$.',
      r'$\dfrac{1.5^2}{(6.70\times10^{6})^3}=%s$ h$^2$ m$^{-3}$ \quad 1M\\$\dfrac{12.0^2}{(2.66\times10^{7})^3}=%s$ h$^2$ m$^{-3}$，大致相同，所以 $T^2\propto r^3$ \quad 1' % (sci(k14s[0]), sci(k14s[3])),
      r'$\dfrac{1.5^2}{(6.70\times10^{6})^3}=%s$ h$^2$ m$^{-3}$ \quad 1M\\$\dfrac{12.0^2}{(2.66\times10^{7})^3}=%s$ h$^2$ m$^{-3}$, roughly equal, so $T^2\propto r^3$ \quad 1' % (sci(k14s[0]), sci(k14s[3])), '1M+1'),
    P(2, 3, r'由表中周期為 12.0 h 的衞星的數據，求同步衞星的軌道半徑。', r'Using the data for the satellite with period 12.0 h, find the orbital radius of a geostationary satellite.',
      r'$r^3=(2.66\times10^{7})^3\times\left(\dfrac{24}{12.0}\right)^2$ \quad 1M\\$r=%s$ m \quad 1A' % sci(r14),
      r'$r^3=(2.66\times10^{7})^3\times\left(\dfrac{24}{12.0}\right)^2$ \quad 1M\\$r=%s$ m \quad 1A' % sci(r14), '1M+1A'),
    P(1, 2, r'求同步衞星離地面的高度。', r'Find the height of a geostationary satellite above the ground.',
      r'$h=%s-6.37\times10^{6}=%s$ m \quad 1A' % (sci(r14), sci(r14 - RE)), r'$h=%s-6.37\times10^{6}=%s$ m \quad 1A' % (sci(r14), sci(r14 - RE)), '1A')],
   **{'fig_zh': tab14('zh'), 'fig_en': tab14('en')})
for T_, r_ in rows14:
    assert abs((24 * (r_ / RG) ** 1.5) / T_ - 1) < 0.02, (T_, r_)

# GQ15 中：由同步軌道求行星質量
r15g, T15g, R15g = 1.12e8, 10.7, 5.82e7
M15 = 4 * PI ** 2 * r15g ** 3 / (G * (T15g * 3600) ** 2)
g15 = G * M15 / R15g ** 2
sq(g, 2,
   r'某行星的自轉周期為 10.7 小時，半徑為 $5.82\times10^{7}$ m。該行星的「同步衞星」的軌道半徑為 $1.12\times10^{8}$ m。' + GZ3,
   r'A planet has a rotation period of 10.7 hours and a radius of $5.82\times10^{7}$ m. The orbital radius of a “synchronous satellite” of this planet is $1.12\times10^{8}$ m.' + GE3,
   [P(3, 4, r'計算行星的質量。', r'Calculate the mass of the planet.',
      r'$T=10.7\times3600=%s$ s \quad 1M\\$M=\dfrac{4\pi^2r^3}{GT^2}=\dfrac{4\pi^2(1.12\times10^{8})^3}{(6.67\times10^{-11})(%s)^2}$ \quad 1M\\$=%s$ kg \quad 1A' % (sci(T15g * 3600), sci(T15g * 3600), sci(M15)),
      r'$T=10.7\times3600=%s$ s \quad 1M\\$M=\dfrac{4\pi^2r^3}{GT^2}=\dfrac{4\pi^2(1.12\times10^{8})^3}{(6.67\times10^{-11})(%s)^2}$ \quad 1M\\$=%s$ kg \quad 1A' % (sci(T15g * 3600), sci(T15g * 3600), sci(M15)), '1M+1M+1A'),
    P(2, 3, r'計算行星表面的引力場強度。', r'Calculate the gravitational field strength at the surface of the planet.',
      r'$g=\dfrac{GM}{R^2}=\dfrac{(6.67\times10^{-11})(%s)}{(5.82\times10^{7})^2}$ \quad 1M\\$=%s$ N kg$^{-1}$ \quad 1A' % (sci(M15), sf(g15)),
      r'$g=\dfrac{GM}{R^2}=\dfrac{(6.67\times10^{-11})(%s)}{(5.82\times10^{7})^2}$ \quad 1M\\$=%s$ N kg$^{-1}$ \quad 1A' % (sci(M15), sf(g15)), '1M+1A'),
    P(1, 2, r'計算該同步衞星離行星表面的高度。', r'Calculate the height of this synchronous satellite above the planet’s surface.',
      r'$h=1.12\times10^{8}-5.82\times10^{7}=%s$ m \quad 1A' % sci(r15g - R15g), r'$h=1.12\times10^{8}-5.82\times10^{7}=%s$ m \quad 1A' % sci(r15g - R15g), '1A')])

# GQ16 難：小天體的同步軌道是否可行
Mx, Rx, Tx = 2.0e20, 2.5e5, 5.0
rx = (G * Mx * (Tx * 3600) ** 2 / (4 * PI ** 2)) ** (1 / 3)
My, Ry, Ty = 1.0e21, 1.0e6, 3.0
ry = (G * My * (Ty * 3600) ** 2 / (4 * PI ** 2)) ** (1 / 3)
assert rx > Rx and ry < Ry
sq(g, 3,
   r'小行星 X 的質量為 $2.0\times10^{20}$ kg，半徑為 $2.5\times10^{5}$ m，自轉周期為 5.0 小時。小行星 Y 的質量為 $1.0\times10^{21}$ kg，半徑為 $1.0\times10^{6}$ m，自轉周期為 3.0 小時。' + GZ3,
   r'Asteroid X has a mass of $2.0\times10^{20}$ kg, a radius of $2.5\times10^{5}$ m and a rotation period of 5.0 hours. Asteroid Y has a mass of $1.0\times10^{21}$ kg, a radius of $1.0\times10^{6}$ m and a rotation period of 3.0 hours.' + GE3,
   [P(3, 4, r'計算在 X 上空的「同步衞星」的軌道半徑及離 X 表面的高度。', r'Calculate the orbital radius of a “synchronous satellite” of X and its height above the surface of X.',
      r'$r^3=\dfrac{GMT^2}{4\pi^2}=\dfrac{(6.67\times10^{-11})(2.0\times10^{20})(18\,000)^2}{4\pi^2}$ \quad 1M\\$r=%s$ m \quad 1A\\$h=%s$ m \quad 1A' % (sci(rx, 2), sci(rx - Rx, 2)),
      r'$r^3=\dfrac{GMT^2}{4\pi^2}=\dfrac{(6.67\times10^{-11})(2.0\times10^{20})(18\,000)^2}{4\pi^2}$ \quad 1M\\$r=%s$ m \quad 1A\\$h=%s$ m \quad 1A' % (sci(rx, 2), sci(rx - Rx, 2)), '1M+1A+1A'),
    P(3, 4, r'證明 Y 不可能有「同步衞星」。', r'Show that Y cannot have a “synchronous satellite”.',
      r'$r^3=\dfrac{(6.67\times10^{-11})(1.0\times10^{21})(10\,800)^2}{4\pi^2}$ \quad 1M\\$r=%s$ m \quad 1A\\$r$ 小於 Y 的半徑 $1.0\times10^{6}$ m，衞星須在 Y 內部運行，所以不可能。 \quad 1' % sci(ry, 2),
      r'$r^3=\dfrac{(6.67\times10^{-11})(1.0\times10^{21})(10\,800)^2}{4\pi^2}$ \quad 1M\\$r=%s$ m \quad 1A\\$r$ is smaller than Y’s radius $1.0\times10^{6}$ m, so the satellite would have to be inside Y: impossible. \quad 1' % sci(ry, 2), '1M+1A+1')])

# GQ17 易：基本計算
v17 = 2 * PI * 4.22e7 / DAY
sq(g, 1,
   r'一顆同步衞星在半徑 $4.22\times10^{7}$ m 的軌道上，由西向東繞地球運行。',
   r'A geostationary satellite moves from west to east around the Earth in an orbit of radius $4.22\times10^{7}$ m.',
   [P(1, 1, r'把衞星的周期以秒表示。', r'Express the period of the satellite in seconds.',
      r'$T=24\times60\times60=86\,400$ s \quad 1', r'$T=24\times60\times60=86\,400$ s \quad 1', '1'),
    P(1, 2, r'計算衞星的角速度。', r'Calculate the angular velocity of the satellite.',
      r'$\omega=\dfrac{2\pi}{T}=%s$ rad s$^{-1}$ \quad 1A' % sci(WG), r'$\omega=\dfrac{2\pi}{T}=%s$ rad s$^{-1}$ \quad 1A' % sci(WG), '1A'),
    P(2, 2, r'計算衞星的速率，答案以 km h$^{-1}$ 表示。', r'Calculate the speed of the satellite in km h$^{-1}$.',
      r'$v=\dfrac{2\pi(4.22\times10^{4}\text{ km})}{24\text{ h}}$ \quad 1M\\$=%s$ km h$^{-1}$ \quad 1A' % sci(2 * PI * 4.22e4 / 24),
      r'$v=\dfrac{2\pi(4.22\times10^{4}\text{ km})}{24\text{ h}}$ \quad 1M\\$=%s$ km h$^{-1}$ \quad 1A' % sci(2 * PI * 4.22e4 / 24), '1M+1A')])

# GQ18 中：在赤道向東發射的好處
vE = 2 * PI * RE / DAY
sq(g, 2,
   r'同步衞星通常在靠近赤道的發射場向東發射。地球半徑為 $6.37\times10^{6}$ m，同步軌道半徑為 $4.22\times10^{7}$ m。',
   r'Geostationary satellites are usually launched eastwards from launch sites near the equator. The radius of the Earth is $6.37\times10^{6}$ m and the radius of the geostationary orbit is $4.22\times10^{7}$ m.',
   [P(2, 3, r'計算赤道上的發射場因地球自轉而具有的速率。', r'Calculate the speed of a launch site on the equator due to the Earth’s rotation.',
      r'$v=\dfrac{2\pi R}{T}=\dfrac{2\pi(6.37\times10^{6})}{86\,400}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % sf(vE),
      r'$v=\dfrac{2\pi R}{T}=\dfrac{2\pi(6.37\times10^{6})}{86\,400}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % sf(vE), '1M+1A'),
    P(1, 2, r'計算衞星在同步軌道上的速率。', r'Calculate the speed of the satellite in the geostationary orbit.',
      r'$v=\dfrac{2\pi(4.22\times10^{7})}{86\,400}=%s$ m s$^{-1}$ \quad 1A' % sci(v17), r'$v=\dfrac{2\pi(4.22\times10^{7})}{86\,400}=%s$ m s$^{-1}$ \quad 1A' % sci(v17), '1A'),
    P(2, 2, r'解釋為何在赤道附近向東發射衞星較為有利。', r'Explain why it is advantageous to launch the satellite eastwards near the equator.',
      r'地球由西向東自轉，向東發射時火箭已具有地面的速率（約 %s m s$^{-1}$），所需加速較少 \quad 1\\赤道地面的轉動半徑最大，因自轉而得的速率最大；而且同步軌道在赤道平面上，無須改變軌道平面 \quad 1' % sf(vE),
      r'The Earth rotates from west to east, so a rocket launched eastwards already has the ground speed (about %s m s$^{-1}$) and needs less acceleration. \quad 1\\At the equator the radius of rotation, and hence this speed, is largest; also the geostationary orbit lies in the equatorial plane, so the orbital plane need not be changed. \quad 1' % sf(vE), '1+1')])

# GQ19 難：反向運行的衞星
sq(g, 3,
   r'衞星 W 在赤道平面上運行，軌道半徑與同步衞星的相同，但運行方向與地球自轉方向相反（由東向西）。',
   r'Satellite W moves in the equatorial plane with the same orbital radius as a geostationary satellite, but in the direction opposite to the Earth’s rotation (east to west).',
   [P(1, 2, r'寫出 W 的周期，並解釋你的答案。', r'State the period of W and explain your answer.',
      r'24 小時：周期只取決於軌道半徑（$T^2=\dfrac{4\pi^2r^3}{GM}$），與運行方向無關。 \quad 1',
      r'24 hours: the period depends only on the orbital radius ($T^2=\dfrac{4\pi^2r^3}{GM}$), not on the direction of motion. \quad 1', '1'),
    P(1, 2, r'W 是否同步衞星？解釋你的答案。', r'Is W a geostationary satellite? Explain your answer.',
      r'不是：它的運行方向與地球自轉相反，相對地面會移動。 \quad 1', r'No: it moves opposite to the Earth’s rotation, so it moves relative to the ground. \quad 1', '1'),
    P(2, 3, r'赤道上的觀察者每隔多久看見 W 經過正上空一次？', r'How often does an observer on the equator see W pass directly overhead?',
      r'W 與地面每小時共轉 $\dfrac{1}{24}+\dfrac{1}{24}=\dfrac{1}{12}$ 周 \quad 1M\\每 12 小時一次 \quad 1A',
      r'W and the ground together turn $\dfrac{1}{24}+\dfrac{1}{24}=\dfrac{1}{12}$ revolution per hour \quad 1M\\once every 12 hours \quad 1A', '1M+1A'),
    P(1, 2, r'從地面看，W 在天空中向哪個方向移動？', r'Seen from the ground, in which direction does W move across the sky?',
      r'由東向西。 \quad 1', r'From east to west. \quad 1', '1')])

# GQ20 中：S 與赤道上 P 的比較（俯視圖）
ratio_a = 4.22e7 / RE
sq(g, 2,
   r'圖中從北極上空俯視地球（中心 O，半徑 $6.37\times10^{6}$ m）。物體 P 靜止在赤道的地面上，同步衞星 S 一直在 P 的正上空，軌道半徑為 $4.22\times10^{7}$ m。',
   r'The figure shows the Earth (centre O, radius $6.37\times10^{6}$ m) viewed from above the North Pole. Object P is at rest on the ground at the equator, and the geostationary satellite S always stays directly above P. Its orbital radius is $4.22\times10^{7}$ m.',
   [P(2, 3, r'計算 S 的向心加速度與 P 的向心加速度之比。', r'Calculate the ratio of the centripetal acceleration of S to that of P.',
      r'兩者 $\omega$ 相同，$a=\omega^2r\propto r$ \quad 1M\\$\dfrac{a_S}{a_P}=\dfrac{4.22\times10^{7}}{6.37\times10^{6}}=%s$ \quad 1A' % sf(ratio_a),
      r'Same $\omega$, so $a=\omega^2r\propto r$ \quad 1M\\$\dfrac{a_S}{a_P}=\dfrac{4.22\times10^{7}}{6.37\times10^{6}}=%s$ \quad 1A' % sf(ratio_a), '1M+1A'),
    P(2, 3, r'一名學生說：「S 離地球較遠，所受的地球引力較小，所以它的向心加速度應比 P 的小。」指出這說法的錯處。', r'A student says, “S is farther from the Earth and the Earth’s gravity on it is smaller, so its centripetal acceleration should be smaller than that of P.” Point out the mistake in this statement.',
      r'S 的向心力全由引力提供，但 P 的向心力只是引力與地面法向反作用力的合力（很小的一部分） \quad 1\\P 的向心加速度遠小於該處的 $g$，所以不能只比較引力的大小；按 $a=\omega^2r$，S 的較大。 \quad 1',
      r'For S, gravity alone provides the centripetal force; for P, the centripetal force is only the (small) resultant of gravity and the normal reaction from the ground. \quad 1\\P’s centripetal acceleration is much smaller than $g$ there, so comparing gravitational forces alone is wrong; by $a=\omega^2r$, S’s is larger. \quad 1', '1+1'),
    P(1, 2, r'計算 P 的向心加速度。', r'Calculate the centripetal acceleration of P.',
      r'$a=\omega^2R=\left(\dfrac{2\pi}{86\,400}\right)^2(6.37\times10^{6})=%s$ m s$^{-2}$ \quad 1A' % sci(WG ** 2 * RE),
      r'$a=\omega^2R=\left(\dfrac{2\pi}{86\,400}\right)^2(6.37\times10^{6})=%s$ m s$^{-2}$ \quad 1A' % sci(WG ** 2 * RE), '1A')],
   **figs(earth_top, ro=2.4, sats=[(30, 'S', 'above right')], ground=[(30, 'P')], radial=30))

# =====================================================================
# SQ：衞星運動（10 題）
# =====================================================================
g = 'sat'

# TQ1 易：推導 v 並計算
h_1 = 1.10e6
r_1 = RE + h_1
v_1 = (GM / r_1) ** 0.5
T_1 = 2 * PI * r_1 / v_1
sq(g, 1,
   r'一顆質量為 $m$ 的地球觀測衞星在離地面 $1.10\times10^{6}$ m 處沿圓形軌道運行。' + GZ,
   r'An Earth-observation satellite of mass $m$ moves in a circular orbit $1.10\times10^{6}$ m above the ground.' + GE,
   [P(2, 3, r'證明衞星的速率 $v=\sqrt{\dfrac{GM}{r}}$，其中 $M$ 為地球質量，$r$ 為軌道半徑。', r'Show that the speed of the satellite is $v=\sqrt{\dfrac{GM}{r}}$, where $M$ is the mass of the Earth and $r$ is the orbital radius.',
      r'引力提供向心力：$\dfrac{GMm}{r^2}=\dfrac{mv^2}{r}$ \quad 1M\\$v^2=\dfrac{GM}{r}$，$v=\sqrt{\dfrac{GM}{r}}$ \quad 1',
      r'Gravity provides the centripetal force: $\dfrac{GMm}{r^2}=\dfrac{mv^2}{r}$ \quad 1M\\$v^2=\dfrac{GM}{r}$, $v=\sqrt{\dfrac{GM}{r}}$ \quad 1', '1M+1'),
    P(2, 3, r'計算衞星的速率。', r'Calculate the speed of the satellite.',
      r'$r=6.37\times10^{6}+1.10\times10^{6}=7.47\times10^{6}$ m \quad 1M\\$v=%s$ m s$^{-1}$ \quad 1A' % sci(v_1),
      r'$r=6.37\times10^{6}+1.10\times10^{6}=7.47\times10^{6}$ m \quad 1M\\$v=%s$ m s$^{-1}$ \quad 1A' % sci(v_1), '1M+1A'),
    P(1, 2, r'計算衞星的周期，答案以分鐘表示。', r'Calculate the period of the satellite in minutes.',
      r'$T=\dfrac{2\pi r}{v}=%s$ s $=%s$ min \quad 1A' % (sf(T_1), sf(T_1 / 60)), r'$T=\dfrac{2\pi r}{v}=%s$ s $=%s$ min \quad 1A' % (sf(T_1), sf(T_1 / 60)), '1A')])

# TQ2 中：某行星的衞星數據表
moons = [(1.30e8, None), (1.85e8, None), (2.40e8, None)]
Mpl = 5.68e26
for i, (r_, _) in enumerate(moons):
    moons[i] = (r_, 2 * PI * (r_ ** 3 / (G * Mpl)) ** 0.5 / 3600)
Tm_ = [float(sf(t, 3)) for _, t in moons]
k_m = (Tm_[0] * 3600) ** 2 / moons[0][0] ** 3
Mfrom = 4 * PI ** 2 / (G * k_m)
rq = moons[2][0]
def tab_m(L):
    h = {'zh': ('衞星', '軌道半徑 / m', '周期 / h'), 'en': ('moon', 'orbital radius / m', 'period / h')}[L]
    return table([(h[0], ['A', 'B', 'C']), (h[1], [S(r) for r, _ in moons]), (h[2], [sf(Tm_[0]), sf(Tm_[1]), r'$y$'])], cw=2.2, hw=3.0)
yC = Tm_[0] * (moons[2][0] / moons[0][0]) ** 1.5
sq(g, 2,
   r'下表列出某行星的三顆衞星 A、B 和 C 的軌道半徑及周期（軌道視為圓形）。' + GZ3,
   r'The table shows the orbital radii and periods of three moons A, B and C of a planet (orbits taken as circular).' + GE3,
   [P(1, 2, r'證明 A 和 B 的 $\dfrac{T^2}{r^3}$ 大致相同。', r'Show that $\dfrac{T^2}{r^3}$ is roughly the same for A and B.',
      r'A：$%s$ h$^2$ m$^{-3}$；B：$%s$ h$^2$ m$^{-3}$，兩者大致相同 \quad 1' % (sci(Tm_[0] ** 2 / moons[0][0] ** 3), sci(Tm_[1] ** 2 / moons[1][0] ** 3)),
      r'A: $%s$ h$^2$ m$^{-3}$; B: $%s$ h$^2$ m$^{-3}$, roughly equal \quad 1' % (sci(Tm_[0] ** 2 / moons[0][0] ** 3), sci(Tm_[1] ** 2 / moons[1][0] ** 3)), '1'),
    P(2, 3, r'求表中的 $y$。', r'Find $y$ in the table.',
      r'$y=%s\times\left(\dfrac{2.40}{1.30}\right)^{3/2}$ \quad 1M\\$=%s$ h \quad 1A' % (sf(Tm_[0]), sf(yC)),
      r'$y=%s\times\left(\dfrac{2.40}{1.30}\right)^{3/2}$ \quad 1M\\$=%s$ h \quad 1A' % (sf(Tm_[0]), sf(yC)), '1M+1A'),
    P(3, 4, r'利用 A 的數據計算行星的質量。', r'Use the data for A to calculate the mass of the planet.',
      r'$T=%s\times3600=%s$ s \quad 1M\\$M=\dfrac{4\pi^2r^3}{GT^2}=\dfrac{4\pi^2(1.30\times10^{8})^3}{(6.67\times10^{-11})(%s)^2}$ \quad 1M\\$=%s$ kg \quad 1A' % (sf(Tm_[0]), sci(Tm_[0] * 3600), sci(Tm_[0] * 3600), sci(Mfrom)),
      r'$T=%s\times3600=%s$ s \quad 1M\\$M=\dfrac{4\pi^2r^3}{GT^2}=\dfrac{4\pi^2(1.30\times10^{8})^3}{(6.67\times10^{-11})(%s)^2}$ \quad 1M\\$=%s$ kg \quad 1A' % (sf(Tm_[0]), sci(Tm_[0] * 3600), sci(Tm_[0] * 3600), sci(Mfrom)), '1M+1M+1A')],
   **{'fig_zh': tab_m('zh'), 'fig_en': tab_m('en')})

# TQ3 中：T²–r³ 線圖
kg_ = 1.00e-12     # s^2 m^-3：r^3 = 4.0e21 時 T^2 = 4.0e9
pts3 = [(x, kg_ * x * 1e21 / 1e9) for x in (1.0, 2.0, 3.0, 4.0)]
fig3 = graph(r'$r^3$ / $10^{21}$ m$^3$', r'$T^2$ / $10^{9}$ s$^2$', 5, 5, 10, 10, pts3,
             [(2 * i, str(i)) for i in range(0, 6)], [(2 * i, str(i)) for i in range(1, 6)], line=((0, 0), (5, 5)))
M3 = 4 * PI ** 2 / (G * kg_)
rr3 = ((7.65 * 3600) ** 2 / kg_) ** (1 / 3)
sq(g, 2,
   r'下圖顯示繞某行星運行的幾部探測器的 $T^2$ 對 $r^3$ 線圖，$T$ 為周期，$r$ 為軌道半徑。' + GZ3,
   r'The graph shows $T^2$ against $r^3$ for several probes orbiting a planet, where $T$ is the period and $r$ is the orbital radius.' + GE3,
   [P(2, 3, r'求線圖的斜率。', r'Find the slope of the graph.',
      r'斜率 $=\dfrac{4.0\times10^{9}}{4.0\times10^{21}}$ \quad 1M\\$=%s$ s$^2$ m$^{-3}$ \quad 1A' % sci(kg_, 2),
      r'Slope $=\dfrac{4.0\times10^{9}}{4.0\times10^{21}}$ \quad 1M\\$=%s$ s$^2$ m$^{-3}$ \quad 1A' % sci(kg_, 2), '1M+1A'),
    P(2, 3, r'由 (a) 的答案求行星的質量。', r'Hence find the mass of the planet.',
      r'斜率 $=\dfrac{4\pi^2}{GM}$ \quad 1M\\$M=\dfrac{4\pi^2}{(6.67\times10^{-11})(1.0\times10^{-12})}=%s$ kg \quad 1A' % sci(M3),
      r'Slope $=\dfrac{4\pi^2}{GM}$ \quad 1M\\$M=\dfrac{4\pi^2}{(6.67\times10^{-11})(1.0\times10^{-12})}=%s$ kg \quad 1A' % sci(M3), '1M+1A'),
    P(2, 3, r'一部探測器的周期為 7.65 小時。預測它的軌道半徑。', r'A probe has a period of 7.65 hours. Predict its orbital radius.',
      r'$r^3=\dfrac{T^2}{\text{斜率}}=\dfrac{(7.65\times3600)^2}{1.0\times10^{-12}}$ \quad 1M\\$r=%s$ m \quad 1A' % sci(rr3),
      r'$r^3=\dfrac{T^2}{\text{slope}}=\dfrac{(7.65\times3600)^2}{1.0\times10^{-12}}$ \quad 1M\\$r=%s$ m \quad 1A' % sci(rr3), '1M+1A')],
   fig=fig3)

# TQ4 中：空氣阻力令軌道降低
ra4, rb4 = 7.10e6, 6.95e6
va4, vb4 = (GM / ra4) ** 0.5, (GM / rb4) ** 0.5
Ta4, Tb4 = 2 * PI * ra4 / va4, 2 * PI * rb4 / vb4
sq(g, 2,
   r'一顆小型衞星原本在半徑 $7.10\times10^{6}$ m 的圓形軌道上運行。受稀薄空氣的阻力影響，數月後它在半徑 $6.95\times10^{6}$ m 的圓形軌道上運行。' + GZ2,
   r'A small satellite initially moves in a circular orbit of radius $7.10\times10^{6}$ m. Owing to the drag of the thin air, a few months later it moves in a circular orbit of radius $6.95\times10^{6}$ m.' + GE2,
   [P(2, 3, r'計算衞星在兩條軌道上的速率。', r'Calculate the speed of the satellite in each orbit.',
      r'$v=\sqrt{\dfrac{GM}{r}}$ \quad 1M\\$%s$ m s$^{-1}$ 及 $%s$ m s$^{-1}$ \quad 1A' % (sci(va4), sci(vb4)),
      r'$v=\sqrt{\dfrac{GM}{r}}$ \quad 1M\\$%s$ m s$^{-1}$ and $%s$ m s$^{-1}$ \quad 1A' % (sci(va4), sci(vb4)), '1M+1A'),
    P(2, 3, r'計算衞星在兩條軌道上的周期，答案以分鐘表示。', r'Calculate the period of the satellite in each orbit in minutes.',
      r'$T=\dfrac{2\pi r}{v}$ \quad 1M\\%s min 及 %s min \quad 1A' % (sf(Ta4 / 60), sf(Tb4 / 60)),
      r'$T=\dfrac{2\pi r}{v}$ \quad 1M\\%s min and %s min \quad 1A' % (sf(Ta4 / 60), sf(Tb4 / 60)), '1M+1A'),
    P(1, 2, r'衞星的動能增加了還是減少了？', r'Has the kinetic energy of the satellite increased or decreased?',
      r'增加了（速率增大）。 \quad 1', r'Increased (the speed has increased). \quad 1', '1')])

# TQ5 易：受力方向與作功
v_5 = (GM / 7.5e6) ** 0.5
def fig_t5(L):
    b = PIC + r'\fill[gray!15] (0,0) circle (0.9); \draw[thick] (0,0) circle (0.9); \fill (0,0) circle (1.5pt);'
    b += r'\node[below left,inner sep=2pt] at (0,0) {O};'
    b += r'\draw[dashed] (0,0) circle (2.3);'
    b += sat_mark(0, 2.3) + r'\node[above,inner sep=5pt] at (0,2.3) {S};'
    b += r'\draw[thick,-{Stealth[length=2.2mm]}] (0,2.3) -- (-1.0,2.3) node[left] {$v$};'
    b += r'\draw[|-|] (0.15,0) -- (0.15,2.3);' + r'\node[right] at (0.15,1.4) {$r$};'
    return b + END
sq(g, 1,
   r'衞星 S 在半徑 $r=7.5\times10^{6}$ m 的圓形軌道上繞地球（中心 O）以速率 $v$ 運行，如圖所示。' + GZ2,
   r'Satellite S moves around the Earth (centre O) with speed $v$ in a circular orbit of radius $r=7.5\times10^{6}$ m, as shown.' + GE2,
   [P(1, 2, r'在圖示位置，S 所受的合力指向哪個方向？這個力由甚麼提供？', r'At the position shown, in which direction does the net force on S act? What provides this force?',
      r'指向 O（地心），由地球的引力提供。 \quad 1', r'Towards O (the Earth’s centre); provided by the Earth’s gravity. \quad 1', '1'),
    P(2, 2, r'解釋為何引力沒有對 S 作功，因此 S 的速率保持不變。', r'Explain why gravity does no work on S, so that the speed of S stays constant.',
      r'引力（沿半徑）與速度（沿切線）互相垂直 \quad 1\\沿力的方向沒有位移，所以不作功，動能不變，速率不變。 \quad 1',
      r'Gravity (along the radius) is perpendicular to the velocity (along the tangent). \quad 1\\There is no displacement in the direction of the force, so no work is done; KE and hence speed stay constant. \quad 1', '1+1'),
    P(2, 3, r'計算 $v$。', r'Calculate $v$.',
      r'$v=\sqrt{\dfrac{GM}{r}}=\sqrt{\dfrac{(6.67\times10^{-11})(5.97\times10^{24})}{7.5\times10^{6}}}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % sci(v_5),
      r'$v=\sqrt{\dfrac{GM}{r}}=\sqrt{\dfrac{(6.67\times10^{-11})(5.97\times10^{24})}{7.5\times10^{6}}}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % sci(v_5), '1M+1A')],
   **figs(fig_t5))

# TQ6 難：兩顆衞星比較及相遇時間
rP6 = 9.0e6
TP6 = 2 * PI * (rP6 ** 3 / GM) ** 0.5
TQ6 = 8 * TP6
tmeet = 1 / (1 / TP6 - 1 / TQ6)
sq(g, 3,
   r'衞星 P 和 Q 在同一平面上沿同一方向繞地球作圓周運動。P 的軌道半徑為 $9.0\times10^{6}$ m，Q 的軌道半徑是 P 的 4 倍。' + GZ2,
   r'Satellites P and Q move in circles around the Earth in the same plane and in the same direction. P has an orbital radius of $9.0\times10^{6}$ m and Q’s orbital radius is 4 times that of P.' + GE2,
   [P(2, 3, r'求 $\dfrac{v_P}{v_Q}$ 及 $\dfrac{T_Q}{T_P}$。', r'Find $\dfrac{v_P}{v_Q}$ and $\dfrac{T_Q}{T_P}$.',
      r'$v\propto r^{-1/2}$：$\dfrac{v_P}{v_Q}=2$ \quad 1A\\$T\propto r^{3/2}$：$\dfrac{T_Q}{T_P}=8$ \quad 1A',
      r'$v\propto r^{-1/2}$: $\dfrac{v_P}{v_Q}=2$ \quad 1A\\$T\propto r^{3/2}$: $\dfrac{T_Q}{T_P}=8$ \quad 1A', '1A+1A'),
    P(2, 3, r'計算 P 的周期，答案以秒表示。', r'Calculate the period of P in seconds.',
      r'$T_P=2\pi\sqrt{\dfrac{r^3}{GM}}=2\pi\sqrt{\dfrac{(9.0\times10^{6})^3}{(6.67\times10^{-11})(5.97\times10^{24})}}$ \quad 1M\\$=%s$ s \quad 1A' % sci(TP6),
      r'$T_P=2\pi\sqrt{\dfrac{r^3}{GM}}=2\pi\sqrt{\dfrac{(9.0\times10^{6})^3}{(6.67\times10^{-11})(5.97\times10^{24})}}$ \quad 1M\\$=%s$ s \quad 1A' % sci(TP6), '1M+1A'),
    P(2, 3, r'某時刻 P、Q 和地心在同一直線上，P 和 Q 在地心的同一邊。計算最少要隔多久，三者才會再次處於同樣的位置關係。', r'At a certain moment P, Q and the Earth’s centre lie on a straight line, with P and Q on the same side of the centre. Calculate the minimum time before they are in this arrangement again.',
      r'P 每秒比 Q 多轉 $\dfrac{1}{T_P}-\dfrac{1}{8T_P}=\dfrac{7}{8T_P}$ 周 \quad 1M\\$t=\dfrac{8T_P}{7}=%s$ s \quad 1A' % sf(tmeet),
      r'P gains $\dfrac{1}{T_P}-\dfrac{1}{8T_P}=\dfrac{7}{8T_P}$ revolution per second on Q \quad 1M\\$t=\dfrac{8T_P}{7}=%s$ s \quad 1A' % sf(tmeet), '1M+1A')])

# TQ7 中：行星 K 的近表面軌道與 g
gK7, RK7 = 8.50, 5.40e6
v7 = (gK7 * RK7) ** 0.5
T7 = 2 * PI * (RK7 / gK7) ** 0.5
sq(g, 2,
   r'假設一部探測器可以在緊貼行星 K 表面的圓形軌道上運行（不計大氣阻力）。K 表面的重力加速度為 8.50 m s$^{-2}$，K 的半徑為 $5.40\times10^{6}$ m。',
   r'Suppose a probe could move in a circular orbit just above the surface of planet K (air resistance neglected). The acceleration due to gravity at the surface of K is 8.50 m s$^{-2}$ and the radius of K is $5.40\times10^{6}$ m.',
   [P(2, 3, r'解釋為何探測器的向心加速度等於 8.50 m s$^{-2}$，並由此計算探測器的速率。', r'Explain why the centripetal acceleration of the probe equals 8.50 m s$^{-2}$, and hence calculate its speed.',
      r'探測器只受 K 的引力（即它的重量 $mg$），引力提供向心力，所以 $a=g$ \quad 1\\$v=\sqrt{gR}=%s$ m s$^{-1}$ \quad 1A' % sci(v7),
      r'The only force on the probe is the gravity of K (its weight $mg$), which provides the centripetal force, so $a=g$. \quad 1\\$v=\sqrt{gR}=%s$ m s$^{-1}$ \quad 1A' % sci(v7), '1+1A'),
    P(2, 3, r'計算探測器的周期，答案以分鐘表示。', r'Calculate the period of the probe in minutes.',
      r'$T=\dfrac{2\pi R}{v}$ \quad 1M\\$=%s$ s $=%s$ min \quad 1A' % (sf(T7), sf(T7 / 60)),
      r'$T=\dfrac{2\pi R}{v}$ \quad 1M\\$=%s$ s $=%s$ min \quad 1A' % (sf(T7), sf(T7 / 60)), '1M+1A'),
    P(1, 2, r'實際上探測器不會在這樣低的軌道上運行。提出一個原因。', r'In practice a probe would not move in such a low orbit. Suggest one reason.',
      r'若 K 有大氣層，近表面的空氣阻力很大，探測器會減速墜落（或：會撞向表面的山丘）。 \quad 1', r'If K has an atmosphere, air resistance near the surface is large, so the probe would slow down and fall (or: it would hit hills or mountains on the surface). \quad 1', '1')])

# TQ8 中：月球探測器
r8m = 1.74e6 + 1.50e5
v8m = (G * 7.35e22 / r8m) ** 0.5
T8m = 2 * PI * r8m / v8m
F8m = G * 7.35e22 * 900 / r8m ** 2
sq(g, 2,
   r'一部質量為 900 kg 的探測器在月球表面上空 150 km 處沿圓形軌道繞月球運行。月球的質量為 $7.35\times10^{22}$ kg，半徑為 $1.74\times10^{6}$ m。' + GZ3,
   r'A probe of mass 900 kg moves in a circular orbit 150 km above the Moon’s surface. The mass of the Moon is $7.35\times10^{22}$ kg and its radius is $1.74\times10^{6}$ m.' + GE3,
   [P(2, 3, r'計算月球對探測器的引力。', r'Calculate the gravitational force of the Moon on the probe.',
      r'$r=1.74\times10^{6}+1.50\times10^{5}=1.89\times10^{6}$ m \quad 1M\\$F=\dfrac{GMm}{r^2}=%s$ N \quad 1A' % sf(F8m),
      r'$r=1.74\times10^{6}+1.50\times10^{5}=1.89\times10^{6}$ m \quad 1M\\$F=\dfrac{GMm}{r^2}=%s$ N \quad 1A' % sf(F8m), '1M+1A'),
    P(1, 2, r'計算探測器的速率。', r'Calculate the speed of the probe.',
      r'$v=\sqrt{\dfrac{GM}{r}}=%s$ m s$^{-1}$ \quad 1A' % sci(v8m), r'$v=\sqrt{\dfrac{GM}{r}}=%s$ m s$^{-1}$ \quad 1A' % sci(v8m), '1A'),
    P(2, 3, r'計算探測器的周期，答案以小時表示。', r'Calculate the period of the probe in hours.',
      r'$T=\dfrac{2\pi r}{v}$ \quad 1M\\$=%s$ s $=%s$ h \quad 1A' % (sf(T8m), sf(T8m / 3600)),
      r'$T=\dfrac{2\pi r}{v}$ \quad 1M\\$=%s$ s $=%s$ h \quad 1A' % (sf(T8m), sf(T8m / 3600)), '1M+1A')])

# TQ9 易：找出錯誤
h9 = 2.0e6
wrong9 = (GM / h9) ** 0.5
right9 = (GM / (h9 + RE)) ** 0.5
sq(g, 1,
   r'一顆衞星在離地面 $2.0\times10^{6}$ m 處沿圓形軌道繞地球運行。一名學生這樣計算衞星的速率：\\$v=\sqrt{\dfrac{GM}{r}}=\sqrt{\dfrac{(6.67\times10^{-11})(5.97\times10^{24})}{2.0\times10^{6}}}=%s$ m s$^{-1}$' % sci(wrong9) + GZ,
   r'A satellite moves in a circular orbit $2.0\times10^{6}$ m above the ground. A student calculates its speed as follows:\\$v=\sqrt{\dfrac{GM}{r}}=\sqrt{\dfrac{(6.67\times10^{-11})(5.97\times10^{24})}{2.0\times10^{6}}}=%s$ m s$^{-1}$' % sci(wrong9) + GE,
   [P(1, 2, r'指出這名學生的錯處。', r'Point out the mistake made by the student.',
      r'$r$ 應是衞星與地心的距離，不是離地面的高度。 \quad 1', r'$r$ should be the distance from the Earth’s centre, not the height above the ground. \quad 1', '1'),
    P(2, 3, r'計算衞星的正確速率。', r'Calculate the correct speed of the satellite.',
      r'$r=2.0\times10^{6}+6.37\times10^{6}=8.37\times10^{6}$ m \quad 1M\\$v=%s$ m s$^{-1}$ \quad 1A' % sci(right9),
      r'$r=2.0\times10^{6}+6.37\times10^{6}=8.37\times10^{6}$ m \quad 1M\\$v=%s$ m s$^{-1}$ \quad 1A' % sci(right9), '1M+1A'),
    P(1, 2, r'不用計算，說明學生的答案比正確答案大還是小。', r'Without calculation, state whether the student’s answer is larger or smaller than the correct one.',
      r'較大：學生用了較小的 $r$，而 $v\propto\dfrac{1}{\sqrt{r}}$。 \quad 1', r'Larger: the student used a smaller $r$, and $v\propto\dfrac{1}{\sqrt{r}}$. \quad 1', '1')])

# TQ10 難：周期 4 小時的衞星
r10 = 4.22e7 * (4 / 24) ** (2 / 3)
r10r = float(sci(r10).replace(r'\times10^{', 'e').replace('}', ''))  # 1.28e7（後續用題中顯示的值）
h10 = r10r - RE
v10s = 2 * PI * r10r / (4 * 3600)
sq(g, 3,
   r'同步衞星的軌道半徑為 $4.22\times10^{7}$ m。一顆衞星在赤道平面上沿地球自轉方向運行，周期為 4.0 小時。地球半徑為 $6.37\times10^{6}$ m。',
   r'The orbital radius of a geostationary satellite is $4.22\times10^{7}$ m. A satellite moves in the equatorial plane in the direction of the Earth’s rotation with a period of 4.0 hours. The radius of the Earth is $6.37\times10^{6}$ m.',
   [P(3, 4, r'計算這顆衞星離地面的高度。', r'Calculate the height of this satellite above the ground.',
      r'$\dfrac{r^3}{(4.22\times10^{7})^3}=\left(\dfrac{4.0}{24}\right)^2$ \quad 1M\\$r=%s$ m \quad 1A\\$h=r-R=%s$ m \quad 1A' % (sci(r10), sci(h10)),
      r'$\dfrac{r^3}{(4.22\times10^{7})^3}=\left(\dfrac{4.0}{24}\right)^2$ \quad 1M\\$r=%s$ m \quad 1A\\$h=r-R=%s$ m \quad 1A' % (sci(r10), sci(h10)), '1M+1A+1A'),
    P(1, 2, r'計算衞星的速率。', r'Calculate the speed of the satellite.',
      r'$v=\dfrac{2\pi r}{T}=\dfrac{2\pi(%s)}{14\,400}=%s$ m s$^{-1}$ \quad 1A' % (sci(r10), sci(v10s)),
      r'$v=\dfrac{2\pi r}{T}=\dfrac{2\pi(%s)}{14\,400}=%s$ m s$^{-1}$ \quad 1A' % (sci(r10), sci(v10s)), '1A'),
    P(2, 3, r'在一天（24 小時）內，這顆衞星經過赤道上某一點正上空多少次？解釋你的答案。', r'How many times in one day (24 hours) does this satellite pass directly over a given point on the equator? Explain your answer.',
      r'衞星一天轉 $\dfrac{24}{4.0}=6$ 周，地面轉 1 周 \quad 1M\\衞星比地面多轉 5 周，所以經過 5 次 \quad 1A',
      r'In one day the satellite makes $\dfrac{24}{4.0}=6$ revolutions and the ground makes 1 \quad 1M\\The satellite gains 5 revolutions, so it passes over 5 times \quad 1A', '1M+1A')])

# =====================================================================
# S：同步衞星（13 題）
# =====================================================================
g = 'geo'

s(g, 1, 2, 3,
  r'把同步衞星的周期以秒表示，並計算它的角速度。',
  r'Express the period of a geostationary satellite in seconds and calculate its angular velocity.',
  r'$T=24\times3600=86\,400$ s \quad 1A\\$\omega=\dfrac{2\pi}{86\,400}=%s$ rad s$^{-1}$ \quad 1A' % sci(WG),
  r'$T=24\times3600=86\,400$ s \quad 1A\\$\omega=\dfrac{2\pi}{86\,400}=%s$ rad s$^{-1}$ \quad 1A' % sci(WG))

# 原為地球同步衞星 42 200 km，與 B10-b4 MC 重複，改為火星的同步衞星
hm2 = 20400 - 3390
assert hm2 == 17010
s(g, 1, 2, 3,
  r'火星的同步衞星（周期等於火星的自轉周期）與火星中心相距 20 400 km，火星半徑為 3390 km。求衞星離火星表面的高度，並把這高度以火星半徑的倍數表示。',
  r'A synchronous satellite of Mars (with period equal to the rotation period of Mars) is 20 400 km from the centre of Mars. The radius of Mars is 3390 km. Find the height of the satellite above the surface of Mars and express it as a multiple of the radius of Mars.',
  r'$h=20\,400-3390=17\,010\approx%s$ km \quad 1A\\$\dfrac{h}{R}=\dfrac{17\,010}{3390}=%s$ \quad 1A' % (r'17\,000', sf(hm2 / 3390)),
  r'$h=20\,400-3390=17\,010\approx%s$ km \quad 1A\\$\dfrac{h}{R}=\dfrac{17\,010}{3390}=%s$ \quad 1A' % (r'17\,000', sf(hm2 / 3390)))

dday = 2 * PI * 4.22e7
s(g, 1, 2, 3,
  r'同步衞星的軌道半徑為 $4.22\times10^{7}$ m。求衞星一天內走過的路程及它的速率。',
  r'The orbital radius of a geostationary satellite is $4.22\times10^{7}$ m. Find the distance it travels in one day and its speed.',
  r'路程 $=2\pi r=%s$ m \quad 1A\\$v=\dfrac{%s}{86\,400}=%s$ m s$^{-1}$ \quad 1A' % (sci(dday), sci(dday), sci(dday / DAY)),
  r'Distance $=2\pi r=%s$ m \quad 1A\\$v=\dfrac{%s}{86\,400}=%s$ m s$^{-1}$ \quad 1A' % (sci(dday), sci(dday), sci(dday / DAY)))

s(g, 2, 3, 4,
  r'計算同步衞星的軌道半徑。' + GZ2,
  r'Calculate the orbital radius of a geostationary satellite.' + GE2,
  r'$\dfrac{GMm}{r^2}=mr\left(\dfrac{2\pi}{T}\right)^2$ \quad 1M\\$r^3=\dfrac{(6.67\times10^{-11})(5.97\times10^{24})(86\,400)^2}{4\pi^2}$ \quad 1M\\$r=%s$ m \quad 1A' % sci(RG),
  r'$\dfrac{GMm}{r^2}=mr\left(\dfrac{2\pi}{T}\right)^2$ \quad 1M\\$r^3=\dfrac{(6.67\times10^{-11})(5.97\times10^{24})(86\,400)^2}{4\pi^2}$ \quad 1M\\$r=%s$ m \quad 1A' % sci(RG))

s(g, 2, 2, 3,
  r'同步衞星的軌道半徑為 $4.22\times10^{7}$ m。利用 $a=\omega^2r$ 計算衞星的向心加速度。',
  r'The orbital radius of a geostationary satellite is $4.22\times10^{7}$ m. Use $a=\omega^2r$ to calculate its centripetal acceleration.',
  r'$\omega=\dfrac{2\pi}{86\,400}=%s$ rad s$^{-1}$ \quad 1M\\$a=\omega^2r=%s$ m s$^{-2}$ \quad 1A' % (sci(WG), sf(WG ** 2 * 4.22e7)),
  r'$\omega=\dfrac{2\pi}{86\,400}=%s$ rad s$^{-1}$ \quad 1M\\$a=\omega^2r=%s$ m s$^{-2}$ \quad 1A' % (sci(WG), sf(WG ** 2 * 4.22e7)))

# 原為 800 kg 以 GMm/r^2 計算，與 B10-b4 MC 只差質量，改為只用 g 及 R 由地面重量推算
m_s6 = 750
W_s6 = m_s6 * g0
F_s6 = W_s6 * (RE / (3.58e7 + RE)) ** 2
s(g, 2, 3, 4,
  r'一顆質量為 750 kg 的同步衞星在離地面 $3.58\times10^{7}$ m 處運行。地球表面的重力加速度為 9.81 m s$^{-2}$，地球半徑為 $6.37\times10^{6}$ m。只利用這些數據，計算衞星在地面所受的重量，以及它在軌道上所受地球的引力。',
  r'A geostationary satellite of mass 750 kg moves $3.58\times10^{7}$ m above the ground. The acceleration due to gravity at the Earth’s surface is 9.81 m s$^{-2}$ and the radius of the Earth is $6.37\times10^{6}$ m. Using only these data, calculate the weight of the satellite on the ground and the gravitational force of the Earth on it in its orbit.',
  r'$W=mg=750(9.81)=%s$ N \quad 1A\\$r=3.58\times10^{7}+6.37\times10^{6}=%s$ m，$F\propto\dfrac{1}{r^2}$：$F=W\left(\dfrac{R}{r}\right)^2=%s\left(\dfrac{6.37\times10^{6}}{%s}\right)^2$ \quad 1M\\$=%s$ N \quad 1A' % (sf(W_s6), sci(3.58e7 + RE), sf(W_s6), sci(3.58e7 + RE), sf(F_s6)),
  r'$W=mg=750(9.81)=%s$ N \quad 1A\\$r=3.58\times10^{7}+6.37\times10^{6}=%s$ m; $F\propto\dfrac{1}{r^2}$: $F=W\left(\dfrac{R}{r}\right)^2=%s\left(\dfrac{6.37\times10^{6}}{%s}\right)^2$ \quad 1M\\$=%s$ N \quad 1A' % (sf(W_s6), sci(3.58e7 + RE), sf(W_s6), sci(3.58e7 + RE), sf(F_s6)))

M_s7 = 4 * PI ** 2 * 4.23e7 ** 3 / (G * DAY ** 2)
s(g, 2, 2, 3,
  r'一顆同步衞星的軌道半徑為 $4.23\times10^{7}$ m。由此估算地球的質量。' + GZ3,
  r'A geostationary satellite has an orbital radius of $4.23\times10^{7}$ m. Estimate the mass of the Earth from this.' + GE3,
  r'$M=\dfrac{4\pi^2r^3}{GT^2}=\dfrac{4\pi^2(4.23\times10^{7})^3}{(6.67\times10^{-11})(86\,400)^2}$ \quad 1M\\$=%s$ kg \quad 1A' % sci(M_s7),
  r'$M=\dfrac{4\pi^2r^3}{GT^2}=\dfrac{4\pi^2(4.23\times10^{7})^3}{(6.67\times10^{-11})(86\,400)^2}$ \quad 1M\\$=%s$ kg \quad 1A' % sci(M_s7))

t_s8 = 2 * (4.22e7 - RE) / 3.00e8
s(g, 2, 2, 3,
  r'同步衞星的軌道半徑為 $4.22\times10^{7}$ m，地球半徑為 $6.37\times10^{6}$ m。無線電訊號的速率為 $3.00\times10^{8}$ m s$^{-1}$。求訊號由衞星正下方的地面站發出、經衞星反射回同一地面站所需的時間。',
  r'The orbital radius of a geostationary satellite is $4.22\times10^{7}$ m and the radius of the Earth is $6.37\times10^{6}$ m. The speed of radio signals is $3.00\times10^{8}$ m s$^{-1}$. Find the time for a signal to travel from a ground station directly below the satellite to the satellite and back to the same station.',
  r'$h=4.22\times10^{7}-6.37\times10^{6}=%s$ m \quad 1M\\$t=\dfrac{2h}{v}=%s$ s \quad 1A' % (sci(4.22e7 - RE), sf(t_s8)),
  r'$h=4.22\times10^{7}-6.37\times10^{6}=%s$ m \quad 1M\\$t=\dfrac{2h}{v}=%s$ s \quad 1A' % (sci(4.22e7 - RE), sf(t_s8)))

Mp9, Tp9 = 6.42e23, 24.6
r_s9 = (G * Mp9 * (Tp9 * 3600) ** 2 / (4 * PI ** 2)) ** (1 / 3)
s(g, 2, 3, 4,
  r'某行星的質量為 $6.42\times10^{23}$ kg，自轉周期為 24.6 小時。一顆衞星要一直停留在該行星赤道上某點的正上空。求衞星的軌道半徑。' + GZ3,
  r'A planet has a mass of $6.42\times10^{23}$ kg and a rotation period of 24.6 hours. A satellite is to stay directly above a point on the planet’s equator. Find the orbital radius of the satellite.' + GE3,
  r'$T=24.6\times3600=%s$ s \quad 1M\\$r^3=\dfrac{GMT^2}{4\pi^2}$ \quad 1M\\$r=%s$ m \quad 1A' % (sci(Tp9 * 3600), sci(r_s9)),
  r'$T=24.6\times3600=%s$ s \quad 1M\\$r^3=\dfrac{GMT^2}{4\pi^2}$ \quad 1M\\$r=%s$ m \quad 1A' % (sci(Tp9 * 3600), sci(r_s9)))
# 注意：PP 有火星同步題（24.6 h），這裏改用不同表述（求半徑而非高度），數據相近；已改為 6.42e23 —— 為免重複改數據
Q[-1]['zh'] = Q[-1]['zh'].replace('6.42', '4.87').replace('24.6', '20.0')
Q[-1]['en'] = Q[-1]['en'].replace('6.42', '4.87').replace('24.6', '20.0')
Mp9, Tp9 = 4.87e23, 20.0
r_s9 = (G * Mp9 * (Tp9 * 3600) ** 2 / (4 * PI ** 2)) ** (1 / 3)
Q[-1]['ans_zh'] = r'$T=20.0\times3600=%s$ s \quad 1M\\$r^3=\dfrac{GMT^2}{4\pi^2}=\dfrac{(6.67\times10^{-11})(4.87\times10^{23})(%s)^2}{4\pi^2}$ \quad 1M\\$r=%s$ m \quad 1A' % (sci(Tp9 * 3600), sci(Tp9 * 3600), sci(r_s9))
Q[-1]['ans_en'] = r'$T=20.0\times3600=%s$ s \quad 1M\\$r^3=\dfrac{GMT^2}{4\pi^2}=\dfrac{(6.67\times10^{-11})(4.87\times10^{23})(%s)^2}{4\pi^2}$ \quad 1M\\$r=%s$ m \quad 1A' % (sci(Tp9 * 3600), sci(Tp9 * 3600), sci(r_s9))

r_s10 = (9.81 * RE ** 2 * DAY ** 2 / (4 * PI ** 2)) ** (1 / 3)
s(g, 3, 3, 4,
  r'地球表面的重力加速度為 9.81 m s$^{-2}$，地球半徑為 $6.37\times10^{6}$ m。只用這些數據，求同步衞星的軌道半徑。',
  r'The acceleration due to gravity at the Earth’s surface is 9.81 m s$^{-2}$ and the radius of the Earth is $6.37\times10^{6}$ m. Using only these data, find the orbital radius of a geostationary satellite.',
  r'地面上 $mg=\dfrac{GMm}{R^2}$，$GM=gR^2$ \quad 1M\\$r^3=\dfrac{gR^2T^2}{4\pi^2}=\dfrac{(9.81)(6.37\times10^{6})^2(86\,400)^2}{4\pi^2}$ \quad 1M\\$r=%s$ m \quad 1A' % sci(r_s10),
  r'At the surface $mg=\dfrac{GMm}{R^2}$, so $GM=gR^2$ \quad 1M\\$r^3=\dfrac{gR^2T^2}{4\pi^2}=\dfrac{(9.81)(6.37\times10^{6})^2(86\,400)^2}{4\pi^2}$ \quad 1M\\$r=%s$ m \quad 1A' % sci(r_s10))

T_s11 = 2 * PI * ((2.5 * RE) ** 3 / GM) ** 0.5
s(g, 3, 3, 4,
  r'假設地球的質量及半徑不變，但自轉得較快，使同步衞星的軌道半徑只有地球半徑的 2.5 倍。求這時地球一日的長度，答案以小時表示。' + GZ,
  r'Suppose the mass and radius of the Earth stay the same, but it rotates faster so that the orbital radius of a geostationary satellite is only 2.5 times the Earth’s radius. Find the length of a day in hours.' + GE,
  r'$r=2.5R=1.593\times10^{7}$ m \quad 1M\\$T=2\pi\sqrt{\dfrac{r^3}{GM}}=2\pi\sqrt{\dfrac{(1.593\times10^{7})^3}{(6.67\times10^{-11})(5.97\times10^{24})}}$ \quad 1M\\$=%s$ s $=%s$ h \quad 1A' % (sci(T_s11), sf(T_s11 / 3600)),
  r'$r=2.5R=1.593\times10^{7}$ m \quad 1M\\$T=2\pi\sqrt{\dfrac{r^3}{GM}}=2\pi\sqrt{\dfrac{(1.593\times10^{7})^3}{(6.67\times10^{-11})(5.97\times10^{24})}}$ \quad 1M\\$=%s$ s $=%s$ h \quad 1A' % (sci(T_s11), sf(T_s11 / 3600)))

# 原為已知質量求動能，與 B10-b4 MC 只差質量，改為由動能求質量
KE12 = 5.00e9
v12 = 2 * PI * 4.22e7 / DAY
m_s12 = 2 * KE12 / v12 ** 2
s(g, 2, 2, 3,
  r'一顆同步衞星的軌道半徑為 $4.22\times10^{7}$ m，動能為 $5.00\times10^{9}$ J。求衞星的質量。',
  r'A geostationary satellite has an orbital radius of $4.22\times10^{7}$ m and a kinetic energy of $5.00\times10^{9}$ J. Find the mass of the satellite.',
  r'$v=\dfrac{2\pi(4.22\times10^{7})}{86\,400}=%s$ m s$^{-1}$ \quad 1M\\$m=\dfrac{2KE}{v^2}=\dfrac{2(5.00\times10^{9})}{(%s)^2}=%s$ kg \quad 1A' % (sf(v12), sf(v12), sf(m_s12)),
  r'$v=\dfrac{2\pi(4.22\times10^{7})}{86\,400}=%s$ m s$^{-1}$ \quad 1M\\$m=\dfrac{2KE}{v^2}=\dfrac{2(5.00\times10^{9})}{(%s)^2}=%s$ kg \quad 1A' % (sf(v12), sf(v12), sf(m_s12)))

r_s13 = RG * 2 ** (1 / 3)
s(g, 3, 3, 4,
  r'現時同步衞星的軌道半徑為 $4.22\times10^{7}$ m。假設地球的質量變為現時的 2 倍，自轉周期及半徑不變。求新的同步衞星離地面的高度。（地球半徑 $=6.37\times10^{6}$ m）',
  r'At present the orbital radius of a geostationary satellite is $4.22\times10^{7}$ m. Suppose the mass of the Earth were doubled, with its rotation period and radius unchanged. Find the height of the new geostationary orbit above the ground. (Radius of the Earth $=6.37\times10^{6}$ m)',
  r'$r^3\propto M$，$r^{\prime}=4.22\times10^{7}\times2^{1/3}$ \quad 1M\\$=%s$ m \quad 1A\\$h=r^{\prime}-R=%s$ m \quad 1A' % (sci(4.22e7 * 2 ** (1 / 3)), sci(4.22e7 * 2 ** (1 / 3) - RE)),
  r'$r^3\propto M$, $r^{\prime}=4.22\times10^{7}\times2^{1/3}$ \quad 1M\\$=%s$ m \quad 1A\\$h=r^{\prime}-R=%s$ m \quad 1A' % (sci(4.22e7 * 2 ** (1 / 3)), sci(4.22e7 * 2 ** (1 / 3) - RE)))

# =====================================================================
# S：衞星運動（7 題）
# =====================================================================
g = 'sat'

v_u1 = (GM / 1.7e7) ** 0.5
s(g, 1, 2, 3,
  r'一顆衞星以半徑 $1.7\times10^{7}$ m 的圓形軌道繞地球運行。求衞星的速率。' + GZ2,
  r'A satellite orbits the Earth in a circular orbit of radius $1.7\times10^{7}$ m. Find its speed.' + GE2,
  r'$v=\sqrt{\dfrac{GM}{r}}=\sqrt{\dfrac{(6.67\times10^{-11})(5.97\times10^{24})}{1.7\times10^{7}}}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % sci(v_u1, 2),
  r'$v=\sqrt{\dfrac{GM}{r}}=\sqrt{\dfrac{(6.67\times10^{-11})(5.97\times10^{24})}{1.7\times10^{7}}}$ \quad 1M\\$=%s$ m s$^{-1}$ \quad 1A' % sci(v_u1, 2))

T_u2 = 2 * PI * 7.2e6 / 7.44e3
s(g, 1, 2, 3,
  r'一顆衞星以速率 $7.44\times10^{3}$ m s$^{-1}$ 在半徑 $7.2\times10^{6}$ m 的圓形軌道上繞地球運行。求衞星的周期，答案以分鐘表示。',
  r'A satellite moves around the Earth at $7.44\times10^{3}$ m s$^{-1}$ in a circular orbit of radius $7.2\times10^{6}$ m. Find its period in minutes.',
  r'$T=\dfrac{2\pi r}{v}=\dfrac{2\pi(7.2\times10^{6})}{7.44\times10^{3}}$ \quad 1M\\$=%s$ s $=%s$ min \quad 1A' % (sf(T_u2), sf(T_u2 / 60)),
  r'$T=\dfrac{2\pi r}{v}=\dfrac{2\pi(7.2\times10^{6})}{7.44\times10^{3}}$ \quad 1M\\$=%s$ s $=%s$ min \quad 1A' % (sf(T_u2), sf(T_u2 / 60)))

s(g, 2, 2, 3,
  r'衞星 A 以 $6.0\times10^{3}$ m s$^{-1}$ 的速率繞地球作圓周運動。衞星 B 的軌道半徑是 A 的 2.25 倍。求 B 的速率。',
  r'Satellite A moves in a circle around the Earth at $6.0\times10^{3}$ m s$^{-1}$. The orbital radius of satellite B is 2.25 times that of A. Find the speed of B.',
  r'$v\propto\dfrac{1}{\sqrt{r}}$：$v_B=\dfrac{6.0\times10^{3}}{\sqrt{2.25}}$ \quad 1M\\$=4.0\times10^{3}$ m s$^{-1}$ \quad 1A',
  r'$v\propto\dfrac{1}{\sqrt{r}}$: $v_B=\dfrac{6.0\times10^{3}}{\sqrt{2.25}}$ \quad 1M\\$=4.0\times10^{3}$ m s$^{-1}$ \quad 1A')

r_u4 = 2.0e6 + RE
T_u4 = 2 * PI * (r_u4 ** 3 / GM) ** 0.5
s(g, 2, 3, 4,
  r'一顆衞星在離地面 $2.0\times10^{6}$ m 處沿圓形軌道繞地球運行。求衞星的周期，答案以小時表示。' + GZ,
  r'A satellite moves in a circular orbit $2.0\times10^{6}$ m above the ground. Find its period in hours.' + GE,
  r'$r=2.0\times10^{6}+6.37\times10^{6}=8.37\times10^{6}$ m \quad 1M\\$T=2\pi\sqrt{\dfrac{r^3}{GM}}$ \quad 1M\\$=%s$ s $=%s$ h \quad 1A' % (sf(T_u4), sf(T_u4 / 3600)),
  r'$r=2.0\times10^{6}+6.37\times10^{6}=8.37\times10^{6}$ m \quad 1M\\$T=2\pi\sqrt{\dfrac{r^3}{GM}}$ \quad 1M\\$=%s$ s $=%s$ h \quad 1A' % (sf(T_u4), sf(T_u4 / 3600)))

M_u5 = 4 * PI ** 2 * (1.07e9) ** 3 / (G * (7.15 * DAY) ** 2)
s(g, 2, 3, 4,
  r'某行星的一顆衞星以半徑 $1.07\times10^{9}$ m 的圓形軌道繞行星運行，周期為 7.15 日。求行星的質量。' + GZ3,
  r'A moon of a planet moves in a circular orbit of radius $1.07\times10^{9}$ m with a period of 7.15 days. Find the mass of the planet.' + GE3,
  r'$T=7.15\times86\,400=%s$ s \quad 1M\\$M=\dfrac{4\pi^2r^3}{GT^2}=\dfrac{4\pi^2(1.07\times10^{9})^3}{(6.67\times10^{-11})(%s)^2}$ \quad 1M\\$=%s$ kg \quad 1A' % (sci(7.15 * DAY), sci(7.15 * DAY), sci(M_u5)),
  r'$T=7.15\times86\,400=%s$ s \quad 1M\\$M=\dfrac{4\pi^2r^3}{GT^2}=\dfrac{4\pi^2(1.07\times10^{9})^3}{(6.67\times10^{-11})(%s)^2}$ \quad 1M\\$=%s$ kg \quad 1A' % (sci(7.15 * DAY), sci(7.15 * DAY), sci(M_u5)))

r_u6 = RE + 1.0e6
a_u6 = GM / r_u6 ** 2
s(g, 2, 2, 3,
  r'一顆衞星在離地面 1000 km 處沿圓形軌道繞地球運行。求衞星的向心加速度。' + GZ,
  r'A satellite moves in a circular orbit 1000 km above the ground. Find its centripetal acceleration.' + GE,
  r'$r=6.37\times10^{6}+1.0\times10^{6}=7.37\times10^{6}$ m \quad 1M\\$a=\dfrac{GM}{r^2}=%s$ m s$^{-2}$ \quad 1A' % sf(a_u6),
  r'$r=6.37\times10^{6}+1.0\times10^{6}=7.37\times10^{6}$ m \quad 1M\\$a=\dfrac{GM}{r^2}=%s$ m s$^{-2}$ \quad 1A' % sf(a_u6))

r_u7 = (GM * (100 * 60) ** 2 / (4 * PI ** 2)) ** (1 / 3)
s(g, 3, 3, 4,
  r'一顆衞星繞地球運行的周期為 100 分鐘。求衞星離地面的高度。' + GZ,
  r'A satellite orbits the Earth with a period of 100 minutes. Find its height above the ground.' + GE,
  r'$T=6000$ s，$r^3=\dfrac{GMT^2}{4\pi^2}=\dfrac{(6.67\times10^{-11})(5.97\times10^{24})(6000)^2}{4\pi^2}$ \quad 1M\\$r=%s$ m \quad 1A\\$h=r-R=%s$ m \quad 1A' % (sci(r_u7), sci(r_u7 - RE)),
  r'$T=6000$ s, $r^3=\dfrac{GMT^2}{4\pi^2}=\dfrac{(6.67\times10^{-11})(5.97\times10^{24})(6000)^2}{4\pi^2}$ \quad 1M\\$r=%s$ m \quad 1A\\$h=r-R=%s$ m \quad 1A' % (sci(r_u7), sci(r_u7 - RE)))


# ---------------- 補圖（結構題） ----------------
def _addfig(prefix, fz, fe):
    hit = [q for q in Q if q['kind'] == 'SQ' and q['zh'].startswith(prefix)]
    assert len(hit) == 1, prefix
    hit[0]['fig_zh'], hit[0]['fig_en'] = fz, fe


def _pt(ang, rad):
    return rad * math.cos(math.radians(ang)), rad * math.sin(math.radians(ang))


def fig_relay(L):
    xs, ys = _pt(90, 2.4)
    x1, y1 = _pt(108, 1.0)
    x2, y2 = _pt(72, 1.0)
    ex = r'\fill (%.3f,%.3f) circle (1.8pt) node[left,inner sep=5pt] {X};' % (x1, y1)
    ex += r'\fill (%.3f,%.3f) circle (1.8pt) node[right,inner sep=5pt] {Y};' % (x2, y2)
    for (a, b_, c_, d_) in ((x1, y1, xs, ys), (xs, ys, x2, y2)):
        mx, my = (a + c_) / 2, (b_ + d_) / 2
        ex += r'\draw[%s] (%.3f,%.3f) -- (%.3f,%.3f);\draw (%.3f,%.3f) -- (%.3f,%.3f);' % (AR, a, b_, mx, my, mx, my, c_, d_)
    return earth_top(L, ro=2.4, sats=[(90, 'S', 'above')], rot=False, extra=ex)


def fig_drift(L):
    lab = {'zh': '衞星', 'en': 'satellite'}[L]
    return earth_top(L, ro=2.4, sats=[(60, lab, 'above right')], ground=[(60, 'X')], radial=60, vel=[(60, 1)])


def fig_west(L):
    return earth_top(L, ro=2.4, sats=[(45, 'W', 'above right')], vel=[(45, -1)])


def fig_geo_v(L):
    ex = r'\node[fill=white,inner sep=1pt] at (%.3f,%.3f) {$r$};' % _pt(38, 1.75)
    return earth_top(L, ro=2.4, sats=[(45, 'S', 'above right')], vel=[(45, 1)], radial=45, extra=ex)


def fig_pq(L):
    xp, yp = _pt(30, 1.6)
    ex = r'\draw[dashed] (0,0) circle (1.6);' + sat_mark(xp, yp) + r'\node at (%.3f,%.3f) {P};' % _pt(21, 1.85)
    ex += r'\draw[thin] (0,0) -- (%.3f,%.3f);' % _pt(30, 2.8)
    ex += sat_mark(*_pt(30, 2.8)) + r'\node at (%.3f,%.3f) {Q};' % _pt(24, 3.1)
    return earth_top(L, ro=2.8, sats=[], rot=False, extra=ex)


def fig_h(L):
    x, y = _pt(40, 2.4)
    ex = r'\draw (0,0) -- (%.3f,%.3f);' % (x, y)
    ex += r'\node[fill=white,inner sep=1pt] at (%.3f,%.3f) {$R$};' % _pt(40, 0.55)
    ex += r'\node[fill=white,inner sep=1pt] at (%.3f,%.3f) {$h$};' % _pt(40, 1.7)
    ex += r'\fill (%.3f,%.3f) circle (1.3pt);' % _pt(40, 1.0)
    return earth_top(L, ro=2.4, sats=[(40, 'S', 'above right')], rot=False, extra=ex, cap=False)


_addfig('兩個在赤道上、相距不遠的地面站', fig_relay('zh'), fig_relay('en'))
_addfig('一顆衞星在赤道平面上沿地球自轉方向運行，軌道半徑為 $4.00', fig_drift('zh'), fig_drift('en'))
_addfig('衞星 W 在赤道平面上運行', fig_west('zh'), fig_west('en'))
_addfig('一顆同步衞星在半徑 $4.22\\times10^{7}$ m 的軌道上，由西向東', fig_geo_v('zh'), fig_geo_v('en'))
_addfig('衞星 P 和 Q 在同一平面上', fig_pq('zh'), fig_pq('en'))
_addfig('一顆質量為 $m$ 的地球觀測衞星', fig_h('zh'), fig_h('en'))


# ---------------- 自我檢查 ----------------
def _selfcheck():
    for opts, cor, let in CHECK:
        assert opts['ABCD'.index(let)] == cor, (opts, cor, let)
        assert len(set(opts)) == 4, opts
    from collections import Counter
    cnt = Counter((q['topic'], q['kind']) for q in Q)
    want = {('geo', 'MC'): 33, ('geo', 'SQ'): 20, ('geo', 'S'): 13, ('sat', 'MC'): 17, ('sat', 'SQ'): 10, ('sat', 'S'): 7}
    assert dict(cnt) == want, cnt
    for q in Q:
        if q['kind'] == 'MC':
            ks = [k for k in ('opts', 'opts_zh', 'opts_en') if k in q]
            assert ks, q['zh'][:30]
            for k in ks:
                assert len(q[k]) == 4 and len(set(q[k])) == 4, q[k]
        if q['kind'] == 'SQ':
            tot = sum(p['marks'] for p in q['parts'])
            assert 2 <= tot <= 8 and 2 <= len(q['parts']) <= 4, (tot, q['zh'][:30])
        if q['kind'] == 'S':
            assert 2 <= q['marks'] <= 3
    nsq = [q for q in Q if q['kind'] == 'SQ']
    assert sum(1 for q in nsq if 'fig' in q or 'fig_zh' in q) * 2 >= len(nsq)
    d = Counter(q['diff'] for q in Q)
    assert 25 <= d[1] <= 35 and 45 <= d[2] <= 55 and 15 <= d[3] <= 25, d
    return cnt, d, Counter(q['answer'] for q in Q if q['kind'] == 'MC')


_RES = _selfcheck()

if __name__ == '__main__':
    print(_RES)
    print('figs', sum(1 for q in Q if 'fig' in q or 'fig_zh' in q or any('fig' in p for p in q.get('parts', []))))
