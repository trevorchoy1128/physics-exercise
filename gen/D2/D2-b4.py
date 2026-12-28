# D2 新題 批次 D2-b4：電阻率（以電阻率比例及計算為主）
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import math
from decimal import Decimal, ROUND_HALF_UP

TOPICS = {'rho': {'zh': '電阻率', 'en': 'Resistivity'}}
T = 'rho'
pi = math.pi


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
    """科學記數 a\\times10^{b}（不含 $）。"""
    e = math.floor(math.log10(abs(x)))
    m = Decimal(repr(float('%.12g' % (x / 10 ** e)))).quantize(Decimal(1).scaleb(-(n - 1)), rounding=ROUND_HALF_UP)
    if abs(m) >= 10:
        e += 1
        m = Decimal(repr(float('%.12g' % (x / 10 ** e)))).quantize(Decimal(1).scaleb(-(n - 1)), rounding=ROUND_HALF_UP)
    return r'%s\times10^{%d}' % (m, e)


def num(x, n=3):
    """一般數值：太大或太小用科學記數（含 $）。"""
    if x != 0 and (abs(x) >= 1e4 or abs(x) < 1e-2):
        return '$%s$' % sci(x, n)
    return sf(x, n)


def U(x, unit, n=3):
    return num(x, n) + ' ' + unit


def fm(_s, **kw):
    """把 @k@ 換成數值；若 @k@ 位於數學模式內，數值的 $ 會被去掉。"""
    import re as _re
    out, pos = [], 0
    for m_ in _re.finditer(r'@(\w+)@', _s):
        pre = _s[pos:m_.start()]
        out.append(pre)
        v = str(kw[m_.group(1)])
        inmath = (''.join(out).count('$') % 2 == 1)
        if inmath:
            v = v.replace('$', '')
        out.append(v)
        pos = m_.end()
    out.append(_s[pos:])
    r_ = ''.join(out)
    assert '@' not in r_, r_
    return r_


OM = r'$\Omega$'
OMM = r'$\Omega$ m'
M2 = r'm$^2$'
RHO = r'$R=\dfrac{\rho l}{A}$'

# ---------------- MC／SQ／S helper ----------------
CHECK = []
CNT = {L: 0 for L in 'ABCD'}
CANON = ['1', '2', '3', '12', '13', '23', '123']


def _pick():
    return min('ABCD', key=lambda L: (CNT[L], (('ABCD'.index(L) - len(CHECK)) % 4)))


def mc(diff, zh, en, correct, wrong, why_zh, why_en, keys=None, at=None, **kw):
    """keys：四個選項（正確在先）的數值，用來由小至大排列；沒有 keys 時自動選答案位置（或用 at 指定）。"""
    items = [correct] + list(wrong)
    assert len(items) == 4
    if keys:
        assert len(set(keys)) == 4, keys
        order = sorted(range(4), key=lambda i: keys[i])
    else:
        L = at or _pick()
        order = [1, 2, 3]
        order.insert('ABCD'.index(L), 0)
    opts = [items[i] for i in order]
    letter = 'ABCD'[order.index(0)]
    CNT[letter] += 1
    d = {'kind': 'MC', 'diff': diff, 'topic': T, 'zh': zh, 'en': en, 'answer': letter,
         'why_zh': why_zh, 'why_en': why_en}
    if any(isinstance(o, tuple) for o in opts):
        d['opts_zh'] = [o[0] if isinstance(o, tuple) else o for o in opts]
        d['opts_en'] = [o[1] if isinstance(o, tuple) else o for o in opts]
        c = correct
        CHECK.append((d['opts_zh'], c[0] if isinstance(c, tuple) else c, letter))
        CHECK.append((d['opts_en'], c[1] if isinstance(c, tuple) else c, letter))
    else:
        d['opts'] = opts
        CHECK.append((opts, correct, letter))
    d.update(kw)
    return d


def mcn(diff, zh, en, vals, f, why_zh, why_en, **kw):
    """數值選項：vals[0] 為正確值，f(v) 產生選項文字；選項由小至大排列。"""
    return mc(diff, zh, en, f(vals[0]), [f(v) for v in vals[1:]], why_zh, why_en, keys=list(vals), **kw)


STM = {'1': ('只有 (1)', '(1) only'), '2': ('只有 (2)', '(2) only'), '3': ('只有 (3)', '(3) only'),
       '12': ('只有 (1) 和 (2)', '(1) and (2) only'), '13': ('只有 (1) 和 (3)', '(1) and (3) only'),
       '23': ('只有 (2) 和 (3)', '(2) and (3) only'), '123': ('(1)、(2) 和 (3)', '(1), (2) and (3)')}


def mcs(diff, zh, en, ans, wrong, why_zh, why_en, **kw):
    codes = [ans] + list(wrong)
    return mc(diff, zh, en, STM[ans], [STM[c] for c in wrong], why_zh, why_en,
              keys=[CANON.index(c) for c in codes], **kw)


def sq(diff, zh, en, parts, **kw):
    d = {'kind': 'SQ', 'diff': diff, 'topic': T, 'zh': zh, 'en': en, 'parts': parts}
    d.update(kw)
    return d


def P(marks, lines, zh, en, ms_zh, ms_en, mark, **kw):
    d = {'marks': marks, 'lines': lines, 'zh': zh, 'en': en, 'ms_zh': ms_zh, 'ms_en': ms_en, 'mark': mark}
    d.update(kw)
    return d


def S(diff, marks, lines, zh, en, az, ae, **kw):
    d = {'kind': 'S', 'diff': diff, 'topic': T, 'marks': marks, 'lines': lines, 'zh': zh, 'en': en,
         'ans_zh': az, 'ans_en': ae}
    d.update(kw)
    return d


# ---------------- 圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round,>={Stealth[length=2mm]}]'
END = r'\end{tikzpicture}'


def C(body, k=1.3):
    return (r'\begin{circuitikz}[x=%gcm,y=%gcm,font=\small,>={Stealth[length=2.2mm]}]' % (k, k)
            + body + r'\end{circuitikz}')


def dimh(x1, x2, y, lab, pos='below'):
    return (r'\draw[<->] (%.3f,%.3f) -- (%.3f,%.3f) node[midway,%s,inner sep=2pt] {%s};' % (x1, y, x2, y, pos, lab))


def dimv(x, y1, y2, lab, pos='left'):
    return (r'\draw[<->] (%.3f,%.3f) -- (%.3f,%.3f) node[midway,%s,inner sep=2pt] {%s};' % (x, y1, x, y2, pos, lab))


def cyl(x, y, L, r, name=None, ltxt=None, dtxt=None, fill='gray!15', npos='above'):
    """側視圓柱導線：左端面可見。"""
    ex = max(0.28 * r, 0.06)
    b = r'\fill[%s] (%.3f,%.3f) rectangle (%.3f,%.3f);' % (fill, x, y - r, x + L, y + r)
    b += r'\fill[%s] (%.3f,%.3f) arc (90:-90:%.3f and %.3f);' % (fill, x + L, y + r, ex, r)
    b += r'\draw (%.3f,%.3f) -- (%.3f,%.3f) (%.3f,%.3f) -- (%.3f,%.3f);' % (x, y + r, x + L, y + r, x, y - r, x + L, y - r)
    b += r'\draw (%.3f,%.3f) arc (90:-90:%.3f and %.3f);' % (x + L, y + r, ex, r)
    b += r'\draw[fill=gray!40] (%.3f,%.3f) ellipse (%.3f and %.3f);' % (x, y, ex, r)
    if name:
        if npos == 'above':
            b += r'\node[above,inner sep=3pt] at (%.3f,%.3f) {%s};' % (x + L / 2, y + r, name)
        else:
            b += r'\node[left,inner sep=4pt] at (%.3f,%.3f) {%s};' % (x - ex - 0.6, y, name)
    if ltxt:
        b += r'\draw[gray] (%.3f,%.3f) -- ++(0,-0.45) (%.3f,%.3f) -- ++(0,-0.45);' % (x, y - r - 0.05, x + L, y - r - 0.05)
        b += dimh(x, x + L, y - r - 0.35, ltxt)
    if dtxt:
        xx = x + L + ex + 0.25
        b += r'\draw[gray] (%.3f,%.3f) -- (%.3f,%.3f) (%.3f,%.3f) -- (%.3f,%.3f);' % (x + L, y + r, xx + 0.1, y + r, x + L, y - r, xx + 0.1, y - r)
        b += dimv(xx, y - r, y + r, dtxt, 'right')
    return b


def cuboid(a, b_, c, la=None, lb=None, lc=None, fill='gray!15', faces=None):
    """長方體：a 沿 x、b_ 向上、c 為深度（斜向）。"""
    dx, dy = 0.55 * c, 0.4 * c
    t = r'\draw[fill=%s] (0,0) rectangle (%.3f,%.3f);' % (fill, a, b_)
    t += r'\draw[fill=gray!8] (0,%.3f) -- (%.3f,%.3f) -- (%.3f,%.3f) -- (%.3f,%.3f) -- cycle;' % (b_, dx, b_ + dy, a + dx, b_ + dy, a, b_)
    t += r'\draw[fill=gray!30] (%.3f,0) -- (%.3f,%.3f) -- (%.3f,%.3f) -- (%.3f,%.3f) -- cycle;' % (a, a + dx, dy, a + dx, b_ + dy, a, b_)
    if la:
        t += dimh(0, a, -0.3, la)
    if lb:
        t += dimv(-0.3, 0, b_, lb, 'left')
    if lc:
        t += r'\draw[<->] (%.3f,%.3f) -- (%.3f,%.3f) node[midway,below right,inner sep=1pt] {%s};' % (a + 0.15, -0.1, a + dx + 0.15, dy - 0.1, lc)
    return t


def table(rows, hw=2.6, cw=1.3, rh=0.6):
    """rows: [(標題, [值...]), ...]：橫向數據表。"""
    ncol = len(rows[0][1])
    W = hw + ncol * cw
    H = rh * len(rows)
    b = r'\begin{tikzpicture}[font=\small]\draw (0,0) rectangle (%.2f,%.2f);' % (W, -H)
    for r in range(1, len(rows)):
        b += r'\draw (0,%.2f) -- (%.2f,%.2f);' % (-r * rh, W, -r * rh)
    for c in range(ncol):
        x = hw + c * cw
        b += r'\draw (%.2f,0) -- (%.2f,%.2f);' % (x, x, -H)
    for r, (h, vals) in enumerate(rows):
        y = -(r + 0.5) * rh
        b += r'\node at (%.2f,%.2f) {%s};' % (hw / 2, y, h)
        for c, v in enumerate(vals):
            b += r'\node at (%.2f,%.2f) {%s};' % (hw + (c + 0.5) * cw, y, v)
    return b + r'\end{tikzpicture}'


def vtable(head, rows, cws, rh=0.6):
    """直向表：head 為欄標題，rows 為每行數值；cws 為各欄闊度。"""
    W = sum(cws)
    H = rh * (len(rows) + 1)
    b = r'\begin{tikzpicture}[font=\small]\draw (0,0) rectangle (%.2f,%.2f);' % (W, -H)
    for r in range(1, len(rows) + 1):
        b += r'\draw (0,%.2f) -- (%.2f,%.2f);' % (-r * rh, W, -r * rh)
    x = 0
    for c in cws[:-1]:
        x += c
        b += r'\draw (%.2f,0) -- (%.2f,%.2f);' % (x, x, -H)
    for r, row in enumerate([head] + rows):
        y = -(r + 0.5) * rh
        x = 0
        for c, v in zip(cws, row):
            b += r'\node at (%.2f,%.2f) {%s};' % (x + c / 2, y, v)
            x += c
    return b + r'\end{tikzpicture}'


def graph(xmax, ymax, nx, ny, mx, my, u, xlab, ylab, curves=(), xt=None, yt=None, extra='', marks=()):
    """方格線圖：x 軸 nx 大格、每大格 mx 小格；y 軸 ny 大格、每大格 my 小格；每小格 u cm（正方形）。"""
    W, H = nx * mx * u, ny * my * u
    sx, sy = W / xmax, H / ymax
    t = PIC
    for i in range(nx * mx + 1):
        t += r'\draw[gray!25,very thin] (%.3f,0) -- (%.3f,%.3f);' % (i * u, i * u, H)
    for j in range(ny * my + 1):
        t += r'\draw[gray!25,very thin] (0,%.3f) -- (%.3f,%.3f);' % (j * u, W, j * u)
    for i in range(nx + 1):
        t += r'\draw[gray!60,thin] (%.3f,0) -- (%.3f,%.3f);' % (i * mx * u, i * mx * u, H)
    for j in range(ny + 1):
        t += r'\draw[gray!60,thin] (0,%.3f) -- (%.3f,%.3f);' % (j * my * u, W, j * my * u)
    t += r'\draw[->,thick] (0,0) -- (%.3f,0) node[right] {%s};' % (W + 0.35, xlab)
    t += r'\draw[->,thick] (0,0) -- (0,%.3f) node[above] {%s};' % (H + 0.35, ylab)
    if xt is None:
        xt = ['%g' % (xmax * i / nx) for i in range(nx + 1)]
    if yt is None:
        yt = ['%g' % (ymax * j / ny) for j in range(ny + 1)]
    for i, s_ in enumerate(xt):
        if s_ != '' and i > 0:
            t += r'\node[below] at (%.3f,0) {\footnotesize %s};' % (i * mx * u, s_)
    for j, s_ in enumerate(yt):
        if s_ != '' and j > 0:
            t += r'\node[left] at (0,%.3f) {\footnotesize %s};' % (j * my * u, s_)
    t += r'\node[below left] at (0,0) {\footnotesize 0};'
    for c in curves:
        pts, style, lab, lp, anc = (list(c) + [None] * 5)[:5]
        t += r'\draw[%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (style or 'thick', pts[0][0] * sx, pts[0][1] * sy, pts[1][0] * sx, pts[1][1] * sy)
        if lab:
            t += r'\node[%s] at (%.3f,%.3f) {%s};' % (anc or 'right', lp[0] * sx, lp[1] * sy, lab)
    for (mx_, my_) in marks:
        X_, Y_ = mx_ * sx, my_ * sy
        t += r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f) (%.3f,%.3f) -- (%.3f,%.3f);' % (X_ - 0.08, Y_ - 0.08, X_ + 0.08, Y_ + 0.08, X_ - 0.08, Y_ + 0.08, X_ + 0.08, Y_ - 0.08)
    t += extra
    return t + END


def F(fz, fe=None):
    return {'fig_zh': fz, 'fig_en': fe if fe is not None else fz}


def meas_ckt(L, wl='X', wr='Y'):
    """量度電阻線電阻的電路：電池、開關、安培計串聯電阻線，伏特計並聯電阻線。"""
    lab = {'zh': '電阻線', 'en': 'resistance wire'}[L]
    b = r'\draw (0,0) to[battery1] (2.2,0) to[nos] (4.2,0) -- (5.2,0) -- (5.2,2);'
    b += r'\draw (0,0) -- (0,2) to[rmeter,t=A] (1.6,2) -- (1.8,2);'
    b += r'\draw[line width=1.4pt] (1.8,2) -- (5.2,2); \fill (1.8,2) circle (1.8pt); \fill (5.2,2) circle (1.8pt);'
    b += r'\node[below,inner sep=3pt] at (1.8,2) {%s}; \node[below,inner sep=3pt] at (5.0,2) {%s};' % (wl, wr)
    b += r'\node[below,inner sep=3pt] at (3.5,2) {%s};' % lab
    b += r'\draw (1.8,2) -- (1.8,3.1) to[rmeter,t=V] (5.2,3.1) -- (5.2,2);'
    return C(b, 1.0)


Q = []

# =====================================================================
# MC（50）
# =====================================================================

# ---------- 易（15） ----------
# E1 單位
Q.append(mc(1,
    r'電阻率的國際單位是甚麼？',
    r'What is the SI unit of resistivity?',
    r'$\Omega$ m', [r'$\Omega$ m$^{-1}$', r'$\Omega$ m$^{2}$', r'$\Omega$'],
    r'由 $R=\dfrac{\rho l}{A}$ 得 $\rho=\dfrac{RA}{l}$，單位是 $\dfrac{\Omega\ \text{m}^2}{\text{m}}=\Omega$ m。$\Omega$ m$^{-1}$ 是每單位長度電阻（$\dfrac{R}{l}$）的單位；$\Omega$ m$^2$ 漏了除以長度；$\Omega$ 是電阻的單位。',
    r'From $R=\dfrac{\rho l}{A}$, $\rho=\dfrac{RA}{l}$, so the unit is $\dfrac{\Omega\ \text{m}^2}{\text{m}}=\Omega$ m. $\Omega$ m$^{-1}$ is the unit of resistance per unit length ($\dfrac{R}{l}$); $\Omega$ m$^2$ forgets to divide by the length; $\Omega$ is the unit of resistance.'))

# E2 哪些改變電阻率
Q.append(mcs(1,
    r'下列哪些做法會改變一條銅線的電阻率？\\(1) 把銅線剪去一半長度\\(2) 把銅線加熱至較高温度\\(3) 把銅線均勻地拉長，令它變得較幼',
    r'Which of the following would change the resistivity of a copper wire?\\(1) cutting off half of its length\\(2) heating the wire to a higher temperature\\(3) stretching the wire uniformly so that it becomes thinner',
    '2', ['1', '13', '123'],
    r'電阻率只取決於物料及温度，與導線的長度和粗幼無關。(1)、(3) 只改變 $l$ 和 $A$，因而改變電阻，但電阻率不變；(2) 金屬温度上升時電阻率增大。',
    r'Resistivity depends only on the material and its temperature, not on the length or thickness of the wire. (1) and (3) change only $l$ and $A$, and hence the resistance, but not the resistivity; (2) the resistivity of a metal increases with temperature.'))

# E3 鐵線電阻（mm² 換算）
l, Amm, rh = 3.0, 0.50, 1.0e-7
R = rh * l / (Amm * 1e-6)
Q.append(mcn(1,
    r'一條鐵線長 3.0 m，截面積為 0.50 mm$^2$。鐵的電阻率為 $1.0\times10^{-7}$ $\Omega$ m。這條鐵線的電阻是多少？',
    r'An iron wire is 3.0 m long and has a cross-sectional area of 0.50 mm$^2$. The resistivity of iron is $1.0\times10^{-7}$ $\Omega$ m. What is the resistance of the wire?',
    [R, rh * l / (Amm * 1e-4), rh * l / (Amm * 1e-3), rh * l / Amm], lambda v: U(v, OM, 2),
    fm(r'$1\ \text{mm}^2=10^{-6}$ m$^2$，$A=5.0\times10^{-7}$ m$^2$。$R=\dfrac{\rho l}{A}=\dfrac{(1.0\times10^{-7})(3.0)}{5.0\times10^{-7}}=@R@$ $\Omega$。其他選項：把 mm$^2$ 錯當作 $10^{-4}$ m$^2$ 或 $10^{-3}$ m$^2$，或沒有換算單位。', R=sf(R, 2)),
    fm(r'$1\ \text{mm}^2=10^{-6}$ m$^2$, so $A=5.0\times10^{-7}$ m$^2$. $R=\dfrac{\rho l}{A}=\dfrac{(1.0\times10^{-7})(3.0)}{5.0\times10^{-7}}=@R@$ $\Omega$. Other options: mm$^2$ wrongly taken as $10^{-4}$ m$^2$ or $10^{-3}$ m$^2$, or the unit not converted.', R=sf(R, 2))))

# E4 長度 1.5 倍、截面積 3 倍
RX = 12
RY = RX * 1.5 / 3
Q.append(mcn(1,
    r'導線 X 和 Y 以相同物料製成。Y 的長度是 X 的 1.5 倍，Y 的截面積是 X 的 3 倍。若 X 的電阻為 12 $\Omega$，Y 的電阻是多少？',
    r'Wires X and Y are made of the same material. The length of Y is 1.5 times that of X and the cross-sectional area of Y is 3 times that of X. If the resistance of X is 12 $\Omega$, what is the resistance of Y?',
    [RY, RX * 3 / 1.5, RX * 1.5 * 3, RX * 1.5], lambda v: U(v, OM, 2),
    r'$R\propto\dfrac{l}{A}$：$R_Y=12\times\dfrac{1.5}{3}=6.0$ $\Omega$。24 $\Omega$：比例倒轉；54 $\Omega$：把兩個倍數相乘；18 $\Omega$：忽略了截面積。',
    r'$R\propto\dfrac{l}{A}$: $R_Y=12\times\dfrac{1.5}{3}=6.0$ $\Omega$. 24 $\Omega$: ratio inverted; 54 $\Omega$: the two factors multiplied; 18 $\Omega$: area ignored.'))

# E5 直徑變 3 倍
R0 = 27
Q.append(mcn(1,
    r'一條均勻鎳線的電阻為 27 $\Omega$。另一條以鎳製成的導線長度相同，但直徑是它的 3 倍。這條較粗的導線的電阻是多少？',
    r'A uniform nickel wire has a resistance of 27 $\Omega$. Another nickel wire has the same length but 3 times the diameter. What is the resistance of the thicker wire?',
    [R0 / 9, R0 / 3, R0 * 3, R0 * 9], lambda v: U(v, OM, 3),
    r'$A\propto d^2$，直徑 3 倍即截面積 9 倍。$R\propto\dfrac{1}{A}$：$R=\dfrac{27}{9}=3.00$ $\Omega$。9.00 $\Omega$：誤以為 $A\propto d$；81.0 $\Omega$、243 $\Omega$：誤以為較粗的導線電阻較大。',
    r'$A\propto d^2$, so 3 times the diameter gives 9 times the area. $R\propto\dfrac{1}{A}$: $R=\dfrac{27}{9}=3.00$ $\Omega$. 9.00 $\Omega$: $A\propto d$ wrongly used; 81.0 $\Omega$ and 243 $\Omega$: the thicker wire wrongly taken to have a larger resistance.'))

# E6 錳銅線所需長度
Rt, Amm, rh = 5.5, 0.20, 4.4e-7
l = Rt * Amm * 1e-6 / rh
Q.append(mcn(1,
    r'要用截面積為 0.20 mm$^2$ 的錳銅線製造一個 5.5 $\Omega$ 的標準電阻器。錳銅的電阻率為 $4.4\times10^{-7}$ $\Omega$ m。需要多長的錳銅線？',
    r'A standard resistor of 5.5 $\Omega$ is to be made from manganin wire of cross-sectional area 0.20 mm$^2$. The resistivity of manganin is $4.4\times10^{-7}$ $\Omega$ m. What length of manganin wire is needed?',
    [l, rh * Rt / (Amm * 1e-6), Rt * Amm * 1e-4 / rh, Rt * Amm * 1e-3 / rh], lambda v: U(v, 'm', 2),
    fm(r'$l=\dfrac{RA}{\rho}=\dfrac{(5.5)(0.20\times10^{-6})}{4.4\times10^{-7}}=@l@$ m。12 m：把公式寫成 $\dfrac{\rho R}{A}$；@a@ m、@b@ m：把 mm$^2$ 錯當作 $10^{-4}$ m$^2$ 或 $10^{-3}$ m$^2$。', l=sf(l, 2), a=sf(Rt * Amm * 1e-4 / rh, 2), b=num(Rt * Amm * 1e-3 / rh, 2)),
    fm(r'$l=\dfrac{RA}{\rho}=\dfrac{(5.5)(0.20\times10^{-6})}{4.4\times10^{-7}}=@l@$ m. 12 m: formula written as $\dfrac{\rho R}{A}$; @a@ m, @b@ m: mm$^2$ wrongly taken as $10^{-4}$ m$^2$ or $10^{-3}$ m$^2$.', l=sf(l, 2), a=sf(Rt * Amm * 1e-4 / rh, 2), b=num(Rt * Amm * 1e-3 / rh, 2))))

# E7 銅與鋁
RCu = 0.34
RAl = RCu * 2.8 / 1.7
Q.append(mcn(1,
    r'一條銅線和一條鋁線的長度和截面積都相同。銅線的電阻為 0.34 $\Omega$。銅和鋁的電阻率分別為 $1.7\times10^{-8}$ $\Omega$ m 和 $2.8\times10^{-8}$ $\Omega$ m。鋁線的電阻是多少？',
    r'A copper wire and an aluminium wire have the same length and the same cross-sectional area. The resistance of the copper wire is 0.34 $\Omega$. The resistivities of copper and aluminium are $1.7\times10^{-8}$ $\Omega$ m and $2.8\times10^{-8}$ $\Omega$ m respectively. What is the resistance of the aluminium wire?',
    [RAl, RCu * 1.7 / 2.8, RCu * (2.8 / 1.7) ** 2, RCu * 2.8], lambda v: U(v, OM, 2),
    fm(r'$l$ 和 $A$ 相同，$R\propto\rho$：$R_{Al}=0.34\times\dfrac{2.8}{1.7}=@R@$ $\Omega$。@a@ $\Omega$：比例倒轉；@b@ $\Omega$：把比例平方；@c@ $\Omega$：只乘以 2.8。', R=sf(RAl, 2), a=sf(RCu * 1.7 / 2.8, 2), b=sf(RCu * (2.8 / 1.7) ** 2, 2), c=sf(RCu * 2.8, 2)),
    fm(r'Same $l$ and $A$, so $R\propto\rho$: $R_{Al}=0.34\times\dfrac{2.8}{1.7}=@R@$ $\Omega$. @a@ $\Omega$: ratio inverted; @b@ $\Omega$: ratio squared; @c@ $\Omega$: multiplied by 2.8 only.', R=sf(RAl, 2), a=sf(RCu * 1.7 / 2.8, 2), b=sf(RCu * (2.8 / 1.7) ** 2, 2), c=sf(RCu * 2.8, 2))))

# E8 剪成 4 段
Q.append(mc(1,
    r'一條均勻金屬線的電阻為 $R$，物料的電阻率為 $\rho$。把它剪成長度相等的 4 段。每一段的電阻和電阻率分別是多少？',
    r'A uniform metal wire has a resistance $R$ and its material has a resistivity $\rho$. It is cut into 4 pieces of equal length. What are the resistance and the resistivity of each piece?',
    (r'電阻 $\dfrac{R}{4}$，電阻率 $\rho$', r'resistance $\dfrac{R}{4}$, resistivity $\rho$'),
    [(r'電阻 $\dfrac{R}{4}$，電阻率 $\dfrac{\rho}{4}$', r'resistance $\dfrac{R}{4}$, resistivity $\dfrac{\rho}{4}$'),
     (r'電阻 $R$，電阻率 $\dfrac{\rho}{4}$', r'resistance $R$, resistivity $\dfrac{\rho}{4}$'),
     (r'電阻 $4R$，電阻率 $\rho$', r'resistance $4R$, resistivity $\rho$')],
    r'每段長度是原來的 $\dfrac{1}{4}$，截面積不變，$R\propto l$，所以每段電阻為 $\dfrac{R}{4}$。電阻率是物料的性質，與長度無關，仍是 $\rho$。',
    r'Each piece has $\dfrac{1}{4}$ of the original length and the same area. Since $R\propto l$, each piece has resistance $\dfrac{R}{4}$. Resistivity is a property of the material and does not depend on length, so it is still $\rho$.', at='A'))

