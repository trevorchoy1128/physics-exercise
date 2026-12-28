# C3 新題（批次 C3-b3）：比例尺作圖（求像距及像高）
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import math
import random
from decimal import Decimal, ROUND_HALF_UP

TOPICS = {'scale': {'zh': '比例尺作圖', 'en': 'Scale drawings'}}
T = 'scale'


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


def g(x):
    """簡單小數顯示（四捨五入至 2 位小數，去掉多餘的 0）。"""
    v = Decimal(repr(float('%.12g' % x))).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP)
    s = ('%.2f' % v).rstrip('0').rstrip('.')
    return '0' if s in ('-0', '') else s


def cm(x):
    return g(x) + ' cm'


# ---------------- 透鏡 ----------------
def img(u, f):
    """u > 0；f 實正虛負（凹透鏡 f < 0）。回傳 (v, m)，v 實正虛負，m = v/u（正值為倒立實像）。"""
    v = u * f / (u - f)
    return v, v / u


def chk_grid(x, step=0.5):
    assert abs(x / step - round(x / step)) < 1e-9, x


# ---------------- 圖 ----------------
END = r'\end{tikzpicture}'


def ray(p, q, opt='thick', fr=0.5):
    (x1, y1), (x2, y2) = p, q
    mx, my = x1 + fr * (x2 - x1), y1 + fr * (y2 - y1)
    return (r'\draw[%s,-{Stealth[length=2.2mm]}] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, x1, y1, mx, my) +
            r'\draw[%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, mx, my, x2, y2))


def dash(p, q):
    return r'\draw[thick,dashed] (%.3f,%.3f) -- (%.3f,%.3f);' % (p[0], p[1], q[0], q[1])


def exitp(p, d, box):
    xl, xr, yd, yu = box
    ts = []
    if d[0] > 1e-12: ts.append((xr - p[0]) / d[0])
    if d[0] < -1e-12: ts.append((xl - p[0]) / d[0])
    if d[1] > 1e-12: ts.append((yu - p[1]) / d[1])
    if d[1] < -1e-12: ts.append((yd - p[1]) / d[1])
    t = min(x for x in ts if x > 1e-9)
    return (p[0] + t * d[0], p[1] + t * d[1])


class Fig:
    def __init__(self, xl, xr, yd, yu, U=None):
        self.box = (xl, xr, yd, yu)
        if U is None:
            U = min(0.5, 12.0 / (xr - xl))
        self.s = r'\begin{tikzpicture}[x=%.3fcm,y=%.3fcm,font=\small,line cap=round]' % (U, U)
        self.s += r'\draw[gray!45,line width=0.3pt,step=1] (%d,%d) grid (%d,%d);' % (xl, yd, xr, yu)

    def axis(self):
        xl, xr, yd, yu = self.box
        self.s += r'\draw[line width=0.8pt] (%d,0) -- (%d,0);' % (xl, xr)

    def lens(self, kind='cvx', hh=None, x=0):
        xl, xr, yd, yu = self.box
        if hh is None:
            hh = (yd + 0.4, yu - 0.4)
        a, b = (-hh, hh) if isinstance(hh, (int, float)) else hh
        tip = 'Stealth[length=2.4mm,width=2.6mm]' if kind == 'cvx' else 'Stealth[length=2.4mm,width=2.6mm,reversed]'
        self.s += r'\draw[line width=1.1pt,{%s}-{%s}] (%.3f,%.3f) -- (%.3f,%.3f);' % (tip, tip, x, a, x, b)

    def F(self, f, lab='F', both=True, pos='below', posr=None):
        for x in ([f, -f] if both else [f]):
            self.s += r'\fill (%.3f,0) circle (1.7pt);' % x
            if lab:
                pp = posr if (posr and x > 0) else pos
                self.s += r'\node[%s=1pt,fill=white,inner sep=1pt] at (%.3f,0) {%s};' % (pp, x, lab)

    def arrow(self, x, h, lab=None, dashed=False, pos=None):
        st = 'dashed,' if dashed else ''
        self.s += r'\draw[%sline width=1.3pt,-{Stealth[length=2.4mm]}] (%.3f,0) -- (%.3f,%.3f);' % (st, x, x, h)
        if lab:
            pos = pos or ('left' if h > 0 else 'below')
            self.s += r'\node[%s=1pt,fill=white,inner sep=1pt] at (%.3f,%.3f) {%s};' % (pos, x, h, lab)

    def pt(self, x, y, lab, pos='below'):
        self.s += r'\fill (%.3f,%.3f) circle (1.7pt); \node[%s=1pt,fill=white,inner sep=1pt] at (%.3f,%.3f) {%s};' % (x, y, pos, x, y, lab)

    def raw(self, t):
        self.s += t

    def rays(self, u, h, f):
        """由物體頂端畫兩條特殊光線（平行主軸、經光心），f 實正虛負。"""
        box = self.box
        P, A, O = (-u, h), (0, h), (0, 0)
        v, m = img(u, f)
        I = (v, -m * h)
        self.s += ray(P, A)
        if f > 0:
            E = exitp(A, (f, -h), box)
            self.s += ray(A, E, fr=0.3)
            E2 = exitp(O, (u, -h), box)
            self.s += ray(P, O) + ray(O, E2, fr=0.3)
            if v < 0:
                self.s += dash(A, I) + dash(P, I)
        else:
            F = -f
            E = exitp(A, (F, h), box)
            self.s += ray(A, E, fr=0.55) + dash((-F, 0), A)
            E2 = exitp(O, (u, -h), box)
            self.s += ray(P, O) + ray(O, E2, fr=0.3)
        return v, -m * h

    def out(self):
        return self.s + END


def diag(u, h, f, kind=None, image=False, rays=False, box=None, hh=None, Flab='F', objlab='O', imglab='I', extra='', U=None, axis_only=False):
    """標準比例尺作圖格：透鏡在 x = 0，物體在 x = -u。"""
    kind = kind or ('cvx' if f > 0 else 'ccv')
    v, m = img(u, f) if u else (0, 0)
    hi = -m * h
    if box is None:
        xl = -math.ceil(max(u, abs(f), -v if v < 0 else 0) + 1.5)
        xr = math.ceil(max(abs(f), v if v > 0 else 0) + 2)
        Y = math.ceil(max(abs(h), abs(hi), 1) + 1)
        box = (xl, xr, -Y, Y + (1 if (f < 0 and rays) else 0))
    fg = Fig(*box, U=U)
    fg.axis()
    fg.lens(kind, hh)
    if f and Flab is not None:
        fg.F(abs(f), Flab, posr='above right' if (rays and f > 0) else None)
    if not axis_only and u:
        fg.arrow(-u, h, objlab, pos='below left' if (rays and 0 < f and u < f) else None)
    if rays:
        fg.rays(u, h, f)
    if image:
        fg.arrow(v, hi, imglab, dashed=v < 0)
    fg.raw(extra)
    return fg.out()


def blank(xl, xr, yd, yu, kind='cvx', U=None, hh=None):
    fg = Fig(xl, xr, yd, yu, U=U)
    fg.axis()
    fg.lens(kind, hh)
    return fg.out()


def parfig(f, ys, kind, box, s_lab=None, hh=None):
    """平行主軸光線射向透鏡（求焦距用）。"""
    fg = Fig(*box)
    fg.axis()
    fg.lens(kind, hh)
    xl = box[0]
    for y in ys:
        fg.raw(ray((xl, y), (0, y)))
        if kind == 'cvx':
            fg.raw(ray((0, y), exitp((0, y), (f, -y), box)))
        else:
            fg.raw(ray((0, y), exitp((0, y), (f, y), box)) + dash((-f, 0), (0, y)))
    return fg.out()


# ---------------- 題目 helper ----------------
CHECK = []
_LET = list('ABCD' * 13)[:50]
random.Random(33).shuffle(_LET)


def nl():
    return _LET.pop()


def mc(diff, zh, en, correct, wrong, why_zh, why_en, letter=None, **kw):
    letter = letter or nl()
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


def SC(x):
    return ('每一小格代表 %s cm' % g(x), 'Each small square represents %s cm' % g(x))


Q = []


def cfg(u, f, h, step=0.5):
    v, m = img(u, f)
    hi = -m * h
    chk_grid(v, step); chk_grid(hi, step)
    return v, hi


SIDE = {'same': ('與物體在透鏡同一邊', 'on the same side of the lens as the object'),
        'other': ('在透鏡的另一邊', 'on the other side of the lens')}


def side_opt(d, sd):
    return ('%s，%s' % (cm(d), SIDE[sd][0]), '%s, %s' % (cm(d), SIDE[sd][1]))


# =====================================================================
# MC（50 題）
# =====================================================================
# ---------- 易 ----------
# MC1 由完整光線圖讀像距
u, f, h, sc = 12, 4, 2, 2
v, hi = cfg(u, f, h)
z, e = SC(sc)
Q.append(mc(1,
    r'下圖按比例顯示一個物體 O 經凸透鏡所成的像 I，F 為透鏡的焦點，%s。實際像距是多少？' % z,
    r'The figure shows, drawn to scale, the image I of an object O formed by a convex lens. F is a focal point of the lens. %s. What is the actual image distance?' % e,
    cm(v * sc), [cm(v), cm(v / sc), cm((v - f) * sc)],
    r'像 I 與透鏡（光心）相距 %s 格，實際像距 $= %s\times %s = %s$ cm。其他選項：只數格數而沒有乘比例尺；把格數除以比例尺；由焦點而不是由透鏡量起。' % (g(v), g(v), g(sc), g(v * sc)),
    r'The image I is %s squares from the lens (optical centre), so the actual image distance $= %s\times %s = %s$ cm. Other options: counting squares without applying the scale; dividing by the scale; measuring from F instead of from the lens.' % (g(v), g(v), g(sc), g(v * sc)),
    fig=diag(u, h, f, image=True, rays=True)))

# MC2 由完整光線圖讀像高
u, f, h, sc = 6, 4, 1.5, 5
v, hi = cfg(u, f, h)
z, e = SC(sc)
Q.append(mc(1,
    r'一盞小燈泡 O 放在凸透鏡前，透鏡在屏幕上形成它的像 I。下圖按比例顯示光線圖，F 為焦點，%s。像的實際高度是多少？' % z,
    r'A small lamp O is placed in front of a convex lens, which forms an image I of it on a screen. The figure shows the ray diagram drawn to scale. F is a focal point. %s. What is the actual height of the image?' % e,
    cm(-hi * sc), [cm(-hi), cm(h * sc), cm(-hi * sc * 2)],
    r'像高 %s 格，實際像高 $= %s\times %s = %s$ cm。其他選項：只數格數；誤量物體的高度（%s 格）；把比例尺當作每一小格代表 %s cm。' % (g(-hi), g(-hi), g(sc), g(-hi * sc), g(h), g(sc * 2)),
    r'The image is %s squares high, so the actual height $= %s\times %s = %s$ cm. Other options: counting squares only; measuring the object (%s squares) instead; taking each square as %s cm.' % (g(-hi), g(-hi), g(sc), g(-hi * sc), g(h), g(sc * 2)),
    fig=diag(u, h, f, image=True, rays=True)))

# MC3 放大鏡虛像位置
u, f, h, sc = 3, 6, 1, 1.5
v, hi = cfg(u, f, h)
z, e = SC(sc)
Q.append(mc(1,
    r'一名學生用凸透鏡作放大鏡觀看一粒種子 O。下圖按比例顯示光線圖及種子的像 I，F 為焦點，%s。下列哪一項正確描述像的位置？' % z,
    r'A student uses a convex lens as a magnifying glass to look at a seed O. The figure shows, drawn to scale, the ray diagram and the image I of the seed. F is a focal point. %s. Which of the following correctly describes the position of the image?' % e,
    side_opt(-v * sc, 'same'), [side_opt(-v * sc, 'other'), side_opt(-v, 'same'), side_opt(u * sc, 'same')],
    r'虛像 I（虛線）在透鏡左方，與物體同一邊，相距 %s 格，即 $%s\times%s=%s$ cm。虛像由光線的反向延長線交點得出，不在透鏡另一邊；%s cm 只數了格數；%s cm 是物距。' % (g(-v), g(-v), g(sc), g(-v * sc), g(-v), g(u * sc)),
    r'The virtual image I (dashed) is on the left of the lens, on the same side as the object, %s squares away, i.e. $%s\times%s=%s$ cm. A virtual image is located by extending the rays backwards, so it is not on the other side; %s cm counts squares only; %s cm is the object distance.' % (g(-v), g(-v), g(sc), g(-v * sc), g(-v), g(u * sc)),
    fig=diag(u, h, f, image=True, rays=True)))

# MC4 凹透鏡像高
u, f, h, sc = 6, -3, 3, 4
v, hi = cfg(u, f, h)
z, e = SC(sc)
Q.append(mc(1,
    r'下圖按比例顯示一個物體 O 經凹透鏡所成的像 I，F 為焦點，%s。像的實際高度是多少？' % z,
    r'The figure shows, drawn to scale, the image I of an object O formed by a concave lens. F is a focal point. %s. What is the actual height of the image?' % e,
    cm(hi * sc), [cm(hi), cm(h * sc), cm(hi * sc * 2)],
    r'像高 %s 格，$%s\times%s=%s$ cm。%s cm 只數格數；%s cm 是物體的高度；%s cm 把像高多數了一倍。' % (g(hi), g(hi), g(sc), g(hi * sc), g(hi), g(h * sc), g(hi * sc * 2)),
    r'The image is %s square(s) high: $%s\times%s=%s$ cm. %s cm counts squares only; %s cm is the height of the object; %s cm doubles the image height.' % (g(hi), g(hi), g(sc), g(hi * sc), g(hi), g(h * sc), g(hi * sc * 2)),
    fig=diag(u, h, f, image=True, rays=True)))

# MC5 物距換成格數
sc, U_ = 2.5, 30
SQS = lambda x: (g(x) + ' 格', g(x) + ' squares')
Q.append(mc(1,
    r'一名學生畫比例尺光線圖，以每一小格代表 2.5 cm。物體與透鏡實際相距 30 cm。在圖中，物體應畫在離透鏡多少格？',
    r'A student draws a scale ray diagram in which each small square represents 2.5 cm. The object is actually 30 cm from the lens. How many squares from the lens should the object be drawn?',
    SQS(U_ / sc), [SQS(U_ * sc), SQS(U_), SQS(U_ / sc / 2)],
    r'格數 $=\dfrac{30}{2.5}=12$ 格。75 格是誤把兩數相乘；30 格是沒有換算；6 格是多除了 2。',
    r'Number of squares $=\dfrac{30}{2.5}=12$. 75 squares: the two numbers are multiplied; 30 squares: no conversion; 6 squares: wrongly divided by 2 again.'))

# MC6 正確畫法
Q.append(mc(1,
    r'下列哪一項是畫比例尺光線圖時正確的做法？',
    r'Which of the following is a correct practice when drawing a scale ray diagram?',
    ('虛像及光線的反向延長線用虛線畫出', 'Virtual images and the backward extensions of rays are drawn as dashed lines'),
    [('實像用虛線畫出，以便與物體分辨', 'Real images are drawn as dashed lines to distinguish them from the object'),
     ('光線上不用加上箭咀', 'Arrows need not be added to the rays'),
     ('只要畫一條光線便可定出像頂的位置', 'One ray is enough to locate the top of the image')],
    r'實際光線及實像用實線；虛像及反向延長線用虛線。光線要加箭咀表示傳播方向；像頂要由最少兩條光線的交點（或延長線交點）定出。',
    r'Real rays and real images are drawn as solid lines; virtual images and backward extensions are dashed. Arrows show the direction of the rays, and the top of the image must be located by the intersection of at least two rays (or their extensions).'))

# MC7 由平行光線讀焦距
fF, sc = 5, 3
z, e = SC(sc)
Q.append(mc(1,
    r'下圖按比例顯示兩條平行於主軸的光線經一塊凸透鏡折射，%s。透鏡的焦距是多少？' % z,
    r'The figure shows, drawn to scale, two rays parallel to the principal axis refracted by a convex lens. %s. What is the focal length of the lens?' % e,
    cm(fF * sc), [cm(fF), cm(2 * fF * sc), cm(fF * sc / 2)],
    r'折射光線在離透鏡 %d 格處穿過主軸（焦點），焦距 $=%d\times%s=%s$ cm。%s cm 只數格數；%s cm 誤當成 2 倍焦距；%s cm 只取一半。' % (fF, fF, g(sc), g(fF * sc), g(fF), g(2 * fF * sc), g(fF * sc / 2)),
    r'The refracted rays cross the axis (at the focus) %d squares from the lens, so $f=%d\times%s=%s$ cm. %s cm counts squares only; %s cm is twice the focal length; %s cm is half of it.' % (fF, fF, g(sc), g(fF * sc), g(fF), g(2 * fF * sc), g(fF * sc / 2)),
    fig=parfig(fF, [2, -2], 'cvx', (-6, 9, -3, 3))))

# MC8 由圖求放大率
u, f, h = 10, 6, 2
v, hi = cfg(u, f, h)
Q.append(mc(1,
    r'下圖按比例顯示一個物體 O 經凸透鏡所成的像 I，F 為焦點。像的放大率是多少？',
    r'The figure shows, drawn to scale, the image I of an object O formed by a convex lens. F is a focal point. What is the magnification of the image?',
    g(-hi / h), [g(h / -hi), g(-hi), g(v / f)],
    r'放大率 $=\dfrac{\text{像高}}{\text{物高}}=\dfrac{%s}{%s}=%s$（或 $\dfrac{v}{u}=\dfrac{%s}{%s}$）。放大率與比例尺無關，用格數計算即可。%s 是倒轉了比例；%s 只是像高的格數；%s 是像距除以焦距。' % (g(-hi), g(h), g(-hi / h), g(v), g(u), g(h / -hi), g(-hi), g(v / f)),
    r'Magnification $=\dfrac{\text{image height}}{\text{object height}}=\dfrac{%s}{%s}=%s$ (or $\dfrac{v}{u}=\dfrac{%s}{%s}$). It does not depend on the scale, so squares can be used directly. %s inverts the ratio; %s is just the image height in squares; %s is the image distance divided by the focal length.' % (g(-hi), g(h), g(-hi / h), g(v), g(u), g(h / -hi), g(-hi), g(v / f)),
    fig=diag(u, h, f, image=True, rays=True)))

# MC9 圖上長度換回實際值
k, dv, dh = 4, 3.5, 1.2
Q.append(mc(1,
    r'在一幅比例尺光線圖中，圖上 1 cm 代表實際 4 cm。圖上量得像與透鏡相距 3.5 cm，像高 1.2 cm。實際像距和像高分別是多少？',
    r'In a scale ray diagram, 1 cm on the paper represents 4 cm in reality. On the diagram, the image is 3.5 cm from the lens and 1.2 cm high. What are the actual image distance and image height?',
    ('像距 %s，像高 %s' % (cm(dv * k), cm(dh * k)), 'image distance %s, image height %s' % (cm(dv * k), cm(dh * k))),
    [('像距 %s，像高 %s' % (cm(dv * k), cm(dh)), 'image distance %s, image height %s' % (cm(dv * k), cm(dh))),
     ('像距 %s，像高 %s' % (cm(dv / k), cm(dh / k)), 'image distance %s, image height %s' % (cm(dv / k), cm(dh / k))),
     ('像距 %s，像高 %s' % (cm(dv), cm(dh * k)), 'image distance %s, image height %s' % (cm(dv), cm(dh * k)))],
    r'距離和高度都用同一比例尺：像距 $=3.5\times4=14$ cm，像高 $=1.2\times4=4.8$ cm。其他選項：只換算了其中一個量，或誤把圖上長度除以 4。',
    r'Distances and heights use the same scale: image distance $=3.5\times4=14$ cm, image height $=1.2\times4=4.8$ cm. Other options convert only one quantity, or divide by 4 instead.'))

# MC10 可用的光線
Q.append(mc(1,
    r'畫凸透鏡的比例尺光線圖時，下列哪些由物體頂端射出的光線可用來定出像頂的位置？\\(1) 平行於主軸射向透鏡的光線，折射後穿過另一邊的焦點\\(2) 射向光心的光線，穿過透鏡後方向不變\\(3) 穿過物體一邊焦點射向透鏡的光線，折射後平行於主軸',
    r'When drawing a scale ray diagram for a convex lens, which of the following rays from the top of the object can be used to locate the top of the image?\\(1) a ray parallel to the principal axis, which passes through the focal point on the other side after refraction\\(2) a ray towards the optical centre, which goes straight on\\(3) a ray passing through the focal point on the object side, which emerges parallel to the principal axis',
    st('123'), [st('12'), st('13'), st('2')],
    r'三條都是凸透鏡的特殊光線，任選兩條，其交點即為像頂；第三條可用來核對。',
    r'All three are special rays of a convex lens. Any two of them meet at the top of the image; the third one can be used as a check.'))

# MC11 物像距離
u, f, h, sc = 8, 4, 2, 2.5
v, hi = cfg(u, f, h)
z, e = SC(sc)
Q.append(mc(1,
    r'在光具座上，一枝蠟燭 O 經凸透鏡在屏幕上成像 I。下圖按比例顯示光線圖，F 為焦點，%s。蠟燭與屏幕實際相距多少？' % z,
    r'On an optical bench, a convex lens forms an image I of a candle O on a screen. The figure shows the ray diagram drawn to scale. F is a focal point. %s. What is the actual distance between the candle and the screen?' % e,
    cm((u + v) * sc), [cm(v * sc), cm(u + v), cm(f * sc)],
    r'蠟燭與屏幕相距 $%s+%s=%s$ 格，即 $%s\times%s=%s$ cm。%s cm 只是像距；%s cm 只數格數；%s cm 是焦距。' % (g(u), g(v), g(u + v), g(u + v), g(sc), g((u + v) * sc), g(v * sc), g(u + v), g(f * sc)),
    r'The candle and the screen are $%s+%s=%s$ squares apart, i.e. $%s\times%s=%s$ cm. %s cm is the image distance only; %s cm counts squares only; %s cm is the focal length.' % (g(u), g(v), g(u + v), g(u + v), g(sc), g((u + v) * sc), g(v * sc), g(u + v), g(f * sc)),
    fig=diag(u, h, f, image=True, rays=True)))

# MC12 小比例（放大鏡看昆蟲）
u, f, h, sc = 2, 4, 1, 0.5
v, hi = cfg(u, f, h)
z, e = SC(sc)
Q.append(mc(1,
    r'一名學生用放大鏡觀察一隻瓢蟲 O。下圖按比例顯示光線圖及瓢蟲的像 I，F 為焦點，%s。像的實際高度是多少？' % z,
    r'A student observes a ladybird O with a magnifying glass. The figure shows, drawn to scale, the ray diagram and the image I of the ladybird. F is a focal point. %s. What is the actual height of the image?' % e,
    cm(hi * sc), [cm(hi), cm(hi / sc), cm(h * sc)],
    r'虛像高 %s 格，實際像高 $=%s\times%s=%s$ cm。%s cm 只數格數；%s cm 是除以比例尺；%s cm 是瓢蟲本身的高度。' % (g(hi), g(hi), g(sc), g(hi * sc), g(hi), g(hi / sc), g(h * sc)),
    r'The virtual image is %s squares high, so the actual height $=%s\times%s=%s$ cm. %s cm counts squares only; %s cm divides by the scale; %s cm is the height of the ladybird itself.' % (g(hi), g(hi), g(sc), g(hi * sc), g(hi), g(hi / sc), g(h * sc)),
    fig=diag(u, h, f, image=True, rays=True)))

# MC13 凹透鏡像距
u, f, h, sc = 12, -6, 3, 5
v, hi = cfg(u, f, h)
z, e = SC(sc)
Q.append(mc(1,
    r'下圖按比例顯示一個物體 O 經凹透鏡所成的像 I，F 為焦點，%s。下列哪一項正確描述像的位置？' % z,
    r'The figure shows, drawn to scale, the image I of an object O formed by a concave lens. F is a focal point. %s. Which of the following correctly describes the position of the image?' % e,
    side_opt(-v * sc, 'same'), [side_opt(-v * sc, 'other'), side_opt(-v, 'same'), side_opt(-f * sc, 'same')],
    r'凹透鏡的像是虛像，與物體在透鏡同一邊，距透鏡 %s 格，即 $%s\times%s=%s$ cm。%s cm 只數格數；%s cm 是焦距。' % (g(-v), g(-v), g(sc), g(-v * sc), g(-v), g(-f * sc)),
    r'A concave lens forms a virtual image on the same side as the object, %s squares from the lens, i.e. $%s\times%s=%s$ cm. %s cm counts squares only; %s cm is the focal length.' % (g(-v), g(-v), g(sc), g(-v * sc), g(-v), g(-f * sc)),
    fig=diag(u, h, f, image=True, rays=True)))

# MC14 必須做的事（判斷）
Q.append(mc(1,
    r'畫比例尺光線圖時，下列哪些是必須做的？\\(1) 在圖中寫明所用的比例尺\\(2) 物體和像都用箭咀表示，並在光線上標示傳播方向\\(3) 光線必須由物體的底部射出',
    r'Which of the following must be done when drawing a scale ray diagram?\\(1) stating the scale used on the diagram\\(2) drawing the object and the image as arrows, and showing the direction of the rays\\(3) drawing the rays from the bottom of the object',
    st('12'), [st('1'), st('23'), st('123')],
    r'(1)、(2) 都是必須的。物體底部在主軸上，它的像也在主軸上，所以光線要由物體頂端射出才能定出像頂，(3) 錯。',
    r'(1) and (2) are required. The bottom of the object lies on the principal axis and so does its image, so rays must be drawn from the top of the object to locate the top of the image; (3) is wrong.'))

# MC15 換算成格數（物距及焦距）
sc, U_, F_ = 5, 60, 20
Q.append(mc(1,
    r'一個物體放在焦距為 20 cm 的凸透鏡前 60 cm 處。若比例尺光線圖以每一小格代表 5 cm，物體及焦點應分別畫在離透鏡多少格？',
    r'An object is placed 60 cm in front of a convex lens of focal length 20 cm. If each small square of the scale ray diagram represents 5 cm, how many squares from the lens should the object and the focal point be drawn respectively?',
    ('物體 12 格，焦點 4 格', 'object: 12 squares, focal point: 4 squares'),
    [('物體 12 格，焦點 8 格', 'object: 12 squares, focal point: 8 squares'),
     ('物體 6 格，焦點 2 格', 'object: 6 squares, focal point: 2 squares'),
     ('物體 60 格，焦點 20 格', 'object: 60 squares, focal point: 20 squares')],
    r'物體：$\dfrac{60}{5}=12$ 格；焦點：$\dfrac{20}{5}=4$ 格。8 格是 2F 的位置；6 格和 2 格是以每格 10 cm 計；60 格和 20 格沒有換算。',
    r'Object: $\dfrac{60}{5}=12$ squares; focal point: $\dfrac{20}{5}=4$ squares. 8 squares is the position of 2F; 6 and 2 squares use 10 cm per square; 60 and 20 squares are not converted.'))

# ---------- 中 ----------
CONS_zh = '下圖按比例顯示一個物體 O、一塊%s及其焦點 F，%s。'
CONS_en = 'The figure shows, drawn to scale, an object O, a %s and its focal points F. %s. '
LZ = {'cvx': '凸透鏡', 'ccv': '凹透鏡'}
LE = {'cvx': 'convex lens', 'ccv': 'concave lens'}

# MC16 作圖求像距（凸，實像）
u, f, h, sc = 6, 4, 2, 2
v, hi = cfg(u, f, h)
z, e = SC(sc)
Q.append(mc(2,
    CONS_zh % (LZ['cvx'], z) + '用比例尺作圖找出像的位置。實際像距是多少？',
    CONS_en % (LE['cvx'], e) + 'Locate the image by a scale drawing. What is the actual image distance?',
    cm(v * sc), [cm(v), cm((v - f) * sc), cm(f * sc)],
    r'畫平行主軸的光線（折射後經 F）及經光心的光線，兩者交於離透鏡 %s 格處，像距 $=%s\times%s=%s$ cm。%s cm 只數格數；%s cm 由焦點量起；%s cm 是焦距。' % (g(v), g(v), g(sc), g(v * sc), g(v), g((v - f) * sc), g(f * sc)),
    r'Draw the ray parallel to the axis (refracted through F) and the ray through the optical centre. They meet %s squares from the lens, so $v=%s\times%s=%s$ cm. %s cm counts squares only; %s cm is measured from F; %s cm is the focal length.' % (g(v), g(v), g(sc), g(v * sc), g(v), g((v - f) * sc), g(f * sc)),
    fig=diag(u, h, f)))

# MC17 作圖求像高（凸，縮小實像）
u, f, h, sc = 15, 6, 3, 4
v, hi = cfg(u, f, h)
z, e = SC(sc)
Q.append(mc(2,
    CONS_zh % (LZ['cvx'], z) + '用比例尺作圖，求像的實際高度。',
    CONS_en % (LE['cvx'], e) + 'Find the actual height of the image by a scale drawing.',
    cm(-hi * sc), [cm(-hi), cm(h * sc), cm(h * u / v * sc)],
    r'兩條特殊光線交於離透鏡 %s 格、主軸下方 %s 格處，像高 $=%s\times%s=%s$ cm（倒立）。%s cm 只數格數；%s cm 是物高；%s cm 是把放大率倒轉了。' % (g(v), g(-hi), g(-hi), g(sc), g(-hi * sc), g(-hi), g(h * sc), g(h * u / v * sc)),
    r'The two special rays meet %s squares from the lens, %s squares below the axis, so the image height $=%s\times%s=%s$ cm (inverted). %s cm counts squares only; %s cm is the object height; %s cm uses the inverted ratio.' % (g(v), g(-hi), g(-hi), g(sc), g(-hi * sc), g(-hi), g(h * sc), g(h * u / v * sc)),
    fig=diag(u, h, f)))

# MC18 相機：位置及性質
u, f, h, sc = 18, 6, 4, 5
v, hi = cfg(u, f, h)
z, e = SC(sc)
Q.append(mc(2,
    r'一部簡單相機的鏡頭可視為一塊凸透鏡。下圖按比例顯示被拍攝的物體 O、鏡頭及其焦點 F，%s。用比例尺作圖，下列哪一項正確描述所成的像？' % z,
    r'The lens of a simple camera can be regarded as a convex lens. The figure shows, drawn to scale, the object O being photographed, the lens and its focal points F. %s. Using a scale drawing, which of the following correctly describes the image formed?' % e,
    ('在鏡頭右方 %s，倒立、縮小的實像' % cm(v * sc), '%s to the right of the lens; real, inverted and diminished' % cm(v * sc)),
    [('在鏡頭右方 %s，正立、縮小的虛像' % cm(v * sc), '%s to the right of the lens; virtual, erect and diminished' % cm(v * sc)),
     ('在鏡頭右方 %s，倒立、縮小的實像' % cm(f * sc), '%s to the right of the lens; real, inverted and diminished' % cm(f * sc)),
     ('在鏡頭右方 %s，倒立、放大的實像' % cm(u * sc), '%s to the right of the lens; real, inverted and magnified' % cm(u * sc))],
    r'兩條光線交於鏡頭右方 %s 格（$=%s$ cm）、主軸下方 %s 格處。像高 %s 格小於物高 %s 格，所以是倒立、縮小的實像。' % (g(v), g(v * sc), g(-hi), g(-hi), g(h)),
    r'The two rays meet %s squares (%s cm) to the right of the lens, %s squares below the axis. The image (%s squares) is shorter than the object (%s squares), so it is real, inverted and diminished.' % (g(v), g(v * sc), g(-hi), g(-hi), g(h)),
    fig=diag(u, h, f)))

# MC19 放大鏡：作圖求像高
u, f, h, sc = 4, 6, 1, 0.5
v, hi = cfg(u, f, h)
z, e = SC(sc)
Q.append(mc(2,
    r'一名學生用凸透鏡觀看一個印刷字 O。下圖按比例顯示字、透鏡及其焦點 F，%s。用比例尺作圖，求學生看到的像的實際高度。' % z,
    r'A student looks at a printed letter O through a convex lens. The figure shows, drawn to scale, the letter, the lens and its focal points F. %s. Find, by a scale drawing, the actual height of the image seen by the student.' % e,
    cm(hi * sc), [cm(hi), cm(h * sc), cm(-v * sc)],
    r'物體在焦點以內。折射光線發散，把兩條折射光線向後延長（虛線），交於透鏡左方 %s 格、主軸上方 %s 格處。像高 $=%s\times%s=%s$ cm。%s cm 只數格數；%s cm 是字的高度；%s cm 是像距。' % (g(-v), g(hi), g(hi), g(sc), g(hi * sc), g(hi), g(h * sc), g(-v * sc)),
    r'The object is inside the focal point. The refracted rays diverge; extending them backwards (dashed) they meet %s squares to the left of the lens and %s squares above the axis. Image height $=%s\times%s=%s$ cm. %s cm counts squares only; %s cm is the height of the letter; %s cm is the image distance.' % (g(-v), g(hi), g(hi), g(sc), g(hi * sc), g(hi), g(h * sc), g(-v * sc)),
    fig=diag(u, h, f, box=(-14, 8, -3, 5))))

# MC20 防盜眼（凹透鏡）像高
u, f, h, sc = 12, -4, 4, 10
v, hi = cfg(u, f, h)
z, e = SC(sc)
Q.append(mc(2,
    r'大門上的防盜眼可視為一塊凹透鏡。下圖按比例顯示門外的訪客 O、透鏡及其焦點 F，%s。用比例尺作圖，求像的實際高度。' % z,
    r'The peephole on a door can be regarded as a concave lens. The figure shows, drawn to scale, a visitor O outside the door, the lens and its focal points F. %s. Find, by a scale drawing, the actual height of the image.' % e,
    cm(hi * sc), [cm(h * sc), cm(hi), cm(-v * sc)],
    r'平行光線折射後發散，其反向延長線經過物體一邊的 F；它與經光心的光線交於透鏡左方 %s 格、主軸上方 %s 格處。像高 $=%s\times%s=%s$ cm。%s cm 是訪客的高度；%s cm 只數格數；%s cm 是像距。' % (g(-v), g(hi), g(hi), g(sc), g(hi * sc), g(h * sc), g(hi), g(-v * sc)),
    r'The parallel ray diverges after refraction and its backward extension passes through F on the object side. It meets the ray through the optical centre %s squares to the left of the lens and %s square above the axis. Image height $=%s\times%s=%s$ cm. %s cm is the height of the visitor; %s cm counts squares only; %s cm is the image distance.' % (g(-v), g(hi), g(hi), g(sc), g(hi * sc), g(h * sc), g(hi), g(-v * sc)),
    fig=diag(u, h, f)))

# MC21 凹透鏡像距（作圖）
u, f, h, sc = 6, -12, 3, 2.5
v, hi = cfg(u, f, h)
z, e = SC(sc)
Q.append(mc(2,
    CONS_zh % (LZ['ccv'], z) + '用比例尺作圖，下列哪一項正確描述像的位置？',
    CONS_en % (LE['ccv'], e) + 'Using a scale drawing, which of the following correctly describes the position of the image?',
    side_opt(-v * sc, 'same'), [side_opt(-v * sc, 'other'), side_opt(-v, 'same'), side_opt(u * sc, 'same')],
    r'兩條光線（其中一條用反向延長線）交於透鏡左方 %s 格，即 $%s\times%s=%s$ cm，與物體同一邊的虛像。%s cm 只數格數；%s cm 是物距。' % (g(-v), g(-v), g(sc), g(-v * sc), g(-v), g(u * sc)),
    r'The two rays (one by its backward extension) meet %s squares to the left of the lens, i.e. $%s\times%s=%s$ cm, a virtual image on the same side as the object. %s cm counts squares only; %s cm is the object distance.' % (g(-v), g(-v), g(sc), g(-v * sc), g(-v), g(u * sc)),
    fig=diag(u, h, f)))

# MC22 選比例尺（闊度限制）
Q.append(mc(2,
    r'一個高 10 cm 的物體放在焦距為 15 cm 的凸透鏡前 45 cm 處，所成的實像在透鏡另一邊 22.5 cm 處，高 5 cm。一名學生要在一張闊 24 格、高 10 格（主軸上下各 5 格）的方格紙上畫比例尺光線圖，並要令圖在方格紙內盡量大。下列哪一個比例尺最合適？',
    r'An object 10 cm tall is placed 45 cm in front of a convex lens of focal length 15 cm. The real image formed is 22.5 cm on the other side of the lens and is 5 cm tall. A student wants to draw a scale ray diagram on a sheet of graph paper 24 squares wide and 10 squares high (5 squares above and 5 below the axis), making the diagram as large as the paper allows. Which of the following scales is the most suitable?',
    ('每一小格代表 5 cm', 'each small square represents 5 cm'),
    [('每一小格代表 1 cm', 'each small square represents 1 cm'), ('每一小格代表 2.5 cm', 'each small square represents 2.5 cm'),
     ('每一小格代表 10 cm', 'each small square represents 10 cm')],
    r'物體至像共 $45+22.5=67.5$ cm。每格 2.5 cm 需 27 格（1 cm 更需 67.5 格），超出 24 格；每格 5 cm 需 13.5 格，可容納，物高 2 格。每格 10 cm 雖可容納，但圖較小（物高只有 1 格），不符合「令圖盡量大」的要求，量度誤差亦較大。',
    r'From object to image is $45+22.5=67.5$ cm. At 2.5 cm per square it needs 27 squares (67.5 squares at 1 cm), more than 24. At 5 cm per square it needs 13.5 squares, which fits, with the object 2 squares tall. 10 cm per square also fits, but the diagram is smaller (object only 1 square tall), so it does not make the diagram as large as possible and the measurements are less accurate.'))

# MC23 選比例尺（投影機）
Q.append(mc(2,
    r'投影機的鏡頭可視為焦距 10 cm 的凸透鏡。高 2 cm 的幻燈片放在鏡頭前 12 cm 處，像在鏡頭另一邊 60 cm 處，高 10 cm。一名學生要在一張闊 32 格、高 14 格（主軸上下各 7 格）的方格紙上畫比例尺光線圖，並要令圖在方格紙內盡量大。下列哪一個比例尺最合適？',
    r'The lens of a projector can be regarded as a convex lens of focal length 10 cm. A slide 2 cm tall is 12 cm in front of the lens, and the image is 60 cm on the other side and 10 cm tall. A student wants to draw a scale ray diagram on graph paper 32 squares wide and 14 squares high (7 squares above and 7 below the axis), making the diagram as large as the paper allows. Which of the following scales is the most suitable?',
    ('每一小格代表 2.5 cm', 'each small square represents 2.5 cm'),
    [('每一小格代表 1 cm', 'each small square represents 1 cm'), ('每一小格代表 2 cm', 'each small square represents 2 cm'),
     ('每一小格代表 5 cm', 'each small square represents 5 cm')],
    r'闊度：$12+60=72$ cm。每格 2 cm 需 36 格，太闊；每格 2.5 cm 需 28.8 格，可容納。高度：像高 10 cm 即 4 格，少於 7 格。每格 5 cm 亦可容納，但圖較小（幻燈片只有 0.4 格高），不是令圖最大的比例尺，亦難以準確作圖。',
    r'Width: $12+60=72$ cm. At 2 cm per square it needs 36 squares, too wide; at 2.5 cm per square it needs 28.8 squares, which fits. Height: the 10 cm image is 4 squares, less than 7. 5 cm per square also fits, but the diagram is smaller (the slide only 0.4 square tall), so it is not the scale giving the largest diagram, and it is hard to draw accurately.'))

# MC24 判斷：圖上數據
Q.append(mc(2,
    r'在一幅比例尺光線圖中，每一小格代表 4 cm。圖中物體高 2.5 格，像高 5 格，像與透鏡相距 9 格。下列哪些是正確的？\\(1) 像的實際高度是 20 cm。\\(2) 像的放大率是 8。\\(3) 實際像距是 36 cm。',
    r'In a scale ray diagram, each small square represents 4 cm. On the diagram, the object is 2.5 squares tall, the image is 5 squares tall and the image is 9 squares from the lens. Which of the following are correct?\\(1) The actual image height is 20 cm.\\(2) The magnification is 8.\\(3) The actual image distance is 36 cm.',
    st('13'), [st('1'), st('12'), st('123')],
    r'(1) $5\times4=20$ cm，正確。(2) 放大率 $=\dfrac{5}{2.5}=2$，與比例尺無關；8 是誤把格數乘以比例尺後再除以物高格數。(3) $9\times4=36$ cm，正確。',
    r'(1) $5\times4=20$ cm, correct. (2) Magnification $=\dfrac{5}{2.5}=2$, independent of the scale; 8 comes from mixing actual length with squares. (3) $9\times4=36$ cm, correct.'))

# MC25 改變比例尺
Q.append(mc(2,
    r'一名學生以每一小格代表 2 cm 畫了一幅比例尺光線圖。若他改用每一小格代表 1 cm 重畫同一情況，下列哪些會改變？\\(1) 圖中像與透鏡之間的格數\\(2) 由圖求得的實際像距\\(3) 由圖求得的放大率',
    r'A student draws a scale ray diagram with each small square representing 2 cm. If he redraws the same situation with each small square representing 1 cm, which of the following will change?\\(1) the number of squares between the image and the lens on the diagram\\(2) the actual image distance obtained from the diagram\\(3) the magnification obtained from the diagram',
    st('1'), [st('2'), st('12'), st('13')],
    r'圖中所有長度加倍，所以格數加倍；但換回實際值時乘以較小的比例，實際像距不變。放大率是兩個長度之比，亦不變。',
    r'All lengths on the diagram are doubled, so the number of squares doubles; but converting back uses the smaller scale, so the actual image distance is unchanged. Magnification is a ratio of two lengths and is also unchanged.'))

# MC26 由圖求焦距（焦點沒有標示）
u, f, h, sc = 12, 4, 3, 2.5
v, hi = cfg(u, f, h)
z, e = SC(sc)
Q.append(mc(2,
    r'下圖按比例顯示由物體 O 頂端射出的兩條光線經一塊凸透鏡折射後的路徑，以及所成的像 I，%s。焦點沒有標示。透鏡的焦距是多少？' % z,
    r'The figure shows, drawn to scale, two rays from the top of an object O refracted by a convex lens, and the image I formed. %s. The focal points are not shown. What is the focal length of the lens?' % e,
    cm(f * sc), [cm(f), cm(v * sc), cm(u * sc)],
    r'平行於主軸的光線折射後穿過焦點：它在離透鏡 %s 格處穿過主軸，$f=%s\times%s=%s$ cm。%s cm 只數格數；%s cm 是像距；%s cm 是物距。' % (g(f), g(f), g(sc), g(f * sc), g(f), g(v * sc), g(u * sc)),
    r'The ray parallel to the axis passes through the focus after refraction. It crosses the axis %s squares from the lens, so $f=%s\times%s=%s$ cm. %s cm counts squares only; %s cm is the image distance; %s cm is the object distance.' % (g(f), g(f), g(sc), g(f * sc), g(f), g(v * sc), g(u * sc)),
    fig=diag(u, h, f, image=True, rays=True, Flab=None)))

# MC27 物體在 2F
u, f, h, sc = 8, 4, 3, 1.5
v, hi = cfg(u, f, h)
z, e = SC(sc)
PR = lambda a, b: ('像距 %s，像高 %s' % (cm(a), cm(b)), 'image distance %s, image height %s' % (cm(a), cm(b)))
Q.append(mc(2,
    CONS_zh % (LZ['cvx'], z) + '用比例尺作圖，求實際像距和像高。',
    CONS_en % (LE['cvx'], e) + 'Find the actual image distance and image height by a scale drawing.',
    PR(v * sc, -hi * sc), [PR(f * sc, -hi * sc), PR(v * sc, h), PR(v, -hi)],
    r'物體在 2F。兩條光線交於透鏡右方 %s 格、主軸下方 %s 格處：像距 $=%s$ cm，像高 $=%s$ cm，像與物體同樣大小。其他選項：把焦距當作像距；像高沒有乘比例尺；只數格數。' % (g(v), g(-hi), g(v * sc), g(-hi * sc)),
    r'The object is at 2F. The rays meet %s squares to the right of the lens and %s squares below the axis: image distance $=%s$ cm, image height $=%s$ cm, the same size as the object. Other options: focal length taken as image distance; height not converted; squares only.' % (g(v), g(-hi), g(v * sc), g(-hi * sc)),
    fig=diag(u, h, f)))

# MC28 物體在 f 與 2f 之間
u, f, h, sc = 7.5, 5, 1, 2
v, hi = cfg(u, f, h)
z, e = SC(sc)
Q.append(mc(2,
    r'一名學生用凸透鏡把窗框的像投射到紙上。下圖按比例顯示一個物體 O、透鏡及其焦點 F，%s。用比例尺作圖，紙應放在透鏡右方多遠處，才可得到清晰的像？' % z,
    r'A student uses a convex lens to form an image on a sheet of paper. The figure shows, drawn to scale, an object O, the lens and its focal points F. %s. Using a scale drawing, how far to the right of the lens should the paper be placed to get a sharp image?' % e,
    cm(v * sc), [cm(v), cm((v - f) * sc), cm(f * sc)],
    r'實像形成之處就是紙應放的位置。兩條光線交於透鏡右方 %s 格，$%s\times%s=%s$ cm。%s cm 只數格數；%s cm 由焦點量起；%s cm 是焦距。' % (g(v), g(v), g(sc), g(v * sc), g(v), g((v - f) * sc), g(f * sc)),
    r'The paper must be placed where the real image is formed. The rays meet %s squares to the right of the lens: $%s\times%s=%s$ cm. %s cm counts squares only; %s cm is measured from F; %s cm is the focal length.' % (g(v), g(v), g(sc), g(v * sc), g(v), g((v - f) * sc), g(f * sc)),
    fig=diag(u, h, f)))

# MC29 凹透鏡，物體在 F
u, f, h, sc = 6, -6, 4, 3
v, hi = cfg(u, f, h)
z, e = SC(sc)
Q.append(mc(2,
    CONS_zh % (LZ['ccv'], z) + '用比例尺作圖，求像的實際高度。',
    CONS_en % (LE['ccv'], e) + 'Find the actual height of the image by a scale drawing.',
    cm(hi * sc), [cm(hi), cm(h * sc), cm(-v * sc)],
    r'兩條光線（平行光線的反向延長線經物體一邊的 F，以及經光心的光線）交於透鏡左方 %s 格、主軸上方 %s 格處，像高 $=%s\times%s=%s$ cm。%s cm 只數格數；%s cm 是物高；%s cm 是像距。' % (g(-v), g(hi), g(hi), g(sc), g(hi * sc), g(hi), g(h * sc), g(-v * sc)),
    r'The two rays (the backward extension of the parallel ray through F on the object side, and the ray through the optical centre) meet %s squares to the left of the lens and %s squares above the axis, so the image height $=%s\times%s=%s$ cm. %s cm counts squares only; %s cm is the object height; %s cm is the image distance.' % (g(-v), g(hi), g(hi), g(sc), g(hi * sc), g(hi), g(h * sc), g(-v * sc)),
    fig=diag(u, h, f)))

# MC30 文字：把數據換成格數
Q.append(mc(2,
    r'一個高 6 cm 的物體放在焦距為 12 cm 的凸透鏡前 18 cm 處。若比例尺光線圖以每一小格代表 3 cm，下列哪一項正確？',
    r'An object 6 cm tall is placed 18 cm in front of a convex lens of focal length 12 cm. If each small square of a scale ray diagram represents 3 cm, which of the following is correct?',
    ('物體離透鏡 6 格，焦點離透鏡 4 格，物高 2 格', 'object 6 squares from the lens, focal point 4 squares from the lens, object 2 squares tall'),
    [('物體離透鏡 6 格，焦點離透鏡 4 格，物高 6 格', 'object 6 squares from the lens, focal point 4 squares from the lens, object 6 squares tall'),
     ('物體離透鏡 6 格，焦點離透鏡 8 格，物高 2 格', 'object 6 squares from the lens, focal point 8 squares from the lens, object 2 squares tall'),
     ('物體離透鏡 3 格，焦點離透鏡 2 格，物高 1 格', 'object 3 squares from the lens, focal point 2 squares from the lens, object 1 square tall')],
    r'所有長度（包括物高）都用同一比例尺：$\dfrac{18}{3}=6$ 格，$\dfrac{12}{3}=4$ 格，$\dfrac{6}{3}=2$ 格。其他選項：物高沒有換算；把 2F 當作焦點；以每格 6 cm 計算。',
    r'All lengths (including the height) use the same scale: $\dfrac{18}{3}=6$, $\dfrac{12}{3}=4$ and $\dfrac{6}{3}=2$ squares. Other options: height not converted; 2F taken as the focal point; 6 cm per square used.'))

# MC31 找出錯誤光線（經 F 的光線）
u, f, h = 12, 4, 2
fg = Fig(-14, 14, -6, 3)
fg.axis(); fg.lens('cvx', 2.6); fg.F(4, posr='above right'); fg.arrow(-12, 2, 'O')
fg.raw(ray((-12, 2), (0, 2)) + ray((0, 2), (13, -4.5), fr=0.3))
fg.raw(ray((-12, 2), (0, -1)) + ray((0, -1), (13, -4.25), fr=0.3))
fg.arrow(12, -4, r"I$'$", pos='below')
Q.append(mc(2,
    r'一名學生畫比例尺光線圖找物體 O 經凸透鏡所成的像，F 為焦點。他把兩條光線的交點當作像頂，畫出像 I$^{\prime}$，如下圖所示。他犯了甚麼錯誤？',
    r"A student draws a scale ray diagram to find the image of an object O formed by a convex lens. F is a focal point. He takes the intersection of two rays as the top of the image and draws the image I$^{\prime}$ as shown. What mistake has he made?",
    ('穿過物體一邊焦點的光線，折射後應平行於主軸', 'The ray through the focal point on the object side should emerge parallel to the principal axis'),
    [('平行於主軸的光線，折射後應穿過物體一邊的焦點', 'The ray parallel to the principal axis should pass through the focal point on the object side'),
     ('像應畫成正立', 'The image should be drawn erect'),
     ('像應用虛線畫出', 'The image should be drawn as a dashed line')],
    r'平行光線經另一邊的 F 是正確的。另一條光線穿過左方的 F 射向透鏡，折射後應平行於主軸射出，但學生讓它沿原方向直線前進，所以交點位置錯了。正確的像是倒立實像，應用實線畫出。',
    r'The parallel ray through F on the far side is correct. The other ray passes through F on the left; after refraction it should travel parallel to the axis, but the student let it continue in a straight line, so the intersection is wrong. The correct image is real and inverted, drawn as a solid line.',
    fig=fg.out()))

# MC32 光線已畫，像未畫
u, f, h, sc = 10, 5, 3, 1
v, hi = cfg(u, f, h)
z, e = SC(sc)
Q.append(mc(2,
    r'下圖按比例顯示由物體 O 頂端射出的兩條光線經凸透鏡折射後的路徑，F 為焦點，%s。像還沒有畫出。實際像距和像高分別是多少？' % z,
    r'The figure shows, drawn to scale, two rays from the top of an object O refracted by a convex lens. F is a focal point. %s. The image has not been drawn. What are the actual image distance and image height?' % e,
    PR(v * sc, -hi * sc), [PR(f * sc, -hi * sc), PR(v * sc, -hi * sc / 2), PR(2 * v * sc, -hi * sc * 2)],
    r'兩條折射光線交於透鏡右方 %s 格、主軸下方 %s 格處，這就是像頂：像距 %s cm，像高 %s cm。其他選項：把焦距當作像距；像高只取一半；把交點至物體的距離當作像距。' % (g(v), g(-hi), g(v * sc), g(-hi * sc)),
    r'The refracted rays meet %s squares to the right of the lens and %s squares below the axis, which is the top of the image: image distance %s cm, image height %s cm. Other options: focal length taken as image distance; height halved; distance from object taken as image distance.' % (g(v), g(-hi), g(v * sc), g(-hi * sc)),
    fig=diag(u, h, f, rays=True)))

# MC33 準確度
Q.append(mc(2,
    r'下列哪些做法可提高比例尺光線圖的準確度？\\(1) 在方格紙容許的範圍內，選用令圖形較大的比例尺\\(2) 用削尖的鉛筆及直尺畫幼線\\(3) 畫第三條特殊光線，檢查它是否穿過同一交點',
    r'Which of the following can improve the accuracy of a scale ray diagram?\\(1) choosing a scale that makes the diagram as large as the graph paper allows\\(2) drawing thin lines with a sharp pencil and a ruler\\(3) drawing a third special ray to check that it passes through the same intersection',
    st('123'), [st('12'), st('23'), st('1')],
    r'圖形較大時，同樣的量度誤差所佔的百分比較小；幼線令交點更清楚；第三條光線可以檢查作圖是否正確。三項都正確。',
    r'In a larger diagram the same reading error is a smaller fraction; thin lines give a sharper intersection; a third ray checks the construction. All three are correct.'))

# MC34 物體在焦點上
Q.append(mc(2,
    r'一名學生畫比例尺光線圖時，把物體剛好放在凸透鏡的焦點上。由物體頂端射出的兩條特殊光線折射後會怎樣？',
    r'In a scale ray diagram, a student places the object exactly at the focal point of a convex lens. What happens to the two special rays from the top of the object after refraction?',
    ('兩條光線互相平行，不會相交，像在無限遠處', 'The two rays are parallel and never meet; the image is at infinity'),
    [('兩條光線相交於透鏡另一邊的焦點', 'The two rays meet at the focal point on the other side of the lens'),
     ('兩條光線相交於透鏡另一邊 2F 處', 'The two rays meet at 2F on the other side of the lens'),
     ('兩條光線的反向延長線相交於物體所在位置', 'The backward extensions of the two rays meet at the position of the object')],
    r'平行光線折射後經另一邊的 F；經光心的光線亦經過物體頂端和光心。兩條光線的斜率相同（都等於物高除以焦距），所以互相平行，圖上找不到像。',
    r'The parallel ray passes through F on the other side; the ray through the optical centre also comes from the top of the object. Both have the same slope (object height divided by focal length), so they are parallel and no image can be found on the diagram.'))

# MC35 凹透鏡物像距離
u, f, h, sc = 15, -10, 5, 2
v, hi = cfg(u, f, h)
z, e = SC(sc)
Q.append(mc(2,
    r'有些汽車的後窗貼上一塊薄的凹透鏡，讓司機看見車後的低矮物件。下圖按比例顯示車後的一個物件 O、透鏡及其焦點 F，%s。用比例尺作圖，求物件與其像之間的實際距離。' % z,
    r"Some cars have a thin concave lens on the rear window so that the driver can see low objects behind the car. The figure shows, drawn to scale, an object O behind the car, the lens and its focal points F. %s. Find, by a scale drawing, the actual distance between the object and its image." % e,
    cm((u + v) * sc), [cm((u - v) * sc), cm(-v * sc), cm(u + v)],
    r'像在透鏡左方 %s 格（與物體同一邊），所以物與像相距 $%s-%s=%s$ 格，即 $%s$ cm。%s cm 是誤把像當作在另一邊而相加；%s cm 只是像距；%s cm 只數格數。' % (g(-v), g(u), g(-v), g(u + v), g((u + v) * sc), g((u - v) * sc), g(-v * sc), g(u + v)),
    r'The image is %s squares to the left of the lens (same side as the object), so the object and image are $%s-%s=%s$ squares apart, i.e. $%s$ cm. %s cm wrongly puts the image on the other side; %s cm is the image distance only; %s cm counts squares only.' % (g(-v), g(u), g(-v), g(u + v), g((u + v) * sc), g((u - v) * sc), g(-v * sc), g(u + v)),
    fig=diag(u, h, f)))

# MC36 圖上 1 cm 代表 50 cm
Q.append(mc(2,
    r'一名學生畫投影機的比例尺光線圖，圖上 1 cm 代表實際 50 cm。他在圖上量得屏幕上的像與鏡頭相距 6.4 cm。屏幕與鏡頭實際相距多少？',
    r'A student draws a scale ray diagram of a projector, in which 1 cm on the paper represents 50 cm in reality. On the diagram, the image on the screen is 6.4 cm from the lens. What is the actual distance between the screen and the lens?',
    '3.2 m', ['0.32 m', '12.8 cm', '32 m'],
    r'$6.4\times50=320$ cm $=3.2$ m。0.32 m 和 32 m 是 cm 與 m 換算錯誤；12.8 cm 是把 6.4 除以 50 再乘以 100。',
    r'$6.4\times50=320$ cm $=3.2$ m. 0.32 m and 32 m come from wrong cm–m conversions; 12.8 cm comes from dividing 6.4 by 50 and multiplying by 100.'))

# MC37 虛像放大率
u, f, h = 3, 4, 1
v, hi = cfg(u, f, h)
Q.append(mc(2,
    r'下圖按比例顯示一個物體 O 經凸透鏡所成的像 I，F 為焦點。像的放大率是多少？',
    r'The figure shows, drawn to scale, the image I of an object O formed by a convex lens. F is a focal point. What is the magnification of the image?',
    g(hi / h), [g(h / hi), g(-v / f), sf(f / u, 3)],
    r'像高 %s 格，物高 %s 格，放大率 $=\dfrac{%s}{%s}=%s$（亦等於 $\dfrac{|v|}{u}=\dfrac{%s}{%s}$）。%s 是倒轉了比例；%s 是像距除以焦距；%s 是焦距除以物距。' % (g(hi), g(h), g(hi), g(h), g(hi / h), g(-v), g(u), g(h / hi), g(-v / f), sf(f / u, 3)),
    r'Image height %s squares, object height %s squares, so magnification $=\dfrac{%s}{%s}=%s$ (also equal to $\dfrac{|v|}{u}=\dfrac{%s}{%s}$). %s inverts the ratio; %s is image distance over focal length; %s is focal length over object distance.' % (g(hi), g(h), g(hi), g(h), g(hi / h), g(-v), g(u), g(h / hi), g(-v / f), sf(f / u, 3)),
    fig=diag(u, h, f, image=True, rays=True)))

# MC38 凹透鏡由發散光線求焦距
fF, sc = 5, 3
z, e = SC(sc)
Q.append(mc(2,
    r'下圖按比例顯示兩條平行於主軸的光線經一塊凹透鏡折射，虛線為折射光線的反向延長線，%s。透鏡的焦距是多少？' % z,
    r'The figure shows, drawn to scale, two rays parallel to the principal axis refracted by a concave lens. The dashed lines are the backward extensions of the refracted rays. %s. What is the focal length of the lens?' % e,
    cm(fF * sc), [cm(fF), cm(2 * fF * sc), cm(fF * sc / 2)],
    r'反向延長線在透鏡左方 %d 格處相交，這點是焦點。焦距 $=%d\times%s=%s$ cm（凹透鏡的焦點是虛焦點）。%s cm 只數格數；%s cm 和 %s cm 分別多計或少計一倍。' % (fF, fF, g(sc), g(fF * sc), g(fF), g(2 * fF * sc), g(fF * sc / 2)),
    r'The backward extensions meet %d squares to the left of the lens; this is the focal point. $f=%d\times%s=%s$ cm (a concave lens has a virtual focus). %s cm counts squares only; %s cm and %s cm are double and half of the correct value.' % (fF, fF, g(sc), g(fF * sc), g(fF), g(2 * fF * sc), g(fF * sc / 2)),
    fig=parfig(fF, [2, -2], 'ccv', (-7, 6, -4, 4))))

# MC39 放大鏡看郵票：作圖求像距
u, f, h, sc = 4, 8, 1.5, 1.5
v, hi = cfg(u, f, h)
z, e = SC(sc)
Q.append(mc(2,
    r'一名學生用放大鏡觀看一枚郵票 O。下圖按比例顯示郵票、放大鏡及其焦點 F，%s。用比例尺作圖，下列哪一項正確描述像的位置？' % z,
    r'A student looks at a stamp O through a magnifying glass. The figure shows, drawn to scale, the stamp, the magnifying glass and its focal points F. %s. Using a scale drawing, which of the following correctly describes the position of the image?' % e,
    side_opt(-v * sc, 'same'), [side_opt(-v * sc, 'other'), side_opt(-v, 'same'), side_opt(u * sc, 'same')],
    r'把兩條發散的折射光線向後延長，交於透鏡左方 %s 格處，像距 $=%s\times%s=%s$ cm，是與郵票同一邊的虛像。%s cm 只數格數；%s cm 是物距。' % (g(-v), g(-v), g(sc), g(-v * sc), g(-v), g(u * sc)),
    r'Extending the two diverging rays backwards, they meet %s squares to the left of the lens: image distance $=%s\times%s=%s$ cm, a virtual image on the same side as the stamp. %s cm counts squares only; %s cm is the object distance.' % (g(-v), g(-v), g(sc), g(-v * sc), g(-v), g(u * sc)),
    fig=diag(u, h, f)))

# MC40 學生畫的三條光線，哪條錯
fg = Fig(-11, 9, -4, 4)
fg.axis(); fg.lens('cvx', 3.4); fg.F(4, posr='above right'); fg.arrow(-8, 2, 'O')
fg.raw(ray((-8, 2), (0, 2)) + ray((0, 2), (8, -2), fr=0.3))
fg.raw(ray((-8, 2), (0, 0)) + ray((0, 0), (8, -3.5), fr=0.3))
fg.raw(ray((-8, 2), (0, -2)) + ray((0, -2), (8, -2), fr=0.3))
fg.raw(r'\node[fill=white,inner sep=1pt] at (-4,2.55) {(1)}; \node[fill=white,inner sep=1pt] at (-3,1.35) {(2)}; \node[fill=white,inner sep=1pt] at (-2.0,-1.8) {(3)};')
Q.append(mc(2,
    r'一名學生由物體 O 的頂端畫了三條光線，以找出物體經凸透鏡所成的像，如下圖所示（F 為焦點）。哪一條光線畫錯了？',
    r'A student draws three rays from the top of an object O to find its image formed by a convex lens, as shown in the figure (F is a focal point). Which ray is drawn incorrectly?',
    st('2'), [st('1'), st('3'), st('13')],
    r'(1) 平行主軸的光線折射後經另一邊的 F，正確。(3) 經物體一邊的 F 的光線折射後平行於主軸，正確。(2) 射向光心的光線應沿直線前進，不應偏折，所以 (2) 錯。',
    r'(1) The parallel ray passes through F on the other side: correct. (3) The ray through F on the object side emerges parallel to the axis: correct. (2) A ray towards the optical centre should go straight on without bending, so (2) is wrong.',
    fig=fg.out()))

# ---------- 難 ----------
# MC41 物體由 A 移至 B，像的移動
f, h, sc, uA, uB = 4, 2, 2, 12, 5
vA, hA = cfg(uA, f, h); vB, hB = cfg(uB, f, h)
fg = Fig(-14, 23, -3, 3)
fg.axis(); fg.lens('cvx', 2.6); fg.F(f)
fg.arrow(-uA, h, 'A'); fg.arrow(-uB, h, 'B')
z, e = SC(sc)
MV = lambda d, way: (('遠離透鏡移動 %s' if way else '移近透鏡 %s') % cm(d), ('moves %s away from the lens' if way else 'moves %s towards the lens') % cm(d))
Q.append(mc(3,
    r'下圖按比例顯示一塊凸透鏡及其焦點 F，%s。一個物體先放在 A，然後移至 B。用比例尺作圖，物體由 A 移至 B 時，像怎樣移動？' % z,
    r'The figure shows, drawn to scale, a convex lens and its focal points F. %s. An object is first placed at A and then moved to B. Using a scale drawing, how does the image move when the object moves from A to B?' % e,
    MV((vB - vA) * sc, True), [MV((vB - vA) * sc, False), MV(vB - vA, True), MV(vB * sc, True)],
    r'作圖可得：物體在 A 時，兩條光線交於透鏡右方 %s 格；在 B 時，交於右方 %s 格。像遠離透鏡移動 $%s-%s=%s$ 格，即 %s cm。物體移近焦點時，像遠離透鏡並變大。%s cm 只數格數而沒有乘比例尺；%s cm 是物體在 B 時的像距，不是像移動的距離。' % (g(vA), g(vB), g(vB), g(vA), g(vB - vA), g((vB - vA) * sc), g(vB - vA), g(vB * sc)),
    r'From the drawings: with the object at A, the rays meet %s squares to the right of the lens; at B, they meet %s squares to the right. The image moves $%s-%s=%s$ squares, i.e. %s cm, away from the lens. As the object approaches F, the image moves away from the lens and becomes larger. %s cm counts squares without applying the scale; %s cm is the image distance with the object at B, not the distance moved by the image.' % (g(vA), g(vB), g(vB), g(vA), g(vB - vA), g((vB - vA) * sc), g(vB - vA), g(vB * sc)),
    fig=fg.out()))

# MC42 投影機：幻燈片至屏幕距離
u, f, h, sc = 9, 6, 2, 2
v, hi = cfg(u, f, h)
z, e = SC(sc)
Q.append(mc(3,
    r'投影機的鏡頭可視為一塊凸透鏡。下圖按比例顯示幻燈片 O、鏡頭及其焦點 F，%s。用比例尺作圖，屏幕應放在哪裏才可得到清晰的像？屏幕與幻燈片相距多少？' % z,
    r'The lens of a projector can be regarded as a convex lens. The figure shows, drawn to scale, the slide O, the lens and its focal points F. %s. Using a scale drawing, find where the screen must be placed to get a sharp image. How far is the screen from the slide?' % e,
    cm((u + v) * sc), [cm(v * sc), cm(u + v), cm((u + f) * sc)],
    r'兩條光線交於鏡頭右方 %s 格處，屏幕應放在那裏。屏幕與幻燈片相距 $%s+%s=%s$ 格 $=%s$ cm。%s cm 只是像距；%s cm 只數格數；%s cm 誤把焦點當作像的位置。' % (g(v), g(u), g(v), g(u + v), g((u + v) * sc), g(v * sc), g(u + v), g((u + f) * sc)),
    r'The two rays meet %s squares to the right of the lens, where the screen must be. Screen to slide $=%s+%s=%s$ squares $=%s$ cm. %s cm is the image distance only; %s cm counts squares only; %s cm takes F as the image position.' % (g(v), g(u), g(v), g(u + v), g((u + v) * sc), g(v * sc), g(u + v), g((u + f) * sc)),
    fig=diag(u, h, f)))

# MC43 物體比透鏡高
Q.append(mc(3,
    r'在一幅比例尺光線圖中，代表凸透鏡的直線比物體短，平行於主軸的光線未能射到該直線上。下列哪些是正確的？\\(1) 可以把代表透鏡的直線延長，再照常畫出特殊光線。\\(2) 由作圖求得的像距及像高與透鏡的大小無關。\\(3) 由於物體比透鏡高，透鏡不能形成完整的像。',
    r'In a scale ray diagram, the line representing a convex lens is shorter than the object, so the ray parallel to the principal axis does not reach the line. Which of the following are correct?\\(1) The line representing the lens can be extended and the special rays drawn as usual.\\(2) The image distance and image height obtained do not depend on the size of the lens.\\(3) Since the object is taller than the lens, the lens cannot form a complete image.',
    st('12'), [st('1'), st('13'), st('123')],
    r'特殊光線只是用來定出像的位置的「作圖光線」，實際上不一定經過透鏡。物體頂端射出的其他光線仍可穿過透鏡，聚在同一像點，所以仍形成完整的像（只是較暗），(3) 錯。',
    r'Special rays are construction lines to locate the image; they need not actually pass through the lens. Other rays from the top of the object still pass through the lens and converge at the same image point, so a complete (only dimmer) image is formed; (3) is wrong.'))

# MC44 由實際物高推斷比例尺
u, f, h = 6, 4, 1.5
v, hi = cfg(u, f, h)
H_real = 4.5
sc = H_real / h
Q.append(mc(3,
    r'下圖按比例顯示一個物體 O 經凸透鏡所成的像 I，F 為焦點。圖中沒有寫出比例尺，但已知物體的實際高度是 %s cm。實際像距是多少？' % g(H_real),
    r'The figure shows, drawn to scale, the image I of an object O formed by a convex lens. F is a focal point. The scale is not given, but the actual height of the object is %s cm. What is the actual image distance?' % g(H_real),
    cm(v * sc), [cm(v), cm(v * 2), cm(u * sc)],
    r'物高 %s 格代表 %s cm，所以每一小格代表 $\dfrac{%s}{%s}=%s$ cm。像距 %s 格 $=%s\times%s=%s$ cm。%s cm 只數格數；%s cm 誤以每格 2 cm 計算；%s cm 是物距。' % (g(h), g(H_real), g(H_real), g(h), g(sc), g(v), g(v), g(sc), g(v * sc), g(v), g(v * 2), g(u * sc)),
    r'The object is %s squares tall and represents %s cm, so each square represents $\dfrac{%s}{%s}=%s$ cm. The image is %s squares away: $%s\times%s=%s$ cm. %s cm counts squares only; %s cm wrongly takes 2 cm per square; %s cm is the object distance.' % (g(h), g(H_real), g(H_real), g(h), g(sc), g(v), g(v), g(sc), g(v * sc), g(v), g(v * 2), g(u * sc)),
    fig=diag(u, h, f, image=True, rays=True)))

# MC45 選比例尺（闊度、圖形大小）
Q.append(mc(3,
    r'一個高 3 cm 的物體放在焦距為 16 cm 的凸透鏡前 24 cm 處，所成的實像在透鏡另一邊 48 cm 處，高 6 cm。一名學生要在一張闊 20 格、高 12 格（主軸上下各 6 格）的方格紙上畫比例尺光線圖，並要令圖在方格紙內盡量大。下列哪一個比例尺最合適？',
    r'An object 3 cm tall is placed 24 cm in front of a convex lens of focal length 16 cm. The real image is 48 cm on the other side of the lens and 6 cm tall. A student wants to draw a scale ray diagram on graph paper 20 squares wide and 12 squares high (6 squares above and 6 below the axis), making the diagram as large as the paper allows. Which of the following scales is the most suitable?',
    ('每一小格代表 4 cm', 'each small square represents 4 cm'),
    [('每一小格代表 2 cm', 'each small square represents 2 cm'), ('每一小格代表 2.5 cm', 'each small square represents 2.5 cm'),
     ('每一小格代表 5 cm', 'each small square represents 5 cm')],
    r'物至像共 $24+48=72$ cm：每格 2 cm 需 36 格，每格 2.5 cm 需 28.8 格，都超出 20 格；每格 4 cm 需 18 格，可容納，像高 1.5 格亦少於 6 格。每格 5 cm 雖可容納（14.4 格），但圖形較小，不符合「令圖盡量大」，所以 4 cm 最合適。',
    r'Object to image is $24+48=72$ cm: 2 cm per square needs 36 squares and 2.5 cm needs 28.8 squares, both more than 20. 4 cm per square needs 18 squares, which fits, and the image (1.5 squares) is within 6 squares. 5 cm per square also fits (14.4 squares) but gives a smaller diagram, so it does not make the diagram as large as possible; 4 cm is the most suitable.'))

# MC46 同一物體、兩塊透鏡
u, h, fP, fQ = 12, 2, 4, 6
vP, hP = cfg(u, fP, h); vQ, hQ = cfg(u, fQ, h)
fg = Fig(-14, 15, -3, 3)
fg.axis(); fg.lens('cvx', 2.6); fg.arrow(-u, h, 'O')
fg.raw(r'\fill (%d,0) circle (1.7pt) (%d,0) circle (1.7pt) (%d,0) circle (1.7pt) (%d,0) circle (1.7pt);' % (fP, -fP, fQ, -fQ))
fg.raw(r'\node[below=1pt,fill=white,inner sep=1pt] at (%d,0) {F$_\text{P}$}; \node[below=1pt,fill=white,inner sep=1pt] at (%d,0) {F$_\text{P}$};' % (fP, -fP))
fg.raw(r'\node[above=1pt,fill=white,inner sep=1pt] at (%d,0) {F$_\text{Q}$}; \node[above=1pt,fill=white,inner sep=1pt] at (%d,0) {F$_\text{Q}$};' % (fQ, -fQ))
Q.append(mc(3,
    r'下圖按比例顯示物體 O 及一塊凸透鏡。若用透鏡 P，焦點為 F$_\text{P}$；若換上同一位置的透鏡 Q，焦點為 F$_\text{Q}$。用比例尺作圖，透鏡 P 與透鏡 Q 所成的像的高度之比是多少？',
    r'The figure shows, drawn to scale, an object O and a convex lens. With lens P in place, the focal points are F$_\text{P}$; when it is replaced by lens Q at the same position, the focal points are F$_\text{Q}$. Using scale drawings, what is the ratio of the image heights formed by lens P and lens Q?',
    '1 : 2', ['2 : 1', '2 : 3', '1 : 1'],
    r'分別作圖：透鏡 P 的兩條光線交於右方 %s 格、主軸下方 %s 格；透鏡 Q 的交於右方 %s 格、主軸下方 %s 格。高度比 $=%s:%s=1:2$。2 : 3 是焦距之比，不是像高之比。' % (g(vP), g(-hP), g(vQ), g(-hQ), g(-hP), g(-hQ)),
    r'From the two drawings: for lens P the rays meet %s squares to the right and %s square below the axis; for lens Q they meet %s squares to the right and %s squares below the axis. Ratio $=%s:%s=1:2$. 2 : 3 is the ratio of focal lengths, not of image heights.' % (g(vP), g(-hP), g(vQ), g(-hQ), g(-hP), g(-hQ)),
    fig=fg.out()))

# MC47 凹透鏡：物體移近
f, h, sc, uA, uB = -4, 2, 5, 12, 4
vA, hA = cfg(uA, f, h); vB, hB = cfg(uB, f, h)
fg = Fig(-14, 6, -3, 3)
fg.axis(); fg.lens('ccv', 2.6); fg.F(4)
fg.arrow(-uA, h, 'A'); fg.arrow(-uB, h, 'B', pos='above left')
z, e = SC(sc)
CH = lambda zh, en: (zh, en)
Q.append(mc(3,
    r'下圖按比例顯示一塊凹透鏡及其焦點 F，%s。一個物體由 A 移至 B。用比例尺作圖，下列哪一項正確描述像的變化？' % z,
    r'The figure shows, drawn to scale, a concave lens and its focal points F. %s. An object is moved from A to B. Using scale drawings, which of the following correctly describes the change of the image?' % e,
    ('像移近透鏡 %s，並變大' % cm((vB - vA) * sc), 'The image moves %s towards the lens and becomes larger' % cm((vB - vA) * sc)),
    [('像移近透鏡 %s，並變小' % cm((vB - vA) * sc), 'The image moves %s towards the lens and becomes smaller' % cm((vB - vA) * sc)),
     ('像遠離透鏡移動 %s，並變大' % cm((vB - vA) * sc), 'The image moves %s away from the lens and becomes larger' % cm((vB - vA) * sc)),
     ('像移近透鏡 %s，並變大' % cm((uA - uB) * sc), 'The image moves %s towards the lens and becomes larger' % cm((uA - uB) * sc))],
    r'作圖（反向延長線交點）可得：物體在 A 時，虛像在透鏡左方 %s 格，高 %s 格；在 B 時，虛像在左方 %s 格，高 %s 格。像移近透鏡 %s 格（%s cm）並變大。%s cm 是物體移動的距離。' % (g(-vA), g(hA), g(-vB), g(hB), g(vB - vA), g((vB - vA) * sc), g((uA - uB) * sc)),
    r'From the drawings (intersection of the backward extensions): with the object at A, the virtual image is %s squares left of the lens and %s square tall; at B, %s squares left and %s square tall. The image moves %s square (%s cm) towards the lens and becomes larger. %s cm is the distance moved by the object.' % (g(-vA), g(hA), g(-vB), g(hB), g(vB - vA), g((vB - vA) * sc), g((uA - uB) * sc)),
    fig=fg.out()))

# MC48 遮住半塊透鏡
Q.append(mc(3,
    r'一塊凸透鏡在屏幕上形成一個物體的清晰實像。一名學生用比例尺光線圖求得像距及像高。若用黑紙遮住透鏡的下半部，下列哪些是正確的？\\(1) 像距不變。\\(2) 像高減半。\\(3) 屏幕上的像變暗。',
    r'A convex lens forms a sharp real image of an object on a screen. A student finds the image distance and image height from a scale ray diagram. If the lower half of the lens is covered with black paper, which of the following are correct?\\(1) The image distance is unchanged.\\(2) The image height is halved.\\(3) The image on the screen becomes dimmer.',
    st('13'), [st('12'), st('3'), st('123')],
    r'物體每一點射出的光線仍有一部分穿過透鏡上半部，聚在同一像點，所以像的位置和大小不變，仍是完整的像；但通過透鏡的光較少，像變暗。比例尺作圖的結果不受影響。',
    r'Some rays from every point of the object still pass through the upper half and converge at the same image point, so the position and size of the image are unchanged and the image is complete; less light passes through, so it is dimmer. The scale drawing result is unaffected.'))

# MC49 選比例尺（高度限制）
Q.append(mc(3,
    r'一個高 30 cm 的物體放在焦距為 20 cm 的凸透鏡前 40 cm 處，形成一個高 30 cm 的倒立實像，像在透鏡另一邊 40 cm 處。一名學生要在一張闊 24 格、高 12 格（主軸上下各 6 格）的方格紙上畫比例尺光線圖，並要令圖在方格紙內盡量大。下列哪一個比例尺最合適？',
    r'An object 30 cm tall is placed 40 cm in front of a convex lens of focal length 20 cm, forming an inverted real image 30 cm tall, 40 cm on the other side of the lens. A student wants to draw a scale ray diagram on graph paper 24 squares wide and 12 squares high (6 squares above and 6 below the axis), making the diagram as large as the paper allows. Which of the following scales is the most suitable?',
    ('每一小格代表 5 cm', 'each small square represents 5 cm'),
    [('每一小格代表 2.5 cm', 'each small square represents 2.5 cm'), ('每一小格代表 4 cm', 'each small square represents 4 cm'),
     ('每一小格代表 10 cm', 'each small square represents 10 cm')],
    r'闊度：$40+40=80$ cm，每格 4 cm 需 20 格，每格 5 cm 需 16 格，都可容納（2.5 cm 需 32 格，太闊）。高度：物高和像高都是 30 cm，主軸上下各只有 6 格；每格 4 cm 需 7.5 格，超出；每格 5 cm 需 6 格，剛好容納。每格 10 cm 雖可容納，但圖形較小，不符合「令圖盡量大」。',
    r'Width: $40+40=80$ cm needs 20 squares at 4 cm and 16 squares at 5 cm, both fit (2.5 cm needs 32, too wide). Height: the object and image are both 30 cm, with only 6 squares above and below the axis; 4 cm per square needs 7.5 squares, too many; 5 cm needs 6 squares, which just fits. 10 cm per square also fits but gives a smaller diagram, so it does not make the diagram as large as possible.'))

# MC50 由像高推算物高
Q.append(mc(3,
    r'在一幅凸透鏡的比例尺光線圖中，每一小格代表 2 cm。圖中物體離透鏡 6 格，實像離透鏡 9 格，像高 3 格。物體的實際高度是多少？',
    r'In a scale ray diagram of a convex lens, each small square represents 2 cm. On the diagram, the object is 6 squares from the lens, the real image is 9 squares from the lens and the image is 3 squares tall. What is the actual height of the object?',
    cm(3 * 6 / 9 * 2), [cm(3 * 9 / 6 * 2), cm(3 * 6 / 9), cm(3 * 2)],
    r'放大率 $=\dfrac{v}{u}=\dfrac{9}{6}=1.5$，物高 $=\dfrac{3}{1.5}=2$ 格 $=4$ cm。9 cm 是誤把放大率乘上去；2 cm 沒有乘比例尺；6 cm 是像的實際高度。',
    r'Magnification $=\dfrac{v}{u}=\dfrac{9}{6}=1.5$, so the object height $=\dfrac{3}{1.5}=2$ squares $=4$ cm. 9 cm multiplies by the magnification instead; 2 cm is not converted; 6 cm is the actual image height.'))


# =====================================================================
# SQ（30 題）
# =====================================================================
def pa_draw(f, u, marks=2):
    """作圖分題（a）。"""
    virt = f < 0 or u < f
    if virt:
        zh = r'在圖中畫出由物體頂端射出的兩條光線，以定出像的位置，並畫出像。'
        en = r'In the figure, draw two rays from the top of the object to locate the image, and draw the image.'
        mz = r'兩條正確的特殊光線（反向延長線用虛線）\quad 1A\\像以虛線箭咀畫在延長線交點\quad 1A'
        me = r'Two correct special rays (backward extensions dashed)\quad 1A\\Image drawn as a dashed arrow at the intersection of the extensions\quad 1A'
    else:
        zh = r'在圖中畫出由物體頂端射出的兩條光線，以定出像的位置，並畫出像。'
        en = r'In the figure, draw two rays from the top of the object to locate the image, and draw the image.'
        mz = r'兩條正確的特殊光線（有箭咀）\quad 1A\\像以實線箭咀畫在交點\quad 1A'
        me = r'Two correct special rays (with arrows)\quad 1A\\Image drawn as a solid arrow at the intersection\quad 1A'
    return P(marks, 0, zh, en, mz, me, '1A+1A')


def pa_val(u, f, h, sc):
    v, hi = cfg(u, f, h)
    if v > 0:
        sz, se = '（在透鏡另一邊）', ' (on the other side of the lens)'
    else:
        sz, se = '（與物體同一邊）', ' (on the same side as the object)'
    mz = r'像距 $=%s\times%s=%s$ cm%s\quad 1A\\像高 $=%s\times%s=%s$ cm\quad 1A\\（接受 $\pm0.5$ 格）' % (g(abs(v)), g(sc), g(abs(v) * sc), sz, g(abs(hi)), g(sc), g(abs(hi) * sc))
    me = r'Image distance $=%s\times%s=%s$ cm%s\quad 1A\\Image height $=%s\times%s=%s$ cm\quad 1A\\(accept $\pm0.5$ square)' % (g(abs(v)), g(sc), g(abs(v) * sc), se, g(abs(hi)), g(sc), g(abs(hi) * sc))
    return P(2, 2, r'由此求實際的像距及像高。', r'Hence find the actual image distance and image height.', mz, me, '1A+1A')


def nature(u, f):
    v, m = img(u, f)
    if v > 0:
        a = ('倒立', 'inverted'); r = ('實像', 'real')
    else:
        a = ('正立', 'erect'); r = ('虛像', 'virtual')
    am = abs(m)
    sz = ('放大', 'magnified') if am > 1 + 1e-9 else (('縮小', 'diminished') if am < 1 - 1e-9 else ('與物體同樣大小', 'same size as the object'))
    return ('%s、%s的%s' % (a[0], sz[0], r[0]), '%s, %s and %s' % (r[1], a[1], sz[1]))


def pa_nat(u, f, marks=1):
    nz, ne = nature(u, f)
    return P(marks, 1, r'寫出像的性質。', r'State the nature of the image.', nz + r'\quad 1A', ne.capitalize() + r'\quad 1A', '1A')


# ---------- 易 ----------
# SQ1 蠟燭
u, f, h, sc = 14, 6, 2, 4
z, e = SC(sc)
Q.append(sq(1,
    r'在光具座上，一枝蠟燭 O 放在凸透鏡前。下圖按比例顯示蠟燭、透鏡及其焦點 F，%s。' % z,
    r'On an optical bench, a candle O is placed in front of a convex lens. The figure shows, drawn to scale, the candle, the lens and its focal points F. %s.' % e,
    [pa_draw(f, u), pa_val(u, f, h, sc), pa_nat(u, f)], fig=diag(u, h, f)))

# SQ2 物體在 2F
u, f, h, sc = 14, 7, 2, 1
v, hi = cfg(u, f, h)
z, e = SC(sc)
Q.append(sq(1,
    r'下圖按比例顯示一個物體 O、一塊凸透鏡及其焦點 F，%s。' % z,
    r'The figure shows, drawn to scale, an object O, a convex lens and its focal points F. %s.' % e,
    [pa_draw(f, u), pa_val(u, f, h, sc),
     P(2, 2, r'求像的放大率，並說明像與物體的大小關係。', r'Find the magnification of the image and state how the size of the image compares with that of the object.',
       r'放大率 $=\dfrac{%s}{%s}=1$\quad 1A\\像與物體同樣大小\quad 1A' % (g(-hi), g(h)), r'Magnification $=\dfrac{%s}{%s}=1$\quad 1A\\The image is the same size as the object\quad 1A' % (g(-hi), g(h)), '1A+1A')],
    fig=diag(u, h, f)))

# SQ3 放大鏡
u, f, h, sc = 2, 4, 1.5, 1
z, e = SC(sc)
Q.append(sq(1,
    r'一名學生用凸透鏡作放大鏡觀看一粒米 O。下圖按比例顯示米粒、透鏡及其焦點 F，%s。' % z,
    r'A student uses a convex lens as a magnifying glass to look at a grain of rice O. The figure shows, drawn to scale, the rice grain, the lens and its focal points F. %s.' % e,
    [pa_draw(f, u), pa_val(u, f, h, sc), pa_nat(u, f)], fig=diag(u, h, f, box=(-6, 7, -2, 5))))

# SQ4 凹透鏡
u, f, h, sc = 8, -8, 3, 2
z, e = SC(sc)
Q.append(sq(1,
    r'下圖按比例顯示一個物體 O、一塊凹透鏡及其焦點 F，%s。' % z,
    r'The figure shows, drawn to scale, an object O, a concave lens and its focal points F. %s.' % e,
    [pa_draw(f, u), pa_val(u, f, h, sc), pa_nat(u, f)], fig=diag(u, h, f)))

# SQ5 相機
u, f, h, sc = 15, 6, 3, 2
v, hi = cfg(u, f, h)
z, e = SC(sc)
Q.append(sq(1,
    r'一部簡單相機的鏡頭可視為一塊凸透鏡。下圖按比例顯示被拍攝的物體 O、鏡頭及其焦點 F，%s。' % z,
    r'The lens of a simple camera can be regarded as a convex lens. The figure shows, drawn to scale, the object O being photographed, the lens and its focal points F. %s.' % e,
    [pa_draw(f, u), pa_val(u, f, h, sc),
     P(1, 1, r'相機的感光器應放在鏡頭後多遠處，才可拍得清晰的照片？', r'How far behind the lens should the image sensor of the camera be placed to obtain a sharp photograph?',
       r'%s（即像距）\quad 1A' % cm(v * sc), r'%s (the image distance)\quad 1A' % cm(v * sc), '1A')],
    fig=diag(u, h, f)))

# SQ6 投影機
u, f, h, sc = 6, 4, 1, 5
v, hi = cfg(u, f, h)
z, e = SC(sc)
Q.append(sq(1,
    r'投影機的鏡頭可視為一塊凸透鏡。下圖按比例顯示幻燈片上的圖案 O、鏡頭及其焦點 F，%s。' % z,
    r'The lens of a projector can be regarded as a convex lens. The figure shows, drawn to scale, a pattern O on the slide, the lens and its focal points F. %s.' % e,
    [pa_draw(f, u), pa_val(u, f, h, sc),
     P(2, 2, r'解釋為何幻燈片要倒轉放入投影機。', r'Explain why the slide is put into the projector upside down.',
       r'屏幕上的像是倒立的\quad 1A\\把幻燈片倒轉放入，屏幕上的像便是正立的\quad 1A', r'The image on the screen is inverted\quad 1A\\Inserting the slide upside down makes the image on the screen upright\quad 1A', '1A+1A')],
    fig=diag(u, h, f)))

# SQ7 防盜眼
u, f, h, sc = 6, -12, 3, 5
z, e = SC(sc)
Q.append(sq(1,
    r'大門上的防盜眼可視為一塊凹透鏡。下圖按比例顯示門外的訪客 O、透鏡及其焦點 F，%s。' % z,
    r'The peephole on a door can be regarded as a concave lens. The figure shows, drawn to scale, a visitor O outside the door, the lens and its focal points F. %s.' % e,
    [pa_draw(f, u), pa_val(u, f, h, sc), pa_nat(u, f)], fig=diag(u, h, f)))

# SQ8 空白方格：由數據作圖
u, f, h, sc = 12, 4, 2, 2.5
v, hi = cfg(u, f, h)
Q.append(sq(1,
    r'一個高 5 cm 的物體放在焦距為 10 cm 的凸透鏡前 30 cm 處。下圖的方格紙已畫出透鏡及主軸，每一小格代表 2.5 cm。',
    r'An object 5 cm tall is placed 30 cm in front of a convex lens of focal length 10 cm. The lens and the principal axis are drawn on the graph paper below. Each small square represents 2.5 cm.',
    [P(2, 1, r'物體及焦點應分別畫在離透鏡多少格？物體應畫成多少格高？', r'How many squares from the lens should the object and the focal points be drawn? How many squares tall should the object be?',
       r'物體 $\dfrac{30}{2.5}=12$ 格，焦點 $\dfrac{10}{2.5}=4$ 格\quad 1A\\物高 $\dfrac{5}{2.5}=2$ 格\quad 1A', r'Object $\dfrac{30}{2.5}=12$ squares, focal points $\dfrac{10}{2.5}=4$ squares\quad 1A\\Object height $\dfrac{5}{2.5}=2$ squares\quad 1A', '1A+1A'),
     P(2, 0, r'在方格紙上畫出物體、兩個焦點及兩條光線，以定出像。', r'On the graph paper, draw the object, the two focal points and two rays to locate the image.',
       r'物體及焦點位置正確\quad 1A\\兩條正確光線及實像\quad 1A', r'Object and focal points correctly placed\quad 1A\\Two correct rays and the real image\quad 1A', '1A+1A'),
     pa_val(u, f, h, sc)],
    fig=blank(-14, 9, -4, 4)))

# SQ9 放大鏡看硬幣
u, f, h, sc = 3, 5, 1, 0.5
v, hi = cfg(u, f, h)
z, e = SC(sc)
Q.append(sq(1,
    r'一名學生用放大鏡觀看硬幣上的一個數字 O。下圖按比例顯示數字、放大鏡及其焦點 F，%s。' % z,
    r'A student looks at a number O on a coin through a magnifying glass. The figure shows, drawn to scale, the number, the magnifying glass and its focal points F. %s.' % e,
    [pa_draw(f, u), pa_val(u, f, h, sc),
     P(1, 1, r'求像的放大率。', r'Find the magnification of the image.', r'放大率 $=\dfrac{%s}{%s}=%s$\quad 1A' % (g(hi), g(h), g(hi / h)), r'Magnification $=\dfrac{%s}{%s}=%s$\quad 1A' % (g(hi), g(h), g(hi / h)), '1A')],
    fig=diag(u, h, f, box=(-10, 10, -2, 4))))

# ---------- 中 ----------
# SQ10 放大率兩個方法 + 移動物體
u, f, h, sc = 9, 6, 2, 1
v, hi = cfg(u, f, h)
z, e = SC(sc)
Q.append(sq(2,
    r'下圖按比例顯示一個物體 O、一塊凸透鏡及其焦點 F，%s。' % z,
    r'The figure shows, drawn to scale, an object O, a convex lens and its focal points F. %s.' % e,
    [pa_draw(f, u), pa_val(u, f, h, sc),
     P(2, 2, r'用兩個不同的方法求像的放大率。', r'Find the magnification of the image by two different methods.',
       r'$\dfrac{\text{像高}}{\text{物高}}=\dfrac{%s}{%s}=%s$\quad 1A\\$\dfrac{v}{u}=\dfrac{%s}{%s}=%s$\quad 1A' % (g(-hi), g(h), g(-hi / h), g(v), g(u), g(v / u)),
       r'$\dfrac{\text{image height}}{\text{object height}}=\dfrac{%s}{%s}=%s$\quad 1A\\$\dfrac{v}{u}=\dfrac{%s}{%s}=%s$\quad 1A' % (g(-hi), g(h), g(-hi / h), g(v), g(u), g(v / u)), '1A+1A'),
     P(2, 2, r'若把物體移至離透鏡 12 cm 處，預測像的位置及大小會怎樣改變。', r'If the object is moved to 12 cm from the lens, predict how the position and the size of the image will change.',
       r'像移近透鏡（至約 12 cm 處）\quad 1A\\像變小（與物體同樣大小）\quad 1A', r'The image moves closer to the lens (to about 12 cm)\quad 1A\\The image becomes smaller (same size as the object)\quad 1A', '1A+1A')],
    fig=diag(u, h, f)))

# SQ11 投影機：更大的像
u, f, h, sc = 7.5, 5, 1.5, 2
v, hi = cfg(u, f, h)
z, e = SC(sc)
Q.append(sq(2,
    r'投影機的鏡頭可視為一塊凸透鏡。下圖按比例顯示幻燈片上的圖案 O、鏡頭及其焦點 F，%s。' % z,
    r'The lens of a projector can be regarded as a convex lens. The figure shows, drawn to scale, a pattern O on the slide, the lens and its focal points F. %s.' % e,
    [pa_draw(f, u), pa_val(u, f, h, sc),
     P(2, 2, r'把屏幕移遠後，要在屏幕上得到更大的清晰像，幻燈片應移近還是移離鏡頭？解釋你的答案。', r'After the screen is moved farther away, should the slide be moved towards or away from the lens to get a larger sharp image on the screen? Explain your answer.',
       r'移近鏡頭（但仍在焦點以外）\quad 1A\\物體愈接近焦點，像距愈大，像亦愈大\quad 1A', r'Towards the lens (but still outside the focal point)\quad 1A\\The closer the object is to F, the larger the image distance and the larger the image\quad 1A', '1A+1A')],
    fig=diag(u, h, f)))

# SQ12 凹透鏡不能成實像
u, f, h, sc = 12, -6, 3, 2.5
z, e = SC(sc)
Q.append(sq(2,
    r'下圖按比例顯示一個物體 O、一塊凹透鏡及其焦點 F，%s。' % z,
    r'The figure shows, drawn to scale, an object O, a concave lens and its focal points F. %s.' % e,
    [pa_draw(f, u), pa_val(u, f, h, sc),
     P(2, 2, r'解釋為何無論物體放在哪裏，凹透鏡都不能在屏幕上形成像。', r'Explain why a concave lens cannot form an image on a screen wherever the object is placed.',
       r'光線經凹透鏡折射後向外發散，不會相交\quad 1A\\只有反向延長線相交，形成虛像，不能投射在屏幕上\quad 1A', r'Rays diverge after refraction by a concave lens and never meet\quad 1A\\Only their backward extensions meet, forming a virtual image which cannot be formed on a screen\quad 1A', '1A+1A')],
    fig=diag(u, h, f)))

# SQ13 放大鏡：虛像不能投射
u, f, h, sc = 3, 4, 1, 1
z, e = SC(sc)
Q.append(sq(2,
    r'下圖按比例顯示一個物體 O、一塊凸透鏡及其焦點 F，%s。' % z,
    r'The figure shows, drawn to scale, an object O, a convex lens and its focal points F. %s.' % e,
    [pa_draw(f, u), pa_val(u, f, h, sc), pa_nat(u, f),
     P(1, 2, r'一名學生在透鏡右方放置屏幕，嘗試接收這個像。他能否成功？解釋你的答案。', r'A student places a screen on the right of the lens to try to capture this image. Will he succeed? Explain your answer.',
       r'不能；折射光線在透鏡右方發散，從未真正相交，像是虛像\quad 1A', r'No; the refracted rays diverge on the right and never actually meet, so the image is virtual\quad 1A', '1A')],
    fig=diag(u, h, f, box=(-14, 7, -2, 6))))

# SQ14 選比例尺再作圖
Q.append(sq(2,
    r'一個高 8 cm 的物體放在焦距為 12 cm 的凸透鏡前 36 cm 處。一名學生要在下圖的方格紙（闊 20 格，主軸上下各 5 格）上畫比例尺光線圖，透鏡已畫在圖中。可選的比例尺為每一小格代表 2 cm、4 cm 或 10 cm。',
    r'An object 8 cm tall is placed 36 cm in front of a convex lens of focal length 12 cm. A student wants to draw a scale ray diagram on the graph paper below (20 squares wide, 5 squares above and 5 below the axis), on which the lens has been drawn. The possible scales are 2 cm, 4 cm or 10 cm per small square.',
    [P(2, 3, r'應選用哪一個比例尺？解釋你的答案。', r'Which scale should be chosen? Explain your answer.',
       r'每一小格代表 4 cm\quad 1A\\每格 2 cm 時物體在透鏡左方 18 格，超出方格紙；每格 10 cm 的圖形太小，誤差大\quad 1A',
       r'4 cm per square\quad 1A\\At 2 cm per square the object would be 18 squares left of the lens, off the paper; at 10 cm per square the diagram is too small and inaccurate\quad 1A', '1A+1A'),
     P(3, 0, r'在方格紙上畫出物體、焦點及兩條光線，以定出像。', r'On the graph paper, draw the object, the focal points and two rays to locate the image.',
       r'物體（9 格處，高 2 格）及焦點（3 格處）位置正確\quad 1A\\兩條正確光線\quad 1A\\實像畫在正確位置\quad 1A',
       r'Object (9 squares away, 2 squares tall) and focal points (3 squares away) correct\quad 1A\\Two correct rays\quad 1A\\Real image at the correct position\quad 1A', '1A+1A+1A'),
     P(2, 2, r'由此求實際的像距及像高。', r'Hence find the actual image distance and image height.',
       r'像距 $=4.5\times4=18$ cm\quad 1A\\像高 $=1\times4=4$ cm\quad 1A', r'Image distance $=4.5\times4=18$ cm\quad 1A\\Image height $=1\times4=4$ cm\quad 1A', '1A+1A')],
    fig=blank(-12, 8, -5, 5)))
assert cfg(9, 3, 2) == (4.5, -1)

# SQ15 由平行光線求焦距，再作圖
fF, sc = 6, 2.5
u2, h2 = 18, 2
v2, hi2 = cfg(u2, fF, h2)
Q.append(sq(2,
    r'下圖按比例顯示兩條平行於主軸的光線經一塊透鏡折射，每一小格代表 2.5 cm。',
    r'The figure shows, drawn to scale, two rays parallel to the principal axis refracted by a lens. Each small square represents 2.5 cm.',
    [P(2, 2, r'這是哪一類透鏡？求它的焦距。', r'What type of lens is this? Find its focal length.',
       r'凸透鏡（光線會聚）\quad 1A\\$f=6\times2.5=15$ cm\quad 1A', r'Convex lens (the rays converge)\quad 1A\\$f=6\times2.5=15$ cm\quad 1A', '1A+1A'),
     P(2, 0, r'一個高 5 cm 的物體放在透鏡前 45 cm 處。在圖中畫出物體，並畫出兩條光線以定出像。', r'An object 5 cm tall is placed 45 cm in front of the lens. In the figure, draw the object and two rays to locate the image.',
       r'物體畫在左方 18 格、高 2 格\quad 1A\\兩條正確光線及實像\quad 1A', r'Object drawn 18 squares to the left, 2 squares tall\quad 1A\\Two correct rays and the real image\quad 1A', '1A+1A'),
     P(2, 2, r'由此求實際的像距及像高。', r'Hence find the actual image distance and image height.',
       r'像距 $=%s\times2.5=%s$ cm\quad 1A\\像高 $=%s\times2.5=%s$ cm\quad 1A' % (g(v2), g(v2 * sc), g(-hi2), g(-hi2 * sc)),
       r'Image distance $=%s\times2.5=%s$ cm\quad 1A\\Image height $=%s\times2.5=%s$ cm\quad 1A' % (g(v2), g(v2 * sc), g(-hi2), g(-hi2 * sc)), '1A+1A')],
    fig=parfig(fF, [1.5, -1.5], 'cvx', (-20, 11, -3, 3))))

# SQ16 凹透鏡：由發散光線求焦距，再作圖
fF, sc = 4, 5
u2, h2 = 4, 2
v2, hi2 = cfg(u2, -fF, h2)
Q.append(sq(2,
    r'下圖按比例顯示兩條平行於主軸的光線經一塊透鏡折射，虛線為折射光線的反向延長線，每一小格代表 5 cm。',
    r'The figure shows, drawn to scale, two rays parallel to the principal axis refracted by a lens. The dashed lines are the backward extensions of the refracted rays. Each small square represents 5 cm.',
    [P(2, 2, r'這是哪一類透鏡？求它的焦距。', r'What type of lens is this? Find its focal length.',
       r'凹透鏡（光線發散）\quad 1A\\$f=4\times5=20$ cm\quad 1A', r'Concave lens (the rays diverge)\quad 1A\\$f=4\times5=20$ cm\quad 1A', '1A+1A'),
     P(2, 0, r'一個高 10 cm 的物體放在透鏡前 20 cm 處。在圖中畫出物體，並畫出兩條光線以定出像。', r'An object 10 cm tall is placed 20 cm in front of the lens. In the figure, draw the object and two rays to locate the image.',
       r'物體畫在左方 4 格、高 2 格\quad 1A\\兩條正確光線（反向延長線用虛線）及虛像\quad 1A', r'Object drawn 4 squares to the left, 2 squares tall\quad 1A\\Two correct rays (extensions dashed) and the virtual image\quad 1A', '1A+1A'),
     P(2, 2, r'由此求實際的像距及像高。', r'Hence find the actual image distance and image height.',
       r'像距 $=%s\times5=%s$ cm（與物體同一邊）\quad 1A\\像高 $=%s\times5=%s$ cm\quad 1A' % (g(-v2), g(-v2 * sc), g(hi2), g(hi2 * sc)),
       r'Image distance $=%s\times5=%s$ cm (same side as the object)\quad 1A\\Image height $=%s\times5=%s$ cm\quad 1A' % (g(-v2), g(-v2 * sc), g(hi2), g(hi2 * sc)), '1A+1A')],
    fig=parfig(fF, [2.5, -2.5], 'ccv', (-7, 7, -5, 5))))

# SQ17 放大鏡看螞蟻：眼睛位置
u, f, h, sc = 2, 3, 1, 0.5
z, e = SC(sc)
Q.append(sq(2,
    r'一名學生用放大鏡觀看一隻螞蟻 O。下圖按比例顯示螞蟻、放大鏡及其焦點 F，%s。' % z,
    r'A student looks at an ant O through a magnifying glass. The figure shows, drawn to scale, the ant, the magnifying glass and its focal points F. %s.' % e,
    [pa_draw(f, u), pa_val(u, f, h, sc),
     P(2, 2, r'學生的眼睛應放在透鏡哪一邊？解釋你的答案。', r'On which side of the lens should the student’s eye be placed? Explain your answer.',
       r'透鏡右方（與螞蟻相對的一邊）\quad 1A\\折射光線在右方射出，進入眼睛後看似由虛像發出\quad 1A', r'On the right of the lens (opposite to the ant)\quad 1A\\The refracted rays emerge on the right; entering the eye, they appear to come from the virtual image\quad 1A', '1A+1A')],
    fig=diag(u, h, f, box=(-8, 6, -2, 4))))

# SQ18 相機：物體移遠
u, f, h, sc = 20, 4, 4, 1.5
z, e = SC(sc)
Q.append(sq(2,
    r'相機的鏡頭可視為一塊凸透鏡。下圖按比例顯示被拍攝的物體 O、鏡頭及其焦點 F，%s。' % z,
    r'The lens of a camera can be regarded as a convex lens. The figure shows, drawn to scale, the object O being photographed, the lens and its focal points F. %s.' % e,
    [pa_draw(f, u), pa_val(u, f, h, sc),
     P(2, 2, r'若物體移至更遠處，要拍得清晰的照片，鏡頭與感光器的距離應增加還是減少？解釋你的答案。', r'If the object moves farther away, should the distance between the lens and the image sensor be increased or decreased to obtain a sharp photograph? Explain your answer.',
       r'減少\quad 1A\\物距增大時，像移近透鏡（趨向焦點）\quad 1A', r'Decreased\quad 1A\\As the object distance increases, the image moves closer to the lens (towards F)\quad 1A', '1A+1A')],
    fig=diag(u, h, f)))

# SQ19 汽車後窗凹透鏡
u, f, h, sc = 10, -15, 5, 4
z, e = SC(sc)
Q.append(sq(2,
    r'有些汽車的後窗貼上一塊薄的凹透鏡。下圖按比例顯示車後的一個物件 O、透鏡及其焦點 F，%s。' % z,
    r'Some cars have a thin concave lens on the rear window. The figure shows, drawn to scale, an object O behind the car, the lens and its focal points F. %s.' % e,
    [pa_draw(f, u), pa_val(u, f, h, sc),
     P(2, 2, r'根據你的作圖結果，解釋為何這塊透鏡能讓司機看到較大的範圍。', r'Using the result of your drawing, explain why this lens lets the driver see a wider view.',
       r'凹透鏡形成正立、縮小的虛像\quad 1A\\像較小，所以同一塊透鏡內可容納較大範圍的景物\quad 1A', r'A concave lens forms an erect, diminished virtual image\quad 1A\\Since images are smaller, a wider scene fits within the lens\quad 1A', '1A+1A')],
    fig=diag(u, h, f)))

# SQ20 影印放大
u, f, h, sc = 12, 6, 2, 1.5
z, e = SC(sc)
Q.append(sq(2,
    r'下圖按比例顯示一個物體 O、一塊凸透鏡及其焦點 F，%s。屏幕放在像的位置。' % z,
    r'The figure shows, drawn to scale, an object O, a convex lens and its focal points F. %s. A screen is placed at the position of the image.' % e,
    [pa_draw(f, u), pa_val(u, f, h, sc), pa_nat(u, f),
     P(2, 2, r'若要在屏幕上得到比物體大的清晰像，物體和屏幕應怎樣移動？', r'To obtain a sharp image larger than the object on the screen, how should the object and the screen be moved?',
       r'物體移近透鏡（但保持在 F 與 2F 之間）\quad 1A\\屏幕移離透鏡\quad 1A', r'Move the object towards the lens (keeping it between F and 2F)\quad 1A\\Move the screen away from the lens\quad 1A', '1A+1A')],
    fig=diag(u, h, f)))

# SQ21 學生作圖的錯誤
u, f, h, sc = 3, 6, 1, 2
v, hi = cfg(u, f, h)
fg = Fig(-8, 9, -3, 4)
fg.axis(); fg.lens('cvx', 3.2); fg.F(6); fg.arrow(-u, h, 'O', pos='below left')
fg.raw(ray((-3, 1), (0, 1)) + ray((0, 1), (8, -0.3333), fr=0.4) + r'\draw[thick] (-3,1) -- (0,0) -- (8,-2.6667);')
fg.raw(r'\draw[thick] (0,1) -- (-6,2); \draw[thick] (-3,1) -- (-6,2);')
fg.arrow(-6, 2, 'I')
z, e = SC(sc)
Q.append(sq(2,
    r'一名學生畫比例尺光線圖，找出放大鏡所成的像。下圖是他的作圖，O 為物體，F 為焦點，%s。' % z,
    r'A student draws a scale ray diagram to find the image formed by a magnifying glass. The figure shows his drawing. O is the object and F is a focal point. %s.' % e,
    [P(2, 2, r'指出圖中兩處畫法上的錯誤。', r'Point out two mistakes in the way the diagram is drawn.',
       r'光線的反向延長線應用虛線\quad 1A\\虛像 I 應用虛線畫出\quad 1A\\（或：經光心的光線沒有箭咀）', r'The backward extensions of the rays should be dashed\quad 1A\\The virtual image I should be drawn as a dashed line\quad 1A\\(or: the ray through the optical centre has no arrow)', '1A+1A'),
     P(2, 2, r'由圖求實際的像距及像高。', r'From the diagram, find the actual image distance and image height.',
       r'像距 $=%s\times%s=%s$ cm（與物體同一邊）\quad 1A\\像高 $=%s\times%s=%s$ cm\quad 1A' % (g(-v), g(sc), g(-v * sc), g(hi), g(sc), g(hi * sc)),
       r'Image distance $=%s\times%s=%s$ cm (same side as the object)\quad 1A\\Image height $=%s\times%s=%s$ cm\quad 1A' % (g(-v), g(sc), g(-v * sc), g(hi), g(sc), g(hi * sc)), '1A+1A'),
     pa_nat(u, f)],
    fig=fg.out()))

# SQ22 空白方格：凹透鏡
u, f, h, sc = 6, -3, 3, 2
v, hi = cfg(u, f, h)
Q.append(sq(2,
    r'一個高 6 cm 的物體放在焦距為 6 cm 的凹透鏡前 12 cm 處。下圖的方格紙已畫出透鏡及主軸，每一小格代表 2 cm。',
    r'An object 6 cm tall is placed 12 cm in front of a concave lens of focal length 6 cm. The lens and the principal axis are drawn on the graph paper below. Each small square represents 2 cm.',
    [P(2, 0, r'在方格紙上標出兩個焦點 F，並畫出物體。', r'On the graph paper, mark the two focal points F and draw the object.',
       r'兩個 F 在透鏡兩邊 3 格處\quad 1A\\物體在左方 6 格、高 3 格\quad 1A', r'F at 3 squares on each side of the lens\quad 1A\\Object 6 squares to the left, 3 squares tall\quad 1A', '1A+1A'),
     pa_draw(f, u), pa_val(u, f, h, sc)],
    fig=blank(-8, 5, -4, 4, kind='ccv')))

# SQ23 投影機：屏幕距離及放大率
u, f, h, sc = 5, 4, 1, 2.5
v, hi = cfg(u, f, h)
z, e = SC(sc)
Q.append(sq(2,
    r'投影機的鏡頭可視為一塊凸透鏡。下圖按比例顯示幻燈片 O、鏡頭及其焦點 F，%s。' % z,
    r'The lens of a projector can be regarded as a convex lens. The figure shows, drawn to scale, the slide O, the lens and its focal points F. %s.' % e,
    [pa_draw(f, u), pa_val(u, f, h, sc),
     P(1, 1, r'屏幕與幻燈片相距多少？', r'How far is the screen from the slide?',
       r'$(%s+%s)\times%s=%s$ cm\quad 1A' % (g(u), g(v), g(sc), g((u + v) * sc)), r'$(%s+%s)\times%s=%s$ cm\quad 1A' % (g(u), g(v), g(sc), g((u + v) * sc)), '1A'),
     P(1, 1, r'求像的放大率。', r'Find the magnification of the image.', r'$\dfrac{%s}{%s}=%s$\quad 1A' % (g(-hi), g(h), g(-hi / h)), r'$\dfrac{%s}{%s}=%s$\quad 1A' % (g(-hi), g(h), g(-hi / h)), '1A')],
    fig=diag(u, h, f)))

# SQ24 同一透鏡，兩個物體
f, h, sc, uA, uB = 4, 1, 1, 12, 3
vA, hA = cfg(uA, f, h); vB, hB = cfg(uB, f, h)
fg = Fig(-14, 8, -2, 5)
fg.axis(); fg.lens('cvx', (-1.6, 4.6)); fg.F(f)
fg.arrow(-uA, h, 'A'); fg.arrow(-uB, h, 'B')
Q.append(sq(2,
    r'下圖按比例顯示兩個相同的物體 A 和 B、一塊凸透鏡及其焦點 F，每一小格代表 1 cm。',
    r'The figure shows, drawn to scale, two identical objects A and B, a convex lens and its focal points F. Each small square represents 1 cm.',
    [P(2, 0, r'在圖中畫出兩條光線，以定出 A 的像，並求像距。', r'In the figure, draw two rays to locate the image of A, and find the image distance.',
       r'兩條正確光線及實像\quad 1A\\像距 $=%s$ cm\quad 1A' % g(vA * sc), r'Two correct rays and the real image\quad 1A\\Image distance $=%s$ cm\quad 1A' % g(vA * sc), '1A+1A'),
     P(2, 0, r'在圖中畫出兩條光線，以定出 B 的像，並求像距。', r'In the figure, draw two rays to locate the image of B, and find the image distance.',
       r'兩條正確光線（反向延長線用虛線）及虛像\quad 1A\\像距 $=%s$ cm（與物體同一邊）\quad 1A' % g(-vB * sc), r'Two correct rays (extensions dashed) and the virtual image\quad 1A\\Image distance $=%s$ cm (same side as the object)\quad 1A' % g(-vB * sc), '1A+1A'),
     P(2, 2, r'比較兩個像的性質。', r'Compare the nature of the two images.',
       r'A 的像：%s\quad 1A\\B 的像：%s\quad 1A' % (nature(uA, f)[0], nature(uB, f)[0]), r'Image of A: %s\quad 1A\\Image of B: %s\quad 1A' % (nature(uA, f)[1], nature(uB, f)[1]), '1A+1A')],
    fig=fg.out()))

# ---------- 難 ----------
# SQ25 由實際焦距推斷比例尺
u, f, h = 6, 4, 1.5
v, hi = cfg(u, f, h)
sc = 12 / f
Q.append(sq(3,
    r'下圖按比例顯示一個物體 O、一塊凸透鏡及其焦點 F，但圖中沒有寫出比例尺。已知透鏡的實際焦距是 12 cm。',
    r'The figure shows, drawn to scale, an object O, a convex lens and its focal points F, but the scale is not given. The actual focal length of the lens is 12 cm.',
    [P(1, 1, r'寫出圖中所用的比例尺。', r'State the scale used in the figure.',
       r'焦距 4 格代表 12 cm，每一小格代表 3 cm\quad 1A', r'The focal length of 4 squares represents 12 cm, so each square represents 3 cm\quad 1A', '1A'),
     pa_draw(f, u), pa_val(u, f, h, sc),
     P(1, 1, r'求物體的實際高度。', r'Find the actual height of the object.', r'$%s\times3=%s$ cm\quad 1A' % (g(h), g(h * sc)), r'$%s\times3=%s$ cm\quad 1A' % (g(h), g(h * sc)), '1A')],
    fig=diag(u, h, f)))

# SQ26 物體由 P 移至 Q
f, h, sc, uA, uB = 3, 1, 2, 9, 4.5
vA, hA = cfg(uA, f, h); vB, hB = cfg(uB, f, h)
fg = Fig(-11, 11, -3, 3)
fg.axis(); fg.lens('cvx', 2.6); fg.F(f)
fg.arrow(-uA, h, 'P'); fg.arrow(-uB, h, 'Q')
Q.append(sq(3,
    r'下圖按比例顯示一塊凸透鏡及其焦點 F，每一小格代表 2 cm。一個物體先放在 P，然後移至 Q。',
    r'The figure shows, drawn to scale, a convex lens and its focal points F. Each small square represents 2 cm. An object is first placed at P and then moved to Q.',
    [P(4, 0, r'在圖中用比例尺作圖，分別定出物體在 P 及在 Q 時所成的像。', r'By scale drawing in the figure, locate the images when the object is at P and at Q respectively.',
       r'P：兩條正確光線\quad 1A；像在右方 %s 格、高 %s 格\quad 1A\\Q：兩條正確光線\quad 1A；像在右方 %s 格、高 %s 格\quad 1A' % (g(vA), g(-hA), g(vB), g(-hB)),
       r'P: two correct rays\quad 1A; image %s squares to the right, %s square tall\quad 1A\\Q: two correct rays\quad 1A; image %s squares to the right, %s squares tall\quad 1A' % (g(vA), g(-hA), g(vB), g(-hB)), '1A+1A+1A+1A'),
     P(2, 2, r'描述物體由 P 移至 Q 時，像的位置及大小的變化（以實際數值說明）。', r'Describe, with actual values, how the position and size of the image change as the object moves from P to Q.',
       r'像距由 %s cm 增至 %s cm（像遠離透鏡）\quad 1A\\像高由 %s cm 增至 %s cm\quad 1A' % (g(vA * sc), g(vB * sc), g(-hA * sc), g(-hB * sc)),
       r'The image distance increases from %s cm to %s cm (the image moves away from the lens)\quad 1A\\The image height increases from %s cm to %s cm\quad 1A' % (g(vA * sc), g(vB * sc), g(-hA * sc), g(-hB * sc)), '1A+1A')],
    fig=fg.out()))

# SQ27 遮住透鏡上半部
u, f, h, sc = 9, 6, 1.5, 1.5
v, hi = cfg(u, f, h)
z, e = SC(sc)
Q.append(sq(3,
    r'在光具座上，一塊凸透鏡在屏幕上形成一個發光物體 O 的清晰實像。下圖按比例顯示物體、透鏡及其焦點 F，%s。' % z,
    r'On an optical bench, a convex lens forms a sharp real image of a luminous object O on a screen. The figure shows, drawn to scale, the object, the lens and its focal points F. %s.' % e,
    [pa_draw(f, u), pa_val(u, f, h, sc),
     P(3, 3, r'一名學生用黑紙遮住透鏡的上半部。他認為由於畫圖用的平行光線被擋住，屏幕上的像會消失一半。他的說法正確嗎？解釋你的答案。', r'A student covers the upper half of the lens with black paper. He thinks that, since the parallel ray used in the drawing is blocked, half of the image on the screen will disappear. Is he correct? Explain your answer.',
       r'不正確\quad 1A\\物體每一點射出的光線仍有部分穿過下半部，聚在同一像點，所以仍形成完整的像，位置和大小不變\quad 1A\\但進入透鏡的光較少，像較暗\quad 1A',
       r'No\quad 1A\\Some rays from every point of the object still pass through the lower half and converge at the same image point, so a complete image of the same position and size is formed\quad 1A\\But less light passes through, so the image is dimmer\quad 1A', '1A+1A+1A')],
    fig=diag(u, h, f)))

# SQ28 物體比透鏡高
u, f, h, sc = 12, 3, 4.5, 2
v, hi = cfg(u, f, h)
Q.append(sq(3,
    r'下圖按比例顯示一個物體 O、一塊凸透鏡及其焦點 F，每一小格代表 2 cm。注意代表透鏡的直線比物體短。',
    r'The figure shows, drawn to scale, an object O, a convex lens and its focal points F. Each small square represents 2 cm. Note that the line representing the lens is shorter than the object.',
    [P(1, 2, r'由物體頂端射出、平行於主軸的光線未能射到代表透鏡的直線上。說明在作圖時應怎樣處理。', r'The ray from the top of the object parallel to the principal axis does not reach the line representing the lens. State how this should be handled in the drawing.',
       r'把代表透鏡的直線延長（只作作圖之用），光線照常在延長線上折射\quad 1A', r'Extend the line representing the lens (for construction only) and refract the ray at the extended line as usual\quad 1A', '1A'),
     pa_draw(f, u), pa_val(u, f, h, sc),
     P(1, 2, r'實際上這塊透鏡能否形成物體的完整的像？簡單解釋。', r'Can this lens actually form a complete image of the object? Explain briefly.',
       r'能；物體頂端射出的其他光線仍可穿過透鏡，聚在同一像點\quad 1A', r'Yes; other rays from the top of the object still pass through the lens and meet at the same image point\quad 1A', '1A')],
    fig=diag(u, h, f, hh=3, box=(-14, 8, -6, 6))))

# SQ29 選比例尺：1 cm 不合適
u, f, h, sc = 5, 4, 1, 2
v, hi = cfg(u, f, h)
Q.append(sq(3,
    r'一個高 2 cm 的物體放在焦距為 8 cm 的凸透鏡前 10 cm 處。下圖的方格紙闊 28 格、主軸上下各 6 格，透鏡已畫在圖中。',
    r'An object 2 cm tall is placed 10 cm in front of a convex lens of focal length 8 cm. The graph paper below is 28 squares wide with 6 squares above and 6 below the axis; the lens has been drawn.',
    [P(2, 3, r'已知像距為 40 cm，像高為 8 cm。解釋為何不宜以每一小格代表 1 cm 作圖。', r'The image distance is 40 cm and the image height is 8 cm. Explain why a scale of 1 cm per square is not suitable.',
       r'物體至像共 50 cm，需 50 格，超出 28 格\quad 1A\\像高 8 cm 需 8 格，亦超出主軸下方的 6 格\quad 1A', r'Object to image is 50 cm, needing 50 squares, more than 28\quad 1A\\The image (8 cm) needs 8 squares, more than the 6 squares below the axis\quad 1A', '1A+1A'),
     P(2, 0, r'改用每一小格代表 2 cm，在方格紙上畫出物體、焦點及兩條光線，以定出像。', r'Using 2 cm per square, draw on the graph paper the object, the focal points and two rays to locate the image.',
       r'物體在左方 5 格、高 1 格，焦點在 4 格處\quad 1A\\兩條正確光線及實像\quad 1A', r'Object 5 squares to the left, 1 square tall; focal points at 4 squares\quad 1A\\Two correct rays and the real image\quad 1A', '1A+1A'),
     P(2, 2, r'由作圖驗證像距及像高。', r'Verify the image distance and image height from your drawing.',
       r'像距 $=%s\times2=%s$ cm\quad 1A\\像高 $=%s\times2=%s$ cm\quad 1A' % (g(v), g(v * sc), g(-hi), g(-hi * sc)),
       r'Image distance $=%s\times2=%s$ cm\quad 1A\\Image height $=%s\times2=%s$ cm\quad 1A' % (g(v), g(v * sc), g(-hi), g(-hi * sc)), '1A+1A')],
    fig=blank(-6, 22, -6, 6)))
assert g(v * sc) == '40' and g(-hi * sc) == '8'

# SQ30 同焦距的凸透鏡與凹透鏡
u, F_, h, sc = 4, 12, 2, 1
vc, hc = cfg(u, F_, h); vv, hv = cfg(u, -F_, h)
Q.append(sq(3,
    r'一個高 2 cm 的物體 O 放在透鏡前 4 cm 處。透鏡可以是焦距為 12 cm 的凸透鏡，或焦距為 12 cm 的凹透鏡。下圖按比例顯示兩種情況，每一小格代表 1 cm。',
    r'An object O, 2 cm tall, is placed 4 cm in front of a lens. The lens may be a convex lens of focal length 12 cm or a concave lens of focal length 12 cm. The figures show the two cases drawn to scale. Each small square represents 1 cm.',
    [P(3, 1, r'在圖 (i) 中用比例尺作圖，求凸透鏡所成的像的像距及像高。', r'In figure (i), find by scale drawing the image distance and image height of the image formed by the convex lens.',
       r'兩條正確光線及虛像\quad 1A\\像距 $=%s$ cm（與物體同一邊）\quad 1A\\像高 $=%s$ cm\quad 1A' % (g(-vc), g(hc)), r'Two correct rays and the virtual image\quad 1A\\Image distance $=%s$ cm (same side as the object)\quad 1A\\Image height $=%s$ cm\quad 1A' % (g(-vc), g(hc)), '1A+1A+1A',
       fig=diag(u, h, F_, box=(-13, 14, -2, 5)), cap_zh='圖 (i)', cap_en='Figure (i)'),
     P(3, 1, r'在圖 (ii) 中用比例尺作圖，求凹透鏡所成的像的像距及像高。', r'In figure (ii), find by scale drawing the image distance and image height of the image formed by the concave lens.',
       r'兩條正確光線及虛像\quad 1A\\像距 $=%s$ cm（與物體同一邊）\quad 1A\\像高 $=%s$ cm\quad 1A' % (g(-vv), g(hv)), r'Two correct rays and the virtual image\quad 1A\\Image distance $=%s$ cm (same side as the object)\quad 1A\\Image height $=%s$ cm\quad 1A' % (g(-vv), g(hv)), '1A+1A+1A',
       fig=diag(u, h, -F_, box=(-13, 14, -2, 5)), cap_zh='圖 (ii)', cap_en='Figure (ii)'),
     P(1, 2, r'哪一塊透鏡可用作放大鏡？以 (a)、(b) 的結果說明。', r'Which lens can be used as a magnifying glass? Explain with the results of (a) and (b).',
       r'凸透鏡；它的像高 %s cm 大於物高 2 cm，而凹透鏡的像（%s cm）較物體小\quad 1A' % (g(hc), g(hv)), r'The convex lens; its image (%s cm) is taller than the object (2 cm), while the concave lens gives a smaller image (%s cm)\quad 1A' % (g(hc), g(hv)), '1A')]))


# =====================================================================
# S 短計算（20 題）
# =====================================================================
# ---------- 易 ----------
Q.append(s(1, 2, 2,
    r'在一幅比例尺光線圖中，每一小格代表 2.5 cm。圖中像與透鏡相距 7 格，像高 3 格。求實際的像距及像高。',
    r'In a scale ray diagram, each small square represents 2.5 cm. On the diagram, the image is 7 squares from the lens and 3 squares tall. Find the actual image distance and image height.',
    r'像距 $=7\times2.5=17.5$ cm\quad 1A\\像高 $=3\times2.5=7.5$ cm\quad 1A',
    r'Image distance $=7\times2.5=17.5$ cm\quad 1A\\Image height $=3\times2.5=7.5$ cm\quad 1A'))

Q.append(s(1, 3, 3,
    r'一個高 9 cm 的物體放在焦距為 12 cm 的凸透鏡前 36 cm 處。若比例尺光線圖以每一小格代表 3 cm，物距、焦距及物高在圖中分別是多少格？',
    r'An object 9 cm tall is placed 36 cm in front of a convex lens of focal length 12 cm. If each small square of a scale ray diagram represents 3 cm, how many squares are the object distance, the focal length and the object height on the diagram?',
    r'物距 $=\dfrac{36}{3}=12$ 格\quad 1A\\焦距 $=\dfrac{12}{3}=4$ 格\quad 1A\\物高 $=\dfrac{9}{3}=3$ 格\quad 1A',
    r'Object distance $=\dfrac{36}{3}=12$ squares\quad 1A\\Focal length $=\dfrac{12}{3}=4$ squares\quad 1A\\Object height $=\dfrac{9}{3}=3$ squares\quad 1A'))

Q.append(s(1, 2, 2,
    r'一名學生的比例尺光線圖以圖上 1 cm 代表實際 5 cm。他在圖上量得像距為 4.4 cm，像高為 1.6 cm。求實際的像距及像高。',
    r'In a student’s scale ray diagram, 1 cm on the paper represents 5 cm in reality. He measures on the diagram an image distance of 4.4 cm and an image height of 1.6 cm. Find the actual image distance and image height.',
    r'像距 $=4.4\times5=22$ cm\quad 1A\\像高 $=1.6\times5=8$ cm\quad 1A',
    r'Image distance $=4.4\times5=22$ cm\quad 1A\\Image height $=1.6\times5=8$ cm\quad 1A'))

u, f, h, sc = 6, 3, 2, 1.5
v, hi = cfg(u, f, h)
z, e = SC(sc)
Q.append(s(1, 2, 2,
    r'下圖按比例顯示一個物體 O 經凸透鏡所成的像 I，F 為焦點，%s。求實際的像距及像高。' % z,
    r'The figure shows, drawn to scale, the image I of an object O formed by a convex lens. F is a focal point. %s. Find the actual image distance and image height.' % e,
    r'像距 $=%s\times%s=%s$ cm\quad 1A\\像高 $=%s\times%s=%s$ cm\quad 1A' % (g(v), g(sc), g(v * sc), g(-hi), g(sc), g(-hi * sc)),
    r'Image distance $=%s\times%s=%s$ cm\quad 1A\\Image height $=%s\times%s=%s$ cm\quad 1A' % (g(v), g(sc), g(v * sc), g(-hi), g(sc), g(-hi * sc)),
    fig=diag(u, h, f, image=True, rays=True)))

Q.append(s(1, 2, 2,
    r'在一幅比例尺光線圖中，物體高 2.5 格，像高 7.5 格；每一小格代表 2 cm。求像的放大率及像的實際高度。',
    r'In a scale ray diagram, the object is 2.5 squares tall and the image is 7.5 squares tall; each small square represents 2 cm. Find the magnification and the actual height of the image.',
    r'放大率 $=\dfrac{7.5}{2.5}=3$\quad 1A\\像高 $=7.5\times2=15$ cm\quad 1A',
    r'Magnification $=\dfrac{7.5}{2.5}=3$\quad 1A\\Image height $=7.5\times2=15$ cm\quad 1A'))

fF, sc = 7, 2
Q.append(s(1, 2, 2,
    r'下圖按比例顯示兩條平行於主軸的光線經一塊凸透鏡折射，每一小格代表 2 cm。求透鏡的焦距。',
    r'The figure shows, drawn to scale, two rays parallel to the principal axis refracted by a convex lens. Each small square represents 2 cm. Find the focal length of the lens.',
    r'折射光線在離透鏡 7 格處穿過主軸（焦點）\quad 1A\\$f=7\times2=14$ cm\quad 1A',
    r'The refracted rays cross the axis (focus) 7 squares from the lens\quad 1A\\$f=7\times2=14$ cm\quad 1A',
    fig=parfig(fF, [2, -2], 'cvx', (-5, 10, -3, 3))))

# ---------- 中 ----------
Q.append(s(2, 2, 3,
    r'一個物體放在焦距為 20 cm 的凸透鏡前 50 cm 處，像在透鏡另一邊約 33 cm 處。一張方格紙闊 25 格。可選的比例尺為每一小格代表 2 cm、4 cm、5 cm 或 10 cm。哪一個比例尺最合適？解釋你的答案。',
    r'An object is placed 50 cm in front of a convex lens of focal length 20 cm, and the image is about 33 cm on the other side. A sheet of graph paper is 25 squares wide. The possible scales are 2 cm, 4 cm, 5 cm or 10 cm per small square. Which scale is the most suitable? Explain your answer.',
    r'物至像約 $50+33=83$ cm；每格 2 cm 需約 42 格，太闊；每格 4 cm 需約 21 格，可容納\quad 1M\\所以選每一小格代表 4 cm（5 cm 及 10 cm 的圖形較小，誤差較大）\quad 1A',
    r'Object to image is about $50+33=83$ cm; 2 cm per square needs about 42 squares, too wide; 4 cm per square needs about 21 squares, which fits\quad 1M\\So choose 4 cm per square (5 cm and 10 cm give smaller diagrams with larger errors)\quad 1A'))

u, f, h, sc = 4, -12, 2, 2
v, hi = cfg(u, f, h)
z, e = SC(sc)
Q.append(s(2, 2, 2,
    r'下圖按比例顯示一個物體 O 經凹透鏡所成的像 I，F 為焦點，%s。求實際的像距及像高。' % z,
    r'The figure shows, drawn to scale, the image I of an object O formed by a concave lens. F is a focal point. %s. Find the actual image distance and image height.' % e,
    r'像距 $=%s\times%s=%s$ cm（與物體同一邊）\quad 1A\\像高 $=%s\times%s=%s$ cm\quad 1A' % (g(-v), g(sc), g(-v * sc), g(hi), g(sc), g(hi * sc)),
    r'Image distance $=%s\times%s=%s$ cm (same side as the object)\quad 1A\\Image height $=%s\times%s=%s$ cm\quad 1A' % (g(-v), g(sc), g(-v * sc), g(hi), g(sc), g(hi * sc)),
    fig=diag(u, h, f, image=True, rays=True)))

Q.append(s(2, 3, 3,
    r'一幅放大鏡的比例尺光線圖以每一小格代表 4 cm。圖中物體高 1.5 格，虛像在透鏡左方 6 格，高 4.5 格。求實際像距、像的實際高度及放大率。',
    r'A scale ray diagram of a magnifying glass uses 4 cm per small square. On the diagram the object is 1.5 squares tall, and the virtual image is 6 squares to the left of the lens and 4.5 squares tall. Find the actual image distance, the actual image height and the magnification.',
    r'像距 $=6\times4=24$ cm（與物體同一邊）\quad 1A\\像高 $=4.5\times4=18$ cm\quad 1A\\放大率 $=\dfrac{4.5}{1.5}=3$\quad 1A',
    r'Image distance $=6\times4=24$ cm (same side as the object)\quad 1A\\Image height $=4.5\times4=18$ cm\quad 1A\\Magnification $=\dfrac{4.5}{1.5}=3$\quad 1A'))

u, f, h, sc = 6, 4, 1, 1
v, hi = cfg(u, f, h)
Q.append(s(2, 2, 2,
    r'投影機的鏡頭可視為一塊凸透鏡。下圖按比例顯示幻燈片 O 經鏡頭在屏幕上所成的像 I，F 為焦點，每一小格代表 1 cm。求幻燈片與屏幕之間的距離及像的放大率。',
    r'The lens of a projector can be regarded as a convex lens. The figure shows, drawn to scale, the image I of the slide O formed on the screen by the lens. F is a focal point. Each small square represents 1 cm. Find the distance between the slide and the screen, and the magnification of the image.',
    r'距離 $=(%s+%s)\times1=%s$ cm\quad 1A\\放大率 $=\dfrac{%s}{%s}=%s$\quad 1A' % (g(u), g(v), g(u + v), g(-hi), g(h), g(-hi / h)),
    r'Distance $=(%s+%s)\times1=%s$ cm\quad 1A\\Magnification $=\dfrac{%s}{%s}=%s$\quad 1A' % (g(u), g(v), g(u + v), g(-hi), g(h), g(-hi / h)),
    fig=diag(u, h, f, image=True, rays=True)))

Q.append(s(2, 3, 3,
    r'在一幅比例尺光線圖中，凸透鏡的焦點畫在離透鏡 5 格處，物體畫在離透鏡 15 格處。已知透鏡的實際焦距是 12.5 cm。作圖得出像在透鏡另一邊 7.5 格處。求所用的比例尺、實際物距及實際像距。',
    r'In a scale ray diagram, the focal points of a convex lens are drawn 5 squares from the lens and the object is drawn 15 squares from the lens. The actual focal length of the lens is 12.5 cm. The drawing shows that the image is 7.5 squares on the other side of the lens. Find the scale used, the actual object distance and the actual image distance.',
    r'每一小格代表 $\dfrac{12.5}{5}=2.5$ cm\quad 1A\\物距 $=15\times2.5=37.5$ cm\quad 1A\\像距 $=7.5\times2.5=18.75\approx18.8$ cm\quad 1A',
    r'Each square represents $\dfrac{12.5}{5}=2.5$ cm\quad 1A\\Object distance $=15\times2.5=37.5$ cm\quad 1A\\Image distance $=7.5\times2.5=18.75\approx18.8$ cm\quad 1A'))
assert cfg(15, 5, 1)[0] == 7.5

Q.append(s(2, 2, 3,
    r'一張方格紙在主軸上方有 6 格、下方有 6 格。一個高 18 cm 的物體所成的倒立實像高 12 cm。若要把物體和像都畫在方格紙內，每一小格最少要代表多少 cm？',
    r'A sheet of graph paper has 6 squares above and 6 squares below the principal axis. An object 18 cm tall forms an inverted real image 12 cm tall. If both the object and the image must fit on the paper, at least how many cm must each small square represent?',
    r'物體在主軸上方：$\dfrac{18}{6}=3$ cm；像在主軸下方：$\dfrac{12}{6}=2$ cm\quad 1M\\每一小格最少代表 3 cm\quad 1A',
    r'Object above the axis: $\dfrac{18}{6}=3$ cm; image below the axis: $\dfrac{12}{6}=2$ cm\quad 1M\\Each square must represent at least 3 cm\quad 1A'))

u, f, h, sc = 2, 3, 1, 0.5
v, hi = cfg(u, f, h)
z, e = SC(sc)
Q.append(s(2, 2, 2,
    r'下圖按比例顯示放大鏡所成的像 I，O 為物體，F 為焦點，%s。求實際像距及像的實際高度。' % z,
    r'The figure shows, drawn to scale, the image I formed by a magnifying glass. O is the object and F is a focal point. %s. Find the actual image distance and the actual height of the image.' % e,
    r'像距 $=%s\times%s=%s$ cm（與物體同一邊）\quad 1A\\像高 $=%s\times%s=%s$ cm\quad 1A' % (g(-v), g(sc), g(-v * sc), g(hi), g(sc), g(hi * sc)),
    r'Image distance $=%s\times%s=%s$ cm (same side as the object)\quad 1A\\Image height $=%s\times%s=%s$ cm\quad 1A' % (g(-v), g(sc), g(-v * sc), g(hi), g(sc), g(hi * sc)),
    fig=diag(u, h, f, image=True, rays=True, box=(-8, 6, -2, 4))))

Q.append(s(2, 2, 2,
    r'甲以每一小格代表 2 cm 畫一幅比例尺光線圖，量得像與透鏡相距 9 格。乙以每一小格代表 3 cm 畫同一情況。在乙的圖中，像與透鏡相距多少格？',
    r'Student A draws a scale ray diagram with 2 cm per small square and finds the image 9 squares from the lens. Student B draws the same situation with 3 cm per small square. How many squares from the lens is the image in B’s diagram?',
    r'實際像距 $=9\times2=18$ cm\quad 1M\\乙的圖：$\dfrac{18}{3}=6$ 格\quad 1A',
    r'Actual image distance $=9\times2=18$ cm\quad 1M\\In B’s diagram: $\dfrac{18}{3}=6$ squares\quad 1A'))

fF, sc = 3, 4
Q.append(s(2, 2, 2,
    r'下圖按比例顯示兩條平行於主軸的光線經一塊凹透鏡折射，虛線為折射光線的反向延長線，每一小格代表 4 cm。求透鏡的焦距。',
    r'The figure shows, drawn to scale, two rays parallel to the principal axis refracted by a concave lens. The dashed lines are the backward extensions of the refracted rays. Each small square represents 4 cm. Find the focal length of the lens.',
    r'反向延長線在透鏡左方 3 格處相交（焦點）\quad 1A\\$f=3\times4=12$ cm\quad 1A',
    r'The backward extensions meet 3 squares to the left of the lens (focus)\quad 1A\\$f=3\times4=12$ cm\quad 1A',
    fig=parfig(fF, [1.5, -1.5], 'ccv', (-5, 6, -3, 3))))

u, f, h, sc = 6, 2, 2, 5
v, hi = cfg(u, f, h)
z, e = SC(sc)
Q.append(s(2, 2, 2,
    r'下圖按比例顯示一個物體 O 經凸透鏡所成的像 I，F 為焦點，%s。求物體與像之間的實際距離及像的實際高度。' % z,
    r'The figure shows, drawn to scale, the image I of an object O formed by a convex lens. F is a focal point. %s. Find the actual distance between the object and the image, and the actual height of the image.' % e,
    r'距離 $=(%s+%s)\times%s=%s$ cm\quad 1A\\像高 $=%s\times%s=%s$ cm\quad 1A' % (g(u), g(v), g(sc), g((u + v) * sc), g(-hi), g(sc), g(-hi * sc)),
    r'Distance $=(%s+%s)\times%s=%s$ cm\quad 1A\\Image height $=%s\times%s=%s$ cm\quad 1A' % (g(u), g(v), g(sc), g((u + v) * sc), g(-hi), g(sc), g(-hi * sc)),
    fig=diag(u, h, f, image=True, rays=True)))

# ---------- 難 ----------
f, h, sc, uA, uB = 4, 2, 2.5, 12, 8
vA, hA = cfg(uA, f, h); vB, hB = cfg(uB, f, h)
fg = Fig(-14, 11, -3, 3)
fg.axis(); fg.lens('cvx'); fg.F(f)
fg.arrow(-uA, h, 'A'); fg.arrow(-uB, h, 'B')
Q.append(s(3, 3, 3,
    r'下圖按比例顯示一塊凸透鏡及其焦點 F，每一小格代表 2.5 cm。一個物體由 A 移至 B。用比例尺作圖，求像移動的實際距離，並說明像移動的方向。',
    r'The figure shows, drawn to scale, a convex lens and its focal points F. Each small square represents 2.5 cm. An object is moved from A to B. By scale drawing, find the actual distance moved by the image and state the direction of its movement.',
    r'作圖：物體在 A 時，像在右方 %s 格；在 B 時，像在右方 %s 格\quad 1A\\像移動 $(%s-%s)\times2.5=%s$ cm\quad 1A\\像遠離透鏡移動\quad 1A' % (g(vA), g(vB), g(vB), g(vA), g((vB - vA) * sc)),
    r'Drawing: with the object at A, the image is %s squares to the right; at B, %s squares to the right\quad 1A\\The image moves $(%s-%s)\times2.5=%s$ cm\quad 1A\\It moves away from the lens\quad 1A' % (g(vA), g(vB), g(vB), g(vA), g((vB - vA) * sc)),
    fig=fg.out()))

Q.append(s(3, 3, 4,
    r'一個高 3 cm 的物體放在焦距為 15 cm 的凸透鏡前 20 cm 處，所成的實像在透鏡另一邊 60 cm 處，高 9 cm。一張方格紙闊 24 格，主軸上下各 5 格。若每一小格代表整數 cm，並要令圖在方格紙內盡量大，求最合適的比例尺。',
    r'An object 3 cm tall is placed 20 cm in front of a convex lens of focal length 15 cm. The real image is 60 cm on the other side of the lens and 9 cm tall. A sheet of graph paper is 24 squares wide with 5 squares above and 5 below the axis. If each small square represents a whole number of cm and the diagram is to be as large as the paper allows, find the most suitable scale.',
    r'闊度：物至像共 $20+60=80$ cm，$\dfrac{80}{24}\approx3.33$ cm，每格最少代表約 3.33 cm\quad 1M\\高度：$\dfrac{9}{5}=1.8$ cm，限制較寬\quad 1M\\可容納而令圖最大的整數比例尺：每一小格代表 4 cm（物至像 20 格，像高 2.25 格）\quad 1A',
    r'Width: object to image is $20+60=80$ cm, $\dfrac{80}{24}\approx3.33$ cm, so each square must represent at least about 3.33 cm\quad 1M\\Height: $\dfrac{9}{5}=1.8$ cm, a weaker limit\quad 1M\\The whole-number scale that fits and gives the largest diagram: 4 cm per square (object to image 20 squares, image 2.25 squares tall)\quad 1A'))

Q.append(s(3, 3, 4,
    r'在一幅凸透鏡的比例尺光線圖中，比例尺沒有寫出。圖中物體離透鏡 4 格，實像離透鏡 12 格，像高 6 格。已知像的實際高度是 18 cm。求物體的實際高度及實際像距。',
    r'In a scale ray diagram of a convex lens, the scale is not stated. On the diagram, the object is 4 squares from the lens, the real image is 12 squares from the lens and the image is 6 squares tall. The actual height of the image is 18 cm. Find the actual height of the object and the actual image distance.',
    r'放大率 $=\dfrac{12}{4}=3$，物高 $=\dfrac{18}{3}=6$ cm\quad 1A\\比例尺：$\dfrac{18}{6}=3$ cm 每格\quad 1M\\像距 $=12\times3=36$ cm\quad 1A',
    r'Magnification $=\dfrac{12}{4}=3$, object height $=\dfrac{18}{3}=6$ cm\quad 1A\\Scale: $\dfrac{18}{6}=3$ cm per square\quad 1M\\Image distance $=12\times3=36$ cm\quad 1A'))

u, f, h, sc = 3, 4, 1, 0.5
v, hi = cfg(u, f, h)
z, e = SC(sc)
Q.append(s(3, 3, 3,
    r'一名鐘錶匠用放大鏡觀看一個小齒輪 O。下圖按比例顯示齒輪、放大鏡及其焦點 F，%s。用比例尺作圖，求像的放大率及像的實際高度。' % z,
    r'A watchmaker looks at a small gear O through a magnifying glass. The figure shows, drawn to scale, the gear, the magnifying glass and its focal points F. %s. By scale drawing, find the magnification and the actual height of the image.' % e,
    r'作圖：兩條光線的反向延長線交於透鏡左方 %s 格、主軸上方 %s 格\quad 1A\\放大率 $=\dfrac{%s}{%s}=%s$\quad 1A\\像高 $=%s\times%s=%s$ cm\quad 1A' % (g(-v), g(hi), g(hi), g(h), g(hi / h), g(hi), g(sc), g(hi * sc)),
    r'Drawing: the backward extensions meet %s squares left of the lens and %s squares above the axis\quad 1A\\Magnification $=\dfrac{%s}{%s}=%s$\quad 1A\\Image height $=%s\times%s=%s$ cm\quad 1A' % (g(-v), g(hi), g(hi), g(h), g(hi / h), g(hi), g(sc), g(hi * sc)),
    fig=diag(u, h, f, box=(-14, 7, -2, 6))))


# ---------------- 自我檢查 ----------------
def _selfcheck():
    for opts, cor, let in CHECK:
        assert opts['ABCD'.index(let)] == cor, (opts, cor, let)
        assert len(set(opts)) == 4, opts
    kinds = {}
    for q in Q:
        kinds[q['kind']] = kinds.get(q['kind'], 0) + 1
        if q['kind'] == 'MC':
            for k in ('opts', 'opts_zh', 'opts_en'):
                if k in q:
                    assert len(set(q[k])) == 4, q[k]
        if q['kind'] == 'SQ':
            tot = sum(p['marks'] for p in q['parts'])
            assert 2 <= tot <= 8 and 2 <= len(q['parts']) <= 4, (tot, q['zh'][:30])
        if q['kind'] == 'S':
            assert 2 <= q['marks'] <= 3
        for k in ('zh', 'en', 'why_zh', 'why_en', 'ans_zh', 'ans_en'):
            assert '<br' not in q.get(k, '')
            assert '上題' not in q.get(k, '')
    assert kinds == {'MC': 50, 'SQ': 30, 'S': 20}, kinds
    from collections import Counter
    dd = Counter(q['diff'] for q in Q)
    assert 27 <= dd[1] <= 33 and 47 <= dd[2] <= 53 and 17 <= dd[3] <= 23, dd
    for kd in ('MC', 'SQ', 'S'):
        c = Counter(q['diff'] for q in Q if q['kind'] == kd)
    ans = Counter(q['answer'] for q in Q if q['kind'] == 'MC')
    assert min(ans.values()) >= 11, ans
    return dd, ans


_DIST = _selfcheck()
if __name__ == '__main__':
    print(_DIST)
