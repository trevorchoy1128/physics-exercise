# B7 新題（批次 B7-b6）：爆炸與彈開、彈性與非彈性碰撞
import math, random
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
from decimal import Decimal, ROUND_HALF_UP

TOPICS = {'expl': {'zh': '爆炸與彈開', 'en': 'Explosions and recoil'},
          'coll': {'zh': '彈性與非彈性碰撞', 'en': 'Elastic and inelastic collisions'}}
T = 'expl'
G = 9.81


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
    m = float(sf(x / 10 ** e, n))
    if m >= 10:
        e += 1
        m = float(sf(x / 10 ** e, n))
    return r'%s\times10^{%d}' % ('%.*f' % (n - 1, m), e)


U = r'm s$^{-1}$'
PU = r'kg m s$^{-1}$'


def ms(x, n=2):
    return sf(x, n) + ' ' + U


def dirs(x, n, zh, en):
    """(中, 英) 帶方向的速度選項。"""
    return (r'%s %s，%s' % (sf(x, n), U, zh), r'%s %s %s' % (sf(x, n), U, en))


# ---------------- 圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round,line join=round]'
END = r'\end{tikzpicture}'


def tr(x, L):
    return (x[0] if L == 'zh' else x[1]) if isinstance(x, tuple) else x


def ground(x0, x1, y=0.0, rough=False):
    b = r'\draw[thick] (%.2f,%.2f) -- (%.2f,%.2f);' % (x0, y, x1, y)
    xx = x0 + 0.2
    while xx < x1:
        b += r'\draw[gray] (%.2f,%.2f) -- (%.2f,%.2f);' % (xx, y, xx - 0.15, y - 0.15)
        xx += 0.3
    return b


def cart(x, w, lab, top=None, y=0.0, h=0.6, wheels=True, dashed=False):
    st_ = 'thick,dashed' if dashed else 'thick'
    yb = y + 0.26 if wheels else y
    b = r'\draw[%s,fill=white] (%.2f,%.2f) rectangle (%.2f,%.2f);' % (st_, x, yb, x + w, yb + h)
    if wheels:
        for cx in (x + 0.28, x + w - 0.28):
            b += r'\draw[%s,fill=white] (%.2f,%.2f) circle (0.13);' % (st_, cx, y + 0.13)
    if lab:
        b += r'\node at (%.2f,%.2f) {%s};' % (x + w / 2, yb + h / 2, lab)
    if top:
        b += r'\node[above,inner sep=2pt] at (%.2f,%.2f) {%s};' % (x + w / 2, yb + h, top)
    return b


def varrow(x0, x1, y, lab, pos='above'):
    return r'\draw[very thick,-{Stealth[length=2.6mm]}] (%.2f,%.2f) -- (%.2f,%.2f) node[midway,%s,inner sep=4pt] {%s};' % (x0, y, x1, y, pos, lab)


def spring(x1, x2, y, n=8, amp=0.13):
    pts = [(x1, y), (x1 + 0.12, y)]
    L = x2 - x1 - 0.24
    for i in range(n):
        pts.append((x1 + 0.12 + (i + 0.5) * L / n, y + (amp if i % 2 == 0 else -amp)))
    pts += [(x2 - 0.12, y), (x2, y)]
    return r'\draw[thick] ' + ' -- '.join('(%.3f,%.3f)' % p for p in pts) + ';'


def dimh(x1, x2, y, lab, pos='above'):
    return (r'\draw[{Stealth[length=1.8mm]}-{Stealth[length=1.8mm]}] (%.3f,%.3f) -- (%.3f,%.3f) node[midway,%s,inner sep=2pt] {%s};' % (x1, y, x2, y, pos, lab))


def person(x, y=0.0, lab=None, s=1.0):
    b = r'\draw[thick] (%.2f,%.2f) circle (%.2f);' % (x, y + 1.45 * s, 0.15 * s)
    b += r'\draw[thick] (%.2f,%.2f) -- (%.2f,%.2f);' % (x, y + 1.3 * s, x, y + 0.7 * s)
    b += r'\draw[thick] (%.2f,%.2f) -- (%.2f,%.2f) -- (%.2f,%.2f);' % (x - 0.22 * s, y, x, y + 0.7 * s, x + 0.22 * s, y)
    b += r'\draw[thick] (%.2f,%.2f) -- (%.2f,%.2f) -- (%.2f,%.2f);' % (x - 0.3 * s, y + 0.95 * s, x, y + 1.15 * s, x + 0.3 * s, y + 0.95 * s)
    if lab:
        b += r'\node[above,inner sep=2pt] at (%.2f,%.2f) {%s};' % (x, y + 1.6 * s, lab)
    return b


def water(x0, x1, y):
    return (r'\fill[gray!15] (%.2f,%.2f) rectangle (%.2f,%.2f);' % (x0, y - 0.5, x1, y) +
            r'\draw[gray] plot[domain=%.2f:%.2f,samples=80] (\x,{%.2f+0.04*sin(9*\x r)});' % (x0, x1, y))


def boat(x0, x1, y, lab=None):
    b = r'\draw[thick,fill=white] (%.2f,%.2f) -- (%.2f,%.2f) -- (%.2f,%.2f) -- (%.2f,%.2f) -- cycle;' % (
        x0, y + 0.35, x1, y + 0.35, x1 - 0.35, y - 0.25, x0 + 0.35, y - 0.25)
    if lab:
        b += r'\node at (%.2f,%.2f) {%s};' % ((x0 + x1) / 2, y + 0.05, lab)
    return b


def table(rows, hw=3.6, cw=1.6, rh=0.62):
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


def vtgraph(L, series, tmax, tstep, vmin, vmax, vstep, s=0.6, tevery=2, vfmt='%.2f', tfmt='%.1f'):
    """v–t 圖，正方形格（每格 s cm）。series: [(點列, 標籤, (t, v), anchor)]。"""
    X = lambda t: t / tstep * s
    Y = lambda v: v / vstep * s
    nx = round(tmax / tstep)
    ny0, ny1 = round(vmin / vstep), round(vmax / vstep)
    b = PIC
    b += r'\draw[gray!45,line width=0.3pt,step=%.3f] (0,%.3f) grid (%.3f,%.3f);' % (s, Y(vmin), X(tmax), Y(vmax))
    b += r'\draw[-{Stealth[length=2mm]}] (0,%.3f) -- (0,%.3f) node[above] {$v$ / %s};' % (Y(vmin), Y(vmax) + 0.5, U)
    b += r'\draw[-{Stealth[length=2mm]}] (0,0) -- (%.3f,0) node[right] {$t$ / s};' % (X(tmax) + 0.5)
    for j in range(ny0, ny1 + 1):
        b += r'\node[left,font=\footnotesize,inner sep=2pt] at (0,%.3f) {$%s$};' % (Y(j * vstep), '0' if j == 0 else vfmt % (j * vstep))
    for i in range(tevery, nx + 1, tevery):
        b += r'\node[below,font=\footnotesize,inner sep=2pt] at (%.3f,%.3f) {%s};' % (X(i * tstep), Y(vmin), tfmt % (i * tstep))
    for pts, lab, (lt, lv), anc in series:
        b += r'\draw[very thick] ' + ' -- '.join('(%.3f,%.3f)' % (X(t), Y(v)) for t, v in pts) + ';'
        b += r'\node[%s,inner sep=3pt] at (%.3f,%.3f) {%s};' % (anc, X(lt), Y(lv), tr(lab, L))
    return b + END


def figs(fn, *a, **k):
    return {'fig_zh': fn('zh', *a, **k), 'fig_en': fn('en', *a, **k)}


def fig_spring(L, A, B, mA, mB, vA=None, vB=None, thread=False, title=None):
    """兩車中間夾着壓縮彈簧（靜止），或彈開後（vA、vB 為箭咀標籤，向外）。"""
    b = PIC + ground(-0.3, 7.6)
    if vA is None and vB is None:
        b += cart(0.6, 2.0, A, mA) + cart(4.0, 2.0, B, mB) + spring(2.6, 4.0, 0.56)
        if thread:
            b += r'\draw[gray] (2.4,0.86) .. controls (3.3,1.05) .. (4.2,0.86);'
            b += r'\node[above,font=\footnotesize] at (3.3,1.02) {%s};' % tr(('細線', 'thread'), L)
    else:
        b += cart(0.0, 2.0, A, mA) + cart(5.0, 2.0, B, mB)
        if vA:
            b += varrow(1.6, 0.2, 1.65, vA)
        if vB:
            b += varrow(5.4, 6.8, 1.65, vB)
    if title:
        b += r'\node[right,font=\footnotesize] at (-0.3,%.2f) {%s};' % (2.3, tr(title, L))
    return b + END


def fig_before_after(L, before, after, w=8.0):
    """上：碰撞／爆炸前；下：之後。before/after 為 TikZ 片段函數 f(y0)。"""
    b = PIC
    b += r'\node[right] at (-0.3,1.85) {%s};' % tr(('之前', 'Before'), L)
    b += r'\begin{scope}[yshift=0cm]' + before(L) + r'\end{scope}'
    b += r'\node[right] at (-0.3,-0.95) {%s};' % tr(('之後', 'After'), L)
    b += r'\begin{scope}[yshift=-2.9cm]' + after(L) + r'\end{scope}'
    return b + END


Q = []
CHECK = []
_SEQ = list('ABCD' * 13)
random.Random(76).shuffle(_SEQ)
_K = [0]


def mc(diff, zh, en, correct, wrong, why_zh, why_en, **kw):
    """答案字母自動分配。why 內用 @1 @2 @3 代表 wrong 的第 1、2、3 個選項的字母，@0 代表答案。"""
    letter = _SEQ[_K[0]]
    _K[0] += 1
    pos = 'ABCD'.index(letter)
    opts = list(wrong)
    opts.insert(pos, correct)
    assert len(opts) == 4
    lets = [letter] + [('ABCD')[opts.index(w)] for w in wrong]
    for i in range(4):
        why_zh = why_zh.replace('@%d' % i, lets[i])
        why_en = why_en.replace('@%d' % i, lets[i])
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


def KE(m, v):
    return 0.5 * m * v * v


# =====================================================================
# 爆炸與彈開：MC（33）
# =====================================================================
T = 'expl'

# E1 易：靜止物體爆炸總動量
Q.append(mc(1,
    r'一個靜止在光滑冰面上的爆竹爆炸，分裂成兩塊碎片。下列哪一項正確描述兩塊碎片在爆炸後一刻的總動量？',
    r'A firecracker at rest on smooth ice explodes into two pieces. Which of the following correctly describes the total momentum of the two pieces just after the explosion?',
    ('零', 'zero'),
    [('等於較重碎片的動量', 'equal to the momentum of the heavier piece'),
     ('大於零，因為爆炸釋放了能量', 'greater than zero, because energy is released in the explosion'),
     ('視乎兩塊碎片的質量比而定', 'depends on the mass ratio of the two pieces')],
    r'爆炸期間沒有外力（冰面光滑），總動量守恆。爆炸前總動量為零，所以爆炸後總動量仍為零：兩塊碎片的動量大小相等、方向相反。@2：能量釋放令動能增加，但不會改變總動量；@1、@3：總動量與質量比無關。',
    r'No external force acts during the explosion (the ice is smooth), so the total momentum is conserved. It is zero before, so it is still zero after: the two pieces have momenta of equal magnitude and opposite directions. @2: the energy released increases the kinetic energy but does not change the total momentum; @1, @3: the total momentum does not depend on the mass ratio.'))

# E2 易：步槍反衝
M, m, v = 3.6, 0.015, 420
V = m * v / M
Q.append(mc(1,
    r'一支 3.6 kg 的步槍原本靜止，射出一顆質量 15 g 的子彈，子彈的速率為 420 %s。步槍的反衝速率是多少？' % U,
    r'A rifle of mass 3.6 kg is initially at rest. It fires a bullet of mass 15 g at a speed of 420 %s. What is the recoil speed of the rifle?' % U,
    ms(V, 3), [ms(V / 10, 3), ms(M * v / 15, 3), ms(15 * v / M, 3)],
    r'總動量守恆：$0=(0.015)(420)-(3.6)V$，$V=\dfrac{6.3}{3.6}=%s$ %s。@1：g 換算成 kg 時錯了 10 倍；@2：把兩個質量的位置倒轉；@3：15 g 沒有換算成 kg。' % (sf(V, 3), U),
    r'Total momentum is conserved: $0=(0.015)(420)-(3.6)V$, $V=\dfrac{6.3}{3.6}=%s$ %s. @1: a factor-of-10 error in converting g to kg; @2: the two masses are interchanged; @3: 15 g not converted into kg.' % (sf(V, 3), U)))
assert sf(V, 3) == '1.75'

# E3 易：彈簧車（圖）
mX, mY, vX = 1.6, 0.40, 0.50
vY = mX * vX / mY
Q.append(mc(1,
    r'如圖所示，小車 X（1.6 kg）和小車 Y（0.40 kg）靜止在光滑的水平路軌上，兩車之間夾着一條被壓縮的輕彈簧。釋放後，X 以 0.50 %s 向左移動。Y 的速度是多少？' % U,
    r'As shown in the figure, trolley X (1.6 kg) and trolley Y (0.40 kg) are at rest on a smooth horizontal track with a compressed light spring between them. After release, X moves to the left at 0.50 %s. What is the velocity of Y?' % U,
    dirs(vY, 2, '向右', 'to the right'),
    [dirs(vY, 2, '向左', 'to the left'), dirs(mY * vX / mX, 2, '向右', 'to the right'), dirs(vX, 2, '向右', 'to the right')],
    r'取向右為正：$0=(1.6)(-0.50)+(0.40)v_Y$，$v_Y=+%s$ %s，即向右。@1：方向錯誤（總動量為零，兩車必須反方向移動）；@2：把質量比倒轉；@3：誤以為兩車速率相同。' % (sf(vY, 2), U),
    r'Take rightwards as positive: $0=(1.6)(-0.50)+(0.40)v_Y$, $v_Y=+%s$ %s, i.e. to the right. @1: wrong direction (the total momentum is zero, so the trolleys must move in opposite directions); @2: mass ratio inverted; @3: the speeds wrongly assumed equal.' % (sf(vY, 2), U),
    **figs(fig_spring, 'X', 'Y', '1.6 kg', '0.40 kg')))

# E4 易：溜冰者互推
mg, mb, vg = 40, 64, 2.4
vb = mg * vg / mb
Q.append(mc(1,
    r'兩名溜冰者靜止站在光滑的冰面上，質量分別為 40 kg 和 64 kg。他們互相推開後，40 kg 的溜冰者以 2.4 %s 移動。64 kg 的溜冰者的速率是多少？' % U,
    r'Two skaters of masses 40 kg and 64 kg stand at rest on smooth ice. After they push each other apart, the 40 kg skater moves at 2.4 %s. What is the speed of the 64 kg skater?' % U,
    ms(vb, 2), [ms(mb * vg / mg, 2), ms(vg, 2), ms(mg * vg / (mg + mb), 2)],
    r'$0=40(2.4)-64v$，$v=\dfrac{96}{64}=%s$ %s。@1：質量比倒轉；@2：誤以為速率相同；@3：把總質量 104 kg 當作 64 kg 溜冰者的質量。' % (sf(vb, 2), U),
    r'$0=40(2.4)-64v$, $v=\dfrac{96}{64}=%s$ %s. @1: mass ratio inverted; @2: speeds wrongly taken as equal; @3: the total mass 104 kg used in place of 64 kg.' % (sf(vb, 2), U)))

# E5 易：動能比
Q.append(mc(1,
    r'一個靜止的物體爆炸，分裂成 P（1.0 kg）和 Q（4.0 kg）兩塊。爆炸後一刻，P 和 Q 的動能之比 $\mathrm{KE}_P:\mathrm{KE}_Q$ 是多少？',
    r'A stationary object explodes into two pieces P (1.0 kg) and Q (4.0 kg). What is the ratio of their kinetic energies $\mathrm{KE}_P:\mathrm{KE}_Q$ just after the explosion?',
    '4 : 1', ['1 : 4', '1 : 1', '16 : 1'],
    r'兩塊的動量大小 $p$ 相同，$\mathrm{KE}=\dfrac{p^2}{2m}$，所以動能與質量成反比：$\mathrm{KE}_P:\mathrm{KE}_Q=4.0:1.0=4:1$。@1：比例倒轉；@2：誤以為動能相等（相等的是動量大小）；@3：誤用速率比的平方 $(4)^2$ 而漏了質量。',
    r'The two pieces have momenta of the same magnitude $p$, and $\mathrm{KE}=\dfrac{p^2}{2m}$, so KE is inversely proportional to mass: $\mathrm{KE}_P:\mathrm{KE}_Q=4.0:1.0=4:1$. @1: ratio inverted; @2: KEs wrongly taken as equal (it is the momentum magnitudes that are equal); @3: the square of the speed ratio $(4)^2$ used without the masses.'))

# E6 易：火箭（定性）
Q.append(mc(1,
    r'一枚火箭在遠離任何星體的太空中點燃引擎，把熱氣體高速向後噴出，火箭向前加速。下列哪一項最能解釋火箭為何向前加速？',
    r'A rocket in deep space, far away from any star or planet, fires its engine. Hot gases are ejected backwards at high speed and the rocket accelerates forwards. Which of the following best explains why the rocket accelerates forwards?',
    ('噴出的氣體獲得向後的動量，由於總動量守恆，火箭獲得大小相等、向前的動量', 'The ejected gases gain backward momentum; since the total momentum is conserved, the rocket gains forward momentum of equal magnitude'),
    [('噴出的氣體向後推動火箭後方的空氣', 'The ejected gases push on the air behind the rocket'),
     ('氣體的動能轉為火箭的動能，所以動量不守恆', 'The kinetic energy of the gases is converted into kinetic energy of the rocket, so momentum is not conserved'),
     ('火箭的質量減少，所以重力減少', 'The mass of the rocket decreases, so its weight decreases')],
    r'火箭和氣體組成的系統不受外力，總動量守恆。氣體向後的動量增加多少，火箭向前的動量便增加多少。@1：太空中沒有空氣，火箭不需推空氣；@2：動量守恆仍然成立；@3：遠離星體時重力可忽略，與加速無關。',
    r'The rocket–gas system has no external force, so its total momentum is conserved. Whatever backward momentum the gases gain, the rocket gains the same amount of forward momentum. @1: there is no air in space and the rocket does not need to push on air; @2: momentum is still conserved; @3: gravity is negligible far from any star or planet and is not the reason for the acceleration.'))

# E7 中：判斷題（爆炸中守恆的量）
Q.append(mc(2,
    r'一個靜止在光滑水平面上的物體爆炸，分裂成兩塊並沿水平方向分開。下列哪些敘述正確？\\(1) 兩塊碎片的總動量在爆炸前後保持不變。\\(2) 兩塊碎片的總動能在爆炸前後保持不變。\\(3) 兩塊碎片的動量大小相等。',
    r'An object at rest on a smooth horizontal surface explodes into two pieces which move apart horizontally. Which of the following statements are correct?\\(1) The total momentum of the pieces is the same before and after the explosion.\\(2) The total kinetic energy of the pieces is the same before and after the explosion.\\(3) The two pieces have momenta of equal magnitude.',
    st('13'), [st('1'), st('12'), st('123')],
    r'(1) 正確：沒有外力，總動量守恆。(2) 錯誤：爆炸前動能為零，爆炸把化學能轉為動能，總動能增加。(3) 正確：總動量為零，兩塊的動量大小相等、方向相反。',
    r'(1) Correct: no external force, so the total momentum is conserved. (2) Wrong: the KE is zero before; the explosion converts chemical energy into KE, so the total KE increases. (3) Correct: the total momentum is zero, so the momenta are equal in magnitude and opposite in direction.'))

# E8 易：小艇擲包裹
mm, mbt, mp, vp = 70, 140, 5.0, 6.0
V = mp * vp / (mm + mbt)
Q.append(mc(1,
    r'一名 70 kg 的男子坐在一艘靜止的 140 kg 小艇上。他把一個 5.0 kg 的包裹以 6.0 %s 水平擲向岸邊。忽略水的阻力，男子和小艇的反衝速率是多少？（男子和小艇的總質量不包括包裹）' % U,
    r'A man of mass 70 kg sits in a stationary boat of mass 140 kg. He throws a 5.0 kg parcel horizontally towards the shore at 6.0 %s. Neglecting water resistance, what is the recoil speed of the man and the boat? (The total mass of the man and the boat does not include the parcel.)' % U,
    ms(V, 3), [ms(mp * vp / mbt, 3), ms(mp * vp / mm, 3), ms(mp * vp / (mm + mbt + mp), 3)],
    r'男子和小艇一起反衝：$0=(5.0)(6.0)-(70+140)V$，$V=\dfrac{30}{210}=%s$ %s。@1：只用小艇的質量；@2：只用男子的質量；@3：把包裹的質量也加進反衝的質量。' % (sf(V, 3), U),
    r'The man and the boat recoil together: $0=(5.0)(6.0)-(70+140)V$, $V=\dfrac{30}{210}=%s$ %s. @1: only the mass of the boat used; @2: only the mass of the man used; @3: the parcel’s mass also added to the recoiling mass.' % (sf(V, 3), U)))


# E9 易：大炮（圖）
def fig_cannon(L):
    b = PIC + ground(-0.5, 8.0)
    b += cart(0.5, 2.2, '', tr(('大炮 800 kg', 'cannon 800 kg'), L))
    b += r'\draw[thick,fill=white] (2.7,0.42) rectangle (4.1,0.7);'
    b += r'\fill (5.2,0.56) circle (0.14);'
    b += r'\node[above,inner sep=4pt] at (5.2,0.7) {%s};' % tr(('炮彈 4.0 kg', 'shell 4.0 kg'), L)
    b += varrow(6.1, 7.9, 0.56, '250 ' + U)
    b += varrow(1.6, 0.0, 1.6, '?')
    return b + END


M, m, v = 800, 4.0, 250
V = m * v / M
Q.append(mc(1,
    r'一門質量 800 kg 的大炮放在光滑的水平路軌上，原本靜止。它把一枚 4.0 kg 的炮彈以 250 %s 水平射出（見圖）。大炮的反衝速率是多少？' % U,
    r'A cannon of mass 800 kg is initially at rest on a smooth horizontal track. It fires a 4.0 kg shell horizontally at 250 %s (see the figure). What is the recoil speed of the cannon?' % U,
    ms(V, 3), [ms(V * 10, 3), ms(V / 10, 3), ms(v, 3)],
    r'$0=(4.0)(250)-(800)V$，$V=\dfrac{1000}{800}=%s$ %s。@1、@2：計算時錯了 10 倍；@3：誤以為大炮與炮彈的速率相同。' % (sf(V, 3), U),
    r'$0=(4.0)(250)-(800)V$, $V=\dfrac{1000}{800}=%s$ %s. @1, @2: a factor-of-10 error; @3: the cannon wrongly assumed to move as fast as the shell.' % (sf(V, 3), U),
    **figs(fig_cannon)))

# E10 易：子彈與槍比較
Q.append(mc(1,
    r'一支靜止的槍射出一顆子彈。射擊後一刻，比較子彈和槍，下列哪一項正確？',
    r'A gun at rest fires a bullet. Just after firing, which of the following correctly compares the bullet with the gun?',
    ('兩者的動量大小相同，子彈的動能較大', 'Their momenta have the same magnitude; the bullet has the greater kinetic energy'),
    [('兩者的動量大小相同，動能也相同', 'Their momenta have the same magnitude and their kinetic energies are also equal'),
     ('子彈的動量較大，動能也較大', 'The bullet has the greater momentum and also the greater kinetic energy'),
     ('兩者的動量大小相同，槍的動能較大', 'Their momenta have the same magnitude; the gun has the greater kinetic energy')],
    r'總動量為零，所以兩者動量大小相同。$\mathrm{KE}=\dfrac{p^2}{2m}$，$p$ 相同時質量較小的子彈動能較大。@1：動能不相等；@2：動量大小相同；@3：動能與質量成反比，槍的質量大，動能反而小。',
    r'The total momentum is zero, so the momenta have the same magnitude. $\mathrm{KE}=\dfrac{p^2}{2m}$: for the same $p$, the bullet with the smaller mass has the greater KE. @1: the KEs are not equal; @2: the momentum magnitudes are equal; @3: KE is inversely proportional to mass, so the massive gun has the smaller KE.'))