# E9 家居電線 1.5 mm² 與 2.5 mm²
r = 1.5 / 2.5
Q.append(mcn(1,
    r'家居電線常用截面積為 1.5 mm$^2$ 和 2.5 mm$^2$ 的銅線。長度相同時，2.5 mm$^2$ 銅線的電阻與 1.5 mm$^2$ 銅線的電阻之比是多少？',
    r'Copper cables of cross-sectional areas 1.5 mm$^2$ and 2.5 mm$^2$ are commonly used in household wiring. For the same length, what is the ratio of the resistance of the 2.5 mm$^2$ cable to that of the 1.5 mm$^2$ cable?',
    [r, 1 / r, r ** 2, 1 / r ** 2], lambda v: sf(v, 2) + ' : 1',
    r'$R\propto\dfrac{1}{A}$：$\dfrac{R_{2.5}}{R_{1.5}}=\dfrac{1.5}{2.5}=0.60$。1.7 : 1：比例倒轉；0.36 : 1、2.8 : 1：誤把截面積當作直徑而取平方。',
    r'$R\propto\dfrac{1}{A}$: $\dfrac{R_{2.5}}{R_{1.5}}=\dfrac{1.5}{2.5}=0.60$. 1.7 : 1: ratio inverted; 0.36 : 1 and 2.8 : 1: the areas wrongly treated as diameters and squared.'))

# E10 黃銅長方體
lb, wb, tb, rhb = 0.25, 10e-3, 4.0e-3, 7.0e-8
R = rhb * lb / (wb * tb)
blk = PIC + cuboid(5.0, 1.0, 1.6, '25 cm', '4.0 mm', '10 mm') + END
blk_z = blk.replace(END, r'\draw[->,thick] (-1.5,0.5) -- (-0.75,0.5) node[midway,above] {$I$};' + END)
Q.append(mcn(1,
    r'下圖顯示一條長方體黃銅棒（不按比例），電流沿棒的長度方向流過。黃銅的電阻率為 $7.0\times10^{-8}$ $\Omega$ m。黃銅棒的電阻是多少？',
    r'The figure shows a rectangular brass bar (not to scale). A current flows along the length of the bar. The resistivity of brass is $7.0\times10^{-8}$ $\Omega$ m. What is the resistance of the bar?',
    [R, rhb * lb / (wb * tb * 1e2), rhb * 25 / (wb * tb), rhb * lb / (40e-3)], lambda v: U(v, OM, 2),
    fm(r'$A=(10\times10^{-3})(4.0\times10^{-3})=4.0\times10^{-5}$ m$^2$，$R=\dfrac{\rho l}{A}=\dfrac{(7.0\times10^{-8})(0.25)}{4.0\times10^{-5}}=@R@$ $\Omega$。其他選項：長度沒有由 cm 換成 m，或 mm$^2$ 換算錯誤。', R=sci(R, 2)),
    fm(r'$A=(10\times10^{-3})(4.0\times10^{-3})=4.0\times10^{-5}$ m$^2$, $R=\dfrac{\rho l}{A}=\dfrac{(7.0\times10^{-8})(0.25)}{4.0\times10^{-5}}=@R@$ $\Omega$. Other options: length not converted from cm to m, or mm$^2$ wrongly converted.', R=sci(R, 2)),
    fig=blk))

# E11 較粗導線判斷
Q.append(mcs(1,
    r'導線 X 和 Y 以相同物料製成，長度相同，但 X 比 Y 粗。下列哪些陳述是正確的？\\(1) X 的電阻較 Y 的小。\\(2) X 的電阻率與 Y 的相同。\\(3) 把兩者分別接到同一個電壓恆定的電源時，流經 X 的電流較大。',
    r'Wires X and Y are made of the same material and have the same length, but X is thicker than Y. Which of the following statements are correct?\\(1) The resistance of X is smaller than that of Y.\\(2) The resistivity of X is the same as that of Y.\\(3) When each is connected in turn to the same supply of constant voltage, the current through X is larger.',
    '123', ['1', '12', '13'],
    r'(1) $A$ 較大，$R=\dfrac{\rho l}{A}$ 較小。(2) 物料相同，電阻率相同。(3) 電壓相同，$I=\dfrac{V}{R}$，$R$ 較小的 X 電流較大。三句都正確。',
    r'(1) Larger $A$, so $R=\dfrac{\rho l}{A}$ is smaller. (2) Same material, same resistivity. (3) Same voltage, $I=\dfrac{V}{R}$, so X with the smaller $R$ has the larger current. All three are correct.'))

# E12 電錶讀數 → ρ（附電路圖）
V, I, l, Amm = 2.4, 0.60, 1.6, 0.10
R = V / I
rh = R * Amm * 1e-6 / l
Q.append(mcn(1,
    r'在下圖的電路中，電阻線 XY 長 1.6 m，截面積為 0.10 mm$^2$。安培計和伏特計的讀數分別為 0.60 A 和 2.4 V。電阻線物料的電阻率是多少？',
    r'In the circuit shown, the resistance wire XY is 1.6 m long and has a cross-sectional area of 0.10 mm$^2$. The readings of the ammeter and the voltmeter are 0.60 A and 2.4 V respectively. What is the resistivity of the material of the wire?',
    [rh, (I / V) * Amm * 1e-6 / l, R * Amm * 1e-6 * l, R * Amm * 1e-3 / l], lambda v: U(v, OMM, 2),
    fm(r'$R=\dfrac{V}{I}=\dfrac{2.4}{0.60}=4.0$ $\Omega$；$\rho=\dfrac{RA}{l}=\dfrac{(4.0)(1.0\times10^{-7})}{1.6}=@r@$ $\Omega$ m。其他選項：把電阻算成 $\dfrac{I}{V}$、把 $l$ 乘上而不是除去、或 mm$^2$ 換算錯誤。', r=sci(rh, 2)),
    fm(r'$R=\dfrac{V}{I}=\dfrac{2.4}{0.60}=4.0$ $\Omega$; $\rho=\dfrac{RA}{l}=\dfrac{(4.0)(1.0\times10^{-7})}{1.6}=@r@$ $\Omega$ m. Other options: resistance taken as $\dfrac{I}{V}$, $l$ multiplied instead of divided, or mm$^2$ wrongly converted.', r=sci(rh, 2)),
    fig_zh=meas_ckt('zh'), fig_en=meas_ckt('en')))

# E13 發熱線用鎳鉻
Q.append(mc(1,
    r'電熱水壺的發熱線通常用鎳鉻合金而不用銅製造。從電阻的角度看，主要原因是甚麼？',
    r'The heating element of an electric kettle is usually made of nichrome instead of copper. In terms of resistance, what is the main reason?',
    ('鎳鉻的電阻率遠高於銅，用較短的導線便能得到所需的電阻', 'Nichrome has a much higher resistivity than copper, so a shorter wire can give the required resistance'),
    [('鎳鉻的電阻率遠低於銅，電流較容易通過', 'Nichrome has a much lower resistivity than copper, so current passes through it more easily'),
     ('鎳鉻線的電阻與長度無關', 'The resistance of a nichrome wire does not depend on its length'),
     ('鎳鉻線的電阻率會隨導線變長而增大', 'The resistivity of a nichrome wire increases as the wire gets longer')],
    r'$R=\dfrac{\rho l}{A}$，要得到數十歐姆的電阻，若用電阻率很低的銅，導線要極長或極幼。鎳鉻的電阻率約為銅的 60 多倍，用適中長度的導線便可。電阻與長度成正比；電阻率不隨長度改變。',
    r'$R=\dfrac{\rho l}{A}$. To obtain tens of ohms with low-resistivity copper, the wire would have to be extremely long or extremely thin. Nichrome has a resistivity more than 60 times that of copper, so a wire of moderate length is enough. Resistance is proportional to length, and resistivity does not change with length.'))

# E14 選哪兩條導線研究 R 與 l 的關係（表）
t14z = vtable(['導線', '物料', '長度 / m', '直徑 / mm'],
              [['P', '康銅', '0.50', '0.30'], ['Q', '鎳鉻', '1.00', '0.30'], ['R', '康銅', '1.00', '0.30'], ['S', '康銅', '1.00', '0.45']],
              [1.1, 1.4, 1.7, 1.9])
t14e = vtable(['wire', 'material', 'length / m', 'diameter / mm'],
              [['P', 'constantan', '0.50', '0.30'], ['Q', 'nichrome', '1.00', '0.30'], ['R', 'constantan', '1.00', '0.30'], ['S', 'constantan', '1.00', '0.45']],
              [1.1, 2.0, 1.9, 2.4])
Q.append(mc(1,
    r'一名學生想研究導線的電阻怎樣隨長度改變。他有下表的四條導線。他應選用哪兩條導線作比較？',
    r'A student wants to investigate how the resistance of a wire varies with its length. He has the four wires listed in the table. Which two wires should he compare?',
    ('P 和 R', 'P and R'), [('P 和 Q', 'P and Q'), ('R 和 S', 'R and S'), ('Q 和 S', 'Q and S')],
    r'公平測試只可改變長度，物料和直徑都要相同：P 和 R 都是直徑 0.30 mm 的康銅線，長度不同。P 和 Q 物料不同；R 和 S 長度相同，只有直徑不同；Q 和 S 物料及直徑都不同。',
    r'In a fair test only the length may change; the material and diameter must be the same. P and R are both constantan of diameter 0.30 mm with different lengths. P and Q differ in material; R and S have the same length and differ only in diameter; Q and S differ in both material and diameter.',
    fig_zh=t14z, fig_en=t14e, at='A'))

# E15 200 m 銅電纜
Amm, l = 1.5, 200
R = 1.7e-8 * l / (Amm * 1e-6)
Q.append(mcn(1,
    r'一卷截面積為 1.5 mm$^2$ 的銅電纜長 200 m。銅的電阻率為 $1.7\times10^{-8}$ $\Omega$ m。整卷電纜的電阻是多少？',
    r'A reel of copper cable of cross-sectional area 1.5 mm$^2$ is 200 m long. The resistivity of copper is $1.7\times10^{-8}$ $\Omega$ m. What is the resistance of the whole cable?',
    [R, R / l, R / 1000, R * 10], lambda v: U(v, OM, 3),
    fm(r'$R=\dfrac{\rho l}{A}=\dfrac{(1.7\times10^{-8})(200)}{1.5\times10^{-6}}=@R@$ $\Omega$。@a@ $\Omega$ 只是每米的電阻；@b@ $\Omega$：把 mm$^2$ 當作 $10^{-3}$ m$^2$；@c@ $\Omega$：把 mm$^2$ 當作 $10^{-7}$ m$^2$。', R=sf(R), a=num(R / l), b=num(R / 1000), c=sf(R * 10)),
    fm(r'$R=\dfrac{\rho l}{A}=\dfrac{(1.7\times10^{-8})(200)}{1.5\times10^{-6}}=@R@$ $\Omega$. @a@ $\Omega$ is only the resistance per metre; @b@ $\Omega$: mm$^2$ taken as $10^{-3}$ m$^2$; @c@ $\Omega$: mm$^2$ taken as $10^{-7}$ m$^2$.', R=sf(R), a=num(R / l), b=num(R / 1000), c=sf(R * 10))))

# ---------- 中（25） ----------
# M1 康銅線直徑
l, R, rh = 2.0, 15.6, 4.9e-7
A = rh * l / R
d = math.sqrt(4 * A / pi)
dr = math.sqrt(A / pi)
dq = math.sqrt(A)
dn = 4 * A / pi
Q.append(mcn(2,
    r'一條長 2.0 m 的均勻康銅線電阻為 15.6 $\Omega$。康銅的電阻率為 $4.9\times10^{-7}$ $\Omega$ m。這條康銅線的直徑是多少？',
    r'A uniform constantan wire 2.0 m long has a resistance of 15.6 $\Omega$. The resistivity of constantan is $4.9\times10^{-7}$ $\Omega$ m. What is the diameter of the wire?',
    [d * 1e3, dr * 1e3, dq * 1e3, dn * 1e6], lambda v: U(v, 'mm', 3),
    fm(r'$A=\dfrac{\rho l}{R}=\dfrac{(4.9\times10^{-7})(2.0)}{15.6}=@A@$ m$^2$；$A=\dfrac{\pi d^2}{4}$，$d=\sqrt{\dfrac{4A}{\pi}}=@d@$ m $=@dm@$ mm。@a@ mm 是半徑；@b@ mm：把 $A$ 當作 $d^2$；@c@ mm：漏了開方。', A=sci(A), d=sci(d), dm=sf(d * 1e3), a=sf(dr * 1e3), b=sf(dq * 1e3), c=sf(dn * 1e6)),
    fm(r'$A=\dfrac{\rho l}{R}=\dfrac{(4.9\times10^{-7})(2.0)}{15.6}=@A@$ m$^2$; $A=\dfrac{\pi d^2}{4}$, $d=\sqrt{\dfrac{4A}{\pi}}=@d@$ m $=@dm@$ mm. @a@ mm is the radius; @b@ mm: $A$ taken as $d^2$; @c@ mm: square root omitted.', A=sci(A), d=sci(d), dm=sf(d * 1e3), a=sf(dr * 1e3), b=sf(dq * 1e3), c=sf(dn * 1e6))))


# M2 兩條不同物料圓柱，電阻相同 → 電阻率比（圖）
def m2fig(L):
    t = PIC + cyl(0, 2.0, 4.0, 0.22, 'P', '$2l$', '$d$', npos='left') + cyl(0, 0, 2.0, 0.44, 'Q', '$l$', '$2d$', npos='left') + END
    return t


Q.append(mc(2,
    r'導線 P 和 Q 以不同物料製成，尺寸如下圖所示。量得兩者的電阻相同。P 的物料的電阻率與 Q 的物料的電阻率之比 $\rho_P:\rho_Q$ 是多少？',
    r'Wires P and Q are made of different materials, with dimensions as shown. Their resistances are found to be equal. What is the ratio of the resistivity of the material of P to that of Q, $\rho_P:\rho_Q$?',
    '1 : 8', ['8 : 1', '1 : 2', '2 : 1'],
    r'$R=\dfrac{\rho l}{A}\propto\dfrac{\rho l}{d^2}$。$\dfrac{\rho_P(2l)}{d^2}=\dfrac{\rho_Q(l)}{(2d)^2}$，所以 $2\rho_P=\dfrac{\rho_Q}{4}$，$\rho_P:\rho_Q=1:8$。8 : 1：比例倒轉；1 : 2、2 : 1：誤以為 $A\propto d$。',
    r'$R=\dfrac{\rho l}{A}\propto\dfrac{\rho l}{d^2}$. $\dfrac{\rho_P(2l)}{d^2}=\dfrac{\rho_Q(l)}{(2d)^2}$, so $2\rho_P=\dfrac{\rho_Q}{4}$ and $\rho_P:\rho_Q=1:8$. 8 : 1: ratio inverted; 1 : 2 and 2 : 1: $A\propto d$ wrongly used.',
    keys=[0.125, 8, 0.5, 2], fig=m2fig('zh')))

# M3 碳塊三個方向：最大電阻與最小電阻之比
a_, b_, c_ = 6.0, 3.0, 1.0
Rmax = a_ / (b_ * c_)
Rmin = c_ / (a_ * b_)
ratio = Rmax / Rmin
Q.append(mcn(2,
    r'一塊均勻的長方體碳塊尺寸為 6.0 cm $\times$ 3.0 cm $\times$ 1.0 cm。把兩塊金屬板分別壓在碳塊一對相對的面上，量度兩塊金屬板之間的電阻。選用不同的一對面，量得的最大電阻與最小電阻之比是多少？',
    r'A uniform rectangular carbon block measures 6.0 cm $\times$ 3.0 cm $\times$ 1.0 cm. Two metal plates are pressed against a pair of opposite faces of the block and the resistance between the plates is measured. Using different pairs of faces, what is the ratio of the largest resistance to the smallest resistance obtained?',
    [ratio, 6, 18, 6 / 3 / (3 / 6)], lambda v: sf(v, 2) + ' : 1',
    r'最大電阻：電流沿 6.0 cm 方向，截面為 3.0 cm $\times$ 1.0 cm，$R\propto\dfrac{6.0}{3.0\times1.0}=2.0$；最小電阻：電流沿 1.0 cm 方向，截面為 6.0 cm $\times$ 3.0 cm，$R\propto\dfrac{1.0}{18}$。比例 $=2.0\times18=36$。6 : 1、18 : 1：只考慮長度或只考慮截面積；4 : 1：用錯了方向。',
    r'Largest: current along the 6.0 cm side, cross-section 3.0 cm $\times$ 1.0 cm, $R\propto\dfrac{6.0}{3.0\times1.0}=2.0$; smallest: current along the 1.0 cm side, cross-section 6.0 cm $\times$ 3.0 cm, $R\propto\dfrac{1.0}{18}$. Ratio $=2.0\times18=36$. 6 : 1, 18 : 1: only the length or only the area considered; 4 : 1: wrong directions used.',
    fig=PIC + cuboid(4.2, 0.7, 2.0, '6.0 cm', '1.0 cm', '3.0 cm') + END))

# M4 拉長至 1.2 倍
R0, k = 50, 1.2
Q.append(mcn(2,
    r'一條均勻金屬線的電阻為 50 $\Omega$。把它均勻地拉長，令它的長度增加 20\%。假設金屬線的體積和電阻率保持不變，它的新電阻是多少？',
    r'A uniform metal wire has a resistance of 50 $\Omega$. It is stretched uniformly so that its length increases by 20\%. Assuming the volume and resistivity of the wire remain unchanged, what is its new resistance?',
    [R0 * k ** 2, R0 * k, R0 * k ** 3, R0 / k], lambda v: U(v, OM, 3),
    fm(r'體積不變，長度變為 1.2 倍時截面積變為 $\dfrac{1}{1.2}$ 倍。$R\propto\dfrac{l}{A}$：$R=50\times1.2\times1.2=@R@$ $\Omega$。60.0 $\Omega$：忽略了截面積減小；@b@ $\Omega$：誤把截面積當作 $\dfrac{1}{1.2^2}$ 倍；@c@ $\Omega$：誤以為拉長後電阻減小。', R=sf(R0 * k ** 2), b=sf(R0 * k ** 3), c=sf(R0 / k)),
    fm(r'With constant volume, 1.2 times the length gives $\dfrac{1}{1.2}$ times the area. $R\propto\dfrac{l}{A}$: $R=50\times1.2\times1.2=@R@$ $\Omega$. 60.0 $\Omega$: decrease in area ignored; @b@ $\Omega$: area wrongly taken as $\dfrac{1}{1.2^2}$ times; @c@ $\Omega$: resistance wrongly taken to decrease.', R=sf(R0 * k ** 2), b=sf(R0 * k ** 3), c=sf(R0 / k))))

# M5 質量相同、Q 直徑為 P 的 2 倍
Q.append(mc(2,
    r'兩塊質量相同的銀分別製成均勻導線 P 和 Q。Q 的直徑是 P 的 2 倍。P 的電阻與 Q 的電阻之比 $R_P:R_Q$ 是多少？',
    r'Two pieces of silver of equal mass are made into uniform wires P and Q. The diameter of Q is 2 times that of P. What is the ratio of the resistance of P to that of Q, $R_P:R_Q$?',
    '16 : 1', ['4 : 1', '8 : 1', '2 : 1'],
    r'質量相同即體積 $lA$ 相同。Q 的截面積是 P 的 4 倍，所以 Q 的長度是 P 的 $\dfrac{1}{4}$。$R\propto\dfrac{l}{A}$：$\dfrac{R_P}{R_Q}=4\times4=16$。4 : 1：忽略了長度不同；8 : 1、2 : 1：次方錯誤。',
    r'Equal mass means equal volume $lA$. Q has 4 times the area of P, so Q has $\dfrac{1}{4}$ of the length of P. $R\propto\dfrac{l}{A}$: $\dfrac{R_P}{R_Q}=4\times4=16$. 4 : 1: different lengths ignored; 8 : 1 and 2 : 1: wrong powers.',
    keys=[16, 4, 8, 2]))

# M6 ρ 3 倍、l 一半、d 1.5 倍
RX = 9.0
RY = RX * 3 * 0.5 / 1.5 ** 2
Q.append(mcn(2,
    r'導線 X 的電阻為 9.0 $\Omega$。導線 Y 的電阻率是 X 的 3 倍，長度是 X 的一半，直徑是 X 的 1.5 倍。Y 的電阻是多少？',
    r'Wire X has a resistance of 9.0 $\Omega$. Wire Y has 3 times the resistivity, half the length and 1.5 times the diameter of X. What is the resistance of Y?',
    [RY, RX * 3 * 0.5 / 1.5, RX * 3 * 0.5, RX * 0.5 / 3 / 2.25], lambda v: U(v, OM, 2),
    fm(r'$R\propto\dfrac{\rho l}{d^2}$：$R_Y=9.0\times\dfrac{3\times0.5}{1.5^2}=@R@$ $\Omega$。9.0 $\Omega$：直徑沒有平方；14 $\Omega$：忽略了直徑；@c@ $\Omega$：把電阻率的比例倒轉。', R=sf(RY, 2), c=sf(RX * 0.5 / 3 / 2.25, 2)),
    fm(r'$R\propto\dfrac{\rho l}{d^2}$: $R_Y=9.0\times\dfrac{3\times0.5}{1.5^2}=@R@$ $\Omega$. 9.0 $\Omega$: diameter not squared; 14 $\Omega$: diameter ignored; @c@ $\Omega$: resistivity ratio inverted.', R=sf(RY, 2), c=sf(RX * 0.5 / 3 / 2.25, 2))))

# M7 表中四條不同物料導線，哪條電阻最大
W7 = [('P', '銅', 'copper', 1.7e-8, 20.0, 0.20), ('Q', '鋁', 'aluminium', 2.8e-8, 12.0, 0.25),
      ('R', '康銅', 'constantan', 4.9e-7, 0.80, 0.50), ('S', '鎳鉻', 'nichrome', 1.1e-6, 0.60, 0.80)]
RR7 = {w[0]: w[3] * w[4] / (pi * (w[5] * 1e-3 / 2) ** 2) for w in W7}
best = max(RR7, key=RR7.get)
assert best == 'P', RR7
srt = sorted(RR7.values())
assert srt[-1] / srt[-2] > 1.1
t7z = vtable(['導線', '物料', r'$\rho$ / $\Omega$ m', '長度 / m', '直徑 / mm'],
             [[w[0], w[1], '$%s$' % sci(w[3], 2), sf(w[4], 2), sf(w[5], 2)] for w in W7], [1.0, 1.2, 2.2, 1.6, 1.8])
t7e = vtable(['wire', 'material', r'$\rho$ / $\Omega$ m', 'length / m', 'diameter / mm'],
             [[w[0], w[2], '$%s$' % sci(w[3], 2), sf(w[4], 2), sf(w[5], 2)] for w in W7], [1.0, 2.0, 2.2, 1.8, 2.3])
Q.append(mc(2,
    r'下表列出四條導線的資料。哪一條導線的電阻最大？',
    r'The table gives information about four wires. Which wire has the largest resistance?',
    'P', ['Q', 'R', 'S'],
    fm(r'$R=\dfrac{\rho l}{A}$，$A=\dfrac{\pi d^2}{4}$。P：@P@ $\Omega$；Q：@Q@ $\Omega$；R：@R@ $\Omega$；S：@S@ $\Omega$。銅的電阻率雖然最低，但 P 很長又很幼，電阻最大。只看電阻率會誤選 S。', P=sf(RR7['P']), Q=sf(RR7['Q']), R=sf(RR7['R']), S=sf(RR7['S'])),
    fm(r'$R=\dfrac{\rho l}{A}$ with $A=\dfrac{\pi d^2}{4}$. P: @P@ $\Omega$; Q: @Q@ $\Omega$; R: @R@ $\Omega$; S: @S@ $\Omega$. Although copper has the lowest resistivity, P is very long and thin, so it has the largest resistance. Looking only at resistivity wrongly gives S.', P=sf(RR7['P']), Q=sf(RR7['Q']), R=sf(RR7['R']), S=sf(RR7['S'])),
    keys=[1, 2, 3, 4], fig_zh=t7z, fig_en=t7e))

# M8 鋁箔條
l, w, t, rh = 0.20, 1.0e-2, 16e-6, 2.8e-8
R = rh * l / (w * t)
Q.append(mcn(2,
    r'一條長方形鋁箔條長 20 cm、闊 1.0 cm、厚 16 $\mu$m。鋁的電阻率為 $2.8\times10^{-8}$ $\Omega$ m。電流沿鋁箔條的長度方向流過，鋁箔條的電阻是多少？',
    r'A rectangular strip of aluminium foil is 20 cm long, 1.0 cm wide and 16 $\mu$m thick. The resistivity of aluminium is $2.8\times10^{-8}$ $\Omega$ m. A current flows along the length of the strip. What is the resistance of the strip?',
    [R, rh * l / (w * 16e-3), rh * l / (w * 16e-9), rh * l / (1e-3 * t)], lambda v: U(v, OM, 2),
    fm(r'$A=(1.0\times10^{-2})(16\times10^{-6})=1.6\times10^{-7}$ m$^2$，$R=\dfrac{\rho l}{A}=\dfrac{(2.8\times10^{-8})(0.20)}{1.6\times10^{-7}}=@R@$ $\Omega$。其他選項：把 $\mu$m 當作 $10^{-3}$ m 或 $10^{-9}$ m，或把 1.0 cm 當作 1.0 mm。', R=sf(R, 2)),
    fm(r'$A=(1.0\times10^{-2})(16\times10^{-6})=1.6\times10^{-7}$ m$^2$, $R=\dfrac{\rho l}{A}=\dfrac{(2.8\times10^{-8})(0.20)}{1.6\times10^{-7}}=@R@$ $\Omega$. Other options: $\mu$m taken as $10^{-3}$ m or $10^{-9}$ m, or 1.0 cm taken as 1.0 mm.', R=sf(R, 2))))


