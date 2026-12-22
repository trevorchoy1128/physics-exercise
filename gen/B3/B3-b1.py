# B3 新題批次 B3-b1：常見的力及重量（forces）、隔離體圖（fbd）
import math
import random
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))

TOPICS = {
    'forces': {'zh': '常見的力及重量', 'en': 'Common forces and weight'},
    'fbd': {'zh': '隔離體圖', 'en': 'Free-body diagrams'},
}

g = 9.81
gm = 1.63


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
    from decimal import Decimal, ROUND_HALF_UP
    e = math.floor(math.log10(abs(x)))
    m = Decimal(repr(x / 10 ** e)).quantize(Decimal(1).scaleb(-(n - 1)), rounding=ROUND_HALF_UP)
    if m >= 10:
        e += 1
        m = Decimal(repr(x / 10 ** e)).quantize(Decimal(1).scaleb(-(n - 1)), rounding=ROUND_HALF_UP)
    return r'%s\times10^{%d}' % (m, e)


# ---------------- 圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round,>={Stealth[length=2.3mm]}]'
END = r'\end{tikzpicture}'


def ground(x1, x2, y=0.0):
    s = r'\draw[thick] (%.2f,%.2f) -- (%.2f,%.2f);' % (x1, y, x2, y)
    x = x1 + 0.1
    while x <= x2 + 1e-9:
        s += r'\draw[thin] (%.2f,%.2f) -- (%.2f,%.2f);' % (x, y, x - 0.15, y - 0.15)
        x += 0.25
    return s


def ceiling(x1, x2, y):
    s = r'\draw[thick] (%.2f,%.2f) -- (%.2f,%.2f);' % (x1, y, x2, y)
    x = x1 + 0.1
    while x <= x2 + 1e-9:
        s += r'\draw[thin] (%.2f,%.2f) -- (%.2f,%.2f);' % (x - 0.15, y, x, y + 0.15)
        x += 0.25
    return s


def wall(x, y1, y2, side='right'):
    """豎直牆，斜線在 side 一邊。"""
    k = 1 if side == 'right' else -1
    s = r'\draw[thick] (%.2f,%.2f) -- (%.2f,%.2f);' % (x, y1, x, y2)
    y = y1 + 0.1
    while y <= y2 + 1e-9:
        s += r'\draw[thin] (%.2f,%.2f) -- (%.2f,%.2f);' % (x, y, x + 0.15 * k, y - 0.15)
        y += 0.25
    return s


def box(x1, y1, x2, y2, lab=None, fill='gray!15'):
    s = r'\filldraw[fill=%s,draw=black,thick] (%.3f,%.3f) rectangle (%.3f,%.3f);' % (fill, x1, y1, x2, y2)
    if lab:
        s += r'\node at (%.3f,%.3f) {%s};' % ((x1 + x2) / 2, (y1 + y2) / 2, lab)
    return s


def arr(x, y, dx, dy, lab=None, pos=None, thick='very thick', mid=False):
    if pos is None:
        if abs(dy) >= abs(dx):
            pos = 'above' if dy > 0 else 'below'
        else:
            pos = 'right' if dx > 0 else 'left'
    s = r'\draw[->,%s] (%.3f,%.3f) -- (%.3f,%.3f)' % (thick, x, y, x + dx, y + dy)
    if lab:
        s += r' node[%s%s,inner sep=2pt] {%s}' % ('midway,' if mid else '', pos, lab)
    return s + ';'


def motion(x, y, L, length=1.0, txt=None, left=False):
    """運動方向箭咀（細線）。"""
    t = txt or {'zh': '運動方向', 'en': 'direction of motion'}[L]
    dx = -length if left else length
    return (r'\draw[->,thin] (%.2f,%.2f) -- (%.2f,%.2f);' % (x, y, x + dx, y) +
            r'\node[above,inner sep=1pt,font=\footnotesize] at (%.2f,%.2f) {%s};' % (x + dx / 2, y + 0.12, t))


def fbd(forces, w=0.7, h=0.55, lab=None, x0=0.0, y0=0.0):
    """隔離體圖：方塊中心 (x0,y0)，forces = [(方向 u/d/l/r, 長度, 標籤, 沿邊偏移)]。箭咀由方塊邊緣出發。"""
    s = box(x0 - w / 2, y0 - h / 2, x0 + w / 2, y0 + h / 2, lab)
    for f in forces:
        d, ln, lb = f[0], f[1], f[2]
        off = f[3] if len(f) > 3 else 0.0
        ps = f[4] if len(f) > 4 else None
        if d == 'u':
            s += arr(x0 + off, y0 + h / 2, 0, ln, lb, ps)
        elif d == 'd':
            s += arr(x0 + off, y0 - h / 2, 0, -ln, lb, ps)
        elif d == 'r':
            s += arr(x0 + w / 2, y0 + off, ln, 0, lb, ps)
        else:
            s += arr(x0 - w / 2, y0 + off, -ln, 0, lb, ps)
    return s


def opt4(panels, sep=3.6, top=1.7):
    """四個選項圖並排；panels 已按 A–D 次序。"""
    s = PIC
    for i, p in enumerate(panels):
        s += r'\begin{scope}[shift={(%.2f,0)}]%s\node[font=\sffamily\bfseries] at (-1.2,%.2f) {%s};\end{scope}' % (
            i * sep, p, top, 'ABCD'[i])
    return s + END


def stick(x, y, h=1.7, arms=None, legs='stand', head=True):
    """簡單人形：(x,y) 雙腳中點。arms=(dx,dy) 手的終點（相對肩）。"""
    hip = y + 0.45 * h
    sh = y + 0.78 * h
    r = 0.1 * h
    s = r'\draw[thick] (%.3f,%.3f) circle (%.3f);' % (x, sh + r + 0.02, r)
    s += r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (x, sh, x, hip)
    if legs == 'stand':
        s += r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f) (%.3f,%.3f) -- (%.3f,%.3f);' % (x, hip, x - 0.15 * h, y, x, hip, x + 0.15 * h, y)
    else:
        lx, rx = legs
        s += r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f) (%.3f,%.3f) -- (%.3f,%.3f);' % (x, hip, x + lx, y, x, hip, x + rx, y)
    if arms is None:
        s += r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f) (%.3f,%.3f) -- (%.3f,%.3f);' % (x, sh - 0.05, x - 0.2 * h, hip, x, sh - 0.05, x + 0.2 * h, hip)
    else:
        s += r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (x, sh - 0.05, x + arms[0], sh - 0.05 + arms[1])
    return s


def table(rows, cw=1.3, hw=2.6, rh=0.62):
    """rows: [(標題, [值...]), ...]。"""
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


def figs(fn, *a, **k):
    return {'fig_zh': fn('zh', *a, **k), 'fig_en': fn('en', *a, **k)}


# ---------------- 題目 helper ----------------
CHECK = []
_LET = list('A' * 13 + 'B' * 13 + 'C' * 12 + 'D' * 12)
random.Random(31).shuffle(_LET)
_it = iter(_LET)


def nxt():
    return next(_it)


def mc(topic, diff, zh, en, correct, wrong, why_zh, why_en, letter=None, **kw):
    letter = letter or nxt()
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


def mcfig(topic, diff, zh, en, correct_panel, wrong_panels, why_zh, why_en, sep=3.6, top=1.7, pre=None):
    """選項是圖：correct_panel 放到抽到的字母位置；why 中用 {A}{B}... 不方便，所以 why 傳入 function(letters)。"""
    letter = nxt()
    pos = 'ABCD'.index(letter)
    pan = list(wrong_panels)
    pan.insert(pos, correct_panel)
    # 錯誤選項的字母（按 wrong_panels 原次序）
    wl = [L for L in 'ABCD' if L != letter]
    d = {'kind': 'MC', 'diff': diff, 'topic': topic, 'zh': zh, 'en': en, 'answer': letter,
         'opts': ['A', 'B', 'C', 'D'], 'optfig': True,
         'why_zh': why_zh(letter, wl), 'why_en': why_en(letter, wl)}
    if pre:
        d['fig_zh'] = opt4(pan, sep, top).replace(END, pre('zh') + END)
        d['fig_en'] = opt4(pan, sep, top).replace(END, pre('en') + END)
    else:
        d['fig'] = opt4(pan, sep, top)
    CHECK.append((d['opts'], letter, letter))
    return d


def st(n):
    m = {'1': ('只有 (1)', '(1) only'), '2': ('只有 (2)', '(2) only'), '3': ('只有 (3)', '(3) only'),
         '12': ('只有 (1) 和 (2)', '(1) and (2) only'), '13': ('只有 (1) 和 (3)', '(1) and (3) only'),
         '23': ('只有 (2) 和 (3)', '(2) and (3) only'), '123': ('(1)、(2) 和 (3)', '(1), (2) and (3)')}
    return m[n]


def sq(topic, diff, zh, en, parts, **kw):
    d = {'kind': 'SQ', 'diff': diff, 'topic': topic, 'zh': zh, 'en': en, 'parts': parts}
    d.update(kw)
    return d


def P(marks, lines, zh, en, ms_zh, ms_en, mark, **kw):
    d = {'marks': marks, 'lines': lines, 'zh': zh, 'en': en, 'ms_zh': ms_zh, 'ms_en': ms_en, 'mark': mark}
    d.update(kw)
    return d


def s(topic, diff, marks, lines, zh, en, ans_zh, ans_en, **kw):
    d = {'kind': 'S', 'diff': diff, 'topic': topic, 'marks': marks, 'lines': lines, 'zh': zh, 'en': en,
         'ans_zh': ans_zh, 'ans_en': ans_en}
    d.update(kw)
    return d


Q = []
G = r'（取 $g=9.81$ m s$^{-2}$）'
GE = r'(Take $g=9.81$ m s$^{-2}$.)'
LEG = r'圖中 $W$：重量，$R$：正向反作用力，$T$：張力，$f$：摩擦力。'
LEGE = r'In the diagrams, $W$: weight, $R$: normal reaction, $T$: tension, $f$: friction.'

# =====================================================================
# forces — MC (17)
# =====================================================================
T = 'forces'

# F1 易：書包重量
m = 3.6
W = m * g
Q.append(mc(T, 1,
    r'一個書包的質量是 3.6 kg。書包在地球表面的重量是多少？' + G,
    r'A school bag has a mass of 3.6 kg. What is its weight on the Earth’s surface? ' + GE,
    sf(W) + ' N', ['3.6 N', sf(m / g) + ' N', r'$%s$ N' % sci(3600 * g)],
    r'$W=mg=3.6\times9.81=%s$ N。3.6 N：把質量當作重量；%s N：用 $m\div g$；$%s$ N：把 3.6 kg 當作 3600 g 代入。' % (sf(W), sf(m / g), sci(3600 * g)),
    r'$W=mg=3.6\times9.81=%s$ N. 3.6 N: mass taken as weight; %s N: $m\div g$ used; $%s$ N: 3.6 kg substituted as 3600 g.' % (sf(W), sf(m / g), sci(3600 * g))))

# F2 易：質量與重量判斷
Q.append(mc(T, 1,
    r'下列哪些有關質量和重量的描述是正確的？\\(1) 質量的單位是 kg，重量的單位是 N。\\(2) 把一個物體由地球帶到月球，它的質量會減少。\\(3) 重量是一個力，方向豎直向下（指向地球中心）。',
    r'Which of the following statements about mass and weight are correct?\\(1) The unit of mass is kg and the unit of weight is N.\\(2) When an object is taken from the Earth to the Moon, its mass decreases.\\(3) Weight is a force, directed vertically downwards (towards the centre of the Earth).',
    st('13'), [st('1'), st('12'), st('123')],
    r'(1) 正確。(2) 錯：質量是物體所含物質的多少，不隨地點改變；在月球上減少的是重量。(3) 正確：重量是地球對物體的引力。',
    r'(1) Correct. (2) Wrong: mass is the quantity of matter in the object and does not depend on location; it is the weight that decreases on the Moon. (3) Correct: weight is the gravitational pull of the Earth on the object.'))

# F3 易：月球車模型
m = 18.0
Wm = m * gm
Q.append(mc(T, 1,
    r'一部質量為 18.0 kg 的月球車模型被運到月球表面。月球表面的重力加速度為 1.63 m s$^{-2}$。月球車在月球上的質量和重量分別是多少？',
    r'A model lunar rover of mass 18.0 kg is taken to the surface of the Moon, where the acceleration due to gravity is 1.63 m s$^{-2}$. What are the mass and the weight of the rover on the Moon?',
    ('質量 18.0 kg，重量 %s N' % sf(Wm), 'mass 18.0 kg, weight %s N' % sf(Wm)),
    [('質量 18.0 kg，重量 %s N' % sf(m * g), 'mass 18.0 kg, weight %s N' % sf(m * g)),
     ('質量 %s kg，重量 %s N' % (sf(m * gm / g), sf(Wm)), 'mass %s kg, weight %s N' % (sf(m * gm / g), sf(Wm))),
     ('質量 %s kg，重量 %s N' % (sf(m * gm / g), sf(m * g)), 'mass %s kg, weight %s N' % (sf(m * gm / g), sf(m * g)))],
    r'質量不隨地點改變，仍是 18.0 kg；月球上的重量 $W=mg_\text{月}=18.0\times1.63=%s$ N。%s N 是地球上的重量；%s kg 是誤以為質量也按比例減少。' % (sf(Wm), sf(m * g), sf(m * gm / g)),
    r'Mass does not change with location: still 18.0 kg. Weight on the Moon $W=mg_\text{Moon}=18.0\times1.63=%s$ N. %s N is the weight on the Earth; %s kg wrongly assumes that the mass is reduced in proportion.' % (sf(Wm), sf(m * g), sf(m * gm / g))))

# F4 中：彈簧秤在行星 X
WE, gx = 14.7, 3.70
mm = WE / g
Wx = mm * gx
Q.append(mc(T, 2,
    r'一個物體掛在彈簧秤下，在地球表面時彈簧秤讀數為 14.7 N。把物體和彈簧秤帶到行星 X 的表面，該處的重力加速度為 3.70 m s$^{-2}$。彈簧秤在行星 X 上的讀數是多少？' + G,
    r'An object hangs from a spring balance. On the Earth’s surface the reading is 14.7 N. The object and the balance are taken to the surface of planet X, where the acceleration due to gravity is 3.70 m s$^{-2}$. What is the reading of the spring balance on planet X? ' + GE,
    sf(Wx) + ' N', ['14.7 N', sf(WE * g / gx) + ' N', sf(mm) + ' N'],
    r'質量 $m=\dfrac{14.7}{9.81}=%s$ kg（不變）；在 X 上 $W=mg_X=%s\times3.70=%s$ N。14.7 N：誤以為讀數不變；%s N：比例倒轉；%s N：把質量的數值當作讀數。' % (sf(mm), sf(mm), sf(Wx), sf(WE * g / gx), sf(mm)),
    r'Mass $m=\dfrac{14.7}{9.81}=%s$ kg (unchanged); on X, $W=mg_X=%s\times3.70=%s$ N. 14.7 N: reading wrongly assumed unchanged; %s N: ratio inverted; %s N: the value of the mass taken as the reading.' % (sf(mm), sf(mm), sf(Wx), sf(WE * g / gx), sf(mm))))

# F5 易：非接觸力
Q.append(mc(T, 1,
    r'下列哪一個力是不需要接觸也能作用於物體的力？',
    r'Which of the following forces can act on an object without contact?',
    ('重量', 'weight'), [('正向反作用力', 'normal reaction'), ('摩擦力', 'friction'), ('繩的張力', 'tension in a string')],
    r'重量是地球對物體的引力，即使物體與地球沒有接觸（例如在空中下墜）也存在。正向反作用力、摩擦力和張力都要有接觸（表面或繩）才會出現。',
    r'Weight is the gravitational pull of the Earth, which acts even when the object is not touching the Earth (e.g. while falling). Normal reaction, friction and tension all need contact (with a surface or a string).'))


# F6 中：牆的正向反作用力方向
def f6(L):
    t = {'zh': '牆', 'en': 'wall'}[L]
    b = PIC + wall(2.0, -0.2, 2.0, 'right') + ground(-1.6, 2.6, -0.2)
    b += box(1.3, 0.45, 2.0, 1.15, 'X')
    b += arr(-0.2, 0.8, 1.45, 0, '$P$', 'above', mid=True)
    b += r'\node[right] at (2.25,1.6) {%s};' % t
    return b + END


Q.append(mc(T, 2,
    r'一名學生用一個水平力 $P$ 把木塊 X 壓在一幅豎直的牆上，木塊保持靜止，如下圖所示。牆對木塊的正向反作用力的方向是怎樣的？',
    r'A student presses a wooden block X against a vertical wall with a horizontal force $P$. The block stays at rest, as shown below. What is the direction of the normal reaction exerted by the wall on the block?',
    ('水平向左（離開牆）', 'horizontally to the left (away from the wall)'),
    [('水平向右（指向牆）', 'horizontally to the right (towards the wall)'), ('豎直向上', 'vertically upwards'), ('豎直向下', 'vertically downwards')],
    r'正向反作用力垂直於接觸面，並由接觸面推離。牆面是豎直的，所以牆對木塊的正向反作用力水平向左。豎直向上的力是牆對木塊的摩擦力（與重量平衡），不是正向反作用力。',
    r'A normal reaction is perpendicular to the contact surface and pushes away from it. The wall surface is vertical, so the normal reaction on the block is horizontal, to the left. The vertical upward force is the friction from the wall (balancing the weight), not the normal reaction.',
    **figs(f6)))

# F7 易：吊燈張力
m = 1.8
Q.append(mc(T, 1,
    r'一盞質量為 1.8 kg 的吊燈由一條豎直的輕繩掛在天花板下，保持靜止。繩的張力是多少？' + G,
    r'A lamp of mass 1.8 kg hangs at rest from the ceiling by a vertical light string. What is the tension in the string? ' + GE,
    sf(m * g) + ' N', ['1.8 N', sf(m * g / 2) + ' N', sf(2 * m * g) + ' N'],
    r'吊燈靜止，合力為零：$T=W=mg=1.8\times9.81=%s$ N。1.8 N：把質量當作力；%s N 及 %s N：誤把重量減半或加倍。' % (sf(m * g), sf(m * g / 2), sf(2 * m * g)),
    r'The lamp is at rest, so the net force is zero: $T=W=mg=1.8\times9.81=%s$ N. 1.8 N: mass taken as a force; %s N and %s N: weight wrongly halved or doubled.' % (sf(m * g), sf(m * g / 2), sf(2 * m * g))))


# F8 中：手按書
def f8(L):
    t = {'zh': '桌面', 'en': 'table'}[L]
    b = PIC + ground(-1.6, 1.6, 0)
    b += box(-0.6, 0, 0.6, 0.45, {'zh': '書', 'en': 'book'}[L])
    b += arr(0, 1.45, 0, -1.05, '5.0 N', 'right', mid=True)
    b += r'\node[below right] at (0.9,-0.2) {%s};' % t
    return b + END


mb, Ph = 0.80, 5.0
R8 = mb * g + Ph
Q.append(mc(T, 2,
    r'一本質量為 0.80 kg 的書放在水平桌面上。一名學生用手對書施加一個 5.0 N 豎直向下的力，書保持靜止，如下圖所示。桌面對書的正向反作用力是多少？' + G,
    r'A book of mass 0.80 kg lies on a horizontal table. A student pushes vertically downwards on the book with a force of 5.0 N, and the book stays at rest, as shown below. What is the normal reaction exerted by the table on the book? ' + GE,
    sf(R8) + ' N', [sf(mb * g) + ' N', '5.0 N', sf(mb * g - Ph) + ' N'],
    r'書受三個豎直的力：$W=%s$ N 向下、手的推力 5.0 N 向下、$R$ 向上。靜止時 $R=W+5.0=%s$ N。%s N：漏了手的推力；5.0 N：只計手的推力；%s N：把推力當作向上。' % (sf(mb * g), sf(R8), sf(mb * g), sf(mb * g - Ph)),
    r'Three vertical forces act on the book: $W=%s$ N down, the push 5.0 N down and $R$ up. At rest, $R=W+5.0=%s$ N. %s N: the push is omitted; 5.0 N: only the push is counted; %s N: the push is taken as upward.' % (sf(mb * g), sf(R8), sf(mb * g), sf(mb * g - Ph)),
    **figs(f8)))

# F9 中：繩向上拉玩具
mt, Tu = 0.30, 1.2
R9 = mt * g - Tu
Q.append(mc(T, 2,
    r'一個質量為 0.30 kg 的玩具放在水平桌面上。一條繫在玩具上的繩被豎直向上拉，張力為 1.2 N，玩具仍然留在桌面上靜止。桌面對玩具的正向反作用力是多少？' + G,
    r'A toy of mass 0.30 kg rests on a horizontal table. A string tied to the toy is pulled vertically upwards with a tension of 1.2 N, and the toy stays at rest on the table. What is the normal reaction exerted by the table on the toy? ' + GE,
    sf(R9) + ' N', [sf(mt * g + Tu) + ' N', '1.2 N', sf(mt * g) + ' N'],
    r'向上的力：$R$ 和 $T$；向下的力：$W=%s$ N。靜止時 $R+T=W$，$R=%s-1.2=%s$ N。%s N：把張力當作向下；%s N：漏了張力。' % (sf(mt * g), sf(mt * g), sf(R9), sf(mt * g + Tu), sf(mt * g)),
    r'Upward forces: $R$ and $T$; downward: $W=%s$ N. At rest $R+T=W$, so $R=%s-1.2=%s$ N. %s N: tension taken as downward; %s N: tension omitted.' % (sf(mt * g), sf(mt * g), sf(R9), sf(mt * g + Tu), sf(mt * g))))

