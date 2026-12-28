# C1 新題批次 C1-b2：平面鏡成像特點（image）
# focus：像的特點、像距及物體移動時像的移動
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
from figlib import thermometer, bulb  # noqa: F401（本批次沒有用到溫度計及燈泡）
import math
import random

TOPICS = {'image': {'zh': '平面鏡成像特點', 'en': 'Images in a plane mirror'}}
T = 'image'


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


def dp(x, n=1):
    """x 取 n 位小數（四捨五入）。"""
    from decimal import Decimal, ROUND_HALF_UP
    v = Decimal(repr(float('%.12g' % x))).quantize(Decimal(1).scaleb(-n), rounding=ROUND_HALF_UP)
    return '%.*f' % (n, v)


MS = r'm s$^{-1}$'
CMS = r'cm s$^{-1}$'


def clk(h, m):
    """時間字串 h:mm。"""
    return '%d:%02d' % (h, m)


def mirror_time(h, m):
    """鏡中鐘面時間 = 12:00 − 實際時間。"""
    t = (12 * 60 - (h % 12) * 60 - m) % (12 * 60)
    hh, mm = divmod(t, 60)
    return (hh if hh else 12), mm


# ---------------- 圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round,line join=round]'
END = r'\end{tikzpicture}'
LAB = {
    'zh': {'mirror': '平面鏡', 'X': '平面鏡 X', 'Y': '平面鏡 Y', 'glass': '薄玻璃片', 'window': '玻璃窗',
           'image': '像', 'time': '時間 $t$ / s', 'dist': '距離 / m', 'floor': '地面', 'chart': '視力表',
           'toy': '玩具', 'trolley': '小車', 'candle': '點燃的蠟燭', 'candle2': '未點燃的蠟燭',
           'lamp': '燈', 'tree': '樹', 'pin': '物體針 O', 'search': '尋像針 S', 'eye': '眼睛',
           'pic': '畫', 'wall': '牆', 'inside': '室內', 'outside': '室外'},
    'en': {'mirror': 'plane mirror', 'X': 'plane mirror X', 'Y': 'plane mirror Y', 'glass': 'thin glass sheet',
           'window': 'glass window', 'image': 'image', 'time': 'time $t$ / s', 'dist': 'distance / m',
           'floor': 'floor', 'chart': 'eye chart', 'toy': 'toy', 'trolley': 'trolley', 'candle': 'lit candle',
           'candle2': 'unlit candle', 'lamp': 'lamp', 'tree': 'tree', 'pin': 'object pin O',
           'search': 'search pin S', 'eye': 'eye', 'pic': 'picture', 'wall': 'wall', 'inside': 'inside',
           'outside': 'outside'},
}


def mir(x1, y1, x2, y2, side=1, lw='1.4pt'):
    """平面鏡：粗線，鏡背斜線畫在 side 一側（side=1：由 p1 望向 p2 的左面）。"""
    dx, dy = x2 - x1, y2 - y1
    L = math.hypot(dx, dy)
    tx, ty = dx / L, dy / L
    nx, ny = -ty * side, tx * side
    b = r'\draw[line width=%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (lw, x1, y1, x2, y2)
    n = max(2, int(L / 0.2))
    for i in range(n + 1):
        px, py = x1 + tx * L * i / n, y1 + ty * L * i / n
        b += r'\draw[line width=0.4pt] (%.3f,%.3f) -- (%.3f,%.3f);' % (px, py, px + 0.16 * nx - 0.1 * tx, py + 0.16 * ny - 0.1 * ty)
    return b


def dot(x, y, lab=None, pos='above', fill=True):
    b = (r'\fill (%.3f,%.3f) circle (1.8pt);' if fill else r'\draw[thick] (%.3f,%.3f) circle (1.8pt);') % (x, y)
    if lab:
        b += r'\node[%s,inner sep=2.5pt] at (%.3f,%.3f) {%s};' % (pos, x, y, lab)
    return b


def cross(x, y, lab=None, pos='above'):
    b = r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f) (%.3f,%.3f) -- (%.3f,%.3f);' % (x - 0.1, y - 0.1, x + 0.1, y + 0.1, x - 0.1, y + 0.1, x + 0.1, y - 0.1)
    if lab:
        b += r'\node[%s,inner sep=3pt] at (%.3f,%.3f) {%s};' % (pos, x, y, lab)
    return b


def grid(w, h, c=0.5):
    return r'\draw[gray!45,line width=0.3pt,step=%.2f] (0,0) grid (%.3f,%.3f);' % (c, w * c, h * c)


def dimh(x1, x2, y, lab, pos='below'):
    return (r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (%.3f,%.3f) -- (%.3f,%.3f) node[midway,%s,inner sep=2pt] {%s};'
            % (x1, y, x2, y, pos, lab))


def dimv(x, y1, y2, lab, pos='right'):
    return (r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (%.3f,%.3f) -- (%.3f,%.3f) node[midway,%s,inner sep=2pt] {%s};'
            % (x, y1, x, y2, pos, lab))


def arrow(x1, y1, x2, y2, lab=None, pos='above', opt='thick'):
    b = r'\draw[%s,-{Stealth[length=2.2mm]}] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, x1, y1, x2, y2)
    if lab:
        b += r'\node[%s,inner sep=2pt] at (%.3f,%.3f) {%s};' % (pos, x2, y2, lab)
    return b


def table(L, rows, hw=2.6, cw=1.4):
    """rows: [(標題, [值...]), ...] 畫成表格。標題可為 (中, 英)。"""
    ncol = len(rows[0][1]) + 1
    rh = 0.62
    if L == 'en' and any(isinstance(h, tuple) and len(h[1]) > 12 for h, _ in rows):
        hw = max(hw, 4.2)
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
        if isinstance(h, tuple):
            h = h[0] if L == 'zh' else h[1]
        b += r'\node at (%.2f,%.2f) {%s};' % (hw / 2, y, h)
        for c, v in enumerate(vals):
            b += r'\node at (%.2f,%.2f) {%s};' % (hw + (c + 0.5) * cw, y, v)
    return b + END


def figs(fn, *a, **k):
    return {'fig_zh': fn('zh', *a, **k), 'fig_en': fn('en', *a, **k)}


def same(code):
    return {'fig': code}


# ---- 方格圖：豎直／斜放平面鏡及標示的點 ----
def gridfig(L, w, h, mline, pts=(), segs=(), note=None, c=0.5, mlabel_at=None, axes=False):
    """mline=(x1,y1,x2,y2,side)（方格單位）；pts=[(x,y,lab,pos,'dot'/'cross'/'open')]；segs=[(x1,y1,x2,y2,'solid'/'dashed')]."""
    t = LAB[L]
    b = PIC + grid(w, h, c)
    x1, y1, x2, y2, side = mline
    b += mir(x1 * c, y1 * c, x2 * c, y2 * c, side)
    if mlabel_at:
        mx, my, mp = mlabel_at
        b += r'\node[%s,inner sep=2pt,fill=white] at (%.3f,%.3f) {%s};' % (mp, mx * c, my * c, t['mirror'])
    for (sx1, sy1, sx2, sy2, st_) in segs:
        b += r'\draw[%s,line width=1.1pt] (%.3f,%.3f) -- (%.3f,%.3f);' % ('dashed' if st_ == 'dashed' else 'solid', sx1 * c, sy1 * c, sx2 * c, sy2 * c)
    for p in pts:
        x, y, lab, pos, kind = p
        if kind == 'cross':
            b += cross(x * c, y * c, lab, pos)
        else:
            b += dot(x * c, y * c, lab, pos, fill=(kind != 'open'))
    if axes:
        b += r'\node[below left,inner sep=1pt] at (0,0) {O};'
        b += r'\node[below,inner sep=2pt] at (%.3f,0) {$x$};' % (w * c)
        b += r'\node[left,inner sep=2pt] at (0,%.3f) {$y$};' % (h * c)
    return b + END


def place(letter, correct, wrongs):
    """把正確位置放在 letter，其餘按次序放：回傳 [(位置, 字母)]。"""
    pos = 'ABCD'.index(letter)
    lst = list(wrongs)
    lst.insert(pos, correct)
    return [(p, 'ABCD'[i]) for i, p in enumerate(lst)]


# ---- 鐘 ----
def clockfig(L, h, m, cap=None):
    r = 1.1
    b = PIC + r'\draw[line width=1pt] (0,0) circle (%.2f);' % r
    b += r'\draw[line width=0.8pt] (-0.12,%.2f) rectangle (0.12,%.2f);' % (r, r + 0.18)
    for i in range(12):
        a = math.radians(i * 30)
        l = 0.2 if i % 3 == 0 else 0.11
        b += r'\draw[line width=%s] (%.3f,%.3f) -- (%.3f,%.3f);' % ('1.1pt' if i % 3 == 0 else '0.6pt',
                                                                     (r - l) * math.sin(a), (r - l) * math.cos(a), r * math.sin(a), r * math.cos(a))
    ah = math.radians(30 * (h % 12) + 0.5 * m)
    am = math.radians(6 * m)
    b += r'\draw[line width=2pt] (0,0) -- (%.3f,%.3f);' % (0.55 * math.sin(ah), 0.55 * math.cos(ah))
    b += r'\draw[line width=1.1pt] (0,0) -- (%.3f,%.3f);' % (0.88 * math.sin(am), 0.88 * math.cos(am))
    b += r'\fill (0,0) circle (2pt);'
    if cap:
        b += r'\node[below,inner sep=4pt] at (0,%.2f) {%s};' % (-r, cap[0] if L == 'zh' else cap[1])
    return b + END


# ---- 兩塊平行平面鏡（俯視）----
def parfig(L, d_lab, x_lab, frac, name='O', W=6.0):
    t = LAB[L]
    b = PIC + mir(0, -1.1, 0, 1.1, 1) + mir(W, 1.1, W, -1.1, 1)
    b += r'\node[above] at (0,1.15) {%s};' % t['X'] + r'\node[above] at (%.2f,1.15) {%s};' % (W, t['Y'])
    xo = W * frac
    b += dot(xo, 0, name, 'above')
    b += dimh(0, xo, -0.55, x_lab)
    b += dimh(0, W, -1.45, d_lab)
    return b + END


# ---- 側視：人／物在鏡前 ----
def person(x, y, hgt=1.6, face=1):
    """簡單人形（腳在 (x,y)），face=1 面向右。"""
    hr = 0.13 * hgt / 1.6
    top = y + hgt
    b = r'\draw[line width=0.8pt] (%.3f,%.3f) circle (%.3f);' % (x, top - hr, hr)
    neck = top - 2 * hr
    hip = y + 0.48 * hgt
    b += r'\draw[line width=0.8pt] (%.3f,%.3f) -- (%.3f,%.3f);' % (x, neck, x, hip)
    b += r'\draw[line width=0.8pt] (%.3f,%.3f) -- (%.3f,%.3f) (%.3f,%.3f) -- (%.3f,%.3f);' % (x, hip, x - 0.15, y, x, hip, x + 0.15, y)
    b += r'\draw[line width=0.8pt] (%.3f,%.3f) -- (%.3f,%.3f) (%.3f,%.3f) -- (%.3f,%.3f);' % (
        x, neck - 0.1, x - 0.18, hip + 0.05, x, neck - 0.1, x + 0.18, hip + 0.05)
    return b


Q = []
CHECK = []
_rng = random.Random(20261228)
LETTERS = list('A' * 13 + 'B' * 13 + 'C' * 12 + 'D' * 12)
_rng.shuffle(LETTERS)
_li = [0]


def nl():
    x = LETTERS[_li[0]]
    _li[0] += 1
    return x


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


def P(marks, lines, zh, en, ms_zh, ms_en, mark):
    return {'marks': marks, 'lines': lines, 'zh': zh, 'en': en, 'ms_zh': ms_zh, 'ms_en': ms_en, 'mark': mark}


def s(diff, marks, lines, zh, en, ans_zh, ans_en, **kw):
    d = {'kind': 'S', 'diff': diff, 'topic': T, 'marks': marks, 'lines': lines, 'zh': zh, 'en': en,
         'ans_zh': ans_zh, 'ans_en': ans_en}
    d.update(kw)
    return d


def pt_opts(letter):
    """選項為 A、B、C、D 點。"""
    c = ('%s 點' % letter, 'Point %s' % letter)
    w = [('%s 點' % x, 'Point %s' % x) for x in 'ABCD' if x != letter]
    return c, w


# =====================================================================
# MC（50）
# =====================================================================

# ---------- 易 ----------
# MC1 像的特點判斷
L_ = nl()
Q.append(mc(1,
    r'一枝蠟燭豎立在一塊豎直的平面鏡前。下列哪些是蠟燭的像的特點？\\(1) 是虛像\\(2) 與蠟燭大小相同\\(3) 上下倒轉',
    r'A candle stands upright in front of a vertical plane mirror. Which of the following are properties of the image of the candle?\\(1) It is virtual.\\(2) It is the same size as the candle.\\(3) It is upside down.',
    st('12'), [st('1'), st('23'), st('123')], L_,
    r'平面鏡所成的像是正立、與物體等大的虛像，只是左右倒轉，不會上下倒轉，所以 (3) 錯。',
    r'A plane mirror forms an upright, virtual image of the same size as the object. It is laterally inverted but not upside down, so (3) is wrong.'))

# MC2 人與像的距離
d = 2.4
L_ = nl()
Q.append(mc(1,
    r'一名學生站在一塊豎直平面鏡前 %s m 處。她與自己的像相距多遠？' % sf(d, 2),
    r'A student stands %s m in front of a vertical plane mirror. How far is she from her image?' % sf(d, 2),
    sf(2 * d, 2) + ' m', [sf(d, 2) + ' m', sf(d / 2, 2) + ' m', sf(4 * d, 2) + ' m'], L_,
    r'像在鏡後 %s m（像距 = 物距），所以人與像相距 $%s+%s=%s$ m。%s m 只是像與鏡的距離；%s m 和 %s m 是把距離錯誤地減半或再加倍。' % (sf(d, 2), sf(d, 2), sf(d, 2), sf(2 * d, 2), sf(d, 2), sf(d / 2, 2), sf(4 * d, 2)),
    r'The image is %s m behind the mirror (image distance = object distance), so the separation is $%s+%s=%s$ m. %s m is only the image-to-mirror distance; %s m and %s m come from wrongly halving or doubling again.' % (sf(d, 2), sf(d, 2), sf(d, 2), sf(2 * d, 2), sf(d, 2), sf(d / 2, 2), sf(4 * d, 2))))

# MC3 像在鏡後多遠
L_ = nl()
Q.append(mc(1,
    r'一個玩具熊放在一塊平面鏡前 35 cm。玩具熊的像在哪裏？',
    r'A toy bear is placed 35 cm in front of a plane mirror. Where is the image of the toy bear?',
    ('鏡後 35 cm', '35 cm behind the mirror'),
    [('在鏡面上', 'on the mirror surface'), ('鏡後 17.5 cm', '17.5 cm behind the mirror'), ('鏡後 70 cm', '70 cm behind the mirror')], L_,
    r'平面鏡的像距等於物距，像在鏡後 35 cm。像不在鏡面上；70 cm 是玩具熊與像之間的距離。',
    r'For a plane mirror the image distance equals the object distance, so the image is 35 cm behind the mirror. The image is not on the mirror surface; 70 cm is the distance between the bear and its image.'))

# MC4 虛像的意思
L_ = nl()
Q.append(mc(1,
    r'下列哪一項觀察可以顯示平面鏡所成的像是虛像？',
    r'Which of the following observations shows that the image formed by a plane mirror is virtual?',
    ('把一塊白色屏幕放在鏡後像的位置，屏幕上看不見像', 'When a white screen is placed behind the mirror at the image position, no image appears on the screen.'),
    [('像與物體大小相同', 'The image is the same size as the object.'),
     ('像左右倒轉', 'The image is laterally inverted.'),
     ('像與鏡的距離等於物體與鏡的距離', 'The image is as far from the mirror as the object is.')], L_,
    r'虛像是反射光線反向延長後的交點，光沒有真正經過像的位置，所以不能投射在屏幕上；屏幕上看不見像，正好顯示它是虛像。其餘三項都是平面鏡的像的特點，但與像是實像還是虛像無關。',
    r'A virtual image is where the reflected rays appear to meet when extended backwards; light does not actually pass through it, so it cannot be formed on a screen. No image on the screen therefore shows that it is virtual. The other three are properties of a plane-mirror image but do not tell whether it is real or virtual.'))

# MC5 舉右手
L_ = nl()
Q.append(mc(1,
    r'一名學生面向一塊豎直的平面鏡站立，舉起右手。下列哪一項正確描述她的像？',
    r'A student stands facing a vertical plane mirror and raises her right hand. Which of the following correctly describes her image?',
    ('像看來舉起左手，像正立', 'The image appears to raise its left hand and is upright.'),
    [('像看來舉起右手，像正立', 'The image appears to raise its right hand and is upright.'),
     ('像看來舉起左手，像上下倒轉', 'The image appears to raise its left hand and is upside down.'),
     ('像看來舉起右手，像比她小', 'The image appears to raise its right hand and is smaller than her.')], L_,
    r'平面鏡的像左右倒轉：若學生與像面對面，像舉起的是它的「左手」。像是正立、等大的，不會上下倒轉。',
    r'A plane-mirror image is laterally inverted: facing the student, the image appears to raise its "left hand". The image is upright and of the same size, not upside down.'))

# MC6 豎直鏡中不變的字
L_ = nl()
Q.append(mc(1,
    r'一張卡紙上用大楷印了一個字，卡紙面向一塊豎直的平面鏡。下列哪一個字在鏡中的像看來與卡紙上的字完全一樣？',
    r'A word printed in capital letters on a card faces a vertical plane mirror. For which of the following words does the image in the mirror look exactly the same as the word on the card?',
    'WOW', ['DID', 'TOM', 'NOON'], L_,
    r'豎直平面鏡令像左右倒轉：字母的次序倒轉，每個字母亦左右反轉。WOW 的次序倒轉後不變，W 和 O 都左右對稱，所以不變。DID 的 D 不是左右對稱；TOM 會變成 MOT 的次序；NOON 的 N 會反轉。',
    r'A vertical mirror inverts laterally: the order of the letters is reversed and each letter is flipped left to right. WOW reads the same backwards and W and O are symmetric about a vertical axis, so it is unchanged. D is not left-right symmetric; TOM appears in the order MOT; N in NOON is flipped.'))

# MC7 方格：點物的像
L_ = nl()
lay = place(L_, (7, 3), [(6, 3), (7, 5), (10, 3)])
pts = [(1, 3, 'O', 'above', 'dot')] + [(p[0], p[1], lab, 'above', 'cross') for p, lab in lay]
c_, w_ = pt_opts(L_)
cl = [lab for p, lab in lay if p == (7, 3)][0]
Q.append(mc(1,
    r'下圖繪於方格上。O 是一塊豎直平面鏡前的一個點物體。哪一點是 O 的像的位置？',
    r'The figure is drawn on a square grid. O is a point object in front of a vertical plane mirror. Which point is the position of the image of O?',
    c_, w_, L_,
    r'O 在鏡前 3 格，像在鏡後 3 格，且在通過 O 而垂直於鏡面的直線上，即 %s 點。只隔 2 格的點像距不等於物距；在 O 正對位置以上的點不在法線上；隔 6 格的點把物體與像的距離當作像距。' % cl,
    r'O is 3 squares in front of the mirror, so the image is 3 squares behind it on the line through O perpendicular to the mirror, i.e. point %s. The point 2 squares behind has the wrong image distance; the point higher up is not on the normal through O; the point 6 squares behind uses the object-to-image distance as the image distance.' % cl,
    **figs(gridfig, 10, 6, (4, 0.5, 4, 5.5, -1), pts, mlabel_at=(4, 5.5, 'above'))))

# MC8 走近鏡時像的大小
L_ = nl()
Q.append(mc(1,
    r'一名學生慢慢走向一塊豎直的平面鏡。她的像的大小有甚麼改變？',
    r'A student walks slowly towards a vertical plane mirror. How does the size of her image change?',
    ('像的大小不變', 'The size of the image remains unchanged.'),
    [('像逐漸變大', 'The image becomes larger.'),
     ('像逐漸變小', 'The image becomes smaller.'),
     ('像先變大，到達鏡面時變回與她一樣大', 'The image becomes larger, and returns to her size when she reaches the mirror.')], L_,
    r'平面鏡的像永遠與物體等大，與物距無關。像看來較大，只是因為像離眼睛較近，所張的角度較大。',
    r'A plane mirror always forms an image of the same size as the object, whatever the object distance. The image only looks larger because it is closer to the eye and subtends a larger angle.'))

# MC9 像的高度
hgt, d = 1.65, 3.0
L_ = nl()
Q.append(mc(1,
    r'一名高 %s m 的學生站在一塊豎直的穿衣鏡前 %s m。她的像有多高？' % (sf(hgt, 3), sf(d, 2)),
    r'A student of height %s m stands %s m in front of a vertical dressing mirror. How tall is her image?' % (sf(hgt, 3), sf(d, 2)),
    sf(hgt, 3) + ' m', [sf(hgt / 2, 2) + ' m', sf(2 * hgt, 3) + ' m', sf(hgt * 2 / 3, 2) + ' m'], L_,
    r'平面鏡的像與物體等大，像高 %s m，與她離鏡多遠無關。%s m 是看見全身所需鏡的最短長度，不是像的高度。' % (sf(hgt, 3), sf(hgt / 2, 2)),
    r'The image is the same size as the object, %s m tall, whatever her distance from the mirror. %s m is the minimum mirror length to see her whole body, not the height of the image.' % (sf(hgt, 3), sf(hgt / 2, 2))))

# MC10 後退後與像距離
d0, back = 1.0, 0.5
L_ = nl()
Q.append(mc(1,
    r'一名學生站在一塊豎直平面鏡前 %s m，然後向後退 %s m。現在她與自己的像相距多遠？' % (sf(d0, 2), sf(back, 1)),
    r'A student stands %s m in front of a vertical plane mirror. She then steps back %s m. How far is she from her image now?' % (sf(d0, 2), sf(back, 1)),
    sf(2 * (d0 + back), 2) + ' m', [sf(2 * d0 + back, 2) + ' m', sf(d0 + back, 2) + ' m', sf(2 * d0, 2) + ' m'], L_,
    r'後退後她離鏡 $%s+%s=%s$ m，像在鏡後 %s m，所以相距 $2\times%s=%s$ m。%s m 只把後退距離加一次（漏了像也後移）；%s m 是她與鏡的距離；%s m 是後退前的距離。' % (
        sf(d0, 2), sf(back, 1), sf(d0 + back, 2), sf(d0 + back, 2), sf(d0 + back, 2), sf(2 * (d0 + back), 2), sf(2 * d0 + back, 2), sf(d0 + back, 2), sf(2 * d0, 2)),
    r'After stepping back she is $%s+%s=%s$ m from the mirror and the image is %s m behind it, so the separation is $2\times%s=%s$ m. %s m adds the step only once (ignoring that the image also moves back); %s m is her distance from the mirror; %s m is the original separation.' % (
        sf(d0, 2), sf(back, 1), sf(d0 + back, 2), sf(d0 + back, 2), sf(d0 + back, 2), sf(2 * (d0 + back), 2), sf(2 * d0 + back, 2), sf(d0 + back, 2), sf(2 * d0, 2))))

