# B10 新題（批次 B10-b2）：引力場強度、牛頓萬有引力定律
# focus：以 g = GM/r² 及 g 隨高度變化為主。
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import math
from decimal import Decimal, ROUND_HALF_UP
from figlib import thermometer, bulb  # noqa: F401（本批次沒有用到溫度計或燈泡）

TOPICS = {'field': {'zh': '引力場強度', 'en': 'Gravitational field strength'},
          'law': {'zh': '牛頓萬有引力定律', 'en': "Newton’s law of gravitation"}}

G = 6.67e-11
ME = 5.97e24
RE = 6.37e6
G0 = 9.81
PI = math.pi

GIVZ = r'（已知：$G=6.67\times10^{-11}$ N m$^2$ kg$^{-2}$；地球質量 $=5.97\times10^{24}$ kg；地球半徑 $=6.37\times10^{6}$ m）'
GIVE = r' (Given: $G=6.67\times10^{-11}$ N m$^2$ kg$^{-2}$; mass of the Earth $=5.97\times10^{24}$ kg; radius of the Earth $=6.37\times10^{6}$ m.)'
GZ = r'（$G=6.67\times10^{-11}$ N m$^2$ kg$^{-2}$）'
GE = r' ($G=6.67\times10^{-11}$ N m$^2$ kg$^{-2}$)'
G0Z = r'（地球表面的引力場強度 $=9.81$ N kg$^{-1}$；地球半徑 $=6.37\times10^{6}$ m）'
G0E = r' (Gravitational field strength at the Earth’s surface $=9.81$ N kg$^{-1}$; radius of the Earth $=6.37\times10^{6}$ m.)'
NK = r'N kg$^{-1}$'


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


def sci(x, n=3):
    e = math.floor(math.log10(abs(x)))
    m = sf(x / 10 ** e, n)
    if float(m) >= 10:
        e += 1
        m = sf(x / 10 ** e, n)
    return r'%s\times10^{%d}' % (m, e)


def Em(x, n=3):
    """數學模式內（不含 $）：|x|≥10⁴ 或 <10⁻² 用科學記數。"""
    return sci(x, n) if (abs(x) >= 1e4 or abs(x) < 1e-2) else sf(x, n)


def N(x, n=3):
    """一般文字中的數值（需要時含 $）。"""
    return '$' + sci(x, n) + '$' if (abs(x) >= 1e4 or abs(x) < 1e-2) else sf(x, n)


def t(s, **k):
    """以 <<名>> 代入數值字串。"""
    for a, b in k.items():
        s = s.replace('<<%s>>' % a, str(b))
    assert '<<' not in s, s[:80]
    return s


# ---------------- 題目建構 ----------------
LET = 'ABCD'
CHECK = []


def mc(diff, topic, zh, en, correct, wrongs, letter, wz, we, **kw):
    """correct：選項（str 或 (中,英)）；wrongs：[(選項, 成因中, 成因英), ...]，依次填入其餘位置。"""
    pos = LET.index(letter)
    items = [w for w in wrongs]
    items.insert(pos, (correct, None, None))
    oz = [o[0] if isinstance(o[0], tuple) else o[0] for o in items]
    oz = [o[0][0] if isinstance(o[0], tuple) else o[0] for o in items]
    oe = [o[0][1] if isinstance(o[0], tuple) else o[0] for o in items]
    rz = '；'.join('%s：%s' % (LET[i], it[1]) for i, it in enumerate(items) if it[1])
    re_ = '; '.join('%s: %s' % (LET[i], it[2]) for i, it in enumerate(items) if it[2])
    d = {'kind': 'MC', 'diff': diff, 'topic': topic, 'zh': zh, 'en': en, 'answer': letter,
         'opts_zh': oz, 'opts_en': oe,
         'why_zh': wz + ('。' + rz + '。' if rz else ''),
         'why_en': we + ('. ' + re_ + '.' if re_ else '')}
    d.update(kw)
    CHECK.append((oz, oe, correct, letter))
    return d


def st(k):
    zh = {'1': '只有 (1)', '2': '只有 (2)', '3': '只有 (3)', '12': '只有 (1) 和 (2)', '13': '只有 (1) 和 (3)',
          '23': '只有 (2) 和 (3)', '123': '(1)、(2) 和 (3)'}
    en = {'1': '(1) only', '2': '(2) only', '3': '(3) only', '12': '(1) and (2) only', '13': '(1) and (3) only',
          '23': '(2) and (3) only', '123': '(1), (2) and (3)'}
    return (zh[k], en[k])


def W(o):
    """判斷題錯誤選項（不寫成因）。"""
    return (o, None, None)


def u(x, unit, n=3, unit_en=None):
    """數值選項 (中, 英)。"""
    ue = unit if unit_en is None else unit_en
    return (N(x, n) + (' ' + unit if unit else ''), N(x, n) + (' ' + ue if ue else ''))


def SQ(diff, topic, zh, en, parts, **kw):
    d = {'kind': 'SQ', 'diff': diff, 'topic': topic, 'zh': zh, 'en': en, 'parts': parts}
    d.update(kw)
    return d


def P(marks, lines, zh, en, mz, me, mark, **kw):
    d = {'marks': marks, 'lines': lines, 'zh': zh, 'en': en, 'ms_zh': mz, 'ms_en': me, 'mark': mark}
    d.update(kw)
    return d


def S(diff, topic, marks, lines, zh, en, az, ae, **kw):
    d = {'kind': 'S', 'diff': diff, 'topic': topic, 'marks': marks, 'lines': lines,
         'zh': zh, 'en': en, 'ans_zh': az, 'ans_en': ae}
    d.update(kw)
    return d


def figs(fn, *a, cap=None, **k):
    d = {'fig_zh': fn('zh', *a, **k), 'fig_en': fn('en', *a, **k)}
    if cap:
        d.update({'cap_zh': '圖 %s' % cap, 'cap_en': 'Figure %s' % cap})
    return d


# ---------------- 圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round,line join=round]'
END = r'\end{tikzpicture}'
DA = r'{Stealth[length=1.8mm]}-{Stealth[length=1.8mm]}'
AR = r'-{Stealth[length=2.4mm]}'
NTS = {'zh': '（不按比例）', 'en': '(not to scale)'}
LAB = {'zh': {'earth': '地球', 'moon': '月球'}, 'en': {'earth': 'Earth', 'moon': 'Moon'}}


def dimh(x1, x2, y, lab, pos='below', guide=None):
    s = r'\draw[%s] (%.3f,%.3f) -- (%.3f,%.3f) node[midway,%s,inner sep=2pt] {%s};' % (DA, x1, y, x2, y, pos, lab)
    if guide is not None:
        s += r'\draw[gray,thin] (%.3f,%.3f) -- (%.3f,%.3f) (%.3f,%.3f) -- (%.3f,%.3f);' % (x1, guide, x1, y - 0.1 if y < guide else y + 0.1, x2, guide, x2, y - 0.1 if y < guide else y + 0.1)
    return s


def dimv(x, y1, y2, lab, pos='right'):
    return r'\draw[%s] (%.3f,%.3f) -- (%.3f,%.3f) node[midway,%s,inner sep=2pt] {%s};' % (DA, x, y1, x, y2, pos, lab)


def fig_spheres(L, r1, r2, gap, m1, m2, R1lab, R2lab, gaplab, A='A', B='B'):
    """兩個均勻球（側視）。r1、r2、gap 以 cm 畫。"""
    x2 = r1 + gap + r2
    b = PIC
    b += r'\draw[thick,fill=gray!20] (0,0) circle (%.3f); \draw[thick,fill=gray!20] (%.3f,0) circle (%.3f);' % (r1, x2, r2)
    b += r'\fill (0,0) circle (1.2pt) (%.3f,0) circle (1.2pt);' % x2
    b += r'\draw (0,0) -- (%.3f,0) node[midway,above,inner sep=3pt] {%s};' % (-r1, R1lab)
    b += r'\draw (%.3f,0) -- (%.3f,0); \draw[gray] (%.3f,0) -- (%.3f,%.3f);' % (x2, x2 + r2, x2 + r2, x2 + r2 + 0.35, r2 * 0.6)
    b += r'\node[right,inner sep=1pt] at (%.3f,%.3f) {%s};' % (x2 + r2 + 0.35, r2 * 0.6, R2lab)
    b += r'\node[below,inner sep=3pt] at (0,%.3f) {%s};' % (-0.05, A)
    b += r'\node[below,inner sep=2pt] at (%.3f,%.3f) {%s};' % (x2, -r2 - 0.02, B)
    yb = -max(r1, r2) - 0.45
    b += dimh(r1, r1 + gap, yb, gaplab, guide=0)
    b += r'\node[below,inner sep=2pt] at (0,%.3f) {%s};' % (-r1 - 0.05, m1)
    b += r'\node[above,inner sep=2pt] at (%.3f,%.3f) {%s};' % (x2, r2 + 0.05, m2)
    return b + END


def fig_line(L, bodies, pts, dims, note=True, W=None):
    """直線上的天體：bodies=[(x, r, 標籤)]；pts=[(x, 標籤)]；dims=[(x1, x2, y, 文字)]。"""
    b = PIC
    for x, r, lab in bodies:
        b += r'\draw[thick,fill=gray!20] (%.3f,0) circle (%.3f); \fill (%.3f,0) circle (1.1pt);' % (x, r, x)
        b += r'\node[above,inner sep=2pt] at (%.3f,%.3f) {%s};' % (x, r + 0.02, lab)
    xs = [x for x, _, _ in bodies] + [x for x, _ in pts]
    b += r'\draw[dashed,gray] (%.3f,0) -- (%.3f,0);' % (min(xs), max(xs))
    for x, lab in pts:
        b += r'\fill (%.3f,0) circle (1.8pt); \node[above,inner sep=3pt] at (%.3f,0) {%s};' % (x, x, lab)
    ymin = 0
    for x1, x2, y, lab in dims:
        b += dimh(x1, x2, y, lab, guide=0)
        ymin = min(ymin, y)
    if note:
        b += r'\node[below,font=\footnotesize] at (%.3f,%.3f) {%s};' % ((min(xs) + max(xs)) / 2, ymin - 0.45, NTS[L])
    return b + END


def fig_earth(L, pts, Rlab='$R$', body=None, rad=1.3, note=True):
    """天體及其正上方的點：pts=[(畫圖高度 cm, 標籤, 高度文字或 None)]。"""
    name = body[L] if isinstance(body, dict) else (body or LAB[L]['earth'])
    b = PIC + r'\draw[thick,fill=gray!20] (0,0) circle (%.2f); \fill (0,0) circle (1.2pt);' % rad
    b += r'\node[below,inner sep=2pt] at (0,-0.05) {%s};' % name
    if len(Rlab) <= 4:
        b += r'\draw (0,0) -- (%.3f,0) node[midway,above,inner sep=2pt] {%s};' % (-rad, Rlab)
    else:
        b += r'\draw (0,0) -- (%.3f,0) node[left,inner sep=2pt] {%s};' % (-rad, Rlab)
    b += r'\draw[dashed,gray] (0,%.2f) -- (0,%.2f);' % (rad, rad + max(p[0] for p in pts))
    prev = rad
    for i, (h, lab, hl) in enumerate(pts):
        y = rad + h
        b += r'\fill (0,%.3f) circle (1.8pt); \node[%s,inner sep=4pt] at (0,%.3f) {%s};' % (y, 'above left' if h < 0.05 else 'left', y, lab)
        if hl:
            b += dimv(0.45 + 0.0 * i, rad if i == 0 else prev, y, hl)
            b += r'\draw[gray,thin] (0,%.3f) -- (0.6,%.3f);' % (y, y)
        prev = y
    b += r'\draw[gray,thin] (0,%.3f) -- (0.6,%.3f);' % (rad, rad)
    if note:
        b += r'\node[below,font=\footnotesize] at (0,%.3f) {%s};' % (-rad - 0.05, NTS[L])
    return b + END


def fig_graph(L, xmax, ymax, dx, dy, sx, sy, xl, yl, xt, yt, curve=None, line=None, pts=None, xfmt=None, yfmt=None):
    """方格線圖。dx*sx 必須等於 dy*sy（正方形方格）。"""
    assert abs(dx * sx - dy * sy) < 1e-9, (dx * sx, dy * sy)
    X = lambda x: x * sx
    Y = lambda y: y * sy
    b = PIC
    nx, ny = round(xmax / dx), round(ymax / dy)
    for i in range(nx + 1):
        b += r'\draw[gray!45,very thin] (%.3f,0) -- (%.3f,%.3f);' % (X(i * dx), X(i * dx), Y(ymax))
    for j in range(ny + 1):
        b += r'\draw[gray!45,very thin] (0,%.3f) -- (%.3f,%.3f);' % (Y(j * dy), X(xmax), Y(j * dy))
    b += r'\draw[%s] (0,0) -- (%.3f,0) node[right] {%s};' % (AR, X(xmax) + 0.4, xl[L] if isinstance(xl, dict) else xl)
    b += r'\draw[%s] (0,0) -- (0,%.3f) node[above] {%s};' % (AR, Y(ymax) + 0.4, yl[L] if isinstance(yl, dict) else yl)
    for v in xt:
        b += r'\draw (%.3f,0) -- (%.3f,-0.08) node[below,inner sep=2pt] {%s};' % (X(v), X(v), (xfmt or (lambda z: '%g' % z))(v))
    for v in yt:
        b += r'\draw (0,%.3f) -- (-0.08,%.3f) node[left,inner sep=2pt] {%s};' % (Y(v), Y(v), (yfmt or (lambda z: '%g' % z))(v))
    if curve:
        b += r'\draw[thick] plot[smooth] coordinates {%s};' % ' '.join('(%.3f,%.3f)' % (X(x), Y(y)) for x, y in curve)
    if line:
        (x1, y1), (x2, y2) = line
        b += r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (X(x1), Y(y1), X(x2), Y(y2))
    for x, y in (pts or []):
        b += r'\fill (%.3f,%.3f) circle (1.6pt);' % (X(x), Y(y))
    return b + END


def fig_table(L, rows, hw=2.6, cw=1.6, rh=0.62):
    """rows: [(標題 或 {zh,en}, [值...]), ...]"""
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
        hh = h[L] if isinstance(h, dict) else h
        b += r'\node at (%.2f,%.2f) {%s};' % (hw / 2, y, hh)
        for c, v in enumerate(vals):
            vv = v[L] if isinstance(v, dict) else v
            b += r'\node at (%.2f,%.2f) {%s};' % (hw + (c + 0.5) * cw, y, vv)
    return b + END


Q = []

# =====================================================================
# 牛頓萬有引力定律 MC（17）
# =====================================================================
T = 'law'

# L1 易：質量 ×3、距離 ×3
Q.append(mc(1, T,
    r'兩個質點之間的引力為 $F$。若把其中一個質點的質量增至原來的 3 倍，同時把兩者的距離也增至原來的 3 倍，引力變為多少？',
    r'The gravitational force between two point masses is $F$. If the mass of one of them is tripled and the separation between them is also tripled, what does the force become?',
    r'$\dfrac{F}{3}$',
    [(r'$\dfrac{F}{9}$', '漏了質量的改變，只考慮距離', 'the change in mass is ignored; only the distance is considered'),
     (r'$F$', '誤以為 $F\\propto\\dfrac{m}{r}$，兩個改變互相抵消', 'wrongly taking $F\\propto\\dfrac{m}{r}$ so that the two changes cancel'),
     (r'$3F$', '漏了距離的改變', 'the change in distance is ignored')], 'B',
    r'$F\propto\dfrac{m_1m_2}{r^2}$：$F^{\prime}=F\times\dfrac{3}{3^2}=\dfrac{F}{3}$',
    r'$F\propto\dfrac{m_1m_2}{r^2}$: $F^{\prime}=F\times\dfrac{3}{3^2}=\dfrac{F}{3}$'))

# L2 易：GM/r² 的單位
Q.append(mc(1, T,
    r'$G$ 為萬有引力常數，$M$ 為一個天體的質量，$r$ 為與天體中心的距離。$\dfrac{GM}{r^2}$ 的單位是甚麼？',
    r'$G$ is the universal gravitational constant, $M$ is the mass of a body and $r$ is the distance from its centre. What is the unit of $\dfrac{GM}{r^2}$?',
    r'N kg$^{-1}$',
    [(r'N m$^2$ kg$^{-2}$', '這是 $G$ 的單位，漏了 $M$ 和 $r^2$ 的單位', 'this is the unit of $G$ alone; the units of $M$ and $r^2$ are left out'),
     (r'N kg', '把 kg$^{-2}\\times$ kg 的指數算錯', 'the powers in kg$^{-2}\\times$ kg are combined wrongly'),
     (r'N m$^2$ kg$^{-1}$', '漏了除以 $r^2$ 的單位 m$^2$', 'the unit m$^2$ of $r^2$ is not divided out')], 'A',
    r'$G$ 的單位是 N m$^2$ kg$^{-2}$。$\dfrac{GM}{r^2}$ 的單位 $=\dfrac{(\text{N m}^2\text{ kg}^{-2})(\text{kg})}{\text{m}^2}=$ N kg$^{-1}$，即引力場強度的單位',
    r'The unit of $G$ is N m$^2$ kg$^{-2}$. The unit of $\dfrac{GM}{r^2}$ $=\dfrac{(\text{N m}^2\text{ kg}^{-2})(\text{kg})}{\text{m}^2}=$ N kg$^{-1}$, the unit of gravitational field strength'))

# L3 易：牛頓第三定律（一個靜止的球）
m = 0.45
W_ = m * G0
Q.append(mc(1, T,
    r'一個質量為 0.45 kg 的足球靜止放在地面上。足球對地球施加的引力是多少？（取 $g=9.81$ N kg$^{-1}$）',
    r'A football of mass 0.45 kg rests on the ground. What is the gravitational force exerted by the football on the Earth? (Take $g=9.81$ N kg$^{-1}$.)',
    (t(r'<<W>> N，向上', W=sf(W_)), t(r'<<W>> N, upwards', W=sf(W_))),
    [(('0', '0'), '誤以為小物體不會吸引地球', 'wrongly thinking that a small object does not attract the Earth'),
     ((t(r'<<W>> N，向下', W=sf(W_)), t(r'<<W>> N, downwards', W=sf(W_))), '大小正確但方向錯誤：足球把地球拉向足球，即向上', 'correct size but wrong direction: the football pulls the Earth towards the football, i.e. upwards'),
     ((t(r'遠小於 <<W>> N，因為足球的質量遠小於地球', W=sf(W_)), t(r'much less than <<W>> N because the mass of the football is much smaller than that of the Earth', W=sf(W_))), '兩個引力是作用力與反作用力，大小必定相等', 'the two forces form an action-reaction pair and must be equal in size')], 'C',
    t(r'地球對足球的引力 $=mg=0.45\times9.81=<<W>>$ N（向下）。根據牛頓第三定律，足球對地球的引力大小相等、方向相反，即 <<W>> N 向上', W=sf(W_)),
    t(r'The Earth pulls the football with $mg=0.45\times9.81=<<W>>$ N (downwards). By Newton’s third law, the football pulls the Earth with a force of equal size in the opposite direction, i.e. <<W>> N upwards', W=sf(W_))))

# L4 中：兩球，r 由球心起計（附圖）
m1, m2, r1, r2, gap = 40.0, 2.0, 0.20, 0.05, 0.35
r = r1 + gap + r2
F1 = G * m1 * m2 / r ** 2
Fgap = G * m1 * m2 / gap ** 2
Fone = G * m1 * m2 / (gap + r1) ** 2
Fns = G * m1 * m2 / r
Q.append(mc(2, T,
    r'圖中兩個均勻實心球 A 和 B 的質量分別為 40 kg 和 2.0 kg，半徑分別為 0.20 m 和 0.05 m，兩球表面最接近之處相距 0.35 m。兩球之間的引力是多少？' + GZ,
    r'In the figure, two uniform solid spheres A and B have masses 40 kg and 2.0 kg and radii 0.20 m and 0.05 m respectively. The closest distance between their surfaces is 0.35 m. What is the gravitational force between them?' + GE,
    u(F1, 'N'),
    [(u(Fgap, 'N'), '用了表面之間的距離 0.35 m', 'the distance between the surfaces, 0.35 m, is used'),
     (u(Fone, 'N'), '只加了 A 的半徑（0.55 m）', 'only the radius of A is added (0.55 m)'),
     (u(Fns, 'N'), '漏了把距離平方', 'the distance is not squared')], 'D',
    t(r'兩球心相距 $r=0.20+0.35+0.05=0.60$ m；$F=\dfrac{Gm_1m_2}{r^2}=\dfrac{(6.67\times10^{-11})(40)(2.0)}{0.60^2}=<<F>>$ N', F=Em(F1)),
    t(r'Centre-to-centre distance $r=0.20+0.35+0.05=0.60$ m; $F=\dfrac{Gm_1m_2}{r^2}=\dfrac{(6.67\times10^{-11})(40)(2.0)}{0.60^2}=<<F>>$ N', F=Em(F1)),
    **figs(fig_spheres, 1.3, 0.45, 1.6, '40 kg', '2.0 kg', '0.20 m', '0.05 m', '0.35 m')))

# L5 易：直線關係
Q.append(mc(1, T,
    r'兩個質點的質量固定，兩者之間的引力 $F$ 隨距離 $r$ 改變。以 $F$ 為縱軸，下列哪一項作橫軸時，所得線圖是一條穿過原點的直線？',
    r'Two point masses are fixed in mass, and the gravitational force $F$ between them varies with their separation $r$. With $F$ on the vertical axis, which of the following on the horizontal axis gives a straight line through the origin?',
    r'$\dfrac{1}{r^2}$',
    [(r'$r$', '$F$ 隨 $r$ 增大而減小，不是正比', '$F$ decreases as $r$ increases; they are not proportional'),
     (r'$\dfrac{1}{r}$', '$F$ 與 $r$ 的平方成反比，不是與 $r$ 成反比', '$F$ is inversely proportional to $r^2$, not to $r$'),
     (r'$r^2$', '把反比當成正比', 'inverse proportion mistaken for direct proportion')], 'C',
    r'$F=\dfrac{Gm_1m_2}{r^2}$，即 $F\propto\dfrac{1}{r^2}$，所以 $F$ 對 $\dfrac{1}{r^2}$ 的線圖是穿過原點的直線',
    r'$F=\dfrac{Gm_1m_2}{r^2}$, i.e. $F\propto\dfrac{1}{r^2}$, so the graph of $F$ against $\dfrac{1}{r^2}$ is a straight line through the origin'))

# L6 中：離地面 0.20R 處的引力
W0 = 810.0
Fh = W0 / 1.2 ** 2
Q.append(mc(2, T,
    r'一部探測器在地面上所受的地球引力為 810 N。探測器升到離地面高度 $0.20R$ 處時（$R$ 為地球半徑），所受的地球引力是多少？',
    r'A probe experiences a gravitational force of 810 N from the Earth on the ground. What is the gravitational force from the Earth on it when it is at a height of $0.20R$ above the ground, where $R$ is the radius of the Earth?',
    u(Fh, 'N'),
    [(u(W0 / 1.2, 'N'), '誤以為 $F\\propto\\dfrac{1}{r}$', 'wrongly taking $F\\propto\\dfrac{1}{r}$'),
     (u(W0 * (1 - 0.2), 'N'), '誤以為引力隨高度按比例線性減少', 'wrongly assuming the force decreases linearly with height'),
     (u(W0 / 0.2 ** 2, 'N'), '把高度 $0.20R$ 當作 $r$', 'the height $0.20R$ is taken as $r$')], 'A',
    t(r'$r=R+0.20R=1.20R$；$F^{\prime}=810\times\left(\dfrac{R}{1.20R}\right)^2=<<F>>$ N', F=sf(Fh)),
    t(r'$r=R+0.20R=1.20R$; $F^{\prime}=810\times\left(\dfrac{R}{1.20R}\right)^2=<<F>>$ N', F=sf(Fh))))

# L7 中：太陽與火星之間的引力
Ms, d, MMa = 1.99e30, 2.28e11, 6.42e23
Fse = G * Ms * MMa / d ** 2
Q.append(mc(2, T,
    r'太陽的質量為 $1.99\times10^{30}$ kg，火星的質量為 $6.42\times10^{23}$ kg，兩者中心相距 $2.28\times10^{8}$ km。太陽與火星之間的引力是多少？' + GZ,
    r'The mass of the Sun is $1.99\times10^{30}$ kg and the mass of Mars is $6.42\times10^{23}$ kg. Their centres are $2.28\times10^{8}$ km apart. What is the gravitational force between the Sun and Mars?' + GE,
    u(Fse, 'N'),
    [(u(G * Ms * MMa / 2.28e8 ** 2, 'N'), '沒有把 km 換算成 m', 'km not converted into m'),
     (u(G * Ms * MMa / (2 * d), 'N'), '把 $r^2$ 算成 $2r$', '$r^2$ worked out as $2r$'),
     (u(G * Ms * MMa / d, 'N'), '漏了把距離平方', 'the distance is not squared')], 'B',
    t(r'$r=2.28\times10^{11}$ m；$F=\dfrac{(6.67\times10^{-11})(1.99\times10^{30})(6.42\times10^{23})}{(2.28\times10^{11})^2}=<<F>>$ N', F=sci(Fse)),
    t(r'$r=2.28\times10^{11}$ m; $F=\dfrac{(6.67\times10^{-11})(1.99\times10^{30})(6.42\times10^{23})}{(2.28\times10^{11})^2}=<<F>>$ N', F=sci(Fse))))

# L8 中：兩顆衞星，給高度
Q.append(mc(2, T,
    r'衞星 X 位於離地面高度 $R$ 處，衞星 Y 位於離地面高度 $2R$ 處，$R$ 為地球半徑。Y 的質量是 X 的 3 倍。地球對 Y 的引力與對 X 的引力之比 $F_Y:F_X$ 是多少？',
    r'Satellite X is at a height $R$ above the Earth’s surface and satellite Y is at a height $2R$ above the surface, where $R$ is the radius of the Earth. The mass of Y is 3 times that of X. What is the ratio $F_Y:F_X$ of the gravitational forces of the Earth on Y and on X?',
    '4 : 3',
    [('3 : 4', '把高度當作 $r$：$3\\times\\left(\\dfrac{1}{2}\\right)^2$', 'heights taken as $r$: $3\\times\\left(\\dfrac{1}{2}\\right)^2$'),
     ('4 : 9', '漏了質量的比', 'the mass ratio is ignored'),
     ('2 : 1', '誤以為 $F\\propto\\dfrac{1}{r}$', 'wrongly taking $F\\propto\\dfrac{1}{r}$')], 'A',
    r'$r_X=2R$，$r_Y=3R$。$\dfrac{F_Y}{F_X}=\dfrac{m_Y}{m_X}\times\left(\dfrac{r_X}{r_Y}\right)^2=3\times\dfrac{4}{9}=\dfrac{4}{3}$',
    r'$r_X=2R$ and $r_Y=3R$. $\dfrac{F_Y}{F_X}=\dfrac{m_Y}{m_X}\times\left(\dfrac{r_X}{r_Y}\right)^2=3\times\dfrac{4}{9}=\dfrac{4}{3}$'))

