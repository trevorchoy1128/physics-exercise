# C1 新題（批次 C1-b7）：成像作圖、可見範圍、轉鏡與兩鏡（綜合題及難題：多步作圖、逆向找鏡位置、轉鏡與可見範圍結合）
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
from figlib import thermometer, bulb
import math, random
from decimal import Decimal, ROUND_HALF_UP

TOPICS = {'draw': {'zh': '成像作圖', 'en': 'Ray diagrams for plane mirrors'},
          'view': {'zh': '可見範圍', 'en': 'Field of view'},
          'rot': {'zh': '轉鏡與兩鏡', 'en': 'Rotating mirrors and two mirrors'}}
T = 'draw'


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


def dp(x, k=1):
    v = Decimal(repr(float('%.12g' % x))).quantize(Decimal(1).scaleb(-k), rounding=ROUND_HALF_UP)
    return '%.*f' % (k, v)


def dg(x):
    """角度文字（數學模式內）。"""
    return r'%s^\circ' % x


def deg(x):
    return r'$%s^\circ$' % x


def tand(a):
    return math.tan(math.radians(a))


def atand(x):
    return math.degrees(math.atan(x))


# ---------------- 圖 ----------------
END = r'\end{tikzpicture}'


def pic(body, s=0.5):
    return (r'\begin{tikzpicture}[x=%.2fcm,y=%.2fcm,font=\small,line cap=round,line join=round]' % (s, s)) + body + END


def grid(x0, y0, x1, y1):
    return r'\draw[gray!45,line width=0.3pt,step=1] (%g,%g) grid (%g,%g);' % (x0, y0, x1, y1)


def mirror(x1, y1, x2, y2, side=1, h=0.28, step=0.4, lw='1.4pt'):
    """平面鏡：粗線，背面加斜線。side=+1 斜線在由 (x1,y1) 望向 (x2,y2) 的左邊。"""
    L = math.hypot(x2 - x1, y2 - y1)
    ux, uy = (x2 - x1) / L, (y2 - y1) / L
    nx, ny = -uy * side, ux * side
    b = r'\draw[line width=%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (lw, x1, y1, x2, y2)
    n = int(L / step)
    for i in range(n + 1):
        px, py = x1 + ux * (i * L / n), y1 + uy * (i * L / n)
        b += r'\draw[line width=0.4pt] (%.3f,%.3f) -- (%.3f,%.3f);' % (px, py, px + h * (nx * 0.85 - ux * 0.55), py + h * (ny * 0.85 - uy * 0.55))
    return b


def ray(x1, y1, x2, y2, opt='thick'):
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    return (r'\draw[%s,-{Stealth[length=2.4mm]}] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, x1, y1, mx, my) +
            r'\draw[%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, mx, my, x2, y2))


def line(x1, y1, x2, y2, opt=''):
    return r'\draw[%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, x1, y1, x2, y2)


def dline(x1, y1, x2, y2):
    return r'\draw[dashed] (%.3f,%.3f) -- (%.3f,%.3f);' % (x1, y1, x2, y2)


def dot(x, y, lab='', pos='above', r='2pt'):
    s = r'\fill (%.3f,%.3f) circle (%s);' % (x, y, r)
    if lab:
        s += r'\node[%s,inner sep=2.5pt] at (%.3f,%.3f) {%s};' % (pos, x, y, lab)
    return s


def node(x, y, t, pos='', extra=''):
    o = ','.join(v for v in (pos, 'inner sep=2pt', extra) if v)
    return r'\node[%s] at (%.3f,%.3f) {%s};' % (o, x, y, t)


def eye(x, y, ang=0, lab='', k=1.0, d=0.62):
    """側視眼睛：前端（瞳孔一邊）在 (x,y)，望向 ang 方向（度）。尺寸以 cm 計。lab 放在眼睛後方。"""
    s = (r'\begin{scope}[shift={(%.3f,%.3f)},x=%.2fcm,y=%.2fcm,rotate=%.1f]' % (x, y, k, k, ang) +
         r'\draw[line width=0.6pt] (-0.42,0) .. controls (-0.28,0.17) and (-0.12,0.17) .. (0,0) .. controls (-0.12,-0.17) and (-0.28,-0.17) .. (-0.42,0);'
         r'\fill (-0.1,0) circle (0.065);\end{scope}')
    if lab:
        c, sn = math.cos(math.radians(ang)), math.sin(math.radians(ang))
        s += r'\node[inner sep=1pt] at ([xshift=%.3fcm,yshift=%.3fcm]%.3f,%.3f) {%s};' % (-d * k * c, -d * k * sn, x, y, lab)
    return s


def arcang(cx, cy, r, a1, a2, lab='', lr=None, opt='line width=0.5pt'):
    s = r'\draw[%s] (%.3f,%.3f) arc[start angle=%.2f,end angle=%.2f,radius=%.3f];' % (
        opt, cx + r * math.cos(math.radians(a1)), cy + r * math.sin(math.radians(a1)), a1, a2, r)
    if lab:
        am = math.radians((a1 + a2) / 2)
        lr = lr or r + 0.55
        s += r'\node[inner sep=1pt,font=\footnotesize] at (%.3f,%.3f) {%s};' % (cx + lr * math.cos(am), cy + lr * math.sin(am), lab)
    return s


def dim(x1, y1, x2, y2, lab, off=0.0, pos='midway,above', ext=True):
    """兩端箭咀的尺寸線，off 為向左法線方向平移。"""
    L = math.hypot(x2 - x1, y2 - y1)
    nx, ny = -(y2 - y1) / L, (x2 - x1) / L
    a1, b1, a2, b2 = x1 + nx * off, y1 + ny * off, x2 + nx * off, y2 + ny * off
    s = (r'\draw[{Stealth[length=1.7mm]}-{Stealth[length=1.7mm]},line width=0.5pt] (%.3f,%.3f) -- (%.3f,%.3f) node[%s,inner sep=2pt,font=\footnotesize] {%s};'
         % (a1, b1, a2, b2, pos, lab))
    if ext and off:
        s += r'\draw[gray,line width=0.3pt] (%.3f,%.3f) -- (%.3f,%.3f) (%.3f,%.3f) -- (%.3f,%.3f);' % (
            x1, y1, a1 + nx * 0.12 * (1 if off > 0 else -1), b1 + ny * 0.12 * (1 if off > 0 else -1),
            x2, y2, a2 + nx * 0.12 * (1 if off > 0 else -1), b2 + ny * 0.12 * (1 if off > 0 else -1))
    return s


def person(x, h, eye_h, face=1, lab=True, s=1.0):
    """側視人（簡筆）：腳在 (x,0)，頭頂高 h，眼高 eye_h；face=+1 面向右。"""
    hr = (h - eye_h) * 1.0
    hr = max(hr, 0.18)
    cy = h - hr
    b = r'\draw[line width=0.7pt] (%.3f,%.3f) circle (%.3f);' % (x, cy, hr)
    neck = cy - hr
    hip = neck - (neck) * 0.45
    b += r'\draw[line width=0.7pt] (%.3f,%.3f) -- (%.3f,%.3f);' % (x, neck, x, hip)
    b += r'\draw[line width=0.7pt] (%.3f,%.3f) -- (%.3f,0) (%.3f,%.3f) -- (%.3f,0);' % (x, hip, x - 0.25, x, hip, x + 0.25)
    b += r'\draw[line width=0.7pt] (%.3f,%.3f) -- (%.3f,%.3f) (%.3f,%.3f) -- (%.3f,%.3f);' % (
        x, neck - 0.15, x - 0.35, hip + 0.2, x, neck - 0.15, x + 0.35, hip + 0.2)
    b += r'\fill (%.3f,%.3f) circle (1.6pt);' % (x + face * hr * 0.55, eye_h)
    return b


def table(rows, cw=1.5, hw=2.6, rh=0.62):
    ncol = len(rows[0][1]) + 1
    W = hw + (ncol - 1) * cw
    H = rh * len(rows)
    b = r'\begin{tikzpicture}[font=\small]' + r'\draw (0,0) rectangle (%.2f,%.2f);' % (W, -H)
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


def two(fn):
    """fn(L) -> tikz；回傳 fig_zh / fig_en。"""
    return {'fig_zh': fn('zh'), 'fig_en': fn('en')}


def refl_pt(o, e, m1, m2):
    """o 經直線 m1-m2 反射到 e 的反射點（用像點法）。"""
    ix, iy = image(o, m1, m2)
    # 交點：I->E 與鏡線
    x1, y1 = ix, iy
    x2, y2 = e
    x3, y3 = m1
    x4, y4 = m2
    den = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
    t = ((x1 - x3) * (y3 - y4) - (y1 - y3) * (x3 - x4)) / den
    return (x1 + t * (x2 - x1), y1 + t * (y2 - y1))


def image(p, m1, m2):
    (x, y), (ax, ay), (bx, by) = p, m1, m2
    dx, dy = bx - ax, by - ay
    t = ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy)
    fx, fy = ax + t * dx, ay + t * dy
    return (2 * fx - x, 2 * fy - y)


# ---------------- 題目 helper ----------------
CHECK = []
_LET = list('ABCD' * 13)
random.Random(2026).shuffle(_LET)
_LET = _LET[:50]
_li = [0]


def mc(diff, zh, en, correct, wrong, why_zh, why_en, **kw):
    letter = _LET[_li[0]]
    _li[0] += 1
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


def sq(diff, zh, en, parts, **kw):
    d = {'kind': 'SQ', 'diff': diff, 'topic': T, 'zh': zh, 'en': en, 'parts': parts}
    d.update(kw)
    return d


def P(marks, lines, zh, en, ms_zh, ms_en, mark, **kw):
    d = {'marks': marks, 'lines': lines, 'zh': zh, 'en': en, 'ms_zh': ms_zh, 'ms_en': ms_en, 'mark': mark}
    d.update(kw)
    return d


def s(diff, marks, lines, zh, en, ans_zh, ans_en, **kw):
    d = {'kind': 'S', 'diff': diff, 'topic': T, 'marks': marks, 'lines': lines, 'zh': zh, 'en': en,
         'ans_zh': ans_zh, 'ans_en': ans_en}
    d.update(kw)
    return d


Q = []

# =====================================================================
# 課題一：成像作圖（draw）
# =====================================================================
T = 'draw'

# ---------- MC ----------
# D-MC1 易：水面反射，找反射點（方格）
O, E = (1, 2), (7, 4)
X = refl_pt(O, E, (0, 0), (9, 0))
assert abs(X[0] - 3) < 1e-9 and abs(X[1]) < 1e-9


def f_dmc1(L):
    b = grid(0, 0, 9, 5) + mirror(0, 0, 9, 0, side=-1)
    b += dot(1, 2, 'L', 'above') + eye(7, 4, -135, 'E')
    for x, t in zip((2, 3, 4, 5), 'PQRS'):
        b += r'\draw[line width=0.6pt] (%d,0) -- (%d,0.3);' % (x, x) + node(x, 0.3, t, 'above')
    b += node(9, 0, '水面' if L == 'zh' else 'water surface', 'right')
    return pic(b, 0.55)


Q.append(mc(1,
    r'晚上，平靜的水面可視為一塊平面鏡。下圖繪於方格上，L 為一盞小燈，一名學生的眼睛在 E。由 L 發出、經水面反射後進入眼睛的光線，在水面上哪一點反射？',
    r'At night, a calm water surface can be regarded as a plane mirror. The figure is drawn on a grid. L is a small lamp and the eye of a student is at E. At which point on the water surface is the light from L reflected into the eye?',
    'Q', ['P', 'R', 'S'],
    r'L 的像 L′ 在水面下 2 格（L 正下方）。連接 L′ 與 E 的直線向上升 6 格時向右移 6 格，升 2 格（到達水面）時向右移 2 格，即與水面交於 L 右方 2 格的 Q。R 是 L 與 E 的水平中點，只有當 L 和 E 與水面等高時反射點才在中點；P 和 S 不能令入射角等於反射角。',
    r'The image L′ is 2 squares below the water surface, directly below L. The line from L′ to E rises 6 squares while moving 6 squares to the right, so it reaches the surface after moving 2 squares, i.e. at Q. R is the horizontal mid-point between L and E, which is correct only if L and E are at the same height above the water; P and S do not make the angle of incidence equal to the angle of reflection.',
    **two(f_dmc1)))

# D-MC2 易：像點的特性（判斷）
Q.append(mc(1,
    r'一名學生用作圖法找出平面鏡前一個點物體 O 的像 I。以下哪些陳述是正確的？\\(1) 連接 O 與 I 的直線與鏡面垂直。\\(2) 鏡面（或其延長線）平分 O 與 I 之間的連線。\\(3) 眼睛移到另一位置時，I 的位置亦會改變。',
    r'A student uses a ray diagram to locate the image I of a point object O in front of a plane mirror. Which of the following statements are correct?\\(1) The line joining O and I is perpendicular to the mirror.\\(2) The mirror (or its extension) bisects the line joining O and I.\\(3) When the eye moves to another position, the position of I also changes.',
    st('12'), [st('1'), st('23'), st('123')],
    r'平面鏡的像與物對鏡面對稱：OI 垂直於鏡面，而且像距等於物距，所以鏡面平分 OI。像的位置只由物體和鏡決定，與眼睛的位置無關，所以 (3) 錯；不同位置的眼睛看見的反射光線，延長後都相交於同一像點。',
    r'The image and the object are symmetrical about the mirror: OI is perpendicular to the mirror and the image distance equals the object distance, so the mirror bisects OI. The image position depends only on the object and the mirror, not on the eye, so (3) is wrong: the reflected rays reaching eyes at different positions all appear to come from the same image point.'))

# D-MC3 易：實線與虛線
Q.append(mc(1,
    r'畫由物體 O 經平面鏡反射進入眼睛 E 的光線圖時，先找出 O 的像 I，再以直線連接 I 與 E。這條直線應怎樣畫？',
    r'In drawing a ray diagram showing light from an object O reflected by a plane mirror into an eye E, the image I of O is located first and a straight line is then drawn joining I and E. How should this line be drawn?',
    ('鏡前的一段畫實線，箭咀指向 E；鏡後的一段畫虛線，不加箭咀', 'The part in front of the mirror is a solid line with an arrow pointing towards E; the part behind the mirror is a dashed line without an arrow'),
    [('整條直線畫實線，箭咀指向 E', 'The whole line is solid with an arrow pointing towards E'),
     ('鏡前的一段畫虛線；鏡後的一段畫實線，箭咀指向鏡面', 'The part in front of the mirror is dashed; the part behind the mirror is solid with an arrow pointing towards the mirror'),
     ('鏡前的一段畫實線，箭咀指向鏡面；鏡後的一段畫虛線', 'The part in front of the mirror is solid with an arrow pointing towards the mirror; the part behind the mirror is dashed')],
    r'光真正走過的只有鏡前的一段（由反射點射向眼睛），所以畫實線並以箭咀表示光射向 E。鏡後沒有光，那一段只是反射光線的延長線，表示光看來由 I 發出，所以畫虛線而不加箭咀。箭咀指向鏡面表示光由眼睛射出，是錯的。',
    r'Light actually travels only along the part in front of the mirror (from the point of reflection to the eye), so it is solid with an arrow towards E. No light exists behind the mirror; that part is only the extension of the reflected ray showing that light appears to come from I, so it is dashed with no arrow. An arrow towards the mirror would mean light leaves the eye, which is wrong.'))

# D-MC4 易：平放鏡的反射點
a, b, Lh = 0.30, 0.60, 1.2
x = Lh * a / (a + b)
assert abs(x - 0.40) < 1e-9
Q.append(mc(1,
    r'一塊平面鏡平放在桌上。一盞小燈在鏡面上方 0.30 m，一名學生的眼睛在鏡面上方 0.60 m，眼睛與小燈的水平距離為 1.2 m。由小燈發出、經鏡反射進入眼睛的光線，其反射點與小燈正下方的點相距多遠？',
    r'A plane mirror lies flat on a table. A small lamp is 0.30 m above the mirror and the eye of a student is 0.60 m above the mirror. The horizontal distance between the eye and the lamp is 1.2 m. How far is the point of reflection of the light from the lamp to the eye from the point directly below the lamp?',
    '0.40 m', ['0.60 m', '0.80 m', '1.2 m'],
    r'燈的像在鏡下 0.30 m。由像到眼睛的直線，豎直方向共 0.30 + 0.60 = 0.90 m，水平 1.2 m；到達鏡面時豎直方向走了 0.30 m，所以水平距離 $=1.2\times\dfrac{0.30}{0.90}=0.40$ m。0.60 m 是中點（只有燈和眼睛等高時才對）；0.80 m 是比例倒轉；1.2 m 誤以為在眼睛正下方反射。',
    r'The image of the lamp is 0.30 m below the mirror. The line from the image to the eye covers 0.30 + 0.60 = 0.90 m vertically and 1.2 m horizontally; it meets the mirror after 0.30 m vertically, so the horizontal distance $=1.2\times\dfrac{0.30}{0.90}=0.40$ m. 0.60 m is the mid-point (only true if lamp and eye are at the same height); 0.80 m uses the inverted ratio; 1.2 m wrongly takes the reflection point directly below the eye.'))

# D-MC5 中：兩塊互相垂直的鏡，先後兩次反射的像
def f_dmc5(L):
    b = grid(-5, -4, 7, 6) + mirror(0, 0, 7, 0, side=-1) + mirror(0, 0, 0, 6, side=1)
    b += node(7, 0, 'M$_1$', 'right') + node(0, 6, 'M$_2$', 'above')
    b += dot(3, 2, 'O', 'above right')
    for (px, py), t, p in (((-3, 2), 'P', 'above left'), ((3, -2), 'Q', 'below right'), ((-3, -2), 'R', 'below left'), ((-2, -3), 'S', 'below right')):
        b += r'\draw[line width=0.8pt] (%.2f,%.2f) -- (%.2f,%.2f) (%.2f,%.2f) -- (%.2f,%.2f);' % (px - 0.22, py - 0.22, px + 0.22, py + 0.22, px - 0.22, py + 0.22, px + 0.22, py - 0.22)
        b += node(px, py, t, p)
    return pic(b, 0.45)


Q.append(mc(2,
    r'兩塊平面鏡 M$_1$ 和 M$_2$ 互相垂直放置。下圖為繪於方格上的頂視圖，O 為一個點物體。由 O 發出的一條光線先被 M$_1$ 反射，再被 M$_2$ 反射，然後進入一名觀察者的眼睛。觀察者看見的像在哪一點？',
    r'Two plane mirrors M$_1$ and M$_2$ are placed perpendicular to each other. The figure is a top view drawn on a grid, and O is a point object. A ray from O is reflected first by M$_1$ and then by M$_2$ before entering the eye of an observer. At which point is the image seen by the observer?',
    'R', ['P', 'Q', 'S'],
    r'光先經 M$_1$ 反射，看來由 O 在 M$_1$ 中的像 Q 發出；再經 M$_2$ 反射，看來由 Q 在 M$_2$（的延長線）中的像發出，即 Q 向左對稱過 M$_2$ 到 R。P 是只經 M$_2$ 反射一次的像，Q 是只經 M$_1$ 反射一次的像；S 把坐標的橫向與縱向調轉了。',
    r'After reflection by M$_1$, the light appears to come from Q, the image of O in M$_1$. After reflection by M$_2$, it appears to come from the image of Q in (the extension of) M$_2$, i.e. R. P is the image formed by M$_2$ only and Q by M$_1$ only; S has the horizontal and vertical distances swapped.',
    fig=f_dmc5('zh')))

# D-MC6 中：激光射中目標
a, b, Lh = 0.50, 1.5, 2.4
x = Lh * a / (a + b)
assert abs(x - 0.60) < 1e-9
Q.append(mc(2,
    r'一名學生把激光筆 L 放在牆上一塊平面鏡前 0.50 m，目標 T 在鏡前 1.5 m。L 與 T 沿與鏡面平行的方向相距 2.4 m。激光要射向鏡上哪一點，反射後才會射中 T？該點與 L 正對鏡面之點相距多遠？',
    r'A student places a laser pointer L 0.50 m in front of a plane mirror on a wall. A target T is 1.5 m in front of the mirror. L and T are 2.4 m apart in the direction parallel to the mirror. The laser must be aimed at a point on the mirror so that the reflected beam hits T. How far is this point from the point on the mirror directly opposite L?',
    '0.60 m', ['0.80 m', '1.2 m', '1.8 m'],
    r'T 的像在鏡後 1.5 m。由 L 射向 T 的像的直線與鏡面相交處即為反射點：$x=2.4\times\dfrac{0.50}{0.50+1.5}=0.60$ m。0.80 m 是 $2.4\times\dfrac{0.50}{1.5}$（漏加 0.50）；1.2 m 是中點；1.8 m 是比例倒轉。',
    r'The image of T is 1.5 m behind the mirror. The point of reflection is where the line from L to this image crosses the mirror: $x=2.4\times\dfrac{0.50}{0.50+1.5}=0.60$ m. 0.80 m is $2.4\times\dfrac{0.50}{1.5}$ (0.50 not added); 1.2 m is the mid-point; 1.8 m uses the inverted ratio.'))

# D-MC8 中：斜放的鏡，反射光線經過哪點
O = (4, 1); X = (3, 3)
Iy = image(O, (0, 0), (7, 7))
assert Iy == (1, 4)
dxr, dyr = X[0] - Iy[0], X[1] - Iy[1]
assert (X[0] + 2 * dxr, X[1] + 2 * dyr) == (7, 1)


def f_dmc8(L):
    b = grid(0, 0, 8, 7) + mirror(0, 0, 7, 7, side=1)
    b += dot(4, 1, 'O', 'below right') + ray(4, 1, 3, 3)
    b += node(3, 3, 'X', 'above left', 'inner sep=4pt')
    for (px, py), t, p in (((7, 1), 'P', 'below'), ((6, 4), 'Q', 'right'), ((7, 3), 'R', 'right'), ((5, 1), 'S', 'below')):
        b += dot(px, py, t, p, r='1.8pt')
    return pic(b, 0.55)


Q.append(mc(2,
    r'下圖繪於方格上。一塊平面鏡與格線成 $45^\circ$。由點物體 O 發出的一條光線射到鏡上的 X 點。反射光線會經過哪一點？',
    r'The figure is drawn on a grid. A plane mirror makes $45^\circ$ with the grid lines. A ray from a point object O strikes the mirror at X. Which point will the reflected ray pass through?',
    'P', ['Q', 'R', 'S'],
    r'先找 O 的像 O′：O 在鏡的右下方，對稱過鏡面後 O′ 在 X 的左方 2 格、上方 1 格。反射光線看來由 O′ 發出，所以沿 O′X 的延長線射出：每向右 2 格向下 1 格，經過 X 右方 4 格、下方 2 格的 P。Q、R 和 S 都不在 O′X 的延長線上，射向這些點的光線不能令入射角等於反射角。',
    r'First locate the image O′ of O: reflecting O in the mirror gives O′ 2 squares to the left of and 1 square above X. The reflected ray appears to come from O′, so it travels along O′X extended: 1 square down for every 2 squares to the right, passing P, 4 squares right of and 2 squares below X. Q, R and S do not lie on O′X extended, so rays towards them would not make the angle of incidence equal to the angle of reflection.',
    fig=f_dmc8('zh')))

# D-MC9 中：由物和像逆向找鏡
def f_dmc9(L):
    b = grid(0, 0, 8, 7)
    b += dot(1, 1, 'O', 'below right') + dot(5, 5, 'I', 'above left')
    b += r'\draw[line width=0.9pt] (0.5,0.5) -- (6.5,6.5);' + node(6.5, 6.5, 'p', 'above right')
    b += r'\draw[line width=0.9pt] (0.5,5.5) -- (5.5,0.5);' + node(0.5, 5.5, 'q', 'above left')
    b += r'\draw[line width=0.9pt] (3,0) -- (3,7);' + node(3, 7, 'r', 'above')
    b += r'\draw[line width=0.9pt] (1.5,6.5) -- (7.5,0.5);' + node(7.5, 0.5, 's', 'below right')
    return pic(b, 0.55)


Q.append(mc(2,
    r'下圖繪於方格上。I 是點物體 O 經一塊平面鏡所成的像，但平面鏡沒有畫出。圖中的直線 p、q、r 和 s 之中，哪一條表示平面鏡的位置？',
    r'The figure is drawn on a grid. I is the image of a point object O formed by a plane mirror, but the mirror is not shown. Which of the lines p, q, r and s shows the position of the mirror?',
    ('直線 q', 'line q'), [('直線 p', 'line p'), ('直線 r', 'line r'), ('直線 s', 'line s')],
    r'鏡面是 OI 的垂直平分線：它必須垂直於 OI，並通過 OI 的中點（右 2 格、上 2 格，即 (3, 3)）。q 與 OI 垂直並經過該中點。p 是 OI 本身；r 經過中點但不垂直於 OI；s 垂直於 OI 但不經過中點（像距不等於物距）。',
    r'The mirror is the perpendicular bisector of OI: it must be perpendicular to OI and pass through its mid-point (2 squares right and 2 squares up from O). Line q satisfies both. p is OI itself; r passes through the mid-point but is not perpendicular to OI; s is perpendicular to OI but misses the mid-point (image distance not equal to object distance).',
    fig=f_dmc9('zh')))

# D-MC10 中：斜鏡中箭咀的像
A, B = (5, 1), (5, 3)
assert image(A, (0, 0), (7, 7)) == (1, 5) and image(B, (0, 0), (7, 7)) == (3, 5)


def f_dmc10(L):
    b = grid(0, 0, 8, 7) + mirror(0, 0, 7, 7, side=1)
    b += r'\draw[line width=1.2pt,-{Stealth[length=2.6mm]}] (5,1) -- (5,3);' + node(5, 1, 'A', 'below') + node(5, 3, 'B', 'right')
    return pic(b, 0.55)


Q.append(mc(2,
    r'下圖繪於方格上。一塊平面鏡與格線成 $45^\circ$，箭咀形物體 AB 豎直地放在鏡前。AB 的像怎樣？',
    r'The figure is drawn on a grid. A plane mirror makes $45^\circ$ with the grid lines and an arrow-shaped object AB stands vertically in front of it. What is the image of AB like?',
    ('水平，箭咀指向右', 'horizontal, with the arrowhead pointing to the right'),
    [('水平，箭咀指向左', 'horizontal, with the arrowhead pointing to the left'),
     ('豎直，箭咀向上', 'vertical, with the arrowhead pointing upwards'),
     ('豎直，箭咀向下', 'vertical, with the arrowhead pointing downwards')],
    r'逐點找像：A 對稱過鏡面後 A′ 在 A 左方 4 格、上方 4 格；B 對稱後 B′ 在 B 左方 2 格、上方 2 格。A′ 與 B′ 在同一水平格線上，B′ 在 A′ 右方 2 格，所以像是水平的箭咀，指向右。以為像必定與物同一方向（豎直）是常見錯誤；斜鏡會把像轉向。',
    r'Locate the image point by point: A′ is 4 squares left of and 4 squares above A; B′ is 2 squares left of and 2 squares above B. A′ and B′ lie on the same horizontal grid line, with B′ 2 squares to the right of A′, so the image is a horizontal arrow pointing to the right. Assuming the image must have the same orientation as the object (vertical) is a common mistake; an inclined mirror turns the image.',
    fig=f_dmc10('zh')))

# D-MC11 中：兩部感應器的反射點相距
a, b = 0.60, 0.90
k11 = a / (a + b)
x1, x2 = 1.0 * k11, 2.5 * k11
assert abs(x2 - x1 - 0.60) < 1e-9
Q.append(mc(2,
    r'一盞細小的指示燈 L 在牆上一塊平面鏡前 0.60 m。兩部光感應器 S$_1$ 和 S$_2$ 都在鏡前 0.90 m，沿與鏡面平行的方向分別與 L 相距 1.0 m 和 2.5 m（在 L 的同一側）。由 L 發出的光經鏡反射後射到兩部感應器。射到 S$_1$ 和 S$_2$ 的兩條光線，在鏡上的反射點相距多遠？',
    r'A small indicator lamp L is 0.60 m in front of a plane mirror on a wall. Two light sensors S$_1$ and S$_2$ are both 0.90 m in front of the mirror, at distances 1.0 m and 2.5 m from L (on the same side of L) in the direction parallel to the mirror. Light from L is reflected by the mirror to both sensors. How far apart are the points of reflection of the two rays reaching S$_1$ and S$_2$?',
    '0.60 m', ['0.75 m', '1.0 m', '1.5 m'],
    r'L 的像在鏡後 0.60 m。每條光線的反射點與 L 正對鏡面之點的距離 $=x\times\dfrac{0.60}{0.60+0.90}=0.4x$：S$_1$ 為 0.40 m，S$_2$ 為 1.0 m，相距 0.60 m。0.75 m 是誤用中點（0.50 m 和 1.25 m）；1.0 m 是 S$_2$ 的反射點位置；1.5 m 是兩部感應器之間的距離。',
    r'The image of L is 0.60 m behind the mirror. Each point of reflection is at $x\times\dfrac{0.60}{0.60+0.90}=0.4x$ from the point directly opposite L: 0.40 m for S$_1$ and 1.0 m for S$_2$, so they are 0.60 m apart. 0.75 m wrongly uses mid-points (0.50 m and 1.25 m); 1.0 m is the position for S$_2$ alone; 1.5 m is the separation of the two sensors.'))

# D-MC12 中：用眼睛的像作圖
Q.append(mc(2,
    r'要畫出由物體 O 經平面鏡反射進入眼睛 E 的光線，小明不找 O 的像，而是先找出 E 的像 E′，再以直線連接 O 與 E′，與鏡面交於 X，然後畫 O → X → E。以下哪一項正確評論小明的做法？',
    r'To draw the ray from an object O reflected by a plane mirror into an eye E, Siu-ming does not locate the image of O. Instead, he locates the image E′ of E, joins O and E′ with a straight line meeting the mirror at X, and then draws O → X → E. Which of the following correctly comments on his method?',
    ('做法正確，X 與用 O 的像所找出的反射點相同', 'The method is correct; X is the same point of reflection as that found using the image of O'),
    [('做法錯誤，因為光由 O 射向眼睛，不是由眼睛射出', 'The method is wrong because light travels from O to the eye, not from the eye'),
     ('做法錯誤，X 會在正確的反射點與 O 之間', 'The method is wrong; X lies between the correct point of reflection and O'),
     ('只有 O 和 E 與鏡面的距離相等時，做法才正確', 'The method is correct only if O and E are at equal distances from the mirror')],
    r'整幅圖對鏡面對稱：直線 OE′ 是直線 O′E 對鏡面的鏡像，兩者在鏡面上交於同一點，所以 X 就是正確的反射點，而且 OX 與 XE 對法線的夾角相等。作圖只是找反射點的幾何方法，不表示光由眼睛射出；箭咀仍應由 O 指向 E。',
    r'The whole diagram is symmetrical about the mirror: line OE′ is the mirror image of line O′E, and the two meet the mirror at the same point, so X is the correct point of reflection and OX and XE make equal angles with the normal. The construction is only a geometrical method of finding the point; it does not mean light leaves the eye, and the arrows must still point from O towards E.'))

# D-MC13 中：互相垂直的兩鏡，最後光線方向
def f_dmc13(L):
    b = mirror(0, 0, 6, 0, side=-1) + mirror(0, 0, 0, 5, side=1)
    b += node(6, 0, 'M$_1$', 'right') + node(0, 5, 'M$_2$', 'above')
    b += ray(6, 4.5, 3, 0)
    return pic(b, 0.6)


