import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
from figlib import thermometer, bulb
from decimal import Decimal, ROUND_HALF_UP
from fractions import Fraction as Fr

TOPICS = {'reverse': {'zh': '逆向作圖及判斷透鏡', 'en': 'Locating lenses and focal points'},
          'concave': {'zh': '凹透鏡光線', 'en': 'Rays for concave lenses'}}
Q = []


# ================= 數字 =================
def sf(x, n=3):
    """n 位有效數字，四捨五入（ROUND_HALF_UP），保留尾 0。"""
    x = float(x)
    if x == 0:
        return '0'
    d = Decimal(repr(x))
    e = d.adjusted()
    r = d.quantize(Decimal(1).scaleb(e - n + 1), rounding=ROUND_HALF_UP)
    if r.adjusted() != e:
        r = d.quantize(Decimal(1).scaleb(e - n + 2), rounding=ROUND_HALF_UP)
    return format(r, 'f')


def nm(x, n=3):
    """整數照寫，否則 n 位有效數字。"""
    x = float(x)
    if abs(x - round(x)) < 1e-9:
        return '%d' % round(x)
    return sf(x, n)


def fl(u, v):
    """透鏡公式（實正虛負）：1/f = 1/u + 1/v。"""
    return Fr(u) * Fr(v) / (Fr(u) + Fr(v))


def vimg(u, f):
    """由 u、f 求 v（實正虛負）。"""
    return 1 / (1 / Fr(f) - 1 / Fr(u))


def cross0(x1, y1, x2, y2):
    """直線經 (x1,y1)、(x2,y2)，與主軸 y=0 的交點 x。"""
    return Fr(x1) + (Fr(x2) - Fr(x1)) * Fr(y1) / (Fr(y1) - Fr(y2))


# ================= 圖 =================
def T(b, u=0.45):
    return (r'\begin{tikzpicture}[font=\small,line cap=round,x=%scm,y=%scm]' % (u, u)) + b + r'\end{tikzpicture}'


def grid(x0, x1, y0, y1):
    return r'\draw[black!30,very thin,step=1] (%g,%g) grid (%g,%g);' % (x0, y0, x1, y1)


def axis(x0, x1):
    return r'\draw[semithick] (%g,0) -- (%g,0);' % (x0, x1)


def arr(x, h, lab, dashed=False, pos=None):
    st = r'line width=1.1pt,-{Stealth[length=2.3mm,width=1.9mm]}' + (',dashed' if dashed else '')
    pos = pos or ('above' if h > 0 else 'below')
    return r'\draw[%s] (%g,0) -- (%g,%g);\node[%s,inner sep=1.5pt] at (%g,%g) {%s};' % (st, x, x, h, pos, x, h, lab)


def lens(x, H, kind='convex', lab=None, labpos='above'):
    if kind == 'convex':
        s = r'\draw[line width=1pt,{Stealth[length=2.3mm,width=2.2mm]}-{Stealth[length=2.3mm,width=2.2mm]}] (%g,%g) -- (%g,%g);' % (x, -H, x, H)
    elif kind == 'concave':
        s = r'\draw[line width=1pt,{Stealth[length=2.3mm,width=2.2mm,reversed]}-{Stealth[length=2.3mm,width=2.2mm,reversed]}] (%g,%g) -- (%g,%g);' % (x, -H, x, H)
    else:  # 未知透鏡：虛線
        s = r'\draw[line width=0.9pt,dash pattern=on 4pt off 2.5pt] (%g,%g) -- (%g,%g);' % (x, -H, x, H)
    if lab:
        e = H + (0.45 if kind == 'concave' else 0)
        s += r'\node[%s,inner sep=2pt] at (%g,%g) {%s};' % (labpos, x, e if labpos == 'above' else -e, lab)
    return s


def pt(x, lab, pos='below', y=0):
    off = -0.12 if pos == 'below' else 0.12
    return r'\fill (%g,%g) circle (1.5pt);\node[%s,inner sep=1.5pt,fill=white] at (%g,%g) {%s};' % (x, y, pos, x, y + off, lab)


def dot(x, y, lab, pos='above'):
    return r'\fill (%g,%g) circle (1.7pt);\node[%s,inner sep=3pt] at (%g,%g) {%s};' % (x, y, pos, x, y, lab)


def ray(pts, dashed=False, arrow=True, w='semithick'):
    s = ''
    for (a, b), (c, d) in zip(pts, pts[1:]):
        a, b, c, d = float(a), float(b), float(c), float(d)
        if dashed:
            s += r'\draw[%s,dashed] (%.3f,%.3f) -- (%.3f,%.3f);' % (w, a, b, c, d)
        elif arrow:
            mx, my = (a + c) / 2, (b + d) / 2
            s += r'\draw[%s,-{Stealth[length=2.2mm]}] (%.3f,%.3f) -- (%.3f,%.3f);' % (w, a, b, mx, my)
            s += r'\draw[%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (w, mx, my, c, d)
        else:
            s += r'\draw[%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (w, a, b, c, d)
    return s


def box(x0, x1, y0, y1, lab):
    return (r'\fill[black!12] (%g,%g) rectangle (%g,%g);\draw[thick] (%g,%g) rectangle (%g,%g);' % (x0, y0, x1, y1, x0, y0, x1, y1) +
            r'\node[above,inner sep=2pt] at (%g,%g) {%s};' % ((x0 + x1) / 2, y1, lab))


def scene(x0, x1, y0, y1, body, u=0.45):
    return T(grid(x0, x1, y0, y1) + axis(x0, x1) + body, u)


def tab(rows, spec):
    s = r'{\renewcommand{\arraystretch}{1.3}\begin{tabular}{' + spec + r'}\hline '
    for r in rows:
        s += ' & '.join(r) + r'\\\hline '
    return s + r'\end{tabular}}'


# ================= 題目建構 =================
_cnt = {k: 0 for k in 'ABCD'}


def _pick():
    n = len(Q)
    order = 'ABCD'[n % 4:] + 'ABCD'[:n % 4]
    return min(order, key=lambda k: (_cnt[k], order.index(k)))


def _zh(o):
    return o[0] if isinstance(o, tuple) else o


def _en(o):
    return o[1] if isinstance(o, tuple) else o


def mc(diff, topic, zh, en, cor, wrongs, wz, we, letter=None, **kw):
    """cor 及 wrongs：字串（中英相同）或 (zh, en)。why 內 @C 代正確字母，@0 @1 @2 代錯誤選項字母（按 wrongs 次序）。"""
    letter = letter or _pick()
    _cnt[letter] += 1
    i = 'ABCD'.index(letter)
    ops = list(wrongs)
    ops.insert(i, cor)
    wl = [L for L in 'ABCD' if L != letter]
    for k, L in [('@C', letter), ('@0', wl[0]), ('@1', wl[1]), ('@2', wl[2])]:
        wz = wz.replace(k, L); we = we.replace(k, L)
    d = {'kind': 'MC', 'diff': diff, 'topic': topic, 'zh': zh, 'en': en,
         'opts_zh': [_zh(o) for o in ops], 'opts_en': [_en(o) for o in ops], 'answer': letter,
         '_chk': _zh(cor), '_chk_en': _en(cor), 'why_zh': wz, 'why_en': we}
    d.update(kw)
    Q.append(d)


def mcfix(diff, topic, zh, en, opts, letter, wz, we, **kw):
    """選項固定（例如圖中的 P、Q、R、S）。"""
    _cnt[letter] += 1
    d = {'kind': 'MC', 'diff': diff, 'topic': topic, 'zh': zh, 'en': en, 'opts': list(opts), 'answer': letter,
         'why_zh': wz, 'why_en': we}
    d.update(kw)
    Q.append(d)


SZ = {'1': '只有 (1)', '2': '只有 (2)', '3': '只有 (3)', '12': '只有 (1) 和 (2)', '13': '只有 (1) 和 (3)',
      '23': '只有 (2) 和 (3)', '123': '(1)、(2) 和 (3)'}
SE = {'1': '(1) only', '2': '(2) only', '3': '(3) only', '12': '(1) and (2) only', '13': '(1) and (3) only',
      '23': '(2) and (3) only', '123': '(1), (2) and (3)'}


def st(k):
    return (SZ[k], SE[k])


def PQRS(xs, correct_x):
    """xs：四個候選點位置（由左至右）；回傳 (標籤字串, 正確字母)。"""
    xs = sorted(xs)
    return xs, 'ABCD'[xs.index(correct_x)]


def S(diff, topic, marks, lines, zh, en, az, ae, **kw):
    d = {'kind': 'S', 'diff': diff, 'topic': topic, 'marks': marks, 'lines': lines, 'zh': zh, 'en': en, 'ans_zh': az, 'ans_en': ae}
    d.update(kw)
    Q.append(d)


def SQ(diff, topic, zh, en, parts, **kw):
    d = {'kind': 'SQ', 'diff': diff, 'topic': topic, 'zh': zh, 'en': en, 'parts': parts}
    d.update(kw)
    Q.append(d)


def P(marks, lines, zh, en, mz, me, mark):
    return {'marks': marks, 'lines': lines, 'zh': zh, 'en': en, 'ms_zh': mz, 'ms_en': me, 'mark': mark}


F1 = {'cap_zh': '圖 1', 'cap_en': 'Figure 1'}
LAB4 = 'PQRS'
CHK = []   # (計算值, 預期值) 供 _selfcheck 重算


def pts4(xs, pos='below'):
    return ''.join(pt(x, LAB4[i], pos) for i, x in enumerate(sorted(xs)))


# ======================================================================
# 逆向作圖及判斷透鏡：MC（33）
# ======================================================================
SQ1C = r'（圖中每小格代表 1 cm。）'
SQ1E = r'(Each small square in the figure represents 1 cm.)'

# RM1 易：由 O、I 找光心（候選點）
xo, ho, xl, xi = 1, 2, 5, 17
hi = -ho * Fr(xi - xl, xl - xo)
CHK.append((cross0(xo, ho, xi, hi), xl))
xs, L = PQRS([5, 8, 9, 12], 5)
fig = scene(0, 18, -7, 3, arr(xo, ho, 'O') + arr(xi, float(hi), 'I') + pts4(xs, 'above'))
mcfix(1, 'reverse',
      r'圖中 O 是物體，I 是 O 經一塊透鏡所成的像。透鏡沒有畫出。透鏡的光心位於主軸上哪一點？',
      r'In the figure, O is an object and I is the image of O formed by a lens. The lens is not shown. At which point on the principal axis is the optical centre of the lens?',
      LAB4, L,
      r'通過光心的光線不偏折，所以連接 O 頂端和 I 頂端的直線必定經過光心。這直線與主軸相交於 P。Q 是透鏡的一個主焦點；R 是 O 與 I 之間的中點，只有像與物體大小相同時光心才在中點。',
      r'A ray through the optical centre is undeviated, so the straight line joining the top of O and the top of I must pass through the optical centre. This line cuts the principal axis at P. Q is a principal focus of the lens; R is the midpoint between O and I, which is the optical centre only when the image is the same size as the object.',
      fig=fig)

# RM2 易：透鏡已知，找右方主焦點
xo, ho, xl, f2 = 2, 3, 8, 4
v2 = vimg(xl - xo, f2); xi = xl + v2; hi = -ho * v2 / (xl - xo)
CHK.append((cross0(xl, ho, xi, hi), xl + f2))
xs, L = PQRS([10, 11, 12, 14], 12)
fig = scene(0, 21, -7, 4, arr(xo, ho, 'O') + lens(xl, 3.6, 'convex', 'L') + arr(float(xi), float(hi), 'I') + pts4(xs, 'above'))
mcfix(1, 'reverse',
      r'物體 O 經凸透鏡 L 形成實像 I，如圖所示。主軸上哪一點是透鏡右方的主焦點？',
      r'A convex lens L forms a real image I of an object O as shown. Which point on the principal axis is the principal focus on the right of the lens?',
      LAB4, L,
      r'由 O 頂端畫一條平行於主軸的光線到透鏡，折射後必定經過右方主焦點並到達 I 的頂端。連接透鏡上該點與 I 頂端的直線與主軸相交於 R，所以 R 是主焦點（焦距 4 格）。S 是透鏡與 I 之間的中點，並非主焦點。',
      r'Draw a ray from the top of O parallel to the principal axis to the lens. After refraction it passes through the principal focus on the right and reaches the top of I. The line joining that point on the lens to the top of I cuts the axis at R, so R is the principal focus (focal length = 4 squares). S is the midpoint between the lens and I, not the focus.',
      fig=fig)

# RM3 易：正立放大
mc(1, 'reverse',
   r'一塊透鏡形成一個正立及放大的像。以下哪一項正確？',
   r'A lens forms an upright and magnified image. Which of the following is correct?',
   ('凸透鏡；虛像', 'convex lens; virtual image'),
   [('凸透鏡；實像', 'convex lens; real image'), ('凹透鏡；虛像', 'concave lens; virtual image'), ('凹透鏡；實像', 'concave lens; real image')],
   r'凹透鏡只能形成正立、縮小的虛像，所以放大的像必定由凸透鏡形成。凸透鏡的實像是倒立的，正立的像便是虛像（物體在焦點與透鏡之間）。@0 錯：實像倒立；@1、@2 錯：凹透鏡的像必定縮小。',
   r'A concave lens can only form an upright, diminished virtual image, so a magnified image must be formed by a convex lens. A real image from a convex lens is inverted, so an upright image is virtual (object between the focus and the lens). @0: a real image is inverted; @1, @2: images formed by a concave lens are always diminished.')

# RM4 易：正立縮小
mc(1, 'reverse',
   r'透過一塊透鏡觀看一件物件，看到一個正立及縮小的像。下列哪一項正確？',
   r'An object is viewed through a lens and an upright, diminished image is seen. Which of the following is correct?',
   ('透鏡是凹透鏡，物件可在透鏡前任何位置', 'The lens is concave and the object can be anywhere in front of the lens.'),
   [('透鏡是凸透鏡，物件在焦點與透鏡之間', 'The lens is convex and the object is between the focus and the lens.'),
    ('透鏡是凸透鏡，物件在兩倍焦距以外', 'The lens is convex and the object is beyond twice the focal length.'),
    ('透鏡是凹透鏡，物件必須在焦點與透鏡之間', 'The lens is concave and the object must be between the focus and the lens.')],
   r'凸透鏡的正立像必定放大；凸透鏡的縮小像（物距大於兩倍焦距）是倒立的。凹透鏡無論物件放在哪裏都形成正立、縮小的虛像，所以選 @C。@2 錯在以為凹透鏡的物距有限制。',
   r'An upright image from a convex lens is always magnified; a diminished image from a convex lens (object beyond 2f) is inverted. A concave lens forms an upright, diminished virtual image wherever the object is, so @C is correct. @2 wrongly assumes the object distance for a concave lens is restricted.')

# RM5 易：倒立等大 → f
mc(1, 'reverse',
   r'一支蠟燭放在一塊透鏡前 30 cm 處，在透鏡另一方的屏幕上得到一個倒立、與蠟燭大小相同的清晰像。透鏡的種類及焦距是',
   r'A candle is placed 30 cm in front of a lens. A sharp, inverted image of the same size as the candle is formed on a screen on the other side of the lens. The type of lens and its focal length are',
   ('凸透鏡，15 cm', 'convex lens, 15 cm'),
   [('凸透鏡，30 cm', 'convex lens, 30 cm'), ('凸透鏡，60 cm', 'convex lens, 60 cm'), ('凹透鏡，15 cm', 'concave lens, 15 cm')],
   r'像能投射在屏幕上，是實像，所以是凸透鏡。像與物體等大時 $u=v=2f$，$f=\dfrac{30}{2}=15$ cm。@0 把物距當作焦距；@1 把物距當作 $\dfrac{f}{2}$；@2 錯：凹透鏡不能形成實像。',
   r'The image is caught on a screen, so it is real and the lens is convex. Same-size image means $u=v=2f$, so $f=\dfrac{30}{2}=15$ cm. @0 takes the object distance as $f$; @1 takes the object distance as $\dfrac{f}{2}$; @2: a concave lens cannot form a real image.')

# RM6 中：方格求 f（透鏡未畫）
xo, ho, u6, v6 = 1, 2, 6, 3
xl = xo + u6; xi = xl + v6; hi = -Fr(ho * v6, u6)
f6 = fl(u6, v6) * 2
CHK.append((f6, 4))
fig = scene(0, 12, -2, 3, arr(xo, ho, 'O') + arr(xi, float(hi), 'I'))
mc(2, 'reverse',
   r'圖中 O 是物體，I 是 O 經一塊透鏡所成的倒立像，透鏡沒有畫出。圖中每小格代表 2 cm。透鏡的焦距是多少？',
   r'In the figure, O is an object and I is the inverted image of O formed by a lens. The lens is not shown. Each small square represents 2 cm. What is the focal length of the lens?',
   '4 cm', ['2 cm', '6 cm', '12 cm'],
   r'連接 O、I 頂端的直線與主軸交點即光心：物距 6 格，像距 3 格。由 O 頂端畫平行光線到透鏡，折射後到 I 頂端，與主軸交於透鏡後 2 格處，$f=2\times2=4$ cm（或 $\dfrac{1}{f}=\dfrac{1}{12}+\dfrac{1}{6}$）。@0 沒有把格數換成 cm；@1 把像距當作焦距；@2 把物距當作焦距。',
   r'The line joining the tops of O and I meets the axis at the optical centre: object distance 6 squares, image distance 3 squares. A ray from the top of O parallel to the axis is refracted to the top of I and cuts the axis 2 squares behind the lens, so $f=2\times2=4$ cm (or $\dfrac{1}{f}=\dfrac{1}{12}+\dfrac{1}{6}$). @0 does not convert squares to cm; @1 takes the image distance as $f$; @2 takes the object distance as $f$.',
   fig=fig)

# RM7 中：正立放大虛像（方格），求 f
xo, ho, xi, hi = 6, 2, 2, 6
xl = cross0(xo, ho, xi, hi); u7 = xl - xo; v7 = -(xl - xi)
f7 = fl(u7, v7) * 2
CHK.append((xl, 8)); CHK.append((f7, 6))
fig = scene(0, 10, -1, 7, arr(xo, ho, 'O') + arr(xi, hi, 'I', True))
mc(2, 'reverse',
   r'圖中 O 是物體，虛線 I 是 O 經一塊透鏡所成的正立虛像，透鏡（在主軸上，沒有畫出）位於 O 的右方。圖中每小格代表 2 cm。透鏡的焦距是多少？',
   r'In the figure, O is an object and the dashed arrow I is the upright virtual image of O formed by a lens. The lens (on the principal axis, not shown) is to the right of O. Each small square represents 2 cm. What is the focal length of the lens?',
   '6 cm', ['3 cm', '4 cm', '12 cm'],
   r'延長 I、O 頂端的連線，與主軸交於 O 右方 2 格處，即光心，$u=4$ cm，像距 12 cm（虛像）。$\dfrac{1}{f}=\dfrac{1}{4}-\dfrac{1}{12}=\dfrac{1}{6}$，$f=6$ cm（凸透鏡）。@0 把虛像距離當作正數：$\dfrac{4\times12}{4+12}=3$ cm；@1 把物距當作焦距；@2 把像距當作焦距。',
   r'Extending the line through the tops of I and O, it meets the axis 2 squares to the right of O, which is the optical centre: $u=4$ cm and the image distance is 12 cm (virtual). $\dfrac{1}{f}=\dfrac{1}{4}-\dfrac{1}{12}=\dfrac{1}{6}$, $f=6$ cm (convex lens). @0 treats the virtual image distance as positive: $\dfrac{4\times12}{4+12}=3$ cm; @1 takes the object distance as $f$; @2 takes the image distance as $f$.',
   fig=fig)


def box_fig(lang, kind):
    zh = lang == 'zh'
    if kind == 'concave':
        b = box(7, 9, -3.5, 3.5, '盒' if zh else 'box')
        for s_ in (1, -1):
            b += ray([(0, 2 * s_), (7, 2 * s_)])
            b += ray([(9, 2.5 * s_), (15, 5.5 * s_)])
        return scene(0, 15, -6, 6, b)
    b = box(5, 7, -3.5, 3.5, '盒' if zh else 'box')
    for s_ in (1, -1):
        b += ray([(0, 2 * s_), (5, 2 * s_)])
        b += ray([(7, 5 / 3 * s_), (12, 0), (16, -4 / 3 * s_)])
    return scene(0, 16, -4, 4, b)


# RM9 中：盒子（凹）
CHK.append((cross0(9, 2.5, 15, 5.5), 4))
mc(2, 'reverse',
   r'兩條平行於主軸的光線射進一個盒子，離開盒子時如圖所示。盒內有一塊透鏡，位於盒子的中央。圖中每小格代表 1 cm。盒內透鏡的種類及焦距是',
   r'Two rays parallel to the principal axis enter a box and leave it as shown. The box contains a lens at its centre. Each small square represents 1 cm. The type of lens in the box and its focal length are',
   ('凹透鏡，4 cm', 'concave lens, 4 cm'),
   [('凹透鏡，5 cm', 'concave lens, 5 cm'), ('凸透鏡，4 cm', 'convex lens, 4 cm'), ('凸透鏡，5 cm', 'convex lens, 5 cm')],
   r'光線離開盒子後互相分開，透鏡是凹透鏡。把射出的光線向後延長，交主軸於盒子中央左方 4 格處，即主焦點，$f=4$ cm。@0 由盒子右邊緣量度，而非由透鏡（盒子中央）量度；@1、@2 錯：發散光束不是凸透鏡造成。',
   r'The emerging rays spread out, so the lens is concave. Extending the emerging rays backwards, they meet the axis 4 squares to the left of the centre of the box, which is the principal focus: $f=4$ cm. @0 measures from the right edge of the box instead of from the lens (the centre of the box); @1, @2: a diverging beam is not produced by a convex lens.',
   fig_zh=box_fig('zh', 'concave'), fig_en=box_fig('en', 'concave'))

