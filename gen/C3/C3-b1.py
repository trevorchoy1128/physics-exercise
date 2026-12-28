# C3 新題 批次 C3-b1：凸透鏡特殊光線（rays）、凹透鏡光線（concave）
# focus：以三條特殊光線及凹透鏡光線作圖為主
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import math
from decimal import Decimal, ROUND_HALF_UP
from figlib import thermometer, bulb  # noqa: F401

TOPICS = {'rays': {'zh': '凸透鏡特殊光線', 'en': 'Special rays for convex lenses'},
          'concave': {'zh': '凹透鏡光線', 'en': 'Rays for concave lenses'}}
T = 'rays'


# ---------------- 數字格式（四捨五入） ----------------
def sf(x, n=3):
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


def dp(x, n=1):
    x = float('%.12g' % x)
    return str(Decimal(repr(x)).quantize(Decimal(1).scaleb(-n), rounding=ROUND_HALF_UP))


def g(x):
    """整數或簡單小數（去尾 0）。"""
    x = float('%.10g' % x)
    if abs(x - round(x)) < 1e-9:
        return '%d' % round(x)
    s = dp(x, 2)
    return s.rstrip('0').rstrip('.')


def L2(zh, en, lang):
    return zh if lang == 'zh' else en


def figs(fn, *a, **k):
    return {'fig_zh': fn('zh', *a, **k), 'fig_en': fn('en', *a, **k)}


# ---------------- 圖 ----------------
AR = r'{Stealth[length=2.2mm,width=2.0mm]}'


