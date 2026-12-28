# B7 新題批次 B7-b4：動量守恆（碰撞前後列式，包括反向運動）
import math
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))

TOPICS = {'cons': {'zh': '動量守恆', 'en': 'Conservation of momentum'}}
T = 'cons'
g = 9.81
MS = r'm s$^{-1}$'
KMS = r'kg m s$^{-1}$'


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
    neg = x < 0
    x = abs(x)
    e = math.floor(math.log10(x))
    m = sf(x / 10 ** e, n)
    if float(m) >= 10:
        e += 1
        m = sf(x / 10 ** e, n)
    return ('-' if neg else '') + r'%s\times10^{%d}' % (m, e)


def ms(x, n=2):
    return sf(x, n) + ' ' + MS


def dv(x, n=2, axis='lr'):
    """帶方向的速度選項 (中, 英)。axis：'lr' 左右、'ew' 東西。"""
    if axis == 'lr':
        zh, en = ('向右', 'to the right') if x > 0 else ('向左', 'to the left')
    else:
        zh, en = ('向東', 'east') if x > 0 else ('向西', 'west')
    if x == 0:
        return ('0（靜止）', '0 (at rest)')
    return ('%s m s$^{-1}$，%s' % (sf(abs(x), n), zh), '%s m s$^{-1}$ %s' % (sf(abs(x), n), en))


# ---------------- 圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round,>={Stealth[length=2.3mm]}]'
END = r'\end{tikzpicture}'
W = {'zh': {'before': '碰撞前', 'after': '碰撞後', 'rest': '靜止', 'smooth': '光滑水平面'},
     'en': {'before': 'before', 'after': 'after', 'rest': 'at rest', 'smooth': 'smooth horizontal surface'}}


def tr(L, x):
    return x[0 if L == 'zh' else 1] if isinstance(x, tuple) else x


def ground(x1, x2, y=0.0):
    s = r'\draw[thick] (%.2f,%.2f) -- (%.2f,%.2f);' % (x1, y, x2, y)
    x = x1 + 0.15
    while x <= x2 + 1e-9:
        s += r'\draw[thin] (%.2f,%.2f) -- (%.2f,%.2f);' % (x, y, x - 0.15, y - 0.15)
        x += 0.25
    return s


def body(L, it, y0):
    """一件物體。it: dict(k='cart'/'ball'/'block', x 中心, w 闊, n 名, m 質量字, v 速度字, d 方向 +1/-1/0, vx 箭咀中心)。
    傳回 (TikZ, 頂部 y)。"""
    k, x, w = it.get('k', 'cart'), it['x'], it.get('w', 1.4)
    txt = tr(L, it.get('n', ''))
    if it.get('m'):
        txt = (txt + r'\\' if txt else '') + it['m']
    s = ''
    if k == 'cart':
        s += r'\draw[thick,fill=gray!15] (%.2f,%.2f) rectangle (%.2f,%.2f);' % (x - w / 2, y0 + 0.22, x + w / 2, y0 + 1.22)
        for xx in (x - w / 3, x + w / 3):
            s += r'\draw[thick,fill=white] (%.2f,%.2f) circle (0.11);' % (xx, y0 + 0.11)
        s += r'\node[align=center,font=\footnotesize,inner sep=0pt] at (%.2f,%.2f) {%s};' % (x, y0 + 0.72, txt)
        top = y0 + 1.22
    elif k == 'ball':
        r = max(w / 2, 0.7) if it.get('m') else w / 2
        w = 2 * r
        s += r'\draw[thick,fill=gray!15] (%.2f,%.2f) circle (%.2f);' % (x, y0 + r, r)
        s += r'\node[align=center,font=\footnotesize,inner sep=0pt] at (%.2f,%.2f) {%s};' % (x, y0 + r, txt)
        top = y0 + w
    else:
        h = it.get('h', 1.1)
        s += r'\draw[thick,fill=gray!15] (%.2f,%.2f) rectangle (%.2f,%.2f);' % (x - w / 2, y0, x + w / 2, y0 + h)
        s += r'\node[align=center,font=\footnotesize,inner sep=0pt] at (%.2f,%.2f) {%s};' % (x, y0 + h / 2, txt)
        top = y0 + h
    if 'v' in it or it.get('d', None) == 0:
        d = it.get('d', 1)
        vx = it.get('vx', x)
        ya = top + 0.32
        if d == 0:
            s += r'\node[above,inner sep=2pt] at (%.2f,%.2f) {%s};' % (vx, top + 0.05, it.get('v') or W[L]['rest'])
        else:
            s += r'\draw[->,very thick] (%.2f,%.2f) -- (%.2f,%.2f);' % (vx - 0.55 * d, ya, vx + 0.55 * d, ya)
            s += r'\node[above,inner sep=2pt] at (%.2f,%.2f) {%s};' % (vx, ya + 0.05, it['v'])
    return s, top


def panel(L, rows, x1=-0.3, x2=7.5, gap=2.5, lab=True):
    """rows: [(標題鍵或 None, [物體...]), ...] 由上而下。"""
    b = PIC
    n = len(rows)
    for i, (key, items) in enumerate(rows):
        y0 = (n - 1 - i) * gap
        b += ground(x1, x2, y0)
        for it in items:
            b += body(L, it, y0)[0]
        if key and lab:
            b += r'\node[left,font=\small\bfseries] at (%.2f,%.2f) {%s};' % (x1 - 0.1, y0 + 0.5, W[L][key])
    return b + END


def figs(fn, *a, **k):
    return {'fig_zh': fn('zh', *a, **k), 'fig_en': fn('en', *a, **k)}


def graph(L, nx, ny, xt, yt, series, xl, yl, c=0.5, y0=0, xlab_every=1, ylab_every=1, xf='%g', yf='%g', notes=None):
    """方格圖：nx×ny 個正方形格（邊長 c cm），y 由 y0 格起（可為負）。series: [(點列, 樣式, 標籤, 標籤位置(x,y,anchor))]。"""
    sx, sy = c / xt, c / yt
    b = PIC
    yb, yt_ = y0 * c, (y0 + ny) * c
    b += r'\draw[gray!45,line width=0.3pt] (0,%.3f) grid[step=%.3f] (%.3f,%.3f);' % (yb, c, nx * c, yt_)
    b += r'\draw[->,thick] (0,0) -- (%.3f,0) node[right] {%s};' % (nx * c + 0.5, xl)
    b += r'\draw[->,thick] (0,%.3f) -- (0,%.3f) node[above] {%s};' % (yb, yt_ + 0.5, yl)
    b += r'\node[below left,font=\footnotesize] at (0,0) {0};'
    for j in range(y0, y0 + ny + 1):
        if j == 0 or j % ylab_every:
            continue
        b += r'\node[left,font=\footnotesize] at (0,%.3f) {%s};' % (j * c, (yf % (j * yt)).replace('-', '$-$'))
    for pts, style, lab, lp in series:
        b += r'\draw[%s] ' % style + ' -- '.join('(%.3f,%.3f)' % (x * sx, y * sy) for x, y in pts) + ';'
        if lab:
            b += r'\node[%s,font=\footnotesize,inner sep=3pt] at (%.3f,%.3f) {%s};' % (lp[2], lp[0] * sx, lp[1] * sy, lab)
    if notes:
        b += notes(sx, sy)
    for i in range(xlab_every, nx + 1, xlab_every):
        b += r'\node[below,font=\footnotesize,fill=white,inner sep=1pt] at (%.3f,-0.08) {%s};' % (i * c, xf % (i * xt))
    return b + END


def table(L, rows, cw=1.7, hw=3.0, rh=0.62):
    """rows: [(標題, [值...]), ...]；標題或值可為 (中, 英)。"""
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
        b += r'\node[font=\footnotesize,align=center] at (%.2f,%.2f) {%s};' % (hw / 2, y, tr(L, h))
        for c, v in enumerate(vals):
            b += r'\node[font=\footnotesize] at (%.2f,%.2f) {%s};' % (hw + (c + 0.5) * cw, y, tr(L, v))
    return b + END


def airtrack(L, A='A', B='B', gates=True, card=None, mA=None, mB=None, vA=None):
    """水平氣墊導軌、兩個滑塊（各有擋光片）及兩個光閘。"""
    t = {'zh': ('氣墊導軌', '光閘 1', '光閘 2', '擋光片', '接氣泵'), 'en': ('air track', 'light gate 1', 'light gate 2', 'card', 'to air blower')}[L]
    b = PIC
    b += r'\draw[thick,fill=gray!10] (0,0) rectangle (10,0.35);'
    b += r'\draw[thick] (0.4,0) -- (0.2,-0.6) (0.6,0) -- (0.8,-0.6) (9.4,0) -- (9.2,-0.6) (9.6,0) -- (9.8,-0.6);'
    b += r'\node[below,font=\footnotesize] at (5.0,-0.05) {%s};' % t[0]
    b += r'\draw[thick] (10,0.17) -- (10.5,0.17) -- (10.5,-0.4); \node[right,font=\footnotesize] at (10.5,-0.3) {%s};' % t[4]

    def glider(x, name, m):
        s = r'\draw[thick,fill=gray!25] (%.2f,0.35) -- (%.2f,0.85) -- (%.2f,0.85) -- (%.2f,0.35) -- cycle;' % (x - 1.0, x - 0.8, x + 0.8, x + 1.0)
        s += r'\draw[thick,fill=black] (%.2f,0.85) rectangle (%.2f,1.35);' % (x - 0.3, x + 0.3)
        s += r'\node[font=\footnotesize] at (%.2f,0.6) {%s};' % (x, name + (r'\quad ' + m if m else ''))
        return s
    b += glider(1.6, A, mA) + glider(6.6, B, mB)
    b += r'\draw[->] (2.3,1.75) node[above,font=\footnotesize] {%s} -- (1.92,1.25);' % t[3]
    if vA:
        b += r'\draw[->,very thick] (1.2,2.05) -- (2.4,2.05) node[right,font=\footnotesize] {%s};' % vA
    if gates:
        for x, lab in ((3.8, t[1]), (8.6, t[2])):
            b += r'\draw[thick] (%.2f,0.35) -- (%.2f,2.0) -- (%.2f,2.0) -- (%.2f,0.35);' % (x - 0.35, x - 0.35, x + 0.35, x + 0.35)
            b += r'\fill (%.2f,1.1) circle (1.3pt) (%.2f,1.1) circle (1.3pt);' % (x - 0.35, x + 0.35)
            b += r'\node[above,font=\footnotesize] at (%.2f,2.0) {%s};' % (x, lab)
    return b + END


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


def close(a, b, tol=1e-9):
    assert abs(a - b) < tol, (a, b)


Q = []
RZ, RE = '取向右為正。', 'Take rightwards as positive. '

# =====================================================================
# MC 易（15）
# =====================================================================
# MC1 守恆條件
Q.append(mc(1,
    r'兩件物體相撞。在下列哪一個條件下，由兩件物體組成的系統的總動量必定守恆？',
    r'Two objects collide. Under which of the following conditions must the total momentum of the system of the two objects be conserved?',
    ('系統不受淨外力作用', 'No net external force acts on the system'),
    [('兩件物體的質量相等', 'The two objects have equal masses'),
     ('兩件物體碰撞後黏在一起', 'The two objects stick together after the collision'),
     ('碰撞前其中一件物體靜止', 'One of the objects is at rest before the collision')], 'A',
    r'動量守恆定律：若系統不受淨外力作用，系統的總動量保持不變。這與質量是否相等、碰撞後是否黏在一起或碰撞前是否靜止無關。',
    r'Principle of conservation of momentum: if no net external force acts on a system, its total momentum remains unchanged. It does not depend on equal masses, on whether the objects stick together, or on whether one is at rest.'))

# MC2 小車撞靜止小車黏在一起（圖）
mA, mB, u = 0.80, 0.40, 1.5
v = mA * u / (mA + mB)
Q.append(mc(1,
    r'在光滑的水平路軌上，質量為 0.80 kg 的小車 A 以 1.5 m s$^{-1}$ 撞向質量為 0.40 kg 的靜止小車 B，如下圖所示。碰撞後兩車黏在一起。兩車碰撞後的速率是多少？',
    r'On a smooth horizontal track, trolley A of mass 0.80 kg moves at 1.5 m s$^{-1}$ towards a stationary trolley B of mass 0.40 kg, as shown below. The two trolleys stick together after the collision. What is their speed after the collision?',
    ms(v), [ms(mB * u / (mA + mB)), ms(mA * u / mB / 4), ms(mA * u / mB)], 'B',
    r'$m_Au=(m_A+m_B)v$：$(0.80)(1.5)=(0.80+0.40)v$，$v=%s$ m s$^{-1}$。A：誤用 B 的質量 $\dfrac{0.40\times1.5}{1.20}$；C：$\dfrac{0.40\times1.5}{0.80}$，質量放錯位置；D：只除以 B 的質量。' % sf(v, 2),
    r'$m_Au=(m_A+m_B)v$: $(0.80)(1.5)=(0.80+0.40)v$, $v=%s$ m s$^{-1}$. A: uses the mass of B, $\dfrac{0.40\times1.5}{1.20}$; C: $\dfrac{0.40\times1.5}{0.80}$, masses in the wrong places; D: divides by the mass of B only.' % sf(v, 2),
    **figs(panel, [('before', [dict(x=1.5, n='A', m='0.80 kg', v='1.5 m s$^{-1}$', d=1), dict(x=4.6, n='B', m='0.40 kg', d=0)])])))
close(v, 1.0)

# MC3 氣墊導軌：A 停下
mA, mB, u = 0.20, 0.30, 0.60
vB = mA * u / mB
Q.append(mc(1,
    r'在水平的氣墊導軌上，質量為 0.20 kg 的滑塊 A 以 0.60 m s$^{-1}$ 撞向質量為 0.30 kg 的靜止滑塊 B。碰撞後 A 停下。碰撞後 B 的速率是多少？',
    r'On a horizontal air track, glider A of mass 0.20 kg moves at 0.60 m s$^{-1}$ and collides with a stationary glider B of mass 0.30 kg. A stops after the collision. What is the speed of B after the collision?',
    ms(vB), [ms(u), ms(mB * u / mA), ms(mA * u / (mA + mB))], 'C',
    r'$(0.20)(0.60)=(0.30)v_B$，$v_B=%s$ m s$^{-1}$。A：以為 B 取得 A 的速率；B：質量倒轉；D：當作兩滑塊黏在一起。' % sf(vB, 2),
    r'$(0.20)(0.60)=(0.30)v_B$, $v_B=%s$ m s$^{-1}$. A: assumes B takes A’s speed; B: masses inverted; D: treats the gliders as sticking together.' % sf(vB, 2)))

# MC4 迎頭相撞黏在一起（圖）
m1, u1, m2, u2 = 3.0, 2.0, 1.0, -4.0
v = (m1 * u1 + m2 * u2) / (m1 + m2)
Q.append(mc(1,
    r'在光滑水平面上，質量為 3.0 kg 的物體 P 以 2.0 m s$^{-1}$ 向右運動，與質量為 1.0 kg、以 4.0 m s$^{-1}$ 向左運動的物體 Q 迎頭相撞，如下圖所示。碰撞後兩物黏在一起。碰撞後兩物的速度是多少？',
    r'On a smooth horizontal surface, object P of mass 3.0 kg moves to the right at 2.0 m s$^{-1}$ and collides head-on with object Q of mass 1.0 kg moving to the left at 4.0 m s$^{-1}$, as shown below. The two objects stick together after the collision. What is their velocity after the collision?',
    dv(v), [dv((m1 * u1 - m2 * u2) / (m1 + m2)), dv(-v), dv((m1 * u1 + m2 * u2) / 2)], 'D',
    RZ + r'$(3.0)(2.0)+(1.0)(-4.0)=(4.0)v$，$v=+%s$ m s$^{-1}$，即向右。A：Q 的速度沒有加負號；B：方向錯誤；C：誤除以 2。' % sf(v, 2),
    RE + r'$(3.0)(2.0)+(1.0)(-4.0)=(4.0)v$, $v=+%s$ m s$^{-1}$, i.e. to the right. A: no negative sign for Q’s velocity; B: wrong direction; C: wrongly divided by 2.' % sf(v, 2),
    **figs(panel, [(None, [dict(k='block', x=1.6, n='P', m='3.0 kg', v='2.0 m s$^{-1}$', d=1, w=1.3), dict(k='block', x=5.2, n='Q', m='1.0 kg', v='4.0 m s$^{-1}$', d=-1, w=1.3)])])))
close(v, 0.5)

# MC5 判斷題：碰撞
Q.append(mc(1,
    r'兩件物體 A 和 B 在不受外力的情況下相撞。下列哪些敘述必定正確？\\(1) 碰撞前的總動量等於碰撞後的總動量。\\(2) A 的動量改變與 B 的動量改變大小相等、方向相反。\\(3) 每件物體的速率在碰撞前後保持不變。',
    r'Two objects A and B collide with no external force acting. Which of the following statements must be correct?\\(1) The total momentum before the collision equals the total momentum after the collision.\\(2) The change in momentum of A and that of B are equal in magnitude and opposite in direction.\\(3) The speed of each object is unchanged by the collision.',
    st('12'), [st('1'), st('13'), st('123')], 'A',
    r'(1) 是動量守恆。(2) 總動量不變，即 $\Delta p_A+\Delta p_B=0$。(3) 每件物體互相施力，速率一般會改變，所以錯。',
    r'(1) is conservation of momentum. (2) The total momentum is unchanged, so $\Delta p_A+\Delta p_B=0$. (3) The objects exert forces on each other, so their speeds generally change; it is wrong.'))

# MC6 以動量值計算
pA, pB, pA2 = 0.60, -0.20, -0.10
pB2 = pA + pB - pA2
Q.append(mc(1,
    r'兩個球 A 和 B 在光滑水平面上相撞。碰撞前，A 的動量為 0.60 kg m s$^{-1}$ 向右，B 的動量為 0.20 kg m s$^{-1}$ 向左。碰撞後，A 的動量為 0.10 kg m s$^{-1}$ 向左。碰撞後 B 的動量是多少？',
    r'Two balls A and B collide on a smooth horizontal surface. Before the collision, the momentum of A is 0.60 kg m s$^{-1}$ to the right and that of B is 0.20 kg m s$^{-1}$ to the left. After the collision, the momentum of A is 0.10 kg m s$^{-1}$ to the left. What is the momentum of B after the collision?',
    ('%s kg m s$^{-1}$，向右' % sf(pB2, 2), '%s kg m s$^{-1}$ to the right' % sf(pB2, 2)),
    [('%s kg m s$^{-1}$，向右' % sf(pA + pB + pA2, 2), '%s kg m s$^{-1}$ to the right' % sf(pA + pB + pA2, 2)),
     ('%s kg m s$^{-1}$，向右' % sf(pA - pB + pA2, 2), '%s kg m s$^{-1}$ to the right' % sf(pA - pB + pA2, 2)),
     ('%s kg m s$^{-1}$，向右' % sf(pA - pB - pA2, 2), '%s kg m s$^{-1}$ to the right' % sf(pA - pB - pA2, 2))], 'B',
    RZ + r'總動量 $=0.60+(-0.20)=+0.40$ kg m s$^{-1}$。$0.40=(-0.10)+p_B$，$p_B=+%s$ kg m s$^{-1}$。A：A 碰撞後的動量沒有加負號；C：B 碰撞前的動量沒有加負號；D：兩個負號都漏了。' % sf(pB2, 2),
    RE + r'Total momentum $=0.60+(-0.20)=+0.40$ kg m s$^{-1}$. $0.40=(-0.10)+p_B$, $p_B=+%s$ kg m s$^{-1}$. A: no negative sign for A’s final momentum; C: no negative sign for B’s initial momentum; D: both negative signs omitted.' % sf(pB2, 2)))
close(pB2, 0.5)

# MC7 泥膠豎直落在移動中的小車
mc_, mcl, u = 0.45, 0.050, 2.0
v = mc_ * u / (mc_ + mcl)
Q.append(mc(1,
    r'一架質量為 0.45 kg 的小車以 2.0 m s$^{-1}$ 在光滑的水平路軌上運動。一團質量為 0.050 kg 的泥膠由小車正上方豎直落下，黏在小車上。小車其後的速率是多少？',
    r'A trolley of mass 0.45 kg moves at 2.0 m s$^{-1}$ along a smooth horizontal track. A lump of plasticine of mass 0.050 kg falls vertically onto the trolley from directly above and sticks to it. What is the speed of the trolley afterwards?',
    ms(v), [ms(u), ms(mcl * u / (mc_ + mcl)), ms(u * (mc_ + mcl) / mc_)], 'C',
    r'泥膠落下時沒有水平動量，水平方向動量守恆：$(0.45)(2.0)=(0.50)v$，$v=%s$ m s$^{-1}$。A：以為速率不變（漏了總質量增加）；B：用了泥膠的質量；D：質量比倒轉，得出速率增加，不合理。' % sf(v, 2),
    r'The plasticine has no horizontal momentum. Horizontal momentum is conserved: $(0.45)(2.0)=(0.50)v$, $v=%s$ m s$^{-1}$. A: assumes the speed is unchanged (ignores the increase in mass); B: uses the mass of the plasticine; D: mass ratio inverted, giving an increase in speed, which is impossible.' % sf(v, 2)))
close(v, 1.8)

# MC8 概念：接球
Q.append(mc(1,
    r'一名學生站在一塊靜止於光滑地面的滑板上，接住一個水平飛來的球，然後和滑板一起運動。對於由學生、滑板和球組成的系統，下列哪一個物理量在學生接球前後保持不變？',
    r'A student stands on a stationary skateboard on smooth ground. He catches a ball moving horizontally towards him and then moves off with the skateboard. For the system of the student, the skateboard and the ball, which of the following quantities is the same before and after the catch?',
    ('總動量', 'the total momentum'),
    [('總動能', 'the total kinetic energy'), ('球的動量', 'the momentum of the ball'), ('學生的速率', 'the speed of the student')], 'D',
    r'系統在水平方向不受淨外力，總動量守恆。接球後球與學生一起運動，總動能減少；球的動量減少（部分給了學生）；學生由靜止變為運動。',
    r'No net horizontal external force acts on the system, so the total momentum is conserved. After the catch the ball moves with the student, so the total KE decreases; the ball’s momentum decreases (part is passed to the student); the student starts from rest and then moves.'))

# MC9 火車卡扣接
m1, m2, u = 2.5e4, 1.5e4, 0.80
v = m1 * u / (m1 + m2)
Q.append(mc(1,
    r'在調車場的水平路軌上，一卡質量為 $2.5\times10^{4}$ kg 的車卡以 0.80 m s$^{-1}$ 撞向一卡質量為 $1.5\times10^{4}$ kg 的靜止車卡，兩卡扣在一起。摩擦力可略去不計。兩卡其後的速率是多少？',
    r'On a horizontal track in a marshalling yard, a wagon of mass $2.5\times10^{4}$ kg moving at 0.80 m s$^{-1}$ hits a stationary wagon of mass $1.5\times10^{4}$ kg and the two couple together. Friction is negligible. What is their speed afterwards?',
    ms(v), [ms(m2 * u / (m1 + m2)), ms(m1 * u / m2), ms(u)], 'A',
    r'$(2.5\times10^4)(0.80)=(4.0\times10^4)v$，$v=%s$ m s$^{-1}$。B：用了靜止車卡的質量；C：只除以靜止車卡的質量；D：以為速率不變。' % sf(v, 2),
    r'$(2.5\times10^4)(0.80)=(4.0\times10^4)v$, $v=%s$ m s$^{-1}$. B: uses the mass of the stationary wagon; C: divides by the stationary wagon’s mass only; D: assumes the speed is unchanged.' % sf(v, 2)))
close(v, 0.5)

# MC10 兩相同滑塊黏在一起
Q.append(mc(1,
    r'兩個完全相同的滑塊放在水平的氣墊導軌上。其中一個以 0.50 m s$^{-1}$ 撞向另一個靜止的滑塊，碰撞後兩者黏在一起。兩滑塊其後的速率是多少？',
    r'Two identical gliders are on a horizontal air track. One moves at 0.50 m s$^{-1}$ towards the other, which is at rest. They stick together after the collision. What is their speed afterwards?',
    ms(0.25), [ms(0.50), ms(1.0), '0'], 'B',
    r'$m(0.50)=(2m)v$，$v=0.25$ m s$^{-1}$：質量加倍，速率減半。A：以為速率不變；C：誤把速率加倍；D：以為兩者停下。',
    r'$m(0.50)=(2m)v$, $v=0.25$ m s$^{-1}$: the mass doubles, so the speed halves. A: assumes no change; C: wrongly doubles the speed; D: assumes they stop.'))

# MC11 等質量等速率相向黏在一起
Q.append(mc(1,
    r'兩個質量相同的泥膠球在光滑水平面上以相同的速率 $u$ 相向而行，迎頭相撞後黏在一起。兩球其後的速率是多少？',
    r'Two plasticine balls of the same mass move towards each other with the same speed $u$ on a smooth horizontal surface. They collide head-on and stick together. What is their speed afterwards?',
    '0', [r'$u$', r'$2u$', r'$\dfrac{u}{2}$'], 'C',
    r'兩球動量大小相等、方向相反，總動量為零：$mu+m(-u)=(2m)v$，$v=0$。其他選項都忽略了速度的方向。',
    r'The momenta are equal in size and opposite in direction, so the total momentum is zero: $mu+m(-u)=(2m)v$, $v=0$. The other options ignore the directions of the velocities.'))