# E11 中：判斷題（m 和 3m）
Q.append(mc(2,
    r'兩輛小車 A（質量 $m$）和 B（質量 $3m$）靜止在光滑路軌上，兩車之間有一條壓縮了的彈簧。彈簧被釋放後，兩車彈開。下列哪些敘述正確？\\(1) A 的速率是 B 的 3 倍。\\(2) A 和 B 的動量大小相等。\\(3) B 的動能比 A 的大。',
    r'Two trolleys A (mass $m$) and B (mass $3m$) are at rest on a smooth track with a compressed spring between them. When the spring is released, the trolleys move apart. Which of the following statements are correct?\\(1) The speed of A is 3 times that of B.\\(2) A and B have momenta of equal magnitude.\\(3) The kinetic energy of B is greater than that of A.',
    st('12'), [st('1'), st('23'), st('123')],
    r'總動量為零：$mv_A=3mv_B$，所以 (1)、(2) 正確。$\mathrm{KE}=\dfrac{p^2}{2m}$，$p$ 相同時質量較大的 B 動能較小（$\mathrm{KE}_A:\mathrm{KE}_B=3:1$），所以 (3) 錯誤。',
    r'The total momentum is zero: $mv_A=3mv_B$, so (1) and (2) are correct. $\mathrm{KE}=\dfrac{p^2}{2m}$: for the same $p$, B with the larger mass has the smaller KE ($\mathrm{KE}_A:\mathrm{KE}_B=3:1$), so (3) is wrong.'))

# E12 中：移動中的車彈出木塊
M0, u, m1, v1 = 3.0, 2.0, 1.0, 5.0
v2 = (M0 * u - m1 * v1) / (M0 - m1)
Q.append(mc(2,
    r'一輛總質量 3.0 kg 的玩具車以 2.0 %s 向右在光滑地面上移動。車上的彈簧裝置把一個 1.0 kg 的木塊向右彈出，木塊離開時的速度是 5.0 %s 向右。車餘下部分（2.0 kg）的速度是多少？' % (U, U),
    r'A toy car of total mass 3.0 kg moves to the right at 2.0 %s on a smooth floor. A spring device on the car fires a 1.0 kg block forwards; the block leaves at 5.0 %s to the right. What is the velocity of the rest of the car (2.0 kg)?' % (U, U),
    dirs(v2, 2, '向右', 'to the right'),
    [dirs(v2, 2, '向左', 'to the left'), dirs(m1 * v1 / 2.0, 2, '向左', 'to the left'), dirs((M0 * u + m1 * v1) / 2.0, 2, '向右', 'to the right')],
    r'取向右為正：$(3.0)(2.0)=(1.0)(5.0)+(2.0)v$，$v=+%s$ %s，即向右。@1：方向錯誤；@2：漏了原本的動量，當作由靜止彈開；@3：把木塊的動量加而不是減。' % (sf(v2, 2), U),
    r'Take rightwards as positive: $(3.0)(2.0)=(1.0)(5.0)+(2.0)v$, $v=+%s$ %s, i.e. to the right. @1: wrong direction; @2: initial momentum ignored, as if the system started from rest; @3: the block’s momentum added instead of subtracted.' % (sf(v2, 2), U)))
assert abs(v2 - 0.5) < 1e-9

# E13 中：煙花在飛行中分裂
M0, u, ma, va = 2.4, 15, 1.6, 30
mb_ = M0 - ma
vb_ = (M0 * u - ma * va) / mb_
Q.append(mc(2,
    r'一枚 2.4 kg 的煙花以 15 %s 水平飛行時爆炸，分裂成 0.80 kg 和 1.6 kg 兩塊。爆炸後一刻，1.6 kg 的一塊以 30 %s 沿原來方向水平飛行。0.80 kg 的一塊的速度是多少？' % (U, U),
    r'A 2.4 kg firework moving horizontally at 15 %s explodes into two pieces of masses 0.80 kg and 1.6 kg. Just after the explosion, the 1.6 kg piece moves horizontally at 30 %s in the original direction. What is the velocity of the 0.80 kg piece?' % (U, U),
    dirs(-vb_, 2, '與原來方向相反', 'opposite to the original direction'),
    [dirs(-vb_, 2, '沿原來方向', 'in the original direction'), dirs((M0 * u + ma * va) / mb_, 3, '沿原來方向', 'in the original direction'),
     dirs(ma * va / mb_, 2, '與原來方向相反', 'opposite to the original direction')],
    r'取原來方向為正：$(2.4)(15)=(1.6)(30)+(0.80)v$，$36=48+0.80v$，$v=%s$ %s，負號表示與原來方向相反。@1：漏了負號；@2：把 1.6 kg 一塊的動量加而不是減；@3：漏了煙花原本的動量。' % (sf(vb_, 2), U),
    r'Take the original direction as positive: $(2.4)(15)=(1.6)(30)+(0.80)v$, $36=48+0.80v$, $v=%s$ %s; the negative sign means opposite to the original direction. @1: the negative sign is missed; @2: the 1.6 kg piece’s momentum added instead of subtracted; @3: the initial momentum of the firework ignored.' % (sf(vb_, 2), U)))
assert abs(vb_ + 15) < 1e-9

# E14 中：彈簧釋放的動能
mA, mB, vA = 0.80, 1.20, 0.90
vB = mA * vA / mB
Ek = KE(mA, vA) + KE(mB, vB)
Q.append(mc(2,
    r'兩輛小車（0.80 kg 和 1.20 kg）靜止在光滑路軌上，中間夾着一條壓縮了的彈簧。彈簧被釋放後，0.80 kg 的小車以 0.90 %s 移動。假設彈簧的彈性勢能全部轉為兩車的動能，彈簧原本儲存的彈性勢能是多少？' % U,
    r'Two trolleys (0.80 kg and 1.20 kg) are at rest on a smooth track with a compressed spring between them. After the spring is released, the 0.80 kg trolley moves at 0.90 %s. Assuming all the elastic potential energy of the spring becomes kinetic energy of the trolleys, how much elastic potential energy was stored in the spring?' % U,
    sf(Ek, 3) + ' J', [sf(KE(mA, vA), 3) + ' J', sf(KE(mB, vB), 3) + ' J', sf(2 * Ek, 3) + ' J'],
    r'$v_B=\dfrac{(0.80)(0.90)}{1.20}=%s$ %s；$E=\frac{1}{2}(0.80)(0.90)^2+\frac{1}{2}(1.20)(%s)^2=%s+%s=%s$ J。@1：只計 0.80 kg 小車的動能；@2：只計 1.20 kg 小車的動能；@3：漏了 $\frac{1}{2}$。' % (sf(vB, 2), U, sf(vB, 2), sf(KE(mA, vA), 3), sf(KE(mB, vB), 3), sf(Ek, 3)),
    r'$v_B=\dfrac{(0.80)(0.90)}{1.20}=%s$ %s; $E=\frac{1}{2}(0.80)(0.90)^2+\frac{1}{2}(1.20)(%s)^2=%s+%s=%s$ J. @1: only the KE of the 0.80 kg trolley; @2: only the KE of the 1.20 kg trolley; @3: the factor $\frac{1}{2}$ omitted.' % (sf(vB, 2), U, sf(vB, 2), sf(KE(mA, vA), 3), sf(KE(mB, vB), 3), sf(Ek, 3))))

# E15 中：v–t 圖求質量
mPg, vPg, vQg = 0.50, 0.60, -0.40
mQg = mPg * vPg / -vQg
ser = [([(0, 0), (0.2, 0), (0.3, vPg), (1.0, vPg)], 'P', (0.75, vPg), 'above'),
       ([(0, 0), (0.2, 0), (0.3, vQg), (1.0, vQg)], 'Q', (0.75, vQg), 'below')]
Q.append(mc(2,
    r'兩輛小車 P 和 Q 靜止在光滑路軌上，中間夾着一條壓縮了的彈簧。在 $t=0.2$ s 時彈簧被釋放。下圖顯示兩車的速度–時間關係線圖（向右為正）。P 的質量是 0.50 kg。Q 的質量是多少？',
    r'Two trolleys P and Q are at rest on a smooth track with a compressed spring between them. The spring is released at $t=0.2$ s. The figure shows the velocity–time graphs of the two trolleys (rightwards positive). The mass of P is 0.50 kg. What is the mass of Q?',
    sf(mQg, 3) + ' kg', [sf(mPg * -vQg / vPg, 3) + ' kg', sf(mPg * vPg, 3) + ' kg', sf(mPg / -vQg, 3) + ' kg'],
    r'由圖：$v_P=+0.60$ %s，$v_Q=-0.40$ %s。$0=(0.50)(0.60)+m_Q(-0.40)$，$m_Q=%s$ kg。@1：速度比倒轉；@2：只計 P 的動量數值；@3：把 0.50 除以 0.40，漏了 P 的速度。' % (U, U, sf(mQg, 3)),
    r'From the graph: $v_P=+0.60$ %s, $v_Q=-0.40$ %s. $0=(0.50)(0.60)+m_Q(-0.40)$, $m_Q=%s$ kg. @1: velocity ratio inverted; @2: only the momentum of P calculated; @3: 0.50 divided by 0.40, omitting the velocity of P.' % (U, U, sf(mQg, 3)),
    **figs(vtgraph, ser, 1.0, 0.1, -0.6, 0.8, 0.2, vfmt='%.1f')))


# E16 中：同一時間內的位移（圖）
def fig_dist(L):
    b = PIC + ground(0.2, 9.4)
    b += r'\draw[dashed] (4.6,-0.2) -- (4.6,2.0);'
    b += r'\node[above,font=\footnotesize] at (4.6,2.0) {%s};' % tr(('兩車原本接觸的位置', 'where the trolleys were in contact'), L)
    b += cart(1.2, 1.6, 'A') + cart(7.0, 1.6, 'B')
    b += r'\draw[gray] (2.8,0.9) -- (2.8,1.45);'
    b += r'\draw[gray] (7.0,0.9) -- (7.0,1.45);'
    b += dimh(2.8, 4.6, 1.3, '0.36 m') + dimh(4.6, 7.0, 1.3, '0.54 m')
    return b + END


Q.append(mc(2,
    r'小車 A 和 B 原本互相接觸，靜止在光滑的水平路軌上。兩車之間的彈簧裝置被觸發後，兩車彈開。下圖顯示彈開後 2.0 s 時兩車的位置（不按比例）：A 向左移動了 0.36 m，B 向右移動了 0.54 m。A 和 B 的質量之比 $m_A:m_B$ 是多少？',
    r'Trolleys A and B are initially in contact and at rest on a smooth horizontal track. A spring device between them is triggered and they move apart. The figure (not to scale) shows their positions 2.0 s later: A has moved 0.36 m to the left and B has moved 0.54 m to the right. What is the ratio of their masses $m_A:m_B$?',
    '3 : 2', ['2 : 3', '9 : 4', '4 : 9'],
    r'在相同時間內位移與速率成正比：$v_A:v_B=0.36:0.54=2:3$。動量大小相等：$m_Av_A=m_Bv_B$，所以 $m_A:m_B=v_B:v_A=3:2$。@1：誤以為質量與速率成正比；@2、@3：誤用平方（那是動能比的關係）。',
    r'In the same time, displacement is proportional to speed: $v_A:v_B=0.36:0.54=2:3$. Equal momentum magnitudes: $m_Av_A=m_Bv_B$, so $m_A:m_B=v_B:v_A=3:2$. @1: mass wrongly taken as proportional to speed; @2, @3: squares wrongly used (that belongs to the KE relation).',
    **figs(fig_dist)))

# E17 中：分裂成三塊
m1, v1, m2, v2, m3 = 1.0, 6.0, 1.2, -2.5, 0.80
v3 = -(m1 * v1 + m2 * v2) / m3
Q.append(mc(2,
    r'一個靜止的 3.0 kg 物體爆炸，分裂成三塊，全部沿東西方向移動：1.0 kg 的一塊以 6.0 %s 向東，1.2 kg 的一塊以 2.5 %s 向西。第三塊（0.80 kg）的速度是多少？' % (U, U),
    r'A stationary 3.0 kg object explodes into three pieces, all moving along an east–west line: the 1.0 kg piece moves east at 6.0 %s and the 1.2 kg piece moves west at 2.5 %s. What is the velocity of the third piece (0.80 kg)?' % (U, U),
    dirs(-v3, 3, '向西', 'due west'),
    [dirs(-v3, 3, '向東', 'due east'), dirs((m1 * v1 - m2 * v2) / m3, 3, '向西', 'due west'), dirs((m1 * v1 - m2 * v2) / m3, 3, '向東', 'due east')],
    r'取向東為正：$0=(1.0)(6.0)+(1.2)(-2.5)+0.80v$，$0=6.0-3.0+0.80v$，$v=%s$ %s，即向西。@1：方向錯誤；@2、@3：漏了 1.2 kg 一塊速度的負號，把兩塊的動量相加。' % (sf(v3, 3), U),
    r'Take east as positive: $0=(1.0)(6.0)+(1.2)(-2.5)+0.80v$, $0=6.0-3.0+0.80v$, $v=%s$ %s, i.e. due west. @1: wrong direction; @2, @3: the negative sign of the 1.2 kg piece’s velocity is missed, so the two momenta are added.' % (sf(v3, 3), U)))

# E18 易：跳離手推車
mp_, mt_, vp_ = 45, 15, 2.0
vt_ = mp_ * vp_ / mt_
Q.append(mc(1,
    r'一名 45 kg 的學生站在一輛靜止的 15 kg 手推車上，然後以 2.0 %s 水平向前跳離手推車。忽略摩擦，手推車的速率是多少？' % U,
    r'A student of mass 45 kg stands on a stationary trolley of mass 15 kg and then jumps horizontally forwards off the trolley at 2.0 %s. Neglecting friction, what is the speed of the trolley?' % U,
    ms(vt_, 2), [ms(mt_ * vp_ / mp_, 2), ms(mp_ * vp_ / (mp_ + mt_), 2), ms(vp_, 2)],
    r'$0=(45)(2.0)-(15)v$，$v=\dfrac{90}{15}=%s$ %s（向後）。@1：質量比倒轉；@2：把總質量 60 kg 當作手推車的質量；@3：誤以為速率相同。' % (sf(vt_, 2), U),
    r'$0=(45)(2.0)-(15)v$, $v=\dfrac{90}{15}=%s$ %s (backwards). @1: mass ratio inverted; @2: the total mass 60 kg used for the trolley; @3: the speeds wrongly taken as equal.' % (sf(vt_, 2), U)))

# E19 中：太空人擲工具
ma_, mt2, vt2, dist = 90, 3.0, 6.0, 12
va_ = mt2 * vt2 / ma_
t_ = dist / va_
Q.append(mc(2,
    r'一名太空人（連太空衣共 90 kg）在太空站外，相對太空站靜止，與太空站相距 12 m。他手持一件 3.0 kg 的工具（不包括在 90 kg 內），並把工具以 6.0 %s 向遠離太空站的方向擲出。太空人需要多少時間才到達太空站？' % U,
    r'An astronaut (90 kg including the spacesuit) is outside a space station, at rest relative to the station and 12 m from it. He holds a 3.0 kg tool (not included in the 90 kg) and throws it at 6.0 %s directly away from the station. How long does the astronaut take to reach the station?' % U,
    sf(t_, 2) + ' s', [sf(dist / (mt2 * vt2 / (ma_ + mt2)), 2) + ' s', sf(dist / vt2, 2) + ' s', sf(dist * va_, 2) + ' s'],
    r'$0=(3.0)(6.0)-(90)v$，$v=%s$ %s（向太空站）；$t=\dfrac{12}{%s}=%s$ s。@1：反衝質量誤用 93 kg；@2：誤用工具的速率；@3：把距離乘以速率。' % (sf(va_, 2), U, sf(va_, 2), sf(t_, 2)),
    r'$0=(3.0)(6.0)-(90)v$, $v=%s$ %s (towards the station); $t=\dfrac{12}{%s}=%s$ s. @1: 93 kg wrongly used as the recoiling mass; @2: the speed of the tool used; @3: distance multiplied by speed.' % (sf(va_, 2), U, sf(va_, 2), sf(t_, 2))))

# E20 中：機關槍的平均反衝力
n_, mb2, vb2 = 12, 0.010, 550
F_ = n_ * mb2 * vb2
Q.append(mc(2,
    r'一支機關槍每秒射出 12 顆子彈，每顆子彈的質量為 10 g，離開槍口時的速率為 550 %s。射擊者須施加多大的平均力才能使槍保持不動？' % U,
    r'A machine gun fires 12 bullets per second. Each bullet has a mass of 10 g and leaves the muzzle at 550 %s. What average force must the shooter exert to keep the gun stationary?' % U,
    sf(F_, 2) + ' N', [sf(mb2 * vb2, 2) + ' N', sf(mb2 * vb2 / n_, 2) + ' N', r'$%s$ N' % sci(F_ * 1000, 2)],
    r'每秒子彈獲得的動量 $=12\times(0.010)(550)=%s$ %s，$F=\dfrac{\Delta p}{\Delta t}=\dfrac{%s}{1}=%s$ N。@1：只計一顆子彈；@2：把一顆子彈的動量除以 12 而不是乘以 12；@3：10 g 沒有換算成 kg。' % (sf(F_, 2), PU, sf(F_, 2), sf(F_, 2)),
    r'Momentum given to the bullets per second $=12\times(0.010)(550)=%s$ %s, so $F=\dfrac{\Delta p}{\Delta t}=\dfrac{%s}{1}=%s$ N. @1: only one bullet counted; @2: one bullet’s momentum divided by 12 instead of multiplied; @3: 10 g not converted into kg.' % (sf(F_, 2), PU, sf(F_, 2), sf(F_, 2))))

# E21 中：在船上行走
mw, mbo, vw = 60, 240, 1.5
vbo = mw * vw / mbo
Q.append(mc(2,
    r'一名 60 kg 的人站在一艘靜止的 240 kg 小船的一端。他開始以 1.5 %s（相對於岸）向船的另一端行走。忽略水的阻力，他行走時小船的速度是多少？' % U,
    r'A 60 kg man stands at one end of a stationary boat of mass 240 kg. He starts walking towards the other end at 1.5 %s (relative to the shore). Neglecting water resistance, what is the velocity of the boat while he walks?' % U,
    dirs(vbo, 3, '與人行走的方向相反', 'opposite to the man’s direction of walking'),
    [dirs(mw * vw / (mw + mbo), 3, '與人行走的方向相反', 'opposite to the man’s direction of walking'),
     dirs(vbo, 3, '與人行走的方向相同', 'in the same direction as the man walks'),
     dirs(mbo * vw / mw, 3, '與人行走的方向相反', 'opposite to the man’s direction of walking')],
    r'人和船的總動量保持為零：$0=(60)(1.5)-(240)v$，$v=%s$ %s，方向與人相反。@1：把人和船的總質量 300 kg 當作船的質量；@2：方向錯誤；@3：質量比倒轉。' % (sf(vbo, 3), U),
    r'The total momentum of man and boat stays zero: $0=(60)(1.5)-(240)v$, $v=%s$ %s, opposite to the man. @1: the total mass 300 kg used for the boat; @2: wrong direction; @3: mass ratio inverted.' % (sf(vbo, 3), U)))

# E22 中：判斷題（較重的槍）
Q.append(mc(2,
    r'兩支槍以相同速率射出相同的子彈，其中一支槍的質量較大。與較輕的槍比較，較重的槍在射擊後一刻的\\(1) 反衝動量大小相同。\\(2) 反衝速率較小。\\(3) 反衝動能相同。\\以上哪些敘述正確？',
    r'Two guns fire identical bullets at the same speed. One gun has a larger mass. Compared with the lighter gun, just after firing the heavier gun has\\(1) the same magnitude of recoil momentum.\\(2) a smaller recoil speed.\\(3) the same recoil kinetic energy.\\Which of the above statements are correct?',
    st('12'), [st('2'), st('13'), st('123')],
    r'槍的反衝動量大小等於子彈的動量，兩者相同，(1) 正確。$V=\dfrac{p}{M}$，$M$ 較大則 $V$ 較小，(2) 正確。$\mathrm{KE}=\dfrac{p^2}{2M}$，$M$ 較大則反衝動能較小，(3) 錯誤。',
    r'The recoil momentum equals the bullet’s momentum, which is the same, so (1) is correct. $V=\dfrac{p}{M}$: larger $M$ gives smaller $V$, so (2) is correct. $\mathrm{KE}=\dfrac{p^2}{2M}$: larger $M$ gives smaller recoil KE, so (3) is wrong.'))

# E23 難：移動中分離，求釋放的能量
M0, u, mr, mf = 6.0, 2.0, 2.0, 4.0
vf = M0 * u / mf
dE = KE(mf, vf) - KE(M0, u)
Q.append(mc(3,
    r'一輛 6.0 kg 的小車以 2.0 %s 在光滑路軌上移動。車上的爆炸螺栓把小車分成前後兩部分：後部（2.0 kg）分離後立即靜止，前部（4.0 kg）繼續向前移動。分離過程中有多少能量轉為動能？' % U,
    r'A 6.0 kg trolley moves at 2.0 %s on a smooth track. An explosive bolt splits it into a front part and a rear part. The rear part (2.0 kg) comes to rest immediately after the separation and the front part (4.0 kg) continues forwards. How much energy is converted into kinetic energy in the separation?' % U,
    sf(dE, 2) + ' J', [sf(KE(mf, vf), 2) + ' J', sf(KE(M0, u), 2) + ' J', '0 J'],
    r'$(6.0)(2.0)=(4.0)v$，$v=%s$ %s。分離前動能 $=\frac{1}{2}(6.0)(2.0)^2=%s$ J；分離後 $=\frac{1}{2}(4.0)(%s)^2=%s$ J；增加 $%s$ J。@1：只計分離後的動能；@2：只計分離前的動能；@3：誤以為動量守恆即動能守恆。' % (sf(vf, 2), U, sf(KE(M0, u), 2), sf(vf, 2), sf(KE(mf, vf), 2), sf(dE, 2)),
    r'$(6.0)(2.0)=(4.0)v$, $v=%s$ %s. KE before $=\frac{1}{2}(6.0)(2.0)^2=%s$ J; KE after $=\frac{1}{2}(4.0)(%s)^2=%s$ J; increase $=%s$ J. @1: only the KE after; @2: only the KE before; @3: momentum conservation wrongly taken to imply KE conservation.' % (sf(vf, 2), U, sf(KE(M0, u), 2), sf(vf, 2), sf(KE(mf, vf), 2), sf(dE, 2))))

# E24 難：粗糙地面上滑行距離之比
Q.append(mc(3,
    r'兩塊以相同物料造成的木塊 X（2.0 kg）和 Y（3.0 kg）靜止在同一粗糙水平地面上，中間夾着一條壓縮了的輕彈簧。彈簧被釋放後，兩木塊向相反方向滑行，直至停下。假設彈開過程極短，而且兩木塊與地面之間的摩擦力都與木塊的重量成正比（比例常數相同）。X 與 Y 滑行距離之比 $s_X:s_Y$ 是多少？',
    r'Two blocks X (2.0 kg) and Y (3.0 kg) made of the same material are at rest on the same rough horizontal floor with a compressed light spring between them. After the spring is released, the blocks slide in opposite directions until they stop. Assume the release takes a very short time and the friction on each block is proportional to its weight (same constant of proportionality). What is the ratio of the sliding distances $s_X:s_Y$?',
    '2.25 : 1', ['1.50 : 1', '0.667 : 1', '0.444 : 1'],
    r'彈開後 $v_X:v_Y=m_Y:m_X=3:2$。摩擦力與重量成正比，所以兩木塊的減速度 $a=\dfrac{f}{m}$ 相同。由 $v^2=2as$，$s\propto v^2$：$s_X:s_Y=(3/2)^2=2.25:1$。@1：誤以為 $s\propto v$；@2：用了質量比；@3：比例倒轉並用了平方。',
    r'After release $v_X:v_Y=m_Y:m_X=3:2$. Friction is proportional to weight, so both blocks have the same deceleration $a=\dfrac{f}{m}$. From $v^2=2as$, $s\propto v^2$: $s_X:s_Y=(3/2)^2=2.25:1$. @1: $s\propto v$ wrongly assumed; @2: the mass ratio used; @3: inverted ratio squared.'))

# E25 中：煙花在最高點分成兩半
u = 12
Q.append(mc(2,
    r'一枚煙花在飛行路徑的最高點以 12 %s 水平移動時爆炸，分成質量相等的兩半。爆炸後一刻，其中一半的速度為零。另一半的速度是多少？' % U,
    r'At the highest point of its path, a firework moving horizontally at 12 %s explodes into two halves of equal mass. Just after the explosion, one half has zero velocity. What is the velocity of the other half?' % U,
    (ms(2 * u, 2) + '，沿原來方向', ms(2 * u, 2) + ' in the original direction'),
    [(ms(u, 2) + '，沿原來方向', ms(u, 2) + ' in the original direction'),
     (ms(u / 2, 2) + '，沿原來方向', ms(u / 2, 2) + ' in the original direction'),
     (ms(u * math.sqrt(2), 2) + '，沿原來方向', ms(u * math.sqrt(2), 2) + ' in the original direction')],
    r'爆炸時間極短，水平方向的總動量守恆：$m(12)=\frac{m}{2}(0)+\frac{m}{2}v$，$v=24$ %s。@1：誤以為速度不變；@2：把速度減半；@3：誤用動能守恆（爆炸中動能增加，不守恆）。' % U,
    r'The explosion is very brief, so the total horizontal momentum is conserved: $m(12)=\frac{m}{2}(0)+\frac{m}{2}v$, $v=24$ %s. @1: velocity wrongly taken as unchanged; @2: velocity halved; @3: KE conservation wrongly used (KE increases in an explosion).' % U))