# L9 中：判斷題
Q.append(mc(2, T,
    r'下列有關兩物體之間的引力的敘述，哪些正確？\\(1) 引力總是吸引力。\\(2) 地球對月球的引力大於月球對地球的引力，因為地球的質量較大。\\(3) 兩個相距 1 m 的 1 kg 質點之間的引力，數值上等於 $G$。',
    r'Which of the following statements about the gravitational force between two bodies are correct?\\(1) The gravitational force is always attractive.\\(2) The force of the Earth on the Moon is greater than the force of the Moon on the Earth because the Earth has a larger mass.\\(3) The gravitational force between two 1 kg point masses 1 m apart is numerically equal to $G$.',
    st('13'), [W(st('1')), W(st('12')), W(st('123'))], 'C',
    r'(1) 正確。(2) 錯：兩個引力是作用力與反作用力，大小相等、方向相反。(3) 正確：$F=\dfrac{G(1)(1)}{1^2}=G$',
    r'(1) Correct. (2) Wrong: the two forces form an action-reaction pair, equal in size and opposite in direction. (3) Correct: $F=\dfrac{G(1)(1)}{1^2}=G$'))

# L10 中：逆向求距離
F1_, r1_, F2_ = 3.6e-9, 0.40, 1.6e-9
r2_ = r1_ * math.sqrt(F1_ / F2_)
Q.append(mc(2, T,
    r'兩個小球的球心相距 0.40 m 時，兩者之間的引力為 $3.6\times10^{-9}$ N。球心相距多遠時，引力會變為 $1.6\times10^{-9}$ N？',
    r'When the centres of two small spheres are 0.40 m apart, the gravitational force between them is $3.6\times10^{-9}$ N. At what centre-to-centre distance would the force become $1.6\times10^{-9}$ N?',
    u(r2_, 'm', 2),
    [(u(r1_ * F1_ / F2_, 'm', 2), '誤以為 $F\\propto\\dfrac{1}{r}$', 'wrongly taking $F\\propto\\dfrac{1}{r}$'),
     (u(r1_ / math.sqrt(F1_ / F2_), 'm', 2), '比例倒轉：引力變小，距離應增大', 'ratio inverted: a smaller force needs a larger distance'),
     (u(r1_ * (F1_ / F2_) ** 2, 'm', 2), '把力的比平方而非開方', 'the force ratio is squared instead of square-rooted')], 'D',
    t(r'$F\propto\dfrac{1}{r^2}$：$r^{\prime}=0.40\times\sqrt{\dfrac{3.6}{1.6}}=0.40\times1.5=<<r>>$ m', r=sf(r2_, 2)),
    t(r'$F\propto\dfrac{1}{r^2}$: $r^{\prime}=0.40\times\sqrt{\dfrac{3.6}{1.6}}=0.40\times1.5=<<r>>$ m', r=sf(r2_, 2))))

# L11 中：地球與月球之間的太空船（附圖）
mM, dEM = 7.35e22, 3.84e8
x = 3.00e8
ms = 2000
FE = G * ME * ms / x ** 2
FM = G * mM * ms / (dEM - x) ** 2
Q.append(mc(2, T,
    r'一艘質量為 2000 kg 的太空船位於地球與月球中心的連線上，與地心相距 $3.00\times10^{8}$ m。地心與月心相距 $3.84\times10^{8}$ m，月球質量為 $7.35\times10^{22}$ kg。作用於太空船的合引力是多少？' + GIVZ,
    r'A spacecraft of mass 2000 kg is on the line joining the centres of the Earth and the Moon, $3.00\times10^{8}$ m from the centre of the Earth. The centres of the Earth and the Moon are $3.84\times10^{8}$ m apart and the mass of the Moon is $7.35\times10^{22}$ kg. What is the resultant gravitational force on the spacecraft?' + GIVE,
    (t('<<F>> N，指向地球', F=sf(FE - FM)), t('<<F>> N, towards the Earth', F=sf(FE - FM))),
    [((t('<<F>> N，指向月球', F=sf(FE - FM)), t('<<F>> N, towards the Moon', F=sf(FE - FM))), '大小正確但方向錯誤：地球的引力較大', 'correct size but wrong direction: the Earth’s pull is larger'),
     ((t('<<F>> N，指向地球', F=sf(FE + FM)), t('<<F>> N, towards the Earth', F=sf(FE + FM))), '把兩個方向相反的力相加', 'two forces in opposite directions are added'),
     ((t('<<F>> N，指向地球', F=sf(FE)), t('<<F>> N, towards the Earth', F=sf(FE))), '漏了月球的引力', 'the Moon’s pull is ignored')], 'B',
    t(r'$F_E=\dfrac{(6.67\times10^{-11})(5.97\times10^{24})(2000)}{(3.00\times10^{8})^2}=<<a>>$ N（指向地球）；$F_M=\dfrac{(6.67\times10^{-11})(7.35\times10^{22})(2000)}{(0.84\times10^{8})^2}=<<b>>$ N（指向月球）；合力 $=<<a>>-<<b>>=<<c>>$ N，指向地球', a=sf(FE), b=sf(FM), c=sf(FE - FM)),
    t(r'$F_E=\dfrac{(6.67\times10^{-11})(5.97\times10^{24})(2000)}{(3.00\times10^{8})^2}=<<a>>$ N (towards the Earth); $F_M=\dfrac{(6.67\times10^{-11})(7.35\times10^{22})(2000)}{(0.84\times10^{8})^2}=<<b>>$ N (towards the Moon); resultant $=<<a>>-<<b>>=<<c>>$ N towards the Earth', a=sf(FE), b=sf(FM), c=sf(FE - FM)),
    **figs(fig_line, [(0, 0.75, LAB['zh']['earth']), (6.0, 0.3, LAB['zh']['moon'])], [(4.69, 'S')],
           [(0, 4.69, -1.05, r'$3.00\times10^{8}$ m'), (0, 6.0, -1.75, r'$3.84\times10^{8}$ m')])))
Q[-1]['fig_en'] = fig_line('en', [(0, 0.75, LAB['en']['earth']), (6.0, 0.3, LAB['en']['moon'])], [(4.69, 'S')],
                           [(0, 4.69, -1.05, r'$3.00\times10^{8}$ m'), (0, 6.0, -1.75, r'$3.84\times10^{8}$ m')])
Q[-1]['zh'] = Q[-1]['zh'].replace('一艘質量為 2000 kg 的太空船', '一艘質量為 2000 kg 的太空船 S')
Q[-1]['en'] = Q[-1]['en'].replace('A spacecraft of mass 2000 kg', 'A spacecraft S of mass 2000 kg')

# L12 易：兩個人之間的引力
Fp = G * 65 * 48 / 0.80 ** 2
Q.append(mc(1, T,
    r'兩名學生的質量分別為 65 kg 和 48 kg，二人相距 0.80 m。把二人視為質點，他們之間的引力約是多少？' + GZ,
    r'Two students have masses 65 kg and 48 kg and are 0.80 m apart. Treating them as point masses, what is the approximate gravitational force between them?' + GE,
    u(Fp, 'N'),
    [(u(G * 65 * 48 / 0.80, 'N'), '漏了把距離平方', 'the distance is not squared'),
     (u(G * 65 * 48 / 0.80 ** 2 / 2, 'N'), '算出正確值後錯誤地除以 2', 'the correct value wrongly divided by 2'),
     (u(65 * 48 / 0.80 ** 2, 'N'), '漏了 $G$', '$G$ is left out')], 'A',
    t(r'$F=\dfrac{(6.67\times10^{-11})(65)(48)}{0.80^2}=<<F>>$ N。這個力極小，所以日常生活中察覺不到', F=sci(Fp)),
    t(r'$F=\dfrac{(6.67\times10^{-11})(65)(48)}{0.80^2}=<<F>>$ N. The force is extremely small, so it is not noticed in daily life', F=sci(Fp))))
# L13 中：由引力求行星質量
F_, r_, m_ = 400.0, 8.0e6, 250.0
Mp = F_ * r_ ** 2 / (G * m_)
Q.append(mc(2, T,
    r'一部質量為 250 kg 的探測器與某行星中心相距 $8.0\times10^{6}$ m 時，所受該行星的引力為 400 N。該行星的質量是多少？' + GZ,
    r'A probe of mass 250 kg experiences a gravitational force of 400 N from a planet when it is $8.0\times10^{6}$ m from the centre of the planet. What is the mass of the planet?' + GE,
    u(Mp, 'kg', 2),
    [(u(F_ * r_ / (G * m_), 'kg', 2), '漏了把距離平方', 'the distance is not squared'),
     (u(F_ * r_ ** 2 * m_ / G, 'kg', 2), '把探測器的質量乘入而非除去', 'multiplied by the probe’s mass instead of dividing'),
     (u(F_ * r_ ** 2 / m_ * G, 'kg', 2), '乘以 $G$ 而非除以 $G$', 'multiplied by $G$ instead of dividing')], 'C',
    t(r'$M=\dfrac{Fr^2}{Gm}=\dfrac{(400)(8.0\times10^{6})^2}{(6.67\times10^{-11})(250)}=<<M>>$ kg', M=sci(Mp, 2)),
    t(r'$M=\dfrac{Fr^2}{Gm}=\dfrac{(400)(8.0\times10^{6})^2}{(6.67\times10^{-11})(250)}=<<M>>$ kg', M=sci(Mp, 2))))

# L14 難：把其中一個接觸的球換成半徑 2 倍的球
Q.append(mc(3, T,
    r'兩個相同的均勻實心球互相接觸，兩者之間的引力為 $F$。把其中一個球換成以同一物料造成、半徑為原來 2 倍的實心球，兩球仍互相接觸。引力變為多少？',
    r'Two identical uniform solid spheres are in contact, and the gravitational force between them is $F$. One of the spheres is replaced by a solid sphere of the same material with twice the original radius, and the two spheres are again in contact. What does the force become?',
    r'$\dfrac{32F}{9}$',
    [(r'$2F$', '誤以為球心距離加倍（$\\dfrac{8}{2^2}$）', 'the centre-to-centre distance wrongly taken as doubled ($\\dfrac{8}{2^2}$)'),
     (r'$8F$', '漏了球心距離的改變', 'the change in the centre-to-centre distance is ignored'),
     (r'$\dfrac{16F}{9}$', '誤以為質量 $\\propto$ 半徑$^2$（$\\dfrac{4}{1.5^2}$）', 'mass wrongly taken as proportional to radius$^2$ ($\\dfrac{4}{1.5^2}$)')], 'B',
    r'質量 $\propto$ 體積 $\propto$ 半徑$^3$，換上的球質量是原來的 $2^3=8$ 倍。設原來半徑為 $a$：球心距離由 $2a$ 變為 $a+2a=3a$，即 1.5 倍。$F^{\prime}=F\times\dfrac{8}{1.5^2}=\dfrac{32F}{9}$',
    r'Mass $\propto$ volume $\propto$ radius$^3$, so the new sphere has $2^3=8$ times the mass. Let the original radius be $a$: the centre-to-centre distance changes from $2a$ to $a+2a=3a$, i.e. 1.5 times. $F^{\prime}=F\times\dfrac{8}{1.5^2}=\dfrac{32F}{9}$'))

# L15 難：兩質量中點的合引力
Q.append(mc(3, T,
    r'兩個質點的質量分別為 $M$ 和 $4M$，相距 $d$。把一個質量為 $m$ 的質點放在兩者連線的中點。作用於 $m$ 的合引力大小是多少？',
    r'Two point masses $M$ and $4M$ are a distance $d$ apart. A point mass $m$ is placed at the midpoint of the line joining them. What is the magnitude of the resultant gravitational force on $m$?',
    r'$\dfrac{12GMm}{d^2}$',
    [(r'$\dfrac{3GMm}{d^2}$', '用了 $d$ 而非 $\\dfrac{d}{2}$ 作距離', '$d$ used instead of $\\dfrac{d}{2}$'),
     (r'$\dfrac{20GMm}{d^2}$', '兩個方向相反的力被相加', 'two forces in opposite directions are added'),
     (r'$\dfrac{6GMm}{d^2}$', '把 $\\left(\\dfrac{d}{2}\\right)^2$ 算成 $\\dfrac{d^2}{2}$', '$\\left(\\dfrac{d}{2}\\right)^2$ taken as $\\dfrac{d^2}{2}$')], 'D',
    r'兩力方向相反：$F=\dfrac{G(4M)m}{(d/2)^2}-\dfrac{GMm}{(d/2)^2}=\dfrac{4\times3GMm}{d^2}=\dfrac{12GMm}{d^2}$，指向 $4M$',
    r'The two forces are opposite: $F=\dfrac{G(4M)m}{(d/2)^2}-\dfrac{GMm}{(d/2)^2}=\dfrac{4\times3GMm}{d^2}=\dfrac{12GMm}{d^2}$, towards $4M$'))

# L16 難：高度 h 與 3h 的引力比為 4
Q.append(mc(3, T,
    r'一枚火箭在離地面高度 $h$ 處所受的地球引力為 $F$；它上升到離地面高度 $3h$ 處時，所受的地球引力為 $\dfrac{F}{4}$。以地球半徑 $R$ 表示，$h$ 是多少？',
    r'A rocket experiences a gravitational force $F$ from the Earth at a height $h$ above the ground. When it rises to a height $3h$, the force becomes $\dfrac{F}{4}$. In terms of the radius of the Earth $R$, what is $h$?',
    r'$R$',
    [W(r'$\dfrac{R}{2}$'), W(r'$2R$'), W(r'$\dfrac{R}{3}$')], 'C',
    r'$\dfrac{F}{F/4}=\left(\dfrac{R+3h}{R+h}\right)^2=4$，所以 $R+3h=2(R+h)$，$h=R$。常見錯誤是把高度 $h$、$3h$ 當作 $r$，得出 $\left(\dfrac{3h}{h}\right)^2=9\neq4$ 而無法求解；其他選項代入方程均不成立',
    r'$\dfrac{F}{F/4}=\left(\dfrac{R+3h}{R+h}\right)^2=4$, so $R+3h=2(R+h)$ and $h=R$. A common mistake is to take the heights $h$ and $3h$ as $r$, giving $\left(\dfrac{3h}{h}\right)^2=9\neq4$, which cannot be solved; the other options do not satisfy the equation'))
# 檢查 L16 的錯誤選項：R/2、2R、R/3 都不滿足方程
for hh in (0.5, 2.0, 1 / 3):
    assert abs(((1 + 3 * hh) / (1 + hh)) ** 2 - 4) > 0.1
hh = 1.0
assert abs(((1 + 3 * hh) / (1 + hh)) ** 2 - 4) < 1e-12

# L17 中：木星與月球對人的引力比
mJ, dJ = 318, 6.3e11
ratio = mJ / 0.0123 * (3.84e8 / dJ) ** 2
Q.append(mc(2, T,
    r'木星的質量是地球的 318 倍，它最接近地球時與地球相距約 $6.3\times10^{11}$ m。月球的質量是地球的 0.0123 倍，與地球相距 $3.84\times10^{8}$ m。對地球上的一個人來說，木星（最接近時）對他的引力與月球對他的引力之比約是多少？（距離均可視為由該人起計）',
    r'The mass of Jupiter is 318 times that of the Earth, and at its closest it is about $6.3\times10^{11}$ m from the Earth. The mass of the Moon is 0.0123 times that of the Earth and it is $3.84\times10^{8}$ m from the Earth. For a person on the Earth, what is the approximate ratio of the gravitational force of Jupiter (at its closest) on him to that of the Moon on him? (Both distances may be taken as measured from the person.)',
    N(ratio, 2),
    [(N(mJ / 0.0123 * (3.84e8 / dJ), 2), '誤以為 $F\\propto\\dfrac{1}{r}$', 'wrongly taking $F\\propto\\dfrac{1}{r}$'),
     (N(mJ / 0.0123, 2), '只比較質量，漏了距離', 'only the masses are compared; distance ignored'),
     (N(1 / ratio, 2), '比例倒轉', 'ratio inverted')], 'A',
    t(r'$\dfrac{F_J}{F_M}=\dfrac{318}{0.0123}\times\left(\dfrac{3.84\times10^{8}}{6.3\times10^{11}}\right)^2=<<x>>$。木星雖然大得多，但距離遠得多，引力反而小得多', x=Em(ratio, 2)),
    t(r'$\dfrac{F_J}{F_M}=\dfrac{318}{0.0123}\times\left(\dfrac{3.84\times10^{8}}{6.3\times10^{11}}\right)^2=<<x>>$. Although Jupiter is far more massive, it is so much farther away that its pull is much smaller', x=Em(ratio, 2))))

# =====================================================================
# 引力場強度 MC（33）
# =====================================================================
T = 'field'
GM = G * ME

# F1 易：定義及單位（判斷題）
Q.append(mc(1, T,
    r'下列有關某點的引力場強度 $g$ 的敘述，哪些正確？\\(1) $g$ 是放在該點的物體每單位質量所受的引力。\\(2) $g$ 的單位 N kg$^{-1}$ 與 m s$^{-2}$ 等效。\\(3) 放在該點的物體質量愈大，該點的 $g$ 愈大。',
    r'Which of the following statements about the gravitational field strength $g$ at a point are correct?\\(1) $g$ is the gravitational force per unit mass on an object placed at the point.\\(2) The unit N kg$^{-1}$ of $g$ is equivalent to m s$^{-2}$.\\(3) The larger the mass of an object placed at the point, the larger the $g$ at that point.',
    st('12'), [W(st('1')), W(st('13')), W(st('123'))], 'B',
    r'(1) 正確：$g=\dfrac{F}{m}$。(2) 正確：1 N kg$^{-1}=1$ kg m s$^{-2}$ kg$^{-1}=1$ m s$^{-2}$。(3) 錯：物體質量愈大，所受引力也按比例愈大，$\dfrac{F}{m}$ 不變；$g$ 只取決於產生引力場的天體及與其中心的距離',
    r'(1) Correct: $g=\dfrac{F}{m}$. (2) Correct: 1 N kg$^{-1}=1$ kg m s$^{-2}$ kg$^{-1}=1$ m s$^{-2}$. (3) Wrong: a larger mass experiences a proportionally larger force, so $\dfrac{F}{m}$ is unchanged; $g$ depends only on the body producing the field and the distance from its centre'))

# F2 易：土衞六表面的 g
Mt, Rt = 1.35e23, 2.575e6
gt = G * Mt / Rt ** 2
Q.append(mc(1, T,
    r'土衞六的質量為 $1.35\times10^{23}$ kg，半徑為 2575 km。土衞六表面的引力場強度是多少？' + GZ,
    r'Titan has a mass of $1.35\times10^{23}$ kg and a radius of 2575 km. What is the gravitational field strength at the surface of Titan?' + GE,
    u(gt, NK),
    [(u(G * Mt / Rt, NK), '漏了把半徑平方', 'the radius is not squared'),
     (u(G * Mt / 2575 ** 2, NK), '沒有把 km 換算成 m', 'km not converted into m'),
     (u(G * Mt / (2 * Rt) ** 2, NK), '把半徑當作直徑，用了 $2R$', 'the radius treated as a diameter, using $2R$')], 'D',
    t(r'$g=\dfrac{GM}{R^2}=\dfrac{(6.67\times10^{-11})(1.35\times10^{23})}{(2.575\times10^{6})^2}=<<g>>$ N kg$^{-1}$', g=sf(gt)),
    t(r'$g=\dfrac{GM}{R^2}=\dfrac{(6.67\times10^{-11})(1.35\times10^{23})}{(2.575\times10^{6})^2}=<<g>>$ N kg$^{-1}$', g=sf(gt))))

# F3 易：同一點不同質量
Q.append(mc(1, T,
    r'一個 5.0 kg 的物體放在某行星附近的 P 點時，所受該行星的引力為 18 N。若改把一個 2.0 kg 的物體放在 P 點，它所受該行星的引力是多少？',
    r'A 5.0 kg object placed at point P near a planet experiences a gravitational force of 18 N from the planet. If a 2.0 kg object is placed at P instead, what gravitational force does it experience from the planet?',
    '7.2 N',
    [('18 N', '誤以為引力與物體質量無關', 'wrongly thinking the force does not depend on the object’s mass'),
     ('3.6 N', '這是 P 點的引力場強度（N kg$^{-1}$），不是力', 'this is the field strength at P (N kg$^{-1}$), not the force'),
     ('45 N', '比例倒轉', 'ratio inverted')], 'A',
    r'P 點的引力場強度 $g=\dfrac{18}{5.0}=3.6$ N kg$^{-1}$，與放在該點的物體無關；$F=mg=2.0\times3.6=7.2$ N',
    r'The field strength at P is $g=\dfrac{18}{5.0}=3.6$ N kg$^{-1}$, independent of the object placed there; $F=mg=2.0\times3.6=7.2$ N'))

# F4 易：離地面 1.5R 處
g4 = G0 / 2.5 ** 2
Q.append(mc(1, T,
    r'地球表面的引力場強度為 9.81 N kg$^{-1}$。在離地面高度 $1.5R$ 處（$R$ 為地球半徑），引力場強度是多少？',
    r'The gravitational field strength at the Earth’s surface is 9.81 N kg$^{-1}$. What is the gravitational field strength at a height of $1.5R$ above the Earth’s surface, where $R$ is the radius of the Earth?',
    u(g4, NK),
    [(u(G0 / 2.5, NK), '誤以為 $g\\propto\\dfrac{1}{r}$', 'wrongly taking $g\\propto\\dfrac{1}{r}$'),
     (u(G0 / 1.5 ** 2, NK), '把 $1.5R$ 當作與地心的距離', '$1.5R$ taken as the distance from the Earth’s centre'),
     (u(G0 / 1.5, NK), '把高度當作 $r$ 並誤以為 $g\\propto\\dfrac{1}{r}$', 'height taken as $r$ and $g\\propto\\dfrac{1}{r}$ wrongly assumed')], 'C',
    t(r'$r=R+1.5R=2.5R$；$g=9.81\times\left(\dfrac{R}{2.5R}\right)^2=<<g>>$ N kg$^{-1}$', g=sf(g4)),
    t(r'$r=R+1.5R=2.5R$; $g=9.81\times\left(\dfrac{R}{2.5R}\right)^2=<<g>>$ N kg$^{-1}$', g=sf(g4))))

# F5 易：表面 g 與甚麼無關
Q.append(mc(1, T,
    r'某行星表面的引力場強度與下列哪一項無關？',
    r'The gravitational field strength at the surface of a planet does NOT depend on which of the following?',
    ('放在行星表面的物體的質量', 'the mass of the object placed on the surface'),
    [(('行星的質量', 'the mass of the planet'), '$g=\\dfrac{GM}{R^2}$，$g\\propto M$', '$g=\\dfrac{GM}{R^2}$, so $g\\propto M$'),
     (('行星的半徑', 'the radius of the planet'), '$g\\propto\\dfrac{1}{R^2}$', '$g\\propto\\dfrac{1}{R^2}$'),
     (('行星的平均密度', 'the average density of the planet'), '半徑相同時，密度愈大質量愈大，$g$ 愈大', 'for the same radius, a larger density means a larger mass and a larger $g$')], 'D',
    r'$g=\dfrac{GM}{R^2}$，只取決於行星的質量 $M$ 和半徑 $R$；物體的質量 $m$ 在 $g=\dfrac{F}{m}$ 中已被消去',
    r'$g=\dfrac{GM}{R^2}$ depends only on the planet’s mass $M$ and radius $R$; the object’s mass $m$ cancels in $g=\dfrac{F}{m}$'))

# F6 易：質量 0.5 倍、半徑 0.8 倍的行星
g6 = G0 * 0.5 / 0.8 ** 2
Q.append(mc(1, T,
    r'某行星的質量是地球的 0.50 倍，半徑是地球的 0.80 倍。該行星表面的引力場強度是多少？（地球表面的引力場強度 $=9.81$ N kg$^{-1}$）',
    r'A planet has 0.50 times the mass of the Earth and 0.80 times its radius. What is the gravitational field strength at the surface of the planet? (Gravitational field strength at the Earth’s surface $=9.81$ N kg$^{-1}$.)',
    u(g6, NK),
    [(u(G0 * 0.5 / 0.8, NK), '漏了把半徑比平方', 'the radius ratio is not squared'),
     (u(G0 * 0.8 ** 2 / 0.5, NK), '比例倒轉', 'ratios inverted'),
     (u(G0 * 0.5 * 0.8 ** 2, NK), '把半徑比的平方乘入而非除去', 'multiplied by the square of the radius ratio instead of dividing')], 'B',
    t(r'$g\propto\dfrac{M}{R^2}$：$g=9.81\times\dfrac{0.50}{0.80^2}=<<g>>$ N kg$^{-1}$', g=sf(g6)),
    t(r'$g\propto\dfrac{M}{R^2}$: $g=9.81\times\dfrac{0.50}{0.80^2}=<<g>>$ N kg$^{-1}$', g=sf(g6))))

# F7 易：由表面 g 求木衞二的質量
ge, Re = 1.31, 1.56e6
Meu = ge * Re ** 2 / G
Q.append(mc(1, T,
    r'木衞二表面的引力場強度為 1.31 N kg$^{-1}$，其半徑為 $1.56\times10^{6}$ m。木衞二的質量是多少？' + GZ,
    r'The gravitational field strength at the surface of Europa is 1.31 N kg$^{-1}$ and its radius is $1.56\times10^{6}$ m. What is the mass of Europa?' + GE,
    u(Meu, 'kg'),
    [(u(ge * Re / G, 'kg'), '漏了把半徑平方', 'the radius is not squared'),
     (u(ge * 1.56e3 ** 2 / G, 'kg'), '把半徑當作以 km 計', 'the radius treated as if in km'),
     (u(ge * Re ** 2 * G, 'kg'), '乘以 $G$ 而非除以 $G$', 'multiplied by $G$ instead of dividing')], 'A',
    t(r'$g=\dfrac{GM}{R^2}\Rightarrow M=\dfrac{gR^2}{G}=\dfrac{(1.31)(1.56\times10^{6})^2}{6.67\times10^{-11}}=<<M>>$ kg', M=sci(Meu)),
    t(r'$g=\dfrac{GM}{R^2}\Rightarrow M=\dfrac{gR^2}{G}=\dfrac{(1.31)(1.56\times10^{6})^2}{6.67\times10^{-11}}=<<M>>$ kg', M=sci(Meu))))

