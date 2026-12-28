# B10 新題：牛頓萬有引力定律（批次 B10-b1）
# 重點：F = GMm/r²、比例法、r 是兩質心距離
import math
from decimal import Decimal, ROUND_HALF_UP

TOPICS = {'law': {'zh': '牛頓萬有引力定律', 'en': "Newton's law of gravitation"}}
T = 'law'

G = 6.67e-11
ME, RE = 5.97e24, 6.37e6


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
    m = Decimal(repr(x)) / (Decimal(10) ** e)
    q = m.quantize(Decimal(1).scaleb(-(n - 1)), rounding=ROUND_HALF_UP)
    if abs(q) >= 10:
        e += 1
        m = Decimal(repr(x)) / (Decimal(10) ** e)
        q = m.quantize(Decimal(1).scaleb(-(n - 1)), rounding=ROUND_HALF_UP)
    return r'%s\times10^{%d}' % (q, e)


def S(x, n=3):
    return '$%s$' % sci(x, n)


GZ = r'（$G=6.67\times10^{-11}$ N m$^2$ kg$^{-2}$）'
GE = r'($G=6.67\times10^{-11}$ N m$^2$ kg$^{-2}$)'
EZ = r'（$G=6.67\times10^{-11}$ N m$^2$ kg$^{-2}$；地球質量 $=5.97\times10^{24}$ kg；地球半徑 $=6.37\times10^{6}$ m）'
EE = r'(Given: $G=6.67\times10^{-11}$ N m$^2$ kg$^{-2}$; mass of the Earth $=5.97\times10^{24}$ kg; radius of the Earth $=6.37\times10^{6}$ m)'
RZ = r'（地球半徑 $=6.37\times10^{6}$ m）'
RE_ = r'(Radius of the Earth $=6.37\times10^{6}$ m)'
FF = r'$F=\dfrac{GMm}{r^2}$'

# ---------------- 圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round]'
END = r'\end{tikzpicture}'
NTS = {'zh': '（不按比例）', 'en': '(not to scale)'}


def dimh(x1, x2, y, lab, pos='below', tick=True):
    s = (r'\draw[{Stealth[length=1.8mm]}-{Stealth[length=1.8mm]}] (%.3f,%.3f) -- (%.3f,%.3f) node[midway,%s,inner sep=2pt] {%s};'
         % (x1, y, x2, y, pos, lab))
    if tick:
        s += r'\draw[gray] (%.3f,%.3f) -- ++(0,0.24) (%.3f,%.3f) -- ++(0,0.24);' % (x1, y - 0.12, x2, y - 0.12)
    return s


def gapdim(x1, x2, lab, ylab=1.45):
    """兩球表面之間的距離：箭咀沿中心線，文字放在上方並以引線連接。"""
    xm = (x1 + x2) / 2
    return (r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (%.3f,0) -- (%.3f,0);' % (x1, x2) +
            r'\draw[gray] (%.3f,0.06) -- (%.3f,%.3f); \node[above,inner sep=2pt] at (%.3f,%.3f) {%s};' % (xm, xm, ylab - 0.1, xm, ylab - 0.1, lab))


def dimv(x, y1, y2, lab, pos='right'):
    return (r'\draw[{Stealth[length=1.8mm]}-{Stealth[length=1.8mm]}] (%.3f,%.3f) -- (%.3f,%.3f) node[midway,%s,inner sep=2pt] {%s};'
            % (x, y1, x, y2, pos, lab))


def ball(x, y, r, lab=None, pos='below', fill='gray!20', dot=True):
    s = r'\draw[fill=%s] (%.3f,%.3f) circle (%.3f);' % (fill, x, y, r)
    if dot:
        s += r'\fill (%.3f,%.3f) circle (1.3pt);' % (x, y)
    if lab:
        if pos == 'below':
            s += r'\node[below,inner sep=3pt,align=center] at (%.3f,%.3f) {%s};' % (x, y - r, lab)
        elif pos == 'above':
            s += r'\node[above,inner sep=3pt,align=center] at (%.3f,%.3f) {%s};' % (x, y + r, lab)
        else:
            s += r'\node[align=center] at (%.3f,%.3f) {%s};' % (x, y + 0.3 * r, lab)
    return s


def spheres(L, items, dims, note=True):
    """items: [(x, 半徑, 標籤)]；dims: [(x1, x2, y, 文字)]（水平尺寸）。"""
    b = PIC
    for x, r, lab in items:
        b += ball(x, 0, r, lab)
    for x1, x2, y, lab in dims:
        if y == 'gap':
            b += gapdim(x1, x2, lab)
        elif y == 'in':
            b += dimh(x1, x2, 0.3, lab, 'above', tick=False)
        else:
            b += dimh(x1, x2, y, lab, 'above' if y > 0 else 'below')
    if note:
        xs = [x for x, r, l in items]
        b += r'\node[font=\footnotesize] at (%.3f,%.3f) {%s};' % ((min(xs) + max(xs)) / 2, -2.25, NTS[L])
    return b + END


def planet(L, name, obj, hlab=None, Rlab=None, rlab=None, H=1.7, Rp=1.3, kind='sat'):
    """行星（圓）及上空一物體；hlab：離地面高度；Rlab：半徑；rlab：與中心距離。"""
    name = name[L] if isinstance(name, dict) else name
    obj = obj[L] if isinstance(obj, dict) else obj
    b = PIC + r'\draw[fill=gray!15] (0,0) circle (%.2f); \fill (0,0) circle (1.4pt);' % Rp
    b += r'\node[below,inner sep=3pt] at (0,-0.05) {%s};' % name
    y = Rp + H
    if kind == 'sat':
        b += r'\draw[fill=white] (-0.14,%.3f) rectangle (0.14,%.3f); \draw (-0.42,%.3f) -- (-0.14,%.3f) (0.14,%.3f) -- (0.42,%.3f);' % (y - 0.11, y + 0.11, y, y, y, y)
        b += r'\draw[line width=1.6pt] (-0.42,%.3f) -- (-0.42,%.3f) (0.42,%.3f) -- (0.42,%.3f);' % (y - 0.14, y + 0.14, y - 0.14, y + 0.14)
    elif kind == 'balloon':
        b += r'\draw[fill=white] (0,%.3f) circle (0.26); \draw (0,%.3f) -- (0,%.3f); \draw[fill=gray!50] (-0.07,%.3f) rectangle (0.07,%.3f);' % (y + 0.42, y + 0.16, y, y - 0.12, y)
        y = y
    else:
        b += r'\fill (0,%.3f) circle (2.2pt);' % y
    b += r'\node[left,inner sep=6pt] at (-0.42,%.3f) {%s};' % (y, obj)
    b += r'\draw[dashed] (0,0) -- (0,%.3f);' % (y - 0.12)
    x0 = 0.75
    if Rlab:
        if len(Rlab) > 4:
            b += dimv(-0.55, 0, Rp, '')
            b += r'\draw[gray] (-0.58,%.3f) -- (%.3f,%.3f); \node[left,inner sep=2pt] at (%.3f,%.3f) {%s};' % (Rp / 2, -Rp - 0.1, Rp / 2, -Rp - 0.1, Rp / 2, Rlab)
        else:
            b += dimv(-0.55, 0, Rp, Rlab, 'left')
    if hlab:
        b += r'\draw[gray] (0.1,%.3f) -- (%.3f,%.3f);' % (y, x0 + 0.15, y)
        b += dimv(x0, Rp, y, hlab)
    if rlab:
        b += dimv(-0.75, 0, y, rlab, 'left') if not Rlab else dimv(x0 + 1.5, 0, y, rlab)
        if Rlab:
            b += r'\draw[gray] (0,0) -- (%.3f,0) (0.1,%.3f) -- (%.3f,%.3f);' % (x0 + 1.65, y, x0 + 1.65, y)
    b += r'\node[font=\footnotesize] at (0,%.3f) {%s};' % (-Rp - 0.7, NTS[L])
    return b + END


def line_bodies(L, items, dims, note=True, ylab=-0.8):
    """一直線上的物體：items [(x, 半徑, 上方標籤, 下方標籤)]；dims [(x1,x2,y,文字)]。"""
    b = PIC + r'\draw[dashed,gray] (%.3f,0) -- (%.3f,0);' % (min(i[0] for i in items) - 0.2, max(i[0] for i in items) + 0.2)
    for x, r, up, dn in items:
        b += ball(x, 0, r, None)
        if up:
            b += r'\node[above,inner sep=3pt] at (%.3f,%.3f) {%s};' % (x, r, up)
        if dn:
            b += r'\node[below,inner sep=3pt] at (%.3f,%.3f) {%s};' % (x, -r, dn)
    for x1, x2, y, lab in dims:
        b += dimh(x1, x2, y, lab, 'below' if y < 0 else 'above')
    if note:
        xs = [i[0] for i in items]
        b += r'\node[font=\footnotesize] at (%.3f,%.3f) {%s};' % ((min(xs) + max(xs)) / 2, min([d[2] for d in dims] + [0]) - 0.75, NTS[L])
    return b + END


def table(L, rows, cw=1.6, hw=2.6):
    ncol = len(rows[0][1]) + 1
    rh = 0.66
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


def tab(rows_zh, rows_en, **k):
    return {'fig_zh': table('zh', rows_zh, **k), 'fig_en': table('en', rows_en, **k)}


def graph_Fr(L, F0lab, ytop=3.2, xs=(1, 2, 3, 4), extra=None):
    """F 對 r 線圖（r ≥ R），r 軸以 R 為單位，每 R = 1.3 cm。"""
    u = 1.3
    t = {'zh': ('F / N', r'$r$'), 'en': ('F / N', r'$r$')}[L]
    b = PIC + r'\draw[-{Stealth[length=2mm]}] (0,0) -- (%.2f,0) node[right] {%s};' % (u * 4.6, t[1])
    b += r'\draw[-{Stealth[length=2mm]}] (0,0) -- (0,%.2f) node[above] {$F$ / N};' % (ytop + 0.6)
    pts = ' '.join('(%.3f,%.3f)' % (u * x, ytop / x ** 2) for x in [1 + i * 0.05 for i in range(69)])
    b += r'\draw[thick] plot[smooth] coordinates {%s};' % pts
    for x in xs:
        lab = '$R$' if x == 1 else '$%dR$' % x
        b += r'\draw (%.2f,0) -- (%.2f,-0.1) node[below] {%s};' % (u * x, u * x, lab)
    b += r'\draw[dashed] (%.2f,0) -- (%.2f,%.2f) -- (0,%.2f) node[left] {%s};' % (u, u, ytop, ytop, F0lab)
    b += r'\node[below left] at (0,0) {0};'
    if extra:
        b += extra(u, ytop)
    return b + END


def graph_lin(L, xmax, ymax, xs, ys, pt, xlab, ylab):
    """直線圖，方格每格 1 cm × 1 cm（正方形）。xs、ys：刻度文字。pt：線上一點(格)。"""
    b = PIC + r'\draw[gray!45,step=1] (0,0) grid (%d,%d);' % (xmax, ymax)
    b += r'\draw[-{Stealth[length=2mm]}] (0,0) -- (%.2f,0) node[right] {%s};' % (xmax + 0.5, xlab)
    b += r'\draw[-{Stealth[length=2mm]}] (0,0) -- (0,%.2f) node[above] {%s};' % (ymax + 0.5, ylab)
    for i, s in enumerate(xs):
        b += r'\node[below] at (%d,0) {%s};' % (i, s)
    for i, s in enumerate(ys):
        if i:
            b += r'\node[left] at (0,%d) {%s};' % (i, s)
    b += r'\draw[thick] (0,0) -- (%.3f,%.3f);' % (pt[0], pt[1])
    return b + END


def figs(fn, *a, **k):
    return {'fig_zh': fn('zh', *a, **k), 'fig_en': fn('en', *a, **k)}


# ---------------- 題目 helper ----------------
CHECK = []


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
# MC
# =====================================================================
# MC1 易：F 取決於甚麼
Q.append(mc(1,
    r'根據牛頓萬有引力定律，兩個質點之間的引力大小取決於下列哪些因素？\\(1) 兩質點質量的乘積\\(2) 兩質點之間距離的平方\\(3) 兩質點之間的介質（例如空氣或水）',
    r"According to Newton’s law of gravitation, the magnitude of the gravitational force between two point masses depends on which of the following?\\(1) the product of the two masses\\(2) the square of the distance between the two masses\\(3) the medium between them (e.g. air or water)",
    st('12'), [st('13'), st('23'), st('123')], 'A',
    r'$F=\dfrac{Gm_1m_2}{r^2}$：$F$ 與質量乘積成正比、與距離平方成反比。$G$ 是萬有引力常數，與兩物之間的介質無關，所以 (3) 錯。',
    r'$F=\dfrac{Gm_1m_2}{r^2}$: $F$ is directly proportional to the product of the masses and inversely proportional to the square of the distance. $G$ is a universal constant that does not depend on the medium, so (3) is wrong.'))

# MC2 易：探空火箭的 r
h = 3.20e5
r = RE + h
Q.append(mc(1,
    r'一枚探空火箭到達離地面 320 km 的最高點。計算該處地球對火箭的引力時，公式 %s 中的 $r$ 應取多少？%s' % (FF, RZ),
    r'A sounding rocket reaches its highest point 320 km above the ground. When calculating the gravitational force of the Earth on the rocket there, what value of $r$ should be used in %s? %s' % (FF, RE_),
    S(r) + ' m', [S(h) + ' m', S(RE - h) + ' m', S(2 * RE + h) + ' m'], 'C',
    r'$r$ 是火箭與地心的距離：$r=R+h=6.37\times10^{6}+3.20\times10^{5}=%s$ m。A：只用了離地面高度；B：把高度減去；D：用了地球直徑加高度。' % sci(r),
    r'$r$ is the distance from the centre of the Earth: $r=R+h=6.37\times10^{6}+3.20\times10^{5}=%s$ m. A: height above the ground only; B: height subtracted; D: diameter of the Earth plus height.' % sci(r)))

# MC3 易：距離變 3 倍
Q.append(mc(1,
    r'兩個均勻球體的球心相距 $d$，它們之間的引力為 $F$。若把球心距離增至 $3d$，引力變為多少？',
    r'The centres of two uniform spheres are a distance $d$ apart and the gravitational force between them is $F$. If the separation of the centres is increased to $3d$, what does the force become?',
    r'$\dfrac{F}{9}$', [r'$\dfrac{F}{3}$', r'$\dfrac{F}{6}$', r'$9F$'], 'B',
    r'$F\propto\dfrac{1}{r^2}$：$r$ 變為 3 倍，$F$ 變為 $\dfrac{1}{3^2}=\dfrac{1}{9}$。A：誤以為 $F\propto\dfrac{1}{r}$；C：把 3 乘 2 而非平方；D：比例倒轉。',
    r'$F\propto\dfrac{1}{r^2}$: when $r$ is tripled, $F$ becomes $\dfrac{1}{3^2}=\dfrac{1}{9}$ of the original. A: $F\propto\dfrac{1}{r}$ wrongly used; C: 3 multiplied by 2 instead of squared; D: ratio inverted.'))

# MC4 易：兩質量都變 3 倍
Q.append(mc(1,
    r'兩個小球之間的引力為 $F$。若兩球的質量都增至原來的 3 倍，而球心距離不變，引力變為多少？',
    r'The gravitational force between two small balls is $F$. If the masses of both balls are increased to 3 times the original values while the separation of their centres is unchanged, what does the force become?',
    r'$9F$', [r'$3F$', r'$6F$', r'$\dfrac{F}{9}$'], 'D',
    r'$F\propto m_1m_2$：$F^{\prime}=3\times3\times F=9F$。A：只計算了一個質量的改變；B：把兩個倍數相加；C：誤以為質量增加會令引力減少。',
    r'$F\propto m_1m_2$: $F^{\prime}=3\times3\times F=9F$. A: the change of only one mass considered; B: the two factors added; C: increasing mass wrongly taken to decrease the force.'))

# MC5 易：牛頓第三定律（小行星與太空船）
Q.append(mc(1,
    r'一部太空船飛近一顆小行星，小行星的質量是太空船的 $10^{9}$ 倍。小行星對太空船的引力為 $F$。太空船對小行星的引力是多少？',
    r'A spacecraft approaches an asteroid whose mass is $10^{9}$ times that of the spacecraft. The gravitational force of the asteroid on the spacecraft is $F$. What is the gravitational force of the spacecraft on the asteroid?',
    (r'$F$，方向指向太空船', r'$F$, directed towards the spacecraft'),
    [(r'$10^{9}F$，方向指向太空船', r'$10^{9}F$, directed towards the spacecraft'),
     (r'$10^{-9}F$，方向指向太空船', r'$10^{-9}F$, directed towards the spacecraft'),
     (r'$F$，方向背離太空船', r'$F$, directed away from the spacecraft')], 'C',
    r'兩物之間的引力是一對作用力和反作用力（牛頓第三定律），大小相等、方向相反：小行星被拉向太空船，大小同為 $F=\dfrac{GMm}{r^2}$。A、B：誤以為質量大的物體受力較大或較小；D：引力必定是吸引力。',
    r'The two gravitational forces form an action-and-reaction pair (Newton’s third law): equal in magnitude and opposite in direction. The asteroid is pulled towards the spacecraft with the same magnitude $F=\dfrac{GMm}{r^2}$. A, B: the more massive body wrongly thought to feel a larger or smaller force; D: gravitational force is always attractive.'))

# MC6 易：G 的單位
Q.append(mc(1,
    r'萬有引力常數 $G$ 的單位是甚麼？',
    r'What is the unit of the universal gravitational constant $G$?',
    r'N m$^2$ kg$^{-2}$', [r'N m kg$^{-2}$', r'N kg$^2$ m$^{-2}$', r'N m$^2$ kg$^{-1}$'], 'A',
    r'$G=\dfrac{Fr^2}{m_1m_2}$，單位 $=\dfrac{\text{N}\,\text{m}^2}{\text{kg}^2}=$ N m$^2$ kg$^{-2}$。B：漏了 $r$ 的平方；C：倒轉了 m 和 kg；D：只除以一個質量。',
    r'$G=\dfrac{Fr^2}{m_1m_2}$, so its unit is $\dfrac{\text{N}\,\text{m}^2}{\text{kg}^2}=$ N m$^2$ kg$^{-2}$. B: the square of $r$ omitted; C: m and kg interchanged; D: divided by one mass only.'))

# MC7 易：兩球接觸
m7, R7 = 40.0, 0.20
F7 = G * m7 * m7 / (2 * R7) ** 2
Q.append(mc(1,
    r'兩個相同的均勻鐵球互相接觸，如下圖所示。每個球的質量為 40 kg，半徑為 0.20 m。兩球之間的引力是多少？%s' % GZ,
    r'Two identical uniform iron balls are in contact, as shown below. Each ball has a mass of 40 kg and a radius of 0.20 m. What is the gravitational force between them? %s' % GE,
    S(F7) + ' N', [S(G * m7 * m7 / R7 ** 2) + ' N', S(G * m7 * m7 / (2 * R7)) + ' N', S(G * m7 * m7 / (4 * R7) ** 2) + ' N'], 'B',
    r'兩球接觸時球心相距 $r=0.20+0.20=0.40$ m。$F=\dfrac{(6.67\times10^{-11})(40)(40)}{0.40^2}=%s$ N。A：$r$ 取 0.20 m（一個半徑）；C：$r$ 沒有平方；D：$r$ 取 0.80 m（兩個直徑）。' % sci(F7),
    r'When the balls touch, their centres are $r=0.20+0.20=0.40$ m apart. $F=\dfrac{(6.67\times10^{-11})(40)(40)}{0.40^2}=%s$ N. A: $r$ taken as 0.20 m (one radius); C: $r$ not squared; D: $r$ taken as 0.80 m (two diameters).' % sci(F7),
    **figs(spheres, [(0, 1.0, '40 kg'), (2.0, 1.0, '40 kg')], [])))

# MC8 中：離地面 0.5R
W0 = 720.0
W8 = W0 / 1.5 ** 2
Q.append(mc(2,
    r'一部探測器在地面所受的重量為 720 N。當它升到離地面高度 $0.5R$ 處時（$R$ 為地球半徑），地球對它的引力是多少？',
    r'A probe has a weight of 720 N on the ground. When it rises to a height of $0.5R$ above the ground ($R$ is the radius of the Earth), what is the gravitational force of the Earth on it?',
    sf(W8) + ' N', [sf(W0 / 1.5) + ' N', sf(W0 / 4) + ' N', sf(W0 / 0.25) + ' N'], 'D',
    r'$r$ 由 $R$ 增至 $1.5R$：$F=720\times\left(\dfrac{R}{1.5R}\right)^2=%s$ N。A：沒有平方；B：誤用 $r=2R$；C：把高度 $0.5R$ 當作 $r$。' % sf(W8),
    r'$r$ increases from $R$ to $1.5R$: $F=720\times\left(\dfrac{R}{1.5R}\right)^2=%s$ N. A: not squared; B: $r=2R$ wrongly used; C: the height $0.5R$ taken as $r$.' % sf(W8)))

# MC9 易：F 對 1/r² 線圖形狀
Q.append(mc(1,
    r'一部太空探測器在離開地球的途中，地球對它的引力為 $F$，它與地心的距離為 $r$。若以 $F$ 對 $\dfrac{1}{r^2}$ 作圖，所得線圖是怎樣的？',
    r'On its way away from the Earth, a space probe experiences a gravitational force $F$ from the Earth at a distance $r$ from the centre of the Earth. If $F$ is plotted against $\dfrac{1}{r^2}$, what does the graph look like?',
    ('一條穿過原點的直線', 'a straight line passing through the origin'),
    [('一條不穿過原點、斜率為正的直線', 'a straight line with a positive slope not passing through the origin'),
     ('一條隨 $\\dfrac{1}{r^2}$ 增大而向下彎的曲線', 'a curve bending downwards as $\\dfrac{1}{r^2}$ increases'),
     ('一條水平線', 'a horizontal line')], 'C',
    r'$F=GMm\times\dfrac{1}{r^2}$，$GMm$ 是常數，所以 $F$ 與 $\dfrac{1}{r^2}$ 成正比，線圖是穿過原點的直線，斜率 $=GMm$。',
    r'$F=GMm\times\dfrac{1}{r^2}$ and $GMm$ is a constant, so $F$ is directly proportional to $\dfrac{1}{r^2}$: a straight line through the origin with slope $GMm$.'))