# F10 中：空氣阻力判斷
Q.append(mc(T, 2,
    r'下列哪些有關空氣阻力的描述是正確的？\\(1) 物體相對空氣的速率愈高，所受的空氣阻力愈大。\\(2) 空氣阻力的方向與物體相對空氣的運動方向相反。\\(3) 物體所受的空氣阻力與物體的形狀無關。',
    r'Which of the following statements about air resistance are correct?\\(1) The higher the speed of an object relative to the air, the greater the air resistance on it.\\(2) Air resistance acts in the direction opposite to the motion of the object relative to the air.\\(3) The air resistance on an object does not depend on its shape.',
    st('12'), [st('1'), st('2'), st('123')],
    r'(1)、(2) 正確。(3) 錯：空氣阻力與物體的形狀及截面面積有關，例如流線型的物體所受的空氣阻力較小，降落傘張開後空氣阻力大增。',
    r'(1) and (2) are correct. (3) Wrong: air resistance depends on the shape and cross-sectional area; a streamlined object experiences less air resistance, and opening a parachute greatly increases it.'))


# F11 中：兩人推櫃
def f11(L):
    b = PIC + ground(-2.2, 2.2, 0)
    b += box(-0.7, 0, 0.7, 1.3, {'zh': '櫃', 'en': 'cabinet'}[L])
    b += arr(-2.0, 0.65, 1.3, 0, '40 N', 'above', mid=True)
    b += arr(2.0, 0.65, -1.3, 0, '25 N', 'above', mid=True)
    return b + END


Q.append(mc(T, 2,
    r'兩名學生在粗糙的水平地面上推一個櫃，一人用 40 N 水平向右推，另一人用 25 N 水平向左推，櫃保持靜止，如下圖所示。地面對櫃的摩擦力是多少？',
    r'Two students push a cabinet on a rough horizontal floor. One pushes horizontally to the right with 40 N and the other horizontally to the left with 25 N. The cabinet stays at rest, as shown below. What is the friction exerted by the floor on the cabinet?',
    ('15 N，向左', '15 N, to the left'), [('15 N，向右', '15 N, to the right'), ('65 N，向左', '65 N, to the left'), ('零', 'zero')],
    r'櫃靜止，水平合力為零。兩個推力的合力是 $40-25=15$ N 向右，所以靜摩擦力是 15 N 向左。65 N：把兩個推力相加；零：誤以為靜止時沒有摩擦力。',
    r'The cabinet is at rest, so the horizontal net force is zero. The two pushes give $40-25=15$ N to the right, so the static friction is 15 N to the left. 65 N: the pushes are added; zero: friction wrongly assumed absent at rest.',
    **figs(f11)))


# F12 中：W–m 線圖（行星）
def f12(L):
    u = 0.7
    b = PIC
    for i in range(9):
        b += r'\draw[gray!50,thin] (%.2f,0) -- (%.2f,%.2f);' % (i * u, i * u, 6 * u)
    for j in range(7):
        b += r'\draw[gray!50,thin] (0,%.2f) -- (%.2f,%.2f);' % (j * u, 8 * u, j * u)
    b += r'\draw[->,thick] (0,0) -- (%.2f,0) node[right] {$m$ / kg};' % (8 * u + 0.4)
    b += r'\draw[->,thick] (0,0) -- (0,%.2f) node[above] {$W$ / N};' % (6 * u + 0.4)
    for i in range(0, 9, 2):
        b += r'\node[below,font=\footnotesize] at (%.2f,0) {%d};' % (i * u, i)
    for j in range(0, 7):
        b += r'\node[left,font=\footnotesize] at (0,%.2f) {%d};' % (j * u, j * 5)
    b += r'\draw[very thick] (0,0) -- (%.2f,%.2f);' % (8 * u, 30 / 5 * u)
    return b + END


gp = 30 / 8
mp = 18.0 / gp
WE12 = mp * g
Q.append(mc(T, 2,
    r'一名學生在某行星的表面量度不同質量 $m$ 的物體的重量 $W$，結果如下圖所示。一個物體在該行星上的重量是 18.0 N，它在地球表面的重量是多少？' + G,
    r'A student measures the weight $W$ of objects of different masses $m$ on the surface of a planet. The results are shown in the graph below. An object weighs 18.0 N on this planet. What is its weight on the Earth’s surface? ' + GE,
    sf(WE12) + ' N', [sf(18.0 * gp / g) + ' N', sf(mp) + ' N', sf(18.0 * g) + ' N'],
    r'斜率 $=\dfrac{30}{8}=%s$ N kg$^{-1}$，即該行星的 $g$。物體質量 $m=\dfrac{18.0}{%s}=%s$ kg；地球上 $W=%s\times9.81=%s$ N。%s N：比例倒轉；%s N：把質量的數值當作重量；%s N：直接把 18.0 乘以 9.81。' % (
        sf(gp), sf(gp), sf(mp), sf(mp), sf(WE12), sf(18.0 * gp / g), sf(mp), sf(18.0 * g)),
    r'Slope $=\dfrac{30}{8}=%s$ N kg$^{-1}$, which is $g$ on the planet. Mass $m=\dfrac{18.0}{%s}=%s$ kg; on the Earth $W=%s\times9.81=%s$ N. %s N: ratio inverted; %s N: the value of the mass taken as the weight; %s N: 18.0 multiplied directly by 9.81.' % (
        sf(gp), sf(gp), sf(mp), sf(mp), sf(WE12), sf(18.0 * gp / g), sf(mp), sf(18.0 * g)),
    **figs(f12)))

# F13 難：廚房彈簧秤（以 kg 刻度）在月球
mf = 1.50
rd = mf * gm / g
Q.append(mc(T, 3,
    r'一個彈簧式廚房磅在地球上校準，讀數以 kg 顯示（讀數 = 所受壓力 $\div$ 9.81 N kg$^{-1}$）。在月球表面（重力加速度 1.63 m s$^{-2}$）把一包 1.50 kg 的麵粉放在這個磅上，讀數是多少？',
    r'A spring kitchen scale is calibrated on the Earth and reads in kg (reading = force on it $\div$ 9.81 N kg$^{-1}$). On the surface of the Moon (acceleration due to gravity 1.63 m s$^{-2}$), a 1.50 kg bag of flour is placed on the scale. What is the reading?',
    sf(rd) + ' kg', ['1.50 kg', sf(mf * g / gm) + ' kg', sf(mf * gm) + ' kg'],
    r'麵粉靜止，壓在磅上的力等於它在月球上的重量 $1.50\times1.63=%s$ N；讀數 $=\dfrac{%s}{9.81}=%s$ kg。1.50 kg：誤以為彈簧磅量度質量；%s kg：比例倒轉；%s kg：把月球上的重量（以 N 計）當作讀數。' % (sf(mf * gm), sf(mf * gm), sf(rd), sf(mf * g / gm), sf(mf * gm)),
    r'The flour is at rest, so the force on the scale equals its weight on the Moon, $1.50\times1.63=%s$ N; reading $=\dfrac{%s}{9.81}=%s$ kg. 1.50 kg: the spring scale wrongly assumed to measure mass; %s kg: ratio inverted; %s kg: the weight on the Moon (in N) taken as the reading.' % (sf(mf * gm), sf(mf * gm), sf(rd), sf(mf * g / gm), sf(mf * gm))))

# F14 中：由兩地重量求行星 g
W1, W2 = 60.0, 22.7
gP = W2 / W1 * g
Q.append(mc(T, 2,
    r'一個物體在地球表面的重量是 60.0 N，在行星 P 表面的重量是 22.7 N。行星 P 表面的重力加速度是多少？' + G,
    r'An object weighs 60.0 N on the Earth’s surface and 22.7 N on the surface of planet P. What is the acceleration due to gravity on the surface of planet P? ' + GE,
    sf(gP) + r' m s$^{-2}$', [sf(W2 / W1) + r' m s$^{-2}$', sf(W1 / W2 * g) + r' m s$^{-2}$', sf(W1 / W2) + r' m s$^{-2}$'],
    r'質量 $m=\dfrac{60.0}{9.81}=%s$ kg；$g_P=\dfrac{22.7}{%s}=%s$ m s$^{-2}$（即 $9.81\times\dfrac{22.7}{60.0}$）。%s：只計了重量之比；%s：比例倒轉；%s：倒轉的重量之比。' % (sf(W1 / g), sf(W1 / g), sf(gP), sf(W2 / W1), sf(W1 / W2 * g), sf(W1 / W2)),
    r'Mass $m=\dfrac{60.0}{9.81}=%s$ kg; $g_P=\dfrac{22.7}{%s}=%s$ m s$^{-2}$ (i.e. $9.81\times\dfrac{22.7}{60.0}$). %s: only the ratio of the weights; %s: ratio inverted; %s: the inverted ratio of the weights.' % (sf(W1 / g), sf(W1 / g), sf(gP), sf(W2 / W1), sf(W1 / W2 * g), sf(W1 / W2))))

# F15 易：g 的意義
Q.append(mc(T, 1,
    r'下列哪些描述是正確的？\\(1) 在地球表面 $g=9.81$ N kg$^{-1}$，表示每 1 kg 的質量受 9.81 N 的地球引力。\\(2) 月球表面的 $g$ 比地球表面的小。\\(3) 一個物體的重量在任何地方都相同。',
    r'Which of the following statements are correct?\\(1) On the Earth’s surface $g=9.81$ N kg$^{-1}$, which means that each 1 kg of mass experiences a gravitational force of 9.81 N.\\(2) The value of $g$ on the Moon’s surface is smaller than that on the Earth’s surface.\\(3) The weight of an object is the same everywhere.',
    st('12'), [st('1'), st('2'), st('123')],
    r'(1) 正確：$g=\dfrac{W}{m}$，單位 N kg$^{-1}$（與 m s$^{-2}$ 相同）。(2) 正確（約 1.63 N kg$^{-1}$）。(3) 錯：$W=mg$，$g$ 隨地點改變，所以重量也改變；不變的是質量。',
    r'(1) Correct: $g=\dfrac{W}{m}$, unit N kg$^{-1}$ (same as m s$^{-2}$). (2) Correct (about 1.63 N kg$^{-1}$). (3) Wrong: $W=mg$ and $g$ depends on location, so weight changes; it is mass that stays the same.'))

# F16 難：兩人拉彈簧秤
Q.append(mc(T, 3,
    r'兩名學生各拉着一個彈簧秤的一端，把它水平拉緊。兩人各施 15 N 的力，方向相反，彈簧秤保持靜止。彈簧秤的讀數是多少？（彈簧秤的質量可略去不計）',
    r'Two students each hold one end of a spring balance and pull it horizontally. Each pulls with a force of 15 N in opposite directions, and the balance stays at rest. What is the reading of the spring balance? (Neglect the mass of the spring balance.)',
    '15 N', ['30 N', '0 N', '7.5 N'],
    r'彈簧秤的讀數是它的張力，即其中一端所受的拉力。若把重 15 N 的物體掛在固定於天花板的彈簧秤下，物體向下拉 15 N，天花板亦向上拉 15 N，讀數是 15 N；這裏其中一名學生的作用就像天花板。30 N：把兩個拉力相加；0 N：誤以為兩力抵消後彈簧不受拉；7.5 N：把 15 N 平分。',
    r'The reading of a spring balance is its tension, i.e. the pull at one end. If a 15 N load hangs from a balance fixed to a ceiling, the load pulls down with 15 N and the ceiling pulls up with 15 N, and the reading is 15 N; here one of the students plays the role of the ceiling. 30 N: the pulls are added; 0 N: the forces are wrongly thought to cancel so that the spring is not stretched; 7.5 N: 15 N shared between the ends.'))


# F17 中：串連懸掛兩物
def f17(L):
    s1, s2 = {'zh': ('繩 1', '繩 2'), 'en': ('string 1', 'string 2')}[L]
    b = PIC + ceiling(-1.0, 1.0, 3.2)
    b += r'\draw[thick] (0,3.2) -- (0,2.3); \draw[thick] (0,1.7) -- (0,0.9);'
    b += box(-0.4, 1.7, 0.4, 2.3, 'A') + box(-0.35, 0.35, 0.35, 0.9, 'B')
    b += r'\node[right] at (0.05,2.75) {%s}; \node[right] at (0.05,1.3) {%s};' % (s1, s2)
    return b + END


mA, mB = 0.50, 0.30
Q.append(mc(T, 2,
    r'物體 A（質量 0.50 kg）以繩 1 掛在天花板下，物體 B（質量 0.30 kg）以繩 2 掛在 A 的下面，兩者都靜止，如下圖所示。繩 1 的張力是多少？' + G,
    r'Object A (mass 0.50 kg) hangs from the ceiling by string 1, and object B (mass 0.30 kg) hangs below A by string 2. Both are at rest, as shown below. What is the tension in string 1? ' + GE,
    sf((mA + mB) * g) + ' N', [sf(mA * g) + ' N', sf(mB * g) + ' N', sf((mA - mB) * g) + ' N'],
    r'考慮 A：向上 $T_1$，向下 $W_A$ 和繩 2 的拉力 $T_2=W_B$。所以 $T_1=(0.50+0.30)\times9.81=%s$ N。%s N：只計 A 的重量；%s N：這是繩 2 的張力；%s N：把繩 2 的拉力當作向上。' % (sf((mA + mB) * g), sf(mA * g), sf(mB * g), sf((mA - mB) * g)),
    r'Consider A: $T_1$ up; $W_A$ and the pull of string 2, $T_2=W_B$, down. So $T_1=(0.50+0.30)\times9.81=%s$ N. %s N: only the weight of A; %s N: this is the tension in string 2; %s N: the pull of string 2 taken as upward.' % (sf((mA + mB) * g), sf(mA * g), sf(mB * g), sf((mA - mB) * g)),
    **figs(f17)))

# =====================================================================
# fbd — MC (33)
# =====================================================================
T = 'fbd'


def wl_txt(wl, zh=True):
    return wl


# B1 易：蘋果掛在樹枝上
def _p(forces, lab=None, h=0.55):
    return fbd(forces, lab=lab, h=h)


c = _p([('u', 0.9, '$T$'), ('d', 0.9, '$W$')])
w = [_p([('d', 0.9, '$W$')]),
     _p([('u', 0.5, '$T$'), ('d', 0.9, '$W$')]),
     _p([('u', 0.9, '$T$', -0.18), ('u', 0.9, '$R$', 0.18), ('d', 0.9, '$W$')])]
Q.append(mcfig(T, 1,
    r'一個蘋果由果柄連在樹枝上，靜止不動。下列哪一個隔離體圖正確顯示作用於蘋果的力？（以方塊代表蘋果）' + LEG,
    r'An apple hangs at rest from a branch by its stalk. Which free-body diagram correctly shows the forces acting on the apple? (The apple is represented by a block.) ' + LEGE,
    c, w,
    lambda a, wl: r'蘋果受重量 $W$（向下）及果柄的拉力（張力）$T$（向上）。蘋果靜止，合力為零，所以 $T=W$，兩個箭咀長度相同：答案 %s。%s 漏了張力；%s 的 $T$ 比 $W$ 小，合力不為零；%s 多了一個 $R$，蘋果沒有放在任何表面上，不受正向反作用力。' % (a, wl[0], wl[1], wl[2]),
    lambda a, wl: r'The apple has its weight $W$ (down) and the pull (tension) $T$ of the stalk (up). It is at rest, so the net force is zero and $T=W$: arrows of equal length, answer %s. %s misses the tension; in %s, $T$ is smaller than $W$, so the net force is not zero; %s adds $R$, but the apple is not resting on any surface, so there is no normal reaction.' % (a, wl[0], wl[1], wl[2])))

# B2 易：球在光滑地面勻速滾動
c = _p([('u', 0.8, '$R$'), ('d', 0.8, '$W$')])
w = [_p([('u', 0.8, '$R$'), ('d', 0.8, '$W$'), ('r', 0.8, '$F$')]),
     _p([('u', 0.8, '$R$'), ('d', 0.8, '$W$'), ('l', 0.8, '$f$')]),
     _p([('d', 0.8, '$W$')])]
Q.append(mcfig(T, 1,
    r'一個球在光滑的水平地面上以勻速向右滾動，空氣阻力不計。下列哪一個隔離體圖正確顯示作用於球的力？（以方塊代表球；$F$ 表示一個向前的力）' + LEG,
    r'A ball rolls to the right at a constant velocity on a smooth horizontal floor. Air resistance is negligible. Which free-body diagram correctly shows the forces acting on the ball? (The ball is represented by a block; $F$ denotes a forward force.) ' + LEGE,
    c, w,
    lambda a, wl: r'球以勻速運動，合力為零。豎直方向只有 $W$ 和 $R$，兩者相等；水平方向沒有力——不需要「向前的力」來維持勻速運動（牛頓第一定律），地面光滑亦沒有摩擦力。答案 %s。%s 多了向前的力；%s 多了摩擦力；%s 漏了 $R$。' % (a, wl[0], wl[1], wl[2]),
    lambda a, wl: r'The ball moves at constant velocity, so the net force is zero. Vertically there are only $W$ and $R$, which are equal; there is no horizontal force: no "forward force" is needed to keep a constant velocity (Newton’s first law), and the smooth floor gives no friction. Answer %s. %s adds a forward force; %s adds friction; %s misses $R$.' % (a, wl[0], wl[1], wl[2])))

# B3 中：繩拉箱子勻速
c = _p([('u', 0.8, '$R$'), ('d', 0.8, '$W$'), ('r', 0.8, '$T$'), ('l', 0.8, '$f$')])
w = [_p([('u', 0.8, '$R$'), ('d', 0.8, '$W$'), ('r', 0.8, '$T$', 0.2), ('r', 0.8, '$f$', -0.2)], h=0.75),
     _p([('u', 0.8, '$R$'), ('d', 0.8, '$W$'), ('r', 0.8, '$T$')]),
     _p([('u', 0.8, '$R$'), ('d', 0.8, '$W$'), ('r', 0.9, '$T$'), ('l', 0.4, '$f$')])]
Q.append(mcfig(T, 2,
    r'一條水平的繩拉着一個箱子，箱子在粗糙的水平地面上以勻速向右移動。下列哪一個隔離體圖正確顯示作用於箱子的力？' + LEG,
    r'A horizontal rope pulls a box so that it moves to the right at a constant velocity on a rough horizontal floor. Which free-body diagram correctly shows the forces acting on the box? ' + LEGE,
    c, w,
    lambda a, wl: r'箱子受四個力：$W$、$R$、繩的拉力 $T$（向右）及摩擦力 $f$（與運動方向相反，向左）。勻速時合力為零，$T=f$、$R=W$。答案 %s。%s 的摩擦力方向錯；%s 漏了摩擦力；%s 的 $T>f$，箱子會加速，不是勻速。' % (a, wl[0], wl[1], wl[2]),
    lambda a, wl: r'Four forces act on the box: $W$, $R$, the pull $T$ of the rope (to the right) and friction $f$ (opposite to the motion, to the left). At constant velocity the net force is zero: $T=f$ and $R=W$. Answer %s. %s has friction in the wrong direction; %s misses friction; in %s, $T>f$, so the box would accelerate.' % (a, wl[0], wl[1], wl[2])))

# B4 易：貓在地蓆上
Q.append(mc(T, 1,
    r'一隻貓靜止地伏在水平的地蓆上。下列哪些力作用於貓？\\(1) 地球對貓的引力\\(2) 貓對地蓆向下的壓力\\(3) 地蓆對貓向上的推力',
    r'A cat lies at rest on a horizontal mat. Which of the following forces act on the cat?\\(1) the gravitational pull of the Earth on the cat\\(2) the downward push of the cat on the mat\\(3) the upward push of the mat on the cat',
    st('13'), [st('1'), st('12'), st('123')],
    r'作用於貓的力是「某物體對貓」的力：(1) 地球對貓的引力（重量）、(3) 地蓆對貓的推力（正向反作用力）。(2) 是貓對地蓆的力，作用於地蓆，不應畫在貓的隔離體圖上。',
    r'Forces on the cat are forces "by something on the cat": (1) the pull of the Earth (weight) and (3) the push of the mat (normal reaction). (2) is a force by the cat on the mat; it acts on the mat and must not appear in the free-body diagram of the cat.'))


# B5 易：招牌由兩條豎直繩掛着
def b5(L):
    b = PIC + ceiling(-1.6, 1.6, 2.4)
    b += r'\draw[thick] (-0.9,2.4) -- (-0.9,1.2) (0.9,2.4) -- (0.9,1.2);'
    b += box(-1.3, 0.3, 1.3, 1.2, {'zh': '招牌', 'en': 'SIGN'}[L], 'white')
    return b + END


Q.append(mc(T, 1,
    r'一個招牌由兩條豎直的輕繩掛在天花板下，保持靜止，如下圖所示。作用於招牌的力共有多少個？',
    r'A sign hangs at rest from the ceiling by two vertical light strings, as shown below. How many forces act on the sign?',
    '3', ['1', '2', '4'],
    r'作用於招牌的力：重量，以及兩條繩各自的張力（每條繩都向上拉招牌），共 3 個力。2：把兩條繩當作一個力；4：多加了一個天花板的力（天花板沒有直接接觸招牌）。',
    r'Forces on the sign: its weight and the tension of each of the two strings (each pulls the sign upwards): 3 forces. 2: the two strings counted as one force; 4: a force from the ceiling added (the ceiling does not touch the sign).',
    **figs(b5)))

# B6 中：火車上站立的乘客
Q.append(mc(T, 2,
    r'一名乘客站在火車車廂的水平地板上，沒有扶着任何東西。火車在水平路軌上以勻速向前行駛。下列哪些力作用於乘客？（空氣阻力不計）\\(1) 乘客的重量\\(2) 地板對乘客的正向反作用力\\(3) 地板對乘客向前的摩擦力',
    r'A passenger stands on the horizontal floor of a train carriage without holding anything. The train moves forward at a constant velocity on a level track. Which of the following forces act on the passenger? (Neglect air resistance.)\\(1) the weight of the passenger\\(2) the normal reaction of the floor on the passenger\\(3) a forward friction from the floor on the passenger',
    st('12'), [st('1'), st('2'), st('123')],
    r'乘客與火車一起以勻速運動，合力為零。豎直方向有 $W$ 和 $R$；水平方向不需要任何力（牛頓第一定律），所以地板對乘客沒有摩擦力。只有火車加速或減速時才會有摩擦力。',
    r'The passenger moves with the train at constant velocity, so the net force is zero. Vertically there are $W$ and $R$; no horizontal force is needed (Newton’s first law), so there is no friction from the floor. Friction would act only if the train accelerated or decelerated.'))