# M9 電解液管（圖）
def tubefig(L, dlab, llab):
    lab = {'zh': ('電極', '電解液'), 'en': ('electrode', 'electrolyte')}[L]
    t = PIC + r'\fill[gray!15] (0,-0.35) rectangle (5,0.35);'
    t += r'\draw[thick] (-0.3,0.45) -- (5.3,0.45) (-0.3,-0.45) -- (5.3,-0.45);'
    t += r'\draw (0,0.35) -- (5,0.35) (0,-0.35) -- (5,-0.35);'
    t += r'\fill[gray!70] (-0.18,-0.35) rectangle (0,0.35) (5,-0.35) rectangle (5.18,0.35);'
    t += r'\draw (-0.09,0) -- (-0.9,0) (5.09,0) -- (5.9,0); \fill (-0.9,0) circle (1.6pt) (5.9,0) circle (1.6pt);'
    t += r'\node[above] at (2.5,0.45) {%s};' % lab[1]
    t += r'\draw[->] (0.9,-1.0) node[below] {%s} -- (0.0,-0.3);' % lab[0]
    t += r'\draw[<->] (6.3,-0.35) -- (6.3,0.35) node[midway,right] {%s};' % dlab
    t += r'\draw[gray] (5.18,0.35) -- (6.4,0.35) (5.18,-0.35) -- (6.4,-0.35);'
    t += dimh(0, 5, -0.75, llab)
    return t + END


d, l, R = 4.0e-3, 0.10, 4000
A = pi * (d / 2) ** 2
rh = R * A / l
Q.append(mcn(2,
    r'一條玻璃管內注滿電解液，管的兩端用金屬電極封上，如下圖所示。管的內直徑為 4.0 mm，兩電極之間的距離為 10 cm。量得兩電極之間的電阻為 4.0 k$\Omega$。電解液的電阻率是多少？',
    r'A glass tube is filled with an electrolyte and sealed at both ends with metal electrodes, as shown. The internal diameter of the tube is 4.0 mm and the distance between the electrodes is 10 cm. The resistance between the electrodes is 4.0 k$\Omega$. What is the resistivity of the electrolyte?',
    [rh, rh * 4, rh / 1000, rh / 100], lambda v: U(v, OMM, 2),
    fm(r'$A=\pi(2.0\times10^{-3})^2=@A@$ m$^2$，$\rho=\dfrac{RA}{l}=\dfrac{(4000)(@A@)}{0.10}=@r@$ $\Omega$ m。@a@ $\Omega$ m：把直徑當作半徑；@b@ $\Omega$ m：漏了 k；@c@ $\Omega$ m：長度用了 10 m。', A=sci(A), r=sf(rh, 2), a=sf(rh * 4, 2), b=num(rh / 1000, 2), c=num(rh / 100, 2)),
    fm(r'$A=\pi(2.0\times10^{-3})^2=@A@$ m$^2$, $\rho=\dfrac{RA}{l}=\dfrac{(4000)(@A@)}{0.10}=@r@$ $\Omega$ m. @a@ $\Omega$ m: diameter used as radius; @b@ $\Omega$ m: k omitted; @c@ $\Omega$ m: length taken as 10 m.', A=sci(A), r=sf(rh, 2), a=sf(rh * 4, 2), b=num(rh / 1000, 2), c=num(rh / 100, 2)),
    fig_zh=tubefig('zh', '4.0 mm', '10 cm'), fig_en=tubefig('en', '4.0 mm', '10 cm')))

# M10 R–l 線圖；直徑加倍後的斜率（圖）
g10 = graph(1.0, 8, 5, 4, 2, 2, 0.5, r'$l$ / m', r'$R$ / $\Omega$', [([(0, 0), (1.0, 8.0)], 'thick')],
            xt=['0', '0.2', '0.4', '0.6', '0.8', '1.0'])
Q.append(mcn(2,
    r'下圖顯示一條均勻鎳鉻線的電阻 $R$ 隨長度 $l$ 的變化。若改用另一條鎳鉻線，它的直徑是原來的 2 倍，重複實驗，新線圖的斜率是多少？',
    r'The graph shows how the resistance $R$ of a uniform nichrome wire varies with its length $l$. If the experiment is repeated with another nichrome wire of twice the diameter, what is the gradient of the new graph?',
    [2.0, 4.0, 16.0, 32.0], lambda v: U(v, r'$\Omega$ m$^{-1}$', 2),
    r'原線圖斜率 $=\dfrac{8.0}{1.0}=8.0$ $\Omega$ m$^{-1}$ $=\dfrac{\rho}{A}$。直徑加倍，$A$ 變為 4 倍，斜率變為 $\dfrac{8.0}{4}=2.0$ $\Omega$ m$^{-1}$。4.0：誤以為 $A\propto d$；16、32：誤以為較粗的線斜率較大。',
    r'Original gradient $=\dfrac{8.0}{1.0}=8.0$ $\Omega$ m$^{-1}$ $=\dfrac{\rho}{A}$. Doubling the diameter makes $A$ 4 times, so the gradient becomes $\dfrac{8.0}{4}=2.0$ $\Omega$ m$^{-1}$. 4.0: $A\propto d$ wrongly used; 16, 32: the thicker wire wrongly taken to give a steeper line.',
    fig=g10))

# M11 多股電纜
n, ds, l, rh = 7, 0.30e-3, 10, 1.7e-8
A1 = pi * (ds / 2) ** 2
R = rh * l / (n * A1)
Q.append(mcn(2,
    r'一條長 10 m 的軟電線由 7 條相同的銅絲並排組成，每條銅絲的直徑為 0.30 mm。銅的電阻率為 $1.7\times10^{-8}$ $\Omega$ m。把 7 條銅絲當作一條導體，整條軟電線的電阻是多少？',
    r'A flexible lead 10 m long consists of 7 identical copper strands laid side by side, each of diameter 0.30 mm. The resistivity of copper is $1.7\times10^{-8}$ $\Omega$ m. Treating the 7 strands as one conductor, what is the resistance of the whole lead?',
    [R, rh * l / A1, rh * l / (n * 4 * A1), rh * l * n / A1], lambda v: U(v, OM, 3),
    fm(r'總截面積 $A=7\times\pi(0.15\times10^{-3})^2=@A@$ m$^2$，$R=\dfrac{\rho l}{A}=@R@$ $\Omega$。@a@ $\Omega$：只計一條銅絲；@b@ $\Omega$：把直徑當作半徑；@c@ $\Omega$：誤把電阻乘以 7。', A=sci(n * A1), R=sf(R), a=sf(rh * l / A1), b=num(rh * l / (n * 4 * A1)), c=sf(rh * l * n / A1)),
    fm(r'Total area $A=7\times\pi(0.15\times10^{-3})^2=@A@$ m$^2$, $R=\dfrac{\rho l}{A}=@R@$ $\Omega$. @a@ $\Omega$: only one strand counted; @b@ $\Omega$: diameter used as radius; @c@ $\Omega$: resistance wrongly multiplied by 7.', A=sci(n * A1), R=sf(R), a=sf(rh * l / A1), b=num(rh * l / (n * 4 * A1)), c=sf(rh * l * n / A1))))

# M12 混合單位
l, d, rh = 0.45, 0.30e-3, 1.1e-6
A = pi * (d / 2) ** 2
R = rh * l / A
Q.append(mcn(2,
    r'一段鎳鉻線長 45 cm，直徑為 0.30 mm。鎳鉻的電阻率為 $1.1\times10^{-6}$ $\Omega$ m。這段鎳鉻線的電阻是多少？',
    r'A piece of nichrome wire is 45 cm long and has a diameter of 0.30 mm. The resistivity of nichrome is $1.1\times10^{-6}$ $\Omega$ m. What is the resistance of the piece?',
    [R, R * 100, R / 4, rh * l / (d ** 2)], lambda v: U(v, OM, 3),
    fm(r'$A=\pi(0.15\times10^{-3})^2=@A@$ m$^2$，$R=\dfrac{\rho l}{A}=\dfrac{(1.1\times10^{-6})(0.45)}{@A@}=@R@$ $\Omega$。@a@ $\Omega$：長度沒有換成 m；@b@ $\Omega$：把直徑當作半徑；@c@ $\Omega$：把截面積算成 $d^2$。', A=sci(A), R=sf(R), a=sf(R * 100), b=sf(R / 4), c=sf(rh * l / d ** 2)),
    fm(r'$A=\pi(0.15\times10^{-3})^2=@A@$ m$^2$, $R=\dfrac{\rho l}{A}=\dfrac{(1.1\times10^{-6})(0.45)}{@A@}=@R@$ $\Omega$. @a@ $\Omega$: length not converted to m; @b@ $\Omega$: diameter used as radius; @c@ $\Omega$: area taken as $d^2$.', A=sci(A), R=sf(R), a=sf(R * 100), b=sf(R / 4), c=sf(rh * l / d ** 2))))

# M13 燈絲加熱
Q.append(mc(2,
    r'燈泡接通後，鎢絲的温度由室温升至約 2500 °C。鎢絲的長度和截面積的改變可以忽略。在這過程中，鎢絲的電阻率和電阻怎樣改變？',
    r'After a lamp is switched on, the temperature of its tungsten filament rises from room temperature to about 2500 °C. Changes in the length and cross-sectional area of the filament are negligible. How do the resistivity and the resistance of the filament change during this process?',
    ('電阻率增大，電阻增大', 'resistivity increases, resistance increases'),
    [('電阻率不變，電阻增大', 'resistivity unchanged, resistance increases'),
     ('電阻率增大，電阻不變', 'resistivity increases, resistance unchanged'),
     ('電阻率不變，電阻不變', 'resistivity unchanged, resistance unchanged')],
    r'金屬的電阻率隨温度上升而增大。$l$ 和 $A$ 不變，$R=\dfrac{\rho l}{A}\propto\rho$，所以電阻也增大。誤以為電阻率只取決於物料會選「電阻率不變」；誤以為 $l$、$A$ 不變則電阻不變會選「電阻不變」。',
    r'The resistivity of a metal increases with temperature. With $l$ and $A$ unchanged, $R=\dfrac{\rho l}{A}\propto\rho$, so the resistance also increases. Thinking that resistivity depends only on the material gives ‘resistivity unchanged’; thinking that unchanged $l$ and $A$ mean unchanged resistance gives ‘resistance unchanged’.'))

# M14 剪去一段
l0, R0, lc = 2.5, 10, 0.60
R1 = R0 * (l0 - lc) / l0
Q.append(mcn(2,
    r'一條長 2.5 m 的均勻電阻線電阻為 10 $\Omega$。由一端剪去 0.60 m 後，餘下部分的電阻是多少？',
    r'A uniform resistance wire 2.5 m long has a resistance of 10 $\Omega$. After 0.60 m is cut off from one end, what is the resistance of the remaining part?',
    [R1, R0 * lc / l0, R0 * l0 / (l0 - lc), R0 - lc], lambda v: U(v, OM, 2),
    fm(r'$R\propto l$：餘下長度 $=1.9$ m，$R=10\times\dfrac{1.9}{2.5}=@R@$ $\Omega$。@a@ $\Omega$ 是剪去部分的電阻；@b@ $\Omega$：比例倒轉；9.4 $\Omega$：把 0.60 m 當作 0.60 $\Omega$ 減去。', R=sf(R1, 2), a=sf(R0 * lc / l0, 2), b=sf(R0 * l0 / (l0 - lc), 2)),
    fm(r'$R\propto l$: remaining length $=1.9$ m, $R=10\times\dfrac{1.9}{2.5}=@R@$ $\Omega$. @a@ $\Omega$ is the resistance of the piece cut off; @b@ $\Omega$: ratio inverted; 9.4 $\Omega$: 0.60 m treated as 0.60 $\Omega$ and subtracted.', R=sf(R1, 2), a=sf(R0 * lc / l0, 2), b=sf(R0 * l0 / (l0 - lc), 2))))

# M15 直徑 2 倍、同電阻所需長度
l0 = 0.75
Q.append(mcn(2,
    r'一段長 0.75 m 的康銅線電阻為 $R$。另一條康銅線的直徑是它的 2 倍。要從這條較粗的康銅線剪出一段，電阻同樣是 $R$，這段的長度應是多少？',
    r'A piece of constantan wire 0.75 m long has a resistance $R$. Another constantan wire has twice the diameter. A piece is to be cut from the thicker wire so that it also has resistance $R$. What should its length be?',
    [l0 * 4, l0 * 2, l0 / 4, l0 / 2], lambda v: U(v, 'm', 3),
    r'$R\propto\dfrac{l}{d^2}$。直徑 2 倍，截面積 4 倍，要電阻相同，長度也要 4 倍：$l=4\times0.75=3.00$ m。1.50 m：誤以為 $A\propto d$；0.188 m、0.375 m：誤以為較粗的線要較短。',
    r'$R\propto\dfrac{l}{d^2}$. Twice the diameter gives 4 times the area, so for the same resistance the length must also be 4 times: $l=4\times0.75=3.00$ m. 1.50 m: $A\propto d$ wrongly used; 0.188 m, 0.375 m: the thicker wire wrongly taken to need a shorter length.'))

# M16 哪條導線與 P 電阻相同
Q.append(mc(2,
    r'導線 P 長 $l$，直徑為 $d$。下列哪一條以相同物料製成的導線與 P 的電阻相同？',
    r'Wire P has length $l$ and diameter $d$. Which of the following wires, made of the same material, has the same resistance as P?',
    (r'長 $4l$，直徑 $2d$', r'length $4l$, diameter $2d$'),
    [(r'長 $2l$，直徑 $2d$', r'length $2l$, diameter $2d$'),
     (r'長 $\dfrac{l}{2}$，直徑 $\dfrac{d}{2}$', r'length $\dfrac{l}{2}$, diameter $\dfrac{d}{2}$'),
     (r'長 $4l$，直徑 $4d$', r'length $4l$, diameter $4d$')],
    r'$R\propto\dfrac{l}{d^2}$。$\dfrac{4l}{(2d)^2}=\dfrac{l}{d^2}$，電阻相同。$\dfrac{2l}{(2d)^2}$ 得 $\dfrac{R}{2}$；$\dfrac{l/2}{(d/2)^2}$ 得 $2R$；$\dfrac{4l}{(4d)^2}$ 得 $\dfrac{R}{4}$。',
    r'$R\propto\dfrac{l}{d^2}$. $\dfrac{4l}{(2d)^2}=\dfrac{l}{d^2}$, the same resistance. $\dfrac{2l}{(2d)^2}$ gives $\dfrac{R}{2}$; $\dfrac{l/2}{(d/2)^2}$ gives $2R$; $\dfrac{4l}{(4d)^2}$ gives $\dfrac{R}{4}$.'))

# M17 金鍵合線
d, l, rh = 25e-6, 2.0e-3, 2.4e-8
A = pi * (d / 2) ** 2
R = rh * l / A
Q.append(mcn(2,
    r'集成電路晶片用直徑 25 $\mu$m 的金線連接到外面的接腳。每條金線長 2.0 mm。金的電阻率為 $2.4\times10^{-8}$ $\Omega$ m。每條金線的電阻是多少？',
    r'Gold wires of diameter 25 $\mu$m connect an integrated-circuit chip to its external pins. Each gold wire is 2.0 mm long. The resistivity of gold is $2.4\times10^{-8}$ $\Omega$ m. What is the resistance of each gold wire?',
    [R, R / 4, R * 1000, R / 1e6], lambda v: U(v, OM, 2),
    fm(r'$A=\pi(12.5\times10^{-6})^2=@A@$ m$^2$，$R=\dfrac{\rho l}{A}=\dfrac{(2.4\times10^{-8})(2.0\times10^{-3})}{@A@}=@R@$ $\Omega$。@a@ $\Omega$：把直徑當作半徑；@b@ $\Omega$：長度用了 2.0 m；@c@ $\Omega$：把 $\mu$m 當作 mm。', A=sci(A), R=num(R, 2), a=num(R / 4, 2), b=sf(R * 1000, 2), c=num(R / 1e6, 2)),
    fm(r'$A=\pi(12.5\times10^{-6})^2=@A@$ m$^2$, $R=\dfrac{\rho l}{A}=\dfrac{(2.4\times10^{-8})(2.0\times10^{-3})}{@A@}=@R@$ $\Omega$. @a@ $\Omega$: diameter used as radius; @b@ $\Omega$: length taken as 2.0 m; @c@ $\Omega$: $\mu$m taken as mm.', A=sci(A), R=num(R, 2), a=num(R / 4, 2), b=sf(R * 1000, 2), c=num(R / 1e6, 2))))

# M18 銅線與鋁線同電阻 → 直徑比
k = math.sqrt(2.8 / 1.7)
Q.append(mcn(2,
    r'一條銅線和一條鋁線長度相同，電阻也相同。銅和鋁的電阻率分別為 $1.7\times10^{-8}$ $\Omega$ m 和 $2.8\times10^{-8}$ $\Omega$ m。鋁線的直徑與銅線的直徑之比是多少？',
    r'A copper wire and an aluminium wire have the same length and the same resistance. The resistivities of copper and aluminium are $1.7\times10^{-8}$ $\Omega$ m and $2.8\times10^{-8}$ $\Omega$ m respectively. What is the ratio of the diameter of the aluminium wire to that of the copper wire?',
    [k, k ** 2, 1 / k, 1 / k ** 2], lambda v: sf(v, 3) + ' : 1',
    fm(r'$R=\dfrac{\rho l}{A}$ 相同、$l$ 相同，所以 $A\propto\rho$：$\dfrac{A_{Al}}{A_{Cu}}=\dfrac{2.8}{1.7}$。$A\propto d^2$：$\dfrac{d_{Al}}{d_{Cu}}=\sqrt{\dfrac{2.8}{1.7}}=@k@$。@a@ : 1 是截面積之比；@b@ : 1、@c@ : 1：比例倒轉。', k=sf(k), a=sf(k ** 2), b=sf(1 / k), c=sf(1 / k ** 2)),
    fm(r'Same $R=\dfrac{\rho l}{A}$ and same $l$, so $A\propto\rho$: $\dfrac{A_{Al}}{A_{Cu}}=\dfrac{2.8}{1.7}$. $A\propto d^2$: $\dfrac{d_{Al}}{d_{Cu}}=\sqrt{\dfrac{2.8}{1.7}}=@k@$. @a@ : 1 is the ratio of areas; @b@ : 1 and @c@ : 1: ratio inverted.', k=sf(k), a=sf(k ** 2), b=sf(1 / k), c=sf(1 / k ** 2))))

# M19 摺成四段扭在一起
R0 = 48
Q.append(mcn(2,
    r'一條均勻電阻線的電阻為 48 $\Omega$。把它來回摺成長度相等的四段，再把四段沿整個長度緊扭在一起，成為一條較短較粗的導體。假設電阻率不變，這條導體兩端之間的電阻是多少？',
    r'A uniform resistance wire has a resistance of 48 $\Omega$. It is folded back and forth into four equal lengths, which are then twisted tightly together along their whole length to form a shorter, thicker conductor. Assuming the resistivity is unchanged, what is the resistance between the ends of this conductor?',
    [R0 / 16, R0 / 4, R0 / 64, R0 / 8], lambda v: U(v, OM, 2),
    r'長度變為 $\dfrac{1}{4}$，截面積變為 4 倍。$R\propto\dfrac{l}{A}$：$R=48\times\dfrac{1}{4}\times\dfrac{1}{4}=3.0$ $\Omega$。12 $\Omega$：只考慮了長度或截面積其中一項；0.75 $\Omega$：誤把截面積當作 16 倍；6.0 $\Omega$：誤以為比例是 $\dfrac{1}{8}$。',
    r'The length becomes $\dfrac{1}{4}$ and the area 4 times. $R\propto\dfrac{l}{A}$: $R=48\times\dfrac{1}{4}\times\dfrac{1}{4}=3.0$ $\Omega$. 12 $\Omega$: only the length or only the area considered; 0.75 $\Omega$: area wrongly taken as 16 times; 6.0 $\Omega$: factor wrongly taken as $\dfrac{1}{8}$.'))

# M20 同一電源：換成 Y 後的電流
I0 = 0.80
I1 = I0 * 4 / 3
Q.append(mcn(2,
    r'導線 X 長 $l$，直徑為 $d$；導線 Y 以相同物料製成，長 $3l$，直徑為 $2d$。把 X 接到一個電壓恆定的電源時，電流為 0.80 A。若以 Y 代替 X 接到同一電源，電流是多少？',
    r'Wire X has length $l$ and diameter $d$. Wire Y, made of the same material, has length $3l$ and diameter $2d$. When X is connected to a supply of constant voltage, the current is 0.80 A. If X is replaced by Y and connected to the same supply, what is the current?',
    [I1, I0 * 3 / 4, I0 * 2 / 3, I0 / 3], lambda v: U(v, 'A', 3),
    fm(r'$R\propto\dfrac{l}{d^2}$：$R_Y=R_X\times\dfrac{3}{4}$。電壓相同，$I=\dfrac{V}{R}\propto\dfrac{1}{R}$：$I=0.80\times\dfrac{4}{3}=@I@$ A。0.600 A：把比例倒轉；0.533 A：誤以為 $A\propto d$；0.267 A：忽略了直徑加倍。', I=sf(I1)),
    fm(r'$R\propto\dfrac{l}{d^2}$: $R_Y=R_X\times\dfrac{3}{4}$. With the same voltage, $I=\dfrac{V}{R}\propto\dfrac{1}{R}$: $I=0.80\times\dfrac{4}{3}=@I@$ A. 0.600 A: ratio inverted; 0.533 A: $A\propto d$ wrongly used; 0.267 A: doubling of diameter ignored.', I=sf(I1))))

# M21 拉幼至直徑一半：判斷
Q.append(mcs(2,
    r'一條均勻金屬線被均勻地拉幼，直至直徑變為原來的一半。假設體積和温度不變，下列哪些陳述是正確的？\\(1) 金屬線的長度變為原來的 4 倍。\\(2) 金屬線的電阻變為原來的 8 倍。\\(3) 金屬線的電阻率不變。',
    r'A uniform metal wire is drawn uniformly until its diameter becomes half of the original. Assuming the volume and temperature remain unchanged, which of the following statements are correct?\\(1) The length of the wire becomes 4 times the original.\\(2) The resistance of the wire becomes 8 times the original.\\(3) The resistivity of the wire is unchanged.',
    '13', ['1', '12', '123'],
    r'(1) 直徑減半，$A$ 變為 $\dfrac{1}{4}$；體積不變，$l$ 變為 4 倍，正確。(2) $R\propto\dfrac{l}{A}=4\times4=16$ 倍，不是 8 倍，錯誤。(3) 物料和温度不變，電阻率不變，正確。',
    r'(1) Halving the diameter makes $A$ $\dfrac{1}{4}$; with constant volume, $l$ becomes 4 times. Correct. (2) $R\propto\dfrac{l}{A}=4\times4=16$ times, not 8 times. Incorrect. (3) Same material and temperature, so the resistivity is unchanged. Correct.'))

# M22 兩種物料 R–l 線圖，求電阻率之比（圖）
g22 = graph(0.5, 10, 5, 5, 2, 2, 0.5, r'$l$ / m', r'$R$ / $\Omega$',
            [([(0, 0), (0.5, 9.0)], 'thick', 'X', (0.40, 7.2), 'above left'), ([(0, 0), (0.5, 4.0)], 'thick', 'Y', (0.45, 3.6), 'below right')],
            xt=['0', '0.1', '0.2', '0.3', '0.4', '0.5'])
Q.append(mc(2,
    r'下圖顯示兩條直徑相同、但以不同物料製成的均勻導線 X 和 Y 的電阻 $R$ 隨長度 $l$ 的變化。X 的物料的電阻率與 Y 的物料的電阻率之比是多少？',
    r'The graph shows how the resistance $R$ varies with length $l$ for two uniform wires X and Y of the same diameter but made of different materials. What is the ratio of the resistivity of the material of X to that of Y?',
    '9 : 4', ['3 : 2', '4 : 9', '2 : 3'],
    r'斜率 $=\dfrac{R}{l}=\dfrac{\rho}{A}$，$A$ 相同，所以 $\rho\propto$ 斜率。X 的斜率 $=\dfrac{9.0}{0.5}=18$ $\Omega$ m$^{-1}$，Y 的斜率 $=\dfrac{4.0}{0.5}=8.0$ $\Omega$ m$^{-1}$，比例為 18 : 8 = 9 : 4。3 : 2：誤開方；4 : 9：比例倒轉；2 : 3：比例倒轉又誤開方。',
    r'Gradient $=\dfrac{R}{l}=\dfrac{\rho}{A}$; $A$ is the same, so $\rho\propto$ gradient. X: $\dfrac{9.0}{0.5}=18$ $\Omega$ m$^{-1}$; Y: $\dfrac{4.0}{0.5}=8.0$ $\Omega$ m$^{-1}$; ratio 18 : 8 = 9 : 4. 3 : 2: square root wrongly taken; 4 : 9: ratio inverted; 2 : 3: ratio inverted and square root wrongly taken.',
    keys=[9 / 4, 3 / 2, 4 / 9, 2 / 3], fig=g22))

# M23 應畫哪個線圖得直線
Q.append(mc(2,
    r'一名學生用長度相同、但直徑 $d$ 不同的多條康銅線，研究電阻 $R$ 與直徑的關係。他應繪畫下列哪一個線圖，才可得到一條穿過原點的直線？',
    r'A student uses several constantan wires of the same length but different diameters $d$ to study how the resistance $R$ depends on the diameter. Which of the following graphs should he plot to obtain a straight line through the origin?',
    (r'$R$ 對 $\dfrac{1}{d^2}$', r'$R$ against $\dfrac{1}{d^2}$'),
    [(r'$R$ 對 $d$', r'$R$ against $d$'), (r'$R$ 對 $\dfrac{1}{d}$', r'$R$ against $\dfrac{1}{d}$'), (r'$R$ 對 $d^2$', r'$R$ against $d^2$')],
    r'$R=\dfrac{\rho l}{A}=\dfrac{4\rho l}{\pi}\cdot\dfrac{1}{d^2}$，$\rho$ 和 $l$ 不變，$R\propto\dfrac{1}{d^2}$，所以 $R$ 對 $\dfrac{1}{d^2}$ 的線圖是穿過原點的直線。$R$ 對 $d$ 或 $d^2$ 是下降的曲線；$R$ 對 $\dfrac{1}{d}$ 是向上彎的曲線。',
    r'$R=\dfrac{\rho l}{A}=\dfrac{4\rho l}{\pi}\cdot\dfrac{1}{d^2}$. With $\rho$ and $l$ constant, $R\propto\dfrac{1}{d^2}$, so $R$ against $\dfrac{1}{d^2}$ is a straight line through the origin. $R$ against $d$ or $d^2$ gives a falling curve; $R$ against $\dfrac{1}{d}$ gives a curve bending upwards.', at='A'))