Q.append(mc(2,
    r'兩塊平面鏡 M$_1$ 和 M$_2$ 互相垂直。一條光線射向 M$_1$，如下圖所示。光線先後被 M$_1$ 和 M$_2$ 各反射一次。最後射出的光線怎樣？',
    r'Two plane mirrors M$_1$ and M$_2$ are perpendicular to each other. A ray strikes M$_1$ as shown. The ray is reflected once by M$_1$ and then once by M$_2$. What is the final emergent ray like?',
    ('與入射光線平行，但方向相反', 'parallel to the incident ray but in the opposite direction'),
    [('沿入射光線的同一直線返回', 'returns along the same straight line as the incident ray'),
     ('與入射光線垂直', 'perpendicular to the incident ray'),
     ('與 M$_1$ 平行', 'parallel to M$_1$')],
    r'M$_1$ 把光線的豎直分量反向，M$_2$ 把水平分量反向，兩次反射後光線的方向完全相反，所以與入射光線平行而方向相反。一般而言，射出的光線與入射光線相隔一段距離，並不在同一直線上（除非光線射向兩鏡的交點）。',
    r'M$_1$ reverses the vertical component of the direction and M$_2$ reverses the horizontal component, so after both reflections the direction is exactly reversed: the emergent ray is parallel to the incident ray but opposite in direction. In general it is displaced sideways and does not lie on the same line (unless the ray hits the corner).',
    fig=f_dmc13('zh')))

# D-MC14 難：兩塊平行鏡，兩次反射的反射點
xO, dXY, xE, yE = 0.2, 1.0, 0.4, 1.1
xO1 = 2 * dXY - xO
yX = yE * xO1 / (xO1 + xE)
yY = yX * (xO1 - dXY) / xO1
assert abs(yX - 0.9) < 1e-9 and abs(yY - 0.4) < 1e-9


def f_dmc14(L):
    u = 4.0
    b = mirror(0, -0.5, 0, 5.4, side=1) + mirror(u, -0.5, u, 5.4, side=-1)
    b += node(0, 5.4, 'X', 'above') + node(u, 5.4, 'Y', 'above')
    b += dot(0.8, 0, 'O', 'above')
    b += eye(1.6, 4.4, 207, 'E')
    b += dim(0, -1.6, u, -1.6, '1.0 m', pos='midway,below')
    b += r'\draw[gray,dashed] (0.8,0) -- (0.8,-0.9);' + dim(0, -0.8, 0.8, -0.8, '0.2 m', pos='midway,below')
    b += r'\draw[gray,dashed] (0.8,0) -- (2.6,0) (1.6,4.4) -- (2.6,4.4);'
    b += dim(2.6, 0, 2.6, 4.4, '1.1 m', pos='midway,right')
    b += r'\draw[gray,dashed] (1.6,4.4) -- (1.6,5.0);' + dim(0, 5.0, 1.6, 5.0, '0.4 m', pos='midway,above')
    return pic(b, 0.75)


Q.append(mc(3,
    r'兩塊平面鏡 X 和 Y 互相平行並相向，相距 1.0 m。下圖為頂視圖（不按比例）：點物體 O 在 X 前 0.2 m；眼睛 E 在 X 前 0.4 m，沿與鏡面平行的方向與 O 相距 1.1 m。由 O 發出的一條光線先被 Y 反射，再被 X 反射，然後進入 E。光線在 Y 上的反射點，沿與鏡面平行的方向與 O 相距多遠？',
    r'Two plane mirrors X and Y face each other and are parallel, 1.0 m apart. The figure is a top view (not to scale): a point object O is 0.2 m in front of X; an eye E is 0.4 m in front of X and 1.1 m from O in the direction parallel to the mirrors. A ray from O is reflected first by Y and then by X before entering E. How far is the point of reflection on Y from O, measured parallel to the mirrors?',
    '0.40 m', ['0.45 m', '0.55 m', '0.90 m'],
    r'O 在 Y 中的像 O$_1$ 在 X 前 $2(1.0)-0.2=1.8$ m（Y 後 0.8 m）；O$_1$ 在 X 中的像 O$_2$ 在 X 後 1.8 m。E 看見 O$_2$：O$_2$E 與 X 的交點沿鏡方向與 O 相距 $1.1\times\dfrac{1.8}{1.8+0.4}=0.90$ m。這段光線看來由 O$_1$ 發出，O$_1$ 與該點的連線與 Y 相交處沿鏡方向距 O $0.90\times\dfrac{1.8-1.0}{1.8}=0.40$ m。0.90 m 是 X 上的反射點；0.45 m 和 0.55 m 是誤取中點。',
    r'The image O$_1$ of O in Y is $2(1.0)-0.2=1.8$ m in front of X (0.8 m behind Y); the image O$_2$ of O$_1$ in X is 1.8 m behind X. E sees O$_2$: the line O$_2$E meets X at $1.1\times\dfrac{1.8}{1.8+0.4}=0.90$ m from O along the mirror. This part of the ray appears to come from O$_1$; the line from O$_1$ to that point meets Y at $0.90\times\dfrac{1.8-1.0}{1.8}=0.40$ m from O. 0.90 m is the point on X; 0.45 m and 0.55 m wrongly use mid-points.',
    fig=f_dmc14('zh')))

# D-MC15 難：物體平移，反射點移動多少
a, b, dS = 0.60, 0.20, 0.20
dR = dS * b / (a + b)
assert abs(dR - 0.05) < 1e-9
Q.append(mc(3,
    r'一個細小的物體 S 在一塊平面鏡前 0.60 m，眼睛 E 在鏡前 0.20 m，E 在鏡中看見 S 的像。若 S 沿與鏡面平行的方向移動 0.20 m（E 不動，且仍能看見 S 的像），光線在鏡上的反射點移動多遠？',
    r'A small object S is 0.60 m in front of a plane mirror and an eye E is 0.20 m in front of the mirror. E sees the image of S in the mirror. If S moves 0.20 m parallel to the mirror (E stays still and can still see the image of S), how far does the point of reflection on the mirror move?',
    '0.050 m', ['0.10 m', '0.15 m', '0.20 m'],
    r'反射點是 E 與 S 的像 S′ 的連線與鏡面的交點。S′ 在鏡後 0.60 m，與 S 一起平移 0.20 m。由 E（鏡前 0.20 m）到 S′ 的直線，在鏡面上的交點位置按距離比例 $\dfrac{0.20}{0.20+0.60}$ 跟隨 S′ 移動：$0.20\times\dfrac{0.20}{0.80}=0.050$ m。0.15 m 是比例倒轉（$\dfrac{0.60}{0.80}$）；0.10 m 是誤取一半；0.20 m 誤以為反射點與物體移動同樣距離。',
    r'The point of reflection is where the line joining E and the image S′ meets the mirror. S′ is 0.60 m behind the mirror and moves 0.20 m together with S. Along the line from E (0.20 m in front) to S′, the crossing point on the mirror moves by the fraction $\dfrac{0.20}{0.20+0.60}$ of the movement of S′: $0.20\times\dfrac{0.20}{0.80}=0.050$ m. 0.15 m uses the inverted ratio ($\dfrac{0.60}{0.80}$); 0.10 m wrongly takes half; 0.20 m wrongly assumes the point moves as far as the object.'))

# D-MC16 中：找光線圖的錯處
O, Ey = (-3, 1), (-4, 5)
X = refl_pt(O, Ey, (0, 0), (0, 6))


def f_dmc16(L):
    b = grid(-5, 0, 4, 6) + mirror(0, 0, 0, 6, side=-1)
    b += dot(-3, 1, 'O', 'below') + dot(3, 1, 'I', 'below')
    b += r'\draw[dashed] (-3,1) -- (3,1);'
    b += ray(-3, 1, X[0], X[1])
    b += ray(Ey[0], Ey[1], X[0], X[1])
    b += r'\draw[thick] (%.3f,%.3f) -- (3,1);' % X
    b += eye(-4, 5, -30, 'E')
    b += node(X[0], X[1], 'X', 'right', 'inner sep=4pt')
    return pic(b, 0.55)


Q.append(mc(2,
    r'下圖繪於方格上，是一名學生畫的光線圖，表示眼睛 E 怎樣看見物體 O 在平面鏡中的像 I。以下哪些是這幅圖的錯處？\\(1) 由 X 到 I 的一段應畫成虛線。\\(2) 由 X 到 E 的光線，箭咀方向錯誤。\\(3) 像 I 的位置錯誤。',
    r'The figure, drawn on a grid, is a ray diagram drawn by a student to show how an eye E sees the image I of an object O in a plane mirror. Which of the following are mistakes in the diagram?\\(1) The part from X to I should be a dashed line.\\(2) The arrow on the ray from X to E points in the wrong direction.\\(3) The position of the image I is wrong.',
    st('12'), [st('1'), st('2'), st('123')],
    r'鏡後沒有光，XI 只是反射光線的延長線，應畫虛線，所以 (1) 是錯處。光由 X 射向眼睛，圖中箭咀卻指向鏡面，所以 (2) 是錯處。I 與 O 對鏡面對稱（各距鏡 3 格，且在同一水平線上），位置正確，所以 (3) 不是錯處。',
    r'There is no light behind the mirror; XI is only the extension of the reflected ray and should be dashed, so (1) is a mistake. Light travels from X to the eye, but the arrow points towards the mirror, so (2) is a mistake. I and O are symmetrical about the mirror (3 squares each side on the same horizontal line), so the image is correct and (3) is not a mistake.',
    fig=f_dmc16('zh')))

# D-MC17 易：作圖步驟
Q.append(mc(1,
    r'要畫出由物體 O 經平面鏡反射進入眼睛 E 的光線，以下哪一組步驟正確？',
    r'Which of the following sets of steps correctly draws the ray from an object O reflected by a plane mirror into an eye E?',
    ('找出 O 的像 I → 連接 I 與 E，交鏡面於 X → 畫 O 到 X 及 X 到 E 的光線', 'locate the image I of O → join I and E, meeting the mirror at X → draw the rays from O to X and from X to E'),
    [('連接 O 與 E → 由 OE 的中點向鏡面作垂線，交鏡面於 X → 畫 O 到 X 及 X 到 E 的光線', 'join O and E → draw a perpendicular from the mid-point of OE to the mirror, meeting it at X → draw the rays from O to X and from X to E'),
     ('以鏡的中點為 X → 畫 O 到 X 及 X 到 E 的光線', 'take the mid-point of the mirror as X → draw the rays from O to X and from X to E'),
     ('找出 O 的像 I → 連接 O 與 E → 由 I 向 OE 作垂線', 'locate the image I of O → join O and E → draw a perpendicular from I to OE')],
    r'反射光線看來由像點 I 發出，所以反射光線必定在 I 與 E 的連線上；該連線與鏡面的交點就是反射點 X。用 OE 的中點只在 O 和 E 與鏡面等距時才對；反射點也不一定在鏡的中點。',
    r'The reflected ray appears to come from the image I, so it must lie on the line joining I and E; where this line meets the mirror is the point of reflection X. Using the mid-point of OE works only if O and E are equally far from the mirror; the point of reflection is not necessarily the centre of the mirror.'))

# D-MC18 難：由湖面倒影逆向求樹高
eh, xr, D = 1.6, 6.0, 20.0
h = (D - xr) * eh / xr
assert abs(h - 3.7333) < 1e-3
Q.append(mc(3,
    r'一名男子站在平靜的湖邊，眼睛在水面上方 1.6 m。他在湖面上看見對岸一棵樹的樹頂的倒影，該光線在水面上的反射點與他的眼睛的水平距離為 6.0 m。樹與他的水平距離為 20 m，樹根與水面同高。樹高多少？',
    r'A man stands at the edge of a calm lake with his eyes 1.6 m above the water surface. He sees the reflection of the top of a tree on the opposite bank. The point on the water surface where this light is reflected is 6.0 m horizontally from his eyes. The tree is 20 m horizontally from him and its base is level with the water surface. What is the height of the tree?',
    sf(h, 3) + ' m', [sf(D * eh / xr, 3) + ' m', sf(eh * 8 / xr, 3) + ' m', sf(eh * xr / (D - xr), 3) + ' m'],
    r'入射角等於反射角，水面兩邊的直角三角形相似：$\dfrac{h}{20-6.0}=\dfrac{1.6}{6.0}$，$h=%s$ m（亦可看成樹頂的像在水面下 $h$，由像到眼睛的直線經過反射點）。%s m 誤用 20 m 代替 14 m；%s m 是比例倒轉；%s m 誤把樹到反射點的距離當作 $20-2(6.0)$ m。' % (sf(h, 3), sf(D * eh / xr, 3), sf(eh * xr / (D - xr), 3), sf(eh * 8 / xr, 3)),
    r'The angle of incidence equals the angle of reflection, so the right-angled triangles on the two sides of the point of reflection are similar: $\dfrac{h}{20-6.0}=\dfrac{1.6}{6.0}$, $h=%s$ m (equivalently, the image of the tree top is $h$ below the surface and the line from it to the eye passes through the point of reflection). %s m uses 20 m instead of 14 m; %s m inverts the ratio; %s m wrongly takes the tree-to-reflection distance as $20-2(6.0)$ m.' % (sf(h, 3), sf(D * eh / xr, 3), sf(eh * xr / (D - xr), 3), sf(eh * 8 / xr, 3))))

# ---------- SQ ----------
# D-SQ1 易：方格作圖 + 總路程
O, E = (-2, 2), (-6, 6)
X = refl_pt(O, E, (0, 0), (0, 7))
assert abs(X[1] - 3) < 1e-9
path = math.hypot(E[0] - 2, E[1] - 2) * 10


def f_dsq1(L):
    b = grid(-7, 0, 3, 7) + mirror(0, 0, 0, 7, side=-1)
    b += dot(-2, 2, 'O', 'below') + eye(-6, 6, math.degrees(math.atan2(X[1] - 6, X[0] + 6)), 'E')
    return pic(b, 0.5)


Q.append(sq(1,
    r'下圖繪於方格上，每格代表 10 cm。O 為一塊豎直平面鏡前的點物體，眼睛在 E。',
    r'The figure is drawn on a grid in which each square represents 10 cm. O is a point object in front of a vertical plane mirror and an eye is at E.',
    [P(1, 1, r'在圖上標出 O 的像 I。I 與 O 相距多遠？', r'Mark the image I of O on the figure. How far is I from O?',
       r'I 在鏡後 2 格、與 O 同一水平格線；I 與 O 相距 4 格 = 40 cm', r'I is 2 squares behind the mirror on the same horizontal grid line as O; IO = 4 squares = 40 cm', '1A'),
     P(2, 1, r'畫出由 O 經平面鏡反射進入 E 的光線。', r'Draw the ray from O reflected by the mirror into E.',
       r'以直線連接 I 與 E，交鏡面於 O 上方 1 格之點 X；鏡後的 IX 畫虛線 \quad 1\\畫 O → X → E 的實線，箭咀指向光的傳播方向 \quad 1',
       r'Join I and E with a straight line, meeting the mirror at X, 1 square above the level of O; draw IX behind the mirror as a dashed line \quad 1\\Draw solid lines O → X → E with arrows in the direction of travel \quad 1', '1+1'),
     P(2, 2, r'求光由 O 經鏡反射到達 E 所走的總路程。', r'Find the total distance travelled by the light from O to E via the mirror.',
       r'OX = IX，所以總路程 = IE \quad 1M\\$=\sqrt{8^2+4^2}$ 格 $=%s$ cm \quad 1A' % sf(path, 3),
       r'OX = IX, so total distance = IE \quad 1M\\$=\sqrt{8^2+4^2}$ squares $=%s$ cm \quad 1A' % sf(path, 3), '1M+1A')],
    fig=f_dsq1('zh')))

# D-SQ2 易：湖面上的燈柱倒影
hL, hE, Dh = 3.6, 1.8, 8.1
x = Dh * hL / (hL + hE)
assert abs(x - 5.4) < 1e-9


def f_dsq2(L):
    t = {'zh': ('水面', '燈柱'), 'en': ('water surface', 'lamp post')}[L]
    b = mirror(-0.8, 0, 9.3, 0, side=-1, step=0.45)
    b += node(9.3, 0, t[0], 'right')
    b += r'\draw[line width=1.2pt] (0,0) -- (0,3.6);' + dot(0, 3.6, 'L', 'above')
    b += node(0, 1.8, t[1], 'right', 'font=\\footnotesize')
    b += person(8.1, 1.98, 1.8, face=-1)
    b += node(7.75, 1.8, 'E', 'left')
    b += dim(-0.6, 0, -0.6, 3.6, '3.6 m', pos='midway,left')
    b += dim(8.9, 0, 8.9, 1.8, '1.8 m', pos='midway,right')
    b += dim(0, -0.9, 8.1, -0.9, '8.1 m', pos='midway,below')
    return pic(b, 0.6)


Q.append(sq(1,
    r'晚上，湖面平靜，可視為一塊水平的平面鏡。湖邊一支燈柱頂部的燈 L 在水面上方 3.6 m。一名站在湖邊的學生的眼睛 E 在水面上方 1.8 m，與燈柱的水平距離為 8.1 m（下圖，不按比例）。他在湖面上看見燈的倒影。',
    r'At night, the calm surface of a lake can be regarded as a horizontal plane mirror. The lamp L at the top of a lamp post by the lake is 3.6 m above the water surface. A student standing by the lake has his eye E 1.8 m above the water surface, 8.1 m horizontally from the lamp post (figure not to scale). He sees the reflection of the lamp on the lake.',
    [P(1, 1, r'燈 L 的像在水面下多深？', r'How far below the water surface is the image of the lamp L?',
       r'3.6 m（像距 = 物距）', r'3.6 m (image distance = object distance)', '1A'),
     P(2, 2, r'求光線在水面上的反射點與燈柱的水平距離。', r'Find the horizontal distance between the lamp post and the point on the water surface where the light is reflected.',
       r'由 L 的像到 E 的直線與水面相交：$x=8.1\times\dfrac{3.6}{3.6+1.8}$ \quad 1M\\$=%s$ m \quad 1A' % sf(x, 2),
       r'The line from the image of L to E meets the surface at $x=8.1\times\dfrac{3.6}{3.6+1.8}$ \quad 1M\\$=%s$ m \quad 1A' % sf(x, 2), '1M+1A'),
     P(1, 2, r'他看見整支燈柱在水中的倒影是倒立的。解釋原因。', r'He sees the reflection of the whole lamp post upside down in the water. Explain why.',
       r'燈柱上每一點的像在水面下的深度等於該點在水面上的高度：柱頂的像最深，柱底的像在水面，所以倒影上下倒轉 \quad 1',
       r'Each point of the post has its image as far below the surface as the point is above it: the top has the deepest image and the base is at the surface, so the reflection is upside down \quad 1', '1')],
    **two(f_dsq2)))

# D-SQ3 中：由物和像逆向找鏡，再作圖
O, I, E = (1, 2), (5, 6), (5, 1)
X = refl_pt(O, E, (3, 4), (4, 3))
assert abs(X[0] - 5) < 1e-9 and abs(X[1] - 2) < 1e-9 and image(O, (3, 4), (4, 3)) == (5.0, 6.0)


def f_dsq3(L):
    b = grid(0, 0, 8, 7) + dot(1, 2, 'O', 'below') + dot(5, 6, 'I', 'above')
    b += eye(5, 1, 90, 'E')
    return pic(b, 0.55)


Q.append(sq(2,
    r'下圖繪於方格上，每格代表 5 cm。I 是點物體 O 經一塊平面鏡所成的像，但平面鏡沒有畫出。一名學生的眼睛在 E。',
    r'The figure is drawn on a grid in which each square represents 5 cm. I is the image of a point object O formed by a plane mirror, but the mirror is not shown. The eye of a student is at E.',
    [P(2, 2, r'在圖上畫出平面鏡的位置，並說明你的作法。', r'Draw the position of the mirror on the figure and explain how you located it.',
       r'鏡面是 OI 的垂直平分線（像與物對鏡面對稱） \quad 1\\鏡面通過 OI 的中點（O 右 2 格、上 2 格），與 OI 垂直，即經過 O 右 1 格上 3 格及 O 右 4 格之點的斜線（與格線成 $45^\circ$） \quad 1',
       r'The mirror is the perpendicular bisector of OI (image and object are symmetrical about the mirror) \quad 1\\It passes through the mid-point of OI (2 squares right and 2 up from O) and is perpendicular to OI, i.e. a line at $45^\circ$ to the grid lines \quad 1', '1+1'),
     P(2, 2, r'畫出由 O 經平面鏡反射進入 E 的光線，並描述反射點 X 的位置。', r'Draw the ray from O reflected by the mirror into E, and describe the position of the point of reflection X.',
       r'連接 I 與 E（豎直線），交鏡面於 E 正上方 1 格之點 X \quad 1\\畫 O → X（水平）→ E（豎直向下）的實線及箭咀，IX 畫虛線 \quad 1',
       r'Join I and E (a vertical line), meeting the mirror at X, 1 square directly above E \quad 1\\Draw solid rays O → X (horizontal) → E (vertically downwards) with arrows; IX dashed \quad 1', '1+1'),
     P(1, 1, r'光線在 X 的入射角是多少？', r'What is the angle of incidence at X?',
       r'$45^\circ$（OX 水平，鏡面與水平成 $45^\circ$，法線亦與水平成 $45^\circ$）', r'$45^\circ$ (OX is horizontal and the mirror, hence the normal, makes $45^\circ$ with the horizontal)', '1A')],
    fig=f_dsq3('zh')))

# D-SQ4 中：互相垂直的兩鏡，兩次反射的作圖
S_, E = (2, 6), (6, 2)
S2 = image(S_, (0, 0), (0, 8)); S21 = image(S2, (0, 0), (8, 0))
assert S2 == (-2.0, 6.0) and S21 == (-2.0, -6.0)
X1 = refl_pt(S2, E, (0, 0), (8, 0))
assert abs(X1[0] - 4) < 1e-9
X2 = refl_pt(S_, X1, (0, 0), (0, 8))
assert abs(X2[1] - 4) < 1e-9


def f_dsq4(L):
    b = grid(-3, -7, 8, 8) + mirror(0, 0, 8, 0, side=-1) + mirror(0, 0, 0, 8, side=1)
    b += node(8, 0, 'M$_1$', 'right') + node(0, 8, 'M$_2$', 'above')
    b += dot(2, 6, 'S', 'above right') + eye(6, 2, -135, 'E')
    return pic(b, 0.38)


Q.append(sq(2,
    r'兩塊平面鏡 M$_1$ 和 M$_2$ 互相垂直。下圖為繪於方格上的頂視圖，S 為一點光源，眼睛在 E。由 S 發出的一條光線先被 M$_2$ 反射，再被 M$_1$ 反射，然後進入 E。',
    r'Two plane mirrors M$_1$ and M$_2$ are perpendicular to each other. The figure is a top view drawn on a grid. S is a point source of light and an eye is at E. A ray from S is reflected first by M$_2$ and then by M$_1$ before entering E.',
    [P(2, 2, r'在圖上標出 S 在 M$_2$ 中的像 S′，以及 S′ 在 M$_1$（的延長線）中的像 S″。以兩鏡的交點 C 為參考，描述 S″ 的位置。', r'Mark on the figure the image S′ of S in M$_2$, and the image S″ of S′ in (the extension of) M$_1$. Describe the position of S″ with reference to the intersection C of the two mirrors.',
       r'S′：C 左方 2 格、上方 6 格 \quad 1\\S″：C 左方 2 格、下方 6 格 \quad 1', r'S′: 2 squares left of and 6 squares above C \quad 1\\S″: 2 squares left of and 6 squares below C \quad 1', '1+1'),
     P(2, 3, r'畫出光線由 S 到 E 的完整路徑，並描述兩個反射點的位置。', r'Draw the complete path of the ray from S to E, and describe the positions of the two points of reflection.',
       r'連接 S″ 與 E，交 M$_1$ 於 C 右方 4 格之點；連接 S′ 與該點，交 M$_2$ 於 C 上方 4 格之點 \quad 1\\畫 S → M$_2$（C 上 4 格）→ M$_1$（C 右 4 格）→ E 的實線及箭咀，鏡後的線畫虛線 \quad 1',
       r'Join S″ and E, meeting M$_1$ at 4 squares right of C; join S′ to that point, meeting M$_2$ at 4 squares above C \quad 1\\Draw solid rays S → M$_2$ (4 squares above C) → M$_1$ (4 squares right of C) → E with arrows; lines behind the mirrors dashed \quad 1', '1+1'),
     P(1, 2, r'由你的光線圖，說明最後進入 E 的光線與由 S 射出的光線有何關係。', r'From your ray diagram, state the relationship between the final ray entering E and the ray leaving S.',
       r'兩者互相平行而方向相反（由 S 射出時每向左 1 格向下 1 格，進入 E 時每向右 1 格向上 1 格） \quad 1',
       r'They are parallel but opposite in direction (leaving S: 1 square left for every 1 square down; entering E: 1 square right for every 1 square up) \quad 1', '1')],
    fig=f_dsq4('zh')))

# D-SQ5 中：激光射中目標（俯視）
a, b, Lh = 0.80, 0.40, 1.8
x = Lh * a / (a + b)
i = atand(x / a)
x2 = Lh * a / (a + a)
assert abs(x - 1.2) < 1e-9


def f_dsq5(L):
    t = {'zh': ('平面鏡', '激光筆 L', '目標 T'), 'en': ('plane mirror', 'laser pointer L', 'target T')}[L]
    b = mirror(-0.8, 0, 2.8, 0, side=1, step=0.15, h=0.13) + node(2.8, 0, t[0], 'right')
    b += r'\draw[thick,fill=white,rotate around={50:(0,-0.8)}] (-0.22,-0.86) rectangle (0.08,-0.74);'
    b += node(-0.3, -1.1, t[1], 'left', 'inner sep=2pt')
    b += r'\draw[line width=0.8pt] (1.75,-0.45) -- (1.85,-0.35) (1.75,-0.35) -- (1.85,-0.45);' + node(1.8, -0.4, t[2], 'below', 'inner sep=4pt')
    b += r'\draw[gray,dashed] (0,-0.8) -- (0,0) (1.8,-0.4) -- (1.8,0);'
    b += dim(-0.35, -0.8, -0.35, 0, '0.80 m', pos='midway,left')
    b += dim(2.15, -0.4, 2.15, 0, '0.40 m', pos='midway,right')
    b += r'\draw[gray,dashed] (0,-0.8) -- (0,-1.25) (1.8,-0.4) -- (1.8,-1.25);' + dim(0, -1.15, 1.8, -1.15, '1.8 m', pos='midway,below')
    return pic(b, 2.2)


Q.append(sq(2,
    r'下圖為俯視圖（不按比例）。激光筆 L 放在牆上一塊平面鏡前 0.80 m，目標 T 在鏡前 0.40 m；L 與 T 沿與鏡面平行的方向相距 1.8 m。一名學生想把激光射向鏡面，使反射光束射中 T。',
    r'The figure is a top view (not to scale). A laser pointer L is 0.80 m in front of a plane mirror on a wall and a target T is 0.40 m in front of the mirror; L and T are 1.8 m apart in the direction parallel to the mirror. A student wants to aim the laser at the mirror so that the reflected beam hits T.',
    [P(2, 3, r'求反射點與 L 正對鏡面之點的距離。', r'Find the distance between the point of reflection and the point on the mirror directly opposite L.',
       r'T 的像在鏡後 0.40 m；由 L 到 T 的像的直線：$x=1.8\times\dfrac{0.80}{0.80+0.40}$ \quad 1M\\$=%s$ m \quad 1A' % sf(x, 2),
       r'The image of T is 0.40 m behind the mirror; along the line from L to this image: $x=1.8\times\dfrac{0.80}{0.80+0.40}$ \quad 1M\\$=%s$ m \quad 1A' % sf(x, 2), '1M+1A'),
     P(2, 2, r'求激光的入射角。', r'Find the angle of incidence of the laser beam.',
       r'$\tan i=\dfrac{%s}{0.80}$ \quad 1M\\$i=%s^\circ$ \quad 1A' % (sf(x, 2), sf(i, 3)),
       r'$\tan i=\dfrac{%s}{0.80}$ \quad 1M\\$i=%s^\circ$ \quad 1A' % (sf(x, 2), sf(i, 3)), '1M+1A'),
     P(1, 2, r'若把 T 移到離鏡 0.80 m（與鏡面平行的距離不變），反射點與 L 正對鏡面之點的距離變為多少？', r'If T is moved to 0.80 m from the mirror (the distance parallel to the mirror unchanged), what does the distance between the point of reflection and the point directly opposite L become?',
       r'L 與 T 離鏡相等，反射點在中點：%s m' % sf(x2, 2), r'L and T are equally far from the mirror, so the point is midway: %s m' % sf(x2, 2), '1A')],
    **two(f_dsq5)))

# D-SQ6 中：斜鏡中箭咀的像及光線
A, B, E = (4, 2), (6, 2), (8, 4)
Ai, Bi = image(A, (0, 0), (8, 8)), image(B, (0, 0), (8, 8))
assert Ai == (2.0, 4.0) and Bi == (2.0, 6.0)
XB = refl_pt(B, E, (0, 0), (8, 8))
assert abs(XB[0] - 5) < 1e-9 and abs(XB[1] - 5) < 1e-9


def f_dsq6(L):
    b = grid(0, -1, 9, 8) + mirror(0, 0, 8, 8, side=1)
    b += r'\draw[line width=1.2pt,-{Stealth[length=2.6mm]}] (4,2) -- (6,2);' + node(4, 2, 'A', 'below') + node(6, 2, 'B', 'below')
    b += eye(8, 4, math.degrees(math.atan2(1, -3)), 'E')
    return pic(b, 0.5)


Q.append(sq(2,
    r'下圖繪於方格上。一塊平面鏡與格線成 $45^\circ$，箭咀形物體 AB 水平地放在鏡前，眼睛在 E。',
    r'The figure is drawn on a grid. A plane mirror makes $45^\circ$ with the grid lines. An arrow-shaped object AB lies horizontally in front of the mirror and an eye is at E.',
    [P(2, 2, r'在圖上畫出 AB 的像 A′B′，並描述像的方向。', r'Draw the image A′B′ of AB on the figure and describe its orientation.',
       r'A′ 在 A 左 2 格、上 2 格；B′ 在 B 左 4 格、上 4 格（在 A′ 正上方 2 格） \quad 1\\像豎直，箭咀向上（以虛線畫出） \quad 1',
       r'A′ is 2 squares left of and 2 squares above A; B′ is 4 squares left of and 4 squares above B (2 squares directly above A′) \quad 1\\The image is vertical with the arrowhead pointing upwards (drawn dashed) \quad 1', '1+1'),
     P(2, 2, r'畫出由 B 經平面鏡反射進入 E 的光線，並描述反射點的位置。', r'Draw the ray from B reflected by the mirror into E, and describe the position of the point of reflection.',
       r'連接 B′ 與 E，交鏡面於 B 左方 1 格、上方 3 格之點 \quad 1\\畫 B → 反射點 → E 的實線及箭咀，鏡後一段（B′ 至反射點）畫虛線 \quad 1',
       r'Join B′ and E, meeting the mirror at the point 1 square left of and 3 squares above B \quad 1\\Draw solid rays B → point of reflection → E with arrows; the part behind the mirror (B′ to the point of reflection) dashed \quad 1', '1+1'),
     P(1, 2, r'A′B′ 是實像還是虛像？解釋你的答案。', r'Is A′B′ a real image or a virtual image? Explain your answer.',
       r'虛像：反射光線並非真正經過像點，只是其延長線（鏡後）相交於像點，像不能投射在屏幕上 \quad 1',
       r'Virtual: the reflected rays do not actually pass through the image; only their extensions behind the mirror meet there, so it cannot be formed on a screen \quad 1', '1')],
    fig=f_dsq6('zh')))

# D-SQ7 中：兩人互相看見 + 逆向找最遠位置
A, B = (-2, 1), (-4, 7)
XA = refl_pt(A, B, (0, 2), (0, 5))
assert abs(XA[1] - 3) < 1e-9
amax = 8
assert abs(1 + 6 * amax / (amax + 4) - 5) < 1e-9