# MC12 A 繼續運動求 B（圖）
mA, u, mB, vA = 2.0, 3.0, 1.0, 1.0
vB = (mA * u - mA * vA) / mB
Q.append(mc(1,
    r'在光滑水平面上，質量為 2.0 kg 的方塊 A 以 3.0 m s$^{-1}$ 向右運動，撞向質量為 1.0 kg 的靜止方塊 B。碰撞後 A 以 1.0 m s$^{-1}$ 繼續向右運動，如下圖所示。碰撞後 B 的速率是多少？',
    r'On a smooth horizontal surface, block A of mass 2.0 kg moves to the right at 3.0 m s$^{-1}$ and hits a stationary block B of mass 1.0 kg. After the collision A continues to move to the right at 1.0 m s$^{-1}$, as shown below. What is the speed of B after the collision?',
    ms(vB), [ms((mA * u + mA * vA) / mB), ms(u - vA), ms(mA * u / mB)], 'D',
    r'$(2.0)(3.0)=(2.0)(1.0)+(1.0)v_B$，$v_B=%s$ m s$^{-1}$。A：把 A 碰撞後的動量加上而不是減去；B：只把速率相減；C：漏了 A 碰撞後的動量。' % sf(vB, 2),
    r'$(2.0)(3.0)=(2.0)(1.0)+(1.0)v_B$, $v_B=%s$ m s$^{-1}$. A: adds A’s final momentum instead of subtracting it; B: just subtracts the speeds; C: ignores A’s final momentum.' % sf(vB, 2),
    **figs(panel, [('before', [dict(k='block', x=1.6, n='A', m='2.0 kg', v='3.0 m s$^{-1}$', d=1), dict(k='block', x=4.8, n='B', m='1.0 kg', d=0)]),
                   ('after', [dict(k='block', x=2.8, n='A', m='2.0 kg', v='1.0 m s$^{-1}$', d=1), dict(k='block', x=5.6, n='B', m='1.0 kg', v='?', d=1)])])))
close(vB, 4.0)

# MC13 判斷哪個系統動量守恆
Q.append(mc(1,
    r'下列哪些情況中，所述物體（或系統）的總動量守恆？\\(1) 兩架小車在光滑水平路軌上相撞，系統為兩架小車\\(2) 一個球由靜止自由下落，系統為該球\\(3) 一架小車在粗糙地面上因摩擦力而減速，系統為該小車',
    r'In which of the following cases is the total momentum of the stated object (or system) conserved?\\(1) two trolleys collide on a smooth horizontal track; the system is the two trolleys\\(2) a ball falls freely from rest; the system is the ball\\(3) a trolley slows down on rough ground due to friction; the system is the trolley',
    st('1'), [st('12'), st('13'), st('123')], 'A',
    r'(1) 兩車之間的力是內力，水平方向無淨外力，總動量守恆。(2) 重力是作用於球的外力，球的動量不斷增加。(3) 摩擦力是外力，小車的動量減少。',
    r'(1) The forces between the trolleys are internal; there is no net horizontal external force, so momentum is conserved. (2) Gravity is an external force on the ball, so its momentum keeps increasing. (3) Friction is an external force, so the trolley’s momentum decreases.'))

# MC14 太空人接工具
mA_, mt, u = 80.0, 4.0, 3.0
v = mt * u / (mA_ + mt)
Q.append(mc(1,
    r'在太空站外，一名質量為 80 kg（連太空衣）的太空人原來相對太空站靜止。他接住一個以 3.0 m s$^{-1}$ 向他飄來、質量為 4.0 kg 的工具箱。太空人接住工具箱後的速率是多少（相對太空站）？',
    r'Outside a space station, an astronaut of mass 80 kg (including the spacesuit) is initially at rest relative to the station. He catches a tool box of mass 4.0 kg drifting towards him at 3.0 m s$^{-1}$. What is the speed of the astronaut after the catch (relative to the station)?',
    ms(v), [ms(mt * u / mA_), ms(mA_ * u / (mA_ + mt)), ms(u)], 'B',
    r'$(4.0)(3.0)=(80+4.0)v$，$v=%s$ m s$^{-1}$。A：漏了工具箱的質量；C：質量放錯位置；D：以為速率不變。' % sf(v, 2),
    r'$(4.0)(3.0)=(80+4.0)v$, $v=%s$ m s$^{-1}$. A: leaves out the mass of the box; C: masses in the wrong places; D: assumes the speed is unchanged.' % sf(v, 2)))

# MC15 同向追撞黏在一起
m1, u1, m2, u2 = 0.30, 2.0, 0.20, 1.0
v = (m1 * u1 + m2 * u2) / (m1 + m2)
Q.append(mc(1,
    r'在光滑水平地面上，質量為 0.30 kg 的玩具車 X 以 2.0 m s$^{-1}$ 追撞前方同向行駛、質量為 0.20 kg、速率為 1.0 m s$^{-1}$ 的玩具車 Y。碰撞後兩車扣在一起。兩車其後的速率是多少？',
    r'On smooth horizontal ground, toy car X of mass 0.30 kg moving at 2.0 m s$^{-1}$ runs into the back of toy car Y of mass 0.20 kg, which is moving in the same direction at 1.0 m s$^{-1}$. The two cars lock together. What is their speed afterwards?',
    ms(v), [ms((m1 * u1 - m2 * u2) / (m1 + m2)), ms((u1 + u2) / 2), ms((m1 * u1 + m2 * u2) / m1)], 'C',
    r'兩車同向，動量都取正：$(0.30)(2.0)+(0.20)(1.0)=(0.50)v$，$v=%s$ m s$^{-1}$。A：誤把 Y 的動量當作負值；B：只把兩個速率平均；D：只除以 X 的質量。' % sf(v, 2),
    r'Both move in the same direction, so both momenta are positive: $(0.30)(2.0)+(0.20)(1.0)=(0.50)v$, $v=%s$ m s$^{-1}$. A: Y’s momentum wrongly taken as negative; B: simply averages the speeds; D: divides by the mass of X only.' % sf(v, 2)))
close(v, 1.6)

# =====================================================================
# MC 中（25）
# =====================================================================
# MC16 迎頭相撞 P 反彈，求 Q（圖）
mP, uP, mQ, uQ, vP = 0.40, 3.0, 0.60, -2.0, -1.8
vQ = (mP * uP + mQ * uQ - mP * vP) / mQ
w1 = (mP * uP - mQ * uQ - mP * vP) / mQ
w2 = (mP * uP - mQ * uQ + mP * vP) / mQ
Q.append(mc(2,
    r'在光滑水平面上，質量為 0.40 kg 的球 P 以 3.0 m s$^{-1}$ 向右運動，與質量為 0.60 kg、以 2.0 m s$^{-1}$ 向左運動的球 Q 迎頭相撞。碰撞後 P 以 1.8 m s$^{-1}$ 向左反彈，如下圖所示。碰撞後 Q 的速度是多少？',
    r'On a smooth horizontal surface, ball P of mass 0.40 kg moves to the right at 3.0 m s$^{-1}$ and collides head-on with ball Q of mass 0.60 kg moving to the left at 2.0 m s$^{-1}$. After the collision P rebounds to the left at 1.8 m s$^{-1}$, as shown below. What is the velocity of Q after the collision?',
    dv(vQ), [dv(-vQ), dv(w1), dv(w2)], 'D',
    RZ + r'碰撞前總動量 $=(0.40)(3.0)+(0.60)(-2.0)=0$。$0=(0.40)(-1.8)+(0.60)v_Q$，$v_Q=+%s$ m s$^{-1}$，向右。A：方向錯誤；B：Q 碰撞前的速度沒有加負號；C：兩個負號都漏了。' % sf(vQ, 2),
    RE + r'Total momentum before $=(0.40)(3.0)+(0.60)(-2.0)=0$. $0=(0.40)(-1.8)+(0.60)v_Q$, $v_Q=+%s$ m s$^{-1}$, to the right. A: wrong direction; B: no negative sign for Q’s initial velocity; C: both negative signs omitted.' % sf(vQ, 2),
    **figs(panel, [('before', [dict(k='ball', x=1.6, w=1.15, n='P', m='0.40 kg', v='3.0 m s$^{-1}$', d=1), dict(k='ball', x=5.2, w=1.15, n='Q', m='0.60 kg', v='2.0 m s$^{-1}$', d=-1)]),
                   ('after', [dict(k='ball', x=1.6, w=1.15, n='P', m='0.40 kg', v='1.8 m s$^{-1}$', d=-1), dict(k='ball', x=5.2, w=1.15, n='Q', m='0.60 kg', v='?', d=0)])])))
close(vQ, 1.2)

# MC17 求未知質量
mA, u, v = 1.2, 2.5, 1.5
mB = mA * u / v - mA
Q.append(mc(2,
    r'在光滑的水平路軌上，質量為 1.2 kg 的小車 A 以 2.5 m s$^{-1}$ 撞向靜止的小車 B。碰撞後兩車黏在一起，以 1.5 m s$^{-1}$ 運動。B 的質量是多少？',
    r'On a smooth horizontal track, trolley A of mass 1.2 kg moving at 2.5 m s$^{-1}$ hits a stationary trolley B. The trolleys stick together and move at 1.5 m s$^{-1}$. What is the mass of B?',
    sf(mB, 2) + ' kg', [sf(mA * u / v, 2) + ' kg', sf(mA * (u - v) / u, 2) + ' kg', sf(mA * v, 2) + ' kg'], 'A',
    r'$(1.2)(2.5)=(1.2+m_B)(1.5)$，$1.2+m_B=2.0$，$m_B=%s$ kg。B：2.0 kg 是兩車的總質量，忘了減去 A；C：$\dfrac{1.2(2.5-1.5)}{2.5}$，除錯了速率；D：只計算了 $1.2\times1.5$。' % sf(mB, 2),
    r'$(1.2)(2.5)=(1.2+m_B)(1.5)$, $1.2+m_B=2.0$, $m_B=%s$ kg. B: 2.0 kg is the total mass; A’s mass not subtracted; C: $\dfrac{1.2(2.5-1.5)}{2.5}$, divided by the wrong speed; D: only $1.2\times1.5$ is calculated.' % sf(mB, 2)))
close(mB, 0.8)

# MC18 子彈射入木塊
mb, M, v = 0.012, 1.5, 3.2
u = (mb + M) * v / mb
Q.append(mc(2,
    r'一顆質量為 12 g 的子彈水平射入一塊質量為 1.5 kg、靜止於光滑水平面上的木塊，並留在木塊內。木塊（連子彈）其後以 3.2 m s$^{-1}$ 運動。子彈射入木塊前的速率是多少？',
    r'A bullet of mass 12 g is fired horizontally into a wooden block of mass 1.5 kg resting on a smooth horizontal surface, and stays inside the block. The block (with the bullet) then moves at 3.2 m s$^{-1}$. What was the speed of the bullet before it hit the block?',
    sf(u, 3) + ' ' + MS, [sf((12 + M) * v / 12, 3) + ' ' + MS, sf(M * v / mb, 3) + ' ' + MS, '$%s$ %s' % (sci((0.0012 + M) * v / 0.0012, 3), MS)], 'B',
    r'$(0.012)u=(0.012+1.5)(3.2)$，$u=%s$ m s$^{-1}$。A：子彈質量沒有由 g 換算為 kg，以 12 kg 代入（$\dfrac{(12+1.5)(3.2)}{12}$）；C：漏了子彈本身的質量（$\dfrac{1.5\times3.2}{0.012}$）；D：把 12 g 錯誤換算成 0.0012 kg（$\dfrac{(0.0012+1.5)(3.2)}{0.0012}$）。' % sf(u, 3),
    r'$(0.012)u=(0.012+1.5)(3.2)$, $u=%s$ m s$^{-1}$. A: bullet mass not converted from g to kg, so 12 kg is used ($\dfrac{(12+1.5)(3.2)}{12}$); C: leaves out the bullet’s own mass ($\dfrac{1.5\times3.2}{0.012}$); D: 12 g wrongly converted to 0.0012 kg ($\dfrac{(0.0012+1.5)(3.2)}{0.0012}$).' % sf(u, 3)))

# MC19 同向追撞分開
m1, u1, m2, u2, v1 = 1000.0, 15.0, 1500.0, 10.0, 9.0
v2 = (m1 * u1 + m2 * u2 - m1 * v1) / m2
Q.append(mc(2,
    r'在一條筆直的水平路上，質量為 1000 kg 的汽車 A 以 15 m s$^{-1}$ 從後撞向前方同向行駛、質量為 1500 kg、速率為 10 m s$^{-1}$ 的汽車 B。碰撞後 A 以 9.0 m s$^{-1}$ 沿原方向行駛。碰撞期間路面的摩擦力可略去不計。碰撞後 B 的速率是多少？',
    r'On a straight horizontal road, car A of mass 1000 kg moving at 15 m s$^{-1}$ crashes into the back of car B of mass 1500 kg, which is moving in the same direction at 10 m s$^{-1}$. After the collision A moves on in its original direction at 9.0 m s$^{-1}$. Friction from the road during the collision is negligible. What is the speed of B after the collision?',
    ms(v2), [ms((m1 * u1 - m1 * v1) / m2), ms((m1 * u1 + m2 * u2 + m1 * v1) / m2), ms(m1 * v1 / m2)], 'C',
    r'$(1000)(15)+(1500)(10)=(1000)(9.0)+(1500)v_B$，$v_B=%s$ m s$^{-1}$。A：漏了 B 碰撞前的動量；B：把 A 碰撞後的動量加上；D：只計算了 A 碰撞後的動量除以 B 的質量。' % sf(v2, 2),
    r'$(1000)(15)+(1500)(10)=(1000)(9.0)+(1500)v_B$, $v_B=%s$ m s$^{-1}$. A: leaves out B’s initial momentum; B: adds A’s final momentum; D: only divides A’s final momentum by B’s mass.' % sf(v2, 2)))
close(v2, 14.0)

# MC20 v–t 圖求質量比
uA, vA, vB = 0.60, -0.10, 0.35
ratio = vB / (uA - vA)
VT20 = lambda L: graph(L, 8, 9, 0.25, 0.10, [
    ([(0, 0.60), (1.0, 0.60), (1.25, -0.10), (2.0, -0.10)], 'very thick', 'A', (0.5, 0.60, 'above')),
    ([(0, 0), (1.0, 0), (1.25, 0.35), (2.0, 0.35)], 'very thick,dashed', 'B', (1.75, 0.35, 'above'))],
    '$t$ / s', '$v$ / m s$^{-1}$', c=0.6, y0=-2, xlab_every=2, ylab_every=1, xf='%.1f', yf='%.1f')
Q.append(mc(2,
    r'兩個滑塊 A 和 B 在水平的氣墊導軌上沿同一直線正碰。下圖顯示兩個滑塊的速度 $v$ 隨時間 $t$ 的變化（A：實線；B：虛線），其中取 A 原來的運動方向為正。質量之比 $m_A:m_B$ 是多少？',
    r'Two gliders A and B make a head-on collision along a straight line on a horizontal air track. The graph below shows how the velocity $v$ of each glider varies with time $t$ (A: solid line; B: dashed line), with the original direction of motion of A taken as positive. What is the ratio of masses $m_A:m_B$?',
    sf(ratio, 2) + ' : 1', [sf(1 / ratio, 2) + ' : 1', sf(vB / (uA + vA), 2) + ' : 1', sf((uA + vA) / vB, 2) + ' : 1'], 'D',
    r'$m_A\Delta v_A=-m_B\Delta v_B$：$m_A(-0.10-0.60)=-m_B(0.35-0)$，$\dfrac{m_A}{m_B}=\dfrac{0.35}{0.70}=%s$。A：比例倒轉；B：A 碰撞後的速度沒有用負號（$\dfrac{0.35}{0.50}$）；C：同一錯誤再倒轉。' % sf(ratio, 2),
    r'$m_A\Delta v_A=-m_B\Delta v_B$: $m_A(-0.10-0.60)=-m_B(0.35-0)$, $\dfrac{m_A}{m_B}=\dfrac{0.35}{0.70}=%s$. A: ratio inverted; B: A’s final velocity not taken as negative ($\dfrac{0.35}{0.50}$); C: the same error, inverted.' % sf(ratio, 2),
    fig_zh=VT20('zh'), fig_en=VT20('en')))
close(ratio, 0.5)

# MC21 判斷題：力、動量改變、速度改變
Q.append(mc(2,
    r'在光滑水平路軌上，質量較大的小車 X 與質量較小的小車 Y 相撞。在碰撞期間，下列哪些敘述是正確的？\\(1) X 作用於 Y 的力與 Y 作用於 X 的力量值相等。\\(2) X 的動量改變的量值等於 Y 的動量改變的量值。\\(3) X 的速度改變的量值等於 Y 的速度改變的量值。',
    r'On a smooth horizontal track, a heavier trolley X collides with a lighter trolley Y. During the collision, which of the following statements are correct?\\(1) The force exerted by X on Y and the force exerted by Y on X have equal magnitudes.\\(2) The magnitude of the change in momentum of X equals that of Y.\\(3) The magnitude of the change in velocity of X equals that of Y.',
    st('12'), [st('1'), st('2'), st('123')], 'A',
    r'(1) 牛頓第三定律。(2) 兩力大小相等、作用時間相同，所以衝量（動量改變）大小相等。(3) $\Delta v=\dfrac{\Delta p}{m}$，X 的質量較大，速度改變較小，所以錯。',
    r'(1) Newton’s third law. (2) Equal forces act for the same time, so the impulses (changes in momentum) have equal magnitudes. (3) $\Delta v=\dfrac{\Delta p}{m}$; X is heavier so its change in velocity is smaller; it is wrong.'))

# MC22 符號：m 撞 2m 黏在一起
Q.append(mc(2,
    r'一個質量為 $m$ 的物體以速率 $u$ 在光滑水平面上運動，撞向一個質量為 $2m$ 的靜止物體，碰撞後兩者黏在一起。兩者其後的速率是多少？',
    r'An object of mass $m$ moves at speed $u$ on a smooth horizontal surface and hits a stationary object of mass $2m$. The two stick together after the collision. What is their speed afterwards?',
    r'$\dfrac{u}{3}$', [r'$\dfrac{u}{2}$', r'$\dfrac{2u}{3}$', r'$u$'], 'B',
    r'$mu=(m+2m)v$，$v=\dfrac{u}{3}$。A：誤以為總質量是 $2m$；C：把 $2m$ 放在分子；D：以為速率不變。',
    r'$mu=(m+2m)v$, $v=\dfrac{u}{3}$. A: takes the total mass as $2m$; C: puts $2m$ in the numerator; D: assumes the speed is unchanged.'))

# MC23 三車連續黏合
m, u = 1.0, 4.0
v1 = m * u / (2 * m)
v2 = m * u / (4 * m)
Q.append(mc(2,
    r'在光滑的水平路軌上，小車 A（1.0 kg）以 4.0 m s$^{-1}$ 撞向靜止的小車 B（1.0 kg），兩車黏在一起後再撞向靜止的小車 C（2.0 kg），三車黏在一起。三車最後的速率是多少？',
    r'On a smooth horizontal track, trolley A (1.0 kg) moving at 4.0 m s$^{-1}$ hits a stationary trolley B (1.0 kg). After sticking together, they hit a stationary trolley C (2.0 kg) and all three stick together. What is the final speed of the three trolleys?',
    ms(v2), [ms(v1), ms(u / 3), ms(m * u / 2.0 / 4)], 'C',
    r'整個過程無外力，總動量一直是 $(1.0)(4.0)=4.0$ kg m s$^{-1}$：$4.0=(1.0+1.0+2.0)v$，$v=%s$ m s$^{-1}$。A：只計算了第一次碰撞；B：誤把總質量當作 3.0 kg；D：第一次碰撞後的速率正確（2.0 m s$^{-1}$），但第二次碰撞時只用了 A 的質量計算動量：$(1.0)(2.0)=(4.0)v$。' % sf(v2, 2),
    r'No external force acts throughout, so the total momentum stays $(1.0)(4.0)=4.0$ kg m s$^{-1}$: $4.0=(1.0+1.0+2.0)v$, $v=%s$ m s$^{-1}$. A: only the first collision is considered; B: total mass wrongly taken as 3.0 kg; D: the speed after the first collision (2.0 m s$^{-1}$) is correct, but only the mass of A is used for the momentum in the second collision: $(1.0)(2.0)=(4.0)v$.' % sf(v2, 2)))
close(v2, 1.0)

# MC24 貨車與私家車迎頭相撞後靜止
m1, u1, m2, u2 = 3000.0, 8.0, 1200.0, -20.0
v = (m1 * u1 + m2 * u2) / (m1 + m2)
w = (m1 * u1 - m2 * u2) / (m1 + m2)
Q.append(mc(2,
    r'在一條水平直路上，一輛質量為 3000 kg、以 8.0 m s$^{-1}$ 向東行駛的貨車，與一輛質量為 1200 kg、以 20 m s$^{-1}$ 向西行駛的私家車迎頭相撞，碰撞後兩車扣在一起。碰撞期間路面的摩擦力可略去不計。兩車剛碰撞後的速度是多少？',
    r'On a straight horizontal road, a lorry of mass 3000 kg moving east at 8.0 m s$^{-1}$ collides head-on with a car of mass 1200 kg moving west at 20 m s$^{-1}$. The two vehicles lock together. Friction from the road during the collision is negligible. What is the velocity of the vehicles just after the collision?',
    dv(v, axis='ew'), [dv(w, axis='ew'), dv(-w, axis='ew'), dv(-(20 - 8.0) / 2, axis='ew')], 'D',
    r'取向東為正：$(3000)(8.0)+(1200)(-20)=0$，總動量為零，兩車剛碰撞後靜止。A、B：私家車的速度沒有加負號（$\dfrac{24000+24000}{4200}$）；C：只把速率相減再除以 2。',
    r'Take east as positive: $(3000)(8.0)+(1200)(-20)=0$. The total momentum is zero, so the vehicles are at rest just after the collision. A, B: no negative sign for the car’s velocity ($\dfrac{24000+24000}{4200}$); C: just subtracts the speeds and divides by 2.'))
close(v, 0.0)

# MC25 求 B 碰撞前的速度
mA, uA, mB = 2.0, 3.0, 1.0
uB = -mA * uA / mB
Q.append(mc(2,
    r'在光滑水平面上，質量為 2.0 kg 的物體 A 以 3.0 m s$^{-1}$ 向右運動，與質量為 1.0 kg 的物體 B 迎頭相撞。碰撞後兩物黏在一起並立即靜止。碰撞前 B 的速度是多少？',
    r'On a smooth horizontal surface, object A of mass 2.0 kg moves to the right at 3.0 m s$^{-1}$ and collides head-on with object B of mass 1.0 kg. After the collision the two objects stick together and are immediately at rest. What was the velocity of B before the collision?',
    dv(uB), [dv(-uB), dv(-uA), dv(-uA / 2)], 'A',
    RZ + r'碰撞後總動量為零：$(2.0)(3.0)+(1.0)u_B=0$，$u_B=-6.0$ m s$^{-1}$，即 6.0 m s$^{-1}$ 向左。B：方向錯誤（若兩物同向，總動量不可能為零）；C：以為兩物速率相同；D：質量比倒轉。',
    RE + r'The total momentum after is zero: $(2.0)(3.0)+(1.0)u_B=0$, $u_B=-6.0$ m s$^{-1}$, i.e. 6.0 m s$^{-1}$ to the left. B: wrong direction (if both moved the same way the total momentum could not be zero); C: assumes equal speeds; D: mass ratio inverted.'))

# MC26 滑板者接迎面飛來的球
M, u, mb, ub = 45.0, 1.0, 0.50, -8.0
v = (M * u + mb * ub) / (M + mb)
Q.append(mc(2,
    r'一名學生站在滑板上，學生和滑板的總質量為 45 kg，在光滑地面上以 1.0 m s$^{-1}$ 向右滑行。他接住一個迎面飛來、質量為 0.50 kg、以 8.0 m s$^{-1}$ 向左水平運動的球。學生接球後的速度是多少？',
    r'A student stands on a skateboard; the total mass of the student and the skateboard is 45 kg. They glide to the right on smooth ground at 1.0 m s$^{-1}$. He catches a ball of mass 0.50 kg moving horizontally towards him to the left at 8.0 m s$^{-1}$. What is the velocity of the student after the catch?',
    dv(v), [dv((M * u - mb * ub) / (M + mb)), dv(-v), dv(u)], 'B',
    RZ + r'$(45)(1.0)+(0.50)(-8.0)=(45.5)v$，$v=+%s$ m s$^{-1}$，向右。A：球的速度沒有加負號；C：方向錯誤；D：以為接球不影響學生的速度。' % sf(v, 2),
    RE + r'$(45)(1.0)+(0.50)(-8.0)=(45.5)v$, $v=+%s$ m s$^{-1}$, to the right. A: no negative sign for the ball’s velocity; C: wrong direction; D: assumes catching the ball does not affect the student.' % sf(v, 2)))
