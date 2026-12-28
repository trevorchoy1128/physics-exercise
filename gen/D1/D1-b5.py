# D1 新題（批次 D1-b5）：均勻電場（平行板電場、帶電粒子受力及加速）
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import math
from decimal import Decimal, ROUND_HALF_UP

TOPICS = {'uniform': {'zh': '均勻電場', 'en': 'Uniform electric fields'}}
TP = 'uniform'

e = 1.60e-19
me = 9.11e-31
mp = 1.67e-27
ma = 6.64e-27
g = 9.81


# ---------------- 數字格式（四捨五入） ----------------
def _q(x, d):
    return Decimal(repr(float(x))).quantize(Decimal(1).scaleb(-d), rounding=ROUND_HALF_UP)


def sf(x, n=3):
    """x 取 n 位有效數字，保留尾 0，不用科學記數。"""
    if x == 0:
        return '0'
    x = float('%.12g' % x)
    ex = math.floor(math.log10(abs(x)))
    d = n - 1 - ex
    v = _q(x, d)
    if abs(v) >= Decimal(10) ** (ex + 1):
        d -= 1
        v = _q(x, d)
    return '%.*f' % (max(d, 0), v)


def sci(x, n=3):
    """$a\\times10^{b}$ 的內容（不含 $）。"""
    x = float('%.12g' % x)
    ex = math.floor(math.log10(abs(x)))
    m = _q(x / 10 ** ex, n - 1)
    if abs(m) >= 10:
        ex += 1
        m = _q(x / 10 ** ex, n - 1)
    return r'%s\times10^{%d}' % ('%.*f' % (n - 1, m), ex)


def num(x, n=3):
    """自動：0.01 ≤ |x| < 10000 用普通寫法，否則科學記數。"""
    if x == 0:
        return '0'
    if 1e-2 <= abs(float(sf(x, n))) < 9999.5:
        return sf(x, n)
    return sci(x, n)


def val(x, unit='', n=3):
    s = '$%s$' % num(x, n)
    return s + (' ' + unit if unit else '')


def nopts(c, pool, letter, unit='', n=3):
    """數值選項：正確值 c 放在 letter；選項由小至大排列。pool 為常見錯誤值（排前者優先）。"""
    idx = 'ABCD'.index(letter)
    cs = num(c, n)
    seen = {cs}
    lo, hi = [], []
    for v in pool:
        s = num(v, n)
        if s in seen:
            continue
        seen.add(s)
        (lo if v < c else hi).append(v)
    k = 1
    while len(lo) < idx:
        v = c / (10 ** k); k += 1
        if num(v, n) not in seen:
            seen.add(num(v, n)); lo.append(v)
    k = 1
    while len(hi) < 3 - idx:
        v = c * (10 ** k); k += 1
        if num(v, n) not in seen:
            seen.add(num(v, n)); hi.append(v)
    ch = sorted(lo[:idx]) + [c] + sorted(hi[:3 - idx])
    ch = sorted(ch)
    o = [val(v, unit, n) for v in ch]
    assert o.index(val(c, unit, n)) == idx, (c, pool, letter)
    return o, val(c, unit, n)


O3Z = {'1': '只有 (1)', '2': '只有 (2)', '3': '只有 (3)', '12': '只有 (1) 和 (2)', '13': '只有 (1) 和 (3)',
       '23': '只有 (2) 和 (3)', '123': '(1)、(2) 和 (3)'}
O3E = {'1': '(1) only', '2': '(2) only', '3': '(3) only', '12': '(1) and (2) only', '13': '(1) and (3) only',
       '23': '(2) and (3) only', '123': '(1), (2) and (3)'}


def o3(*keys):
    return ([O3Z[k] for k in keys], [O3E[k] for k in keys])


Q = []


def MC(diff, zh, en, opts, ans, wz, we, chk=None, **kw):
    d = {'kind': 'MC', 'diff': diff, 'topic': TP, 'zh': zh, 'en': en, 'answer': ans, 'why_zh': wz, 'why_en': we}
    if isinstance(opts, tuple):
        d['opts_zh'], d['opts_en'] = opts
    else:
        d['opts'] = opts
    if chk is not None:
        d['_chk'] = chk
    d.update(kw)
    Q.append(d)


def SQ(diff, zh, en, parts, **kw):
    d = {'kind': 'SQ', 'diff': diff, 'topic': TP, 'zh': zh, 'en': en, 'parts': parts}
    d.update(kw)
    Q.append(d)


def P(marks, lines, zh, en, mz, me_, mark, **kw):
    d = {'marks': marks, 'lines': lines, 'zh': zh, 'en': en, 'ms_zh': mz, 'ms_en': me_, 'mark': mark}
    d.update(kw)
    return d


def S(diff, marks, lines, zh, en, az, ae):
    Q.append({'kind': 'S', 'diff': diff, 'topic': TP, 'marks': marks, 'lines': lines, 'zh': zh, 'en': en,
              'ans_zh': az, 'ans_en': ae})


CZ = r'（電子電荷 $=-1.60\times10^{-19}$ C；電子質量 $=9.11\times10^{-31}$ kg）'
CE = r'(Charge of an electron $=-1.60\times10^{-19}$ C; mass of an electron $=9.11\times10^{-31}$ kg)'
PZ = r'（質子電荷 $=+1.60\times10^{-19}$ C；質子質量 $=1.67\times10^{-27}$ kg）'
PE = r'(Charge of a proton $=+1.60\times10^{-19}$ C; mass of a proton $=1.67\times10^{-27}$ kg)'
GZ = r'（$g=9.81$ m s$^{-2}$）'
GE = r'($g=9.81$ m s$^{-2}$)'
EZ = r'（$e=1.60\times10^{-19}$ C）'
EE = r'($e=1.60\times10^{-19}$ C)'
F1 = {'cap_zh': '圖 1', 'cap_en': 'Figure 1'}
U_E = r'V m$^{-1}$'
U_N = r'N C$^{-1}$'
U_A = r'm s$^{-2}$'
U_V = r'm s$^{-1}$'

# ---------------- 圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round,>={Stealth[length=2.2mm]}]'
END = r'\end{tikzpicture}'