def f_dsq7(L):
    b = grid(-5, 0, 3, 8) + mirror(0, 2, 0, 5, side=-1)
    b += dot(-2, 1, 'A', 'below') + dot(-4, 7, 'B', 'above')
    b += r'\draw[gray,dashed] (0,0) -- (0,2) (0,5) -- (0,8);'
    return pic(b, 0.5)


Q.append(sq(2,
    r'下圖繪於方格上（俯視圖）。一塊細小的平面鏡掛在牆上（虛線表示牆）。A 和 B 是兩名學生的眼睛位置。',
    r'The figure is a top view drawn on a grid. A small plane mirror hangs on a wall (the dashed line shows the wall). A and B are the positions of the eyes of two students.',
    [P(2, 2, r'畫出由 A 經鏡反射到達 B 的光線，並描述反射點 X 的位置。', r'Draw the ray from A reflected by the mirror to B, and describe the position of the point of reflection X.',
       r'A 的像 A′ 在鏡後 2 格；連接 A′ 與 B，交鏡面於 A 所在格線上方 2 格之點 X（在鏡上） \quad 1\\畫 A → X → B 的實線及箭咀，A′X 畫虛線 \quad 1',
       r'The image A′ is 2 squares behind the mirror; joining A′ and B meets the mirror at X, 2 squares above the grid line through A (on the mirror) \quad 1\\Draw solid rays A → X → B with arrows; A′X dashed \quad 1', '1+1'),
     P(1, 2, r'B 能否在鏡中看見 A？試加以解釋。', r'Can B see A in the mirror? Explain.',
       r'能。根據光的可逆性，光可沿 B → X → A 的相反路徑傳播 \quad 1', r'Yes. By the reversibility of light, light can travel along the reverse path B → X → A \quad 1', '1'),
     P(2, 3, r'A 沿與鏡面垂直的方向慢慢後退（B 不動）。A 最多可離鏡多少格，仍能在鏡中看見 B？', r'A moves slowly backwards perpendicular to the mirror (B stays still). What is the greatest distance (in squares) of A from the mirror at which A can still see B in the mirror?',
       r'A 離鏡 $a$ 格時，反射點在 A 所在格線上方 $\dfrac{6a}{a+4}$ 格；A 後退時反射點向上移，到達鏡的上端（上方 4 格）時剛好看見 \quad 1M\\$\dfrac{6a}{a+4}=4$，$a=%d$ 格 \quad 1A' % amax,
       r'With A at $a$ squares from the mirror, the point of reflection is $\dfrac{6a}{a+4}$ squares above the grid line through A; as A moves back the point moves up and reaches the top of the mirror (4 squares up) \quad 1M\\$\dfrac{6a}{a+4}=4$, $a=%d$ squares \quad 1A' % amax, '1M+1A')],
    fig=f_dsq7('zh')))

# D-SQ8 難：兩塊平行鏡，兩次反射的完整計算
xO, dXY, xE, yE = 0.3, 1.2, 0.5, 1.6
xO1 = 2 * dXY - xO
yX = yE * xO1 / (xO1 + xE)
yY = yX * (xO1 - dXY) / xO1
plen = math.hypot(xO1 + xE, yE)


def f_dsq8(L):
    u = 3.0
    b = mirror(0, -0.4, 0, 5.6, side=1) + mirror(u * dXY, -0.4, u * dXY, 5.6, side=-1)
    b += node(0, 5.6, 'X', 'above') + node(u * dXY, 5.6, 'Y', 'above')
    b += dot(u * xO, 0, 'O', 'above')
    b += eye(u * xE, u * yE, math.degrees(math.atan2(u * yX - u * yE, -u * xE)), 'E')
    b += r'\draw[gray,dashed] (%.2f,0) -- (%.2f,-0.9);' % (u * xO, u * xO) + dim(0, -0.8, u * xO, -0.8, '0.3 m', pos='midway,below')
    b += dim(0, -1.7, u * dXY, -1.7, '1.2 m', pos='midway,below')
    b += r'\draw[gray,dashed] (%.2f,0) -- (2.4,0) (%.2f,%.2f) -- (2.4,%.2f);' % (u * xO, u * xE, u * yE, u * yE)
    b += dim(2.4, 0, 2.4, u * yE, '1.6 m', pos='midway,right')
    b += r'\draw[gray,dashed] (%.2f,%.2f) -- (%.2f,5.2);' % (u * xE, u * yE, u * xE) + dim(0, 5.2, u * xE, 5.2, '0.5 m', pos='midway,above')
    return pic(b, 0.7)


Q.append(sq(3,
    r'兩塊平面鏡 X 和 Y 互相平行並相向，相距 1.2 m。下圖為頂視圖（不按比例）：點物體 O 在 X 前 0.3 m；眼睛 E 在 X 前 0.5 m，沿與鏡面平行的方向與 O 相距 1.6 m。由 O 發出的一條光線先被 Y 反射，再被 X 反射，然後進入 E。',
    r'Two plane mirrors X and Y face each other and are parallel, 1.2 m apart. The figure is a top view (not to scale): a point object O is 0.3 m in front of X; an eye E is 0.5 m in front of X and 1.6 m from O in the direction parallel to the mirrors. A ray from O is reflected first by Y and then by X before entering E.',
    [P(2, 2, r'O 在 Y 中的像為 O$_1$，O$_1$ 在 X 中的像為 O$_2$。求 O$_1$ 及 O$_2$ 與鏡 X 的距離。', r'The image of O in Y is O$_1$ and the image of O$_1$ in X is O$_2$. Find the distances of O$_1$ and O$_2$ from mirror X.',
       r'O 距 Y $1.2-0.3=0.9$ m，O$_1$ 在 Y 後 0.9 m，即距 X %s m \quad 1A\\O$_2$ 在 X 後 %s m \quad 1A' % (sf(xO1, 2), sf(xO1, 2)),
       r'O is $1.2-0.3=0.9$ m from Y, so O$_1$ is 0.9 m behind Y, i.e. %s m from X \quad 1A\\O$_2$ is %s m behind X \quad 1A' % (sf(xO1, 2), sf(xO1, 2)), '1A+1A'),
     P(2, 3, r'求光線在 X 上的反射點與 O 的距離（沿與鏡面平行的方向量度）。', r'Find the distance of the point of reflection on X from O, measured parallel to the mirrors.',
       r'E 看見 O$_2$：O$_2$E 與 X 相交處 $y=1.6\times\dfrac{%s}{%s+0.5}$ \quad 1M\\$=%s$ m \quad 1A' % (sf(xO1, 2), sf(xO1, 2), sf(yX, 3)),
       r'E sees O$_2$: O$_2$E meets X at $y=1.6\times\dfrac{%s}{%s+0.5}$ \quad 1M\\$=%s$ m \quad 1A' % (sf(xO1, 2), sf(xO1, 2), sf(yX, 3)), '1M+1A'),
     P(2, 3, r'求光線在 Y 上的反射點與 O 的距離（沿與鏡面平行的方向量度）。', r'Find the distance of the point of reflection on Y from O, measured parallel to the mirrors.',
       r'射向 X 的一段光線看來由 O$_1$ 發出；O$_1$ 與 X 上反射點的連線與 Y 相交處：$y=%s\times\dfrac{%s-1.2}{%s}$ \quad 1M\\$=%s$ m \quad 1A' % (sf(yX, 4), sf(xO1, 2), sf(xO1, 2), sf(yY, 3)),
       r'The part of the ray going to X appears to come from O$_1$; the line from O$_1$ to the point on X meets Y at $y=%s\times\dfrac{%s-1.2}{%s}$ \quad 1M\\$=%s$ m \quad 1A' % (sf(yX, 4), sf(xO1, 2), sf(xO1, 2), sf(yY, 3)), '1M+1A'),
     P(2, 2, r'求光線由 O 到 E 所走的總路程。', r'Find the total distance travelled by the light from O to E.',
       r'總路程 = O$_2$E $=\sqrt{(%s+0.5)^2+1.6^2}$ \quad 1M\\$=%s$ m \quad 1A' % (sf(xO1, 2), sf(plen, 3)),
       r'Total distance = O$_2$E $=\sqrt{(%s+0.5)^2+1.6^2}$ \quad 1M\\$=%s$ m \quad 1A' % (sf(xO1, 2), sf(plen, 3)), '1M+1A')],
    fig=f_dsq8('zh')))

# D-SQ9 難：逆向求鏡的方向，再轉鏡
dev = 60
inc = dev / 2
mang = 90 - inc   # 鏡面與水平的夾角
inc2 = inc + 10
newdir = 180 - 2 * inc2
assert mang == 60 and newdir == 100


def f_dsq9(L):
    t = {'zh': ('激光', '目標 P'), 'en': ('laser', 'target P')}[L]
    b = r'\draw[thick,fill=white] (-0.2,-0.3) rectangle (1.4,0.3);' + node(0.6, 0, t[0])
    b += ray(1.4, 0, 4.5, 0)
    b += dot(4.5, 0, 'X', 'below')
    px, py = 4.5 + 3.4 * math.cos(math.radians(120)), 3.4 * math.sin(math.radians(120))
    b += r'\draw[dashed] (4.5,0) -- (%.3f,%.3f);' % (px, py) + dot(px, py, t[1], 'above')
    b += arcang(4.5, 0, 0.9, 120, 180, '$60^\\circ$', lr=1.35)
    return pic(b, 0.8)


Q.append(sq(3,
    r'一束水平的激光射向 X 點。一名學生想在 X 放一塊平面鏡，使反射光束射中目標 P。如下圖所示，XP 與入射光束所在的直線成 $60^\circ$。',
    r'A horizontal laser beam travels towards point X. A student wants to place a plane mirror at X so that the reflected beam hits a target P. As shown in the figure, XP makes $60^\circ$ with the line of the incident beam.',
    [P(2, 2, r'求所需的入射角。', r'Find the required angle of incidence.',
       r'入射光線與反射光線之間的角 $=60^\circ$（法線平分此角） \quad 1M\\入射角 $=\dfrac{60^\circ}{2}=%s^\circ$ \quad 1A' % dp(inc, 0),
       r'The angle between the incident and reflected rays $=60^\circ$ (bisected by the normal) \quad 1M\\Angle of incidence $=\dfrac{60^\circ}{2}=%s^\circ$ \quad 1A' % dp(inc, 0), '1M+1A'),
     P(2, 2, r'求平面鏡與水平所成的角，並在圖上畫出平面鏡及法線。', r'Find the angle between the mirror and the horizontal, and draw the mirror and the normal on the figure.',
       r'法線平分 XP 與 X 至激光的方向之間的 $60^\circ$ 角；鏡面垂直於法線，與水平成 $90^\circ-%s^\circ=%s^\circ$ \quad 1A\\鏡向右上方傾斜（鏡面面向激光及 P），法線以虛線畫出 \quad 1' % (dp(inc, 0), dp(mang, 0)),
       r'The normal bisects the $60^\circ$ angle between XP and the direction from X back to the laser; the mirror is perpendicular to the normal, making $90^\circ-%s^\circ=%s^\circ$ with the horizontal \quad 1A\\The mirror slopes up to the right, facing the laser and P; normal drawn dashed \quad 1' % (dp(inc, 0), dp(mang, 0)), '1A+1'),
     P(2, 3, r'該學生把鏡繞 X 轉動 $10^\circ$，使入射角增大（入射光束不變）。反射光束轉動了多少？現在反射光束與入射光束所在的直線成多少度？', r'The student rotates the mirror through $10^\circ$ about X so that the angle of incidence increases (the incident beam unchanged). Through what angle does the reflected beam turn? What angle does the reflected beam now make with the line of the incident beam?',
       r'反射光束轉動 $2\times10^\circ=20^\circ$ \quad 1A\\新入射角 $%s^\circ$，反射光束與入射光束所在直線成 $2\times%s^\circ=%s^\circ$ \quad 1A' % (dp(inc2, 0), dp(inc2, 0), dp(2 * inc2, 0)),
       r'The reflected beam turns through $2\times10^\circ=20^\circ$ \quad 1A\\New angle of incidence $%s^\circ$; the reflected beam makes $2\times%s^\circ=%s^\circ$ with the line of the incident beam \quad 1A' % (dp(inc2, 0), dp(inc2, 0), dp(2 * inc2, 0)), '1A+1A')],
    **two(f_dsq9)))

# D-SQ10 難：鏡面升高，天花板上光點移動
i0, hup = 60, 0.040
dxr = hup * tand(i0)
dsp = 2 * hup * tand(i0)


def f_dsq10(L):
    t = {'zh': ('天花板', '平面鏡', '激光'), 'en': ('ceiling', 'plane mirror', 'laser')}[L]
    tx = 2 + 4 * tand(60)
    b = mirror(-2.2, 4, 10.2, 4, side=1, step=0.5) + node(10.2, 4, t[0], 'right')
    b += mirror(0, 0, 5, 0, side=-1) + node(5, 0, t[1], 'right')
    lx, ly = 2 - 2.0 * tand(60), 2.0
    b += r'\draw[thick,fill=white,rotate around={-30:(%.3f,%.3f)}] (%.3f,%.3f) rectangle (%.3f,%.3f);' % (lx, ly, lx - 1.0, ly - 0.2, lx, ly + 0.2)
    b += node(lx - 0.6, ly + 0.45, t[2], 'above left')
    b += ray(lx, ly, 2, 0) + ray(2, 0, tx, 4)
    b += r'\draw[dashed] (2,0) -- (2,2.4);'
    b += arcang(2, 0, 1.0, 90, 150, r'$60^\circ$', lr=1.45)
    b += dot(tx, 4, 'P', 'below right')
    return pic(b, 0.5)


Q.append(sq(3,
    r'一塊平面鏡平放在桌上。一枝固定的激光筆射出的光束以入射角 $60^\circ$ 射到鏡上，反射光束在天花板上形成光點 P（下圖，不按比例）。其後把平面鏡平放在一疊厚 4.0 cm 的書上（即鏡面升高 4.0 cm，仍然水平），激光筆不動。',
    r'A plane mirror lies flat on a table. A fixed laser pointer sends a beam onto the mirror at an angle of incidence of $60^\circ$, and the reflected beam forms a spot P on the ceiling (figure not to scale). The mirror is then placed flat on a pile of books 4.0 cm thick (i.e. the mirror surface is raised by 4.0 cm and remains horizontal); the laser pointer does not move.',
    [P(1, 2, r'新的反射光束與原來的反射光束有何關係？解釋你的答案。', r'How is the new reflected beam related to the original reflected beam? Explain your answer.',
       r'兩者平行：入射光束方向不變，鏡面仍然水平，法線方向不變，所以入射角及反射角仍是 $60^\circ$ \quad 1',
       r'They are parallel: the incident beam and the normal keep the same directions (mirror still horizontal), so the angles of incidence and reflection are still $60^\circ$ \quad 1', '1'),
     P(2, 2, r'求反射點沿水平方向移動的距離，並指出它向哪方移動。', r'Find the horizontal distance moved by the point of reflection and state the direction of movement.',
       r'光束較早到達鏡面：水平移動 $=4.0\tan60^\circ$ \quad 1M\\$=%s$ cm，向激光筆一方移動 \quad 1A' % sf(dxr * 100, 3),
       r'The beam reaches the mirror earlier: horizontal shift $=4.0\tan60^\circ$ \quad 1M\\$=%s$ cm, towards the laser pointer \quad 1A' % sf(dxr * 100, 3), '1M+1A'),
     P(2, 3, r'求天花板上的光點移動的距離。', r'Find the distance moved by the spot on the ceiling.',
       r'反射點向激光筆一方移 $4.0\tan60^\circ$；鏡面與天花板的距離減少 4.0 cm，反射光束到天花板時的水平距離少了 $4.0\tan60^\circ$ \quad 1M\\光點共移動 $2(4.0)\tan60^\circ=%s$ cm（向激光筆一方） \quad 1A' % sf(dsp * 100, 3),
       r'The point of reflection moves $4.0\tan60^\circ$ towards the laser; the mirror-to-ceiling distance is 4.0 cm less, so the reflected beam travels $4.0\tan60^\circ$ less horizontally \quad 1M\\The spot moves $2(4.0)\tan60^\circ=%s$ cm in total (towards the laser side) \quad 1A' % sf(dsp * 100, 3), '1M+1A'),
     P(1, 2, r'解釋為何 (c) 的答案與天花板的高度無關。', r'Explain why the answer to (c) does not depend on the height of the ceiling.',
       r'新舊反射光束互相平行，兩條平行線之間的水平距離處處相同，所以光點在任何高度的天花板上移動的距離都一樣 \quad 1',
       r'The new and old reflected beams are parallel, so the horizontal separation between them is the same at any height; the spot moves the same distance whatever the ceiling height \quad 1', '1')],
    **two(f_dsq10)))

# ---------- S ----------
a, b, Lh = 30, 20, 75
x = Lh * b / (a + b)
assert abs(x - 30.0) < 1e-9
Q.append(s(1, 2, 3,
    r'一個細小的物體在一塊豎直平面鏡前 30 cm，眼睛在鏡前 20 cm，兩者沿與鏡面平行的方向相距 75 cm。眼睛看見物體的像。求反射點與眼睛正對鏡面之點的距離。',
    r'A small object is 30 cm in front of a vertical plane mirror and an eye is 20 cm in front of the mirror. They are 75 cm apart in the direction parallel to the mirror. The eye sees the image of the object. Find the distance between the point of reflection and the point on the mirror directly opposite the eye.',
    r'像在鏡後 30 cm；由像到眼睛的直線：$x=75\times\dfrac{20}{30+20}$ \quad 1M\\$=%s$ cm \quad 1A' % sf(x, 3),
    r'The image is 30 cm behind the mirror; along the line from the image to the eye: $x=75\times\dfrac{20}{30+20}$ \quad 1M\\$=%s$ cm \quad 1A' % sf(x, 3)))

O, E = (2, 3), (0, 7)
X = refl_pt(O, E, (5, 0), (5, 10))
assert abs(X[1] - 4.5) < 1e-9
Q.append(s(1, 2, 3,
    r'在一幅方格圖上，一塊豎直的平面鏡沿直線 $x=5$ 放置。點物體 O 在 (2, 3)，眼睛在 (0, 7)。求 O 的像的坐標，以及光線在鏡上的反射點的坐標。',
    r'On a grid, a vertical plane mirror lies along the line $x=5$. A point object O is at (2, 3) and an eye is at (0, 7). Find the coordinates of the image of O and of the point of reflection on the mirror.',
    r'像 I 在 (8, 3) \quad 1A\\I 至眼睛的直線：由 $x=8$ 到 $x=5$ 走了全程的 $\dfrac{3}{8}$，$y=3+\dfrac{3}{8}(7-3)=4.5$，反射點 (5, 4.5) \quad 1A',
    r'The image I is at (8, 3) \quad 1A\\Along the line from I to the eye, going from $x=8$ to $x=5$ is $\dfrac{3}{8}$ of the way: $y=3+\dfrac{3}{8}(7-3)=4.5$, point of reflection (5, 4.5) \quad 1A'))

hL, hE, Dh = 5.0, 1.5, 13.0
x = Dh * hE / (hL + hE)
assert abs(x - 3.0) < 1e-9
Q.append(s(1, 2, 3,
    r'雨後，地上有一個大水窪，水面可視為水平的平面鏡。一盞街燈在水面上方 5.0 m，一名行人的眼睛在水面上方 1.5 m，兩者的水平距離為 13.0 m。行人在水窪中看見街燈的倒影。求反射點與行人的水平距離。',
    r'After rain there is a large puddle on the ground whose surface can be regarded as a horizontal plane mirror. A street lamp is 5.0 m above the water surface and the eye of a pedestrian is 1.5 m above it; their horizontal separation is 13.0 m. The pedestrian sees the reflection of the lamp in the puddle. Find the horizontal distance between the point of reflection and the pedestrian.',
    r'$x=13.0\times\dfrac{1.5}{5.0+1.5}$ \quad 1M\\$=%s$ m \quad 1A' % sf(x, 2),
    r'$x=13.0\times\dfrac{1.5}{5.0+1.5}$ \quad 1M\\$=%s$ m \quad 1A' % sf(x, 2)))

a, b, Lh = 0.6, 0.9, 2.0
x = Lh * a / (a + b)
i = atand(x / a)
Q.append(s(2, 3, 4,
    r'光源 S 在一塊平面鏡前 0.6 m，點 P 在鏡前 0.9 m，S 與 P 沿與鏡面平行的方向相距 2.0 m。由 S 發出的一條光線經鏡反射後經過 P。求反射點與 S 正對鏡面之點的距離，以及入射角。',
    r'A light source S is 0.6 m in front of a plane mirror and a point P is 0.9 m in front of the mirror. S and P are 2.0 m apart in the direction parallel to the mirror. A ray from S passes through P after reflection. Find the distance between the point of reflection and the point on the mirror directly opposite S, and the angle of incidence.',
    r'$x=2.0\times\dfrac{0.6}{0.6+0.9}=%s$ m \quad 1M+1A\\$\tan i=\dfrac{%s}{0.6}$，$i=%s^\circ$ \quad 1A' % (sf(x, 2), sf(x, 2), sf(i, 3)),
    r'$x=2.0\times\dfrac{0.6}{0.6+0.9}=%s$ m \quad 1M+1A\\$\tan i=\dfrac{%s}{0.6}$, $i=%s^\circ$ \quad 1A' % (sf(x, 2), sf(x, 2), sf(i, 3))))

a, b, Lh = 0.3, 0.5, 0.6
plen = math.hypot(a + b, Lh)
assert abs(plen - 1.0) < 1e-9
Q.append(s(2, 2, 3,
    r'一個細小的物體在一塊平面鏡前 0.3 m，眼睛在鏡前 0.5 m，兩者沿與鏡面平行的方向相距 0.6 m。求光由物體經鏡反射到達眼睛所走的總路程。',
    r'A small object is 0.3 m in front of a plane mirror and an eye is 0.5 m in front of the mirror. They are 0.6 m apart in the direction parallel to the mirror. Find the total distance travelled by the light from the object to the eye via the mirror.',
    r'總路程 = 像到眼睛的距離 $=\sqrt{(0.3+0.5)^2+0.6^2}$ \quad 1M\\$=%s$ m \quad 1A' % sf(plen, 2),
    r'Total distance = distance from the image to the eye $=\sqrt{(0.3+0.5)^2+0.6^2}$ \quad 1M\\$=%s$ m \quad 1A' % sf(plen, 2)))

dAB, dOA = 2.5, 0.8
i1 = dOA                      # 第一個像在 A 後
dI1B = i1 + dAB
dist = (dAB - dOA) + dI1B
assert abs(dI1B - 3.3) < 1e-9 and abs(dist - 5.0) < 1e-9
Q.append(s(2, 3, 4,
    r'兩塊平面鏡 A 和 B 互相平行並相向，相距 2.5 m。細小的物體 O 在兩鏡之間，與 A 相距 0.8 m。由 O 發出的光先被 A 反射，再被 B 反射。這些光所成的像在 B 後多遠？該像與 O 相距多遠？',
    r'Two plane mirrors A and B face each other and are parallel, 2.5 m apart. A small object O between them is 0.8 m from A. Light from O is reflected first by A and then by B. How far behind B is the image formed by this light? How far is this image from O?',
    r'先經 A 反射：像 I$_1$ 在 A 後 0.8 m，與 B 相距 $0.8+2.5=%s$ m \quad 1M\\再經 B 反射：像在 B 後 %s m \quad 1A\\O 距 B $2.5-0.8=1.7$ m，像與 O 相距 $1.7+%s=%s$ m \quad 1A' % (sf(dI1B, 2), sf(dI1B, 2), sf(dI1B, 2), sf(dist, 2)),
    r'After A: image I$_1$ is 0.8 m behind A, i.e. $0.8+2.5=%s$ m from B \quad 1M\\After B: the image is %s m behind B \quad 1A\\O is $2.5-0.8=1.7$ m from B, so the image is $1.7+%s=%s$ m from O \quad 1A' % (sf(dI1B, 2), sf(dI1B, 2), sf(dI1B, 2), sf(dist, 2))))

S_, E = (1, 3), (5, 1)
S2 = image(S_, (0, 0), (0, 5)); S21 = image(S2, (0, 0), (5, 0))
X1 = refl_pt(S2, E, (0, 0), (5, 0)); X2 = refl_pt(S_, X1, (0, 0), (0, 5))
assert X1[0] > 0 and X2[1] > 0
plen = math.hypot(E[0] - S21[0], E[1] - S21[1]) * 10
Q.append(s(3, 3, 4,
    r'兩塊平面鏡互相垂直，一塊沿 $x$ 軸（$y=0$，$x>0$），另一塊沿 $y$ 軸（$x=0$，$y>0$）。點光源 S 在 (1, 3)，眼睛在 (5, 1)，坐標以 10 cm 為單位。由 S 發出的一條光線先被沿 $y$ 軸的鏡反射，再被沿 $x$ 軸的鏡反射，然後進入眼睛。求光線由 S 到眼睛所走的總路程。',
    r'Two plane mirrors are perpendicular to each other, one along the $x$-axis ($y=0$, $x>0$) and the other along the $y$-axis ($x=0$, $y>0$). A point source S is at (1, 3) and an eye is at (5, 1), with coordinates in units of 10 cm. A ray from S is reflected first by the mirror along the $y$-axis and then by the mirror along the $x$-axis before entering the eye. Find the total distance travelled by the light from S to the eye.',
    r'S 在 $y$ 軸鏡中的像 (−1, 3)，此像在 $x$ 軸鏡（延長線）中的像 (−1, −3) \quad 1M\\總路程 = 由 (−1, −3) 到 (5, 1) 的距離 $=\sqrt{6^2+4^2}$ 單位 \quad 1M\\$=%s$ cm \quad 1A' % sf(plen, 3),
    r'Image of S in the $y$-axis mirror: (−1, 3); its image in (the extension of) the $x$-axis mirror: (−1, −3) \quad 1M\\Total distance = distance from (−1, −3) to (5, 1) $=\sqrt{6^2+4^2}$ units \quad 1M\\$=%s$ cm \quad 1A' % sf(plen, 3)))


# =====================================================================
# 課題二：可見範圍（view）
# =====================================================================
T = 'view'


def vis(E, m1, m2, Pt):
    """眼睛 E 能否在鏡 m1-m2 中看見 Pt。"""
    X = refl_pt(Pt, E, m1, m2)
    t = ((X[0] - m1[0]) * (m2[0] - m1[0]) + (X[1] - m1[1]) * (m2[1] - m1[1])) / ((m2[0] - m1[0]) ** 2 + (m2[1] - m1[1]) ** 2)
    # 物與眼須在鏡同一側
    side = lambda p: (m2[0] - m1[0]) * (p[1] - m1[1]) - (m2[1] - m1[1]) * (p[0] - m1[0])
    return 0 <= t <= 1 and side(E) * side(Pt) > 0


# ---------- MC ----------
# V-MC1 易：方格，哪些物體可見
E = (-2, 4); m1, m2 = (0, 3), (0, 5)
pts = {'P': (-6, 7), 'Q': (-2, 1), 'R': (-4, 6)}
assert [vis(E, m1, m2, p) for p in pts.values()] == [True, False, True]


def f_vmc1(L):
    b = grid(-7, 0, 3, 8) + mirror(0, 3, 0, 5, side=-1)
    b += r'\draw[gray,dashed] (0,0) -- (0,3) (0,5) -- (0,8);'
    b += eye(-2, 4, 0, 'E')
    for k, (px, py) in pts.items():
        b += dot(px, py, k, 'above')
    return pic(b, 0.5)


Q.append(mc(1,
    r'下圖為繪於方格上的俯視圖。一塊細小的平面鏡掛在牆上（虛線表示牆），眼睛在 E。眼睛可以在鏡中看見下列哪些物體的像？\\(1) P\\(2) Q\\(3) R',
    r'The figure is a top view drawn on a grid. A small plane mirror hangs on a wall (the dashed line shows the wall) and an eye is at E. Which of the following objects can the eye see in the mirror?\\(1) P\\(2) Q\\(3) R',
    st('13'), [st('1'), st('2'), st('123')],
    r'眼睛的像 E′ 在鏡後 2 格。由 E′ 經鏡的上、下兩端畫直線，兩線之間（鏡前）為可見範圍：在 P 所在的直線上（鏡前 6 格）範圍為 E 的水平格線下 4 格至上 4 格，P（上 3 格）在範圍內；在 R 的直線上（鏡前 4 格）範圍為下 3 格至上 3 格，R（上 2 格）在範圍內；在 Q 的直線上範圍為下 2 格至上 2 格，Q（下 3 格）在範圍外。',
    r'The image E′ of the eye is 2 squares behind the mirror. Lines from E′ through the two ends of the mirror bound the field of view. On the line of P (6 squares in front) the field extends from 4 squares below to 4 squares above the horizontal grid line of E, so P (3 above) is seen; on the line of R (4 squares in front) it is 3 below to 3 above, so R (2 above) is seen; on the line of Q it is 2 below to 2 above, so Q (3 below) is not seen.',
    fig=f_vmc1('zh')))

# V-MC2 易：全身鏡最短長度
Q.append(mc(1,
    r'一名小孩高 1.20 m，眼睛離地 1.10 m。他要在一塊豎直的平面鏡中看見自己的全身，鏡最少要多長？',
    r'A child is 1.20 m tall and his eyes are 1.10 m above the floor. What is the minimum length of a vertical plane mirror in which he can see his whole body?',
    '0.60 m', ['0.30 m', '0.55 m', '1.20 m'],
    r'由頭頂和腳反射進入眼睛的光線，在鏡上的反射點分別在頭頂與眼睛的中點和腳與眼睛的中點，兩點相距身高的一半：$\dfrac{1.20}{2}=0.60$ m。0.55 m 是眼高的一半（只是鏡下端離地的高度）；1.20 m 誤以為要等於身高；0.30 m 是身高的四分之一。',
    r'The rays from the top of the head and from the feet are reflected at the mid-points between head and eye and between feet and eye; these are half the body height apart: $\dfrac{1.20}{2}=0.60$ m. 0.55 m is half the eye height (the height of the lower edge); 1.20 m wrongly takes the full height; 0.30 m is a quarter of the height.'))

# V-MC3 易：全身鏡下端高度
Hg, Eg = 1.52, 1.42
assert abs(Eg / 2 - 0.71) < 1e-9 and abs(Eg + (Hg - Eg) / 2 - 1.47) < 1e-9
Q.append(mc(1,
    r'一名女生高 1.52 m，眼睛離地 1.42 m。她想在牆上掛一塊最短的豎直平面鏡，剛好看見自己的全身。鏡的下端應離地多高？',
    r'A girl is 1.52 m tall and her eyes are 1.42 m above the floor. She wants to hang the shortest possible vertical plane mirror on a wall so that she can just see her whole body. How high above the floor should the lower edge of the mirror be?',
    '0.71 m', ['0.76 m', '1.42 m', '1.47 m'],
    r'由腳射出的光線在腳與眼睛的中點高度反射：$\dfrac{1.42}{2}=0.71$ m。0.76 m 是身高的一半（即鏡的最短長度）；1.47 m 是鏡上端的高度 $1.42+\dfrac{1.52-1.42}{2}$；1.42 m 是眼睛的高度。',
    r'The ray from the feet is reflected at half the eye height: $\dfrac{1.42}{2}=0.71$ m. 0.76 m is half the body height (the minimum length); 1.47 m is the height of the upper edge, $1.42+\dfrac{1.52-1.42}{2}$; 1.42 m is the eye height.'))