close(v, 41 / 45.5)

# MC27 光閘求質量
L_, t1, t2, mA = 0.050, 0.10, 0.25, 0.20
u, v = L_ / t1, L_ / t2
mB = mA * u / v - mA
Q.append(mc(2,
    r'在水平的氣墊導軌上，質量為 0.20 kg 的滑塊 A 撞向靜止的滑塊 B，碰撞後兩者黏在一起。A 上的擋光片長 5.0 cm。碰撞前擋光片遮擋光閘 1 的時間為 0.10 s；碰撞後擋光片遮擋光閘 2 的時間為 0.25 s。B 的質量是多少？',
    r'On a horizontal air track, glider A of mass 0.20 kg hits a stationary glider B and the two stick together. The card on A is 5.0 cm long. Before the collision, the card blocks light gate 1 for 0.10 s; after the collision, it blocks light gate 2 for 0.25 s. What is the mass of B?',
    sf(mB, 2) + ' kg', [sf(mA * t1 / t2, 2) + ' kg', sf(mA * u / v, 2) + ' kg', sf(mA * (u - v) / u, 2) + ' kg'], 'C',
    r'$u=\dfrac{0.050}{0.10}=%s$ m s$^{-1}$，$v=\dfrac{0.050}{0.25}=%s$ m s$^{-1}$。$(0.20)(%s)=(0.20+m_B)(%s)$，$m_B=%s$ kg。A：直接用時間代替速率（$\dfrac{0.20\times0.10}{0.25}$）；B：$0.50$ kg 是總質量；D：$m_B=\dfrac{m_A(u-v)}{v}$ 中誤除以 $u$（$\dfrac{0.20(0.50-0.20)}{0.50}$）。' % (sf(u, 2), sf(v, 2), sf(u, 2), sf(v, 2), sf(mB, 2)),
    r'$u=\dfrac{0.050}{0.10}=%s$ m s$^{-1}$, $v=\dfrac{0.050}{0.25}=%s$ m s$^{-1}$. $(0.20)(%s)=(0.20+m_B)(%s)$, $m_B=%s$ kg. A: uses the times in place of the speeds ($\dfrac{0.20\times0.10}{0.25}$); B: $0.50$ kg is the total mass; D: in $m_B=\dfrac{m_A(u-v)}{v}$, divided by $u$ instead of $v$ ($\dfrac{0.20(0.50-0.20)}{0.50}$).' % (sf(u, 2), sf(v, 2), sf(u, 2), sf(v, 2), sf(mB, 2))))
close(mB, 0.30)

# MC28 表格：求 Y 碰撞後的速度
mX, mY, uX, uY, vX = 0.50, 0.25, 4.0, -2.0, 1.0
vY = (mX * uX + mY * uY - mX * vX) / mY
TB28 = lambda L: table(L, [(('', ''), [('X', 'X'), ('Y', 'Y')]),
                           (('質量 / kg', 'mass / kg'), ['0.50', '0.25']),
                           (('碰撞前速度 / m s$^{-1}$', 'velocity before / m s$^{-1}$'), ['$+4.0$', '$-2.0$']),
                           (('碰撞後速度 / m s$^{-1}$', 'velocity after / m s$^{-1}$'), ['$+1.0$', '?'])], hw=4.4)
Q.append(mc(2,
    r'兩個球 X 和 Y 在光滑水平面上沿同一直線正碰。下表列出兩球的質量及速度（取向右為正）。碰撞後 Y 的速度是多少？',
    r'Two balls X and Y make a head-on collision along a straight line on a smooth horizontal surface. The table below shows their masses and velocities (rightwards positive). What is the velocity of Y after the collision?',
    r'$+%s$ m s$^{-1}$' % sf(vY, 2), [r'$-%s$ m s$^{-1}$' % sf(vY, 2), r'$+%s$ m s$^{-1}$' % sf((mX * uX - mY * uY - mX * vX) / mY, 2), r'$+%s$ m s$^{-1}$' % sf((mX * uX + mY * uY) / mY - vX, 2)], 'D',
    r'$(0.50)(4.0)+(0.25)(-2.0)=(0.50)(1.0)+(0.25)v_Y$，$1.5=0.50+0.25v_Y$，$v_Y=+%s$ m s$^{-1}$。A：符號錯誤；B：Y 碰撞前的速度沒有用負號（$\dfrac{2.0+0.5-0.5}{0.25}$）；C：把 X 的末速度直接由 $\dfrac{1.5}{0.25}$ 減去。' % sf(vY, 2),
    r'$(0.50)(4.0)+(0.25)(-2.0)=(0.50)(1.0)+(0.25)v_Y$, $1.5=0.50+0.25v_Y$, $v_Y=+%s$ m s$^{-1}$. A: wrong sign; B: Y’s initial velocity not taken as negative ($\dfrac{2.0+0.5-0.5}{0.25}$); C: subtracts X’s final velocity directly from $\dfrac{1.5}{0.25}$.' % sf(vY, 2),
    fig_zh=TB28('zh'), fig_en=TB28('en')))
close(vY, 4.0)

# MC29 系統的選取
Q.append(mc(2,
    r'一個球由靜止自由下落。空氣阻力可略去不計。在球下落期間，下列哪個系統的總動量守恆？\\(1) 只有球\\(2) 球和地球\\(3) 只有地球',
    r'A ball falls freely from rest. Air resistance is negligible. While the ball is falling, the total momentum of which system is conserved?\\(1) the ball alone\\(2) the ball and the Earth\\(3) the Earth alone',
    st('2'), [st('1'), st('12'), st('23')], 'A',
    r'球受地球的引力（外力）而動量增加；地球亦受球的引力而有向上的動量改變。把球和地球當作一個系統，兩者之間的引力是內力，總動量守恆。',
    r'The ball is pulled by the Earth’s gravity (an external force on the ball), so its momentum increases; the Earth is pulled by the ball and gains upward momentum. For the ball–Earth system the gravitational forces are internal, so the total momentum is conserved.'))

# MC30 一卡撞三卡
m, u = 2.0e4, 1.5
v = m * u / (4 * m)
Q.append(mc(2,
    r'在水平路軌上，一卡質量為 $2.0\times10^{4}$ kg 的車卡以 1.5 m s$^{-1}$ 撞向三卡連在一起的靜止車卡，每卡質量也是 $2.0\times10^{4}$ kg。碰撞後四卡扣在一起。摩擦力可略去不計。四卡其後的速率是多少？',
    r'On a horizontal track, a wagon of mass $2.0\times10^{4}$ kg moving at 1.5 m s$^{-1}$ hits a line of three stationary wagons coupled together, each also of mass $2.0\times10^{4}$ kg. All four wagons couple together. Friction is negligible. What is their speed afterwards?',
    ms(v), [ms(u / 3), ms(u / 2), ms(u)], 'B',
    r'$m(1.5)=(4m)v$，$v=%s$ m s$^{-1}$（$0.375$ 取兩位有效數字）。A：只除以靜止車卡的總質量 $3m$；C：當作只與一卡相撞；D：以為速率不變。' % sf(v, 2),
    r'$m(1.5)=(4m)v$, $v=%s$ m s$^{-1}$ ($0.375$ to 2 sig. fig.). A: divides by the mass of the stationary wagons $3m$ only; C: treats it as a collision with one wagon; D: assumes the speed is unchanged.' % sf(v, 2)))

# MC31 符號：2m 以 3v 撞靜止 m
Q.append(mc(2,
    r'在光滑水平面上，質量為 $2m$ 的物體 P 以速率 $3v$ 撞向質量為 $m$ 的靜止物體 Q。碰撞後 P 以速率 $v$ 沿原方向繼續運動。碰撞後 Q 的速率是多少？',
    r'On a smooth horizontal surface, object P of mass $2m$ moving at speed $3v$ hits a stationary object Q of mass $m$. After the collision P continues in its original direction at speed $v$. What is the speed of Q after the collision?',
    r'$4v$', [r'$2v$', r'$3v$', r'$6v$'], 'C',
    r'$(2m)(3v)=(2m)(v)+m\,v_Q$，$v_Q=4v$。A：只把速率相減（$3v-v$）；B：以為 Q 取得 P 原來的速率；D：漏了 P 碰撞後的動量。',
    r'$(2m)(3v)=(2m)(v)+m\,v_Q$, $v_Q=4v$. A: just subtracts the speeds ($3v-v$); B: assumes Q takes P’s original speed; D: ignores P’s final momentum.'))

# MC32 冰球迎頭相撞，求 A（圖）
m, uA, uB, vB = 0.17, 5.0, -3.0, 4.0
vA = uA + uB - vB
Q.append(mc(2,
    r'在冰面上，兩個相同的冰球 A 和 B（每個質量 0.17 kg）沿同一直線迎頭相撞，如下圖所示。碰撞前 A 以 5.0 m s$^{-1}$ 向右運動，B 以 3.0 m s$^{-1}$ 向左運動；碰撞後 B 以 4.0 m s$^{-1}$ 向右運動。摩擦力可略去不計。碰撞後 A 的速度是多少？',
    r'On ice, two identical pucks A and B (each of mass 0.17 kg) collide head-on along a straight line, as shown below. Before the collision A moves to the right at 5.0 m s$^{-1}$ and B moves to the left at 3.0 m s$^{-1}$; after the collision B moves to the right at 4.0 m s$^{-1}$. Friction is negligible. What is the velocity of A after the collision?',
    dv(vA), [dv(-vA), dv(uA - uB - vB), dv(uA + uB + vB)], 'D',
    RZ + r'質量相同，可直接比較速度：$5.0+(-3.0)=v_A+4.0$，$v_A=-2.0$ m s$^{-1}$，即 2.0 m s$^{-1}$ 向左。A：方向錯誤；B：B 碰撞前的速度沒有加負號（$5.0+3.0-4.0$）；C：B 碰撞後的速度符號錯誤（$5.0-3.0+4.0$）。',
    RE + r'The masses are equal, so the velocities can be compared directly: $5.0+(-3.0)=v_A+4.0$, $v_A=-2.0$ m s$^{-1}$, i.e. 2.0 m s$^{-1}$ to the left. A: wrong direction; B: no negative sign for B’s initial velocity ($5.0+3.0-4.0$); C: wrong sign for B’s final velocity ($5.0-3.0+4.0$).',
    **figs(panel, [('before', [dict(k='ball', x=1.6, w=1.0, n='A', v='5.0 m s$^{-1}$', d=1), dict(k='ball', x=5.0, w=1.0, n='B', v='3.0 m s$^{-1}$', d=-1)]),
                   ('after', [dict(k='ball', x=1.6, w=1.0, n='A', v='?', d=0), dict(k='ball', x=5.0, w=1.0, n='B', v='4.0 m s$^{-1}$', d=1)])])))
close(vA, -2.0)

# MC33 泥膠水平擲向迎面而來的小車（圖）
M, u, m, uc = 1.6, 0.50, 0.40, -3.0
v = (M * u + m * uc) / (M + m)
Q.append(mc(2,
    r'一架質量為 1.6 kg 的小車在光滑水平路軌上以 0.50 m s$^{-1}$ 向右運動。一名學生把一團質量為 0.40 kg 的泥膠以 3.0 m s$^{-1}$ 水平向左擲向小車，泥膠黏在小車上，如下圖所示。小車其後的速度是多少？',
    r'A trolley of mass 1.6 kg moves to the right at 0.50 m s$^{-1}$ on a smooth horizontal track. A student throws a lump of plasticine of mass 0.40 kg horizontally to the left at 3.0 m s$^{-1}$ towards the trolley, and it sticks to the trolley, as shown below. What is the velocity of the trolley afterwards?',
    dv(v), [dv((M * u - m * uc) / (M + m)), dv(-v), dv((M * u + m * uc) / M)], 'A',
    RZ + r'$(1.6)(0.50)+(0.40)(-3.0)=(2.0)v$，$v=-0.20$ m s$^{-1}$，即 0.20 m s$^{-1}$ 向左。B：泥膠的速度沒有加負號；C：方向錯誤；D：只除以小車的質量。',
    RE + r'$(1.6)(0.50)+(0.40)(-3.0)=(2.0)v$, $v=-0.20$ m s$^{-1}$, i.e. 0.20 m s$^{-1}$ to the left. B: no negative sign for the plasticine’s velocity; C: wrong direction; D: divides by the trolley’s mass only.',
    **figs(panel, [(None, [dict(x=1.6, m='1.6 kg', v='0.50 m s$^{-1}$', d=1), dict(k='ball', x=5.2, w=1.6, n=('泥膠', 'plasticine'), v='3.0 m s$^{-1}$', d=-1, m='0.40 kg'), ])])))
close(v, -0.20)

# MC34 由反彈求質量
mA, u, vA, vB = 0.30, 4.0, -1.0, 2.5
mB = mA * (u - vA) / vB
Q.append(mc(2,
    r'在光滑水平面上，質量為 0.30 kg 的球 A 以 4.0 m s$^{-1}$ 撞向靜止的球 B。碰撞後 A 以 1.0 m s$^{-1}$ 沿原路反彈，B 以 2.5 m s$^{-1}$ 向前運動。B 的質量是多少？',
    r'On a smooth horizontal surface, ball A of mass 0.30 kg moving at 4.0 m s$^{-1}$ hits a stationary ball B. After the collision A rebounds along its original path at 1.0 m s$^{-1}$ and B moves forward at 2.5 m s$^{-1}$. What is the mass of B?',
    sf(mB, 2) + ' kg', [sf(mA * (u + vA) / vB, 2) + ' kg', sf(mA * u / vB, 2) + ' kg', sf(mA * (-vA) / vB, 2) + ' kg'], 'B',
    r'取 A 原來的方向為正：$(0.30)(4.0)=(0.30)(-1.0)+m_B(2.5)$，$m_B=\dfrac{1.5}{2.5}=%s$ kg。A：A 的反彈速度沒有加負號（$\dfrac{0.30\times3.0}{2.5}$）；C：漏了 A 碰撞後的動量；D：只用了 A 碰撞後的動量。' % sf(mB, 2),
    r'Take A’s original direction as positive: $(0.30)(4.0)=(0.30)(-1.0)+m_B(2.5)$, $m_B=\dfrac{1.5}{2.5}=%s$ kg. A: no negative sign for A’s rebound velocity ($\dfrac{0.30\times3.0}{2.5}$); C: ignores A’s final momentum; D: uses only A’s final momentum.' % sf(mB, 2)))
close(mB, 0.6)

# MC35 判斷題：衛星與碎片
Q.append(mc(2,
    r'在太空中，一塊細小的碎片撞向一顆質量大得多的人造衛星，並嵌在衛星上。下列有關這次碰撞的敘述，哪些是正確的？\\(1) 碎片的動量改變的量值等於衛星的動量改變的量值。\\(2) 碎片的速度改變的量值大於衛星的速度改變的量值。\\(3) 碎片所受的力大於衛星所受的力。',
    r'In space, a small piece of debris hits a much more massive satellite and becomes embedded in it. Which of the following statements about the collision are correct?\\(1) The magnitude of the change in momentum of the debris equals that of the satellite.\\(2) The magnitude of the change in velocity of the debris is greater than that of the satellite.\\(3) The force on the debris is greater than the force on the satellite.',
    st('12'), [st('1'), st('13'), st('123')], 'C',
    r'(1) 總動量守恆，兩者的動量改變大小相等、方向相反。(2) $\Delta v=\dfrac{\Delta p}{m}$，碎片質量小，速度改變大。(3) 牛頓第三定律：兩力大小相等，所以錯。',
    r'(1) The total momentum is conserved, so the changes in momentum are equal in size and opposite in direction. (2) $\Delta v=\dfrac{\Delta p}{m}$; the debris has a small mass, so a large change in velocity. (3) Newton’s third law: the forces are equal in magnitude; it is wrong.'))

# MC36 求 A 碰撞前的速率
mA, mB, uB, v = 0.50, 1.5, -1.0, 0.25
uA = ((mA + mB) * v - mB * uB) / mA
Q.append(mc(2,
    r'在光滑水平面上，質量為 0.50 kg 的方塊 A 向右運動，與質量為 1.5 kg、以 1.0 m s$^{-1}$ 向左運動的方塊 B 迎頭相撞。碰撞後兩方塊黏在一起，以 0.25 m s$^{-1}$ 向右運動。碰撞前 A 的速率是多少？',
    r'On a smooth horizontal surface, block A of mass 0.50 kg moves to the right and collides head-on with block B of mass 1.5 kg moving to the left at 1.0 m s$^{-1}$. After the collision the blocks stick together and move to the right at 0.25 m s$^{-1}$. What was the speed of A before the collision?',
    ms(uA), [ms((mA + mB) * v / mA), ms(abs(((mA + mB) * v + mB * uB) / mA)), ms((mA * v - mB * uB) / mA)], 'D',
    RZ + r'$(0.50)u_A+(1.5)(-1.0)=(2.0)(0.25)$，$u_A=\dfrac{0.50+1.5}{0.50}=%s$ m s$^{-1}$。A：漏了 B 的動量；B：B 的速度沒有加負號；C：碰撞後只用了 A 的質量。' % sf(uA, 2),
    RE + r'$(0.50)u_A+(1.5)(-1.0)=(2.0)(0.25)$, $u_A=\dfrac{0.50+1.5}{0.50}=%s$ m s$^{-1}$. A: leaves out B’s momentum; B: no negative sign for B’s velocity; C: uses only A’s mass after the collision.' % sf(uA, 2)))
close(uA, 4.0)

# MC37 男孩跳上前方移動中的手推車
mb, ub, mc2, uc = 40.0, 3.0, 20.0, 1.0
v = (mb * ub + mc2 * uc) / (mb + mc2)
Q.append(mc(2,
    r'一名質量為 40 kg 的男孩以 3.0 m s$^{-1}$ 向前跑，然後水平跳上前方一架質量為 20 kg、以 1.0 m s$^{-1}$ 沿相同方向運動的手推車。地面的摩擦力可略去不計。男孩站在手推車上後，手推車的速率是多少？',
    r'A boy of mass 40 kg runs forward at 3.0 m s$^{-1}$ and jumps horizontally onto a cart of mass 20 kg ahead of him, which is moving in the same direction at 1.0 m s$^{-1}$. Friction from the ground is negligible. What is the speed of the cart once the boy is standing on it?',
    ms(v), [ms((mb * ub - mc2 * uc) / (mb + mc2)), ms(mb * ub / (mb + mc2)), ms((mb * ub + mc2 * uc) / mc2)], 'A',
    r'同向運動，動量都是正：$(40)(3.0)+(20)(1.0)=(60)v$，$v=%s$ m s$^{-1}$。B：誤把手推車的動量當作負值；C：當作手推車原來靜止；D：只除以手推車的質量。' % sf(v, 2),
    r'Both move in the same direction, so both momenta are positive: $(40)(3.0)+(20)(1.0)=(60)v$, $v=%s$ m s$^{-1}$. B: cart’s momentum wrongly taken as negative; C: treats the cart as initially at rest; D: divides by the cart’s mass only.' % sf(v, 2)))

# MC38 由動量值求 B 的末動量
pA1, pA2, pB1 = 0.60, 0.20, -0.10
pB2 = pA1 + pB1 - pA2
Q.append(mc(2,
    r'兩架小車 A 和 B 在光滑水平路軌上相撞（取向右為正）。在碰撞中，A 的動量由 $+0.60$ kg m s$^{-1}$ 變為 $+0.20$ kg m s$^{-1}$。碰撞前 B 的動量為 $-0.10$ kg m s$^{-1}$。碰撞後 B 的動量是多少？',
    r'Two trolleys A and B collide on a smooth horizontal track (rightwards positive). In the collision, the momentum of A changes from $+0.60$ kg m s$^{-1}$ to $+0.20$ kg m s$^{-1}$. The momentum of B before the collision is $-0.10$ kg m s$^{-1}$. What is the momentum of B after the collision?',
    r'$+%s$ kg m s$^{-1}$' % sf(pB2, 2), [r'$+%s$ kg m s$^{-1}$' % sf(pA1 - pA2, 2), r'$+%s$ kg m s$^{-1}$' % sf(pA1 - pB1 - pA2, 2), r'$+%s$ kg m s$^{-1}$' % sf(pA2, 2)], 'B',
    r'$0.60+(-0.10)=0.20+p_B$，$p_B=+%s$ kg m s$^{-1}$。A：只計算了 A 的動量改變，漏了 B 原有的動量；C：B 原有的動量沒有加負號；D：以為 B 的末動量等於 A 的末動量。' % sf(pB2, 2),
    r'$0.60+(-0.10)=0.20+p_B$, $p_B=+%s$ kg m s$^{-1}$. A: only A’s change in momentum is used, B’s initial momentum is left out; C: B’s initial momentum not taken as negative; D: assumes B’s final momentum equals A’s.' % sf(pB2, 2)))
close(pB2, 0.30)

# MC39 大魚吞小魚
M, u, m, us = 4.0, 0.50, 0.20, -2.0
v = (M * u + m * us) / (M + m)
Q.append(mc(2,
    r'一條質量為 4.0 kg 的大魚以 0.50 m s$^{-1}$ 向前游，吞下一條迎面游來、質量為 0.20 kg、速率為 2.0 m s$^{-1}$ 的小魚。水的阻力可略去不計。大魚剛吞下小魚後的速率是多少？',
    r'A large fish of mass 4.0 kg swims forward at 0.50 m s$^{-1}$ and swallows a small fish of mass 0.20 kg swimming towards it at 2.0 m s$^{-1}$. Water resistance is negligible. What is the speed of the large fish just after swallowing the small fish?',
    ms(v), [ms((M * u - m * us) / (M + m)), ms((M * u + m * us) / M), ms(u)], 'C',
    r'取大魚的方向為正：$(4.0)(0.50)+(0.20)(-2.0)=(4.2)v$，$v=%s$ m s$^{-1}$。A：小魚的速度沒有加負號；B：只除以大魚的質量；D：以為速率不變。' % sf(v, 2),
    r'Take the large fish’s direction as positive: $(4.0)(0.50)+(0.20)(-2.0)=(4.2)v$, $v=%s$ m s$^{-1}$. A: no negative sign for the small fish’s velocity; B: divides by the large fish’s mass only; D: assumes no change.' % sf(v, 2)))

# MC40 哪一組不符合動量守恆
opts40 = [(2.0, 2.0), (1.0, 4.0), (1.5, 3.0), (1.0, 2.0)]
for a_, b_ in opts40[:3]:
    close(2.0 * a_ + 1.0 * b_, 6.0)
Q.append(mc(2,
    r'在光滑水平路軌上，質量為 2.0 kg 的小車 A 以 3.0 m s$^{-1}$ 撞向質量為 1.0 kg 的靜止小車 B。碰撞後兩車都沿 A 原來的方向運動。下列哪一組碰撞後的速率（$v_A$，$v_B$）\textbf{不}符合動量守恆？',
    r'On a smooth horizontal track, trolley A of mass 2.0 kg moving at 3.0 m s$^{-1}$ hits a stationary trolley B of mass 1.0 kg. After the collision both trolleys move in A’s original direction. Which pair of speeds after the collision ($v_A$, $v_B$) does \textbf{not} agree with conservation of momentum?',
    r'$v_A=1.0$ m s$^{-1}$，$v_B=2.0$ m s$^{-1}$', [r'$v_A=2.0$ m s$^{-1}$，$v_B=2.0$ m s$^{-1}$', r'$v_A=1.0$ m s$^{-1}$，$v_B=4.0$ m s$^{-1}$', r'$v_A=1.5$ m s$^{-1}$，$v_B=3.0$ m s$^{-1}$'], 'D',
    r'碰撞前總動量 $=(2.0)(3.0)=6.0$ kg m s$^{-1}$。A：$4.0+2.0=6.0$；B：$2.0+4.0=6.0$；C：$3.0+3.0=6.0$；D：$2.0+2.0=4.0\neq6.0$，不符合動量守恆。',
    r'Total momentum before $=(2.0)(3.0)=6.0$ kg m s$^{-1}$. A: $4.0+2.0=6.0$; B: $2.0+4.0=6.0$; C: $3.0+3.0=6.0$; D: $2.0+2.0=4.0\neq6.0$, which violates conservation of momentum.'))

# =====================================================================
# MC 難（10）
# =====================================================================
# MC41 碰撞後滑上光滑斜坡
mA, u, mB = 2.0, 3.0, 1.0
v = mA * u / (mA + mB)
h = v ** 2 / (2 * g)
Q.append(mc(3,
    r'在光滑水平面上，質量為 2.0 kg 的方塊 A 以 3.0 m s$^{-1}$ 撞向質量為 1.0 kg 的靜止方塊 B，兩者黏在一起，然後一起滑上一個光滑的斜坡。兩方塊沿斜坡上升的最大豎直高度是多少？（$g=9.81$ m s$^{-2}$）',
    r'On a smooth horizontal surface, block A of mass 2.0 kg moving at 3.0 m s$^{-1}$ hits a stationary block B of mass 1.0 kg. They stick together and then slide up a smooth slope. What is the maximum vertical height reached by the blocks? ($g=9.81$ m s$^{-2}$)',
    sf(h, 2) + ' m', [sf(v ** 2 / g, 2) + ' m', sf(u ** 2 / (2 * g), 2) + ' m', sf((v / 2) ** 2 / (2 * g), 2) + ' m'], 'A',
    r'碰撞：$(2.0)(3.0)=(3.0)v$，$v=2.0$ m s$^{-1}$。上坡時動能轉為勢能：$h=\dfrac{v^2}{2g}=\dfrac{2.0^2}{2(9.81)}=%s$ m。B：漏了 $\dfrac{1}{2}$；C：用了 A 碰撞前的速率；D：誤把速率再減半。' % sf(h, 2),
    r'Collision: $(2.0)(3.0)=(3.0)v$, $v=2.0$ m s$^{-1}$. Up the slope KE becomes PE: $h=\dfrac{v^2}{2g}=\dfrac{2.0^2}{2(9.81)}=%s$ m. B: the $\dfrac{1}{2}$ is missing; C: uses A’s speed before the collision; D: wrongly halves the speed again.' % sf(h, 2)))