# MC10 中：衞星引力
m10, h10 = 850.0, 1.50e6
r10 = RE + h10
F10 = G * ME * m10 / r10 ** 2
Q.append(mc(2,
    r'一顆質量為 850 kg 的衞星在離地面 $1.50\times10^{6}$ m 的高度繞地球運行。地球對衞星的引力是多少？%s' % EZ,
    r'A satellite of mass 850 kg orbits the Earth at a height of $1.50\times10^{6}$ m above the ground. What is the gravitational force of the Earth on the satellite? %s' % EE,
    S(F10) + ' N', [S(G * ME * m10 / h10 ** 2) + ' N', S(G * ME * m10 / RE ** 2) + ' N', S(G * ME * m10 / r10) + ' N'], 'A',
    r'$r=6.37\times10^{6}+1.50\times10^{6}=7.87\times10^{6}$ m；$F=\dfrac{(6.67\times10^{-11})(5.97\times10^{24})(850)}{(7.87\times10^{6})^2}=%s$ N。B：$r$ 取高度；C：$r$ 取地球半徑（即地面上的重量）；D：$r$ 沒有平方。' % sci(F10),
    r'$r=6.37\times10^{6}+1.50\times10^{6}=7.87\times10^{6}$ m; $F=\dfrac{(6.67\times10^{-11})(5.97\times10^{24})(850)}{(7.87\times10^{6})^2}=%s$ N. B: $r$ taken as the height; C: $r$ taken as the radius of the Earth (the weight on the ground); D: $r$ not squared.' % sci(F10)))

# MC11 中：太陽與地球（km 陷阱）
Ms, d11 = 1.99e30, 1.50e11
F11 = G * Ms * ME / d11 ** 2
Q.append(mc(2,
    r'太陽和地球的質量分別為 $1.99\times10^{30}$ kg 和 $5.97\times10^{24}$ kg，兩者中心相距 $1.50\times10^{8}$ km。太陽對地球的引力是多少？%s' % GZ,
    r'The masses of the Sun and the Earth are $1.99\times10^{30}$ kg and $5.97\times10^{24}$ kg respectively, and their centres are $1.50\times10^{8}$ km apart. What is the gravitational force of the Sun on the Earth? %s' % GE,
    S(F11) + ' N', [S(G * Ms * ME / (d11 / 1e3) ** 2) + ' N', S(G * Ms * ME / d11) + ' N', S(G * Ms * ME / (d11 / 1e3)) + ' N'], 'B',
    r'$r=1.50\times10^{8}$ km $=1.50\times10^{11}$ m；$F=\dfrac{(6.67\times10^{-11})(1.99\times10^{30})(5.97\times10^{24})}{(1.50\times10^{11})^2}=%s$ N。A：距離沒有由 km 換成 m；C：$r$ 沒有平方；D：既沒有換單位，$r$ 也沒有平方。' % sci(F11),
    r'$r=1.50\times10^{8}$ km $=1.50\times10^{11}$ m; $F=\dfrac{(6.67\times10^{-11})(1.99\times10^{30})(5.97\times10^{24})}{(1.50\times10^{11})^2}=%s$ N. A: km not converted to m; C: $r$ not squared; D: neither converted nor squared.' % sci(F11)))

# MC12 中：穀神星探測器
Mc, Rc, hc, mp = 9.39e20, 4.73e5, 3.85e5, 1200.0
rc = Rc + hc
F12 = G * Mc * mp / rc ** 2
Q.append(mc(2,
    r'一部質量為 1200 kg 的探測器在離穀神星（一顆矮行星）表面 385 km 的高度繞它運行。穀神星可視為質量 $9.39\times10^{20}$ kg、半徑 $4.73\times10^{5}$ m 的均勻球體。穀神星對探測器的引力是多少？%s' % GZ,
    r'A probe of mass 1200 kg orbits the dwarf planet Ceres at a height of 385 km above its surface. Ceres can be treated as a uniform sphere of mass $9.39\times10^{20}$ kg and radius $4.73\times10^{5}$ m. What is the gravitational force of Ceres on the probe? %s' % GE,
    sf(F12) + ' N', [sf(G * Mc * mp / hc ** 2) + ' N', sf(G * Mc * mp / Rc ** 2) + ' N', sf(G * Mc * mp / (Rc - hc) ** 2) + ' N'], 'D',
    r'$r=4.73\times10^{5}+3.85\times10^{5}=8.58\times10^{5}$ m；$F=\dfrac{(6.67\times10^{-11})(9.39\times10^{20})(1200)}{(8.58\times10^{5})^2}=%s$ N。A：$r$ 取高度；B：$r$ 取穀神星半徑；C：把高度從半徑中減去。' % sf(F12),
    r'$r=4.73\times10^{5}+3.85\times10^{5}=8.58\times10^{5}$ m; $F=\dfrac{(6.67\times10^{-11})(9.39\times10^{20})(1200)}{(8.58\times10^{5})^2}=%s$ N. A: $r$ taken as the height; B: $r$ taken as the radius of Ceres; C: height subtracted from the radius.' % sf(F12)))

# MC13 中：行星 X 表面重量
W13 = 640 * 0.6 / 0.8 ** 2
Q.append(mc(2,
    r'行星 X 的質量是地球的 0.60 倍，半徑是地球的 0.80 倍。一部機械人在地球表面所受的重量為 640 N。它在 X 表面所受的重量是多少？',
    r'Planet X has 0.60 times the mass of the Earth and 0.80 times the radius of the Earth. A robot has a weight of 640 N on the surface of the Earth. What is its weight on the surface of X?',
    sf(W13) + ' N', [sf(640 * 0.6 / 0.8) + ' N', sf(640 * 0.8 ** 2 / 0.6) + ' N', sf(640 * 0.6) + ' N'], 'C',
    r'表面重量 $W=\dfrac{GMm}{R^2}\propto\dfrac{M}{R^2}$：$W_X=640\times\dfrac{0.60}{0.80^2}=%s$ N。A：半徑沒有平方；B：比例倒轉；D：漏了半徑的改變。' % sf(W13),
    r'Surface weight $W=\dfrac{GMm}{R^2}\propto\dfrac{M}{R^2}$: $W_X=640\times\dfrac{0.60}{0.80^2}=%s$ N. A: radius not squared; B: ratio inverted; D: change of radius ignored.' % sf(W13)))
assert abs(W13 - 600) < 1e-9

# MC14 難：由引力改變求新高度
F1, F2 = 450.0, 200.0
r2 = 2 * math.sqrt(F1 / F2)  # 以 R 為單位
assert abs(r2 - 3) < 1e-12
Q.append(mc(3,
    r'一部探測器在離地面高度 $R$ 處（$R$ 為地球半徑）所受地球引力為 450 N。探測器沿直線遠離地球，當地球對它的引力減至 200 N 時，它離地面多高？',
    r'A probe at a height $R$ above the ground ($R$ is the radius of the Earth) experiences a gravitational force of 450 N from the Earth. It moves straight away from the Earth. What is its height above the ground when the force has decreased to 200 N?',
    r'$2R$', [r'$3R$', r'$1.5R$', r'$3.5R$'], 'A',
    r'原來 $r_1=R+R=2R$。$F\propto\dfrac{1}{r^2}$：$r_2=r_1\sqrt{\dfrac{450}{200}}=2R\times1.5=3R$，所以高度 $=3R-R=2R$。B：答了與地心的距離；C：用高度 $R$ 代替 $r$ 計算；D：誤以為 $F\propto\dfrac{1}{r}$（$r_2=4.5R$）。',
    r'Initially $r_1=R+R=2R$. $F\propto\dfrac{1}{r^2}$: $r_2=r_1\sqrt{\dfrac{450}{200}}=2R\times1.5=3R$, so the height is $3R-R=2R$. B: the distance from the centre given; C: the height $R$ used instead of $r$; D: $F\propto\dfrac{1}{r}$ wrongly used ($r_2=4.5R$).'))

# MC15 中：山頂上的物體
Q.append(mc(2,
    r'一名登山者站在一座高 8.8 km 的山的山頂。$R$ 為地球半徑。下列有關地球對他的引力的陳述，哪些正確？\\(1) 計算時 $r=R+8.8$ km。\\(2) 引力比他在海平面時所受的引力稍小。\\(3) 引力與 $(8.8\text{ km})^2$ 成反比。',
    r'A climber stands on the top of a mountain 8.8 km high. $R$ is the radius of the Earth. Which of the following statements about the gravitational force of the Earth on him are correct?\\(1) In the calculation, $r=R+8.8$ km.\\(2) The force is slightly smaller than that on him at sea level.\\(3) The force is inversely proportional to $(8.8\text{ km})^2$.',
    st('12'), [st('1'), st('3'), st('123')], 'C',
    r'(1) $r$ 由地心量起。(2) $r$ 只比 $R$ 大約 0.14%，引力稍小（約小 0.28%）。(3) 錯：$F\propto\dfrac{1}{(R+h)^2}$，不是 $\dfrac{1}{h^2}$。',
    r'(1) $r$ is measured from the centre of the Earth. (2) $r$ is only about 0.14% larger than $R$, so the force is slightly smaller (by about 0.28%). (3) Wrong: $F\propto\dfrac{1}{(R+h)^2}$, not $\dfrac{1}{h^2}$.'))

# MC16 中：兩星之間引力相等的點
def fig16(L):
    t = {'zh': ('X（質量 $4M$）', 'Y（質量 $M$）', 'P'), 'en': ('X (mass $4M$)', 'Y (mass $M$)', 'P')}[L]
    b = PIC + r'\draw[dashed,gray] (0,0) -- (6,0);' + ball(0, 0, 0.7) + ball(6, 0, 0.4)
    b += r'\node[above,inner sep=3pt] at (0,0.7) {%s}; \node[above,inner sep=3pt] at (6,0.4) {%s};' % (t[0], t[1])
    b += r'\fill (3.8,0) circle (1.8pt); \node[above] at (3.8,0.05) {%s};' % t[2]
    b += dimh(0, 6, -1.1, '$d$')
    b += r'\node[font=\footnotesize] at (3,-1.85) {%s};' % NTS[L]
    return b + END
Q.append(mc(2,
    r'兩顆星體 X 和 Y 的質量分別為 $4M$ 和 $M$，兩者中心相距 $d$。在兩者中心的連線上有一點 P，X 和 Y 對放在 P 的物體的引力大小相等。P 與 Y 的中心相距多遠？（不計其他天體的影響）',
    r'Two stars X and Y have masses $4M$ and $M$ respectively, and their centres are a distance $d$ apart. On the line joining their centres there is a point P at which the gravitational forces of X and Y on an object placed at P are equal in magnitude. How far is P from the centre of Y? (Ignore the effects of other bodies.)',
    r'$\dfrac{d}{3}$', [r'$\dfrac{d}{5}$', r'$\dfrac{2d}{3}$', r'$\dfrac{d}{2}$'], 'B',
    r'設 P 與 Y 相距 $x$：$\dfrac{G(4M)m}{(d-x)^2}=\dfrac{GMm}{x^2}$，即 $d-x=2x$，$x=\dfrac{d}{3}$。A：沒有開方（$d-x=4x$）；C：答了 P 與 X 的距離；D：誤以為在中點。',
    r'Let P be $x$ from Y: $\dfrac{G(4M)m}{(d-x)^2}=\dfrac{GMm}{x^2}$, so $d-x=2x$ and $x=\dfrac{d}{3}$. A: square root not taken ($d-x=4x$); C: the distance from X given; D: wrongly taken as the mid-point.',
    fig_zh=fig16('zh'), fig_en=fig16('en')))

# MC17 中：兩鉛球表面相距
m17, R17, gap17 = 25.0, 0.080, 0.040
r17 = 2 * R17 + gap17
F17 = G * m17 ** 2 / r17 ** 2
Q.append(mc(2,
    r'兩個相同的均勻鉛球放在桌上，每個質量為 25 kg、半徑為 0.080 m，兩球表面最接近處相距 0.040 m，如下圖所示。兩球之間的引力是多少？%s' % GZ,
    r'Two identical uniform lead spheres are placed on a table. Each has a mass of 25 kg and a radius of 0.080 m. The closest distance between their surfaces is 0.040 m, as shown below. What is the gravitational force between them? %s' % GE,
    S(F17) + ' N', [S(G * m17 ** 2 / gap17 ** 2) + ' N', S(G * m17 ** 2 / (gap17 + R17) ** 2) + ' N', S(G * m17 ** 2 / (gap17 + 4 * R17) ** 2) + ' N'], 'D',
    r'$r$ 是兩球心的距離：$r=0.080+0.040+0.080=0.20$ m；$F=\dfrac{(6.67\times10^{-11})(25)^2}{0.20^2}=%s$ N。A：$r$ 取表面距離；B：只加了一個半徑；C：加了兩個直徑。' % sci(F17),
    r'$r$ is the distance between the centres: $r=0.080+0.040+0.080=0.20$ m; $F=\dfrac{(6.67\times10^{-11})(25)^2}{0.20^2}=%s$ N. A: $r$ taken as the surface separation; B: only one radius added; C: two diameters added.' % sci(F17),
    **figs(spheres, [(0, 1.0, '25 kg'), (2.5, 1.0, '25 kg')], [(1.0, 1.5, 'gap', '0.040 m')])))

# MC18 中：兩衞星引力之比
Q.append(mc(2,
    r'衞星 P 的質量為 $m$，在半徑 $r$ 的軌道上繞地球運行；衞星 Q 的質量為 $3m$，在半徑 $2r$ 的軌道上繞地球運行。地球對 Q 的引力與地球對 P 的引力之比 $F_Q:F_P$ 是多少？',
    r'Satellite P of mass $m$ orbits the Earth in an orbit of radius $r$. Satellite Q of mass $3m$ orbits the Earth in an orbit of radius $2r$. What is the ratio $F_Q:F_P$ of the gravitational force of the Earth on Q to that on P?',
    '3 : 4', ['3 : 2', '4 : 3', '12 : 1'], 'A',
    r'$F\propto\dfrac{m}{r^2}$：$\dfrac{F_Q}{F_P}=\dfrac{3}{2^2}=\dfrac{3}{4}$。B：$r$ 沒有平方；C：比例倒轉；D：把 $r^2$ 乘上而不是除。',
    r'$F\propto\dfrac{m}{r^2}$: $\dfrac{F_Q}{F_P}=\dfrac{3}{2^2}=\dfrac{3}{4}$. B: $r$ not squared; C: ratio inverted; D: multiplied by $r^2$ instead of dividing.'))

# MC19 易：兩人之間的引力
m1, m2, d19 = 60.0, 50.0, 2.0
F19 = G * m1 * m2 / d19 ** 2
Q.append(mc(1,
    r'兩名質量分別為 60 kg 和 50 kg 的學生相距 2.0 m（由兩人的質心量起）。兩人之間的引力約是多少？%s' % GZ,
    r'Two students of masses 60 kg and 50 kg are 2.0 m apart (measured between their centres of mass). What is the approximate gravitational force between them? %s' % GE,
    S(F19) + ' N', [S(G * m1 * m2 / d19) + ' N', S(G * (m1 + m2) / d19 ** 2) + ' N', sf(m1 * m2 / d19 ** 2) + ' N'], 'B',
    r'$F=\dfrac{(6.67\times10^{-11})(60)(50)}{2.0^2}=%s$ N，力非常微小，所以日常生活中察覺不到。A：$r$ 沒有平方；C：把兩個質量相加；D：漏了 $G$。' % sci(F19),
    r'$F=\dfrac{(6.67\times10^{-11})(60)(50)}{2.0^2}=%s$ N, which is extremely small, so it is not noticed in daily life. A: $r$ not squared; C: masses added; D: $G$ omitted.' % sci(F19)))

# MC20 中：距離增加 20%
f20 = 1 / 1.2 ** 2
Q.append(mc(2,
    r'一部探測器與某行星中心的距離增加了 20%。行星對探測器的引力約減少了多少？',
    r'The distance of a probe from the centre of a planet increases by 20%. By about how much does the gravitational force of the planet on the probe decrease?',
    '%s%%' % sf((1 - f20) * 100, 2), ['20%', '40%', '44%'], 'D',
    r'$F\propto\dfrac{1}{r^2}$：$\dfrac{F^{\prime}}{F}=\dfrac{1}{1.2^2}=%s$，即減少約 %s%%。A：誤以為 $F\propto\dfrac{1}{r}$ 而且百分比直接照搬；B：把 20%% 乘 2；C：把 $1.2^2=1.44$ 誤當作減少 44%%。' % (sf(f20), sf((1 - f20) * 100, 2)),
    r'$F\propto\dfrac{1}{r^2}$: $\dfrac{F^{\prime}}{F}=\dfrac{1}{1.2^2}=%s$, a decrease of about %s%%. A: the percentage copied directly; B: 20%% multiplied by 2; C: $1.2^2=1.44$ wrongly read as a 44%% decrease.' % (sf(f20), sf((1 - f20) * 100, 2))))

# MC21 中：地球因蘋果而產生的加速度
ma = 0.20
F21 = 1.96
a21 = F21 / ME
Q.append(mc(2,
    r'一個質量為 0.20 kg 的蘋果從樹上掉下。地球對蘋果的引力為 1.96 N。在蘋果下落期間，蘋果對地球的引力令地球產生的加速度大小是多少？（地球質量 $=5.97\times10^{24}$ kg）',
    r'An apple of mass 0.20 kg falls from a tree. The gravitational force of the Earth on the apple is 1.96 N. While the apple is falling, what is the magnitude of the acceleration of the Earth produced by the gravitational force of the apple on the Earth? (Mass of the Earth $=5.97\times10^{24}$ kg)',
    S(a21) + r' m s$^{-2}$', [r'9.81 m s$^{-2}$', r'1.96 m s$^{-2}$', ('0（蘋果對地球沒有引力）', '0 (the apple exerts no force on the Earth)')], 'C',
    r'根據牛頓第三定律，蘋果以 1.96 N 拉地球。$a=\dfrac{F}{M}=\dfrac{1.96}{5.97\times10^{24}}=%s$ m s$^{-2}$，小得無法察覺。A：誤以為地球的加速度與蘋果相同；B：把力當作加速度；D：引力是相互的。' % sci(a21),
    r'By Newton’s third law, the apple pulls the Earth with 1.96 N. $a=\dfrac{F}{M}=\dfrac{1.96}{5.97\times10^{24}}=%s$ m s$^{-2}$, far too small to notice. A: the Earth wrongly given the same acceleration as the apple; B: force taken as acceleration; D: gravitational forces act on both bodies.' % sci(a21)))

# MC22 中：G 的基本單位
Q.append(mc(2,
    r'以國際單位制的基本單位（kg、m、s）表示，萬有引力常數 $G$ 的單位是甚麼？',
    r'In terms of SI base units (kg, m, s), what is the unit of the universal gravitational constant $G$?',
    r'kg$^{-1}$ m$^3$ s$^{-2}$', [r'kg m s$^{-2}$', r'kg$^{-2}$ m$^3$ s$^{-2}$', r'kg$^{-1}$ m$^2$ s$^{-2}$'], 'B',
    r'N $=$ kg m s$^{-2}$。$G=\dfrac{Fr^2}{m_1m_2}$：單位 $=\dfrac{(\text{kg m s}^{-2})(\text{m}^2)}{\text{kg}^2}=$ kg$^{-1}$ m$^3$ s$^{-2}$。A：只是 N 的基本單位；C：沒有把 N 中的 kg 約去；D：漏了 N 中的 m。',
    r'N $=$ kg m s$^{-2}$. $G=\dfrac{Fr^2}{m_1m_2}$: unit $=\dfrac{(\text{kg m s}^{-2})(\text{m}^2)}{\text{kg}^2}=$ kg$^{-1}$ m$^3$ s$^{-2}$. A: the base unit of N only; C: the kg in N not cancelled; D: the m in N omitted.'))

# MC23 難：太陽對月球與地球對月球的引力比
rem, rsm = 3.84e8, 1.50e11
k23 = (Ms / ME) * (rem / rsm) ** 2
Q.append(mc(3,
    r'月球與地心相距 $3.84\times10^{8}$ m，與太陽中心相距約 $1.50\times10^{11}$ m。太陽和地球的質量分別為 $1.99\times10^{30}$ kg 和 $5.97\times10^{24}$ kg。太陽對月球的引力與地球對月球的引力之比約是多少？',
    r'The Moon is $3.84\times10^{8}$ m from the centre of the Earth and about $1.50\times10^{11}$ m from the centre of the Sun. The masses of the Sun and the Earth are $1.99\times10^{30}$ kg and $5.97\times10^{24}$ kg respectively. What is the approximate ratio of the gravitational force of the Sun on the Moon to that of the Earth on the Moon?',
    sf(k23), [sf(1 / k23), sf((Ms / ME) * (rem / rsm)), S(Ms / ME)], 'A',
    r'$\dfrac{F_S}{F_E}=\dfrac{M_S}{M_E}\times\left(\dfrac{r_E}{r_S}\right)^2=\dfrac{1.99\times10^{30}}{5.97\times10^{24}}\times\left(\dfrac{3.84\times10^{8}}{1.50\times10^{11}}\right)^2=%s$。月球質量在比例中消去。B：比例倒轉；C：距離沒有平方；D：只比較了質量。' % sf(k23),
    r'$\dfrac{F_S}{F_E}=\dfrac{M_S}{M_E}\times\left(\dfrac{r_E}{r_S}\right)^2=\dfrac{1.99\times10^{30}}{5.97\times10^{24}}\times\left(\dfrac{3.84\times10^{8}}{1.50\times10^{11}}\right)^2=%s$. The mass of the Moon cancels. B: ratio inverted; C: distances not squared; D: masses only compared.' % sf(k23)))

# MC24 易：讀 F-r 線圖
Q.append(mc(1,
    r'下圖顯示地球對一部太空船的引力 $F$ 怎樣隨太空船與地心的距離 $r$ 改變（$r\ge R$，$R$ 為地球半徑）。太空船在地面所受的引力為 900 N。當 $r=3R$ 時，$F$ 是多少？',
    r'The graph shows how the gravitational force $F$ of the Earth on a spacecraft varies with the distance $r$ of the spacecraft from the centre of the Earth ($r\ge R$, where $R$ is the radius of the Earth). The force on the spacecraft on the ground is 900 N. What is $F$ when $r=3R$?',
    '100 N', ['300 N', sf(900 / 16) + ' N', '225 N'], 'D',
    r'$F\propto\dfrac{1}{r^2}$：$F=900\times\dfrac{1}{3^2}=100$ N。A：誤以為 $F\propto\dfrac{1}{r}$；B：誤把 $3R$ 當作離地面高度（$r=4R$）；C：$r=2R$ 時的值。',
    r'$F\propto\dfrac{1}{r^2}$: $F=900\times\dfrac{1}{3^2}=100$ N. A: $F\propto\dfrac{1}{r}$ wrongly used; B: $3R$ wrongly taken as the height above the ground ($r=4R$); C: the value at $r=2R$.',
    **figs(graph_Fr, '900')))