# RM10 易：盒子（凸）
mc(1, 'reverse',
   r'兩條平行於主軸的光線射進一個盒子，離開盒子時如圖所示。盒內有一塊透鏡，位於盒子的中央。圖中每小格代表 1 cm。盒內透鏡的種類及焦距是',
   r'Two rays parallel to the principal axis enter a box and leave it as shown. The box contains a lens at its centre. Each small square represents 1 cm. The type of lens in the box and its focal length are',
   ('凸透鏡，6 cm', 'convex lens, 6 cm'),
   [('凸透鏡，5 cm', 'convex lens, 5 cm'), ('凹透鏡，6 cm', 'concave lens, 6 cm'), ('凹透鏡，5 cm', 'concave lens, 5 cm')],
   r'平行光線離開盒子後會聚於主軸上一點，透鏡是凸透鏡，該點是主焦點。它與盒子中央（透鏡）相距 6 格，$f=6$ cm。@0 由盒子右邊緣量度；@1、@2 錯：凹透鏡令平行光發散。',
   r'The parallel rays converge to a point on the axis after leaving the box, so the lens is convex and that point is the principal focus. It is 6 squares from the centre of the box (the lens): $f=6$ cm. @0 measures from the right edge of the box; @1, @2: a concave lens makes parallel rays diverge.',
   fig_zh=box_fig('zh', 'convex'), fig_en=box_fig('en', 'convex'))

# RM11 中：作圖規則判斷
mc(2, 'reverse',
   r'已知一件物體及它經一塊薄透鏡所成的像的位置，要用作圖找出透鏡及主焦點。以下哪些陳述正確？\par (1) 連接物體頂端與像頂端的直線經過透鏡的光心。\par (2) 由物體頂端平行於主軸射到透鏡的光線，折射後經過（或延長線經過）像的頂端及一個主焦點。\par (3) 若像是虛像，透鏡必定位於物體與像之間。',
   r'The positions of an object and its image formed by a thin lens are known. The lens and a principal focus are to be found by construction. Which of the following statements are correct?\par (1) The line joining the top of the object and the top of the image passes through the optical centre of the lens.\par (2) A ray from the top of the object parallel to the principal axis, after refraction at the lens, passes through (or its extension passes through) the top of the image and a principal focus.\par (3) If the image is virtual, the lens must lie between the object and the image.',
   st('12'), [st('1'), st('13'), st('123')],
   r'(1) 正確：經光心的光線不偏折。(2) 正確：平行主軸的光線折射後經過（凹透鏡則是延長線經過）主焦點，而所有由物體頂端發出的光線都經過（或延長線經過）像的頂端。(3) 錯誤：虛像與物體在透鏡的同一方，透鏡不在兩者之間；實像時透鏡才在物體與像之間。',
   r'(1) Correct: a ray through the optical centre is undeviated. (2) Correct: a ray parallel to the axis passes through a principal focus after refraction (for a concave lens its extension does), and all rays from the top of the object pass through (or appear to come from) the top of the image. (3) Incorrect: a virtual image is on the same side of the lens as the object, so the lens is not between them; the lens lies between object and image only for a real image.')

# RM12 中：倒立縮小實像，物像距離及大小求 f（取代位移法）
D12, m12 = 50, Fr(1, 4)
u12 = Fr(D12) / (1 + m12); v12 = m12 * u12; f12 = fl(u12, v12)
CHK.append((u12, 40)); CHK.append((v12, 10)); CHK.append((f12, 8)); CHK.append((fl(-u12, v12), Fr(40, 3)))
mc(2, 'reverse',
   r'一塊透鏡在屏幕上形成一件物體的倒立像，像的高度是物體的 $\dfrac{1}{4}$。物體與屏幕相距 50 cm。透鏡的焦距是多少？',
   r'A lens forms an inverted image of an object on a screen. The height of the image is $\dfrac{1}{4}$ of that of the object. The object and the screen are 50 cm apart. What is the focal length of the lens?',
   '8.0 cm', ['10 cm', '13.3 cm', '12.5 cm'],
   r'像在屏幕上，是實像，透鏡在物體與屏幕之間：$u+v=50$，$v=\dfrac{u}{4}$，得 $u=40$ cm、$v=10$ cm。$\dfrac{1}{f}=\dfrac{1}{40}+\dfrac{1}{10}$，$f=8.0$ cm。@0 是像距；@1 把實像距離取負號：$\dfrac{1}{10}-\dfrac{1}{40}=\dfrac{3}{40}$；@2 是 $\dfrac{50}{4}$，誤用了 $u=v=2f$ 的情況。',
   r'The image is on a screen, so it is real and the lens is between the object and the screen: $u+v=50$ and $v=\dfrac{u}{4}$ give $u=40$ cm and $v=10$ cm. $\dfrac{1}{f}=\dfrac{1}{40}+\dfrac{1}{10}$, $f=8.0$ cm. @0 is the image distance; @1 takes the real image distance as negative: $\dfrac{1}{10}-\dfrac{1}{40}=\dfrac{3}{40}$; @2 is $\dfrac{50}{4}$, wrongly using the case $u=v=2f$.')

# RM13 難：位移法求 f
D13, d13 = 100, 60
u13 = (D13 - d13) // 2; v13 = D13 - u13; f13 = fl(u13, v13)
CHK.append((f13, 16))
mc(3, 'reverse',
   r'一件物體與一塊屏幕固定，相距 100 cm。在兩者之間移動一塊凸透鏡，發現透鏡在兩個位置都能在屏幕上形成清晰的像，兩個位置相距 60 cm。透鏡的焦距是多少？',
   r'An object and a screen are fixed 100 cm apart. A convex lens is moved between them, and a sharp image is formed on the screen at two positions of the lens. The two positions are 60 cm apart. What is the focal length of the lens?',
   '%s cm' % nm(f13), ['25 cm', '20 cm', '30 cm'],
   r'兩個位置的 $u$ 與 $v$ 互換，所以 $u+v=100$、$v-u=60$，得 $u=%d$ cm、$v=%d$ cm。$f=\dfrac{uv}{u+v}=\dfrac{%d\times%d}{100}=%s$ cm。@0 是 $\dfrac{100}{4}$（只有一個成像位置時的焦距）；@1 把物距當作焦距；@2 是兩位置距離的一半。' % (u13, v13, u13, v13, nm(f13)),
   r'At the two positions $u$ and $v$ are interchanged, so $u+v=100$ and $v-u=60$, giving $u=%d$ cm and $v=%d$ cm. $f=\dfrac{uv}{u+v}=\dfrac{%d\times%d}{100}=%s$ cm. @0 is $\dfrac{100}{4}$ (the case with only one position); @1 takes the object distance as $f$; @2 is half the separation of the two positions.' % (u13, v13, u13, v13, nm(f13)))

# RM14 中：物屏距離及放大率求透鏡位置
D14, m14 = 90, 2
u14 = Fr(D14, 1 + m14); v14 = m14 * u14
CHK.append((u14, 30))
mc(2, 'reverse',
   r'一件物體與一塊屏幕相距 90 cm。在兩者之間放一塊凸透鏡，屏幕上出現一個清晰、放大兩倍的像。透鏡離物體多遠？',
   r'An object and a screen are 90 cm apart. A convex lens is placed between them and a sharp image magnified two times is formed on the screen. How far is the lens from the object?',
   '30 cm', ['60 cm', '45 cm', '20 cm'],
   r'$u+v=90$ 及 $m=\dfrac{v}{u}=2$，得 $u=30$ cm、$v=60$ cm。@0 是像距（放大像的像距較大）；@1 以為透鏡在中間；@2 是焦距 $\dfrac{30\times60}{90}=20$ cm。',
   r'$u+v=90$ and $m=\dfrac{v}{u}=2$ give $u=30$ cm and $v=60$ cm. @0 is the image distance (the image distance is the larger one for a magnified image); @1 assumes the lens is at the middle; @2 is the focal length $\dfrac{30\times60}{90}=20$ cm.')

# RM15 難：正立三倍虛像，像與物相距 24 cm
m15, d15 = 3, 24
u15 = Fr(d15, m15 - 1); v15 = -m15 * u15; f15 = fl(u15, v15)
CHK.append((f15, 18))
mc(3, 'reverse',
   r'一件物體放在一塊透鏡前，形成一個正立、放大 3 倍的像。像與物體在主軸上相距 24 cm。透鏡的焦距是多少？',
   r'An object is placed in front of a lens and an upright image magnified 3 times is formed. The image and the object are 24 cm apart along the principal axis. What is the focal length of the lens?',
   '%s cm' % nm(f15), ['9 cm', '12 cm', '36 cm'],
   r'正立放大的像是凸透鏡的虛像，與物體在同一方，所以 $|v|-u=24$ 及 $|v|=3u$，得 $u=%s$ cm、$v=-%s$ cm。$\dfrac{1}{f}=\dfrac{1}{%s}-\dfrac{1}{%s}$，$f=%s$ cm。@0 把 $v$ 當作正數：$\dfrac{12\times36}{12+36}=9$ cm；@1 是物距；@2 是像距。' % (nm(u15), nm(-v15), nm(u15), nm(-v15), nm(f15)),
   r'An upright magnified image is a virtual image from a convex lens, on the same side as the object, so $|v|-u=24$ and $|v|=3u$, giving $u=%s$ cm and $v=-%s$ cm. $\dfrac{1}{f}=\dfrac{1}{%s}-\dfrac{1}{%s}$, $f=%s$ cm. @0 takes $v$ as positive: $\dfrac{12\times36}{12+36}=9$ cm; @1 is the object distance; @2 is the image distance.' % (nm(u15), nm(-v15), nm(u15), nm(-v15), nm(f15)))

# RM17 易：像與物同一方
mc(1, 'reverse',
   r'在一幅光線圖中，透鏡所成的像與物體位於透鏡的同一方。以下哪一項必定正確？',
   r'In a ray diagram, the image formed by a lens is on the same side of the lens as the object. Which of the following must be correct?',
   ('像是正立的虛像。', 'The image is upright and virtual.'),
   [('像是實像。', 'The image is real.'), ('透鏡是凹透鏡。', 'The lens is concave.'), ('像比物體小。', 'The image is smaller than the object.')],
   r'光線離開透鏡後走到另一方，與物體同一方的像只由光線的延長線形成，是虛像；單一透鏡形成的虛像都是正立的。凸透鏡（物體在焦點內）和凹透鏡都可形成虛像，所以 @1、@2 不一定正確；凸透鏡的虛像是放大的。',
   r'Rays leave the lens on the other side, so an image on the same side as the object is formed only by extensions of rays and is virtual; a virtual image from a single lens is upright. Both a convex lens (object inside the focus) and a concave lens can form virtual images, so @1 and @2 are not necessarily true; a virtual image from a convex lens is magnified.')

# RM18 中：虛像，找右方主焦點
xl, xo, ho, xi, hi = 14, 10, 1, 2, 3
F18 = cross0(xi, hi, xl, ho)
CHK.append((F18, 20)); CHK.append((fl(xl - xo, -(xl - xi)), 6))
xs, L = PQRS([6, 16, 18, 20], 20)
fig = scene(0, 21, -2, 4, arr(xo, ho, 'O') + lens(xl, 3.6, 'convex', 'L') + arr(xi, hi, 'I', True) + pts4(xs))
mcfix(2, 'reverse',
   r'物體 O 經凸透鏡 L 形成虛像 I，如圖所示。主軸上哪一點是透鏡右方的主焦點？',
   r'A convex lens L forms a virtual image I of an object O as shown. Which point on the principal axis is the principal focus on the right of the lens?',
   LAB4, L,
   r'由 O 頂端畫平行於主軸的光線到透鏡，它折射後經過右方主焦點，而它的反向延長線必定經過虛像 I 的頂端。連接 I 頂端與透鏡上該點並延長，交主軸於 S。焦距 6 格。P 與透鏡相距 8 格，不是主焦點；Q、R 是把焦距誤當作物距或其他距離的結果。',
   r'Draw a ray from the top of O parallel to the axis to the lens. After refraction it passes through the principal focus on the right, and its backward extension must pass through the top of the virtual image I. Joining the top of I to that point on the lens and extending, the line meets the axis at S. The focal length is 6 squares. P is 8 squares from the lens and is not a focus; Q and R come from mistaking other distances for the focal length.',
   fig=fig)

# RM19 中：物距 12 cm，同方虛像 60 cm
f19 = fl(12, -60)
CHK.append((f19, 15)); CHK.append((fl(12, 60), 10))
mc(2, 'reverse',
   r'一件物體放在一塊透鏡前 12 cm 處，形成一個與物體在同一方、離透鏡 60 cm 的像。透鏡的種類及焦距是',
   r'An object is placed 12 cm in front of a lens. An image is formed 60 cm from the lens on the same side as the object. The type of lens and its focal length are',
   ('凸透鏡，15 cm', 'convex lens, 15 cm'),
   [('凸透鏡，10 cm', 'convex lens, 10 cm'), ('凹透鏡，15 cm', 'concave lens, 15 cm'), ('凹透鏡，10 cm', 'concave lens, 10 cm')],
   r'像與物體同方，是虛像，$v=-60$ cm。$\dfrac{1}{f}=\dfrac{1}{12}-\dfrac{1}{60}=\dfrac{1}{15}$，$f=+15$ cm，是凸透鏡（像比物體離透鏡遠，即放大）。@0 漏了負號：$\dfrac{1}{12}+\dfrac{1}{60}=\dfrac{1}{10}$；@1、@2 錯：凹透鏡的虛像比物體更接近透鏡。',
   r'The image is on the same side as the object, so it is virtual: $v=-60$ cm. $\dfrac{1}{f}=\dfrac{1}{12}-\dfrac{1}{60}=\dfrac{1}{15}$, $f=+15$ cm, a convex lens (the image is farther from the lens than the object, i.e. magnified). @0 misses the negative sign: $\dfrac{1}{12}+\dfrac{1}{60}=\dfrac{1}{10}$; @1, @2: the virtual image of a concave lens is closer to the lens than the object.')

# RM21 中：透過透鏡看字
mc(2, 'reverse',
   r'一名學生透過不同的透鏡觀看報紙上的字。以下哪些陳述正確？\par (1) 把凸透鏡放在接近報紙（距離小於焦距）的位置，看到的字是正立及放大的。\par (2) 透過凹透鏡看，無論透鏡離報紙多遠，看到的字都是正立及縮小的。\par (3) 把凸透鏡放在離報紙遠於焦距的位置，並在透鏡後方較遠處觀看，看到的字可能是倒立的。',
   r'A student looks at the words on a newspaper through different lenses. Which of the following statements are correct?\par (1) When a convex lens is held close to the newspaper (closer than its focal length), the words seen are upright and magnified.\par (2) When viewed through a concave lens, the words seen are upright and diminished whatever the distance of the lens from the newspaper.\par (3) When a convex lens is held farther than its focal length from the newspaper and viewed from a distance behind the lens, the words seen may be inverted.',
   st('123'), [st('12'), st('13'), st('23')],
   r'(1) 正確：物距小於 $f$ 時凸透鏡形成正立、放大的虛像（放大鏡）。(2) 正確：凹透鏡的像必定正立、縮小。(3) 正確：物距大於 $f$ 時凸透鏡形成倒立實像，在實像後方觀看便看到倒立的字。所以三項都正確。',
   r'(1) Correct: with the object inside $f$, a convex lens forms an upright, magnified virtual image (a magnifying glass). (2) Correct: a concave lens always gives an upright, diminished image. (3) Correct: with the object beyond $f$, a convex lens forms an inverted real image, and an eye behind that image sees inverted words. All three are correct.')


# RM22 難：點物、點像，主軸未畫，找光心
def rm22_fig():
    b = grid(0, 16, -2, 6) + r'\draw[line width=0.9pt,dash pattern=on 4pt off 2.5pt] (8,-2) -- (8,6);'
    b += dot(2, 5, 'O', 'above') + dot(14, -1, 'I', 'below')
    for i, y in enumerate([5, 4, 3, 2]):
        b += r'\fill (8,%g) circle (1.5pt);\node[right,inner sep=1pt,fill=white,xshift=3pt] at (8,%g) {%s};' % (y, y, LAB4[i])
    return T(b)


CHK.append((Fr(5) + (Fr(-1) - 5) * Fr(8 - 2, 14 - 2), 2))
mcfix(3, 'reverse',
      r'一點光源 O 經一塊凸透鏡形成實像 I。虛線顯示透鏡的位置，但主軸沒有畫出。P、Q、R、S 是虛線上的點。哪一點是透鏡的光心？',
      r'A point source O forms a real image I through a convex lens. The dashed line shows the position of the lens but the principal axis is not drawn. P, Q, R and S are points on the dashed line. Which point is the optical centre of the lens?',
      LAB4, 'D',
      r'由 O 射向光心的光線不偏折，並必定到達像點 I，所以直線 OI 與透鏡相交之處就是光心。OI 經過 S（O 在 S 上方 3 格、左方 6 格；I 在 S 下方 3 格、右方 6 格）。主軸是經過 S 並垂直於透鏡的直線。',
      r'The ray from O towards the optical centre is undeviated and must reach the image point I, so the line OI cuts the lens at the optical centre. OI passes through S (O is 3 squares above and 6 squares left of S; I is 3 squares below and 6 squares right of S). The principal axis is the line through S perpendicular to the lens.',
      fig=rm22_fig())

# RM23 中：m = 1.5 實像
u23 = 20; v23 = Fr(3, 2) * u23; f23 = fl(u23, v23)
CHK.append((f23, 12))
mc(2, 'reverse',
   r'一件物體放在一塊透鏡前 20 cm 處，在屏幕上形成一個放大 1.5 倍的像。透鏡的焦距是多少？',
   r'An object placed 20 cm in front of a lens forms an image magnified 1.5 times on a screen. What is the focal length of the lens?',
   '12 cm', ['60 cm', '30 cm', '50 cm'],
   r'像在屏幕上，是實像，$v=1.5\times20=30$ cm。$\dfrac{1}{f}=\dfrac{1}{20}+\dfrac{1}{30}$，$f=12$ cm。@0 誤把實像距離取負號：$\dfrac{1}{20}-\dfrac{1}{30}=\dfrac{1}{60}$；@1 是像距；@2 是 $u+v$。',
   r'The image is on a screen, so it is real: $v=1.5\times20=30$ cm. $\dfrac{1}{f}=\dfrac{1}{20}+\dfrac{1}{30}$, $f=12$ cm. @0 wrongly takes the real image distance as negative: $\dfrac{1}{20}-\dfrac{1}{30}=\dfrac{1}{60}$; @1 is the image distance; @2 is $u+v$.')

# RM24 中：由像的性質判斷透鏡
mc(2, 'reverse',
   r'一塊透鏡形成一件真實物體的像。以下哪些推論正確？\par (1) 若像能投射在屏幕上，透鏡必定是凸透鏡。\par (2) 若像是正立的，透鏡必定是凹透鏡。\par (3) 若像比物體大，透鏡必定是凸透鏡。',
   r'A lens forms an image of a real object. Which of the following deductions are correct?\par (1) If the image can be caught on a screen, the lens must be convex.\par (2) If the image is upright, the lens must be concave.\par (3) If the image is larger than the object, the lens must be convex.',
   st('13'), [st('1'), st('12'), st('123')],
   r'(1) 正確：只有凸透鏡能形成實像。(2) 錯誤：凸透鏡在物體位於焦點內時也形成正立虛像。(3) 正確：凹透鏡的像必定縮小，放大的像只能來自凸透鏡。',
   r'(1) Correct: only a convex lens forms a real image. (2) Incorrect: a convex lens also gives an upright virtual image when the object is inside the focus. (3) Correct: a concave lens always gives a diminished image, so a magnified image must come from a convex lens.')

# RM25 中：虛像（放大）找光心
xo, ho, xi, hi = 6, 3, 2, 6
CHK.append((cross0(xo, ho, xi, hi), 10))
xs, L = PQRS([8, 10, 11, 12], 10)
fig = scene(0, 13, -1, 7, arr(xo, ho, 'O') + arr(xi, hi, 'I', True) + pts4(xs))
mcfix(2, 'reverse',
      r'圖中 O 是物體，虛線 I 是 O 經一塊透鏡所成的虛像。透鏡沒有畫出。透鏡的光心位於主軸上哪一點？',
      r'In the figure, O is an object and the dashed arrow I is the virtual image of O formed by a lens. The lens is not shown. At which point on the principal axis is the optical centre of the lens?',
      LAB4, L,
      r'經光心的光線不偏折，它的反向延長線經過虛像頂端，所以 I 頂端、O 頂端與光心在同一直線上。把 I、O 頂端的連線向右延長，交主軸於 Q。虛像與物體在透鏡同一方，透鏡不在兩者之間。',
      r'The ray through the optical centre is undeviated and its backward extension passes through the top of the virtual image, so the tops of I and O and the optical centre lie on one straight line. Extending the line from the top of I through the top of O to the right, it meets the axis at Q. A virtual image is on the same side of the lens as the object, so the lens is not between them.',
      fig=fig)

