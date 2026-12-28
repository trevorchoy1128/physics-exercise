# C1 新題：可見範圍（批次 C1-b4）
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import math
import random
from decimal import Decimal, ROUND_HALF_UP

TOPICS = {'view': {'zh': '可見範圍', 'en': 'Field of view'}}
T = 'view'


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


def dp(x, n=2):
    """x 取 n 位小數（四捨五入）。"""
    x = float('%.12g' % x)
    v = Decimal(repr(x)).quantize(Decimal(1).scaleb(-n), rounding=ROUND_HALF_UP)
    if v == 0:
        v = abs(v)
    return '%.*f' % (n, v)


# ---------------- 幾何 ----------------
def reflect(M, N, E):
    dx, dy = N[0] - M[0], N[1] - M[1]
    t = ((E[0] - M[0]) * dx + (E[1] - M[1]) * dy) / (dx * dx + dy * dy)
    F = (M[0] + t * dx, M[1] + t * dy)
    return (2 * F[0] - E[0], 2 * F[1] - E[1])


def cross(a, b):
    return a[0] * b[1] - a[1] * b[0]


def upos(M, N, E, P):
    """由 E 看 P 的像時，反射點在 MN 上的參數 u（0 為 M、1 為 N）；P 在鏡後則回傳 None。"""
    d = (N[0] - M[0], N[1] - M[1])
    sE = cross(d, (E[0] - M[0], E[1] - M[1]))
    sP = cross(d, (P[0] - M[0], P[1] - M[1]))
    if sE * sP <= 0:
        return None
    Ei = reflect(M, N, E)
    # 解 Ei + s(P-Ei) = M + u d
    r = (P[0] - Ei[0], P[1] - Ei[1])
    den = cross(r, d)
    q = (M[0] - Ei[0], M[1] - Ei[1])
    u = cross(q, r) / den
    return u


def see(M, N, E, P, margin=0.04):
    u = upos(M, N, E, P)
    if u is None:
        return False
    assert abs(u) > margin and abs(u - 1) > margin, ('邊界情況', M, N, E, P, u)
    return 0 < u < 1


# ---------------- 圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round]'
END = r'\end{tikzpicture}'