# MC25 中：由引力求行星質量
m25, F25, h25, R25 = 500.0, 1.85e3, 6.0e5, 3.4e6
r25 = R25 + h25
M25 = F25 * r25 ** 2 / (G * m25)
Q.append(mc(2,
    r'一部質量為 500 kg 的探測器在離某行星表面 $6.0\times10^{5}$ m 的高度運行，行星對它的引力為 $1.85\times10^{3}$ N。行星的半徑為 $3.4\times10^{6}$ m。行星的質量是多少？%s' % GZ,
    r'A probe of mass 500 kg moves at a height of $6.0\times10^{5}$ m above the surface of a planet, and the gravitational force of the planet on it is $1.85\times10^{3}$ N. The radius of the planet is $3.4\times10^{6}$ m. What is the mass of the planet? %s' % GE,
    S(M25) + ' kg', [S(F25 * R25 ** 2 / (G * m25)) + ' kg', S(F25 * h25 ** 2 / (G * m25)) + ' kg', S(F25 * r25 / (G * m25)) + ' kg'], 'C',
    r'$r=3.4\times10^{6}+6.0\times10^{5}=4.0\times10^{6}$ m；$M=\dfrac{Fr^2}{Gm}=\dfrac{(1.85\times10^{3})(4.0\times10^{6})^2}{(6.67\times10^{-11})(500)}=%s$ kg。A：$r$ 取行星半徑；B：$r$ 取高度；D：$r$ 沒有平方。' % sci(M25),
    r'$r=3.4\times10^{6}+6.0\times10^{5}=4.0\times10^{6}$ m; $M=\dfrac{Fr^2}{Gm}=\dfrac{(1.85\times10^{3})(4.0\times10^{6})^2}{(6.67\times10^{-11})(500)}=%s$ kg. A: $r$ taken as the radius of the planet; B: $r$ taken as the height; D: $r$ not squared.' % sci(M25)))

# MC26 中：彗星近日點與遠日點
rP, rQ = 8.8e10, 5.3e12
k26 = (rQ / rP) ** 2
Q.append(mc(2,
    r'一顆彗星沿橢圓軌道繞太陽運行。它在最接近太陽時與太陽中心相距 $8.8\times10^{10}$ m，在最遠離太陽時相距 $5.3\times10^{12}$ m。彗星在最接近太陽時所受太陽的引力，是它在最遠離太陽時的多少倍？',
    r'A comet moves round the Sun in an elliptical orbit. At its closest point it is $8.8\times10^{10}$ m from the centre of the Sun, and at its farthest point it is $5.3\times10^{12}$ m away. How many times is the gravitational force of the Sun on the comet at the closest point compared with that at the farthest point?',
    S(k26), [sf(rQ / rP), S(1 / k26), sf(rP / rQ)], 'B',
    r'$F\propto\dfrac{1}{r^2}$：$\dfrac{F_\text{近}}{F_\text{遠}}=\left(\dfrac{5.3\times10^{12}}{8.8\times10^{10}}\right)^2=%s$。A：沒有平方；C：比例倒轉；D：比例倒轉而且沒有平方。' % sci(k26),
    r'$F\propto\dfrac{1}{r^2}$: $\dfrac{F_\text{closest}}{F_\text{farthest}}=\left(\dfrac{5.3\times10^{12}}{8.8\times10^{10}}\right)^2=%s$. A: not squared; C: ratio inverted; D: inverted and not squared.' % sci(k26)))

# MC27 中：一直線上三個物體，B 所受淨力
def fig27(L):
    return line_bodies(L, [(0, 0.45, 'A', '$2m$'), (3, 0.3, 'B', '$m$'), (6, 0.3, 'C', '$m$')],
                       [(0, 3, -1.0, '$d$'), (3, 6, -1.0, '$d$')])
Q.append(mc(2,
    r'三個小球 A、B 和 C 放在太空中同一直線上，質量分別為 $2m$、$m$ 和 $m$，相鄰兩球的球心相距 $d$，如下圖所示。只考慮三球之間的引力，B 所受的淨引力是多少？',
    r'Three small balls A, B and C of masses $2m$, $m$ and $m$ respectively are placed on a straight line in space. Adjacent centres are a distance $d$ apart, as shown below. Considering only the gravitational forces between the balls, what is the net gravitational force on B?',
    (r'$\dfrac{Gm^2}{d^2}$，指向 A', r'$\dfrac{Gm^2}{d^2}$, towards A'),
    [(r'$\dfrac{3Gm^2}{d^2}$，指向 A', r'$\dfrac{3Gm^2}{d^2}$, towards A'),
     (r'$\dfrac{Gm^2}{d^2}$，指向 C', r'$\dfrac{Gm^2}{d^2}$, towards C'),
     ('零', 'zero')], 'D',
    r'A 對 B 的引力 $=\dfrac{G(2m)m}{d^2}$，指向 A；C 對 B 的引力 $=\dfrac{Gm^2}{d^2}$，指向 C。兩力方向相反：淨力 $=\dfrac{2Gm^2}{d^2}-\dfrac{Gm^2}{d^2}=\dfrac{Gm^2}{d^2}$，指向 A。A：把兩力相加；B：方向錯；C：誤以為兩力抵消。',
    r'Force of A on B $=\dfrac{G(2m)m}{d^2}$ towards A; force of C on B $=\dfrac{Gm^2}{d^2}$ towards C. They are opposite: net force $=\dfrac{2Gm^2}{d^2}-\dfrac{Gm^2}{d^2}=\dfrac{Gm^2}{d^2}$ towards A. A: the two forces added; B: wrong direction; C: the forces wrongly assumed to cancel.',
    fig_zh=fig27('zh'), fig_en=fig27('en')))

# MC28 難：等邊三角形
def tri(L, lab=('X', 'Y', 'Z'), side='$a$'):
    import math as _m
    A, B_, C = (0, 0), (3.2, 0), (1.6, 3.2 * _m.sqrt(3) / 2)
    b = PIC + r'\draw (%.3f,%.3f) -- (%.3f,%.3f) -- (%.3f,%.3f) -- cycle;' % (A + B_ + C)
    for (x, y), l, (dx, dy) in zip((A, B_, C), lab, ((-0.45, -0.2), (0.45, -0.2), (0, 0.45))):
        b += ball(x, y, 0.22) + r'\node at (%.3f,%.3f) {%s};' % (x + dx, y + dy, l)
    b += r'\node[below,inner sep=4pt] at (1.6,0) {%s};' % side
    b += r'\node[above left,inner sep=2pt] at (0.8,1.39) {%s};' % side
    b += r'\node[above right,inner sep=2pt] at (2.4,1.39) {%s};' % side
    return b + END
Q.append(mc(3,
    r'三個質量同為 $m$ 的小球 X、Y 和 Z 放在太空中，位於一個邊長為 $a$ 的等邊三角形的三個頂點，如下圖所示。只考慮三球之間的引力，Z 所受的合引力大小是多少？',
    r'Three small balls X, Y and Z, each of mass $m$, are placed in space at the vertices of an equilateral triangle of side $a$, as shown below. Considering only the gravitational forces between the balls, what is the magnitude of the resultant gravitational force on Z?',
    r'$\dfrac{\sqrt{3}Gm^2}{a^2}$', [r'$\dfrac{2Gm^2}{a^2}$', r'$\dfrac{Gm^2}{a^2}$', '0'], 'A',
    r'X 和 Y 對 Z 的引力大小同為 $F=\dfrac{Gm^2}{a^2}$，分別沿 ZX 和 ZY，兩力夾角 $60^\circ$。合力 $=2F\cos30^\circ=\sqrt{3}F=\dfrac{\sqrt{3}Gm^2}{a^2}$，指向 XY 的中點。B：把兩力當作同方向相加；C：只計算一個力；D：誤以為兩力抵消。',
    r'X and Y each pull Z with $F=\dfrac{Gm^2}{a^2}$, along ZX and ZY, with $60^\circ$ between them. Resultant $=2F\cos30^\circ=\sqrt{3}F=\dfrac{\sqrt{3}Gm^2}{a^2}$, towards the mid-point of XY. B: forces added as if in the same direction; C: one force only; D: forces wrongly assumed to cancel.',
    fig_zh=tri('zh'), fig_en=tri('en')))

# MC29 難：同材料球半徑加倍並接觸
Q.append(mc(3,
    r'兩個相同的均勻實心金屬球互相接觸，它們之間的引力為 $F$。若改用兩個以同一種金屬造成、半徑是原來 2 倍的實心球，同樣互相接觸，它們之間的引力是多少？',
    r'Two identical uniform solid metal spheres are in contact and the gravitational force between them is $F$. They are replaced by two solid spheres made of the same metal but with twice the radius, also in contact. What is the gravitational force between them?',
    r'$16F$', [r'$4F$', r'$8F$', r'$64F$'], 'C',
    r'質量 $\propto$ 體積 $\propto$ 半徑$^3$，每個球的質量變為 8 倍；接觸時 $r=2\times$半徑，也變為 2 倍。$F\propto\dfrac{m_1m_2}{r^2}$：$\dfrac{8\times8}{2^2}=16$。A：誤以為質量與半徑的平方成正比（每個球的質量變為 4 倍，$\dfrac{4\times4}{2^2}=4$）；B：只計算一個球的質量改變，又忘記球心距離加倍；D：忘記球心距離也加倍。',
    r'Mass $\propto$ volume $\propto$ radius$^3$, so each mass becomes 8 times; when in contact $r=2\times$radius, which is also doubled. $F\propto\dfrac{m_1m_2}{r^2}$: $\dfrac{8\times8}{2^2}=16$. A: mass wrongly taken as proportional to radius$^2$ (each mass 4 times, $\dfrac{4\times4}{2^2}=4$); B: only one mass changed and the doubling of the centre separation ignored; D: the doubling of the centre separation ignored.'))

# MC30 中：重量減半的高度
h30 = (math.sqrt(2) - 1) * RE
Q.append(mc(2,
    r'一部探測器垂直上升。當地球對它的引力減至它在地面時的一半時，它離地面多高？%s' % RZ,
    r'A probe rises vertically. At what height above the ground is the gravitational force of the Earth on it half of that on the ground? %s' % RE_,
    S(h30) + ' m', [S(RE) + ' m', S(RE / 2) + ' m', S(math.sqrt(2) * RE) + ' m'], 'B',
    r'$\dfrac{F}{F_0}=\left(\dfrac{R}{r}\right)^2=\dfrac{1}{2}$，$r=\sqrt{2}R$；$h=(\sqrt{2}-1)R=0.414\times6.37\times10^{6}=%s$ m。A：誤以為 $F\propto\dfrac{1}{r}$，答 $h=R$；C：誤以為引力減半時高度是地球半徑的一半；D：答了與地心的距離。' % sci(h30),
    r'$\dfrac{F}{F_0}=\left(\dfrac{R}{r}\right)^2=\dfrac{1}{2}$, so $r=\sqrt{2}R$ and $h=(\sqrt{2}-1)R=0.414\times6.37\times10^{6}=%s$ m. A: $F\propto\dfrac{1}{r}$ wrongly used, giving $h=R$; C: the height wrongly taken as half the radius of the Earth; D: the distance from the centre given.' % sci(h30)))

# MC31 易：把地球視為質點
Q.append(mc(1,
    r'計算地球對太空中一顆衞星的引力時，可把地球（視為均勻球體）當作甚麼？',
    r'When calculating the gravitational force of the Earth on a satellite in space, the Earth (treated as a uniform sphere) can be regarded as',
    ('一個位於地心、具有地球全部質量的質點', 'a point mass at the centre of the Earth carrying the whole mass of the Earth'),
    [('一個位於地面上最接近衞星一點、具有地球全部質量的質點', 'a point mass carrying the whole mass of the Earth at the point on the ground nearest the satellite'),
     ('一個位於地心、具有地球一半質量的質點', 'a point mass carrying half the mass of the Earth at the centre of the Earth'),
     ('一個質量平均分佈在赤道上的圓環', 'a ring with its mass evenly distributed along the equator')], 'D',
    r'對球外的物體而言，均勻球體的引力等於全部質量集中於球心的質點的引力，所以 $r$ 要由地心量起。',
    r'For a body outside it, a uniform sphere attracts as if its whole mass were concentrated at its centre, so $r$ is measured from the centre of the Earth.'))

# MC32 易：距離減半、一個質量加倍
Q.append(mc(1,
    r'兩個物體之間的引力為 $F$。若其中一個物體的質量加倍，同時兩者之間的距離減半，引力變為多少？',
    r'The gravitational force between two bodies is $F$. If the mass of one body is doubled and the distance between them is halved at the same time, what does the force become?',
    r'$8F$', [r'$4F$', r'$2F$', r'$\dfrac{F}{2}$'], 'A',
    r'$F^{\prime}=F\times2\times\dfrac{1}{(1/2)^2}=8F$。B：$r$ 減半時誤以為 $F$ 只加倍；C：只計算了質量的改變；D：$r$ 的比例倒轉了。',
    r'$F^{\prime}=F\times2\times\dfrac{1}{(1/2)^2}=8F$. B: halving $r$ wrongly taken to double $F$ only; C: only the change of mass considered; D: the ratio for $r$ inverted.'))

# MC33 中：冥王星與冥衞一（km）
Mp, Mch, d33 = 1.30e22, 1.59e21, 1.96e7
F33 = G * Mp * Mch / d33 ** 2
Q.append(mc(2,
    r'冥王星和它的衞星冥衞一的質量分別為 $1.30\times10^{22}$ kg 和 $1.59\times10^{21}$ kg，兩者中心相距 19 600 km。兩者之間的引力是多少？%s' % GZ,
    r'Pluto and its moon Charon have masses $1.30\times10^{22}$ kg and $1.59\times10^{21}$ kg respectively. Their centres are 19 600 km apart. What is the gravitational force between them? %s' % GE,
    S(F33) + ' N', [S(G * Mp * Mch / (d33 / 1e3) ** 2) + ' N', S(G * Mp * Mch / d33) + ' N', S(G * Mp * Mch / (d33 / 2) ** 2) + ' N'], 'B',
    r'$r=19\,600$ km $=1.96\times10^{7}$ m；$F=\dfrac{(6.67\times10^{-11})(1.30\times10^{22})(1.59\times10^{21})}{(1.96\times10^{7})^2}=%s$ N。A：距離沒有換成 m；C：$r$ 沒有平方；D：誤把距離減半。' % sci(F33),
    r'$r=19\,600$ km $=1.96\times10^{7}$ m; $F=\dfrac{(6.67\times10^{-11})(1.30\times10^{22})(1.59\times10^{21})}{(1.96\times10^{7})^2}=%s$ N. A: distance not converted to m; C: $r$ not squared; D: distance wrongly halved.' % sci(F33)))

# MC34 中：火星車（直徑陷阱）
Mm, Dm, mr = 6.42e23, 6.78e6, 900.0
F34 = G * Mm * mr / (Dm / 2) ** 2
Q.append(mc(2,
    r'一部質量為 900 kg 的火星車停在火星表面。火星可視為質量 $6.42\times10^{23}$ kg、直徑 $6.78\times10^{6}$ m 的均勻球體。火星對火星車的引力是多少？%s' % GZ,
    r'A rover of mass 900 kg rests on the surface of Mars. Mars can be treated as a uniform sphere of mass $6.42\times10^{23}$ kg and diameter $6.78\times10^{6}$ m. What is the gravitational force of Mars on the rover? %s' % GE,
    S(F34) + ' N', [S(G * Mm * mr / Dm ** 2) + ' N', S(mr * 9.81) + ' N', S(G * Mm * mr / (Dm / 2)) + ' N'], 'A',
    r'$r=$ 火星半徑 $=\dfrac{6.78\times10^{6}}{2}=3.39\times10^{6}$ m；$F=\dfrac{(6.67\times10^{-11})(6.42\times10^{23})(900)}{(3.39\times10^{6})^2}=%s$ N。B：用了直徑；C：用了地球表面的重量；D：$r$ 沒有平方。' % sci(F34),
    r'$r=$ radius of Mars $=\dfrac{6.78\times10^{6}}{2}=3.39\times10^{6}$ m; $F=\dfrac{(6.67\times10^{-11})(6.42\times10^{23})(900)}{(3.39\times10^{6})^2}=%s$ N. B: the diameter used; C: the weight on the Earth used; D: $r$ not squared.' % sci(F34)))

# MC35 中：判斷題（地球與衞星）
Q.append(mc(2,
    r'一顆人造衞星繞地球運行。下列哪些陳述正確？\\(1) 衞星對地球的引力與地球對衞星的引力大小相等。\\(2) 衞星對地球的引力令地球產生的加速度小得可以忽略。\\(3) 若衞星的質量加倍而軌道不變，地球對它的引力也加倍。',
    r'An artificial satellite orbits the Earth. Which of the following statements are correct?\\(1) The gravitational force of the satellite on the Earth is equal in magnitude to that of the Earth on the satellite.\\(2) The acceleration of the Earth produced by the gravitational force of the satellite is negligibly small.\\(3) If the mass of the satellite is doubled while the orbit is unchanged, the gravitational force of the Earth on it is also doubled.',
    st('123'), [st('12'), st('13'), st('23')], 'D',
    r'(1) 牛頓第三定律：兩力大小相等、方向相反。(2) $a=\dfrac{F}{M}$，地球質量極大，加速度極小。(3) $F=\dfrac{GMm}{r^2}\propto m$。三句都正確。',
    r'(1) Newton’s third law: equal and opposite forces. (2) $a=\dfrac{F}{M}$; the mass of the Earth is huge, so its acceleration is tiny. (3) $F=\dfrac{GMm}{r^2}\propto m$. All three are correct.'))

# MC36 易：怎樣令引力增大
Q.append(mc(1,
    r'下列哪項改變會令地球對一顆衞星的引力增大？',
    r'Which of the following changes would increase the gravitational force of the Earth on a satellite?',
    ('把衞星移到較低的軌道', 'moving the satellite to a lower orbit'),
    [('把衞星移到較高的軌道', 'moving the satellite to a higher orbit'),
     ('換上質量較小的衞星', 'replacing it with a satellite of smaller mass'),
     ('令衞星在同一軌道上運行得較快', 'making the satellite move faster in the same orbit')], 'C',
    r'$F=\dfrac{GMm}{r^2}$：較低軌道的 $r$ 較小，$F$ 較大。A：$r$ 增大，$F$ 減小；B：$m$ 減小，$F$ 減小；D：引力與衞星速率無關。',
    r'$F=\dfrac{GMm}{r^2}$: a lower orbit has a smaller $r$, so $F$ is larger. A: $r$ increases and $F$ decreases; B: $m$ decreases and $F$ decreases; D: the gravitational force does not depend on the speed.'))

# MC37 難：F 對 1/r² 線圖求行星質量
m37 = 200.0
x37, y37 = 2.5e-14, 1500.0
slope = y37 / x37
M37 = slope / (G * m37)
Q.append(mc(3,
    r'一部質量為 200 kg 的探測器在不同位置量度行星 X 對它的引力 $F$，並記錄它與 X 中心的距離 $r$。下圖是 $F$ 對 $\dfrac{1}{r^2}$ 的線圖。X 的質量是多少？%s' % GZ,
    r'A probe of mass 200 kg measures the gravitational force $F$ of planet X on it at different positions, together with its distance $r$ from the centre of X. The graph shows $F$ against $\dfrac{1}{r^2}$. What is the mass of X? %s' % GE,
    S(M37) + ' kg', [S(slope) + ' kg', S(1500 / 2.5 / (G * m37)) + ' kg', S(slope / G) + ' kg'], 'B',
    r'斜率 $=\dfrac{1500}{2.5\times10^{-14}}=6.0\times10^{16}$ N m$^2$ $=GMm$。$M=\dfrac{6.0\times10^{16}}{(6.67\times10^{-11})(200)}=%s$ kg。A：把斜率當作質量；C：計算斜率時漏了橫軸的 $10^{-14}$；D：漏除探測器質量。' % sci(M37),
    r'Slope $=\dfrac{1500}{2.5\times10^{-14}}=6.0\times10^{16}$ N m$^2$ $=GMm$. $M=\dfrac{6.0\times10^{16}}{(6.67\times10^{-11})(200)}=%s$ kg. A: slope taken as the mass; C: the factor $10^{-14}$ on the horizontal axis omitted when finding the slope; D: not divided by the mass of the probe.' % sci(M37),
    **figs(graph_lin, 5, 4, ['0', '0.5', '1.0', '1.5', '2.0', '2.5'], ['0', '500', '1000', '1500', '2000'], (5, 3),
           r'$\dfrac{1}{r^2}$ / $10^{-14}$ m$^{-2}$', '$F$ / N')))

# MC38 易：兩艘船
mS, d38 = 5.0e7, 200.0
F38 = G * mS ** 2 / d38 ** 2
Q.append(mc(1,
    r'兩艘質量同為 $5.0\times10^{7}$ kg 的貨輪在海上並排停泊，兩者質心相距 200 m。兩艘船之間的引力約是多少？%s' % GZ,
    r'Two cargo ships, each of mass $5.0\times10^{7}$ kg, are berthed side by side at sea with their centres of mass 200 m apart. What is the approximate gravitational force between them? %s' % GE,
    sf(F38) + ' N', [sf(G * mS ** 2 / d38) + ' N', S(G * 2 * mS / d38 ** 2) + ' N', S(G * (mS / 1e3) ** 2 / d38 ** 2) + ' N'], 'C',
    r'$F=\dfrac{(6.67\times10^{-11})(5.0\times10^{7})^2}{200^2}=%s$ N（與船的重量相比微不足道）。A：$r$ 沒有平方；B：把兩個質量相加；D：把質量以噸代入。' % sf(F38),
    r'$F=\dfrac{(6.67\times10^{-11})(5.0\times10^{7})^2}{200^2}=%s$ N (negligible compared with the weights of the ships). A: $r$ not squared; B: masses added; D: masses substituted in tonnes.' % sf(F38)))

# MC39 中：引力為地面的 64%
Q.append(mc(2,
    r'一部探測器在某高度所受的地球引力是它在地面時的 64%。它離地面的高度是多少？（$R$ 為地球半徑）',
    r'At a certain height, the gravitational force of the Earth on a probe is 64% of that on the ground. What is its height above the ground? ($R$ is the radius of the Earth.)',
    r'$0.25R$', [r'$1.25R$', r'$0.56R$', r'$0.20R$'], 'D',
    r'$\left(\dfrac{R}{r}\right)^2=0.64$，$\dfrac{R}{r}=0.8$，$r=1.25R$，所以 $h=0.25R$。A：答了與地心的距離；B：沒有開方（$\dfrac{1}{0.64}=1.5625$）；C：誤以為 $h=(1-0.8)R$。',
    r'$\left(\dfrac{R}{r}\right)^2=0.64$, so $\dfrac{R}{r}=0.8$, $r=1.25R$ and $h=0.25R$. A: the distance from the centre given; B: square root not taken ($\dfrac{1}{0.64}=1.5625$); C: $h=(1-0.8)R$ wrongly used.'))