# RM26 易：哪條線經光心
mc(1, 'reverse',
   r'已知物體及它經一塊透鏡所成的像。以下哪一條線必定經過透鏡的光心？',
   r'An object and its image formed by a lens are given. Which of the following lines must pass through the optical centre of the lens?',
   ('連接物體頂端與像頂端的直線', 'the straight line joining the top of the object and the top of the image'),
   [('連接物體底部與像頂端的直線', 'the straight line joining the foot of the object and the top of the image'),
    ('由物體頂端平行於主軸的直線', 'the straight line from the top of the object parallel to the principal axis'),
    ('連接物體頂端與主焦點的直線', 'the straight line joining the top of the object and a principal focus')],
   r'經光心的光線方向不變，由物體頂端射向光心的光線直接到達（或延長線經過）像頂端，所以連接兩個頂端的直線經過光心。@0 中物體底部與像頂端不是對應點；@1 是平行光線，經透鏡折射後才經過焦點；@2 的光線折射後平行於主軸。',
   r'A ray through the optical centre keeps its direction, so the ray from the top of the object to the optical centre goes straight to (or appears to come from) the top of the image. Hence the line joining the two tops passes through the optical centre. In @0 the foot of the object and the top of the image are not corresponding points; @1 is the parallel ray, which passes through the focus after refraction; @2 is the ray that emerges parallel to the axis.')

# RM28 中：物高 3 cm，倒立像 1.5 cm
u28 = 24; v28 = Fr(15, 30) * u28; f28 = fl(u28, v28)
CHK.append((f28, 8))
mc(2, 'reverse',
   r'一件高 3.0 cm 的物體放在一塊透鏡前 24 cm 處，在屏幕上形成一個高 1.5 cm 的倒立像。透鏡的焦距是多少？',
   r'An object 3.0 cm tall is placed 24 cm in front of a lens. An inverted image 1.5 cm tall is formed on a screen. What is the focal length of the lens?',
   '8 cm', ['12 cm', '24 cm', '36 cm'],
   r'$m=\dfrac{1.5}{3.0}=0.5$，$v=0.5\times24=12$ cm。$\dfrac{1}{f}=\dfrac{1}{24}+\dfrac{1}{12}=\dfrac{1}{8}$，$f=8$ cm。@0 是像距；@1 把 $v$ 取負號：$\dfrac{1}{12}-\dfrac{1}{24}=\dfrac{1}{24}$；@2 是 $u+v$。',
   r'$m=\dfrac{1.5}{3.0}=0.5$, so $v=0.5\times24=12$ cm. $\dfrac{1}{f}=\dfrac{1}{24}+\dfrac{1}{12}=\dfrac{1}{8}$, $f=8$ cm. @0 is the image distance; @1 takes $v$ as negative: $\dfrac{1}{12}-\dfrac{1}{24}=\dfrac{1}{24}$; @2 is $u+v$.')

# RM31 難：虛像 ×3 後移 4 cm 得實像 ×3
f31 = Fr(4) / (Fr(4, 3) - Fr(2, 3))
CHK.append((f31, 6))
CHK.append((fl(Fr(2, 3) * f31, -2 * f31), f31)); CHK.append((fl(Fr(4, 3) * f31, 4 * f31), f31))
mc(3, 'reverse',
   r'一塊凸透鏡形成一件物體的正立像，放大率為 3。把物體沿主軸移離透鏡 4.0 cm 後，透鏡形成一個倒立的實像，放大率亦為 3。透鏡的焦距是多少？',
   r'A convex lens forms an upright image of an object with magnification 3. The object is then moved 4.0 cm further away from the lens along the principal axis, and the lens forms an inverted real image, also with magnification 3. What is the focal length of the lens?',
   '6.0 cm', ['4.0 cm', '3.0 cm', '12 cm'],
   r'虛像：$v=-3u_1$，$\dfrac{1}{u_1}-\dfrac{1}{3u_1}=\dfrac{1}{f}$，$u_1=\dfrac{2f}{3}$。實像：$v=3u_2$，$\dfrac{1}{u_2}+\dfrac{1}{3u_2}=\dfrac{1}{f}$，$u_2=\dfrac{4f}{3}$。$u_2-u_1=\dfrac{2f}{3}=4.0$，$f=6.0$ cm。@0 把移動的距離當作焦距；@1 用了 $\dfrac{4f}{3}=4.0$；@2 用了 $\dfrac{f}{3}=4.0$。',
   r'Virtual image: $v=-3u_1$, $\dfrac{1}{u_1}-\dfrac{1}{3u_1}=\dfrac{1}{f}$, $u_1=\dfrac{2f}{3}$. Real image: $v=3u_2$, $\dfrac{1}{u_2}+\dfrac{1}{3u_2}=\dfrac{1}{f}$, $u_2=\dfrac{4f}{3}$. $u_2-u_1=\dfrac{2f}{3}=4.0$, $f=6.0$ cm. @0 takes the distance moved as $f$; @1 uses $\dfrac{4f}{3}=4.0$; @2 uses $\dfrac{f}{3}=4.0$.')

# RM33 易：虛像且放大 → 物體位置
mc(1, 'reverse',
   r'一塊透鏡形成一件物體的放大虛像。以下哪一項正確描述透鏡及物體的位置？',
   r'A lens forms a magnified virtual image of an object. Which of the following correctly describes the lens and the position of the object?',
   ('凸透鏡；物體在主焦點與透鏡之間', 'convex lens; object between the principal focus and the lens'),
   [('凸透鏡；物體在 $f$ 與 $2f$ 之間', 'convex lens; object between $f$ and $2f$'),
    ('凸透鏡；物體在 $2f$ 以外', 'convex lens; object beyond $2f$'),
    ('凹透鏡；物體在任何位置', 'concave lens; object at any position')],
   r'凹透鏡的虛像必定縮小，所以是凸透鏡。凸透鏡只有在物體位於主焦點與透鏡之間時才形成虛像（正立、放大）。@0 形成倒立、放大的實像；@1 形成倒立、縮小的實像；@2 的像是縮小的。',
   r'A virtual image from a concave lens is always diminished, so the lens is convex. A convex lens forms a virtual (upright, magnified) image only when the object is between the principal focus and the lens. @0 gives an inverted, magnified real image; @1 gives an inverted, diminished real image; @2 gives a diminished image.')


# RM34 易：圖中判斷透鏡及像
def rm34_fig():
    return scene(0, 12, -3, 4, arr(1, 3, 'O') + lens(7, 3.5, 'unk', 'L') + arr(10, -1.5, 'I'))


mc(1, 'reverse',
   r'圖中 L 是一塊透鏡的位置，I 是物體 O 經透鏡所成的像。以下哪一項正確？',
   r'In the figure, L marks the position of a lens and I is the image of object O formed by the lens. Which of the following is correct?',
   ('L 是凸透鏡，I 是實像', 'L is a convex lens and I is a real image.'),
   [('L 是凸透鏡，I 是虛像', 'L is a convex lens and I is a virtual image.'),
    ('L 是凹透鏡，I 是實像', 'L is a concave lens and I is a real image.'),
    ('L 是凹透鏡，I 是虛像', 'L is a concave lens and I is a virtual image.')],
   r'I 在透鏡的另一方而且倒立，由真正的光線會聚而成，是實像；只有凸透鏡能形成實像。@1、@2 錯：凹透鏡只形成正立虛像；@0 錯：虛像是正立的，並與物體在同一方。',
   r'I is on the other side of the lens and is inverted; it is formed where real rays meet, so it is a real image, and only a convex lens forms real images. @1, @2: a concave lens forms only upright virtual images; @0: a virtual image is upright and on the same side as the object.',
   fig=rm34_fig())