# B7 中：單車手勻速
c = _p([('u', 0.8, '$R$'), ('d', 0.8, '$W$'), ('r', 0.8, '$F$'), ('l', 0.8, '$D$')])
w = [_p([('u', 0.8, '$R$'), ('d', 0.8, '$W$'), ('r', 1.0, '$F$'), ('l', 0.45, '$D$')]),
     _p([('u', 0.8, '$R$'), ('d', 0.8, '$W$'), ('l', 0.8, '$D$')]),
     _p([('u', 0.8, '$R$'), ('d', 0.8, '$W$'), ('r', 0.8, '$F$')])]
Q.append(mcfig(T, 2,
    r'一名單車手在水平路面上以勻速向右行駛。把單車手和單車當作一個物體（以方塊代表）。$F$ 為地面對單車向前的推動力，$D$ 為空氣阻力（其他阻力可略去不計），$W$ 為總重量，$R$ 為地面的正向反作用力。下列哪一個隔離體圖最能表示作用於這物體的力？',
    r'A cyclist rides to the right at a constant velocity on a level road. Treat the cyclist and the bicycle as one object (represented by a block). $F$ is the forward driving force from the ground on the bicycle, $D$ is the air resistance (other resistive forces are negligible), $W$ is the total weight and $R$ is the normal reaction from the ground. Which free-body diagram best represents the forces acting on the object?',
    c, w,
    lambda a, wl: r'勻速即合力為零：$F=D$（箭咀等長），$R=W$。答案 %s。%s 的 $F>D$，表示正在加速；%s 只有空氣阻力，單車手會減速；%s 漏了空氣阻力，同樣會加速。' % (a, wl[0], wl[1], wl[2]),
    lambda a, wl: r'Constant velocity means zero net force: $F=D$ (equal arrows) and $R=W$. Answer %s. In %s, $F>D$, which means acceleration; %s has air resistance only, so the cyclist would slow down; %s misses air resistance and would also accelerate.' % (a, wl[0], wl[1], wl[2])))


# B8 中：書箱放在椅上
def b8(L):
    b = PIC + ground(-1.8, 1.8, 0)
    b += r'\draw[very thick] (-0.8,0) -- (-0.8,0.9) (0.8,0) -- (0.8,0.9) (-0.9,0.9) -- (0.9,0.9) (0.8,0.9) -- (0.8,2.0);'
    b += box(-0.6, 0.9, 0.5, 1.6, {'zh': '書箱', 'en': 'box'}[L])
    b += r'\node[left] at (-0.85,0.45) {%s};' % {'zh': '椅', 'en': 'chair'}[L]
    return b + END


Q.append(mc(T, 2,
    r'一個載滿書本的箱子放在椅子上，椅子放在水平地面上，全部靜止，如下圖所示。下列哪一項列出作用於椅子的所有力？',
    r'A box full of books is placed on a chair, which stands on a horizontal floor. Everything is at rest, as shown below. Which of the following lists all the forces acting on the chair?',
    ('椅子的重量、書箱對椅子向下的壓力、地面對椅子向上的正向反作用力', 'the weight of the chair, the downward push of the box on the chair, the upward normal reaction of the floor on the chair'),
    [('椅子的重量、書箱的重量、地面對椅子向上的正向反作用力', 'the weight of the chair, the weight of the box, the upward normal reaction of the floor on the chair'),
     ('椅子的重量、椅子對地面向下的壓力、地面對椅子向上的正向反作用力', 'the weight of the chair, the downward push of the chair on the floor, the upward normal reaction of the floor on the chair'),
     ('椅子的重量、椅子對書箱向上的推力、地面對椅子向上的正向反作用力', 'the weight of the chair, the upward push of the chair on the box, the upward normal reaction of the floor on the chair')],
    r'與椅子接觸的是書箱和地面，再加上地球對椅子的引力。書箱的重量是地球對書箱的力，作用於書箱，不是作用於椅子；作用於椅子的是書箱對椅子的壓力（數值上等於書箱的重量）。「椅子對地面」及「椅子對書箱」的力是椅子施於別物的力，不應出現。',
    r'The chair touches the box and the floor, and is also pulled by the Earth. The weight of the box is the Earth’s pull on the box, acting on the box, not on the chair; what acts on the chair is the push of the box (equal in size to the box’s weight). Forces "by the chair on the floor" or "by the chair on the box" are exerted by the chair on other objects and must not appear.',
    **figs(b8)))

# B9 易：畫隔離體圖的規則
Q.append(mc(T, 1,
    r'下列哪些是畫隔離體圖的正確做法？\\(1) 只畫出作用在該物體上的力。\\(2) 同時畫出該物體施於其他物體的力。\\(3) 每個力都以箭咀表示，並標示名稱或符號。',
    r'Which of the following are correct practices when drawing a free-body diagram?\\(1) Draw only the forces acting on the object.\\(2) Also draw the forces that the object exerts on other objects.\\(3) Show each force by an arrow labelled with its name or symbol.',
    st('13'), [st('1'), st('3'), st('123')],
    r'隔離體圖把物體「隔離」出來，只畫其他物體施於它的力，每個力以箭咀表示方向並標名。物體施於別物的力作用在別的物體上，不應畫出，所以 (2) 錯。',
    r'A free-body diagram isolates the object and shows only the forces exerted on it by other things, each as a labelled arrow. Forces exerted by the object act on other objects and must not be drawn, so (2) is wrong.'))

# B10 中：跳傘員加速下墜
c = _p([('u', 0.45, '$D$'), ('d', 1.0, '$W$')])
w = [_p([('u', 0.8, '$D$'), ('d', 0.8, '$W$')]),
     _p([('u', 1.0, '$D$'), ('d', 0.45, '$W$')]),
     _p([('d', 1.0, '$W$', -0.16), ('d', 0.6, '$D$', 0.16)])]
Q.append(mcfig(T, 2,
    r'一名跳傘員從靜止的直升機跳下，在打開降落傘前豎直下墜，速率正在增加，但仍未達到終端速度。下列哪一個隔離體圖最能表示此時作用於跳傘員的力？（以方塊代表跳傘員；$W$：重量，$D$：空氣阻力）',
    r'A skydiver jumps from a hovering helicopter. Before opening the parachute, he falls vertically with increasing speed but has not yet reached terminal velocity. Which free-body diagram best represents the forces acting on him at this moment? (The skydiver is represented by a block; $W$: weight, $D$: air resistance.)',
    c, w,
    lambda a, wl: r'空氣阻力與運動方向相反，向上。速率仍在增加，合力向下，所以 $W>D$：答案 %s。%s 表示 $W=D$，即已達終端速度；%s 表示 $D>W$，會減速；%s 把空氣阻力畫成向下。' % (a, wl[0], wl[1], wl[2]),
    lambda a, wl: r'Air resistance opposes the motion, so it acts upwards. The speed is still increasing, so the net force is downward and $W>D$: answer %s. %s shows $W=D$, i.e. terminal velocity; %s shows $D>W$, which would slow him down; %s draws air resistance downward.' % (a, wl[0], wl[1], wl[2])))


# B11 難：球掛在豎直繩上剛碰到光滑牆
def b11(L):
    b = PIC + ceiling(-1.2, 0.6, 2.8) + wall(0.6, -0.3, 2.8, 'right')
    b += r'\draw[thick] (0.25,2.8) -- (0.25,1.05);'
    b += r'\filldraw[fill=gray!25,draw=black,thick] (0.25,0.7) circle (0.35);'
    b += r'\node[right] at (0.85,1.4) {%s};' % {'zh': '光滑的牆', 'en': 'smooth wall'}[L]
    return b + END


Q.append(mc(T, 3,
    r'一個球以一條豎直的輕繩掛在天花板下，球剛好接觸一幅光滑的豎直牆，保持靜止，如下圖所示。下列哪一項正確描述作用於球的力？',
    r'A ball hangs at rest from the ceiling by a vertical light string. The ball just touches a smooth vertical wall, as shown below. Which of the following correctly describes the forces acting on the ball?',
    ('只有重量和繩的張力', 'only its weight and the tension in the string'),
    [('重量、繩的張力和牆對球水平向左的正向反作用力', 'its weight, the tension and a horizontal normal reaction from the wall to the left'),
     ('重量、繩的張力和牆對球向上的摩擦力', 'its weight, the tension and an upward friction from the wall'),
     ('重量、繩的張力、牆的正向反作用力和摩擦力', 'its weight, the tension, a normal reaction and friction from the wall')],
    r'繩是豎直的，張力和重量都在豎直方向。若牆對球有水平的正向反作用力，水平方向便沒有其他力與它平衡，球不能靜止；所以牆對球沒有正向反作用力。牆是光滑的，也沒有摩擦力。只是「接觸」不一定有力。',
    r'The string is vertical, so the tension and the weight are both vertical. If the wall exerted a horizontal normal reaction, nothing would balance it horizontally and the ball could not stay at rest; so there is no normal reaction. The wall is smooth, so there is no friction either. Merely touching does not guarantee a force.',
    **figs(b11)))

# B12 中：靜止箱子沒有人推
Q.append(mc(T, 2,
    r'一個箱子靜止放在粗糙的水平地面上，沒有人推它。作用於箱子的力共有多少個？',
    r'A box rests on a rough horizontal floor and nobody pushes it. How many forces act on the box?',
    '2', ['1', '3', '4'],
    r'只有重量和地面的正向反作用力。地面雖然粗糙，但箱子沒有運動，也沒有運動的趨勢（沒有水平的力），所以沒有摩擦力。3：誤以為粗糙地面一定有摩擦力；4：再加上「箱子對地面的壓力」。',
    r'Only the weight and the normal reaction of the floor. Although the floor is rough, the box is neither moving nor tending to move (there is no horizontal force), so there is no friction. 3: friction wrongly assumed to always exist on a rough floor; 4: "the push of the box on the floor" also added.'))

# B13 中：推而不動
Q.append(mc(T, 2,
    r'一名學生用 20 N 的水平力推一個放在粗糙水平地面上的大木箱，木箱沒有移動。作用於木箱的力共有多少個？',
    r'A student pushes a large crate on a rough horizontal floor with a horizontal force of 20 N, but the crate does not move. How many forces act on the crate?',
    '4', ['2', '3', '5'],
    r'重量、正向反作用力、推力及靜摩擦力（20 N，與推力方向相反），共 4 個。3：漏了靜摩擦力（木箱不動，但有運動的趨勢，所以有摩擦力）；5：多加了木箱對學生的反作用力（作用於學生）。',
    r'Weight, normal reaction, the push and static friction (20 N, opposite to the push): 4 forces. 3: static friction missed (the crate does not move but tends to, so friction acts); 5: the reaction of the crate on the student (which acts on the student) is added.'))


# B14 中：鐵球受磁鐵吸引
def b14(L):
    b = PIC + ceiling(-1.0, 1.0, 2.6)
    b += r'\draw[thick] (0,2.6) -- (0,1.45);'
    b += r'\filldraw[fill=gray!40,draw=black,thick] (0,1.2) circle (0.25);'
    b += r'\node[right] at (0.3,1.2) {%s};' % {'zh': '鐵球', 'en': 'iron ball'}[L]
    b += r'\filldraw[fill=white,draw=black,thick] (-0.5,0.0) rectangle (0,0.35); \filldraw[fill=gray!35,draw=black,thick] (0,0.0) rectangle (0.5,0.35);'
    b += r'\node at (-0.25,0.175) {S}; \node at (0.25,0.175) {N};'
    b += r'\node[right] at (0.55,0.175) {%s};' % {'zh': '磁鐵', 'en': 'magnet'}[L]
    b += ground(-1.2, 1.6, 0)
    return b + END


mi, Fm = 0.20, 0.80
Q.append(mc(T, 2,
    r'一個質量為 0.20 kg 的鐵球以一條豎直的輕繩掛着。放在下方的磁鐵以 0.80 N 的力把鐵球豎直向下吸，鐵球保持靜止，如下圖所示。繩的張力是多少？' + G,
    r'An iron ball of mass 0.20 kg hangs from a vertical light string. A magnet placed below attracts the ball vertically downwards with a force of 0.80 N, and the ball stays at rest, as shown below. What is the tension in the string? ' + GE,
    sf(mi * g + Fm) + ' N', [sf(mi * g - Fm) + ' N', sf(mi * g) + ' N', '0.80 N'],
    r'鐵球受三個力：$T$ 向上，$W=%s$ N 及磁力 0.80 N 向下。磁力不用接觸也作用於鐵球，要畫在隔離體圖上。$T=%s+0.80=%s$ N。%s N：把磁力當作向上；%s N：漏了磁力。' % (sf(mi * g), sf(mi * g), sf(mi * g + Fm), sf(mi * g - Fm), sf(mi * g)),
    r'Three forces act on the ball: $T$ up; $W=%s$ N and the magnetic force 0.80 N down. The magnetic force acts without contact and must be included in the free-body diagram. $T=%s+0.80=%s$ N. %s N: magnetic force taken as upward; %s N: magnetic force omitted.' % (sf(mi * g), sf(mi * g), sf(mi * g + Fm), sf(mi * g - Fm), sf(mi * g)),
    **figs(b14)))

# B15 中：磅上的人——作用於磅的力
Q.append(mc(T, 2,
    r'一名學生靜止站在一個放在水平地面上的磅上。下列哪些力作用於磅？\\(1) 磅的重量\\(2) 學生的重量\\(3) 地面對磅的正向反作用力',
    r'A student stands still on a bathroom scale placed on a horizontal floor. Which of the following forces act on the scale?\\(1) the weight of the scale\\(2) the weight of the student\\(3) the normal reaction of the floor on the scale',
    st('13'), [st('3'), st('12'), st('123')],
    r'作用於磅的力：磅的重量、地面的正向反作用力，以及學生雙腳對磅向下的壓力。學生的重量是地球對學生的引力，作用於學生，不是作用於磅；雖然腳對磅的壓力在數值上等於學生的重量，但兩者不是同一個力。所以 (2) 錯。',
    r'Forces on the scale: its own weight, the normal reaction of the floor, and the downward push of the student’s feet. The student’s weight is the Earth’s pull on the student and acts on the student, not on the scale; the push of the feet equals the student’s weight in size, but they are different forces. So (2) is wrong.'))


# B16 難：浮起的環形磁鐵
def b16(L):
    b = PIC + ground(-1.4, 1.4, 0)
    b += r'\fill[gray!20] (-1.0,0) rectangle (1.0,0.15); \draw[thick] (-1.0,0) rectangle (1.0,0.15);'
    b += r'\draw[thick] (-0.06,0.15) rectangle (0.06,2.6);'
    b += r'\filldraw[fill=gray!45,draw=black,thick] (-0.7,0.15) rectangle (-0.06,0.45) (0.06,0.15) rectangle (0.7,0.45);'
    b += r'\filldraw[fill=gray!45,draw=black,thick] (-0.7,1.3) rectangle (-0.06,1.6) (0.06,1.3) rectangle (0.7,1.6);'
    b += r'\node[right] at (0.8,1.45) {X}; \node[right] at (0.8,0.3) {Y};'
    b += r'\node[left,font=\footnotesize] at (-1.0,0.3) {%s};' % {'zh': '底座', 'en': 'base'}[L]
    return b + END


mr = 0.025
Q.append(mc(T, 3,
    r'兩個相同的環形磁鐵 X 和 Y 套在一枝固定在底座上的豎直膠棒上。Y 放在底座上，X 因磁力相斥而浮在 Y 的上方，靜止不動，如下圖所示。每個磁鐵的質量是 0.025 kg，磁鐵與膠棒之間沒有摩擦。底座對 Y 的正向反作用力是多少？' + G,
    r'Two identical ring magnets X and Y are placed over a vertical plastic rod fixed on a base. Y rests on the base, and X floats at rest above Y because of magnetic repulsion, as shown below. Each magnet has a mass of 0.025 kg and there is no friction between the magnets and the rod. What is the normal reaction exerted by the base on Y? ' + GE,
    sf(2 * mr * g) + ' N', [sf(mr * g) + ' N', sf(3 * mr * g) + ' N', '0'],
    r'X 靜止：磁力 $F$（向上）$=W_X=%s$ N。Y 受：$W_Y$ 向下、X 對 Y 的磁力（大小 $F$）向下、底座的 $R$ 向上。$R=W_Y+F=2\times%s=%s$ N。%s N：漏了 X 對 Y 向下的磁力；%s N：把 X 的重量和磁力都當作作用於 Y；0：誤以為磁鐵互相排斥便不壓在底座上。' % (sf(mr * g), sf(mr * g), sf(2 * mr * g), sf(mr * g), sf(3 * mr * g)),
    r'X is at rest: the magnetic force $F$ (up) $=W_X=%s$ N. On Y: $W_Y$ down, the magnetic force of X on Y (size $F$) down, and $R$ from the base up. $R=W_Y+F=2\times%s=%s$ N. %s N: the downward magnetic force of X on Y is missed; %s N: both the weight of X and the magnetic force are counted as acting on Y; 0: repulsion wrongly thought to stop Y pressing on the base.' % (sf(mr * g), sf(mr * g), sf(2 * mr * g), sf(mr * g), sf(3 * mr * g)),
    **figs(b16)))

# B17 中：貨車勻速，貨箱的摩擦力
Q.append(mc(T, 2,
    r'一個貨箱放在貨車粗糙的水平載貨台上。貨車在平直的水平路面上以勻速向前行駛，貨箱沒有相對貨車滑動。載貨台對貨箱的摩擦力是怎樣的？',
    r'A crate is placed on the rough horizontal deck of a lorry. The lorry moves forward at a constant velocity along a straight level road, and the crate does not slide relative to the lorry. What is the friction exerted by the deck on the crate?',
    ('零', 'zero'), [('向前', 'forwards'), ('向後', 'backwards'), ('向上', 'upwards')],
    r'貨箱以勻速運動，合力為零。豎直方向 $R=W$，水平方向沒有其他力，所以摩擦力為零。「向前」是誤以為要有力才能維持運動；摩擦力沿接觸面，不會向上。',
    r'The crate moves at constant velocity, so the net force is zero. Vertically $R=W$; there is no other horizontal force, so friction is zero. "Forwards" wrongly assumes a force is needed to keep the motion; friction acts along the contact surface, so it cannot be upward.'))

# B18 難：侍應托盤上的杯
Q.append(mc(T, 3,
    r'一名侍應托着一個水平的托盤向前行走，托盤上放着一隻杯，杯沒有在托盤上滑動。下列哪些描述是正確的？\\(1) 侍應以勻速行走時，托盤對杯沒有摩擦力。\\(2) 侍應向前加速時，托盤對杯的摩擦力向前。\\(3) 侍應向前減速時，托盤對杯的摩擦力向前。',
    r'A waiter walks forward carrying a horizontal tray with a cup on it. The cup does not slide on the tray. Which of the following statements are correct?\\(1) When the waiter walks at constant velocity, the tray exerts no friction on the cup.\\(2) When the waiter speeds up, the friction of the tray on the cup is forward.\\(3) When the waiter slows down, the friction of the tray on the cup is forward.',
    st('12'), [st('1'), st('2'), st('123')],
    r'杯與托盤一起運動，杯的水平合力只來自摩擦力。勻速時合力為零，沒有摩擦力 (1)；向前加速時合力向前，摩擦力向前 (2)；減速時加速度向後，摩擦力必須向後，所以 (3) 錯。摩擦力的方向不一定與運動方向相反。',
    r'The cup moves with the tray, and friction is the only horizontal force on it. At constant velocity the net force is zero, so no friction (1). Speeding up needs a forward net force: friction forward (2). Slowing down needs a backward acceleration, so friction must be backward and (3) is wrong. Friction is not always opposite to the direction of motion.'))

# B19 易：重量由哪點畫
Q.append(mc(T, 1,
    r'在一個物體的隔離體圖中，表示重量的箭咀應由物體的哪一點畫起？',
    r'In the free-body diagram of an object, from which point of the object should the arrow representing its weight be drawn?',
    ('物體的重心', 'its centre of gravity'), [('物體與地面的接觸點', 'its point of contact with the ground'), ('物體的最高點', 'its highest point'), ('物體離地球最近的一點', 'its point nearest to the Earth')],
    r'重量作用於物體的每一部分，其總效果可視為作用於重心，所以重量的箭咀由重心豎直向下畫。正向反作用力和摩擦力才由接觸面畫起。',
    r'Weight acts on every part of the object; its overall effect can be taken to act at the centre of gravity, so the weight arrow is drawn vertically downward from there. Normal reaction and friction are drawn from the contact surface.'))

# B20 易：拉玩具車
Q.append(mc(T, 1,
    r'一名小孩用一條水平的繩拉着一部玩具車在地面上前進。下列哪一個力不應出現在玩具車的隔離體圖中？',
    r'A child pulls a toy cart along the floor with a horizontal string. Which of the following forces should NOT appear in the free-body diagram of the toy cart?',
    ('地面對小孩雙腳的摩擦力', 'the friction of the floor on the child’s feet'),
    [('繩對玩具車的拉力', 'the pull of the string on the cart'), ('地面對玩具車的正向反作用力', 'the normal reaction of the floor on the cart'), ('玩具車的重量', 'the weight of the cart')],
    r'地面對小孩雙腳的摩擦力作用在小孩身上，不是作用在玩具車上。其餘三個力都是其他物體對玩具車施加的力。',
    r'The friction of the floor on the child’s feet acts on the child, not on the cart. The other three are all forces exerted on the cart by other things.'))


# B21 易：由隔離體圖求合力
def b21(L):
    b = PIC + fbd([('u', 0.9, '50 N'), ('d', 0.9, '50 N'), ('r', 1.2, '30 N'), ('l', 0.6, '12 N')], w=0.9, h=0.7)
    return b + END


Q.append(mc(T, 1,
    r'下圖是一個木塊的隔離體圖，圖中標示了作用於木塊的所有力。作用於木塊的合力是多少？',
    r'The figure below is the free-body diagram of a block, showing all the forces acting on it. What is the net force on the block?',
    ('18 N，向右', '18 N, to the right'), [('42 N，向右', '42 N, to the right'), ('18 N，向左', '18 N, to the left'), ('零', 'zero')],
    r'豎直方向 50 N 與 50 N 抵消；水平方向 $30-12=18$ N，向右。42 N：把方向相反的力相加；零：誤以為所有力抵消。',
    r'Vertically the two 50 N forces cancel; horizontally $30-12=18$ N, to the right. 42 N: opposite forces are added; zero: all forces wrongly taken to cancel.',
    fig=b21('zh')))