# V-MC4 易：倒後鏡的可見範圍
w, b, D = 0.12, 0.50, 20.0
W = w * (D + b) / b
Q.append(mc(1,
    r'一輛汽車的倒後鏡（平面鏡）闊 0.12 m，司機的眼睛在鏡前 0.50 m，正對鏡的中央。司機從鏡中可看見車後、離鏡 20 m 處多闊的範圍（沿與鏡面平行的方向量度）？',
    r'The rear-view mirror (a plane mirror) of a car is 0.12 m wide. The driver’s eyes are 0.50 m in front of the mirror, opposite its centre. How wide a region (measured parallel to the mirror) can the driver see in the mirror at 20 m from the mirror?',
    sf(W, 2) + ' m', [sf(w * D / b, 2) + ' m', sf(W / 2, 2) + ' m', '0.24 m'],
    r'由眼睛的像 E′（鏡後 0.50 m）經鏡兩邊畫直線，在離 E′ $20+0.50$ m 處的闊度 $=0.12\times\dfrac{20+0.50}{0.50}=%s$ m。%s m 漏了 E′ 與鏡的 0.50 m；%s m 是一半；0.24 m 只是鏡闊的兩倍。' % (sf(W, 2), sf(w * D / b, 2), sf(W / 2, 2)),
    r'Draw lines from the image E′ of the eye (0.50 m behind the mirror) through the edges of the mirror. At $20+0.50$ m from E′ the width $=0.12\times\dfrac{20+0.50}{0.50}=%s$ m. %s m omits the 0.50 m between E′ and the mirror; %s m is half; 0.24 m is just twice the mirror width.' % (sf(W, 2), sf(w * D / b, 2), sf(W / 2, 2))))

# V-MC5 易：可見範圍的概念
Q.append(mc(1,
    r'以下哪些關於平面鏡可見範圍的陳述是正確的？\\(1) 可見範圍的大小與被觀看物體的大小有關。\\(2) 眼睛移近鏡面時，可見範圍增大。\\(3) 可見範圍的邊界，是由眼睛的像經鏡的兩端畫出的直線。',
    r'Which of the following statements about the field of view of a plane mirror are correct?\\(1) The size of the field of view depends on the size of the object being viewed.\\(2) When the eye moves closer to the mirror, the field of view becomes larger.\\(3) The boundaries of the field of view are the straight lines drawn from the image of the eye through the two ends of the mirror.',
    st('23'), [st('2'), st('3'), st('123')],
    r'可見範圍只由眼睛的位置及鏡的大小決定，與物體無關，所以 (1) 錯。眼睛移近鏡面，E′ 亦移近鏡面，經鏡兩端的直線張開的角度增大，範圍增大。進入眼睛的反射光線看來都由 E′ 經鏡面射出，所以邊界是 E′ 經鏡兩端的直線。',
    r'The field of view depends only on the eye position and the mirror size, not on the object, so (1) is wrong. When the eye moves closer, E′ also moves closer to the mirror and the lines through the two ends open out at a larger angle, so the field is larger. The rays entering the eye all appear to come from E′ through the mirror, so the boundaries are the lines from E′ through the two ends.'))

# V-MC6 中：眼睛不正對鏡，可見範圍位置
w, b, D, xe = 0.60, 0.40, 2.0, -0.20
k = (D + b) / b
lo, hi = xe + k * (0 - xe), xe + k * (w - xe)
assert abs(lo - 1.0) < 1e-9 and abs(hi - 4.6) < 1e-9
xc = w / 2
lo2, hi2 = xc - k * w / 2, xc + k * w / 2
lo3, hi3 = xe + (D / b) * (0 - xe), xe + (D / b) * (w - xe)


def f_vmc6(L):
    t = {'zh': ('牆', '平面鏡'), 'en': ('wall', 'plane mirror')}[L]
    u = 1.6
    b_ = mirror(0, 0, u * w, 0, side=1, step=0.2, h=0.18) + node(u * w, 0, t[1], 'right', 'inner sep=3pt')
    b_ += r'\draw[line width=1.0pt] (-1.4,%.2f) -- (7.8,%.2f);' % (-u * D, -u * D) + node(7.8, -u * D, t[0], 'right')
    b_ += eye(u * xe, -u * b, 80, 'E')
    b_ += r'\draw[gray,dashed] (%.2f,%.2f) -- (-0.9,%.2f) (0,0) -- (-0.9,0);' % (u * xe, -u * b, -u * b)
    b_ += dim(-0.8, -u * b, -0.8, 0, '0.40 m', pos='midway,left')
    b_ += r'\draw[gray,dashed] (0,0) -- (0,0.8) (%.2f,0) -- (%.2f,0.8) (%.2f,%.2f) -- (%.2f,0.8);' % (u * w, u * w, u * xe, -u * b + 0.3, u * xe)
    b_ += dim(0, 0.65, u * w, 0.65, '0.60 m', pos='midway,above')
    b_ += dim(u * xe, 0.65, 0, 0.65, '', ext=False) + node(u * xe, 0.65, '0.20 m', 'left', 'font=\\footnotesize')
    b_ += dim(-1.2, -u * D, -1.2, 0, '2.0 m', pos='midway,left')
    return pic(b_, 1.0)


Q.append(mc(2,
    r'下圖為俯視圖（不按比例）。一塊闊 0.60 m 的平面鏡掛在一面牆上；對面另有一面與鏡平行的牆，離鏡 2.0 m。眼睛 E 在鏡前 0.40 m，在鏡左端以左 0.20 m（沿與鏡面平行的方向）。眼睛能在鏡中看見對面牆上的哪一段？（距離由鏡左端正對的位置沿牆向右量度。）',
    r'The figure is a top view (not to scale). A plane mirror 0.60 m wide hangs on a wall; another wall parallel to the mirror is 2.0 m from it. An eye E is 0.40 m in front of the mirror and 0.20 m to the left of the left end of the mirror (parallel to the mirror). Which part of the opposite wall can the eye see in the mirror? (Distances are measured to the right along the wall from the point opposite the left end of the mirror.)',
    ('%s m 至 %s m' % (sf(lo, 2), sf(hi, 2)), '%s m to %s m' % (sf(lo, 2), sf(hi, 2))),
    [('%s m 至 %s m' % (sf(lo2, 2), sf(hi2, 2)), '%s m to %s m' % (sf(lo2, 2), sf(hi2, 2))),
     ('%s m 至 %s m' % (sf(lo3, 2), sf(hi3, 2)), '%s m to %s m' % (sf(lo3, 2), sf(hi3, 2))),
     ('%s m 至 %s m' % (sf(lo, 2), sf(lo + w * D / b, 2)), '%s m to %s m' % (sf(lo, 2), sf(lo + w * D / b, 2)))],
    r'E′ 在鏡後 0.40 m、鏡左端以左 0.20 m。由 E′ 到對面牆共 $2.0+0.40=2.4$ m，是 E′ 到鏡面距離的 6 倍。經鏡左端的直線在牆上的位置 $=-0.20+6(0.20)=%s$ m；經右端的 $=-0.20+6(0.80)=%s$ m。%s m 至 %s m 誤以為眼睛正對鏡的中央；%s m 至 %s m 用了 5 倍（漏了 E′ 與鏡的 0.40 m）；1.0 m 至 4.0 m 是由正確的左邊界再加上闊度 $0.60\times\dfrac{2.0}{0.40}=3.0$ m（漏了 E′ 與鏡的 0.40 m）。' % (sf(lo, 2), sf(hi, 2), sf(lo2, 2), sf(hi2, 2), sf(lo3, 2), sf(hi3, 2)),
    r'E′ is 0.40 m behind the mirror and 0.20 m to the left of its left end. From E′ to the opposite wall is $2.0+0.40=2.4$ m, 6 times the distance from E′ to the mirror. The line through the left end reaches the wall at $-0.20+6(0.20)=%s$ m; through the right end at $-0.20+6(0.80)=%s$ m. %s m to %s m wrongly assumes the eye is opposite the centre; %s m to %s m uses a factor 5 (omitting the 0.40 m between E′ and the mirror); 1.0 m to 4.0 m adds the width $0.60\times\dfrac{2.0}{0.40}=3.0$ m to the correct left boundary (omitting the 0.40 m between E′ and the mirror).' % (sf(lo, 2), sf(hi, 2), sf(lo2, 2), sf(hi2, 2), sf(lo3, 2), sf(hi3, 2)),
    **two(f_vmc6)))

# V-MC7 中：鏡太短，看見身體哪一段
H, Eh, bot, Lm = 1.70, 1.58, 0.80, 0.75
top = bot + Lm
low_seen, high_seen = 2 * bot - Eh, 2 * top - Eh
assert abs(low_seen - 0.02) < 1e-9 and abs(high_seen - 1.52) < 1e-9


def f_vmc7(L):
    t = {'zh': ('牆', '地面'), 'en': ('wall', 'floor')}[L]
    b_ = r'\draw[line width=0.8pt] (-0.5,0) -- (3.4,0);' + node(3.4, 0, t[1], 'right')
    b_ += r'\draw[gray] (3.0,0) -- (3.0,2.2);' + node(3.0, 2.2, t[0], 'above')
    b_ += mirror(3.0, bot, 3.0, top, side=-1, step=0.12, h=0.12)
    b_ += person(1.2, H, Eh, face=1)
    b_ += dim(3.6, 0, 3.6, bot, '0.80 m', pos='midway,right')
    b_ += dim(3.6, bot, 3.6, top, '0.75 m', pos='midway,right')
    b_ += dim(0.2, 0, 0.2, H, '1.70 m', pos='midway,left')
    b_ += r'\draw[gray,dashed] (%.2f,%.2f) -- (2.2,%.2f);' % (1.2 + 0.07, Eh, Eh) + node(2.2, Eh, '1.58 m', 'right', 'font=\\footnotesize')
    return pic(b_, 1.5)


Q.append(mc(2,
    r'一名男子高 1.70 m，眼睛離地 1.58 m，面向牆上一塊豎直的平面鏡站立。鏡長 0.75 m，下端離地 0.80 m（下圖，不按比例）。他在鏡中能看見自己身體由離地多高至多高的部分？',
    r'A man 1.70 m tall, with his eyes 1.58 m above the floor, stands facing a vertical plane mirror on a wall. The mirror is 0.75 m long and its lower edge is 0.80 m above the floor (figure not to scale). Between what heights above the floor is the part of his body that he can see in the mirror?',
    ('%s m 至 %s m' % (sf(low_seen, 1), sf(high_seen, 3)), '%s m to %s m' % (sf(low_seen, 1), sf(high_seen, 3))),
    [('0.80 m 至 1.55 m', '0.80 m to 1.55 m'), ('0 至 %s m' % sf(high_seen, 3), '0 to %s m' % sf(high_seen, 3)),
     ('%s m 至 1.70 m' % sf(low_seen, 1), '%s m to 1.70 m' % sf(low_seen, 1))],
    r'鏡上某一高度 $h$ 反射進入眼睛的光線，來自身體上高度 $2h-1.58$ m 的點（$h$ 是該點與眼睛高度的中點）。下端 0.80 m：$2(0.80)-1.58=%s$ m；上端 1.55 m：$2(1.55)-1.58=%s$ m。所以他看不見腳底的 0.02 m，也看不見頭頂的 0.18 m。0.80 m 至 1.55 m 只是鏡的位置。' % (sf(low_seen, 1), sf(high_seen, 3)),
    r'Light reflected into the eye at height $h$ on the mirror comes from the point of his body at height $2h-1.58$ m ($h$ is midway between that point and the eye). Lower edge 0.80 m: $2(0.80)-1.58=%s$ m; upper edge 1.55 m: $2(1.55)-1.58=%s$ m. So he cannot see the lowest 0.02 m or the top 0.18 m of his body. 0.80 m to 1.55 m is just the position of the mirror.' % (sf(low_seen, 1), sf(high_seen, 3)),
    **two(f_vmc7)))

# V-MC8 中：吸塵機械人走過可見範圍的時間
w, b, D, v = 0.35, 0.70, 2.1, 0.30
W = w * (D + b) / b
t = W / v
Q.append(mc(2,
    r'一塊闊 0.35 m 的平面鏡掛在牆上，一名學生的眼睛在鏡前 0.70 m，正對鏡的中央。一部吸塵機械人以 0.30 m s$^{-1}$ 的速率在學生身後、沿一條與鏡平行而離鏡 2.1 m 的直線移動。學生能在鏡中看見機械人多久？（把機械人當作一點。）',
    r'A plane mirror 0.35 m wide hangs on a wall. A student’s eye is 0.70 m in front of the mirror, opposite its centre. A robot vacuum cleaner moves at 0.30 m s$^{-1}$ behind the student along a straight line parallel to the mirror and 2.1 m from it. For how long can the student see the robot in the mirror? (Treat the robot as a point.)',
    sf(t, 2) + ' s', [sf(w * D / b / v, 2) + ' s', sf(2 * W / v, 2) + ' s', sf(w * (D - b) / b / v, 2) + ' s'],
    r'可見闊度 $=0.35\times\dfrac{2.1+0.70}{0.70}=%s$ m，時間 $=\dfrac{%s}{0.30}=%s$ s。%s s 漏了 E′ 與鏡的 0.70 m；%s s 是兩倍；%s s 誤用機械人與學生之間的 1.4 m。' % (sf(W, 2), sf(W, 2), sf(t, 2), sf(w * D / b / v, 2), sf(2 * W / v, 2), sf(w * (D - b) / b / v, 2)),
    r'Width of the field $=0.35\times\dfrac{2.1+0.70}{0.70}=%s$ m, time $=\dfrac{%s}{0.30}=%s$ s. %s s omits the 0.70 m between E′ and the mirror; %s s is double; %s s wrongly uses the 1.4 m between the robot and the student.' % (sf(W, 2), sf(W, 2), sf(t, 2), sf(w * D / b / v, 2), sf(2 * W / v, 2), sf(w * (D - b) / b / v, 2))))

# V-MC9 中：眼睛後退，可見闊度的變化（須先推算鏡闊）
W1, b1, b2, D = 2.45, 0.50, 1.0, 3.0
w = W1 * b1 / (D + b1)
W2 = w * (D + b2) / b2
assert abs(w - 0.35) < 1e-9 and abs(W2 - 1.40) < 1e-9
Q.append(mc(2,
    r'一名學生站在牆上一塊平面鏡前，眼睛在鏡前 0.50 m，正對鏡的中央。他身後有一面與鏡平行的牆，離鏡 3.0 m。他能在鏡中看見身後的牆闊 2.45 m 的部分。若他沿與鏡垂直的方向後退至鏡前 1.0 m，他能看見身後的牆多闊的部分？',
    r'A student stands in front of a plane mirror on a wall with his eye 0.50 m in front of the mirror, opposite its centre. Behind him is a wall parallel to the mirror and 3.0 m from it. He can see a 2.45 m wide part of this wall in the mirror. If he moves back perpendicular to the mirror until his eye is 1.0 m in front of it, how wide a part of the wall behind can he see?',
    sf(W2, 3) + ' m', [sf(W1 / 2, 3) + ' m', sf(W1, 3) + ' m', sf(W1 * 2, 3) + ' m'],
    r'先求鏡闊：$w=2.45\times\dfrac{0.50}{3.0+0.50}=%s$ m。後退後：$W=%s\times\dfrac{3.0+1.0}{1.0}=%s$ m。%s m 誤以為距離加倍闊度減半；%s m 誤以為不變；%s m 誤以為後退會看得更闊。' % (sf(w, 2), sf(w, 2), sf(W2, 3), sf(W1 / 2, 3), sf(W1, 3), sf(W1 * 2, 3)),
    r'First find the mirror width: $w=2.45\times\dfrac{0.50}{3.0+0.50}=%s$ m. After moving back: $W=%s\times\dfrac{3.0+1.0}{1.0}=%s$ m. %s m assumes doubling the distance halves the width; %s m assumes no change; %s m wrongly assumes moving back shows more.' % (sf(w, 2), sf(w, 2), sf(W2, 3), sf(W1 / 2, 3), sf(W1, 3), sf(W1 * 2, 3))))

# V-MC10 中：眼睛放在哪些位置可看見 O（由物體的像找範圍）
O = (1, 2); m1, m2 = (3, 0), (5, 0)
pts = {'Q': (6, 2), 'R': (8, 4), 'S': (4, 3)}
res = [vis(p, m1, m2, O) for p in pts.values()]
assert res == [True, True, False]


def f_vmc10(L):
    b_ = grid(0, 0, 9, 6) + mirror(3, 0, 5, 0, side=-1, step=0.33)
    b_ += dot(1, 2, 'O', 'above')
    for k_, (px, py) in pts.items():
        b_ += r'\draw[line width=0.8pt] (%.2f,%.2f) -- (%.2f,%.2f) (%.2f,%.2f) -- (%.2f,%.2f);' % (px - 0.2, py - 0.2, px + 0.2, py + 0.2, px - 0.2, py + 0.2, px + 0.2, py - 0.2)
        b_ += node(px, py, k_, 'above right')
    return pic(b_, 0.55)


Q.append(mc(2,
    r'下圖繪於方格上。O 為一塊細小的平面鏡前的點物體。把眼睛放在下列哪些位置，便可在鏡中看見 O 的像？\\(1) Q\\(2) R\\(3) S',
    r'The figure is drawn on a grid. O is a point object in front of a small plane mirror. At which of the following positions can an eye be placed to see the image of O in the mirror?\\(1) Q\\(2) R\\(3) S',
    st('12'), [st('1'), st('2'), st('123')],
    r'O 的像 O′ 在鏡下 2 格。只有在 O′ 經鏡兩端畫出的兩條直線之間的位置，反射光線才會射到：經鏡左端的直線每向右 1 格升 1 格，經右端的每向右 2 格升 1 格。在 Q 的豎直格線上範圍為 0.5 至 3 格高，Q（2 格）在內；在 R 的格線上範圍為 1.5 至 5 格，R（4 格）在內；在 S 的格線上範圍只到 1 格高，S（3 格）在外。',
    r'The image O′ is 2 squares below the mirror. Reflected light reaches only the region between the lines from O′ through the two ends of the mirror: the line through the left end rises 1 square per square to the right, the line through the right end rises 1 square per 2 squares. On the vertical grid line of Q the region is from 0.5 to 3 squares high, so Q (2) is inside; for R it is 1.5 to 5, so R (4) is inside; for S it reaches only 1 square high, so S (3) is outside.',
    fig=f_vmc10('zh')))

# V-MC11 中：看見整個貨架所需的最短鏡闊
Ws, b, c = 4.5, 1.0, 1.5
D = b + c
w = Ws * b / (D + b)
Q.append(mc(2,
    r'一名店員的眼睛在牆上一塊平面鏡前 1.0 m，正對鏡的中央。他身後 1.5 m 有一個闊 4.5 m、與鏡平行的貨架，貨架的中央正對鏡的中央。要在鏡中看見整個貨架，鏡最少要多闊？',
    r'A shop assistant’s eye is 1.0 m in front of a plane mirror on a wall, opposite its centre. 1.5 m behind him is a shelf 4.5 m wide, parallel to the mirror, with its centre opposite the centre of the mirror. What is the minimum width of the mirror for him to see the whole shelf in it?',
    sf(w, 3) + ' m', [sf(Ws * b / D, 3) + ' m', sf(Ws / 2, 3) + ' m', sf(w / 2, 3) + ' m'],
    r'貨架離鏡 $1.0+1.5=2.5$ m，離 E′ $2.5+1.0=3.5$ m。$w=4.5\times\dfrac{1.0}{3.5}=%s$ m。%s m 是 $4.5\times\dfrac{1.0}{2.5}$（漏了 E′ 與鏡的距離）；%s m 是誤用全身鏡「一半」的結果；%s m 是正確答案的一半。' % (sf(w, 3), sf(Ws * b / D, 3), sf(Ws / 2, 3), sf(w / 2, 3)),
    r'The shelf is $1.0+1.5=2.5$ m from the mirror and $2.5+1.0=3.5$ m from E′. $w=4.5\times\dfrac{1.0}{3.5}=%s$ m. %s m is $4.5\times\dfrac{1.0}{2.5}$ (omitting the distance between E′ and the mirror); %s m wrongly applies the “half” rule for a full-length mirror; %s m is half the correct answer.' % (sf(w, 3), sf(Ws * b / D, 3), sf(Ws / 2, 3), sf(w / 2, 3))))

# V-MC12 中：在鏡中看見身後大廈的最高點
Eh, b, bot, top, D = 1.5, 2.0, 1.0, 2.0, 32.0
hmax = top + (top - Eh) / b * D
assert abs(hmax - 10.0) < 1e-9


def f_vmc12(L):
    t = {'zh': ('大廈', '牆', '地面'), 'en': ('building', 'wall', 'ground')}[L]
    b_ = r'\draw[line width=0.8pt] (-0.6,0) -- (8.4,0);' + node(4.2, 0, t[2], 'below')
    b_ += r'\draw[gray] (0,0) -- (0,2.6);' + node(0, 2.6, t[1], 'above')
    b_ += mirror(0, 1.0, 0, 2.0, side=1, step=0.15, h=0.15)
    b_ += person(1.0, 1.7, 1.5, face=-1)
    b_ += r'\draw (6.6,0) rectangle (8.0,4.4);' + node(7.3, 4.4, t[0], 'above')
    for yy in (0.8, 1.6, 2.4, 3.2, 4.0):
        b_ += r'\draw[gray] (6.85,%.2f) rectangle (7.15,%.2f) (7.45,%.2f) rectangle (7.75,%.2f);' % (yy - 0.45, yy - 0.15, yy - 0.45, yy - 0.15)
    return pic(b_, 0.7)


Q.append(mc(2,
    r'一名學生站在牆上一塊豎直平面鏡前 2.0 m，眼睛離地 1.5 m。鏡的下端和上端分別離地 1.0 m 和 2.0 m。學生身後有一幢大廈，離鏡 32 m（下圖，不按比例）。他在鏡中最高能看見大廈離地多高的部分？',
    r'A student stands 2.0 m in front of a vertical plane mirror on a wall, with his eye 1.5 m above the ground. The lower and upper edges of the mirror are 1.0 m and 2.0 m above the ground. Behind the student is a building 32 m from the mirror (figure not to scale). What is the greatest height on the building that he can see in the mirror?',
    sf(hmax, 2) + ' m', [sf(Eh + 16 * 0.5, 2) + ' m', sf(17 * 0.5, 2) + ' m', '2.0 m'],
    r'E′ 在鏡後 2.0 m、離地 1.5 m。經鏡上端（2.0 m）的直線每向前 2.0 m 升高 0.5 m，即每米升 0.25 m；到大廈（鏡前 32 m）時高度 $=2.0+0.25\times32=%s$ m。9.5 m 是由眼睛高度起計卻只計鏡前的 32 m；8.5 m 漏加起點高度；2.0 m 只是鏡上端的高度。' % sf(hmax, 2),
    r'E′ is 2.0 m behind the mirror and 1.5 m above the ground. The line through the upper edge (2.0 m) rises 0.5 m for every 2.0 m, i.e. 0.25 m per metre; at the building (32 m in front of the mirror) its height $=2.0+0.25\times32=%s$ m. 9.5 m starts from the eye height but uses only the 32 m; 8.5 m omits the starting height; 2.0 m is just the top of the mirror.' % sf(hmax, 2),
    **two(f_vmc12)))

# V-MC13 難：逆向——眼睛要移近多少才看見鏡中的物體
Oh, Ox, Eh, bot = 1.0, 0.5, 1.6, 1.2
b0 = 1.5
yref = lambda bb: Oh + (Eh - Oh) * Ox / (Ox + bb)
assert yref(b0) < bot
bmax = (Eh - Oh) * Ox / (bot - Oh) - Ox
assert abs(bmax - 1.0) < 1e-9


def f_vmc13(L):
    t = {'zh': ('牆', '地面', '玩具 O'), 'en': ('wall', 'floor', 'toy O')}[L]
    u = 2.0
    b_ = r'\draw[line width=0.8pt] (-0.4,0) -- (4.4,0);' + node(4.4, 0, t[1], 'right')
    b_ += r'\draw[gray] (0,0) -- (0,4.6);' + node(0, 4.6, t[0], 'above')
    b_ += mirror(0, u * bot, 0, u * 2.0, side=1, step=0.2, h=0.15)
    b_ += r'\draw (%.2f,0) -- (%.2f,%.2f);' % (u * Ox, u * Ox, u * Oh - 0.08) + dot(u * Ox, u * Oh, t[2], 'right', r='2.2pt')
    b_ += person(u * b0, 3.45, u * Eh, face=-1)
    b_ += dim(-0.35, 0, -0.35, u * bot, '1.2 m', pos='midway,left')
    return pic(b_, 0.9)


Q.append(mc(3,
    r'一塊平面鏡掛在豎直的牆上，下端離地 1.2 m。一件玩具 O 放在架上，離地 1.0 m，在鏡前 0.5 m。一名學生站在鏡前 1.5 m，眼睛離地 1.6 m，他不能在鏡中看見 O（下圖，不按比例）。他應怎樣沿與鏡垂直的方向移動，才能在鏡中看見 O？',
    r'A plane mirror hangs on a vertical wall with its lower edge 1.2 m above the floor. A toy O on a shelf is 1.0 m above the floor and 0.5 m in front of the mirror. A student stands 1.5 m in front of the mirror with his eye 1.6 m above the floor, and he cannot see O in the mirror (figure not to scale). How should he move perpendicular to the mirror so that he can see O in it?',
    ('向鏡移近最少 0.50 m', 'move at least 0.50 m closer to the mirror'),
    [('向後退最少 0.50 m', 'move at least 0.50 m away from the mirror'),
     ('向鏡移近最少 1.0 m', 'move at least 1.0 m closer to the mirror'),
     ('無論怎樣移動都不能看見', 'he cannot see it however he moves')],
    r'O′ 在鏡後 0.5 m、離地 1.0 m。眼睛在鏡前 $b$ 時，反射點高度 $=1.0+0.6\times\dfrac{0.5}{0.5+b}$。$b=1.5$ m 時只有 1.15 m，低於鏡的下端。要 $\ge1.2$ m：$\dfrac{0.3}{0.5+b}\ge0.2$，$b\le1.0$ m，即最少移近 0.50 m。後退只會令反射點更低；1.0 m 是 $b$ 的最大值，不是要移動的距離。',
    r'O′ is 0.5 m behind the mirror and 1.0 m above the floor. With the eye at $b$ in front, the point of reflection is at height $1.0+0.6\times\dfrac{0.5}{0.5+b}$. For $b=1.5$ m it is only 1.15 m, below the lower edge. For $\ge1.2$ m: $\dfrac{0.3}{0.5+b}\ge0.2$, $b\le1.0$ m, i.e. move at least 0.50 m closer. Moving back lowers the point further; 1.0 m is the largest allowed $b$, not the distance to move.',
    **two(f_vmc13)))

# V-MC14 難：轉鏡與可見範圍
Q.append(mc(3,
    r'眼睛 E 在一塊細小的平面鏡前，透過鏡看見身後的景物。把鏡繞着通過鏡中心、在鏡面上的豎直軸轉動 $10^\circ$，E 不動。以下哪些陳述是正確的？\\(1) 眼睛的像 E′ 的位置改變。\\(2) E 經鏡中心看見的方向轉動了 $20^\circ$。\\(3) 可見範圍的方向只轉動了 $10^\circ$。',
    r'An eye E is in front of a small plane mirror and sees objects behind it through the mirror. The mirror is rotated through $10^\circ$ about a vertical axis through its centre on the mirror surface, while E stays still. Which of the following statements are correct?\\(1) The position of the image E′ of the eye changes.\\(2) The direction seen by E via the centre of the mirror turns through $20^\circ$.\\(3) The field of view turns through only $10^\circ$.',
    st('12'), [st('1'), st('2'), st('123')],
    r'鏡轉動後，E 對新鏡面的對稱點改變，所以 E′ 移動。由 E 射向鏡中心的直線不變，相當於入射光線不變而鏡轉 $10^\circ$，按光的可逆性，經鏡中心進入 E 的光線來自的方向轉動 $2\times10^\circ=20^\circ$，所以可見範圍亦轉動約 $20^\circ$，(3) 錯。',
    r'After rotation, the point symmetrical to E about the new mirror surface is different, so E′ moves. The line from E to the centre of the mirror is unchanged, which is like a fixed incident ray with the mirror turned $10^\circ$; by reversibility, the direction from which light reaches E via the centre turns through $2\times10^\circ=20^\circ$. So the field of view also turns through about $20^\circ$ and (3) is wrong.'))

# V-MC15 難：兩人互相看見，B 可走多遠
a, b, Lh, w = 0.6, 1.2, 2.7, 0.20
xr = Lh * a / (a + b)
Lmax = (xr + w / 2) * (a + b) / a
assert abs(xr - 0.9) < 1e-9 and abs(Lmax - 3.0) < 1e-9
Q.append(mc(3,
    r'A 和 B 兩人站在一面牆前，A 的眼睛離牆 0.6 m，B 的眼睛離牆 1.2 m，兩人沿與牆平行的方向相距 2.7 m。牆上掛着一塊闊 0.20 m 的細小平面鏡，A 剛好從鏡的中央看見 B 的像。B 沿與牆平行的方向遠離 A，最多可走多遠，A 仍能在鏡中看見 B？（A 和鏡不動。）',
    r'A and B stand in front of a wall. A’s eye is 0.6 m from the wall and B’s eye is 1.2 m from the wall; they are 2.7 m apart in the direction parallel to the wall. A small plane mirror 0.20 m wide hangs on the wall, and A sees the image of B at the centre of the mirror. B walks parallel to the wall away from A. What is the greatest distance B can walk so that A can still see B in the mirror? (A and the mirror do not move.)',
    '0.30 m', ['0.10 m', '0.15 m', '0.60 m'],
    r'反射點與 A 正對牆之點的距離 $x=L\times\dfrac{0.6}{0.6+1.2}=\dfrac{L}{3}$，$L=2.7$ m 時 $x=0.90$ m（鏡中央）。反射點最遠可到鏡的一邊，即 $x=0.90+0.10=1.0$ m，$L=3.0$ m，所以 B 最多可走 0.30 m。0.10 m 誤以為 B 移動的距離等於反射點移動的距離；0.15 m 用了倒轉的比例 $\dfrac{1.2}{1.8}$；0.60 m 是 $L$ 可變的總範圍（2.4 m 至 3.0 m）。',
    r'The point of reflection is at $x=L\times\dfrac{0.6}{0.6+1.2}=\dfrac{L}{3}$ from the point opposite A; for $L=2.7$ m, $x=0.90$ m (centre of the mirror). It can move at most to the edge, $x=0.90+0.10=1.0$ m, giving $L=3.0$ m, so B can walk at most 0.30 m. 0.10 m assumes B moves as far as the point of reflection; 0.15 m uses the inverted ratio $\dfrac{1.2}{1.8}$; 0.60 m is the whole possible range of $L$ (2.4 m to 3.0 m).'))