# E26 難：已知釋放的總動能求速率
mA, mB, Etot = 1.0, 2.0, 54
EA = Etot * mB / (mA + mB)
vA = math.sqrt(2 * EA / mA)
Q.append(mc(3,
    r'一個靜止的 3.0 kg 物體爆炸，分裂成 1.0 kg 和 2.0 kg 兩塊，沿相反方向移動。爆炸使兩塊共獲得 54 J 動能。1.0 kg 的一塊的速率是多少？',
    r'A stationary 3.0 kg object explodes into two pieces of masses 1.0 kg and 2.0 kg which move in opposite directions. The explosion gives the pieces a total kinetic energy of 54 J. What is the speed of the 1.0 kg piece?',
    ms(vA, 3), [ms(math.sqrt(2 * Etot / mA), 3), ms(math.sqrt(EA), 3), ms(vA / 2, 3)],
    r'動量大小相同，動能與質量成反比：$\mathrm{KE}_1=\dfrac{2}{3}\times54=36$ J。$\frac{1}{2}(1.0)v^2=36$，$v=\sqrt{72}=%s$ %s。@1：把全部 54 J 給 1.0 kg 的一塊；@2：漏了 $\frac{1}{2}$；@3：那是 2.0 kg 一塊的速率。' % (sf(vA, 3), U),
    r'Equal momentum magnitudes, so KE is inversely proportional to mass: $\mathrm{KE}_1=\dfrac{2}{3}\times54=36$ J. $\frac{1}{2}(1.0)v^2=36$, $v=\sqrt{72}=%s$ %s. @1: all 54 J given to the 1.0 kg piece; @2: the $\frac{1}{2}$ omitted; @3: that is the speed of the 2.0 kg piece.' % (sf(vA, 3), U)))

# E27 難：在移動手推車上向前擲球
M0, u, mball, vball = 50, 1.0, 2.0, 6.0
v_ = (M0 * u - mball * vball) / (M0 - mball)
Q.append(mc(3,
    r'一名學生站在手推車上，人和車連一個 2.0 kg 的球共 50 kg，以 1.0 %s 在光滑地面上向前移動。學生把球向前擲出，球離手時的速度是 6.0 %s 向前（相對於地面）。擲球後人和車的速度是多少？' % (U, U),
    r'A student stands on a trolley. The student, the trolley and a 2.0 kg ball have a total mass of 50 kg and move forwards at 1.0 %s on a smooth floor. The student throws the ball forwards; it leaves the hand at 6.0 %s forwards (relative to the ground). What is the velocity of the student and trolley after the throw?' % (U, U),
    dirs(v_, 3, '向前', 'forwards'),
    [dirs((M0 * u - mball * vball) / M0, 3, '向前', 'forwards'), dirs((M0 * u + mball * vball) / (M0 - mball), 3, '向前', 'forwards'),
     dirs(mball * vball / (M0 - mball), 3, '向後', 'backwards')],
    r'取向前為正：$(50)(1.0)=(2.0)(6.0)+(48)v$，$v=\dfrac{38}{48}=%s$ %s，向前。@1：擲球後仍用 50 kg；@2：把球的動量加而不是減；@3：漏了原本的動量，當作由靜止擲出。' % (sf(v_, 3), U),
    r'Take forwards as positive: $(50)(1.0)=(2.0)(6.0)+(48)v$, $v=\dfrac{38}{48}=%s$ %s, forwards. @1: 50 kg still used after the throw; @2: the ball’s momentum added instead of subtracted; @3: initial momentum ignored, as if thrown from rest.' % (sf(v_, 3), U)))

# E28 難：裝有槍的移動小車向前射擊
M0, u, mb3, vb3 = 25, 0.40, 0.030, 500
v_ = (M0 * u - mb3 * vb3) / (M0 - mb3)
Q.append(mc(3,
    r'一輛裝有玩具槍的小車（總質量 25 kg）以 0.40 %s 在光滑路軌上向前移動。槍向前射出一顆 30 g 的彈丸，彈丸的速度是 500 %s 向前（相對於地面）。射擊後小車（連槍）的速度是多少？' % (U, U),
    r'A trolley carrying a toy gun (total mass 25 kg) moves forwards at 0.40 %s on a smooth track. The gun fires a 30 g pellet forwards at 500 %s (relative to the ground). What is the velocity of the trolley (with the gun) after firing?' % (U, U),
    dirs(-v_, 3, '向後', 'backwards'),
    [dirs((M0 * u + mb3 * vb3) / M0, 3, '向前', 'forwards'), dirs(mb3 * vb3 / M0, 3, '向後', 'backwards'), dirs(-v_, 3, '向前', 'forwards')],
    r'取向前為正：$(25)(0.40)=(0.030)(500)+(24.97)v$，$10=15+24.97v$，$v=%s$ %s，負號表示向後。@1：把彈丸的動量加而不是減；@2：漏了小車原本的動量；@3：漏了負號，方向錯誤。' % (sf(v_, 3), U),
    r'Take forwards as positive: $(25)(0.40)=(0.030)(500)+(24.97)v$, $10=15+24.97v$, $v=%s$ %s; the negative sign means backwards. @1: the pellet’s momentum added instead of subtracted; @2: the trolley’s initial momentum ignored; @3: the negative sign missed, so the direction is wrong.' % (sf(v_, 3), U)))
assert sf(-v_, 3) == '0.200'

# E29 中：為何爆炸中動量守恆
Q.append(mc(2,
    r'爆炸時碎片之間有很大的作用力，但系統的總動量仍然守恆。下列哪一項是最好的解釋？',
    r'Very large forces act between the pieces in an explosion, yet the total momentum of the system is conserved. Which of the following is the best explanation?',
    ('碎片之間的力是內力，根據牛頓第三定律大小相等、方向相反，而且作用時間相同，所以對系統的總衝量為零', 'The forces between the pieces are internal forces; by Newton’s third law they are equal and opposite and act for the same time, so the total impulse on the system is zero'),
    [('爆炸時間極短，所以碎片之間的力很小', 'The explosion lasts a very short time, so the forces between the pieces are small'),
     ('爆炸釋放的能量全部變成動能，所以動量守恆', 'All the energy released becomes kinetic energy, so momentum is conserved'),
     ('碎片的質量在爆炸期間保持不變', 'The masses of the pieces do not change during the explosion')],
    r'內力成對出現，大小相等、方向相反、作用時間相同，對各碎片的衝量互相抵消，總動量不變。@1：爆炸力其實很大；@2：能量轉換與動量守恆無關，而且部分能量變成聲能和內能；@3：質量不變不足以保證動量守恆。',
    r'Internal forces occur in pairs that are equal, opposite and act for the same time, so their impulses on the pieces cancel and the total momentum is unchanged. @1: the forces are in fact very large; @2: energy conversion is not the reason, and some energy becomes sound and internal energy; @3: constant mass alone does not guarantee momentum conservation.'))

# E30 中：由一塊的動能求總動能
EA_, rA, rB = 12, 1, 3
EB_ = EA_ * rA / rB
Q.append(mc(2,
    r'一個靜止的物體爆炸，分裂成 A 和 B 兩塊，質量之比 $m_A:m_B=1:3$。爆炸後一刻 A 的動能是 12 J。爆炸使兩塊共獲得多少動能？',
    r'A stationary object explodes into two pieces A and B with mass ratio $m_A:m_B=1:3$. Just after the explosion, the kinetic energy of A is 12 J. What is the total kinetic energy given to the two pieces?',
    sf(EA_ + EB_, 2) + ' J', [sf(EA_ + EA_ * 3, 2) + ' J', sf(2 * EA_, 2) + ' J', sf(EB_, 2) + ' J'],
    r'動量大小相同，$\mathrm{KE}\propto\dfrac{1}{m}$：$\mathrm{KE}_B=12\times\dfrac{1}{3}=4.0$ J，總動能 $=12+4.0=16$ J。@1：比例倒轉，以為 B 的動能是 36 J；@2：誤以為兩塊動能相等；@3：只計 B 的動能。',
    r'Equal momentum magnitudes, $\mathrm{KE}\propto\dfrac{1}{m}$: $\mathrm{KE}_B=12\times\dfrac{1}{3}=4.0$ J, total KE $=12+4.0=16$ J. @1: ratio inverted, giving 36 J for B; @2: KEs wrongly taken as equal; @3: only the KE of B.'))

# E31 難：一起移動的兩車彈開後一車停下
mf, mr, u = 1.0, 2.0, 0.30
vf = (mf + mr) * u / mf
Q.append(mc(3,
    r'小車 F（1.0 kg）在前、小車 R（2.0 kg）在後，兩車之間夾着一條壓縮了的彈簧，用細線綁着，一起以 0.30 %s 在光滑路軌上向前移動。細線被燒斷後，R 立即停下。F 的速率變為多少？' % U,
    r'Trolley F (1.0 kg) is in front of trolley R (2.0 kg). A compressed spring is held between them by a thread, and the two trolleys move forwards together at 0.30 %s on a smooth track. The thread is burnt and R stops immediately. What is the new speed of F?' % U,
    ms(vf, 2), [ms(mr * u / mf, 2), ms(u, 2), ms(vf / mr, 2)],
    r'$(1.0+2.0)(0.30)=(2.0)(0)+(1.0)v$，$v=%s$ %s。@1：只把 R 的動量轉給 F，漏了 F 原有的動量；@2：誤以為 F 的速率不變；@3：把總動量除以 R 的質量。' % (sf(vf, 2), U),
    r'$(1.0+2.0)(0.30)=(2.0)(0)+(1.0)v$, $v=%s$ %s. @1: only R’s momentum transferred to F, ignoring F’s own momentum; @2: F’s speed wrongly taken as unchanged; @3: total momentum divided by the mass of R.' % (sf(vf, 2), U)))

# E32 中：判斷題（增大反衝速率）
Q.append(mc(2,
    r'一名學生站在靜止於光滑地面上的滑板上，把一個實心球水平向前擲出，學生和滑板向後移動。下列哪些改變（其他條件不變）會令學生和滑板的反衝速率增大？\\(1) 改擲一個較重的球，離手速率相同\\(2) 以較大的速率擲出同一個球\\(3) 學生背着一個較重的背囊擲同一個球，離手速率相同',
    r'A student standing on a skateboard at rest on a smooth floor throws a medicine ball horizontally forwards, and the student and skateboard move backwards. Which of the following changes (other conditions unchanged) would increase the recoil speed of the student and skateboard?\\(1) throwing a heavier ball at the same speed\\(2) throwing the same ball at a higher speed\\(3) throwing the same ball at the same speed while carrying a heavier backpack',
    st('12'), [st('1'), st('2'), st('123')],
    r'$V=\dfrac{mv}{M}$。(1)、(2) 都令球的動量 $mv$ 增大，所以 $V$ 增大。(3) 令反衝質量 $M$ 增大，$V$ 減小。',
    r'$V=\dfrac{mv}{M}$. (1) and (2) both increase the ball’s momentum $mv$, so $V$ increases. (3) increases the recoiling mass $M$, so $V$ decreases.'))

# E33 中：肩膀承受的平均力
M, m, v, dt = 4.5, 0.020, 360, 0.050
V = m * v / M
F_ = M * V / dt
Q.append(mc(2,
    r'一支 4.5 kg 的步槍射出一顆 20 g 的子彈，子彈速率為 360 %s。步槍反衝後，射擊者的肩膀在 0.050 s 內使步槍停下。肩膀對步槍的平均力是多少？' % U,
    r'A 4.5 kg rifle fires a 20 g bullet at 360 %s. After recoiling, the rifle is brought to rest by the shooter’s shoulder in 0.050 s. What is the average force exerted by the shoulder on the rifle?' % U,
    sf(F_, 3) + ' N', [sf(V / dt, 2) + ' N', sf(M * V, 2) + ' N', r'$%s$ N' % sci(F_ * 1000, 3)],
    r'反衝動量 $=(0.020)(360)=7.2$ %s（$V=%s$ %s）。$F=\dfrac{\Delta p}{\Delta t}=\dfrac{7.2}{0.050}=%s$ N。@1：只用速度變化除以時間，漏了質量；@2：那是衝量（動量改變），不是力；@3：20 g 沒有換算成 kg。' % (PU, sf(V, 2), U, sf(F_, 3)),
    r'Recoil momentum $=(0.020)(360)=7.2$ %s ($V=%s$ %s). $F=\dfrac{\Delta p}{\Delta t}=\dfrac{7.2}{0.050}=%s$ N. @1: change in velocity divided by time, mass omitted; @2: that is the impulse (change in momentum), not the force; @3: 20 g not converted into kg.' % (PU, sf(V, 2), U, sf(F_, 3))))

# =====================================================================
# 彈性與非彈性碰撞：MC（17）
# =====================================================================
T = 'coll'

# C1 易：彈性碰撞的定義
Q.append(mc(1,
    r'下列哪一項只在彈性碰撞中成立，而在非彈性碰撞中不一定成立？',
    r'Which of the following is true for an elastic collision but not necessarily for an inelastic collision?',
    ('碰撞後的總動能等於碰撞前的總動能', 'The total kinetic energy after the collision equals that before the collision'),
    [('碰撞後的總動量等於碰撞前的總動量', 'The total momentum after the collision equals that before the collision'),
     ('兩個物體在碰撞後分開', 'The two objects separate after the collision'),
     ('碰撞前後的總能量不變', 'The total energy is the same before and after the collision')],
    r'彈性碰撞的定義是總動能守恆。@1：無外力時所有碰撞的總動量都守恆；@2：非彈性碰撞中物體亦可以分開；@3：所有碰撞的總能量都守恆（只是部分動能轉為其他形式）。',
    r'An elastic collision is defined as one in which the total KE is conserved. @1: total momentum is conserved in all collisions with no external force; @2: objects may also separate in an inelastic collision; @3: total energy is conserved in every collision (some KE just changes into other forms).'))

# C2 易：完全非彈性碰撞
Q.append(mc(1,
    r'下列哪一項描述完全非彈性碰撞？',
    r'Which of the following describes a perfectly inelastic collision?',
    ('兩個物體碰撞後黏在一起，以相同速度移動', 'The two objects stick together after the collision and move with a common velocity'),
    [('碰撞前後的總動能保持不變', 'The total kinetic energy is unchanged in the collision'),
     ('兩個物體碰撞後一定都停下來', 'Both objects must come to rest after the collision'),
     ('碰撞前後的總動量不守恆', 'The total momentum is not conserved in the collision')],
    r'完全非彈性碰撞中兩物體黏在一起，有共同速度，動能損失最多。@1：那是彈性碰撞；@2：只有總動量為零時才會一起停下；@3：無外力時總動量必定守恆。',
    r'In a perfectly inelastic collision the objects stick together with a common velocity and the loss of KE is the greatest possible. @1: that describes an elastic collision; @2: they stop only if the total momentum is zero; @3: total momentum is always conserved when there is no external force.'))

# C3 易：損失的動能去向
Q.append(mc(1,
    r'兩輛小車在水平路軌上相撞並黏在一起，總動能減少了。損失的動能可能轉為下列哪些形式的能量？\\(1) 小車的內能\\(2) 聲能\\(3) 小車的重力勢能',
    r'Two trolleys collide on a horizontal track and stick together, and the total kinetic energy decreases. Into which of the following forms of energy might the lost kinetic energy be converted?\\(1) internal energy of the trolleys\\(2) sound energy\\(3) gravitational potential energy of the trolleys',
    st('12'), [st('1'), st('2'), st('123')],
    r'損失的動能主要轉為內能（溫度上升、變形）和聲能。路軌水平，小車高度不變，重力勢能不變，所以 (3) 錯誤。',
    r'The lost KE mainly becomes internal energy (temperature rise, deformation) and sound. The track is horizontal so the height and hence the GPE do not change; (3) is wrong.'))

# C4 易：數據表判斷彈性（圖）
mA, uA, vA, mB, uB, vB = 2.0, 3.0, 1.0, 1.0, 0.0, 4.0
K0, K1 = KE(mA, uA) + KE(mB, uB), KE(mA, vA) + KE(mB, vB)
assert abs(mA * uA - (mA * vA + mB * vB)) < 1e-9 and abs(K0 - K1) < 1e-9


def tab_c4(L):
    if L == 'zh':
        rows = [('小車', ['A', 'B']), ('質量 / kg', ['5.0', '3.0']), ('碰撞前速度 / %s' % U, ['4.0', '0']), ('碰撞後速度 / %s' % U, ['1.0', '5.0'])]
    else:
        rows = [('trolley', ['A', 'B']), ('mass / kg', ['5.0', '3.0']), ('velocity before / %s' % U, ['4.0', '0']), ('velocity after / %s' % U, ['1.0', '5.0'])]
    return table(rows, hw=4.4)


assert abs(5.0 * 4.0 - (5.0 * 1.0 + 3.0 * 5.0)) < 1e-9 and abs(KE(5.0, 4.0) - KE(5.0, 1.0) - KE(3.0, 5.0)) < 1e-9
Q.append(mc(1,
    r'一架裝了彈簧緩衝器的小車 A 在光滑路軌上撞向靜止的小車 B，碰撞後兩車沿同一直線向右移動。下表列出兩車碰撞前後的數據（向右為正）。下列哪一項正確？',
    r'Trolley A, fitted with a spring buffer, collides with stationary trolley B on a smooth track; after the collision both move along the same straight line to the right. The table shows data before and after the collision (rightwards positive). Which of the following is correct?',
    ('碰撞是彈性的，因為總動能保持不變', 'The collision is elastic because the total KE is unchanged'),
    [('碰撞是非彈性的，因為 A 的速率減少了', 'The collision is inelastic because the speed of A decreases'),
     ('碰撞是彈性的，因為總動量保持不變', 'The collision is elastic because the total momentum is unchanged'),
     ('碰撞是非彈性的，因為總動能減少了', 'The collision is inelastic because the total KE decreases')],
    r'碰撞前總動能 $=\frac{1}{2}(5.0)(4.0)^2=40$ J；碰撞後 $=\frac{1}{2}(5.0)(1.0)^2+\frac{1}{2}(3.0)(5.0)^2=2.5+37.5=40$ J，總動能不變，所以是彈性碰撞。@1：單一物體速率改變不能判斷；@2：總動量在任何碰撞都守恆，不能用來判斷；@3：總動能其實沒有減少。',
    r'KE before $=\frac{1}{2}(5.0)(4.0)^2=40$ J; KE after $=\frac{1}{2}(5.0)(1.0)^2+\frac{1}{2}(3.0)(5.0)^2=2.5+37.5=40$ J. The total KE is unchanged, so the collision is elastic. @1: a change in one object’s speed tells us nothing; @2: momentum is conserved in every collision and cannot be used to decide; @3: the total KE does not in fact decrease.',
    **figs(tab_c4)))

# C5 易：球撞地反彈
Q.append(mc(1,
    r'一個球以 5.0 %s 垂直撞向地面，然後以 3.0 %s 反彈。下列哪一項正確？' % (U, U),
    r'A ball hits the ground vertically at 5.0 %s and rebounds at 3.0 %s. Which of the following is correct?' % (U, U),
    ('碰撞是非彈性的，部分動能轉為內能和聲能', 'The collision is inelastic; some KE is converted into internal energy and sound'),
    [('碰撞是彈性的，因為球反彈了', 'The collision is elastic because the ball rebounds'),
     ('碰撞是非彈性的，損失的動能消失了', 'The collision is inelastic; the KE lost is destroyed'),
     ('碰撞是彈性的，因為總動量守恆', 'The collision is elastic because total momentum is conserved')],
    r'反彈速率較小，球的動能減少，所以碰撞是非彈性的；損失的動能轉為球和地面的內能及聲能。@1：反彈不代表動能守恆；@2：能量不會消失，只會轉換形式；@3：動量守恆不能用來判斷碰撞是否彈性。',
    r'The rebound speed is smaller, so the ball loses KE and the collision is inelastic; the lost KE becomes internal energy of the ball and ground, and sound. @1: rebounding does not mean KE is conserved; @2: energy is not destroyed, only converted; @3: momentum conservation cannot decide whether a collision is elastic.'))

# C15 易：最接近彈性
Q.append(mc(1,
    r'下列哪一個碰撞最接近彈性碰撞？',
    r'Which of the following collisions is closest to an elastic collision?',
    ('兩輛裝有磁鐵（同極相對）的小車互相接近，沒有接觸便彈開', 'Two trolleys fitted with magnets (like poles facing) approach each other and bounce apart without touching'),
    [('一團黏土撞向牆壁後黏在牆上', 'A lump of clay hits a wall and sticks to it'),
     ('兩輛裝有魔術貼的小車相撞後黏在一起', 'Two trolleys fitted with Velcro collide and stick together'),
     ('一輛汽車撞向大樹，車頭凹陷', 'A car crashes into a tree and its front is crumpled')],
    r'磁鐵互相排斥時，動能先轉為磁勢能，再幾乎全部轉回動能，沒有接觸、變形或發聲，所以最接近彈性。其餘三個都有永久變形或黏在一起，損失大量動能。',
    r'When the magnets repel, KE is stored as magnetic potential energy and then almost all converted back into KE; there is no contact, deformation or sound, so it is closest to elastic. The other three involve permanent deformation or sticking together, losing much KE.'))

# C6 中：黏合後損失的動能
mA, uA, mB = 1.5, 2.0, 0.50
v = mA * uA / (mA + mB)
K0, K1 = KE(mA, uA), KE(mA + mB, v)
Q.append(mc(2,
    r'一輛 1.5 kg 的小車以 2.0 %s 撞向一輛靜止的 0.50 kg 小車，兩車黏在一起。碰撞中損失了多少動能？' % U,
    r'A 1.5 kg trolley moving at 2.0 %s collides with a stationary 0.50 kg trolley and they stick together. How much kinetic energy is lost in the collision?' % U,
    sf(K0 - K1, 2) + ' J', [sf(K1, 3) + ' J', sf(K0, 2) + ' J', '0 J'],
    r'$v=\dfrac{(1.5)(2.0)}{2.0}=%s$ %s。損失 $=\frac{1}{2}(1.5)(2.0)^2-\frac{1}{2}(2.0)(%s)^2=%s-%s=%s$ J。@1：那是碰撞後的動能；@2：那是碰撞前的動能；@3：誤以為動量守恆即動能守恆。' % (sf(v, 2), U, sf(v, 2), sf(K0, 2), sf(K1, 3), sf(K0 - K1, 2)),
    r'$v=\dfrac{(1.5)(2.0)}{2.0}=%s$ %s. Loss $=\frac{1}{2}(1.5)(2.0)^2-\frac{1}{2}(2.0)(%s)^2=%s-%s=%s$ J. @1: that is the KE after; @2: that is the KE before; @3: momentum conservation wrongly taken to imply KE conservation.' % (sf(v, 2), U, sf(v, 2), sf(K0, 2), sf(K1, 3), sf(K0 - K1, 2))))

# C7 中：相同質量黏合，損失比例
Q.append(mc(2,
    r'一輛小車以速率 $u$ 撞向另一輛質量相同、靜止的小車，兩車黏在一起。碰撞中損失的動能佔原來總動能的比例是多少？',
    r'A trolley moving at speed $u$ collides with an identical stationary trolley and they stick together. What fraction of the original total kinetic energy is lost?',
    r'$\dfrac{1}{2}$', [r'$\dfrac{1}{4}$', r'$\dfrac{3}{4}$', '0'],
    r'$mu=2mv$，$v=\dfrac{u}{2}$。碰撞後動能 $=\frac{1}{2}(2m)\left(\dfrac{u}{2}\right)^2=\frac{1}{4}mu^2$，是原來 $\frac{1}{2}mu^2$ 的一半，所以損失 $\frac{1}{2}$。@1：把碰撞後動能 $\frac{1}{4}mu^2$ 中的 $\frac{1}{4}$ 誤當作損失的比例；@2：只把速度減半而漏了質量加倍（以為動能只剩 $\frac{1}{4}$）；@3：誤以為動能守恆。',
    r'$mu=2mv$, $v=\dfrac{u}{2}$. KE after $=\frac{1}{2}(2m)\left(\dfrac{u}{2}\right)^2=\frac{1}{4}mu^2$, half of the original $\frac{1}{2}mu^2$, so $\frac{1}{2}$ is lost. @1: the $\frac{1}{4}$ in the KE after, $\frac{1}{4}mu^2$, is wrongly taken as the fraction lost; @2: velocity halved but the doubled mass ignored (as if only $\frac{1}{4}$ of the KE remained); @3: KE wrongly assumed conserved.'))