# M24 鱷魚夾移到中點（圖）
def clipfig(L):
    lab = {'zh': ('電阻線', '鱷魚夾'), 'en': ('resistance wire', 'crocodile clip')}[L]
    b = r'\draw[line width=1.4pt] (0,2) -- (5,2); \fill (0,2) circle (1.8pt); \fill (5,2) circle (1.8pt); \fill (2.5,2) circle (1.8pt);'
    b += r'\node[above left] at (0,2) {X}; \node[above right] at (5,2) {Y}; \node[below,inner sep=4pt] at (2.5,2) {M};'
    b += r'\node[above] at (3.8,2) {%s};' % lab[0]
    b += r'\draw (5,2) -- (6,2) -- (6,0) to[rmeter,t=A] (4,0) to[vR] (2,0) to[battery1] (0.5,0) -- (-0.8,0) -- (-0.8,2) -- (0,2);'
    b += r'\draw (0,2) -- (0,3.1) to[rmeter,t=V] (5,3.1) -- (5,2);'
    return C(b, 1.0)


Q.append(mcn(2,
    r'在下圖的電路中，伏特計接在均勻電阻線 XY 的兩端。調校變阻器至安培計讀數為 0.25 A，此時伏特計的讀數為 3.0 V。M 是 XY 的中點。若把伏特計接到 Y 的一端改接到 M，再調校變阻器令安培計讀數變為 0.50 A，伏特計的讀數是多少？',
    r'In the circuit shown, the voltmeter is connected across the ends of a uniform resistance wire XY. The rheostat is adjusted until the ammeter reads 0.25 A, and the voltmeter then reads 3.0 V. M is the midpoint of XY. If the voltmeter lead connected to Y is moved to M, and the rheostat is adjusted so that the ammeter reads 0.50 A, what is the voltmeter reading?',
    [3.0, 1.5, 6.0, 0.75], lambda v: U(v, 'V', 2),
    r'$R_{XY}=\dfrac{3.0}{0.25}=12$ $\Omega$；XM 是一半長度，$R_{XM}=6.0$ $\Omega$。$V=IR_{XM}=0.50\times6.0=3.0$ V。1.5 V：只考慮長度減半，忽略了電流加倍；6.0 V：只考慮電流加倍；0.75 V：誤以為兩項都令讀數減半。',
    r'$R_{XY}=\dfrac{3.0}{0.25}=12$ $\Omega$; XM is half the length, so $R_{XM}=6.0$ $\Omega$. $V=IR_{XM}=0.50\times6.0=3.0$ V. 1.5 V: only the halving of length considered; 6.0 V: only the doubling of current considered; 0.75 V: both factors wrongly taken to halve the reading.',
    fig_zh=clipfig('zh'), fig_en=clipfig('en')))

# M25 由每米電阻辨認物料（表）
d = 0.50e-3
rhoC = 4.9e-7
kpm = rhoC / (pi * (d / 2) ** 2)
mats = [('銅', 'copper', 1.7e-8), ('鐵', 'iron', 1.0e-7), ('康銅', 'constantan', 4.9e-7), ('鎳鉻', 'nichrome', 1.1e-6)]
t25z = vtable(['物料', r'電阻率 / $\Omega$ m'], [[m[0], '$%s$' % sci(m[2], 2)] for m in mats], [1.6, 2.8])
t25e = vtable(['material', r'resistivity / $\Omega$ m'], [[m[1], '$%s$' % sci(m[2], 2)] for m in mats], [2.2, 3.0])
assert abs(4 * rhoC - 1.96e-6) < 1e-8  # 直徑當半徑 → 1.96e-6，不對應任何物料
Q.append(mc(2,
    fm(r'一卷金屬線的直徑為 0.50 mm，標籤顯示每米的電阻為 @k@ $\Omega$。參考下表，這卷金屬線最可能以哪一種物料製成？', k=sf(kpm, 3)),
    fm(r'A reel of metal wire has a diameter of 0.50 mm, and its label shows a resistance of @k@ $\Omega$ per metre. Referring to the table, which material is the wire most likely made of?', k=sf(kpm, 3)),
    ('康銅', 'constantan'), [('銅', 'copper'), ('鐵', 'iron'), ('鎳鉻', 'nichrome')],
    fm(r'$\rho=\dfrac{R}{l}\times A=@k@\times\pi(0.25\times10^{-3})^2=@r@$ $\Omega$ m，與康銅相符。若把直徑當作半徑，會得 $1.96\times10^{-6}$ $\Omega$ m，而誤以為最接近鎳鉻。', k=sf(kpm, 3), r=sci(kpm * pi * (d / 2) ** 2, 2)),
    fm(r'$\rho=\dfrac{R}{l}\times A=@k@\times\pi(0.25\times10^{-3})^2=@r@$ $\Omega$ m, which matches constantan. Using the diameter as the radius would give $1.96\times10^{-6}$ $\Omega$ m, wrongly suggesting nichrome.', k=sf(kpm, 3), r=sci(kpm * pi * (d / 2) ** 2, 2)),
    keys=[1, 2, 3, 4], fig_zh=t25z, fig_en=t25e))

# ---------- 難（10） ----------
# H1 方形截面與圓形截面
Q.append(mcn(3,
    r'導線 P 的截面是邊長為 $a$ 的正方形，導線 Q 的截面是直徑為 $a$ 的圓形。兩者以相同物料製成，長度相同。P 的電阻與 Q 的電阻之比是多少？',
    r'Wire P has a square cross-section of side $a$, and wire Q has a circular cross-section of diameter $a$. Both are made of the same material and have the same length. What is the ratio of the resistance of P to that of Q?',
    [pi / 4, 4 / pi, 1 / pi, pi], lambda v: sf(v, 3) + ' : 1',
    r'$A_P=a^2$，$A_Q=\dfrac{\pi a^2}{4}$。$R\propto\dfrac{1}{A}$：$\dfrac{R_P}{R_Q}=\dfrac{A_Q}{A_P}=\dfrac{\pi}{4}=0.785$。1.27 : 1：比例倒轉；0.318 : 1、3.14 : 1：把圓形面積誤算為 $\pi a^2$。',
    r'$A_P=a^2$, $A_Q=\dfrac{\pi a^2}{4}$. $R\propto\dfrac{1}{A}$: $\dfrac{R_P}{R_Q}=\dfrac{A_Q}{A_P}=\dfrac{\pi}{4}=0.785$. 1.27 : 1: ratio inverted; 0.318 : 1 and 3.14 : 1: circle area wrongly taken as $\pi a^2$.'))

# H2 直徑量大了 2%
e = 1.02 ** 2 - 1
Q.append(mc(3,
    r'在量度電阻率的實驗中，一名學生用的螺旋測微計有零點誤差，令他量得的導線直徑比真實值大了 2\%。長度和電阻都量得準確。他求得的電阻率與真實值相比是怎樣的？',
    r'In an experiment to measure resistivity, a student uses a micrometer screw gauge with a zero error, so the diameter he measures is 2\% larger than the true value. The length and resistance are measured accurately. How does the resistivity he obtains compare with the true value?',
    (r'大了約 4\%', r'about 4\% larger'), [(r'大了約 2\%', r'about 2\% larger'), (r'小了約 4\%', r'about 4\% smaller'), (r'小了約 2\%', r'about 2\% smaller')],
    fm(r'$\rho=\dfrac{RA}{l}\propto A\propto d^2$。$d$ 大了 2\%，$A$ 變為 $1.02^2=@k@$ 倍，即大了約 4\%，所以 $\rho$ 也大了約 4\%。2\%：忘記平方；「小了」：誤以為 $\rho$ 與 $A$ 成反比。', k=sf(1.02 ** 2, 4)),
    fm(r'$\rho=\dfrac{RA}{l}\propto A\propto d^2$. If $d$ is 2\% too large, $A$ becomes $1.02^2=@k@$ times, i.e. about 4\% larger, so $\rho$ is also about 4\% larger. 2\%: square forgotten; ‘smaller’: $\rho$ wrongly taken as inversely proportional to $A$.', k=sf(1.02 ** 2, 4)),
    at='B'))

# H3 銅線與鋁線：質量及長度相同 → 電阻比
dCu, dAl = 8900, 2700
r = (2.8 / 1.7) * (dAl / dCu)
Q.append(mcn(3,
    r'一條銅線和一條鋁線的質量相同，長度也相同。銅的密度為 8900 kg m$^{-3}$，電阻率為 $1.7\times10^{-8}$ $\Omega$ m；鋁的密度為 2700 kg m$^{-3}$，電阻率為 $2.8\times10^{-8}$ $\Omega$ m。鋁線的電阻與銅線的電阻之比是多少？',
    r'A copper wire and an aluminium wire have the same mass and the same length. Copper has a density of 8900 kg m$^{-3}$ and a resistivity of $1.7\times10^{-8}$ $\Omega$ m; aluminium has a density of 2700 kg m$^{-3}$ and a resistivity of $2.8\times10^{-8}$ $\Omega$ m. What is the ratio of the resistance of the aluminium wire to that of the copper wire?',
    [r, 2.8 / 1.7, (2.8 / 1.7) * (dCu / dAl), 1 / r], lambda v: sf(v, 3) + ' : 1',
    fm(r'質量相同：$\rho_dlA$ 相同（$\rho_d$ 為密度），長度相同，所以 $A\propto\dfrac{1}{\rho_d}$：$\dfrac{A_{Al}}{A_{Cu}}=\dfrac{8900}{2700}$。$R=\dfrac{\rho l}{A}$：$\dfrac{R_{Al}}{R_{Cu}}=\dfrac{2.8}{1.7}\times\dfrac{2700}{8900}=@r@$。@a@ : 1：忽略了截面積不同；@b@ : 1：密度比例倒轉；@c@ : 1：整個比例倒轉。', r=sf(r), a=sf(2.8 / 1.7), b=sf((2.8 / 1.7) * (dCu / dAl)), c=sf(1 / r)),
    fm(r'Same mass: $\rho_dlA$ is the same ($\rho_d$ = density); same length, so $A\propto\dfrac{1}{\rho_d}$: $\dfrac{A_{Al}}{A_{Cu}}=\dfrac{8900}{2700}$. $R=\dfrac{\rho l}{A}$: $\dfrac{R_{Al}}{R_{Cu}}=\dfrac{2.8}{1.7}\times\dfrac{2700}{8900}=@r@$. @a@ : 1: different areas ignored; @b@ : 1: density ratio inverted; @c@ : 1: whole ratio inverted.', r=sf(r), a=sf(2.8 / 1.7), b=sf((2.8 / 1.7) * (dCu / dAl)), c=sf(1 / r))))


# H4 繞線電阻器（圖）
def coilfig(L, N_lab, D_lab):
    lab = {'zh': '陶瓷管', 'en': 'ceramic tube'}[L]
    t = PIC + r'\draw[fill=gray!10] (0,-0.6) rectangle (5,0.6);'
    for i in range(18):
        x = 0.4 + i * 0.25
        t += r'\draw[thick] (%.3f,-0.6) -- (%.3f,0.6);' % (x, x + 0.12)
    t += r'\draw[thick] (0.4,-0.6) -- (0.4,-1.1) -- (-0.4,-1.1); \draw[thick] (4.65,0.6) -- (4.65,1.1) -- (5.5,1.1);'
    t += r'\fill (-0.4,-1.1) circle (1.6pt) (5.5,1.1) circle (1.6pt);'
    t += dimv(5.4, -0.6, 0.6, D_lab, 'right') + r'\draw[gray] (5,0.6) -- (5.5,0.6) (5,-0.6) -- (5.5,-0.6);'
    t += r'\node[below] at (2.5,-0.65) {%s};' % lab
    return t + END


N, D, dw, rh = 200, 1.5e-2, 0.40e-3, 4.9e-7
lw = N * pi * D
A = pi * (dw / 2) ** 2
R = rh * lw / A
Rb = rh * (N * D) / A
Rc = rh * lw / (4 * A)
Rd = rh * (N * pi * D / 2) / A
Q.append(mcn(3,
    r'一個繞線電阻器由一條康銅線在直徑 1.5 cm 的陶瓷管上緊密地繞 200 匝而成，如下圖所示。康銅線的直徑為 0.40 mm，康銅的電阻率為 $4.9\times10^{-7}$ $\Omega$ m。不計引線，這個電阻器的電阻約是多少？',
    r'A wire-wound resistor is made by winding a constantan wire tightly for 200 turns on a ceramic tube of diameter 1.5 cm, as shown. The diameter of the constantan wire is 0.40 mm and the resistivity of constantan is $4.9\times10^{-7}$ $\Omega$ m. Ignoring the leads, what is the approximate resistance of the resistor?',
    [R, Rb, Rc, Rd], lambda v: U(v, OM, 3),
    fm(r'每匝長度 $=\pi D$，總長 $l=200\times\pi\times0.015=@l@$ m。$A=\pi(0.20\times10^{-3})^2=@A@$ m$^2$，$R=\dfrac{\rho l}{A}=@R@$ $\Omega$。@b@ $\Omega$：每匝長度誤當作 $D$；@c@ $\Omega$：把導線直徑當作半徑；@d@ $\Omega$：每匝長度誤用 $\pi r$。', l=sf(lw), A=sci(A), R=sf(R), b=sf(Rb), c=sf(Rc), d=sf(Rd)),
    fm(r'Length per turn $=\pi D$, total length $l=200\times\pi\times0.015=@l@$ m. $A=\pi(0.20\times10^{-3})^2=@A@$ m$^2$, $R=\dfrac{\rho l}{A}=@R@$ $\Omega$. @b@ $\Omega$: length per turn taken as $D$; @c@ $\Omega$: wire diameter used as radius; @d@ $\Omega$: length per turn taken as $\pi r$.', l=sf(lw), A=sci(A), R=sf(R), b=sf(Rb), c=sf(Rc), d=sf(Rd)),
    fig_zh=coilfig('zh', '', '1.5 cm'), fig_en=coilfig('en', '', '1.5 cm')))

# H5 拉長至電阻變為 4 倍 → 新直徑
d0 = 0.60
d1 = d0 / math.sqrt(2)
Q.append(mcn(3,
    r'一條直徑為 0.60 mm 的均勻銅線被均勻地拉長，直至它的電阻變為原來的 4 倍。假設體積和電阻率不變，銅線的新直徑是多少？',
    r'A uniform copper wire of diameter 0.60 mm is stretched uniformly until its resistance becomes 4 times the original. Assuming the volume and resistivity are unchanged, what is the new diameter of the wire?',
    [d1, d0 / 2, d0 / 4, d0 / math.sqrt(8)], lambda v: U(v, 'mm', 3),
    fm(r'體積不變：$l\propto\dfrac{1}{A}$，所以 $R\propto\dfrac{l}{A}\propto\dfrac{1}{A^2}$。$R$ 變為 4 倍，$A$ 變為 $\dfrac{1}{2}$；$d\propto\sqrt{A}$，$d=\dfrac{0.60}{\sqrt{2}}=@d@$ mm。0.300 mm：誤以為 $A$ 變為 $\dfrac{1}{4}$ 而 $d$ 減半；0.150 mm：誤以為 $d$ 變為 $\dfrac{1}{4}$；0.212 mm：誤以為截面積變為 $\dfrac{1}{8}$。', d=sf(d1)),
    fm(r'Constant volume: $l\propto\dfrac{1}{A}$, so $R\propto\dfrac{l}{A}\propto\dfrac{1}{A^2}$. $R$ becomes 4 times, so $A$ becomes $\dfrac{1}{2}$; $d\propto\sqrt{A}$, $d=\dfrac{0.60}{\sqrt{2}}=@d@$ mm. 0.300 mm: $A$ wrongly taken as $\dfrac{1}{4}$ so $d$ halves; 0.150 mm: $d$ wrongly taken as $\dfrac{1}{4}$; 0.212 mm: area wrongly taken as $\dfrac{1}{8}$.', d=sf(d1))))

# H6 應變計拉長 1%
k = 1.01 ** 2
Q.append(mcn(3,
    r'一條均勻金屬箔條被拉長，令它的長度增加 1.0\%。假設體積和電阻率不變，金屬箔條的電阻增加了多少？',
    r'A uniform metal foil strip is stretched so that its length increases by 1.0\%. Assuming the volume and resistivity are unchanged, by how much does the resistance of the strip increase?',
    [(k - 1) * 100, 1.0, 1.01 ** 3 * 100 - 100, 1.01 ** 4 * 100 - 100], lambda v: sf(v, 3) + r'\%',
    fm(r'體積不變，$l$ 變為 1.01 倍時 $A$ 變為 $\dfrac{1}{1.01}$ 倍。$R\propto\dfrac{l}{A}$：$R$ 變為 $1.01^2=@k@$ 倍，即增加 @p@\%。1.00\%：忽略了截面積減小；@b@\%、@c@\%：次方錯誤。', k=sf(k, 5), p=sf((k - 1) * 100), b=sf(1.01 ** 3 * 100 - 100), c=sf(1.01 ** 4 * 100 - 100)),
    fm(r'With constant volume, $l$ becoming 1.01 times makes $A$ $\dfrac{1}{1.01}$ times. $R\propto\dfrac{l}{A}$: $R$ becomes $1.01^2=@k@$ times, an increase of @p@\%. 1.00\%: decrease in area ignored; @b@\%, @c@\%: wrong powers.', k=sf(k, 5), p=sf((k - 1) * 100), b=sf(1.01 ** 3 * 100 - 100), c=sf(1.01 ** 4 * 100 - 100))))

# H7 質量及長度不同的同一物料導線
Q.append(mcn(3,
    r'導線 P 和 Q 以同一種金屬製成。P 長 1.0 m，質量為 2.0 g；Q 長 2.0 m，質量為 1.0 g。Q 的電阻與 P 的電阻之比是多少？',
    r'Wires P and Q are made of the same metal. P is 1.0 m long with a mass of 2.0 g; Q is 2.0 m long with a mass of 1.0 g. What is the ratio of the resistance of Q to that of P?',
    [8, 4, 1, 16], lambda v: '%d : 1' % v,
    r'截面積 $A=\dfrac{m}{\rho_dl}\propto\dfrac{m}{l}$：$A_P\propto\dfrac{2.0}{1.0}=2.0$，$A_Q\propto\dfrac{1.0}{2.0}=0.50$，$A_Q=\dfrac{A_P}{4}$。$R\propto\dfrac{l}{A}$：$\dfrac{R_Q}{R_P}=2\times4=8$。4 : 1：忽略了長度不同；1 : 1：誤以為長度與質量的改變互相抵消；16 : 1：把截面積比例平方。',
    r'Area $A=\dfrac{m}{\rho_dl}\propto\dfrac{m}{l}$: $A_P\propto\dfrac{2.0}{1.0}=2.0$, $A_Q\propto\dfrac{1.0}{2.0}=0.50$, so $A_Q=\dfrac{A_P}{4}$. $R\propto\dfrac{l}{A}$: $\dfrac{R_Q}{R_P}=2\times4=8$. 4 : 1: different lengths ignored; 1 : 1: changes in length and mass wrongly taken to cancel; 16 : 1: area ratio squared.'))

# H8 拉線模：直徑 2.0 mm → 0.50 mm
Q.append(mcn(3,
    r'工廠把一條直徑 2.0 mm 的銅桿經拉線模拉成直徑 0.50 mm 的均勻銅線。假設銅的體積和電阻率不變，銅線的電阻是原來銅桿的多少倍？',
    r'In a factory, a copper rod of diameter 2.0 mm is drawn through dies into a uniform copper wire of diameter 0.50 mm. Assuming the volume and resistivity of the copper are unchanged, how many times the resistance of the original rod is the resistance of the wire?',
    [256, 16, 64, 4], lambda v: '%d' % v,
    r'直徑變為 $\dfrac{1}{4}$，$A$ 變為 $\dfrac{1}{16}$；體積不變，$l$ 變為 16 倍。$R\propto\dfrac{l}{A}=16\times16=256$ 倍。16：只考慮了截面積或長度其中一項；64、4：次方錯誤。',
    r'The diameter becomes $\dfrac{1}{4}$, so $A$ becomes $\dfrac{1}{16}$; with constant volume, $l$ becomes 16 times. $R\propto\dfrac{l}{A}=16\times16=256$ times. 16: only the area or only the length considered; 64 and 4: wrong powers.'))

# H9 由較粗導線剪出 5.0 Ω
l0, R0, Rt, k = 1.2, 18, 5.0, 1.5
lt = l0 * (Rt / R0) * k ** 2
Q.append(mcn(3,
    r'一條長 1.2 m 的均勻合金線電阻為 18 $\Omega$。另一條以同一種合金製成的導線，直徑是它的 1.5 倍。要由這條較粗的導線剪出一段電阻為 5.0 $\Omega$ 的導線，應剪多長？',
    r'A uniform alloy wire 1.2 m long has a resistance of 18 $\Omega$. Another wire of the same alloy has 1.5 times its diameter. What length should be cut from the thicker wire to obtain a resistance of 5.0 $\Omega$?',
    [lt, l0 * Rt / R0, l0 * Rt / R0 * k, l0 * Rt / R0 / k ** 2], lambda v: U(v, 'm', 3),
    fm(r'原導線每米電阻 $=\dfrac{18}{1.2}=15$ $\Omega$ m$^{-1}$。直徑 1.5 倍，截面積 $1.5^2=2.25$ 倍，每米電阻 $=\dfrac{15}{2.25}=@k@$ $\Omega$ m$^{-1}$。所需長度 $=\dfrac{5.0}{@k@}=@l@$ m。@a@ m：忽略了直徑不同；@b@ m：誤以為 $A\propto d$；@c@ m：比例倒轉。', k=sf(15 / 2.25), l=sf(lt), a=sf(l0 * Rt / R0), b=sf(l0 * Rt / R0 * k), c=sf(l0 * Rt / R0 / k ** 2)),
    fm(r'Resistance per metre of the original wire $=\dfrac{18}{1.2}=15$ $\Omega$ m$^{-1}$. 1.5 times the diameter gives $1.5^2=2.25$ times the area, so resistance per metre $=\dfrac{15}{2.25}=@k@$ $\Omega$ m$^{-1}$. Length needed $=\dfrac{5.0}{@k@}=@l@$ m. @a@ m: different diameters ignored; @b@ m: $A\propto d$ wrongly used; @c@ m: ratio inverted.', k=sf(15 / 2.25), l=sf(lt), a=sf(l0 * Rt / R0), b=sf(l0 * Rt / R0 * k), c=sf(l0 * Rt / R0 / k ** 2))))

# H10 長方形箔條沿長度剪開再首尾相接
Q.append(mcn(3,
    r'一條厚度均勻的長方形金屬箔條長 $l$、闊 $w$，兩端之間的電阻為 $R$。沿箔條的長度方向把它剪成兩條闊度同為 $\dfrac{w}{2}$ 的窄條，再把兩條窄條首尾相接，成為一條長 $2l$ 的箔條。新箔條兩端之間的電阻是多少？',
    r'A rectangular metal foil strip of uniform thickness has length $l$ and width $w$, and the resistance between its ends is $R$. It is cut along its length into two narrow strips, each of width $\dfrac{w}{2}$, which are then joined end to end to form a strip of length $2l$. What is the resistance between the ends of the new strip?',
    [4, 2, 1, 8], lambda v: '$R$' if v == 1 else '$%dR$' % v,
    r'長度變為 $2l$，截面積（闊度 $\times$ 厚度）變為一半。$R\propto\dfrac{l}{A}$：$R^{\prime}=R\times2\times2=4R$。$2R$：只考慮了長度或截面積其中一項；$R$：誤以為兩項改變互相抵消；$8R$：誤把截面積當作 $\dfrac{1}{4}$。',
    r'The length becomes $2l$ and the cross-sectional area (width $\times$ thickness) halves. $R\propto\dfrac{l}{A}$: $R^{\prime}=R\times2\times2=4R$. $2R$: only the length or only the area considered; $R$: the two changes wrongly taken to cancel; $8R$: area wrongly taken as $\dfrac{1}{4}$.'))

# =====================================================================
# SQ（30）
# =====================================================================
QQ = r'\quad '

# ---------- 易（9） ----------
# SQ1 銅接駁線（圖）
l, d, rh = 0.50, 0.80e-3, 1.7e-8
A = pi * (d / 2) ** 2
R = rh * l / A
Q.append(sq(1,
    r'實驗室用的一條接駁線由一條長 0.50 m、直徑 0.80 mm 的銅線製成，如下圖所示（不按比例）。銅的電阻率為 $1.7\times10^{-8}$ $\Omega$ m。',
    r'A connecting lead used in the laboratory is made of a copper wire 0.50 m long and 0.80 mm in diameter, as shown (not to scale). The resistivity of copper is $1.7\times10^{-8}$ $\Omega$ m.',
    [P(1, 1, r'求銅線的截面積。', r'Find the cross-sectional area of the copper wire.',
       fm(r'$A=\pi(0.40\times10^{-3})^2=@A@$ m$^2$ \quad 1A', A=sci(A)), fm(r'$A=\pi(0.40\times10^{-3})^2=@A@$ m$^2$ \quad 1A', A=sci(A)), '1A'),
     P(2, 2, r'求接駁線的電阻。', r'Find the resistance of the lead.',
       fm(r'$R=\dfrac{\rho l}{A}=\dfrac{(1.7\times10^{-8})(0.50)}{@A@}$ \quad 1M\\$=@R@$ $\Omega$ \quad 1A', A=sci(A), R=num(R)),
       fm(r'$R=\dfrac{\rho l}{A}=\dfrac{(1.7\times10^{-8})(0.50)}{@A@}$ \quad 1M\\$=@R@$ $\Omega$ \quad 1A', A=sci(A), R=num(R)), '1M+1A'),
     P(1, 2, r'在一個含 10 $\Omega$ 電阻器的電路中，接駁線的電阻通常可以忽略。試解釋原因。', r'In a circuit containing a 10 $\Omega$ resistor, the resistance of the lead can usually be ignored. Explain why.',
       r'接駁線的電阻（約 0.017 $\Omega$）遠小於 10 $\Omega$，對電路的總電阻及電流影響極小。 \quad 1',
       r'The resistance of the lead (about 0.017 $\Omega$) is much smaller than 10 $\Omega$, so it has negligible effect on the total resistance and the current. \quad 1', '1')],
    fig=PIC + cyl(0, 0, 6.0, 0.35, None, '0.50 m', '0.80 mm') + END))