# B22 中：勻速時的未知力
def b22(L):
    b = PIC + fbd([('u', 0.8, '$R$'), ('d', 0.8, '$W$'), ('r', 1.25, '25 N'), ('l', 0.45, '9 N', 0.2), ('l', 0.8, '$X$', -0.2)], w=0.9, h=0.8)
    return b + END


Q.append(mc(T, 2,
    r'一部手推車在水平地面上以勻速向右移動。下圖是它的隔離體圖：25 N 是向右的拉力，9 N 是摩擦力，$X$ 是另一條繩向左拉的力。$X$ 的大小是多少？',
    r'A trolley moves to the right at a constant velocity on a horizontal floor. The figure below is its free-body diagram: 25 N is a pull to the right, 9 N is the friction and $X$ is the pull of another rope to the left. What is the size of $X$?',
    '16 N', ['34 N', '25 N', '9 N'],
    r'勻速即合力為零：$25=9+X$，$X=16$ N。34 N：把 9 N 當作向右；25 N：漏了摩擦力；9 N：誤以為 $X$ 等於摩擦力。',
    r'Constant velocity means zero net force: $25=9+X$, so $X=16$ N. 34 N: the 9 N taken as to the right; 25 N: friction omitted; 9 N: $X$ wrongly taken as equal to the friction.',
    fig=b22('zh')))


# B23 中：由隔離體圖求加速度
def b23(L):
    b = PIC + fbd([('u', 0.8, '$R$'), ('d', 0.8, '$W$'), ('r', 1.3, '26 N'), ('l', 0.5, '10 N')], w=1.2, h=0.7, lab='4.0 kg')
    return b + END


Q.append(mc(T, 2,
    r'下圖是一個質量為 4.0 kg 的物體在水平面上的隔離體圖，圖中標示了所有作用於它的力（$R=W$）。物體的加速度是多少？',
    r'The figure below is the free-body diagram of an object of mass 4.0 kg on a horizontal surface, showing all the forces on it ($R=W$). What is the acceleration of the object?',
    (r'4.0 m s$^{-2}$，向右', r'4.0 m s$^{-2}$, to the right'), [(r'6.5 m s$^{-2}$，向右', r'6.5 m s$^{-2}$, to the right'), (r'9.0 m s$^{-2}$，向右', r'9.0 m s$^{-2}$, to the right'), (r'2.5 m s$^{-2}$，向左', r'2.5 m s$^{-2}$, to the left')],
    r'$F_\text{合}=26-10=16$ N 向右；$a=\dfrac{16}{4.0}=4.0$ m s$^{-2}$，向右。6.5：只用 26 N；9.0：把兩個力相加；2.5：只用 10 N。',
    r'$F_\text{net}=26-10=16$ N to the right; $a=\dfrac{16}{4.0}=4.0$ m s$^{-2}$, to the right. 6.5: only 26 N used; 9.0: the forces are added; 2.5: only 10 N used.',
    fig=b23('zh')))


# B24 中：彈簧在上、繩在下
def b24(L):
    b = PIC + ceiling(-1.0, 1.0, 3.0) + ground(-1.0, 1.0, 0)
    zz = ' -- '.join('(%.2f,%.2f)' % ((0.18 if i % 2 else -0.18) if 0 < i < 10 else 0, 3.0 - i * 0.09) for i in range(11))
    b += r'\draw[thick] %s -- (0,1.85);' % zz
    b += box(-0.4, 1.25, 0.4, 1.85, 'M')
    b += r'\draw[thick] (0,1.25) -- (0,0);'
    b += r'\node[right] at (0.25,2.5) {%s};' % {'zh': '彈簧', 'en': 'spring'}[L]
    b += r'\node[right] at (0.05,0.6) {%s};' % {'zh': '繩', 'en': 'string'}[L]
    return b + END


mM, Ts = 1.5, 6.0
Q.append(mc(T, 2,
    r'一個質量為 1.5 kg 的物體 M 掛在一條豎直彈簧下，M 的底部再以一條豎直的繩繫在地面上，繩被拉緊，張力為 6.0 N。M 保持靜止，如下圖所示。彈簧對 M 的拉力是多少？' + G,
    r'An object M of mass 1.5 kg hangs from a vertical spring. The bottom of M is tied to the floor by a vertical string, which is taut with a tension of 6.0 N. M stays at rest, as shown below. What is the pull of the spring on M? ' + GE,
    sf(mM * g + Ts) + ' N', [sf(mM * g) + ' N', sf(mM * g - Ts) + ' N', '6.0 N'],
    r'M 受：彈簧拉力 $F$ 向上；重量 %s N 及繩的拉力 6.0 N 都向下（繩把 M 拉向地面）。$F=%s+6.0=%s$ N。%s N：漏了繩的拉力；%s N：把繩的拉力當作向上。' % (sf(mM * g), sf(mM * g), sf(mM * g + Ts), sf(mM * g), sf(mM * g - Ts)),
    r'On M: the spring pull $F$ up; the weight %s N and the string’s pull 6.0 N both down (the string pulls M towards the floor). $F=%s+6.0=%s$ N. %s N: string omitted; %s N: string’s pull taken as upward.' % (sf(mM * g), sf(mM * g), sf(mM * g + Ts), sf(mM * g), sf(mM * g - Ts)),
    **figs(b24)))

# B25 中：R 何時等於 W
Q.append(mc(T, 2,
    r'一個物體放在水平地面上，保持靜止。在下列哪些情況下，地面對物體的正向反作用力 $R$ 等於物體的重量 $W$？\\(1) 除了 $R$ 和 $W$ 外，物體不受其他豎直的力。\\(2) 一名學生用手向下按着物體。\\(3) 一條繩把物體豎直向上拉，但物體沒有離開地面。',
    r'An object rests on a horizontal floor. In which of the following cases is the normal reaction $R$ of the floor equal to the weight $W$ of the object?\\(1) No vertical force other than $R$ and $W$ acts on the object.\\(2) A student presses down on the object with his hand.\\(3) A rope pulls the object vertically upwards, but it does not leave the floor.',
    st('1'), [st('12'), st('13'), st('123')],
    r'物體靜止，豎直合力為零。(1) 只有 $R$ 和 $W$，所以 $R=W$。(2) $R=W+$ 推力 $>W$。(3) $R=W-T<W$。$R$ 不一定等於 $W$，要由隔離體圖找出所有豎直的力。',
    r'The object is at rest, so the vertical net force is zero. (1) Only $R$ and $W$, so $R=W$. (2) $R=W+$ push $>W$. (3) $R=W-T<W$. $R$ is not always equal to $W$: find all the vertical forces from the free-body diagram.'))

# B26 難：人推牆而不動
c = _p([('u', 0.8, '$R$'), ('d', 0.8, '$W$'), ('l', 0.8, '$F$', 0.2), ('r', 0.8, '$f$', -0.2)], h=0.75)
w = [_p([('u', 0.8, '$R$'), ('d', 0.8, '$W$'), ('l', 0.8, '$F$', 0.2), ('l', 0.8, '$f$', -0.2)], h=0.75),
     _p([('u', 0.8, '$R$'), ('d', 0.8, '$W$'), ('r', 0.8, '$F$', 0.2), ('l', 0.8, '$f$', -0.2)], h=0.75),
     _p([('u', 0.8, '$R$'), ('d', 0.8, '$W$'), ('l', 0.8, '$F$', 0.2)], h=0.75)]


def b26scene(L):
    b = ground(-1.5, 1.6, 0) + wall(1.6, 0, 2.2, 'right')
    b += stick(0.55, 0, 1.7, arms=(0.95, 0.0), legs=(-0.55, -0.15))
    b += r'\node[below] at (0.1,-0.25) {%s};' % {'zh': '粗糙地面', 'en': 'rough floor'}[L]
    return r'\begin{scope}[shift={(5.3,2.9)}]' + b + r'\end{scope}'


Q.append(mcfig(T, 3,
    r'一名男子站在粗糙的水平地面上，用雙手水平向右推一幅牆，他和牆都保持靜止，如下圖上方所示。下列哪一個隔離體圖正確顯示作用於男子的力？（以方塊代表男子；$F$：牆對男子的推力，$f$：地面對男子的摩擦力）',
    r'A man stands on a rough horizontal floor and pushes a wall horizontally to the right with his hands. He and the wall stay at rest, as shown at the top of the figure below. Which free-body diagram correctly shows the forces acting on the man? (The man is represented by a block; $F$: push of the wall on the man; $f$: friction of the floor on the man.)',
    c, w,
    lambda a, wl: r'男子推牆，牆以反作用力 $F$ 向左推男子。男子靜止，水平合力為零，所以地面對男子的摩擦力 $f$ 向右（他的雙腳有向左滑的趨勢）。答案 %s。%s 的 $f$ 也向左，合力不為零；%s 畫的是男子對牆的推力（向右），那是作用於牆的力；%s 漏了摩擦力。' % (a, wl[0], wl[1], wl[2]),
    lambda a, wl: r'The man pushes the wall, so the wall pushes the man to the left with $F$. He is at rest, so the horizontal net force is zero and the friction $f$ from the floor acts to the right (his feet tend to slide to the left). Answer %s. In %s, $f$ is also to the left, so the net force is not zero; %s shows the man’s push on the wall (to the right), which acts on the wall; %s misses friction.' % (a, wl[0], wl[1], wl[2]), pre=b26scene, top=1.5))

# B27 易：起重機勻速吊起
Q.append(mc(T, 1,
    r'一部起重機以鋼纜把一個貨櫃以勻速豎直吊起，空氣阻力不計。鋼纜的張力 $T$ 與貨櫃的重量 $W$ 有甚麼關係？',
    r'A crane lifts a container vertically at a constant velocity with a steel cable. Air resistance is negligible. How is the tension $T$ in the cable related to the weight $W$ of the container?',
    '$T=W$', ['$T>W$', '$T<W$', '$T=0$'],
    r'貨櫃以勻速上升，合力為零，所以 $T=W$。$T>W$ 是誤以為要有較大的力才能向上運動——只有向上加速時才需要 $T>W$。',
    r'The container rises at constant velocity, so the net force is zero and $T=W$. $T>W$ wrongly assumes a larger force is needed to keep moving up; $T>W$ is needed only when accelerating upwards.'))

# B28 易：木塊放在彈簧上
Q.append(mc(T, 1,
    r'一條豎直的彈簧直立在地面上，一個木塊放在彈簧頂上，把彈簧壓短，木塊保持靜止。下列哪一項列出作用於木塊的所有力？',
    r'A vertical spring stands on the floor. A block is placed on top of the spring and compresses it, and the block stays at rest. Which of the following lists all the forces acting on the block?',
    ('木塊的重量、彈簧對木塊向上的推力', 'the weight of the block, the upward push of the spring on the block'),
    [('木塊的重量、彈簧對木塊向上的推力、地面對木塊的正向反作用力', 'the weight of the block, the upward push of the spring, the normal reaction of the floor on the block'),
     ('只有木塊的重量', 'the weight of the block only'),
     ('木塊的重量、木塊對彈簧向下的壓力', 'the weight of the block, the downward push of the block on the spring')],
    r'木塊只與彈簧接觸，所以只受重量和彈簧向上的推力。地面沒有接觸木塊；木塊對彈簧的壓力作用於彈簧。',
    r'The block touches only the spring, so it experiences only its weight and the upward push of the spring. The floor does not touch the block; the push of the block acts on the spring.'))

# B29 中：勻速推箱，摩擦力和 R
mx, Px = 20.0, 60.0
Q.append(mc(T, 2,
    r'一名工人用 60 N 的水平力推一個質量為 20 kg 的箱子，箱子在粗糙的水平地面上以勻速移動。箱子所受的摩擦力和地面對箱子的正向反作用力分別是多少？' + G,
    r'A worker pushes a box of mass 20 kg with a horizontal force of 60 N, and the box moves at a constant velocity on a rough horizontal floor. What are the friction on the box and the normal reaction of the floor on the box? ' + GE,
    ('摩擦力 60 N，正向反作用力 %s N' % sf(mx * g), 'friction 60 N, normal reaction %s N' % sf(mx * g)),
    [('摩擦力 0，正向反作用力 %s N' % sf(mx * g), 'friction 0, normal reaction %s N' % sf(mx * g)),
     ('摩擦力 60 N，正向反作用力 20 N', 'friction 60 N, normal reaction 20 N'),
     ('摩擦力 60 N，正向反作用力 %s N' % sf(mx * g + Px), 'friction 60 N, normal reaction %s N' % sf(mx * g + Px))],
    r'勻速：水平 $f=60$ N；豎直 $R=W=20\times9.81=%s$ N（推力是水平的，不影響 $R$）。20 N：把質量當作力；%s N：把水平推力加到豎直方向。' % (sf(mx * g), sf(mx * g + Px)),
    r'Constant velocity: horizontally $f=60$ N; vertically $R=W=20\times9.81=%s$ N (the push is horizontal and does not affect $R$). 20 N: mass taken as a force; %s N: the horizontal push added to the vertical forces.' % (sf(mx * g), sf(mx * g + Px))))


# B30 難：A 疊在 B 上，F 拉 A，兩者靜止
def b30(L):
    b = PIC + ground(-1.8, 2.4, 0)
    b += box(-1.1, 0, 1.1, 0.6, 'B') + box(-0.5, 0.6, 0.5, 1.2, 'A')
    b += arr(0.5, 0.9, 1.1, 0, '$F$', 'above')
    b += r'\node[below] at (0.3,-0.2) {%s};' % {'zh': '粗糙地面', 'en': 'rough floor'}[L]
    return b + END


Q.append(mc(T, 3,
    r'木塊 A 疊在木塊 B 上，B 放在粗糙的水平地面上，A 與 B 之間的表面也是粗糙的。一個水平向右的力 $F$ 作用於 A，A 和 B 都保持靜止，如下圖所示。下列哪些描述是正確的？\\(1) B 對 A 的摩擦力向左，大小為 $F$。\\(2) A 對 B 的摩擦力向右。\\(3) 地面對 B 的摩擦力向左，大小為 $F$。',
    r'Block A is placed on block B, which rests on a rough horizontal floor. The surface between A and B is also rough. A horizontal force $F$ to the right acts on A, and both A and B stay at rest, as shown below. Which of the following statements are correct?\\(1) The friction of B on A is to the left, with size $F$.\\(2) The friction of A on B is to the right.\\(3) The friction of the floor on B is to the left, with size $F$.',
    st('123'), [st('1'), st('13'), st('23')],
    r'A 靜止：水平方向只有 $F$ 和 B 對 A 的摩擦力，所以後者向左、大小 $F$ (1)。A 對 B 的摩擦力與 B 對 A 的大小相等、方向相反，向右 (2)。B 靜止：水平方向有 A 對 B 向右的 $F$，所以地面對 B 的摩擦力向左、大小 $F$ (3)。',
    r'A is at rest: horizontally only $F$ and the friction of B on A act, so the latter is to the left with size $F$ (1). The friction of A on B is equal and opposite, i.e. to the right (2). B is at rest: it has $F$ to the right from A, so the floor’s friction on B is to the left with size $F$ (3).',
    **figs(b30)))

# B31 中：手按書——力的數目與 R、W 的關係
Q.append(mc(T, 2,
    r'一本書放在水平桌面上，一名學生用手豎直向下按着書，書保持靜止。下列哪一項正確描述作用於書的力？（$R$：桌面對書的正向反作用力，$W$：書的重量）',
    r'A book lies on a horizontal table and a student presses vertically down on it with his hand. The book stays at rest. Which of the following correctly describes the forces acting on the book? ($R$: normal reaction of the table on the book; $W$: weight of the book)',
    ('共 3 個力，$R>W$', '3 forces in total, $R>W$'),
    [('共 3 個力，$R=W$', '3 forces in total, $R=W$'), ('共 2 個力，$R=W$', '2 forces in total, $R=W$'), ('共 4 個力，$R>W$', '4 forces in total, $R>W$')],
    r'書受 $W$、手的推力 $P$（向下）和 $R$（向上）三個力。靜止時 $R=W+P$，所以 $R>W$。4 個力：誤把書對桌面的壓力也計算在內。',
    r'Three forces act on the book: $W$, the push $P$ of the hand (down) and $R$ (up). At rest, $R=W+P$, so $R>W$. 4 forces: the push of the book on the table wrongly counted.'))

# B32 難：直升機吊貨物勻速下降
Q.append(mc(T, 3,
    r'一架直升機以一條豎直的纜索吊着一件貨物。貨物的重量為 $W$，所受的空氣阻力大小為 $D$。若貨物以勻速豎直下降，纜索的張力是多少？',
    r'A helicopter carries a load with a vertical cable. The weight of the load is $W$ and the air resistance on it has size $D$. If the load moves vertically downwards at a constant velocity, what is the tension in the cable?',
    '$W-D$', ['$W+D$', '$W$', '$D-W$'],
    r'貨物向下運動，空氣阻力向上。勻速時合力為零：$T+D=W$，$T=W-D$。$W+D$ 是貨物以勻速上升時的張力（空氣阻力向下）；$W$：漏了空氣阻力；$D-W$ 是負值，方向倒轉。',
    r'The load moves down, so air resistance acts upwards. At constant velocity the net force is zero: $T+D=W$, so $T=W-D$. $W+D$ is the tension when the load rises at constant velocity (air resistance then acts downwards); $W$: air resistance omitted; $D-W$ is negative, with the signs reversed.'))

# B33 易：真空中下墜的筆
Q.append(mc(T, 1,
    r'一枝筆在已抽真空的長管內由靜止豎直下墜。下列哪一項正確描述作用於筆的力？',
    r'A pen falls vertically from rest inside a long evacuated tube. Which of the following correctly describes the force(s) acting on the pen?',
    ('只有重量', 'its weight only'), [('重量和一個向下的「運動力」', 'its weight and a downward "force of motion"'), ('重量和空氣阻力', 'its weight and air resistance'), ('沒有任何力', 'no force at all')],
    r'管內沒有空氣，沒有空氣阻力；筆也沒有接觸任何物體，所以只受重量。並沒有所謂「運動力」——筆向下加速正是因為重量是唯一的力。',
    r'There is no air, so no air resistance; the pen touches nothing, so only its weight acts. There is no such thing as a "force of motion": the pen accelerates downwards precisely because its weight is the only force.'))


# =====================================================================
# forces — SQ (10)
# =====================================================================
T = 'forces'

# FS1 易：器材帶到月球
me = 25.0
Q.append(sq(T, 1,
    r'一套太空科學器材的質量為 25.0 kg。太空人把它由地球帶到月球。（地球表面 $g=9.81$ m s$^{-2}$；月球表面的重力加速度 $=1.63$ m s$^{-2}$）',
    r'A set of space science equipment has a mass of 25.0 kg. An astronaut takes it from the Earth to the Moon. ($g=9.81$ m s$^{-2}$ on the Earth’s surface; acceleration due to gravity on the Moon’s surface $=1.63$ m s$^{-2}$)',
    [P(2, 2, r'求器材在地球表面的重量。', r'Find the weight of the equipment on the Earth’s surface.',
       r'$W=mg=25.0\times9.81$ \quad 1M\\ $=%s$ N \quad 1A' % sf(me * g),
       r'$W=mg=25.0\times9.81$ \quad 1M\\ $=%s$ N \quad 1A' % sf(me * g), '1M+1A'),
     P(2, 2, r'求器材在月球表面的重量。', r'Find the weight of the equipment on the Moon’s surface.',
       r'$W=25.0\times1.63$ \quad 1M\\ $=%s$ N \quad 1A' % sf(me * gm),
       r'$W=25.0\times1.63$ \quad 1M\\ $=%s$ N \quad 1A' % sf(me * gm), '1M+1A'),
     P(1, 2, r'一名學生說：「器材在月球上較輕，因為它的質量變小了。」指出這句話的錯處。', r'A student says, "The equipment is lighter on the Moon because its mass has become smaller." Point out the mistake in this statement.',
       r'質量不變（仍是 25.0 kg）；變小的是重量，因為月球的 $g$ 較小。 \quad 1',
       r'The mass is unchanged (still 25.0 kg); it is the weight that becomes smaller, because $g$ on the Moon is smaller. \quad 1', '1')]))

# FS2 中：行星上的 W–m 數據
gx2 = 3.70
ms = [0.20, 0.40, 0.60, 0.80, 1.00]
Ws = ['%.2f' % (m_ * gx2) for m_ in ms]
tb = table([(r'$m$ / kg', ['%.2f' % m_ for m_ in ms]), (r'$W$ / N', Ws)])
m3 = 1.35
Q.append(sq(T, 2,
    r'一部探測器在某行星表面用彈簧秤量度不同質量 $m$ 的砝碼的重量 $W$，結果如下表所示。',
    r'A probe on the surface of a planet measures the weight $W$ of standard masses $m$ with a spring balance. The results are shown in the table below.',
    [P(2, 2, r'由表中數據，寫出 $W$ 與 $m$ 的關係，並加以說明。', r'From the data, state the relationship between $W$ and $m$. Explain briefly.',
       r'$W$ 與 $m$ 成正比 \quad 1\\ $W/m$ 的值都相同（$=3.70$ N kg$^{-1}$）／$m$ 加倍時 $W$ 也加倍 \quad 1',
       r'$W$ is directly proportional to $m$ \quad 1\\ $W/m$ is the same for every set of data ($=3.70$ N kg$^{-1}$) / doubling $m$ doubles $W$ \quad 1', '1+1'),
     P(1, 2, r'求該行星表面的重力加速度。', r'Find the acceleration due to gravity on the surface of the planet.',
       r'$g=\dfrac{W}{m}=\dfrac{3.70}{1.00}=3.70$ m s$^{-2}$ \quad 1A',
       r'$g=\dfrac{W}{m}=\dfrac{3.70}{1.00}=3.70$ m s$^{-2}$ \quad 1A', '1A'),
     P(1, 2, r'在該行星上，一塊質量為 1.35 kg 的岩石掛在同一個彈簧秤下，彈簧秤的讀數是多少？', r'On the planet, a rock of mass 1.35 kg hangs from the same spring balance. What is the reading of the balance?',
       r'$W=1.35\times3.70=%s$ N \quad 1A' % sf(m3 * gx2), r'$W=1.35\times3.70=%s$ N \quad 1A' % sf(m3 * gx2), '1A'),
     P(2, 2, r'把同一塊岩石帶回地球，再掛在彈簧秤下。彈簧秤的讀數是多少？若改用樑式天平量度，讀數又會怎樣？' + G, r'The same rock is brought back to the Earth and hung from the spring balance. What is the reading? What would a beam balance read instead? ' + GE,
       r'彈簧秤：$1.35\times9.81=%s$ N \quad 1A\\ 樑式天平量度質量，讀數仍為 1.35 kg（在任何地方都一樣） \quad 1' % sf(m3 * g),
       r'Spring balance: $1.35\times9.81=%s$ N \quad 1A\\ A beam balance measures mass: it still reads 1.35 kg (the same anywhere) \quad 1' % sf(m3 * g), '1A+1')],
    fig=tb))