# C8 中：2m 撞 3m 黏合
Q.append(mc(2,
    r'質量為 $2m$ 的物體以速率 $u$ 撞向質量為 $3m$ 的靜止物體，兩者黏在一起。碰撞中損失的動能佔原來動能的比例是多少？',
    r'An object of mass $2m$ moving at speed $u$ collides with a stationary object of mass $3m$ and they stick together. What fraction of the original kinetic energy is lost?',
    r'$\dfrac{3}{5}$', [r'$\dfrac{2}{5}$', r'$\dfrac{1}{2}$', r'$\dfrac{21}{25}$'],
    r'$2mu=5mv$，$v=\dfrac{2u}{5}$。碰撞前動能 $=\frac{1}{2}(2m)u^2=mu^2$；碰撞後動能 $=\frac{1}{2}(5m)\left(\dfrac{2u}{5}\right)^2=\dfrac{2}{5}mu^2$，所以損失 $\dfrac{3}{5}$。@1：那是餘下的比例；@2：誤用相同質量的結果；@3：計碰撞後動能時漏了質量變為 $5m$。',
    r'$2mu=5mv$, $v=\dfrac{2u}{5}$. KE before $=\frac{1}{2}(2m)u^2=mu^2$; KE after $=\frac{1}{2}(5m)\left(\dfrac{2u}{5}\right)^2=\dfrac{2}{5}mu^2$, so $\dfrac{3}{5}$ is lost. @1: that is the fraction remaining; @2: the result for equal masses used; @3: the combined mass $5m$ forgotten in the KE after.'))

# C9 中：迎面相撞黏合
mA, uA, mB, uB = 2.0, 4.0, 3.0, -2.0
v = (mA * uA + mB * uB) / (mA + mB)
Q.append(mc(2,
    r'A（2.0 kg）以 4.0 %s 向右移動，B（3.0 kg）以 2.0 %s 向左移動，兩者迎面相撞後黏在一起。碰撞後的共同速度是多少？' % (U, U),
    r'A (2.0 kg) moves to the right at 4.0 %s and B (3.0 kg) moves to the left at 2.0 %s. They collide head-on and stick together. What is their common velocity after the collision?' % (U, U),
    dirs(v, 2, '向右', 'to the right'),
    [dirs(v, 2, '向左', 'to the left'), dirs((mA * uA - mB * uB) / (mA + mB), 2, '向右', 'to the right'), dirs((mA * uA + mB * uB) / mA, 2, '向右', 'to the right')],
    r'取向右為正：$(2.0)(4.0)+(3.0)(-2.0)=(5.0)v$，$v=+%s$ %s，向右。@1：方向錯誤；@2：漏了 B 速度的負號；@3：碰撞後只用 A 的質量。' % (sf(v, 2), U),
    r'Take rightwards as positive: $(2.0)(4.0)+(3.0)(-2.0)=(5.0)v$, $v=+%s$ %s, to the right. @1: wrong direction; @2: the negative sign of B’s velocity missed; @3: only the mass of A used after the collision.' % (sf(v, 2), U)))


# C10 中：碰撞前後圖，求動能損失
def fig_c10(L):
    def before(L):
        return ground(-0.3, 9.0) + cart(0.5, 1.8, 'A', '0.60 kg') + varrow(2.55, 3.95, 0.56, '5.0 ' + U) + cart(5.4, 1.8, 'B', '0.40 kg') + \
            r'\node[right,font=\footnotesize] at (7.3,1.1) {%s};' % tr(('靜止', 'at rest'), L)
    def after(L):
        return ground(-0.3, 9.0) + cart(1.0, 1.8, 'A') + varrow(3.05, 4.45, 0.56, '2.0 ' + U) + cart(5.4, 1.8, 'B') + varrow(7.45, 8.85, 0.56, '4.5 ' + U)
    return fig_before_after(L, before, after)


mA, uA, mB, vA, vB = 0.60, 5.0, 0.40, 2.0, 4.5
assert abs(mA * uA - (mA * vA + mB * vB)) < 1e-9
K0, K1 = KE(mA, uA), KE(mA, vA) + KE(mB, vB)
Q.append(mc(2,
    r'下圖顯示小車 A 在光滑路軌上撞向靜止的小車 B 前後的情況。碰撞中損失了多少動能？',
    r'The figure shows trolley A colliding with stationary trolley B on a smooth track, before and after the collision. How much kinetic energy is lost in the collision?',
    sf(K0 - K1, 3) + ' J', ['0 J', sf(K1, 3) + ' J', sf(K0, 3) + ' J'],
    r'碰撞前 $=\frac{1}{2}(0.60)(5.0)^2=%s$ J；碰撞後 $=\frac{1}{2}(0.60)(2.0)^2+\frac{1}{2}(0.40)(4.5)^2=%s+%s=%s$ J；損失 $%s$ J。@1：誤以為動量守恆即動能守恆；@2：那是碰撞後的總動能；@3：那是碰撞前的動能。' % (sf(K0, 3), sf(KE(mA, vA), 2), sf(KE(mB, vB), 3), sf(K1, 3), sf(K0 - K1, 3)),
    r'Before $=\frac{1}{2}(0.60)(5.0)^2=%s$ J; after $=\frac{1}{2}(0.60)(2.0)^2+\frac{1}{2}(0.40)(4.5)^2=%s+%s=%s$ J; loss $=%s$ J. @1: momentum conservation wrongly taken to imply KE conservation; @2: that is the total KE after; @3: that is the KE before.' % (sf(K0, 3), sf(KE(mA, vA), 2), sf(KE(mB, vB), 3), sf(K1, 3), sf(K0 - K1, 3)),
    **figs(fig_c10)))

# C11 中：球彈性撞牆
Q.append(mc(2,
    r'一個質量為 $m$ 的球以速率 $u$ 垂直撞向牆壁，並與牆壁發生彈性碰撞。下列哪些敘述正確？\\(1) 球的動能在碰撞前後相同。\\(2) 球的動量在碰撞前後相同。\\(3) 球的動量改變的大小是 $2mu$。',
    r'A ball of mass $m$ hits a wall perpendicularly at speed $u$ and makes an elastic collision with it. Which of the following statements are correct?\\(1) The kinetic energy of the ball is the same before and after the collision.\\(2) The momentum of the ball is the same before and after the collision.\\(3) The magnitude of the change in momentum of the ball is $2mu$.',
    st('13'), [st('1'), st('12'), st('123')],
    r'彈性碰撞：球以相同速率 $u$ 反彈，動能不變，(1) 正確。動量是向量，方向倒轉了，(2) 錯誤。$\Delta p=m(-u)-mu=-2mu$，大小為 $2mu$，(3) 正確。',
    r'Elastic: the ball rebounds at the same speed $u$, so its KE is unchanged; (1) is correct. Momentum is a vector and its direction is reversed; (2) is wrong. $\Delta p=m(-u)-mu=-2mu$, magnitude $2mu$; (3) is correct.'))

# C12 難：哪個結果可能
mA, uA, mB = 0.40, 5.0, 1.2
K0 = KE(mA, uA)
p0 = mA * uA
assert abs(mA * -2.5 + mB * 2.5 - p0) < 1e-9 and abs(KE(mA, 2.5) + KE(mB, 2.5) - K0) < 1e-9
assert abs(mA * 0 + mB * 2.5 - p0) > 0.1 and abs(mA * 1.0 + mB * 3.0 - p0) > 0.1
assert abs(mA * -4.0 + mB * 3.0 - p0) < 1e-9 and KE(mA, 4.0) + KE(mB, 3.0) > K0
Q.append(mc(3,
    r'小車 A（0.40 kg）以 5.0 %s 在光滑路軌上撞向靜止的小車 B（1.2 kg）。取 A 原來的運動方向為正，下列哪一組碰撞後的速度 $(v_A,\ v_B)$ 是可能的？' % U,
    r'Trolley A (0.40 kg) moving at 5.0 %s on a smooth track collides with stationary trolley B (1.2 kg). Taking A’s original direction of motion as positive, which of the following pairs of velocities $(v_A,\ v_B)$ after the collision is possible?' % U,
    r'$(-2.5,\ 2.5)$ %s' % U, [r'$(0,\ 2.5)$ %s' % U, r'$(-4.0,\ 3.0)$ %s' % U, r'$(1.0,\ 3.0)$ %s' % U],
    r'碰撞前：$p=0.40\times5.0=2.0$ %s，$\mathrm{KE}=\frac{1}{2}(0.40)(5.0)^2=5.0$ J。@0：$p=-1.0+3.0=2.0$，$\mathrm{KE}=1.25+3.75=5.0$ J，可能（彈性碰撞）。@1：$p=3.0$，動量不守恆；@2：$p=-1.6+3.6=2.0$，但 $\mathrm{KE}=3.2+5.4=8.6$ J，大於碰撞前，不可能；@3：$p=0.40+3.6=4.0$，動量不守恆。' % PU,
    r'Before: $p=0.40\times5.0=2.0$ %s, $\mathrm{KE}=\frac{1}{2}(0.40)(5.0)^2=5.0$ J. @0: $p=-1.0+3.0=2.0$, $\mathrm{KE}=1.25+3.75=5.0$ J, possible (elastic). @1: $p=3.0$, momentum not conserved; @2: $p=-1.6+3.6=2.0$ but $\mathrm{KE}=3.2+5.4=8.6$ J, more than before, impossible; @3: $p=0.40+3.6=4.0$, momentum not conserved.' % PU))

# C13 中：汽車相撞
mA, uA, mB = 1200, 15, 800
v = mA * uA / (mA + mB)
K0, K1 = KE(mA, uA), KE(mA + mB, v)
Q.append(mc(2,
    r'一輛 1200 kg 的汽車以 15 %s 撞向一輛停定的 800 kg 汽車，兩車撞後扣在一起移動。碰撞中損失了多少動能？' % U,
    r'A 1200 kg car moving at 15 %s crashes into a stationary 800 kg car, and the two cars move off locked together. How much kinetic energy is lost in the collision?' % U,
    r'$%s$ J' % sci(K0 - K1, 2), [r'$%s$ J' % sci(K1, 2), r'$%s$ J' % sci(K0, 3), '0 J'],
    r'$v=\dfrac{(1200)(15)}{2000}=%s$ %s。損失 $=\frac{1}{2}(1200)(15)^2-\frac{1}{2}(2000)(%s)^2=%s-%s=%s$ J。@1：那是碰撞後的動能；@2：那是碰撞前的動能；@3：誤以為動能守恆。' % (sf(v, 2), U, sf(v, 2), sci(K0, 3), sci(K1, 2), sci(K0 - K1, 2)),
    r'$v=\dfrac{(1200)(15)}{2000}=%s$ %s. Loss $=\frac{1}{2}(1200)(15)^2-\frac{1}{2}(2000)(%s)^2=%s-%s=%s$ J. @1: that is the KE after; @2: that is the KE before; @3: KE wrongly assumed conserved.' % (sf(v, 2), U, sf(v, 2), sci(K0, 3), sci(K1, 2), sci(K0 - K1, 2))))

# C14 難：相同質量彈性正碰
Q.append(mc(3,
    r'球 A（0.20 kg）以 3.0 %s 在光滑水平面上與一個相同的靜止球 B 發生正面彈性碰撞。碰撞後兩球的速度是多少？（取 A 原來的運動方向為正）' % U,
    r'Ball A (0.20 kg) moving at 3.0 %s on a smooth horizontal surface makes a head-on elastic collision with an identical stationary ball B. What are the velocities of the balls after the collision? (Take A’s original direction as positive.)' % U,
    (r'A：0；B：$+3.0$ %s' % U, r'A: 0; B: $+3.0$ %s' % U),
    [(r'A：$+1.5$ %s；B：$+1.5$ %s' % (U, U), r'A: $+1.5$ %s; B: $+1.5$ %s' % (U, U)),
     (r'A：$-3.0$ %s；B：0' % U, r'A: $-3.0$ %s; B: 0' % U),
     (r'A：$+1.0$ %s；B：$+2.0$ %s' % (U, U), r'A: $+1.0$ %s; B: $+2.0$ %s' % (U, U))],
    r'須同時滿足動量守恆（$v_A+v_B=3.0$）和動能守恆（$v_A^2+v_B^2=9.0$）。@0：$0+3.0=3.0$，$0+9.0=9.0$ ✓。@1：動量守恆，但 $1.5^2+1.5^2=4.5\neq9.0$，動能減少（那是黏合時的結果）；@2：動量變為 $-0.60$ %s，不守恆；@3：動量守恆，但 $1.0+4.0=5.0\neq9.0$，動能減少。' % PU,
    r'Both momentum ($v_A+v_B=3.0$) and KE ($v_A^2+v_B^2=9.0$) must be conserved. @0: $0+3.0=3.0$, $0+9.0=9.0$ ✓. @1: momentum conserved but $1.5^2+1.5^2=4.5\neq9.0$, KE lost (that is the sticking case); @2: momentum becomes $-0.60$ %s, not conserved; @3: momentum conserved but $1.0+4.0=5.0\neq9.0$, KE lost.' % PU))

# C16 中：子彈嵌入木塊
mb4, vb4, Mb = 0.020, 300, 2.0
v = mb4 * vb4 / (mb4 + Mb)
K0, K1 = KE(mb4, vb4), KE(mb4 + Mb, v)
Q.append(mc(2,
    r'一顆 20 g 的子彈以 300 %s 水平射入一塊放在光滑水平面上的靜止木塊（2.0 kg），並留在木塊內。碰撞中有多少動能轉為其他形式的能量？' % U,
    r'A 20 g bullet travelling horizontally at 300 %s hits a stationary 2.0 kg wooden block on a smooth horizontal surface and becomes embedded in it. How much kinetic energy is converted into other forms in the collision?' % U,
    sf(K0 - K1, 3) + ' J', [sf(K1, 3) + ' J', sf(K0, 3) + ' J', sf(K0 / 2, 3) + ' J'],
    r'$v=\dfrac{(0.020)(300)}{2.02}=%s$ %s。碰撞前 $=\frac{1}{2}(0.020)(300)^2=%s$ J；碰撞後 $=\frac{1}{2}(2.02)(%s)^2=%s$ J；轉換了 $%s$ J（約 99%%）。@1：那是碰撞後的動能；@2：那是子彈原有的動能；@3：誤以為損失一半。' % (sf(v, 3), U, sf(K0, 3), sf(v, 3), sf(K1, 3), sf(K0 - K1, 3)),
    r'$v=\dfrac{(0.020)(300)}{2.02}=%s$ %s. KE before $=\frac{1}{2}(0.020)(300)^2=%s$ J; KE after $=\frac{1}{2}(2.02)(%s)^2=%s$ J; converted: $%s$ J (about 99%%). @1: that is the KE after; @2: that is the bullet’s original KE; @3: half wrongly assumed lost.' % (sf(v, 3), U, sf(K0, 3), sf(v, 3), sf(K1, 3), sf(K0 - K1, 3))))

# C17 難：不可能的動能損失
mA, uA, mB = 2.0, 3.0, 1.0
vmax = mA * uA / (mA + mB)
Lmax = KE(mA, uA) - KE(mA + mB, vmax)
Q.append(mc(3,
    r'小車 A（2.0 kg）以 3.0 %s 在光滑路軌上撞向靜止的小車 B（1.0 kg）。下列哪一個數值不可能是碰撞中損失的總動能？' % U,
    r'Trolley A (2.0 kg) moving at 3.0 %s on a smooth track collides with stationary trolley B (1.0 kg). Which of the following cannot be the total kinetic energy lost in the collision?' % U,
    '4.5 J', ['0 J', '1.5 J', sf(Lmax, 2) + ' J'],
    r'兩車黏在一起時損失最多：$v=\dfrac{(2.0)(3.0)}{3.0}=2.0$ %s，損失 $=9.0-\frac{1}{2}(3.0)(2.0)^2=9.0-6.0=3.0$ J。所以損失只可以在 0 至 3.0 J 之間，4.5 J 不可能。@1：彈性碰撞；@2：部分非彈性；@3：完全非彈性。' % U,
    r'The loss is greatest when the trolleys stick together: $v=\dfrac{(2.0)(3.0)}{3.0}=2.0$ %s, loss $=9.0-\frac{1}{2}(3.0)(2.0)^2=9.0-6.0=3.0$ J. So the loss must lie between 0 and 3.0 J; 4.5 J is impossible. @1: elastic; @2: partially inelastic; @3: perfectly inelastic.' % U))
assert abs(Lmax - 3.0) < 1e-9

# =====================================================================
# 爆炸與彈開：SQ（20）
# =====================================================================
T = 'expl'

# SQE1 易（圖）
mA, mB, vB = 0.90, 0.60, 1.5
vA = mB * vB / mA
Ek = KE(mA, vA) + KE(mB, vB)
Q.append(sq(1,
    r'小車 A（0.90 kg）和小車 B（0.60 kg）靜止在光滑的水平路軌上，兩車之間夾着一條被壓縮的輕彈簧（見圖）。彈簧被釋放後，B 以 1.5 %s 向右移動。' % U,
    r'Trolley A (0.90 kg) and trolley B (0.60 kg) are at rest on a smooth horizontal track with a compressed light spring between them (see the figure). After the spring is released, B moves to the right at 1.5 %s.' % U,
    [P(1, 1, r'彈簧釋放前，兩車的總動量是多少？', r'What is the total momentum of the trolleys before the spring is released?',
       r'零 \quad 1A', r'zero \quad 1A', '1A'),
     P(2, 3, r'求 A 的速度。', r'Find the velocity of A.',
       r'$0=(0.90)v_A+(0.60)(1.5)$ \quad 1M\\$v_A=-%s$ %s，即 %s %s 向左 \quad 1A' % (sf(vA, 2), U, sf(vA, 2), U),
       r'$0=(0.90)v_A+(0.60)(1.5)$ \quad 1M\\$v_A=-%s$ %s, i.e. %s %s to the left \quad 1A' % (sf(vA, 2), U, sf(vA, 2), U), '1M+1A'),
     P(2, 3, r'求兩車在彈開後的總動能。', r'Find the total kinetic energy of the trolleys after they move apart.',
       r'$\mathrm{KE}=\frac{1}{2}(0.90)(%s)^2+\frac{1}{2}(0.60)(1.5)^2$ \quad 1M\\$=%s$ J \quad 1A' % (sf(vA, 2), sf(Ek, 3)),
       r'$\mathrm{KE}=\frac{1}{2}(0.90)(%s)^2+\frac{1}{2}(0.60)(1.5)^2$ \quad 1M\\$=%s$ J \quad 1A' % (sf(vA, 2), sf(Ek, 3)), '1M+1A')],
    **figs(fig_spring, 'A', 'B', '0.90 kg', '0.60 kg')))


# SQE2 易（圖）：玩具炮
def fig_toycannon(L):
    b = PIC + ground(-0.5, 7.0)
    b += cart(0.5, 1.8, '', tr(('玩具炮 1.8 kg', 'toy cannon 1.8 kg'), L))
    b += r'\draw[thick,fill=white] (2.3,0.43) rectangle (3.3,0.69);'
    b += r'\fill (4.1,0.56) circle (0.12);'
    b += r'\node[above,inner sep=4pt] at (4.1,0.68) {0.060 kg};'
    b += varrow(4.9, 6.6, 0.56, '12 ' + U)
    return b + END


M, m, v = 1.8, 0.060, 12
V = m * v / M
Q.append(sq(1,
    r'一門 1.8 kg 的玩具炮放在光滑的水平地面上，原本靜止。它把一個 0.060 kg 的小球以 12 %s 水平射出（見圖）。' % U,
    r'A toy cannon of mass 1.8 kg is initially at rest on a smooth horizontal floor. It fires a 0.060 kg ball horizontally at 12 %s (see the figure).' % U,
    [P(2, 3, r'求玩具炮的反衝速度。', r'Find the recoil velocity of the toy cannon.',
       r'$0=(0.060)(12)-(1.8)V$ \quad 1M\\$V=%s$ %s，方向與小球相反 \quad 1A' % (sf(V, 2), U),
       r'$0=(0.060)(12)-(1.8)V$ \quad 1M\\$V=%s$ %s, opposite to the ball \quad 1A' % (sf(V, 2), U), '1M+1A'),
     P(2, 3, r'用動量的概念解釋為何玩具炮會向後移動。', r'Using the idea of momentum, explain why the toy cannon moves backwards.',
       r'射擊前系統的總動量為零，沒有外力作用，總動量守恆 \quad 1\\小球獲得向前的動量，所以玩具炮必須獲得大小相等、向後的動量 \quad 1',
       r'The total momentum before firing is zero; with no external force it is conserved \quad 1\\The ball gains forward momentum, so the cannon must gain backward momentum of equal magnitude \quad 1', '1+1')],
    **figs(fig_toycannon)))


# SQE3 易（圖）：兩人互推
def fig_skaters(L):
    b = PIC + ground(0.0, 7.0)
    b += person(2.5, 0, 'A (72 kg)') + person(4.5, 0, 'B (48 kg)')
    b += r'\draw[thick] (2.8,0.95) -- (4.2,0.95);'
    b += r'\node[below,font=\footnotesize] at (3.5,-0.2) {%s};' % tr(('光滑冰面', 'smooth ice'), L)
    return b + END


mA, mB, vB = 72, 48, 1.8
vA = mB * vB / mA
Q.append(sq(1,
    r'兩名溜冰者 A（72 kg）和 B（48 kg）面對面靜止站在光滑的冰面上，雙手互推（見圖）。推開後，B 以 1.8 %s 向右滑行。' % U,
    r'Two skaters A (72 kg) and B (48 kg) stand at rest facing each other on smooth ice and push on each other’s hands (see the figure). After the push, B glides to the right at 1.8 %s.' % U,
    [P(2, 3, r'求 A 的速度。', r'Find the velocity of A.',
       r'$0=(48)(1.8)-(72)v_A$ \quad 1M\\$v_A=%s$ %s 向左 \quad 1A' % (sf(vA, 2), U),
       r'$0=(48)(1.8)-(72)v_A$ \quad 1M\\$v_A=%s$ %s to the left \quad 1A' % (sf(vA, 2), U), '1M+1A'),
     P(2, 3, r'求 B 與 A 的動能之比。', r'Find the ratio of the kinetic energy of B to that of A.',
       r'$\dfrac{\mathrm{KE}_B}{\mathrm{KE}_A}=\dfrac{\frac{1}{2}(48)(1.8)^2}{\frac{1}{2}(72)(%s)^2}$ \quad 1M\\$=%s$（即 3 : 2） \quad 1A' % (sf(vA, 2), sf(KE(mB, vB) / KE(mA, vA), 2)),
       r'$\dfrac{\mathrm{KE}_B}{\mathrm{KE}_A}=\dfrac{\frac{1}{2}(48)(1.8)^2}{\frac{1}{2}(72)(%s)^2}$ \quad 1M\\$=%s$ (i.e. 3 : 2) \quad 1A' % (sf(vA, 2), sf(KE(mB, vB) / KE(mA, vA), 2)), '1M+1A'),
     P(1, 2, r'推開時，A 對 B 的力和 B 對 A 的力有甚麼關係？', r'During the push, how is the force of A on B related to the force of B on A?',
       r'大小相等、方向相反（牛頓第三定律） \quad 1', r'equal in magnitude and opposite in direction (Newton’s third law) \quad 1', '1')],
    **figs(fig_skaters)))
assert abs(KE(mB, vB) / KE(mA, vA) - 1.5) < 1e-9

# SQE4 易：手槍
M, m, v = 1.2, 0.0080, 350
V = m * v / M
Q.append(sq(1,
    r'一支 1.2 kg 的手槍原本靜止，射出一顆 8.0 g 的子彈，子彈速率為 350 %s。' % U,
    r'A pistol of mass 1.2 kg is initially at rest. It fires a bullet of mass 8.0 g at 350 %s.' % U,
    [P(1, 2, r'求子彈的動量。', r'Find the momentum of the bullet.',
       r'$p=(0.0080)(350)=%s$ %s \quad 1A' % (sf(m * v, 2), PU), r'$p=(0.0080)(350)=%s$ %s \quad 1A' % (sf(m * v, 2), PU), '1A'),
     P(2, 3, r'求手槍的反衝速率。', r'Find the recoil speed of the pistol.',
       r'$(1.2)V=%s$ \quad 1M\\$V=%s$ %s \quad 1A' % (sf(m * v, 2), sf(V, 3), U),
       r'$(1.2)V=%s$ \quad 1M\\$V=%s$ %s \quad 1A' % (sf(m * v, 2), sf(V, 3), U), '1M+1A'),
     P(2, 3, r'若改用一支較重的手槍以相同速率射出相同的子彈，射擊者會較容易控制手槍。解釋原因。', r'If a heavier pistol fires the same bullet at the same speed, the shooter finds it easier to control. Explain why.',
       r'手槍的反衝動量相同（等於子彈的動量），質量較大則反衝速率較小 \quad 1\\反衝動能 $\dfrac{p^2}{2M}$ 也較小，射擊者較容易使手槍停下 \quad 1',
       r'The recoil momentum is the same (equal to the bullet’s momentum), so a larger mass gives a smaller recoil speed \quad 1\\The recoil KE $\dfrac{p^2}{2M}$ is also smaller, so it is easier for the shooter to stop the pistol \quad 1', '1+1')]))