# MC42 碰撞後在粗糙面滑行
mA, u, mB, a = 0.60, 4.0, 0.20, 1.5
v = mA * u / (mA + mB)
sdist = v ** 2 / (2 * a)
Q.append(mc(3,
    r'質量為 0.60 kg 的冰壺模型 A 以 4.0 m s$^{-1}$ 撞向質量為 0.20 kg 的靜止模型 B，兩者黏在一起。碰撞後兩者在粗糙地面上以 1.5 m s$^{-2}$ 的勻減速滑行至停下。碰撞時間極短。兩者在碰撞後滑行的距離是多少？',
    r'A model curling stone A of mass 0.60 kg moving at 4.0 m s$^{-1}$ hits a stationary model B of mass 0.20 kg and the two stick together. After the collision they slide on rough ground with a uniform deceleration of 1.5 m s$^{-2}$ until they stop. The collision time is very short. How far do they slide after the collision?',
    sf(sdist, 2) + ' m', [sf(u ** 2 / (2 * a), 2) + ' m', sf(v ** 2 / a, 2) + ' m', sf(v / a, 2) + ' m'], 'B',
    r'碰撞：$(0.60)(4.0)=(0.80)v$，$v=3.0$ m s$^{-1}$。$0=v^2-2as$，$s=\dfrac{3.0^2}{2(1.5)}=%s$ m。A：用了碰撞前的速率 4.0 m s$^{-1}$；C：漏了 2；D：$\dfrac{v}{a}$ 是所需時間（s），不是距離。' % sf(sdist, 2),
    r'Collision: $(0.60)(4.0)=(0.80)v$, $v=3.0$ m s$^{-1}$. $0=v^2-2as$, $s=\dfrac{3.0^2}{2(1.5)}=%s$ m. A: uses the speed before the collision, 4.0 m s$^{-1}$; C: the factor 2 is missing; D: $\dfrac{v}{a}$ is the time taken (s), not the distance.' % sf(sdist, 2)))
close(sdist, 3.0)

# MC43 由末速度求質量（符號）
Q.append(mc(3,
    r'一個質量為 $m$ 的物體以速率 $v$ 撞向一個質量為 $M$ 的靜止物體，碰撞後兩者黏在一起，以速率 $\dfrac{v}{4}$ 運動。$M$ 是多少？',
    r'An object of mass $m$ moving at speed $v$ hits a stationary object of mass $M$. They stick together and move at speed $\dfrac{v}{4}$. What is $M$?',
    r'$3m$', [r'$15m$', r'$4m$', r'$\dfrac{m}{3}$'], 'C',
    r'$mv=(m+M)\dfrac{v}{4}$，$m+M=4m$，$M=3m$。A：誤用動能守恆 $\frac{1}{2}mv^2=\frac{1}{2}(m+M)\left(\dfrac{v}{4}\right)^2$，得 $m+M=16m$（黏合碰撞的動能不守恆）；B：$4m$ 是總質量，忘了減去 $m$；D：把兩件物體的角色倒轉，寫成 $Mv=(M+m)\dfrac{v}{4}$，得 $M=\dfrac{m}{3}$。',
    r'$mv=(m+M)\dfrac{v}{4}$, $m+M=4m$, $M=3m$. A: kinetic energy wrongly assumed conserved, $\frac{1}{2}mv^2=\frac{1}{2}(m+M)\left(\dfrac{v}{4}\right)^2$, giving $m+M=16m$ (kinetic energy is not conserved when the objects stick together); B: $4m$ is the total mass, $m$ not subtracted; D: the roles of the two objects are swapped, $Mv=(M+m)\dfrac{v}{4}$, giving $M=\dfrac{m}{3}$.'))

# MC44 三個相同滑塊連續碰撞
u = 0.90
Q.append(mc(3,
    r'三個完全相同的滑塊 A、B 和 C 放在水平的氣墊導軌上，B 和 C 原來靜止。A 以 0.90 m s$^{-1}$ 撞向 B，碰撞後 A 停下。B 其後撞向 C，B 和 C 黏在一起。C 最後的速率是多少？',
    r'Three identical gliders A, B and C are on a horizontal air track; B and C are initially at rest. A moves at 0.90 m s$^{-1}$ and hits B, after which A stops. B then hits C and B and C stick together. What is the final speed of C?',
    ms(u / 2), [ms(u), ms(u / 3), ms(u / 4)], 'D',
    r'第一次碰撞：$m(0.90)=m\,v_B$，$v_B=0.90$ m s$^{-1}$。第二次碰撞：$m(0.90)=(2m)v$，$v=%s$ m s$^{-1}$。亦可直接用總動量：$m(0.90)=0+(2m)v$。A：以為 C 取得 A 的速率；B：誤以為三個滑塊一起運動；C：誤以為兩次碰撞都令速率減半（$0.90\div2\div2$），忽略了第一次碰撞後 A 停下、B 取得 A 的全部動量。' % sf(u / 2, 2),
    r'First collision: $m(0.90)=m\,v_B$, $v_B=0.90$ m s$^{-1}$. Second collision: $m(0.90)=(2m)v$, $v=%s$ m s$^{-1}$. Alternatively use the total momentum directly: $m(0.90)=0+(2m)v$. A: assumes C takes A’s speed; B: wrongly assumes all three move together; C: wrongly assumes the speed halves in both collisions ($0.90\div2\div2$), ignoring that A stops after the first collision so that B takes all of A’s momentum.' % sf(u / 2, 2)))

# MC45 判斷題：反向運動
mP, uP, mQ, uQ = 2.0, 3.0, 1.0, -3.0
ptot = mP * uP + mQ * uQ
close(ptot / (mP + mQ), 1.0)
close((ptot - mQ * 3.0) / mP, 0.0)
Q.append(mc(3,
    r'在光滑水平面上，質量為 2.0 kg 的球 P 以 3.0 m s$^{-1}$ 向右運動，與質量為 1.0 kg、以 3.0 m s$^{-1}$ 向左運動的球 Q 迎頭相撞。下列哪些敘述是正確的？\\(1) 碰撞後兩球不可能都向左運動。\\(2) 若兩球碰撞後黏在一起，它們會以 1.0 m s$^{-1}$ 向右運動。\\(3) 若碰撞後 Q 以 3.0 m s$^{-1}$ 向右運動，P 碰撞後靜止。',
    r'On a smooth horizontal surface, ball P of mass 2.0 kg moves to the right at 3.0 m s$^{-1}$ and collides head-on with ball Q of mass 1.0 kg moving to the left at 3.0 m s$^{-1}$. Which of the following statements are correct?\\(1) After the collision the two balls cannot both move to the left.\\(2) If the balls stick together, they move to the right at 1.0 m s$^{-1}$.\\(3) If Q moves to the right at 3.0 m s$^{-1}$ after the collision, P is at rest after the collision.',
    st('123'), [st('12'), st('23'), st('2')], 'A',
    RZ + r'總動量 $=(2.0)(3.0)+(1.0)(-3.0)=+3.0$ kg m s$^{-1}$（向右）。(1) 若兩球都向左，總動量是負值，不可能。(2) $v=\dfrac{3.0}{3.0}=1.0$ m s$^{-1}$ 向右。(3) $3.0=2.0v_P+(1.0)(3.0)$，$v_P=0$。三項都正確。',
    RE + r'Total momentum $=(2.0)(3.0)+(1.0)(-3.0)=+3.0$ kg m s$^{-1}$ (to the right). (1) If both moved left, the total momentum would be negative, which is impossible. (2) $v=\dfrac{3.0}{3.0}=1.0$ m s$^{-1}$ to the right. (3) $3.0=2.0v_P+(1.0)(3.0)$, $v_P=0$. All three are correct.'))

# MC46 接藥球令手推車停下
M, u, m = 40.0, 1.5, 4.0
ub = M * u / m
Q.append(mc(3,
    r'一名學生坐在手推車上，學生和手推車的總質量為 40 kg，在光滑地面上以 1.5 m s$^{-1}$ 向前運動。另一名同學從正前方把一個質量為 4.0 kg 的藥球水平擲向他。學生接住藥球後，手推車剛好停下。藥球被接住前的速率是多少？',
    r'A student sits on a cart; the total mass of the student and the cart is 40 kg. They move forward on smooth ground at 1.5 m s$^{-1}$. A classmate standing directly in front throws a medicine ball of mass 4.0 kg horizontally towards him. After the student catches the ball, the cart just comes to rest. What was the speed of the ball just before it was caught?',
    ms(ub), [ms((M + m) * u / m), ms(u), ms(2 * ub)], 'B',
    r'接球後總動量為零，所以接球前兩者動量大小相等、方向相反：$(40)(1.5)=(4.0)u_b$，$u_b=%s$ m s$^{-1}$。A：誤把藥球的質量加入左邊；C：以為兩者速率相同；D：多乘了 2。' % sf(ub, 2),
    r'The total momentum after the catch is zero, so before the catch the two momenta are equal in size and opposite in direction: $(40)(1.5)=(4.0)u_b$, $u_b=%s$ m s$^{-1}$. A: adds the ball’s mass on the left; C: assumes equal speeds; D: an extra factor of 2.' % sf(ub, 2)))

# MC47 v–t 圖求 B 的質量
mA, uA, vA, uB, vB = 0.40, 0.80, -0.20, -0.40, 0.30
mB = mA * (uA - vA) / (vB - uB)
VT47 = lambda L: graph(L, 8, 12, 0.25, 0.10, [
    ([(0, 0.80), (1.0, 0.80), (1.25, -0.20), (2.0, -0.20)], 'very thick', 'A', (0.5, 0.80, 'above')),
    ([(0, -0.40), (1.0, -0.40), (1.25, 0.30), (2.0, 0.30)], 'very thick,dashed', 'B', (1.75, 0.30, 'above'))],
    '$t$ / s', '$v$ / m s$^{-1}$', c=0.5, y0=-4, xlab_every=2, ylab_every=2, xf='%.1f', yf='%.1f')
Q.append(mc(3,
    r'兩架小車 A 和 B 在光滑水平路軌上相向而行並正碰。下圖顯示兩車的速度 $v$ 隨時間 $t$ 的變化（A：實線；B：虛線；取向右為正）。A 的質量為 0.40 kg。B 的質量是多少？',
    r'Two trolleys A and B move towards each other on a smooth horizontal track and collide head-on. The graph below shows how the velocity $v$ of each trolley varies with time $t$ (A: solid line; B: dashed line; rightwards positive). The mass of A is 0.40 kg. What is the mass of B?',
    sf(mB, 2) + ' kg', [sf(mA * (uA + vA) / (vB - uB), 2) + ' kg', sf(abs(mA * (uA + vA) / (vB + uB)), 2) + ' kg', sf(mA * (vB - uB) / (uA - vA), 2) + ' kg'], 'C',
    r'$m_A\Delta v_A=-m_B\Delta v_B$：$(0.40)(-0.20-0.80)=-m_B[0.30-(-0.40)]$，$m_B=\dfrac{0.40}{0.70}=%s$ kg。A：A 的末速度沒有用負號（$\Delta v_A=0.60$）；B：兩車的末速度和初速度都忽略了符號（$\Delta v_A=0.60$，$\Delta v_B=-0.10$）；D：速度改變放錯位置。' % sf(mB, 2),
    r'$m_A\Delta v_A=-m_B\Delta v_B$: $(0.40)(-0.20-0.80)=-m_B[0.30-(-0.40)]$, $m_B=\dfrac{0.40}{0.70}=%s$ kg. A: A’s final velocity not taken as negative ($\Delta v_A=0.60$); B: signs ignored for both trolleys ($\Delta v_A=0.60$, $\Delta v_B=-0.10$); D: the changes in velocity are in the wrong places.' % sf(mB, 2),
    fig_zh=VT47('zh'), fig_en=VT47('en')))

# MC48 m 與 3m 相向，總動量為零
Q.append(mc(3,
    r'在光滑水平面上，質量為 $m$ 的球 X 以速率 $3u$ 向右運動，質量為 $3m$ 的球 Y 以速率 $u$ 向左運動，兩球迎頭相撞。碰撞後 X 以速率 $1.5u$ 向左運動。碰撞後 Y 的速度是多少？',
    r'On a smooth horizontal surface, ball X of mass $m$ moves to the right at speed $3u$ and ball Y of mass $3m$ moves to the left at speed $u$. The balls collide head-on. After the collision X moves to the left at speed $1.5u$. What is the velocity of Y after the collision?',
    (r'$0.5u$，向右', r'$0.5u$ to the right'),
    [(r'$0.5u$，向左', r'$0.5u$ to the left'), (r'$1.5u$，向右', r'$1.5u$ to the right'), (r'$2.5u$，向右', r'$2.5u$ to the right')], 'D',
    RZ + r'碰撞前總動量 $=m(3u)+3m(-u)=0$。$0=m(-1.5u)+3m\,v_Y$，$v_Y=+0.5u$，向右。A：方向錯誤；B：以為 Y 取得 X 的速率；C：Y 碰撞前的速度沒有加負號（$\dfrac{3u+3u+1.5u}{3}$）。',
    RE + r'Total momentum before $=m(3u)+3m(-u)=0$. $0=m(-1.5u)+3m\,v_Y$, $v_Y=+0.5u$, to the right. A: wrong direction; B: assumes Y takes X’s speed; C: no negative sign for Y’s initial velocity ($\dfrac{3u+3u+1.5u}{3}$).'))

# MC49 子彈穿過木塊後木塊在粗糙地面滑行
mb, ub, vb, M, F = 0.020, 400.0, 150.0, 2.0, 4.0
V = mb * (ub - vb) / M
a = F / M
dist = V ** 2 / (2 * a)
Q.append(mc(3,
    r'一顆質量為 20 g 的子彈以 400 m s$^{-1}$ 水平射入一塊質量為 2.0 kg 的靜止木塊，穿過木塊後以 150 m s$^{-1}$ 沿原方向飛出。木塊其後在水平地面上滑行，所受的摩擦力為 4.0 N。子彈穿過木塊的時間極短，子彈失去的質量可略去不計。木塊滑行的距離是多少？',
    r'A bullet of mass 20 g moving horizontally at 400 m s$^{-1}$ enters a stationary wooden block of mass 2.0 kg, passes through it and leaves at 150 m s$^{-1}$ in its original direction. The block then slides on the horizontal ground against a frictional force of 4.0 N. The bullet passes through the block in a very short time and any loss of mass is negligible. How far does the block slide?',
    sf(dist, 2) + ' m', [sf(V ** 2 / (2 * F), 2) + ' m', sf((mb * ub / M) ** 2 / (2 * a), 2) + ' m', sf(V ** 2 / a, 2) + ' m'], 'A',
    r'$(0.020)(400)=(0.020)(150)+(2.0)V$，$V=%s$ m s$^{-1}$。$a=\dfrac{4.0}{2.0}=2.0$ m s$^{-2}$，$s=\dfrac{V^2}{2a}=%s$ m。B：直接用力代替加速度；C：漏了子彈飛出後的動量（$V=4.0$ m s$^{-1}$）；D：漏了 2。' % (sf(V, 2), sf(dist, 2)),
    r'$(0.020)(400)=(0.020)(150)+(2.0)V$, $V=%s$ m s$^{-1}$. $a=\dfrac{4.0}{2.0}=2.0$ m s$^{-2}$, $s=\dfrac{V^2}{2a}=%s$ m. B: uses the force in place of the acceleration; C: ignores the bullet’s momentum after leaving ($V=4.0$ m s$^{-1}$); D: the factor 2 is missing.' % (sf(V, 2), sf(dist, 2))))
close(V, 2.5)

# MC50 粗糙桌面上的碰撞為何可用動量守恆
Q.append(mc(3,
    r'方塊 P 在粗糙的水平桌面上滑行，與靜止的方塊 Q 發生碰撞，碰撞時間極短。一名學生用動量守恆計算兩方塊剛碰撞後的速度。下列哪一項最能解釋為何這樣做是合理的？',
    r'Block P slides on a rough horizontal table and collides with a stationary block Q. The collision lasts a very short time. A student uses conservation of momentum to find the velocities of the blocks just after the collision. Which of the following best explains why this is reasonable?',
    ('碰撞期間兩方塊之間的力遠大於摩擦力，而且碰撞時間極短，摩擦力的衝量可略去不計', 'During the collision the forces between the blocks are much larger than friction, and the collision time is very short, so the impulse of friction is negligible'),
    [('碰撞期間摩擦力消失', 'Friction disappears during the collision'),
     ('兩方塊之間的力大小相等、方向相反，所以摩擦力被抵消', 'The forces between the blocks are equal and opposite, so friction is cancelled'),
     ('碰撞後兩方塊會在桌面上停下', 'The blocks come to rest on the table after the collision')], 'B',
    r'摩擦力是外力，在碰撞期間仍然存在；但碰撞時間極短，摩擦力的衝量 $f\Delta t$ 很小，相比兩方塊之間的巨大作用力可略去，所以碰撞前後瞬間總動量近似守恆。C：作用力與反作用力是內力，不會抵消外力。',
    r'Friction is an external force and still acts during the collision, but since the collision time is very short its impulse $f\Delta t$ is very small compared with the large forces between the blocks. So the total momentum just before and just after is approximately conserved. C: the action–reaction pair is internal and cannot cancel an external force.'))

# =====================================================================
# SQ 易（9）
# =====================================================================
# SQ1
mA, u, mB = 0.50, 0.80, 0.30
v = mA * u / (mA + mB)
Q.append(sq(1,
    r'在光滑的水平路軌上，質量為 0.50 kg 的小車 A 以 0.80 m s$^{-1}$ 撞向質量為 0.30 kg 的靜止小車 B，如下圖所示。碰撞後兩車黏在一起。',
    r'On a smooth horizontal track, trolley A of mass 0.50 kg moving at 0.80 m s$^{-1}$ hits a stationary trolley B of mass 0.30 kg, as shown below. The trolleys stick together after the collision.',
    [P(1, 2, r'寫出兩車的總動量守恆的條件。', r'State the condition under which the total momentum of the two trolleys is conserved.',
       r'系統不受淨外力作用（或外力的合力為零）。 \quad 1A', r'No net external force acts on the system (the resultant external force is zero). \quad 1A', '1A'),
     P(2, 3, r'求兩車碰撞後的速度。', r'Find the velocity of the trolleys after the collision.',
       r'$(0.50)(0.80)=(0.50+0.30)v$ \quad 1M\\$v=%s$ m s$^{-1}$，沿 A 原來的運動方向 \quad 1A' % sf(v, 2),
       r'$(0.50)(0.80)=(0.50+0.30)v$ \quad 1M\\$v=%s$ m s$^{-1}$ in A’s original direction of motion \quad 1A' % sf(v, 2), '1M+1A'),
     P(1, 2, r'兩車碰撞後的總動量是多少？', r'What is the total momentum of the trolleys after the collision?',
       r'$(0.80)(%s)=%s$ kg m s$^{-1}$（與碰撞前相同） \quad 1A' % (sf(v, 2), sf(mA * u, 2)), r'$(0.80)(%s)=%s$ kg m s$^{-1}$ (the same as before) \quad 1A' % (sf(v, 2), sf(mA * u, 2)), '1A')],
    **figs(panel, [('before', [dict(x=1.6, n='A', m='0.50 kg', v='0.80 m s$^{-1}$', d=1), dict(x=4.8, n='B', m='0.30 kg', d=0)])])))
close(v, 0.5)

# SQ2
mA, uA, mB, uB = 0.30, 0.50, 0.20, -0.40
v = (mA * uA + mB * uB) / (mA + mB)
Q.append(sq(1,
    r'在水平的氣墊導軌上，質量為 0.30 kg 的滑塊 A 以 0.50 m s$^{-1}$ 向右運動，質量為 0.20 kg 的滑塊 B 以 0.40 m s$^{-1}$ 向左運動，如下圖所示。兩滑塊迎頭相撞後黏在一起。摩擦力可略去不計。取向右為正。',
    r'On a horizontal air track, glider A of mass 0.30 kg moves to the right at 0.50 m s$^{-1}$ and glider B of mass 0.20 kg moves to the left at 0.40 m s$^{-1}$, as shown below. The gliders collide head-on and stick together. Friction is negligible. Take rightwards as positive.',
    [P(2, 2, r'寫出 A 和 B 碰撞前的動量（要包括正負號）。', r'Write down the momenta of A and B before the collision (include the signs).',
       r'$p_A=(0.30)(+0.50)=+%s$ kg m s$^{-1}$ \quad 1A\\$p_B=(0.20)(-0.40)=%s$ kg m s$^{-1}$ \quad 1A' % (sf(mA * uA, 2), sf(mB * uB, 2)),
       r'$p_A=(0.30)(+0.50)=+%s$ kg m s$^{-1}$ \quad 1A\\$p_B=(0.20)(-0.40)=%s$ kg m s$^{-1}$ \quad 1A' % (sf(mA * uA, 2), sf(mB * uB, 2)), '1A+1A'),
     P(2, 3, r'求兩滑塊碰撞後的速度，並寫出其方向。', r'Find the velocity of the gliders after the collision and state its direction.',
       r'$0.15+(-0.080)=(0.50)v$ \quad 1M\\$v=+%s$ m s$^{-1}$，即向右 \quad 1A' % sf(v, 2),
       r'$0.15+(-0.080)=(0.50)v$ \quad 1M\\$v=+%s$ m s$^{-1}$, i.e. to the right \quad 1A' % sf(v, 2), '1M+1A')],
    **figs(panel, [(None, [dict(x=1.6, n='A', m='0.30 kg', v='0.50 m s$^{-1}$', d=1), dict(x=5.0, n='B', m='0.20 kg', v='0.40 m s$^{-1}$', d=-1)])])))
close(v, 0.14)

# SQ3
mA, u, mB, vA = 0.10, 3.0, 0.15, -0.60
vB = (mA * u - mA * vA) / mB
dpA = mA * (vA - u)
Q.append(sq(1,
    r'在氣墊桌上，質量為 0.10 kg 的圓盤 A 以 3.0 m s$^{-1}$ 撞向質量為 0.15 kg 的靜止圓盤 B。碰撞後 A 以 0.60 m s$^{-1}$ 沿原路反彈，B 向前運動，如下圖所示。取 A 原來的運動方向為正。',
    r'On an air table, puck A of mass 0.10 kg moving at 3.0 m s$^{-1}$ hits a stationary puck B of mass 0.15 kg. After the collision A rebounds along its original path at 0.60 m s$^{-1}$ and B moves forward, as shown below. Take A’s original direction of motion as positive.',
    [P(2, 3, r'求 B 碰撞後的速率。', r'Find the speed of B after the collision.',
       r'$(0.10)(3.0)=(0.10)(-0.60)+(0.15)v_B$ \quad 1M\\$v_B=%s$ m s$^{-1}$ \quad 1A' % sf(vB, 2),
       r'$(0.10)(3.0)=(0.10)(-0.60)+(0.15)v_B$ \quad 1M\\$v_B=%s$ m s$^{-1}$ \quad 1A' % sf(vB, 2), '1M+1A'),
     P(2, 3, r'計算 A 和 B 各自的動量改變，並比較兩者。', r'Calculate the change in momentum of A and of B, and compare them.',
       r'$\Delta p_A=(0.10)(-0.60-3.0)=%s$ kg m s$^{-1}$；$\Delta p_B=(0.15)(%s)=+%s$ kg m s$^{-1}$ \quad 1A\\兩者大小相等、方向相反 \quad 1A' % (sf(dpA, 2), sf(vB, 2), sf(-dpA, 2)),
       r'$\Delta p_A=(0.10)(-0.60-3.0)=%s$ kg m s$^{-1}$; $\Delta p_B=(0.15)(%s)=+%s$ kg m s$^{-1}$ \quad 1A\\They are equal in magnitude and opposite in direction \quad 1A' % (sf(dpA, 2), sf(vB, 2), sf(-dpA, 2)), '1A+1A')],
    **figs(panel, [('before', [dict(k='ball', x=1.6, w=1.0, n='A', v='3.0 m s$^{-1}$', d=1), dict(k='ball', x=4.6, w=1.2, n='B', d=0)]),
                   ('after', [dict(k='ball', x=1.6, w=1.0, n='A', v='0.60 m s$^{-1}$', d=-1), dict(k='ball', x=4.6, w=1.2, n='B', v='?', d=1)])])))
close(vB, 2.4)