# SQ2 鎳鉻發熱線長度
Rt, Amm, rh = 24, 0.12, 1.1e-6
l = Rt * Amm * 1e-6 / rh
lCu = Rt * Amm * 1e-6 / 1.7e-8
Q.append(sq(1,
    r'一個小型電暖器需要一條電阻為 24 $\Omega$ 的發熱線。設計者打算用截面積為 0.12 mm$^2$ 的鎳鉻線。鎳鉻的電阻率為 $1.1\times10^{-6}$ $\Omega$ m，銅的電阻率為 $1.7\times10^{-8}$ $\Omega$ m。',
    r'A small heater needs a heating element of resistance 24 $\Omega$. The designer plans to use nichrome wire of cross-sectional area 0.12 mm$^2$. The resistivity of nichrome is $1.1\times10^{-6}$ $\Omega$ m and that of copper is $1.7\times10^{-8}$ $\Omega$ m.',
    [P(2, 2, r'求所需鎳鉻線的長度。', r'Find the length of nichrome wire needed.',
       fm(r'$l=\dfrac{RA}{\rho}=\dfrac{(24)(0.12\times10^{-6})}{1.1\times10^{-6}}$ \quad 1M\\$=@l@$ m \quad 1A', l=sf(l)),
       fm(r'$l=\dfrac{RA}{\rho}=\dfrac{(24)(0.12\times10^{-6})}{1.1\times10^{-6}}$ \quad 1M\\$=@l@$ m \quad 1A', l=sf(l)), '1M+1A'),
     P(1, 1, r'若改用截面積為 0.24 mm$^2$ 的鎳鉻線，所需長度是多少？', r'If nichrome wire of cross-sectional area 0.24 mm$^2$ is used instead, what length is needed?',
       fm(r'截面積加倍，長度也要加倍：$@l@$ m \quad 1A', l=sf(2 * l)), fm(r'Doubling the area requires doubling the length: $@l@$ m \quad 1A', l=sf(2 * l)), '1A'),
     P(2, 3, r'若用截面積同為 0.12 mm$^2$ 的銅線，求所需長度，並由此解釋為何發熱線不用銅製造。', r'If copper wire of the same cross-sectional area 0.12 mm$^2$ were used, find the length needed, and hence explain why heating elements are not made of copper.',
       fm(r'$l=\dfrac{(24)(0.12\times10^{-6})}{1.7\times10^{-8}}=@l@$ m \quad 1A\\銅線要長約 @l@ m，太長，不切實際（銅的電阻率太低）。 \quad 1', l=sf(lCu)),
       fm(r'$l=\dfrac{(24)(0.12\times10^{-6})}{1.7\times10^{-8}}=@l@$ m \quad 1A\\About @l@ m of copper wire would be needed, which is far too long to be practical (copper has too low a resistivity). \quad 1', l=sf(lCu)), '1A+1')]))

# SQ3 三條同物料導線（表）
lP, AP, RP = 1.0, 0.20, 2.5
RQ = RP * 3.0 / 1.0
RRr = RP * 0.20 / 0.50
rh3 = RP * AP * 1e-6 / lP
t3z = vtable(['導線', '長度 / m', r'截面積 / mm$^2$', r'電阻 / $\Omega$'], [['P', '1.0', '0.20', '2.5'], ['Q', '3.0', '0.20', '?'], ['R', '1.0', '0.50', '?']], [1.1, 1.8, 2.3, 1.9])
t3e = vtable(['wire', 'length / m', r'area / mm$^2$', r'resistance / $\Omega$'], [['P', '1.0', '0.20', '2.5'], ['Q', '3.0', '0.20', '?'], ['R', '1.0', '0.50', '?']], [1.1, 1.9, 2.1, 2.9])
Q.append(sq(1,
    r'導線 P、Q、R 以同一種合金製成，資料如下表。',
    r'Wires P, Q and R are made of the same alloy. Their data are given in the table.',
    [P(1, 1, r'求 Q 的電阻。', r'Find the resistance of Q.',
       r'$R\propto l$：$R_Q=2.5\times3=7.5$ $\Omega$ \quad 1A', r'$R\propto l$: $R_Q=2.5\times3=7.5$ $\Omega$ \quad 1A', '1A'),
     P(1, 1, r'求 R 的電阻。', r'Find the resistance of R.',
       r'$R\propto\dfrac{1}{A}$：$R_R=2.5\times\dfrac{0.20}{0.50}=1.0$ $\Omega$ \quad 1A', r'$R\propto\dfrac{1}{A}$: $R_R=2.5\times\dfrac{0.20}{0.50}=1.0$ $\Omega$ \quad 1A', '1A'),
     P(2, 2, r'求合金的電阻率。', r'Find the resistivity of the alloy.',
       fm(r'$\rho=\dfrac{RA}{l}=\dfrac{(2.5)(0.20\times10^{-6})}{1.0}$ \quad 1M\\$=@r@$ $\Omega$ m \quad 1A', r=sci(rh3, 2)),
       fm(r'$\rho=\dfrac{RA}{l}=\dfrac{(2.5)(0.20\times10^{-6})}{1.0}$ \quad 1M\\$=@r@$ $\Omega$ m \quad 1A', r=sci(rh3, 2)), '1M+1A')],
    fig_zh=t3z, fig_en=t3e))


# SQ4 設計實驗：R 與長度（圖）
def rulerfig(L):
    lab = {'zh': ('電阻線', '米尺', '鱷魚夾'), 'en': ('resistance wire', 'metre rule', 'crocodile clip')}[L]
    b = r'\draw[line width=1.4pt] (0,2) -- (5,2); \fill (0,2) circle (1.8pt);'
    b += r'\node[above left] at (0,2) {X}; \node[above,inner sep=4pt] at (4.3,2) {%s};' % lab[0]
    b += r'\draw[fill=gray!12] (0,1.45) rectangle (5,1.8);'
    for i in range(11):
        b += r'\draw (%g,1.8) -- (%g,1.65);' % (0.5 * i, 0.5 * i)
    b += r'\node[below] at (4.3,1.45) {\footnotesize %s};' % lab[1]
    b += r'\fill (3,2) circle (1.8pt); \node[above,inner sep=3pt] at (3,2) {C};'
    b += r'\draw[->] (1.6,3.3) node[above] {\footnotesize %s} -- (2.9,2.1);' % lab[2]
    b += r'\draw (3,2) -- (3,3.0) -- (6,3.0) -- (6,0) to[rmeter,t=A] (4,0) to[nos] (2,0) to[battery1] (0.5,0) -- (-0.8,0) -- (-0.8,2) -- (0,2);'
    return C(b, 1.0)


Q.append(sq(1,
    r'一名學生用下圖的裝置研究電阻線 XC 段的電阻 $R$ 怎樣隨長度 $l$ 改變。鱷魚夾 C 可夾在電阻線上不同位置。學生另有一個伏特計。',
    r'A student uses the set-up shown to investigate how the resistance $R$ of section XC of a resistance wire varies with its length $l$. The crocodile clip C can be attached at different points on the wire. The student also has a voltmeter.',
    [P(1, 2, r'伏特計應接在哪兩點之間？', r'Between which two points should the voltmeter be connected?',
       r'X 和 C 之間（與 XC 段並聯） \quad 1', r'Between X and C (in parallel with section XC) \quad 1', '1'),
     P(1, 2, r'說明怎樣由讀數求得 $R$。', r'State how $R$ is found from the readings.',
       r'$R=\dfrac{V}{I}$，即伏特計讀數除以安培計讀數。 \quad 1', r'$R=\dfrac{V}{I}$, i.e. the voltmeter reading divided by the ammeter reading. \quad 1', '1'),
     P(2, 2, r'寫出兩個在實驗中須保持不變的因素。', r'State two factors that must be kept constant in the experiment.',
       r'電阻線的物料／直徑（截面積） \quad 1\\電阻線的温度（例如用小電流、讀數後斷開開關） \quad 1',
       r'material / diameter (cross-sectional area) of the wire \quad 1\\temperature of the wire (e.g. use a small current, switch off after each reading) \quad 1', '1+1'),
     P(1, 2, r'預測 $R$ 對 $l$ 的線圖的形狀。', r'Predict the shape of the graph of $R$ against $l$.',
       r'一條穿過原點的直線（$R\propto l$） \quad 1', r'A straight line through the origin ($R\propto l$) \quad 1', '1')],
    fig_zh=rulerfig('zh'), fig_en=rulerfig('en')))

# SQ5 剪出 1.0 m 一段
l0, R0, Amm = 3.0, 12, 0.20
rh5 = R0 * Amm * 1e-6 / l0
Q.append(sq(1,
    r'一卷均勻合金線長 3.0 m，電阻為 12 $\Omega$，截面積為 0.20 mm$^2$。一名學生從中剪出長 1.0 m 的一段。',
    r'A reel of uniform alloy wire is 3.0 m long, with a resistance of 12 $\Omega$ and a cross-sectional area of 0.20 mm$^2$. A student cuts a 1.0 m piece from it.',
    [P(1, 1, r'求剪出的一段的電阻。', r'Find the resistance of the piece cut off.',
       r'$R\propto l$：$R=12\times\dfrac{1.0}{3.0}=4.0$ $\Omega$ \quad 1A', r'$R\propto l$: $R=12\times\dfrac{1.0}{3.0}=4.0$ $\Omega$ \quad 1A', '1A'),
     P(2, 2, r'求合金的電阻率。', r'Find the resistivity of the alloy.',
       fm(r'$\rho=\dfrac{RA}{l}=\dfrac{(12)(0.20\times10^{-6})}{3.0}$ \quad 1M\\$=@r@$ $\Omega$ m \quad 1A', r=sci(rh5, 2)),
       fm(r'$\rho=\dfrac{RA}{l}=\dfrac{(12)(0.20\times10^{-6})}{3.0}$ \quad 1M\\$=@r@$ $\Omega$ m \quad 1A', r=sci(rh5, 2)), '1M+1A'),
     P(1, 2, r'剪出的一段的電阻率與整卷合金線的電阻率是否相同？試解釋。', r'Is the resistivity of the piece the same as that of the whole reel? Explain.',
       r'相同。電阻率只取決於物料（及温度），與長度無關。 \quad 1', r'Yes. Resistivity depends only on the material (and temperature), not on the length. \quad 1', '1')]))

# SQ6 銅與鋁電纜
l, Amm = 50, 4.0
RCu = 1.7e-8 * l / (Amm * 1e-6)
RAl = 2.8e-8 * l / (Amm * 1e-6)
AAl = Amm * 2.8 / 1.7
Q.append(sq(1,
    r'一條銅電纜和一條鋁電纜都長 50 m，截面積都是 4.0 mm$^2$。銅的電阻率為 $1.7\times10^{-8}$ $\Omega$ m，鋁的電阻率為 $2.8\times10^{-8}$ $\Omega$ m。',
    r'A copper cable and an aluminium cable are both 50 m long, each with a cross-sectional area of 4.0 mm$^2$. The resistivity of copper is $1.7\times10^{-8}$ $\Omega$ m and that of aluminium is $2.8\times10^{-8}$ $\Omega$ m.',
    [P(2, 2, r'求銅電纜的電阻。', r'Find the resistance of the copper cable.',
       fm(r'$R=\dfrac{(1.7\times10^{-8})(50)}{4.0\times10^{-6}}$ \quad 1M\\$=@R@$ $\Omega$ \quad 1A', R=sf(RCu)),
       fm(r'$R=\dfrac{(1.7\times10^{-8})(50)}{4.0\times10^{-6}}$ \quad 1M\\$=@R@$ $\Omega$ \quad 1A', R=sf(RCu)), '1M+1A'),
     P(1, 1, r'求鋁電纜的電阻。', r'Find the resistance of the aluminium cable.',
       fm(r'$R=@R@$ $\Omega$ \quad 1A', R=sf(RAl)), fm(r'$R=@R@$ $\Omega$ \quad 1A', R=sf(RAl)), '1A'),
     P(2, 2, r'若要一條長 50 m 的鋁電纜的電阻與上述銅電纜相同，鋁電纜的截面積應是多少？', r'For a 50 m aluminium cable to have the same resistance as the copper cable above, what should its cross-sectional area be?',
       fm(r'$A\propto\rho$：$A=4.0\times\dfrac{2.8}{1.7}$ \quad 1M\\$=@A@$ mm$^2$ \quad 1A', A=sf(AAl)),
       fm(r'$A\propto\rho$: $A=4.0\times\dfrac{2.8}{1.7}$ \quad 1M\\$=@A@$ mm$^2$ \quad 1A', A=sf(AAl)), '1M+1A')]))

# SQ7 銅接地帶（圖）
l, w, t = 1.2, 25e-3, 2.0e-3
R = 1.7e-8 * l / (w * t)
V = 50 * R
Q.append(sq(1,
    r'變壓房的接地帶是一條長方體銅帶，長 1.2 m，截面闊 25 mm、厚 2.0 mm，如下圖所示（不按比例）。電流沿銅帶的長度方向流動。銅的電阻率為 $1.7\times10^{-8}$ $\Omega$ m。',
    r'The earthing strap in a transformer room is a rectangular copper strip 1.2 m long, with a cross-section 25 mm wide and 2.0 mm thick, as shown (not to scale). The current flows along the length of the strip. The resistivity of copper is $1.7\times10^{-8}$ $\Omega$ m.',
    [P(2, 2, r'求銅帶的電阻。', r'Find the resistance of the strip.',
       fm(r'$A=(25\times10^{-3})(2.0\times10^{-3})=5.0\times10^{-5}$ m$^2$ \quad 1M\\$R=\dfrac{\rho l}{A}=@R@$ $\Omega$ \quad 1A', R=num(R, 3)),
       fm(r'$A=(25\times10^{-3})(2.0\times10^{-3})=5.0\times10^{-5}$ m$^2$ \quad 1M\\$R=\dfrac{\rho l}{A}=@R@$ $\Omega$ \quad 1A', R=num(R, 3)), '1M+1A'),
     P(1, 1, r'發生故障時，有 50 A 的電流流過銅帶。求銅帶兩端的電壓。', r'During a fault, a current of 50 A flows through the strip. Find the voltage across the ends of the strip.',
       fm(r'$V=IR=50\times@R@=@V@$ V \quad 1A', R=num(R, 3), V=num(V, 3)), fm(r'$V=IR=50\times@R@=@V@$ V \quad 1A', R=num(R, 3), V=num(V, 3)), '1A')],
    fig=PIC + cuboid(6.0, 0.5, 1.4, '1.2 m', '2.0 mm', '25 mm') + END))

# SQ8 室温鎢線
l, d, rh = 0.50, 0.050e-3, 5.6e-8
A = pi * (d / 2) ** 2
R = rh * l / A
Q.append(sq(1,
    r'一段鎢線長 0.50 m，直徑為 0.050 mm。室温時鎢的電阻率為 $5.6\times10^{-8}$ $\Omega$ m。',
    r'A piece of tungsten wire is 0.50 m long and 0.050 mm in diameter. At room temperature the resistivity of tungsten is $5.6\times10^{-8}$ $\Omega$ m.',
    [P(2, 2, r'求室温時鎢線的電阻。', r'Find the resistance of the wire at room temperature.',
       fm(r'$A=\pi(0.025\times10^{-3})^2=@A@$ m$^2$ \quad 1M\\$R=\dfrac{\rho l}{A}=@R@$ $\Omega$ \quad 1A', A=sci(A), R=sf(R)),
       fm(r'$A=\pi(0.025\times10^{-3})^2=@A@$ m$^2$ \quad 1M\\$R=\dfrac{\rho l}{A}=@R@$ $\Omega$ \quad 1A', A=sci(A), R=sf(R)), '1M+1A'),
     P(1, 1, r'鎢線通電發熱至很高温度時，電阻變為室温時的 15 倍。假設長度和截面積不變，求此時鎢的電阻率。', r'When the wire is heated to a very high temperature by a current, its resistance becomes 15 times its value at room temperature. Assuming the length and area are unchanged, find the resistivity of tungsten at this temperature.',
       fm(r'$\rho\propto R$：$\rho=15\times5.6\times10^{-8}=@r@$ $\Omega$ m \quad 1A', r=sci(15 * rh, 2)), fm(r'$\rho\propto R$: $\rho=15\times5.6\times10^{-8}=@r@$ $\Omega$ m \quad 1A', r=sci(15 * rh, 2)), '1A'),
     P(1, 2, r'有人說：「鎢線發熱後電阻增大，是因為鎢線變長了。」這說法是否合理？試解釋。', r'Someone says, ‘The resistance of the wire increases when it is hot because the wire becomes longer.’ Is this reasonable? Explain.',
       r'不合理。長度的改變極小，電阻增大主要是因為温度上升令鎢的電阻率增大。 \quad 1', r'No. The change in length is tiny; the increase in resistance is mainly due to the increase in the resistivity of tungsten as its temperature rises. \quad 1', '1')]))

# SQ9 電阻率表（表）
mats9 = [('銀', 'silver', 1.6e-8), ('銅', 'copper', 1.7e-8), ('鋁', 'aluminium', 2.8e-8), ('鎳鉻', 'nichrome', 1.1e-6), ('石墨', 'graphite', 3.5e-5)]
t9z = vtable(['物料', r'電阻率 / $\Omega$ m'], [[m[0], '$%s$' % sci(m[2], 2)] for m in mats9], [1.6, 2.8])
t9e = vtable(['material', r'resistivity / $\Omega$ m'], [[m[1], '$%s$' % sci(m[2], 2)] for m in mats9], [2.2, 3.0])
l, d = 0.10, 2.0e-3
Rg = 3.5e-5 * l / (pi * (d / 2) ** 2)
Q.append(sq(1,
    r'下表列出五種物料在室温時的電阻率。',
    r'The table lists the resistivities of five materials at room temperature.',
    [P(1, 1, r'哪一種物料最適合用來製造發熱線？', r'Which material is most suitable for making a heating element?',
       r'鎳鉻 \quad 1', r'nichrome \quad 1', '1'),
     P(1, 2, r'銀的電阻率最低，但家居電線一般用銅而不用銀。提出一個原因。', r'Silver has the lowest resistivity, but household wiring generally uses copper instead of silver. Suggest one reason.',
       r'銀很昂貴，而銅的電阻率只比銀略高。 \quad 1', r'Silver is very expensive, while copper has a resistivity only slightly higher than silver. \quad 1', '1'),
     P(2, 2, r'一枝石墨棒長 10 cm，直徑為 2.0 mm。求它兩端之間的電阻。', r'A graphite rod is 10 cm long and 2.0 mm in diameter. Find the resistance between its ends.',
       fm(r'$R=\dfrac{\rho l}{A}=\dfrac{(3.5\times10^{-5})(0.10)}{\pi(1.0\times10^{-3})^2}$ \quad 1M\\$=@R@$ $\Omega$ \quad 1A', R=sf(Rg)),
       fm(r'$R=\dfrac{\rho l}{A}=\dfrac{(3.5\times10^{-5})(0.10)}{\pi(1.0\times10^{-3})^2}$ \quad 1M\\$=@R@$ $\Omega$ \quad 1A', R=sf(Rg)), '1M+1A')],
    fig_zh=t9z, fig_en=t9e))

# ---------- 中（15） ----------
# SQ10 R–l 線圖（圖）
d = 0.36e-3
slope = 6.0 / 0.80
A = pi * (d / 2) ** 2
rh10 = slope * A
g10b = graph(0.80, 6, 4, 6, 5, 2, 0.25, r'$l$ / m', r'$R$ / $\Omega$', [([(0, 0), (0.80, 6.0)], 'thick')],
             xt=['0', '0.20', '0.40', '0.60', '0.80'], marks=[(0.20, 1.6), (0.40, 2.9), (0.60, 4.6), (0.80, 5.9)])
Q.append(sq(2,
    r'一名學生量度一條直徑為 0.36 mm 的均勻合金線上不同長度 $l$ 的電阻 $R$，並繪畫下圖的 $R$–$l$ 線圖及最佳擬合直線。',
    r'A student measures the resistance $R$ of different lengths $l$ of a uniform alloy wire of diameter 0.36 mm, and plots the $R$–$l$ graph with the line of best fit shown below.',
    [P(1, 1, r'求最佳擬合直線的斜率。', r'Find the gradient of the line of best fit.',
       r'斜率 $=\dfrac{6.0}{0.80}=7.5$ $\Omega$ m$^{-1}$ \quad 1A', r'Gradient $=\dfrac{6.0}{0.80}=7.5$ $\Omega$ m$^{-1}$ \quad 1A', '1A'),
     P(2, 2, r'求合金的電阻率。', r'Find the resistivity of the alloy.',
       fm(r'斜率 $=\dfrac{\rho}{A}$，$\rho=7.5\times\pi(0.18\times10^{-3})^2$ \quad 1M\\$=@r@$ $\Omega$ m \quad 1A', r=sci(rh10)),
       fm(r'Gradient $=\dfrac{\rho}{A}$, $\rho=7.5\times\pi(0.18\times10^{-3})^2$ \quad 1M\\$=@r@$ $\Omega$ m \quad 1A', r=sci(rh10)), '1M+1A'),
     P(2, 2, r'學生改用同一種合金、直徑為 0.18 mm 的導線重做實驗。求長 0.40 m 的一段的電阻。', r'The student repeats the experiment with a wire of the same alloy but of diameter 0.18 mm. Find the resistance of a 0.40 m length.',
       r'直徑減半，$A$ 變為 $\dfrac{1}{4}$，斜率變為 $4\times7.5=30$ $\Omega$ m$^{-1}$ \quad 1M\\$R=30\times0.40=12$ $\Omega$ \quad 1A',
       r'Halving the diameter makes $A$ $\dfrac{1}{4}$, so the gradient becomes $4\times7.5=30$ $\Omega$ m$^{-1}$ \quad 1M\\$R=30\times0.40=12$ $\Omega$ \quad 1A', '1M+1A')],
    fig=g10b))

# SQ11 拉長
l0, d0, R0 = 1.0, 0.50e-3, 5.6
A0 = pi * (d0 / 2) ** 2
rh11 = R0 * A0 / l0
l1 = 1.25
d1 = d0 * math.sqrt(l0 / l1)
R1 = R0 * (l1 / l0) ** 2
Q.append(sq(2,
    r'一條均勻金屬線長 1.0 m，直徑為 0.50 mm，電阻為 5.6 $\Omega$。',
    r'A uniform metal wire is 1.0 m long, 0.50 mm in diameter and has a resistance of 5.6 $\Omega$.',
    [P(2, 2, r'求金屬的電阻率。', r'Find the resistivity of the metal.',
       fm(r'$\rho=\dfrac{RA}{l}=\dfrac{(5.6)\pi(0.25\times10^{-3})^2}{1.0}$ \quad 1M\\$=@r@$ $\Omega$ m \quad 1A', r=sci(rh11)),
       fm(r'$\rho=\dfrac{RA}{l}=\dfrac{(5.6)\pi(0.25\times10^{-3})^2}{1.0}$ \quad 1M\\$=@r@$ $\Omega$ m \quad 1A', r=sci(rh11)), '1M+1A'),
     P(3, 3, r'把金屬線均勻地拉長至 1.25 m，體積不變。求它的新直徑和新電阻。', r'The wire is stretched uniformly to 1.25 m with its volume unchanged. Find its new diameter and new resistance.',
       fm(r'$A\propto\dfrac{1}{l}$，$d\propto\dfrac{1}{\sqrt{l}}$：$d=0.50\times\sqrt{\dfrac{1.0}{1.25}}=@d@$ mm \quad 1M+1A\\$R\propto\dfrac{l}{A}\propto l^2$：$R=5.6\times1.25^2=@R@$ $\Omega$ \quad 1A', d=sf(d1 * 1e3), R=sf(R1)),
       fm(r'$A\propto\dfrac{1}{l}$, $d\propto\dfrac{1}{\sqrt{l}}$: $d=0.50\times\sqrt{\dfrac{1.0}{1.25}}=@d@$ mm \quad 1M+1A\\$R\propto\dfrac{l}{A}\propto l^2$: $R=5.6\times1.25^2=@R@$ $\Omega$ \quad 1A', d=sf(d1 * 1e3), R=sf(R1)), '1M+1A+1A'),
     P(1, 2, r'解釋為何拉長後金屬的電阻率不變。', r'Explain why the resistivity of the metal is unchanged after stretching.',
       r'電阻率只取決於物料及温度；拉長只改變長度和截面積。 \quad 1', r'Resistivity depends only on the material and temperature; stretching changes only the length and area. \quad 1', '1')]))

# SQ12 凝膠管與可移動電極（圖）
def gelfig(L):
    lab = {'zh': ('固定電極', '可移動電極', '導電凝膠'), 'en': ('fixed electrode', 'movable electrode', 'conducting gel')}[L]
    t = PIC + r'\fill[gray!15] (0,-0.5) rectangle (6,0.5);'
    t += r'\draw[thick] (-0.2,0.6) -- (6.2,0.6) (-0.2,-0.6) -- (6.2,-0.6);'
    t += r'\fill[gray!70] (-0.15,-0.5) rectangle (0,0.5) (3.5,-0.5) rectangle (3.65,0.5);'
    t += r'\draw (-0.07,0) -- (-0.9,0); \fill (-0.9,0) circle (1.6pt);'
    t += r'\draw (3.57,0.5) -- (3.57,1.3) -- (4.4,1.3); \fill (4.4,1.3) circle (1.6pt);'
    t += r'\draw[->] (-0.9,1.3) node[above] {\footnotesize %s} -- (-0.08,0.45);' % lab[0]
    t += r'\draw[->] (5.0,-1.2) node[below] {\footnotesize %s} -- (3.66,-0.4);' % lab[1]
    t += r'\node[above] at (1.9,0.6) {\footnotesize %s};' % lab[2]
    t += r'\draw[<->] (0,-1.0) -- (3.57,-1.0) node[midway,below] {$l$};'
    t += r'\draw[<->] (6.45,-0.5) -- (6.45,0.5) node[midway,right] {1.2 cm};'
    return t + END