# FS3 中：疊放的木塊
def fs3(L):
    b = PIC + ground(-1.8, 1.8, 0)
    b += box(-1.0, 0, 1.0, 0.6, 'Q') + box(-0.4, 0.6, 0.4, 1.1, 'P')
    b += r'\node[right] at (1.05,0.3) {2.0 kg}; \node[right] at (0.45,0.85) {0.50 kg};'
    return b + END


mP, mQ = 0.50, 2.0
Q.append(sq(T, 2,
    r'木塊 P（質量 0.50 kg）疊在木塊 Q（質量 2.0 kg）上，Q 放在水平桌面上，兩者都靜止，如下圖所示。' + G,
    r'Block P (mass 0.50 kg) is placed on block Q (mass 2.0 kg), which rests on a horizontal table. Both are at rest, as shown below. ' + GE,
    [P(2, 2, r'求 Q 對 P 的正向反作用力。', r'Find the normal reaction of Q on P.',
       r'P 靜止，$R_{QP}=W_P$ \quad 1M\\ $=0.50\times9.81=%s$ N \quad 1A' % sf(mP * g),
       r'P is at rest, so $R_{QP}=W_P$ \quad 1M\\ $=0.50\times9.81=%s$ N \quad 1A' % sf(mP * g), '1M+1A'),
     P(3, 3, r'寫出作用於 Q 的所有力的名稱，並求桌面對 Q 的正向反作用力。', r'Name all the forces acting on Q and find the normal reaction of the table on Q.',
       r'Q 的重量、P 對 Q 向下的壓力、桌面對 Q 向上的正向反作用力 \quad 1\\ $R=W_Q+%s$ \quad 1M\\ $=2.0\times9.81+%s=%s$ N \quad 1A' % (sf(mP * g), sf(mP * g), sf((mP + mQ) * g)),
       r'the weight of Q, the downward push of P on Q, the upward normal reaction of the table on Q \quad 1\\ $R=W_Q+%s$ \quad 1M\\ $=2.0\times9.81+%s=%s$ N \quad 1A' % (sf(mP * g), sf(mP * g), sf((mP + mQ) * g)), '1+1M+1A'),
     P(1, 2, r'一名學生說：「桌面對 Q 的正向反作用力等於 Q 的重量。」這說法是否正確？試加解釋。', r'A student says, "The normal reaction of the table on Q equals the weight of Q." Is this correct? Explain.',
       r'不正確：Q 還受 P 向下的壓力，所以正向反作用力大於 Q 的重量。 \quad 1',
       r'Incorrect: Q is also pushed down by P, so the normal reaction is greater than the weight of Q. \quad 1', '1')],
    **figs(fs3)))


# FS4 中：繩向上拉箱子
def fs4(L):
    b = PIC + ground(-1.6, 1.6, 0)
    b += box(-0.6, 0, 0.6, 0.8, '8.0 kg')
    b += r'\draw[thick] (0,0.8) -- (0,1.6);'
    b += arr(0, 1.6, 0, 0.7, '$T$', 'right')
    return b + END


mb4, T4 = 8.0, 30.0
Q.append(sq(T, 2,
    r'一個質量為 8.0 kg 的箱子放在水平地面上，一條豎直的繩繫在箱頂，繩的張力為 $T$，如下圖所示。' + G,
    r'A box of mass 8.0 kg rests on a horizontal floor. A vertical rope is tied to the top of the box, and the tension in the rope is $T$, as shown below. ' + GE,
    [P(2, 3, r'當 $T=30$ N 時，箱子仍留在地面上。求地面對箱子的正向反作用力。', r'When $T=30$ N, the box stays on the floor. Find the normal reaction of the floor on the box.',
       r'$R+T=W$ \quad 1M\\ $R=8.0\times9.81-30=%s$ N \quad 1A' % sf(mb4 * g - T4),
       r'$R+T=W$ \quad 1M\\ $R=8.0\times9.81-30=%s$ N \quad 1A' % sf(mb4 * g - T4), '1M+1A'),
     P(1, 2, r'$T$ 至少要多大，箱子才會開始離開地面？', r'What is the minimum value of $T$ for the box to start leaving the floor?',
       r'$R=0$ 時，$T=W=%s$ N \quad 1A' % sf(mb4 * g), r'When $R=0$, $T=W=%s$ N \quad 1A' % sf(mb4 * g), '1A'),
     P(2, 3, r'解釋為何 $T$ 增加時，地面對箱子的正向反作用力會減少。', r'Explain why the normal reaction of the floor on the box decreases as $T$ increases.',
       r'箱子靜止，向上的力 $R+T$ 必須等於重量 $W$（不變） \quad 1\\ 所以 $T$ 愈大，$R=W-T$ 愈小 \quad 1',
       r'The box is at rest, so the upward forces $R+T$ must equal the (constant) weight $W$ \quad 1\\ so the larger $T$ is, the smaller $R=W-T$ becomes \quad 1', '1+1')],
    **figs(fs4)))

# FS5 難：靜摩擦與動摩擦
tb5_zh = table([('推力 / N', ['0', '40', '80', '120', '100']),
                ('衣櫃的情況', ['靜止', '靜止', '靜止', '剛開始移動', r'勻速移動'])], cw=2.1, hw=2.4)
tb5_en = table([('push / N', ['0', '40', '80', '120', '100']),
                ('wardrobe', ['at rest', 'at rest', 'at rest', 'starts moving', 'steady motion'])], cw=2.3, hw=2.2)
Q.append(sq(T, 3,
    r'一名工人用水平力推一個放在粗糙水平地面上的衣櫃。他把推力由零逐漸增加，衣櫃在推力為 120 N 時剛開始移動；之後他只需用 100 N 的推力，便可使衣櫃以勻速移動。下表記錄了這些情況。',
    r'A worker pushes a wardrobe on a rough horizontal floor with a horizontal force. He increases the push gradually from zero. The wardrobe just starts to move when the push is 120 N; after that, a push of only 100 N keeps it moving at a constant velocity. The table records these situations.',
    [P(1, 2, r'推力為 40 N 時，衣櫃所受的摩擦力是多少？方向如何？', r'What is the friction on the wardrobe when the push is 40 N? State its direction.',
       r'40 N，與推力方向相反 \quad 1A', r'40 N, opposite to the push \quad 1A', '1A'),
     P(2, 3, r'解釋為何推力由 0 增至 80 N 期間，衣櫃仍然靜止。', r'Explain why the wardrobe stays at rest while the push increases from 0 to 80 N.',
       r'靜摩擦力會隨推力增加，大小與推力相等、方向相反 \quad 1\\ 合力保持為零，所以衣櫃靜止 \quad 1',
       r'The static friction increases with the push, always equal in size and opposite in direction \quad 1\\ so the net force stays zero and the wardrobe remains at rest \quad 1', '1+1'),
     P(1, 2, r'衣櫃以勻速移動時，所受的摩擦力是多少？', r'What is the friction on the wardrobe when it moves at a constant velocity?',
       r'100 N（勻速時合力為零） \quad 1A', r'100 N (zero net force at constant velocity) \quad 1A', '1A'),
     P(2, 3, r'比較衣櫃剛開始移動前與移動時的摩擦力，並據此解釋為何推動靜止的重物時，「起步」最吃力。', r'Compare the friction just before the wardrobe starts to move with the friction while it moves. Hence explain why it is hardest to get a heavy object started.',
       r'最大靜摩擦力（120 N）大於動摩擦力（100 N） \quad 1\\ 所以要令物體開始移動需較大的推力，移動後所需推力較小 \quad 1',
       r'The maximum static friction (120 N) is greater than the kinetic friction (100 N) \quad 1\\ so a larger push is needed to start the motion, and a smaller one keeps it moving \quad 1', '1+1')],
    fig_zh=tb5_zh, fig_en=tb5_en))


# FS6 中：雀鳥飼料器
def fs6(L):
    b = PIC + ceiling(-1.2, 1.2, 2.8)
    b += r'\draw[thick] (0,2.8) -- (0,2.55); \draw[thick] (0,2.45) circle (0.1);'
    b += r'\draw[thick] (0,2.35) -- (0,1.5);'
    b += r'\filldraw[fill=gray!15,draw=black,thick] (-0.45,0.4) -- (-0.45,1.5) -- (0.45,1.5) -- (0.45,0.4) -- cycle;'
    b += r'\draw[thick] (-0.75,0.4) -- (0.75,0.4);'
    b += r'\node[right] at (0.15,2.45) {%s}; \node[right] at (0.05,1.95) {%s};' % ({'zh': '鈎', 'en': 'hook'}[L], {'zh': '繩', 'en': 'string'}[L])
    b += r'\node[right] at (0.5,0.95) {%s};' % {'zh': '飼料器', 'en': 'feeder'}[L]
    return b + END


mfd, mbd, Tmax = 1.2, 0.15, 16.0
nmax = int((Tmax - mfd * g) / (mbd * g))
Q.append(sq(T, 2,
    r'一個質量為 1.2 kg 的雀鳥飼料器以一條豎直的輕繩掛在鈎上，保持靜止，如下圖所示。' + G,
    r'A bird feeder of mass 1.2 kg hangs at rest from a hook by a vertical light string, as shown below. ' + GE,
    [P(2, 2, r'求繩的張力。', r'Find the tension in the string.',
       r'$T=W=1.2\times9.81$ \quad 1M\\ $=%s$ N \quad 1A' % sf(mfd * g), r'$T=W=1.2\times9.81$ \quad 1M\\ $=%s$ N \quad 1A' % sf(mfd * g), '1M+1A'),
     P(2, 2, r'一隻質量為 0.15 kg 的雀鳥站在飼料器上，飼料器仍然靜止。求繩的新張力。', r'A bird of mass 0.15 kg perches on the feeder, which stays at rest. Find the new tension in the string.',
       r'$T=(1.2+0.15)\times9.81$ \quad 1M\\ $=%s$ N \quad 1A' % sf((mfd + mbd) * g), r'$T=(1.2+0.15)\times9.81$ \quad 1M\\ $=%s$ N \quad 1A' % sf((mfd + mbd) * g), '1M+1A'),
     P(2, 3, r'若繩的張力超過 16.0 N，繩便會斷。最多可以有多少隻這樣的雀鳥同時靜止地站在飼料器上？', r'The string breaks if the tension exceeds 16.0 N. At most how many such birds can perch on the feeder at the same time while it stays at rest?',
       r'$16.0-%s=%s$ N，$\dfrac{%s}{%s}=%s$ \quad 1M\\ 最多 %d 隻 \quad 1A' % (sf(mfd * g), sf(Tmax - mfd * g), sf(Tmax - mfd * g), sf(mbd * g), sf((Tmax - mfd * g) / (mbd * g)), nmax),
       r'$16.0-%s=%s$ N, $\dfrac{%s}{%s}=%s$ \quad 1M\\ at most %d birds \quad 1A' % (sf(mfd * g), sf(Tmax - mfd * g), sf(Tmax - mfd * g), sf(mbd * g), sf((Tmax - mfd * g) / (mbd * g)), nmax), '1M+1A')],
    **figs(fs6)))

# FS7 中：空氣阻力
mball, Dair = 0.12, 0.60
Q.append(sq(T, 2,
    r'一個質量為 0.12 kg 的膠球由高處靜止釋放，在空氣中豎直下墜。某一刻，球所受的空氣阻力為 0.60 N。' + G,
    r'A plastic ball of mass 0.12 kg is released from rest at a height and falls vertically through the air. At a certain instant, the air resistance on the ball is 0.60 N. ' + GE,
    [P(2, 2, r'寫出兩個會影響球所受空氣阻力的因素。', r'State two factors that affect the air resistance on the ball.',
       r'球的速率 \quad 1\\ 球的大小（截面面積）／形狀 \quad 1', r'the speed of the ball \quad 1\\ the size (cross-sectional area) / shape of the ball \quad 1', '1+1'),
     P(1, 2, r'求球的重量。', r'Find the weight of the ball.',
       r'$W=0.12\times9.81=%s$ N \quad 1A' % sf(mball * g), r'$W=0.12\times9.81=%s$ N \quad 1A' % sf(mball * g), '1A'),
     P(2, 3, r'在該一刻，球的速率正在增加、不變還是減少？試加解釋。', r'At that instant, is the speed of the ball increasing, constant or decreasing? Explain.',
       r'增加 \quad 1\\ 重量 %s N 大於空氣阻力 0.60 N，合力向下（與運動方向相同） \quad 1' % sf(mball * g),
       r'increasing \quad 1\\ the weight %s N is greater than the air resistance 0.60 N, so the net force is downward (same direction as the motion) \quad 1' % sf(mball * g), '1+1'),
     P(1, 2, r'其後空氣阻力增至與重量相等。描述球此後的運動。', r'Later the air resistance increases until it equals the weight. Describe the subsequent motion of the ball.',
       r'合力為零，球以勻速（終端速度）下墜 \quad 1', r'zero net force: the ball falls at a constant velocity (terminal velocity) \quad 1', '1')]))


# FS8 易：辨認力的種類
def fs8(L):
    b = PIC + ground(-1.8, 2.6, 0)
    b += box(-0.7, 0, 0.7, 0.8, {'zh': '木箱', 'en': 'crate'}[L])
    b += r'\draw[thick] (0.7,0.4) -- (2.4,0.4);'
    b += motion(-1.6, 1.1, L, 1.0)
    b += r'\node[below] at (0.8,-0.2) {%s};' % {'zh': '粗糙地面', 'en': 'rough floor'}[L]
    return b + END


Q.append(sq(T, 1,
    r'一條水平的繩拉着一個木箱，木箱在粗糙的水平地面上向右移動，如下圖所示。寫出下列各力的名稱。',
    r'A horizontal rope pulls a crate so that it moves to the right on a rough horizontal floor, as shown below. Name each of the following forces.',
    [P(1, 1, r'繩對木箱的拉力。', r'The pull of the rope on the crate.', r'張力 \quad 1', r'tension \quad 1', '1'),
     P(1, 1, r'地面對木箱、沿地面方向並與運動方向相反的力。', r'The force of the floor on the crate along the floor, opposite to the motion.', r'摩擦力 \quad 1', r'friction \quad 1', '1'),
     P(1, 1, r'地面對木箱、垂直於地面向上的力。', r'The force of the floor on the crate, perpendicular to the floor and upward.', r'正向反作用力 \quad 1', r'normal reaction \quad 1', '1'),
     P(1, 1, r'作用於木箱而又不需要接觸的力。', r'The force on the crate that acts without contact.', r'重量（地球的引力） \quad 1', r'weight (gravitational pull of the Earth) \quad 1', '1')],
    **figs(fs8)))

# FS9 難：火星車
mr9, gM, nw = 900.0, 3.71, 6
Q.append(sq(T, 3,
    r'一部質量為 900 kg 的火星車在地球上測試後被送到火星。火星表面的重力加速度為 3.71 m s$^{-2}$。火星車有 6 個車輪，靜止在水平地面上時，每個車輪承受相同的正向反作用力。' + G,
    r'A Mars rover of mass 900 kg is tested on the Earth and then sent to Mars, where the acceleration due to gravity is 3.71 m s$^{-2}$. The rover has 6 wheels. When it rests on horizontal ground, each wheel receives the same normal reaction. ' + GE,
    [P(1, 1, r'火星車在火星上的質量是多少？', r'What is the mass of the rover on Mars?', r'900 kg \quad 1A', r'900 kg \quad 1A', '1A'),
     P(2, 2, r'求火星車在火星上的重量。', r'Find the weight of the rover on Mars.',
       r'$W=900\times3.71$ \quad 1M\\ $=%s$ N \quad 1A' % sci(mr9 * gM), r'$W=900\times3.71$ \quad 1M\\ $=%s$ N \quad 1A' % sci(mr9 * gM), '1M+1A'),
     P(2, 2, r'火星車靜止在火星的水平地面上。求地面對每個車輪的正向反作用力。', r'The rover rests on horizontal ground on Mars. Find the normal reaction of the ground on each wheel.',
       r'$6R=W$ \quad 1M\\ $R=\dfrac{%s}{6}=%s$ N \quad 1A' % (sci(mr9 * gM), sf(mr9 * gM / nw)),
       r'$6R=W$ \quad 1M\\ $R=\dfrac{%s}{6}=%s$ N \quad 1A' % (sci(mr9 * gM), sf(mr9 * gM / nw)), '1M+1A'),
     P(1, 2, r'工程師說：「車輪在地球測試時沒有損壞，在火星上便不會因為承受火星車的重量而損壞。」試加解釋。', r'An engineer says, "Since the wheels were not damaged in the tests on the Earth, they will not be damaged on Mars by supporting the weight of the rover." Explain.',
       r'在地球上每個車輪承受 $\dfrac{900\times9.81}{6}=%s$ N，比在火星上的 %s N 大，所以在火星上所受的力較小 \quad 1' % (sf(mr9 * g / nw), sf(mr9 * gM / nw)),
       r'On the Earth each wheel supports $\dfrac{900\times9.81}{6}=%s$ N, more than the %s N on Mars, so the force on each wheel is smaller on Mars \quad 1' % (sf(mr9 * g / nw), sf(mr9 * gM / nw)), '1')]))


# FS10 中：力感應器提起箱子
def fs10(L):
    b = PIC + ground(-1.8, 1.8, 0)
    b += box(-0.6, 0, 0.6, 0.6, '1.5 kg')
    b += r'\draw[thick] (0,0.6) -- (0,1.2);'
    b += r'\filldraw[fill=white,draw=black,thick] (-0.25,1.2) rectangle (0.25,1.9);'
    b += r'\draw[thick] (0,1.9) -- (0,2.4);'
    b += r'\node[right] at (0.3,1.55) {%s};' % {'zh': '力感應器', 'en': 'force sensor'}[L]
    return b + END


mb10, Pu = 1.5, 8.0
Q.append(sq(T, 2,
    r'一名學生用一個手持的力感應器，以一條豎直的繩提起一個質量為 1.5 kg 的箱子，如下圖所示。' + G,
    r'A student uses a hand-held force sensor and a vertical string to lift a box of mass 1.5 kg, as shown below. ' + GE,
    [P(2, 2, r'箱子離開地面後，被以勻速向上提起。力感應器的讀數是多少？', r'After leaving the floor, the box is lifted upwards at a constant velocity. What is the reading of the force sensor?',
       r'勻速時 $T=W$ \quad 1M\\ $=1.5\times9.81=%s$ N \quad 1A' % sf(mb10 * g), r'At constant velocity $T=W$ \quad 1M\\ $=1.5\times9.81=%s$ N \quad 1A' % sf(mb10 * g), '1M+1A'),
     P(2, 3, r'一名同學認為箱子向上移動，所以感應器的讀數一定大於箱子的重量。用牛頓第一定律解釋他錯在哪裏。', r'A classmate thinks that since the box moves upwards, the sensor reading must be greater than the weight of the box. Use Newton’s first law to explain why he is wrong.',
       r'箱子以勻速運動，根據牛頓第一定律合力為零 \quad 1\\ 所以向上的張力等於重量，不需要大於重量 \quad 1',
       r'The box moves at constant velocity, so by Newton’s first law the net force is zero \quad 1\\ hence the upward tension equals the weight; it need not be greater \quad 1', '1+1'),
     P(2, 2, r'箱子放回地面後，學生把感應器向上拉，讀數為 8.0 N，箱子沒有離開地面。求地面對箱子的正向反作用力。', r'The box is put back on the floor. The student pulls the sensor upwards; the reading is 8.0 N and the box does not leave the floor. Find the normal reaction of the floor on the box.',
       r'$R=W-T=%s-8.0$ \quad 1M\\ $=%s$ N \quad 1A' % (sf(mb10 * g), sf(mb10 * g - Pu)), r'$R=W-T=%s-8.0$ \quad 1M\\ $=%s$ N \quad 1A' % (sf(mb10 * g), sf(mb10 * g - Pu)), '1M+1A')],
    **figs(fs10)))

# =====================================================================
# forces — S (7)
# =====================================================================
ma = 0.450
Q.append(s(T, 1, 2, 3, r'一個蘋果的質量為 450 g。求它在地球表面的重量。' + G,
    r'An apple has a mass of 450 g. Find its weight on the Earth’s surface. ' + GE,
    r'$m=0.450$ kg \quad 1M\\ $W=0.450\times9.81=%s$ N \quad 1A' % sf(ma * g),
    r'$m=0.450$ kg \quad 1M\\ $W=0.450\times9.81=%s$ N \quad 1A' % sf(ma * g)))

Wp = 686.0
Q.append(s(T, 1, 2, 3, r'一名男子在地球表面的重量為 686 N。求他的質量。' + G,
    r'A man has a weight of 686 N on the Earth’s surface. Find his mass. ' + GE,
    r'$m=\dfrac{W}{g}=\dfrac{686}{9.81}$ \quad 1M\\ $=%s$ kg \quad 1A' % sf(Wp / g),
    r'$m=\dfrac{W}{g}=\dfrac{686}{9.81}$ \quad 1M\\ $=%s$ kg \quad 1A' % sf(Wp / g)))