# SQ4
m1, u, m2 = 1.8e4, 2.0, 1.2e4
v = m1 * u / (m1 + m2)
Q.append(sq(1,
    r'在水平路軌上，一卡質量為 $1.8\times10^{4}$ kg 的車卡 X 以 2.0 m s$^{-1}$ 撞向一卡質量為 $1.2\times10^{4}$ kg 的靜止車卡 Y，兩卡扣在一起。摩擦力可略去不計。',
    r'On a horizontal railway track, wagon X of mass $1.8\times10^{4}$ kg moving at 2.0 m s$^{-1}$ hits a stationary wagon Y of mass $1.2\times10^{4}$ kg, and the two couple together. Friction is negligible.',
    [P(1, 2, r'求碰撞前兩卡的總動量。', r'Find the total momentum of the two wagons before the collision.',
       r'$(1.8\times10^4)(2.0)=%s$ kg m s$^{-1}$ \quad 1A' % sci(m1 * u, 2), r'$(1.8\times10^4)(2.0)=%s$ kg m s$^{-1}$ \quad 1A' % sci(m1 * u, 2), '1A'),
     P(2, 3, r'求兩卡扣在一起後的速率。', r'Find the speed of the wagons after they couple together.',
       r'$3.6\times10^4=(3.0\times10^4)v$ \quad 1M\\$v=%s$ m s$^{-1}$ \quad 1A' % sf(v, 2), r'$3.6\times10^4=(3.0\times10^4)v$ \quad 1M\\$v=%s$ m s$^{-1}$ \quad 1A' % sf(v, 2), '1M+1A'),
     P(1, 2, r'解釋為何碰撞後的速率小於 2.0 m s$^{-1}$。', r'Explain why the speed after the collision is less than 2.0 m s$^{-1}$.',
       r'總動量不變，但由較大的總質量（兩卡）共同擁有，所以速率較小。 \quad 1A', r'The total momentum is unchanged but is now shared by a larger total mass (both wagons), so the speed is smaller. \quad 1A', '1A')]))

# SQ5 表格實驗數據
mA = 0.50
trials = [(0.50, 0.80, 0.39), (1.00, 0.90, 0.29), (1.50, 1.00, 0.24)]
pb = [mA * u for _, u, _ in trials]
pa = [(mA + mb) * v for mb, _, v in trials]
TB5 = lambda L: table(L, [(('試驗', 'trial'), ['1', '2', '3']),
                          (('B 的質量 / kg', 'mass of B / kg'), ['0.50', '1.00', '1.50']),
                          (('A 碰撞前的速率 / m s$^{-1}$', 'speed of A before / m s$^{-1}$'), ['0.80', '0.90', '1.00']),
                          (('兩車碰撞後的速率 / m s$^{-1}$', 'speed of both after / m s$^{-1}$'), ['0.39', '0.29', '0.24'])], hw=5.2, cw=1.4)
Q.append(sq(1,
    r'一名學生利用已補償摩擦的跑道研究碰撞。質量為 0.50 kg 的小車 A 撞向靜止的小車 B，兩車碰撞後黏在一起。學生改變 B 的質量，重複實驗三次，結果如下表所示。',
    r'A student studies collisions on a friction-compensated runway. Trolley A of mass 0.50 kg hits a stationary trolley B and the trolleys stick together. The student repeats the experiment three times with different masses of B. The results are shown in the table below.',
    [P(3, 4, r'計算每次試驗中碰撞前及碰撞後的總動量。', r'Calculate the total momentum before and after the collision in each trial.',
       r'碰撞前：%s、%s、%s kg m s$^{-1}$ \quad 1A\\碰撞後：$(1.00)(0.39)=%s$、$(1.50)(0.29)=%s$、$(2.00)(0.24)=%s$ kg m s$^{-1}$ \quad 1M+1A' % tuple([sf(x, 2) for x in pb] + [sf(x, 2) for x in pa]),
       r'Before: %s, %s, %s kg m s$^{-1}$ \quad 1A\\After: $(1.00)(0.39)=%s$, $(1.50)(0.29)=%s$, $(2.00)(0.24)=%s$ kg m s$^{-1}$ \quad 1M+1A' % tuple([sf(x, 2) for x in pb] + [sf(x, 2) for x in pa]), '1A+1M+1A'),
     P(1, 2, r'這些結果是否支持動量守恆？試加以說明。', r'Do the results support conservation of momentum? Explain briefly.',
       r'支持。每次試驗中碰撞前後的總動量都非常接近（相差只約 2\%–4\%）。 \quad 1A', r'Yes. In each trial the total momenta before and after are very close (differing by only about 2\%–4\%). \quad 1A', '1A'),
     P(1, 2, r'碰撞後的總動量都略小於碰撞前的。提出一個可能的原因。', r'The total momentum after the collision is always slightly smaller than before. Suggest a possible reason.',
       r'摩擦沒有完全補償（或空氣阻力），即有少量外力令兩車減速。 \quad 1A', r'Friction is not fully compensated (or air resistance), i.e. a small external force slows the trolleys. \quad 1A', '1A')],
    fig_zh=TB5('zh'), fig_en=TB5('en')))

# SQ6 溜冰者抓住雪橇
m1, u, m2 = 55.0, 2.0, 15.0
v1 = m1 * u / (m1 + m2)
v2 = (m1 * u - m2 * 1.0) / (m1 + m2)
Q.append(sq(1,
    r'一名質量為 55 kg 的溜冰者在光滑的冰面上以 2.0 m s$^{-1}$ 滑行，途中抓住一架質量為 15 kg 的靜止雪橇，然後與雪橇一起滑行。',
    r'A skater of mass 55 kg glides at 2.0 m s$^{-1}$ on smooth ice. On the way she grabs a stationary sled of mass 15 kg and then moves on together with the sled.',
    [P(2, 3, r'求溜冰者抓住雪橇後的速率。', r'Find the speed of the skater after she grabs the sled.',
       r'$(55)(2.0)=(55+15)v$ \quad 1M\\$v=%s$ m s$^{-1}$ \quad 1A' % sf(v1, 3), r'$(55)(2.0)=(55+15)v$ \quad 1M\\$v=%s$ m s$^{-1}$ \quad 1A' % sf(v1, 3), '1M+1A'),
     P(2, 3, r'若雪橇原來以 1.0 m s$^{-1}$ 迎面滑向溜冰者，她抓住雪橇後的速率會較 (a) 的答案大還是小？計算以作說明。', r'If the sled were instead sliding towards the skater at 1.0 m s$^{-1}$, would her speed after grabbing it be larger or smaller than the answer to (a)? Support your answer with a calculation.',
       r'取溜冰者的方向為正：$(55)(2.0)+(15)(-1.0)=(70)v$ \quad 1M\\$v=%s$ m s$^{-1}$，較小 \quad 1A' % sf(v2, 3), r'Take the skater’s direction as positive: $(55)(2.0)+(15)(-1.0)=(70)v$ \quad 1M\\$v=%s$ m s$^{-1}$, smaller \quad 1A' % sf(v2, 3), '1M+1A')]))

# SQ7 太空人接箱子
M, m, u = 90.0, 6.0, 1.6
v = m * u / (M + m)
Q.append(sq(1,
    r'在太空中，一名質量為 90 kg（連太空衣）的太空人相對太空船靜止。他接住一個以 1.6 m s$^{-1}$ 飄向他、質量為 6.0 kg 的箱子。',
    r'In space, an astronaut of mass 90 kg (including the spacesuit) is at rest relative to a spaceship. He catches a box of mass 6.0 kg drifting towards him at 1.6 m s$^{-1}$.',
    [P(2, 3, r'求太空人接住箱子後的速率。', r'Find the speed of the astronaut after catching the box.',
       r'$(6.0)(1.6)=(90+6.0)v$ \quad 1M\\$v=%s$ m s$^{-1}$ \quad 1A' % sf(v, 2), r'$(6.0)(1.6)=(90+6.0)v$ \quad 1M\\$v=%s$ m s$^{-1}$ \quad 1A' % sf(v, 2), '1M+1A'),
     P(1, 2, r'解釋為何太空人在接住箱子後會開始運動。', r'Explain why the astronaut starts to move after catching the box.',
       r'接箱子時箱子對太空人施力（或：系統的總動量守恆，箱子原有的動量由兩者共同擁有），所以太空人獲得動量。 \quad 1A', r'While catching, the box exerts a force on the astronaut (or: the total momentum is conserved, so the box’s original momentum is now shared by both), so the astronaut gains momentum. \quad 1A', '1A'),
     P(1, 2, r'求箱子的動量改變的量值。', r'Find the magnitude of the change in momentum of the box.',
       r'$|(6.0)(%s-1.6)|=%s$ kg m s$^{-1}$ \quad 1A' % (sf(v, 2), sf(m * (u - v), 2)), r'$|(6.0)(%s-1.6)|=%s$ kg m s$^{-1}$ \quad 1A' % (sf(v, 2), sf(m * (u - v), 2)), '1A')]))
close(v, 0.10)

# SQ8 迎頭相撞反彈（圖）
mX, uX, mY, uY, vX = 0.20, 5.0, 0.30, -2.0, -1.0
pt = mX * uX + mY * uY
vY = (pt - mX * vX) / mY
Q.append(sq(1,
    r'在光滑水平面上，質量為 0.20 kg 的球 X 以 5.0 m s$^{-1}$ 向右運動，與質量為 0.30 kg、以 2.0 m s$^{-1}$ 向左運動的球 Y 迎頭相撞。碰撞後 X 以 1.0 m s$^{-1}$ 向左反彈，如下圖所示。取向右為正。',
    r'On a smooth horizontal surface, ball X of mass 0.20 kg moves to the right at 5.0 m s$^{-1}$ and collides head-on with ball Y of mass 0.30 kg moving to the left at 2.0 m s$^{-1}$. After the collision X rebounds to the left at 1.0 m s$^{-1}$, as shown below. Take rightwards as positive.',
    [P(2, 3, r'求碰撞前兩球的總動量。', r'Find the total momentum of the two balls before the collision.',
       r'$(0.20)(+5.0)+(0.30)(-2.0)$ \quad 1M\\$=+%s$ kg m s$^{-1}$（向右） \quad 1A' % sf(pt, 2), r'$(0.20)(+5.0)+(0.30)(-2.0)$ \quad 1M\\$=+%s$ kg m s$^{-1}$ (to the right) \quad 1A' % sf(pt, 2), '1M+1A'),
     P(2, 3, r'求碰撞後 Y 的速度。', r'Find the velocity of Y after the collision.',
       r'$0.40=(0.20)(-1.0)+(0.30)v_Y$ \quad 1M\\$v_Y=+%s$ m s$^{-1}$，即向右 \quad 1A' % sf(vY, 2), r'$0.40=(0.20)(-1.0)+(0.30)v_Y$ \quad 1M\\$v_Y=+%s$ m s$^{-1}$, i.e. to the right \quad 1A' % sf(vY, 2), '1M+1A')],
    **figs(panel, [('before', [dict(k='ball', x=1.6, w=1.15, n='X', m='0.20 kg', v='5.0 m s$^{-1}$', d=1), dict(k='ball', x=5.0, w=1.15, n='Y', m='0.30 kg', v='2.0 m s$^{-1}$', d=-1)]),
                   ('after', [dict(k='ball', x=1.6, w=1.15, n='X', m='0.20 kg', v='1.0 m s$^{-1}$', d=-1), dict(k='ball', x=5.0, w=1.15, n='Y', m='0.30 kg', v='?', d=0)])])))
close(vY, 2.0)

# SQ9 泥膠落在移動中的小車
M, u, m = 1.2, 0.75, 0.30
v = M * u / (M + m)
Q.append(sq(1,
    r'一架質量為 1.2 kg 的小車在光滑的水平路軌上以 0.75 m s$^{-1}$ 運動。一團質量為 0.30 kg 的泥膠由靜止從小車正上方落下，黏在小車上。',
    r'A trolley of mass 1.2 kg moves at 0.75 m s$^{-1}$ along a smooth horizontal track. A lump of plasticine of mass 0.30 kg is dropped from rest directly above the trolley and sticks to it.',
    [P(2, 3, r'求小車（連泥膠）其後的速率。', r'Find the speed of the trolley (with the plasticine) afterwards.',
       r'水平方向：$(1.2)(0.75)+0=(1.5)v$ \quad 1M\\$v=%s$ m s$^{-1}$ \quad 1A' % sf(v, 2), r'Horizontally: $(1.2)(0.75)+0=(1.5)v$ \quad 1M\\$v=%s$ m s$^{-1}$ \quad 1A' % sf(v, 2), '1M+1A'),
     P(1, 2, r'解釋為何系統在水平方向的動量守恆。', r'Explain why the momentum of the system is conserved in the horizontal direction.',
       r'路軌光滑，系統在水平方向不受外力。 \quad 1A', r'The track is smooth, so no horizontal external force acts on the system. \quad 1A', '1A'),
     P(1, 2, r'解釋為何系統在豎直方向的動量\textbf{不}守恆。', r'Explain why the momentum of the system is \textbf{not} conserved in the vertical direction.',
       r'路軌對小車施加向上的外力（法向反作用力），令泥膠的豎直速度變為零。 \quad 1A', r'The track exerts an upward external force (normal reaction) on the trolley, which stops the plasticine’s vertical motion. \quad 1A', '1A')]))
close(v, 0.60)

# =====================================================================
# SQ 中（15）
# =====================================================================
# SQ10 氣墊導軌與光閘
Lc, t1, t2, mA, mB = 0.100, 0.125, 0.200, 0.30, 0.18
u, v = Lc / t1, Lc / t2
Q.append(sq(2,
    r'一名學生利用下圖的裝置驗證動量守恆。質量為 0.30 kg 的滑塊 A 和質量為 0.18 kg 的滑塊 B 放在氣墊導軌上，B 原來靜止於兩個光閘之間。A 上的擋光片長 10.0 cm。A 被推出後通過光閘 1，然後撞向 B，兩滑塊黏在一起通過光閘 2。計時器顯示擋光片遮擋光閘 1 和光閘 2 的時間分別為 0.125 s 和 0.200 s。',
    r'A student uses the set-up below to verify conservation of momentum. Glider A of mass 0.30 kg and glider B of mass 0.18 kg are on an air track; B is initially at rest between the two light gates. The card on A is 10.0 cm long. A is pushed, passes through light gate 1, then hits B, and the two gliders stick together and pass through light gate 2. The timer shows that the card blocks light gate 1 and light gate 2 for 0.125 s and 0.200 s respectively.',
    [P(2, 3, r'實驗前，學生須檢查氣墊導軌是否水平。描述如何檢查。', r'Before the experiment, the student must check that the air track is level. Describe how to do this.',
       r'開動氣泵，把一個滑塊靜止放在導軌上。 \quad 1\\若滑塊保持靜止（不會向任何一方移動），導軌便是水平的；否則調校導軌的支腳。 \quad 1',
       r'Switch on the air blower and place a glider at rest on the track. \quad 1\\If the glider stays at rest (does not drift either way), the track is level; otherwise adjust the feet of the track. \quad 1', '1+1'),
     P(2, 3, r'求 A 碰撞前的速率 $u$ 及兩滑塊碰撞後的速率 $v$。', r'Find the speed $u$ of A before the collision and the speed $v$ of the gliders after the collision.',
       r'$u=\dfrac{0.100}{0.125}=%s$ m s$^{-1}$ \quad 1A\\$v=\dfrac{0.100}{0.200}=%s$ m s$^{-1}$ \quad 1A' % (sf(u, 3), sf(v, 3)),
       r'$u=\dfrac{0.100}{0.125}=%s$ m s$^{-1}$ \quad 1A\\$v=\dfrac{0.100}{0.200}=%s$ m s$^{-1}$ \quad 1A' % (sf(u, 3), sf(v, 3)), '1A+1A'),
     P(2, 3, r'證明實驗結果符合動量守恆。', r'Show that the results agree with conservation of momentum.',
       r'碰撞前：$(0.30)(%s)=%s$ kg m s$^{-1}$ \quad 1M\\碰撞後：$(0.48)(%s)=%s$ kg m s$^{-1}$，兩者相等 \quad 1A' % (sf(u, 3), sf(mA * u, 3), sf(v, 3), sf((mA + mB) * v, 3)),
       r'Before: $(0.30)(%s)=%s$ kg m s$^{-1}$ \quad 1M\\After: $(0.48)(%s)=%s$ kg m s$^{-1}$, which are equal \quad 1A' % (sf(u, 3), sf(mA * u, 3), sf(v, 3), sf((mA + mB) * v, 3)), '1M+1A')],
    **figs(airtrack, mA='0.30 kg', mB='0.18 kg')))
close(mA * u, (mA + mB) * v)

# SQ11 v–t 圖
mA, uA, vA, vB = 0.80, 0.90, 0.30, 0.40
mB = mA * (uA - vA) / vB
VT11 = lambda L: graph(L, 10, 10, 0.20, 0.10, [
    ([(0, 0.90), (1.0, 0.90), (1.2, 0.30), (2.0, 0.30)], 'very thick', 'A', (0.5, 0.90, 'above')),
    ([(0, 0), (1.0, 0), (1.2, 0.40), (2.0, 0.40)], 'very thick,dashed', 'B', (1.6, 0.40, 'above'))],
    '$t$ / s', '$v$ / m s$^{-1}$', c=0.5, xlab_every=2, ylab_every=1, xf='%.1f', yf='%.1f')
Q.append(sq(2,
    r'在光滑水平路軌上，質量為 0.80 kg 的小車 A 撞向靜止的小車 B。碰撞期間兩車由彈簧緩衝器分開。下圖顯示兩車的速度 $v$ 隨時間 $t$ 的變化（A：實線；B：虛線）。',
    r'On a smooth horizontal track, trolley A of mass 0.80 kg hits a stationary trolley B. The trolleys are separated by a spring buffer during the collision. The graph below shows how the velocity $v$ of each trolley varies with time $t$ (A: solid line; B: dashed line).',
    [P(2, 3, r'由線圖求 B 的質量。', r'Use the graph to find the mass of B.',
       r'$(0.80)(0.90)=(0.80)(0.30)+m_B(0.40)$ \quad 1M\\$m_B=%s$ kg \quad 1A' % sf(mB, 2), r'$(0.80)(0.90)=(0.80)(0.30)+m_B(0.40)$ \quad 1M\\$m_B=%s$ kg \quad 1A' % sf(mB, 2), '1M+1A'),
     P(2, 3, r'求 A 和 B 各自的動量改變（取 A 的運動方向為正）。', r'Find the change in momentum of A and of B (take A’s direction of motion as positive).',
       r'$\Delta p_A=(0.80)(0.30-0.90)=%s$ kg m s$^{-1}$ \quad 1A\\$\Delta p_B=(%s)(0.40-0)=+%s$ kg m s$^{-1}$ \quad 1A' % (sf(mA * (vA - uA), 2), sf(mB, 2), sf(mB * vB, 2)),
       r'$\Delta p_A=(0.80)(0.30-0.90)=%s$ kg m s$^{-1}$ \quad 1A\\$\Delta p_B=(%s)(0.40-0)=+%s$ kg m s$^{-1}$ \quad 1A' % (sf(mA * (vA - uA), 2), sf(mB, 2), sf(mB * vB, 2)), '1A+1A'),
     P(1, 2, r'證明兩車在 $t=0.5$ s 和 $t=1.6$ s 時的總動量相同。', r'Show that the total momentum of the trolleys is the same at $t=0.5$ s and at $t=1.6$ s.',
       r'$t=0.5$ s：$(0.80)(0.90)=%s$；$t=1.6$ s：$(0.80)(0.30)+(%s)(0.40)=%s$ kg m s$^{-1}$ \quad 1A' % (sf(mA * uA, 2), sf(mB, 2), sf(mA * vA + mB * vB, 2)),
       r'$t=0.5$ s: $(0.80)(0.90)=%s$; $t=1.6$ s: $(0.80)(0.30)+(%s)(0.40)=%s$ kg m s$^{-1}$ \quad 1A' % (sf(mA * uA, 2), sf(mB, 2), sf(mA * vA + mB * vB, 2)), '1A')],
    fig_zh=VT11('zh'), fig_en=VT11('en')))
close(mB, 1.2)

# SQ12 交通意外：迎頭相撞
m1, u1, m2, u2 = 1200.0, 15.0, 2000.0, -12.0
v = (m1 * u1 + m2 * u2) / (m1 + m2)
dv1, dv2 = v - u1, v - u2
Q.append(sq(2,
    r'在一條水平直路上，一輛質量為 1200 kg 的私家車 P 以 15 m s$^{-1}$ 向東行駛，與一輛質量為 2000 kg、以 12 m s$^{-1}$ 向西行駛的客貨車 Q 迎頭相撞，碰撞後兩車扣在一起，如下圖所示。',
    r'On a straight horizontal road, a car P of mass 1200 kg travelling east at 15 m s$^{-1}$ collides head-on with a van Q of mass 2000 kg travelling west at 12 m s$^{-1}$. The two vehicles lock together after the collision, as shown below.',
    [P(3, 4, r'求兩車剛碰撞後的速度。', r'Find the velocity of the vehicles just after the collision.',
       r'取向東為正 \quad 1\\$(1200)(15)+(2000)(-12)=(3200)v$ \quad 1M\\$v=%s$ m s$^{-1}$，即 %s m s$^{-1}$ 向西 \quad 1A' % (sf(v, 2), sf(-v, 2)),
       r'Take east as positive \quad 1\\$(1200)(15)+(2000)(-12)=(3200)v$ \quad 1M\\$v=%s$ m s$^{-1}$, i.e. %s m s$^{-1}$ west \quad 1A' % (sf(v, 2), sf(-v, 2)), '1+1M+1A'),
     P(2, 3, r'路面對兩車有摩擦力。解釋為何仍可用動量守恆計算兩車剛碰撞後的速度。', r'The road exerts friction on the vehicles. Explain why conservation of momentum can still be used to find their velocity just after the collision.',
       r'碰撞時間極短，兩車之間的作用力遠大於摩擦力， \quad 1\\所以摩擦力在碰撞期間的衝量可略去不計，總動量近似守恆。 \quad 1',
       r'The collision time is very short and the forces between the vehicles are much larger than friction, \quad 1\\so the impulse of friction during the collision is negligible and the total momentum is approximately conserved. \quad 1', '1+1'),
     P(2, 3, r'哪一輛車的速度改變較大？試加以解釋。', r'Which vehicle has the larger change in velocity? Explain.',
       r'P 的 $|\Delta v|=%s$ m s$^{-1}$，Q 的 $|\Delta v|=%s$ m s$^{-1}$，P 較大。 \quad 1\\兩車的動量改變大小相等，P 的質量較小，所以速度改變較大。 \quad 1' % (sf(abs(dv1), 3), sf(abs(dv2), 3)),
       r'For P, $|\Delta v|=%s$ m s$^{-1}$; for Q, $|\Delta v|=%s$ m s$^{-1}$; P’s is larger. \quad 1\\The changes in momentum are equal in size and P has the smaller mass, so its change in velocity is larger. \quad 1' % (sf(abs(dv1), 3), sf(abs(dv2), 3)), '1+1')],
    **figs(panel, [(None, [dict(x=1.6, w=1.6, n='P', m='1200 kg', v='15 m s$^{-1}$', d=1), dict(x=5.4, w=2.0, n='Q', m='2000 kg', v='12 m s$^{-1}$', d=-1)])])))
close(v, -1.875)

# SQ13 子彈射入木塊，木塊滑上光滑斜坡
mb, M, h = 0.010, 0.99, 0.20
V = math.sqrt(2 * g * h)
ub = V * (mb + M) / mb
Q.append(sq(2,
    r'一顆質量為 10 g 的子彈水平射入一塊質量為 0.99 kg、靜止於光滑水平面上的木塊，並留在木塊內。木塊（連子彈）其後滑上一個光滑的斜坡，上升的最大豎直高度為 0.20 m。（$g=9.81$ m s$^{-2}$）',
    r'A bullet of mass 10 g is fired horizontally into a wooden block of mass 0.99 kg resting on a smooth horizontal surface, and stays inside it. The block (with the bullet) then slides up a smooth slope and rises to a maximum vertical height of 0.20 m. ($g=9.81$ m s$^{-2}$)',
    [P(2, 3, r'求木塊（連子彈）剛被射中後的速率。', r'Find the speed of the block (with the bullet) just after being hit.',
       r'$\dfrac{1}{2}mV^2=mgh$，$V=\sqrt{2(9.81)(0.20)}$ \quad 1M\\$V=%s$ m s$^{-1}$ \quad 1A' % sf(V, 3), r'$\dfrac{1}{2}mV^2=mgh$, $V=\sqrt{2(9.81)(0.20)}$ \quad 1M\\$V=%s$ m s$^{-1}$ \quad 1A' % sf(V, 3), '1M+1A'),
     P(2, 3, r'求子彈射入木塊前的速率。', r'Find the speed of the bullet before it hit the block.',
       r'$(0.010)u=(1.00)(%s)$ \quad 1M\\$u=%s$ m s$^{-1}$ \quad 1A' % (sf(V, 3), sf(ub, 3)), r'$(0.010)u=(1.00)(%s)$ \quad 1M\\$u=%s$ m s$^{-1}$ \quad 1A' % (sf(V, 3), sf(ub, 3)), '1M+1A'),
     P(1, 2, r'一名學生想用「子彈的動能 = 木塊連子彈增加的勢能」直接求子彈的速率。解釋為何這方法不正確。', r'A student wants to find the bullet’s speed directly from “KE of the bullet = gain in PE of the block and bullet”. Explain why this method is wrong.',
       r'子彈射入木塊時，大部分動能轉為內能（熱）和聲音，動能不守恆（只有動量守恆）。 \quad 1A', r'When the bullet enters the block, most of the KE is converted into internal energy (heat) and sound; KE is not conserved (only momentum is). \quad 1A', '1A')]))