# F8 易：g 隨高度（判斷題）
Q.append(mc(1, T,
    r'$g_0$ 是地球表面的引力場強度，$R$ 是地球半徑。下列有關地球上空引力場強度 $g$ 的敘述，哪些正確？\\(1) 離地面愈高，$g$ 愈小。\\(2) 在離地面高度 $R$ 處，$g=\dfrac{g_0}{2}$。\\(3) 在同一高度，2 kg 和 4 kg 物體所在處的 $g$ 相同。',
    r'$g_0$ is the gravitational field strength at the Earth’s surface and $R$ is the radius of the Earth. Which of the following statements about the gravitational field strength $g$ above the Earth are correct?\\(1) The higher above the ground, the smaller the $g$.\\(2) At a height $R$ above the ground, $g=\dfrac{g_0}{2}$.\\(3) At the same height, $g$ is the same for a 2 kg object and a 4 kg object.',
    st('13'), [W(st('1')), W(st('12')), W(st('23'))], 'D',
    r'(1) 正確：$g\propto\dfrac{1}{r^2}$。(2) 錯：離地面 $R$ 處 $r=2R$，$g=\dfrac{g_0}{4}$。(3) 正確：$g$ 與物體的質量無關',
    r'(1) Correct: $g\propto\dfrac{1}{r^2}$. (2) Wrong: at a height $R$, $r=2R$ and $g=\dfrac{g_0}{4}$. (3) Correct: $g$ does not depend on the mass of the object'))

# F10 易：離地面 1.20×10^6 m 處
r10 = RE + 1.20e6
g10 = GM / r10 ** 2
Q.append(mc(1, T,
    r'一部太空探測器位於離地面 $1.20\times10^{6}$ m 處。該處的引力場強度是多少？' + GIVZ,
    r'A space probe is $1.20\times10^{6}$ m above the Earth’s surface. What is the gravitational field strength there?' + GIVE,
    u(g10, NK),
    [(u(G0 * (1 - 1.20e6 / RE), NK), '誤以為 $g$ 隨高度線性減少', '$g$ wrongly assumed to decrease linearly with height'),
     (u(G0, NK), '忽略高度，用了地面的值', 'the height is ignored and the surface value used'),
     (u(GM / 1.20e6 ** 2, NK), '把高度當作 $r$', 'the height is taken as $r$')], 'C',
    t(r'$r=6.37\times10^{6}+1.20\times10^{6}=7.57\times10^{6}$ m；$g=\dfrac{GM}{r^2}=\dfrac{(6.67\times10^{-11})(5.97\times10^{24})}{(7.57\times10^{6})^2}=<<g>>$ N kg$^{-1}$', g=sf(g10)),
    t(r'$r=6.37\times10^{6}+1.20\times10^{6}=7.57\times10^{6}$ m; $g=\dfrac{GM}{r^2}=\dfrac{(6.67\times10^{-11})(5.97\times10^{24})}{(7.57\times10^{6})^2}=<<g>>$ N kg$^{-1}$', g=sf(g10))))

# F14 易：質量相同、半徑減半
Q.append(mc(1, T,
    r'某行星的質量與地球相同，但半徑只有地球的一半。該行星表面的引力場強度是多少？（地球表面的引力場強度 $=9.81$ N kg$^{-1}$）',
    r'A planet has the same mass as the Earth but only half its radius. What is the gravitational field strength at the surface of the planet? (Gravitational field strength at the Earth’s surface $=9.81$ N kg$^{-1}$.)',
    u(G0 * 4, NK),
    [(u(G0 * 2, NK), '誤以為 $g\\propto\\dfrac{1}{R}$', 'wrongly taking $g\\propto\\dfrac{1}{R}$'),
     (u(G0 / 2, NK), '比例倒轉，並誤以為 $g\\propto R$', 'ratio inverted, wrongly taking $g\\propto R$'),
     (u(G0 / 4, NK), '比例倒轉', 'ratio inverted')], 'A',
    t(r'$g\propto\dfrac{1}{R^2}$：$g=9.81\times\dfrac{1}{0.5^2}=<<g>>$ N kg$^{-1}$', g=sf(G0 * 4)),
    t(r'$g\propto\dfrac{1}{R^2}$: $g=9.81\times\dfrac{1}{0.5^2}=<<g>>$ N kg$^{-1}$', g=sf(G0 * 4))))

# F5b 中：山頂 g 減少的百分率
h = 5000.0
dec = (1 - (RE / (RE + h)) ** 2) * 100
Q.append(mc(2, T,
    r'一座山高 5000 m。山頂的引力場強度比海平面的小百分之幾？（地球半徑 $=6.37\times10^{6}$ m）',
    r'A mountain is 5000 m high. By what percentage is the gravitational field strength at the top smaller than that at sea level? (Radius of the Earth $=6.37\times10^{6}$ m)',
    sf(dec) + '%',
    [(sf(dec / 2) + '%', '誤以為 $g\\propto\\dfrac{1}{r}$', 'wrongly taking $g\\propto\\dfrac{1}{r}$'),
     (sf(dec * 10) + '%', '計算百分率時多乘了 10', 'an extra factor of 10 in the percentage'),
     (sf(dec / 10) + '%', '計算百分率時少乘了 10', 'a factor of 10 missing in the percentage')], 'A',
    t(r'$\dfrac{g_\text{頂}}{g_0}=\left(\dfrac{6.37\times10^{6}}{6.37\times10^{6}+5000}\right)^2=<<x>>$，減少 $<<p>>$%。所以在地面附近一般把 $g$ 當作常數', x=sf((RE / (RE + h)) ** 2, 6), p=sf(dec)),
    t(r'$\dfrac{g_\text{top}}{g_0}=\left(\dfrac{6.37\times10^{6}}{6.37\times10^{6}+5000}\right)^2=<<x>>$, a decrease of $<<p>>$%. This is why $g$ is usually treated as constant near the ground', x=sf((RE / (RE + h)) ** 2, 6), p=sf(dec))))

# F11 中：行星 X 上 g 由 15.0 降至 6.0 的高度
g0x, Rx, gx = 15.0, 4.0e6, 6.0
rx = Rx * math.sqrt(g0x / gx)
hx = rx - Rx
Q.append(mc(2, T,
    r'行星 X 的半徑為 $4.0\times10^{6}$ m，其表面的引力場強度為 15.0 N kg$^{-1}$。在離 X 表面多高處，引力場強度為 6.0 N kg$^{-1}$？',
    r'Planet X has a radius of $4.0\times10^{6}$ m and the gravitational field strength at its surface is 15.0 N kg$^{-1}$. At what height above the surface of X is the gravitational field strength 6.0 N kg$^{-1}$?',
    u(hx, 'm', 2),
    [(u(Rx * (1 - gx / g0x), 'm', 2), '誤以為 $g$ 隨高度線性減少', '$g$ wrongly assumed to decrease linearly with height'),
     (u(Rx * (g0x / gx - 1), 'm', 2), '漏了開方', 'the square root is missed'),
     (u(rx, 'm', 2), '這是與行星中心的距離，不是高度', 'this is the distance from the centre, not the height')], 'D',
    t(r'$\dfrac{g_0}{g}=\left(\dfrac{r}{R}\right)^2$：$r=4.0\times10^{6}\times\sqrt{\dfrac{15.0}{6.0}}=<<r>>$ m；高度 $=r-R=<<h>>$ m', r=sci(rx), h=sci(hx, 2)),
    t(r'$\dfrac{g_0}{g}=\left(\dfrac{r}{R}\right)^2$: $r=4.0\times10^{6}\times\sqrt{\dfrac{15.0}{6.0}}=<<r>>$ m; height $=r-R=<<h>>$ m', r=sci(rx), h=sci(hx, 2))))

# F12 中：由 g–r 線圖求行星質量（附圖）
Ry, gy = 3.0e6, 8.0
My = gy * Ry ** 2 / G
curve = [(rr, 8.0 * (3 / rr) ** 2) for rr in [3 + 0.25 * i for i in range(37)]]
XL = {'zh': r'$r$ / $10^{6}$ m', 'en': r'$r$ / $10^{6}$ m'}
YL = {'zh': r'$g$ / N kg$^{-1}$', 'en': r'$g$ / N kg$^{-1}$'}
gfig = lambda L: fig_graph(L, 12, 8, 1, 0.5, 0.5, 1.0, XL, YL, range(0, 13, 3), range(0, 9, 2), curve=curve, pts=[(3, 8.0), (6, 2.0), (12, 0.5)])
Q.append(mc(2, T,
    r'下圖顯示行星 Y 的引力場強度 $g$ 隨與 Y 中心的距離 $r$ 的變化，線圖由 Y 的表面開始。Y 的質量是多少？' + GZ,
    r'The graph shows how the gravitational field strength $g$ of planet Y varies with the distance $r$ from the centre of Y. The graph starts at the surface of Y. What is the mass of Y?' + GE,
    u(My, 'kg'),
    [(u(gy * (2 * Ry) ** 2 / G, 'kg'), '誤用 $6.0\\times10^{6}$ m 作半徑', '$6.0\\times10^{6}$ m wrongly used as the radius'),
     (u(2.0 * Ry ** 2 / G, 'kg'), '用了 $r=6.0\\times10^{6}$ m 處的 $g$ 卻配上 $r=3.0\\times10^{6}$ m', '$g$ at $r=6.0\\times10^{6}$ m paired with $r=3.0\\times10^{6}$ m'),
     (u(gy * Ry / G, 'kg'), '漏了把 $r$ 平方', '$r$ not squared')], 'C',
    t(r'由線圖，Y 的半徑 $R=3.0\times10^{6}$ m，表面 $g=8.0$ N kg$^{-1}$。$M=\dfrac{gR^2}{G}=\dfrac{(8.0)(3.0\times10^{6})^2}{6.67\times10^{-11}}=<<M>>$ kg（用線上其他點，例如 $r=6.0\times10^{6}$ m、$g=2.0$ N kg$^{-1}$，結果相同）', M=sci(My)),
    t(r'From the graph, the radius of Y is $R=3.0\times10^{6}$ m and the surface $g=8.0$ N kg$^{-1}$. $M=\dfrac{gR^2}{G}=\dfrac{(8.0)(3.0\times10^{6})^2}{6.67\times10^{-11}}=<<M>>$ kg (any other point on the curve, e.g. $r=6.0\times10^{6}$ m, $g=2.0$ N kg$^{-1}$, gives the same result)', M=sci(My)),
    fig_zh=gfig('zh'), fig_en=gfig('en')))

# F13 中：行星密度
g13, R13 = 11.2, 7.2e6
rho = 3 * g13 / (4 * PI * G * R13)
Q.append(mc(2, T,
    r'某行星可視為均勻球體，半徑為 $7.2\times10^{6}$ m，表面的引力場強度為 11.2 N kg$^{-1}$。該行星的平均密度是多少？' + GZ,
    r'A planet may be regarded as a uniform sphere of radius $7.2\times10^{6}$ m. The gravitational field strength at its surface is 11.2 N kg$^{-1}$. What is the average density of the planet?' + GE,
    u(rho, r'kg m$^{-3}$'),
    [(u(g13 / (PI * G * R13), r'kg m$^{-3}$'), '球體體積漏了 $\\dfrac{4}{3}$', 'the factor $\\dfrac{4}{3}$ in the volume of a sphere is missed'),
     (u(g13 / (4 * PI * G), r'kg m$^{-3}$'), '把表面面積 $4\\pi R^2$ 當作體積', 'the surface area $4\\pi R^2$ is used as the volume'),
     (u(3 * g13 / (4 * PI * G * R13 ** 2), r'kg m$^{-3}$'), '求質量時漏了把 $R$ 平方', '$R$ not squared when finding the mass')], 'A',
    t(r'$M=\dfrac{gR^2}{G}$；$\rho=\dfrac{M}{\frac{4}{3}\pi R^3}=\dfrac{3g}{4\pi GR}=\dfrac{3(11.2)}{4\pi(6.67\times10^{-11})(7.2\times10^{6})}=<<d>>$ kg m$^{-3}$', d=sci(rho)),
    t(r'$M=\dfrac{gR^2}{G}$; $\rho=\dfrac{M}{\frac{4}{3}\pi R^3}=\dfrac{3g}{4\pi GR}=\dfrac{3(11.2)}{4\pi(6.67\times10^{-11})(7.2\times10^{6})}=<<d>>$ kg m$^{-3}$', d=sci(rho))))

# F15 中：穀神星上的自由落體
Mc, Rc, hc = 9.39e20, 4.70e5, 2.0
gc = G * Mc / Rc ** 2
tc = math.sqrt(2 * hc / gc)
Q.append(mc(2, T,
    r'穀神星可視為質量 $9.39\times10^{20}$ kg、半徑 $4.70\times10^{5}$ m 的均勻球體，沒有大氣。在其表面上把一塊石從 2.0 m 高處由靜止釋放，石塊需時多久到達地面？' + GZ,
    r'Ceres may be regarded as a uniform sphere of mass $9.39\times10^{20}$ kg and radius $4.70\times10^{5}$ m, with no atmosphere. A stone is released from rest 2.0 m above its surface. How long does the stone take to reach the ground?' + GE,
    u(tc, 's'),
    [(u(math.sqrt(2 * hc / G0), 's'), '用了地球的 $g=9.81$ m s$^{-2}$', 'the Earth’s $g=9.81$ m s$^{-2}$ is used'),
     (u(math.sqrt(hc / gc), 's'), '漏了 $s=\\frac{1}{2}gt^2$ 中的 $\\frac{1}{2}$', 'the $\\frac{1}{2}$ in $s=\\frac{1}{2}gt^2$ is missed'),
     (u(2 * hc / gc, 's'), '漏了開方', 'the square root is missed')], 'D',
    t(r'$g=\dfrac{GM}{R^2}=\dfrac{(6.67\times10^{-11})(9.39\times10^{20})}{(4.70\times10^{5})^2}=<<g>>$ m s$^{-2}$；$2.0=\dfrac{1}{2}gt^2$，$t=\sqrt{\dfrac{2(2.0)}{<<g>>}}=<<t>>$ s', g=sf(gc), t=sf(tc)),
    t(r'$g=\dfrac{GM}{R^2}=\dfrac{(6.67\times10^{-11})(9.39\times10^{20})}{(4.70\times10^{5})^2}=<<g>>$ m s$^{-2}$; $2.0=\dfrac{1}{2}gt^2$, $t=\sqrt{\dfrac{2(2.0)}{<<g>>}}=<<t>>$ s', g=sf(gc), t=sf(tc))))

# F16 中：月球上空 580 km
gm0, Rm, hm = 1.62, 1.74e6, 5.80e5
g16 = gm0 * (Rm / (Rm + hm)) ** 2
Q.append(mc(2, T,
    r'月球表面的引力場強度為 1.62 N kg$^{-1}$，月球半徑為 $1.74\times10^{6}$ m。一部探測器在月球表面上空 580 km 處，該處的引力場強度是多少？',
    r'The gravitational field strength at the Moon’s surface is 1.62 N kg$^{-1}$ and the radius of the Moon is $1.74\times10^{6}$ m. A probe is 580 km above the Moon’s surface. What is the gravitational field strength there?',
    u(g16, NK),
    [(u(gm0 * (1 - hm / Rm), NK), '誤以為 $g$ 隨高度線性減少', '$g$ wrongly assumed to decrease linearly with height'),
     (u(gm0 * Rm / (Rm + hm), NK), '漏了平方', 'the ratio is not squared'),
     (u(gm0 * (Rm / hm) ** 2, NK), '把高度當作 $r$', 'the height is taken as $r$')], 'A',
    t(r'$r=1.74\times10^{6}+0.58\times10^{6}=2.32\times10^{6}$ m；$g=1.62\times\left(\dfrac{1.74}{2.32}\right)^2=<<g>>$ N kg$^{-1}$', g=sf(g16)),
    t(r'$r=1.74\times10^{6}+0.58\times10^{6}=2.32\times10^{6}$ m; $g=1.62\times\left(\dfrac{1.74}{2.32}\right)^2=<<g>>$ N kg$^{-1}$', g=sf(g16))))

# F17 中：高度 R 與 4R 的 g 比
Q.append(mc(2, T,
    r'A 點和 B 點分別位於地面上空高度 $R$ 和 $4R$ 處，$R$ 為地球半徑。A 點的引力場強度與 B 點的引力場強度之比 $g_A:g_B$ 是多少？',
    r'Points A and B are at heights $R$ and $4R$ above the Earth’s surface respectively, where $R$ is the radius of the Earth. What is the ratio $g_A:g_B$ of the gravitational field strengths at A and B?',
    '25 : 4',
    [('16 : 1', '把高度當作 $r$', 'heights taken as $r$'),
     ('5 : 2', '誤以為 $g\\propto\\dfrac{1}{r}$', 'wrongly taking $g\\propto\\dfrac{1}{r}$'),
     ('4 : 1', '把高度當作 $r$ 並誤以為 $g\\propto\\dfrac{1}{r}$', 'heights taken as $r$ with $g\\propto\\dfrac{1}{r}$')], 'C',
    r'$r_A=2R$，$r_B=5R$。$\dfrac{g_A}{g_B}=\left(\dfrac{r_B}{r_A}\right)^2=\left(\dfrac{5R}{2R}\right)^2=\dfrac{25}{4}$',
    r'$r_A=2R$ and $r_B=5R$. $\dfrac{g_A}{g_B}=\left(\dfrac{r_B}{r_A}\right)^2=\left(\dfrac{5R}{2R}\right)^2=\dfrac{25}{4}$'))

# F18 中：表列四個行星，哪個表面 g 最大（附表）
PL = [('W', 0.80, 0.95), ('X', 5.0, 2.0), ('Y', 15, 4.0), ('Z', 0.10, 0.30)]
gr = {k: m_ / r_ ** 2 for k, m_, r_ in PL}
assert max(gr, key=gr.get) == 'X'
tab18 = lambda L: fig_table(L, [({'zh': '行星', 'en': 'Planet'}, [p[0] for p in PL]),
                                ({'zh': r'質量 / $M_E$', 'en': r'Mass / $M_E$'}, [sf(p[1], 2) if p[1] < 10 else '15' for p in PL]),
                                ({'zh': r'半徑 / $R_E$', 'en': r'Radius / $R_E$'}, [sf(p[2], 2) for p in PL])], hw=2.4, cw=1.3)
Q.append(mc(2, T,
    r'下表列出四個行星的質量和半徑，$M_E$ 和 $R_E$ 分別為地球的質量和半徑。哪一個行星表面的引力場強度最大？',
    r'The table lists the masses and radii of four planets, where $M_E$ and $R_E$ are the mass and radius of the Earth respectively. Which planet has the largest gravitational field strength at its surface?',
    'X',
    [('W', None, None), ('Y', '質量最大，但半徑也最大；誤以為 $g\\propto\\dfrac{M}{R}$ 才會選 Y', 'largest mass but also largest radius; Y is chosen only if $g\\propto\\dfrac{M}{R}$ is wrongly used'),
     ('Z', '半徑最小，但質量太小', 'smallest radius but its mass is too small')], 'B',
    t(r'$g\propto\dfrac{M}{R^2}$：W：$<<w>>$；X：$<<x>>$；Y：$<<y>>$；Z：$<<z>>$（以 $g_E$ 為單位）。X 最大', w=sf(gr['W']), x=sf(gr['X']), y=sf(gr['Y']), z=sf(gr['Z'])),
    t(r'$g\propto\dfrac{M}{R^2}$: W: $<<w>>$; X: $<<x>>$; Y: $<<y>>$; Z: $<<z>>$ (in units of $g_E$). X is the largest', w=sf(gr['W']), x=sf(gr['X']), y=sf(gr['Y']), z=sf(gr['Z'])),
    fig_zh=tab18('zh'), fig_en=tab18('en')))

# F19 中：月球外側一點的合引力場強度（附圖）
dEM, mM = 3.84e8, 7.35e22
xb = 8.0e7
gE19 = GM / (dEM + xb) ** 2
gM19 = G * mM / xb ** 2
Q.append(mc(2, T,
    r'P 點位於地球與月球中心連線的延長線上，在月球的外側，與月心相距 $8.0\times10^{7}$ m，如圖所示。地心與月心相距 $3.84\times10^{8}$ m，月球質量為 $7.35\times10^{22}$ kg。P 點的合引力場強度是多少？' + GIVZ,
    r'Point P lies on the extension of the line joining the centres of the Earth and the Moon, on the far side of the Moon, $8.0\times10^{7}$ m from the Moon’s centre, as shown. The centres of the Earth and the Moon are $3.84\times10^{8}$ m apart and the mass of the Moon is $7.35\times10^{22}$ kg. What is the resultant gravitational field strength at P?' + GIVE,
    u(gE19 + gM19, NK),
    [(u(gE19 - gM19, NK), '誤以為兩個引力場方向相反而相減；在 P 點兩者都指向左方', 'the two fields wrongly subtracted; at P both point to the left'),
     (u(gE19, NK), '漏了月球的引力場', 'the Moon’s field is ignored'),
     (u(GM / xb ** 2 + G * mM / xb ** 2, NK), '地球的引力場也用了 $8.0\\times10^{7}$ m 作距離', '$8.0\\times10^{7}$ m wrongly used as the distance from the Earth too')], 'D',
    t(r'$g_E=\dfrac{(6.67\times10^{-11})(5.97\times10^{24})}{(4.64\times10^{8})^2}=<<a>>$ N kg$^{-1}$；$g_M=\dfrac{(6.67\times10^{-11})(7.35\times10^{22})}{(8.0\times10^{7})^2}=<<b>>$ N kg$^{-1}$。兩者都指向地球和月球的方向，合引力場強度 $=<<c>>$ N kg$^{-1}$', a=sci(gE19), b=sci(gM19), c=sci(gE19 + gM19)),
    t(r'$g_E=\dfrac{(6.67\times10^{-11})(5.97\times10^{24})}{(4.64\times10^{8})^2}=<<a>>$ N kg$^{-1}$; $g_M=\dfrac{(6.67\times10^{-11})(7.35\times10^{22})}{(8.0\times10^{7})^2}=<<b>>$ N kg$^{-1}$. Both point towards the Moon and the Earth, so the resultant field strength $=<<c>>$ N kg$^{-1}$', a=sci(gE19), b=sci(gM19), c=sci(gE19 + gM19)),
    **{('fig_' + L): fig_line(L, [(0, 0.75, LAB[L]['earth']), (5.6, 0.3, LAB[L]['moon'])], [(7.0, 'P')],
                              [(5.6, 7.0, -0.75, r'$8.0\times10^{7}$ m'), (0, 5.6, -1.45, r'$3.84\times10^{8}$ m')]) for L in ('zh', 'en')}))

# F20 中：g 減至三分之一的高度
h20 = (math.sqrt(3) - 1) * RE
Q.append(mc(2, T,
    r'在離地面多高處，地球的引力場強度是地球表面的 $\dfrac{1}{3}$？（地球半徑 $=6.37\times10^{6}$ m）',
    r'At what height above the Earth’s surface is the Earth’s gravitational field strength $\dfrac{1}{3}$ of that at the surface? (Radius of the Earth $=6.37\times10^{6}$ m)',
    u(h20, 'm'),
    [(u(2 / 3 * RE, 'm'), '誤以為 $g$ 隨高度線性減少', '$g$ wrongly assumed to decrease linearly with height'),
     (u(2 * RE, 'm'), '漏了開方：$g$ 減至 $\\dfrac{1}{3}$ 時 $r$ 不是變為 3 倍', 'square root missed: $r$ does not become 3 times when $g$ falls to $\\dfrac{1}{3}$'),
     (u(math.sqrt(3) * RE, 'm'), '這是與地心的距離，不是高度', 'this is the distance from the centre, not the height')], 'A',
    t(r'$\left(\dfrac{R}{r}\right)^2=\dfrac{1}{3}$，$r=\sqrt{3}R$；高度 $=(\sqrt{3}-1)R=<<h>>$ m', h=sci(h20)),
    t(r'$\left(\dfrac{R}{r}\right)^2=\dfrac{1}{3}$, $r=\sqrt{3}R$; height $=(\sqrt{3}-1)R=<<h>>$ m', h=sci(h20))))

# F22 中：離地面 2500 km（用 g0 和 R）
h22 = 2.5e6
g22 = G0 * (RE / (RE + h22)) ** 2
Q.append(mc(2, T,
    r'一顆氣象衞星在離地面 2500 km 處。該處的引力場強度是多少？' + G0Z,
    r'A weather satellite is 2500 km above the Earth’s surface. What is the gravitational field strength there?' + G0E,
    u(g22, NK),
    [(u(G0 * RE / (RE + h22), NK), '漏了平方', 'the ratio is not squared'),
     (u(G0 * (RE / h22) ** 2, NK), '把高度當作 $r$', 'the height is taken as $r$'),
     (u(G0 * (1 - h22 / RE), NK), '誤以為 $g$ 隨高度線性減少', '$g$ wrongly assumed to decrease linearly with height')], 'B',
    t(r'$r=6.37\times10^{6}+2.50\times10^{6}=8.87\times10^{6}$ m；$g=9.81\times\left(\dfrac{6.37}{8.87}\right)^2=<<g>>$ N kg$^{-1}$', g=sf(g22)),
    t(r'$r=6.37\times10^{6}+2.50\times10^{6}=8.87\times10^{6}$ m; $g=9.81\times\left(\dfrac{6.37}{8.87}\right)^2=<<g>>$ N kg$^{-1}$', g=sf(g22))))