d, l, R = 1.2e-2, 0.050, 1800
A = pi * (d / 2) ** 2
rh12 = R * A / l
R8 = R * 8 / 5
R8b = R8 / 4
Q.append(sq(2,
    r'一條內直徑為 1.2 cm 的塑膠管注滿導電凝膠。左端有一個固定電極，另一個電極可沿管移動，兩電極之間的凝膠長度為 $l$，如下圖所示。當 $l=5.0$ cm 時，兩電極之間的電阻為 1.8 k$\Omega$。',
    r'A plastic tube of internal diameter 1.2 cm is filled with a conducting gel. There is a fixed electrode at the left end, and another electrode can slide along the tube. The length of gel between the electrodes is $l$, as shown. When $l=5.0$ cm, the resistance between the electrodes is 1.8 k$\Omega$.',
    [P(2, 2, r'求凝膠的電阻率。', r'Find the resistivity of the gel.',
       fm(r'$\rho=\dfrac{RA}{l}=\dfrac{(1800)\pi(0.60\times10^{-2})^2}{0.050}$ \quad 1M\\$=@r@$ $\Omega$ m \quad 1A', r=sf(rh12)),
       fm(r'$\rho=\dfrac{RA}{l}=\dfrac{(1800)\pi(0.60\times10^{-2})^2}{0.050}$ \quad 1M\\$=@r@$ $\Omega$ m \quad 1A', r=sf(rh12)), '1M+1A'),
     P(1, 1, r'求 $l=8.0$ cm 時兩電極之間的電阻。', r'Find the resistance between the electrodes when $l=8.0$ cm.',
       fm(r'$R\propto l$：$R=1.8\times\dfrac{8.0}{5.0}=@R@$ k$\Omega$ \quad 1A', R=sf(R8 / 1000)), fm(r'$R\propto l$: $R=1.8\times\dfrac{8.0}{5.0}=@R@$ k$\Omega$ \quad 1A', R=sf(R8 / 1000)), '1A'),
     P(2, 2, r'若改用內直徑為 2.4 cm 的管，注入同一種凝膠，$l=8.0$ cm 時的電阻是多少？', r'If a tube of internal diameter 2.4 cm is filled with the same gel instead, what is the resistance when $l=8.0$ cm?',
       fm(r'直徑 2 倍，$A$ 為 4 倍 \quad 1M\\$R=\dfrac{@R@}{4}=@Rb@$ k$\Omega$ \quad 1A', R=sf(R8 / 1000), Rb=sf(R8b / 1000)),
       fm(r'Twice the diameter, so 4 times the area \quad 1M\\$R=\dfrac{@R@}{4}=@Rb@$ k$\Omega$ \quad 1A', R=sf(R8 / 1000), Rb=sf(R8b / 1000)), '1M+1A')],
    fig_zh=gelfig('zh'), fig_en=gelfig('en')))


# SQ13 電路板銅箔線路（圖）
def pcbfig(L):
    lab = {'zh': ('電路板', '銅箔線路'), 'en': ('circuit board', 'copper track')}[L]
    t = PIC + r'\draw[fill=gray!8] (-0.5,-1.0) rectangle (6.5,1.1);'
    t += r'\fill[gray!55] (0,-0.12) rectangle (6,0.12);'
    t += r'\draw[fill=white] (0,0) circle (0.28) (6,0) circle (0.28);'
    t += r'\node[above] at (3,0.15) {%s};' % lab[1]
    t += r'\node[below right,font=\footnotesize] at (-0.5,1.1) {%s};' % lab[0]
    t += r'\draw[<->] (0,-0.6) -- (6,-0.6) node[midway,below] {12 cm};'
    t += r'\draw[<-] (4.6,0.12) -- (4.6,0.65); \draw[<-] (4.6,-0.12) -- (4.6,-0.4); \node[right] at (4.65,0.5) {$w$};'
    return t + END


l, t, Rmax = 0.12, 35e-6, 0.050
wmin = 1.7e-8 * l / (Rmax * t)
Q.append(sq(2,
    r'電路板上一條銅箔線路長 12 cm，厚 35 $\mu$m，闊度為 $w$，如下圖所示（不按比例）。銅的電阻率為 $1.7\times10^{-8}$ $\Omega$ m。設計要求這條線路的電阻不可超過 0.050 $\Omega$。',
    r'A copper track on a circuit board is 12 cm long, 35 $\mu$m thick and of width $w$, as shown (not to scale). The resistivity of copper is $1.7\times10^{-8}$ $\Omega$ m. The design requires the resistance of the track to be no more than 0.050 $\Omega$.',
    [P(2, 3, r'求 $w$ 的最小值。', r'Find the minimum value of $w$.',
       fm(r'$A=wt=\dfrac{\rho l}{R}$，$w=\dfrac{(1.7\times10^{-8})(0.12)}{(0.050)(35\times10^{-6})}$ \quad 1M\\$=@w@$ m（約 @wm@ mm） \quad 1A', w=sci(wmin), wm=sf(wmin * 1e3)),
       fm(r'$A=wt=\dfrac{\rho l}{R}$, $w=\dfrac{(1.7\times10^{-8})(0.12)}{(0.050)(35\times10^{-6})}$ \quad 1M\\$=@w@$ m (about @wm@ mm) \quad 1A', w=sci(wmin), wm=sf(wmin * 1e3)), '1M+1A'),
     P(1, 1, r'若改用厚 70 $\mu$m 的銅箔，$w$ 的最小值是多少？', r'If copper foil 70 $\mu$m thick is used instead, what is the minimum value of $w$?',
       fm(r'厚度加倍，$w$ 可減半：@w@ mm \quad 1A', w=sf(wmin * 1e3 / 2)), fm(r'Doubling the thickness allows $w$ to be halved: @w@ mm \quad 1A', w=sf(wmin * 1e3 / 2)), '1A'),
     P(1, 2, r'線路要較長時，為保持電阻不超過 0.050 $\Omega$，闊度應怎樣改變？試解釋。', r'If the track has to be longer, how should its width change to keep the resistance no more than 0.050 $\Omega$? Explain.',
       r'闊度要按比例增加，因為 $R\propto\dfrac{l}{w}$（厚度不變）。 \quad 1', r'The width must increase in proportion, since $R\propto\dfrac{l}{w}$ (thickness unchanged). \quad 1', '1')],
    fig_zh=pcbfig('zh'), fig_en=pcbfig('en')))

# SQ14 繞線電阻器（圖）
N, D, dw, rh = 150, 2.0e-2, 0.30e-3, 4.4e-7
lw = N * pi * D
A = pi * (dw / 2) ** 2
R14 = rh * lw / A
N50 = 50 / R14 * N
Q.append(sq(2,
    r'一名學生把一條直徑為 0.30 mm 的錳銅線緊密地在一條直徑 2.0 cm 的陶瓷管上繞 150 匝，製成一個電阻器，如下圖所示。錳銅的電阻率為 $4.4\times10^{-7}$ $\Omega$ m。不計引線的長度。',
    r'A student makes a resistor by winding a manganin wire of diameter 0.30 mm tightly for 150 turns on a ceramic tube of diameter 2.0 cm, as shown. The resistivity of manganin is $4.4\times10^{-7}$ $\Omega$ m. Ignore the length of the leads.',
    [P(1, 1, r'求所用錳銅線的長度。', r'Find the length of manganin wire used.',
       fm(r'$l=150\times\pi\times0.020=@l@$ m \quad 1A', l=sf(lw)), fm(r'$l=150\times\pi\times0.020=@l@$ m \quad 1A', l=sf(lw)), '1A'),
     P(2, 2, r'求電阻器的電阻。', r'Find the resistance of the resistor.',
       fm(r'$R=\dfrac{\rho l}{A}=\dfrac{(4.4\times10^{-7})(@l@)}{\pi(0.15\times10^{-3})^2}$ \quad 1M\\$=@R@$ $\Omega$ \quad 1A', l=sf(lw), R=sf(R14)),
       fm(r'$R=\dfrac{\rho l}{A}=\dfrac{(4.4\times10^{-7})(@l@)}{\pi(0.15\times10^{-3})^2}$ \quad 1M\\$=@R@$ $\Omega$ \quad 1A', l=sf(lw), R=sf(R14)), '1M+1A'),
     P(2, 2, r'要製成一個 50 $\Omega$ 的電阻器，應繞多少匝？', r'How many turns are needed to make a 50 $\Omega$ resistor?',
       fm(r'$R\propto N$：$N=150\times\dfrac{50}{@R@}$ \quad 1M\\$\approx@N@$ 匝 \quad 1A', R=sf(R14), N='%d' % round(N50)),
       fm(r'$R\propto N$: $N=150\times\dfrac{50}{@R@}$ \quad 1M\\$\approx@N@$ turns \quad 1A', R=sf(R14), N='%d' % round(N50)), '1M+1A')],
    fig_zh=coilfig('zh', '', '2.0 cm'), fig_en=coilfig('en', '', '2.0 cm')))

# SQ15 碳棒（圖）
d, l, R = 6.0e-3, 0.050, 0.060
A = pi * (d / 2) ** 2
rh15 = R * A / l
RCu15 = 1.7e-8 * l / A
Q.append(sq(2,
    r'一枝均勻碳棒長 5.0 cm，直徑為 6.0 mm，如下圖所示。量得碳棒兩端之間的電阻為 0.060 $\Omega$。銅的電阻率為 $1.7\times10^{-8}$ $\Omega$ m。',
    r'A uniform carbon rod is 5.0 cm long and 6.0 mm in diameter, as shown. The resistance between its ends is 0.060 $\Omega$. The resistivity of copper is $1.7\times10^{-8}$ $\Omega$ m.',
    [P(2, 2, r'求碳的電阻率。', r'Find the resistivity of the carbon.',
       fm(r'$\rho=\dfrac{RA}{l}=\dfrac{(0.060)\pi(3.0\times10^{-3})^2}{0.050}$ \quad 1M\\$=@r@$ $\Omega$ m \quad 1A', r=sci(rh15)),
       fm(r'$\rho=\dfrac{RA}{l}=\dfrac{(0.060)\pi(3.0\times10^{-3})^2}{0.050}$ \quad 1M\\$=@r@$ $\Omega$ m \quad 1A', r=sci(rh15)), '1M+1A'),
     P(2, 2, r'求一枝大小相同的銅棒的電阻，並求碳棒的電阻是銅棒的多少倍。', r'Find the resistance of a copper rod of the same size, and find how many times the resistance of the carbon rod is that of the copper rod.',
       fm(r'$R_{Cu}=\dfrac{(1.7\times10^{-8})(0.050)}{@A@}=@R@$ $\Omega$ \quad 1A\\倍數 $=\dfrac{\rho_C}{\rho_{Cu}}\approx@k@$ \quad 1A', A=sci(A), R=num(RCu15), k=sf(rh15 / 1.7e-8, 2)),
       fm(r'$R_{Cu}=\dfrac{(1.7\times10^{-8})(0.050)}{@A@}=@R@$ $\Omega$ \quad 1A\\Factor $=\dfrac{\rho_C}{\rho_{Cu}}\approx@k@$ \quad 1A', A=sci(A), R=num(RCu15), k=sf(rh15 / 1.7e-8, 2)), '1A+1A'),
     P(1, 2, r'量度碳棒這類電阻很小的物體時，為何要確保鱷魚夾與碳棒接觸良好？', r'When measuring the resistance of an object with very small resistance such as the carbon rod, why must the crocodile clips make good contact with the rod?',
       r'接觸不良會產生接觸電阻，與 0.060 $\Omega$ 相比不可忽略，令量得的電阻偏大。 \quad 1', r'Poor contact introduces a contact resistance which is not negligible compared with 0.060 $\Omega$, making the measured resistance too large. \quad 1', '1')],
    fig=PIC + cyl(0, 0, 3.5, 0.45, None, '5.0 cm', '6.0 mm', fill='gray!45') + END))

# SQ16 兩條導線的電錶讀數（表）
l, d = 0.90, 0.30e-3
A = pi * (d / 2) ** 2
VP, IP, VQ, IQ = 0.60, 0.50, 1.9, 0.30
RP_, RQ_ = VP / IP, VQ / IQ
rP, rQ = RP_ * A / l, RQ_ * A / l
t16z = vtable(['導線', '電壓 / V', '電流 / A'], [['P', '0.60', '0.50'], ['Q', '1.9', '0.30']], [1.2, 1.8, 1.8])
t16e = vtable(['wire', 'voltage / V', 'current / A'], [['P', '0.60', '0.50'], ['Q', '1.9', '0.30']], [1.2, 2.1, 2.0])
Q.append(sq(2,
    r'兩條金屬線 P 和 Q 長度同為 0.90 m，直徑同為 0.30 mm。一名學生逐一把它們接入電路，量得它們兩端的電壓和流過的電流如下表。已知銅、鐵、康銅和鎳鉻的電阻率分別為 $1.7\times10^{-8}$、$1.0\times10^{-7}$、$4.9\times10^{-7}$ 和 $1.1\times10^{-6}$ $\Omega$ m。',
    r'Two metal wires P and Q are both 0.90 m long and 0.30 mm in diameter. A student connects them into a circuit one at a time and measures the voltage across each and the current through each, as shown in the table. The resistivities of copper, iron, constantan and nichrome are $1.7\times10^{-8}$, $1.0\times10^{-7}$, $4.9\times10^{-7}$ and $1.1\times10^{-6}$ $\Omega$ m respectively.',
    [P(2, 2, r'求 P 和 Q 的電阻。', r'Find the resistances of P and Q.',
       fm(r'$R_P=\dfrac{0.60}{0.50}=@a@$ $\Omega$ \quad 1A\\$R_Q=\dfrac{1.9}{0.30}=@b@$ $\Omega$ \quad 1A', a=sf(RP_, 2), b=sf(RQ_, 2)),
       fm(r'$R_P=\dfrac{0.60}{0.50}=@a@$ $\Omega$ \quad 1A\\$R_Q=\dfrac{1.9}{0.30}=@b@$ $\Omega$ \quad 1A', a=sf(RP_, 2), b=sf(RQ_, 2)), '1A+1A'),
     P(2, 3, r'求 P 和 Q 的物料的電阻率。', r'Find the resistivities of the materials of P and Q.',
       fm(r'$A=\pi(0.15\times10^{-3})^2=@A@$ m$^2$，$\rho=\dfrac{RA}{l}$ \quad 1M\\$\rho_P=@p@$ $\Omega$ m，$\rho_Q=@q@$ $\Omega$ m \quad 1A', A=sci(A), p=sci(rP, 2), q=sci(rQ, 2)),
       fm(r'$A=\pi(0.15\times10^{-3})^2=@A@$ m$^2$, $\rho=\dfrac{RA}{l}$ \quad 1M\\$\rho_P=@p@$ $\Omega$ m, $\rho_Q=@q@$ $\Omega$ m \quad 1A', A=sci(A), p=sci(rP, 2), q=sci(rQ, 2)), '1M+1A'),
     P(1, 1, r'P 和 Q 最可能分別以哪種物料製成？', r'What materials are P and Q most likely made of?',
       r'P：鐵；Q：康銅 \quad 1', r'P: iron; Q: constantan \quad 1', '1')],
    fig_zh=t16z, fig_en=t16e))
assert abs(rP - 1.0e-7) / 1e-7 < 0.1 and abs(rQ - 4.9e-7) / 4.9e-7 < 0.1, (rP, rQ)

# SQ17 鋁桿拉成鋁線
l0, d0, d1, rh = 0.50, 9.0e-3, 3.0e-3, 2.8e-8
k = (d0 / d1) ** 2
l1 = l0 * k
R0_ = rh * l0 / (pi * (d0 / 2) ** 2)
R1_ = rh * l1 / (pi * (d1 / 2) ** 2)
Q.append(sq(2,
    r'一條長 0.50 m、直徑 9.0 mm 的鋁桿被均勻地拉成直徑 3.0 mm 的鋁線。鋁的電阻率為 $2.8\times10^{-8}$ $\Omega$ m。假設體積和電阻率不變。',
    r'An aluminium rod 0.50 m long and 9.0 mm in diameter is drawn uniformly into an aluminium wire of diameter 3.0 mm. The resistivity of aluminium is $2.8\times10^{-8}$ $\Omega$ m. Assume the volume and resistivity are unchanged.',
    [P(2, 2, r'求鋁線的長度。', r'Find the length of the aluminium wire.',
       fm(r'截面積變為 $\left(\dfrac{3.0}{9.0}\right)^2=\dfrac{1}{9}$，長度變為 9 倍 \quad 1M\\$l=9\times0.50=@l@$ m \quad 1A', l=sf(l1)),
       fm(r'The area becomes $\left(\dfrac{3.0}{9.0}\right)^2=\dfrac{1}{9}$, so the length becomes 9 times \quad 1M\\$l=9\times0.50=@l@$ m \quad 1A', l=sf(l1)), '1M+1A'),
     P(2, 2, r'求鋁線的電阻。', r'Find the resistance of the aluminium wire.',
       fm(r'$R=\dfrac{(2.8\times10^{-8})(@l@)}{\pi(1.5\times10^{-3})^2}$ \quad 1M\\$=@R@$ $\Omega$ \quad 1A', l=sf(l1), R=num(R1_)),
       fm(r'$R=\dfrac{(2.8\times10^{-8})(@l@)}{\pi(1.5\times10^{-3})^2}$ \quad 1M\\$=@R@$ $\Omega$ \quad 1A', l=sf(l1), R=num(R1_)), '1M+1A'),
     P(1, 1, r'鋁線的電阻是原來鋁桿的多少倍？', r'How many times the resistance of the original rod is the resistance of the wire?',
       r'$9\times9=81$ 倍 \quad 1A', r'$9\times9=81$ times \quad 1A', '1A')]))
assert abs(R1_ / R0_ - 81) < 1e-6

# SQ18 不同直徑的康銅線（表）
ds18 = [0.20, 0.25, 0.30, 0.40]
Rs18 = [15.6, 10.0, 6.9, 3.9]
prod = [r * d ** 2 for r, d in zip(Rs18, ds18)]
pav = sum(prod) / 4
rh18 = pav * 1e-6 * pi / 4 / 1.0
R50 = pav / 0.50 ** 2
t18z = table([('$d$ / mm', ['0.20', '0.25', '0.30', '0.40']), (r'$R$ / $\Omega$', ['15.6', '10.0', '6.9', '3.9'])], hw=1.6, cw=1.3)
Q.append(sq(2,
    r'一名學生量度四條長度同為 1.00 m、但直徑 $d$ 不同的康銅線的電阻 $R$，結果如下表。',
    r'A student measures the resistance $R$ of four constantan wires, each 1.00 m long but of different diameters $d$. The results are shown in the table.',
    [P(2, 3, r'計算每組數據的 $Rd^2$，並由此說明 $R\propto\dfrac{1}{d^2}$。', r'Calculate $Rd^2$ for each set of data, and hence show that $R\propto\dfrac{1}{d^2}$.',
       fm(r'$Rd^2$（$\Omega$ mm$^2$）：@p@ \quad 1M\\數值大致不變，所以 $R\propto\dfrac{1}{d^2}$ \quad 1A', p='、'.join(sf(x, 3) for x in prod)),
       fm(r'$Rd^2$ ($\Omega$ mm$^2$): @p@ \quad 1M\\The values are nearly constant, so $R\propto\dfrac{1}{d^2}$ \quad 1A', p=', '.join(sf(x, 3) for x in prod)), '1M+1A'),
     P(2, 3, r'利用 $Rd^2$ 的平均值，求康銅的電阻率。', r'Using the mean value of $Rd^2$, find the resistivity of constantan.',
       fm(r'$R=\dfrac{4\rho l}{\pi d^2}$，$\rho=\dfrac{\pi(Rd^2)}{4l}=\dfrac{\pi(@p@\times10^{-6})}{4(1.00)}$ \quad 1M\\$=@r@$ $\Omega$ m \quad 1A', p=sf(pav), r=sci(rh18)),
       fm(r'$R=\dfrac{4\rho l}{\pi d^2}$, $\rho=\dfrac{\pi(Rd^2)}{4l}=\dfrac{\pi(@p@\times10^{-6})}{4(1.00)}$ \quad 1M\\$=@r@$ $\Omega$ m \quad 1A', p=sf(pav), r=sci(rh18)), '1M+1A'),
     P(1, 1, r'預測長 1.00 m、直徑 0.50 mm 的康銅線的電阻。', r'Predict the resistance of a constantan wire 1.00 m long and 0.50 mm in diameter.',
       fm(r'$R=\dfrac{@p@}{0.50^2}=@R@$ $\Omega$ \quad 1A', p=sf(pav), R=sf(R50, 2)), fm(r'$R=\dfrac{@p@}{0.50^2}=@R@$ $\Omega$ \quad 1A', p=sf(pav), R=sf(R50, 2)), '1A')],
    fig=t18z))

# SQ19 導電橡膠按鍵
d, t, rh = 4.0e-3, 1.0e-3, 0.30
A = pi * (d / 2) ** 2
R = rh * t / A
t2 = 0.60e-3
A2 = A * t / t2
R2 = rh * t2 / A2
Q.append(sq(2,
    r'遙控器按鍵底部有一粒圓柱形的導電橡膠，直徑為 4.0 mm，厚 1.0 mm。這種橡膠的電阻率為 0.30 $\Omega$ m。電流沿厚度方向（即圓柱的軸）流過橡膠粒。',
    r'Under a key of a remote control there is a cylindrical pad of conducting rubber, 4.0 mm in diameter and 1.0 mm thick. The resistivity of this rubber is 0.30 $\Omega$ m. Current flows through the pad along its thickness (i.e. along the axis of the cylinder).',
    [P(2, 2, r'求橡膠粒兩面之間的電阻。', r'Find the resistance between the two faces of the pad.',
       fm(r'$R=\dfrac{\rho t}{A}=\dfrac{(0.30)(1.0\times10^{-3})}{\pi(2.0\times10^{-3})^2}$ \quad 1M\\$=@R@$ $\Omega$ \quad 1A', R=sf(R)),
       fm(r'$R=\dfrac{\rho t}{A}=\dfrac{(0.30)(1.0\times10^{-3})}{\pi(2.0\times10^{-3})^2}$ \quad 1M\\$=@R@$ $\Omega$ \quad 1A', R=sf(R)), '1M+1A'),
     P(2, 3, r'按下按鍵時，橡膠粒被壓扁至厚 0.60 mm，體積不變，仍為均勻圓柱。求此時的電阻。', r'When the key is pressed, the pad is squashed to a thickness of 0.60 mm with its volume unchanged, remaining a uniform cylinder. Find its resistance now.',
       fm(r'體積不變：$A^{\prime}=A\times\dfrac{1.0}{0.60}$ \quad 1M\\$R^{\prime}=R\times\left(\dfrac{0.60}{1.0}\right)^2=@R@$ $\Omega$ \quad 1A', R=sf(R2)),
       fm(r'Constant volume: $A^{\prime}=A\times\dfrac{1.0}{0.60}$ \quad 1M\\$R^{\prime}=R\times\left(\dfrac{0.60}{1.0}\right)^2=@R@$ $\Omega$ \quad 1A', R=sf(R2)), '1M+1A')]))

# SQ20 四卷導線，製造 10 Ω 電阻器（表）
rolls = [('W', '銅', 'copper', 1.7e-8, 0.10), ('X', '康銅', 'constantan', 4.9e-7, 0.50), ('Y', '鎳鉻', 'nichrome', 1.1e-6, 0.80), ('Z', '錳銅', 'manganin', 4.4e-7, 0.30)]
need = {r[0]: 10 * pi * (r[4] * 1e-3 / 2) ** 2 / r[3] for r in rolls}
short = min(need, key=need.get)
assert short == 'Z', need
t20z = vtable(['線卷', '物料', r'電阻率 / $\Omega$ m', '直徑 / mm'], [[r[0], r[1], '$%s$' % sci(r[3], 2), sf(r[4], 2)] for r in rolls], [1.1, 1.3, 2.4, 1.8])
t20e = vtable(['reel', 'material', r'resistivity / $\Omega$ m', 'diameter / mm'], [[r[0], r[2], '$%s$' % sci(r[3], 2), sf(r[4], 2)] for r in rolls], [1.1, 2.0, 2.8, 2.3])
Q.append(sq(2,
    r'一名技術員要製造一個 10 $\Omega$ 的電阻器。他有下表的四卷導線可供選擇。',
    r'A technician wants to make a 10 $\Omega$ resistor. He can choose from the four reels of wire listed in the table.',
    [P(2, 2, r'求所需線卷 X 的導線長度。', r'Find the length of wire needed from reel X.',
       fm(r'$l=\dfrac{RA}{\rho}=\dfrac{(10)\pi(0.25\times10^{-3})^2}{4.9\times10^{-7}}$ \quad 1M\\$=@l@$ m \quad 1A', l=sf(need['X'])),
       fm(r'$l=\dfrac{RA}{\rho}=\dfrac{(10)\pi(0.25\times10^{-3})^2}{4.9\times10^{-7}}$ \quad 1M\\$=@l@$ m \quad 1A', l=sf(need['X'])), '1M+1A'),
     P(2, 3, r'哪一卷所需的長度最短？列出計算支持你的答案。', r'Which reel requires the shortest length? Show calculations to support your answer.',
       fm(r'W：@W@ m；Y：@Y@ m；Z：@Z@ m（X：@X@ m） \quad 1M\\Z 所需長度最短 \quad 1A', W=sf(need['W']), X=sf(need['X']), Y=sf(need['Y']), Z=sf(need['Z'])),
       fm(r'W: @W@ m; Y: @Y@ m; Z: @Z@ m (X: @X@ m) \quad 1M\\Z requires the shortest length \quad 1A', W=sf(need['W']), X=sf(need['X']), Y=sf(need['Y']), Z=sf(need['Z'])), '1M+1A')],
    fig_zh=t20z, fig_en=t20e))

# SQ21 電圍欄鋼線
l, d, rh = 800, 2.5e-3, 1.6e-7
A = pi * (d / 2) ** 2
R = rh * l / A
dAl = d * math.sqrt(2.8e-8 / rh)
Q.append(sq(2,
    r'農場的電圍欄用一條直徑 2.5 mm 的鋼線圍成，鋼線總長 800 m。鋼的電阻率為 $1.6\times10^{-7}$ $\Omega$ m，鋁的電阻率為 $2.8\times10^{-8}$ $\Omega$ m。',
    r'An electric fence on a farm uses a steel wire of diameter 2.5 mm with a total length of 800 m. The resistivity of steel is $1.6\times10^{-7}$ $\Omega$ m and that of aluminium is $2.8\times10^{-8}$ $\Omega$ m.',
    [P(2, 2, r'求鋼線的電阻。', r'Find the resistance of the steel wire.',
       fm(r'$R=\dfrac{(1.6\times10^{-7})(800)}{\pi(1.25\times10^{-3})^2}$ \quad 1M\\$=@R@$ $\Omega$ \quad 1A', R=sf(R)),
       fm(r'$R=\dfrac{(1.6\times10^{-7})(800)}{\pi(1.25\times10^{-3})^2}$ \quad 1M\\$=@R@$ $\Omega$ \quad 1A', R=sf(R)), '1M+1A'),
     P(2, 3, r'若改用長度相同的鋁線，而電阻與鋼線相同，鋁線的直徑應是多少？', r'If an aluminium wire of the same length is used instead, with the same resistance as the steel wire, what should its diameter be?',
       fm(r'$R$、$l$ 相同，$A\propto\rho$，$d\propto\sqrt{\rho}$ \quad 1M\\$d=2.5\times\sqrt{\dfrac{2.8\times10^{-8}}{1.6\times10^{-7}}}=@d@$ mm \quad 1A', d=sf(dAl * 1e3)),
       fm(r'Same $R$ and $l$, so $A\propto\rho$ and $d\propto\sqrt{\rho}$ \quad 1M\\$d=2.5\times\sqrt{\dfrac{2.8\times10^{-8}}{1.6\times10^{-7}}}=@d@$ mm \quad 1A', d=sf(dAl * 1e3)), '1M+1A')]))