# MC40 難：密度減半、半徑加倍
Q.append(mc(3,
    r'行星 Y 的平均密度是地球的一半，半徑是地球的 2 倍。兩者均可視為均勻球體。一個物體在地球表面所受的重量為 $W$。它在 Y 表面所受的重量是多少？',
    r'Planet Y has half the average density of the Earth and twice its radius. Both can be treated as uniform spheres. An object has a weight $W$ on the surface of the Earth. What is its weight on the surface of Y?',
    r'$W$', [r'$2W$', r'$4W$', r'$\dfrac{W}{2}$'], 'A',
    r'$M=\rho\times\dfrac{4}{3}\pi R^3$：$\dfrac{M_Y}{M_E}=\dfrac{1}{2}\times2^3=4$。表面重量 $\propto\dfrac{M}{R^2}=\dfrac{4}{2^2}=1$，所以仍是 $W$。B：半徑沒有平方（$\dfrac{4}{2}=2$）；C：漏了半徑的影響；D：只考慮密度。',
    r'$M=\rho\times\dfrac{4}{3}\pi R^3$: $\dfrac{M_Y}{M_E}=\dfrac{1}{2}\times2^3=4$. Surface weight $\propto\dfrac{M}{R^2}=\dfrac{4}{2^2}=1$, so it is still $W$. B: radius not squared ($\dfrac{4}{2}=2$); C: effect of radius ignored; D: only density considered.'))

# MC41 中：太空站處引力百分比
h41 = 4.20e5
f41 = (RE / (RE + h41)) ** 2
Q.append(mc(2,
    r'一個太空站在離地面 420 km 的高度繞地球運行。地球對站內一名太空人的引力，約是他在地面時所受引力的百分之幾？%s' % RZ,
    r'A space station orbits the Earth at a height of 420 km above the ground. The gravitational force of the Earth on an astronaut inside is about what percentage of that on him on the ground? %s' % RE_,
    '%s%%' % sf(f41 * 100, 2), ['%s%%' % sf(RE / (RE + h41) * 100, 2), '%s%%' % sf((1 - f41) * 100, 2), '%s%%' % sf((h41 / RE) ** 2 * 100, 2)], 'B',
    r'$\dfrac{F}{F_0}=\left(\dfrac{6.37\times10^{6}}{6.37\times10^{6}+4.20\times10^{5}}\right)^2=%s$，約 %s%%。太空人仍受很大的引力。A：沒有平方；C：答了減少的百分比；D：誤用 $\left(\dfrac{h}{R}\right)^2$。' % (sf(f41), sf(f41 * 100, 2)),
    r'$\dfrac{F}{F_0}=\left(\dfrac{6.37\times10^{6}}{6.37\times10^{6}+4.20\times10^{5}}\right)^2=%s$, i.e. about %s%%. The astronaut still experiences a large gravitational force. A: not squared; C: the percentage decrease given; D: $\left(\dfrac{h}{R}\right)^2$ wrongly used.' % (sf(f41), sf(f41 * 100, 2))))

# MC42 難：總質量固定時何時引力最大
Q.append(mc(3,
    r'把一團總質量為 $M$ 的黏土分成兩個小球，質量分別為 $m$ 和 $M-m$，然後把兩球放在太空中，球心相距固定距離 $d$（$d$ 遠大於球的大小）。$m$ 取甚麼值時兩球之間的引力最大？',
    r'A lump of clay of total mass $M$ is divided into two small balls of masses $m$ and $M-m$. The balls are placed in space with their centres a fixed distance $d$ apart ($d$ is much larger than the size of the balls). For what value of $m$ is the gravitational force between them the greatest?',
    r'$m=\dfrac{M}{2}$', [r'$m=\dfrac{M}{3}$', r'$m=\dfrac{M}{4}$', ('與 $m$ 的值無關', 'It does not depend on $m$')], 'C',
    r'$F=\dfrac{Gm(M-m)}{d^2}$。$d$ 固定，$F$ 取決於乘積 $m(M-m)$。兩個數之和固定（$=M$）時，兩數相等時乘積最大，所以 $m=\dfrac{M}{2}$。例如 $M=12$ kg：$m=6$ kg 時乘積 $=36$；$m=4$ kg（A）時 $=32$；$m=3$ kg（B）時 $=27$。D：誤以為引力只取決於總質量。',
    r'$F=\dfrac{Gm(M-m)}{d^2}$. As $d$ is fixed, $F$ depends on the product $m(M-m)$. When the sum of two numbers is fixed ($=M$), their product is greatest when they are equal, so $m=\dfrac{M}{2}$. E.g. for $M=12$ kg: the product is 36 when $m=6$ kg, 32 when $m=4$ kg (A) and 27 when $m=3$ kg (B). D: the force wrongly thought to depend only on the total mass.'))

# MC43 中：兩顆小行星（直徑）
DA, DB, gap43 = 800.0, 160.0, 1040.0
r43 = gap43 + DA / 2 + DB / 2
def fig43(L):
    t = {'zh': ('小行星 A', '小行星 B'), 'en': ('asteroid A', 'asteroid B')}[L]
    b = PIC + ball(0, 0, 1.0, None) + ball(3.6, 0, 0.2, None)
    b += r'\node[above,inner sep=3pt] at (0,1.0) {%s}; \node[right,inner sep=3pt] at (3.75,0.3) {%s};' % t
    b += r'\draw[gray] (-1,0) -- (-1,-1.45) (1,0) -- (1,-1.45) (3.8,0) -- (3.8,-1.45);'
    b += dimh(-1, 1, -1.3, '800 m', tick=False)
    b += dimh(1, 3.4, 0, '1.04 km', 'above', tick=False)
    b += r'\draw[gray] (3.4,0) -- (3.4,-1.45);' + dimh(3.4, 3.8, -1.3, '', tick=False) + r'\node[right] at (3.8,-1.3) {160 m};'
    b += r'\node[font=\footnotesize] at (1.8,-2.05) {%s};' % NTS[L]
    return b + END
Q.append(mc(2,
    r'兩顆可視為均勻球體的小行星 A 和 B，直徑分別為 800 m 和 160 m，兩者表面最接近處相距 1.04 km，如下圖所示。計算兩者之間的引力時，$r$ 應取多少？',
    r'Two asteroids A and B, which can be treated as uniform spheres, have diameters 800 m and 160 m respectively. The closest distance between their surfaces is 1.04 km, as shown below. What value of $r$ should be used to calculate the gravitational force between them?',
    '%d m' % r43, ['%d m' % (gap43 + DA + DB), '%d m' % gap43, '%d m' % (gap43 + DA / 2)], 'D',
    r'$r$ 是兩球心距離 $=1040+\dfrac{800}{2}+\dfrac{160}{2}=%d$ m。A：加了兩個直徑；B：只用了表面距離；C：只加了 A 的半徑。' % r43,
    r'$r$ is the distance between the centres $=1040+\dfrac{800}{2}+\dfrac{160}{2}=%d$ m. A: both diameters added; B: surface separation only; C: only the radius of A added.' % r43,
    fig_zh=fig43('zh'), fig_en=fig43('en')))

# MC44 易：引力方向
Q.append(mc(1,
    r'一顆衞星沿圓形軌道繞某行星運行。行星對衞星的引力方向是怎樣的？',
    r'A moon moves in a circular orbit around a planet. What is the direction of the gravitational force of the planet on the moon?',
    ('指向行星的中心', 'towards the centre of the planet'),
    [('沿衞星運動的方向', 'along the direction of motion of the moon'),
     ('背離行星的中心', 'away from the centre of the planet'),
     ('指向行星表面上最接近衞星的一點，但不經過行星中心', 'towards the nearest point on the surface of the planet, not passing through its centre')], 'B',
    r'引力沿兩物體中心的連線，互相吸引，所以指向行星中心。它與速度垂直，提供衞星作圓周運動所需的向心力。',
    r'The gravitational force acts along the line joining the centres and is attractive, so it points towards the centre of the planet. It is perpendicular to the velocity and provides the centripetal force for the circular motion.'))

# MC45 易：數據表找規律
Q.append(mc(1,
    r'下表列出一部太空船與某行星中心的距離 $r$ 及行星對它的引力 $F$。表中 $X$ 的值是多少？',
    r'The table shows the distance $r$ of a spacecraft from the centre of a planet and the gravitational force $F$ of the planet on it. What is the value of $X$ in the table?',
    '225', ['900', '100', sf(3600 / 64)], 'A',
    r'$r$ 變為 2、3 倍時，$F$ 變為 $\dfrac{1}{4}$、$\dfrac{1}{9}$：$F\propto\dfrac{1}{r^2}$。$r$ 變為 4 倍：$X=\dfrac{3600}{16}=225$。B：誤以為 $F\propto\dfrac{1}{r}$；C：誤把 400 再除以 4；D：誤以為 $F\propto\dfrac{1}{r^3}$。',
    r'When $r$ becomes 2 and 3 times, $F$ becomes $\dfrac{1}{4}$ and $\dfrac{1}{9}$: $F\propto\dfrac{1}{r^2}$. For $r$ 4 times: $X=\dfrac{3600}{16}=225$. B: $F\propto\dfrac{1}{r}$ wrongly used; C: 400 wrongly divided by 4 again; D: $F\propto\dfrac{1}{r^3}$ wrongly used.',
    **tab([('$r$ / $10^{7}$ m', ['1.0', '2.0', '3.0', '4.0']), ('$F$ / N', ['3600', '900', '400', '$X$'])],
          [('$r$ / $10^{7}$ m', ['1.0', '2.0', '3.0', '4.0']), ('$F$ / N', ['3600', '900', '400', '$X$'])])))

# MC46 難：地球引力是月球引力 4 倍的位置
k46 = math.sqrt(81 / 4)
x46 = k46 / (1 + k46)
Q.append(mc(3,
    r'地球的質量是月球的 81 倍，地心與月心相距 $d$。一部太空船位於兩者中心的連線上、在地球與月球之間。在該處地球對它的引力是月球對它的引力的 4 倍。太空船與地心相距多遠？',
    r'The mass of the Earth is 81 times that of the Moon, and their centres are a distance $d$ apart. A spacecraft is on the line joining their centres, between the Earth and the Moon. There, the gravitational force of the Earth on it is 4 times that of the Moon. How far is the spacecraft from the centre of the Earth?',
    '$%sd$' % sf(x46), ['$%sd$' % sf(0.9), '$%sd$' % sf(20.25 / 21.25), '$%sd$' % sf(2.25 / 3.25)], 'C',
    r'設與地心相距 $x$：$\dfrac{81}{x^2}=4\times\dfrac{1}{(d-x)^2}$，$\dfrac{x}{d-x}=\sqrt{\dfrac{81}{4}}=4.5$，$x=\dfrac{4.5}{5.5}d=%sd$。A：兩力相等的位置；B：沒有開方；D：只把 81 開方而沒有把 4 開方。' % sf(x46),
    r'Let the distance from the Earth be $x$: $\dfrac{81}{x^2}=4\times\dfrac{1}{(d-x)^2}$, so $\dfrac{x}{d-x}=\sqrt{\dfrac{81}{4}}=4.5$ and $x=\dfrac{4.5}{5.5}d=%sd$. A: the point where the forces are equal; B: square root not taken; D: square root of 81 taken but not of 4.' % sf(x46)))

# MC47 中：由實驗數據求 G
m47a, m47b, r47 = 1.50, 158.0, 0.230
F47 = 2.99e-7
G47 = F47 * r47 ** 2 / (m47a * m47b)
Q.append(mc(2,
    r'在一個量度萬有引力常數的實驗中，一個 1.50 kg 的小鉛球與一個 158 kg 的大鉛球的球心相距 0.230 m，量得兩者之間的引力為 $2.99\times10^{-7}$ N。由這些數據求得 $G$ 的值是多少？',
    r'In an experiment to measure the universal gravitational constant, a small lead sphere of 1.50 kg and a large lead sphere of 158 kg have their centres 0.230 m apart. The gravitational force between them is measured to be $2.99\times10^{-7}$ N. What value of $G$ is obtained from these data?',
    S(G47) + r' N m$^2$ kg$^{-2}$', [S(F47 * r47 / (m47a * m47b)) + r' N m$^2$ kg$^{-2}$', S(F47 * r47 ** 2 / (m47a + m47b)) + r' N m$^2$ kg$^{-2}$', S(F47 * (2 * r47) ** 2 / (m47a * m47b)) + r' N m$^2$ kg$^{-2}$'], 'D',
    r'$G=\dfrac{Fr^2}{m_1m_2}=\dfrac{(2.99\times10^{-7})(0.230)^2}{(1.50)(158)}=%s$ N m$^2$ kg$^{-2}$。A：$r$ 沒有平方；B：把兩個質量相加；C：把 $r$ 加倍。' % sci(G47),
    r'$G=\dfrac{Fr^2}{m_1m_2}=\dfrac{(2.99\times10^{-7})(0.230)^2}{(1.50)(158)}=%s$ N m$^2$ kg$^{-2}$. A: $r$ not squared; B: masses added; C: $r$ doubled.' % sci(G47)))

# MC48 中：判斷題（定律的應用）
Q.append(mc(2,
    r'下列有關牛頓萬有引力定律的陳述，哪些正確？\\(1) 兩個形狀不規則的物體相距很遠（遠大於物體的大小）時，可以把它們當作質點計算引力。\\(2) 在月球上量度 $G$，所得的值與在地球上量度的相同。\\(3) 把兩個物體浸在水中，它們之間的引力會變為零。',
    r'Which of the following statements about Newton’s law of gravitation are correct?\\(1) When two irregularly shaped bodies are very far apart (much larger than their sizes), they can be treated as point masses to calculate the force.\\(2) A measurement of $G$ on the Moon gives the same value as on the Earth.\\(3) If two bodies are immersed in water, the gravitational force between them becomes zero.',
    st('12'), [st('1'), st('13'), st('23')], 'B',
    r'(1) 距離遠大於大小時，物體可視為質點。(2) $G$ 是萬有引力常數，在任何地方都相同。(3) 錯：引力不會被介質阻隔。',
    r'(1) When the separation is much larger than their sizes, the bodies can be treated as point masses. (2) $G$ is a universal constant, the same everywhere. (3) Wrong: gravitational force is not blocked by any medium.'))

# MC49 中：高度等於直徑
W49 = 540.0
Q.append(mc(2,
    r'一部登陸器在某行星表面所受的重量為 540 N。它升到離行星表面的高度等於行星直徑之處時，行星對它的引力是多少？',
    r'A lander has a weight of 540 N on the surface of a planet. It rises to a height above the surface equal to the diameter of the planet. What is the gravitational force of the planet on it there?',
    sf(W49 / 9, 2) + ' N', [sf(W49 / 4) + ' N', sf(W49 / 3) + ' N', sf(W49 / 2.25) + ' N'], 'A',
    r'高度 $=2R$，所以 $r=R+2R=3R$；$F=540\times\dfrac{1}{3^2}=%s$ N。B：誤用 $r=2R$；C：誤以為 $F\propto\dfrac{1}{r}$；D：把直徑當作半徑的一半（$r=1.5R$）。' % sf(W49 / 9, 2),
    r'Height $=2R$, so $r=R+2R=3R$; $F=540\times\dfrac{1}{3^2}=%s$ N. B: $r=2R$ wrongly used; C: $F\propto\dfrac{1}{r}$ wrongly used; D: diameter wrongly taken as half the radius ($r=1.5R$).' % sf(W49 / 9, 2)))

# MC50 難：兩衞星引力比
Q.append(mc(3,
    r'衞星 X（質量 400 kg）在離地面高度 $R$ 處繞地球運行，衞星 Y（質量 900 kg）在離地面高度 $2R$ 處繞地球運行，$R$ 為地球半徑。地球對 X 和 Y 的引力之比 $F_X:F_Y$ 是多少？',
    r'Satellite X (mass 400 kg) orbits the Earth at a height $R$ above the ground, and satellite Y (mass 900 kg) orbits at a height $2R$ above the ground, where $R$ is the radius of the Earth. What is the ratio $F_X:F_Y$ of the gravitational forces of the Earth on X and Y?',
    '1 : 1', ['16 : 9', '2 : 3', '4 : 9'], 'C',
    r'$r_X=2R$，$r_Y=3R$。$F\propto\dfrac{m}{r^2}$：$F_X:F_Y=\dfrac{400}{2^2}:\dfrac{900}{3^2}=100:100=1:1$。A：用高度 $R$ 和 $2R$ 代替 $r$；B：$r$ 沒有平方；D：只比較了質量。',
    r'$r_X=2R$ and $r_Y=3R$. $F\propto\dfrac{m}{r^2}$: $F_X:F_Y=\dfrac{400}{2^2}:\dfrac{900}{3^2}=100:100=1:1$. A: the heights $R$ and $2R$ used instead of $r$; B: $r$ not squared; D: masses only compared.'))

# =====================================================================
# SQ
# =====================================================================
# SQ1 易：實驗室兩鉛球
mA, mB, rA, rB, gp = 20.0, 5.0, 0.085, 0.050, 0.065
r1 = rA + gp + rB
F1 = G * mA * mB / r1 ** 2
W1 = mB * 9.81
Q.append(sq(1,
    r'兩個均勻鉛球 A 和 B 放在水平桌面上，質量分別為 20 kg 和 5.0 kg，半徑分別為 0.085 m 和 0.050 m。兩球表面最接近處相距 0.065 m，如圖所示。%s' % GZ,
    r'Two uniform lead spheres A and B are placed on a horizontal bench. Their masses are 20 kg and 5.0 kg and their radii are 0.085 m and 0.050 m respectively. The closest distance between their surfaces is 0.065 m, as shown. %s' % GE,
    [P(1, 2, r'計算時兩球之間的距離 $r$ 應取多少？', r'What distance $r$ between the spheres should be used in the calculation?',
       r'$r=0.085+0.065+0.050=0.20$ m', r'$r=0.085+0.065+0.050=0.20$ m', '1A'),
     P(2, 3, r'計算兩球之間的引力。', r'Calculate the gravitational force between the spheres.',
       r'$F=\dfrac{(6.67\times10^{-11})(20)(5.0)}{0.20^2}$ (1M) $=%s$ N (1A)' % sci(F1),
       r'$F=\dfrac{(6.67\times10^{-11})(20)(5.0)}{0.20^2}$ (1M) $=%s$ N (1A)' % sci(F1), '1M+1A'),
     P(2, 3, r'B 受到 A 的吸引，但 B 一直靜止在桌面上。試加以解釋。', r'B is attracted by A, but B stays at rest on the bench. Explain why.',
       r'引力只有約 $%s$ N，遠小於 B 的重量（約 %s N）(1)；桌面對 B 的靜摩擦力足以抵銷這個微小的力，所以 B 所受淨力為零而保持靜止 (1)。' % (sci(F1, 2), sf(W1, 2)),
       r'The force is only about $%s$ N, far smaller than the weight of B (about %s N) (1); static friction from the bench easily balances this tiny force, so the net force on B is zero and it stays at rest (1).' % (sci(F1, 2), sf(W1, 2)), '1+1')],
    **figs(spheres, [(0, 1.1, 'A'), (3.0, 0.65, 'B')], [(1.1, 2.35, 'gap', '0.065 m')])))

# SQ2 中：氣象氣球
mi, hb = 12.0, 3.0e4
rb = RE + hb
Fg0 = G * ME * mi / RE ** 2
Fgh = G * ME * mi / rb ** 2
pct2 = (1 - Fgh / Fg0) * 100
Q.append(sq(2,
    r'一個氣象氣球把一套質量為 12 kg 的儀器帶到離地面 30 km 的高空，如圖所示。%s' % EZ,
    r'A weather balloon carries a set of instruments of mass 12 kg to a height of 30 km above the ground, as shown. %s' % EE,
    [P(2, 3, r'計算地球在地面時對儀器的引力。', r'Calculate the gravitational force of the Earth on the instruments on the ground.',
       r'$F_0=\dfrac{(6.67\times10^{-11})(5.97\times10^{24})(12)}{(6.37\times10^{6})^2}$ (1M) $=%s$ N (1A)' % sf(Fg0),
       r'$F_0=\dfrac{(6.67\times10^{-11})(5.97\times10^{24})(12)}{(6.37\times10^{6})^2}$ (1M) $=%s$ N (1A)' % sf(Fg0), '1M+1A'),
     P(2, 3, r'計算儀器在 30 km 高空時地球對它的引力，並求它比在地面時減少了百分之幾。', r'Calculate the gravitational force of the Earth on the instruments at 30 km, and find the percentage decrease compared with that on the ground.',
       r'$r=6.37\times10^{6}+3.0\times10^{4}=6.40\times10^{6}$ m；$F=%s$ N (1A)；減少 $=%s$%% (1A)' % (sf(Fgh), sf(pct2, 2)),
       r'$r=6.37\times10^{6}+3.0\times10^{4}=6.40\times10^{6}$ m; $F=%s$ N (1A); decrease $=%s$%% (1A)' % (sf(Fgh), sf(pct2, 2)), '1A+1A'),
     P(2, 3, r'一名學生用 $F=\dfrac{GMm}{h^2}$ 計算，其中 $h=30$ km。指出他的錯誤，並說明他所得的結果會偏大還是偏小。', r'A student calculates using $F=\dfrac{GMm}{h^2}$ with $h=30$ km. Point out his mistake and state whether his result would be too large or too small.',
       r'$r$ 應是儀器與地心的距離 $R+h$，不是離地面高度 (1)；$h$ 遠小於 $R+h$，所以結果偏大很多（約大 $4.6\times10^{4}$ 倍）(1)。',
       r'$r$ should be the distance from the centre of the Earth, $R+h$, not the height above the ground (1); $h$ is much smaller than $R+h$, so the result is far too large (about $4.6\times10^{4}$ times) (1).', '1+1')],
    **figs(planet, {'zh': '地球', 'en': 'Earth'}, '', hlab='30 km', Rlab=r'$6.37\times10^{6}$ m', kind='balloon')))
# 註：planet() 的名稱參數按語言給
assert abs((rb / hb) ** 2 - 4.55e4) / 4.55e4 < 0.01

# SQ3 易：填表
F03 = 1200.0
Q.append(sq(1,
    r'一部太空船在地球表面所受的地球引力為 1200 N。下表列出太空船與地心的距離 $r$（$R$ 為地球半徑）。',
    r'A spacecraft experiences a gravitational force of 1200 N from the Earth on the surface of the Earth. The table lists the distance $r$ of the spacecraft from the centre of the Earth ($R$ is the radius of the Earth).',
    [P(3, 3, r'求表中 $F_1$、$F_2$ 和 $F_3$ 的值。', r'Find the values of $F_1$, $F_2$ and $F_3$ in the table.',
       r'$F\propto\dfrac{1}{r^2}$：$F_1=\dfrac{1200}{4}=300$ N (1A)；$F_2=\dfrac{1200}{9}=%s$ N (1A)；$F_3=\dfrac{1200}{25}=48$ N (1A)' % sf(F03 / 9),
       r'$F\propto\dfrac{1}{r^2}$: $F_1=\dfrac{1200}{4}=300$ N (1A); $F_2=\dfrac{1200}{9}=%s$ N (1A); $F_3=\dfrac{1200}{25}=48$ N (1A)' % sf(F03 / 9), '1A+1A+1A'),
     P(2, 2, r'太空船在離地面高度 $R$ 處，地球對它的引力是多少？', r'What is the gravitational force of the Earth on the spacecraft at a height $R$ above the ground?',
       r'$r=R+R=2R$ (1)，所以 $F=300$ N (1A)', r'$r=R+R=2R$ (1), so $F=300$ N (1A)', '1+1A')],
    **tab([('$r$', ['$R$', '$2R$', '$3R$', '$5R$']), ('$F$ / N', ['1200', '$F_1$', '$F_2$', '$F_3$'])],
          [('$r$', ['$R$', '$2R$', '$3R$', '$5R$']), ('$F$ / N', ['1200', '$F_1$', '$F_2$', '$F_3$'])])))