# F24 中：着陸器的重量求行星質量
m24, W24, R24 = 120.0, 450.0, 2.5e6
g24 = W24 / m24
M24 = g24 * R24 ** 2 / G
Q.append(mc(2, T,
    r'一部質量為 120 kg 的着陸器降落在某行星的表面，它在該處所受的重量為 450 N。該行星的半徑為 $2.5\times10^{6}$ m。該行星的質量是多少？' + GZ,
    r'A lander of mass 120 kg lands on the surface of a planet, where its weight is 450 N. The radius of the planet is $2.5\times10^{6}$ m. What is the mass of the planet?' + GE,
    u(M24, 'kg'),
    [(u(W24 * R24 ** 2 / G, 'kg'), '用了重量 450 N 而非 $g=\\dfrac{W}{m}$', 'the weight 450 N is used instead of $g=\\dfrac{W}{m}$'),
     (u(g24 * R24 / G, 'kg'), '漏了把半徑平方', 'the radius is not squared'),
     (u(R24 ** 2 / (g24 * G), 'kg'), '把 $g$ 放在分母', '$g$ put in the denominator')], 'D',
    t(r'$g=\dfrac{W}{m}=\dfrac{450}{120}=3.75$ N kg$^{-1}$；$M=\dfrac{gR^2}{G}=\dfrac{(3.75)(2.5\times10^{6})^2}{6.67\times10^{-11}}=<<M>>$ kg', M=sci(M24)),
    t(r'$g=\dfrac{W}{m}=\dfrac{450}{120}=3.75$ N kg$^{-1}$; $M=\dfrac{gR^2}{G}=\dfrac{(3.75)(2.5\times10^{6})^2}{6.67\times10^{-11}}=<<M>>$ kg', M=sci(M24))))

# F25 中：g 對 1/r² 線圖的斜率（附圖）
grad = 8.0e13
M25 = grad / G
XL25 = {'zh': r'$\dfrac{1}{r^2}$ / $10^{-14}$ m$^{-2}$', 'en': r'$\dfrac{1}{r^2}$ / $10^{-14}$ m$^{-2}$'}
gfig25 = lambda L: fig_graph(L, 5, 4.5, 0.5, 0.5, 1.1, 1.1, XL25, YL, range(0, 6), range(0, 5), line=((0, 0), (5, 4.0)), pts=[(1, 0.8), (2.5, 2.0), (4, 3.2)])
Q.append(mc(2, T,
    r'一部探測器在不同位置量度某行星的引力場強度 $g$，並繪出 $g$ 對 $\dfrac{1}{r^2}$ 的線圖如下，$r$ 為探測器與行星中心的距離。該行星的質量是多少？' + GZ,
    r'A probe measures the gravitational field strength $g$ of a planet at different positions and plots $g$ against $\dfrac{1}{r^2}$ as shown, where $r$ is the distance of the probe from the centre of the planet. What is the mass of the planet?' + GE,
    u(M25, 'kg'),
    [(u(0.8 / G, 'kg'), '斜率漏了橫軸的 $10^{-14}$', 'the $10^{-14}$ on the horizontal axis is missed in the gradient'),
     (u(grad * G, 'kg'), '斜率乘以 $G$ 而非除以 $G$', 'gradient multiplied by $G$ instead of divided'),
     (u(1 / grad / G, 'kg'), '把斜率倒轉（$\\dfrac{1}{r^2}$ 除以 $g$）', 'gradient inverted ($\\dfrac{1}{r^2}$ divided by $g$)')], 'A',
    t(r'$g=GM\times\dfrac{1}{r^2}$，斜率 $=GM=\dfrac{4.0-0}{(5.0-0)\times10^{-14}}=8.0\times10^{13}$ N m$^2$ kg$^{-1}$；$M=\dfrac{8.0\times10^{13}}{6.67\times10^{-11}}=<<M>>$ kg', M=sci(M25)),
    t(r'$g=GM\times\dfrac{1}{r^2}$, gradient $=GM=\dfrac{4.0-0}{(5.0-0)\times10^{-14}}=8.0\times10^{13}$ N m$^2$ kg$^{-1}$; $M=\dfrac{8.0\times10^{13}}{6.67\times10^{-11}}=<<M>>$ kg', M=sci(M25)),
    fig_zh=gfig25('zh'), fig_en=gfig25('en')))

# F26 中：題目給直徑
D26, M26 = 1.20e7, 4.8e24
g26 = G * M26 / (D26 / 2) ** 2
Q.append(mc(2, T,
    r'某行星的直徑為 $1.20\times10^{7}$ m，質量為 $4.8\times10^{24}$ kg。該行星表面的引力場強度是多少？' + GZ,
    r'A planet has a diameter of $1.20\times10^{7}$ m and a mass of $4.8\times10^{24}$ kg. What is the gravitational field strength at its surface?' + GE,
    u(g26, NK),
    [(u(G * M26 / D26 ** 2, NK), '把直徑當作半徑', 'the diameter is taken as the radius'),
     (u(G * M26 / (D26 / 4) ** 2, NK), '把直徑除以 4 作半徑', 'the diameter divided by 4 to give the radius'),
     (u(G * M26 / (D26 / 2), NK), '漏了把半徑平方', 'the radius is not squared')], 'C',
    t(r'$R=\dfrac{1.20\times10^{7}}{2}=6.0\times10^{6}$ m；$g=\dfrac{(6.67\times10^{-11})(4.8\times10^{24})}{(6.0\times10^{6})^2}=<<g>>$ N kg$^{-1}$', g=sf(g26)),
    t(r'$R=\dfrac{1.20\times10^{7}}{2}=6.0\times10^{6}$ m; $g=\dfrac{(6.67\times10^{-11})(4.8\times10^{24})}{(6.0\times10^{6})^2}=<<g>>$ N kg$^{-1}$', g=sf(g26))))

# F27 中：質量相同、半徑較大的行星（判斷題）
Q.append(mc(2, T,
    r'行星 P 的質量與地球相同，但半徑比地球大。下列哪些敘述正確？\\(1) P 表面的引力場強度比地球表面的小。\\(2) 在與 P 中心相距 $10R_E$ 處的引力場強度，等於在與地心相距 $10R_E$ 處的引力場強度（$R_E$ 為地球半徑）。\\(3) 一個 1 kg 物體在 P 表面的重量與在地球表面的相同。',
    r'Planet P has the same mass as the Earth but a larger radius. Which of the following statements are correct?\\(1) The gravitational field strength at the surface of P is smaller than that at the Earth’s surface.\\(2) The gravitational field strength at a distance $10R_E$ from the centre of P equals that at a distance $10R_E$ from the centre of the Earth, where $R_E$ is the radius of the Earth.\\(3) A 1 kg object has the same weight on the surface of P as on the Earth’s surface.',
    st('12'), [W(st('1')), W(st('13')), W(st('23'))], 'B',
    r'(1) 正確：$g=\dfrac{GM}{R^2}$，$M$ 相同而 $R$ 較大，$g$ 較小。(2) 正確：在行星以外，$g=\dfrac{GM}{r^2}$ 只取決於 $M$ 和 $r$。(3) 錯：重量 $=mg$，P 表面的 $g$ 較小，重量較小',
    r'(1) Correct: $g=\dfrac{GM}{R^2}$; same $M$ but larger $R$ gives a smaller $g$. (2) Correct: outside a planet, $g=\dfrac{GM}{r^2}$ depends only on $M$ and $r$. (3) Wrong: weight $=mg$ and $g$ is smaller on P, so the weight is smaller'))

# F28 中：流星體在高度 4R 處的加速度
a28 = G0 / 25
Q.append(mc(2, T,
    r'一塊流星體在離地面高度 $4R$ 處向地球下墜（$R$ 為地球半徑），只受地球的引力作用。它在該處的加速度是多少？（地球表面的引力場強度 $=9.81$ N kg$^{-1}$）',
    r'A meteoroid is falling towards the Earth at a height of $4R$ above the ground, where $R$ is the radius of the Earth. Only the Earth’s gravity acts on it. What is its acceleration at that position? (Gravitational field strength at the Earth’s surface $=9.81$ N kg$^{-1}$.)',
    u(a28, r'm s$^{-2}$'),
    [(u(G0 / 16, r'm s$^{-2}$'), '把 $4R$ 當作與地心的距離', '$4R$ taken as the distance from the Earth’s centre'),
     (u(G0 / 5, r'm s$^{-2}$'), '誤以為 $g\\propto\\dfrac{1}{r}$', 'wrongly taking $g\\propto\\dfrac{1}{r}$'),
     (u(G0, r'm s$^{-2}$'), '誤以為自由下墜的加速度總是 9.81 m s$^{-2}$', 'wrongly thinking the acceleration of free fall is always 9.81 m s$^{-2}$')], 'D',
    t(r'只受引力作用時，加速度 $=$ 該處的引力場強度。$r=5R$，$a=g=\dfrac{9.81}{5^2}=<<a>>$ m s$^{-2}$', a=sf(a28)),
    t(r'With only gravity acting, the acceleration equals the field strength there. $r=5R$, $a=g=\dfrac{9.81}{5^2}=<<a>>$ m s$^{-2}$', a=sf(a28))))

# ---------------- 引力場強度 MC 難題 ----------------
# H1 難：零引力場點求質量比
Q.append(mc(3, T,
    r'行星 P 與其衞星 Q 的中心相距 $d$。在兩者中心連線上、與 P 中心相距 $0.80d$ 的一點，合引力場強度為零。P 的質量與 Q 的質量之比是多少？',
    r'The centres of planet P and its moon Q are a distance $d$ apart. At a point on the line joining their centres, $0.80d$ from the centre of P, the resultant gravitational field strength is zero. What is the ratio of the mass of P to the mass of Q?',
    '16 : 1',
    [('4 : 1', '漏了平方：$\\dfrac{0.80}{0.20}=4$', 'square missed: $\\dfrac{0.80}{0.20}=4$'),
     ('1 : 16', '比例倒轉：零點應較接近質量較小的天體', 'ratio inverted: the zero point is nearer the smaller mass'),
     ('64 : 1', '誤用立方', 'cube wrongly used')], 'B',
    r'$\dfrac{GM_P}{(0.80d)^2}=\dfrac{GM_Q}{(0.20d)^2}$，$\dfrac{M_P}{M_Q}=\left(\dfrac{0.80}{0.20}\right)^2=16$',
    r'$\dfrac{GM_P}{(0.80d)^2}=\dfrac{GM_Q}{(0.20d)^2}$, so $\dfrac{M_P}{M_Q}=\left(\dfrac{0.80}{0.20}\right)^2=16$'))

# H2 難：g 比地面少 1% 的高度
h2 = RE * (1 / math.sqrt(0.99) - 1)
Q.append(mc(3, T,
    r'在離地面多高處，地球的引力場強度比地面的少 1%？（地球半徑 $=6.37\times10^{6}$ m）',
    r'At what height above the ground is the Earth’s gravitational field strength 1% less than that at the ground? (Radius of the Earth $=6.37\times10^{6}$ m)',
    sf(h2 / 1e3) + ' km',
    [(sf(0.01 * RE / 1e3) + ' km', '誤以為 $g$ 隨高度線性減少', '$g$ wrongly assumed to decrease linearly with height'),
     (sf(RE * (1 / 0.99 - 1) / 1e3) + ' km', '漏了開方', 'the square root is missed'),
     (sf(h2 / 1e4) + ' km', 'm 換算成 km 時出錯', 'error in converting m to km')], 'C',
    t(r'$\left(\dfrac{R}{R+h}\right)^2=0.99$，$R+h=\dfrac{R}{\sqrt{0.99}}$，$h=6.37\times10^{6}\times\left(\dfrac{1}{\sqrt{0.99}}-1\right)=<<h>>$ m $=<<k>>$ km', h=sci(h2), k=sf(h2 / 1e3)),
    t(r'$\left(\dfrac{R}{R+h}\right)^2=0.99$, $R+h=\dfrac{R}{\sqrt{0.99}}$, $h=6.37\times10^{6}\times\left(\dfrac{1}{\sqrt{0.99}}-1\right)=<<h>>$ m $=<<k>>$ km', h=sci(h2), k=sf(h2 / 1e3))))

# H3 難：同密度，質量 8 倍
Q.append(mc(3, T,
    r'兩個行星 A 和 B 的平均密度相同，A 的質量是 B 的 8 倍。兩者表面的引力場強度之比 $g_A:g_B$ 是多少？',
    r'Two planets A and B have the same average density, and the mass of A is 8 times that of B. What is the ratio $g_A:g_B$ of the gravitational field strengths at their surfaces?',
    '2 : 1',
    [('8 : 1', '誤以為半徑相同', 'the radii wrongly assumed equal'),
     ('4 : 1', '誤以為 $R_A=2R_B$ 後 $g\\propto R^2$', '$g\\propto R^2$ wrongly used after finding $R_A=2R_B$'),
     ('1 : 2', '比例倒轉', 'ratio inverted')], 'B',
    r'密度相同，$M\propto R^3$，所以 $R_A=2R_B$。$\dfrac{g_A}{g_B}=\dfrac{M_A}{M_B}\times\left(\dfrac{R_B}{R_A}\right)^2=8\times\dfrac{1}{4}=2$（亦可用 $g=\dfrac{4}{3}\pi G\rho R\propto R$）',
    r'Same density, so $M\propto R^3$ and $R_A=2R_B$. $\dfrac{g_A}{g_B}=\dfrac{M_A}{M_B}\times\left(\dfrac{R_B}{R_A}\right)^2=8\times\dfrac{1}{4}=2$ (or use $g=\dfrac{4}{3}\pi G\rho R\propto R$)'))

# H4 難：由 g 降至 1/4 的高度求半徑及質量
h4, gs4 = 3.0e6, 6.0
R4 = h4
M4 = gs4 * R4 ** 2 / G
Q.append(mc(3, T,
    r'某行星表面的引力場強度為 6.0 N kg$^{-1}$。在離其表面 $3.0\times10^{6}$ m 高處，引力場強度是表面的 $\dfrac{1}{4}$。該行星的質量是多少？' + GZ,
    r'The gravitational field strength at the surface of a planet is 6.0 N kg$^{-1}$. At a height of $3.0\times10^{6}$ m above its surface, the field strength is $\dfrac{1}{4}$ of that at the surface. What is the mass of the planet?' + GE,
    u(M4, 'kg'),
    [(u(gs4 * (R4 / 3) ** 2 / G, 'kg'), '誤以為 $g\\propto\\dfrac{1}{r}$，得 $R+h=4R$，$R=1.0\\times10^{6}$ m', '$g\\propto\\dfrac{1}{r}$ wrongly used, giving $R+h=4R$ and $R=1.0\\times10^{6}$ m'),
     (u(gs4 * (2 * R4) ** 2 / G, 'kg'), '用了 $r=6.0\\times10^{6}$ m（高處與中心的距離）配上表面的 $g$', '$r=6.0\\times10^{6}$ m (distance of the high point from the centre) paired with the surface $g$'),
     (u(gs4 * R4 / G, 'kg'), '漏了把半徑平方', 'the radius is not squared')], 'D',
    t(r'$\left(\dfrac{R+h}{R}\right)^2=4$，$R+h=2R$，$R=h=3.0\times10^{6}$ m；$M=\dfrac{gR^2}{G}=\dfrac{(6.0)(3.0\times10^{6})^2}{6.67\times10^{-11}}=<<M>>$ kg', M=sci(M4)),
    t(r'$\left(\dfrac{R+h}{R}\right)^2=4$, $R+h=2R$, $R=h=3.0\times10^{6}$ m; $M=\dfrac{gR^2}{G}=\dfrac{(6.0)(3.0\times10^{6})^2}{6.67\times10^{-11}}=<<M>>$ kg', M=sci(M4))))

# H5 難：兩個高度的 g 求行星半徑
k5 = math.sqrt(6.0 / 4.0)
R5 = (2.0e6 - k5 * 1.0e6) / (k5 - 1)
Q.append(mc(3, T,
    r'一部探測器在某行星表面上空 $1.0\times10^{6}$ m 處測得的引力場強度為 6.0 N kg$^{-1}$，在 $2.0\times10^{6}$ m 處測得 4.0 N kg$^{-1}$。該行星的半徑是多少？',
    r'A probe measures a gravitational field strength of 6.0 N kg$^{-1}$ at $1.0\times10^{6}$ m above the surface of a planet and 4.0 N kg$^{-1}$ at $2.0\times10^{6}$ m above the surface. What is the radius of the planet?',
    u(R5, 'm'),
    [(u(1.0e6, 'm'), '誤以為 $g\\propto\\dfrac{1}{r}$：$\\dfrac{R+2.0}{R+1.0}=1.5$', 'wrongly taking $g\\propto\\dfrac{1}{r}$: $\\dfrac{R+2.0}{R+1.0}=1.5$'),
     (u(R5 + 1.0e6, 'm'), '這是第一個位置與中心的距離', 'this is the distance of the first position from the centre'),
     (u(R5 + 2.0e6, 'm'), '這是第二個位置與中心的距離', 'this is the distance of the second position from the centre')], 'D',
    t(r'$\dfrac{6.0}{4.0}=\left(\dfrac{R+2.0\times10^{6}}{R+1.0\times10^{6}}\right)^2$，$\dfrac{R+2.0\times10^{6}}{R+1.0\times10^{6}}=\sqrt{1.5}=<<k>>$；$R=\dfrac{2.0\times10^{6}-<<k>>\times10^{6}}{<<k>>-1}=<<R>>$ m', k=sf(k5, 4), R=sci(R5)),
    t(r'$\dfrac{6.0}{4.0}=\left(\dfrac{R+2.0\times10^{6}}{R+1.0\times10^{6}}\right)^2$, $\dfrac{R+2.0\times10^{6}}{R+1.0\times10^{6}}=\sqrt{1.5}=<<k>>$; $R=\dfrac{2.0\times10^{6}-<<k>>\times10^{6}}{<<k>>-1}=<<R>>$ m', k=sf(k5, 4), R=sci(R5))))
assert abs(R5 - 3.4495e6) < 1e3

# H6 難：半徑 2R、表面 g 相同（判斷題）
Q.append(mc(3, T,
    r'行星 X 的半徑是地球半徑 $R$ 的 2 倍，而 X 表面的引力場強度與地球表面的相同，均為 $g_0$。兩者都可視為均勻球體。下列哪些敘述正確？\\(1) X 的質量是地球的 4 倍。\\(2) 在 X 表面上空高度 $R$ 處，引力場強度為 $\dfrac{4}{9}g_0$。\\(3) X 的平均密度是地球的一半。',
    r'The radius of planet X is 2 times the Earth’s radius $R$, and the gravitational field strength at the surface of X is the same as that at the Earth’s surface, $g_0$. Both may be regarded as uniform spheres. Which of the following statements are correct?\\(1) The mass of X is 4 times that of the Earth.\\(2) At a height $R$ above the surface of X, the gravitational field strength is $\dfrac{4}{9}g_0$.\\(3) The average density of X is half that of the Earth.',
    st('123'), [W(st('12')), W(st('13')), W(st('23'))], 'B',
    r'(1) 正確：$g=\dfrac{GM}{R^2}$ 相同，$M\propto R^2$，$M_X=4M$。(2) 正確：該處與 X 中心相距 $3R$，$g=\dfrac{G(4M)}{(3R)^2}=\dfrac{4}{9}\cdot\dfrac{GM}{R^2}=\dfrac{4}{9}g_0$。(3) 正確：體積是 8 倍，$\rho_X=\dfrac{4}{8}\rho=\dfrac{\rho}{2}$',
    r'(1) Correct: same $g=\dfrac{GM}{R^2}$ means $M\propto R^2$, so $M_X=4M$. (2) Correct: the point is $3R$ from the centre of X, $g=\dfrac{G(4M)}{(3R)^2}=\dfrac{4}{9}\cdot\dfrac{GM}{R^2}=\dfrac{4}{9}g_0$. (3) Correct: the volume is 8 times, so $\rho_X=\dfrac{4}{8}\rho=\dfrac{\rho}{2}$'))

# H7 難：g 比及半徑比求質量比
Q.append(mc(3, T,
    r'行星 A 表面的引力場強度是行星 B 表面的 2 倍，A 的半徑是 B 的 3 倍。A 的質量是 B 的多少倍？',
    r'The gravitational field strength at the surface of planet A is 2 times that at the surface of planet B, and the radius of A is 3 times that of B. How many times the mass of B is the mass of A?',
    '18',
    [('6', '漏了把半徑比平方', 'the radius ratio is not squared'),
     ('4.5', '把半徑比的平方放在分子、$g$ 比放在分母', 'the ratios placed upside down'),
     ('54', '誤用半徑的立方', 'the cube of the radius ratio wrongly used')], 'C',
    r'$M=\dfrac{gR^2}{G}$：$\dfrac{M_A}{M_B}=\dfrac{g_A}{g_B}\times\left(\dfrac{R_A}{R_B}\right)^2=2\times3^2=18$',
    r'$M=\dfrac{gR^2}{G}$: $\dfrac{M_A}{M_B}=\dfrac{g_A}{g_B}\times\left(\dfrac{R_A}{R_B}\right)^2=2\times3^2=18$'))

# =====================================================================
# 牛頓萬有引力定律 SQ（10）
# =====================================================================
T = 'law'

# LS1 易：博物館的兩個大鋼球（附圖）
m, rr, gap = 500.0, 0.25, 0.10
r = 2 * rr + gap
F = G * m * m / r ** 2
Wt = m * G0
Q.append(SQ(1, T,
    r'博物館展出兩個相同的均勻實心鋼球，每個質量為 500 kg、半徑為 0.25 m。兩球放在水平地面上，表面最接近之處相距 0.10 m，如圖 1 所示。' + r'（$G=6.67\times10^{-11}$ N m$^2$ kg$^{-2}$；$g=9.81$ N kg$^{-1}$）',
    r'Two identical uniform solid steel spheres, each of mass 500 kg and radius 0.25 m, are displayed in a museum. They rest on a horizontal floor with the closest distance between their surfaces being 0.10 m, as shown in Figure 1. ($G=6.67\times10^{-11}$ N m$^2$ kg$^{-2}$; $g=9.81$ N kg$^{-1}$)',
    [P(1, 1, r'計算 $F=\dfrac{Gm_1m_2}{r^2}$ 中的 $r$ 應取多少。', r'Find the value of $r$ to be used in $F=\dfrac{Gm_1m_2}{r^2}$.',
       r'$r=0.25+0.10+0.25=0.60$ m（球心之間的距離）', r'$r=0.25+0.10+0.25=0.60$ m (distance between the centres)', '1A'),
     P(2, 2, r'計算兩球之間的引力。', r'Calculate the gravitational force between the two spheres.',
       t(r'$F=\dfrac{(6.67\times10^{-11})(500)(500)}{0.60^2}$ \quad 1M\\ $=<<F>>$ N \quad 1A', F=sci(F)),
       t(r'$F=\dfrac{(6.67\times10^{-11})(500)(500)}{0.60^2}$ \quad 1M\\ $=<<F>>$ N \quad 1A', F=sci(F)), '1M+1A'),
     P(2, 3, r'把 (b) 的答案與一個鋼球的重量比較，並解釋為何兩球不會互相移近。', r'Compare your answer in (b) with the weight of one sphere, and explain why the spheres do not move towards each other.',
       t(r'重量 $=500\times9.81=<<W>>$ N，引力只有重量的約 $<<k>>$ 倍，極小 \quad 1\\ 地面對鋼球的靜摩擦力足以抵消這個極小的引力，所以鋼球保持靜止 \quad 1', W=sf(Wt), k=Em(F / Wt, 2)),
       t(r'Weight $=500\times9.81=<<W>>$ N; the gravitational force is only about $<<k>>$ times the weight, which is extremely small \quad 1\\ Static friction from the floor easily balances this tiny force, so the spheres stay at rest \quad 1', W=sf(Wt), k=Em(F / Wt, 2)), '1+1')],
    cap_zh='圖 1', cap_en='Figure 1', **figs(fig_spheres, 1.0, 1.0, 0.6, '500 kg', '500 kg', '0.25 m', '0.25 m', '0.10 m')))

# LS2 易：探測器所受引力隨距離（附表）
F0 = 4500.0
rows2 = lambda L: fig_table(L, [({'zh': r'與地心的距離 $r$', 'en': r'distance $r$ from centre'}, ['$R$', '$2R$', '$3R$', '$4R$']),
                                ({'zh': r'引力 $F$ / N', 'en': r'force $F$ / N'}, ['4500', '1125', '?', '281'])], hw=3.6, cw=1.3)
Q.append(SQ(1, T,
    r'一部探測器由地面升空。下表列出它在不同位置所受的地球引力 $F$，$r$ 為探測器與地心的距離，$R$ 為地球半徑。',
    r'A probe is launched from the ground. The table shows the gravitational force $F$ from the Earth on the probe at different positions, where $r$ is the distance of the probe from the centre of the Earth and $R$ is the radius of the Earth.',
    [P(2, 2, r'利用 $r=R$ 和 $r=2R$ 的數據，說明 $F\propto\dfrac{1}{r^2}$。', r'Using the data for $r=R$ and $r=2R$, show that $F\propto\dfrac{1}{r^2}$.',
       r'$r$ 加倍，$F$ 由 4500 N 減至 1125 N，即變為 $\dfrac{1}{4}=\dfrac{1}{2^2}$ \quad 1\\ （或 $Fr^2=4500R^2=1125(2R)^2$，兩者相等）所以 $F\propto\dfrac{1}{r^2}$ \quad 1',
       r'When $r$ doubles, $F$ drops from 4500 N to 1125 N, i.e. to $\dfrac{1}{4}=\dfrac{1}{2^2}$ \quad 1\\ (or $Fr^2=4500R^2=1125(2R)^2$, which are equal), so $F\propto\dfrac{1}{r^2}$ \quad 1', '1+1'),
     P(2, 2, r'求表中 $r=3R$ 時的 $F$。', r'Find $F$ when $r=3R$ in the table.',
       r'$F=4500\times\left(\dfrac{1}{3}\right)^2$ \quad 1M\\ $=500$ N \quad 1A', r'$F=4500\times\left(\dfrac{1}{3}\right)^2$ \quad 1M\\ $=500$ N \quad 1A', '1M+1A'),
     P(1, 2, r'探測器到達離地面高度 $5R$ 處時，所受的地球引力是多少？', r'What is the gravitational force from the Earth on the probe when it reaches a height of $5R$ above the ground?',
       r'$r=6R$，$F=\dfrac{4500}{36}=125$ N \quad 1A', r'$r=6R$, $F=\dfrac{4500}{36}=125$ N \quad 1A', '1A')],
    fig_zh=rows2('zh'), fig_en=rows2('en')))