# SQ22 V–I 數據求電阻再求電阻率（表）
Vs = [0.50, 1.00, 1.50, 2.00]
Is = [0.052, 0.101, 0.151, 0.203]
Rs = [v / i for v, i in zip(Vs, Is)]
Rav = sum(Rs) / 4
l, d = 0.600, 0.26e-3
A = pi * (d / 2) ** 2
rh22 = Rav * A / l
t22 = table([('$V$ / V', ['0.50', '1.00', '1.50', '2.00']), ('$I$ / A', ['0.052', '0.101', '0.151', '0.203'])], hw=1.6, cw=1.3)
Q.append(sq(2,
    r'一名學生量度一段長 0.600 m、直徑 0.26 mm 的鎳鉻線兩端的電壓 $V$ 及流過的電流 $I$，結果如下表。每次讀數後，學生都立即斷開開關。',
    r'A student measures the voltage $V$ across and the current $I$ through a piece of nichrome wire 0.600 m long and 0.26 mm in diameter. The results are shown in the table. After each reading, the student switches off immediately.',
    [P(2, 2, r'求每組數據的電阻，並求電阻的平均值。', r'Find the resistance for each set of data, and the mean resistance.',
       fm(r'$R=\dfrac{V}{I}$：@R@ $\Omega$ \quad 1M\\平均值 $=@m@$ $\Omega$ \quad 1A', R='、'.join(sf(x) for x in Rs), m=sf(Rav)),
       fm(r'$R=\dfrac{V}{I}$: @R@ $\Omega$ \quad 1M\\Mean $=@m@$ $\Omega$ \quad 1A', R=', '.join(sf(x) for x in Rs), m=sf(Rav)), '1M+1A'),
     P(2, 2, r'求鎳鉻的電阻率。', r'Find the resistivity of nichrome.',
       fm(r'$\rho=\dfrac{RA}{l}=\dfrac{(@m@)\pi(0.13\times10^{-3})^2}{0.600}$ \quad 1M\\$=@r@$ $\Omega$ m \quad 1A', m=sf(Rav), r=sci(rh22)),
       fm(r'$\rho=\dfrac{RA}{l}=\dfrac{(@m@)\pi(0.13\times10^{-3})^2}{0.600}$ \quad 1M\\$=@r@$ $\Omega$ m \quad 1A', m=sf(Rav), r=sci(rh22)), '1M+1A'),
     P(1, 2, r'為何學生每次讀數後都立即斷開開關？', r'Why does the student switch off immediately after each reading?',
       r'避免電流令鎳鉻線發熱、温度上升而改變電阻率（電阻）。 \quad 1', r'To prevent the current from heating the wire, which would raise its temperature and change its resistivity (resistance). \quad 1', '1')],
    fig=t22))

# SQ23 剪出一段再拉長
R0, l0 = 20, 2.0
k23 = R0 / l0
Rp = k23 * 0.50
Rs23 = Rp * (0.75 / 0.50) ** 2
Q.append(sq(2,
    r'一條長 2.0 m 的均勻電阻線電阻為 20 $\Omega$。',
    r'A uniform resistance wire 2.0 m long has a resistance of 20 $\Omega$.',
    [P(1, 1, r'求電阻線每米的電阻。', r'Find the resistance per metre of the wire.',
       r'$\dfrac{20}{2.0}=10$ $\Omega$ m$^{-1}$ \quad 1A', r'$\dfrac{20}{2.0}=10$ $\Omega$ m$^{-1}$ \quad 1A', '1A'),
     P(1, 1, r'從電阻線剪出長 0.50 m 的一段。求這一段的電阻。', r'A piece 0.50 m long is cut from the wire. Find the resistance of this piece.',
       r'$10\times0.50=5.0$ $\Omega$ \quad 1A', r'$10\times0.50=5.0$ $\Omega$ \quad 1A', '1A'),
     P(2, 3, r'把這一段均勻地拉長至 0.75 m，體積和電阻率不變。求它的新電阻。', r'This piece is then stretched uniformly to 0.75 m, with its volume and resistivity unchanged. Find its new resistance.',
       fm(r'長度變為 1.5 倍，截面積變為 $\dfrac{1}{1.5}$ 倍 \quad 1M\\$R=5.0\times1.5^2=@R@$ $\Omega$ \quad 1A', R=sf(Rs23)),
       fm(r'The length becomes 1.5 times and the area $\dfrac{1}{1.5}$ times \quad 1M\\$R=5.0\times1.5^2=@R@$ $\Omega$ \quad 1A', R=sf(Rs23)), '1M+1A')]))

# SQ24 燈絲長度及匝數
d, rh, R = 0.045e-3, 6.0e-7, 240
A = pi * (d / 2) ** 2
lf = R * A / rh
Dc = 0.20e-3
Nf = lf / (pi * Dc)
Q.append(sq(2,
    r'一個燈泡的鎢絲直徑為 0.045 mm。燈泡正常發光時，鎢絲的電阻為 240 $\Omega$，此時鎢的電阻率為 $6.0\times10^{-7}$ $\Omega$ m。',
    r'The tungsten filament of a lamp has a diameter of 0.045 mm. When the lamp is lit normally, the resistance of the filament is 240 $\Omega$ and the resistivity of tungsten at that temperature is $6.0\times10^{-7}$ $\Omega$ m.',
    [P(2, 2, r'求鎢絲的長度。', r'Find the length of the filament.',
       fm(r'$l=\dfrac{RA}{\rho}=\dfrac{(240)\pi(0.0225\times10^{-3})^2}{6.0\times10^{-7}}$ \quad 1M\\$=@l@$ m \quad 1A', l=sf(lf)),
       fm(r'$l=\dfrac{RA}{\rho}=\dfrac{(240)\pi(0.0225\times10^{-3})^2}{6.0\times10^{-7}}$ \quad 1M\\$=@l@$ m \quad 1A', l=sf(lf)), '1M+1A'),
     P(2, 2, r'鎢絲被繞成直徑 0.20 mm 的緊密線圈。估計線圈的匝數。', r'The filament is wound into a tight coil of diameter 0.20 mm. Estimate the number of turns of the coil.',
       fm(r'每匝長度 $=\pi(0.20\times10^{-3})$ \quad 1M\\$N=\dfrac{@l@}{\pi(0.20\times10^{-3})}\approx@N@$ \quad 1A', l=sf(lf), N='%d' % round(Nf)),
       fm(r'Length per turn $=\pi(0.20\times10^{-3})$ \quad 1M\\$N=\dfrac{@l@}{\pi(0.20\times10^{-3})}\approx@N@$ \quad 1A', l=sf(lf), N='%d' % round(Nf)), '1M+1A'),
     P(1, 2, r'在室温時，鎢絲的電阻比 240 $\Omega$ 大還是小？試解釋。', r'At room temperature, is the resistance of the filament larger or smaller than 240 $\Omega$? Explain.',
       r'較小。室温時鎢的電阻率較低，而鎢絲的長度和截面積差不多不變。 \quad 1', r'Smaller. The resistivity of tungsten is lower at room temperature, while the length and area of the filament are almost unchanged. \quad 1', '1')]))


# ---------- 難（6） ----------
# SQ25 地下電纜故障位置（圖）
def cablefig(L):
    lab = {'zh': ('量度端', '短路處', '電纜（兩條銅芯）'), 'en': ('measuring end', 'short circuit', 'cable (two copper cores)')}[L]
    t = PIC + r'\draw[thick] (0,0.4) -- (8,0.4) (0,-0.4) -- (8,-0.4);'
    t += r'\fill (0,0.4) circle (1.6pt) (0,-0.4) circle (1.6pt);'
    t += r'\draw[thick] (5,0.4) -- (5.2,0.15) -- (4.8,-0.15) -- (5,-0.4);'
    t += r'\draw[->] (5.8,1.2) node[above] {\footnotesize %s} -- (5.1,0.1);' % lab[1]
    t += r'\node[left] at (-0.1,0) {\footnotesize %s};' % lab[0]
    t += r'\node[above] at (2.5,0.4) {\footnotesize %s};' % lab[2]
    t += r'\draw[<->] (0,-0.9) -- (5,-0.9) node[midway,below] {$x$};'
    t += r'\draw[<->] (0,-1.7) -- (8,-1.7) node[midway,below] {2.0 km};'
    t += r'\draw[gray] (5,-0.45) -- (5,-1.1) (8,-0.45) -- (8,-1.9) (0,-0.45) -- (0,-1.9);'
    return t + END


Amm, Lc, Rm = 16, 2000, 1.70
k25 = 1.7e-8 / (Amm * 1e-6)   # Ω/m 一條銅芯
x = Rm / (2 * k25)
Q.append(sq(3,
    r'一條長 2.0 km 的地下電纜有兩條平行的銅芯，每條銅芯的截面積為 16 mm$^2$。電纜在離量度端 $x$ 處損壞，令兩條銅芯在該處接觸而短路，如下圖所示。在量度端量得兩條銅芯之間的電阻為 1.70 $\Omega$。銅的電阻率為 $1.7\times10^{-8}$ $\Omega$ m。假設短路處的接觸電阻可以忽略。',
    r'An underground cable 2.0 km long has two parallel copper cores, each with a cross-sectional area of 16 mm$^2$. The cable is damaged at a distance $x$ from the measuring end, so that the two cores touch and short-circuit there, as shown. At the measuring end, the resistance between the two cores is found to be 1.70 $\Omega$. The resistivity of copper is $1.7\times10^{-8}$ $\Omega$ m. Assume the contact resistance at the fault is negligible.',
    [P(2, 2, r'求一條銅芯每千米的電阻。', r'Find the resistance per kilometre of one core.',
       fm(r'$\dfrac{R}{l}=\dfrac{\rho}{A}=\dfrac{1.7\times10^{-8}}{16\times10^{-6}}$ \quad 1M\\$=@k@$ $\Omega$ m$^{-1}$ $=@kk@$ $\Omega$ km$^{-1}$ \quad 1A', k=sci(k25), kk=sf(k25 * 1000)),
       fm(r'$\dfrac{R}{l}=\dfrac{\rho}{A}=\dfrac{1.7\times10^{-8}}{16\times10^{-6}}$ \quad 1M\\$=@k@$ $\Omega$ m$^{-1}$ $=@kk@$ $\Omega$ km$^{-1}$ \quad 1A', k=sci(k25), kk=sf(k25 * 1000)), '1M+1A'),
     P(3, 3, r'求 $x$。', r'Find $x$.',
       fm(r'電流沿一條銅芯去到短路處，再沿另一條銅芯返回，總長 $2x$ \quad 1M\\$1.70=@kk@\times2x$ \quad 1M\\$x=@x@$ km \quad 1A', kk=sf(k25 * 1000), x=sf(x / 1000)),
       fm(r'The current goes along one core to the fault and returns along the other, a total length $2x$ \quad 1M\\$1.70=@kk@\times2x$ \quad 1M\\$x=@x@$ km \quad 1A', kk=sf(k25 * 1000), x=sf(x / 1000)), '1M+1M+1A'),
     P(1, 2, r'若短路處有不可忽略的接觸電阻，由上述方法求得的 $x$ 會偏大還是偏小？試解釋。', r'If the contact resistance at the fault were not negligible, would the value of $x$ found by this method be too large or too small? Explain.',
       r'偏大。量得的電阻包括接觸電阻，大於兩段銅芯的電阻，按比例算出的長度便會偏大。 \quad 1', r'Too large. The measured resistance would include the contact resistance and be larger than that of the two lengths of core, so the length calculated in proportion would be too large. \quad 1', '1')],
    fig_zh=cablefig('zh'), fig_en=cablefig('en')))


# SQ26 金屬膜電阻器（圖）
def filmfig(L):
    lab = {'zh': ('陶瓷棒', '鎳鉻薄膜（厚度不按比例）', '端帽'), 'en': ('ceramic rod', 'nichrome film (thickness not to scale)', 'end cap')}[L]
    t = PIC + r'\draw[fill=gray!45] (0,-0.62) rectangle (5,0.62);'
    t += r'\draw[fill=gray!10] (0,-0.5) rectangle (5,0.5);'
    t += r'\draw[fill=gray!70] (-0.4,-0.7) rectangle (0,0.7) (5,-0.7) rectangle (5.4,0.7);'
    t += r'\draw (-0.4,0) -- (-1.3,0) (5.4,0) -- (6.3,0);'
    t += r'\node at (2.5,0) {\footnotesize %s};' % lab[0]
    t += r'\draw[->] (3.4,1.35) node[above] {\footnotesize %s} -- (3.0,0.58);' % lab[1]
    t += r'\draw[->] (-0.9,-1.25) node[below] {\footnotesize %s} -- (-0.25,-0.65);' % lab[2]
    t += r'\draw[<->] (0,-1.05) -- (5,-1.05) node[midway,below] {6.0 mm};'
    t += r'\draw[<->] (6.7,-0.62) -- (6.7,0.62) node[midway,right] {2.0 mm};'
    t += r'\draw[gray] (5.4,0.62) -- (6.8,0.62) (5.4,-0.62) -- (6.8,-0.62);'
    return t + END


D, Lr, tf, rh = 2.0e-3, 6.0e-3, 0.10e-6, 1.1e-6
Af = pi * D * tf
R26 = rh * Lr / Af
Q.append(sq(3,
    r'一個金屬膜電阻器由一枝直徑 2.0 mm、長 6.0 mm 的陶瓷棒製成，棒的圓柱面上均勻地鍍了一層厚 0.10 $\mu$m 的鎳鉻薄膜，如下圖所示。電流沿棒的長度方向經薄膜由一個端帽流到另一個端帽。陶瓷不導電。鎳鉻的電阻率為 $1.1\times10^{-6}$ $\Omega$ m。',
    r'A metal-film resistor is made from a ceramic rod 2.0 mm in diameter and 6.0 mm long. The curved surface of the rod is uniformly coated with a nichrome film 0.10 $\mu$m thick, as shown. Current flows through the film along the length of the rod from one end cap to the other. Ceramic does not conduct. The resistivity of nichrome is $1.1\times10^{-6}$ $\Omega$ m.',
    [P(2, 3, r'薄膜的截面可視為一條長度等於棒的圓周、闊度等於薄膜厚度的長方形。求薄膜的截面積。', r'The cross-section of the film can be treated as a rectangle whose length equals the circumference of the rod and whose width equals the film thickness. Find the cross-sectional area of the film.',
       fm(r'$A=\pi D\times t=\pi(2.0\times10^{-3})(0.10\times10^{-6})$ \quad 1M\\$=@A@$ m$^2$ \quad 1A', A=sci(Af)),
       fm(r'$A=\pi D\times t=\pi(2.0\times10^{-3})(0.10\times10^{-6})$ \quad 1M\\$=@A@$ m$^2$ \quad 1A', A=sci(Af)), '1M+1A'),
     P(2, 2, r'求電阻器的電阻。', r'Find the resistance of the resistor.',
       fm(r'$R=\dfrac{\rho l}{A}=\dfrac{(1.1\times10^{-6})(6.0\times10^{-3})}{@A@}$ \quad 1M\\$=@R@$ $\Omega$ \quad 1A', A=sci(Af), R=sf(R26)),
       fm(r'$R=\dfrac{\rho l}{A}=\dfrac{(1.1\times10^{-6})(6.0\times10^{-3})}{@A@}$ \quad 1M\\$=@R@$ $\Omega$ \quad 1A', A=sci(Af), R=sf(R26)), '1M+1A'),
     P(2, 2, r'廠商要用同樣大小的陶瓷棒製造一個 47 $\Omega$ 的電阻器。求所需的薄膜厚度。', r'The manufacturer wants to make a 47 $\Omega$ resistor using a ceramic rod of the same size. Find the film thickness required.',
       fm(r'$R\propto\dfrac{1}{t}$：$t=0.10\times\dfrac{@R@}{47}$ \quad 1M\\$=@t@$ $\mu$m \quad 1A', R=sf(R26), t=sf(0.10 * R26 / 47)),
       fm(r'$R\propto\dfrac{1}{t}$: $t=0.10\times\dfrac{@R@}{47}$ \quad 1M\\$=@t@$ $\mu$m \quad 1A', R=sf(R26), t=sf(0.10 * R26 / 47)), '1M+1A')],
    fig_zh=filmfig('zh'), fig_en=filmfig('en')))


# SQ27 蛇形箔片發熱器（圖）
def zigfig(L):
    lab = {'zh': '康銅箔線路', 'en': 'constantan foil track'}[L]
    t = PIC + r'\draw[fill=gray!6] (-0.6,-0.5) rectangle (6.2,4.0);'
    path = '(-0.2,0)'
    for i in range(8):
        y0, y1 = (0, 3.5) if i % 2 == 0 else (3.5, 0)
        x = 0.4 + i * 0.7
        path += ' -- (%.2f,%.2f) -- (%.2f,%.2f)' % (x, y0, x, y1)
    path += ' -- (5.8,0)'
    t += r'\draw[line width=2.6pt,gray!70] %s;' % path
    t += r'\fill (-0.2,0) circle (2pt) (5.8,0) circle (2pt);'
    t += r'\node[above] at (2.9,4.0) {\footnotesize %s};' % lab
    return t + END


tf, w, Rt, rh = 25e-6, 1.0e-3, 40, 4.9e-7
ltot = Rt * w * tf / rh
lsec = ltot / 8
w2 = 0.50e-3
nsec2 = Rt * w2 * tf / rh / lsec
Q.append(sq(3,
    r'一塊薄片發熱器上有一條蛇形的康銅箔線路，線路厚 25 $\mu$m、闊 1.0 mm，由 8 段等長的直線段組成，如下圖所示（不按比例，轉角部分的長度可忽略）。發熱器需要 40 $\Omega$ 的電阻。康銅的電阻率為 $4.9\times10^{-7}$ $\Omega$ m。',
    r'A thin-film heater has a zigzag constantan foil track 25 $\mu$m thick and 1.0 mm wide, made up of 8 straight sections of equal length, as shown (not to scale; the lengths of the bends can be ignored). The heater needs a resistance of 40 $\Omega$. The resistivity of constantan is $4.9\times10^{-7}$ $\Omega$ m.',
    [P(2, 2, r'求線路的總長度。', r'Find the total length of the track.',
       fm(r'$l=\dfrac{RA}{\rho}=\dfrac{(40)(1.0\times10^{-3})(25\times10^{-6})}{4.9\times10^{-7}}$ \quad 1M\\$=@l@$ m \quad 1A', l=sf(ltot)),
       fm(r'$l=\dfrac{RA}{\rho}=\dfrac{(40)(1.0\times10^{-3})(25\times10^{-6})}{4.9\times10^{-7}}$ \quad 1M\\$=@l@$ m \quad 1A', l=sf(ltot)), '1M+1A'),
     P(1, 1, r'求每段直線段的長度。', r'Find the length of each straight section.',
       fm(r'$\dfrac{@l@}{8}=@s@$ m \quad 1A', l=sf(ltot), s=sf(lsec)), fm(r'$\dfrac{@l@}{8}=@s@$ m \quad 1A', l=sf(ltot), s=sf(lsec)), '1A'),
     P(2, 3, r'若把線路闊度改為 0.50 mm，厚度及每段長度不變，要得到相同電阻需要多少段直線段？試解釋。', r'If the track width is changed to 0.50 mm, with the thickness and the length of each section unchanged, how many straight sections are needed for the same resistance? Explain.',
       fm(r'闊度減半，每米電阻加倍，所需總長度減半 \quad 1M\\需要 @n@ 段 \quad 1A', n='%d' % round(nsec2)),
       fm(r'Halving the width doubles the resistance per metre, so the total length needed halves \quad 1M\\@n@ sections are needed \quad 1A', n='%d' % round(nsec2)), '1M+1A')],
    fig_zh=zigfig('zh'), fig_en=zigfig('en')))
assert abs(nsec2 - 4) < 1e-9

# SQ28 兩種量度直徑的方法
l, R, d1 = 0.500, 3.98, 0.28e-3
rh1 = R * pi * (d1 / 2) ** 2 / l
d2 = 6.0e-3 / 20
rh2 = R * pi * (d2 / 2) ** 2 / l
pct = (rh2 - rh1) / rh1 * 100
Q.append(sq(3,
    r'學生甲和學生乙量度同一條康銅線的電阻率。他們都量得長 0.500 m 的一段康銅線的電阻為 3.98 $\Omega$。學生甲用螺旋測微計量得直徑為 0.28 mm。學生乙把康銅線緊密地在鉛筆上並排繞 20 匝，用米尺量得 20 匝的總闊度為 6.0 mm。',
    r'Students A and B measure the resistivity of the same constantan wire. Both find that a 0.500 m length of the wire has a resistance of 3.98 $\Omega$. Student A measures the diameter as 0.28 mm with a micrometer screw gauge. Student B winds the wire tightly side by side on a pencil for 20 turns and measures the total width of the 20 turns as 6.0 mm with a metre rule.',
    [P(2, 2, r'用學生甲的數據求康銅的電阻率。', r'Using the data of student A, find the resistivity of constantan.',
       fm(r'$\rho=\dfrac{RA}{l}=\dfrac{(3.98)\pi(0.14\times10^{-3})^2}{0.500}$ \quad 1M\\$=@r@$ $\Omega$ m \quad 1A', r=sci(rh1)),
       fm(r'$\rho=\dfrac{RA}{l}=\dfrac{(3.98)\pi(0.14\times10^{-3})^2}{0.500}$ \quad 1M\\$=@r@$ $\Omega$ m \quad 1A', r=sci(rh1)), '1M+1A'),
     P(2, 3, r'學生乙求得的直徑是多少？他求得的電阻率比學生甲的大了百分之幾？', r'What diameter does student B obtain? By what percentage is his value of resistivity larger than that of student A?',
       fm(r'$d=\dfrac{6.0}{20}=0.30$ mm \quad 1A\\$\rho\propto d^2$：$\left[\left(\dfrac{0.30}{0.28}\right)^2-1\right]\times100\%=@p@\%$ \quad 1A', p=sf(pct)),
       fm(r'$d=\dfrac{6.0}{20}=0.30$ mm \quad 1A\\$\rho\propto d^2$: $\left[\left(\dfrac{0.30}{0.28}\right)^2-1\right]\times100\%=@p@\%$ \quad 1A', p=sf(pct)), '1A+1A'),
     P(1, 2, r'為何直徑量度的微小差異會對電阻率造成較大的影響？', r'Why does a small difference in the measured diameter have a larger effect on the resistivity?',
       r'$\rho\propto A\propto d^2$，直徑的百分誤差在計算中被平方，約加倍。 \quad 1', r'$\rho\propto A\propto d^2$, so the percentage error in the diameter is squared in the calculation, roughly doubling it. \quad 1', '1')]))

# SQ29 由電流逆向推算長度
lX, dX, V, IX, dY, IY = 0.60, 0.30e-3, 3.0, 0.50, 0.45e-3, 0.90
RX = V / IX
AX = pi * (dX / 2) ** 2
rh29 = RX * AX / lX
RY = V / IY
lY = RY * pi * (dY / 2) ** 2 / rh29
Q.append(sq(3,
    r'導線 X 和 Y 以同一種合金製成。X 長 0.60 m，直徑為 0.30 mm；Y 的直徑為 0.45 mm，長度未知。把兩者分別接到 3.0 V 的電源（內電阻可忽略不計）時，流經 X 和 Y 的電流分別為 0.50 A 和 0.90 A。',
    r'Wires X and Y are made of the same alloy. X is 0.60 m long and 0.30 mm in diameter; Y is 0.45 mm in diameter, of unknown length. When each is connected in turn to a 3.0 V supply (of negligible internal resistance), the currents through X and Y are 0.50 A and 0.90 A respectively.',
    [P(2, 2, r'求合金的電阻率。', r'Find the resistivity of the alloy.',
       fm(r'$R_X=\dfrac{3.0}{0.50}=6.0$ $\Omega$ \quad 1M\\$\rho=\dfrac{(6.0)\pi(0.15\times10^{-3})^2}{0.60}=@r@$ $\Omega$ m \quad 1A', r=sci(rh29)),
       fm(r'$R_X=\dfrac{3.0}{0.50}=6.0$ $\Omega$ \quad 1M\\$\rho=\dfrac{(6.0)\pi(0.15\times10^{-3})^2}{0.60}=@r@$ $\Omega$ m \quad 1A', r=sci(rh29)), '1M+1A'),
     P(3, 3, r'求 Y 的長度。', r'Find the length of Y.',
       fm(r'$R_Y=\dfrac{3.0}{0.90}=@R@$ $\Omega$ \quad 1A\\$l_Y=\dfrac{R_YA_Y}{\rho}=\dfrac{(@R@)\pi(0.225\times10^{-3})^2}{@r@}$ \quad 1M\\$=@l@$ m \quad 1A', R=sf(RY), r=sci(rh29), l=sf(lY)),
       fm(r'$R_Y=\dfrac{3.0}{0.90}=@R@$ $\Omega$ \quad 1A\\$l_Y=\dfrac{R_YA_Y}{\rho}=\dfrac{(@R@)\pi(0.225\times10^{-3})^2}{@r@}$ \quad 1M\\$=@l@$ m \quad 1A', R=sf(RY), r=sci(rh29), l=sf(lY)), '1A+1M+1A')]))