def arr(x1, y1, x2, y2, opt='thick'):
    """箭咀在線中間。"""
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    return (r'\draw[%s,-{Stealth[length=2.2mm]}] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, x1, y1, mx, my) +
            r'\draw[%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, mx, my, x2, y2))


def dimv(x, y1, y2, lab, side='left'):
    return (r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (%.3f,%.3f) -- (%.3f,%.3f) node[midway,%s,inner sep=2pt] {%s};'
            % (x, y1, x, y2, side, lab))


def dimh(x1, x2, y, lab, side='above'):
    return (r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (%.3f,%.3f) -- (%.3f,%.3f) node[midway,%s,inner sep=2pt] {%s};'
            % (x1, y, x2, y, side, lab))


def cell_v(x, ym, top_pos=True):
    """直立電池符號（長線為正極），在 x 處的豎直導線上。"""
    yl, ys = (ym + 0.13, ym - 0.13) if top_pos else (ym - 0.13, ym + 0.13)
    s = r'\draw[line width=0.9pt] (%.3f,%.3f) -- (%.3f,%.3f);' % (x - 0.32, yl, x + 0.32, yl)
    s += r'\draw[line width=2.4pt] (%.3f,%.3f) -- (%.3f,%.3f);' % (x - 0.15, ys, x + 0.15, ys)
    s += r'\node[left,inner sep=1pt,font=\footnotesize] at (%.3f,%.3f) {$+$};' % (x - 0.32, yl + (0.12 if top_pos else -0.12))
    s += r'\node[left,inner sep=1pt,font=\footnotesize] at (%.3f,%.3f) {$-$};' % (x - 0.16, ys + (-0.12 if top_pos else 0.12))
    return s, max(yl, ys), min(yl, ys)


def cell_h(xm, y, left_pos=True):
    """橫放電池符號（長線為正極）。"""
    xl, xs = (xm - 0.13, xm + 0.13) if left_pos else (xm + 0.13, xm - 0.13)
    s = r'\draw[line width=0.9pt] (%.3f,%.3f) -- (%.3f,%.3f);' % (xl, y - 0.32, xl, y + 0.32)
    s += r'\draw[line width=2.4pt] (%.3f,%.3f) -- (%.3f,%.3f);' % (xs, y - 0.15, xs, y + 0.15)
    s += r'\node[above,inner sep=1pt,font=\footnotesize] at (%.3f,%.3f) {$+$};' % (xl + (-0.14 if left_pos else 0.14), y + 0.3)
    s += r'\node[above,inner sep=1pt,font=\footnotesize] at (%.3f,%.3f) {$-$};' % (xs + (0.14 if left_pos else -0.14), y + 0.13)
    return s, min(xl, xs), max(xl, xs)


def hplates(W=5.0, H=2.0, top='+', supply=None, sep=None, lines=False, names=None, gap_top=None, gap_bot=None,
            extra='', nlines=6, supply_side='right', bx=1.0):
    """水平放置的兩塊平行板（上、下）。top='+' / '-'；supply：電源標籤（None 不畫電源）。"""
    b = PIC
    lw = 'line width=2.2pt'

    def plate(y, gap):
        if gap is None:
            return r'\draw[%s] (0,%.3f) -- (%.3f,%.3f);' % (lw, y, W, y)
        return r'\draw[%s] (0,%.3f) -- (%.3f,%.3f) (%.3f,%.3f) -- (%.3f,%.3f);' % (lw, y, gap - 0.12, y, gap + 0.12, y, W, y)
    b += plate(H, gap_top) + plate(0, gap_bot)
    if lines:
        for i in range(nlines):
            x = W * (i + 0.5) / nlines
            if top == '+':
                b += arr(x, H - 0.05, x, 0.05, 'thin')
            else:
                b += arr(x, 0.05, x, H - 0.05, 'thin')
    if names:
        b += r'\node[left,inner sep=3pt] at (0,%.3f) {%s};' % (H, names[0])
        b += r'\node[left,inner sep=3pt] at (0,0) {%s};' % names[1]
    if supply is not None:
        xb = W + bx
        s, yt, yb = cell_v(xb, H / 2, top == '+')
        b += r'\draw (%.3f,%.3f) -- (%.3f,%.3f) -- (%.3f,%.3f);' % (W, H, xb, H, xb, yt)
        b += r'\draw (%.3f,%.3f) -- (%.3f,%.3f) -- (%.3f,%.3f);' % (xb, yb, xb, 0, W, 0)
        b += s + r'\node[right,inner sep=4pt] at (%.3f,%.3f) {%s};' % (xb + 0.3, H / 2, supply)
    if sep:
        xs = -0.55 if not names else -0.9
        b += r'\draw[gray] (%.3f,%.3f) -- (0,%.3f) (%.3f,0) -- (0,0);' % (xs - 0.15, H, H, xs - 0.15)
        b += dimv(xs, 0, H, sep)
    return b + extra + END


def vplates(W=4.0, H=3.0, left='+', supply=None, sep=None, lines=False, names=None, gap_left=None, gap_right=None,
            extra='', nlines=5):
    """豎直放置的兩塊平行板（左、右）。電源畫在下方。"""
    b = PIC
    lw = 'line width=2.2pt'

    def plate(x, gap):
        if gap is None:
            return r'\draw[%s] (%.3f,0) -- (%.3f,%.3f);' % (lw, x, x, H)
        return r'\draw[%s] (%.3f,0) -- (%.3f,%.3f) (%.3f,%.3f) -- (%.3f,%.3f);' % (lw, x, x, gap - 0.12, x, gap + 0.12, x, H)
    b += plate(0, gap_left) + plate(W, gap_right)
    if lines:
        for i in range(nlines):
            y = H * (i + 0.5) / nlines
            if left == '+':
                b += arr(0.05, y, W - 0.05, y, 'thin')
            else:
                b += arr(W - 0.05, y, 0.05, y, 'thin')
    if names:
        b += r'\node[above,inner sep=3pt] at (0,%.3f) {%s};' % (H, names[0])
        b += r'\node[above,inner sep=3pt] at (%.3f,%.3f) {%s};' % (W, H, names[1])
    if supply is not None:
        yb = -0.9
        s, xl, xr = cell_h(W / 2, yb, left == '+')
        b += r'\draw (0,0) -- (0,%.3f) -- (%.3f,%.3f);' % (yb, xl, yb)
        b += r'\draw (%.3f,%.3f) -- (%.3f,%.3f) -- (%.3f,0);' % (xr, yb, W, yb, W)
        b += s + r'\node[below,inner sep=5pt] at (%.3f,%.3f) {%s};' % (W / 2, yb - 0.2, supply)
    if sep:
        ys = H + (0.55 if not names else 0.95)
        b += r'\draw[gray] (0,%.3f) -- (0,%.3f) (%.3f,%.3f) -- (%.3f,%.3f);' % (H, ys + 0.15, W, H, W, ys + 0.15)
        b += dimh(0, W, ys, sep)
    return b + extra + END


def dot(x, y, lab, pos='right'):
    return r'\fill (%.3f,%.3f) circle (1.5pt); \node[%s,inner sep=2pt] at (%.3f,%.3f) {%s};' % (x, y, pos, x, y, lab)


def ball(x, y, sign='', r=0.16, lab=None, pos='right'):
    s = r'\draw[fill=white] (%.3f,%.3f) circle (%.3f);' % (x, y, r)
    if sign:
        s += r'\node[font=\scriptsize,inner sep=0pt] at (%.3f,%.3f) {$%s$};' % (x, y, sign)
    if lab:
        s += r'\node[%s,inner sep=3pt] at (%.3f,%.3f) {%s};' % (pos, x + (r if pos == 'right' else -r if pos == 'left' else 0), y, lab)
    return s

# ======================================================================
# MC（50）
# ======================================================================

# M1 E = V/d
E1 = 450 / 0.030
o, c = nopts(E1, [450 / 3.0, 450 * 0.030, 0.030 / 450], 'D', U_E, 3)
MC(1, r'兩塊平行金屬板相距 3.0 cm，連接到一個 450 V 的直流電源。兩板之間（遠離板邊）的電場強度是多少？',
   r'Two parallel metal plates 3.0 cm apart are connected to a 450 V d.c. supply. What is the electric field strength between the plates (away from the edges)?',
   o, 'D', r'$E=\dfrac{V}{d}=\dfrac{450}{0.030}=%s$ V m$^{-1}$。用 3.0（cm 未轉 m）得 150；$V\times d$ 得 13.5；$d/V$ 得 $6.67\times10^{-5}$。' % sci(E1, 3),
   r'$E=\dfrac{V}{d}=\dfrac{450}{0.030}=%s$ V m$^{-1}$. Using 3.0 (cm not changed to m) gives 150; $V\times d$ gives 13.5; $d/V$ gives $6.67\times10^{-5}$.' % sci(E1, 3), c)

# M2 F = qE
F2 = 2.5e-9 * 8.0e3
o, c = nopts(F2, [2.5e-6 * 8.0e3, 2.5e-9 / 8.0e3, 8.0e3 / 2.5e-9, 2.5e-12 * 8.0e3], 'B', 'N', 2)
MC(1, r'在一個均勻電場中，電場強度為 $8.0\times10^{3}$ N C$^{-1}$。一個 $+2.5$ nC 的細小電荷放在電場中。電荷所受的電力是多少？（1 nC $=10^{-9}$ C）',
   r'In a uniform electric field, the electric field strength is $8.0\times10^{3}$ N C$^{-1}$. A small charge of $+2.5$ nC is placed in the field. What is the electric force on the charge? (1 nC $=10^{-9}$ C)',
   o, 'B', r'$F=qE=(2.5\times10^{-9})(8.0\times10^{3})=%s$ N。把 nC 當作 $10^{-6}$ C 得 $2.0\times10^{-2}$ N；$q/E$ 得 $3.1\times10^{-13}$；$E/q$ 得 $3.2\times10^{12}$。' % sci(F2, 2),
   r'$F=qE=(2.5\times10^{-9})(8.0\times10^{3})=%s$ N. Taking nC as $10^{-6}$ C gives $2.0\times10^{-2}$ N; $q/E$ gives $3.1\times10^{-13}$; $E/q$ gives $3.2\times10^{12}$.' % sci(F2, 2), c)

# M3 方向
fig3 = hplates(W=4.6, H=1.8, top='-', supply=r'', extra=ball(2.3, 0.9, '-', lab=None) +
               r'\node[right,inner sep=4pt] at (2.46,0.9) {e$^-$};')
MC(1, r'兩塊水平的平行金屬板連接到一個直流電源，上板接到電源的負極，如圖所示。一粒電子在兩板之間。下列哪一項正確描述兩板之間的電場方向及電子所受電力的方向？（不計重力）',
   r'Two horizontal parallel metal plates are connected to a d.c. supply. The upper plate is connected to the negative terminal, as shown. An electron is between the plates. Which of the following correctly describes the direction of the electric field between the plates and the direction of the electric force on the electron? (Neglect gravity.)',
   ([r'電場向上；電力向上', r'電場向上；電力向下', r'電場向下；電力向上', r'電場向下；電力向下'],
    [r'field upwards; force upwards', r'field upwards; force downwards', r'field downwards; force upwards', r'field downwards; force downwards']),
   'B', r'電場由正極板指向負極板：下板帶正電，上板帶負電，所以電場向上。電子帶負電，所受電力與電場方向相反，即向下（被下面的正極板吸引）。A 誤以為電子受力與電場同向；C、D 弄錯電場方向。',
   r'The field points from the positive plate to the negative plate. The lower plate is positive and the upper plate negative, so the field is upwards. An electron is negative, so the force on it is opposite to the field, i.e. downwards (attracted to the positive lower plate). A wrongly takes the force on an electron along the field; C and D have the field direction wrong.',
   fig=fig3)

# M4 各點 E 相同
fig4 = hplates(W=5.0, H=2.0, top='+', supply=r'', lines=False,
               extra=dot(1.2, 1.65, 'P') + dot(2.6, 1.0, 'Q') + dot(3.9, 0.35, 'R'))
MC(1, r'兩塊水平的平行金屬板連接到一個直流電源，上板帶正電。P 點靠近上板，Q 點在兩板正中，R 點靠近下板，三點都遠離板邊，如圖所示。下列哪一項正確比較三點的電場強度 $E_P$、$E_Q$ 和 $E_R$？',
   r'Two horizontal parallel metal plates are connected to a d.c. supply, with the upper plate positive. Point P is near the upper plate, Q is midway between the plates and R is near the lower plate. All three points are far from the edges, as shown. Which of the following correctly compares the electric field strengths $E_P$, $E_Q$ and $E_R$ at the three points?',
   [r'$E_P>E_Q>E_R$', r'$E_P<E_Q<E_R$', r'$E_Q<E_P=E_R$', r'$E_P=E_Q=E_R$'], 'D',
   r'兩板之間（遠離板邊）是均勻電場，電場線平行而且間距相等，各點的電場強度都等於 $V/d$。A、B 誤以為越接近某一塊板電場越強；C 誤以為正中較弱。',
   r'Between the plates (away from the edges) the field is uniform: the field lines are parallel and evenly spaced, and the field strength is $V/d$ everywhere. A and B wrongly assume the field is stronger near one plate; C wrongly assumes it is weaker in the middle.',
   fig=fig4)

# M5 單位
MC(1, r'下列哪一個單位與電場強度的單位 N C$^{-1}$ 相同？',
   r'Which of the following units is equivalent to N C$^{-1}$, the unit of electric field strength?',
   [r'V m$^{-1}$', r'V m', r'C N$^{-1}$', r'N m C$^{-1}$'], 'A',
   r'平行板之間 $E=\dfrac{V}{d}$，所以電場強度也可用 V m$^{-1}$ 表示（1 V m$^{-1}$ $=1$ N C$^{-1}$）。V m 是把 $V$ 乘以 $d$；C N$^{-1}$ 是倒數；N m C$^{-1}$ 是 $Fd/q$，即功除以電荷，不是電場強度。',
   r'Between parallel plates $E=\dfrac{V}{d}$, so field strength can also be expressed in V m$^{-1}$ (1 V m$^{-1}$ $=1$ N C$^{-1}$). V m multiplies $V$ by $d$; C N$^{-1}$ is the reciprocal; N m C$^{-1}$ is $Fd/q$, i.e. work per unit charge, not field strength.')

# M6 d 由 2 cm 變 6 cm
MC(1, r'一個細小電荷放在兩塊平行金屬板之間（遠離板邊），兩板相距 2.0 cm，所受的電力為 $F$。兩板之間的電壓保持不變，把板距增至 6.0 cm。電荷現在所受的電力是多少？',
   r'A small charge between two parallel metal plates (away from the edges) experiences an electric force $F$ when the plates are 2.0 cm apart. The voltage across the plates is kept constant and the separation is increased to 6.0 cm. What is the electric force on the charge now?',
   [r'$\dfrac{F}{9}$', r'$\dfrac{F}{3}$', r'$3F$', r'$9F$'], 'B',
   r'$F=qE=\dfrac{qV}{d}$。$V$ 不變，$d$ 變為 3 倍，所以 $F$ 變為 $\dfrac{F}{3}$。A 誤用平方反比（點電荷的情況）；C、D 弄錯正比、反比關係。',
   r'$F=qE=\dfrac{qV}{d}$. $V$ is unchanged and $d$ becomes 3 times, so the force becomes $\dfrac{F}{3}$. A wrongly uses an inverse-square law (as for a point charge); C and D get the proportionality the wrong way.')

# M7 α 與質子
MC(1, r'一粒質子放在一個均勻電場中某一點，所受的電力為 $F$。把質子換成一粒 $\alpha$ 粒子（電荷 $=+2e$，質量約為質子的 4 倍），放在同一點。$\alpha$ 粒子所受的電力是多少？',
   r'A proton placed at a point in a uniform electric field experiences an electric force $F$. The proton is replaced by an $\alpha$ particle (charge $=+2e$, mass about 4 times that of a proton) at the same point. What is the electric force on the $\alpha$ particle?',
   [r'$\dfrac{F}{2}$', r'$F$', r'$2F$', r'$4F$'], 'C',
   r'$F=qE$，電力只取決於電荷和電場強度，與質量無關。$\alpha$ 粒子電荷為 $2e$，所以電力為 $2F$。D 誤把質量的 4 倍也計入；B 以為電場相同電力便相同；A 把比例倒轉。',
   r'$F=qE$: the force depends only on the charge and the field strength, not on the mass. The $\alpha$ particle has charge $2e$, so the force is $2F$. D wrongly includes the factor 4 of the mass; B assumes the same field gives the same force; A inverts the ratio.')

# M8 W = qV
W8 = 3.0e-6 * 500
o, c = nopts(W8, [3.0e-6 / 500, 0.5 * W8, 3.0e-6 * 0.5], 'D', 'J', 2)
MC(1, r'一個 $+3.0$ $\mu$C 的細小電荷在兩塊平行金屬板的正極板旁由靜止釋放，移到負極板。兩板連接到一個 500 V 的電源。在這過程中，電場對電荷所作的功是多少？（1 $\mu$C $=10^{-6}$ C）',
   r'A small charge of $+3.0$ $\mu$C is released from rest next to the positive plate of a pair of parallel metal plates and moves to the negative plate. The plates are connected to a 500 V supply. How much work is done on the charge by the electric field during the process? (1 $\mu$C $=10^{-6}$ C)',
   o, 'D', r'$W=Fd=qEd=qV=(3.0\times10^{-6})(500)=%s$ J。$q/V$ 得 $6.0\times10^{-9}$；把電壓當作 0.5（以 kV 計）得 $1.5\times10^{-6}$ J；乘以 $\dfrac{1}{2}$ 得 $7.5\times10^{-4}$ J（電力恆定，不需乘 $\dfrac{1}{2}$）。' % sci(W8, 2),
   r'$W=Fd=qEd=qV=(3.0\times10^{-6})(500)=%s$ J. $q/V$ gives $6.0\times10^{-9}$; using 0.5 (the voltage in kV) gives $1.5\times10^{-6}$ J; multiplying by $\dfrac{1}{2}$ gives $7.5\times10^{-4}$ J (the force is constant, so no factor $\dfrac{1}{2}$).' % sci(W8, 2), c)

# M9 電子由靜止釋放
MC(1, r'在真空中，一粒電子在兩塊平行金屬板之間、靠近負極板的位置由靜止釋放。下列哪一項最能描述電子其後在兩板之間的運動？（不計重力）',
   r'In a vacuum, an electron is released from rest between two parallel metal plates, near the negative plate. Which of the following best describes the subsequent motion of the electron between the plates? (Neglect gravity.)',
   ([r'以勻速度移向正極板', r'以勻加速度移向正極板', r'以遞增的加速度移向正極板', r'以勻加速度移向負極板'],
    [r'moves towards the positive plate with uniform velocity', r'moves towards the positive plate with uniform acceleration',
     r'moves towards the positive plate with increasing acceleration', r'moves towards the negative plate with uniform acceleration']),
   'B', r'均勻電場中電子所受的電力 $F=eE$ 大小及方向不變，指向正極板，所以電子以勻加速度移向正極板。A 忽略了合力不為零；C 誤以為越近正極板電力越大；D 弄錯方向。',
   r'In a uniform field the force on the electron $F=eE$ is constant in size and direction and points towards the positive plate, so the electron accelerates uniformly towards the positive plate. A ignores the non-zero resultant force; C wrongly thinks the force grows near the positive plate; D has the wrong direction.')

# M10 電子動能
K10 = e * 1500
o, c = nopts(K10, [e, 0.5 * K10, 2 * K10, 1500 / e], 'C', 'J', 3)
MC(1, r'在真空中，一粒電子由靜止開始，在兩塊平行金屬板之間被加速，兩板之間的電壓為 1500 V。電子到達另一塊板時的動能是多少？' + EZ,
   r'In a vacuum, an electron starts from rest and is accelerated between two parallel metal plates. The voltage across the plates is 1500 V. What is the kinetic energy of the electron when it reaches the other plate? ' + EE,
   o, 'C', r'電場所作的功 $=eV=(1.60\times10^{-19})(1500)=%s$ J，全部變成電子的動能。A 只寫出電子電荷；B 多乘了 $\dfrac{1}{2}$；D 多乘了 2。' % sci(K10),
   r'Work done by the field $=eV=(1.60\times10^{-19})(1500)=%s$ J, all of which becomes kinetic energy. A is just the electronic charge; B wrongly includes a factor $\dfrac{1}{2}$; D wrongly includes a factor 2.' % sci(K10), c)

# M11 火星塞
V11 = 3.0e6 * 0.70e-3
o, c = nopts(V11, [3.0e6 * 0.70, 3.0e6 * 0.070e-2 * 10, 3.0e6 / 0.70e-3, 0.70e-3 / 3.0e6], 'A', 'V', 2)
MC(1, r'汽車火星塞的兩個電極相距 0.70 mm，可視為一對平行板。當電場強度達到 $3.0\times10^{6}$ V m$^{-1}$ 時，空氣會被擊穿而產生火花。要產生火花，兩電極之間的電壓最少要多大？',
   r'The two electrodes of a car spark plug are 0.70 mm apart and may be treated as a pair of parallel plates. Air breaks down and a spark is produced when the electric field strength reaches $3.0\times10^{6}$ V m$^{-1}$. What is the minimum voltage across the electrodes needed to produce a spark?',
   o, 'A', r'$V=Ed=(3.0\times10^{6})(0.70\times10^{-3})=%s$ V。用 0.70（mm 未轉 m）得 $2.1\times10^{6}$ V；把 mm 當作 cm 得 $2.1\times10^{4}$ V；$E/d$ 得 $4.3\times10^{9}$。' % sf(V11, 2),
   r'$V=Ed=(3.0\times10^{6})(0.70\times10^{-3})=%s$ V. Using 0.70 (mm not changed to m) gives $2.1\times10^{6}$ V; treating mm as cm gives $2.1\times10^{4}$ V; $E/d$ gives $4.3\times10^{9}$.' % sf(V11, 2), c)

# M12 q = F/E
q12 = 6.0e-4 / 1.5e5
o, c = nopts(q12, [6.0e-4 * 1.5e5, 1.5e5 / 6.0e-4, 6.0e-4 / 1.5e6], 'B', 'C', 2)
MC(1, r'一個細小帶電球體在一個電場強度為 $1.5\times10^{5}$ N C$^{-1}$ 的均勻電場中，所受的電力為 $6.0\times10^{-4}$ N。球體所帶電荷的量值是多少？',
   r'A small charged sphere in a uniform electric field of strength $1.5\times10^{5}$ N C$^{-1}$ experiences an electric force of $6.0\times10^{-4}$ N. What is the magnitude of the charge on the sphere?',
   o, 'B', r'$q=\dfrac{F}{E}=\dfrac{6.0\times10^{-4}}{1.5\times10^{5}}=%s$ C。$F\times E$ 得 90；$E/F$ 得 $2.5\times10^{8}$；另一錯誤選項是 10 的冪次計錯。' % sci(q12, 2),
   r'$q=\dfrac{F}{E}=\dfrac{6.0\times10^{-4}}{1.5\times10^{5}}=%s$ C. $F\times E$ gives 90; $E/F$ gives $2.5\times10^{8}$; the remaining wrong option comes from an error in the power of 10.' % sci(q12, 2), c)

# M13 哪個改變令 E 加倍
MC(1, r'兩塊平行金屬板相距 $d$，兩板之間的電壓為 $V$。下列哪一項改變會令兩板之間的電場強度加倍？',
   r'Two parallel metal plates are a distance $d$ apart and the voltage across them is $V$. Which of the following changes would double the electric field strength between the plates?',
   ([r'$V$ 不變，$d$ 加倍', r'$V$ 和 $d$ 都加倍', r'$V$ 和 $d$ 都減半', r'$V$ 不變，$d$ 減半'],
    [r'$V$ unchanged, $d$ doubled', r'$V$ and $d$ both doubled', r'$V$ and $d$ both halved', r'$V$ unchanged, $d$ halved']),
   'D', r'$E=\dfrac{V}{d}$。$V$ 不變、$d$ 減半時 $E$ 加倍。A 令 $E$ 減半；B、C 中 $V/d$ 不變，$E$ 不變。',
   r'$E=\dfrac{V}{d}$. With $V$ unchanged and $d$ halved, $E$ doubles. A halves $E$; in B and C $V/d$ is unchanged, so $E$ is unchanged.')

# M14 帶負電塵粒
fig14 = vplates(W=3.6, H=2.6, left='+', supply='', names=('X', 'Y'),
                extra=ball(1.8, 1.3, '-', lab=None))
MC(1, r'兩塊豎直的平行金屬板 X 和 Y 連接到一個直流電源，X 接到電源的正極，如圖所示。一粒帶負電的塵粒在兩板正中由靜止釋放。不計重力及空氣阻力，塵粒會怎樣移動？',
   r'Two vertical parallel metal plates X and Y are connected to a d.c. supply, with X connected to the positive terminal, as shown. A negatively charged dust particle is released from rest midway between the plates. Neglecting gravity and air resistance, how does the dust particle move?',
   ([r'移向 X', r'移向 Y', r'向上移動', r'保持靜止'], [r'towards X', r'towards Y', r'upwards', r'it stays at rest']),
   'A', r'電場由 X（正）指向 Y（負）。塵粒帶負電，受力與電場方向相反，即指向 X，所以塵粒移向 X（異性相吸）。B 誤以為負電荷沿電場方向受力；D 誤以為在正中合力為零（均勻電場中各點受力相同）。',
   r'The field points from X (positive) to Y (negative). The dust particle is negative, so the force on it is opposite to the field, i.e. towards X (unlike charges attract). B wrongly takes the force on a negative charge along the field; D wrongly thinks the force is zero midway (in a uniform field the force is the same everywhere).',
   fig=fig14)

# M15 電子沿電場方向射入
MC(1, r'在真空中，一粒電子以初速度 $u$ 射入一個均勻電場，初速度的方向與電場方向相同。電子在電場中最初的運動是怎樣的？（不計重力）',
   r'In a vacuum, an electron enters a uniform electric field with an initial velocity $u$ in the same direction as the field. How does the electron move at first in the field? (Neglect gravity.)',
   ([r'以速率 $u$ 沿直線移動', r'沿直線移動並減速', r'沿直線移動並加速', r'偏向一旁，沿曲線移動'],
    [r'moves in a straight line at speed $u$', r'moves in a straight line and slows down', r'moves in a straight line and speeds up', r'is deflected sideways along a curved path']),
   'B', r'電子所受電力與電場方向相反，即與運動方向相反，所以電子沿直線減速（之後會停下並折返）。C 誤以為電子受力與電場同向；D 只有當速度與電場不平行時才會出現；A 忽略了電力。',
   r'The force on the electron is opposite to the field, i.e. opposite to its motion, so it slows down along a straight line (it will later stop and come back). C wrongly takes the force along the field; D only happens when the velocity is not parallel to the field; A ignores the force.')

# M16 油滴電子數
m16, d16, V16 = 3.27e-15, 8.0e-3, 320
q16 = m16 * g * d16 / V16
n16 = q16 / e
assert abs(n16 - 5) < 0.02
MC(2, r'一顆質量為 $3.27\times10^{-15}$ kg 的油滴在兩塊相距 8.0 mm 的水平金屬板之間浮着不動，兩板之間的電壓為 320 V。油滴帶有多少粒過剩電子？' + r'（$g=9.81$ m s$^{-2}$；$e=1.60\times10^{-19}$ C）',
   r'An oil drop of mass $3.27\times10^{-15}$ kg stays at rest between two horizontal metal plates 8.0 mm apart. The voltage across the plates is 320 V. How many excess electrons does the drop carry? ' + r'($g=9.81$ m s$^{-2}$; $e=1.60\times10^{-19}$ C)',
   [r'5', r'50', r'500', r'5000'], 'A',
   r'浮着不動：$qE=mg$，$q=\dfrac{mgd}{V}=\dfrac{(3.27\times10^{-15})(9.81)(8.0\times10^{-3})}{320}=%s$ C；$n=\dfrac{q}{e}=%s\approx5$。用 $d=0.080$ m 得 50；用 $d=0.80$ m 得 500；用 $d=8.0$ m 得 5000（都是 mm 換算錯誤）。' % (sci(q16), sf(n16, 3)),
   r'At rest: $qE=mg$, so $q=\dfrac{mgd}{V}=\dfrac{(3.27\times10^{-15})(9.81)(8.0\times10^{-3})}{320}=%s$ C; $n=\dfrac{q}{e}=%s\approx5$. Using $d=0.080$ m gives 50; $d=0.80$ m gives 500; $d=8.0$ m gives 5000 (all errors in converting mm).' % (sci(q16), sf(n16, 3)))

# M17 電壓增至 1.5 倍
MC(2, r'一顆帶電油滴在兩塊水平金屬板之間浮着不動，兩板之間的電壓為 $V$。把電壓增至 $1.5V$，板距不變。油滴的加速度是多少？（$g$ 為重力加速度；不計空氣阻力）',
   r'A charged oil drop stays at rest between two horizontal metal plates when the voltage across them is $V$. The voltage is increased to $1.5V$ with the separation unchanged. What is the acceleration of the drop? ($g$ is the acceleration due to gravity; neglect air resistance.)',
   ([r'$0.5g$，向上', r'$0.5g$，向下', r'$1.5g$，向上', r'$g$，向上'],
    [r'$0.5g$, upwards', r'$0.5g$, downwards', r'$1.5g$, upwards', r'$g$, upwards']),
   'A', r'原本電力（向上）$=mg$。電壓變為 1.5 倍，電場及電力也變為 1.5 倍，即 $1.5mg$ 向上。合力 $=1.5mg-mg=0.5mg$ 向上，加速度 $=0.5g$ 向上。C 忘記減去重力；B 弄錯方向；D 以為只剩電力 $mg$。',
   r'Originally the upward electric force $=mg$. With 1.5 times the voltage, the field and force become 1.5 times, i.e. $1.5mg$ upwards. Resultant $=1.5mg-mg=0.5mg$ upwards, so acceleration $=0.5g$ upwards. C forgets to subtract the weight; B has the wrong direction; D assumes only the electric force $mg$ acts.')

# M18 電子速率
v18 = math.sqrt(2 * e * 2000 / me)
o, c = nopts(v18, [math.sqrt(e * 2000 / me), 2 * e * 2000 / me, math.sqrt(2 * e * 2000 / mp)], 'C', U_V, 3)
MC(2, r'在真空中，一粒電子由靜止開始，被 2000 V 的電壓加速。電子的最終速率是多少？' + CZ,
   r'In a vacuum, an electron starts from rest and is accelerated through a voltage of 2000 V. What is the final speed of the electron? ' + CE,
   o, 'C', r'$\dfrac{1}{2}mv^2=eV$，$v=\sqrt{\dfrac{2eV}{m}}=\sqrt{\dfrac{2(1.60\times10^{-19})(2000)}{9.11\times10^{-31}}}=%s$ m s$^{-1}$。漏了 2 得 $%s$；誤用質子質量得 $%s$；漏了開方根得 $%s$。' % (sci(v18), sci(math.sqrt(e * 2000 / me)), sci(math.sqrt(2 * e * 2000 / mp)), sci(2 * e * 2000 / me)),
   r'$\dfrac{1}{2}mv^2=eV$, $v=\sqrt{\dfrac{2eV}{m}}=\sqrt{\dfrac{2(1.60\times10^{-19})(2000)}{9.11\times10^{-31}}}=%s$ m s$^{-1}$. Omitting the 2 gives $%s$; using the proton mass gives $%s$; omitting the square root gives $%s$.' % (sci(v18), sci(math.sqrt(e * 2000 / me)), sci(math.sqrt(2 * e * 2000 / mp)), sci(2 * e * 2000 / me)), c)

# M19 質子加速度
E19 = 300 / 0.015
a19 = e * E19 / mp
o, c = nopts(a19, [e * 300 / mp, e * 300 / 1.5 / mp, e * E19 / me], 'C', U_A, 3)
MC(2, r'兩塊平行金屬板相距 1.5 cm，兩板之間的電壓為 300 V。一粒質子在兩板之間（遠離板邊）。質子的加速度量值是多少？（不計重力）' + PZ,
   r'Two parallel metal plates are 1.5 cm apart and the voltage across them is 300 V. A proton is between the plates (away from the edges). What is the magnitude of the acceleration of the proton? (Neglect gravity.) ' + PE,
   o, 'C', r'$E=\dfrac{300}{0.015}=2.0\times10^{4}$ V m$^{-1}$，$a=\dfrac{eE}{m}=\dfrac{(1.60\times10^{-19})(2.0\times10^{4})}{1.67\times10^{-27}}=%s$ m s$^{-2}$。漏除 $d$ 得 $%s$；用 $d=1.5$ 得 $%s$；誤用電子質量得 $%s$。' % (sci(a19), sci(e * 300 / mp), sci(e * 300 / 1.5 / mp), sci(e * E19 / me)),
   r'$E=\dfrac{300}{0.015}=2.0\times10^{4}$ V m$^{-1}$, $a=\dfrac{eE}{m}=\dfrac{(1.60\times10^{-19})(2.0\times10^{4})}{1.67\times10^{-27}}=%s$ m s$^{-2}$. Not dividing by $d$ gives $%s$; using $d=1.5$ gives $%s$; using the electron mass gives $%s$.' % (sci(a19), sci(e * 300 / mp), sci(e * 300 / 1.5 / mp), sci(e * E19 / me)), c)

# M20 加速度比
r20 = mp / me
o, c = nopts(r20, [1, me / mp, r20 ** 2], 'C', '', 3)
MC(2, r'在同一個均勻電場中，一粒電子和一粒質子各自由靜止釋放。電子的加速度量值與質子的加速度量值之比是多少？（不計重力；電子質量 $=9.11\times10^{-31}$ kg；質子質量 $=1.67\times10^{-27}$ kg）',
   r'An electron and a proton are each released from rest in the same uniform electric field. What is the ratio of the magnitude of the acceleration of the electron to that of the proton? (Neglect gravity; mass of an electron $=9.11\times10^{-31}$ kg; mass of a proton $=1.67\times10^{-27}$ kg)',
   o, 'C', r'兩者電荷量值相同，所受電力 $eE$ 相同。$a=\dfrac{eE}{m}$，所以 $\dfrac{a_e}{a_p}=\dfrac{m_p}{m_e}=\dfrac{1.67\times10^{-27}}{9.11\times10^{-31}}=%s$。1 誤以為力相同加速度便相同；$5.46\times10^{-4}$ 把比例倒轉；$3.36\times10^{6}$ 多了平方。' % sci(r20),
   r'Both have the same magnitude of charge, so the force $eE$ is the same. $a=\dfrac{eE}{m}$, so $\dfrac{a_e}{a_p}=\dfrac{m_p}{m_e}=\dfrac{1.67\times10^{-27}}{9.11\times10^{-31}}=%s$. 1 assumes the same force gives the same acceleration; $5.46\times10^{-4}$ inverts the ratio; $3.36\times10^{6}$ wrongly squares it.' % sci(r20), c)

# M21 兩組板
MC(2, r'平行板 X 的電壓為 $V$，板距為 $d$；平行板 Y 的電壓為 $2V$，板距為 $4d$。把相同的細小電荷分別放在 X 和 Y 之間（遠離板邊）。電荷在 X 中所受的電力 $F_X$ 與在 Y 中所受的電力 $F_Y$ 之比 $F_X:F_Y$ 是多少？',
   r'Parallel plates X have a voltage $V$ across them and a separation $d$; parallel plates Y have a voltage $2V$ and a separation $4d$. Identical small charges are placed between X and between Y (away from the edges). What is the ratio $F_X:F_Y$ of the electric forces on the charge in X and in Y?',
   [r'$1:2$', r'$1:8$', r'$8:1$', r'$2:1$'], 'D',
   r'$E_X=\dfrac{V}{d}$，$E_Y=\dfrac{2V}{4d}=\dfrac{V}{2d}$。$F=qE$，所以 $F_X:F_Y=E_X:E_Y=2:1$。A 把比例倒轉；B、C 誤把 $V$ 和 $d$ 的比相乘。',
   r'$E_X=\dfrac{V}{d}$, $E_Y=\dfrac{2V}{4d}=\dfrac{V}{2d}$. $F=qE$, so $F_X:F_Y=E_X:E_Y=2:1$. A inverts the ratio; B and C wrongly multiply the ratios of $V$ and $d$.')

# M22 電子束判斷
fig22 = hplates(W=4.6, H=1.8, top='+', supply='', extra=arr(-1.6, 0.9, 0, 0.9) + r'\node[above,inner sep=3pt] at (-0.8,0.9) {e$^-$};')
MC(2, r'在真空中，一束電子水平射入兩塊水平的平行金屬板之間，上板帶正電，如圖所示。不計重力。以下哪些有關電子在兩板之間運動的陳述是正確的？\\(1) 電子的路徑向上板彎曲。\\(2) 電子速度的水平分量保持不變。\\(3) 電子的速率增加。',
   r'In a vacuum, a beam of electrons enters horizontally between two horizontal parallel metal plates. The upper plate is positive, as shown. Neglect gravity. Which of the following statements about the motion of the electrons between the plates is/are correct?\\(1) The path of the electrons bends towards the upper plate.\\(2) The horizontal component of the velocity of the electrons stays constant.\\(3) The speed of the electrons increases.',
   o3('12', '13', '23', '123'), 'D',
   r'(1) 對：電子受向上（指向正極板）的恆定電力，路徑向上彎（拋物線）。(2) 對：電力垂直於板，沒有水平分量。(3) 對：電力有沿運動方向的分量（速度向上分量增加），電場對電子作正功，速率增加。',
   r'(1) Correct: there is a constant upward force (towards the positive plate), so the path bends upwards (a parabola). (2) Correct: the force is perpendicular to the plates and has no horizontal component. (3) Correct: the vertical velocity component grows, the field does positive work on the electrons, so the speed increases.',
   fig=fig22)

# M23 吊球判斷
MC(2, r'一個細小帶電球體用絕緣線吊在兩塊豎直的平行金屬板 X 和 Y 之間（遠離板邊）。接通電源後，球體平衡時，絕緣線偏向 X。以下哪些陳述是正確的？\\(1) 若球體帶正電，X 接到電源的負極。\\(2) 增加兩板之間的電壓，絕緣線與豎直方向所成的角會增大。\\(3) 把兩板一同向左移，令球體較接近 X（電壓及板距不變，球體仍遠離板邊），絕緣線與豎直方向所成的角會增大。',
   r'A small charged sphere hangs on an insulating thread between two vertical parallel metal plates X and Y (away from the edges). When the supply is switched on, the thread is deflected towards X in equilibrium. Which of the following statements is/are correct?\\(1) If the sphere is positive, X is connected to the negative terminal.\\(2) Increasing the voltage across the plates increases the angle between the thread and the vertical.\\(3) Moving both plates to the left so that the sphere is nearer X (voltage and separation unchanged, sphere still away from the edges) increases the angle between the thread and the vertical.',
   o3('12', '13', '23', '123'), 'A',
   r'(1) 對：正電荷被吸向負極板。(2) 對：$E=V/d$ 增大，電力 $qE$ 增大，$\tan\theta=\dfrac{qE}{mg}$ 增大。(3) 錯：兩板之間是均勻電場，球體在任何位置所受電力相同，角度不變。',
   r'(1) Correct: a positive charge is attracted to the negative plate. (2) Correct: $E=V/d$ increases, so the force $qE$ and $\tan\theta=\dfrac{qE}{mg}$ increase. (3) Incorrect: the field between the plates is uniform, so the force is the same at any position and the angle is unchanged.')

# M24 閃電：還要增加多少電壓
E24b, h24, V24 = 3.0e6, 1500, 3.6e9
dV24 = E24b * h24 - V24
o, c = nopts(dV24, [E24b * h24, E24b * 1.5, E24b * h24 + V24], 'B', 'V', 2)
MC(2, r'一塊雷暴雲的底部離平坦地面 1.5 km，雲底與地面之間的電壓為 $3.6\times10^{9}$ V。視雲底與地面為一對平行板。空氣在電場強度達到 $3.0\times10^{6}$ V m$^{-1}$ 時被擊穿。雲底與地面之間的電壓最少要再增加多少，空氣才會被擊穿？',
   r'The base of a thundercloud is 1.5 km above flat ground and the voltage between the cloud base and the ground is $3.6\times10^{9}$ V. Treat the cloud base and the ground as a pair of parallel plates. Air breaks down when the electric field strength reaches $3.0\times10^{6}$ V m$^{-1}$. By at least how much must the voltage between the cloud base and the ground increase for the air to break down?',
   o, 'B', r'擊穿所需電壓 $=Ed=(3.0\times10^{6})(1500)=4.5\times10^{9}$ V，要增加 $4.5\times10^{9}-3.6\times10^{9}=%s$ V。$4.5\times10^{9}$ V 是所需的總電壓，未減去原有電壓；$8.1\times10^{9}$ V 是把兩個電壓相加；$4.5\times10^{6}$ V 是用了 $d=1.5$（km 未轉 m）計算擊穿所需電壓。' % sci(dV24, 2),
   r'Voltage needed for breakdown $=Ed=(3.0\times10^{6})(1500)=4.5\times10^{9}$ V, so the increase is $4.5\times10^{9}-3.6\times10^{9}=%s$ V. $4.5\times10^{9}$ V is the total voltage, without subtracting the existing voltage; $8.1\times10^{9}$ V adds the two voltages; $4.5\times10^{6}$ V uses $d=1.5$ (km not converted to m) to find the breakdown voltage.' % sci(dV24, 2), c)

# M25 增加偏轉
MC(2, r'在真空中，一束電子水平射入兩塊水平的平行金屬板之間，在兩板之間向上偏轉。以下哪些改變會令電子束在兩板之間的偏轉增大？\\(1) 增加兩板之間的電壓（板距不變）\\(2) 增加板距（電壓不變）\\(3) 增加電子射入兩板時的速率',
   r'In a vacuum, a beam of electrons enters horizontally between two horizontal parallel metal plates and is deflected upwards between the plates. Which of the following changes would increase the deflection of the beam between the plates?\\(1) increasing the voltage across the plates (separation unchanged)\\(2) increasing the separation of the plates (voltage unchanged)\\(3) increasing the speed of the electrons entering the plates',
   o3('1', '3', '12', '23'), 'A',
   r'(1) 對：$E=V/d$ 增大，電力增大，偏轉增大。(2) 錯：$E=V/d$ 減小，電力減小，偏轉減小。(3) 錯：電子較快穿過兩板，受力時間較短，偏轉減小。',
   r'(1) Correct: $E=V/d$ increases, so the force and the deflection increase. (2) Incorrect: $E=V/d$ decreases, so the force and the deflection decrease. (3) Incorrect: the electrons pass through the plates faster, the force acts for a shorter time, so the deflection decreases.')

# M26 電力與重量之比
r26 = e * 5.0e4 / (me * g)
o, c = nopts(r26, [1 / r26, e * 5.0e4 / (mp * g), e * 5.0e4 / me], 'C', '', 3)
MC(2, r'一粒電子在兩塊平行金屬板之間，兩板之間的電場強度為 $5.0\times10^{4}$ V m$^{-1}$。電子所受電力的量值與它的重量之比是多少？' + CZ + r'（$g=9.81$ m s$^{-2}$）',
   r'An electron is between two parallel metal plates where the electric field strength is $5.0\times10^{4}$ V m$^{-1}$. What is the ratio of the magnitude of the electric force on the electron to its weight? ' + CE + r' ($g=9.81$ m s$^{-2}$)',
   o, 'C', r'$\dfrac{eE}{mg}=\dfrac{(1.60\times10^{-19})(5.0\times10^{4})}{(9.11\times10^{-31})(9.81)}=%s$，所以電子的重量可略去不計。$1.12\times10^{-15}$ 把比例倒轉；誤用質子質量得 $4.88\times10^{11}$；漏乘 $g$ 得 $8.78\times10^{15}$（那是加速度的數值）。' % sci(r26),
   r'$\dfrac{eE}{mg}=\dfrac{(1.60\times10^{-19})(5.0\times10^{4})}{(9.11\times10^{-31})(9.81)}=%s$, so the weight of an electron is negligible. $1.12\times10^{-15}$ inverts the ratio; using the proton mass gives $4.88\times10^{11}$; leaving out $g$ gives $8.78\times10^{15}$ (the value of the acceleration).' % sci(r26), c)

# M27 由 F 與 V 求 q
q27 = 3.0e-5 * 0.050 / 1500
o, c = nopts(q27, [3.0e-5 * 5.0 / 1500, 3.0e-5 / 1500, 3.0e-5 * 1500 / 0.050], 'A', 'C', 2)
MC(2, r'一個細小帶電球體固定在兩塊相距 5.0 cm 的平行金屬板之間（遠離板邊）。兩板之間的電壓為 1.5 kV 時，球體所受的電力為 $3.0\times10^{-5}$ N。球體所帶電荷的量值是多少？',
   r'A small charged sphere is fixed between two parallel metal plates 5.0 cm apart (away from the edges). When the voltage across the plates is 1.5 kV, the electric force on the sphere is $3.0\times10^{-5}$ N. What is the magnitude of the charge on the sphere?',
   o, 'A', r'$E=\dfrac{1500}{0.050}=3.0\times10^{4}$ V m$^{-1}$，$q=\dfrac{F}{E}=\dfrac{3.0\times10^{-5}}{3.0\times10^{4}}=%s$ C。用 $d=5.0$（cm 未轉 m）得 $1.0\times10^{-7}$ C；$F/V$（漏了 $d$）得 $2.0\times10^{-8}$ C；$FV/d$ 得 0.90。' % sci(q27, 2),
   r'$E=\dfrac{1500}{0.050}=3.0\times10^{4}$ V m$^{-1}$, $q=\dfrac{F}{E}=\dfrac{3.0\times10^{-5}}{3.0\times10^{4}}=%s$ C. Using $d=5.0$ (cm not converted) gives $1.0\times10^{-7}$ C; $F/V$ (missing $d$) gives $2.0\times10^{-8}$ C; $FV/d$ gives 0.90.' % sci(q27, 2), c)

# M28 移動一段距離所作的功
W28 = 4.0e-9 * 2.0e4 * 0.015
o, c = nopts(W28, [W28 / 2, 4.0e-9 * 2.0e4, 4.0e-9 * 2.0e4 * 1.5], 'B', 'J', 2)
fig28 = hplates(W=5.0, H=2.4, top='+', lines=True, nlines=5,
                extra=dot(1.5, 1.95, 'P', 'right') + dot(1.5, 0.45, 'Q', 'right')
                + r'\draw[gray] (1.5,1.95) -- (-0.75,1.95) (1.5,0.45) -- (-0.75,0.45);' + dimv(-0.6, 0.45, 1.95, '1.5 cm', 'left'))
MC(2, r'圖中顯示兩塊水平平行金屬板之間的均勻電場，電場強度為 $2.0\times10^{4}$ N C$^{-1}$，方向向下。一個 $+4.0$ nC 的細小電荷由 P 點沿電場方向移到 Q 點，PQ $=1.5$ cm。在這過程中，電場對電荷所作的功是多少？（1 nC $=10^{-9}$ C）',
   r'The figure shows the uniform electric field between two horizontal parallel metal plates. The field strength is $2.0\times10^{4}$ N C$^{-1}$, directed downwards. A small charge of $+4.0$ nC moves from point P to point Q along the field direction, where PQ $=1.5$ cm. How much work is done on the charge by the electric field? (1 nC $=10^{-9}$ C)',
   o, 'B', r'$F=qE=(4.0\times10^{-9})(2.0\times10^{4})=8.0\times10^{-5}$ N；$W=Fs=(8.0\times10^{-5})(0.015)=%s$ J。$8.0\times10^{-5}$ 是電力，不是功；用 $s=1.5$（cm 未轉 m）得 $1.2\times10^{-4}$ J；$6.0\times10^{-7}$ J 誤乘了 $\dfrac{1}{2}$。' % sci(W28, 2),
   r'$F=qE=(4.0\times10^{-9})(2.0\times10^{4})=8.0\times10^{-5}$ N; $W=Fs=(8.0\times10^{-5})(0.015)=%s$ J. $8.0\times10^{-5}$ is the force, not the work; using $s=1.5$ (cm not converted) gives $1.2\times10^{-4}$ J; $6.0\times10^{-7}$ J wrongly includes a factor $\dfrac{1}{2}$.' % sci(W28, 2), c, fig=fig28)

# M29 電子逆電場前進
K29, V29 = 3.2e-17, 150
Kf29 = K29 - e * V29
assert Kf29 > 0
MC(3, r'在真空中，兩塊平行金屬板 X 和 Y 之間的電壓為 150 V，Y 為負極板。一粒電子以 $3.2\times10^{-17}$ J 的動能穿過 X 上的小孔，垂直於板射向 Y。電子到達 Y 時的動能是多少？（不計重力；' + r'$e=1.60\times10^{-19}$ C）',
   r'In a vacuum, the voltage across two parallel metal plates X and Y is 150 V, with Y being the negative plate. An electron passes through a small hole in X with kinetic energy $3.2\times10^{-17}$ J, moving perpendicular to the plates towards Y. What is the kinetic energy of the electron when it reaches Y? (Neglect gravity; $e=1.60\times10^{-19}$ C)',
   ([r'$5.6\times10^{-17}$ J', r'$3.2\times10^{-17}$ J', r'$%s$ J' % sci(Kf29, 2), r'電子不能到達 Y'],
    [r'$5.6\times10^{-17}$ J', r'$3.2\times10^{-17}$ J', r'$%s$ J' % sci(Kf29, 2), r'The electron cannot reach Y.']),
   'C', r'電子受力指向正極板 X，與運動方向相反，電場對電子作負功 $eV=(1.60\times10^{-19})(150)=2.4\times10^{-17}$ J。動能 $=3.2\times10^{-17}-2.4\times10^{-17}=%s$ J $>0$，所以電子能到達 Y。A 誤以為電子被加速；B 忽略電場作的功；D 以為電子一定被擋回。' % sci(Kf29, 2),
   r'The force on the electron points towards the positive plate X, opposite to its motion, so the field does negative work $eV=(1.60\times10^{-19})(150)=2.4\times10^{-17}$ J. KE $=3.2\times10^{-17}-2.4\times10^{-17}=%s$ J $>0$, so the electron does reach Y. A wrongly assumes it is accelerated; B ignores the work done by the field; D assumes it must be turned back.' % sci(Kf29, 2))

# M30 質子停下的距離
K30, V30, d30 = 4.8e-17, 600, 0.020
x30 = K30 / (e * V30 / d30)
assert abs(x30 - 0.010) < 1e-9
MC(2, r'在真空中，兩塊平行金屬板相距 2.0 cm，兩板之間的電壓為 600 V。一粒質子以 $4.8\times10^{-17}$ J 的動能穿過負極板上的小孔，垂直於板射向正極板。質子在離負極板多遠處瞬時靜止？（不計重力；質子電荷 $=+1.60\times10^{-19}$ C）',
   r'In a vacuum, two parallel metal plates are 2.0 cm apart and the voltage across them is 600 V. A proton passes through a small hole in the negative plate with kinetic energy $4.8\times10^{-17}$ J, moving perpendicular to the plates towards the positive plate. How far from the negative plate does the proton momentarily come to rest? (Neglect gravity; charge of a proton $=+1.60\times10^{-19}$ C)',
   [r'1.0 cm', r'0.50 cm', r'2.0 cm', r'0.10 cm'], 'A',
   r'$E=\dfrac{600}{0.020}=3.0\times10^{4}$ V m$^{-1}$，$F=eE=4.8\times10^{-15}$ N（指向負極板，阻礙質子）。$Fx=$ 動能：$x=\dfrac{4.8\times10^{-17}}{4.8\times10^{-15}}=0.010$ m $=1.0$ cm。0.50 是 $\dfrac{4.8\times10^{-17}}{eV}$ 這個比值，未乘以 $d$；2.0 cm 誤以為質子剛好到達正極板；0.10 cm 是把板距 2.0 cm 當作 2.0 mm（$E$ 大了 10 倍）。',
   r'$E=\dfrac{600}{0.020}=3.0\times10^{4}$ V m$^{-1}$, $F=eE=4.8\times10^{-15}$ N (towards the negative plate, opposing the proton). $Fx=$ KE: $x=\dfrac{4.8\times10^{-17}}{4.8\times10^{-15}}=0.010$ m $=1.0$ cm. 0.50 is the ratio $\dfrac{4.8\times10^{-17}}{eV}$ not multiplied by $d$; 2.0 cm assumes it just reaches the positive plate; 0.10 cm takes the separation 2.0 cm as 2.0 mm (making $E$ 10 times too large).')

# M31 墨滴加速度
E31 = 1800 / 1.5e-3
a31 = 1.5e-13 * E31 / 1.0e-10
o, c = nopts(a31, [1.5e-13 * (1800 / 1.5) / 1.0e-10, 1.5e-13 * (1800 / 1.5e-2) / 1.0e-10, 1.5e-13 * (1800 / 1.5e-4) / 1.0e-10], 'C', U_A, 2)
MC(2, r'噴墨打印機的兩塊偏轉板相距 1.5 mm，兩板之間的電壓為 1.8 kV。一顆質量為 $1.0\times10^{-10}$ kg 的墨滴帶 $-1.5\times10^{-13}$ C 的電荷，在兩板之間（遠離板邊）。墨滴因電力而產生的加速度量值是多少？',
   r'The two deflecting plates of an ink-jet printer are 1.5 mm apart and the voltage across them is 1.8 kV. An ink drop of mass $1.0\times10^{-10}$ kg carries a charge of $-1.5\times10^{-13}$ C and is between the plates (away from the edges). What is the magnitude of the acceleration of the drop due to the electric force?',
   o, 'C', r'$E=\dfrac{1800}{1.5\times10^{-3}}=1.2\times10^{6}$ V m$^{-1}$，$a=\dfrac{qE}{m}=\dfrac{(1.5\times10^{-13})(1.2\times10^{6})}{1.0\times10^{-10}}=%s$ m s$^{-2}$。用 $d=1.5$（mm 未轉 m）得 1.8；把 1.5 mm 當作 1.5 cm（$1.5\times10^{-2}$ m）得 180；把 1.5 mm 寫成 $1.5\times10^{-4}$ m 得 $1.8\times10^{4}$。' % sf(a31, 2),
   r'$E=\dfrac{1800}{1.5\times10^{-3}}=1.2\times10^{6}$ V m$^{-1}$, $a=\dfrac{qE}{m}=\dfrac{(1.5\times10^{-13})(1.2\times10^{6})}{1.0\times10^{-10}}=%s$ m s$^{-2}$. Using $d=1.5$ (mm not converted) gives 1.8; taking 1.5 mm as 1.5 cm ($1.5\times10^{-2}$ m) gives 180; writing 1.5 mm as $1.5\times10^{-4}$ m gives $1.8\times10^{4}$.' % sf(a31, 2), c)

# M32 空氣清新機
E32 = 4000 / 8.0e-3
F32 = 10 * e * E32
o, c = nopts(F32, [e * E32, 10 * e * 4000, 10 * e * 4000 / 8.0e-4], 'C', 'N', 2)
MC(2, r'某空氣清新機內有兩塊相距 8.0 mm 的平行金屬板，兩板之間的電壓為 4.0 kV。一粒煙塵帶有 10 粒過剩電子，在兩板之間。煙塵所受電力的量值是多少？（$e=1.60\times10^{-19}$ C）',
   r'An air purifier contains two parallel metal plates 8.0 mm apart with a voltage of 4.0 kV across them. A smoke particle carrying 10 excess electrons is between the plates. What is the magnitude of the electric force on the smoke particle? ($e=1.60\times10^{-19}$ C)',
   o, 'C', r'$E=\dfrac{4000}{8.0\times10^{-3}}=5.0\times10^{5}$ V m$^{-1}$，$q=10e=1.6\times10^{-18}$ C，$F=qE=%s$ N。漏了 10 粒電子得 $8.0\times10^{-14}$ N；漏了除以 $d$ 得 $6.4\times10^{-15}$ N；把 8.0 mm 寫成 $8.0\times10^{-4}$ m 得 $8.0\times10^{-12}$ N。' % sci(F32, 2),
   r'$E=\dfrac{4000}{8.0\times10^{-3}}=5.0\times10^{5}$ V m$^{-1}$, $q=10e=1.6\times10^{-18}$ C, $F=qE=%s$ N. Forgetting the 10 electrons gives $8.0\times10^{-14}$ N; not dividing by $d$ gives $6.4\times10^{-15}$ N; writing 8.0 mm as $8.0\times10^{-4}$ m gives $8.0\times10^{-12}$ N.' % sci(F32, 2), c)

# M33 帶電球在向上電場中
m33, q33, E33 = 2.0e-3, 5.0e-6, 2.5e3
F33 = q33 * E33
a33 = (m33 * g - F33) / m33
MC(2, r'一個質量為 2.0 g、帶 $+5.0$ $\mu$C 的細小球體在兩塊水平金屬板之間的真空中由靜止釋放。兩板之間的電場強度為 $2.5\times10^{3}$ N C$^{-1}$，方向向上。球體的加速度是多少？（$g=9.81$ m s$^{-2}$）',
   r'A small sphere of mass 2.0 g carrying a charge of $+5.0$ $\mu$C is released from rest in a vacuum between two horizontal metal plates. The electric field between the plates is $2.5\times10^{3}$ N C$^{-1}$, directed upwards. What is the acceleration of the sphere? ($g=9.81$ m s$^{-2}$)',
   ([r'$%s$ m s$^{-2}$，向上' % sf(F33 / m33, 3), r'$%s$ m s$^{-2}$，向下' % sf(a33, 3), r'$%s$ m s$^{-2}$，向上' % sf(a33, 3), r'$%s$ m s$^{-2}$，向下' % sf(g + F33 / m33, 3)],
    [r'$%s$ m s$^{-2}$, upwards' % sf(F33 / m33, 3), r'$%s$ m s$^{-2}$, downwards' % sf(a33, 3), r'$%s$ m s$^{-2}$, upwards' % sf(a33, 3), r'$%s$ m s$^{-2}$, downwards' % sf(g + F33 / m33, 3)]),
   'B', r'電力 $=qE=(5.0\times10^{-6})(2.5\times10^{3})=1.25\times10^{-2}$ N（向上）；重量 $=mg=(2.0\times10^{-3})(9.81)=1.962\times10^{-2}$ N（向下）。合力 $=%s$ N 向下，$a=\dfrac{%s}{2.0\times10^{-3}}=%s$ m s$^{-2}$ 向下。A 忽略重力；C 方向錯；D 誤把兩力相加。' % (sci(m33 * g - F33), sci(m33 * g - F33), sf(a33, 3)),
   r'Electric force $=qE=(5.0\times10^{-6})(2.5\times10^{3})=1.25\times10^{-2}$ N (up); weight $=mg=(2.0\times10^{-3})(9.81)=1.962\times10^{-2}$ N (down). Resultant $=%s$ N downwards, $a=\dfrac{%s}{2.0\times10^{-3}}=%s$ m s$^{-2}$ downwards. A ignores gravity; C has the wrong direction; D wrongly adds the two forces.' % (sci(m33 * g - F33), sci(m33 * g - F33), sf(a33, 3)))

# M34 電子與質子判斷
MC(3, r'在真空中，兩塊平行金屬板之間的電壓保持不變。一粒電子在負極板旁由靜止釋放，移到正極板；另一粒質子在正極板旁由靜止釋放，移到負極板。不計重力。以下哪些陳述是正確的？\\(1) 兩粒粒子在兩板之間所受電力的量值相同。\\(2) 兩粒粒子到達另一塊板時的動能相同。\\(3) 兩粒粒子由一塊板移到另一塊板所需的時間相同。',
   r'In a vacuum, the voltage across two parallel metal plates is kept constant. An electron is released from rest next to the negative plate and moves to the positive plate; a proton is released from rest next to the positive plate and moves to the negative plate. Neglect gravity. Which of the following statements is/are correct?\\(1) The magnitudes of the electric forces on the two particles between the plates are the same.\\(2) The two particles have the same kinetic energy when they reach the other plate.\\(3) The two particles take the same time to travel from one plate to the other.',
   o3('12', '13', '23', '123'), 'A',
   r'(1) 對：兩者電荷量值都是 $e$，$F=eE$ 相同。(2) 對：電場作的功 $=eV$ 相同，所以動能相同。(3) 錯：電子質量小得多，加速度大得多，所需時間較短。',
   r'(1) Correct: both have charge of magnitude $e$, so $F=eE$ is the same. (2) Correct: the work done by the field $eV$ is the same, so the KE is the same. (3) Incorrect: the electron has a much smaller mass and a much larger acceleration, so it takes a shorter time.')

# M35 速率加倍
MC(2, r'在真空中，一粒電子由靜止開始，被電壓 $V$ 加速後的速率為 $v$。若要令電子由靜止開始加速後的速率變為 $2v$，加速電壓要變為多少？',
   r'In a vacuum, an electron starting from rest reaches a speed $v$ after being accelerated through a voltage $V$. To make the electron reach a speed of $2v$ from rest, what should the accelerating voltage be?',
   [r'$\sqrt{2}V$', r'$2V$', r'$4V$', r'$8V$'], 'C',
   r'$eV=\dfrac{1}{2}mv^2$，所以 $V\propto v^2$。速率加倍，電壓要變為 $2^2=4$ 倍，即 $4V$。B 誤以為 $V\propto v$；A 誤以為 $V\propto\sqrt{v}$；D 多乘了 2。',
   r'$eV=\dfrac{1}{2}mv^2$, so $V\propto v^2$. To double the speed, the voltage must be $2^2=4$ times, i.e. $4V$. B wrongly assumes $V\propto v$; A wrongly assumes $V\propto\sqrt{v}$; D has an extra factor 2.')

# M36 電子槍板距加倍
MC(3, r'在電子槍中，電子由靜止開始，在兩塊平行金屬板之間被加速。兩板之間的電壓保持不變，而板距加倍。以下哪些陳述是正確的？（不計重力）\\(1) 電子到達另一塊板時的速率不變。\\(2) 電子在兩板之間的加速度減半。\\(3) 電子由一塊板到另一塊板所需的時間加倍。',
   r'In an electron gun, electrons start from rest and are accelerated between two parallel metal plates. The voltage across the plates is kept constant while the separation of the plates is doubled. Which of the following statements is/are correct? (Neglect gravity.)\\(1) The speed of an electron when it reaches the other plate is unchanged.\\(2) The acceleration of an electron between the plates is halved.\\(3) The time taken by an electron to travel from one plate to the other is doubled.',
   o3('1', '12', '13', '123'), 'D',
   r'(1) 對：電場作的功 $=eV$，與 $d$ 無關，所以末速率不變。(2) 對：$a=\dfrac{eE}{m}=\dfrac{eV}{md}$，$d$ 加倍則 $a$ 減半。(3) 對：平均速率 $=\dfrac{0+v}{2}$ 不變，距離加倍，所以時間加倍。',
   r'(1) Correct: the work done by the field $eV$ does not depend on $d$, so the final speed is unchanged. (2) Correct: $a=\dfrac{eE}{m}=\dfrac{eV}{md}$, so doubling $d$ halves $a$. (3) Correct: the average speed $\dfrac{0+v}{2}$ is unchanged and the distance is doubled, so the time is doubled.')

# M37 α 粒子動能
K37 = 2 * e * 5000
o, c = nopts(K37, [e * 5000, 2 * e * 5.0, 4 * e * 5000], 'C', 'J', 2)
MC(2, r'在真空中，一粒 $\alpha$ 粒子（電荷 $=+2e$）由靜止開始，在兩塊平行金屬板之間被 5.0 kV 的電壓加速。$\alpha$ 粒子到達另一塊板時的動能是多少？（$e=1.60\times10^{-19}$ C）',
   r'In a vacuum, an $\alpha$ particle (charge $=+2e$) starts from rest and is accelerated by a voltage of 5.0 kV between two parallel metal plates. What is the kinetic energy of the $\alpha$ particle when it reaches the other plate? ($e=1.60\times10^{-19}$ C)',
   o, 'C', r'動能 $=qV=(2\times1.60\times10^{-19})(5000)=%s$ J。用 $e$ 而非 $2e$ 得 $8.0\times10^{-16}$ J；用 5.0（kV 未轉 V）得 $1.6\times10^{-18}$ J；$3.2\times10^{-15}$ J 誤把質量數 4 當作電荷。' % sci(K37, 2),
   r'KE $=qV=(2\times1.60\times10^{-19})(5000)=%s$ J. Using $e$ instead of $2e$ gives $8.0\times10^{-16}$ J; using 5.0 (kV not converted) gives $1.6\times10^{-18}$ J; $3.2\times10^{-15}$ J wrongly takes the mass number 4 as the charge.' % sci(K37, 2), c)

# M38 正離子向上移
MC(2, r'在兩塊水平的平行金屬板之間，空氣中的正離子由靜止開始向上移動。下列哪一項正確描述上板所帶電荷的正負及兩板之間的電場方向？',
   r'Between two horizontal parallel metal plates, positive ions in the air start from rest and move upwards. Which of the following correctly describes the sign of the charge on the upper plate and the direction of the electric field between the plates?',
   ([r'上板帶負電；電場向上', r'上板帶正電；電場向下', r'上板帶正電；電場向上', r'上板帶負電；電場向下'],
    [r'upper plate negative; field upwards', r'upper plate positive; field downwards', r'upper plate positive; field upwards', r'upper plate negative; field downwards']),
   'A', r'正離子所受電力與電場方向相同，所以電場向上。電場由正極板指向負極板，所以下板帶正電、上板帶負電（正離子被上板吸引）。B 以為正離子移向正極板；C、D 電場方向與極板的正負不一致。',
   r'The force on a positive ion is along the field, so the field is upwards. The field points from the positive plate to the negative plate, so the lower plate is positive and the upper plate negative (the ions are attracted to the upper plate). B assumes positive ions move towards the positive plate; in C and D the field direction does not match the plate signs.')

# M39 板邊電場
fig39 = hplates(W=4.0, H=1.6, top='+', supply='', lines=True, nlines=5,
                extra=r'\draw[thin] (0.05,1.55) .. controls (-0.5,1.0) and (-0.5,0.6) .. (0.05,0.05);'
                + r'\draw[thin,-{Stealth[length=2.2mm]}] (-0.36,0.85) -- (-0.36,0.75);'
                + r'\draw[thin] (3.95,1.55) .. controls (4.5,1.0) and (4.5,0.6) .. (3.95,0.05);'
                + r'\draw[thin,-{Stealth[length=2.2mm]}] (4.36,0.85) -- (4.36,0.75);')
MC(2, r'圖中顯示兩塊平行金屬板之間的電場線（上板帶正電）。以下哪些陳述是正確的？\\(1) 在板邊附近，電場線向外彎曲。\\(2) 在板邊附近的電場比兩板正中的電場強。\\(3) 電場線與金屬板的表面垂直。',
   r'The figure shows the electric field lines between two parallel metal plates (the upper plate is positive). Which of the following statements is/are correct?\\(1) Near the edges of the plates, the field lines bend outwards.\\(2) The field near the edges is stronger than the field midway between the plates.\\(3) The field lines are perpendicular to the surfaces of the metal plates.',
   o3('12', '13', '23', '123'), 'B',
   r'(1) 對：板邊的電場線向外彎曲（邊緣效應）。(2) 錯：板邊的電場線較疏，電場較弱。(3) 對：電場線與導體表面垂直。',
   r'(1) Correct: the field lines bulge outwards at the edges (edge effect). (2) Incorrect: the lines are further apart at the edges, so the field there is weaker. (3) Correct: field lines meet the surface of a conductor at right angles.',
   fig=fig39)

# M40 V 和 d 同時改變
MC(2, r'兩塊平行金屬板相距 2.0 cm，兩板之間的電壓為 2.0 kV，一個細小電荷在兩板之間所受的電力為 $F$。把電壓改為 5.0 kV，板距改為 4.0 cm。電荷現在所受的電力是多少？',
   r'Two parallel metal plates are 2.0 cm apart with a voltage of 2.0 kV across them, and a small charge between them experiences an electric force $F$. The voltage is changed to 5.0 kV and the separation to 4.0 cm. What is the electric force on the charge now?',
   [r'$0.625F$', r'$0.80F$', r'$1.25F$', r'$2.5F$'], 'C',
   r'$F\propto E=\dfrac{V}{d}$。$\dfrac{F_2}{F}=\dfrac{5.0/4.0}{2.0/2.0}=1.25$，所以電力為 $1.25F$。D 只考慮電壓的改變；B 把比例倒轉；A 誤把 $d$ 的比平方。',
   r'$F\propto E=\dfrac{V}{d}$. $\dfrac{F_2}{F}=\dfrac{5.0/4.0}{2.0/2.0}=1.25$, so the force is $1.25F$. D considers only the change in voltage; B inverts the ratio; A wrongly squares the ratio of $d$.')

# M41 α 與質子末速比
MC(3, r'在真空中，一粒質子和一粒 $\alpha$ 粒子各自由靜止開始，被相同的電壓加速。$\alpha$ 粒子的電荷是質子的 2 倍，質量是質子的 4 倍。$\alpha$ 粒子的末速率與質子的末速率之比是多少？',
   r'In a vacuum, a proton and an $\alpha$ particle each start from rest and are accelerated through the same voltage. The $\alpha$ particle has twice the charge and four times the mass of the proton. What is the ratio of the final speed of the $\alpha$ particle to that of the proton?',
   [r'$\dfrac{1}{2}$', r'$\dfrac{1}{\sqrt{2}}$', r'$\sqrt{2}$', r'$2$'], 'B',
   r'$qV=\dfrac{1}{2}mv^2$，$v=\sqrt{\dfrac{2qV}{m}}\propto\sqrt{\dfrac{q}{m}}$。$\dfrac{v_\alpha}{v_p}=\sqrt{\dfrac{2}{4}}=\dfrac{1}{\sqrt{2}}$。A 漏了開方根；C 把比例倒轉；D 只考慮電荷。',
   r'$qV=\dfrac{1}{2}mv^2$, $v=\sqrt{\dfrac{2qV}{m}}\propto\sqrt{\dfrac{q}{m}}$. $\dfrac{v_\alpha}{v_p}=\sqrt{\dfrac{2}{4}}=\dfrac{1}{\sqrt{2}}$. A omits the square root; C inverts the ratio; D considers only the charge.')

# M42 兩級加速
v42 = math.sqrt(2 * e * 2000 / mp)
o, c = nopts(v42, [math.sqrt(2 * e * 1200 / mp), math.sqrt(2 * e * 2000 / me), 2 * e * 2000 / mp], 'B', U_V, 3)
fig42_zh = vplates(W=2.6, H=2.4, left='+', supply='800 V', gap_right=1.2,
                   extra=r'\draw[line width=2.2pt] (5.2,0) -- (5.2,2.4);'
                   + r'\draw (2.6,0) -- (2.6,-0.9);'
                   + r'\draw (2.6,-0.9) -- (3.77,-0.9); \draw (4.03,-0.9) -- (5.2,-0.9) -- (5.2,0);'
                   + r'\draw[line width=0.9pt] (3.77,-1.22) -- (3.77,-0.58); \draw[line width=2.4pt] (4.03,-1.05) -- (4.03,-0.75);'
                   + r'\node[above,inner sep=1pt,font=\footnotesize] at (3.63,-0.6) {$+$}; \node[above,inner sep=1pt,font=\footnotesize] at (4.17,-0.77) {$-$};'
                   + r'\node[below,inner sep=5pt] at (3.9,-1.1) {1200 V};'
                   + r'\node[above,inner sep=3pt] at (0,2.4) {A}; \node[above,inner sep=3pt] at (2.6,2.4) {B}; \node[above,inner sep=3pt] at (5.2,2.4) {C};'
                   + ball(0.3, 1.2, '+', r=0.13) + arr(0.5, 1.2, 1.6, 1.2, 'thin'))
MC(3, r'在真空中，一粒質子在金屬板 A 旁由靜止開始，先在 A 與 B 之間被 800 V 的電壓加速，穿過 B 上的小孔後，再在 B 與 C 之間被 1200 V 的電壓加速，如圖所示。質子到達 C 時的速率是多少？（不計重力）' + PZ,
   r'In a vacuum, a proton starts from rest next to metal plate A. It is first accelerated by a voltage of 800 V between A and B, passes through a small hole in B, and is then accelerated by a voltage of 1200 V between B and C, as shown. What is the speed of the proton when it reaches C? (Neglect gravity.) ' + PE,
   o, 'B', r'總動能 $=e(800+1200)=(1.60\times10^{-19})(2000)=3.2\times10^{-16}$ J；$v=\sqrt{\dfrac{2(3.2\times10^{-16})}{1.67\times10^{-27}}}=%s$ m s$^{-1}$。只計 1200 V 得 $%s$；誤用電子質量得 $%s$；漏了開方根得 $%s$。' % (sci(v42), sci(math.sqrt(2 * e * 1200 / mp)), sci(math.sqrt(2 * e * 2000 / me)), sci(2 * e * 2000 / mp)),
   r'Total KE $=e(800+1200)=(1.60\times10^{-19})(2000)=3.2\times10^{-16}$ J; $v=\sqrt{\dfrac{2(3.2\times10^{-16})}{1.67\times10^{-27}}}=%s$ m s$^{-1}$. Using 1200 V only gives $%s$; using the electron mass gives $%s$; omitting the square root gives $%s$.' % (sci(v42), sci(math.sqrt(2 * e * 1200 / mp)), sci(math.sqrt(2 * e * 2000 / me)), sci(2 * e * 2000 / mp)), c,
   fig=fig42_zh)

# M43 塵粒懸浮
m43 = 1.2e-14
q43 = 30 * e
E43 = m43 * g / q43
E43w = m43 * g / e
MC(3, r'一粒質量為 $1.2\times10^{-14}$ kg 的塵粒帶有 30 粒過剩電子。要令塵粒在兩塊水平的平行金屬板之間浮着不動，兩板之間的電場強度要多大？上板要帶甚麼電荷？' + r'（$g=9.81$ m s$^{-2}$；$e=1.60\times10^{-19}$ C）',
   r'A dust particle of mass $1.2\times10^{-14}$ kg carries 30 excess electrons. For the particle to stay at rest between two horizontal parallel metal plates, what electric field strength is needed, and what charge must the upper plate carry? ' + r'($g=9.81$ m s$^{-2}$; $e=1.60\times10^{-19}$ C)',
   ([r'$%s$ V m$^{-1}$；正電' % sci(E43w), r'$%s$ V m$^{-1}$；負電' % sci(E43), r'$%s$ V m$^{-1}$；負電' % sci(E43w), r'$%s$ V m$^{-1}$；正電' % sci(E43)],
    [r'$%s$ V m$^{-1}$; positive' % sci(E43w), r'$%s$ V m$^{-1}$; negative' % sci(E43), r'$%s$ V m$^{-1}$; negative' % sci(E43w), r'$%s$ V m$^{-1}$; positive' % sci(E43)]),
   'D', r'$qE=mg$，$q=30e=4.8\times10^{-18}$ C，$E=\dfrac{(1.2\times10^{-14})(9.81)}{4.8\times10^{-18}}=%s$ V m$^{-1}$。塵粒帶負電，電力要向上，所以要被上板吸引，上板帶正電（電場向下）。$%s$ 是漏了 30 粒電子的結果。' % (sci(E43), sci(E43w)),
   r'$qE=mg$, $q=30e=4.8\times10^{-18}$ C, $E=\dfrac{(1.2\times10^{-14})(9.81)}{4.8\times10^{-18}}=%s$ V m$^{-1}$. The particle is negative and the electric force must be upwards, so it must be attracted by the upper plate, which is positive (field downwards). $%s$ comes from forgetting the 30 electrons.' % (sci(E43), sci(E43w)))

# M44 由末速求 E
V44 = me * (4.0e6) ** 2 / (2 * e)
E44 = V44 / 0.020
o, c = nopts(E44, [V44 / 2.0, V44, 2 * E44], 'C', U_E, 3)
MC(3, r'在真空中，一粒電子由靜止開始，在兩塊相距 2.0 cm 的平行金屬板之間被加速，到達另一塊板時的速率為 $4.0\times10^{6}$ m s$^{-1}$。兩板之間的電場強度是多少？（不計重力）' + CZ,
   r'In a vacuum, an electron starts from rest and is accelerated between two parallel metal plates 2.0 cm apart. It reaches the other plate with a speed of $4.0\times10^{6}$ m s$^{-1}$. What is the electric field strength between the plates? (Neglect gravity.) ' + CE,
   o, 'C', r'$eV=\dfrac{1}{2}mv^2$：$V=\dfrac{(9.11\times10^{-31})(4.0\times10^{6})^2}{2(1.60\times10^{-19})}=%s$ V；$E=\dfrac{V}{d}=\dfrac{%s}{0.020}=%s$ V m$^{-1}$。%s 是電壓（漏了除以 $d$）；用 $d=2.0$ 得 %s；漏了 $\dfrac{1}{2}$ 得 $%s$。' % (sf(V44), sf(V44), sci(E44), sf(V44), sf(V44 / 2), sci(2 * E44)),
   r'$eV=\dfrac{1}{2}mv^2$: $V=\dfrac{(9.11\times10^{-31})(4.0\times10^{6})^2}{2(1.60\times10^{-19})}=%s$ V; $E=\dfrac{V}{d}=\dfrac{%s}{0.020}=%s$ V m$^{-1}$. %s is the voltage (not divided by $d$); using $d=2.0$ gives %s; omitting the $\dfrac{1}{2}$ gives $%s$.' % (sf(V44), sf(V44), sci(E44), sf(V44), sf(V44 / 2), sci(2 * E44)), c)

# M45 電子穿越時間
d45, V45 = 0.012, 60
a45 = e * V45 / (me * d45)
t45 = math.sqrt(2 * d45 / a45)
vf45 = a45 * t45
o, c = nopts(t45, [math.sqrt(d45 / a45), d45 / vf45, 2 * d45 / a45], 'D', 's', 3)
MC(3, r'在真空中，一粒電子在兩塊相距 1.2 cm 的平行金屬板的負極板旁由靜止釋放，兩板之間的電壓為 60 V。電子到達正極板需時多少？（不計重力）' + CZ,
   r'In a vacuum, an electron is released from rest next to the negative plate of two parallel metal plates 1.2 cm apart. The voltage across the plates is 60 V. How long does the electron take to reach the positive plate? (Neglect gravity.) ' + CE,
   o, 'D', r'$a=\dfrac{eV}{md}=\dfrac{(1.60\times10^{-19})(60)}{(9.11\times10^{-31})(0.012)}=%s$ m s$^{-2}$；$s=\dfrac{1}{2}at^2$，$t=\sqrt{\dfrac{2d}{a}}=%s$ s。漏了 2 得 $%s$；誤用末速率 $%s$ m s$^{-1}$ 當作勻速得 $%s$；漏了開方根得 $%s$。' % (sci(a45), sci(t45), sci(math.sqrt(d45 / a45)), sci(vf45), sci(d45 / vf45), sci(2 * d45 / a45)),
   r'$a=\dfrac{eV}{md}=\dfrac{(1.60\times10^{-19})(60)}{(9.11\times10^{-31})(0.012)}=%s$ m s$^{-2}$; $s=\dfrac{1}{2}at^2$, $t=\sqrt{\dfrac{2d}{a}}=%s$ s. Omitting the 2 gives $%s$; treating the final speed $%s$ m s$^{-1}$ as a constant speed gives $%s$; omitting the square root gives $%s$.' % (sci(a45), sci(t45), sci(math.sqrt(d45 / a45)), sci(vf45), sci(d45 / vf45), sci(2 * d45 / a45)), c)

# M46 吊球角度
q46, m46, V46, d46 = 40e-9, 0.50e-3, 4000, 0.080
F46 = q46 * V46 / d46
th46 = math.degrees(math.atan(F46 / (m46 * g)))
wr46 = [math.degrees(math.atan(q46 * V46 / 8.0 / (m46 * g))), math.degrees(math.asin(F46 / (m46 * g))), math.degrees(math.atan(m46 * g / F46))]
o, c = nopts(th46, wr46, 'B', '', 3)
o = [x.replace('$ ', '$').rstrip() + r'$^\circ$' if False else x[:-1] + r'^\circ$' for x in o]
c = c[:-1] + r'^\circ$'
fig46 = vplates(W=3.6, H=3.0, left='+', supply='4.0 kV', sep='8.0 cm',
                extra=r'\draw[line width=1.2pt] (1.0,3.0) -- (2.6,3.0);'
                + r'\foreach \x in {1.1,1.3,...,2.5} \draw (\x,3.0) -- (\x+0.12,3.12);'
                + r'\draw[dashed] (1.8,3.0) -- (1.8,1.2);'
                + r'\draw[thick] (1.8,3.0) -- (2.42,1.45);'
                + ball(2.47, 1.33, '+', r=0.14)
                + r'\draw (1.8,2.4) arc[start angle=-90,end angle=-68.2,radius=0.6]; \node[font=\footnotesize] at (1.98,2.15) {$\theta$};')
MC(3, r'一個質量為 0.50 g、帶 $+40$ nC 的細小球體用絕緣線吊在兩塊豎直的平行金屬板之間。兩板相距 8.0 cm，連接到 4.0 kV 的電源，如圖所示。球體平衡時，絕緣線與豎直方向所成的角 $\theta$ 是多少？（$g=9.81$ m s$^{-2}$；1 nC $=10^{-9}$ C）',
   r'A small sphere of mass 0.50 g carrying a charge of $+40$ nC hangs on an insulating thread between two vertical parallel metal plates. The plates are 8.0 cm apart and connected to a 4.0 kV supply, as shown. In equilibrium, what is the angle $\theta$ between the thread and the vertical? ($g=9.81$ m s$^{-2}$; 1 nC $=10^{-9}$ C)',
   o, 'B', r'$E=\dfrac{4000}{0.080}=5.0\times10^{4}$ V m$^{-1}$，$F=qE=2.0\times10^{-3}$ N；$mg=4.905\times10^{-3}$ N。$\tan\theta=\dfrac{F}{mg}=%s$，$\theta=%s^\circ$。用 $\sin\theta$ 得 $%s^\circ$；用 $\tan\theta=\dfrac{mg}{F}$ 得 $%s^\circ$；用 $d=8.0$ 得 $%s^\circ$。' % (sf(F46 / (m46 * g)), sf(th46), sf(wr46[1]), sf(wr46[2]), sf(wr46[0])),
   r'$E=\dfrac{4000}{0.080}=5.0\times10^{4}$ V m$^{-1}$, $F=qE=2.0\times10^{-3}$ N; $mg=4.905\times10^{-3}$ N. $\tan\theta=\dfrac{F}{mg}=%s$, $\theta=%s^\circ$. Using $\sin\theta$ gives $%s^\circ$; using $\tan\theta=\dfrac{mg}{F}$ gives $%s^\circ$; using $d=8.0$ gives $%s^\circ$.' % (sf(F46 / (m46 * g)), sf(th46), sf(wr46[1]), sf(wr46[2]), sf(wr46[0])), c,
   fig=fig46)

# M47 電子垂直射入向上的電場
MC(2, r'在真空中，一粒電子以水平速度射入一個方向向上的均勻電場。不計重力，電子在電場中的路徑是怎樣的？',
   r'In a vacuum, an electron enters a uniform electric field directed upwards with a horizontal velocity. Neglecting gravity, what is the path of the electron in the field?',
   ([r'向下彎的拋物線', r'向上彎的拋物線', r'向下彎的圓弧', r'水平直線'],
    [r'a parabola curving downwards', r'a parabola curving upwards', r'a circular arc curving downwards', r'a horizontal straight line']),
   'A', r'電子所受電力與電場方向相反，即向下，大小及方向恆定；水平速度不變，豎直方向勻加速，所以路徑是向下彎的拋物線（與水平拋射的物體相似）。B 弄錯力的方向；C 力的方向不變，不會作圓周運動；D 忽略了電力。',
   r'The force on the electron is opposite to the field, i.e. downwards, and is constant. The horizontal velocity is constant while there is uniform acceleration vertically, so the path is a parabola curving downwards (like a horizontally projected object). B has the force direction wrong; C: the force has a fixed direction, so the motion is not circular; D ignores the electric force.')

# M48 功與板距判斷
MC(2, r'一個電荷 $q$ 在兩塊平行金屬板之間由一塊板移到另一塊板，兩板之間的電壓為 $V$。以下哪些陳述是正確的？\\(1) 電場對電荷所作的功為 $qV$。\\(2) 若板距加倍而電壓不變，電場所作的功減半。\\(3) 若板距加倍而電壓不變，電荷所受的電力減半。',
   r'A charge $q$ moves from one plate to the other between two parallel metal plates. The voltage across the plates is $V$. Which of the following statements is/are correct?\\(1) The work done on the charge by the electric field is $qV$.\\(2) If the separation is doubled with the voltage unchanged, the work done by the field is halved.\\(3) If the separation is doubled with the voltage unchanged, the electric force on the charge is halved.',
   o3('12', '23', '1', '13'), 'D',
   r'(1) 對：$W=Fd=qEd=q\dfrac{V}{d}d=qV$。(2) 錯：電力減半但移動距離加倍，功 $qV$ 不變。(3) 對：$E=\dfrac{V}{d}$ 減半，$F=qE$ 減半。',
   r'(1) Correct: $W=Fd=qEd=q\dfrac{V}{d}d=qV$. (2) Incorrect: the force is halved but the distance is doubled, so the work $qV$ is unchanged. (3) Correct: $E=\dfrac{V}{d}$ is halved, so $F=qE$ is halved.')

# M49 兩顆油滴
MC(3, r'兩塊水平的平行金屬板之間的電壓保持不變。油滴 X 的質量為 $m$、電荷為 $q$，在兩板之間浮着不動。另一顆油滴 Y 的質量為 $2m$、電荷為 $3q$（與 X 同號），放在兩板之間。Y 的加速度是多少？（$g$ 為重力加速度；不計空氣阻力）',
   r'The voltage across two horizontal parallel metal plates is kept constant. Oil drop X, of mass $m$ and charge $q$, stays at rest between the plates. Another oil drop Y, of mass $2m$ and charge $3q$ (same sign as X), is placed between the plates. What is the acceleration of Y? ($g$ is the acceleration due to gravity; neglect air resistance.)',
   ([r'$\dfrac{g}{2}$，向上', r'$\dfrac{g}{2}$，向下', r'$g$，向上', r'$\dfrac{3g}{2}$，向上'],
    [r'$\dfrac{g}{2}$, upwards', r'$\dfrac{g}{2}$, downwards', r'$g$, upwards', r'$\dfrac{3g}{2}$, upwards']),
   'A', r'X 浮着：$qE=mg$。Y 所受電力 $=3qE=3mg$（向上），重量 $=2mg$。合力 $=3mg-2mg=mg$ 向上，$a=\dfrac{mg}{2m}=\dfrac{g}{2}$ 向上。D 忘記減去重量；C 漏了除以 $2m$ 中的 2；B 方向錯。',
   r'X at rest: $qE=mg$. The electric force on Y $=3qE=3mg$ (up) and its weight $=2mg$. Resultant $=3mg-2mg=mg$ upwards, $a=\dfrac{mg}{2m}=\dfrac{g}{2}$ upwards. D forgets to subtract the weight; C does not divide by the 2 in $2m$; B has the wrong direction.')

# M50 間距相等的電場線
MC(1, r'兩塊平行金屬板之間（遠離板邊）的電場線是平行而且間距相等的直線。這表示甚麼？',
   r'Between two parallel metal plates (away from the edges), the electric field lines are parallel, equally spaced straight lines. What does this show?',
   ([r'兩板之間的電場強度為零', r'兩板正中的電場最強', r'放在兩板之間的電荷會以勻速移動', r'兩板之間各點的電場強度大小和方向都相同'],
    [r'The field strength between the plates is zero.', r'The field is strongest midway between the plates.', r'A charge placed between the plates moves with uniform velocity.', r'The field strength has the same magnitude and direction at every point between the plates.']),
   'D', r'電場線的方向表示電場方向，疏密表示電場強弱。平行而間距相等，表示各點電場的大小和方向都相同，即均勻電場。A、B 錯；C 錯：電荷受恆力，會作勻加速運動。',
   r'The direction of the field lines gives the field direction and their spacing gives the field strength. Parallel, equally spaced lines mean the field has the same magnitude and direction everywhere, i.e. a uniform field. A and B are wrong; C is wrong: the charge experiences a constant force and accelerates uniformly.')

# ======================================================================
# SQ（30）
# ======================================================================
def tabfig(rows, spec):
    s = r'{\renewcommand{\arraystretch}{1.35}\begin{tabular}{' + spec + r'}\hline '
    for r in rows:
        s += ' & '.join(r) + r'\\\hline '
    s += r'\end{tabular}}'
    return PIC + r'\node at (0,0) {' + s + '};' + END


# SQ1
E_1 = 2500 / 0.050
F_1 = e * E_1
SQ(1, r'兩塊水平的平行金屬板相距 5.0 cm，連接到一個 2.5 kV 的直流電源，上板接到電源的正極，如圖 1 所示。P 為兩板之間的一點，遠離板邊。' + CZ,
   r'Two horizontal parallel metal plates 5.0 cm apart are connected to a 2.5 kV d.c. supply, with the upper plate connected to the positive terminal, as shown in Figure 1. P is a point between the plates, far from the edges. ' + CE,
   [P(1, 1, r'寫出兩板之間電場的方向。', r'State the direction of the electric field between the plates.',
      r'向下（由上板指向下板）\quad 1', r'Downwards (from the upper plate to the lower plate) \quad 1', '1'),
    P(2, 2, r'計算兩板之間的電場強度。', r'Calculate the electric field strength between the plates.',
      r'$E=\dfrac{V}{d}=\dfrac{2500}{0.050}$ \quad 1M\\ $=%s$ V m$^{-1}$ \quad 1A' % sci(E_1, 2),
      r'$E=\dfrac{V}{d}=\dfrac{2500}{0.050}$ \quad 1M\\ $=%s$ V m$^{-1}$ \quad 1A' % sci(E_1, 2), '1M+1A'),
    P(2, 2, r'一粒電子放在 P。求電子所受電力的量值，並寫出其方向。', r'An electron is placed at P. Find the magnitude of the electric force on the electron and state its direction.',
      r'$F=eE=(1.60\times10^{-19})(%s)=%s$ N \quad 1A\\ 方向向上 \quad 1' % (sci(E_1, 2), sci(F_1, 2)),
      r'$F=eE=(1.60\times10^{-19})(%s)=%s$ N \quad 1A\\ Direction: upwards \quad 1' % (sci(E_1, 2), sci(F_1, 2)), '1A+1')],
   fig=hplates(W=5.0, H=2.0, top='+', supply='2.5 kV', sep='5.0 cm', extra=dot(2.5, 1.0, 'P')), **F1)

# SQ2
F_2 = 2.0e-9 * 3000 / 0.060
SQ(1, r'兩塊豎直的平行金屬板 A 和 B 相距 6.0 cm，連接到一個 3.0 kV 的直流電源，A 接到電源的負極，如圖 1 所示。P 點靠近 A，Q 點靠近 B，兩點都遠離板邊。',
   r'Two vertical parallel metal plates A and B 6.0 cm apart are connected to a 3.0 kV d.c. supply, with A connected to the negative terminal, as shown in Figure 1. Point P is near A and point Q is near B; both are far from the edges.',
   [P(2, 3, r'一名學生說：「一個電荷放在 P 所受的電力比放在 Q 的大，因為 P 較接近 A。」這說法是否正確？試解釋。',
      r'A student says, "A charge placed at P experiences a larger electric force than at Q, because P is closer to A." Is the student correct? Explain.',
      r'不正確。\quad 1\\ 兩板之間（遠離板邊）是均勻電場，各點的電場強度相同，所以電荷在 P 和 Q 所受的電力相同。\quad 1',
      r'No. \quad 1\\ The field between the plates (away from the edges) is uniform, so the field strength and hence the force are the same at P and Q. \quad 1', '1+1'),
    P(2, 2, r'一個 $+2.0$ nC 的細小電荷放在 P。計算它所受電力的量值。（1 nC $=10^{-9}$ C）',
      r'A small charge of $+2.0$ nC is placed at P. Calculate the magnitude of the electric force on it. (1 nC $=10^{-9}$ C)',
      r'$F=\dfrac{qV}{d}=\dfrac{(2.0\times10^{-9})(3000)}{0.060}$ \quad 1M\\ $=%s$ N \quad 1A' % sci(F_2, 2),
      r'$F=\dfrac{qV}{d}=\dfrac{(2.0\times10^{-9})(3000)}{0.060}$ \quad 1M\\ $=%s$ N \quad 1A' % sci(F_2, 2), '1M+1A'),
    P(1, 1, r'寫出 (b) 中電力的方向。', r'State the direction of the force in (b).',
      r'指向 A（向左）\quad 1', r'Towards A (to the left) \quad 1', '1')],
   fig=vplates(W=4.0, H=3.0, left='-', supply='3.0 kV', sep='6.0 cm', names=('A', 'B'),
               extra=dot(0.6, 1.5, 'P') + dot(3.4, 1.5, 'Q', 'left')), **F1)

# SQ3 油滴
m_3, d_3, V_3 = 2.94e-15, 5.0e-3, 300
q_3 = m_3 * g * d_3 / V_3
n_3 = q_3 / e
a_3 = g * (360 / V_3 - 1)
SQ(2, r'一顆質量為 $2.94\times10^{-15}$ kg 的油滴在兩塊相距 5.0 mm 的水平金屬板之間。上板接到可變直流電源的正極。把電壓調至 300 V 時，油滴浮着不動，如圖 1 所示。（$g=9.81$ m s$^{-2}$；$e=1.60\times10^{-19}$ C；不計空氣阻力）',
   r'An oil drop of mass $2.94\times10^{-15}$ kg is between two horizontal metal plates 5.0 mm apart. The upper plate is connected to the positive terminal of a variable d.c. supply. When the voltage is set to 300 V, the drop stays at rest, as shown in Figure 1. ($g=9.81$ m s$^{-2}$; $e=1.60\times10^{-19}$ C; neglect air resistance)',
   [P(1, 1, r'油滴帶正電還是負電？', r'Is the oil drop positively or negatively charged?',
      r'負電（電力要向上，被正極的上板吸引）\quad 1', r'Negative (the electric force must be upwards, towards the positive upper plate) \quad 1', '1'),
    P(2, 3, r'計算油滴所帶電荷的量值。', r'Calculate the magnitude of the charge on the drop.',
      r'$qE=mg$，$q=\dfrac{mgd}{V}=\dfrac{(2.94\times10^{-15})(9.81)(5.0\times10^{-3})}{300}$ \quad 1M\\ $=%s$ C \quad 1A' % sci(q_3),
      r'$qE=mg$, $q=\dfrac{mgd}{V}=\dfrac{(2.94\times10^{-15})(9.81)(5.0\times10^{-3})}{300}$ \quad 1M\\ $=%s$ C \quad 1A' % sci(q_3), '1M+1A'),
    P(1, 1, r'油滴帶有多少粒過剩電子？', r'How many excess electrons does the drop carry?',
      r'$n=\dfrac{%s}{1.60\times10^{-19}}=3$ \quad 1' % sci(q_3), r'$n=\dfrac{%s}{1.60\times10^{-19}}=3$ \quad 1' % sci(q_3), '1'),
    P(3, 4, r'把電壓增至 360 V。求油滴的加速度，並寫出其方向。', r'The voltage is increased to 360 V. Find the acceleration of the drop and state its direction.',
      r'電力 $=\dfrac{360}{300}mg$ \quad 1M\\ $a=\dfrac{qE-mg}{m}=g\left(\dfrac{360}{300}-1\right)$ \quad 1M\\ $=%s$ m s$^{-2}$，向上 \quad 1A' % sf(a_3),
      r'Electric force $=\dfrac{360}{300}mg$ \quad 1M\\ $a=\dfrac{qE-mg}{m}=g\left(\dfrac{360}{300}-1\right)$ \quad 1M\\ $=%s$ m s$^{-2}$, upwards \quad 1A' % sf(a_3), '1M+1M+1A')],
   fig_zh=hplates(W=4.6, H=1.6, top='+', supply='300 V', sep='5.0 mm', extra=ball(2.3, 0.8, '', r=0.1) + r'\node[right,inner sep=4pt] at (2.4,0.8) {油滴};'),
   fig_en=hplates(W=4.6, H=1.6, top='+', supply='300 V', sep='5.0 mm', extra=ball(2.3, 0.8, '', r=0.1) + r'\node[right,inner sep=4pt] at (2.4,0.8) {oil drop};'), **F1)
assert abs(n_3 - 3) < 0.01

# SQ4 電子槍
E_4 = 800 / 0.016
F_4 = e * E_4
K_4 = e * 800
v_4 = math.sqrt(2 * K_4 / me)


def gunfig(L):
    zh = L == 'zh'
    ex = ball(0.25, 1.4, '-', r=0.12) + arr(1.5, 1.4, 2.3, 1.4, 'thin') + r'\draw[dashed] (3.2,1.4) -- (4.6,1.4);'
    return vplates(W=3.2, H=2.8, left='-', supply='800 V', sep='1.6 cm', names=('X', 'Y'), gap_right=1.4, extra=ex)


SQ(2, r'圖 1 顯示一個簡單電子槍的兩塊平行金屬板 X 和 Y，置於真空中。兩板相距 1.6 cm，連接到一個 800 V 的電源，X 接到電源的負極。一粒電子在 X 旁由靜止釋放，被加速後穿過 Y 上的小孔。不計重力。' + CZ,
   r'Figure 1 shows the two parallel metal plates X and Y of a simple electron gun in a vacuum. The plates are 1.6 cm apart and connected to an 800 V supply, with X connected to the negative terminal. An electron is released from rest next to X, is accelerated and passes through a small hole in Y. Neglect gravity. ' + CE,
   [P(2, 2, r'計算兩板之間的電場強度及電子所受電力的量值。', r'Calculate the electric field strength between the plates and the magnitude of the electric force on the electron.',
      r'$E=\dfrac{800}{0.016}=%s$ V m$^{-1}$ \quad 1A\\ $F=eE=%s$ N \quad 1A' % (sci(E_4, 2), sci(F_4, 2)),
      r'$E=\dfrac{800}{0.016}=%s$ V m$^{-1}$ \quad 1A\\ $F=eE=%s$ N \quad 1A' % (sci(E_4, 2), sci(F_4, 2)), '1A+1A'),
    P(2, 2, r'求電子到達 Y 時的動能。', r'Find the kinetic energy of the electron when it reaches Y.',
      r'動能 $=$ 電場作的功 $=eV$ \quad 1M\\ $=(1.60\times10^{-19})(800)=%s$ J \quad 1A' % sci(K_4),
      r'KE $=$ work done by the field $=eV$ \quad 1M\\ $=(1.60\times10^{-19})(800)=%s$ J \quad 1A' % sci(K_4), '1M+1A'),
    P(2, 2, r'求電子穿過小孔時的速率。', r'Find the speed of the electron as it passes through the hole.',
      r'$\dfrac{1}{2}(9.11\times10^{-31})v^2=%s$ \quad 1M\\ $v=%s$ m s$^{-1}$ \quad 1A' % (sci(K_4), sci(v_4)),
      r'$\dfrac{1}{2}(9.11\times10^{-31})v^2=%s$ \quad 1M\\ $v=%s$ m s$^{-1}$ \quad 1A' % (sci(K_4), sci(v_4)), '1M+1A'),
    P(2, 2, r'電子穿過小孔後，以勻速度沿直線前進。解釋原因。', r'After passing through the hole, the electron moves in a straight line with uniform velocity. Explain why.',
      r'兩板以外（Y 的右方）沒有電場（電場只存在於兩板之間），\quad 1\\ 電子不受力（重力可略），所以保持勻速度（牛頓第一定律）。\quad 1',
      r'There is no electric field outside the plates (to the right of Y), \quad 1\\ so there is no (net) force on the electron (gravity negligible) and it keeps a uniform velocity (Newton’s first law). \quad 1', '1+1')],
   fig_zh=gunfig('zh'), fig_en=gunfig('en'), **F1)


# SQ5 F–V 線圖
def fvgraph(L):
    zh = L == 'zh'
    sx, sy = 1.0, 2.0   # 每 kV 1 cm；每 1e-4 N 2 cm
    b = PIC + r'\draw[step=0.5,gray!45,very thin] (0,0) grid (5.5,5.5);'
    b += r'\draw[->] (0,0) -- (5.9,0) node[right] {$V$ / kV}; \draw[->] (0,0) -- (0,5.9) node[above] {$F$ / $10^{-4}$ N};'
    for i in range(0, 6):
        b += r'\draw (%.2f,0) -- (%.2f,-0.08) node[below] {%d};' % (i * sx, i * sx, i)
    for j in range(0, 6):
        b += r'\draw (0,%.2f) -- (-0.08,%.2f) node[left] {%s};' % (j * 1.0, j * 1.0, '%.1f' % (j * 0.5) if j else '0')
    pts = [(1.0, 0.52), (2.0, 0.98), (3.0, 1.53), (4.0, 1.97), (5.0, 2.50)]
    for x, y in pts:
        X, Y = x * sx, y * sy
        b += r'\draw (%.2f,%.2f) -- (%.2f,%.2f) (%.2f,%.2f) -- (%.2f,%.2f);' % (X - 0.09, Y - 0.09, X + 0.09, Y + 0.09, X - 0.09, Y + 0.09, X + 0.09, Y - 0.09)
    b += r'\draw[thick] (0,0) -- (5.2,5.2);'
    return b + END


slope5 = 2.5e-4 / 5000
q_5 = slope5 * 0.040
SQ(2, r'一名學生把一個帶電的細小球體固定在兩塊相距 4.0 cm 的平行金屬板之間（遠離板邊），改變兩板之間的電壓 $V$，並量度球體所受的電力 $F$。圖 1 顯示 $F$ 隨 $V$ 的變化及最佳擬合直線。',
   r'A student fixes a small charged sphere between two parallel metal plates 4.0 cm apart (away from the edges). She varies the voltage $V$ across the plates and measures the electric force $F$ on the sphere. Figure 1 shows how $F$ varies with $V$, together with the line of best fit.',
   [P(2, 3, r'解釋為何線圖是一條穿過原點的直線。', r'Explain why the graph is a straight line through the origin.',
      r'$F=qE=\dfrac{qV}{d}$ \quad 1\\ $q$ 和 $d$ 不變，所以 $F\propto V$。\quad 1',
      r'$F=qE=\dfrac{qV}{d}$ \quad 1\\ $q$ and $d$ are constant, so $F\propto V$. \quad 1', '1+1'),
    P(3, 4, r'利用線圖求球體所帶電荷的量值。', r'Use the graph to find the magnitude of the charge on the sphere.',
      r'斜率 $=\dfrac{2.5\times10^{-4}}{5000}=%s$ N V$^{-1}$ \quad 1M\\ 斜率 $=\dfrac{q}{d}$，$q=(%s)(0.040)$ \quad 1M\\ $=%s$ C \quad 1A' % (sci(slope5, 2), sci(slope5, 2), sci(q_5, 2)),
      r'Slope $=\dfrac{2.5\times10^{-4}}{5000}=%s$ N V$^{-1}$ \quad 1M\\ Slope $=\dfrac{q}{d}$, $q=(%s)(0.040)$ \quad 1M\\ $=%s$ C \quad 1A' % (sci(slope5, 2), sci(slope5, 2), sci(q_5, 2)), '1M+1M+1A'),
    P(2, 3, r'若把板距改為 2.0 cm，重做實驗，預測新的線圖與原來的線圖有甚麼分別。試解釋。',
      r'The experiment is repeated with the plate separation changed to 2.0 cm. Predict how the new graph differs from the original one. Explain.',
      r'仍是穿過原點的直線，但斜率是原來的 2 倍。\quad 1\\ 斜率 $=\dfrac{q}{d}$，$d$ 減半，所以斜率加倍（同一 $V$ 下電場及電力加倍）。\quad 1',
      r'Still a straight line through the origin, but with twice the slope. \quad 1\\ Slope $=\dfrac{q}{d}$; $d$ is halved, so the slope doubles (for the same $V$ the field and force double). \quad 1', '1+1')],
   fig=fvgraph('zh'), **F1)

# SQ6 靜電植絨
E_6 = 50e3 / 0.10
F_6 = 2.0e-13 * E_6
W_6 = 3.0e-9 * g
SQ(1, r'在「靜電植絨」中，細小的尼龍纖維放在一塊接到電源負極的水平金屬板上，因而帶負電。一件塗了膠水的物件放在上方一塊接到電源正極的水平金屬板上。兩板相距 10 cm，電壓為 50 kV。一條纖維的質量為 $3.0\times10^{-9}$ kg，帶 $-2.0\times10^{-13}$ C 的電荷。（$g=9.81$ m s$^{-2}$）',
   r'In electrostatic flocking, tiny nylon fibres are placed on a horizontal metal plate connected to the negative terminal of a supply, so they become negatively charged. An object coated with glue is placed on a horizontal metal plate above, connected to the positive terminal. The plates are 10 cm apart and the voltage is 50 kV. A fibre has a mass of $3.0\times10^{-9}$ kg and carries a charge of $-2.0\times10^{-13}$ C. ($g=9.81$ m s$^{-2}$)',
   [P(1, 1, r'計算兩板之間的電場強度。', r'Calculate the electric field strength between the plates.',
      r'$E=\dfrac{50\times10^{3}}{0.10}=%s$ V m$^{-1}$ \quad 1A' % sci(E_6, 2), r'$E=\dfrac{50\times10^{3}}{0.10}=%s$ V m$^{-1}$ \quad 1A' % sci(E_6, 2), '1A'),
    P(2, 2, r'計算纖維所受電力的量值。', r'Calculate the magnitude of the electric force on a fibre.',
      r'$F=qE=(2.0\times10^{-13})(%s)$ \quad 1M\\ $=%s$ N \quad 1A' % (sci(E_6, 2), sci(F_6, 2)),
      r'$F=qE=(2.0\times10^{-13})(%s)$ \quad 1M\\ $=%s$ N \quad 1A' % (sci(E_6, 2), sci(F_6, 2)), '1M+1A'),
    P(2, 2, r'利用計算說明纖維會向上飛向物件。', r'Use a calculation to show that the fibres will fly upwards towards the object.',
      r'重量 $=mg=(3.0\times10^{-9})(9.81)=%s$ N \quad 1\\ 向上的電力（$%s$ N）大於重量，合力向上，所以纖維向上飛。\quad 1' % (sci(W_6), sci(F_6, 2)),
      r'Weight $=mg=(3.0\times10^{-9})(9.81)=%s$ N \quad 1\\ The upward electric force ($%s$ N) is larger than the weight, so the resultant force is upwards and the fibres fly up. \quad 1' % (sci(W_6), sci(F_6, 2)), '1+1'),
    P(1, 2, r'纖維最後垂直地插在物件的膠水上。根據電場的形狀，建議原因。', r'The fibres end up standing perpendicular to the surface of the object in the glue. Suggest a reason based on the shape of the field.',
      r'兩板之間的電場線是垂直於板的平行直線，纖維沿電場線方向排列，所以垂直地到達物件表面。\quad 1',
      r'The field lines between the plates are parallel and perpendicular to the plates; the fibres line up along the field lines and so arrive perpendicular to the surface. \quad 1', '1')])


def thread_fig(L, W=3.6, H=3.0, left='+', supply=None, sep=None, th=12, sign='+', theta=True, names=None, L0=1.7):
    """豎直平行板之間的吊球。th>0 偏右。"""
    xs, ys = W / 2, H
    t = math.radians(th)
    xb, yb = xs + L0 * math.sin(t), ys - L0 * math.cos(t)
    ex = r'\draw[line width=1.2pt] (%.2f,%.2f) -- (%.2f,%.2f);' % (xs - 0.7, ys, xs + 0.7, ys)
    for i in range(7):
        x = xs - 0.6 + 0.2 * i
        ex += r'\draw (%.2f,%.2f) -- (%.2f,%.2f);' % (x, ys, x + 0.12, ys + 0.12)
    ex += r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (xs, ys, xb - 0.14 * math.sin(t), yb + 0.14 * math.cos(t))
    ex += ball(xb, yb, sign, r=0.14)
    if theta:
        ex += r'\draw[dashed] (%.2f,%.2f) -- (%.2f,%.2f);' % (xs, ys, xs, ys - L0 - 0.2)
        a0 = -90 + th if th < 0 else -90
        a1 = -90 if th < 0 else -90 + th
        ex += r'\draw (%.3f,%.3f) arc[start angle=%.1f,end angle=%.1f,radius=0.7];' % (xs + 0.7 * math.cos(math.radians(a0)), ys + 0.7 * math.sin(math.radians(a0)), a0, a1)
        if abs(th) < 20:
            ex += r'\node[right,font=\footnotesize,inner sep=2pt] at (%.3f,%.3f) {$\theta$};' % (xs + 0.7 * math.sin(t), ys - 0.7 * math.cos(t))
        else:
            ex += r'\node[font=\footnotesize] at (%.3f,%.3f) {$\theta$};' % (xs + 0.95 * math.sin(t / 2), ys - 0.95 * math.cos(t / 2))
    return vplates(W=W, H=H, left=left, supply=supply, sep=sep, names=names, extra=ex)


# SQ7 吊球
m_7, d_7, V_7, th_7 = 0.40e-3, 0.10, 5000, 11.0
E_7 = V_7 / d_7
q_7 = m_7 * g * math.tan(math.radians(th_7)) / E_7
SQ(2, r'一個質量為 0.40 g 的細小帶電球體用絕緣線吊在兩塊豎直的平行金屬板之間。兩板相距 10 cm，連接到一個 5.0 kV 的電源。球體平衡時，絕緣線與豎直方向成 $\theta=11.0^\circ$，如圖 1 所示。（$g=9.81$ m s$^{-2}$）',
   r'A small charged sphere of mass 0.40 g hangs on an insulating thread between two vertical parallel metal plates. The plates are 10 cm apart and connected to a 5.0 kV supply. In equilibrium, the thread makes an angle $\theta=11.0^\circ$ with the vertical, as shown in Figure 1. ($g=9.81$ m s$^{-2}$)',
   [P(2, 2, r'寫出作用於球體的三個力，並寫出各力的方向。', r'Name the three forces acting on the sphere and state the direction of each.',
      r'重量（重力），豎直向下；張力，沿絕緣線指向懸點；電力，水平（指向右方）。\quad 2（全對 2 分，答對兩個 1 分）',
      r'Weight (gravity), vertically downwards; tension, along the thread towards the support; electric force, horizontal (to the right). \quad 2 (all correct 2, two correct 1)', '2'),
    P(1, 1, r'計算兩板之間的電場強度。', r'Calculate the electric field strength between the plates.',
      r'$E=\dfrac{5000}{0.10}=%s$ V m$^{-1}$ \quad 1A' % sci(E_7, 2), r'$E=\dfrac{5000}{0.10}=%s$ V m$^{-1}$ \quad 1A' % sci(E_7, 2), '1A'),
    P(3, 4, r'求球體所帶電荷的量值。', r'Find the magnitude of the charge on the sphere.',
      r'$\tan\theta=\dfrac{qE}{mg}$ \quad 1M\\ $q=\dfrac{(0.40\times10^{-3})(9.81)\tan11.0^\circ}{%s}$ \quad 1M\\ $=%s$ C \quad 1A' % (sci(E_7, 2), sci(q_7)),
      r'$\tan\theta=\dfrac{qE}{mg}$ \quad 1M\\ $q=\dfrac{(0.40\times10^{-3})(9.81)\tan11.0^\circ}{%s}$ \quad 1M\\ $=%s$ C \quad 1A' % (sci(E_7, 2), sci(q_7)), '1M+1M+1A'),
    P(2, 3, r'把兩板移近至相距 5.0 cm（電壓不變，球體仍不接觸金屬板）。預測 $\theta$ 會怎樣改變，並解釋。',
      r'The plates are moved closer to a separation of 5.0 cm (voltage unchanged; the sphere still does not touch a plate). Predict how $\theta$ changes and explain.',
      r'$\theta$ 增大。\quad 1\\ $E=\dfrac{V}{d}$ 加倍，電力 $qE$ 加倍，而重量不變，$\tan\theta=\dfrac{qE}{mg}$ 增大。\quad 1',
      r'$\theta$ increases. \quad 1\\ $E=\dfrac{V}{d}$ doubles, so the electric force $qE$ doubles while the weight is unchanged; $\tan\theta=\dfrac{qE}{mg}$ increases. \quad 1', '1+1')],
   fig=thread_fig('zh', W=3.8, H=3.2, left='+', supply='5.0 kV', sep='10 cm', th=11, sign=''), **F1)

# SQ8 質子減速
u_8, d_8 = 3.0e5, 0.040
K_8 = 0.5 * mp * u_8 ** 2
Vm_8 = K_8 / e
K8b = K_8 - e * 300
v_8 = math.sqrt(2 * K8b / mp)


def p8fig(L):
    zh = L == 'zh'
    ex = ball(-1.7, 1.4, '+', r=0.12) + arr(-1.55, 1.4, -0.15, 1.4, 'thin') + r'\node[above,inner sep=4pt] at (-1.7,1.55) {%s};' % ('質子' if zh else 'proton')
    return vplates(W=3.2, H=2.8, left='-', supply=r'$V$', sep='4.0 cm', names=('A', 'B'), gap_left=1.4, extra=ex)


SQ(3, r'在真空中，一粒質子以 $3.0\times10^{5}$ m s$^{-1}$ 的速率穿過金屬板 A 上的小孔，垂直於板射向金屬板 B。兩板相距 4.0 cm，兩板之間的電壓為 $V$，如圖 1 所示。兩板之間的電場要令質子減速。不計重力。' + PZ,
   r'In a vacuum, a proton passes through a small hole in metal plate A with a speed of $3.0\times10^{5}$ m s$^{-1}$, moving perpendicular to the plates towards metal plate B. The plates are 4.0 cm apart and the voltage across them is $V$, as shown in Figure 1. The field between the plates is to slow the proton down. Neglect gravity. ' + PE,
   [P(1, 2, r'圖 1 中 B 接到電源的正極。解釋為何 B 要帶正電。', r'In Figure 1, B is connected to the positive terminal of the supply. Explain why B must be positive.',
      r'質子帶正電，要減速，所受電力須指向 A（與運動方向相反），即電場由 B 指向 A，所以 B 帶正電。\quad 1',
      r'The proton is positive; to slow it down the force on it must point towards A (opposite to its motion), so the field points from B to A and B must be positive. \quad 1', '1'),
    P(1, 1, r'計算質子穿過 A 時的動能。', r'Calculate the kinetic energy of the proton as it passes through A.',
      r'$\dfrac{1}{2}(1.67\times10^{-27})(3.0\times10^{5})^2=%s$ J \quad 1A' % sci(K_8), r'$\dfrac{1}{2}(1.67\times10^{-27})(3.0\times10^{5})^2=%s$ J \quad 1A' % sci(K_8), '1A'),
    P(2, 3, r'求 $V$ 的最小值，使質子不能到達 B。', r'Find the minimum value of $V$ such that the proton cannot reach B.',
      r'電場對質子作的負功 $eV$ 至少等於其動能：$eV=%s$ \quad 1M\\ $V=%s$ V \quad 1A' % (sci(K_8), sf(Vm_8)),
      r'The negative work $eV$ done by the field must at least equal its KE: $eV=%s$ \quad 1M\\ $V=%s$ V \quad 1A' % (sci(K_8), sf(Vm_8)), '1M+1A'),
    P(3, 4, r'若 $V=300$ V，求質子到達 B 時的速率。', r'If $V=300$ V, find the speed of the proton when it reaches B.',
      r'到達 B 時動能 $=%s-(1.60\times10^{-19})(300)$ \quad 1M\\ $=%s$ J \quad 1M\\ $v=\sqrt{\dfrac{2(%s)}{1.67\times10^{-27}}}=%s$ m s$^{-1}$ \quad 1A' % (sci(K_8), sci(K8b), sci(K8b), sci(v_8)),
      r'KE at B $=%s-(1.60\times10^{-19})(300)$ \quad 1M\\ $=%s$ J \quad 1M\\ $v=\sqrt{\dfrac{2(%s)}{1.67\times10^{-27}}}=%s$ m s$^{-1}$ \quad 1A' % (sci(K_8), sci(K8b), sci(K8b), sci(v_8)), '1M+1M+1A')],
   fig_zh=p8fig('zh'), fig_en=p8fig('en'), **F1)

# SQ9 實驗：顯示電場線
SQ(1, r'一名學生要顯示兩塊平行金屬板之間的電場線圖樣。實驗室備有：淺玻璃皿、蓖麻油、粗麥粉、兩條平直的金屬片電極、超高壓電源 (E.H.T.) 及連接導線。',
   r'A student wants to show the pattern of the electric field lines between two parallel metal plates. The following are available: a shallow glass dish, castor oil, semolina, two straight metal strip electrodes, an E.H.T. supply and connecting leads.',
   [P(3, 5, r'描述實驗步驟。', r'Describe the procedure.',
      r'把蓖麻油倒進玻璃皿，在油面上均勻地撒上粗麥粉。\quad 1\\ 把兩條金屬片平行地放進油中，彼此相隔數厘米。\quad 1\\ 把金屬片連接到 E.H.T. 電源，接通電源，觀察粗麥粉的排列（電場線圖樣）。\quad 1',
      r'Pour castor oil into the dish and sprinkle semolina evenly on the oil surface. \quad 1\\ Place the two metal strips parallel to each other in the oil, a few cm apart. \quad 1\\ Connect the strips to the E.H.T. supply, switch on and observe how the semolina lines up (the field pattern). \quad 1', '1+1+1'),
    P(2, 3, r'描述預期在兩片電極之間看到的圖樣。', r'Describe the pattern expected between the two electrodes.',
      r'兩電極之間的粗麥粉排成平行、間距相等的直線，與電極垂直。\quad 1\\ 在電極兩端附近，線條向外彎曲。\quad 1',
      r'Between the electrodes the semolina forms parallel, equally spaced straight lines perpendicular to the electrodes. \quad 1\\ Near the ends of the electrodes the lines bend outwards. \quad 1', '1+1'),
    P(1, 2, r'寫出一項安全措施。', r'State one safety precaution.',
      r'調整電極或觸碰器材前，先關掉 E.H.T. 電源（或：接通電源時不要觸碰電極／導線）。\quad 1',
      r'Switch off the E.H.T. supply before adjusting the electrodes or touching the apparatus (or: do not touch the electrodes/leads while the supply is on). \quad 1', '1')])

# SQ10 電子與質子
E_10 = 2.0e3
F_10 = e * E_10
ae_10, ap_10 = F_10 / me, F_10 / mp
t_10 = math.sqrt(2 * 0.010 / ae_10)
SQ(2, r'在真空中，兩塊平行金屬板之間的電場強度為 $2.0\times10^{3}$ V m$^{-1}$。一粒電子和一粒質子先後在兩板之間由靜止釋放。不計重力。（$e=1.60\times10^{-19}$ C；電子質量 $=9.11\times10^{-31}$ kg；質子質量 $=1.67\times10^{-27}$ kg）',
   r'In a vacuum, the electric field strength between two parallel metal plates is $2.0\times10^{3}$ V m$^{-1}$. An electron and a proton are released from rest between the plates one after the other. Neglect gravity. ($e=1.60\times10^{-19}$ C; mass of an electron $=9.11\times10^{-31}$ kg; mass of a proton $=1.67\times10^{-27}$ kg)',
   [P(2, 2, r'比較兩粒粒子所受電力的量值和方向。', r'Compare the magnitudes and directions of the electric forces on the two particles.',
      r'量值相同，都是 $eE=%s$ N \quad 1\\ 方向相反（質子沿電場方向，電子逆電場方向）\quad 1' % sci(F_10, 2),
      r'Same magnitude, $eE=%s$ N for both \quad 1\\ Opposite directions (proton along the field, electron against it) \quad 1' % sci(F_10, 2), '1+1'),
    P(2, 3, r'計算兩粒粒子的加速度量值。', r'Calculate the magnitudes of the accelerations of the two particles.',
      r'電子：$a=\dfrac{%s}{9.11\times10^{-31}}=%s$ m s$^{-2}$ \quad 1A\\ 質子：$a=\dfrac{%s}{1.67\times10^{-27}}=%s$ m s$^{-2}$ \quad 1A' % (sci(F_10, 2), sci(ae_10), sci(F_10, 2), sci(ap_10)),
      r'Electron: $a=\dfrac{%s}{9.11\times10^{-31}}=%s$ m s$^{-2}$ \quad 1A\\ Proton: $a=\dfrac{%s}{1.67\times10^{-27}}=%s$ m s$^{-2}$ \quad 1A' % (sci(F_10, 2), sci(ae_10), sci(F_10, 2), sci(ap_10)), '1A+1A'),
    P(2, 3, r'求電子由靜止開始移動 1.0 cm 所需的時間。', r'Find the time taken by the electron to move 1.0 cm from rest.',
      r'$s=\dfrac{1}{2}at^2$：$0.010=\dfrac{1}{2}(%s)t^2$ \quad 1M\\ $t=%s$ s \quad 1A' % (sci(ae_10), sci(t_10)),
      r'$s=\dfrac{1}{2}at^2$: $0.010=\dfrac{1}{2}(%s)t^2$ \quad 1M\\ $t=%s$ s \quad 1A' % (sci(ae_10), sci(t_10)), '1M+1A')])


# SQ11 電子束偏轉（定性）
def beamfig(L, particle='e$^-$'):
    ex = arr(-1.8, 1.0, -0.05, 1.0) + r'\node[above,inner sep=3pt] at (-0.9,1.0) {%s};' % particle
    return hplates(W=5.0, H=2.0, top='+', supply='', extra=ex)


SQ(2, r'在真空中，一束電子以水平速度射入兩塊水平的平行金屬板之間的正中，上板帶正電，如圖 1 所示。電子束最後離開兩板之間的區域，而沒有撞到金屬板。不計重力。',
   r'In a vacuum, a beam of electrons enters horizontally midway between two horizontal parallel metal plates. The upper plate is positive, as shown in Figure 1. The beam leaves the region between the plates without hitting a plate. Neglect gravity.',
   [P(2, 3, r'描述電子束在兩板之間及離開兩板後的路徑。', r'Describe the path of the beam between the plates and after leaving the plates.',
      r'兩板之間：向上彎的曲線（拋物線）\quad 1\\ 離開兩板後：沿直線前進 \quad 1',
      r'Between the plates: a curve bending upwards (a parabola) \quad 1\\ After leaving: a straight line \quad 1', '1+1'),
    P(1, 2, r'解釋為何電子在兩板之間時，速度的水平分量保持不變。', r'Explain why the horizontal component of the velocity of the electrons stays constant between the plates.',
      r'電力垂直於板（豎直方向），沒有水平分量，所以水平方向沒有加速度。\quad 1',
      r'The electric force is perpendicular to the plates (vertical) and has no horizontal component, so there is no horizontal acceleration. \quad 1', '1'),
    P(2, 2, r'建議兩個方法，增大電子束在兩板之間的偏轉。', r'Suggest two ways to increase the deflection of the beam between the plates.',
      r'以下任何兩項，每項 1 分：增加兩板之間的電壓；減小板距（電壓不變）；減小電子射入的速率；使用較長的金屬板。\quad 1+1',
      r'Any two of the following, 1 each: increase the voltage across the plates; reduce the separation (same voltage); reduce the speed of the electrons; use longer plates. \quad 1+1', '1+1'),
    P(2, 3, r'若改用一束速率相同的質子，預測質子束在兩板之間的偏轉與電子束有何不同。試解釋。', r'A beam of protons with the same speed is used instead. Predict how its deflection between the plates differs from that of the electron beam. Explain.',
      r'質子束向下偏轉，而且偏轉小得多。\quad 1\\ 質子帶正電，受力向下；電力量值相同，但質子質量大得多，加速度小得多。\quad 1',
      r'The proton beam is deflected downwards, and much less. \quad 1\\ Protons are positive, so the force is downwards; the force has the same magnitude but the proton mass is much larger, so the acceleration is much smaller. \quad 1', '1+1')],
   fig=beamfig('zh'), **F1)


# SQ12 乒乓球穿梭
E_12 = 4000 / 0.080
F_12 = 2.0e-9 * E_12
W_12 = 2.0e-9 * 4000


def pingfig(L):
    zh = L == 'zh'
    f = thread_fig(L, W=3.6, H=3.2, left='+', supply='4.0 kV', sep='8.0 cm', th=0, sign='', theta=False, names=('X', 'Y'))
    lab = r'\node[below,inner sep=3pt,font=\footnotesize,align=center] at (1.8,1.36) {%s};' % ('塗了石墨的\\\\乒乓球' if zh else 'ball coated\\\\with graphite')
    return f.replace(END, lab + END)


SQ(2, r'一個塗了導電石墨的輕球用絕緣線吊在兩塊豎直的平行金屬板 X 和 Y 正中。兩板相距 8.0 cm，連接到 4.0 kV 的 E.H.T. 電源，X 接到正極，如圖 1 所示。把球推向 X 輕輕接觸後，球便在兩板之間來回擺動，不斷撞擊兩板。每次離開一塊板時，球帶有量值 2.0 nC 的電荷。（1 nC $=10^{-9}$ C）',
   r'A light ball coated with conducting graphite hangs on an insulating thread midway between two vertical parallel metal plates X and Y. The plates are 8.0 cm apart and connected to a 4.0 kV E.H.T. supply, with X positive, as shown in Figure 1. After the ball is pushed to touch X, it swings back and forth between the plates, hitting each plate in turn. Each time it leaves a plate, the ball carries a charge of magnitude 2.0 nC. (1 nC $=10^{-9}$ C)',
   [P(2, 3, r'解釋為何球會在兩板之間來回擺動。', r'Explain why the ball swings back and forth between the plates.',
      r'球接觸 X 時帶正電，被 X 排斥並被 Y 吸引，移向 Y。\quad 1\\ 球接觸 Y 時（失去正電荷並）帶負電，被 Y 排斥並被 X 吸引，移回 X；過程不斷重複。\quad 1',
      r'On touching X the ball becomes positive, is repelled by X and attracted by Y, so it moves to Y. \quad 1\\ On touching Y it (loses its positive charge and) becomes negative, is repelled by Y and attracted by X, so it moves back; this repeats. \quad 1', '1+1'),
    P(2, 2, r'球在兩板之間（遠離板邊）時，計算它所受電力的量值。', r'Calculate the magnitude of the electric force on the ball when it is between the plates (away from the edges).',
      r'$E=\dfrac{4000}{0.080}=%s$ V m$^{-1}$ \quad 1M\\ $F=qE=%s$ N \quad 1A' % (sci(E_12, 2), sci(F_12, 2)),
      r'$E=\dfrac{4000}{0.080}=%s$ V m$^{-1}$ \quad 1M\\ $F=qE=%s$ N \quad 1A' % (sci(E_12, 2), sci(F_12, 2)), '1M+1A'),
    P(2, 2, r'計算球由一塊板移到另一塊板的過程中，電場對球所作的功。', r'Calculate the work done on the ball by the electric field as it moves from one plate to the other.',
      r'$W=qV=(2.0\times10^{-9})(4000)$ \quad 1M\\ $=%s$ J \quad 1A' % sci(W_12, 2),
      r'$W=qV=(2.0\times10^{-9})(4000)$ \quad 1M\\ $=%s$ J \quad 1A' % sci(W_12, 2), '1M+1A')],
   fig_zh=pingfig('zh'), fig_en=pingfig('en'), **F1)


# SQ13 三塊板：先加速後減速
K13a = e * 500
K13b = e * (500 - 300)
v_13 = math.sqrt(2 * K13b / me)


def threefig(L):
    zh = L == 'zh'
    H = 2.6
    b = PIC
    for x, lab in ((0, 'A'), (2.6, 'B'), (5.2, 'C')):
        if x == 2.6:
            b += r'\draw[line width=2.2pt] (%.2f,0) -- (%.2f,1.18) (%.2f,1.42) -- (%.2f,%.2f);' % (x, x, x, x, H)
        else:
            b += r'\draw[line width=2.2pt] (%.2f,0) -- (%.2f,%.2f);' % (x, x, H)
        b += r'\node[above,inner sep=3pt] at (%.2f,%.2f) {%s};' % (x, H, lab)
    yb = -0.9
    # A–B：B 為正（長線靠 B）
    s, xl, xr = cell_h(1.3, yb, left_pos=False)
    b += r'\draw (0,0) -- (0,%.2f) -- (%.3f,%.2f); \draw (%.3f,%.2f) -- (2.6,%.2f) -- (2.6,0);' % (yb, xl, yb, xr, yb, yb)
    b += s + r'\node[below,inner sep=5pt] at (1.3,%.2f) {500 V};' % (yb - 0.2)
    # B–C：B 為正（長線靠 B）
    s, xl, xr = cell_h(3.9, yb, left_pos=True)
    b += r'\draw (2.6,%.2f) -- (%.3f,%.2f); \draw (%.3f,%.2f) -- (5.2,%.2f) -- (5.2,0);' % (yb, xl, yb, xr, yb, yb)
    b += s + r'\node[below,inner sep=5pt] at (3.9,%.2f) {300 V};' % (yb - 0.2)
    b += ball(0.3, 1.3, '-', r=0.12) + r'\node[right,inner sep=3pt,font=\footnotesize] at (0.42,1.3) {%s};' % ('電子' if zh else 'electron')
    return b + END


SQ(3, r'在真空中有三塊平行金屬板 A、B 和 C，B 的中央有一個小孔。A 與 B 之間的電壓為 500 V，B 與 C 之間的電壓為 300 V，兩個電源的接法如圖 1 所示。一粒電子在 A 旁由靜止釋放。不計重力。' + CZ,
   r'In a vacuum there are three parallel metal plates A, B and C; there is a small hole at the centre of B. The voltage between A and B is 500 V and that between B and C is 300 V; the two supplies are connected as shown in Figure 1. An electron is released from rest next to A. Neglect gravity. ' + CE,
   [P(1, 1, r'計算電子到達 B 時的動能。', r'Calculate the kinetic energy of the electron when it reaches B.',
      r'$eV=(1.60\times10^{-19})(500)=%s$ J \quad 1A' % sci(K13a, 2), r'$eV=(1.60\times10^{-19})(500)=%s$ J \quad 1A' % sci(K13a, 2), '1A'),
    P(2, 3, r'電子穿過 B 的小孔後移向 C。解釋電子在 B 與 C 之間會加速還是減速，並求電子到達 C 時的動能。',
      r'After passing through the hole in B, the electron moves towards C. Explain whether it speeds up or slows down between B and C, and find its kinetic energy when it reaches C.',
      r'B 接到 300 V 電源的正極，C 接到負極，B 與 C 之間的電場由 B 指向 C；電子受力指向 B，與運動方向相反，所以減速。\quad 1\\ 動能 $=%s-(1.60\times10^{-19})(300)=%s$ J \quad 1A' % (sci(K13a, 2), sci(K13b, 2)),
      r'B is connected to the positive terminal of the 300 V supply and C to the negative, so the field between B and C points from B to C; the force on the electron points back towards B, opposite to its motion: it slows down. \quad 1\\ KE $=%s-(1.60\times10^{-19})(300)=%s$ J \quad 1A' % (sci(K13a, 2), sci(K13b, 2)), '1+1A'),
    P(2, 2, r'求電子到達 C 時的速率。', r'Find the speed of the electron when it reaches C.',
      r'$\dfrac{1}{2}(9.11\times10^{-31})v^2=%s$ \quad 1M\\ $v=%s$ m s$^{-1}$ \quad 1A' % (sci(K13b, 2), sci(v_13)),
      r'$\dfrac{1}{2}(9.11\times10^{-31})v^2=%s$ \quad 1M\\ $v=%s$ m s$^{-1}$ \quad 1A' % (sci(K13b, 2), sci(v_13)), '1M+1A'),
    P(2, 3, r'若把 B 與 C 之間的電壓增至 600 V，電子會否到達 C？試解釋。', r'If the voltage between B and C is increased to 600 V, will the electron reach C? Explain.',
      r'不會。\quad 1\\ 要到達 C，電子要克服的功 $=(1.60\times10^{-19})(600)=9.6\times10^{-17}$ J，大於它在 B 的動能 $8.0\times10^{-17}$ J；電子在到達 C 前停下並折返 B。\quad 1',
      r'No. \quad 1\\ To reach C the electron must do work $=(1.60\times10^{-19})(600)=9.6\times10^{-17}$ J against the field, more than its KE of $8.0\times10^{-17}$ J at B; it stops before C and returns towards B. \quad 1', '1+1')],
   fig_zh=threefig('zh'), fig_en=threefig('en'), **F1)

# SQ14 靜電分選礦物
E_14, q_14, m_14 = 5.0e5, 1.0e-11, 1.0e-6
F_14 = q_14 * E_14
ax_14 = F_14 / m_14
t_14 = math.sqrt(2 * 0.20 / g)
x_14 = 0.5 * ax_14 * t_14 ** 2


def sortfig(L):
    zh = L == 'zh'
    ex = ball(2.4, 3.3, '', r=0.09) + arr(2.4, 3.15, 2.4, 2.5, 'thin')
    ex += r'\node[right,inner sep=3pt,font=\footnotesize] at (2.5,3.3) {%s};' % ('帶電粒子' if zh else 'charged particle')
    return vplates(W=4.8, H=3.6, left='+', supply='', sep='0.30 m', names=('P', 'Q'), extra=ex)


SQ(3, r'在一部靜電分選機中，帶電的礦物粒子在兩塊豎直的平行金屬板 P 和 Q 正中的頂部由靜止開始下落，如圖 1 所示。兩板相距 0.30 m，P 帶正電，兩板之間的電場強度為 $5.0\times10^{5}$ V m$^{-1}$。某粒子的質量為 $1.0\times10^{-6}$ kg，帶 $+1.0\times10^{-11}$ C 的電荷。不計空氣阻力。（$g=9.81$ m s$^{-2}$）',
   r'In an electrostatic separator, charged mineral particles start to fall from rest at the top, midway between two vertical parallel metal plates P and Q, as shown in Figure 1. The plates are 0.30 m apart, P is positive, and the electric field strength between the plates is $5.0\times10^{5}$ V m$^{-1}$. A certain particle has a mass of $1.0\times10^{-6}$ kg and a charge of $+1.0\times10^{-11}$ C. Neglect air resistance. ($g=9.81$ m s$^{-2}$)',
   [P(1, 1, r'這粒子會偏向哪一塊板？', r'Towards which plate will this particle be deflected?',
      r'Q（負極板）\quad 1', r'Q (the negative plate) \quad 1', '1'),
    P(2, 2, r'計算粒子因電力而產生的水平加速度。', r'Calculate the horizontal acceleration of the particle due to the electric force.',
      r'$F=qE=(1.0\times10^{-11})(5.0\times10^{5})=%s$ N \quad 1M\\ $a=\dfrac{F}{m}=%s$ m s$^{-2}$ \quad 1A' % (sci(F_14, 2), sf(ax_14, 2)),
      r'$F=qE=(1.0\times10^{-11})(5.0\times10^{5})=%s$ N \quad 1M\\ $a=\dfrac{F}{m}=%s$ m s$^{-2}$ \quad 1A' % (sci(F_14, 2), sf(ax_14, 2)), '1M+1A'),
    P(1, 2, r'解釋為何粒子在豎直方向的運動不受電場影響。', r'Explain why the vertical motion of the particle is not affected by the field.',
      r'電力是水平的，沒有豎直分量；豎直方向只受重力，加速度仍為 $g$。\quad 1',
      r'The electric force is horizontal with no vertical component; vertically only gravity acts, so the vertical acceleration is still $g$. \quad 1', '1'),
    P(3, 4, r'求粒子下落 0.20 m 時的水平位移。', r'Find the horizontal displacement of the particle when it has fallen 0.20 m.',
      r'$0.20=\dfrac{1}{2}(9.81)t^2$，$t=%s$ s \quad 1M\\ $x=\dfrac{1}{2}a t^2=\dfrac{1}{2}(%s)(%s)^2$ \quad 1M\\ $=%s$ m（向 Q）\quad 1A' % (sf(t_14), sf(ax_14, 2), sf(t_14), sf(x_14)),
      r'$0.20=\dfrac{1}{2}(9.81)t^2$, $t=%s$ s \quad 1M\\ $x=\dfrac{1}{2}a t^2=\dfrac{1}{2}(%s)(%s)^2$ \quad 1M\\ $=%s$ m (towards Q) \quad 1A' % (sf(t_14), sf(ax_14, 2), sf(t_14), sf(x_14)), '1M+1M+1A')],
   fig_zh=sortfig('zh'), fig_en=sortfig('en'), **F1)
assert x_14 < 0.15

# SQ15 板邊
E_15 = 1200 / 0.030
SQ(1, r'兩塊水平的平行金屬板相距 3.0 cm，連接到 1.2 kV 的電源，上板帶正電，如圖 1 所示。P 在兩板正中，Q 靠近下板，兩點都遠離板邊；R 在兩板右邊緣外不遠處。',
   r'Two horizontal parallel metal plates 3.0 cm apart are connected to a 1.2 kV supply, with the upper plate positive, as shown in Figure 1. P is midway between the plates and Q is near the lower plate, both far from the edges; R is just outside the right-hand edges of the plates.',
   [P(2, 2, r'計算 P 點的電場強度。', r'Calculate the electric field strength at P.',
      r'$E=\dfrac{1200}{0.030}$ \quad 1M\\ $=%s$ V m$^{-1}$ \quad 1A' % sci(E_15, 2), r'$E=\dfrac{1200}{0.030}$ \quad 1M\\ $=%s$ V m$^{-1}$ \quad 1A' % sci(E_15, 2), '1M+1A'),
    P(2, 2, r'比較 Q 點與 P 點的電場強度，並解釋。', r'Compare the electric field strength at Q with that at P. Explain.',
      r'相同。\quad 1\\ 兩板之間（遠離板邊）是均勻電場，電場線平行而且間距相等。\quad 1',
      r'The same. \quad 1\\ The field between the plates (away from the edges) is uniform: the field lines are parallel and equally spaced. \quad 1', '1+1'),
    P(1, 2, r'R 點的電場強度比 P 點的大、小還是相同？', r'Is the electric field strength at R greater than, smaller than or the same as that at P?',
      r'較小（板邊外的電場線向外彎而較疏）\quad 1', r'Smaller (outside the edges the field lines spread out and are further apart) \quad 1', '1')],
   fig=hplates(W=5.0, H=2.0, top='+', supply='1.2 kV', sep='3.0 cm', bx=1.9, extra=dot(2.5, 1.0, 'P') + dot(1.6, 0.3, 'Q') + dot(5.35, 1.0, 'R')), **F1)

# SQ16 空氣擊穿
rows16 = [(3.0, 1.0), (4.5, 1.5), (6.0, 2.0), (7.5, 2.5)]
Eb16 = 7.5e3 / 2.5e-3
dmax16 = 12e3 / Eb16
SQ(2, r'一名學生把兩塊平行金屬板接到一個可變的 E.H.T. 電源，在不同電壓 $V$ 下，慢慢把兩板移近，記錄剛出現火花時的板距 $d$。結果如圖 1 的表所示。',
   r'A student connects two parallel metal plates to a variable E.H.T. supply. For different voltages $V$, she slowly moves the plates closer and records the separation $d$ at which a spark first appears. The results are shown in the table in Figure 1.',
   [P(2, 3, r'利用表中的數據，證明空氣在某一個電場強度下被擊穿，並求這電場強度。', r'Use the data in the table to show that air breaks down at a certain field strength, and find this field strength.',
      r'各組 $\dfrac{V}{d}$ 都等於 $\dfrac{3.0\times10^{3}}{1.0\times10^{-3}}=3.0\times10^{6}$ V m$^{-1}$（例如 $\dfrac{6.0\times10^{3}}{2.0\times10^{-3}}$ 亦相同）\quad 1\\ 擊穿電場強度 $=%s$ V m$^{-1}$ \quad 1A' % sci(Eb16, 2),
      r'For every set $\dfrac{V}{d}=\dfrac{3.0\times10^{3}}{1.0\times10^{-3}}=3.0\times10^{6}$ V m$^{-1}$ (e.g. $\dfrac{6.0\times10^{3}}{2.0\times10^{-3}}$ is the same) \quad 1\\ Breakdown field strength $=%s$ V m$^{-1}$ \quad 1A' % sci(Eb16, 2), '1+1A'),
    P(2, 2, r'預測電壓為 12 kV 時剛出現火花的板距。', r'Predict the separation at which a spark first appears when the voltage is 12 kV.',
      r'$d=\dfrac{V}{E}=\dfrac{12\times10^{3}}{3.0\times10^{6}}$ \quad 1M\\ $=%s$ m（4.0 mm）\quad 1A' % sci(dmax16, 2),
      r'$d=\dfrac{V}{E}=\dfrac{12\times10^{3}}{3.0\times10^{6}}$ \quad 1M\\ $=%s$ m (4.0 mm) \quad 1A' % sci(dmax16, 2), '1M+1A'),
    P(1, 2, r'寫出一項這個實驗的安全措施。', r'State one safety precaution for this experiment.',
      r'移動金屬板時使用絕緣手柄（或：調整前先關掉電源）。\quad 1', r'Move the plates using insulated handles (or: switch off the supply before making adjustments). \quad 1', '1')],
   fig_zh=tabfig([[r'$V$ / kV'] + [sf(a, 2) for a, b in rows16], [r'$d$ / mm'] + [sf(b, 2) for a, b in rows16]], '|c|c|c|c|c|'),
   fig_en=tabfig([[r'$V$ / kV'] + [sf(a, 2) for a, b in rows16], [r'$d$ / mm'] + [sf(b, 2) for a, b in rows16]], '|c|c|c|c|c|'), **F1)

# SQ17 電子在減速電場中停下
u17, V17, d17 = 5.0e6, 100, 0.020
K17 = 0.5 * me * u17 ** 2
x17 = K17 / (e * V17 / d17)


def p17fig(L):
    zh = L == 'zh'
    ex = ball(-1.7, 1.4, '-', r=0.12) + arr(-1.55, 1.4, -0.15, 1.4, 'thin') + r'\node[above,inner sep=4pt] at (-1.7,1.55) {%s};' % ('電子' if zh else 'electron')
    return vplates(W=3.2, H=2.8, left='+', supply='100 V', sep='2.0 cm', names=('X', 'Y'), gap_left=1.4, extra=ex)


SQ(2, r'在真空中，兩塊平行金屬板 X 和 Y 相距 2.0 cm，連接到 100 V 的電源，X 帶正電。一粒電子以 $5.0\times10^{6}$ m s$^{-1}$ 的速率穿過 X 上的小孔，垂直於板射向 Y，如圖 1 所示。不計重力。' + CZ,
   r'In a vacuum, two parallel metal plates X and Y 2.0 cm apart are connected to a 100 V supply, with X positive. An electron passes through a small hole in X with a speed of $5.0\times10^{6}$ m s$^{-1}$, moving perpendicular to the plates towards Y, as shown in Figure 1. Neglect gravity. ' + CE,
   [P(1, 1, r'寫出電子在兩板之間所受電力的方向。', r'State the direction of the electric force on the electron between the plates.',
      r'指向 X（與電子的運動方向相反）\quad 1', r'Towards X (opposite to the motion of the electron) \quad 1', '1'),
    P(2, 3, r'利用計算說明電子不能到達 Y。', r'Show by calculation that the electron cannot reach Y.',
      r'電子的動能 $=\dfrac{1}{2}(9.11\times10^{-31})(5.0\times10^{6})^2=%s$ J \quad 1\\ 到達 Y 需克服的功 $=eV=1.6\times10^{-17}$ J，大於電子的動能，所以不能到達 Y。\quad 1' % sci(K17),
      r'KE of electron $=\dfrac{1}{2}(9.11\times10^{-31})(5.0\times10^{6})^2=%s$ J \quad 1\\ Work needed to reach Y $=eV=1.6\times10^{-17}$ J, which is larger than the KE, so it cannot reach Y. \quad 1' % sci(K17), '1+1'),
    P(2, 3, r'求電子在瞬時靜止前，離開 X 的距離。', r'Find the distance from X at which the electron momentarily comes to rest.',
      r'$F=eE=(1.60\times10^{-19})\dfrac{100}{0.020}=8.0\times10^{-16}$ N \quad 1M\\ $x=\dfrac{%s}{8.0\times10^{-16}}=%s$ m \quad 1A' % (sci(K17), sci(x17)),
      r'$F=eE=(1.60\times10^{-19})\dfrac{100}{0.020}=8.0\times10^{-16}$ N \quad 1M\\ $x=\dfrac{%s}{8.0\times10^{-16}}=%s$ m \quad 1A' % (sci(K17), sci(x17)), '1M+1A'),
    P(1, 2, r'描述電子其後的運動。', r'Describe the subsequent motion of the electron.',
      r'電子向 X 加速返回，以 $5.0\times10^{6}$ m s$^{-1}$ 的速率由小孔離開。\quad 1',
      r'It accelerates back towards X and leaves through the hole at $5.0\times10^{6}$ m s$^{-1}$. \quad 1', '1')],
   fig_zh=p17fig('zh'), fig_en=p17fig('en'), **F1)

# SQ18 空氣清新機（豎直板）
E_18 = 6000 / 0.012
F_18 = 50 * e * E_18


def p18fig(L):
    zh = L == 'zh'
    ex = ball(1.6, 1.5, '-', r=0.12) + r'\node[below,inner sep=4pt,font=\footnotesize] at (1.6,1.38) {%s};' % ('塵粒' if zh else 'dust')
    ex += arr(1.6, 3.6, 1.6, 2.9, 'thin') + r'\node[right,inner sep=3pt,font=\footnotesize] at (1.65,3.45) {%s};' % ('氣流' if zh else 'air flow')
    return vplates(W=3.2, H=3.0, left='-', supply='6.0 kV', sep='1.2 cm', names=('A', 'B'), extra=ex)


SQ(1, r'某空氣清新機內有兩塊豎直的平行金屬板 A 和 B，相距 1.2 cm，連接到 6.0 kV 的電源，A 接到電源的負極，如圖 1 所示。空氣中的塵粒先帶上負電，再隨氣流在兩板之間通過。（$e=1.60\times10^{-19}$ C）',
   r'An air purifier contains two vertical parallel metal plates A and B, 1.2 cm apart and connected to a 6.0 kV supply, with A connected to the negative terminal, as shown in Figure 1. Dust particles in the air are first given a negative charge and then carried between the plates by the air flow. ($e=1.60\times10^{-19}$ C)',
   [P(1, 1, r'塵粒會被吸到哪一塊板？', r'To which plate are the dust particles attracted?',
      r'B（正極板）\quad 1', r'B (the positive plate) \quad 1', '1'),
    P(2, 2, r'計算兩板之間的電場強度。', r'Calculate the electric field strength between the plates.',
      r'$E=\dfrac{6000}{0.012}$ \quad 1M\\ $=%s$ V m$^{-1}$ \quad 1A' % sci(E_18, 2), r'$E=\dfrac{6000}{0.012}$ \quad 1M\\ $=%s$ V m$^{-1}$ \quad 1A' % sci(E_18, 2), '1M+1A'),
    P(2, 2, r'一粒塵粒帶有 50 粒過剩電子。計算它在兩板之間所受電力的量值。', r'A dust particle carries 50 excess electrons. Calculate the magnitude of the electric force on it between the plates.',
      r'$q=50(1.60\times10^{-19})=8.0\times10^{-18}$ C \quad 1M\\ $F=qE=%s$ N \quad 1A' % sci(F_18, 2),
      r'$q=50(1.60\times10^{-19})=8.0\times10^{-18}$ C \quad 1M\\ $F=qE=%s$ N \quad 1A' % sci(F_18, 2), '1M+1A')],
   fig_zh=p18fig('zh'), fig_en=p18fig('en'), **F1)


# SQ19 F 與 d 的關係（表）
V_19, q_19 = 3000, 4.0e-9
ds19 = [2.0, 3.0, 4.0, 5.0, 6.0]
Fs19 = [q_19 * V_19 / (x / 100) * 1e3 for x in ds19]   # mN
SQ(2, r'一名學生把一個帶電的細小球體固定在兩塊平行金屬板正中，兩板之間的電壓保持在 3.0 kV。她改變板距 $d$，並量度球體所受的電力 $F$，結果如圖 1 的表所示。',
   r'A student fixes a small charged sphere midway between two parallel metal plates; the voltage across the plates is kept at 3.0 kV. She varies the plate separation $d$ and measures the electric force $F$ on the sphere. The results are shown in the table in Figure 1.',
   [P(2, 3, r'利用表中的數據，證明 $F$ 與 $d$ 成反比。', r'Use the data in the table to show that $F$ is inversely proportional to $d$.',
      r'計算各組的 $F\times d$：例如 $0.60\times2.0=0.40\times3.0=0.30\times4.0=\cdots=1.2$（mN cm）\quad 1\\ 各組乘積相同，所以 $F\propto\dfrac{1}{d}$。\quad 1',
      r'Calculate $F\times d$ for each set, e.g. $0.60\times2.0=0.40\times3.0=0.30\times4.0=\cdots=1.2$ (mN cm) \quad 1\\ The products are all equal, so $F\propto\dfrac{1}{d}$. \quad 1', '1+1'),
    P(2, 3, r'求球體所帶電荷的量值。', r'Find the magnitude of the charge on the sphere.',
      r'$F=\dfrac{qV}{d}$：$0.60\times10^{-3}=\dfrac{q(3000)}{0.020}$ \quad 1M\\ $q=%s$ C \quad 1A' % sci(q_19, 2),
      r'$F=\dfrac{qV}{d}$: $0.60\times10^{-3}=\dfrac{q(3000)}{0.020}$ \quad 1M\\ $q=%s$ C \quad 1A' % sci(q_19, 2), '1M+1A'),
    P(1, 2, r'解釋為何球體要放在遠離板邊的位置。', r'Explain why the sphere should be placed far from the edges of the plates.',
      r'板邊附近的電場不均勻（較弱），$E=\dfrac{V}{d}$ 不適用。\quad 1', r'Near the edges the field is not uniform (it is weaker), so $E=\dfrac{V}{d}$ does not apply. \quad 1', '1')],
   fig_zh=tabfig([[r'$d$ / cm'] + [sf(x, 2) for x in ds19], [r'$F$ / mN'] + [sf(f, 2) for f in Fs19]], '|c|c|c|c|c|c|'),
   fig_en=tabfig([[r'$d$ / cm'] + [sf(x, 2) for x in ds19], [r'$F$ / mN'] + [sf(f, 2) for f in Fs19]], '|c|c|c|c|c|c|'), **F1)
assert abs(Fs19[0] - 0.60) < 1e-9

# SQ20 剪斷吊線
m_20, q_20, V_20, d_20 = 0.50e-3, 20e-9, 9000, 0.060
E_20 = V_20 / d_20
F_20 = q_20 * E_20
th_20 = math.degrees(math.atan(F_20 / (m_20 * g)))
a_20 = math.sqrt(g ** 2 + (F_20 / m_20) ** 2)
SQ(3, r'一個質量為 0.50 g、帶 $+20$ nC 的細小球體用絕緣線吊在兩塊豎直的平行金屬板之間。兩板相距 6.0 cm，連接到 9.0 kV 的電源，左板帶正電。球體在真空中平衡時，絕緣線與豎直方向成角 $\theta$，如圖 1 所示。（$g=9.81$ m s$^{-2}$；1 nC $=10^{-9}$ C）',
   r'A small sphere of mass 0.50 g carrying a charge of $+20$ nC hangs on an insulating thread between two vertical parallel metal plates. The plates are 6.0 cm apart and connected to a 9.0 kV supply, with the left plate positive. In equilibrium in a vacuum, the thread makes an angle $\theta$ with the vertical, as shown in Figure 1. ($g=9.81$ m s$^{-2}$; 1 nC $=10^{-9}$ C)',
   [P(1, 1, r'計算兩板之間的電場強度。', r'Calculate the electric field strength between the plates.',
      r'$E=\dfrac{9000}{0.060}=%s$ V m$^{-1}$ \quad 1A' % sci(E_20, 2), r'$E=\dfrac{9000}{0.060}=%s$ V m$^{-1}$ \quad 1A' % sci(E_20, 2), '1A'),
    P(3, 4, r'求 $\theta$。', r'Find $\theta$.',
      r'$F=qE=(20\times10^{-9})(%s)=%s$ N \quad 1M\\ $\tan\theta=\dfrac{F}{mg}=\dfrac{%s}{(0.50\times10^{-3})(9.81)}$ \quad 1M\\ $\theta=%s^\circ$ \quad 1A' % (sci(E_20, 2), sci(F_20, 2), sci(F_20, 2), sf(th_20)),
      r'$F=qE=(20\times10^{-9})(%s)=%s$ N \quad 1M\\ $\tan\theta=\dfrac{F}{mg}=\dfrac{%s}{(0.50\times10^{-3})(9.81)}$ \quad 1M\\ $\theta=%s^\circ$ \quad 1A' % (sci(E_20, 2), sci(F_20, 2), sci(F_20, 2), sf(th_20)), '1M+1M+1A'),
    P(3, 4, r'現在把絕緣線剪斷。描述球體其後的路徑（假設它未撞到金屬板），並求其加速度的量值。', r'The thread is now cut. Describe the subsequent path of the sphere (assume it does not hit a plate) and find the magnitude of its acceleration.',
      r'球體由靜止開始，受恆定的合力（重量與電力的合力），沿直線運動，方向與原來的絕緣線相同（向右下方、與豎直成 $\theta$）。\quad 1\\ $a=\sqrt{g^2+\left(\dfrac{F}{m}\right)^2}=\sqrt{9.81^2+%s^2}$ \quad 1M\\ $=%s$ m s$^{-2}$ \quad 1A' % (sf(F_20 / m_20, 2), sf(a_20)),
      r'The sphere starts from rest under a constant resultant force (of the weight and the electric force), so it moves in a straight line along the original direction of the thread (down to the right, at $\theta$ to the vertical). \quad 1\\ $a=\sqrt{g^2+\left(\dfrac{F}{m}\right)^2}=\sqrt{9.81^2+%s^2}$ \quad 1M\\ $=%s$ m s$^{-2}$ \quad 1A' % (sf(F_20 / m_20, 2), sf(a_20)), '1+1M+1A')],
   fig=thread_fig('zh', W=4.0, H=3.2, left='+', supply='9.0 kV', sep='6.0 cm', th=31, sign='+', L0=1.6), **F1)

# SQ21 定義及單位
E_21 = 2400 / 0.016
F_21 = 3.0e-9 * E_21
SQ(1, r'本題有關電場強度的定義及單位。',
   r'This question is about the definition and units of electric field strength.',
   [P(1, 2, r'寫出電場中某一點的電場強度的定義。', r'Define the electric field strength at a point in an electric field.',
      r'放在該點的單位正電荷所受的電力（$E=\dfrac{F}{q}$）\quad 1', r'The electric force per unit positive charge placed at that point ($E=\dfrac{F}{q}$) \quad 1', '1'),
    P(2, 3, r'利用 $W=Fd$ 及電場對電荷所作的功 $W=qV$，證明 V m$^{-1}$ 與 N C$^{-1}$ 是相同的單位。', r'Using $W=Fd$ and the work done on a charge by a field, $W=qV$, show that V m$^{-1}$ and N C$^{-1}$ are equivalent units.',
      r'由 $W=qV$，1 V $=1$ J C$^{-1}$；由 $W=Fd$，1 J $=1$ N m \quad 1\\ 1 V m$^{-1}$ $=1$ J C$^{-1}$ m$^{-1}=1$ N m C$^{-1}$ m$^{-1}=1$ N C$^{-1}$ \quad 1',
      r'From $W=qV$, 1 V $=1$ J C$^{-1}$; from $W=Fd$, 1 J $=1$ N m \quad 1\\ 1 V m$^{-1}$ $=1$ J C$^{-1}$ m$^{-1}=1$ N m C$^{-1}$ m$^{-1}=1$ N C$^{-1}$ \quad 1', '1+1'),
    P(2, 2, r'兩塊平行金屬板相距 1.6 cm，電壓為 2.4 kV。計算兩板之間的電場強度，以及一個 $+3.0$ nC 的電荷在兩板之間所受電力的量值。（1 nC $=10^{-9}$ C）',
      r'Two parallel metal plates 1.6 cm apart have a voltage of 2.4 kV across them. Calculate the electric field strength between the plates, and the magnitude of the electric force on a charge of $+3.0$ nC between them. (1 nC $=10^{-9}$ C)',
      r'$E=\dfrac{2400}{0.016}=%s$ V m$^{-1}$ \quad 1A\\ $F=qE=%s$ N \quad 1A' % (sci(E_21, 2), sci(F_21, 2)),
      r'$E=\dfrac{2400}{0.016}=%s$ V m$^{-1}$ \quad 1A\\ $F=qE=%s$ N \quad 1A' % (sci(E_21, 2), sci(F_21, 2)), '1A+1A')])

# SQ22 質子與 α 粒子
Kp22, Ka22 = e * 2000, 2 * e * 2000
vp22, va22 = math.sqrt(2 * Kp22 / mp), math.sqrt(2 * Ka22 / ma)


def p22fig(L):
    zh = L == 'zh'
    ex = ball(0.35, 1.9, '+', r=0.13) + r'\node[right,inner sep=4pt,font=\footnotesize] at (0.5,1.9) {%s};' % ('質子' if zh else 'proton')
    ex += ball(0.35, 0.9, '+', r=0.13) + r'\node[right,inner sep=4pt,font=\footnotesize] at (0.5,0.9) {$\alpha$ %s};' % ('粒子' if zh else 'particle')
    return vplates(W=3.2, H=2.8, left='+', supply='2.0 kV', extra=ex)


SQ(2, r'在真空中，一粒質子和一粒 $\alpha$ 粒子在兩塊平行金屬板的正極板旁由靜止釋放，兩板之間的電壓為 2.0 kV，如圖 1 所示。不計重力。（$e=1.60\times10^{-19}$ C；質子：電荷 $+e$，質量 $1.67\times10^{-27}$ kg；$\alpha$ 粒子：電荷 $+2e$，質量 $6.64\times10^{-27}$ kg）',
   r'In a vacuum, a proton and an $\alpha$ particle are released from rest next to the positive plate of two parallel metal plates. The voltage across the plates is 2.0 kV, as shown in Figure 1. Neglect gravity. ($e=1.60\times10^{-19}$ C; proton: charge $+e$, mass $1.67\times10^{-27}$ kg; $\alpha$ particle: charge $+2e$, mass $6.64\times10^{-27}$ kg)',
   [P(2, 2, r'計算兩粒粒子到達負極板時的動能。', r'Calculate the kinetic energy of each particle when it reaches the negative plate.',
      r'質子：$eV=%s$ J \quad 1A\\ $\alpha$ 粒子：$2eV=%s$ J \quad 1A' % (sci(Kp22, 2), sci(Ka22, 2)),
      r'Proton: $eV=%s$ J \quad 1A\\ $\alpha$ particle: $2eV=%s$ J \quad 1A' % (sci(Kp22, 2), sci(Ka22, 2)), '1A+1A'),
    P(3, 4, r'計算兩粒粒子到達負極板時的速率。', r'Calculate the speed of each particle when it reaches the negative plate.',
      r'$v=\sqrt{\dfrac{2K}{m}}$ \quad 1M\\ 質子：$v=%s$ m s$^{-1}$ \quad 1A\\ $\alpha$ 粒子：$v=%s$ m s$^{-1}$ \quad 1A' % (sci(vp22), sci(va22)),
      r'$v=\sqrt{\dfrac{2K}{m}}$ \quad 1M\\ Proton: $v=%s$ m s$^{-1}$ \quad 1A\\ $\alpha$ particle: $v=%s$ m s$^{-1}$ \quad 1A' % (sci(vp22), sci(va22)), '1M+1A+1A'),
    P(2, 3, r'哪一粒粒子先到達負極板？試解釋。', r'Which particle reaches the negative plate first? Explain.',
      r'質子。\quad 1\\ 質子的 $\dfrac{q}{m}$ 較大，加速度 $a=\dfrac{qE}{m}$ 較大，走同一段距離所需時間較短。\quad 1',
      r'The proton. \quad 1\\ The proton has a larger $\dfrac{q}{m}$, so its acceleration $a=\dfrac{qE}{m}$ is larger and it takes less time to cover the same distance. \quad 1', '1+1')],
   fig_zh=p22fig('zh'), fig_en=p22fig('en'), **F1)

# SQ23 蜜蜂
F_23 = 30e-12 * 120
W_23 = 1.0e-4 * g
SQ(1, r'在晴朗天氣下，地面附近有一個方向豎直向下的大氣電場，電場強度約為 120 N C$^{-1}$，可視為均勻電場。一隻質量為 $1.0\times10^{-4}$ kg 的蜜蜂在飛行時帶有 $+30$ pC 的電荷。（1 pC $=10^{-12}$ C；$g=9.81$ m s$^{-2}$）',
   r'In fine weather there is an atmospheric electric field near the ground, directed vertically downwards, of strength about 120 N C$^{-1}$; it may be treated as uniform. A bee of mass $1.0\times10^{-4}$ kg carries a charge of $+30$ pC while flying. (1 pC $=10^{-12}$ C; $g=9.81$ m s$^{-2}$)',
   [P(2, 2, r'計算蜜蜂所受電力的量值，並寫出其方向。', r'Calculate the magnitude of the electric force on the bee and state its direction.',
      r'$F=qE=(30\times10^{-12})(120)=%s$ N \quad 1A\\ 豎直向下 \quad 1' % sci(F_23, 2),
      r'$F=qE=(30\times10^{-12})(120)=%s$ N \quad 1A\\ Vertically downwards \quad 1' % sci(F_23, 2), '1A+1'),
    P(2, 3, r'把這電力與蜜蜂的重量比較，並評論電力對蜜蜂飛行的影響。', r'Compare this force with the weight of the bee and comment on the effect of the electric force on its flight.',
      r'重量 $=(1.0\times10^{-4})(9.81)=%s$ N，電力約為重量的 $%s$ 倍 \quad 1\\ 電力遠小於重量，對飛行的影響可略去不計。\quad 1' % (sci(W_23), sci(F_23 / W_23, 2)),
      r'Weight $=(1.0\times10^{-4})(9.81)=%s$ N; the electric force is about $%s$ times the weight \quad 1\\ The electric force is far smaller than the weight, so its effect on the flight is negligible. \quad 1' % (sci(W_23), sci(F_23 / W_23, 2)), '1+1')])


# SQ24 噴墨打印機
E_24 = 1500 / 2.5e-3
F_24 = 1.2e-13 * E_24


def inkfig(L):
    zh = L == 'zh'
    ex = r'\draw[thick,fill=gray!25] (-2.2,0.6) rectangle (-1.3,1.2); \node[below,font=\footnotesize] at (-1.75,0.6) {%s};' % ('噴嘴' if zh else 'nozzle')
    ex += ball(-1.0, 0.9, '', r=0.07) + ball(-0.65, 0.9, '', r=0.07) + arr(-0.45, 0.9, 0.45, 0.9, 'thin')
    return hplates(W=4.4, H=1.8, top='+', supply='1.5 kV', extra=ex)


SQ(2, r'圖 1 顯示噴墨打印機的一部分。墨滴由噴嘴水平射出，部分墨滴帶負電。墨滴穿過兩塊水平偏轉板之間的空間，偏轉板相距 2.5 mm，電壓為 1.5 kV，上板帶正電。',
   r'Figure 1 shows part of an ink-jet printer. Ink drops are ejected horizontally from the nozzle; some drops are negatively charged. The drops pass between two horizontal deflecting plates 2.5 mm apart with a voltage of 1.5 kV across them; the upper plate is positive.',
   [P(1, 1, r'帶負電的墨滴在兩板之間向哪一方偏轉？', r'In which direction are the negatively charged drops deflected between the plates?',
      r'向上（向正極的上板）\quad 1', r'Upwards (towards the positive upper plate) \quad 1', '1'),
    P(2, 3, r'某墨滴帶 $-1.2\times10^{-13}$ C 的電荷。計算它在兩板之間所受電力的量值。', r'A drop carries a charge of $-1.2\times10^{-13}$ C. Calculate the magnitude of the electric force on it between the plates.',
      r'$E=\dfrac{1500}{2.5\times10^{-3}}=%s$ V m$^{-1}$ \quad 1M\\ $F=qE=%s$ N \quad 1A' % (sci(E_24, 2), sci(F_24, 2)),
      r'$E=\dfrac{1500}{2.5\times10^{-3}}=%s$ V m$^{-1}$ \quad 1M\\ $F=qE=%s$ N \quad 1A' % (sci(E_24, 2), sci(F_24, 2)), '1M+1A'),
    P(2, 3, r'所有墨滴的質量及速率都相同。解釋為何帶電較多的墨滴偏轉較大。', r'All drops have the same mass and speed. Explain why a drop with more charge is deflected more.',
      r'電荷越多，電力 $qE$ 越大，加速度 $\dfrac{qE}{m}$ 越大。\quad 1\\ 各墨滴在兩板之間的時間相同，所以帶電較多的墨滴偏轉較大。\quad 1',
      r'A larger charge gives a larger force $qE$ and a larger acceleration $\dfrac{qE}{m}$. \quad 1\\ Each drop spends the same time between the plates, so a drop with more charge is deflected more. \quad 1', '1+1'),
    P(1, 1, r'不帶電的墨滴會怎樣運動？', r'How do the uncharged drops move?',
      r'不受電力，沿直線穿過兩板（不偏轉）\quad 1', r'No electric force acts, so they pass straight through without deflection \quad 1', '1')],
   fig_zh=inkfig('zh'), fig_en=inkfig('en'), **F1)


# SQ25 珠子在水平軌道上
q_25, m_25, V_25 = 6.0e-9, 2.0e-3, 5000
W_25 = q_25 * V_25
v_25 = math.sqrt(2 * W_25 / m_25)


def beadfig(L):
    zh = L == 'zh'
    ex = r'\draw[thick] (0,0.55) -- (4.0,0.55); '
    for i in range(16):
        ex += r'\draw[thin] (%.2f,0.55) -- (%.2f,0.4);' % (0.1 + 0.25 * i, 0.0 + 0.25 * i)
    ex += ''
    ex += ball(3.75, 0.72, '-', r=0.15) + r'\node[above left,inner sep=2pt,font=\footnotesize] at (3.6,0.85) {%s};' % ('珠子' if zh else 'bead')
    ex += r'\node[below,font=\footnotesize] at (2.0,0.35) {%s};' % ('光滑絕緣軌道' if zh else 'smooth insulating track')
    return vplates(W=4.0, H=2.6, left='+', supply='5.0 kV', sep='10 cm', names=('X', 'Y'), extra=ex)


SQ(2, r'一顆質量為 2.0 g、帶 $-6.0$ nC 的細小珠子放在一條光滑、水平的絕緣軌道上。軌道位於兩塊豎直的平行金屬板 X 和 Y 之間，兩板相距 10 cm，連接到 5.0 kV 的電源，X 帶正電。珠子在 Y 旁由靜止釋放，如圖 1 所示。（1 nC $=10^{-9}$ C）',
   r'A small bead of mass 2.0 g carrying a charge of $-6.0$ nC is placed on a smooth horizontal insulating track. The track lies between two vertical parallel metal plates X and Y, 10 cm apart and connected to a 5.0 kV supply, with X positive. The bead is released from rest next to Y, as shown in Figure 1. (1 nC $=10^{-9}$ C)',
   [P(1, 1, r'珠子會移向哪一塊板？', r'Towards which plate does the bead move?',
      r'X \quad 1', r'X \quad 1', '1'),
    P(2, 2, r'計算珠子由 Y 移到 X 期間，電場對珠子所作的功。', r'Calculate the work done on the bead by the electric field as it moves from Y to X.',
      r'$W=qV=(6.0\times10^{-9})(5000)$ \quad 1M\\ $=%s$ J \quad 1A' % sci(W_25, 2),
      r'$W=qV=(6.0\times10^{-9})(5000)$ \quad 1M\\ $=%s$ J \quad 1A' % sci(W_25, 2), '1M+1A'),
    P(2, 2, r'求珠子到達 X 時的速率。', r'Find the speed of the bead when it reaches X.',
      r'$\dfrac{1}{2}(2.0\times10^{-3})v^2=%s$ \quad 1M\\ $v=%s$ m s$^{-1}$ \quad 1A' % (sci(W_25, 2), sf(v_25)),
      r'$\dfrac{1}{2}(2.0\times10^{-3})v^2=%s$ \quad 1M\\ $v=%s$ m s$^{-1}$ \quad 1A' % (sci(W_25, 2), sf(v_25)), '1M+1A'),
    P(2, 3, r'若把板距加倍而電壓不變，重做實驗。珠子到達 X 時的速率會怎樣？試解釋。', r'The experiment is repeated with the separation doubled and the voltage unchanged. How is the speed of the bead on reaching X affected? Explain.',
      r'速率不變。\quad 1\\ 電力減半，但移動距離加倍，電場作的功 $qV$ 不變，所以動能不變。\quad 1',
      r'The speed is unchanged. \quad 1\\ The force is halved but the distance is doubled, so the work done $qV$ and hence the KE are unchanged. \quad 1', '1+1')],
   fig_zh=beadfig('zh'), fig_en=beadfig('en'), **F1)

# SQ26 兩顆油滴
d_26 = 5.0e-3
qX26 = 2 * e
m_26 = qX26 * 400 / (g * d_26)
mstr26 = sci(m_26)
m_26 = float(mstr26.replace(r'\times10^{', 'e').replace('}', ''))
qX = m_26 * g * d_26 / 400
qY = m_26 * g * d_26 / 200
aX = g * (1 - 300 / 400)
aY = g * (300 / 200 - 1)
SQ(3, r'兩顆質量相同的油滴 X 和 Y，質量都是 $%s$ kg，先後放在兩塊相距 5.0 mm 的水平金屬板之間。調節兩板之間的電壓時，X 在 400 V 時浮着不動，Y 在 200 V 時浮着不動。兩顆油滴都帶負電。（$g=9.81$ m s$^{-2}$；$e=1.60\times10^{-19}$ C；不計空氣阻力）' % mstr26,
   r'Two oil drops X and Y of the same mass, $%s$ kg each, are placed in turn between two horizontal metal plates 5.0 mm apart. On adjusting the voltage across the plates, X stays at rest at 400 V and Y stays at rest at 200 V. Both drops are negatively charged. ($g=9.81$ m s$^{-2}$; $e=1.60\times10^{-19}$ C; neglect air resistance)' % mstr26,
   [P(2, 3, r'計算 X 所帶電荷的量值，並求它帶有多少粒過剩電子。', r'Calculate the magnitude of the charge on X and find the number of excess electrons it carries.',
      r'$q_X=\dfrac{mgd}{V}=\dfrac{(%s)(9.81)(5.0\times10^{-3})}{400}=%s$ C \quad 1A\\ 電子數目 $=\dfrac{%s}{1.60\times10^{-19}}=2$ \quad 1A' % (mstr26, sci(qX), sci(qX)),
      r'$q_X=\dfrac{mgd}{V}=\dfrac{(%s)(9.81)(5.0\times10^{-3})}{400}=%s$ C \quad 1A\\ Number of electrons $=\dfrac{%s}{1.60\times10^{-19}}=2$ \quad 1A' % (mstr26, sci(qX), sci(qX)), '1A+1A'),
    P(2, 3, r'不用再代入數據計算，解釋為何 Y 帶有 4 粒過剩電子。', r'Without substituting the data again, explain why Y carries 4 excess electrons.',
      r'浮着時 $q\dfrac{V}{d}=mg$，$m$ 和 $d$ 相同，所以 $q\propto\dfrac{1}{V}$。\quad 1\\ Y 所需電壓是 X 的一半，所以 $q_Y=2q_X=4e$，即 4 粒電子。\quad 1',
      r'At rest $q\dfrac{V}{d}=mg$; $m$ and $d$ are the same, so $q\propto\dfrac{1}{V}$. \quad 1\\ Y needs half the voltage of X, so $q_Y=2q_X=4e$, i.e. 4 electrons. \quad 1', '1+1'),
    P(3, 4, r'把兩板之間的電壓定為 300 V。求 X 和 Y 的加速度，並寫出各自的方向。', r'The voltage across the plates is set at 300 V. Find the accelerations of X and Y and state their directions.',
      r'X：電力 $=\dfrac{300}{400}mg$，$a=g\left(1-\dfrac{300}{400}\right)=%s$ m s$^{-2}$，向下 \quad 1M+1A\\ Y：電力 $=\dfrac{300}{200}mg$，$a=g\left(\dfrac{300}{200}-1\right)=%s$ m s$^{-2}$，向上 \quad 1A' % (sf(aX), sf(aY)),
      r'X: electric force $=\dfrac{300}{400}mg$, $a=g\left(1-\dfrac{300}{400}\right)=%s$ m s$^{-2}$, downwards \quad 1M+1A\\ Y: electric force $=\dfrac{300}{200}mg$, $a=g\left(\dfrac{300}{200}-1\right)=%s$ m s$^{-2}$, upwards \quad 1A' % (sf(aX), sf(aY)), '1M+1A+1A')])
assert abs(qX / e - 2) < 0.01 and abs(qY / e - 4) < 0.02

# SQ27 沿不同路徑所作的功
E_27, q_27 = 3.0e4, 2.0e-9
W_27 = q_27 * E_27 * 0.015


def pathfig(L):
    ex = dot(1.2, 1.9, 'P', 'left') + dot(3.6, 1.9, 'Q', 'below left') + dot(3.6, 0.4, 'R', 'left')
    ex += r'\draw[thick,dashed] (1.2,1.9) -- (3.6,1.9) -- (3.6,0.4);'
    ex += r'\draw[gray] (3.6,1.9) -- (4.75,1.9) (3.6,0.4) -- (4.75,0.4);' + dimv(4.6, 0.4, 1.9, '1.5 cm', 'right')
    ex += r'\draw[gray] (1.2,1.9) -- (1.2,2.45) (3.6,1.9) -- (3.6,2.45);' + dimh(1.2, 3.6, 2.32, '2.0 cm', 'above')
    return hplates(W=5.6, H=2.9, top='+', lines=False, extra=ex)


SQ(2, r'兩塊水平的平行金屬板之間有一個均勻電場，方向向下，電場強度為 $3.0\times10^{4}$ N C$^{-1}$。一個 $+2.0$ nC 的細小電荷由 P 移到 Q，再由 Q 移到 R，如圖 1 所示。PQ 與板平行，長 2.0 cm；QR 與板垂直，長 1.5 cm。（1 nC $=10^{-9}$ C）',
   r'There is a uniform electric field between two horizontal parallel metal plates, directed downwards, of strength $3.0\times10^{4}$ N C$^{-1}$. A small charge of $+2.0$ nC is moved from P to Q and then from Q to R, as shown in Figure 1. PQ is parallel to the plates and 2.0 cm long; QR is perpendicular to the plates and 1.5 cm long. (1 nC $=10^{-9}$ C)',
   [P(1, 2, r'電荷由 P 移到 Q 期間，電場對電荷作了多少功？試解釋。', r'How much work is done on the charge by the field as it moves from P to Q? Explain.',
      r'零：電力（向下）與位移（水平）垂直。\quad 1', r'Zero: the electric force (downwards) is perpendicular to the displacement (horizontal). \quad 1', '1'),
    P(2, 2, r'計算電荷由 Q 移到 R 期間，電場對電荷所作的功。', r'Calculate the work done on the charge by the field as it moves from Q to R.',
      r'$W=qEs=(2.0\times10^{-9})(3.0\times10^{4})(0.015)$ \quad 1M\\ $=%s$ J \quad 1A' % sci(W_27, 2),
      r'$W=qEs=(2.0\times10^{-9})(3.0\times10^{4})(0.015)$ \quad 1M\\ $=%s$ J \quad 1A' % sci(W_27, 2), '1M+1A'),
    P(2, 3, r'若電荷改為由 P 沿直線直接移到 R，電場所作的功是多少？試解釋。', r'If instead the charge moves directly from P to R along a straight line, how much work does the field do? Explain.',
      r'$%s$ J（與經 Q 的相同）\quad 1\\ 電力恆定、向下，功 $=$ 電力 $\times$ 沿電力方向的位移，而沿電場方向的位移仍是 1.5 cm。\quad 1' % sci(W_27, 2),
      r'$%s$ J (the same as via Q) \quad 1\\ The force is constant and downwards; work $=$ force $\times$ displacement along the force, and the displacement along the field is still 1.5 cm. \quad 1' % sci(W_27, 2), '1+1')],
   fig=pathfig('zh'), **F1)

# SQ28 簡單題
E_28 = 1000 / 0.020
F_28 = 2.0e-6 * E_28
SQ(1, r'兩塊水平的平行金屬板相距 2.0 cm，連接到 1.0 kV 的電源，上板帶正電，如圖 1 所示。',
   r'Two horizontal parallel metal plates 2.0 cm apart are connected to a 1.0 kV supply, with the upper plate positive, as shown in Figure 1.',
   [P(2, 3, r'寫出兩板之間（遠離板邊）電場線的兩項特徵。', r'State two features of the electric field lines between the plates (away from the edges).',
      r'以下任何兩項，每項 1 分：互相平行；間距相等；由上板（正）指向下板（負）；與板垂直。\quad 1+1',
      r'Any two, 1 each: parallel to each other; equally spaced; pointing from the upper (positive) plate to the lower (negative) plate; perpendicular to the plates. \quad 1+1', '1+1'),
    P(1, 1, r'計算兩板之間的電場強度。', r'Calculate the electric field strength between the plates.',
      r'$E=\dfrac{1000}{0.020}=%s$ V m$^{-1}$ \quad 1A' % sci(E_28, 2), r'$E=\dfrac{1000}{0.020}=%s$ V m$^{-1}$ \quad 1A' % sci(E_28, 2), '1A'),
    P(2, 2, r'一個帶 $+2.0$ $\mu$C 的細小球體在兩板之間。求它所受電力的量值，並寫出其方向。（1 $\mu$C $=10^{-6}$ C）', r'A small sphere carrying $+2.0$ $\mu$C is between the plates. Find the magnitude of the electric force on it and state its direction. (1 $\mu$C $=10^{-6}$ C)',
      r'$F=qE=(2.0\times10^{-6})(%s)=%s$ N \quad 1A\\ 向下 \quad 1' % (sci(E_28, 2), sf(F_28, 2)),
      r'$F=qE=(2.0\times10^{-6})(%s)=%s$ N \quad 1A\\ Downwards \quad 1' % (sci(E_28, 2), sf(F_28, 2)), '1A+1')],
   fig=hplates(W=5.0, H=2.0, top='+', supply='1.0 kV', sep='2.0 cm', lines=True, nlines=6), **F1)

# SQ29 豎直電場中的吊球張力
m_29, q_29, d_29, V_29 = 1.0e-3, 50e-9, 0.050, 8000
F_29 = q_29 * V_29 / d_29
T1_29 = m_29 * g + F_29
T2_29 = m_29 * g - F_29
V0_29 = m_29 * g * d_29 / q_29


def tensfig(L):
    zh = L == 'zh'
    ex = r'\draw[line width=1.2pt] (1.6,3.0) -- (3.0,3.0);'
    for i in range(6):
        ex += r'\draw (%.2f,3.0) -- (%.2f,3.12);' % (1.7 + 0.25 * i, 1.82 + 0.25 * i)
    ex += r'\draw[thick] (2.3,3.0) -- (2.3,0.96);' + ball(2.3, 0.82, '+', r=0.14)
    ex += r'\node[right,inner sep=3pt,font=\footnotesize] at (2.35,1.4) {%s};' % ('絕緣線' if zh else 'insulating thread')
    return hplates(W=4.6, H=2.0, top='+', supply='8.0 kV', sep='5.0 cm', gap_top=2.3, extra=ex)


SQ(3, r'一個質量為 1.0 g、帶 $+50$ nC 的細小球體用絕緣線吊着，絕緣線穿過上板的小孔，令球體位於兩塊水平的平行金屬板之間，如圖 1 所示。兩板相距 5.0 cm，連接到 8.0 kV 的電源，上板帶正電。（$g=9.81$ m s$^{-2}$；1 nC $=10^{-9}$ C）',
   r'A small sphere of mass 1.0 g carrying $+50$ nC hangs on an insulating thread that passes through a small hole in the upper plate, so that the sphere is between two horizontal parallel metal plates, as shown in Figure 1. The plates are 5.0 cm apart and connected to an 8.0 kV supply, with the upper plate positive. ($g=9.81$ m s$^{-2}$; 1 nC $=10^{-9}$ C)',
   [P(2, 3, r'計算絕緣線的張力。', r'Calculate the tension in the thread.',
      r'電力 $=\dfrac{qV}{d}=\dfrac{(50\times10^{-9})(8000)}{0.050}=%s$ N（向下）\quad 1M\\ $T=mg+F=%s$ N \quad 1A' % (sci(F_29, 2), sci(T1_29)),
      r'Electric force $=\dfrac{qV}{d}=\dfrac{(50\times10^{-9})(8000)}{0.050}=%s$ N (downwards) \quad 1M\\ $T=mg+F=%s$ N \quad 1A' % (sci(F_29, 2), sci(T1_29)), '1M+1A'),
    P(2, 2, r'把電源的兩極對調（電壓不變）。計算絕緣線現在的張力。', r'The supply connections are reversed (same voltage). Calculate the tension in the thread now.',
      r'電力向上：$T=mg-F$ \quad 1M\\ $=%s$ N \quad 1A' % sci(T2_29), r'The electric force is upwards: $T=mg-F$ \quad 1M\\ $=%s$ N \quad 1A' % sci(T2_29), '1M+1A'),
    P(2, 3, r'在兩極對調的情況下，電壓要增至多少，絕緣線的張力才會變為零？', r'With the connections reversed, to what value must the voltage be increased for the tension to become zero?',
      r'$\dfrac{qV}{d}=mg$，$V=\dfrac{mgd}{q}=\dfrac{(1.0\times10^{-3})(9.81)(0.050)}{50\times10^{-9}}$ \quad 1M\\ $=%s$ V \quad 1A' % sci(V0_29),
      r'$\dfrac{qV}{d}=mg$, $V=\dfrac{mgd}{q}=\dfrac{(1.0\times10^{-3})(9.81)(0.050)}{50\times10^{-9}}$ \quad 1M\\ $=%s$ V \quad 1A' % sci(V0_29), '1M+1A'),
    P(1, 2, r'若電壓再進一步增加，球體會怎樣？', r'What happens to the sphere if the voltage is increased further?',
      r'向上的電力大於重量，球體向上加速，絕緣線變鬆。\quad 1', r'The upward electric force exceeds the weight, so the sphere accelerates upwards and the thread goes slack. \quad 1', '1')],
   fig_zh=tensfig('zh'), fig_en=tensfig('en'), **F1)

# SQ30 改正錯誤說法
SQ(2, r'一名學生對兩塊平行金屬板之間的均勻電場作出以下三個說法。指出每個說法的錯誤，並加以解釋。',
   r'A student makes the following three statements about the uniform electric field between two parallel metal plates. Point out the mistake in each statement and explain.',
   [P(2, 3, r'「一個電荷越接近正極板，所受的電力越大。」', r'"The closer a charge is to the positive plate, the larger the electric force on it."',
      r'錯誤：電荷所受的電力在兩板之間各處都相同。\quad 1\\ 兩板之間是均勻電場，$E=\dfrac{V}{d}$ 處處相同，$F=qE$ 不變。\quad 1',
      r'Wrong: the force on the charge is the same everywhere between the plates. \quad 1\\ The field is uniform, $E=\dfrac{V}{d}$ is the same everywhere, so $F=qE$ is constant. \quad 1', '1+1'),
    P(2, 3, r'「電壓不變時，把板距加倍，電子由一塊板加速到另一塊板所得的動能也會加倍。」', r'"With the voltage unchanged, doubling the separation doubles the kinetic energy gained by an electron accelerated from one plate to the other."',
      r'錯誤：動能不變。\quad 1\\ 電力 $\dfrac{eV}{d}$ 減半而距離加倍，功 $=eV$ 不變。\quad 1',
      r'Wrong: the KE is unchanged. \quad 1\\ The force $\dfrac{eV}{d}$ is halved while the distance is doubled, so the work $eV$ is unchanged. \quad 1', '1+1'),
    P(2, 3, r'「一粒電子和一粒質子由靜止開始，由一塊板加速到另一塊板，到達時的速率相同。」', r'"An electron and a proton, each accelerated from rest from one plate to the other, arrive with the same speed."',
      r'錯誤：兩者所得的動能 $eV$ 相同，但速率不同。\quad 1\\ $v=\sqrt{\dfrac{2eV}{m}}$，電子質量小得多，所以電子的速率大得多。\quad 1',
      r'Wrong: they gain the same KE $eV$, but not the same speed. \quad 1\\ $v=\sqrt{\dfrac{2eV}{m}}$; the electron has a much smaller mass, so its speed is much greater. \quad 1', '1+1')])

# ======================================================================
# S（20）
# ======================================================================
E_s1 = 9000 / 0.015
S(1, 2, 3, r'兩塊平行金屬板相距 1.5 cm，兩板之間的電壓為 9.0 kV。求兩板之間的電場強度。',
  r'Two parallel metal plates are 1.5 cm apart and the voltage across them is 9.0 kV. Find the electric field strength between the plates.',
  r'$E=\dfrac{V}{d}=\dfrac{9.0\times10^{3}}{0.015}$ \quad 1M\\ $=%s$ V m$^{-1}$ \quad 1A' % sci(E_s1, 2),
  r'$E=\dfrac{V}{d}=\dfrac{9.0\times10^{3}}{0.015}$ \quad 1M\\ $=%s$ V m$^{-1}$ \quad 1A' % sci(E_s1, 2))

F_s2 = 3 * e * 6.0e4      # 改：避免與 D1-b4 的 α 粒子題重複，改為 Al$^{3+}$ 離子
S(1, 2, 3, r'一粒鋁離子 Al$^{3+}$（電荷 $=+3e$）在一個電場強度為 $6.0\times10^{4}$ N C$^{-1}$ 的均勻電場中。求它所受電力的量值。（$e=1.60\times10^{-19}$ C）',
  r'An aluminium ion Al$^{3+}$ (charge $=+3e$) is in a uniform electric field of strength $6.0\times10^{4}$ N C$^{-1}$. Find the magnitude of the electric force on it. ($e=1.60\times10^{-19}$ C)',
  r'$q=3(1.60\times10^{-19})=%s$ C \quad 1M\\ $F=qE=(%s)(6.0\times10^{4})=%s$ N \quad 1A' % (sci(3 * e, 2), sci(3 * e, 2), sci(F_s2, 2)),
  r'$q=3(1.60\times10^{-19})=%s$ C \quad 1M\\ $F=qE=(%s)(6.0\times10^{4})=%s$ N \quad 1A' % (sci(3 * e, 2), sci(3 * e, 2), sci(F_s2, 2)))

V_s3 = 4.0e5 * 2.5e-3
S(1, 2, 3, r'某儀器需要在兩塊相距 2.5 mm 的平行金屬板之間產生 $4.0\times10^{5}$ V m$^{-1}$ 的電場。兩板之間需要多大的電壓？',
  r'An instrument needs an electric field of $4.0\times10^{5}$ V m$^{-1}$ between two parallel metal plates 2.5 mm apart. What voltage is needed across the plates?',
  r'$V=Ed=(4.0\times10^{5})(2.5\times10^{-3})$ \quad 1M\\ $=%s$ V \quad 1A' % sf(V_s3, 2),
  r'$V=Ed=(4.0\times10^{5})(2.5\times10^{-3})$ \quad 1M\\ $=%s$ V \quad 1A' % sf(V_s3, 2))

W_s4 = 8.0e-9 * 2500
S(1, 2, 3, r'一個 $+8.0$ nC 的電荷在兩塊平行金屬板之間由正極板移到負極板，兩板之間的電壓為 2.5 kV。求電場對電荷所作的功。（1 nC $=10^{-9}$ C）',
  r'A charge of $+8.0$ nC moves from the positive plate to the negative plate of two parallel metal plates with a voltage of 2.5 kV across them. Find the work done on the charge by the electric field. (1 nC $=10^{-9}$ C)',
  r'$W=qV=(8.0\times10^{-9})(2500)$ \quad 1M\\ $=%s$ J \quad 1A' % sci(W_s4, 2),
  r'$W=qV=(8.0\times10^{-9})(2500)$ \quad 1M\\ $=%s$ J \quad 1A' % sci(W_s4, 2))

K_s5 = e * 350
S(1, 2, 3, r'在真空中，一粒電子由靜止開始，被 350 V 的電壓加速。求電子所得的動能。（$e=1.60\times10^{-19}$ C）',
  r'In a vacuum, an electron starts from rest and is accelerated through a voltage of 350 V. Find the kinetic energy gained by the electron. ($e=1.60\times10^{-19}$ C)',
  r'動能 $=eV=(1.60\times10^{-19})(350)$ \quad 1M\\ $=%s$ J \quad 1A' % sci(K_s5, 2),
  r'KE $=eV=(1.60\times10^{-19})(350)$ \quad 1M\\ $=%s$ J \quad 1A' % sci(K_s5, 2))

d_s6 = 600 / 2.0e4
S(1, 2, 3, r'兩塊平行金屬板之間的電壓為 600 V，電場強度為 $2.0\times10^{4}$ V m$^{-1}$。求兩板之間的距離，答案以 cm 表示。',
  r'The voltage across two parallel metal plates is 600 V and the electric field strength between them is $2.0\times10^{4}$ V m$^{-1}$. Find the separation of the plates in cm.',
  r'$d=\dfrac{V}{E}=\dfrac{600}{2.0\times10^{4}}=0.030$ m \quad 1M\\ $=%s$ cm \quad 1A' % sf(d_s6 * 100, 2),
  r'$d=\dfrac{V}{E}=\dfrac{600}{2.0\times10^{4}}=0.030$ m \quad 1M\\ $=%s$ cm \quad 1A' % sf(d_s6 * 100, 2))

V_s7 = 3.6e-15 * g * 4.0e-3 / (3 * e)
S(2, 3, 4, r'一顆質量為 $3.6\times10^{-15}$ kg 的油滴帶有 3 粒過剩電子，在兩塊相距 4.0 mm 的水平金屬板之間。要令油滴浮着不動，兩板之間的電壓要多大？（$g=9.81$ m s$^{-2}$；$e=1.60\times10^{-19}$ C）',
  r'An oil drop of mass $3.6\times10^{-15}$ kg carrying 3 excess electrons is between two horizontal metal plates 4.0 mm apart. What voltage across the plates is needed to keep the drop at rest? ($g=9.81$ m s$^{-2}$; $e=1.60\times10^{-19}$ C)',
  r'$q=3(1.60\times10^{-19})=4.8\times10^{-19}$ C \quad 1M\\ $\dfrac{qV}{d}=mg$，$V=\dfrac{mgd}{q}=\dfrac{(3.6\times10^{-15})(9.81)(4.0\times10^{-3})}{4.8\times10^{-19}}$ \quad 1M\\ $=%s$ V \quad 1A' % sf(V_s7),
  r'$q=3(1.60\times10^{-19})=4.8\times10^{-19}$ C \quad 1M\\ $\dfrac{qV}{d}=mg$, $V=\dfrac{mgd}{q}=\dfrac{(3.6\times10^{-15})(9.81)(4.0\times10^{-3})}{4.8\times10^{-19}}$ \quad 1M\\ $=%s$ V \quad 1A' % sf(V_s7))

a_s8 = e * (1000 / 0.020) / me
S(2, 2, 3, r'兩塊平行金屬板相距 2.0 cm，兩板之間的電壓為 1.0 kV。求一粒電子在兩板之間的加速度量值。（不計重力）' + CZ,
  r'Two parallel metal plates are 2.0 cm apart with a voltage of 1.0 kV across them. Find the magnitude of the acceleration of an electron between the plates. (Neglect gravity.) ' + CE,
  r'$E=\dfrac{1000}{0.020}=5.0\times10^{4}$ V m$^{-1}$ \quad 1M\\ $a=\dfrac{eE}{m}=%s$ m s$^{-2}$ \quad 1A' % sci(a_s8),
  r'$E=\dfrac{1000}{0.020}=5.0\times10^{4}$ V m$^{-1}$ \quad 1M\\ $a=\dfrac{eE}{m}=%s$ m s$^{-2}$ \quad 1A' % sci(a_s8))

v_s9 = math.sqrt(2 * e * 1200 / mp)
S(2, 2, 3, r'在真空中，一粒質子由靜止開始，被 1200 V 的電壓加速。求質子的最終速率。' + PZ,
  r'In a vacuum, a proton starts from rest and is accelerated through a voltage of 1200 V. Find the final speed of the proton. ' + PE,
  r'$eV=\dfrac{1}{2}mv^2$：$(1.60\times10^{-19})(1200)=\dfrac{1}{2}(1.67\times10^{-27})v^2$ \quad 1M\\ $v=%s$ m s$^{-1}$ \quad 1A' % sci(v_s9),
  r'$eV=\dfrac{1}{2}mv^2$: $(1.60\times10^{-19})(1200)=\dfrac{1}{2}(1.67\times10^{-27})v^2$ \quad 1M\\ $v=%s$ m s$^{-1}$ \quad 1A' % sci(v_s9))

q_s10 = 6.4e-14 / 2.0e5
n_s10 = q_s10 / e
S(2, 2, 3, r'一粒塵粒在電場強度為 $2.0\times10^{5}$ N C$^{-1}$ 的均勻電場中，所受的電力為 $6.4\times10^{-14}$ N。塵粒帶有多少粒過剩電子？（$e=1.60\times10^{-19}$ C）',
  r'A dust particle in a uniform electric field of strength $2.0\times10^{5}$ N C$^{-1}$ experiences an electric force of $6.4\times10^{-14}$ N. How many excess electrons does it carry? ($e=1.60\times10^{-19}$ C)',
  r'$q=\dfrac{F}{E}=\dfrac{6.4\times10^{-14}}{2.0\times10^{5}}=%s$ C \quad 1M\\ $n=\dfrac{%s}{1.60\times10^{-19}}=%d$ \quad 1A' % (sci(q_s10, 2), sci(q_s10, 2), round(n_s10)),
  r'$q=\dfrac{F}{E}=\dfrac{6.4\times10^{-14}}{2.0\times10^{5}}=%s$ C \quad 1M\\ $n=\dfrac{%s}{1.60\times10^{-19}}=%d$ \quad 1A' % (sci(q_s10, 2), sci(q_s10, 2), round(n_s10)))
assert abs(n_s10 - 2) < 1e-6

q_s11, E_s11, m_s11 = 12e-9, 2.0e5, 0.80e-3
th_s11 = math.degrees(math.atan(q_s11 * E_s11 / (m_s11 * g)))
S(3, 3, 4, r'一個質量為 0.80 g、帶 $+12$ nC 的細小球體用絕緣線吊在兩塊豎直平行金屬板之間的均勻電場中，電場強度為 $2.0\times10^{5}$ V m$^{-1}$，方向水平。求球體平衡時絕緣線與豎直方向所成的角。（$g=9.81$ m s$^{-2}$；1 nC $=10^{-9}$ C）',
  r'A small sphere of mass 0.80 g carrying $+12$ nC hangs on an insulating thread in the uniform horizontal electric field between two vertical parallel metal plates. The field strength is $2.0\times10^{5}$ V m$^{-1}$. Find the angle between the thread and the vertical when the sphere is in equilibrium. ($g=9.81$ m s$^{-2}$; 1 nC $=10^{-9}$ C)',
  r'$F=qE=(12\times10^{-9})(2.0\times10^{5})=2.4\times10^{-3}$ N \quad 1M\\ $\tan\theta=\dfrac{F}{mg}=\dfrac{2.4\times10^{-3}}{(0.80\times10^{-3})(9.81)}$ \quad 1M\\ $\theta=%s^\circ$ \quad 1A' % sf(th_s11),
  r'$F=qE=(12\times10^{-9})(2.0\times10^{5})=2.4\times10^{-3}$ N \quad 1M\\ $\tan\theta=\dfrac{F}{mg}=\dfrac{2.4\times10^{-3}}{(0.80\times10^{-3})(9.81)}$ \quad 1M\\ $\theta=%s^\circ$ \quad 1A' % sf(th_s11))

x_s12 = 3.2e-17 / (e * 4.0e3)
S(2, 2, 3, r'在真空中，一粒動能為 $3.2\times10^{-17}$ J 的電子沿電場方向射入一個電場強度為 $4.0\times10^{3}$ V m$^{-1}$ 的均勻電場。電子在瞬時靜止前移動了多遠？（不計重力；$e=1.60\times10^{-19}$ C）',
  r'In a vacuum, an electron with kinetic energy $3.2\times10^{-17}$ J moves into a uniform electric field of strength $4.0\times10^{3}$ V m$^{-1}$, along the direction of the field. How far does the electron travel before it momentarily comes to rest? (Neglect gravity; $e=1.60\times10^{-19}$ C)',
  r'$F=eE=(1.60\times10^{-19})(4.0\times10^{3})=6.4\times10^{-16}$ N（與運動方向相反）\quad 1M\\ $Fx=$ 動能，$x=\dfrac{3.2\times10^{-17}}{6.4\times10^{-16}}=%s$ m \quad 1A' % sf(x_s12, 2),
  r'$F=eE=(1.60\times10^{-19})(4.0\times10^{3})=6.4\times10^{-16}$ N (opposite to the motion) \quad 1M\\ $Fx=$ KE, $x=\dfrac{3.2\times10^{-17}}{6.4\times10^{-16}}=%s$ m \quad 1A' % sf(x_s12, 2))

r_s13 = (360 / 0.012) / (600 / 0.030)
S(2, 2, 3, r'一個細小電荷在兩塊平行金屬板之間。起初板距為 3.0 cm，電壓為 600 V；後來板距改為 1.2 cm，電壓改為 360 V。電荷所受的電力變為原來的多少倍？',
  r'A small charge is between two parallel metal plates. At first the separation is 3.0 cm and the voltage is 600 V; later the separation is changed to 1.2 cm and the voltage to 360 V. By what factor does the electric force on the charge change?',
  r'$E_1=\dfrac{600}{0.030}=2.0\times10^{4}$ V m$^{-1}$，$E_2=\dfrac{360}{0.012}=3.0\times10^{4}$ V m$^{-1}$ \quad 1M\\ $\dfrac{F_2}{F_1}=\dfrac{E_2}{E_1}=%s$（倍）\quad 1A' % sf(r_s13, 2),
  r'$E_1=\dfrac{600}{0.030}=2.0\times10^{4}$ V m$^{-1}$, $E_2=\dfrac{360}{0.012}=3.0\times10^{4}$ V m$^{-1}$ \quad 1M\\ $\dfrac{F_2}{F_1}=\dfrac{E_2}{E_1}=%s$ (times) \quad 1A' % sf(r_s13, 2))

q_s14 = 5.0e-12 * g / 9.0e3      # 改：避免與 D1-b4 的晴天大氣電場題重複，改為雷雨雲下向上的電場
S(2, 2, 3, r'在雷雨雲下方，地面附近的電場強度約為 $9.0\times10^{3}$ N C$^{-1}$，方向豎直向上。一顆質量為 $5.0\times10^{-12}$ kg 的細小水點要在空中靠電力浮着不動，它要帶多少電荷？寫出電荷的正負。（$g=9.81$ m s$^{-2}$）',
  r'Beneath a thundercloud, the electric field near the ground is about $9.0\times10^{3}$ N C$^{-1}$, directed vertically upwards. For a tiny water droplet of mass $5.0\times10^{-12}$ kg to float at rest in the air by the electric force alone, what charge must it carry? State its sign. ($g=9.81$ m s$^{-2}$)',
  r'$qE=mg$，$q=\dfrac{(5.0\times10^{-12})(9.81)}{9.0\times10^{3}}=%s$ C \quad 1M+1A\\ （電力要向上，與電場同向，所以帶正電）' % sci(q_s14),
  r'$qE=mg$, $q=\dfrac{(5.0\times10^{-12})(9.81)}{9.0\times10^{3}}=%s$ C \quad 1M+1A\\ (The force must be upwards, in the same direction as the field, so the charge is positive.)' % sci(q_s14))

W_s15 = 5.0e-9 * 1.5e4 * 0.020
S(2, 2, 3, r'兩塊平行金屬板之間的電場強度為 $1.5\times10^{4}$ N C$^{-1}$。要把一個 $+5.0$ nC 的細小電荷由負極板附近沿電場線緩慢地移向正極板 2.0 cm，外力最少要作多少功？（1 nC $=10^{-9}$ C）',
  r'The electric field strength between two parallel metal plates is $1.5\times10^{4}$ N C$^{-1}$. How much work must an external force at least do to move a small charge of $+5.0$ nC slowly through 2.0 cm along a field line from near the negative plate towards the positive plate? (1 nC $=10^{-9}$ C)',
  r'外力要克服電力 $F=qE=(5.0\times10^{-9})(1.5\times10^{4})=7.5\times10^{-5}$ N \quad 1M\\ $W=Fs=(7.5\times10^{-5})(0.020)=%s$ J \quad 1A' % sci(W_s15, 2),
  r'The external force must overcome $F=qE=(5.0\times10^{-9})(1.5\times10^{4})=7.5\times10^{-5}$ N \quad 1M\\ $W=Fs=(7.5\times10^{-5})(0.020)=%s$ J \quad 1A' % sci(W_s15, 2))

a_s16 = e * (500 / 0.020) / mp
t_s16 = math.sqrt(2 * 0.020 / a_s16)
S(3, 3, 4, r'在真空中，一粒質子在兩塊相距 2.0 cm 的平行金屬板的正極板旁由靜止釋放，兩板之間的電壓為 500 V。求質子到達負極板所需的時間。（不計重力）' + PZ,
  r'In a vacuum, a proton is released from rest next to the positive plate of two parallel metal plates 2.0 cm apart; the voltage across the plates is 500 V. Find the time taken by the proton to reach the negative plate. (Neglect gravity.) ' + PE,
  r'$E=\dfrac{500}{0.020}=2.5\times10^{4}$ V m$^{-1}$ \quad 1M\\ $a=\dfrac{eE}{m}=%s$ m s$^{-2}$ \quad 1M\\ $0.020=\dfrac{1}{2}at^2$，$t=%s$ s \quad 1A' % (sci(a_s16), sci(t_s16)),
  r'$E=\dfrac{500}{0.020}=2.5\times10^{4}$ V m$^{-1}$ \quad 1M\\ $a=\dfrac{eE}{m}=%s$ m s$^{-2}$ \quad 1M\\ $0.020=\dfrac{1}{2}at^2$, $t=%s$ s \quad 1A' % (sci(a_s16), sci(t_s16)))

v_s17 = math.sqrt(2 * e * 2500 / me)
S(2, 2, 3, r'在真空中，一粒電子由靜止開始，被 2.5 kV 的電壓加速。求電子的最終速率。' + CZ,
  r'In a vacuum, an electron starts from rest and is accelerated through a voltage of 2.5 kV. Find the final speed of the electron. ' + CE,
  r'$\dfrac{1}{2}mv^2=eV=(1.60\times10^{-19})(2500)=4.0\times10^{-16}$ J \quad 1M\\ $v=%s$ m s$^{-1}$ \quad 1A' % sci(v_s17),
  r'$\dfrac{1}{2}mv^2=eV=(1.60\times10^{-19})(2500)=4.0\times10^{-16}$ J \quad 1M\\ $v=%s$ m s$^{-1}$ \quad 1A' % sci(v_s17))

m_s18, q_s18, E_s18 = 4.0e-15, 6.4e-19, 8.0e4
a_s18 = (q_s18 * E_s18 - m_s18 * g) / m_s18
S(3, 3, 4, r'一顆質量為 $4.0\times10^{-15}$ kg、帶 $+6.4\times10^{-19}$ C 的油滴在兩塊水平金屬板之間，兩板之間的電場強度為 $8.0\times10^{4}$ V m$^{-1}$，方向向上。求油滴的加速度，並寫出其方向。（$g=9.81$ m s$^{-2}$；不計空氣阻力）',
  r'An oil drop of mass $4.0\times10^{-15}$ kg carrying $+6.4\times10^{-19}$ C is between two horizontal metal plates, where the electric field is $8.0\times10^{4}$ V m$^{-1}$ upwards. Find the acceleration of the drop and state its direction. ($g=9.81$ m s$^{-2}$; neglect air resistance)',
  r'電力 $=qE=%s$ N（向上）；重量 $=mg=%s$ N \quad 1M\\ $a=\dfrac{qE-mg}{m}$ \quad 1M\\ $=%s$ m s$^{-2}$，向上 \quad 1A' % (sci(q_s18 * E_s18), sci(m_s18 * g), sf(a_s18)),
  r'Electric force $=qE=%s$ N (up); weight $=mg=%s$ N \quad 1M\\ $a=\dfrac{qE-mg}{m}$ \quad 1M\\ $=%s$ m s$^{-2}$, upwards \quad 1A' % (sci(q_s18 * E_s18), sci(m_s18 * g), sf(a_s18)))

V_s19 = me * (1.0e7) ** 2 / (2 * e)
S(2, 2, 3, r'在真空中，要令一粒電子由靜止開始加速至 $1.0\times10^{7}$ m s$^{-1}$，加速電壓要多大？' + CZ,
  r'In a vacuum, what accelerating voltage is needed to accelerate an electron from rest to $1.0\times10^{7}$ m s$^{-1}$? ' + CE,
  r'$eV=\dfrac{1}{2}mv^2$：$(1.60\times10^{-19})V=\dfrac{1}{2}(9.11\times10^{-31})(1.0\times10^{7})^2$ \quad 1M\\ $V=%s$ V \quad 1A' % sf(V_s19),
  r'$eV=\dfrac{1}{2}mv^2$: $(1.60\times10^{-19})V=\dfrac{1}{2}(9.11\times10^{-31})(1.0\times10^{7})^2$ \quad 1M\\ $V=%s$ V \quad 1A' % sf(V_s19))

u_s20, V_s20 = 4.0e5, 500
K_s20 = 0.5 * mp * u_s20 ** 2 - e * V_s20
v_s20 = math.sqrt(2 * K_s20 / mp)
S(3, 3, 4, r'在真空中，一粒質子以 $4.0\times10^{5}$ m s$^{-1}$ 的速率穿過負極板上的小孔，垂直於板射向正極板，兩板之間的電壓為 500 V。求質子到達正極板時的速率。（不計重力）' + PZ,
  r'In a vacuum, a proton passes through a small hole in the negative plate at $4.0\times10^{5}$ m s$^{-1}$, moving perpendicular to the plates towards the positive plate. The voltage across the plates is 500 V. Find the speed of the proton when it reaches the positive plate. (Neglect gravity.) ' + PE,
  r'起初動能 $=\dfrac{1}{2}(1.67\times10^{-27})(4.0\times10^{5})^2=%s$ J \quad 1M\\ 到達時動能 $=%s-(1.60\times10^{-19})(500)=%s$ J \quad 1M\\ $v=%s$ m s$^{-1}$ \quad 1A' % (sci(0.5 * mp * u_s20 ** 2), sci(0.5 * mp * u_s20 ** 2), sci(K_s20), sci(v_s20)),
  r'Initial KE $=\dfrac{1}{2}(1.67\times10^{-27})(4.0\times10^{5})^2=%s$ J \quad 1M\\ KE on arrival $=%s-(1.60\times10^{-19})(500)=%s$ J \quad 1M\\ $v=%s$ m s$^{-1}$ \quad 1A' % (sci(0.5 * mp * u_s20 ** 2), sci(0.5 * mp * u_s20 ** 2), sci(K_s20), sci(v_s20)))


# ======================================================================
def _selfcheck():
    from collections import Counter
    assert len(Q) == 100, len(Q)
    cnt = Counter(q['kind'] for q in Q)
    assert cnt == Counter({'MC': 50, 'SQ': 30, 'S': 20}), cnt
    for i, q in enumerate(Q):
        assert q['diff'] in (1, 2, 3), i
        assert q['topic'] in TOPICS, i
        for k in ('zh', 'en'):
            assert '<br' not in q[k], i
        if q['kind'] == 'MC':
            for L in ('zh', 'en'):
                o = q.get('opts_' + L) or q['opts']
                assert len(o) == 4 and len(set(o)) == 4, (i, o)
            assert q['answer'] in 'ABCD'
            if '_chk' in q:
                o = q.get('opts_zh') or q['opts']
                assert o['ABCD'.index(q['answer'])] == q['_chk'], (i, o, q['_chk'])
        elif q['kind'] == 'SQ':
            assert 2 <= len(q['parts']) <= 4, i
            assert 2 <= sum(p['marks'] for p in q['parts']) <= 8, i
        else:
            assert 2 <= q['marks'] <= 3, i
    # 主要數值重算
    assert abs(E1 - 1.5e4) < 1e-6 and abs(F2 - 2.0e-5) < 1e-12 and abs(W8 - 1.5e-3) < 1e-12
    assert abs(v18 - 2.65e7) < 0.01e7 and abs(a19 - 1.92e12) < 0.01e12 and abs(x30 - 0.010) < 1e-9
    assert abs(a33 - 3.56) < 0.01 and abs(th46 - 22.2) < 0.05 and abs(t45 - 5.23e-9) < 0.01e-9
    assert abs(v42 - 6.19e5) < 0.01e5 and abs(E44 - 2.28e3) < 0.01e3 and abs(E43 - 2.45e4) < 0.01e4
    assert abs(q_7 - 1.53e-8) < 0.01e-8 and abs(Vm_8 - 470) < 1 and abs(th_20 - 31.45) < 0.05
    assert abs(V_s7 - 294) < 0.5 and abs(th_s11 - 17.0) < 0.05 and abs(x_s12 - 0.050) < 1e-9
    d = Counter(q['diff'] for q in Q)
    dk = {k: dict(sorted(Counter(q['diff'] for q in Q if q['kind'] == k).items())) for k in ('MC', 'SQ', 'S')}
    a = Counter(q['answer'] for q in Q if q['kind'] == 'MC')
    figs = sum(1 for q in Q if q.get('fig') or q.get('fig_zh'))
    sqf = sum(1 for q in Q if q['kind'] == 'SQ' and (q.get('fig') or q.get('fig_zh')))
    return dict(diff=dict(sorted(d.items())), by_kind=dk, ans=dict(sorted(a.items())), figs=figs, sq_with_fig=sqf)


if __name__ == '__main__':
    print(_selfcheck())
else:
    _selfcheck()