# V-MC16 難：全身鏡綜合判斷
Q.append(mc(3,
    r'一名女生站在牆上一塊豎直的平面鏡前，鏡長剛好等於她身高的一半，位置剛好讓她看見自己的全身。她身後有一面與鏡平行的牆。以下哪些陳述是正確的？\\(1) 她向後退，仍然剛好能看見自己的全身。\\(2) 她走近鏡，在鏡中看見身後的牆的部分會較闊。\\(3) 若把鏡向下移（長度不變），她會看不見頭頂，但仍看見自己的腳。',
    r'A girl stands in front of a vertical plane mirror on a wall. The length of the mirror is exactly half her height and its position just allows her to see her whole body. Behind her is a wall parallel to the mirror. Which of the following statements are correct?\\(1) If she moves backwards, she can still just see her whole body.\\(2) If she walks towards the mirror, the part of the wall behind her seen in the mirror becomes wider.\\(3) If the mirror is moved downwards (length unchanged), she can no longer see the top of her head but can still see her feet.',
    st('123'), [st('12'), st('13'), st('23')],
    r'(1) 反射點永遠在頭頂與眼睛、腳與眼睛的中點，與距離無關。(2) 設她離鏡 $b$、身後的牆離她 $c$，可見闊度 $=w\times\dfrac{b+(b+c)}{b}=w\left(2+\dfrac{c}{b}\right)$，$b$ 減小時闊度增大。(3) 鏡上端低於頭頂與眼睛的中點，便看不見頭頂；下端更低，腳仍可看見。三項都正確。',
    r'(1) The points of reflection are always midway between head and eye and between feet and eye, independent of distance. (2) With the eye at $b$ from the mirror and the wall $c$ behind her, the width seen $=w\times\dfrac{b+(b+c)}{b}=w\left(2+\dfrac{c}{b}\right)$, which increases as $b$ decreases. (3) The upper edge falls below the mid-point between head and eye, so the top of the head is lost; the lower edge is even lower, so the feet are still seen. All three are correct.'))

# V-MC17 中：眼睛沿鏡平移，可見範圍向相反方向移動
de, b, D = 0.10, 0.50, 3.0
sh = de * D / b
Q.append(mc(2,
    r'眼睛在一塊平面鏡前 0.50 m，從鏡中看見身後一面與鏡平行、離鏡 3.0 m 的牆。若眼睛沿與鏡面平行的方向向右移 0.10 m（仍在鏡前 0.50 m），在牆上看見的範圍怎樣移動？',
    r'An eye is 0.50 m in front of a plane mirror and sees, in the mirror, a wall behind it that is parallel to the mirror and 3.0 m from it. If the eye moves 0.10 m to the right parallel to the mirror (still 0.50 m in front of it), how does the part of the wall seen move?',
    ('向左移 %s m' % sf(sh, 2), 'it moves %s m to the left' % sf(sh, 2)),
    [('向右移 %s m' % sf(sh, 2), 'it moves %s m to the right' % sf(sh, 2)),
     ('向左移 %s m' % sf(de * (D + b) / b, 2), 'it moves %s m to the left' % sf(de * (D + b) / b, 2)),
     ('向右移 0.10 m', 'it moves 0.10 m to the right')],
    r'E′ 亦向右移 0.10 m。邊界線經過固定的鏡邊：以鏡邊為支點，E′ 在鏡後 0.50 m 向右移 0.10 m，則鏡前 3.0 m 處的邊界向左移 $0.10\times\dfrac{3.0}{0.50}=%s$ m（與眼睛移動方向相反）。%s m 誤用 $\dfrac{3.0+0.50}{0.50}$；以為範圍跟眼睛同方向移動是常見錯誤。' % (sf(sh, 2), sf(de * (D + b) / b, 2)),
    r'E′ also moves 0.10 m to the right. Each boundary line passes through a fixed edge of the mirror, which acts as a pivot: E′, 0.50 m behind it, moves 0.10 m right, so the boundary 3.0 m in front moves $0.10\times\dfrac{3.0}{0.50}=%s$ m to the left (opposite to the eye). %s m wrongly uses $\dfrac{3.0+0.50}{0.50}$; thinking the field moves the same way as the eye is a common mistake.' % (sf(sh, 2), sf(de * (D + b) / b, 2))))

# ---------- SQ ----------
# V-SQ1 易：方格作圖找可見範圍
E = (-3, 5); m1, m2 = (0, 2), (0, 4)
pts = {'P': (-7, 1), 'Q': (-3, 2), 'R': (-5, 3)}
assert [vis(E, m1, m2, p) for p in pts.values()] == [True, True, False]


def f_vsq1(L):
    b_ = grid(-8, 0, 4, 7) + mirror(0, 2, 0, 4, side=-1)
    b_ += r'\draw[gray,dashed] (0,0) -- (0,2) (0,4) -- (0,7);'
    b_ += eye(-3, 5, math.degrees(math.atan2(-2, 3)), 'E')
    for k_, (px, py) in pts.items():
        b_ += dot(px, py, k_, 'above')
    return pic(b_, 0.5)


Q.append(sq(1,
    r'下圖為繪於方格上的俯視圖，每格代表 0.5 m。一塊平面鏡掛在牆上（虛線表示牆），眼睛在 E。P、Q 和 R 是房間內的三件物體。',
    r'The figure is a top view drawn on a grid in which each square represents 0.5 m. A plane mirror hangs on a wall (the dashed line shows the wall) and an eye is at E. P, Q and R are three objects in the room.',
    [P(1, 1, r'在圖上標出眼睛的像 E′。', r'Mark the image E′ of the eye on the figure.',
       r'E′ 在鏡後 3 格（1.5 m），與 E 在同一水平格線上', r'E′ is 3 squares (1.5 m) behind the mirror, on the same horizontal grid line as E', '1A'),
     P(2, 2, r'在圖上畫出眼睛在鏡中的可見範圍，並以陰影表示。', r'Draw the field of view of the eye in the mirror and shade it.',
       r'由 E′ 經鏡的上端及下端畫兩條直線延至鏡前 \quad 1\\兩線之間、鏡前的區域塗上陰影 \quad 1',
       r'Draw two straight lines from E′ through the upper and lower ends of the mirror, extended in front of it \quad 1\\Shade the region between them in front of the mirror \quad 1', '1+1'),
     P(2, 2, r'眼睛可在鏡中看見 P、Q、R 之中哪些物體？', r'Which of P, Q and R can the eye see in the mirror?',
       r'P 和 Q \quad 1+1\\（可見範圍的上邊界由 E′ 經鏡上端畫出，每向左 3 格降 1 格（高度由方格底線起計）：在 P 的豎直格線上邊界高 1.7 格，P（1 格高）在內；在 Q 的格線上邊界高 3 格，Q（2 格高）在內；在 R 的格線上邊界只高 2.3 格，R（3 格高）在外。下邊界在這些格線上都低於圖的底線。）',
       r'P and Q \quad 1+1\\(The upper boundary, from E′ through the upper end of the mirror, falls 1 square for every 3 squares to the left (heights measured from the bottom grid line): on the vertical grid line of P it is 1.7 squares high, so P (1 square high) is inside; for Q it is 3 squares high, so Q (2 squares high) is inside; for R it is only 2.3 squares high, so R (3 squares high) is outside. The lower boundary is below the bottom of the grid on these lines.)', '1+1')],
    fig=f_vsq1('zh')))


def topfig(L, wlab, blab, Dlab, line_zh, line_en, mir_zh='平面鏡', mir_en='plane mirror', yb=-1.3, yD=-3.6, dash_line=False):
    """俯視圖（不按比例）：鏡在上方，眼睛在鏡前，下方為一條與鏡平行的牆／路線。"""
    b_ = mirror(-0.7, 0, 0.7, 0, side=1, step=0.2, h=0.18) + node(0.7, 0, mir_zh if L == 'zh' else mir_en, 'right', 'inner sep=3pt')
    b_ += eye(0, yb, 90, 'E')
    b_ += r'\draw[line width=%s] (-3.6,%.2f) -- (3.6,%.2f);' % ('0.6pt,dashed' if dash_line else '1.0pt', yD, yD)
    b_ += node(3.6, yD, line_zh if L == 'zh' else line_en, 'right')
    b_ += r'\draw[gray,dashed] (-0.7,0) -- (-0.7,0.7) (0.7,0) -- (0.7,0.7);' + dim(-0.7, 0.55, 0.7, 0.55, wlab, pos='midway,above')
    b_ += r'\draw[gray,dashed] (0,%.2f) -- (-1.5,%.2f) (-0.7,0) -- (-1.5,0);' % (yb, yb) + dim(-1.35, yb, -1.35, 0, blab, pos='midway,left')
    b_ += r'\draw[gray,dashed] (0.7,0) -- (2.4,0);' + dim(2.25, yD, 2.25, 0, Dlab, pos='midway,right')
    return pic(b_, 1.0)


# V-SQ2 易：全身鏡
H, Eh = 1.56, 1.44
Lmin, bot = H / 2, Eh / 2
top = bot + Lmin


def f_vsq2(L):
    t = {'zh': ('牆', '地面'), 'en': ('wall', 'floor')}[L]
    b_ = r'\draw[line width=0.8pt] (-0.4,0) -- (3.2,0);' + node(3.2, 0, t[1], 'right')
    b_ += r'\draw[line width=0.8pt] (2.6,0) -- (2.6,2.1);' + node(2.6, 2.1, t[0], 'above')
    b_ += person(1.2, H, Eh, face=1)
    b_ += node(1.2, H, 'H', 'above', 'inner sep=2pt') + node(1.2, 0, 'F', 'below')
    b_ += node(1.42, Eh - 0.02, 'E', 'right', 'inner sep=1pt')
    b_ += dim(0.3, 0, 0.3, H, '1.56 m', pos='midway,left')
    b_ += r'\draw[gray,dashed] (1.62,%.2f) -- (2.3,%.2f);' % (Eh, Eh) + dim(2.2, 0, 2.2, Eh, '1.44 m', pos='midway,left')
    return pic(b_, 1.5)


Q.append(sq(1,
    r'一名學生高 1.56 m，眼睛 E 離地 1.44 m。她站在一面豎直的牆前，想在牆上掛一塊最短的平面鏡，剛好看見自己的全身（H 為頭頂，F 為腳）。',
    r'A student is 1.56 m tall and her eye E is 1.44 m above the floor. She stands in front of a vertical wall and wants to hang the shortest possible plane mirror on it so that she can just see her whole body (H is the top of her head and F her feet).',
    [P(1, 2, r'鏡最少要多長？', r'What is the minimum length of the mirror?',
       r'$\dfrac{1.56}{2}=%s$ m' % sf(Lmin, 2), r'$\dfrac{1.56}{2}=%s$ m' % sf(Lmin, 2), '1A'),
     P(2, 3, r'鏡的下端和上端應分別離地多高？', r'How high above the floor should the lower edge and the upper edge of the mirror be?',
       r'下端：F 與 E 的中點，$\dfrac{1.44}{2}=%s$ m \quad 1A\\上端：H 與 E 的中點，$1.44+\dfrac{1.56-1.44}{2}=%s$ m \quad 1A' % (sf(bot, 2), sf(top, 3)),
       r'Lower edge: midway between F and E, $\dfrac{1.44}{2}=%s$ m \quad 1A\\Upper edge: midway between H and E, $1.44+\dfrac{1.56-1.44}{2}=%s$ m \quad 1A' % (sf(bot, 2), sf(top, 3)), '1A+1A'),
     P(2, 3, r'她說：「我站得離牆越遠，所需的鏡便越長。」她的說法對嗎？試用光線圖的幾何關係解釋。', r'She says, “The farther I stand from the wall, the longer the mirror I need.” Is she correct? Explain using the geometry of the ray diagram.',
       r'不對 \quad 1\\H 和 F 的像都在鏡後與人等距；由像到 E 的光線在鏡面上的反射點永遠在 H 與 E、F 與 E 的中點高度，與距離無關，所以鏡長仍是身高的一半 \quad 1',
       r'No \quad 1\\The images of H and F are as far behind the mirror as she is in front; the rays from them to E always cross the mirror at the heights midway between H and E and between F and E, whatever the distance, so the length is still half her height \quad 1', '1+1')],
    **two(f_vsq2)))

# V-SQ3 易：理髮店，看見身後的牆
w, b1, D = 0.90, 0.80, 2.8
W1 = w * (D + b1) / b1
b2 = 0.60
W2 = w * (D + b2) / b2
xc = 2.4
Q.append(sq(1,
    r'理髮店的顧客坐在牆上一塊闊 0.90 m 的平面鏡前，眼睛 E 在鏡前 0.80 m，正對鏡的中央。他身後有一面與鏡平行的牆，離鏡 2.8 m（下圖為俯視圖，不按比例）。',
    r'A customer in a barber shop sits in front of a plane mirror 0.90 m wide on a wall. His eye E is 0.80 m in front of the mirror, opposite its centre. Behind him is a wall parallel to the mirror and 2.8 m from it (the figure is a top view, not to scale).',
    [P(2, 3, r'他能在鏡中看見身後的牆多闊的部分？', r'How wide a part of the wall behind him can he see in the mirror?',
       r'$W=0.90\times\dfrac{2.8+0.80}{0.80}$ \quad 1M\\$=%s$ m \quad 1A' % sf(W1, 3),
       r'$W=0.90\times\dfrac{2.8+0.80}{0.80}$ \quad 1M\\$=%s$ m \quad 1A' % sf(W1, 3), '1M+1A'),
     P(2, 3, r'他把身子向前傾，使眼睛移至鏡前 0.60 m（仍正對鏡的中央）。現在他能看見身後的牆多闊的部分？', r'He leans forward so that his eye is 0.60 m in front of the mirror (still opposite its centre). How wide a part of the wall behind can he see now?',
       r'$W=0.90\times\dfrac{2.8+0.60}{0.60}$ \quad 1M\\$=%s$ m \quad 1A' % sf(W2, 3),
       r'$W=0.90\times\dfrac{2.8+0.60}{0.60}$ \quad 1M\\$=%s$ m \quad 1A' % sf(W2, 3), '1M+1A'),
     P(2, 2, r'身後的牆上有一個掛鐘，在牆上正對鏡中央之點左方 2.4 m。在 (a) 和 (b) 的位置，他能否在鏡中看見掛鐘？', r'A clock on the wall behind him is 2.4 m to the left of the point on that wall opposite the centre of the mirror. Can he see the clock in the mirror in the positions of (a) and (b)?',
       r'(a)：範圍只到中央兩旁各 $\dfrac{%s}{2}=%s$ m，看不見 \quad 1\\(b)：範圍到兩旁各 %s m，看見 \quad 1' % (sf(W1, 3), sf(W1 / 2, 3), sf(W2 / 2, 3)),
       r'(a): the field extends only $\dfrac{%s}{2}=%s$ m on each side of the centre, so no \quad 1\\(b): it extends %s m on each side, so yes \quad 1' % (sf(W1, 3), sf(W1 / 2, 3), sf(W2 / 2, 3)), '1+1')],
    **two(lambda L: topfig(L, '0.90 m', '0.80 m', '2.8 m', '身後的牆', 'wall behind'))))

# V-SQ4 中：倒後鏡
w, b, D = 0.10, 0.50, 15.0
W1 = w * (D + b) / b
W2 = 0.15 * (D + b) / b
W3 = w * (D + 0.40) / 0.40
Q.append(sq(2,
    r'一輛汽車的倒後鏡是一塊闊 0.10 m 的平面鏡。司機的眼睛在鏡前 0.50 m，正對鏡的中央，從鏡中觀看車後的道路。',
    r'The rear-view mirror of a car is a plane mirror 0.10 m wide. The driver’s eye is 0.50 m in front of the mirror, opposite its centre, and he watches the road behind through the mirror.',
    [P(2, 3, r'在離鏡 15 m 處，司機可在鏡中看見多闊的道路（沿與鏡面平行的方向量度）？', r'At 15 m from the mirror, how wide a part of the road (measured parallel to the mirror) can the driver see in the mirror?',
       r'$W=0.10\times\dfrac{15+0.50}{0.50}$ \quad 1M\\$=%s$ m \quad 1A' % sf(W1, 2),
       r'$W=0.10\times\dfrac{15+0.50}{0.50}$ \quad 1M\\$=%s$ m \quad 1A' % sf(W1, 2), '1M+1A'),
     P(1, 2, r'若改用闊 0.15 m 的平面鏡（眼睛位置不變），在 15 m 處的闊度變為多少？', r'If a plane mirror 0.15 m wide is used instead (eye position unchanged), what does the width at 15 m become?',
       r'闊度與鏡闊成正比：$%s\times1.5=%s$ m' % (sf(W1, 2), sf(W2, 3)), r'The width is proportional to the mirror width: $%s\times1.5=%s$ m' % (sf(W1, 2), sf(W2, 3)), '1A'),
     P(2, 3, r'司機仍用 0.10 m 闊的鏡，但把頭向鏡移近，使眼睛在鏡前 0.40 m。求在 15 m 處的新闊度。', r'With the 0.10 m mirror, the driver moves his head towards the mirror so that his eye is 0.40 m in front of it. Find the new width at 15 m.',
       r'$W=0.10\times\dfrac{15+0.40}{0.40}$ \quad 1M\\$=%s$ m \quad 1A' % sf(W3, 3),
       r'$W=0.10\times\dfrac{15+0.40}{0.40}$ \quad 1M\\$=%s$ m \quad 1A' % sf(W3, 3), '1M+1A'),
     P(1, 2, r'駕駛課程教導司機在轉線前要轉頭察看，不可只靠倒後鏡。從可見範圍的角度解釋原因。', r'Driving courses teach drivers to turn their heads before changing lanes instead of relying only on the mirror. Explain why in terms of the field of view.',
       r'倒後鏡的可見範圍只限於由 E′ 經鏡兩邊的直線之間，範圍以外（例如車旁的位置）的車輛不會在鏡中出現，形成盲點 \quad 1',
       r'The field of view is limited to the region between the lines from E′ through the edges of the mirror; vehicles outside it (e.g. just beside the car) do not appear in the mirror, giving a blind spot \quad 1', '1')]))

# V-SQ5 中：走廊監察
w, b, D, v = 0.50, 1.2, 3.6, 1.5
W1 = w * (D + b) / b
t1 = W1 / v
D2 = 6.0
W2 = w * (D2 + b) / b
t2 = W2 / v
Q.append(sq(2,
    r'保安員坐在一條走廊的一邊，眼睛 E 在牆上一塊闊 0.50 m 的平面鏡前 1.2 m，正對鏡的中央。一名途人以 1.5 m s$^{-1}$ 的速率沿一條與鏡平行、離鏡 3.6 m 的直線走過（下圖為俯視圖，不按比例；把途人當作一點）。',
    r'A security guard sits at one side of a corridor with his eye E 1.2 m in front of a plane mirror 0.50 m wide on a wall, opposite its centre. A passer-by walks at 1.5 m s$^{-1}$ along a straight line parallel to the mirror and 3.6 m from it (the figure is a top view, not to scale; treat the passer-by as a point).',
    [P(2, 3, r'求保安員在鏡中可看見的那段路線的長度。', r'Find the length of the part of the path that the guard can see in the mirror.',
       r'$W=0.50\times\dfrac{3.6+1.2}{1.2}$ \quad 1M\\$=%s$ m \quad 1A' % sf(W1, 2),
       r'$W=0.50\times\dfrac{3.6+1.2}{1.2}$ \quad 1M\\$=%s$ m \quad 1A' % sf(W1, 2), '1M+1A'),
     P(1, 2, r'保安員能在鏡中看見途人多久？', r'For how long can the guard see the passer-by in the mirror?',
       r'$t=\dfrac{%s}{1.5}=%s$ s' % (sf(W1, 2), sf(t1, 3)), r'$t=\dfrac{%s}{1.5}=%s$ s' % (sf(W1, 2), sf(t1, 3)), '1A'),
     P(2, 3, r'若途人改沿離鏡 6.0 m 的直線以相同速率走過，保安員能看見他多久？', r'If the passer-by walks at the same speed along a line 6.0 m from the mirror instead, for how long can the guard see him?',
       r'$W=0.50\times\dfrac{6.0+1.2}{1.2}=%s$ m \quad 1M\\$t=\dfrac{%s}{1.5}=%s$ s \quad 1A' % (sf(W2, 2), sf(W2, 2), sf(t2, 2)),
       r'$W=0.50\times\dfrac{6.0+1.2}{1.2}=%s$ m \quad 1M\\$t=\dfrac{%s}{1.5}=%s$ s \quad 1A' % (sf(W2, 2), sf(W2, 2), sf(t2, 2)), '1M+1A'),
     P(1, 2, r'解釋為何路線離鏡越遠，保安員看見途人的時間越長。', r'Explain why the farther the path is from the mirror, the longer the guard can see the passer-by.',
       r'可見範圍是由 E′ 經鏡兩邊向外張開的區域，離鏡越遠，兩條邊界線相距越闊，途人走過的距離越長 \quad 1',
       r'The field of view is the region opening out from E′ through the two edges; the farther from the mirror, the wider apart the boundaries, so the passer-by walks a longer distance within it \quad 1', '1')],
    **two(lambda L: topfig(L, '0.50 m', '1.2 m', '3.6 m', '途人的路線', 'path of passer-by', dash_line=True))))

# V-SQ6 中：在鏡中看見身後的大廈
Eh, b, bot, top, D = 1.6, 1.2, 1.3, 2.1, 18.0
hmax = top + (top - Eh) / b * D
slope_low = (Eh - bot) / b
xg = bot / slope_low
assert abs(hmax - 9.6) < 1e-9 and abs(xg - 5.2) < 1e-9


def f_vsq6(L):
    t = {'zh': ('大廈', '牆', '地面'), 'en': ('building', 'wall', 'ground')}[L]
    b_ = r'\draw[line width=0.8pt] (-0.6,0) -- (8.6,0);' + node(4.5, 0, t[2], 'below')
    b_ += r'\draw[gray] (0,0) -- (0,2.9);' + node(0, 2.9, t[1], 'above')
    b_ += mirror(0, bot, 0, top, side=1, step=0.15, h=0.15)
    b_ += person(1.2, 1.72, Eh, face=-1)
    b_ += r'\draw (7.0,0) rectangle (8.2,4.6);' + node(7.6, 4.6, t[0], 'above')
    for yy in (0.8, 1.6, 2.4, 3.2, 4.0):
        b_ += r'\draw[gray] (7.2,%.2f) rectangle (7.5,%.2f) (7.7,%.2f) rectangle (8.0,%.2f);' % (yy - 0.45, yy - 0.15, yy - 0.45, yy - 0.15)
    b_ += dim(-0.35, 0, -0.35, bot, '1.3 m', pos='midway,left')
    b_ += dim(-0.35, bot, -0.35, top, '0.8 m', pos='midway,left')
    b_ += dim(0, -0.75, 1.2, -0.75, '1.2 m', pos='midway,below')
    b_ += r'\draw[gray,dashed] (1.2,0) -- (1.2,-0.9) (7.0,0) -- (7.0,-1.6) (0,0) -- (0,-1.6);' + dim(0, -1.45, 7.0, -1.45, '18.0 m', pos='midway,below')
    return pic(b_, 0.75)


Q.append(sq(2,
    r'一名學生站在牆上一塊豎直平面鏡前 1.2 m，眼睛離地 1.6 m。鏡的下端離地 1.3 m，鏡長 0.8 m。學生身後有一幢大廈，離鏡 18.0 m（下圖，不按比例）。',
    r'A student stands 1.2 m in front of a vertical plane mirror on a wall, with his eye 1.6 m above the ground. The lower edge of the mirror is 1.3 m above the ground and the mirror is 0.8 m long. Behind the student is a building 18.0 m from the mirror (figure not to scale).',
    [P(1, 1, r'描述眼睛的像 E′ 的位置。', r'Describe the position of the image E′ of the eye.',
       r'鏡後 1.2 m，離地 1.6 m', r'1.2 m behind the mirror, 1.6 m above the ground', '1A'),
     P(2, 3, r'他在鏡中最高能看見大廈離地多高的部分？', r'What is the greatest height on the building that he can see in the mirror?',
       r'由 E′ 經鏡上端（2.1 m）的直線，每向前 1.2 m 升高 0.5 m \quad 1M\\高度 $=2.1+\dfrac{0.5}{1.2}\times18.0=%s$ m \quad 1A' % sf(hmax, 2),
       r'The line from E′ through the upper edge (2.1 m) rises 0.5 m for every 1.2 m \quad 1M\\Height $=2.1+\dfrac{0.5}{1.2}\times18.0=%s$ m \quad 1A' % sf(hmax, 2), '1M+1A'),
     P(2, 3, r'他能否在鏡中看見大廈的底部？試加以解釋。', r'Can he see the base of the building in the mirror? Explain.',
       r'由 E′ 經鏡下端的直線每向前 1.2 m 降低 0.3 m，在離鏡 $\dfrac{1.3}{0.25}=%s$ m 處到達地面 \quad 1M\\%s m 小於 18.0 m，該線在大廈前已到達地面，所以大廈底部在可見範圍內，能看見 \quad 1A' % (sf(xg, 2), sf(xg, 2)),
       r'The line from E′ through the lower edge falls 0.3 m for every 1.2 m and reaches the ground $\dfrac{1.3}{0.25}=%s$ m from the mirror \quad 1M\\As %s m is less than 18.0 m, the line reaches the ground before the building, so the base is within the field of view and can be seen \quad 1A' % (sf(xg, 2), sf(xg, 2)), '1M+1A')],
    **two(f_vsq6)))

# V-SQ7 中：鏡要加長多少才看見 P
E = (-2, 2); m1, m2 = (0, 3), (0, 5); Pp = (-6, 4)
assert not vis(E, m1, m2, Pp)
X = refl_pt(Pp, E, m1, m2)
assert abs(X[1] - 2.5) < 1e-9


def f_vsq7(L):
    b_ = grid(-7, 0, 3, 8) + mirror(0, 3, 0, 5, side=-1)
    b_ += r'\draw[gray,dashed] (0,0) -- (0,3) (0,5) -- (0,8);'
    b_ += eye(-2, 2, math.degrees(math.atan2(2, 2)), 'E')
    b_ += dot(-6, 4, 'P', 'above')
    return pic(b_, 0.5)


Q.append(sq(2,
    r'下圖為繪於方格上的俯視圖，每格代表 10 cm。一塊平面鏡掛在牆上（虛線表示牆），眼睛在 E，P 是一件物體。',
    r'The figure is a top view drawn on a grid in which each square represents 10 cm. A plane mirror hangs on a wall (the dashed line shows the wall); an eye is at E and P is an object.',
    [P(2, 2, r'標出眼睛的像 E′，並畫出眼睛在鏡中的可見範圍。', r'Mark the image E′ of the eye and draw the field of view of the eye in the mirror.',
       r'E′ 在鏡後 2 格，與 E 同一水平格線 \quad 1\\由 E′ 經鏡的兩端畫直線，兩線之間（鏡前）為可見範圍 \quad 1',
       r'E′ is 2 squares behind the mirror, on the same horizontal grid line as E \quad 1\\Lines from E′ through the two ends of the mirror; the region between them in front of the mirror is the field of view \quad 1', '1+1'),
     P(1, 2, r'證明眼睛不能在鏡中看見 P。', r'Show that the eye cannot see P in the mirror.',
       r'E′ 與 P 的連線與牆交於 E 的水平格線上方 0.5 格，低於鏡的下端（上方 1 格），所以 P 在可見範圍以外 \quad 1',
       r'The line joining E′ and P meets the wall 0.5 square above the grid line of E, below the lower end of the mirror (1 square above), so P is outside the field of view \quad 1', '1'),
     P(2, 2, r'要令眼睛能在鏡中看見 P，鏡的哪一端最少要加長多少？', r'For the eye to see P in the mirror, which end of the mirror must be extended, and by at least how much?',
       r'下端 \quad 1\\最少加長 0.5 格 = 5 cm（加長至 E′P 與牆的交點） \quad 1',
       r'The lower end \quad 1\\By at least 0.5 square = 5 cm (down to where E′P meets the wall) \quad 1', '1+1')],
    fig=f_vsq7('zh')))

# V-SQ8 中：全身鏡被部分遮蓋
H, Eh, bot, Lm = 1.70, 1.58, 0.78, 0.85
top = bot + Lm
low, high = 2 * bot - Eh, 2 * top - Eh
mid = bot + Lm / 2
low2 = 2 * mid - Eh
assert low < 0 and abs(high - 1.68) < 1e-9 and abs(low2 - 0.83) < 1e-9


def f_vsq8(L):
    t = {'zh': ('牆', '地面'), 'en': ('wall', 'floor')}[L]
    b_ = r'\draw[line width=0.8pt] (-0.5,0) -- (3.4,0);' + node(3.4, 0, t[1], 'right')
    b_ += r'\draw[gray] (3.0,0) -- (3.0,2.2);' + node(3.0, 2.2, t[0], 'above')
    b_ += mirror(3.0, bot, 3.0, top, side=-1, step=0.12, h=0.12)
    b_ += person(1.2, H, Eh, face=1)
    b_ += dim(3.6, 0, 3.6, bot, '0.78 m', pos='midway,right')
    b_ += dim(3.6, bot, 3.6, top, '0.85 m', pos='midway,right')
    b_ += dim(0.2, 0, 0.2, H, '1.70 m', pos='midway,left')
    b_ += r'\draw[gray,dashed] (%.2f,%.2f) -- (2.2,%.2f);' % (1.27, Eh, Eh) + node(2.2, Eh, '1.58 m', 'right', 'font=\\footnotesize')
    return pic(b_, 1.5)


Q.append(sq(2,
    r'一名男子高 1.70 m，眼睛離地 1.58 m，面向牆上一塊長 0.85 m 的豎直平面鏡，鏡的下端離地 0.78 m（下圖，不按比例）。',
    r'A man 1.70 m tall, with his eyes 1.58 m above the floor, faces a vertical plane mirror 0.85 m long on a wall. The lower edge of the mirror is 0.78 m above the floor (figure not to scale).',
    [P(2, 3, r'證明他能看見自己的腳，但看不見頭頂。他看不見頭頂多長的一段？', r'Show that he can see his feet but not the top of his head. How much of the top of his body can he not see?',
       r'看見腳所需的下端高度 $=\dfrac{1.58}{2}=0.79$ m，鏡下端 0.78 m 低於此，看見腳 \quad 1\\上端 $0.78+0.85=1.63$ m，看見的最高點 $=2(1.63)-1.58=%s$ m，看不見頭頂 $1.70-%s=%s$ m \quad 1' % (sf(high, 3), sf(high, 3), sf(H - high, 1)),
       r'To see the feet the lower edge must be at most $\dfrac{1.58}{2}=0.79$ m; it is at 0.78 m, so the feet are seen \quad 1\\Upper edge $0.78+0.85=1.63$ m; highest point seen $=2(1.63)-1.58=%s$ m, so the top $1.70-%s=%s$ m is not seen \quad 1' % (sf(high, 3), sf(high, 3), sf(H - high, 1)), '1+1'),
     P(2, 3, r'有人用一張紙遮住鏡的下半部。現在他能看見自己身體由離地多高至多高的部分？', r'Someone covers the lower half of the mirror with a sheet of paper. Between what heights above the floor is the part of his body he can now see?',
       r'鏡露出的部分由 %s m 至 1.63 m \quad 1M\\看見 $2(%s)-1.58=%s$ m 至 %s m \quad 1A' % (sf(mid, 4), sf(mid, 4), sf(low2, 2), sf(high, 3)),
       r'The uncovered part runs from %s m to 1.63 m \quad 1M\\He sees from $2(%s)-1.58=%s$ m to %s m \quad 1A' % (sf(mid, 4), sf(mid, 4), sf(low2, 2), sf(high, 3)), '1M+1A'),
     P(1, 2, r'他向後退能否看見更多的身體？解釋你的答案。', r'Can he see more of his body by moving backwards? Explain your answer.',
       r'不能。鏡上某點反射進入眼睛的光線，來自與該點高度差為眼睛與該點高度差的身體部位，與人和鏡的距離無關 \quad 1',
       r'No. The part of the body seen via a point on the mirror is fixed by heights alone (the mirror point is midway in height between eye and body point), independent of his distance from the mirror \quad 1', '1')],
    **two(f_vsq8)))

# V-SQ9 難：逆向求可看見鏡中掛鐘的最大距離
Oh, Ox, Eh, top = 2.0, 0.5, 1.5, 1.8
b0 = 1.2
yref = lambda bb: Oh - (Oh - Eh) * Ox / (Ox + bb)
y0 = yref(b0)
bmax = (Oh - Eh) * Ox / (Oh - top) - Ox
assert y0 > top and abs(bmax - 0.75) < 1e-9