# SQ4 中：月球對地球上一個人的引力
mpn = 60.0
Mmoon, dEM = 7.35e22, 3.84e8
dpm = dEM - RE
Fm = G * Mmoon * mpn / dpm ** 2
Fe = G * ME * mpn / RE ** 2
Q.append(sq(2,
    r'一名質量為 60 kg 的學生站在地球表面上最接近月球的一點。地心與月心相距 $3.84\times10^{8}$ m，月球質量為 $7.35\times10^{22}$ kg。%s' % EZ,
    r'A student of mass 60 kg stands at the point on the surface of the Earth nearest the Moon. The centres of the Earth and the Moon are $3.84\times10^{8}$ m apart and the mass of the Moon is $7.35\times10^{22}$ kg. %s' % EE,
    [P(2, 3, r'計算月球對學生的引力。', r'Calculate the gravitational force of the Moon on the student.',
       r'$r=3.84\times10^{8}-6.37\times10^{6}=%s$ m (1M)；$F_M=\dfrac{(6.67\times10^{-11})(7.35\times10^{22})(60)}{(%s)^2}=%s$ N (1A)' % (sci(dpm), sci(dpm), sci(Fm)),
       r'$r=3.84\times10^{8}-6.37\times10^{6}=%s$ m (1M); $F_M=\dfrac{(6.67\times10^{-11})(7.35\times10^{22})(60)}{(%s)^2}=%s$ N (1A)' % (sci(dpm), sci(dpm), sci(Fm)), '1M+1A'),
     P(2, 3, r'計算地球對學生的引力，並求這個力是月球對學生的引力的多少倍。', r'Calculate the gravitational force of the Earth on the student, and find how many times it is that of the Moon.',
       r'$F_E=\dfrac{(6.67\times10^{-11})(5.97\times10^{24})(60)}{(6.37\times10^{6})^2}=%s$ N (1A)；$\dfrac{F_E}{F_M}=%s$ (1A)' % (sf(Fe), sci(Fe / Fm)),
       r'$F_E=\dfrac{(6.67\times10^{-11})(5.97\times10^{24})(60)}{(6.37\times10^{6})^2}=%s$ N (1A); $\dfrac{F_E}{F_M}=%s$ (1A)' % (sf(Fe), sci(Fe / Fm)), '1A+1A'),
     P(1, 2, r'有人說：「月球的引力令我們在月圓晚上感到明顯較輕。」根據以上結果評論這個說法。', r'Someone says, “The pull of the Moon makes us feel noticeably lighter on full-moon nights.” Comment on this claim using the results above.',
       r'月球的引力只有地球引力的約 $%s$，影響小得察覺不到，說法不正確 (1)。' % sci(Fm / Fe, 2),
       r'The pull of the Moon is only about $%s$ of that of the Earth, far too small to notice, so the claim is wrong (1).' % sci(Fm / Fe, 2), '1')]))

# SQ5 中：雙星
M5a, M5b, d5 = 2.0e30, 6.0e30, 4.0e11
F5 = G * M5a * M5b / d5 ** 2
def fig5(L):
    t = {'zh': ('星體 X', '星體 Y'), 'en': ('star X', 'star Y')}[L]
    b = PIC + ball(0, 0, 0.45) + ball(6, 0, 0.75)
    b += r'\node[above,inner sep=3pt,align=center] at (0,0.45) {%s\\$2.0\times10^{30}$ kg};' % t[0]
    b += r'\node[above,inner sep=3pt,align=center] at (6,0.75) {%s\\$6.0\times10^{30}$ kg};' % t[1]
    b += r'\draw[dashed] (0,0) -- (6,0);' + dimh(0, 6, -1.2, r'$4.0\times10^{11}$ m')
    b += r'\node[font=\footnotesize] at (3,-2.0) {%s};' % NTS[L]
    return b + END
Q.append(sq(2,
    r'雙星系統由兩顆星體 X 和 Y 組成，它們的質量和中心距離如圖所示。不計其他天體的影響。%s' % GZ,
    r'A binary star system consists of two stars X and Y. Their masses and the distance between their centres are shown. Ignore the effects of other bodies. %s' % GE,
    [P(2, 3, r'計算 X 和 Y 之間的引力。', r'Calculate the gravitational force between X and Y.',
       r'$F=\dfrac{(6.67\times10^{-11})(2.0\times10^{30})(6.0\times10^{30})}{(4.0\times10^{11})^2}$ (1M) $=%s$ N (1A)' % sci(F5),
       r'$F=\dfrac{(6.67\times10^{-11})(2.0\times10^{30})(6.0\times10^{30})}{(4.0\times10^{11})^2}$ (1M) $=%s$ N (1A)' % sci(F5), '1M+1A'),
     P(2, 3, r'計算 X 和 Y 各自因這個力而產生的加速度。', r'Calculate the acceleration of each of X and Y produced by this force.',
       r'$a_X=\dfrac{F}{m_X}=%s$ m s$^{-2}$ (1A)；$a_Y=\dfrac{F}{m_Y}=%s$ m s$^{-2}$ (1A)' % (sci(F5 / M5a), sci(F5 / M5b)),
       r'$a_X=\dfrac{F}{m_X}=%s$ m s$^{-2}$ (1A); $a_Y=\dfrac{F}{m_Y}=%s$ m s$^{-2}$ (1A)' % (sci(F5 / M5a), sci(F5 / M5b)), '1A+1A'),
     P(2, 2, r'兩星所受的引力大小相同，但加速度不同。試加以解釋。', r'The two stars experience gravitational forces of the same magnitude but have different accelerations. Explain why.',
       r'兩力是作用力與反作用力，大小相等 (1)；由 $a=\dfrac{F}{m}$，質量較大的 Y 加速度較小（是 X 的 $\dfrac{1}{3}$）(1)。',
       r'The forces are an action-and-reaction pair, so they are equal in magnitude (1); by $a=\dfrac{F}{m}$, Y with the larger mass has a smaller acceleration ($\dfrac{1}{3}$ of that of X) (1).', '1+1')],
    fig_zh=fig5('zh'), fig_en=fig5('en')))

# SQ6 中：行星與其衞星之間的平衡點
k6, D6 = 49.0, 4.0e8
x6 = D6 * 7 / 8
def fig6(L):
    t = {'zh': ('行星 P', '衞星 S', '太空船'), 'en': ('planet P', 'moon S', 'spacecraft')}[L]
    b = PIC + r'\draw[dashed,gray] (0,0) -- (7,0);' + ball(0, 0, 0.8) + ball(7, 0, 0.3)
    b += r'\node[above,inner sep=3pt] at (0,0.8) {%s}; \node[above,inner sep=3pt] at (7,0.3) {%s};' % (t[0], t[1])
    b += r'\fill (5.6,0) circle (2pt); \node[above,inner sep=3pt] at (5.6,0.05) {N};'
    b += r'\draw[gray] (0,-0.8) -- (0,-1.75) (5.6,-0.1) -- (5.6,-1.2) (7,-0.3) -- (7,-1.75);'
    b += dimh(0, 5.6, -1.05, '$x$', 'above', tick=False) + dimh(0, 7, -1.6, r'$4.0\times10^{8}$ m', tick=False)
    b += r'\node[font=\footnotesize] at (3.5,-2.4) {%s};' % NTS[L]
    return b + END
Q.append(sq(2,
    r'行星 P 的質量是其衞星 S 的 49 倍，兩者中心相距 $4.0\times10^{8}$ m。在兩者中心連線上的 N 點，P 和 S 對一部太空船的引力大小相等，如圖所示。不計其他天體的影響。',
    r'Planet P has 49 times the mass of its moon S, and their centres are $4.0\times10^{8}$ m apart. At point N on the line joining their centres, the gravitational forces of P and S on a spacecraft are equal in magnitude, as shown. Ignore the effects of other bodies.',
    [P(2, 3, r'設 N 與 P 中心的距離為 $x$。寫出一條關於 $x$ 的方程，並求 $x$。', r'Let the distance of N from the centre of P be $x$. Write an equation in $x$ and find $x$.',
       r'$\dfrac{G(49M)m}{x^2}=\dfrac{GMm}{(4.0\times10^{8}-x)^2}$ (1M)；$\dfrac{x}{4.0\times10^{8}-x}=7$，$x=%s$ m (1A)' % sci(x6),
       r'$\dfrac{G(49M)m}{x^2}=\dfrac{GMm}{(4.0\times10^{8}-x)^2}$ (1M); $\dfrac{x}{4.0\times10^{8}-x}=7$, $x=%s$ m (1A)' % sci(x6), '1M+1A'),
     P(1, 2, r'太空船在 N 點所受的淨引力是多少？', r'What is the net gravitational force on the spacecraft at N?',
       r'零（兩力大小相等、方向相反）(1A)', r'Zero (the two forces are equal and opposite) (1A)', '1A'),
     P(2, 3, r'太空船關掉引擎，由 N 點稍為移向 S。描述它其後所受淨引力的方向，並解釋。', r'The spacecraft, with its engine off, moves slightly from N towards S. Describe the direction of the net gravitational force on it afterwards and explain.',
       r'淨力指向 S (1)；移近 S 時 S 的引力增大、P 的引力減小（$F\propto\dfrac{1}{r^2}$），S 的引力較大 (1)。',
       r'The net force points towards S (1); moving closer to S increases the pull of S and decreases that of P ($F\propto\dfrac{1}{r^2}$), so the pull of S is larger (1).', '1+1')],
    fig_zh=fig6('zh'), fig_en=fig6('en')))

# SQ7 中：F–r 線圖
Q.append(sq(2,
    r'下圖顯示地球對一顆探測器的引力 $F$ 隨探測器與地心距離 $r$ 的變化（$r\ge R$，$R$ 為地球半徑）。探測器在地面所受的引力為 750 N。',
    r'The graph shows how the gravitational force $F$ of the Earth on a probe varies with the distance $r$ of the probe from the centre of the Earth ($r\ge R$, where $R$ is the radius of the Earth). The force on the probe on the ground is 750 N.',
    [P(2, 2, r'求 $r=2R$ 及 $r=3R$ 時的 $F$。', r'Find $F$ when $r=2R$ and when $r=3R$.',
       r'$F(2R)=\dfrac{750}{4}=%s$ N (1A)；$F(3R)=\dfrac{750}{9}=%s$ N (1A)' % (sf(750 / 4), sf(750 / 9)),
       r'$F(2R)=\dfrac{750}{4}=%s$ N (1A); $F(3R)=\dfrac{750}{9}=%s$ N (1A)' % (sf(750 / 4), sf(750 / 9)), '1A+1A'),
     P(2, 3, r'探測器在離地面多高時，地球對它的引力是 $\dfrac{750}{16}$ N？以 $R$ 表示答案。', r'At what height above the ground is the gravitational force of the Earth on the probe $\dfrac{750}{16}$ N? Give the answer in terms of $R$.',
       r'$\dfrac{F}{F_0}=\dfrac{1}{16}$，$r=4R$ (1M)；高度 $=4R-R=3R$ (1A)', r'$\dfrac{F}{F_0}=\dfrac{1}{16}$, so $r=4R$ (1M); height $=4R-R=3R$ (1A)', '1M+1A'),
     P(2, 2, r'若以 $F$ 對 $\dfrac{1}{r^2}$ 作圖，描述所得線圖，並寫出其斜率代表甚麼。', r'If $F$ is plotted against $\dfrac{1}{r^2}$, describe the graph obtained and state what its slope represents.',
       r'穿過原點的直線 (1)；斜率 $=GMm$（$M$ 為地球質量，$m$ 為探測器質量）(1)', r'A straight line through the origin (1); slope $=GMm$ ($M$: mass of the Earth, $m$: mass of the probe) (1)', '1+1')],
    **figs(graph_Fr, '750')))

# SQ8 易：火箭升空時引力的變化（表）
mr8 = 2.0e5
hs = [0, 1.0e5, 1.0e6, 1.0e7]
Fs8 = [G * ME * mr8 / (RE + h) ** 2 for h in hs]
Q.append(sq(1,
    r'一枚質量為 $2.0\times10^{5}$ kg 的火箭垂直升空（假設質量不變）。下表列出火箭離地面的高度 $h$ 及地球對它的引力 $F$。%s' % EZ,
    r'A rocket of mass $2.0\times10^{5}$ kg rises vertically (assume its mass is unchanged). The table lists the height $h$ of the rocket above the ground and the gravitational force $F$ of the Earth on it. %s' % EE,
    [P(2, 3, r'計算表中的 $F_1$（$h=100$ km）。', r'Calculate $F_1$ in the table ($h=100$ km).',
       r'$r=6.37\times10^{6}+1.0\times10^{5}=6.47\times10^{6}$ m (1M)；$F_1=%s$ N (1A)' % sci(Fs8[1]),
       r'$r=6.37\times10^{6}+1.0\times10^{5}=6.47\times10^{6}$ m (1M); $F_1=%s$ N (1A)' % sci(Fs8[1]), '1M+1A'),
     P(1, 2, r'$F_1$ 是火箭在地面時所受引力的百分之幾？', r'What percentage of the force on the ground is $F_1$?',
       r'$\dfrac{%s}{%s}\times100\%%=%s$%% (1A)' % (sci(Fs8[1]), sci(Fs8[0]), sf(Fs8[1] / Fs8[0] * 100, 2)),
       r'$\dfrac{%s}{%s}\times100\%%=%s$%% (1A)' % (sci(Fs8[1]), sci(Fs8[0]), sf(Fs8[1] / Fs8[0] * 100, 2)), '1A'),
     P(2, 2, r'解釋為何火箭在首 100 km 內所受引力只稍為減少，但到了 $1.0\times10^{4}$ km 高空時引力大幅減少。', r'Explain why the force on the rocket decreases only slightly in the first 100 km, but decreases greatly at a height of $1.0\times10^{4}$ km.',
       r'$F\propto\dfrac{1}{r^2}$，$r$ 由地心量起 (1)；100 km 與地球半徑（6370 km）相比很小，$r$ 只增加約 1.6%；在 $1.0\times10^{4}$ km 高空，$r$ 增至約 2.6 倍，$F$ 減至約 $\dfrac{1}{6.6}$ (1)。',
       r'$F\propto\dfrac{1}{r^2}$ with $r$ measured from the centre of the Earth (1); 100 km is small compared with the radius of the Earth (6370 km), so $r$ increases by only about 1.6%; at $1.0\times10^{4}$ km, $r$ becomes about 2.6 times, so $F$ falls to about $\dfrac{1}{6.6}$ (1).', '1+1')],
    **tab([('$h$ / km', ['0', '100', '$1.0\\times10^{4}$']), ('$F$ / N', ['$%s$' % sci(Fs8[0]), '$F_1$', '$%s$' % sci(Fs8[3])])],
          [('$h$ / km', ['0', '100', '$1.0\\times10^{4}$']), ('$F$ / N', ['$%s$' % sci(Fs8[0]), '$F_1$', '$%s$' % sci(Fs8[3])])], cw=2.2, hw=2.0)))
assert abs((RE + 1e7) ** 2 / RE ** 2 - 6.6) < 0.1

# SQ9 易：行星 X（類天王星）
k9m, k9r, ma9 = 14.5, 4.0, 80.0
W9e = ma9 * 9.81
W9x = W9e * k9m / k9r ** 2
Q.append(sq(1,
    r'行星 X 的質量是地球的 14.5 倍，半徑是地球的 4.0 倍。一名質量為 80 kg 的太空人在地球表面所受的重量為 785 N。',
    r'Planet X has 14.5 times the mass of the Earth and 4.0 times its radius. An astronaut of mass 80 kg has a weight of 785 N on the surface of the Earth.',
    [P(2, 3, r'求太空人在 X 表面所受的重量。', r'Find the weight of the astronaut on the surface of X.',
       r'$W\propto\dfrac{M}{R^2}$ (1M)；$W_X=785\times\dfrac{14.5}{4.0^2}=%s$ N (1A)' % sf(785 * k9m / k9r ** 2),
       r'$W\propto\dfrac{M}{R^2}$ (1M); $W_X=785\times\dfrac{14.5}{4.0^2}=%s$ N (1A)' % sf(785 * k9m / k9r ** 2), '1M+1A'),
     P(1, 1, r'太空人在 X 表面的質量是多少？', r'What is the mass of the astronaut on the surface of X?',
       r'80 kg（質量不隨位置改變）(1A)', r'80 kg (mass does not change with location) (1A)', '1A'),
     P(1, 2, r'X 的質量比地球大很多，但太空人在 X 表面的重量比在地球上還小。試加以解釋。', r'X is much more massive than the Earth, yet the weight of the astronaut on X is smaller than on the Earth. Explain why.',
       r'X 的半徑是地球的 4 倍，$r^2$ 是 16 倍，大於質量的倍數 14.5，所以 $\dfrac{M}{R^2}$ 較小 (1)。',
       r'The radius of X is 4 times that of the Earth, so $r^2$ is 16 times, which exceeds the mass factor 14.5; hence $\dfrac{M}{R^2}$ is smaller (1).', '1')]))

# SQ10 難：三顆小行星（等邊三角形）
m10s, a10 = 2.0e12, 5.0e3
F10s = G * m10s ** 2 / a10 ** 2
R10s = math.sqrt(3) * F10s
Q.append(sq(3,
    r'三顆質量同為 $2.0\times10^{12}$ kg 的小行星 X、Y 和 Z 在太空中位於一個邊長為 5.0 km 的等邊三角形的頂點，如圖所示。把它們視為質點，並只考慮三者之間的引力。%s' % GZ,
    r'Three asteroids X, Y and Z, each of mass $2.0\times10^{12}$ kg, are located in space at the vertices of an equilateral triangle of side 5.0 km, as shown. Treat them as point masses and consider only the gravitational forces between them. %s' % GE,
    [P(2, 3, r'計算 X 對 Z 的引力。', r'Calculate the gravitational force of X on Z.',
       r'$F=\dfrac{(6.67\times10^{-11})(2.0\times10^{12})^2}{(5.0\times10^{3})^2}$ (1M) $=%s$ N (1A)' % sci(F10s),
       r'$F=\dfrac{(6.67\times10^{-11})(2.0\times10^{12})^2}{(5.0\times10^{3})^2}$ (1M) $=%s$ N (1A)' % sci(F10s), '1M+1A'),
     P(3, 4, r'求 Z 所受的合引力的大小，並描述其方向。', r'Find the magnitude of the resultant gravitational force on Z and describe its direction.',
       r'兩力大小相等，夾角 $60^\circ$ (1M)；合力 $=2F\cos30^\circ=%s$ N (1A)；方向由 Z 指向 XY 的中點 (1)' % sci(R10s),
       r'The two forces are equal with $60^\circ$ between them (1M); resultant $=2F\cos30^\circ=%s$ N (1A); directed from Z towards the mid-point of XY (1)' % sci(R10s), '1M+1A+1'),
     P(1, 2, r'若三者之間的距離都加倍，Z 所受的合引力變為多少？', r'If all the distances between them are doubled, what does the resultant force on Z become?',
       r'$F\propto\dfrac{1}{r^2}$，合力變為 $\dfrac{1}{4}$，即 $%s$ N (1A)' % sci(R10s / 4),
       r'$F\propto\dfrac{1}{r^2}$, so the resultant becomes $\dfrac{1}{4}$, i.e. $%s$ N (1A)' % sci(R10s / 4), '1A')],
    fig_zh=tri('zh', side='5.0 km'), fig_en=tri('en', side='5.0 km')))

# SQ11 中：彗星
mcm, rP11, rQ11 = 2.2e14, 1.2e11, 4.8e12
FP11 = G * Ms * mcm / rP11 ** 2
def fig11(L):
    t = {'zh': ('太陽', '彗星的軌道'), 'en': ('Sun', 'orbit of comet')}[L]
    b = PIC + r'\draw (0,0) ellipse (3.2 and 1.5);'
    c = math.sqrt(3.2 ** 2 - 1.5 ** 2)
    b += r'\draw[fill=gray!35] (%.3f,0) circle (0.22); \node[left,inner sep=3pt] at (%.3f,0) {%s};' % (c, c - 0.22, t[0])
    b += r'\fill (3.2,0) circle (2pt) node[right,inner sep=3pt] {P}; \fill (-3.2,0) circle (2pt) node[left,inner sep=3pt] {Q};'
    b += r'\draw[-{Stealth[length=2.4mm]}] (0.3,1.5) -- (-0.3,1.5);'
    b += r'\node[above,inner sep=3pt] at (0,1.5) {%s};' % t[1]
    b += r'\node[font=\footnotesize] at (0,-2.0) {%s};' % NTS[L]
    return b + END
Q.append(sq(2,
    r'一顆質量為 $2.2\times10^{14}$ kg 的彗星沿橢圓軌道繞太陽運行，如圖所示。P 和 Q 分別是軌道上最接近和最遠離太陽的點，與太陽中心的距離分別為 $1.2\times10^{11}$ m 和 $4.8\times10^{12}$ m。太陽質量為 $1.99\times10^{30}$ kg。%s' % GZ,
    r'A comet of mass $2.2\times10^{14}$ kg moves round the Sun in an elliptical orbit, as shown. P and Q are the points of the orbit closest to and farthest from the Sun, at distances $1.2\times10^{11}$ m and $4.8\times10^{12}$ m from the centre of the Sun respectively. The mass of the Sun is $1.99\times10^{30}$ kg. %s' % GE,
    [P(2, 3, r'計算彗星在 P 時太陽對它的引力。', r'Calculate the gravitational force of the Sun on the comet at P.',
       r'$F_P=\dfrac{(6.67\times10^{-11})(1.99\times10^{30})(2.2\times10^{14})}{(1.2\times10^{11})^2}$ (1M) $=%s$ N (1A)' % sci(FP11),
       r'$F_P=\dfrac{(6.67\times10^{-11})(1.99\times10^{30})(2.2\times10^{14})}{(1.2\times10^{11})^2}$ (1M) $=%s$ N (1A)' % sci(FP11), '1M+1A'),
     P(2, 2, r'不用再代入 $G$，求彗星在 Q 時所受的引力。', r'Without substituting $G$ again, find the gravitational force on the comet at Q.',
       r'$\dfrac{F_Q}{F_P}=\left(\dfrac{1.2\times10^{11}}{4.8\times10^{12}}\right)^2=\dfrac{1}{1600}$ (1M)；$F_Q=%s$ N (1A)' % sci(FP11 / 1600),
       r'$\dfrac{F_Q}{F_P}=\left(\dfrac{1.2\times10^{11}}{4.8\times10^{12}}\right)^2=\dfrac{1}{1600}$ (1M); $F_Q=%s$ N (1A)' % sci(FP11 / 1600), '1M+1A'),
     P(1, 2, r'彗星在 Q 時，太陽對它的引力指向甚麼方向？', r'When the comet is at Q, in which direction does the gravitational force of the Sun on it act?',
       r'沿 Q 與太陽中心的連線，指向太陽中心 (1)', r'Along the line from Q to the centre of the Sun, towards the centre of the Sun (1)', '1')],
    fig_zh=fig11('zh'), fig_en=fig11('en')))