# SQ14 三車連續黏合（圖）
mA, u, mB, mC = 0.60, 1.5, 0.40, 0.50
v1 = mA * u / (mA + mB)
v2 = mA * u / (mA + mB + mC)
Q.append(sq(2,
    r'三架小車 A（0.60 kg）、B（0.40 kg）和 C（0.50 kg）放在一條光滑的水平路軌上，B 和 C 原來靜止。A 以 1.5 m s$^{-1}$ 撞向 B，兩車黏在一起；然後 A 和 B 一起撞向 C，三車黏在一起，如下圖所示。',
    r'Three trolleys A (0.60 kg), B (0.40 kg) and C (0.50 kg) are on a smooth horizontal track; B and C are initially at rest. A moves at 1.5 m s$^{-1}$ and hits B, and the two stick together; then A and B together hit C and all three stick together, as shown below.',
    [P(2, 3, r'求 A 和 B 黏在一起後的速率。', r'Find the speed of A and B after they stick together.',
       r'$(0.60)(1.5)=(1.00)v_1$ \quad 1M\\$v_1=%s$ m s$^{-1}$ \quad 1A' % sf(v1, 2), r'$(0.60)(1.5)=(1.00)v_1$ \quad 1M\\$v_1=%s$ m s$^{-1}$ \quad 1A' % sf(v1, 2), '1M+1A'),
     P(2, 3, r'求三車最後的速率。', r'Find the final speed of the three trolleys.',
       r'$(1.00)(%s)=(1.50)v_2$ \quad 1M\\$v_2=%s$ m s$^{-1}$ \quad 1A' % (sf(v1, 2), sf(v2, 2)), r'$(1.00)(%s)=(1.50)v_2$ \quad 1M\\$v_2=%s$ m s$^{-1}$ \quad 1A' % (sf(v1, 2), sf(v2, 2)), '1M+1A'),
     P(1, 2, r'比較三個階段（開始時、第一次碰撞後、第二次碰撞後）系統的總動量。', r'Compare the total momentum of the system at the three stages (at the start, after the first collision and after the second collision).',
       r'三個階段的總動量都是 %s kg m s$^{-1}$，保持不變。 \quad 1A' % sf(mA * u, 2), r'The total momentum is %s kg m s$^{-1}$ at all three stages; it is unchanged. \quad 1A' % sf(mA * u, 2), '1A')],
    **figs(panel, [(None, [dict(x=1.0, w=1.3, n='A', m='0.60 kg', v='1.5 m s$^{-1}$', d=1), dict(x=3.6, w=1.3, n='B', m='0.40 kg', d=0), dict(x=6.0, w=1.3, n='C', m='0.50 kg', d=0)])], x1=-0.5, x2=7.2)))
close(v2, 0.6)

# SQ15 滑板者接球（反向與同向）
M, u, m, ub = 45.0, 1.0, 0.60, 9.0
va = (M * u - m * ub) / (M + m)
vb = (M * u + m * ub) / (M + m)
Q.append(sq(2,
    r'一名男孩站在滑板上，男孩和滑板的總質量為 45 kg，在光滑地面上以 1.0 m s$^{-1}$ 向前滑行。他接住一個質量為 0.60 kg、以 9.0 m s$^{-1}$ 水平運動的球。取男孩原來的運動方向為正。',
    r'A boy stands on a skateboard; the total mass of the boy and the skateboard is 45 kg. They glide forward on smooth ground at 1.0 m s$^{-1}$. He catches a ball of mass 0.60 kg moving horizontally at 9.0 m s$^{-1}$. Take the boy’s original direction of motion as positive.',
    [P(2, 3, r'若球迎面飛來（與男孩的運動方向相反），求男孩接球後的速度。', r'If the ball comes towards him from the front (opposite to his direction of motion), find his velocity after the catch.',
       r'$(45)(1.0)+(0.60)(-9.0)=(45.6)v$ \quad 1M\\$v=+%s$ m s$^{-1}$ \quad 1A' % sf(va, 2), r'$(45)(1.0)+(0.60)(-9.0)=(45.6)v$ \quad 1M\\$v=+%s$ m s$^{-1}$ \quad 1A' % sf(va, 2), '1M+1A'),
     P(2, 3, r'若球從後面飛來（與男孩的運動方向相同），求男孩接球後的速度。', r'If the ball comes from behind (in the same direction as his motion), find his velocity after the catch.',
       r'$(45)(1.0)+(0.60)(9.0)=(45.6)v$ \quad 1M\\$v=+%s$ m s$^{-1}$ \quad 1A' % sf(vb, 2), r'$(45)(1.0)+(0.60)(9.0)=(45.6)v$ \quad 1M\\$v=+%s$ m s$^{-1}$ \quad 1A' % sf(vb, 2), '1M+1A'),
     P(2, 3, r'在哪一個情況下男孩的速率改變較大？以球的動量改變解釋你的答案。', r'In which case does the boy’s speed change more? Explain your answer in terms of the change in momentum of the ball.',
       r'迎面飛來的情況（改變 %s 對 %s m s$^{-1}$）。 \quad 1\\迎面時球要反向，動量改變較大（$0.60\times(9.0+%s)$ 對 $0.60\times(9.0-%s)$），男孩的動量改變與球的大小相等，所以較大。 \quad 1' % (sf(u - va, 2), sf(vb - u, 2), sf(va, 2), sf(vb, 2)),
       r'The case where the ball comes from the front (change of %s vs %s m s$^{-1}$). \quad 1\\The ball must reverse, so its change in momentum is larger ($0.60\times(9.0+%s)$ vs $0.60\times(9.0-%s)$); the boy’s change in momentum is equal in size to the ball’s, so it is larger. \quad 1' % (sf(u - va, 2), sf(vb - u, 2), sf(va, 2), sf(vb, 2)), '1+1')]))

# SQ16 表格：動量
mP, mQ, uP, uQ, vP = 0.40, 0.80, 2.5, -0.50, -1.1
pt = mP * uP + mQ * uQ
vQ = (pt - mP * vP) / mQ
dpP, dpQ = mP * (vP - uP), mQ * (vQ - uQ)
TB16 = lambda L: table(L, [(('', ''), ['P', 'Q']),
                           (('質量 / kg', 'mass / kg'), ['0.40', '0.80']),
                           (('碰撞前速度 / m s$^{-1}$', 'velocity before / m s$^{-1}$'), ['$+2.5$', '$-0.50$']),
                           (('碰撞後速度 / m s$^{-1}$', 'velocity after / m s$^{-1}$'), ['$-1.1$', '?'])], hw=4.4)
Q.append(sq(2,
    r'兩個球 P 和 Q 在光滑水平面上沿同一直線正碰。下表列出兩球的質量及速度，其中取向右為正。',
    r'Two balls P and Q make a head-on collision along a straight line on a smooth horizontal surface. The table below gives their masses and velocities, with rightwards taken as positive.',
    [P(1, 2, r'求碰撞前兩球的總動量。', r'Find the total momentum of the balls before the collision.',
       r'$(0.40)(2.5)+(0.80)(-0.50)=+%s$ kg m s$^{-1}$ \quad 1A' % sf(pt, 2), r'$(0.40)(2.5)+(0.80)(-0.50)=+%s$ kg m s$^{-1}$ \quad 1A' % sf(pt, 2), '1A'),
     P(2, 3, r'求碰撞後 Q 的速度。', r'Find the velocity of Q after the collision.',
       r'$0.60=(0.40)(-1.1)+(0.80)v_Q$ \quad 1M\\$v_Q=+%s$ m s$^{-1}$（向右） \quad 1A' % sf(vQ, 2), r'$0.60=(0.40)(-1.1)+(0.80)v_Q$ \quad 1M\\$v_Q=+%s$ m s$^{-1}$ (to the right) \quad 1A' % sf(vQ, 2), '1M+1A'),
     P(2, 3, r'求 P 和 Q 各自的動量改變，並就結果作出評論。', r'Find the change in momentum of P and of Q, and comment on the results.',
       r'$\Delta p_P=(0.40)(-1.1-2.5)=%s$ kg m s$^{-1}$；$\Delta p_Q=(0.80)(%s+0.50)=+%s$ kg m s$^{-1}$ \quad 1A\\大小相等、方向相反，總動量不變 \quad 1A' % (sf(dpP, 3), sf(vQ, 2), sf(dpQ, 3)),
       r'$\Delta p_P=(0.40)(-1.1-2.5)=%s$ kg m s$^{-1}$; $\Delta p_Q=(0.80)(%s+0.50)=+%s$ kg m s$^{-1}$ \quad 1A\\Equal in size and opposite in direction, so the total momentum is unchanged \quad 1A' % (sf(dpP, 3), sf(vQ, 2), sf(dpQ, 3)), '1A+1A')],
    fig_zh=TB16('zh'), fig_en=TB16('en')))
close(vQ, 1.3)

# SQ17 沙子倒入貨卡
M, u, m = 2000.0, 3.0, 500.0
v = M * u / (M + m)
Q.append(sq(2,
    r'一卡質量為 2000 kg 的開頂貨卡在水平路軌上以 3.0 m s$^{-1}$ 運動。貨卡經過一個沙斗時，500 kg 的沙子由靜止豎直落入貨卡內。摩擦力可略去不計。',
    r'An open wagon of mass 2000 kg moves at 3.0 m s$^{-1}$ along a horizontal track. As it passes under a hopper, 500 kg of sand falls vertically from rest into the wagon. Friction is negligible.',
    [P(2, 3, r'求貨卡（連沙子）其後的速率。', r'Find the speed of the wagon (with the sand) afterwards.',
       r'$(2000)(3.0)=(2500)v$ \quad 1M\\$v=%s$ m s$^{-1}$ \quad 1A' % sf(v, 2), r'$(2000)(3.0)=(2500)v$ \quad 1M\\$v=%s$ m s$^{-1}$ \quad 1A' % sf(v, 2), '1M+1A'),
     P(2, 3, r'一名學生說：「沙子落下時沒有水平動量，所以不會影響貨卡的速率。」評論這說法。', r'A student says, “The sand has no horizontal momentum as it falls, so it does not affect the speed of the wagon.” Comment on this statement.',
       r'說法錯誤。貨卡須對沙子施加向前的力，令沙子獲得水平速度； \quad 1\\沙子對貨卡施加大小相等的向後力，貨卡減速（總水平動量不變，由較大質量共同擁有）。 \quad 1',
       r'The statement is wrong. The wagon must push the sand forwards to give it a horizontal velocity; \quad 1\\the sand pushes back on the wagon with an equal force, so the wagon slows down (the total horizontal momentum is unchanged and is shared by a larger mass). \quad 1', '1+1'),
     P(1, 2, r'求沙子獲得的水平動量。', r'Find the horizontal momentum gained by the sand.',
       r'$(500)(%s)=%s$ kg m s$^{-1}$ \quad 1A' % (sf(v, 2), sf(m * v, 2)), r'$(500)(%s)=%s$ kg m s$^{-1}$ \quad 1A' % (sf(v, 2), sf(m * v, 2)), '1A')]))
close(v, 2.4)

# SQ18 位移–時間圖
mA = 0.40
pts = [(0, 0), (0.4, 0.60), (1.0, 0.90)]
u, v = 0.60 / 0.4, 0.30 / 0.6
mB = mA * u / v - mA
ST18 = lambda L: graph(L, 10, 9, 0.10, 0.10, [(pts, 'very thick', None, None)],
                       '$t$ / s', '$x$ / m', c=0.55, xlab_every=2, ylab_every=1, xf='%.1f', yf='%.1f',
                       notes=lambda sx, sy: r'\draw[dashed] (%.3f,0) -- (%.3f,%.3f);' % (0.4 * sx, 0.4 * sx, 0.6 * sy) +
                       r'\node[above left,font=\footnotesize,fill=white,inner sep=1pt] at (%.3f,%.3f) {%s};' % (0.4 * sx, 0.6 * sy, {'zh': '碰撞', 'en': 'collision'}[L]))
Q.append(sq(2,
    r'在水平的氣墊導軌上，質量為 0.40 kg 的滑塊 A 撞向靜止的滑塊 B，碰撞後兩者黏在一起。下圖顯示 A 的位置 $x$ 隨時間 $t$ 的變化，碰撞在 $t=0.4$ s 發生。',
    r'On a horizontal air track, glider A of mass 0.40 kg hits a stationary glider B and they stick together. The graph below shows how the position $x$ of A varies with time $t$. The collision happens at $t=0.4$ s.',
    [P(2, 3, r'由線圖求 A 碰撞前的速率及兩滑塊碰撞後的速率。', r'Use the graph to find the speed of A before the collision and the speed of the gliders after the collision.',
       r'碰撞前：斜率 $=\dfrac{0.60}{0.4}=%s$ m s$^{-1}$ \quad 1A\\碰撞後：斜率 $=\dfrac{0.90-0.60}{1.0-0.4}=%s$ m s$^{-1}$ \quad 1A' % (sf(u, 2), sf(v, 2)),
       r'Before: slope $=\dfrac{0.60}{0.4}=%s$ m s$^{-1}$ \quad 1A\\After: slope $=\dfrac{0.90-0.60}{1.0-0.4}=%s$ m s$^{-1}$ \quad 1A' % (sf(u, 2), sf(v, 2)), '1A+1A'),
     P(2, 3, r'求 B 的質量。', r'Find the mass of B.',
       r'$(0.40)(1.5)=(0.40+m_B)(0.50)$ \quad 1M\\$m_B=%s$ kg \quad 1A' % sf(mB, 2), r'$(0.40)(1.5)=(0.40+m_B)(0.50)$ \quad 1M\\$m_B=%s$ kg \quad 1A' % sf(mB, 2), '1M+1A')],
    fig_zh=ST18('zh'), fig_en=ST18('en')))
close(mB, 0.8)

# SQ19 求 Q 碰撞前的速度（圖）
mP, uP, mQ, vP, vQ = 0.020, 0.70, 0.050, -0.30, 0.20
uQ = (mP * vP + mQ * vQ - mP * uP) / mQ
Q.append(sq(2,
    r'兩粒玻璃珠 P（20 g）和 Q（50 g）在一條光滑的水平直槽內沿同一直線正碰。碰撞前 P 以 0.70 m s$^{-1}$ 向右運動；碰撞後 P 以 0.30 m s$^{-1}$ 向左運動，Q 以 0.20 m s$^{-1}$ 向右運動，如下圖所示。',
    r'Two marbles P (20 g) and Q (50 g) make a head-on collision along a straight line in a smooth horizontal groove. Before the collision P moves to the right at 0.70 m s$^{-1}$; after the collision P moves to the left at 0.30 m s$^{-1}$ and Q moves to the right at 0.20 m s$^{-1}$, as shown below.',
    [P(3, 4, r'求碰撞前 Q 的速度（包括方向）。', r'Find the velocity of Q before the collision (including its direction).',
       r'取向右為正：$(0.020)(0.70)+(0.050)u_Q=(0.020)(-0.30)+(0.050)(0.20)$ \quad 1M\\$0.014+0.050u_Q=0.004$ \quad 1M\\$u_Q=%s$ m s$^{-1}$，即 %s m s$^{-1}$ 向左 \quad 1A' % (sf(uQ, 2), sf(-uQ, 2)),
       r'Take rightwards as positive: $(0.020)(0.70)+(0.050)u_Q=(0.020)(-0.30)+(0.050)(0.20)$ \quad 1M\\$0.014+0.050u_Q=0.004$ \quad 1M\\$u_Q=%s$ m s$^{-1}$, i.e. %s m s$^{-1}$ to the left \quad 1A' % (sf(uQ, 2), sf(-uQ, 2)), '1M+1M+1A'),
     P(1, 2, r'一名同學以為 Q 碰撞前靜止。解釋為何這不可能。', r'A classmate thinks Q was at rest before the collision. Explain why this is impossible.',
       r'若 Q 靜止，碰撞前總動量向右且為 $0.014$ kg m s$^{-1}$；但碰撞後總動量只有 $0.004$ kg m s$^{-1}$，與動量守恆不符。 \quad 1A',
       r'If Q were at rest, the total momentum before would be $0.014$ kg m s$^{-1}$ to the right, but the total momentum after is only $0.004$ kg m s$^{-1}$, which violates conservation of momentum. \quad 1A', '1A')],
    **figs(panel, [('before', [dict(k='ball', x=1.6, w=0.8, n='P', v='0.70 m s$^{-1}$', d=1), dict(k='ball', x=4.6, w=1.1, n='Q', v='?', d=0)]),
                   ('after', [dict(k='ball', x=1.6, w=0.8, n='P', v='0.30 m s$^{-1}$', d=-1), dict(k='ball', x=4.6, w=1.1, n='Q', v='0.20 m s$^{-1}$', d=1)])])))
close(uQ, -0.20)

# SQ20 設計實驗
Q.append(sq(2,
    r'一名學生想用兩架小車、一條跑道和一個運動感應器（連數據記錄器），驗證兩架小車碰撞後黏在一起時動量守恆。小車 A 前端裝有一枝針，小車 B 後端裝有一塊軟木塞。',
    r'A student wants to use two trolleys, a runway and a motion sensor (with a data-logger) to verify conservation of momentum when two trolleys stick together after a collision. Trolley A has a pin at its front and trolley B has a cork at its back.',
    [P(4, 6, r'描述實驗步驟，並說明如何處理數據。', r'Describe the procedure and explain how the data are analysed.',
       r'把跑道一端墊高以補償摩擦；用電子秤量度兩車的質量 $m_A$、$m_B$。 \quad 1\\把 B 靜止放在跑道中間，把 A 推向 B，針刺入軟木塞令兩車黏在一起；用運動感應器量度 A 碰撞前的速度 $u$ 及兩車碰撞後的速度 $v$。 \quad 1\\計算 $m_Au$ 和 $(m_A+m_B)v$ 並加以比較。 \quad 1\\在 B 上加砝碼改變質量，重複實驗。 \quad 1',
       r'Raise one end of the runway to compensate for friction; measure the masses $m_A$ and $m_B$ with an electronic balance. \quad 1\\Place B at rest in the middle of the runway and push A towards it; the pin sticks into the cork so the trolleys stick together. Use the motion sensor to measure A’s velocity $u$ before and the common velocity $v$ after the collision. \quad 1\\Calculate $m_Au$ and $(m_A+m_B)v$ and compare them. \quad 1\\Add masses to B and repeat the experiment. \quad 1', '1+1+1+1'),
     P(1, 2, r'為何要補償摩擦？', r'Why must friction be compensated?',
       r'令作用於小車的淨外力為零，動量守恆的條件才成立。 \quad 1A', r'So that the net external force on the trolleys is zero; only then does the condition for conservation of momentum hold. \quad 1A', '1A'),
     P(1, 2, r'如何確定摩擦已經補償？', r'How can you tell that friction has been compensated?',
       r'輕推一架小車，它沿跑道以勻速運動（運動感應器顯示速度不變）。 \quad 1A', r'When a trolley is given a gentle push, it moves down the runway at constant velocity (the motion sensor shows a constant velocity). \quad 1A', '1A')]))

# SQ21 太空船對接
m, u, M = 7.5e3, 0.30, 4.2e5
v = m * u / (m + M)
dpS = M * v
Q.append(sq(2,
    r'一艘質量為 $7.5\times10^{3}$ kg 的補給船以 0.30 m s$^{-1}$（相對太空站）駛向一個質量為 $4.2\times10^{5}$ kg 的太空站，然後與太空站對接並連在一起。把太空站原來當作靜止。',
    r'A supply ship of mass $7.5\times10^{3}$ kg approaches a space station of mass $4.2\times10^{5}$ kg at 0.30 m s$^{-1}$ (relative to the station), then docks and locks onto it. Treat the station as initially at rest.',
    [P(2, 3, r'求對接後兩者的速率。', r'Find the speed of the two after docking.',
       r'$(7.5\times10^3)(0.30)=(7.5\times10^3+4.2\times10^5)v$ \quad 1M\\$v=%s$ m s$^{-1}$ \quad 1A' % sci(v, 3), r'$(7.5\times10^3)(0.30)=(7.5\times10^3+4.2\times10^5)v$ \quad 1M\\$v=%s$ m s$^{-1}$ \quad 1A' % sci(v, 3), '1M+1A'),
     P(1, 2, r'求太空站的動量改變的量值。', r'Find the magnitude of the change in momentum of the space station.',
       r'$(4.2\times10^5)(%s)=%s$ kg m s$^{-1}$ \quad 1A' % (sci(v, 3), sci(dpS, 3)), r'$(4.2\times10^5)(%s)=%s$ kg m s$^{-1}$ \quad 1A' % (sci(v, 3), sci(dpS, 3)), '1A'),
     P(1, 2, r'補給船與太空站的動量改變大小相等，但補給船的速度改變遠大於太空站的。解釋原因。', r'The changes in momentum of the ship and the station are equal in size, yet the ship’s change in velocity is much larger than the station’s. Explain why.',
       r'$\Delta v=\dfrac{\Delta p}{m}$；動量改變相同，太空站的質量遠大於補給船，所以其速度改變很小。 \quad 1A', r'$\Delta v=\dfrac{\Delta p}{m}$; with the same change in momentum, the station’s mass is far larger than the ship’s, so its change in velocity is very small. \quad 1A', '1A')]))

# SQ22 彈簧緩衝器：改變條件後預測
m, u, M = 0.50, 0.60, 1.5
vb2 = (m * u + m * 0.30) / M
vb3 = (m * u + M * (-0.20) + m * 0.60) / M
Q.append(sq(2,
    r'在光滑的水平路軌上，小車 A（質量 0.50 kg，前端裝有彈簧緩衝器）以 0.60 m s$^{-1}$ 向右運動，撞向另一架靜止的小車。取向右為正。',
    r'On a smooth horizontal track, trolley A (mass 0.50 kg, with a spring buffer at its front) moves to the right at 0.60 m s$^{-1}$ and hits another trolley which is at rest. Take rightwards as positive.',
    [P(1, 2, r'若另一架小車與 A 完全相同，碰撞後 A 停下。寫出另一架小車碰撞後的速度。', r'If the other trolley is identical to A, A stops after the collision. Write down the velocity of the other trolley after the collision.',
       r'$+0.60$ m s$^{-1}$（$0.50\times0.60=0.50v$） \quad 1A', r'$+0.60$ m s$^{-1}$ ($0.50\times0.60=0.50v$) \quad 1A', '1A'),
     P(2, 3, r'把另一架小車換成質量為 1.5 kg 的靜止小車 B，碰撞後 A 以 0.30 m s$^{-1}$ 向左反彈。求 B 碰撞後的速度。', r'The other trolley is replaced by a stationary trolley B of mass 1.5 kg. After the collision A rebounds to the left at 0.30 m s$^{-1}$. Find the velocity of B after the collision.',
       r'$(0.50)(0.60)=(0.50)(-0.30)+(1.5)v_B$ \quad 1M\\$v_B=+%s$ m s$^{-1}$ \quad 1A' % sf(vb2, 2), r'$(0.50)(0.60)=(0.50)(-0.30)+(1.5)v_B$ \quad 1M\\$v_B=+%s$ m s$^{-1}$ \quad 1A' % sf(vb2, 2), '1M+1A'),
     P(2, 3, r'若 B 原來以 0.20 m s$^{-1}$ 向左駛向 A，碰撞後 A 以 0.60 m s$^{-1}$ 向左反彈，預測 B 碰撞後的速度。', r'If B were initially moving to the left towards A at 0.20 m s$^{-1}$ and A rebounded to the left at 0.60 m s$^{-1}$, predict the velocity of B after the collision.',
       r'$(0.50)(0.60)+(1.5)(-0.20)=(0.50)(-0.60)+(1.5)v_B$ \quad 1M\\$v_B=+%s$ m s$^{-1}$（向右） \quad 1A' % sf(vb3, 2), r'$(0.50)(0.60)+(1.5)(-0.20)=(0.50)(-0.60)+(1.5)v_B$ \quad 1M\\$v_B=+%s$ m s$^{-1}$ (to the right) \quad 1A' % sf(vb3, 2), '1M+1A')]))
close(vb2, 0.30)
close(vb3, 0.20)