Wmoon = 8.15
mrock = Wmoon / gm
Q.append(s(T, 2, 3, 4, r'一塊岩石在月球表面的重量為 8.15 N（月球表面的重力加速度為 1.63 m s$^{-2}$）。把它帶回地球，它在地球表面的重量是多少？' + G,
    r'A rock weighs 8.15 N on the Moon’s surface (acceleration due to gravity on the Moon $=1.63$ m s$^{-2}$). It is brought back to the Earth. What is its weight on the Earth’s surface? ' + GE,
    r'$m=\dfrac{8.15}{1.63}=%s$ kg \quad 1M\\ 質量不變 \quad 1M\\ $W=%s\times9.81=%s$ N \quad 1A' % (sf(mrock), sf(mrock), sf(mrock * g)),
    r'$m=\dfrac{8.15}{1.63}=%s$ kg \quad 1M\\ the mass is unchanged \quad 1M\\ $W=%s\times9.81=%s$ N \quad 1A' % (sf(mrock), sf(mrock), sf(mrock * g))))

mbx, mcat = 3.0, 1.2
Q.append(s(T, 2, 2, 3, r'一個質量為 3.0 kg 的紙箱放在水平地面上，一隻質量為 1.2 kg 的貓靜止地伏在紙箱頂上。求地面對紙箱的正向反作用力。' + G,
    r'A carton of mass 3.0 kg rests on a horizontal floor, and a cat of mass 1.2 kg lies at rest on top of the carton. Find the normal reaction of the floor on the carton. ' + GE,
    r'$R=W_\text{箱}+$ 貓對箱的壓力 $=(3.0+1.2)\times9.81$ \quad 1M\\ $=%s$ N \quad 1A' % sf((mbx + mcat) * g),
    r'$R=W_\text{carton}+$ push of the cat $=(3.0+1.2)\times9.81$ \quad 1M\\ $=%s$ N \quad 1A' % sf((mbx + mcat) * g)))

mct = 850.0
Q.append(s(T, 2, 2, 3, r'一個質量為 850 kg 的貨櫃由兩條相同的豎直鋼纜吊着，保持靜止，兩條鋼纜的張力相同。求每條鋼纜的張力。' + G,
    r'A container of mass 850 kg hangs at rest from two identical vertical steel cables, which have equal tensions. Find the tension in each cable. ' + GE,
    r'$2T=W=850\times9.81$ \quad 1M\\ $T=%s$ N \quad 1A' % sci(mct * g / 2),
    r'$2T=W=850\times9.81$ \quad 1M\\ $T=%s$ N \quad 1A' % sci(mct * g / 2)))

m6, Pd, Tu6 = 15.0, 40.0, 60.0
Q.append(s(T, 3, 3, 4, r'一個質量為 15 kg 的箱子放在水平地面上。一名學生用 40 N 的力豎直向下按箱頂，同時一條繫在箱上的繩以 60 N 的力把箱子豎直向上拉。箱子保持靜止。求地面對箱子的正向反作用力。' + G,
    r'A box of mass 15 kg rests on a horizontal floor. A student presses down vertically on its top with a force of 40 N, while a rope tied to the box pulls it vertically upwards with a force of 60 N. The box stays at rest. Find the normal reaction of the floor on the box. ' + GE,
    r'向上：$R+60$；向下：$W+40$ \quad 1M\\ $R=15\times9.81+40-60$ \quad 1M\\ $=%s$ N \quad 1A' % sf(m6 * g + Pd - Tu6),
    r'Upward: $R+60$; downward: $W+40$ \quad 1M\\ $R=15\times9.81+40-60$ \quad 1M\\ $=%s$ N \quad 1A' % sf(m6 * g + Pd - Tu6)))

Q.append(s(T, 2, 2, 3, r'一個木塊靜止在粗糙的水平地面上，受兩個水平力：18 N 向右及 7.5 N 向左。求地面對木塊的摩擦力的大小和方向。',
    r'A block rests on a rough horizontal floor and is acted on by two horizontal forces: 18 N to the right and 7.5 N to the left. Find the size and direction of the friction of the floor on the block.',
    r'合力為零：$f=18-7.5$ \quad 1M\\ $=10.5$ N，向左 \quad 1A',
    r'Zero net force: $f=18-7.5$ \quad 1M\\ $=10.5$ N, to the left \quad 1A'))


# =====================================================================
# fbd — SQ (20)
# =====================================================================
T = 'fbd'
DRAW = r'畫出{}的隔離體圖，並標示各力的名稱。'
DRAWE = r'Draw the free-body diagram of {}, labelling each force.'


# Q1 易：手按書
def q1(L):
    b = PIC + ground(-1.8, 1.8, 0)
    b += box(-0.7, 0, 0.7, 0.45, {'zh': '書', 'en': 'book'}[L])
    b += arr(0, 1.45, 0, -1.05, '3.0 N', 'right', mid=True)
    return b + END


mq1, Pq1 = 0.60, 3.0
Q.append(sq(T, 1,
    r'一本質量為 0.60 kg 的書放在水平桌面上。一名學生用手對書施加一個 3.0 N 豎直向下的力，書保持靜止，如下圖所示。' + G,
    r'A book of mass 0.60 kg lies on a horizontal table. A student pushes vertically down on the book with a force of 3.0 N, and the book stays at rest, as shown below. ' + GE,
    [P(3, 4, DRAW.format('書'), DRAWE.format('the book'),
       r'重量 $W$ 向下 \quad 1\\ 手的推力 $P$ 向下 \quad 1\\ 桌面的正向反作用力 $R$ 向上 \quad 1',
       r'weight $W$, downward \quad 1\\ push of the hand $P$, downward \quad 1\\ normal reaction of the table $R$, upward \quad 1', '1+1+1'),
     P(1, 1, r'求書的重量。', r'Find the weight of the book.', r'$W=0.60\times9.81=%s$ N \quad 1A' % sf(mq1 * g), r'$W=0.60\times9.81=%s$ N \quad 1A' % sf(mq1 * g), '1A'),
     P(2, 2, r'求桌面對書的正向反作用力。', r'Find the normal reaction of the table on the book.',
       r'$R=W+P$ \quad 1M\\ $=%s+3.0=%s$ N \quad 1A' % (sf(mq1 * g), sf(mq1 * g + Pq1)), r'$R=W+P$ \quad 1M\\ $=%s+3.0=%s$ N \quad 1A' % (sf(mq1 * g), sf(mq1 * g + Pq1)), '1M+1A')],
    **figs(q1)))

# Q2 易：吊燈
mq2 = 2.2
Q.append(sq(T, 1,
    r'一盞質量為 2.2 kg 的吊燈以一條豎直的鏈掛在天花板下，保持靜止。' + G,
    r'A lamp of mass 2.2 kg hangs at rest from the ceiling by a vertical chain. ' + GE,
    [P(2, 3, DRAW.format('吊燈'), DRAWE.format('the lamp'),
       r'重量 $W$ 由重心向下 \quad 1\\ 鏈的張力 $T$ 向上 \quad 1', r'weight $W$, downward from the centre of gravity \quad 1\\ tension $T$ of the chain, upward \quad 1', '1+1'),
     P(1, 2, r'「吊燈對鏈向下的拉力」應否畫在 (a) 的隔離體圖中？試加解釋。', r'Should "the downward pull of the lamp on the chain" be included in the free-body diagram in (a)? Explain.',
       r'不應：這個力是吊燈施於鏈的力，作用在鏈上，不是作用在吊燈上 \quad 1', r'No: it is a force exerted by the lamp on the chain; it acts on the chain, not on the lamp \quad 1', '1'),
     P(2, 2, r'求鏈的張力。', r'Find the tension in the chain.', r'靜止，$T=W$ \quad 1M\\ $=2.2\times9.81=%s$ N \quad 1A' % sf(mq2 * g),
       r'At rest, $T=W$ \quad 1M\\ $=2.2\times9.81=%s$ N \quad 1A' % sf(mq2 * g), '1M+1A')]))


# Q3 中：繩拉箱子勻速
def q3(L):
    b = PIC + ground(-1.8, 2.8, 0)
    b += box(-0.7, 0, 0.7, 0.8, '15 kg')
    b += r'\draw[thick] (0.7,0.4) -- (2.3,0.4);' + arr(2.3, 0.4, 0.4, 0, '40 N', 'right')
    b += motion(-1.6, 1.15, L, 1.0)
    b += r'\node[below] at (0.6,-0.2) {%s};' % {'zh': '粗糙地面', 'en': 'rough floor'}[L]
    return b + END


mq3, Tq3 = 15.0, 40.0
Q.append(sq(T, 2,
    r'一條水平的繩以 40 N 的力拉一個質量為 15 kg 的箱子，箱子在粗糙的水平地面上以勻速向右移動，如下圖所示。' + G,
    r'A horizontal rope pulls a box of mass 15 kg with a force of 40 N. The box moves to the right at a constant velocity on a rough horizontal floor, as shown below. ' + GE,
    [P(2, 4, DRAW.format('箱子'), DRAWE.format('the box'),
       r'$W$ 向下、$R$ 向上 \quad 1\\ 張力 $T$ 向右、摩擦力 $f$ 向左 \quad 1', r'$W$ down, $R$ up \quad 1\\ tension $T$ to the right, friction $f$ to the left \quad 1', '1+1'),
     P(2, 2, r'解釋為何箱子所受的摩擦力是 40 N。', r'Explain why the friction on the box is 40 N.',
       r'箱子以勻速運動，根據牛頓第一定律合力為零 \quad 1\\ 所以摩擦力與張力大小相等，即 40 N \quad 1', r'The box moves at constant velocity, so by Newton’s first law the net force is zero \quad 1\\ hence the friction equals the tension, 40 N \quad 1', '1+1'),
     P(1, 1, r'求地面對箱子的正向反作用力。', r'Find the normal reaction of the floor on the box.',
       r'$R=W=15\times9.81=%s$ N \quad 1A' % sf(mq3 * g), r'$R=W=15\times9.81=%s$ N \quad 1A' % sf(mq3 * g), '1A')],
    **figs(q3)))


# Q4 中：疊放木塊（分開畫 A、B）
def q4(L):
    b = PIC + ground(-1.8, 1.8, 0)
    b += box(-1.1, 0, 1.1, 0.55, 'B') + box(-0.45, 0.55, 0.45, 1.15, 'A')
    b += r'\node[right] at (1.15,0.28) {%s kg}; \node[right] at (0.5,0.85) {%s kg};' % (sf(mB4, 2), sf(mA4, 2))
    return b + END


mA4, mB4 = 2.5, 4.0
Q.append(sq(T, 2,
    r'木塊 A（質量 %s kg）放在木塊 B（質量 %s kg）上，B 放在水平地面上，全部靜止，如下圖所示。' % (sf(mA4, 2), sf(mB4, 2)) + G,
    r'Block A (mass %s kg) is placed on block B (mass %s kg), which rests on a horizontal floor. Everything is at rest, as shown below. ' % (sf(mA4, 2), sf(mB4, 2)) + GE,
    [P(2, 3, DRAW.format(' A '), DRAWE.format('A'),
       r'A 的重量 $W_A$ 向下 \quad 1\\ B 對 A 的正向反作用力 $R_1$ 向上 \quad 1', r'weight of A, $W_A$, downward \quad 1\\ normal reaction of B on A, $R_1$, upward \quad 1', '1+1'),
     P(3, 3, DRAW.format(' B '), DRAWE.format('B'),
       r'B 的重量 $W_B$ 向下 \quad 1\\ A 對 B 的壓力 $R_1$ 向下 \quad 1\\ 地面對 B 的正向反作用力 $R_2$ 向上 \quad 1', r'weight of B, $W_B$, downward \quad 1\\ push of A on B, $R_1$, downward \quad 1\\ normal reaction of the floor on B, $R_2$, upward \quad 1', '1+1+1'),
     P(2, 2, r'求地面對 B 的正向反作用力。', r'Find the normal reaction of the floor on B.',
       r'$R_2=W_B+R_1=%s\times9.81+%s\times9.81$ \quad 1M\\ $=%s$ N \quad 1A' % (sf(mB4, 2), sf(mA4, 2), sf((mA4 + mB4) * g)), r'$R_2=W_B+R_1=%s\times9.81+%s\times9.81$ \quad 1M\\ $=%s$ N \quad 1A' % (sf(mB4, 2), sf(mA4, 2), sf((mA4 + mB4) * g)), '1M+1A')],
    **figs(q4)))


# Q5 難：跳傘員三個階段
def q5(L):
    u = 0.55
    b = PIC
    for i in range(9):
        b += r'\draw[gray!50,thin] (%.2f,0) -- (%.2f,%.2f);' % (i * u, i * u, 6 * u)
    for j in range(7):
        b += r'\draw[gray!50,thin] (0,%.2f) -- (%.2f,%.2f);' % (j * u, 8 * u, j * u)
    b += r'\draw[->,thick] (0,0) -- (%.2f,0) node[right] {$t$};' % (8 * u + 0.3)
    b += r'\draw[->,thick] (0,0) -- (0,%.2f) node[above] {$v$};' % (6 * u + 0.3)
    b += r'\draw[very thick] (0,0) .. controls (%.2f,%.2f) and (%.2f,%.2f) .. (%.2f,%.2f) -- (%.2f,%.2f)' % (1.2 * u, 4.2 * u, 2.0 * u, 5 * u, 3.2 * u, 5 * u, 4.2 * u, 5 * u)
    b += r' .. controls (%.2f,%.2f) and (%.2f,%.2f) .. (%.2f,%.2f) -- (%.2f,%.2f);' % (4.6 * u, 2.4 * u, 5.0 * u, 1.6 * u, 6.0 * u, 1.6 * u, 8 * u, 1.6 * u)
    def bz(p0, p1, p2, p3, t):
        return tuple((1 - t) ** 3 * a + 3 * (1 - t) ** 2 * t * b_ + 3 * (1 - t) * t * t * c_ + t ** 3 * d_ for a, b_, c_, d_ in zip(p0, p1, p2, p3))
    pts = {'P': bz((0, 0), (1.2, 4.2), (2.0, 5), (3.2, 5), 0.3), 'Q': (3.7, 5.0),
           'S': bz((4.2, 5), (4.6, 2.4), (5.0, 1.6), (6.0, 1.6), 0.3), 'U': (7.0, 1.6)}
    for lab, (x, y) in pts.items():
        b += r'\fill (%.2f,%.2f) circle (1.5pt) node[above right,inner sep=1pt] {%s};' % (x * u, y * u, lab)
    return b + END


Q.append(sq(T, 3,
    r'一名跳傘員從靜止的熱氣球豎直跳下。下圖是他的速度–時間線圖（向下為正）：P 是開傘前速率正在增加的時刻，Q 是他以終端速度下降的時刻，S 是剛打開降落傘後的時刻，U 是開傘後以較低的終端速度下降的時刻。以方塊代表跳傘員（連降落傘），$W$ 為總重量，$D$ 為空氣阻力。',
    r'A skydiver jumps vertically from a stationary hot-air balloon. The figure shows his velocity–time graph (downward positive): P is an instant before the parachute opens when his speed is increasing; Q is when he falls at terminal velocity; S is just after the parachute opens; U is when he falls at a lower terminal velocity after the parachute has opened. Represent the skydiver (with parachute) by a block; $W$ is the total weight and $D$ is the air resistance.',
    [P(2, 3, r'畫出跳傘員在 P 時的隔離體圖，並以箭咀長度表示力的相對大小。', r'Draw the free-body diagram of the skydiver at P, using arrow lengths to show the relative sizes of the forces.',
       r'$W$ 向下、$D$ 向上 \quad 1\\ $W$ 的箭咀比 $D$ 的長 \quad 1', r'$W$ down, $D$ up \quad 1\\ the $W$ arrow longer than the $D$ arrow \quad 1', '1+1'),
     P(1, 2, r'Q 和 U 兩個時刻的隔離體圖有甚麼共通點？', r'What do the free-body diagrams at Q and at U have in common?',
       r'兩者都是 $D=W$（箭咀等長），合力為零 \quad 1', r'In both, $D=W$ (equal arrows) and the net force is zero \quad 1', '1'),
     P(2, 3, r'畫出跳傘員在 S 時的隔離體圖，並解釋他在這時刻的速率怎樣改變。', r'Draw the free-body diagram of the skydiver at S, and explain how his speed changes at this instant.',
       r'$D$ 向上，比 $W$ 長 \quad 1\\ 合力向上（與運動方向相反），所以速率減少 \quad 1', r'$D$ up and longer than $W$ \quad 1\\ the net force is upward (opposite to the motion), so his speed decreases \quad 1', '1+1'),
     P(1, 2, r'在 U 時的空氣阻力與在 Q 時的相比，哪一個較大？試加解釋。', r'Is the air resistance at U greater than, equal to or smaller than that at Q? Explain.',
       r'相等：兩個時刻都是勻速，空氣阻力都等於重量 \quad 1', r'Equal: at both instants the velocity is constant, so the air resistance equals the weight in each case \quad 1', '1')],
    **figs(q5)))


# Q6 中：無人機吊包裹懸停
def q6(L):
    b = PIC
    b += r'\filldraw[fill=gray!25,draw=black,thick] (-0.6,2.0) rectangle (0.6,2.35);'
    b += r'\draw[thick] (-1.2,2.5) -- (-0.4,2.5) (0.4,2.5) -- (1.2,2.5) (-0.8,2.35) -- (-0.8,2.5) (0.8,2.35) -- (0.8,2.5);'
    b += r'\draw[thick] (0,2.0) -- (0,0.8);'
    b += box(-0.4, 0.3, 0.4, 0.8, {'zh': '包裹', 'en': 'parcel'}[L])
    b += r'\node[right] at (1.3,2.25) {%s};' % {'zh': '無人機', 'en': 'drone'}[L]
    return b + END


md6, mp6 = 1.6, 0.50
Q.append(sq(T, 2,
    r'一部質量為 1.6 kg 的無人機以一條豎直的輕繩吊着一個質量為 0.50 kg 的包裹，在空中靜止懸停，如下圖所示。螺旋槳對無人機產生向上的升力 $L$。空氣阻力不計。' + G,
    r'A drone of mass 1.6 kg carries a parcel of mass 0.50 kg on a vertical light string and hovers at rest, as shown below. The propellers produce an upward lift $L$ on the drone. Neglect air resistance. ' + GE,
    [P(2, 3, DRAW.format('包裹'), DRAWE.format('the parcel'),
       r'包裹的重量 $W_p$ 向下 \quad 1\\ 繩的張力 $T$ 向上 \quad 1', r'weight of the parcel $W_p$, downward \quad 1\\ tension $T$, upward \quad 1', '1+1'),
     P(2, 3, DRAW.format('無人機'), DRAWE.format('the drone'),
       r'升力 $L$ 向上；無人機的重量 $W_d$ 向下 \quad 1\\ 繩的張力 $T$ 向下（繩向下拉無人機） \quad 1', r'lift $L$ up; weight of the drone $W_d$ down \quad 1\\ tension $T$ down (the string pulls the drone down) \quad 1', '1+1'),
     P(2, 3, r'求升力 $L$。', r'Find the lift $L$.',
       r'$T=0.50\times9.81=%s$ N；$L=W_d+T$ \quad 1M\\ $=1.6\times9.81+%s=%s$ N \quad 1A' % (sf(mp6 * g), sf(mp6 * g), sf((md6 + mp6) * g)),
       r'$T=0.50\times9.81=%s$ N; $L=W_d+T$ \quad 1M\\ $=1.6\times9.81+%s=%s$ N \quad 1A' % (sf(mp6 * g), sf(mp6 * g), sf((md6 + mp6) * g)), '1M+1A')],
    **figs(q6)))

# Q7 難：環形磁鐵（三個）
mr7 = 0.030
Q.append(sq(T, 3,
    r'兩個相同的環形磁鐵 X 和 Y 套在一枝固定在底座上的豎直膠棒上，Y 放在底座上，X 因互相排斥而靜止地浮在 Y 上方，如下圖所示。每個磁鐵的質量是 0.030 kg，磁鐵與膠棒之間沒有摩擦。' + G,
    r'Two identical ring magnets X and Y are placed over a vertical plastic rod fixed on a base. Y rests on the base, and X floats at rest above Y because of repulsion, as shown below. Each magnet has a mass of 0.030 kg, and there is no friction between the magnets and the rod. ' + GE,
    [P(2, 3, DRAW.format(' X '), DRAWE.format('X'),
       r'X 的重量 $W$ 向下 \quad 1\\ Y 對 X 的磁力 $F$ 向上（$F=W$） \quad 1', r'weight of X, $W$, downward \quad 1\\ magnetic force of Y on X, $F$, upward ($F=W$) \quad 1', '1+1'),
     P(2, 3, DRAW.format(' Y '), DRAWE.format('Y'),
       r'Y 的重量 $W$ 向下、X 對 Y 的磁力 $F$ 向下 \quad 1\\ 底座的正向反作用力 $R$ 向上 \quad 1', r'weight of Y, $W$, down; magnetic force of X on Y, $F$, down \quad 1\\ normal reaction of the base $R$, up \quad 1', '1+1'),
     P(2, 2, r'求底座對 Y 的正向反作用力。', r'Find the normal reaction of the base on Y.',
       r'$R=W+F=2\times0.030\times9.81$ \quad 1M\\ $=%s$ N \quad 1A' % sf(2 * mr7 * g), r'$R=W+F=2\times0.030\times9.81$ \quad 1M\\ $=%s$ N \quad 1A' % sf(2 * mr7 * g), '1M+1A'),
     P(1, 2, r'一名學生用手指把 X 輕輕按下一點，令 X 靜止在較低的位置。底座對 Y 的正向反作用力會增加、減少還是不變？', r'A student presses X down a little with a finger so that X stays at rest at a lower position. Does the normal reaction of the base on Y increase, decrease or stay the same?',
       r'增加（X 對 Y 的磁力等於 X 的重量加手指的推力，較前大） \quad 1', r'It increases (the magnetic force of X on Y now equals the weight of X plus the finger’s push, which is larger) \quad 1', '1')],
    **figs(b16)))