# LS3 易：太陽與木星
Ms, MJ, dJ = 1.99e30, 1.90e27, 7.78e11
FJ = G * Ms * MJ / dJ ** 2
Q.append(SQ(1, T,
    r'木星的質量為 $1.90\times10^{27}$ kg，太陽的質量為 $1.99\times10^{30}$ kg，兩者中心相距 $7.78\times10^{11}$ m。' + GZ,
    r'The mass of Jupiter is $1.90\times10^{27}$ kg and the mass of the Sun is $1.99\times10^{30}$ kg. Their centres are $7.78\times10^{11}$ m apart.' + GE,
    [P(2, 2, r'計算太陽對木星的引力。', r'Calculate the gravitational force of the Sun on Jupiter.',
       t(r'$F=\dfrac{(6.67\times10^{-11})(1.99\times10^{30})(1.90\times10^{27})}{(7.78\times10^{11})^2}$ \quad 1M\\ $=<<F>>$ N \quad 1A', F=sci(FJ)),
       t(r'$F=\dfrac{(6.67\times10^{-11})(1.99\times10^{30})(1.90\times10^{27})}{(7.78\times10^{11})^2}$ \quad 1M\\ $=<<F>>$ N \quad 1A', F=sci(FJ)), '1M+1A'),
     P(1, 1, r'寫出木星對太陽的引力的大小和方向。', r'State the magnitude and direction of the gravitational force of Jupiter on the Sun.',
       t(r'$<<F>>$ N，由太陽指向木星（牛頓第三定律）\quad 1A', F=sci(FJ)), t(r'$<<F>>$ N, from the Sun towards Jupiter (Newton’s third law) \quad 1A', F=sci(FJ)), '1A'),
     P(2, 3, r'分別計算這個力令木星和太陽產生的加速度，並由此解釋為何我們通常說「木星繞太陽運行」。', r'Calculate the accelerations that this force produces on Jupiter and on the Sun, and hence explain why we usually say that Jupiter orbits the Sun.',
       t(r'$a_J=\dfrac{F}{M_J}=<<a>>$ m s$^{-2}$；$a_S=\dfrac{F}{M_S}=<<b>>$ m s$^{-2}$ \quad 1\\ 兩者受力相等，但太陽的質量大得多，加速度小得多，位置幾乎不變，所以看來是木星繞太陽運行 \quad 1', a=sci(FJ / MJ), b=sci(FJ / Ms)),
       t(r'$a_J=\dfrac{F}{M_J}=<<a>>$ m s$^{-2}$; $a_S=\dfrac{F}{M_S}=<<b>>$ m s$^{-2}$ \quad 1\\ The forces are equal, but the Sun’s mass is much larger, so its acceleration is much smaller and it hardly moves; hence Jupiter appears to orbit the Sun \quad 1', a=sci(FJ / MJ), b=sci(FJ / Ms)), '1+1')]))

# LS4 中：衞星高度當作 r 的錯誤（附圖）
h4, m4 = 3.5e6, 600.0
r4 = RE + h4
F4 = G * ME * m4 / r4 ** 2
Fw = G * ME * m4 / h4 ** 2
Q.append(SQ(2, T,
    r'一顆質量為 600 kg 的衞星在離地面高度 $3.50\times10^{6}$ m 處，如圖 1 所示。' + GIVZ,
    r'A satellite of mass 600 kg is at a height of $3.50\times10^{6}$ m above the Earth’s surface, as shown in Figure 1.' + GIVE,
    [P(1, 1, r'求衞星與地心的距離。', r'Find the distance of the satellite from the centre of the Earth.',
       r'$r=6.37\times10^{6}+3.50\times10^{6}=9.87\times10^{6}$ m \quad 1A', r'$r=6.37\times10^{6}+3.50\times10^{6}=9.87\times10^{6}$ m \quad 1A', '1A'),
     P(2, 2, r'計算地球對衞星的引力。', r'Calculate the gravitational force of the Earth on the satellite.',
       t(r'$F=\dfrac{(6.67\times10^{-11})(5.97\times10^{24})(600)}{(9.87\times10^{6})^2}$ \quad 1M\\ $=<<F>>$ N \quad 1A', F=sf(F4)),
       t(r'$F=\dfrac{(6.67\times10^{-11})(5.97\times10^{24})(600)}{(9.87\times10^{6})^2}$ \quad 1M\\ $=<<F>>$ N \quad 1A', F=sf(F4)), '1M+1A'),
     P(2, 3, r'一名學生以 $r=3.50\times10^{6}$ m 計算，得出的引力是正確值的多少倍？解釋他的錯誤。', r'A student uses $r=3.50\times10^{6}$ m in the calculation. How many times the correct value is his answer? Explain his mistake.',
       t(r'$\left(\dfrac{9.87}{3.50}\right)^2=<<k>>$ 倍 \quad 1\\ $r$ 是兩物體質心之間的距離，應由地心起計，即 $R+h$，而不是離地面的高度 \quad 1', k=sf((r4 / h4) ** 2)),
       t(r'$\left(\dfrac{9.87}{3.50}\right)^2=<<k>>$ times \quad 1\\ $r$ is the distance between the centres of mass, so it must be measured from the Earth’s centre, i.e. $R+h$, not the height above the surface \quad 1', k=sf((r4 / h4) ** 2)), '1+1')],
    cap_zh='圖 1', cap_en='Figure 1',
    **figs(fig_earth, [(1.4, {'zh': '衞星', 'en': 'satellite'}['zh'], r'$3.50\times10^{6}$ m')], Rlab=r'$6.37\times10^{6}$ m')))
Q[-1]['fig_en'] = fig_earth('en', [(1.4, 'satellite', r'$3.50\times10^{6}$ m')], Rlab=r'$6.37\times10^{6}$ m')

# LS5 中：F 對 1/r² 線圖求衞星質量（附圖）
mS, M5 = 500.0, 3.0e15 / (G * 500.0)
XL5 = {'zh': r'$\dfrac{1}{r^2}$ / $10^{-13}$ m$^{-2}$', 'en': r'$\dfrac{1}{r^2}$ / $10^{-13}$ m$^{-2}$'}
YL5 = r'$F$ / N'
g5 = lambda L: fig_graph(L, 5, 1600, 0.5, 200, 1.1, 0.00275, XL5, YL5, range(0, 6), range(0, 1601, 400), line=((0, 0), (5, 1500)), pts=[(1, 300), (2, 600), (3, 900), (4, 1200)])
Q.append(SQ(2, T,
    r'一艘質量為 500 kg 的太空船接近某衞星（天然衞星）。在不同位置量度衞星對太空船的引力 $F$，並繪出 $F$ 對 $\dfrac{1}{r^2}$ 的線圖，如圖 1 所示，$r$ 為太空船與衞星中心的距離。' + GZ,
    r'A spacecraft of mass 500 kg approaches a moon. The gravitational force $F$ of the moon on the spacecraft is measured at different positions, and a graph of $F$ against $\dfrac{1}{r^2}$ is plotted as shown in Figure 1, where $r$ is the distance of the spacecraft from the centre of the moon.' + GE,
    [P(1, 2, r'線圖是一條穿過原點的直線。這顯示 $F$ 與 $r$ 有甚麼關係？', r'The graph is a straight line through the origin. What does this show about the relationship between $F$ and $r$?',
       r'$F$ 與 $r^2$ 成反比（$F\propto\dfrac{1}{r^2}$）\quad 1', r'$F$ is inversely proportional to $r^2$ ($F\propto\dfrac{1}{r^2}$) \quad 1', '1'),
     P(3, 4, r'求線圖的斜率，並由此求衞星的質量。', r'Find the gradient of the graph, and hence find the mass of the moon.',
       t(r'斜率 $=\dfrac{1500}{5\times10^{-13}}=3.0\times10^{15}$ N m$^2$ \quad 1A\\ 斜率 $=GMm$ \quad 1M\\ $M=\dfrac{3.0\times10^{15}}{(6.67\times10^{-11})(500)}=<<M>>$ kg \quad 1A', M=sci(M5)),
       t(r'Gradient $=\dfrac{1500}{5\times10^{-13}}=3.0\times10^{15}$ N m$^2$ \quad 1A\\ Gradient $=GMm$ \quad 1M\\ $M=\dfrac{3.0\times10^{15}}{(6.67\times10^{-11})(500)}=<<M>>$ kg \quad 1A', M=sci(M5)), '1A+1M+1A'),
     P(1, 2, r'求太空船與衞星中心相距 $2.0\times10^{6}$ m 時所受的引力。', r'Find the gravitational force on the spacecraft when it is $2.0\times10^{6}$ m from the centre of the moon.',
       r'$\dfrac{1}{r^2}=2.5\times10^{-13}$ m$^{-2}$，$F=3.0\times10^{15}\times2.5\times10^{-13}=750$ N \quad 1A', r'$\dfrac{1}{r^2}=2.5\times10^{-13}$ m$^{-2}$, $F=3.0\times10^{15}\times2.5\times10^{-13}=750$ N \quad 1A', '1A')],
    cap_zh='圖 1', cap_en='Figure 1', fig_zh=g5('zh'), fig_en=g5('en')))

# LS6 中：火箭載荷的引力隨高度
mp = 1500.0
Fs = mp * G0
h6 = RE * (1 / 0.9 - 1)
Q.append(SQ(2, T,
    r'一枚火箭把質量為 1500 kg 的載荷送上太空。' + G0Z,
    r'A rocket carries a payload of mass 1500 kg into space.' + G0E,
    [P(1, 1, r'計算載荷在地面所受的地球引力。', r'Calculate the gravitational force of the Earth on the payload on the ground.',
       t(r'$F=mg=1500\times9.81=<<F>>$ N \quad 1A', F=sf(Fs)), t(r'$F=mg=1500\times9.81=<<F>>$ N \quad 1A', F=sf(Fs)), '1A'),
     P(2, 2, r'在離地面多高處，載荷所受的地球引力是地面時的 81%？', r'At what height above the ground is the gravitational force on the payload 81% of that on the ground?',
       t(r'$\left(\dfrac{R}{r}\right)^2=0.81$，$r=\dfrac{R}{0.9}=1.11R$ \quad 1M\\ 高度 $=r-R=<<h>>$ m \quad 1A', h=sci(h6)),
       t(r'$\left(\dfrac{R}{r}\right)^2=0.81$, $r=\dfrac{R}{0.9}=1.11R$ \quad 1M\\ height $=r-R=<<h>>$ m \quad 1A', h=sci(h6)), '1M+1A'),
     P(2, 2, r'計算載荷在離地面高度 $2R$ 處所受的地球引力（$R$ 為地球半徑），並解釋為何載荷的質量不變，所受引力卻改變。', r'Calculate the gravitational force on the payload at a height of $2R$ above the ground ($R$ is the radius of the Earth), and explain why the force changes although the mass of the payload is unchanged.',
       t(r'$r=3R$，$F=\dfrac{<<F>>}{9}=<<f>>$ N \quad 1A\\ 質量是物體本身的物質多少，不隨位置改變；引力取決於與地心的距離，$r$ 增大時引力減小 \quad 1', F=sf(Fs), f=sf(Fs / 9)),
       t(r'$r=3R$, $F=\dfrac{<<F>>}{9}=<<f>>$ N \quad 1A\\ Mass is the amount of matter and does not depend on position; the gravitational force depends on the distance from the Earth’s centre and decreases as $r$ increases \quad 1', F=sf(Fs), f=sf(Fs / 9)), '1A+1')]))

# LS7 中：太陽與地球之間的探測器（附圖）
dSE, x7, m7 = 1.50e11, 1.50e9, 1000.0
FS7 = G * Ms * m7 / (dSE - x7) ** 2
FE7 = G * ME * m7 / x7 ** 2
fig7 = lambda L: fig_line(L, [(0, 0.85, {'zh': '太陽', 'en': 'Sun'}[L]), (7.0, 0.3, LAB[L]['earth'])], [(5.6, 'X')],
                          [(5.6, 7.0, -0.9, r'$1.50\times10^{9}$ m'), (0, 7.0, -1.6, r'$1.50\times10^{11}$ m')])
Q.append(SQ(2, T,
    r'一部質量為 1000 kg 的太空探測器 X 位於太陽與地球中心的連線上，與地心相距 $1.50\times10^{9}$ m，如圖 1 所示。太陽與地球中心相距 $1.50\times10^{11}$ m，太陽的質量為 $1.99\times10^{30}$ kg。' + GIVZ,
    r'A space probe X of mass 1000 kg is on the line joining the centres of the Sun and the Earth, $1.50\times10^{9}$ m from the centre of the Earth, as shown in Figure 1. The centres of the Sun and the Earth are $1.50\times10^{11}$ m apart and the mass of the Sun is $1.99\times10^{30}$ kg.' + GIVE,
    [P(2, 2, r'計算太陽對 X 的引力。', r'Calculate the gravitational force of the Sun on X.',
       t(r'$r=1.50\times10^{11}-1.50\times10^{9}=1.485\times10^{11}$ m \quad 1M\\ $F_S=\dfrac{(6.67\times10^{-11})(1.99\times10^{30})(1000)}{(1.485\times10^{11})^2}=<<F>>$ N \quad 1A', F=sf(FS7)),
       t(r'$r=1.50\times10^{11}-1.50\times10^{9}=1.485\times10^{11}$ m \quad 1M\\ $F_S=\dfrac{(6.67\times10^{-11})(1.99\times10^{30})(1000)}{(1.485\times10^{11})^2}=<<F>>$ N \quad 1A', F=sf(FS7)), '1M+1A'),
     P(1, 2, r'計算地球對 X 的引力。', r'Calculate the gravitational force of the Earth on X.',
       t(r'$F_E=\dfrac{(6.67\times10^{-11})(5.97\times10^{24})(1000)}{(1.50\times10^{9})^2}=<<F>>$ N \quad 1A', F=sf(FE7)),
       t(r'$F_E=\dfrac{(6.67\times10^{-11})(5.97\times10^{24})(1000)}{(1.50\times10^{9})^2}=<<F>>$ N \quad 1A', F=sf(FE7)), '1A'),
     P(2, 2, r'求作用於 X 的合引力的大小和方向。', r'Find the magnitude and direction of the resultant gravitational force on X.',
       t(r'$F=<<a>>-<<b>>=<<c>>$ N \quad 1A\\ 指向太陽 \quad 1A', a=sf(FS7), b=sf(FE7), c=sf(FS7 - FE7)),
       t(r'$F=<<a>>-<<b>>=<<c>>$ N \quad 1A\\ towards the Sun \quad 1A', a=sf(FS7), b=sf(FE7), c=sf(FS7 - FE7)), '1A+1A'),
     P(1, 2, r'X 離太陽比離地球遠得多，但太陽對 X 的引力卻較大。解釋原因。', r'X is much farther from the Sun than from the Earth, yet the Sun’s pull on X is larger. Explain why.',
       r'太陽的質量約為地球的 $3.3\times10^{5}$ 倍，遠遠超過距離平方之比（約 $1.0\times10^{4}$）的影響 \quad 1',
       r'The Sun’s mass is about $3.3\times10^{5}$ times the Earth’s, which far outweighs the effect of the ratio of the squared distances (about $1.0\times10^{4}$) \quad 1', '1')],
    cap_zh='圖 1', cap_en='Figure 1', fig_zh=fig7('zh'), fig_en=fig7('en')))
assert abs(Ms / ME - 3.33e5) / 3.33e5 < 0.01 and abs(((dSE - x7) / x7) ** 2 - 9.8e3) / 9.8e3 < 0.01

# LS8 中：雙星
m1, m2, d8 = 1.6e30, 4.0e30, 5.0e11
F8 = G * m1 * m2 / d8 ** 2
Q.append(SQ(2, T,
    r'在一個雙星系統中，恆星 A 和 B 的質量分別為 $1.6\times10^{30}$ kg 和 $4.0\times10^{30}$ kg，兩者中心相距 $5.0\times10^{11}$ m。' + GZ,
    r'In a binary star system, stars A and B have masses $1.6\times10^{30}$ kg and $4.0\times10^{30}$ kg respectively, and their centres are $5.0\times10^{11}$ m apart.' + GE,
    [P(2, 2, r'計算兩顆恆星之間的引力。', r'Calculate the gravitational force between the two stars.',
       t(r'$F=\dfrac{(6.67\times10^{-11})(1.6\times10^{30})(4.0\times10^{30})}{(5.0\times10^{11})^2}$ \quad 1M\\ $=<<F>>$ N \quad 1A', F=sci(F8)),
       t(r'$F=\dfrac{(6.67\times10^{-11})(1.6\times10^{30})(4.0\times10^{30})}{(5.0\times10^{11})^2}$ \quad 1M\\ $=<<F>>$ N \quad 1A', F=sci(F8)), '1M+1A'),
     P(2, 2, r'計算這個引力令每顆恆星產生的加速度。', r'Calculate the acceleration of each star produced by this force.',
       t(r'$a_A=\dfrac{F}{m_A}=<<a>>$ m s$^{-2}$ \quad 1A\\ $a_B=\dfrac{F}{m_B}=<<b>>$ m s$^{-2}$ \quad 1A', a=sci(F8 / m1), b=sci(F8 / m2)),
       t(r'$a_A=\dfrac{F}{m_A}=<<a>>$ m s$^{-2}$ \quad 1A\\ $a_B=\dfrac{F}{m_B}=<<b>>$ m s$^{-2}$ \quad 1A', a=sci(F8 / m1), b=sci(F8 / m2)), '1A+1A'),
     P(1, 2, r'一名學生說：「B 的質量較大，所以 B 對 A 的引力比 A 對 B 的引力大。」這個說法是否正確？解釋你的答案。', r'A student says, ‘B has a larger mass, so the force of B on A is larger than the force of A on B.’ Is this correct? Explain your answer.',
       r'不正確。兩個引力是作用力與反作用力，大小相等（$F=\dfrac{Gm_Am_B}{r^2}$ 對兩者相同），只是 A 的質量較小，加速度較大 \quad 1',
       r'Incorrect. The two forces form an action-reaction pair and are equal in size ($F=\dfrac{Gm_Am_B}{r^2}$ is the same for both); A simply has a smaller mass and so a larger acceleration \quad 1', '1')]))

# LS9 難：零合力點（附圖）
Mp9, ratio9, d9 = 6.0e24, 36, 4.2e8
x9 = d9 * 6 / 7
fig9 = lambda L: fig_line(L, [(0, 0.75, {'zh': '行星 P', 'en': 'planet P'}[L]), (6.5, 0.3, {'zh': '衞星 Q', 'en': 'moon Q'}[L])], [(5.57, 'N')],
                          [(0, 6.5, -1.05, r'$4.2\times10^{8}$ m')])
Q.append(SQ(3, T,
    r'行星 P 的質量是其衞星 Q 的 36 倍，兩者中心相距 $4.2\times10^{8}$ m，如圖 1 所示。在 P 和 Q 中心連線上的 N 點，一部太空探測器所受的合引力為零。',
    r'The mass of planet P is 36 times that of its moon Q, and their centres are $4.2\times10^{8}$ m apart, as shown in Figure 1. At point N on the line joining the centres of P and Q, a space probe experiences zero resultant gravitational force.',
    [P(2, 2, r'解釋為何在 P 和 Q 之間會有這樣的一點。', r'Explain why such a point exists between P and Q.',
       r'在 P 和 Q 之間，P 和 Q 對探測器的引力方向相反 \quad 1\\ 接近 P 時 P 的引力較大，接近 Q 時 Q 的引力較大，所以中間某點兩力大小相等、互相抵消 \quad 1',
       r'Between P and Q, the forces of P and Q on the probe are in opposite directions \quad 1\\ Near P the force of P is larger, and near Q the force of Q is larger, so at some point in between the two forces are equal in size and cancel \quad 1', '1+1'),
     P(2, 3, r'求 N 點與 P 中心的距離。', r'Find the distance of N from the centre of P.',
       t(r'$\dfrac{G(36M)m}{x^2}=\dfrac{GMm}{(d-x)^2}$，$\dfrac{x}{d-x}=6$ \quad 1M\\ $x=\dfrac{6}{7}d=<<x>>$ m \quad 1A', x=sci(x9)),
       t(r'$\dfrac{G(36M)m}{x^2}=\dfrac{GMm}{(d-x)^2}$, $\dfrac{x}{d-x}=6$ \quad 1M\\ $x=\dfrac{6}{7}d=<<x>>$ m \quad 1A', x=sci(x9)), '1M+1A'),
     P(2, 3, r'探測器關掉引擎後，由 N 點稍為靠近 Q 的一側由靜止開始運動。描述它其後的運動，並解釋。', r'With its engine off, the probe starts from rest at a point slightly on the Q side of N. Describe its subsequent motion and explain.',
       r'在 N 點靠近 Q 的一側，Q 的引力大於 P 的引力，合力指向 Q \quad 1\\ 探測器向 Q 加速運動，愈接近 Q 合力愈大，加速度愈大 \quad 1',
       r'On the Q side of N, the pull of Q exceeds that of P, so the resultant force points towards Q \quad 1\\ The probe accelerates towards Q, with the resultant force and acceleration increasing as it gets closer to Q \quad 1', '1+1')],
    cap_zh='圖 1', cap_en='Figure 1', fig_zh=fig9('zh'), fig_en=fig9('en')))

# LS10 難：實驗室量度 G 及「秤地球」
m1, m2, r10, F10 = 120.0, 1.20, 0.15, 4.25e-7
G10 = F10 * r10 ** 2 / (m1 * m2)
Mx = G0 * RE ** 2 / G10
Q.append(SQ(3, T,
    r'在一個實驗中，一個質量為 120 kg 的大鉛球放在一個質量為 1.20 kg 的小鉛球旁邊，兩球心相距 0.15 m。用靈敏的儀器量得兩球之間的引力為 $4.25\times10^{-7}$ N。',
    r'In an experiment, a large lead sphere of mass 120 kg is placed beside a small lead sphere of mass 1.20 kg, with their centres 0.15 m apart. A sensitive instrument measures the gravitational force between them as $4.25\times10^{-7}$ N.',
    [P(2, 2, r'由實驗數據計算萬有引力常數 $G$。', r'Calculate the universal gravitational constant $G$ from the data.',
       t(r'$G=\dfrac{Fr^2}{m_1m_2}=\dfrac{(4.25\times10^{-7})(0.15)^2}{(120)(1.20)}$ \quad 1M\\ $=<<G>>$ N m$^2$ kg$^{-2}$ \quad 1A', G=sci(G10)),
       t(r'$G=\dfrac{Fr^2}{m_1m_2}=\dfrac{(4.25\times10^{-7})(0.15)^2}{(120)(1.20)}$ \quad 1M\\ $=<<G>>$ N m$^2$ kg$^{-2}$ \quad 1A', G=sci(G10)), '1M+1A'),
     P(2, 3, r'地面上一個質量為 $m$ 的物體所受的地球引力為 $mg$，其中 $g=9.81$ N kg$^{-1}$。利用 (a) 的 $G$ 值及地球半徑 $6.37\times10^{6}$ m，估算地球的質量。', r'An object of mass $m$ on the ground experiences a gravitational force $mg$ from the Earth, where $g=9.81$ N kg$^{-1}$. Using the value of $G$ in (a) and the Earth’s radius $6.37\times10^{6}$ m, estimate the mass of the Earth.',
       t(r'$\dfrac{GMm}{R^2}=mg$，$M=\dfrac{gR^2}{G}$ \quad 1M\\ $M=\dfrac{(9.81)(6.37\times10^{6})^2}{<<G>>}=<<M>>$ kg \quad 1A', G=sci(G10), M=sci(Mx)),
       t(r'$\dfrac{GMm}{R^2}=mg$, $M=\dfrac{gR^2}{G}$ \quad 1M\\ $M=\dfrac{(9.81)(6.37\times10^{6})^2}{<<G>>}=<<M>>$ kg \quad 1A', G=sci(G10), M=sci(Mx)), '1M+1A'),
     P(1, 2, r'解釋為何這個實驗要用質量大、密度高的球，並使兩球盡量接近。', r'Explain why the experiment uses massive, dense spheres placed as close together as possible.',
       r'$G$ 極小，引力極微弱；$F\propto m_1m_2$ 且 $F\propto\dfrac{1}{r^2}$，質量大和距離小（密度高的球半徑小，球心可更接近）才能得到可量度的力 \quad 1',
       r'$G$ is tiny so the force is extremely weak; since $F\propto m_1m_2$ and $F\propto\dfrac{1}{r^2}$, large masses and a small separation (dense spheres are small, so their centres can be closer) are needed to give a measurable force \quad 1', '1')]))

# =====================================================================
# 牛頓萬有引力定律 S（7）
# =====================================================================
# LSa 易：兩艘油輪
mt, dt_ = 2.0e8, 150.0
Ft = G * mt * mt / dt_ ** 2
Q.append(S(1, T, 2, 3,
    r'兩艘油輪的質量各為 $2.0\times10^{8}$ kg，兩者中心相距 150 m。把油輪視為質點，計算兩艘油輪之間的引力。' + GZ,
    r'Two oil tankers each have a mass of $2.0\times10^{8}$ kg, and their centres are 150 m apart. Treating the tankers as point masses, calculate the gravitational force between them.' + GE,
    t(r'$F=\dfrac{(6.67\times10^{-11})(2.0\times10^{8})^2}{150^2}$ \quad 1M\\ $=<<F>>$ N \quad 1A', F=sf(Ft)),
    t(r'$F=\dfrac{(6.67\times10^{-11})(2.0\times10^{8})^2}{150^2}$ \quad 1M\\ $=<<F>>$ N \quad 1A', F=sf(Ft))))

# LSb 易：氣象衞星
ms_, hs = 950.0, 3.0e6
rs = RE + hs
Fsb = G * ME * ms_ / rs ** 2
Q.append(S(1, T, 2, 3,
    r'一顆質量為 950 kg 的衞星在離地面 $3.0\times10^{6}$ m 處。計算地球對衞星的引力。' + GIVZ,
    r'A satellite of mass 950 kg is $3.0\times10^{6}$ m above the Earth’s surface. Calculate the gravitational force of the Earth on the satellite.' + GIVE,
    t(r'$r=6.37\times10^{6}+3.0\times10^{6}=9.37\times10^{6}$ m \quad 1M\\ $F=\dfrac{(6.67\times10^{-11})(5.97\times10^{24})(950)}{(9.37\times10^{6})^2}=<<F>>$ N \quad 1A', F=sf(Fsb)),
    t(r'$r=6.37\times10^{6}+3.0\times10^{6}=9.37\times10^{6}$ m \quad 1M\\ $F=\dfrac{(6.67\times10^{-11})(5.97\times10^{24})(950)}{(9.37\times10^{6})^2}=<<F>>$ N \quad 1A', F=sf(Fsb))))