assert abs((rQ11 / rP11) ** 2 - 1600) < 1e-6

# SQ12 易：G 的單位
Q.append(sq(1,
    r'牛頓萬有引力定律可寫成 $F=\dfrac{Gm_1m_2}{r^2}$。',
    r"Newton’s law of gravitation can be written as $F=\dfrac{Gm_1m_2}{r^2}$.",
    [P(1, 2, r'以 $F$、$r$、$m_1$ 和 $m_2$ 表示 $G$。', r'Express $G$ in terms of $F$, $r$, $m_1$ and $m_2$.',
       r'$G=\dfrac{Fr^2}{m_1m_2}$ (1A)', r'$G=\dfrac{Fr^2}{m_1m_2}$ (1A)', '1A'),
     P(1, 2, r'由此推導 $G$ 的單位。', r'Hence derive the unit of $G$.',
       r'N m$^2$ kg$^{-2}$ (1A)', r'N m$^2$ kg$^{-2}$ (1A)', '1A'),
     P(2, 2, r'以基本單位 kg、m 和 s 表示 $G$ 的單位。', r'Express the unit of $G$ in terms of the base units kg, m and s.',
       r'N $=$ kg m s$^{-2}$ (1)；單位 $=\dfrac{\text{kg m s}^{-2}\cdot\text{m}^2}{\text{kg}^2}=$ kg$^{-1}$ m$^3$ s$^{-2}$ (1A)',
       r'N $=$ kg m s$^{-2}$ (1); unit $=\dfrac{\text{kg m s}^{-2}\cdot\text{m}^2}{\text{kg}^2}=$ kg$^{-1}$ m$^3$ s$^{-2}$ (1A)', '1+1A')]))

# SQ13 中：量度 G 的實驗數據
m13a, m13b = 0.73, 158.0
rs13 = [0.20, 0.25, 0.40]
Fs13 = [1.93e-7, 1.22e-7, 4.81e-8]
prods = [f * r ** 2 for f, r in zip(Fs13, rs13)]
Gs = [p / (m13a * m13b) for p in prods]
Q.append(sq(2,
    r'一名學生利用精密儀器量度一個 0.73 kg 小鉛球與一個 158 kg 大鉛球之間的引力 $F$，並改變兩球心的距離 $r$。結果如下表所示。',
    r'Using a sensitive apparatus, a student measures the gravitational force $F$ between a small lead sphere of 0.73 kg and a large lead sphere of 158 kg, for different distances $r$ between their centres. The results are shown in the table.',
    [P(2, 3, r'計算每組數據的 $Fr^2$，並說明結果是否支持 $F\propto\dfrac{1}{r^2}$。', r'Calculate $Fr^2$ for each set of data and state whether the results support $F\propto\dfrac{1}{r^2}$.',
       r'$Fr^2=%s$、$%s$、$%s$ N m$^2$ (1A)；三個值大致相同，支持 $F\propto\dfrac{1}{r^2}$ (1)' % tuple(sci(p) for p in prods),
       r'$Fr^2=%s$, $%s$, $%s$ N m$^2$ (1A); the three values are about the same, so the results support $F\propto\dfrac{1}{r^2}$ (1)' % tuple(sci(p) for p in prods), '1A+1'),
     P(2, 3, r'利用 $r=0.20$ m 的數據求 $G$。', r'Use the data for $r=0.20$ m to find $G$.',
       r'$G=\dfrac{Fr^2}{m_1m_2}=\dfrac{(1.93\times10^{-7})(0.20)^2}{(0.73)(158)}$ (1M) $=%s$ N m$^2$ kg$^{-2}$ (1A)' % sci(Gs[0]),
       r'$G=\dfrac{Fr^2}{m_1m_2}=\dfrac{(1.93\times10^{-7})(0.20)^2}{(0.73)(158)}$ (1M) $=%s$ N m$^2$ kg$^{-2}$ (1A)' % sci(Gs[0]), '1M+1A'),
     P(1, 2, r'為甚麼實驗要用質量很大的鉛球，而且要用很靈敏的儀器？', r'Why does the experiment use massive lead spheres and a very sensitive apparatus?',
       r'$G$ 很小，普通物體之間的引力極微弱（約 $10^{-7}$ N），要用大質量和靈敏儀器才能量度 (1)。',
       r'$G$ is very small, so the force between ordinary objects is extremely weak (about $10^{-7}$ N); large masses and a sensitive apparatus are needed to measure it (1).', '1')],
    **tab([('$r$ / m', ['0.20', '0.25', '0.40']), ('$F$ / $10^{-7}$ N', ['1.93', '1.22', '0.481'])],
          [('$r$ / m', ['0.20', '0.25', '0.40']), ('$F$ / $10^{-7}$ N', ['1.93', '1.22', '0.481'])])))
assert max(prods) / min(prods) < 1.02

# SQ14 中：衞星升至較高軌道
m14, r14a, r14b = 600.0, 7.0e6, 2.1e7
F14a = G * ME * m14 / r14a ** 2
def fig14(L):
    t = {'zh': ('地球', '軌道 1', '軌道 2'), 'en': ('Earth', 'orbit 1', 'orbit 2')}[L]
    b = PIC + r'\draw[fill=gray!15] (0,0) circle (0.9); \fill (0,0) circle (1.3pt); \node at (0,0.4) {%s};' % t[0]
    b += r'\draw[dashed] (0,0) circle (1.3) (0,0) circle (2.6);'
    b += r'\fill (45:1.3) circle (2pt); \fill (25:2.6) circle (2pt);'
    b += r'\node[above left,inner sep=1pt] at (120:1.3) {%s}; \node[above left,inner sep=1pt] at (130:2.6) {%s};' % (t[1], t[2])
    b += r'\draw[-{Stealth[length=1.8mm]}] (0,0) -- (-150:1.3) node[pos=0.6,above left,inner sep=1pt] {$r_1$};'
    b += r'\draw[-{Stealth[length=1.8mm]}] (0,0) -- (-30:2.6) node[pos=0.7,below left,inner sep=1pt] {$r_2$};'
    b += r'\node[font=\footnotesize] at (0,-3.1) {%s};' % NTS[L]
    return b + END
Q.append(sq(2,
    r'一顆質量為 600 kg 的衞星原本在半徑 $r_1=7.0\times10^{6}$ m 的軌道 1 上繞地球運行，其後轉移到半徑 $r_2=2.1\times10^{7}$ m 的軌道 2，如圖所示。%s' % EZ,
    r'A satellite of mass 600 kg orbits the Earth in orbit 1 of radius $r_1=7.0\times10^{6}$ m. It is later transferred to orbit 2 of radius $r_2=2.1\times10^{7}$ m, as shown. %s' % EE,
    [P(2, 3, r'計算衞星在軌道 1 時地球對它的引力。', r'Calculate the gravitational force of the Earth on the satellite in orbit 1.',
       r'$F_1=\dfrac{(6.67\times10^{-11})(5.97\times10^{24})(600)}{(7.0\times10^{6})^2}$ (1M) $=%s$ N (1A)' % sf(F14a),
       r'$F_1=\dfrac{(6.67\times10^{-11})(5.97\times10^{24})(600)}{(7.0\times10^{6})^2}$ (1M) $=%s$ N (1A)' % sf(F14a), '1M+1A'),
     P(1, 2, r'利用比例求衞星在軌道 2 時所受的引力。', r'Use proportion to find the gravitational force on the satellite in orbit 2.',
       r'$r_2=3r_1$，$F_2=\dfrac{F_1}{9}=%s$ N (1A)' % sf(F14a / 9), r'$r_2=3r_1$, so $F_2=\dfrac{F_1}{9}=%s$ N (1A)' % sf(F14a / 9), '1A'),
     P(2, 3, r'一名學生說：「衞星離地面的高度增至 3 倍，所以引力減至 $\dfrac{1}{9}$。」他的理由是否正確？試以計算支持你的答案。', r'A student says, “The height of the satellite above the ground has increased to 3 times, so the force has decreased to $\dfrac{1}{9}$.” Is his reasoning correct? Support your answer with a calculation.',
       r'不正確 (1)；高度由 $7.0\times10^{6}-6.37\times10^{6}=6.3\times10^{5}$ m 增至 $2.1\times10^{7}-6.37\times10^{6}=1.46\times10^{7}$ m，約 23 倍；引力減至 $\dfrac{1}{9}$ 是因為與地心的距離 $r$ 增至 3 倍 (1)。',
       r'No (1); the height increases from $7.0\times10^{6}-6.37\times10^{6}=6.3\times10^{5}$ m to $2.1\times10^{7}-6.37\times10^{6}=1.46\times10^{7}$ m, about 23 times; the force falls to $\dfrac{1}{9}$ because the distance from the centre $r$ is tripled (1).', '1+1')],
    fig_zh=fig14('zh'), fig_en=fig14('en')))
assert abs((r14b - RE) / (r14a - RE) - 23.2) < 0.1

# SQ15 易：水星上的機械人
Mme, Rme, m15 = 3.30e23, 2.44e6, 150.0
F15 = G * Mme * m15 / Rme ** 2
Q.append(sq(1,
    r'一部質量為 150 kg 的機械人登陸水星。水星可視為質量 $3.30\times10^{23}$ kg、半徑 $2.44\times10^{6}$ m 的均勻球體。%s' % GZ,
    r'A robot of mass 150 kg lands on Mercury. Mercury can be treated as a uniform sphere of mass $3.30\times10^{23}$ kg and radius $2.44\times10^{6}$ m. %s' % GE,
    [P(2, 3, r'計算水星對機械人的引力。', r'Calculate the gravitational force of Mercury on the robot.',
       r'$F=\dfrac{(6.67\times10^{-11})(3.30\times10^{23})(150)}{(2.44\times10^{6})^2}$ (1M) $=%s$ N (1A)' % sf(F15),
       r'$F=\dfrac{(6.67\times10^{-11})(3.30\times10^{23})(150)}{(2.44\times10^{6})^2}$ (1M) $=%s$ N (1A)' % sf(F15), '1M+1A'),
     P(1, 2, r'機械人在地球表面的重量為 1470 N。它在水星表面的重量是在地球表面的多少倍？', r'The weight of the robot on the surface of the Earth is 1470 N. How many times is its weight on Mercury compared with that on the Earth?',
       r'$\dfrac{%s}{1470}=%s$ (1A)' % (sf(F15), sf(F15 / 1470, 2)), r'$\dfrac{%s}{1470}=%s$ (1A)' % (sf(F15), sf(F15 / 1470, 2)), '1A'),
     P(1, 2, r'機械人在水星上離地 1 m 處的一隻機械臂所受的引力，可以用甚麼值作 $r$？', r'For a robotic arm 1 m above the ground on Mercury, what value of $r$ can be used to calculate the gravitational force on it?',
       r'$r\approx2.44\times10^{6}$ m（1 m 與水星半徑相比可忽略）(1)', r'$r\approx2.44\times10^{6}$ m (1 m is negligible compared with the radius of Mercury) (1)', '1')]))

# SQ16 中：地球與月球的相互引力
def fig16s(L):
    t = {'zh': ('地球', '月球'), 'en': ('Earth', 'Moon')}[L]
    b = PIC + r'\draw[dashed,gray] (0,0) -- (6.5,0);' + ball(0, 0, 0.9) + ball(6.5, 0, 0.3)
    b += r'\node[above,inner sep=3pt,align=center] at (0,0.9) {%s\\$5.97\times10^{24}$ kg};' % t[0]
    b += r'\node[above,inner sep=3pt,align=center] at (6.5,0.3) {%s\\$7.35\times10^{22}$ kg};' % t[1]
    b += dimh(0, 6.5, -1.3, r'$3.84\times10^{8}$ m')
    b += r'\node[font=\footnotesize] at (3.25,-2.05) {%s};' % NTS[L]
    return b + END
F16 = G * ME * Mmoon / dEM ** 2
Q.append(sq(2,
    r'圖中顯示地球和月球的質量及兩者中心的距離。%s' % GZ,
    r'The figure shows the masses of the Earth and the Moon and the distance between their centres. %s' % GE,
    [P(2, 3, r'計算地球對月球的引力。', r'Calculate the gravitational force of the Earth on the Moon.',
       r'$F=\dfrac{(6.67\times10^{-11})(5.97\times10^{24})(7.35\times10^{22})}{(3.84\times10^{8})^2}$ (1M) $=%s$ N (1A)' % sci(F16),
       r'$F=\dfrac{(6.67\times10^{-11})(5.97\times10^{24})(7.35\times10^{22})}{(3.84\times10^{8})^2}$ (1M) $=%s$ N (1A)' % sci(F16), '1M+1A'),
     P(1, 2, r'寫出月球對地球的引力的大小和方向。', r'State the magnitude and direction of the gravitational force of the Moon on the Earth.',
       r'$%s$ N，指向月球（牛頓第三定律）(1A)' % sci(F16), r'$%s$ N, towards the Moon (Newton’s third law) (1A)' % sci(F16), '1A'),
     P(2, 3, r'計算月球和地球各自因這對力而產生的加速度。', r'Calculate the acceleration of each of the Moon and the Earth produced by these forces.',
       r'$a_M=\dfrac{F}{m_M}=%s$ m s$^{-2}$ (1A)；$a_E=\dfrac{F}{M_E}=%s$ m s$^{-2}$ (1A)' % (sci(F16 / Mmoon), sci(F16 / ME)),
       r'$a_M=\dfrac{F}{m_M}=%s$ m s$^{-2}$ (1A); $a_E=\dfrac{F}{M_E}=%s$ m s$^{-2}$ (1A)' % (sci(F16 / Mmoon), sci(F16 / ME)), '1A+1A')],
    fig_zh=fig16s('zh'), fig_en=fig16s('en')))

# SQ17 中：探測器落向行星
FA17 = 375.0
def fig17(L):
    t = {'zh': ('行星', '探測器'), 'en': ('planet', 'probe')}[L]
    b = PIC + r'\draw[fill=gray!15] (0,0) circle (0.8); \fill (0,0) circle (1.3pt); \node[above,inner sep=3pt] at (0,0.8) {%s};' % t[0]
    b += r'\draw[dashed] (0,0) -- (3.4,0);'
    b += r'\fill (3.2,0) circle (2pt) node[above,inner sep=3pt] {A}; \fill (1.6,0) circle (2pt) node[above,inner sep=3pt] {B};'
    b += r'\draw[-{Stealth[length=2.2mm]}] (3.55,0.65) -- (2.65,0.65); \node[right,inner sep=3pt] at (3.55,0.65) {%s};' % t[1]
    b += r'\draw[gray] (0,-0.8) -- (0,-1.9) (1.6,-0.1) -- (1.6,-1.25) (3.2,-0.1) -- (3.2,-1.9);'
    b += dimh(0, 1.6, -1.1, '$2R$', 'below', tick=False) + dimh(0, 3.2, -1.75, '$4R$', 'below', tick=False)
    b += r'\node[font=\footnotesize] at (1.6,-2.6) {%s};' % NTS[L]
    return b + END
Q.append(sq(2,
    r'一部探測器關掉引擎後，沿直線落向一個沒有大氣層的行星，行星的半徑為 $R$。探測器先後經過 A 點和 B 點，兩點與行星中心的距離分別為 $4R$ 和 $2R$，如圖所示。行星在 A 點對探測器的引力為 375 N。不計其他天體的影響。',
    r'With its engine switched off, a probe falls in a straight line towards a planet of radius $R$ that has no atmosphere. It passes points A and B, at distances $4R$ and $2R$ from the centre of the planet, as shown. The gravitational force of the planet on the probe at A is 375 N. Ignore the effects of other bodies.',
    [P(1, 2, r'求探測器在 B 點所受的引力。', r'Find the gravitational force on the probe at B.',
       r'$F_B=375\times\left(\dfrac{4R}{2R}\right)^2=1500$ N (1A)', r'$F_B=375\times\left(\dfrac{4R}{2R}\right)^2=1500$ N (1A)', '1A'),
     P(2, 2, r'求探測器剛到達行星表面時所受的引力。', r'Find the gravitational force on the probe just as it reaches the surface of the planet.',
       r'$r=R$ (1)；$F=375\times4^2=6000$ N (1A)', r'$r=R$ (1); $F=375\times4^2=6000$ N (1A)', '1+1A'),
     P(2, 3, r'描述探測器由 A 落至行星表面期間的速率及加速度的變化，並加以解釋。', r'Describe how the speed and the acceleration of the probe change as it falls from A to the surface of the planet, and explain.',
       r'速率一直增加 (1)；加速度也一直增大，因為 $r$ 減小令引力（即淨力）增大，$a=\dfrac{F}{m}$ (1)。',
       r'The speed keeps increasing (1); the acceleration also keeps increasing, because the force (the net force) increases as $r$ decreases, and $a=\dfrac{F}{m}$ (1).', '1+1')],
    fig_zh=fig17('zh'), fig_en=fig17('en')))

# SQ18 中：不同比例的高度
h18a = RE
h18b = (math.sqrt(2) - 1) * RE
Q.append(sq(2,
    r'一個物體在地面所受的地球引力為 $F_0$。地球半徑 $R=6.37\times10^{6}$ m。',
    r'An object experiences a gravitational force $F_0$ from the Earth on the ground. The radius of the Earth is $R=6.37\times10^{6}$ m.',
    [P(2, 2, r'物體在離地面多高時所受的引力為 $\dfrac{F_0}{4}$？', r'At what height above the ground is the force on the object $\dfrac{F_0}{4}$?',
       r'$r=2R$ (1M)；$h=R=6.37\times10^{6}$ m (1A)', r'$r=2R$ (1M); $h=R=6.37\times10^{6}$ m (1A)', '1M+1A'),
     P(2, 3, r'物體在離地面多高時所受的引力為 $\dfrac{F_0}{2}$？', r'At what height above the ground is the force on the object $\dfrac{F_0}{2}$?',
       r'$r=\sqrt{2}R$ (1M)；$h=(\sqrt{2}-1)R=%s$ m (1A)' % sci(h18b), r'$r=\sqrt{2}R$ (1M); $h=(\sqrt{2}-1)R=%s$ m (1A)' % sci(h18b), '1M+1A'),
     P(1, 2, r'有人說：「物體升得足夠高，地球對它的引力就會變為零。」評論這個說法。', r'Someone says, “If an object rises high enough, the gravitational force of the Earth on it becomes zero.” Comment on this claim.',
       r'$F\propto\dfrac{1}{r^2}$，$r$ 增大時 $F$ 只會不斷減小、趨近零，但對任何有限的 $r$ 都不會等於零 (1)。',
       r'$F\propto\dfrac{1}{r^2}$: as $r$ increases, $F$ keeps decreasing towards zero but never becomes zero for any finite $r$ (1).', '1')]))

# SQ19 難：由密度求質量再求引力
rho, R19 = 7.9e3, 0.10
m19 = rho * 4 / 3 * math.pi * R19 ** 3
F19s = G * m19 ** 2 / (2 * R19) ** 2
Q.append(sq(3,
    r'兩個相同的實心鐵球互相接觸。每個球的半徑為 0.10 m，鐵的密度為 $7.9\times10^{3}$ kg m$^{-3}$。（球的體積 $=\dfrac{4}{3}\pi r^3$）%s' % GZ,
    r'Two identical solid iron spheres are in contact. Each sphere has a radius of 0.10 m and the density of iron is $7.9\times10^{3}$ kg m$^{-3}$. (Volume of a sphere $=\dfrac{4}{3}\pi r^3$) %s' % GE,
    [P(1, 2, r'計算每個球的質量。', r'Calculate the mass of each sphere.',
       r'$m=7.9\times10^{3}\times\dfrac{4}{3}\pi(0.10)^3=%s$ kg (1A)' % sf(m19), r'$m=7.9\times10^{3}\times\dfrac{4}{3}\pi(0.10)^3=%s$ kg (1A)' % sf(m19), '1A'),
     P(2, 3, r'計算兩球之間的引力。', r'Calculate the gravitational force between the spheres.',
       r'$r=0.20$ m (1M)；$F=\dfrac{(6.67\times10^{-11})(%s)^2}{0.20^2}=%s$ N (1A)' % (sf(m19), sci(F19s)),
       r'$r=0.20$ m (1M); $F=\dfrac{(6.67\times10^{-11})(%s)^2}{0.20^2}=%s$ N (1A)' % (sf(m19), sci(F19s)), '1M+1A'),
     P(2, 3, r'若改用兩個半徑為 0.30 m 的實心鐵球，同樣互相接觸，引力變為原來的多少倍？試加以解釋。', r'If two solid iron spheres of radius 0.30 m are used instead, also in contact, how many times does the force become? Explain.',
       r'每個質量變為 $3^3=27$ 倍，球心距離變為 3 倍 (1)；$F\propto\dfrac{m^2}{r^2}=\dfrac{27^2}{3^2}=81$ 倍 (1A)',
       r'Each mass becomes $3^3=27$ times and the centre separation becomes 3 times (1); $F\propto\dfrac{m^2}{r^2}=\dfrac{27^2}{3^2}=81$ times (1A)', '1+1A')]))

# SQ20 中：兩球之間淨力為零的位置
def fig20(L):
    b = PIC + r'\draw[dashed,gray] (0,0) -- (6,0);' + ball(0, 0, 0.25) + ball(6, 0, 0.5)
    b += r'\node[left,inner sep=3pt] at (-0.25,0) {X}; \node[below,inner sep=3pt] at (0,-0.25) {1.0 kg};'
    b += r'\node[right,inner sep=3pt] at (6.5,0) {Y}; \node[below,inner sep=3pt] at (6,-0.5) {9.0 kg};'
    b += r'\fill (1.5,0) circle (2pt); \node[below,inner sep=3pt] at (1.5,-0.05) {Z};'
    b += r'\draw[gray] (0,0.3) -- (0,1.2) (1.5,0.1) -- (1.5,1.2);' + dimh(0, 1.5, 1.05, '$x$', 'above', tick=False)
    b += r'\draw[gray] (0,-0.9) -- (0,-1.7) (6,-1.0) -- (6,-1.7);' + dimh(0, 6, -1.55, '0.80 m', 'below', tick=False)
    b += r'\node[font=\footnotesize] at (3,-2.35) {%s};' % NTS[L]
    return b + END