# MC11 像相對鏡的速率
v = 0.8
L_ = nl()
Q.append(mc(1,
    r'一名學生以 %s %s 的速率垂直走向一塊固定的豎直平面鏡。她的像以多大的速率走近鏡面？' % (sf(v, 1), MS),
    r'A student walks perpendicularly towards a fixed vertical plane mirror at %s %s. At what speed does her image approach the mirror?' % (sf(v, 1), MS),
    sf(v, 1) + ' ' + MS, [sf(2 * v, 2) + ' ' + MS, sf(v / 2, 1) + ' ' + MS, '0'], L_,
    r'像距時刻等於物距，所以像以相同的速率 %s %s 走近鏡面。%s %s 是像走近學生的速率（相對速率）。' % (sf(v, 1), MS, sf(2 * v, 2), MS),
    r'The image distance always equals the object distance, so the image approaches the mirror at the same speed, %s %s. %s %s is the speed at which the image approaches the student (relative speed).' % (sf(v, 1), MS, sf(2 * v, 2), MS)))

# MC12 鐘的像
ah, am = 8, 10
ih, im = mirror_time(ah, am)
L_ = nl()
Q.append(mc(1,
    r'一個鐘面上沒有數字的掛鐘掛在牆上。下圖顯示在對面牆上的平面鏡中看見的鐘的像（鐘頂有一個小掛鈎）。掛鐘實際顯示的時間是多少？',
    r'A clock with no numerals on its face hangs on a wall. The figure shows its image seen in a plane mirror on the opposite wall (there is a small hook at the top of the clock). What is the actual time shown by the clock?',
    clk(ah, am), [clk(ih, im), clk(3, 10), clk(8, 50)], L_,
    r'鏡中的鐘左右倒轉，實際時間 = 12:00 − 像顯示的時間 = 12:00 − %s = %s。%s 是直接讀像；3:10 只把分針倒轉；8:50 只把時針倒轉。' % (clk(ih, im), clk(ah, am), clk(ih, im)),
    r'The image of the clock is laterally inverted, so actual time = 12:00 − time shown by the image = 12:00 − %s = %s. %s reads the image directly; 3:10 inverts only the minute hand; 8:50 inverts only the hour hand.' % (clk(ih, im), clk(ah, am), clk(ih, im)),
    **same(clockfig('zh', ih, im))))
assert (ih, im) == (3, 50)

# MC13 物像連線
L_ = nl()
Q.append(mc(1,
    r'O 是一塊平面鏡前的點物體，I 是 O 的像。下列哪些陳述正確？\\(1) 直線 OI 與鏡面垂直。\\(2) O 和 I 與鏡面的距離相等。\\(3) I 在鏡面上。',
    r'O is a point object in front of a plane mirror and I is the image of O. Which of the following statements are correct?\\(1) Line OI is perpendicular to the mirror.\\(2) O and I are at equal distances from the mirror.\\(3) I is on the mirror surface.',
    st('12'), [st('1'), st('2'), st('123')], L_,
    r'像在通過物體而垂直於鏡面的直線上，像距等於物距，即鏡面垂直平分 OI。像在鏡後，不在鏡面上，所以 (3) 錯。',
    r'The image lies on the line through the object perpendicular to the mirror, and the image distance equals the object distance: the mirror is the perpendicular bisector of OI. The image is behind the mirror, not on it, so (3) is wrong.'))

# MC14 鏡移近
dm = 15
L_ = nl()
Q.append(mc(1,
    r'一輛玩具車停在一塊豎直平面鏡前。把平面鏡向玩具車平移 %d cm（鏡面保持與原來平行），玩具車與它的像之間的距離減少了多少？' % dm,
    r'A toy car is at rest in front of a vertical plane mirror. The mirror is moved %d cm towards the car, staying parallel to its original position. By how much does the distance between the car and its image decrease?' % dm,
    '%d cm' % (2 * dm), ['%d cm' % dm, '%s cm' % sf(dm / 2, 2), '0'], L_,
    r'物距減少 %d cm，像距亦減少 %d cm，所以物像距離減少 $2\times%d=%d$ cm。%d cm 只計算了物距的改變。' % (dm, dm, dm, 2 * dm, dm),
    r'The object distance decreases by %d cm and so does the image distance, so the car-to-image distance decreases by $2\times%d=%d$ cm. %d cm counts only the change in object distance.' % (dm, dm, 2 * dm, dm)))

# MC15 眼睛到像的距離
po, pe = 0.5, 0.3
L_ = nl()
Q.append(mc(1,
    r'一名學生面向一塊平面鏡，眼睛在鏡前 %s m。他頭後有一枝筆，筆在鏡前 %s m，與眼睛在同一條垂直於鏡面的直線上。他從鏡中看見筆的像，像與他的眼睛相距多遠？' % (sf(pe, 1), sf(po, 1)),
    r'A student faces a plane mirror with his eye %s m in front of it. A pen behind his head is %s m in front of the mirror, on the same line perpendicular to the mirror as his eye. He sees the image of the pen in the mirror. How far is the image from his eye?' % (sf(pe, 1), sf(po, 1)),
    sf(po + pe, 1) + ' m', [sf(po - pe, 1) + ' m', sf(po, 1) + ' m', sf(2 * po, 2) + ' m'], L_,
    r'筆的像在鏡後 %s m，眼睛在鏡前 %s m，所以相距 $%s+%s=%s$ m。%s m 把兩個距離相減；%s m 是筆與它的像的距離。' % (sf(po, 1), sf(pe, 1), sf(po, 1), sf(pe, 1), sf(po + pe, 1), sf(po - pe, 1), sf(2 * po, 2)),
    r'The image of the pen is %s m behind the mirror and the eye is %s m in front, so they are $%s+%s=%s$ m apart. %s m subtracts the distances; %s m is the pen-to-image distance.' % (sf(po, 1), sf(pe, 1), sf(po, 1), sf(pe, 1), sf(po + pe, 1), sf(po - pe, 1), sf(2 * po, 2))))

# ---------- 中 ----------
# MC16 走一段時間後與像的距離
d0, v, t = 4.0, 0.75, 2.0
d1 = d0 - v * t
L_ = nl()
Q.append(mc(2,
    r'一名學生起初站在一塊豎直平面鏡前 %s m，然後以 %s %s 的速率垂直走向平面鏡，走了 %s s。這時她與自己的像相距多遠？' % (sf(d0, 2), sf(v, 2), MS, sf(t, 2)),
    r'A student initially stands %s m in front of a vertical plane mirror. She then walks perpendicularly towards the mirror at %s %s for %s s. How far is she from her image now?' % (sf(d0, 2), sf(v, 2), MS, sf(t, 2)),
    sf(2 * d1, 2) + ' m', [sf(d1, 2) + ' m', sf(2 * d0 - v * t, 2) + ' m', sf(2 * (d0 - 2 * v * t), 2) + ' m'], L_,
    r'她走了 $%s\times%s=%s$ m，離鏡 $%s-%s=%s$ m，所以與像相距 $2\times%s=%s$ m。%s m 是她與鏡的距離；%s m 只把原來的物像距離減去她走過的距離（漏了像也移近）；%s m 把她的位移重複加倍。' % (
        sf(v, 2), sf(t, 2), sf(v * t, 2), sf(d0, 2), sf(v * t, 2), sf(d1, 2), sf(d1, 2), sf(2 * d1, 2), sf(d1, 2), sf(2 * d0 - v * t, 2), sf(2 * (d0 - 2 * v * t), 2)),
    r'She walks $%s\times%s=%s$ m and is then $%s-%s=%s$ m from the mirror, so she is $2\times%s=%s$ m from her image. %s m is her distance from the mirror; %s m subtracts only her own displacement from the original separation (ignoring the image moving too); %s m doubles her displacement twice.' % (
        sf(v, 2), sf(t, 2), sf(v * t, 2), sf(d0, 2), sf(v * t, 2), sf(d1, 2), sf(d1, 2), sf(2 * d1, 2), sf(d1, 2), sf(2 * d0 - v * t, 2), sf(2 * (d0 - 2 * v * t), 2))))
assert sf(2 * d1, 2) == '5.0'

# MC17 鏡移向靜止的人
vm = 0.3
L_ = nl()
Q.append(mc(2,
    r'一名學生站着不動。一塊豎直的平面鏡放在小車上，以 %s %s 垂直移向學生。學生的像相對於地面的速度是多少？' % (sf(vm, 1), MS),
    r'A student stands still. A vertical plane mirror on a trolley moves perpendicularly towards her at %s %s. What is the velocity of her image relative to the ground?' % (sf(vm, 1), MS),
    ('%s %s，移向學生' % (sf(2 * vm, 1), MS), '%s %s towards the student' % (sf(2 * vm, 1), MS)),
    [('%s %s，移向學生' % (sf(vm, 1), MS), '%s %s towards the student' % (sf(vm, 1), MS)),
     ('%s %s，移離學生' % (sf(2 * vm, 1), MS), '%s %s away from the student' % (sf(2 * vm, 1), MS)),
     ('0', '0')], L_,
    r'設鏡在時間 $t$ 內移近 $x$，物距減少 $x$，像距也減少 $x$，像相對地面移近學生 $2x$，所以像的速度是 $2\times%s=%s$ %s，移向學生。%s %s 是像相對於鏡的速率。' % (sf(vm, 1), sf(2 * vm, 1), MS, sf(vm, 1), MS),
    r'If the mirror moves $x$ closer in time $t$, the object distance and the image distance both decrease by $x$, so the image moves $2x$ towards the student relative to the ground: $2\times%s=%s$ %s towards her. %s %s is the speed of the image relative to the mirror.' % (sf(vm, 1), sf(2 * vm, 1), MS, sf(vm, 1), MS)))

# MC18 平行鏡：經 Y 再經 X 的像
dX, D = 0.4, 1.2
iY = 2 * D - dX
iYX = -iY
L_ = nl()
Q.append(mc(2,
    r'下圖為俯視圖。兩塊豎直的平面鏡 X 和 Y 互相平行，面對面相距 %s m。一個小物體 O 放在兩鏡之間，與 X 相距 %s m。由 O 發出的光先被 Y 反射、再被 X 反射，在 X 後形成一個像。這個像與 O 相距多遠？' % (sf(D, 2), sf(dX, 1)),
    r'The figure shows a top view. Two vertical plane mirrors X and Y face each other in parallel, %s m apart. A small object O is placed between them, %s m from X. Light from O is reflected first by Y and then by X, forming an image behind X. How far is this image from O?' % (sf(D, 2), sf(dX, 1)),
    sf(dX - iYX, 2) + ' m', [sf(-iYX, 2) + ' m', sf(iY - dX, 2) + ' m', sf(2 * dX, 1) + ' m'], L_,
    r'O 在 Y 中的像在 Y 後 $%s-%s=%s$ m，即離 X $%s$ m；這個像再被 X 反射，像在 X 後 %s m，與 O 相距 $%s+%s=%s$ m。%s m 是像與 X 的距離；%s m 是 O 與它在 Y 中的像的距離；%s m 是 O 與它在 X 中的第一個像的距離。' % (
        sf(D, 2), sf(dX, 1), sf(D - dX, 1), sf(iY, 2), sf(iY, 2), sf(iY, 2), sf(dX, 1), sf(dX - iYX, 2), sf(-iYX, 2), sf(iY - dX, 2), sf(2 * dX, 1)),
    r'The image of O in Y is $%s-%s=%s$ m behind Y, i.e. %s m from X. Reflected by X, this gives an image %s m behind X, which is $%s+%s=%s$ m from O. %s m is the distance from X; %s m is the distance between O and its image in Y; %s m is the distance between O and its first image in X.' % (
        sf(D, 2), sf(dX, 1), sf(D - dX, 1), sf(iY, 2), sf(iY, 2), sf(iY, 2), sf(dX, 1), sf(dX - iYX, 2), sf(-iYX, 2), sf(iY - dX, 2), sf(2 * dX, 1)),
    **figs(parfig, '%s m' % sf(D, 2), '%s m' % sf(dX, 1), dX / D)))

# MC19 斜放平面鏡（方格）
L_ = nl()
# 鏡沿 y = x - 1；P(2,5) → 像 (6,1)
lay = place(L_, (6, 1), [(10, 5), (4, 3), (8, 1)])
pts = [(2, 5, 'P', 'above', 'dot')] + [(p[0], p[1], lab, 'above', 'cross') for p, lab in lay]
c_, w_ = pt_opts(L_)
Q.append(mc(2,
    r'下圖繪於方格上。一塊平面鏡與方格線成 $45^\circ$ 斜放，P 是鏡前的一個點物體。哪一點是 P 的像的位置？',
    r'The figure is drawn on a square grid. A plane mirror is placed at $45^\circ$ to the grid lines and P is a point object in front of it. Which point is the position of the image of P?',
    c_, w_, L_,
    r'由 P 作直線垂直於鏡面（沿方格的對角線方向），P 與鏡相距 2 個對角格，像在鏡後同樣 2 個對角格，即 %s 點。在鏡面上的點不是像；與 P 同一水平線的點是把鏡當作豎直鏡；另一點與 P 的連線不垂直於鏡面。' % L_,
    r'Draw the line from P perpendicular to the mirror (along a diagonal of the grid). P is 2 diagonal squares from the mirror, so the image is 2 diagonal squares behind it: point %s. The point on the mirror surface is not the image; the point on the same horizontal line as P treats the mirror as vertical; the line from P to the remaining point is not perpendicular to the mirror.' % L_,
    **figs(gridfig, 11, 7, (1, 0, 8, 7, -1), pts)))

# MC20 物體斜向移動時像的速度方向
L_ = nl()
# 物體速度：向右上（右 = 移向鏡），像速度：向左上
dirs = {'ul': (-0.75, 0.75), 'ur': (0.75, 0.75), 'dl': (-0.75, -0.75), 'dr': (0.75, -0.75)}
lay = place(L_, 'ul', ['ur', 'dl', 'dr'])


def dirfig(L, lay):
    t = LAB[L]
    b = PIC + mir(0, -1.6, 0, 1.6, -1) + r'\node[above] at (0,1.65) {%s};' % t['mirror']
    b += dot(-2.0, -0.4, 'O', 'below') + arrow(-2.0, -0.4, -1.25, 0.35, '$v$', 'above left')
    b += dot(2.0, -0.4, 'I', 'below')
    for key, lab in lay:
        dx, dy = dirs[key]
        b += arrow(2.0, -0.4, 2.0 + dx, -0.4 + dy, lab, {'ul': 'above left', 'ur': 'above right', 'dl': 'below left', 'dr': 'below right'}[key])
    return b + END


Q.append(mc(2,
    r'下圖為俯視圖。物體 O 在一塊豎直平面鏡前以速度 $v$ 移動，方向如圖所示（斜向鏡面）。I 是 O 的像。I 沿哪一個方向移動？',
    r'The figure shows a top view. Object O moves in front of a vertical plane mirror with velocity $v$ in the direction shown (obliquely towards the mirror). I is the image of O. In which direction does I move?',
    ('%s' % L_, '%s' % L_), [(x, x) for x in 'ABCD' if x != L_], L_,
    r'把 O 的速度分成垂直於鏡面及平行於鏡面兩個分量。O 移近鏡，像亦移近鏡（向左）；平行於鏡面的分量不變（向上）。所以像向左上移動，即 %s。' % L_,
    r'Resolve the velocity of O into components perpendicular and parallel to the mirror. As O moves towards the mirror, the image also moves towards the mirror (to the left); the component parallel to the mirror is unchanged (upwards). So the image moves up and to the left: %s.' % L_,
    **figs(dirfig, lay)))

# MC21 左右倒轉判斷
L_ = nl()
Q.append(mc(2,
    r'一名學生面向一塊豎直平面鏡，他的 T 恤前面印有英文字。下列哪些陳述正確？\\(1) 他的手錶戴在左手，像看來把手錶戴在右手。\\(2) 像看來是頭向下、腳向上的。\\(3) T 恤上的英文字在像中左右倒轉。',
    r'A student faces a vertical plane mirror. There are English words printed on the front of his T-shirt. Which of the following statements are correct?\\(1) He wears a watch on his left wrist; the image appears to wear the watch on its right wrist.\\(2) The image appears upside down.\\(3) The words on the T-shirt are laterally inverted in the image.',
    st('13'), [st('1'), st('12'), st('123')], L_,
    r'豎直平面鏡的像左右倒轉，所以 (1)、(3) 正確；像是正立的，不會上下倒轉，(2) 錯。',
    r'The image in a vertical plane mirror is laterally inverted, so (1) and (3) are correct. The image is upright, not upside down, so (2) is wrong.'))

# MC22 照相機對焦距離
dc, dp_ = 2.0, 0.8
L_ = nl()
Q.append(mc(2,
    r'一名學生站在一塊豎直平面鏡前 %s m。一部照相機放在他正後方，與平面鏡相距 %s m，對着平面鏡拍攝學生的像。照相機應按多少距離對焦？' % (sf(dp_, 1), sf(dc, 2)),
    r'A student stands %s m in front of a vertical plane mirror. A camera directly behind him, %s m from the mirror, faces the mirror and takes a photograph of the student’s image. For what distance should the camera be focused?' % (sf(dp_, 1), sf(dc, 2)),
    sf(dc + dp_, 2) + ' m', [sf(dc - dp_, 2) + ' m', sf(2 * dp_, 2) + ' m', sf(2 * dc, 2) + ' m'], L_,
    r'學生的像在鏡後 %s m，照相機在鏡前 %s m，對焦距離 $=%s+%s=%s$ m。%s m 是照相機與學生本人的距離；%s m 是學生與他的像的距離；%s m 是照相機與它自己的像的距離。' % (sf(dp_, 1), sf(dc, 2), sf(dc, 2), sf(dp_, 1), sf(dc + dp_, 2), sf(dc - dp_, 2), sf(2 * dp_, 2), sf(2 * dc, 2)),
    r'The image of the student is %s m behind the mirror and the camera is %s m in front, so the focusing distance is $%s+%s=%s$ m. %s m is the camera-to-student distance; %s m is the student-to-image distance; %s m is the camera-to-its-own-image distance.' % (sf(dp_, 1), sf(dc, 2), sf(dc, 2), sf(dp_, 1), sf(dc + dp_, 2), sf(dc - dp_, 2), sf(2 * dp_, 2), sf(2 * dc, 2))))

# MC23 視力表：逆向求房間長度
need, x = 5.0, 1.0
Lr = (need + x) / 2
L_ = nl()
Q.append(mc(2,
    r'視力測試要求病人與視力表（或它的像）相距 %s m。一間診所把視力表掛在一面牆上，對面牆上裝有一塊平面鏡。病人坐在視力表前 %s m（在視力表與鏡之間），望向鏡中視力表的像。兩面牆要相距多遠，才能符合要求？' % (sf(need, 2), sf(x, 2)),
    r'An eye test requires the patient to be %s m from the eye chart (or its image). In a clinic, the chart hangs on one wall and a plane mirror is fixed on the opposite wall. The patient sits %s m in front of the chart (between the chart and the mirror) and looks at the image of the chart in the mirror. What must the distance between the two walls be to meet the requirement?' % (sf(need, 2), sf(x, 2)),
    sf(Lr, 2) + ' m', [sf(need / 2, 2) + ' m', sf((need - x) / 2, 2) + ' m', sf(need - x, 2) + ' m'], L_,
    r'設兩牆相距 $L$。病人離鏡 $L-%s$，視力表的像在鏡後 $L$，所以 $(L-%s)+L=%s$，$L=%s$ m。%s m 漏了病人不在視力表的位置；%s m 錯把病人離鏡的距離寫成 $L+%s$；%s m 把 %s m 減去 %s m 當作房間長度。' % (sf(x, 2), sf(x, 2), sf(need, 2), sf(Lr, 2), sf(need / 2, 2), sf((need - x) / 2, 2), sf(x, 2), sf(need - x, 2), sf(need, 2), sf(x, 2)),
    r'Let the wall separation be $L$. The patient is $L-%s$ from the mirror and the image of the chart is $L$ behind it, so $(L-%s)+L=%s$, giving $L=%s$ m. %s m ignores that the patient is not at the chart; %s m wrongly takes the patient-to-mirror distance as $L+%s$; %s m takes %s m minus %s m as the room length.' % (sf(x, 2), sf(x, 2), sf(need, 2), sf(Lr, 2), sf(need / 2, 2), sf((need - x) / 2, 2), sf(x, 2), sf(need - x, 2), sf(need, 2), sf(x, 2))))

# MC24 平行於鏡面移動：像相對物體
v = 0.5
L_ = nl()
Q.append(mc(2,
    r'一隻玩具鴨在一塊豎直平面鏡前，沿着與鏡面平行的直線以 %s %s 勻速移動。鴨的像相對於鴨的速率是多少？' % (sf(v, 1), MS),
    r'A toy duck moves at a steady %s %s along a straight line parallel to a vertical plane mirror. What is the speed of the image of the duck relative to the duck?' % (sf(v, 1), MS),
    '0', [sf(v, 1) + ' ' + MS, sf(2 * v, 2) + ' ' + MS, sf(v / 2, 2) + ' ' + MS], L_,
    r'物距保持不變，像在鴨的正對位置，與鴨一起以相同的速度（同方向、同速率）平行於鏡面移動，所以像相對於鴨靜止，相對速率為 0。%s %s 是像相對於地面的速率。' % (sf(v, 1), MS),
    r'The object distance is constant and the image stays directly opposite the duck, moving parallel to the mirror with the same velocity (same direction and speed). So relative to the duck the image is at rest: relative speed 0. %s %s is the speed of the image relative to the ground.' % (sf(v, 1), MS)))

# MC26 s-t 圖：學生與像的距離
s0, s1, tt = 6.0, 2.0, 4.0
vs = (s0 - s1) / 2 / tt


def stfig(L, s0, s1, tt, ylab=None, H=7):
    t = LAB[L]
    sx, sy = 1.0, 0.5  # 1 s = 1 cm，1 m = 0.5 cm（方格 0.5 cm）
    W = 5
    b = PIC + r'\draw[gray!45,line width=0.3pt,step=0.5] (0,0) grid (%.2f,%.2f);' % (W * sx, H * sy)
    b += r'\draw[-{Stealth[length=2mm]}] (0,0) -- (%.2f,0);' % (W * sx + 0.4) + r'\node[below,inner sep=2pt] at (%.2f,-0.45) {%s};' % (W * sx / 2, t['time'])
    b += r'\draw[-{Stealth[length=2mm]}] (0,0) -- (0,%.2f) node[above,inner sep=2pt] {%s};' % (H * sy + 0.4, ylab[0] if L == 'zh' else ylab[1])
    for i in range(W + 1):
        b += r'\node[below,inner sep=2pt,font=\footnotesize] at (%.2f,0) {%d};' % (i * sx, i)
    for j in range(0, H + 1):
        b += r'\node[left,inner sep=2pt,font=\footnotesize] at (0,%.2f) {%d};' % (j * sy, j)
    b += r'\draw[line width=1.2pt] (0,%.2f) -- (%.2f,%.2f);' % (s0 * sy, tt * sx, s1 * sy)
    return b + END