# LSc 中：比例求引力
F1c, r1c, h2c = 320.0, 2.5e7, 1.0e6
r2c = RE + h2c
F2c = F1c * (r1c / r2c) ** 2
Q.append(S(2, T, 3, 4,
    r'一部探測器與地心相距 $2.5\times10^{7}$ m 時所受的地球引力為 320 N。探測器下降至離地面 $1.0\times10^{6}$ m 處時，所受的地球引力是多少？（地球半徑 $=6.37\times10^{6}$ m）',
    r'A probe experiences a gravitational force of 320 N from the Earth when it is $2.5\times10^{7}$ m from the centre of the Earth. What is the gravitational force on it when it descends to $1.0\times10^{6}$ m above the Earth’s surface? (Radius of the Earth $=6.37\times10^{6}$ m)',
    t(r'$r_2=6.37\times10^{6}+1.0\times10^{6}=7.37\times10^{6}$ m \quad 1M\\ $F_2=320\times\left(\dfrac{2.5\times10^{7}}{7.37\times10^{6}}\right)^2$ \quad 1M\\ $=<<F>>$ N \quad 1A', F=sf(F2c)),
    t(r'$r_2=6.37\times10^{6}+1.0\times10^{6}=7.37\times10^{6}$ m \quad 1M\\ $F_2=320\times\left(\dfrac{2.5\times10^{7}}{7.37\times10^{6}}\right)^2$ \quad 1M\\ $=<<F>>$ N \quad 1A', F=sf(F2c))))

# LSd 中：求距離
md = 30.0
rd = math.sqrt(G * md * md / 1.0e-8)
Q.append(S(2, T, 2, 3,
    r'兩個質量各為 30 kg 的小鉛球，球心相距多遠時，兩者之間的引力為 $1.0\times10^{-8}$ N？' + GZ,
    r'Two small lead spheres each have a mass of 30 kg. At what centre-to-centre distance is the gravitational force between them $1.0\times10^{-8}$ N?' + GE,
    t(r'$r=\sqrt{\dfrac{Gm_1m_2}{F}}=\sqrt{\dfrac{(6.67\times10^{-11})(30)(30)}{1.0\times10^{-8}}}$ \quad 1M\\ $=<<r>>$ m \quad 1A', r=sf(rd)),
    t(r'$r=\sqrt{\dfrac{Gm_1m_2}{F}}=\sqrt{\dfrac{(6.67\times10^{-11})(30)(30)}{1.0\times10^{-8}}}$ \quad 1M\\ $=<<r>>$ m \quad 1A', r=sf(rd))))

# LSe 中：小行星的質量
Fe_, re_, me_ = 0.40, 5.0e3, 20.0
Me_ = Fe_ * re_ ** 2 / (G * me_)
Q.append(S(2, T, 2, 3,
    r'一部質量為 20 kg 的着陸器與一顆小行星中心相距 5.0 km 時，所受小行星的引力為 0.40 N。估算小行星的質量。' + GZ,
    r'A lander of mass 20 kg experiences a gravitational force of 0.40 N from an asteroid when it is 5.0 km from the centre of the asteroid. Estimate the mass of the asteroid.' + GE,
    t(r'$M=\dfrac{Fr^2}{Gm}=\dfrac{(0.40)(5.0\times10^{3})^2}{(6.67\times10^{-11})(20)}$ \quad 1M\\ $=<<M>>$ kg \quad 1A', M=sci(Me_, 2)),
    t(r'$M=\dfrac{Fr^2}{Gm}=\dfrac{(0.40)(5.0\times10^{3})^2}{(6.67\times10^{-11})(20)}$ \quad 1M\\ $=<<M>>$ kg \quad 1A', M=sci(Me_, 2))))

# LSf 中：兩球之間一點的合力
F50 = G * 50 * 2.0 / 0.30 ** 2
F20 = G * 20 * 2.0 / 0.20 ** 2
Q.append(S(2, T, 3, 4,
    r'一個 2.0 kg 的小球放在一個 50 kg 鉛球與一個 20 kg 鉛球的球心連線上，與 50 kg 球的球心相距 0.30 m，與 20 kg 球的球心相距 0.20 m。求作用於小球的合引力的大小和方向。' + GZ,
    r'A 2.0 kg small ball is placed on the line joining the centres of a 50 kg lead sphere and a 20 kg lead sphere. It is 0.30 m from the centre of the 50 kg sphere and 0.20 m from the centre of the 20 kg sphere. Find the magnitude and direction of the resultant gravitational force on the ball.' + GE,
    t(r'$F_{50}=\dfrac{(6.67\times10^{-11})(50)(2.0)}{0.30^2}=<<a>>$ N \quad 1M\\ $F_{20}=\dfrac{(6.67\times10^{-11})(20)(2.0)}{0.20^2}=<<b>>$ N \quad 1M\\ 合力 $=<<c>>$ N，指向 50 kg 球 \quad 1A', a=sci(F50), b=sci(F20), c=sci(F50 - F20, 2)),
    t(r'$F_{50}=\dfrac{(6.67\times10^{-11})(50)(2.0)}{0.30^2}=<<a>>$ N \quad 1M\\ $F_{20}=\dfrac{(6.67\times10^{-11})(20)(2.0)}{0.20^2}=<<b>>$ N \quad 1M\\ Resultant $=<<c>>$ N, towards the 50 kg sphere \quad 1A', a=sci(F50), b=sci(F20), c=sci(F50 - F20, 2))))

# LSg 難：重量減少 10% 的高度
hg = RE * (1 / math.sqrt(0.9) - 1)
Q.append(S(3, T, 3, 4,
    r'一名太空人隨太空船由地面垂直上升。在離地面多高處，地球對他的引力比在地面時減少 10%？（地球半徑 $=6.37\times10^{6}$ m）',
    r'An astronaut rises vertically from the ground in a spacecraft. At what height above the ground is the gravitational force of the Earth on him 10% less than on the ground? (Radius of the Earth $=6.37\times10^{6}$ m)',
    t(r'$\dfrac{F}{F_0}=\left(\dfrac{R}{r}\right)^2=0.90$ \quad 1M\\ $r=\dfrac{R}{\sqrt{0.90}}=<<r>>$ m \quad 1M\\ 高度 $=r-R=<<h>>$ m \quad 1A', r=sci(RE / math.sqrt(0.9)), h=sci(hg)),
    t(r'$\dfrac{F}{F_0}=\left(\dfrac{R}{r}\right)^2=0.90$ \quad 1M\\ $r=\dfrac{R}{\sqrt{0.90}}=<<r>>$ m \quad 1M\\ height $=r-R=<<h>>$ m \quad 1A', r=sci(RE / math.sqrt(0.9)), h=sci(hg))))

# =====================================================================
# 引力場強度 SQ（20）
# =====================================================================
T = 'field'

# FS1 易：三個行星的數據（附表）
PL1 = [('A', 2.4e24, 5.0e6), ('B', 9.0e23, 4.0e6), ('C', 4.32e25, 2.0e7)]
gA, gB, gC = [G * m_ / r_ ** 2 for _, m_, r_ in PL1]
tab1 = lambda L: fig_table(L, [({'zh': '行星', 'en': 'Planet'}, ['A', 'B', 'C']),
                               ({'zh': '質量 / kg', 'en': 'Mass / kg'}, [r'$2.4\times10^{24}$', r'$9.0\times10^{23}$', r'$4.32\times10^{25}$']),
                               ({'zh': '半徑 / m', 'en': 'Radius / m'}, [r'$5.0\times10^{6}$', r'$4.0\times10^{6}$', r'$2.0\times10^{7}$'])], hw=2.2, cw=2.2)
Q.append(SQ(1, T,
    r'下表列出三個行星的質量和半徑。' + GZ,
    r'The table shows the masses and radii of three planets.' + GE,
    [P(2, 2, r'計算行星 A 表面的引力場強度。', r'Calculate the gravitational field strength at the surface of planet A.',
       t(r'$g_A=\dfrac{GM}{R^2}=\dfrac{(6.67\times10^{-11})(2.4\times10^{24})}{(5.0\times10^{6})^2}$ \quad 1M\\ $=<<g>>$ N kg$^{-1}$ \quad 1A', g=sf(gA)),
       t(r'$g_A=\dfrac{GM}{R^2}=\dfrac{(6.67\times10^{-11})(2.4\times10^{24})}{(5.0\times10^{6})^2}$ \quad 1M\\ $=<<g>>$ N kg$^{-1}$ \quad 1A', g=sf(gA)), '1M+1A'),
     P(1, 2, r'計算行星 B 表面的引力場強度。', r'Calculate the gravitational field strength at the surface of planet B.',
       t(r'$g_B=\dfrac{(6.67\times10^{-11})(9.0\times10^{23})}{(4.0\times10^{6})^2}=<<g>>$ N kg$^{-1}$ \quad 1A', g=sf(gB)),
       t(r'$g_B=\dfrac{(6.67\times10^{-11})(9.0\times10^{23})}{(4.0\times10^{6})^2}=<<g>>$ N kg$^{-1}$ \quad 1A', g=sf(gB)), '1A'),
     P(2, 2, r'行星 C 的質量是 A 的 18 倍。一名學生說：「C 表面的引力場強度也是 A 的 18 倍。」計算 C 表面的引力場強度，並指出這個說法錯在哪裏。', r'The mass of planet C is 18 times that of A. A student says, ‘The gravitational field strength at the surface of C is also 18 times that of A.’ Calculate the field strength at the surface of C and point out what is wrong with this statement.',
       t(r'$g_C=\dfrac{(6.67\times10^{-11})(4.32\times10^{25})}{(2.0\times10^{7})^2}=<<g>>$ N kg$^{-1}$ \quad 1A\\ $g$ 也取決於半徑（$g\propto\dfrac{1}{R^2}$）；C 的半徑是 A 的 4 倍，$R^2$ 是 16 倍，所以 $g$ 只略大於 A 的 \quad 1', g=sf(gC)),
       t(r'$g_C=\dfrac{(6.67\times10^{-11})(4.32\times10^{25})}{(2.0\times10^{7})^2}=<<g>>$ N kg$^{-1}$ \quad 1A\\ $g$ also depends on the radius ($g\propto\dfrac{1}{R^2}$); C’s radius is 4 times that of A, so $R^2$ is 16 times, and its $g$ is only slightly larger than A’s \quad 1', g=sf(gC)), '1A+1')],
    fig_zh=tab1('zh'), fig_en=tab1('en')))
assert abs(4.32e25 / 2.4e24 - 18) < 1e-9

# FS2 易：地面上空三點（附圖）
Q.append(SQ(1, T,
    r'圖 1 中，P 點在地球表面，Q 點和 S 點分別在 P 點正上方、離地面高度 $R$ 和 $2R$ 處，$R$ 為地球半徑。地球表面的引力場強度為 9.81 N kg$^{-1}$。',
    r'In Figure 1, point P is on the Earth’s surface, and points Q and S are directly above P at heights $R$ and $2R$ above the ground respectively, where $R$ is the radius of the Earth. The gravitational field strength at the Earth’s surface is 9.81 N kg$^{-1}$.',
    [P(2, 2, r'計算 Q 點的引力場強度。', r'Calculate the gravitational field strength at Q.',
       t(r'$r_Q=2R$ \quad 1M\\ $g_Q=\dfrac{9.81}{2^2}=<<g>>$ N kg$^{-1}$ \quad 1A', g=sf(G0 / 4)),
       t(r'$r_Q=2R$ \quad 1M\\ $g_Q=\dfrac{9.81}{2^2}=<<g>>$ N kg$^{-1}$ \quad 1A', g=sf(G0 / 4)), '1M+1A'),
     P(1, 1, r'計算 S 點的引力場強度。', r'Calculate the gravitational field strength at S.',
       t(r'$r_S=3R$，$g_S=\dfrac{9.81}{9}=<<g>>$ N kg$^{-1}$ \quad 1A', g=sf(G0 / 9)), t(r'$r_S=3R$, $g_S=\dfrac{9.81}{9}=<<g>>$ N kg$^{-1}$ \quad 1A', g=sf(G0 / 9)), '1A'),
     P(1, 1, r'寫出 Q 點引力場的方向。', r'State the direction of the gravitational field at Q.',
       r'指向地心（即豎直向下）\quad 1', r'Towards the centre of the Earth (i.e. vertically downwards) \quad 1', '1')],
    cap_zh='圖 1', cap_en='Figure 1', **figs(fig_earth, [(0.0001, 'P', None), (1.3, 'Q', '$R$'), (2.6, 'S', '$R$')])))

# FS3 易：月球表面
gMo = G * 7.35e22 / 1.74e6 ** 2
Q.append(SQ(1, T,
    r'月球的質量為 $7.35\times10^{22}$ kg，半徑為 $1.74\times10^{6}$ m。太空人在月球表面拾起一塊質量為 12 kg 的岩石。' + GZ,
    r'The Moon has a mass of $7.35\times10^{22}$ kg and a radius of $1.74\times10^{6}$ m. An astronaut picks up a rock of mass 12 kg on the Moon’s surface.' + GE,
    [P(2, 2, r'計算月球表面的引力場強度。', r'Calculate the gravitational field strength at the Moon’s surface.',
       t(r'$g=\dfrac{(6.67\times10^{-11})(7.35\times10^{22})}{(1.74\times10^{6})^2}$ \quad 1M\\ $=<<g>>$ N kg$^{-1}$ \quad 1A', g=sf(gMo)),
       t(r'$g=\dfrac{(6.67\times10^{-11})(7.35\times10^{22})}{(1.74\times10^{6})^2}$ \quad 1M\\ $=<<g>>$ N kg$^{-1}$ \quad 1A', g=sf(gMo)), '1M+1A'),
     P(1, 1, r'計算岩石在月球表面的重量。', r'Calculate the weight of the rock on the Moon’s surface.',
       t(r'$W=mg=12\times<<g>>=<<W>>$ N \quad 1A', g=sf(gMo), W=sf(12 * gMo)), t(r'$W=mg=12\times<<g>>=<<W>>$ N \quad 1A', g=sf(gMo), W=sf(12 * gMo)), '1A'),
     P(1, 2, r'把岩石帶回地球後，它的質量和重量會否改變？解釋你的答案。', r'When the rock is brought back to the Earth, will its mass and weight change? Explain your answer.',
       r'質量不變（12 kg），因為所含物質不變；重量增大，因為地球表面的 $g$ 較大 \quad 1', r'Its mass is unchanged (12 kg) since the amount of matter is the same; its weight increases because $g$ at the Earth’s surface is larger \quad 1', '1')]))

# FS4 易：引力場強度的定義
Q.append(SQ(1, T,
    r'一個 4.0 kg 的物體放在某行星附近的 X 點時，所受該行星的引力為 26 N。',
    r'A 4.0 kg object placed at point X near a planet experiences a gravitational force of 26 N from the planet.',
    [P(1, 2, r'寫出某點的引力場強度的定義。', r'Define the gravitational field strength at a point.',
       r'放在該點的物體每單位質量所受的引力（$g=\dfrac{F}{m}$）\quad 1', r'The gravitational force per unit mass acting on an object placed at that point ($g=\dfrac{F}{m}$) \quad 1', '1'),
     P(1, 1, r'求 X 點的引力場強度。', r'Find the gravitational field strength at X.',
       r'$g=\dfrac{26}{4.0}=6.5$ N kg$^{-1}$ \quad 1A', r'$g=\dfrac{26}{4.0}=6.5$ N kg$^{-1}$ \quad 1A', '1A'),
     P(2, 2, r'把 4.0 kg 物體換成 10 kg 物體。X 點的引力場強度和物體所受的引力各是多少？', r'The 4.0 kg object is replaced by a 10 kg object. What are the gravitational field strength at X and the gravitational force on the object?',
       r'引力場強度不變，仍為 6.5 N kg$^{-1}$ \quad 1\\ $F=10\times6.5=65$ N \quad 1A', r'The field strength is unchanged at 6.5 N kg$^{-1}$ \quad 1\\ $F=10\times6.5=65$ N \quad 1A', '1+1A')]))

# FS5 易：客機巡航高度
hj = 1.1e4
gj = G0 * (RE / (RE + hj)) ** 2
pj = (1 - gj / G0) * 100
Q.append(SQ(1, T,
    r'一架客機在離地面 11 km 的高度巡航。' + G0Z,
    r'An airliner cruises at a height of 11 km above the ground.' + G0E,
    [P(2, 2, r'計算客機所在處的引力場強度（答案取四位有效數字）。', r'Calculate the gravitational field strength at the position of the airliner (give your answer to 4 significant figures).',
       t(r'$g=9.81\times\left(\dfrac{6.37\times10^{6}}{6.37\times10^{6}+1.1\times10^{4}}\right)^2$ \quad 1M\\ $=<<g>>$ N kg$^{-1}$ \quad 1A', g=sf(gj, 4)),
       t(r'$g=9.81\times\left(\dfrac{6.37\times10^{6}}{6.37\times10^{6}+1.1\times10^{4}}\right)^2$ \quad 1M\\ $=<<g>>$ N kg$^{-1}$ \quad 1A', g=sf(gj, 4)), '1M+1A'),
     P(1, 1, r'與地面相比，引力場強度減少了百分之幾？', r'By what percentage has the field strength decreased compared with that at the ground?',
       t(r'減少 $=\left[1-\left(\dfrac{6.37\times10^{6}}{6.381\times10^{6}}\right)^2\right]\times100\%=<<p>>$% \quad 1A', p=sf(pj, 2)),
       t(r'Decrease $=\left[1-\left(\dfrac{6.37\times10^{6}}{6.381\times10^{6}}\right)^2\right]\times100\%=<<p>>$% \quad 1A', p=sf(pj, 2)), '1A'),
     P(1, 2, r'由此解釋為何在地面附近解題時，通常把 $g$ 當作常數。', r'Hence explain why $g$ is usually treated as a constant when solving problems near the Earth’s surface.',
       r'地面附近的高度 $h$ 遠小於地球半徑 $R$，$r=R+h\approx R$，$g$ 的改變極小，可以略去 \quad 1', r'Heights near the ground are much smaller than the Earth’s radius, so $r=R+h\approx R$ and the change in $g$ is negligible \quad 1', '1')]))

# FS6 易：行星 Z 的 g–r 線圖（附圖）
cz = [(x, 12.0 / x ** 2) for x in [1 + 0.1 * i for i in range(31)]]
XLz = {'zh': r'$r$ / $R$', 'en': r'$r$ / $R$'}
gz = lambda L: fig_graph(L, 4, 12, 0.25, 1, 1.6, 0.4, XLz, YL, range(0, 5), range(0, 13, 2), curve=cz, pts=[(1, 12), (2, 3)])
Q.append(SQ(1, T,
    r'行星 Z 可視為半徑為 $R$ 的均勻球體。圖 1 顯示由 Z 的表面起，Z 的引力場強度 $g$ 隨與 Z 中心的距離 $r$ 的變化。',
    r'Planet Z may be regarded as a uniform sphere of radius $R$. Figure 1 shows how the gravitational field strength $g$ of Z varies with the distance $r$ from the centre of Z, starting from the surface of Z.',
    [P(1, 1, r'由線圖讀出 Z 表面的引力場強度及 $r=2R$ 處的引力場強度。', r'Read from the graph the gravitational field strength at the surface of Z and at $r=2R$.',
       r'表面：12 N kg$^{-1}$；$r=2R$：3.0 N kg$^{-1}$ \quad 1A', r'Surface: 12 N kg$^{-1}$; $r=2R$: 3.0 N kg$^{-1}$ \quad 1A', '1A'),
     P(2, 2, r'利用 (a) 的讀數，說明 $g$ 與 $r^2$ 成反比。', r'Using the readings in (a), show that $g$ is inversely proportional to $r^2$.',
       r'$r$ 由 $R$ 增至 $2R$（2 倍），$g$ 由 12 減至 3.0 N kg$^{-1}$（$\dfrac{1}{4}$）\quad 1\\ $\dfrac{1}{4}=\dfrac{1}{2^2}$，所以 $g\propto\dfrac{1}{r^2}$ \quad 1',
       r'When $r$ increases from $R$ to $2R$ (2 times), $g$ drops from 12 to 3.0 N kg$^{-1}$ ($\dfrac{1}{4}$) \quad 1\\ $\dfrac{1}{4}=\dfrac{1}{2^2}$, so $g\propto\dfrac{1}{r^2}$ \quad 1', '1+1'),
     P(2, 2, r'預測在離 Z 表面高度 $5R$ 處的引力場強度。', r'Predict the gravitational field strength at a height of $5R$ above the surface of Z.',
       t(r'$r=6R$ \quad 1M\\ $g=\dfrac{12}{36}=<<g>>$ N kg$^{-1}$ \quad 1A', g=sf(12 / 36)), t(r'$r=6R$ \quad 1M\\ $g=\dfrac{12}{36}=<<g>>$ N kg$^{-1}$ \quad 1A', g=sf(12 / 36)), '1M+1A')],
    cap_zh='圖 1', cap_en='Figure 1', fig_zh=gz('zh'), fig_en=gz('en')))

# FS7 中：地球的質量和密度
Me7 = G0 * RE ** 2 / G
rho7 = Me7 / (4 / 3 * PI * RE ** 3)
Q.append(SQ(2, T,
    r'地球表面的引力場強度為 9.81 N kg$^{-1}$，地球半徑為 $6.37\times10^{6}$ m。' + GZ,
    r'The gravitational field strength at the Earth’s surface is 9.81 N kg$^{-1}$ and the radius of the Earth is $6.37\times10^{6}$ m.' + GE,
    [P(2, 2, r'由此求地球的質量。', r'Hence find the mass of the Earth.',
       t(r'$M=\dfrac{gR^2}{G}=\dfrac{(9.81)(6.37\times10^{6})^2}{6.67\times10^{-11}}$ \quad 1M\\ $=<<M>>$ kg \quad 1A', M=sci(Me7)),
       t(r'$M=\dfrac{gR^2}{G}=\dfrac{(9.81)(6.37\times10^{6})^2}{6.67\times10^{-11}}$ \quad 1M\\ $=<<M>>$ kg \quad 1A', M=sci(Me7)), '1M+1A'),
     P(2, 2, r'把地球視為均勻球體，求地球的平均密度。', r'Treating the Earth as a uniform sphere, find its average density.',
       t(r'$\rho=\dfrac{M}{\frac{4}{3}\pi R^3}=\dfrac{<<M>>}{\frac{4}{3}\pi(6.37\times10^{6})^3}$ \quad 1M\\ $=<<d>>$ kg m$^{-3}$ \quad 1A', M=sci(Me7), d=sci(rho7)),
       t(r'$\rho=\dfrac{M}{\frac{4}{3}\pi R^3}=\dfrac{<<M>>}{\frac{4}{3}\pi(6.37\times10^{6})^3}$ \quad 1M\\ $=<<d>>$ kg m$^{-3}$ \quad 1A', M=sci(Me7), d=sci(rho7)), '1M+1A'),
     P(1, 2, r'地殼岩石的密度約為 2700 kg m$^{-3}$。由 (b) 的答案，你對地球內部的物質可作出甚麼推論？', r'The density of crustal rock is about 2700 kg m$^{-3}$. What can you deduce about the material inside the Earth from your answer in (b)?',
       r'平均密度約為地殼岩石的兩倍，所以地球內部（地核）的物質密度必定比地殼大得多 \quad 1', r'The average density is about twice that of crustal rock, so the material in the Earth’s interior (core) must be much denser than the crust \quad 1', '1')]))

# FS8 中：探測器量度的數據（附表）
GM8 = 2.0e13
rs8 = [4.0, 5.0, 8.0, 10.0]
gs8 = [GM8 / (x * 1e6) ** 2 for x in rs8]
tab8 = lambda L: fig_table(L, [({'zh': r'$r$ / $10^{6}$ m', 'en': r'$r$ / $10^{6}$ m'}, [sf(x, 2) for x in rs8]),
                               ({'zh': r'$g$ / N kg$^{-1}$', 'en': r'$g$ / N kg$^{-1}$'}, [sf(v) for v in gs8])], hw=2.4, cw=1.4)
M8 = GM8 / G
Q.append(SQ(2, T,
    r'一部探測器接近某行星，在不同位置量度該行星的引力場強度 $g$。下表列出結果，$r$ 為探測器與行星中心的距離。行星的半徑為 $2.5\times10^{6}$ m。' + GZ,
    r'A probe approaching a planet measures the planet’s gravitational field strength $g$ at different positions. The results are shown in the table, where $r$ is the distance of the probe from the centre of the planet. The radius of the planet is $2.5\times10^{6}$ m.' + GE,
    [P(2, 3, r'計算表中每組數據的 $gr^2$，並說明結果怎樣顯示 $g\propto\dfrac{1}{r^2}$。', r'Calculate $gr^2$ for each set of data in the table, and state how the results show that $g\propto\dfrac{1}{r^2}$.',
       r'$gr^2$ 依次為 $2.00\times10^{13}$、$2.00\times10^{13}$、$2.00\times10^{13}$、$2.00\times10^{13}$ N m$^2$ kg$^{-1}$ \quad 1\\ $gr^2$ 是常數，所以 $g\propto\dfrac{1}{r^2}$ \quad 1',
       r'$gr^2$ is $2.00\times10^{13}$, $2.00\times10^{13}$, $2.00\times10^{13}$ and $2.00\times10^{13}$ N m$^2$ kg$^{-1}$ \quad 1\\ $gr^2$ is constant, so $g\propto\dfrac{1}{r^2}$ \quad 1', '1+1'),
     P(2, 2, r'求行星的質量。', r'Find the mass of the planet.',
       t(r'$GM=gr^2=2.00\times10^{13}$ \quad 1M\\ $M=\dfrac{2.00\times10^{13}}{6.67\times10^{-11}}=<<M>>$ kg \quad 1A', M=sci(M8)),
       t(r'$GM=gr^2=2.00\times10^{13}$ \quad 1M\\ $M=\dfrac{2.00\times10^{13}}{6.67\times10^{-11}}=<<M>>$ kg \quad 1A', M=sci(M8)), '1M+1A'),
     P(1, 1, r'求行星表面的引力場強度。', r'Find the gravitational field strength at the surface of the planet.',
       t(r'$g=\dfrac{2.00\times10^{13}}{(2.5\times10^{6})^2}=<<g>>$ N kg$^{-1}$ \quad 1A', g=sf(GM8 / 2.5e6 ** 2)),
       t(r'$g=\dfrac{2.00\times10^{13}}{(2.5\times10^{6})^2}=<<g>>$ N kg$^{-1}$ \quad 1A', g=sf(GM8 / 2.5e6 ** 2)), '1A')],
    fig_zh=tab8('zh'), fig_en=tab8('en')))