def ray(x1, y1, x2, y2, opt='line width=0.8pt'):
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    return (r'\draw[%s,-%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, AR, x1, y1, mx, my) +
            r'\draw[%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, mx, my, x2, y2))


def yat(p, q, x):
    (x1, y1), (x2, y2) = p, q
    return y1 + (y2 - y1) * (x - x1) / (x2 - x1)


def node(x, y, t, pos='', extra=''):
    o = ','.join(v for v in (pos, 'inner sep=2pt', extra) if v)
    return r'\node[%s] at (%.3f,%.3f) {%s};' % (o, x, y, t)


def dot(x, y):
    return r'\fill (%.3f,%.3f) circle (2.2pt);' % (x, y)


def eye(x, y, ang=180, lab='', k=1.0, d=0.62):
    """側視眼睛：前端在 (x,y)，望向 ang 方向（度，180 = 向左望）。"""
    s = (r'\begin{scope}[shift={(%.3f,%.3f)},x=%.2fcm,y=%.2fcm,rotate=%.1f]' % (x, y, k, k, ang) +
         r'\draw[line width=0.6pt] (-0.42,0) .. controls (-0.28,0.17) and (-0.12,0.17) .. (0,0) .. controls (-0.12,-0.17) and (-0.28,-0.17) .. (-0.42,0);'
         r'\fill (-0.1,0) circle (0.065);\end{scope}')
    if lab:
        c, sn = math.cos(math.radians(ang)), math.sin(math.radians(ang))
        s += r'\node[inner sep=1pt] at ([xshift=%.3fcm,yshift=%.3fcm]%.3f,%.3f) {%s};' % (-d * k * c, -d * k * sn, x, y, lab)
    return s


def LF(lang, kind, f, xr, yr, grid=True, F2=False, objs=(), imgs=(), rays=(), exts=(), cands=(), pts=(),
       lensH=None, Flab=(True, True), extra='', u=0.42, Olab=False, lens=True, lensx=0, axis=True, labs=(),
       Fpos=('below', 'below'), F2pos=('below', 'below')):
    """透鏡圖（每單位 = u cm，方格為正方形）。kind='cx' 凸 / 'cc' 凹。
    objs/imgs: (x, h, 標籤, 標籤位置)；imgs 第五項 real（實線）或 False（虛線）。
    rays: 點列（每段中間有箭咀）；exts: 虛線延長線 (x1,y1,x2,y2)；cands: 候選路徑 (x1,y1,x2,y2,標籤,位置)。"""
    x0, x1 = xr
    y0, y1 = yr
    b = r'\begin{tikzpicture}[x=%.2fcm,y=%.2fcm,font=\small,line cap=round,line join=round]' % (u, u)
    if grid:
        b += r'\draw[gray!45,line width=0.3pt,step=1] (%d,%d) grid (%d,%d);' % (x0, y0, x1, y1)
    if axis:
        b += r'\draw[line width=0.6pt] (%.2f,0) -- (%.2f,0);' % (x0, x1)
    if lens:
        H = lensH if lensH else (y1 - 0.6)
        tip = r'{Stealth[length=2.2mm,width=2.6mm%s]}' % (',reversed' if kind == 'cc' else '')
        b += r'\draw[line width=1.1pt,%s-%s] (%.2f,%.2f) -- (%.2f,%.2f);' % (tip, tip, lensx, -H, lensx, H)
        if Olab:
            b += node(lensx, 0, 'O', 'below right', 'xshift=1pt')
    if f:
        for s_, show, fp, f2p in zip((-1, 1), Flab, Fpos, F2pos):
            if show:
                b += dot(lensx + s_ * f, 0) + node(lensx + s_ * f, 0.15 if 'above' in fp else -0.15, 'F', fp)
            if F2:
                b += dot(lensx + s_ * 2 * f, 0) + node(lensx + s_ * 2 * f, 0.15 if 'above' in f2p else -0.15, '2F', f2p)
    for o in objs:
        x, h = o[0], o[1]
        b += r'\draw[line width=1.4pt,-{Stealth[length=2.4mm,width=2.4mm]}] (%.3f,0) -- (%.3f,%.3f);' % (x, x, h)
        if len(o) > 2 and o[2]:
            b += node(x, h, o[2], o[3] if len(o) > 3 else ('above' if h > 0 else 'below'))
    for im in imgs:
        x, h = im[0], im[1]
        real = im[4] if len(im) > 4 else False
        st = 'line width=1.4pt' + ('' if real else ',dash pattern=on 3pt off 2pt')
        b += r'\draw[%s,-{Stealth[length=2.4mm,width=2.4mm]}] (%.3f,0) -- (%.3f,%.3f);' % (st, x, x, h)
        if len(im) > 2 and im[2]:
            b += node(x, h, im[2], im[3] if len(im) > 3 and im[3] else ('above' if h > 0 else 'below'))
    for e in exts:
        b += r'\draw[line width=0.6pt,dash pattern=on 3pt off 2pt] (%.3f,%.3f) -- (%.3f,%.3f);' % tuple(e[:4])
    for c in cands:
        b += r'\draw[line width=0.6pt] (%.3f,%.3f) -- (%.3f,%.3f);' % tuple(c[:4])
        b += node(c[2], c[3], r'\textbf{%s}' % c[4], c[5] if len(c) > 5 else 'right')
    for r_ in rays:
        for p, q in zip(r_[:-1], r_[1:]):
            b += ray(p[0], p[1], q[0], q[1])
    for p in pts:
        b += dot(p[0], p[1]) + node(p[0], p[1], p[2], p[3] if len(p) > 3 else 'above')
    for l_ in labs:
        b += node(*l_)
    b += extra
    return b + r'\end{tikzpicture}'


# ---------------- 題目 helper ----------------
CHECK = []
Q = []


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
        CHECK.append((d['opts_zh'], correct[0] if isinstance(correct, tuple) else correct, letter))
        CHECK.append((d['opts_en'], correct[1] if isinstance(correct, tuple) else correct, letter))
    else:
        d['opts'] = opts
        CHECK.append((opts, correct, letter))
    d.update(kw)
    Q.append(d)
    return d


def st(n):
    m = {'1': ('只有 (1)', '(1) only'), '2': ('只有 (2)', '(2) only'), '3': ('只有 (3)', '(3) only'),
         '12': ('只有 (1) 和 (2)', '(1) and (2) only'), '13': ('只有 (1) 和 (3)', '(1) and (3) only'),
         '23': ('只有 (2) 和 (3)', '(2) and (3) only'), '123': ('(1)、(2) 和 (3)', '(1), (2) and (3)')}
    return m[n]


def sq(diff, zh, en, parts, **kw):
    d = {'kind': 'SQ', 'diff': diff, 'topic': T, 'zh': zh, 'en': en, 'parts': parts}
    d.update(kw)
    Q.append(d)
    return d


def P(marks, lines, zh, en, ms_zh, ms_en, mark):
    return {'marks': marks, 'lines': lines, 'zh': zh, 'en': en, 'ms_zh': ms_zh, 'ms_en': ms_en, 'mark': mark}


def s(diff, marks, lines, zh, en, ans_zh, ans_en, **kw):
    d = {'kind': 'S', 'diff': diff, 'topic': T, 'marks': marks, 'lines': lines, 'zh': zh, 'en': en,
         'ans_zh': ans_zh, 'ans_en': ans_en}
    d.update(kw)
    Q.append(d)
    return d


GRID_ZH = '（按比例繪畫，每一小格代表 %s cm）'
GRID_EN = ' (drawn to scale; each small square represents %s cm)'


def assign(letter, ok, wrongs, labels='PQRS'):
    """把正確項放在 letter 對應的標籤，其餘依次填入。回傳 [(標籤, 項)]。"""
    k = 'ABCD'.index(letter)
    items = list(wrongs)
    items.insert(k, ok)
    return list(zip(labels, items))


def lab_mc(diff, zh, en, letter, why_zh, why_en, labels='PQRS', **kw):
    k = 'ABCD'.index(letter)
    lab = list(labels)
    ok = lab.pop(k)
    return mc(diff, zh, en, ok, lab, letter, why_zh, why_en, **kw)


def cpos(x, y):
    return 'right' if x > 0.5 else ('left' if x < -0.5 else 'above')


# =====================================================================
# rays：MC（33）
# =====================================================================
T = 'rays'

# R1 易：光線由右方平行射來 (F2)
_L = 'C'
_ok = (0, 2, -9.5, 2 - 9.5 * 0.5)
_w = [(0, 2, -9.5, 2), (0, 2, -9.5, 2 - 9.5 * 0.25), (0, 2, -9.5, 3.6)]
_c = [(a[0], a[1], a[2], a[3], lab, 'left') for lab, a in assign(_L, _ok, _w)]
lab_mc(1, r'一條光線由透鏡\textbf{右方}平行於主軸射向一塊凸透鏡（光線向左行），如圖所示。F 為透鏡的主焦點。光線離開透鏡後沿哪一條路徑前進？',
       r'A ray of light parallel to the principal axis travels from the \textbf{right} towards a convex lens (the light travels to the left), as shown. F is a principal focus of the lens. Which path does the ray follow after leaving the lens?',
       _L,
       r'平行於主軸的光線折射後經過透鏡\textbf{另一邊}的主焦點。光線由右方射來，所以它經過左方的 F。其他路徑：不偏折、經過 2F、向外偏，都不對。',
       r'A ray parallel to the axis passes through the principal focus on the \textbf{other} side after refraction. The ray comes from the right, so it passes through F on the left. The other paths (undeviated, through 2F, bent away) are wrong.',
       **figs(lambda L: LF(L, 'cx', 4, (-10, 10), (-4, 4), grid=False, F2=True, rays=[[(9.5, 2), (0, 2)]], cands=_c)))

# R2 易：倒置物體，經光心
_L = 'B'
_ok = (0, 0, 9, 9 * 2.5 / 8)
_w = [(0, 0, 9, -1.2), (0, 0, 9, -2.8), (0, 0, 5.2, 3.6)]
_c = [(a[0], a[1], a[2], a[3], lab, 'right' if a[2] > 8 else 'above') for lab, a in assign(_L, _ok, _w)]
lab_mc(1, r'一個物體倒置於主軸下方，放在凸透鏡前。一條光線由物體的末端射向透鏡的光心 O，如圖所示。光線離開透鏡後沿哪一條路徑前進？',
       r'An object is placed upside down below the principal axis in front of a convex lens. A ray from the tip of the object travels towards the optical centre O of the lens, as shown. Which path does the ray follow after leaving the lens?',
       _L,
       r'射向光心的光線不偏折，沿原來方向直線前進。光線由主軸下方斜向上射到 O，離開透鏡後繼續斜向上，方向不變。沿主軸、向下或偏得更多的路徑都不對。',
       r'A ray towards the optical centre is undeviated and continues in a straight line. It travels upwards from below the axis to O, so it continues upwards in the same direction. Paths along the axis, downwards or bent more steeply are wrong.',
       **figs(lambda L: LF(L, 'cx', 4, (-10, 10), (-4, 4), grid=False, Olab=True, objs=[(-8, -2.5)], rays=[[(-8, -2.5), (0, 0)]], cands=_c)))

# R3 易：主焦點定義
mc(1, r'下列哪一項最能描述凸透鏡的主焦點？', r'Which of the following best describes a principal focus of a convex lens?',
   ('平行於主軸的光線經透鏡折射後會聚的一點', 'The point where rays parallel to the principal axis converge after refraction by the lens'),
   [('平行於主軸的光線經透鏡折射後，看似由它發散出來的一點', 'The point from which rays parallel to the principal axis appear to diverge after refraction by the lens'),
    ('透鏡正中央的一點，光線經過它不會偏折', 'The point at the centre of the lens through which rays pass undeviated'),
    ('物體放在該處時，像與物體一樣大的一點', 'The point at which an object forms an image of the same size')], 'A',
   r'凸透鏡是會聚透鏡：平行於主軸的光線折射後會聚於主焦點 F。B 描述的是凹透鏡的主焦點；C 是光心；D 是 2F。',
   r'A convex lens is a converging lens: rays parallel to the axis converge to the principal focus F after refraction. B describes a concave lens, C is the optical centre, and D is 2F.')

# R4 易：陽光聚焦
mc(1, r'陽光沿主軸射向一塊凸透鏡，透鏡後面有一張白紙。把白紙前後移動，當白紙與透鏡相距 12 cm 時，紙上的光點最細小、最光亮。透鏡的焦距是多少？',
   r'Sunlight falls on a convex lens along its principal axis, and a sheet of white paper is placed behind the lens. The paper is moved back and forth. The light spot on the paper is the smallest and brightest when the paper is 12 cm from the lens. What is the focal length of the lens?',
   '12 cm', ['6 cm', '24 cm', ('不能確定，因為不知道太陽的距離', 'It cannot be found as the distance of the Sun is unknown')], 'B',
   r'太陽很遠，射到透鏡的陽光可視為平行於主軸，折射後會聚於主焦點，所以光點最細小的位置就是 F，$f=12$ cm。A：誤把距離減半；C：誤以為光點在 2F；D：太陽很遠，光線已可視為平行光。',
   r'The Sun is very far away, so its rays are parallel to the axis and converge at the principal focus. The smallest spot is at F, so $f=12$ cm. A: distance halved; C: spot wrongly taken to be at 2F; D: rays from the distant Sun are parallel.')

# R5 中：判斷題（主焦點）
mc(2, r'以下哪些關於薄凸透鏡的陳述是正確的？\\(1) 透鏡兩邊各有一個主焦點，它們與光心的距離相等。\\(2) 把透鏡左右反轉，它的焦距不變。\\(3) 焦距是透鏡兩個主焦點之間的距離。',
   r'Which of the following statements about a thin convex lens is/are correct?\\(1) There is one principal focus on each side of the lens, and they are equidistant from the optical centre.\\(2) If the lens is turned round (left to right), its focal length is unchanged.\\(3) The focal length is the distance between the two principal foci.',
   st('12'), [st('1'), st('2'), st('123')], 'C',
   r'(1)、(2) 正確：薄透鏡兩邊的主焦點與光心等距，所以反轉透鏡焦距不變。(3) 錯：焦距是光心與\textbf{一個}主焦點的距離，兩個主焦點相距 $2f$。',
   r'(1) and (2) are correct: the two principal foci of a thin lens are equidistant from the optical centre, so turning the lens round does not change $f$. (3) is wrong: the focal length is the distance from the optical centre to \textbf{one} principal focus; the two foci are $2f$ apart.')

# R6 易：由方格讀焦距
mc(1, r'下圖按比例顯示一條平行於主軸的光線經一塊凸透鏡折射後的路徑，每一小格代表 2 cm。透鏡的焦距是多少？',
   r'The figure shows, to scale, the path of a ray parallel to the principal axis after refraction by a convex lens. Each small square represents 2 cm. What is the focal length of the lens?',
   '10 cm', ['2.5 cm', '5 cm', '20 cm'], 'C',
   r'平行於主軸的光線折射後經過主焦點：光線在離透鏡 5 格處穿過主軸，$f=5\times2=10$ cm。A：除以 2；B：只數格數，忘了比例；D：把 5 格當作 $2f$ 以外的距離再乘 2。',
   r'A ray parallel to the axis passes through the principal focus: it crosses the axis 5 squares from the lens, so $f=5\times2=10$ cm. A: divided by 2; B: number of squares without the scale; D: doubled again.',
   **figs(lambda L: LF(L, 'cx', None, (-9, 9), (-3, 4), rays=[[(-8.5, 3), (0, 3), (8.5, 3 - 3 * 8.5 / 5)]])))

# R7 中：主軸下方的平行光線，到達 2F 的垂直線
_L = 'B'
_pts = [(8, y, lab, 'right') for lab, y in assign(_L, 2, [4, 0.0001, -2])]
_pts = [(x, 0 if abs(y) < 0.01 else y, lab, 'above right' if abs(y) < 0.01 else pos) for x, y, lab, pos in _pts]
lab_mc(2, r'下圖按比例繪畫。一條在主軸\textbf{下方}、平行於主軸的光線射向一塊凸透鏡，F 為主焦點。虛線經過透鏡右方的 2F 並垂直於主軸。光線折射後在哪一點與虛線相交？',
       r'The figure is drawn to scale. A ray parallel to the principal axis and \textbf{below} it travels towards a convex lens. F is a principal focus. The dashed line passes through 2F on the right of the lens and is perpendicular to the axis. At which point does the refracted ray cross the dashed line?',
       _L,
       r'光線在主軸下方 2 格射到透鏡，折射後經過右方的 F（相距 4 格）。由 F 再走 4 格到 2F，光線越過主軸，按相似三角形升到主軸\textbf{上方} 2 格。誤以為光線留在主軸下方，或停在主軸上，都不對。',
       r'The ray meets the lens 2 squares below the axis and passes through F on the right (4 squares away). Travelling another 4 squares to 2F, it has crossed the axis and, by similar triangles, is 2 squares \textbf{above} the axis. Staying below the axis or stopping on the axis are wrong.',
       **figs(lambda L: LF(L, 'cx', 4, (-10, 10), (-5, 5), F2=True, rays=[[(-9.5, -2), (0, -2)]], pts=_pts,
                           extra=r'\draw[line width=0.6pt,dash pattern=on 3pt off 2pt] (8,-4.8) -- (8,4.8);')))

# R8 中：經左方 F 的光線
mc(2, r'下圖按比例繪畫。一條光線由物體頂端經過左方的主焦點 F 射向凸透鏡，F 為主焦點。光線折射後怎樣前進？',
   r'The figure is drawn to scale. A ray from the top of the object passes through the principal focus F on the left and travels towards a convex lens. F is a principal focus. How does the ray travel after refraction?',
   ('平行於主軸，在主軸下方 2 格', 'Parallel to the axis, 2 squares below it'),
   [('平行於主軸，在主軸上方 2 格', 'Parallel to the axis, 2 squares above it'),
    ('經過右方的 F', 'Through F on the right'),
    ('平行於主軸，在主軸下方 1 格', 'Parallel to the axis, 1 square below it')], 'A',
   r'經過入射一邊主焦點的光線，折射後平行於主軸。光線由 $(-6, 2)$ 經 F $(-3, 0)$，每向右 3 格便下降 2 格，到透鏡時在主軸下方 2 格，所以折射後在主軸下方 2 格平行前進。C 是平行光線的規則；B、D 弄錯了高度。',
   r'A ray through the principal focus on the incident side emerges parallel to the axis. Going from the object top through F, the ray drops 2 squares for every 3 squares to the right, so it meets the lens 2 squares below the axis and then travels parallel to the axis there. C is the rule for a parallel ray; B and D have the wrong height.',
   **figs(lambda L: LF(L, 'cx', 3, (-8, 8), (-4, 4), objs=[(-6, 2)], rays=[[(-6, 2), (0, -2)]])))

# R9 中：由方格找像頂（不畫光線）
_L = 'D'
_pp = assign(_L, (6, -2), [(4, -2), (8, -4), (6, 2)])
lab_mc(2, r'下圖按比例顯示一個物體及一塊凸透鏡，F 為主焦點。物體頂端的像位於哪一點？',
       r'The figure shows, to scale, an object and a convex lens. F is a principal focus. At which point is the image of the top of the object?',
       _L,
       r'畫兩條特殊光線：平行光線在主軸上方 4 格射到透鏡，再經右方 F $(4,0)$；經光心的光線由 $(-12,4)$ 直線經 O。兩線相交於 $(6,-2)$，即透鏡右方 6 格、主軸下方 2 格的點。$(8,-4)$ 是以為像在 2F；$(4,-2)$ 是以為像在 F；$(6,2)$ 沒有倒立。',
       r'Draw two special rays: the parallel ray meets the lens 4 squares above the axis and then passes through F $(4,0)$; the ray through O goes straight from $(-12,4)$. They meet at $(6,-2)$, 6 squares right of the lens and 2 squares below the axis. $(8,-4)$ assumes the image is at 2F; $(4,-2)$ assumes it is at F; $(6,2)$ is not inverted.',
       **figs(lambda L: LF(L, 'cx', 4, (-13, 10), (-5, 5), F2=True, objs=[(-12, 4)], pts=[(x, y, lab, 'right') for lab, (x, y) in _pp])))

# R10 中：放大鏡，虛像位置
_L = 'C'
_pp = assign(_L, (-6, 3), [(6, -3), (-6, -3), (-3, 3)])
lab_mc(2, r'下圖按比例顯示一個放在凸透鏡主焦點以內的物體，F 為主焦點。觀察者在透鏡右方觀看。物體頂端的像位於哪一點？',
       r'The figure shows, to scale, an object placed within the principal focus of a convex lens. F is a principal focus. An observer looks from the right of the lens. At which point is the image of the top of the object?',
       _L,
       r'平行光線在主軸上方 1.5 格射到透鏡，折射後經右方 F；經光心的光線直線前進。兩條折射光線在透鏡右方分開，要把它們\textbf{反向延長}，延長線相交於透鏡左方 6 格、主軸上方 3 格：正立、放大的虛像。$(6,-3)$ 是實像的位置，物體在 F 以內不會形成實像。',
       r'The parallel ray meets the lens 1.5 squares above the axis and passes through F on the right; the ray through O goes straight. The refracted rays diverge, so they are \textbf{extended backwards}; the extensions meet 6 squares left of the lens and 3 squares above the axis: an upright, magnified virtual image. $(6,-3)$ would be a real image, which is not formed when the object is within F.',
       **figs(lambda L: LF(L, 'cx', 6, (-9, 9), (-5, 5), objs=[(-3, 1.5, '', '')], pts=[(x, y, lab, 'right' if x > 0 else 'left') for lab, (x, y) in _pp])))

# R11 中：非特殊光線
mc(2, r'一條由物體頂端發出的光線射到凸透鏡上一點。這條光線不平行於主軸，也不經過主焦點或光心。光線折射後必定經過以下哪一點？（物體在主焦點以外。）',
   r'A ray from the top of an object strikes a convex lens. The ray is not parallel to the axis and does not pass through a principal focus or the optical centre. After refraction the ray must pass through which of the following points? (The object is outside the principal focus.)',
   ('物體頂端的像', 'The image of the top of the object'),
   [('透鏡右方的主焦點', 'The principal focus on the right of the lens'),
    ('透鏡右方的 2F', '2F on the right of the lens'),
    ('物體底部的像', 'The image of the bottom of the object')], 'B',
   r'由物體頂端發出、射到透鏡的\textbf{所有}光線折射後都會聚在物體頂端的像（實像）。只有平行於主軸的光線才經過 F；像不一定在 2F；物體底部的像在主軸上，是另一點。',
   r'\textbf{All} rays from the top of the object that pass through the lens converge at the (real) image of the top. Only a ray parallel to the axis passes through F; the image is not necessarily at 2F; the image of the bottom is a different point on the axis.')

# R12 難：非特殊光線的路徑（候選）
_im = (4.5, -1.5)
_ok = (0, 1, 9, 1 - 2.5 / 4.5 * 9)
_w = [(0, 1, 9, 1 - 9 / 3), (0, 1, 9, 1), (0, 1, 9, 1 - 2 / 9 * 9)]
_c = [(a[0], a[1], a[2], a[3], lab, 'right') for lab, a in assign('A', _ok, _w)]
lab_mc(3, r'下圖按比例顯示一個物體及一塊凸透鏡，F 為主焦點。一條由物體頂端發出的光線射到透鏡上主軸上方 1 格的一點。光線離開透鏡後沿哪一條路徑前進？',
       r'The figure shows, to scale, an object and a convex lens. F is a principal focus. A ray from the top of the object strikes the lens at a point 1 square above the axis. Which path does the ray follow after leaving the lens?',
       'A',
       r'先用兩條特殊光線找像：平行光線在主軸上方 3 格射到透鏡後經右方 F $(3,0)$，經光心的光線由 $(-9,3)$ 直線前進，兩線交於 $(4.5,-1.5)$。由物體頂端發出的任何光線折射後都經過像頂，所以光線由 $(0,1)$ 射向 $(4.5,-1.5)$，即路徑 P。Q 是誤用「經過 F」的規則；R 誤以為平行；S 誤以為不偏折。',
       r'First locate the image with two special rays: the parallel ray meets the lens 3 squares above the axis and passes through F $(3,0)$; the ray through O goes straight from $(-9,3)$. They meet at $(4.5,-1.5)$. Every ray from the object top passes through the image top after refraction, so the ray goes from $(0,1)$ towards $(4.5,-1.5)$: path P. Q wrongly uses the "through F" rule; R assumes it becomes parallel; S assumes no deviation.',
       **figs(lambda L: LF(L, 'cx', 3, (-10, 10), (-5, 4), objs=[(-9, 3)], rays=[[(-9, 3), (0, 1)]], cands=_c)))

# R13 中：三條光線哪些畫得正確
_r1 = [(-8, 2.5), (0, 2.5), (7, 2.5 - 2.5 / 3 * 7)]
_r3 = [(-8, 2.5), (0, -1.5), (7, -1.5)]
_r2 = [(-8, 2.5), (0, 0), (7, 0.9)]
mc(2, r'下圖顯示由物體頂端發出的三條光線 (1)、(2)、(3) 經凸透鏡折射後的路徑（並非按比例繪畫）。F 為主焦點，O 為光心。哪些光線畫得正確？',
   r'The figure shows the paths of three rays (1), (2) and (3) from the top of an object after refraction by a convex lens (not drawn to scale). F is a principal focus and O is the optical centre. Which ray(s) is/are drawn correctly?',
   st('13'), [st('1'), st('2'), st('123')], 'D',
   r'(1) 平行於主軸，折射後經右方 F：正確。(3) 經左方 F，折射後平行於主軸：正確。(2) 射向光心，應不偏折、沿原方向直線前進，但圖中在 O 處向上屈折，所以錯。',
   r'(1) is parallel to the axis and passes through F on the right: correct. (3) passes through F on the left and emerges parallel: correct. (2) goes towards O and should continue undeviated, but it is drawn bending upwards at O, so it is wrong.',
   **figs(lambda L: LF(L, 'cx', 3, (-9, 9), (-4, 4), grid=False, Olab=True, objs=[(-8, 2.5)], rays=[_r1, _r2, _r3],
                       labs=[(7, 2.5 - 2.5 / 3 * 7, '(1)', 'right'), (7, 0.9, '(2)', 'right'), (7, -1.5, '(3)', 'right')])))

# R15 中：折射後平行 → 入射時經哪點
mc(2, r'一塊凸透鏡的焦距為 10 cm。一條光線由左方射向透鏡，折射後在主軸上方 3 cm 處平行於主軸前進。這條光線射到透鏡前經過主軸上哪一點？',
   r'A convex lens has a focal length of 10 cm. A ray travels from the left towards the lens and, after refraction, travels parallel to the axis 3 cm above it. Before reaching the lens, the ray crossed the principal axis at which point?',
   ('透鏡左方 10 cm', '10 cm to the left of the lens'),
   [('透鏡左方 20 cm', '20 cm to the left of the lens'), ('透鏡右方 10 cm', '10 cm to the right of the lens'),
    ('光心', 'The optical centre')], 'A',
   r'折射後平行於主軸的光線，入射時必定經過入射一邊（左方）的主焦點，即透鏡左方 10 cm。B 誤以為經 2F；C 是另一邊的焦點；經光心的光線不偏折，不會變成平行。',
   r'A ray that emerges parallel to the axis must have passed through the principal focus on the incident (left) side, i.e. 10 cm to the left of the lens. B wrongly uses 2F; C is the focus on the other side; a ray through O is undeviated and cannot become parallel.')

# R16 難：傾斜平行光線會聚於焦平面
_L = 'C'
_pp = assign(_L, (6, -1.5), [(9, -2.25), (3, -0.75), (6, 0)], labels='PQRF')
lab_mc(3, r'下圖按比例繪畫。三條互相平行、但與主軸成一角度的光線射向一塊凸透鏡，F 為主焦點。光線折射後會聚於哪一點？',
       r'The figure is drawn to scale. Three rays, parallel to one another but inclined to the principal axis, travel towards a convex lens. F is a principal focus. At which point do the rays converge after refraction?',
       _L,
       r'經光心的光線不偏折。互相平行的光線折射後會聚於\textbf{焦平面}（經過 F 並垂直於主軸的平面）上，會聚點就是經光心的光線與焦平面的交點：透鏡右方 6 格、主軸下方 1.5 格。只有平行於主軸的光線才會聚於 F；其餘兩點雖在經光心的光線上，但不在焦平面上。',
       r'The ray through O is undeviated. Parallel rays converge on the \textbf{focal plane} (the plane through F perpendicular to the axis), at the point where the ray through O meets that plane: 6 squares right of the lens and 1.5 squares below the axis. Only rays parallel to the axis converge at F; the other two points lie on the ray through O but not on the focal plane.',
       labels='PQRF',
       **figs(lambda L: LF(L, 'cx', 6, (-9, 10), (-4, 5), Flab=(True, False), Fpos=('above', 'below'),
                           rays=[[(-8, 4.5), (0, 2.5)], [(-8, 2), (0, 0)], [(-8, 0), (0, -2)]],
                           pts=[(x, y, lab, 'above' if lab == 'F' else 'below left') for lab, (x, y) in _pp])))

# R17 中：由經 F 的光線求像高
mc(2, r'下圖按比例顯示一個物體及一塊凸透鏡，F 為主焦點，每一小格代表 1 cm。所成的像高多少？',
   r'The figure shows, to scale, an object and a convex lens. F is a principal focus and each small square represents 1 cm. What is the height of the image?',
   '1.5 cm', ['1.0 cm', '3.0 cm', '4.5 cm'], 'A',
   r'由物頂經左方 F 的光線：由 $(-9,3)$ 到 $(-3,0)$，每 6 格下降 3 格；再走 3 格到透鏡，再降 1.5 格，在主軸下方 1.5 格射到透鏡，之後平行前進。像頂在這條平行光線上，所以像高 1.5 cm（倒立）。C 以為像與物同大；D 以為放大 1.5 倍；B 數錯格。',
   r'The ray from the object top through F on the left goes from $(-9,3)$ to $(-3,0)$, dropping 3 squares in 6; in the next 3 squares it drops another 1.5, meeting the lens 1.5 squares below the axis and then travelling parallel. The image top lies on this ray, so the image is 1.5 cm high (inverted). C assumes same size; D assumes a magnification of 1.5; B miscounts.',
   **figs(lambda L: LF(L, 'cx', 3, (-10, 7), (-4, 4), objs=[(-9, 3)])))

# R18 中：為何經光心不偏折
mc(2, r'在光線圖中，射向薄凸透鏡光心的光線不偏折。下列哪一項是最好的解釋？',
   r'In ray diagrams, a ray towards the optical centre of a thin convex lens is undeviated. Which of the following is the best explanation?',
   ('光心附近透鏡兩面幾乎平行，像一塊薄玻璃片，光線的側移很小，可以忽略', 'Near the optical centre the two faces are almost parallel, like a thin glass block, so the sideways shift of the ray is negligible'),
   [('光心是透鏡最薄的地方，光線在那裏不會折射', 'The optical centre is the thinnest part of the lens, so no refraction occurs there'),
    ('光在光心處的速率與在空氣中相同', 'The speed of light at the optical centre is the same as in air'),
    ('射向光心的光線必定沿法線射入透鏡', 'A ray towards the optical centre always enters the lens along the normal')], 'D',
   r'光線在光心處其實有折射，但兩面近乎平行，入射和出射的偏折互相抵消，只有很小的側移；薄透鏡的側移可忽略。凸透鏡中央最厚，不是最薄；光在玻璃中的速率較慢；只有沿主軸的光線才沿法線射入。',
   r'The ray is in fact refracted at both faces, but near the centre the faces are almost parallel, so the two deviations cancel and there is only a small sideways shift, negligible for a thin lens. A convex lens is thickest at the centre; light is slower in glass; only a ray along the axis enters along the normal.')

# R20 易：光線箱三條平行光線
mc(1, r'光線箱射出三條平行於主軸的光線，射向一塊柱面凸透鏡。下列哪一項正確描述光線離開透鏡後的情況？',
   r'A ray box gives three rays parallel to the principal axis, which travel towards a cylindrical convex lens. Which of the following correctly describes the rays after leaving the lens?',
   ('光線會聚於主軸上一點，然後再散開', 'They converge to a point on the axis and then spread out'),
   [('光線會聚於主軸上一點，然後一直沿主軸前進', 'They converge to a point on the axis and then all travel along the axis'),
    ('光線互相散開，看似由透鏡前面一點發出', 'They spread out and appear to come from a point in front of the lens'),
    ('光線仍然互相平行，但更接近主軸', 'They remain parallel to one another but closer to the axis')], 'C',
   r'平行於主軸的光線經凸透鏡折射後會聚於主焦點；光線經過焦點後繼續沿直線前進，所以會再散開。A 錯：光線不會轉彎沿主軸走；B 是凹透鏡的情況；D 錯：光線會聚於一點。',
   r'Rays parallel to the axis converge at the principal focus after refraction; they continue in straight lines and so spread out again after F. A is wrong: the rays do not turn to travel along the axis; B describes a concave lens; D is wrong as the rays meet at one point.')

# R22 中：細小燈泡在不同位置
mc(2, r'一個細小燈泡放在凸透鏡的主軸上。以下哪些有關燈泡發出、經透鏡折射的光線的陳述是正確的？\\(1) 燈泡在主焦點上時，光線折射後平行於主軸。\\(2) 燈泡在主焦點與 2F 之間時，光線折射後會聚於透鏡另一邊主軸上的一點。\\(3) 燈泡在主焦點與透鏡之間時，光線折射後仍然散開。',
   r'A small bulb is placed on the principal axis of a convex lens. Which of the following statements about the rays from the bulb after refraction by the lens is/are correct?\\(1) When the bulb is at the principal focus, the rays emerge parallel to the axis.\\(2) When the bulb is between the principal focus and 2F, the rays converge to a point on the axis on the other side of the lens.\\(3) When the bulb is between the principal focus and the lens, the rays still diverge after refraction.',
   st('123'), [st('1'), st('12'), st('13')], 'B',
   r'(1) 經焦點的光線折射後平行於主軸。(2) 燈泡在 F 以外，形成實像點，光線會聚於另一邊主軸上（在 2F 以外）。(3) 燈泡在 F 以內，透鏡的會聚作用不足以令光線會聚，光線仍散開（形成虛像點）。三句都正確。',
   r'(1) Rays through the focus emerge parallel. (2) Beyond F a real image point is formed, so the rays converge on the axis on the other side (beyond 2F). (3) Within F the lens cannot make the rays converge, so they still diverge (a virtual image point). All three are correct.')

# R23 易：探射燈
mc(1, r'探射燈利用一塊凸透鏡把細小燈泡的光變成一束平行光。燈泡應放在甚麼位置？',
   r'A searchlight uses a convex lens to turn the light from a small bulb into a parallel beam. Where should the bulb be placed?',
   ('透鏡的主焦點上', 'At the principal focus of the lens'),
   [('與透鏡相距兩倍焦距處', 'At twice the focal length from the lens'),
    ('主焦點與透鏡之間', 'Between the principal focus and the lens'),
    ('離透鏡很遠的地方', 'Very far away from the lens')], 'D',
   r'經過主焦點射向透鏡的光線折射後平行於主軸，所以燈泡放在主焦點上便得到平行光束。放在 2F 光線會聚；放在 F 以內光線散開；燈泡放得很遠，只會在 F 附近會聚成一點。',
   r'Rays through the principal focus emerge parallel to the axis, so a bulb at F gives a parallel beam. At 2F the rays converge; within F they diverge; a very distant bulb would have its light converged near F.')

# R24 中：由方格求焦距（光線折射後平行）
mc(2, r'下圖按比例顯示一條由物體頂端發出的光線經凸透鏡折射後的路徑，每一小格代表 3 cm。透鏡的焦點沒有標示。透鏡的焦距是多少？',
   r'The figure shows, to scale, the path of a ray from the top of an object after refraction by a convex lens. Each small square represents 3 cm. The foci of the lens are not marked. What is the focal length of the lens?',
   '15 cm', ['6 cm', '7.5 cm', '30 cm'], 'B',
   r'光線折射後平行於主軸，所以它射到透鏡前必定經過入射一邊的主焦點。光線在透鏡左方 5 格處穿過主軸，$f=5\times3=15$ cm。A：用了光線在透鏡上的高度 2 格；C：除以 2；D：把該點誤當 2F 而乘 2。',
   r'The ray emerges parallel to the axis, so before the lens it must pass through the principal focus on the incident side. It crosses the axis 5 squares left of the lens: $f=5\times3=15$ cm. A uses the height of 2 squares at the lens; C halves the answer; D wrongly treats the point as 2F and doubles.',
   **figs(lambda L: LF(L, 'cx', None, (-11, 9), (-4, 4), objs=[(-10, 2)], rays=[[(-10, 2), (0, -2)], [(0, -2), (8.5, -2)]])))

# R25 難：物體在主焦點
mc(3, r'一個物體豎立在凸透鏡的主焦點上。以下哪些有關由物體頂端發出、經透鏡折射的光線的陳述是正確的？\\(1) 所有折射光線互相平行。\\(2) 所有折射光線都平行於主軸。\\(3) 屏幕放在透鏡另一邊任何位置都不能得到清晰的像。',
   r'An object stands upright at the principal focus of a convex lens. Which of the following statements about the rays from the top of the object after refraction by the lens is/are correct?\\(1) All the refracted rays are parallel to one another.\\(2) All the refracted rays are parallel to the principal axis.\\(3) No sharp image can be obtained on a screen placed anywhere on the other side of the lens.',
   st('13'), [st('12'), st('2'), st('3')], 'A',
   r'物頂在焦平面上，由它發出的光線折射後互相平行，(1) 正確。經光心的光線不偏折，斜向下前進，並不平行於主軸，所以 (2) 錯（只有物頂的平行光線折射後經 F，也不平行於主軸）。折射光線不相交，像在無限遠，(3) 正確。',
   r'The object top lies on the focal plane, so the rays from it emerge parallel to one another: (1) is correct. The ray through O is undeviated and slopes downwards, so the rays are not parallel to the axis: (2) is wrong. The refracted rays never meet (image at infinity), so (3) is correct.')

# R27 難：平行光線射到屏幕的位置
_y = 2.0 * (1 - 25 / 10)
mc(3, r'一塊凸透鏡的焦距為 10 cm。一條平行於主軸、在主軸上方 2.0 cm 的光線射向透鏡。一塊屏幕放在透鏡另一邊、與透鏡相距 25 cm 處，並垂直於主軸。光線射到屏幕上的哪一點？',
   r'A convex lens has a focal length of 10 cm. A ray parallel to the principal axis and 2.0 cm above it travels towards the lens. A screen is placed perpendicular to the axis on the other side, 25 cm from the lens. Where does the ray hit the screen?',
   ('主軸下方 %s cm' % sf(-_y, 2), '%s cm below the axis' % sf(-_y, 2)),
   [('主軸上方 %s cm' % sf(-_y, 2), '%s cm above the axis' % sf(-_y, 2)), ('主軸下方 5.0 cm', '5.0 cm below the axis'),
    ('主軸下方 1.2 cm', '1.2 cm below the axis')], 'C',
   r'光線經 F（透鏡後 10 cm）穿過主軸後到主軸下方。由 F 到屏幕距離 15 cm，相似三角形：$\dfrac{y}{15}=\dfrac{2.0}{10}$，$y=%s$ cm，在主軸下方。A 漏了光線已越過主軸；B 用了 $2.0\times\frac{25}{10}$；D 用了 $2.0\times\frac{15}{25}$。' % sf(-_y, 2),
   r'The ray crosses the axis at F (10 cm behind the lens) and goes below it. From F to the screen is 15 cm. Similar triangles: $\dfrac{y}{15}=\dfrac{2.0}{10}$, $y=%s$ cm below the axis. A forgets that the ray has crossed the axis; B uses $2.0\times\frac{25}{10}$; D uses $2.0\times\frac{15}{25}$.' % sf(-_y, 2))

# R29 易：薄透鏡只畫一次折射
mc(1, r'畫透鏡光線圖時，光線只在代表透鏡的直線上屈折一次，而不在透鏡兩個表面各屈折一次。這樣做的原因是',
   r'In a lens ray diagram, each ray is bent only once, at the line representing the lens, instead of at each of the two surfaces. This is because',
   ('透鏡很薄，兩次折射可以當作在透鏡中央一次完成。', 'the lens is thin, so the two refractions can be treated as one at the centre of the lens.'),
   [('光線在透鏡第一個表面完全不會折射。', 'no refraction occurs at the first surface of the lens.'),
    ('光線在透鏡內的速率與在空氣中相同。', 'light travels at the same speed in the lens as in air.'),
    ('光線只在透鏡第二個表面折射。', 'refraction occurs only at the second surface of the lens.')], 'D',
   r'光線其實在兩個表面都會折射，但薄透鏡的厚度遠小於物距和像距，所以把兩次折射合併成在中央直線上一次，誤差很小。其餘選項都與事實不符：光在玻璃中較慢，兩個表面都會折射。',
   r'Refraction actually happens at both surfaces, but a thin lens is much thinner than the object and image distances, so the two refractions are combined into one at the centre line with little error. The other options are false: light is slower in glass and both surfaces refract.')

# R30 難：透鏡太小，經 F 的光線射不到透鏡
mc(3, r'下圖中，物體放在一塊直徑很小的凸透鏡前，F 為主焦點。由物體頂端經過左方 F 的光線在透鏡下方經過，射不到透鏡。以下哪些陳述是正確的？\\(1) 透鏡仍然形成物體的完整的像。\\(2) 像的位置與透鏡較大時相同。\\(3) 只有像的上半部能夠形成。',
   r'In the figure, an object is placed in front of a convex lens of very small diameter. F is a principal focus. The ray from the top of the object through F on the left passes below the lens and does not hit it. Which of the following statements is/are correct?\\(1) The lens still forms a complete image of the object.\\(2) The position of the image is the same as when the lens is larger.\\(3) Only the upper half of the image can be formed.',
   st('12'), [st('1'), st('3'), st('23')], 'B',
   r'特殊光線只是用來\textbf{找出}像的位置的工具，並不需要真的射到透鏡。物體每一點都有其他光線射到透鏡並會聚於像點，所以像完整，位置不變（由焦距及物距決定），只是較暗。(3) 錯。',
   r'Special rays are only tools for \textbf{locating} the image; they need not actually hit the lens. Other rays from every point of the object pass through the lens and converge at the image, so the image is complete and in the same position (fixed by $f$ and $u$), only dimmer. (3) is wrong.',
   **figs(lambda L: LF(L, 'cx', 3, (-7, 7), (-4.5, 4), grid=False, lensH=2.8, objs=[(-5, 2.5)],
                       rays=[[(-5, 2.5), (-3, 0)], [(-3, 0), (0.4, -4.25)]])))

# R31 易：經左方 F 射到透鏡上方 2 cm
mc(1, r'一條光線經過凸透鏡左方的主焦點，射到透鏡上主軸上方 2 cm 的一點。光線折射後怎樣前進？',
   r'A ray passes through the principal focus on the left of a convex lens and strikes the lens at a point 2 cm above the principal axis. How does the ray travel after refraction?',
   ('在主軸上方 2 cm 處平行於主軸前進', 'Parallel to the axis, 2 cm above it'),
   [('在主軸下方 2 cm 處平行於主軸前進', 'Parallel to the axis, 2 cm below it'),
    ('經過透鏡右方的主焦點', 'Through the principal focus on the right of the lens'),
    ('經過透鏡右方的 2F', 'Through 2F on the right of the lens')], 'A',
   r'經入射一邊主焦點的光線折射後平行於主軸，而且就在它射到透鏡的高度（主軸上方 2 cm）前進。B 弄錯方向；C 是平行光線的規則；D 沒有根據。',
   r'A ray through the principal focus on the incident side emerges parallel to the axis, at the height where it meets the lens (2 cm above the axis). B has the wrong side; C is the rule for a parallel ray; D has no basis.')

# R34 中：倒掛物體在 2F
_L = 'D'
_pp = assign(_L, (8, 2), [(8, -2), (4, 2), (6, 1)])
lab_mc(2, r'下圖按比例繪畫。一個物體由主軸向下倒掛在凸透鏡前的 2F 處，F 為主焦點。物體末端的像位於哪一點？',
       r'The figure is drawn to scale. An object hangs downwards from the principal axis at 2F in front of a convex lens. F is a principal focus. At which point is the image of the tip of the object?',
       _L,
       r'由物體末端 $(-8,-2)$ 發出的平行光線在主軸下方 2 格射到透鏡，折射後經右方 F 向上；經光心的光線由 $(-8,-2)$ 直線向上。兩線交於 $(8,2)$：像在 2F，與物同大，倒立（物體向下，像向上）。$(8,-2)$ 沒有倒立；$(4,2)$ 誤以為像在 F；$(6,1)$ 誤以為縮小。',
       r'The parallel ray from the tip $(-8,-2)$ meets the lens 2 squares below the axis and passes upwards through F on the right; the ray through O goes straight up from $(-8,-2)$. They meet at $(8,2)$: the image is at 2F, same size and inverted (the object points down, the image points up). $(8,-2)$ is not inverted; $(4,2)$ puts the image at F; $(6,1)$ assumes a diminished image.',
       **figs(lambda L: LF(L, 'cx', 4, (-10, 11), (-4, 4), F2=True, Fpos=('above', 'below'), F2pos=('above', 'below'), objs=[(-8, -2)], pts=[(x, y, lab, 'right') for lab, (x, y) in _pp])))

# R35 易：兩條折射光線的交點
mc(1, r'由物體頂端發出的兩條特殊光線經凸透鏡折射後，在透鏡另一邊相交於一點 X。X 是',
   r'Two special rays from the top of an object cross at a point X on the other side of a convex lens after refraction. X is',
   ('物體頂端的實像。', 'the real image of the top of the object.'),
   [('透鏡的主焦點。', 'the principal focus of the lens.'), ('物體頂端的虛像。', 'the virtual image of the top of the object.'),
    ('透鏡的光心。', 'the optical centre of the lens.')], 'A',
   r'由物頂發出的光線折射後真的會聚於 X，所以 X 是物頂的\textbf{實像}，可以投射在屏幕上。只有平行於主軸的光線才會聚於主焦點；虛像是反向延長線的交點；光心在透鏡上。',
   r'The rays from the object top actually meet at X after refraction, so X is the \textbf{real image} of the top and can be formed on a screen. Only rays parallel to the axis meet at the focus; a virtual image is where backward extensions meet; O is on the lens.')

# R36 中：折射後經右方 F 的光線
mc(2, r'一個高 3 cm 的物體豎立在凸透鏡前的主軸上。一條由物體頂端發出的光線經透鏡折射後經過透鏡右方的主焦點。以下哪一項必定正確？',
   r'An object 3 cm tall stands on the principal axis in front of a convex lens. A ray from the top of the object passes through the principal focus on the right of the lens after refraction. Which of the following must be correct?',
   ('這條光線射到透鏡前平行於主軸，並在主軸上方 3 cm 處射到透鏡。', 'Before reaching the lens the ray was parallel to the axis and struck the lens 3 cm above the axis.'),
   [('這條光線射到透鏡前經過透鏡左方的主焦點。', 'Before reaching the lens the ray passed through the principal focus on the left.'),
    ('這條光線射向透鏡的光心。', 'The ray was travelling towards the optical centre of the lens.'),
    ('這條光線在主軸上方 1.5 cm 處射到透鏡。', 'The ray struck the lens 1.5 cm above the axis.')], 'C',
   r'把規則倒過來：折射後經過另一邊 F 的光線，入射時必定平行於主軸。光線由物頂（高 3 cm）平行射出，所以在主軸上方 3 cm 射到透鏡。經左方 F 的光線折射後平行；經光心的光線不經 F。',
   r'Reverse the rule: a ray that passes through F on the other side after refraction must have been parallel to the axis. It leaves the object top (3 cm high) parallel to the axis, so it meets the lens 3 cm above the axis. A ray through the left F emerges parallel; a ray through O does not pass through F.')

# R37 難：主軸上的點光源，非特殊光線
_v = 12 * 4 / (12 - 4)
mc(3, r'下圖按比例繪畫。一個點光源 S 放在凸透鏡的主軸上，F 為主焦點。由 S 發出的一條光線射到透鏡上主軸上方 3 格的一點。這條光線折射後在透鏡右方多遠處穿過主軸？',
   r'The figure is drawn to scale. A point source S is on the principal axis of a convex lens. F is a principal focus. A ray from S strikes the lens at a point 3 squares above the axis. How far to the right of the lens does the refracted ray cross the axis?',
   ('%s 格' % g(_v), '%s squares' % g(_v)),
   [('4 格', '4 squares'), ('8 格', '8 squares'), ('12 格', '12 squares')], 'B',
   r'畫一條經光心、與入射光線平行的輔助線（斜率 $\frac{3}{12}$），它不偏折，在焦平面（右方 4 格）上的高度為 1 格。平行的光線折射後會聚於焦平面同一點，所以入射光線折射後經過 $(0,3)$ 及 $(4,1)$，每 4 格下降 2 格，在右方 %s 格處穿過主軸。A：誤以為經 F；C：誤以為在 2F；D：誤以為對稱。' % g(_v),
   r'Draw a construction ray through O parallel to the incident ray (gradient $\frac{3}{12}$); it is undeviated and is 1 square high at the focal plane (4 squares right). Parallel rays meet at the same point on the focal plane, so the refracted ray passes through $(0,3)$ and $(4,1)$, dropping 2 squares every 4 squares, and crosses the axis %s squares right of the lens. A assumes it passes through F; C assumes 2F; D assumes symmetry.' % g(_v),
   **figs(lambda L: LF(L, 'cx', 4, (-13, 10), (-4, 4), rays=[[(-12, 0), (0, 3)]], pts=[(-12, 0, 'S', 'above left')])))

# R38 中：物體在透鏡右方（光線向左行）
_L = 'D'
_pp = assign(_L, (-4.5, -1), [(4.5, -1), (-6, -2), (-4.5, 1)])
lab_mc(2, r'下圖按比例繪畫。一個物體放在凸透鏡的\textbf{右方}，光由物體向左射向透鏡，F 為主焦點。物體頂端的像位於哪一點？',
       r'The figure is drawn to scale. An object is placed on the \textbf{right} of a convex lens, and light travels from the object to the left towards the lens. F is a principal focus. At which point is the image of the top of the object?',
       _L,
       r'由物頂 $(9,2)$ 向左的平行光線在主軸上方 2 格射到透鏡，折射後經\textbf{左方}的 F $(-3,0)$；經光心的光線由 $(9,2)$ 直線向左下。兩線交於 $(-4.5,-1)$：透鏡左方 4.5 格、主軸下方 1 格的倒立實像。$(4.5,-1)$ 把像放錯一邊；$(-6,-2)$ 以為像在 2F 且與物同大；$(-4.5,1)$ 沒有倒立。',
       r'The parallel ray from the object top $(9,2)$ travels left, meets the lens 2 squares above the axis and passes through F on the \textbf{left} $(-3,0)$; the ray through O goes straight from $(9,2)$. They meet at $(-4.5,-1)$: an inverted real image 4.5 squares left of the lens, 1 square below the axis. $(4.5,-1)$ is on the wrong side; $(-6,-2)$ assumes the image is at 2F with the same size; $(-4.5,1)$ is not inverted.',
       **figs(lambda L: LF(L, 'cx', 3, (-7, 11), (-4, 4), objs=[(9, 2)], pts=[(x, y, lab, 'below') for lab, (x, y) in _pp])))

# R39 易：沿主軸的光線
mc(1, r'一條光線沿凸透鏡的主軸射向透鏡。光線離開透鏡後',
   r'A ray of light travels along the principal axis towards a convex lens. After leaving the lens, the ray',
   ('沿主軸繼續前進，不偏折。', 'continues along the axis without deviation.'),
   [('向主軸上方偏折。', 'bends above the axis.'), ('向主軸下方偏折。', 'bends below the axis.'),
    ('在主焦點停下來。', 'stops at the principal focus.')], 'B',
   r'沿主軸的光線經過光心，而且垂直射入透鏡兩面，所以不偏折，繼續沿主軸前進（並經過另一邊的 F）。光線不會停下來。',
   r'A ray along the axis passes through the optical centre and meets both faces normally, so it is undeviated and continues along the axis (passing through F on the other side). Light does not stop.')

# R41 中：由物體及實像找右方主焦點
_L = 'C'
_pp = assign(_L, 4, [2, 3, 6])
lab_mc(2, r'下圖按比例顯示一個物體及它經凸透鏡所成的實像。透鏡右方的主焦點在哪一點？',
       r'The figure shows, to scale, an object and its real image formed by a convex lens. Where is the principal focus on the right of the lens?',
       _L,
       r'由物頂平行於主軸的光線在主軸上方 2 格射到透鏡，折射後必定經過像頂 $(6,-1)$ 及右方的 F。連接 $(0,2)$ 與 $(6,-1)$，每 2 格下降 1 格，在透鏡右方 4 格處穿過主軸，所以 F 在右方 4 格。像距 6 格不是焦距。',
       r'The ray from the object top parallel to the axis meets the lens 2 squares above the axis and must pass through both the image top $(6,-1)$ and F on the right. The line from $(0,2)$ to $(6,-1)$ drops 1 square every 2 squares and crosses the axis 4 squares right of the lens, so F is there. The image distance of 6 squares is not the focal length.',
       **figs(lambda L: LF(L, 'cx', None, (-13, 9), (-3, 3), objs=[(-12, 2)], imgs=[(6, -1, '', '', True)],
                           pts=[(x, 0, lab, 'above') for lab, x in _pp])))

# =====================================================================
# concave：MC（17）
# =====================================================================
T = 'concave'

# C1 易：平行光線經凹透鏡（候選）
_L = 'D'
_ok = (0, 2, 6, 5)
_w = [(0, 2, 8.5, 2 - 8.5 * 0.5), (0, 2, 8.5, 2), (0, 2, 8.5, 2 + 8.5 * 0.25)]
_c = [(a[0], a[1], a[2], a[3], lab, 'right' if a[2] > 8 else 'above right') for lab, a in assign(_L, _ok, _w)]
lab_mc(1, r'一條光線平行於主軸射向一塊凹透鏡，如圖所示。F 為主焦點。光線離開透鏡後沿哪一條路徑前進？',
       r'A ray parallel to the principal axis travels towards a concave lens, as shown. F is a principal focus. Which path does the ray follow after leaving the lens?',
       _L,
       r'凹透鏡令平行光線向外（離開主軸）偏折，折射光線的反向延長線經過\textbf{入射一邊}（左方）的 F。由左方 F $(-4,0)$ 到 $(0,2)$，每 4 格上升 2 格，所以折射光線沿同一斜率向上。經過右方 F 的是凸透鏡的情況；其餘兩條斜率不對。',
       r'A concave lens bends a parallel ray away from the axis; the backward extension of the refracted ray passes through F on the \textbf{incident} (left) side. From F $(-4,0)$ to $(0,2)$ the line rises 2 squares in 4, so the refracted ray continues upwards with this gradient. Passing through F on the right is the convex-lens case; the other two have the wrong gradient.',
       **figs(lambda L: LF(L, 'cc', 4, (-10, 10), (-4, 5.5), grid=False, lensH=3.4, rays=[[(-9.5, 2), (0, 2)]], cands=_c)))

# C2 易：光線由右方射向左方 F
_L = 'A'
_ok = (0, 1, -9.5, 1)
_w = [(0, 1, -9.5, 1 - 9.5 * 0.25), (0, 1, -9.5, 3.4), (0, 1, -9.5, -3.2)]
_c = [(a[0], a[1], a[2], a[3], lab, 'left') for lab, a in assign(_L, _ok, _w)]
lab_mc(1, r'一條光線由凹透鏡\textbf{右方}射來（光線向左行），它的方向對準透鏡\textbf{左方}的主焦點 F，如圖所示。光線離開透鏡後沿哪一條路徑前進？',
       r'A ray travels from the \textbf{right} towards a concave lens (the light travels to the left). It is directed towards the principal focus F on the \textbf{left} of the lens, as shown. Which path does the ray follow after leaving the lens?',
       _L,
       r'射向凹透鏡\textbf{另一邊}主焦點的光線，折射後平行於主軸。光線由右方射來，對準左方的 F，所以折射後在原來的高度平行於主軸向左前進。沿原方向經過 F 是以為不偏折；向主軸偏折是凸透鏡的特性。',
       r'A ray directed towards the principal focus on the \textbf{other} side of a concave lens emerges parallel to the axis. This ray comes from the right aiming at F on the left, so it travels left parallel to the axis. Continuing through F assumes no deviation; bending towards the axis is convex-lens behaviour.',
       **figs(lambda L: LF(L, 'cc', 4, (-10, 10), (-4, 4), grid=False, rays=[[(9, 3.25), (0, 1)]], cands=_c)))

# C3 易：像的位置
mc(1, r'一個實物放在凹透鏡前。不論物體放在哪裏，所成的像必定位於',
   r'A real object is placed in front of a concave lens. Wherever the object is placed, the image is always located',
   ('與物體同一邊，在主焦點與透鏡之間。', 'on the same side as the object, between the principal focus and the lens.'),
   [('透鏡另一邊的主焦點以外。', 'beyond the principal focus on the other side of the lens.'),
    ('透鏡另一邊的主焦點與 2F 之間。', 'between the principal focus and 2F on the other side of the lens.'),
    ('與物體同一邊，在主焦點以外。', 'on the same side as the object, beyond the principal focus.')], 'D',
   r'平行光線的反向延長線由透鏡伸向入射一邊的 F，像頂必定在這條延長線上；經光心的光線又令像在物體與透鏡之間。所以像與物體在同一邊，位於 F 與透鏡之間（正立、縮小的虛像）。A、B 把像放在另一邊，是實像的位置；C 錯在像不會在 F 以外。',
   r'The backward extension of the parallel ray runs from the lens to F on the incident side, and the image top must lie on it; the ray through O keeps the image between the object and the lens. So the image is on the same side as the object, between F and the lens (virtual, upright, diminished). A and B put it on the other side, where a real image would be; C is wrong as the image is never beyond F.')

# C4 易：凹透鏡的虛焦點
mc(1, r'凹透鏡的主焦點稱為「虛焦點」。這是因為',
   r'The principal focus of a concave lens is called a "virtual focus". This is because',
   ('平行於主軸的光線折射後看似由該點發散出來，但光線並沒有真的經過它。', 'rays parallel to the axis appear to diverge from that point after refraction, but they do not actually pass through it.'),
   [('平行於主軸的光線折射後真的會聚於該點，但光很弱。', 'rays parallel to the axis really converge at that point after refraction, but the light is weak.'),
    ('該點位於透鏡之內。', 'that point lies inside the lens.'),
    ('凹透鏡的焦距是負數，所以該點不存在。', 'the focal length of a concave lens is negative, so the point does not exist.')], 'A',
   r'凹透鏡令平行光線散開，散開光線的\textbf{反向延長線}相交於主焦點，光線本身沒有經過它，所以它是虛焦點，不能在屏幕上得到光點。焦點不在透鏡內；焦點存在，只是虛的。',
   r'A concave lens spreads out parallel rays; the \textbf{backward extensions} of the diverging rays meet at the principal focus, but the rays themselves never pass through it, so it is virtual and no light spot can be obtained on a screen. The focus is not inside the lens; it exists but is virtual.')

# C5 易：光線箱 + 凹透鏡
mc(1, r'光線箱射出三條平行於主軸的光線，射向一塊柱面凹透鏡。下列哪一項正確描述離開透鏡的光線？',
   r'A ray box gives three rays parallel to the principal axis, which travel towards a cylindrical concave lens. Which of the following correctly describes the rays leaving the lens?',
   ('光線互相散開，把它們向後延長，延長線相交於入射一邊的主焦點。', 'They spread out, and their backward extensions meet at the principal focus on the incident side.'),
   [('光線會聚於透鏡另一邊的主焦點，然後散開。', 'They converge at the principal focus on the other side and then spread out.'),
    ('光線互相散開，延長線相交於透鏡另一邊的主焦點。', 'They spread out, and their extensions meet at the principal focus on the other side.'),
    ('中間的光線不偏折，上下兩條光線向主軸偏折。', 'The middle ray is undeviated; the upper and lower rays bend towards the axis.')], 'B',
   r'凹透鏡是發散透鏡：上下兩條光線向外（離開主軸）偏折，中間沿主軸的光線不偏折；散開光線的反向延長線交於入射一邊的 F。A、D 描述凸透鏡；C 把虛焦點放錯一邊。',
   r'A concave lens is a diverging lens: the upper and lower rays bend away from the axis, the middle ray along the axis is undeviated, and the backward extensions meet at F on the incident side. A and D describe a convex lens; C puts the virtual focus on the wrong side.')

# C6 中：平行光線折射後在右方 F 處的高度
_L = 'D'
_pp = assign(_L, 4, [1, 2, 3])
lab_mc(2, r'下圖按比例繪畫。一條在主軸上方 2 格、平行於主軸的光線射向一塊凹透鏡，F 為主焦點。虛線經過透鏡右方的 F 並垂直於主軸。光線折射後在哪一點與虛線相交？',
       r'The figure is drawn to scale. A ray parallel to the principal axis and 2 squares above it travels towards a concave lens. F is a principal focus. The dashed line passes through F on the right of the lens and is perpendicular to the axis. At which point does the refracted ray cross the dashed line?',
       _L,
       r'折射光線的反向延長線經左方 F $(-4,0)$。由 $(-4,0)$ 到 $(0,2)$ 上升 2 格，再向右 4 格又上升 2 格，所以在虛線上主軸上方 4 格。2 格是以為光線不偏折；1 格是以為光線向主軸偏折；3 格計錯斜率。',
       r'The backward extension of the refracted ray passes through F on the left $(-4,0)$. From $(-4,0)$ to $(0,2)$ it rises 2 squares, and in the next 4 squares it rises another 2, so it crosses the dashed line 4 squares above the axis. 2 squares assumes no deviation; 1 square assumes bending towards the axis; 3 squares uses a wrong gradient.',
       **figs(lambda L: LF(L, 'cc', 4, (-9, 9), (-3, 5), rays=[[(-8.5, 2), (0, 2)]],
                           pts=[(4, y, lab, 'right') for lab, y in _pp],
                           extra=r'\draw[line width=0.6pt,dash pattern=on 3pt off 2pt] (4,-2.8) -- (4,4.8);')))

# C7 中：由方格找凹透鏡的像頂
_L = 'A'
_pp = assign(_L, (-4, 1), [(4, -1), (-6, 1.5), (-4, 3)])
lab_mc(2, r'下圖按比例顯示一個物體及一塊凹透鏡，F 為主焦點。物體頂端的像位於哪一點？',
       r'The figure shows, to scale, an object and a concave lens. F is a principal focus. At which point is the image of the top of the object?',
       _L,
       r'平行光線在主軸上方 3 格射到透鏡，折射光線的反向延長線由 $(0,3)$ 伸向左方 F $(-6,0)$；經光心的光線由 $(-12,3)$ 直線經 O。兩線交於 $(-4,1)$：與物體同一邊、正立、縮小的虛像。$(4,-1)$ 是實像的想法；$(-6,1.5)$ 以為像在 F；$(-4,3)$ 沒有縮小。',
       r'The parallel ray meets the lens 3 squares above the axis; the backward extension of the refracted ray runs from $(0,3)$ to F on the left $(-6,0)$. The ray through O goes straight from $(-12,3)$. They meet at $(-4,1)$: a virtual, upright, diminished image on the same side as the object. $(4,-1)$ is a real-image idea; $(-6,1.5)$ puts the image at F; $(-4,3)$ is not diminished.',
       **figs(lambda L: LF(L, 'cc', 6, (-13, 8), (-3, 4), objs=[(-12, 3)], pts=[(x, y, lab, 'right') for lab, (x, y) in _pp])))

# C8 中：判斷題
mc(2, r'以下哪些關於凹透鏡光線的陳述是正確的？\\(1) 射向光心的光線離開透鏡後不偏折。\\(2) 射向透鏡另一邊主焦點的光線，折射後平行於主軸。\\(3) 平行於主軸的光線，折射後經過透鏡另一邊的主焦點。',
   r'Which of the following statements about rays through a concave lens is/are correct?\\(1) A ray towards the optical centre is undeviated after leaving the lens.\\(2) A ray directed towards the principal focus on the other side of the lens emerges parallel to the axis.\\(3) A ray parallel to the axis passes through the principal focus on the other side of the lens after refraction.',
   st('12'), [st('1'), st('2'), st('13')], 'D',
   r'(1)、(2) 正確。(3) 錯：平行光線經凹透鏡後向外散開，是它的\textbf{反向延長線}經過\textbf{入射一邊}的主焦點；經另一邊主焦點的是凸透鏡。',
   r'(1) and (2) are correct. (3) is wrong: a parallel ray diverges after a concave lens; it is its \textbf{backward extension} that passes through F on the \textbf{incident} side. Passing through F on the other side is convex-lens behaviour.')

# C9 中：光束直徑
_d = 4.0 * (10 + 10) / 10
mc(2, r'一束直徑 4.0 cm 的平行光沿主軸射向一塊焦距為 10 cm 的凹透鏡。在透鏡後 10 cm 處放一塊垂直於主軸的屏幕。屏幕上光斑的直徑是多少？',
   r'A parallel beam of light of diameter 4.0 cm travels along the principal axis towards a concave lens of focal length 10 cm. A screen is placed perpendicular to the axis 10 cm behind the lens. What is the diameter of the light patch on the screen?',
   '%s cm' % sf(_d, 2), ['2.0 cm', '4.0 cm', '16 cm'], 'C',
   r'散開光線看似由入射一邊的 F 發出（透鏡前 10 cm）。屏幕與 F 相距 $10+10=20$ cm，相似三角形：$\dfrac{d}{4.0}=\dfrac{20}{10}$，$d=%s$ cm。A：誤以為光束會聚；B：以為光線不偏折；D：把半徑和直徑混淆，多乘 2。' % sf(_d, 2),
   r'The diverging rays appear to come from F on the incident side (10 cm in front of the lens). The screen is $10+10=20$ cm from F. Similar triangles: $\dfrac{d}{4.0}=\dfrac{20}{10}$, $d=%s$ cm. A assumes the beam converges; B assumes no deviation; D mixes up radius and diameter.' % sf(_d, 2))

# C10 中：眼睛透過凹透鏡看像，光線經透鏡哪一點
_L = 'B'
_pp = assign(_L, 2, [3, 1, -1])
lab_mc(2, r'下圖按比例繪畫。眼睛 E 透過一塊凹透鏡觀看物體，看見物體的虛像（虛線箭咀），F 為主焦點。由物體頂端發出、進入眼睛的光線經過透鏡上哪一點？',
       r'The figure is drawn to scale. An eye E looks at an object through a concave lens and sees a virtual image of it (dashed arrow). F is a principal focus. A ray from the top of the object enters the eye. Through which point on the lens does this ray pass?',
       _L,
       r'進入眼睛的光線看似由像頂發出，所以把像頂 $(-4,1)$ 與 E $(8,4)$ 連成直線，它與透鏡相交於主軸上方 2 格，光線就在這點穿過透鏡（由物頂射到該點，再射向 E）。主軸上方 3 格是平行光線的位置，它折射後不會射向 E。',
       r'The ray entering the eye appears to come from the image top, so join the image top $(-4,1)$ to E $(8,4)$. This line meets the lens 2 squares above the axis, which is where the ray passes through the lens (from the object top to that point, then to E). The point 3 squares up is where the parallel ray hits; it does not reach E.',
       **figs(lambda L: LF(L, 'cc', 6, (-13, 10), (-3, 5), objs=[(-12, 3)], imgs=[(-4, 1, '', '', False)],
                           pts=[(0, y, lab, 'right') for lab, y in _pp], extra=eye(8.4, 4, 180, 'E', 0.9))))

# C11 難：非特殊光線經凹透鏡（候選）
_L = 'A'
_ok = (0, 1.5, 9, 1.5 + 9 * 0.125)
_w = [(0, 1.5, 9, 1.5 - 9 * 0.125), (0, 1.5, 9, 1.5 - 9 * 0.25), (0, 1.5, 9, 1.5 + 9 * 0.25)]
_c = [(a[0], a[1], a[2], a[3], lab, 'right') for lab, a in assign(_L, _ok, _w)]
lab_mc(3, r'下圖按比例顯示一個物體及一塊凹透鏡，F 為主焦點。一條由物體頂端發出的光線射到透鏡上主軸上方 1.5 格的一點。光線離開透鏡後沿哪一條路徑前進？',
       r'The figure shows, to scale, an object and a concave lens. F is a principal focus. A ray from the top of the object strikes the lens at a point 1.5 squares above the axis. Which path does the ray follow after leaving the lens?',
       _L,
       r'先用兩條特殊光線找像：平行光線延長線由 $(0,3)$ 伸向左方 F $(-6,0)$，與經光心的光線交於 $(-4,1)$，這是像頂。由物頂發出的所有光線折射後都看似由像頂發出，所以折射光線在 $(-4,1)$ 與 $(0,1.5)$ 的連線上，每 8 格上升 1 格，即路徑 P。Q 是不偏折；R 誤用「經另一邊 F」；S 是看似由 F 發出（只適用於平行光線）。',
       r'First locate the image with two special rays: the extension of the parallel ray from $(0,3)$ to F $(-6,0)$ meets the ray through O at $(-4,1)$, the image top. All rays from the object top appear to come from the image top after refraction, so the refracted ray lies on the line through $(-4,1)$ and $(0,1.5)$, rising 1 square every 8 squares: path P. Q is undeviated; R wrongly goes through F on the other side; S appears to come from F, which applies only to a parallel ray.',
       **figs(lambda L: LF(L, 'cc', 6, (-13, 10), (-3, 5), objs=[(-12, 3)], rays=[[(-12, 3), (0, 1.5)]], cands=_c)))

# C12 難：主軸上的點光源（凹透鏡）
_x = 24 * 12 / (24 + 12)
mc(3, r'一塊凹透鏡的焦距為 12 cm。一個點光源放在透鏡前、主軸上與透鏡相距 24 cm 處。由光源發出的一條光線射到透鏡上主軸上方一點，折射後向外散開。折射光線的反向延長線在透鏡前多遠處與主軸相交？',
   r'A concave lens has a focal length of 12 cm. A point source is placed on the principal axis 24 cm in front of the lens. A ray from the source strikes the lens at a point above the axis and diverges after refraction. How far in front of the lens does the backward extension of the refracted ray cross the axis?',
   '%s cm' % g(_x), ['4 cm', '6 cm', '12 cm'], 'C',
   r'設光線射到透鏡的高度為 $h$，入射斜率 $\frac{h}{24}$。畫一條經光心、平行於入射光線的輔助線，它不偏折；在透鏡前 12 cm（焦平面）處高 $-\frac{h}{2}$。平行光線經凹透鏡後看似由焦平面上同一點發出，所以折射光線看似由 $(-12,-\frac{h}{2})$ 發出並經過 $(0,h)$，斜率 $\frac{1.5h}{12}=\frac{h}{8}$，延長線在透鏡前 %s cm 與主軸相交（與 $h$ 無關，即虛像點）。A 是 $\frac{f}{3}$；B 是 $\frac{f}{2}$；D 誤以為經 F。' % g(_x),
   r'Let the ray meet the lens at height $h$; its gradient is $\frac{h}{24}$. Draw a construction ray through O parallel to it; it is undeviated and is at height $-\frac{h}{2}$ at 12 cm in front of the lens (the focal plane). Parallel rays leaving a concave lens appear to come from the same point on the focal plane, so the refracted ray appears to come from $(-12,-\frac{h}{2})$ and passes $(0,h)$, gradient $\frac{1.5h}{12}=\frac{h}{8}$. Its extension crosses the axis %s cm in front of the lens (independent of $h$: the virtual image point). A is $\frac{f}{3}$; B is $\frac{f}{2}$; D assumes it passes through F.' % g(_x))

# C13 中：由光線圖讀像高
mc(2, r'下圖按比例顯示由物體頂端發出的兩條光線經一塊凹透鏡折射後的路徑，虛線是反向延長線，每一小格代表 2 cm。像高多少？',
   r'The figure shows, to scale, the paths of two rays from the top of an object after refraction by a concave lens. The dashed line is a backward extension. Each small square represents 2 cm. What is the height of the image?',
   '3.0 cm', ['1.5 cm', '6.0 cm', '2.0 cm'], 'D',
   r'像頂是延長線與經光心光線的交點：在透鏡左方 3 格、主軸上方 1.5 格。像高 $=1.5\times2=3.0$ cm。A 只數格數；B 是物高；C 計錯比例。',
   r'The image top is where the extension meets the ray through O: 3 squares left of the lens and 1.5 squares above the axis. Image height $=1.5\times2=3.0$ cm. A gives the number of squares; B is the object height; C uses a wrong ratio.',
   **figs(lambda L: LF(L, 'cc', None, (-8, 7), (-4, 6), objs=[(-6, 3)], rays=[[(-6, 3), (0, 3), (5, 5.5)], [(-6, 3), (0, 0), (6, -3)]],
                       exts=[(0, 3, -6, 0)])))

# C14 中：光線由右方平行射向凹透鏡
_L = 'A'
_ok = (0, 2, -6, 5)
_w = [(0, 2, -9.5, 2 - 9.5 * 0.5), (0, 2, -9.5, 2), (0, 2, -9.5, 2 + 9.5 * 0.25)]
_c = [(a[0], a[1], a[2], a[3], lab, 'left' if a[2] < -8 else 'above left') for lab, a in assign(_L, _ok, _w)]
lab_mc(2, r'一條光線由凹透鏡\textbf{右方}平行於主軸射來（光線向左行），如圖所示。F 為主焦點。光線離開透鏡後沿哪一條路徑前進？',
       r'A ray parallel to the principal axis travels from the \textbf{right} towards a concave lens (the light travels to the left), as shown. F is a principal focus. Which path does the ray follow after leaving the lens?',
       _L,
       r'光線由右方射來，入射一邊是右方。凹透鏡令光線向外偏折，折射光線的反向延長線經過\textbf{右方}的 F：由 $(4,0)$ 經 $(0,2)$ 延伸，即每向左 4 格上升 2 格。經左方 F 是凸透鏡；不偏折及斜率較小的路徑都不對。',
       r'The ray comes from the right, so the incident side is the right. A concave lens bends it away from the axis, and the backward extension of the refracted ray passes through F on the \textbf{right}: the line from $(4,0)$ through $(0,2)$, rising 2 squares for every 4 squares to the left. Passing through the left F is convex-lens behaviour; the undeviated and the shallower paths are wrong.',
       **figs(lambda L: LF(L, 'cc', 4, (-10, 10), (-4, 5.5), grid=False, lensH=3.4, rays=[[(9.5, 2), (0, 2)]], cands=_c)))

# C15 中：凸與凹透鏡共通之處
mc(2, r'以下哪些陳述對凸透鏡和凹透鏡\textbf{都}正確？\\(1) 射向光心的光線不偏折。\\(2) 平行於主軸的光線折射後，光線本身或其反向延長線經過一個主焦點。\\(3) 透鏡可為實物形成實像。',
   r'Which of the following statements is/are correct for \textbf{both} convex and concave lenses?\\(1) A ray towards the optical centre is undeviated.\\(2) After refraction, a ray parallel to the axis, or its backward extension, passes through a principal focus.\\(3) The lens can form a real image of a real object.',
   st('12'), [st('1'), st('2'), st('123')], 'B',
   r'(1)、(2) 兩種透鏡都適用：凸透鏡的平行光線經另一邊 F；凹透鏡的平行光線的反向延長線經入射一邊 F。(3) 只適用於凸透鏡；凹透鏡為實物形成的像必定是虛像。',
   r'(1) and (2) hold for both: for a convex lens the parallel ray passes through F on the other side; for a concave lens its backward extension passes through F on the incident side. (3) applies only to convex lenses; a concave lens always forms a virtual image of a real object.')

# C16 中：由光線求凹透鏡焦距
_f = 3 * 20 / (9 - 3)
mc(2, r'一條在主軸上方 3.0 cm、平行於主軸的光線射向一塊凹透鏡。在透鏡後 20 cm 處，折射光線在主軸上方 9.0 cm。透鏡的焦距是多少？',
   r'A ray parallel to the principal axis and 3.0 cm above it travels towards a concave lens. At 20 cm behind the lens, the refracted ray is 9.0 cm above the axis. What is the focal length of the lens?',
   '%s cm' % g(_f), ['6.7 cm', '20 cm', '30 cm'], 'B',
   r'折射光線每 20 cm 上升 $9.0-3.0=6.0$ cm。它的反向延長線經入射一邊的 F，由 F 到透鏡上升 3.0 cm，所以 $\dfrac{3.0}{f}=\dfrac{6.0}{20}$，$f=%s$ cm。A：$\frac{20}{3}$；C：把 20 cm 當焦距；D：用了 $\dfrac{9.0}{f}=\dfrac{6.0}{20}$。' % g(_f),
   r'The refracted ray rises $9.0-3.0=6.0$ cm over 20 cm. Its backward extension passes through F on the incident side, rising 3.0 cm from F to the lens, so $\dfrac{3.0}{f}=\dfrac{6.0}{20}$, $f=%s$ cm. A: $\frac{20}{3}$; C: 20 cm taken as $f$; D: uses $\dfrac{9.0}{f}=\dfrac{6.0}{20}$.' % g(_f))

# C17 難：物體在凹透鏡前 2F（與 SQ-C3、S 題「物在 F」區分）
_f17 = 9
_x17 = 2 * _f17 * _f17 / (2 * _f17 + _f17)   # 凹透鏡虛像距 = uf/(u+f)
assert abs(_x17 - 6) < 1e-9
mc(3, r'一個物體豎立在一塊焦距為 %d cm 的凹透鏡前 %d cm 處（即 2F 處）。利用兩條特殊光線，像與透鏡的距離是多少？' % (_f17, 2 * _f17),
   r'An object stands %d cm in front of a concave lens of focal length %d cm (i.e. at 2F). Using two special rays, what is the distance of the image from the lens?' % (2 * _f17, _f17),
   '%s cm' % g(_x17), ['4.5 cm', '9 cm', '18 cm'], 'D',
   r'設物頂在 $(-18,h)$。平行光線的反向延長線由 $(0,h)$ 伸向 F $(-9,0)$：$y=h\left(1+\dfrac{x}{9}\right)$；經光心的光線：$y=-\dfrac{h}{18}x$。兩線相交：$1+\dfrac{x}{9}=-\dfrac{x}{18}$，$x=-%s$，即像在透鏡前 %s cm，高 $\dfrac{h}{3}$（正立、縮小的虛像）。A 是物體在 F 時的答案（$\frac{f}{2}$）；B 以為像在 F；C 以為像在 2F（與凸透鏡 $u=2f$ 混淆）。' % (g(_x17), g(_x17)),
   r'Let the object top be at $(-18,h)$. The backward extension of the parallel ray runs from $(0,h)$ to F $(-9,0)$: $y=h\left(1+\dfrac{x}{9}\right)$; the ray through O: $y=-\dfrac{h}{18}x$. They meet where $1+\dfrac{x}{9}=-\dfrac{x}{18}$, $x=-%s$: the image is %s cm in front of the lens, of height $\dfrac{h}{3}$ (virtual, upright, diminished). A is the answer for an object at F ($\frac{f}{2}$); B puts the image at F; C puts it at 2F (confusing with a convex lens at $u=2f$).' % (g(_x17), g(_x17)))

# =====================================================================
# rays：SQ（20）
# =====================================================================
T = 'rays'

# SQ-R1 易：完成兩條光線，求焦距
sq(1, r'圖中按比例顯示一塊凸透鏡及它的兩個主焦點 F，每一小格代表 2.5 cm。光線 a 平行於主軸射向透鏡；光線 b 經過左方的 F 射向透鏡。',
   r'The figure shows, to scale, a convex lens and its two principal foci F. Each small square represents 2.5 cm. Ray a travels parallel to the principal axis towards the lens; ray b passes through F on the left and travels towards the lens.',
   [P(1, 0, r'在圖中完成光線 a 經透鏡折射後的路徑。', r'Complete the path of ray a after refraction by the lens in the figure.',
      r'光線 a 由透鏡上主軸上方 3 格處折射，經過右方的 F 後繼續直線前進（越過主軸）。', r'Ray a bends at the lens (3 squares above the axis), passes through F on the right and continues in a straight line (crossing the axis).', '1'),
    P(1, 0, r'在圖中完成光線 b 經透鏡折射後的路徑。', r'Complete the path of ray b after refraction by the lens in the figure.',
      r'光線 b 在主軸上方 2 格射到透鏡，折射後在主軸上方 2 格平行於主軸前進。', r'Ray b meets the lens 2 squares above the axis and then travels parallel to the axis, 2 squares above it.', '1'),
    P(2, 2, r'求透鏡的焦距。', r'Find the focal length of the lens.',
      r'O 至 F 有 4 格 \quad 1M\\ $f=4\times2.5=10$ cm \quad 1A', r'O to F is 4 squares \quad 1M\\ $f=4\times2.5=10$ cm \quad 1A', '1M+1A')],
   **figs(lambda L: LF(L, 'cx', 4, (-10, 10), (-4, 4), rays=[[(-9.5, 3), (0, 3)], [(-8, -2), (0, 2)]],
                       labs=[(-9.5, 3, 'a', 'above right'), (-8, -2, 'b', 'below right')])))

# SQ-R2 易：光線箱實驗
sq(1, r'一名學生獲提供一個可射出三條平行光線的光線箱、一塊柱面凸透鏡、一張白紙、鉛筆及米尺。她想找出透鏡的焦距。',
   r'A student is given a ray box that gives three parallel rays, a cylindrical convex lens, a sheet of white paper, a pencil and a metre rule. She wants to find the focal length of the lens.',
   [P(3, 4, r'描述她應怎樣做。', r'Describe how she should do it.',
      r'把透鏡放在白紙上，讓三條光線平行於主軸射向透鏡，中間的光線沿主軸 \quad 1\\ 在紙上標出折射光線會聚的一點（主焦點 F）及透鏡中央的位置 \quad 1\\ 移走透鏡，量度透鏡中央至 F 的距離，即焦距 \quad 1',
      r'Put the lens on the paper and let the three rays travel parallel to the principal axis towards it, with the middle ray along the axis \quad 1\\ Mark on the paper the point where the refracted rays meet (the principal focus F) and the centre line of the lens \quad 1\\ Remove the lens and measure the distance from the centre of the lens to F, which is the focal length \quad 1', '3'),
    P(1, 2, r'中間沿主軸的光線離開透鏡後有沒有偏折？試解釋。', r'Is the middle ray, travelling along the axis, deviated after leaving the lens? Explain.',
      r'沒有偏折，因為它經過光心（並垂直射入透鏡表面）。 \quad 1', r'No, because it passes through the optical centre (and meets the surfaces normally). \quad 1', '1'),
    P(1, 2, r'她改用一塊以同一種玻璃製成、但兩面較彎（較厚）的凸透鏡。預測光線的會聚點會怎樣改變。', r'She replaces the lens with a convex lens made of the same glass but with more curved (thicker) faces. Predict how the point where the rays meet will change.',
      r'會聚點較接近透鏡（焦距較短）。 \quad 1', r'The rays meet closer to the lens (shorter focal length). \quad 1', '1')])

# SQ-R3 易：物體在 2F 以外
sq(1, r'圖中按比例顯示一個物體及一塊凸透鏡，F 為主焦點，每一小格代表 2 cm。',
   r'The figure shows, to scale, an object and a convex lens. F is a principal focus and each small square represents 2 cm.',
   [P(2, 0, r'在圖中畫出由物體頂端發出的兩條特殊光線，並畫出物體的像。', r'In the figure, draw two special rays from the top of the object and draw the image of the object.',
      r'平行光線折射後經右方 F；經光心的光線不偏折（或經左方 F 的光線折射後平行）。 \quad 1\\ 兩線交於透鏡右方 7.5 格、主軸下方 1.5 格；由主軸畫實線箭咀至該點。 \quad 1',
      r'Parallel ray then through F on the right; ray through O undeviated (or ray through the left F emerging parallel). \quad 1\\ They meet 7.5 squares right of the lens, 1.5 squares below the axis; draw a solid arrow from the axis to this point. \quad 1', '2'),
    P(2, 2, r'求像距及像高。', r'Find the image distance and the height of the image.',
      r'像距 $=7.5\times2=15$ cm \quad 1A\\ 像高 $=1.5\times2=3$ cm \quad 1A', r'Image distance $=7.5\times2=15$ cm \quad 1A\\ Image height $=1.5\times2=3$ cm \quad 1A', '1A+1A'),
    P(1, 1, r'寫出像的三項性質。', r'State three characteristics of the image.',
      r'實像、倒立、縮小 \quad 1', r'Real, inverted, diminished \quad 1', '1')],
   **figs(lambda L: LF(L, 'cx', 5, (-16, 10), (-4, 4), F2=True, objs=[(-15, 3)])))

# SQ-R4 中：物體在 F 與 2F 之間（三條光線）
sq(2, r'投影機的鏡頭可視為一塊凸透鏡。圖中按比例顯示幻燈片上的圖案（物體）及鏡頭，F 為主焦點，每一小格代表 1 cm。',
   r'The lens of a projector can be treated as a convex lens. The figure shows, to scale, a pattern on a slide (the object) and the lens. F is a principal focus and each small square represents 1 cm.',
   [P(3, 0, r'在圖中畫出由物體頂端發出的三條特殊光線，並證明它們相交於同一點。畫出物體的像。', r'In the figure, draw the three special rays from the top of the object and show that they meet at the same point. Draw the image.',
      r'平行光線 → 經右方 F \quad 1\\ 經光心的光線不偏折；經左方 F 的光線在主軸下方 4 格射到透鏡後平行前進 \quad 1\\ 三線交於透鏡右方 12 格、主軸下方 4 格，畫實線倒立的像 \quad 1',
      r'Parallel ray → through F on the right \quad 1\\ Ray through O undeviated; ray through the left F meets the lens 4 squares below the axis and emerges parallel \quad 1\\ All three meet 12 squares right of the lens, 4 squares below the axis; draw a solid inverted image \quad 1', '3'),
    P(2, 2, r'求像距及像高。', r'Find the image distance and the image height.',
      r'像距 $=12$ cm \quad 1A\\ 像高 $=4$ cm \quad 1A', r'Image distance $=12$ cm \quad 1A\\ Image height $=4$ cm \quad 1A', '1A+1A'),
    P(1, 2, r'放映時，幻燈片要倒轉放入投影機。利用 (a) 的結果解釋原因。', r'When projecting, the slide is put into the projector upside down. Use the result of (a) to explain why.',
      r'所成的實像是倒立的，把幻燈片倒轉放入，屏幕上的像便是正立的。 \quad 1', r'The real image is inverted, so putting the slide in upside down gives an upright image on the screen. \quad 1', '1')],
   **figs(lambda L: LF(L, 'cx', 4, (-8, 14), (-5, 5), F2=True, lensH=4.6, objs=[(-6, 2)])))

# SQ-R5 中：放大鏡
sq(2, r'一名學生用一塊凸透鏡作放大鏡觀察一粒米。圖中按比例顯示米粒（物體）、透鏡及主焦點 F，每一小格代表 0.5 cm。',
   r'A student uses a convex lens as a magnifying glass to look at a grain of rice. The figure shows, to scale, the rice grain (the object), the lens and the principal foci F. Each small square represents 0.5 cm.',
   [P(3, 0, r'在圖中畫出由物體頂端發出的兩條光線，並找出像的位置，畫出像。', r'In the figure, draw two rays from the top of the object, locate the image and draw it.',
      r'平行光線在主軸上方 1 格射到透鏡，折射後經右方 F；經光心的光線不偏折 \quad 1\\ 兩條折射光線散開，以虛線反向延長 \quad 1\\ 延長線交於透鏡左方 12 格、主軸上方 3 格；以虛線畫正立的像 \quad 1',
      r'Parallel ray meets the lens 1 square above the axis and passes through F on the right; ray through O undeviated \quad 1\\ The refracted rays diverge; extend them backwards as dashed lines \quad 1\\ The extensions meet 12 squares left of the lens, 3 squares above the axis; draw the upright image as a dashed arrow \quad 1', '3'),
    P(1, 2, r'為甚麼 (a) 中的延長線及像要用虛線畫出？', r'Why are the extensions and the image in (a) drawn as dashed lines?',
      r'光線並沒有真的經過那裏，像是虛像，不能投射在屏幕上。 \quad 1', r'Light does not actually travel there; the image is virtual and cannot be formed on a screen. \quad 1', '1'),
    P(2, 2, r'求像距及像的放大率。', r'Find the image distance and the magnification of the image.',
      r'像距 $=12\times0.5=6.0$ cm（在物體同一邊） \quad 1A\\ 放大率 $=\dfrac{3}{1}=3$ \quad 1A', r'Image distance $=12\times0.5=6.0$ cm (on the same side as the object) \quad 1A\\ Magnification $=\dfrac{3}{1}=3$ \quad 1A', '1A+1A')],
   **figs(lambda L: LF(L, 'cx', 6, (-14, 8), (-4, 4), lensH=3.6, objs=[(-4, 1)])))

# SQ-R6 中：物體在主焦點
sq(2, r'圖中按比例顯示一個豎立在凸透鏡主焦點上的物體，F 為主焦點。',
   r'The figure shows, to scale, an object standing at the principal focus of a convex lens. F is a principal focus.',
   [P(2, 0, r'在圖中畫出由物體頂端發出的平行光線及經光心的光線，並完成它們經透鏡後的路徑。', r'In the figure, draw the ray parallel to the axis and the ray through the optical centre from the top of the object, and complete their paths after the lens.',
      r'平行光線在主軸上方 2 格射到透鏡，折射後經右方 F \quad 1\\ 經光心的光線不偏折；兩條折射光線互相平行（斜率同為每 4 格下降 2 格） \quad 1',
      r'Parallel ray meets the lens 2 squares above the axis and passes through F on the right \quad 1\\ Ray through O undeviated; the two refracted rays are parallel to each other (both drop 2 squares every 4 squares) \quad 1', '2'),
    P(2, 3, r'有人說：「在透鏡右方移動屏幕，總可以找到清晰的像。」利用 (a) 的光線圖解釋這說法是否正確。', r'Someone says, "By moving a screen on the right of the lens, a sharp image can always be found." Use the ray diagram in (a) to explain whether this is correct.',
      r'不正確。由物頂發出的折射光線互相平行，永不相交 \quad 1\\ 所以不會形成實像（像在無限遠），屏幕上不會得到清晰的像 \quad 1',
      r'Incorrect. The refracted rays from the object top are parallel and never meet \quad 1\\ so no real image is formed (image at infinity) and no sharp image appears on the screen \quad 1', '2'),
    P(1, 2, r'把物體移離透鏡少許（仍很接近 F）。預測所成的像的性質及位置。', r'The object is moved slightly away from the lens (still very close to F). Predict the nature and position of the image.',
      r'實像、倒立、很大，在透鏡右方很遠處（2F 以外）。 \quad 1', r'Real, inverted, very large, very far away on the right (beyond 2F). \quad 1', '1')],
   **figs(lambda L: LF(L, 'cx', 4, (-7, 10), (-4, 4), Flab=(False, True), objs=[(-4, 2)],
                       labs=[(-4, -0.15, 'F', 'below')])))

# SQ-R7 難：非特殊光線
sq(3, r'圖中按比例顯示一個物體及一塊凸透鏡，F 為主焦點，每一小格代表 1 cm。光線 r 由物體頂端射到透鏡上主軸下方 1 格的一點。',
   r'The figure shows, to scale, an object and a convex lens. F is a principal focus and each small square represents 1 cm. Ray r travels from the top of the object to a point on the lens 1 square below the axis.',
   [P(2, 0, r'用兩條特殊光線找出物體的像，並把像畫在圖中。', r'Use two special rays to locate the image of the object and draw it in the figure.',
      r'平行光線經右方 F；經光心的光線不偏折 \quad 1\\ 像在透鏡右方 6 格（6 cm），高 1.5 格，倒立實像（實線） \quad 1', r'Parallel ray through F on the right; ray through O undeviated \quad 1\\ The image is 6 squares (6 cm) right of the lens, 1.5 squares high, real and inverted (solid line) \quad 1', '2'),
    P(2, 2, r'在圖中完成光線 r 經透鏡後的路徑，並解釋你的畫法。', r'Complete the path of ray r after the lens in the figure and explain how you drew it.',
      r'光線 r 由 $(0,-1)$ 射向像頂 $(6,-1.5)$ 並繼續前進 \quad 1\\ 由物頂發出、經透鏡折射的所有光線都會聚於像頂 \quad 1', r'Ray r goes from $(0,-1)$ through the image top $(6,-1.5)$ and beyond \quad 1\\ All rays from the object top that pass through the lens converge at the image top \quad 1', '2'),
    P(2, 2, r'用黑卡紙遮住透鏡的上半部。預測像會有甚麼改變，並解釋。', r'The upper half of the lens is covered with black card. Predict how the image changes and explain.',
      r'像仍然完整，位置不變，但較暗 \quad 1\\ 物體每一點仍有光線（例如光線 r）經下半部透鏡會聚於像點，只是光線較少 \quad 1', r'The image is still complete and in the same position, but dimmer \quad 1\\ Rays from every point of the object (e.g. ray r) still pass through the lower half and converge at the image, but fewer rays do so \quad 1', '2')],
   **figs(lambda L: LF(L, 'cx', 4, (-13, 10), (-4, 4), objs=[(-12, 3)], rays=[[(-12, 3), (0, -1)]],
                       labs=[(-6, 1, 'r', 'above right')])))

# SQ-R8 難：主軸上的點光源
sq(3, r'圖中按比例顯示一個放在凸透鏡主軸上的點光源 S，F 為主焦點，每一小格代表 1 cm。由 S 發出的光線 p 射到透鏡上主軸上方 3 格的一點。',
   r'The figure shows, to scale, a point source S on the principal axis of a convex lens. F is a principal focus and each small square represents 1 cm. Ray p from S strikes the lens at a point 3 squares above the axis.',
   [P(1, 2, r'解釋為何不能直接用「平行光線」及「經光心的光線」找出 S 的像。', r'Explain why the "parallel ray" and the "ray through the optical centre" cannot be used directly to locate the image of S.',
      r'S 在主軸上：由 S 發出、平行於主軸的光線就是主軸本身，經光心的光線也是主軸，兩條線重疊，沒有交點可定出像。 \quad 1',
      r'S is on the axis: the ray from S parallel to the axis is the axis itself, and so is the ray through O. The two lines coincide, so they give no intersection to locate the image. \quad 1', '1'),
    P(2, 0, r'在圖中畫一條經光心、與 p 平行的輔助線，並利用它完成光線 p 經透鏡後的路徑。', r'In the figure, draw a construction line through the optical centre parallel to p, and use it to complete the path of p after the lens.',
      r'輔助線斜率與 p 相同（每 2 格上升 1 格），不偏折，在右方焦平面（右方 4 格）的高度為主軸上方 2 格 \quad 1\\ 平行光線會聚於焦平面上同一點，所以 p 由 $(0,3)$ 射向 $(4,2)$，並繼續前進 \quad 1',
      r'The construction line has the same gradient as p (rising 1 square every 2 squares), is undeviated and is 2 squares above the axis at the focal plane (4 squares right) \quad 1\\ Parallel rays meet at the same point on the focal plane, so p goes from $(0,3)$ through $(4,2)$ and beyond \quad 1', '2'),
    P(2, 2, r'由此求 S 的像與透鏡的距離。另一條由 S 發出的光線射到透鏡上主軸下方一點，它折射後會經過哪裏？', r'Hence find the distance between the image of S and the lens. Another ray from S strikes the lens at a point below the axis. Where does it pass after refraction?',
      r'p 每 4 格下降 1 格，由 $(0,3)$ 下降 3 格需 12 格：像距 $=12$ cm \quad 1A\\ 同樣經過主軸上透鏡右方 12 cm 的點（S 的實像），因為由 S 發出的所有光線都會聚於像點 \quad 1',
      r'p drops 1 square every 4 squares, so it falls 3 squares in 12 squares: image distance $=12$ cm \quad 1A\\ It also passes through the point on the axis 12 cm right of the lens (the real image of S), since all rays from S converge at the image \quad 1', '1A+1')],
   **figs(lambda L: LF(L, 'cx', 4, (-7, 14), (-4, 4), rays=[[(-6, 0), (0, 3)]], pts=[(-6, 0, 'S', 'above left')],
                       labs=[(-3, 1.5, 'p', 'above left')])))

# SQ-R9 中：遠處星星（傾斜平行光線），相機
sq(2, r'相機的鏡頭可視為一塊凸透鏡。由遠處一顆星發出的光到達鏡頭時是互相平行的光線，與主軸成一角度。圖中按比例顯示其中三條光線及鏡頭，F 為主焦點，每一小格代表 0.5 cm。',
   r'The lens of a camera can be treated as a convex lens. Light from a distant star reaches the lens as parallel rays inclined to the principal axis. The figure shows, to scale, three of these rays and the lens. F is a principal focus and each small square represents 0.5 cm.',
   [P(1, 0, r'在圖中完成經過光心的光線經鏡頭後的路徑。', r'In the figure, complete the path of the ray through the optical centre after the lens.',
      r'沿原方向直線前進（每 4 格下降 1 格）。 \quad 1', r'It continues in the same straight line (dropping 1 square every 4 squares). \quad 1', '1'),
    P(2, 0, r'在圖中完成另外兩條光線經鏡頭後的路徑。', r'In the figure, complete the paths of the other two rays after the lens.',
      r'兩條光線都射向焦平面上、經光心光線所到的同一點：右方 6 格、主軸下方 1.5 格 \quad 1+1', r'Both rays go to the same point on the focal plane as the ray through O: 6 squares right of the lens, 1.5 squares below the axis \quad 1+1', '1+1'),
    P(2, 2, r'相機的感光器應放在離鏡頭多遠處才能拍得清晰的星星？解釋你的答案。', r'How far from the lens should the image sensor of the camera be placed to obtain a sharp image of the star? Explain your answer.',
      r'由遠處物體發出的平行光線會聚於焦平面，像在焦平面上 \quad 1\\ 距離 $=6\times0.5=3.0$ cm（即焦距） \quad 1A', r'Parallel rays from a distant object converge on the focal plane, where the image is formed \quad 1\\ Distance $=6\times0.5=3.0$ cm (the focal length) \quad 1A', '1+1A')],
   **figs(lambda L: LF(L, 'cx', 6, (-9, 10), (-4, 6), Fpos=('above', 'below'), rays=[[(-8.5, 5.125), (0, 3)], [(-8.5, 2.125), (0, 0)], [(-8.5, 0.125), (0, -2)]])))

# SQ-R10 中：物體在透鏡右方
sq(2, r'圖中按比例顯示一個放在凸透鏡\textbf{右方}的物體，光由物體向左射向透鏡，F 為主焦點，每一小格代表 1.5 cm。',
   r'The figure shows, to scale, an object placed on the \textbf{right} of a convex lens; light travels from the object to the left towards the lens. F is a principal focus and each small square represents 1.5 cm.',
   [P(2, 0, r'在圖中畫出由物體頂端發出的兩條特殊光線，並畫出像。', r'In the figure, draw two special rays from the top of the object and draw the image.',
      r'向左的平行光線在主軸上方 2 格射到透鏡，折射後經\textbf{左方}的 F；經光心的光線不偏折 \quad 1\\ 兩線交於透鏡左方 6 格、主軸下方 1 格，畫實線倒立的像 \quad 1',
      r'The ray parallel to the axis travels left, meets the lens 2 squares above the axis and passes through F on the \textbf{left}; the ray through O is undeviated \quad 1\\ They meet 6 squares left of the lens, 1 square below the axis; draw a solid inverted image \quad 1', '2'),
    P(2, 2, r'求像與透鏡的距離及像高，並寫出像是實像還是虛像。', r'Find the distance of the image from the lens and its height, and state whether it is real or virtual.',
      r'像距 $=6\times1.5=9.0$ cm，像高 $=1\times1.5=1.5$ cm \quad 1A\\ 實像 \quad 1', r'Image distance $=6\times1.5=9.0$ cm, image height $=1\times1.5=1.5$ cm \quad 1A\\ Real \quad 1', '1A+1'),
    P(1, 2, r'為甚麼平行光線折射後經過的是左方而不是右方的 F？', r'Why does the parallel ray pass through F on the left, not the one on the right, after refraction?',
      r'平行光線折射後經過透鏡\textbf{另一邊}（光線離開的一邊）的主焦點；光線向左行，所以是左方的 F。 \quad 1', r'A parallel ray passes through the principal focus on the \textbf{other} side (the side the light leaves from); the light travels left, so it is the left F. \quad 1', '1')],
   **figs(lambda L: LF(L, 'cx', 4, (-8, 13), (-4, 4), objs=[(12, 2)])))

# SQ-R11 中：聚光取火
_D, _f = 6.0, 15.0
_d1 = _D * (1 - 7.5 / _f)
_d2 = _D * (30 - _f) / _f
sq(2, r'一塊直徑 6.0 cm、焦距 15 cm 的凸透鏡把陽光會聚在一張紙上，陽光平行於主軸射到整塊透鏡。圖中顯示射到透鏡邊緣的兩條光線（並非按比例繪畫）。',
   r'A convex lens of diameter 6.0 cm and focal length 15 cm focuses sunlight onto a sheet of paper. The sunlight falls on the whole lens parallel to the principal axis. The figure shows two rays striking the edges of the lens (not drawn to scale).',
   [P(1, 0, r'在圖中完成兩條光線經透鏡後的路徑。', r'In the figure, complete the paths of the two rays after the lens.',
      r'兩條光線都經過右方的 F，然後交叉散開。 \quad 1', r'Both rays pass through F on the right and then cross over and spread out. \quad 1', '1'),
    P(3, 3, r'求紙上光斑的直徑：(i) 紙放在透鏡後 7.5 cm 處；(ii) 紙放在透鏡後 30 cm 處。', r'Find the diameter of the light patch on the paper when the paper is (i) 7.5 cm and (ii) 30 cm behind the lens.',
      r'(i) 相似三角形：$\dfrac{d}{6.0}=\dfrac{15-7.5}{15}$ \quad 1M\\ $d=%s$ cm \quad 1A\\ (ii) $d=6.0\times\dfrac{30-15}{15}=%s$ cm \quad 1A' % (sf(_d1, 2), sf(_d2, 2)),
      r'(i) Similar triangles: $\dfrac{d}{6.0}=\dfrac{15-7.5}{15}$ \quad 1M\\ $d=%s$ cm \quad 1A\\ (ii) $d=6.0\times\dfrac{30-15}{15}=%s$ cm \quad 1A' % (sf(_d1, 2), sf(_d2, 2)), '1M+1A+1A'),
    P(1, 2, r'紙放在哪裏最容易燒焦？解釋。', r'Where should the paper be placed so that it is most likely to be burnt? Explain.',
      r'放在主焦點（透鏡後 15 cm）：所有光線會聚於一點，能量集中在最小面積上。 \quad 1', r'At the principal focus (15 cm behind the lens): all the rays meet at one point, so the energy is concentrated on the smallest area. \quad 1', '1')],
   **figs(lambda L: LF(L, 'cx', 4, (-7, 10), (-3, 3), grid=False, lensH=2.4, Flab=(False, True), rays=[[(-6.5, 2), (0, 2)], [(-6.5, -2), (0, -2)]],
                       extra=r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]},line width=0.5pt] (-1.2,-2) -- (-1.2,2) node[midway,left,inner sep=2pt,font=\footnotesize] {6.0 cm};')))

# SQ-R12 難：透鏡很細小
sq(3, r'圖中按比例顯示一個物體及一塊直徑很小的凸透鏡，F 為主焦點，每一小格代表 1 cm。由物體頂端發出的平行光線及經左方 F 的光線都射不到透鏡。',
   r'The figure shows, to scale, an object and a convex lens of very small diameter. F is a principal focus and each small square represents 1 cm. Neither the parallel ray nor the ray through the left F from the top of the object hits the lens.',
   [P(2, 2, r'一名學生說：「這兩條特殊光線射不到透鏡，所以不能用它們找像。」解釋為何仍然可以用它們找像。', r'A student says, "These two special rays do not hit the lens, so they cannot be used to locate the image." Explain why they can still be used.',
      r'特殊光線只是作圖工具，可以把透鏡的直線延長，當作光線在延長線上折射 \quad 1\\ 像的位置只由焦距及物距決定，與透鏡大小無關 \quad 1', r'Special rays are only construction lines; the line of the lens can be extended and the rays treated as refracting there \quad 1\\ The image position depends only on the focal length and object distance, not on the size of the lens \quad 1', '2'),
    P(2, 0, r'在圖中延長透鏡的直線，用兩條特殊光線找出像，並畫出像。', r'In the figure, extend the line of the lens, use two special rays to locate the image and draw it.',
      r'正確畫出兩條特殊光線（在延長線上折射） \quad 1\\ 像在透鏡右方 6 格、主軸下方 2 格（2F，與物同大、倒立） \quad 1', r'Two special rays drawn correctly (refracting at the extended line) \quad 1\\ Image 6 squares right of the lens, 2 squares below the axis (at 2F, same size, inverted) \quad 1', '2'),
    P(1, 0, r'在圖中畫出一條由物體頂端發出、\textbf{真正}經過透鏡並到達像頂的光線。', r'In the figure, draw a ray from the top of the object that \textbf{actually} passes through the lens and reaches the top of the image.',
      r'例如經光心的光線，或任何由物頂射到透鏡（主軸上下 1.5 格以內）再射向像頂 $(6,-2)$ 的光線。 \quad 1', r'E.g. the ray through O, or any ray from the object top to a point on the lens (within 1.5 squares of the axis) and then to the image top $(6,-2)$. \quad 1', '1'),
    P(1, 1, r'與一塊焦距相同但直徑較大的透鏡比較，這個像有何不同？', r'Compared with a lens of the same focal length but larger diameter, how is this image different?',
      r'較暗（位置及大小相同）。 \quad 1', r'It is dimmer (same position and size). \quad 1', '1')],
   **figs(lambda L: LF(L, 'cx', 3, (-8, 9), (-3, 3), F2=True, lensH=1.5, objs=[(-6, 2)])))

# SQ-R13 中：探射燈（燈泡在 F）
sq(2, r'一盞探射燈內有一個細小燈泡及一塊凸透鏡，燈泡放在透鏡的主焦點 F 上。圖中顯示由燈泡射向透鏡的兩條光線（並非按比例繪畫）。',
   r'A searchlight contains a small bulb and a convex lens. The bulb is at the principal focus F of the lens. The figure shows two rays from the bulb towards the lens (not drawn to scale).',
   [P(2, 0, r'在圖中完成兩條光線經透鏡後的路徑。', r'In the figure, complete the paths of the two rays after the lens.',
      r'兩條光線折射後都平行於主軸前進 \quad 1+1', r'Both rays emerge parallel to the principal axis \quad 1+1', '1+1'),
    P(1, 2, r'解釋為何探射燈射出的光束在很遠處仍然很光。', r'Explain why the beam from the searchlight is still bright far away.',
      r'光束是平行光，不會散開，光的能量不會分散到較大的面積上。 \quad 1', r'The beam is parallel and does not spread out, so the light energy is not spread over a larger area. \quad 1', '1'),
    P(2, 3, r'若把燈泡移近透鏡少許（在 F 與透鏡之間），預測射出的光束會怎樣，並解釋。', r'If the bulb is moved slightly towards the lens (between F and the lens), predict what happens to the beam and explain.',
      r'光束會散開（發散） \quad 1\\ 燈泡在 F 以內，光線射到透鏡時散開得太厲害，透鏡不能把它們折成平行，折射光線看似由燈泡後方一點發出 \quad 1',
      r'The beam spreads out (diverges) \quad 1\\ With the bulb inside F, the rays reaching the lens diverge too much for the lens to make them parallel; the refracted rays appear to come from a point behind the bulb \quad 1', '1+1')],
   **figs(lambda L: LF(L, 'cx', 4, (-7, 8), (-3, 3), grid=False, lensH=2.8, Flab=(False, True),
                       rays=[[(-4, 0.25), (0, 2.4)], [(-4, -0.25), (0, -2.4)]],
                       labs=[(-4, 0.55, 'F', 'above'), (-4, -1.25, L2('燈泡', 'bulb', L), 'below')],
                       extra=bulb(-4, 0.05, 0.75))))

# SQ-R14 易：找出光線圖的錯誤
sq(1, r'一名學生為一個放在凸透鏡 2F 處的物體畫了以下的光線圖，F 為主焦點。圖中有錯誤。',
   r'A student drew the following ray diagram for an object at 2F in front of a convex lens. F is a principal focus. There are mistakes in the diagram.',
   [P(2, 2, r'光線 X 和 Y 中，哪一條畫錯了？寫出正確的畫法。', r'Which of rays X and Y is drawn wrongly? State how it should be drawn.',
      r'光線 Y \quad 1\\ Y 經過左方的 F，折射後應在主軸下方平行於主軸前進，而不是射向右方的 F。 \quad 1', r'Ray Y \quad 1\\ Y passes through F on the left, so after refraction it should travel parallel to the axis below it, not towards F on the right. \quad 1', '1+1'),
    P(1, 2, r'像的畫法還有一個錯誤。指出並改正它。', r'There is one more mistake in the way the image is drawn. Point it out and correct it.',
      r'光線真的會聚於像點，像是實像，應以實線畫出，不應用虛線。 \quad 1', r'The rays really meet at the image, which is real, so it should be drawn as a solid line, not a dashed one. \quad 1', '1'),
    P(1, 1, r'寫出像的性質。', r'State the nature of the image.',
      r'實像、倒立、與物體同樣大小 \quad 1', r'Real, inverted, same size as the object \quad 1', '1')],
   **figs(lambda L: LF(L, 'cx', 4, (-10, 10), (-4, 4), grid=False, F2=True, F2pos=('below', 'above'), objs=[(-8, 2)], imgs=[(8, -2, '', '', False)],
                       rays=[[(-8, 2), (0, 2), (4, 0), (8, -2)], [(-8, 2), (0, -2), (4, 0), (8, 2)]],
                       labs=[(-5, 2, 'X', 'above'), (-6.5, 0.75, 'Y', 'left')])))

# SQ-R15 中：倒掛的物體
sq(2, r'一個發光物體由主軸向下倒掛在凸透鏡前。圖中按比例顯示物體及透鏡，F 為主焦點，每一小格代表 1 cm。',
   r'A luminous object hangs downwards from the principal axis in front of a convex lens. The figure shows, to scale, the object and the lens. F is a principal focus and each small square represents 1 cm.',
   [P(2, 0, r'在圖中畫出由物體末端發出的兩條特殊光線，並畫出像。', r'In the figure, draw two special rays from the tip of the object and draw the image.',
      r'平行光線在主軸下方 3 格射到透鏡，折射後經右方 F 向上；經光心的光線不偏折 \quad 1\\ 兩線交於透鏡右方 6 格、主軸上方 1.5 格，由主軸向上畫實線箭咀 \quad 1',
      r'The parallel ray meets the lens 3 squares below the axis and passes upwards through F on the right; the ray through O is undeviated \quad 1\\ They meet 6 squares right of the lens, 1.5 squares above the axis; draw a solid arrow upwards from the axis \quad 1', '2'),
    P(2, 2, r'求像距及像高。', r'Find the image distance and the image height.',
      r'像距 $=6$ cm \quad 1A\\ 像高 $=1.5$ cm \quad 1A', r'Image distance $=6$ cm \quad 1A\\ Image height $=1.5$ cm \quad 1A', '1A+1A'),
    P(1, 2, r'像指向上方。為甚麼仍說這個像是「倒立」的？', r'The image points upwards. Why is it still described as "inverted"?',
      r'「倒立」是相對於物體而言：物體指向下，像指向上，方向相反。 \quad 1', r'"Inverted" is relative to the object: the object points down and the image points up, the opposite way. \quad 1', '1')],
   **figs(lambda L: LF(L, 'cx', 4, (-13, 9), (-4, 3), lensH=3.5, objs=[(-12, -3)])))

# SQ-R16 難：由實像找物體
sq(3, r'圖中按比例顯示一塊凸透鏡所成的實像（實線箭咀），F 為主焦點，每一小格代表 2 cm。物體豎立在透鏡左方的主軸上，但沒有畫出。',
   r'The figure shows, to scale, a real image (solid arrow) formed by a convex lens. F is a principal focus and each small square represents 2 cm. The object stands on the principal axis on the left of the lens but is not shown.',
   [P(1, 0, r'在圖中畫出經過像頂及光心的直線。', r'In the figure, draw the straight line through the top of the image and the optical centre.',
      r'由像頂 $(4.5,-1.5)$ 經 O 向左上延伸，物頂必在這直線上。 \quad 1', r'From the image top $(4.5,-1.5)$ through O, extended to the upper left; the object top must lie on this line. \quad 1', '1'),
    P(2, 0, r'到達像頂的光線中，有一條射到透鏡前是平行於主軸的。在圖中畫出這條光線。', r'One of the rays reaching the image top was parallel to the axis before reaching the lens. Draw this ray in the figure.',
      r'它折射後經右方 F $(3,0)$ 到像頂：把像頂與 F 的連線向左延長至透鏡，交於主軸上方 3 格 \quad 1\\ 由此點向左畫平行於主軸的光線 \quad 1', r'After refraction it passes through F $(3,0)$ to the image top: extend the line from the image top through F back to the lens, meeting it 3 squares above the axis \quad 1\\ From there draw the incident ray parallel to the axis to the left \quad 1', '2'),
    P(2, 2, r'由此找出物距及物高。', r'Hence find the object distance and the height of the object.',
      r'兩線交於透鏡左方 9 格、主軸上方 3 格 \quad 1\\ 物距 $=9\times2=18$ cm，物高 $=3\times2=6$ cm \quad 1A', r'The two lines meet 9 squares left of the lens, 3 squares above the axis \quad 1\\ Object distance $=9\times2=18$ cm, object height $=3\times2=6$ cm \quad 1A', '1+1A')],
   **figs(lambda L: LF(L, 'cx', 3, (-11, 7), (-4, 4), imgs=[(4.5, -1.5, '', '', True)])))

# SQ-R17 中：屏幕不在像的位置
sq(2, r'圖中按比例顯示一個發光物體及一塊凸透鏡，F 為主焦點，每一小格代表 1 cm。',
   r'The figure shows, to scale, a luminous object and a convex lens. F is a principal focus and each small square represents 1 cm.',
   [P(2, 0, r'在圖中用兩條特殊光線找出物體的像，並畫出像。', r'In the figure, use two special rays to locate the image of the object and draw it.',
      r'平行光線經右方 F，經光心的光線不偏折 \quad 1\\ 像在透鏡右方 10 格（10 cm）、主軸下方 2 格，倒立實像 \quad 1', r'Parallel ray through F on the right; ray through O undeviated \quad 1\\ The image is 10 squares (10 cm) right of the lens, 2 squares below the axis: real and inverted \quad 1', '2'),
    P(2, 3, r'一塊屏幕放在透鏡右方 7 cm 處。描述屏幕上看到的情況，並利用光線解釋。', r'A screen is placed 7 cm to the right of the lens. Describe what is seen on the screen and explain using rays.',
      r'屏幕上只見一片模糊的光斑（像不清晰） \quad 1\\ 由物頂發出的光線在 7 cm 處仍未會聚（要到 10 cm 處才相交），所以物體每一點在屏幕上形成一小片光，而非一點 \quad 1',
      r'Only a blurred patch of light is seen (the image is not sharp) \quad 1\\ The rays from the object top have not yet met at 7 cm (they meet at 10 cm), so each point of the object gives a small patch on the screen instead of a point \quad 1', '2'),
    P(1, 2, r'把物體移離透鏡。屏幕應移近還是移離透鏡，才能再得到清晰的像？', r'The object is moved away from the lens. Should the screen be moved towards or away from the lens to obtain a sharp image again?',
      r'移近透鏡（像距減小，像向 F 移近）。 \quad 1', r'Towards the lens (the image distance decreases; the image moves towards F). \quad 1', '1')],
   **figs(lambda L: LF(L, 'cx', 6, (-16, 12), (-4, 4), objs=[(-15, 3)])))

# SQ-R18 難：由兩條光線求焦點
sq(3, r'圖中按比例顯示由物體頂端發出的兩條光線 A 和 B 經凸透鏡折射後的路徑，每一小格代表 2 cm。透鏡的主焦點沒有標示。',
   r'The figure shows, to scale, the paths of two rays A and B from the top of an object after refraction by a convex lens. Each small square represents 2 cm. The principal foci of the lens are not marked.',
   [P(2, 0, r'在圖中標出透鏡兩邊的主焦點 F，並解釋你怎樣找出它們。', r'Mark the principal foci F on both sides of the lens in the figure and explain how you found them.',
      r'光線 B 折射後平行於主軸，所以它入射時經過左方的 F：B 與主軸的交點（透鏡左方 5 格） \quad 1\\ 右方的 F 與光心距離相同（右方 5 格）；或畫由物頂平行射出的光線，它折射後經像頂，與主軸交於右方 5 格 \quad 1',
      r'Ray B emerges parallel to the axis, so it passed through F on the left: where B crosses the axis (5 squares left of the lens) \quad 1\\ F on the right is the same distance from O (5 squares right); or draw the parallel ray from the object top, which passes through the image top and crosses the axis 5 squares right \quad 1', '2'),
    P(1, 1, r'求透鏡的焦距。', r'Find the focal length of the lens.',
      r'$f=5\times2=10$ cm \quad 1A', r'$f=5\times2=10$ cm \quad 1A', '1A'),
    P(2, 2, r'把透鏡換成另一塊放在同一位置、焦距較短的凸透鏡。光線 A 的路徑會否改變？像的位置會怎樣改變？', r'The lens is replaced by another convex lens of shorter focal length at the same position. Will the path of ray A change? How will the position of the image change?',
      r'光線 A 經光心，路徑不變 \quad 1\\ 像會移近透鏡（仍在光線 A 上） \quad 1', r'Ray A passes through O, so its path is unchanged \quad 1\\ The image moves closer to the lens (still on ray A) \quad 1', '1+1')],
   **figs(lambda L: LF(L, 'cx', None, (-11, 11), (-4, 4), objs=[(-10, 2)], rays=[[(-10, 2), (0, 0), (10.5, -2.1)], [(-10, 2), (0, -2), (10.5, -2)]],
                       labs=[(-7, 1.4, 'A', 'above'), (-8.2, 1.0, 'B', 'left')])))

# SQ-R19 易：辨認三條特殊光線
sq(1, r'圖中顯示由物體頂端發出的三條光線 a、b、c 經凸透鏡折射後的路徑，F 為主焦點，O 為光心。',
   r'The figure shows the paths of three rays a, b and c from the top of an object after refraction by a convex lens. F is a principal focus and O is the optical centre.',
   [P(3, 3, r'寫出光線 a、b、c 各自所依據的規則。', r'State the rule followed by each of rays a, b and c.',
      r'a：平行於主軸的光線，折射後經過另一邊的主焦點 \quad 1\\ b：射向光心的光線不偏折 \quad 1\\ c：經過入射一邊主焦點的光線，折射後平行於主軸 \quad 1',
      r'a: a ray parallel to the axis passes through the principal focus on the other side after refraction \quad 1\\ b: a ray towards the optical centre is undeviated \quad 1\\ c: a ray through the principal focus on the incident side emerges parallel to the axis \quad 1', '1+1+1'),
    P(1, 1, r'三條光線相交的一點 X 代表甚麼？', r'What does the point X where the three rays meet represent?',
      r'物體頂端的實像。 \quad 1', r'The real image of the top of the object. \quad 1', '1')],
   **figs(lambda L: LF(L, 'cx', 3, (-10, 8), (-4, 4), grid=False, Olab=True, Fpos=('below', 'above right'), objs=[(-9, 3)],
                       rays=[[(-9, 3), (0, 3), (7, 3 - 7)], [(-9, 3), (0, 0), (7, -7 / 3)], [(-9, 3), (0, -1.5), (7, -1.5)]],
                       pts=[(4.5, -1.5, 'X', 'below left')],
                       labs=[(-5, 3, 'a', 'above'), (-5.5, 1.75, 'b', 'above'), (-7.6, 2.0, 'c', 'left')])))

# SQ-R20 中：眼睛看空中的實像
sq(2, r'圖中按比例顯示一個物體及一塊凸透鏡，F 為主焦點，每一小格代表 1 cm。眼睛 E 在透鏡右方較遠處，沒有放置屏幕。',
   r'The figure shows, to scale, an object and a convex lens. F is a principal focus and each small square represents 1 cm. An eye E is some distance to the right of the lens, and no screen is used.',
   [P(2, 0, r'在圖中用特殊光線找出物體的像，並畫出像。', r'In the figure, use special rays to locate the image of the object and draw it.',
      r'正確畫出兩條特殊光線 \quad 1\\ 像在透鏡右方 6 格、主軸下方 1 格，倒立實像（實線） \quad 1', r'Two special rays drawn correctly \quad 1\\ Image 6 squares right of the lens, 1 square below the axis: real and inverted (solid line) \quad 1', '2'),
    P(2, 0, r'在圖中畫出一條由物體頂端發出、經透鏡進入眼睛的光線。', r'In the figure, draw a ray from the top of the object that passes through the lens and enters the eye.',
      r'連接 E 與像頂，延長至透鏡，交於主軸上方 1 格 \quad 1\\ 光線由物頂射到該點，折射後經像頂進入 E \quad 1', r'Join E to the image top and extend to the lens, meeting it 1 square above the axis \quad 1\\ The ray goes from the object top to that point, then through the image top into E \quad 1', '2'),
    P(1, 2, r'解釋為何沒有屏幕，眼睛仍可看見這個像。', r'Explain why the eye can still see the image without a screen.',
      r'光線真的會聚於像點後再散開射入眼睛，眼睛覺得光線由像點發出。 \quad 1', r'The rays really meet at the image point and then spread out into the eye, so the eye sees them as coming from the image point. \quad 1', '1')],
   **figs(lambda L: LF(L, 'cx', 4, (-13, 14), (-4, 3), lensH=2.6, objs=[(-12, 2)], extra=eye(12.3, -3.1, 161.6, 'E', 0.9))))

# =====================================================================
# concave：SQ（10）
# =====================================================================
T = 'concave'

# SQ-C1 易：由散開光線找虛焦點
sq(1, r'三條平行於主軸的光線射向一塊凹透鏡。圖中按比例顯示光線及透鏡，每一小格代表 1.5 cm。透鏡的主焦點沒有標示。',
   r'Three rays parallel to the principal axis travel towards a concave lens. The figure shows, to scale, the rays and the lens. Each small square represents 1.5 cm. The principal foci of the lens are not marked.',
   [P(2, 0, r'在圖中把折射光線反向延長，找出透鏡的主焦點，並標示為 F。', r'In the figure, extend the refracted rays backwards to locate the principal focus of the lens. Label it F.',
      r'以虛線把上下兩條折射光線向左延長 \quad 1\\ 延長線與主軸相交於透鏡左方 4 格，標示 F \quad 1', r'Extend the upper and lower refracted rays to the left as dashed lines \quad 1\\ The extensions meet the axis 4 squares left of the lens; label it F \quad 1', '2'),
    P(1, 1, r'求透鏡的焦距。', r'Find the focal length of the lens.',
      r'$f=4\times1.5=6.0$ cm \quad 1A', r'$f=4\times1.5=6.0$ cm \quad 1A', '1A'),
    P(1, 2, r'為甚麼凹透鏡的主焦點是虛焦點？', r'Why is the principal focus of a concave lens a virtual focus?',
      r'折射光線並沒有真的經過 F，只是看似由 F 發出（只有延長線經過 F）。 \quad 1', r'The refracted rays do not actually pass through F; they only appear to come from F (only their extensions pass through it). \quad 1', '1')],
   **figs(lambda L: LF(L, 'cc', None, (-9, 7), (-4, 6), rays=[[(-8.5, 2), (0, 2), (6, 5)], [(-8.5, 0), (0, 0)], [(-8.5, -1.5), (0, -1.5), (6, -3.75)]],
                       extra=ray(0, 0, 6.5, 0))))

# SQ-C2 易：凹透鏡成像
sq(1, r'圖中按比例顯示一個物體及一塊凹透鏡，F 為主焦點，每一小格代表 1 cm。',
   r'The figure shows, to scale, an object and a concave lens. F is a principal focus and each small square represents 1 cm.',
   [P(3, 0, r'在圖中畫出由物體頂端發出的兩條光線，並畫出物體的像。', r'In the figure, draw two rays from the top of the object and draw the image of the object.',
      r'平行光線折射後向外散開，以虛線反向延長至左方 F \quad 1\\ 經光心的光線不偏折 \quad 1\\ 延長線與經光心的光線交於透鏡左方 4 格、主軸上方 2 格，以虛線畫像 \quad 1',
      r'Parallel ray diverges after refraction; extend it backwards (dashed) to F on the left \quad 1\\ Ray through O undeviated \quad 1\\ They meet 4 squares left of the lens, 2 squares above the axis; draw the image as a dashed arrow \quad 1', '3'),
    P(1, 1, r'寫出像的三項性質。', r'State three characteristics of the image.',
      r'虛像、正立、縮小 \quad 1', r'Virtual, upright, diminished \quad 1', '1'),
    P(2, 2, r'求像距及像高。', r'Find the image distance and the image height.',
      r'像距 $=4$ cm（與物體同一邊） \quad 1A\\ 像高 $=2$ cm \quad 1A', r'Image distance $=4$ cm (same side as the object) \quad 1A\\ Image height $=2$ cm \quad 1A', '1A+1A')],
   **figs(lambda L: LF(L, 'cc', 12, (-14, 7), (-4, 4), lensH=3.6, Flab=(True, False), objs=[(-6, 3)])))

# SQ-C3 易：近視眼鏡
sq(1, r'近視眼鏡的鏡片是凹透鏡。透過朋友的近視眼鏡看物件，物件看起來比實際小。圖中按比例顯示一個物體及鏡片，F 為主焦點，每一小格代表 2 cm。',
   r'The lenses of glasses for short sight are concave lenses. Looking through a friend’s glasses, objects look smaller than they really are. The figure shows, to scale, an object and the lens. F is a principal focus and each small square represents 2 cm.',
   [P(1, 0, r'在圖中畫出由物體頂端發出、平行於主軸的光線經鏡片後的路徑，並畫出它的反向延長線。', r'In the figure, draw the ray from the top of the object parallel to the axis after it passes through the lens, together with its backward extension.',
      r'折射光線向外散開，反向延長線（虛線）經過左方的 F。 \quad 1', r'The refracted ray diverges; its backward extension (dashed) passes through F on the left. \quad 1', '1'),
    P(1, 0, r'畫出經光心的光線，並畫出像。', r'Draw the ray through the optical centre and draw the image.',
      r'像在鏡片左方 2 格、主軸上方 1.5 格（虛線箭咀）。 \quad 1', r'The image is 2 squares left of the lens and 1.5 squares above the axis (dashed arrow). \quad 1', '1'),
    P(1, 2, r'像高多少？', r'What is the height of the image?',
      r'$1.5\times2=3$ cm \quad 1A', r'$1.5\times2=3$ cm \quad 1A', '1A'),
    P(1, 2, r'利用光線圖解釋為何透過眼鏡看物件會覺得物件變小。', r'Use the ray diagram to explain why objects look smaller through the glasses.',
      r'進入眼睛的光線看似由像發出，而像比物體小（又較近），所以看起來較小。 \quad 1', r'The rays entering the eye appear to come from the image, which is smaller than the object, so the object looks smaller. \quad 1', '1')],
   **figs(lambda L: LF(L, 'cc', 4, (-6, 7), (-4, 4), lensH=3.6, objs=[(-4, 3)], Flab=(True, True))))

# SQ-C4 中：射向另一邊 F 的光線
sq(2, r'圖中按比例顯示一個物體及一塊凹透鏡，F 為主焦點，每一小格代表 0.5 cm。光線 q 由物體頂端射向透鏡\textbf{右方}的 F（點線）。',
   r'The figure shows, to scale, an object and a concave lens. F is a principal focus and each small square represents 0.5 cm. Ray q travels from the top of the object towards F on the \textbf{right} of the lens (dotted line).',
   [P(2, 0, r'在圖中完成光線 q 經透鏡後的路徑，並畫出它的反向延長線。', r'In the figure, complete the path of ray q after the lens and draw its backward extension.',
      r'q 在主軸上方 1 格射到透鏡，折射後在主軸上方 1 格平行於主軸前進 \quad 1\\ 反向延長線是向左的水平虛線 \quad 1', r'q meets the lens 1 square above the axis and emerges parallel to the axis 1 square above it \quad 1\\ Its backward extension is a horizontal dashed line to the left \quad 1', '2'),
    P(1, 0, r'畫出經光心的光線，並畫出像。', r'Draw the ray through the optical centre and draw the image.',
      r'經光心的光線與 q 的延長線交於透鏡左方 3 格、主軸上方 1 格，以虛線畫像。 \quad 1', r'The ray through O meets the extension of q 3 squares left of the lens, 1 square above the axis; draw the image as a dashed arrow. \quad 1', '1'),
    P(2, 2, r'求像距及像高。', r'Find the image distance and the image height.',
      r'像距 $=3\times0.5=1.5$ cm \quad 1A\\ 像高 $=1\times0.5=0.5$ cm \quad 1A', r'Image distance $=3\times0.5=1.5$ cm \quad 1A\\ Image height $=1\times0.5=0.5$ cm \quad 1A', '1A+1A')],
   **figs(lambda L: LF(L, 'cc', 4, (-13, 7), (-5, 5), lensH=4.5, objs=[(-12, 4)], rays=[[(-12, 4), (0, 1)]],
                       labs=[(-8, 3, 'q', 'above')], extra=r'\draw[line width=0.6pt,dotted] (0,1) -- (4,0);')))

# SQ-C5 中：像必定在 F 與透鏡之間
sq(2, r'圖中按比例顯示一個物體及一塊凹透鏡，F 為主焦點。',
   r'The figure shows, to scale, an object and a concave lens. F is a principal focus.',
   [P(1, 0, r'在圖中畫出由物體頂端發出、平行於主軸的光線經透鏡後的路徑及其反向延長線。', r'In the figure, draw the ray from the top of the object parallel to the axis after the lens, and its backward extension.',
      r'折射光線向外散開，反向延長線由透鏡（主軸上方 3 格）伸至左方 F。 \quad 1', r'The refracted ray diverges; its backward extension runs from the lens (3 squares above the axis) to F on the left. \quad 1', '1'),
    P(2, 3, r'不論物體放在透鏡左方哪裏，解釋為何像必定位於 F 與透鏡之間。', r'Explain why, wherever the object is placed on the left of the lens, the image is always between F and the lens.',
      r'物頂的平行光線總是在同一高度射到透鏡，它的反向延長線總是同一條由透鏡伸至 F 的線段，像頂必在這線段上 \quad 1\\ 經光心的光線由物頂射向 O，必與這線段相交於 F 與透鏡之間，所以像在 F 與透鏡之間 \quad 1',
      r'The parallel ray from the object top always meets the lens at the same height, so its backward extension is always the same segment from the lens to F, and the image top must lie on it \quad 1\\ The ray from the object top to O always crosses this segment between F and the lens, so the image is between F and the lens \quad 1', '2'),
    P(2, 3, r'把物體由圖中位置移到離透鏡很遠處。預測像的位置及大小怎樣改變。', r'The object is moved from its position in the figure to a point very far from the lens. Predict how the position and size of the image change.',
      r'像移近 F（遠離透鏡） \quad 1\\ 像變得更小 \quad 1', r'The image moves towards F (away from the lens) \quad 1\\ The image becomes smaller \quad 1', '1+1')],
   **figs(lambda L: LF(L, 'cc', 4, (-11, 7), (-4, 4), lensH=3.6, objs=[(-10, 3)])))

# SQ-C6 中：眼睛透過凹透鏡看物體
sq(2, r'眼睛 E 透過一塊凹透鏡觀看一個物體。圖中按比例顯示物體、透鏡及 E，F 為主焦點，每一小格代表 1 cm。',
   r'An eye E looks at an object through a concave lens. The figure shows, to scale, the object, the lens and E. F is a principal focus and each small square represents 1 cm.',
   [P(2, 0, r'在圖中用兩條特殊光線找出物體的像，並畫出像。', r'In the figure, use two special rays to locate the image of the object and draw it.',
      r'平行光線的反向延長線經左方 F；經光心的光線不偏折 \quad 1\\ 像在透鏡左方 2 格、主軸上方 1 格（虛線） \quad 1', r'Backward extension of the parallel ray through the left F; ray through O undeviated \quad 1\\ Image 2 squares left of the lens, 1 square above the axis (dashed) \quad 1', '2'),
    P(2, 0, r'在圖中畫出一條由物體頂端發出、經透鏡進入 E 的光線。', r'In the figure, draw a ray from the top of the object that passes through the lens and enters E.',
      r'連接像頂與 E，與透鏡交於主軸上方 1.5 格；透鏡左方的一段以虛線畫出 \quad 1\\ 光線由物頂射到該點，再射向 E（實線，有箭咀） \quad 1', r'Join the image top to E; the line meets the lens 1.5 squares above the axis; draw the part left of the lens dashed \quad 1\\ The ray goes from the object top to that point and then to E (solid, with arrows) \quad 1', '2'),
    P(1, 2, r'E 看到的像有甚麼性質？', r'What is the nature of the image seen by E?',
      r'虛像、正立、縮小 \quad 1', r'Virtual, upright, diminished \quad 1', '1')],
   **figs(lambda L: LF(L, 'cc', 3, (-7, 9), (-4, 4), lensH=3.6, Flab=(True, True), objs=[(-6, 3)], extra=eye(8.3, 3.55, 194, 'E', 0.9))))

# SQ-C7 中：光線箱實驗（凹透鏡）
sq(2, r'一名學生用一個可射出三條平行光線的光線箱、一塊柱面凹透鏡、一張白紙、鉛筆及直尺，找出凹透鏡的焦距。',
   r'A student uses a ray box that gives three parallel rays, a cylindrical concave lens, a sheet of white paper, a pencil and a ruler to find the focal length of the concave lens.',
   [P(3, 4, r'描述實驗步驟。', r'Describe the procedure.',
      r'把透鏡放在白紙上，畫出透鏡中央的直線；讓三條光線平行於主軸射向透鏡 \quad 1\\ 在每條折射光線上用鉛筆點出兩點（相距較遠），移走透鏡後用直尺連線 \quad 1\\ 把上下兩條折射光線向後延長，交點為 F；量度 F 至透鏡中央的距離即焦距 \quad 1',
      r'Put the lens on the paper and draw its centre line; let the three rays travel parallel to the axis towards the lens \quad 1\\ Mark two well-separated pencil dots on each refracted ray, remove the lens and join the dots with a ruler \quad 1\\ Extend the upper and lower refracted rays backwards; they meet at F. Measure the distance from F to the centre line: this is the focal length \quad 1', '3'),
    P(1, 2, r'為甚麼要把折射光線向後延長，而不是在透鏡另一邊找光線的交點？', r'Why must the refracted rays be extended backwards, instead of finding where they meet on the other side of the lens?',
      r'凹透鏡令光線散開，折射光線在透鏡另一邊永不相交，只有反向延長線才相交。 \quad 1', r'A concave lens makes the rays diverge; they never meet on the other side, and only their backward extensions meet. \quad 1', '1'),
    P(1, 2, r'提出一個提高準確度的方法。', r'Suggest one way to improve the accuracy.',
      r'例如：在房間內調暗燈光使光線清楚；用窄而清晰的光線；每條光線所點的兩點相距較遠；重複並取平均值（任何一項）。 \quad 1', r'E.g. dim the room lights so the rays are clear; use narrow, sharp rays; mark the two dots on each ray far apart; repeat and take the average (any one). \quad 1', '1')])

# SQ-C8 中：擴束器（激光）
_w = 2.0 * (100 + 5.0) / 5.0
sq(2, r'一束直徑 2.0 mm 的平行激光沿主軸射向一塊焦距為 5.0 cm 的凹透鏡，以擴大光束。一塊屏幕放在透鏡後 1.0 m 處，並垂直於主軸。圖中顯示光束邊緣的兩條光線（並非按比例繪畫）。',
   r'A parallel laser beam of diameter 2.0 mm travels along the principal axis towards a concave lens of focal length 5.0 cm, to widen the beam. A screen is placed perpendicular to the axis 1.0 m behind the lens. The figure shows the two rays at the edges of the beam (not drawn to scale).',
   [P(1, 0, r'在圖中完成兩條光線經透鏡後的路徑，並以虛線畫出它們的反向延長線。', r'In the figure, complete the paths of the two rays after the lens and draw their backward extensions as dashed lines.',
      r'兩條光線向外散開，延長線相交於透鏡左方的 F。 \quad 1', r'Both rays diverge; their extensions meet at F on the left of the lens. \quad 1', '1'),
    P(2, 3, r'求屏幕上光斑的直徑。', r'Find the diameter of the light spot on the screen.',
      r'光線看似由 F 發出，F 至屏幕 $=5.0+100=105$ cm；$\dfrac{d}{2.0}=\dfrac{105}{5.0}$ \quad 1M\\ $d=%s$ mm \quad 1A' % sf(_w, 2),
      r'The rays appear to come from F; F to screen $=5.0+100=105$ cm; $\dfrac{d}{2.0}=\dfrac{105}{5.0}$ \quad 1M\\ $d=%s$ mm \quad 1A' % sf(_w, 2), '1M+1A'),
    P(1, 2, r'若改用焦距較短的凹透鏡，屏幕上的光斑會怎樣改變？', r'If a concave lens of shorter focal length is used, how will the spot on the screen change?',
      r'光斑較大（光線散開得更厲害）。 \quad 1', r'The spot is larger (the rays diverge more). \quad 1', '1')],
   **figs(lambda L: LF(L, 'cc', 3, (-7, 8), (-3, 3), grid=False, lensH=1.9, Flab=(True, False), rays=[[(-6.5, 1.3), (0, 1.3)], [(-6.5, -1.3), (0, -1.3)]],
                       extra=r'\draw[line width=1.6pt] (7.5,-2.8) -- (7.5,2.8); \node[above] at (7.5,2.8) {%s};' % L2('屏幕', 'screen', L))))

# SQ-C9 難：非特殊光線經凹透鏡
sq(3, r'圖中按比例顯示一個物體及一塊凹透鏡，F 為主焦點，每一小格代表 1 cm。光線 r 由物體頂端射到透鏡上主軸上方 2 格的一點。',
   r'The figure shows, to scale, an object and a concave lens. F is a principal focus and each small square represents 1 cm. Ray r travels from the top of the object to a point on the lens 2 squares above the axis.',
   [P(2, 0, r'用兩條特殊光線找出物體的像，並把像畫在圖中。', r'Use two special rays to locate the image of the object and draw it in the figure.',
      r'平行光線的延長線經左方 F，經光心的光線不偏折 \quad 1\\ 像在透鏡左方 4 格、主軸上方 1 格（虛線） \quad 1', r'Extension of the parallel ray through the left F; ray through O undeviated \quad 1\\ Image 4 squares left of the lens, 1 square above the axis (dashed) \quad 1', '2'),
    P(2, 0, r'在圖中完成光線 r 經透鏡後的路徑，並畫出它的反向延長線。', r'In the figure, complete the path of ray r after the lens and draw its backward extension.',
      r'折射光線的反向延長線經過像頂 $(-4,1)$ \quad 1\\ 即光線由 $(0,2)$ 沿像頂至該點的方向前進，每 4 格上升 1 格 \quad 1', r'The backward extension of the refracted ray passes through the image top $(-4,1)$ \quad 1\\ i.e. the ray leaves $(0,2)$ in the direction from the image top to that point, rising 1 square every 4 squares \quad 1', '2'),
    P(1, 2, r'解釋 (b) 的畫法。', r'Explain the method used in (b).',
      r'由物頂發出、經透鏡折射的所有光線都看似由像頂發出。 \quad 1', r'All rays from the object top appear to come from the image top after refraction. \quad 1', '1')],
   **figs(lambda L: LF(L, 'cc', 6, (-13, 9), (-4, 4), lensH=3.6, Flab=(True, True), objs=[(-12, 3)], rays=[[(-12, 3), (0, 2)]],
                       labs=[(-10, 2.85, 'r', 'above')])))

# SQ-C10 難：盒內透鏡
sq(3, r'兩條平行於主軸的光線射進一個盒子，盒內有一塊透鏡，透鏡位於虛線處。圖中按比例顯示光線射進及射出盒子的情況，每一小格代表 2 cm。',
   r'Two rays parallel to the principal axis enter a box containing a lens, which is at the dotted line. The figure shows, to scale, the rays entering and leaving the box. Each small square represents 2 cm.',
   [P(2, 2, r'盒內是哪一種透鏡？解釋。', r'What type of lens is in the box? Explain.',
      r'凹透鏡 \quad 1\\ 平行光線射出後互相散開（離開主軸），透鏡是發散透鏡 \quad 1', r'Concave lens \quad 1\\ The parallel rays spread out (away from the axis) after leaving, so it is a diverging lens \quad 1', '1+1'),
    P(2, 0, r'在圖中找出透鏡的主焦點，並由此求焦距。', r'Locate a principal focus of the lens in the figure and hence find the focal length.',
      r'把射出的光線向後延長，與主軸相交於透鏡左方 4 格 \quad 1\\ $f=4\times2=8$ cm \quad 1A', r'Extend the emerging rays backwards; they meet the axis 4 squares left of the lens \quad 1\\ $f=4\times2=8$ cm \quad 1A', '1+1A'),
    P(1, 1, r'一條光線沿主軸射進盒子，它會怎樣射出？', r'A ray enters the box along the principal axis. How will it leave the box?',
      r'沿主軸射出，不偏折。 \quad 1', r'It leaves along the axis, undeviated. \quad 1', '1')],
   **figs(lambda L: LF(L, 'cc', None, (-9, 9), (-4, 6), lens=False,
                       rays=[[(-8.5, 2), (-2, 2)], [(-8.5, -1), (-2, -1)], [(2, 3), (8, 6)], [(2, -1.5), (8, -3)]],
                       extra=r'\draw[line width=0.9pt,fill=gray!25] (-2,-3.5) rectangle (2,4.5); \draw[line width=0.6pt,dotted] (0,-3.5) -- (0,4.5);')))

# =====================================================================
# rays：S（13）
# =====================================================================
T = 'rays'

_a = math.degrees(math.atan(3.0 / 12))
s(1, 2, 3, r'一條在主軸上方 3.0 cm、平行於主軸的光線射向一塊焦距為 12 cm 的凸透鏡。求光線折射後與主軸所成的角。',
  r'A ray parallel to the principal axis and 3.0 cm above it travels towards a convex lens of focal length 12 cm. Find the angle between the refracted ray and the principal axis.',
  r'折射光線經主焦點：$\tan\theta=\dfrac{3.0}{12}$ \quad 1M\\ $\theta=%s^\circ$ \quad 1A' % dp(_a, 1),
  r'The refracted ray passes through the principal focus: $\tan\theta=\dfrac{3.0}{12}$ \quad 1M\\ $\theta=%s^\circ$ \quad 1A' % dp(_a, 1))

s(1, 2, 3, r'在一幅按比例繪畫的光線圖中，每一小格代表 2.5 cm。由物體頂端發出的兩條特殊光線經凸透鏡折射後，相交於透鏡右方 7 格、主軸下方 2 格的一點。求像距及像高。',
  r'In a ray diagram drawn to scale, each small square represents 2.5 cm. Two special rays from the top of an object cross, after refraction by a convex lens, at a point 7 squares to the right of the lens and 2 squares below the axis. Find the image distance and the image height.',
  r'像距 $=7\times2.5=%s$ cm \quad 1A\\ 像高 $=2\times2.5=%s$ cm \quad 1A' % (g(7 * 2.5), g(2 * 2.5)),
  r'Image distance $=7\times2.5=%s$ cm \quad 1A\\ Image height $=2\times2.5=%s$ cm \quad 1A' % (g(7 * 2.5), g(2 * 2.5)))

_h = 4.0 * 15 / 30
s(1, 2, 3, r'一個高 4.0 cm 的物體放在凸透鏡前 30 cm 處，在透鏡後 15 cm 的屏幕上形成清晰的像。利用由物頂射向光心的光線，求像高。',
  r'An object 4.0 cm tall is placed 30 cm in front of a convex lens, and a sharp image is formed on a screen 15 cm behind the lens. Using the ray from the object top through the optical centre, find the height of the image.',
  r'經光心的光線不偏折，相似三角形：$\dfrac{h_i}{15}=\dfrac{4.0}{30}$ \quad 1M\\ $h_i=%s$ cm \quad 1A' % sf(_h, 2),
  r'The ray through O is undeviated; similar triangles: $\dfrac{h_i}{15}=\dfrac{4.0}{30}$ \quad 1M\\ $h_i=%s$ cm \quad 1A' % sf(_h, 2))

_a = math.degrees(math.atan(4.0 / 15))
s(1, 2, 3, r'一個細小燈泡放在焦距為 15 cm 的凸透鏡的主焦點上。由燈泡發出的一條光線射到透鏡上主軸上方 4.0 cm 的一點。求這條光線射到透鏡前與主軸所成的角，並描述它折射後的方向。',
  r'A small bulb is placed at the principal focus of a convex lens of focal length 15 cm. A ray from the bulb strikes the lens at a point 4.0 cm above the principal axis. Find the angle between this ray and the axis before it reaches the lens, and describe its direction after refraction.',
  r'$\tan\theta=\dfrac{4.0}{15}$，$\theta=%s^\circ$ \quad 1A\\ 折射後平行於主軸（在主軸上方 4.0 cm） \quad 1' % dp(_a, 1),
  r'$\tan\theta=\dfrac{4.0}{15}$, $\theta=%s^\circ$ \quad 1A\\ After refraction it travels parallel to the axis (4.0 cm above it) \quad 1' % dp(_a, 1))

_d = 6.0 * (10 - 5.0) / 10
s(2, 2, 3, r'一束直徑 6.0 cm 的平行光沿主軸射向一塊焦距為 10 cm 的凸透鏡。一塊屏幕放在透鏡後 5.0 cm 處，並垂直於主軸。求屏幕上光斑的直徑。',
  r'A parallel beam of light of diameter 6.0 cm travels along the principal axis towards a convex lens of focal length 10 cm. A screen is placed perpendicular to the axis 5.0 cm behind the lens. Find the diameter of the light patch on the screen.',
  r'光線會聚於 F（透鏡後 10 cm），屏幕與 F 相距 5.0 cm：$\dfrac{d}{6.0}=\dfrac{10-5.0}{10}$ \quad 1M\\ $d=%s$ cm \quad 1A' % sf(_d, 2),
  r'The rays converge at F (10 cm behind the lens); the screen is 5.0 cm from F: $\dfrac{d}{6.0}=\dfrac{10-5.0}{10}$ \quad 1M\\ $d=%s$ cm \quad 1A' % sf(_d, 2))

_d = 5.0 * (32 - 20) / 20
s(2, 2, 3, r'一束直徑 5.0 cm 的平行光沿主軸射向一塊焦距為 20 cm 的凸透鏡。屏幕放在透鏡後 32 cm 處。求屏幕上光斑的直徑。',
  r'A parallel beam of light of diameter 5.0 cm travels along the principal axis towards a convex lens of focal length 20 cm. A screen is placed 32 cm behind the lens. Find the diameter of the light patch on the screen.',
  r'光線經 F 後再散開，屏幕在 F 後 $32-20=12$ cm：$\dfrac{d}{5.0}=\dfrac{12}{20}$ \quad 1M\\ $d=%s$ cm \quad 1A' % sf(_d, 2),
  r'The rays cross at F and spread out; the screen is $32-20=12$ cm beyond F: $\dfrac{d}{5.0}=\dfrac{12}{20}$ \quad 1M\\ $d=%s$ cm \quad 1A' % sf(_d, 2))

_y = 2.0 * 10 / (30 - 10)
s(2, 3, 4, r'一個高 2.0 cm 的物體放在焦距為 10 cm 的凸透鏡前 30 cm 處。由物頂經過左方主焦點的光線射到透鏡上。求這條光線射到透鏡的位置，並由此寫出像高。',
  r'An object 2.0 cm tall is placed 30 cm in front of a convex lens of focal length 10 cm. The ray from the object top through the principal focus on the left strikes the lens. Find where this ray strikes the lens, and hence state the height of the image.',
  r'相似三角形：$\dfrac{y}{10}=\dfrac{2.0}{30-10}$ \quad 1M\\ $y=%s$ cm，在主軸下方 \quad 1A\\ 光線折射後在該高度平行前進並經過像頂，像高 $=%s$ cm（倒立） \quad 1A' % (sf(_y, 2), sf(_y, 2)),
  r'Similar triangles: $\dfrac{y}{10}=\dfrac{2.0}{30-10}$ \quad 1M\\ $y=%s$ cm below the axis \quad 1A\\ The ray then travels parallel at this height through the image top, so the image height $=%s$ cm (inverted) \quad 1A' % (sf(_y, 2), sf(_y, 2)))

_f = 2.5 * 40 / (2.5 + 1.5)
s(2, 3, 4, r'一條在主軸上方 2.5 cm、平行於主軸的光線射向一塊凸透鏡。在透鏡後 40 cm 處，折射光線在主軸下方 1.5 cm。求透鏡的焦距。',
  r'A ray parallel to the principal axis and 2.5 cm above it travels towards a convex lens. At 40 cm behind the lens, the refracted ray is 1.5 cm below the axis. Find the focal length of the lens.',
  r'折射光線經 F 穿過主軸：$\dfrac{2.5}{f}=\dfrac{1.5}{40-f}$ \quad 1M\\ $2.5(40-f)=1.5f$ \quad 1M\\ $f=%s$ cm \quad 1A' % g(_f),
  r'The refracted ray crosses the axis at F: $\dfrac{2.5}{f}=\dfrac{1.5}{40-f}$ \quad 1M\\ $2.5(40-f)=1.5f$ \quad 1M\\ $f=%s$ cm \quad 1A' % g(_f))

_y = 5.0 * 40 / 24
s(2, 2, 3, r'一個高 5.0 cm 的物體放在凸透鏡前 24 cm 處。由物頂射向光心的光線射到透鏡後 40 cm 的屏幕上。這點在主軸下方多遠？',
  r'An object 5.0 cm tall is placed 24 cm in front of a convex lens. The ray from the object top through the optical centre reaches a screen 40 cm behind the lens. How far below the principal axis is this point?',
  r'光線不偏折：$\dfrac{y}{40}=\dfrac{5.0}{24}$ \quad 1M\\ $y=%s$ cm \quad 1A' % sf(_y, 3),
  r'The ray is undeviated: $\dfrac{y}{40}=\dfrac{5.0}{24}$ \quad 1M\\ $y=%s$ cm \quad 1A' % sf(_y, 3))

_h = 50 * math.tan(math.radians(5.0))
s(2, 2, 3, r'相機鏡頭可視為一塊焦距為 50 mm 的凸透鏡。由遠處一顆星發出的平行光線與主軸成 $5.0^\circ$ 射向鏡頭。星的像在感光器上離主軸多遠？（感光器在焦平面上。）',
  r'A camera lens can be treated as a convex lens of focal length 50 mm. Parallel rays from a distant star reach the lens at $5.0^\circ$ to the principal axis. How far from the axis is the image of the star on the sensor? (The sensor is at the focal plane.)',
  r'經光心的光線不偏折，在焦平面上的位置即像點：$y=50\tan5.0^\circ$ \quad 1M\\ $=%s$ mm \quad 1A' % sf(_h, 3),
  r'The ray through O is undeviated and meets the focal plane at the image point: $y=50\tan5.0^\circ$ \quad 1M\\ $=%s$ mm \quad 1A' % sf(_h, 3))

_f = 2.4 * 30 / (2.4 + 1.2)
s(2, 2, 3, r'由物體頂端平行於主軸射出的光線在主軸上方 2.4 cm 射到凸透鏡，折射後經過透鏡後 30 cm、主軸下方 1.2 cm 的像頂。求透鏡的焦距。',
  r'A ray from the top of an object, parallel to the principal axis, meets a convex lens 2.4 cm above the axis. After refraction it passes through the image top, 30 cm behind the lens and 1.2 cm below the axis. Find the focal length of the lens.',
  r'光線由 $(0,2.4)$ 到 $(30,-1.2)$，在 F 穿過主軸：$\dfrac{2.4}{f}=\dfrac{2.4+1.2}{30}$ \quad 1M\\ $f=%s$ cm \quad 1A' % g(_f),
  r'The ray goes from $(0,2.4)$ to $(30,-1.2)$ and crosses the axis at F: $\dfrac{2.4}{f}=\dfrac{2.4+1.2}{30}$ \quad 1M\\ $f=%s$ cm \quad 1A' % g(_f))

_u = 12 + 3.0 * 12 / 1.5
s(3, 3, 4, r'一個高 3.0 cm 的物體放在焦距為 12 cm 的凸透鏡前。由物頂經過左方主焦點的光線射到透鏡上主軸下方 1.5 cm 的一點。求物距。',
  r'An object 3.0 cm tall is placed in front of a convex lens of focal length 12 cm. The ray from the object top through the principal focus on the left strikes the lens 1.5 cm below the axis. Find the object distance.',
  r'相似三角形（以 F 為頂點）：$\dfrac{3.0}{u-12}=\dfrac{1.5}{12}$ \quad 1M\\ $u-12=24$ \quad 1M\\ $u=%s$ cm \quad 1A' % g(_u),
  r'Similar triangles with vertex at F: $\dfrac{3.0}{u-12}=\dfrac{1.5}{12}$ \quad 1M\\ $u-12=24$ \quad 1M\\ $u=%s$ cm \quad 1A' % g(_u))

# 點光源：30 cm，f = 10 cm，光線射到透鏡高 3.0 cm
_k = 3.0 / 30
_yF = _k * 10
_v = 3.0 / ((3.0 - _yF) / 10)
s(3, 3, 4, r'一個點光源放在焦距為 10 cm 的凸透鏡前 30 cm 的主軸上。由光源發出的一條光線射到透鏡上主軸上方 3.0 cm 的一點。畫一條經光心並與這條光線平行的輔助線，它在透鏡後的焦平面上離主軸多遠？由此求這條光線折射後在透鏡後多遠處穿過主軸。',
  r'A point source is on the principal axis 30 cm in front of a convex lens of focal length 10 cm. A ray from the source strikes the lens 3.0 cm above the axis. A construction line is drawn through the optical centre parallel to this ray. How far from the axis is it at the focal plane behind the lens? Hence find how far behind the lens the refracted ray crosses the axis.',
  r'輔助線斜率 $\frac{3.0}{30}$，在焦平面：$y=\dfrac{3.0}{30}\times10=%s$ cm（主軸上方） \quad 1A\\ 折射光線經 $(0,3.0)$ 及 $(10,%s)$，每 10 cm 下降 %s cm \quad 1M\\ 穿過主軸處：$\dfrac{3.0}{%s}\times10=%s$ cm \quad 1A' % (sf(_yF, 2), sf(_yF, 2), sf(3.0 - _yF, 2), sf(3.0 - _yF, 2), g(_v)),
  r'Gradient of the construction line $\frac{3.0}{30}$; at the focal plane $y=\dfrac{3.0}{30}\times10=%s$ cm (above the axis) \quad 1A\\ The refracted ray passes $(0,3.0)$ and $(10,%s)$, dropping %s cm every 10 cm \quad 1M\\ It crosses the axis at $\dfrac{3.0}{%s}\times10=%s$ cm \quad 1A' % (sf(_yF, 2), sf(_yF, 2), sf(3.0 - _yF, 2), sf(3.0 - _yF, 2), g(_v)))

# =====================================================================
# concave：S（7）
# =====================================================================
T = 'concave'

_a = math.degrees(math.atan(2.0 / 8.0))
s(1, 2, 3, r'一條在主軸上方 2.0 cm、平行於主軸的光線射向一塊焦距為 8.0 cm 的凹透鏡。求光線折射後與主軸所成的角。',
  r'A ray parallel to the principal axis and 2.0 cm above it travels towards a concave lens of focal length 8.0 cm. Find the angle between the refracted ray and the principal axis.',
  r'折射光線看似由入射一邊的 F 發出：$\tan\theta=\dfrac{2.0}{8.0}$ \quad 1M\\ $\theta=%s^\circ$ \quad 1A' % dp(_a, 1),
  r'The refracted ray appears to come from F on the incident side: $\tan\theta=\dfrac{2.0}{8.0}$ \quad 1M\\ $\theta=%s^\circ$ \quad 1A' % dp(_a, 1))

_d = 3.0 * (15 + 15) / 15
s(1, 2, 3, r'一束直徑 3.0 cm 的平行光沿主軸射向一塊焦距為 15 cm 的凹透鏡。在透鏡後 15 cm 處放一塊屏幕，並垂直於主軸。求屏幕上光斑的直徑。',
  r'A parallel beam of light of diameter 3.0 cm travels along the principal axis towards a concave lens of focal length 15 cm. A screen is placed perpendicular to the axis 15 cm behind the lens. Find the diameter of the light patch on the screen.',
  r'光線看似由透鏡前 15 cm 的 F 發出，F 至屏幕 30 cm：$\dfrac{d}{3.0}=\dfrac{30}{15}$ \quad 1M\\ $d=%s$ cm \quad 1A' % sf(_d, 2),
  r'The rays appear to come from F, 15 cm in front of the lens; F to screen is 30 cm: $\dfrac{d}{3.0}=\dfrac{30}{15}$ \quad 1M\\ $d=%s$ cm \quad 1A' % sf(_d, 2))

_f = 24 * 2.0 / (5.0 - 2.0)
s(2, 3, 4, r'一束直徑 2.0 cm 的平行光沿主軸射向一塊凹透鏡。在透鏡後 24 cm 處，光斑的直徑為 5.0 cm。求透鏡的焦距。',
  r'A parallel beam of light of diameter 2.0 cm travels along the principal axis towards a concave lens. At 24 cm behind the lens, the diameter of the light patch is 5.0 cm. Find the focal length of the lens.',
  r'光線看似由 F 發出：$\dfrac{5.0}{2.0}=\dfrac{f+24}{f}$ \quad 1M\\ $5.0f=2.0f+48$ \quad 1M\\ $f=%s$ cm \quad 1A' % g(_f),
  r'The rays appear to come from F: $\dfrac{5.0}{2.0}=\dfrac{f+24}{f}$ \quad 1M\\ $5.0f=2.0f+48$ \quad 1M\\ $f=%s$ cm \quad 1A' % g(_f))

_y = 6.0 * 10 / (20 + 10)
s(2, 2, 3, r'一塊凹透鏡的焦距為 10 cm。一條光線由透鏡前 20 cm、主軸上方 6.0 cm 的一點射出，方向對準透鏡後的主焦點。求光線射到透鏡的高度，並描述它折射後的方向。',
  r'A concave lens has a focal length of 10 cm. A ray starts from a point 20 cm in front of the lens and 6.0 cm above the axis, directed towards the principal focus behind the lens. Find the height at which the ray strikes the lens and describe its direction after refraction.',
  r'光線對準透鏡後 10 cm 的 F：$\dfrac{y}{10}=\dfrac{6.0}{20+10}$，$y=%s$ cm \quad 1A\\ 折射後在主軸上方 %s cm 處平行於主軸前進 \quad 1' % (sf(_y, 2), sf(_y, 2)),
  r'The ray is aimed at F, 10 cm behind the lens: $\dfrac{y}{10}=\dfrac{6.0}{20+10}$, $y=%s$ cm \quad 1A\\ After refraction it travels parallel to the axis, %s cm above it \quad 1' % (sf(_y, 2), sf(_y, 2)))

s(2, 2, 3, r'一個高 4.0 cm 的物體豎立在一塊焦距為 12 cm 的凹透鏡前的主焦點上。利用平行光線的反向延長線及經光心的光線，求像距及像高。',
  r'An object 4.0 cm tall stands at the principal focus in front of a concave lens of focal length 12 cm. Using the backward extension of the parallel ray and the ray through the optical centre, find the image distance and the image height.',
  r'兩條線是長方形（寬 12 cm、高 4.0 cm）的對角線，交於中點 \quad 1M\\ 像距 $=6.0$ cm，像高 $=2.0$ cm \quad 1A',
  r'The two lines are the diagonals of a rectangle (12 cm wide, 4.0 cm high) and meet at its centre \quad 1M\\ Image distance $=6.0$ cm, image height $=2.0$ cm \quad 1A')

# 物 20 cm、高 3.0 cm，f = 10 cm
_x = 3.0 / (3.0 / 10 + 3.0 / 20)
_hi = 3.0 * _x / 20
s(3, 3, 4, r'一個高 3.0 cm 的物體放在焦距為 10 cm 的凹透鏡前 20 cm 處。像頂位於「平行光線的反向延長線」與「經光心的光線」的交點。利用相似三角形求像距及像高。',
  r'An object 3.0 cm tall is placed 20 cm in front of a concave lens of focal length 10 cm. The image top is where the backward extension of the parallel ray meets the ray through the optical centre. Use similar triangles to find the image distance and the image height.',
  r'設像距 $x$、像高 $h$。延長線（由 F 到透鏡上 3.0 cm）：$\dfrac{h}{10-x}=\dfrac{3.0}{10}$ \quad 1M\\ 經光心的光線：$\dfrac{h}{x}=\dfrac{3.0}{20}$ \quad 1M\\ 解得 $x=%s$ cm，$h=%s$ cm \quad 1A' % (sf(_x, 3), sf(_hi, 2)),
  r'Let the image distance be $x$ and height $h$. Extension (from F to 3.0 cm on the lens): $\dfrac{h}{10-x}=\dfrac{3.0}{10}$ \quad 1M\\ Ray through O: $\dfrac{h}{x}=\dfrac{3.0}{20}$ \quad 1M\\ Solving: $x=%s$ cm, $h=%s$ cm \quad 1A' % (sf(_x, 3), sf(_hi, 2)))

_f = 2.0 / (12 / 1.5 - 1)
s(3, 3, 4, r'一束直徑 1.5 mm 的平行激光沿主軸射向一塊凹透鏡。要令光束在透鏡後 2.0 m 處的直徑變為 12 mm，透鏡的焦距應是多少？',
  r'A parallel laser beam of diameter 1.5 mm travels along the principal axis towards a concave lens. To make the beam 12 mm in diameter at 2.0 m behind the lens, what should the focal length of the lens be?',
  r'光線看似由 F 發出：$\dfrac{12}{1.5}=\dfrac{f+2.0}{f}$ \quad 1M\\ $8f=f+2.0$ \quad 1M\\ $f=%s$ m $=%s$ cm \quad 1A' % (sf(_f, 3), sf(_f * 100, 3)),
  r'The rays appear to come from F: $\dfrac{12}{1.5}=\dfrac{f+2.0}{f}$ \quad 1M\\ $8f=f+2.0$ \quad 1M\\ $f=%s$ m $=%s$ cm \quad 1A' % (sf(_f, 3), sf(_f * 100, 3)))


# ======================================================================
def _selfcheck():
    from collections import Counter
    assert len(Q) == 100, len(Q)
    cnt = Counter((q['topic'], q['kind']) for q in Q)
    assert cnt == Counter({('rays', 'MC'): 33, ('rays', 'SQ'): 20, ('rays', 'S'): 13,
                           ('concave', 'MC'): 17, ('concave', 'SQ'): 10, ('concave', 'S'): 7}), cnt
    for opts, ok, letter in CHECK:
        assert opts['ABCD'.index(letter)] == ok, (opts, ok, letter)
    for i, q in enumerate(Q):
        assert q['diff'] in (1, 2, 3) and q['topic'] in TOPICS
        if q['kind'] == 'MC':
            for L in ('zh', 'en'):
                o = q.get('opts_' + L) or q['opts']
                assert len(o) == 4 and len(set(o)) == 4, (i, o)
            assert q['answer'] in 'ABCD'
        elif q['kind'] == 'SQ':
            assert 2 <= len(q['parts']) <= 4, i
            assert 2 <= sum(p['marks'] for p in q['parts']) <= 8, i
        else:
            assert 2 <= q['marks'] <= 3, i
        txt = repr(q)
        assert '<br' not in txt and 'if False' not in txt
    # 重算關鍵數值（透鏡公式核對作圖結果）
    img = lambda u, f: u * f / (u - f)
    assert img(12, 4) == 6 and img(9, 3) == 4.5 and img(15, 5) == 7.5 and img(6, 4) == 12
    assert abs(img(4, 6) + 12) < 1e-9 and abs(img(12, 4) - 6) < 1e-9 and img(15, 6) == 10
    cimg = lambda u, f: u * f / (u + f)   # 凹透鏡虛像距
    assert cimg(12, 6) == 4 and cimg(6, 12) == 4 and cimg(4, 4) == 2 and cimg(12, 4) == 3 and cimg(8, 8) == 4 and cimg(12, 12) == 6
    assert abs(cimg(24, 12) - 8) < 1e-9 and abs(cimg(20, 10) - 20 / 3) < 1e-9
    assert abs(img(6, 4) - 12) < 1e-9 and abs(img(30, 10) - 15) < 1e-9
    d = Counter(q['diff'] for q in Q)
    a = Counter(q['answer'] for q in Q if q['kind'] == 'MC')
    nf = sum(1 for q in Q if q.get('fig') or q.get('fig_zh'))
    sqf = sum(1 for q in Q if q['kind'] == 'SQ' and (q.get('fig') or q.get('fig_zh')))
    return dict(diff=dict(sorted(d.items())), ans=dict(sorted(a.items())), figs=nf, sq_with_fig=sqf)


if __name__ == '__main__':
    print(_selfcheck())
else:
    _selfcheck()