# SQE5 易（圖）：從小船跳上岸
def fig_boatjump(L):
    b = PIC
    b += water(-0.5, 5.4, 0.0)
    b += r'\fill[gray!35] (5.4,-0.5) rectangle (7.6,0.55); \draw[thick] (5.4,-0.5) -- (5.4,0.55) -- (7.6,0.55);'
    b += r'\node at (6.5,0.15) {%s};' % tr(('碼頭', 'pier'), L)
    b += boat(0.6, 4.4, 0.0, tr(('小船 90 kg', 'boat 90 kg'), L))
    b += person(3.6, 0.35, tr(('小孩 30 kg', 'child 30 kg'), L), 0.85)
    b += varrow(4.0, 5.5, 1.15, '2.4 ' + U)
    return b + END


mc_, mb5, vc = 30, 90, 2.4
vb5 = mc_ * vc / mb5
E5 = KE(mc_, vc) + KE(mb5, vb5)
Q.append(sq(1,
    r'一名 30 kg 的小孩站在一艘靜止的 90 kg 小船上，然後以 2.4 %s 水平跳向碼頭（見圖）。忽略水的阻力。' % U,
    r'A 30 kg child stands in a stationary 90 kg boat and then jumps horizontally towards the pier at 2.4 %s (see the figure). Neglect water resistance.' % U,
    [P(2, 3, r'求小孩跳出後一刻小船的速度。', r'Find the velocity of the boat just after the child jumps.',
       r'$0=(30)(2.4)-(90)v$ \quad 1M\\$v=%s$ %s，方向遠離碼頭 \quad 1A' % (sf(vb5, 2), U),
       r'$0=(30)(2.4)-(90)v$ \quad 1M\\$v=%s$ %s, away from the pier \quad 1A' % (sf(vb5, 2), U), '1M+1A'),
     P(2, 3, r'求小孩和小船在跳出後一刻的總動能。', r'Find the total kinetic energy of the child and the boat just after the jump.',
       r'$\frac{1}{2}(30)(2.4)^2+\frac{1}{2}(90)(%s)^2$ \quad 1M\\$=%s$ J \quad 1A' % (sf(vb5, 2), sf(E5, 3)),
       r'$\frac{1}{2}(30)(2.4)^2+\frac{1}{2}(90)(%s)^2$ \quad 1M\\$=%s$ J \quad 1A' % (sf(vb5, 2), sf(E5, 3)), '1M+1A'),
     P(1, 2, r'這些動能來自甚麼形式的能量？', r'Where does this kinetic energy come from?',
       r'小孩肌肉中的化學能 \quad 1', r'chemical energy in the child’s muscles \quad 1', '1')],
    **figs(fig_boatjump)))


# SQE6 易（數據表）：驗證動量守恆
rowsE6 = [(0.50, 1.00, 0.62, 0.31), (0.50, 1.50, 0.75, 0.25), (1.00, 1.50, 0.48, 0.32)]
for a_, b_, c_, d_ in rowsE6:
    assert abs(a_ * c_ - b_ * d_) < 1e-9


def tab_e6(L):
    h = {'zh': ['實驗', '$m_A$ / kg', '$m_B$ / kg', '$v_A$ / %s' % U, '$v_B$ / %s' % U],
         'en': ['trial', '$m_A$ / kg', '$m_B$ / kg', '$v_A$ / %s' % U, '$v_B$ / %s' % U]}[L]
    cols = [[str(i + 1)] + ['%.2f' % x for x in r] for i, r in enumerate(rowsE6)]
    rows = [(h[0], [c[0] for c in cols])] + [(h[j], [c[j] for c in cols]) for j in range(1, 5)]
    return table(rows, hw=2.6, cw=1.5)


Q.append(sq(1,
    r'一名學生把兩輛小車 A 和 B 放在已補償摩擦的路軌上，兩車之間有一個彈簧柱塞。觸發柱塞後兩車由靜止彈開，學生用光門量度兩車彈開後的速率。下表列出三次實驗的結果。',
    r'A student places two trolleys A and B on a friction-compensated runway with a spring plunger between them. When the plunger is triggered, the trolleys move apart from rest, and the student measures their speeds with light gates. The table shows the results of three trials.',
    [P(2, 3, r'計算第 2 次實驗中 A 和 B 的動量大小。', r'Calculate the magnitudes of the momenta of A and B in trial 2.',
       r'$p_A=(0.50)(0.75)=%s$ %s \quad 1\\$p_B=(1.50)(0.25)=%s$ %s \quad 1' % (sf(0.375, 3), PU, sf(0.375, 3), PU),
       r'$p_A=(0.50)(0.75)=%s$ %s \quad 1\\$p_B=(1.50)(0.25)=%s$ %s \quad 1' % (sf(0.375, 3), PU, sf(0.375, 3), PU), '1+1'),
     P(1, 2, r'由三次實驗的結果可以得到甚麼結論？', r'What conclusion can be drawn from the three trials?',
       r'每次實驗中 $m_Av_A=m_Bv_B$，即兩車動量大小相等、方向相反，總動量保持為零（動量守恆） \quad 1',
       r'In every trial $m_Av_A=m_Bv_B$: the momenta are equal and opposite, so the total momentum stays zero (momentum is conserved) \quad 1', '1'),
     P(1, 2, r'怎樣檢查路軌已補償摩擦？', r'How can one check that the runway is friction-compensated?',
       r'輕推一輛小車，它沿路軌以勻速移動（例如兩個光門量得的速率相同） \quad 1',
       r'Give a trolley a gentle push; it moves down the runway at constant speed (e.g. the two light gates give the same speed) \quad 1', '1')],
    **figs(tab_e6)))

# SQE7 中（v–t 圖）
mP7, vP7, vQ7 = 1.20, 0.50, -0.75
mQ7 = mP7 * vP7 / -vQ7
E7 = KE(mP7, vP7) + KE(mQ7, vQ7)
d7 = (vP7 - vQ7) * 0.80
ser7 = [([(0, 0), (0.2, 0), (0.3, vP7), (1.0, vP7)], 'P', (0.8, vP7), 'above'),
        ([(0, 0), (0.2, 0), (0.3, vQ7), (1.0, vQ7)], 'Q', (0.8, vQ7), 'below')]
Q.append(sq(2,
    r'兩輛小車 P 和 Q 靜止在光滑路軌上，中間夾着一條壓縮了的彈簧，並用細線綁着。在 $t=0.2$ s 時細線被燒斷，兩車彈開。下圖顯示兩車的速度–時間關係線圖（向右為正）。P 的質量是 1.20 kg。',
    r'Two trolleys P and Q are at rest on a smooth track with a compressed spring between them, held by a thread. At $t=0.2$ s the thread is burnt and the trolleys move apart. The figure shows their velocity–time graphs (rightwards positive). The mass of P is 1.20 kg.',
    [P(2, 3, r'求 Q 的質量。', r'Find the mass of Q.',
       r'$0=(1.20)(0.50)+m_Q(-0.75)$ \quad 1M\\$m_Q=%s$ kg \quad 1A' % sf(mQ7, 2),
       r'$0=(1.20)(0.50)+m_Q(-0.75)$ \quad 1M\\$m_Q=%s$ kg \quad 1A' % sf(mQ7, 2), '1M+1A'),
     P(2, 3, r'求彈簧原本儲存的彈性勢能（假設全部轉為兩車的動能）。', r'Find the elastic potential energy originally stored in the spring (assume it all becomes KE of the trolleys).',
       r'$E=\frac{1}{2}(1.20)(0.50)^2+\frac{1}{2}(%s)(0.75)^2$ \quad 1M\\$=%s$ J \quad 1A' % (sf(mQ7, 2), sf(E7, 3)),
       r'$E=\frac{1}{2}(1.20)(0.50)^2+\frac{1}{2}(%s)(0.75)^2$ \quad 1M\\$=%s$ J \quad 1A' % (sf(mQ7, 2), sf(E7, 3)), '1M+1A'),
     P(2, 3, r'彈開後（由兩車達到上述速度起計）0.80 s 內，兩車之間的距離增加了多少？', r'In the 0.80 s after the trolleys reach these velocities, by how much does the distance between them increase?',
       r'P 移動 $0.50\times0.80=0.40$ m，Q 移動 $0.75\times0.80=0.60$ m（反方向） \quad 1M\\距離增加 $=%s$ m \quad 1A' % sf(d7, 2),
       r'P moves $0.50\times0.80=0.40$ m and Q moves $0.75\times0.80=0.60$ m (opposite direction) \quad 1M\\Increase in separation $=%s$ m \quad 1A' % sf(d7, 2), '1M+1A')],
    **figs(vtgraph, ser7, 1.0, 0.1, -1.0, 0.75, 0.25)))


# SQE8 中（圖）：移動中向後彈出木塊
def fig_e8(L):
    def before(L):
        return ground(-0.3, 8.6) + cart(2.5, 2.4, '2.5 kg') + r'\draw[thick,fill=gray!30] (2.6,0.86) rectangle (3.6,1.26);' + \
            r'\node[right,font=\footnotesize] at (3.6,1.06) {%s};' % tr(('木塊', 'block'), L) + varrow(5.15, 6.6, 0.56, '0.80 ' + U)
    def after(L):
        return ground(-0.3, 8.6) + r'\draw[thick,fill=gray!30] (1.6,0.0) rectangle (2.9,0.5);' + r'\node[font=\footnotesize] at (2.25,0.25) {0.50 kg};' + \
            varrow(1.4, -0.1, 0.25, '1.2 ' + U) + \
            cart(4.2, 2.4, '2.0 kg') + varrow(6.85, 8.3, 0.56, '?')
    return fig_before_after(L, before, after)


M0, u, mb8, vb8 = 2.5, 0.80, 0.50, -1.2
mr8 = M0 - mb8
vr8 = (M0 * u - mb8 * vb8) / mr8
K0, K1 = KE(M0, u), KE(mr8, vr8) + KE(mb8, vb8)
Q.append(sq(2,
    r'一輛總質量 2.5 kg 的小車（連車上一個 0.50 kg 的木塊）以 0.80 %s 在光滑路軌上向右移動。車上的彈簧裝置把木塊向後彈出，木塊離開小車時的速度是 1.2 %s 向左（相對於路軌）。下圖顯示彈出前後的情況。' % (U, U),
    r'A trolley of total mass 2.5 kg (including a 0.50 kg block on it) moves to the right at 0.80 %s on a smooth track. A spring device on the trolley fires the block backwards; the block leaves the trolley at 1.2 %s to the left (relative to the track). The figure shows the situation before and after.' % (U, U),
    [P(2, 3, r'求木塊彈出後小車（2.0 kg）的速度。', r'Find the velocity of the trolley (2.0 kg) after the block is fired.',
       r'取向右為正：$(2.5)(0.80)=(0.50)(-1.2)+(2.0)v$ \quad 1M\\$v=%s$ %s 向右 \quad 1A' % (sf(vr8, 2), U),
       r'Rightwards positive: $(2.5)(0.80)=(0.50)(-1.2)+(2.0)v$ \quad 1M\\$v=%s$ %s to the right \quad 1A' % (sf(vr8, 2), U), '1M+1A'),
     P(2, 3, r'求系統總動能的增加。', r'Find the increase in the total kinetic energy of the system.',
       r'之前 $=\frac{1}{2}(2.5)(0.80)^2=%s$ J；之後 $=\frac{1}{2}(2.0)(%s)^2+\frac{1}{2}(0.50)(1.2)^2=%s$ J \quad 1M\\增加 $=%s$ J \quad 1A' % (sf(K0, 2), sf(vr8, 2), sf(K1, 3), sf(K1 - K0, 3)),
       r'Before $=\frac{1}{2}(2.5)(0.80)^2=%s$ J; after $=\frac{1}{2}(2.0)(%s)^2+\frac{1}{2}(0.50)(1.2)^2=%s$ J \quad 1M\\Increase $=%s$ J \quad 1A' % (sf(K0, 2), sf(vr8, 2), sf(K1, 3), sf(K1 - K0, 3)), '1M+1A'),
     P(1, 2, r'增加的動能來自哪裏？', r'Where does the increase in kinetic energy come from?',
       r'彈簧的彈性勢能 \quad 1', r'the elastic potential energy of the spring \quad 1', '1')],
    **figs(fig_e8)))
assert abs(vr8 - 1.3) < 1e-9

# SQE9 中：煙花最高點爆炸
M0, u, m1, v1 = 0.60, 20, 0.20, -10
m2 = M0 - m1
v2 = (M0 * u - m1 * v1) / m2
K0, K1 = KE(M0, u), KE(m1, v1) + KE(m2, v2)
Q.append(sq(2,
    r'一枚 0.60 kg 的煙花在飛行路徑的最高點以 20 %s 水平移動時爆炸，分裂成 0.20 kg 和 0.40 kg 兩塊。爆炸後一刻，0.20 kg 的一塊以 10 %s 水平向後移動。' % (U, U),
    r'At the highest point of its path, a 0.60 kg firework moving horizontally at 20 %s explodes into two pieces of masses 0.20 kg and 0.40 kg. Just after the explosion, the 0.20 kg piece moves horizontally backwards at 10 %s.' % (U, U),
    [P(2, 3, r'求 0.40 kg 的一塊在爆炸後一刻的速度。', r'Find the velocity of the 0.40 kg piece just after the explosion.',
       r'取向前為正：$(0.60)(20)=(0.20)(-10)+(0.40)v$ \quad 1M\\$v=%s$ %s 向前 \quad 1A' % (sf(v2, 2), U),
       r'Forwards positive: $(0.60)(20)=(0.20)(-10)+(0.40)v$ \quad 1M\\$v=%s$ %s forwards \quad 1A' % (sf(v2, 2), U), '1M+1A'),
     P(2, 3, r'求爆炸使總動能增加了多少。', r'Find the increase in total kinetic energy due to the explosion.',
       r'之前 $=\frac{1}{2}(0.60)(20)^2=%s$ J；之後 $=\frac{1}{2}(0.20)(10)^2+\frac{1}{2}(0.40)(%s)^2=%s$ J \quad 1M\\增加 $=%s$ J \quad 1A' % (sf(K0, 3), sf(v2, 2), sf(K1, 3), sf(K1 - K0, 3)),
       r'Before $=\frac{1}{2}(0.60)(20)^2=%s$ J; after $=\frac{1}{2}(0.20)(10)^2+\frac{1}{2}(0.40)(%s)^2=%s$ J \quad 1M\\Increase $=%s$ J \quad 1A' % (sf(K0, 3), sf(v2, 2), sf(K1, 3), sf(K1 - K0, 3)), '1M+1A'),
     P(2, 3, r'煙花爆炸時受重力作用，為何仍可用水平方向的動量守恆計算？', r'The firework is acted on by gravity during the explosion. Why can conservation of momentum in the horizontal direction still be used?',
       r'重力是豎直方向的，水平方向沒有外力（忽略空氣阻力） \quad 1\\所以水平方向的總動量守恆 \quad 1',
       r'Gravity acts vertically; there is no external horizontal force (air resistance neglected) \quad 1\\So the total horizontal momentum is conserved \quad 1', '1+1')]))
assert abs(v2 - 35) < 1e-9

# SQE10 中：太空人擲氧氣瓶
ma_, mt_, vt_, d_ = 80, 4.0, 5.0, 15
va_ = mt_ * vt_ / ma_
Q.append(sq(2,
    r'一名太空人（連太空衣共 80 kg）在太空中相對太空船靜止，與太空船相距 15 m。他的推進器失靈，手上只有一個 4.0 kg 的空氧氣瓶（不包括在 80 kg 內）。',
    r'An astronaut (80 kg including the spacesuit) is at rest relative to a spacecraft and 15 m from it. His thruster has failed and he holds only an empty 4.0 kg oxygen cylinder (not included in the 80 kg).',
    [P(1, 2, r'他應把氧氣瓶向哪個方向擲出，才能回到太空船？', r'In which direction should he throw the cylinder in order to return to the spacecraft?',
       r'向遠離太空船的方向擲出 \quad 1', r'directly away from the spacecraft \quad 1', '1'),
     P(2, 3, r'他把氧氣瓶以 5.0 %s 擲出。求他擲出後的速率。' % U, r'He throws the cylinder at 5.0 %s. Find his speed after the throw.' % U,
       r'$0=(4.0)(5.0)-(80)v$ \quad 1M\\$v=%s$ %s \quad 1A' % (sf(va_, 2), U),
       r'$0=(4.0)(5.0)-(80)v$ \quad 1M\\$v=%s$ %s \quad 1A' % (sf(va_, 2), U), '1M+1A'),
     P(1, 2, r'求他回到太空船所需的時間。', r'Find the time he takes to reach the spacecraft.',
       r'$t=\dfrac{15}{%s}=%s$ s \quad 1A' % (sf(va_, 2), sf(d_ / va_, 2)), r'$t=\dfrac{15}{%s}=%s$ s \quad 1A' % (sf(va_, 2), sf(d_ / va_, 2)), '1A')]))

# SQE11 中：步槍抵着肩膀
M, m, v, Mp = 3.0, 0.010, 600, 75
V1 = m * v / M
V2 = m * v / (M + Mp)
Q.append(sq(2,
    r'一支 3.0 kg 的步槍射出一顆 10 g 的子彈，子彈速率為 600 %s。射擊者的質量是 75 kg。' % U,
    r'A 3.0 kg rifle fires a 10 g bullet at 600 %s. The mass of the shooter is 75 kg.' % U,
    [P(2, 3, r'若步槍沒有抵着肩膀而是鬆鬆地拿着，求步槍的反衝速率。', r'If the rifle is held loosely, not pressed against the shoulder, find the recoil speed of the rifle.',
       r'$0=(0.010)(600)-(3.0)V$ \quad 1M\\$V=%s$ %s \quad 1A' % (sf(V1, 2), U),
       r'$0=(0.010)(600)-(3.0)V$ \quad 1M\\$V=%s$ %s \quad 1A' % (sf(V1, 2), U), '1M+1A'),
     P(2, 3, r'若射擊者站在光滑冰面上，把步槍緊緊抵着肩膀，使人和步槍一起反衝，求反衝速率。', r'If the shooter stands on smooth ice and presses the rifle firmly against his shoulder so that he and the rifle recoil together, find the recoil speed.',
       r'$(75+3.0)V=6.0$ \quad 1M\\$V=%s$ %s \quad 1A' % (sf(V2, 3), U),
       r'$(75+3.0)V=6.0$ \quad 1M\\$V=%s$ %s \quad 1A' % (sf(V2, 3), U), '1M+1A'),
     P(2, 3, r'解釋為何把步槍緊緊抵着肩膀較不容易受傷。', r'Explain why pressing the rifle firmly against the shoulder makes injury less likely.',
       r'步槍與人一起反衝，反衝質量大得多，反衝速率很小 \quad 1\\步槍不會以高速撞向肩膀，肩膀受到的衝擊力較小 \quad 1',
       r'The rifle and the shooter recoil together; the recoiling mass is much larger, so the recoil speed is very small \quad 1\\The rifle does not slam into the shoulder at high speed, so the impact force on the shoulder is smaller \quad 1', '1+1')]))


# SQE12 中（圖）：描述實驗
def fig_e12(L):
    b = PIC + r'\draw[thick] (-0.2,0) -- (9.4,0);'
    b += r'\draw[thick] (-0.2,0) -- (-0.2,-0.5) (9.4,0) -- (9.4,-0.5);'
    for x, lab in ((1.2, tr(('光門 1', 'light gate 1'), L)), (8.0, tr(('光門 2', 'light gate 2'), L))):
        b += r'\draw[thick] (%.2f,0) -- (%.2f,1.8) -- (%.2f,1.8) -- (%.2f,0);' % (x - 0.35, x - 0.35, x + 0.35, x + 0.35)
        b += r'\node[above] at (%.2f,1.8) {%s};' % (x, lab)
    b += cart(2.8, 1.6, 'A') + cart(4.8, 1.6, 'B')
    b += r'\draw[thick] (4.4,0.56) -- (4.8,0.56); \fill (4.4,0.56) circle (0.05);'
    b += r'\draw[thick] (3.0,0.86) -- (3.0,1.3) -- (3.6,1.3) -- (3.6,0.86);'
    b += r'\draw[thick] (5.8,0.86) -- (5.8,1.3) -- (6.4,1.3) -- (6.4,0.86);'
    b += r'\node[right,font=\footnotesize] at (6.5,1.15) {%s};' % tr(('擋光卡', 'card'), L)
    b += r'\node[font=\footnotesize] (pl) at (4.6,2.25) {%s};' % tr(('彈簧柱塞', 'spring plunger'), L)
    b += r'\draw[-{Stealth[length=1.6mm]}] (pl.south) -- (4.45,0.66);'
    b += r'\node[below,font=\footnotesize] at (4.6,-0.15) {%s};' % tr(('路軌', 'runway'), L)
    return b + END


Q.append(sq(2,
    r'下圖顯示一個用來研究「爆炸」中動量是否守恆的實驗裝置。小車 A 和 B 靜止並互相接觸，A 裝有彈簧柱塞，兩車頂部都裝有相同闊度的擋光卡。觸發柱塞後，兩車分別通過光門 1 和光門 2。',
    r'The figure shows a set-up for investigating whether momentum is conserved in an “explosion”. Trolleys A and B are at rest in contact with each other. A is fitted with a spring plunger, and both trolleys carry cards of the same width. After the plunger is triggered, the trolleys pass through light gates 1 and 2 respectively.',
    [P(3, 4, r'描述實驗步驟及需要量度的物理量。', r'Describe the procedure and the quantities to be measured.',
       r'用電子天平量度兩車（連擋光卡）的質量 $m_A$、$m_B$ \quad 1\\量度擋光卡的闊度 $d$，觸發柱塞，記錄擋光卡通過兩個光門的時間 $t_A$、$t_B$ \quad 1\\以 $v=\dfrac{d}{t}$ 計算速率，比較 $m_Av_A$ 與 $m_Bv_B$；改變車上的砝碼重複實驗 \quad 1',
       r'Measure the masses $m_A$ and $m_B$ of the trolleys (with cards) using an electronic balance \quad 1\\Measure the card width $d$; trigger the plunger and record the times $t_A$ and $t_B$ for the cards to pass the light gates \quad 1\\Calculate the speeds using $v=\dfrac{d}{t}$ and compare $m_Av_A$ with $m_Bv_B$; repeat with different loads on the trolleys \quad 1', '1+1+1'),
     P(1, 2, r'實驗前怎樣處理路軌的摩擦？', r'How should friction on the runway be dealt with before the experiment?',
       r'把路軌一端稍為墊高，直至小車被輕推後以勻速下滑（補償摩擦） \quad 1',
       r'Raise one end of the runway slightly until a trolley given a gentle push moves down at constant speed (friction-compensated) \quad 1', '1'),
     P(1, 2, r'若動量守恆，預期會得到甚麼結果？', r'What result is expected if momentum is conserved?',
       r'$m_Av_A=m_Bv_B$（兩車動量大小相等、方向相反） \quad 1', r'$m_Av_A=m_Bv_B$ (momenta equal in magnitude and opposite in direction) \quad 1', '1')],
    **figs(fig_e12)))


# SQE13 難（圖）：粗糙地面上滑行距離
def fig_e13(L):
    b = PIC + ground(0.0, 8.0)
    b += cart(1.6, 2.0, 'X', '1.5 kg', wheels=False, h=0.7) + cart(4.6, 1.2, 'Y', '0.50 kg', wheels=False, h=0.5)
    b += spring(3.6, 4.6, 0.3, n=6, amp=0.12)
    b += r'\node[below,font=\footnotesize] at (4.0,-0.2) {%s};' % tr(('粗糙水平地面', 'rough horizontal floor'), L)
    return b + END