# Q8 易：球在光滑地面勻速滾動
Q.append(sq(T, 1,
    r'一個球在光滑的水平地面上以勻速向右滾動，空氣阻力不計。',
    r'A ball rolls to the right at a constant velocity on a smooth horizontal floor. Air resistance is negligible.',
    [P(2, 3, DRAW.format('球'), DRAWE.format('the ball'),
       r'重量 $W$ 向下 \quad 1\\ 地面的正向反作用力 $R$ 向上（與 $W$ 等長），沒有水平的力 \quad 1', r'weight $W$, downward \quad 1\\ normal reaction $R$ of the floor, upward (same length as $W$); no horizontal force \quad 1', '1+1'),
     P(2, 3, r'一名同學在隔離體圖上加了一個向右的「推動力」，說「沒有向前的力，球便不會向前運動」。解釋為何這說法錯誤。', r'A classmate adds a forward "driving force" to the diagram, saying "without a forward force the ball would not move forward". Explain why this is wrong.',
       r'根據牛頓第一定律，合力為零時物體保持勻速直線運動 \quad 1\\ 球不需要向前的力來維持運動；沒有其他物體向前推球 \quad 1', r'By Newton’s first law, an object with zero net force keeps moving at constant velocity \quad 1\\ no forward force is needed to keep it moving; nothing is pushing the ball forward \quad 1', '1+1')]))


# Q9 中：汽車勻速
def q9(L):
    b = PIC + ground(-2.2, 2.6, 0)
    b += r'\filldraw[fill=gray!15,draw=black,thick] (-1.3,0.3) -- (-1.3,0.8) -- (-0.6,0.8) -- (-0.3,1.25) -- (0.7,1.25) -- (1.0,0.8) -- (1.4,0.75) -- (1.4,0.3) -- cycle;'
    b += r'\filldraw[fill=white,draw=black,thick] (-0.75,0.25) circle (0.25) (0.85,0.25) circle (0.25);'
    b += motion(1.6, 1.4, L, 0.9)
    return b + END


mq9, Fq9 = 1200.0, 1800.0
Q.append(sq(T, 2,
    r'一輛質量為 1200 kg 的汽車在水平路面上以勻速向右行駛，如下圖所示。路面對汽車向前的推動力為 1800 N。把所有阻力合併為一個力 $D$。' + G,
    r'A car of mass 1200 kg travels to the right at a constant velocity on a level road, as shown below. The forward driving force from the road on the car is 1800 N. Combine all resistive forces into a single force $D$. ' + GE,
    [P(2, 3, DRAW.format('汽車'), DRAWE.format('the car'),
       r'$W$ 向下、$R$ 向上 \quad 1\\ 推動力 $F$ 向右、阻力 $D$ 向左 \quad 1', r'$W$ down, $R$ up \quad 1\\ driving force $F$ to the right, resistance $D$ to the left \quad 1', '1+1'),
     P(2, 2, r'求 $D$ 及路面對汽車的總正向反作用力。', r'Find $D$ and the total normal reaction of the road on the car.',
       r'$D=F=1800$ N \quad 1A\\ $R=W=1200\times9.81=%s$ N \quad 1A' % sci(mq9 * g), r'$D=F=1800$ N \quad 1A\\ $R=W=1200\times9.81=%s$ N \quad 1A' % sci(mq9 * g), '1A+1A'),
     P(2, 3, r'司機把推動力增至 2400 N。在推動力剛增加的一刻，汽車的合力是多少？汽車會怎樣運動？', r'The driver increases the driving force to 2400 N. At the instant the driving force has just increased, what is the net force on the car? How will the car move?',
       r'合力 $=2400-1800=600$ N，向前 \quad 1A\\ 汽車向前加速 \quad 1', r'net force $=2400-1800=600$ N, forward \quad 1A\\ the car accelerates forward \quad 1', '1A+1')],
    **figs(q9)))

# Q10 難：人推牆
mq10, Fq10 = 60.0, 150.0


def q10(L):
    return PIC + b26scene(L).replace(r'\begin{scope}[shift={(5.3,2.9)}]', r'\begin{scope}') + END


Q.append(sq(T, 3,
    r'一名質量為 60 kg 的男子站在粗糙的水平地面上，用雙手以 150 N 的水平力向右推一幅牆，他保持靜止，如下圖所示。' + G,
    r'A man of mass 60 kg stands on a rough horizontal floor and pushes a wall to the right with a horizontal force of 150 N using both hands. He stays at rest, as shown below. ' + GE,
    [P(3, 4, DRAW.format('男子（以方塊代表）'), DRAWE.format('the man (represented by a block)'),
       r'重量 $W$ 向下、地面的正向反作用力 $R$ 向上 \quad 1\\ 牆對男子的推力 $F$ 向左 \quad 1\\ 地面對男子的摩擦力 $f$ 向右 \quad 1', r'weight $W$ down, normal reaction $R$ of the floor up \quad 1\\ push $F$ of the wall on the man, to the left \quad 1\\ friction $f$ of the floor on the man, to the right \quad 1', '1+1+1'),
     P(2, 2, r'求地面對男子的摩擦力及正向反作用力。', r'Find the friction and the normal reaction of the floor on the man.',
       r'$f=F=150$ N（向右） \quad 1A\\ $R=W=60\times9.81=%s$ N \quad 1A' % sf(mq10 * g), r'$f=F=150$ N (to the right) \quad 1A\\ $R=W=60\times9.81=%s$ N \quad 1A' % sf(mq10 * g), '1A+1A'),
     P(2, 3, r'若地面非常光滑（例如濕滑的冰面），男子推牆時會怎樣？試用隔離體圖解釋。', r'If the floor were very slippery (e.g. wet ice), what would happen when the man pushes the wall? Explain using the free-body diagram.',
       r'地面沒有（足夠的）摩擦力平衡牆的推力 \quad 1\\ 合力向左，男子會向後（離開牆）滑動 \quad 1', r'There is no (or not enough) friction to balance the push of the wall \quad 1\\ the net force is to the left, so the man slides backwards, away from the wall \quad 1', '1+1')],
    **figs(q10)))


# Q11 中：用長棒把木塊壓在牆上
def q11(L):
    b = PIC + wall(2.0, -0.3, 2.3, 'right')
    b += box(1.4, 0.7, 2.0, 1.5, '')
    b += r'\draw[line width=2.2pt] (-0.8,1.1) -- (1.4,1.1);'
    b += r'\node[above] at (0.0,1.15) {%s};' % {'zh': '棒', 'en': 'rod'}[L]
    b += r'\node[below] at (1.1,0.55) {%s};' % {'zh': '木塊', 'en': 'block'}[L]
    return b + END


mq11, Pq11 = 0.40, 12.0
Q.append(sq(T, 2,
    r'一名學生用一枝水平的棒以 12 N 的力把一個質量為 0.40 kg 的木塊壓在粗糙的豎直牆上，木塊保持靜止，如下圖所示。' + G,
    r'A student uses a horizontal rod to press a block of mass 0.40 kg against a rough vertical wall with a force of 12 N. The block stays at rest, as shown below. ' + GE,
    [P(2, 4, DRAW.format('木塊'), DRAWE.format('the block'),
       r'重量 $W$ 向下、牆的摩擦力 $f$ 向上 \quad 1\\ 棒的推力 $P$ 向右（指向牆）、牆的正向反作用力 $R$ 向左 \quad 1', r'weight $W$ down, friction $f$ of the wall up \quad 1\\ push $P$ of the rod to the right (towards the wall), normal reaction $R$ of the wall to the left \quad 1', '1+1'),
     P(2, 2, r'求牆對木塊的摩擦力和正向反作用力。', r'Find the friction and the normal reaction of the wall on the block.',
       r'$f=W=0.40\times9.81=%s$ N（向上） \quad 1A\\ $R=P=12$ N \quad 1A' % sf(mq11 * g), r'$f=W=0.40\times9.81=%s$ N (upward) \quad 1A\\ $R=P=12$ N \quad 1A' % sf(mq11 * g), '1A+1A'),
     P(2, 3, r'學生把推力增至 20 N，木塊仍然靜止。摩擦力會否改變？試加解釋。', r'The student increases the push to 20 N and the block stays at rest. Does the friction change? Explain.',
       r'不變（仍為 %s N） \quad 1\\ 木塊靜止，豎直方向的摩擦力只需平衡重量；推力增加只令正向反作用力增加 \quad 1' % sf(mq11 * g), r'No (still %s N) \quad 1\\ the block is at rest, so the vertical friction only needs to balance the weight; a larger push only increases the normal reaction \quad 1' % sf(mq11 * g), '1+1')],
    **figs(q11)))


# Q12 中：彈簧秤吊鐵塊，下方磁鐵
def q12(L):
    b = PIC + ceiling(-1.0, 1.0, 3.3)
    b += r'\draw[thick] (0,3.3) -- (0,3.0);'
    b += r'\filldraw[fill=white,draw=black,thick] (-0.22,2.1) rectangle (0.22,3.0);'
    b += r'\draw[thick] (0,2.1) -- (0,1.55);'
    b += box(-0.35, 1.05, 0.35, 1.55, '')
    b += r'\node[right] at (0.3,2.55) {%s}; \node[right] at (0.4,1.3) {%s};' % ({'zh': '彈簧秤', 'en': 'spring balance'}[L], {'zh': '鐵塊', 'en': 'iron block'}[L])
    b += r'\filldraw[fill=white,draw=black,thick] (-0.5,0.0) rectangle (0,0.35); \filldraw[fill=gray!35,draw=black,thick] (0,0.0) rectangle (0.5,0.35);'
    b += r'\node at (-0.25,0.175) {S}; \node at (0.25,0.175) {N}; \node[right] at (0.55,0.175) {%s};' % {'zh': '磁鐵', 'en': 'magnet'}[L]
    b += ground(-1.2, 1.8, 0)
    return b + END


mq12, Rd12 = 0.50, 7.4
Fm12 = Rd12 - mq12 * g
Q.append(sq(T, 2,
    r'一個質量為 0.50 kg 的鐵塊掛在彈簧秤下。把一塊磁鐵放在鐵塊正下方的桌面上後，鐵塊仍然靜止，彈簧秤的讀數為 7.4 N，如下圖所示。' + G,
    r'An iron block of mass 0.50 kg hangs from a spring balance. A magnet is then placed on the bench directly below the block. The block stays at rest and the reading of the balance is 7.4 N, as shown below. ' + GE,
    [P(2, 3, DRAW.format('鐵塊'), DRAWE.format('the iron block'),
       r'彈簧秤的拉力 $T$ 向上 \quad 1\\ 重量 $W$ 及磁力 $F$ 都向下 \quad 1', r'pull of the spring balance $T$, upward \quad 1\\ weight $W$ and magnetic force $F$, both downward \quad 1', '1+1'),
     P(2, 2, r'求磁鐵對鐵塊的磁力。', r'Find the magnetic force of the magnet on the block.',
       r'$F=T-W=7.4-0.50\times9.81$ \quad 1M\\ $=%s$ N \quad 1A' % sf(Fm12), r'$F=T-W=7.4-0.50\times9.81$ \quad 1M\\ $=%s$ N \quad 1A' % sf(Fm12), '1M+1A'),
     P(1, 2, r'把磁鐵移開後，彈簧秤的讀數是多少？', r'What is the reading of the balance after the magnet is removed?',
       r'$T=W=%s$ N \quad 1A' % sf(mq12 * g), r'$T=W=%s$ N \quad 1A' % sf(mq12 * g), '1A')],
    **figs(q12)))


# Q13 中：貨車上的貨箱
def q13(L):
    b = PIC + ground(-2.6, 2.6, 0)
    b += r'\filldraw[fill=gray!10,draw=black,thick] (-2.2,0.45) rectangle (0.9,0.65);'
    b += r'\filldraw[fill=gray!25,draw=black,thick] (0.9,0.45) rectangle (2.0,1.6);'
    b += r'\filldraw[fill=white,draw=black,thick] (-1.6,0.22) circle (0.22) (1.4,0.22) circle (0.22);'
    b += box(-1.4, 0.65, -0.4, 1.35, {'zh': '貨箱', 'en': 'crate'}[L])
    b += motion(0.5, 2.0, L, 1.0)
    return b + END


Q.append(sq(T, 2,
    r'一個貨箱放在貨車粗糙的水平載貨台上，貨車在平直的水平路面上向前（向右）行駛，貨箱沒有相對載貨台滑動，如下圖所示。',
    r'A crate is placed on the rough horizontal deck of a lorry. The lorry travels forward (to the right) along a straight level road, and the crate does not slide on the deck, as shown below.',
    [P(2, 3, r'貨車以勻速行駛。畫出貨箱的隔離體圖，並標示各力的名稱。', r'The lorry travels at a constant velocity. Draw the free-body diagram of the crate, labelling each force.',
       r'只有重量 $W$ 向下及正向反作用力 $R$ 向上 \quad 1\\ 沒有摩擦力 \quad 1', r'only weight $W$ down and normal reaction $R$ up \quad 1\\ no friction \quad 1', '1+1'),
     P(2, 3, r'貨車向前加速。畫出貨箱的隔離體圖，並標示各力的名稱。', r'The lorry accelerates forward. Draw the free-body diagram of the crate, labelling each force.',
       r'$W$ 向下、$R$ 向上 \quad 1\\ 載貨台對貨箱的摩擦力 $f$ 向前（向右） \quad 1', r'$W$ down, $R$ up \quad 1\\ friction $f$ of the deck on the crate, forward (to the right) \quad 1', '1+1'),
     P(1, 2, r'解釋為何在 (b) 中摩擦力向前，而不是向後。', r'Explain why the friction in (b) is forward rather than backward.',
       r'貨箱與貨車一起向前加速，需要向前的合力，而摩擦力是貨箱所受唯一的水平力 \quad 1', r'The crate accelerates forward with the lorry, which needs a forward net force, and friction is the only horizontal force on the crate \quad 1', '1')],
    **figs(q13)))


# Q14 中：串連吊盆
def q14(L):
    b = PIC + ceiling(-1.0, 1.0, 3.4)
    b += r'\draw[thick] (0,3.4) -- (0,2.6); \draw[thick] (0,2.1) -- (0,1.3);'
    b += r'\filldraw[fill=gray!15,draw=black,thick] (-0.45,2.6) -- (-0.3,2.1) -- (0.3,2.1) -- (0.45,2.6) -- cycle; \node at (0,2.35) {X};'
    b += r'\filldraw[fill=gray!15,draw=black,thick] (-0.4,1.3) -- (-0.27,0.85) -- (0.27,0.85) -- (0.4,1.3) -- cycle; \node at (0,1.07) {Y};'
    b += r'\node[right] at (0.05,3.0) {%s}; \node[right] at (0.05,1.7) {%s};' % ({'zh': '繩 1', 'en': 'string 1'}[L], {'zh': '繩 2', 'en': 'string 2'}[L])
    return b + END


mX, mY = 1.4, 0.90
Q.append(sq(T, 2,
    r'兩個吊盆 X（質量 1.4 kg）和 Y（質量 0.90 kg）以兩條輕繩串連掛在天花板下：X 以繩 1 掛在天花板，Y 以繩 2 掛在 X 下面，全部靜止，如下圖所示。' + G,
    r'Two hanging flower pots X (mass 1.4 kg) and Y (mass 0.90 kg) hang in series from the ceiling: X hangs from the ceiling by string 1, and Y hangs below X by string 2. Everything is at rest, as shown below. ' + GE,
    [P(2, 3, DRAW.format(' Y '), DRAWE.format('Y'),
       r'Y 的重量 $W_Y$ 向下 \quad 1\\ 繩 2 的張力 $T_2$ 向上 \quad 1', r'weight of Y, $W_Y$, downward \quad 1\\ tension $T_2$ of string 2, upward \quad 1', '1+1'),
     P(2, 3, DRAW.format(' X '), DRAWE.format('X'),
       r'繩 1 的張力 $T_1$ 向上、X 的重量 $W_X$ 向下 \quad 1\\ 繩 2 的張力 $T_2$ 向下 \quad 1', r'tension $T_1$ of string 1 up, weight $W_X$ of X down \quad 1\\ tension $T_2$ of string 2, downward \quad 1', '1+1'),
     P(3, 3, r'求繩 1 和繩 2 的張力。', r'Find the tensions in string 1 and string 2.',
       r'$T_2=W_Y=0.90\times9.81=%s$ N \quad 1A\\ $T_1=W_X+T_2$ \quad 1M\\ $=1.4\times9.81+%s=%s$ N \quad 1A' % (sf(mY * g), sf(mY * g), sf((mX + mY) * g)),
       r'$T_2=W_Y=0.90\times9.81=%s$ N \quad 1A\\ $T_1=W_X+T_2$ \quad 1M\\ $=1.4\times9.81+%s=%s$ N \quad 1A' % (sf(mY * g), sf(mY * g), sf((mX + mY) * g)), '1A+1M+1A')],
    **figs(q14)))


# Q15 難：人站在磅上提着袋
def q15(L):
    b = PIC + ground(-1.8, 1.8, 0)
    b += r'\filldraw[fill=gray!20,draw=black,thick] (-0.7,0) rectangle (0.7,0.18);'
    b += stick(0, 0.18, 1.8, arms=(0.55, -0.55))
    b += r'\draw[thick] (0.55,0.98) -- (0.55,0.75);'
    b += box(0.3, 0.35, 0.8, 0.75, '')
    b += r'\node[right] at (0.85,0.55) {%s}; \node[left] at (-0.75,0.35) {%s};' % ({'zh': '袋', 'en': 'bag'}[L], {'zh': '磅', 'en': 'scale'}[L])
    return b + END


mman, mbag = 55.0, 6.0
Q.append(sq(T, 3,
    r'一名質量為 55 kg 的男子靜止站在水平地面上的磅上，手提着一個質量為 6.0 kg 的袋子（袋子沒有接觸地面），如下圖所示。磅的讀數顯示它所受的壓力（以 N 計）。' + G,
    r'A man of mass 55 kg stands still on a scale on a horizontal floor, holding a bag of mass 6.0 kg (the bag does not touch the floor), as shown below. The scale shows the force pressing on it (in N). ' + GE,
    [P(2, 3, DRAW.format('袋子'), DRAWE.format('the bag'),
       r'袋子的重量 $w$ 向下 \quad 1\\ 手（手柄）對袋子的拉力 $T$ 向上 \quad 1', r'weight of the bag $w$, downward \quad 1\\ pull $T$ of the hand (handle) on the bag, upward \quad 1', '1+1'),
     P(2, 3, DRAW.format('男子'), DRAWE.format('the man'),
       r'男子的重量 $W$ 向下、袋子對手的拉力 $T$ 向下 \quad 1\\ 磅對男子的正向反作用力 $R$ 向上 \quad 1', r'his weight $W$ down; pull $T$ of the bag on his hand, down \quad 1\\ normal reaction $R$ of the scale on him, up \quad 1', '1+1'),
     P(2, 2, r'求磅的讀數。', r'Find the reading of the scale.',
       r'$R=W+T=55\times9.81+6.0\times9.81$ \quad 1M\\ $=%s$ N \quad 1A' % sf((mman + mbag) * g), r'$R=W+T=55\times9.81+6.0\times9.81$ \quad 1M\\ $=%s$ N \quad 1A' % sf((mman + mbag) * g), '1M+1A'),
     P(1, 2, r'男子把袋子放在磅旁邊的地上，然後放手。磅的讀數變為多少？', r'The man puts the bag on the floor beside the scale and lets go of it. What does the scale read now?',
       r'$R=W=55\times9.81=%s$ N \quad 1A' % sf(mman * g), r'$R=W=55\times9.81=%s$ N \quad 1A' % sf(mman * g), '1A')],
    **figs(q15)))


# Q16 易：彈簧上的木塊
def q16(L):
    b = PIC + ground(-1.4, 1.4, 0)
    zz = ' -- '.join('(%.2f,%.2f)' % ((0.22 if i % 2 else -0.22) if 0 < i < 8 else 0, i * 0.1) for i in range(9))
    b += r'\draw[thick] %s;' % zz
    b += box(-0.5, 0.8, 0.5, 1.3, '')
    b += r'\node[right] at (0.55,1.05) {%s}; \node[right] at (0.3,0.4) {%s};' % ({'zh': '木塊', 'en': 'block'}[L], {'zh': '彈簧', 'en': 'spring'}[L])
    return b + END


mq16 = 0.80
Q.append(sq(T, 1,
    r'一個質量為 0.80 kg 的木塊放在一條直立在地面上的彈簧頂上，彈簧被壓短，木塊保持靜止，如下圖所示。' + G,
    r'A block of mass 0.80 kg is placed on top of a spring standing upright on the floor. The spring is compressed and the block stays at rest, as shown below. ' + GE,
    [P(2, 3, DRAW.format('木塊'), DRAWE.format('the block'),
       r'重量 $W$ 向下 \quad 1\\ 彈簧對木塊的推力 $F$ 向上 \quad 1', r'weight $W$, downward \quad 1\\ push $F$ of the spring on the block, upward \quad 1', '1+1'),
     P(2, 2, r'求彈簧對木塊的推力。', r'Find the push of the spring on the block.',
       r'$F=W$ \quad 1M\\ $=0.80\times9.81=%s$ N \quad 1A' % sf(mq16 * g), r'$F=W$ \quad 1M\\ $=0.80\times9.81=%s$ N \quad 1A' % sf(mq16 * g), '1M+1A')],
    **figs(q16)))


# Q17 易：改正同學畫錯的隔離體圖
def q17(L):
    t = {'zh': ('推力', '摩擦力', '重量', '箱子對地面的壓力'), 'en': ('push', 'friction', 'weight', 'push of box on floor')}[L]
    b = PIC + fbd([('l', 1.0, t[0], 0.2), ('l', 0.8, t[1], -0.2), ('d', 0.9, t[2], -0.45, 'below left'), ('d', 0.9, t[3], 0.45, 'below right')], w=1.4, h=0.8)
    b += r'\node at (0,0) {%s};' % {'zh': '箱子', 'en': 'box'}[L]
    return b + END