x20 = 0.80 / 4
Q.append(sq(2,
    r'在太空實驗室中，兩個小球 X（1.0 kg）和 Y（9.0 kg）的球心相距 0.80 m，如圖所示。把第三個小球 Z 放在兩者中心連線上、與 X 相距 $x$ 的位置，Z 所受的淨引力為零。只考慮三球之間的引力。',
    r'In a space laboratory, two small balls X (1.0 kg) and Y (9.0 kg) have their centres 0.80 m apart, as shown. A third small ball Z is placed on the line joining their centres at a distance $x$ from X, and the net gravitational force on Z is zero. Consider only the gravitational forces between the balls.',
    [P(2, 3, r'寫出一條關於 $x$ 的方程，並求 $x$。', r'Write an equation in $x$ and find $x$.',
       r'$\dfrac{G(1.0)m}{x^2}=\dfrac{G(9.0)m}{(0.80-x)^2}$ (1M)；$0.80-x=3x$，$x=%s$ m (1A)' % sf(x20, 2),
       r'$\dfrac{G(1.0)m}{x^2}=\dfrac{G(9.0)m}{(0.80-x)^2}$ (1M); $0.80-x=3x$, $x=%s$ m (1A)' % sf(x20, 2), '1M+1A'),
     P(1, 2, r'若 Z 的質量加倍，$x$ 會否改變？試加以解釋。', r'If the mass of Z is doubled, would $x$ change? Explain.',
       r'不會；Z 的質量 $m$ 在方程兩邊同時出現，可以消去 (1)。', r'No; the mass $m$ of Z appears on both sides of the equation and cancels (1).', '1'),
     P(2, 2, r'一名學生認為 Z 應放在 X 和 Y 的中點，因為那裏與兩球等距。指出他的錯誤。', r'A student thinks Z should be placed at the mid-point of X and Y because it is equidistant from both. Point out his mistake.',
       r'在中點時 Y 的引力是 X 的 9 倍，淨力指向 Y (1)；要兩力相等，Z 須較接近質量較小的 X (1)。',
       r'At the mid-point the pull of Y is 9 times that of X, so the net force is towards Y (1); for equal forces Z must be closer to the smaller mass X (1).', '1+1')],
    fig_zh=fig20('zh'), fig_en=fig20('en')))

# SQ21 難：由數據求行星質量
m21, M21 = 400.0, 3.0e24
r21 = [8.0e6, 1.0e7, 1.6e7, 2.0e7]
F21 = [G * M21 * m21 / r ** 2 for r in r21]
F21s = [sf(f) for f in F21]
inv = [1 / r ** 2 / 1e-14 for r in r21]
x1, y1, x2, y2 = inv[0], float(F21s[0]), inv[3], float(F21s[3])
sl21 = (y1 - y2) / ((x1 - x2) * 1e-14)
M21c = sl21 / (G * m21)
Q.append(sq(3,
    r'一部質量為 400 kg 的探測器在行星 X 附近不同位置量度 X 對它的引力 $F$，並記錄它與 X 中心的距離 $r$，結果如下表所示。%s' % GZ,
    r'A probe of mass 400 kg measures the gravitational force $F$ of planet X on it at different positions near X, together with its distance $r$ from the centre of X. The results are shown in the table. %s' % GE,
    [P(2, 3, r'計算表中每個 $r$ 的 $\dfrac{1}{r^2}$（以 $10^{-14}$ m$^{-2}$ 為單位）。', r'Calculate $\dfrac{1}{r^2}$ for each $r$ in the table (in units of $10^{-14}$ m$^{-2}$).',
       r'%s、%s、%s、%s（每兩個正確得 1A）' % tuple(sf(v) for v in inv), r'%s, %s, %s, %s (1A for every two correct)' % tuple(sf(v) for v in inv), '1A+1A'),
     P(1, 2, r'若以 $F$ 對 $\dfrac{1}{r^2}$ 作圖，怎樣的線圖可以證明 $F\propto\dfrac{1}{r^2}$？', r'If $F$ is plotted against $\dfrac{1}{r^2}$, what graph would show that $F\propto\dfrac{1}{r^2}$?',
       r'一條穿過原點的直線 (1)', r'A straight line through the origin (1)', '1'),
     P(2, 3, r'利用表中第一組和最後一組數據，求該線圖的斜率。', r'Using the first and the last sets of data in the table, find the slope of this graph.',
       r'斜率 $=\dfrac{%s-%s}{(%s-%s)\times10^{-14}}$ (1M) $=%s$ N m$^2$ (1A)' % (F21s[0], F21s[3], sf(inv[0]), sf(inv[3]), sci(sl21, 2)),
       r'Slope $=\dfrac{%s-%s}{(%s-%s)\times10^{-14}}$ (1M) $=%s$ N m$^2$ (1A)' % (F21s[0], F21s[3], sf(inv[0]), sf(inv[3]), sci(sl21, 2)), '1M+1A'),
     P(2, 3, r'由此求 X 的質量。', r'Hence find the mass of X.',
       r'斜率 $=GMm$ (1M)；$M=\dfrac{%s}{(6.67\times10^{-11})(400)}=%s$ kg (1A)' % (sci(sl21, 2), sci(M21c)),
       r'Slope $=GMm$ (1M); $M=\dfrac{%s}{(6.67\times10^{-11})(400)}=%s$ kg (1A)' % (sci(sl21, 2), sci(M21c)), '1M+1A')],
    **tab([('$r$ / $10^{6}$ m', ['8.0', '10.0', '16.0', '20.0']), ('$F$ / N', F21s)],
          [('$r$ / $10^{6}$ m', ['8.0', '10.0', '16.0', '20.0']), ('$F$ / N', F21s)])))

# SQ22 易：木星與木衞二
MJ, ME2, d22 = 1.90e27, 4.80e22, 6.71e8
F22 = G * MJ * ME2 / d22 ** 2
FEM = 1.98e20
Q.append(sq(1,
    r'木衞二是木星的一顆衞星。木星和木衞二的質量分別為 $1.90\times10^{27}$ kg 和 $4.80\times10^{22}$ kg，兩者中心相距 $6.71\times10^{8}$ m。%s' % GZ,
    r'Europa is a moon of Jupiter. The masses of Jupiter and Europa are $1.90\times10^{27}$ kg and $4.80\times10^{22}$ kg respectively, and their centres are $6.71\times10^{8}$ m apart. %s' % GE,
    [P(2, 3, r'計算木星對木衞二的引力。', r'Calculate the gravitational force of Jupiter on Europa.',
       r'$F=\dfrac{(6.67\times10^{-11})(1.90\times10^{27})(4.80\times10^{22})}{(6.71\times10^{8})^2}$ (1M) $=%s$ N (1A)' % sci(F22),
       r'$F=\dfrac{(6.67\times10^{-11})(1.90\times10^{27})(4.80\times10^{22})}{(6.71\times10^{8})^2}$ (1M) $=%s$ N (1A)' % sci(F22), '1M+1A'),
     P(1, 2, r'地球對月球的引力約為 $1.98\times10^{20}$ N。木星對木衞二的引力約是它的多少倍？', r'The gravitational force of the Earth on the Moon is about $1.98\times10^{20}$ N. About how many times is the force of Jupiter on Europa compared with this?',
       r'$\dfrac{%s}{1.98\times10^{20}}=%s$ (1A)' % (sci(F22), sf(F22 / FEM, 2)), r'$\dfrac{%s}{1.98\times10^{20}}=%s$ (1A)' % (sci(F22), sf(F22 / FEM, 2)), '1A'),
     P(1, 2, r'若木衞二與木星的距離是現在的 2 倍，木星對它的引力是多少？', r'If Europa were twice as far from Jupiter as it is now, what would the force of Jupiter on it be?',
       r'$\dfrac{F}{4}=%s$ N (1A)' % sci(F22 / 4), r'$\dfrac{F}{4}=%s$ N (1A)' % sci(F22 / 4), '1A')]))

# SQ23 中：月球以外的太空船
mc23, dS = 2.0e4, 4.5e8
FE23 = G * ME * mc23 / dS ** 2
FM23 = G * Mmoon * mc23 / (dS - dEM) ** 2
def fig23(L):
    t = {'zh': ('地球', '月球', '太空船 S'), 'en': ('Earth', 'Moon', 'spacecraft S')}[L]
    b = PIC + r'\draw[dashed,gray] (0,0) -- (7.0,0);' + ball(0, 0, 0.8) + ball(5.6, 0, 0.3)
    b += r'\node[above,inner sep=3pt] at (0,0.8) {%s}; \node[above,inner sep=3pt] at (5.6,0.3) {%s};' % (t[0], t[1])
    b += r'\fill (7.0,0) circle (2.2pt); \node[right,inner sep=4pt] at (7.0,0) {%s};' % t[2]
    b += r'\draw[gray] (5.6,-0.3) -- (5.6,-1.3) (7.0,0) -- (7.0,-2.0);'
    b += dimh(0, 5.6, -1.2, r'$3.84\times10^{8}$ m', tick=False) + dimh(0, 7.0, -1.9, r'$4.50\times10^{8}$ m', tick=False)
    b += r'\node[font=\footnotesize] at (3.5,-2.65) {%s};' % NTS[L]
    return b + END
Q.append(sq(2,
    r'一部質量為 $2.0\times10^{4}$ kg 的太空船 S 位於地心與月心連線的延長線上、月球的外側，與地心相距 $4.50\times10^{8}$ m，如圖所示。地心與月心相距 $3.84\times10^{8}$ m，月球質量為 $7.35\times10^{22}$ kg。只考慮地球和月球的引力。%s' % EZ,
    r'A spacecraft S of mass $2.0\times10^{4}$ kg is on the extension of the line joining the centres of the Earth and the Moon, beyond the Moon, at $4.50\times10^{8}$ m from the centre of the Earth, as shown. The centres of the Earth and the Moon are $3.84\times10^{8}$ m apart and the mass of the Moon is $7.35\times10^{22}$ kg. Consider only the gravitational forces of the Earth and the Moon. %s' % EE,
    [P(2, 3, r'計算地球對 S 的引力。', r'Calculate the gravitational force of the Earth on S.',
       r'$F_E=\dfrac{(6.67\times10^{-11})(5.97\times10^{24})(2.0\times10^{4})}{(4.50\times10^{8})^2}$ (1M) $=%s$ N (1A)' % sf(FE23),
       r'$F_E=\dfrac{(6.67\times10^{-11})(5.97\times10^{24})(2.0\times10^{4})}{(4.50\times10^{8})^2}$ (1M) $=%s$ N (1A)' % sf(FE23), '1M+1A'),
     P(2, 3, r'計算月球對 S 的引力。', r'Calculate the gravitational force of the Moon on S.',
       r'$r=4.50\times10^{8}-3.84\times10^{8}=6.6\times10^{7}$ m (1M)；$F_M=%s$ N (1A)' % sf(FM23),
       r'$r=4.50\times10^{8}-3.84\times10^{8}=6.6\times10^{7}$ m (1M); $F_M=%s$ N (1A)' % sf(FM23), '1M+1A'),
     P(2, 2, r'求 S 所受的淨引力的大小和方向。', r'Find the magnitude and direction of the net gravitational force on S.',
       r'兩力都指向地球（同方向）(1)；淨力 $=%s+%s=%s$ N，指向地球 (1A)' % (sf(FE23), sf(FM23), sf(FE23 + FM23)),
       r'Both forces point towards the Earth (same direction) (1); net force $=%s+%s=%s$ N towards the Earth (1A)' % (sf(FE23), sf(FM23), sf(FE23 + FM23)), '1+1A')],
    fig_zh=fig23('zh'), fig_en=fig23('en')))

# SQ24 易：兩個 1 kg 砝碼
F24 = G * 1.0 * 1.0 / 0.10 ** 2
Q.append(sq(1,
    r'兩個 1.0 kg 的砝碼放在桌上，兩者的質心相距 0.10 m。%s' % GZ,
    r'Two 1.0 kg masses are placed on a bench with their centres of mass 0.10 m apart. %s' % GE,
    [P(2, 3, r'計算兩個砝碼之間的引力。', r'Calculate the gravitational force between the two masses.',
       r'$F=\dfrac{(6.67\times10^{-11})(1.0)(1.0)}{0.10^2}$ (1M) $=%s$ N (1A)' % sci(F24),
       r'$F=\dfrac{(6.67\times10^{-11})(1.0)(1.0)}{0.10^2}$ (1M) $=%s$ N (1A)' % sci(F24), '1M+1A'),
     P(1, 2, r'每個砝碼的重量為 9.81 N。這個引力是砝碼重量的多少倍？', r'The weight of each mass is 9.81 N. How many times is this force compared with the weight of a mass?',
       r'$\dfrac{%s}{9.81}=%s$ (1A)' % (sci(F24), sci(F24 / 9.81)), r'$\dfrac{%s}{9.81}=%s$ (1A)' % (sci(F24), sci(F24 / 9.81)), '1A'),
     P(1, 2, r'解釋為何不能用實驗室的彈簧秤（最小刻度 0.01 N）量度這個引力。', r'Explain why this force cannot be measured with a laboratory spring balance (smallest division 0.01 N).',
       r'這個力約為 $10^{-9}$ N，比彈簧秤的最小刻度小約 $10^{7}$ 倍，彈簧秤根本無法顯示 (1)。',
       r'The force is about $10^{-9}$ N, about $10^{7}$ times smaller than the smallest division, so the balance cannot show it at all (1).', '1')]))

# SQ25 難：密度與半徑
W25 = 700 * 0.70 * 1.5
Q.append(sq(3,
    r'一個行星可視為半徑 $R$、平均密度 $\rho$ 的均勻球體。（球的體積 $=\dfrac{4}{3}\pi R^3$）',
    r'A planet can be treated as a uniform sphere of radius $R$ and average density $\rho$. (Volume of a sphere $=\dfrac{4}{3}\pi R^3$)',
    [P(2, 3, r'證明質量為 $m$ 的物體在行星表面所受的重量 $W=\dfrac{4}{3}\pi G\rho Rm$。', r'Show that the weight of an object of mass $m$ on the surface of the planet is $W=\dfrac{4}{3}\pi G\rho Rm$.',
       r'$M=\rho\times\dfrac{4}{3}\pi R^3$ (1)；$W=\dfrac{GMm}{R^2}=\dfrac{G\rho\frac{4}{3}\pi R^3m}{R^2}=\dfrac{4}{3}\pi G\rho Rm$ (1)',
       r'$M=\rho\times\dfrac{4}{3}\pi R^3$ (1); $W=\dfrac{GMm}{R^2}=\dfrac{G\rho\frac{4}{3}\pi R^3m}{R^2}=\dfrac{4}{3}\pi G\rho Rm$ (1)', '1+1'),
     P(2, 3, r'行星 Y 的平均密度是地球的 0.70 倍，半徑是地球的 1.5 倍。一名太空人在地球表面的重量為 700 N。求他在 Y 表面的重量。', r'Planet Y has 0.70 times the average density of the Earth and 1.5 times its radius. An astronaut has a weight of 700 N on the surface of the Earth. Find his weight on the surface of Y.',
       r'$W\propto\rho R$ (1M)；$W_Y=700\times0.70\times1.5=%s$ N (1A)' % sf(W25), r'$W\propto\rho R$ (1M); $W_Y=700\times0.70\times1.5=%s$ N (1A)' % sf(W25), '1M+1A'),
     P(1, 2, r'有人說：「半徑較大的行星，表面上的重量一定較大。」根據 (a) 的結果評論這個說法。', r'Someone says, “A planet with a larger radius must give a larger weight on its surface.” Comment on this claim using the result of (a).',
       r'不一定：$W\propto\rho R$，若行星密度較小，半徑較大時重量也可能較小 (1)。', r'Not necessarily: $W\propto\rho R$, so if the density is smaller, a larger planet can give a smaller weight (1).', '1')]))

# SQ26 難：正方形四個質量
k26s = math.sqrt(2) + 0.5
def fig26(L):
    a = 2.6
    pts = [(0, 0, 'B', (-0.42, -0.3)), (a, 0, 'C', (0.42, -0.3)), (a, a, 'D', (0.42, 0.3)), (0, a, 'A', (-0.42, 0.3))]
    b = PIC + r'\draw (0,0) rectangle (%.2f,%.2f); \draw[dashed,gray] (0,%.2f) -- (%.2f,0);' % (a, a, a, a)
    for x, y, l, p in pts:
        b += ball(x, y, 0.2) + r'\node at (%.2f,%.2f) {%s};' % (x + p[0], y + p[1], l)
    b += r'\node[below,inner sep=4pt] at (%.2f,0) {$a$}; \node[right,inner sep=4pt] at (%.2f,%.2f) {$a$};' % (a / 2, a, a / 2)
    return b + END
Q.append(sq(3,
    r'四個質量同為 $m$ 的小球 A、B、C 和 D 放在太空中，位於一個邊長為 $a$ 的正方形的四個頂點，如圖所示。只考慮四球之間的引力。',
    r'Four small balls A, B, C and D, each of mass $m$, are placed in space at the corners of a square of side $a$, as shown. Consider only the gravitational forces between the balls.',
    [P(2, 3, r'以 $G$、$m$ 和 $a$ 表示 B 對 A 的引力及 C 對 A 的引力的大小。', r'Express the magnitudes of the force of B on A and the force of C on A in terms of $G$, $m$ and $a$.',
       r'$F_{BA}=\dfrac{Gm^2}{a^2}$ (1A)；AC $=\sqrt{2}a$，$F_{CA}=\dfrac{Gm^2}{2a^2}$ (1A)', r'$F_{BA}=\dfrac{Gm^2}{a^2}$ (1A); AC $=\sqrt{2}a$, so $F_{CA}=\dfrac{Gm^2}{2a^2}$ (1A)', '1A+1A'),
     P(3, 4, r'求 A 所受的合引力的大小（以 $G$、$m$ 和 $a$ 表示），並描述其方向。', r'Find the magnitude of the resultant gravitational force on A in terms of $G$, $m$ and $a$, and describe its direction.',
       r'B 和 D 的引力互相垂直，合力 $=\sqrt{2}\dfrac{Gm^2}{a^2}$，沿 AC (1M)；加上 C 的引力：$\left(\sqrt{2}+\dfrac{1}{2}\right)\dfrac{Gm^2}{a^2}=%s\dfrac{Gm^2}{a^2}$ (1A)；方向由 A 指向正方形中心（沿 AC）(1)' % sf(k26s),
       r'The pulls of B and D are perpendicular, giving $\sqrt{2}\dfrac{Gm^2}{a^2}$ along AC (1M); adding the pull of C: $\left(\sqrt{2}+\dfrac{1}{2}\right)\dfrac{Gm^2}{a^2}=%s\dfrac{Gm^2}{a^2}$ (1A); directed from A towards the centre of the square (along AC) (1)' % sf(k26s), '1M+1A+1')],
    fig_zh=fig26('zh'), fig_en=fig26('en')))

# SQ27 難：由兩個引力值求行星半徑
m27, F27a, F27b, h27 = 300.0, 1350.0, 600.0, 1.5e6
k27 = math.sqrt(F27a / F27b)
R27 = h27 / (k27 - 1)
M27 = F27a * R27 ** 2 / (G * m27)
Q.append(sq(3,
    r'一部質量為 300 kg 的探測器在某行星表面所受的引力為 1350 N。探測器升到離行星表面 $1.5\times10^{6}$ m 的高度時，所受的引力為 600 N，如圖所示。行星的半徑 $R$ 未知。%s' % GZ,
    r'A probe of mass 300 kg experiences a gravitational force of 1350 N on the surface of a planet. When it rises to a height of $1.5\times10^{6}$ m above the surface, the force is 600 N, as shown. The radius $R$ of the planet is unknown. %s' % GE,
    [P(2, 3, r'證明探測器在該高度時與行星中心的距離是 $1.5R$。', r'Show that at that height the distance of the probe from the centre of the planet is $1.5R$.',
       r'$\dfrac{1350}{600}=\left(\dfrac{r}{R}\right)^2$ (1)；$\dfrac{r}{R}=\sqrt{2.25}=1.5$ (1)', r'$\dfrac{1350}{600}=\left(\dfrac{r}{R}\right)^2$ (1); $\dfrac{r}{R}=\sqrt{2.25}=1.5$ (1)', '1+1'),
     P(1, 2, r'由此求 $R$。', r'Hence find $R$.',
       r'$1.5R-R=1.5\times10^{6}$，$R=%s$ m (1A)' % sci(R27, 2), r'$1.5R-R=1.5\times10^{6}$, so $R=%s$ m (1A)' % sci(R27, 2), '1A'),
     P(2, 3, r'求行星的質量。', r'Find the mass of the planet.',
       r'$M=\dfrac{FR^2}{Gm}=\dfrac{(1350)(3.0\times10^{6})^2}{(6.67\times10^{-11})(300)}$ (1M) $=%s$ kg (1A)' % sci(M27),
       r'$M=\dfrac{FR^2}{Gm}=\dfrac{(1350)(3.0\times10^{6})^2}{(6.67\times10^{-11})(300)}$ (1M) $=%s$ kg (1A)' % sci(M27), '1M+1A')],
    **figs(planet, {'zh': '行星', 'en': 'planet'}, {'zh': '探測器', 'en': 'probe'}, hlab=r'$1.5\times10^{6}$ m', Rlab='$R$', kind='probe')))
assert abs(R27 - 3.0e6) < 1

# SQ28 中：兩個行星的比例
Q.append(sq(2,
    r'行星 A 的質量為 $M$，半徑為 $R$；行星 B 的質量為 $3M$，半徑為 $2R$。一部登陸器在 A 表面所受的重量為 1200 N。',
    r'Planet A has mass $M$ and radius $R$; planet B has mass $3M$ and radius $2R$. A lander has a weight of 1200 N on the surface of A.',
    [P(2, 3, r'求登陸器在 B 表面所受的重量。', r'Find the weight of the lander on the surface of B.',
       r'$\dfrac{W_B}{W_A}=\dfrac{3}{2^2}=\dfrac{3}{4}$ (1M)；$W_B=900$ N (1A)', r'$\dfrac{W_B}{W_A}=\dfrac{3}{2^2}=\dfrac{3}{4}$ (1M); $W_B=900$ N (1A)', '1M+1A'),
     P(2, 3, r'登陸器升到離 B 表面高度 $R$ 處。求 B 對它的引力。', r'The lander rises to a height $R$ above the surface of B. Find the gravitational force of B on it.',
       r'$r=2R+R=3R$ (1M)；$F=900\times\left(\dfrac{2R}{3R}\right)^2=400$ N (1A)', r'$r=2R+R=3R$ (1M); $F=900\times\left(\dfrac{2R}{3R}\right)^2=400$ N (1A)', '1M+1A'),
     P(1, 2, r'一名學生在上一部分用了 $r=R$。指出他的錯誤。', r'In the previous part, a student used $r=R$. Point out his mistake.',
       r'$r$ 要由 B 的中心量起，應是 B 的半徑加高度，即 $3R$，而不是高度 $R$ (1)。', r'$r$ must be measured from the centre of B, i.e. the radius of B plus the height, $3R$, not the height $R$ (1).', '1')]))