# SQ23 兩艘小艇相撞（圖）
mP, uP, mQ, uQ, vP = 300.0, 1.2, 200.0, -0.60, 0.40
vQ = (mP * uP + mQ * uQ - mP * vP) / mQ
dpP, dpQ = mP * (vP - uP), mQ * (vQ - uQ)
Q.append(sq(2,
    r'在平靜的湖面上，小艇 P（連乘客總質量 300 kg）以 1.2 m s$^{-1}$ 向右運動，與以 0.60 m s$^{-1}$ 向左運動的小艇 Q（連乘客總質量 200 kg）迎頭相撞。碰撞後 P 以 0.40 m s$^{-1}$ 繼續向右運動，如下圖所示。水的阻力在碰撞期間可略去不計。取向右為正。',
    r'On a calm lake, boat P (total mass with passengers 300 kg) moves to the right at 1.2 m s$^{-1}$ and collides head-on with boat Q (total mass with passengers 200 kg) moving to the left at 0.60 m s$^{-1}$. After the collision P continues to the right at 0.40 m s$^{-1}$, as shown below. Water resistance during the collision is negligible. Take rightwards as positive.',
    [P(3, 4, r'求碰撞後 Q 的速度。', r'Find the velocity of Q after the collision.',
       r'$(300)(1.2)+(200)(-0.60)=(300)(0.40)+(200)v_Q$ \quad 1M\\$240=120+200v_Q$ \quad 1M\\$v_Q=+%s$ m s$^{-1}$，即向右 \quad 1A' % sf(vQ, 2),
       r'$(300)(1.2)+(200)(-0.60)=(300)(0.40)+(200)v_Q$ \quad 1M\\$240=120+200v_Q$ \quad 1M\\$v_Q=+%s$ m s$^{-1}$, i.e. to the right \quad 1A' % sf(vQ, 2), '1M+1M+1A'),
     P(2, 3, r'求 P 和 Q 各自的動量改變。', r'Find the change in momentum of P and of Q.',
       r'$\Delta p_P=(300)(0.40-1.2)=%s$ kg m s$^{-1}$ \quad 1A\\$\Delta p_Q=(200)[%s-(-0.60)]=+%s$ kg m s$^{-1}$ \quad 1A' % (sf(dpP, 3), sf(vQ, 2), sf(dpQ, 3)),
       r'$\Delta p_P=(300)(0.40-1.2)=%s$ kg m s$^{-1}$ \quad 1A\\$\Delta p_Q=(200)[%s-(-0.60)]=+%s$ kg m s$^{-1}$ \quad 1A' % (sf(dpP, 3), sf(vQ, 2), sf(dpQ, 3)), '1A+1A'),
     P(2, 3, r'利用牛頓第三定律解釋為何兩者的動量改變大小相等、方向相反。', r'Use Newton’s third law to explain why the two changes in momentum are equal in size and opposite in direction.',
       r'碰撞期間 P 對 Q 的力與 Q 對 P 的力大小相等、方向相反（牛頓第三定律）， \quad 1\\兩力作用的時間相同，所以衝量（即動量改變）大小相等、方向相反。 \quad 1',
       r'During the collision the force of P on Q and the force of Q on P are equal in size and opposite in direction (Newton’s third law), \quad 1\\and they act for the same time, so the impulses (changes in momentum) are equal in size and opposite in direction. \quad 1', '1+1')],
    **figs(panel, [('before', [dict(k='block', x=1.5, w=1.8, h=1.0, n='P', m='300 kg', v='1.2 m s$^{-1}$', d=1), dict(k='block', x=5.3, w=1.5, h=1.0, n='Q', m='200 kg', v='0.60 m s$^{-1}$', d=-1)]),
                   ('after', [dict(k='block', x=1.5, w=1.8, h=1.0, n='P', m='300 kg', v='0.40 m s$^{-1}$', d=1), dict(k='block', x=5.3, w=1.5, h=1.0, n='Q', m='200 kg', v='?', d=0)])])))
close(vQ, 0.60)

# SQ24 繪畫 v–t 圖
mA, u, mB = 0.20, 0.50, 0.30
v = mA * u / (mA + mB)
v2 = mA * u / (mA + 0.80)
AX24 = lambda L: graph(L, 10, 6, 0.20, 0.10, [], '$t$ / s', '$v$ / m s$^{-1}$', c=0.55, xlab_every=2, ylab_every=1, xf='%.1f', yf='%.1f')
Q.append(sq(2,
    r'在水平的氣墊導軌上，質量為 0.20 kg 的滑塊 A 以 0.50 m s$^{-1}$ 撞向質量為 0.30 kg 的靜止滑塊 B，兩滑塊在 $t=1.0$ s 時碰撞並黏在一起。碰撞時間極短。',
    r'On a horizontal air track, glider A of mass 0.20 kg moving at 0.50 m s$^{-1}$ hits a stationary glider B of mass 0.30 kg. The gliders collide at $t=1.0$ s and stick together. The collision time is very short.',
    [P(2, 3, r'求兩滑塊碰撞後的速率。', r'Find the speed of the gliders after the collision.',
       r'$(0.20)(0.50)=(0.50)v$ \quad 1M\\$v=%s$ m s$^{-1}$ \quad 1A' % sf(v, 2), r'$(0.20)(0.50)=(0.50)v$ \quad 1M\\$v=%s$ m s$^{-1}$ \quad 1A' % sf(v, 2), '1M+1A'),
     P(2, 2, r'在下圖的坐標上，繪畫 A 和 B 由 $t=0$ 至 $t=2.0$ s 的速度–時間線圖，並標示 A 和 B。', r'On the axes below, sketch the velocity–time graphs of A and of B from $t=0$ to $t=2.0$ s. Label A and B.',
       r'A：0 至 1.0 s 為 0.50 m s$^{-1}$ 的水平線，1.0 s 後為 %s m s$^{-1}$ 的水平線 \quad 1\\B：0 至 1.0 s 為零，1.0 s 後與 A 重疊於 %s m s$^{-1}$ \quad 1' % (sf(v, 2), sf(v, 2)),
       r'A: horizontal line at 0.50 m s$^{-1}$ from 0 to 1.0 s, then a horizontal line at %s m s$^{-1}$ \quad 1\\B: zero from 0 to 1.0 s, then overlapping with A at %s m s$^{-1}$ \quad 1' % (sf(v, 2), sf(v, 2)), '1+1',
       fig_zh=AX24('zh'), fig_en=AX24('en')),
     P(1, 2, r'若 B 換成質量為 0.80 kg 的滑塊，碰撞後的線圖會怎樣改變？', r'If B were replaced by a glider of mass 0.80 kg, how would the graph after the collision change?',
       r'碰撞後的共同速度較低，為 %s m s$^{-1}$（水平線較低）。 \quad 1A' % sf(v2, 2), r'The common velocity after the collision would be lower, %s m s$^{-1}$ (a lower horizontal line). \quad 1A' % sf(v2, 2), '1A')]))
close(v, 0.20)

# =====================================================================
# SQ 難（6）
# =====================================================================
# SQ25 碰撞後進入粗糙區域
mA, u, mB, a = 2.0, 4.0, 3.0, 1.5
v = mA * u / (mA + mB)
s1 = v ** 2 / (2 * a)
v2 = mA * u / (mA + 1.0)
s2 = v2 ** 2 / (2 * a)
Q.append(sq(3,
    r'方塊 A（質量 2.0 kg）在光滑的水平面上以 4.0 m s$^{-1}$ 滑行，撞向靜止於粗糙區域邊緣的方塊 B（質量 3.0 kg），兩方塊黏在一起，然後進入粗糙區域，以 1.5 m s$^{-2}$ 的勻減速滑行至停下。碰撞時間極短。',
    r'Block A (mass 2.0 kg) slides at 4.0 m s$^{-1}$ on a smooth horizontal surface and hits block B (mass 3.0 kg), which is at rest at the edge of a rough region. The blocks stick together and then move into the rough region, sliding to rest with a uniform deceleration of 1.5 m s$^{-2}$. The collision time is very short.',
    [P(2, 3, r'求兩方塊剛碰撞後的速率。', r'Find the speed of the blocks just after the collision.',
       r'$(2.0)(4.0)=(5.0)v$ \quad 1M\\$v=%s$ m s$^{-1}$ \quad 1A' % sf(v, 2), r'$(2.0)(4.0)=(5.0)v$ \quad 1M\\$v=%s$ m s$^{-1}$ \quad 1A' % sf(v, 2), '1M+1A'),
     P(2, 3, r'求兩方塊在粗糙區域滑行的距離。', r'Find the distance the blocks slide in the rough region.',
       r'$0=v^2-2as$，$s=\dfrac{%s^2}{2(1.5)}$ \quad 1M\\$s=%s$ m \quad 1A' % (sf(v, 2), sf(s1, 2)), r'$0=v^2-2as$, $s=\dfrac{%s^2}{2(1.5)}$ \quad 1M\\$s=%s$ m \quad 1A' % (sf(v, 2), sf(s1, 2)), '1M+1A'),
     P(2, 3, r'若把 B 換成質量為 1.0 kg 的方塊，而減速度不變，兩方塊滑行的距離是多少？', r'If B were replaced by a block of mass 1.0 kg and the deceleration were unchanged, how far would the blocks slide?',
       r'$(2.0)(4.0)=(3.0)v^{\prime}$，$v^{\prime}=%s$ m s$^{-1}$ \quad 1M\\$s^{\prime}=\dfrac{v^{\prime2}}{2(1.5)}=%s$ m（較遠） \quad 1A' % (sf(v2, 3), sf(s2, 3)),
       r'$(2.0)(4.0)=(3.0)v^{\prime}$, $v^{\prime}=%s$ m s$^{-1}$ \quad 1M\\$s^{\prime}=\dfrac{v^{\prime2}}{2(1.5)}=%s$ m (farther) \quad 1A' % (sf(v2, 3), sf(s2, 3)), '1M+1A'),
     P(1, 2, r'兩方塊在粗糙區域滑行時，它們的總動量是否守恆？試加以解釋。', r'Is the total momentum of the blocks conserved while they slide in the rough region? Explain.',
       r'不守恆。摩擦力是作用於兩方塊的外力，令總動量減少。 \quad 1A', r'No. Friction is an external force on the blocks, so their total momentum decreases. \quad 1A', '1A')]))
close(s1, 2.56 / 3)

# SQ26 溜冰者相擁後再抓住雪橇
mA, uA, mB, uB, mS = 50.0, 4.0, 40.0, -1.0, 30.0
v1 = (mA * uA + mB * uB) / (mA + mB)
v2 = (mA * uA + mB * uB) / (mA + mB + mS)
Q.append(sq(3,
    r'在光滑的冰面上，溜冰者 A（50 kg）以 4.0 m s$^{-1}$ 向右滑行，溜冰者 B（40 kg）以 1.0 m s$^{-1}$ 向左滑行。兩人相遇時互相抱住，一起滑行，其後撞上一架質量為 30 kg 的靜止雪橇並抓住它，三者一起運動。取向右為正。',
    r'On smooth ice, skater A (50 kg) glides to the right at 4.0 m s$^{-1}$ and skater B (40 kg) glides to the left at 1.0 m s$^{-1}$. When they meet they hold on to each other and glide together. Later they run into a stationary sled of mass 30 kg and grab it, and all three move together. Take rightwards as positive.',
    [P(2, 3, r'求兩人互相抱住後的速度。', r'Find the velocity of the two skaters after they hold on to each other.',
       r'$(50)(4.0)+(40)(-1.0)=(90)v_1$ \quad 1M\\$v_1=+%s$ m s$^{-1}$（向右） \quad 1A' % sf(v1, 3), r'$(50)(4.0)+(40)(-1.0)=(90)v_1$ \quad 1M\\$v_1=+%s$ m s$^{-1}$ (to the right) \quad 1A' % sf(v1, 3), '1M+1A'),
     P(2, 3, r'求三者一起運動時的速度。', r'Find the velocity when all three move together.',
       r'$(90)(%s)=(120)v_2$ \quad 1M\\$v_2=+%s$ m s$^{-1}$（向右） \quad 1A' % (sf(v1, 3), sf(v2, 3)), r'$(90)(%s)=(120)v_2$ \quad 1M\\$v_2=+%s$ m s$^{-1}$ (to the right) \quad 1A' % (sf(v1, 3), sf(v2, 3)), '1M+1A'),
     P(2, 3, r'一名學生說，不用計算 $v_1$，也可以由最初的總動量直接求得 $v_2$。解釋為何可以，並以此方法核對 (b) 的答案。', r'A student says that $v_2$ can be found directly from the initial total momentum without finding $v_1$. Explain why, and use this method to check the answer to (b).',
       r'整個過程中系統（A、B 和雪橇）不受水平外力，總動量一直保持不變。 \quad 1\\$(50)(4.0)+(40)(-1.0)+0=(120)v_2$，$v_2=\dfrac{160}{120}=%s$ m s$^{-1}$，與 (b) 相同。 \quad 1' % sf(v2, 3),
       r'Throughout the process no horizontal external force acts on the system (A, B and the sled), so the total momentum stays the same. \quad 1\\$(50)(4.0)+(40)(-1.0)+0=(120)v_2$, $v_2=\dfrac{160}{120}=%s$ m s$^{-1}$, the same as in (b). \quad 1' % sf(v2, 3), '1+1')]))

# SQ27 v–t 圖：質量、平均力及加速度
mX, uX, vX, uY, vY, dt = 0.60, 0.50, -0.10, -0.30, 0.15, 0.20
mY = mX * (uX - vX) / (vY - uY)
F = mY * (vY - uY) / dt
aX, aY = (uX - vX) / dt, (vY - uY) / dt
VT27 = lambda L: graph(L, 10, 8, 0.20, 0.10, [
    ([(0, 0.50), (1.0, 0.50), (1.2, -0.10), (2.0, -0.10)], 'very thick', 'X', (0.5, 0.50, 'above')),
    ([(0, -0.30), (1.0, -0.30), (1.2, 0.15), (2.0, 0.15)], 'very thick,dashed', 'Y', (1.7, 0.15, 'above'))],
    '$t$ / s', '$v$ / m s$^{-1}$', c=0.65, y0=-3, xlab_every=1, ylab_every=1, xf='%.1f', yf='%.1f')
Q.append(sq(3,
    r'兩架小車 X 和 Y 在光滑水平路軌上相向而行並正碰，兩車之間有彈簧緩衝器。下圖顯示兩車的速度 $v$ 隨時間 $t$ 的變化（X：實線；Y：虛線；取向右為正）。碰撞由 $t=1.0$ s 至 $t=1.2$ s。X 的質量為 0.60 kg。',
    r'Two trolleys X and Y move towards each other on a smooth horizontal track and collide head-on, with a spring buffer between them. The graph below shows how the velocity $v$ of each trolley varies with time $t$ (X: solid line; Y: dashed line; rightwards positive). The collision lasts from $t=1.0$ s to $t=1.2$ s. The mass of X is 0.60 kg.',
    [P(2, 3, r'求 Y 的質量。', r'Find the mass of Y.',
       r'$(0.60)(0.50)+m_Y(-0.30)=(0.60)(-0.10)+m_Y(0.15)$ \quad 1M\\$0.36=0.45m_Y$，$m_Y=%s$ kg \quad 1A' % sf(mY, 2),
       r'$(0.60)(0.50)+m_Y(-0.30)=(0.60)(-0.10)+m_Y(0.15)$ \quad 1M\\$0.36=0.45m_Y$, $m_Y=%s$ kg \quad 1A' % sf(mY, 2), '1M+1A'),
     P(2, 3, r'求碰撞期間 X 作用於 Y 的平均力。', r'Find the average force exerted by X on Y during the collision.',
       r'$F=\dfrac{m_Y\Delta v_Y}{\Delta t}=\dfrac{(%s)(0.15+0.30)}{0.20}$ \quad 1M\\$=%s$ N，向右 \quad 1A' % (sf(mY, 2), sf(F, 2)),
       r'$F=\dfrac{m_Y\Delta v_Y}{\Delta t}=\dfrac{(%s)(0.15+0.30)}{0.20}$ \quad 1M\\$=%s$ N, to the right \quad 1A' % (sf(mY, 2), sf(F, 2)), '1M+1A'),
     P(2, 3, r'由線圖指出哪一架小車在碰撞期間的加速度較大，並解釋原因。', r'From the graph, state which trolley has the larger acceleration during the collision, and explain why.',
       r'X 的線較斜，加速度的量值較大（X：%s m s$^{-2}$；Y：%s m s$^{-2}$）。 \quad 1\\兩車所受的力大小相等（牛頓第三定律），X 的質量較小，所以加速度較大。 \quad 1' % (sf(aX, 2), sf(aY, 3)),
       r'X’s line is steeper, so X has the larger acceleration (X: %s m s$^{-2}$; Y: %s m s$^{-2}$). \quad 1\\The forces on the two trolleys are equal in size (Newton’s third law) and X has the smaller mass, so its acceleration is larger. \quad 1' % (sf(aX, 2), sf(aY, 3)), '1+1')],
    fig_zh=VT27('zh'), fig_en=VT27('en')))
close(mY, 0.80)
close(F, 1.8)

# SQ28 符號：m 與 3m
Q.append(sq(3,
    r'在光滑水平面上，一個質量為 $m$ 的球 P 和一個質量為 $3m$ 的球 Q 沿同一直線正碰。以 $m$ 和 $u$ 表示答案。',
    r'On a smooth horizontal surface, a ball P of mass $m$ and a ball Q of mass $3m$ make a head-on collision along a straight line. Give your answers in terms of $m$ and $u$.',
    [P(2, 3, r'情況一：P 以速率 $u$ 撞向靜止的 Q，碰撞後 P 以速率 $\dfrac{u}{2}$ 沿原路反彈。求 Q 碰撞後的速度。', r'Case 1: P moving at speed $u$ hits Q, which is at rest. After the collision P rebounds along its original path at speed $\dfrac{u}{2}$. Find the velocity of Q after the collision.',
       r'取 P 原來的方向為正：$mu=m\left(-\dfrac{u}{2}\right)+3m\,v_Q$ \quad 1M\\$v_Q=\dfrac{u}{2}$，沿 P 原來的方向 \quad 1A',
       r'Take P’s original direction as positive: $mu=m\left(-\dfrac{u}{2}\right)+3m\,v_Q$ \quad 1M\\$v_Q=\dfrac{u}{2}$, in P’s original direction \quad 1A', '1M+1A'),
     P(2, 3, r'情況二：Q 以速率 $u$ 撞向靜止的 P，碰撞後 Q 以速率 $\dfrac{u}{2}$ 沿原方向繼續運動。求 P 碰撞後的速度。', r'Case 2: Q moving at speed $u$ hits P, which is at rest. After the collision Q continues in its original direction at speed $\dfrac{u}{2}$. Find the velocity of P after the collision.',
       r'$3mu=3m\left(\dfrac{u}{2}\right)+m\,v_P$ \quad 1M\\$v_P=\dfrac{3u}{2}$，沿 Q 原來的方向 \quad 1A',
       r'$3mu=3m\left(\dfrac{u}{2}\right)+m\,v_P$ \quad 1M\\$v_P=\dfrac{3u}{2}$, in Q’s original direction \quad 1A', '1M+1A'),
     P(2, 3, r'比較兩個情況中 P 的動量改變的量值。', r'Compare the magnitude of the change in momentum of P in the two cases.',
       r'情況一：$\left|m\left(-\dfrac{u}{2}\right)-mu\right|=\dfrac{3}{2}mu$；情況二：$\left|m\left(\dfrac{3u}{2}\right)-0\right|=\dfrac{3}{2}mu$ \quad 1\\兩者相等。 \quad 1',
       r'Case 1: $\left|m\left(-\dfrac{u}{2}\right)-mu\right|=\dfrac{3}{2}mu$; case 2: $\left|m\left(\dfrac{3u}{2}\right)-0\right|=\dfrac{3}{2}mu$ \quad 1\\They are equal. \quad 1', '1+1')]))

# SQ29 手推車上的學生接兩個球
M, m, ub = 50.0, 2.0, 5.0
v1 = m * ub / (M + m)
v2 = 2 * m * ub / (M + 2 * m)
close((M + m) * v1 + m * ub, (M + 2 * m) * v2)
Q.append(sq(3,
    r'一名學生坐在一架靜止於光滑地面的手推車上，學生和手推車的總質量為 50 kg。另一名同學從他後方先後擲出兩個質量各為 2.0 kg 的球，每個球都以 5.0 m s$^{-1}$（相對地面）水平飛向他的正前方，學生先後接住兩個球。',
    r'A student sits on a cart at rest on smooth ground; the total mass of the student and the cart is 50 kg. A classmate behind him throws two balls, each of mass 2.0 kg, one after the other. Each ball moves horizontally forward at 5.0 m s$^{-1}$ (relative to the ground) and the student catches both balls in turn.',
    [P(2, 3, r'求學生接住第一個球後的速率。', r'Find the speed of the student after catching the first ball.',
       r'$(2.0)(5.0)=(52)v_1$ \quad 1M\\$v_1=%s$ m s$^{-1}$ \quad 1A' % sf(v1, 3), r'$(2.0)(5.0)=(52)v_1$ \quad 1M\\$v_1=%s$ m s$^{-1}$ \quad 1A' % sf(v1, 3), '1M+1A'),
     P(2, 3, r'求學生接住第二個球後的速率。', r'Find the speed of the student after catching the second ball.',
       r'$(52)(%s)+(2.0)(5.0)=(54)v_2$ \quad 1M\\$v_2=%s$ m s$^{-1}$ \quad 1A' % (sf(v1, 3), sf(v2, 3)), r'$(52)(%s)+(2.0)(5.0)=(54)v_2$ \quad 1M\\$v_2=%s$ m s$^{-1}$ \quad 1A' % (sf(v1, 3), sf(v2, 3)), '1M+1A'),
     P(2, 3, r'若學生同時接住兩個球，他最後的速率會否不同？試加以解釋。', r'If the student caught both balls at the same time, would his final speed be different? Explain.',
       r'不會。兩種情況中系統的總動量都是 $2\times(2.0)(5.0)=20$ kg m s$^{-1}$，最後的總質量都是 54 kg， \quad 1\\所以 $v=\dfrac{20}{54}=%s$ m s$^{-1}$，相同。 \quad 1' % sf(v2, 3),
       r'No. In both cases the total momentum of the system is $2\times(2.0)(5.0)=20$ kg m s$^{-1}$ and the final total mass is 54 kg, \quad 1\\so $v=\dfrac{20}{54}=%s$ m s$^{-1}$, the same. \quad 1' % sf(v2, 3), '1+1')]))

# SQ30 實驗數據分析：動量似乎減少
Lc, mA, tA, mT, tT = 0.050, 0.25, 0.0625, 0.40, 0.115
u, v = Lc / tA, Lc / tT
pb, pa = mA * u, mT * v
pct = (pb - pa) / pb * 100
TB30 = lambda L: table(L, [(('', ''), [('碰撞前', 'before'), ('碰撞後', 'after')]),
                           (('運動的總質量 / kg', 'total moving mass / kg'), ['0.25', '0.40']),
                           (('擋光片長度 / cm', 'card length / cm'), ['5.0', '5.0']),
                           (('遮光時間 / s', 'time card blocks gate / s'), ['0.0625', '0.115'])], hw=4.8, cw=1.8)
Q.append(sq(3,
    r'一名學生在氣墊導軌上進行實驗：滑塊 A 通過光閘 1 後撞向靜止的滑塊 B，兩者黏在一起再通過光閘 2。兩個光閘之間的距離很長。學生只把氣墊導軌放在實驗桌上，沒有檢查是否水平。結果如下表所示。',
    r'A student does an experiment on an air track: glider A passes through light gate 1, then hits a stationary glider B and the two stick together and pass through light gate 2. The two light gates are far apart. The student simply placed the air track on the bench without checking whether it was level. The results are shown in the table below.',
    [P(2, 3, r'求碰撞前及碰撞後的速率。', r'Find the speeds before and after the collision.',
       r'$u=\dfrac{0.050}{0.0625}=%s$ m s$^{-1}$ \quad 1A\\$v=\dfrac{0.050}{0.115}=%s$ m s$^{-1}$ \quad 1A' % (sf(u, 3), sf(v, 3)),
       r'$u=\dfrac{0.050}{0.0625}=%s$ m s$^{-1}$ \quad 1A\\$v=\dfrac{0.050}{0.115}=%s$ m s$^{-1}$ \quad 1A' % (sf(u, 3), sf(v, 3)), '1A+1A'),
     P(2, 3, r'計算碰撞前後的總動量，並求總動量減少的百分率。', r'Calculate the total momentum before and after the collision, and find the percentage decrease in total momentum.',
       r'碰撞前 $=(0.25)(%s)=%s$；碰撞後 $=(0.40)(%s)=%s$ kg m s$^{-1}$ \quad 1A\\減少 $=\dfrac{%s-%s}{%s}\times100\%%=%s\%%$ \quad 1A' % (sf(u, 3), sf(pb, 3), sf(v, 3), sf(pa, 3), sf(pb, 3), sf(pa, 3), sf(pb, 3), sf(pct, 2)),
       r'Before $=(0.25)(%s)=%s$; after $=(0.40)(%s)=%s$ kg m s$^{-1}$ \quad 1A\\Decrease $=\dfrac{%s-%s}{%s}\times100\%%=%s\%%$ \quad 1A' % (sf(u, 3), sf(pb, 3), sf(v, 3), sf(pa, 3), sf(pb, 3), sf(pa, 3), sf(pb, 3), sf(pct, 2)), '1A+1A'),
     P(2, 3, r'根據實驗安排，提出一個令總動量看似減少的可能原因，並建議一項改善方法。', r'Based on the arrangement of the experiment, suggest a possible reason why the total momentum appears to decrease, and suggest one improvement.',
       r'導軌可能不水平，滑塊向上斜行，重力沿導軌的分量（外力）令它們減速；光閘相距很遠，此外力作用的時間更長。 \quad 1\\改善：開動氣泵，調校導軌至靜止的滑塊不會移動（水平）；並把兩個光閘放近碰撞位置。 \quad 1',
       r'The track may not be level, so the gliders move slightly uphill and the component of gravity along the track (an external force) slows them; with the gates far apart this force acts for longer. \quad 1\\Improvement: with the blower on, level the track until a glider at rest does not move, and place the light gates close to the collision point. \quad 1', '1+1')],
    fig_zh=TB30('zh'), fig_en=TB30('en')))