def ray(x1, y1, x2, y2, opt='thick'):
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    return (r'\draw[%s,-{Stealth[length=2.2mm]}] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, x1, y1, mx, my) +
            r'\draw[%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, mx, my, x2, y2))


def eye(x, y, ang=90, k=0.75):
    """眼睛圖示，(x,y) 為瞳孔，望向 ang 方向（度）。"""
    return (r'\begin{scope}[shift={(%.3f,%.3f)},rotate=%.1f,scale=%.2f]' % (x, y, ang, k) +
            r'\draw[line width=0.6pt,fill=white] (-0.42,0) .. controls (-0.3,0.2) and (-0.05,0.18) .. (0.06,0) '
            r'.. controls (-0.05,-0.18) and (-0.3,-0.2) .. cycle;'
            r'\fill (-0.03,0) circle (0.065);\end{scope}')


def mirror(x1, y1, x2, y2, side=1, lw='1.6pt', gap=0.13, hl=0.12):
    """平面鏡：粗線，背面加斜線。side=1 斜線在 M→N 方向的左邊，-1 在右邊。"""
    L = math.hypot(x2 - x1, y2 - y1)
    ux, uy = (x2 - x1) / L, (y2 - y1) / L
    nx, ny = -uy * side, ux * side
    s = r'\draw[line width=%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (lw, x1, y1, x2, y2)
    n = max(2, int(L / gap))
    for i in range(n + 1):
        px, py = x1 + ux * L * i / n, y1 + uy * L * i / n
        s += r'\draw[line width=0.4pt] (%.3f,%.3f) -- (%.3f,%.3f);' % (
            px, py, px + (nx * 0.8 + ux * 0.6) * hl, py + (ny * 0.8 + uy * 0.6) * hl)
    return s


def dimh(x1, x2, y, lab, pos='below', tick=True):
    s = r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (%.3f,%.3f) -- (%.3f,%.3f) node[midway,%s,inner sep=2pt,fill=white] {%s};' % (x1, y, x2, y, pos, lab)
    return s


def dimv(x, y1, y2, lab, pos='right'):
    return r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (%.3f,%.3f) -- (%.3f,%.3f) node[midway,%s,inner sep=2pt,fill=white] {%s};' % (x, y1, x, y2, pos, lab)


def gfig(W, H, M, N, E, ang, pts, mlab=('M', 'N'), mpos=('left', 'right'), side=None, c=0.5, elab='E',
         epos=None, extra='', eye_on=True):
    """方格俯視圖。座標以格為單位。pts：[(標籤, x, y, anchor)]。斜線畫在鏡背向方格中心的一面。"""
    X = lambda v: v * c
    b = PIC + r'\draw[gray!55,line width=0.3pt] (0,0) grid[step=%.2f] (%.2f,%.2f);' % (c, X(W), X(H))
    if side is None:
        d = (N[0] - M[0], N[1] - M[1])
        side = -1 if cross(d, (W / 2 - M[0], H / 2 - M[1])) > 0 else 1
    b += mirror(X(M[0]), X(M[1]), X(N[0]), X(N[1]), side)
    b += r'\node[%s,inner sep=2pt] at (%.3f,%.3f) {%s};' % (mpos[0], X(M[0]), X(M[1]), mlab[0])
    b += r'\node[%s,inner sep=2pt] at (%.3f,%.3f) {%s};' % (mpos[1], X(N[0]), X(N[1]), mlab[1])
    if eye_on and E is not None:
        if ang is None:
            ang = math.degrees(math.atan2((M[1] + N[1]) / 2 - E[1], (M[0] + N[0]) / 2 - E[0]))
        b += eye_l(X(E[0]), X(E[1]), ang, elab, epos)
    for lab, x, y, an in pts:
        b += r'\fill (%.3f,%.3f) circle (1.9pt); \node[%s,inner sep=2pt] at (%.3f,%.3f) {%s};' % (X(x), X(y), an, X(x), X(y), lab)
    b += extra
    return b + END


def eye_l(x, y, ang, lab='E', pos=None, k=0.85):
    """眼睛 + 標籤（標籤放在眼睛後方，或用 pos 指定 anchor）。"""
    s = eye(x, y, ang, k)
    if lab:
        if pos:
            s += r'\node[%s,inner sep=3pt] at (%.3f,%.3f) {%s};' % (pos, x, y, lab)
        else:
            r = math.radians(ang)
            s += r'\node at (%.3f,%.3f) {%s};' % (x - 0.6 * math.cos(r), y - 0.6 * math.sin(r), lab)
    return s


def person(x, H, e, k, face=-1, lab=True, Hl='H', Fl='F', El='E'):
    """側視人形（簡化），x 為人的位置（圖座標），H 身高、e 眼高（m），k 為 1 m 的長度。face=-1 面向左。"""
    r = 0.13 * k
    cy = H * k - r
    s = r'\draw[line width=0.7pt] (%.3f,%.3f) circle (%.3f);' % (x, cy, r)
    neck = cy - r
    hip = H * k * 0.52
    s += r'\draw[line width=0.7pt] (%.3f,%.3f) -- (%.3f,%.3f);' % (x, neck, x, hip)
    s += r'\draw[line width=0.7pt] (%.3f,%.3f) -- (%.3f,0) (%.3f,%.3f) -- (%.3f,0);' % (x, hip, x - 0.12 * k, x, hip, x + 0.12 * k)
    sh = neck - 0.1 * k
    s += r'\draw[line width=0.7pt] (%.3f,%.3f) -- (%.3f,%.3f) (%.3f,%.3f) -- (%.3f,%.3f);' % (
        x, sh, x - 0.14 * k, sh - 0.45 * k, x, sh, x + 0.14 * k, sh - 0.45 * k)
    ex = x + face * r * 0.55
    s += r'\fill (%.3f,%.3f) circle (1.5pt);' % (ex, e * k)
    if lab:
        s += r'\node[above,inner sep=1pt] at (%.3f,%.3f) {%s};' % (x, H * k, Hl)
        s += r'\node[%s,inner sep=2pt,font=\footnotesize] at (%.3f,%.3f) {%s};' % ('left' if face < 0 else 'right', x + face * r, e * k, El)
        s += r'\node[below,inner sep=2pt] at (%.3f,0) {%s};' % (x, Fl)
    return s


def tablefig(rows, cw=1.5, hw=2.8, rh=0.6):
    ncol = len(rows[0][1]) + 1
    W = hw + (ncol - 1) * cw
    Hh = rh * len(rows)
    b = PIC + r'\draw (0,0) rectangle (%.2f,%.2f);' % (W, -Hh)
    for r_ in range(1, len(rows)):
        b += r'\draw (0,%.2f) -- (%.2f,%.2f);' % (-r_ * rh, W, -r_ * rh)
    for cc in range(ncol - 1):
        x = hw + cc * cw
        b += r'\draw (%.2f,0) -- (%.2f,%.2f);' % (x, x, -Hh)
    for r_, (h, vals) in enumerate(rows):
        y = -(r_ + 0.5) * rh
        b += r'\node at (%.2f,%.2f) {%s};' % (hw / 2, y, h)
        for cc, v in enumerate(vals):
            b += r'\node at (%.2f,%.2f) {%s};' % (hw + (cc + 0.5) * cw, y, v)
    return b + END


# ---------------- 題目 helper ----------------
CHECK = []
_LET = list('ABCD' * 13)[:50]
random.Random(1404).shuffle(_LET)


def mc(diff, zh, en, correct, wrong, why_zh, why_en, letter=None, **kw):
    letter = letter or _LET.pop()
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


STM = {'1': ('只有 (1)', '(1) only'), '2': ('只有 (2)', '(2) only'), '3': ('只有 (3)', '(3) only'),
       '12': ('只有 (1) 和 (2)', '(1) and (2) only'), '13': ('只有 (1) 和 (3)', '(1) and (3) only'),
       '23': ('只有 (2) 和 (3)', '(2) and (3) only'), '123': ('(1)、(2) 和 (3)', '(1), (2) and (3)')}


def st(n):
    return STM[n]


def st_wrong(n):
    """與正確組合最接近的三個錯誤組合。"""
    s = set(n)
    cand = [k for k in STM if k != n]
    cand.sort(key=lambda k: (len(set(k) ^ s), k))
    return [STM[k] for k in cand[:3]]


def sq(diff, zh, en, parts, **kw):
    d = {'kind': 'SQ', 'diff': diff, 'topic': T, 'zh': zh, 'en': en, 'parts': parts}
    d.update(kw)
    return d


def P(marks, lines, zh, en, ms_zh, ms_en, mark):
    return {'marks': marks, 'lines': lines, 'zh': zh, 'en': en, 'ms_zh': ms_zh, 'ms_en': ms_en, 'mark': mark}


def s(diff, marks, lines, zh, en, ans_zh, ans_en, **kw):
    d = {'kind': 'S', 'diff': diff, 'topic': T, 'marks': marks, 'lines': lines, 'zh': zh, 'en': en,
         'ans_zh': ans_zh, 'ans_en': ans_en}
    d.update(kw)
    return d


def vis_list(M, N, E, pts):
    return [p[0] for p in pts if see(M, N, E, (p[1], p[2]))]


def combo(visible, order=('P', 'Q', 'R')):
    """可見物體 → 判斷題組合字串，例如 P、R → '13'。"""
    return ''.join(str(i + 1) for i, l in enumerate(order) if l in visible)


Q = []


def sidefig(H, e, d, b=None, t=None, k=1.6, dims=('H', 'e', 'b', 't'), hlab=None, elab=None, blab=None, tlab=None,
            dlab=None, extra='', wall_h=None):
    """側視：左邊豎直牆上有平面鏡（由 b 至 t，m），人站在離牆 d（m）處面向鏡。"""
    wh = wall_h or max(H, t or 0) + 0.25
    X = d * k
    s = PIC + r'\draw[line width=0.8pt] (-0.4,0) -- (%.3f,0);' % (X + 2.5)
    s += r'\draw[line width=0.5pt] (0,0) -- (0,%.3f);' % (wh * k)
    if b is not None:
        s += mirror(0, b * k, 0, t * k, 1)
    s += person(X, H, e, k)
    if 'H' in dims:
        s += r'\draw[gray] (%.3f,%.3f) -- (%.3f,%.3f);' % (X + 0.05, H * k, X + 2.15, H * k)
        s += dimv(X + 2.05, 0, H * k, hlab or '%s m' % dp(H))
    if 'e' in dims:
        s += r'\draw[gray] (%.3f,%.3f) -- (%.3f,%.3f);' % (X + 0.2, e * k, X + 0.6, e * k)
        s += dimv(X + 0.5, 0, e * k, elab or '%s m' % dp(e), pos='right')
    if b is not None and 'b' in dims:
        s += r'\draw[gray] (0,%.3f) -- (-0.55,%.3f);' % (b * k, b * k)
        s += dimv(-0.45, 0, b * k, blab or '%s m' % dp(b), pos='left')
    if b is not None and 't' in dims:
        s += r'\draw[gray] (0,%.3f) -- (-1.75,%.3f);' % (t * k, t * k)
        s += dimv(-1.65, 0, t * k, tlab or '%s m' % dp(t), pos='left')
    if dlab:
        s += dimh(0, X, -0.65, dlab)
    s += extra
    return s + END


def stripfig(L, w, a, D, ex=0.0, k=None, wlab=None, alab=None, Dlab=None, wall=True, extra='', mx=0.0, exlab=None):
    """俯視（不按比例）：上方平面鏡（闊 w、中心在 mx），眼睛在鏡前 a，下方是離鏡 D 的牆。"""
    kx = 1.8 / w                       # 橫向：鏡畫成 1.8 cm
    ya, yD = 1.5, 3.8                  # 縱向：眼睛 1.5 cm、牆 3.8 cm
    tz = {'zh': ('牆', '平面鏡'), 'en': ('wall', 'plane mirror')}[L]
    x1, x2 = (mx - w / 2) * kx, (mx + w / 2) * kx
    xe = ex * kx
    s = PIC + mirror(x1, 0, x2, 0, 1)
    s += r'\node[right,inner sep=3pt] at (%.3f,0.1) {%s};' % (x2, tz[1])
    s += eye_l(xe, -ya, 90)
    left = min(x1, xe) - 0.6
    if wall:
        s += r'\draw[line width=0.9pt] (%.3f,%.3f) -- (%.3f,%.3f);' % (left - 2.0, -yD, x2 + 2.6, -yD)
        s += r'\node[below,inner sep=2pt] at (%.3f,%.3f) {%s};' % (x2 + 2.1, -yD, tz[0])
    s += r'\draw[gray] (%.3f,0) -- (%.3f,0.55) (%.3f,0) -- (%.3f,0.55);' % (x1, x1, x2, x2)
    s += dimh(x1, x2, 0.45, wlab or '%s m' % dp(w), pos='above')
    s += r'\draw[gray] (%.3f,%.3f) -- (%.3f,%.3f);' % (xe - 0.3, -ya, left - 0.1, -ya)
    s += r'\draw[gray] (%.3f,0) -- (%.3f,0);' % (x1, left - 2.0)
    s += dimv(left, -ya, 0, alab or '%s m' % dp(a), pos='left')
    if wall:
        s += dimv(left - 1.8, -yD, 0, Dlab or '%s m' % sf(D, 2), pos='left')
    if exlab:
        s += r'\draw[gray] (%.3f,%.3f) -- (%.3f,%.3f);' % (x1, 0, x1, -ya - 1.25)
        s += r'\draw[gray] (%.3f,%.3f) -- (%.3f,%.3f);' % (xe, -ya - 0.75, xe, -ya - 1.25)
        s += dimh(xe, x1, -ya - 1.15, exlab, pos='below')
    s += extra.replace('@WALL', '%.3f' % -yD)
    return s + END


def figs(fn, *a, **kw):
    return {'fig_zh': fn('zh', *a, **kw), 'fig_en': fn('en', *a, **kw)}


def slot(letter, ok, bad):
    """把正確位置放在 letter 的位置，其餘依次填入；回傳四個座標（對應 W、X、Y、Z）。"""
    i = 'ABCD'.index(letter)
    out = list(bad)
    out.insert(i, ok)
    return out


def nextlet():
    return _LET.pop()


def window(c, letter, step=1):
    """四個連續數字選項，正確值 c 在 letter 的位置。"""
    i = 'ABCD'.index(letter)
    return [c + (j - i) * step for j in range(4)]


TOPV_ZH = '下圖為俯視圖，繪於方格上。'
TOPV_EN = 'The figure shows a top view drawn on a square grid. '

# =====================================================================
# MC（易）
# =====================================================================
# MC1 判斷：可見範圍取決於甚麼
Q.append(mc(1,
    r'一名學生望向一塊平面鏡。他在鏡中的可見範圍取決於下列哪些因素？\\(1) 眼睛相對於鏡的位置\\(2) 鏡的大小\\(3) 所觀看物體的亮度',
    r'A student looks into a plane mirror. On which of the following does his field of view in the mirror depend?\\(1) the position of the eye relative to the mirror\\(2) the size of the mirror\\(3) the brightness of the objects being viewed',
    st('12'), st_wrong('12'),
    r'可見範圍由眼睛的像 $E^\prime$ 經鏡的兩端所畫的直線決定，所以只與眼睛的位置及鏡的大小（和位置）有關，與物體的亮度無關，(3) 錯。',
    r'The field of view is bounded by lines drawn from the image of the eye $E^\prime$ through the two edges of the mirror. It depends only on the position of the eye and the size (and position) of the mirror, not on the brightness of the objects, so (3) is wrong.'))

# MC2 全身鏡最短長度
H, e = 1.64, 1.54
Q.append(mc(1,
    r'一名學生身高 %s m，眼睛離地 %s m。他要在一塊豎直的平面鏡中看見自己的全身，鏡最少要多長？' % (sf(H), sf(e)),
    r'A student is %s m tall and his eyes are %s m above the floor. What is the minimum length of a vertical plane mirror in which he can see his whole body?' % (sf(H), sf(e)),
    '%s m' % dp(H / 2), ['%s m' % dp(e / 2), '%s m' % dp(H), '%s m' % dp(H / 4)],
    r'鏡的最短長度為身高的一半：$\dfrac{%s}{2}=%s$ m。用眼高的一半（%s m）是錯把眼高當身高；%s m 是以為鏡要與身高一樣長。' % (sf(H), dp(H / 2), dp(e / 2), dp(H)),
    r'The minimum length is half of the height: $\dfrac{%s}{2}=%s$ m. %s m wrongly uses half of the eye level; %s m assumes the mirror must be as long as the body.' % (sf(H), dp(H / 2), dp(e / 2), dp(H))))

# MC3 鏡下端高度
H, e = 1.58, 1.48
Q.append(mc(1,
    r'一名學生身高 %s m，眼睛離地 %s m。牆上要掛一塊最短的豎直平面鏡，讓他剛好看見自己的全身。鏡的下端應離地多高？' % (sf(H), sf(e)),
    r'A student is %s m tall and his eyes are %s m above the floor. The shortest vertical plane mirror is to be hung on a wall so that he can just see his whole body. How high above the floor should the lower edge of the mirror be?' % (sf(H), sf(e)),
    '%s m' % dp(e / 2), ['%s m' % dp(H / 2), '%s m' % dp((H + e) / 2), '%s m' % dp(e)],
    r'由腳發出的光在眼睛與腳的中間高度反射：$\dfrac{%s}{2}=%s$ m。%s m 是身高的一半；%s m 是鏡上端的高度 $\dfrac{%s+%s}{2}$。' % (sf(e), dp(e / 2), dp(H / 2), dp((H + e) / 2), sf(H), sf(e)),
    r'Light from the feet is reflected at the point midway in height between the feet and the eyes: $\dfrac{%s}{2}=%s$ m. %s m is half of the height; %s m is the height of the upper edge, $\dfrac{%s+%s}{2}$.' % (sf(e), dp(e / 2), dp(H / 2), dp((H + e) / 2), sf(H), sf(e))))

# MC4 方格：客廳內哪些物體可見
M, N, E = (3, 8), (6, 8), (2, 3)
pts = [('P', 9, 5, 'right'), ('Q', 5, 2, 'below'), ('R', 8, 1, 'right')]
vis = vis_list(M, N, E, pts)
cor = combo(vis)
Q.append(mc(1,
    TOPV_ZH + r'客廳的一面牆上掛有平面鏡 MN，一名學生的眼睛在 E。P、Q 和 R 是客廳內三件細小的擺設。他能在鏡中看見哪些擺設的像？\\(1) P\\(2) Q\\(3) R',
    TOPV_EN + r'A plane mirror MN hangs on a wall of a living room. A student’s eye is at E. P, Q and R are three small ornaments in the room. The images of which ornaments can he see in the mirror?\\(1) P\\(2) Q\\(3) R',
    st(cor), st_wrong(cor),
    r'E 的像 $E^\prime$ 在鏡後，與 E 相距鏡面同樣遠。由 $E^\prime$ 經 M 及 N 畫直線，兩線之間（鏡前）的範圍就是可見範圍。%s 在範圍內；其餘在範圍外。' % ('、'.join(vis)),
    r'The image $E^\prime$ of E is behind the mirror, as far behind it as E is in front. Lines drawn from $E^\prime$ through M and N bound the field of view in front of the mirror. %s lie(s) inside it; the other(s) lie outside.' % (' and '.join(vis)),
    fig=gfig(10, 8, M, N, E, None, pts, mpos=('above', 'above'))))
MC4_VIS = vis

# MC5 邊界線
Q.append(mc(1,
    r'要在作圖中找出眼睛 E 在平面鏡 MN 中的可見範圍，應怎樣畫可見範圍的邊界線？',
    r'In a ray diagram, how should the boundary lines of the field of view of an eye E in a plane mirror MN be drawn?',
    (r'先找出 E 的像 $E^\prime$，再由 $E^\prime$ 分別經 M 和 N 畫直線至鏡前', r'Locate the image $E^\prime$ of E, then draw straight lines from $E^\prime$ through M and through N into the space in front of the mirror'),
    [('由 E 分別經 M 和 N 畫直線至鏡後', 'Draw straight lines from E through M and through N into the space behind the mirror'),
     ('由 M 和 N 各畫一條垂直於鏡面的直線', 'Draw a line perpendicular to the mirror through each of M and N'),
     ('由 E 分別畫直線至 M 和 N，再沿原路反射回來', 'Draw lines from E to M and to N, and reflect them back along the same paths')],
    r'進入眼睛的反射光看來都由 $E^\prime$ 方向射來；能到達 E 的光必須在 M 與 N 之間反射，所以邊界是 $E^\prime M$ 和 $E^\prime N$ 在鏡前的延長線。',
    r'Reflected rays entering the eye behave as if coming from $E^\prime$. Light reaching E must be reflected between M and N, so the boundaries are the extensions of $E^\prime M$ and $E^\prime N$ in front of the mirror.'))

# MC6 方格：眼睛在哪一點能看見自己的眼睛
L6 = nextlet()
M, N = (3, 7), (7, 7)
ok = (5, 2)
bad = [(1, 4), (9, 3), (8, 1)]
pos = slot(L6, ok, bad)
for i, p in enumerate(pos):
    assert (M[0] < p[0] < N[0]) == (p == ok)
names = ['W', 'X', 'Y', 'Z']
pts6 = [(names[i], p[0], p[1], 'right') for i, p in enumerate(pos)]
Q.append(mc(1,
    TOPV_ZH + r'MN 是一塊豎直的平面鏡。一名學生把眼睛分別放在 W、X、Y 和 Z 四點，望向鏡。眼睛在哪一點時，能在鏡中看見自己眼睛的像？',
    TOPV_EN + r'MN is a vertical plane mirror. A student places his eye at each of the points W, X, Y and Z in turn and looks into the mirror. At which point can he see the image of his own eye in the mirror?',
    names[pos.index(ok)], [n for n in names if n != names[pos.index(ok)]],
    r'眼睛要看見自己，由眼睛發出的光要沿原路反射回來，即要垂直射到鏡面上。只有 %s 到鏡面所在直線的垂足落在 M 與 N 之間。' % names[pos.index(ok)],
    r'To see itself, light from the eye must be reflected straight back, i.e. it must hit the mirror normally. Only for %s does the foot of the perpendicular to the mirror line lie between M and N.' % names[pos.index(ok)],
    letter=L6, fig=gfig(10, 7, M, N, None, 90, pts6, mpos=('above', 'above'), eye_on=False)))

# MC7 方格：洗手間鏡中可見哪一點
L7 = nextlet()
M, N, E = (0, 3), (0, 6), (6, 2)
ok = (4, 8)
bad = [(3, 9), (2, 1), (8, 0)]
for p in bad:
    assert not see(M, N, E, p)
assert see(M, N, E, ok)
pos = slot(L7, ok, bad)
pts7 = [(names[i], p[0], p[1], 'right') for i, p in enumerate(pos)]
Q.append(mc(1,
    TOPV_ZH + r'MN 是裝在洗手間左面牆上的平面鏡，一名學生的眼睛在 E。W、X、Y 和 Z 是洗手間內四件細小的物品。他能在鏡中看見哪一件物品的像？',
    TOPV_EN + r'MN is a plane mirror fixed on the left wall of a washroom. A student’s eye is at E. W, X, Y and Z are four small objects in the washroom. The image of which object can he see in the mirror?',
    names[pos.index(ok)], [n for n in names if n != names[pos.index(ok)]],
    r'E 的像 $E^\prime$ 在 E 的正左方、鏡後 6 格。由 $E^\prime$ 經 M、N 畫直線，只有 %s 在兩線之間。也可以逐點檢查：由 $E^\prime$ 連到該點的直線要穿過鏡面 MN。' % names[pos.index(ok)],
    r'The image $E^\prime$ is directly left of E, 6 squares behind the mirror. Lines from $E^\prime$ through M and N enclose only %s. Equivalently, the line joining $E^\prime$ to the object must cross the mirror MN.' % names[pos.index(ok)],
    letter=L7, fig=gfig(9, 10, M, N, E, None, pts7, mpos=('left', 'left'), epos=None)))

# MC8 鏡上端高度
H, e = 1.80, 1.68
Q.append(mc(1,
    r'一名籃球員身高 %s m，眼睛離地 %s m。他要在一塊豎直的平面鏡中剛好看見自己的頭頂，鏡的上端最低要離地多高？' % (sf(H), sf(e)),
    r'A basketball player is %s m tall and his eyes are %s m above the floor. To just see the top of his head in a vertical plane mirror, what is the minimum height of the upper edge of the mirror above the floor?' % (sf(H), sf(e)),
    '%s m' % dp((H + e) / 2), ['%s m' % dp(e / 2), '%s m' % dp(H / 2), '%s m' % dp(H)],
    r'由頭頂發出的光在頭頂與眼睛的中間高度反射：$\dfrac{%s+%s}{2}=%s$ m。%s m 是鏡下端的高度；%s m 是鏡的最短長度。' % (sf(H), sf(e), dp((H + e) / 2), dp(e / 2), dp(H / 2)),
    r'Light from the top of the head is reflected midway in height between the head and the eyes: $\dfrac{%s+%s}{2}=%s$ m. %s m is the height of the lower edge; %s m is the minimum length of the mirror.' % (sf(H), sf(e), dp((H + e) / 2), dp(e / 2), dp(H / 2))))

# MC9 鏡闊度加倍
w0 = 1.2
Q.append(mc(1,
    r'一名學生站在牆上一塊細小平面鏡的正前方，從鏡中看見身後一幅與鏡平行的牆，可看見的一段闊 %s m。若把鏡換成一塊闊度為原來兩倍的平面鏡，鏡的中心位置不變，學生的位置也不變，他從鏡中可看見牆的闊度變成多少？' % sf(w0, 2),
    r'A student stands directly in front of a small plane mirror on a wall. In the mirror he sees a width of %s m of the wall behind him, which is parallel to the mirror. The mirror is replaced by one twice as wide with the same centre, and the student does not move. What width of the wall can he now see?' % sf(w0, 2),
    '%s m' % sf(2 * w0, 2), ['%s m' % sf(w0, 2), '%s m' % sf(w0 / 2, 2), '%s m' % sf(4 * w0, 2)],
    r'由 $E^\prime$ 經鏡兩端的直線在牆上截出的闊度與鏡闊度成正比（相似三角形），所以變成 $2\times%s=%s$ m。' % (sf(w0, 2), sf(2 * w0, 2)),
    r'By similar triangles, the width cut on the wall by the lines from $E^\prime$ through the mirror edges is proportional to the mirror width, so it becomes $2\times%s=%s$ m.' % (sf(w0, 2), sf(2 * w0, 2))))

# MC10 走近全身鏡
Q.append(mc(1,
    r'一名學生剛好能在一塊豎直的平面鏡中看見自己的全身。他向鏡走近 0.5 m，鏡不動。下列哪些敘述正確？\\(1) 他仍然剛好能看見自己的全身。\\(2) 由他的腳發出、射入眼睛的光仍在鏡的下端反射。\\(3) 他的像變大了。',
    r'A student can just see his whole body in a vertical plane mirror. He walks 0.5 m closer to the mirror, which is not moved. Which of the following statements are correct?\\(1) He can still just see his whole body.\\(2) Light from his feet entering his eyes is still reflected at the lower edge of the mirror.\\(3) His image becomes larger.',
    st('12'), st_wrong('12'),
    r'由腳發出的光在眼高一半處反射，由頭頂發出的光在頭頂與眼的中間高度反射，兩者都與人和鏡的距離無關，所以 (1)、(2) 正確。平面鏡的像與物體等大，(3) 錯。',
    r'Light from the feet is reflected at half the eye level and light from the head midway between head and eye; neither depends on the distance from the mirror, so (1) and (2) are correct. A plane mirror image is the same size as the object, so (3) is wrong.'))

# MC11 方格：眼睛在哪一點能看見 O
L11 = nextlet()
M, N, O = (3, 0), (6, 0), (2, 3)
ok = (9, 4)
bad = [(3, 7), (1, 7), (10, 1)]
for p in bad:
    assert not see(M, N, p, O)
assert see(M, N, ok, O)
pos = slot(L11, ok, bad)
pts11 = [('O', O[0], O[1], 'left')] + [(names[i], p[0], p[1], 'right') for i, p in enumerate(pos)]
Q.append(mc(1,
    TOPV_ZH + r'MN 是一塊平放在桌面上豎立的平面鏡（反射面向上方），O 是一枚細小的硬幣。眼睛放在 W、X、Y 和 Z 哪一點時，才能在鏡中看見 O 的像？',
    TOPV_EN + r'MN is a vertical plane mirror standing on a table, with its reflecting surface facing the top of the figure. O is a small coin. At which of the points W, X, Y and Z must the eye be placed to see the image of O in the mirror?',
    names[pos.index(ok)], [n for n in names if n != names[pos.index(ok)]],
    r'O 的像 $O^\prime$ 在鏡後 3 格。由 $O^\prime$ 經 M、N 畫直線，能看見 $O^\prime$ 的眼睛位置必須在兩線之間；只有 %s 符合。' % names[pos.index(ok)],
    r'The image $O^\prime$ is 3 squares behind the mirror. The eye can see $O^\prime$ only if it lies between the lines from $O^\prime$ through M and N; only %s does.' % names[pos.index(ok)],
    letter=L11, fig=gfig(11, 8, M, N, None, 90, pts11, mpos=('below', 'below'), eye_on=False)))

# MC12 可逆
Q.append(mc(1,
    r'學生甲從一塊平面鏡中看見學生乙的眼睛。下列哪一項必定正確？',
    r'Student A sees the eyes of student B in a plane mirror. Which of the following must be true?',
    ('學生乙也能從同一塊鏡中看見學生甲的眼睛', 'Student B can also see the eyes of student A in the same mirror'),
    [('學生乙能從鏡中看見學生甲的全身', 'Student B can see the whole body of student A in the mirror'),
     ('兩人與鏡的距離相等', 'The two students are at equal distances from the mirror'),
     ('兩人的眼睛必定與鏡的中心同高', 'The eyes of both students must be at the same height as the centre of the mirror')],
    r'光路可逆：由乙的眼睛經鏡反射到甲眼睛的光路，反過來就是由甲的眼睛到乙的眼睛，所以乙也能看見甲的眼睛。其他選項都不一定成立。',
    r'Light paths are reversible: the path from B’s eye via the mirror to A’s eye, reversed, goes from A’s eye to B’s eye. So B can also see A’s eyes. The other options need not be true.'))

# MC13 側視：鏡太高
H, e, b, t = 1.60, 1.50, 0.90, 1.60
low, high = 2 * b - e, 2 * t - e
assert low > 0 and high > H
Q.append(mc(1,
    r'一名學生站在牆上一塊豎直的平面鏡前，如下圖所示（不按比例）。他身高 %s m，眼睛離地 %s m；鏡的下端離地 %s m，上端離地 %s m。下列哪一項正確？' % (sf(H), sf(e), sf(b, 2), sf(t)),
    r'A student stands in front of a vertical plane mirror on a wall as shown (not to scale). He is %s m tall with his eyes %s m above the floor. The lower edge of the mirror is %s m and the upper edge %s m above the floor. Which of the following is correct?' % (sf(H), sf(e), sf(b, 2), sf(t)),
    ('他能看見自己的頭頂，但看不見自己的腳', 'He can see the top of his head but not his feet'),
    [('他能看見自己的腳，但看不見自己的頭頂', 'He can see his feet but not the top of his head'),
     ('他能看見自己的全身', 'He can see his whole body'),
     ('他看不見自己的頭頂，也看不見自己的腳', 'He can see neither the top of his head nor his feet')],
    r'看見腳需要鏡下端不高於 $\dfrac{%s}{2}=%s$ m，但鏡下端在 %s m，所以看不見腳；看見頭頂需要鏡上端不低於 $\dfrac{%s+%s}{2}=%s$ m，鏡上端在 %s m，所以看得見頭頂。' % (sf(e), dp(e / 2), dp(b), sf(H), sf(e), dp((H + e) / 2), dp(t)),
    r'To see the feet the lower edge must be no higher than $\dfrac{%s}{2}=%s$ m, but it is at %s m, so the feet cannot be seen. To see the head the upper edge must be at least $\dfrac{%s+%s}{2}=%s$ m; it is at %s m, so the head can be seen.' % (sf(e), dp(e / 2), dp(b), sf(H), sf(e), dp((H + e) / 2), dp(t)),
    fig=sidefig(H, e, 1.0, b, t)))

# MC14 陰影部分的意義
Q.append(mc(1,
    r'在找出眼睛於平面鏡中的可見範圍的作圖中，鏡前被兩條邊界線包圍的陰影部分代表甚麼？',
    r'In a diagram showing the field of view of an eye in a plane mirror, what does the shaded region in front of the mirror, enclosed by the two boundary lines, represent?',
    ('放在這區域內的物體，眼睛都能在鏡中看見它的像', 'Any object placed in this region can be seen by the eye in the mirror'),
    [('物體的虛像所在的區域', 'The region where virtual images of objects are formed'),
     ('眼睛不經鏡也能直接看見的區域', 'The region the eye can see directly without the mirror'),
     ('鏡反射的光不能到達的區域', 'The region that reflected light from the mirror cannot reach')],
    r'可見範圍就是物體要放在其中，眼睛才能在鏡中看見它的像的區域。虛像在鏡後，不在鏡前的陰影部分。',
    r'The field of view is the region in which an object must be placed for its image to be seen by the eye. Virtual images are behind the mirror, not in the shaded region in front of it.'))

# MC15 方格：數可見物體數目
M, N, E = (4, 9), (8, 9), (10, 5)
pts15 = [('A', 1, 6, 'left'), ('B', 3, 2, 'left'), ('C', 6, 7, 'right'), ('D', 9, 1, 'right'), ('F', 12, 7, 'right')]
v15 = vis_list(M, N, E, pts15)
L15 = nextlet()
opts15 = window(len(v15), L15)
assert min(opts15) >= 0
Q.append(mc(1,
    TOPV_ZH + r'一間舞蹈室的牆上裝有平面鏡 MN。導師的眼睛在 E，A、B、C、D 和 F 是五名學生的位置。導師能在鏡中看見多少名學生？',
    TOPV_EN + r'A plane mirror MN is fixed on a wall of a dance studio. The teacher’s eye is at E. A, B, C, D and F are the positions of five students. How many students can the teacher see in the mirror?',
    str(len(v15)), [str(x) for x in opts15 if x != len(v15)],
    r'E 的像 $E^\prime$ 在鏡後 4 格。由 $E^\prime$ 經 M、N 畫邊界線，在範圍內的是 %s，共 %d 名。' % ('、'.join(v15), len(v15)),
    r'The image $E^\prime$ is 4 squares behind the mirror. The boundary lines from $E^\prime$ through M and N enclose %s, i.e. %d students.' % (', '.join(v15), len(v15)),
    letter=L15, fig=gfig(13, 9, M, N, E, None, pts15, mpos=('above', 'above'))))

# =====================================================================
# MC（中）
# =====================================================================
# MC16 最低可見點
e, b = 1.56, 0.92
low = 2 * b - e
Q.append(mc(2,
    r'一名學生的眼睛離地 %s m，站在一塊豎直的平面鏡前。鏡的下端離地 %s m，鏡夠高。他在鏡中能看見自己身體離地最低多少的部分？' % (dp(e), dp(b)),
    r'A student’s eyes are %s m above the floor. He stands in front of a vertical plane mirror whose lower edge is %s m above the floor; the mirror is tall enough. What is the lowest part of his body, measured from the floor, that he can see in the mirror?' % (dp(e), dp(b)),
    '%s m' % dp(low), ['%s m' % dp(b), '%s m' % dp(e - b), '%s m' % dp(b / 2)],
    r'離地 $h$ 的點發出的光在 $\dfrac{h+%s}{2}$ 處反射。最低反射點是鏡下端：$\dfrac{h+%s}{2}=%s$，$h=%s$ m。%s m 是 $%s-%s$（只計眼與鏡下端的高度差）；%s m 是把鏡下端高度除以 2。' % (dp(e), dp(e), dp(b), dp(low), dp(e - b), dp(e), dp(b), dp(b / 2)),
    r'Light from a point at height $h$ is reflected at height $\dfrac{h+%s}{2}$. The lowest reflection point is the lower edge: $\dfrac{h+%s}{2}=%s$, $h=%s$ m. %s m is just $%s-%s$; %s m wrongly halves the height of the lower edge.' % (dp(e), dp(e), dp(b), dp(low), dp(e - b), dp(e), dp(b), dp(b / 2))))

# MC17 最高可見點（眼睛比鏡上端高）
e, t = 1.62, 1.60
high = 2 * t - e
Q.append(mc(2,
    r'洗手間的一塊豎直平面鏡上端離地 %s m。一名學生的眼睛離地 %s m，站在鏡前（鏡的下端很低）。他在鏡中能看見自己身體離地最高多少的部分？' % (dp(t), dp(e)),
    r'The upper edge of a vertical plane mirror in a washroom is %s m above the floor. A student whose eyes are %s m above the floor stands in front of it (the lower edge of the mirror is very low). What is the highest part of his body, measured from the floor, that he can see in the mirror?' % (dp(t), dp(e)),
    '%s m' % dp(high), ['%s m' % dp(t), '%s m' % dp((t + e) / 2), '%s m' % dp(t / 2)],
    r'離地 $h$ 的點發出的光在 $\dfrac{h+%s}{2}$ 處反射，最高反射點是鏡上端：$\dfrac{h+%s}{2}=%s$，$h=2(%s)-%s=%s$ m。這個最高可見點低於眼睛（%s m）：因為眼睛比鏡上端還高，他連自己的眼睛也看不見。%s m 是把鏡上端當作可見的最高點；%s m 是鏡上端與眼睛的平均高度。' % (dp(e), dp(e), dp(t), dp(t), dp(e), dp(high), dp(e), dp(t), dp((t + e) / 2)),
    r'Light from a point at height $h$ is reflected at $\dfrac{h+%s}{2}$; the highest reflection point is the upper edge: $\dfrac{h+%s}{2}=%s$, $h=2(%s)-%s=%s$ m. This highest visible point is below his eyes (%s m): as his eyes are higher than the upper edge, he cannot even see his own eyes. %s m takes the upper edge as the highest visible point; %s m is the mean of the upper edge and eye heights.' % (dp(e), dp(e), dp(t), dp(t), dp(e), dp(high), dp(e), dp(t), dp((t + e) / 2))))

# MC18 牆上可見闊度
w, a, D = 0.20, 0.40, 2.0
W = w * (a + D) / a
Q.append(mc(2,
    r'下圖為俯視圖（不按比例）。一名學生的眼睛 E 在一塊闊 %s m 的平面鏡的正前方 %s m。他身後有一幅與鏡平行的牆，牆與鏡相距 %s m。他從鏡中可看見這幅牆的闊度是多少？' % (dp(w), dp(a), sf(D, 2)),
    r'The figure shows a top view (not to scale). A student’s eye E is %s m directly in front of the centre of a plane mirror %s m wide. Behind him is a wall parallel to the mirror, %s m from the mirror. What width of the wall can he see in the mirror?' % (dp(a), dp(w), sf(D, 2)),
    '%s m' % sf(W, 2), ['%s m' % sf(w * D / a, 2), '%s m' % sf(w * (D - a) / a, 2), '%s m' % sf(w * (a + D) / D, 2)],
    r'$E^\prime$ 在鏡後 %s m，與牆相距 $%s+%s=%s$ m。相似三角形：$\dfrac{W}{%s}=\dfrac{%s}{%s}$，$W=%s$ m。%s m 是用牆與鏡的距離 %s m 代替 %s m；%s m 是誤用牆與眼的距離。' % (
        dp(a), dp(a), sf(D, 2), sf(a + D, 2), dp(w), sf(a + D, 2), dp(a), sf(W, 2), sf(w * D / a, 2), sf(D, 2), sf(a + D, 2), sf(w * (D - a) / a, 2)),
    r'$E^\prime$ is %s m behind the mirror and $%s+%s=%s$ m from the wall. Similar triangles: $\dfrac{W}{%s}=\dfrac{%s}{%s}$, $W=%s$ m. %s m uses the mirror–wall distance %s m instead of %s m; %s m wrongly uses the eye–wall distance.' % (
        dp(a), dp(a), sf(D, 2), sf(a + D, 2), dp(w), sf(a + D, 2), dp(a), sf(W, 2), sf(w * D / a, 2), sf(D, 2), sf(a + D, 2), sf(w * (D - a) / a, 2)),
    **figs(stripfig, w, a, D)))

# MC19 鏡沿牆平移
Q.append(mc(2,
    r'一名學生站在牆上一塊細小平面鏡前，從鏡中看見身後牆上的一段。學生不動，把鏡沿牆向右平移 10 cm。下列哪一項正確描述他在身後牆上看見的一段？',
    r'A student stands in front of a small plane mirror on a wall and sees part of the wall behind him in the mirror. The student stays still and the mirror is slid 10 cm to the right along the wall. Which of the following correctly describes the part of the wall behind him that he sees?',
    ('向右移動多於 10 cm，闊度不變', 'It shifts to the right by more than 10 cm; its width is unchanged'),
    [('向右移動 10 cm，闊度不變', 'It shifts to the right by 10 cm; its width is unchanged'),
     ('向左移動，闊度不變', 'It shifts to the left; its width is unchanged'),
     ('位置不變，闊度增加', 'Its position is unchanged; its width increases')],
    r'$E^\prime$ 位置不變。由 $E^\prime$ 經鏡兩端的直線一同向右移；身後的牆比鏡離 $E^\prime$ 更遠，所以在牆上移動的距離比 10 cm 大（按距離比例放大）。鏡闊度不變，所以看見的闊度不變。',
    r'$E^\prime$ does not move. The lines from $E^\prime$ through the mirror edges both swing to the right. The wall behind is farther from $E^\prime$ than the mirror, so the shift on the wall is larger than 10 cm (scaled by the ratio of distances). The mirror width is unchanged, so the width seen is unchanged.'))

# MC20 鏡上半部被遮
H, e = 1.72, 1.60
b, t = e / 2, (H + e) / 2
mid = (b + t) / 2
hi = 2 * mid - e
Q.append(mc(2,
    r'一名學生身高 %s m，眼睛離地 %s m。牆上一塊豎直平面鏡的下端離地 %s m，上端離地 %s m，剛好讓他看見全身。若用紙把鏡的上半部遮住，他在鏡中還能看見自己身體哪一部分？' % (dp(H), dp(e), dp(b), dp(t)),
    r'A student is %s m tall and his eyes are %s m above the floor. A vertical plane mirror on a wall has its lower edge %s m and upper edge %s m above the floor, so that he can just see his whole body. If the upper half of the mirror is covered with paper, which part of his body can he still see in the mirror?' % (dp(H), dp(e), dp(b), dp(t)),
    ('由腳至離地 %s m 的部分' % dp(hi), 'From his feet up to %s m above the floor' % dp(hi)),
    [('由頭頂至離地 %s m 的部分' % dp(hi), 'From the top of his head down to %s m above the floor' % dp(hi)),
     ('全身，只是像較暗', 'His whole body, but the image is dimmer'),
     ('由腳至離地 %s m 的部分' % dp(mid), 'From his feet up to %s m above the floor' % dp(mid))],
    r'未遮住的部分由 %s m 至 %s m。由腳（$h=0$）發出的光仍在 %s m 反射；最高可見點：$\dfrac{h+%s}{2}=%s$，$h=%s$ m。%s m 只是鏡中點的高度，不是身體上的點。' % (dp(b), dp(mid), dp(b), dp(e), dp(mid), dp(hi), dp(mid)),
    r'The uncovered part extends from %s m to %s m. Light from the feet ($h=0$) is still reflected at %s m; the highest visible point: $\dfrac{h+%s}{2}=%s$, $h=%s$ m. %s m is only the height of the middle of the mirror, not of a point on his body.' % (dp(b), dp(mid), dp(b), dp(e), dp(mid), dp(hi), dp(mid))))

# MC21 小孩用大人的鏡
b, e = 0.80, 1.05
low = 2 * b - e
Q.append(mc(2,
    r'一塊全身鏡的下端離地 %s m，是按一名成年人的身高安裝的。一名小孩的眼睛離地 %s m，站在鏡前。他在鏡中能看見自己身體離地最低多少的部分？' % (dp(b), dp(e)),
    r'A full-length mirror has its lower edge %s m above the floor, fitted for an adult. A child whose eyes are %s m above the floor stands in front of it. What is the lowest part of his body, measured from the floor, that he can see in the mirror?' % (dp(b), dp(e)),
    '%s m' % dp(low), ['%s m' % dp(b), '%s m' % dp(e - b), '%s m' % dp(b / 2)],
    r'$\dfrac{h+%s}{2}=%s$，$h=2(%s)-%s=%s$ m。他看不見離地 %s m 以下的部分，包括腳。%s m 是只計眼與鏡下端的高度差；%s m 是錯把鏡下端高度除以 2。' % (dp(e), dp(b), dp(b), dp(e), dp(low), dp(low), dp(e - b), dp(b / 2)),
    r'$\dfrac{h+%s}{2}=%s$, $h=2(%s)-%s=%s$ m. He cannot see anything below %s m, including his feet. %s m is just the difference between eye level and the lower edge; %s m wrongly halves the lower-edge height.' % (dp(e), dp(b), dp(b), dp(e), dp(low), dp(low), dp(e - b), dp(b / 2))))

# MC22 方格：眼睛由 E 移到 F
M, N, E, F = (4, 10), (7, 10), (2, 4), (8, 5)
pts22 = [('P', 9, 6, 'right'), ('Q', 1, 2, 'left'), ('R', 10, 3, 'right')]
s1, s2, s3 = see(M, N, E, (9, 6)), see(M, N, F, (10, 3)), see(M, N, F, (1, 2))
cor = ''.join(str(i + 1) for i, v in enumerate([s1, s2, s3]) if v)
Q.append(mc(2,
    TOPV_ZH + r'MN 是課室牆上的一塊平面鏡，P、Q 和 R 是三件細小的物件。一名學生的眼睛先在 E，後來移到 F。下列哪些敘述正確？\\(1) 眼睛在 E 時，能在鏡中看見 P。\\(2) 眼睛在 F 時，能在鏡中看見 R。\\(3) 眼睛在 F 時，能在鏡中看見 Q。',
    TOPV_EN + r'MN is a plane mirror on a classroom wall; P, Q and R are three small objects. A student’s eye is first at E and then moves to F. Which of the following statements are correct?\\(1) With the eye at E, P can be seen in the mirror.\\(2) With the eye at F, R can be seen in the mirror.\\(3) With the eye at F, Q can be seen in the mirror.',
    st(cor), st_wrong(cor),
    r'E 的像在鏡後 6 格，F 的像在鏡後 5 格。由像經 M、N 畫邊界線：E 的可見範圍包括 P 和 R；F 的可見範圍偏向左方，包括 Q 但不包括 R。所以 (1)、(3) 正確。',
    r'The image of E is 6 squares behind the mirror and that of F is 5 squares behind. Drawing boundary lines through M and N: the field of view from E contains P and R; that from F lies towards the left and contains Q but not R. So (1) and (3) are correct.',
    fig=gfig(11, 10, M, N, E, None, pts22, mpos=('above', 'above')).replace(END, eye_l(F[0] * 0.5, F[1] * 0.5, math.degrees(math.atan2(10 - F[1], 5.5 - F[0])), 'F') + END)))
assert cor == '13'

# MC23 方格：怎樣改變才看見 X
M, N, E, Xp = (0, 4), (0, 7), (5, 3), (2, 9)
assert not see(M, N, E, Xp)
okN = see(M, (0, 8), E, Xp); okM = see((0, 2), N, E, Xp)
okR = see(M, N, (7, 3), Xp); okU = see(M, N, (5, 5), Xp)
assert okN and not okM and not okR and not okU
Q.append(mc(2,
    TOPV_ZH + r'MN 是裝在房間左面牆上的平面鏡。一名學生的眼睛在 E，未能在鏡中看見細小物體 X 的像。下列哪一項改變（其他不變）可讓他看見 X 的像？',
    TOPV_EN + r'MN is a plane mirror on the left wall of a room. A student’s eye is at E and he cannot see the image of a small object X in the mirror. Which of the following changes (with everything else unchanged) would allow him to see the image of X?',
    ('把鏡的 N 端向上延長 1 格', 'Extend the mirror upwards by 1 square at end N'),
    [('把鏡的 M 端向下延長 2 格', 'Extend the mirror downwards by 2 squares at end M'),
     ('把眼睛向右移 2 格', 'Move the eye 2 squares to the right'),
     ('把眼睛向上移 2 格', 'Move the eye 2 squares upwards')],
    r'X 的像 $X^\prime$ 在鏡後 2 格。$E$ 與 $X^\prime$ 的連線與鏡所在直線相交於 N 上方約 0.3 格，所以把 N 端延長 1 格便可。眼睛向右或向上移，交點更高，仍在鏡外；延長 M 端無幫助。',
    r'The image $X^\prime$ is 2 squares behind the mirror. The line from E to $X^\prime$ meets the mirror line about 0.3 square above N, so extending end N by 1 square is enough. Moving the eye right or up raises the crossing point further; extending end M does not help.',
    fig=gfig(9, 10, M, N, E, None, [('X', 2, 9, 'right')], mpos=('left', 'left'))))

# MC24 貓走過的時間
w, a, D, v = 0.25, 0.50, 2.0, 0.50
Lc = w * (a + D) / a
tc = Lc / v
Q.append(mc(2,
    r'一塊闊 %s m 的平面鏡豎直地掛在牆上。一名學生的眼睛在鏡中央的正前方 %s m。一隻貓以 %s m s$^{-1}$ 的速率，沿一條與鏡平行、離鏡 %s m 的直線（在學生身後）走過。學生能在鏡中看見貓多少時間？' % (dp(w), dp(a), dp(v), sf(D, 2)),
    r'A plane mirror %s m wide hangs vertically on a wall. A student’s eye is %s m directly in front of the centre of the mirror. A cat walks behind the student at %s m s$^{-1}$ along a straight line parallel to the mirror and %s m from it. For how long can the student see the cat in the mirror?' % (dp(w), dp(a), dp(v), sf(D, 2)),
    '%s s' % sf(tc, 2), ['%s s' % sf(w * D / a / v, 2), '%s s' % sf(w * (D - a) / a / v, 2), '%s s' % sf(w / v, 2)],
    r'在離鏡 %s m 的直線上，可見的一段長 $%s\times\dfrac{%s+%s}{%s}=%s$ m。時間 $=\dfrac{%s}{%s}=%s$ s。%s s 漏了眼睛與鏡的距離；%s s 是用貓與眼的距離；%s s 只用鏡的闊度。' % (
        sf(D, 2), dp(w), dp(a), sf(D, 2), dp(a), dp(Lc), dp(Lc), dp(v), sf(tc, 2), sf(w * D / a / v, 2), sf(w * (D - a) / a / v, 2), sf(w / v, 2)),
    r'On the line %s m from the mirror, the visible stretch is $%s\times\dfrac{%s+%s}{%s}=%s$ m long. Time $=\dfrac{%s}{%s}=%s$ s. %s s omits the eye–mirror distance; %s s uses the cat–eye distance; %s s uses only the mirror width.' % (
        sf(D, 2), dp(w), dp(a), sf(D, 2), dp(a), dp(Lc), dp(Lc), dp(v), sf(tc, 2), sf(w * D / a / v, 2), sf(w * (D - a) / a / v, 2), sf(w / v, 2))))

# MC25 看見整張海報的最窄鏡
Wp, a, D = 2.4, 0.60, 3.0
wmin = Wp * a / (a + D)
Q.append(mc(2,
    r'一名顧客坐在牆上一塊平面鏡的正前方，眼睛與鏡相距 %s m。他身後有一幅與鏡平行的牆，與鏡相距 %s m，牆上有一張闊 %s m 的海報，海報的中央正對鏡的中央。要讓他在鏡中看見整張海報，鏡最少要多闊？' % (dp(a), sf(D, 2), sf(Wp, 2)),
    r'A customer sits directly in front of a plane mirror on a wall, with his eye %s m from the mirror. Behind him is a wall parallel to the mirror and %s m from it, on which hangs a poster %s m wide whose centre is directly opposite the centre of the mirror. What is the minimum width of the mirror for him to see the whole poster?' % (dp(a), sf(D, 2), sf(Wp, 2)),
    '%s m' % dp(wmin), ['%s m' % dp(Wp * a / D), '%s m' % dp(Wp / 2), '%s m' % dp(Wp * a / (D - a))],
    r'由 $E^\prime$（鏡後 %s m）連到海報兩端的直線在鏡面上截出所需闊度：$w=%s\times\dfrac{%s}{%s+%s}=%s$ m。%s m 錯用 $\dfrac{%s}{%s}$；%s m 是以為鏡要是海報的一半；%s m 錯用了眼與牆的距離。' % (
        dp(a), sf(Wp, 2), dp(a), dp(a), sf(D, 2), dp(wmin), dp(Wp * a / D), dp(a), sf(D, 2), dp(Wp / 2), dp(Wp * a / (D - a))),
    r'Lines from $E^\prime$ (%s m behind the mirror) to the ends of the poster cut the required width on the mirror: $w=%s\times\dfrac{%s}{%s+%s}=%s$ m. %s m wrongly uses $\dfrac{%s}{%s}$; %s m assumes half the poster width; %s m wrongly uses the eye–wall distance.' % (
        dp(a), sf(Wp, 2), dp(a), dp(a), sf(D, 2), dp(wmin), dp(Wp * a / D), dp(a), sf(D, 2), dp(Wp / 2), dp(Wp * a / (D - a)))))

# MC26 鏡太短：判斷
H, e, b, t = 1.70, 1.58, 0.82, 1.60
low, high = 2 * b - e, 2 * t - e
assert low > 0 and high < H and t - b < H / 2
Q.append(mc(2,
    r'一塊豎直平面鏡的下端離地 %s m，上端離地 %s m。一名學生身高 %s m，眼睛離地 %s m，站在鏡前。下列哪些敘述正確？\\(1) 他看不見自己的腳。\\(2) 他看不見自己的頭頂。\\(3) 無論把這塊鏡掛在甚麼高度，他都不能看見自己的全身。' % (dp(b), dp(t), dp(H), dp(e)),
    r'A vertical plane mirror has its lower edge %s m and its upper edge %s m above the floor. A student %s m tall, with eyes %s m above the floor, stands in front of it. Which of the following statements are correct?\\(1) He cannot see his feet.\\(2) He cannot see the top of his head.\\(3) Wherever this mirror is hung, he can never see his whole body in it.' % (dp(b), dp(t), dp(H), dp(e)),
    st('123'), st_wrong('123'),
    r'最低可見點 $2(%s)-%s=%s$ m $>0$，看不見腳；最高可見點 $2(%s)-%s=%s$ m $<%s$ m，看不見頭頂。鏡長 $%s$ m，少於身高的一半 %s m，所以掛在哪裏都不夠。' % (dp(b), dp(e), dp(low), dp(t), dp(e), dp(high), dp(H), dp(t - b), dp(H / 2)),
    r'Lowest visible point $2(%s)-%s=%s$ m $>0$: feet not seen. Highest visible point $2(%s)-%s=%s$ m $<%s$ m: top of head not seen. The mirror is $%s$ m long, less than half the height (%s m), so it is too short wherever it is hung.' % (dp(b), dp(e), dp(low), dp(t), dp(e), dp(high), dp(H), dp(t - b), dp(H / 2))))

# MC27 戴帽
H, e, hat = 1.68, 1.58, 0.12
top = H + hat
Q.append(mc(2,
    r'一名學生身高 %s m，眼睛離地 %s m。他戴上一頂高 %s m 的廚師帽，想在豎直的平面鏡中看見由帽頂至腳的全部。鏡最少要多長？' % (dp(H), dp(e), dp(hat)),
    r'A student is %s m tall with his eyes %s m above the floor. He puts on a chef’s hat %s m tall and wants to see everything from the top of the hat to his feet in a vertical plane mirror. What is the minimum length of the mirror?' % (dp(H), dp(e), dp(hat)),
    '%s m' % dp(top / 2), ['%s m' % dp(H / 2), '%s m' % dp(e / 2), '%s m' % dp(top)],
    r'帽頂離地 $%s+%s=%s$ m。鏡下端在 $\dfrac{%s}{2}$，上端在 $\dfrac{%s+%s}{2}$，長度 $=\dfrac{%s}{2}=%s$ m。%s m 漏了帽；%s m 是眼高的一半（鏡下端的高度）。' % (dp(H), dp(hat), dp(top), dp(e), dp(top), dp(e), dp(top), dp(top / 2), dp(H / 2), dp(e / 2)),
    r'The top of the hat is $%s+%s=%s$ m above the floor. The lower edge is at $\dfrac{%s}{2}$ and the upper edge at $\dfrac{%s+%s}{2}$, so the length $=\dfrac{%s}{2}=%s$ m. %s m ignores the hat; %s m is half the eye level (the lower-edge height).' % (dp(H), dp(hat), dp(top), dp(e), dp(top), dp(e), dp(top), dp(top / 2), dp(H / 2), dp(e / 2))))

# MC28 方格：便利店防盜鏡
M, N, E = (6, 9), (9, 9), (2, 1)
pts28 = [('P', 4, 7, 'left'), ('Q', 11, 6, 'right'), ('R', 12, 2, 'right')]
cor = combo(vis_list(M, N, E, pts28))
Q.append(mc(2,
    TOPV_ZH + r'一間便利店的牆上裝有平面鏡 MN，收銀員的眼睛在 E。P、Q 和 R 是店內三個貨架的位置。收銀員能在鏡中看見哪些貨架？\\(1) P\\(2) Q\\(3) R',
    TOPV_EN + r'A plane mirror MN is fixed on a wall of a convenience store. The cashier’s eye is at E. P, Q and R are the positions of three shelves in the store. Which shelves can the cashier see in the mirror?\\(1) P\\(2) Q\\(3) R',
    st(cor), st_wrong(cor),
    r'E 的像 $E^\prime$ 在鏡後 8 格，即在 E 的正上方 16 格。由 $E^\prime$ 經 M、N 的邊界線向右下方伸展，Q 和 R 在範圍內；P 雖然離鏡較近，但在範圍外。',
    r'The image $E^\prime$ is 8 squares behind the mirror, i.e. 16 squares directly above E. The boundary lines from $E^\prime$ through M and N spread down to the right and enclose Q and R; P, although closer to the mirror, lies outside.',
    fig=gfig(13, 9, M, N, E, None, pts28, mpos=('above', 'above'))))
assert cor == '23'

# MC29 眼睛後退
w, a1, a2, D = 0.30, 0.50, 1.00, 2.0
W1, W2 = w * (a1 + D) / a1, w * (a2 + D) / a2
Q.append(mc(2,
    r'一名學生站在一塊闊 %s m 的平面鏡正前方 %s m，從鏡中看見身後牆上闊 %s m 的一段；牆與鏡平行，相距 %s m。若他沿垂直於鏡面的方向後退至離鏡 %s m，他從鏡中可看見牆的闊度變成多少？' % (dp(w), dp(a1), sf(W1, 2), sf(D, 2), dp(a2)),
    r'A student stands %s m directly in front of a plane mirror %s m wide and sees a %s m wide part of the wall behind him; the wall is parallel to the mirror and %s m from it. If he moves back, perpendicular to the mirror, until he is %s m from it, what width of the wall can he now see?' % (dp(a1), dp(w), sf(W1, 2), sf(D, 2), dp(a2)),
    '%s m' % sf(W2, 2), ['%s m' % sf(W1, 2), '%s m' % sf(W1 * 2, 2), '%s m' % sf(W1 / 2, 2)],
    r'$W=w\times\dfrac{a+D}{a}=%s\times\dfrac{%s+%s}{%s}=%s$ m。後退令可見範圍變窄，但不是剛好減半（%s m），因為 $\dfrac{a+D}{a}$ 不與 $a$ 成反比。' % (dp(w), dp(a2), sf(D, 2), dp(a2), sf(W2, 2), sf(W1 / 2, 2)),
    r'$W=w\times\dfrac{a+D}{a}=%s\times\dfrac{%s+%s}{%s}=%s$ m. Moving back narrows the view, but not to exactly half (%s m), because $\dfrac{a+D}{a}$ is not inversely proportional to $a$.' % (dp(w), dp(a2), sf(D, 2), dp(a2), sf(W2, 2), sf(W1 / 2, 2))))

# MC30 坐下時最低可見點
b, es = 0.75, 1.10
low = 2 * b - es
Q.append(mc(2,
    r'一塊全身鏡的下端離地 %s m。一名學生坐在鏡前的椅上，眼睛離地 %s m。他在鏡中能看見的最低點離地多高？' % (dp(b), dp(es)),
    r'The lower edge of a full-length mirror is %s m above the floor. A student sits on a chair in front of it with his eyes %s m above the floor. How high above the floor is the lowest point he can see in the mirror?' % (dp(b), dp(es)),
    '%s m' % dp(low), ['%s m' % dp(b), '%s m' % dp(es - b), '%s m' % dp(es / 2)],
    r'$\dfrac{h+%s}{2}=%s$，$h=%s$ m，他看不見腳。%s m 是眼與鏡下端的高度差；%s m 是看見腳所需的鏡下端高度。' % (dp(es), dp(b), dp(low), dp(es - b), dp(es / 2)),
    r'$\dfrac{h+%s}{2}=%s$, $h=%s$ m, so he cannot see his feet. %s m is the height difference between eye and lower edge; %s m is the lower-edge height needed to see the feet.' % (dp(es), dp(b), dp(low), dp(es - b), dp(es / 2))))

# MC31 方格：牆角的鏡
M, N, E = (8, 9), (11, 6), (9, 1)
pts31 = [('P', 2, 8, 'above'), ('Q', 3, 1, 'below'), ('R', 10, 4, 'right')]
cor = combo(vis_list(M, N, E, pts31))
Q.append(mc(2,
    TOPV_ZH + r'一間房間的牆角斜放了一塊平面鏡 MN。一名學生的眼睛在 E，P、Q 和 R 是三件細小的物體。下列哪些物體的像能被他在鏡中看見？（假設沒有東西阻擋光線。）\\(1) P\\(2) Q\\(3) R',
    TOPV_EN + r'A plane mirror MN is placed slanting across a corner of a room. A student’s eye is at E. P, Q and R are three small objects. The images of which objects can he see in the mirror? (Assume nothing blocks the light.)\\(1) P\\(2) Q\\(3) R',
    st(cor), st_wrong(cor),
    r'把 E 對 MN 反射得 $E^\prime$（在鏡後，E 至鏡的垂線延長同樣距離）。由 $E^\prime$ 經 M、N 的邊界線之間只有 P；Q 和 R 都在範圍外。注意 R 雖然很近鏡，仍然看不見。',
    r'Reflect E in MN to get $E^\prime$ behind the mirror (along the perpendicular, the same distance behind). Between the boundary lines from $E^\prime$ through M and N lies only P; Q and R are outside. Note that R cannot be seen even though it is close to the mirror.',
    fig=gfig(12, 9, M, N, E, None, pts31, mpos=('above', 'right'))))
assert cor == '1'

# MC32 由最低可見點推眼高
b, low = 0.78, 0.06
e = 2 * b - low
Q.append(mc(2,
    r'一名學生站在一塊豎直的平面鏡前，鏡的下端離地 %s m。他發現在鏡中能看見的最低點是自己褲管上離地 %s m 的一點。他的眼睛離地多高？' % (dp(b), dp(low)),
    r'A student stands in front of a vertical plane mirror whose lower edge is %s m above the floor. He finds that the lowest point he can see in the mirror is a point on his trousers %s m above the floor. How high above the floor are his eyes?' % (dp(b), dp(low)),
    '%s m' % dp(e), ['%s m' % dp(b + low), '%s m' % dp(2 * b), '%s m' % dp(2 * b + low)],
    r'$\dfrac{%s+e}{2}=%s$，$e=2(%s)-%s=%s$ m。%s m 是把兩高度相加；%s m 是漏減 %s m。' % (dp(low), dp(b), dp(b), dp(low), dp(e), dp(b + low), dp(2 * b), dp(low)),
    r'$\dfrac{%s+e}{2}=%s$, $e=2(%s)-%s=%s$ m. %s m simply adds the two heights; %s m forgets to subtract %s m.' % (dp(low), dp(b), dp(b), dp(low), dp(e), dp(b + low), dp(2 * b), dp(low))))

# MC33 方格：哪兩人能互相看見
M, N = (4, 8), (6, 8)
pp = {'P': (1, 5), 'Q': (10, 4), 'R': (3, 2), 'S': (8, 6)}
pairs = [('P', 'Q'), ('P', 'R'), ('Q', 'S'), ('R', 'S')]
okp = [pr for pr in pairs if see(M, N, pp[pr[0]], pp[pr[1]])]
assert okp == [('P', 'Q')]
L33 = nextlet()
popt = [('P 和 Q', 'P and Q')] + [('%s 和 %s' % pr, '%s and %s' % pr) for pr in pairs[1:]]
Q.append(mc(2,
    TOPV_ZH + r'MN 是健身室牆上的一塊平面鏡，P、Q、R 和 S 是四名學生的眼睛位置。下列哪兩名學生能在鏡中看見對方的眼睛？',
    TOPV_EN + r'MN is a plane mirror on a wall of a gym. P, Q, R and S are the positions of the eyes of four students. Which two students can see each other’s eyes in the mirror?',
    popt[0], popt[1:],
    r'以 P 為例：P 的像在鏡後 3 格，由像經 M、N 的邊界線之間有 Q，所以 P 與 Q 能互相看見（光路可逆）。其他各對的連線（一人至另一人的像）都不經過鏡面 MN。',
    r'Take P: its image is 3 squares behind the mirror, and the boundary lines from it through M and N enclose Q, so P and Q can see each other (reversibility of light). For the other pairs, the line from one student to the image of the other does not pass through MN.',
    letter=L33, fig=gfig(11, 8, M, N, None, 90, [(k, v[0], v[1], 'below') for k, v in pp.items()], mpos=('above', 'above'), eye_on=False)))

# MC34 看見天花板燈：鏡上端要多高
e, d1, h, d2 = 1.60, 2.0, 2.80, 1.0
ref = e + (h - e) * d1 / (d1 + d2)
Q.append(mc(2,
    r'一名學生站在離牆 %s m 處，眼睛離地 %s m，望向牆上一塊豎直的平面鏡。在他與牆之間、離牆 %s m 的天花板上有一盞燈，燈離地 %s m。要讓他在鏡中看見這盞燈，鏡的上端最少要離地多高？' % (sf(d1, 2), dp(e), sf(d2, 2), dp(h)),
    r'A student stands %s m from a wall with his eyes %s m above the floor, looking at a vertical plane mirror on the wall. A lamp on the ceiling, between him and the wall, is %s m from the wall and %s m above the floor. What is the minimum height of the upper edge of the mirror above the floor for him to see the lamp in the mirror?' % (sf(d1, 2), dp(e), sf(d2, 2), dp(h)),
    '%s m' % dp(ref), ['%s m' % dp((e + h) / 2), '%s m' % dp(h), '%s m' % dp(e + (h - e) * d2 / (d1 + d2))],
    r'燈的像在牆後 %s m、離地 %s m。眼睛與燈的像的連線在牆上的高度：$%s+(%s-%s)\times\dfrac{%s}{%s+%s}=%s$ m。%s m 是兩者的平均高度（只適用於燈與眼離牆一樣遠）；%s m 是把兩個距離對調。' % (
        sf(d2, 2), dp(h), dp(e), dp(h), dp(e), sf(d1, 2), sf(d1, 2), sf(d2, 2), dp(ref), dp((e + h) / 2), dp(e + (h - e) * d2 / (d1 + d2))),
    r'The image of the lamp is %s m behind the wall and %s m high. The line from the eye to this image meets the wall at a height $%s+(%s-%s)\times\dfrac{%s}{%s+%s}=%s$ m. %s m is the mean height (only valid if lamp and eye were equally far from the wall); %s m interchanges the two distances.' % (
        sf(d2, 2), dp(h), dp(e), dp(h), dp(e), sf(d1, 2), sf(d1, 2), sf(d2, 2), dp(ref), dp((e + h) / 2), dp(e + (h - e) * d2 / (d1 + d2)))))

# MC35 方格：巴士司機的車廂鏡
M, N, E = (4, 11), (6, 11), (3, 8)
pts35 = [('P', 7, 3, 'right'), ('Q', 4, 1, 'right'), ('R', 6, 7, 'right')]
v35 = vis_list(M, N, E, pts35)
cor = combo(v35)
Q.append(mc(2,
    TOPV_ZH + r'圖中是一輛小巴車廂的俯視圖（車頭向上）。司機的眼睛在 E，車頭上方裝有平面鏡 MN，讓司機看見車廂內的乘客。P、Q 和 R 是三名乘客的位置。司機能在鏡中看見哪些乘客？\\(1) P\\(2) Q\\(3) R',
    TOPV_EN + r'The figure is a top view of the passenger compartment of a minibus (front of the bus at the top). The driver’s eye is at E. A plane mirror MN is fixed at the front so that the driver can see the passengers. P, Q and R are the positions of three passengers. Which passengers can the driver see in the mirror?\\(1) P\\(2) Q\\(3) R',
    st(cor), st_wrong(cor),
    r'E 的像 $E^\prime$ 在 E 的正上方、鏡後 3 格。由 $E^\prime$ 經 M 及 N 的邊界線向右下方張開，%s 在兩線之間。' % ('、'.join(v35)),
    r'The image $E^\prime$ is directly above E, 3 squares behind the mirror. The boundary lines from $E^\prime$ through M and N open out downwards to the right and enclose %s.' % (' and '.join(v35)),
    fig=gfig(8, 11, M, N, E, None, pts35, mpos=('above', 'above'))))

# MC36 牆離鏡加倍
w, a, D1 = 0.24, 0.60, 1.8
D2 = 2 * D1
W1, W2 = w * (a + D1) / a, w * (a + D2) / a
Q.append(mc(2,
    r'一名學生的眼睛在一塊闊 %s m 的平面鏡正前方 %s m，從鏡中看見身後一塊與鏡平行、離鏡 %s m 的屏風，可看見的一段闊 %s m。若把屏風移到離鏡 %s m 處（仍與鏡平行），他可看見屏風的闊度是多少？' % (dp(w), dp(a), sf(D1, 2), sf(W1, 2), sf(D2, 2)),
    r'A student’s eye is %s m directly in front of a plane mirror %s m wide. In the mirror he sees a %s m wide part of a screen behind him, parallel to the mirror and %s m from it. If the screen is moved to %s m from the mirror (still parallel), what width of the screen can he see?' % (dp(a), dp(w), sf(W1, 2), sf(D1, 2), sf(D2, 2)),
    '%s m' % sf(W2, 2), ['%s m' % sf(2 * W1, 2), '%s m' % sf(W1, 2), '%s m' % sf(w * D2 / a, 2)],
    r'$W=%s\times\dfrac{%s+%s}{%s}=%s$ m。闊度與 $(a+D)$ 成正比，不是與 $D$ 成正比，所以不是加倍（%s m）。%s m 漏了眼與鏡的距離。' % (dp(w), dp(a), sf(D2, 2), dp(a), sf(W2, 2), sf(2 * W1, 2), sf(w * D2 / a, 2)),
    r'$W=%s\times\dfrac{%s+%s}{%s}=%s$ m. The width is proportional to $(a+D)$, not to $D$, so it does not double (%s m). %s m leaves out the eye–mirror distance.' % (dp(w), dp(a), sf(D2, 2), dp(a), sf(W2, 2), sf(2 * W1, 2), sf(w * D2 / a, 2))))

# MC37 方格：升降機大堂，眼睛由 E 移到 F
M, N, E, F = (10, 2), (10, 5), (3, 6), (6, 1)
Pp, Qp, Rp = (2, 1), (7, 7), (5, 2)
s1, s2, s3 = see(M, N, E, Pp), see(M, N, F, Qp), see(M, N, F, Rp)
cor = ''.join(str(i + 1) for i, v in enumerate([s1, s2, s3]) if v)
Q.append(mc(2,
    TOPV_ZH + r'升降機大堂的右面牆上裝有平面鏡 MN，P、Q 和 R 是三件細小的物體。一名學生的眼睛先在 E，然後移到 F。下列哪些敘述正確？\\(1) 眼睛在 E 時，能在鏡中看見 P。\\(2) 眼睛在 F 時，能在鏡中看見 Q。\\(3) 眼睛在 F 時，能在鏡中看見 R。',
    TOPV_EN + r'A plane mirror MN is fixed on the right wall of a lift lobby. P, Q and R are three small objects. A student’s eye is first at E and then moves to F. Which of the following statements are correct?\\(1) With the eye at E, P can be seen in the mirror.\\(2) With the eye at F, Q can be seen in the mirror.\\(3) With the eye at F, R can be seen in the mirror.',
    st(cor), st_wrong(cor),
    r'E 的像在鏡後 7 格，F 的像在鏡後 4 格。分別由像經 M、N 畫邊界線：由 E 看，P 在範圍內；由 F 看，範圍向上張開，Q 在範圍內，R 不在。',
    r'The image of E is 7 squares behind the mirror and that of F is 4 squares behind it. Drawing the boundary lines through M and N from each image: from E, P is inside; from F the field opens upwards and contains Q but not R.',
    fig=gfig(10, 8, M, N, E, None, [('P', 2, 1, 'below'), ('Q', 7, 7, 'above'), ('R', 5, 2, 'above')], mpos=('right', 'right')).replace(END, eye_l(F[0] * 0.5, F[1] * 0.5, math.degrees(math.atan2(3.5 - F[1], 10 - F[0])), 'F') + END)))
assert cor == '12'

# MC38 判斷：概念
Q.append(mc(2,
    r'一名學生望向牆上一塊平面鏡。下列哪些敘述正確？\\(1) 眼睛移近鏡面，可見範圍會變大。\\(2) 物體只要移近鏡面，眼睛便一定能在鏡中看見它。\\(3) 換上一塊較闊的鏡（中心不變），可見範圍會變大。',
    r'A student looks into a plane mirror on a wall. Which of the following statements are correct?\\(1) If the eye moves closer to the mirror, the field of view becomes larger.\\(2) An object can always be seen in the mirror as long as it is moved close enough to the mirror.\\(3) If a wider mirror (with the same centre) is used, the field of view becomes larger.',
    st('13'), st_wrong('13'),
    r'眼睛移近，$E^\prime$ 也移近鏡，經鏡兩端的邊界線張開的角度變大，(1) 正確。可見範圍由眼睛和鏡決定，物體移近但在範圍外仍看不見，(2) 錯。鏡較闊，邊界線張得更開，(3) 正確。',
    r'When the eye moves closer, $E^\prime$ also moves closer and the boundary lines through the mirror edges open out at a larger angle, so (1) is correct. The field of view is fixed by the eye and the mirror; an object outside it is not seen however close it is, so (2) is wrong. A wider mirror spreads the boundary lines further apart, so (3) is correct.'))

# MC39 方格：看見 O 的眼睛位置在牆上的哪一段
M, N, O = (5, 8), (7, 8), (6, 6)
# 觀察者沿 y=2 移動，看見 O 的 x 範圍
Oi = reflect(M, N, O)
xl = Oi[0] + (M[0] - Oi[0]) * (2 - Oi[1]) / (M[1] - Oi[1])
xr = Oi[0] + (N[0] - Oi[0]) * (2 - Oi[1]) / (N[1] - Oi[1])
labs = [('A', 1), ('B', 3), ('C', 5), ('D', 9), ('F', 11)]
inside = [k for k, x in labs if xl < x < xr]
assert inside == ['B', 'C', 'D']
line39 = r'\draw[dashed] (0,1) -- (6,1);'
Q.append(mc(2,
    TOPV_ZH + r'MN 是走廊牆上的一塊平面鏡，O 是一個細小的滅火筒。一名學生沿虛線行走，A、B、C、D 和 F 是虛線上的五點。他的眼睛在哪些點時，能在鏡中看見 O？',
    TOPV_EN + r'MN is a plane mirror on a corridor wall and O is a small fire extinguisher. A student walks along the dashed line, on which A, B, C, D and F are five points. At which of these points can his eye see O in the mirror?',
    ('只有 B、C 和 D', 'B, C and D only'),
    [('只有 C', 'C only'), ('只有 C 和 D', 'C and D only'), ('A、B、C、D 和 F', 'A, B, C, D and F')],
    r'用光路可逆：先找 O 的像 $O^\prime$（鏡後 2 格），由 $O^\prime$ 經 M、N 畫邊界線，與虛線相交於 A 與 B 之間及 D 與 F 之間，所以 B、C、D 都在範圍內。',
    r'Use reversibility: find the image $O^\prime$ (2 squares behind the mirror). Boundary lines from $O^\prime$ through M and N cross the dashed line between A and B and between D and F, so B, C and D are inside the field.',
    fig=gfig(12, 8, M, N, None, 90, [('O', 6, 6, 'right')] + [(k, x, 2, 'below') for k, x in labs], mpos=('above', 'above'), eye_on=False, extra=line39)))

# MC40 學生橫移，可見範圍的移動
w, a, D, sft = 0.30, 0.50, 2.0, 0.20
shift = sft * D / a
Q.append(mc(2,
    r'一名學生站在一塊平面鏡前 %s m，從鏡中看見身後一幅與鏡平行、離鏡 %s m 的牆的一段。若他沿與鏡平行的方向向右移 %s m，他在牆上看見的一段會怎樣移動？' % (dp(a), sf(D, 2), dp(sft)),
    r'A student stands %s m in front of a plane mirror and sees part of a wall behind him, parallel to the mirror and %s m from it. If he moves %s m to the right, parallel to the mirror, how does the part of the wall he sees move?' % (dp(a), sf(D, 2), dp(sft)),
    ('向左移 %s m' % dp(shift), 'It moves %s m to the left' % dp(shift)),
    [('向右移 %s m' % dp(shift), 'It moves %s m to the right' % dp(shift)),
     ('向左移 %s m' % dp(sft), 'It moves %s m to the left' % dp(sft)),
     ('向左移 %s m' % dp(sft * (a + D) / a), 'It moves %s m to the left' % dp(sft * (a + D) / a))],
    r'$E^\prime$ 隨學生向右移 %s m。以鏡的一端為支點，由 $E^\prime$ 經該端的直線在鏡後 %s m 處移動 %s m，在鏡前 %s m 處便向相反方向移動 $%s\times\dfrac{%s}{%s}=%s$ m，即向左。' % (dp(sft), dp(a), dp(sft), sf(D, 2), dp(sft), sf(D, 2), dp(a), dp(shift)),
    r'$E^\prime$ moves %s m to the right with the student. Each boundary line pivots about a mirror edge: it moves %s m at %s m behind the mirror, so at %s m in front it moves the opposite way by $%s\times\dfrac{%s}{%s}=%s$ m, i.e. to the left.' % (dp(sft), dp(sft), dp(a), sf(D, 2), dp(sft), sf(D, 2), dp(a), dp(shift))))

# =====================================================================
# MC（難）
# =====================================================================
# MC41 經過的人：眼睛的可見位置範圍與時間
w, a, D, v = 0.40, 1.0, 3.0, 0.80
Lr = w * (D + a) / D
tr = Lr / v
Q.append(mc(3,
    r'一張海報 O 貼在一幅牆上。對面牆上有一塊闊 %s m 的平面鏡，鏡與海報所在的牆平行，相距 %s m，海報正對鏡的中央。一名學生以 %s m s$^{-1}$ 沿一條與鏡平行、離鏡 %s m 的直線走過。他能在鏡中看見海報 O 多少時間？（海報可視為一點，學生的頭不會擋住光線。）' % (dp(w), sf(D, 2), dp(v), sf(a, 2)),
    r'A poster O is stuck on a wall. On the opposite wall is a plane mirror %s m wide; the mirror is parallel to the poster’s wall, %s m from it, and the poster is directly opposite the centre of the mirror. A student walks at %s m s$^{-1}$ along a straight line parallel to the mirror and %s m from it. For how long can he see the poster O in the mirror? (Treat the poster as a point; the student’s head does not block the light.)' % (dp(w), sf(D, 2), dp(v), sf(a, 2)),
    '%s s' % sf(tr, 2), ['%s s' % sf(w * (a + D) / a / v, 2), '%s s' % sf(w / v, 2), '%s s' % sf(w * a / D / v, 2)],
    r'光路可逆：學生能看見 O，即他的眼睛在 O 的可見範圍內。$O^\prime$ 在鏡後 %s m，在離鏡 %s m 處範圍闊 $%s\times\dfrac{%s+%s}{%s}=%s$ m，時間 $=\dfrac{%s}{%s}=%s$ s。%s s 是錯把眼睛當作像點。' % (
        sf(D, 2), sf(a, 2), dp(w), sf(D, 2), sf(a, 2), sf(D, 2), sf(Lr, 3), sf(Lr, 3), dp(v), sf(tr, 2), sf(w * (a + D) / a / v, 2)),
    r'By reversibility the student sees O when his eye is inside the field of view of O. $O^\prime$ is %s m behind the mirror; at %s m in front the field is $%s\times\dfrac{%s+%s}{%s}=%s$ m wide, so the time $=\dfrac{%s}{%s}=%s$ s. %s s wrongly uses the eye as the image point.' % (
        sf(D, 2), sf(a, 2), dp(w), sf(D, 2), sf(a, 2), sf(D, 2), sf(Lr, 3), sf(Lr, 3), dp(v), sf(tr, 2), sf(w * (a + D) / a / v, 2))))

# MC42 看見朋友全身
Hf, d1, d2 = 1.70, 1.0, 3.0
Lf = Hf * d1 / (d1 + d2)
Q.append(mc(3,
    r'一名學生站在一塊豎直平面鏡前 %s m。他的朋友身高 %s m，站在他身後，與鏡相距 %s m。要讓學生在鏡中看見朋友的全身，鏡最少要多長？' % (sf(d1, 2), dp(Hf), sf(d2, 2)),
    r'A student stands %s m in front of a vertical plane mirror. His friend, %s m tall, stands behind him, %s m from the mirror. What is the minimum length of the mirror for the student to see his friend’s whole body in it?' % (sf(d1, 2), dp(Hf), sf(d2, 2)),
    '%s m' % dp(Lf), ['%s m' % dp(Hf / 2), '%s m' % dp(Hf * d1 / d2), '%s m' % dp(Hf * d2 / (d1 + d2))],
    r'朋友的像在鏡後 %s m，與學生的眼睛相距 $%s+%s=%s$ m。由眼睛連到像頭頂和腳的兩條線在鏡面上截出的長度：$%s\times\dfrac{%s}{%s}=%s$ m。%s m 只適用於看自己（距離比為 $\tfrac{1}{2}$）。' % (
        sf(d2, 2), sf(d1, 2), sf(d2, 2), sf(d1 + d2, 2), dp(Hf), sf(d1, 2), sf(d1 + d2, 2), dp(Lf), dp(Hf / 2)),
    r'The friend’s image is %s m behind the mirror, $%s+%s=%s$ m from the student’s eye. The lines from the eye to the top and bottom of the image cut a length $%s\times\dfrac{%s}{%s}=%s$ m on the mirror. %s m applies only to seeing oneself (distance ratio $\tfrac{1}{2}$).' % (
        sf(d2, 2), sf(d1, 2), sf(d2, 2), sf(d1 + d2, 2), dp(Hf), sf(d1, 2), sf(d1 + d2, 2), dp(Lf), dp(Hf / 2))))

# MC43 地板上最近可見點
e, d, b = 1.60, 1.20, 0.40
xn = b * d / (e - b)
Q.append(mc(3,
    r'一名學生站在離牆 %s m 處，眼睛離地 %s m，望向牆上一塊豎直的平面鏡，鏡的下端離地 %s m。他在鏡中看見地板的像。在他與牆之間的地板上，最近牆而又能被他在鏡中看見的一點離牆多遠？' % (dp(d), dp(e), dp(b)),
    r'A student stands %s m from a wall with his eyes %s m above the floor, looking at a vertical plane mirror on the wall whose lower edge is %s m above the floor. He sees the image of the floor in the mirror. How far from the wall is the point on the floor between him and the wall that is closest to the wall and can still be seen in the mirror?' % (dp(d), dp(e), dp(b)),
    '%s m' % dp(xn), ['%s m' % dp(b * d / e), '%s m' % dp(2 * b), '%s m' % dp(d * b / (e + b))],
    r'離牆 $x$ 的地板點的像在牆後 $x$、離地 0。眼睛與像的連線在牆上的高度為 $%s\times\dfrac{x}{%s+x}$。令它等於鏡下端 %s m：$\dfrac{%s x}{%s+x}=%s$，$x=%s$ m。比這點更近牆的地板點，反射點會低於鏡的下端。' % (dp(e), dp(d), dp(b), dp(e), dp(d), dp(b), dp(xn)),
    r'The image of a floor point $x$ from the wall is $x$ behind the wall at floor level. The line from the eye to it meets the wall at height $%s\times\dfrac{x}{%s+x}$. Setting this equal to the lower edge %s m: $\dfrac{%s x}{%s+x}=%s$, $x=%s$ m. For floor points closer to the wall the reflection point would be below the lower edge.' % (dp(e), dp(d), dp(b), dp(e), dp(d), dp(b), dp(xn))))

# MC44 平放的鏡：天花板上的可見範圍
wf, ef, C = 0.40, 1.60, 2.80
Wc = wf * (ef + C) / ef
Q.append(mc(3,
    r'一塊闊 %s m 的平面鏡平放在地上，反射面向上。一名學生俯身，眼睛在鏡中央正上方 %s m 處。天花板離地 %s m。他在鏡中可看見天花板上多闊的一段？' % (dp(wf), dp(ef), dp(C)),
    r'A plane mirror %s m wide lies flat on the floor with its reflecting surface facing up. A student bends over with his eye %s m directly above the centre of the mirror. The ceiling is %s m above the floor. What width of the ceiling can he see in the mirror?' % (dp(wf), dp(ef), dp(C)),
    '%s m' % dp(Wc), ['%s m' % dp(wf * C / ef), '%s m' % dp(wf * (C - ef) / ef), '%s m' % dp(wf * C / (ef + C))],
    r'$E^\prime$ 在地板下 %s m，與天花板相距 $%s+%s=%s$ m。相似三角形：$W=%s\times\dfrac{%s}{%s}=%s$ m。%s m 錯用天花板高度 %s m 代替 %s m。' % (dp(ef), dp(ef), dp(C), dp(ef + C), dp(wf), dp(ef + C), dp(ef), dp(Wc), dp(wf * C / ef), dp(C), dp(ef + C)),
    r'$E^\prime$ is %s m below the floor and $%s+%s=%s$ m from the ceiling. Similar triangles: $W=%s\times\dfrac{%s}{%s}=%s$ m. %s m wrongly uses the ceiling height %s m instead of %s m.' % (dp(ef), dp(ef), dp(C), dp(ef + C), dp(wf), dp(ef + C), dp(ef), dp(Wc), dp(wf * C / ef), dp(C), dp(ef + C))))

# MC45 穿厚底鞋（整個人升高）
H0, e0, heel, b, t = 1.65, 1.55, 0.07, 0.80, 1.62
low0, high0 = 2 * b - e0, 2 * t - e0
e1, H1 = e0 + heel, H0 + heel
low1, high1 = 2 * b - e1, 2 * t - e1
assert low0 > 0 and high0 > H0 and low1 < 0 and high1 < H1
Q.append(mc(3,
    r'一塊豎直平面鏡的下端離地 %s m，上端離地 %s m。一名學生赤腳時身高 %s m，眼睛離地 %s m。她穿上一雙鞋底厚 %s m 的厚底鞋（可視為整個人升高了這個高度）後再站在鏡前。下列哪些敘述正確？\\(1) 赤腳時，她看不見自己的腳。\\(2) 穿鞋後，她看得見自己的鞋底。\\(3) 穿鞋後，她仍看得見自己的頭頂。' % (dp(b), dp(t), dp(H0), dp(e0), dp(heel)),
    r'A vertical plane mirror has its lower edge %s m and upper edge %s m above the floor. A student is %s m tall barefoot, with eyes %s m above the floor. She then wears platform shoes with soles %s m thick (so her whole body can be taken as raised by this amount) and stands in front of the mirror again. Which of the following statements are correct?\\(1) Barefoot, she cannot see her feet.\\(2) Wearing the shoes, she can see the soles of her shoes.\\(3) Wearing the shoes, she can still see the top of her head.' % (dp(b), dp(t), dp(H0), dp(e0), dp(heel)),
    st('12'), st_wrong('12'),
    r'赤腳：最低可見點 $2(%s)-%s=%s$ m $>0$，看不見腳，(1) 對。穿鞋：眼高 %s m，最低可見點 $2(%s)-%s<0$，連地面也看得見，(2) 對；最高可見點 $2(%s)-%s=%s$ m，但頭頂已在 %s m，(3) 錯。' % (dp(b), dp(e0), dp(low0), dp(e1), dp(b), dp(e1), dp(t), dp(e1), dp(high1), dp(H1)),
    r'Barefoot: lowest visible point $2(%s)-%s=%s$ m $>0$, so her feet cannot be seen; (1) is correct. With shoes: eye level %s m, lowest visible point $2(%s)-%s<0$, so even the floor is seen; (2) is correct. Highest visible point $2(%s)-%s=%s$ m, but her head is now at %s m; (3) is wrong.' % (dp(b), dp(e0), dp(low0), dp(e1), dp(b), dp(e1), dp(t), dp(e1), dp(high1), dp(H1))))

# MC46 眼睛不在鏡中央正前方
w, a, D, ex = 0.30, 0.50, 1.50, -0.20
xl = ex + (0 - ex) * (a + D) / a
xr = ex + (w - ex) * (a + D) / a
Q.append(mc(3,
    r'下圖為俯視圖（不按比例）。一塊闊 %s m 的平面鏡掛在牆上，鏡的左端為 M。一名學生的眼睛 E 在鏡前 %s m，並在 M 的左方 %s m。他身後有一幅與鏡平行、離鏡 %s m 的牆。以牆上正對 M 的一點為起點，他在鏡中看見的一段牆在哪裏？' % (dp(w), dp(a), dp(-ex), dp(D)),
    r'The figure shows a top view (not to scale). A plane mirror %s m wide hangs on a wall; its left end is M. A student’s eye E is %s m in front of the mirror and %s m to the left of M. Behind him is a wall parallel to the mirror and %s m from it. Measured from the point on this wall directly opposite M, where is the part of the wall he sees in the mirror?' % (dp(w), dp(a), dp(-ex), dp(D)),
    ('在該點右方 %s m 至 %s m 之間' % (dp(xl), dp(xr)), 'Between %s m and %s m to the right of that point' % (dp(xl), dp(xr))),
    [('在該點右方 0 至 %s m 之間' % dp(xr - xl), 'Between 0 and %s m to the right of that point' % dp(xr - xl)),
     ('在該點左方 %s m 至 %s m 之間' % (dp(xl), dp(xr)), 'Between %s m and %s m to the left of that point' % (dp(xl), dp(xr))),
     ('在該點右方 %s m 至 %s m 之間' % (dp(ex + (0 - ex) * D / a), dp(ex + (w - ex) * D / a)), 'Between %s m and %s m to the right of that point' % (dp(ex + (0 - ex) * D / a), dp(ex + (w - ex) * D / a)))],
    r'$E^\prime$ 在鏡後 %s m、M 左方 %s m。由 $E^\prime$ 至牆的距離是 $%s+%s=%s$ m，放大倍數 $\dfrac{%s}{%s}=%s$。經 M 的邊界線：$-%s+%s\times%s=%s$ m；經另一端：$-%s+%s\times%s=%s$ m。範圍在右方，因為眼睛在左方。' % (
        dp(a), dp(-ex), dp(a), dp(D), dp(a + D), dp(a + D), dp(a), sf((a + D) / a, 2), dp(-ex), dp(-ex), sf((a + D) / a, 2), dp(xl), dp(-ex), dp(w - ex), sf((a + D) / a, 2), dp(xr)),
    r'$E^\prime$ is %s m behind the mirror and %s m left of M. Its distance to the wall is $%s+%s=%s$ m, a scale factor of $\dfrac{%s}{%s}=%s$. Boundary through M: $-%s+%s\times%s=%s$ m; through the other end: $-%s+%s\times%s=%s$ m. The region is to the right because the eye is to the left.' % (
        dp(a), dp(-ex), dp(a), dp(D), dp(a + D), dp(a + D), dp(a), sf((a + D) / a, 2), dp(-ex), dp(-ex), sf((a + D) / a, 2), dp(xl), dp(-ex), dp(w - ex), sf((a + D) / a, 2), dp(xr)),
    **figs(stripfig, w, a, D, ex=ex, mx=w / 2, Dlab='%s m' % dp(D), exlab='%s m' % dp(-ex), extra=r'\node[below left,inner sep=1pt] at (0,0) {M};')))

# MC47 最遠可站多遠
w, D, Wn = 0.30, 2.4, 1.5
amax = w * D / (Wn - w)
assert abs(w * (amax + D) / amax - Wn) < 1e-9
Q.append(mc(3,
    r'一名學生站在一塊闊 %s m 的平面鏡正前方，要從鏡中看見身後牆上闊 %s m 的一幅壁畫（壁畫中央正對鏡中央）。牆與鏡平行，相距 %s m。他的眼睛最遠可以離鏡多少？' % (dp(w), sf(Wn, 2), sf(D, 2)),
    r'A student stands directly in front of the centre of a plane mirror %s m wide. He wants to see the whole of a mural %s m wide on the wall behind him (the centre of the mural is opposite the centre of the mirror). The wall is parallel to the mirror and %s m from it. What is the greatest distance his eye can be from the mirror?' % (dp(w), sf(Wn, 2), sf(D, 2)),
    '%s m' % dp(amax), ['%s m' % dp(w * D / Wn), '%s m' % dp(D * w / (Wn + w)), '%s m' % dp(D / 2)],
    r'可看見的闊度 $W=w\times\dfrac{a+D}{a}$，$a$ 愈大 $W$ 愈小。令 $%s\times\dfrac{a+%s}{a}=%s$：$%s a=%s(a+%s)$，$a=\dfrac{%s\times%s}{%s-%s}=%s$ m。%s m 是漏了 $a$ 在分子的部分。' % (dp(w), sf(D, 2), sf(Wn, 2), sf(Wn, 2), dp(w), sf(D, 2), dp(w), sf(D, 2), sf(Wn, 2), dp(w), dp(amax), dp(w * D / Wn)),
    r'The width seen is $W=w\times\dfrac{a+D}{a}$, which decreases as $a$ increases. Setting $%s\times\dfrac{a+%s}{a}=%s$: $%s a=%s(a+%s)$, $a=\dfrac{%s\times%s}{%s-%s}=%s$ m. %s m ignores the $a$ in the numerator.' % (dp(w), sf(D, 2), sf(Wn, 2), sf(Wn, 2), dp(w), sf(D, 2), dp(w), sf(D, 2), sf(Wn, 2), dp(w), dp(amax), dp(w * D / Wn))))

# MC48 幼稚園的鏡
Hmin, Hmax, g = 1.00, 1.30, 0.10
bmax = (Hmin - g) / 2
tmin = (Hmax + Hmax - g) / 2
Lk = tmin - bmax
Q.append(mc(3,
    r'一間幼稚園要在牆上裝一塊豎直平面鏡，讓身高由 %s m 至 %s m 的所有小孩都能看見自己的全身。每名小孩的眼睛都在頭頂下 %s m。鏡最少要多長？' % (dp(Hmin), dp(Hmax), dp(g)),
    r'A kindergarten wants to fix a vertical plane mirror on a wall so that every child with height from %s m to %s m can see his or her whole body. Each child’s eyes are %s m below the top of the head. What is the minimum length of the mirror?' % (dp(Hmin), dp(Hmax), dp(g)),
    '%s m' % dp(Lk), ['%s m' % dp(Hmax / 2), '%s m' % dp(Hmin / 2), '%s m' % dp((Hmax - Hmin) / 2 + Hmin / 2 + g)],
    r'鏡下端要讓最矮的小孩看見腳：不高於 $\dfrac{%s}{2}=%s$ m。鏡上端要讓最高的小孩看見頭頂：不低於 $\dfrac{%s+%s}{2}=%s$ m。最短長度 $=%s-%s=%s$ m。%s m 只照顧最高的小孩。' % (
        dp(Hmin - g), dp(bmax), dp(Hmax), dp(Hmax - g), dp(tmin), dp(tmin), dp(bmax), dp(Lk), dp(Hmax / 2)),
    r'The lower edge must let the shortest child see the feet: no higher than $\dfrac{%s}{2}=%s$ m. The upper edge must let the tallest child see the head: no lower than $\dfrac{%s+%s}{2}=%s$ m. Minimum length $=%s-%s=%s$ m. %s m caters only for the tallest child.' % (
        dp(Hmin - g), dp(bmax), dp(Hmax), dp(Hmax - g), dp(tmin), dp(tmin), dp(bmax), dp(Lk), dp(Hmax / 2))))

# MC49 方格：遮住鏡的一部分
M, N, E = (1, 9), (11, 9), (3, 4)
pts49 = [('P', 1, 6, 'left'), ('Q', 9, 3, 'right'), ('R', 11, 5, 'right')]
xs = {k: M[0] + upos(M, N, E, (x, y)) * 10 for k, x, y, _ in pts49}
cov = (4, 6)
keep = [k for k, x in xs.items() if not (cov[0] < x < cov[1])]
for x in xs.values():
    assert min(abs(x - cov[0]), abs(x - cov[1])) > 0.2
cor = combo(keep)
paper = r'\fill[gray!70] (2.0,4.42) rectangle (3.0,4.62); \node[above,inner sep=2pt] at (2.0,4.6) {X}; \node[above,inner sep=2pt] at (3.0,4.6) {Y};'
Q.append(mc(3,
    TOPV_ZH + r'MN 是一塊長平面鏡，一名學生的眼睛在 E，P、Q 和 R 是三件細小的物體。現用紙遮住鏡上 X 與 Y 之間的部分（灰色）。他在鏡中還能看見哪些物體？\\(1) P\\(2) Q\\(3) R',
    TOPV_EN + r'MN is a long plane mirror. A student’s eye is at E, and P, Q and R are three small objects. The part of the mirror between X and Y (grey) is covered with paper. Which objects can he still see in the mirror?\\(1) P\\(2) Q\\(3) R',
    st(cor), st_wrong(cor),
    r'由 $E^\prime$（鏡後 5 格）連到各物體，找出反射點：P 的反射點在 M 右方約 %s 格，Q 約 %s 格，R 約 %s 格。X、Y 在 M 右方 3 格及 5 格，所以只有 Q 的反射點被遮住。' % (sf(xs['P'] - 1, 2), sf(xs['Q'] - 1, 2), sf(xs['R'] - 1, 2)),
    r'Join $E^\prime$ (5 squares behind the mirror) to each object to find the reflection points: for P about %s squares right of M, for Q about %s, for R about %s. X and Y are 3 and 5 squares right of M, so only the reflection point for Q is covered.' % (sf(xs['P'] - 1, 2), sf(xs['Q'] - 1, 2), sf(xs['R'] - 1, 2)),
    fig=gfig(12, 9, M, N, E, None, pts49, mpos=('above', 'above'), extra=paper)))
assert cor == '13'

# MC50 方格：玩具車經過的時間
M, N, E = (4, 9), (7, 9), (5, 5)
cell, vcar = 0.5, 0.25
Ei = reflect(M, N, E)
x1 = Ei[0] + (M[0] - Ei[0]) * (1 - Ei[1]) / (M[1] - Ei[1])
x2 = Ei[0] + (N[0] - Ei[0]) * (1 - Ei[1]) / (N[1] - Ei[1])
Lt = (x2 - x1) * cell
tt = Lt / vcar
track = r'\draw[dashed] (0,0.5) -- (6.5,0.5); \draw[-{Stealth[length=2mm]}] (0.3,0.85) -- (1.3,0.85);'
Q.append(mc(3,
    TOPV_ZH + r'方格每格代表 0.5 m。MN 是一塊平面鏡，一名學生的眼睛在 E。一輛玩具車以 %s m s$^{-1}$ 的速率沿虛線由左向右行駛。學生能在鏡中看見玩具車多少時間？（玩具車可視為一點。）' % dp(vcar),
    TOPV_EN + r'Each square represents 0.5 m. MN is a plane mirror and a student’s eye is at E. A toy car moves from left to right along the dashed line at %s m s$^{-1}$. For how long can the student see the toy car in the mirror? (Treat the car as a point.)' % dp(vcar),
    '%s s' % sf(tt, 2), ['%s s' % sf(3 * cell / vcar, 2), '%s s' % sf(2 * 3 * cell / vcar, 2), '%s s' % sf((x2 - x1) / vcar, 2)],
    r'$E^\prime$ 在鏡後 4 格。邊界線與虛線相交於 x = %d 格及 x = %d 格，相距 %d 格 $=%s$ m。時間 $=\dfrac{%s}{%s}=%s$ s。%s s 忘了每格代表 0.5 m。' % (round(x1), round(x2), round(x2 - x1), sf(Lt, 2), sf(Lt, 2), dp(vcar), sf(tt, 2), sf((x2 - x1) / vcar, 2)),
    r'$E^\prime$ is 4 squares behind the mirror. The boundary lines cross the dashed line at x = %d and x = %d squares, %d squares $=%s$ m apart. Time $=\dfrac{%s}{%s}=%s$ s. %s s forgets that each square is 0.5 m.' % (round(x1), round(x2), round(x2 - x1), sf(Lt, 2), sf(Lt, 2), dp(vcar), sf(tt, 2), sf((x2 - x1) / vcar, 2)),
    fig=gfig(13, 9, M, N, E, None, [], mpos=('above', 'above'), extra=track)))
assert abs(x1 - round(x1)) < 1e-9 and abs(x2 - round(x2)) < 1e-9 and 0 < x1 and x2 < 13

# =====================================================================
# SQ
# =====================================================================
from figlib import bulb


def lamp(x, y, k=0.45):
    """天花板燈（燈頭向上的鎢絲燈泡）。(x,y) 為玻璃泡中心。"""
    return r'\begin{scope}[rotate around={180:(%.3f,%.3f)}]%s\end{scope}' % (x, y, bulb(x, y, k))


def twofig(L, e, d1, Hf, d2, k=1.15, b=None, t=None):
    """側視：牆上平面鏡；學生（眼高 e，離牆 d1）及其身後的朋友（身高 Hf，離牆 d2）。"""
    tz = {'zh': ('學生', '朋友'), 'en': ('student', 'friend')}[L]
    s = PIC + r'\draw[line width=0.8pt] (-0.3,0) -- (%.3f,0);' % (d2 * k + 0.9)
    s += r'\draw[line width=0.5pt] (0,0) -- (0,%.3f);' % ((Hf + 0.3) * k)
    s += mirror(0, 0.1 * k, 0, (Hf + 0.15) * k, 1) if b is None else mirror(0, b * k, 0, t * k, 1)
    s += person(d1 * k, e + 0.1, e, k, lab=False)
    s += r'\node[left,inner sep=2pt,font=\footnotesize] at (%.3f,%.3f) {E};' % (d1 * k - 0.1, e * k)
    s += person(d2 * k, Hf, Hf - 0.1, k, lab=False)
    s += r'\node[below,inner sep=2pt] at (%.3f,0) {%s};' % (d1 * k, tz[0])
    s += r'\node[below,inner sep=2pt] at (%.3f,0) {%s};' % (d2 * k, tz[1])
    s += r'\draw[gray] (%.3f,%.3f) -- (%.3f,%.3f);' % (d2 * k + 0.1, Hf * k, d2 * k + 0.75, Hf * k)
    s += dimv(d2 * k + 0.65, 0, Hf * k, '%s m' % dp(Hf))
    s += dimh(0, d1 * k, -0.75, '%s m' % sf(d1, 2))
    s += dimh(0, d2 * k, -1.3, '%s m' % sf(d2, 2))
    return s + END


# SQ1 易：方格作圖（睡房）
M, N, E = (2, 8), (5, 8), (7, 4)
pts = [('P', 1, 2, 'left'), ('Q', 3, 6, 'right'), ('R', 9, 7, 'right')]
v = vis_list(M, N, E, pts)
Q.append(sq(1,
    TOPV_ZH + r'睡房的一面牆上掛有平面鏡 MN，一名學生的眼睛在 E。P、Q 和 R 是房內三件細小的物件。',
    TOPV_EN + r'A plane mirror MN hangs on a wall of a bedroom. A student’s eye is at E. P, Q and R are three small objects in the room.',
    [P(1, 1, r'在圖上標示 E 的像 $E^\prime$ 的位置。', r'Mark the position of the image $E^\prime$ of E on the figure.',
       r'$E^\prime$ 在 E 正上方、鏡後 4 格（與 E 到鏡的距離相同）。', r'$E^\prime$ is directly above E, 4 squares behind the mirror (the same distance as E is in front).', '1A'),
     P(2, 1, r'畫出兩條邊界線，並把可見範圍塗上陰影。', r'Draw the two boundary lines and shade the field of view.',
       r'由 $E^\prime$ 經 M 和經 N 畫直線至鏡前（1）；陰影部分在兩線之間、鏡前（1）。', r'Straight lines from $E^\prime$ through M and through N into the room (1); shading between the two lines in front of the mirror (1).', '1+1'),
     P(1, 1, r'他能在鏡中看見哪些物件？', r'Which objects can he see in the mirror?',
       '%s。' % '、'.join(v), '%s.' % ' and '.join(v), '1A')],
    fig=gfig(10, 8, M, N, E, None, pts, mpos=('above', 'above'))))
assert v == ['P', 'Q']

# SQ2 易：試身室的全身鏡
H, e = 1.62, 1.50
Q.append(sq(1,
    r'一間時裝店要在試身室的牆上裝一塊豎直的平面鏡，讓一名身高 %s m、眼睛離地 %s m 的顧客剛好看見自己的全身（不按比例）。' % (dp(H), dp(e)),
    r'A clothes shop wants to fix a vertical plane mirror on the wall of a fitting room so that a customer %s m tall, with eyes %s m above the floor, can just see her whole body (not to scale).' % (dp(H), dp(e)),
    [P(2, 2, r'求鏡的最短長度。', r'Find the minimum length of the mirror.',
       r'長度 $=\dfrac{%s}{2}$（1M）$=%s$ m（1A）' % (dp(H), dp(H / 2)), r'Length $=\dfrac{%s}{2}$ (1M) $=%s$ m (1A)' % (dp(H), dp(H / 2)), '1M+1A'),
     P(2, 2, r'鏡的下端和上端應分別離地多高？', r'How high above the floor should the lower edge and the upper edge of the mirror be?',
       r'下端 $=\dfrac{%s}{2}=%s$ m（1A）；上端 $=\dfrac{%s+%s}{2}=%s$ m（1A）' % (dp(e), dp(e / 2), dp(H), dp(e), dp((H + e) / 2)),
       r'Lower edge $=\dfrac{%s}{2}=%s$ m (1A); upper edge $=\dfrac{%s+%s}{2}=%s$ m (1A)' % (dp(e), dp(e / 2), dp(H), dp(e), dp((H + e) / 2)), '1A+1A')],
    fig=sidefig(H, e, 1.0)))

# SQ3 易：診所候診室
w, a, D = 0.35, 0.70, 2.8
W = w * (a + D) / a
Q.append(sq(1,
    r'下圖為俯視圖（不按比例）。診所候診室的牆上有一塊闊 %s m 的平面鏡。一名病人坐在鏡中央的正前方，眼睛 E 與鏡相距 %s m。他身後的牆與鏡平行，相距 %s m。' % (dp(w), dp(a), sf(D, 2)),
    r'The figure shows a top view (not to scale). A plane mirror %s m wide is on a wall of a clinic waiting room. A patient sits directly in front of the centre of the mirror with his eye E %s m from it. The wall behind him is parallel to the mirror and %s m from it.' % (dp(w), dp(a), sf(D, 2)),
    [P(1, 1, r'E 的像 $E^\prime$ 與身後的牆相距多遠？', r'How far is the image $E^\prime$ of E from the wall behind?',
       r'$%s+%s=%s$ m（1A）' % (dp(a), sf(D, 2), dp(a + D)), r'$%s+%s=%s$ m (1A)' % (dp(a), sf(D, 2), dp(a + D)), '1A'),
     P(2, 2, r'求他從鏡中可看見身後牆的闊度。', r'Find the width of the wall behind him that he can see in the mirror.',
       r'$\dfrac{W}{%s}=\dfrac{%s}{%s}$（1M），$W=%s$ m（1A）' % (dp(w), dp(a + D), dp(a), sf(W, 2)), r'$\dfrac{W}{%s}=\dfrac{%s}{%s}$ (1M), $W=%s$ m (1A)' % (dp(w), dp(a + D), dp(a), sf(W, 2)), '1M+1A')],
    **figs(stripfig, w, a, D)))

# SQ4 易：用大頭針找可見範圍（實驗）
pinfig = (PIC + r'\draw[gray] (0,0) rectangle (6,3.6);' + mirror(1.5, 3.0, 4.0, 3.0, 1) +
          r'\node[left,inner sep=2pt] at (1.5,3.0) {M}; \node[right,inner sep=2pt] at (4.0,3.0) {N};' +
          r'\fill (2.2,1.0) circle (2pt); \node[below,inner sep=2pt] at (2.2,1.0) {E};' + END)
Q.append(sq(1,
    r'一名學生想用一塊細小的平面鏡條、一張白紙和數枝大頭針，找出放在 E 的眼睛在鏡中的可見範圍。他把鏡條豎立在白紙上，沿鏡的反射面畫線 MN，並在 E 插一枝大頭針，如下圖所示（俯視圖）。',
    r'A student wants to find the field of view of an eye at E in a small plane mirror strip, using a sheet of white paper and some pins. He stands the mirror strip upright on the paper, draws the line MN along its reflecting surface and sticks a pin at E, as shown (top view).',
    [P(3, 4, r'描述他怎樣用大頭針找出可見範圍的兩條邊界線。', r'Describe how he can use pins to locate the two boundary lines of the field of view.',
       r'由鏡前（E 的一側）望入鏡，找出大頭針 E 的像剛好在鏡的 M 端出現的視線，沿視線插兩枝大頭針，使它們與 E 的像成一直線（1）；在 N 端重複（1）；移走鏡和針，連接各對針孔並延長，這兩條線就是邊界線（1）。',
       r'Looking into the mirror from in front, find the line of sight along which the image of pin E is just seen at end M, and stick two pins so that they line up with the image of E (1); repeat at end N (1); remove the mirror and pins and join each pair of pin holes, extending the lines — these are the boundary lines (1).', '1+1+1'),
     P(1, 2, r'他怎樣用 E 的像 $E^\prime$ 檢查結果？', r'How can he check the result using the image $E^\prime$ of E?',
       r'把兩條邊界線向鏡後延長，它們應相交於 $E^\prime$，即 E 對 MN 的對稱點（垂直距離相等）。（1）',
       r'Extend the two boundary lines behind the mirror; they should meet at $E^\prime$, the point symmetrical to E about MN (equal perpendicular distances). (1)', '1')],
    fig=pinfig))

# SQ5 易：方格：兩人能否互相看見
M, N = (3, 7), (6, 7)
A_, B_ = (1, 3), (8, 4)
okAB = see(M, N, A_, B_)
assert okAB
Q.append(sq(1,
    TOPV_ZH + r'MN 是一塊平面鏡，A 和 B 是兩名學生的眼睛位置。',
    TOPV_EN + r'MN is a plane mirror. A and B are the positions of the eyes of two students.',
    [P(2, 2, r'利用作圖，判斷 A 能否在鏡中看見 B 的眼睛。', r'By drawing, determine whether A can see B’s eye in the mirror.',
       r'找出 B 的像 $B^\prime$（鏡後 3 格）並連接 A 與 $B^\prime$（1）；這直線穿過 MN，所以 A 能看見 B（1）。',
       r'Locate the image $B^\prime$ (3 squares behind the mirror) and join A to $B^\prime$ (1); the line passes through MN, so A can see B (1).', '1+1'),
     P(1, 2, r'B 能否在鏡中看見 A 的眼睛？解釋你的答案。', r'Can B see A’s eye in the mirror? Explain your answer.',
       r'能，因為光路可逆：由 A 經鏡到 B 的光路反過來也成立。（1）', r'Yes, because light paths are reversible: the path from A via the mirror to B can be traversed in reverse. (1)', '1')],
    fig=gfig(10, 7, M, N, None, 90, [('A', 1, 3, 'left'), ('B', 8, 4, 'right')], mpos=('above', 'above'), eye_on=False)))

# SQ6 易：小孩長高
Hc, ec, grow = 1.20, 1.10, 0.10
Q.append(sq(1,
    r'一名小孩身高 %s m，眼睛離地 %s m。家長在牆上裝了一塊最短的豎直平面鏡，讓他剛好看見自己的全身。' % (dp(Hc), dp(ec)),
    r'A child is %s m tall with his eyes %s m above the floor. His parent fixes the shortest vertical plane mirror on a wall so that he can just see his whole body.' % (dp(Hc), dp(ec)),
    [P(1, 1, r'鏡長多少？', r'How long is the mirror?', r'$\dfrac{%s}{2}=%s$ m（1A）' % (dp(Hc), dp(Hc / 2)), r'$\dfrac{%s}{2}=%s$ m (1A)' % (dp(Hc), dp(Hc / 2)), '1A'),
     P(1, 1, r'鏡的下端離地多高？', r'How high above the floor is the lower edge?', r'$\dfrac{%s}{2}=%s$ m（1A）' % (dp(ec), dp(ec / 2)), r'$\dfrac{%s}{2}=%s$ m (1A)' % (dp(ec), dp(ec / 2)), '1A'),
     P(2, 3, r'一年後小孩長高了 %s m（眼睛也升高 %s m），鏡不變。他還能看見自己的腳和頭頂嗎？解釋你的答案。' % (dp(grow), dp(grow)),
       r'A year later the child has grown %s m taller (his eyes are also %s m higher); the mirror is unchanged. Can he still see his feet and the top of his head? Explain your answer.' % (dp(grow), dp(grow)),
       r'能看見腳：鏡下端最高可在 $\dfrac{%s}{2}=%s$ m，現時只在 %s m（1）。看不見頭頂：鏡上端最少要在 $\dfrac{%s+%s}{2}=%s$ m，但現時只在 %s m（1）。' % (dp(ec + grow), dp((ec + grow) / 2), dp(ec / 2), dp(Hc + grow), dp(ec + grow), dp((Hc + ec + 2 * grow) / 2), dp((Hc + ec) / 2)),
       r'Feet: yes — the lower edge may be as high as $\dfrac{%s}{2}=%s$ m and it is only at %s m (1). Head: no — the upper edge must be at least $\dfrac{%s+%s}{2}=%s$ m but it is only at %s m (1).' % (dp(ec + grow), dp((ec + grow) / 2), dp(ec / 2), dp(Hc + grow), dp(ec + grow), dp((Hc + ec + 2 * grow) / 2), dp((Hc + ec) / 2)), '1+1')]))

# SQ7 易：數據表：鏡闊度與可見闊度
a, D = 0.50, 2.0
ws = [0.10, 0.15, 0.20, 0.25]
Ws = [x * (a + D) / a for x in ws]
Q.append(sq(1,
    r'一名學生站在牆上一塊平面鏡的正前方 %s m，身後的牆與鏡平行，相距 %s m。他用不同闊度 $w$ 的鏡，量度在鏡中可看見身後牆的闊度 $W$，結果如下表。' % (dp(a), sf(D, 2)),
    r'A student stands %s m directly in front of a plane mirror on a wall; the wall behind him is parallel to the mirror and %s m from it. Using mirrors of different widths $w$, he measures the width $W$ of the wall behind him that he can see in the mirror. The results are shown in the table.' % (dp(a), sf(D, 2)),
    [P(2, 2, r'利用表中數據，說明 $W$ 與 $w$ 成正比。', r'Use the data to show that $W$ is directly proportional to $w$.',
       r'$\dfrac{W}{w}$ 均等於 %s（1）（例如 $\dfrac{%s}{%s}=%s$），比值不變，所以成正比（1）。' % (sf(Ws[0] / ws[0], 2), dp(Ws[1]), dp(ws[1]), sf(Ws[1] / ws[1], 2)),
       r'$\dfrac{W}{w}$ is always %s (1) (e.g. $\dfrac{%s}{%s}=%s$); the ratio is constant, so they are directly proportional (1).' % (sf(Ws[0] / ws[0], 2), dp(Ws[1]), dp(ws[1]), sf(Ws[1] / ws[1], 2)), '1+1'),
     P(1, 2, r'用相似三角形解釋為何 $\dfrac{W}{w}=%s$。' % sf((a + D) / a, 2), r'Use similar triangles to explain why $\dfrac{W}{w}=%s$.' % sf((a + D) / a, 2),
       r'$E^\prime$ 與鏡相距 %s m，與牆相距 %s m；$\dfrac{W}{w}=\dfrac{%s}{%s}=%s$。（1）' % (dp(a), dp(a + D), dp(a + D), dp(a), sf((a + D) / a, 2)),
       r'$E^\prime$ is %s m from the mirror and %s m from the wall; $\dfrac{W}{w}=\dfrac{%s}{%s}=%s$. (1)' % (dp(a), dp(a + D), dp(a + D), dp(a), sf((a + D) / a, 2)), '1'),
     P(1, 1, r'若改用闊 0.32 m 的鏡，預測 $W$。', r'Predict $W$ if a mirror 0.32 m wide is used.',
       r'$W=%s\times0.32=%s$ m（1A）' % (sf((a + D) / a, 2), sf(0.32 * (a + D) / a, 2)), r'$W=%s\times0.32=%s$ m (1A)' % (sf((a + D) / a, 2), sf(0.32 * (a + D) / a, 2)), '1A')],
    fig_zh=tablefig([('鏡的闊度 $w$ / m', [dp(x) for x in ws]), ('可見闊度 $W$ / m', [dp(x) for x in Ws])]),
    fig_en=tablefig([('mirror width $w$ / m', [dp(x) for x in ws]), ('width seen $W$ / m', [dp(x) for x in Ws])])))

# SQ8 易：解釋全身鏡長度與距離無關
H, e = 1.74, 1.64
Q.append(sq(1,
    r'一名學生身高 %s m，眼睛離地 %s m。下圖顯示他站在牆前（不按比例）。H 為頭頂，F 為腳，E 為眼睛。' % (dp(H), dp(e)),
    r'A student is %s m tall with his eyes %s m above the floor. The figure shows him standing in front of a wall (not to scale). H is the top of his head, F his feet and E his eye.' % (dp(H), dp(e)),
    [P(2, 3, r'在牆上要裝一塊最短的豎直平面鏡，讓他看見全身。求鏡的下端和上端離地的高度。', r'The shortest vertical plane mirror is to be fixed on the wall so that he can see his whole body. Find the heights of its lower and upper edges above the floor.',
       r'下端 $=\dfrac{%s}{2}=%s$ m（1A）；上端 $=\dfrac{%s+%s}{2}=%s$ m（1A）' % (dp(e), dp(e / 2), dp(H), dp(e), dp((H + e) / 2)),
       r'Lower edge $=\dfrac{%s}{2}=%s$ m (1A); upper edge $=\dfrac{%s+%s}{2}=%s$ m (1A)' % (dp(e), dp(e / 2), dp(H), dp(e), dp((H + e) / 2)), '1A+1A'),
     P(2, 3, r'解釋為何他站得離牆遠一點，這塊鏡仍然剛好足夠。', r'Explain why the mirror is still just enough if he stands farther from the wall.',
       r'由 F 射到鏡再到 E 的光，反射點在 F 與 E 的中間高度（入射角等於反射角，兩三角形全等）（1）；這只取決於高度，與距離無關，頭頂的情況亦一樣（1）。',
       r'The light from F reflected into E meets the mirror at the height midway between F and E (angle of incidence = angle of reflection, congruent triangles) (1); this depends only on heights, not on the distance, and the same holds for the head (1).', '1+1')],
    fig=sidefig(H, e, 1.2)))

# SQ9 易：舞蹈室
M, N, E = (3, 9), (7, 9), (5, 2)
pts9 = [('A', 1, 6, 'left'), ('B', 3, 4, 'left'), ('C', 7, 7, 'right'), ('D', 10, 3, 'right')]
v9 = vis_list(M, N, E, pts9)
Q.append(sq(1,
    TOPV_ZH + r'舞蹈室的牆上裝有平面鏡 MN。導師的眼睛在 E，A、B、C 和 D 是四名學生的位置。',
    TOPV_EN + r'A plane mirror MN is fixed on a wall of a dance studio. The teacher’s eye is at E. A, B, C and D are the positions of four students.',
    [P(2, 1, r'在圖上畫出導師在鏡中的可見範圍。', r'Draw on the figure the field of view of the teacher in the mirror.',
       r'找出 $E^\prime$（E 正上方、鏡後 7 格）（1）；由 $E^\prime$ 經 M、N 畫邊界線至鏡前（1）。', r'Locate $E^\prime$ (directly above E, 7 squares behind the mirror) (1); draw boundary lines from $E^\prime$ through M and N into the room (1).', '1+1'),
     P(1, 1, r'導師能在鏡中看見哪些學生？', r'Which students can the teacher see in the mirror?', '%s（1A）' % '、'.join(v9), '%s (1A)' % ' and '.join(v9), '1A'),
     P(1, 2, r'若導師向鏡走近（仍在鏡中央正前方），她的可見範圍會怎樣改變？', r'If the teacher walks towards the mirror (still directly in front of its centre), how will her field of view change?',
       r'$E^\prime$ 移近鏡，邊界線張開的角度變大，可見範圍變大。（1）', r'$E^\prime$ moves closer to the mirror, so the boundary lines open out more and the field of view becomes larger. (1)', '1')],
    fig=gfig(11, 9, M, N, E, None, pts9, mpos=('above', 'above'))))
assert v9 == ['B', 'C']

# SQ10 中：便利店防盜鏡（右面牆）
M, N, E = (12, 4), (12, 7), (3, 2)
pts10 = [('P', 5, 9, 'above'), ('Q', 9, 6, 'above'), ('R', 8, 1, 'below'), ('X', 10, 9, 'above')]
v10 = vis_list(M, N, E, pts10[:3])
assert v10 == ['P', 'Q'] and not see(M, N, E, (10, 9))
uX = upos(M, N, E, (10, 9))
yX = 4 + 3 * uX
assert see(M, (12, 8), E, (10, 9))
Q.append(sq(2,
    TOPV_ZH + r'一間小店右面的牆上裝有平面鏡 MN，店主的眼睛在 E。P、Q、R 和 X 是店內四個貨架的位置。',
    TOPV_EN + r'A plane mirror MN is fixed on the right wall of a small shop. The shopkeeper’s eye is at E. P, Q, R and X are the positions of four shelves in the shop.',
    [P(3, 2, r'利用作圖，找出店主能在鏡中看見 P、Q 和 R 之中哪些貨架。', r'By drawing, find which of the shelves P, Q and R the shopkeeper can see in the mirror.',
       r'$E^\prime$ 在 E 的正右方、鏡後 9 格（1）；由 $E^\prime$ 經 M、N 畫邊界線（1）；看見 P 和 Q（1）。', r'$E^\prime$ is directly right of E, 9 squares behind the mirror (1); boundary lines from $E^\prime$ through M and N (1); P and Q can be seen (1).', '1+1+1'),
     P(2, 2, r'店主也想看見 X。若只可延長鏡的其中一端，應延長哪一端？最少要延長多少格？（鏡只能按整格延長）', r'The shopkeeper also wants to see X. If only one end of the mirror may be extended, which end should be extended, and by at least how many squares? (The mirror can only be extended by a whole number of squares.)',
       r'連接 $E^\prime$ 與 X，交鏡所在直線於 N 上方約 %s 格（1）；延長 N 端：不足 1 格也要延長一整格，即 1 格（1）。' % sf(yX - 7, 2), r'Joining $E^\prime$ to X meets the mirror line about %s square above N (1); extend end N: less than 1 square is needed, so 1 whole square (1).' % sf(yX - 7, 2), '1+1')],
    fig=gfig(12, 10, M, N, E, None, pts10, mpos=('right', 'right'))))

# SQ11 中：貓走過
w, a, D, v = 0.30, 0.60, 2.4, 0.40
Lc = w * (a + D) / a
Q.append(sq(2,
    r'一塊闊 %s m 的平面鏡掛在牆上。一名學生坐在鏡中央的正前方，眼睛與鏡相距 %s m。一隻貓在他身後以 %s m s$^{-1}$ 沿一條與鏡平行、離鏡 %s m 的直線走過。' % (dp(w), dp(a), dp(v), sf(D, 2)),
    r'A plane mirror %s m wide hangs on a wall. A student sits directly in front of the centre of the mirror with his eye %s m from it. Behind him a cat walks at %s m s$^{-1}$ along a straight line parallel to the mirror and %s m from it.' % (dp(w), dp(a), dp(v), sf(D, 2)),
    [P(2, 3, r'求貓在這直線上走過多長的一段時，學生能在鏡中看見牠。', r'Find the length of the path along which the student can see the cat in the mirror.',
       r'$L=%s\times\dfrac{%s+%s}{%s}$（1M）$=%s$ m（1A）' % (dp(w), dp(a), sf(D, 2), dp(a), sf(Lc, 2)), r'$L=%s\times\dfrac{%s+%s}{%s}$ (1M) $=%s$ m (1A)' % (dp(w), dp(a), sf(D, 2), dp(a), sf(Lc, 2)), '1M+1A'),
     P(1, 2, r'學生能看見貓多少時間？', r'For how long can the student see the cat?',
       r'$t=\dfrac{%s}{%s}=%s$ s（1A）' % (sf(Lc, 2), dp(v), sf(Lc / v, 2)), r'$t=\dfrac{%s}{%s}=%s$ s (1A)' % (sf(Lc, 2), dp(v), sf(Lc / v, 2)), '1A'),
     P(2, 3, r'若學生把椅子移近鏡（仍在鏡中央正前方），貓仍沿同一直線以相同速率走過，學生看見貓的時間會較長還是較短？解釋你的答案。', r'If the student moves his chair closer to the mirror (still opposite its centre) and the cat walks along the same line at the same speed, will he see the cat for a longer or shorter time? Explain your answer.',
       r'較長（1）。$E^\prime$ 移近鏡，比例 $\dfrac{a+D}{a}$ 變大，貓的直線上可見的一段變長（1）。', r'Longer (1). $E^\prime$ moves closer to the mirror, so the ratio $\dfrac{a+D}{a}$ increases and the visible stretch of the cat’s path becomes longer (1).', '1+1')]))

# SQ12 中：看見朋友全身
e, d1, Hf, d2 = 1.50, 0.80, 1.60, 2.4
bf = e * d2 / (d1 + d2)
tf = e + (Hf - e) * d1 / (d1 + d2)
Lf = Hf * d1 / (d1 + d2)
assert abs((tf - bf) - Lf) < 1e-9
Q.append(sq(2,
    r'一名學生的眼睛 E 離地 %s m，站在牆前 %s m，望向牆上一塊豎直的平面鏡。他的朋友身高 %s m，站在他身後，離牆 %s m（不按比例）。' % (dp(e), sf(d1, 2), dp(Hf), sf(d2, 2)),
    r'A student’s eye E is %s m above the floor. He stands %s m in front of a wall and looks at a vertical plane mirror on it. His friend, %s m tall, stands behind him, %s m from the wall (not to scale).' % (dp(e), sf(d1, 2), dp(Hf), sf(d2, 2)),
    [P(2, 3, r'由朋友的腳發出、經鏡反射進入學生眼睛的光，在鏡上離地多高處反射？', r'Light from the friend’s feet is reflected by the mirror into the student’s eye. At what height above the floor is it reflected?',
       r'朋友的像在牆後 %s m。$h=%s\times\dfrac{%s}{%s+%s}$（1M）$=%s$ m（1A）' % (sf(d2, 2), dp(e), sf(d2, 2), sf(d1, 2), sf(d2, 2), dp(bf)),
       r'The friend’s image is %s m behind the wall. $h=%s\times\dfrac{%s}{%s+%s}$ (1M) $=%s$ m (1A)' % (sf(d2, 2), dp(e), sf(d2, 2), sf(d1, 2), sf(d2, 2), dp(bf)), '1M+1A'),
     P(2, 3, r'求學生看見朋友全身所需鏡的最短長度。', r'Find the minimum length of mirror needed for the student to see his friend’s whole body.',
       r'$L=%s\times\dfrac{%s}{%s+%s}$（1M）$=%s$ m（1A）' % (dp(Hf), sf(d1, 2), sf(d1, 2), sf(d2, 2), dp(Lf)), r'$L=%s\times\dfrac{%s}{%s+%s}$ (1M) $=%s$ m (1A)' % (dp(Hf), sf(d1, 2), sf(d1, 2), sf(d2, 2), dp(Lf)), '1M+1A'),
     P(1, 2, r'為何這長度少於朋友身高的一半？', r'Why is this length less than half of the friend’s height?',
       r'朋友的像離學生的眼睛比鏡遠得多，比例 $\dfrac{%s}{%s}$ 小於 $\dfrac{1}{2}$（看自己時像與眼的距離剛好是鏡與眼距離的 2 倍）。（1）' % (sf(d1, 2), sf(d1 + d2, 2)),
       r'The friend’s image is much farther from the eye than the mirror is; the ratio $\dfrac{%s}{%s}$ is less than $\dfrac{1}{2}$ (for oneself the image is exactly twice as far as the mirror). (1)' % (sf(d1, 2), sf(d1 + d2, 2)), '1')],
    **figs(twofig, e, d1, Hf, d2)))

# SQ13 中：看見地上的硬幣
e, d, b, t = 1.50, 1.50, 0.30, 1.80
xc = 0.20
hc = e * xc / (d + xc)
xn = b * d / (e - b)
coin = r'\fill (%.3f,0.05) ellipse (0.12 and 0.05); \node[above,inner sep=2pt] at (%.3f,0.08) {C};' % (xc * 1.6, xc * 1.6)
Q.append(sq(2,
    r'一名學生的眼睛離地 %s m，站在離牆 %s m 處，望向牆上一塊豎直的平面鏡。鏡的下端離地 %s m，上端離地 %s m。一枚硬幣 C 放在地上，離牆 %s m（不按比例）。' % (dp(e), dp(d), dp(b), dp(t), dp(xc)),
    r'A student’s eyes are %s m above the floor. He stands %s m from a wall and looks at a vertical plane mirror on it. The lower edge of the mirror is %s m and the upper edge %s m above the floor. A coin C lies on the floor %s m from the wall (not to scale).' % (dp(e), dp(d), dp(b), dp(t), dp(xc)),
    [P(2, 3, r'由 C 發出、射向學生眼睛的反射光，須在牆上離地多高處反射？他能在鏡中看見 C 嗎？', r'At what height on the wall must light from C be reflected to reach the student’s eye? Can he see C in the mirror?',
       r'$h=%s\times\dfrac{%s}{%s+%s}=%s$ m（1）；低於鏡下端 %s m，看不見（1）。' % (dp(e), dp(xc), dp(d), dp(xc), dp(hc), dp(b)), r'$h=%s\times\dfrac{%s}{%s+%s}=%s$ m (1); this is below the lower edge (%s m), so C cannot be seen (1).' % (dp(e), dp(xc), dp(d), dp(xc), dp(hc), dp(b)), '1+1'),
     P(2, 3, r'硬幣最少要離牆多遠，學生才能在鏡中看見它？', r'At least how far from the wall must the coin be for the student to see it in the mirror?',
       r'$\dfrac{%s x}{%s+x}=%s$（1M），$x=%s$ m（1A）' % (dp(e), dp(d), dp(b), dp(xn)), r'$\dfrac{%s x}{%s+x}=%s$ (1M), $x=%s$ m (1A)' % (dp(e), dp(d), dp(b), dp(xn)), '1M+1A'),
     P(1, 2, r'若學生後退離牆，(b) 的答案會變大、變小還是不變？', r'If the student moves back from the wall, will the answer to (b) become larger, smaller or stay the same?',
       r'變大。（$x=\dfrac{%s\,d}{%s-%s}$ 隨 $d$ 增大。）（1）' % (dp(b), dp(e), dp(b)), r'Larger. ($x=\dfrac{%s\,d}{%s-%s}$ increases with $d$.) (1)' % (dp(b), dp(e), dp(b)), '1')],
    fig=sidefig(1.60, e, d, b, t, dims=('e', 'b', 't'), dlab='%s m' % dp(d), extra=coin)))

# SQ14 中：走廊上走過，看見滅火筒的時間
M, N, O = (5, 10), (7, 10), (6, 8)
cell, vw = 0.5, 1.25
Oi = reflect(M, N, O)
xa = Oi[0] + (M[0] - Oi[0]) * (2 - Oi[1]) / (M[1] - Oi[1])
xb = Oi[0] + (N[0] - Oi[0]) * (2 - Oi[1]) / (N[1] - Oi[1])
assert (xa, xb) == (1.0, 11.0)
Lw = (xb - xa) * cell
walk = r'\draw[dashed] (0,1) -- (6,1); \node[below right,inner sep=2pt] at (0,1) {X}; \node[below left,inner sep=2pt] at (6,1) {Y};'
Q.append(sq(2,
    TOPV_ZH + r'方格每格代表 0.5 m。MN 是走廊牆上的一塊平面鏡，O 是一個細小的指示牌。一名學生沿虛線 XY 以 %s m s$^{-1}$ 由 X 走向 Y（學生的頭可視為一點）。' % dp(vw),
    TOPV_EN + r'Each square represents 0.5 m. MN is a plane mirror on a corridor wall and O is a small sign. A student walks along the dashed line XY from X to Y at %s m s$^{-1}$ (treat his head as a point).' % dp(vw),
    [P(1, 1, r'在圖上標示 O 的像 $O^\prime$。', r'Mark the image $O^\prime$ of O on the figure.',
       r'$O^\prime$ 在 O 正上方、鏡後 2 格。', r'$O^\prime$ is directly above O, 2 squares behind the mirror.', '1A'),
     P(2, 2, r'利用作圖，找出 XY 上學生能在鏡中看見 O 的一段，並求這一段的長度。', r'By drawing, find the part of XY along which the student can see O in the mirror, and find its length.',
       r'由 $O^\prime$ 經 M、N 畫直線交 XY（1）；兩交點相距 10 格 $=%s$ m（1）。' % sf(Lw, 2), r'Lines from $O^\prime$ through M and N cut XY (1); the two points are 10 squares $=%s$ m apart (1).' % sf(Lw, 2), '1+1'),
     P(2, 2, r'學生能在鏡中看見 O 多少時間？', r'For how long can the student see O in the mirror?',
       r'$t=\dfrac{%s}{%s}$（1M）$=%s$ s（1A）' % (sf(Lw, 2), dp(vw), sf(Lw / vw, 2)), r'$t=\dfrac{%s}{%s}$ (1M) $=%s$ s (1A)' % (sf(Lw, 2), dp(vw), sf(Lw / vw, 2)), '1M+1A')],
    fig=gfig(12, 10, M, N, None, 90, [('O', 6, 8, 'right')], mpos=('above', 'above'), eye_on=False, extra=walk)))

# SQ15 中：眼睛由 A 移到 B
M, N = (0, 3), (0, 7)
A_, B_ = (4, 1), (4, 8)
pts15b = [('P', 6, 4, 'right'), ('Q', 2, 9, 'right'), ('R', 7, 10, 'right'), ('S', 3, 1, 'below')]
vA = vis_list(M, N, A_, pts15b)
vB = vis_list(M, N, B_, pts15b)
assert vA == ['Q', 'R'] and vB == ['P', 'S']
Q.append(sq(2,
    TOPV_ZH + r'MN 是房間左面牆上的平面鏡，P、Q、R 和 S 是四件細小的物體。一名學生的眼睛先在 A，然後移到 B。',
    TOPV_EN + r'MN is a plane mirror on the left wall of a room. P, Q, R and S are four small objects. A student’s eye is first at A and then moves to B.',
    [P(2, 2, r'眼睛在 A 時，能在鏡中看見哪些物體？在圖上作圖支持你的答案。', r'With the eye at A, which objects can be seen in the mirror? Draw on the figure to support your answer.',
       r'$A^\prime$ 在鏡後 4 格，由 $A^\prime$ 經 M、N 畫邊界線（1）；看見 Q 和 R（1）。', r'$A^\prime$ is 4 squares behind the mirror; boundary lines from $A^\prime$ through M and N (1); Q and R can be seen (1).', '1+1'),
     P(1, 1, r'眼睛在 B 時，能在鏡中看見哪些物體？', r'With the eye at B, which objects can be seen in the mirror?', r'P 和 S（1A）', r'P and S (1A)', '1A'),
     P(1, 2, r'眼睛向上移時，可見範圍向哪一方向移？', r'When the eye moves upwards, in which direction does the field of view move?',
       r'向下移（與眼睛移動方向相反）。（1）', r'Downwards (opposite to the movement of the eye). (1)', '1')],
    fig=gfig(9, 11, M, N, None, 90, pts15b + [('A', 4, 1, 'right'), ('B', 4, 8, 'right')], mpos=('left', 'left'), eye_on=False)))

# SQ16 中：鏡上貼了貼紙
H, e = 1.76, 1.64
b, t = e / 2, (H + e) / 2
s1_, s2_ = 1.10, 1.30
h1, h2 = 2 * s1_ - e, 2 * s2_ - e
Q.append(sq(2,
    r'一名學生身高 %s m，眼睛離地 %s m。牆上一塊豎直平面鏡的下端離地 %s m，上端離地 %s m。鏡上離地 %s m 至 %s m 的部分貼了一張不透明的貼紙。' % (dp(H), dp(e), dp(b), dp(t), dp(s1_), dp(s2_)),
    r'A student is %s m tall with his eyes %s m above the floor. A vertical plane mirror on a wall has its lower edge %s m and upper edge %s m above the floor. An opaque sticker covers the part of the mirror from %s m to %s m above the floor.' % (dp(H), dp(e), dp(b), dp(t), dp(s1_), dp(s2_)),
    [P(1, 2, r'證明若沒有貼紙，他剛好能看見自己的全身。', r'Show that, without the sticker, he could just see his whole body.',
       r'看見腳需下端 $\le\dfrac{%s}{2}=%s$ m，看見頭頂需上端 $\ge\dfrac{%s+%s}{2}=%s$ m，兩者剛好符合。（1）' % (dp(e), dp(b), dp(H), dp(e), dp(t)),
       r'Seeing the feet needs the lower edge $\le\dfrac{%s}{2}=%s$ m and seeing the head needs the upper edge $\ge\dfrac{%s+%s}{2}=%s$ m; both are just met. (1)' % (dp(e), dp(b), dp(H), dp(e), dp(t)), '1'),
     P(2, 3, r'貼紙令他看不見自己身體的哪一部分？以離地高度表示。', r'Which part of his body can he not see because of the sticker? Give the heights above the floor.',
       r'$\dfrac{h+%s}{2}=%s$ 及 $%s$（1M）；看不見離地 %s m 至 %s m 的部分（1A）。' % (dp(e), dp(s1_), dp(s2_), dp(h1), dp(h2)),
       r'$\dfrac{h+%s}{2}=%s$ and $%s$ (1M); the part from %s m to %s m above the floor cannot be seen (1A).' % (dp(e), dp(s1_), dp(s2_), dp(h1), dp(h2)), '1M+1A'),
     P(1, 2, r'若他向後退，看不見的部分會改變嗎？', r'If he moves backwards, will the part he cannot see change?',
       r'不會；反射點的高度只取決於眼高和該點的高度，與距離無關。（1）', r'No; the height of the reflection point depends only on the eye level and the height of the point, not on the distance. (1)', '1')]))

# SQ17 中：站立與坐下
H, e, b, t, es, hs = 1.60, 1.50, 0.74, 1.70, 1.15, 1.25
Q.append(sq(2,
    r'一塊豎直平面鏡的下端離地 %s m，上端離地 %s m。一名學生身高 %s m，眼睛離地 %s m。' % (dp(b), dp(t), dp(H), dp(e)),
    r'A vertical plane mirror has its lower edge %s m and upper edge %s m above the floor. A student is %s m tall with his eyes %s m above the floor.' % (dp(b), dp(t), dp(H), dp(e)),
    [P(2, 3, r'證明他站在鏡前時能看見自己的全身。', r'Show that he can see his whole body when standing in front of the mirror.',
       r'最低可見點 $2(%s)-%s=%s$ m，低於地面，看見腳（1）；最高可見點 $2(%s)-%s=%s$ m $>%s$ m，看見頭頂（1）。' % (dp(b), dp(e), dp(2 * b - e), dp(t), dp(e), dp(2 * t - e), dp(H)),
       r'Lowest visible point $2(%s)-%s=%s$ m, below the floor, so the feet are seen (1); highest visible point $2(%s)-%s=%s$ m $>%s$ m, so the head is seen (1).' % (dp(b), dp(e), dp(2 * b - e), dp(t), dp(e), dp(2 * t - e), dp(H)), '1+1'),
     P(2, 2, r'他坐在鏡前的椅上，眼睛離地 %s m。求他在鏡中能看見的最低點離地多高。' % dp(es), r'He sits on a chair in front of the mirror with his eyes %s m above the floor. Find the height of the lowest point he can see in the mirror.' % dp(es),
       r'$\dfrac{h+%s}{2}=%s$（1M），$h=%s$ m（1A）' % (dp(es), dp(b), dp(2 * b - es)), r'$\dfrac{h+%s}{2}=%s$ (1M), $h=%s$ m (1A)' % (dp(es), dp(b), dp(2 * b - es)), '1M+1A'),
     P(1, 2, r'坐下時他的頭頂離地 %s m。他能看見自己的頭頂嗎？' % dp(hs), r'When seated, the top of his head is %s m above the floor. Can he see it?' % dp(hs),
       r'能：最高可見點 $2(%s)-%s=%s$ m，高於 %s m。（1）' % (dp(t), dp(es), dp(2 * t - es), dp(hs)), r'Yes: the highest visible point is $2(%s)-%s=%s$ m, above %s m. (1)' % (dp(t), dp(es), dp(2 * t - es), dp(hs)), '1')]))

# SQ18 中：數據表：不同眼高的學生
bt = 0.80
eh = [1.20, 1.30, 1.40]
lw = [2 * bt - x for x in eh]
Q.append(sq(2,
    r'三名學生輪流站在同一塊豎直平面鏡前，各自記錄在鏡中能看見自己身體的最低點離地多高，結果如下表。',
    r'Three students take turns to stand in front of the same vertical plane mirror. Each records the height above the floor of the lowest point of his body he can see in the mirror. The results are shown in the table.',
    [P(2, 3, r'利用其中一組數據，求鏡的下端離地多高。', r'Using one set of data, find the height of the lower edge of the mirror above the floor.',
       r'下端 $=\dfrac{%s+%s}{2}$（1M）$=%s$ m（1A）' % (dp(lw[0]), dp(eh[0]), dp(bt)), r'Lower edge $=\dfrac{%s+%s}{2}$ (1M) $=%s$ m (1A)' % (dp(lw[0]), dp(eh[0]), dp(bt)), '1M+1A'),
     P(1, 2, r'預測眼睛離地 1.52 m 的學生能看見的最低點。', r'Predict the lowest point seen by a student whose eyes are 1.52 m above the floor.',
       r'$2(%s)-1.52=%s$ m（1A）' % (dp(bt), dp(2 * bt - 1.52)), r'$2(%s)-1.52=%s$ m (1A)' % (dp(bt), dp(2 * bt - 1.52)), '1A'),
     P(1, 2, r'眼睛最少要離地多高，才能在這塊鏡中看見自己的腳？', r'What is the minimum eye level for a student to see his feet in this mirror?',
       r'$2\times%s=%s$ m（1A）' % (dp(bt), dp(2 * bt)), r'$2\times%s=%s$ m (1A)' % (dp(bt), dp(2 * bt)), '1A')],
    fig_zh=tablefig([('眼睛離地高度 / m', [dp(x) for x in eh]), ('最低可見點離地高度 / m', [dp(x) for x in lw])], hw=4.2),
    fig_en=tablefig([('eye level / m', [dp(x) for x in eh]), ('lowest point seen / m', [dp(x) for x in lw])], hw=3.6)))

# SQ19 中：看見整張海報
Wp, a, D, a2 = 1.8, 0.50, 2.5, 0.80
wmin = Wp * a / (a + D)
W2 = wmin * (a2 + D) / a2
Q.append(sq(2,
    r'下圖為俯視圖（不按比例）。一名顧客坐在牆上一塊平面鏡的正前方，眼睛 E 與鏡相距 %s m。他身後的牆與鏡平行，相距 %s m，牆上有一張闊 %s m 的海報，海報中央正對鏡的中央。' % (dp(a), sf(D, 2), sf(Wp, 2)),
    r'The figure shows a top view (not to scale). A customer sits directly in front of a plane mirror on a wall, with his eye E %s m from it. The wall behind him is parallel to the mirror and %s m from it; on it is a poster %s m wide whose centre is opposite the centre of the mirror.' % (dp(a), sf(D, 2), sf(Wp, 2)),
    [P(2, 3, r'求能讓他看見整張海報的鏡的最小闊度 $w$。', r'Find the minimum width $w$ of the mirror that lets him see the whole poster.',
       r'$w=%s\times\dfrac{%s}{%s+%s}$（1M）$=%s$ m（1A）' % (sf(Wp, 2), dp(a), dp(a), sf(D, 2), dp(wmin)), r'$w=%s\times\dfrac{%s}{%s+%s}$ (1M) $=%s$ m (1A)' % (sf(Wp, 2), dp(a), dp(a), sf(D, 2), dp(wmin)), '1M+1A'),
     P(2, 3, r'鏡的闊度等於 (a) 的答案。若顧客把椅子後移至離鏡 %s m，他還能看見整張海報嗎？以計算支持你的答案。' % dp(a2), r'The mirror width equals the answer to (a). If the customer moves his chair back to %s m from the mirror, can he still see the whole poster? Support your answer with a calculation.' % dp(a2),
       r'$W=%s\times\dfrac{%s+%s}{%s}=%s$ m（1M）；少於 %s m，不能（1A）。' % (dp(wmin), dp(a2), sf(D, 2), dp(a2), sf(W2, 2), sf(Wp, 2)), r'$W=%s\times\dfrac{%s+%s}{%s}=%s$ m (1M); less than %s m, so no (1A).' % (dp(wmin), dp(a2), sf(D, 2), dp(a2), sf(W2, 2), sf(Wp, 2)), '1M+1A')],
    **figs(stripfig, 0.5, a, D, wlab='$w$')))

# SQ20 中：校巴司機
M, N, E = (5, 12), (7, 12), (8, 9)
pts20 = [('A', 2, 3, 'left'), ('B', 5, 1, 'right'), ('C', 7, 6, 'right'), ('D', 1, 6, 'left')]
v20 = vis_list(M, N, E, pts20)
assert v20 == ['A', 'D']
Q.append(sq(2,
    TOPV_ZH + r'圖中是一輛校巴車廂的俯視圖（車頭向上）。司機的眼睛在 E，車頭裝有平面鏡 MN，讓司機看見車廂內的學生。A、B、C 和 D 是四名學生的位置。',
    TOPV_EN + r'The figure is a top view of the compartment of a school bus (front at the top). The driver’s eye is at E. A plane mirror MN at the front lets the driver see the students. A, B, C and D are the positions of four students.',
    [P(2, 1, r'在圖上畫出司機在鏡中的可見範圍。', r'Draw on the figure the driver’s field of view in the mirror.',
       r'$E^\prime$ 在 E 的正上方、鏡後 3 格（1）；由 $E^\prime$ 經 M、N 畫邊界線，向左下方張開（1）。', r'$E^\prime$ is directly above E, 3 squares behind the mirror (1); boundary lines from $E^\prime$ through M and N opening out downwards to the left (1).', '1+1'),
     P(1, 1, r'司機能在鏡中看見哪些學生？', r'Which students can the driver see in the mirror?', r'A 和 D（1A）', r'A and D (1A)', '1A'),
     P(1, 2, r'C 比 A 更接近鏡，為何司機看不見 C？', r'C is closer to the mirror than A. Why can the driver not see C?',
       r'能否看見取決於物體是否在可見範圍內（$E^\prime$ 與物體的連線是否經過鏡面），與距離無關；C 在範圍外。（1）', r'Whether an object is seen depends on whether it lies in the field of view (whether the line from $E^\prime$ to it passes through the mirror), not on its distance; C is outside the field. (1)', '1')],
    fig=gfig(9, 12, M, N, E, None, pts20, mpos=('above', 'above'))))


def lampfig(L, e, d1, h, d2, t, k=1.0, W=None):
    tz = {'zh': '天花板', 'en': 'ceiling'}[L]
    X = d1 * k
    s = PIC + r'\draw[line width=0.8pt] (-0.3,0) -- (%.3f,0);' % (X + 1.6)
    s += r'\draw[line width=0.8pt] (-0.3,%.3f) -- (%.3f,%.3f);' % (h * k + 0.42, X + 1.6, h * k + 0.42)
    s += r'\node[above,inner sep=2pt] at (%.3f,%.3f) {%s};' % (X + 0.9, h * k + 0.42, tz)
    s += r'\draw[line width=0.5pt] (0,0) -- (0,%.3f);' % (h * k + 0.42)
    s += mirror(0, 0.6 * k, 0, t * k, 1)
    s += lamp(d2 * k, h * k) + r'\node[left,inner sep=6pt] at (%.3f,%.3f) {L};' % (d2 * k, h * k)
    s += person(X, e + 0.1, e, k, lab=False)
    s += r'\node[left,inner sep=2pt,font=\footnotesize] at (%.3f,%.3f) {E};' % (X - 0.1, e * k)
    s += dimh(0, X, -0.4, '%s m' % sf(d1, 2))
    s += dimh(0, d2 * k, h * k - 0.85, '%s m' % sf(d2, 2), pos='below')
    s += r'\draw[gray] (%.3f,%.3f) -- (%.3f,%.3f);' % (X + 0.2, e * k, X + 0.7, e * k)
    s += dimv(X + 0.6, 0, e * k, '%s m' % dp(e))
    s += r'\draw[gray] (%.3f,%.3f) -- (%.3f,%.3f);' % (d2 * k + 0.45, h * k, X + 2.3, h * k)
    s += dimv(X + 2.2, 0, h * k, '%s m' % dp(h))
    return s + END


# SQ21 中：看見天花板上的燈
e, d1, h, d2, t = 1.55, 2.5, 2.75, 1.5, 2.10
ref = e + (h - e) * d1 / (d1 + d2)
d2n = 0.5
ref2 = e + (h - e) * d1 / (d1 + d2n)
Q.append(sq(2,
    r'一名學生站在離牆 %s m 處，眼睛 E 離地 %s m，望向牆上一塊豎直的平面鏡，鏡的上端離地 %s m。天花板上的燈 L 離地 %s m，離牆 %s m（不按比例）。' % (sf(d1, 2), dp(e), dp(t), dp(h), sf(d2, 2)),
    r'A student stands %s m from a wall with his eye E %s m above the floor, looking at a vertical plane mirror on the wall whose upper edge is %s m above the floor. A lamp L on the ceiling is %s m above the floor and %s m from the wall (not to scale).' % (sf(d1, 2), dp(e), dp(t), dp(h), sf(d2, 2)),
    [P(2, 3, r'由 L 發出、經鏡反射進入眼睛的光，須在牆上離地多高處反射？', r'At what height on the wall must light from L be reflected to enter the eye?',
       r'L 的像在牆後 %s m。$h_r=%s+(%s-%s)\times\dfrac{%s}{%s+%s}$（1M）$=%s$ m（1A）' % (sf(d2, 2), dp(e), dp(h), dp(e), sf(d1, 2), sf(d1, 2), sf(d2, 2), dp(ref)),
       r'The image of L is %s m behind the wall. $h_r=%s+(%s-%s)\times\dfrac{%s}{%s+%s}$ (1M) $=%s$ m (1A)' % (sf(d2, 2), dp(e), dp(h), dp(e), sf(d1, 2), sf(d1, 2), sf(d2, 2), dp(ref)), '1M+1A'),
     P(1, 1, r'他能在鏡中看見 L 嗎？', r'Can he see L in the mirror?', r'不能，%s m 高於鏡上端 %s m。（1）' % (dp(ref), dp(t)), r'No, %s m is above the upper edge (%s m). (1)' % (dp(ref), dp(t)), '1'),
     P(2, 3, r'若把燈改裝在離牆 %s m 處（高度不變），學生位置不變，所需的反射點會較高還是較低？以計算支持你的答案。' % dp(d2n), r'If the lamp is moved to %s m from the wall (same height) and the student stays where he is, will the required reflection point be higher or lower? Support your answer with a calculation.' % dp(d2n),
       r'$%s+(%s-%s)\times\dfrac{%s}{%s+%s}=%s$ m（1M）；較高（1A）。' % (dp(e), dp(h), dp(e), sf(d1, 2), sf(d1, 2), dp(d2n), dp(ref2)), r'$%s+(%s-%s)\times\dfrac{%s}{%s+%s}=%s$ m (1M); higher (1A).' % (dp(e), dp(h), dp(e), sf(d1, 2), sf(d1, 2), dp(d2n), dp(ref2)), '1M+1A')],
    **figs(lampfig, e, d1, h, d2, t)))


def floorfig(L, w, e, C, xs, kx=2.2, k=1.3):
    tz = {'zh': ('天花板', '地板', '平面鏡'), 'en': ('ceiling', 'floor', 'plane mirror')}[L]
    R = 3.4
    s = PIC + r'\draw[line width=0.8pt] (-%.2f,0) -- (%.2f,0); \draw[line width=0.8pt] (-%.2f,%.3f) -- (%.2f,%.3f);' % (R, R, R, C * k, R, C * k)
    s += r'\node[above,inner sep=2pt] at (-2.9,%.3f) {%s}; \node[below,inner sep=2pt] at (-2.9,0) {%s};' % (C * k, tz[0], tz[1])
    s += mirror(-w / 2 * kx, 0.04, w / 2 * kx, 0.04, -1) + r'\node[below,inner sep=3pt] at (%.3f,0) {%s};' % (w / 2 * kx + 0.6, tz[2])
    s += eye_l(0, e * k, -90, 'E', 'left')
    for i, x in enumerate(xs):
        s += lamp(x * kx, C * k - 0.42)
        s += r'\node[below,inner sep=2pt,font=\footnotesize] at (%.3f,%.3f) {L$_%d$};' % (x * kx, C * k - 0.85, i + 1)
    s += r'\draw[gray] (0.3,%.3f) -- (%.2f,%.3f);' % (e * k, R + 0.4, e * k)
    s += dimv(R + 0.3, 0, e * k, '%s m' % dp(e))
    s += r'\draw[gray] (%.2f,%.3f) -- (%.2f,%.3f) (%.2f,0) -- (%.2f,0);' % (R, C * k, R + 1.75, C * k, R, R + 1.75)
    s += dimv(R + 1.65, 0, C * k, '%s m' % dp(C))
    s += r'\draw[gray] (%.3f,%.3f) -- (%.3f,%.3f) (%.3f,%.3f) -- (%.3f,%.3f);' % (xs[0] * kx, C * k - 1.25, xs[0] * kx, C * k - 1.75, xs[1] * kx, C * k - 1.25, xs[1] * kx, C * k - 1.75)
    s += dimh(xs[0] * kx, xs[1] * kx, C * k - 1.65, '%s m' % dp(xs[1] - xs[0]), pos='below')
    return s + END


# SQ22 中：平放的鏡看天花板的燈
w, e, C = 0.50, 1.50, 3.0
xs = [-1.2, -0.6, 0.0, 0.6, 1.2]
Wc = w * (e + C) / e
nl = sum(1 for x in xs if abs(x) < Wc / 2)
assert nl == 3 and all(abs(abs(x) - Wc / 2) > 0.1 for x in xs)
Q.append(sq(2,
    r'一塊闊 %s m 的平面鏡平放在地上，反射面向上。一名學生的眼睛 E 在鏡中央正上方 %s m。天花板離地 %s m，天花板上有一行燈 L$_1$ 至 L$_5$，每兩盞相距 %s m，L$_3$ 在鏡中央的正上方（不按比例）。' % (dp(w), dp(e), dp(C), dp(0.6)),
    r'A plane mirror %s m wide lies flat on the floor with its reflecting surface facing up. A student’s eye E is %s m directly above the centre of the mirror. The ceiling is %s m above the floor and has a row of lamps L$_1$ to L$_5$, %s m apart, with L$_3$ directly above the centre of the mirror (not to scale).' % (dp(w), dp(e), dp(C), dp(0.6)),
    [P(1, 1, r'E 的像 $E^\prime$ 在哪裏？', r'Where is the image $E^\prime$ of E?', r'在鏡中央正下方 %s m（地板下）。（1）' % dp(e), r'%s m directly below the centre of the mirror (below the floor). (1)' % dp(e), '1A'),
     P(2, 3, r'求他在鏡中可看見天花板的闊度。', r'Find the width of the ceiling he can see in the mirror.',
       r'$W=%s\times\dfrac{%s+%s}{%s}$（1M）$=%s$ m（1A）' % (dp(w), dp(e), dp(C), dp(e), dp(Wc)), r'$W=%s\times\dfrac{%s+%s}{%s}$ (1M) $=%s$ m (1A)' % (dp(w), dp(e), dp(C), dp(e), dp(Wc)), '1M+1A'),
     P(1, 2, r'他能在鏡中看見多少盞燈？', r'How many lamps can he see in the mirror?',
       r'範圍在 L$_3$ 兩旁各 %s m 內，看見 L$_2$、L$_3$、L$_4$ 共 3 盞。（1）' % dp(Wc / 2), r'The region extends %s m on each side of L$_3$, so L$_2$, L$_3$ and L$_4$ — 3 lamps. (1)' % dp(Wc / 2), '1')],
    **figs(floorfig, w, e, C, xs)))

# SQ23 中：酒店接待處
M, N, E, V = (0, 5), (0, 8), (6, 2), (1, 11)
uV = upos(M, N, E, V)
yV = 5 + 3 * uV
assert not see(M, N, E, V) and see(M, (0, 10), E, V) and not see(M, (0, 9), E, V)
door = r'\draw[line width=2pt,gray] (0,5.5) -- (1.5,5.5); \node[above,inner sep=2pt] at (0.75,5.5) {%s};'
Q.append(sq(2,
    TOPV_ZH + r'酒店大堂左面牆上有平面鏡 MN。接待員的眼睛在 E。一名訪客站在大門前的 V 點。',
    TOPV_EN + r'A plane mirror MN is on the left wall of a hotel lobby. The receptionist’s eye is at E. A visitor stands at point V in front of the main entrance.',
    [P(2, 2, r'利用作圖，判斷接待員能否在鏡中看見 V 的訪客。', r'By drawing, determine whether the receptionist can see the visitor at V in the mirror.',
       r'$E^\prime$ 在 E 的正左方、鏡後 6 格；連接 $E^\prime$ 與 V（1）；交點在 N 上方約 %s 格，不在鏡上，看不見（1）。' % sf(yV - 8, 2), r'$E^\prime$ is directly left of E, 6 squares behind the mirror; join $E^\prime$ to V (1); the crossing point is about %s squares above N, off the mirror, so the visitor cannot be seen (1).' % sf(yV - 8, 2), '1+1'),
     P(2, 2, r'經理把鏡的 N 端向上延長。最少要延長多少格，接待員才能看見 V 的訪客？（鏡只能按整格延長）', r'The manager extends the mirror upwards at end N. By at least how many squares must it be extended for the receptionist to see the visitor at V? (The mirror can only be extended by a whole number of squares.)',
       r'交點在 N 上方 %s 格（1M）；1 格不足，要延長 2 格（向上取整，不是四捨五入）（1A）。' % sf(yV - 8, 2), r'The crossing point is %s squares above N (1M); 1 square is not enough, so 2 squares are needed (round up, not to the nearest whole number) (1A).' % sf(yV - 8, 2), '1M+1A')],
    fig_zh=gfig(9, 12, M, N, E, None, [('V', 1, 11, 'below right')], mpos=('left', 'left'), extra=door % '大門'),
    fig_en=gfig(9, 12, M, N, E, None, [('V', 1, 11, 'below right')], mpos=('left', 'left'), extra=door % 'entrance')))

# SQ24 中：解釋方法並應用
M, N, E = (2, 9), (6, 9), (9, 5)
assert see(M, N, E, (1, 5)) and not see(M, N, E, (3, 2))
Q.append(sq(2,
    TOPV_ZH + r'MN 是一塊平面鏡，一名學生的眼睛在 E，P 和 Q 是兩件細小的物體。',
    TOPV_EN + r'MN is a plane mirror. A student’s eye is at E. P and Q are two small objects.',
    [P(2, 3, r'解釋為何可見範圍的邊界線要由 E 的像 $E^\prime$ 經鏡的兩端畫出。', r'Explain why the boundary lines of the field of view are drawn from the image $E^\prime$ of E through the two ends of the mirror.',
       r'射入眼睛的反射光，反向延長後都經過 $E^\prime$（反射定律令 E 與 $E^\prime$ 對鏡面對稱）（1）；反射點必須在鏡上，最邊的反射光就是經 M、N 的光線，所以 $E^\prime M$、$E^\prime N$ 的延長線是邊界（1）。',
       r'Reflected rays entering the eye, when produced backwards, all pass through $E^\prime$ (by the law of reflection E and $E^\prime$ are symmetrical about the mirror) (1); the reflection point must lie on the mirror, so the extreme rays pass through M and N, and the extensions of $E^\prime M$ and $E^\prime N$ are the boundaries (1).', '1+1'),
     P(2, 2, r'利用作圖，判斷學生能否在鏡中看見 P 和 Q。', r'By drawing, determine whether the student can see P and Q in the mirror.',
       r'$E^\prime$ 在 E 的正上方、鏡後 4 格；連接 $E^\prime$ 與 P，經過 MN，看得見 P（1）；$E^\prime$ 與 Q 的連線在 N 的右方，看不見 Q（1）。', r'$E^\prime$ is directly above E, 4 squares behind the mirror; the line from $E^\prime$ to P passes through MN, so P is seen (1); the line from $E^\prime$ to Q passes to the right of N, so Q is not seen (1).', '1+1')],
    fig=gfig(11, 9, M, N, E, None, [('P', 1, 5, 'left'), ('Q', 3, 2, 'right')], mpos=('above', 'above'))))

# SQ25 難：眼睛不在鏡正前方
w, a, D, ex = 0.40, 0.50, 2.0, -0.25
kf = (a + D) / a
xl, xr = ex + (0 - ex) * kf, ex + (w - ex) * kf
xp = 3.6
need = xp - xr
mv = need * a / D
Q.append(sq(3,
    r'下圖為俯視圖（不按比例）。一塊闊 %s m 的平面鏡掛在牆上，左端為 M。一名學生的眼睛 E 在鏡前 %s m，並在 M 的左方 %s m。他身後有一幅與鏡平行、離鏡 %s m 的牆；O 是這幅牆上正對 M 的一點。' % (dp(w), dp(a), dp(-ex), sf(D, 2)),
    r'The figure shows a top view (not to scale). A plane mirror %s m wide hangs on a wall; its left end is M. A student’s eye E is %s m in front of the mirror and %s m to the left of M. Behind him is a wall parallel to the mirror and %s m from it; O is the point on this wall directly opposite M.' % (dp(w), dp(a), dp(-ex), sf(D, 2)),
    [P(3, 4, r'求他在鏡中看見的一段牆的兩端與 O 的距離。', r'Find the distances from O of the two ends of the part of the wall he sees in the mirror.',
       r'$E^\prime$ 在鏡後 %s m，放大倍數 $\dfrac{%s+%s}{%s}=%s$（1M）；近端：$-%s+%s\times%s=%s$ m（1A）；遠端：$-%s+%s\times%s=%s$ m，均在 O 的右方（1A）。' % (
           dp(a), dp(a), sf(D, 2), dp(a), sf(kf, 2), dp(-ex), dp(-ex), sf(kf, 2), dp(xl), dp(-ex), dp(w - ex), sf(kf, 2), dp(xr)),
       r'$E^\prime$ is %s m behind the mirror; scale factor $\dfrac{%s+%s}{%s}=%s$ (1M); near end: $-%s+%s\times%s=%s$ m (1A); far end: $-%s+%s\times%s=%s$ m, both to the right of O (1A).' % (
           dp(a), dp(a), sf(D, 2), dp(a), sf(kf, 2), dp(-ex), dp(-ex), sf(kf, 2), dp(xl), dp(-ex), dp(w - ex), sf(kf, 2), dp(xr)), '1M+1A+1A'),
     P(2, 3, r'牆上 O 右方 %s m 處掛有一個鐘。學生應沿與鏡平行的方向向哪一邊移動，最少移多遠，才能在鏡中看見這個鐘？' % sf(xp, 2), r'A clock hangs on the wall %s m to the right of O. In which direction, parallel to the mirror, and by at least how far must the student move to see the clock in the mirror?' % sf(xp, 2),
       r'學生移動 $s$，可見範圍向相反方向移動 $s\times\dfrac{%s}{%s}$；要右移 %s m（1M）；向左移 $%s\times\dfrac{%s}{%s}=%s$ m（1A）。' % (sf(D, 2), dp(a), dp(need), dp(need), dp(a), sf(D, 2), dp(mv)),
       r'When the student moves $s$, the field moves the opposite way by $s\times\dfrac{%s}{%s}$; it must move %s m to the right (1M); so he moves left by $%s\times\dfrac{%s}{%s}=%s$ m (1A).' % (sf(D, 2), dp(a), dp(need), dp(need), dp(a), sf(D, 2), dp(mv)), '1M+1A')],
    **figs(stripfig, w, a, D, ex=ex, mx=w / 2, exlab='%s m' % dp(-ex), extra=r'\node[below left,inner sep=1pt] at (0,0) {M}; \fill (0,@WALL) circle (1.6pt); \node[below,inner sep=2pt] at (0,@WALL) {O};')))

# SQ26 難：幼稚園的鏡（數據表）
kids = [(1.02, 0.92), (1.10, 0.99), (1.18, 1.07), (1.26, 1.15)]
bmax = min(x[1] for x in kids) / 2
tmin = max((x[0] + x[1]) / 2 for x in kids)
Lk = tmin - bmax
Q.append(sq(3,
    r'一間幼稚園要在課室牆上裝一塊豎直的平面鏡，讓下表四名小孩都能看見自己的全身。',
    r'A kindergarten wants to fix a vertical plane mirror on a classroom wall so that all four children in the table can see their whole bodies.',
    [P(2, 2, r'鏡的下端最高可離地多少？說明你用了哪名小孩的數據。', r'What is the greatest height of the lower edge above the floor? State whose data you used.',
       r'用眼睛最低的小孩甲（1）：$\dfrac{%s}{2}=%s$ m（1A）' % (dp(kids[0][1]), dp(bmax)), r'Use child A, whose eyes are lowest (1): $\dfrac{%s}{2}=%s$ m (1A)' % (dp(kids[0][1]), dp(bmax)), '1+1A'),
     P(2, 2, r'鏡的上端最低要離地多少？', r'What is the least height of the upper edge above the floor?',
       r'用最高的小孩丁：$\dfrac{%s+%s}{2}$（1M）$=%s$ m（1A）' % (dp(kids[3][0]), dp(kids[3][1]), dp(tmin)), r'Use the tallest child D: $\dfrac{%s+%s}{2}$ (1M) $=%s$ m (1A)' % (dp(kids[3][0]), dp(kids[3][1]), dp(tmin)), '1M+1A'),
     P(1, 1, r'求鏡的最短長度。', r'Find the minimum length of the mirror.', r'$%s-%s=%s$ m（1A）' % (dp(tmin), dp(bmax), dp(Lk)), r'$%s-%s=%s$ m (1A)' % (dp(tmin), dp(bmax), dp(Lk)), '1A'),
     P(1, 2, r'為何答案比最高的小孩身高的一半長？', r'Why is the answer longer than half the height of the tallest child?',
       r'一塊鏡要同時照顧眼睛最低的小孩（需要鏡的下端較低）和最高的小孩（需要鏡的上端較高）。（1）', r'One mirror must serve both the child with the lowest eyes (needs a low lower edge) and the tallest child (needs a high upper edge). (1)', '1')],
    fig_zh=tablefig([('小孩', ['甲', '乙', '丙', '丁']), ('身高 / m', [dp(x[0]) for x in kids]), ('眼睛離地高度 / m', [dp(x[1]) for x in kids])], hw=3.4, cw=1.2),
    fig_en=tablefig([('child', ['A', 'B', 'C', 'D']), ('height / m', [dp(x[0]) for x in kids]), ('eye level / m', [dp(x[1]) for x in kids])], hw=2.6, cw=1.2)))

# SQ27 難：看見整幅壁畫，最遠站多遠
w, D, Wm = 0.25, 3.0, 1.6
a1 = w * D / (Wm - w)
a2 = 2 * w * D / (Wm - 2 * w)
Q.append(sq(3,
    r'一名學生站在牆上一塊闊 %s m 的平面鏡的正前方。他身後的牆與鏡平行，相距 %s m，牆上有一幅闊 %s m 的壁畫，壁畫中央正對鏡的中央。' % (dp(w), sf(D, 2), sf(Wm, 2)),
    r'A student stands directly in front of the centre of a plane mirror %s m wide on a wall. The wall behind him is parallel to the mirror and %s m from it; on it is a mural %s m wide whose centre is opposite the centre of the mirror.' % (dp(w), sf(D, 2), sf(Wm, 2)),
    [P(1, 2, r'他走近鏡時，在鏡中可看見牆的闊度會怎樣改變？解釋你的答案。', r'As he walks towards the mirror, how does the width of the wall he can see change? Explain.',
       r'變大；$E^\prime$ 移近鏡，邊界線張開的角度變大。（1）', r'It increases; $E^\prime$ moves closer to the mirror so the boundary lines open out more. (1)', '1'),
     P(3, 4, r'他的眼睛最遠可以離鏡多少，仍能看見整幅壁畫？', r'What is the greatest distance of his eye from the mirror at which he can still see the whole mural?',
       r'$%s\times\dfrac{a+%s}{a}=%s$（1M）；$%s a=%s a+%s$（1M）；$a=%s$ m（1A）' % (dp(w), sf(D, 2), sf(Wm, 2), sf(Wm, 2), dp(w), dp(w * D), dp(a1)),
       r'$%s\times\dfrac{a+%s}{a}=%s$ (1M); $%s a=%s a+%s$ (1M); $a=%s$ m (1A)' % (dp(w), sf(D, 2), sf(Wm, 2), sf(Wm, 2), dp(w), dp(w * D), dp(a1)), '1M+1M+1A'),
     P(2, 3, r'若換上闊度為兩倍的鏡（中心不變），(b) 的答案會變成多少？', r'If a mirror twice as wide (same centre) is used, what does the answer to (b) become?',
       r'$a=\dfrac{%s\times%s}{%s-%s}$（1M）$=%s$ m（1A）' % (dp(2 * w), sf(D, 2), sf(Wm, 2), dp(2 * w), dp(a2)), r'$a=\dfrac{%s\times%s}{%s-%s}$ (1M) $=%s$ m (1A)' % (dp(2 * w), sf(D, 2), sf(Wm, 2), dp(2 * w), dp(a2)), '1M+1A')]))

# SQ28 難：由兩次量度推算鏡的闊度及牆的距離
a1_, a2_ = 0.50, 1.00
w_, D_ = 0.30, 2.0
W1_, W2_ = w_ * (a1_ + D_) / a1_, w_ * (a2_ + D_) / a2_
Q.append(sq(3,
    r'一名學生站在牆上一塊平面鏡的正前方，量度他在鏡中可看見身後牆（與鏡平行）的闊度 $W$。他在兩個不同距離 $a$ 量度，結果如下表。鏡的闊度 $w$ 及牆與鏡的距離 $D$ 都未知。',
    r'A student stands directly in front of a plane mirror on a wall and measures the width $W$ of the wall behind him (parallel to the mirror) that he can see in the mirror. He measures at two different distances $a$, as shown in the table. The mirror width $w$ and the mirror–wall distance $D$ are unknown.',
    [P(2, 3, r'證明 $W=w+\dfrac{wD}{a}$。', r'Show that $W=w+\dfrac{wD}{a}$.',
       r'$E^\prime$ 與鏡相距 $a$，與牆相距 $a+D$；相似三角形 $\dfrac{W}{w}=\dfrac{a+D}{a}$（1）；所以 $W=w\left(1+\dfrac{D}{a}\right)=w+\dfrac{wD}{a}$（1）。',
       r'$E^\prime$ is $a$ from the mirror and $a+D$ from the wall; similar triangles give $\dfrac{W}{w}=\dfrac{a+D}{a}$ (1); so $W=w\left(1+\dfrac{D}{a}\right)=w+\dfrac{wD}{a}$ (1).', '1+1'),
     P(3, 4, r'求 $w$ 和 $D$。', r'Find $w$ and $D$.',
       r'$%s=w+\dfrac{wD}{%s}$，$%s=w+\dfrac{wD}{%s}$（1M）；相減：$wD=%s$（1M）；$w=%s$ m，$D=%s$ m（1A）' % (dp(W1_), dp(a1_), dp(W2_), dp(a2_), dp(w_ * D_), dp(w_), sf(D_, 2)),
       r'$%s=w+\dfrac{wD}{%s}$, $%s=w+\dfrac{wD}{%s}$ (1M); subtracting: $wD=%s$ (1M); $w=%s$ m, $D=%s$ m (1A)' % (dp(W1_), dp(a1_), dp(W2_), dp(a2_), dp(w_ * D_), dp(w_), sf(D_, 2)), '1M+1M+1A')],
    fig=tablefig([('$a$ / m', [dp(a1_), dp(a2_)]), ('$W$ / m', [dp(W1_), dp(W2_)])], hw=1.8, cw=1.6)))

# SQ29 難：短鏡看自己與看朋友
H, e, Lm, d1, Hf = 1.66, 1.56, 0.50, 0.60, 1.70
D2 = Hf * d1 / Lm - d1
bfr = e * D2 / (d1 + D2)
tfr = e + (Hf - e) * d1 / (d1 + D2)
assert abs(tfr - bfr - Lm) < 1e-9
Q.append(sq(3,
    r'衣櫃門上有一塊長 %s m 的豎直平面鏡，鏡的高度可以調校。一名學生身高 %s m，眼睛離地 %s m，站在鏡前 %s m。' % (dp(Lm), dp(H), dp(e), dp(d1)),
    r'A wardrobe door carries a vertical plane mirror %s m long whose height can be adjusted. A student %s m tall, with eyes %s m above the floor, stands %s m in front of it.' % (dp(Lm), dp(H), dp(e), dp(d1)),
    [P(1, 2, r'解釋為何無論怎樣調校，他都不能在鏡中看見自己的全身。', r'Explain why, however the mirror is adjusted, he cannot see his whole body in it.',
       r'看見全身最少需要 $\dfrac{%s}{2}=%s$ m 長的鏡，比 %s m 長。（1）' % (dp(H), dp(H / 2), dp(Lm)), r'Seeing the whole body needs a mirror at least $\dfrac{%s}{2}=%s$ m long, longer than %s m. (1)' % (dp(H), dp(H / 2), dp(Lm)), '1'),
     P(2, 3, r'一名身高 %s m 的朋友站在他身後。朋友最少要離鏡多遠，學生才可能在這塊鏡中看見朋友的全身？' % dp(Hf), r'A friend %s m tall stands behind him. At least how far from the mirror must the friend be for the student to be able to see the friend’s whole body in this mirror?' % dp(Hf),
       r'$%s\times\dfrac{%s}{%s+d}=%s$（1M），$d=%s$ m（1A）' % (dp(Hf), dp(d1), dp(d1), dp(Lm), dp(D2)), r'$%s\times\dfrac{%s}{%s+d}=%s$ (1M), $d=%s$ m (1A)' % (dp(Hf), dp(d1), dp(d1), dp(Lm), dp(D2)), '1M+1A'),
     P(2, 3, r'朋友站在 (b) 所求的位置。鏡的下端應調校至離地多高？', r'The friend stands at the position found in (b). How high above the floor should the lower edge of the mirror be set?',
       r'朋友的腳的光在 $%s\times\dfrac{%s}{%s+%s}$（1M）$=%s$ m 處反射（1A）。' % (dp(e), dp(D2), dp(d1), dp(D2), dp(bfr)), r'Light from the friend’s feet is reflected at $%s\times\dfrac{%s}{%s+%s}$ (1M) $=%s$ m (1A).' % (dp(e), dp(D2), dp(d1), dp(D2), dp(bfr)), '1M+1A')]))

# SQ30 難：看見身後牆上的鐘
e, t, hc, D = 1.50, 1.80, 2.40, 3.5
a0 = 2.5
r0 = e + (hc - e) * a0 / (a0 + D)
amax = (t - e) * D / (hc - t)
Q.append(sq(3,
    r'一名學生的眼睛離地 %s m，面向牆上一塊豎直的平面鏡，鏡的上端離地 %s m，下端很低。他身後的牆與鏡平行，相距 %s m，牆上離地 %s m 處掛有一個細小的鐘。' % (dp(e), dp(t), sf(D, 2), dp(hc)),
    r'A student whose eyes are %s m above the floor faces a vertical plane mirror on a wall; its upper edge is %s m above the floor and its lower edge is very low. The wall behind him is parallel to the mirror, %s m from it, and a small clock hangs on it %s m above the floor.' % (dp(e), dp(t), sf(D, 2), dp(hc)),
    [P(2, 3, r'學生站在離鏡 %s m 處。他能在鏡中看見鐘嗎？以計算支持你的答案。' % sf(a0, 2), r'The student stands %s m from the mirror. Can he see the clock in the mirror? Support your answer with a calculation.' % sf(a0, 2),
       r'反射點高度 $%s+(%s-%s)\times\dfrac{%s}{%s+%s}=%s$ m（1M）；高於鏡上端 %s m，看不見（1A）。' % (dp(e), dp(hc), dp(e), sf(a0, 2), sf(a0, 2), sf(D, 2), dp(r0), dp(t)),
       r'Reflection height $%s+(%s-%s)\times\dfrac{%s}{%s+%s}=%s$ m (1M); above the upper edge %s m, so he cannot (1A).' % (dp(e), dp(hc), dp(e), sf(a0, 2), sf(a0, 2), sf(D, 2), dp(r0), dp(t)), '1M+1A'),
     P(3, 4, r'他應走近鏡還是遠離鏡？求他與鏡的最大距離，使他剛好能看見鐘。', r'Should he move towards or away from the mirror? Find his greatest distance from the mirror at which he can just see the clock.',
       r'走近鏡（1）；$%s+(%s-%s)\times\dfrac{a}{a+%s}=%s$（1M）；$a=%s$ m（1A）' % (dp(e), dp(hc), dp(e), sf(D, 2), dp(t), dp(amax)),
       r'Towards the mirror (1); $%s+(%s-%s)\times\dfrac{a}{a+%s}=%s$ (1M); $a=%s$ m (1A)' % (dp(e), dp(hc), dp(e), sf(D, 2), dp(t), dp(amax)), '1+1M+1A')]))

# =====================================================================
# S（短計算）
# =====================================================================
# S1 易
H = 1.52
Q.append(s(1, 2, 3,
    r'一名學生身高 %s m。他要在一塊豎直的平面鏡中看見自己的全身，鏡最少要多長？' % dp(H),
    r'A student is %s m tall. What is the minimum length of a vertical plane mirror in which he can see his whole body?' % dp(H),
    r'最短長度為身高的一半（1M）：$\dfrac{%s}{2}=%s$ m（1A）' % (dp(H), dp(H / 2)),
    r'The minimum length is half the height (1M): $\dfrac{%s}{2}=%s$ m (1A)' % (dp(H), dp(H / 2))))

# S2 易
e = 1.62
Q.append(s(1, 2, 3,
    r'一名學生的眼睛離地 %s m。要在豎直的平面鏡中剛好看見自己的腳，鏡的下端最高可離地多少？' % dp(e),
    r'A student’s eyes are %s m above the floor. To just see his feet in a vertical plane mirror, what is the greatest height of the lower edge of the mirror above the floor?' % dp(e),
    r'由腳發出的光在眼與腳的中間高度反射（1M）：$\dfrac{%s}{2}=%s$ m（1A）' % (dp(e), dp(e / 2)),
    r'Light from the feet is reflected midway between feet and eyes (1M): $\dfrac{%s}{2}=%s$ m (1A)' % (dp(e), dp(e / 2))))

# S3 易
H, e, cap = 1.70, 1.60, 0.05
top = H + cap
Q.append(s(1, 2, 3,
    r'一名學生身高 %s m，眼睛離地 %s m。他戴上一頂厚 %s m 的帽。要在豎直的平面鏡中看見帽頂，鏡的上端最低要離地多少？' % (dp(H), dp(e), dp(cap)),
    r'A student is %s m tall with his eyes %s m above the floor. He wears a cap %s m thick. To see the top of the cap in a vertical plane mirror, what is the least height of the upper edge of the mirror above the floor?' % (dp(H), dp(e), dp(cap)),
    r'帽頂離地 %s m（1M）；上端 $=\dfrac{%s+%s}{2}=%s$ m（1A）' % (dp(top), dp(top), dp(e), dp((top + e) / 2)),
    r'The top of the cap is %s m above the floor (1M); upper edge $=\dfrac{%s+%s}{2}=%s$ m (1A)' % (dp(top), dp(top), dp(e), dp((top + e) / 2))))

# S4 易
b = 0.79
Q.append(s(1, 2, 3,
    r'一名學生站在一塊豎直的平面鏡前，鏡的下端離地 %s m。他剛好看見自己的腳。他的眼睛離地多高？' % dp(b),
    r'A student stands in front of a vertical plane mirror whose lower edge is %s m above the floor. He can just see his feet. How high above the floor are his eyes?' % dp(b),
    r'鏡下端在眼高的一半（1M）：$e=2\times%s=%s$ m（1A）' % (dp(b), dp(2 * b)),
    r'The lower edge is at half the eye level (1M): $e=2\times%s=%s$ m (1A)' % (dp(b), dp(2 * b))))

# S5 易
Lm, t = 0.86, 1.67
H = 2 * Lm
e = 2 * t - H
Q.append(s(1, 2, 3,
    r'一塊長 %s m 的豎直平面鏡上端離地 %s m，剛好是讓一名學生看見自己全身的最短的鏡。求這名學生的身高及眼睛離地的高度。' % (dp(Lm), dp(t)),
    r'A vertical plane mirror %s m long, with its upper edge %s m above the floor, is just the shortest mirror that lets a student see his whole body. Find the student’s height and the height of his eyes above the floor.' % (dp(Lm), dp(t)),
    r'身高 $=2\times%s=%s$ m（1A）；$\dfrac{%s+e}{2}=%s$，$e=%s$ m（1A）' % (dp(Lm), dp(H), dp(H), dp(t), dp(e)),
    r'Height $=2\times%s=%s$ m (1A); $\dfrac{%s+e}{2}=%s$, $e=%s$ m (1A)' % (dp(Lm), dp(H), dp(H), dp(t), dp(e))))

# S6 易
w, a, D = 0.50, 1.0, 2.0
Q.append(s(1, 2, 3,
    r'一名學生站在一塊闊 %s m 的平面鏡正前方 %s m。他身後的牆與鏡平行，相距 %s m。他在鏡中可看見身後牆的闊度是多少？' % (dp(w), sf(a, 2), sf(D, 2)),
    r'A student stands %s m directly in front of a plane mirror %s m wide. The wall behind him is parallel to the mirror and %s m from it. What width of the wall behind him can he see in the mirror?' % (sf(a, 2), dp(w), sf(D, 2)),
    r'$W=%s\times\dfrac{%s+%s}{%s}$（1M）$=%s$ m（1A）' % (dp(w), sf(a, 2), sf(D, 2), sf(a, 2), sf(w * (a + D) / a, 2)),
    r'$W=%s\times\dfrac{%s+%s}{%s}$ (1M) $=%s$ m (1A)' % (dp(w), sf(a, 2), sf(D, 2), sf(a, 2), sf(w * (a + D) / a, 2))))

# S7 中
b, e = 0.85, 1.45
Q.append(s(2, 2, 3,
    r'一塊豎直平面鏡的下端離地 %s m。一名眼睛離地 %s m 的學生站在鏡前。他在鏡中能看見自己身體的最低點離地多高？' % (dp(b), dp(e)),
    r'The lower edge of a vertical plane mirror is %s m above the floor. A student whose eyes are %s m above the floor stands in front of it. How high above the floor is the lowest point of his body that he can see in the mirror?' % (dp(b), dp(e)),
    r'$\dfrac{h+%s}{2}=%s$（1M），$h=%s$ m（1A）' % (dp(e), dp(b), dp(2 * b - e)),
    r'$\dfrac{h+%s}{2}=%s$ (1M), $h=%s$ m (1A)' % (dp(e), dp(b), dp(2 * b - e))))

# S8 中
t, e = 1.55, 1.65
Q.append(s(2, 2, 3,
    r'洗手間的一塊豎直平面鏡上端離地 %s m。一名眼睛離地 %s m 的學生站在鏡前。他在鏡中能看見自己身體的最高點離地多高？他能看見自己的眼睛嗎？' % (dp(t), dp(e)),
    r'The upper edge of a vertical plane mirror in a washroom is %s m above the floor. A student whose eyes are %s m above the floor stands in front of it. How high above the floor is the highest point of his body he can see? Can he see his own eyes?' % (dp(t), dp(e)),
    r'$h=2(%s)-%s=%s$ m（1A）；這高度低於眼睛（%s m）——眼睛比鏡上端還高，所以看不見自己的眼睛（1）。' % (dp(t), dp(e), dp(2 * t - e), dp(e)),
    r'$h=2(%s)-%s=%s$ m (1A); this is below his eyes (%s m) — his eyes are higher than the upper edge of the mirror, so he cannot see them (1).' % (dp(t), dp(e), dp(2 * t - e), dp(e))))

# S9 中
Lm, b, H, e = 0.80, 0.74, 1.62, 1.52
t = b + Lm
Q.append(s(2, 3, 4,
    r'一塊長 %s m 的豎直平面鏡，下端離地 %s m。一名學生身高 %s m，眼睛離地 %s m。他能否在鏡中看見自己的全身？以計算解釋。' % (dp(Lm), dp(b), dp(H), dp(e)),
    r'A vertical plane mirror %s m long has its lower edge %s m above the floor. A student is %s m tall with his eyes %s m above the floor. Can he see his whole body in the mirror? Explain with calculations.' % (dp(Lm), dp(b), dp(H), dp(e)),
    r'看見腳需下端 $\le%s$ m，%s m 符合（1）；鏡上端在 %s m，看見頭頂需上端 $\ge\dfrac{%s+%s}{2}=%s$ m（1）；不符合，所以看不見頭頂，不能看見全身（1）。' % (dp(e / 2), dp(b), dp(t), dp(H), dp(e), dp((H + e) / 2)),
    r'Seeing the feet needs the lower edge $\le%s$ m; %s m satisfies this (1). The upper edge is at %s m, but seeing the head needs $\ge\dfrac{%s+%s}{2}=%s$ m (1); not satisfied, so he cannot see the top of his head nor his whole body (1).' % (dp(e / 2), dp(b), dp(t), dp(H), dp(e), dp((H + e) / 2))))

# S10 中
Hf, d1, d2 = 1.80, 1.2, 3.6
Q.append(s(2, 2, 3,
    r'一名學生站在一塊豎直平面鏡前 %s m。他身後一名身高 %s m 的朋友與鏡相距 %s m。要讓學生在鏡中看見朋友的全身，鏡最少要多長？' % (sf(d1, 2), dp(Hf), sf(d2, 2)),
    r'A student stands %s m in front of a vertical plane mirror. Behind him, a friend %s m tall is %s m from the mirror. What is the minimum length of mirror for the student to see his friend’s whole body?' % (sf(d1, 2), dp(Hf), sf(d2, 2)),
    r'$L=%s\times\dfrac{%s}{%s+%s}$（1M）$=%s$ m（1A）' % (dp(Hf), sf(d1, 2), sf(d1, 2), sf(d2, 2), dp(Hf * d1 / (d1 + d2))),
    r'$L=%s\times\dfrac{%s}{%s+%s}$ (1M) $=%s$ m (1A)' % (dp(Hf), sf(d1, 2), sf(d1, 2), sf(d2, 2), dp(Hf * d1 / (d1 + d2)))))

# S11 中
w, a, D, v = 0.36, 0.90, 2.7, 0.60
Lc = w * (a + D) / a
Q.append(s(2, 3, 4,
    r'一塊闊 %s m 的平面鏡掛在牆上，一名學生的眼睛在鏡中央正前方 %s m。一隻小狗以 %s m s$^{-1}$ 沿一條與鏡平行、離鏡 %s m 的直線在他身後走過。學生能在鏡中看見小狗多少時間？' % (dp(w), dp(a), dp(v), sf(D, 2)),
    r'A plane mirror %s m wide hangs on a wall, and a student’s eye is %s m directly in front of its centre. A puppy walks behind him at %s m s$^{-1}$ along a straight line parallel to the mirror and %s m from it. For how long can the student see the puppy in the mirror?' % (dp(w), dp(a), dp(v), sf(D, 2)),
    r'$L=%s\times\dfrac{%s+%s}{%s}$（1M）$=%s$ m（1A）；$t=\dfrac{%s}{%s}=%s$ s（1A）' % (dp(w), dp(a), sf(D, 2), dp(a), dp(Lc), dp(Lc), dp(v), sf(Lc / v, 2)),
    r'$L=%s\times\dfrac{%s+%s}{%s}$ (1M) $=%s$ m (1A); $t=\dfrac{%s}{%s}=%s$ s (1A)' % (dp(w), dp(a), sf(D, 2), dp(a), dp(Lc), dp(Lc), dp(v), sf(Lc / v, 2))))

# S12 中
Wp, a, D = 2.0, 0.75, 3.0
Q.append(s(2, 2, 3,
    r'一名學生坐在牆上一塊平面鏡的正前方，眼睛與鏡相距 %s m。他身後的牆與鏡平行，相距 %s m，牆上有一塊闊 %s m 的白板，白板中央正對鏡的中央。要讓他在鏡中看見整塊白板，鏡最少要多闊？' % (dp(a), sf(D, 2), sf(Wp, 2)),
    r'A student sits directly in front of a plane mirror on a wall, with his eye %s m from it. The wall behind him is parallel to the mirror and %s m from it; on it is a whiteboard %s m wide whose centre is opposite the centre of the mirror. What is the minimum width of the mirror for him to see the whole whiteboard?' % (dp(a), sf(D, 2), sf(Wp, 2)),
    r'$w=%s\times\dfrac{%s}{%s+%s}$（1M）$=%s$ m（1A）' % (sf(Wp, 2), dp(a), dp(a), sf(D, 2), dp(Wp * a / (a + D))),
    r'$w=%s\times\dfrac{%s}{%s+%s}$ (1M) $=%s$ m (1A)' % (sf(Wp, 2), dp(a), dp(a), sf(D, 2), dp(Wp * a / (a + D)))))

# S13 中
b, e = 0.70, 1.00
Q.append(s(2, 2, 3,
    r'一塊全身鏡的下端離地 %s m。一名小孩的眼睛離地 %s m，站在鏡前。他看不見自己身體離地多少以下的部分？' % (dp(b), dp(e)),
    r'The lower edge of a full-length mirror is %s m above the floor. A child whose eyes are %s m above the floor stands in front of it. Below what height above the floor can he not see his body?' % (dp(b), dp(e)),
    r'$\dfrac{h+%s}{2}=%s$（1M），$h=%s$ m；他看不見離地 %s m 以下的部分（1A）。' % (dp(e), dp(b), dp(2 * b - e), dp(2 * b - e)),
    r'$\dfrac{h+%s}{2}=%s$ (1M), $h=%s$ m; he cannot see the part below %s m (1A).' % (dp(e), dp(b), dp(2 * b - e), dp(2 * b - e))))

# S14 中：看見朋友頭頂的反射點
e, d1, Hf, d2 = 1.50, 1.0, 1.80, 2.0
rh = e + (Hf - e) * d1 / (d1 + d2)
Q.append(s(2, 2, 3,
    r'一名學生站在一塊豎直平面鏡前 %s m，眼睛離地 %s m。一名身高 %s m 的朋友站在他身後，離鏡 %s m。由朋友頭頂發出、經鏡反射進入學生眼睛的光，在鏡上離地多高處反射？' % (sf(d1, 2), dp(e), dp(Hf), sf(d2, 2)),
    r'A student stands %s m in front of a vertical plane mirror with his eyes %s m above the floor. A friend %s m tall stands behind him, %s m from the mirror. Light from the top of the friend’s head is reflected by the mirror into the student’s eye. At what height above the floor is it reflected?' % (sf(d1, 2), dp(e), dp(Hf), sf(d2, 2)),
    r'$h=%s+(%s-%s)\times\dfrac{%s}{%s+%s}$（1M）$=%s$ m（1A）' % (dp(e), dp(Hf), dp(e), sf(d1, 2), sf(d1, 2), sf(d2, 2), dp(rh)),
    r'$h=%s+(%s-%s)\times\dfrac{%s}{%s+%s}$ (1M) $=%s$ m (1A)' % (dp(e), dp(Hf), dp(e), sf(d1, 2), sf(d1, 2), sf(d2, 2), dp(rh))))

# S15 中：鏡上被遮的部分
c1, c2, e = 1.00, 1.20, 1.60
Q.append(s(2, 3, 4,
    r'一名學生的眼睛離地 %s m，站在一塊大型豎直平面鏡前。鏡上離地 %s m 至 %s m 的部分貼了一張廣告紙。他看不見自己身體離地多少至多少的部分？' % (dp(e), dp(c1), dp(c2)),
    r'A student whose eyes are %s m above the floor stands in front of a large vertical plane mirror. A poster covers the part of the mirror from %s m to %s m above the floor. Between what heights above the floor can he not see his body?' % (dp(e), dp(c1), dp(c2)),
    r'離地 $h$ 的點在 $\dfrac{h+%s}{2}$ 反射（1M）；$h=2(%s)-%s=%s$ m 及 $2(%s)-%s=%s$ m（1A）；看不見 %s m 至 %s m 的部分（1A）。' % (dp(e), dp(c1), dp(e), dp(2 * c1 - e), dp(c2), dp(e), dp(2 * c2 - e), dp(2 * c1 - e), dp(2 * c2 - e)),
    r'A point at height $h$ is reflected at $\dfrac{h+%s}{2}$ (1M); $h=2(%s)-%s=%s$ m and $2(%s)-%s=%s$ m (1A); the part from %s m to %s m cannot be seen (1A).' % (dp(e), dp(c1), dp(e), dp(2 * c1 - e), dp(c2), dp(e), dp(2 * c2 - e), dp(2 * c1 - e), dp(2 * c2 - e))))

# S16 中：橫移
a, D, sft = 0.60, 1.8, 0.30
Q.append(s(2, 2, 3,
    r'一名學生站在牆上一塊平面鏡前 %s m，從鏡中看見身後一幅與鏡平行、離鏡 %s m 的牆的一段。他沿與鏡平行的方向向左移 %s m。他在牆上看見的一段向哪一方向移動多遠？' % (dp(a), sf(D, 2), dp(sft)),
    r'A student stands %s m in front of a plane mirror on a wall and sees part of the wall behind him, which is parallel to the mirror and %s m from it. He moves %s m to the left, parallel to the mirror. In which direction and how far does the part of the wall he sees move?' % (dp(a), sf(D, 2), dp(sft)),
    r'移動距離 $=%s\times\dfrac{%s}{%s}$（1M）$=%s$ m，向右（1A）。' % (dp(sft), sf(D, 2), dp(a), dp(sft * D / a)),
    r'Shift $=%s\times\dfrac{%s}{%s}$ (1M) $=%s$ m, to the right (1A).' % (dp(sft), sf(D, 2), dp(a), dp(sft * D / a))))

# S17 難：地板上最近可見點
e, d, b = 1.70, 0.85, 0.50
Q.append(s(3, 3, 4,
    r'一名學生的眼睛離地 %s m，站在離牆 %s m 處，望向牆上一塊豎直的平面鏡，鏡的下端離地 %s m。他與牆之間的地板上，最近牆而又能在鏡中看見的一點離牆多遠？' % (dp(e), dp(d), dp(b)),
    r'A student whose eyes are %s m above the floor stands %s m from a wall and looks at a vertical plane mirror on it, whose lower edge is %s m above the floor. How far from the wall is the point on the floor between him and the wall that is nearest the wall and can be seen in the mirror?' % (dp(e), dp(d), dp(b)),
    r'離牆 $x$ 的點的像在牆後 $x$；眼與像的連線在牆上高度 $\dfrac{%s x}{%s+x}$（1M）；令 $=%s$（1M）；$x=%s$ m（1A）' % (dp(e), dp(d), dp(b), dp(b * d / (e - b))),
    r'The image of a point $x$ from the wall is $x$ behind it; the line from the eye meets the wall at height $\dfrac{%s x}{%s+x}$ (1M); set $=%s$ (1M); $x=%s$ m (1A)' % (dp(e), dp(d), dp(b), dp(b * d / (e - b)))))

# S18 難：平放的鏡
w, e, C = 0.30, 1.20, 2.70
Q.append(s(3, 2, 3,
    r'一塊闊 %s m 的平面鏡平放在地上，反射面向上。一名學生的眼睛在鏡中央正上方 %s m。天花板離地 %s m。他在鏡中可看見天花板多闊的一段？' % (dp(w), dp(e), dp(C)),
    r'A plane mirror %s m wide lies flat on the floor, reflecting surface up. A student’s eye is %s m directly above its centre. The ceiling is %s m above the floor. What width of the ceiling can he see in the mirror?' % (dp(w), dp(e), dp(C)),
    r'$E^\prime$ 在地板下 %s m，與天花板相距 %s m（1M）；$W=%s\times\dfrac{%s}{%s}=%s$ m（1A）' % (dp(e), dp(e + C), dp(w), dp(e + C), dp(e), dp(w * (e + C) / e)),
    r'$E^\prime$ is %s m below the floor, %s m from the ceiling (1M); $W=%s\times\dfrac{%s}{%s}=%s$ m (1A)' % (dp(e), dp(e + C), dp(w), dp(e + C), dp(e), dp(w * (e + C) / e))))

# S19 難：最遠距離
w, D, Wn = 0.20, 2.8, 1.0
Q.append(s(3, 3, 4,
    r'一名學生站在一塊闊 %s m 的平面鏡正前方，想從鏡中看見身後牆上一段闊 %s m 的範圍（範圍中央正對鏡的中央）。牆與鏡平行，相距 %s m。他的眼睛最遠可離鏡多少？' % (dp(w), sf(Wn, 2), sf(D, 2)),
    r'A student stands directly in front of the centre of a plane mirror %s m wide and wants to see a %s m wide part of the wall behind him (its centre opposite the centre of the mirror). The wall is parallel to the mirror and %s m from it. What is the greatest distance his eye can be from the mirror?' % (dp(w), sf(Wn, 2), sf(D, 2)),
    r'$%s\times\dfrac{a+%s}{a}=%s$（1M）；$%s a=%s a+%s$（1M）；$a=%s$ m（1A）' % (dp(w), sf(D, 2), sf(Wn, 2), sf(Wn, 2), dp(w), dp(w * D), dp(w * D / (Wn - w))),
    r'$%s\times\dfrac{a+%s}{a}=%s$ (1M); $%s a=%s a+%s$ (1M); $a=%s$ m (1A)' % (dp(w), sf(D, 2), sf(Wn, 2), sf(Wn, 2), dp(w), dp(w * D), dp(w * D / (Wn - w)))))

# S20 難：走過時看見海報
w, Do, a, v = 0.30, 2.0, 0.80, 0.60
Lr = w * (Do + a) / Do
Q.append(s(3, 3, 4,
    r'牆上貼有一張細小的海報。對面牆上有一塊闊 %s m 的平面鏡，與海報所在的牆平行，相距 %s m，海報正對鏡的中央。一名學生以 %s m s$^{-1}$ 沿一條與鏡平行、離鏡 %s m 的直線走過。他能在鏡中看見海報多少時間？（學生的頭不會擋住光線。）' % (dp(w), sf(Do, 2), dp(v), dp(a)),
    r'A small poster is stuck on a wall. On the opposite wall is a plane mirror %s m wide, parallel to the poster’s wall and %s m from it; the poster is opposite the centre of the mirror. A student walks at %s m s$^{-1}$ along a straight line parallel to the mirror and %s m from it. For how long can he see the poster in the mirror? (His head does not block the light.)' % (dp(w), sf(Do, 2), dp(v), dp(a)),
    r'光路可逆，眼睛須在海報的可見範圍內；海報的像在鏡後 %s m（1M）；範圍闊 $%s\times\dfrac{%s+%s}{%s}=%s$ m（1A）；$t=\dfrac{%s}{%s}=%s$ s（1A）' % (sf(Do, 2), dp(w), sf(Do, 2), dp(a), sf(Do, 2), dp(Lr), dp(Lr), dp(v), sf(Lr / v, 2)),
    r'By reversibility the eye must be inside the poster’s field of view; the poster’s image is %s m behind the mirror (1M); width $%s\times\dfrac{%s+%s}{%s}=%s$ m (1A); $t=\dfrac{%s}{%s}=%s$ s (1A)' % (sf(Do, 2), dp(w), sf(Do, 2), dp(a), sf(Do, 2), dp(Lr), dp(Lr), dp(v), sf(Lr / v, 2))))


# =====================================================================
def _selfcheck():
    from collections import Counter
    kinds = Counter(q['kind'] for q in Q)
    assert kinds == {'MC': 50, 'SQ': 30, 'S': 20}, kinds
    for opts, cor, let in CHECK:
        assert len(opts) == 4 and len(set(opts)) == 4, opts
        assert opts['ABCD'.index(let)] == cor, (opts, cor, let)
    dd = Counter(q['diff'] for q in Q)
    assert abs(dd[1] - 30) <= 3 and abs(dd[2] - 50) <= 4 and abs(dd[3] - 20) <= 3, dd
    for q in Q:
        if q['kind'] == 'SQ':
            assert 2 <= sum(p['marks'] for p in q['parts']) <= 8 and 2 <= len(q['parts']) <= 4
        if q['kind'] == 'S':
            assert 2 <= q['marks'] <= 3
        txt = repr(q)
        assert '上題' not in txt and '<br>' not in txt
    ans = Counter(q['answer'] for q in Q if q['kind'] == 'MC')
    sqfig = sum(1 for q in Q if q['kind'] == 'SQ' and ('fig' in q or 'fig_zh' in q))
    assert sqfig >= 15
    return kinds, dd, ans, sqfig


if __name__ == '__main__' or True:
    _R = _selfcheck()
    if __name__ == '__main__':
        print(_R)