mX, mY, sX = 1.5, 0.50, 0.20
sY = sX * (mX / mY) ** 2
Q.append(sq(3,
    r'兩塊以相同物料造成的木塊 X（1.5 kg）和 Y（0.50 kg）靜止在粗糙的水平地面上，中間夾着一條被壓縮的輕彈簧（見圖）。彈簧被釋放後，兩木塊向相反方向滑行，X 滑行了 0.20 m 後停下。假設彈開過程極短，而每塊木塊所受的摩擦力與其重量成正比，比例常數相同。',
    r'Two blocks X (1.5 kg) and Y (0.50 kg) made of the same material are at rest on a rough horizontal floor with a compressed light spring between them (see the figure). After the spring is released, the blocks slide in opposite directions, and X stops after sliding 0.20 m. Assume the release takes a very short time and the friction on each block is proportional to its weight, with the same constant of proportionality.',
    [P(1, 2, r'求彈開後一刻 Y 與 X 的速率之比。', r'Find the ratio of the speed of Y to that of X just after release.',
       r'$\dfrac{v_Y}{v_X}=\dfrac{m_X}{m_Y}=3$ \quad 1A', r'$\dfrac{v_Y}{v_X}=\dfrac{m_X}{m_Y}=3$ \quad 1A', '1A'),
     P(2, 3, r'解釋為何兩木塊的減速度相同。', r'Explain why the two blocks have the same deceleration.',
       r'摩擦力 $f=kmg$，與質量成正比 \quad 1\\減速度 $a=\dfrac{f}{m}=kg$，與質量無關，所以相同 \quad 1',
       r'Friction $f=kmg$ is proportional to mass \quad 1\\Deceleration $a=\dfrac{f}{m}=kg$ is independent of mass, so it is the same \quad 1', '1+1'),
     P(2, 3, r'求 Y 滑行的距離。', r'Find the distance slid by Y.',
       r'$v^2=2as$，$a$ 相同，所以 $s\propto v^2$ \quad 1M\\$s_Y=0.20\times3^2=%s$ m \quad 1A' % sf(sY, 2),
       r'$v^2=2as$ with the same $a$, so $s\propto v^2$ \quad 1M\\$s_Y=0.20\times3^2=%s$ m \quad 1A' % sf(sY, 2), '1M+1A')],
    **figs(fig_e13)))

# SQE14 中：手推車上擲袋 + 摩擦停下
mt, mm_, mbag, vbag, f_ = 30, 50, 5.0, 8.0, 12
Mr = mt + mm_ - mbag
V14 = mbag * vbag / Mr
a14 = f_ / Mr
t14 = V14 / a14
Q.append(sq(2,
    r'一名男子站在一輛靜止的手推車上，男子、手推車和一個 5.0 kg 的袋的總質量是 80 kg。男子把袋以 8.0 %s 水平向前擲出。' % U,
    r'A man stands on a stationary trolley. The total mass of the man, the trolley and a 5.0 kg bag is 80 kg. The man throws the bag horizontally forwards at 8.0 %s.' % U,
    [P(2, 3, r'求擲袋後男子和手推車的速度。', r'Find the velocity of the man and the trolley after the throw.',
       r'$0=(5.0)(8.0)-(75)V$ \quad 1M\\$V=%s$ %s 向後 \quad 1A' % (sf(V14, 3), U),
       r'$0=(5.0)(8.0)-(75)V$ \quad 1M\\$V=%s$ %s backwards \quad 1A' % (sf(V14, 3), U), '1M+1A'),
     P(2, 3, r'擲袋後，手推車受到 12 N 的恆定摩擦力。求男子和手推車停下所需的時間。', r'After the throw, a constant friction of 12 N acts on the trolley. Find the time taken for the man and the trolley to stop.',
       r'$a=\dfrac{12}{75}=%s$ m s$^{-2}$ \quad 1M\\$t=\dfrac{%s}{%s}=%s$ s \quad 1A' % (sf(a14, 2), sf(V14, 3), sf(a14, 2), sf(t14, 3)),
       r'$a=\dfrac{12}{75}=%s$ m s$^{-2}$ \quad 1M\\$t=\dfrac{%s}{%s}=%s$ s \quad 1A' % (sf(a14, 2), sf(V14, 3), sf(a14, 2), sf(t14, 3)), '1M+1A')]))

# SQE15 中：火箭（定性為主）
mg15, vg15 = 8.0, 2000
Q.append(sq(2,
    r'一枚火箭在遠離任何星體的太空中飛行。引擎把熱氣體向後噴出，使火箭向前加速。',
    r'A rocket travels in deep space far away from any star or planet. Its engine ejects hot gases backwards and the rocket accelerates forwards.',
    [P(2, 3, r'有人說：「太空中沒有空氣讓氣體推，所以火箭不能加速。」解釋為何這個說法錯誤。', r'Someone says, “There is no air in space for the gases to push against, so the rocket cannot accelerate.” Explain why this statement is wrong.',
       r'火箭和噴出的氣體組成的系統沒有外力，總動量守恆 \quad 1\\氣體獲得向後的動量，火箭便獲得大小相等、向前的動量，不需要推空氣 \quad 1',
       r'The rocket and the ejected gases form a system with no external force, so the total momentum is conserved \quad 1\\The gases gain backward momentum and the rocket gains equal forward momentum; no air is needed \quad 1', '1+1'),
     P(1, 2, r'在某 1.0 s 內，引擎向後噴出 8.0 kg 氣體，這些氣體的速度因此向後改變了 2000 %s。求火箭在這 1.0 s 內獲得的動量大小。' % U, r'In a certain 1.0 s, the engine ejects 8.0 kg of gas backwards, and the velocity of this gas changes by 2000 %s backwards. Find the magnitude of the momentum gained by the rocket in this 1.0 s.' % U,
       r'火箭獲得的動量 = 氣體獲得的動量：$\Delta p=(8.0)(2000)=%s$ %s \quad 1A' % (sci(mg15 * vg15, 2), PU), r'Momentum gained by the rocket = momentum gained by the gas: $\Delta p=(8.0)(2000)=%s$ %s \quad 1A' % (sci(mg15 * vg15, 2), PU), '1A'),
     P(1, 2, r'由此求氣體對火箭的平均推力。', r'Hence find the average thrust of the gases on the rocket.',
       r'$F=\dfrac{\Delta p}{\Delta t}=%s$ N \quad 1A' % sci(mg15 * vg15, 2), r'$F=\dfrac{\Delta p}{\Delta t}=%s$ N \quad 1A' % sci(mg15 * vg15, 2), '1A')]))


# SQE16 中（圖）：一起移動後彈開
def fig_e16(L):
    def before(L):
        return ground(-0.3, 8.6) + cart(0.6, 1.8, 'B', '1.0 kg') + spring(2.4, 3.4, 0.56, n=6) + cart(3.4, 1.8, 'A', '2.0 kg') + \
            varrow(5.45, 6.85, 0.56, '0.60 ' + U)
    def after(L):
        return ground(-0.3, 8.6) + cart(1.5, 1.8, 'B') + varrow(1.25, -0.15, 0.56, '0.30 ' + U) + cart(4.6, 1.8, 'A') + varrow(6.65, 8.05, 0.56, '?')
    return fig_before_after(L, before, after)


mA, mB, u, vB = 2.0, 1.0, 0.60, -0.30
vA = ((mA + mB) * u - mB * vB) / mA
K0, K1 = KE(mA + mB, u), KE(mA, vA) + KE(mB, vB)
Q.append(sq(2,
    r'小車 A（2.0 kg）和小車 B（1.0 kg）之間夾着一條壓縮了的彈簧，用細線綁着，一起以 0.60 %s 在光滑路軌上向右移動。細線被燒斷後，B 以 0.30 %s 向左移動（見圖）。' % (U, U),
    r'Trolleys A (2.0 kg) and B (1.0 kg) have a compressed spring held between them by a thread and move together to the right at 0.60 %s on a smooth track. After the thread is burnt, B moves to the left at 0.30 %s (see the figure).' % (U, U),
    [P(2, 3, r'求 A 的速度。', r'Find the velocity of A.',
       r'取向右為正：$(3.0)(0.60)=(2.0)v_A+(1.0)(-0.30)$ \quad 1M\\$v_A=%s$ %s 向右 \quad 1A' % (sf(vA, 3), U),
       r'Rightwards positive: $(3.0)(0.60)=(2.0)v_A+(1.0)(-0.30)$ \quad 1M\\$v_A=%s$ %s to the right \quad 1A' % (sf(vA, 3), U), '1M+1A'),
     P(2, 3, r'求彈簧原本儲存的彈性勢能。', r'Find the elastic potential energy originally stored in the spring.',
       r'之前 $=\frac{1}{2}(3.0)(0.60)^2=%s$ J；之後 $=\frac{1}{2}(2.0)(%s)^2+\frac{1}{2}(1.0)(0.30)^2=%s$ J \quad 1M\\彈性勢能 $=%s$ J \quad 1A' % (sf(K0, 2), sf(vA, 3), sf(K1, 3), sf(K1 - K0, 3)),
       r'Before $=\frac{1}{2}(3.0)(0.60)^2=%s$ J; after $=\frac{1}{2}(2.0)(%s)^2+\frac{1}{2}(1.0)(0.30)^2=%s$ J \quad 1M\\Elastic PE $=%s$ J \quad 1A' % (sf(K0, 2), sf(vA, 3), sf(K1, 3), sf(K1 - K0, 3)), '1M+1A')],
    **figs(fig_e16)))

# SQE17 難：已知儲存能量分配
m1, m2, E = 0.40, 0.80, 6.0
E1 = E * m2 / (m1 + m2)
E2 = E - E1
v1, v2 = math.sqrt(2 * E1 / m1), math.sqrt(2 * E2 / m2)
Q.append(sq(3,
    r'一個 1.2 kg 的裝置靜止在光滑的水平面上，由 0.40 kg 和 0.80 kg 兩部分組成，中間有一條壓縮了的彈簧，儲存了 6.0 J 彈性勢能。彈簧被釋放後，兩部分沿相反方向移動，而彈性勢能全部轉為動能。',
    r'A 1.2 kg device at rest on a smooth horizontal surface consists of two parts of masses 0.40 kg and 0.80 kg with a compressed spring between them storing 6.0 J of elastic potential energy. When the spring is released, the two parts move in opposite directions and all the elastic potential energy becomes kinetic energy.',
    [P(2, 3, r'證明 0.40 kg 部分與 0.80 kg 部分的動能之比是 2 : 1。', r'Show that the ratio of the KE of the 0.40 kg part to that of the 0.80 kg part is 2 : 1.',
       r'兩部分動量大小相同，$\mathrm{KE}=\dfrac{p^2}{2m}$ \quad 1\\$\dfrac{\mathrm{KE}_1}{\mathrm{KE}_2}=\dfrac{m_2}{m_1}=\dfrac{0.80}{0.40}=2$ \quad 1',
       r'The parts have momenta of equal magnitude, $\mathrm{KE}=\dfrac{p^2}{2m}$ \quad 1\\$\dfrac{\mathrm{KE}_1}{\mathrm{KE}_2}=\dfrac{m_2}{m_1}=\dfrac{0.80}{0.40}=2$ \quad 1', '1+1'),
     P(3, 4, r'求兩部分的速率。', r'Find the speeds of the two parts.',
       r'$\mathrm{KE}_1=4.0$ J，$\mathrm{KE}_2=2.0$ J \quad 1M\\$v_1=\sqrt{\dfrac{2(4.0)}{0.40}}=%s$ %s \quad 1A\\$v_2=\sqrt{\dfrac{2(2.0)}{0.80}}=%s$ %s \quad 1A' % (sf(v1, 3), U, sf(v2, 3), U),
       r'$\mathrm{KE}_1=4.0$ J, $\mathrm{KE}_2=2.0$ J \quad 1M\\$v_1=\sqrt{\dfrac{2(4.0)}{0.40}}=%s$ %s \quad 1A\\$v_2=\sqrt{\dfrac{2(2.0)}{0.80}}=%s$ %s \quad 1A' % (sf(v1, 3), U, sf(v2, 3), U), '1M+1A+1A'),
     P(1, 2, r'用 (b) 的答案驗證動量守恆。', r'Use your answers to (b) to verify that momentum is conserved.',
       r'$(0.40)(%s)=%s$，$(0.80)(%s)=%s$，大小相等、方向相反，總動量為零 \quad 1' % (sf(v1, 3), sf(m1 * v1, 3), sf(v2, 3), sf(m2 * v2, 3)),
       r'$(0.40)(%s)=%s$ and $(0.80)(%s)=%s$: equal and opposite, so the total momentum is zero \quad 1' % (sf(v1, 3), sf(m1 * v1, 3), sf(v2, 3), sf(m2 * v2, 3)), '1')]))
assert sf(m1 * v1, 3) == sf(m2 * v2, 3)

# SQE18 難：移動中的小車向前射擊
M0, u, mb9, vb9 = 12, 0.50, 0.10, 40
v18 = (M0 * u - mb9 * vb9) / (M0 - mb9)
vstop = M0 * u / mb9
Q.append(sq(3,
    r'一輛裝有彈射器的小車（連彈射器及一個 0.10 kg 的球，總質量 12 kg）以 0.50 %s 在光滑路軌上向前移動。彈射器把球向前射出。' % U,
    r'A trolley carrying a launcher (total mass 12 kg, including the launcher and a 0.10 kg ball) moves forwards at 0.50 %s on a smooth track. The launcher fires the ball forwards.' % U,
    [P(2, 3, r'若球離開時的速度是 40 %s 向前（相對於路軌），求小車隨後的速度。' % U, r'If the ball leaves at 40 %s forwards (relative to the track), find the subsequent velocity of the trolley.' % U,
       r'$(12)(0.50)=(0.10)(40)+(11.9)v$ \quad 1M\\$v=%s$ %s 向前 \quad 1A' % (sf(v18, 3), U),
       r'$(12)(0.50)=(0.10)(40)+(11.9)v$ \quad 1M\\$v=%s$ %s forwards \quad 1A' % (sf(v18, 3), U), '1M+1A'),
     P(2, 3, r'球要以多大的速度射出，小車才會在射擊後停下？', r'At what velocity must the ball be fired for the trolley to stop after firing?',
       r'$(12)(0.50)=(0.10)v_b+0$ \quad 1M\\$v_b=%s$ %s 向前 \quad 1A' % (sf(vstop, 2), U),
       r'$(12)(0.50)=(0.10)v_b+0$ \quad 1M\\$v_b=%s$ %s forwards \quad 1A' % (sf(vstop, 2), U), '1M+1A'),
     P(1, 2, r'在 (b) 的情況中，系統的總動能比射擊前大。解釋這些能量從何而來。', r'In the situation of (b), the total KE of the system is greater than before firing. Explain where this energy comes from.',
       r'彈射器儲存的能量（例如彈性勢能）在射擊時轉為動能 \quad 1',
       r'Energy stored in the launcher (e.g. elastic PE) is converted into KE during firing \quad 1', '1')]))


# SQE19 難（圖）：彈開後再碰撞黏合
def fig_e19(L):
    b = PIC + ground(-0.3, 10.2)
    b += cart(3.2, 1.4, 'A', '0.50 kg') + spring(4.6, 5.4, 0.56, n=6) + cart(5.4, 2.0, 'B', '1.5 kg')
    b += cart(0.0, 1.4, 'C', '0.50 kg')
    b += r'\draw[thick,fill=gray!30] (1.4,0.4) rectangle (1.55,0.75);'
    b += r'\node[above right,font=\footnotesize,inner sep=1pt] at (1.55,0.75) {%s};' % tr(('黏土', 'clay'), L)
    return b + END


mA, mB, mC, vB = 0.50, 1.5, 0.50, 0.40
vA = mB * vB / mA
vAC = mA * vA / (mA + mC)
lossE = KE(mA, vA) - KE(mA + mC, vAC)
Q.append(sq(3,
    r'小車 A（0.50 kg）和 B（1.5 kg）靜止在光滑路軌上，中間夾着一條壓縮了的彈簧。小車 C（0.50 kg）靜止在 A 的左方，C 的右端貼有黏土（見圖）。彈簧被釋放後，B 以 0.40 %s 向右移動，A 向左移動，撞向 C 並與 C 黏在一起。' % U,
    r'Trolleys A (0.50 kg) and B (1.5 kg) are at rest on a smooth track with a compressed spring between them. Trolley C (0.50 kg) is at rest to the left of A, with clay on its right end (see the figure). When the spring is released, B moves to the right at 0.40 %s and A moves to the left, hits C and sticks to it.' % U,
    [P(2, 3, r'求 A 撞向 C 前的速率。', r'Find the speed of A before it hits C.',
       r'$0=(1.5)(0.40)-(0.50)v_A$ \quad 1M\\$v_A=%s$ %s \quad 1A' % (sf(vA, 2), U),
       r'$0=(1.5)(0.40)-(0.50)v_A$ \quad 1M\\$v_A=%s$ %s \quad 1A' % (sf(vA, 2), U), '1M+1A'),
     P(2, 3, r'求 A 和 C 黏在一起後的速率。', r'Find the speed of A and C after they stick together.',
       r'$(0.50)(%s)=(1.0)v$ \quad 1M\\$v=%s$ %s \quad 1A' % (sf(vA, 2), sf(vAC, 2), U),
       r'$(0.50)(%s)=(1.0)v$ \quad 1M\\$v=%s$ %s \quad 1A' % (sf(vA, 2), sf(vAC, 2), U), '1M+1A'),
     P(2, 3, r'求 A 與 C 碰撞時損失的動能。', r'Find the kinetic energy lost when A collides with C.',
       r'$\frac{1}{2}(0.50)(%s)^2-\frac{1}{2}(1.0)(%s)^2$ \quad 1M\\$=%s-%s=%s$ J \quad 1A' % (sf(vA, 2), sf(vAC, 2), sf(KE(mA, vA), 2), sf(KE(mA + mC, vAC), 2), sf(lossE, 2)),
       r'$\frac{1}{2}(0.50)(%s)^2-\frac{1}{2}(1.0)(%s)^2$ \quad 1M\\$=%s-%s=%s$ J \quad 1A' % (sf(vA, 2), sf(vAC, 2), sf(KE(mA, vA), 2), sf(KE(mA + mC, vAC), 2), sf(lossE, 2)), '1M+1A')],
    **figs(fig_e19)))

# SQE20 易：從小艇跳上岸跌落水
mp20, mb20, vp20 = 60, 120, 3.0
vb20 = mp20 * vp20 / mb20
Q.append(sq(1,
    r'一個人從一艘停在岸邊、沒有繫好的小艇跳上岸時，往往會跌落水中。',
    r'A person jumping ashore from a small boat that is not tied up often falls into the water.',
    [P(2, 3, r'用動量守恆解釋這個現象。', r'Explain this using conservation of momentum.',
       r'起跳前人和小艇的總動量為零；人向前跳時獲得向前的動量，小艇便獲得大小相等、向後的動量，向後移開 \quad 1\\人用力時有部分能量變成小艇的動能，人的速率比在地面起跳時小，所以跳不到岸上 \quad 1',
       r'The total momentum of the person and boat is zero before the jump; as the person gains forward momentum, the boat gains equal backward momentum and moves away \quad 1\\Part of the energy goes into the boat’s KE, so the person’s speed is less than when jumping from solid ground and he falls short of the shore \quad 1', '1+1'),
     P(2, 3, r'一名 60 kg 的人從一艘 120 kg 的靜止小艇以 3.0 %s 水平跳出。求小艇的反衝速率。' % U, r'A 60 kg person jumps horizontally from a stationary 120 kg boat at 3.0 %s. Find the recoil speed of the boat.' % U,
       r'$0=(60)(3.0)-(120)v$ \quad 1M\\$v=%s$ %s \quad 1A' % (sf(vb20, 2), U),
       r'$0=(60)(3.0)-(120)v$ \quad 1M\\$v=%s$ %s \quad 1A' % (sf(vb20, 2), U), '1M+1A'),
     P(1, 2, r'提出一個避免跌落水中的方法。', r'Suggest one way to avoid falling into the water.',
       r'先把小艇繫好在岸邊（或用較大的小艇），令小艇不會向後移動 \quad 1',
       r'Tie the boat to the shore first (or use a heavier boat) so that it does not move backwards \quad 1', '1')]))

# =====================================================================
# 彈性與非彈性碰撞：SQ（10）
# =====================================================================
T = 'coll'


# SQC1 易（圖）
def fig_c1(L):
    def before(L):
        return ground(-0.3, 8.6) + cart(0.5, 1.8, 'A', '1.0 kg') + varrow(2.5, 3.9, 0.56, '0.80 ' + U) + cart(5.4, 1.8, 'B', '1.0 kg') + \
            r'\node[right,font=\footnotesize] at (7.3,1.1) {%s};' % tr(('靜止', 'at rest'), L)
    def after(L):
        return ground(-0.3, 8.6) + cart(2.8, 1.8, 'A') + cart(4.6, 1.8, 'B') + varrow(6.6, 8.0, 0.56, '?')
    return fig_before_after(L, before, after)


mA, uA, mB = 1.0, 0.80, 1.0
v = mA * uA / (mA + mB)
Q.append(sq(1,
    r'小車 A（1.0 kg）以 0.80 %s 在光滑路軌上撞向靜止的小車 B（1.0 kg）。兩車的相對一端貼有魔術貼，撞後黏在一起（見圖）。' % U,
    r'Trolley A (1.0 kg) moving at 0.80 %s on a smooth track hits stationary trolley B (1.0 kg). Velcro on the facing ends makes them stick together after the collision (see the figure).' % U,
    [P(2, 3, r'求兩車撞後的共同速度。', r'Find the common velocity of the trolleys after the collision.',
       r'$(1.0)(0.80)=(2.0)v$ \quad 1M\\$v=%s$ %s，沿 A 原來的方向 \quad 1A' % (sf(v, 2), U),
       r'$(1.0)(0.80)=(2.0)v$ \quad 1M\\$v=%s$ %s in A’s original direction \quad 1A' % (sf(v, 2), U), '1M+1A'),
     P(2, 3, r'計算碰撞前後的總動能，並說明碰撞是否彈性。', r'Calculate the total KE before and after the collision, and state whether the collision is elastic.',
       r'之前 $=\frac{1}{2}(1.0)(0.80)^2=%s$ J；之後 $=\frac{1}{2}(2.0)(%s)^2=%s$ J \quad 1\\總動能減少，所以是非彈性碰撞 \quad 1' % (sf(KE(mA, uA), 2), sf(v, 2), sf(KE(2.0, v), 2)),
       r'Before $=\frac{1}{2}(1.0)(0.80)^2=%s$ J; after $=\frac{1}{2}(2.0)(%s)^2=%s$ J \quad 1\\The total KE decreases, so the collision is inelastic \quad 1' % (sf(KE(mA, uA), 2), sf(v, 2), sf(KE(2.0, v), 2)), '1+1'),
     P(1, 2, r'損失的動能轉為甚麼形式的能量？', r'Into what forms of energy is the lost KE converted?',
       r'內能（及聲能） \quad 1', r'internal energy (and sound) \quad 1', '1')],
    **figs(fig_c1)))


# SQC2 易（數據表）
mA, uA, vA, mB, vB = 0.40, 2.5, -0.50, 0.60, 2.0
assert abs(mA * uA - (mA * vA + mB * vB)) < 1e-9
K0, K1 = KE(mA, uA), KE(mA, vA) + KE(mB, vB)
assert abs(K0 - K1) < 1e-9


def tab_c2(L):
    if L == 'zh':
        rows = [('小車', ['A', 'B']), ('質量 / kg', ['0.40', '0.60']), ('碰撞前速度 / %s' % U, ['+2.5', '0']), ('碰撞後速度 / %s' % U, ['$-0.50$', '+2.0'])]
    else:
        rows = [('trolley', ['A', 'B']), ('mass / kg', ['0.40', '0.60']), ('velocity before / %s' % U, ['+2.5', '0']), ('velocity after / %s' % U, ['$-0.50$', '+2.0'])]
    return table(rows, hw=4.4)


Q.append(sq(1,
    r'兩輛裝有彈簧緩衝器的小車在光滑路軌上相撞。下表列出碰撞前後的速度（向右為正）。',
    r'Two trolleys fitted with spring buffers collide on a smooth track. The table shows their velocities before and after the collision (rightwards positive).',
    [P(2, 3, r'證明碰撞中總動量守恆。', r'Show that the total momentum is conserved in the collision.',
       r'之前：$(0.40)(2.5)=1.0$ %s \quad 1\\之後：$(0.40)(-0.50)+(0.60)(2.0)=-0.20+1.2=1.0$ %s，相同 \quad 1' % (PU, PU),
       r'Before: $(0.40)(2.5)=1.0$ %s \quad 1\\After: $(0.40)(-0.50)+(0.60)(2.0)=-0.20+1.2=1.0$ %s, the same \quad 1' % (PU, PU), '1+1'),
     P(2, 3, r'判斷這次碰撞是否彈性碰撞，並列出計算。', r'Determine whether the collision is elastic, showing your working.',
       r'之前 $=\frac{1}{2}(0.40)(2.5)^2=%s$ J；之後 $=\frac{1}{2}(0.40)(0.50)^2+\frac{1}{2}(0.60)(2.0)^2=%s$ J \quad 1\\總動能不變，所以是彈性碰撞 \quad 1' % (sf(K0, 3), sf(K1, 3)),
       r'Before $=\frac{1}{2}(0.40)(2.5)^2=%s$ J; after $=\frac{1}{2}(0.40)(0.50)^2+\frac{1}{2}(0.60)(2.0)^2=%s$ J \quad 1\\The total KE is unchanged, so the collision is elastic \quad 1' % (sf(K0, 3), sf(K1, 3)), '1+1')],
    **figs(tab_c2)))