def f_vsq9(L):
    t = {'zh': ('牆', '地面', '掛鐘 O'), 'en': ('wall', 'floor', 'clock O')}[L]
    u = 1.6
    b_ = r'\draw[line width=0.8pt] (-0.4,0) -- (3.4,0);' + node(3.4, 0, t[1], 'right')
    b_ += r'\draw[gray] (0,0) -- (0,4.0);' + node(0, 4.0, t[0], 'above')
    b_ += mirror(0, u * 1.0, 0, u * top, side=1, step=0.2, h=0.15)
    b_ += r'\draw (%.2f,%.2f) circle (0.13);' % (u * Ox, u * Oh) + node(u * Ox + 0.1, u * Oh, t[2], 'right', 'inner sep=3pt')
    b_ += person(u * b0, 2.6, u * Eh, face=-1)
    b_ += dim(-0.35, 0, -0.35, u * top, '1.8 m', pos='midway,left')
    b_ += r'\draw[gray,dashed] (0,%.2f) -- (-1.85,%.2f);' % (u * Oh, u * Oh) + dim(-1.75, 0, -1.75, u * Oh, '2.0 m', pos='midway,left')
    return pic(b_, 1.0)


Q.append(sq(3,
    r'一個掛鐘 O 掛在離地 2.0 m 的高度，在牆上一塊豎直平面鏡前 0.5 m（鏡的上端離地 1.8 m）。一名學生的眼睛離地 1.5 m，站在鏡前 1.2 m（下圖，不按比例）。',
    r'A clock O hangs 2.0 m above the floor, 0.5 m in front of a vertical plane mirror on a wall (the upper edge of the mirror is 1.8 m above the floor). A student’s eye is 1.5 m above the floor and she stands 1.2 m in front of the mirror (figure not to scale).',
    [P(1, 1, r'描述掛鐘的像的位置。', r'Describe the position of the image of the clock.',
       r'鏡後 0.5 m，離地 2.0 m', r'0.5 m behind the mirror, 2.0 m above the floor', '1A'),
     P(2, 3, r'證明她在這位置不能在鏡中看見掛鐘。', r'Show that she cannot see the clock in the mirror from this position.',
       r'由像到眼睛的直線，到達鏡面時已走過水平距離的 $\dfrac{0.5}{0.5+1.2}$ \quad 1M\\反射點高度 $=2.0-0.5\times\dfrac{0.5}{1.7}=%s$ m，高於鏡的上端 1.8 m，所以看不見 \quad 1A' % sf(y0, 3),
       r'Along the line from the image to the eye, the mirror is reached after $\dfrac{0.5}{0.5+1.2}$ of the horizontal distance \quad 1M\\Height of reflection point $=2.0-0.5\times\dfrac{0.5}{1.7}=%s$ m, above the upper edge 1.8 m, so she cannot see it \quad 1A' % sf(y0, 3), '1M+1A'),
     P(2, 3, r'她沿與鏡垂直的方向移動（眼睛高度不變）。求她離鏡的最大距離，使她剛好能在鏡中看見掛鐘。', r'She moves perpendicular to the mirror (eye height unchanged). Find her greatest distance from the mirror at which she can just see the clock in the mirror.',
       r'反射點剛好在 1.8 m：$2.0-0.5\times\dfrac{0.5}{0.5+b}=1.8$ \quad 1M\\$b=%s$ m \quad 1A' % sf(bmax, 2),
       r'Point of reflection just at 1.8 m: $2.0-0.5\times\dfrac{0.5}{0.5+b}=1.8$ \quad 1M\\$b=%s$ m \quad 1A' % sf(bmax, 2), '1M+1A'),
     P(1, 2, r'若她留在鏡前 1.2 m，鏡的上端最少要升高至離地多高，她才能看見掛鐘？', r'If she stays 1.2 m in front of the mirror, to what height must the upper edge of the mirror at least be raised for her to see the clock?',
       r'至 (b) 的反射點高度，即約 %s m' % sf(y0, 3), r'To the height of the point of reflection in (b), about %s m' % sf(y0, 3), '1A')],
    **two(f_vsq9)))

# V-SQ10 難：設計監察用的最短鏡，再改變保安員位置
G, Aa, Bb = (0, 2), (-3, 4), (9, 4)
Gp = (0, -2)
xa = Aa[0] * (G[1]) / (G[1] + Aa[1])
xb = Bb[0] * (G[1]) / (G[1] + Bb[1])
assert abs(xa + 1) < 1e-9 and abs(xb - 3) < 1e-9
g2 = 3
xa2, xb2 = Aa[0] * g2 / (g2 + 4), Bb[0] * g2 / (g2 + 4)
w2 = (xb2 - xa2) * 0.5


def f_vsq10(L):
    t = {'zh': ('牆', '貨架'), 'en': ('wall', 'shelf')}[L]
    b_ = grid(-4, 0, 10, 5)
    b_ += r'\draw[line width=0.8pt,dashed] (-4,0) -- (10,0);' + node(10, 0, t[0], 'right')
    b_ += r'\draw[line width=3pt,gray!60] (-3,4) -- (9,4);' + dot(-3, 4, 'A', 'above') + dot(9, 4, 'B', 'above') + node(3, 4, t[1], 'above', 'inner sep=4pt')
    b_ += eye(0, 2, -90, 'G')
    return pic(b_, 0.45)


Q.append(sq(3,
    r'下圖為一間商店繪於方格上的俯視圖，每格代表 0.5 m。保安員的眼睛在 G，他背向貨架 AB，想透過掛在牆上（虛線）的一塊平面鏡監察整個貨架 AB。',
    r'The figure is a top view of a shop drawn on a grid in which each square represents 0.5 m. A security guard’s eye is at G. With his back to the shelf AB, he wants to watch the whole shelf AB through a plane mirror hung on the wall (dashed line).',
    [P(1, 1, r'在圖上標出 G 的像 G′。', r'Mark the image G′ of G on the figure.',
       r'G′ 在牆後 2 格、G 的正下方', r'G′ is 2 squares behind the wall, directly opposite G', '1A'),
     P(2, 3, r'找出最短的鏡兩端在牆上的位置（以 G 正對牆之點 C 為參考）。', r'Find the positions on the wall of the two ends of the shortest mirror (with reference to the point C on the wall directly opposite G).',
       r'連接 G′A 及 G′B，與牆的交點即為鏡的兩端 \quad 1\\G′A 交牆於 C 左方 $3\times\dfrac{2}{6}=1$ 格；G′B 交牆於 C 右方 $9\times\dfrac{2}{6}=3$ 格 \quad 1',
       r'Join G′A and G′B; where they meet the wall are the ends of the mirror \quad 1\\G′A meets the wall $3\times\dfrac{2}{6}=1$ square left of C; G′B meets it $9\times\dfrac{2}{6}=3$ squares right of C \quad 1', '1+1'),
     P(1, 1, r'這塊鏡最短要多闊？', r'What is the minimum width of this mirror?',
       r'4 格 = 2.0 m', r'4 squares = 2.0 m', '1A'),
     P(2, 3, r'保安員改坐在離牆 1.5 m 之處（仍正對 C，貨架位置不變）。所需的最短鏡闊變為多少？', r'The guard moves to sit 1.5 m from the wall (still opposite C; the shelf does not move). What does the minimum width of the mirror become?',
       r'G′ 在牆後 3 格；鏡兩端在 C 左方 $3\times\dfrac{3}{7}$ 格及右方 $9\times\dfrac{3}{7}$ 格 \quad 1M\\鏡闊 $=12\times\dfrac{3}{7}$ 格 $=%s$ 格 $=%s$ m \quad 1A' % (sf(xb2 - xa2, 3), sf(w2, 3)),
       r'G′ is 3 squares behind the wall; the ends are $3\times\dfrac{3}{7}$ squares left and $9\times\dfrac{3}{7}$ squares right of C \quad 1M\\Width $=12\times\dfrac{3}{7}$ squares $=%s$ squares $=%s$ m \quad 1A' % (sf(xb2 - xa2, 3), sf(w2, 3)), '1M+1A')],
    **two(f_vsq10)))

# ---------- S ----------
H, Eh = 1.84, 1.72
Q.append(s(1, 2, 3,
    r'一名籃球員高 1.84 m，眼睛離地 1.72 m。他要在一塊豎直平面鏡中剛好看見自己的全身。求鏡的最短長度，以及鏡的下端離地的高度。',
    r'A basketball player is 1.84 m tall and his eyes are 1.72 m above the floor. He wants to just see his whole body in a vertical plane mirror. Find the minimum length of the mirror and the height of its lower edge above the floor.',
    r'最短長度 $=\dfrac{1.84}{2}=%s$ m \quad 1A\\下端高度 $=\dfrac{1.72}{2}=%s$ m \quad 1A' % (sf(H / 2, 2), sf(Eh / 2, 2)),
    r'Minimum length $=\dfrac{1.84}{2}=%s$ m \quad 1A\\Height of lower edge $=\dfrac{1.72}{2}=%s$ m \quad 1A' % (sf(H / 2, 2), sf(Eh / 2, 2))))

w, b, D = 0.25, 0.40, 2.4
W = w * (D + b) / b
Q.append(s(1, 2, 3,
    r'一塊闊 0.25 m 的平面鏡掛在牆上。眼睛在鏡前 0.40 m，正對鏡的中央。眼睛身後有一面與鏡平行、離鏡 2.4 m 的牆。眼睛能在鏡中看見身後的牆多闊的部分？',
    r'A plane mirror 0.25 m wide hangs on a wall. An eye is 0.40 m in front of the mirror, opposite its centre. Behind the eye is a wall parallel to the mirror and 2.4 m from it. How wide a part of this wall can the eye see in the mirror?',
    r'$W=0.25\times\dfrac{2.4+0.40}{0.40}$ \quad 1M\\$=%s$ m \quad 1A' % sf(W, 3),
    r'$W=0.25\times\dfrac{2.4+0.40}{0.40}$ \quad 1M\\$=%s$ m \quad 1A' % sf(W, 3)))

face, Eh2 = 0.22, 1.50
Q.append(s(1, 2, 3,
    r'一名學生的臉由下巴至額頭長 0.22 m。他要在一塊豎直平面鏡中看見整張臉，鏡最少要多高？若他站得離鏡遠一倍，答案有沒有改變？',
    r'A student’s face is 0.22 m long from chin to forehead. What is the minimum height of a vertical plane mirror in which he can see his whole face? Does the answer change if he stands twice as far from the mirror?',
    r'$\dfrac{0.22}{2}=%s$ m \quad 1A\\沒有改變（反射點永遠在眼睛與下巴、眼睛與額頭的中點高度） \quad 1A' % sf(face / 2, 2),
    r'$\dfrac{0.22}{2}=%s$ m \quad 1A\\No change (the reflection points are always midway in height between the eye and the chin, and the eye and the forehead) \quad 1A' % sf(face / 2, 2)))

Wd, c, b = 2.4, 3.0, 0.8
w = Wd * b / (b + c + b)
Q.append(s(2, 2, 3,
    r'一名學生的眼睛在牆上一塊平面鏡前 0.8 m，正對鏡的中央。他身後 3.0 m 有一個闊 2.4 m 的門口，門口與鏡平行，中央正對鏡的中央。要在鏡中看見整個門口，鏡最少要多闊？',
    r'A student’s eye is 0.8 m in front of a plane mirror on a wall, opposite its centre. 3.0 m behind him is a doorway 2.4 m wide, parallel to the mirror, with its centre opposite the centre of the mirror. What is the minimum width of the mirror for him to see the whole doorway in it?',
    r'門口離鏡 $0.8+3.0=3.8$ m，離 E′ $3.8+0.8=4.6$ m \quad 1M\\$w=2.4\times\dfrac{0.8}{4.6}=%s$ m \quad 1A' % sf(w, 3),
    r'The doorway is $0.8+3.0=3.8$ m from the mirror and $3.8+0.8=4.6$ m from E′ \quad 1M\\$w=2.4\times\dfrac{0.8}{4.6}=%s$ m \quad 1A' % sf(w, 3)))

w, b, D, v = 0.12, 0.60, 12.0, 3.0
W = w * (D + b) / b
t = W / v
Q.append(s(2, 3, 4,
    r'一名單車手停在路旁，從車把上一塊闊 0.12 m 的平面鏡觀看後方。他的眼睛在鏡前 0.60 m，正對鏡的中央。一名跑手以 3.0 m s$^{-1}$ 的速率沿一條與鏡平行、離鏡 12.0 m 的直線跑過。單車手能在鏡中看見跑手多久？',
    r'A cyclist stops at the roadside and looks behind through a plane mirror 0.12 m wide on the handlebar. His eye is 0.60 m in front of the mirror, opposite its centre. A runner runs at 3.0 m s$^{-1}$ along a straight line parallel to the mirror and 12.0 m from it. For how long can the cyclist see the runner in the mirror?',
    r'$W=0.12\times\dfrac{12.0+0.60}{0.60}$ \quad 1M\\$=%s$ m \quad 1A\\$t=\dfrac{%s}{3.0}=%s$ s \quad 1A' % (sf(W, 3), sf(W, 3), sf(t, 2)),
    r'$W=0.12\times\dfrac{12.0+0.60}{0.60}$ \quad 1M\\$=%s$ m \quad 1A\\$t=\dfrac{%s}{3.0}=%s$ s \quad 1A' % (sf(W, 3), sf(W, 3), sf(t, 2))))

top, Eh, b, D = 1.9, 1.6, 1.0, 4.0
hmax = top + (top - Eh) / b * D
assert abs(hmax - 3.1) < 1e-9
Q.append(s(2, 2, 3,
    r'一塊平面鏡掛在牆上，上端離地 1.9 m。一名學生站在鏡前 1.0 m，眼睛離地 1.6 m。他身後有一面與鏡平行、離鏡 4.0 m 的牆。他在鏡中最高能看見身後的牆離地多高的部分？',
    r'A plane mirror hangs on a wall with its upper edge 1.9 m above the floor. A student stands 1.0 m in front of the mirror with his eye 1.6 m above the floor. Behind him is a wall parallel to the mirror and 4.0 m from it. What is the greatest height on that wall he can see in the mirror?',
    r'由 E′ 經鏡上端的直線每向前 1.0 m 升高 0.3 m \quad 1M\\高度 $=1.9+0.3\times4.0=%s$ m \quad 1A' % sf(hmax, 2),
    r'The line from E′ through the upper edge rises 0.3 m per 1.0 m \quad 1M\\Height $=1.9+0.3\times4.0=%s$ m \quad 1A' % sf(hmax, 2)))

bot, Eh = 0.90, 1.50
low = 2 * bot - Eh
Q.append(s(2, 2, 3,
    r'一名女生的眼睛離地 1.50 m，面向一塊下端離地 0.90 m 的豎直平面鏡。她在鏡中能看見自己身體的最低點離地多高？她能否看見自己的鞋？',
    r'A girl’s eyes are 1.50 m above the floor and she faces a vertical plane mirror whose lower edge is 0.90 m above the floor. What is the height above the floor of the lowest point of her body that she can see in the mirror? Can she see her shoes?',
    r'下端是最低可見點與眼睛的中點：$h=2(0.90)-1.50=%s$ m \quad 1A\\看不見鞋（只看見離地 %s m 以上的部分） \quad 1A' % (sf(low, 2), sf(low, 2)),
    r'The lower edge is midway in height between the lowest visible point and the eye: $h=2(0.90)-1.50=%s$ m \quad 1A\\She cannot see her shoes (only the part above %s m) \quad 1A' % (sf(low, 2), sf(low, 2))))


# =====================================================================
# 課題三：轉鏡與兩鏡（rot）
# =====================================================================
T = 'rot'

# ---------- MC ----------
Q.append(mc(1,
    r'入射光線不變，一塊平面鏡轉動後，反射光線轉動了 $34^\circ$。平面鏡轉動了多少？',
    r'With the incident ray unchanged, a plane mirror is rotated and the reflected ray turns through $34^\circ$. Through what angle was the mirror rotated?',
    r'$17^\circ$', [r'$8.5^\circ$', r'$34^\circ$', r'$68^\circ$'],
    r'鏡轉 $\theta$，法線亦轉 $\theta$，入射角及反射角各改變 $\theta$，反射光線共轉 $2\theta$：$2\theta=34^\circ$，$\theta=17^\circ$。$68^\circ$ 是誤把 $34^\circ$ 再乘 2；$34^\circ$ 誤以為兩者相同；$8.5^\circ$ 除了兩次 2。',
    r'When the mirror turns through $\theta$, the normal also turns through $\theta$ and the angles of incidence and reflection each change by $\theta$, so the reflected ray turns through $2\theta$: $2\theta=34^\circ$, $\theta=17^\circ$. $68^\circ$ wrongly multiplies by 2; $34^\circ$ assumes equal angles; $8.5^\circ$ divides by 2 twice.'))

Q.append(mc(1,
    r'一塊平面鏡固定不動。一條光線起初以入射角 $40^\circ$ 射到鏡上。把入射光線繞入射點轉動，使入射角變為 $25^\circ$。現在入射光線與反射光線之間的角是多少？',
    r'A plane mirror is fixed. A ray initially strikes it at an angle of incidence of $40^\circ$. The incident ray is turned about the point of incidence so that the angle of incidence becomes $25^\circ$. What is the angle between the incident ray and the reflected ray now?',
    r'$50^\circ$', [r'$25^\circ$', r'$65^\circ$', r'$130^\circ$'],
    r'入射光線與反射光線之間的角 $=2i=2\times25^\circ=50^\circ$。$25^\circ$ 只是入射角；$65^\circ$ 是光線與鏡面的夾角；$130^\circ$ 是 $180^\circ-50^\circ$。',
    r'The angle between the incident and reflected rays $=2i=2\times25^\circ=50^\circ$. $25^\circ$ is only the angle of incidence; $65^\circ$ is the angle between the ray and the mirror surface; $130^\circ$ is $180^\circ-50^\circ$.'))

Q.append(mc(1,
    r'一個物體放在兩塊互成角度的平面鏡之間。若把兩鏡的夾角慢慢減小，觀察者看見物體的像的數目會怎樣？',
    r'An object is placed between two plane mirrors inclined at an angle to each other. If the angle between the mirrors is gradually reduced, what happens to the number of images of the object seen by an observer?',
    ('增加', 'It increases.'), [('減少', 'It decreases.'), ('不變', 'It remains unchanged.'), ('先增加後減少', 'It first increases and then decreases.')],
    r'夾角越小，光線在兩鏡之間來回反射的次數越多，每一次反射都可形成新的像，所以像的數目增加；兩鏡平行（夾角為零）時，理論上有無限多個像。',
    r'The smaller the angle, the more times light can be reflected back and forth between the mirrors, and each reflection can form a new image, so the number of images increases; for parallel mirrors (zero angle) there are in theory infinitely many images.'))

Q.append(mc(1,
    r'在一個光槓桿實驗中，一塊小平面鏡把光束反射到遠處的刻度尺上。小平面鏡轉動 $1.0^\circ$ 時，光點在刻度尺上移動了 3.5 cm。若小平面鏡改為轉動 $2.0^\circ$（方向相同，由原來位置起計），光點移動的距離約是多少？（角度很小，光點移動的距離可視為與鏡轉動的角度成正比。）',
    r'In an optical lever experiment, a small plane mirror reflects a beam of light onto a distant scale. When the mirror turns through $1.0^\circ$, the light spot moves 3.5 cm along the scale. If the mirror instead turns through $2.0^\circ$ (same direction, from the original position), roughly how far does the spot move? (The angles are small, so the distance moved can be taken as proportional to the angle turned by the mirror.)',
    '7.0 cm', ['1.8 cm', '3.5 cm', '14 cm'],
    r'光點移動的距離與反射光束轉動的角度（$2\theta$）成正比，因而亦與鏡轉動的角度成正比：$3.5\times\dfrac{2.0}{1.0}=7.0$ cm。14 cm 是誤以為還要再乘 2；3.5 cm 誤以為不變；1.8 cm 是除以 2。',
    r'The distance moved is proportional to the angle turned by the reflected beam ($2\theta$) and hence to the angle turned by the mirror: $3.5\times\dfrac{2.0}{1.0}=7.0$ cm. 14 cm wrongly doubles again; 3.5 cm assumes no change; 1.8 cm halves it.'))

Q.append(mc(1,
    r'入射光線不變，一塊平面鏡以每秒 $45^\circ$ 的速率勻速轉動（轉軸在鏡面上，與入射面垂直）。反射光線轉動的速率是多少？',
    r'With the incident ray unchanged, a plane mirror rotates steadily at $45^\circ$ per second (axis on the mirror surface, perpendicular to the plane of incidence). At what rate does the reflected ray turn?',
    (r'每秒 $90^\circ$', r'$90^\circ$ per second'),
    [(r'每秒 $22.5^\circ$', r'$22.5^\circ$ per second'), (r'每秒 $45^\circ$', r'$45^\circ$ per second'), (r'每秒 $180^\circ$', r'$180^\circ$ per second')],
    r'在任何一段時間內，反射光線轉動的角度都是鏡轉動角度的 2 倍，所以速率為每秒 $2\times45^\circ=90^\circ$。',
    r'In any time interval the reflected ray turns through twice the angle turned by the mirror, so its rate is $2\times45^\circ=90^\circ$ per second.'))

# R-MC6 中
i0, rot = 62, 24
Q.append(mc(2,
    r'一條光線以入射角 $62^\circ$ 射到一塊平面鏡上。入射光線不變，把平面鏡繞入射點轉動 $24^\circ$，使入射角減小。現在入射光線與反射光線之間的角是多少？',
    r'A ray strikes a plane mirror at an angle of incidence of $62^\circ$. With the incident ray unchanged, the mirror is rotated through $24^\circ$ about the point of incidence so that the angle of incidence decreases. What is the angle between the incident ray and the reflected ray now?',
    deg(2 * (i0 - rot)), [deg(2 * rot), deg(2 * i0), deg(2 * (i0 + rot))],
    r'新入射角 $=62^\circ-24^\circ=38^\circ$，入射光線與反射光線之間的角 $=2\times38^\circ=76^\circ$。$172^\circ$ 是把入射角誤當作增大至 $86^\circ$；$124^\circ$ 是原來的角；$48^\circ$ 只是反射光線轉動的角度。',
    r'New angle of incidence $=62^\circ-24^\circ=38^\circ$, so the angle between the rays $=2\times38^\circ=76^\circ$. $172^\circ$ wrongly takes the angle of incidence as increased to $86^\circ$; $124^\circ$ is the original angle; $48^\circ$ is only the angle turned by the reflected ray.'))

# R-MC7 中：牆上光點
Dw, th = 3.0, 6
x = Dw * tand(2 * th)


def f_rmc7(L):
    t = {'zh': ('牆', '激光'), 'en': ('wall', 'laser')}[L]
    sx, sy = 2.0, -1.6
    din = (-sx / math.hypot(sx, sy), -sy / math.hypot(sx, sy))
    nx, ny = 1 - din[0], 0 - din[1]
    nn = math.hypot(nx, ny); nx, ny = nx / nn, ny / nn
    mx, my = -ny * 0.7, nx * 0.7
    b_ = mirror(-mx, -my, mx, my, side=-1, step=0.2, h=0.15)
    b_ += r'\draw[line width=1.0pt] (6,-1.0) -- (6,3.2);' + node(6, 3.2, t[0], 'above')
    b_ += r'\draw[thick,fill=white] (2.0,-1.95) rectangle (3.9,-1.25);' + node(2.95, -1.6, t[1], '', 'font=\\footnotesize')
    b_ += ray(sx, sy, 0, 0)
    b_ += ray(0, 0, 6, 0)
    b_ += dot(6, 0, 'O', 'right')
    b_ += dim(0, -2.5, 6, -2.5, '3.0 m', pos='midway,below')
    b_ += r'\draw[gray,dashed] (0,-0.75) -- (0,-2.65) (6,-1.0) -- (6,-2.65);'
    return pic(b_, 0.6)


Q.append(mc(2,
    r'下圖中，激光經一塊小平面鏡反射後，垂直射到 3.0 m 外的牆上的 O 點。入射光束不變，把平面鏡轉動 $6^\circ$。牆上的光點移動了多遠？',
    r'In the figure, a laser beam is reflected by a small plane mirror and strikes a wall 3.0 m away perpendicularly at O. With the incident beam unchanged, the mirror is rotated through $6^\circ$. How far does the spot on the wall move?',
    sf(x, 2) + ' m', [sf(Dw * tand(th) / 2, 2) + ' m', sf(Dw * tand(th), 2) + ' m', sf(Dw * tand(4 * th), 2) + ' m'],
    r'反射光束轉 $2\times6^\circ=12^\circ$，光點移動 $=3.0\tan12^\circ=%s$ m。%s m 用了 $\tan6^\circ$（漏了 2 倍）；%s m 再除以 2；%s m 用了 $24^\circ$。' % (sf(x, 2), sf(Dw * tand(th), 2), sf(Dw * tand(th) / 2, 2), sf(Dw * tand(4 * th), 2)),
    r'The reflected beam turns through $2\times6^\circ=12^\circ$, so the spot moves $3.0\tan12^\circ=%s$ m. %s m uses $\tan6^\circ$ (factor 2 omitted); %s m halves that; %s m uses $24^\circ$.' % (sf(x, 2), sf(Dw * tand(th), 2), sf(Dw * tand(th) / 2, 2), sf(Dw * tand(4 * th), 2)),
    **two(f_rmc7)))

# R-MC8 中：60° 兩鏡，入射光線與 M2 平行
c60 = math.cos(math.radians(60)); s60 = math.sin(math.radians(60))
P0 = (6, 3); d0 = (-c60, -s60)
t1 = P0[1] / s60
X1 = (P0[0] + d0[0] * t1, 0)
d1 = (d0[0], -d0[1])
# 與 M2：y = tan60 x
t2 = (math.tan(math.radians(60)) * X1[0] - 0) / (d1[1] - math.tan(math.radians(60)) * d1[0])
X2 = (X1[0] + d1[0] * t2, d1[1] * t2)
ang_final = (2 * 60 - math.degrees(math.atan2(d1[1], d1[0]))) % 360
assert abs(ang_final) < 1e-6 or abs(ang_final - 360) < 1e-6


def f_rmc8(L):
    b_ = mirror(0, 0, 7.5, 0, side=-1) + mirror(0, 0, 4.0, 4.0 * math.tan(math.radians(60)), side=1)
    b_ += node(7.5, 0, 'M$_1$', 'right') + node(4.0, 4.0 * math.tan(math.radians(60)), 'M$_2$', 'above right')
    b_ += arcang(0, 0, 1.0, 0, 60, r'$60^\circ$', lr=1.5)
    b_ += ray(P0[0] + 2.0 * c60, P0[1] + 2.0 * s60, X1[0], 0)
    return pic(b_, 0.55)


Q.append(mc(2,
    r'兩塊平面鏡 M$_1$ 和 M$_2$ 互成 $60^\circ$。一條與 M$_2$ 平行的光線射到 M$_1$ 上，如下圖所示。光線先後被 M$_1$ 和 M$_2$ 各反射一次。最後射出的光線怎樣？',
    r'Two plane mirrors M$_1$ and M$_2$ are inclined at $60^\circ$. A ray parallel to M$_2$ strikes M$_1$ as shown. The ray is reflected once by M$_1$ and then once by M$_2$. What is the final emergent ray like?',
    ('與 M$_1$ 平行', 'parallel to M$_1$'),
    [('與 M$_2$ 平行', 'parallel to M$_2$'), ('與 M$_2$ 垂直', 'perpendicular to M$_2$'), ('沿入射光線的方向反向射出', 'travelling in the direction opposite to the incident ray')],
    r'入射光線與 M$_2$ 平行，所以它與 M$_1$ 成 $60^\circ$；反射後亦與 M$_1$ 成 $60^\circ$。由兩鏡及光線組成的三角形中，兩個角是 $60^\circ$，第三個角（光線與 M$_2$）亦是 $60^\circ$，反射後光線與 M$_2$ 成 $60^\circ$，即與 M$_1$ 平行。（亦可用「兩次反射共轉 $2\times60^\circ=120^\circ$」驗證。）',
    r'The incident ray is parallel to M$_2$, so it makes $60^\circ$ with M$_1$, and so does the reflected ray. In the triangle formed by the two mirrors and the ray, two angles are $60^\circ$, so the third (ray and M$_2$) is also $60^\circ$; after reflection the ray makes $60^\circ$ with M$_2$, i.e. it is parallel to M$_1$. (Check: two reflections turn the ray through $2\times60^\circ=120^\circ$.)',
    fig=f_rmc8('zh')))

# R-MC9 中：定日鏡
Q.append(mc(2,
    r'一塊平面鏡把陽光反射成一束水平光束，射入一條隧道。其後太陽的仰角由 $25^\circ$ 升至 $41^\circ$（太陽在同一方位）。要令反射光束仍然沿原來的水平方向射入隧道，平面鏡要轉動多少？',
    r'A plane mirror reflects sunlight into a horizontal beam that enters a tunnel. Later the angle of elevation of the sun rises from $25^\circ$ to $41^\circ$ (same compass direction). Through what angle must the mirror be rotated so that the reflected beam still enters the tunnel horizontally in the original direction?',
    r'$8^\circ$', [r'$4^\circ$', r'$16^\circ$', r'$32^\circ$'],
    r'入射光線轉了 $41^\circ-25^\circ=16^\circ$。法線要平分入射光線（反方向）與固定的反射光線之間的角，所以法線只需轉 $\dfrac{16^\circ}{2}=8^\circ$，鏡亦轉 $8^\circ$。$16^\circ$ 誤以為鏡要轉得與陽光一樣多；$32^\circ$ 誤用「轉 2 倍」；$4^\circ$ 除了兩次 2。',
    r'The incident ray turns through $41^\circ-25^\circ=16^\circ$. The normal must bisect the angle between the (reversed) incident ray and the fixed reflected ray, so it turns through only $\dfrac{16^\circ}{2}=8^\circ$, and so does the mirror. $16^\circ$ assumes the mirror turns as much as the sunlight; $32^\circ$ misapplies “twice”; $4^\circ$ halves twice.'))

# R-MC10 中：兩鏡夾角 50°
al = 50
Q.append(mc(2,
    r'兩塊平面鏡互成 $50^\circ$。一條光線先後被兩塊鏡各反射一次。最後射出的光線的方向與原來入射光線的方向相差多少？（取小於 $180^\circ$ 的角。）',
    r'Two plane mirrors are inclined at $50^\circ$. A ray is reflected once by each mirror in turn. By how much does the direction of the final ray differ from that of the original incident ray? (Give the angle less than $180^\circ$.)',
    deg(2 * al), [deg(al), deg(180 - 2 * al), deg(180 - al)],
    r'設 M$_1$ 沿水平，M$_2$ 與它成 $\alpha$。經 M$_1$ 反射，方向角 $\phi$ 變為 $-\phi$；再經 M$_2$ 反射變為 $2\alpha-(-\phi)=\phi+2\alpha$。所以方向改變 $2\alpha=100^\circ$，與入射角無關。$80^\circ$ 是 $180^\circ-2\alpha$；$50^\circ$ 和 $130^\circ$ 都沒有考慮兩次反射。',
    r'Let M$_1$ be horizontal and M$_2$ at $\alpha$ to it. Reflection in M$_1$ changes a direction angle $\phi$ to $-\phi$; reflection in M$_2$ then gives $2\alpha-(-\phi)=\phi+2\alpha$. So the direction changes by $2\alpha=100^\circ$, independent of the angle of incidence. $80^\circ$ is $180^\circ-2\alpha$; $50^\circ$ and $130^\circ$ do not account for the two reflections.'))