L_ = nl()
Q.append(mc(2,
    r'一名學生垂直走向一塊豎直平面鏡。下圖顯示她與自己的像之間的距離隨時間的變化。學生步行的速率是多少？',
    r'A student walks perpendicularly towards a vertical plane mirror. The graph shows how the distance between her and her image varies with time. What is the walking speed of the student?',
    sf(vs, 1) + ' ' + MS, [sf(2 * vs, 2) + ' ' + MS, sf(vs / 2, 2) + ' ' + MS, sf(s0 / tt, 2) + ' ' + MS], L_,
    r'圖線斜率 $=\dfrac{%s-%s}{%s}=%s$ %s，是學生與像互相走近的速率，等於學生速率的 2 倍，所以學生速率 $=%s$ %s。%s %s 是直接取斜率；%s %s 是以 %s m 除以 %s s。' % (
        sf(s0, 2), sf(s1, 2), sf(tt, 2), sf(2 * vs, 2), MS, sf(vs, 1), MS, sf(2 * vs, 2), MS, sf(s0 / tt, 2), MS, sf(s0, 2), sf(tt, 2)),
    r'Slope $=\dfrac{%s-%s}{%s}=%s$ %s, which is the rate at which she and her image approach each other, i.e. twice her speed. So her speed $=%s$ %s. %s %s takes the slope directly; %s %s divides %s m by %s s.' % (
        sf(s0, 2), sf(s1, 2), sf(tt, 2), sf(2 * vs, 2), MS, sf(vs, 1), MS, sf(2 * vs, 2), MS, sf(s0 / tt, 2), MS, sf(s0, 2), sf(tt, 2)),
    **figs(stfig, s0, s1, tt, ylab=('學生與像的距離 / m', 'distance between student and image / m'))))

# MC27 觀察者位置
L_ = nl()
Q.append(mc(2,
    r'一盞小燈放在一塊平面鏡前。兩名學生站在不同位置，都在鏡中看見小燈的像。下列哪些陳述正確？\\(1) 像在鏡後，與鏡的距離等於小燈與鏡的距離。\\(2) 兩名學生看見的像在不同的位置。\\(3) 學生移動時，像的位置不變。',
    r'A small lamp is placed in front of a plane mirror. Two students at different positions both see the image of the lamp in the mirror. Which of the following statements are correct?\\(1) The image is behind the mirror at the same distance from the mirror as the lamp.\\(2) The two students see the image at different positions.\\(3) When a student moves, the position of the image does not change.',
    st('13'), [st('1'), st('3'), st('123')], L_,
    r'像的位置只由物體與鏡決定：在鏡後、像距等於物距。所有反射光線的延長線都通過同一個像點，所以不同位置的觀察者看見的像在同一位置，觀察者移動也不會令像移動，(2) 錯。',
    r'The image position depends only on the object and the mirror: behind the mirror with image distance equal to object distance. All reflected rays extended backwards pass through the same image point, so observers anywhere see the image at the same place and moving does not change it. (2) is wrong.'))

# MC28 用薄玻璃片的原因
L_ = nl()
Q.append(mc(2,
    r'在找出平面鏡成像位置的實驗中，學生用一塊豎直的薄玻璃片代替平面鏡，並在玻璃片後移動另一枝相同但未點燃的蠟燭。用玻璃片的主要原因是甚麼？',
    r'In an experiment to locate the image formed by a plane mirror, a student uses a vertical thin glass sheet in place of a mirror, and moves an identical unlit candle behind the sheet. What is the main reason for using a glass sheet?',
    ('能夠透過玻璃片看見後面的蠟燭，以便把它移到像的位置', 'The candle behind can be seen through the glass, so it can be moved to the position of the image.'),
    [('玻璃片所成的像比平面鏡的像更光亮', 'The image formed by glass is brighter than that formed by a mirror.'),
     ('玻璃片所成的像是實像，可以投射在屏幕上', 'The image formed by glass is real and can be formed on a screen.'),
     ('玻璃片所成的像不會左右倒轉', 'The image formed by glass is not laterally inverted.')], L_,
    r'玻璃片既反射部分光而成像，又讓光透過，所以可同時看見像和玻璃片後的蠟燭，把後面的蠟燭移到與像重合的位置，便找到像的位置。玻璃片的像較暗，仍是左右倒轉的虛像。',
    r'The glass reflects some light to form an image but also lets light through, so both the image and the candle behind can be seen at the same time. Moving the rear candle until it coincides with the image locates the image. The image formed by glass is dimmer and is still a laterally inverted virtual image.'))

# MC29 物體在鏡的端點以外
L_ = nl()
# 鏡在 x=5，y 由 4 至 6；O(2,1) → 像 (8,1)
cands = [(8, 1), (8, 4), (5, 1)]
correct_pt = (8, 1)
wr_pts = [(8, 4), (5, 1)]
letters_pts = [x for x in 'ABC']
# 三點 + 一個「不會形成像」選項：點的字母用 A–C，D 為文字選項
lay3 = [((8, 1), None), ((8, 4), None), ((5, 1), None)]
if L_ == 'D':
    # 正確答案必須是一個點，改用其他字母
    pass
# 指定：正確點的字母 = L_（若 L_ 為 D，則 D 點）；「不會形成像」放在餘下一個字母
order = [x for x in 'ABCD']
pt_letters = [x for x in order if x != L_]
# 錯誤點 (8,4)、(5,1) 用 pt_letters 的頭兩個，第三個字母為文字選項
lab_map = {(8, 1): L_, (8, 4): pt_letters[0], (5, 1): pt_letters[1]}
txt_letter = pt_letters[2]
pts = [(2, 1, 'O', 'above', 'dot')] + [(p[0], p[1], lab_map[p], 'right' if p == (5, 1) else 'above', 'cross') for p in [(8, 1), (8, 4), (5, 1)]]
opts29 = []
for x in 'ABCD':
    if x == txt_letter:
        opts29.append(('不會形成像，因為 O 不在鏡的正前方', 'No image is formed because O is not directly in front of the mirror'))
    else:
        opts29.append(('%s 點' % x, 'Point %s' % x))
c_ = opts29['ABCD'.index(L_)]
w_ = [o for i, o in enumerate(opts29) if 'ABCD'[i] != L_]
Q.append(mc(2,
    r'下圖繪於方格上。一塊細小的豎直平面鏡只佔圖中粗線所示的一段，點物體 O 在鏡下端以下的位置。O 的像在哪裏？',
    r'The figure is drawn on a square grid. A small vertical plane mirror occupies only the thick line shown, and point object O is below the level of the lower end of the mirror. Where is the image of O?',
    c_, w_, L_,
    r'像的位置由鏡面所在的平面決定：把鏡面延長，O 在它前面 3 格，像在後面 3 格、與 O 同一水平線，即 %s 點。O 仍然有像，只是眼睛要在適當位置才能經細小的鏡看見它。' % L_,
    r'The image position is determined by the plane of the mirror: extending the mirror, O is 3 squares in front of it, so the image is 3 squares behind on the same horizontal line as O: point %s. O still has an image; the eye just needs to be in a suitable position to see it via the small mirror.' % L_,
    **figs(gridfig, 10, 7, (5, 4, 5, 6, -1), pts)))

# MC30 湖面：鳥下降
vb = 2.0
L_ = nl()
Q.append(mc(2,
    r'平靜的湖面可視為一塊水平的平面鏡。一隻鳥在湖面上方以 %s %s 豎直向下飛。鳥的像的速度，以及鳥與像互相接近的速率分別是多少？' % (sf(vb, 2), MS),
    r'A calm lake surface can be regarded as a horizontal plane mirror. A bird flies vertically downwards at %s %s above the lake. What are the velocity of the image of the bird and the rate at which the bird and its image approach each other?' % (sf(vb, 2), MS),
    ('%s %s 向上；%s %s' % (sf(vb, 2), MS, sf(2 * vb, 2), MS), '%s %s upwards; %s %s' % (sf(vb, 2), MS, sf(2 * vb, 2), MS)),
    [('%s %s 向下；%s %s' % (sf(vb, 2), MS, sf(2 * vb, 2), MS), '%s %s downwards; %s %s' % (sf(vb, 2), MS, sf(2 * vb, 2), MS)),
     ('%s %s 向上；%s %s' % (sf(vb, 2), MS, sf(vb, 2), MS), '%s %s upwards; %s %s' % (sf(vb, 2), MS, sf(vb, 2), MS)),
     ('%s %s 向上；%s %s' % (sf(2 * vb, 2), MS, sf(2 * vb, 2), MS), '%s %s upwards; %s %s' % (sf(2 * vb, 2), MS, sf(2 * vb, 2), MS))], L_,
    r'像在水面下，深度等於鳥的高度。鳥下降時高度減少，像的深度也以同樣速率減少，即像以 %s %s 向上移動。兩者互相接近的速率 $=%s+%s=%s$ %s。' % (sf(vb, 2), MS, sf(vb, 2), sf(vb, 2), sf(2 * vb, 2), MS),
    r'The image is below the surface at a depth equal to the height of the bird. As the bird descends, the depth of the image decreases at the same rate, so the image moves upwards at %s %s. They approach each other at $%s+%s=%s$ %s.' % (sf(vb, 2), MS, sf(vb, 2), sf(vb, 2), sf(2 * vb, 2), MS)))

# MC31 水平鏡中不變的字
L_ = nl()
Q.append(mc(2,
    r'一個大楷英文字豎立在平靜的湖邊，從湖面（可視為水平的平面鏡）看它的倒影。下列哪一個字的倒影看來與原來的字完全一樣？',
    r'A word in capital letters stands upright beside a calm lake, and its reflection is seen in the lake surface (a horizontal plane mirror). For which word does the reflection look exactly the same as the word itself?',
    'BOX', ['WOW', 'MAT', 'TOY'], L_,
    r'水平鏡令像上下倒轉（倒轉方向與鏡面垂直），字母次序不變。B、O、X 都上下對稱，所以 BOX 不變。W 上下倒轉成 M；M、A、T、Y 都不是上下對稱的。',
    r'A horizontal mirror inverts the image vertically (inversion is perpendicular to the mirror), while the order of letters is unchanged. B, O and X are symmetric about a horizontal axis, so BOX is unchanged. W becomes M when inverted; M, A, T and Y are not symmetric top to bottom.'))

