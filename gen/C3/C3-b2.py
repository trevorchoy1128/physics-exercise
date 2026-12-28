# C3 新題 批次 C3-b2：成像特點（image）＋凸透鏡特殊光線（rays）
# focus：以不同物距的成像特點及放大率為主。
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import math
from decimal import Decimal, ROUND_HALF_UP

TOPICS = {
    'image': {'zh': '成像特點', 'en': 'Image formation by lenses'},
    'rays': {'zh': '凸透鏡特殊光線', 'en': 'Special rays for convex lenses'},
}
T = 'image'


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
    """整數或簡單小數：去掉多餘的 0（只用於本身已是準確值的數）。"""
    s = ('%.6f' % x).rstrip('0').rstrip('.')
    return s


def vimg(u, f):
    """凸透鏡（f>0）或凹透鏡（f<0）：實正虛負，回傳像距 v。"""
    return u * f / (u - f)


# ---------------- 圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round]'
END = r'\end{tikzpicture}'
AR = r'-{Stealth[length=2.4mm]}'


class Fig:
    def __init__(self):
        self.s = [PIC]

    def add(self, t):
        self.s.append(t)
        return self

    def grid(self, x1, x2, y1, y2, st=0.5):
        return self.add(r'\draw[gray!45,line width=0.3pt,step=%.3f] (%.3f,%.3f) grid (%.3f,%.3f);' % (st, x1, y1, x2, y2))

    def axis(self, x1, x2, lab=False):
        self.add(r'\draw (%.3f,0) -- (%.3f,0);' % (x1, x2))
        return self

    def lens(self, x=0, h=1.6, kind='convex', lab=None):
        if kind == 'convex':
            self.add(r'\draw[thick,{Stealth[length=2.6mm]}-{Stealth[length=2.6mm]}] (%.3f,%.3f) -- (%.3f,%.3f);' % (x, -h, x, h))
        else:
            self.add(r'\draw[thick,{Stealth[length=2.6mm,reversed]}-{Stealth[length=2.6mm,reversed]}] (%.3f,%.3f) -- (%.3f,%.3f);' % (x, -h, x, h))
        if lab:
            self.add(r'\node[above] at (%.3f,%.3f) {%s};' % (x, h, lab))
        return self

    def tick(self, x, lab, pos='below', y=0):
        self.add(r'\draw (%.3f,%.3f) -- (%.3f,%.3f);' % (x, y - 0.08, x, y + 0.08))
        if lab:
            self.add(r'\node[%s,inner sep=2pt] at (%.3f,%.3f) {%s};' % (pos, x, y - 0.08 if pos.startswith('below') else y + 0.08, lab))
        return self

    def dot(self, x, y, lab=None, pos='above'):
        self.add(r'\fill (%.3f,%.3f) circle (1.5pt);' % (x, y))
        if lab:
            self.add(r'\node[%s,inner sep=2pt] at (%.3f,%.3f) {%s};' % (pos, x, y, lab))
        return self

    def foci(self, f, two=True, lab2='2F', x0=0, rpos='below', lpos='below'):
        for sgn in (-1, 1):
            self.tick(x0 + sgn * f, 'F', rpos if sgn > 0 else lpos)
            if two:
                self.tick(x0 + sgn * 2 * f, lab2)
        return self

    def obj(self, x, h, lab=None, dashed=False, pos=None):
        st = 'very thick,dashed' if dashed else 'very thick'
        self.add(r'\draw[%s,-{Stealth[length=2.4mm]}] (%.3f,0) -- (%.3f,%.3f);' % (st, x, x, h))
        if lab:
            p = pos or ('above' if h > 0 else 'below')
            self.add(r'\node[%s,inner sep=2pt] at (%.3f,%.3f) {%s};' % (p, x, h, lab))
        return self

    def ray(self, x1, y1, x2, y2, opt='thick', at=0.5):
        mx, my = x1 + (x2 - x1) * at, y1 + (y2 - y1) * at
        self.add(r'\draw[%s,-{Stealth[length=2.4mm]}] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, x1, y1, mx, my))
        self.add(r'\draw[%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, mx, my, x2, y2))
        return self

    def line(self, x1, y1, x2, y2, opt='thick,dashed'):
        return self.add(r'\draw[%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, x1, y1, x2, y2))

    def node(self, x, y, t, pos='', opt=''):
        o = ','.join(a for a in (pos, opt) if a)
        return self.add(r'\node[%s] at (%.3f,%.3f) {%s};' % (o, x, y, t))

    def dimh(self, x1, x2, y, lab, pos='below'):
        self.add(r'\draw[{Stealth[length=1.8mm]}-{Stealth[length=1.8mm]}] (%.3f,%.3f) -- (%.3f,%.3f) node[midway,%s,inner sep=2pt] {%s};' % (x1, y, x2, y, pos, lab))
        self.add(r'\draw[gray] (%.3f,%.3f) -- (%.3f,%.3f) (%.3f,%.3f) -- (%.3f,%.3f);' % (x1, y - 0.15, x1, y + 0.15, x2, y - 0.15, x2, y + 0.15))
        return self

    def out(self):
        return ''.join(self.s) + END


def table(rows, cw=2.2, hw=2.4, rh=0.62):
    """rows: [(標題, [值...]), ...] 畫成表格。"""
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


# ---------------- 題目 helper ----------------
def mc(diff, zh, en, correct, wrong, letter, why_zh, why_en, **kw):
    pos = 'ABCD'.index(letter)
    opts = list(wrong)
    opts.insert(pos, correct)
    assert len(opts) == 4
    d = {'kind': 'MC', 'diff': diff, 'topic': T, 'zh': zh, 'en': en, 'answer': letter,
         'why_zh': why_zh, 'why_en': why_en}
    if any(isinstance(o, tuple) for o in opts):
        d['opts_zh'] = [o[0] if isinstance(o, tuple) else o for o in opts]
        d['opts_en'] = [o[1] if isinstance(o, tuple) else o for o in opts]
        d['_chk'] = correct[0] if isinstance(correct, tuple) else correct
        d['_chk_en'] = correct[1] if isinstance(correct, tuple) else correct
    else:
        d['opts'] = opts
        d['_chk'] = correct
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


# 常用性質字串
NAT = {
    'rid': ('實像、倒立、縮小', 'real, inverted, diminished'),
    'ris': ('實像、倒立、與物體同樣大小', 'real, inverted, same size'),
    'rim': ('實像、倒立、放大', 'real, inverted, magnified'),
    'vum': ('虛像、正立、放大', 'virtual, upright, magnified'),
    'vud': ('虛像、正立、縮小', 'virtual, upright, diminished'),
    'rum': ('實像、正立、放大', 'real, upright, magnified'),
    'vim': ('虛像、倒立、放大', 'virtual, inverted, magnified'),
    'none': ('不會形成像（像在無限遠處）', 'no image is formed (the image is at infinity)'),
}

Q = []

# ---------------- 光線圖 ----------------
def raydiag(f, u, h, k=1.0, xl=None, xr=None, gridst=None, ylo=None, yhi=None, rays=('par', 'cen'),
            image=True, foci=True, two=False, objlab=None, imglab=None, lensh=None, extra=None):
    """凸透鏡光線圖（實物在左）。長度以 cm 計，k = 每 cm 的圖單位。"""
    v = vimg(u, f)
    hi = -h * v / u
    X = lambda x: x * k
    xl = -u * k - 0.8 if xl is None else xl
    if xr is None:
        xr = (v * k + 1.0) if v > 0 else (f * k * 2.2)
    top = max(h, abs(hi) if v < 0 else h) * k
    lh = lensh if lensh is not None else max(top + 0.4, 1.3)
    D = Fig()
    if gridst:
        lo = ylo if ylo is not None else -(abs(hi) * k + 0.6 if v > 0 else 1.0)
        hi_ = yhi if yhi is not None else (max(h * k, (abs(hi) * k if v < 0 else 0)) + 0.6)
        D.grid(xl, xr, lo, hi_, gridst)
    D.axis(xl, xr)
    D.lens(0, lh)
    if foci:
        D.foci(f * k, two=two)
    D.obj(X(-u), h * k, objlab)
    yo = h * k
    if v > 0:
        xe = xr - 0.1
        if 'par' in rays:
            D.ray(X(-u), yo, 0, yo)
            sl = -yo / (f * k)
            D.ray(0, yo, xe, yo + sl * xe, at=0.4)
        if 'cen' in rays:
            sl = -yo / (u * k)
            D.ray(X(-u), yo, xe, yo + sl * (xe + X(u)), at=0.3)
        if 'foc' in rays:
            # 經左方 F
            sl = (0 - yo) / (X(-f) - X(-u))
            yl = yo + sl * (0 - X(-u))
            D.ray(X(-u), yo, 0, yl)
            D.ray(0, yl, xe, yl, at=0.4)
        if image:
            D.obj(X(v), hi * k, imglab)
    else:
        xe = xr - 0.1
        if 'par' in rays:
            D.ray(X(-u), yo, 0, yo)
            sl = -yo / (f * k)
            D.ray(0, yo, xe, yo + sl * xe, at=0.5)
            D.line(0, yo, X(v), hi * k)
        if 'cen' in rays:
            sl = -yo / (u * k)
            D.ray(X(-u), yo, xe, yo + sl * (xe + X(u)), at=0.25)
            D.line(X(-u), yo, X(v), hi * k)
        if image:
            D.obj(X(v), hi * k, imglab, dashed=True)
    if extra:
        D.add(extra)
    return D.out()


def ptsfig(f, pts, k=1.0, lensh=1.3, two=True, xl=None, xr=None, extra=''):
    """主軸上標示若干點（pts: [(x_cm, 標籤)]）。"""
    xs = [x for x, _ in pts]
    xl = min(min(xs) * k, -2.2 * f * k) - 0.6 if xl is None else xl
    xr = max(max(xs) * k, 2.2 * f * k) + 0.6 if xr is None else xr
    D = Fig().axis(xl, xr).lens(0, lensh)
    D.foci(f * k, two=two)
    for x, lab in pts:
        D.dot(x * k, 0, lab, 'above')
    D.add(extra)
    return D.out()

# ---------------- 裝置圖 ----------------
from figlib import bulb

LB = {
    'zh': {'obj': '物體', 'lens': '凸透鏡', 'screen': '屏幕', 'candle': '蠟燭', 'img': '像', 'sensor': '感光器',
           'cam': '相機', 'slide': '幻燈片（從觀眾方向看）', 'lamp': '燈泡', 'card': '有箭咀形孔的卡紙', 'nts': '（不按比例）',
           'rule': '米尺', 'eye': '眼睛'},
    'en': {'obj': 'object', 'lens': 'convex lens', 'screen': 'screen', 'candle': 'candle', 'img': 'image', 'sensor': 'sensor',
           'cam': 'camera', 'slide': 'slide (viewed from the audience side)', 'lamp': 'bulb', 'card': 'card with an arrow-shaped hole', 'nts': '(not to scale)',
           'rule': 'metre rule', 'eye': 'eye'},
}


def candle(x, h=0.9):
    return (r'\draw[thick] (%.3f,0) rectangle (%.3f,%.3f);' % (x - 0.13, x + 0.13, h) +
            r'\draw (%.3f,%.3f) -- (%.3f,%.3f);' % (x, h, x, h + 0.12) +
            r'\draw[fill=gray!35] (%.3f,%.3f) .. controls (%.3f,%.3f) and (%.3f,%.3f) .. (%.3f,%.3f) .. controls (%.3f,%.3f) and (%.3f,%.3f) .. (%.3f,%.3f);' % (
                x, h + 0.1, x - 0.16, h + 0.25, x - 0.05, h + 0.45, x, h + 0.55, x + 0.05, h + 0.45, x + 0.16, h + 0.25, x, h + 0.1))


def bench(L, dist=None, obj='arrow', xo=-3.2, xs=3.6, screen=True, img=None, total=None, nts=True):
    """光具座：物體在 xo、透鏡在 0、屏幕在 xs。dist=(u標籤, v標籤)；img=像高（倒立箭咀，畫在屏幕前）。"""
    t = LB[L]
    D = Fig().axis(xo - 0.6, xs + 0.6 if screen else 1.2)
    D.lens(0, 1.3)
    D.node(0, 1.3, t['lens'], 'above')
    if obj == 'candle':
        D.add(candle(xo))
        D.node(xo, 1.55, t['candle'], 'above')
    else:
        D.obj(xo, 0.9)
        D.node(xo, 0.9, t['obj'], 'above')
    if screen:
        D.add(r'\draw[line width=2pt] (%.3f,-1.3) -- (%.3f,1.3);' % (xs, xs))
        D.node(xs, 1.3, t['screen'], 'above')
    if img:
        D.obj(xs - 0.3, -img, None)
    y = -1.75
    if dist:
        if dist[0]:
            D.dimh(xo, 0, y, dist[0])
        if dist[1] and screen:
            D.dimh(0, xs, y, dist[1])
    if total:
        D.dimh(xo, xs, y - 0.8, total)
    if nts:
        D.node((xo + xs) / 2, (y - 1.55) if total else (y - 0.75), t['nts'], '', 'font=\\footnotesize')
    return D.out()


def camera(L):
    t = LB[L]
    D = Fig()
    D.add(r'\draw[thick] (0,-1.1) rectangle (2.6,1.1);')
    D.add(r'\fill[white] (-0.05,-0.75) rectangle (0.05,0.75);')
    D.lens(0, 0.75)
    D.add(r'\draw[line width=2.2pt] (2.45,-0.8) -- (2.45,0.8);')
    D.node(2.45, -1.1, t['sensor'], 'below')
    D.node(0, -1.1, t['lens'], 'below')
    D.add(r'\draw[dashed] (-3.2,0) -- (2.6,0);')
    D.obj(-3.0, 0.9)
    D.node(-3.0, 0.9, t['obj'], 'above')
    D.node(1.3, 1.1, t['cam'], 'above')
    return D.out()


def letterF(L):
    t = LB[L]
    return (PIC + r'\draw[thick] (0,0) rectangle (1.8,1.8);' +
            r'\node at (0.9,0.9) {\fontsize{40}{40}\selectfont\textsf{F}};' +
            r'\node[below] at (0.9,0) {%s};' % t['slide'] + END)


def apparatus(L):
    t = LB[L]
    D = Fig()
    D.add(r'\draw[line width=0.4pt] (-4.9,-1.3) rectangle (4.3,-1.55);')
    for i in range(19):
        D.add(r'\draw[line width=0.3pt] (%.2f,-1.3) -- (%.2f,-1.42);' % (-4.9 + i * 0.5, -4.9 + i * 0.5))
    D.node(0, -1.55, t['rule'], 'below')
    D.add(bulb(-4.3, 0, 0.9))
    D.add(r'\draw (-4.3,-0.87) -- (-4.3,-1.3);')
    D.node(-4.3, 0.45, t['lamp'], 'above')
    D.add(r'\draw[line width=1.6pt] (-3.1,-1.3) -- (-3.1,-0.3) (-3.1,0.3) -- (-3.1,1.1);')
    D.node(-3.1, 1.1, t['card'], 'above', 'align=center,text width=2.4cm')
    D.lens(0, 0.9)
    D.add(r'\draw (0,-0.9) -- (0,-1.3);')
    D.node(0, 0.9, t['lens'], 'above')
    D.add(r'\draw[line width=2pt] (3.4,-1.3) -- (3.4,1.3);')
    D.node(3.4, 1.3, t['screen'], 'above')
    D.add(r'\draw[dashed] (-4.3,0) -- (3.4,0);')
    return D.out()


def F2(fn, *a, **k):
    return {'fig_zh': fn('zh', *a, **k), 'fig_en': fn('en', *a, **k)}

# =====================================================================
# image：MC（33）
# =====================================================================
T = 'image'

# IM1 易：u = 3.5f
f, u = 10, 35
Q.append(mc(1,
    r'一個物體放在焦距為 %d cm 的凸透鏡前 %d cm 處。下列哪一項正確描述所成的像？' % (f, u),
    r'An object is placed %d cm in front of a convex lens of focal length %d cm. Which of the following correctly describes the image formed?' % (u, f),
    NAT['rid'], [NAT['rim'], NAT['vum'], NAT['ris']], 'B',
    r'$u=%d$ cm $>2f=%d$ cm，所以像是實像、倒立、縮小，位於透鏡另一邊 F 與 2F 之間。放大的實像要 $f<u<2f$；同樣大小要 $u=2f$；虛像要 $u<f$。' % (u, 2 * f),
    r'$u=%d$ cm $>2f=%d$ cm, so the image is real, inverted and diminished, between F and 2F on the other side. A magnified real image needs $f<u<2f$; the same size needs $u=2f$; a virtual image needs $u<f$.' % (u, 2 * f)))

# IM2 易：影印機同樣大小
f = 15
Q.append(mc(1,
    r'影印機利用一塊焦距為 %d cm 的凸透鏡，把文件的像投射在感光鼓上，得到與文件同樣大小的副本。文件與透鏡相距多少？' % f,
    r'A photocopier uses a convex lens of focal length %d cm to form an image of a document on its drum. The copy is the same size as the document. What is the distance between the document and the lens?' % f,
    '%d cm' % (2 * f), ['%d cm' % f, g(f / 2) + ' cm', '%d cm' % (4 * f)], 'C',
    r'同樣大小的實像要求 $u=v=2f=%d$ cm。%d cm 即 $u=f$，不會成像；%s cm 在焦點以內，成虛像；%d cm 是物體與像之間的距離 $4f$，不是物距。' % (2 * f, f, g(f / 2), 4 * f),
    r'A real image of the same size needs $u=v=2f=%d$ cm. %d cm means $u=f$ (no image); %s cm is inside the focal point (virtual image); %d cm is the object–image separation $4f$, not the object distance.' % (2 * f, f, g(f / 2), 4 * f)))

# IM3 易：投影機（點位圖）
f = 1.5
Q.append(mc(1,
    r'下圖中 F 為凸透鏡的主焦點，2F 與透鏡的距離為焦距的兩倍。要用這塊透鏡在屏幕上得到放大的像，物體應放在哪一點？',
    r'In the figure, F is a principal focus of the convex lens and 2F is at twice the focal length from the lens. To obtain a magnified image on a screen with this lens, at which point should the object be placed?',
    'R', ['P', 'Q', 'S'], 'C',
    r'屏幕上的像是實像；放大的實像要求物體在 F 與 2F 之間，即 R。P 在 2F 以外，成縮小實像；Q 在 2F，成同樣大小的實像；S 在焦點以內，成虛像，不能投射在屏幕上。',
    r'An image on a screen is real; a magnified real image needs the object between F and 2F, i.e. R. P (beyond 2F) gives a diminished real image; Q (at 2F) gives a real image of the same size; S (inside F) gives a virtual image, which cannot be formed on a screen.',
    fig=ptsfig(1.5, [(-4.4, 'P'), (-3.0, 'Q'), (-2.2, 'R'), (-0.8, 'S')], xl=-5.2, xr=3.8)))

# IM4 易：放大鏡距離
f = 6
Q.append(mc(1,
    r'一名學生用一塊焦距為 %d cm 的凸透鏡觀察一隻小昆蟲。昆蟲與透鏡的距離是下列哪一個時，學生透過透鏡會看到正立、放大的像？' % f,
    r'A student observes a small insect through a convex lens of focal length %d cm. At which of the following distances between the insect and the lens will the student see an upright, magnified image through the lens?' % f,
    '4 cm', ['6 cm', '9 cm', '15 cm'], 'A',
    r'正立放大的虛像要求 $u<f=%d$ cm，只有 4 cm 符合。6 cm 即 $u=f$，像在無限遠處；9 cm 在 $f$ 與 $2f$ 之間，成倒立放大的實像；15 cm 大於 $2f$，成倒立縮小的實像。' % f,
    r'An upright, magnified (virtual) image needs $u<f=%d$ cm; only 4 cm fits. 6 cm means $u=f$ (image at infinity); 9 cm is between $f$ and $2f$ (inverted, magnified real image); 15 cm is beyond $2f$ (inverted, diminished real image).' % f))

# IM5 易：屏幕上的像必定
Q.append(mc(1,
    r'一塊凸透鏡把一個物體的像清晰地投射在屏幕上。下列哪些項目必定正確？\\(1) 物體與透鏡的距離大於焦距。\\(2) 像是倒立的。\\(3) 像比物體大。',
    r'A convex lens forms a sharp image of an object on a screen. Which of the following must be correct?\\(1) The distance between the object and the lens is greater than the focal length.\\(2) The image is inverted.\\(3) The image is larger than the object.',
    st('12'), [st('1'), st('2'), st('123')], 'D',
    r'能投射在屏幕上的是實像，凸透鏡成實像時 $u>f$，而且實像必定倒立，所以 (1)、(2) 正確。像可以放大、同樣大小或縮小（視乎 $u$ 是否小於、等於或大於 $2f$），所以 (3) 不一定正確。',
    r'An image on a screen is real. A convex lens forms a real image only when $u>f$, and a real image is always inverted, so (1) and (2) are correct. The image may be magnified, the same size or diminished (depending on whether $u$ is less than, equal to or greater than $2f$), so (3) is not necessarily correct.'))

# IM6 易：由 u、v 求像高
ho, u, v = 2.4, 40, 10
m = v / u
Q.append(mc(1,
    r'一個高 %s cm 的物體放在一塊凸透鏡前 %d cm 處，在透鏡另一邊 %d cm 處的屏幕上形成清晰的像。像的高度是多少？' % (sf(ho, 2), u, v),
    r'An object of height %s cm is placed %d cm in front of a convex lens. A sharp image is formed on a screen %d cm on the other side of the lens. What is the height of the image?' % (sf(ho, 2), u, v),
    sf(ho * m, 2) + ' cm', [sf(ho * u / v, 2) + ' cm', sf(m, 2) + ' cm', sf(ho, 2) + ' cm'], 'A',
    r'放大率 $m=\dfrac{v}{u}=\dfrac{%d}{%d}=%s$，像高 $=m\times$ 物高 $=%s\times%s=%s$ cm。%s cm：誤用 $\dfrac{u}{v}$；%s cm：把放大率當作像高；%s cm：誤以為像與物體同樣大小。' % (
        v, u, sf(m, 2), sf(m, 2), sf(ho, 2), sf(ho * m, 2), sf(ho * u / v, 2), sf(m, 2), sf(ho, 2)),
    r'Magnification $m=\dfrac{v}{u}=\dfrac{%d}{%d}=%s$, so image height $=m\times$ object height $=%s\times%s=%s$ cm. %s cm: used $\dfrac{u}{v}$; %s cm: took the magnification as the height; %s cm: assumed the image is the same size.' % (
        v, u, sf(m, 2), sf(m, 2), sf(ho, 2), sf(ho * m, 2), sf(ho * u / v, 2), sf(m, 2), sf(ho, 2))))

# IM7 易：放大率定義
Q.append(mc(1,
    r'$u$ 和 $v$ 分別為物距和像距（只取大小）。下列哪一項等於透鏡所成的像的放大率？',
    r'$u$ and $v$ are the object distance and the image distance respectively (magnitudes only). Which of the following equals the magnification of the image formed by a lens?',
    (r'$\dfrac{\text{像高}}{\text{物高}}$', r'$\dfrac{\text{image height}}{\text{object height}}$'),
    [(r'$\dfrac{\text{物高}}{\text{像高}}$', r'$\dfrac{\text{object height}}{\text{image height}}$'), r'$\dfrac{u}{v}$', r'$\dfrac{v-u}{u}$'], 'B',
    r'放大率 $m=\dfrac{\text{像高}}{\text{物高}}=\dfrac{v}{u}$。物高／像高及 $\dfrac{u}{v}$ 是倒數；$\dfrac{v-u}{u}$ 不是放大率。',
    r'Magnification $m=\dfrac{\text{image height}}{\text{object height}}=\dfrac{v}{u}$. Object height/image height and $\dfrac{u}{v}$ are its reciprocal; $\dfrac{v-u}{u}$ is not the magnification.'))

# IM8 中：閉路電視鏡頭
Q.append(mc(2,
    r'一部閉路電視攝影機的鏡頭可視為一塊焦距為 4.0 mm 的凸透鏡，用來拍攝 5 m 外的一個人。下列哪一項正確描述感光器上的像？',
    r'The lens of a CCTV camera can be treated as a convex lens of focal length 4.0 mm. It is used to film a person 5 m away. Which of the following correctly describes the image on the sensor?',
    ('實像、倒立、縮小；像距略大於 4.0 mm', 'real, inverted, diminished; image distance slightly greater than 4.0 mm'),
    [('實像、倒立、縮小；像距約為 8.0 mm', 'real, inverted, diminished; image distance about 8.0 mm'),
     ('實像、倒立、放大；像距略大於 4.0 mm', 'real, inverted, magnified; image distance slightly greater than 4.0 mm'),
     ('虛像、正立、縮小；像距略小於 4.0 mm', 'virtual, upright, diminished; image distance slightly less than 4.0 mm')], 'D',
    r'5 m 遠大於 $2f=8.0$ mm，所以像是倒立、縮小的實像，位於 F 與 2F 之間；物體極遠時像非常接近焦點，像距只略大於 4.0 mm。像距約 8.0 mm 只在 $u=2f$ 時出現。',
    r'5 m is far greater than $2f=8.0$ mm, so the image is real, inverted and diminished, between F and 2F. For a very distant object the image is very close to the focal point, so the image distance is only slightly greater than 4.0 mm. An image distance of about 8.0 mm occurs only when $u=2f$.'))

# IM9 易：u = 2f 物像距離
f = 12
Q.append(mc(1,
    r'一個物體放在焦距為 %d cm 的凸透鏡前 %d cm 處。物體與它的像相距多少？' % (f, 2 * f),
    r'An object is placed %d cm in front of a convex lens of focal length %d cm. What is the distance between the object and its image?' % (2 * f, f),
    '%d cm' % (4 * f), ['%d cm' % (2 * f), '%d cm' % (3 * f), '0'], 'B',
    r'$u=2f$，像在另一邊 $v=2f=%d$ cm 處，所以物像距離 $=u+v=4f=%d$ cm。%d cm 只是像距；%d cm 是 $u+f$；0 則誤以為像與物體重疊。' % (2 * f, 4 * f, 2 * f, 3 * f),
    r'$u=2f$, so the image is at $v=2f=%d$ cm on the other side. Object–image distance $=u+v=4f=%d$ cm. %d cm is only the image distance; %d cm is $u+f$; 0 wrongly assumes the image coincides with the object.' % (2 * f, 4 * f, 2 * f, 3 * f)))

# IM10 易：虛像光線圖判斷
Q.append(mc(1,
    r'下圖顯示一個物體放在凸透鏡焦點 F 以內時的光線圖，虛線表示光線的反向延長線及像。下列有關這個像的描述，哪些正確？\\(1) 像可以投射在屏幕上。\\(2) 像是正立的。\\(3) 像與物體在透鏡的同一邊。',
    r'The figure shows a ray diagram for an object placed inside the focal point F of a convex lens. Dashed lines show the backward extensions of rays and the image. Which of the following descriptions of the image is/are correct?\\(1) The image can be formed on a screen.\\(2) The image is upright.\\(3) The image is on the same side of the lens as the object.',
    st('23'), [st('2'), st('13'), st('123')], 'C',
    r'折射光線在透鏡右方發散，只有反向延長線相交，所以像是虛像，不能投射在屏幕上，(1) 錯。圖中虛像正立，並與物體在透鏡同一邊（左方），(2)、(3) 正確。',
    r'The refracted rays diverge on the right; only their backward extensions meet, so the image is virtual and cannot be formed on a screen: (1) is wrong. The virtual image is upright and on the same side as the object (left), so (2) and (3) are correct.',
    fig=raydiag(4, 2.4, 0.9, k=0.6, xl=-6.6, xr=4.4, two=False)))

# IM11 易：f < u < 2f 像的位置
Q.append(mc(1,
    r'一個物體放在凸透鏡前，物體位於 F 與 2F 之間。像在哪裏？',
    r'An object is placed in front of a convex lens, between F and 2F. Where is the image?',
    ('在透鏡另一邊 2F 以外', 'beyond 2F on the other side of the lens'),
    [('在透鏡另一邊 F 與 2F 之間', 'between F and 2F on the other side of the lens'),
     ('在透鏡另一邊 2F 上', 'at 2F on the other side of the lens'),
     ('在物體同一邊、物體後方', 'on the same side as the object, behind the object')], 'A',
    r'$f<u<2f$ 時，像是倒立、放大的實像，位於透鏡另一邊 2F 以外（$v>2f$）。像在 F 與 2F 之間是 $u>2f$ 的情況；像在 2F 是 $u=2f$；與物體同一邊是 $u<f$ 的虛像。',
    r'When $f<u<2f$, the image is real, inverted and magnified, beyond 2F on the other side ($v>2f$). An image between F and 2F belongs to $u>2f$; an image at 2F to $u=2f$; an image on the same side to the virtual image when $u<f$.'))

# IM12 中：物體由 4f 移至 2f
f = 10
v1, v2 = vimg(40, f), vimg(20, f)
Q.append(mc(2,
    r'一個物體沿主軸由焦距為 %d cm 的凸透鏡前 40 cm 處慢慢移至 20 cm 處。在這過程中，像怎樣變化？' % f,
    r'An object moves slowly along the principal axis from 40 cm to 20 cm in front of a convex lens of focal length %d cm. How does the image change during the process?' % f,
    ('像移離透鏡，並變大', 'It moves away from the lens and becomes larger'),
    [('像移近透鏡，並變大', 'It moves towards the lens and becomes larger'),
     ('像移離透鏡，並變小', 'It moves away from the lens and becomes smaller'),
     ('像的位置不變，只是變大', 'Its position is unchanged but it becomes larger')], 'B',
    r'實像時，物體移近 F，像便移離透鏡並變大。像距由 %s cm 增至 %s cm，放大率由 $\dfrac{%s}{40}=%s$ 增至 $\dfrac{20}{20}=1$。' % (sf(v1, 3), g(v2), sf(v1, 3), sf(v1 / 40, 2)),
    r'For a real image, as the object moves towards F the image moves away from the lens and becomes larger. The image distance increases from %s cm to %s cm and the magnification from $\dfrac{%s}{40}=%s$ to $\dfrac{20}{20}=1$.' % (sf(v1, 3), g(v2), sf(v1, 3), sf(v1 / 40, 2))))

# IM13 難：m = 3 實像求 u
f, mm = 12, 3
u = f * (1 + 1 / mm)
v = mm * u
assert abs(1 / u + 1 / v - 1 / f) < 1e-12
uv = f * (1 - 1 / mm)
Q.append(mc(3,
    r'一塊焦距為 %d cm 的凸透鏡在屏幕上形成一個像，像的高度是物體的 %d 倍。物距是多少？' % (f, mm),
    r'A convex lens of focal length %d cm forms an image on a screen. The image is %d times as tall as the object. What is the object distance?' % (f, mm),
    g(u) + ' cm', ['%d cm' % (mm * f), g(f / mm) + ' cm', g(uv) + ' cm'], 'D',
    r'屏幕上的像是實像，$v=3u$。代入 $\dfrac{1}{u}+\dfrac{1}{v}=\dfrac{1}{f}$：$\dfrac{1}{u}+\dfrac{1}{3u}=\dfrac{1}{%d}$，$\dfrac{4}{3u}=\dfrac{1}{%d}$，$u=%s$ cm（$v=%s$ cm）。%s cm 是正立虛像（$v=-3u$）的答案，不能在屏幕上出現；%d cm 及 %s cm 是把焦距乘或除以 3。' % (f, f, g(u), g(v), g(uv), mm * f, g(f / mm)),
    r'An image on a screen is real, so $v=3u$. Using $\dfrac{1}{u}+\dfrac{1}{v}=\dfrac{1}{f}$: $\dfrac{1}{u}+\dfrac{1}{3u}=\dfrac{1}{%d}$, $\dfrac{4}{3u}=\dfrac{1}{%d}$, $u=%s$ cm ($v=%s$ cm). %s cm is the answer for an upright virtual image ($v=-3u$), which cannot appear on a screen; %d cm and %s cm come from multiplying or dividing $f$ by 3.' % (f, f, g(u), g(v), g(uv), mm * f, g(f / mm))))

# IM14 中：同樣大小求 f
Dd = 72
f = Dd / 4
Q.append(mc(2,
    r'一名學生移動凸透鏡，直至屏幕上出現與物體同樣大小的清晰倒立像。這時物體與屏幕相距 %d cm。透鏡的焦距是多少？' % Dd,
    r'A student moves a convex lens until a sharp inverted image of the same size as the object appears on a screen. The object and the screen are then %d cm apart. What is the focal length of the lens?' % Dd,
    g(f) + ' cm', [g(Dd / 2) + ' cm', '%d cm' % Dd, g(Dd / 8) + ' cm'], 'A',
    r'同樣大小時 $u=v=2f$，物體與屏幕距離 $=4f=%d$ cm，所以 $f=%s$ cm。%s cm 是 $2f$（即物距）；%d cm 是物像距離本身；%s cm 是除以 8 的錯誤。' % (Dd, g(f), g(Dd / 2), Dd, g(Dd / 8)),
    r'For the same size, $u=v=2f$, so object–screen distance $=4f=%d$ cm and $f=%s$ cm. %s cm is $2f$ (the object distance); %d cm is the separation itself; %s cm comes from dividing by 8.' % (Dd, g(f), g(Dd / 2), Dd, g(Dd / 8))))

# IM15 中：m = 4，v = 60 求 u
v, mm = 60, 4
u = v / mm
Q.append(mc(2,
    r'一塊凸透鏡在距透鏡 %d cm 的屏幕上形成一個放大 %d 倍的清晰像。物體與透鏡相距多少？' % (v, mm),
    r'A convex lens forms a sharp image, magnified %d times, on a screen %d cm from the lens. How far is the object from the lens?' % (mm, v),
    g(u) + ' cm', [g(v * mm) + ' cm', g(v / (mm + 1)) + ' cm', g(v - u) + ' cm'], 'C',
    r'$m=\dfrac{v}{u}$，所以 $u=\dfrac{v}{m}=\dfrac{%d}{%d}=%s$ cm。%s cm：誤乘 $m$；%s cm：誤把 %d cm 當作物體與屏幕的總距離再分成 5 份；%s cm：把像距減去物距。' % (v, mm, g(u), g(v * mm), g(v / (mm + 1)), v, g(v - u)),
    r'$m=\dfrac{v}{u}$, so $u=\dfrac{v}{m}=\dfrac{%d}{%d}=%s$ cm. %s cm: multiplied by $m$; %s cm: wrongly treated %d cm as the object–screen distance and divided it into 5 parts; %s cm: image distance minus object distance.' % (v, mm, g(u), g(v * mm), g(v / (mm + 1)), v, g(v - u))))

# IM16 中：遮住透鏡上半
Q.append(mc(2,
    r'一塊凸透鏡在屏幕上形成一枝蠟燭的清晰像。若用一張黑卡紙遮住透鏡的上半部，屏幕上的像會怎樣？',
    r'A convex lens forms a sharp image of a candle on a screen. If the upper half of the lens is covered with a piece of black card, what happens to the image on the screen?',
    ('仍然是完整的像，但較暗', 'The whole image is still formed, but it is dimmer'),
    [('只餘下像的下半部', 'Only the lower half of the image remains'),
     ('只餘下像的上半部', 'Only the upper half of the image remains'),
     ('像的大小減半，亮度不變', 'The image becomes half as large, with the same brightness')], 'A',
    r'物體每一點發出的光射到整塊透鏡；遮住上半部後，每一點仍有光經下半部折射到像上的對應點，所以像仍然完整，但進入的光較少，像較暗。像的位置及大小由 $u$ 和 $f$ 決定，不會改變。',
    r'Light from every point of the object reaches the whole lens. With the upper half covered, light from each point still passes through the lower half to the corresponding image point, so the whole image is formed, but less light passes through, so it is dimmer. The position and size depend on $u$ and $f$ and do not change.'))

# IM17 中：字母 F 投影
Q.append(mc(2,
    r'投影機的鏡頭是一塊凸透鏡。幻燈片上印有字母「F」，幻燈片以正常方向（字母正寫）放入投影機。從觀眾一方看，屏幕上的像是怎樣的？',
    r'The lens of a projector is a convex lens. A slide printed with the letter “F” is put into the projector the normal way up (letter upright and reading correctly). As seen by the audience, what does the image on the screen look like?',
    (r'上下倒轉，左右也倒轉（即轉了 $180^\circ$）', r'Upside down and also reversed left to right (i.e. rotated through $180^\circ$)'),
    [('只是上下倒轉', 'Upside down only'),
     ('只是左右倒轉', 'Reversed left to right only'),
     ('與幻燈片上的字母方向相同', 'The same orientation as the letter on the slide')], 'C',
    r'凸透鏡所成的實像，每一點都經光心對調位置：上下倒轉，左右也倒轉，相當於把字母轉了 $180^\circ$。所以放映時要把幻燈片倒轉放入，屏幕上的字才會正確。',
    r'In a real image formed by a convex lens, each point is swapped through the optical centre: the image is upside down and also reversed left to right, i.e. the letter is rotated through $180^\circ$. That is why slides are put in upside down to give a correct image.'))

# IM18 中：虛像放大率
u, v = 5, 20
Q.append(mc(2,
    r'一名學生用放大鏡觀察一枚郵票。郵票在透鏡前 %d cm 處，學生看到的虛像在透鏡前 %d cm 處（與郵票同一邊）。像的放大率是多少？' % (u, v),
    r'A student looks at a stamp with a magnifying glass. The stamp is %d cm in front of the lens, and the virtual image seen is %d cm in front of the lens (on the same side as the stamp). What is the magnification of the image?' % (u, v),
    g(v / u), [g(u / v), g((v + u) / u), g((v - u) / u)], 'D',
    r'$m=\dfrac{v}{u}=\dfrac{%d}{%d}=%s$（只取大小）。%s：誤用 $\dfrac{u}{v}$；%s 及 %s：把像距加上或減去物距才除以 $u$。' % (v, u, g(v / u), g(u / v), g((v + u) / u), g((v - u) / u)),
    r'$m=\dfrac{v}{u}=\dfrac{%d}{%d}=%s$ (magnitudes only). %s: used $\dfrac{u}{v}$; %s and %s: added or subtracted the distances before dividing by $u$.' % (v, u, g(v / u), g(u / v), g((v + u) / u), g((v - u) / u))))

# IM19 中：u > 2f 像的範圍
f, u = 15, 40
v = vimg(u, f)
Q.append(mc(2,
    r'一個物體放在焦距為 %d cm 的凸透鏡前 %d cm 處。不用計算，下列哪一項最能描述像的位置？' % (f, u),
    r'An object is placed %d cm in front of a convex lens of focal length %d cm. Without calculation, which of the following best describes the position of the image?' % (u, f),
    ('在透鏡另一邊，與透鏡相距 15 cm 至 30 cm 之間', 'on the other side of the lens, between 15 cm and 30 cm from it'),
    [('在透鏡另一邊，與透鏡相距超過 30 cm', 'on the other side of the lens, more than 30 cm from it'),
     ('在透鏡另一邊，剛好 40 cm', 'on the other side of the lens, exactly 40 cm from it'),
     ('在物體同一邊，與透鏡相距 15 cm 以內', 'on the same side as the object, within 15 cm of the lens')], 'B',
    r'$u=%d$ cm $>2f=%d$ cm，像位於另一邊 F 與 2F 之間，即 15 cm 至 30 cm 之間（實際 $v=%s$ cm）。超過 30 cm 是 $f<u<2f$ 的情況；$v=u$ 只在 $u=2f$ 時成立；與物體同一邊是虛像。' % (u, 2 * f, sf(v, 3)),
    r'$u=%d$ cm $>2f=%d$ cm, so the image is between F and 2F on the other side, i.e. between 15 cm and 30 cm (in fact $v=%s$ cm). More than 30 cm happens when $f<u<2f$; $v=u$ only when $u=2f$; the same side means a virtual image.' % (u, 2 * f, sf(v, 3))))

# IM20 中：相機對焦近物
Q.append(mc(2,
    r'相機的鏡頭可視為一塊凸透鏡。相機先對準遠處的山拍攝，然後改為拍攝 50 cm 外的一朵花（花仍在 2F 以外）。要在感光器上得到清晰的像，鏡頭與感光器的距離應怎樣改變？',
    r'The lens of a camera can be treated as a convex lens. The camera first takes a photo of a distant mountain, then of a flower 50 cm away (the flower is still beyond 2F). To obtain a sharp image on the sensor, how should the distance between the lens and the sensor change?',
    ('增大', 'It should increase'),
    [('減小', 'It should decrease'), ('不變', 'It should stay the same'),
     ('先減小，後增大', 'It should first decrease and then increase')], 'A',
    r'實像時，物體移近透鏡，像便移離透鏡（像距增大）。遠處物體的像差不多在焦點上；拍攝較近的花時像距較大，所以鏡頭要移離感光器。',
    r'For a real image, as the object comes closer the image moves away from the lens (the image distance increases). The image of a distant object is almost at the focal point; for the nearer flower the image distance is larger, so the lens must be moved away from the sensor.'))

# IM21 中：投影機屏幕移遠
Q.append(mc(2,
    r'一部投影機在屏幕上投射出清晰的像。把屏幕移離投影機少許後，要再次在屏幕上得到清晰的像，幻燈片應怎樣移動？這時像的大小有何改變？',
    r'A projector forms a sharp image on a screen. The screen is then moved a little farther from the projector. To obtain a sharp image on the screen again, how should the slide be moved, and how does the size of the image change?',
    ('移近鏡頭；像變大', 'towards the lens; the image becomes larger'),
    [('移離鏡頭；像變大', 'away from the lens; the image becomes larger'),
     ('移近鏡頭；像變小', 'towards the lens; the image becomes smaller'),
     ('移離鏡頭；像變小', 'away from the lens; the image becomes smaller')], 'D',
    r'像距增大，物距便要減小（幻燈片移近鏡頭，但仍在焦點以外）。放大率 $m=\dfrac{v}{u}$，$v$ 增大而 $u$ 減小，所以像變大。',
    r'For a larger image distance the object distance must decrease (the slide moves towards the lens, still outside F). Magnification $m=\dfrac{v}{u}$: $v$ increases and $u$ decreases, so the image becomes larger.'))

# IM22 中：三個物距哪些放大
f = 20
Q.append(mc(2,
    r'一塊凸透鏡的焦距為 %d cm。一個物體先後放在透鏡前以下三個位置。在哪個／哪些位置，透鏡所成的像比物體大？\\(1) 15 cm\\(2) 30 cm\\(3) 60 cm' % f,
    r'A convex lens has a focal length of %d cm. An object is placed in turn at the following three positions in front of the lens. At which position(s) is the image formed larger than the object?\\(1) 15 cm\\(2) 30 cm\\(3) 60 cm' % f,
    st('12'), [st('1'), st('2'), st('23')], 'C',
    r'(1) $u<f$：正立放大的虛像；(2) $f<u<2f$：倒立放大的實像；(3) $u>2f$：倒立縮小的實像。所以 (1) 和 (2) 的像都比物體大。只選 (2) 是忽略了虛像也可以放大。',
    r'(1) $u<f$: upright, magnified virtual image; (2) $f<u<2f$: inverted, magnified real image; (3) $u>2f$: inverted, diminished real image. So in (1) and (2) the image is larger than the object. Choosing (2) only overlooks that a virtual image can also be magnified.'))

# IM23 中：焦點內物體移離透鏡
Q.append(mc(2,
    r'一個物體放在凸透鏡焦點以內、靠近透鏡的位置，然後沿主軸慢慢移向焦點（仍在焦點以內）。在這過程中，所看到的虛像怎樣變化？',
    r'An object is placed inside the focal point of a convex lens, close to the lens. It is then moved slowly along the principal axis towards the focal point (still inside it). How does the virtual image change during the process?',
    ('像移離透鏡，並變大', 'It moves away from the lens and becomes larger'),
    [('像移近透鏡，並變大', 'It moves towards the lens and becomes larger'),
     ('像移離透鏡，並變小', 'It moves away from the lens and becomes smaller'),
     ('像變成倒立', 'It becomes inverted')], 'B',
    r'物體愈接近焦點，折射光線愈接近平行，反向延長線的交點愈遠，所以虛像移離透鏡並變大；物體到達焦點時，像在無限遠處。物體在焦點以內時像一直正立。',
    r'As the object approaches F, the refracted rays become closer to parallel, so their backward extensions meet farther away: the virtual image moves away from the lens and becomes larger. When the object reaches F, the image is at infinity. The image stays upright while the object is inside F.'))

# IM24 中：方格光線圖求放大率
f, u, h = 4, 6, 2          # 以格計
v = vimg(u, f)
mg = v / u
Q.append(mc(2,
    r'下圖按比例顯示一塊凸透鏡所成的實像。圖中的方格為正方形，F 為主焦點。像的放大率是多少？',
    r'The figure shows, to scale, the real image formed by a convex lens. The squares of the grid are equal squares and F is a principal focus. What is the magnification of the image?',
    sf(mg, 2), [sf(u / v, 2), sf(v / f, 2), sf(u / f, 2)], 'D',
    r'由圖讀得物距 %d 格、像距 %s 格（或物高 %d 格、像高 %s 格），$m=\dfrac{v}{u}=\dfrac{%s}{%d}=%s$。%s：誤用 $\dfrac{u}{v}$；%s：用 $\dfrac{v}{f}$；%s：用 $\dfrac{u}{f}$。' % (
        u, g(v), h, g(h * mg), g(v), u, sf(mg, 2), sf(u / v, 2), sf(v / f, 2), sf(u / f, 2)),
    r'From the grid, object distance $=%d$ squares and image distance $=%s$ squares (or object height %d squares and image height %s squares), so $m=\dfrac{v}{u}=\dfrac{%s}{%d}=%s$. %s: used $\dfrac{u}{v}$; %s: used $\dfrac{v}{f}$; %s: used $\dfrac{u}{f}$.' % (
        u, g(v), h, g(h * mg), g(v), u, sf(mg, 2), sf(u / v, 2), sf(v / f, 2), sf(u / f, 2)),
    fig=raydiag(f, u, h, k=0.45, xl=-3.15, xr=6.3, gridst=0.45, ylo=-2.25, yhi=1.35, lensh=1.3)))

# IM25 中：兩塊透鏡比較
uX = 25
vX, vY = vimg(uX, 10), vimg(uX, 20)
Q.append(mc(2,
    r'凸透鏡 X 和 Y 的焦距分別為 10 cm 和 20 cm。一個物體先後放在每塊透鏡前 %d cm 處。下列哪些敘述正確？\\(1) X 所成的像是縮小的實像。\\(2) Y 所成的像是放大的實像。\\(3) Y 所成的像離透鏡比 X 所成的像遠。' % uX,
    r'Convex lenses X and Y have focal lengths of 10 cm and 20 cm respectively. An object is placed %d cm in front of each lens in turn. Which of the following statements is/are correct?\\(1) The image formed by X is a diminished real image.\\(2) The image formed by Y is a magnified real image.\\(3) The image formed by Y is farther from the lens than that formed by X.' % uX,
    st('123'), [st('12'), st('2'), st('13')], 'A',
    r'對 X：$u=25$ cm $>2f=20$ cm，縮小實像，像在 F 與 2F 之間（$v=%s$ cm）。對 Y：$f=20$ cm $<u<2f=40$ cm，放大實像，像在 2F 以外（$v=%s$ cm）。所以三項都正確。' % (sf(vX, 3), g(vY)),
    r'For X: $u=25$ cm $>2f=20$ cm, a diminished real image between F and 2F ($v=%s$ cm). For Y: $f=20$ cm $<u<2f=40$ cm, a magnified real image beyond 2F ($v=%s$ cm). All three statements are correct.' % (sf(vX, 3), g(vY))))

# IM26 中：放大實像必定
Q.append(mc(2,
    r'一塊凸透鏡在屏幕上形成一個放大的像。設 $u$ 為物距、$v$ 為像距、$f$ 為焦距。下列哪些關係必定成立？\\(1) $v>u$\\(2) $u<2f$\\(3) $v<2f$',
    r'A convex lens forms a magnified image on a screen. Let $u$ be the object distance, $v$ the image distance and $f$ the focal length. Which of the following relations must hold?\\(1) $v>u$\\(2) $u<2f$\\(3) $v<2f$',
    st('12'), [st('1'), st('3'), st('23')], 'B',
    r'放大的實像：$m=\dfrac{v}{u}>1$，所以 $v>u$；這時物體在 F 與 2F 之間（$u<2f$），像在 2F 以外（$v>2f$），所以 (3) 錯。',
    r'A magnified real image has $m=\dfrac{v}{u}>1$, so $v>u$. The object is then between F and 2F ($u<2f$) and the image is beyond 2F ($v>2f$), so (3) is wrong.'))

# IM27 易：聚光燒紙
f = 18
Q.append(mc(1,
    r'一名學生把一塊焦距為 %d cm 的凸透鏡對準太陽，並在透鏡後方放一張紙。紙與透鏡相距多少時，紙上的光點最細小、最亮？' % f,
    r'A student points a convex lens of focal length %d cm towards the Sun and holds a piece of paper behind the lens. At what distance from the lens is the bright spot on the paper the smallest and brightest?' % f,
    '%d cm' % f, ['%d cm' % (2 * f), g(f / 2) + ' cm', '%d cm' % (4 * f)], 'C',
    r'太陽極遠，射到透鏡的陽光可視為平行光；平行光經凸透鏡後會聚於焦點，所以紙應放在 %d cm 處，光點就是太陽細小的實像。%d cm（$2f$）只適用於 $u=2f$ 的物體。' % (f, 2 * f),
    r'The Sun is very far away, so sunlight reaching the lens is parallel. Parallel light converges to the focal point, so the paper should be %d cm away; the spot is a tiny real image of the Sun. %d cm ($2f$) applies only to an object at $u=2f$.' % (f, 2 * f)))

# IM28 中：u = 3f 放大率
Q.append(mc(2,
    r'一個物體放在凸透鏡前，物距為焦距的 3 倍。像的放大率是多少？',
    r'An object is placed in front of a convex lens at a distance of 3 times the focal length. What is the magnification of the image?',
    '0.5', ['3', '2', r'$\dfrac{1}{3}$'], 'C',
    r'$\dfrac{1}{3f}+\dfrac{1}{v}=\dfrac{1}{f}$，$v=1.5f$，$m=\dfrac{v}{u}=\dfrac{1.5f}{3f}=0.5$。2 是 $\dfrac{u}{v}$；3 及 $\dfrac{1}{3}$ 是誤用 $\dfrac{u}{f}$ 或 $\dfrac{f}{u}$。',
    r'$\dfrac{1}{3f}+\dfrac{1}{v}=\dfrac{1}{f}$ gives $v=1.5f$, so $m=\dfrac{v}{u}=\dfrac{1.5f}{3f}=0.5$. 2 is $\dfrac{u}{v}$; 3 and $\dfrac{1}{3}$ wrongly use $\dfrac{u}{f}$ or $\dfrac{f}{u}$.'))

# IM29 難：兩個透鏡位置
Dd, u1 = 90, 30
v1 = Dd - u1
f = u1 * v1 / Dd
u2, v2 = v1, u1
assert abs(1 / u2 + 1 / v2 - 1 / f) < 1e-12
Q.append(mc(3,
    r'一個物體和一塊屏幕固定在相距 %d cm 的位置。把一塊凸透鏡放在兩者之間，當透鏡與物體相距 %d cm 時，屏幕上出現清晰的像。保持物體和屏幕不動，把透鏡移到另一位置，屏幕上再次出現清晰的像。這時像的放大率是多少？' % (Dd, u1),
    r'An object and a screen are fixed %d cm apart. A convex lens is placed between them. When the lens is %d cm from the object, a sharp image appears on the screen. Keeping the object and screen fixed, the lens is moved to another position where a sharp image appears again. What is the magnification of the image now?' % (Dd, u1),
    sf(v2 / u2, 2), [sf(v1 / u1, 2), '1.0', sf((v2 / u2) ** 2, 2)], 'B',
    r'第一個位置：$u=%d$ cm，$v=%d$ cm。光路可逆，把 $u$ 和 $v$ 對調仍然清晰，所以第二個位置 $u=%d$ cm，$v=%d$ cm，$m=\dfrac{%d}{%d}=%s$。%s 是第一個位置的放大率；兩次放大率的乘積為 1，所以不可能兩次都是 1.0。' % (u1, v1, u2, v2, v2, u2, sf(v2 / u2, 2), sf(v1 / u1, 2)),
    r'First position: $u=%d$ cm, $v=%d$ cm. Light paths are reversible, so swapping $u$ and $v$ also gives a sharp image: $u=%d$ cm, $v=%d$ cm, $m=\dfrac{%d}{%d}=%s$. %s is the magnification at the first position; the product of the two magnifications is 1, so both cannot be 1.0.' % (u1, v1, u2, v2, v2, u2, sf(v2 / u2, 2), sf(v1 / u1, 2))))

# IM30 難：求像高
ho, u, f = 6.0, 24, 16
v = vimg(u, f)
mg = v / u
Q.append(mc(3,
    r'一個高 %s cm 的物體放在焦距為 %d cm 的凸透鏡前 %d cm 處。像的高度是多少？' % (sf(ho, 2), f, u),
    r'An object of height %s cm is placed %d cm in front of a convex lens of focal length %d cm. What is the height of the image?' % (sf(ho, 2), u, f),
    sf(ho * mg, 2) + ' cm', [sf(ho / mg, 2) + ' cm', sf(ho, 2) + ' cm', sf(ho * u / f, 2) + ' cm'], 'A',
    r'$\dfrac{1}{%d}+\dfrac{1}{v}=\dfrac{1}{%d}$，$v=%s$ cm；$m=\dfrac{%s}{%d}=%s$，像高 $=%s\times%s=%s$ cm。%s cm：誤用 $\dfrac{u}{v}$；%s cm：誤以為同樣大小；%s cm：用 $\dfrac{u}{f}$ 作放大率。' % (
        u, f, g(v), g(v), u, g(mg), g(mg), sf(ho, 2), sf(ho * mg, 2), sf(ho / mg, 2), sf(ho, 2), sf(ho * u / f, 2)),
    r'$\dfrac{1}{%d}+\dfrac{1}{v}=\dfrac{1}{%d}$ gives $v=%s$ cm; $m=\dfrac{%s}{%d}=%s$, so image height $=%s\times%s=%s$ cm. %s cm: used $\dfrac{u}{v}$; %s cm: assumed the same size; %s cm: took $\dfrac{u}{f}$ as the magnification.' % (
        u, f, g(v), g(v), u, g(mg), g(mg), sf(ho, 2), sf(ho * mg, 2), sf(ho / mg, 2), sf(ho, 2), sf(ho * u / f, 2))))

# IM31 難：放大鏡 5 倍求 u
f, mm = 8, 5
u = f * (1 - 1 / mm)
assert abs(1 / u - 1 / (mm * u) - 1 / f) < 1e-12
Q.append(mc(3,
    r'一名鐘錶匠用焦距為 %d cm 的放大鏡觀察手錶零件，看到正立的像，像的高度是零件的 %d 倍。零件與透鏡相距多少？' % (f, mm),
    r'A watchmaker uses a magnifying glass of focal length %d cm to look at a watch part and sees an upright image %d times as tall as the part. How far is the part from the lens?' % (f, mm),
    g(u) + ' cm', [g(f * (1 + 1 / mm)) + ' cm', '%d cm' % (mm * f), g(f / mm) + ' cm'], 'D',
    r'正立的像是虛像，$v=-%du$（實正虛負）。$\dfrac{1}{u}-\dfrac{1}{%du}=\dfrac{1}{%d}$，$\dfrac{4}{5u}=\dfrac{1}{%d}$，$u=%s$ cm。%s cm 是把 $v$ 當作正數（倒立實像）的答案；%d cm 及 %s cm 是把焦距乘或除以 %d。' % (
        mm, mm, f, f, g(u), g(f * (1 + 1 / mm)), mm * f, g(f / mm), mm),
    r'An upright image is virtual, so $v=-%du$ (real is positive, virtual is negative). $\dfrac{1}{u}-\dfrac{1}{%du}=\dfrac{1}{%d}$, $\dfrac{4}{5u}=\dfrac{1}{%d}$, $u=%s$ cm. %s cm is the answer if $v$ is taken as positive (an inverted real image); %d cm and %s cm come from multiplying or dividing $f$ by %d.' % (
        mm, mm, f, f, g(u), g(f * (1 + 1 / mm)), mm * f, g(f / mm), mm)))

# IM32 難：物屏距離 50 cm 可用的透鏡
Dd = 50
Q.append(mc(3,
    r'一個物體與一塊屏幕固定在相距 %d cm 的位置。一名學生想在兩者之間放一塊凸透鏡，使屏幕上出現清晰的像。已知凸透鏡所成實像與物體的距離最小為 $4f$（$f$ 為焦距）。他可以使用下列哪塊／哪些透鏡？\\(1) 焦距 10 cm\\(2) 焦距 12.5 cm\\(3) 焦距 15 cm' % Dd,
    r'An object and a screen are fixed %d cm apart. A student wants to place a convex lens between them so that a sharp image is formed on the screen. It is known that the smallest distance between an object and its real image formed by a convex lens is $4f$, where $f$ is the focal length. Which of the following lenses can he use?\\(1) focal length 10 cm\\(2) focal length 12.5 cm\\(3) focal length 15 cm' % Dd,
    st('12'), [st('1'), st('3'), st('123')], 'C',
    r'凸透鏡所成實像與物體的距離 $u+v$ 最小為 $4f$（$u=v=2f$ 時）。要 $4f\le %d$ cm，即 $f\le 12.5$ cm，所以 (1)、(2) 可以（(2) 剛好得到同樣大小的像）；(3) 的 $4f=60$ cm，太長。' % Dd,
    r'The smallest possible distance $u+v$ between an object and its real image formed by a convex lens is $4f$ (when $u=v=2f$). We need $4f\le %d$ cm, i.e. $f\le 12.5$ cm, so (1) and (2) work ((2) just gives an image of the same size); for (3), $4f=60$ cm, which is too long.' % Dd))

# IM33 難：由 v、f 求 m
f, v = 10, 35
u = v * f / (v - f)
mg = v / u
Q.append(mc(3,
    r'一塊焦距為 %d cm 的凸透鏡在距透鏡 %d cm 的屏幕上形成一個清晰的像。像的放大率是多少？' % (f, v),
    r'A convex lens of focal length %d cm forms a sharp image on a screen %d cm from the lens. What is the magnification of the image?' % (f, v),
    sf(mg, 2), [sf(v / f, 2), sf(1 / mg, 2), sf((v - f) / v, 2)], 'A',
    r'$\dfrac{1}{u}+\dfrac{1}{%d}=\dfrac{1}{%d}$，$u=%s$ cm，$m=\dfrac{v}{u}=\dfrac{%d}{%s}=%s$（亦可用 $m=\dfrac{v}{f}-1$）。%s 是 $\dfrac{v}{f}$；%s 是 $\dfrac{u}{v}$；%s 是 $\dfrac{v-f}{v}$。' % (
        v, f, g(u), v, g(u), sf(mg, 2), sf(v / f, 2), sf(1 / mg, 2), sf((v - f) / v, 2)),
    r'$\dfrac{1}{u}+\dfrac{1}{%d}=\dfrac{1}{%d}$ gives $u=%s$ cm, so $m=\dfrac{v}{u}=\dfrac{%d}{%s}=%s$ (or use $m=\dfrac{v}{f}-1$). %s is $\dfrac{v}{f}$; %s is $\dfrac{u}{v}$; %s is $\dfrac{v-f}{v}$.' % (
        v, f, g(u), v, g(u), sf(mg, 2), sf(v / f, 2), sf(1 / mg, 2), sf((v - f) / v, 2))))

# =====================================================================
# rays：MC（17）
# =====================================================================
T = 'rays'

# R1 易：光由右方射來，經右方 F（入射一邊的焦點）
D = Fig().axis(-5.0, 5.0).lens(0, 1.6).foci(1.6, rpos='below left')
D.ray(4.6, -1.5, 0, 0.8)
ends = {'P': (-4.2, 0.8), 'Q': (-4.2, 0.8 - 0.8 / 1.6 * 4.2), 'R': (-2.4, 0.8 + 0.5 * 2.4), 'S': (-4.2, 0.8 - 0.8 / 3.2 * 4.2)}
for lab, (x, y) in ends.items():
    D.ray(0, 0.8, x, y, opt='thick', at=0.55)
    D.node(x, y, lab, 'left')
Q.append(mc(1,
    r'一條光線由右方射向一塊凸透鏡，射到透鏡前經過透鏡\textbf{右方}的主焦點 F，如圖所示。光線離開透鏡後沿哪一條路徑前進？',
    r'A ray of light travels from the right towards a convex lens. Before reaching the lens it passes through the principal focus F on the \textbf{right} of the lens, as shown. Which path does the ray follow after leaving the lens?',
    'P', ['Q', 'R', 'S'], 'A',
    r'光線由右方射來，右方是入射一邊。經過入射一邊主焦點射向透鏡的光線，折射後平行於主軸，即 P。Q 經過左方的 F，是把平行光線的規則用錯；R 沒有折射；S 經過左方的 2F。',
    r'The ray comes from the right, so the right is the incident side. A ray through the principal focus on the incident side emerges parallel to the principal axis, i.e. P. Q passes through the F on the left (the rule for a parallel ray misapplied); R is not refracted; S passes through 2F on the left.',
    fig=D.out()))

# R2 易：焦距定義
Q.append(mc(1,
    r'下列哪一項是凸透鏡焦距的定義？',
    r'Which of the following is the definition of the focal length of a convex lens?',
    ('光心與主焦點之間的距離', 'the distance between the optical centre and the principal focus'),
    [('透鏡兩個主焦點之間的距離', 'the distance between the two principal foci of the lens'),
     ('透鏡中央的厚度', 'the thickness of the lens at its centre'),
     ('物體與它的實像之間的最短距離', 'the shortest distance between an object and its real image')], 'D',
    r'焦距是光心與主焦點之間的距離。兩個主焦點相距 $2f$；物體與實像的最短距離是 $4f$；透鏡厚度與焦距不同。',
    r'The focal length is the distance between the optical centre and a principal focus. The two principal foci are $2f$ apart; the shortest object–real image distance is $4f$; the thickness of the lens is a different quantity.'))

# R3 易：經光心直線 — 光線從哪點來
D = Fig().axis(-4.6, 4.6).lens(0, 1.8).foci(2.2, two=False)
D.node(0, 0, 'O', 'below right', 'inner sep=2pt')
D.ray(0, 0, 3.6, -1.0, at=0.55).dot(3.6, -1.0, 'X', 'right')
for lab, y in (('P', 1.6), ('Q', 1.0), ('R', 0.4), ('S', -1.0)):
    D.dot(-3.6, y, lab, 'left')
Q.append(mc(1,
    r'圖中 O 為凸透鏡的光心，F 為主焦點。一條光線由左方某點射向透鏡，離開透鏡後由 O 沿直線射向 X 點，如圖所示。這條光線是由哪一點發出的？',
    r'In the figure, O is the optical centre of the convex lens and F is a principal focus. A ray from a point on the left strikes the lens and leaves O travelling in a straight line towards point X as shown. From which point did the ray come?',
    'Q', ['P', 'R', 'S'], 'B',
    r'光線離開透鏡後經過 O，表示它是經光心的光線；經光心的光線不偏折，所以入射光線與 OX 在同一直線上。把 XO 向左延長，經過 Q（Q 與 X 以 O 為中心對稱）。',
    r'The ray leaves through O, so it is a ray through the optical centre, which is undeviated: the incident ray lies on the same straight line as OX. Extending XO to the left, the line passes through Q (Q and X are symmetric about O).',
    fig=D.out()))

# R4 易：主焦點的敘述
Q.append(mc(1,
    r'下列有關薄凸透鏡主焦點的敘述，哪些正確？\\(1) 主焦點位於透鏡的主軸上。\\(2) 由主焦點射向透鏡的光線，經透鏡折射後會平行於主軸射出。\\(3) 平行於主軸的光線經透鏡折射後，真的會經過主焦點，所以它是實焦點。',
    r'Which of the following statements about the principal foci of a thin convex lens is/are correct?\\(1) The principal foci lie on the principal axis of the lens.\\(2) A ray passing through a principal focus towards the lens emerges parallel to the principal axis after refraction.\\(3) Rays parallel to the principal axis actually pass through a principal focus after refraction, so it is a real focus.',
    st('123'), [st('12'), st('1'), st('23')], 'D',
    r'平行於主軸的光線折射後會聚於主軸上的一點，這點就是主焦點，所以它在主軸上。光路可逆：由主焦點射向透鏡的光線，折射後會平行於主軸射出。凸透鏡令平行光線會聚，光線真的經過主焦點，所以它是實焦點。三項都正確。',
    r'Rays parallel to the principal axis converge after refraction to a point on the principal axis, which is the principal focus, so it lies on the axis. By the reversibility of light, a ray through the principal focus towards the lens emerges parallel to the axis. A convex lens converges parallel rays, which actually pass through the principal focus (a real focus). All three are correct.'))

# R5 易：方格求焦距
sqc = 4.0
D = Fig().grid(-3.0, 4.5, -1.5, 1.5, 0.5).axis(-3.0, 4.5).lens(0, 1.45)
D.ray(-3.0, 1.0, 0, 1.0).ray(0, 1.0, 3.5, 1.0 - 1.0 / 1.5 * 3.5, at=0.45)
Q.append(mc(1,
    r'下圖按比例顯示一條平行於主軸的光線經一塊凸透鏡折射後的路徑。每一小格代表 %s cm。透鏡的焦距是多少？' % sf(sqc, 2),
    r'The figure shows, to scale, the path of a ray parallel to the principal axis refracted by a convex lens. Each small square represents %s cm. What is the focal length of the lens?' % sf(sqc, 2),
    '12 cm', ['3.0 cm', '24 cm', '8.0 cm'], 'B',
    r'折射光線在透鏡右方 3 格處穿過主軸，該點是主焦點，$f=3\times%s=12$ cm。3.0 cm：只數了格數而沒有乘比例；24 cm：誤當作 $2f$ 再乘 2；8.0 cm：用了光線與主軸的距離（2 格）。' % sf(sqc, 2),
    r'The refracted ray crosses the axis 3 squares to the right of the lens; this is the principal focus, so $f=3\times%s=12$ cm. 3.0 cm: counted squares without using the scale; 24 cm: doubled it; 8.0 cm: used the height of the ray above the axis (2 squares).' % sf(sqc, 2),
    fig=D.out()))

# R6 中：點光源在 2F
D = Fig().axis(-4.0, 5.2).lens(0, 1.4).foci(1.6)
D.dot(-3.2, 0, 'S', 'above')
D.ray(-3.2, 0, 0, 1.0).ray(-3.2, 0, 0, -1.0)
for lab, x in (('W', 1.6), ('X', 2.4), ('Y', 3.2), ('Z', 4.4)):
    D.dot(x, 0, lab, 'above')
Q.append(mc(2,
    r'一個細小的點光源 S 放在凸透鏡主軸上的 2F 處，兩條光線由 S 射向透鏡，如圖所示。F 為主焦點。這兩條光線離開透鏡後會在哪一點相交？',
    r'A small point source S is placed at 2F on the principal axis of a convex lens. Two rays from S strike the lens as shown. F is a principal focus. At which point will the two rays meet after leaving the lens?',
    'Y', ['W', 'X', 'Z'], 'C',
    r'$u=2f$ 時，像在另一邊 $v=2f$，所以由 S 發出的所有光線經透鏡後都會聚於右方的 2F，即 Y。只有平行光線才會聚於 F（W）。',
    r'When $u=2f$ the image is at $v=2f$ on the other side, so all rays from S converge at 2F on the right, i.e. Y. Only parallel rays converge at F (W).',
    fig=D.out()))

# R7 難：經 F 光線在透鏡的高度
ho, u, f = 3.0, 20, 8
yl = ho * f / (u - f)
D = Fig().axis(-6.2, 3.2).lens(0, 1.3)
k = 0.28
D.obj(-u * k, ho * k * 1.4, None)
D.tick(-f * k, 'F')
ylk = -yl * k * 1.4
D.ray(-u * k, ho * k * 1.4, 0, ylk, at=0.5).ray(0, ylk, 2.8, ylk, at=0.5)
D.dot(0, ylk, 'P', 'below right')
D.dimh(-u * k, 0, -2.2, '%d cm' % u).dimh(-f * k, 0, -1.6, '%d cm' % f, pos='below')
D.node(-u * k, ho * k * 1.4, r'%s cm' % sf(ho, 2), 'left', 'inner sep=3pt,yshift=-8pt')
Q.append(mc(3,
    r'一個高 %s cm 的物體放在凸透鏡前 %d cm 處，透鏡的焦距為 %d cm。由物體頂端發出、經過左方主焦點 F 的光線射到透鏡上的 P 點，如圖所示（不按比例）。P 點在主軸下方多遠？' % (sf(ho, 2), u, f),
    r'An object of height %s cm is placed %d cm in front of a convex lens of focal length %d cm. A ray from the top of the object passes through the principal focus F on the left and strikes the lens at point P as shown (not to scale). How far below the principal axis is P?' % (sf(ho, 2), u, f),
    sf(yl, 2) + ' cm', [sf(ho * f / u, 2) + ' cm', sf(ho * (u - f) / f, 2) + ' cm', sf(ho, 2) + ' cm'], 'D',
    r'由相似三角形：$\dfrac{\text{OP}}{f}=\dfrac{%s}{u-f}$，$\text{OP}=\dfrac{%s\times%d}{%d-%d}=%s$ cm。這條光線折射後平行於主軸，所以像高也是 %s cm（放大率 %s）。%s cm：誤用 $\dfrac{f}{u}$；%s cm：比例倒轉；%s cm：誤以為光線高度不變。' % (
        sf(ho, 2), sf(ho, 2), f, u, f, sf(yl, 2), sf(yl, 2), sf(yl / ho, 2), sf(ho * f / u, 2), sf(ho * (u - f) / f, 2), sf(ho, 2)),
    r'By similar triangles, $\dfrac{\text{OP}}{f}=\dfrac{%s}{u-f}$, so $\text{OP}=\dfrac{%s\times%d}{%d-%d}=%s$ cm. The ray emerges parallel to the axis, so the image height is also %s cm (magnification %s). %s cm: used $\dfrac{f}{u}$; %s cm: ratio inverted; %s cm: assumed the height of the ray is unchanged.' % (
        sf(ho, 2), sf(ho, 2), f, u, f, sf(yl, 2), sf(yl, 2), sf(yl / ho, 2), sf(ho * f / u, 2), sf(ho * (u - f) / f, 2), sf(ho, 2)),
    fig=D.out()))

# R8 易：電筒燈泡位置
f = 5
Q.append(mc(1,
    r'一支電筒利用一塊焦距為 %d cm 的凸透鏡，把細小燈泡發出的光變成平行於主軸的光束。燈泡應放在主軸上距透鏡多遠的地方？' % f,
    r'A torch uses a convex lens of focal length %d cm to turn the light from a small bulb into a beam parallel to the principal axis. How far from the lens on the principal axis should the bulb be placed?' % f,
    '%d cm' % f, ['%d cm' % (2 * f), g(f / 2) + ' cm', ('愈遠愈好', 'as far as possible')], 'A',
    r'經過主焦點射向透鏡的光線，折射後平行於主軸。燈泡放在主焦點（%d cm）時，所有射向透鏡的光線都平行射出。放在 $2f$ 會令光線會聚於另一邊的 2F；放在焦點以內光線仍然發散。' % f,
    r'Rays passing through the principal focus emerge parallel to the axis. With the bulb at the principal focus (%d cm), all rays reaching the lens emerge parallel. At $2f$ the rays converge at 2F on the other side; inside the focus the rays still diverge.' % f))

# R9 中：焦點內物體的三條光線
fk, uk, hk = 2.4, 1.2, 0.8
ylk = hk + hk / (fk - uk) * uk
D = Fig().axis(-3.6, 5.0).lens(0, 2.0).foci(fk, two=False, rpos='below left')
D.obj(-uk, hk)
D.ray(-uk, hk, 0, hk).ray(0, hk, 4.4, hk - hk / fk * 4.4, at=0.3)
D.node(4.4, hk - hk / fk * 4.4, '(1)', 'right')
D.ray(-uk, hk, 4.4, hk - hk / uk * (4.4 + uk), at=0.3)
D.node(4.4, hk - hk / uk * (4.4 + uk), '(2)', 'right')
D.line(-fk, 0, -uk, hk, opt='dashed')
D.ray(-uk, hk, 0, ylk).ray(0, ylk, 4.4, ylk - ylk / fk * 4.4, at=0.45)
D.node(4.4, ylk - ylk / fk * 4.4, '(3)', 'right')
Q.append(mc(2,
    r'一個物體放在凸透鏡焦點 F 以內。圖中畫出由物體頂端發出的三條光線經透鏡後的路徑；光線 (3) 射向透鏡時的路線，其反向延長線（虛線）經過左方的 F。哪條／哪些光線畫得正確？',
    r'An object is placed inside the focal point F of a convex lens. The figure shows three rays from the top of the object after passing through the lens. The backward extension (dashed) of ray (3) before it reaches the lens passes through the F on the left. Which of the rays is/are correctly drawn?',
    st('12'), [st('1'), st('123'), st('23')], 'B',
    r'(1) 平行於主軸，折射後經過右方 F：正確。(2) 經光心直線前進：正確。(3) 好像由左方 F 發出的光線，折射後應平行於主軸射出，不是經過右方 F，所以畫錯。',
    r'(1) Parallel to the axis, then through the right F: correct. (2) Through the optical centre, undeviated: correct. (3) A ray that appears to come from the left F should emerge parallel to the axis, not pass through the right F, so it is wrong.',
    fig=D.out()))

# R10 中：方格 — 由軸上一點發出折射後平行
sqc = 1.5
D = Fig().grid(-3.0, 3.5, -0.5, 1.5, 0.5).axis(-3.0, 3.5).lens(0, 1.45)
D.dot(-2.0, 0, 'A', 'below')
D.ray(-2.0, 0, 0, 1.0).ray(0, 1.0, 3.3, 1.0)
Q.append(mc(2,
    r'下圖按比例顯示由主軸上 A 點發出的一條光線經一塊凸透鏡折射後的路徑。每一小格代表 %s cm。透鏡的焦距是多少？' % sf(sqc, 2),
    r'The figure shows, to scale, the path of a ray from point A on the principal axis refracted by a convex lens. Each small square represents %s cm. What is the focal length of the lens?' % sf(sqc, 2),
    '6.0 cm', ['3.0 cm', '12 cm', '4.0 cm'], 'D',
    r'折射光線平行於主軸，所以入射光線經過主焦點，A 就是主焦點。A 距透鏡 4 格，$f=4\times%s=6.0$ cm。3.0 cm：用了光線在透鏡上的高度（2 格）；12 cm：誤以為 A 在 2F；4.0 cm：沒有乘比例。' % sf(sqc, 2),
    r'The refracted ray is parallel to the axis, so the incident ray passed through the principal focus: A is the principal focus. A is 4 squares from the lens, so $f=4\times%s=6.0$ cm. 3.0 cm: used the height on the lens (2 squares); 12 cm: assumed A is at 2F; 4.0 cm: forgot the scale.' % sf(sqc, 2),
    fig=D.out()))

# R11 中：闊平行光束
Q.append(mc(2,
    r'一束闊的平行光束沿平行於主軸的方向射向一塊凸透鏡。下列哪些敘述正確？\\(1) 所有光線折射後都經過透鏡另一邊的主焦點。\\(2) 離主軸愈遠的光線，偏折的角度愈大。\\(3) 沿主軸前進的光線不會偏折。',
    r'A wide beam of parallel light travelling parallel to the principal axis strikes a convex lens. Which of the following statements is/are correct?\\(1) All the rays pass through the principal focus on the other side after refraction.\\(2) The farther a ray is from the principal axis, the more it is deviated.\\(3) The ray travelling along the principal axis is not deviated.',
    st('123'), [st('1'), st('13'), st('12')], 'C',
    r'所有平行於主軸的光線都會聚於同一個主焦點 (1)。離主軸較遠的光線要偏折較大的角度才可經過同一點 (2)。沿主軸的光線經過光心，不偏折 (3)。三項都正確。',
    r'All rays parallel to the axis converge to the same principal focus (1). A ray farther from the axis must bend through a larger angle to reach the same point (2). The ray along the axis passes through the optical centre and is undeviated (3). All three are correct.'))

# R12 中：物體移動時哪條折射光線不變
Q.append(mc(2,
    r'一個高度不變的物體豎立在凸透鏡的主軸上，並沿主軸移離透鏡（仍在焦點以外）。由物體頂端發出的下列哪一條光線，其折射後的路徑保持不變？',
    r'An object of fixed height stands on the principal axis of a convex lens and is moved along the axis away from the lens (still outside the focal point). For which of the following rays from the top of the object does the path after refraction stay the same?',
    ('平行於主軸射向透鏡的光線', 'the ray travelling parallel to the principal axis towards the lens'),
    [('射向光心的光線', 'the ray travelling towards the optical centre'),
     ('經過物方主焦點射向透鏡的光線', 'the ray passing through the principal focus on the object side'),
     ('以上三條光線的路徑都會改變', 'the paths of all three rays change')], 'B',
    r'平行光線射到透鏡的高度等於物高，不隨物體位置改變，折射後一定經過另一邊的 F，所以路徑不變（像頂總在這條直線上）。射向光心及經過 F 的光線的方向都隨物體位置而改變。',
    r'The parallel ray strikes the lens at a height equal to the object height, which does not depend on the object position, and it always passes through the far F, so its refracted path is unchanged (the image top always lies on this line). The directions of the rays through the optical centre and through F change as the object moves.'))

# R13 難：像頂所在直線
Q.append(mc(3,
    r'一個高度不變的物體豎立在凸透鏡的主軸上，由距透鏡 $3f$ 處沿主軸慢慢移至 $1.5f$ 處（$f$ 為焦距）。下列哪些敘述正確？\\(1) 像的頂端一直位於同一條直線上。\\(2) 像的高度增加。\\(3) 像移向透鏡另一邊的主焦點。',
    r'An object of fixed height stands on the principal axis of a convex lens and moves slowly along the axis from $3f$ to $1.5f$ from the lens ($f$ is the focal length). Which of the following statements is/are correct?\\(1) The top of the image always lies on the same straight line.\\(2) The height of the image increases.\\(3) The image moves towards the principal focus on the other side of the lens.',
    st('12'), [st('1'), st('2'), st('123')], 'D',
    r'由物頂平行射出的光線折射後的路徑固定不變，像頂必在這條直線上 (1)。物體移近 F 時像距由 $1.5f$ 增至 $3f$，像移離透鏡（遠離 F），所以 (3) 錯；沿那條經過 F 的直線愈往外，離主軸愈遠，所以像高增加 (2)。',
    r'The refracted path of the ray from the top travelling parallel to the axis is fixed, and the image top must lie on it (1). As the object approaches F, the image distance increases from $1.5f$ to $3f$, so the image moves away from the lens (away from F) and (3) is wrong. Farther along that line through F, the distance from the axis is larger, so the image height increases (2).'))

# R14 中：經 F 的光線折射後射到屏幕
f, y0, L = 6.0, 1.2, 10
y_F = y0 - y0 * L / f          # 誤用「經右方 F」
y_S = y0 + y0 * L / f          # 誤以為不偏折
Q.append(mc(2,
    r'一塊凸透鏡的焦距為 %s cm。一條光線經過透鏡左方的主焦點，射到透鏡上主軸上方 %s cm 的一點。一塊屏幕垂直於主軸放在透鏡右方 %d cm 處。光線射到屏幕上的哪一點？' % (sf(f, 2), sf(y0, 2), L),
    r'A convex lens has a focal length of %s cm. A ray passes through the principal focus on the left of the lens and strikes the lens at a point %s cm above the principal axis. A screen is placed perpendicular to the axis %d cm to the right of the lens. Where does the ray hit the screen?' % (sf(f, 2), sf(y0, 2), L),
    (r'主軸上方 %s cm' % sf(y0, 2), r'%s cm above the axis' % sf(y0, 2)),
    [(r'主軸下方 %s cm' % sf(-y_F, 2), r'%s cm below the axis' % sf(-y_F, 2)),
     (r'主軸上方 %s cm' % sf(y_S, 2), r'%s cm above the axis' % sf(y_S, 2)),
     (r'主軸下方 %s cm' % sf(y0, 2), r'%s cm below the axis' % sf(y0, 2))], 'A',
    r'經過主焦點射向透鏡的光線折射後平行於主軸，所以光線一直在主軸上方 %s cm 處前進，與屏幕的距離無關。主軸下方 %s cm：誤以為光線折射後經過右方的 F；主軸上方 %s cm：誤以為光線不偏折；主軸下方 %s cm：弄錯了方向。' % (sf(y0, 2), sf(-y_F, 2), sf(y_S, 2), sf(y0, 2)),
    r'A ray through the principal focus emerges parallel to the principal axis, so it stays %s cm above the axis whatever the distance of the screen. %s cm below: wrongly assumes it passes through the right F; %s cm above: assumes no deviation; %s cm below: wrong side of the axis.' % (sf(y0, 2), sf(-y_F, 2), sf(y_S, 2), sf(y0, 2))))

# R15 中：燈在 F 與透鏡之間
Q.append(mc(2,
    r'一個細小燈泡放在凸透鏡的主軸上，位於主焦點與透鏡之間。下列哪一項最能描述燈泡射向透鏡的光線離開透鏡後的情況？',
    r'A small bulb is placed on the principal axis of a convex lens, between the principal focus and the lens. Which of the following best describes the rays from the bulb after they leave the lens?',
    ('光線發散，好像由燈泡同一邊、比燈泡離透鏡更遠的一點發出', 'They diverge as if coming from a point on the same side as the bulb, farther from the lens than the bulb'),
    [('光線會聚於透鏡另一邊的一點', 'They converge to a point on the other side of the lens'),
     ('光線平行於主軸射出', 'They emerge parallel to the principal axis'),
     ('光線發散，好像由燈泡與透鏡之間的一點發出', 'They diverge as if coming from a point between the bulb and the lens')], 'B',
    r'燈泡在焦點以內，凸透鏡令光線偏向主軸，但不足以令光線會聚或平行，所以光線仍然發散，但發散程度較小。反向延長線交於比燈泡更遠的一點，那就是燈泡的虛像。燈泡在焦點上時光線才會平行射出。',
    r'The bulb is inside the focus. The lens bends the rays towards the axis, but not enough to make them parallel or converging, so they still diverge, though less. Their backward extensions meet at a point farther away than the bulb: the virtual image of the bulb. The rays emerge parallel only when the bulb is at the focus.'))

# R16 中：燈在 F 與 2F 之間
f, u = 12, 20
v = vimg(u, f)
Q.append(mc(2,
    r'一個細小燈泡放在焦距為 %d cm 的凸透鏡主軸上，距透鏡 %d cm。燈泡射向透鏡的光線離開透鏡後，會聚於主軸上距透鏡多遠的一點？' % (f, u),
    r'A small bulb is placed on the principal axis of a convex lens of focal length %d cm, %d cm from the lens. The rays from the bulb converge after leaving the lens. How far from the lens on the axis is the point where they meet?' % (f, u),
    g(v) + ' cm', [g(u * f / (u + f)) + ' cm', '%d cm' % u, '%d cm' % (u + f)], 'D',
    r'光線會聚點就是燈泡的實像：$\dfrac{1}{%d}+\dfrac{1}{v}=\dfrac{1}{%d}$，$v=%s$ cm（燈泡在 F 與 2F 之間，像在 2F 以外，符合）。%s cm：把兩個倒數相加；%d cm：誤以為 $v=u$；%d cm：$u+f$。' % (
        u, f, g(v), g(u * f / (u + f)), u, u + f),
    r'The meeting point is the real image of the bulb: $\dfrac{1}{%d}+\dfrac{1}{v}=\dfrac{1}{%d}$, $v=%s$ cm (bulb between F and 2F, image beyond 2F, as expected). %s cm: added the reciprocals; %d cm: assumed $v=u$; %d cm: $u+f$.' % (
        u, f, g(v), g(u * f / (u + f)), u, u + f)))

# R17 難：平行光線打在屏幕上
y0, f, L = 1.6, 8, 20
y = y0 - y0 * L / f
Q.append(mc(3,
    r'一條在主軸上方 %s cm、平行於主軸的光線射向一塊焦距為 %d cm 的凸透鏡。一塊屏幕垂直於主軸放在透鏡另一邊 %d cm 處。光線射到屏幕上的哪一點？' % (sf(y0, 2), f, L),
    r'A ray parallel to the principal axis and %s cm above it strikes a convex lens of focal length %d cm. A screen is placed perpendicular to the axis %d cm from the lens on the other side. Where does the ray hit the screen?' % (sf(y0, 2), f, L),
    (r'主軸下方 %s cm' % sf(-y, 2), r'%s cm below the axis' % sf(-y, 2)),
    [(r'主軸上方 %s cm' % sf(-y, 2), r'%s cm above the axis' % sf(-y, 2)),
     (r'主軸下方 %s cm' % sf(y0 * L / f, 2), r'%s cm below the axis' % sf(y0 * L / f, 2)),
     (r'主軸下方 %s cm' % sf(y0, 2), r'%s cm below the axis' % sf(y0, 2))], 'A',
    r'光線折射後經過 $x=%d$ cm 的主焦點，之後繼續前進並越過主軸。由相似三角形，屏幕上的位置在主軸下方 $%s\times\dfrac{%d-%d}{%d}=%s$ cm。%s cm 是忘記光線先在透鏡處高 %s cm；光線越過 F 後應在主軸下方。' % (
        f, sf(y0, 2), L, f, f, sf(-y, 2), sf(y0 * L / f, 2), sf(y0, 2)),
    r'After refraction the ray passes through the principal focus at $x=%d$ cm and continues, crossing the axis. By similar triangles, it hits the screen $%s\times\dfrac{%d-%d}{%d}=%s$ cm below the axis. %s cm forgets that the ray starts %s cm above the axis at the lens; after crossing F the ray is below the axis.' % (
        f, sf(y0, 2), L, f, f, sf(-y, 2), sf(y0 * L / f, 2), sf(y0, 2))))

# =====================================================================
# image：SQ（20）
# =====================================================================
T = 'image'

# ISQ1 易：成像表
f = 10
Q.append(sq(1,
    r'一塊凸透鏡的焦距為 %d cm。一個物體先後放在透鏡前下表所列的三個位置。' % f,
    r'A convex lens has a focal length of %d cm. An object is placed in turn at the three positions listed in the table below.' % f,
    [P(1, 1, r'寫出物距為 30 cm 時像的三項性質。', r'State three properties of the image when the object distance is 30 cm.',
       r'實像、倒立、縮小', r'real, inverted, diminished', '1A'),
     P(2, 2, r'物距為 15 cm 時，像是怎樣的？像在甚麼位置？', r'When the object distance is 15 cm, what is the image like and where is it?',
       r'實像、倒立、放大（1A）\\在透鏡另一邊，距透鏡超過 20 cm（2F 以外）（1A）', r'real, inverted, magnified (1A)\\on the other side of the lens, more than 20 cm from it (beyond 2F) (1A)', '1A+1A'),
     P(2, 2, r'物距為 5 cm 時，這個像能否投射在屏幕上？解釋你的答案。', r'When the object distance is 5 cm, can the image be formed on a screen? Explain your answer.',
       r'不能（1A）。物體在焦點以內，折射光線發散，沒有真正會聚，只有反向延長線相交，所成的是虛像（1A）。', r'No (1A). The object is inside the focal point; the refracted rays diverge and do not actually meet—only their backward extensions meet—so the image is virtual (1A).', '1A+1A')],
    fig_zh=table([('物距 $u$ / cm', ['30', '15', '5']), ('像的性質', ['(a)', '(b)', '(c)'])], cw=1.6, hw=2.6),
    fig_en=table([('object distance $u$ / cm', ['30', '15', '5']), ('nature of image', ['(a)', '(b)', '(c)'])], cw=1.6, hw=3.6)))

# ISQ2 中：光具座蠟燭
f = 12
v1 = vimg(30, f)
v2 = vimg(18, f)
Q.append(sq(2,
    r'在光具座上，一枝蠟燭放在一塊焦距為 %d cm 的凸透鏡前 30 cm 處，如圖所示。移動屏幕，直至屏幕上出現蠟燭火焰的清晰像。' % f,
    r'On an optical bench, a candle is placed 30 cm in front of a convex lens of focal length %d cm, as shown. The screen is moved until a sharp image of the candle flame appears on it.' % f,
    [P(1, 1, r'寫出屏幕上的像的性質。', r'State the nature of the image on the screen.',
       r'實像、倒立、縮小', r'real, inverted, diminished', '1A'),
     P(2, 2, r'把蠟燭移至距透鏡 18 cm 處。要再次得到清晰的像，屏幕應移近還是移離透鏡？像的大小有何改變？', r'The candle is moved to 18 cm from the lens. To obtain a sharp image again, should the screen be moved towards or away from the lens? How does the size of the image change?',
       r'移離透鏡（像距由 %s cm 增至 %s cm）（1A）\\像變大（由縮小變成放大）（1A）' % (g(v1), g(v2)), r'away from the lens (the image distance increases from %s cm to %s cm) (1A)\\the image becomes larger (from diminished to magnified) (1A)' % (g(v1), g(v2)), '1A+1A'),
     P(2, 2, r'再把蠟燭移至距透鏡 8 cm 處。解釋為何無論怎樣移動屏幕，都不能在屏幕上得到蠟燭的像。', r'The candle is then moved to 8 cm from the lens. Explain why no image of the candle can be obtained on the screen, however the screen is moved.',
       r'物距小於焦距（8 cm $<$ %d cm）（1M），折射光線發散，所成的是虛像，虛像不能投射在屏幕上（1A）。' % f, r'The object distance is less than the focal length (8 cm $<$ %d cm) (1M); the refracted rays diverge and the image is virtual, which cannot be formed on a screen (1A).' % f, '1M+1A')],
    **F2(bench, dist=('30 cm', None), obj='candle')))

# ISQ3 中：相機
f = 50
u1, u2 = 3000, 1500
v1, v2 = vimg(u1, f), vimg(u2, f)
Q.append(sq(2,
    r'一部相機的鏡頭可視為一塊焦距為 %d mm 的凸透鏡。相機用來拍攝 3.0 m 外的一個人。' % f,
    r'The lens of a camera can be treated as a convex lens of focal length %d mm. The camera is used to photograph a person 3.0 m away.' % f,
    [P(1, 1, r'寫出感光器上的像的性質。', r'State the nature of the image on the sensor.',
       r'實像、倒立、縮小', r'real, inverted, diminished', '1A'),
     P(2, 2, r'計算鏡頭與感光器之間的距離。', r'Calculate the distance between the lens and the sensor.',
       r'$\dfrac{1}{3000}+\dfrac{1}{v}=\dfrac{1}{%d}$（1M）\\$v=%s$ mm（1A）' % (f, sf(v1, 3)), r'$\dfrac{1}{3000}+\dfrac{1}{v}=\dfrac{1}{%d}$ (1M)\\$v=%s$ mm (1A)' % (f, sf(v1, 3)), '1M+1A'),
     P(2, 2, r'那人走近至距相機 1.5 m 處。要再得到清晰的照片，鏡頭應移近還是移離感光器？解釋你的答案。', r'The person walks closer to 1.5 m from the camera. To obtain a sharp photo again, should the lens be moved towards or away from the sensor? Explain your answer.',
       r'移離感光器（1A）。物距減小，像距便增大（新的像距 $=%s$ mm），所以鏡頭與感光器的距離要增大（1A）。' % sf(v2, 3), r'Away from the sensor (1A). As the object distance decreases, the image distance increases (new image distance $=%s$ mm), so the lens–sensor distance must increase (1A).' % sf(v2, 3), '1A+1A')],
    **F2(camera)))

# ISQ4 中：投影機
u, v, w = 10.2, 510, 3.6
mg = v / u
Q.append(sq(2,
    r'一部投影機的鏡頭可視為一塊凸透鏡。幻燈片放在鏡頭前 %s cm 處，在 5.1 m 外的屏幕上形成清晰的像。' % sf(u, 3),
    r'The lens of a projector can be treated as a convex lens. A slide placed %s cm in front of the lens forms a sharp image on a screen 5.1 m away.' % sf(u, 3),
    [P(1, 1, r'幻燈片相對於鏡頭的主焦點 F 及 2F 在甚麼位置？', r'Where is the slide relative to the principal focus F and 2F of the lens?',
       r'在 F 與 2F 之間（只略在 F 以外）', r'between F and 2F (only slightly beyond F)', '1A'),
     P(2, 2, r'求像的放大率。', r'Find the magnification of the image.',
       r'$m=\dfrac{v}{u}=\dfrac{510}{%s}$（1M）$=%s$（1A）' % (sf(u, 3), g(mg)), r'$m=\dfrac{v}{u}=\dfrac{510}{%s}$ (1M) $=%s$ (1A)' % (sf(u, 3), g(mg)), '1M+1A'),
     P(1, 1, r'幻燈片上的圖畫闊 %s cm。求屏幕上的像的闊度。' % sf(w, 2), r'The picture on the slide is %s cm wide. Find the width of the image on the screen.' % sf(w, 2),
       r'$%s\times%s=%s$ cm（即 %s m）' % (g(mg), sf(w, 2), g(mg * w), sf(mg * w / 100, 2)), r'$%s\times%s=%s$ cm (i.e. %s m)' % (g(mg), sf(w, 2), g(mg * w), sf(mg * w / 100, 2)), '1A'),
     P(1, 1, r'為何放映時要把幻燈片倒轉放入投影機？', r'Why must the slide be put into the projector upside down?',
       r'凸透鏡所成的實像是倒立的，把幻燈片倒轉放入，屏幕上的像才會正立。', r'The real image formed by a convex lens is inverted, so the slide is put in upside down to give an upright image on the screen.', '1A')]))

# ISQ5 中：放大鏡
f, u, ho = 6, 4, 0.50
v = vimg(u, f)
mg = -v / u
Q.append(sq(2,
    r'一名學生用一塊焦距為 %d cm 的凸透鏡作放大鏡，觀察放在透鏡前 %d cm 處的一隻螞蟻。下圖是這情況的光線圖（不按比例）。' % (f, u),
    r'A student uses a convex lens of focal length %d cm as a magnifying glass to look at an ant %d cm in front of the lens. The figure is a ray diagram of the situation (not to scale).' % (f, u),
    [P(2, 2, r'寫出像的兩項性質（實像／虛像除外）。', r'State two properties of the image (other than real/virtual).',
       r'正立（1A）\\放大（1A）（亦接受：與物體在透鏡同一邊）', r'upright (1A)\\magnified (1A) (also accept: on the same side of the lens as the object)', '1A+1A'),
     P(2, 2, r'像位於透鏡前 %s cm 處。螞蟻長 %s cm，求像的長度。' % (g(-v), sf(ho, 2)), r'The image is %s cm in front of the lens. The ant is %s cm long. Find the length of the image.' % (g(-v), sf(ho, 2)),
       r'$m=\dfrac{%s}{%d}=%s$（1M）\\像長 $=%s\times%s=%s$ cm（1A）' % (g(-v), u, g(mg), g(mg), sf(ho, 2), sf(mg * ho, 2)), r'$m=\dfrac{%s}{%d}=%s$ (1M)\\image length $=%s\times%s=%s$ cm (1A)' % (g(-v), u, g(mg), g(mg), sf(ho, 2), sf(mg * ho, 2)), '1M+1A'),
     P(1, 1, r'學生把透鏡稍為移離螞蟻（螞蟻仍在焦點以內）。像的大小有何改變？', r'The student moves the lens slightly away from the ant (the ant is still inside the focal point). How does the size of the image change?',
       r'像變大（而且離透鏡更遠）', r'The image becomes larger (and farther from the lens)', '1A')],
    fig=raydiag(f, u, 1.5, k=0.4, xl=-5.6, xr=4.4, two=False, objlab=None)))

# ISQ6 難：兩個透鏡位置及亮度
Dd, f, u1 = 100, 16, 20
v1 = Dd - u1
assert abs(1 / u1 + 1 / v1 - 1 / f) < 1e-12
Q.append(sq(3,
    r'一個發光物體和一塊屏幕固定在光具座上，相距 %d cm。把一塊焦距為 %d cm 的凸透鏡放在兩者之間，當透鏡距物體 %d cm 時，屏幕上出現清晰的像。' % (Dd, f, u1),
    r'A luminous object and a screen are fixed on an optical bench %d cm apart. A convex lens of focal length %d cm is placed between them. When the lens is %d cm from the object, a sharp image appears on the screen.' % (Dd, f, u1),
    [P(1, 1, r'求這時像的放大率。', r'Find the magnification of the image at this position.',
       r'$m=\dfrac{%d}{%d}=%s$' % (v1, u1, g(v1 / u1)), r'$m=\dfrac{%d}{%d}=%s$' % (v1, u1, g(v1 / u1)), '1A'),
     P(3, 3, r'保持物體及屏幕不動，透鏡還可以放在另一位置令屏幕上出現清晰的像。寫出這位置與物體的距離，並求這時像的放大率。', r'With the object and screen fixed, there is another lens position that gives a sharp image on the screen. State the distance of this position from the object and find the magnification there.',
       r'光路可逆，$u$ 與 $v$ 對調（1M）\\透鏡距物體 %d cm（1A）\\$m=\dfrac{%d}{%d}=%s$（1A）' % (v1, u1, v1, g(u1 / v1)), r'Light paths are reversible, so $u$ and $v$ are interchanged (1M)\\the lens is %d cm from the object (1A)\\$m=\dfrac{%d}{%d}=%s$ (1A)' % (v1, u1, v1, g(u1 / v1)), '1M+1A+1A'),
     P(2, 2, r'在兩個位置中，哪一個位置所得的像較光亮？解釋你的答案。', r'At which of the two positions is the image brighter? Explain your answer.',
       r'第二個位置（縮小的像）（1A）。第二次透鏡離物體較遠，射到透鏡的光較少（約為第一次的 $\frac{1}{16}$）；但像的面積減少得更多（放大率由 4 變為 0.25，面積只有第一次的 $\frac{1}{256}$），光集中在小得多的面積上，單位面積的光較多，所以較光亮（1A）。', r'The second position (the diminished image) (1A). The lens is farther from the object the second time, so less light reaches it (about $\frac{1}{16}$ as much); but the image area falls even more (the magnification changes from 4 to 0.25, so the area is only $\frac{1}{256}$ of the first), so the light is concentrated on a much smaller area and the light per unit area is greater: the image is brighter (1A).', '1A+1A')],
    **F2(bench, dist=(None, None), total='%d cm' % Dd)))

# ISQ7 中：數據表
f, ho = 10, 2.0
us = [12, 15, 20, 30, 40]
his = [ho * vimg(x, f) / x for x in us]
Q.append(sq(2,
    r'一名學生用一塊凸透鏡在屏幕上形成一個高 %s cm 的發光物體的清晰像，並記錄不同物距 $u$ 時像的高度，結果如下表。' % sf(ho, 2),
    r'A student uses a convex lens to form sharp images of a luminous object of height %s cm on a screen and records the image height for different object distances $u$. The results are shown in the table.' % sf(ho, 2),
    [P(2, 2, r'在哪一個物距時，像與物體同樣大小？由此求透鏡的焦距。', r'At which object distance is the image the same size as the object? Hence find the focal length of the lens.',
       r'$u=20$ cm（像高 2.0 cm）（1A）\\$u=2f$，$f=10$ cm（1A）', r'$u=20$ cm (image height 2.0 cm) (1A)\\$u=2f$, so $f=10$ cm (1A)', '1A+1A'),
     P(1, 1, r'描述物距由 40 cm 減至 12 cm 時，像的高度怎樣變化。', r'Describe how the image height changes as the object distance decreases from 40 cm to 12 cm.',
       r'像的高度不斷增加，而且愈接近 10 cm 增加得愈快。', r'The image height keeps increasing, and increases faster as $u$ approaches 10 cm.', '1A'),
     P(2, 2, r'學生把物體移至距透鏡 8 cm 處，發現無論怎樣移動屏幕都找不到像。解釋原因。', r'The student moves the object to 8 cm from the lens and finds no image on the screen however the screen is moved. Explain why.',
       r'8 cm 小於焦距 10 cm（1M），所成的是虛像，虛像不能投射在屏幕上（1A）。', r'8 cm is less than the focal length of 10 cm (1M), so the image is virtual and cannot be formed on a screen (1A).', '1M+1A')],
    fig_zh=table([('$u$ / cm', [str(x) for x in us]), ('像高 / cm', [sf(h, 2) for h in his])], cw=1.3, hw=2.2),
    fig_en=table([('$u$ / cm', [str(x) for x in us]), ('image height / cm', [sf(h, 2) for h in his])], cw=1.3, hw=3.0)))

# ISQ8 易：三種光學儀器
Q.append(sq(1,
    r'相機、投影機及放大鏡都利用凸透鏡成像。設 $f$ 為透鏡的焦距。',
    r'A camera, a projector and a magnifying glass all use a convex lens to form images. Let $f$ be the focal length of the lens.',
    [P(2, 2, r'使用相機時，物體與鏡頭的距離在甚麼範圍？所成的像有甚麼性質？', r'When a camera is used, in what range is the object distance? What is the nature of the image?',
       r'物距大於 $2f$（1A）\\實像、倒立、縮小（1A）', r'object distance greater than $2f$ (1A)\\real, inverted, diminished (1A)', '1A+1A'),
     P(2, 2, r'使用投影機時，幻燈片與鏡頭的距離在甚麼範圍？所成的像有甚麼性質？', r'When a projector is used, in what range is the distance between the slide and the lens? What is the nature of the image?',
       r'在 $f$ 與 $2f$ 之間（1A）\\實像、倒立、放大（1A）', r'between $f$ and $2f$ (1A)\\real, inverted, magnified (1A)', '1A+1A'),
     P(2, 2, r'使用放大鏡時，物體與透鏡的距離在甚麼範圍？所成的像有甚麼性質？', r'When a magnifying glass is used, in what range is the object distance? What is the nature of the image?',
       r'小於 $f$（1A）\\虛像、正立、放大（1A）', r'less than $f$ (1A)\\virtual, upright, magnified (1A)', '1A+1A')]))

# ISQ9 中：方格光線圖（實像）
f, u, h = 3, 5, 2
v = vimg(u, f)
hi = h * v / u
Q.append(sq(2,
    r'下圖按比例顯示一個物體、一塊凸透鏡及其主焦點 F。每一小格代表 1 cm。',
    r'The figure shows, to scale, an object, a convex lens and its principal foci F. Each small square represents 1 cm.',
    [P(2, 0, r'在圖中繪畫由物體頂端發出的兩條光線，從而找出像的位置，並畫出像。', r'In the figure, draw two rays from the top of the object to locate the image, and draw the image.',
       r'任何兩條正確的特殊光線（平行於主軸後經 F；經光心直線前進；經左方 F 後平行於主軸）（1A）\\在交點畫出倒立的像（實線）（1A）', r'any two correct special rays (parallel then through F; through the optical centre undeviated; through the left F then parallel) (1A)\\inverted image (solid line) drawn at the intersection (1A)', '1A+1A'),
     P(2, 1, r'由圖找出像距及像高。', r'From the figure, find the image distance and the image height.',
       r'像距 $=%s$ cm（接受 7.0–8.0 cm）（1A）\\像高 $=%s$ cm（接受 2.8–3.2 cm）（1A）' % (g(v), g(hi)), r'image distance $=%s$ cm (accept 7.0–8.0 cm) (1A)\\image height $=%s$ cm (accept 2.8–3.2 cm) (1A)' % (g(v), g(hi)), '1A+1A'),
     P(1, 1, r'求像的放大率。', r'Find the magnification of the image.',
       r'$m=\dfrac{%s}{%d}=%s$（接受由 (b) 得出的相應答案）' % (g(v), u, g(v / u)), r'$m=\dfrac{%s}{%d}=%s$ (accept answers consistent with (b))' % (g(v), u, g(v / u)), '1A')],
    fig=raydiag(f, u, h, k=0.45, xl=-3.15, xr=4.5, gridst=0.45, ylo=-1.8, yhi=1.35, rays=(), image=False, lensh=1.3)))

# ISQ10 難：最小物屏距離
f2, Dd = 20, 70
fmax = Dd / 4
Q.append(sq(3,
    r'一塊凸透鏡的焦距為 $f$。當物距 $u=2f$ 時，透鏡在另一邊 $v=2f$ 處形成同樣大小的實像。已知（不用證明）：凸透鏡所成實像與物體的距離 $u+v$ 最小為 $4f$。',
    r'A convex lens has focal length $f$. When the object distance is $u=2f$, the lens forms a real image of the same size at $v=2f$ on the other side. It is given (no proof needed) that the smallest possible distance $u+v$ between an object and its real image formed by a convex lens is $4f$.',
    [P(2, 2, r'一名學生把一個物體和一塊屏幕固定在相距 %d cm 的位置，然後在兩者之間移動一塊焦距為 %d cm 的凸透鏡，卻一直找不到清晰的像。解釋原因。' % (Dd, f2), r'A student fixes an object and a screen %d cm apart and moves a convex lens of focal length %d cm between them, but can never find a sharp image. Explain why.' % (Dd, f2),
       r'$4f=%d$ cm（1M），大於物體與屏幕的距離 %d cm，所以實像不可能落在屏幕上（1A）。' % (4 * f2, Dd), r'$4f=%d$ cm (1M), which is greater than the object–screen distance of %d cm, so the real image can never fall on the screen (1A).' % (4 * f2, Dd), '1M+1A'),
     P(1, 1, r'物體和屏幕仍相距 %d cm。要在屏幕上得到清晰的像，透鏡的焦距最大可以是多少？' % Dd, r'The object and the screen are still %d cm apart. What is the largest focal length of a lens that can give a sharp image on the screen?' % Dd,
       r'$4f=%d$，$f=%s$ cm' % (Dd, g(fmax)), r'$4f=%d$, $f=%s$ cm' % (Dd, g(fmax)), '1A'),
     P(2, 2, r'若使用 (b) 中的透鏡，透鏡應放在甚麼位置？所成的像有甚麼性質？', r'If the lens in (b) is used, where should it be placed? What is the nature of the image?',
       r'在物體與屏幕的正中間（距物體 %s cm）（1A）\\實像、倒立、與物體同樣大小（1A）' % g(Dd / 2), r'midway between the object and the screen (%s cm from the object) (1A)\\real, inverted, same size as the object (1A)' % g(Dd / 2), '1A+1A')]))

# ISQ11 易：太陽像
f = 15
Q.append(sq(1,
    r'一名學生把一塊焦距為 %d cm 的凸透鏡對準太陽，在透鏡後的紙上得到一個細小而非常光亮的光點，不久紙便燒焦。' % f,
    r'A student points a convex lens of focal length %d cm towards the Sun and obtains a tiny, very bright spot on a piece of paper behind the lens. Soon the paper is scorched.' % f,
    [P(1, 1, r'紙與透鏡相距多少？', r'How far is the paper from the lens?',
       r'%d cm（在主焦點上）' % f, r'%d cm (at the principal focus)' % f, '1A'),
     P(2, 2, r'這個光點是太陽的像。寫出這個像的性質。', r'The spot is an image of the Sun. State the nature of this image.',
       r'實像、倒立（1A）\\縮小（1A）', r'real, inverted (1A)\\diminished (1A)', '1A+1A'),
     P(1, 1, r'解釋為何紙會燒焦。', r'Explain why the paper is scorched.',
       r'透鏡把射到它上面的陽光的能量會聚在紙上很細小的面積，單位面積的能量很大，令紙的溫度升得很高。', r'The lens concentrates the energy of the sunlight falling on it onto a very small area of the paper, so the energy per unit area is large and the paper becomes very hot.', '1A')]))

# ISQ12 中：物體由 50 cm 移至 25 cm
f, u1, u2 = 20, 50, 25
v1, v2 = vimg(u1, f), vimg(u2, f)
Q.append(sq(2,
    r'一個物體放在焦距為 %d cm 的凸透鏡前 %d cm 處，屏幕上出現清晰的像。然後把物體移至距透鏡 %d cm 處。' % (f, u1, u2),
    r'An object is placed %d cm in front of a convex lens of focal length %d cm and a sharp image is formed on a screen. The object is then moved to %d cm from the lens.' % (u1, f, u2),
    [P(2, 2, r'分別計算物體在兩個位置時的像距。', r'Calculate the image distance for each of the two object positions.',
       r'$\dfrac{1}{%d}+\dfrac{1}{v_1}=\dfrac{1}{%d}$，$v_1=%s$ cm（1A）\\$\dfrac{1}{%d}+\dfrac{1}{v_2}=\dfrac{1}{%d}$，$v_2=%s$ cm（1A）' % (u1, f, sf(v1, 3), u2, f, g(v2)),
       r'$\dfrac{1}{%d}+\dfrac{1}{v_1}=\dfrac{1}{%d}$, $v_1=%s$ cm (1A)\\$\dfrac{1}{%d}+\dfrac{1}{v_2}=\dfrac{1}{%d}$, $v_2=%s$ cm (1A)' % (u1, f, sf(v1, 3), u2, f, g(v2)), '1A+1A'),
     P(2, 2, r'屏幕應向哪個方向移動多遠，才可再次得到清晰的像？', r'In which direction and by how much should the screen be moved to obtain a sharp image again?',
       r'移離透鏡（1A）\\$%s-%s=%s$ cm（1A）' % (g(v2), sf(v1, 3), sf(v2 - v1, 3)), r'away from the lens (1A)\\$%s-%s=%s$ cm (1A)' % (g(v2), sf(v1, 3), sf(v2 - v1, 3)), '1A+1A'),
     P(2, 2, r'像的大小怎樣改變？用放大率支持你的答案。', r'How does the size of the image change? Support your answer with the magnifications.',
       r'像變大（1A）\\放大率由 $\dfrac{%s}{%d}=%s$ 增至 $\dfrac{%s}{%d}=%s$（1A）' % (sf(v1, 3), u1, sf(v1 / u1, 2), g(v2), u2, g(v2 / u2)), r'The image becomes larger (1A)\\the magnification increases from $\dfrac{%s}{%d}=%s$ to $\dfrac{%s}{%d}=%s$ (1A)' % (sf(v1, 3), u1, sf(v1 / u1, 2), g(v2), u2, g(v2 / u2)), '1A+1A')]))

# ISQ13 中：字母 F 投影
Q.append(sq(2,
    r'下圖顯示一張印有字母「F」的幻燈片（從觀眾一方看）。這張幻燈片直接放入投影機（不作任何倒轉），投影機的鏡頭是一塊凸透鏡。',
    r'The figure shows a slide printed with the letter “F” (viewed from the audience side). The slide is put into a projector as it is (without turning it), and the lens of the projector is a convex lens.',
    [P(2, 2, r'描述觀眾在屏幕上看到的字母是怎樣的。', r'Describe what the letter on the screen looks like to the audience.',
       r'上下倒轉（1A）\\左右也倒轉，即整個字母轉了 $180^\circ$（1A）', r'upside down (1A)\\and reversed left to right, i.e. the letter is rotated through $180^\circ$ (1A)', '1A+1A'),
     P(2, 2, r'用一條經過光心的光線，解釋為何字母頂部的像出現在屏幕的底部。', r'Using a ray through the optical centre, explain why the image of the top of the letter appears at the bottom of the screen.',
       r'由字母頂部射向光心的光線不偏折，直線穿過透鏡（1M），所以在主軸下方到達屏幕，即像頂在屏幕底部（1A）。', r'A ray from the top of the letter towards the optical centre passes straight through the lens undeviated (1M), so it reaches the screen below the principal axis: the image of the top is at the bottom (1A).', '1M+1A'),
     P(1, 1, r'放映員應怎樣放入幻燈片，觀眾才會看到正常的「F」？', r'How should the projectionist put in the slide so that the audience sees a normal “F”?',
       r'把幻燈片轉 $180^\circ$（上下倒轉）後才放入。', r'Rotate the slide through $180^\circ$ (put it in upside down).', '1A')],
    **F2(letterF)))

# ISQ14 易：屏幕上縮小的像
Q.append(sq(1,
    r'在光具座上，一塊凸透鏡在屏幕上形成一個發光物體的清晰像。像的高度是物體的一半，如圖所示（不按比例）。',
    r'On an optical bench, a convex lens forms a sharp image of a luminous object on a screen. The image is half as tall as the object, as shown (not to scale).',
    [P(1, 1, r'這個像是實像還是虛像？解釋你的答案。', r'Is this image real or virtual? Explain your answer.',
       r'實像，因為它可以投射在屏幕上。', r'Real, because it can be formed on a screen.', '1A'),
     P(1, 1, r'物體在透鏡的甚麼位置？', r'Where is the object relative to the lens?',
       r'在 2F 以外（物距大於 $2f$）', r'beyond 2F (object distance greater than $2f$)', '1A'),
     P(1, 1, r'若物距為 45 cm，像距是多少？', r'If the object distance is 45 cm, what is the image distance?',
       r'$v=mu=0.5\times45=22.5$ cm', r'$v=mu=0.5\times45=22.5$ cm', '1A')],
    **F2(bench, dist=('$u$', '$v$'), img=0.45, xs=2.4)))

# ISQ15 難：放大鏡 4 倍
f, mm = 10, 4
u = f * (1 - 1 / mm)
v = mm * u
assert abs(1 / u - 1 / v - 1 / f) < 1e-12
Q.append(sq(3,
    r'一名學生想用一塊焦距為 %d cm 的凸透鏡觀察一枚郵票，並看到郵票被放大 %d 倍的正立像。' % (f, mm),
    r'A student wants to use a convex lens of focal length %d cm to look at a stamp and see an upright image magnified %d times.' % (f, mm),
    [P(1, 1, r'解釋為何郵票必須放在透鏡的焦點以內。', r'Explain why the stamp must be placed inside the focal point of the lens.',
       r'只有物距小於焦距時，凸透鏡才會形成正立的（虛）像。', r'A convex lens forms an upright (virtual) image only when the object distance is less than the focal length.', '1A'),
     P(3, 3, r'求郵票與透鏡之間的距離。', r'Find the distance between the stamp and the lens.',
       r'虛像，$v=-%du$（1M）\\$\dfrac{1}{u}+\dfrac{1}{-%du}=\dfrac{1}{%d}$（1M）\\$u=%s$ cm（1A）' % (mm, mm, f, g(u)), r'virtual image, $v=-%du$ (1M)\\$\dfrac{1}{u}+\dfrac{1}{-%du}=\dfrac{1}{%d}$ (1M)\\$u=%s$ cm (1A)' % (mm, mm, f, g(u)), '1M+1M+1A'),
     P(1, 1, r'像在哪裏？', r'Where is the image?',
       r'在郵票同一邊，距透鏡 %s cm。' % g(v), r'on the same side as the stamp, %s cm from the lens' % g(v), '1A')]))

# ISQ16 中：手機微距
f, u = 4.0, 8.0
v = vimg(u, f)
Q.append(sq(2,
    r'一部手機的微距鏡頭可視為一塊焦距為 %s mm 的凸透鏡。拍攝時，一隻小昆蟲在鏡頭前 %s mm 處，昆蟲的像清晰地落在感光器上。' % (sf(f, 2), sf(u, 2)),
    r'The macro lens of a mobile phone can be treated as a convex lens of focal length %s mm. When a photo is taken, a small insect is %s mm in front of the lens and its image falls sharply on the sensor.' % (sf(f, 2), sf(u, 2)),
    [P(1, 1, r'寫出感光器上的像的性質。', r'State the nature of the image on the sensor.',
       r'實像、倒立、與昆蟲同樣大小', r'real, inverted, same size as the insect', '1A'),
     P(1, 1, r'鏡頭與感光器相距多少？', r'How far is the lens from the sensor?',
       r'%s mm（$u=2f$，所以 $v=2f$）' % sf(v, 2), r'%s mm ($u=2f$, so $v=2f$)' % sf(v, 2), '1A'),
     P(2, 2, r'解釋為何這個鏡頭不能拍攝距鏡頭只有 3 mm 的物體。', r'Explain why this lens cannot photograph an object only 3 mm from it.',
       r'3 mm 小於焦距（1M），所成的是虛像，光線不會真正會聚在感光器上（1A）。', r'3 mm is less than the focal length (1M), so the image is virtual and the light does not actually converge on the sensor (1A).', '1M+1A')]))

# ISQ17 中：方格光線圖（虛像）
f, u, h = 4, 2, 1.5
v = vimg(u, f)
hi = h * (-v) / u
Q.append(sq(2,
    r'下圖按比例顯示一個放在凸透鏡焦點以內的物體。F 為主焦點，每一小格代表 1 cm。',
    r'The figure shows, to scale, an object placed inside the focal point of a convex lens. F is a principal focus and each small square represents 1 cm.',
    [P(3, 0, r'在圖中繪畫由物體頂端發出的兩條光線，從而找出並畫出物體的像。', r'In the figure, draw two rays from the top of the object, and hence locate and draw the image of the object.',
       r'平行於主軸的光線，折射後經過右方 F（1A）\\經光心直線前進的光線（1A）\\把兩條折射光線向後延長（虛線），在交點畫出正立的虛像（虛線箭咀）（1A）', r'a ray parallel to the axis, then through the right F (1A)\\a ray through the optical centre, undeviated (1A)\\extend the two refracted rays backwards (dashed) and draw the upright virtual image (dashed arrow) at their intersection (1A)', '1A+1A+1A'),
     P(2, 1, r'寫出像與透鏡的距離及像的高度。', r'State the distance of the image from the lens and the height of the image.',
       r'像距 $=%s$ cm（在物體同一邊）（接受 3.6–4.4 cm）（1A）\\像高 $=%s$ cm（接受 2.8–3.2 cm）（1A）' % (g(-v), g(hi)), r'image distance $=%s$ cm (on the same side as the object) (accept 3.6–4.4 cm) (1A)\\image height $=%s$ cm (accept 2.8–3.2 cm) (1A)' % (g(-v), g(hi)), '1A+1A')],
    fig=raydiag(f, u, h, k=0.45, xl=-3.15, xr=3.6, gridst=0.45, ylo=-1.8, yhi=1.8, rays=(), image=False, lensh=1.75)))

# ISQ18 難：兩塊透鏡比較
u, fA, fB = 30, 10, 25
vA, vB = vimg(u, fA), vimg(u, fB)
mA, mB = vA / u, vB / u
Q.append(sq(3,
    r'一個物體放在凸透鏡前 %d cm 處。先用焦距為 %d cm 的透鏡 A，再換上焦距為 %d cm 的透鏡 B（物體位置不變）。' % (u, fA, fB),
    r'An object is placed %d cm in front of a convex lens. Lens A of focal length %d cm is used first, and then it is replaced by lens B of focal length %d cm (the object stays in place).' % (u, fA, fB),
    [P(2, 2, r'求透鏡 A 所成像的像距及放大率。', r'Find the image distance and the magnification of the image formed by lens A.',
       r'$\dfrac{1}{%d}+\dfrac{1}{v}=\dfrac{1}{%d}$，$v=%s$ cm（1A）\\$m=\dfrac{%s}{%d}=%s$（1A）' % (u, fA, g(vA), g(vA), u, g(mA)), r'$\dfrac{1}{%d}+\dfrac{1}{v}=\dfrac{1}{%d}$, $v=%s$ cm (1A)\\$m=\dfrac{%s}{%d}=%s$ (1A)' % (u, fA, g(vA), g(vA), u, g(mA)), '1A+1A'),
     P(2, 2, r'求透鏡 B 所成像的像距及放大率。', r'Find the image distance and the magnification of the image formed by lens B.',
       r'$\dfrac{1}{%d}+\dfrac{1}{v}=\dfrac{1}{%d}$，$v=%s$ cm（1A）\\$m=\dfrac{%s}{%d}=%s$（1A）' % (u, fB, g(vB), g(vB), u, g(mB)), r'$\dfrac{1}{%d}+\dfrac{1}{v}=\dfrac{1}{%d}$, $v=%s$ cm (1A)\\$m=\dfrac{%s}{%d}=%s$ (1A)' % (u, fB, g(vB), g(vB), u, g(mB)), '1A+1A'),
     P(2, 2, r'兩個像都是實像嗎？B 所成的像是 A 所成的像的多少倍高？', r'Are both images real? How many times as tall as the image formed by A is the image formed by B?',
       r'都是實像（兩個像距都是正數／物距都大於焦距）（1A）\\$\dfrac{%s}{%s}=%s$ 倍（1A）' % (g(mB), g(mA), g(mB / mA)), r'Yes, both are real (both image distances are positive / $u>f$ in both cases) (1A)\\$\dfrac{%s}{%s}=%s$ times (1A)' % (g(mB), g(mA), g(mB / mA)), '1A+1A')]))

# ISQ19 中：同樣大小法量焦距
Dd = 64
Q.append(sq(2,
    r'一名學生用下圖的裝置量度一塊凸透鏡的焦距。燈泡照亮卡紙上一個箭咀形的孔，這個孔就是物體。',
    r'A student uses the set-up shown to measure the focal length of a convex lens. A bulb illuminates an arrow-shaped hole in a card; the hole acts as the object.',
    [P(3, 3, r'描述學生怎樣利用「像與物體同樣大小」的條件找出焦距。', r'Describe how the student can find the focal length using the condition that the image is the same size as the object.',
       r'移動透鏡及屏幕，直至屏幕上出現清晰的像（1A）\\調整位置直至像與孔同樣大小（可用尺量度像高與物高）（1A）\\量度物體與透鏡的距離 $u$，此時 $u=2f$，所以 $f=\dfrac{u}{2}$（1A）', r'Move the lens and the screen until a sharp image appears on the screen (1A)\\adjust until the image is the same size as the hole (compare heights with a ruler) (1A)\\measure the object distance $u$; now $u=2f$, so $f=\dfrac{u}{2}$ (1A)', '1A+1A+1A'),
     P(1, 1, r'像與物體同樣大小時，物體與屏幕相距 %d cm。求透鏡的焦距。' % Dd, r'When the image is the same size as the object, the object and screen are %d cm apart. Find the focal length of the lens.' % Dd,
       r'$4f=%d$ cm，$f=%s$ cm' % (Dd, g(Dd / 4)), r'$4f=%d$ cm, $f=%s$ cm' % (Dd, g(Dd / 4)), '1A'),
     P(1, 1, r'屏幕上的箭咀像與卡紙上的孔相比，方向有何不同？', r'How does the orientation of the arrow image on the screen compare with that of the hole?',
       r'像是倒立的（上下倒轉、左右倒轉）。', r'The image is inverted (upside down and reversed left to right).', '1A')],
    **F2(apparatus)))

# ISQ20 難：由像高求 u、f
ho, hi, v = 1.5, 4.5, 48
mg = hi / ho
u = v / mg
f = u * v / (u + v)
Q.append(sq(3,
    r'一個高 %s cm 的發光物體放在凸透鏡前，屏幕放在透鏡另一邊 %d cm 處時，屏幕上出現高 %s cm 的清晰像。' % (sf(ho, 2), v, sf(hi, 2)),
    r'A luminous object of height %s cm is placed in front of a convex lens. When a screen is placed %d cm on the other side of the lens, a sharp image of height %s cm appears on it.' % (sf(ho, 2), v, sf(hi, 2)),
    [P(1, 1, r'求像的放大率。', r'Find the magnification of the image.',
       r'$m=\dfrac{%s}{%s}=%s$' % (sf(hi, 2), sf(ho, 2), g(mg)), r'$m=\dfrac{%s}{%s}=%s$' % (sf(hi, 2), sf(ho, 2), g(mg)), '1A'),
     P(1, 1, r'求物距。', r'Find the object distance.',
       r'$u=\dfrac{v}{m}=\dfrac{%d}{%s}=%s$ cm' % (v, g(mg), g(u)), r'$u=\dfrac{v}{m}=\dfrac{%d}{%s}=%s$ cm' % (v, g(mg), g(u)), '1A'),
     P(2, 2, r'求透鏡的焦距。', r'Find the focal length of the lens.',
       r'$\dfrac{1}{%s}+\dfrac{1}{%d}=\dfrac{1}{f}$（1M）\\$f=%s$ cm（1A）' % (g(u), v, g(f)), r'$\dfrac{1}{%s}+\dfrac{1}{%d}=\dfrac{1}{f}$ (1M)\\$f=%s$ cm (1A)' % (g(u), v, g(f)), '1M+1A'),
     P(1, 1, r'要在屏幕上得到與物體同樣大小的像，物體和屏幕應分別距透鏡多遠？', r'To obtain an image of the same size as the object on the screen, how far from the lens should the object and the screen each be?',
       r'都是 $2f=%s$ cm' % g(2 * f), r'both $2f=%s$ cm' % g(2 * f), '1A')]))

# =====================================================================
# rays：SQ（10）
# =====================================================================
T = 'rays'

# RSQ1 易：光由右方射來
fk = 1.6
D = Fig().axis(-4.6, 4.8).lens(0, 1.6).foci(fk, two=False, rpos='above left')
D.ray(4.4, 1.2, 0, 1.2).node(4.4, 1.2, '(1)', 'right')
D.ray(3.0, 0.7, 0, -0.8, at=0.25).node(3.0, 0.7, '(2)', 'above right', 'inner sep=1pt')
D.ray(4.4, -1.2, 0, 0).node(4.4, -1.2, '(3)', 'right')
Q.append(sq(1,
    r'三條光線 (1)、(2)、(3) 由右方射向一塊凸透鏡，如圖所示。F 為主焦點。光線 (1) 平行於主軸；光線 (2) 經過右方的 F；光線 (3) 射向光心。',
    r'Three rays (1), (2) and (3) travel from the right towards a convex lens as shown. F is a principal focus. Ray (1) is parallel to the principal axis; ray (2) passes through the F on the right; ray (3) travels towards the optical centre.',
    [P(1, 0, r'在圖中完成光線 (1) 離開透鏡後的路徑。', r'In the figure, complete the path of ray (1) after leaving the lens.',
       r'經過左方的 F', r'passes through the F on the left', '1A'),
     P(1, 0, r'在圖中完成光線 (2) 離開透鏡後的路徑。', r'In the figure, complete the path of ray (2) after leaving the lens.',
       r'由透鏡上與它相交的一點（主軸下方）平行於主軸向左前進', r'travels to the left parallel to the axis, starting from the point where it meets the lens (below the axis)', '1A'),
     P(1, 0, r'在圖中完成光線 (3) 離開透鏡後的路徑。', r'In the figure, complete the path of ray (3) after leaving the lens.',
       r'沿原來方向直線穿過透鏡（向左上方前進）', r'continues straight in its original direction (towards the upper left)', '1A'),
     P(1, 1, r'為何光線 (1) 經過的是左方而不是右方的 F？', r'Why does ray (1) pass through the F on the left rather than the one on the right?',
       r'平行光線折射後經過透鏡「另一邊」的主焦點；光線由右方射來，另一邊就是左方。', r'A parallel ray passes through the principal focus on the other side of the lens; since the ray comes from the right, the other side is the left.', '1A')],
    fig=D.out()))

# RSQ2 易：平行光束會聚
f = 12
D = Fig().axis(-3.2, 5.2).lens(0, 1.4)
for y in (0.8, 0.0, -0.8):
    D.ray(-3.0, y, 0, y)
    if y:
        D.ray(0, y, 3.0, 0, at=0.55)
        D.line(3.0, 0, 4.4, -y * 1.4 / 3.0, opt='thick')
D.ray(0, 0, 4.8, 0, at=0.4)
D.dot(3.0, 0, 'X', 'above')
D.dimh(0, 3.0, -1.55, '%d cm' % f)
Q.append(sq(1,
    r'一束平行於主軸的光射向一塊凸透鏡，折射後會聚於主軸上的 X 點，如圖所示。',
    r'A beam of light parallel to the principal axis strikes a convex lens and converges to point X on the axis after refraction, as shown.',
    [P(1, 1, r'X 點稱為甚麼？', r'What is point X called?',
       r'（透鏡的）主焦點', r'the principal focus (of the lens)', '1A'),
     P(2, 2, r'甚麼是焦距？寫出這塊透鏡的焦距。', r'What is meant by the focal length? State the focal length of this lens.',
       r'光心與主焦點之間的距離（1A）\\%d cm（1A）' % f, r'the distance between the optical centre and the principal focus (1A)\\%d cm (1A)' % f, '1A+1A'),
     P(1, 1, r'若光束改由右方平行於主軸射向透鏡，光束會會聚於哪裏？', r'If the beam instead travels from the right parallel to the axis, where does it converge?',
       r'透鏡左方、距光心 %d cm 的主焦點' % f, r'at the principal focus on the left of the lens, %d cm from the optical centre' % f, '1A')],
    fig=D.out()))

# RSQ3 中：倒置物體（方格）
f, u, h = 2, 3, -1
v = vimg(u, f)
hi = -h * v / u
Q.append(sq(2,
    r'下圖按比例顯示一個豎立在主軸下方、箭咀向下的物體，以及一塊凸透鏡和它的主焦點 F。每一小格代表 1 cm。',
    r'The figure shows, to scale, an object standing below the principal axis with its arrowhead pointing downwards, together with a convex lens and its principal foci F. Each small square represents 1 cm.',
    [P(1, 0, r'在圖中繪畫由物體箭咀尖端發出、平行於主軸的光線經透鏡後的路徑。', r'In the figure, draw the path of a ray from the tip of the object travelling parallel to the principal axis.',
       r'在主軸下方平行射向透鏡，折射後向上斜經過右方的 F', r'parallel to the axis below it, then sloping upwards through the right-hand F', '1A'),
     P(1, 0, r'在圖中繪畫由箭咀尖端射向光心的光線的路徑。', r'In the figure, draw the path of the ray from the tip travelling towards the optical centre.',
       r'直線穿過光心', r'a straight line through the optical centre', '1A'),
     P(3, 2, r'由此畫出像，並寫出像距、像高及像的箭咀指向。', r'Hence draw the image and state the image distance, the image height and the direction in which the image points.',
       r'像距 $=%s$ cm（1A）\\像高 $=%s$ cm（1A）\\像在主軸上方，箭咀向上（相對於物體是倒立的）（1A）' % (g(v), g(hi)), r'image distance $=%s$ cm (1A)\\image height $=%s$ cm (1A)\\the image is above the axis, pointing upwards (inverted relative to the object) (1A)' % (g(v), g(hi)), '1A+1A+1A')],
    fig=raydiag(f, u, h, k=0.45, xl=-1.8, xr=3.6, gridst=0.45, ylo=-1.35, yhi=1.35, rays=(), image=False, lensh=1.3)))

# RSQ4 中：射燈
f, k = 8, 0.3
u2 = f + 2
v2 = vimg(u2, f)
D = Fig().axis(-3.8, 4.2).lens(0, 1.3).tick(f * k, 'F').tick(-f * k, None)
D.add(bulb(-f * k, 0.0, 0.55))
D.node(-f * k, -0.58, 'F', 'below', 'inner sep=1pt')
D.ray(-f * k + 0.3, 0.2, 0, 0.95).ray(-f * k + 0.3, -0.2, 0, -0.95)
Q.append(sq(2,
    r'一盞射燈內有一個細小燈泡及一塊焦距為 %d cm 的凸透鏡。燈泡放在透鏡的主焦點 F 上，如圖所示。' % f,
    r'A spotlight contains a small bulb and a convex lens of focal length %d cm. The bulb is placed at the principal focus F of the lens, as shown.' % f,
    [P(2, 2, r'描述光線離開透鏡後的情況，並以特殊光線的規則解釋。', r'Describe the light after it leaves the lens, and explain using the rules of special rays.',
       r'光線平行於主軸射出（成平行光束）（1A）\\經過主焦點射向透鏡的光線折射後平行於主軸（1A）', r'The rays emerge parallel to the principal axis (a parallel beam) (1A)\\rays passing through the principal focus emerge parallel to the axis after refraction (1A)', '1A+1A'),
     P(2, 2, r'把燈泡移離透鏡 2 cm。光線離開透鏡後會怎樣？求光線會聚點與透鏡的距離。', r'The bulb is moved 2 cm farther from the lens. What happens to the rays after they leave the lens? Find the distance of the meeting point of the rays from the lens.',
       r'光線會聚（於透鏡另一邊的一點）（1A）\\$\dfrac{1}{%d}+\dfrac{1}{v}=\dfrac{1}{%d}$，$v=%s$ cm（1A）' % (u2, f, g(v2)), r'The rays converge (to a point on the other side) (1A)\\$\dfrac{1}{%d}+\dfrac{1}{v}=\dfrac{1}{%d}$, $v=%s$ cm (1A)' % (u2, f, g(v2)), '1A+1A'),
     P(1, 1, r'若改為把燈泡由 F 移近透鏡少許，光線離開透鏡後會怎樣？', r'If instead the bulb is moved a little closer to the lens from F, what happens to the rays after they leave the lens?',
       r'光線發散（但比沒有透鏡時發散得少）', r'The rays diverge (though less than without the lens)', '1A')],
    fig=D.out()))

# RSQ5 難：經 F 光線決定像高
ho, u, f = 2.0, 15, 5
yl = ho * f / (u - f)
v = vimg(u, f)
k = 0.35
D = Fig().grid(-5.6, 3.5, -1.4, 1.05, k).axis(-5.6, 3.5).lens(0, 1.05)
D.foci(f * k, two=False)
D.obj(-u * k, ho * k)
D.ray(-u * k, ho * k, 0, -yl * k)
Q.append(sq(3,
    r'下圖按比例顯示一個高 %s cm 的物體放在一塊焦距為 %d cm 的凸透鏡前 %d cm 處。每一小格代表 1 cm。圖中已畫出由物體頂端發出、經過左方主焦點 F 射到透鏡的光線。' % (sf(ho, 2), f, u),
    r'The figure shows, to scale, an object of height %s cm placed %d cm in front of a convex lens of focal length %d cm. Each small square represents 1 cm. A ray from the top of the object passing through the left principal focus F to the lens has been drawn.' % (sf(ho, 2), u, f),
    [P(1, 0, r'在圖中完成這條光線離開透鏡後的路徑。', r'In the figure, complete the path of this ray after it leaves the lens.',
       r'在主軸下方 %s cm 處平行於主軸前進' % sf(yl, 2), r'travels parallel to the axis, %s cm below it' % sf(yl, 2), '1A'),
     P(2, 2, r'不用畫其他光線，解釋為何像的高度必定是 %s cm。' % sf(yl, 2), r'Without drawing any other rays, explain why the height of the image must be %s cm.' % sf(yl, 2),
       r'由物頂發出的所有光線都會經過像頂，所以像頂在這條折射光線上（1M）。這條光線在主軸下方 %s cm 處平行前進，而像豎立在主軸上，所以像高 $=%s$ cm（1A）。' % (sf(yl, 2), sf(yl, 2)), r'All rays from the top of the object pass through the top of the image, so the image top lies on this refracted ray (1M). The ray travels parallel to the axis %s cm below it, and the image stands on the axis, so the image height $=%s$ cm (1A).' % (sf(yl, 2), sf(yl, 2)), '1M+1A'),
     P(2, 2, r'由此求像的放大率及像距。', r'Hence find the magnification and the image distance.',
       r'$m=\dfrac{%s}{%s}=%s$（1A）\\$v=mu=%s\times%d=%s$ cm（1A）' % (sf(yl, 2), sf(ho, 2), sf(yl / ho, 2), sf(yl / ho, 2), u, sf(v, 2)), r'$m=\dfrac{%s}{%s}=%s$ (1A)\\$v=mu=%s\times%d=%s$ cm (1A)' % (sf(yl, 2), sf(ho, 2), sf(yl / ho, 2), sf(yl / ho, 2), u, sf(v, 2)), '1A+1A')],
    fig=D.out()))
assert abs(v - (yl / ho) * u) < 1e-9

# RSQ6 難：平行光束光斑大小
W, f = 4.0, 10
d15 = W * (15 - f) / f
x4 = f + f
D = Fig().axis(-1.95, 6.2).lens(0, 1.3)
D.tick(2.0, 'F')
for y in (0.8, -0.8):
    D.ray(-2.4, y, 0, y)
    D.ray(0, y, 2.0, 0, at=0.55)
    D.line(2.0, 0, 5.4, -y * 3.4 / 2.0, opt='thick')
D.add(r'\draw[line width=2pt] (4.4,-1.5) -- (4.4,1.5);')
D.add(r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (-1.9,-0.8) -- (-1.9,0.8) node[midway,left] {%s cm};' % sf(W, 2))
Q.append(sq(3,
    r'一束闊 %s cm、平行於主軸的光射向一塊焦距為 %d cm 的凸透鏡。一塊屏幕垂直於主軸放在透鏡後方，屏幕上出現一個圓形光斑，如圖所示（不按比例）。' % (sf(W, 2), f),
    r'A beam of light %s cm wide and parallel to the principal axis strikes a convex lens of focal length %d cm. A screen perpendicular to the axis is placed behind the lens and a circular patch of light appears on it, as shown (not to scale).' % (sf(W, 2), f),
    [P(1, 1, r'屏幕應放在距透鏡多遠，光斑才會最細小？', r'How far from the lens should the screen be placed for the patch to be the smallest?',
       r'%d cm（主焦點）' % f, r'%d cm (at the principal focus)' % f, '1A'),
     P(2, 2, r'屏幕放在距透鏡 15 cm 處。求光斑的直徑。', r'The screen is placed 15 cm from the lens. Find the diameter of the patch.',
       r'光線經過 F 後發散，由相似三角形：$\dfrac{d}{%s}=\dfrac{15-%d}{%d}$（1M）\\$d=%s$ cm（1A）' % (sf(W, 2), f, f, sf(d15, 2)), r'The rays diverge after F. By similar triangles: $\dfrac{d}{%s}=\dfrac{15-%d}{%d}$ (1M)\\$d=%s$ cm (1A)' % (sf(W, 2), f, f, sf(d15, 2)), '1M+1A'),
     P(2, 2, r'除了緊貼透鏡的位置外，屏幕放在距透鏡多遠時，光斑的直徑與光束的闊度相同？', r'Apart from a position right next to the lens, how far from the lens should the screen be for the patch to have the same diameter as the width of the beam?',
       r'$\dfrac{x-%d}{%d}=1$（1M）\\$x=%d$ cm（即 $2f$）（1A）' % (f, f, x4), r'$\dfrac{x-%d}{%d}=1$ (1M)\\$x=%d$ cm (i.e. $2f$) (1A)' % (f, f, x4), '1M+1A')],
    fig=D.out()))

# RSQ7 中：點光源在 2F 以外（3f）
D = Fig().axis(-4.5, 3.9).lens(0, 1.4).foci(1.3)
D.dot(-3.9, 0, 'S', 'above')
D.ray(-3.9, 0, 0, 1.2).ray(-3.9, 0, 0, 0.5)
Q.append(sq(2,
    r'一個細小的點光源 S 放在凸透鏡的主軸上，與透鏡相距三倍焦距（即在 2F 以外），如圖所示。F 為主焦點。',
    r'A small point source S is placed on the principal axis of a convex lens, at a distance of three times the focal length from the lens (i.e. beyond 2F), as shown. F is a principal focus.',
    [P(2, 2, r'在圖中完成兩條光線離開透鏡後的路徑，並說明它們在哪裏相交。', r'In the figure, complete the paths of the two rays after they leave the lens, and state where they meet.',
       r'兩條光線向主軸會聚（1A）\\相交於右方的 F 與 2F 之間（物體在 2F 以外時，像在 F 與 2F 之間）（1A）', r'Both rays converge towards the axis (1A)\\they meet between F and 2F on the right (for an object beyond 2F, the image is between F and 2F) (1A)', '1A+1A'),
     P(1, 1, r'把 S 移至 F 與 2F 之間。光線會在哪裏相交？', r'S is moved to a point between F and 2F. Where will the rays meet?',
       r'在透鏡右方 2F 以外', r'beyond 2F on the right of the lens', '1A'),
     P(1, 1, r'把 S 移至左方的 F。光線離開透鏡後會怎樣？', r'S is moved to the F on the left. What happens to the rays after they leave the lens?',
       r'平行於主軸射出，不會相交', r'They emerge parallel to the axis and never meet', '1A')],
    fig=D.out()))

# RSQ8 難：由屏幕上的光點求焦距
y0, L, y1 = 3.0, 30, -1.5
f = L * y0 / (y0 - y1)
y2 = 1.5
yb = y2 - y2 * L / f
D = Fig().axis(-2.6, 5.6).lens(0, 1.5)
D.ray(-2.4, 1.2, 0, 1.2).ray(0, 1.2, 4.8, -0.6, at=0.45)
D.add(r'\draw[line width=2pt] (4.8,-1.5) -- (4.8,1.5);')
D.dot(4.8, -0.6, 'P', 'right')
D.add(r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (-1.6,0) -- (-1.6,1.2) node[midway,left] {%s cm};' % sf(y0, 2))
D.add(r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (5.3,0) -- (5.3,-0.6) node[midway,right] {%s cm};' % sf(-y1, 2))
D.dimh(0, 4.8, -1.85, '%d cm' % L)
Q.append(sq(3,
    r'一條在主軸上方 %s cm、平行於主軸的光線射向一塊凸透鏡，折射後射到透鏡後方 %d cm 的屏幕上的 P 點，P 在主軸下方 %s cm，如圖所示（不按比例）。' % (sf(y0, 2), L, sf(-y1, 2)),
    r'A ray parallel to the principal axis and %s cm above it strikes a convex lens. After refraction it hits point P on a screen %d cm behind the lens; P is %s cm below the axis, as shown (not to scale).' % (sf(y0, 2), L, sf(-y1, 2)),
    [P(2, 2, r'證明透鏡的焦距是 %s cm。' % g(f), r'Show that the focal length of the lens is %s cm.' % g(f),
       r'折射光線經過主焦點，即光線與主軸的交點（1M）\\由相似三角形：$\dfrac{f}{%s}=\dfrac{%d-f}{%s}$，$f=%s$ cm（1A）' % (sf(y0, 2), L, sf(-y1, 2), g(f)), r'The refracted ray passes through the principal focus, where it crosses the axis (1M)\\by similar triangles: $\dfrac{f}{%s}=\dfrac{%d-f}{%s}$, $f=%s$ cm (1A)' % (sf(y0, 2), L, sf(-y1, 2), g(f)), '1M+1A'),
     P(2, 2, r'另一條在主軸上方 %s cm、平行於主軸的光線射向同一透鏡。求它射到屏幕上的位置。' % sf(y2, 2), r'Another ray parallel to the axis and %s cm above it strikes the same lens. Find where it hits the screen.' % sf(y2, 2),
       r'它也經過 $x=%s$ cm 的主焦點，$\dfrac{y}{%s}=\dfrac{%d-%s}{%s}$（1M）\\在主軸下方 %s cm（1A）' % (g(f), sf(y2, 2), L, g(f), g(f), sf(-yb, 2)), r'It also passes through the principal focus at $x=%s$ cm: $\dfrac{y}{%s}=\dfrac{%d-%s}{%s}$ (1M)\\%s cm below the axis (1A)' % (g(f), sf(y2, 2), L, g(f), g(f), sf(-yb, 2)), '1M+1A'),
     P(1, 1, r'為何兩條光線都經過主軸上的同一點？', r'Why do both rays pass through the same point on the axis?',
       r'所有平行於主軸的光線經凸透鏡折射後都會聚於同一個主焦點。', r'All rays parallel to the principal axis converge to the same principal focus after refraction by a convex lens.', '1A')],
    fig=D.out()))
assert abs(f - 20) < 1e-9

# RSQ9 中：學生畫錯的光線圖
fk, uk, hk = 1.6, 2.4, 0.8
D = Fig().axis(-3.6, 5.4).lens(0, 1.4).foci(fk, rpos='below left')
D.obj(-uk, hk)
D.ray(-uk, hk, 0, hk).ray(0, hk, 4.8, hk - hk / fk * 4.8, at=0.5)
D.node(4.8, hk - hk / fk * 4.8, '(1)', 'right')
D.ray(-uk, hk, 0, 0).ray(0, 0, 4.8, 0.35, at=0.5)
D.node(4.8, 0.35, '(2)', 'right')
f, u = 10, 15
v = vimg(u, f)
Q.append(sq(2,
    r'一名學生為放在凸透鏡前的物體畫光線圖，如下圖所示。F 為主焦點。光線 (1) 平行於主軸射向透鏡；光線 (2) 射向光心。',
    r'A student draws a ray diagram for an object in front of a convex lens, as shown. F is a principal focus. Ray (1) travels parallel to the axis towards the lens; ray (2) travels towards the optical centre.',
    [P(2, 2, r'哪一條光線畫錯了？解釋你的答案。', r'Which ray is drawn wrongly? Explain your answer.',
       r'光線 (2)（1A）\\經過光心的光線不會偏折，但圖中光線 (2) 在光心處改變了方向（1A）', r'Ray (2) (1A)\\a ray through the optical centre is undeviated, but in the figure ray (2) changes direction at the optical centre (1A)', '1A+1A'),
     P(1, 1, r'光線 (2) 離開透鏡後應怎樣前進？', r'How should ray (2) travel after leaving the lens?',
       r'沿原來方向直線前進（向右下方）', r'straight on in its original direction (downwards to the right)', '1A'),
     P(2, 2, r'若焦距為 %d cm，物距為 %d cm，求像距，並寫出像的性質。' % (f, u), r'If the focal length is %d cm and the object distance is %d cm, find the image distance and state the nature of the image.' % (f, u),
       r'$\dfrac{1}{%d}+\dfrac{1}{v}=\dfrac{1}{%d}$，$v=%s$ cm（1A）\\實像、倒立、放大（1A）' % (u, f, g(v)), r'$\dfrac{1}{%d}+\dfrac{1}{v}=\dfrac{1}{%d}$, $v=%s$ cm (1A)\\real, inverted, magnified (1A)' % (u, f, g(v)), '1A+1A')],
    fig=D.out()))

# RSQ10 中：焦點內物體（方格）
f, u, h = 3, 2, 1
v = vimg(u, f)
Q.append(sq(2,
    r'下圖按比例顯示一個放在凸透鏡焦點以內的物體。F 為主焦點，每一小格代表 1 cm。',
    r'The figure shows, to scale, an object placed inside the focal point of a convex lens. F is a principal focus and each small square represents 1 cm.',
    [P(2, 0, r'在圖中繪畫由物體頂端發出的兩條特殊光線經透鏡後的路徑。', r'In the figure, draw the paths of two special rays from the top of the object after passing through the lens.',
       r'平行於主軸的光線，折射後經過右方的 F（1A）\\經光心直線前進的光線（1A）', r'a ray parallel to the axis, then through the right F (1A)\\a ray through the optical centre, undeviated (1A)', '1A+1A'),
     P(1, 1, r'解釋為何兩條折射光線在透鏡右方不會相交。', r'Explain why the two refracted rays do not meet on the right of the lens.',
       r'兩條折射光線在透鏡右方互相發散（經光心的光線比經 F 的光線向下傾斜得少）。', r'The two refracted rays diverge from each other on the right (the ray through the centre slopes down less steeply than the ray through F).', '1A'),
     P(1, 1, r'怎樣找出像的位置？寫出像距。', r'How is the position of the image found? State the image distance.',
       r'把兩條折射光線向後延長（虛線），交點就是像頂；像距 $=%s$ cm（在物體同一邊）' % g(-v), r'Extend the two refracted rays backwards (dashed lines); they meet at the image top. Image distance $=%s$ cm (on the same side as the object)' % g(-v), '1A'),
     P(1, 1, r'為何這個像不能投射在屏幕上？', r'Why can this image not be formed on a screen?',
       r'光線並沒有真正經過像的位置（只是反向延長線相交），所以是虛像。', r'Light does not actually pass through the image position (only the backward extensions meet), so the image is virtual.', '1A')],
    fig=raydiag(f, u, h, k=0.45, xl=-3.15, xr=3.6, gridst=0.45, ylo=-1.8, yhi=1.8, rays=(), image=False, lensh=1.75)))

# =====================================================================
# image：S（13）
# =====================================================================
T = 'image'

# IS1 易
u, v = 25, 100
Q.append(s(1, 2, 2,
    r'一塊凸透鏡把一個距透鏡 %d cm 的物體的像投射在透鏡另一邊 %d cm 的屏幕上。求像的放大率。' % (u, v),
    r'A convex lens projects an image of an object %d cm from the lens onto a screen %d cm on the other side. Find the magnification of the image.' % (u, v),
    r'$m=\dfrac{v}{u}$（1M）$=\dfrac{%d}{%d}=%s$（1A）' % (v, u, g(v / u)),
    r'$m=\dfrac{v}{u}$ (1M) $=\dfrac{%d}{%d}=%s$ (1A)' % (v, u, g(v / u))))

# IS2 易
ho, mg = 3.0, 0.4
Q.append(s(1, 2, 2,
    r'一個高 %s cm 的物體經凸透鏡形成一個倒立的實像，放大率為 %s。求像的高度。' % (sf(ho, 2), sf(mg, 1)),
    r'An object of height %s cm forms an inverted real image through a convex lens. The magnification is %s. Find the height of the image.' % (sf(ho, 2), sf(mg, 1)),
    r'像高 $=m\times$ 物高（1M）$=%s\times%s=%s$ cm（1A）' % (sf(mg, 1), sf(ho, 2), sf(mg * ho, 2)),
    r'image height $=m\times$ object height (1M) $=%s\times%s=%s$ cm (1A)' % (sf(mg, 1), sf(ho, 2), sf(mg * ho, 2))))

# IS3 易
Dd = 56
Q.append(s(1, 2, 2,
    r'一塊凸透鏡在屏幕上形成一個與物體同樣大小的清晰像，物體與屏幕相距 %d cm。求透鏡的焦距。' % Dd,
    r'A convex lens forms a sharp image of the same size as the object on a screen. The object and the screen are %d cm apart. Find the focal length of the lens.' % Dd,
    r'同樣大小時 $u=v=2f$，所以 $4f=%d$ cm（1M）\\$f=%s$ cm（1A）' % (Dd, g(Dd / 4)),
    r'For the same size, $u=v=2f$, so $4f=%d$ cm (1M)\\$f=%s$ cm (1A)' % (Dd, g(Dd / 4))))

# IS4 易
lo, li = 2.0, 7.5
Q.append(s(1, 2, 2,
    r'一名學生用放大鏡觀察一隻長 %s mm 的螞蟻，看到的像長 %s mm。求像的放大率，並寫出像是正立還是倒立。' % (sf(lo, 2), sf(li, 2)),
    r'A student looks at an ant %s mm long through a magnifying glass and sees an image %s mm long. Find the magnification and state whether the image is upright or inverted.' % (sf(lo, 2), sf(li, 2)),
    r'$m=\dfrac{%s}{%s}=%s$（1A）\\正立（放大鏡成正立虛像）（1A）' % (sf(li, 2), sf(lo, 2), sf(li / lo, 3)),
    r'$m=\dfrac{%s}{%s}=%s$ (1A)\\upright (a magnifying glass forms an upright virtual image) (1A)' % (sf(li, 2), sf(lo, 2), sf(li / lo, 3))))

# IS5 易
mg, u = 2.5, 4.0
Q.append(s(1, 2, 2,
    r'一塊放大鏡形成一個正立的像，放大率為 %s。物體距透鏡 %s cm。像距透鏡多遠？像在透鏡哪一邊？' % (sf(mg, 2), sf(u, 2)),
    r'A magnifying glass forms an upright image with magnification %s. The object is %s cm from the lens. How far is the image from the lens, and on which side is it?' % (sf(mg, 2), sf(u, 2)),
    r'$v=mu=%s\times%s=%s$ cm（1A）\\與物體在透鏡同一邊（虛像）（1A）' % (sf(mg, 2), sf(u, 2), sf(mg * u, 2)),
    r'$v=mu=%s\times%s=%s$ cm (1A)\\on the same side of the lens as the object (virtual image) (1A)' % (sf(mg, 2), sf(u, 2), sf(mg * u, 2))))

# IS6 中：投影機
wo, wi, u = 24, 1.2, 8.0
mg = wi * 1000 / wo
v = mg * u / 100
Q.append(s(2, 3, 3,
    r'一部投影機把一張闊 %d mm 的幻燈片投射到屏幕上，像闊 %s m。幻燈片距鏡頭 %s cm。求 (a) 放大率；(b) 鏡頭與屏幕之間的距離。' % (wo, sf(wi, 2), sf(u, 2)),
    r'A projector projects a slide %d mm wide onto a screen, where the image is %s m wide. The slide is %s cm from the lens. Find (a) the magnification; (b) the distance between the lens and the screen.' % (wo, sf(wi, 2), sf(u, 2)),
    r'(a) $m=\dfrac{%s\text{ mm}}{%d\text{ mm}}$（1M）$=%s$（1A）\\(b) $v=mu=%s\times%s=%s$ cm $=%s$ m（1A）' % (g(wi * 1000), wo, g(mg), g(mg), sf(u, 2), g(mg * u), sf(v, 2)),
    r'(a) $m=\dfrac{%s\text{ mm}}{%d\text{ mm}}$ (1M) $=%s$ (1A)\\(b) $v=mu=%s\times%s=%s$ cm $=%s$ m (1A)' % (g(wi * 1000), wo, g(mg), g(mg), sf(u, 2), g(mg * u), sf(v, 2))))

# IS7 中：相機
H, u, hi = 1.70, 5.0, 17
mg = hi / 1000 / H
v = mg * u * 1000
Q.append(s(2, 3, 3,
    r'一名身高 %s m 的人站在相機前 %s m 處，他在感光器上的像高 %d mm。求 (a) 像的放大率；(b) 鏡頭與感光器之間的距離（以 mm 表示）。' % (sf(H, 3), sf(u, 2), hi),
    r'A person %s m tall stands %s m in front of a camera. His image on the sensor is %d mm tall. Find (a) the magnification of the image; (b) the distance between the lens and the sensor in mm.' % (sf(H, 3), sf(u, 2), hi),
    r'(a) $m=\dfrac{%d\times10^{-3}}{%s}$（1M）$=%s$（1A）\\(b) $v=mu=%s\times%s\text{ m}=%s$ mm（1A）' % (hi, sf(H, 3), sf(mg, 2), sf(mg, 2), sf(u, 2), sf(v, 2)),
    r'(a) $m=\dfrac{%d\times10^{-3}}{%s}$ (1M) $=%s$ (1A)\\(b) $v=mu=%s\times%s\text{ m}=%s$ mm (1A)' % (hi, sf(H, 3), sf(mg, 2), sf(mg, 2), sf(u, 2), sf(v, 2))))

# IS8 中：u = 2f 物像距離
f, ho = 12.5, 4.0
Q.append(s(2, 2, 2,
    r'一個高 %s cm 的物體放在焦距為 %s cm 的凸透鏡前 %s cm 處。求物體與像之間的距離，並寫出像的高度。' % (sf(ho, 2), sf(f, 3), g(2 * f)),
    r'An object of height %s cm is placed %s cm in front of a convex lens of focal length %s cm. Find the distance between the object and the image, and state the height of the image.' % (sf(ho, 2), g(2 * f), sf(f, 3)),
    r'$u=2f$，所以 $v=2f=%s$ cm，物像距離 $=%s+%s=%s$ cm（1A）\\像高 $=%s$ cm（同樣大小）（1A）' % (g(2 * f), g(2 * f), g(2 * f), g(4 * f), sf(ho, 2)),
    r'$u=2f$, so $v=2f=%s$ cm; object–image distance $=%s+%s=%s$ cm (1A)\\image height $=%s$ cm (same size) (1A)' % (g(2 * f), g(2 * f), g(2 * f), g(4 * f), sf(ho, 2))))

# IS9 中：透鏡公式及放大率
f, u = 10, 14
v = vimg(u, f)
Q.append(s(2, 3, 3,
    r'一個物體放在焦距為 %d cm 的凸透鏡前 %d cm 處。求像距及像的放大率。' % (f, u),
    r'An object is placed %d cm in front of a convex lens of focal length %d cm. Find the image distance and the magnification of the image.' % (u, f),
    r'$\dfrac{1}{%d}+\dfrac{1}{v}=\dfrac{1}{%d}$（1M）\\$v=%s$ cm（1A）\\$m=\dfrac{%s}{%d}=%s$（1A）' % (u, f, g(v), g(v), u, g(v / u)),
    r'$\dfrac{1}{%d}+\dfrac{1}{v}=\dfrac{1}{%d}$ (1M)\\$v=%s$ cm (1A)\\$m=\dfrac{%s}{%d}=%s$ (1A)' % (u, f, g(v), g(v), u, g(v / u))))

# IS10 中：虛像
f, u, ho = 12, 8, 1.5
v = vimg(u, f)
mg = -v / u
Q.append(s(2, 3, 3,
    r'一個高 %s cm 的物體放在焦距為 %d cm 的凸透鏡前 %d cm 處。求像距及像的高度。' % (sf(ho, 2), f, u),
    r'An object of height %s cm is placed %d cm in front of a convex lens of focal length %d cm. Find the image distance and the height of the image.' % (sf(ho, 2), u, f),
    r'$\dfrac{1}{%d}+\dfrac{1}{v}=\dfrac{1}{%d}$，$v=%s$ cm（虛像，在物體同一邊）（1M+1A）\\$m=\dfrac{%s}{%d}=%s$，像高 $=%s$ cm（1A）' % (u, f, g(v), g(-v), u, g(mg), sf(mg * ho, 2)),
    r'$\dfrac{1}{%d}+\dfrac{1}{v}=\dfrac{1}{%d}$, $v=%s$ cm (virtual, on the same side as the object) (1M+1A)\\$m=\dfrac{%s}{%d}=%s$, image height $=%s$ cm (1A)' % (u, f, g(v), g(-v), u, g(mg), sf(mg * ho, 2))))

# IS11 中：m = 4，物屏距離 75 cm
mg, Dd = 4, 75
u = Dd / (mg + 1)
v = mg * u
Q.append(s(2, 2, 2,
    r'一塊凸透鏡在屏幕上形成一個放大 %d 倍的清晰像，物體與屏幕相距 %d cm。求物距及像距。' % (mg, Dd),
    r'A convex lens forms a sharp image magnified %d times on a screen. The object and the screen are %d cm apart. Find the object distance and the image distance.' % (mg, Dd),
    r'$v=%du$，$u+%du=%d$（1M）\\$u=%s$ cm，$v=%s$ cm（1A）' % (mg, mg, Dd, g(u), g(v)),
    r'$v=%du$, $u+%du=%d$ (1M)\\$u=%s$ cm, $v=%s$ cm (1A)' % (mg, mg, Dd, g(u), g(v))))

# IS12 難：兩個透鏡位置
Dd, f = 81, 18
disc = Dd * Dd - 4 * f * Dd
ua, ub = (Dd - math.sqrt(disc)) / 2, (Dd + math.sqrt(disc)) / 2
Q.append(s(3, 3, 3,
    r'一個物體與一塊屏幕相距 %d cm。一塊焦距為 %d cm 的凸透鏡放在兩者之間。求透鏡與物體的距離，使屏幕上出現清晰的像（有兩個答案）。' % (Dd, f),
    r'An object and a screen are %d cm apart. A convex lens of focal length %d cm is placed between them. Find the distance(s) of the lens from the object that give a sharp image on the screen (there are two answers).' % (Dd, f),
    r'$\dfrac{1}{u}+\dfrac{1}{%d-u}=\dfrac{1}{%d}$（1M）\\$u^2-%du+%d=0$（1M）\\$u=%s$ cm 或 %s cm（1A）' % (Dd, f, Dd, f * Dd, g(ua), g(ub)),
    r'$\dfrac{1}{u}+\dfrac{1}{%d-u}=\dfrac{1}{%d}$ (1M)\\$u^2-%du+%d=0$ (1M)\\$u=%s$ cm or %s cm (1A)' % (Dd, f, Dd, f * Dd, g(ua), g(ub))))
assert abs(ua - 27) < 1e-9 and abs(ub - 54) < 1e-9

# IS13 難：像移動的距離
f, u1, u2 = 15, 30, 20
v1, v2 = vimg(u1, f), vimg(u2, f)
Q.append(s(3, 3, 3,
    r'一個物體沿主軸由焦距為 %d cm 的凸透鏡前 %d cm 處移至 %d cm 處。像移動了多遠？向哪個方向移動？' % (f, u1, u2),
    r'An object moves along the principal axis from %d cm to %d cm in front of a convex lens of focal length %d cm. How far does the image move, and in which direction?' % (u1, u2, f),
    r'$u=%d$ cm 時 $v=%s$ cm（$u=2f$）（1A）\\$u=%d$ cm 時 $\dfrac{1}{%d}+\dfrac{1}{v}=\dfrac{1}{%d}$，$v=%s$ cm（1A）\\像移離透鏡 $%s-%s=%s$ cm（1A）' % (u1, g(v1), u2, u2, f, g(v2), g(v2), g(v1), g(v2 - v1)),
    r'When $u=%d$ cm, $v=%s$ cm ($u=2f$) (1A)\\when $u=%d$ cm, $\dfrac{1}{%d}+\dfrac{1}{v}=\dfrac{1}{%d}$, $v=%s$ cm (1A)\\the image moves away from the lens by $%s-%s=%s$ cm (1A)' % (u1, g(v1), u2, u2, f, g(v2), g(v2), g(v1), g(v2 - v1))))

# =====================================================================
# rays：S（7）
# =====================================================================
T = 'rays'

# RS1 易：方格求焦距
sqc = 2.5
D = Fig().grid(-2.5, 4.0, -1.0, 1.5, 0.5).axis(-2.5, 4.0).lens(0, 1.45)
D.ray(-2.5, 1.0, 0, 1.0).ray(0, 1.0, 3.75, -0.25, at=0.45)
Q.append(s(1, 2, 2,
    r'下圖按比例顯示一條平行於主軸的光線經一塊凸透鏡折射後的路徑。每一小格代表 %s cm。求透鏡的焦距。' % sf(sqc, 2),
    r'The figure shows, to scale, the path of a ray parallel to the principal axis refracted by a convex lens. Each small square represents %s cm. Find the focal length of the lens.' % sf(sqc, 2),
    r'折射光線在透鏡右方 6 格處穿過主軸（主焦點）（1M）\\$f=6\times%s=%s$ cm（1A）' % (sf(sqc, 2), g(6 * sqc)),
    r'The refracted ray crosses the axis 6 squares to the right of the lens (principal focus) (1M)\\$f=6\times%s=%s$ cm (1A)' % (sf(sqc, 2), g(6 * sqc)),
    fig=D.out()))

# RS2 易：燈放在另一邊焦點
f = 20
Q.append(s(1, 2, 2,
    r'一束平行於主軸的陽光經一塊凸透鏡後會聚於透鏡另一邊 %d cm 的一點。現把一個細小燈泡放在透鏡原本朝向太陽的一邊、主軸上距透鏡 %d cm 處。描述燈泡射向透鏡的光線離開透鏡後的情況，並解釋。' % (f, f),
    r'A beam of sunlight parallel to the principal axis converges to a point %d cm from a convex lens on the other side. A small bulb is now placed on the principal axis %d cm from the lens, on the side that originally faced the Sun. Describe the rays from the bulb after they leave the lens, and explain.' % (f, f),
    r'光線平行於主軸射出（1A）\\透鏡兩邊的主焦點與光心距離相同（都是 %d cm），燈泡在主焦點上，經過主焦點射向透鏡的光線折射後平行於主軸（1A）' % f,
    r'The rays emerge parallel to the principal axis (1A)\\the principal foci on both sides are the same distance (%d cm) from the optical centre, so the bulb is at a principal focus, and rays through a principal focus emerge parallel to the axis (1A)' % f))

# RS3 中：平行光線打在屏幕上
y0, f, L = 2.0, 10, 16
y = y0 - y0 * L / f
Q.append(s(2, 2, 2,
    r'一條在主軸上方 %s cm、平行於主軸的光線射向一塊焦距為 %d cm 的凸透鏡。一塊屏幕放在透鏡另一邊 %d cm 處。求光線射到屏幕上的位置。' % (sf(y0, 2), f, L),
    r'A ray parallel to the principal axis and %s cm above it strikes a convex lens of focal length %d cm. A screen is placed %d cm from the lens on the other side. Find where the ray hits the screen.' % (sf(y0, 2), f, L),
    r'光線經過 $x=%d$ cm 的主焦點後越過主軸，$\dfrac{y}{%s}=\dfrac{%d-%d}{%d}$（1M）\\在主軸下方 %s cm（1A）' % (f, sf(y0, 2), L, f, f, sf(-y, 2)),
    r'The ray passes through the principal focus at $x=%d$ cm and crosses the axis: $\dfrac{y}{%s}=\dfrac{%d-%d}{%d}$ (1M)\\%s cm below the axis (1A)' % (f, sf(y0, 2), L, f, f, sf(-y, 2))))

# RS4 中：經光心光線打在屏幕上
ho, u, L = 3.0, 24, 36
y = ho * L / u
Q.append(s(2, 2, 2,
    r'一個高 %s cm 的物體放在一塊凸透鏡前 %d cm 處。由物體頂端射向光心的光線，射到透鏡另一邊 %d cm 處的屏幕上。求光線射到屏幕上的位置。' % (sf(ho, 2), u, L),
    r'An object of height %s cm is placed %d cm in front of a convex lens. A ray from the top of the object travelling towards the optical centre hits a screen %d cm from the lens on the other side. Find where the ray hits the screen.' % (sf(ho, 2), u, L),
    r'經光心的光線不偏折，由相似三角形：$\dfrac{y}{%s}=\dfrac{%d}{%d}$（1M）\\在主軸下方 %s cm（1A）' % (sf(ho, 2), L, u, sf(y, 2)),
    r'The ray through the optical centre is undeviated. By similar triangles: $\dfrac{y}{%s}=\dfrac{%d}{%d}$ (1M)\\%s cm below the axis (1A)' % (sf(ho, 2), L, u, sf(y, 2))))

# RS5 中：經 F 光線求像高
ho, u, f = 4.0, 30, 12
yl = ho * f / (u - f)
assert abs(yl - ho * vimg(u, f) / u) < 1e-9
Q.append(s(2, 3, 3,
    r'一個高 %s cm 的物體放在焦距為 %d cm 的凸透鏡前 %d cm 處。由物體頂端發出、經過左方主焦點的光線射到透鏡上。(a) 這條光線射到透鏡上的一點與主軸相距多遠？(b) 由此寫出像的高度。' % (sf(ho, 2), f, u),
    r'An object of height %s cm is placed %d cm in front of a convex lens of focal length %d cm. A ray from the top of the object passes through the left principal focus and strikes the lens. (a) How far from the principal axis is the point where this ray strikes the lens? (b) Hence state the height of the image.' % (sf(ho, 2), u, f),
    r'(a) 由相似三角形：$\dfrac{y}{%d}=\dfrac{%s}{%d-%d}$（1M）\\$y=%s$ cm（在主軸下方）（1A）\\(b) 光線折射後平行於主軸，像頂在這條光線上，像高 $=%s$ cm（1A）' % (f, sf(ho, 2), u, f, sf(yl, 3), sf(yl, 3)),
    r'(a) By similar triangles: $\dfrac{y}{%d}=\dfrac{%s}{%d-%d}$ (1M)\\$y=%s$ cm (below the axis) (1A)\\(b) The ray emerges parallel to the axis and the image top lies on it, so the image height $=%s$ cm (1A)' % (f, sf(ho, 2), u, f, sf(yl, 3), sf(yl, 3))))

# RS6 難：兩條平行光線的間距
y0, f, sep = 1.5, 8, 6.0
x = f + sep / (2 * y0) * f
Q.append(s(3, 3, 3,
    r'兩條平行於主軸的光線分別在主軸上方及下方 %s cm 處射向一塊焦距為 %d cm 的凸透鏡。在透鏡另一邊多遠的地方，兩條光線相距 %s cm？' % (sf(y0, 2), f, sf(sep, 2)),
    r'Two rays parallel to the principal axis, %s cm above and %s cm below it, strike a convex lens of focal length %d cm. How far from the lens on the other side are the two rays %s cm apart?' % (sf(y0, 2), sf(y0, 2), f, sf(sep, 2)),
    r'兩條光線在主焦點相交後再分開（1M）\\由相似三角形：$\dfrac{%s}{%s}=\dfrac{x-%d}{%d}$（1M）\\$x=%s$ cm（1A）' % (sf(sep, 2), sf(2 * y0, 2), f, f, g(x)),
    r'The two rays cross at the principal focus and then separate (1M)\\by similar triangles: $\dfrac{%s}{%s}=\dfrac{x-%d}{%d}$ (1M)\\$x=%s$ cm (1A)' % (sf(sep, 2), sf(2 * y0, 2), f, f, g(x))))

# RS7 中：方格 — 經 F 的光線求 f 及 2f
sqc = 2.0
D = Fig().grid(-3.5, 3.0, -1.5, 1.0, 0.5).axis(-3.5, 3.0).lens(0, 1.2)
D.obj(-2.5, 0.5)
# 由物體頂端 (-2.5,0.5) 經 F(-1.5,0) 射到透鏡 (0,-0.25)
D.ray(-2.5, 0.5, 0, -0.75).ray(0, -0.75, 2.8, -0.75)
Q.append(s(2, 2, 2,
    r'下圖按比例顯示由物體頂端發出的一條光線經一塊凸透鏡折射後的路徑；折射光線平行於主軸。每一小格代表 %s cm。(a) 求透鏡的焦距。(b) 要得到與物體同樣大小的實像，物體應放在距透鏡多遠？' % sf(sqc, 2),
    r'The figure shows, to scale, the path of a ray from the top of an object refracted by a convex lens; the refracted ray is parallel to the principal axis. Each small square represents %s cm. (a) Find the focal length of the lens. (b) How far from the lens should the object be placed to give a real image of the same size?' % sf(sqc, 2),
    r'(a) 折射光線平行於主軸，入射光線經過主焦點，即它與主軸的交點，距透鏡 3 格：$f=3\times%s=%s$ cm（1A）\\(b) $2f=%s$ cm（1A）' % (sf(sqc, 2), sf(3 * sqc, 2), sf(6 * sqc, 2)),
    r'(a) The refracted ray is parallel to the axis, so the incident ray passed through the principal focus, where it crosses the axis, 3 squares from the lens: $f=3\times%s=%s$ cm (1A)\\(b) $2f=%s$ cm (1A)' % (sf(sqc, 2), sf(3 * sqc, 2), sf(6 * sqc, 2)),
    fig=D.out()))


# =====================================================================
def _selfcheck():
    from collections import Counter
    assert len(Q) == 100, len(Q)
    cnt = Counter((q['topic'], q['kind']) for q in Q)
    assert cnt == Counter({('image', 'MC'): 33, ('image', 'SQ'): 20, ('image', 'S'): 13,
                           ('rays', 'MC'): 17, ('rays', 'SQ'): 10, ('rays', 'S'): 7}), cnt
    for i, q in enumerate(Q):
        assert q['diff'] in (1, 2, 3)
        assert q['topic'] in TOPICS
        if q['kind'] == 'MC':
            for L in ('zh', 'en'):
                o = q.get('opts_' + L) or q['opts']
                assert len(o) == 4 and len(set(o)) == 4, (i, o)
            idx = 'ABCD'.index(q['answer'])
            o = q.get('opts_zh') or q['opts']
            assert o[idx] == q['_chk'], (i, o[idx], q['_chk'])
            if 'opts_en' in q:
                assert q['opts_en'][idx] == q['_chk_en'], (i, q['opts_en'][idx])
        elif q['kind'] == 'SQ':
            assert 2 <= len(q['parts']) <= 4, i
            assert 2 <= sum(p['marks'] for p in q['parts']) <= 8, i
        else:
            assert 2 <= q['marks'] <= 3, i
    d = Counter(q['diff'] for q in Q)
    a = Counter(q['answer'] for q in Q if q['kind'] == 'MC')
    figs = sum(1 for q in Q if q.get('fig') or q.get('fig_zh'))
    sqf = sum(1 for q in Q if q['kind'] == 'SQ' and (q.get('fig') or q.get('fig_zh')))
    return dict(diff=dict(sorted(d.items())), ans=dict(sorted(a.items())), figs=figs, sq_with_fig=sqf)


if __name__ == '__main__':
    print(_selfcheck())
else:
    _selfcheck()