# R-MC11 中：兩鏡的像（判斷）
Q.append(mc(2,
    r'以下哪些關於兩塊平面鏡所成的像的陳述是正確的？\\(1) 兩鏡的夾角越小，看見的像越多。\\(2) 兩鏡互相平行並相向時，理論上可形成無限多個像。\\(3) 經過越多次反射所成的像，大小越小。',
    r'Which of the following statements about the images formed by two plane mirrors are correct?\\(1) The smaller the angle between the mirrors, the more images are seen.\\(2) When the mirrors are parallel and face each other, infinitely many images can in theory be formed.\\(3) The more reflections an image is formed by, the smaller it is.',
    st('12'), [st('1'), st('2'), st('123')],
    r'夾角越小，光可在兩鏡之間反射更多次，像越多；平行時光可無限次來回反射。平面鏡每次所成的像都與物等大，所以多次反射的像仍與物等大，(3) 錯；它們看來較小只是因為距離較遠，而且每次反射都損失部分光，看來較暗。',
    r'The smaller the angle, the more times light can be reflected between the mirrors, giving more images; with parallel mirrors light can bounce back and forth endlessly. Each plane-mirror image is the same size as its object, so multiply reflected images are still the same size and (3) is wrong; they only look smaller because they are farther away (and dimmer because some light is lost at each reflection).'))

# R-MC12 中：兩平行鏡之間的激光反射次數
d, i, Lm = 0.20, 55, 1.50
step_ = d * tand(i)
n = int(Lm / step_) + 1
assert n == 6


def f_rmc12(L):
    u = 5.0
    b_ = mirror(0, 0, u * Lm, 0, side=-1, step=0.35) + mirror(0, u * d, u * Lm, u * d, side=1, step=0.35)
    ax = -u * d * tand(i)
    b_ += ray(ax * 0.9, u * d * 0.9, 0, 0)
    b_ += r'\draw[dashed] (0,0) -- (0,0.95);' + arcang(0, 0, 0.6, 90, 90 + i, r'$55^\circ$', lr=0.95)
    b_ += dim(u * Lm + 0.35, 0, u * Lm + 0.35, u * d, '0.20 m', pos='midway,right')
    b_ += dim(0, -0.7, u * Lm, -0.7, '1.50 m', pos='midway,below')
    return pic(b_, 0.75)


Q.append(mc(2,
    r'兩塊長 1.50 m 的平面鏡互相平行並相向，相距 0.20 m（下圖，側視）。一束激光以入射角 $55^\circ$ 射到下面一塊鏡的左端。激光在兩鏡之間來回反射，直至由右端射出。激光共被反射多少次？',
    r'Two plane mirrors, each 1.50 m long, are parallel and face each other 0.20 m apart (side view in the figure). A laser beam strikes the left end of the lower mirror at an angle of incidence of $55^\circ$. The beam is reflected back and forth between the mirrors until it leaves at the right end. How many reflections are there in total?',
    str(n), [str(n - 1), str(n + 1), '3'],
    r'每次由一塊鏡到另一塊鏡，光束沿鏡方向前進 $0.20\tan55^\circ=%s$ m。反射點在 0、%s、……m 處，第 $k$ 次反射在 $(k-1)\times%s$ m；$(6-1)\times%s=%s$ m $<1.50$ m，第 7 次會在 %s m（超出鏡長），所以共 6 次。5 次漏計了在左端的第一次反射；3 只計算了下面一塊鏡。' % (sf(step_, 3), sf(step_, 3), sf(step_, 3), sf(step_, 3), sf(5 * step_, 3), sf(6 * step_, 3)),
    r'Between one mirror and the other the beam advances $0.20\tan55^\circ=%s$ m along the mirrors. The $k$-th reflection is at $(k-1)\times%s$ m; $(6-1)\times%s=%s$ m $<1.50$ m, while a 7th would be at %s m (beyond the mirrors), so there are 6. 5 misses the first reflection at the left end; 3 counts only the lower mirror.' % (sf(step_, 3), sf(step_, 3), sf(step_, 3), sf(5 * step_, 3), sf(6 * step_, 3)),
    fig=f_rmc12('zh')))

# R-MC13 中：光槓桿逆向求轉角
Ds, xs = 1.2, 0.030
th = atand(xs / Ds) / 2
Q.append(mc(2,
    r'在一個光槓桿中，一塊小平面鏡把光束反射到 1.2 m 外的刻度尺上，起初光束與刻度尺垂直。平面鏡轉動一個很小的角度後，光點在刻度尺上移動了 3.0 cm。平面鏡轉了多少？',
    r'In an optical lever, a small plane mirror reflects a beam onto a scale 1.2 m away; initially the beam is perpendicular to the scale. After the mirror turns through a small angle, the spot moves 3.0 cm along the scale. Through what angle did the mirror turn?',
    deg(sf(th, 2)), [deg(sf(th / 2, 2)), deg(sf(2 * th, 2)), deg(sf(4 * th, 2))],
    r'反射光束轉了 $\tan^{-1}\dfrac{0.030}{1.2}=%s^\circ$，鏡轉一半：$%s^\circ$。$%s^\circ$ 是光束轉的角度，誤當作鏡的轉角；$%s^\circ$ 及 $%s^\circ$ 分別多乘或多除了 2。' % (sf(2 * th, 2), sf(th, 2), sf(2 * th, 2), sf(4 * th, 2), sf(th / 2, 2)),
    r'The beam turns through $\tan^{-1}\dfrac{0.030}{1.2}=%s^\circ$ and the mirror through half of this: $%s^\circ$. $%s^\circ$ is the angle turned by the beam, wrongly taken as the mirror’s; $%s^\circ$ and $%s^\circ$ multiply or divide by an extra 2.' % (sf(2 * th, 2), sf(th, 2), sf(2 * th, 2), sf(4 * th, 2), sf(th / 2, 2))))

# R-MC14 難：光點由 A 移到 B
Dw, OA, OB = 2.0, 1.0, 3.46
a1, a2 = atand(OA / Dw), atand(OB / Dw)
th = (a2 - a1) / 2


def f_rmc14(L):
    t = {'zh': ('牆', '鏡'), 'en': ('wall', 'mirror')}[L]
    u = 1.3
    b_ = mirror(-0.15, -0.5, 0.15, 0.5, side=1, step=0.15, h=0.15) + node(0, -0.55, t[1], 'below')
    b_ += r'\draw[line width=1.0pt] (%.2f,-0.8) -- (%.2f,%.2f);' % (u * Dw, u * Dw, u * OB + 0.6) + node(u * Dw, u * OB + 0.6, t[0], 'above')
    b_ += r'\draw[dashed] (0,0) -- (%.2f,0);' % (u * Dw) + dot(u * Dw, 0, 'O', 'right')
    b_ += ray(0, 0, u * Dw, u * OA) + dot(u * Dw, u * OA, 'A', 'right')
    b_ += r'\draw[thick,densely dotted] (0,0) -- (%.2f,%.2f);' % (u * Dw, u * OB) + dot(u * Dw, u * OB, 'B', 'right')
    b_ += dim(u * Dw + 0.75, 0, u * Dw + 0.75, u * OA, '1.0 m', pos='midway,right')
    b_ += dim(u * Dw + 1.65, 0, u * Dw + 1.65, u * OB, '3.46 m', pos='midway,right')
    b_ += r'\draw[gray] (%.2f,%.2f) -- (%.2f,%.2f) (%.2f,0) -- (%.2f,0);' % (u * Dw + 0.1, u * OB, u * Dw + 1.8, u * OB, u * Dw + 0.1, u * Dw + 1.8)
    b_ += dim(0, -1.1, u * Dw, -1.1, '2.0 m', pos='midway,below')
    return pic(b_, 0.9)


Q.append(mc(3,
    r'下圖為俯視圖。O 是牆上正對一塊小平面鏡的點，牆與鏡相距 2.0 m。起初反射光束射中牆上的 A 點，OA = 1.0 m。入射光束不變，把平面鏡轉動，使光點移到 B 點，OB = 3.46 m（A 和 B 在 O 的同一側）。平面鏡轉了多少？',
    r'The figure is a top view. O is the point on a wall directly opposite a small plane mirror, 2.0 m from the mirror. Initially the reflected beam hits the wall at A, where OA = 1.0 m. With the incident beam unchanged, the mirror is rotated so that the spot moves to B, where OB = 3.46 m (A and B on the same side of O). Through what angle was the mirror rotated?',
    deg(sf(th, 3)), [deg(sf(th / 2, 2)), deg(sf(a2 / 2, 3)), deg(sf(2 * th, 3))],
    r'反射光束原來與鏡至 O 的連線成 $\tan^{-1}\dfrac{1.0}{2.0}=%s^\circ$，後來成 $\tan^{-1}\dfrac{3.46}{2.0}=%s^\circ$，共轉了 $%s^\circ$；鏡轉一半：$%s^\circ$。$%s^\circ$ 是光束轉的角度；$%s^\circ$ 誤以為光束原來射向 O；$%s^\circ$ 多除了 2。' % (sf(a1, 3), sf(a2, 3), sf(2 * th, 3), sf(th, 3), sf(2 * th, 3), sf(a2 / 2, 3), sf(th / 2, 2)),
    r'The reflected beam initially makes $\tan^{-1}\dfrac{1.0}{2.0}=%s^\circ$ with the line from the mirror to O and finally $\tan^{-1}\dfrac{3.46}{2.0}=%s^\circ$, so it turns through $%s^\circ$; the mirror turns half: $%s^\circ$. $%s^\circ$ is the beam’s rotation; $%s^\circ$ wrongly assumes the beam started at O; $%s^\circ$ halves again.' % (sf(a1, 3), sf(a2, 3), sf(2 * th, 3), sf(th, 3), sf(2 * th, 3), sf(a2 / 2, 3), sf(th / 2, 2)),
    **two(f_rmc14)))

# R-MC15 難：互相垂直的鏡一起轉動
Q.append(mc(3,
    r'兩塊互相垂直的平面鏡牢牢地固定在一起。一條光線射入，先後被兩塊鏡各反射一次後射出。入射光線不變，把兩塊鏡一起繞交線轉動 $10^\circ$（光線仍先後射到兩塊鏡上）。射出的光線的方向怎樣改變？',
    r'Two plane mirrors perpendicular to each other are rigidly fixed together. A ray enters and leaves after one reflection at each mirror. With the incident ray unchanged, the pair of mirrors is rotated together through $10^\circ$ about their line of intersection (the ray still strikes both mirrors in turn). How does the direction of the emergent ray change?',
    ('方向不變', 'Its direction is unchanged.'),
    [(r'轉動 $10^\circ$', r'It turns through $10^\circ$.'), (r'轉動 $20^\circ$', r'It turns through $20^\circ$.'), (r'轉動 $40^\circ$', r'It turns through $40^\circ$.')],
    r'兩鏡夾角為 $\alpha$ 時，光線經兩次反射後方向改變 $2\alpha$，與光線射到第一塊鏡的方向無關；$\alpha=90^\circ$ 時射出光線永遠與入射光線反向平行。兩鏡一起轉動，$\alpha$ 不變，所以射出光線的方向不變（只是位置可能平移）。以為每塊鏡轉 $10^\circ$ 光線各轉 $20^\circ$ 而疊加，是常見錯誤：兩次轉動的效果互相抵消。',
    r'For mirrors at angle $\alpha$, two reflections change the direction by $2\alpha$, whatever the direction in which the ray meets the first mirror; for $\alpha=90^\circ$ the emergent ray is always antiparallel to the incident ray. Rotating the pair together leaves $\alpha$ unchanged, so the emergent direction is unchanged (the ray may only shift sideways). Adding $20^\circ$ for each mirror is a common mistake: the effects of the two reflections cancel.'))

# R-MC16 難：入射光線與鏡同時轉動（方向相反）
Q.append(mc(3,
    r'一條光線射到一塊平面鏡上。把入射光線繞入射點逆時針轉動 $15^\circ$，同時把平面鏡繞入射點順時針轉動 $5^\circ$（光線仍射到鏡的反射面）。反射光線怎樣轉動？',
    r'A ray strikes a plane mirror. The incident ray is turned anticlockwise through $15^\circ$ about the point of incidence and, at the same time, the mirror is turned clockwise through $5^\circ$ about the same point (the ray still strikes the reflecting surface). How does the reflected ray turn?',
    (r'順時針轉動 $25^\circ$', r'clockwise through $25^\circ$'),
    [(r'順時針轉動 $20^\circ$', r'clockwise through $20^\circ$'), (r'逆時針轉動 $5^\circ$', r'anticlockwise through $5^\circ$'), (r'逆時針轉動 $10^\circ$', r'anticlockwise through $10^\circ$')],
    r'只轉鏡：反射光線與鏡同方向轉 2 倍，即順時針轉 $2\times5^\circ=10^\circ$。只轉入射光線（鏡不動）：反射光線向相反方向轉相同角度，即順時針轉 $15^\circ$。兩者合起來：順時針 $10^\circ+15^\circ=25^\circ$。順時針 $20^\circ$ 漏了鏡轉動的 2 倍；逆時針 $5^\circ$ 把入射光線的效果誤當作與入射光線同方向（$10^\circ-15^\circ$）；逆時針 $10^\circ$ 兩項都錯（$5^\circ-15^\circ$）。',
    r'Turning the mirror alone turns the reflected ray in the same sense through twice the angle: clockwise $2\times5^\circ=10^\circ$. Turning the incident ray alone (mirror fixed) turns the reflected ray through the same angle in the opposite sense: clockwise $15^\circ$. Combined: clockwise $10^\circ+15^\circ=25^\circ$. Clockwise $20^\circ$ omits the factor 2 for the mirror; anticlockwise $5^\circ$ wrongly takes the incident-ray effect in the same sense as the incident ray ($10^\circ-15^\circ$); anticlockwise $10^\circ$ makes both mistakes ($5^\circ-15^\circ$).'))

# ---------- SQ ----------
# R-SQ1 易
i0, rt = 35, 12


def f_rsq1(L):
    b_ = mirror(-3, 0, 3, 0, side=-1) + node(3, 0, 'M$_1$', 'right')
    a = math.radians(rt)
    b_ += r'\draw[dashed,line width=1.0pt] (%.3f,%.3f) -- (%.3f,%.3f);' % (-3 * math.cos(a), 3 * math.sin(a), 3 * math.cos(a), -3 * math.sin(a))
    b_ += node(3 * math.cos(a), -3 * math.sin(a), 'M$_2$', 'right')
    b_ += r'\draw[dashed] (0,0) -- (0,2.8);' + node(0, 2.8, 'N', 'above')
    sx, sy = -3.0 * math.sin(math.radians(i0)), 3.0 * math.cos(math.radians(i0))
    b_ += ray(sx, sy, 0, 0) + node(0, 0, 'O', 'below', 'inner sep=4pt')
    b_ += arcang(0, 0, 1.1, 90, 90 + i0, r'$35^\circ$', lr=1.55)
    b_ += arcang(0, 0, 2.3, 180 - rt, 180, r'$12^\circ$', lr=2.8)
    return pic(b_, 0.6)


Q.append(sq(1,
    r'下圖中，一條光線以入射角 $35^\circ$ 射到平面鏡 M$_1$ 上的 O 點，ON 為法線。入射光線不變，把平面鏡繞 O 點轉動 $12^\circ$ 至 M$_2$ 的位置，使入射角增大。',
    r'In the figure, a ray strikes plane mirror M$_1$ at O with an angle of incidence of $35^\circ$; ON is the normal. With the incident ray unchanged, the mirror is rotated through $12^\circ$ about O to position M$_2$ so that the angle of incidence increases.',
    [P(1, 1, r'求新的入射角。', r'Find the new angle of incidence.',
       r'$35^\circ+12^\circ=%s^\circ$（法線亦轉 $12^\circ$）' % (i0 + rt), r'$35^\circ+12^\circ=%s^\circ$ (the normal also turns $12^\circ$)' % (i0 + rt), '1A'),
     P(1, 1, r'求新的入射光線與反射光線之間的角。', r'Find the new angle between the incident and reflected rays.',
       r'$2\times%s^\circ=%s^\circ$' % (i0 + rt, 2 * (i0 + rt)), r'$2\times%s^\circ=%s^\circ$' % (i0 + rt, 2 * (i0 + rt)), '1A'),
     P(2, 2, r'反射光線轉動了多少？說明這結果與平面鏡轉動的角度有何關係。', r'Through what angle has the reflected ray turned? State how this is related to the angle turned by the mirror.',
       r'原來的角 $=70^\circ$，現在 $=%s^\circ$，反射光線轉了 $%s^\circ$ \quad 1A\\等於平面鏡轉角的 2 倍 \quad 1' % (2 * (i0 + rt), 2 * rt),
       r'Originally $70^\circ$, now $%s^\circ$: the reflected ray has turned $%s^\circ$ \quad 1A\\This is twice the angle turned by the mirror \quad 1' % (2 * (i0 + rt), 2 * rt), '1A+1')],
    fig=f_rsq1('zh')))

# R-SQ2 易：光槓桿
th, Ds = 0.5, 2.0
x = Ds * tand(2 * th)
x2 = 4.0 * tand(2 * th)


def f_rsq2(L):
    t = {'zh': ('刻度尺', '小平面鏡', '光源'), 'en': ('scale', 'small mirror', 'light source')}[L]
    sx, sy = 2.4, 1.4
    din = (-sx / math.hypot(sx, sy), -sy / math.hypot(sx, sy))
    nx, ny = 1 - din[0], -din[1]
    nn = math.hypot(nx, ny); nx, ny = nx / nn, ny / nn
    mx, my = -ny * 0.65, nx * 0.65
    b_ = mirror(mx, my, -mx, -my, side=-1, step=0.15, h=0.14) + node(0, -0.7, t[1], 'below')
    b_ += r'\draw[line width=1.2pt] (6,-1.2) -- (6,2.0);' + node(6, 2.0, t[0], 'above')
    for k_ in range(-5, 9):
        b_ += r'\draw (6,%.2f) -- (%.2f,%.2f);' % (k_ * 0.2, 6.12 if k_ % 5 else 6.22, k_ * 0.2)
    b_ += r'\draw[thick,fill=white] (2.4,1.1) rectangle (4.9,1.75);' + node(3.65, 1.425, t[2], '', 'font=\\footnotesize')
    b_ += ray(sx, sy, 0, 0)
    b_ += ray(0, 0, 6, 0)
    b_ += dim(0, -1.6, 6, -1.6, '2.0 m', pos='midway,below')
    b_ += r'\draw[gray,dashed] (0,-0.9) -- (0,-1.75) (6,-1.2) -- (6,-1.75);'
    return pic(b_, 0.75)


Q.append(sq(1,
    r'在一個光槓桿中，一塊小平面鏡把光源的光束反射到 2.0 m 外的豎直刻度尺上，起初反射光束與刻度尺垂直（下圖）。',
    r'In an optical lever, a small plane mirror reflects a beam from a light source onto a vertical scale 2.0 m away; initially the reflected beam is perpendicular to the scale (see the figure).',
    [P(2, 3, r'小平面鏡轉動 $0.5^\circ$。求光點在刻度尺上移動的距離。', r'The small mirror turns through $0.5^\circ$. Find the distance moved by the light spot on the scale.',
       r'反射光束轉 $1.0^\circ$ \quad 1M\\$x=2.0\tan1.0^\circ=%s$ m（%s cm） \quad 1A' % (sf(x, 3), sf(x * 100, 3)),
       r'The reflected beam turns $1.0^\circ$ \quad 1M\\$x=2.0\tan1.0^\circ=%s$ m (%s cm) \quad 1A' % (sf(x, 3), sf(x * 100, 3)), '1M+1A'),
     P(1, 2, r'若把刻度尺移至離鏡 4.0 m，同樣轉動 $0.5^\circ$，光點移動多遠？', r'If the scale is moved to 4.0 m from the mirror, how far does the spot move for the same $0.5^\circ$ rotation?',
       r'$4.0\tan1.0^\circ=%s$ cm' % sf(x2 * 100, 3), r'$4.0\tan1.0^\circ=%s$ cm' % sf(x2 * 100, 3), '1A'),
     P(1, 2, r'解釋為何光槓桿適合用來量度很小的轉動。', r'Explain why an optical lever is suitable for measuring very small rotations.',
       r'反射光束轉動鏡轉角的 2 倍，而且光束長而沒有重量，刻度尺放得越遠，光點移動越大，微小的轉動也能量得 \quad 1',
       r'The beam turns through twice the mirror’s angle, and a long weightless beam with a distant scale magnifies the movement of the spot, so tiny rotations become measurable \quad 1', '1')],
    **two(f_rsq2)))

# R-SQ3 中：定日鏡
el1, el2 = 40, 55
dev1 = el1                 # 入射光線（反方向）與反射光線之間的角
inc1 = dev1 / 2
nrm1 = (180 - el1 + 180) / 2
mang1 = nrm1 - 90
nrm2 = (180 - el2 + 180) / 2
mang2 = nrm2 - 90
assert mang1 == 70 and abs(mang2 - 62.5) < 1e-9


def f_rsq3(L):
    t = {'zh': ('陽光', '窗', '鏡放在 X'), 'en': ('sunlight', 'window', 'mirror at X')}[L]
    b_ = dot(4, 0, 'X', 'below right')
    sx, sy = 4 - 3.6 * math.cos(math.radians(el1)), 3.6 * math.sin(math.radians(el1))
    b_ += ray(sx, sy, 4, 0) + node(sx, sy, t[0], 'above')
    b_ += r'\draw[dashed] (4,0) -- (0.4,0);'
    b_ += r'\draw[line width=1.4pt] (0,-0.6) -- (0,0.6);' + node(0, 0.6, t[1], 'above')
    b_ += arcang(4, 0, 1.0, 180 - el1, 180, r'$40^\circ$', lr=1.45)
    return pic(b_, 0.75)


Q.append(sq(2,
    r'一名學生想在 X 點放一塊平面鏡，把陽光沿水平方向反射到左方的窗。太陽的仰角為 $40^\circ$，陽光由左上方射到 X（下圖）。',
    r'A student wants to place a plane mirror at X to reflect sunlight horizontally to a window on the left. The angle of elevation of the sun is $40^\circ$ and sunlight reaches X from the upper left (see the figure).',
    [P(1, 1, r'入射光線與反射光線之間的角是多少？', r'What is the angle between the incident ray and the reflected ray?',
       r'$40^\circ$', r'$40^\circ$', '1A'),
     P(1, 1, r'求入射角。', r'Find the angle of incidence.',
       r'$\dfrac{40^\circ}{2}=%s^\circ$' % dp(inc1, 0), r'$\dfrac{40^\circ}{2}=%s^\circ$' % dp(inc1, 0), '1A'),
     P(2, 2, r'求平面鏡與水平所成的角。', r'Find the angle between the mirror and the horizontal.',
       r'法線平分 $40^\circ$ 角，與水平成 $20^\circ$（指向左上方） \quad 1M\\鏡面垂直於法線，與水平成 $90^\circ-20^\circ=%s^\circ$ \quad 1A' % dp(mang1, 0),
       r'The normal bisects the $40^\circ$ angle, making $20^\circ$ with the horizontal (pointing to the upper left) \quad 1M\\The mirror is perpendicular to the normal: $90^\circ-20^\circ=%s^\circ$ to the horizontal \quad 1A' % dp(mang1, 0), '1M+1A'),
     P(2, 3, r'數小時後，太陽的仰角變為 $55^\circ$（方位不變）。平面鏡要轉動多少，反射光仍能沿水平方向射到窗？', r'A few hours later the angle of elevation of the sun becomes $55^\circ$ (same direction). Through what angle must the mirror be rotated so that the reflected light still travels horizontally to the window?',
       r'新入射角 $=\dfrac{55^\circ}{2}=27.5^\circ$，鏡與水平成 $90^\circ-27.5^\circ=%s^\circ$ \quad 1M\\鏡要轉 $%s^\circ-%s^\circ=%s^\circ$（即陽光轉動角度的一半） \quad 1A' % (sf(mang2, 3), dp(mang1, 0), sf(mang2, 3), sf(mang1 - mang2, 2)),
       r'New angle of incidence $=\dfrac{55^\circ}{2}=27.5^\circ$; the mirror makes $90^\circ-27.5^\circ=%s^\circ$ with the horizontal \quad 1M\\Rotate by $%s^\circ-%s^\circ=%s^\circ$ (half the change in the sunlight direction) \quad 1A' % (sf(mang2, 3), dp(mang1, 0), sf(mang2, 3), sf(mang1 - mang2, 2)), '1M+1A')],
    **two(f_rsq3)))

# R-SQ4 中：連續轉鏡，光點移動不等
Dw, th = 2.5, 8
x1 = Dw * tand(2 * th)
x2 = Dw * tand(4 * th)


def f_rsq4(L):
    t = {'zh': ('牆', '激光'), 'en': ('wall', 'laser')}[L]
    sx, sy = 2.0, -1.6
    din = (-sx / math.hypot(sx, sy), -sy / math.hypot(sx, sy))
    nx, ny = 1 - din[0], -din[1]
    nn = math.hypot(nx, ny); nx, ny = nx / nn, ny / nn
    mx, my = -ny * 0.7, nx * 0.7
    b_ = mirror(-mx, -my, mx, my, side=-1, step=0.2, h=0.15) + node(-0.3, 0.75, 'M', 'above')
    b_ += r'\draw[line width=1.0pt] (5,-1.0) -- (5,3.4);' + node(5, 3.4, t[0], 'above')
    b_ += r'\draw[thick,fill=white] (2.0,-1.95) rectangle (3.9,-1.25);' + node(2.95, -1.6, t[1], '', 'font=\\footnotesize')
    b_ += ray(sx, sy, 0, 0) + ray(0, 0, 5, 0) + dot(5, 0, 'O', 'right')
    b_ += dim(0, -2.5, 5, -2.5, '2.5 m', pos='midway,below')
    b_ += r'\draw[gray,dashed] (0,-0.75) -- (0,-2.65) (5,-1.0) -- (5,-2.65);'
    return pic(b_, 0.6)


Q.append(sq(2,
    r'下圖中，激光經平面鏡 M 反射後，垂直射到 2.5 m 外牆上的 O 點。入射光束不變。',
    r'In the figure, a laser beam is reflected by plane mirror M and strikes a wall 2.5 m away perpendicularly at O. The incident beam stays unchanged.',
    [P(1, 1, r'把 M 轉動 $8^\circ$。反射光束轉動多少？', r'M is rotated through $8^\circ$. Through what angle does the reflected beam turn?',
       r'$16^\circ$', r'$16^\circ$', '1A'),
     P(2, 2, r'求牆上光點與 O 的距離。', r'Find the distance of the spot on the wall from O.',
       r'$x_1=2.5\tan16^\circ$ \quad 1M\\$=%s$ m \quad 1A' % sf(x1, 3), r'$x_1=2.5\tan16^\circ$ \quad 1M\\$=%s$ m \quad 1A' % sf(x1, 3), '1M+1A'),
     P(2, 3, r'再把 M 向同一方向多轉 $8^\circ$。求光點第二次移動的距離，並解釋為何兩次移動的距離不相等。', r'M is rotated through a further $8^\circ$ in the same direction. Find the distance moved by the spot the second time, and explain why the two distances are not equal.',
       r'$2.5\tan32^\circ-%s=%s-%s=%s$ m \quad 1A\\光點移動距離與 $\tan$ 成正比而非與角度成正比；光束越斜，每轉同一角度，光點在牆上移動越多 \quad 1' % (sf(x1, 3), dp(x2, 3), sf(x1, 3), sf(x2 - x1, 3)),
       r'$2.5\tan32^\circ-%s=%s-%s=%s$ m \quad 1A\\The distance depends on $\tan$ of the angle, not on the angle itself; the more oblique the beam, the farther the spot moves for the same rotation \quad 1' % (sf(x1, 3), dp(x2, 3), sf(x1, 3), sf(x2 - x1, 3)), '1A+1')],
    **two(f_rsq4)))

# R-SQ5 中：60° 兩鏡，逐次計角
al, g1 = 60, 50
i1 = 90 - g1
g2 = 180 - al - g1
i2 = 90 - g2
d_in = 180 + g1
X1 = (4, 0)
dir1 = (math.cos(math.radians(180 - g1)), math.sin(math.radians(180 - g1)))
tt = (math.tan(math.radians(al)) * X1[0]) / (dir1[1] - math.tan(math.radians(al)) * dir1[0])
X2 = (X1[0] + dir1[0] * tt, dir1[1] * tt)
fin = (2 * al - (180 - g1)) % 360
diff_ = (fin - d_in) % 360
diff_ = min(diff_, 360 - diff_)
assert i1 == 40 and i2 == 20 and abs(diff_ - 120) < 1e-9


def f_rsq5(L):
    b_ = mirror(0, 0, 8, 0, side=-1) + mirror(0, 0, 3.6, 3.6 * math.tan(math.radians(al)), side=1)
    b_ += node(8, 0, 'M$_1$', 'right') + node(3.6, 3.6 * math.tan(math.radians(al)), 'M$_2$', 'above right')
    b_ += arcang(0, 0, 0.9, 0, al, r'$60^\circ$', lr=1.35)
    sx, sy = X1[0] + 3.4 * math.cos(math.radians(g1)), 3.4 * math.sin(math.radians(g1))
    b_ += ray(sx, sy, X1[0], 0) + node(X1[0], 0, 'P', 'below', 'inner sep=5pt')
    b_ += arcang(X1[0], 0, 0.8, 0, g1, r'$50^\circ$', lr=1.25)
    return pic(b_, 0.55)


Q.append(sq(2,
    r'兩塊平面鏡 M$_1$ 和 M$_2$ 互成 $60^\circ$。一條光線射到 M$_1$ 上的 P 點，與 M$_1$ 的鏡面成 $50^\circ$，反射後射到 M$_2$ 上，再被 M$_2$ 反射（下圖）。',
    r'Two plane mirrors M$_1$ and M$_2$ are inclined at $60^\circ$. A ray strikes M$_1$ at P making $50^\circ$ with the surface of M$_1$; after reflection it strikes M$_2$ and is reflected again (see the figure).',
    [P(1, 1, r'求光線在 M$_1$ 的入射角。', r'Find the angle of incidence at M$_1$.',
       r'$90^\circ-50^\circ=%s^\circ$' % i1, r'$90^\circ-50^\circ=%s^\circ$' % i1, '1A'),
     P(2, 3, r'在圖上畫出光線經兩次反射的路徑，並求光線在 M$_2$ 的入射角。', r'Draw the path of the ray after the two reflections on the figure, and find the angle of incidence at M$_2$.',
       r'反射光線與 M$_1$ 成 $50^\circ$；由兩鏡與光線組成的三角形中，光線與 M$_2$ 成 $180^\circ-60^\circ-50^\circ=%s^\circ$ \quad 1M\\入射角 $=90^\circ-%s^\circ=%s^\circ$ \quad 1A' % (g2, g2, i2),
       r'The reflected ray makes $50^\circ$ with M$_1$; in the triangle formed by the mirrors and the ray, the ray makes $180^\circ-60^\circ-50^\circ=%s^\circ$ with M$_2$ \quad 1M\\Angle of incidence $=90^\circ-%s^\circ=%s^\circ$ \quad 1A' % (g2, g2, i2), '1M+1A'),
     P(2, 3, r'最後射出的光線與原來入射光線的方向相差多少？', r'By how much does the direction of the final ray differ from that of the original incident ray?',
       r'第一次反射偏轉 $180^\circ-2(40^\circ)=100^\circ$，第二次偏轉 $180^\circ-2(20^\circ)=140^\circ$，共 $240^\circ$ \quad 1M\\即方向相差 $360^\circ-240^\circ=%s^\circ$（$=2\times60^\circ$） \quad 1A' % dp(diff_, 0),
       r'Deviation at the first reflection $180^\circ-2(40^\circ)=100^\circ$, at the second $180^\circ-2(20^\circ)=140^\circ$, total $240^\circ$ \quad 1M\\So the directions differ by $360^\circ-240^\circ=%s^\circ$ ($=2\times60^\circ$) \quad 1A' % dp(diff_, 0), '1M+1A')],
    fig=f_rsq5('zh')))