# SQ30 一定質量的銅造成指定電阻
m, dens, rh, Rt = 5.0e-3, 8900, 1.7e-8, 2.0
Vol = m / dens
l30 = math.sqrt(Rt * Vol / rh)
A30 = Vol / l30
d30 = math.sqrt(4 * A30 / pi)
Q.append(sq(3,
    r'一名技術員要用 5.0 g 銅製成一條電阻為 2.0 $\Omega$ 的均勻銅線。銅的密度為 8900 kg m$^{-3}$，電阻率為 $1.7\times10^{-8}$ $\Omega$ m。',
    r'A technician wants to make a uniform copper wire of resistance 2.0 $\Omega$ from 5.0 g of copper. The density of copper is 8900 kg m$^{-3}$ and its resistivity is $1.7\times10^{-8}$ $\Omega$ m.',
    [P(2, 3, r'設銅線的體積為 $V$。證明銅線的長度 $l$ 滿足 $l^2=\dfrac{RV}{\rho}$，其中 $R$ 為電阻，$\rho$ 為電阻率。', r'Let the volume of the wire be $V$. Show that the length $l$ of the wire satisfies $l^2=\dfrac{RV}{\rho}$, where $R$ is the resistance and $\rho$ is the resistivity.',
       r'$A=\dfrac{V}{l}$ \quad 1M\\$R=\dfrac{\rho l}{A}=\dfrac{\rho l^2}{V}$，所以 $l^2=\dfrac{RV}{\rho}$ \quad 1', r'$A=\dfrac{V}{l}$ \quad 1M\\$R=\dfrac{\rho l}{A}=\dfrac{\rho l^2}{V}$, so $l^2=\dfrac{RV}{\rho}$ \quad 1', '1M+1'),
     P(2, 2, r'求銅線的長度。', r'Find the length of the wire.',
       fm(r'$V=\dfrac{5.0\times10^{-3}}{8900}=@V@$ m$^3$ \quad 1M\\$l=\sqrt{\dfrac{(2.0)(@V@)}{1.7\times10^{-8}}}=@l@$ m \quad 1A', V=sci(Vol), l=sf(l30)),
       fm(r'$V=\dfrac{5.0\times10^{-3}}{8900}=@V@$ m$^3$ \quad 1M\\$l=\sqrt{\dfrac{(2.0)(@V@)}{1.7\times10^{-8}}}=@l@$ m \quad 1A', V=sci(Vol), l=sf(l30)), '1M+1A'),
     P(2, 2, r'求銅線的直徑。', r'Find the diameter of the wire.',
       fm(r'$A=\dfrac{V}{l}=@A@$ m$^2$ \quad 1M\\$d=\sqrt{\dfrac{4A}{\pi}}=@d@$ mm \quad 1A', A=sci(A30), d=sf(d30 * 1e3)),
       fm(r'$A=\dfrac{V}{l}=@A@$ m$^2$ \quad 1M\\$d=\sqrt{\dfrac{4A}{\pi}}=@d@$ mm \quad 1A', A=sci(A30), d=sf(d30 * 1e3)), '1M+1A')]))

# =====================================================================
# S（20）
# =====================================================================
# ---------- 易（6） ----------
l, Amm, rh = 0.30, 0.050, 1.6e-8
R = rh * l / (Amm * 1e-6)
Q.append(S(1, 2, 2,
    r'一條銀線長 0.30 m，截面積為 0.050 mm$^2$。銀的電阻率為 $1.6\times10^{-8}$ $\Omega$ m。求銀線的電阻。',
    r'A silver wire is 0.30 m long and has a cross-sectional area of 0.050 mm$^2$. The resistivity of silver is $1.6\times10^{-8}$ $\Omega$ m. Find the resistance of the wire.',
    fm(r'$R=\dfrac{\rho l}{A}=\dfrac{(1.6\times10^{-8})(0.30)}{0.050\times10^{-6}}$ \quad 1M\\$=@R@$ $\Omega$ \quad 1A', R=sf(R, 2)),
    fm(r'$R=\dfrac{\rho l}{A}=\dfrac{(1.6\times10^{-8})(0.30)}{0.050\times10^{-6}}$ \quad 1M\\$=@R@$ $\Omega$ \quad 1A', R=sf(R, 2))))

Q.append(S(1, 2, 2,
    r'導線 P 和 Q 以相同物料製成。Q 的長度是 P 的 2.4 倍，截面積是 P 的 1.2 倍。P 的電阻為 5.0 $\Omega$。求 Q 的電阻。',
    r'Wires P and Q are made of the same material. The length of Q is 2.4 times that of P, and its cross-sectional area is 1.2 times that of P. The resistance of P is 5.0 $\Omega$. Find the resistance of Q.',
    r'$R\propto\dfrac{l}{A}$ \quad 1M\\$R_Q=5.0\times\dfrac{2.4}{1.2}=10$ $\Omega$ \quad 1A',
    r'$R\propto\dfrac{l}{A}$ \quad 1M\\$R_Q=5.0\times\dfrac{2.4}{1.2}=10$ $\Omega$ \quad 1A'))

l, Amm, R = 0.40, 0.050, 3.92
rh = R * Amm * 1e-6 / l
Q.append(S(1, 2, 2,
    r'一條長 0.40 m、截面積 0.050 mm$^2$ 的金屬線電阻為 3.92 $\Omega$。求這種金屬的電阻率。',
    r'A metal wire 0.40 m long with a cross-sectional area of 0.050 mm$^2$ has a resistance of 3.92 $\Omega$. Find the resistivity of the metal.',
    fm(r'$\rho=\dfrac{RA}{l}=\dfrac{(3.92)(0.050\times10^{-6})}{0.40}$ \quad 1M\\$=@r@$ $\Omega$ m \quad 1A', r=sci(rh)),
    fm(r'$\rho=\dfrac{RA}{l}=\dfrac{(3.92)(0.050\times10^{-6})}{0.40}$ \quad 1M\\$=@r@$ $\Omega$ m \quad 1A', r=sci(rh))))

l, w, t = 0.080, 0.50e-3, 35e-6
R = 1.7e-8 * l / (w * t)
Q.append(S(1, 2, 2,
    r'電路板上一條銅箔線路長 8.0 cm、闊 0.50 mm、厚 35 $\mu$m。銅的電阻率為 $1.7\times10^{-8}$ $\Omega$ m。求這條線路的電阻。',
    r'A copper track on a circuit board is 8.0 cm long, 0.50 mm wide and 35 $\mu$m thick. The resistivity of copper is $1.7\times10^{-8}$ $\Omega$ m. Find the resistance of the track.',
    fm(r'$A=(0.50\times10^{-3})(35\times10^{-6})=@A@$ m$^2$ \quad 1M\\$R=\dfrac{(1.7\times10^{-8})(0.080)}{@A@}=@R@$ $\Omega$ \quad 1A', A=sci(w * t, 3), R=sf(R)),
    fm(r'$A=(0.50\times10^{-3})(35\times10^{-6})=@A@$ m$^2$ \quad 1M\\$R=\dfrac{(1.7\times10^{-8})(0.080)}{@A@}=@R@$ $\Omega$ \quad 1A', A=sci(w * t, 3), R=sf(R))))

Q.append(S(1, 2, 2,
    r'一條均勻銅線的電阻為 1.6 $\Omega$。另一條銅線的長度和直徑都是它的 2 倍。求這條銅線的電阻。',
    r'A uniform copper wire has a resistance of 1.6 $\Omega$. Another copper wire has twice its length and twice its diameter. Find the resistance of this wire.',
    r'$R\propto\dfrac{l}{d^2}$：$R=1.6\times\dfrac{2}{2^2}$ \quad 1M\\$=0.80$ $\Omega$ \quad 1A',
    r'$R\propto\dfrac{l}{d^2}$: $R=1.6\times\dfrac{2}{2^2}$ \quad 1M\\$=0.80$ $\Omega$ \quad 1A'))

Rt, Amm, rh = 3.3, 0.30, 1.1e-6
l = Rt * Amm * 1e-6 / rh
Q.append(S(1, 2, 2,
    r'要用截面積為 0.30 mm$^2$ 的鎳鉻線造一個 3.3 $\Omega$ 的電阻。鎳鉻的電阻率為 $1.1\times10^{-6}$ $\Omega$ m。求所需鎳鉻線的長度。',
    r'A 3.3 $\Omega$ resistance is to be made from nichrome wire of cross-sectional area 0.30 mm$^2$. The resistivity of nichrome is $1.1\times10^{-6}$ $\Omega$ m. Find the length of nichrome wire needed.',
    fm(r'$l=\dfrac{RA}{\rho}=\dfrac{(3.3)(0.30\times10^{-6})}{1.1\times10^{-6}}$ \quad 1M\\$=@l@$ m \quad 1A', l=sf(l, 2)),
    fm(r'$l=\dfrac{RA}{\rho}=\dfrac{(3.3)(0.30\times10^{-6})}{1.1\times10^{-6}}$ \quad 1M\\$=@l@$ m \quad 1A', l=sf(l, 2))))

# ---------- 中（10） ----------
l, R, rh = 0.25, 12.0, 5.6e-8
A = rh * l / R
d = math.sqrt(4 * A / pi)
Q.append(S(2, 3, 3,
    r'一段長 0.25 m 的鎢線在室温時電阻為 12.0 $\Omega$。室温時鎢的電阻率為 $5.6\times10^{-8}$ $\Omega$ m。求鎢線的直徑。',
    r'A piece of tungsten wire 0.25 m long has a resistance of 12.0 $\Omega$ at room temperature. The resistivity of tungsten at room temperature is $5.6\times10^{-8}$ $\Omega$ m. Find the diameter of the wire.',
    fm(r'$A=\dfrac{\rho l}{R}=\dfrac{(5.6\times10^{-8})(0.25)}{12.0}=@A@$ m$^2$ \quad 1M\\$d=\sqrt{\dfrac{4A}{\pi}}$ \quad 1M\\$=@d@$ m（$=@dm@$ mm） \quad 1A', A=sci(A), d=sci(d), dm=sf(d * 1e3)),
    fm(r'$A=\dfrac{\rho l}{R}=\dfrac{(5.6\times10^{-8})(0.25)}{12.0}=@A@$ m$^2$ \quad 1M\\$d=\sqrt{\dfrac{4A}{\pi}}$ \quad 1M\\$=@d@$ m ($=@dm@$ mm) \quad 1A', A=sci(A), d=sci(d), dm=sf(d * 1e3))))

l, A, rh = 1500, 6.4e-3, 1.6e-7
R = rh * l / A
Q.append(S(2, 2, 2,
    r'一條長 1.5 km 的鋼路軌，截面積為 $6.4\times10^{-3}$ m$^2$。鋼的電阻率為 $1.6\times10^{-7}$ $\Omega$ m。求這段路軌沿長度方向的電阻。',
    r'A steel rail 1.5 km long has a cross-sectional area of $6.4\times10^{-3}$ m$^2$. The resistivity of steel is $1.6\times10^{-7}$ $\Omega$ m. Find the resistance of this length of rail along its length.',
    fm(r'$R=\dfrac{\rho l}{A}=\dfrac{(1.6\times10^{-7})(1500)}{6.4\times10^{-3}}$ \quad 1M\\$=@R@$ $\Omega$ \quad 1A', R=num(R)),
    fm(r'$R=\dfrac{\rho l}{A}=\dfrac{(1.6\times10^{-7})(1500)}{6.4\times10^{-3}}$ \quad 1M\\$=@R@$ $\Omega$ \quad 1A', R=num(R))))

l, w, t = 30, 25e-3, 3.0e-3
R = 1.7e-8 * l / (w * t)
Q.append(S(2, 2, 2,
    r'大廈的避雷導體是一條由天台通到地面的銅帶，長 30 m，截面闊 25 mm、厚 3.0 mm。銅的電阻率為 $1.7\times10^{-8}$ $\Omega$ m。求銅帶兩端之間的電阻。',
    r'The lightning conductor of a building is a copper strip running from the roof to the ground. It is 30 m long, with a cross-section 25 mm wide and 3.0 mm thick. The resistivity of copper is $1.7\times10^{-8}$ $\Omega$ m. Find the resistance between the ends of the strip.',
    fm(r'$A=(25\times10^{-3})(3.0\times10^{-3})=7.5\times10^{-5}$ m$^2$ \quad 1M\\$R=\dfrac{(1.7\times10^{-8})(30)}{7.5\times10^{-5}}=@R@$ $\Omega$ \quad 1A', R=num(R)),
    fm(r'$A=(25\times10^{-3})(3.0\times10^{-3})=7.5\times10^{-5}$ m$^2$ \quad 1M\\$R=\dfrac{(1.7\times10^{-8})(30)}{7.5\times10^{-5}}=@R@$ $\Omega$ \quad 1A', R=num(R))))

d, l, rh = 5.0e-3, 0.12, 0.65
R = rh * l / (pi * (d / 2) ** 2)
Q.append(S(2, 2, 2,
    r'一條內直徑 5.0 mm 的玻璃管注滿鹽水，管兩端的電極相距 12 cm。鹽水的電阻率為 0.65 $\Omega$ m。求兩電極之間的電阻。',
    r'A glass tube of internal diameter 5.0 mm is filled with salt water, and the electrodes at the two ends are 12 cm apart. The resistivity of the salt water is 0.65 $\Omega$ m. Find the resistance between the electrodes.',
    fm(r'$R=\dfrac{\rho l}{A}=\dfrac{(0.65)(0.12)}{\pi(2.5\times10^{-3})^2}$ \quad 1M\\$=@R@$ $\Omega$（約 @k@ k$\Omega$） \quad 1A', R=num(R), k=sf(R / 1000)),
    fm(r'$R=\dfrac{\rho l}{A}=\dfrac{(0.65)(0.12)}{\pi(2.5\times10^{-3})^2}$ \quad 1M\\$=@R@$ $\Omega$ (about @k@ k$\Omega$) \quad 1A', R=num(R), k=sf(R / 1000))))

lN, rN, rC = 1.5, 1.1e-6, 4.9e-7
lC = lN * rN / rC
Q.append(S(2, 2, 2,
    r'一個電熱器的發熱線原本是一條長 1.5 m 的鎳鉻線。現把它換成一條直徑相同、電阻也相同的康銅線。鎳鉻和康銅的電阻率分別為 $1.1\times10^{-6}$ $\Omega$ m 和 $4.9\times10^{-7}$ $\Omega$ m。求康銅線的長度。',
    r'The heating element of a heater is originally a nichrome wire 1.5 m long. It is replaced by a constantan wire of the same diameter and the same resistance. The resistivities of nichrome and constantan are $1.1\times10^{-6}$ $\Omega$ m and $4.9\times10^{-7}$ $\Omega$ m respectively. Find the length of the constantan wire.',
    fm(r'$R$、$A$ 相同，$\rho l$ 相同，即 $l\propto\dfrac{1}{\rho}$ \quad 1M\\$l=1.5\times\dfrac{1.1\times10^{-6}}{4.9\times10^{-7}}=@l@$ m \quad 1A', l=sf(lC)),
    fm(r'Same $R$ and $A$, so $\rho l$ is the same, i.e. $l\propto\dfrac{1}{\rho}$ \quad 1M\\$l=1.5\times\dfrac{1.1\times10^{-6}}{4.9\times10^{-7}}=@l@$ m \quad 1A', l=sf(lC))))
assert sf(lC) == '3.37'

w, t, l = 6.0e-3, 0.035e-3, 1.5
R = 1.7e-8 * l / (w * t)
Q.append(S(2, 2, 2,
    r'一名學生用一條長 1.5 m、闊 6.0 mm、厚 0.035 mm 的銅箔膠帶作為模型屋的電線。銅的電阻率為 $1.7\times10^{-8}$ $\Omega$ m。求這條銅箔膠帶的電阻。',
    r'A student uses a strip of copper foil tape 1.5 m long, 6.0 mm wide and 0.035 mm thick as the wiring in a model house. The resistivity of copper is $1.7\times10^{-8}$ $\Omega$ m. Find the resistance of the strip.',
    fm(r'$A=(6.0\times10^{-3})(0.035\times10^{-3})=@A@$ m$^2$ \quad 1M\\$R=\dfrac{(1.7\times10^{-8})(1.5)}{@A@}=@R@$ $\Omega$ \quad 1A', A=sci(w * t, 2), R=sf(R)),
    fm(r'$A=(6.0\times10^{-3})(0.035\times10^{-3})=@A@$ m$^2$ \quad 1M\\$R=\dfrac{(1.7\times10^{-8})(1.5)}{@A@}=@R@$ $\Omega$ \quad 1A', A=sci(w * t, 2), R=sf(R))))

a, rh = 2.0e-2, 3.5e-5
R = rh * a / a ** 2
Q.append(S(2, 2, 2,
    r'一塊石墨立方體的邊長為 2.0 cm。石墨的電阻率為 $3.5\times10^{-5}$ $\Omega$ m。求立方體兩個相對面之間的電阻。',
    r'A graphite cube has sides of 2.0 cm. The resistivity of graphite is $3.5\times10^{-5}$ $\Omega$ m. Find the resistance between two opposite faces of the cube.',
    fm(r'$l=0.020$ m，$A=(0.020)^2=4.0\times10^{-4}$ m$^2$ \quad 1M\\$R=\dfrac{(3.5\times10^{-5})(0.020)}{4.0\times10^{-4}}=@R@$ $\Omega$ \quad 1A', R=num(R)),
    fm(r'$l=0.020$ m, $A=(0.020)^2=4.0\times10^{-4}$ m$^2$ \quad 1M\\$R=\dfrac{(3.5\times10^{-5})(0.020)}{4.0\times10^{-4}}=@R@$ $\Omega$ \quad 1A', R=num(R))))

R0, k = 40, 1.1
Q.append(S(2, 2, 2,
    r'一條電阻為 40 $\Omega$ 的均勻金屬線被均勻地拉長，長度增加 10\%。假設體積和電阻率不變，求它的新電阻。',
    r'A uniform metal wire of resistance 40 $\Omega$ is stretched uniformly so that its length increases by 10\%. Assuming the volume and resistivity are unchanged, find its new resistance.',
    fm(r'$l$ 變為 1.1 倍，$A$ 變為 $\dfrac{1}{1.1}$ 倍，$R\propto l^2$ \quad 1M\\$R=40\times1.1^2=@R@$ $\Omega$ \quad 1A', R=sf(R0 * k ** 2)),
    fm(r'$l$ becomes 1.1 times and $A$ becomes $\dfrac{1}{1.1}$ times, so $R\propto l^2$ \quad 1M\\$R=40\times1.1^2=@R@$ $\Omega$ \quad 1A', R=sf(R0 * k ** 2))))

N, D, dw, rh = 80, 1.2e-2, 0.25e-3, 1.1e-6
lw = N * pi * D
R = rh * lw / (pi * (dw / 2) ** 2)
Q.append(S(2, 3, 3,
    r'一條直徑 0.25 mm 的鎳鉻線在直徑 1.2 cm 的陶瓷管上緊密地繞 80 匝。鎳鉻的電阻率為 $1.1\times10^{-6}$ $\Omega$ m。不計引線，求線圈的電阻。',
    r'A nichrome wire of diameter 0.25 mm is wound tightly for 80 turns on a ceramic tube of diameter 1.2 cm. The resistivity of nichrome is $1.1\times10^{-6}$ $\Omega$ m. Ignoring the leads, find the resistance of the coil.',
    fm(r'$l=80\times\pi\times0.012=@l@$ m \quad 1M\\$A=\pi(0.125\times10^{-3})^2=@A@$ m$^2$ \quad 1M\\$R=\dfrac{\rho l}{A}=@R@$ $\Omega$ \quad 1A', l=sf(lw), A=sci(pi * (dw / 2) ** 2), R=sf(R)),
    fm(r'$l=80\times\pi\times0.012=@l@$ m \quad 1M\\$A=\pi(0.125\times10^{-3})^2=@A@$ m$^2$ \quad 1M\\$R=\dfrac{\rho l}{A}=@R@$ $\Omega$ \quad 1A', l=sf(lw), A=sci(pi * (dw / 2) ** 2), R=sf(R))))

l, d, rh, V = 0.80, 0.25e-3, 1.1e-6, 1.5
R = rh * l / (pi * (d / 2) ** 2)
I = V / R
Q.append(S(2, 3, 3,
    r'一段長 0.80 m、直徑 0.25 mm 的鎳鉻線接到一個 1.5 V 的電池（內電阻可忽略不計）。鎳鉻的電阻率為 $1.1\times10^{-6}$ $\Omega$ m。求流過鎳鉻線的電流。',
    r'A piece of nichrome wire 0.80 m long and 0.25 mm in diameter is connected to a 1.5 V cell (of negligible internal resistance). The resistivity of nichrome is $1.1\times10^{-6}$ $\Omega$ m. Find the current through the wire.',
    fm(r'$R=\dfrac{(1.1\times10^{-6})(0.80)}{\pi(0.125\times10^{-3})^2}$ \quad 1M\\$=@R@$ $\Omega$ \quad 1A\\$I=\dfrac{V}{R}=\dfrac{1.5}{@R@}=@I@$ A \quad 1A', R=sf(R), I=sf(I)),
    fm(r'$R=\dfrac{(1.1\times10^{-6})(0.80)}{\pi(0.125\times10^{-3})^2}$ \quad 1M\\$=@R@$ $\Omega$ \quad 1A\\$I=\dfrac{V}{R}=\dfrac{1.5}{@R@}=@I@$ A \quad 1A', R=sf(R), I=sf(I))))

# ---------- 難（4） ----------
Q.append(S(3, 3, 3,
    r'兩條以同一種金屬製成的均勻導線 P 和 Q 質量相同。Q 的長度是 P 的 1.5 倍。P 的電阻為 4.0 $\Omega$。求 Q 的電阻。',
    r'Two uniform wires P and Q made of the same metal have the same mass. The length of Q is 1.5 times that of P. The resistance of P is 4.0 $\Omega$. Find the resistance of Q.',
    r'質量相同即體積相同，$A_Q=\dfrac{A_P}{1.5}$ \quad 1M\\$R\propto\dfrac{l}{A}$：$R_Q=4.0\times1.5\times1.5$ \quad 1M\\$=9.0$ $\Omega$ \quad 1A',
    r'Same mass means same volume, so $A_Q=\dfrac{A_P}{1.5}$ \quad 1M\\$R\propto\dfrac{l}{A}$: $R_Q=4.0\times1.5\times1.5$ \quad 1M\\$=9.0$ $\Omega$ \quad 1A'))

l0, f = 0.80, 2.25
l1 = l0 * math.sqrt(f)
Q.append(S(3, 3, 3,
    r'一條長 0.80 m 的均勻金屬線被均勻地拉長，直至它的電阻變為原來的 2.25 倍。假設體積和電阻率不變，求金屬線的新長度。',
    r'A uniform metal wire 0.80 m long is stretched uniformly until its resistance becomes 2.25 times the original. Assuming the volume and resistivity are unchanged, find the new length of the wire.',
    fm(r'體積不變，$A\propto\dfrac{1}{l}$，所以 $R\propto l^2$ \quad 1M\\$\left(\dfrac{l}{0.80}\right)^2=2.25$ \quad 1M\\$l=0.80\times1.5=@l@$ m \quad 1A', l=sf(l1)),
    fm(r'Constant volume: $A\propto\dfrac{1}{l}$, so $R\propto l^2$ \quad 1M\\$\left(\dfrac{l}{0.80}\right)^2=2.25$ \quad 1M\\$l=0.80\times1.5=@l@$ m \quad 1A', l=sf(l1))))

dCu, dAg = 8900, 10500
mr = (1.6 / 1.7) * (dAg / dCu)
Q.append(S(3, 3, 3,
    r'一條高級音響喇叭線原本用銅線，現改用長度相同、電阻也相同的銀線。銅的密度為 8900 kg m$^{-3}$，電阻率為 $1.7\times10^{-8}$ $\Omega$ m；銀的密度為 10500 kg m$^{-3}$，電阻率為 $1.6\times10^{-8}$ $\Omega$ m。求銀線的質量與銅線的質量之比。',
    r'A speaker cable in a high-end audio system originally uses copper wire. It is replaced by a silver wire of the same length and the same resistance. Copper has a density of 8900 kg m$^{-3}$ and a resistivity of $1.7\times10^{-8}$ $\Omega$ m; silver has a density of 10500 kg m$^{-3}$ and a resistivity of $1.6\times10^{-8}$ $\Omega$ m. Find the ratio of the mass of the silver wire to that of the copper wire.',
    fm(r'$R$、$l$ 相同，$A\propto\rho$：$\dfrac{A_{Ag}}{A_{Cu}}=\dfrac{1.6}{1.7}$ \quad 1M\\質量 $\propto$ 密度 $\times A$：$\dfrac{m_{Ag}}{m_{Cu}}=\dfrac{1.6}{1.7}\times\dfrac{10500}{8900}$ \quad 1M\\$=@r@$ \quad 1A', r=sf(mr)),
    fm(r'Same $R$ and $l$, so $A\propto\rho$: $\dfrac{A_{Ag}}{A_{Cu}}=\dfrac{1.6}{1.7}$ \quad 1M\\Mass $\propto$ density $\times A$: $\dfrac{m_{Ag}}{m_{Cu}}=\dfrac{1.6}{1.7}\times\dfrac{10500}{8900}$ \quad 1M\\$=@r@$ \quad 1A', r=sf(mr))))
assert sf(mr) == '1.11'

ms, Rs_, Rr = 2.4, 3.5, 84
mreel = ms * Rr / Rs_
Q.append(S(3, 3, 3,
    r'一卷均勻康銅線的總電阻為 84 $\Omega$。從中剪出長 1.00 m 的一段樣本，量得它的電阻為 3.5 $\Omega$，質量為 2.4 g。求剪出樣本前整卷康銅線的長度和質量。',
    r'A reel of uniform constantan wire has a total resistance of 84 $\Omega$. A sample 1.00 m long is cut from it; the sample has a resistance of 3.5 $\Omega$ and a mass of 2.4 g. Find the length and mass of the whole reel before the sample was cut.',
    fm(r'$R\propto l$：整卷長度 $=\dfrac{84}{3.5}\times1.00=@l@$ m \quad 1M+1A\\質量 $\propto l$：$m=@l@\times2.4=@m@$ g \quad 1A', l=sf(Rr / Rs_, 2), m=sf(mreel)),
    fm(r'$R\propto l$: length of reel $=\dfrac{84}{3.5}\times1.00=@l@$ m \quad 1M+1A\\Mass $\propto l$: $m=@l@\times2.4=@m@$ g \quad 1A', l=sf(Rr / Rs_, 2), m=sf(mreel))))


# =====================================================================
def _selfcheck():
    for opts, cor, let in CHECK:
        assert opts['ABCD'.index(let)] == cor, (opts, cor, let)
        assert len(set(opts)) == 4, opts
    kinds = {k: [q for q in Q if q['kind'] == k] for k in ('MC', 'SQ', 'S')}
    assert len(kinds['MC']) == 50 and len(kinds['SQ']) == 30 and len(kinds['S']) == 20, {k: len(v) for k, v in kinds.items()}
    for q in kinds['MC']:
        for k in ('opts', 'opts_zh', 'opts_en'):
            if k in q:
                assert len(set(q[k])) == 4, q[k]
    for q in kinds['SQ']:
        assert 2 <= len(q['parts']) <= 4, q['zh']
        tot = sum(p['marks'] for p in q['parts'])
        assert 2 <= tot <= 8, (tot, q['zh'])
    for q in kinds['S']:
        assert 2 <= q['marks'] <= 3
    n = len(Q)
    dd = [sum(1 for q in Q if q['diff'] == i) / n for i in (1, 2, 3)]
    assert abs(dd[0] - 0.3) < 0.06 and abs(dd[1] - 0.5) < 0.06 and abs(dd[2] - 0.2) < 0.06, dd
    assert max(CNT.values()) - min(CNT.values()) <= 4, CNT
    nfig = sum(1 for q in kinds['SQ'] if any(k in q for k in ('fig', 'fig_zh')) or any('fig' in p for p in q['parts']))
    assert nfig >= 15, nfig


_selfcheck()