# MC34 鏡沿自身平面滑動
sl = 20
L_ = nl()
Q.append(mc(2,
    r'一個花瓶放在一面很闊的豎直平面鏡前。把平面鏡沿着鏡面本身的方向（向左）滑動 %d cm，鏡面仍在同一平面上。花瓶的像移動了多少？' % sl,
    r'A vase is placed in front of a very wide vertical plane mirror. The mirror is slid %d cm sideways (to the left) within its own plane, so the mirror surface stays in the same plane. How far does the image of the vase move?' % sl,
    '0', ['%d cm' % sl, '%d cm' % (2 * sl), '%d cm' % (sl // 2)], L_,
    r'像的位置只由鏡面所在的平面決定。鏡在自身平面內滑動，鏡面所在平面不變，物距不變，像也不移動。',
    r'The image position depends only on the plane of the mirror. Sliding the mirror within its own plane does not change that plane or the object distance, so the image does not move.'))

# MC35 點光源的反射光線
L_ = nl()
Q.append(mc(2,
    r'一個點光源放在一塊平面鏡前，向鏡發出光線。下列哪一項正確描述反射光線？',
    r'A point source of light is placed in front of a plane mirror and sends rays to the mirror. Which of the following correctly describes the reflected rays?',
    ('反射光線互相散開，它們的延長線在鏡後相交於像點', 'The reflected rays diverge and their backward extensions meet at the image point behind the mirror.'),
    [('反射光線穿過鏡面，在鏡後真正相交於像點', 'The reflected rays pass through the mirror and actually meet at the image point behind it.'),
     ('反射光線互相平行', 'The reflected rays are parallel to each other.'),
     ('反射光線會聚於鏡前的一點', 'The reflected rays converge to a point in front of the mirror.')], L_,
    r'各條光線遵守反射定律，反射後仍互相散開；把它們向鏡後延長，延長線相交於像點，所以像是虛像。光不會穿過鏡面。',
    r'Each ray obeys the law of reflection and the reflected rays still diverge. Extended backwards behind the mirror, they meet at the image point, so the image is virtual. Light does not pass through the mirror.'))

# MC36 物體移近 2 s 後
d0, dx, tt = 50, 10, 2
L_ = nl()
Q.append(mc(2,
    r'一個小球起初在一塊豎直平面鏡前 %d cm，在 %d s 內垂直向鏡滾近 %d cm。這時小球與它的像相距多遠？' % (d0, tt, dx),
    r'A small ball is initially %d cm in front of a vertical plane mirror. In %d s it rolls %d cm perpendicularly towards the mirror. How far is the ball from its image now?' % (d0, tt, dx),
    '%d cm' % (2 * (d0 - dx)), ['%d cm' % (2 * d0 - dx), '%d cm' % (d0 - dx), '%d cm' % (2 * d0 - 4 * dx)], L_,
    r'小球離鏡 $%d-%d=%d$ cm，像在鏡後 %d cm，相距 %d cm。%d cm 漏了像也移近；%d cm 是小球與鏡的距離；%d cm 把移近的距離多計了一倍。' % (d0, dx, d0 - dx, d0 - dx, 2 * (d0 - dx), 2 * d0 - dx, d0 - dx, 2 * d0 - 4 * dx),
    r'The ball is $%d-%d=%d$ cm from the mirror and the image is %d cm behind it, so they are %d cm apart. %d cm ignores the image moving closer; %d cm is the ball-to-mirror distance; %d cm doubles the approach once too often.' % (d0, dx, d0 - dx, d0 - dx, 2 * (d0 - dx), 2 * d0 - dx, d0 - dx, 2 * d0 - 4 * dx)))

# MC40 店舖鏡牆
depth, x = 4.0, 0.5
L_ = nl()
Q.append(mc(2,
    r'一間小店深 %s m，後牆整面是平面鏡。一名顧客站在店內，離入口的牆 %s m。他在鏡中看見入口的牆的像，像與他相距多遠？' % (sf(depth, 2), sf(x, 1)),
    r'A small shop is %s m deep and its whole back wall is a plane mirror. A customer stands inside, %s m from the entrance wall. He sees the image of the entrance wall in the mirror. How far is this image from him?' % (sf(depth, 2), sf(x, 1)),
    sf(2 * depth - x, 2) + ' m', [sf(2 * depth, 2) + ' m', sf(2 * (depth - x), 2) + ' m', sf(depth - x, 2) + ' m'], L_,
    r'顧客離鏡 $%s-%s=%s$ m；入口的牆離鏡 %s m，它的像在鏡後 %s m。所以距離 $=%s+%s=%s$ m。%s m 是入口牆與它的像的距離；%s m 是顧客與自己的像的距離；%s m 是顧客與鏡的距離。' % (
        sf(depth, 2), sf(x, 1), sf(depth - x, 2), sf(depth, 2), sf(depth, 2), sf(depth - x, 2), sf(depth, 2), sf(2 * depth - x, 2), sf(2 * depth, 2), sf(2 * (depth - x), 2), sf(depth - x, 2)),
    r'The customer is $%s-%s=%s$ m from the mirror; the entrance wall is %s m from the mirror, so its image is %s m behind it. Distance $=%s+%s=%s$ m. %s m is the wall-to-image distance; %s m is the customer-to-own-image distance; %s m is the customer-to-mirror distance.' % (
        sf(depth, 2), sf(x, 1), sf(depth - x, 2), sf(depth, 2), sf(depth, 2), sf(depth - x, 2), sf(depth, 2), sf(2 * depth - x, 2), sf(2 * depth, 2), sf(2 * (depth - x), 2), sf(depth - x, 2))))

# MC44 遮住半塊鏡
L_ = nl()
Q.append(mc(2,
    r'一個玩具機械人放在一塊平面鏡前，在鏡中形成像。用一張卡紙遮住平面鏡的下半部。下列哪一項正確？',
    r'A toy robot is placed in front of a plane mirror and an image is formed. The lower half of the mirror is then covered with a card. Which of the following is correct?',
    ('像的位置和大小都不變', 'The position and size of the image are unchanged.'),
    [('像的高度減至原來的一半', 'The height of the image is halved.'),
     ('像移到鏡面上', 'The image moves to the mirror surface.'),
     ('像變成實像', 'The image becomes real.')], L_,
    r'像的位置及大小只由物體與鏡面所在的平面決定，遮住部分鏡面不會改變像的位置或大小；只是反射的光較少，眼睛能看見像的範圍亦較小。',
    r'The position and size of the image depend only on the object and the plane of the mirror. Covering part of the mirror does not change them; less light is reflected and the range of positions from which the image can be seen is smaller.'))

# MC50 燈在人身後
dpm, lb, wk = 2.0, 1.2, 0.5
L_ = nl()
new = (dpm - wk) + (dpm + lb)
Q.append(mc(2,
    r'一名學生站在一塊豎直平面鏡前 %s m，一盞燈在她正後方 %s m（離鏡更遠）。她垂直向鏡走近 %s m，燈保持不動。這時燈的像與她相距多遠？' % (sf(dpm, 2), sf(lb, 2), sf(wk, 1)),
    r'A student stands %s m in front of a vertical plane mirror and a lamp is %s m directly behind her (farther from the mirror). She walks %s m perpendicularly towards the mirror while the lamp stays fixed. How far is the image of the lamp from her now?' % (sf(dpm, 2), sf(lb, 2), sf(wk, 1)),
    sf(new, 2) + ' m', [sf(new - wk, 2) + ' m', sf(2 * dpm + lb, 2) + ' m', sf(2 * (dpm - wk), 2) + ' m'], L_,
    r'燈離鏡 $%s+%s=%s$ m，燈的像在鏡後 %s m；她離鏡 $%s-%s=%s$ m。距離 $=%s+%s=%s$ m。%s m 誤以為燈的像也移近；%s m 是移動前的距離；%s m 是她與自己的像的距離。' % (
        sf(dpm, 2), sf(lb, 2), sf(dpm + lb, 2), sf(dpm + lb, 2), sf(dpm, 2), sf(wk, 1), sf(dpm - wk, 2), sf(dpm - wk, 2), sf(dpm + lb, 2), sf(new, 2), sf(new - wk, 2), sf(2 * dpm + lb, 2), sf(2 * (dpm - wk), 2)),
    r'The lamp is $%s+%s=%s$ m from the mirror, so its image is %s m behind it; she is $%s-%s=%s$ m from the mirror. Distance $=%s+%s=%s$ m. %s m wrongly lets the lamp’s image move too; %s m is the original distance; %s m is the distance to her own image.' % (
        sf(dpm, 2), sf(lb, 2), sf(dpm + lb, 2), sf(dpm + lb, 2), sf(dpm, 2), sf(wk, 1), sf(dpm - wk, 2), sf(dpm - wk, 2), sf(dpm + lb, 2), sf(new, 2), sf(new - wk, 2), sf(2 * dpm + lb, 2), sf(2 * (dpm - wk), 2))))

# MC55 玻璃窗：燈的像與樹重合
de, bl = 1.5, 0.8
dl = de + bl
L_ = nl()
Q.append(mc(2,
    r'晚上，室內的燈亮着，一扇豎直的玻璃窗可視為一塊平面鏡。一名學生站在窗前 %s m，一盞小燈在她正後方 %s m。她看見燈的像剛好與窗外的一棵樹重疊，而且她左右移動頭部時，像與樹仍然重疊。她與樹相距多遠？' % (sf(de, 2), sf(bl, 1)),
    r'At night with the room light on, a vertical glass window can be regarded as a plane mirror. A student stands %s m in front of the window and a small lamp is %s m directly behind her. She sees the image of the lamp exactly at a tree outside, and the image and the tree stay together when she moves her head sideways. How far is she from the tree?' % (sf(de, 2), sf(bl, 1)),
    sf(de + dl, 2) + ' m', [sf(dl, 2) + ' m', sf(bl + dl, 2) + ' m', sf(2 * dl, 2) + ' m'], L_,
    r'移動頭部時像與樹不分開（沒有視差），表示燈的像就在樹的位置。燈離窗 $%s+%s=%s$ m，像在窗外 %s m，所以樹離窗 %s m，與學生相距 $%s+%s=%s$ m。%s m 是樹與窗的距離；%s m 是燈與樹的距離；%s m 是燈與它的像的距離。' % (
        sf(de, 2), sf(bl, 1), sf(dl, 2), sf(dl, 2), sf(dl, 2), sf(de, 2), sf(dl, 2), sf(de + dl, 2), sf(dl, 2), sf(bl + dl, 2), sf(2 * dl, 2)),
    r'No relative movement (no parallax) when she moves her head means the image of the lamp is at the tree. The lamp is $%s+%s=%s$ m from the window, so its image is %s m outside, and the tree is %s m from the window and $%s+%s=%s$ m from the student. %s m is the tree-to-window distance; %s m is the lamp-to-tree distance; %s m is the lamp-to-image distance.' % (
        sf(de, 2), sf(bl, 1), sf(dl, 2), sf(dl, 2), sf(dl, 2), sf(de, 2), sf(dl, 2), sf(de + dl, 2), sf(dl, 2), sf(bl + dl, 2), sf(2 * dl, 2))))

# MC57 移近 0.4 m 的判斷
dd = 0.4
L_ = nl()
Q.append(mc(2,
    r'一名學生垂直向一塊固定的豎直平面鏡走近 %s m。下列哪些陳述正確？\\(1) 她的像向鏡移近了 %s m。\\(2) 她與像之間的距離減少了 %s m。\\(3) 她的像變大了。' % (sf(dd, 1), sf(dd, 1), sf(2 * dd, 1)),
    r'A student walks %s m perpendicularly towards a fixed vertical plane mirror. Which of the following statements are correct?\\(1) Her image moves %s m closer to the mirror.\\(2) The distance between her and her image decreases by %s m.\\(3) Her image becomes larger.' % (sf(dd, 1), sf(dd, 1), sf(2 * dd, 1)),
    st('12'), [st('1'), st('2'), st('123')], L_,
    r'像距等於物距：物距減少 %s m，像距也減少 %s m，兩者距離共減少 %s m。像永遠與物體等大，(3) 錯。' % (sf(dd, 1), sf(dd, 1), sf(2 * dd, 1)),
    r'Image distance equals object distance: both decrease by %s m, so their separation decreases by %s m. The image is always the same size as the object, so (3) is wrong.' % (sf(dd, 1), sf(2 * dd, 1))))

# MC58 坐標
L_ = nl()
Q.append(mc(2,
    r'在一張坐標紙上，一塊平面鏡豎立在直線 $x=3.0$ cm 上，鏡面向着原點。一個點物體在 $(1.0\text{ cm},\,2.0\text{ cm})$。像的坐標是甚麼？',
    r'On a sheet of graph paper, a plane mirror stands along the line $x=3.0$ cm, facing the origin. A point object is at $(1.0\text{ cm},\,2.0\text{ cm})$. What are the coordinates of the image?',
    r'$(5.0\text{ cm},\,2.0\text{ cm})$', [r'$(-1.0\text{ cm},\,2.0\text{ cm})$', r'$(5.0\text{ cm},\,-2.0\text{ cm})$', r'$(3.0\text{ cm},\,2.0\text{ cm})$'], L_,
    r'物體離鏡 $3.0-1.0=2.0$ cm，像在鏡後 2.0 cm，$x=3.0+2.0=5.0$ cm；像在垂直於鏡面的直線上，$y$ 坐標不變，仍是 2.0 cm。$(-1.0,\,2.0)$ 是以 $y$ 軸為鏡；$(5.0,\,-2.0)$ 錯把 $y$ 也倒轉；$(3.0,\,2.0)$ 在鏡面上。',
    r'The object is $3.0-1.0=2.0$ cm from the mirror, so the image is 2.0 cm behind it at $x=3.0+2.0=5.0$ cm. The image lies on the line perpendicular to the mirror, so $y$ stays at 2.0 cm. $(-1.0,\,2.0)$ uses the $y$-axis as the mirror; $(5.0,\,-2.0)$ wrongly inverts $y$ too; $(3.0,\,2.0)$ is on the mirror.'))

# MC59 地上的鏡：天花燈
hl, he = 2.8, 1.6
L_ = nl()
Q.append(mc(2,
    r'一塊平面鏡平放在地上，天花板上的一盞燈在鏡的正上方，離地 %s m。一名學生的眼睛在燈的正下方附近、離地 %s m，望向鏡中燈的像。燈的像在學生眼睛下方多深？' % (sf(hl, 2), sf(he, 2)),
    r'A plane mirror lies flat on the floor. A lamp on the ceiling is directly above the mirror, %s m above the floor. A student’s eye, close to the vertical line below the lamp, is %s m above the floor and looks at the image of the lamp in the mirror. How far below the eye is the image of the lamp?' % (sf(hl, 2), sf(he, 2)),
    sf(he + hl, 2) + ' m', [sf(hl - he, 2) + ' m', sf(hl, 2) + ' m', sf(2 * hl, 2) + ' m'], L_,
    r'燈的像在地面（鏡面）下 %s m，眼睛在地面上 %s m，所以像在眼睛下方 $%s+%s=%s$ m。%s m 把兩個高度相減；%s m 是像在鏡下的深度；%s m 是燈與它的像的距離。' % (sf(hl, 2), sf(he, 2), sf(he, 2), sf(hl, 2), sf(he + hl, 2), sf(hl - he, 2), sf(hl, 2), sf(2 * hl, 2)),
    r'The image of the lamp is %s m below the floor (mirror) and the eye is %s m above it, so the image is $%s+%s=%s$ m below the eye. %s m subtracts the heights; %s m is the depth of the image below the mirror; %s m is the lamp-to-image distance.' % (sf(hl, 2), sf(he, 2), sf(he, 2), sf(hl, 2), sf(he + hl, 2), sf(hl - he, 2), sf(hl, 2), sf(2 * hl, 2))))

# ---------- 難 ----------
# MC25 斜向走：像相對地面的速率
v, ang = 1.4, 40
L_ = nl()
Q.append(mc(3,
    r'一名學生以 %s %s 沿一條與鏡面成 $%d^\circ$ 的直線，斜向走近一塊固定的豎直平面鏡。她的像相對於地面的速率是多少？' % (sf(v, 2), MS, ang),
    r'A student walks at %s %s towards a fixed vertical plane mirror along a straight line at $%d^\circ$ to the mirror surface. What is the speed of her image relative to the ground?' % (sf(v, 2), MS, ang),
    sf(v, 2) + ' ' + MS, [sf(2 * v, 2) + ' ' + MS, sf(v * math.sin(math.radians(ang)), 2) + ' ' + MS, sf(2 * v * math.cos(math.radians(ang)), 3) + ' ' + MS], L_,
    r'垂直於鏡面的分量 $%s\sin%d^\circ$ 及平行於鏡面的分量 $%s\cos%d^\circ$ 的大小在像中都不變（垂直分量方向相反），所以像的速率仍是 %s %s。%s %s 把整個速度加倍；%s %s 只計垂直分量；%s %s 錯用 cos 並加倍。' % (
        sf(v, 2), ang, sf(v, 2), ang, sf(v, 2), MS, sf(2 * v, 2), MS, sf(v * math.sin(math.radians(ang)), 2), MS, sf(2 * v * math.cos(math.radians(ang)), 3), MS),
    r'The component perpendicular to the mirror, $%s\sin%d^\circ$, and the component parallel to it, $%s\cos%d^\circ$, keep their sizes for the image (only the perpendicular one reverses direction), so the image speed is still %s %s. %s %s doubles the whole velocity; %s %s uses only the perpendicular component; %s %s wrongly uses cos and doubles it.' % (
        sf(v, 2), ang, sf(v, 2), ang, sf(v, 2), MS, sf(2 * v, 2), MS, sf(v * math.sin(math.radians(ang)), 2), MS, sf(2 * v * math.cos(math.radians(ang)), 3), MS)))

# MC32 人走近、鏡移離
vp, vm = 1.2, 0.5
rate = 2 * (vp - vm)
L_ = nl()
Q.append(mc(3,
    r'一名學生以 %s %s 垂直走向一塊豎直平面鏡，同時平面鏡（放在小車上）以 %s %s 沿同一直線移離學生。學生與她的像之間的距離以甚麼速率減少？' % (sf(vp, 2), MS, sf(vm, 1), MS),
    r'A student walks perpendicularly towards a vertical plane mirror at %s %s, while the mirror (on a trolley) moves away from her along the same line at %s %s. At what rate does the distance between the student and her image decrease?' % (sf(vp, 2), MS, sf(vm, 1), MS),
    sf(rate, 2) + ' ' + MS, [sf(2 * (vp + vm), 2) + ' ' + MS, sf(vp - vm, 1) + ' ' + MS, sf(2 * vp, 2) + ' ' + MS], L_,
    r'學生相對鏡以 $%s-%s=%s$ %s 走近，物距以此速率減少，像距亦然，所以物像距離減少的速率 $=2\times%s=%s$ %s。%s %s 錯把兩個速率相加；%s %s 漏了乘 2；%s %s 漏了鏡的移動。' % (
        sf(vp, 2), sf(vm, 1), sf(vp - vm, 1), MS, sf(vp - vm, 1), sf(rate, 2), MS, sf(2 * (vp + vm), 2), MS, sf(vp - vm, 1), MS, sf(2 * vp, 2), MS),
    r'Relative to the mirror the student approaches at $%s-%s=%s$ %s, so the object distance and the image distance both decrease at this rate, and the separation decreases at $2\times%s=%s$ %s. %s %s adds the speeds; %s %s forgets the factor 2; %s %s ignores the mirror’s motion.' % (
        sf(vp, 2), sf(vm, 1), sf(vp - vm, 1), MS, sf(vp - vm, 1), sf(rate, 2), MS, sf(2 * (vp + vm), 2), MS, sf(vp - vm, 1), MS, sf(2 * vp, 2), MS)))

# MC42 甲與乙的像（畢氏定理）
a_, b_, sep = 1.0, 2.0, 1.5
dist = math.hypot(sep, a_ + b_)


def twofig(L, a_lab, b_lab, sep_lab, a_, b_, sep, kx=1.8, ky=1.0, names=('A', 'B')):
    t = LAB[L]
    ya, yb = 0.3, 0.3 - sep * ky
    xa, xb = -a_ * kx, -b_ * kx
    b = PIC + mir(0, yb - 0.7, 0, ya + 0.7, -1) + r'\node[above] at (0,%.3f) {%s};' % (ya + 0.75, t['mirror'])
    b += dot(xa, ya, names[0], 'left') + dot(xb, yb, names[1], 'left')
    b += r'\draw[gray,dashed] (%.3f,%.3f) -- (0,%.3f) (%.3f,%.3f) -- (0,%.3f);' % (xa, ya, ya, xb, yb, yb)
    b += r'\node[above,inner sep=2pt] at (%.3f,%.3f) {%s};' % (xa / 2, ya, a_lab)
    b += r'\node[above,inner sep=2pt] at (%.3f,%.3f) {%s};' % (xb / 2, yb, b_lab)
    b += r'\draw[gray] (0.3,%.3f) -- (0.95,%.3f) (0.3,%.3f) -- (0.95,%.3f);' % (ya, ya, yb, yb)
    b += dimv(0.8, yb, ya, sep_lab)
    return b + END


L_ = nl()
Q.append(mc(3,
    r'下圖為俯視圖（不按比例）。兩名學生 A 和 B 站在一塊豎直平面鏡前，A 離鏡 %s m，B 離鏡 %s m，兩人沿與鏡面平行的方向相距 %s m。A 看見 B 的像，B 的像與 A 相距多遠？' % (sf(a_, 2), sf(b_, 2), sf(sep, 2)),
    r'The figure shows a top view (not to scale). Two students A and B stand in front of a vertical plane mirror. A is %s m from the mirror and B is %s m from it; they are %s m apart in the direction parallel to the mirror. A sees the image of B. How far is the image of B from A?' % (sf(a_, 2), sf(b_, 2), sf(sep, 2)),
    sf(dist, 3) + ' m', [sf(math.hypot(sep, b_ - a_), 3) + ' m', sf(sep + a_ + b_, 2) + ' m', sf(math.hypot(sep, 2 * b_), 3) + ' m'], L_,
    r'B 的像在鏡後 %s m，與 A 垂直於鏡面方向相距 $%s+%s=%s$ m，平行方向相距 %s m。距離 $=\sqrt{%s^2+%s^2}=%s$ m。%s m 是 A 與 B 本人的距離；%s m 把兩個分量直接相加；%s m 用了 B 與它的像的距離。' % (
        sf(b_, 2), sf(a_, 2), sf(b_, 2), sf(a_ + b_, 2), sf(sep, 2), sf(a_ + b_, 2), sf(sep, 2), sf(dist, 3), sf(math.hypot(sep, b_ - a_), 3), sf(sep + a_ + b_, 2), sf(math.hypot(sep, 2 * b_), 3)),
    r'The image of B is %s m behind the mirror, so it is $%s+%s=%s$ m from A perpendicular to the mirror and %s m parallel to it. Distance $=\sqrt{%s^2+%s^2}=%s$ m. %s m is the distance between A and B themselves; %s m adds the components directly; %s m uses the distance between B and its image.' % (
        sf(b_, 2), sf(a_, 2), sf(b_, 2), sf(a_ + b_, 2), sf(sep, 2), sf(a_ + b_, 2), sf(sep, 2), sf(dist, 3), sf(math.hypot(sep, b_ - a_), 3), sf(sep + a_ + b_, 2), sf(math.hypot(sep, 2 * b_), 3)),
    **figs(twofig, '%s m' % sf(a_, 2), '%s m' % sf(b_, 2), '%s m' % sf(sep, 2), a_, b_, sep, 1.8, 1.0)))

# MC45 斜向移動：像相對物體的速率
v, ang = 2.0, 45
rel = 2 * v * math.sin(math.radians(ang))
L_ = nl()
Q.append(mc(3,
    r'一個遙控車以 %s %s 沿一條與鏡面成 $%d^\circ$ 的直線，斜向駛近一塊固定的豎直平面鏡。遙控車的像相對於遙控車的速率是多少？' % (sf(v, 2), MS, ang),
    r'A remote-controlled car moves at %s %s towards a fixed vertical plane mirror along a straight line at $%d^\circ$ to the mirror surface. What is the speed of the image of the car relative to the car?' % (sf(v, 2), MS, ang),
    sf(rel, 3) + ' ' + MS, [sf(2 * v, 2) + ' ' + MS, sf(v, 2) + ' ' + MS, sf(v * math.sin(math.radians(ang)), 3) + ' ' + MS], L_,
    r'平行於鏡面的分量，車與像相同，相對抵消；垂直於鏡面的分量 $%s\sin%d^\circ=%s$ %s，車與像方向相反，相對速率 $=2\times%s=%s$ %s。%s %s 把整個速度加倍；%s %s 是像相對地面的速率；%s %s 漏了乘 2。' % (
        sf(v, 2), ang, sf(v * math.sin(math.radians(ang)), 3), MS, sf(v * math.sin(math.radians(ang)), 3), sf(rel, 3), MS, sf(2 * v, 2), MS, sf(v, 2), MS, sf(v * math.sin(math.radians(ang)), 3), MS),
    r'The components parallel to the mirror are the same for the car and the image and cancel. The perpendicular components, $%s\sin%d^\circ=%s$ %s, are opposite, so the relative speed is $2\times%s=%s$ %s. %s %s doubles the whole velocity; %s %s is the image speed relative to the ground; %s %s forgets the factor 2.' % (
        sf(v, 2), ang, sf(v * math.sin(math.radians(ang)), 3), MS, sf(v * math.sin(math.radians(ang)), 3), sf(rel, 3), MS, sf(2 * v, 2), MS, sf(v, 2), MS, sf(v * math.sin(math.radians(ang)), 3), MS)))

# MC46 斜放鏡：物體水平移動，像怎樣移動
L_ = nl()
# 鏡沿 y = x；水平移動：P1(5,2) → P2(8,2)；像 (2,5) → (2,8)
Q.append(mc(3,
    r'下圖繪於方格上，以 O 為原點。一塊平面鏡沿直線 $y=x$ 放置。一個點物體由 P$_1$ 沿 $+x$ 方向移動 3 格到達 P$_2$。物體的像怎樣移動？',
    r'The figure is drawn on a square grid with origin O. A plane mirror lies along the line $y=x$. A point object moves 3 squares in the $+x$ direction from P$_1$ to P$_2$. How does the image of the object move?',
    ('沿 $+y$ 方向移動 3 格', '3 squares in the $+y$ direction'),
    [('沿 $+x$ 方向移動 3 格', '3 squares in the $+x$ direction'),
     ('沿 $-x$ 方向移動 3 格', '3 squares in the $-x$ direction'),
     ('沿 $-y$ 方向移動 3 格', '3 squares in the $-y$ direction')], L_,
    r'對直線 $y=x$ 反射時，點 $(a,b)$ 的像在 $(b,a)$。P$_1(5,2)$ 的像在 $(2,5)$，P$_2(8,2)$ 的像在 $(2,8)$，所以像沿 $+y$ 方向移動 3 格。若誤當鏡為豎直或水平，便會得出其他答案。',
    r'Reflection in the line $y=x$ takes point $(a,b)$ to $(b,a)$. The image of P$_1(5,2)$ is at $(2,5)$ and that of P$_2(8,2)$ is at $(2,8)$, so the image moves 3 squares in the $+y$ direction. Treating the mirror as vertical or horizontal gives the other answers.',
    **figs(gridfig, 9, 9, (0, 0, 9, 9, 1), [(5, 2, 'P$_1$', 'below', 'dot'), (8, 2, 'P$_2$', 'below', 'dot')], segs=[], axes=True)))

# MC49 鏡沿斜方向推動
dm, ang = 0.60, 60
perp = dm * math.sin(math.radians(ang))
L_ = nl()
Q.append(mc(3,
    r'一個人站着不動，面向一塊放在小車上的豎直平面鏡。小車把平面鏡沿一條與鏡面成 $%d^\circ$ 的直線推近他 %s m，鏡面保持與原來平行。他的像移動了多遠？' % (ang, sf(dm, 2)),
    r'A man stands still facing a vertical plane mirror mounted on a trolley. The trolley pushes the mirror %s m towards him along a straight line at $%d^\circ$ to the mirror surface, with the mirror staying parallel to its original position. How far does his image move?' % (sf(dm, 2), ang),
    sf(2 * perp, 3) + ' m', [sf(2 * dm, 3) + ' m', sf(perp, 3) + ' m', sf(2 * dm * math.cos(math.radians(ang)), 3) + ' m'], L_,
    r'只有垂直於鏡面的位移會改變鏡面所在的平面：$%s\sin%d^\circ=%s$ m。物距減少 %s m，像距也減少 %s m，像相對地面移近 $2\times%s=%s$ m。%s m 把整個位移加倍；%s m 漏了乘 2；%s m 錯用 cos。' % (
        sf(dm, 2), ang, sf(perp, 3), sf(perp, 3), sf(perp, 3), sf(perp, 3), sf(2 * perp, 3), sf(2 * dm, 3), sf(perp, 3), sf(2 * dm * math.cos(math.radians(ang)), 3)),
    r'Only the displacement perpendicular to the mirror changes the plane of the mirror: $%s\sin%d^\circ=%s$ m. The object distance and the image distance both decrease by %s m, so the image moves $2\times%s=%s$ m towards him relative to the ground. %s m doubles the whole displacement; %s m forgets the factor 2; %s m wrongly uses cos.' % (
        sf(dm, 2), ang, sf(perp, 3), sf(perp, 3), sf(perp, 3), sf(2 * perp, 3), sf(2 * dm, 3), sf(perp, 3), sf(2 * dm * math.cos(math.radians(ang)), 3))))

# MC51 物體及鏡同時移動的判斷
L_ = nl()
Q.append(mc(3,
    r'一個物體以速率 $v$ 垂直移向一塊豎直平面鏡，同時平面鏡以速率 $u$ 沿同一直線移向物體（兩者相對地面）。下列哪些陳述正確？\\(1) 像相對地面的速率是 $2u+v$。\\(2) 物體與像互相接近的速率是 $2(u+v)$。\\(3) 像相對平面鏡的速率是 $2(u+v)$。',
    r'An object moves perpendicularly towards a vertical plane mirror at speed $v$, while the mirror moves towards the object along the same line at speed $u$ (both relative to the ground). Which of the following statements are correct?\\(1) The speed of the image relative to the ground is $2u+v$.\\(2) The object and the image approach each other at $2(u+v)$.\\(3) The speed of the image relative to the mirror is $2(u+v)$.',
    st('12'), [st('2'), st('23'), st('123')], L_,
    r'物體相對鏡以 $u+v$ 走近，所以像相對鏡亦以 $u+v$ 走近鏡面，(3) 錯。像相對鏡的速度與鏡的速度 $u$ 同向（都向物體），像相對地面速率 $=(u+v)+u=2u+v$，(1) 正確。物像距離 $=2\times$物距，以 $2(u+v)$ 減少，(2) 正確。',
    r'Relative to the mirror the object approaches at $u+v$, so relative to the mirror the image also approaches at $u+v$: (3) is wrong. That relative velocity and the mirror’s velocity $u$ are both towards the object, so the image speed relative to the ground is $(u+v)+u=2u+v$: (1) is correct. The object-image distance is twice the object distance, decreasing at $2(u+v)$: (2) is correct.'))

# MC53 朋友看跑步者的像
vr, df = 3.0, 2.0
L_ = nl()
Q.append(mc(3,
    r'一名學生站在一塊豎直的大平面鏡前 %s m，靜止不動。她的同學在她身旁（兩人之間的距離可略去不計）以 %s %s 垂直跑向平面鏡。同學的像與這名學生之間的距離以甚麼速率改變？' % (sf(df, 2), sf(vr, 2), MS),
    r'A student stands still %s m in front of a large vertical plane mirror. Her classmate, right beside her (the distance between them can be neglected), runs perpendicularly towards the mirror at %s %s. At what rate does the distance between the classmate’s image and the student change?' % (sf(df, 2), sf(vr, 2), MS),
    ('以 %s %s 減少' % (sf(vr, 2), MS), 'decreases at %s %s' % (sf(vr, 2), MS)),
    [('以 %s %s 減少' % (sf(2 * vr, 2), MS), 'decreases at %s %s' % (sf(2 * vr, 2), MS)),
     ('以 %s %s 增加' % (sf(vr, 2), MS), 'increases at %s %s' % (sf(vr, 2), MS)),
     ('不變', 'stays constant')], L_,
    r'同學走近鏡時，他的像亦以 %s %s 由鏡後走近鏡面，即走近這名學生（學生在鏡前，像在鏡後）。學生靜止，所以兩者距離以 %s %s 減少。%s %s 是同學與他自己的像接近的速率。' % (sf(vr, 2), MS, sf(vr, 2), MS, sf(2 * vr, 2), MS),
    r'As the classmate approaches the mirror, his image approaches the mirror from behind at %s %s, i.e. towards the student (she is in front, the image is behind). She is at rest, so the distance decreases at %s %s. %s %s is the rate at which the classmate and his own image approach each other.' % (sf(vr, 2), MS, sf(vr, 2), MS, sf(2 * vr, 2), MS)))

# MC60 兩者同時移近：多久後距離為某值
d0, vo, vm, target = 1.2, 0.2, 0.1, 0.6
tt = (2 * d0 - target) / (2 * (vo + vm))
L_ = nl()
Q.append(mc(3,
    r'一個玩具起初在一塊豎直平面鏡前 %s m。玩具以 %s %s 垂直移向平面鏡，同時平面鏡以 %s %s 沿同一直線移向玩具。經過多少時間後，玩具與它的像相距 %s m？' % (sf(d0, 2), sf(vo, 1), MS, sf(vm, 1), MS, sf(target, 1)),
    r'A toy is initially %s m in front of a vertical plane mirror. The toy moves perpendicularly towards the mirror at %s %s while the mirror moves towards the toy along the same line at %s %s. After how long is the toy %s m from its image?' % (sf(d0, 2), sf(vo, 1), MS, sf(vm, 1), MS, sf(target, 1)),
    sf(tt, 2) + ' s', [sf((2 * d0 - target) / (vo + vm), 2) + ' s', sf(2 * d0 / (2 * (vo + vm)), 2) + ' s', sf((d0 - target) / (vo + vm), 2) + ' s'], L_,
    r'起初物像距離 $=2\times%s=%s$ m，以 $2(%s+%s)=%s$ %s 減少。$t=\dfrac{%s-%s}{%s}=%s$ s。%s s 漏了乘 2；%s s 忘記減去 %s m；%s s 把 %s m 當作物距。' % (
        sf(d0, 2), sf(2 * d0, 2), sf(vo, 1), sf(vm, 1), sf(2 * (vo + vm), 1), MS, sf(2 * d0, 2), sf(target, 1), sf(2 * (vo + vm), 1), sf(tt, 2),
        sf((2 * d0 - target) / (vo + vm), 2), sf(2 * d0 / (2 * (vo + vm)), 2), sf(target, 1), sf((d0 - target) / (vo + vm), 2), sf(target, 1)),
    r'Initially the toy-image distance is $2\times%s=%s$ m and it decreases at $2(%s+%s)=%s$ %s. $t=\dfrac{%s-%s}{%s}=%s$ s. %s s forgets the factor 2; %s s forgets to subtract %s m; %s s treats %s m as the object distance.' % (
        sf(d0, 2), sf(2 * d0, 2), sf(vo, 1), sf(vm, 1), sf(2 * (vo + vm), 1), MS, sf(2 * d0, 2), sf(target, 1), sf(2 * (vo + vm), 1), sf(tt, 2),
        sf((2 * d0 - target) / (vo + vm), 2), sf(2 * d0 / (2 * (vo + vm)), 2), sf(target, 1), sf((d0 - target) / (vo + vm), 2), sf(target, 1))))
assert sf(tt, 2) == '3.0'

# MC61 鏡移離、人移近同樣距離
d0, m_ = 1.0, 0.5
L_ = nl()
Q.append(mc(3,
    r'一名學生站在一塊豎直平面鏡前 %s m。把平面鏡向後移離她 %s m，然後她向鏡走近 %s m。現在她與自己的像相距多遠？' % (sf(d0, 2), sf(m_, 1), sf(m_, 1)),
    r'A student stands %s m in front of a vertical plane mirror. The mirror is moved %s m away from her, and she then walks %s m towards the mirror. How far is she from her image now?' % (sf(d0, 2), sf(m_, 1), sf(m_, 1)),
    sf(2 * d0, 2) + ' m', [sf(2 * d0 + 2 * m_, 2) + ' m', sf(d0, 2) + ' m', sf(2 * (d0 + 2 * m_), 2) + ' m'], L_,
    r'最後她離鏡 $%s+%s-%s=%s$ m，與像相距 $2\times%s=%s$ m，與原來相同。%s m 只計鏡移動的效果；%s m 是她與鏡的距離；%s m 把她走近誤當作離鏡更遠。' % (
        sf(d0, 2), sf(m_, 1), sf(m_, 1), sf(d0, 2), sf(d0, 2), sf(2 * d0, 2), sf(2 * d0 + 2 * m_, 2), sf(d0, 2), sf(2 * (d0 + 2 * m_), 2)),
    r'Finally she is $%s+%s-%s=%s$ m from the mirror, so she is $2\times%s=%s$ m from her image, the same as at first. %s m counts only the mirror’s movement; %s m is her distance from the mirror; %s m treats her walk as moving farther away.' % (
        sf(d0, 2), sf(m_, 1), sf(m_, 1), sf(d0, 2), sf(d0, 2), sf(2 * d0, 2), sf(2 * d0 + 2 * m_, 2), sf(d0, 2), sf(2 * (d0 + 2 * m_), 2))))

# =====================================================================
# SQ（30）
# =====================================================================
# ---------- 易 ----------
# SQ1 方格：字母 F 的像
Fsegs = [(2, 1, 2, 6, 'solid'), (2, 6, 4, 6, 'solid'), (2, 4, 3.5, 4, 'solid')]
Q.append(sq(1,
    r'下圖繪於方格上，方格每格代表 1 cm。一個 F 形的物體放在一塊豎直平面鏡前（俯視時鏡為圖中粗線）。',
    r'The figure is drawn on a square grid in which each square represents 1 cm. An F-shaped object is placed in front of a vertical plane mirror (the thick line).',
    [P(2, 0, r'在圖上畫出 F 形物體的像。', r'Draw the image of the F-shaped object in the figure.',
       r'像在鏡後：豎線在鏡後 4 格（與鏡相距 4 cm），由底至頂與物體同高；兩條橫線由豎線向左伸出、指向鏡面（左右倒轉），長度分別為 2 格和 1.5 格。位置正確 1，左右倒轉的形狀正確 1。',
       r'The image is behind the mirror: the vertical stroke is 4 squares (4 cm) behind the mirror, with the same height as the object; the two horizontal strokes extend to the left from the vertical stroke, towards the mirror (laterally inverted), 2 and 1.5 squares long. Correct position 1, correctly inverted shape 1.', '1+1'),
     P(2, 2, r'寫出這個像的兩個特點（像距等於物距除外）。', r'State two properties of this image (other than image distance equal to object distance).',
       r'任何兩項：虛像；正立；與物體等大；左右倒轉。每項 1。', r'Any two: virtual; upright; same size as the object; laterally inverted. 1 each.', '1+1'),
     P(1, 1, r'F 形物體豎線的頂端與它的像相距多遠？', r'How far is the top of the vertical stroke of the F-shaped object from its image?',
       r'$4+4=8$ cm。1A', r'$4+4=8$ cm. 1A', '1A')],
    **figs(gridfig, 12, 7, (6, 0.5, 6, 6.5, -1), [], segs=Fsegs)))

# SQ2 文字：人與像的距離
d0, d1 = 1.5, 0.5
Q.append(sq(1,
    r'一名學生站在一塊豎直的穿衣鏡前 %s m。' % sf(d0, 2),
    r'A student stands %s m in front of a vertical dressing mirror.' % sf(d0, 2),
    [P(1, 1, r'她的像在鏡後多遠？', r'How far behind the mirror is her image?',
       r'%s m。1A' % sf(d0, 2), r'%s m. 1A' % sf(d0, 2), '1A'),
     P(2, 2, r'她向鏡走近 %s m。現在她與自己的像相距多遠？' % sf(d1, 1), r'She walks %s m towards the mirror. How far is she from her image now?' % sf(d1, 1),
       r'離鏡 $%s-%s=%s$ m 1M；相距 $2\times%s=%s$ m 1A' % (sf(d0, 2), sf(d1, 1), sf(d0 - d1, 2), sf(d0 - d1, 2), sf(2 * (d0 - d1), 2)),
       r'Distance from mirror $=%s-%s=%s$ m 1M; separation $=2\times%s=%s$ m 1A' % (sf(d0, 2), sf(d1, 1), sf(d0 - d1, 2), sf(d0 - d1, 2), sf(2 * (d0 - d1), 2)), '1M+1A'),
     P(1, 2, r'她說：「我走近鏡子，像便變大了。」她說得對嗎？試加以解釋。', r'She says, "When I walk closer to the mirror, my image becomes larger." Is she correct? Explain.',
       r'不對，平面鏡的像永遠與物體等大（像只是看來較大，因為較近）。1', r'No. A plane mirror image is always the same size as the object (it only looks larger because it is closer). 1', '1')]))

# SQ3 鐘的像
ih, im = 2, 35
ah, am = mirror_time(ih, im)
lh, lm = divmod(ah * 60 + am + 50, 60)
nh, nm = mirror_time(lh, lm)
Q.append(sq(1,
    r'一個鐘面上沒有數字的掛鐘掛在牆上（鐘頂有一個小掛鈎）。下圖顯示一名學生在對面牆上的平面鏡中看見的鐘的像。',
    r'A clock with no numerals on its face hangs on a wall (there is a small hook at the top). The figure shows the image of the clock seen by a student in a plane mirror on the opposite wall.',
    [P(1, 1, r'掛鐘實際顯示的時間是多少？', r'What is the actual time shown by the clock?',
       r'12:00 − %s = %s。1A' % (clk(ih, im), clk(ah, am)), r'12:00 − %s = %s. 1A' % (clk(ih, im), clk(ah, am)), '1A'),
     P(2, 2, r'50 分鐘後，學生在鏡中看見鐘的像顯示甚麼時間？', r'What time will the image of the clock in the mirror show 50 minutes later?',
       r'實際時間 %s 1M；像顯示 12:00 − %s = %s 1A' % (clk(lh, lm), clk(lh, lm), clk(nh, nm)),
       r'Actual time %s 1M; image shows 12:00 − %s = %s 1A' % (clk(lh, lm), clk(lh, lm), clk(nh, nm)), '1M+1A'),
     P(1, 1, r'像中的指針是順時針還是逆時針轉動？', r'Do the hands in the image turn clockwise or anticlockwise?',
       r'逆時針（像左右倒轉）。1', r'Anticlockwise (the image is laterally inverted). 1', '1')],
    **same(clockfig('zh', ih, im))))
assert (ah, am) == (9, 25) and (nh, nm) == (1, 45)


# SQ4 玻璃片與蠟燭實驗
def glassfig(L):
    t = LAB[L]
    b = PIC + r'\draw[line width=1.6pt,gray] (0,-1.6) -- (0,1.6); \node[above] at (0,1.6) {%s};' % t['glass']
    b += r'\draw[thick] (-2.3,-0.2) circle (0.18); \fill (-2.3,-0.2) circle (0.06); \node[below,inner sep=4pt] at (-2.3,-0.38) {%s};' % t['candle']
    b += r'\draw[thick] (2.0,-0.2) circle (0.18); \node[below,inner sep=4pt] at (2.0,-0.38) {%s};' % t['candle2']
    b += r'\draw[thick,-{Stealth[length=2mm]}] (2.0,0.25) -- (2.8,0.25); \draw[thick,-{Stealth[length=2mm]}] (2.0,0.25) -- (1.2,0.25);'
    b += r'\node[above,inner sep=2pt] at (-2.3,1.0) {%s};' % t['eye'] + dot(-2.3, 1.0)
    return b + END


Q.append(sq(1,
    r'下圖為俯視圖。一名學生把一塊薄玻璃片豎立在桌上，在玻璃片前放一枝點燃的蠟燭，再在玻璃片後移動一枝相同但未點燃的蠟燭，以找出點燃的蠟燭的像的位置。',
    r'The figure shows a top view. A student stands a thin glass sheet upright on a table, places a lit candle in front of it, and moves an identical unlit candle behind it to locate the image of the lit candle.',
    [P(1, 2, r'為甚麼用薄玻璃片而不用平面鏡？', r'Why is a thin glass sheet used instead of a plane mirror?',
       r'玻璃片透光，可同時看見像和玻璃片後的蠟燭，以便把蠟燭移到像的位置。1', r'Glass lets light through, so both the image and the candle behind can be seen, allowing the candle to be moved to the image position. 1', '1'),
     P(2, 3, r'怎樣判斷未點燃的蠟燭已放在像的位置？', r'How can the student tell that the unlit candle is at the position of the image?',
       r'從玻璃片前不同位置（左右移動頭部）觀看 1；未點燃的蠟燭看來一直像被點燃，與像重合、沒有相對移動（沒有視差）1。',
       r'View from different positions in front of the sheet (moving the head sideways) 1; the unlit candle always appears lit, coinciding with the image with no relative movement (no parallax) 1.', '1+1'),
     P(2, 2, r'找到像的位置後，學生應量度甚麼？預期結果是甚麼？', r'After locating the image, what should the student measure, and what result is expected?',
       r'量度兩枝蠟燭各自與玻璃片的（垂直）距離 1；兩者相等（像距 = 物距）1。',
       r'Measure the (perpendicular) distance of each candle from the glass sheet 1; they are equal (image distance = object distance) 1.', '1+1')],
    **figs(glassfig)))

# SQ5 虛像
Q.append(sq(1,
    r'一盞小燈放在一塊平面鏡前 40 cm，在鏡中形成像。',
    r'A small lamp is placed 40 cm in front of a plane mirror and forms an image in the mirror.',
    [P(1, 1, r'像在哪裏？', r'Where is the image?', r'鏡後 40 cm（在通過燈而垂直於鏡面的直線上）。1A', r'40 cm behind the mirror (on the line through the lamp perpendicular to the mirror). 1A', '1A'),
     P(2, 2, r'一名學生把一塊白色屏幕放在鏡後像的位置。屏幕上會否出現燈的像？試加以解釋。', r'A student puts a white screen behind the mirror at the position of the image. Will an image of the lamp appear on the screen? Explain.',
       r'不會 1；像是虛像，光線不會真正到達鏡後的像點，只是反射光線看來由該處發出 1。',
       r'No 1. The image is virtual: light does not actually reach the image point behind the mirror; the reflected rays only appear to come from it 1.', '1+1'),
     P(1, 1, r'若燈移至鏡前 60 cm，像與燈相距多遠？', r'If the lamp is moved to 60 cm in front of the mirror, how far is the image from the lamp?',
       r'120 cm。1A', r'120 cm. 1A', '1A')]))

# SQ6 數據表：物距與像距
uu = [6.0, 10.0, 14.0, 18.0, 22.0]
vv = [6.1, 9.8, 14.2, 17.9, 22.1]
Q.append(sq(1,
    r'學生用薄玻璃片及兩枝相同的蠟燭，量度不同物距 $u$ 時的像距 $v$，結果如下表。',
    r'Using a thin glass sheet and two identical candles, a student measured the image distance $v$ for different object distances $u$. The results are shown in the table.',
    [P(1, 1, r'由數據可得出 $u$ 與 $v$ 有甚麼關係？', r'What relationship between $u$ and $v$ can be deduced from the data?',
       r'$v=u$（像距等於物距）。1', r'$v=u$ (image distance equals object distance). 1', '1'),
     P(1, 1, r'若物距為 30.0 cm，預測像距。', r'Predict the image distance when the object distance is 30.0 cm.',
       r'30.0 cm。1A', r'30.0 cm. 1A', '1A'),
     P(1, 2, r'數據中 $v$ 與 $u$ 有少許差異。提出一個可能原因。', r'The values of $v$ differ slightly from $u$. Suggest one possible reason.',
       r'任何一項：判斷蠟燭與像是否重合時有誤差（視差）；量度距離時的讀數誤差；玻璃片有厚度或不是完全豎直。1',
       r'Any one: error in judging when the candle coincides with the image (parallax); reading errors in measuring distance; the glass has thickness or is not exactly vertical. 1', '1')],
    **figs(table, [(('物距 $u$ / cm', 'object distance $u$ / cm'), [dp(x) for x in uu]), (('像距 $v$ / cm', 'image distance $v$ / cm'), [dp(x) for x in vv])])))

# SQ7 舉手與身高
hgt, d = 1.58, 2.0
Q.append(sq(1,
    r'一名高 %s m 的學生站在一塊豎直平面鏡前 %s m，用右手梳頭。' % (sf(hgt, 3), sf(d, 2)),
    r'A student of height %s m stands %s m in front of a vertical plane mirror, combing her hair with her right hand.' % (sf(hgt, 3), sf(d, 2)),
    [P(1, 1, r'她的像有多高？', r'How tall is her image?', r'%s m。1A' % sf(hgt, 3), r'%s m. 1A' % sf(hgt, 3), '1A'),
     P(1, 1, r'像看來用哪一隻手梳頭？', r'With which hand does the image appear to comb its hair?', r'左手。1', r'The left hand. 1', '1'),
     P(1, 1, r'她與自己的像相距多遠？', r'How far is she from her image?', r'%s m。1A' % sf(2 * d, 2), r'%s m. 1A' % sf(2 * d, 2), '1A')]))

# SQ8 方格：兩點的像
Q.append(sq(1,
    r'下圖繪於方格上，方格每格代表 10 cm。P 和 Q 是一塊豎直平面鏡前的兩個點物體。',
    r'The figure is drawn on a square grid in which each square represents 10 cm. P and Q are two point objects in front of a vertical plane mirror.',
    [P(2, 0, r'在圖上標出 P 和 Q 的像 P$^\prime$ 和 Q$^\prime$。', r'Mark the images P$^\prime$ and Q$^\prime$ of P and Q in the figure.',
       r'P$^\prime$ 在鏡後 3 格、與 P 同一水平線；Q$^\prime$ 在鏡後 1 格、與 Q 同一水平線。各 1。',
       r'P$^\prime$ is 3 squares behind the mirror on the same horizontal line as P; Q$^\prime$ is 1 square behind on the same line as Q. 1 each.', '1+1'),
     P(1, 1, r'P 與 P$^\prime$ 相距多遠？', r'How far is P from P$^\prime$?', r'6 格 = 60 cm。1A', r'6 squares = 60 cm. 1A', '1A'),
     P(1, 1, r'P$^\prime$ 與 Q$^\prime$ 相距多遠？', r'How far is P$^\prime$ from Q$^\prime$?',
       r'P 與 Q 的距離 $=\sqrt{2^2+3^2}=\sqrt{13}$ 格，像之間的距離相同：$10\sqrt{13}=%s$ cm。1A' % sf(10 * math.sqrt(13), 3),
       r'Same as the distance between P and Q, $\sqrt{2^2+3^2}=\sqrt{13}$ squares: $10\sqrt{13}=%s$ cm. 1A' % sf(10 * math.sqrt(13), 3), '1A')],
    **figs(gridfig, 10, 6, (5, 0.5, 5, 5.5, -1), [(2, 4, 'P', 'above', 'dot'), (4, 1, 'Q', 'above', 'dot')])))

# SQ9 字母
Q.append(sq(1,
    r'字母卡上印有大楷字母 A、B、C、D、E 和 H。',
    r'Letter cards are printed with the capital letters A, B, C, D, E and H.',
    [P(2, 2, r'把卡紙放在一塊豎直平面鏡前，哪些字母的像看來與原來的字母一樣？', r'When the cards are placed in front of a vertical plane mirror, which letters look the same in the image?',
       r'A 和 H（左右對稱）。各 1。', r'A and H (symmetric about a vertical axis). 1 each.', '1+1'),
     P(2, 2, r'把卡紙豎立在平靜的水面上，從水面看倒影，哪些字母的倒影看來與原來的字母一樣？', r'When the cards stand upright on a calm water surface and their reflections are viewed, which letters look the same in the reflection?',
       r'B、C、D、E、H（上下對稱）。全對 2，錯漏一個 1。', r'B, C, D, E, H (symmetric about a horizontal axis). All correct 2; one error or omission 1.', '2')]))

# ---------- 中 ----------
# SQ10 距離–時間圖
s0, s1, tt = 3.5, 1.5, 4.0
vs = (s0 - s1) / tt
Q.append(sq(2,
    r'一名學生垂直走向一塊豎直平面鏡。下圖顯示學生與平面鏡的距離隨時間的變化。',
    r'A student walks perpendicularly towards a vertical plane mirror. The graph shows how the distance between the student and the mirror varies with time.',
    [P(1, 2, r'求學生步行的速率。', r'Find the walking speed of the student.',
       r'$v=\dfrac{%s-%s}{%s}=%s$ %s。1A' % (sf(s0, 2), sf(s1, 2), sf(tt, 2), sf(vs, 2), MS),
       r'$v=\dfrac{%s-%s}{%s}=%s$ %s. 1A' % (sf(s0, 2), sf(s1, 2), sf(tt, 2), sf(vs, 2), MS), '1A'),
     P(2, 2, r'求學生的像走近學生的速率。', r'Find the speed at which the image approaches the student.',
       r'像亦以 %s %s 走近鏡（方向相反）1M；相對速率 $=2\times%s=%s$ %s 1A' % (sf(vs, 2), MS, sf(vs, 2), sf(2 * vs, 2), MS),
       r'The image also approaches the mirror at %s %s (opposite direction) 1M; relative speed $=2\times%s=%s$ %s 1A' % (sf(vs, 2), MS, sf(vs, 2), sf(2 * vs, 2), MS), '1M+1A'),
     P(2, 3, r'在 $t=0$ 至 $t=%s$ s 期間，學生與像的距離怎樣變化？寫出 $t=0$ 和 $t=%s$ s 時的距離。' % (sf(tt, 2), sf(tt, 2)),
       r'Describe how the distance between the student and the image changes from $t=0$ to $t=%s$ s, giving its values at $t=0$ and $t=%s$ s.' % (sf(tt, 2), sf(tt, 2)),
       r'均勻地減少 1；由 %s m 減至 %s m 1。' % (sf(2 * s0, 2), sf(2 * s1, 2)),
       r'Decreases uniformly 1; from %s m to %s m 1.' % (sf(2 * s0, 2), sf(2 * s1, 2)), '1+1')],
    **figs(stfig, s0, s1, tt, ylab=('學生與鏡的距離 / m', 'distance between student and mirror / m'), H=4)))

# SQ11 升降機兩鏡
dX, D = 0.5, 1.6
iX = dX
iY = D - dX
iYX = D + iY
Q.append(sq(2,
    r'下圖為一部升降機的俯視圖。升降機兩面相對的牆上各裝有一塊豎直平面鏡 X 和 Y，兩鏡互相平行，相距 %s m。一名乘客 O 站在兩鏡之間，離 X %s m。' % (sf(D, 2), sf(dX, 1)),
    r'The figure shows a top view of a lift. Two vertical plane mirrors X and Y are fixed on opposite walls, parallel to each other and %s m apart. A passenger O stands between them, %s m from X.' % (sf(D, 2), sf(dX, 1)),
    [P(1, 1, r'乘客在 X 中的第一個像（只經 X 反射一次）與乘客相距多遠？', r'How far is the passenger from his first image in X (reflected once by X only)?',
       r'$2\times%s=%s$ m。1A' % (sf(dX, 1), sf(2 * dX, 1)), r'$2\times%s=%s$ m. 1A' % (sf(dX, 1), sf(2 * dX, 1)), '1A'),
     P(2, 3, r'乘客在 X 中也看見另一個像，這個像由先經 Y、再經 X 反射的光形成。求這個像與 X 的距離。', r'The passenger also sees another image in X, formed by light reflected first by Y and then by X. Find the distance of this image from X.',
       r'O 在 Y 中的像在 Y 後 %s m，離 X $%s+%s=%s$ m 1M；所以像在 X 後 %s m 1A' % (sf(iY, 2), sf(D, 2), sf(iY, 2), sf(iYX, 2), sf(iYX, 2)),
       r'The image of O in Y is %s m behind Y, i.e. $%s+%s=%s$ m from X 1M; so the image is %s m behind X 1A' % (sf(iY, 2), sf(D, 2), sf(iY, 2), sf(iYX, 2), sf(iYX, 2)), '1M+1A'),
     P(1, 2, r'乘客看見一連串的像愈來愈暗。解釋原因。', r'The passenger sees a series of images that become dimmer and dimmer. Explain why.',
       r'每次反射時有部分光被鏡吸收（不是全部反射），經多次反射的像較暗。1', r'At each reflection some light is absorbed by the mirror (not all is reflected), so images formed after more reflections are dimmer. 1', '1')],
    **figs(parfig, '%s m' % sf(D, 2), '%s m' % sf(dX, 1), dX / D)))


# SQ12 小車上的鏡
def trolleyfig(L, d_lab, v_lab):
    t = LAB[L]
    b = PIC + r'\draw[thick] (-3.6,0) -- (3.2,0);'
    b += r'\draw[thick] (-3.0,0) rectangle (-2.4,0.6); \node[above] at (-2.7,0.6) {%s};' % t['toy']
    b += r'\draw[thick] (0.6,0.25) rectangle (2.0,0.55); \draw[thick] (0.85,0.13) circle (0.12) (1.75,0.13) circle (0.12);'
    b += mir(0.75, 0.55, 0.75, 2.0, -1) + r'\node[above] at (0.75,2.0) {%s};' % t['mirror']
    b += r'\node[right,inner sep=3pt] at (2.0,0.4) {%s};' % t['trolley']
    b += arrow(2.7, 1.3, 1.7, 1.3) + r'\node[above,inner sep=4pt] at (2.2,1.3) {%s};' % v_lab
    b += dimh(-2.4, 0.75, -0.4, d_lab)
    return b + END


d0, vm, tt = 1.6, 0.25, 2.0
d1 = d0 - vm * tt
Q.append(sq(2,
    r'下圖中，一個玩具靜止在地上。一塊豎直的平面鏡裝在小車上，以 %s %s 勻速移向玩具。起初鏡與玩具相距 %s m。' % (sf(vm, 2), MS, sf(d0, 2)),
    r'In the figure, a toy is at rest on the floor. A vertical plane mirror mounted on a trolley moves towards the toy at a steady %s %s. Initially the mirror is %s m from the toy.' % (sf(vm, 2), MS, sf(d0, 2)),
    [P(2, 2, r'求 %s s 後玩具與它的像之間的距離。' % sf(tt, 2), r'Find the distance between the toy and its image after %s s.' % sf(tt, 2),
       r'鏡與玩具相距 $%s-%s\times%s=%s$ m 1M；物像距離 $=2\times%s=%s$ m 1A' % (sf(d0, 2), sf(vm, 2), sf(tt, 2), sf(d1, 2), sf(d1, 2), sf(2 * d1, 2)),
       r'Mirror-to-toy distance $=%s-%s\times%s=%s$ m 1M; toy-to-image distance $=2\times%s=%s$ m 1A' % (sf(d0, 2), sf(vm, 2), sf(tt, 2), sf(d1, 2), sf(d1, 2), sf(2 * d1, 2)), '1M+1A'),
     P(2, 2, r'求像相對於地面的速度。', r'Find the velocity of the image relative to the ground.',
       r'物像距離以 $2\times%s=%s$ %s 減少，而玩具靜止 1M；像以 %s %s 移向玩具 1A' % (sf(vm, 2), sf(2 * vm, 2), MS, sf(2 * vm, 2), MS),
       r'The toy-image distance decreases at $2\times%s=%s$ %s while the toy is at rest 1M; the image moves towards the toy at %s %s 1A' % (sf(vm, 2), sf(2 * vm, 2), MS, sf(2 * vm, 2), MS), '1M+1A'),
     P(1, 1, r'像相對於平面鏡的速率是多少？', r'What is the speed of the image relative to the mirror?',
       r'%s %s。1A' % (sf(vm, 2), MS), r'%s %s. 1A' % (sf(vm, 2), MS), '1A')],
    **figs(trolleyfig, '%s m' % sf(d0, 2), '%s %s' % (sf(vm, 2), MS))))

# SQ13 兩名學生
a_, b_, sep = 0.8, 1.4, 2.4
dAB = math.hypot(sep, a_ + b_)
Q.append(sq(2,
    r'下圖為俯視圖（不按比例）。兩名學生 A 和 B 站在一塊豎直平面鏡前，A 離鏡 %s m，B 離鏡 %s m，兩人沿與鏡面平行的方向相距 %s m。' % (sf(a_, 2), sf(b_, 2), sf(sep, 2)),
    r'The figure shows a top view (not to scale). Two students A and B stand in front of a vertical plane mirror. A is %s m and B is %s m from the mirror; they are %s m apart in the direction parallel to the mirror.' % (sf(a_, 2), sf(b_, 2), sf(sep, 2)),
    [P(1, 1, r'B 的像在鏡後多遠？', r'How far behind the mirror is the image of B?', r'%s m。1A' % sf(b_, 2), r'%s m. 1A' % sf(b_, 2), '1A'),
     P(2, 3, r'求 A 與 B 的像之間的距離。', r'Find the distance between A and the image of B.',
       r'垂直方向相距 $%s+%s=%s$ m 1M；距離 $=\sqrt{%s^2+%s^2}=%s$ m 1A' % (sf(a_, 2), sf(b_, 2), sf(a_ + b_, 2), sf(sep, 2), sf(a_ + b_, 2), sf(dAB, 3)),
       r'Perpendicular separation $=%s+%s=%s$ m 1M; distance $=\sqrt{%s^2+%s^2}=%s$ m 1A' % (sf(a_, 2), sf(b_, 2), sf(a_ + b_, 2), sf(sep, 2), sf(a_ + b_, 2), sf(dAB, 3)), '1M+1A'),
     P(1, 2, r'B 與 A 的像之間的距離是否與 (b) 的答案相同？試加以解釋。', r'Is the distance between B and the image of A the same as the answer to (b)? Explain.',
       r'相同；垂直方向同樣相距 $%s+%s$ m，平行方向同樣相距 %s m。1' % (sf(b_, 2), sf(a_, 2), sf(sep, 2)),
       r'Yes; the perpendicular separation is again $%s+%s$ m and the parallel separation is again %s m. 1' % (sf(b_, 2), sf(a_, 2), sf(sep, 2)), '1')],
    **figs(twofig, '%s m' % sf(a_, 2), '%s m' % sf(b_, 2), '%s m' % sf(sep, 2), a_, b_, sep, 2.0, 0.75)))

# SQ14 斜放鏡：三角形的像
tri = [(1, 3), (1, 6), (3, 6)]
img = [(y, x) for (x, y) in tri]
Q.append(sq(2,
    r'下圖繪於方格上，以 O 為原點，方格每格代表 1 cm。一塊平面鏡沿直線 $y=x$ 放置。三角形 PQR 的頂點為 P$(1,3)$、Q$(1,6)$ 和 R$(3,6)$。',
    r'The figure is drawn on a square grid with origin O; each square represents 1 cm. A plane mirror lies along the line $y=x$. Triangle PQR has vertices P$(1,3)$, Q$(1,6)$ and R$(3,6)$.',
    [P(1, 1, r'寫出 P 的像 P$^\prime$ 的坐標。', r'Write down the coordinates of the image P$^\prime$ of P.',
       r'$(3,1)$。1A', r'$(3,1)$. 1A', '1A'),
     P(2, 0, r'在圖上畫出三角形 PQR 的像。', r'Draw the image of triangle PQR in the figure.',
       r'頂點 $(3,1)$、$(6,1)$、$(6,3)$ 1；以虛線連成三角形 1。', r'Vertices $(3,1)$, $(6,1)$, $(6,3)$ 1; joined with dashed lines to form a triangle 1.', '1+1'),
     P(2, 2, r'求 P 與 P$^\prime$ 之間的距離，並說明直線 PP$^\prime$ 與鏡面的關係。', r'Find the distance between P and P$^\prime$, and state how line PP$^\prime$ is related to the mirror.',
       r'$\sqrt{2^2+2^2}=%s$ cm 1A；PP$^\prime$ 垂直於鏡面，並被鏡面平分 1。' % sf(math.sqrt(8), 3),
       r'$\sqrt{2^2+2^2}=%s$ cm 1A; PP$^\prime$ is perpendicular to the mirror and bisected by it 1.' % sf(math.sqrt(8), 3), '1A+1')],
    **figs(gridfig, 8, 8, (0, 0, 8, 8, -1), [(1, 3, 'P', 'left', 'dot'), (1, 6, 'Q', 'left', 'dot'), (3, 6, 'R', 'above', 'dot')],
           segs=[(1, 3, 1, 6, 'solid'), (1, 6, 3, 6, 'solid'), (3, 6, 1, 3, 'solid')], axes=True)))

# SQ16 數據表：鏡移動時像的位置
mpos = [20.0, 25.0, 30.0, 35.0]
ipos = [2 * m for m in mpos]
Q.append(sq(2,
    r'一枝針固定在一把米尺的 0 cm 刻度上。一塊平面鏡垂直於米尺豎立，鏡面向着針。學生把鏡放在不同位置，記錄針的像所在的刻度，部分結果如下表。',
    r'A pin is fixed at the 0 cm mark of a metre rule. A plane mirror stands perpendicular to the rule, facing the pin. The student places the mirror at different positions and records the reading at the image of the pin. Some results are shown in the table.',
    [P(2, 1, r'完成表中的空格。', r'Complete the blanks in the table.',
       r'%s cm、%s cm。各 1。' % (dp(ipos[2]), dp(ipos[3])), r'%s cm, %s cm. 1 each.' % (dp(ipos[2]), dp(ipos[3])), '1+1'),
     P(1, 1, r'鏡每移動 5.0 cm，像移動多少？', r'By how much does the image move each time the mirror moves 5.0 cm?',
       r'10.0 cm。1A', r'10.0 cm. 1A', '1A'),
     P(2, 2, r'若鏡以 2.0 %s 勻速移離針，像以甚麼速率移動？試加以解釋。' % CMS, r'If the mirror moves away from the pin at a steady 2.0 %s, at what speed does the image move? Explain.' % CMS,
       r'4.0 %s 1A；像的刻度 = 2 × 鏡的刻度（像距 = 物距），鏡移動 $x$，像移動 $2x$ 1。' % CMS,
       r'4.0 %s 1A; image reading = 2 × mirror reading (image distance = object distance), so when the mirror moves $x$ the image moves $2x$ 1.' % CMS, '1A+1')],
    **figs(table, [(('鏡的位置 / cm', 'mirror position / cm'), [dp(m) for m in mpos]), (('像的位置 / cm', 'image position / cm'), [dp(ipos[0]), dp(ipos[1]), '', ''])], hw=3.0, cw=1.3)))


# SQ17 視力表（側視）
def eyefig(L, Lr_lab, x_lab):
    t = LAB[L]
    b = PIC + r'\draw[thick] (0,0) -- (6,0); \draw[thick] (0,0) -- (0,2.6); \draw (6,0) -- (6,2.6);'
    b += r'\draw[thick] (0,1.2) rectangle (0.22,2.2); \node[right,align=left,font=\footnotesize] at (0.25,2.0) {%s};' % t['chart']
    b += mir(5.95, 1.0, 5.95, 2.3, -1) + r'\node[left,inner sep=3pt] at (5.85,2.3) {%s};' % t['mirror']
    b += person(1.2, 0, 1.5, 1) + dot(1.27, 1.32) + r'\node[right,inner sep=2pt,font=\footnotesize] at (1.3,1.35) {E};'
    b += dimh(0, 6, -0.45, Lr_lab) + dimh(0, 1.2, 2.45, x_lab, 'above')
    return b + END


Lr, x = 2.8, 0.5
need = 5.0
dd = 2 * Lr - x
mv = need - dd
Q.append(sq(2,
    r'下圖為一間眼科診所房間的側視圖（不按比例）。視力表掛在一面牆上，對面牆上裝有一塊平面鏡，兩牆相距 %s m。病人坐在視力表前，眼睛 E 離視力表 %s m，望向鏡中視力表的像。' % (sf(Lr, 2), sf(x, 1)),
    r'The figure shows a side view of an eye clinic room (not to scale). An eye chart hangs on one wall and a plane mirror is fixed on the opposite wall; the walls are %s m apart. A patient sits in front of the chart with eye E %s m from it and looks at the image of the chart in the mirror.' % (sf(Lr, 2), sf(x, 1)),
    [P(2, 2, r'求病人的眼睛與視力表的像之間的距離。', r'Find the distance between the patient’s eye and the image of the chart.',
       r'眼離鏡 $%s-%s=%s$ m；像在鏡後 %s m 1M；距離 $=%s$ m 1A' % (sf(Lr, 2), sf(x, 1), sf(Lr - x, 2), sf(Lr, 2), sf(dd, 2)),
       r'Eye-to-mirror $=%s-%s=%s$ m; image %s m behind mirror 1M; distance $=%s$ m 1A' % (sf(Lr, 2), sf(x, 1), sf(Lr - x, 2), sf(Lr, 2), sf(dd, 2)), '1M+1A'),
     P(2, 2, r'測試要求距離為 %s m。病人應怎樣移動座位（移近鏡還是移近視力表）？要移動多少？' % sf(need, 2), r'The test requires a distance of %s m. How should the patient’s seat be moved (towards the mirror or towards the chart), and by how much?' % sf(need, 2),
       r'要減少 %s m，所以移近鏡 1；移動 %s m 1A（眼離鏡變為 %s m，$%s+%s=%s$ m）' % (sf(-mv, 1), sf(-mv, 1), sf(Lr - x + mv, 2), sf(Lr - x + mv, 2), sf(Lr, 2), sf(need, 2)),
       r'The distance must decrease by %s m, so move towards the mirror 1; by %s m 1A (eye-to-mirror becomes %s m, $%s+%s=%s$ m)' % (sf(-mv, 1), sf(-mv, 1), sf(Lr - x + mv, 2), sf(Lr - x + mv, 2), sf(Lr, 2), sf(need, 2)), '1+1A'),
     P(1, 2, r'視力表上的字母要怎樣印製，病人在鏡中才看見正常的字母？', r'How should the letters on the chart be printed so that the patient sees normal letters in the mirror?',
       r'要印成左右倒轉的。1', r'They should be printed laterally inverted. 1', '1')],
    **figs(eyefig, '%s m' % sf(Lr, 2), '%s m' % sf(x, 1))))
assert sf(mv, 2) == '-0.10'

# SQ18 像與觀察者無關
Q.append(sq(2,
    r'一個花瓶 V 放在一塊平面鏡前。兩名學生分別在鏡前不同位置看見花瓶的像。',
    r'A vase V is placed in front of a plane mirror. Two students at different positions in front of the mirror each see the image of the vase.',
    [P(2, 3, r'一名學生說：「我們兩人看見的像在不同位置。」解釋他為何錯。', r'One student says, "The two of us see the image at different positions." Explain why he is wrong.',
       r'由 V 射向鏡的所有光線反射後，延長線都通過同一點（鏡後、像距等於物距）1；所以兩人看見的像在同一位置，像的位置只由物體與鏡決定 1。',
       r'All rays from V reflected by the mirror, when extended backwards, pass through the same point (behind the mirror, image distance = object distance) 1; so both see the image at the same place, which depends only on the object and the mirror 1.', '1+1'),
     P(2, 2, r'若把花瓶移離鏡面 10 cm，像怎樣移動？兩名學生看見的像是否仍在同一位置？', r'If the vase is moved 10 cm away from the mirror, how does the image move? Do the two students still see the image at the same position?',
       r'像亦移離鏡面 10 cm（在鏡後更遠處）1；是，仍在同一位置 1。', r'The image also moves 10 cm away from the mirror (farther behind it) 1; yes, still at the same position 1.', '1+1')]))


# SQ19 更衣室：畫的像
def roomfig(L, a_lab, b_lab):
    t = LAB[L]
    b = PIC + mir(4.8, -0.9, 4.8, 0.9, -1) + r'\node[above] at (4.8,0.95) {%s};' % t['mirror']
    b += r'\draw[thick] (0,-0.9) -- (0,0.9); \draw[line width=2.5pt] (0,-0.35) -- (0,0.35); \node[above] at (0,0.95) {%s};' % t['pic']
    b += dot(3.0, 0, 'G', 'above')
    b += dimh(3.0, 4.8, -0.55, a_lab) + dimh(0, 3.0, -0.55, b_lab)
    return b + END


dg, bk, vg, tg = 1.2, 2.0, 0.4, 1.5
dpic = dg + bk
Q.append(sq(2,
    r'下圖為一間更衣室的俯視圖。一名學生 G 站在一塊豎直平面鏡前 %s m，她身後 %s m 的牆上掛着一幅畫，畫與鏡平行。' % (sf(dg, 2), sf(bk, 2)),
    r'The figure shows a top view of a fitting room. A student G stands %s m in front of a vertical plane mirror. A picture hangs on the wall %s m behind her, parallel to the mirror.' % (sf(dg, 2), sf(bk, 2)),
    [P(2, 2, r'求學生與畫的像之間的距離。', r'Find the distance between the student and the image of the picture.',
       r'畫的像在鏡後 $%s+%s=%s$ m 1M；距離 $=%s+%s=%s$ m 1A' % (sf(dg, 2), sf(bk, 2), sf(dpic, 2), sf(dg, 2), sf(dpic, 2), sf(dg + dpic, 2)),
       r'The image of the picture is $%s+%s=%s$ m behind the mirror 1M; distance $=%s+%s=%s$ m 1A' % (sf(dg, 2), sf(bk, 2), sf(dpic, 2), sf(dg, 2), sf(dpic, 2), sf(dg + dpic, 2)), '1M+1A'),
     P(2, 2, r'學生以 %s %s 垂直走向鏡，走了 %s s。求這時她與畫的像之間的距離。' % (sf(vg, 1), MS, sf(tg, 2)), r'The student walks perpendicularly towards the mirror at %s %s for %s s. Find the distance between her and the image of the picture now.' % (sf(vg, 1), MS, sf(tg, 2)),
       r'她走了 $%s\times%s=%s$ m 1M；距離 $=%s-%s=%s$ m 1A' % (sf(vg, 1), sf(tg, 2), sf(vg * tg, 1), sf(dg + dpic, 2), sf(vg * tg, 1), sf(dg + dpic - vg * tg, 2)),
       r'She walks $%s\times%s=%s$ m 1M; distance $=%s-%s=%s$ m 1A' % (sf(vg, 1), sf(tg, 2), sf(vg * tg, 1), sf(dg + dpic, 2), sf(vg * tg, 1), sf(dg + dpic - vg * tg, 2)), '1M+1A'),
     P(2, 3, r'她走動時，她與自己的像之間的距離，以及她與畫的像之間的距離，各以甚麼速率減少？解釋兩者為何不同。', r'While she walks, at what rates do the distance between her and her own image, and the distance between her and the image of the picture, decrease? Explain why they differ.',
       r'與自己的像：%s %s；與畫的像：%s %s 1；她的像也以 %s %s 移近，但畫靜止，畫的像不動 1。' % (sf(2 * vg, 1), MS, sf(vg, 1), MS, sf(vg, 1), MS),
       r'Own image: %s %s; picture’s image: %s %s 1. Her own image also approaches at %s %s, but the picture is at rest so its image does not move 1.' % (sf(2 * vg, 1), MS, sf(vg, 1), MS, sf(vg, 1), MS), '1+1')],
    **figs(roomfig, '%s m' % sf(dg, 2), '%s m' % sf(bk, 2))))

# SQ20 倒後鏡
vd, vb_, gap, tt = 15.0, 20.0, 30.0, 3.0
Q.append(sq(2,
    r'一輛汽車以 %s %s 在直路上行駛，司機從一塊裝在車上的平面倒後鏡看見後面的一輛電單車。電單車以 %s %s 在同一方向行駛，某一刻與倒後鏡相距 %s m。' % (sf(vd, 2), MS, sf(vb_, 2), MS, sf(gap, 2)),
    r'A car travels along a straight road at %s %s. The driver sees a motorcycle behind in a plane rear-view mirror fixed to the car. The motorcycle travels in the same direction at %s %s and at a certain instant is %s m from the mirror.' % (sf(vd, 2), MS, sf(vb_, 2), MS, sf(gap, 2)),
    [P(1, 1, r'電單車相對於倒後鏡的速率是多少？', r'What is the speed of the motorcycle relative to the mirror?',
       r'$%s-%s=%s$ %s。1A' % (sf(vb_, 2), sf(vd, 2), sf(vb_ - vd, 1), MS), r'$%s-%s=%s$ %s. 1A' % (sf(vb_, 2), sf(vd, 2), sf(vb_ - vd, 1), MS), '1A'),
     P(1, 1, r'電單車的像相對於倒後鏡以甚麼速率移動？', r'At what speed does the image of the motorcycle move relative to the mirror?',
       r'%s %s（走近鏡面）。1A' % (sf(vb_ - vd, 1), MS), r'%s %s (towards the mirror). 1A' % (sf(vb_ - vd, 1), MS), '1A'),
     P(2, 2, r'求 %s s 後電單車的像與倒後鏡的距離。' % sf(tt, 2), r'Find the distance between the image of the motorcycle and the mirror after %s s.' % sf(tt, 2),
       r'電單車與鏡相距 $%s-%s\times%s=%s$ m 1M；像在鏡後 %s m 1A' % (sf(gap, 2), sf(vb_ - vd, 1), sf(tt, 2), sf(gap - (vb_ - vd) * tt, 2), sf(gap - (vb_ - vd) * tt, 2)),
       r'Motorcycle-to-mirror $=%s-%s\times%s=%s$ m 1M; the image is %s m behind the mirror 1A' % (sf(gap, 2), sf(vb_ - vd, 1), sf(tt, 2), sf(gap - (vb_ - vd) * tt, 2), sf(gap - (vb_ - vd) * tt, 2)), '1M+1A')]))


# SQ21 玻璃窗、燈和樹
def windowfig(L):
    t = LAB[L]
    b = PIC + r'\draw[line width=1.6pt,gray] (0,-1.3) -- (0,1.3); \node[above] at (0,1.3) {%s};' % t['window']
    b += r'\node[font=\footnotesize] at (-2.4,1.1) {%s}; \node[font=\footnotesize] at (2.4,1.1) {%s};' % (t['inside'], t['outside'])
    b += dot(-2.4, -0.3, 'E', 'below') + bulb(-1.2, 0.15, 0.5) + r'\node[left,inner sep=4pt] at (-1.4,0.15) {L};'
    b += r'\draw[thick] (3.0,-0.6) -- (3.0,-0.1); \draw[thick] (3.0,0.15) circle (0.3); \node[right,inner sep=4pt] at (3.3,0.15) {%s};' % t['tree']
    return b + END


de, dl, dt = 1.4, 0.9, 2.5
Q.append(sq(2,
    r'下圖為俯視圖（不按比例）。晚上，室內的燈 L 亮着，室外黑暗，一扇豎直的玻璃窗可視為一塊平面鏡。一名學生的眼睛在 E，離窗 %s m；L 離窗 %s m。窗外 %s m 有一棵樹。' % (sf(de, 2), sf(dl, 1), sf(dt, 2)),
    r'The figure shows a top view (not to scale). At night, lamp L inside a room is on and it is dark outside, so a vertical glass window can be regarded as a plane mirror. A student’s eye E is %s m from the window and L is %s m from it. A tree is %s m outside the window.' % (sf(de, 2), sf(dl, 1), sf(dt, 2)),
    [P(1, 1, r'L 的像在哪裏？', r'Where is the image of L?', r'窗外 %s m（在通過 L 而垂直於窗的直線上）。1A' % sf(dl, 1), r'%s m outside the window (on the line through L perpendicular to the window). 1A' % sf(dl, 1), '1A'),
     P(2, 2, r'學生想看見 L 的像剛好與樹重疊（移動頭部時兩者沒有相對移動）。應把 L 放在哪裏？', r'The student wants to see the image of L exactly at the tree (with no relative movement when she moves her head). Where should L be placed?',
       r'在通過樹而垂直於窗的直線上 1，離窗 %s m（室內）1。' % sf(dt, 2), r'On the line through the tree perpendicular to the window 1, %s m from the window (inside) 1.' % sf(dt, 2), '1+1'),
     P(1, 2, r'在窗中看見的燈的像比在平面鏡中看見的暗得多。解釋原因。', r'The image of the lamp seen in the window is much dimmer than that seen in a plane mirror. Explain why.',
       r'玻璃只反射小部分光，大部分光透過玻璃。1', r'Glass reflects only a small fraction of the light; most of it passes through. 1', '1')],
    **figs(windowfig)))


# SQ22 無視差法：針
def pinfig(L):
    t = LAB[L]
    b = PIC + mir(-1.8, 0, 1.8, 0, 1) + r'\node[right,inner sep=3pt] at (1.8,0) {%s};' % t['mirror']
    b += dot(0, -1.2, None) + r'\node[right,inner sep=3pt] at (0,-1.2) {%s};' % t['pin']
    b += r'\draw[thick] (0,1.2) circle (0.06); \node[right,inner sep=3pt] at (0.05,1.2) {%s};' % t['search']
    b += dot(-1.2, -2.3, 'E$_1$', 'below') + dot(1.2, -2.3, 'E$_2$', 'below')
    return b + END


Q.append(sq(2,
    r'下圖為俯視圖。一塊平面鏡豎立在白紙上，物體針 O 插在鏡前。學生在鏡後插一枝較高的尋像針 S，使 S 露出鏡頂的部分可以看見，並用「無視差法」找出 O 的像的位置。',
    r'The figure shows a top view. A plane mirror stands upright on white paper and object pin O is stuck in front of it. A taller search pin S is placed behind the mirror so that its part above the top of the mirror can be seen. The student uses the no-parallax method to locate the image of O.',
    [P(2, 3, r'描述怎樣利用無視差法找出 O 的像的位置。', r'Describe how the no-parallax method is used to locate the image of O.',
       r'由鏡前望向 O 的像，同時看見鏡頂上方的 S，左右移動頭部（如由 E$_1$ 移到 E$_2$）1；前後移動 S，直至 S 與像沒有相對移動（一直重合），S 的位置便是像的位置 1。',
       r'Look at the image of O and the part of S above the mirror together, moving the head sideways (e.g. from E$_1$ to E$_2$) 1; move S forwards or backwards until S and the image show no relative movement (always coincide); S is then at the image position 1.', '1+1'),
     P(1, 2, r'若 S 在像的後方（離鏡較遠），學生把頭向右移時會看見甚麼？', r'If S is behind the image (farther from the mirror), what does the student see when moving the head to the right?',
       r'S 與像分開：較近的像看來比較遠的 S 移動得多（兩者相對移動），即出現視差。1', r'S and the image separate: the nearer image appears to move more than the farther S (relative movement), i.e. there is parallax. 1', '1'),
     P(1, 1, r'找到像後，怎樣驗證像距等於物距？', r'After locating the image, how can the student check that image distance equals object distance?',
       r'在紙上量度 O 和 S 各自到鏡（背面線）的垂直距離並比較。1', r'Measure on the paper the perpendicular distances of O and S from the mirror line and compare them. 1', '1')],
    **figs(pinfig)))

# SQ23 像看來變小
Q.append(sq(2,
    r'一名學生站在鏡前 1 m 時，覺得自己的像很大；退到鏡前 4 m 時，覺得像小了很多。',
    r'A student standing 1 m from a mirror feels that her image is large; when she steps back to 4 m from the mirror, the image seems much smaller.',
    [P(1, 1, r'像的實際大小有沒有改變？', r'Has the actual size of the image changed?', r'沒有，像永遠與她等大。1', r'No, the image is always the same size as she is. 1', '1'),
     P(2, 3, r'解釋為何像看來變小了。', r'Explain why the image seems smaller.',
       r'像與眼睛的距離由 2 m 增至 8 m 1；像對眼睛所張的角度變小，所以看來較小 1。', r'The image-to-eye distance increases from 2 m to 8 m 1; the image subtends a smaller angle at the eye, so it looks smaller 1.', '1+1'),
     P(1, 2, r'提出一個方法驗證像的大小沒有改變。', r'Suggest a way to check that the size of the image has not changed.',
       r'任何一個合理方法 1，例如：(i) 在她身旁豎直放一把米尺（與她離鏡同樣遠），在 1 m 及 4 m 時比較她的像與米尺的像：她的像頂及像底對應米尺的像上相同的刻度；(ii) 用薄玻璃片代替鏡，在玻璃片後像的位置放一個與她同高的豎直標記（例如另一名同高的同學或標了高度的豎直尺），在兩個距離都與像完全重合。',
       r'Any one reasonable method 1, e.g. (i) hold a metre rule vertically beside her (at the same distance from the mirror) and compare her image with the image of the rule at 1 m and at 4 m: the top and bottom of her image line up with the same readings on the rule’s image; (ii) use a thin glass sheet in place of the mirror and put a vertical marker as tall as she is (e.g. a classmate of the same height or a vertical rule marked with her height) at the image position; it coincides exactly with the image at both distances.', '1')]))

# SQ24 舞蹈室
dd_, tb, vd_ = 2.5, 1.5, 0.5
Q.append(sq(2,
    r'舞蹈室一面牆是平面鏡。一名學生站在鏡前 %s m；老師站在學生正後方 %s m，靜止不動。' % (sf(dd_, 2), sf(tb, 2)),
    r'One wall of a dance studio is a plane mirror. A student stands %s m in front of the mirror; the teacher stands still %s m directly behind the student.' % (sf(dd_, 2), sf(tb, 2)),
    [P(1, 1, r'老師與學生的像相距多遠？', r'How far is the teacher from the image of the student?',
       r'$%s+%s+%s=%s$ m。1A' % (sf(dd_, 2), sf(tb, 2), sf(dd_, 2), sf(2 * dd_ + tb, 2)), r'$%s+%s+%s=%s$ m. 1A' % (sf(dd_, 2), sf(tb, 2), sf(dd_, 2), sf(2 * dd_ + tb, 2)), '1A'),
     P(1, 1, r'老師與他自己的像相距多遠？', r'How far is the teacher from his own image?',
       r'$2\times%s=%s$ m。1A' % (sf(dd_ + tb, 2), sf(2 * (dd_ + tb), 2)), r'$2\times%s=%s$ m. 1A' % (sf(dd_ + tb, 2), sf(2 * (dd_ + tb), 2)), '1A'),
     P(2, 3, r'學生以 %s %s 垂直走向鏡。老師與學生的像之間的距離以甚麼速率改變？試加以解釋。' % (sf(vd_, 1), MS), r'The student walks perpendicularly towards the mirror at %s %s. At what rate does the distance between the teacher and the image of the student change? Explain.' % (sf(vd_, 1), MS),
       r'以 %s %s 減少 1A；學生的像以 %s %s 由鏡後走近鏡面，即走近老師，而老師靜止 1。' % (sf(vd_, 1), MS, sf(vd_, 1), MS),
       r'Decreases at %s %s 1A; the student’s image moves at %s %s towards the mirror from behind, i.e. towards the teacher, who is at rest 1.' % (sf(vd_, 1), MS, sf(vd_, 1), MS), '1A+1')]))

# SQ30 數據 + 作圖（中）
uu = [5.0, 10.0, 15.0, 20.0, 25.0]
vv = [5.2, 9.8, 15.1, 20.2, 24.8]
Q.append(sq(2,
    r'學生用無視差法量度平面鏡的物距 $u$ 及像距 $v$，結果如下表。',
    r'A student used the no-parallax method to measure the object distance $u$ and the image distance $v$ for a plane mirror. The results are shown in the table.',
    [P(2, 6, r'以 $v$ 為縱軸、$u$ 為橫軸，在方格紙上畫出 $v$–$u$ 線圖，並畫出最佳擬合直線。', r'On graph paper, plot $v$ (vertical axis) against $u$ (horizontal axis) and draw the best-fit straight line.',
       r'正確標示坐標軸及描點 1；通過原點的最佳擬合直線 1。', r'Axes labelled and points plotted correctly 1; best-fit straight line through the origin 1.', '1+1'),
     P(2, 2, r'求直線的斜率。', r'Find the slope of the line.',
       r'用直線上相距較遠的兩點計算 1M；斜率約為 1.0（0.98–1.02）1A。', r'Use two well-separated points on the line 1M; slope ≈ 1.0 (0.98–1.02) 1A.', '1M+1A'),
     P(1, 1, r'由此可得出甚麼結論？', r'What conclusion can be drawn?', r'像距等於物距（$v=u$）。1', r'Image distance equals object distance ($v=u$). 1', '1')],
    **figs(table, [(('$u$ / cm', '$u$ / cm'), [dp(x) for x in uu]), (('$v$ / cm', '$v$ / cm'), [dp(x) for x in vv])], hw=1.8, cw=1.3)))

# ---------- 難 ----------
# SQ15 湖面與鳥（難）
hb, he, xh, vb = 4.5, 1.5, 8.0, 3.0
de_ = math.hypot(xh, hb + he)
Q.append(sq(3,
    r'平靜的湖面可視為一塊水平的平面鏡。一隻鳥在湖面上方 %s m，正以 %s %s 豎直向下飛。湖邊一名學生的眼睛在水面上 %s m，與鳥的水平距離為 %s m。' % (sf(hb, 2), sf(vb, 2), MS, sf(he, 2), sf(xh, 2)),
    r'A calm lake surface can be regarded as a horizontal plane mirror. A bird is %s m above the lake, flying vertically downwards at %s %s. A student on the shore has her eye %s m above the water surface, at a horizontal distance of %s m from the bird.' % (sf(hb, 2), sf(vb, 2), MS, sf(he, 2), sf(xh, 2)),
    [P(1, 1, r'鳥的像在哪裏？', r'Where is the image of the bird?', r'在鳥的正下方、水面下 %s m。1A' % sf(hb, 2), r'Directly below the bird, %s m below the water surface. 1A' % sf(hb, 2), '1A'),
     P(2, 3, r'求學生的眼睛與鳥的像之間的距離。', r'Find the distance between the student’s eye and the image of the bird.',
       r'豎直相距 $%s+%s=%s$ m 1M；距離 $=\sqrt{%s^2+%s^2}=%s$ m 1A' % (sf(he, 2), sf(hb, 2), sf(he + hb, 2), sf(xh, 2), sf(he + hb, 2), sf(de_, 3)),
       r'Vertical separation $=%s+%s=%s$ m 1M; distance $=\sqrt{%s^2+%s^2}=%s$ m 1A' % (sf(he, 2), sf(hb, 2), sf(he + hb, 2), sf(xh, 2), sf(he + hb, 2), sf(de_, 3)), '1M+1A'),
     P(2, 2, r'鳥與它的像以甚麼速率互相接近？多久後鳥會碰到水面？', r'At what rate do the bird and its image approach each other? How long will it take the bird to reach the water?',
       r'$2\times%s=%s$ %s 1A；$t=\dfrac{%s}{%s}=%s$ s 1A' % (sf(vb, 2), sf(2 * vb, 2), MS, sf(hb, 2), sf(vb, 2), sf(hb / vb, 2)),
       r'$2\times%s=%s$ %s 1A; $t=\dfrac{%s}{%s}=%s$ s 1A' % (sf(vb, 2), sf(2 * vb, 2), MS, sf(hb, 2), sf(vb, 2), sf(hb / vb, 2)), '1A+1A')]))
assert sf(de_, 3) == '10.0'


# SQ25 人與鏡同時移動
def bothfig(L, vp_lab, vm_lab, d_lab):
    t = LAB[L]
    b = PIC + r'\draw[thick] (-1.0,0) -- (5.6,0);'
    b += person(0, 0, 1.6, 1) + arrow(0.45, 0.6, 1.35, 0.6) + r'\node[above,inner sep=4pt] at (0.9,0.6) {%s};' % vp_lab
    b += r'\draw[thick] (3.6,0.25) rectangle (4.6,0.5); \draw[thick] (3.8,0.12) circle (0.12) (4.4,0.12) circle (0.12);'
    b += mir(3.75, 0.5, 3.75, 2.0, -1) + r'\node[above] at (3.75,2.0) {%s};' % t['mirror']
    b += arrow(4.35, 1.2, 5.25, 1.2) + r'\node[above,inner sep=5pt] at (4.85,1.2) {%s};' % vm_lab
    b += dimh(0, 3.75, -0.4, d_lab)
    return b + END


vp, vm, d0, target = 0.8, 0.3, 3.0, 2.0
vi = 2 * vm - vp
rate = 2 * (vp - vm)
tt = (2 * d0 - target) / rate
Q.append(sq(3,
    r'下圖中，一名學生以 %s %s 垂直走向一塊豎直平面鏡；平面鏡裝在小車上，同時以 %s %s 沿同一直線移離學生。起初學生與鏡相距 %s m。' % (sf(vp, 1), MS, sf(vm, 1), MS, sf(d0, 2)),
    r'In the figure, a student walks perpendicularly towards a vertical plane mirror at %s %s; the mirror, mounted on a trolley, moves away from the student along the same line at %s %s. Initially the student is %s m from the mirror.' % (sf(vp, 1), MS, sf(vm, 1), MS, sf(d0, 2)),
    [P(2, 3, r'求學生的像相對於地面的速度。', r'Find the velocity of the student’s image relative to the ground.',
       r'學生相對鏡以 $%s-%s=%s$ %s 走近，像相對鏡亦以 %s %s 走近鏡面（向學生方向）1M；像相對地面：$%s-%s=%s$ %s，方向向着學生 1A' % (
           sf(vp, 1), sf(vm, 1), sf(vp - vm, 1), MS, sf(vp - vm, 1), MS, sf(vp - vm, 1), sf(vm, 1), sf(-vi, 1), MS),
       r'Relative to the mirror the student approaches at $%s-%s=%s$ %s, so relative to the mirror the image approaches at %s %s (towards the student) 1M; relative to the ground: $%s-%s=%s$ %s towards the student 1A' % (
           sf(vp, 1), sf(vm, 1), sf(vp - vm, 1), MS, sf(vp - vm, 1), MS, sf(vp - vm, 1), sf(vm, 1), sf(-vi, 1), MS), '1M+1A'),
     P(2, 2, r'學生與像之間的距離以甚麼速率減少？', r'At what rate does the distance between the student and the image decrease?',
       r'$%s+%s$ 或 $2\times%s$ 1M；$=%s$ %s 1A' % (sf(vp, 1), sf(-vi, 1), sf(vp - vm, 1), sf(rate, 2), MS),
       r'$%s+%s$ or $2\times%s$ 1M; $=%s$ %s 1A' % (sf(vp, 1), sf(-vi, 1), sf(vp - vm, 1), sf(rate, 2), MS), '1M+1A'),
     P(2, 2, r'經過多少時間後，學生與像相距 %s m？' % sf(target, 2), r'After how long is the student %s m from the image?' % sf(target, 2),
       r'$t=\dfrac{2\times%s-%s}{%s}$ 1M；$=%s$ s 1A' % (sf(d0, 2), sf(target, 2), sf(rate, 2), sf(tt, 2)),
       r'$t=\dfrac{2\times%s-%s}{%s}$ 1M; $=%s$ s 1A' % (sf(d0, 2), sf(target, 2), sf(rate, 2), sf(tt, 2)), '1M+1A')],
    **figs(bothfig, '%s %s' % (sf(vp, 1), MS), '%s %s' % (sf(vm, 1), MS), '%s m' % sf(d0, 2))))
assert sf(-vi, 1) == '0.2' and sf(tt, 2) == '4.0'

# SQ26 斜向移動（方格）
cell, tt = 10, 2.0
O1, O2 = (2, 2), (4, 5)
xm = 6
I1 = (2 * xm - O1[0], O1[1])
I2 = (2 * xm - O2[0], O2[1])
disp_i = math.hypot(I2[0] - I1[0], I2[1] - I1[1]) * cell
rel = abs((I2[0] - O2[0]) - (I1[0] - O1[0])) * cell / tt
Q.append(sq(3,
    r'下圖繪於方格上，方格每格代表 %d cm。一個小球在 %s s 內由 O$_1$ 沿直線勻速滾到 O$_2$，一塊豎直平面鏡如圖所示（俯視）。' % (cell, sf(tt, 2)),
    r'The figure is drawn on a square grid in which each square represents %d cm. A small ball rolls uniformly in a straight line from O$_1$ to O$_2$ in %s s in front of a vertical plane mirror as shown (top view).' % (cell, sf(tt, 2)),
    [P(2, 0, r'在圖上標出小球在 O$_1$ 及 O$_2$ 時的像 I$_1$ 和 I$_2$。', r'Mark in the figure the images I$_1$ and I$_2$ of the ball when it is at O$_1$ and O$_2$.',
       r'I$_1$ 在鏡後 4 格、與 O$_1$ 同一水平線；I$_2$ 在鏡後 2 格、與 O$_2$ 同一水平線。各 1。',
       r'I$_1$ is 4 squares behind the mirror level with O$_1$; I$_2$ is 2 squares behind level with O$_2$. 1 each.', '1+1'),
     P(2, 2, r'求像的速率。', r'Find the speed of the image.',
       r'像的位移 $=\sqrt{2^2+3^2}\times%d=%s$ cm 1M；速率 $=\dfrac{%s}{%s}=%s$ %s 1A（與小球速率相同）' % (cell, sf(disp_i, 3), sf(disp_i, 3), sf(tt, 2), sf(disp_i / tt, 3), CMS),
       r'Image displacement $=\sqrt{2^2+3^2}\times%d=%s$ cm 1M; speed $=\dfrac{%s}{%s}=%s$ %s 1A (same as the ball’s speed)' % (cell, sf(disp_i, 3), sf(disp_i, 3), sf(tt, 2), sf(disp_i / tt, 3), CMS), '1M+1A'),
     P(2, 3, r'求像相對於小球的速率。', r'Find the speed of the image relative to the ball.',
       r'球與像的距離由 8 格減至 4 格，即減少 %d cm（平行於鏡面的位移相同，互相抵消）1M；相對速率 $=\dfrac{%d}{%s}=%s$ %s 1A' % (4 * cell, 4 * cell, sf(tt, 2), sf(rel, 2), CMS),
       r'The ball-to-image distance decreases from 8 to 4 squares, i.e. by %d cm (the displacements parallel to the mirror are equal and cancel) 1M; relative speed $=\dfrac{%d}{%s}=%s$ %s 1A' % (4 * cell, 4 * cell, sf(tt, 2), sf(rel, 2), CMS), '1M+1A')],
    **figs(gridfig, 11, 7, (xm, 0.5, xm, 6.5, -1), [(O1[0], O1[1], 'O$_1$', 'below', 'dot'), (O2[0], O2[1], 'O$_2$', 'above', 'dot')],
           segs=[(O1[0], O1[1], O2[0], O2[1], 'solid')])))
assert sf(disp_i / tt, 3) == '18.0' and sf(rel, 2) == '20'

# SQ27 兩平行鏡：經 Y 再經 X 的像的速度
D, x0, v = 2.0, 0.6, 0.4
Q.append(sq(3,
    r'兩塊豎直平面鏡 X 和 Y 互相平行，面對面相距 %s m。一隻玩具甲蟲在兩鏡之間，起初離 X %s m，以 %s %s 垂直移向 X。' % (sf(D, 2), sf(x0, 1), sf(v, 1), MS),
    r'Two vertical plane mirrors X and Y face each other in parallel, %s m apart. A toy beetle between them is initially %s m from X and moves perpendicularly towards X at %s %s.' % (sf(D, 2), sf(x0, 1), sf(v, 1), MS),
    [P(2, 2, r'甲蟲在 X 中的第一個像（只經 X 反射）以甚麼速度移動（相對地面）？', r'What is the velocity (relative to the ground) of the first image of the beetle in X (reflected by X only)?',
       r'%s %s 1A，移向 X（與甲蟲方向相反）1' % (sf(v, 1), MS), r'%s %s 1A, towards X (opposite to the beetle’s direction) 1' % (sf(v, 1), MS), '1A+1'),
     P(2, 3, r'求起初由「先經 Y、再經 X 反射」所形成的像與 X 的距離。', r'Find the initial distance from X of the image formed by reflection first at Y and then at X.',
       r'甲蟲在 Y 中的像在 Y 後 $%s-%s=%s$ m，離 X %s m 1M；所以像在 X 後 %s m 1A' % (sf(D, 2), sf(x0, 1), sf(D - x0, 2), sf(2 * D - x0, 2), sf(2 * D - x0, 2)),
       r'The beetle’s image in Y is $%s-%s=%s$ m behind Y, i.e. %s m from X 1M; so the image is %s m behind X 1A' % (sf(D, 2), sf(x0, 1), sf(D - x0, 2), sf(2 * D - x0, 2), sf(2 * D - x0, 2)), '1M+1A'),
     P(2, 3, r'甲蟲移動時，求 (b) 中的像的速度（大小及方向），並與甲蟲的速度比較。', r'As the beetle moves, find the velocity (magnitude and direction) of the image in (b), and compare it with the velocity of the beetle.',
       r'設甲蟲離 X 為 $x$，它在 Y 中的像離 X $2D-x$，再經 X 反射的像在 X 後 $2D-x$。$x$ 以 %s %s 減少時，$2D-x$ 以 %s %s 增加，即像以 %s %s 移離 X（向 X 的後方）1M；這與甲蟲移向 X 的方向相同，即像的速度與甲蟲的速度相同 1。' % (sf(v, 1), MS, sf(v, 1), MS, sf(v, 1), MS),
       r'The image in Y is at distance $2D-x$ from X, where $x$ is the beetle’s distance from X. As $x$ decreases at %s %s, $2D-x$ increases at %s %s, so the image moves farther behind X at %s %s 1M; this is the same direction as the beetle’s motion towards X, so the image has the same velocity as the beetle 1.' % (sf(v, 1), MS, sf(v, 1), MS, sf(v, 1), MS), '1M+1')]))

# SQ28 斜放鏡（坐標）：物體沿 x 方向移動
A1, A2, tt = (3, 1), (6, 1), 1.5
B1, B2 = (A1[1], A1[0]), (A2[1], A2[0])
cell = 2
vimg = (B2[1] - B1[1]) * cell / tt
Q.append(sq(3,
    r'在一張坐標紙上，一塊平面鏡沿直線 $y=x$ 豎立（坐標單位為格，每格代表 %d cm）。一個點物體在 %s s 內由 $(%d,%d)$ 沿 $+x$ 方向勻速移到 $(%d,%d)$。' % (cell, sf(tt, 2), A1[0], A1[1], A2[0], A2[1]),
    r'On a sheet of graph paper, a plane mirror stands along the line $y=x$ (coordinates in squares; each square represents %d cm). A point object moves uniformly in the $+x$ direction from $(%d,%d)$ to $(%d,%d)$ in %s s.' % (cell, A1[0], A1[1], A2[0], A2[1], sf(tt, 2)),
    [P(2, 2, r'寫出物體在起點和終點時像的坐標。', r'Write down the coordinates of the image when the object is at the start and at the end.',
       r'$(%d,%d)$ 1A；$(%d,%d)$ 1A' % (B1[0], B1[1], B2[0], B2[1]), r'$(%d,%d)$ 1A; $(%d,%d)$ 1A' % (B1[0], B1[1], B2[0], B2[1]), '1A+1A'),
     P(2, 2, r'求像的速度（大小及方向）。', r'Find the velocity of the image (magnitude and direction).',
       r'像移動 3 格 = %d cm，$v=\dfrac{%d}{%s}=%s$ %s 1A；沿 $+y$ 方向 1' % (3 * cell, 3 * cell, sf(tt, 2), sf(vimg, 2), CMS),
       r'The image moves 3 squares = %d cm, $v=\dfrac{%d}{%s}=%s$ %s 1A; in the $+y$ direction 1' % (3 * cell, 3 * cell, sf(tt, 2), sf(vimg, 2), CMS), '1A+1'),
     P(1, 2, r'為甚麼像的移動方向與物體的移動方向互相垂直？', r'Why is the direction of motion of the image perpendicular to that of the object?',
       r'物體的運動方向與鏡面成 $45^\circ$，像與物體對鏡面對稱，所以像的運動方向與鏡面成 $45^\circ$、在鏡的另一邊，兩者相差 $90^\circ$。1',
       r'The object moves at $45^\circ$ to the mirror; the image is symmetric to the object about the mirror, so it moves at $45^\circ$ to the mirror on the other side, making $90^\circ$ with the object’s direction. 1', '1')]))
assert sf(vimg, 2) == '4.0'

# SQ29 倒車
d0, vr, target, eye = 3.0, 0.4, 1.0, 2.5
tt = (2 * d0 - target) / (2 * vr)
dr = target / 2
Q.append(sq(3,
    r'停車場的一面牆上裝了一塊大平面鏡。一輛汽車車尾向牆，車尾起初離鏡 %s m，以 %s %s 垂直向牆倒車。司機的眼睛在車尾前方 %s m（離鏡較遠）。' % (sf(d0, 2), sf(vr, 1), MS, sf(eye, 2)),
    r'A large plane mirror is fixed on a wall in a car park. A car reverses perpendicularly towards the wall at %s %s with its rear initially %s m from the mirror. The driver’s eye is %s m in front of the rear of the car (farther from the mirror).' % (sf(vr, 1), MS, sf(d0, 2), sf(eye, 2)),
    [P(1, 1, r'車尾與它的像以甚麼速率互相接近？', r'At what rate do the rear of the car and its image approach each other?',
       r'$2\times%s=%s$ %s。1A' % (sf(vr, 1), sf(2 * vr, 1), MS), r'$2\times%s=%s$ %s. 1A' % (sf(vr, 1), sf(2 * vr, 1), MS), '1A'),
     P(2, 2, r'司機在車尾與它的像相距 %s m 時停車。倒車了多少時間？' % sf(target, 2), r'The driver stops when the rear and its image are %s m apart. For how long has the car been reversing?' % sf(target, 2),
       r'$t=\dfrac{2\times%s-%s}{%s}$ 1M；$=%s$ s 1A' % (sf(d0, 2), sf(target, 2), sf(2 * vr, 1), sf(tt, 3)),
       r'$t=\dfrac{2\times%s-%s}{%s}$ 1M; $=%s$ s 1A' % (sf(d0, 2), sf(target, 2), sf(2 * vr, 1), sf(tt, 3)), '1M+1A'),
     P(2, 2, r'停車時，司機的眼睛與車尾的像相距多遠？', r'When the car stops, how far is the driver’s eye from the image of the rear of the car?',
       r'車尾離鏡 %s m，像在鏡後 %s m 1M；眼離鏡 $%s+%s=%s$ m，距離 $=%s$ m 1A' % (sf(dr, 1), sf(dr, 1), sf(dr, 1), sf(eye, 2), sf(dr + eye, 2), sf(2 * dr + eye, 2)),
       r'The rear is %s m from the mirror, its image %s m behind 1M; the eye is $%s+%s=%s$ m from the mirror, so the distance is %s m 1A' % (sf(dr, 1), sf(dr, 1), sf(dr, 1), sf(eye, 2), sf(dr + eye, 2), sf(2 * dr + eye, 2)), '1M+1A')]))
assert sf(tt, 3) == '6.25'

# =====================================================================
# S（20）
# =====================================================================
# ---------- 易 ----------
d = 28
Q.append(s(1, 2, 2,
    r'一個水樽放在一塊豎直平面鏡前 %d cm。求水樽與它的像之間的距離。' % d,
    r'A water bottle is placed %d cm in front of a vertical plane mirror. Find the distance between the bottle and its image.' % d,
    r'像距 = 物距 = %d cm 1M；距離 $=2\times%d=%d$ cm 1A' % (d, d, 2 * d),
    r'Image distance = object distance = %d cm 1M; distance $=2\times%d=%d$ cm 1A' % (d, d, 2 * d)))

di, bk = 1.9, 0.6
Q.append(s(1, 2, 2,
    r'一名學生在一塊豎直平面鏡中的像在鏡後 %s m。她向後退 %s m，求她與像之間的新距離。' % (sf(di, 2), sf(bk, 1)),
    r'A student’s image in a vertical plane mirror is %s m behind the mirror. She steps back %s m. Find the new distance between her and her image.' % (sf(di, 2), sf(bk, 1)),
    r'她離鏡 $%s+%s=%s$ m 1M；距離 $=2\times%s=%s$ m 1A' % (sf(di, 2), sf(bk, 1), sf(di + bk, 2), sf(di + bk, 2), sf(2 * (di + bk), 2)),
    r'She is $%s+%s=%s$ m from the mirror 1M; distance $=2\times%s=%s$ m 1A' % (sf(di, 2), sf(bk, 1), sf(di + bk, 2), sf(di + bk, 2), sf(2 * (di + bk), 2))))

v = 0.9
Q.append(s(1, 2, 2,
    r'一名學生以 %s %s 垂直走向一塊固定的平面鏡。求她與她的像互相接近的速率。' % (sf(v, 1), MS),
    r'A student walks perpendicularly towards a fixed plane mirror at %s %s. Find the rate at which she and her image approach each other.' % (sf(v, 1), MS),
    r'像以 %s %s 走近鏡 1M；接近速率 $=2\times%s=%s$ %s 1A' % (sf(v, 1), MS, sf(v, 1), sf(2 * v, 2), MS),
    r'The image approaches the mirror at %s %s 1M; approach rate $=2\times%s=%s$ %s 1A' % (sf(v, 1), MS, sf(v, 1), sf(2 * v, 2), MS)))

dm = 12
Q.append(s(1, 2, 2,
    r'一個物體固定不動。把它前面的平面鏡沿垂直於鏡面的方向移離物體 %d cm。求像移動的距離。' % dm,
    r'An object is fixed. The plane mirror in front of it is moved %d cm away from the object, perpendicular to the mirror surface. Find the distance moved by the image.' % dm,
    r'物距增加 %d cm，像距亦增加 %d cm 1M；像移動 $2\times%d=%d$ cm 1A' % (dm, dm, dm, 2 * dm),
    r'The object distance increases by %d cm, and so does the image distance 1M; the image moves $2\times%d=%d$ cm 1A' % (dm, dm, 2 * dm)))

ih, im = 3, 10
ah, am = mirror_time(ih, im)
Q.append(s(1, 2, 2,
    r'從平面鏡中看一個沒有數字的鐘，鐘的像看來顯示 %s。鐘實際顯示甚麼時間？' % clk(ih, im),
    r'A clock with no numerals is viewed in a plane mirror. Its image appears to show %s. What is the actual time?' % clk(ih, im),
    r'實際時間 = 12:00 − %s 1M；= %s 1A' % (clk(ih, im), clk(ah, am)),
    r'Actual time = 12:00 − %s 1M; = %s 1A' % (clk(ih, im), clk(ah, am))))
assert (ah, am) == (8, 50)

Q.append(s(1, 2, 2,
    r'在一張坐標紙上，一塊平面鏡豎立在直線 $x=5$ cm 上。一個點物體在 $(2\text{ cm},\,3\text{ cm})$。求像的坐標。',
    r'On a sheet of graph paper, a plane mirror stands along the line $x=5$ cm. A point object is at $(2\text{ cm},\,3\text{ cm})$. Find the coordinates of the image.',
    r'物體離鏡 3 cm，像在鏡後 3 cm 1M；像在 $(8\text{ cm},\,3\text{ cm})$ 1A',
    r'The object is 3 cm from the mirror, so the image is 3 cm behind it 1M; the image is at $(8\text{ cm},\,3\text{ cm})$ 1A'))

# ---------- 中 ----------
d0, v, t = 3.6, 0.6, 2.5
d1 = d0 - v * t
Q.append(s(2, 2, 3,
    r'一名學生起初在一塊豎直平面鏡前 %s m，以 %s %s 垂直走向鏡 %s s。求這時她與像之間的距離。' % (sf(d0, 2), sf(v, 1), MS, sf(t, 2)),
    r'A student, initially %s m in front of a vertical plane mirror, walks perpendicularly towards it at %s %s for %s s. Find the distance between her and her image at that moment.' % (sf(d0, 2), sf(v, 1), MS, sf(t, 2)),
    r'離鏡 $%s-%s\times%s=%s$ m 1M；距離 $=2\times%s=%s$ m 1A' % (sf(d0, 2), sf(v, 1), sf(t, 2), sf(d1, 2), sf(d1, 2), sf(2 * d1, 2)),
    r'Distance from mirror $=%s-%s\times%s=%s$ m 1M; separation $=2\times%s=%s$ m 1A' % (sf(d0, 2), sf(v, 1), sf(t, 2), sf(d1, 2), sf(d1, 2), sf(2 * d1, 2))))

d0, vm, t = 50, 4, 3
d1 = d0 - vm * t
Q.append(s(2, 2, 3,
    r'一個物體靜止在一塊豎直平面鏡前 %d cm。平面鏡以 %d %s 垂直移向物體 %d s。求這時物體與像之間的距離。' % (d0, vm, CMS, t),
    r'An object is at rest %d cm in front of a vertical plane mirror. The mirror moves perpendicularly towards the object at %d %s for %d s. Find the distance between the object and its image at that moment.' % (d0, vm, CMS, t),
    r'物距 $=%d-%d\times%d=%d$ cm 1M；距離 $=2\times%d=%d$ cm 1A' % (d0, vm, t, d1, d1, 2 * d1),
    r'Object distance $=%d-%d\times%d=%d$ cm 1M; distance $=2\times%d=%d$ cm 1A' % (d0, vm, t, d1, d1, 2 * d1)))

need, x = 6.0, 0.6
Lr = (need + x) / 2
Q.append(s(2, 3, 3,
    r'視力測試要求病人與視力表的像相距 %s m。視力表掛在一面牆上，平面鏡裝在對面牆上。病人坐在視力表前 %s m（在視力表與鏡之間）。兩面牆應相距多遠？' % (sf(need, 2), sf(x, 1)),
    r'An eye test requires the patient to be %s m from the image of the eye chart. The chart hangs on one wall and a plane mirror is on the opposite wall. The patient sits %s m in front of the chart (between the chart and the mirror). How far apart should the walls be?' % (sf(need, 2), sf(x, 1)),
    r'設兩牆相距 $L$：病人離鏡 $L-%s$，像在鏡後 $L$ 1M；$(L-%s)+L=%s$ 1M；$L=%s$ m 1A' % (sf(x, 1), sf(x, 1), sf(need, 2), sf(Lr, 2)),
    r'Let the separation be $L$: patient-to-mirror $=L-%s$, image $L$ behind mirror 1M; $(L-%s)+L=%s$ 1M; $L=%s$ m 1A' % (sf(x, 1), sf(x, 1), sf(need, 2), sf(Lr, 2))))

a_, b_, sep = 1.2, 2.0, 1.8
dd = math.hypot(sep, a_ + b_)
Q.append(s(2, 3, 3,
    r'兩名學生 A 和 B 站在一塊豎直平面鏡前，A 離鏡 %s m，B 離鏡 %s m，兩人沿與鏡面平行的方向相距 %s m。求 A 與 B 的像之間的距離。' % (sf(a_, 2), sf(b_, 2), sf(sep, 2)),
    r'Two students A and B stand in front of a vertical plane mirror; A is %s m and B is %s m from it, and they are %s m apart parallel to the mirror. Find the distance between A and the image of B.' % (sf(a_, 2), sf(b_, 2), sf(sep, 2)),
    r'B 的像在鏡後 %s m 1M；垂直方向相距 $%s+%s=%s$ m，$d=\sqrt{%s^2+%s^2}$ 1M；$=%s$ m 1A' % (sf(b_, 2), sf(a_, 2), sf(b_, 2), sf(a_ + b_, 2), sf(sep, 2), sf(a_ + b_, 2), sf(dd, 3)),
    r'The image of B is %s m behind the mirror 1M; perpendicular separation $=%s+%s=%s$ m, $d=\sqrt{%s^2+%s^2}$ 1M; $=%s$ m 1A' % (sf(b_, 2), sf(a_, 2), sf(b_, 2), sf(a_ + b_, 2), sf(sep, 2), sf(a_ + b_, 2), sf(dd, 3))))

hl, he, xh = 5.0, 1.6, 6.0
dd = math.hypot(xh, hl + he)
Q.append(s(2, 3, 3,
    r'晚上，湖面平靜，可視為一塊水平的平面鏡。湖邊一盞街燈離水面 %s m。一名學生的眼睛離水面 %s m，與街燈的水平距離為 %s m。求學生的眼睛與街燈的像之間的距離。' % (sf(hl, 2), sf(he, 2), sf(xh, 2)),
    r'At night a calm lake can be regarded as a horizontal plane mirror. A street lamp by the lake is %s m above the water. A student’s eye is %s m above the water, at a horizontal distance of %s m from the lamp. Find the distance between the student’s eye and the image of the lamp.' % (sf(hl, 2), sf(he, 2), sf(xh, 2)),
    r'像在水面下 %s m 1M；豎直相距 $%s+%s=%s$ m，$d=\sqrt{%s^2+%s^2}$ 1M；$=%s$ m 1A' % (sf(hl, 2), sf(hl, 2), sf(he, 2), sf(hl + he, 2), sf(xh, 2), sf(hl + he, 2), sf(dd, 3)),
    r'The image is %s m below the water surface 1M; vertical separation $=%s+%s=%s$ m, $d=\sqrt{%s^2+%s^2}$ 1M; $=%s$ m 1A' % (sf(hl, 2), sf(hl, 2), sf(he, 2), sf(hl + he, 2), sf(xh, 2), sf(hl + he, 2), sf(dd, 3))))

D, dX = 2.0, 0.5
iX = -dX
iXY = 2 * D - iX
Q.append(s(2, 3, 3,
    r'兩塊豎直平面鏡 X 和 Y 面對面互相平行，相距 %s m。一個物體在兩鏡之間，離 X %s m。由物體發出的光先被 X 反射、再被 Y 反射，形成一個像。求這個像與 Y 的距離。' % (sf(D, 2), sf(dX, 1)),
    r'Two vertical plane mirrors X and Y face each other in parallel, %s m apart. An object between them is %s m from X. Light from the object is reflected first by X and then by Y, forming an image. Find the distance of this image from Y.' % (sf(D, 2), sf(dX, 1)),
    r'物體在 X 中的像在 X 後 %s m 1M；這個像離 Y $%s+%s=%s$ m 1M；所以最後的像在 Y 後 %s m 1A' % (sf(dX, 1), sf(D, 2), sf(dX, 1), sf(D + dX, 2), sf(D + dX, 2)),
    r'The image in X is %s m behind X 1M; this image is $%s+%s=%s$ m from Y 1M; so the final image is %s m behind Y 1A' % (sf(dX, 1), sf(D, 2), sf(dX, 1), sf(D + dX, 2), sf(D + dX, 2))))

v, ang = 1.5, 30
rate = 2 * v * math.sin(math.radians(ang))
Q.append(s(2, 3, 3,
    r'一名學生以 %s %s 沿一條與鏡面成 $%d^\circ$ 的直線，斜向走近一塊固定的豎直平面鏡。求她與她的像之間的距離減少的速率。' % (sf(v, 2), MS, ang),
    r'A student walks at %s %s towards a fixed vertical plane mirror along a straight line at $%d^\circ$ to the mirror surface. Find the rate at which the distance between her and her image decreases.' % (sf(v, 2), MS, ang),
    r'垂直於鏡面的分量 $=%s\sin%d^\circ=%s$ %s 1M；平行分量不改變物像距離，速率 $=2\times%s$ 1M；$=%s$ %s 1A' % (sf(v, 2), ang, sf(v * 0.5, 3), MS, sf(v * 0.5, 3), sf(rate, 2), MS),
    r'Component perpendicular to the mirror $=%s\sin%d^\circ=%s$ %s 1M; the parallel component does not change the separation, so rate $=2\times%s$ 1M; $=%s$ %s 1A' % (sf(v, 2), ang, sf(v * 0.5, 3), MS, sf(v * 0.5, 3), sf(rate, 2), MS)))

de, bl = 1.6, 0.7
Q.append(s(2, 2, 2,
    r'晚上，一扇豎直的玻璃窗可視為一塊平面鏡。一名學生站在窗前 %s m，看見身後一盞燈的像剛好與窗外一支燈柱重疊（移動頭部時沒有視差）。燈在學生正後方 %s m。求燈柱與窗的距離。' % (sf(de, 2), sf(bl, 1)),
    r'At night a vertical glass window can be regarded as a plane mirror. A student stands %s m in front of the window and sees the image of a lamp behind her exactly at a lamp post outside (no parallax when she moves her head). The lamp is %s m directly behind her. Find the distance of the lamp post from the window.' % (sf(de, 2), sf(bl, 1)),
    r'燈離窗 $%s+%s=%s$ m 1M；沒有視差即燈的像在燈柱處，燈柱離窗 %s m 1A' % (sf(de, 2), sf(bl, 1), sf(de + bl, 2), sf(de + bl, 2)),
    r'The lamp is $%s+%s=%s$ m from the window 1M; no parallax means the image is at the post, so the post is %s m from the window 1A' % (sf(de, 2), sf(bl, 1), sf(de + bl, 2), sf(de + bl, 2))))

hb, vb = 6.0, 3.0
Q.append(s(2, 2, 3,
    r'一隻海鷗在平靜的水面上方 %s m，以 %s %s 豎直向下俯衝。水面可視為水平的平面鏡。求海鷗與它的像互相接近的速率，以及海鷗碰到水面所需的時間。' % (sf(hb, 2), sf(vb, 2), MS),
    r'A seagull %s m above calm water dives vertically downwards at %s %s. The water surface can be regarded as a horizontal plane mirror. Find the rate at which the seagull and its image approach each other, and the time taken for the seagull to reach the water.' % (sf(hb, 2), sf(vb, 2), MS),
    r'接近速率 $=2\times%s=%s$ %s 1A；$t=\dfrac{%s}{%s}=%s$ s 1A' % (sf(vb, 2), sf(2 * vb, 2), MS, sf(hb, 2), sf(vb, 2), sf(hb / vb, 2)),
    r'Approach rate $=2\times%s=%s$ %s 1A; $t=\dfrac{%s}{%s}=%s$ s 1A' % (sf(vb, 2), sf(2 * vb, 2), MS, sf(hb, 2), sf(vb, 2), sf(hb / vb, 2))))

Q.append(s(2, 3, 3,
    r'在一張坐標紙上，一塊平面鏡沿直線 $y=x$ 豎立（單位：cm）。一個點物體在 $(1,\,5)$。求像的坐標，以及物體與像之間的距離。',
    r'On a sheet of graph paper, a plane mirror stands along the line $y=x$ (unit: cm). A point object is at $(1,\,5)$. Find the coordinates of the image and the distance between the object and the image.',
    r'像在 $(5,\,1)$ 1A；距離 $=\sqrt{(5-1)^2+(1-5)^2}$ 1M；$=%s$ cm 1A' % sf(math.sqrt(32), 3),
    r'The image is at $(5,\,1)$ 1A; distance $=\sqrt{(5-1)^2+(1-5)^2}$ 1M; $=%s$ cm 1A' % sf(math.sqrt(32), 3)))

# ---------- 難 ----------
vp, vm = 1.1, 0.3
vi = 2 * vm - vp
Q.append(s(3, 3, 3,
    r'一名學生以 %s %s 垂直走向一塊豎直平面鏡，同時平面鏡以 %s %s 沿同一直線移離學生（兩者相對地面）。求學生的像相對地面的速度。' % (sf(vp, 2), MS, sf(vm, 1), MS),
    r'A student walks perpendicularly towards a vertical plane mirror at %s %s while the mirror moves away from her along the same line at %s %s (both relative to the ground). Find the velocity of her image relative to the ground.' % (sf(vp, 2), MS, sf(vm, 1), MS),
    r'學生相對鏡以 $%s-%s=%s$ %s 走近 1M；像相對鏡以 %s %s 走向學生方向，而鏡以 %s %s 移離學生 1M；像相對地面 $=%s-%s=%s$ %s，向着學生 1A' % (
        sf(vp, 2), sf(vm, 1), sf(vp - vm, 1), MS, sf(vp - vm, 1), MS, sf(vm, 1), MS, sf(vp - vm, 1), sf(vm, 1), sf(-vi, 1), MS),
    r'Relative to the mirror the student approaches at $%s-%s=%s$ %s 1M; relative to the mirror the image moves towards the student at %s %s, while the mirror moves away from her at %s %s 1M; image velocity $=%s-%s=%s$ %s towards the student 1A' % (
        sf(vp, 2), sf(vm, 1), sf(vp - vm, 1), MS, sf(vp - vm, 1), MS, sf(vm, 1), MS, sf(vp - vm, 1), sf(vm, 1), sf(-vi, 1), MS)))
assert sf(-vi, 1) == '0.5'

dm, ang = 0.50, 40
perp = dm * math.cos(math.radians(ang))
Q.append(s(3, 3, 3,
    r'一個物體靜止在一塊豎直平面鏡前。平面鏡沿一條與鏡面法線成 $%d^\circ$ 的直線移近物體 %s m，鏡面保持與原來平行。求像移動的距離。' % (ang, sf(dm, 2)),
    r'An object is at rest in front of a vertical plane mirror. The mirror moves %s m towards the object along a straight line at $%d^\circ$ to the normal of the mirror, staying parallel to its original position. Find the distance moved by the image.' % (sf(dm, 2), ang),
    r'只有沿法線的位移改變物距：$%s\cos%d^\circ=%s$ m 1M；物距及像距各減少 %s m 1M；像移動 $2\times%s=%s$ m 1A' % (sf(dm, 2), ang, sf(perp, 3), sf(perp, 3), sf(perp, 3), sf(2 * perp, 3)),
    r'Only the displacement along the normal changes the object distance: $%s\cos%d^\circ=%s$ m 1M; object and image distances each decrease by %s m 1M; the image moves $2\times%s=%s$ m 1A' % (sf(dm, 2), ang, sf(perp, 3), sf(perp, 3), sf(perp, 3), sf(2 * perp, 3))))

vd, vb_, gap, tt = 18.0, 24.0, 30.0, 3.0
Q.append(s(3, 3, 3,
    r'一輛巴士以 %s %s 在直路上行駛，後面一輛私家車以 %s %s 在同一方向行駛。某一刻私家車與巴士的平面倒後鏡相距 %s m。求 %s s 後私家車的像與倒後鏡的距離。' % (sf(vd, 2), MS, sf(vb_, 2), MS, sf(gap, 2), sf(tt, 2)),
    r'A bus travels along a straight road at %s %s and a car behind it travels in the same direction at %s %s. At a certain instant the car is %s m from the bus’s plane rear-view mirror. Find the distance between the image of the car and the mirror %s s later.' % (sf(vd, 2), MS, sf(vb_, 2), MS, sf(gap, 2), sf(tt, 2)),
    r'私家車相對鏡的速率 $=%s-%s=%s$ %s 1M；%s s 後相距 $%s-%s\times%s=%s$ m 1M；像在鏡後 %s m 1A' % (
        sf(vb_, 2), sf(vd, 2), sf(vb_ - vd, 1), MS, sf(tt, 2), sf(gap, 2), sf(vb_ - vd, 1), sf(tt, 2), sf(gap - (vb_ - vd) * tt, 2), sf(gap - (vb_ - vd) * tt, 2)),
    r'Speed of the car relative to the mirror $=%s-%s=%s$ %s 1M; after %s s the separation is $%s-%s\times%s=%s$ m 1M; the image is %s m behind the mirror 1A' % (
        sf(vb_, 2), sf(vd, 2), sf(vb_ - vd, 1), MS, sf(tt, 2), sf(gap, 2), sf(vb_ - vd, 1), sf(tt, 2), sf(gap - (vb_ - vd) * tt, 2), sf(gap - (vb_ - vd) * tt, 2))))

v, ang = 2.0, 60
rel = 2 * v * math.cos(math.radians(ang))
Q.append(s(3, 3, 3,
    r'一個物體以 %s %s 沿一條與鏡面法線成 $%d^\circ$ 的直線，斜向移近一塊固定的豎直平面鏡。求像相對於物體的速率。' % (sf(v, 2), MS, ang),
    r'An object moves at %s %s towards a fixed vertical plane mirror along a straight line at $%d^\circ$ to the normal of the mirror. Find the speed of the image relative to the object.' % (sf(v, 2), MS, ang),
    r'沿法線分量 $=%s\cos%d^\circ=%s$ %s；平行分量物像相同，相對抵消 1M；沿法線方向物像速度相反，相對速率 $=2\times%s$ 1M；$=%s$ %s 1A' % (sf(v, 2), ang, sf(v * 0.5, 2), MS, sf(v * 0.5, 2), sf(rel, 2), MS),
    r'Component along the normal $=%s\cos%d^\circ=%s$ %s; the parallel components are equal and cancel 1M; along the normal the velocities are opposite, so relative speed $=2\times%s$ 1M; $=%s$ %s 1A' % (sf(v, 2), ang, sf(v * 0.5, 2), MS, sf(v * 0.5, 2), sf(rel, 2), MS)))


# =====================================================================
def _selfcheck():
    from collections import Counter
    for opts, cor, let in CHECK:
        assert opts['ABCD'.index(let)] == cor, (opts, cor, let)
        assert len(set(opts)) == 4, opts
    for q in Q:
        assert q['topic'] in TOPICS
        for k in ('zh', 'en'):
            assert '上題' not in q[k] and 'previous question' not in q[k]
        if q['kind'] == 'MC':
            for k in ('opts', 'opts_zh', 'opts_en'):
                if k in q:
                    assert len(set(q[k])) == 4, q[k]
        if q['kind'] == 'SQ':
            assert 2 <= sum(p['marks'] for p in q['parts']) <= 8, q['zh'][:30]
            assert 2 <= len(q['parts']) <= 4
        if q['kind'] == 'S':
            assert 2 <= q['marks'] <= 3
    cnt = Counter((q['topic'], q['kind']) for q in Q)
    assert cnt == {('image', 'MC'): 50, ('image', 'SQ'): 30, ('image', 'S'): 20}, cnt
    dd = Counter(q['diff'] for q in Q)
    assert len(Q) == 100 and 25 <= dd[1] <= 35 and 45 <= dd[2] <= 55 and 15 <= dd[3] <= 25, dd
    return dd, Counter(q['answer'] for q in Q if q['kind'] == 'MC')


_selfcheck()

if __name__ == '__main__':
    print(_selfcheck())
    from collections import Counter
    for k in ('MC', 'SQ', 'S'):
        print(k, Counter(q['diff'] for q in Q if q['kind'] == k))