# R-SQ6 中：勻速轉動的鏡，光點掃過牆
rpm, Dw, OP = 5, 3.0, 3.0
wm = rpm * 360 / 60
wb = 2 * wm
ang = atand(OP / Dw)
tt = ang / wb


def f_rsq6(L):
    t = {'zh': ('牆', '轉鏡', '激光'), 'en': ('wall', 'rotating mirror', 'laser')}[L]
    u = 1.2
    sx, sy = 1.8, -1.4
    din = (-sx / math.hypot(sx, sy), -sy / math.hypot(sx, sy))
    nx, ny = 1 - din[0], -din[1]
    nn = math.hypot(nx, ny); nx, ny = nx / nn, ny / nn
    mx, my = -ny * 0.55, nx * 0.55
    b_ = mirror(-mx, -my, mx, my, side=-1, step=0.15, h=0.14) + node(-0.2, 0.6, t[1], 'above left')
    b_ += r'\draw[thick,fill=white] (1.8,-1.7) rectangle (3.2,-1.1);' + node(2.5, -1.4, t[2], '', 'font=\\footnotesize')
    b_ += ray(sx, sy, 0, 0)
    b_ += r'\draw[line width=1.0pt] (%.2f,-0.8) -- (%.2f,%.2f);' % (u * Dw, u * Dw, u * OP + 0.6) + node(u * Dw, u * OP + 0.6, t[0], 'above')
    b_ += ray(0, 0, u * Dw, 0) + dot(u * Dw, 0, 'O', 'right')
    b_ += r'\draw[dashed] (0,0) -- (%.2f,%.2f);' % (u * Dw, u * OP) + dot(u * Dw, u * OP, 'P', 'right')
    b_ += dim(u * Dw + 0.75, 0, u * Dw + 0.75, u * OP, '3.0 m', pos='midway,right')
    b_ += dim(0, -2.2, u * Dw, -2.2, '3.0 m', pos='midway,below') + r'\draw[gray,dashed] (0,-0.6) -- (0,-2.35);'
    return pic(b_, 0.9)


Q.append(sq(2,
    r'一塊平面鏡以每分鐘 5 轉的速率勻速轉動（轉軸在鏡面上，豎直）。一束固定的激光射到鏡上，反射光束掃過一面離鏡 3.0 m 的牆。O 是牆上正對鏡的點，P 在 O 旁 3.0 m（下圖為俯視圖）。',
    r'A plane mirror rotates steadily at 5 revolutions per minute about a vertical axis on its surface. A fixed laser beam strikes the mirror and the reflected beam sweeps across a wall 3.0 m from the mirror. O is the point on the wall directly opposite the mirror and P is 3.0 m from O (the figure is a top view).',
    [P(1, 2, r'求反射光束轉動的速率（以每秒多少度表示）。', r'Find the rate at which the reflected beam turns, in degrees per second.',
       r'鏡：$\dfrac{5\times360^\circ}{60\text{ s}}=%s^\circ$ s$^{-1}$；光束：$%s^\circ$ s$^{-1}$' % (dp(wm, 0), dp(wb, 0)),
       r'Mirror: $\dfrac{5\times360^\circ}{60\text{ s}}=%s^\circ$ s$^{-1}$; beam: $%s^\circ$ s$^{-1}$' % (dp(wm, 0), dp(wb, 0)), '1A'),
     P(2, 3, r'光點由 O 移到 P 需時多少？', r'How long does the spot take to move from O to P?',
       r'光束要轉 $\tan^{-1}\dfrac{3.0}{3.0}=45^\circ$ \quad 1M\\$t=\dfrac{45^\circ}{%s^\circ\text{ s}^{-1}}=%s$ s \quad 1A' % (dp(wb, 0), sf(tt, 2)),
       r'The beam must turn $\tan^{-1}\dfrac{3.0}{3.0}=45^\circ$ \quad 1M\\$t=\dfrac{45^\circ}{%s^\circ\text{ s}^{-1}}=%s$ s \quad 1A' % (dp(wb, 0), sf(tt, 2)), '1M+1A'),
     P(1, 2, r'光點在牆上移動的速率是否不變？解釋你的答案。', r'Does the spot move along the wall at a constant speed? Explain your answer.',
       r'不是。光束以等角速率轉動，但越接近 P，光束越斜，每轉同一角度光點在牆上移動越遠，所以光點越來越快 \quad 1',
       r'No. The beam turns at a constant angular rate, but the farther from O the more oblique the beam, so the spot moves farther along the wall for each degree; it speeds up \quad 1', '1')],
    **two(f_rsq6)))

# R-SQ7 中：數據表——鏡的轉角與反射光線的轉角
ths = [5, 10, 15, 20, 25]
phis = [10, 21, 30, 39, 51]
Q.append(sq(2,
    r'一名學生做實驗研究平面鏡轉動與反射光線轉動的關係。入射光線固定，他把平面鏡轉動角度 $\theta$，量度反射光線轉動的角度 $\phi$，結果如下表。',
    r'A student investigates how the rotation of a plane mirror affects the rotation of the reflected ray. With the incident ray fixed, he rotates the mirror through an angle $\theta$ and measures the angle $\phi$ turned by the reflected ray. The results are shown in the table.',
    [P(1, 2, r'由數據寫出 $\phi$ 與 $\theta$ 的關係。', r'State the relationship between $\phi$ and $\theta$ from the data.',
       r'$\phi\approx2\theta$（在實驗誤差範圍內）', r'$\phi\approx2\theta$ (within experimental error)', '1A'),
     P(2, 3, r'用反射定律解釋這個關係。', r'Explain this relationship using the laws of reflection.',
       r'鏡轉 $\theta$，法線亦轉 $\theta$，入射角改變 $\theta$ \quad 1\\反射角等於入射角，亦改變 $\theta$，所以入射光線與反射光線之間的角改變 $2\theta$；入射光線不變，反射光線轉 $2\theta$ \quad 1',
       r'When the mirror turns through $\theta$, the normal turns through $\theta$ and the angle of incidence changes by $\theta$ \quad 1\\The angle of reflection equals the angle of incidence and also changes by $\theta$, so the angle between the rays changes by $2\theta$; with the incident ray fixed, the reflected ray turns $2\theta$ \quad 1', '1+1'),
     P(1, 2, r'指出一個令數據偏離關係的原因，並建議一項改善方法。', r'Suggest one reason why the data deviate from the relationship, and one improvement.',
       r'例如：光線太闊，難以準確定出其中心線／量角器讀數誤差；改用較幼的光線（如激光）、把光線畫長一點才量角，或重複量度取平均 \quad 1',
       r'e.g. the light ray is too wide to locate its centre line accurately / protractor reading errors; use a narrower beam (e.g. a laser), draw longer rays before measuring, or repeat and average \quad 1', '1'),
     P(1, 1, r'預測 $\theta=35^\circ$ 時 $\phi$ 的值。', r'Predict the value of $\phi$ when $\theta=35^\circ$.',
       r'$\phi\approx70^\circ$', r'$\phi\approx70^\circ$', '1A')],
    fig=table([(r'$\theta$ / $^\circ$', [str(v) for v in ths]), (r'$\phi$ / $^\circ$', [str(v) for v in phis])], cw=1.2, hw=1.8)))

# R-SQ8 難：轉鏡與可見範圍
bE, Dr, th = 2.0, 5.0, 10
x = Dr * tand(2 * th)
th2 = atand(3.0 / Dr) / 2


def f_rsq8(L):
    t = {'zh': ('牆', '身後的牆', '小平面鏡 M'), 'en': ('wall', 'wall behind', 'small mirror M')}[L]
    u = 0.75
    b_ = r'\draw[line width=0.8pt] (-3.5,0) -- (3.5,0);' + node(3.5, 0, t[0], 'right')
    b_ += mirror(-0.35, 0, 0.35, 0, side=1, step=0.12, h=0.12) + node(0, 0.15, t[2], 'above')
    b_ += eye(0, -u * bE, 90, 'E')
    b_ += r'\draw[line width=1.0pt] (-3.5,%.2f) -- (3.5,%.2f);' % (-u * Dr, -u * Dr) + node(3.5, -u * Dr, t[1], 'right')
    b_ += r'\draw[gray,dashed] (0,%.2f) -- (0,%.2f);' % (-u * bE - 0.55, -u * Dr)
    b_ += dim(-2.6, -u * bE, -2.6, 0, '2.0 m', pos='midway,left') + r'\draw[gray,dashed] (-2.75,%.2f) -- (-0.4,%.2f);' % (-u * bE, -u * bE)
    b_ += dim(2.4, -u * Dr, 2.4, 0, '5.0 m', pos='midway,right')
    return pic(b_, 1.0)


Q.append(sq(3,
    r'下圖為俯視圖。一名保安員的眼睛 E 在牆上一塊細小平面鏡 M 的正前方 2.0 m。他身後有一面與鏡平行的牆，離鏡 5.0 m。M 可繞通過其中心的豎直軸轉動，好讓保安員不用轉身也能看見身後牆上不同的位置。',
    r'The figure is a top view. A security guard’s eye E is 2.0 m directly in front of a small plane mirror M on a wall. Behind him is a wall parallel to the mirror and 5.0 m from it. M can rotate about a vertical axis through its centre, so that the guard can see different parts of the wall behind without turning round.',
    [P(1, 2, r'起初鏡面與牆平行。保安員在 M 中看見甚麼？解釋你的答案。', r'Initially the mirror is parallel to the wall. What does the guard see in M? Explain your answer.',
       r'看見自己的眼睛：鏡面與 ME 垂直，由 E 垂直射向鏡的光線沿原路反射回 E（身後牆上正對鏡的點被自己的頭擋住） \quad 1',
       r'His own eye: the mirror is perpendicular to ME, so light from E striking it normally is reflected straight back to E (the point on the rear wall directly opposite the mirror is blocked by his own head) \quad 1', '1'),
     P(1, 1, r'把 M 轉動 $10^\circ$。進入 E 的反射光線來自哪個方向？（以與 ME 所成的角表示。）', r'M is rotated through $10^\circ$. From what direction does the light reflected into E come? (Give its angle with ME.)',
       r'與 ME 成 $20^\circ$', r'At $20^\circ$ to ME', '1A'),
     P(2, 3, r'求保安員現在看見的點與身後牆上正對鏡之點的距離。', r'Find the distance between the point he now sees and the point on the rear wall directly opposite the mirror.',
       r'由 M 射出的視線與 ME 成 $20^\circ$，到達離鏡 5.0 m 的牆：$x=5.0\tan20^\circ$ \quad 1M\\$=%s$ m \quad 1A' % sf(x, 3),
       r'The line of sight from M makes $20^\circ$ with ME and meets the wall 5.0 m from the mirror: $x=5.0\tan20^\circ$ \quad 1M\\$=%s$ m \quad 1A' % sf(x, 3), '1M+1A'),
     P(2, 3, r'要看見身後牆上距正對點 3.0 m 的門，M 要由原來位置轉動多少？', r'To see a door on the rear wall 3.0 m from the point directly opposite the mirror, through what angle must M be rotated from its original position?',
       r'$\tan2\theta=\dfrac{3.0}{5.0}$，$2\theta=%s^\circ$ \quad 1M\\$\theta=%s^\circ$ \quad 1A' % (sf(2 * th2, 3), sf(th2, 3)),
       r'$\tan2\theta=\dfrac{3.0}{5.0}$, $2\theta=%s^\circ$ \quad 1M\\$\theta=%s^\circ$ \quad 1A' % (sf(2 * th2, 3), sf(th2, 3)), '1M+1A')],
    **two(f_rsq8)))

# R-SQ9 難：兩鏡夾角 50°，偏轉與入射角無關
al = 50


def wedge_calc(i1):
    g1 = 90 - i1
    g2 = 180 - al - g1
    return g1, g2, 90 - g2


ga, gb, ia2 = wedge_calc(30)
gc, gd, ib2 = wedge_calc(45)
assert ia2 == 20 and ib2 == 5


def f_rsq9(L):
    b_ = mirror(0, 0, 8, 0, side=-1) + mirror(0, 0, 5.5 * math.cos(math.radians(al)), 5.5 * math.sin(math.radians(al)), side=1)
    b_ += node(8, 0, 'M$_1$', 'right') + node(5.5 * math.cos(math.radians(al)), 5.5 * math.sin(math.radians(al)), 'M$_2$', 'above right')
    b_ += arcang(0, 0, 1.0, 0, al, r'$50^\circ$', lr=1.45)
    X = (5.0, 0)
    sx, sy = X[0] + 3.0 * math.sin(math.radians(30)), 3.0 * math.cos(math.radians(30))
    b_ += r'\draw[dashed] (5,0) -- (5,2.4);' + ray(sx, sy, 5, 0) + node(5, 0, 'P', 'below', 'inner sep=5pt')
    b_ += arcang(5, 0, 1.0, 90 - 30, 90, r'$30^\circ$', lr=1.45)
    return pic(b_, 0.55)


Q.append(sq(3,
    r'兩塊平面鏡 M$_1$ 和 M$_2$ 互成 $50^\circ$。一條光線以入射角 $30^\circ$ 射到 M$_1$ 上的 P 點，反射後射到 M$_2$ 上，再被 M$_2$ 反射（下圖）。',
    r'Two plane mirrors M$_1$ and M$_2$ are inclined at $50^\circ$. A ray strikes M$_1$ at P with an angle of incidence of $30^\circ$; after reflection it strikes M$_2$ and is reflected again (see the figure).',
    [P(2, 3, r'求光線在 M$_2$ 的入射角。', r'Find the angle of incidence at M$_2$.',
       r'反射光線與 M$_1$ 成 $60^\circ$；三角形中光線與 M$_2$ 成 $180^\circ-50^\circ-60^\circ=%s^\circ$ \quad 1M\\入射角 $=90^\circ-%s^\circ=%s^\circ$ \quad 1A' % (gb, gb, ia2),
       r'The reflected ray makes $60^\circ$ with M$_1$; in the triangle it makes $180^\circ-50^\circ-60^\circ=%s^\circ$ with M$_2$ \quad 1M\\Angle of incidence $=90^\circ-%s^\circ=%s^\circ$ \quad 1A' % (gb, gb, ia2), '1M+1A'),
     P(2, 3, r'求最後射出的光線與原來入射光線的方向相差多少。', r'Find by how much the direction of the final ray differs from that of the original incident ray.',
       r'兩次偏轉：$180^\circ-2(30^\circ)=120^\circ$，$180^\circ-2(20^\circ)=140^\circ$，共 $260^\circ$ \quad 1M\\方向相差 $360^\circ-260^\circ=100^\circ$ \quad 1A',
       r'Deviations: $180^\circ-2(30^\circ)=120^\circ$ and $180^\circ-2(20^\circ)=140^\circ$, total $260^\circ$ \quad 1M\\The directions differ by $360^\circ-260^\circ=100^\circ$ \quad 1A', '1M+1A'),
     P(2, 3, r'若入射光線改為以入射角 $45^\circ$ 射到 M$_1$，重複 (b) 的計算。', r'Repeat the calculation of (b) if the ray strikes M$_1$ at an angle of incidence of $45^\circ$ instead.',
       r'在 M$_2$ 的入射角 $=90^\circ-(180^\circ-50^\circ-45^\circ)=%s^\circ$ \quad 1M\\偏轉 $90^\circ+170^\circ=260^\circ$，方向相差仍是 $100^\circ$ \quad 1A' % ib2,
       r'Angle of incidence at M$_2$ $=90^\circ-(180^\circ-50^\circ-45^\circ)=%s^\circ$ \quad 1M\\Deviations $90^\circ+170^\circ=260^\circ$; the difference is still $100^\circ$ \quad 1A' % ib2, '1M+1A'),
     P(1, 2, r'由以上結果，寫出兩鏡夾角 $\alpha$ 與方向差的關係。', r'From the results above, state the relationship between the angle $\alpha$ between the mirrors and the difference in direction.',
       r'方向相差 $2\alpha$，與入射角無關', r'The directions differ by $2\alpha$, independent of the angle of incidence', '1A')],
    fig=f_rsq9('zh')))

# R-SQ10 難：轉鏡法量度光速（轉鏡在光往返期間轉過的角度）
fr, Dkm, cl, Ls = 250, 3.0, 3.0e8, 4.0
t_rt = 2 * Dkm * 1000 / cl
wdeg = fr * 360
dth = wdeg * t_rt
xsp = Ls * tand(2 * dth)
xsp2 = Ls * tand(4 * dth)
assert abs(t_rt - 2.0e-5) < 1e-15 and abs(dth - 1.8) < 1e-9


def f_rsq10(L):
    t = {'zh': ('轉鏡 R', '固定平面鏡 F', '屏幕', '光源', '3.0 km（不按比例）'),
         'en': ('rotating mirror R', 'fixed mirror F', 'screen', 'source', '3.0 km (not to scale)')}[L]
    u = 0.75
    sxy = (u * 4.0 * math.cos(math.radians(150)), u * 4.0 * math.sin(math.radians(150)))
    m1 = (0.6 * math.cos(math.radians(165)), 0.6 * math.sin(math.radians(165)))
    m2 = (0.6 * math.cos(math.radians(-15)), 0.6 * math.sin(math.radians(-15)))
    b_ = mirror(m1[0], m1[1], m2[0], m2[1], side=-1, step=0.15, h=0.13) + node(0.45, -0.55, t[0], 'below')
    b_ += r'\fill (0,0) circle (1.3pt);'
    b_ += r'\draw[-{Stealth[length=1.8mm]},line width=0.6pt] (0.85,0.45) arc[start angle=28,end angle=80,radius=0.96];'
    # 屏幕（經過 S，與 SR 垂直）
    ux, uy = math.cos(math.radians(60)), math.sin(math.radians(60))
    b_ += r'\draw[line width=1.2pt] (%.3f,%.3f) -- (%.3f,%.3f) (%.3f,%.3f) -- (%.3f,%.3f);' % (
        sxy[0] - 1.3 * ux, sxy[1] - 1.3 * uy, sxy[0] - 0.08 * ux, sxy[1] - 0.08 * uy,
        sxy[0] + 0.08 * ux, sxy[1] + 0.08 * uy, sxy[0] + 1.3 * ux, sxy[1] + 1.3 * uy)
    b_ += node(sxy[0] + 1.3 * ux, sxy[1] + 1.3 * uy, t[2], 'above')
    b_ += node(sxy[0] + 0.05, sxy[1] - 0.1, 'S', 'below right', 'inner sep=3pt')
    # 光源在屏幕後
    cx, cy = sxy[0] + 0.75 * math.cos(math.radians(150)), sxy[1] + 0.75 * math.sin(math.radians(150))
    b_ += r'\draw[thick,fill=white,rotate around={-30:(%.3f,%.3f)}] (%.3f,%.3f) rectangle (%.3f,%.3f);' % (cx, cy, cx - 0.55, cy - 0.25, cx + 0.55, cy + 0.25)
    b_ += node(cx - 0.2, cy + 0.45, t[3], 'above', 'font=\\footnotesize')
    b_ += ray(sxy[0], sxy[1], 0, 0)
    # R 到 F（中間斷開，表示不按比例）
    b_ += ray(0, 0, 3.2, 0) + r'\draw[thick] (3.2,0) -- (3.6,0) (4.0,0) -- (6.2,0);'
    b_ += r'\draw (3.5,-0.25) -- (3.7,0.25) (3.9,-0.25) -- (4.1,0.25);'
    b_ += mirror(6.2, -0.9, 6.2, 0.9, side=-1, step=0.18, h=0.14) + node(6.2, 0.9, t[1], 'above')
    b_ += dim(0, -1.25, 6.2, -1.25, t[4], pos='midway,below') + r'\draw[gray,dashed] (0,-0.45) -- (0,-1.4) (6.2,-0.9) -- (6.2,-1.4);'
    b_ += dim(0, 0, sxy[0], sxy[1], '4.0 m', off=0.45, pos='midway,below left')
    return pic(b_, 1.0)


Q.append(sq(3,
    r'下圖為一個用轉鏡量度光速的裝置的俯視圖（不按比例）。光源發出的光穿過屏幕上的小孔 S，射到離 S 4.0 m 的平面鏡 R 上，反射後射到 3.0 km 外的固定平面鏡 F。F 與光束垂直，所以光沿原路返回 R。R 不轉動時，返回的光經 R 反射後剛好回到小孔 S。其後 R 繞通過其中心的豎直軸以每秒 250 轉的速率勻速轉動。（光速 $=3.0\times10^{8}$ m s$^{-1}$）',
    r'The figure is a top view (not to scale) of an apparatus for measuring the speed of light with a rotating mirror. Light from a source passes through a small hole S in a screen and strikes a plane mirror R 4.0 m from S. It is reflected to a fixed plane mirror F 3.0 km away. F is perpendicular to the beam, so the light returns along the same path to R. When R is not rotating, the returning light is reflected by R straight back to the hole S. R is then made to rotate steadily at 250 revolutions per second about a vertical axis through its centre. (Speed of light $=3.0\times10^{8}$ m s$^{-1}$)',
    [P(2, 2, r'求光由 R 射到 F 再返回 R 所需的時間。', r'Find the time taken for light to travel from R to F and back to R.',
       r'$t=\dfrac{2\times3.0\times10^{3}}{3.0\times10^{8}}$ \quad 1M\\$=2.0\times10^{-5}$ s \quad 1A',
       r'$t=\dfrac{2\times3.0\times10^{3}}{3.0\times10^{8}}$ \quad 1M\\$=2.0\times10^{-5}$ s \quad 1A', '1M+1A'),
     P(2, 2, r'求在這段時間內 R 轉動的角度。', r'Find the angle turned by R during this time.',
       r'R 每秒轉 $250\times360^\circ=9.0\times10^{4}$ 度 \quad 1M\\轉角 $=9.0\times10^{4}\times2.0\times10^{-5}=%s^\circ$ \quad 1A' % sf(dth, 2),
       r'R turns through $250\times360^\circ=9.0\times10^{4}$ degrees per second \quad 1M\\Angle $=9.0\times10^{4}\times2.0\times10^{-5}=%s^\circ$ \quad 1A' % sf(dth, 2), '1M+1A'),
     P(2, 3, r'返回的光再經 R 反射後，射到屏幕上的光點與 S 相距多遠？（假設屏幕與 RS 垂直。）', r'After the returning light is reflected again by R, how far from S is the spot it forms on the screen? (Assume the screen is perpendicular to RS.)',
       r'返回的光方向不變而 R 轉了 $%s^\circ$，反射光束轉 $2\times%s^\circ=%s^\circ$ \quad 1M\\距離 $=4.0\tan%s^\circ=%s$ m \quad 1A' % (sf(dth, 2), sf(dth, 2), sf(2 * dth, 2), sf(2 * dth, 2), sf(xsp, 3)),
       r'The returning light keeps its direction while R has turned $%s^\circ$, so the reflected beam turns $2\times%s^\circ=%s^\circ$ \quad 1M\\Distance $=4.0\tan%s^\circ=%s$ m \quad 1A' % (sf(dth, 2), sf(dth, 2), sf(2 * dth, 2), sf(2 * dth, 2), sf(xsp, 3)), '1M+1A'),
     P(1, 2, r'若 R 的轉速增至每秒 500 轉，光點與 S 的距離約變為多少？', r'If the rotation rate of R is increased to 500 revolutions per second, roughly what does the distance between the spot and S become?',
       r'R 轉 $%s^\circ$，光束轉 $%s^\circ$，距離 $=4.0\tan%s^\circ=%s$ m（約為原來的 2 倍）' % (sf(2 * dth, 2), sf(4 * dth, 2), sf(4 * dth, 2), sf(xsp2, 3)),
       r'R turns $%s^\circ$ and the beam $%s^\circ$: distance $=4.0\tan%s^\circ=%s$ m (about twice as far)' % (sf(2 * dth, 2), sf(4 * dth, 2), sf(4 * dth, 2), sf(xsp2, 3)), '1A')],
    **two(f_rsq10)))

# ---------- S ----------
i0, rt = 55, 15
Q.append(s(1, 2, 3,
    r'一條光線以入射角 $55^\circ$ 射到一塊平面鏡上。入射光線不變，把平面鏡轉動 $15^\circ$，使入射角減小。求新的反射角，以及反射光線轉動的角度。',
    r'A ray strikes a plane mirror at an angle of incidence of $55^\circ$. With the incident ray unchanged, the mirror is rotated through $15^\circ$ so that the angle of incidence decreases. Find the new angle of reflection and the angle turned by the reflected ray.',
    r'新反射角 = 新入射角 $=55^\circ-15^\circ=%d^\circ$ \quad 1A\\反射光線轉 $2\times15^\circ=%d^\circ$ \quad 1A' % (i0 - rt, 2 * rt),
    r'New angle of reflection = new angle of incidence $=55^\circ-15^\circ=%d^\circ$ \quad 1A\\The reflected ray turns $2\times15^\circ=%d^\circ$ \quad 1A' % (i0 - rt, 2 * rt)))

Q.append(s(1, 2, 3,
    r'入射光線不變，一塊平面鏡以每秒 $1.5^\circ$ 的速率勻速轉動。反射光線要轉動 $45^\circ$，需時多少？',
    r'With the incident ray unchanged, a plane mirror rotates steadily at $1.5^\circ$ per second. How long does it take for the reflected ray to turn through $45^\circ$?',
    r'鏡要轉 $\dfrac{45^\circ}{2}=22.5^\circ$ \quad 1M\\$t=\dfrac{22.5}{1.5}=15$ s \quad 1A',
    r'The mirror must turn $\dfrac{45^\circ}{2}=22.5^\circ$ \quad 1M\\$t=\dfrac{22.5}{1.5}=15$ s \quad 1A'))

Dw, th = 1.8, 9
x = Dw * tand(2 * th)
Q.append(s(2, 2, 3,
    r'一束激光經一塊平面鏡反射後，垂直射到 1.8 m 外的牆上。入射光束不變，把平面鏡轉動 $9^\circ$。求牆上光點移動的距離。',
    r'A laser beam is reflected by a plane mirror and strikes a wall 1.8 m away perpendicularly. With the incident beam unchanged, the mirror is rotated through $9^\circ$. Find the distance moved by the spot on the wall.',
    r'反射光束轉 $18^\circ$ \quad 1M\\$x=1.8\tan18^\circ=%s$ m \quad 1A' % sf(x, 3),
    r'The reflected beam turns $18^\circ$ \quad 1M\\$x=1.8\tan18^\circ=%s$ m \quad 1A' % sf(x, 3)))

Q.append(s(2, 2, 3,
    r'兩塊平面鏡互成角度 $\alpha$（$\alpha<90^\circ$）。一條光線先後被兩塊鏡各反射一次後，最後射出的光線與原來入射光線的方向相差 $80^\circ$。求 $\alpha$。',
    r'Two plane mirrors are inclined at an angle $\alpha$ ($\alpha<90^\circ$). A ray is reflected once by each mirror in turn, and the final ray differs in direction from the original incident ray by $80^\circ$. Find $\alpha$.',
    r'兩次反射後方向改變 $2\alpha$ \quad 1M\\$2\alpha=80^\circ$，$\alpha=40^\circ$ \quad 1A',
    r'Two reflections change the direction by $2\alpha$ \quad 1M\\$2\alpha=80^\circ$, $\alpha=40^\circ$ \quad 1A'))

rate, tt, Dw = 3.0, 2.0, 2.0
th = rate * tt
x = Dw * tand(2 * th)
Q.append(s(2, 3, 4,
    r'一束激光經一塊平面鏡反射後，垂直射到 2.0 m 外牆上的 O 點。入射光束不變，平面鏡由這位置開始以每秒 $3.0^\circ$ 的速率勻速轉動。2.0 s 後，牆上的光點與 O 相距多遠？',
    r'A laser beam is reflected by a plane mirror and strikes a wall 2.0 m away perpendicularly at O. With the incident beam unchanged, the mirror starts from this position to rotate steadily at $3.0^\circ$ per second. How far is the spot on the wall from O after 2.0 s?',
    r'鏡轉 $3.0\times2.0=6.0^\circ$，光束轉 $12^\circ$ \quad 1M\\$x=2.0\tan12^\circ$ \quad 1M\\$=%s$ m \quad 1A' % sf(x, 3),
    r'The mirror turns $3.0\times2.0=6.0^\circ$ and the beam $12^\circ$ \quad 1M\\$x=2.0\tan12^\circ$ \quad 1M\\$=%s$ m \quad 1A' % sf(x, 3)))

sun_rate, mrot = 15, 20
hrs = 2 * mrot / sun_rate
Q.append(s(3, 3, 4,
    r'一塊定日鏡把陽光反射成一束方向固定的光束，射到一座太陽能塔上。假設陽光的方向每小時轉動 $15^\circ$（在同一平面內）。由某一時刻起計，定日鏡要轉動 $20^\circ$，才能令反射光束仍射到塔上，問經過了多少時間？',
    r'A heliostat (plane mirror) reflects sunlight into a beam of fixed direction aimed at a solar tower. Assume that the direction of the sunlight turns through $15^\circ$ per hour (in the same plane). Starting from a certain moment, the heliostat has had to turn through $20^\circ$ to keep the reflected beam on the tower. How much time has passed?',
    r'反射光束不變時，鏡轉動的角度是入射光線轉動角度的一半 \quad 1M\\陽光轉了 $2\times20^\circ=40^\circ$ \quad 1M\\時間 $=\dfrac{40}{15}=%s$ h \quad 1A' % sf(hrs, 3),
    r'With the reflected beam fixed, the mirror turns through half the angle turned by the incident ray \quad 1M\\The sunlight turned $2\times20^\circ=40^\circ$ \quad 1M\\Time $=\dfrac{40}{15}=%s$ h \quad 1A' % sf(hrs, 3)))


# ---------------- 自我檢查 ----------------
def _selfcheck():
    for opts, cor, let in CHECK:
        assert opts['ABCD'.index(let)] == cor, (opts, cor, let)
        assert len(set(opts)) == 4, opts
    from collections import Counter
    kinds = Counter(q['kind'] for q in Q)
    assert kinds == Counter({'MC': 50, 'SQ': 30, 'S': 20}), kinds
    alloc = {'draw': (17, 10, 7), 'view': (17, 10, 7), 'rot': (16, 10, 6)}
    for tp, (m, sq_, s_) in alloc.items():
        c = Counter(q['kind'] for q in Q if q['topic'] == tp)
        assert (c['MC'], c['SQ'], c['S']) == (m, sq_, s_), (tp, c)
    for q in Q:
        if q['kind'] == 'MC':
            for k in ('opts', 'opts_zh', 'opts_en'):
                if k in q:
                    assert len(set(q[k])) == 4, q[k]
        if q['kind'] == 'SQ':
            assert 2 <= sum(p['marks'] for p in q['parts']) <= 8, q['zh'][:30]
            assert 2 <= len(q['parts']) <= 4, q['zh'][:30]
        if q['kind'] == 'S':
            assert 2 <= q['marks'] <= 3
    d = Counter(q['diff'] for q in Q)
    assert 26 <= d[1] <= 34 and 45 <= d[2] <= 55 and 16 <= d[3] <= 24, d
    a = Counter(q['answer'] for q in Q if q['kind'] == 'MC')
    assert max(a.values()) - min(a.values()) <= 3, a
    return d, a


_RES = _selfcheck()
if __name__ == '__main__':
    print(_RES, sum(1 for q in Q if any(k.startswith('fig') for k in q) or any(any(k.startswith('fig') for k in p) for p in q.get('parts', []))))