Q.append(sq(T, 1,
    r'一名學生用水平力向左推一個箱子，箱子在粗糙的水平地面上向左移動。一名同學畫了下圖作為箱子的隔離體圖。',
    r'A student pushes a box to the left with a horizontal force, and the box moves to the left on a rough horizontal floor. A classmate drew the diagram below as the free-body diagram of the box.',
    [P(3, 4, r'指出圖中三個錯處。', r'Point out three mistakes in the diagram.',
       r'摩擦力方向錯，應向右（與運動方向相反） \quad 1\\「箱子對地面的壓力」作用於地面，不應畫出 \quad 1\\ 漏了地面對箱子向上的正向反作用力 \quad 1',
       r'friction is in the wrong direction; it should be to the right (opposite to the motion) \quad 1\\ "push of box on floor" acts on the floor and should not be drawn \quad 1\\ the upward normal reaction of the floor on the box is missing \quad 1', '1+1+1'),
     P(1, 2, r'正確的隔離體圖共有多少個力？', r'How many forces are there in the correct free-body diagram?',
       r'4 個（重量、正向反作用力、推力、摩擦力） \quad 1', r'4 (weight, normal reaction, push, friction) \quad 1', '1')],
    **figs(q17)))

# Q18 難：侍應托盤上的杯
mcup = 0.25
Q.append(sq(T, 3,
    r'一名侍應托着一個水平的托盤向前行走，托盤上放着一隻質量為 0.25 kg 的杯，杯沒有在托盤上滑動。' + G,
    r'A waiter walks forward carrying a horizontal tray with a cup of mass 0.25 kg on it. The cup does not slide on the tray. ' + GE,
    [P(2, 3, r'侍應以勻速行走。畫出杯的隔離體圖，並求托盤對杯的正向反作用力。', r'The waiter walks at a constant velocity. Draw the free-body diagram of the cup and find the normal reaction of the tray on the cup.',
       r'只有 $W$ 向下及 $R$ 向上（沒有摩擦力） \quad 1\\ $R=0.25\times9.81=%s$ N \quad 1A' % sf(mcup * g), r'only $W$ down and $R$ up (no friction) \quad 1\\ $R=0.25\times9.81=%s$ N \quad 1A' % sf(mcup * g), '1+1A'),
     P(2, 3, r'侍應突然減速。畫出此時杯的隔離體圖，並解釋摩擦力的方向。', r'The waiter suddenly slows down. Draw the free-body diagram of the cup at this moment and explain the direction of the friction.',
       r'$W$ 向下、$R$ 向上、摩擦力 $f$ 向後 \quad 1\\ 杯隨托盤減速，加速度向後，需要向後的合力，只有摩擦力能提供 \quad 1', r'$W$ down, $R$ up, friction $f$ backward \quad 1\\ the cup slows down with the tray, so its acceleration is backward; only friction can give the backward net force \quad 1', '1+1'),
     P(2, 3, r'若侍應減速得太急，杯會向前滑。試用摩擦力的概念解釋。', r'If the waiter slows down too sharply, the cup slides forward. Explain in terms of friction.',
       r'托盤能對杯施加的摩擦力有一個最大值 \quad 1\\ 減速太急時，所需的向後力超過最大摩擦力，杯不能跟托盤一起減速，由於慣性繼續向前而相對托盤向前滑 \quad 1',
       r'The friction the tray can exert on the cup has a maximum value \quad 1\\ when slowing too sharply, the backward force needed exceeds this maximum, so the cup cannot slow down with the tray; because of inertia it keeps moving and slides forward relative to the tray \quad 1', '1+1')]))

# Q19 難：直升機吊貨物（有空氣阻力）
mL19, D19 = 400.0, 600.0
Q.append(sq(T, 3,
    r'一架直升機以一條豎直的纜索吊着一件質量為 400 kg 的貨物。貨物在豎直方向運動時，所受的空氣阻力為 600 N。纜索的質量可略去不計。' + G,
    r'A helicopter carries a load of mass 400 kg on a vertical cable. When the load moves vertically, the air resistance on it is 600 N. The mass of the cable is negligible. ' + GE,
    [P(2, 3, r'貨物以勻速豎直上升。畫出貨物的隔離體圖，並標示各力的名稱。', r'The load rises vertically at a constant velocity. Draw the free-body diagram of the load, labelling each force.',
       r'纜索的張力 $T$ 向上 \quad 1\\ 重量 $W$ 及空氣阻力 $D$ 都向下 \quad 1', r'tension $T$ of the cable, upward \quad 1\\ weight $W$ and air resistance $D$, both downward \quad 1', '1+1'),
     P(2, 2, r'求貨物以勻速上升時纜索的張力。', r'Find the tension in the cable when the load rises at constant velocity.',
       r'$T=W+D=400\times9.81+600$ \quad 1M\\ $=%s$ N \quad 1A' % sci(mL19 * g + D19), r'$T=W+D=400\times9.81+600$ \quad 1M\\ $=%s$ N \quad 1A' % sci(mL19 * g + D19), '1M+1A'),
     P(2, 3, r'其後貨物以勻速豎直下降，空氣阻力的大小仍為 600 N。求此時纜索的張力，並解釋為何與 (b) 的答案不同。', r'Later the load moves vertically downwards at constant velocity, with air resistance still 600 N. Find the tension now, and explain why it differs from the answer to (b).',
       r'$T=W-D=%s$ N \quad 1A\\ 空氣阻力與運動方向相反，下降時向上，幫忙支撐貨物 \quad 1' % sci(mL19 * g - D19), r'$T=W-D=%s$ N \quad 1A\\ air resistance opposes the motion; when descending it acts upward and helps support the load \quad 1' % sci(mL19 * g - D19), '1A+1')]))

# Q20 難：彈簧秤吊物體，下放到電子磅上（表）
mq20 = 1.20
Wq20 = mq20 * g
sb = [11.8, 9.0, 6.0, 3.0, 0.0]
tb20_zh = table([('彈簧秤讀數 / N', ['%.1f' % x for x in sb[:4]] + ['0']), ('電子磅讀數 / N', ['0', 'X', '5.8', 'Y', 'Z'])], cw=1.25, hw=3.1)
tb20_en = table([('balance reading / N', ['%.1f' % x for x in sb[:4]] + ['0']), ('scale reading / N', ['0', 'X', '5.8', 'Y', 'Z'])], cw=1.25, hw=3.4)
Q.append(sq(T, 3,
    r'一個質量為 1.20 kg 的物體掛在彈簧秤下。學生把彈簧秤慢慢下放，使物體坐在一個放在桌上的電子磅上，物體每次都靜止。下表記錄了彈簧秤和電子磅（量度它所受的壓力，以 N 計）的讀數。' + G,
    r'An object of mass 1.20 kg hangs from a spring balance. A student lowers the balance slowly so that the object rests on an electronic scale on the bench; each time the object is at rest. The table records the readings of the spring balance and of the scale (which shows the force pressing on it, in N). ' + GE,
    [P(2, 3, r'物體部分由電子磅支撐時，畫出物體的隔離體圖，並標示各力的名稱。', r'Draw the free-body diagram of the object when it is partly supported by the scale, labelling each force.',
       r'重量 $W$ 向下 \quad 1\\ 彈簧秤的拉力 $T$ 向上、電子磅的正向反作用力 $R$ 向上 \quad 1', r'weight $W$, downward \quad 1\\ pull $T$ of the balance, up; normal reaction $R$ of the scale, up \quad 1', '1+1'),
     P(1, 2, r'由 (a) 寫出 $T$、$R$ 和 $W$ 的關係。', r'From (a), write down the relationship among $T$, $R$ and $W$.',
       r'$T+R=W$ \quad 1', r'$T+R=W$ \quad 1', '1'),
     P(3, 3, r'求表中 X、Y 和 Z 的值。', r'Find the values of X, Y and Z in the table.',
       r'$W=1.20\times9.81=%s$ N \quad 1M\\ X $=%s-9.0=%s$；Y $=%s-3.0=%s$ \quad 1A\\ Z $=%s$ \quad 1A' % (sf(Wq20), sf(Wq20), sf(Wq20 - 9.0, 2), sf(Wq20), sf(Wq20 - 3.0, 2), sf(Wq20)),
       r'$W=1.20\times9.81=%s$ N \quad 1M\\ X $=%s-9.0=%s$; Y $=%s-3.0=%s$ \quad 1A\\ Z $=%s$ \quad 1A' % (sf(Wq20), sf(Wq20), sf(Wq20 - 9.0, 2), sf(Wq20), sf(Wq20 - 3.0, 2), sf(Wq20)), '1M+1A+1A')],
    fig_zh=tb20_zh, fig_en=tb20_en))


# =====================================================================
# fbd — S (13)
# =====================================================================
T = 'fbd'

m1 = 2.5
Q.append(s(T, 1, 2, 3, r'一盞質量為 2.5 kg 的燈以一條豎直的鏈掛在天花板下，保持靜止。寫出作用於燈的力，並求鏈的張力。' + G,
    r'A lamp of mass 2.5 kg hangs at rest from the ceiling by a vertical chain. State the forces on the lamp and find the tension in the chain. ' + GE,
    r'重量（向下）及張力（向上），$T=W$ \quad 1M\\ $T=2.5\times9.81=%s$ N \quad 1A' % sf(m1 * g),
    r'weight (down) and tension (up), $T=W$ \quad 1M\\ $T=2.5\times9.81=%s$ N \quad 1A' % sf(m1 * g)))

m2, P2 = 0.40, 1.5
Q.append(s(T, 2, 2, 3, r'一個質量為 0.40 kg 的相框以一條豎直的繩掛着。一名學生用手指在相框底部施加 1.5 N 豎直向上的力，相框保持靜止。求繩的張力。' + G,
    r'A picture frame of mass 0.40 kg hangs from a vertical string. A student pushes up on the bottom of the frame with a finger with a vertical force of 1.5 N, and the frame stays at rest. Find the tension in the string. ' + GE,
    r'$T+1.5=W$ \quad 1M\\ $T=0.40\times9.81-1.5=%s$ N \quad 1A' % sf(m2 * g - P2),
    r'$T+1.5=W$ \quad 1M\\ $T=0.40\times9.81-1.5=%s$ N \quad 1A' % sf(m2 * g - P2)))

mA3, mB3 = 2.0, 3.5
Q.append(s(T, 1, 2, 3, r'木塊 A（質量 2.0 kg）疊在木塊 B（質量 3.5 kg）上，B 放在水平桌面上，兩者靜止。求 B 對 A 的正向反作用力。' + G,
    r'Block A (mass 2.0 kg) is placed on block B (mass 3.5 kg), which rests on a horizontal table. Both are at rest. Find the normal reaction of B on A. ' + GE,
    r'A 只受重量和 B 的正向反作用力，$R=W_A$ \quad 1M\\ $=2.0\times9.81=%s$ N \quad 1A' % sf(mA3 * g),
    r'A has only its weight and the normal reaction of B, so $R=W_A$ \quad 1M\\ $=2.0\times9.81=%s$ N \quad 1A' % sf(mA3 * g)))

Q.append(s(T, 1, 2, 3, r'一輛汽車在水平路面上以勻速行駛。路面對汽車向前的推動力為 2400 N，路面對車輪的滾動阻力（向後）為 1500 N，其餘的阻力只有空氣阻力。求空氣阻力。',
    r'A car travels at a constant velocity on a level road. The forward driving force from the road is 2400 N, the rolling resistance on the wheels (backward) is 1500 N, and the only other resistive force is air resistance. Find the air resistance.',
    r'勻速，合力為零：$2400=1500+D$ \quad 1M\\ $D=900$ N \quad 1A',
    r'Constant velocity, zero net force: $2400=1500+D$ \quad 1M\\ $D=900$ N \quad 1A'))

md5, D5 = 1.2, 2.0
Q.append(s(T, 2, 2, 3, r'一部質量為 1.2 kg 的無人機以勻速豎直上升，所受的空氣阻力為 2.0 N。求螺旋槳對無人機的升力。' + G,
    r'A drone of mass 1.2 kg rises vertically at a constant velocity, and the air resistance on it is 2.0 N. Find the lift of the propellers on the drone. ' + GE,
    r'空氣阻力向下：$L=W+D$ \quad 1M\\ $=1.2\times9.81+2.0=%s$ N \quad 1A' % sf(md5 * g + D5),
    r'Air resistance acts downwards: $L=W+D$ \quad 1M\\ $=1.2\times9.81+2.0=%s$ N \quad 1A' % sf(md5 * g + D5)))

md6b, mp6b = 2.4, 0.75
Q.append(s(T, 3, 3, 4, r'一部質量為 2.4 kg 的無人機以一條豎直的輕繩吊着一個質量為 0.75 kg 的包裹，在空中靜止懸停（空氣阻力不計）。求 (i) 繩的張力；(ii) 螺旋槳對無人機的升力。' + G,
    r'A drone of mass 2.4 kg hovers at rest carrying a parcel of mass 0.75 kg on a vertical light string (neglect air resistance). Find (i) the tension in the string; (ii) the lift of the propellers on the drone. ' + GE,
    r'(i) $T=W_p=0.75\times9.81=%s$ N \quad 1A\\ (ii) 無人機：$L=W_d+T$ \quad 1M\\ $=2.4\times9.81+%s=%s$ N \quad 1A' % (sf(mp6b * g), sf(mp6b * g), sf((md6b + mp6b) * g)),
    r'(i) $T=W_p=0.75\times9.81=%s$ N \quad 1A\\ (ii) Drone: $L=W_d+T$ \quad 1M\\ $=2.4\times9.81+%s=%s$ N \quad 1A' % (sf(mp6b * g), sf(mp6b * g), sf((md6b + mp6b) * g))))

m7, P7 = 0.35, 12.0
Q.append(s(T, 2, 2, 3, r'一名學生用 12 N 的水平力把一本質量為 0.35 kg 的筆記簿壓在粗糙的豎直牆上，筆記簿保持靜止。求牆對筆記簿的摩擦力的大小和方向。' + G,
    r'A student presses a notebook of mass 0.35 kg against a rough vertical wall with a horizontal force of 12 N. The notebook stays at rest. Find the size and direction of the friction of the wall on the notebook. ' + GE,
    r'豎直方向只有重量和摩擦力：$f=W$ \quad 1M\\ $=0.35\times9.81=%s$ N，向上 \quad 1A' % sf(m7 * g),
    r'Vertically only the weight and friction act: $f=W$ \quad 1M\\ $=0.35\times9.81=%s$ N, upwards \quad 1A' % sf(m7 * g)))

m8 = 78.0
Q.append(s(T, 1, 2, 3, r'一名跳傘員連裝備的總質量為 78 kg，正以終端速度豎直下降。求他所受的空氣阻力。' + G,
    r'A skydiver, with equipment, has a total mass of 78 kg and is falling vertically at terminal velocity. Find the air resistance on him. ' + GE,
    r'終端速度時合力為零：$D=W$ \quad 1M\\ $=78\times9.81=%s$ N \quad 1A' % sf(m8 * g),
    r'At terminal velocity the net force is zero: $D=W$ \quad 1M\\ $=78\times9.81=%s$ N \quad 1A' % sf(m8 * g)))

mP9, mQ9, T9 = 4.0, 6.0, 25.0
Q.append(s(T, 3, 3, 4, r'木塊 P（質量 4.0 kg）疊在木塊 Q（質量 6.0 kg）上，Q 放在水平地面上。一條繫在 P 頂部的繩以 25 N 的力豎直向上拉 P，兩個木塊都保持靜止。求地面對 Q 的正向反作用力。' + G,
    r'Block P (mass 4.0 kg) is placed on block Q (mass 6.0 kg), which rests on a horizontal floor. A rope tied to the top of P pulls it vertically upwards with a force of 25 N, and both blocks stay at rest. Find the normal reaction of the floor on Q. ' + GE,
    r'P：$R_{QP}=W_P-25=%s$ N \quad 1M\\ Q：$R=W_Q+R_{QP}=6.0\times9.81+%s$ \quad 1M\\ $=%s$ N \quad 1A' % (sf(mP9 * g - T9), sf(mP9 * g - T9), sf((mP9 + mQ9) * g - T9)),
    r'P: $R_{QP}=W_P-25=%s$ N \quad 1M\\ Q: $R=W_Q+R_{QP}=6.0\times9.81+%s$ \quad 1M\\ $=%s$ N \quad 1A' % (sf(mP9 * g - T9), sf(mP9 * g - T9), sf((mP9 + mQ9) * g - T9))))

m10, T10 = 30.0, 45.0
Q.append(s(T, 1, 2, 3, r'一架質量為 30 kg 的雪橇由一條水平的繩以 45 N 的力拉着，在水平雪地上以勻速前進。求雪橇所受的摩擦力和雪地對雪橇的正向反作用力。' + G,
    r'A sledge of mass 30 kg is pulled by a horizontal rope with a force of 45 N and moves at a constant velocity on level snow. Find the friction on the sledge and the normal reaction of the snow on it. ' + GE,
    r'$f=T=45$ N \quad 1A\\ $R=W=30\times9.81=%s$ N \quad 1A' % sf(m10 * g),
    r'$f=T=45$ N \quad 1A\\ $R=W=30\times9.81=%s$ N \quad 1A' % sf(m10 * g)))

m11, R11 = 2.0, 8.0
Q.append(s(T, 2, 2, 3, r'一個質量為 2.0 kg 的物體掛在彈簧秤下，物體的底部同時坐在一個電子磅上，物體保持靜止，電子磅的讀數為 8.0 N。求彈簧秤的讀數。' + G,
    r'An object of mass 2.0 kg hangs from a spring balance while its bottom also rests on an electronic scale. The object stays at rest and the scale reads 8.0 N. Find the reading of the spring balance. ' + GE,
    r'$T+R=W$ \quad 1M\\ $T=2.0\times9.81-8.0=%s$ N \quad 1A' % sf(m11 * g - R11),
    r'$T+R=W$ \quad 1M\\ $T=2.0\times9.81-8.0=%s$ N \quad 1A' % sf(m11 * g - R11)))

m12, R12 = 65.0, 250.0
Q.append(s(T, 2, 2, 3, r'一名質量為 65 kg 的攀山者靜止地抓着一條豎直的繩，同時一隻腳踏在岩壁上的一塊水平小石台上，石台對他的腳施加 250 N 向上的力。求繩對攀山者的拉力。' + G,
    r'A climber of mass 65 kg holds a vertical rope and stays at rest, with one foot on a small horizontal ledge that pushes up on his foot with a force of 250 N. Find the pull of the rope on the climber. ' + GE,
    r'$T+250=W$ \quad 1M\\ $T=65\times9.81-250=%s$ N \quad 1A' % sf(m12 * g - R12),
    r'$T+250=W$ \quad 1M\\ $T=65\times9.81-250=%s$ N \quad 1A' % sf(m12 * g - R12)))

m13, m13b, F13 = 0.50, 0.20, 1.2
Q.append(s(T, 3, 3, 4, r'一個質量為 0.50 kg 的鐵塊放在水平桌面上，一個質量為 0.20 kg 的砝碼放在鐵塊上。一名學生把一塊磁鐵拿在鐵塊上方（沒有接觸），磁鐵以 1.2 N 的力把鐵塊豎直向上吸，鐵塊和砝碼保持靜止。求桌面對鐵塊的正向反作用力。' + G,
    r'An iron block of mass 0.50 kg rests on a horizontal table, with a 0.20 kg mass placed on top of it. A student holds a magnet above the block (without touching it); the magnet attracts the block vertically upwards with a force of 1.2 N, and the block and the mass stay at rest. Find the normal reaction of the table on the iron block. ' + GE,
    r'砝碼對鐵塊的壓力 $=0.20\times9.81=%s$ N \quad 1M\\ 鐵塊：$R+1.2=W+%s$ \quad 1M\\ $R=0.50\times9.81+%s-1.2=%s$ N \quad 1A' % (sf(m13b * g), sf(m13b * g), sf(m13b * g), sf((m13 + m13b) * g - F13)),
    r'push of the mass on the block $=0.20\times9.81=%s$ N \quad 1M\\ Block: $R+1.2=W+%s$ \quad 1M\\ $R=0.50\times9.81+%s-1.2=%s$ N \quad 1A' % (sf(m13b * g), sf(m13b * g), sf(m13b * g), sf((m13 + m13b) * g - F13))))


# ======================================================================
def _selfcheck():
    from collections import Counter
    assert len(Q) == 100, len(Q)
    cnt = Counter((q['topic'], q['kind']) for q in Q)
    assert cnt == Counter({('forces', 'MC'): 17, ('forces', 'SQ'): 10, ('forces', 'S'): 7,
                           ('fbd', 'MC'): 33, ('fbd', 'SQ'): 20, ('fbd', 'S'): 13}), cnt
    for i, q in enumerate(Q):
        assert q['diff'] in (1, 2, 3)
        assert q['topic'] in TOPICS
        if q['kind'] == 'MC':
            for L in ('zh', 'en'):
                o = q.get('opts_' + L) or q['opts']
                assert len(o) == 4 and len(set(o)) == 4, (i, o)
        elif q['kind'] == 'SQ':
            assert 2 <= len(q['parts']) <= 4, i
            assert 2 <= sum(p['marks'] for p in q['parts']) <= 8, i
        else:
            assert 2 <= q['marks'] <= 3, i
    for opts, cor, let in CHECK:
        assert opts['ABCD'.index(let)] == cor, (opts, cor, let)
    # 重算幾個關鍵數值
    assert sf(3.6 * g) == '35.3' and sf(0.80 * g + 5.0) == '12.8' and sf(2 * 0.025 * g) == '0.491'
    assert sf(18.0 / 3.75 * g) == '47.1' and sf(1.50 * 1.63 / g) == '0.249' and nmax == 2
    assert sf(1.20 * g - 9.0, 2) == '2.8' and sf(1.20 * g - 3.0, 2) == '8.8'
    d = Counter(q['diff'] for q in Q)
    a = Counter(q['answer'] for q in Q if q['kind'] == 'MC')
    nf = sum(1 for q in Q if q.get('fig') or q.get('fig_zh'))
    sqf = sum(1 for q in Q if q['kind'] == 'SQ' and (q.get('fig') or q.get('fig_zh')))
    return dict(diff=dict(sorted(d.items())), ans=dict(sorted(a.items())), figs=nf, sq_with_fig=sqf)


if __name__ == '__main__':
    print(_selfcheck())
else:
    _selfcheck()