assert all(sf(v * (x * 1e6) ** 2 / 1e13, 3) in ('2.00', '2.01') for v, x in zip([float(sf(v)) for v in gs8], rs8))

# FS9 中：在未知行星上的落體實驗
h9, t9, R9 = 1.5, 0.80, 2.4e6
g9 = 2 * h9 / t9 ** 2
M9 = g9 * R9 ** 2 / G
Q.append(SQ(2, T,
    r'一部着陸器降落在一個沒有大氣的行星上。它的機械臂把一個小球從離地面 1.5 m 高處由靜止釋放，小球經 0.80 s 落地。該行星的半徑為 $2.4\times10^{6}$ m。' + GZ,
    r'A lander touches down on a planet with no atmosphere. Its robotic arm releases a small ball from rest 1.5 m above the ground, and the ball reaches the ground after 0.80 s. The radius of the planet is $2.4\times10^{6}$ m.' + GE,
    [P(2, 2, r'求行星表面的引力場強度。', r'Find the gravitational field strength at the planet’s surface.',
       t(r'$s=\dfrac{1}{2}gt^2$，$1.5=\dfrac{1}{2}g(0.80)^2$ \quad 1M\\ $g=<<g>>$ N kg$^{-1}$ \quad 1A', g=sf(g9)),
       t(r'$s=\dfrac{1}{2}gt^2$, $1.5=\dfrac{1}{2}g(0.80)^2$ \quad 1M\\ $g=<<g>>$ N kg$^{-1}$ \quad 1A', g=sf(g9)), '1M+1A'),
     P(2, 2, r'求行星的質量。', r'Find the mass of the planet.',
       t(r'$M=\dfrac{gR^2}{G}=\dfrac{(<<g>>)(2.4\times10^{6})^2}{6.67\times10^{-11}}$ \quad 1M\\ $=<<M>>$ kg \quad 1A', g=sf(g9), M=sci(M9)),
       t(r'$M=\dfrac{gR^2}{G}=\dfrac{(<<g>>)(2.4\times10^{6})^2}{6.67\times10^{-11}}$ \quad 1M\\ $=<<M>>$ kg \quad 1A', g=sf(g9), M=sci(M9)), '1M+1A'),
     P(1, 1, r'預測在該行星表面上空、高度等於行星半徑處的引力場強度。', r'Predict the gravitational field strength at a height above the surface equal to the planet’s radius.',
       t(r'$r=2R$，$g=\dfrac{<<g>>}{4}=<<q>>$ N kg$^{-1}$ \quad 1A', g=sf(g9), q=sf(g9 / 4)), t(r'$r=2R$, $g=\dfrac{<<g>>}{4}=<<q>>$ N kg$^{-1}$ \quad 1A', g=sf(g9), q=sf(g9 / 4)), '1A')]))

# FS10 難：行星與衞星之間的零引力場點（附圖）
d10 = 4.5e8
x10 = d10 * 8 / 9
fig10 = lambda L: fig_line(L, [(0, 0.75, {'zh': '行星 X', 'en': 'planet X'}[L]), (6.5, 0.3, {'zh': '衞星 Y', 'en': 'moon Y'}[L])], [(5.78, 'N')],
                           [(0, 5.78, -1.05, '$x$'), (0, 6.5, -1.75, r'$4.5\times10^{8}$ m')])
Q.append(SQ(3, T,
    r'行星 X 的質量是其衞星 Y 的 64 倍，兩者中心相距 $4.5\times10^{8}$ m。在 X 和 Y 中心連線上的 N 點，合引力場強度為零，N 與 X 中心相距 $x$，如圖 1 所示。',
    r'The mass of planet X is 64 times that of its moon Y, and their centres are $4.5\times10^{8}$ m apart. At point N on the line joining their centres, the resultant gravitational field strength is zero. N is a distance $x$ from the centre of X, as shown in Figure 1.',
    [P(2, 3, r'求 $x$。', r'Find $x$.',
       t(r'$\dfrac{G(64M)}{x^2}=\dfrac{GM}{(d-x)^2}$，$\dfrac{x}{d-x}=8$ \quad 1M\\ $x=\dfrac{8}{9}d=<<x>>$ m \quad 1A', x=sci(x10)),
       t(r'$\dfrac{G(64M)}{x^2}=\dfrac{GM}{(d-x)^2}$, $\dfrac{x}{d-x}=8$ \quad 1M\\ $x=\dfrac{8}{9}d=<<x>>$ m \quad 1A', x=sci(x10)), '1M+1A'),
     P(2, 2, r'一名學生說：「N 點的合引力場強度為零，所以 N 點沒有引力場。」評論這個說法。', r'A student says, ‘The resultant gravitational field strength at N is zero, so there is no gravitational field at N.’ Comment on this statement.',
       r'不正確。X 和 Y 在 N 點各自產生引力場 \quad 1\\ 兩個引力場大小相等、方向相反，只是合起來為零 \quad 1',
       r'Incorrect. X and Y each produce a gravitational field at N \quad 1\\ The two fields are equal in size and opposite in direction, so only their resultant is zero \quad 1', '1+1'),
     P(2, 2, r'若 Y 的質量增大（其他不變），N 點的位置會怎樣改變？解釋你的答案。', r'If the mass of Y increases (all else unchanged), how will the position of N change? Explain your answer.',
       r'N 點移近 X（$x$ 減小）\quad 1\\ Y 的引力場在每一點都增強，要在離 Y 較遠、X 的引力場較強之處，兩者才能相等 \quad 1',
       r'N moves closer to X ($x$ decreases) \quad 1\\ Y’s field becomes stronger everywhere, so the two fields balance only at a point farther from Y, where X’s field is stronger \quad 1', '1+1')],
    cap_zh='圖 1', cap_en='Figure 1', fig_zh=fig10('zh'), fig_en=fig10('en')))

# FS11 難：同密度關係及跳高
rr11, dd11 = 0.53, 0.71
g11 = G0 * rr11 * dd11
hj11 = 0.45 * G0 / g11
Q.append(SQ(3, T,
    r'把行星視為密度均勻的球體，平均密度為 $\rho$，半徑為 $R$。',
    r'A planet is treated as a sphere of uniform density $\rho$ and radius $R$.',
    [P(2, 3, r'證明行星表面的引力場強度為 $g=\dfrac{4}{3}\pi G\rho R$。', r'Show that the gravitational field strength at the planet’s surface is $g=\dfrac{4}{3}\pi G\rho R$.',
       r'$M=\rho\times\dfrac{4}{3}\pi R^3$ \quad 1M\\ $g=\dfrac{GM}{R^2}=\dfrac{G\rho\cdot\frac{4}{3}\pi R^3}{R^2}=\dfrac{4}{3}\pi G\rho R$ \quad 1',
       r'$M=\rho\times\dfrac{4}{3}\pi R^3$ \quad 1M\\ $g=\dfrac{GM}{R^2}=\dfrac{G\rho\cdot\frac{4}{3}\pi R^3}{R^2}=\dfrac{4}{3}\pi G\rho R$ \quad 1', '1M+1'),
     P(2, 2, r'某行星的半徑是地球的 0.53 倍，平均密度是地球的 0.71 倍。求該行星表面的引力場強度。（地球表面的引力場強度 $=9.81$ N kg$^{-1}$）', r'A planet has 0.53 times the Earth’s radius and 0.71 times its average density. Find the gravitational field strength at the planet’s surface. (Gravitational field strength at the Earth’s surface $=9.81$ N kg$^{-1}$.)',
       t(r'$g\propto\rho R$ \quad 1M\\ $g=9.81\times0.53\times0.71=<<g>>$ N kg$^{-1}$ \quad 1A', g=sf(g11)),
       t(r'$g\propto\rho R$ \quad 1M\\ $g=9.81\times0.53\times0.71=<<g>>$ N kg$^{-1}$ \quad 1A', g=sf(g11)), '1M+1A'),
     P(2, 3, r'一名太空人在地球上能把重心垂直跳高 0.45 m。假設他在該行星上起跳的速率相同，估算他在該行星上能跳多高。不計空氣阻力。', r'An astronaut can raise his centre of gravity by 0.45 m in a vertical jump on the Earth. Assuming he takes off with the same speed on the planet, estimate how high he can jump there. Neglect air resistance.',
       t(r'$v^2=2gh$，起跳速率相同，$h\propto\dfrac{1}{g}$ \quad 1M\\ $h=0.45\times\dfrac{9.81}{<<g>>}=<<h>>$ m \quad 1A', g=sf(g11), h=sf(hj11)),
       t(r'$v^2=2gh$; with the same take-off speed, $h\propto\dfrac{1}{g}$ \quad 1M\\ $h=0.45\times\dfrac{9.81}{<<g>>}=<<h>>$ m \quad 1A', g=sf(g11), h=sf(hj11)), '1M+1A')]))

# FS12 中：已知 g 求位置
g12, m12 = 2.45, 800.0
r12 = math.sqrt(GM / g12)
Q.append(SQ(2, T,
    r'一艘質量為 800 kg 的太空船位於地球上空某處，該處地球的引力場強度為 2.45 N kg$^{-1}$。' + GIVZ,
    r'A spacecraft of mass 800 kg is at a position above the Earth where the Earth’s gravitational field strength is 2.45 N kg$^{-1}$.' + GIVE,
    [P(2, 2, r'求太空船與地心的距離。', r'Find the distance of the spacecraft from the centre of the Earth.',
       t(r'$r=\sqrt{\dfrac{GM}{g}}=\sqrt{\dfrac{(6.67\times10^{-11})(5.97\times10^{24})}{2.45}}$ \quad 1M\\ $=<<r>>$ m \quad 1A', r=sci(r12)),
       t(r'$r=\sqrt{\dfrac{GM}{g}}=\sqrt{\dfrac{(6.67\times10^{-11})(5.97\times10^{24})}{2.45}}$ \quad 1M\\ $=<<r>>$ m \quad 1A', r=sci(r12)), '1M+1A'),
     P(1, 1, r'求太空船離地面的高度。', r'Find the height of the spacecraft above the Earth’s surface.',
       t(r'$h=r-R=<<h>>$ m \quad 1A', h=sci(r12 - RE)), t(r'$h=r-R=<<h>>$ m \quad 1A', h=sci(r12 - RE)), '1A'),
     P(1, 1, r'求太空船所受的地球引力。', r'Find the gravitational force of the Earth on the spacecraft.',
       t(r'$F=mg=800\times2.45=<<F>>$ N \quad 1A', F=sf(m12 * g12)), t(r'$F=mg=800\times2.45=<<F>>$ N \quad 1A', F=sf(m12 * g12)), '1A')]))

# FS13 中：不同高度的 g（附表）
R13s, g13s = 2.4e6, 4.5
hs13 = [0, 1.2e6, 2.4e6, 4.8e6]
gv13 = [g13s * (R13s / (R13s + x)) ** 2 for x in hs13]
tab13 = lambda L: fig_table(L, [({'zh': r'高度 $h$ / $10^{6}$ m', 'en': r'height $h$ / $10^{6}$ m'}, ['0', '1.2', '2.4', '4.8']),
                                ({'zh': r'$g$ / N kg$^{-1}$', 'en': r'$g$ / N kg$^{-1}$'}, [sf(gv13[0], 2), sf(gv13[1], 2), '?', sf(gv13[3], 2)])], hw=3.2, cw=1.3)
M13 = g13s * R13s ** 2 / G
Q.append(SQ(2, T,
    r'某行星的半徑為 $2.4\times10^{6}$ m。下表列出在該行星表面上空不同高度 $h$ 的引力場強度 $g$。' + GZ,
    r'A planet has a radius of $2.4\times10^{6}$ m. The table shows the gravitational field strength $g$ at different heights $h$ above its surface.' + GE,
    [P(2, 2, r'求表中 $h=2.4\times10^{6}$ m 時的 $g$。', r'Find $g$ at $h=2.4\times10^{6}$ m in the table.',
       t(r'$r=2R$ \quad 1M\\ $g=\dfrac{4.5}{4}=<<g>>$ N kg$^{-1}$ \quad 1A', g=sf(gv13[2])), t(r'$r=2R$ \quad 1M\\ $g=\dfrac{4.5}{4}=<<g>>$ N kg$^{-1}$ \quad 1A', g=sf(gv13[2])), '1M+1A'),
     P(2, 2, r'$h$ 由 $2.4\times10^{6}$ m 加倍至 $4.8\times10^{6}$ m 時，$g$ 並沒有變為 $\dfrac{1}{4}$。解釋原因。', r'When $h$ doubles from $2.4\times10^{6}$ m to $4.8\times10^{6}$ m, $g$ does not become $\dfrac{1}{4}$ of its value. Explain why.',
       r'$g\propto\dfrac{1}{r^2}$，$r$ 是與行星中心的距離，不是高度 \quad 1\\ $r$ 只由 $2R$ 增至 $3R$（1.5 倍），所以 $g$ 變為 $\dfrac{1}{1.5^2}=\dfrac{4}{9}$，而不是 $\dfrac{1}{4}$ \quad 1',
       r'$g\propto\dfrac{1}{r^2}$, where $r$ is the distance from the planet’s centre, not the height \quad 1\\ $r$ only increases from $2R$ to $3R$ (1.5 times), so $g$ becomes $\dfrac{1}{1.5^2}=\dfrac{4}{9}$ of its value, not $\dfrac{1}{4}$ \quad 1', '1+1'),
     P(2, 2, r'求行星的質量。', r'Find the mass of the planet.',
       t(r'$M=\dfrac{gR^2}{G}=\dfrac{(4.5)(2.4\times10^{6})^2}{6.67\times10^{-11}}$ \quad 1M\\ $=<<M>>$ kg \quad 1A', M=sci(M13)),
       t(r'$M=\dfrac{gR^2}{G}=\dfrac{(4.5)(2.4\times10^{6})^2}{6.67\times10^{-11}}$ \quad 1M\\ $=<<M>>$ kg \quad 1A', M=sci(M13)), '1M+1A')],
    fig_zh=tab13('zh'), fig_en=tab13('en')))

# FS14 中：火箭載荷的重量
m14 = 500.0
h14 = 3.2e6
w14 = m14 * G0 * (RE / (RE + h14)) ** 2
Q.append(SQ(2, T,
    r'一枚火箭把一個 500 kg 的科學儀器送往太空。' + G0Z,
    r'A rocket carries a 500 kg scientific instrument into space.' + G0E,
    [P(2, 2, r'計算儀器在離地面 3200 km 處所受的地球引力。', r'Calculate the gravitational force of the Earth on the instrument at 3200 km above the ground.',
       t(r'$g=9.81\times\left(\dfrac{6.37}{6.37+3.20}\right)^2=<<g>>$ N kg$^{-1}$ \quad 1M\\ $F=500\times<<g>>=<<F>>$ N \quad 1A', g=sf(G0 * (RE / (RE + h14)) ** 2), F=sf(w14)),
       t(r'$g=9.81\times\left(\dfrac{6.37}{6.37+3.20}\right)^2=<<g>>$ N kg$^{-1}$ \quad 1M\\ $F=500\times<<g>>=<<F>>$ N \quad 1A', g=sf(G0 * (RE / (RE + h14)) ** 2), F=sf(w14)), '1M+1A'),
     P(2, 2, r'在離地面多高處，儀器所受的地球引力是地面時的 $\dfrac{1}{9}$？', r'At what height above the ground is the gravitational force on the instrument $\dfrac{1}{9}$ of that on the ground?',
       t(r'$\left(\dfrac{R}{r}\right)^2=\dfrac{1}{9}$，$r=3R$ \quad 1M\\ 高度 $=2R=<<h>>$ m \quad 1A', h=sci(2 * RE)), t(r'$\left(\dfrac{R}{r}\right)^2=\dfrac{1}{9}$, $r=3R$ \quad 1M\\ height $=2R=<<h>>$ m \quad 1A', h=sci(2 * RE)), '1M+1A'),
     P(1, 2, r'儀器上升時，它的加速度一直向上。一名學生說：「既然儀器向上加速，它所受的地球引力一定是零。」指出這個說法的錯誤。', r'As the instrument rises, its acceleration is upwards. A student says, ‘Since the instrument accelerates upwards, the Earth’s gravitational force on it must be zero.’ Point out the mistake in this statement.',
       r'向上加速只表示火箭的推力大於地球的引力；地球的引力仍然存在，只是隨高度減小 \quad 1', r'An upward acceleration only means the thrust exceeds the Earth’s pull; the gravitational force still exists and merely decreases with height \quad 1', '1')]))

# FS15 中：氣態巨行星的表面 g
kM, kR = 95, 9.45
g15 = G0 * kM / kR ** 2
Q.append(SQ(2, T,
    r'土星的質量約是地球的 95 倍，半徑約是地球的 9.45 倍。（地球表面的引力場強度 $=9.81$ N kg$^{-1}$）',
    r'The mass of Saturn is about 95 times that of the Earth and its radius is about 9.45 times that of the Earth. (Gravitational field strength at the Earth’s surface $=9.81$ N kg$^{-1}$)',
    [P(2, 2, r'估算土星「表面」（雲層頂部）的引力場強度。', r'Estimate the gravitational field strength at the ‘surface’ (cloud tops) of Saturn.',
       t(r'$g\propto\dfrac{M}{R^2}$ \quad 1M\\ $g=9.81\times\dfrac{95}{9.45^2}=<<g>>$ N kg$^{-1}$ \quad 1A', g=sf(g15)),
       t(r'$g\propto\dfrac{M}{R^2}$ \quad 1M\\ $g=9.81\times\dfrac{95}{9.45^2}=<<g>>$ N kg$^{-1}$ \quad 1A', g=sf(g15)), '1M+1A'),
     P(1, 1, r'一部 80 kg 的探測器在土星雲層頂部所受的重量是多少？', r'What is the weight of an 80 kg probe at Saturn’s cloud tops?',
       t(r'$W=80\times<<g>>=<<W>>$ N \quad 1A', g=sf(g15), W=sf(80 * g15)), t(r'$W=80\times<<g>>=<<W>>$ N \quad 1A', g=sf(g15), W=sf(80 * g15)), '1A'),
     P(1, 2, r'土星的質量比地球大得多，但雲層頂部的引力場強度卻與地球表面相若。解釋原因。', r'Saturn is far more massive than the Earth, yet the field strength at its cloud tops is similar to that at the Earth’s surface. Explain why.',
       r'$g\propto\dfrac{M}{R^2}$；土星的半徑也大得多，$R^2$ 約為地球的 89 倍，抵消了質量大 95 倍的效果 \quad 1', r'$g\propto\dfrac{M}{R^2}$; Saturn’s radius is also much larger, and $R^2$ is about 89 times the Earth’s, which offsets the 95 times larger mass \quad 1', '1')]))
assert abs(kR ** 2 - 89.3) < 0.1

# FS16 中：太空船所在處的 g（附圖）
h16 = 6.0e5
g16b = GM / (RE + h16) ** 2
Q.append(SQ(2, T,
    r'一艘太空船在離地面 600 km 處，如圖 1 所示。' + GIVZ,
    r'A spacecraft is 600 km above the Earth’s surface, as shown in Figure 1.' + GIVE,
    [P(2, 2, r'計算太空船所在處的地球引力場強度。', r'Calculate the Earth’s gravitational field strength at the position of the spacecraft.',
       t(r'$r=6.37\times10^{6}+6.0\times10^{5}=6.97\times10^{6}$ m \quad 1M\\ $g=\dfrac{(6.67\times10^{-11})(5.97\times10^{24})}{(6.97\times10^{6})^2}=<<g>>$ N kg$^{-1}$ \quad 1A', g=sf(g16b)),
       t(r'$r=6.37\times10^{6}+6.0\times10^{5}=6.97\times10^{6}$ m \quad 1M\\ $g=\dfrac{(6.67\times10^{-11})(5.97\times10^{24})}{(6.97\times10^{6})^2}=<<g>>$ N kg$^{-1}$ \quad 1A', g=sf(g16b)), '1M+1A'),
     P(1, 1, r'(a) 的答案是地面引力場強度（9.81 N kg$^{-1}$）的百分之幾？', r'What percentage of the field strength at the ground (9.81 N kg$^{-1}$) is your answer in (a)?',
       t(r'$\dfrac{<<g>>}{9.81}\times100\%=<<p>>$% \quad 1A', g=sf(g16b), p=sf(g16b / G0 * 100, 2)), t(r'$\dfrac{<<g>>}{9.81}\times100\%=<<p>>$% \quad 1A', g=sf(g16b), p=sf(g16b / G0 * 100, 2)), '1A'),
     P(1, 2, r'一名學生說：「太空中沒有引力。」根據以上結果評論這個說法。', r'A student says, ‘There is no gravity in space.’ Comment on this statement using the results above.',
       r'不正確。在 600 km 高空，地球的引力場強度仍約為地面的 84%，太空船仍受很大的地球引力 \quad 1', r'Incorrect. At 600 km the Earth’s field strength is still about 84% of its surface value, so the spacecraft still experiences a large gravitational force \quad 1', '1')],
    cap_zh='圖 1', cap_en='Figure 1',
    fig_zh=fig_earth('zh', [(0.9, '太空船', '600 km')], Rlab=r'$6.37\times10^{6}$ m'),
    fig_en=fig_earth('en', [(0.9, 'spacecraft', '600 km')], Rlab=r'$6.37\times10^{6}$ m')))
assert sf(g16b / G0 * 100, 2) == '84'

# FS17 中：行星與衞星之間一點的合 g（附圖）
MX, MY, d17, y17 = 6.0e24, 2.0e23, 5.0e8, 1.0e8
gX = G * MX / (d17 - y17) ** 2
gY = G * MY / y17 ** 2
fig17 = lambda L: fig_line(L, [(0, 0.75, {'zh': '行星 X', 'en': 'planet X'}[L]), (6.5, 0.3, {'zh': '衞星 Y', 'en': 'moon Y'}[L])], [(5.2, 'P')],
                           [(5.2, 6.5, -0.75, r'$1.0\times10^{8}$ m'), (0, 6.5, -1.45, r'$5.0\times10^{8}$ m')])
Q.append(SQ(2, T,
    r'行星 X 的質量為 $6.0\times10^{24}$ kg，其衞星 Y 的質量為 $2.0\times10^{23}$ kg，兩者中心相距 $5.0\times10^{8}$ m。P 點位於兩者中心的連線上，與 Y 中心相距 $1.0\times10^{8}$ m，如圖 1 所示。' + GZ,
    r'Planet X has a mass of $6.0\times10^{24}$ kg and its moon Y has a mass of $2.0\times10^{23}$ kg. Their centres are $5.0\times10^{8}$ m apart. Point P is on the line joining their centres, $1.0\times10^{8}$ m from the centre of Y, as shown in Figure 1.' + GE,
    [P(2, 3, r'分別計算 X 和 Y 在 P 點產生的引力場強度。', r'Calculate the gravitational field strengths at P due to X and due to Y.',
       t(r'$g_X=\dfrac{(6.67\times10^{-11})(6.0\times10^{24})}{(4.0\times10^{8})^2}=<<a>>$ N kg$^{-1}$ \quad 1A\\ $g_Y=\dfrac{(6.67\times10^{-11})(2.0\times10^{23})}{(1.0\times10^{8})^2}=<<b>>$ N kg$^{-1}$ \quad 1A', a=sci(gX), b=sci(gY)),
       t(r'$g_X=\dfrac{(6.67\times10^{-11})(6.0\times10^{24})}{(4.0\times10^{8})^2}=<<a>>$ N kg$^{-1}$ \quad 1A\\ $g_Y=\dfrac{(6.67\times10^{-11})(2.0\times10^{23})}{(1.0\times10^{8})^2}=<<b>>$ N kg$^{-1}$ \quad 1A', a=sci(gX), b=sci(gY)), '1A+1A'),
     P(2, 2, r'求 P 點的合引力場強度的大小和方向。', r'Find the magnitude and direction of the resultant gravitational field strength at P.',
       t(r'$g=<<a>>-<<b>>=<<c>>$ N kg$^{-1}$ \quad 1A\\ 指向 X \quad 1A', a=sci(gX), b=sci(gY), c=sci(gX - gY)),
       t(r'$g=<<a>>-<<b>>=<<c>>$ N kg$^{-1}$ \quad 1A\\ towards X \quad 1A', a=sci(gX), b=sci(gY), c=sci(gX - gY)), '1A+1A'),
     P(1, 2, r'在 X 和 Y 之間，合引力場強度為零的位置在 P 點的哪一側？解釋你的答案。', r'Between X and Y, on which side of P is the point of zero resultant field strength? Explain your answer.',
       r'在 P 與 Y 之間（P 靠 Y 的一側）：在 P 點 X 的引力場仍較強，要更接近 Y，Y 的引力場才能增至與 X 的相等 \quad 1',
       r'Between P and Y (on the Y side of P): at P the field of X is still stronger, so one must move closer to Y for Y’s field to increase to equal that of X \quad 1', '1')],
    cap_zh='圖 1', cap_en='Figure 1', fig_zh=fig17('zh'), fig_en=fig17('en')))