# RM35 中：透鏡已畫，方格每格 2.5 cm 求 f
xo, ho, xl, u35, v35 = 1, 3, 7, 6, 12
f35 = fl(u35, v35)
CHK.append((f35 * Fr(5, 2), 10))
fig = scene(0, 20, -7, 4, arr(xo, ho, 'O') + lens(xl, 3.6, 'convex', 'L') + arr(xl + v35, -ho * v35 // u35, 'I'))
mc(2, 'reverse',
   r'凸透鏡 L 形成物體 O 的實像 I，如圖所示。圖中每小格代表 2.5 cm。透鏡的焦距是多少？',
   r'A convex lens L forms a real image I of an object O as shown. Each small square represents 2.5 cm. What is the focal length of the lens?',
   '10 cm', ['4.0 cm', '15 cm', '30 cm'],
   r'由 O 頂端畫平行於主軸的光線，折射後經過 I 頂端，與主軸交於透鏡右方 4 格處，$f=4\times2.5=10$ cm（或 $\dfrac{1}{f}=\dfrac{1}{15}+\dfrac{1}{30}$）。@0 沒有把格數換成 cm；@1 是物距；@2 是像距。',
   r'A ray from the top of O parallel to the axis is refracted through the top of I and cuts the axis 4 squares to the right of the lens: $f=4\times2.5=10$ cm (or $\dfrac{1}{f}=\dfrac{1}{15}+\dfrac{1}{30}$). @0 does not convert squares to cm; @1 is the object distance; @2 is the image distance.',
   fig=fig)

# RM37 難：透鏡未畫，找主焦點
xo, ho, u37, v37 = 1, 4, 6, 3
xl = xo + u37; xi = xl + v37; hi = -Fr(ho * v37, u37); f37 = fl(u37, v37)
CHK.append((f37, 2))
xs, L = PQRS([6, 9, 11, 12], xl + 2)
fig = scene(0, 13, -3, 5, arr(xo, ho, 'O') + arr(xi, float(hi), 'I') + pts4(xs, 'above'))
mcfix(3, 'reverse',
      r'圖中 O 是物體，I 是 O 經一塊透鏡所成的像，透鏡沒有畫出。主軸上哪一點是透鏡的一個主焦點？',
      r'In the figure, O is an object and I is the image of O formed by a lens. The lens is not shown. Which point on the principal axis is a principal focus of the lens?',
      LAB4, L,
      r'先連接 O、I 頂端，與主軸交於光心（O 右方 6 格）。再由 O 頂端畫平行於主軸的光線到透鏡，折射後經過 I 頂端；這條光線與主軸交於光心右方 2 格，即 Q。另一主焦點在光心左方 2 格，不在選項中。',
      r'First join the tops of O and I; the line meets the axis at the optical centre (6 squares right of O). Then draw a ray from the top of O parallel to the axis to the lens; it is refracted through the top of I and cuts the axis 2 squares right of the optical centre, at Q. The other principal focus is 2 squares left of the optical centre, which is not an option.',
      fig=fig)

# RM38 難：哪項觀察不足以判斷
mc(3, 'reverse',
   r'一名學生想判斷一塊透鏡是凸透鏡還是凹透鏡。單憑以下哪一項觀察，\textbf{不能}判斷透鏡的種類？',
   r'A student wants to find out whether a lens is convex or concave. Which of the following observations alone is \textbf{NOT} enough to decide the type of lens?',
   ('像是正立的', 'The image is upright.'),
   [('像是實像', 'The image is real.'), ('像是正立及放大的', 'The image is upright and magnified.'), ('像是正立及縮小的', 'The image is upright and diminished.')],
   r'凸透鏡（物體在焦點內）及凹透鏡都能形成正立的像，只知道「正立」不能判斷。@0 實像只能由凸透鏡形成；@1 正立放大是凸透鏡的虛像；@2 正立縮小只能由凹透鏡形成。',
   r'Both a convex lens (object inside the focus) and a concave lens can form an upright image, so "upright" alone is not enough. @0: only a convex lens forms a real image; @1: an upright magnified image is a virtual image from a convex lens; @2: only a concave lens forms an upright diminished image.')

# RM39 中：u=30, v=45
f39 = fl(30, 45)
CHK.append((f39, 18))
mc(2, 'reverse',
   r'一支蠟燭放在一塊凸透鏡前 30 cm 處，把屏幕放在透鏡另一方 45 cm 處時得到清晰的像。透鏡的焦距是多少？',
   r'A candle is placed 30 cm in front of a convex lens. A sharp image is obtained when a screen is placed 45 cm on the other side of the lens. What is the focal length of the lens?',
   '18 cm', ['15 cm', '37.5 cm', '75 cm'],
   r'$\dfrac{1}{f}=\dfrac{1}{30}+\dfrac{1}{45}=\dfrac{5}{90}$，$f=18$ cm。@0 是 $45-30$；@1 是 $u$ 與 $v$ 的平均值；@2 是 $u+v$。',
   r'$\dfrac{1}{f}=\dfrac{1}{30}+\dfrac{1}{45}=\dfrac{5}{90}$, $f=18$ cm. @0 is $45-30$; @1 is the mean of $u$ and $v$; @2 is $u+v$.')


# RM40 中：軸上點光源，光線似由 T 發出
def rm40_fig():
    b = dot(7, 0, 'S', 'below') + lens(10, 3.4, 'unk', 'L')
    for s_ in (1, -1):
        b += ray([(7, 0), (10, 1.5 * s_)]) + ray([(10, 1.5 * s_), (16, 3.0 * s_)])
    return scene(0, 17, -4, 4, b)


CHK.append((cross0(10, 1.5, 16, 3.0), 4)); CHK.append((fl(3, -6) * 2, 12))
mc(2, 'reverse',
   r'點光源 S 位於一塊透鏡 L 的主軸上。由 S 發出的兩條光線穿過透鏡後如圖所示。圖中每小格代表 2 cm。透鏡的種類及焦距是',
   r'A point source S is on the principal axis of a lens L. Two rays from S pass through the lens as shown. Each small square represents 2 cm. The type of lens and its focal length are',
   ('凸透鏡，12 cm', 'convex lens, 12 cm'),
   [('凸透鏡，4.0 cm', 'convex lens, 4.0 cm'), ('凹透鏡，12 cm', 'concave lens, 12 cm'), ('凹透鏡，4.0 cm', 'concave lens, 4.0 cm')],
   r'把射出的光線向後延長，交主軸於 S 左方 3 格，即虛像在透鏡左方 6 格；光線的發散程度減少，所以是凸透鏡。$u=6$ cm、$v=-12$ cm：$\dfrac{1}{f}=\dfrac{1}{6}-\dfrac{1}{12}$，$f=12$ cm。@0 把 $v$ 當作正數：$\dfrac{6\times12}{18}=4.0$ cm；@1、@2 錯：凹透鏡令光線更發散，虛像會比 S 更接近透鏡。',
   r'Extending the emerging rays backwards, they meet the axis 3 squares left of S, so the virtual image is 6 squares left of the lens; the rays diverge less, so the lens is convex. $u=6$ cm, $v=-12$ cm: $\dfrac{1}{f}=\dfrac{1}{6}-\dfrac{1}{12}$, $f=12$ cm. @0 takes $v$ as positive: $\dfrac{6\times12}{18}=4.0$ cm; @1, @2: a concave lens makes the rays diverge more, so the virtual image would be closer to the lens than S.',
   fig=rm40_fig())

# RM41 難：已知透鏡、F 及實像，找物體位置
xl, f41, v41, hi41 = 10, 3, 6, -2
u41 = 1 / (Fr(1, f41) - Fr(1, v41)); xo41 = xl - u41
CHK.append((xo41, 4))
xs, L = PQRS([2, 4, 5, 6], 4)
fig = scene(0, 17, -3, 3, lens(xl, 2.6, 'convex', 'L') + pt(xl - f41, 'F', 'above') + pt(xl + f41, 'F', 'above') +
            arr(xl + v41, hi41, 'I') + pts4(xs))
mcfix(3, 'reverse',
      r'凸透鏡 L 的主焦點為 F。一件直立放在主軸上的物體經透鏡形成實像 I，如圖所示（物體沒有畫出）。物體的底部位於主軸上哪一點？',
      r'F are the principal foci of a convex lens L. An object standing upright on the principal axis forms a real image I through the lens as shown (the object is not drawn). At which point on the principal axis is the foot of the object?',
      LAB4, L,
      r'由 I 頂端向左畫平行於主軸的光線到透鏡，它來自一條經過左方 F 的光線，把這光線經左方 F 向後延長；再把 I 頂端與光心的連線向左延長。兩線相交於物體頂端，在主軸上方 2 格，正對 Q（透鏡左方 6 格）。驗算：$\dfrac{1}{u}=\dfrac{1}{3}-\dfrac{1}{6}$，$u=6$ 格。',
      r'Draw from the top of I a line parallel to the axis to the lens; this ray must have passed through the left-hand F, so extend it backwards through that F. Also extend the line from the top of I through the optical centre to the left. The two lines meet at the top of the object, 2 squares above the axis and directly above Q (6 squares left of the lens). Check: $\dfrac{1}{u}=\dfrac{1}{3}-\dfrac{1}{6}$, $u=6$ squares.',
      fig=fig)

# ======================================================================
# 逆向作圖及判斷透鏡：SQ（20）
# ======================================================================
# RQ1 易
xo, ho, u, v = 1, 2, 3, 6
xl = xo + u; xi = xl + v; hi = -ho * v // u; f = fl(u, v)
CHK.append((f, 2)); CHK.append((cross0(xo, ho, xi, hi), xl))
SQ(1, 'reverse',
   r'圖 1 中 O 是物體，I 是 O 經一塊透鏡所成的像。透鏡沒有畫出。圖中每小格代表 1 cm。',
   r'In Figure 1, O is an object and I is the image of O formed by a lens. The lens is not shown. Each small square represents 1 cm.',
   [P(1, 2, r'I 是實像還是虛像？解釋你的答案。', r'Is I a real image or a virtual image? Explain your answer.',
      r'實像，因為 I 倒立並在透鏡的另一方（由光線實際會聚而成）。 \quad 1',
      r'Real, because I is inverted and on the other side of the lens (formed where rays actually meet). \quad 1', '1'),
    P(2, 3, r'用作圖找出透鏡的光心，並寫出透鏡與 O 的距離。', r'Locate the optical centre of the lens by construction, and state the distance between the lens and O.',
      r'連接 O 頂端與 I 頂端，直線與主軸的交點是光心。 \quad 1M\\ 透鏡與 O 相距 3 cm。 \quad 1A',
      r'Join the top of O to the top of I; the line cuts the principal axis at the optical centre. \quad 1M\\ The lens is 3 cm from O. \quad 1A', '1M+1A'),
    P(2, 3, r'用作圖求透鏡的焦距。', r'Find the focal length of the lens by construction.',
      r'由 O 頂端畫平行於主軸的光線到透鏡，再連到 I 頂端，與主軸交於透鏡右方 2 格（主焦點）。 \quad 1M\\ $f=%s$ cm \quad 1A' % nm(f),
      r'Draw a ray from the top of O parallel to the axis to the lens, then join it to the top of I; it cuts the axis 2 squares right of the lens (principal focus). \quad 1M\\ $f=%s$ cm \quad 1A' % nm(f), '1M+1A'),
    P(1, 2, r'求像的放大率。', r'Find the magnification of the image.',
      r'$m=\dfrac{4}{2}=2$ \quad 1', r'$m=\dfrac{4}{2}=2$ \quad 1', '1')],
   fig=scene(0, 11, -5, 3, arr(xo, ho, 'O') + arr(xi, hi, 'I')), **F1)

# RQ2 易：虛像放大，每格 0.5 cm
xo, ho, xi, hi = 8, 2, 4, 4
xl = cross0(xo, ho, xi, hi); u = xl - xo; v = -(xl - xi); f = fl(u, v)
CHK.append((xl, 12)); CHK.append((f, 8)); CHK.append((cross0(xi, hi, xl, ho), 20))
SQ(1, 'reverse',
   r'圖 1 中 O 是物體，虛線 I 是 O 經一塊透鏡所成的像。透鏡（沒有畫出）在 O 的右方。圖中每小格代表 0.5 cm。',
   r'In Figure 1, O is an object and the dashed arrow I is the image of O formed by a lens. The lens (not shown) is to the right of O. Each small square represents 0.5 cm.',
   [P(1, 2, r'這透鏡是凸透鏡還是凹透鏡？解釋你的答案。', r'Is the lens convex or concave? Explain your answer.',
      r'凸透鏡，因為像是正立及放大的（凹透鏡的像必定縮小）。 \quad 1',
      r'Convex, because the image is upright and magnified (images formed by a concave lens are always diminished). \quad 1', '1'),
    P(2, 3, r'用作圖找出透鏡的位置，並求物距。', r'Locate the lens by construction and find the object distance.',
      r'把 I 頂端與 O 頂端的連線延長，交主軸於光心。 \quad 1M\\ 物距 $=4\times0.5=2.0$ cm \quad 1A',
      r'Extend the line joining the top of I and the top of O to meet the principal axis at the optical centre. \quad 1M\\ Object distance $=4\times0.5=2.0$ cm \quad 1A', '1M+1A'),
    P(2, 3, r'用作圖求透鏡的焦距。', r'Find the focal length of the lens by construction.',
      r'由 O 頂端畫平行於主軸的光線到透鏡；把 I 頂端與透鏡上該點的連線延長，交主軸於透鏡右方 8 格（主焦點）。 \quad 1M\\ $f=8\times0.5=4.0$ cm \quad 1A',
      r'Draw a ray from the top of O parallel to the axis to the lens; extend the line from the top of I through that point on the lens to meet the axis 8 squares right of the lens (principal focus). \quad 1M\\ $f=8\times0.5=4.0$ cm \quad 1A', '1M+1A')],
   fig=scene(0, 21, -1, 5, arr(xo, ho, 'O') + arr(xi, hi, 'I', True)), **F1)

# RQ3 中：遠處景物投射在紙上，判斷透鏡並預測（取代位移法）
f = 12; v1 = vimg(20, f); m1 = v1 / 20
CHK.append((v1, 30)); CHK.append((m1, Fr(3, 2)))
SQ(2, 'reverse',
   r'一名學生在室外把一塊透鏡放在白紙前，遠處一座山的清晰像落在紙上，此時透鏡與紙相距 12 cm。',
   r'Outdoors, a student holds a lens in front of a sheet of white paper. A sharp image of a distant hill is formed on the paper when the lens is 12 cm from the paper.',
   [P(1, 2, r'這透鏡是凸透鏡還是凹透鏡？解釋你的答案。', r'Is the lens convex or concave? Explain your answer.',
      r'凸透鏡，因為像能投射在紙上，是實像；只有凸透鏡能形成實像。 \quad 1',
      r'Convex, because the image can be caught on the paper, so it is real; only a convex lens forms real images. \quad 1', '1'),
    P(1, 2, r'寫出透鏡焦距的近似值，並解釋。', r'State the approximate focal length of the lens and explain.',
      r'約 12 cm：山很遠，射到透鏡的光線近乎平行，會聚於主焦點。 \quad 1',
      r'About 12 cm: the hill is far away, so the rays reaching the lens are nearly parallel and converge at the principal focus. \quad 1', '1'),
    P(3, 4, r'學生把一支蠟燭放在同一塊透鏡前 20 cm 處。求屏幕要放在透鏡另一方多遠才得到清晰的像，以及像的放大率。', r'The student places a candle 20 cm in front of the same lens. Find how far on the other side of the lens a screen must be placed to obtain a sharp image, and the magnification of the image.',
      r'$\dfrac{1}{v}=\dfrac{1}{12}-\dfrac{1}{20}$ \quad 1M\\ $v=30$ cm \quad 1A\\ $m=\dfrac{30}{20}=1.5$ \quad 1A',
      r'$\dfrac{1}{v}=\dfrac{1}{12}-\dfrac{1}{20}$ \quad 1M\\ $v=30$ cm \quad 1A\\ $m=\dfrac{30}{20}=1.5$ \quad 1A', '1M+2A'),
    P(1, 2, r'蠟燭應放在透鏡前多遠，屏幕上的像才會與蠟燭大小相同？', r'How far in front of the lens should the candle be placed so that the image on the screen is the same size as the candle?',
      r'$u=2f=24$ cm \quad 1', r'$u=2f=24$ cm \quad 1', '1')])

# RQ4 中：盒子（凹）光束
def rq4_fig(lang):
    zh = lang == 'zh'
    b = box(6, 8, -3, 3, '盒' if zh else 'box')
    for s_ in (1, -1):
        b += ray([(0, 1.5 * s_), (6, 1.5 * s_)]) + ray([(8, 2.0 * s_), (14, 5.0 * s_)])
    return scene(0, 14, -5, 5, b)


CHK.append((cross0(8, 2, 14, 5), 4))
SQ(2, 'reverse',
   r'兩條平行於主軸的光線射進一個盒子，離開盒子時如圖 1 所示。盒內有一塊薄透鏡，位於盒子的中央。圖中每小格代表 1 cm。',
   r'Two rays parallel to the principal axis enter a box and leave it as shown in Figure 1. The box contains a thin lens at its centre. Each small square represents 1 cm.',
   [P(1, 2, r'盒內是哪一種透鏡？解釋你的答案。', r'What type of lens is in the box? Explain your answer.',
      r'凹透鏡，因為平行光線離開盒子後互相分開（發散）。 \quad 1',
      r'Concave, because the parallel rays spread out (diverge) after leaving the box. \quad 1', '1'),
    P(2, 3, r'用作圖求透鏡的焦距。', r'Find the focal length of the lens by construction.',
      r'把射出的光線向後延長，交主軸於盒子中央左方 3 格（主焦點）。 \quad 1M\\ $f=3$ cm \quad 1A',
      r'Extend the emerging rays backwards; they meet the axis 3 squares left of the centre of the box (principal focus). \quad 1M\\ $f=3$ cm \quad 1A', '1M+1A'),
    P(2, 3, r'若把盒內透鏡換成焦距相同的凸透鏡，描述兩條光線離開盒子後的路徑。', r'If the lens in the box is replaced by a convex lens of the same focal length, describe the paths of the two rays after they leave the box.',
      r'兩條光線會聚，在盒子中央右方 3 cm 處（主焦點）相交， \quad 1\\ 之後再互相分開。 \quad 1',
      r'The two rays converge and cross at a point 3 cm right of the centre of the box (the principal focus), \quad 1\\ and then spread out again. \quad 1', '1+1')],
   fig_zh=rq4_fig('zh'), fig_en=rq4_fig('en'), **F1)

# RQ5 中：硬幣
u, m = 5, 3
f = fl(u, -m * u)
CHK.append((f, Fr(15, 2)))
SQ(2, 'reverse',
   r'一名學生把一塊透鏡放在一枚硬幣上方 5.0 cm 處，透過透鏡看到硬幣的像是正立的，並放大至硬幣的 3 倍。',
   r'A student holds a lens 5.0 cm above a coin. Looking through the lens, the image of the coin is upright and magnified 3 times.',
   [P(1, 2, r'這透鏡是凸透鏡還是凹透鏡？', r'Is the lens convex or concave?',
      r'凸透鏡 \quad 1', r'Convex \quad 1', '1'),
    P(1, 2, r'像是實像還是虛像？', r'Is the image real or virtual?', r'虛像 \quad 1', r'Virtual \quad 1', '1'),
    P(2, 3, r'求透鏡的焦距。', r'Find the focal length of the lens.',
      r'$v=-3\times5.0=-15$ cm；$\dfrac{1}{f}=\dfrac{1}{5.0}-\dfrac{1}{15}$ \quad 1M\\ $f=%s$ cm \quad 1A' % sf(f, 2),
      r'$v=-3\times5.0=-15$ cm; $\dfrac{1}{f}=\dfrac{1}{5.0}-\dfrac{1}{15}$ \quad 1M\\ $f=%s$ cm \quad 1A' % sf(f, 2), '1M+1A'),
    P(2, 3, r'學生把透鏡提高至離硬幣 20 cm 處，並在透鏡上方較遠處觀看。描述硬幣的像的性質。', r'The student raises the lens to 20 cm above the coin and looks from a distance above the lens. Describe the nature of the image of the coin.',
      r'物距大於 $2f$（15 cm）， \quad 1\\ 像是倒立、縮小的實像。 \quad 1',
      r'The object distance is greater than $2f$ (15 cm), \quad 1\\ so the image is real, inverted and diminished. \quad 1', '1+1')])


# RQ6 難：點物、點像、主軸未知
def rq6_fig():
    b = grid(0, 12, 0, 7) + r'\draw[line width=0.9pt,dash pattern=on 4pt off 2.5pt] (7,0) -- (7,7);'
    b += r'\node[above,inner sep=2pt] at (7,7) {L};'
    b += dot(1, 6, 'O', 'above') + dot(10, 1.5, 'I', 'below')
    return T(b)


CHK.append((Fr(6) + (Fr(3, 2) - 6) * Fr(7 - 1, 10 - 1), 3)); CHK.append((fl(6, 3), 2))
SQ(3, 'reverse',
   r'圖 1 中，點光源 O 經一塊凸透鏡形成實像 I。虛線 L 顯示透鏡的位置，但主軸沒有畫出。圖中每小格代表 1 cm。',
   r'In Figure 1, a point source O forms a real image I through a convex lens. The dashed line L shows the position of the lens, but the principal axis is not drawn. Each small square represents 1 cm.',
   [P(2, 3, r'描述如何找出透鏡的光心，並解釋。', r'Describe how to locate the optical centre of the lens, and explain.',
      r'連接 O 和 I，直線與 L 的交點就是光心。 \quad 1\\ 經光心的光線不偏折，所以由 O 經光心的光線會直接到達 I。 \quad 1',
      r'Join O and I; the point where the line cuts L is the optical centre. \quad 1\\ A ray through the optical centre is undeviated, so the ray from O through it goes straight to I. \quad 1', '1+1'),
    P(1, 2, r'描述如何畫出主軸。', r'Describe how to draw the principal axis.',
      r'經過光心畫一條垂直於 L 的直線。 \quad 1', r'Draw a line through the optical centre perpendicular to L. \quad 1', '1'),
    P(2, 3, r'求透鏡的焦距。', r'Find the focal length of the lens.',
      r'光心在 O 下方 3 格；O 離主軸 3 cm、物距 $u=6$ cm，I 在透鏡右方 $v=3$ cm。 \quad 1M\\ $\dfrac{1}{f}=\dfrac{1}{6}+\dfrac{1}{3}$，$f=2$ cm（或由 O 畫平行主軸的光線作圖）\quad 1A',
      r'The optical centre is 3 squares below O; O is 3 cm from the axis with $u=6$ cm, and I is $v=3$ cm right of the lens. \quad 1M\\ $\dfrac{1}{f}=\dfrac{1}{6}+\dfrac{1}{3}$, $f=2$ cm (or by drawing a ray from O parallel to the axis) \quad 1A', '1M+1A')],
   fig=rq6_fig(), **F1)

# RQ8 易：X、Y 兩塊透鏡
SQ(1, 'reverse',
   r'一名學生研究兩塊透鏡 X 和 Y。\par 透鏡 X：可以把窗外景物的清晰像投射在白紙上。\par 透鏡 Y：無論物件放在哪裏，透過 Y 看到的像都是正立及縮小的。',
   r'A student investigates two lenses X and Y.\par Lens X: it can form a sharp image of the scene outside a window on a sheet of white paper.\par Lens Y: wherever an object is placed, the image seen through Y is always upright and diminished.',
   [P(2, 2, r'X 和 Y 各是哪一種透鏡？', r'What type of lens is X and what type is Y?',
      r'X：凸透鏡 \quad 1\\ Y：凹透鏡 \quad 1', r'X: convex lens \quad 1\\ Y: concave lens \quad 1', '1+1'),
    P(2, 3, r'解釋為何 Y 不能把像投射在白紙上。', r'Explain why Y cannot form an image on the white paper.',
      r'凹透鏡令光線發散，折射後的光線不會真正相交， \quad 1\\ 只有它們的反向延長線相交，形成虛像，虛像不能投射在紙上。 \quad 1',
      r'A concave lens makes rays diverge, so the refracted rays never actually meet; \quad 1\\ only their backward extensions meet, forming a virtual image, which cannot be caught on paper. \quad 1', '1+1')])

# RQ9 易：u = v
xo, ho, xl = 1, 3, 5
CHK.append((fl(8, 8), 4)); CHK.append((vimg(6, 4), 12))
SQ(1, 'reverse',
   r'凸透鏡 L 形成物體 O 的像 I，如圖 1 所示。圖中每小格代表 2 cm。',
   r'A convex lens L forms an image I of an object O as shown in Figure 1. Each small square represents 2 cm.',
   [P(1, 2, r'比較物距與像距，以及物體與像的大小。', r'Compare the object distance with the image distance, and the size of the object with that of the image.',
      r'物距等於像距（8 cm），像與物體大小相同。 \quad 1', r'The object distance equals the image distance (8 cm), and the image is the same size as the object. \quad 1', '1'),
    P(2, 3, r'由此求透鏡的焦距。', r'Hence find the focal length of the lens.',
      r'$u=v=2f$ \quad 1M\\ $f=\dfrac{8}{2}=4$ cm \quad 1A', r'$u=v=2f$ \quad 1M\\ $f=\dfrac{8}{2}=4$ cm \quad 1A', '1M+1A'),
    P(3, 4, r'把 O 移至離透鏡 6.0 cm 處。用透鏡公式求新的像距及放大率。', r'O is moved to 6.0 cm from the lens. Use the lens formula to find the new image distance and the magnification.',
      r'$\dfrac{1}{v}=\dfrac{1}{4}-\dfrac{1}{6.0}$ \quad 1M\\ $v=12$ cm \quad 1A\\ $m=\dfrac{12}{6.0}=2$ \quad 1A',
      r'$\dfrac{1}{v}=\dfrac{1}{4}-\dfrac{1}{6.0}$ \quad 1M\\ $v=12$ cm \quad 1A\\ $m=\dfrac{12}{6.0}=2$ \quad 1A', '1M+2A')],
   fig=scene(0, 10, -4, 4, arr(xo, ho, 'O') + lens(xl, 3.6, 'convex', 'L', 'below') + arr(9, -3, 'I')), **F1)

# RQ10 難：虛像 ×2，移 6 cm 後實像 ×2
f = Fr(6)
CHK.append((fl(f / 2, -f), f)); CHK.append((fl(3 * f / 2, 3 * f), f))
SQ(3, 'reverse',
   r'一件物體放在一塊透鏡前，透鏡形成一個正立的像，放大率為 2。把物體沿主軸移離透鏡 6.0 cm 後，透鏡形成一個倒立的像，放大率亦為 2。',
   r'An object is placed in front of a lens, and the lens forms an upright image with magnification 2. The object is then moved 6.0 cm further away from the lens along the principal axis, and the lens forms an inverted image, also with magnification 2.',
   [P(1, 2, r'這透鏡是凸透鏡還是凹透鏡？', r'Is the lens convex or concave?',
      r'凸透鏡（像放大／可形成倒立實像） \quad 1', r'Convex (the image is magnified / an inverted real image is formed) \quad 1', '1'),
    P(2, 3, r'設透鏡的焦距為 $f$。證明在第一個位置，物距是 $\dfrac{f}{2}$。', r'Let $f$ be the focal length of the lens. Show that the object distance at the first position is $\dfrac{f}{2}$.',
      r'正立像是虛像，$v=-2u$ \quad 1M\\ $\dfrac{1}{u}-\dfrac{1}{2u}=\dfrac{1}{f}$，$\dfrac{1}{2u}=\dfrac{1}{f}$，$u=\dfrac{f}{2}$ \quad 1',
      r'The upright image is virtual, $v=-2u$ \quad 1M\\ $\dfrac{1}{u}-\dfrac{1}{2u}=\dfrac{1}{f}$, $\dfrac{1}{2u}=\dfrac{1}{f}$, $u=\dfrac{f}{2}$ \quad 1', '1M+1'),
    P(2, 3, r'求 $f$。', r'Find $f$.',
      r'實像：$v=2u$，$\dfrac{1}{u}+\dfrac{1}{2u}=\dfrac{1}{f}$，$u=\dfrac{3f}{2}$ \quad 1M\\ $\dfrac{3f}{2}-\dfrac{f}{2}=f=6.0$ cm \quad 1A',
      r'Real image: $v=2u$, $\dfrac{1}{u}+\dfrac{1}{2u}=\dfrac{1}{f}$, $u=\dfrac{3f}{2}$ \quad 1M\\ $\dfrac{3f}{2}-\dfrac{f}{2}=f=6.0$ cm \quad 1A', '1M+1A'),
    P(1, 2, r'求第二個位置的像距。', r'Find the image distance at the second position.',
      r'$u=9.0$ cm，$v=2\times9.0=18$ cm \quad 1', r'$u=9.0$ cm, $v=2\times9.0=18$ cm \quad 1', '1')])

# RQ11 中：物屏 125 cm，像放大 4 倍
D, m = 125, 4
u = Fr(D, 1 + m); v = m * u; f = fl(u, v)
CHK.append((u, 25)); CHK.append((f, 20))
SQ(2, 'reverse',
   r'一支蠟燭與一塊屏幕相距 125 cm。在兩者之間放一塊透鏡，屏幕上出現一個清晰、放大 4 倍的倒立像。',
   r'A candle and a screen are 125 cm apart. A lens is placed between them, and a sharp inverted image magnified 4 times is formed on the screen.',
   [P(2, 3, r'求物距及像距。', r'Find the object distance and the image distance.',
      r'$u+v=125$，$v=4u$ \quad 1M\\ $u=%s$ cm，$v=%s$ cm \quad 1A' % (nm(u), nm(v)),
      r'$u+v=125$, $v=4u$ \quad 1M\\ $u=%s$ cm, $v=%s$ cm \quad 1A' % (nm(u), nm(v)), '1M+1A'),
    P(2, 3, r'求透鏡的焦距。', r'Find the focal length of the lens.',
      r'$\dfrac{1}{f}=\dfrac{1}{25}+\dfrac{1}{100}$ \quad 1M\\ $f=%s$ cm \quad 1A' % nm(f),
      r'$\dfrac{1}{f}=\dfrac{1}{25}+\dfrac{1}{100}$ \quad 1M\\ $f=%s$ cm \quad 1A' % nm(f), '1M+1A'),
    P(1, 2, r'解釋為何這透鏡必定是凸透鏡。', r'Explain why the lens must be convex.',
      r'像能投射在屏幕上，是實像；只有凸透鏡能形成實像。 \quad 1',
      r'The image is caught on a screen, so it is real; only a convex lens forms real images. \quad 1', '1')])


# RQ12 易：兩個盒子
def rq12_fig(lang):
    zh = lang == 'zh'
    b = ''
    for k, y0 in ((0, 0), (1, -9.5)):
        b += r'\begin{scope}[yshift=%gcm]' % (y0 * 0.45)
        b += grid(0, 16, -4, 4) + axis(0, 16)
        b += dot(2, 0, 'S', 'below')
        b += box(6, 8, -3, 3, ('盒 A' if zh else 'box A') if k == 0 else ('盒 B' if zh else 'box B'))
        for s_ in (1, -1):
            b += ray([(2, 0), (6, 1.2 * s_)])
            if k == 0:
                b += ray([(8, 1.25 * s_), (13, 0)]) + ray([(13, 0), (15, -0.5 * s_)], arrow=False)
            else:
                b += ray([(8, 2.0 * s_), (12, 4.0 * s_)])
        b += r'\end{scope}'
    return T(b)


SQ(1, 'reverse',
   r'點光源 S 位於主軸上。由 S 發出的兩條光線分別穿過兩個盒子 A 和 B，結果如圖 1 所示。每個盒子的中央都有一塊薄透鏡。',
   r'A point source S is on the principal axis. Two rays from S pass through each of two boxes A and B, with the results shown in Figure 1. Each box has a thin lens at its centre.',
   [P(2, 3, r'盒 A 內是哪一種透鏡？解釋你的答案。', r'What type of lens is in box A? Explain your answer.',
      r'凸透鏡 \quad 1\\ 光線離開盒子後向主軸偏折並會聚於一點（形成實像）。 \quad 1',
      r'Convex \quad 1\\ The rays are bent towards the axis and converge to a point after leaving the box (a real image is formed). \quad 1', '1+1'),
    P(2, 3, r'盒 B 內是哪一種透鏡？解釋你的答案。', r'What type of lens is in box B? Explain your answer.',
      r'凹透鏡 \quad 1\\ 光線離開盒子後偏離主軸，比射進盒子前更發散。 \quad 1',
      r'Concave \quad 1\\ The rays are bent away from the axis and diverge more than before entering the box. \quad 1', '1+1')],
   fig_zh=rq12_fig('zh'), fig_en=rq12_fig('en'), **F1)

# RQ13 中：已知平行光線的折射，求像
xl, xo, ho, f = 8, 2, 2, 4
u = xl - xo; v = vimg(u, f); hi = -ho * v / u
CHK.append((v, 12)); CHK.append((hi, -4))
SQ(2, 'reverse',
   r'物體 O 放在凸透鏡 L 前。由 O 頂端發出、平行於主軸的光線經透鏡折射後的路徑如圖 1 所示。圖中每小格代表 1 cm。',
   r'An object O is placed in front of a convex lens L. The path of a ray from the top of O, parallel to the principal axis, after refraction by the lens is shown in Figure 1. Each small square represents 1 cm.',
   [P(1, 2, r'寫出透鏡的焦距。', r'State the focal length of the lens.',
      r'$f=4$ cm \quad 1', r'$f=4$ cm \quad 1', '1'),
    P(3, 4, r'用作圖或計算，求像的位置及高度。', r'By construction or calculation, find the position and the height of the image.',
      r'$\dfrac{1}{v}=\dfrac{1}{4}-\dfrac{1}{6}$ \quad 1M\\ $v=12$ cm（透鏡右方） \quad 1A\\ 像高 $=2\times\dfrac{12}{6}=4$ cm \quad 1A',
      r'$\dfrac{1}{v}=\dfrac{1}{4}-\dfrac{1}{6}$ \quad 1M\\ $v=12$ cm (right of the lens) \quad 1A\\ Image height $=2\times\dfrac{12}{6}=4$ cm \quad 1A', '1M+2A'),
    P(1, 2, r'寫出像的兩個性質。', r'State two properties of the image.',
      r'實像、倒立、放大（任何兩項） \quad 1', r'Real, inverted, magnified (any two) \quad 1', '1')],
   fig=scene(0, 15, -3, 3, arr(xo, ho, 'O') + lens(xl, 2.6, 'convex', 'L') + ray([(xo, ho), (xl, ho), (xl + f, 0), (14, -1)])), **F1)

# RQ15 中：評論「正立便是凹透鏡」
xo, ho, xi, hi = 8, 2, 2, 4
xl = cross0(xo, ho, xi, hi); u = xl - xo; v = -(xl - xi); f = fl(u, v)
CHK.append((xl, 14)); CHK.append((f * Fr(1, 2), 6))
SQ(2, 'reverse',
   r'圖 1 中 O 是物體，虛線 I 是 O 經一塊透鏡所成的像。透鏡（沒有畫出）在 O 的右方。圖中每小格代表 0.5 cm。',
   r'In Figure 1, O is an object and the dashed arrow I is the image of O formed by a lens. The lens (not shown) is to the right of O. Each small square represents 0.5 cm.',
   [P(2, 3, r'一名學生說：「像是正立的，所以透鏡必定是凹透鏡。」評論這說法。', r'A student says, "The image is upright, so the lens must be concave." Comment on this statement.',
      r'說法錯誤。 \quad 1\\ 像比物體大（凹透鏡的像必定縮小），所以是凸透鏡，物體在焦點以內。 \quad 1',
      r'The statement is wrong. \quad 1\\ The image is larger than the object (a concave lens always gives a diminished image), so the lens is convex with the object inside its focus. \quad 1', '1+1'),
    P(1, 2, r'用作圖求物距。', r'Find the object distance by construction.',
      r'延長 I、O 頂端的連線交主軸於光心，物距 $=6\times0.5=3.0$ cm \quad 1',
      r'Extend the line through the tops of I and O to the axis to find the optical centre; object distance $=6\times0.5=3.0$ cm \quad 1', '1'),
    P(2, 3, r'求透鏡的焦距。', r'Find the focal length of the lens.',
      r'$u=3.0$ cm，$v=-6.0$ cm；$\dfrac{1}{f}=\dfrac{1}{3.0}-\dfrac{1}{6.0}$ \quad 1M\\ $f=6.0$ cm \quad 1A',
      r'$u=3.0$ cm, $v=-6.0$ cm; $\dfrac{1}{f}=\dfrac{1}{3.0}-\dfrac{1}{6.0}$ \quad 1M\\ $f=6.0$ cm \quad 1A', '1M+1A')],
   fig=scene(0, 15, -1, 5, arr(xo, ho, 'O') + arr(xi, hi, 'I', True)), **F1)

# RQ16 易：米尺上的物體與屏幕
ho, hi, D = 2.0, 3.0, 100
u = Fr(D) / Fr(5, 2); v = Fr(3, 2) * u; f = fl(u, v)
CHK.append((u, 40)); CHK.append((v, 60)); CHK.append((f, 24))
SQ(1, 'reverse',
   r'一件高 2.0 cm 的物體放在米尺的 0 cm 刻度處，一塊屏幕放在 100 cm 刻度處。在兩者之間放一塊透鏡，屏幕上出現一個高 3.0 cm 的倒立清晰像。',
   r'An object 2.0 cm tall is placed at the 0 cm mark of a metre rule, and a screen is placed at the 100 cm mark. A lens is placed between them, and a sharp inverted image 3.0 cm tall is formed on the screen.',
   [P(1, 2, r'在光線圖中，已知物體及像，寫出找出透鏡光心的方法。', r'In a ray diagram with the object and the image given, state how to locate the optical centre of the lens.',
      r'連接物體頂端與像頂端，直線與主軸的交點是光心。 \quad 1',
      r'Join the top of the object to the top of the image; the line cuts the principal axis at the optical centre. \quad 1', '1'),
    P(2, 3, r'透鏡位於米尺上哪一刻度？', r'At which mark of the metre rule is the lens?',
      r'$m=\dfrac{v}{u}=\dfrac{3.0}{2.0}=1.5$，$u+v=100$ \quad 1M\\ $u=40$ cm，透鏡在 40 cm 刻度處 \quad 1A',
      r'$m=\dfrac{v}{u}=\dfrac{3.0}{2.0}=1.5$, $u+v=100$ \quad 1M\\ $u=40$ cm, so the lens is at the 40 cm mark \quad 1A', '1M+1A'),
    P(2, 3, r'求透鏡的焦距。', r'Find the focal length of the lens.',
      r'$\dfrac{1}{f}=\dfrac{1}{40}+\dfrac{1}{60}$ \quad 1M\\ $f=24$ cm \quad 1A', r'$\dfrac{1}{f}=\dfrac{1}{40}+\dfrac{1}{60}$ \quad 1M\\ $f=24$ cm \quad 1A', '1M+1A')])

# RQ17 中：數據表判斷透鏡
CHK.append((vimg(10, 15), -30)); CHK.append((vimg(45, 15), Fr(45, 2)))
TZ = tab([[r'\textbf{物距 / cm}', r'\textbf{像的性質}', r'\textbf{放大率}'],
          ['10', '正立、虛像', '3'], ['30', '倒立、實像', '1'], ['45', '倒立、實像', '?']], '|c|c|c|')
TE = tab([[r'\textbf{Object distance / cm}', r'\textbf{Nature of image}', r'\textbf{Magnification}'],
          ['10', 'upright, virtual', '3'], ['30', 'inverted, real', '1'], ['45', 'inverted, real', '?']], '|c|c|c|')
SQ(2, 'reverse',
   r'一名學生把一件物體放在透鏡 Z 前不同的位置，記錄像的性質，結果如下表。',
   r'A student places an object at different distances in front of a lens Z and records the nature of the image. The results are shown in the table.',
   [P(1, 2, r'Z 是凸透鏡還是凹透鏡？解釋你的答案。', r'Is Z a convex lens or a concave lens? Explain your answer.',
      r'凸透鏡，因為它能形成實像／放大的像。 \quad 1', r'Convex, because it can form a real image / a magnified image. \quad 1', '1'),
    P(2, 3, r'利用物距為 30 cm 的結果，求 Z 的焦距。', r'Using the result for an object distance of 30 cm, find the focal length of Z.',
      r'像與物等大時 $u=v=2f$ \quad 1M\\ $f=15$ cm \quad 1A', r'For a same-size image $u=v=2f$ \quad 1M\\ $f=15$ cm \quad 1A', '1M+1A'),
    P(2, 3, r'用透鏡公式驗證物距為 10 cm 時的放大率。', r'Use the lens formula to verify the magnification for an object distance of 10 cm.',
      r'$\dfrac{1}{v}=\dfrac{1}{15}-\dfrac{1}{10}$，$v=-30$ cm \quad 1M\\ $m=\dfrac{30}{10}=3$，與表中相符 \quad 1',
      r'$\dfrac{1}{v}=\dfrac{1}{15}-\dfrac{1}{10}$, $v=-30$ cm \quad 1M\\ $m=\dfrac{30}{10}=3$, agreeing with the table \quad 1', '1M+1'),
    P(1, 2, r'求物距為 45 cm 時的像距。', r'Find the image distance for an object distance of 45 cm.',
      r'$\dfrac{1}{v}=\dfrac{1}{15}-\dfrac{1}{45}$，$v=22.5$ cm \quad 1', r'$\dfrac{1}{v}=\dfrac{1}{15}-\dfrac{1}{45}$, $v=22.5$ cm \quad 1', '1')],
   fig_zh=TZ, fig_en=TE)

# RQ18 難：軸上點光源
CHK.append((cross0(8, 2, 14, 0), 14)); CHK.append((fl(6, 6), 3)); CHK.append((vimg(4, 3), 12)); CHK.append((vimg(2, 3), -6))
SQ(3, 'reverse',
   r'點光源 S 位於凸透鏡 L 的主軸上。由 S 發出的一條光線經透鏡後的路徑如圖 1 所示。圖中每小格代表 1 cm。',
   r'A point source S is on the principal axis of a convex lens L. The path of a ray from S through the lens is shown in Figure 1. Each small square represents 1 cm.',
   [P(2, 3, r'求透鏡的焦距。', r'Find the focal length of the lens.',
      r'光線交主軸於透鏡右方 6 cm，所以像距 $v=6$ cm，$u=6$ cm \quad 1M\\ $\dfrac{1}{f}=\dfrac{1}{6}+\dfrac{1}{6}$，$f=3$ cm \quad 1A',
      r'The ray crosses the axis 6 cm right of the lens, so the image distance $v=6$ cm with $u=6$ cm \quad 1M\\ $\dfrac{1}{f}=\dfrac{1}{6}+\dfrac{1}{6}$, $f=3$ cm \quad 1A', '1M+1A'),
    P(2, 3, r'把 S 移至離透鏡 4.0 cm 處。求新的像的位置。', r'S is moved to 4.0 cm from the lens. Find the new position of the image.',
      r'$\dfrac{1}{v}=\dfrac{1}{3}-\dfrac{1}{4.0}$ \quad 1M\\ $v=12$ cm，在透鏡右方 \quad 1A',
      r'$\dfrac{1}{v}=\dfrac{1}{3}-\dfrac{1}{4.0}$ \quad 1M\\ $v=12$ cm, on the right of the lens \quad 1A', '1M+1A'),
    P(2, 3, r'把 S 移至離透鏡 2.0 cm 處。描述由 S 發出的光線離開透鏡後的情況。', r'S is moved to 2.0 cm from the lens. Describe the rays from S after they leave the lens.',
      r'S 在焦點以內，光線離開透鏡後仍然發散（但較不發散），不會相交。 \quad 1\\ 光線看似由透鏡左方 6 cm 處的虛像發出（$\dfrac{1}{v}=\dfrac{1}{3}-\dfrac{1}{2.0}$，$v=-6$ cm）。 \quad 1',
      r'S is inside the focus, so the rays still diverge (less strongly) after the lens and never meet. \quad 1\\ They appear to come from a virtual image 6 cm left of the lens ($\dfrac{1}{v}=\dfrac{1}{3}-\dfrac{1}{2.0}$, $v=-6$ cm). \quad 1', '1+1')],
   fig=scene(0, 16, -3, 3, dot(2, 0, 'S', 'below') + lens(8, 2.6, 'convex', 'L') + ray([(2, 0), (8, 2)]) + ray([(8, 2), (14, 0), (16, -2 / 3)])), **F1)

# RQ19 中：每格 3 cm
xo, ho, u, v = 1, 4, 6, 3
xl = xo + u; xi = xl + v; hi = -ho * v // u; f = fl(u, v)
CHK.append((f * 3, 6))
SQ(2, 'reverse',
   r'圖 1 中 O 是物體，I 是 O 經一塊凸透鏡所成的像。透鏡沒有畫出。圖中每小格代表 3.0 cm。',
   r'In Figure 1, O is an object and I is the image of O formed by a convex lens. The lens is not shown. Each small square represents 3.0 cm.',
   [P(1, 2, r'用作圖求物距。', r'Find the object distance by construction.',
      r'連接 O、I 頂端，交主軸於光心；物距 $=6\times3.0=18$ cm \quad 1', r'Join the tops of O and I to find the optical centre on the axis; object distance $=6\times3.0=18$ cm \quad 1', '1'),
    P(2, 3, r'用作圖求透鏡的焦距。', r'Find the focal length of the lens by construction.',
      r'由 O 頂端畫平行於主軸的光線到透鏡，再連到 I 頂端，交主軸於透鏡右方 2 格。 \quad 1M\\ $f=2\times3.0=6.0$ cm \quad 1A',
      r'Draw a ray from the top of O parallel to the axis to the lens, then join it to the top of I; it cuts the axis 2 squares right of the lens. \quad 1M\\ $f=2\times3.0=6.0$ cm \quad 1A', '1M+1A'),
    P(1, 2, r'物體應放在離透鏡多遠，像才會與物體大小相同？', r'How far from the lens should the object be placed so that the image is the same size as the object?',
      r'$u=2f=12$ cm \quad 1', r'$u=2f=12$ cm \quad 1', '1'),
    P(2, 2, r'若把物體移至離透鏡 4.0 cm 處，寫出像的兩個性質。', r'If the object is moved to 4.0 cm from the lens, state two properties of the image.',
      r'正立、放大、虛像（任何兩項，各 1 分） \quad 1+1', r'Upright, magnified, virtual (any two, 1 mark each) \quad 1+1', '1+1')],
   fig=scene(0, 11, -3, 5, arr(xo, ho, 'O') + arr(xi, hi, 'I')), **F1)

# RQ20 中：同一透鏡兩個物距
f = fl(30, 60); v2 = vimg(15, f)
CHK.append((f, 20)); CHK.append((v2, -60))
SQ(2, 'reverse',
   r'一件物體放在一塊透鏡前 30 cm 處，在透鏡另一方 60 cm 處的屏幕上形成清晰的像。',
   r'An object is placed 30 cm in front of a lens, and a sharp image is formed on a screen 60 cm on the other side of the lens.',
   [P(2, 3, r'求透鏡的焦距。', r'Find the focal length of the lens.',
      r'$\dfrac{1}{f}=\dfrac{1}{30}+\dfrac{1}{60}$ \quad 1M\\ $f=20$ cm \quad 1A', r'$\dfrac{1}{f}=\dfrac{1}{30}+\dfrac{1}{60}$ \quad 1M\\ $f=20$ cm \quad 1A', '1M+1A'),
    P(2, 3, r'把物體移至離透鏡 15 cm 處。求新的像的位置。', r'The object is moved to 15 cm from the lens. Find the new position of the image.',
      r'$\dfrac{1}{v}=\dfrac{1}{20}-\dfrac{1}{15}=-\dfrac{1}{60}$ \quad 1M\\ $v=-60$ cm，即像在透鏡前方（與物體同一方）60 cm 處 \quad 1A',
      r'$\dfrac{1}{v}=\dfrac{1}{20}-\dfrac{1}{15}=-\dfrac{1}{60}$ \quad 1M\\ $v=-60$ cm, i.e. the image is 60 cm from the lens on the same side as the object \quad 1A', '1M+1A'),
    P(1, 2, r'解釋為何在 (b) 中不能用屏幕接收到像。', r'Explain why the image in (b) cannot be caught on a screen.',
      r'這是虛像，光線並沒有真正在像的位置相交。 \quad 1', r'It is a virtual image; the rays do not actually meet at the image position. \quad 1', '1')])

# RQ21 中：同一透鏡看建築物及看字
f = fl(4, -12)
CHK.append((f, 6))
SQ(2, 'reverse',
   r'一名學生伸直手臂拿着一塊透鏡觀看遠處的大廈，看到倒立、縮小的像。她再把同一塊透鏡放在書本上方 4.0 cm 處，看到正立、放大 3 倍的字。',
   r'A student holds a lens at arm’s length and looks at a distant building, and sees an inverted, diminished image. She then holds the same lens 4.0 cm above a book and sees the words upright and magnified 3 times.',
   [P(1, 2, r'這透鏡是哪一種透鏡？', r'What type of lens is it?', r'凸透鏡 \quad 1', r'Convex lens \quad 1', '1'),
    P(2, 3, r'解釋為何同一塊透鏡會形成這兩種不同的像。', r'Explain why the same lens forms these two different images.',
      r'大廈在兩倍焦距以外，形成倒立、縮小的實像。 \quad 1\\ 書本在焦點以內，形成正立、放大的虛像。 \quad 1',
      r'The building is beyond twice the focal length, so an inverted, diminished real image is formed. \quad 1\\ The book is inside the focus, so an upright, magnified virtual image is formed. \quad 1', '1+1'),
    P(2, 3, r'求透鏡的焦距。', r'Find the focal length of the lens.',
      r'$v=-3\times4.0=-12$ cm；$\dfrac{1}{f}=\dfrac{1}{4.0}-\dfrac{1}{12}$ \quad 1M\\ $f=6.0$ cm \quad 1A',
      r'$v=-3\times4.0=-12$ cm; $\dfrac{1}{f}=\dfrac{1}{4.0}-\dfrac{1}{12}$ \quad 1M\\ $f=6.0$ cm \quad 1A', '1M+1A')])

# RQ22 難：位移法，兩個像高
D, h1, h2 = 80, 9.0, 1.0
m1 = 3; u = Fr(D, 1 + m1); v = m1 * u; f = fl(u, v)
CHK.append((f, 15)); CHK.append((Fr(9) ** 0, 1))
SQ(3, 'reverse',
   r'一件物體與一塊屏幕固定，相距 80 cm。在兩者之間移動一塊凸透鏡，透鏡在兩個位置都在屏幕上形成清晰的像，兩個像的高度分別是 9.0 cm 和 1.0 cm。',
   r'An object and a screen are fixed 80 cm apart. A convex lens is moved between them, and a sharp image is formed on the screen at two positions of the lens. The heights of the two images are 9.0 cm and 1.0 cm.',
   [P(2, 3, r'解釋為何兩個像的放大率的乘積等於 1。', r'Explain why the product of the magnifications of the two images equals 1.',
      r'兩個位置的物距與像距互換。 \quad 1\\ $m_1=\dfrac{v}{u}$，$m_2=\dfrac{u}{v}$，所以 $m_1m_2=1$。 \quad 1',
      r'The object and image distances are interchanged at the two positions. \quad 1\\ $m_1=\dfrac{v}{u}$ and $m_2=\dfrac{u}{v}$, so $m_1m_2=1$. \quad 1', '1+1'),
    P(2, 3, r'求物體的高度。', r'Find the height of the object.',
      r'$\dfrac{9.0}{h}\times\dfrac{1.0}{h}=1$ \quad 1M\\ $h=3.0$ cm \quad 1A', r'$\dfrac{9.0}{h}\times\dfrac{1.0}{h}=1$ \quad 1M\\ $h=3.0$ cm \quad 1A', '1M+1A'),
    P(2, 3, r'求透鏡的焦距。', r'Find the focal length of the lens.',
      r'較大的像：$m=3$，$v=3u$，$u+v=80$，$u=20$ cm，$v=60$ cm \quad 1M\\ $\dfrac{1}{f}=\dfrac{1}{20}+\dfrac{1}{60}$，$f=15$ cm \quad 1A',
      r'Larger image: $m=3$, $v=3u$, $u+v=80$, so $u=20$ cm and $v=60$ cm \quad 1M\\ $\dfrac{1}{f}=\dfrac{1}{20}+\dfrac{1}{60}$, $f=15$ cm \quad 1A', '1M+1A')])

# ======================================================================
# 逆向作圖及判斷透鏡：S（13）
# ======================================================================
f = fl(5, -20); CHK.append((f, Fr(20, 3)))
S(1, 'reverse', 2, 3, r'一件物體放在凸透鏡前 5.0 cm 處，形成一個與物體在同一方、離透鏡 20 cm 的虛像。求透鏡的焦距。',
  r'An object is placed 5.0 cm in front of a convex lens, and a virtual image is formed 20 cm from the lens on the same side as the object. Find the focal length of the lens.',
  r'$\dfrac{1}{f}=\dfrac{1}{5.0}+\dfrac{1}{-20}$ \quad 1M\\ $f=%s$ cm \quad 1A' % sf(f), r'$\dfrac{1}{f}=\dfrac{1}{5.0}+\dfrac{1}{-20}$ \quad 1M\\ $f=%s$ cm \quad 1A' % sf(f))

xo, ho, u, v = 1, 1, 3, 6
CHK.append((fl(u, v) * 2, 4))
S(1, 'reverse', 2, 3, r'圖中 O 是物體，I 是 O 經一塊透鏡所成的像，透鏡沒有畫出。圖中每小格代表 2 cm。求透鏡與 O 的距離及透鏡的焦距。',
  r'In the figure, O is an object and I is the image of O formed by a lens. The lens is not shown. Each small square represents 2 cm. Find the distance between the lens and O, and the focal length of the lens.',
  r'連接 O、I 頂端交主軸於光心，透鏡與 O 相距 $3\times2=6$ cm \quad 1A\\ 平行光線折射後經 I 頂端，交主軸於透鏡右方 2 格，$f=4$ cm \quad 1A',
  r'Joining the tops of O and I gives the optical centre: the lens is $3\times2=6$ cm from O \quad 1A\\ The parallel ray is refracted through the top of I and cuts the axis 2 squares right of the lens: $f=4$ cm \quad 1A',
  fig=scene(0, 11, -3, 2, arr(xo, ho, 'O') + arr(xo + u + v, -2, 'I')))

CHK.append((fl(20, 20), 10))
S(1, 'reverse', 2, 3, r'一塊凸透鏡形成一件物體的倒立實像，像與物體大小相同。物體與像相距 40 cm。求透鏡的焦距。',
  r'A convex lens forms an inverted real image of an object. The image is the same size as the object, and the object and the image are 40 cm apart. Find the focal length of the lens.',
  r'$u=v=\dfrac{40}{2}=20$ cm $=2f$ \quad 1M\\ $f=10$ cm \quad 1A', r'$u=v=\dfrac{40}{2}=20$ cm $=2f$ \quad 1M\\ $f=10$ cm \quad 1A')

CHK.append((Fr(5, 2) * 14, 35))
S(1, 'reverse', 2, 3, r'一件高 2.0 cm 的物體放在一塊透鏡前 14 cm 處，屏幕上形成一個高 5.0 cm 的像。求像距。',
  r'An object 2.0 cm tall is placed 14 cm in front of a lens, and an image 5.0 cm tall is formed on a screen. Find the image distance.',
  r'$m=\dfrac{5.0}{2.0}=2.5$ \quad 1M\\ $v=2.5\times14=35$ cm \quad 1A', r'$m=\dfrac{5.0}{2.0}=2.5$ \quad 1M\\ $v=2.5\times14=35$ cm \quad 1A')

f = fl(18, 54); CHK.append((f, Fr(27, 2)))
S(2, 'reverse', 2, 3, r'一件物體放在一塊凸透鏡前 18 cm 處，屏幕上形成一個放大 3 倍的像。求透鏡的焦距。',
  r'An object is placed 18 cm in front of a convex lens, and an image magnified 3 times is formed on a screen. Find the focal length of the lens.',
  r'$v=3\times18=54$ cm；$\dfrac{1}{f}=\dfrac{1}{18}+\dfrac{1}{54}$ \quad 1M\\ $f=%s$ cm \quad 1A' % sf(f), r'$v=3\times18=54$ cm; $\dfrac{1}{f}=\dfrac{1}{18}+\dfrac{1}{54}$ \quad 1M\\ $f=%s$ cm \quad 1A' % sf(f))

u = Fr(64, 4); f = fl(u, 3 * u); CHK.append((u, 16)); CHK.append((f, 12))
S(2, 'reverse', 3, 4, r'一件物體與一塊屏幕相距 64 cm。在兩者之間放一塊凸透鏡，屏幕上形成一個放大 3 倍的清晰像。求透鏡與物體的距離及透鏡的焦距。',
  r'An object and a screen are 64 cm apart. A convex lens is placed between them, and a sharp image magnified 3 times is formed on the screen. Find the distance between the lens and the object, and the focal length of the lens.',
  r'$u+3u=64$ \quad 1M\\ $u=16$ cm \quad 1A\\ $\dfrac{1}{f}=\dfrac{1}{16}+\dfrac{1}{48}$，$f=12$ cm \quad 1A',
  r'$u+3u=64$ \quad 1M\\ $u=16$ cm \quad 1A\\ $\dfrac{1}{f}=\dfrac{1}{16}+\dfrac{1}{48}$, $f=12$ cm \quad 1A')

u = Fr(30, 2); f = fl(u, -3 * u); CHK.append((u, 15)); CHK.append((f, Fr(45, 2)))
S(2, 'reverse', 3, 4, r'一件物體直立在米尺的 50 cm 刻度處。一塊透鏡放在物體右方，形成一個正立、放大 3 倍的虛像，虛像位於 20 cm 刻度處。求透鏡位於哪一刻度，以及透鏡的焦距。',
  r'An object stands at the 50 cm mark of a metre rule. A lens placed to the right of the object forms an upright virtual image magnified 3 times at the 20 cm mark. Find the mark at which the lens is placed and the focal length of the lens.',
  r'$|v|-u=50-20=30$，$|v|=3u$ \quad 1M\\ $u=15$ cm，透鏡在 65 cm 刻度處 \quad 1A\\ $\dfrac{1}{f}=\dfrac{1}{15}-\dfrac{1}{45}$，$f=%s$ cm \quad 1A' % sf(f),
  r'$|v|-u=50-20=30$, $|v|=3u$ \quad 1M\\ $u=15$ cm, so the lens is at the 65 cm mark \quad 1A\\ $\dfrac{1}{f}=\dfrac{1}{15}-\dfrac{1}{45}$, $f=%s$ cm \quad 1A' % sf(f))

u = Fr(45) / Fr(5, 2); f = fl(u, 45); CHK.append((u, 18)); CHK.append((f, Fr(90, 7)))
S(2, 'reverse', 3, 4, r'一件高 1.6 cm 的物體放在一塊透鏡前，在透鏡另一方 45 cm 處的屏幕上形成一個高 4.0 cm 的清晰倒立像。求物距及透鏡的焦距。',
  r'An object 1.6 cm tall is placed in front of a lens. A sharp inverted image 4.0 cm tall is formed on a screen 45 cm on the other side of the lens. Find the object distance and the focal length of the lens.',
  r'$m=\dfrac{4.0}{1.6}=2.5$，$u=\dfrac{45}{2.5}$ \quad 1M\\ $u=18$ cm \quad 1A\\ $\dfrac{1}{f}=\dfrac{1}{18}+\dfrac{1}{45}$，$f=%s$ cm \quad 1A' % sf(f),
  r'$m=\dfrac{4.0}{1.6}=2.5$, $u=\dfrac{45}{2.5}$ \quad 1M\\ $u=18$ cm \quad 1A\\ $\dfrac{1}{f}=\dfrac{1}{18}+\dfrac{1}{45}$, $f=%s$ cm \quad 1A' % sf(f))

f = Fr(5) / (Fr(5, 4) - Fr(3, 4)); CHK.append((f, 10)); CHK.append((fl(Fr(3, 4) * f, -3 * f), f)); CHK.append((fl(Fr(5, 4) * f, 5 * f), f))
S(3, 'reverse', 3, 5, r'一塊凸透鏡形成一件物體的正立像，放大率為 4。把物體沿主軸移離透鏡 5.0 cm 後，透鏡形成一個倒立的實像，放大率亦為 4。求透鏡的焦距。',
  r'A convex lens forms an upright image of an object with magnification 4. After the object is moved 5.0 cm further from the lens along the principal axis, the lens forms an inverted real image, also with magnification 4. Find the focal length of the lens.',
  r'虛像：$\dfrac{1}{u_1}-\dfrac{1}{4u_1}=\dfrac{1}{f}$，$u_1=\dfrac{3f}{4}$ \quad 1M\\ 實像：$\dfrac{1}{u_2}+\dfrac{1}{4u_2}=\dfrac{1}{f}$，$u_2=\dfrac{5f}{4}$ \quad 1M\\ $\dfrac{f}{2}=5.0$，$f=10$ cm \quad 1A',
  r'Virtual image: $\dfrac{1}{u_1}-\dfrac{1}{4u_1}=\dfrac{1}{f}$, $u_1=\dfrac{3f}{4}$ \quad 1M\\ Real image: $\dfrac{1}{u_2}+\dfrac{1}{4u_2}=\dfrac{1}{f}$, $u_2=\dfrac{5f}{4}$ \quad 1M\\ $\dfrac{f}{2}=5.0$, $f=10$ cm \quad 1A')

CHK.append((cross0(0, 2, 18, -1), 12))
S(2, 'reverse', 2, 3, r'一條平行於主軸的光線在主軸上方 2.0 cm 處射到一塊凸透鏡，折射後經過透鏡另一方 18 cm 處、主軸下方 1.0 cm 的一點。求透鏡的焦距。',
  r'A ray parallel to the principal axis strikes a convex lens 2.0 cm above the axis. After refraction it passes through a point 18 cm beyond the lens and 1.0 cm below the axis. Find the focal length of the lens.',
  r'折射光線由透鏡上方 2.0 cm 降至下方 1.0 cm，共 3.0 cm 用了 18 cm；降 2.0 cm 需 $18\times\dfrac{2.0}{3.0}$ \quad 1M\\ $f=12$ cm \quad 1A',
  r'The refracted ray drops from 2.0 cm above to 1.0 cm below the axis, 3.0 cm in 18 cm; dropping 2.0 cm takes $18\times\dfrac{2.0}{3.0}$ \quad 1M\\ $f=12$ cm \quad 1A')

CHK.append((fl(15, 30), 10))
S(2, 'reverse', 2, 3, r'一個點光源位於凸透鏡前 15 cm、主軸上方 3.0 cm 處。它的實像位於主軸下方 6.0 cm 處。求透鏡的焦距。',
  r'A point source is 15 cm in front of a convex lens and 3.0 cm above the principal axis. Its real image is 6.0 cm below the principal axis. Find the focal length of the lens.',
  r'$m=\dfrac{6.0}{3.0}=2$，$v=30$ cm \quad 1M\\ $\dfrac{1}{f}=\dfrac{1}{15}+\dfrac{1}{30}$，$f=10$ cm \quad 1A',
  r'$m=\dfrac{6.0}{3.0}=2$, $v=30$ cm \quad 1M\\ $\dfrac{1}{f}=\dfrac{1}{15}+\dfrac{1}{30}$, $f=10$ cm \quad 1A')

u = Fr(30) / Fr(3, 2); f = fl(u, -Fr(5, 2) * u); CHK.append((u, 20)); CHK.append((f, Fr(100, 3)))
S(3, 'reverse', 3, 4, r'一塊透鏡形成一件物體的正立像，像放大 2.5 倍，並在主軸上與物體相距 30 cm。求透鏡的焦距。',
  r'A lens forms an upright image of an object, magnified 2.5 times. The image is 30 cm from the object along the principal axis. Find the focal length of the lens.',
  r'正立放大像是凸透鏡的虛像：$|v|=2.5u$，$|v|-u=30$ \quad 1M\\ $u=20$ cm，$v=-50$ cm \quad 1A\\ $\dfrac{1}{f}=\dfrac{1}{20}-\dfrac{1}{50}$，$f=%s$ cm \quad 1A' % sf(f),
  r'An upright magnified image is a virtual image from a convex lens: $|v|=2.5u$, $|v|-u=30$ \quad 1M\\ $u=20$ cm, $v=-50$ cm \quad 1A\\ $\dfrac{1}{f}=\dfrac{1}{20}-\dfrac{1}{50}$, $f=%s$ cm \quad 1A' % sf(f))

f = Fr(6) / (2 - Fr(3, 2)); CHK.append((f, 12)); CHK.append((fl(Fr(3, 2) * f, 3 * f), f))
S(3, 'reverse', 3, 4, r'一塊凸透鏡在屏幕上形成一件物體的實像，放大率為 2。把物體移離透鏡 6.0 cm 後，移動屏幕再次得到清晰的實像，放大率變為 1。求透鏡的焦距。',
  r'A convex lens forms a real image of an object on a screen with magnification 2. The object is moved 6.0 cm further from the lens, and the screen is moved to obtain a sharp real image again, now with magnification 1. Find the focal length of the lens.',
  r'$m=2$：$\dfrac{1}{u_1}+\dfrac{1}{2u_1}=\dfrac{1}{f}$，$u_1=1.5f$ \quad 1M\\ $m=1$：$u_2=2f$ \quad 1M\\ $0.5f=6.0$，$f=12$ cm \quad 1A',
  r'$m=2$: $\dfrac{1}{u_1}+\dfrac{1}{2u_1}=\dfrac{1}{f}$, $u_1=1.5f$ \quad 1M\\ $m=1$: $u_2=2f$ \quad 1M\\ $0.5f=6.0$, $f=12$ cm \quad 1A')

# ======================================================================
# 凹透鏡光線：MC（17）
# ======================================================================
# CM1 易：平行光線延長線經哪一點
xl, f = 10, 4
CHK.append((cross0(xl, 2, xl + 5, 2 + 5 * Fr(2, f)), xl - f))
xs, L = PQRS([4, 6, 8, 14], 6)
fig = scene(0, 16, -4, 5, lens(xl, 3.0, 'concave', 'L') + ray([(0, 2), (xl, 2)]) + ray([(xl, 2), (xl + 5, 2 + 5 * 2 / f)]) + pts4(xs))
mcfix(1, 'concave',
      r'一條平行於主軸的光線射向凹透鏡 L，折射後的路徑如圖所示。把折射光線向後延長，它會經過主軸上哪一點？',
      r'A ray parallel to the principal axis is incident on a concave lens L. Its path after refraction is shown. If the refracted ray is extended backwards, which point on the principal axis does it pass through?',
      LAB4, L,
      r'平行於主軸的光線經凹透鏡折射後偏離主軸，它的反向延長線經過入射光一方（左方）的主焦點。把折射光線向後延長，交主軸於 Q。S 在透鏡另一方，那是凸透鏡的情況。',
      r'A ray parallel to the axis is bent away from the axis by a concave lens, and its backward extension passes through the principal focus on the side of the incident light (the left). Extending the refracted ray backwards, it meets the axis at Q. S is on the other side of the lens, which would be the case for a convex lens.',
      fig=fig)

# CM2 易：凹透鏡像的性質
mc(1, 'concave',
   r'一件真實物體放在凹透鏡前。以下哪一項正確描述它的像？',
   r'A real object is placed in front of a concave lens. Which of the following correctly describes its image?',
   ('虛像、正立、縮小', 'virtual, upright, diminished'),
   [('實像、倒立、縮小', 'real, inverted, diminished'), ('虛像、正立、放大', 'virtual, upright, magnified'), ('虛像、倒立、縮小', 'virtual, inverted, diminished')],
   r'凹透鏡令光線發散，折射光線的延長線在物體一方相交，形成正立、縮小的虛像，無論物體在甚麼位置都是這樣。@0 是凸透鏡在物距大於 $2f$ 時的像；@1 是凸透鏡在物體位於焦點內時的像；單一透鏡的虛像不會倒立。',
   r'A concave lens makes rays diverge; the extensions of the refracted rays meet on the object side, forming an upright, diminished virtual image wherever the object is. @0 is the image of a convex lens with the object beyond $2f$; @1 is the image of a convex lens with the object inside the focus; a virtual image from a single lens is never inverted.')

# CM3 易：凹透鏡的陳述
mc(1, 'concave',
   r'以下哪些有關凹透鏡的陳述正確？\par (1) 凹透鏡中央比邊緣薄。\par (2) 凹透鏡可以把真實物體的像投射在屏幕上。\par (3) 凹透鏡令一束平行光發散。',
   r'Which of the following statements about a concave lens are correct?\par (1) A concave lens is thinner at the centre than at the edge.\par (2) A concave lens can form the image of a real object on a screen.\par (3) A concave lens makes a parallel beam of light diverge.',
   st('13'), [st('1'), st('12'), st('123')],
   r'(1) 正確：凹透鏡中央薄、邊緣厚。(3) 正確：凹透鏡又稱發散透鏡。(2) 錯誤：凹透鏡只形成虛像，虛像不能投射在屏幕上。',
   r'(1) Correct: a concave lens is thin at the centre and thick at the edge. (3) Correct: a concave lens is also called a diverging lens. (2) Incorrect: a concave lens forms only virtual images, which cannot be caught on a screen.')


# CM4 易：射向另一方焦點的光線
def cm4_fig():
    b = lens(8, 3, 'concave', 'L') + pt(4, 'F') + pt(12, 'F')
    b += ray([(1, 2.75), (8, 1)]) + ray([(8, 1), (12, 0)], dashed=True)
    return scene(0, 15, -4, 4, b)


mc(1, 'concave',
   r'F 是凹透鏡 L 的主焦點。一條光線射向透鏡另一方的主焦點，如圖所示（虛線表示光線原來的方向）。光線經透鏡折射後會怎樣前進？',
   r'F are the principal foci of a concave lens L. A ray is directed towards the principal focus on the other side of the lens as shown (the dashed line shows the original direction of the ray). How does the ray travel after refraction by the lens?',
   ('平行於主軸', 'parallel to the principal axis'),
   [('經過右方的 F', 'through the F on the right'), ('沿原來方向前進，不偏折', 'undeviated along its original direction'), ('向主軸偏折，與主軸相交', 'bent towards the axis, crossing it')],
   r'凹透鏡的特殊光線：射向另一方主焦點的光線，折射後平行於主軸射出（這是「平行光線延長線經 F」的逆向光路）。@0 是沒有透鏡時的路徑；@1 只適用於經光心的光線；@2 是會聚透鏡的效果。',
   r'A special ray for a concave lens: a ray directed towards the principal focus on the other side emerges parallel to the axis (the reverse of the parallel ray whose extension passes through F). @0 is the path without the lens; @1 applies only to a ray through the optical centre; @2 is the effect of a converging lens.',
   fig=cm4_fig())

# CM5 中：像的位置
mc(2, 'concave',
   r'一件物體放在一塊凹透鏡前（物距可以是任何值）。像必定位於',
   r'An object is placed in front of a concave lens (the object distance can be any value). The image must be',
   ('物體的同一方，在主焦點與透鏡之間。', 'on the same side as the object, between the principal focus and the lens.'),
   [('物體的同一方，在主焦點以外。', 'on the same side as the object, beyond the principal focus.'),
    ('透鏡的另一方，在主焦點與透鏡之間。', 'on the other side of the lens, between the principal focus and the lens.'),
    ('剛好在物體一方的主焦點上。', 'exactly at the principal focus on the object side.')],
   r'平行主軸的光線折射後，延長線經過物體一方的 F；經光心的光線不偏折。兩線的交點（像）必定在 F 與透鏡之間，物體愈遠，像愈接近 F，但不會到達或越過 F。像是虛像，與物體同一方，所以 @1 錯。',
   r'The ray parallel to the axis has its extension passing through F on the object side; the ray through the optical centre is undeviated. These lines always meet (the image) between F and the lens. The farther the object, the closer the image gets to F, but it never reaches or passes F. The image is virtual, on the same side as the object, so @1 is wrong.')

# CM6 中：物體移近凹透鏡
mc(2, 'concave',
   r'一件物體由遠處沿主軸慢慢移近一塊凹透鏡。在這過程中，像',
   r'An object is moved slowly along the principal axis from far away towards a concave lens. During this process, the image',
   ('移向透鏡，並變大。', 'moves towards the lens and becomes larger.'),
   [('移離透鏡，並變大。', 'moves away from the lens and becomes larger.'), ('移向透鏡，並變小。', 'moves towards the lens and becomes smaller.'), ('移離透鏡，並變小。', 'moves away from the lens and becomes smaller.')],
   r'物體在遠處時，像接近主焦點而且很小。物體移近時，像由 F 移向透鏡並逐漸變大，但仍比物體小（例如 $f=10$ cm：$u=40$ cm 時 $v=-8$ cm，$m=0.2$；$u=10$ cm 時 $v=-5$ cm，$m=0.5$）。',
   r'When the object is far away, the image is close to the principal focus and very small. As the object approaches, the image moves from F towards the lens and becomes larger, though still smaller than the object (e.g. $f=10$ cm: $u=40$ cm gives $v=-8$ cm, $m=0.2$; $u=10$ cm gives $v=-5$ cm, $m=0.5$).')
CHK.append((vimg(40, -10), -8)); CHK.append((vimg(10, -10), -5))

# CM7 中：透鏡公式
v = vimg(48, -24); CHK.append((v, -16)); CHK.append((1 / (Fr(1, 48) - Fr(1, 24)), -48)); CHK.append((vimg(48, 24), 48))
mc(2, 'concave',
   r'一件物體放在焦距為 24 cm 的凹透鏡前 48 cm 處。像的位置在哪裏？',
   r'An object is placed 48 cm in front of a concave lens of focal length 24 cm. Where is the image?',
   ('離透鏡 16 cm，與物體同一方', '16 cm from the lens, on the same side as the object'),
   [('離透鏡 48 cm，與物體同一方', '48 cm from the lens, on the same side as the object'),
    ('離透鏡 16 cm，在透鏡另一方', '16 cm from the lens, on the other side'),
    ('離透鏡 48 cm，在透鏡另一方', '48 cm from the lens, on the other side')],
   r'$f=-24$ cm：$\dfrac{1}{v}=-\dfrac{1}{24}-\dfrac{1}{48}=-\dfrac{1}{16}$，$v=-16$ cm，負號表示虛像，與物體同一方。@0 計成 $\dfrac{1}{48}-\dfrac{1}{24}$；@1 誤解負號的意思；@2 把 $f$ 當作 $+24$ cm（當成凸透鏡）。',
   r'$f=-24$ cm: $\dfrac{1}{v}=-\dfrac{1}{24}-\dfrac{1}{48}=-\dfrac{1}{16}$, $v=-16$ cm; the negative sign means a virtual image on the same side as the object. @0 calculates $\dfrac{1}{48}-\dfrac{1}{24}$; @1 misreads the negative sign; @2 takes $f$ as $+24$ cm (treating it as a convex lens).')

# CM8 中：像高
v = vimg(24, -12); m = -v / 24; CHK.append((v, -8)); CHK.append((6 * m, 2))
mc(2, 'concave',
   r'一件高 6.0 cm 的物體放在焦距為 12 cm 的凹透鏡前 24 cm 處。像的高度是多少？',
   r'An object 6.0 cm tall is placed 24 cm in front of a concave lens of focal length 12 cm. What is the height of the image?',
   '2.0 cm', ['6.0 cm', '18 cm', '4.0 cm'],
   r'$\dfrac{1}{v}=-\dfrac{1}{12}-\dfrac{1}{24}$，$v=-8$ cm；$m=\dfrac{8}{24}=\dfrac{1}{3}$，像高 $=2.0$ cm。@0 當成凸透鏡（$u=2f$，像與物等大）；@1 用了 $\dfrac{u}{v}$；@2 用了 $\dfrac{|v|}{f}$ 作放大率。',
   r'$\dfrac{1}{v}=-\dfrac{1}{12}-\dfrac{1}{24}$, $v=-8$ cm; $m=\dfrac{8}{24}=\dfrac{1}{3}$, so the image height is $2.0$ cm. @0 treats it as a convex lens ($u=2f$, same-size image); @1 uses $\dfrac{u}{v}$; @2 uses $\dfrac{|v|}{f}$ as the magnification.')

# CM9 中：凹透鏡逆向找光心
xo, ho, xl, f = 2, 4, 8, -6
v = vimg(xl - xo, f); xi = xl + v; hi = ho * (-v) / (xl - xo)
CHK.append((xi, 5)); CHK.append((hi, 2)); CHK.append((cross0(xo, ho, xi, hi), xl))
xs, L = PQRS([4, 6, 8, 10], 8)
fig = scene(0, 12, -1, 5, arr(xo, ho, 'O') + arr(float(xi), float(hi), 'I', True) + pts4(xs))
mcfix(2, 'concave',
      r'圖中 O 是物體，虛線 I 是 O 經一塊透鏡所成的像，透鏡沒有畫出。透鏡的光心位於主軸上哪一點？',
      r'In the figure, O is an object and the dashed arrow I is the image of O formed by a lens. The lens is not shown. At which point on the principal axis is the optical centre of the lens?',
      LAB4, L,
      r'I 正立而縮小，是凹透鏡的虛像。經光心的光線不偏折，它的延長線經過 I 頂端，所以 O 頂端、I 頂端與光心在同一直線上。把 O、I 頂端的連線向右延長，交主軸於 R。P 在 O 與 I 之間，但虛像與物體在透鏡同一方，透鏡不會在兩者之間。',
      r'I is upright and diminished, so it is a virtual image formed by a concave lens. The ray through the optical centre is undeviated and its extension passes through the top of I, so the tops of O and I and the optical centre are on one straight line. Extending the line from the top of O through the top of I to the right, it meets the axis at R. P is between O and I, but a virtual image is on the same side of the lens as the object, so the lens cannot be between them.',
      fig=fig)

# CM10 中：凹透鏡逆向求 f（每格 1.5 cm）
xo, ho, xi, hi = 6, 4, 8, 2
xl = cross0(xo, ho, xi, hi); f = fl(xl - xo, -(xl - xi))
CHK.append((xl, 10)); CHK.append((f * Fr(3, 2), -6))
fig = scene(0, 12, -1, 5, arr(xo, ho, 'O') + arr(xi, hi, 'I', True))
mc(2, 'concave',
   r'圖中 O 是物體，虛線 I 是 O 經一塊凹透鏡所成的像，透鏡在 I 的右方（沒有畫出）。圖中每小格代表 1.5 cm。透鏡的焦距是多少？',
   r'In the figure, O is an object and the dashed arrow I is the image of O formed by a concave lens. The lens is to the right of I (not shown). Each small square represents 1.5 cm. What is the focal length of the lens?',
   '6.0 cm', ['2.0 cm', '3.0 cm', '4.0 cm'],
   r'延長 O、I 頂端的連線，交主軸於 I 右方 2 格（光心）。$u=4\times1.5=6.0$ cm，$v=-3.0$ cm：$\dfrac{1}{f}=\dfrac{1}{6.0}-\dfrac{1}{3.0}=-\dfrac{1}{6.0}$，焦距 6.0 cm。（作圖：由 O 頂端的平行光線，折射後延長線經 I 頂端，交主軸於透鏡左方 4 格。）@0 把 $v$ 當作正數：$\dfrac{6.0\times3.0}{9.0}=2.0$ cm；@1 是像距；@2 沒有把格數換成 cm。',
   r'Extending the line through the tops of O and I, it meets the axis 2 squares right of I (optical centre). $u=4\times1.5=6.0$ cm, $v=-3.0$ cm: $\dfrac{1}{f}=\dfrac{1}{6.0}-\dfrac{1}{3.0}=-\dfrac{1}{6.0}$, focal length 6.0 cm. (By construction: the parallel ray from the top of O is refracted so that its extension passes through the top of I, meeting the axis 4 squares left of the lens.) @0 takes $v$ as positive: $\dfrac{6.0\times3.0}{9.0}=2.0$ cm; @1 is the image distance; @2 does not convert squares to cm.',
   fig=fig)

# CM11 難：光束寬度
w, f, d = 2.0, 10, 30
W = w * (f + d) / f; CHK.append((W, 8))
mc(3, 'concave',
   r'一束闊 2.0 cm 的平行光沿主軸方向射向一塊焦距為 10 cm 的凹透鏡。透鏡後方 30 cm 處有一塊與主軸垂直的屏幕。屏幕上光斑的闊度是多少？',
   r'A parallel beam of light 2.0 cm wide travels along the principal axis towards a concave lens of focal length 10 cm. A screen perpendicular to the axis is 30 cm behind the lens. What is the width of the patch of light on the screen?',
   '8.0 cm', ['6.0 cm', '2.7 cm', '4.0 cm'],
   r'折射光線看似由透鏡前 10 cm 的主焦點發出，由相似三角形：$\dfrac{w}{2.0}=\dfrac{10+30}{10}$，$w=8.0$ cm。@0 只用 $\dfrac{30}{10}$，忘了由 F 量起；@1 比例倒轉：$2.0\times\dfrac{40}{30}$；@2 是焦距相同的凸透鏡的結果：$2.0\times\dfrac{30-10}{10}$。',
   r'The refracted rays appear to come from the principal focus 10 cm in front of the lens. By similar triangles: $\dfrac{w}{2.0}=\dfrac{10+30}{10}$, $w=8.0$ cm. @0 uses only $\dfrac{30}{10}$, forgetting to measure from F; @1 inverts the ratio: $2.0\times\dfrac{40}{30}$; @2 is the result for a convex lens of the same focal length: $2.0\times\dfrac{30-10}{10}$.')

# CM12 中：u = 12，同方像 4 cm
f = fl(12, -4); CHK.append((f, -6))
mc(2, 'concave',
   r'一件物體放在一塊透鏡前 12 cm 處，形成一個與物體在同一方、離透鏡 4.0 cm 的像。透鏡的種類及焦距是',
   r'An object is placed 12 cm in front of a lens, and an image is formed 4.0 cm from the lens on the same side as the object. The type of lens and its focal length are',
   ('凹透鏡，6.0 cm', 'concave lens, 6.0 cm'),
   [('凹透鏡，3.0 cm', 'concave lens, 3.0 cm'), ('凸透鏡，6.0 cm', 'convex lens, 6.0 cm'), ('凹透鏡，8.0 cm', 'concave lens, 8.0 cm')],
   r'像與物同方，是虛像，$v=-4.0$ cm：$\dfrac{1}{f}=\dfrac{1}{12}-\dfrac{1}{4.0}=-\dfrac{1}{6.0}$，$f=-6.0$ cm，負號表示凹透鏡（虛像比物體近透鏡，是縮小的）。@0 漏了負號：$\dfrac{12\times4.0}{16}$；@1 忽略 $f$ 的負號；@2 是 $12-4.0$。',
   r'The image is on the same side as the object, so it is virtual: $v=-4.0$ cm. $\dfrac{1}{f}=\dfrac{1}{12}-\dfrac{1}{4.0}=-\dfrac{1}{6.0}$, $f=-6.0$ cm; the negative sign shows a concave lens (the virtual image is nearer the lens than the object, i.e. diminished). @0 misses the negative sign: $\dfrac{12\times4.0}{16}$; @1 ignores the negative sign of $f$; @2 is $12-4.0$.')

# CM13 難：正立、一半大小，像與物相距 10 cm
u = Fr(10) / (1 - Fr(1, 2)); v = -u / 2; f = fl(u, v); CHK.append((u, 20)); CHK.append((f, -20))
mc(3, 'concave',
   r'一塊透鏡形成一件物體的正立像，像的大小是物體的一半。像與物體在主軸上相距 10 cm。透鏡的種類及焦距是',
   r'A lens forms an upright image of an object. The image is half the size of the object, and the image and the object are 10 cm apart along the principal axis. The type of lens and its focal length are',
   ('凹透鏡，20 cm', 'concave lens, 20 cm'),
   [('凹透鏡，6.7 cm', 'concave lens, 6.7 cm'), ('凸透鏡，20 cm', 'convex lens, 20 cm'), ('凹透鏡，10 cm', 'concave lens, 10 cm')],
   r'正立縮小的像只能由凹透鏡形成，像在物體與透鏡之間：$u-|v|=10$，$|v|=\dfrac{u}{2}$，得 $u=20$ cm，$v=-10$ cm。$\dfrac{1}{f}=\dfrac{1}{20}-\dfrac{1}{10}=-\dfrac{1}{20}$，焦距 20 cm。@0 把 $v$ 當作正數：$\dfrac{20\times10}{30}$；@1 錯：凸透鏡的正立像是放大的；@2 把像距當作焦距。',
   r'An upright diminished image can only come from a concave lens, with the image between the object and the lens: $u-|v|=10$ and $|v|=\dfrac{u}{2}$ give $u=20$ cm and $v=-10$ cm. $\dfrac{1}{f}=\dfrac{1}{20}-\dfrac{1}{10}=-\dfrac{1}{20}$, focal length 20 cm. @0 takes $v$ as positive: $\dfrac{20\times10}{30}$; @1: an upright image from a convex lens is magnified; @2 takes the image distance as $f$.')

# CM14 中：判斷題
mc(2, 'concave',
   r'以下哪些有關凹透鏡所成的像的陳述正確？\par (1) 透過凹透鏡看遠處的樹，看到的像是正立及縮小的。\par (2) 把物體移近凹透鏡，像會移向主焦點。\par (3) 像與透鏡的距離總是比物體與透鏡的距離短。',
   r'Which of the following statements about images formed by a concave lens are correct?\par (1) A distant tree seen through a concave lens appears upright and diminished.\par (2) When an object is moved towards a concave lens, the image moves towards the principal focus.\par (3) The image is always closer to the lens than the object is.',
   st('13'), [st('1'), st('12'), st('23')],
   r'(1) 正確：凹透鏡的像必定正立、縮小。(2) 錯誤：物體在遠處時像才接近主焦點；物體移近透鏡時，像移離主焦點而移向透鏡。(3) 正確：$\dfrac{1}{|v|}=\dfrac{1}{u}+\dfrac{1}{|f|}>\dfrac{1}{u}$，所以 $|v|<u$。',
   r'(1) Correct: images formed by a concave lens are always upright and diminished. (2) Incorrect: the image is near the focus only when the object is far away; as the object moves towards the lens, the image moves away from the focus towards the lens. (3) Correct: $\dfrac{1}{|v|}=\dfrac{1}{u}+\dfrac{1}{|f|}>\dfrac{1}{u}$, so $|v|<u$.')


# CM15 難：軸上點光源，光線似由較近的 T 發出
def cm15_fig():
    b = dot(4, 0, 'S', 'below') + lens(10, 3.2, 'unk', 'L')
    for s_ in (1, -1):
        b += ray([(4, 0), (10, 1.5 * s_)]) + ray([(10, 1.5 * s_), (16, 4.5 * s_)])
    return scene(0, 17, -5, 5, b)


CHK.append((cross0(10, 1.5, 16, 4.5), 7)); CHK.append((fl(6, -3) * 2, -12))
mc(3, 'concave',
   r'點光源 S 位於一塊透鏡 L 的主軸上。由 S 發出的兩條光線穿過透鏡後如圖所示。圖中每小格代表 2 cm。透鏡的種類及焦距是',
   r'A point source S is on the principal axis of a lens L. Two rays from S pass through the lens as shown. Each small square represents 2 cm. The type of lens and its focal length are',
   ('凹透鏡，12 cm', 'concave lens, 12 cm'),
   [('凹透鏡，4.0 cm', 'concave lens, 4.0 cm'), ('凸透鏡，12 cm', 'convex lens, 12 cm'), ('凸透鏡，4.0 cm', 'convex lens, 4.0 cm')],
   r'把射出的光線向後延長，交主軸於透鏡左方 3 格，比 S 更接近透鏡，光線變得更發散，所以是凹透鏡。$u=12$ cm，$v=-6$ cm：$\dfrac{1}{f}=\dfrac{1}{12}-\dfrac{1}{6}=-\dfrac{1}{12}$，焦距 12 cm。@0 把 $v$ 當作正數：$\dfrac{12\times6}{18}=4.0$ cm；@1、@2 錯：凸透鏡會令光線較不發散。',
   r'Extending the emerging rays backwards, they meet the axis 3 squares left of the lens, closer to the lens than S, so the rays diverge more and the lens is concave. $u=12$ cm, $v=-6$ cm: $\dfrac{1}{f}=\dfrac{1}{12}-\dfrac{1}{6}=-\dfrac{1}{12}$, focal length 12 cm. @0 takes $v$ as positive: $\dfrac{12\times6}{18}=4.0$ cm; @1, @2: a convex lens would make the rays diverge less.',
   fig=cm15_fig())

# CM16 易：發散透鏡
mc(1, 'concave',
   r'凹透鏡又稱為「發散透鏡」，原因是',
   r'A concave lens is also called a "diverging lens" because',
   ('平行光線穿過它後會互相分開。', 'parallel rays spread out after passing through it.'),
   [('它形成的像總比物體大。', 'the image it forms is always larger than the object.'),
    ('經過光心的光線會向外偏折。', 'rays through its optical centre are bent outwards.'),
    ('它能把光線會聚到主焦點上。', 'it brings rays together at the principal focus.')],
   r'平行光線經凹透鏡折射後向外分開，看似由主焦點發出。@0 錯：凹透鏡的像縮小；@1 錯：經光心的光線不偏折；@2 是凸透鏡（會聚透鏡）的特性。',
   r'Parallel rays spread out after refraction by a concave lens, appearing to come from the principal focus. @0: the image of a concave lens is diminished; @1: a ray through the optical centre is undeviated; @2 describes a convex (converging) lens.')

# CM17 中：可能的像
mc(2, 'concave',
   r'一件高 4.0 cm 的物體放在一塊凹透鏡前。以下哪一項可能是它的像？',
   r'An object 4.0 cm tall is placed in front of a concave lens. Which of the following could be its image?',
   ('高 2.5 cm，正立', '2.5 cm tall, upright'),
   [('高 2.5 cm，倒立', '2.5 cm tall, inverted'), ('高 6.0 cm，正立', '6.0 cm tall, upright'), ('高 4.0 cm，正立', '4.0 cm tall, upright')],
   r'凹透鏡的像必定正立而且比物體小，只有 @C 符合。@0 倒立的像只能是凸透鏡的實像；@1 放大；@2 等大的像只會在凸透鏡 $u=2f$ 時出現，而且是倒立的。',
   r'The image of a concave lens is always upright and smaller than the object; only @C fits. @0: an inverted image can only be a real image from a convex lens; @1 is magnified; @2: a same-size image occurs only for a convex lens with $u=2f$, and it is inverted.')

# ======================================================================
# 凹透鏡光線：SQ（10）
# ======================================================================
# CQ1 易
xl, f = 8, 3
CHK.append((cross0(xl, 2, 14, 2 + 6 * Fr(2, f)), xl - f))
SQ(1, 'concave',
   r'圖 1 顯示一條平行於主軸的光線經凹透鏡 L 折射後的路徑。圖中每小格代表 2 cm。',
   r'Figure 1 shows the path of a ray parallel to the principal axis after refraction by a concave lens L. Each small square represents 2 cm.',
   [P(1, 2, r'把折射光線向後延長。延長線會經過甚麼點？', r'The refracted ray is extended backwards. Which point does the extension pass through?',
      r'透鏡左方（入射光一方）的主焦點 \quad 1', r'The principal focus on the left of the lens (the side of the incident light) \quad 1', '1'),
    P(1, 2, r'求透鏡的焦距。', r'Find the focal length of the lens.',
      r'延長線交主軸於透鏡左方 3 格，$f=3\times2=6$ cm \quad 1', r'The extension meets the axis 3 squares left of the lens: $f=3\times2=6$ cm \quad 1', '1'),
    P(2, 2, r'寫出凹透鏡所成的像的三個性質。', r'State three properties of the image formed by a concave lens.',
      r'正立、縮小、虛像（三項全對 2 分，兩項對 1 分） \quad 2', r'Upright, diminished, virtual (all three: 2 marks; two: 1 mark) \quad 2', '2')],
   fig=scene(0, 14, -4, 6, lens(xl, 3, 'concave', 'L') + ray([(0, 2), (xl, 2)]) + ray([(xl, 2), (14, 6)])), **F1)

# CQ2 易：以兩條光線作圖
xl, f, xo, ho = 10, 4, 6, 3
v = vimg(xl - xo, -f); hi = ho * (-v) / (xl - xo); CHK.append((v, -2)); CHK.append((hi, Fr(3, 2)))
SQ(1, 'concave',
   r'物體 O 放在凹透鏡 L 前，F 是透鏡的主焦點，如圖 1 所示。圖中每小格代表 1 cm。',
   r'An object O is placed in front of a concave lens L. F are the principal foci of the lens, as shown in Figure 1. Each small square represents 1 cm.',
   [P(2, 3, r'寫出由 O 頂端發出、可用來找出像的兩條光線，以及它們經透鏡後的路徑。', r'Describe two rays from the top of O that can be used to locate the image, and their paths after the lens.',
      r'平行於主軸的光線：折射後偏離主軸，延長線經過左方的 F。 \quad 1\\ 射向光心的光線：穿過透鏡後方向不變。 \quad 1',
      r'A ray parallel to the axis: after refraction it bends away from the axis, and its extension passes through the F on the left. \quad 1\\ A ray towards the optical centre: it passes through undeviated. \quad 1', '1+1'),
    P(2, 3, r'用作圖求像與透鏡的距離及像的高度。', r'By construction, find the distance of the image from the lens and the height of the image.',
      r'像在透鏡左方 2 cm \quad 1A\\ 像高 1.5 cm \quad 1A', r'The image is 2 cm left of the lens \quad 1A\\ Image height $=1.5$ cm \quad 1A', '2A'),
    P(1, 2, r'寫出像的性質。', r'State the nature of the image.', r'正立、縮小、虛像 \quad 1', r'Upright, diminished, virtual \quad 1', '1')],
   fig=scene(0, 15, -4, 4, lens(xl, 3.2, 'concave', 'L') + pt(xl - f, 'F').replace('[below,', '[below left,') + pt(xl + f, 'F') + arr(xo, ho, 'O')), **F1)

# CQ3 中：逆向（凹）
xo, ho, xi, hi = 2, 3, 6, 1
xl = cross0(xo, ho, xi, hi); f = fl(xl - xo, -(xl - xi)); CHK.append((xl, 8)); CHK.append((f, -3)); CHK.append((cross0(xi, hi, xl, ho), 5))
SQ(2, 'concave',
   r'圖 1 中 O 是物體，虛線 I 是 O 經一塊透鏡所成的像。透鏡（沒有畫出）在 I 的右方。圖中每小格代表 1 cm。',
   r'In Figure 1, O is an object and the dashed arrow I is the image of O formed by a lens. The lens (not shown) is to the right of I. Each small square represents 1 cm.',
   [P(1, 2, r'這透鏡是哪一種透鏡？解釋你的答案。', r'What type of lens is it? Explain your answer.',
      r'凹透鏡，因為像正立而且縮小。 \quad 1', r'Concave, because the image is upright and diminished. \quad 1', '1'),
    P(2, 3, r'用作圖找出透鏡的位置，並求物距。', r'Locate the lens by construction and find the object distance.',
      r'延長 O、I 頂端的連線，交主軸於光心。 \quad 1M\\ 物距 $=6$ cm \quad 1A', r'Extend the line through the tops of O and I to meet the axis at the optical centre. \quad 1M\\ Object distance $=6$ cm \quad 1A', '1M+1A'),
    P(2, 3, r'用作圖求透鏡的焦距。', r'Find the focal length of the lens by construction.',
      r'由 O 頂端畫平行於主軸的光線到透鏡；連接透鏡上該點與 I 頂端並延長，交主軸於透鏡左方 3 格（主焦點）。 \quad 1M\\ 焦距 $=3$ cm \quad 1A',
      r'Draw a ray from the top of O parallel to the axis to the lens; join that point on the lens to the top of I and extend it to meet the axis 3 squares left of the lens (principal focus). \quad 1M\\ Focal length $=3$ cm \quad 1A', '1M+1A'),
    P(1, 2, r'若把 O 移到很遠處，像會移向哪裏？', r'If O is moved very far away, where does the image move to?',
      r'像移向透鏡左方的主焦點（離透鏡 3 cm），並變得很小。 \quad 1', r'The image moves towards the principal focus on the left (3 cm from the lens) and becomes very small. \quad 1', '1')],
   fig=scene(0, 11, -1, 4, arr(xo, ho, 'O') + arr(xi, hi, 'I', True)), **F1)

# CQ4 中：光束闊度數據
w0, fq = 2.0, 12
ds = [6, 12, 24]; ws = [w0 * (fq + d) / fq for d in ds]
CHK.append((Fr(ws[0]).limit_denominator(10), 3)); CHK.append((Fr(ws[1]).limit_denominator(10), 4)); CHK.append((Fr(ws[2]).limit_denominator(10), 6))
CHK.append((Fr(w0 * (fq + 36) / fq).limit_denominator(10), 8)); CHK.append((Fr(w0 * (24 - fq) / fq).limit_denominator(10), 2))
SQ(2, 'concave',
   r'一束闊 2.0 cm 的平行光沿主軸射向一塊凹透鏡。一名學生量度屏幕放在透鏡後方不同距離 $d$ 時屏幕上光斑的闊度 $w$，結果如下表。',
   r'A parallel beam of light 2.0 cm wide travels along the principal axis towards a concave lens. A student measures the width $w$ of the patch of light on a screen placed at different distances $d$ behind the lens. The results are shown in the table.',
   [P(1, 2, r'解釋為何光斑比光束闊。', r'Explain why the patch of light is wider than the beam.',
      r'凹透鏡令平行光發散，光線離開透鏡後互相分開。 \quad 1', r'The concave lens makes the parallel light diverge, so the rays spread out after the lens. \quad 1', '1'),
    P(2, 3, r'利用表中數據求透鏡的焦距。', r'Use the data in the table to find the focal length of the lens.',
      r'光線看似由透鏡前方的主焦點發出：$\dfrac{w}{2.0}=\dfrac{f+d}{f}$ \quad 1M\\ $d=12$ cm 時 $w=4.0$ cm：$2=\dfrac{f+12}{f}$，$f=12$ cm \quad 1A',
      r'The rays appear to come from the principal focus in front of the lens: $\dfrac{w}{2.0}=\dfrac{f+d}{f}$ \quad 1M\\ At $d=12$ cm, $w=4.0$ cm: $2=\dfrac{f+12}{f}$, $f=12$ cm \quad 1A', '1M+1A'),
    P(1, 2, r'預測 $d=36$ cm 時光斑的闊度。', r'Predict the width of the patch when $d=36$ cm.',
      r'$w=2.0\times\dfrac{12+36}{12}=8.0$ cm \quad 1', r'$w=2.0\times\dfrac{12+36}{12}=8.0$ cm \quad 1', '1'),
    P(2, 3, r'若把凹透鏡換成焦距同為 12 cm 的凸透鏡，求 $d=24$ cm 時光斑的闊度。', r'If the concave lens is replaced by a convex lens also of focal length 12 cm, find the width of the patch when $d=24$ cm.',
      r'光線會聚於透鏡後 12 cm 的主焦點，之後再分開。 \quad 1M\\ $w=2.0\times\dfrac{24-12}{12}=2.0$ cm \quad 1A',
      r'The rays converge to the principal focus 12 cm behind the lens and then spread out. \quad 1M\\ $w=2.0\times\dfrac{24-12}{12}=2.0$ cm \quad 1A', '1M+1A')],
   fig_zh=tab([[r'$d$ / cm', '6', '12', '24'], [r'$w$ / cm', '3.0', '4.0', '6.0']], '|c|c|c|c|'),
   fig_en=tab([[r'$d$ / cm', '6', '12', '24'], [r'$w$ / cm', '3.0', '4.0', '6.0']], '|c|c|c|c|'))

# CQ5 中：玩具路牌
v = vimg(30, -10); CHK.append((v, Fr(-15, 2))); CHK.append((8 * (-v) / 30, 2))
SQ(2, 'concave',
   r'一名學生透過一塊透鏡觀看遠處的交通標誌，看到一個正立而縮小的像。她說：「這透鏡是凸透鏡。」',
   r'A student looks at a distant traffic sign through a lens and sees an upright, diminished image. She says, "This lens is a convex lens."',
   [P(2, 3, r'評論她的說法。', r'Comment on her statement.',
      r'說法錯誤。 \quad 1\\ 凸透鏡的正立像必定放大（而遠物經凸透鏡成倒立像）；正立縮小的像只由凹透鏡形成。 \quad 1',
      r'Her statement is wrong. \quad 1\\ An upright image from a convex lens is always magnified (and a distant object gives an inverted image); an upright diminished image is formed only by a concave lens. \quad 1', '1+1'),
    P(2, 3, r'她把一個高 8.0 cm 的玩具路牌放在一塊焦距為 10 cm 的凹透鏡前 30 cm 處。求像距。', r'She places a toy road sign 8.0 cm tall 30 cm in front of a concave lens of focal length 10 cm. Find the image distance.',
      r'$\dfrac{1}{v}=-\dfrac{1}{10}-\dfrac{1}{30}$ \quad 1M\\ $v=-7.5$ cm（虛像，與物同方） \quad 1A',
      r'$\dfrac{1}{v}=-\dfrac{1}{10}-\dfrac{1}{30}$ \quad 1M\\ $v=-7.5$ cm (virtual, on the object side) \quad 1A', '1M+1A'),
    P(1, 2, r'求像的高度。', r'Find the height of the image.',
      r'$8.0\times\dfrac{7.5}{30}=2.0$ cm \quad 1', r'$8.0\times\dfrac{7.5}{30}=2.0$ cm \quad 1', '1')])

# CQ6 中：凹透鏡 f = 20，u = 30
v = vimg(30, -20); CHK.append((v, -12)); CHK.append((4 * (-v) / 30, Fr(8, 5)))
SQ(2, 'concave',
   r'一件高 4.0 cm 的物體放在焦距為 20 cm 的凹透鏡前 30 cm 處。',
   r'An object 4.0 cm tall is placed 30 cm in front of a concave lens of focal length 20 cm.',
   [P(2, 3, r'求像距。', r'Find the image distance.',
      r'$\dfrac{1}{v}=-\dfrac{1}{20}-\dfrac{1}{30}$ \quad 1M\\ $v=-12$ cm \quad 1A', r'$\dfrac{1}{v}=-\dfrac{1}{20}-\dfrac{1}{30}$ \quad 1M\\ $v=-12$ cm \quad 1A', '1M+1A'),
    P(2, 3, r'求像的高度。', r'Find the height of the image.',
      r'$m=\dfrac{12}{30}=0.4$ \quad 1M\\ 像高 $=0.4\times4.0=1.6$ cm \quad 1A', r'$m=\dfrac{12}{30}=0.4$ \quad 1M\\ Image height $=0.4\times4.0=1.6$ cm \quad 1A', '1M+1A'),
    P(1, 2, r'解釋為何不能用屏幕接收這個像。', r'Explain why this image cannot be caught on a screen.',
      r'這是虛像，由折射光線的延長線相交而成，光線並沒有真正到達像的位置。 \quad 1',
      r'It is a virtual image formed by the extensions of the refracted rays; the rays do not actually reach the image position. \quad 1', '1')])


# CQ7 難：盒子（凹）光束
def cq7_fig(lang):
    zh = lang == 'zh'
    b = box(6, 8, -3, 3, '盒' if zh else 'box')
    for s_ in (1, -1):
        b += ray([(0, 2 * s_), (6, 2 * s_)]) + ray([(8, 2.4 * s_), (13, 4.4 * s_)])
    return scene(0, 13, -5, 5, b)


CHK.append((cross0(8, Fr(12, 5), 13, Fr(22, 5)), 2))
SQ(3, 'concave',
   r'兩條平行於主軸的光線射進一個盒子，離開盒子時如圖 1 所示。盒子中央有一塊薄透鏡。圖中每小格代表 1 cm。',
   r'Two rays parallel to the principal axis enter a box and leave it as shown in Figure 1. There is a thin lens at the centre of the box. Each small square represents 1 cm.',
   [P(1, 2, r'盒內是哪一種透鏡？', r'What type of lens is in the box?', r'凹透鏡 \quad 1', r'Concave lens \quad 1', '1'),
    P(2, 3, r'用作圖求透鏡的焦距。', r'Find the focal length of the lens by construction.',
      r'把射出的光線向後延長，交主軸於盒子中央左方 5 格。 \quad 1M\\ $f=5$ cm \quad 1A', r'Extend the emerging rays backwards; they meet the axis 5 squares left of the centre of the box. \quad 1M\\ $f=5$ cm \quad 1A', '1M+1A'),
    P(1, 2, r'若改用兩條在主軸上、下方各 1 cm 的平行光線，射出光線的延長線會交於哪裏？', r'If two parallel rays 1 cm above and 1 cm below the axis are used instead, where will the extensions of the emerging rays meet?',
      r'同一點，即盒子中央左方 5 cm 的主焦點（焦距不變）。 \quad 1', r'At the same point, the principal focus 5 cm left of the centre of the box (the focal length is unchanged). \quad 1', '1'),
    P(2, 3, r'一名學生說：「把屏幕移近盒子，屏幕上的光斑會變大。」評論這說法。', r'A student says, "If a screen is moved closer to the box, the patch of light on it becomes larger." Comment on this statement.',
      r'說法錯誤。 \quad 1\\ 光線離開盒子後不斷分開，屏幕愈近盒子，光斑愈小（例如在盒子中央右方 5 cm 處闊 8 cm，在 10 cm 處闊 12 cm）。 \quad 1',
      r'The statement is wrong. \quad 1\\ The rays keep spreading out after the box, so the closer the screen, the smaller the patch (e.g. 8 cm wide at 5 cm right of the centre of the box, 12 cm wide at 10 cm). \quad 1', '1+1')],
   fig_zh=cq7_fig('zh'), fig_en=cq7_fig('en'), **F1)
CHK.append((Fr(4) * (5 + 5) / 5, 8)); CHK.append((Fr(4) * (5 + 10) / 5, 12))

# CQ8 易：凸、凹比較
SQ(1, 'concave',
   r'一名學生有一塊凸透鏡和一塊凹透鏡。',
   r'A student has a convex lens and a concave lens.',
   [P(1, 2, r'哪一塊透鏡可形成一個正立、放大率為 0.5 的像？', r'Which lens can form an upright image with a magnification of 0.5?', r'凹透鏡 \quad 1', r'The concave lens \quad 1', '1'),
    P(1, 2, r'哪一塊透鏡可形成一個正立、放大率為 3 的像？', r'Which lens can form an upright image with a magnification of 3?', r'凸透鏡 \quad 1', r'The convex lens \quad 1', '1'),
    P(1, 2, r'一條光線射向凹透鏡另一方的主焦點。描述它折射後的路徑。', r'A ray is directed towards the principal focus on the other side of the concave lens. Describe its path after refraction.',
      r'平行於主軸射出。 \quad 1', r'It emerges parallel to the principal axis. \quad 1', '1'),
    P(1, 2, r'一條光線射向凹透鏡的光心。描述它穿過透鏡後的路徑。', r'A ray is directed towards the optical centre of the concave lens. Describe its path after passing through the lens.',
      r'沿原來方向直線前進，不偏折。 \quad 1', r'It continues in a straight line without deviation. \quad 1', '1')])

# CQ9 中：已知像距求物距
u = 1 / (Fr(1, -12) - Fr(1, -8)); CHK.append((u, 24))
SQ(2, 'concave',
   r'一塊凹透鏡的焦距是 12 cm。一件物體經這透鏡形成一個離透鏡 8.0 cm 的正立像。',
   r'A concave lens has a focal length of 12 cm. An object forms an upright image 8.0 cm from the lens.',
   [P(2, 3, r'求物距。', r'Find the object distance.',
      r'$\dfrac{1}{u}=\dfrac{1}{f}-\dfrac{1}{v}=-\dfrac{1}{12}+\dfrac{1}{8.0}$ \quad 1M\\ $u=24$ cm \quad 1A', r'$\dfrac{1}{u}=\dfrac{1}{f}-\dfrac{1}{v}=-\dfrac{1}{12}+\dfrac{1}{8.0}$ \quad 1M\\ $u=24$ cm \quad 1A', '1M+1A'),
    P(1, 2, r'求像的放大率。', r'Find the magnification of the image.', r'$m=\dfrac{8.0}{24}=\dfrac{1}{3}$ \quad 1', r'$m=\dfrac{8.0}{24}=\dfrac{1}{3}$ \quad 1', '1'),
    P(2, 3, r'另一名學生想用這塊透鏡形成一個離透鏡 15 cm 的像。解釋為何不可能。', r'Another student wants to use this lens to form an image 15 cm from the lens. Explain why this is impossible.',
      r'凹透鏡的像必定位於主焦點與透鏡之間， \quad 1\\ 即離透鏡少於 12 cm，不可能在 15 cm 處。 \quad 1',
      r'The image of a concave lens always lies between the principal focus and the lens, \quad 1\\ i.e. less than 12 cm from the lens, so it cannot be 15 cm away. \quad 1', '1+1')])


# CQ10 難：軸上點光源（凹）
def cq10_fig():
    b = dot(4, 0, 'S', 'below') + lens(10, 3.2, 'unk', 'L')
    for s_ in (1, -1):
        b += ray([(4, 0), (10, 1.5 * s_)]) + ray([(10, 1.5 * s_), (14, 4.5 * s_)])
    return scene(0, 15, -5, 5, b)


CHK.append((cross0(10, 1.5, 14, 4.5), 8)); CHK.append((fl(12, -4), -6)); CHK.append((vimg(6, -6), -3))
SQ(3, 'concave',
   r'點光源 S 位於透鏡 L 的主軸上。由 S 發出的兩條光線穿過透鏡後如圖 1 所示。圖中每小格代表 2 cm。',
   r'A point source S is on the principal axis of a lens L. Two rays from S pass through the lens as shown in Figure 1. Each small square represents 2 cm.',
   [P(2, 3, r'L 是哪一種透鏡？解釋你的答案。', r'What type of lens is L? Explain your answer.',
      r'凹透鏡 \quad 1\\ 光線穿過透鏡後更發散，看似由比 S 更接近透鏡的一點發出。 \quad 1',
      r'Concave \quad 1\\ The rays diverge more after the lens, appearing to come from a point closer to the lens than S. \quad 1', '1+1'),
    P(2, 3, r'求透鏡的焦距。', r'Find the focal length of the lens.',
      r'延長線交主軸於透鏡左方 2 格：$u=12$ cm，$v=-4$ cm \quad 1M\\ $\dfrac{1}{f}=\dfrac{1}{12}-\dfrac{1}{4}=-\dfrac{1}{6}$，焦距 6 cm \quad 1A',
      r'The extensions meet the axis 2 squares left of the lens: $u=12$ cm, $v=-4$ cm \quad 1M\\ $\dfrac{1}{f}=\dfrac{1}{12}-\dfrac{1}{4}=-\dfrac{1}{6}$, focal length 6 cm \quad 1A', '1M+1A'),
    P(2, 3, r'把 S 移至離透鏡 6.0 cm 處。射出的光線看似由哪一點發出？', r'S is moved to 6.0 cm from the lens. From which point do the emerging rays appear to come?',
      r'$\dfrac{1}{v}=-\dfrac{1}{6}-\dfrac{1}{6.0}$ \quad 1M\\ $v=-3.0$ cm，即透鏡左方 3.0 cm 的主軸上 \quad 1A',
      r'$\dfrac{1}{v}=-\dfrac{1}{6}-\dfrac{1}{6.0}$ \quad 1M\\ $v=-3.0$ cm, i.e. on the axis 3.0 cm left of the lens \quad 1A', '1M+1A')],
   fig=cq10_fig(), **F1)

# ======================================================================
# 凹透鏡光線：S（7）
# ======================================================================
v = vimg(10, -10); CHK.append((v, -5))
S(1, 'concave', 2, 3, r'一件物體放在焦距為 10 cm 的凹透鏡前 10 cm 處。求像距，並說明像在透鏡哪一方。',
  r'An object is placed 10 cm in front of a concave lens of focal length 10 cm. Find the image distance and state on which side of the lens the image is.',
  r'$\dfrac{1}{v}=-\dfrac{1}{10}-\dfrac{1}{10}$，$v=-5$ cm \quad 1M\\ 像離透鏡 5 cm，與物體同一方 \quad 1A',
  r'$\dfrac{1}{v}=-\dfrac{1}{10}-\dfrac{1}{10}$, $v=-5$ cm \quad 1M\\ The image is 5 cm from the lens, on the same side as the object \quad 1A')

CHK.append((Fr(2, 8) * 24, 6)); CHK.append((fl(24, -6), -8))
S(1, 'concave', 2, 3, r'一件高 8.0 cm 的物體放在凹透鏡前 24 cm 處，形成一個高 2.0 cm 的像。求像與透鏡的距離。',
  r'An object 8.0 cm tall is placed 24 cm in front of a concave lens, and an image 2.0 cm tall is formed. Find the distance between the image and the lens.',
  r'$m=\dfrac{2.0}{8.0}=0.25$ \quad 1M\\ 距離 $=0.25\times24=6.0$ cm \quad 1A', r'$m=\dfrac{2.0}{8.0}=0.25$ \quad 1M\\ Distance $=0.25\times24=6.0$ cm \quad 1A')

f = fl(36, -9); CHK.append((f, -12))
S(2, 'concave', 2, 3, r'一件物體放在凹透鏡前 36 cm 處，形成一個與物體同方、離透鏡 9.0 cm 的像。求透鏡的焦距。',
  r'An object is placed 36 cm in front of a concave lens, and an image is formed 9.0 cm from the lens on the same side as the object. Find the focal length of the lens.',
  r'$\dfrac{1}{f}=\dfrac{1}{36}-\dfrac{1}{9.0}$ \quad 1M\\ $f=-12$ cm，焦距 12 cm \quad 1A', r'$\dfrac{1}{f}=\dfrac{1}{36}-\dfrac{1}{9.0}$ \quad 1M\\ $f=-12$ cm, focal length 12 cm \quad 1A')

CHK.append((Fr(3, 2) * (5 + 25) / 5, 9))
S(2, 'concave', 2, 3, r'一束闊 1.5 cm 的平行光沿主軸射向一塊焦距為 5.0 cm 的凹透鏡。求透鏡後方 25 cm 處屏幕上光斑的闊度。',
  r'A parallel beam 1.5 cm wide travels along the principal axis towards a concave lens of focal length 5.0 cm. Find the width of the patch of light on a screen 25 cm behind the lens.',
  r'光線看似由透鏡前 5.0 cm 的主焦點發出：$\dfrac{w}{1.5}=\dfrac{5.0+25}{5.0}$ \quad 1M\\ $w=9.0$ cm \quad 1A',
  r'The rays appear to come from the principal focus 5.0 cm in front of the lens: $\dfrac{w}{1.5}=\dfrac{5.0+25}{5.0}$ \quad 1M\\ $w=9.0$ cm \quad 1A')

u = Fr(3) * 15; CHK.append((fl(u, -u / 4), -15))
S(2, 'concave', 3, 4, r'一塊焦距為 15 cm 的凹透鏡形成一件物體的像，像的大小是物體的 $\dfrac{1}{4}$。求物距。',
  r'A concave lens of focal length 15 cm forms an image of an object. The image is $\dfrac{1}{4}$ the size of the object. Find the object distance.',
  r'$|v|=\dfrac{u}{4}$，$v=-\dfrac{u}{4}$ \quad 1M\\ $\dfrac{1}{u}-\dfrac{4}{u}=-\dfrac{1}{15}$ \quad 1M\\ $u=45$ cm \quad 1A',
  r'$|v|=\dfrac{u}{4}$, $v=-\dfrac{u}{4}$ \quad 1M\\ $\dfrac{1}{u}-\dfrac{4}{u}=-\dfrac{1}{15}$ \quad 1M\\ $u=45$ cm \quad 1A')

CHK.append((-cross0(0, Fr(3, 2), 20, Fr(9, 2)), 10))
S(2, 'concave', 2, 3, r'一條平行於主軸的光線在主軸上方 1.5 cm 處射到一塊凹透鏡，折射後射到透鏡後方 20 cm 處的屏幕上，位於主軸上方 4.5 cm。求透鏡的焦距。',
  r'A ray parallel to the principal axis strikes a concave lens 1.5 cm above the axis. After refraction it hits a screen 20 cm behind the lens at 4.5 cm above the axis. Find the focal length of the lens.',
  r'折射光線每前進 20 cm 升高 3.0 cm；向後延長至主軸需 $20\times\dfrac{1.5}{3.0}$ \quad 1M\\ 焦距 $=10$ cm \quad 1A',
  r'The refracted ray rises 3.0 cm in 20 cm; extending it backwards to the axis takes $20\times\dfrac{1.5}{3.0}$ \quad 1M\\ Focal length $=10$ cm \quad 1A')

u = 2 * 6; CHK.append((fl(u, -u // 2), -12))
S(3, 'concave', 3, 4, r'一塊凹透鏡形成一件物體的像，像剛好位於物體與透鏡的正中間，並與物體相距 6.0 cm。求透鏡的焦距。',
  r'A concave lens forms an image of an object. The image is exactly midway between the object and the lens, and is 6.0 cm from the object. Find the focal length of the lens.',
  r'$u=2\times6.0=12$ cm，$v=-6.0$ cm \quad 1A\\ $\dfrac{1}{f}=\dfrac{1}{12}-\dfrac{1}{6.0}$ \quad 1M\\ $f=-12$ cm，焦距 12 cm \quad 1A',
  r'$u=2\times6.0=12$ cm, $v=-6.0$ cm \quad 1A\\ $\dfrac{1}{f}=\dfrac{1}{12}-\dfrac{1}{6.0}$ \quad 1M\\ $f=-12$ cm, focal length 12 cm \quad 1A')


# ======================================================================
def _selfcheck():
    from collections import Counter
    assert len(Q) == 100, len(Q)
    cnt = Counter((q['topic'], q['kind']) for q in Q)
    assert cnt == Counter({('reverse', 'MC'): 33, ('reverse', 'SQ'): 20, ('reverse', 'S'): 13,
                           ('concave', 'MC'): 17, ('concave', 'SQ'): 10, ('concave', 'S'): 7}), cnt
    for a, b in CHK:
        assert a == b, (a, b)
    for i, q in enumerate(Q):
        assert q['diff'] in (1, 2, 3) and q['topic'] in TOPICS
        if q['kind'] == 'MC':
            for L in ('zh', 'en'):
                o = q.get('opts_' + L) or q['opts']
                assert len(o) == 4 and len(set(o)) == 4, (i, o)
            idx = 'ABCD'.index(q['answer'])
            if '_chk' in q:
                assert q['opts_zh'][idx] == q['_chk'] and q['opts_en'][idx] == q['_chk_en'], i
            for k in ('why_zh', 'why_en'):
                assert '@' not in q[k], i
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