# SQ29 易：兩顆衞星
def fig29(L):
    t = {'zh': '地球', 'en': 'Earth'}[L]
    b = PIC + r'\draw[fill=gray!15] (0,0) circle (0.8); \fill (0,0) circle (1.3pt); \node[below,inner sep=3pt] at (0,-0.8) {%s};' % t
    b += r'\fill (0,1.6) circle (2.2pt) node[left,inner sep=4pt] {P}; \fill (3.2,0) circle (2.2pt) node[above,inner sep=4pt] {Q};'
    b += r'\draw[dashed] (0,0) -- (0,1.6) (0,0) -- (3.2,0);'
    b += dimv(0.35, 0.8, 1.6, '$R$')
    b += dimh(0.8, 3.2, -0.45, '$3R$', tick=False)
    b += r'\node[font=\footnotesize] at (1.4,-1.75) {%s};' % NTS[L]
    return b + END
Q.append(sq(1,
    r'兩顆質量相同的衞星 P 和 Q 分別在離地面高度 $R$ 和 $3R$ 處繞地球運行，$R$ 為地球半徑，如圖所示。',
    r'Two satellites P and Q of the same mass orbit the Earth at heights $R$ and $3R$ above the ground respectively, where $R$ is the radius of the Earth, as shown.',
    [P(1, 2, r'以 $R$ 表示 P 和 Q 與地心的距離。', r'Express the distances of P and Q from the centre of the Earth in terms of $R$.',
       r'$r_P=2R$，$r_Q=4R$ (1A)', r'$r_P=2R$, $r_Q=4R$ (1A)', '1A'),
     P(2, 2, r'求地球對 P 和 Q 的引力之比 $F_P:F_Q$。', r'Find the ratio $F_P:F_Q$ of the gravitational forces of the Earth on P and Q.',
       r'$\dfrac{F_P}{F_Q}=\left(\dfrac{4R}{2R}\right)^2$ (1M) $=4$，即 $4:1$ (1A)', r'$\dfrac{F_P}{F_Q}=\left(\dfrac{4R}{2R}\right)^2$ (1M) $=4$, i.e. $4:1$ (1A)', '1M+1A'),
     P(1, 2, r'一名學生得到的答案是 $9:1$。他犯了甚麼錯誤？', r'A student obtained $9:1$. What mistake did he make?',
       r'他用了離地面高度 $R$ 和 $3R$ 作為 $r$，沒有加上地球半徑 (1)。', r'He used the heights $R$ and $3R$ as $r$ without adding the radius of the Earth (1).', '1')],
    fig_zh=fig29('zh'), fig_en=fig29('en')))

# SQ30 難：小行星掠過地球
ma30, hs30 = 4.0e10, 3.1e7
r30 = RE + hs30
F30 = G * ME * ma30 / r30 ** 2
Q.append(sq(3,
    r'一顆質量為 $4.0\times10^{10}$ kg 的小行星掠過地球，最接近時離地面 $3.1\times10^{7}$ m。%s' % EZ,
    r'An asteroid of mass $4.0\times10^{10}$ kg passes the Earth. At its closest approach it is $3.1\times10^{7}$ m above the ground. %s' % EE,
    [P(1, 2, r'最接近時，小行星與地心相距多遠？', r'At closest approach, how far is the asteroid from the centre of the Earth?',
       r'$r=6.37\times10^{6}+3.1\times10^{7}=%s$ m (1A)' % sci(r30), r'$r=6.37\times10^{6}+3.1\times10^{7}=%s$ m (1A)' % sci(r30), '1A'),
     P(2, 3, r'計算這時地球對小行星的引力。', r'Calculate the gravitational force of the Earth on the asteroid at this moment.',
       r'$F=\dfrac{(6.67\times10^{-11})(5.97\times10^{24})(4.0\times10^{10})}{(%s)^2}$ (1M) $=%s$ N (1A)' % (sci(r30), sci(F30)),
       r'$F=\dfrac{(6.67\times10^{-11})(5.97\times10^{24})(4.0\times10^{10})}{(%s)^2}$ (1M) $=%s$ N (1A)' % (sci(r30), sci(F30)), '1M+1A'),
     P(2, 3, r'求這時小行星和地球各自的加速度，並解釋為何只有小行星的路徑明顯改變。', r'Find the accelerations of the asteroid and of the Earth at this moment, and explain why only the path of the asteroid is noticeably changed.',
       r'$a_\text{小}=\dfrac{F}{m}=%s$ m s$^{-2}$；$a_E=\dfrac{F}{M_E}=%s$ m s$^{-2}$ (1A)；兩者受力相等，但地球質量大得多，加速度小得可以忽略 (1)' % (sci(F30 / ma30), sci(F30 / ME)),
       r'$a_\text{asteroid}=\dfrac{F}{m}=%s$ m s$^{-2}$; $a_E=\dfrac{F}{M_E}=%s$ m s$^{-2}$ (1A); the forces are equal, but the Earth is far more massive, so its acceleration is negligible (1)' % (sci(F30 / ma30), sci(F30 / ME)), '1A+1')]))

# =====================================================================
# S（短計算）
# =====================================================================
def ss(diff, marks, zh, en, az, ae, lines=4, **kw):
    Q.append(s(diff, marks, lines, zh, en, az, ae, **kw))

# S1 易
h = 7.80e5
ss(1, 2, r'一顆氣象衞星在離地面 780 km 的高度繞地球運行。計算時衞星與地心的距離 $r$ 是多少？%s' % RZ,
   r'A weather satellite orbits the Earth at a height of 780 km above the ground. What is the distance $r$ of the satellite from the centre of the Earth to be used in calculations? %s' % RE_,
   r'$r=R+h$ (1M) $=6.37\times10^{6}+7.80\times10^{5}=%s$ m (1A)' % sci(RE + h),
   r'$r=R+h$ (1M) $=6.37\times10^{6}+7.80\times10^{5}=%s$ m (1A)' % sci(RE + h))

# S2 易
Fs2 = G * 8.0 * 8.0 / 0.25 ** 2
ss(1, 2, r'兩個質量同為 8.0 kg 的均勻金屬球，球心相距 0.25 m。計算兩球之間的引力。%s' % GZ,
   r'Two uniform metal balls, each of mass 8.0 kg, have their centres 0.25 m apart. Calculate the gravitational force between them. %s' % GE,
   r'$F=\dfrac{(6.67\times10^{-11})(8.0)(8.0)}{0.25^2}$ (1M) $=%s$ N (1A)' % sci(Fs2),
   r'$F=\dfrac{(6.67\times10^{-11})(8.0)(8.0)}{0.25^2}$ (1M) $=%s$ N (1A)' % sci(Fs2))

# S3 中
m3, h3 = 1500.0, 2.02e7
r3 = RE + h3
F3 = G * ME * m3 / r3 ** 2
ss(2, 3, r'一顆質量為 1500 kg 的導航衞星在離地面 $2.02\times10^{7}$ m 的高度繞地球運行。計算地球對衞星的引力。%s' % EZ,
   r'A navigation satellite of mass 1500 kg orbits the Earth at a height of $2.02\times10^{7}$ m above the ground. Calculate the gravitational force of the Earth on the satellite. %s' % EE,
   r'$r=6.37\times10^{6}+2.02\times10^{7}=%s$ m (1M)；$F=\dfrac{(6.67\times10^{-11})(5.97\times10^{24})(1500)}{(%s)^2}$ (1M) $=%s$ N (1A)' % (sci(r3), sci(r3), sf(F3)),
   r'$r=6.37\times10^{6}+2.02\times10^{7}=%s$ m (1M); $F=\dfrac{(6.67\times10^{-11})(5.97\times10^{24})(1500)}{(%s)^2}$ (1M) $=%s$ N (1A)' % (sci(r3), sci(r3), sf(F3)))

# S4 中：求距離
r4 = math.sqrt(G * 1000.0 ** 2 / 1.0e-6)
ss(2, 2, r'兩個質量同為 1000 kg 的物體之間的引力為 $1.0\times10^{-6}$ N。把它們視為質點，求兩者之間的距離。%s' % GZ,
   r'The gravitational force between two bodies, each of mass 1000 kg, is $1.0\times10^{-6}$ N. Treating them as point masses, find the distance between them. %s' % GE,
   r'$r=\sqrt{\dfrac{Gm_1m_2}{F}}=\sqrt{\dfrac{(6.67\times10^{-11})(1000)^2}{1.0\times10^{-6}}}$ (1M) $=%s$ m (1A)' % sf(r4),
   r'$r=\sqrt{\dfrac{Gm_1m_2}{F}}=\sqrt{\dfrac{(6.67\times10^{-11})(1000)^2}{1.0\times10^{-6}}}$ (1M) $=%s$ m (1A)' % sf(r4))

# S5 易：比例
ss(1, 2, r'一部探測器在與某行星中心相距 $r$ 處所受的引力為 360 N。它在與行星中心相距 $1.5r$ 處所受的引力是多少？',
   r'A probe experiences a gravitational force of 360 N at a distance $r$ from the centre of a planet. What is the force on it at a distance $1.5r$ from the centre?',
   r'$F\propto\dfrac{1}{r^2}$ (1M)；$F=\dfrac{360}{1.5^2}=160$ N (1A)', r'$F\propto\dfrac{1}{r^2}$ (1M); $F=\dfrac{360}{1.5^2}=160$ N (1A)')

# S6 中：多項改變
ss(2, 2, r'兩個物體之間的引力為 $F$。若其中一個物體的質量變為原來的 2 倍，另一個變為原來的 3 倍，而兩者之間的距離也加倍，引力變為多少？以 $F$ 表示答案。',
   r'The gravitational force between two bodies is $F$. If the mass of one body becomes 2 times the original, the mass of the other becomes 3 times the original, and the distance between them is doubled, what does the force become? Give your answer in terms of $F$.',
   r'$F^{\prime}=F\times\dfrac{2\times3}{2^2}$ (1M) $=1.5F$ (1A)', r'$F^{\prime}=F\times\dfrac{2\times3}{2^2}$ (1M) $=1.5F$ (1A)')

# S7 中
ss(2, 2, r'在離地面多高處，地球對一個物體的引力只是它在地面時的 $\dfrac{1}{25}$？%s' % RZ,
   r'At what height above the ground is the gravitational force of the Earth on an object only $\dfrac{1}{25}$ of that on the ground? %s' % RE_,
   r'$\left(\dfrac{R}{r}\right)^2=\dfrac{1}{25}$，$r=5R$ (1M)；$h=4R=%s$ m (1A)' % sci(4 * RE),
   r'$\left(\dfrac{R}{r}\right)^2=\dfrac{1}{25}$, so $r=5R$ (1M); $h=4R=%s$ m (1A)' % sci(4 * RE))

# S8 中：求未知質量
M8 = 2.0e-9 * 0.12 ** 2 / (G * 0.50)
ss(2, 2, r'一個 0.50 kg 的小球與另一個小球的球心相距 0.12 m，兩球之間的引力為 $2.0\times10^{-9}$ N。求另一個小球的質量。%s' % GZ,
   r'A small ball of mass 0.50 kg and another small ball have their centres 0.12 m apart. The gravitational force between them is $2.0\times10^{-9}$ N. Find the mass of the other ball. %s' % GE,
   r'$m=\dfrac{Fr^2}{Gm_1}=\dfrac{(2.0\times10^{-9})(0.12)^2}{(6.67\times10^{-11})(0.50)}$ (1M) $=%s$ kg (1A)' % sf(M8),
   r'$m=\dfrac{Fr^2}{Gm_1}=\dfrac{(2.0\times10^{-9})(0.12)^2}{(6.67\times10^{-11})(0.50)}$ (1M) $=%s$ kg (1A)' % sf(M8))

# S9 易：太陽對人
F9 = G * Ms * 60.0 / 1.50e11 ** 2
ss(1, 2, r'太陽的質量為 $1.99\times10^{30}$ kg，與地球相距 $1.50\times10^{11}$ m。計算太陽對地球上一名 60 kg 學生的引力。%s' % GZ,
   r'The Sun has a mass of $1.99\times10^{30}$ kg and is $1.50\times10^{11}$ m from the Earth. Calculate the gravitational force of the Sun on a 60 kg student on the Earth. %s' % GE,
   r'$F=\dfrac{(6.67\times10^{-11})(1.99\times10^{30})(60)}{(1.50\times10^{11})^2}$ (1M) $=%s$ N (1A)' % sf(F9),
   r'$F=\dfrac{(6.67\times10^{-11})(1.99\times10^{30})(60)}{(1.50\times10^{11})^2}$ (1M) $=%s$ N (1A)' % sf(F9))

# S10 中：由重量求火星質量
M10 = 3.72 * 3.39e6 ** 2 / (G * 1.0)
ss(2, 2, r'一個 1.0 kg 的物體在火星表面所受的重量為 3.72 N。火星的半徑為 $3.39\times10^{6}$ m。求火星的質量。%s' % GZ,
   r'An object of mass 1.0 kg has a weight of 3.72 N on the surface of Mars. The radius of Mars is $3.39\times10^{6}$ m. Find the mass of Mars. %s' % GE,
   r'$M=\dfrac{FR^2}{Gm}=\dfrac{(3.72)(3.39\times10^{6})^2}{(6.67\times10^{-11})(1.0)}$ (1M) $=%s$ kg (1A)' % sci(M10),
   r'$M=\dfrac{FR^2}{Gm}=\dfrac{(3.72)(3.39\times10^{6})^2}{(6.67\times10^{-11})(1.0)}$ (1M) $=%s$ kg (1A)' % sci(M10))

# S11 易：牛頓第三定律
ss(1, 2, r'地球以 491 N 的引力把一名 50 kg 的學生拉向地心。寫出學生對地球的引力的大小和方向。',
   r'The Earth pulls a 50 kg student towards its centre with a gravitational force of 491 N. State the magnitude and direction of the gravitational force of the student on the Earth.',
   r'491 N (1A)；方向指向學生（向上）(1)', r'491 N (1A); directed towards the student (upwards) (1)', lines=3)

# S12 中：地球因人而產生的加速度
a12 = 70 * 9.81 / ME
ss(2, 2, r'一名 70 kg 的跳水員從跳台跳下。他所受的地球引力為 687 N。求他對地球的引力令地球產生的加速度。（地球質量 $=5.97\times10^{24}$ kg）',
   r'A 70 kg diver jumps from a platform. The gravitational force of the Earth on him is 687 N. Find the acceleration of the Earth produced by his gravitational force on the Earth. (Mass of the Earth $=5.97\times10^{24}$ kg)',
   r'他對地球的引力 $=687$ N (1M)；$a=\dfrac{687}{5.97\times10^{24}}=%s$ m s$^{-2}$ (1A)' % sci(687 / ME),
   r'His force on the Earth $=687$ N (1M); $a=\dfrac{687}{5.97\times10^{24}}=%s$ m s$^{-2}$ (1A)' % sci(687 / ME))

# S13 中
ss(2, 2, r'一名太空人在地面的重量為 600 N。當他在離地面高度 $0.25R$ 處時（$R$ 為地球半徑），地球對他的引力是多少？',
   r'An astronaut has a weight of 600 N on the ground. What is the gravitational force of the Earth on him at a height of $0.25R$ above the ground ($R$ is the radius of the Earth)?',
   r'$r=1.25R$ (1M)；$F=600\times\dfrac{1}{1.25^2}=%s$ N (1A)' % sf(600 / 1.25 ** 2),
   r'$r=1.25R$ (1M); $F=600\times\dfrac{1}{1.25^2}=%s$ N (1A)' % sf(600 / 1.25 ** 2))

# S14 中：接觸的小球
F14 = G * 2.0 * 2.0 / 0.10 ** 2
ss(2, 2, r'兩個相同的均勻鋼球互相接觸，每個的質量為 2.0 kg、半徑為 5.0 cm。計算兩球之間的引力。%s' % GZ,
   r'Two identical uniform steel balls are in contact. Each has a mass of 2.0 kg and a radius of 5.0 cm. Calculate the gravitational force between them. %s' % GE,
   r'$r=2\times0.050=0.10$ m (1M)；$F=\dfrac{(6.67\times10^{-11})(2.0)^2}{0.10^2}=%s$ N (1A)' % sci(F14),
   r'$r=2\times0.050=0.10$ m (1M); $F=\dfrac{(6.67\times10^{-11})(2.0)^2}{0.10^2}=%s$ N (1A)' % sci(F14))

# S15 難：75%
h15 = (1 / math.sqrt(0.75) - 1) * RE
ss(3, 3, r'在離地面多高處，地球對一個物體的引力是它在地面時的 75%%？%s' % RZ,
   r'At what height above the ground is the gravitational force of the Earth on an object 75%% of that on the ground? %s' % RE_,
   r'$\left(\dfrac{R}{r}\right)^2=0.75$ (1M)；$r=\dfrac{R}{\sqrt{0.75}}=%s$ m (1M)；$h=r-R=%s$ m (1A)' % (sci(RE / math.sqrt(0.75)), sci(h15)),
   r'$\left(\dfrac{R}{r}\right)^2=0.75$ (1M); $r=\dfrac{R}{\sqrt{0.75}}=%s$ m (1M); $h=r-R=%s$ m (1A)' % (sci(RE / math.sqrt(0.75)), sci(h15)))

# S16 中
ss(2, 2, r'行星 Z 的質量是地球的 6 倍，半徑是地球的 2 倍。一個物體在地球表面的重量為 490 N。求它在 Z 表面的重量。',
   r'Planet Z has 6 times the mass of the Earth and twice its radius. An object has a weight of 490 N on the surface of the Earth. Find its weight on the surface of Z.',
   r'$W\propto\dfrac{M}{R^2}$ (1M)；$W_Z=490\times\dfrac{6}{2^2}=735$ N (1A)', r'$W\propto\dfrac{M}{R^2}$ (1M); $W_Z=490\times\dfrac{6}{2^2}=735$ N (1A)')

# S17 難：距離減少 10%
p17 = (1 / 0.9 ** 2 - 1) * 100
ss(3, 2, r'一顆彗星與太陽中心的距離減少了 10%。太陽對彗星的引力增加了百分之幾？',
   r'The distance of a comet from the centre of the Sun decreases by 10%. By what percentage does the gravitational force of the Sun on the comet increase?',
   r'$\dfrac{F^{\prime}}{F}=\dfrac{1}{0.90^2}=%s$ (1M)；增加約 %s%% (1A)' % (sf(1 / 0.81), sf(p17)),
   r'$\dfrac{F^{\prime}}{F}=\dfrac{1}{0.90^2}=%s$ (1M); an increase of about %s%% (1A)' % (sf(1 / 0.81), sf(p17)))

# S18 難：由斜率求質量
M18 = 4.8e16 / (G * 2000)
ss(3, 3, r'一顆質量為 2000 kg 的衞星在不同高度量度某行星對它的引力 $F$。以 $F$ 對 $\dfrac{1}{r^2}$ 作圖（$r$ 為衞星與行星中心的距離），得到一條穿過原點的直線，斜率為 $4.8\times10^{16}$ N m$^2$。求行星的質量。%s' % GZ,
   r'A satellite of mass 2000 kg measures the gravitational force $F$ of a planet on it at different heights. A graph of $F$ against $\dfrac{1}{r^2}$ ($r$ is the distance from the centre of the planet) is a straight line through the origin with slope $4.8\times10^{16}$ N m$^2$. Find the mass of the planet. %s' % GE,
   r'$F=GMm\cdot\dfrac{1}{r^2}$，斜率 $=GMm$ (1M)；$M=\dfrac{4.8\times10^{16}}{(6.67\times10^{-11})(2000)}$ (1M) $=%s$ kg (1A)' % sci(M18),
   r'$F=GMm\cdot\dfrac{1}{r^2}$, so slope $=GMm$ (1M); $M=\dfrac{4.8\times10^{16}}{(6.67\times10^{-11})(2000)}$ (1M) $=%s$ kg (1A)' % sci(M18))

# S19 難：淨力為零
ss(3, 3, r'兩個小球 X 和 Y 的質量分別為 $m$ 和 $16m$，球心相距 1.0 m。在兩者中心連線上、X 與 Y 之間某點，第三個小球所受的淨引力為零。求該點與 X 的距離。（只考慮三球之間的引力）',
   r'Two small balls X and Y have masses $m$ and $16m$ respectively, with their centres 1.0 m apart. At a point on the line joining their centres, between X and Y, the net gravitational force on a third ball is zero. Find the distance of this point from X. (Consider only the forces between the balls.)',
   r'$\dfrac{Gm\,m_3}{x^2}=\dfrac{G(16m)m_3}{(1.0-x)^2}$ (1M)；$1.0-x=4x$ (1M)；$x=0.20$ m (1A)',
   r'$\dfrac{Gm\,m_3}{x^2}=\dfrac{G(16m)m_3}{(1.0-x)^2}$ (1M); $1.0-x=4x$ (1M); $x=0.20$ m (1A)')

# S20 中：直徑與表面距離
F20 = G * 30.0 * 2.0 / 0.35 ** 2
ss(2, 3, r'一個直徑 0.30 m、質量 30 kg 的均勻球與一個直徑 0.10 m、質量 2.0 kg 的均勻球放在一起，兩球表面最接近處相距 0.15 m。計算兩球之間的引力。%s' % GZ,
   r'A uniform sphere of diameter 0.30 m and mass 30 kg is placed near a uniform sphere of diameter 0.10 m and mass 2.0 kg. The closest distance between their surfaces is 0.15 m. Calculate the gravitational force between them. %s' % GE,
   r'$r=0.15+0.15+0.050=0.35$ m (1M)；$F=\dfrac{(6.67\times10^{-11})(30)(2.0)}{0.35^2}$ (1M) $=%s$ N (1A)' % sci(F20),
   r'$r=0.15+0.15+0.050=0.35$ m (1M); $F=\dfrac{(6.67\times10^{-11})(30)(2.0)}{0.35^2}$ (1M) $=%s$ N (1A)' % sci(F20))


# =====================================================================
def _selfcheck():
    from collections import Counter
    assert len(Q) == 100, len(Q)
    cnt = Counter((q['topic'], q['kind']) for q in Q)
    assert cnt == Counter({('law', 'MC'): 50, ('law', 'SQ'): 30, ('law', 'S'): 20}), cnt
    for opts, correct, letter in CHECK:
        assert len(opts) == 4 and len(set(opts)) == 4, opts
        assert opts['ABCD'.index(letter)] == correct
    for i, q in enumerate(Q):
        assert q['diff'] in (1, 2, 3)
        if q['kind'] == 'SQ':
            assert 2 <= len(q['parts']) <= 4, i
            assert 2 <= sum(p['marks'] for p in q['parts']) <= 8, i
        elif q['kind'] == 'S':
            assert 2 <= q['marks'] <= 3, i
        txt = repr(q)
        assert '上題' not in txt and "\\'" not in txt, i
    d = Counter(q['diff'] for q in Q)
    a = Counter(q['answer'] for q in Q if q['kind'] == 'MC')
    nf = sum(1 for q in Q if q.get('fig') or q.get('fig_zh'))
    sqf = sum(1 for q in Q if q['kind'] == 'SQ' and (q.get('fig') or q.get('fig_zh')))
    return dict(diff=dict(sorted(d.items())), ans=dict(sorted(a.items())), figs=nf, sq_with_fig=sqf)


if __name__ == '__main__':
    print(_selfcheck())
else:
    _selfcheck()