# FS18 中：g 對高度 h 的線圖（附圖）
ch = [(x, G0 / (1 + x) ** 2) for x in [0.05 * i for i in range(41)]]
XLh = {'zh': r'$h$ / $R$', 'en': r'$h$ / $R$'}
gh = lambda L: fig_graph(L, 2, 10, 0.1, 0.5, 3.0, 0.6, XLh, YL, [0, 0.5, 1.0, 1.5, 2.0], range(0, 11, 2), curve=ch)
Q.append(SQ(2, T,
    r'圖 1 顯示地球的引力場強度 $g$ 隨離地面高度 $h$ 的變化，$R$ 為地球半徑。',
    r'Figure 1 shows how the Earth’s gravitational field strength $g$ varies with the height $h$ above the ground, where $R$ is the radius of the Earth.',
    [P(1, 1, r'由線圖讀出 $h=R$ 時的 $g$。', r'Read from the graph the value of $g$ when $h=R$.',
       r'約 2.5 N kg$^{-1}$（接受 2.4–2.6）\quad 1A', r'About 2.5 N kg$^{-1}$ (accept 2.4–2.6) \quad 1A', '1A'),
     P(2, 3, r'一名學生說：「$g$ 與 $h^2$ 成反比，所以 $h=2R$ 時的 $g$ 是 $h=R$ 時的 $\dfrac{1}{4}$。」利用線圖或計算，說明這個說法錯誤。', r'A student says, ‘$g$ is inversely proportional to $h^2$, so $g$ at $h=2R$ is $\dfrac{1}{4}$ of that at $h=R$.’ Use the graph or a calculation to show that this is wrong.',
       t(r'按學生的說法，$h=2R$ 時 $g\approx\dfrac{2.45}{4}=0.61$ N kg$^{-1}$ \quad 1\\ 但線圖（或 $g=\dfrac{9.81}{3^2}$）顯示 $g\approx<<g>>$ N kg$^{-1}$，兩者不符；$g$ 與 $r^2=(R+h)^2$ 成反比，不是與 $h^2$ 成反比 \quad 1', g=sf(G0 / 9)),
       t(r'By the student’s claim, $g\approx\dfrac{2.45}{4}=0.61$ N kg$^{-1}$ at $h=2R$ \quad 1\\ But the graph (or $g=\dfrac{9.81}{3^2}$) shows $g\approx<<g>>$ N kg$^{-1}$, which does not agree; $g$ is inversely proportional to $r^2=(R+h)^2$, not to $h^2$ \quad 1', g=sf(G0 / 9)), '1+1'),
     P(2, 2, r'由線圖可見，$h$ 很小時線圖接近水平。解釋這對在地面附近的實驗有甚麼意義。', r'The graph is nearly horizontal when $h$ is small. Explain what this means for experiments near the ground.',
       r'$h\ll R$ 時 $g$ 幾乎不變（約 9.81 N kg$^{-1}$）\quad 1\\ 所以在地面附近（例如實驗室內或高樓上）可把 $g$ 當作常數 \quad 1',
       r'When $h\ll R$, $g$ is almost constant (about 9.81 N kg$^{-1}$) \quad 1\\ So $g$ can be treated as constant near the ground (e.g. in a laboratory or on a tall building) \quad 1', '1+1')],
    cap_zh='圖 1', cap_en='Figure 1', fig_zh=gh('zh'), fig_en=gh('en')))

# FS19 難：由兩個高度的 g 求行星半徑及質量（附表）
ha, hb, ga, gb = 2.0e6, 6.0e6, 3.20, 0.80
kk = math.sqrt(ga / gb)
R19 = (hb - kk * ha) / (kk - 1)
M19 = ga * (R19 + ha) ** 2 / G
tab19 = lambda L: fig_table(L, [({'zh': '位置', 'en': 'Position'}, ['A', 'B']),
                                ({'zh': '離表面高度 / m', 'en': 'height above surface / m'}, [r'$2.0\times10^{6}$', r'$6.0\times10^{6}$']),
                                ({'zh': r'$g$ / N kg$^{-1}$', 'en': r'$g$ / N kg$^{-1}$'}, ['3.20', '0.80'])], hw=4.6, cw=2.0)
Q.append(SQ(3, T,
    r'一部探測器在某行星上空兩個位置 A 和 B 量度該行星的引力場強度 $g$，結果如下表。行星的半徑 $R$ 未知。' + GZ,
    r'A probe measures the gravitational field strength $g$ of a planet at two positions A and B above the planet. The results are shown in the table. The radius $R$ of the planet is unknown.' + GE,
    [P(3, 4, r'證明 $R=2.0\times10^{6}$ m。', r'Show that $R=2.0\times10^{6}$ m.',
       r'$\dfrac{g_A}{g_B}=\left(\dfrac{R+6.0\times10^{6}}{R+2.0\times10^{6}}\right)^2$ \quad 1M\\ $\dfrac{R+6.0\times10^{6}}{R+2.0\times10^{6}}=\sqrt{\dfrac{3.20}{0.80}}=2$ \quad 1M\\ $R+6.0\times10^{6}=2R+4.0\times10^{6}$，所以 $R=2.0\times10^{6}$ m \quad 1',
       r'$\dfrac{g_A}{g_B}=\left(\dfrac{R+6.0\times10^{6}}{R+2.0\times10^{6}}\right)^2$ \quad 1M\\ $\dfrac{R+6.0\times10^{6}}{R+2.0\times10^{6}}=\sqrt{\dfrac{3.20}{0.80}}=2$ \quad 1M\\ $R+6.0\times10^{6}=2R+4.0\times10^{6}$, so $R=2.0\times10^{6}$ m \quad 1', '1M+1M+1'),
     P(2, 2, r'求行星的質量。', r'Find the mass of the planet.',
       t(r'$M=\dfrac{g_Ar_A^2}{G}=\dfrac{(3.20)(4.0\times10^{6})^2}{6.67\times10^{-11}}$ \quad 1M\\ $=<<M>>$ kg \quad 1A', M=sci(M19)),
       t(r'$M=\dfrac{g_Ar_A^2}{G}=\dfrac{(3.20)(4.0\times10^{6})^2}{6.67\times10^{-11}}$ \quad 1M\\ $=<<M>>$ kg \quad 1A', M=sci(M19)), '1M+1A'),
     P(1, 1, r'求行星表面的引力場強度。', r'Find the gravitational field strength at the planet’s surface.',
       t(r'$g_0=3.20\times\left(\dfrac{4.0}{2.0}\right)^2=<<g>>$ N kg$^{-1}$ \quad 1A', g=sf(ga * 4)), t(r'$g_0=3.20\times\left(\dfrac{4.0}{2.0}\right)^2=<<g>>$ N kg$^{-1}$ \quad 1A', g=sf(ga * 4)), '1A')],
    fig_zh=tab19('zh'), fig_en=tab19('en')))
assert abs(kk - 2) < 1e-12 and abs(R19 - 2.0e6) < 1

# FS20 難：與地球表面 g 相同但密度較小的行星
k20 = 0.80
Rr = 1 / k20
Mr = Rr ** 3 * k20
Q.append(SQ(3, T,
    r'把行星視為密度均勻的球體，表面的引力場強度 $g=\dfrac{4}{3}\pi G\rho R$，其中 $\rho$ 為平均密度，$R$ 為半徑。行星 K 表面的引力場強度與地球表面的相同，但 K 的平均密度只有地球的 0.80 倍。',
    r'Treating a planet as a sphere of uniform density, the gravitational field strength at its surface is $g=\dfrac{4}{3}\pi G\rho R$, where $\rho$ is the average density and $R$ is the radius. The gravitational field strength at the surface of planet K is the same as that at the Earth’s surface, but the average density of K is only 0.80 times that of the Earth.',
    [P(2, 2, r'求 K 的半徑與地球半徑之比。', r'Find the ratio of the radius of K to that of the Earth.',
       r'$g$ 相同，$\rho R$ 相同 \quad 1M\\ $\dfrac{R_K}{R_E}=\dfrac{1}{0.80}=1.25$ \quad 1A', r'Same $g$ means the same $\rho R$ \quad 1M\\ $\dfrac{R_K}{R_E}=\dfrac{1}{0.80}=1.25$ \quad 1A', '1M+1A'),
     P(2, 2, r'求 K 的質量與地球質量之比。', r'Find the ratio of the mass of K to that of the Earth.',
       t(r'$M\propto\rho R^3$ \quad 1M\\ $\dfrac{M_K}{M_E}=0.80\times1.25^3=<<k>>$ \quad 1A', k=sf(Mr)),
       t(r'$M\propto\rho R^3$ \quad 1M\\ $\dfrac{M_K}{M_E}=0.80\times1.25^3=<<k>>$ \quad 1A', k=sf(Mr)), '1M+1A'),
     P(2, 2, r'在離 K 中心 $2R_K$ 處和離地心 $2R_E$ 處，哪一處的引力場強度較大？解釋你的答案。', r'Which has the larger gravitational field strength: a point $2R_K$ from the centre of K or a point $2R_E$ from the centre of the Earth? Explain your answer.',
       r'兩處相同 \quad 1\\ 兩處都在離中心 2 倍半徑處，$g=\dfrac{g_0}{4}$，而兩個行星表面的 $g_0$ 相同 \quad 1',
       r'They are the same \quad 1\\ Both points are at twice the radius from the centre, so $g=\dfrac{g_0}{4}$, and the two planets have the same surface $g_0$ \quad 1', '1+1')]))

# =====================================================================
# 引力場強度 S（13）
# =====================================================================
T = 'field'

# FSa 易：海王星表面 g
gNe = G * 1.02e26 / 2.48e7 ** 2
Q.append(S(1, T, 2, 3,
    r'海王星的質量為 $1.02\times10^{26}$ kg，半徑為 $2.48\times10^{7}$ m。計算海王星「表面」（雲層頂部）的引力場強度。' + GZ,
    r'Neptune has a mass of $1.02\times10^{26}$ kg and a radius of $2.48\times10^{7}$ m. Calculate the gravitational field strength at the ‘surface’ (cloud tops) of Neptune.' + GE,
    t(r'$g=\dfrac{GM}{R^2}=\dfrac{(6.67\times10^{-11})(1.02\times10^{26})}{(2.48\times10^{7})^2}$ \quad 1M\\ $=<<g>>$ N kg$^{-1}$ \quad 1A', g=sf(gNe)),
    t(r'$g=\dfrac{GM}{R^2}=\dfrac{(6.67\times10^{-11})(1.02\times10^{26})}{(2.48\times10^{7})^2}$ \quad 1M\\ $=<<g>>$ N kg$^{-1}$ \quad 1A', g=sf(gNe))))

# FSb 易：木衞三上的重量
gMe = G * 1.48e23 / 2.63e6 ** 2
Q.append(S(1, T, 3, 4,
    r'木衞三（木星的一顆衞星）的質量為 $1.48\times10^{23}$ kg，半徑為 $2.63\times10^{6}$ m。求一名 75 kg 的太空人在木衞三表面的重量。' + GZ,
    r'Ganymede, a moon of Jupiter, has a mass of $1.48\times10^{23}$ kg and a radius of $2.63\times10^{6}$ m. Find the weight of a 75 kg astronaut on the surface of Ganymede.' + GE,
    t(r'$g=\dfrac{(6.67\times10^{-11})(1.48\times10^{23})}{(2.63\times10^{6})^2}$ \quad 1M\\ $=<<g>>$ N kg$^{-1}$ \quad 1A\\ $W=mg=75\times<<g>>=<<W>>$ N \quad 1A', g=sf(gMe), W=sf(75 * float(sf(gMe)))),
    t(r'$g=\dfrac{(6.67\times10^{-11})(1.48\times10^{23})}{(2.63\times10^{6})^2}$ \quad 1M\\ $=<<g>>$ N kg$^{-1}$ \quad 1A\\ $W=mg=75\times<<g>>=<<W>>$ N \quad 1A', g=sf(gMe), W=sf(75 * float(sf(gMe))))))
assert sf(75 * gMe) == sf(75 * float(sf(gMe)))

# FSc 易：離地面 2000 km
gc2 = G0 * (RE / (RE + 2.0e6)) ** 2
Q.append(S(1, T, 2, 3,
    r'求離地面 2000 km 處的地球引力場強度。' + G0Z,
    r'Find the Earth’s gravitational field strength at 2000 km above the ground.' + G0E,
    t(r'$r=6.37\times10^{6}+2.00\times10^{6}=8.37\times10^{6}$ m \quad 1M\\ $g=9.81\times\left(\dfrac{6.37}{8.37}\right)^2=<<g>>$ N kg$^{-1}$ \quad 1A', g=sf(gc2)),
    t(r'$r=6.37\times10^{6}+2.00\times10^{6}=8.37\times10^{6}$ m \quad 1M\\ $g=9.81\times\left(\dfrac{6.37}{8.37}\right)^2=<<g>>$ N kg$^{-1}$ \quad 1A', g=sf(gc2))))

# FSd 易：由力求 g，再求另一物體的力
Q.append(S(1, T, 2, 3,
    r'一個 8.0 kg 的儀器放在某星體附近的 Y 點時，所受該星體的引力為 12 N。若改把一個 30 kg 的儀器放在 Y 點，它所受該星體的引力是多少？',
    r'An 8.0 kg instrument placed at point Y near a celestial body experiences a gravitational force of 12 N from the body. If a 30 kg instrument is placed at Y instead, what gravitational force does it experience from the body?',
    r'$g=\dfrac{F}{m}=\dfrac{12}{8.0}=1.5$ N kg$^{-1}$ \quad 1M\\ $F=30\times1.5=45$ N \quad 1A',
    r'$g=\dfrac{F}{m}=\dfrac{12}{8.0}=1.5$ N kg$^{-1}$ \quad 1M\\ $F=30\times1.5=45$ N \quad 1A'))

# FSe 中：g = 3.00 N/kg 的高度
re3 = math.sqrt(GM / 3.00)
Q.append(S(2, T, 3, 4,
    r'在離地面多高處，地球的引力場強度為 3.00 N kg$^{-1}$？' + GIVZ,
    r'At what height above the ground is the Earth’s gravitational field strength 3.00 N kg$^{-1}$?' + GIVE,
    t(r'$3.00=\dfrac{GM}{r^2}$ \quad 1M\\ $r=\sqrt{\dfrac{(6.67\times10^{-11})(5.97\times10^{24})}{3.00}}=<<r>>$ m \quad 1M\\ 高度 $=r-R=<<h>>$ m \quad 1A', r=sci(re3), h=sci(re3 - RE)),
    t(r'$3.00=\dfrac{GM}{r^2}$ \quad 1M\\ $r=\sqrt{\dfrac{(6.67\times10^{-11})(5.97\times10^{24})}{3.00}}=<<r>>$ m \quad 1M\\ height $=r-R=<<h>>$ m \quad 1A', r=sci(re3), h=sci(re3 - RE))))

# FSf 中：給直徑求質量
Mf = 7.2 * 4.5e6 ** 2 / G
Q.append(S(2, T, 2, 3,
    r'某行星的直徑為 $9.0\times10^{6}$ m，表面的引力場強度為 7.2 N kg$^{-1}$。求該行星的質量。' + GZ,
    r'A planet has a diameter of $9.0\times10^{6}$ m and the gravitational field strength at its surface is 7.2 N kg$^{-1}$. Find the mass of the planet.' + GE,
    t(r'$R=4.5\times10^{6}$ m；$M=\dfrac{gR^2}{G}=\dfrac{(7.2)(4.5\times10^{6})^2}{6.67\times10^{-11}}$ \quad 1M\\ $=<<M>>$ kg \quad 1A', M=sci(Mf)),
    t(r'$R=4.5\times10^{6}$ m; $M=\dfrac{gR^2}{G}=\dfrac{(7.2)(4.5\times10^{6})^2}{6.67\times10^{-11}}$ \quad 1M\\ $=<<M>>$ kg \quad 1A', M=sci(Mf))))

# FSg 中：月球的平均密度
rhoM = 3 * 1.62 / (4 * PI * G * 1.74e6)
Q.append(S(2, T, 3, 4,
    r'月球表面的引力場強度為 1.62 N kg$^{-1}$，半徑為 $1.74\times10^{6}$ m。把月球視為均勻球體，求月球的平均密度。' + GZ,
    r'The gravitational field strength at the Moon’s surface is 1.62 N kg$^{-1}$ and its radius is $1.74\times10^{6}$ m. Treating the Moon as a uniform sphere, find its average density.' + GE,
    t(r'$M=\dfrac{gR^2}{G}=\dfrac{(1.62)(1.74\times10^{6})^2}{6.67\times10^{-11}}=<<M>>$ kg \quad 1M\\ $\rho=\dfrac{M}{\frac{4}{3}\pi R^3}$ \quad 1M\\ $=<<d>>$ kg m$^{-3}$ \quad 1A', M=sci(1.62 * 1.74e6 ** 2 / G), d=sci(rhoM)),
    t(r'$M=\dfrac{gR^2}{G}=\dfrac{(1.62)(1.74\times10^{6})^2}{6.67\times10^{-11}}=<<M>>$ kg \quad 1M\\ $\rho=\dfrac{M}{\frac{4}{3}\pi R^3}$ \quad 1M\\ $=<<d>>$ kg m$^{-3}$ \quad 1A', M=sci(1.62 * 1.74e6 ** 2 / G), d=sci(rhoM))))

# FSh 中：火星上空
gh_ = 3.71 * (3.39 / 4.39) ** 2
Q.append(S(2, T, 2, 3,
    r'火星的半徑為 $3.39\times10^{6}$ m，表面的引力場強度為 3.71 N kg$^{-1}$。求火星表面上空 $1.0\times10^{6}$ m 處的引力場強度。',
    r'Mars has a radius of $3.39\times10^{6}$ m and the gravitational field strength at its surface is 3.71 N kg$^{-1}$. Find the gravitational field strength at $1.0\times10^{6}$ m above the surface of Mars.',
    t(r'$r=4.39\times10^{6}$ m；$g=3.71\times\left(\dfrac{3.39}{4.39}\right)^2$ \quad 1M\\ $=<<g>>$ N kg$^{-1}$ \quad 1A', g=sf(gh_)),
    t(r'$r=4.39\times10^{6}$ m; $g=3.71\times\left(\dfrac{3.39}{4.39}\right)^2$ \quad 1M\\ $=<<g>>$ N kg$^{-1}$ \quad 1A', g=sf(gh_))))

# FSi 中：落體時間
gi = G * 3.0e23 / 2.0e6 ** 2
ti = math.sqrt(2 * 20 / gi)
Q.append(S(2, T, 3, 4,
    r'某行星沒有大氣，質量為 $3.0\times10^{23}$ kg，半徑為 $2.0\times10^{6}$ m。在其表面把一件工具從 20 m 高的平台由靜止釋放，求工具落到地面所需的時間。' + GZ,
    r'A planet with no atmosphere has a mass of $3.0\times10^{23}$ kg and a radius of $2.0\times10^{6}$ m. A tool is released from rest from a platform 20 m high on its surface. Find the time taken for the tool to reach the ground.' + GE,
    t(r'$g=\dfrac{(6.67\times10^{-11})(3.0\times10^{23})}{(2.0\times10^{6})^2}=<<g>>$ m s$^{-2}$ \quad 1A\\ $20=\dfrac{1}{2}gt^2$ \quad 1M\\ $t=<<t>>$ s \quad 1A', g=sf(gi), t=sf(ti)),
    t(r'$g=\dfrac{(6.67\times10^{-11})(3.0\times10^{23})}{(2.0\times10^{6})^2}=<<g>>$ m s$^{-2}$ \quad 1A\\ $20=\dfrac{1}{2}gt^2$ \quad 1M\\ $t=<<t>>$ s \quad 1A', g=sf(gi), t=sf(ti))))

# FSj 中：比例求重量
Wj = 90 * G0 * 0.80 / 1.1 ** 2
Q.append(S(2, T, 2, 3,
    r'某行星的質量是地球的 0.80 倍，半徑是地球的 1.1 倍。求一名 90 kg 的太空人在該行星表面的重量。（地球表面的引力場強度 $=9.81$ N kg$^{-1}$）',
    r'A planet has 0.80 times the mass of the Earth and 1.1 times its radius. Find the weight of a 90 kg astronaut on its surface. (Gravitational field strength at the Earth’s surface $=9.81$ N kg$^{-1}$.)',
    t(r'$g=9.81\times\dfrac{0.80}{1.1^2}=<<g>>$ N kg$^{-1}$ \quad 1M\\ $W=90\times<<g>>=<<W>>$ N \quad 1A', g=sf(G0 * 0.8 / 1.21), W=sf(Wj)),
    t(r'$g=9.81\times\dfrac{0.80}{1.1^2}=<<g>>$ N kg$^{-1}$ \quad 1M\\ $W=90\times<<g>>=<<W>>$ N \quad 1A', g=sf(G0 * 0.8 / 1.21), W=sf(Wj))))

# FSk 難：地月之間合 g 為零的點
xk = 3.84e8 / (1 + math.sqrt(7.35e22 / ME))
Q.append(S(3, T, 3, 4,
    r'地心與月心相距 $3.84\times10^{8}$ m，月球質量為 $7.35\times10^{22}$ kg，地球質量為 $5.97\times10^{24}$ kg。在地月中心連線上某點，地球和月球的合引力場強度為零。求該點與地心的距離。',
    r'The centres of the Earth and the Moon are $3.84\times10^{8}$ m apart. The mass of the Moon is $7.35\times10^{22}$ kg and the mass of the Earth is $5.97\times10^{24}$ kg. At a point on the line joining their centres, the resultant gravitational field strength of the Earth and the Moon is zero. Find the distance of this point from the centre of the Earth.',
    t(r'$\dfrac{GM_E}{x^2}=\dfrac{GM_M}{(d-x)^2}$ \quad 1M\\ $\dfrac{d-x}{x}=\sqrt{\dfrac{7.35\times10^{22}}{5.97\times10^{24}}}=<<k>>$ \quad 1M\\ $x=\dfrac{3.84\times10^{8}}{1+<<k>>}=<<x>>$ m \quad 1A', k=sf(math.sqrt(7.35e22 / ME)), x=sci(xk)),
    t(r'$\dfrac{GM_E}{x^2}=\dfrac{GM_M}{(d-x)^2}$ \quad 1M\\ $\dfrac{d-x}{x}=\sqrt{\dfrac{7.35\times10^{22}}{5.97\times10^{24}}}=<<k>>$ \quad 1M\\ $x=\dfrac{3.84\times10^{8}}{1+<<k>>}=<<x>>$ m \quad 1A', k=sf(math.sqrt(7.35e22 / ME)), x=sci(xk))))

# FSl 難：同密度，g 為 2.5 倍
Q.append(S(3, T, 3, 4,
    r'某行星的平均密度與地球相同，其表面的引力場強度是地球表面的 2.5 倍。兩者均視為密度均勻的球體。求該行星的半徑及質量。（地球半徑 $=6.37\times10^{6}$ m；地球質量 $=5.97\times10^{24}$ kg）',
    r'A planet has the same average density as the Earth, and the gravitational field strength at its surface is 2.5 times that at the Earth’s surface. Both are treated as spheres of uniform density. Find the radius and the mass of the planet. (Radius of the Earth $=6.37\times10^{6}$ m; mass of the Earth $=5.97\times10^{24}$ kg)',
    t(r'$g=\dfrac{GM}{R^2}=\dfrac{G\rho\frac{4}{3}\pi R^3}{R^2}\propto\rho R$，密度相同，$g\propto R$ \quad 1M\\ $R=2.5\times6.37\times10^{6}=<<R>>$ m \quad 1A\\ $M\propto R^3$：$M=2.5^3\times5.97\times10^{24}=<<M>>$ kg \quad 1A', R=sci(2.5 * RE), M=sci(2.5 ** 3 * ME)),
    t(r'$g=\dfrac{GM}{R^2}=\dfrac{G\rho\frac{4}{3}\pi R^3}{R^2}\propto\rho R$; with the same density, $g\propto R$ \quad 1M\\ $R=2.5\times6.37\times10^{6}=<<R>>$ m \quad 1A\\ $M\propto R^3$: $M=2.5^3\times5.97\times10^{24}=<<M>>$ kg \quad 1A', R=sci(2.5 * RE), M=sci(2.5 ** 3 * ME))))

# FSm 難：高度 2h 處的 g 是高度 h 處的一半
Rm_ = 5.0e6
hm_ = Rm_ / math.sqrt(2)
assert abs(((Rm_ + 2 * hm_) / (Rm_ + hm_)) ** 2 - 2) < 1e-9
Q.append(S(3, T, 3, 5,
    r'某行星的半徑為 $5.0\times10^{6}$ m。在其表面上空高度 $2h$ 處的引力場強度，是高度 $h$ 處的一半。求 $h$。',
    r'A planet has a radius of $5.0\times10^{6}$ m. The gravitational field strength at a height $2h$ above its surface is half of that at a height $h$. Find $h$.',
    t(r'$\left(\dfrac{R+2h}{R+h}\right)^2=2$ \quad 1M\\ $R+2h=\sqrt{2}(R+h)$，$h=\dfrac{(\sqrt{2}-1)R}{2-\sqrt{2}}=\dfrac{R}{\sqrt{2}}$ \quad 1M\\ $h=<<h>>$ m \quad 1A', h=sci(hm_)),
    t(r'$\left(\dfrac{R+2h}{R+h}\right)^2=2$ \quad 1M\\ $R+2h=\sqrt{2}(R+h)$, $h=\dfrac{(\sqrt{2}-1)R}{2-\sqrt{2}}=\dfrac{R}{\sqrt{2}}$ \quad 1M\\ $h=<<h>>$ m \quad 1A', h=sci(hm_))))


# ======================================================================
def _selfcheck():
    from collections import Counter
    assert len(Q) == 100, len(Q)
    cnt = Counter((q['topic'], q['kind']) for q in Q)
    assert cnt == Counter({('field', 'MC'): 33, ('field', 'SQ'): 20, ('field', 'S'): 13,
                           ('law', 'MC'): 17, ('law', 'SQ'): 10, ('law', 'S'): 7}), cnt
    bad = ('上題', '參考第', 'previous question', '<br>', '以上皆', '<<')
    for i, q in enumerate(Q):
        assert q['diff'] in (1, 2, 3)
        assert q['topic'] in TOPICS
        txt = repr(q)
        for b in bad:
            assert b not in txt, (i, b)
        if q['kind'] == 'MC':
            for L in ('zh', 'en'):
                o = q['opts_' + L]
                assert len(o) == 4 and len(set(o)) == 4, (i, o)
        elif q['kind'] == 'SQ':
            assert 2 <= len(q['parts']) <= 4, i
            assert 2 <= sum(p['marks'] for p in q['parts']) <= 8, (i, sum(p['marks'] for p in q['parts']))
        else:
            assert 2 <= q['marks'] <= 3, i
    for oz, oe, c, letter in CHECK:
        k = 'ABCD'.index(letter)
        cz, ce = (c if isinstance(c, tuple) else (c, c))
        assert oz[k] == cz and oe[k] == ce, (oz, c, letter)
    # 部分數值重算
    assert sf(gt) == '1.36' and sf(g10) == '6.95' and sf(g26) == '8.89' and sf(Meu / 1e22) == '4.78'
    assert sf(F4) == '2450' and sf(FS7 - FE7) == '5.84' and sf(x9 / 1e8) == '3.60'
    assert sf(2.5) == '2.50' and sf(0.125, 2) == '0.13' and sf(4759.5) == '4760'
    d = Counter(q['diff'] for q in Q)
    a = Counter(q['answer'] for q in Q if q['kind'] == 'MC')
    nf = sum(1 for q in Q if q.get('fig') or q.get('fig_zh'))
    sqf = sum(1 for q in Q if q['kind'] == 'SQ' and (q.get('fig') or q.get('fig_zh')))
    return dict(diff=dict(sorted(d.items())), ans=dict(sorted(a.items())), figs=nf, sq_with_fig=sqf)


if __name__ == '__main__':
    print(_selfcheck())
else:
    _selfcheck()