# SQC3 易（圖）：汽車追撞
def fig_c3(L):
    b = PIC + ground(-0.3, 9.5)
    b += cart(0.3, 2.4, '', tr(('汽車 1500 kg', 'car 1500 kg'), L), h=0.7) + varrow(2.9, 4.4, 0.6, '12 ' + U)
    b += cart(5.4, 3.4, '', tr(('客貨車 2500 kg（停定）', 'van 2500 kg (at rest)'), L), h=0.9)
    return b + END


mA, uA, mB = 1500, 12, 2500
v = mA * uA / (mA + mB)
K0, K1 = KE(mA, uA), KE(mA + mB, v)
Q.append(sq(1,
    r'一輛 1500 kg 的汽車以 12 %s 從後撞向一輛停定的 2500 kg 客貨車，兩車撞後扣在一起向前移動（見圖）。' % U,
    r'A 1500 kg car moving at 12 %s crashes into the back of a stationary 2500 kg van, and the two vehicles move forwards locked together (see the figure).' % U,
    [P(2, 3, r'求兩車撞後一刻的速度。', r'Find the velocity of the vehicles just after the collision.',
       r'$(1500)(12)=(4000)v$ \quad 1M\\$v=%s$ %s 向前 \quad 1A' % (sf(v, 2), U),
       r'$(1500)(12)=(4000)v$ \quad 1M\\$v=%s$ %s forwards \quad 1A' % (sf(v, 2), U), '1M+1A'),
     P(2, 3, r'求碰撞中損失的動能。', r'Find the kinetic energy lost in the collision.',
       r'$\frac{1}{2}(1500)(12)^2-\frac{1}{2}(4000)(%s)^2$ \quad 1M\\$=%s$ J \quad 1A' % (sf(v, 2), sci(K0 - K1, 3)),
       r'$\frac{1}{2}(1500)(12)^2-\frac{1}{2}(4000)(%s)^2$ \quad 1M\\$=%s$ J \quad 1A' % (sf(v, 2), sci(K0 - K1, 3)), '1M+1A'),
     P(1, 2, r'寫出損失的動能轉為的兩種能量形式。', r'State two forms of energy into which the lost KE is converted.',
       r'內能（車身變形、溫度上升）、聲能（任答兩項） \quad 1', r'internal energy (deformation, temperature rise), sound energy (any two) \quad 1', '1')],
    **figs(fig_c3)))


# SQC4 中（圖）：子彈嵌入木塊再滑行
def fig_c4(L):
    b = PIC + ground(1.6, 9.4)
    b += r'\draw[thick,fill=white] (3.6,0) rectangle (5.2,1.0); \node at (4.4,0.5) {1.485 kg};'
    b += r'\draw[thick] (0.6,0.4) rectangle (0.9,0.6); \fill (0.9,0.6) -- (1.3,0.5) -- (0.9,0.4) -- cycle;'
    b += r'\node[below,inner sep=4pt] at (0.95,0.4) {15 g};'
    b += varrow(1.5, 3.2, 0.5, '400 ' + U)
    b += r'\draw[decorate,decoration={brace,amplitude=4pt,mirror}] (1.8,-0.25) -- (6.4,-0.25) node[midway,below=5pt,font=\footnotesize] {%s};' % tr(('光滑', 'smooth'), L)
    b += r'\fill[gray!35] (6.4,-0.12) rectangle (9.4,0); \node[below,font=\footnotesize] at (7.9,-0.25) {%s};' % tr(('粗糙', 'rough'), L)
    return b + END


mb_, ub, Mb = 0.015, 400, 1.485
v = mb_ * ub / (mb_ + Mb)
K0, K1 = KE(mb_, ub), KE(mb_ + Mb, v)
fr = 6.0
dist = K1 / fr
Q.append(sq(2,
    r'一顆 15 g 的子彈以 400 %s 水平射入一塊靜止在光滑水平面上的 1.485 kg 木塊，並留在木塊內（見圖）。木塊隨後滑上一段粗糙的水平面，所受摩擦力恆定為 6.0 N。' % U,
    r'A 15 g bullet travelling horizontally at 400 %s hits a 1.485 kg wooden block at rest on a smooth horizontal surface and stays inside it (see the figure). The block then slides onto a rough horizontal surface where the friction is constant at 6.0 N.' % U,
    [P(2, 3, r'求子彈射入後木塊的速度。', r'Find the velocity of the block after the bullet becomes embedded.',
       r'$(0.015)(400)=(1.5)v$ \quad 1M\\$v=%s$ %s \quad 1A' % (sf(v, 2), U),
       r'$(0.015)(400)=(1.5)v$ \quad 1M\\$v=%s$ %s \quad 1A' % (sf(v, 2), U), '1M+1A'),
     P(2, 3, r'子彈原有動能中，有多少百分比在碰撞中損失？', r'What percentage of the bullet’s original KE is lost in the collision?',
       r'之前 $=\frac{1}{2}(0.015)(400)^2=%s$ J；之後 $=\frac{1}{2}(1.5)(%s)^2=%s$ J \quad 1M\\損失 $=\dfrac{%s-%s}{%s}\times100%%=%s%%$ \quad 1A' % (sf(K0, 4), sf(v, 2), sf(K1, 2), sf(K0, 4), sf(K1, 2), sf(K0, 4), sf((K0 - K1) / K0 * 100, 2)),
       r'Before $=\frac{1}{2}(0.015)(400)^2=%s$ J; after $=\frac{1}{2}(1.5)(%s)^2=%s$ J \quad 1M\\Loss $=\dfrac{%s-%s}{%s}\times100%%=%s%%$ \quad 1A' % (sf(K0, 4), sf(v, 2), sf(K1, 2), sf(K0, 4), sf(K1, 2), sf(K0, 4), sf((K0 - K1) / K0 * 100, 2)), '1M+1A'),
     P(2, 3, r'求木塊在粗糙水平面上滑行的距離。', r'Find the distance the block slides on the rough surface.',
       r'摩擦力作功 = 木塊的動能：$6.0s=%s$ \quad 1M\\$s=%s$ m \quad 1A' % (sf(K1, 2), sf(dist, 2)),
       r'Work done by friction = KE of the block: $6.0s=%s$ \quad 1M\\$s=%s$ m \quad 1A' % (sf(K1, 2), sf(dist, 2)), '1M+1A')],
    **figs(fig_c4)))
assert sf(dist, 2) == '2.0'


# SQC5 中（圖）：迎面相撞
def fig_c5(L):
    def before(L):
        return ground(-0.3, 8.6) + cart(0.0, 1.8, 'A', '3.0 kg') + varrow(2.05, 3.35, 0.56, '2.0 ' + U) + cart(6.4, 1.8, 'B', '2.0 kg') + \
            varrow(6.15, 4.85, 0.56, '3.0 ' + U)
    def after(L):
        return ground(-0.3, 8.6) + cart(1.6, 1.8, 'A') + varrow(1.35, 0.05, 0.56, '1.0 ' + U) + cart(4.6, 1.8, 'B') + varrow(6.65, 7.95, 0.56, '?')
    return fig_before_after(L, before, after)


mA, uA, mB, uB, vA = 3.0, 2.0, 2.0, -3.0, -1.0
vB = (mA * uA + mB * uB - mA * vA) / mB
K0, K1 = KE(mA, uA) + KE(mB, uB), KE(mA, vA) + KE(mB, vB)
Q.append(sq(2,
    r'小車 A（3.0 kg）以 2.0 %s 向右移動，小車 B（2.0 kg）以 3.0 %s 向左移動，兩車在光滑路軌上迎面相撞。碰撞後 A 以 1.0 %s 向左移動（見圖）。' % (U, U, U),
    r'Trolley A (3.0 kg) moves to the right at 2.0 %s and trolley B (2.0 kg) moves to the left at 3.0 %s. They collide head-on on a smooth track. After the collision A moves to the left at 1.0 %s (see the figure).' % (U, U, U),
    [P(2, 3, r'求碰撞後 B 的速度。', r'Find the velocity of B after the collision.',
       r'取向右為正：$(3.0)(2.0)+(2.0)(-3.0)=(3.0)(-1.0)+(2.0)v_B$ \quad 1M\\$v_B=%s$ %s 向右 \quad 1A' % (sf(vB, 2), U),
       r'Rightwards positive: $(3.0)(2.0)+(2.0)(-3.0)=(3.0)(-1.0)+(2.0)v_B$ \quad 1M\\$v_B=%s$ %s to the right \quad 1A' % (sf(vB, 2), U), '1M+1A'),
     P(2, 3, r'求碰撞中損失的動能。', r'Find the KE lost in the collision.',
       r'之前 $=\frac{1}{2}(3.0)(2.0)^2+\frac{1}{2}(2.0)(3.0)^2=%s$ J；之後 $=\frac{1}{2}(3.0)(1.0)^2+\frac{1}{2}(2.0)(%s)^2=%s$ J \quad 1M\\損失 $=%s$ J \quad 1A' % (sf(K0, 2), sf(vB, 2), sf(K1, 3), sf(K0 - K1, 4)),
       r'Before $=\frac{1}{2}(3.0)(2.0)^2+\frac{1}{2}(2.0)(3.0)^2=%s$ J; after $=\frac{1}{2}(3.0)(1.0)^2+\frac{1}{2}(2.0)(%s)^2=%s$ J \quad 1M\\Loss $=%s$ J \quad 1A' % (sf(K0, 2), sf(vB, 2), sf(K1, 3), sf(K0 - K1, 4)), '1M+1A'),
     P(2, 3, r'若兩車碰撞時黏在一起，預測碰撞後的運動，並說明損失的動能有何改變。', r'If the trolleys stuck together on collision, predict their motion afterwards and state how the KE lost would change.',
       r'總動量為零，所以兩車黏合後靜止 \quad 1\\全部 %s J 動能損失，損失比原來多 \quad 1' % sf(K0, 2),
       r'The total momentum is zero, so the combined trolleys would be at rest \quad 1\\All %s J of KE would be lost, more than before \quad 1' % sf(K0, 2), '1+1')],
    **figs(fig_c5)))

# SQC6 中：桌球
m, u, v1, v2 = 0.17, 2.0, 0.10, 1.9
K0, K1 = KE(m, u), KE(m, v1) + KE(m, v2)
Q.append(sq(2,
    r'在桌球遊戲中，一個 0.17 kg 的白球以 2.0 %s 正面撞向一個質量相同、靜止的紅球。' % U,
    r'In a game of snooker, a 0.17 kg white ball moving at 2.0 %s hits an identical stationary red ball head-on.' % U,
    [P(2, 3, r'若碰撞後白球立即停下，求紅球的速度。', r'If the white ball stops immediately after the collision, find the velocity of the red ball.',
       r'$(0.17)(2.0)=0+(0.17)v$ \quad 1M\\$v=2.0$ %s，沿白球原來的方向 \quad 1A' % U,
       r'$(0.17)(2.0)=0+(0.17)v$ \quad 1M\\$v=2.0$ %s in the white ball’s original direction \quad 1A' % U, '1M+1A'),
     P(1, 2, r'說明 (a) 中的碰撞是否彈性碰撞。', r'State whether the collision in (a) is elastic.',
       r'是；動能由白球全部轉給紅球，總動能不變 \quad 1', r'Yes; all the KE is transferred from the white ball to the red ball, so the total KE is unchanged \quad 1', '1'),
     P(2, 3, r'實際上，碰撞後白球以 0.10 %s、紅球以 1.9 %s 沿同一方向移動。求碰撞中損失的動能。' % (U, U), r'In practice, after the collision the white ball moves at 0.10 %s and the red ball at 1.9 %s in the same direction. Find the KE lost in the collision.' % (U, U),
       r'之前 $=\frac{1}{2}(0.17)(2.0)^2=%s$ J；之後 $=\frac{1}{2}(0.17)(0.10^2+1.9^2)=%s$ J \quad 1M\\損失 $=%s$ J \quad 1A' % (sf(K0, 2), sf(K1, 3), sf(K0 - K1, 2)),
       r'Before $=\frac{1}{2}(0.17)(2.0)^2=%s$ J; after $=\frac{1}{2}(0.17)(0.10^2+1.9^2)=%s$ J \quad 1M\\Loss $=%s$ J \quad 1A' % (sf(K0, 2), sf(K1, 3), sf(K0 - K1, 2)), '1M+1A')]))
assert abs(m * u - m * (v1 + v2)) < 1e-12

# SQC7 中（v–t 圖）
mA7, uA7, vA7, vB7, dt7 = 0.50, 0.60, 0.10, 0.50, 0.2
mB7 = mA7 * (uA7 - vA7) / vB7
K0, K1 = KE(mA7, uA7), KE(mA7, vA7) + KE(mB7, vB7)
F7 = mB7 * vB7 / dt7
ser_c7 = [([(0, uA7), (0.4, uA7), (0.6, vA7), (1.0, vA7)], 'A', (0.85, vA7), 'above'),
          ([(0, 0), (0.4, 0), (0.6, vB7), (1.0, vB7)], 'B', (0.85, vB7), 'above')]
Q.append(sq(2,
    r'小車 A（0.50 kg）在光滑路軌上撞向靜止的小車 B。下圖顯示兩車的速度–時間關係線圖；兩車在 $t=0.4$ s 至 $t=0.6$ s 期間互相接觸。',
    r'Trolley A (0.50 kg) collides with stationary trolley B on a smooth track. The figure shows the velocity–time graphs of the two trolleys; they are in contact from $t=0.4$ s to $t=0.6$ s.',
    [P(2, 3, r'求 B 的質量。', r'Find the mass of B.',
       r'$(0.50)(0.60)=(0.50)(0.10)+m_B(0.50)$ \quad 1M\\$m_B=%s$ kg \quad 1A' % sf(mB7, 2),
       r'$(0.50)(0.60)=(0.50)(0.10)+m_B(0.50)$ \quad 1M\\$m_B=%s$ kg \quad 1A' % sf(mB7, 2), '1M+1A'),
     P(3, 4, r'判斷這次碰撞是否彈性碰撞，並列出計算。', r'Determine whether the collision is elastic, showing your working.',
       r'之前 $=\frac{1}{2}(0.50)(0.60)^2=%s$ J \quad 1\\之後 $=\frac{1}{2}(0.50)(0.10)^2+\frac{1}{2}(%s)(0.50)^2=%s$ J \quad 1\\總動能減少，所以是非彈性碰撞 \quad 1' % (sf(K0, 2), sf(mB7, 2), sf(K1, 2)),
       r'Before $=\frac{1}{2}(0.50)(0.60)^2=%s$ J \quad 1\\After $=\frac{1}{2}(0.50)(0.10)^2+\frac{1}{2}(%s)(0.50)^2=%s$ J \quad 1\\The total KE decreases, so the collision is inelastic \quad 1' % (sf(K0, 2), sf(mB7, 2), sf(K1, 2)), '1+1+1'),
     P(2, 3, r'求碰撞期間 A 對 B 的平均力。', r'Find the average force exerted by A on B during the collision.',
       r'$F=\dfrac{\Delta p}{\Delta t}=\dfrac{(%s)(0.50)}{0.2}$ \quad 1M\\$=%s$ N \quad 1A' % (sf(mB7, 2), sf(F7, 3)),
       r'$F=\dfrac{\Delta p}{\Delta t}=\dfrac{(%s)(0.50)}{0.2}$ \quad 1M\\$=%s$ N \quad 1A' % (sf(mB7, 2), sf(F7, 3)), '1M+1A')],
    **figs(vtgraph, ser_c7, 1.0, 0.1, 0.0, 0.7, 0.1, vfmt='%.1f')))

# SQC8 中：緩衝器 vs 黏土；描述實驗
Q.append(sq(2,
    r'一名學生想研究兩輛小車相撞是否彈性碰撞。她有兩種方法令小車相撞：(I) 兩車的相對一端裝有彈簧緩衝器；(II) 兩車的相對一端貼上黏土。',
    r'A student wants to investigate whether a collision between two trolleys is elastic. She has two ways of making them collide: (I) fitting spring buffers on the facing ends, and (II) sticking clay on the facing ends.',
    [P(2, 3, r'哪一種方法的碰撞較接近彈性碰撞？解釋你的答案。', r'Which method gives a collision closer to elastic? Explain your answer.',
       r'(I) \quad 1\\彈簧壓縮時儲存彈性勢能，之後幾乎全部轉回動能；黏土會永久變形，大部分動能轉為內能 \quad 1',
       r'(I) \quad 1\\The spring stores elastic PE when compressed and returns almost all of it as KE; the clay deforms permanently and most of the KE becomes internal energy \quad 1', '1+1'),
     P(3, 4, r'描述她可以怎樣用實驗判斷碰撞是否彈性。', r'Describe how she could determine experimentally whether the collision is elastic.',
       r'量度兩車的質量，在已補償摩擦的路軌上進行碰撞 \quad 1\\用光門（或運動感測器）量度兩車碰撞前後的速度 \quad 1\\計算碰撞前後的總動能 $\sum\frac{1}{2}mv^2$，若兩者相等（在實驗誤差內）則為彈性碰撞 \quad 1',
       r'Measure the masses of the trolleys and carry out the collision on a friction-compensated runway \quad 1\\Measure the velocities of both trolleys before and after the collision using light gates (or motion sensors) \quad 1\\Calculate the total KE $\sum\frac{1}{2}mv^2$ before and after; if they are equal (within experimental error), the collision is elastic \quad 1', '1+1+1')]))

# SQC9 難：檢查結果是否可能
mA, uA, mB = 2.0, 5.0, 3.0
K0 = KE(mA, uA)
vB9 = (mA * uA + mA * 1.0) / mB
K9 = KE(mA, 1.0) + KE(mB, vB9)
vst = mA * uA / (mA + mB)
Lmax9 = K0 - KE(mA + mB, vst)
assert abs(K9 - K0) < 1e-9
Q.append(sq(3,
    r'小車 A（2.0 kg）以 5.0 %s 在光滑路軌上撞向靜止的小車 B（3.0 kg）。' % U,
    r'Trolley A (2.0 kg) moving at 5.0 %s on a smooth track collides with stationary trolley B (3.0 kg).' % U,
    [P(2, 3, r'一名學生聲稱碰撞後 A 以 2.0 %s 反彈，而 B 以 4.0 %s 向前移動。用計算說明這是不可能的。' % (U, U), r'A student claims that after the collision A rebounds at 2.0 %s and B moves forwards at 4.0 %s. Use calculations to show that this is impossible.' % (U, U),
       r'之前總動量 $=(2.0)(5.0)=10$ %s \quad 1\\之後 $=(2.0)(-2.0)+(3.0)(4.0)=8.0$ %s，不相等，動量不守恆，所以不可能 \quad 1' % (PU, PU),
       r'Total momentum before $=(2.0)(5.0)=10$ %s \quad 1\\After $=(2.0)(-2.0)+(3.0)(4.0)=8.0$ %s, not equal, so momentum is not conserved and it is impossible \quad 1' % (PU, PU), '1+1'),
     P(3, 4, r'若碰撞後 A 以 1.0 %s 反彈，求 B 的速度，並判斷碰撞是否彈性。' % U, r'If A rebounds at 1.0 %s after the collision, find the velocity of B and determine whether the collision is elastic.' % U,
       r'$10=(2.0)(-1.0)+(3.0)v_B$，$v_B=%s$ %s 向前 \quad 1M+1A\\之後總動能 $=\frac{1}{2}(2.0)(1.0)^2+\frac{1}{2}(3.0)(%s)^2=%s$ J，等於之前的 %s J，所以是彈性碰撞 \quad 1' % (sf(vB9, 2), U, sf(vB9, 2), sf(K9, 2), sf(K0, 2)),
       r'$10=(2.0)(-1.0)+(3.0)v_B$, $v_B=%s$ %s forwards \quad 1M+1A\\Total KE after $=\frac{1}{2}(2.0)(1.0)^2+\frac{1}{2}(3.0)(%s)^2=%s$ J, equal to the %s J before, so the collision is elastic \quad 1' % (sf(vB9, 2), U, sf(vB9, 2), sf(K9, 2), sf(K0, 2)), '1M+1A+1'),
     P(2, 3, r'求這兩輛小車相撞時可能損失的最大動能。', r'Find the maximum possible loss of KE when these two trolleys collide.',
       r'兩車黏在一起時損失最多：$v=\dfrac{10}{5.0}=%s$ %s \quad 1M\\最大損失 $=%s-\frac{1}{2}(5.0)(%s)^2=%s$ J \quad 1A' % (sf(vst, 2), U, sf(K0, 2), sf(vst, 2), sf(Lmax9, 2)),
       r'The loss is greatest when they stick together: $v=\dfrac{10}{5.0}=%s$ %s \quad 1M\\Maximum loss $=%s-\frac{1}{2}(5.0)(%s)^2=%s$ J \quad 1A' % (sf(vst, 2), U, sf(K0, 2), sf(vst, 2), sf(Lmax9, 2)), '1M+1A')]))


# SQC10 難（圖）：衝擊擺
def fig_c10b(L):
    b = PIC
    b += r'\fill[gray!35] (2.6,3.0) rectangle (6.2,3.2); \draw[thick] (2.6,3.0) -- (6.2,3.0);'
    b += r'\draw (3.6,3.0) -- (3.6,0.9) (4.8,3.0) -- (4.8,0.9);'
    b += r'\draw[thick,fill=white] (3.4,0.3) rectangle (5.0,0.9); \node at (4.2,0.6) {1.99 kg};'
    b += r'\draw[dashed] (3.6,3.0) -- (5.39,1.9) (4.8,3.0) -- (6.59,1.9); \draw[dashed] (5.19,1.3) rectangle (6.79,1.9);'
    b += r'\draw[gray] (5.0,0.3) -- (7.7,0.3) (6.79,1.3) -- (7.7,1.3);'
    b += r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (7.5,0.3) -- (7.5,1.3);'
    b += r'\node[right] at (7.6,0.8) {$h=0.20$ m};'
    b += r'\draw[thick] (0.2,0.5) rectangle (0.5,0.7); \fill (0.5,0.7) -- (0.9,0.6) -- (0.5,0.5) -- cycle;'
    b += r'\node[below,inner sep=4pt] at (0.55,0.5) {10 g};'
    b += varrow(1.1, 2.9, 0.6, '$u$')
    return b + END


mb10, Mb10, h10 = 0.010, 1.99, 0.20
vc = math.sqrt(2 * G * h10)
ub10 = (mb10 + Mb10) * vc / mb10
Q.append(sq(3,
    r'一塊 1.99 kg 的木塊用兩條輕繩吊着，靜止不動。一顆 10 g 的子彈以速率 $u$ 水平射入木塊並留在木塊內，木塊隨即擺起，重心最多升高了 0.20 m（見圖）。取 $g=9.81$ m s$^{-2}$，忽略空氣阻力。',
    r'A 1.99 kg wooden block hangs at rest from two light strings. A 10 g bullet travelling horizontally at speed $u$ hits the block and stays inside it. The block swings up, and its centre of gravity rises by at most 0.20 m (see the figure). Take $g=9.81$ m s$^{-2}$ and neglect air resistance.',
    [P(2, 3, r'求子彈射入後一刻木塊（連子彈）的速率。', r'Find the speed of the block (with the bullet) just after the bullet becomes embedded.',
       r'$\frac{1}{2}mv^2=mgh$ \quad 1M\\$v=\sqrt{2(9.81)(0.20)}=%s$ %s \quad 1A' % (sf(vc, 3), U),
       r'$\frac{1}{2}mv^2=mgh$ \quad 1M\\$v=\sqrt{2(9.81)(0.20)}=%s$ %s \quad 1A' % (sf(vc, 3), U), '1M+1A'),
     P(2, 3, r'求 $u$。', r'Find $u$.',
       r'$(0.010)u=(2.00)(%s)$ \quad 1M\\$u=%s$ %s \quad 1A' % (sf(vc, 3), sf(ub10, 3), U),
       r'$(0.010)u=(2.00)(%s)$ \quad 1M\\$u=%s$ %s \quad 1A' % (sf(vc, 3), sf(ub10, 3), U), '1M+1A'),
     P(2, 3, r'一名學生用「子彈的動能 = 木塊和子彈升高後的重力勢能」計算 $u$。解釋為何這個方法錯誤。', r'A student calculates $u$ using “KE of the bullet = gain in GPE of the block and bullet”. Explain why this method is wrong.',
       r'子彈射入木塊是非彈性碰撞，大部分動能轉為內能和聲能 \quad 1\\碰撞中只有動量守恆；碰撞後的擺動過程才可用機械能守恆 \quad 1',
       r'The bullet embedding in the block is an inelastic collision; most of the KE becomes internal energy and sound \quad 1\\Only momentum is conserved in the collision; conservation of mechanical energy applies only to the swing after the collision \quad 1', '1+1')],
    **figs(fig_c10b)))