# =====================================================================
# S 短計算（易 6、中 10、難 4）
# =====================================================================
def S2(diff, zh, en, eq_zh, eq_en, res_zh, res_en, marks=2, lines=3, **kw):
    return s(diff, marks, lines, zh, en, eq_zh + r' \quad 1M\\' + res_zh + r' \quad 1A', eq_en + r' \quad 1M\\' + res_en + r' \quad 1A', **kw)


# S1
v = 0.25 * 1.6 / 0.40
Q.append(S2(1, r'一架質量為 0.25 kg 的玩具車以 1.6 m s$^{-1}$ 在光滑水平地面上撞向一架質量為 0.15 kg 的靜止玩具車，兩車扣在一起。求兩車其後的速率。',
    r'A toy car of mass 0.25 kg moving at 1.6 m s$^{-1}$ on smooth horizontal ground hits a stationary toy car of mass 0.15 kg, and the two lock together. Find their speed afterwards.',
    r'$(0.25)(1.6)=(0.25+0.15)v$', r'$(0.25)(1.6)=(0.25+0.15)v$', r'$v=%s$ m s$^{-1}$' % sf(v, 2), r'$v=%s$ m s$^{-1}$' % sf(v, 2)))
close(v, 1.0)

# S2
v = 60 * 2.5 / 100
Q.append(S2(1, r'在光滑的冰面上，一名質量為 60 kg 的溜冰者以 2.5 m s$^{-1}$ 滑行，抓住一名質量為 40 kg、靜止站在冰上的同伴，兩人一起滑行。求兩人其後的速率。',
    r'On smooth ice, a skater of mass 60 kg gliding at 2.5 m s$^{-1}$ grabs a partner of mass 40 kg who is standing still on the ice, and they glide together. Find their speed afterwards.',
    r'$(60)(2.5)=(60+40)v$', r'$(60)(2.5)=(60+40)v$', r'$v=%s$ m s$^{-1}$' % sf(v, 2), r'$v=%s$ m s$^{-1}$' % sf(v, 2)))

# S3
vB = (0.16 * 2.0 - 0.16 * 0.50) / 0.16
Q.append(S2(1, r'在桌球枱上，一個質量為 0.16 kg 的母球以 2.0 m s$^{-1}$ 正碰一個質量相同的靜止目標球。碰撞後母球以 0.50 m s$^{-1}$ 沿原方向運動。摩擦力可略去不計。求目標球碰撞後的速率。',
    r'On a snooker table, a cue ball of mass 0.16 kg moving at 2.0 m s$^{-1}$ makes a head-on collision with a stationary target ball of the same mass. After the collision the cue ball moves on in its original direction at 0.50 m s$^{-1}$. Friction is negligible. Find the speed of the target ball after the collision.',
    r'$(0.16)(2.0)=(0.16)(0.50)+(0.16)v$', r'$(0.16)(2.0)=(0.16)(0.50)+(0.16)v$', r'$v=%s$ m s$^{-1}$' % sf(vB, 2), r'$v=%s$ m s$^{-1}$' % sf(vB, 2)))

# S4
m = 0.40 * 0.30 / 0.12 - 0.40
Q.append(S2(1, r'在水平的氣墊導軌上，質量為 0.40 kg 的滑塊以 0.30 m s$^{-1}$ 撞向另一個靜止的滑塊，兩者黏在一起後以 0.12 m s$^{-1}$ 運動。求另一個滑塊的質量。',
    r'On a horizontal air track, a glider of mass 0.40 kg moving at 0.30 m s$^{-1}$ hits another glider at rest. They stick together and move at 0.12 m s$^{-1}$. Find the mass of the other glider.',
    r'$(0.40)(0.30)=(0.40+m)(0.12)$', r'$(0.40)(0.30)=(0.40+m)(0.12)$', r'$m=%s$ kg' % sf(m, 2), r'$m=%s$ kg' % sf(m, 2)))
close(m, 0.6)

# S5
v = (2.4 - 1.0) / 1.4
Q.append(S2(1, r'兩件物體在光滑水平面上迎頭相撞後黏在一起，總質量為 1.4 kg。碰撞前，一件物體的動量為 2.4 kg m s$^{-1}$ 向右，另一件物體的動量為 1.0 kg m s$^{-1}$ 向左。求兩物碰撞後的速度。',
    r'Two objects collide head-on on a smooth horizontal surface and stick together; their total mass is 1.4 kg. Before the collision, one object has momentum 2.4 kg m s$^{-1}$ to the right and the other has momentum 1.0 kg m s$^{-1}$ to the left. Find the velocity of the objects after the collision.',
    r'取向右為正：$2.4+(-1.0)=(1.4)v$', r'Take rightwards as positive: $2.4+(-1.0)=(1.4)v$', r'$v=%s$ m s$^{-1}$，向右' % sf(v, 2), r'$v=%s$ m s$^{-1}$ to the right' % sf(v, 2)))
close(v, 1.0)

# S6
v = 0.080 * 6.0 / (0.080 + 0.40)
Q.append(S2(1, r'一團質量為 0.080 kg 的泥膠以 6.0 m s$^{-1}$ 水平飛向一架質量為 0.40 kg、靜止於光滑水平路軌上的小車，並黏在小車上。求小車其後的速率。',
    r'A lump of plasticine of mass 0.080 kg flies horizontally at 6.0 m s$^{-1}$ towards a trolley of mass 0.40 kg at rest on a smooth horizontal track, and sticks to it. Find the speed of the trolley afterwards.',
    r'$(0.080)(6.0)=(0.080+0.40)v$', r'$(0.080)(6.0)=(0.080+0.40)v$', r'$v=%s$ m s$^{-1}$' % sf(v, 2), r'$v=%s$ m s$^{-1}$' % sf(v, 2)))
close(v, 1.0)

# S7 迎頭相撞黏在一起（圖）
v = (1.5 * 4.0 + 2.5 * (-2.0)) / 4.0
Q.append(S2(2, r'在光滑水平面上，方塊 A（1.5 kg）以 4.0 m s$^{-1}$ 向右運動，方塊 B（2.5 kg）以 2.0 m s$^{-1}$ 向左運動，如下圖所示。兩方塊迎頭相撞後黏在一起。求兩方塊其後的速度。',
    r'On a smooth horizontal surface, block A (1.5 kg) moves to the right at 4.0 m s$^{-1}$ and block B (2.5 kg) moves to the left at 2.0 m s$^{-1}$, as shown below. The blocks collide head-on and stick together. Find their velocity afterwards.',
    r'取向右為正：$(1.5)(4.0)+(2.5)(-2.0)=(4.0)v$', r'Take rightwards as positive: $(1.5)(4.0)+(2.5)(-2.0)=(4.0)v$', r'$v=+%s$ m s$^{-1}$，即向右' % sf(v, 2), r'$v=+%s$ m s$^{-1}$, i.e. to the right' % sf(v, 2),
    **figs(panel, [(None, [dict(k='block', x=1.6, w=1.3, n='A', m='1.5 kg', v='4.0 m s$^{-1}$', d=1), dict(k='block', x=5.2, w=1.5, n='B', m='2.5 kg', v='2.0 m s$^{-1}$', d=-1)])])))
close(v, 0.25)

# S8 反彈
v = (0.20 * 6.0 + 0.50 * (-1.0) - 0.20 * (-3.0)) / 0.50
Q.append(S2(2, r'在光滑水平面上，質量為 0.20 kg 的球 P 以 6.0 m s$^{-1}$ 向右運動，與質量為 0.50 kg、以 1.0 m s$^{-1}$ 向左運動的球 Q 迎頭相撞。碰撞後 P 以 3.0 m s$^{-1}$ 向左反彈。求碰撞後 Q 的速度。',
    r'On a smooth horizontal surface, ball P of mass 0.20 kg moves to the right at 6.0 m s$^{-1}$ and collides head-on with ball Q of mass 0.50 kg moving to the left at 1.0 m s$^{-1}$. After the collision P rebounds to the left at 3.0 m s$^{-1}$. Find the velocity of Q after the collision.',
    r'取向右為正：$(0.20)(6.0)+(0.50)(-1.0)=(0.20)(-3.0)+(0.50)v$', r'Take rightwards as positive: $(0.20)(6.0)+(0.50)(-1.0)=(0.20)(-3.0)+(0.50)v$', r'$v=+%s$ m s$^{-1}$，即向右' % sf(v, 2), r'$v=+%s$ m s$^{-1}$, i.e. to the right' % sf(v, 2)))
close(v, 2.6)

# S9 求碰撞前的速率
u = (3.0 * 1.2 + 1.0 * 3.6) / 3.0
Q.append(S2(2, r'在光滑的水平路軌上，質量為 3.0 kg 的小車 A 撞向質量為 1.0 kg 的靜止小車 B。碰撞後 A 以 1.2 m s$^{-1}$、B 以 3.6 m s$^{-1}$ 沿 A 原來的方向運動。求 A 碰撞前的速率。',
    r'On a smooth horizontal track, trolley A of mass 3.0 kg hits a stationary trolley B of mass 1.0 kg. After the collision A moves at 1.2 m s$^{-1}$ and B at 3.6 m s$^{-1}$, both in A’s original direction. Find the speed of A before the collision.',
    r'$(3.0)u=(3.0)(1.2)+(1.0)(3.6)$', r'$(3.0)u=(3.0)(1.2)+(1.0)(3.6)$', r'$u=%s$ m s$^{-1}$' % sf(u, 2), r'$u=%s$ m s$^{-1}$' % sf(u, 2)))
close(u, 2.4)

# S10 同向追撞
v = (3.0e4 * 1.2 + 2.0e4 * 0.70) / 5.0e4
Q.append(S2(2, r'在水平路軌上，一卡質量為 $3.0\times10^{4}$ kg、以 1.2 m s$^{-1}$ 運動的車卡追上前方一卡質量為 $2.0\times10^{4}$ kg、以 0.70 m s$^{-1}$ 同向運動的車卡，兩卡扣在一起。摩擦力可略去不計。求兩卡其後的速率。',
    r'On a horizontal track, a wagon of mass $3.0\times10^{4}$ kg moving at 1.2 m s$^{-1}$ catches up with a wagon of mass $2.0\times10^{4}$ kg ahead of it, moving in the same direction at 0.70 m s$^{-1}$. The two couple together. Friction is negligible. Find their speed afterwards.',
    r'$(3.0\times10^4)(1.2)+(2.0\times10^4)(0.70)=(5.0\times10^4)v$', r'$(3.0\times10^4)(1.2)+(2.0\times10^4)(0.70)=(5.0\times10^4)v$', r'$v=%s$ m s$^{-1}$' % sf(v, 2), r'$v=%s$ m s$^{-1}$' % sf(v, 2)))
close(v, 1.0)

# S11 相撞後靜止，求質量
mB = 0.60 * 2.0 / 1.0
Q.append(S2(2, r'在光滑水平面上，質量為 0.60 kg 的方塊 A 以 2.0 m s$^{-1}$ 向右運動，與以 1.0 m s$^{-1}$ 向左運動的方塊 B 迎頭相撞。碰撞後兩方塊黏在一起並立即靜止。求 B 的質量。',
    r'On a smooth horizontal surface, block A of mass 0.60 kg moves to the right at 2.0 m s$^{-1}$ and collides head-on with block B moving to the left at 1.0 m s$^{-1}$. After the collision the blocks stick together and are immediately at rest. Find the mass of B.',
    r'取向右為正：$(0.60)(2.0)+m_B(-1.0)=0$', r'Take rightwards as positive: $(0.60)(2.0)+m_B(-1.0)=0$', r'$m_B=%s$ kg' % sf(mB, 2), r'$m_B=%s$ kg' % sf(mB, 2)))

# S12 飛鏢射中懸掛的靶
v = 0.020 * 15 / (0.020 + 0.18)
Q.append(S2(2, r'一枝質量為 20 g 的飛鏢以 15 m s$^{-1}$ 水平射中一個以長繩懸掛、質量為 0.18 kg 的靜止軟木靶，並插在靶上。求靶剛被射中後的速率。',
    r'A dart of mass 20 g moving horizontally at 15 m s$^{-1}$ hits a stationary cork target of mass 0.18 kg hanging from a long string, and sticks in it. Find the speed of the target just after being hit.',
    r'$(0.020)(15)=(0.020+0.18)v$', r'$(0.020)(15)=(0.020+0.18)v$', r'$v=%s$ m s$^{-1}$' % sf(v, 2), r'$v=%s$ m s$^{-1}$' % sf(v, 2)))
close(v, 1.5)

# S13 A 反彈
vA = (0.12 * 2.5 - 0.36 * 1.0) / 0.12
Q.append(S2(2, r'在氣墊桌上，質量為 0.12 kg 的圓盤 A 以 2.5 m s$^{-1}$ 撞向質量為 0.36 kg 的靜止圓盤 B。碰撞後 B 以 1.0 m s$^{-1}$ 沿 A 原來的方向運動。求 A 碰撞後的速度。',
    r'On an air table, puck A of mass 0.12 kg moving at 2.5 m s$^{-1}$ hits a stationary puck B of mass 0.36 kg. After the collision B moves at 1.0 m s$^{-1}$ in A’s original direction. Find the velocity of A after the collision.',
    r'取 A 原來的方向為正：$(0.12)(2.5)=(0.12)v_A+(0.36)(1.0)$', r'Take A’s original direction as positive: $(0.12)(2.5)=(0.12)v_A+(0.36)(1.0)$',
    r'$v_A=%s$ m s$^{-1}$，即以 %s m s$^{-1}$ 反彈' % (sf(vA, 2), sf(-vA, 2)), r'$v_A=%s$ m s$^{-1}$, i.e. it rebounds at %s m s$^{-1}$' % (sf(vA, 2), sf(-vA, 2))))
close(vA, -0.5)

# S14 符號（圖）
vB = (1.0 * 3.0 + 2.0 * (-1.5) - 1.0 * (-2.0)) / 2.0
Q.append(S2(2, r'兩架小車 A（1.0 kg）和 B（2.0 kg）在光滑水平路軌上迎頭相撞。取向右為正，碰撞前 A 的速度為 $+3.0$ m s$^{-1}$，B 的速度為 $-1.5$ m s$^{-1}$；碰撞後 A 的速度為 $-2.0$ m s$^{-1}$，如下圖所示。求碰撞後 B 的速度。',
    r'Two trolleys A (1.0 kg) and B (2.0 kg) collide head-on on a smooth horizontal track. Taking rightwards as positive, before the collision the velocity of A is $+3.0$ m s$^{-1}$ and that of B is $-1.5$ m s$^{-1}$; after the collision the velocity of A is $-2.0$ m s$^{-1}$, as shown below. Find the velocity of B after the collision.',
    r'$(1.0)(3.0)+(2.0)(-1.5)=(1.0)(-2.0)+(2.0)v_B$', r'$(1.0)(3.0)+(2.0)(-1.5)=(1.0)(-2.0)+(2.0)v_B$', r'$v_B=+%s$ m s$^{-1}$，即向右' % sf(vB, 2), r'$v_B=+%s$ m s$^{-1}$, i.e. to the right' % sf(vB, 2),
    **figs(panel, [('before', [dict(x=1.6, n='A', m='1.0 kg', v='3.0 m s$^{-1}$', d=1), dict(x=5.0, n='B', m='2.0 kg', v='1.5 m s$^{-1}$', d=-1)]),
                   ('after', [dict(x=1.6, n='A', m='1.0 kg', v='2.0 m s$^{-1}$', d=-1), dict(x=5.0, n='B', m='2.0 kg', v='?', d=0)])])))
close(vB, 1.0)

# S15 人跳上迎面駛來的手推車
v = (50 * 4.0 + 30 * (-2.0)) / 80
Q.append(S2(2, r'一名質量為 50 kg 的學生以 4.0 m s$^{-1}$ 向前跑，然後水平跳上一架迎面駛來、質量為 30 kg、速率為 2.0 m s$^{-1}$ 的手推車。地面的摩擦力可略去不計。求學生站在手推車上後，手推車的速度。',
    r'A student of mass 50 kg runs forward at 4.0 m s$^{-1}$ and jumps horizontally onto a cart of mass 30 kg coming towards him at 2.0 m s$^{-1}$. Friction from the ground is negligible. Find the velocity of the cart once the student is standing on it.',
    r'取學生的方向為正：$(50)(4.0)+(30)(-2.0)=(80)v$', r'Take the student’s direction as positive: $(50)(4.0)+(30)(-2.0)=(80)v$', r'$v=%s$ m s$^{-1}$，沿學生原來的運動方向' % sf(v, 2), r'$v=%s$ m s$^{-1}$ in the student’s original direction' % sf(v, 2)))
close(v, 1.75)

# S16 太空人追上背包
v = (75 * 0.20 + 5.0 * 1.0) / 80
Q.append(S2(2, r'在太空中，一名質量為 75 kg 的太空人以 0.20 m s$^{-1}$ 漂浮。一個質量為 5.0 kg 的背包以 1.0 m s$^{-1}$ 沿相同方向從後漂向他，太空人接住背包。求太空人接住背包後的速率。',
    r'In space, an astronaut of mass 75 kg drifts at 0.20 m s$^{-1}$. A pack of mass 5.0 kg drifting in the same direction at 1.0 m s$^{-1}$ catches up with him from behind and he catches it. Find the speed of the astronaut after catching the pack.',
    r'$(75)(0.20)+(5.0)(1.0)=(80)v$', r'$(75)(0.20)+(5.0)(1.0)=(80)v$', r'$v=%s$ m s$^{-1}$' % sf(v, 2), r'$v=%s$ m s$^{-1}$' % sf(v, 2)))
close(v, 0.25)

# S17 難：由上升高度求碰撞前速率
V = math.sqrt(2 * g * 0.050)
u = V * 0.75 / 0.50
Q.append(s(3, 3, 4, r'在光滑水平面上，質量為 0.50 kg 的方塊 A 撞向質量為 0.25 kg 的靜止方塊 B，兩者黏在一起，然後滑上一個光滑的斜坡，上升的最大豎直高度為 0.050 m。求 A 碰撞前的速率。（$g=9.81$ m s$^{-2}$）',
    r'On a smooth horizontal surface, block A of mass 0.50 kg hits a stationary block B of mass 0.25 kg. They stick together and slide up a smooth slope, rising to a maximum vertical height of 0.050 m. Find the speed of A before the collision. ($g=9.81$ m s$^{-2}$)',
    r'$V=\sqrt{2gh}=\sqrt{2(9.81)(0.050)}=%s$ m s$^{-1}$ \quad 1M\\$(0.50)u=(0.75)(%s)$ \quad 1M\\$u=%s$ m s$^{-1}$ \quad 1A' % (sf(V, 3), sf(V, 3), sf(u, 3)),
    r'$V=\sqrt{2gh}=\sqrt{2(9.81)(0.050)}=%s$ m s$^{-1}$ \quad 1M\\$(0.50)u=(0.75)(%s)$ \quad 1M\\$u=%s$ m s$^{-1}$ \quad 1A' % (sf(V, 3), sf(V, 3), sf(u, 3))))

# S18 難：符號 2m 與 m 相向
Q.append(s(3, 2, 3, r'在光滑水平面上，質量為 $2m$ 的球以速率 $v$ 向右運動，與質量為 $m$、以速率 $v$ 向左運動的球迎頭相撞，碰撞後兩球黏在一起。以 $v$ 表示兩球其後的速度。',
    r'On a smooth horizontal surface, a ball of mass $2m$ moving to the right at speed $v$ collides head-on with a ball of mass $m$ moving to the left at speed $v$. The balls stick together. Express their velocity afterwards in terms of $v$.',
    r'取向右為正：$(2m)v+m(-v)=(3m)v^{\prime}$ \quad 1M\\$v^{\prime}=\dfrac{v}{3}$，向右 \quad 1A',
    r'Take rightwards as positive: $(2m)v+m(-v)=(3m)v^{\prime}$ \quad 1M\\$v^{\prime}=\dfrac{v}{3}$, to the right \quad 1A'))

# S19 難：鋼球反彈及動量改變
mA, u, mB, vB = 0.10, 0.80, 0.30, 0.40
vA = (mA * u - mB * vB) / mA
dpA = mA * (vA - u)
Q.append(s(3, 3, 4, r'在一條光滑的水平鋁槽內，質量為 0.10 kg 的鋼球 A 以 0.80 m s$^{-1}$ 撞向質量為 0.30 kg 的靜止鋼球 B。碰撞後 B 以 0.40 m s$^{-1}$ 向前運動。求 A 碰撞後的速度，以及 A 的動量改變的量值。',
    r'In a smooth horizontal aluminium groove, steel ball A of mass 0.10 kg moving at 0.80 m s$^{-1}$ hits a stationary steel ball B of mass 0.30 kg. After the collision B moves forward at 0.40 m s$^{-1}$. Find the velocity of A after the collision and the magnitude of the change in momentum of A.',
    r'取 A 原來的方向為正：$(0.10)(0.80)=(0.10)v_A+(0.30)(0.40)$ \quad 1M\\$v_A=%s$ m s$^{-1}$，即以 %s m s$^{-1}$ 反彈 \quad 1A\\$|\Delta p_A|=|(0.10)(%s-0.80)|=%s$ kg m s$^{-1}$ \quad 1A' % (sf(vA, 2), sf(-vA, 2), sf(vA, 2), sf(-dpA, 2)),
    r'Take A’s original direction as positive: $(0.10)(0.80)=(0.10)v_A+(0.30)(0.40)$ \quad 1M\\$v_A=%s$ m s$^{-1}$, i.e. it rebounds at %s m s$^{-1}$ \quad 1A\\$|\Delta p_A|=|(0.10)(%s-0.80)|=%s$ kg m s$^{-1}$ \quad 1A' % (sf(vA, 2), sf(-vA, 2), sf(vA, 2), sf(-dpA, 2))))
close(vA, -0.40)

# S20 難：三車連續碰撞，第三車原來在動
v1 = 2.0 * 3.0 / 3.0
v2 = (3.0 * v1 + 3.0 * 0.50) / 6.0
Q.append(s(3, 3, 4, r'在光滑的水平路軌上，小車 X（2.0 kg）以 3.0 m s$^{-1}$ 撞向靜止的小車 Y（1.0 kg），兩車黏在一起，然後追上前方以 0.50 m s$^{-1}$ 同向運動的小車 Z（3.0 kg），三車黏在一起。求三車最後的速率。',
    r'On a smooth horizontal track, trolley X (2.0 kg) moving at 3.0 m s$^{-1}$ hits a stationary trolley Y (1.0 kg) and the two stick together. They then catch up with trolley Z (3.0 kg) ahead, which is moving in the same direction at 0.50 m s$^{-1}$, and all three stick together. Find the final speed of the three trolleys.',
    r'$(2.0)(3.0)=(3.0)v_1$，$v_1=%s$ m s$^{-1}$ \quad 1M\\$(3.0)(%s)+(3.0)(0.50)=(6.0)v_2$ \quad 1M\\$v_2=%s$ m s$^{-1}$ \quad 1A' % (sf(v1, 2), sf(v1, 2), sf(v2, 3)),
    r'$(2.0)(3.0)=(3.0)v_1$, $v_1=%s$ m s$^{-1}$ \quad 1M\\$(3.0)(%s)+(3.0)(0.50)=(6.0)v_2$ \quad 1M\\$v_2=%s$ m s$^{-1}$ \quad 1A' % (sf(v1, 2), sf(v1, 2), sf(v2, 3))))
close(v2, 1.25)


# ---------------- 自我檢查 ----------------
def _selfcheck():
    from collections import Counter
    for opts, cor, let in CHECK:
        assert opts['ABCD'.index(let)] == cor, (opts, cor, let)
        assert len(set(opts)) == 4, opts
    kinds = Counter(q['kind'] for q in Q)
    assert kinds == {'MC': 50, 'SQ': 30, 'S': 20}, kinds
    diffs = Counter(q['diff'] for q in Q)
    assert diffs == {1: 30, 2: 50, 3: 20}, diffs
    ans = Counter(q['answer'] for q in Q if q['kind'] == 'MC')
    assert max(ans.values()) - min(ans.values()) <= 2, ans
    for q in Q:
        if q['kind'] == 'SQ':
            assert 2 <= sum(p['marks'] for p in q['parts']) <= 8 and 2 <= len(q['parts']) <= 4
        if q['kind'] == 'S':
            assert 2 <= q['marks'] <= 3
        txt = repr(q)
        assert '上題' not in txt and "\\'" not in txt
    return kinds, diffs, ans


_SC = _selfcheck()
if __name__ == '__main__':
    print(_SC)