# =====================================================================
# 爆炸與彈開：S（13）
# =====================================================================
T = 'expl'

M, m, v = 0.80, 0.0050, 16
V = m * v / M
Q.append(s(1, 2, 3,
    r'一支 0.80 kg 的玩具槍原本靜止，射出一枚 5.0 g 的軟彈，軟彈速率為 16 %s。求玩具槍的反衝速率。' % U,
    r'A toy gun of mass 0.80 kg, initially at rest, fires a 5.0 g foam dart at 16 %s. Find the recoil speed of the toy gun.' % U,
    r'$0=(0.0050)(16)-(0.80)V$ \quad 1M\\$V=%s$ %s \quad 1A' % (sf(V, 2), U),
    r'$0=(0.0050)(16)-(0.80)V$ \quad 1M\\$V=%s$ %s \quad 1A' % (sf(V, 2), U)))

mA, mB, vA = 55, 66, 1.2
vB = mA * vA / mB
Q.append(s(1, 2, 3,
    r'兩名溜冰者（55 kg 和 66 kg）靜止站在光滑冰面上，互相推開後，55 kg 的溜冰者以 1.2 %s 滑行。求 66 kg 溜冰者的速率。' % U,
    r'Two skaters (55 kg and 66 kg) stand at rest on smooth ice and push each other apart. The 55 kg skater glides away at 1.2 %s. Find the speed of the 66 kg skater.' % U,
    r'$0=(55)(1.2)-(66)v$ \quad 1M\\$v=%s$ %s \quad 1A' % (sf(vB, 2), U),
    r'$0=(55)(1.2)-(66)v$ \quad 1M\\$v=%s$ %s \quad 1A' % (sf(vB, 2), U)))

m1, m2, v1 = 0.50, 1.5, 9.0
v2 = m1 * v1 / m2
Q.append(s(1, 2, 3,
    r'一個靜止的 2.0 kg 物體爆炸，分裂成 0.50 kg 和 1.5 kg 兩塊。0.50 kg 的一塊以 9.0 %s 向東移動。求 1.5 kg 一塊的速度。' % U,
    r'A stationary 2.0 kg object explodes into two pieces of 0.50 kg and 1.5 kg. The 0.50 kg piece moves east at 9.0 %s. Find the velocity of the 1.5 kg piece.' % U,
    r'$0=(0.50)(9.0)+(1.5)v$ \quad 1M\\$v=-%s$ %s，即 %s %s 向西 \quad 1A' % (sf(v2, 2), U, sf(v2, 2), U),
    r'$0=(0.50)(9.0)+(1.5)v$ \quad 1M\\$v=-%s$ %s, i.e. %s %s due west \quad 1A' % (sf(v2, 2), U, sf(v2, 2), U)))

mL, mH, EH = 0.25, 0.75, 0.12
EL = EH * mH / mL
Q.append(s(1, 2, 3,
    r'兩輛小車（0.25 kg 和 0.75 kg）由靜止被彈簧彈開。0.75 kg 小車的動能是 0.12 J。求 0.25 kg 小車的動能。',
    r'Two trolleys (0.25 kg and 0.75 kg) are pushed apart from rest by a spring. The KE of the 0.75 kg trolley is 0.12 J. Find the KE of the 0.25 kg trolley.',
    r'動量大小相同，$\mathrm{KE}=\dfrac{p^2}{2m}\propto\dfrac{1}{m}$ \quad 1M\\$\mathrm{KE}=0.12\times\dfrac{0.75}{0.25}=%s$ J \quad 1A' % sf(EL, 2),
    r'Equal momentum magnitudes, so $\mathrm{KE}=\dfrac{p^2}{2m}\propto\dfrac{1}{m}$ \quad 1M\\$\mathrm{KE}=0.12\times\dfrac{0.75}{0.25}=%s$ J \quad 1A' % sf(EL, 2)))

mA, mB, vA = 0.30, 0.45, 0.90
vB = mA * vA / mB
E_ = KE(mA, vA) + KE(mB, vB)
Q.append(s(2, 3, 4,
    r'兩輛小車（0.30 kg 和 0.45 kg）靜止在光滑路軌上，中間夾着一條壓縮了的彈簧。釋放後，0.30 kg 的小車以 0.90 %s 移動。假設彈簧的彈性勢能全部轉為動能，求彈簧原本儲存的能量。' % U,
    r'Two trolleys (0.30 kg and 0.45 kg) are at rest on a smooth track with a compressed spring between them. After release, the 0.30 kg trolley moves at 0.90 %s. Assuming all the elastic PE becomes KE, find the energy originally stored in the spring.' % U,
    r'$(0.45)v=(0.30)(0.90)$，$v=%s$ %s \quad 1M\\$E=\frac{1}{2}(0.30)(0.90)^2+\frac{1}{2}(0.45)(%s)^2$ \quad 1M\\$=%s$ J \quad 1A' % (sf(vB, 2), U, sf(vB, 2), sf(E_, 3)),
    r'$(0.45)v=(0.30)(0.90)$, $v=%s$ %s \quad 1M\\$E=\frac{1}{2}(0.30)(0.90)^2+\frac{1}{2}(0.45)(%s)^2$ \quad 1M\\$=%s$ J \quad 1A' % (sf(vB, 2), U, sf(vB, 2), sf(E_, 3))))

M0, u, m1, v1 = 1.6, 5.0, 0.60, 12
v2 = (M0 * u - m1 * v1) / (M0 - m1)
Q.append(s(2, 2, 3,
    r'一個 1.6 kg 的物體以 5.0 %s 向東移動時分裂成兩塊。0.60 kg 的一塊以 12 %s 向東移動。求另一塊（1.0 kg）的速度。' % (U, U),
    r'A 1.6 kg object moving east at 5.0 %s splits into two pieces. The 0.60 kg piece moves east at 12 %s. Find the velocity of the other piece (1.0 kg).' % (U, U),
    r'$(1.6)(5.0)=(0.60)(12)+(1.0)v$ \quad 1M\\$v=%s$ %s 向東 \quad 1A' % (sf(v2, 2), U),
    r'$(1.6)(5.0)=(0.60)(12)+(1.0)v$ \quad 1M\\$v=%s$ %s due east \quad 1A' % (sf(v2, 2), U)))

mp, mcn, ma, va = 65, 25, 3.0, 4.5
V = ma * va / (mp + mcn)
Q.append(s(2, 2, 3,
    r'一名 65 kg 的人坐在一艘靜止的 25 kg 獨木舟上，把一個 3.0 kg 的錨以 4.5 %s 水平擲出。忽略水的阻力，求人和獨木舟的反衝速率。' % U,
    r'A 65 kg person sits in a stationary 25 kg canoe and throws a 3.0 kg anchor horizontally at 4.5 %s. Neglecting water resistance, find the recoil speed of the person and the canoe.' % U,
    r'$0=(3.0)(4.5)-(65+25)V$ \quad 1M\\$V=%s$ %s \quad 1A' % (sf(V, 2), U),
    r'$0=(3.0)(4.5)-(65+25)V$ \quad 1M\\$V=%s$ %s \quad 1A' % (sf(V, 2), U)))

rate, vw = 12, 25
Q.append(s(2, 2, 3,
    r'一條消防喉每秒噴出 12 kg 的水，水離開喉嘴時的速率為 25 %s。求消防員須施加多大的平均力才能使喉嘴保持不動。' % U,
    r'A fire hose ejects 12 kg of water per second, leaving the nozzle at 25 %s. Find the average force the firefighters must exert to hold the nozzle stationary.' % U,
    r'每秒水獲得的動量 $=(12)(25)$ \quad 1M\\$F=\dfrac{\Delta p}{\Delta t}=%s$ N \quad 1A' % sf(rate * vw, 2),
    r'Momentum given to the water per second $=(12)(25)$ \quad 1M\\$F=\dfrac{\Delta p}{\Delta t}=%s$ N \quad 1A' % sf(rate * vw, 2)))

M0, u, m1, v1 = 900, 2400, 600, 2350
v2 = (M0 * u - m1 * v1) / (M0 - m1)
Q.append(s(2, 2, 3,
    r'一艘 900 kg 的太空船以 2400 %s 在太空中飛行，然後分離成兩部分：600 kg 的推進艙分離後以 2350 %s 沿原來方向移動。求 300 kg 載人艙的速度。' % (U, U),
    r'A 900 kg spacecraft travels through space at 2400 %s and then separates into two parts. The 600 kg propulsion module moves at 2350 %s in the original direction after separation. Find the velocity of the 300 kg crew capsule.' % (U, U),
    r'$(900)(2400)=(600)(2350)+(300)v$ \quad 1M\\$v=%s$ %s，沿原來方向 \quad 1A' % (sf(v2, 2), U),
    r'$(900)(2400)=(600)(2350)+(300)v$ \quad 1M\\$v=%s$ %s in the original direction \quad 1A' % (sf(v2, 2), U)))
assert abs(v2 - 2500) < 1e-9

mg_, mcart, vg_ = 40, 20, 1.5
vc_ = mg_ * vg_ / mcart
Q.append(s(2, 2, 3,
    r'一名 40 kg 的女孩站在一輛靜止的 20 kg 手推車上，然後以 1.5 %s 水平向後跳離手推車。忽略摩擦，求手推車的速度。' % U,
    r'A 40 kg girl stands on a stationary 20 kg trolley and then jumps horizontally backwards off it at 1.5 %s. Neglecting friction, find the velocity of the trolley.' % U,
    r'$0=(40)(-1.5)+(20)v$ \quad 1M\\$v=%s$ %s 向前 \quad 1A' % (sf(vc_, 2), U),
    r'$0=(40)(-1.5)+(20)v$ \quad 1M\\$v=%s$ %s forwards \quad 1A' % (sf(vc_, 2), U)))

m1, m2, E = 2.0, 3.0, 30
E2 = E * m1 / (m1 + m2)
v2 = math.sqrt(2 * E2 / m2)
Q.append(s(3, 3, 4,
    r'一個靜止的物體爆炸，分裂成 2.0 kg 和 3.0 kg 兩塊，沿相反方向移動。爆炸使兩塊共獲得 30 J 動能。求 3.0 kg 一塊的速率。',
    r'A stationary object explodes into two pieces of 2.0 kg and 3.0 kg which move in opposite directions. The explosion gives them a total KE of 30 J. Find the speed of the 3.0 kg piece.',
    r'動量大小相同，$\mathrm{KE}\propto\dfrac{1}{m}$：$\mathrm{KE}_3=30\times\dfrac{2.0}{5.0}=%s$ J \quad 1M\\$\frac{1}{2}(3.0)v^2=%s$ \quad 1M\\$v=%s$ %s \quad 1A' % (sf(E2, 2), sf(E2, 2), sf(v2, 3), U),
    r'Equal momentum magnitudes, $\mathrm{KE}\propto\dfrac{1}{m}$: $\mathrm{KE}_3=30\times\dfrac{2.0}{5.0}=%s$ J \quad 1M\\$\frac{1}{2}(3.0)v^2=%s$ \quad 1M\\$v=%s$ %s \quad 1A' % (sf(E2, 2), sf(E2, 2), sf(v2, 3), U)))

M0, u, v1 = 0.90, 18, -6.0
m1 = m2 = M0 / 2
v2 = (M0 * u - m1 * v1) / m2
Q.append(s(3, 3, 4,
    r'一枚 0.90 kg 的煙花在最高點以 18 %s 水平移動時爆炸，分成質量相等的兩半。爆炸後一刻，其中一半以 6.0 %s 水平向後移動。求另一半的速度，並求爆炸使總動能增加了多少。' % (U, U),
    r'At its highest point, a 0.90 kg firework moving horizontally at 18 %s explodes into two halves of equal mass. Just after the explosion, one half moves horizontally backwards at 6.0 %s. Find the velocity of the other half and the increase in total KE caused by the explosion.' % (U, U),
    r'$(0.90)(18)=(0.45)(-6.0)+(0.45)v$，$v=%s$ %s 向前 \quad 1M+1A\\增加 $=\frac{1}{2}(0.45)(6.0^2+%s^2)-\frac{1}{2}(0.90)(18)^2=%s$ J \quad 1A' % (sf(v2, 2), U, sf(v2, 2), sf(KE(m1, v1) + KE(m2, v2) - KE(M0, u), 3)),
    r'$(0.90)(18)=(0.45)(-6.0)+(0.45)v$, $v=%s$ %s forwards \quad 1M+1A\\Increase $=\frac{1}{2}(0.45)(6.0^2+%s^2)-\frac{1}{2}(0.90)(18)^2=%s$ J \quad 1A' % (sf(v2, 2), U, sf(v2, 2), sf(KE(m1, v1) + KE(m2, v2) - KE(M0, u), 3))))
assert abs(v2 - 42) < 1e-9

mH, mL, sH = 2.4, 0.80, 0.15
sL = sH * (mH / mL) ** 2
Q.append(s(3, 3, 4,
    r'兩塊以相同物料造成的木塊（2.4 kg 和 0.80 kg）在同一粗糙水平地面上由靜止被彈簧彈開，2.4 kg 的木塊滑行了 0.15 m 後停下。假設兩木塊的減速度相同，求 0.80 kg 木塊滑行的距離。',
    r'Two blocks of the same material (2.4 kg and 0.80 kg) on the same rough horizontal floor are pushed apart from rest by a spring. The 2.4 kg block slides 0.15 m before stopping. Assuming both blocks have the same deceleration, find the distance slid by the 0.80 kg block.',
    r'$\dfrac{v_L}{v_H}=\dfrac{2.4}{0.80}=3$ \quad 1M\\$v^2=2as$，$a$ 相同，$s\propto v^2$ \quad 1M\\$s=0.15\times3^2=%s$ m \quad 1A' % sf(sL, 3),
    r'$\dfrac{v_L}{v_H}=\dfrac{2.4}{0.80}=3$ \quad 1M\\$v^2=2as$ with the same $a$, so $s\propto v^2$ \quad 1M\\$s=0.15\times3^2=%s$ m \quad 1A' % sf(sL, 3)))

# =====================================================================
# 彈性與非彈性碰撞：S（7）
# =====================================================================
T = 'coll'

mA, uA, mB = 0.25, 2.4, 0.35
v = mA * uA / (mA + mB)
assert abs(v - 1.0) < 1e-9
Q.append(s(1, 2, 3,
    r'一卡 0.25 kg 的玩具火車車卡以 2.4 %s 在水平路軌上撞向一卡靜止的 0.35 kg 車卡，兩卡扣在一起。摩擦力可略去不計。求兩卡的共同速率。' % U,
    r'A 0.25 kg toy train wagon moving at 2.4 %s on a horizontal track hits a stationary 0.35 kg wagon and the two couple together. Friction is negligible. Find their common speed.' % U,
    r'$(0.25)(2.4)=(0.60)v$ \quad 1M\\$v=%s$ %s \quad 1A' % (sf(v, 2), U),
    r'$(0.25)(2.4)=(0.60)v$ \quad 1M\\$v=%s$ %s \quad 1A' % (sf(v, 2), U)))

mA, uA, mB, vA, vB = 1.2, 2.0, 0.80, 0.40, 2.4
assert abs(mA * uA - mA * vA - mB * vB) < 1e-9
K0, K1 = KE(mA, uA), KE(mA, vA) + KE(mB, vB)
assert abs(K0 - K1) < 1e-9
Q.append(s(1, 2, 3,
    r'小車 A（1.2 kg）以 2.0 %s 撞向靜止的小車 B（0.80 kg）。碰撞後 A 以 0.40 %s、B 以 2.4 %s 沿同一方向移動。判斷這次碰撞是否彈性碰撞。' % (U, U, U),
    r'Trolley A (1.2 kg) moving at 2.0 %s hits stationary trolley B (0.80 kg). After the collision, A moves at 0.40 %s and B at 2.4 %s in the same direction. Determine whether the collision is elastic.' % (U, U, U),
    r'之前 $=\frac{1}{2}(1.2)(2.0)^2=%s$ J；之後 $=\frac{1}{2}(1.2)(0.40)^2+\frac{1}{2}(0.80)(2.4)^2=%s$ J \quad 1\\總動能不變，是彈性碰撞 \quad 1' % (sf(K0, 2), sf(K1, 2)),
    r'Before $=\frac{1}{2}(1.2)(2.0)^2=%s$ J; after $=\frac{1}{2}(1.2)(0.40)^2+\frac{1}{2}(0.80)(2.4)^2=%s$ J \quad 1\\The total KE is unchanged, so it is elastic \quad 1' % (sf(K0, 2), sf(K1, 2))))

mA, uA, mB = 3000, 8.0, 1000
v = mA * uA / (mA + mB)
K0, K1 = KE(mA, uA), KE(mA + mB, v)
Q.append(s(2, 3, 4,
    r'一輛 3000 kg 的貨車以 8.0 %s 撞向一輛停定的 1000 kg 私家車，兩車撞後扣在一起。求碰撞中損失的動能。' % U,
    r'A 3000 kg lorry moving at 8.0 %s crashes into a stationary 1000 kg car and the two vehicles lock together. Find the KE lost in the collision.' % U,
    r'$(3000)(8.0)=(4000)v$，$v=%s$ %s \quad 1M\\損失 $=\frac{1}{2}(3000)(8.0)^2-\frac{1}{2}(4000)(%s)^2$ \quad 1M\\$=%s$ J \quad 1A' % (sf(v, 2), U, sf(v, 2), sci(K0 - K1, 2)),
    r'$(3000)(8.0)=(4000)v$, $v=%s$ %s \quad 1M\\Loss $=\frac{1}{2}(3000)(8.0)^2-\frac{1}{2}(4000)(%s)^2$ \quad 1M\\$=%s$ J \quad 1A' % (sf(v, 2), U, sf(v, 2), sci(K0 - K1, 2))))

mA, uA, mB, uB = 4.0e4, 2.5, 1.0e4, 0.50
v = (mA * uA + mB * uB) / (mA + mB)
K0, K1 = KE(mA, uA) + KE(mB, uB), KE(mA + mB, v)
assert abs(v - 2.1) < 1e-9 and abs(K0 - K1 - 1.6e4) < 1e-6
Q.append(s(2, 3, 4,
    r'一架 $4.0\times10^{4}$ kg 的機車頭以 2.5 %s 在直路軌上移動，追上一節以 0.50 %s 沿同一方向移動、質量為 $1.0\times10^{4}$ kg 的貨卡，兩者扣在一起。求扣合後的速率及碰撞中損失的動能。' % (U, U),
    r'A locomotive of mass $4.0\times10^{4}$ kg moving at 2.5 %s along a straight track catches up with a $1.0\times10^{4}$ kg wagon moving at 0.50 %s in the same direction, and they couple together. Find their speed after coupling and the KE lost.' % (U, U),
    r'$(4.0\times10^{4})(2.5)+(1.0\times10^{4})(0.50)=(5.0\times10^{4})v$，$v=%s$ %s \quad 1M+1A\\損失 $=%s-%s=%s$ J \quad 1A' % (sf(v, 2), U, sci(K0, 4), sci(K1, 4), sci(K0 - K1, 2)),
    r'$(4.0\times10^{4})(2.5)+(1.0\times10^{4})(0.50)=(5.0\times10^{4})v$, $v=%s$ %s \quad 1M+1A\\Loss $=%s-%s=%s$ J \quad 1A' % (sf(v, 2), U, sci(K0, 4), sci(K1, 4), sci(K0 - K1, 2))))

mA, uA, mB = 0.20, 6.0, 0.30
v = mA * uA / (mA + mB)
K0, K1 = KE(mA, uA), KE(mA + mB, v)
Q.append(s(2, 3, 4,
    r'一團 0.20 kg 的黏土以 6.0 %s 水平撞向一輛靜止在光滑路軌上的 0.30 kg 小車，並黏在車上。求碰撞中損失的動能佔原來動能的百分比。' % U,
    r'A 0.20 kg lump of clay moving horizontally at 6.0 %s hits a 0.30 kg trolley at rest on a smooth track and sticks to it. Find the percentage of the original KE that is lost.' % U,
    r'$(0.20)(6.0)=(0.50)v$，$v=%s$ %s \quad 1M\\之前 $=%s$ J，之後 $=\frac{1}{2}(0.50)(%s)^2=%s$ J \quad 1M\\損失百分比 $=%s%%$ \quad 1A' % (sf(v, 2), U, sf(K0, 2), sf(v, 2), sf(K1, 3), sf((K0 - K1) / K0 * 100, 2)),
    r'$(0.20)(6.0)=(0.50)v$, $v=%s$ %s \quad 1M\\Before $=%s$ J, after $=\frac{1}{2}(0.50)(%s)^2=%s$ J \quad 1M\\Percentage lost $=%s%%$ \quad 1A' % (sf(v, 2), U, sf(K0, 2), sf(v, 2), sf(K1, 3), sf((K0 - K1) / K0 * 100, 2))))

m, u1, u2 = 0.15, 8.0, 6.0
dK = KE(m, u1) - KE(m, u2)
Q.append(s(2, 2, 3,
    r'一個 0.15 kg 的球以 8.0 %s 垂直撞向牆壁，以 6.0 %s 反彈。求碰撞中損失的動能，並說明碰撞是否彈性。' % (U, U),
    r'A 0.15 kg ball hits a wall perpendicularly at 8.0 %s and rebounds at 6.0 %s. Find the KE lost in the collision and state whether it is elastic.' % (U, U),
    r'損失 $=\frac{1}{2}(0.15)(8.0^2-6.0^2)=%s$ J \quad 1A\\動能減少，是非彈性碰撞 \quad 1' % sf(dK, 2),
    r'Loss $=\frac{1}{2}(0.15)(8.0^2-6.0^2)=%s$ J \quad 1A\\The KE decreases, so it is inelastic \quad 1' % sf(dK, 2)))

mA, uA, mB, vA = 1.0, 4.0, 3.0, -2.0
vB = (mA * uA - mA * vA) / mB
K0, K1 = KE(mA, uA), KE(mA, vA) + KE(mB, vB)
assert abs(K0 - K1) < 1e-9
Q.append(s(3, 3, 4,
    r'球 A（1.0 kg）以 4.0 %s 在光滑水平面上正面撞向靜止的球 B（3.0 kg），碰撞後 A 以 2.0 %s 反彈。求 B 的速度，並證明這是彈性碰撞。' % (U, U),
    r'Ball A (1.0 kg) moving at 4.0 %s on a smooth horizontal surface hits stationary ball B (3.0 kg) head-on, and A rebounds at 2.0 %s. Find the velocity of B and show that the collision is elastic.' % (U, U),
    r'$(1.0)(4.0)=(1.0)(-2.0)+(3.0)v_B$，$v_B=%s$ %s，沿 A 原來的方向 \quad 1M+1A\\之前 $=8.0$ J，之後 $=\frac{1}{2}(1.0)(2.0)^2+\frac{1}{2}(3.0)(%s)^2=%s$ J，相等，所以是彈性碰撞 \quad 1' % (sf(vB, 2), U, sf(vB, 2), sf(K1, 2)),
    r'$(1.0)(4.0)=(1.0)(-2.0)+(3.0)v_B$, $v_B=%s$ %s in A’s original direction \quad 1M+1A\\Before $=8.0$ J, after $=\frac{1}{2}(1.0)(2.0)^2+\frac{1}{2}(3.0)(%s)^2=%s$ J, equal, so the collision is elastic \quad 1' % (sf(vB, 2), U, sf(vB, 2), sf(K1, 2))))


# ---------------- 自我檢查 ----------------
def _selfcheck():
    for opts, cor, let in CHECK:
        assert opts['ABCD'.index(let)] == cor, (opts, cor, let)
        assert len(set(opts)) == 4, opts
    from collections import Counter
    cnt = Counter((q['topic'], q['kind']) for q in Q)
    assert cnt == Counter({('expl', 'MC'): 33, ('coll', 'MC'): 17, ('expl', 'SQ'): 20, ('coll', 'SQ'): 10,
                           ('expl', 'S'): 13, ('coll', 'S'): 7}), cnt
    assert len(Q) == 100
    for q in Q:
        if q['kind'] == 'SQ':
            assert 2 <= len(q['parts']) <= 4 and 2 <= sum(p['marks'] for p in q['parts']) <= 8, q['zh'][:30]
        if q['kind'] == 'S':
            assert 2 <= q['marks'] <= 3
        for k in ('why_zh', 'why_en'):
            if k in q:
                assert '@' not in q[k]
    d = Counter(q['diff'] for q in Q)
    assert 25 <= d[1] <= 35 and 45 <= d[2] <= 55 and 15 <= d[3] <= 25, d
    a = Counter(q['answer'] for q in Q if q['kind'] == 'MC')
    assert min(a.values()) >= 10, a
    return d, a


_RES = _selfcheck()

if __name__ == '__main__':
    print(_RES)
