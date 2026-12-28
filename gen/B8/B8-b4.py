# B8 新題 批次 B8-b4：任何時刻的速度（vel）及平拋運動（horiz）
# 重點：求任何時刻及落地速度的大小和方向。
import math, random
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))

TOPICS = {
    'vel': {'zh': '任何時刻的速度', 'en': 'Velocity at any instant'},
    'horiz': {'zh': '平拋運動', 'en': 'Horizontal projection'},
}
g = 9.81
U = r'm s$^{-1}$'
GZ = r'取 $g=9.81$ m s$^{-2}$，忽略空氣阻力。'
GE = r'Take $g=9.81$ m s$^{-2}$ and neglect air resistance.'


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


def dg(a_rad_or_ratio=None, vy=None, vx=None):
    """vy/vx 求角度（度），回傳 float。"""
    return math.degrees(math.atan2(abs(vy), abs(vx)))


def sv(x, n=3):
    return sf(x, n) + ' ' + U


def deg(x, n=3):
    return r'$%s^\circ$' % sf(x, n)


# ---------------- 圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round,>={Stealth[length=2.2mm]}]'
END = r'\end{tikzpicture}'
ARW = r'-{Stealth[length=2.4mm]}'


def dimv(x, y1, y2, lab, side='left'):
    return (r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (%.3f,%.3f) -- (%.3f,%.3f) node[midway,%s,inner sep=2pt] {%s};'
            % (x, y1, x, y2, side, lab))


def dimh(x1, x2, y, lab, pos='below'):
    return (r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (%.3f,%.3f) -- (%.3f,%.3f) node[midway,%s,inner sep=2pt] {%s};'
            % (x1, y, x2, y, pos, lab))


def vec(x, y, a, length, lab=None, alab=None, lab_pos=None, ref=True, r=0.55, thick='thick'):
    """在 (x,y) 畫速度箭咀，方向 a 度（正為水平之上）；alab 為角度標籤（加水平虛線及弧）。"""
    c, s_ = math.cos(math.radians(a)), math.sin(math.radians(a))
    ex, ey = x + length * c, y + length * s_
    b = r'\draw[%s,%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (thick, ARW, x, y, ex, ey)
    if lab:
        pos = lab_pos or ('above right' if a >= 0 else 'below right')
        b += r'\node[%s,inner sep=2pt] at (%.3f,%.3f) {%s};' % (pos, ex, ey, lab)
    if alab:
        if ref:
            b += r'\draw[dashed] (%.3f,%.3f) -- (%.3f,%.3f);' % (x, y, x + r + 0.05, y)
        b += r'\draw (%.3f,%.3f) arc[start angle=0,end angle=%.2f,radius=%.2f];' % (x + r, y, a, r)
        m = math.radians(a / 2)
        b += r'\node[anchor=west,inner sep=1pt] at (%.3f,%.3f) {%s};' % (x + r + 0.06, y + (r + 0.1) * math.sin(m), alab)
    return b


def scene(L, H=2.6, R=5.0, theta=0.0, plat=None, ulab=None, tlab=None, hlab=None, Rlab=None, pts=(), obst=None,
          tank=None, water=False, ball=True, ulen=1.1, extra='', stand=True):
    """側視拋體圖（不按比例）。由 (0,H) 拋出，落在 (R,0)；theta 為拋出角（度）。
    pts: [(x, 名, 速度標籤, 角度標籤)]，在軌跡上 x 處畫點及速度箭咀。"""
    t = math.tan(math.radians(theta))
    k = (H + R * t) / R ** 2
    y = lambda x: H + x * t - k * x * x
    sl = lambda x: math.degrees(math.atan(t - 2 * k * x))
    b = PIC
    gx1 = R + 1.3
    if water:
        b += r'\fill[gray!15] (0.15,-0.35) rectangle (%.2f,0); \draw[thick] (0.15,0) -- (%.2f,0);' % (gx1, gx1)
    if H > 0 and not stand:
        b += r'\draw[densely dotted] (0,0) -- (0,%.3f);' % H
    if H > 0 and stand:
        b += r'\fill[gray!25] (-1.4,0) rectangle (0,%.3f); \draw[thick] (-1.4,%.3f) -- (0,%.3f) -- (0,%s);' % (H, H, H, '-0.35' if water else '0')
        if plat:
            b += r'\node[align=center,font=\footnotesize] at (-0.7,%.3f) {%s};' % (H / 2, plat)
    b += r'\draw[thick] (%.2f,0) -- (%.2f,0);' % (-1.7 if (H > 0 and stand) else -0.6, 0.15 if water else gx1)
    if not water:
        for i in range(int((gx1 + 1.7) / 0.35)):
            x0 = (-1.7 if (H > 0 and stand) else -0.6) + i * 0.35
            if x0 + 0.2 > gx1:
                break
            if H > 0 and stand and x0 < 0:
                continue
            b += r'\draw[gray] (%.2f,0) -- (%.2f,-0.2);' % (x0 + 0.2, x0)
    N = 40
    pl = ' -- '.join('(%.3f,%.3f)' % (R * i / N, y(R * i / N)) for i in range(N + 1))
    b += r'\draw[dashed] %s;' % pl
    if ball:
        b += r'\fill (0,%.3f) circle (0.09);' % H
    if ulab is not None:
        if theta == 0:
            b += r'\draw[thick,%s] (0.12,%.3f) -- (%.3f,%.3f) node[right,inner sep=2pt] {%s};' % (ARW, H + 0.3, 0.12 + ulen, H + 0.3, ulab)
        else:
            b += vec(0, H, theta, ulen, ulab, tlab, lab_pos='above left' if theta > 0 else 'above right')
    if hlab:
        b += dimv(-1.75 if stand else -0.3, 0, H, hlab)
    if Rlab:
        b += dimh(0, R, -0.55, Rlab)
        b += r'\draw[gray] (0,-0.25) -- (0,-0.7) (%.3f,-0.25) -- (%.3f,-0.7);' % (R, R)
    for (px, nm, vl, al) in pts:
        py = y(px)
        b += r'\fill (%.3f,%.3f) circle (1.8pt);' % (px, py)
        if nm:
            b += r'\node[above left,inner sep=2pt] at (%.3f,%.3f) {%s};' % (px, py, nm)
        if vl is not None:
            b += vec(px, py, sl(px), 1.15, vl, al)
    if obst:
        ox, oh, olab, odim = obst
        b += r'\draw[line width=1.6pt] (%.3f,0) -- (%.3f,%.3f);' % (ox, ox, oh)
        if olab:
            b += r'\node[above,inner sep=2pt] at (%.3f,%.3f) {%s};' % (ox, oh, olab)
        if odim:
            b += dimv(ox - 0.25, 0, oh, odim, 'left')
    if tank:
        x1, x2, th, tlab_ = tank
        b += r'\draw[thick] (%.3f,%.3f) -- (%.3f,0) -- (%.3f,0) -- (%.3f,%.3f);' % (x1, th, x1, x2, x2, th)
        if tlab_:
            b += r'\node[above right,inner sep=2pt,font=\footnotesize] at (%.3f,%.3f) {%s};' % (x2, th + 0.05, tlab_)
    return b + extra + END


def vtri(L, vx, vy, v, al, adeg, up=False):
    """速度分量三角形（按真實角度畫）。"""
    s_ = 1 if up else -1
    tn = math.tan(math.radians(adeg))
    hx = min(3.2, 3.0 / tn)
    hy = hx * tn
    b = PIC
    b += r'\draw[thick,%s] (0,0) -- (%.3f,0) node[midway,%s,inner sep=2pt] {%s};' % (ARW, hx, 'below' if up else 'above', vx)
    b += r'\draw[thick,%s] (%.3f,0) -- (%.3f,%.3f) node[midway,right,inner sep=2pt] {%s};' % (ARW, hx, hx, hy * s_, vy)
    b += r'\draw[very thick,%s] (0,0) -- (%.3f,%.3f) node[midway,%s,inner sep=3pt] {%s};' % (ARW, hx, hy * s_, 'above left' if up else 'below left', v)
    a = adeg * s_
    b += r'\draw (0.6,0) arc[start angle=0,end angle=%.2f,radius=0.6];' % a
    b += r'\node[anchor=west,inner sep=1pt] at (%.3f,%.3f) {%s};' % (0.62, 0.55 * math.sin(math.radians(a / 2)) - 0.05 * s_, al)
    return b + END


def onevec(L, vlab, alab, a, pname='P'):
    b = PIC + r'\fill (0,0) circle (2pt); \node[left,inner sep=3pt] at (0,0) {%s};' % pname
    b += vec(0, 0, a, 2.2, vlab, alab, r=0.7)
    return b + END


def table(rows, cw=1.5, hw=2.6, rh=0.62):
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
        yy = -(r + 0.5) * rh
        b += r'\node at (%.2f,%.2f) {%s};' % (hw / 2, yy, h)
        for c, v in enumerate(vals):
            b += r'\node at (%.2f,%.2f) {%s};' % (hw + (c + 0.5) * cw, yy, v)
    return b + END


def figs(fn, *a, **k):
    return {'fig_zh': fn('zh', *a, **k), 'fig_en': fn('en', *a, **k)}


def same(f):
    return {'fig': f}


def ZE(zh, en):
    return {'zh': zh, 'en': en}


# ---------------- 題型 helper ----------------
CHECK = []
_LET = list('ABCD' * 13)[:50]
random.Random(884).shuffle(_LET)
_li = [0]


def mc(diff, zh, en, correct, wrong, why_zh, why_en, **kw):
    letter = _LET[_li[0]]
    _li[0] += 1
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


def opts_num(vals, unit=''):
    return [sf(v) + unit for v in vals]


Q = []

# =====================================================================
# 任何時刻的速度（vel）：MC 33 題
# =====================================================================
T = 'vel'

# V1 易：平拋 t 後的垂直分量
u, t = 4.5, 1.10
vy = g * t
Q.append(mc(1,
    r'一名學生站在崖頂，以 4.5 m s$^{-1}$ 的速率把一塊石水平拋出。拋出後 1.10 s（石仍在空中），石的速度的垂直分量的大小是多少？' + GZ,
    r'A student standing on a cliff top throws a stone horizontally at 4.5 m s$^{-1}$. What is the magnitude of the vertical component of the velocity of the stone 1.10 s after it is thrown (the stone is still in the air)? ' + GE,
    sv(vy), [sv(u), sv(0.5 * g * t * t), sv(math.hypot(u, vy))],
    r'垂直方向初速為零：$v_y=gt=9.81\times1.10=%s$ %s。%s 是水平分量；%s 是誤用 $\frac{1}{2}gt^2$（那是位移）；%s 是合速度的大小。' % (sf(vy), U, sv(u), sv(0.5 * g * t * t), sv(math.hypot(u, vy))),
    r'The initial vertical velocity is zero: $v_y=gt=9.81\times1.10=%s$ %s. %s is the horizontal component; %s wrongly uses $\frac{1}{2}gt^2$ (a displacement); %s is the magnitude of the resultant velocity.' % (sf(vy), U, sv(u), sv(0.5 * g * t * t), sv(math.hypot(u, vy)))))

# V2 易：水平分量不變
u, t = 6.4, 1.2
vy = g * t
Q.append(mc(1,
    r'一個網球從高處以 6.4 m s$^{-1}$ 的速率被水平拋出。拋出後 1.2 s（網球仍在空中），網球的速度的水平分量是多少？' + GZ,
    r'A tennis ball is thrown horizontally at 6.4 m s$^{-1}$ from a high place. What is the horizontal component of the velocity of the ball 1.2 s after it is thrown (the ball is still in the air)? ' + GE,
    sv(u), [sv(vy), sv(math.hypot(u, vy)), r'0 ' + U],
    r'沒有空氣阻力時，水平方向不受力，水平分量保持 6.4 %s 不變。%s 是垂直分量 $gt$；%s 是合速度大小；0 是誤以為水平速度會減至零。' % (U, sv(vy), sv(math.hypot(u, vy))),
    r'With no air resistance there is no horizontal force, so the horizontal component stays at 6.4 %s. %s is the vertical component $gt$; %s is the magnitude of the resultant; 0 assumes the horizontal velocity dies away.' % (U, sv(vy), sv(math.hypot(u, vy)))))

# V3 易：由分量求速率
vx, vy = 5.0, 12.0
v = math.hypot(vx, vy)
Q.append(mc(1,
    r'某一刻，一個在空中運動的排球的速度的水平分量為 5.0 m s$^{-1}$，垂直分量為 12.0 m s$^{-1}$ 向下。排球在該刻的速率是多少？',
    r'At a certain instant, the velocity of a volleyball moving in the air has a horizontal component of 5.0 m s$^{-1}$ and a vertical component of 12.0 m s$^{-1}$ downwards. What is the speed of the volleyball at that instant?',
    sv(v), [sv(vx + vy), sv(vy - vx), sv(math.sqrt(vy * vy - vx * vx))],
    r'$v=\sqrt{v_x^2+v_y^2}=\sqrt{5.0^2+12.0^2}=%s$ %s。%s 是直接把兩分量相加；%s 是相減；%s 是把平方相減。' % (sf(v), U, sv(vx + vy), sv(vy - vx), sv(math.sqrt(vy * vy - vx * vx))),
    r'$v=\sqrt{v_x^2+v_y^2}=\sqrt{5.0^2+12.0^2}=%s$ %s. %s adds the components directly; %s subtracts them; %s subtracts the squares.' % (sf(v), U, sv(vx + vy), sv(vy - vx), sv(math.sqrt(vy * vy - vx * vx)))))

# V4 易：由分量求方向
vx, vy = 9.0, 4.0
a = dg(vy=vy, vx=vx)
a2, a3, a4 = 90 - a, math.degrees(math.asin(vy / vx)), math.degrees(math.acos(vy / vx))
Q.append(mc(1,
    r'某一刻，一個羽毛球（視為拋體）的速度的水平分量為 9.0 m s$^{-1}$，垂直分量為 4.0 m s$^{-1}$ 向下。該刻羽毛球的速度與水平所成的角是多少？',
    r'At a certain instant, the velocity of a shuttlecock (treated as a projectile) has a horizontal component of 9.0 m s$^{-1}$ and a vertical component of 4.0 m s$^{-1}$ downwards. What angle does its velocity make with the horizontal at that instant?',
    deg(a), [deg(a2), deg(a3), deg(a4)],
    r'$\tan\theta=\dfrac{v_y}{v_x}=\dfrac{4.0}{9.0}$，$\theta=%s^\circ$（在水平之下）。%s 是與鉛垂所成的角；%s 及 %s 是誤用 $\sin^{-1}$ 或 $\cos^{-1}$ 計算 $\frac{4.0}{9.0}$。' % (sf(a), deg(a2), deg(a3), deg(a4)),
    r'$\tan\theta=\dfrac{v_y}{v_x}=\dfrac{4.0}{9.0}$, $\theta=%s^\circ$ (below the horizontal). %s is the angle with the vertical; %s and %s wrongly apply $\sin^{-1}$ or $\cos^{-1}$ to $\frac{4.0}{9.0}$.' % (sf(a), deg(a2), deg(a3), deg(a4))))

# V5 易：拋體運動中哪個量不變
Q.append(mc(1,
    r'一個球從地面斜向上射出，在空中運動後落回地面。忽略空氣阻力。球在空中時，下列哪一個物理量保持不變？',
    r'A ball is projected obliquely upwards from the ground and lands on the ground again. Neglect air resistance. Which of the following physical quantities remains unchanged while the ball is in the air?',
    ('速度的水平分量', 'the horizontal component of its velocity'),
    [('速率', 'its speed'), ('速度的垂直分量', 'the vertical component of its velocity'), ('速度的方向', 'the direction of its velocity')],
    r'水平方向不受力，所以水平分量不變。垂直分量受重力影響每秒改變 9.81 m s$^{-1}$，因此速率和方向都不斷改變（最高點速率最小）。',
    r'There is no horizontal force, so the horizontal component is constant. The vertical component changes by 9.81 m s$^{-1}$ every second due to gravity, so the speed and the direction both keep changing (the speed is least at the highest point).'))

# V6 易：判斷題（平拋）
Q.append(mc(1,
    r'一顆彈珠從檯邊被水平射出，落在地上。忽略空氣阻力。下列哪些關於彈珠在空中時的陳述是正確的？\\(1) 彈珠的速度的水平分量保持不變。\\(2) 彈珠的速度的垂直分量每秒增加 9.81 m s$^{-1}$。\\(3) 彈珠的速率每秒增加 9.81 m s$^{-1}$。',
    r'A marble is projected horizontally from the edge of a bench and lands on the floor. Neglect air resistance. Which of the following statements about the marble while it is in the air is/are correct?\\(1) The horizontal component of its velocity remains unchanged.\\(2) The vertical component of its velocity increases by 9.81 m s$^{-1}$ every second.\\(3) Its speed increases by 9.81 m s$^{-1}$ every second.',
    st('12'), [st('1'), st('23'), st('123')],
    r'(1)、(2) 正確：加速度是 $g$ 向下，只改變垂直分量。(3) 錯：速率 $=\sqrt{v_x^2+v_y^2}$，每秒的增加不是 9.81 m s$^{-1}$（必定少於 9.81 m s$^{-1}$）。',
    r'(1) and (2) are correct: the acceleration is $g$ downwards and changes only the vertical component. (3) is wrong: speed $=\sqrt{v_x^2+v_y^2}$, which does not increase by 9.81 m s$^{-1}$ each second (it increases by less).'))

# V7 易：最高點的速度
u, th = 16.0, 35
vx = u * math.cos(math.radians(th))
Q.append(mc(1,
    r'一個足球以 16.0 m s$^{-1}$ 的速率從地面踢出，方向在水平之上 $35^\circ$。忽略空氣阻力。足球在最高點時的速率是多少？',
    r'A football is kicked from the ground at 16.0 m s$^{-1}$ at $35^\circ$ above the horizontal. Neglect air resistance. What is the speed of the football at its highest point?',
    sv(vx), ['0 ' + U, sv(u * math.sin(math.radians(th))), sv(u)],
    r'最高點時垂直分量為零，只剩水平分量：$v=16.0\cos35^\circ=%s$ %s。0 是誤以為最高點速度為零；%s 是誤用 $\sin35^\circ$；%s 是誤以為速率不變。' % (sf(vx), U, sv(u * math.sin(math.radians(th))), sv(u)),
    r'At the highest point the vertical component is zero, leaving the horizontal component: $v=16.0\cos35^\circ=%s$ %s. 0 assumes the velocity is zero at the top; %s wrongly uses $\sin35^\circ$; %s assumes the speed is unchanged.' % (sf(vx), U, sv(u * math.sin(math.radians(th))), sv(u))))

# V8 易：由速度圖求垂直分量
v, a = 15.0, 40
vy = v * math.sin(math.radians(a))
Q.append(mc(1,
    r'一個籃球在空中運動。下圖顯示籃球在 P 點時的速度：15.0 m s$^{-1}$，方向在水平之上 $40^\circ$。籃球在 P 點時速度的垂直分量是多少？',
    r'A basketball moves in the air. The figure shows its velocity at point P: 15.0 m s$^{-1}$ at $40^\circ$ above the horizontal. What is the vertical component of the velocity of the basketball at P?',
    sv(vy),
    [sv(v * math.cos(math.radians(a))), sv(v * math.tan(math.radians(a))), sv(v)],
    r'$v_y=v\sin40^\circ=15.0\sin40^\circ=%s$ %s（向上）。%s 是水平分量 $v\cos40^\circ$；%s 是誤用 $v\tan40^\circ$；%s 是整個速率。' % (sf(vy), U, sv(v * math.cos(math.radians(a))), sv(v * math.tan(math.radians(a))), sv(v)),
    r'$v_y=v\sin40^\circ=15.0\sin40^\circ=%s$ %s (upwards). %s is the horizontal component $v\cos40^\circ$; %s wrongly uses $v\tan40^\circ$; %s is the whole speed.' % (sf(vy), U, sv(v * math.cos(math.radians(a))), sv(v * math.tan(math.radians(a))), sv(v)),
    **same(onevec('zh', r'15.0 m s$^{-1}$', r'$40^\circ$', 40))))

# V9 易：落回同一水平時的速度
Q.append(mc(1,
    r'一個球以速率 $u$ 從水平地面射出，方向在水平之上 $\theta$，最後落回同一水平地面。忽略空氣阻力。下列哪一項正確描述球落地前一刻的速度？',
    r'A ball is projected from level ground with speed $u$ at an angle $\theta$ above the horizontal, and lands on the same level ground. Neglect air resistance. Which of the following correctly describes the velocity of the ball just before it lands?',
    ('速率為 $u$，方向在水平之下 $\\theta$', 'speed $u$, at $\\theta$ below the horizontal'),
    [('速率為 $u$，方向在水平之上 $\\theta$', 'speed $u$, at $\\theta$ above the horizontal'),
     ('速率為 $u\\cos\\theta$，方向水平', 'speed $u\\cos\\theta$, horizontal'),
     ('速率大於 $u$，方向在水平之下 $\\theta$', 'speed greater than $u$, at $\\theta$ below the horizontal')],
    r'水平分量 $u\cos\theta$ 不變；回到同一高度時垂直分量大小回復 $u\sin\theta$，但方向向下（亦可由機械能守恆知速率仍為 $u$）。所以速率為 $u$，方向在水平之下 $\theta$。',
    r'The horizontal component $u\cos\theta$ is unchanged; back at the same level the vertical component has magnitude $u\sin\theta$ again but points downwards (conservation of mechanical energy also gives speed $u$). Hence speed $u$ at $\theta$ below the horizontal.'))

# V10 易：由高度求落地垂直分量
h, u = 1.25, 3.0
vy = math.sqrt(2 * g * h)
Q.append(mc(1,
    r'一架玩具車以 3.0 m s$^{-1}$ 的速率從 1.25 m 高的檯面水平駛出，落在地上。玩具車落地前一刻，其速度的垂直分量的大小是多少？' + GZ,
    r'A toy car leaves a 1.25 m high table top horizontally at 3.0 m s$^{-1}$ and lands on the floor. What is the magnitude of the vertical component of its velocity just before it lands? ' + GE,
    sv(vy), [sv(2 * g * h), sv(g * h), sv(math.hypot(3.0, vy))],
    r'垂直方向：$v_y^2=0+2gh=2(9.81)(1.25)$，$v_y=%s$ %s。%s 是忘了開方；%s 是漏了 2 又沒有開方；%s 是合速率（包括水平分量）。' % (sf(vy), U, sv(2 * g * h), sv(g * h), sv(math.hypot(3.0, vy))),
    r'Vertically: $v_y^2=0+2gh=2(9.81)(1.25)$, $v_y=%s$ %s. %s forgets the square root; %s drops the 2 and the square root; %s is the resultant speed (including the horizontal component).' % (sf(vy), U, sv(2 * g * h), sv(g * h), sv(math.hypot(3.0, vy)))))

# V11 中：斜拋 t 後的垂直分量
u, th, t = 22.0, 50, 1.0
vy0 = u * math.sin(math.radians(th))
vy = vy0 - g * t
Q.append(mc(2,
    r'一枝箭以 22.0 m s$^{-1}$ 的速率射出，方向在水平之上 $50^\circ$。射出後 1.0 s，箭的速度的垂直分量是多少？（取向上為正）' + GZ,
    r'An arrow is shot at 22.0 m s$^{-1}$ at $50^\circ$ above the horizontal. What is the vertical component of its velocity 1.0 s after it is shot? (Take upwards as positive.) ' + GE,
    '+' + sv(vy), ['+' + sv(vy0 + g * t), '+' + sv(vy0), '+' + sv(u * math.cos(math.radians(th)) - g * t)],
    r'$v_y=u\sin50^\circ-gt=22.0\sin50^\circ-9.81(1.0)=%s-9.81=+%s$ %s（仍向上）。+%s 是把 $g$ 的正負號弄錯；+%s 是忘了重力的影響；+%s 是誤用 $\cos50^\circ$。' % (sf(vy0), sf(vy), U, sf(vy0 + g * t), sf(vy0), sf(u * math.cos(math.radians(th)) - g * t)),
    r'$v_y=u\sin50^\circ-gt=22.0\sin50^\circ-9.81(1.0)=%s-9.81=+%s$ %s (still upwards). +%s has the wrong sign for $g$; +%s ignores gravity; +%s wrongly uses $\cos50^\circ$.' % (sf(vy0), sf(vy), U, sf(vy0 + g * t), sf(vy0), sf(u * math.cos(math.radians(th)) - g * t))))

# V12 中：能量守恆求落地速率
u, h = 4.0, 5.0
v = math.sqrt(u * u + 2 * g * h)
w1, w2, w3 = math.sqrt(2 * g * h), u + math.sqrt(2 * g * h), math.sqrt(2 * g * h - u * u)
Q.append(mc(2,
    r'一名學生在 5.0 m 高的平台上，以 4.0 m s$^{-1}$ 的速率把一個小沙包水平拋出。沙包落地前一刻的速率是多少？' + GZ,
    r'A student on a 5.0 m high platform throws a small bean bag horizontally at 4.0 m s$^{-1}$. What is the speed of the bean bag just before it reaches the ground? ' + GE,
    sv(v), [sv(w1), sv(w2), sv(w3)],
    r'機械能守恆：$\frac{1}{2}mv^2=\frac{1}{2}mu^2+mgh$，$v=\sqrt{4.0^2+2(9.81)(5.0)}=%s$ %s。（亦可用 $v_y=\sqrt{2gh}$ 再合成。）%s 只計垂直分量；%s 是把兩個分量直接相加；%s 是把 $u^2$ 減去。' % (sf(v), U, sv(w1), sv(w2), sv(w3)),
    r'Conservation of mechanical energy: $\frac{1}{2}mv^2=\frac{1}{2}mu^2+mgh$, $v=\sqrt{4.0^2+2(9.81)(5.0)}=%s$ %s. (Alternatively find $v_y=\sqrt{2gh}$ and combine.) %s is only the vertical component; %s adds the two components directly; %s subtracts $u^2$.' % (sf(v), U, sv(w1), sv(w2), sv(w3))))

# V13 中：何時速度與水平成 45°
u = 7.0
t = u / g
Q.append(mc(2,
    r'一個球以 7.0 m s$^{-1}$ 的速率從高樓天台被水平拋出。拋出後多久，球的速度方向在水平之下 $45^\circ$？' + GZ,
    r'A ball is thrown horizontally at 7.0 m s$^{-1}$ from the roof of a tall building. How long after it is thrown is its velocity directed at $45^\circ$ below the horizontal? ' + GE,
    sf(t) + ' s', [sf(2 * t) + ' s', sf(t / 2) + ' s', sf(math.sqrt(2 * u / g)) + ' s'],
    r'速度與水平成 $45^\circ$ 時 $v_y=v_x$：$gt=7.0$，$t=\dfrac{7.0}{9.81}=%s$ s。%s s 是位移與水平成 $45^\circ$ 時（$\frac{1}{2}gt^2=ut$）的時間；%s s 是除錯了 2；%s s 是誤用 $\frac{1}{2}gt^2=u$。' % (sf(t), sf(2 * t), sf(t / 2), sf(math.sqrt(2 * u / g))),
    r'At $45^\circ$, $v_y=v_x$: $gt=7.0$, $t=\dfrac{7.0}{9.81}=%s$ s. %s s is the time when the displacement is at $45^\circ$ ($\frac{1}{2}gt^2=ut$); %s s divides by an extra 2; %s s wrongly sets $\frac{1}{2}gt^2=u$.' % (sf(t), sf(2 * t), sf(t / 2), sf(math.sqrt(2 * u / g)))))

# V14 中：落地速度的方向（易錯：位移方向）
u, h = 12.0, 20.0
tt = math.sqrt(2 * h / g)
vy = g * tt
R = u * tt
a = dg(vy=vy, vx=u)
ap = math.degrees(math.atan(h / R))
Q.append(mc(2,
    r'一塊石以 12.0 m s$^{-1}$ 的速率從 20.0 m 高的崖頂被水平拋出，落在崖下的平地上。石落地前一刻，其速度與水平所成的角是多少？' + GZ,
    r'A stone is thrown horizontally at 12.0 m s$^{-1}$ from the top of a 20.0 m high cliff and lands on the level ground below. What angle does its velocity make with the horizontal just before it lands? ' + GE,
    deg(a), [deg(90 - a), deg(ap), deg(90 - ap)],
    r'$v_y=\sqrt{2gh}=\sqrt{2(9.81)(20.0)}=%s$ %s；$\tan\theta=\dfrac{%s}{12.0}$，$\theta=%s^\circ$。%s 是與鉛垂所成的角；%s 是位移（20.0 m 與射程 %s m）與水平所成的角，不是速度方向；%s 是該角的餘角。' % (sf(vy), U, sf(vy), sf(a), deg(90 - a), deg(ap), sf(R), deg(90 - ap)),
    r'$v_y=\sqrt{2gh}=\sqrt{2(9.81)(20.0)}=%s$ %s; $\tan\theta=\dfrac{%s}{12.0}$, $\theta=%s^\circ$. %s is the angle with the vertical; %s is the angle of the displacement (20.0 m against the range %s m), not of the velocity; %s is its complement.' % (sf(vy), U, sf(vy), sf(a), deg(90 - a), deg(ap), sf(R), deg(90 - ap))))

# V15 中：斜拋 t 後的速率（已過最高點）
u, th, t = 18.0, 60, 2.0
vx = u * math.cos(math.radians(th))
vy = u * math.sin(math.radians(th)) - g * t
v = math.hypot(vx, vy)
wsg = math.hypot(vx, u * math.sin(math.radians(th)) + g * t)
Q.append(mc(2,
    r'一個水球以 18.0 m s$^{-1}$ 的速率從地面拋出，方向在水平之上 $60^\circ$。拋出後 2.0 s（水球仍在空中），水球的速率是多少？' + GZ,
    r'A water balloon is thrown from the ground at 18.0 m s$^{-1}$ at $60^\circ$ above the horizontal. What is its speed 2.0 s after it is thrown (it is still in the air)? ' + GE,
    sv(v), [sv(u), sv(wsg), sv(vx)],
    r'$v_x=18.0\cos60^\circ=%s$ %s；$v_y=18.0\sin60^\circ-9.81(2.0)=%s$ %s（負號表示向下）。$v=\sqrt{%s^2+%s^2}=%s$ %s。%s 是誤以為速率不變；%s 是把 $gt$ 加到向上的分量上；%s 只計水平分量。' % (sf(vx), U, sf(vy), U, sf(vx), sf(-vy), sf(v), U, sv(u), sv(wsg), sv(vx)),
    r'$v_x=18.0\cos60^\circ=%s$ %s; $v_y=18.0\sin60^\circ-9.81(2.0)=%s$ %s (negative: downwards). $v=\sqrt{%s^2+%s^2}=%s$ %s. %s assumes constant speed; %s adds $gt$ to the upward component; %s is only the horizontal component.' % (sf(vx), U, sf(vy), U, sf(vx), sf(-vy), sf(v), U, sv(u), sv(wsg), sv(vx))))

# V16 中：斜拋 t 後的方向
u, th, t = 21.0, 42, 1.8
vx = u * math.cos(math.radians(th))
vy = u * math.sin(math.radians(th)) - g * t
a = dg(vy=vy, vx=vx)
assert vy < 0
Q.append(mc(2,
    r'一個實心球以 21.0 m s$^{-1}$ 的速率擲出，方向在水平之上 $42^\circ$。擲出後 1.8 s（球仍在空中），球的速度方向是怎樣？' + GZ,
    r'A shot is thrown at 21.0 m s$^{-1}$ at $42^\circ$ above the horizontal. What is the direction of its velocity 1.8 s after it is thrown (it is still in the air)? ' + GE,
    ('在水平之下 $%s^\\circ$' % sf(a), '$%s^\\circ$ below the horizontal' % sf(a)),
    [('在水平之上 $%s^\\circ$' % sf(a), '$%s^\\circ$ above the horizontal' % sf(a)),
     ('在水平之下 $42.0^\\circ$', '$42.0^\\circ$ below the horizontal'),
     ('在水平之下 $%s^\\circ$' % sf(90 - a), '$%s^\\circ$ below the horizontal' % sf(90 - a))],
    r'$v_x=21.0\cos42^\circ=%s$ %s；$v_y=21.0\sin42^\circ-9.81(1.8)=%s$ %s，負號表示向下，球已過最高點。$\tan\theta=\dfrac{%s}{%s}$，$\theta=%s^\circ$，在水平之下。「水平之上」是忽略了正負號；$42.0^\circ$ 是誤以為方向不變（只在落回同一高度時才對稱）；$%s^\circ$ 是與鉛垂所成的角。' % (sf(vx), U, sf(vy), U, sf(-vy), sf(vx), sf(a), sf(90 - a)),
    r'$v_x=21.0\cos42^\circ=%s$ %s; $v_y=21.0\sin42^\circ-9.81(1.8)=%s$ %s; the negative sign means downwards, so the ball has passed its highest point. $\tan\theta=\dfrac{%s}{%s}$, $\theta=%s^\circ$ below the horizontal. "Above" ignores the sign; $42.0^\circ$ assumes the direction is unchanged (symmetry holds only back at the launch level); $%s^\circ$ is the angle with the vertical.' % (sf(vx), U, sf(vy), U, sf(-vy), sf(vx), sf(a), sf(90 - a))))

# V17 中：由落地速度求拋出速率
v, a = 18.0, 55
ux = v * math.cos(math.radians(a))
Q.append(mc(2,
    r'一個球從高處被水平拋出。球落地前一刻的速度為 18.0 m s$^{-1}$，方向在水平之下 $55^\circ$（見下圖）。忽略空氣阻力。球被拋出時的速率是多少？',
    r'A ball is thrown horizontally from a high place. Just before it lands, its velocity is 18.0 m s$^{-1}$ at $55^\circ$ below the horizontal (see the figure). Neglect air resistance. At what speed was the ball thrown?',
    sv(ux), [sv(v * math.sin(math.radians(a))), sv(v), sv(v / math.tan(math.radians(a)))],
    r'水平分量不變，拋出速率 = 落地時的水平分量 $=18.0\cos55^\circ=%s$ %s。%s 是垂直分量；%s 是誤以為速率不變；%s 是誤用 $18.0/\tan55^\circ$。' % (sf(ux), U, sv(v * math.sin(math.radians(a))), sv(v), sv(v / math.tan(math.radians(a)))),
    r'The horizontal component is constant, so the launch speed equals the horizontal component on landing $=18.0\cos55^\circ=%s$ %s. %s is the vertical component; %s assumes constant speed; %s wrongly uses $18.0/\tan55^\circ$.' % (sf(ux), U, sv(v * math.sin(math.radians(a))), sv(v), sv(v / math.tan(math.radians(a)))),
    **same(onevec('zh', r'18.0 m s$^{-1}$', r'$55^\circ$', -55, pname=''))))

# V18 中：由入水速度求橋高
v, a = 16.0, 50
vy = v * math.sin(math.radians(a))
h = vy * vy / (2 * g)
Q.append(mc(2,
    r'一名學生從橋上把一塊小石水平拋出。小石到達水面前一刻的速度為 16.0 m s$^{-1}$，方向在水平之下 $50^\circ$。拋出點在水面之上多高？' + GZ,
    r'A student throws a pebble horizontally from a bridge. Just before the pebble reaches the water, its velocity is 16.0 m s$^{-1}$ at $50^\circ$ below the horizontal. How high above the water is the point of projection? ' + GE,
    sf(h) + ' m', [sf(v * v / (2 * g)) + ' m', sf(vy * vy / g) + ' m', sf((v * math.cos(math.radians(a))) ** 2 / (2 * g)) + ' m'],
    r'$v_y=16.0\sin50^\circ=%s$ %s；$v_y^2=2gh$，$h=\dfrac{%s^2}{2(9.81)}=%s$ m。%s m 是用了整個速率 16.0 %s；%s m 是漏了 2；%s m 是誤用水平分量。' % (sf(vy), U, sf(vy), sf(h), sf(v * v / (2 * g)), U, sf(vy * vy / g), sf((v * math.cos(math.radians(a))) ** 2 / (2 * g))),
    r'$v_y=16.0\sin50^\circ=%s$ %s; $v_y^2=2gh$, $h=\dfrac{%s^2}{2(9.81)}=%s$ m. %s m uses the whole speed 16.0 %s; %s m drops the 2; %s m wrongly uses the horizontal component.' % (sf(vy), U, sf(vy), sf(h), sf(v * v / (2 * g)), U, sf(vy * vy / g), sf((v * math.cos(math.radians(a))) ** 2 / (2 * g)))))

# V19 中：判斷題（相等時段）
Q.append(mc(2,
    r'一個排球被斜向上擊出，在空中運動。忽略空氣阻力。下列哪些陳述是正確的？\\(1) 在任何相等的時段內，排球的速度改變都相同。\\(2) 在任何相等的時段內，排球的水平位移都相同。\\(3) 在任何相等的時段內，排球的垂直位移都相同。',
    r'A volleyball is hit obliquely upwards and moves in the air. Neglect air resistance. Which of the following statements is/are correct?\\(1) In any equal time intervals, the changes in velocity of the volleyball are the same.\\(2) In any equal time intervals, the horizontal displacements of the volleyball are the same.\\(3) In any equal time intervals, the vertical displacements of the volleyball are the same.',
    st('12'), [st('1'), st('13'), st('123')],
    r'(1) 正確：加速度恆為 $g$ 鉛垂向下，$\Delta\vec v=\vec g\,\Delta t$，相等時段內速度改變相同。(2) 正確：水平方向不受力，水平速度不變，相等時段內水平位移相同。(3) 錯：垂直速度不斷改變（先減後增），相等時段內的垂直位移不同。',
    r'(1) is correct: the acceleration is always $g$ vertically downwards, so $\Delta\vec v=\vec g\,\Delta t$ is the same for equal time intervals. (2) is correct: there is no horizontal force, so the horizontal velocity is constant and equal time intervals give equal horizontal displacements. (3) is wrong: the vertical velocity keeps changing (decreasing, then increasing), so the vertical displacements in equal time intervals are different.'))

# V20 中：判斷題（兩球不同速率平拋）
Q.append(mc(2,
    r'兩個相同的小球 X 和 Y 在同一時刻從同一檯邊被水平射出，X 的速率為 2.0 m s$^{-1}$，Y 的速率為 4.0 m s$^{-1}$。忽略空氣阻力。下列哪些關於兩球落地前一刻的陳述是正確的？\\(1) 兩球速度的垂直分量相同。\\(2) Y 的速率是 X 的兩倍。\\(3) Y 的速度與水平所成的角較小。',
    r'Two identical small balls X and Y are projected horizontally from the edge of the same bench at the same instant, X at 2.0 m s$^{-1}$ and Y at 4.0 m s$^{-1}$. Neglect air resistance. Which of the following statements about the two balls just before they land is/are correct?\\(1) The vertical components of their velocities are the same.\\(2) The speed of Y is twice that of X.\\(3) The velocity of Y makes a smaller angle with the horizontal.',
    st('13'), [st('1'), st('12'), st('23')],
    r'兩球下落高度相同，$v_y=\sqrt{2gh}$ 相同，(1) 正確。速率 $=\sqrt{u^2+v_y^2}$，$u$ 加倍時速率不會加倍，(2) 錯。$\tan\theta=\dfrac{v_y}{u}$，Y 的 $u$ 較大，角較小，(3) 正確。',
    r'Both fall through the same height, so $v_y=\sqrt{2gh}$ is the same: (1) is correct. Speed $=\sqrt{u^2+v_y^2}$ does not double when $u$ doubles: (2) is wrong. $\tan\theta=\dfrac{v_y}{u}$ and Y has the larger $u$, so its angle is smaller: (3) is correct.'))

# V21 中：在某高度的速率（能量）
u, h = 14.0, 6.0
v = math.sqrt(u * u - 2 * g * h)
w1, w2, w3 = u - math.sqrt(2 * g * h), math.sqrt(2 * g * h), math.sqrt(u * u - g * h)
Q.append(mc(2,
    r'一個球以 14.0 m s$^{-1}$ 的速率從地面射出，方向在水平之上某角度。球到達地面之上 6.0 m 的位置時，其速率是多少？' + GZ,
    r'A ball is projected from the ground at 14.0 m s$^{-1}$ at a certain angle above the horizontal. What is its speed when it is 6.0 m above the ground? ' + GE,
    sv(v), [sv(w1), sv(w2), sv(w3)],
    r'機械能守恆，與拋出角無關：$\frac{1}{2}mv^2=\frac{1}{2}mu^2-mgh$，$v=\sqrt{14.0^2-2(9.81)(6.0)}=%s$ %s。%s 是把速率直接相減；%s 是 $\sqrt{2gh}$；%s 是漏了 2。' % (sf(v), U, sv(w1), sv(w2), sv(w3)),
    r'Conservation of mechanical energy, independent of the angle: $\frac{1}{2}mv^2=\frac{1}{2}mu^2-mgh$, $v=\sqrt{14.0^2-2(9.81)(6.0)}=%s$ %s. %s subtracts speeds directly; %s is $\sqrt{2gh}$; %s drops the 2.' % (sf(v), U, sv(w1), sv(w2), sv(w3))))

# V22 難：何時速度在水平之下 20°
u, th, a = 25.0, 30, 20
vx = u * math.cos(math.radians(th))
vy0 = u * math.sin(math.radians(th))
vyt = -vx * math.tan(math.radians(a))
t = (vy0 - vyt) / g
w1, w2, w3 = (vy0 + vyt) / g, vy0 / g, -vyt / g
Q.append(mc(3,
    r'一個高爾夫球以 25.0 m s$^{-1}$ 的速率從地面擊出，方向在水平之上 $30^\circ$。擊出後多久，球的速度方向在水平之下 $20^\circ$？' + GZ,
    r'A golf ball is hit from the ground at 25.0 m s$^{-1}$ at $30^\circ$ above the horizontal. How long after it is hit is its velocity directed at $20^\circ$ below the horizontal? ' + GE,
    sf(t) + ' s', [sf(w1) + ' s', sf(w2) + ' s', sf(w3) + ' s'],
    r'$v_x=25.0\cos30^\circ=%s$ %s。該刻 $v_y=-%s\tan20^\circ=%s$ %s。$v_y=u\sin30^\circ-gt$：$%s=%s-9.81t$，$t=%s$ s。%s s 是速度在水平之上 $20^\circ$ 的時刻；%s s 是到達最高點的時間；%s s 是由最高點起計的時間。' % (sf(vx), U, sf(vx), sf(vyt), U, sf(vyt), sf(vy0), sf(t), sf(w1), sf(w2), sf(w3)),
    r'$v_x=25.0\cos30^\circ=%s$ %s. At that instant $v_y=-%s\tan20^\circ=%s$ %s. $v_y=u\sin30^\circ-gt$: $%s=%s-9.81t$, $t=%s$ s. %s s is when the velocity is $20^\circ$ above the horizontal; %s s is the time to the highest point; %s s is the time measured from the highest point.' % (sf(vx), U, sf(vx), sf(vyt), U, sf(vyt), sf(vy0), sf(t), sf(w1), sf(w2), sf(w3))))

# V23 中：已知飛行時間求落地速率
u, t = 2.4, 0.45
vy = g * t
v = math.hypot(u, vy)
Q.append(mc(2,
    r'一顆鋼珠以 2.4 m s$^{-1}$ 的速率水平滾離檯邊，0.45 s 後落在地上。鋼珠落地前一刻的速率是多少？' + GZ,
    r'A steel ball rolls horizontally off the edge of a bench at 2.4 m s$^{-1}$ and lands on the floor 0.45 s later. What is its speed just before it lands? ' + GE,
    sv(v), [sv(u + vy), sv(vy), sv(math.hypot(u, 0.5 * g * t))],
    r'$v_y=gt=9.81(0.45)=%s$ %s；$v=\sqrt{2.4^2+%s^2}=%s$ %s。%s 是把分量直接相加；%s 只是垂直分量；%s 是誤用平均垂直速度 $\frac{1}{2}gt$。' % (sf(vy), U, sf(vy), sf(v), U, sv(u + vy), sv(vy), sv(math.hypot(u, 0.5 * g * t))),
    r'$v_y=gt=9.81(0.45)=%s$ %s; $v=\sqrt{2.4^2+%s^2}=%s$ %s. %s adds the components directly; %s is only the vertical component; %s wrongly uses the average vertical velocity $\frac{1}{2}gt$.' % (sf(vy), U, sf(vy), sf(v), U, sv(u + vy), sv(vy), sv(math.hypot(u, 0.5 * g * t)))))

# V24 中：一段時間內的速度改變
t = 0.50
dv = g * t
Q.append(mc(2,
    r'一個羽毛球（視為拋體）在空中作拋體運動。忽略空氣阻力。在任何 0.50 s 的時段內，羽毛球的速度改變是多少？（取 $g=9.81$ m s$^{-2}$）',
    r'A shuttlecock (treated as a projectile) undergoes projectile motion in the air. Neglect air resistance. What is the change in velocity of the shuttlecock in any time interval of 0.50 s? (Take $g=9.81$ m s$^{-2}$.)',
    ('%s %s，鉛垂向下' % (sf(dv), U), '%s %s vertically downwards' % (sf(dv), U)),
    [('%s %s，沿運動方向' % (sf(dv), U), '%s %s along the direction of motion' % (sf(dv), U)),
     ('零', 'zero'),
     ('%s %s，鉛垂向下' % (sf(dv / 2), U), '%s %s vertically downwards' % (sf(dv / 2), U))],
    r'加速度恆為 $g$ 鉛垂向下，$\Delta\vec v=\vec g\,\Delta t=9.81\times0.50=%s$ %s 鉛垂向下，只改變垂直分量。「沿運動方向」混淆了速度與速度改變；「零」是誤以為速率不變便沒有速度改變；%s %s 是多除了 2。' % (sf(dv), U, sf(dv / 2), U),
    r'The acceleration is always $g$ vertically downwards, so $\Delta\vec v=\vec g\,\Delta t=9.81\times0.50=%s$ %s vertically downwards; only the vertical component changes. "Along the direction of motion" confuses velocity with change in velocity; "zero" wrongly assumes no change; %s %s divides by an extra 2.' % (sf(dv), U, sf(dv / 2), U)))

# V25 難：從崖頂斜拋，落地速率
u, th, h = 12.0, 30, 25.0
v = math.sqrt(u * u + 2 * g * h)
vy0 = u * math.sin(math.radians(th))
vyl = math.sqrt(vy0 ** 2 + 2 * g * h)
w1, w2, w3 = math.sqrt(2 * g * h), u + math.sqrt(2 * g * h), math.hypot(u * math.cos(math.radians(th)), math.sqrt(2 * g * h))
Q.append(mc(3,
    r'如下圖所示，一塊石從 25.0 m 高的崖頂以 12.0 m s$^{-1}$ 的速率拋出，方向在水平之上 $30^\circ$，最後落在崖下的平地上（圖不按比例）。石落地前一刻的速率是多少？' + GZ,
    r'As shown in the figure, a stone is thrown at 12.0 m s$^{-1}$ at $30^\circ$ above the horizontal from the top of a 25.0 m high cliff and lands on the level ground below (not to scale). What is its speed just before it lands? ' + GE,
    sv(v), [sv(w1), sv(w2), sv(w3)],
    r'機械能守恆：$v=\sqrt{u^2+2gh}=\sqrt{12.0^2+2(9.81)(25.0)}=%s$ %s（與拋出角無關）。或：$v_x=%s$，$v_y=\sqrt{%s^2+2(9.81)(25.0)}=%s$ %s，合成得相同答案。%s 是 $\sqrt{2gh}$；%s 是把速率直接相加；%s 是漏了初速的垂直分量。' % (sf(v), U, sf(u * math.cos(math.radians(th))), sf(vy0), sf(vyl), U, sv(w1), sv(w2), sv(w3)),
    r'Conservation of mechanical energy: $v=\sqrt{u^2+2gh}=\sqrt{12.0^2+2(9.81)(25.0)}=%s$ %s (independent of the angle). Or: $v_x=%s$, $v_y=\sqrt{%s^2+2(9.81)(25.0)}=%s$ %s, giving the same result. %s is $\sqrt{2gh}$; %s adds speeds directly; %s ignores the initial vertical component.' % (sf(v), U, sf(u * math.cos(math.radians(th))), sf(vy0), sf(vyl), U, sv(w1), sv(w2), sv(w3)),
    **figs(lambda L: scene(L, H=2.4, R=5.6, theta=30, plat='', ulab=r'12.0 m s$^{-1}$', tlab=r'$30^\circ$', hlab='25.0 m'))))

# V26 難：向下斜拋，落地方向
u, th, h = 15.0, 20, 18.0
vx = u * math.cos(math.radians(th))
vy0 = u * math.sin(math.radians(th))
vy = math.sqrt(vy0 ** 2 + 2 * g * h)
a = dg(vy=vy, vx=vx)
a_no = dg(vy=math.sqrt(2 * g * h), vx=vx)
Q.append(mc(3,
    r'一名學生站在 18.0 m 高的瞭望台上，以 15.0 m s$^{-1}$ 的速率把一個小球向下斜拋，方向在水平之下 $20^\circ$。小球落地前一刻，其速度與水平所成的角是多少？' + GZ,
    r'A student on an 18.0 m high lookout tower throws a small ball at 15.0 m s$^{-1}$ at $20^\circ$ below the horizontal. What angle does its velocity make with the horizontal just before it lands? ' + GE,
    deg(a), [deg(a_no), deg(90 - a), deg(20)],
    r'$v_x=15.0\cos20^\circ=%s$ %s；初速垂直分量 $=15.0\sin20^\circ=%s$ %s 向下。$v_y^2=%s^2+2(9.81)(18.0)$，$v_y=%s$ %s。$\tan\theta=\dfrac{%s}{%s}$，$\theta=%s^\circ$。%s 漏了初速的垂直分量；%s 是與鉛垂所成的角；$20.0^\circ$ 是誤以為方向不變。' % (sf(vx), U, sf(vy0), U, sf(vy0), sf(vy), U, sf(vy), sf(vx), sf(a), deg(a_no), deg(90 - a)),
    r'$v_x=15.0\cos20^\circ=%s$ %s; initial vertical component $=15.0\sin20^\circ=%s$ %s downwards. $v_y^2=%s^2+2(9.81)(18.0)$, $v_y=%s$ %s. $\tan\theta=\dfrac{%s}{%s}$, $\theta=%s^\circ$. %s ignores the initial vertical component; %s is the angle with the vertical; $20.0^\circ$ assumes the direction is unchanged.' % (sf(vx), U, sf(vy0), U, sf(vy0), sf(vy), U, sf(vy), sf(vx), sf(a), deg(a_no), deg(90 - a))))

# V27 難：兩個時刻速率相同
u, th, t1 = 20.0, 53, 0.60
vy0 = u * math.sin(math.radians(th))
T_ = 2 * vy0 / g
t2 = T_ - t1
Q.append(mc(3,
    r'一個球以 20.0 m s$^{-1}$ 的速率從水平地面射出，方向在水平之上 $53^\circ$。射出後 0.60 s 球的速率為 $v$。射出後多久，球的速率會再次等於 $v$？' + GZ,
    r'A ball is projected from level ground at 20.0 m s$^{-1}$ at $53^\circ$ above the horizontal. Its speed 0.60 s after projection is $v$. At what time after projection will its speed again be equal to $v$? ' + GE,
    sf(t2) + ' s', [sf(T_ / 2) + ' s', sf(T_ / 2 - t1) + ' s', sf(T_) + ' s'],
    r'速率相同即 $|v_y|$ 相同，兩個時刻在最高點前後對稱。到最高點時間 $=\dfrac{20.0\sin53^\circ}{9.81}=%s$ s，所以另一時刻 $=2(%s)-0.60=%s$ s。%s s 是最高點的時刻；%s s 只是與最高點的時間差；%s s 是整個飛行時間。' % (sf(T_ / 2), sf(T_ / 2), sf(t2), sf(T_ / 2), sf(T_ / 2 - t1), sf(T_)),
    r'Equal speed means equal $|v_y|$, and the two instants are symmetric about the highest point. Time to the top $=\dfrac{20.0\sin53^\circ}{9.81}=%s$ s, so the other instant $=2(%s)-0.60=%s$ s. %s s is the time at the top; %s s is only the time interval from the top; %s s is the whole time of flight.' % (sf(T_ / 2), sf(T_ / 2), sf(t2), sf(T_ / 2), sf(T_ / 2 - t1), sf(T_))))

# V28 難：方向由 30° 變 60° 的時間比
Q.append(mc(3,
    r'一個球從高處被水平拋出。拋出後時間 $t_1$，球的速度在水平之下 $30^\circ$；拋出後時間 $t_2$，球的速度在水平之下 $60^\circ$（球仍在空中）。忽略空氣阻力。$\dfrac{t_2}{t_1}$ 是多少？',
    r'A ball is thrown horizontally from a height. At time $t_1$ after it is thrown, its velocity is $30^\circ$ below the horizontal; at time $t_2$, its velocity is $60^\circ$ below the horizontal (still in the air). Neglect air resistance. What is $\dfrac{t_2}{t_1}$?',
    '3', [r'$\dfrac{1}{3}$', r'$\sqrt{3}$', '9'],
    r'$\tan\theta=\dfrac{v_y}{v_x}=\dfrac{gt}{u}$，所以 $t\propto\tan\theta$：$\dfrac{t_2}{t_1}=\dfrac{\tan60^\circ}{\tan30^\circ}=\dfrac{\sqrt3}{1/\sqrt3}=3$。$\dfrac{1}{3}$ 是誤用 $\tan\theta=\dfrac{v_x}{v_y}$（那是與鉛垂所成的角）；$\sqrt3$ 是求了兩刻的速率之比 $\dfrac{v_2}{v_1}=\dfrac{u/\cos60^\circ}{u/\cos30^\circ}$，不是時間之比；9 是求了兩刻的下落距離之比（$y\propto t^2$）。',
    r'$\tan\theta=\dfrac{v_y}{v_x}=\dfrac{gt}{u}$, so $t\propto\tan\theta$: $\dfrac{t_2}{t_1}=\dfrac{\tan60^\circ}{\tan30^\circ}=\dfrac{\sqrt3}{1/\sqrt3}=3$. $\dfrac{1}{3}$ wrongly uses $\tan\theta=\dfrac{v_x}{v_y}$ (the angle with the vertical); $\sqrt3$ is the ratio of the speeds $\dfrac{v_2}{v_1}=\dfrac{u/\cos60^\circ}{u/\cos30^\circ}$, not of the times; 9 is the ratio of the vertical distances fallen ($y\propto t^2$).'))

# V29 難：水平位移 = 垂直位移時的速度方向
a = math.degrees(math.atan(2))
Q.append(mc(3,
    r'一個球從高處被水平拋出。當球的垂直下落距離等於其水平位移時，球的速度與水平所成的角是多少？忽略空氣阻力。',
    r'A ball is thrown horizontally from a height. When the vertical distance it has fallen equals its horizontal displacement, what angle does its velocity make with the horizontal? Neglect air resistance.',
    deg(a), [deg(45), deg(90 - a), deg(math.degrees(math.atan(math.sqrt(2))))],
    r'$ut=\frac{1}{2}gt^2$ 得 $gt=2u$，即 $v_y=2v_x$。$\tan\theta=2$，$\theta=%s^\circ$。$45.0^\circ$ 是位移的方向，不是速度的方向；%s 是與鉛垂所成的角；%s 是誤得 $\tan\theta=\sqrt2$。' % (sf(a), deg(90 - a), deg(math.degrees(math.atan(math.sqrt(2))))),
    r'$ut=\frac{1}{2}gt^2$ gives $gt=2u$, i.e. $v_y=2v_x$. $\tan\theta=2$, $\theta=%s^\circ$. $45.0^\circ$ is the direction of the displacement, not of the velocity; %s is the angle with the vertical; %s comes from wrongly getting $\tan\theta=\sqrt2$.' % (sf(a), deg(90 - a), deg(math.degrees(math.atan(math.sqrt(2)))))))

# V30 中：某刻的動能
m, u, t = 0.25, 6.0, 0.50
vy = g * t
KE = 0.5 * m * (u * u + vy * vy)
Q.append(mc(2,
    r'一個質量為 0.25 kg 的球以 6.0 m s$^{-1}$ 的速率從高處被水平拋出。拋出後 0.50 s（球仍在空中），球的動能是多少？' + GZ,
    r'A ball of mass 0.25 kg is thrown horizontally at 6.0 m s$^{-1}$ from a height. What is its kinetic energy 0.50 s after it is thrown (still in the air)? ' + GE,
    sf(KE) + ' J', [sf(0.5 * m * u * u) + ' J', sf(0.5 * m * vy * vy) + ' J', sf(0.5 * m * (u + vy) ** 2) + ' J'],
    r'$v_y=9.81(0.50)=%s$ %s；$v^2=6.0^2+%s^2$；$KE=\frac{1}{2}(0.25)v^2=%s$ J。%s J 只計水平分量；%s J 只計垂直分量；%s J 是把分量相加後才平方。' % (sf(vy), U, sf(vy), sf(KE), sf(0.5 * m * u * u), sf(0.5 * m * vy * vy), sf(0.5 * m * (u + vy) ** 2)),
    r'$v_y=9.81(0.50)=%s$ %s; $v^2=6.0^2+%s^2$; $KE=\frac{1}{2}(0.25)v^2=%s$ J. %s J uses only the horizontal component; %s J uses only the vertical component; %s J adds the components before squaring.' % (sf(vy), U, sf(vy), sf(KE), sf(0.5 * m * u * u), sf(0.5 * m * vy * vy), sf(0.5 * m * (u + vy) ** 2))))

# V31 難：由位移求該刻速度
xs, ys = 4.0, 3.2
t = math.sqrt(2 * ys / g)
vx = xs / t
vy = g * t
v = math.hypot(vx, vy)
w1 = math.hypot(xs, ys) / t
w2 = vy
w3 = vx + vy
Q.append(mc(3,
    r'一個球從高處被水平拋出。某一刻，球已下落了 3.2 m，水平位移為 4.0 m。球在該刻的速率是多少？' + GZ,
    r'A ball is thrown horizontally from a height. At a certain instant it has fallen 3.2 m and its horizontal displacement is 4.0 m. What is its speed at that instant? ' + GE,
    sv(v), [sv(w1), sv(w2), sv(w3)],
    r'$3.2=\frac{1}{2}(9.81)t^2$，$t=%s$ s；$v_x=\dfrac{4.0}{%s}=%s$ %s；$v_y=gt=%s$ %s；$v=%s$ %s。%s 是位移大小除以時間（平均速度）；%s 只是垂直分量；%s 是把分量直接相加。' % (sf(t), sf(t), sf(vx), U, sf(vy), U, sf(v), U, sv(w1), sv(w2), sv(w3)),
    r'$3.2=\frac{1}{2}(9.81)t^2$, $t=%s$ s; $v_x=\dfrac{4.0}{%s}=%s$ %s; $v_y=gt=%s$ %s; $v=%s$ %s. %s is the displacement divided by time (average velocity); %s is only the vertical component; %s adds the components directly.' % (sf(t), sf(t), sf(vx), U, sf(vy), U, sf(v), U, sv(w1), sv(w2), sv(w3))))

# V32 易：由分量寫出初速度
vx, vy = 12.0, 9.0
v = math.hypot(vx, vy)
a = dg(vy=vy, vx=vx)
Q.append(mc(1,
    r'一個足球被踢出時，其初速度的水平分量為 12.0 m s$^{-1}$，垂直分量為 9.0 m s$^{-1}$ 向上。下列哪一項是足球的初速度？',
    r'When a football is kicked, the horizontal component of its initial velocity is 12.0 m s$^{-1}$ and the vertical component is 9.0 m s$^{-1}$ upwards. Which of the following is the initial velocity of the football?',
    ('%s %s，在水平之上 $%s^\\circ$' % (sf(v), U, sf(a)), '%s %s at $%s^\\circ$ above the horizontal' % (sf(v), U, sf(a))),
    [('%s %s，在水平之上 $%s^\\circ$' % (sf(v), U, sf(90 - a)), '%s %s at $%s^\\circ$ above the horizontal' % (sf(v), U, sf(90 - a))),
     ('%s %s，在水平之上 $%s^\\circ$' % (sf(vx + vy), U, sf(a)), '%s %s at $%s^\\circ$ above the horizontal' % (sf(vx + vy), U, sf(a))),
     ('%s %s，在水平之下 $%s^\\circ$' % (sf(v), U, sf(a)), '%s %s at $%s^\\circ$ below the horizontal' % (sf(v), U, sf(a)))],
    r'$v=\sqrt{12.0^2+9.0^2}=%s$ %s；$\tan\theta=\dfrac{9.0}{12.0}$，$\theta=%s^\circ$，垂直分量向上，所以在水平之上。$%s^\circ$ 是與鉛垂所成的角；%s %s 是把分量相加；「水平之下」方向錯。' % (sf(v), U, sf(a), sf(90 - a), sf(vx + vy), U),
    r'$v=\sqrt{12.0^2+9.0^2}=%s$ %s; $\tan\theta=\dfrac{9.0}{12.0}$, $\theta=%s^\circ$, above the horizontal since the vertical component is upwards. $%s^\circ$ is the angle with the vertical; %s %s adds the components; "below" has the wrong direction.' % (sf(v), U, sf(a), sf(90 - a), sf(vx + vy), U)))

# V33 中：無人機投下包裹，落地速度
u, h = 8.0, 30.0
vy = math.sqrt(2 * g * h)
v = math.hypot(u, vy)
a = dg(vy=vy, vx=u)
Q.append(mc(2,
    r'一架無人機在離地 30.0 m 的高度以 8.0 m s$^{-1}$ 的恆定速度水平飛行，並在某一刻放下一個小包裹。包裹落地前一刻，相對地面的速度是多少？' + GZ,
    r'A drone flies horizontally at a constant velocity of 8.0 m s$^{-1}$ at a height of 30.0 m and releases a small parcel at a certain instant. What is the velocity of the parcel relative to the ground just before it lands? ' + GE,
    ('%s %s，在水平之下 $%s^\\circ$' % (sf(v), U, sf(a)), '%s %s at $%s^\\circ$ below the horizontal' % (sf(v), U, sf(a))),
    [('%s %s，鉛垂向下' % (sf(vy), U), '%s %s vertically downwards' % (sf(vy), U)),
     ('%s %s，在水平之下 $%s^\\circ$' % (sf(v), U, sf(90 - a)), '%s %s at $%s^\\circ$ below the horizontal' % (sf(v), U, sf(90 - a))),
     ('%s %s，在水平之下 $%s^\\circ$' % (sf(u + vy), U, sf(a)), '%s %s at $%s^\\circ$ below the horizontal' % (sf(u + vy), U, sf(a)))],
    r'包裹離開時具有無人機的水平速度 8.0 %s。$v_y=\sqrt{2(9.81)(30.0)}=%s$ %s；$v=%s$ %s；$\tan\theta=\dfrac{%s}{8.0}$，$\theta=%s^\circ$ 在水平之下。「鉛垂向下」忽略了包裹的水平速度；$%s^\circ$ 是與鉛垂所成的角；%s %s 是把分量相加。' % (U, sf(vy), U, sf(v), U, sf(vy), sf(a), sf(90 - a), sf(u + vy), U),
    r'The parcel leaves with the horizontal velocity of the drone, 8.0 %s. $v_y=\sqrt{2(9.81)(30.0)}=%s$ %s; $v=%s$ %s; $\tan\theta=\dfrac{%s}{8.0}$, $\theta=%s^\circ$ below the horizontal. "Vertically downwards" ignores the horizontal velocity of the parcel; $%s^\circ$ is the angle with the vertical; %s %s adds the components.' % (U, sf(vy), U, sf(v), U, sf(vy), sf(a), sf(90 - a), sf(u + vy), U)))

# =====================================================================
# 平拋運動（horiz）：MC 17 題
# =====================================================================
T = 'horiz'

# H1 易：由高度求時間
h = 0.95
t = math.sqrt(2 * h / g)
Q.append(mc(1,
    r'一顆彈珠以某速率從 0.95 m 高的檯邊水平滾出。彈珠由離開檯邊至落地需時多久？' + GZ,
    r'A marble rolls horizontally off the edge of a 0.95 m high bench at a certain speed. How long does it take to reach the floor after leaving the edge? ' + GE,
    sf(t) + ' s', [sf(math.sqrt(h / g)) + ' s', sf(2 * h / g) + ' s', sf(h / g) + ' s'],
    r'垂直方向初速為零：$h=\frac{1}{2}gt^2$，$t=\sqrt{\dfrac{2(0.95)}{9.81}}=%s$ s，與水平速率無關。%s s 漏了 2；%s s 忘了開方；%s s 是 $h/g$，公式錯誤。' % (sf(t), sf(math.sqrt(h / g)), sf(2 * h / g), sf(h / g)),
    r'The initial vertical velocity is zero: $h=\frac{1}{2}gt^2$, $t=\sqrt{\dfrac{2(0.95)}{9.81}}=%s$ s, independent of the horizontal speed. %s s drops the 2; %s s forgets the square root; %s s uses $h/g$, a wrong formula.' % (sf(t), sf(math.sqrt(h / g)), sf(2 * h / g), sf(h / g))))

# H2 易：射程 = u t
u, t = 3.5, 0.60
Q.append(mc(1,
    r'一個皮球以 3.5 m s$^{-1}$ 的速率從矮牆頂被水平踢出，0.60 s 後落地。忽略空氣阻力。皮球落地點與牆之間的水平距離是多少？',
    r'A rubber ball is kicked horizontally off the top of a low wall at 3.5 m s$^{-1}$ and lands 0.60 s later. Neglect air resistance. What is the horizontal distance between the landing point and the wall?',
    sf(u * t) + ' m', [sf(0.5 * u * t) + ' m', sf(0.5 * g * t * t) + ' m', sf(u / t) + ' m'],
    r'水平方向勻速：$x=ut=3.5\times0.60=%s$ m。%s m 是誤加 $\frac{1}{2}$（水平方向沒有加速度）；%s m 是下落高度 $\frac{1}{2}gt^2$；%s m 是誤用 $u/t$。' % (sf(u * t), sf(0.5 * u * t), sf(0.5 * g * t * t), sf(u / t)),
    r'Uniform horizontal motion: $x=ut=3.5\times0.60=%s$ m. %s m wrongly includes $\frac{1}{2}$ (no horizontal acceleration); %s m is the height fallen $\frac{1}{2}gt^2$; %s m wrongly uses $u/t$.' % (sf(u * t), sf(0.5 * u * t), sf(0.5 * g * t * t), sf(u / t))))

# H3 易：判斷題（速率加倍）
Q.append(mc(1,
    r'一個球從某高度被水平拋出，落在地上。現從同一點以兩倍的速率把球水平拋出。忽略空氣阻力。與原來比較，下列哪些陳述是正確的？\\(1) 球落地時速度的垂直分量不變。\\(2) 球落地時的速度與水平所成的角較小。\\(3) 由拋出點至落地點的位移大小加倍。',
    r'A ball is thrown horizontally from a certain height and lands on the ground. It is now thrown horizontally from the same point at twice the speed. Neglect air resistance. Compared with before, which of the following statements is/are correct?\\(1) The vertical component of the velocity on landing is unchanged.\\(2) The angle between the velocity on landing and the horizontal is smaller.\\(3) The magnitude of the displacement from the point of projection to the landing point is doubled.',
    st('12'), [st('1'), st('13'), st('123')],
    r'高度不變，$v_y^2=2gh$，落地時垂直分量不變，(1) 正確。$\tan\theta=\dfrac{v_y}{u}$，$v_y$ 不變而 $u$ 加倍，$\theta$ 變小，(2) 正確。水平位移加倍，但垂直位移（高度）不變，所以位移大小 $\sqrt{x^2+h^2}$ 不會加倍，(3) 錯。',
    r'The height is unchanged, so $v_y^2=2gh$ gives the same vertical component on landing: (1) is correct. $\tan\theta=\dfrac{v_y}{u}$ with $v_y$ unchanged and $u$ doubled, so $\theta$ is smaller: (2) is correct. The horizontal displacement doubles but the vertical displacement (the height) is unchanged, so the magnitude $\sqrt{x^2+h^2}$ does not double: (3) is wrong.'))

# H4 易：由崖高求時間（常見錯誤：用水平速度）
h, u = 45.0, 15.0
t = math.sqrt(2 * h / g)
Q.append(mc(1,
    r'一塊石以 15.0 m s$^{-1}$ 的速率從 45.0 m 高的崖頂被水平拋出。石落到崖下地面需時多久？' + GZ,
    r'A stone is thrown horizontally at 15.0 m s$^{-1}$ from the top of a 45.0 m high cliff. How long does it take to reach the ground below? ' + GE,
    sf(t) + ' s', [sf(h / u) + ' s', sf(math.sqrt(h / g)) + ' s', sf(2 * h / g) + ' s'],
    r'時間由垂直方向決定：$45.0=\frac{1}{2}(9.81)t^2$，$t=%s$ s。%s s 是誤把高度除以水平速率；%s s 漏了 2；%s s 忘了開方。' % (sf(t), sf(h / u), sf(math.sqrt(h / g)), sf(2 * h / g)),
    r'The time is fixed by the vertical motion: $45.0=\frac{1}{2}(9.81)t^2$, $t=%s$ s. %s s wrongly divides the height by the horizontal speed; %s s drops the 2; %s s forgets the square root.' % (sf(t), sf(h / u), sf(math.sqrt(h / g)), sf(2 * h / g))))

# H5 中：由高度及速率求射程（有圖）
u, h = 6.5, 3.2
t = math.sqrt(2 * h / g)
R = u * t
Q.append(mc(2,
    r'如下圖所示，一個球以 6.5 m s$^{-1}$ 的速率從 3.2 m 高的平台邊緣被水平踢出（圖不按比例）。球落地點與平台邊緣正下方之間的距離 $d$ 是多少？' + GZ,
    r'As shown in the figure, a ball is kicked horizontally at 6.5 m s$^{-1}$ off the edge of a 3.2 m high platform (not to scale). What is the distance $d$ between the landing point and the point directly below the edge? ' + GE,
    sf(R) + ' m', [sf(u * math.sqrt(h / g)) + ' m', sf(u * 2 * h / g) + ' m', sf(u * u / g) + ' m'],
    r'$t=\sqrt{\dfrac{2(3.2)}{9.81}}=%s$ s；$d=ut=6.5(%s)=%s$ m。%s m 是求時間時漏了 2；%s m 是求時間時忘了開方；%s m 是誤用 $u^2/g$。' % (sf(t), sf(t), sf(R), sf(u * math.sqrt(h / g)), sf(u * 2 * h / g), sf(u * u / g)),
    r'$t=\sqrt{\dfrac{2(3.2)}{9.81}}=%s$ s; $d=ut=6.5(%s)=%s$ m. %s m drops the 2 when finding the time; %s m forgets the square root; %s m wrongly uses $u^2/g$.' % (sf(t), sf(t), sf(R), sf(u * math.sqrt(h / g)), sf(u * 2 * h / g), sf(u * u / g)),
    **same(scene('zh', H=2.2, R=4.6, ulab=r'6.5 m s$^{-1}$', hlab='3.2 m', Rlab='$d$'))))

# H6 中：由射程求初速
h, R = 0.80, 1.20
t = math.sqrt(2 * h / g)
u = R / t
Q.append(mc(2,
    r'一架玩具車從 0.80 m 高的長椅水平駛出，落在離長椅邊正下方 1.20 m 的地上。玩具車離開長椅時的速率是多少？' + GZ,
    r'A toy car leaves a 0.80 m high bench horizontally and lands on the floor 1.20 m from the point directly below the edge of the bench. At what speed does it leave the bench? ' + GE,
    sv(u), [sv(R / h), sv(R / (2 * t)), sv(R / math.sqrt(h / g))],
    r'$t=\sqrt{\dfrac{2(0.80)}{9.81}}=%s$ s；$u=\dfrac{1.20}{%s}=%s$ %s。%s 是誤把距離除以高度；%s 是多除了 2；%s 是求時間時漏了 2。' % (sf(t), sf(t), sf(u), U, sv(R / h), sv(R / (2 * t)), sv(R / math.sqrt(h / g))),
    r'$t=\sqrt{\dfrac{2(0.80)}{9.81}}=%s$ s; $u=\dfrac{1.20}{%s}=%s$ %s. %s divides the distance by the height; %s divides by an extra 2; %s drops the 2 when finding the time.' % (sf(t), sf(t), sf(u), U, sv(R / h), sv(R / (2 * t)), sv(R / math.sqrt(h / g)))))

# H7 中：由射程及速率求高度
u, R = 5.5, 3.0
t = R / u
h = 0.5 * g * t * t
Q.append(mc(2,
    r'一條水管水平地固定在牆上，水以 5.5 m s$^{-1}$ 的速率從管口射出，落在離管口正下方 3.0 m 的地上。視水為一連串獨立的水點。管口離地多高？' + GZ,
    r'A hose is fixed horizontally on a wall. Water leaves the nozzle at 5.5 m s$^{-1}$ and lands on the ground 3.0 m from the point directly below the nozzle. Treat the water as a stream of separate drops. How high is the nozzle above the ground? ' + GE,
    sf(h) + ' m', [sf(g * t * t) + ' m', sf(g * t) + ' m', sf(0.5 * g * t) + ' m'],
    r'$t=\dfrac{3.0}{5.5}=%s$ s；$h=\frac{1}{2}gt^2=\frac{1}{2}(9.81)(%s)^2=%s$ m。%s m 漏了 $\frac{1}{2}$；%s m 及 %s m 是忘了把 $t$ 平方。' % (sf(t), sf(t), sf(h), sf(g * t * t), sf(g * t), sf(0.5 * g * t)),
    r'$t=\dfrac{3.0}{5.5}=%s$ s; $h=\frac{1}{2}gt^2=\frac{1}{2}(9.81)(%s)^2=%s$ m. %s m drops the $\frac{1}{2}$; %s m and %s m forget to square $t$.' % (sf(t), sf(t), sf(h), sf(g * t * t), sf(g * t), sf(0.5 * g * t))))

# H8 中：比例（高度 ×4，速率減半）
Q.append(mc(2,
    r'一個球以速率 $u$ 從高度 $h$ 被水平拋出，水平射程為 $R$。若改為以速率 $\frac{1}{2}u$ 從高度 $4h$ 被水平拋出，水平射程變為多少？忽略空氣阻力。',
    r'A ball thrown horizontally at speed $u$ from height $h$ has a horizontal range $R$. If it is instead thrown horizontally at speed $\frac{1}{2}u$ from height $4h$, what will the horizontal range be? Neglect air resistance.',
    '$R$', [r'$2R$', r'$\frac{1}{2}R$', r'$4R$'],
    r'$t=\sqrt{2h/g}\propto\sqrt{h}$：高度變 4 倍，時間變 2 倍。$R=ut$：$\frac{1}{2}u\times2t=ut=R$，不變。$2R$ 是漏了速率減半；$\frac{1}{2}R$ 是漏了時間加倍；$4R$ 是誤以為 $t\propto h$ 而又忽略了速率減半。',
    r'$t=\sqrt{2h/g}\propto\sqrt{h}$: 4 times the height gives twice the time. $R=ut$: $\frac{1}{2}u\times2t=ut=R$, unchanged. $2R$ ignores halving the speed; $\frac{1}{2}R$ ignores doubling the time; $4R$ comes from taking $t\propto h$ and ignoring the speed change.'))

# H9 中：飛機投物資，提前投放的距離
h, u = 150.0, 60.0
t = math.sqrt(2 * h / g)
R = u * t
Q.append(mc(2,
    r'一架救援飛機在離地 150 m 的高度以 60.0 m s$^{-1}$ 水平飛行，要把一個物資箱投到地面的目標上。飛機應在目標之前多遠的水平距離放下物資箱？' + GZ,
    r'A rescue plane flies horizontally at 60.0 m s$^{-1}$ at a height of 150 m and is to drop a supply box onto a target on the ground. At what horizontal distance before the target should the box be released? ' + GE,
    sf(R) + ' m', ['0 m', sf(u * 2 * h / g) + ' m', sf(u * math.sqrt(h / g)) + ' m'],
    r'物資箱放下時具有飛機的水平速度 60.0 %s。$t=\sqrt{\dfrac{2(150)}{9.81}}=%s$ s；距離 $=60.0(%s)=%s$ m。0 m 是誤以為物資箱會鉛垂落下；%s m 是求時間時忘了開方；%s m 是漏了 2。' % (U, sf(t), sf(t), sf(R), sf(u * 2 * h / g), sf(u * math.sqrt(h / g))),
    r'The box leaves with the horizontal velocity of the plane, 60.0 %s. $t=\sqrt{\dfrac{2(150)}{9.81}}=%s$ s; distance $=60.0(%s)=%s$ m. 0 m assumes the box falls vertically; %s m forgets the square root; %s m drops the 2.' % (U, sf(t), sf(t), sf(R), sf(u * 2 * h / g), sf(u * math.sqrt(h / g)))))

# H10 中：t 後的位移大小
u, t = 8.0, 0.50
x, y = u * t, 0.5 * g * t * t
d = math.hypot(x, y)
Q.append(mc(2,
    r'一個球以 8.0 m s$^{-1}$ 的速率從高處被水平拋出。拋出後 0.50 s（球仍在空中），球與拋出點之間的距離是多少？' + GZ,
    r'A ball is thrown horizontally at 8.0 m s$^{-1}$ from a height. What is the distance between the ball and the point of projection 0.50 s after it is thrown (still in the air)? ' + GE,
    sf(d) + ' m', [sf(x + y) + ' m', sf(x) + ' m', sf(math.hypot(x, g * t * t)) + ' m'],
    r'$x=8.0(0.50)=%s$ m；$y=\frac{1}{2}(9.81)(0.50)^2=%s$ m；距離 $=\sqrt{x^2+y^2}=%s$ m。%s m 是把兩個位移直接相加；%s m 只計水平位移；%s m 是求 $y$ 時漏了 $\frac{1}{2}$。' % (sf(x), sf(y), sf(d), sf(x + y), sf(x), sf(math.hypot(x, g * t * t))),
    r'$x=8.0(0.50)=%s$ m; $y=\frac{1}{2}(9.81)(0.50)^2=%s$ m; distance $=\sqrt{x^2+y^2}=%s$ m. %s m adds the displacements directly; %s m is only the horizontal displacement; %s m drops the $\frac{1}{2}$ in $y$.' % (sf(x), sf(y), sf(d), sf(x + y), sf(x), sf(math.hypot(x, g * t * t)))))

# H11 中：發球機射向牆上標記
u, D = 20.0, 3.0
t = D / u
y = 0.5 * g * t * t
Q.append(mc(2,
    r'一部網球發球機把網球以 20.0 m s$^{-1}$ 的速率水平射出，射出時網球正對着 3.0 m 外一幅垂直牆壁上的標記 X。網球擊中牆壁的位置在 X 之下多遠？' + GZ,
    r'A tennis ball machine fires a ball horizontally at 20.0 m s$^{-1}$, aimed directly at a mark X on a vertical wall 3.0 m away. How far below X does the ball hit the wall? ' + GE,
    sf(y) + ' m', [sf(g * t * t) + ' m', sf(g * t) + ' m', '0 m'],
    r'$t=\dfrac{3.0}{20.0}=%s$ s；下落 $=\frac{1}{2}(9.81)(%s)^2=%s$ m。%s m 漏了 $\frac{1}{2}$；%s m 是 $gt$（那是速度分量）；0 m 是忘了網球在飛行中同時下落。' % (sf(t), sf(t), sf(y), sf(g * t * t), sf(g * t)),
    r'$t=\dfrac{3.0}{20.0}=%s$ s; drop $=\frac{1}{2}(9.81)(%s)^2=%s$ m. %s m drops the $\frac{1}{2}$; %s m is $gt$ (a velocity component); 0 m forgets that the ball falls during its flight.' % (sf(t), sf(t), sf(y), sf(g * t * t), sf(g * t))))

# H12 中：概念（誰先落地）
Q.append(mc(2,
    r'在同一高度，球 X 被水平拋出，同時球 Y 由靜止被放手落下；另一個球 Z 在同一時刻以較大的速率被水平拋出。忽略空氣阻力。下列哪一項正確？',
    r'From the same height, ball X is thrown horizontally while ball Y is released from rest at the same instant; at the same instant ball Z is thrown horizontally at a higher speed. Neglect air resistance. Which of the following is correct?',
    ('三個球同時落地', 'All three balls land at the same time'),
    [('Y 最先落地，Z 最後落地', 'Y lands first and Z lands last'),
     ('Z 最先落地，Y 最後落地', 'Z lands first and Y lands last'),
     ('X 和 Z 同時落地，Y 較早落地', 'X and Z land together, and Y lands earlier')],
    r'三個球的垂直初速都是零，垂直加速度都是 $g$，下落相同高度所需時間相同，與水平速率無關。水平速率只影響落地點的遠近。',
    r'All three have zero initial vertical velocity and the same vertical acceleration $g$, so they take the same time to fall the same height, regardless of their horizontal speeds. The horizontal speed only affects where they land.'))

# H13 難：樓梯
u, sh, sw = 2.0, 0.25, 0.30
nreq = 2 * u * u * sh / (g * sw * sw)
n = math.ceil(nreq)
assert n == 3
Q.append(mc(3,
    r'一個球以 2.0 m s$^{-1}$ 的速率從樓梯最頂一級的邊緣水平滾出。每級樓梯高 0.25 m、闊 0.30 m。球最先撞到哪一級（最頂一級之下第一級為第 1 級）？' + GZ,
    r'A ball rolls horizontally off the edge of the top step of a staircase at 2.0 m s$^{-1}$. Each step is 0.25 m high and 0.30 m wide. Which step does the ball hit first (the first step below the top is step 1)? ' + GE,
    ('第 3 級', 'step 3'), [('第 1 級', 'step 1'), ('第 2 級', 'step 2'), ('第 4 級', 'step 4')],
    r'球越過第 $n$ 級邊緣（$x=0.30n$）時，下落 $y=\dfrac{gx^2}{2u^2}=\dfrac{9.81(0.30n)^2}{2(2.0)^2}=%s n^2$ m。若 $y<0.25n$，球仍在第 $n$ 級邊緣之上，會越過該級。$%s n^2\ge0.25n$ 需 $n\ge%s$，所以最先撞到第 3 級。' % (sf(g * sw * sw / (2 * u * u)), sf(g * sw * sw / (2 * u * u)), sf(nreq)),
    r'When the ball passes the edge of step $n$ ($x=0.30n$) it has fallen $y=\dfrac{gx^2}{2u^2}=\dfrac{9.81(0.30n)^2}{2(2.0)^2}=%s n^2$ m. If $y<0.25n$ it is still above the edge of step $n$ and clears it. $%s n^2\ge0.25n$ requires $n\ge%s$, so it first hits step 3.' % (sf(g * sw * sw / (2 * u * u)), sf(g * sw * sw / (2 * u * u)), sf(nreq))))

# H14 難：兩個高度落在同一點
Q.append(mc(3,
    r'球 P 從高度 $h$ 被水平拋出，球 Q 從同一鉛垂線上高度 $4h$ 被水平拋出，兩球落在地面同一點。忽略空氣阻力。P 與 Q 的拋出速率之比 $u_P:u_Q$ 是多少？',
    r'Ball P is thrown horizontally from height $h$ and ball Q is thrown horizontally from height $4h$ on the same vertical line. Both land at the same point on the ground. Neglect air resistance. What is the ratio of their launch speeds $u_P:u_Q$?',
    '2 : 1', ['4 : 1', '1 : 2', r'$\sqrt2$ : 1'],
    r'$t\propto\sqrt h$：$t_Q=2t_P$。射程相同，$u_Pt_P=u_Qt_Q$，$u_P:u_Q=t_Q:t_P=2:1$。4 : 1 是誤以為 $t\propto h$；1 : 2 是比例倒轉；$\sqrt2$ : 1 是多開了一次方。',
    r'$t\propto\sqrt h$: $t_Q=2t_P$. Equal ranges: $u_Pt_P=u_Qt_Q$, so $u_P:u_Q=t_Q:t_P=2:1$. 4 : 1 assumes $t\propto h$; 1 : 2 inverts the ratio; $\sqrt2$ : 1 takes an extra square root.'))

# H15 難：跳過天台之間的空隙
h1, h2, gap = 12.0, 9.0, 5.0
t = math.sqrt(2 * (h1 - h2) / g)
u = gap / t
w1, w2, w3 = gap / math.sqrt(2 * h1 / g), gap / math.sqrt(2 * h2 / g), gap / math.sqrt((h1 - h2) / g)
Q.append(mc(3,
    r'一個網球從一座 12.0 m 高的大廈天台邊緣被水平拋出，要落在相隔 5.0 m、高 9.0 m 的另一座大廈的天台上（見下圖，不按比例）。網球的最小拋出速率是多少？' + GZ,
    r'A tennis ball is thrown horizontally from the edge of the roof of a 12.0 m tall building so as to land on the roof of another building, 9.0 m tall, which is 5.0 m away (see the figure, not to scale). What is the minimum launch speed of the ball? ' + GE,
    sv(u), [sv(w1), sv(w2), sv(w3)],
    r'網球要在下落 $12.0-9.0=3.0$ m 時越過 5.0 m 的空隙。$t=\sqrt{\dfrac{2(3.0)}{9.81}}=%s$ s；$u_{\min}=\dfrac{5.0}{%s}=%s$ %s。%s 是用了 12.0 m；%s 是用了 9.0 m；%s 是求時間時漏了 2。' % (sf(t), sf(t), sf(u), U, sv(w1), sv(w2), sv(w3)),
    r'The ball must cross the 5.0 m gap while falling $12.0-9.0=3.0$ m. $t=\sqrt{\dfrac{2(3.0)}{9.81}}=%s$ s; $u_{\min}=\dfrac{5.0}{%s}=%s$ %s. %s uses 12.0 m; %s uses 9.0 m; %s drops the 2 when finding the time.' % (sf(t), sf(t), sf(u), U, sv(w1), sv(w2), sv(w3)),
    **same(PIC + r'\fill[gray!25] (0,0) rectangle (1.8,3.2); \draw[thick] (0,0) rectangle (1.8,3.2);'
           r'\fill[gray!25] (4.0,0) rectangle (6.0,2.4); \draw[thick] (4.0,0) rectangle (6.0,2.4);'
           r'\draw[thick] (-0.5,0) -- (6.5,0); \fill (1.8,3.2) circle (0.09);'
           r'\draw[dashed] (1.8,3.2) .. controls (3.0,3.2) and (3.8,2.9) .. (4.25,2.4);'
           + vec(1.8, 3.2, 0, 1.0, '$u$') + dimv(-0.3, 0, 3.2, '12.0 m') + dimv(6.3, 0, 2.4, '9.0 m', 'right')
           + dimh(1.8, 4.0, 1.4, '5.0 m', 'above') + END)))

# H16 中：頻閃相片的垂直間距
T_ = 0.10
dy = 0.5 * g * ((3 * T_) ** 2 - (2 * T_) ** 2)
Q.append(mc(2,
    r'一個被水平拋出的球以頻閃攝影每隔 0.10 s 拍下一個影像，第 1 個影像是拋出的一刻。第 3 個與第 4 個影像之間的鉛垂距離是多少？' + GZ,
    r'A ball thrown horizontally is photographed stroboscopically every 0.10 s, the 1st image being taken at the instant of projection. What is the vertical distance between the 3rd and 4th images? ' + GE,
    sf(dy) + ' m', [sf(0.5 * g * (3 * T_) ** 2) + ' m', sf(0.5 * g * ((4 * T_) ** 2 - (3 * T_) ** 2)) + ' m', sf(0.5 * g * T_ ** 2) + ' m'],
    r'第 3、4 個影像在 $t=0.20$ s 和 $0.30$ s：$\Delta y=\frac{1}{2}(9.81)(0.30^2-0.20^2)=%s$ m。%s m 是第 4 個影像離拋出點的總下落距離；%s m 是誤把第 3 個影像當作 $t=0.30$ s；%s m 是第一段 0.10 s 的下落距離。' % (sf(dy), sf(0.5 * g * (3 * T_) ** 2), sf(0.5 * g * ((4 * T_) ** 2 - (3 * T_) ** 2)), sf(0.5 * g * T_ ** 2)),
    r'The 3rd and 4th images are at $t=0.20$ s and $0.30$ s: $\Delta y=\frac{1}{2}(9.81)(0.30^2-0.20^2)=%s$ m. %s m is the total fall of the 4th image; %s m wrongly takes the 3rd image at $t=0.30$ s; %s m is the fall in the first 0.10 s.' % (sf(dy), sf(0.5 * g * (3 * T_) ** 2), sf(0.5 * g * ((4 * T_) ** 2 - (3 * T_) ** 2)), sf(0.5 * g * T_ ** 2))))

# H17 易：射程
u, t = 1.6, 0.35
Q.append(mc(1,
    r'一顆鋼珠以 1.6 m s$^{-1}$ 的速率從實驗檯邊水平滾出，在空中經過 0.35 s 後落地。忽略空氣阻力。落地點與檯邊正下方之間的距離是多少？',
    r'A steel ball rolls horizontally off the edge of a laboratory bench at 1.6 m s$^{-1}$ and lands after 0.35 s in the air. Neglect air resistance. What is the distance between the landing point and the point directly below the edge?',
    sf(u * t) + ' m', [sf(0.5 * g * t * t) + ' m', sf(u / t) + ' m', sf(0.5 * u * t) + ' m'],
    r'$x=ut=1.6\times0.35=%s$ m。%s m 是檯的高度 $\frac{1}{2}gt^2$；%s m 是誤用 $u/t$；%s m 是誤加 $\frac{1}{2}$。' % (sf(u * t), sf(0.5 * g * t * t), sf(u / t), sf(0.5 * u * t)),
    r'$x=ut=1.6\times0.35=%s$ m. %s m is the bench height $\frac{1}{2}gt^2$; %s m wrongly uses $u/t$; %s m wrongly includes $\frac{1}{2}$.' % (sf(u * t), sf(0.5 * g * t * t), sf(u / t), sf(0.5 * u * t))))

# =====================================================================
# 任何時刻的速度（vel）：SQ 20 題
# =====================================================================
T = 'vel'

# VS1 易：崖頂平拋
u, h = 9.0, 20.0
t = math.sqrt(2 * h / g); vy = g * t; v = math.hypot(u, vy); a = dg(vy=vy, vx=u)
Q.append(sq(1,
    r'如圖所示，一塊石以 9.0 m s$^{-1}$ 的速率從 20.0 m 高的崖頂被水平拋出，落在崖下的平地上（圖不按比例）。' + GZ,
    r'As shown in the figure, a stone is thrown horizontally at 9.0 m s$^{-1}$ from the top of a 20.0 m high cliff and lands on the level ground below (not to scale). ' + GE,
    [P(2, 3, r'求石在空中的時間。', r'Find the time the stone spends in the air.',
       r'$20.0=\frac{1}{2}(9.81)t^2$ 1M；$t=%s$ s 1A' % sf(t), r'$20.0=\frac{1}{2}(9.81)t^2$ 1M; $t=%s$ s 1A' % sf(t), '1M+1A'),
     P(1, 2, r'求石落地前一刻速度的垂直分量。', r'Find the vertical component of the velocity of the stone just before it lands.',
       r'$v_y=gt=9.81(%s)=%s$ %s（向下）1A' % (sf(t), sf(vy), U), r'$v_y=gt=9.81(%s)=%s$ %s (downwards) 1A' % (sf(t), sf(vy), U), '1A'),
     P(3, 4, r'求石落地前一刻的速度（大小及方向）。', r'Find the velocity (magnitude and direction) of the stone just before it lands.',
       r'$v=\sqrt{9.0^2+%s^2}$ 1M；$=%s$ %s 1A；$\tan\theta=\dfrac{%s}{9.0}$，$\theta=%s^\circ$ 在水平之下 1A' % (sf(vy), sf(v), U, sf(vy), sf(a)),
       r'$v=\sqrt{9.0^2+%s^2}$ 1M; $=%s$ %s 1A; $\tan\theta=\dfrac{%s}{9.0}$, $\theta=%s^\circ$ below the horizontal 1A' % (sf(vy), sf(v), U, sf(vy), sf(a)), '1M+1A+1A')],
    **same(scene('zh', H=2.6, R=4.4, ulab=r'9.0 m s$^{-1}$', hlab='20.0 m'))))

# VS2 易：檯邊滾出，解釋落地速率較大
u, h = 2.8, 1.10
vy = math.sqrt(2 * g * h); v = math.hypot(u, vy)
Q.append(sq(1,
    r'一顆彈珠以 2.8 m s$^{-1}$ 的速率從 1.10 m 高的檯邊水平滾出，落在地上（見圖）。' + GZ,
    r'A marble rolls horizontally off the edge of a 1.10 m high bench at 2.8 m s$^{-1}$ and lands on the floor (see the figure). ' + GE,
    [P(2, 3, r'求彈珠落地前一刻速度的垂直分量。', r'Find the vertical component of the velocity of the marble just before it lands.',
       r'$v_y^2=2gh=2(9.81)(1.10)$ 1M；$v_y=%s$ %s 1A' % (sf(vy), U), r'$v_y^2=2gh=2(9.81)(1.10)$ 1M; $v_y=%s$ %s 1A' % (sf(vy), U), '1M+1A'),
     P(2, 2, r'求彈珠落地前一刻的速率。', r'Find the speed of the marble just before it lands.',
       r'$v=\sqrt{2.8^2+%s^2}$ 1M；$=%s$ %s 1A' % (sf(vy), sf(v), U), r'$v=\sqrt{2.8^2+%s^2}$ 1M; $=%s$ %s 1A' % (sf(vy), sf(v), U), '1M+1A'),
     P(2, 3, r'彈珠在空中時速度的水平分量保持 2.8 m s$^{-1}$。解釋為何彈珠的速率仍會增加。', r'The horizontal component of the velocity of the marble stays at 2.8 m s$^{-1}$ while it is in the air. Explain why its speed still increases.',
       r'重力只在垂直方向作用，令垂直分量由零不斷增加 1；速率是兩個分量的合成 $\sqrt{v_x^2+v_y^2}$，$v_x$ 不變而 $v_y$ 增大，所以速率增加 1',
       r'Gravity acts only vertically, so the vertical component increases from zero 1; the speed is the resultant $\sqrt{v_x^2+v_y^2}$; with $v_x$ constant and $v_y$ increasing, the speed increases 1', '1+1')],
    **figs(lambda L: scene(L, H=1.8, R=3.2, plat={'zh': '檯', 'en': 'bench'}[L], ulab=r'2.8 m s$^{-1}$', hlab='1.10 m'))))

# VS3 易：數據表（各時刻的速度分量）
u = 4.0
ts = [0, 0.20, 0.40, 0.60]
vys = [g * t for t in ts]
v6 = math.hypot(u, vys[3]); a6 = dg(vy=vys[3], vx=u)
Q.append(sq(1,
    r'一個球以 4.0 m s$^{-1}$ 的速率從高處被水平拋出。下表列出拋出後不同時刻球的速度的水平分量 $v_x$ 及垂直分量 $v_y$（向下），部分數值未填。' + GZ,
    r'A ball is thrown horizontally at 4.0 m s$^{-1}$ from a height. The table lists the horizontal component $v_x$ and the vertical component $v_y$ (downwards) of its velocity at different times after projection; some values are missing. ' + GE,
    [P(2, 2, r'寫出表中 X 和 Y 的值。', r'Write down the values of X and Y in the table.',
       r'X $=4.0$ %s（水平分量不變）1A；Y $=9.81(0.40)=%s$ %s 1A' % (U, sf(vys[2]), U),
       r'X $=4.0$ %s (horizontal component unchanged) 1A; Y $=9.81(0.40)=%s$ %s 1A' % (U, sf(vys[2]), U), '1A+1A'),
     P(3, 4, r'求球在 $t=0.60$ s 時的速度（大小及方向）。', r'Find the velocity (magnitude and direction) of the ball at $t=0.60$ s.',
       r'$v_y=9.81(0.60)=%s$ %s；$v=\sqrt{4.0^2+%s^2}$ 1M；$=%s$ %s 1A；$\theta=\tan^{-1}\dfrac{%s}{4.0}=%s^\circ$ 在水平之下 1A' % (sf(vys[3]), U, sf(vys[3]), sf(v6), U, sf(vys[3]), sf(a6)),
       r'$v_y=9.81(0.60)=%s$ %s; $v=\sqrt{4.0^2+%s^2}$ 1M; $=%s$ %s 1A; $\theta=\tan^{-1}\dfrac{%s}{4.0}=%s^\circ$ below the horizontal 1A' % (sf(vys[3]), U, sf(vys[3]), sf(v6), U, sf(vys[3]), sf(a6)), '1M+1A+1A')],
    **same(table([('$t$ / s', ['0', '0.20', '0.40', '0.60']),
                  (r'$v_x$ / m s$^{-1}$', ['4.0', '4.0', 'X', '4.0']),
                  (r'$v_y$ / m s$^{-1}$', ['0', sf(vys[1]), 'Y', '']) ], cw=1.4, hw=2.4))))

# VS4 易：斜踢足球，t 後的速度
u, th, t = 19.0, 42, 0.80
vx = u * math.cos(math.radians(th)); vy0 = u * math.sin(math.radians(th)); vy = vy0 - g * t
v = math.hypot(vx, vy); a = dg(vy=vy, vx=vx)
assert vy > 0
Q.append(sq(1,
    r'如圖所示，一個足球以 19.0 m s$^{-1}$ 的速率從地面踢出，方向在水平之上 $42^\circ$。取向上為正。' + GZ,
    r'As shown in the figure, a football is kicked from the ground at 19.0 m s$^{-1}$ at $42^\circ$ above the horizontal. Take upwards as positive. ' + GE,
    [P(2, 2, r'求足球初速度的水平分量和垂直分量。', r'Find the horizontal and vertical components of the initial velocity of the football.',
       r'$u_x=19.0\cos42^\circ=%s$ %s 1A；$u_y=19.0\sin42^\circ=%s$ %s 1A' % (sf(vx), U, sf(vy0), U),
       r'$u_x=19.0\cos42^\circ=%s$ %s 1A; $u_y=19.0\sin42^\circ=%s$ %s 1A' % (sf(vx), U, sf(vy0), U), '1A+1A'),
     P(2, 2, r'求踢出後 0.80 s 足球速度的垂直分量，並說明足球正在上升還是下降。', r'Find the vertical component of the velocity of the football 0.80 s after it is kicked, and state whether it is rising or falling.',
       r'$v_y=%s-9.81(0.80)=+%s$ %s 1A；正值，足球正在上升 1A' % (sf(vy0), sf(vy), U), r'$v_y=%s-9.81(0.80)=+%s$ %s 1A; positive, so it is rising 1A' % (sf(vy0), sf(vy), U), '1A+1A'),
     P(2, 3, r'求該刻足球的速率及其速度與水平所成的角。', r'Find the speed of the football at that instant and the angle its velocity makes with the horizontal.',
       r'$v=\sqrt{%s^2+%s^2}=%s$ %s 1A；$\theta=\tan^{-1}\dfrac{%s}{%s}=%s^\circ$ 在水平之上 1A' % (sf(vx), sf(vy), sf(v), U, sf(vy), sf(vx), sf(a)),
       r'$v=\sqrt{%s^2+%s^2}=%s$ %s 1A; $\theta=\tan^{-1}\dfrac{%s}{%s}=%s^\circ$ above the horizontal 1A' % (sf(vx), sf(vy), sf(v), U, sf(vy), sf(vx), sf(a)), '1A+1A')],
    **same(scene('zh', H=0, R=6.0, theta=42, ulab=r'19.0 m s$^{-1}$', tlab=r'$42^\circ$', ulen=1.3))))

# VS5 易：最高點速度及落回同一水平的速率
u, th = 24.0, 38
vx = u * math.cos(math.radians(th))
Q.append(sq(1,
    r'一枝標槍以 24.0 m s$^{-1}$ 的速率擲出，方向在水平之上 $38^\circ$，最後落在與擲出點同一高度的地面上。視標槍為一質點，並忽略空氣阻力。',
    r'A javelin is thrown at 24.0 m s$^{-1}$ at $38^\circ$ above the horizontal and lands on the ground at the same level as the point of release. Treat the javelin as a particle and neglect air resistance.',
    [P(1, 2, r'求標槍在最高點時的速度。', r'Find the velocity of the javelin at its highest point.',
       r'$v=24.0\cos38^\circ=%s$ %s，方向水平 1A' % (sf(vx), U), r'$v=24.0\cos38^\circ=%s$ %s, horizontal 1A' % (sf(vx), U), '1A'),
     P(2, 3, r'一名學生說：「標槍在最高點時的速度為零。」這說法正確嗎？解釋你的答案。', r'A student says, "The velocity of the javelin is zero at its highest point." Is this correct? Explain your answer.',
       r'不正確 1；在最高點只是垂直分量為零，水平分量 $24.0\cos38^\circ$ 保持不變，所以速度不為零 1',
       r'Incorrect 1; at the highest point only the vertical component is zero; the horizontal component $24.0\cos38^\circ$ is unchanged, so the velocity is not zero 1', '1+1'),
     P(2, 3, r'用能量守恆說明標槍落地前一刻的速率，並寫出其方向。', r'Use conservation of energy to deduce the speed of the javelin just before it lands, and state its direction.',
       r'落地點與擲出點高度相同，勢能不變，所以動能不變，速率 $=24.0$ %s 1；方向在水平之下 $38^\circ$ 1' % U,
       r'The landing point is at the same level, so PE is unchanged and hence KE is unchanged: speed $=24.0$ %s 1; direction $38^\circ$ below the horizontal 1' % U, '1+1')]))

# VS6 易：已知 P 點速度，再過 0.50 s
v, a, t = 14.0, 35, 0.50
vx = v * math.cos(math.radians(a)); vy = v * math.sin(math.radians(a)); vy2 = vy + g * t
v2 = math.hypot(vx, vy2); a2 = dg(vy=vy2, vx=vx)
Q.append(sq(1,
    r'一個在空中作拋體運動的球經過 P 點時，速度為 14.0 m s$^{-1}$，方向在水平之下 $35^\circ$（見圖）。' + GZ,
    r'A ball undergoing projectile motion passes point P with a velocity of 14.0 m s$^{-1}$ at $35^\circ$ below the horizontal (see the figure). ' + GE,
    [P(2, 2, r'求球在 P 點時速度的水平分量和垂直分量。', r'Find the horizontal and vertical components of the velocity of the ball at P.',
       r'$v_x=14.0\cos35^\circ=%s$ %s 1A；$v_y=14.0\sin35^\circ=%s$ %s（向下）1A' % (sf(vx), U, sf(vy), U),
       r'$v_x=14.0\cos35^\circ=%s$ %s 1A; $v_y=14.0\sin35^\circ=%s$ %s (downwards) 1A' % (sf(vx), U, sf(vy), U), '1A+1A'),
     P(3, 4, r'求球經過 P 點後 0.50 s 的速度（大小及方向）。假設球仍在空中。', r'Find the velocity (magnitude and direction) of the ball 0.50 s after passing P. Assume it is still in the air.',
       r'$v_y=%s+9.81(0.50)=%s$ %s 1M；$v=\sqrt{%s^2+%s^2}=%s$ %s 1A；$\theta=\tan^{-1}\dfrac{%s}{%s}=%s^\circ$ 在水平之下 1A' % (sf(vy), sf(vy2), U, sf(vx), sf(vy2), sf(v2), U, sf(vy2), sf(vx), sf(a2)),
       r'$v_y=%s+9.81(0.50)=%s$ %s 1M; $v=\sqrt{%s^2+%s^2}=%s$ %s 1A; $\theta=\tan^{-1}\dfrac{%s}{%s}=%s^\circ$ below the horizontal 1A' % (sf(vy), sf(vy2), U, sf(vx), sf(vy2), sf(v2), U, sf(vy2), sf(vx), sf(a2)), '1M+1A+1A')],
    **same(onevec('zh', r'14.0 m s$^{-1}$', r'$35^\circ$', -35))))

# VS7 中：跳水（入水速度，兩種方法）
u, h = 3.2, 10.0
t = math.sqrt(2 * h / g); vy = g * t; v = math.hypot(u, vy); a = dg(vy=vy, vx=u)
Q.append(sq(2,
    r'一名跳水員以 3.2 m s$^{-1}$ 的速率從 10.0 m 高的跳台邊緣水平跳出（見圖，不按比例）。視跳水員為一質點。' + GZ,
    r'A diver jumps horizontally off the edge of a 10.0 m high platform at 3.2 m s$^{-1}$ (see the figure, not to scale). Treat the diver as a particle. ' + GE,
    [P(2, 3, r'求跳水員由離開跳台至到達水面所需的時間。', r'Find the time taken for the diver to reach the water surface after leaving the platform.',
       r'$10.0=\frac{1}{2}(9.81)t^2$ 1M；$t=%s$ s 1A' % sf(t), r'$10.0=\frac{1}{2}(9.81)t^2$ 1M; $t=%s$ s 1A' % sf(t), '1M+1A'),
     P(3, 4, r'求跳水員到達水面前一刻的速度（大小及方向）。', r'Find the velocity (magnitude and direction) of the diver just before reaching the water.',
       r'$v_y=9.81(%s)=%s$ %s 1M；$v=\sqrt{3.2^2+%s^2}=%s$ %s 1A；$\theta=\tan^{-1}\dfrac{%s}{3.2}=%s^\circ$ 在水平之下 1A' % (sf(t), sf(vy), U, sf(vy), sf(v), U, sf(vy), sf(a)),
       r'$v_y=9.81(%s)=%s$ %s 1M; $v=\sqrt{3.2^2+%s^2}=%s$ %s 1A; $\theta=\tan^{-1}\dfrac{%s}{3.2}=%s^\circ$ below the horizontal 1A' % (sf(t), sf(vy), U, sf(vy), sf(v), U, sf(vy), sf(a)), '1M+1A+1A'),
     P(2, 3, r'用機械能守恆驗證你在 (b) 求得的速率。', r'Use conservation of mechanical energy to verify the speed you found in (b).',
       r'$\frac{1}{2}mv^2=\frac{1}{2}m(3.2)^2+m(9.81)(10.0)$ 1M；$v=%s$ %s，與 (b) 相同 1A' % (sf(math.sqrt(u * u + 2 * g * h)), U),
       r'$\frac{1}{2}mv^2=\frac{1}{2}m(3.2)^2+m(9.81)(10.0)$ 1M; $v=%s$ %s, same as in (b) 1A' % (sf(math.sqrt(u * u + 2 * g * h)), U), '1M+1A')],
    **figs(lambda L: scene(L, H=2.8, R=2.6, plat={'zh': '跳台', 'en': 'platform'}[L], ulab=r'3.2 m s$^{-1}$', hlab='10.0 m', water=True))))

# VS8 中：大廈頂斜拋
u, th, h = 10.0, 30, 15.0
ux = u * math.cos(math.radians(th)); uy = u * math.sin(math.radians(th))
vy = math.sqrt(uy * uy + 2 * g * h); v = math.hypot(ux, vy); a = dg(vy=vy, vx=ux)
Q.append(sq(2,
    r'如圖所示，一名學生在 15.0 m 高的大廈天台邊緣把一個球以 10.0 m s$^{-1}$ 的速率拋出，方向在水平之上 $30^\circ$，球落在地面上（圖不按比例）。取向上為正。' + GZ,
    r'As shown in the figure, a student throws a ball at 10.0 m s$^{-1}$ at $30^\circ$ above the horizontal from the edge of the roof of a 15.0 m tall building. The ball lands on the ground (not to scale). Take upwards as positive. ' + GE,
    [P(2, 2, r'求球初速度的水平分量和垂直分量。', r'Find the horizontal and vertical components of the initial velocity of the ball.',
       r'$u_x=10.0\cos30^\circ=%s$ %s 1A；$u_y=10.0\sin30^\circ=%s$ %s 1A' % (sf(ux), U, sf(uy), U),
       r'$u_x=10.0\cos30^\circ=%s$ %s 1A; $u_y=10.0\sin30^\circ=%s$ %s 1A' % (sf(ux), U, sf(uy), U), '1A+1A'),
     P(2, 3, r'求球落地前一刻速度的垂直分量。', r'Find the vertical component of the velocity of the ball just before it lands.',
       r'$v_y^2=%s^2+2(-9.81)(-15.0)$ 1M；$v_y=-%s$ %s（向下）1A' % (sf(uy), sf(vy), U),
       r'$v_y^2=%s^2+2(-9.81)(-15.0)$ 1M; $v_y=-%s$ %s (downwards) 1A' % (sf(uy), sf(vy), U), '1M+1A'),
     P(3, 4, r'求球落地前一刻的速度（大小及方向）。', r'Find the velocity (magnitude and direction) of the ball just before it lands.',
       r'$v=\sqrt{%s^2+%s^2}$ 1M；$=%s$ %s 1A；$\theta=\tan^{-1}\dfrac{%s}{%s}=%s^\circ$ 在水平之下 1A' % (sf(ux), sf(vy), sf(v), U, sf(vy), sf(ux), sf(a)),
       r'$v=\sqrt{%s^2+%s^2}$ 1M; $=%s$ %s 1A; $\theta=\tan^{-1}\dfrac{%s}{%s}=%s^\circ$ below the horizontal 1A' % (sf(ux), sf(vy), sf(v), U, sf(vy), sf(ux), sf(a)), '1M+1A+1A')],
    **same(scene('zh', H=2.6, R=4.8, theta=30, ulab=r'10.0 m s$^{-1}$', tlab=r'$30^\circ$', hlab='15.0 m'))))

# VS9 中：錄像數據表
u, T_ = 2.50, 0.08
ts = [0, 0.08, 0.16, 0.24, 0.32]
xs = [u * t for t in ts]; ys = [0.5 * g * t * t for t in ts]
vy4 = g * 0.32; v4 = math.hypot(u, vy4); a4 = dg(vy=vy4, vx=u)
Q.append(sq(2,
    r'一名學生用攝錄機拍攝一個從檯邊被水平射出的小球，並由片段中讀出小球在不同時刻相對射出點的水平位移 $x$ 和下落距離 $y$，結果如下表所示。' + GZ,
    r'A student films a small ball projected horizontally from the edge of a bench, and reads from the video the horizontal displacement $x$ and the distance fallen $y$ of the ball relative to the point of projection at different times, as shown in the table. ' + GE,
    [P(2, 3, r'由表中數據說明小球的水平運動是勻速的，並求小球的射出速率。', r'Use the data to show that the horizontal motion of the ball is uniform, and find its speed of projection.',
       r'每 0.08 s 的水平位移都是 0.20 m（相同），所以水平運動勻速 1；$u=\dfrac{0.20}{0.08}=2.5$ %s 1A' % U,
       r'The horizontal displacement in every 0.08 s is the same, 0.20 m, so the horizontal motion is uniform 1; $u=\dfrac{0.20}{0.08}=2.5$ %s 1A' % U, '1+1A'),
     P(2, 3, r'用 $t=0.32$ s 的數據，驗證小球的垂直運動符合 $y=\frac{1}{2}gt^2$。', r'Using the data at $t=0.32$ s, verify that the vertical motion of the ball obeys $y=\frac{1}{2}gt^2$.',
       r'$\frac{1}{2}(9.81)(0.32)^2=%s$ m 1M；與表中的 %s m 相同 1' % (sf(ys[4]), sf(ys[4])),
       r'$\frac{1}{2}(9.81)(0.32)^2=%s$ m 1M; agrees with %s m in the table 1' % (sf(ys[4]), sf(ys[4])), '1M+1'),
     P(3, 4, r'求小球在 $t=0.32$ s 時的速度（大小及方向）。', r'Find the velocity (magnitude and direction) of the ball at $t=0.32$ s.',
       r'$v_y=9.81(0.32)=%s$ %s 1M；$v=\sqrt{2.5^2+%s^2}=%s$ %s 1A；$\theta=%s^\circ$ 在水平之下 1A' % (sf(vy4), U, sf(vy4), sf(v4), U, sf(a4)),
       r'$v_y=9.81(0.32)=%s$ %s 1M; $v=\sqrt{2.5^2+%s^2}=%s$ %s 1A; $\theta=%s^\circ$ below the horizontal 1A' % (sf(vy4), U, sf(vy4), sf(v4), U, sf(a4)), '1M+1A+1A')],
    **same(table([('$t$ / s', ['0', '0.08', '0.16', '0.24', '0.32']),
                  ('$x$ / m', [sf(x, 2) if x else '0' for x in xs]),
                  ('$y$ / m', [sf(y) if y else '0' for y in ys])], cw=1.3, hw=1.6))))

# VS10 中：兩個時刻的速度及最小速率
u, th = 16.0, 60
ux = u * math.cos(math.radians(th)); uy = u * math.sin(math.radians(th))
t1, t2 = 0.50, 2.00
vy1, vy2 = uy - g * t1, uy - g * t2
v1, v2 = math.hypot(ux, vy1), math.hypot(ux, vy2)
a1, a2 = dg(vy=vy1, vx=ux), dg(vy=vy2, vx=ux)
assert vy1 > 0 and vy2 < 0
tt = uy / g
Q.append(sq(2,
    r'一個球以 16.0 m s$^{-1}$ 的速率從地面射出，方向在水平之上 $60^\circ$。取向上為正。' + GZ,
    r'A ball is projected from the ground at 16.0 m s$^{-1}$ at $60^\circ$ above the horizontal. Take upwards as positive. ' + GE,
    [P(2, 3, r'求射出後 0.50 s 球的速度（大小及方向）。', r'Find the velocity (magnitude and direction) of the ball 0.50 s after projection.',
       r'$v_x=%s$ %s，$v_y=%s-9.81(0.50)=+%s$ %s；$v=%s$ %s 1A；在水平之上 $%s^\circ$ 1A' % (sf(ux), U, sf(uy), sf(vy1), U, sf(v1), U, sf(a1)),
       r'$v_x=%s$ %s, $v_y=%s-9.81(0.50)=+%s$ %s; $v=%s$ %s 1A; $%s^\circ$ above the horizontal 1A' % (sf(ux), U, sf(uy), sf(vy1), U, sf(v1), U, sf(a1)), '1A+1A'),
     P(2, 3, r'求射出後 2.00 s 球的速度（大小及方向）。假設球仍在空中。', r'Find the velocity (magnitude and direction) of the ball 2.00 s after projection. Assume it is still in the air.',
       r'$v_y=%s-9.81(2.00)=%s$ %s；$v=%s$ %s 1A；在水平之下 $%s^\circ$ 1A' % (sf(uy), sf(vy2), U, sf(v2), U, sf(a2)),
       r'$v_y=%s-9.81(2.00)=%s$ %s; $v=%s$ %s 1A; $%s^\circ$ below the horizontal 1A' % (sf(uy), sf(vy2), U, sf(v2), U, sf(a2)), '1A+1A'),
     P(2, 3, r'球在何時的速率最小？求該最小速率。', r'At what time is the speed of the ball the least? Find this least speed.',
       r'在最高點 $v_y=0$：$t=\dfrac{%s}{9.81}=%s$ s 1A；最小速率 $=v_x=%s$ %s 1A' % (sf(uy), sf(tt), sf(ux), U),
       r'At the highest point $v_y=0$: $t=\dfrac{%s}{9.81}=%s$ s 1A; least speed $=v_x=%s$ %s 1A' % (sf(uy), sf(tt), sf(ux), U), '1A+1A')]))

# VS11 中：網球發球過網
h0, u, dn, hn = 2.6, 25.0, 12.0, 0.91
t = dn / u; drop = 0.5 * g * t * t; hy = h0 - drop; vy = g * t; v = math.hypot(u, vy); a = dg(vy=vy, vx=u)
Q.append(sq(2,
    r'一名網球員在離地 2.6 m 的高度把網球以 25.0 m s$^{-1}$ 的速率水平擊出。球網在擊球點前方 12.0 m 處，高 0.91 m（見圖，不按比例）。' + GZ,
    r'A tennis player hits a ball horizontally at 25.0 m s$^{-1}$ from a height of 2.6 m above the ground. The net is 12.0 m in front of the point where the ball is hit and is 0.91 m high (see the figure, not to scale). ' + GE,
    [P(1, 2, r'求網球到達球網所在位置所需的時間。', r'Find the time taken for the ball to reach the position of the net.',
       r'$t=\dfrac{12.0}{25.0}=%s$ s 1A' % sf(t), r'$t=\dfrac{12.0}{25.0}=%s$ s 1A' % sf(t), '1A'),
     P(2, 3, r'判斷網球能否越過球網。', r'Determine whether the ball clears the net.',
       r'下落 $=\frac{1}{2}(9.81)(%s)^2=%s$ m 1M；離地高度 $=2.6-%s=%s$ m $>0.91$ m，能越過球網 1A' % (sf(t), sf(drop), sf(drop), sf(hy)),
       r'Drop $=\frac{1}{2}(9.81)(%s)^2=%s$ m 1M; height $=2.6-%s=%s$ m $>0.91$ m, so it clears the net 1A' % (sf(t), sf(drop), sf(drop), sf(hy)), '1M+1A'),
     P(3, 4, r'求網球經過球網上方時的速度（大小及方向）。', r'Find the velocity (magnitude and direction) of the ball as it passes over the net.',
       r'$v_y=9.81(%s)=%s$ %s 1M；$v=\sqrt{25.0^2+%s^2}=%s$ %s 1A；在水平之下 $%s^\circ$ 1A' % (sf(t), sf(vy), U, sf(vy), sf(v), U, sf(a)),
       r'$v_y=9.81(%s)=%s$ %s 1M; $v=\sqrt{25.0^2+%s^2}=%s$ %s 1A; $%s^\circ$ below the horizontal 1A' % (sf(t), sf(vy), U, sf(vy), sf(v), U, sf(a)), '1M+1A+1A')],
    **figs(lambda L: scene(L, H=2.2, R=6.6, plat=None, ulab=r'25.0 m s$^{-1}$', hlab='2.6 m', ball=True,
                           obst=(4.35, 0.77, {'zh': '球網', 'en': 'net'}[L], '0.91 m'),
                           stand=False, extra=dimh(0, 4.35, -0.55, '12.0 m')))))

# VS12 中：噴泉水柱，某高度的兩個速度
u, th, hh = 10.0, 65, 2.5
ux = u * math.cos(math.radians(th)); uy = u * math.sin(math.radians(th))
H_ = uy * uy / (2 * g)
vyh = math.sqrt(uy * uy - 2 * g * hh); vh = math.hypot(ux, vyh); ah = dg(vy=vyh, vx=ux)
Q.append(sq(2,
    r'噴水池的一個噴嘴把水以 10.0 m s$^{-1}$ 的速率從水面射出，方向在水平之上 $65^\circ$。視水為一連串獨立的水點。' + GZ,
    r'A nozzle in a fountain shoots water from the water surface at 10.0 m s$^{-1}$ at $65^\circ$ above the horizontal. Treat the water as a stream of separate drops. ' + GE,
    [P(2, 3, r'求水點可到達水面之上的最大高度。', r'Find the maximum height above the water surface reached by the drops.',
       r'$0=(10.0\sin65^\circ)^2-2(9.81)H$ 1M；$H=%s$ m 1A' % sf(H_), r'$0=(10.0\sin65^\circ)^2-2(9.81)H$ 1M; $H=%s$ m 1A' % sf(H_), '1M+1A'),
     P(3, 4, r'水點在上升途中及下降途中都會經過水面之上 2.5 m 的位置。求水點上升時經過該位置的速度（大小及方向）。', r'A drop passes a position 2.5 m above the water surface both on the way up and on the way down. Find the velocity (magnitude and direction) of a drop passing this position on the way up.',
       r'$v_y^2=(%s)^2-2(9.81)(2.5)$ 1M；$v_y=%s$ %s（向上）；$v=\sqrt{%s^2+%s^2}=%s$ %s 1A；在水平之上 $%s^\circ$ 1A' % (sf(uy), sf(vyh), U, sf(ux), sf(vyh), sf(vh), U, sf(ah)),
       r'$v_y^2=(%s)^2-2(9.81)(2.5)$ 1M; $v_y=%s$ %s (upwards); $v=\sqrt{%s^2+%s^2}=%s$ %s 1A; $%s^\circ$ above the horizontal 1A' % (sf(uy), sf(vyh), U, sf(ux), sf(vyh), sf(vh), U, sf(ah)), '1M+1A+1A'),
     P(2, 3, r'寫出水點下降時經過該位置的速度，並解釋為何其速率與上升時相同。', r'State the velocity of a drop passing this position on the way down, and explain why its speed is the same as on the way up.',
       r'%s %s，在水平之下 $%s^\circ$ 1；同一高度的勢能相同，機械能守恆，所以動能相同，速率相同 1' % (sf(vh), U, sf(ah)),
       r'%s %s at $%s^\circ$ below the horizontal 1; at the same height the PE is the same, and mechanical energy is conserved, so the KE and hence the speed are the same 1' % (sf(vh), U, sf(ah)), '1+1')]))

# VS13 中：已知 0.60 s 時速度與水平成 45°
t1, t2 = 0.60, 1.20
u = g * t1
vy2 = g * t2; v2 = math.hypot(u, vy2); a2 = dg(vy=vy2, vx=u)
Q.append(sq(2,
    r'一個球從高處被水平拋出。拋出後 0.60 s，球的速度方向在水平之下 $45^\circ$。' + GZ,
    r'A ball is thrown horizontally from a height. 0.60 s after it is thrown, its velocity is directed at $45^\circ$ below the horizontal. ' + GE,
    [P(2, 3, r'求球被拋出時的速率。', r'Find the speed at which the ball is thrown.',
       r'$45^\circ$ 時 $v_x=v_y$ 1M；$u=v_y=9.81(0.60)=%s$ %s 1A' % (sf(u), U), r'At $45^\circ$, $v_x=v_y$ 1M; $u=v_y=9.81(0.60)=%s$ %s 1A' % (sf(u), U), '1M+1A'),
     P(3, 4, r'求拋出後 1.20 s 球的速度（大小及方向）。假設球仍在空中。', r'Find the velocity (magnitude and direction) of the ball 1.20 s after it is thrown. Assume it is still in the air.',
       r'$v_y=9.81(1.20)=%s$ %s 1M；$v=\sqrt{%s^2+%s^2}=%s$ %s 1A；在水平之下 $%s^\circ$ 1A' % (sf(vy2), U, sf(u), sf(vy2), sf(v2), U, sf(a2)),
       r'$v_y=9.81(1.20)=%s$ %s 1M; $v=\sqrt{%s^2+%s^2}=%s$ %s 1A; $%s^\circ$ below the horizontal 1A' % (sf(vy2), U, sf(u), sf(vy2), sf(v2), U, sf(a2)), '1M+1A+1A'),
     P(1, 2, r'一名學生說：「時間加倍，速度與水平所成的角也會加倍至 $90^\circ$。」指出這說法的錯誤。', r'A student says, "When the time is doubled, the angle between the velocity and the horizontal is also doubled to $90^\circ$." Point out the mistake.',
       r'$\tan\theta=gt/u$，時間加倍令 $\tan\theta$ 加倍（由 1 變 2），角度只增至 $%s^\circ$，而且速度永不會變成鉛垂（水平分量不變）1' % sf(a2),
       r'$\tan\theta=gt/u$; doubling $t$ doubles $\tan\theta$ (from 1 to 2), so the angle only becomes $%s^\circ$, and the velocity is never vertical (the horizontal component is constant) 1' % sf(a2), '1')]))

# VS14 中：v_y–t 圖
vx = 6.0
vy0, T_ = 8.0, 2.0
vyT = vy0 - g * T_
t3 = 1.5
vy3 = vy0 - g * t3
v3 = math.hypot(vx, vy3); a3 = dg(vy=vy3, vx=vx)


def vygraph(L):
    sx, sy = 2.4, 0.18
    b = PIC
    b += r'\draw[->] (0,0) -- (%.2f,0) node[right] {$t$ / s};' % (T_ * sx + 0.6)
    b += r'\draw[->] (0,%.2f) -- (0,%.2f) node[above] {$v_y$ / m s$^{-1}$};' % (vyT * sy - 0.3, vy0 * sy + 0.6)
    for tv in (0.5, 1.0, 1.5, 2.0):
        b += r'\draw (%.2f,0.08) -- (%.2f,-0.08);' % (tv * sx, tv * sx)
        b += r'\node[above,font=\footnotesize] at (%.2f,0.08) {%.1f};' % (tv * sx, tv)
    for vv in (8, 4, -4, -8, -12):
        b += r'\draw (0.08,%.2f) -- (-0.08,%.2f); \node[left,font=\footnotesize] at (-0.08,%.2f) {%d};' % (vv * sy, vv * sy, vv * sy, vv)
    b += r'\node[below left,font=\footnotesize] at (0,0) {0};'
    b += r'\draw[thick] (0,%.3f) -- (%.3f,%.3f);' % (vy0 * sy, T_ * sx, vyT * sy)
    return b + END


Q.append(sq(2,
    r'一個球從地面斜向上射出。下圖顯示球的速度的垂直分量 $v_y$（向上為正）隨時間 $t$ 的變化，由射出至 $t=2.0$ s。球的速度的水平分量為 6.0 m s$^{-1}$。忽略空氣阻力。',
    r'A ball is projected obliquely upwards from the ground. The graph shows how the vertical component $v_y$ (upwards positive) of its velocity varies with time $t$ from projection to $t=2.0$ s. The horizontal component of its velocity is 6.0 m s$^{-1}$. Neglect air resistance.',
    [P(1, 2, r'圖線的斜率代表甚麼物理量？寫出其數值。', r'What physical quantity does the slope of the graph represent? Write down its value.',
       r'球的加速度（重力加速度），$-9.81$ m s$^{-2}$（即 9.81 m s$^{-2}$ 向下）1A', r'The acceleration of the ball (acceleration due to gravity), $-9.81$ m s$^{-2}$ (i.e. 9.81 m s$^{-2}$ downwards) 1A', '1A'),
     P(2, 3, r'求球的射出速率及射出方向。', r'Find the speed and direction of projection of the ball.',
       r'$u=\sqrt{6.0^2+8.0^2}=10.0$ %s 1A；$\tan^{-1}\dfrac{8.0}{6.0}=53.1^\circ$ 在水平之上 1A' % U,
       r'$u=\sqrt{6.0^2+8.0^2}=10.0$ %s 1A; $\tan^{-1}\dfrac{8.0}{6.0}=53.1^\circ$ above the horizontal 1A' % U, '1A+1A'),
     P(3, 4, r'求球在 $t=1.5$ s 時的速度（大小及方向）。', r'Find the velocity (magnitude and direction) of the ball at $t=1.5$ s.',
       r'$v_y=8.0-9.81(1.5)=%s$ %s 1M；$v=\sqrt{6.0^2+%s^2}=%s$ %s 1A；在水平之下 $%s^\circ$ 1A' % (sf(vy3), U, sf(-vy3), sf(v3), U, sf(a3)),
       r'$v_y=8.0-9.81(1.5)=%s$ %s 1M; $v=\sqrt{6.0^2+%s^2}=%s$ %s 1A; $%s^\circ$ below the horizontal 1A' % (sf(vy3), U, sf(-vy3), sf(v3), U, sf(a3)), '1M+1A+1A')],
    **same(vygraph('zh'))))

# VS15 中：從牆頂向下斜擲雪球
u, th, h = 12.0, 25, 8.0
ux = u * math.cos(math.radians(th)); uy = u * math.sin(math.radians(th))
vy = math.sqrt(uy * uy + 2 * g * h); v = math.hypot(ux, vy); a = dg(vy=vy, vx=ux)
tt = (vy - uy) / g
Q.append(sq(2,
    r'一名學生站在 8.0 m 高的牆頂，把一個雪球以 12.0 m s$^{-1}$ 的速率擲出，方向在水平之下 $25^\circ$。取向下為正。' + GZ,
    r'A student standing on top of an 8.0 m high wall throws a snowball at 12.0 m s$^{-1}$ at $25^\circ$ below the horizontal. Take downwards as positive. ' + GE,
    [P(2, 2, r'求雪球初速度的水平分量和垂直分量。', r'Find the horizontal and vertical components of the initial velocity of the snowball.',
       r'$u_x=12.0\cos25^\circ=%s$ %s 1A；$u_y=12.0\sin25^\circ=%s$ %s（向下）1A' % (sf(ux), U, sf(uy), U),
       r'$u_x=12.0\cos25^\circ=%s$ %s 1A; $u_y=12.0\sin25^\circ=%s$ %s (downwards) 1A' % (sf(ux), U, sf(uy), U), '1A+1A'),
     P(3, 4, r'求雪球落地前一刻的速度（大小及方向）。', r'Find the velocity (magnitude and direction) of the snowball just before it lands.',
       r'$v_y^2=%s^2+2(9.81)(8.0)$，$v_y=%s$ %s 1M；$v=%s$ %s 1A；在水平之下 $%s^\circ$ 1A' % (sf(uy), sf(vy), U, sf(v), U, sf(a)),
       r'$v_y^2=%s^2+2(9.81)(8.0)$, $v_y=%s$ %s 1M; $v=%s$ %s 1A; $%s^\circ$ below the horizontal 1A' % (sf(uy), sf(vy), U, sf(v), U, sf(a)), '1M+1A+1A'),
     P(2, 3, r'求雪球在空中的時間。', r'Find the time the snowball spends in the air.',
       r'$%s=%s+9.81t$ 1M；$t=%s$ s 1A' % (sf(vy), sf(uy), sf(tt)), r'$%s=%s+9.81t$ 1M; $t=%s$ s 1A' % (sf(vy), sf(uy), sf(tt)), '1M+1A')],
    **figs(lambda L: scene(L, H=2.6, R=3.4, theta=-25, plat={'zh': '牆', 'en': 'wall'}[L], ulab=r'12.0 m s$^{-1}$', tlab=r'$25^\circ$', hlab='8.0 m', ulen=1.2))))

# VS16 中：罰球過橫樑
u, th, D, hb = 22.0, 22, 25.0, 2.44
ux = u * math.cos(math.radians(th)); uy = u * math.sin(math.radians(th))
t = D / ux; vy = uy - g * t; y = uy * t - 0.5 * g * t * t
v = math.hypot(ux, vy); a = dg(vy=vy, vx=ux)
assert hb < y < 3.0 and vy < 0
Q.append(sq(2,
    r'一名足球員把足球從地面以 22.0 m s$^{-1}$ 的速率踢出，方向在水平之上 $22^\circ$。龍門在 25.0 m 外，橫樑離地 2.44 m（見圖，不按比例）。取向上為正。' + GZ,
    r'A footballer kicks a ball from the ground at 22.0 m s$^{-1}$ at $22^\circ$ above the horizontal. The goal is 25.0 m away and the crossbar is 2.44 m above the ground (see the figure, not to scale). Take upwards as positive. ' + GE,
    [P(2, 2, r'求足球到達龍門所在位置所需的時間。', r'Find the time taken for the ball to reach the position of the goal.',
       r'$u_x=22.0\cos22^\circ=%s$ %s 1M；$t=\dfrac{25.0}{%s}=%s$ s 1A' % (sf(ux), U, sf(ux), sf(t)),
       r'$u_x=22.0\cos22^\circ=%s$ %s 1M; $t=\dfrac{25.0}{%s}=%s$ s 1A' % (sf(ux), U, sf(ux), sf(t)), '1M+1A'),
     P(2, 3, r'足球到達龍門時離地多高？足球會否越過橫樑？', r'How high above the ground is the ball when it reaches the goal? Does it pass over the crossbar?',
       r'$y=%s(%s)-\frac{1}{2}(9.81)(%s)^2$ 1M；$=%s$ m $>2.44$ m，會越過橫樑 1A' % (sf(uy), sf(t), sf(t), sf(y)),
       r'$y=%s(%s)-\frac{1}{2}(9.81)(%s)^2$ 1M; $=%s$ m $>2.44$ m, it passes over the crossbar 1A' % (sf(uy), sf(t), sf(t), sf(y)), '1M+1A'),
     P(3, 4, r'求足球到達龍門時的速度（大小及方向），並說明足球正在上升還是下降。', r'Find the velocity (magnitude and direction) of the ball when it reaches the goal, and state whether it is rising or falling.',
       r'$v_y=%s-9.81(%s)=%s$ %s 1M；$v=%s$ %s，在水平之%s $%s^\circ$ 1A；$v_y$ %s，足球正在%s 1A' % (sf(uy), sf(t), sf(vy), U, sf(v), U, '上' if vy > 0 else '下', sf(a), '為正' if vy > 0 else '為負', '上升' if vy > 0 else '下降'),
       r'$v_y=%s-9.81(%s)=%s$ %s 1M; $v=%s$ %s at $%s^\circ$ %s the horizontal 1A; $v_y$ is %s, so the ball is %s 1A' % (sf(uy), sf(t), sf(vy), U, sf(v), U, sf(a), 'above' if vy > 0 else 'below', 'positive' if vy > 0 else 'negative', 'rising' if vy > 0 else 'falling'), '1M+1A+1A')],
    **figs(lambda L: scene(L, H=0, R=6.4, theta=28, ulab=r'22.0 m s$^{-1}$', tlab=r'$22^\circ$', ulen=1.2,
                           obst=(4.67, 0.58, None, '2.44 m'),
                           extra=dimh(0, 4.67, -0.55, '25.0 m') + r'\node[right,inner sep=2pt,font=\footnotesize] at (4.70,0.18) {%s};' % {'zh': '龍門', 'en': 'goal'}[L]))))

# VS17 難：速度方向與位移方向
u = 6.0
t = u / g
x, y = u * t, 0.5 * g * t * t
ad = math.degrees(math.atan(y / x))
Q.append(sq(3,
    r'一個球以 6.0 m s$^{-1}$ 的速率從高處被水平拋出。在時間 $t$ 時，球的速度方向在水平之下 $45^\circ$。' + GZ,
    r'A ball is thrown horizontally at 6.0 m s$^{-1}$ from a height. At time $t$ its velocity is directed at $45^\circ$ below the horizontal. ' + GE,
    [P(2, 2, r'求 $t$。', r'Find $t$.',
       r'$v_y=v_x$：$9.81t=6.0$ 1M；$t=%s$ s 1A' % sf(t), r'$v_y=v_x$: $9.81t=6.0$ 1M; $t=%s$ s 1A' % sf(t), '1M+1A'),
     P(2, 3, r'求球在時間 $t$ 時相對拋出點的水平位移及下落距離。', r'Find the horizontal displacement and the distance fallen of the ball relative to the point of projection at time $t$.',
       r'$x=6.0(%s)=%s$ m 1A；$y=\frac{1}{2}(9.81)(%s)^2=%s$ m 1A' % (sf(t), sf(x), sf(t), sf(y)),
       r'$x=6.0(%s)=%s$ m 1A; $y=\frac{1}{2}(9.81)(%s)^2=%s$ m 1A' % (sf(t), sf(x), sf(t), sf(y)), '1A+1A'),
     P(3, 4, r'一名學生說：「在時間 $t$ 時，球相對拋出點的位移方向也是在水平之下 $45^\circ$。」以計算說明這說法是否正確，並解釋兩個方向為何不同。', r'A student says, "At time $t$, the displacement of the ball from the point of projection is also directed at $45^\circ$ below the horizontal." Use calculation to show whether this is correct, and explain why the two directions differ.',
       r'位移方向 $=\tan^{-1}\dfrac{%s}{%s}=%s^\circ$，不是 $45^\circ$，說法錯誤 1M+1A；位移由整段時間的平均垂直速度 $\frac{1}{2}gt$ 決定，而速度由該刻的 $v_y=gt$ 決定，所以 $\tan$（位移角）$=\frac{1}{2}\tan$（速度角）1' % (sf(y), sf(x), sf(ad)),
       r'Displacement direction $=\tan^{-1}\dfrac{%s}{%s}=%s^\circ$, not $45^\circ$, so the claim is wrong 1M+1A; the displacement depends on the average vertical velocity $\frac{1}{2}gt$ over the whole time, while the velocity depends on the instantaneous $v_y=gt$, so $\tan$(displacement angle) $=\frac{1}{2}\tan$(velocity angle) 1' % (sf(y), sf(x), sf(ad)), '1M+1A+1')]))

# VS18 難：由 P 點的速度推算最高點
v, a = 10.0, 37
vx = v * math.cos(math.radians(a)); vy = v * math.sin(math.radians(a))
tp = vy / g; dh = vy * vy / (2 * g)
Q.append(sq(3,
    r'一個球從地面斜向上射出。下圖顯示球在上升途中經過 P 點時的速度：10.0 m s$^{-1}$，方向在水平之上 $37^\circ$（圖不按比例）。' + GZ,
    r'A ball is projected obliquely upwards from the ground. The figure shows its velocity as it passes point P on the way up: 10.0 m s$^{-1}$ at $37^\circ$ above the horizontal (not to scale). ' + GE,
    [P(2, 2, r'求球在 P 點時速度的水平分量和垂直分量。', r'Find the horizontal and vertical components of the velocity of the ball at P.',
       r'$v_x=10.0\cos37^\circ=%s$ %s 1A；$v_y=10.0\sin37^\circ=%s$ %s 1A' % (sf(vx), U, sf(vy), U),
       r'$v_x=10.0\cos37^\circ=%s$ %s 1A; $v_y=10.0\sin37^\circ=%s$ %s 1A' % (sf(vx), U, sf(vy), U), '1A+1A'),
     P(1, 1, r'寫出球在最高點時的速率。', r'Write down the speed of the ball at its highest point.',
       r'$%s$ %s 1A' % (sf(vx), U), r'$%s$ %s 1A' % (sf(vx), U), '1A'),
     P(2, 2, r'求球由 P 點升至最高點所需的時間。', r'Find the time taken for the ball to rise from P to the highest point.',
       r'$0=%s-9.81t$ 1M；$t=%s$ s 1A' % (sf(vy), sf(tp)), r'$0=%s-9.81t$ 1M; $t=%s$ s 1A' % (sf(vy), sf(tp)), '1M+1A'),
     P(2, 3, r'求最高點在 P 點之上多高。', r'Find how high the highest point is above P.',
       r'$0=%s^2-2(9.81)\Delta h$ 1M；$\Delta h=%s$ m 1A' % (sf(vy), sf(dh)), r'$0=%s^2-2(9.81)\Delta h$ 1M; $\Delta h=%s$ m 1A' % (sf(vy), sf(dh)), '1M+1A')],
    **same(scene('zh', H=0, R=6.4, theta=58, ball=False, pts=[(1.69, 'P', r'10.0 m s$^{-1}$', r'$37^\circ$')]))))

# VS19 難：實驗（光閘量度射出速率）及預測
u, h = 1.80, 0.90
vy = math.sqrt(2 * g * h); v = math.hypot(u, vy)
vy2 = math.sqrt(2 * g * 2 * h); v2 = math.hypot(u, vy2)
Q.append(sq(3,
    r'一名學生想研究一顆從檯邊水平滾出的鋼珠的落地速率。鋼珠從一條斜軌滾下，經過檯面上一段水平軌道後從檯邊水平滾出。檯面離地 0.90 m。' + GZ,
    r'A student wants to study the landing speed of a steel ball that rolls horizontally off the edge of a bench. The ball rolls down an inclined track, then along a short horizontal track on the bench top, and leaves the edge horizontally. The bench top is 0.90 m above the floor. ' + GE,
    [P(2, 4, r'描述如何用一個光閘及計時器量度鋼珠離開檯邊時的速率。', r'Describe how to measure the speed of the ball as it leaves the edge using a light gate and a timer.',
       r'把光閘放在檯邊附近的水平軌道上，量度鋼珠的直徑 $d$（用游標卡尺）1；從計時器讀出鋼珠遮光的時間 $\Delta t$，速率 $=d/\Delta t$ 1',
       r'Place the light gate on the horizontal track near the edge and measure the diameter $d$ of the ball (with vernier calipers) 1; read the time $\Delta t$ for which the ball blocks the light, speed $=d/\Delta t$ 1', '1+1'),
     P(2, 3, r'若鋼珠離開檯邊時的速率為 1.80 m s$^{-1}$，求其落地前一刻的速率。', r'If the ball leaves the edge at 1.80 m s$^{-1}$, find its speed just before it lands.',
       r'$v_y=\sqrt{2(9.81)(0.90)}=%s$ %s 1M；$v=\sqrt{1.80^2+%s^2}=%s$ %s 1A' % (sf(vy), U, sf(vy), sf(v), U),
       r'$v_y=\sqrt{2(9.81)(0.90)}=%s$ %s 1M; $v=\sqrt{1.80^2+%s^2}=%s$ %s 1A' % (sf(vy), U, sf(vy), sf(v), U), '1M+1A'),
     P(2, 3, r'該學生預測：「若把檯面升高至 1.80 m，而鋼珠離開檯邊時的速率不變，落地速率會加倍。」以計算評論這預測。', r'The student predicts, "If the bench top is raised to 1.80 m with the same speed of leaving, the landing speed will be doubled." Comment on this prediction with a calculation.',
       r'$v^{\prime}=\sqrt{1.80^2+2(9.81)(1.80)}=%s$ %s 1M；只是原來的 %s 倍，不是兩倍，預測錯誤（$v_y\propto\sqrt h$，且水平分量不變）1A' % (sf(v2), U, sf(v2 / v)),
       r'$v^{\prime}=\sqrt{1.80^2+2(9.81)(1.80)}=%s$ %s 1M; this is only %s times the original, not double, so the prediction is wrong ($v_y\propto\sqrt h$ and the horizontal component is unchanged) 1A' % (sf(v2), U, sf(v2 / v)), '1M+1A')]))

# VS20 難：由 1.8 m 高擲出，最高點動能、落地速率及方向
m, u, th, h = 0.15, 20.0, 40, 1.8
ux = u * math.cos(math.radians(th)); uy = u * math.sin(math.radians(th))
KEt = 0.5 * m * ux * ux
v = math.sqrt(u * u + 2 * g * h)
vy = math.sqrt(uy * uy + 2 * g * h); a = dg(vy=vy, vx=ux)
Q.append(sq(3,
    r'一個質量為 0.15 kg 的壘球在離地 1.8 m 的高度被擲出，速率為 20.0 m s$^{-1}$，方向在水平之上 $40^\circ$，最後落在地上。' + GZ,
    r'A softball of mass 0.15 kg is thrown from a height of 1.8 m above the ground at 20.0 m s$^{-1}$ at $40^\circ$ above the horizontal, and finally lands on the ground. ' + GE,
    [P(2, 3, r'求壘球在最高點時的動能。', r'Find the kinetic energy of the softball at its highest point.',
       r'最高點速率 $=20.0\cos40^\circ=%s$ %s 1M；$KE=\frac{1}{2}(0.15)(%s)^2=%s$ J 1A' % (sf(ux), U, sf(ux), sf(KEt)),
       r'Speed at the top $=20.0\cos40^\circ=%s$ %s 1M; $KE=\frac{1}{2}(0.15)(%s)^2=%s$ J 1A' % (sf(ux), U, sf(ux), sf(KEt)), '1M+1A'),
     P(2, 3, r'用能量守恆求壘球落地前一刻的速率。', r'Use conservation of energy to find the speed of the softball just before it lands.',
       r'$\frac{1}{2}mv^2=\frac{1}{2}m(20.0)^2+m(9.81)(1.8)$ 1M；$v=%s$ %s 1A' % (sf(v), U),
       r'$\frac{1}{2}mv^2=\frac{1}{2}m(20.0)^2+m(9.81)(1.8)$ 1M; $v=%s$ %s 1A' % (sf(v), U), '1M+1A'),
     P(2, 3, r'求壘球落地前一刻的速度與水平所成的角。', r'Find the angle between the velocity of the softball and the horizontal just before it lands.',
       r'$\cos\theta=\dfrac{v_x}{v}=\dfrac{%s}{%s}$ 1M；$\theta=%s^\circ$ 在水平之下 1A' % (sf(ux), sf(v), sf(a)),
       r'$\cos\theta=\dfrac{v_x}{v}=\dfrac{%s}{%s}$ 1M; $\theta=%s^\circ$ below the horizontal 1A' % (sf(ux), sf(v), sf(a)), '1M+1A')]))

# =====================================================================
# 平拋運動（horiz）：SQ 10 題
# =====================================================================
T = 'horiz'

# HS1 易：彈珠滾離檯邊
u, h = 1.8, 0.85
t = math.sqrt(2 * h / g); R = u * t
Q.append(sq(1,
    r'如圖所示，一顆彈珠以 1.8 m s$^{-1}$ 的速率從 0.85 m 高的檯邊水平滾出（圖不按比例）。' + GZ,
    r'As shown in the figure, a marble rolls horizontally off the edge of a 0.85 m high bench at 1.8 m s$^{-1}$ (not to scale). ' + GE,
    [P(2, 3, r'求彈珠在空中的時間。', r'Find the time the marble spends in the air.',
       r'$0.85=\frac{1}{2}(9.81)t^2$ 1M；$t=%s$ s 1A' % sf(t), r'$0.85=\frac{1}{2}(9.81)t^2$ 1M; $t=%s$ s 1A' % sf(t), '1M+1A'),
     P(2, 2, r'求落地點與檯邊正下方之間的距離 $d$。', r'Find the distance $d$ between the landing point and the point directly below the edge.',
       r'$d=1.8(%s)$ 1M；$=%s$ m 1A' % (sf(t), sf(R)), r'$d=1.8(%s)$ 1M; $=%s$ m 1A' % (sf(t), sf(R)), '1M+1A'),
     P(1, 2, r'解釋為何計算 (a) 時不需要用到 1.8 m s$^{-1}$。', r'Explain why 1.8 m s$^{-1}$ is not needed in the calculation of (a).',
       r'時間由垂直運動決定（垂直初速為零、加速度 $g$），水平速率不影響垂直運動 1', r'The time is fixed by the vertical motion (zero initial vertical velocity, acceleration $g$); the horizontal speed does not affect the vertical motion 1', '1')],
    **figs(lambda L: scene(L, H=1.8, R=3.0, plat={'zh': '檯', 'en': 'bench'}[L], ulab=r'1.8 m s$^{-1}$', hlab='0.85 m', Rlab='$d$'))))

# HS2 易：飛機投下物資
h, u = 180.0, 55.0
t = math.sqrt(2 * h / g); R = u * t
Q.append(sq(1,
    r'一架飛機在離地 180 m 的高度以 55.0 m s$^{-1}$ 的恆定速度水平飛行，並在某一刻投下一個物資包。' + GZ,
    r'A plane flies horizontally at a constant velocity of 55.0 m s$^{-1}$ at a height of 180 m and drops a supply pack at a certain instant. ' + GE,
    [P(2, 3, r'求物資包落地所需的時間。', r'Find the time taken for the pack to reach the ground.',
       r'$180=\frac{1}{2}(9.81)t^2$ 1M；$t=%s$ s 1A' % sf(t), r'$180=\frac{1}{2}(9.81)t^2$ 1M; $t=%s$ s 1A' % sf(t), '1M+1A'),
     P(2, 2, r'求物資包在投下至落地期間的水平位移。', r'Find the horizontal displacement of the pack from release to landing.',
       r'$x=55.0(%s)$ 1M；$=%s$ m 1A' % (sf(t), sf(R)), r'$x=55.0(%s)$ 1M; $=%s$ m 1A' % (sf(t), sf(R)), '1M+1A'),
     P(2, 3, r'物資包落地時，飛機在甚麼位置？解釋你的答案。', r'Where is the plane when the pack lands? Explain your answer.',
       r'飛機在物資包的正上方 1；物資包的水平速度與飛機相同（55.0 %s，不變），兩者在相同時間內水平移動相同距離 1' % U,
       r'Directly above the pack 1; the pack has the same horizontal velocity as the plane (55.0 %s, constant), so both travel the same horizontal distance in the same time 1' % U, '1+1')]))

# HS3 易：同時拋出及放手
h, u = 1.25, 3.0
t = math.sqrt(2 * h / g)
Q.append(sq(1,
    r'一名學生站在 1.25 m 高的平台上，在同一時刻把硬幣 A 以 3.0 m s$^{-1}$ 的速率水平彈出，並由靜止放開硬幣 B。' + GZ,
    r'A student on a 1.25 m high platform flicks coin A horizontally at 3.0 m s$^{-1}$ and, at the same instant, releases coin B from rest. ' + GE,
    [P(2, 3, r'哪個硬幣先落地？解釋你的答案。', r'Which coin lands first? Explain your answer.',
       r'兩個同時落地 1；兩者的垂直初速都是零、垂直加速度都是 $g$，下落相同高度所需時間相同 1',
       r'They land at the same time 1; both have zero initial vertical velocity and vertical acceleration $g$, so they take the same time to fall the same height 1', '1+1'),
     P(2, 3, r'求硬幣落地所需的時間。', r'Find the time taken for the coins to land.',
       r'$1.25=\frac{1}{2}(9.81)t^2$ 1M；$t=%s$ s 1A' % sf(t), r'$1.25=\frac{1}{2}(9.81)t^2$ 1M; $t=%s$ s 1A' % sf(t), '1M+1A'),
     P(1, 2, r'求兩個硬幣落地點之間的距離。', r'Find the distance between the landing points of the two coins.',
       r'$3.0(%s)=%s$ m 1A' % (sf(t), sf(u * t)), r'$3.0(%s)=%s$ m 1A' % (sf(t), sf(u * t)), '1A')]))

# HS4 中：實驗數據表 u 與 d
hb = 0.90
us = [1.0, 1.5, 2.0, 2.5]
tb = math.sqrt(2 * hb / g)
ds = [u_ * tb for u_ in us]
dsr = [float(sf(d_)) for d_ in ds]
k_ = dsr[3] / 2.5
h_est = 0.5 * g * k_ * k_
u_new = 3.2
Q.append(sq(2,
    r'一名學生讓一顆鋼珠以不同的速率 $u$ 從同一檯邊水平滾出，並量度落地點與檯邊正下方之間的距離 $d$，結果如下表所示。' + GZ,
    r'A student lets a steel ball roll horizontally off the same bench edge at different speeds $u$ and measures the distance $d$ between the landing point and the point directly below the edge. The results are shown in the table. ' + GE,
    [P(2, 3, r'由數據說明 $d$ 與 $u$ 成正比，並解釋原因。', r'Use the data to show that $d$ is directly proportional to $u$, and explain why.',
       r'$d/u$ 都約為 %s s（常數）1；鋼珠在空中的時間只由檯高決定，對每次都相同，而 $d=ut$ 1' % sf(k_),
       r'$d/u$ is about %s s in every case (constant) 1; the time in the air depends only on the bench height, the same each time, and $d=ut$ 1' % sf(k_), '1+1'),
     P(2, 3, r'由數據求檯面的高度。', r'Use the data to find the height of the bench top.',
       r'$t=d/u=%s$ s 1M；$h=\frac{1}{2}(9.81)(%s)^2=%s$ m 1A' % (sf(k_), sf(k_), sf(h_est)),
       r'$t=d/u=%s$ s 1M; $h=\frac{1}{2}(9.81)(%s)^2=%s$ m 1A' % (sf(k_), sf(k_), sf(h_est)), '1M+1A'),
     P(1, 2, r'預測當 $u=3.2$ m s$^{-1}$ 時 $d$ 的值。', r'Predict the value of $d$ when $u=3.2$ m s$^{-1}$.',
       r'$d=3.2(%s)=%s$ m 1A' % (sf(k_), sf(u_new * k_)), r'$d=3.2(%s)=%s$ m 1A' % (sf(k_), sf(u_new * k_)), '1A')],
    **same(table([(r'$u$ / m s$^{-1}$', [sf(x_, 2) for x_ in us]), (r'$d$ / m', [sf(x_) for x_ in ds])], cw=1.4, hw=2.4))))

# HS5 難：水注入水缸
hp, x1, w, hr = 1.25, 2.0, 0.60, 0.45
# 越過近邊（高 0.45 m）：下落 0.80 m 時 x >= 2.0；落在遠邊之前：下落 1.25 m 時 x <= 2.6
t1 = math.sqrt(2 * (hp - hr) / g); umin = x1 / t1
t2 = math.sqrt(2 * hp / g); umax = (x1 + w) / t2
assert umin < umax
Q.append(sq(3,
    r'一條水平的水管管口離地 1.25 m。地上有一個闊 0.60 m、缸邊高 0.45 m 的水缸，水缸近邊與管口正下方相距 2.0 m（見圖，不按比例）。水從管口水平射出。視水為一連串獨立的水點，並略去缸壁的厚度。' + GZ,
    r'The nozzle of a horizontal hose is 1.25 m above the ground. A tank 0.60 m wide with sides 0.45 m high stands on the ground, its near side 2.0 m from the point directly below the nozzle (see the figure, not to scale). Water leaves the nozzle horizontally. Treat the water as separate drops and neglect the thickness of the tank walls. ' + GE,
    [P(3, 4, r'求水剛好越過水缸近邊頂部所需的最小射出速率。', r'Find the minimum exit speed for the water just to clear the top of the near side of the tank.',
       r'下落 $1.25-0.45=0.80$ m 1M；$t=\sqrt{\dfrac{2(0.80)}{9.81}}=%s$ s 1M；$u_{\min}=\dfrac{2.0}{%s}=%s$ %s 1A' % (sf(t1), sf(t1), sf(umin), U),
       r'Drop $1.25-0.45=0.80$ m 1M; $t=\sqrt{\dfrac{2(0.80)}{9.81}}=%s$ s 1M; $u_{\min}=\dfrac{2.0}{%s}=%s$ %s 1A' % (sf(t1), sf(t1), sf(umin), U), '1M+1M+1A'),
     P(2, 3, r'若水要落在水缸的底部之內（不撞到遠邊），求最大射出速率。', r'If the water is to land within the bottom of the tank (without hitting the far side), find the maximum exit speed.',
       r'下落 1.25 m：$t=\sqrt{\dfrac{2(1.25)}{9.81}}=%s$ s 1M；$u_{\max}=\dfrac{2.6}{%s}=%s$ %s 1A' % (sf(t2), sf(t2), sf(umax), U),
       r'Falling 1.25 m: $t=\sqrt{\dfrac{2(1.25)}{9.81}}=%s$ s 1M; $u_{\max}=\dfrac{2.6}{%s}=%s$ %s 1A' % (sf(t2), sf(t2), sf(umax), U), '1M+1A'),
     P(1, 2, r'若射出速率為 4.5 m s$^{-1}$，水會否落入水缸？', r'If the exit speed is 4.5 m s$^{-1}$, will the water land in the tank?',
       r'不會：$4.5<%s$ %s（最小速率），水在越過近邊之前已下落超過 0.80 m，會撞到近邊缸壁的外側 1' % (sf(umin), U),
       r'No: $4.5<%s$ %s (the minimum speed), so the water falls more than 0.80 m before reaching the near side and hits the outside of the near wall 1' % (sf(umin), U), '1')],
    **figs(lambda L: scene(L, H=2.5, R=4.4, plat=None, stand=False, ulab='$u$', hlab='1.25 m', ball=True,
                           tank=(3.4, 4.6, 0.9, {'zh': '水缸', 'en': 'tank'}[L]),
                           extra=dimh(0, 3.4, -0.55, '2.0 m') + dimh(3.4, 4.6, -0.55, '0.60 m') + dimv(4.85, 0, 0.9, '0.45 m', 'right')))))

# HS6 中：飛鏢
u, D = 15.0, 2.37
t = D / u; y = 0.5 * g * t * t
u2 = u * math.sqrt(2)
Q.append(sq(2,
    r'一名學生把飛鏢以 15.0 m s$^{-1}$ 的速率水平擲出，擲出時飛鏢正對着 2.37 m 外鏢靶的靶心。' + GZ,
    r'A student throws a dart horizontally at 15.0 m s$^{-1}$, aimed directly at the centre of a dartboard 2.37 m away. ' + GE,
    [P(1, 2, r'求飛鏢到達鏢靶所需的時間。', r'Find the time taken for the dart to reach the board.',
       r'$t=\dfrac{2.37}{15.0}=%s$ s 1A' % sf(t), r'$t=\dfrac{2.37}{15.0}=%s$ s 1A' % sf(t), '1A'),
     P(2, 3, r'求飛鏢擊中鏢靶的位置在靶心之下多遠。', r'Find how far below the centre the dart hits the board.',
       r'$y=\frac{1}{2}(9.81)(%s)^2$ 1M；$=%s$ m 1A' % (sf(t), sf(y)), r'$y=\frac{1}{2}(9.81)(%s)^2$ 1M; $=%s$ m 1A' % (sf(t), sf(y)), '1M+1A'),
     P(2, 3, r'若要令這個下落距離減半，飛鏢的水平擲出速率應為多少？', r'At what horizontal speed should the dart be thrown to halve this drop?',
       r'$y\propto t^2\propto\dfrac{1}{u^2}$，下落減半需 $u$ 增至 $\sqrt2$ 倍 1M；$u=15.0\sqrt2=%s$ %s 1A' % (sf(u2), U),
       r'$y\propto t^2\propto\dfrac{1}{u^2}$, so halving the drop needs $u$ multiplied by $\sqrt2$ 1M; $u=15.0\sqrt2=%s$ %s 1A' % (sf(u2), U), '1M+1A')]))

# HS7 中：頻閃相片（方格紙）
T_ = 0.10
u = 1.0  # 每 0.10 s 水平移動 0.10 m = 2 格（每格 5.0 cm）
pts_ = [(u * i * T_, 0.5 * g * (i * T_) ** 2) for i in range(5)]
vy4 = g * 0.4; v4 = math.hypot(u, vy4); a4 = dg(vy=vy4, vx=u)


def strobe(L):
    c = 0.5   # 每格 0.5 cm，代表 5.0 cm
    nx, ny = 10, 17
    b = PIC + r'\draw[step=%.2f,gray!45,very thin] (0,%.2f) grid (%.2f,0);' % (c, -ny * c, nx * c)
    for i, (x, y) in enumerate(pts_):
        X, Y = x / 0.05 * c, -y / 0.05 * c
        b += r'\fill (%.3f,%.3f) circle (0.09);' % (X, Y)
    b += r'\node[right,font=\footnotesize,align=left] at (%.2f,%.2f) {%s};' % (nx * c + 0.1, -1.0, {'zh': '每格 5.0 cm', 'en': 'each square\\\\is 5.0 cm'}[L])
    b += r'\draw[->] (0,0.35) -- (0.9,0.35); \node[above,font=\footnotesize] at (0.45,0.35) {$u$};'
    return b + END


Q.append(sq(2,
    r'一個小球從 O 點被水平拋出，以頻閃攝影每隔 0.10 s 拍下一個影像，第 1 個影像是拋出的一刻。下圖把各影像畫在方格紙上，每格的邊長代表 5.0 cm。' + GZ,
    r'A small ball is thrown horizontally from point O and photographed stroboscopically every 0.10 s, the 1st image being at the instant of projection. The figure shows the images on squared paper; each square represents 5.0 cm. ' + GE,
    [P(2, 3, r'由圖求小球的水平速率。', r'Use the figure to find the horizontal speed of the ball.',
       r'相鄰影像的水平距離 $=2$ 格 $=0.10$ m 1M；$u=\dfrac{0.10}{0.10}=1.0$ %s 1A' % U,
       r'Horizontal distance between neighbouring images $=2$ squares $=0.10$ m 1M; $u=\dfrac{0.10}{0.10}=1.0$ %s 1A' % U, '1M+1A'),
     P(1, 2, r'相鄰影像之間的鉛垂距離不斷增加。這顯示小球的垂直運動有甚麼特性？', r'The vertical distance between neighbouring images keeps increasing. What does this show about the vertical motion of the ball?',
       r'小球在垂直方向作加速運動（向下的速度不斷增加）1', r'The ball accelerates vertically (its downward velocity keeps increasing) 1', '1'),
     P(3, 4, r'求小球在第 5 個影像時的速度（大小及方向）。', r'Find the velocity (magnitude and direction) of the ball at the 5th image.',
       r'第 5 個影像 $t=0.40$ s：$v_y=9.81(0.40)=%s$ %s 1M；$v=\sqrt{1.0^2+%s^2}=%s$ %s 1A；在水平之下 $%s^\circ$ 1A' % (sf(vy4), U, sf(vy4), sf(v4), U, sf(a4)),
       r'5th image at $t=0.40$ s: $v_y=9.81(0.40)=%s$ %s 1M; $v=\sqrt{1.0^2+%s^2}=%s$ %s 1A; $%s^\circ$ below the horizontal 1A' % (sf(vy4), U, sf(vy4), sf(v4), U, sf(a4)), '1M+1A+1A')],
    **figs(strobe)))

# HS8 中：瀑布
h, R = 24.0, 6.5
t = math.sqrt(2 * h / g); u = R / t
Q.append(sq(2,
    r'河水在 24.0 m 高的懸崖頂水平流出，形成瀑布。水落在與崖腳相距 6.5 m 的水潭水面上（水潭水面與崖腳同高）。視水為一連串獨立的水點。' + GZ,
    r'River water flows horizontally over the top of a 24.0 m high cliff to form a waterfall. The water lands on the surface of a pool 6.5 m from the foot of the cliff (the pool surface is level with the foot of the cliff). Treat the water as separate drops. ' + GE,
    [P(2, 3, r'求水點由崖頂落至水潭所需的時間。', r'Find the time taken for a drop to fall from the cliff top to the pool.',
       r'$24.0=\frac{1}{2}(9.81)t^2$ 1M；$t=%s$ s 1A' % sf(t), r'$24.0=\frac{1}{2}(9.81)t^2$ 1M; $t=%s$ s 1A' % sf(t), '1M+1A'),
     P(2, 2, r'求河水在崖頂流出時的速率。', r'Find the speed of the water as it flows over the cliff top.',
       r'$u=\dfrac{6.5}{%s}$ 1M；$=%s$ %s 1A' % (sf(t), sf(u), U), r'$u=\dfrac{6.5}{%s}$ 1M; $=%s$ %s 1A' % (sf(t), sf(u), U), '1M+1A'),
     P(2, 3, r'大雨過後，河水流出崖頂的速率增至原來的 1.5 倍。預測水落點與崖腳的距離，並說明水點在空中的時間有否改變。', r'After heavy rain, the speed of the water over the cliff top increases to 1.5 times the original. Predict the distance of the landing point from the foot of the cliff, and state whether the time the drops spend in the air changes.',
       r'距離 $=1.5\times6.5=%s$ m 1A；時間不變，因為下落高度不變 1' % sf(1.5 * R),
       r'Distance $=1.5\times6.5=%s$ m 1A; the time is unchanged because the height of fall is unchanged 1' % sf(1.5 * R), '1A+1')],
    **figs(lambda L: scene(L, H=3.0, R=1.8, plat={'zh': '懸崖', 'en': 'cliff'}[L], ulab='$u$', hlab='24.0 m', Rlab='6.5 m', water=True, ulen=0.8))))

# HS9 難：樓梯（找出最先撞到的一級）
u, sh, sw = 1.5, 0.20, 0.25
c = g / (2 * u * u)
nreq = sh / (c * sw * sw)
n = math.ceil(nreq)
yN = n * sh
tN = math.sqrt(2 * yN / g); xN = u * tN
assert n == 2 and (n - 1) * sw < xN <= n * sw


def stairs2(L):
    k = 6.0  # 每 1 m 畫 6.0 cm
    W, Hh = sw * k, sh * k
    b = PIC
    path = ['(-1.0,0)', '(0,0)']
    x, y = 0.0, 0.0
    for i in range(4):
        y -= Hh; path.append('(%.3f,%.3f)' % (x, y))
        x += W; path.append('(%.3f,%.3f)' % (x, y))
    b += r'\draw[thick] %s;' % ' -- '.join(path)
    b += r'\fill (-0.09,0.09) circle (0.09);'
    b += r'\draw[thick,%s] (0,0.09) -- (0.8,0.09) node[right] {1.5 m s$^{-1}$};' % ARW
    b += r'\draw[{Stealth[length=1.5mm]}-{Stealth[length=1.5mm]}] (%.3f,%.3f) -- (%.3f,%.3f) node[midway,below,inner sep=2pt,font=\footnotesize] {0.25 m};' % (W, -2 * Hh - 0.25, 2 * W, -2 * Hh - 0.25)
    b += r'\draw[{Stealth[length=1.5mm]}-{Stealth[length=1.5mm]}] (%.3f,%.3f) -- (%.3f,%.3f) node[midway,left,inner sep=2pt,font=\footnotesize] {0.20 m};' % (W - 0.2, -Hh, W - 0.2, -2 * Hh)
    for i in range(1, 5):
        b += r'\node[font=\footnotesize] at (%.3f,%.3f) {%d};' % (i * W - 0.3, -i * Hh + 0.25, i)
    return b + END


Q.append(sq(3,
    r'一個球以 1.5 m s$^{-1}$ 的速率從樓梯最頂的邊緣水平滾出。每級樓梯高 0.20 m、闊 0.25 m，各級由上而下編為第 1、2、3……級（見圖）。' + GZ,
    r'A ball rolls horizontally off the top edge of a staircase at 1.5 m s$^{-1}$. Each step is 0.20 m high and 0.25 m wide, and the steps are numbered 1, 2, 3, … from the top downwards (see the figure). ' + GE,
    [P(2, 3, r'以 $x$ 表示球的水平位移，$y$ 表示其下落距離。證明 $y=%s\,x^2$（$x$、$y$ 以 m 計）。' % sf(c), r'Let $x$ be the horizontal displacement of the ball and $y$ the distance fallen. Show that $y=%s\,x^2$ ($x$ and $y$ in m).' % sf(c),
       r'$x=1.5t$，$y=\frac{1}{2}(9.81)t^2$ 1M；消去 $t$：$y=\dfrac{9.81}{2(1.5)^2}x^2=%s\,x^2$ 1' % sf(c),
       r'$x=1.5t$, $y=\frac{1}{2}(9.81)t^2$ 1M; eliminating $t$: $y=\dfrac{9.81}{2(1.5)^2}x^2=%s\,x^2$ 1' % sf(c), '1M+1'),
     P(2, 3, r'球最先撞到哪一級？列出計算支持你的答案。', r'Which step does the ball hit first? Show calculations to support your answer.',
       r'球越過第 1 級邊緣（$x=0.25$ m）時 $y=%s(0.25)^2=%s$ m $<0.20$ m，未撞到第 1 級 1M；球下落 0.40 m（第 2 級的高度）時 $x=\sqrt{0.40/%s}=%s$ m，介乎 0.25 m 與 0.50 m 之間，所以撞到第 2 級 1A' % (sf(c), sf(c * sw * sw), sf(c), sf(xN)),
       r'At the edge of step 1 ($x=0.25$ m), $y=%s(0.25)^2=%s$ m $<0.20$ m, so it misses step 1 1M; when it has fallen 0.40 m (level of step 2), $x=\sqrt{0.40/%s}=%s$ m, between 0.25 m and 0.50 m, so it hits step 2 1A' % (sf(c), sf(c * sw * sw), sf(c), sf(xN)), '1M+1A'),
     P(2, 2, r'求球撞到該級前一刻的速率。', r'Find the speed of the ball just before it hits that step.',
       r'$v_y=\sqrt{2(9.81)(0.40)}=%s$ %s 1M；$v=\sqrt{1.5^2+%s^2}=%s$ %s 1A' % (sf(math.sqrt(2 * g * yN)), U, sf(math.sqrt(2 * g * yN)), sf(math.hypot(u, math.sqrt(2 * g * yN))), U),
       r'$v_y=\sqrt{2(9.81)(0.40)}=%s$ %s 1M; $v=\sqrt{1.5^2+%s^2}=%s$ %s 1A' % (sf(math.sqrt(2 * g * yN)), U, sf(math.sqrt(2 * g * yN)), sf(math.hypot(u, math.sqrt(2 * g * yN))), U), '1M+1A')],
    **same(stairs2('zh'))))

# HS10 中：兩個高度、同一落點
h1, h2, uP = 1.80, 0.45, 2.0
tP, tQ = math.sqrt(2 * h1 / g), math.sqrt(2 * h2 / g)
R = uP * tP; uQ = R / tQ
Q.append(sq(2,
    r'球 P 以 2.0 m s$^{-1}$ 的速率從離地 1.80 m 的窗台被水平拋出。球 Q 從同一鉛垂線上離地 0.45 m 的位置被水平拋出，結果兩球落在地上同一點。' + GZ,
    r'Ball P is thrown horizontally at 2.0 m s$^{-1}$ from a window sill 1.80 m above the ground. Ball Q is thrown horizontally from a point 0.45 m above the ground on the same vertical line, and both balls land at the same point on the ground. ' + GE,
    [P(2, 3, r'求 P 和 Q 在空中的時間。', r'Find the times P and Q spend in the air.',
       r'$t_P=\sqrt{\dfrac{2(1.80)}{9.81}}=%s$ s 1A；$t_Q=\sqrt{\dfrac{2(0.45)}{9.81}}=%s$ s 1A' % (sf(tP), sf(tQ)),
       r'$t_P=\sqrt{\dfrac{2(1.80)}{9.81}}=%s$ s 1A; $t_Q=\sqrt{\dfrac{2(0.45)}{9.81}}=%s$ s 1A' % (sf(tP), sf(tQ)), '1A+1A'),
     P(2, 3, r'求 Q 的拋出速率。', r'Find the speed at which Q is thrown.',
       r'射程 $=2.0(%s)=%s$ m 1M；$u_Q=\dfrac{%s}{%s}=%s$ %s 1A' % (sf(tP), sf(R), sf(R), sf(tQ), sf(uQ), U),
       r'Range $=2.0(%s)=%s$ m 1M; $u_Q=\dfrac{%s}{%s}=%s$ %s 1A' % (sf(tP), sf(R), sf(R), sf(tQ), sf(uQ), U), '1M+1A'),
     P(1, 2, r'不用計算，解釋為何 Q 的拋出速率必須比 P 的大。', r'Without calculation, explain why Q must be thrown faster than P.',
       r'Q 的高度較低，在空中的時間較短，要在較短時間內走相同的水平距離，水平速率必須較大 1',
       r'Q starts lower, so it spends less time in the air; to cover the same horizontal distance in less time it needs a larger horizontal speed 1', '1')]))

# =====================================================================
# 任何時刻的速度（vel）：S 13 題
# =====================================================================
T = 'vel'

# VSS1 易
vx, vy = 7.0, 9.5
v = math.hypot(vx, vy); a = dg(vy=vy, vx=vx)
Q.append(s(1, 2, 3,
    r'某一刻，一個拋體的速度的水平分量為 7.0 m s$^{-1}$，垂直分量為 9.5 m s$^{-1}$ 向下。求該刻拋體的速率及其速度與水平所成的角。',
    r'At a certain instant, the velocity of a projectile has a horizontal component of 7.0 m s$^{-1}$ and a vertical component of 9.5 m s$^{-1}$ downwards. Find its speed and the angle between its velocity and the horizontal at that instant.',
    r'$v=\sqrt{7.0^2+9.5^2}=%s$ %s 1A；$\theta=\tan^{-1}\dfrac{9.5}{7.0}=%s^\circ$ 在水平之下 1A' % (sf(v), U, sf(a)),
    r'$v=\sqrt{7.0^2+9.5^2}=%s$ %s 1A; $\theta=\tan^{-1}\dfrac{9.5}{7.0}=%s^\circ$ below the horizontal 1A' % (sf(v), U, sf(a))))

# VSS2 易
u, t = 5.0, 0.40
vy = g * t; v = math.hypot(u, vy)
Q.append(s(1, 2, 3,
    r'一塊橡皮以 5.0 m s$^{-1}$ 的速率從高處被水平拋出。求拋出後 0.40 s 橡皮的速率（橡皮仍在空中）。' + GZ,
    r'An eraser is thrown horizontally at 5.0 m s$^{-1}$ from a height. Find its speed 0.40 s after it is thrown (still in the air). ' + GE,
    r'$v_y=9.81(0.40)=%s$ %s 1M；$v=\sqrt{5.0^2+%s^2}=%s$ %s 1A' % (sf(vy), U, sf(vy), sf(v), U),
    r'$v_y=9.81(0.40)=%s$ %s 1M; $v=\sqrt{5.0^2+%s^2}=%s$ %s 1A' % (sf(vy), U, sf(vy), sf(v), U)))

# VSS3 易
u, th = 12.0, 55
Q.append(s(1, 2, 2,
    r'一個排球以 12.0 m s$^{-1}$ 的速率被擊出，方向在水平之上 $55^\circ$。忽略空氣阻力。求排球在最高點時的速度。',
    r'A volleyball is hit at 12.0 m s$^{-1}$ at $55^\circ$ above the horizontal. Neglect air resistance. Find the velocity of the volleyball at its highest point.',
    r'最高點時 $v_y=0$ 1M；$v=12.0\cos55^\circ=%s$ %s，方向水平 1A' % (sf(u * math.cos(math.radians(th))), U),
    r'At the highest point $v_y=0$ 1M; $v=12.0\cos55^\circ=%s$ %s, horizontal 1A' % (sf(u * math.cos(math.radians(th))), U)))

# VSS4 易
h = 3.0
vy = math.sqrt(2 * g * h)
Q.append(s(1, 2, 2,
    r'一個花盆從 3.0 m 高的窗台被以 2.0 m s$^{-1}$ 的速率水平推出。求花盆落地前一刻速度的垂直分量的大小。' + GZ,
    r'A flower pot is pushed horizontally at 2.0 m s$^{-1}$ off a window ledge 3.0 m high. Find the magnitude of the vertical component of its velocity just before it lands. ' + GE,
    r'$v_y^2=2(9.81)(3.0)$ 1M；$v_y=%s$ %s 1A' % (sf(vy), U),
    r'$v_y^2=2(9.81)(3.0)$ 1M; $v_y=%s$ %s 1A' % (sf(vy), U)))

# VSS5 中
u, h = 6.0, 7.5
v = math.sqrt(u * u + 2 * g * h)
Q.append(s(2, 2, 3,
    r'一個球以 6.0 m s$^{-1}$ 的速率從 7.5 m 高的看台邊緣被水平拋出。用能量守恆求球落地前一刻的速率。' + GZ,
    r'A ball is thrown horizontally at 6.0 m s$^{-1}$ from the edge of a 7.5 m high stand. Use conservation of energy to find its speed just before it lands. ' + GE,
    r'$\frac{1}{2}mv^2=\frac{1}{2}m(6.0)^2+m(9.81)(7.5)$ 1M；$v=%s$ %s 1A' % (sf(v), U),
    r'$\frac{1}{2}mv^2=\frac{1}{2}m(6.0)^2+m(9.81)(7.5)$ 1M; $v=%s$ %s 1A' % (sf(v), U)))

# VSS6 中
u, t = 11.0, 0.90
vy = g * t; a = dg(vy=vy, vx=u)
Q.append(s(2, 2, 3,
    r'一個球以 11.0 m s$^{-1}$ 的速率從崖頂被水平拋出。求拋出後 0.90 s 球的速度與水平所成的角（球仍在空中）。' + GZ,
    r'A ball is thrown horizontally at 11.0 m s$^{-1}$ from a cliff top. Find the angle between its velocity and the horizontal 0.90 s after it is thrown (still in the air). ' + GE,
    r'$v_y=9.81(0.90)=%s$ %s 1M；$\theta=\tan^{-1}\dfrac{%s}{11.0}=%s^\circ$ 在水平之下 1A' % (sf(vy), U, sf(vy), sf(a)),
    r'$v_y=9.81(0.90)=%s$ %s 1M; $\theta=\tan^{-1}\dfrac{%s}{11.0}=%s^\circ$ below the horizontal 1A' % (sf(vy), U, sf(vy), sf(a))))

# VSS7 中（有圖）
vx, a = 4.5, 62
v = vx / math.cos(math.radians(a)); vy = vx * math.tan(math.radians(a))
Q.append(s(2, 2, 3,
    r'一個被水平拋出的球落地前一刻，速度方向在水平之下 $62^\circ$，而速度的水平分量為 4.5 m s$^{-1}$（見圖）。求球落地前一刻的速率及速度的垂直分量。',
    r'Just before a horizontally thrown ball lands, its velocity is directed at $62^\circ$ below the horizontal and its horizontal component is 4.5 m s$^{-1}$ (see the figure). Find the speed of the ball and the vertical component of its velocity just before it lands.',
    r'$v=\dfrac{4.5}{\cos62^\circ}=%s$ %s 1A；$v_y=4.5\tan62^\circ=%s$ %s 1A' % (sf(v), U, sf(vy), U),
    r'$v=\dfrac{4.5}{\cos62^\circ}=%s$ %s 1A; $v_y=4.5\tan62^\circ=%s$ %s 1A' % (sf(v), U, sf(vy), U),
    **same(vtri('zh', r'4.5 m s$^{-1}$', r'$v_y$', r'$v$', r'$62^\circ$', 62))))

# VSS8 中
u, th, t = 25.0, 28, 2.0
ux = u * math.cos(math.radians(th)); vy = u * math.sin(math.radians(th)) - g * t
v = math.hypot(ux, vy); a = dg(vy=vy, vx=ux)
assert vy < 0
Q.append(s(2, 3, 4,
    r'一個欖球以 25.0 m s$^{-1}$ 的速率從地面踢出，方向在水平之上 $28^\circ$。求踢出後 2.0 s 欖球的速度（大小及方向）。假設欖球仍在空中。' + GZ,
    r'A rugby ball is kicked from the ground at 25.0 m s$^{-1}$ at $28^\circ$ above the horizontal. Find its velocity (magnitude and direction) 2.0 s after it is kicked. Assume it is still in the air. ' + GE,
    r'$v_x=25.0\cos28^\circ=%s$ %s；$v_y=25.0\sin28^\circ-9.81(2.0)=%s$ %s 1M；$v=%s$ %s 1A；在水平之下 $%s^\circ$ 1A' % (sf(ux), U, sf(vy), U, sf(v), U, sf(a)),
    r'$v_x=25.0\cos28^\circ=%s$ %s; $v_y=25.0\sin28^\circ-9.81(2.0)=%s$ %s 1M; $v=%s$ %s 1A; $%s^\circ$ below the horizontal 1A' % (sf(ux), U, sf(vy), U, sf(v), U, sf(a))))

# VSS9 中
u, h = 17.0, 4.5
v = math.sqrt(u * u - 2 * g * h)
Q.append(s(2, 2, 3,
    r'一個球以 17.0 m s$^{-1}$ 的速率從地面斜向上射出。求球在地面之上 4.5 m 時的速率。' + GZ,
    r'A ball is projected obliquely upwards from the ground at 17.0 m s$^{-1}$. Find its speed when it is 4.5 m above the ground. ' + GE,
    r'$\frac{1}{2}mv^2=\frac{1}{2}m(17.0)^2-m(9.81)(4.5)$ 1M；$v=%s$ %s 1A' % (sf(v), U),
    r'$\frac{1}{2}mv^2=\frac{1}{2}m(17.0)^2-m(9.81)(4.5)$ 1M; $v=%s$ %s 1A' % (sf(v), U)))

# VSS10 中
vt, H_ = 7.0, 5.5
vy = math.sqrt(2 * g * H_); v = math.hypot(vt, vy); a = dg(vy=vy, vx=vt)
Q.append(s(2, 3, 4,
    r'一個羽毛球（視為拋體）在最高點時的速度為 7.0 m s$^{-1}$（水平），該點離地 5.5 m。求羽毛球落地前一刻的速度（大小及方向）。' + GZ,
    r'A shuttlecock (treated as a projectile) has a velocity of 7.0 m s$^{-1}$ (horizontal) at its highest point, which is 5.5 m above the ground. Find its velocity (magnitude and direction) just before it lands. ' + GE,
    r'$v_y=\sqrt{2(9.81)(5.5)}=%s$ %s 1M；$v=\sqrt{7.0^2+%s^2}=%s$ %s 1A；在水平之下 $%s^\circ$ 1A' % (sf(vy), U, sf(vy), sf(v), U, sf(a)),
    r'$v_y=\sqrt{2(9.81)(5.5)}=%s$ %s 1M; $v=\sqrt{7.0^2+%s^2}=%s$ %s 1A; $%s^\circ$ below the horizontal 1A' % (sf(vy), U, sf(vy), sf(v), U, sf(a))))

# VSS11 中
u, v = 5.0, 13.0
vy = math.sqrt(v * v - u * u); t = vy / g
Q.append(s(2, 2, 3,
    r'一個球以 5.0 m s$^{-1}$ 的速率從高處被水平拋出。拋出後多久，球的速率達到 13.0 m s$^{-1}$？' + GZ,
    r'A ball is thrown horizontally at 5.0 m s$^{-1}$ from a height. How long after it is thrown does its speed reach 13.0 m s$^{-1}$? ' + GE,
    r'$v_y=\sqrt{13.0^2-5.0^2}=%s$ %s 1M；$t=\dfrac{%s}{9.81}=%s$ s 1A' % (sf(vy), U, sf(vy), sf(t)),
    r'$v_y=\sqrt{13.0^2-5.0^2}=%s$ %s 1M; $t=\dfrac{%s}{9.81}=%s$ s 1A' % (sf(vy), U, sf(vy), sf(t))))

# VSS12 難
a1, a2, dt = 20, 50, 0.60
u = g * dt / (math.tan(math.radians(a2)) - math.tan(math.radians(a1)))
Q.append(s(3, 3, 4,
    r'一個球從高處被水平拋出。在 0.60 s 內，球的速度方向由水平之下 $20^\circ$ 變為水平之下 $50^\circ$。求球的拋出速率。' + GZ,
    r'A ball is thrown horizontally from a height. In 0.60 s, the direction of its velocity changes from $20^\circ$ below the horizontal to $50^\circ$ below the horizontal. Find the speed at which it was thrown. ' + GE,
    r'$v_x=u$ 不變；垂直分量由 $u\tan20^\circ$ 增至 $u\tan50^\circ$ 1M；$u(\tan50^\circ-\tan20^\circ)=9.81(0.60)$ 1M；$u=%s$ %s 1A' % (sf(u), U),
    r'$v_x=u$ is constant; the vertical component rises from $u\tan20^\circ$ to $u\tan50^\circ$ 1M; $u(\tan50^\circ-\tan20^\circ)=9.81(0.60)$ 1M; $u=%s$ %s 1A' % (sf(u), U)))

# VSS13 難
u, th, h = 9.0, 20, 12.0
ux = u * math.cos(math.radians(th)); uy = u * math.sin(math.radians(th))
v = math.sqrt(u * u + 2 * g * h); a = math.degrees(math.acos(ux / v))
Q.append(s(3, 3, 4,
    r'一名學生站在橋上，從水面之上 12.0 m 的位置把一塊石以 9.0 m s$^{-1}$ 的速率擲出，方向在水平之下 $20^\circ$。求石到達水面前一刻的速率及其速度與水平所成的角。' + GZ,
    r'A student on a bridge throws a stone from 12.0 m above the water at 9.0 m s$^{-1}$ at $20^\circ$ below the horizontal. Find the speed of the stone just before it reaches the water and the angle its velocity makes with the horizontal. ' + GE,
    r'$v=\sqrt{9.0^2+2(9.81)(12.0)}=%s$ %s 1M+1A；$\cos\theta=\dfrac{9.0\cos20^\circ}{%s}$，$\theta=%s^\circ$ 在水平之下 1A' % (sf(v), U, sf(v), sf(a)),
    r'$v=\sqrt{9.0^2+2(9.81)(12.0)}=%s$ %s 1M+1A; $\cos\theta=\dfrac{9.0\cos20^\circ}{%s}$, $\theta=%s^\circ$ below the horizontal 1A' % (sf(v), U, sf(v), sf(a))))

# =====================================================================
# 平拋運動（horiz）：S 7 題
# =====================================================================
T = 'horiz'

# HSS1 易
h, u = 1.5, 3.2
t = math.sqrt(2 * h / g)
Q.append(s(1, 2, 3,
    r'一個網球從 1.5 m 高的發球機以 3.2 m s$^{-1}$ 的速率被水平射出。求網球落地點與發球機正下方之間的距離。' + GZ,
    r'A tennis ball is projected horizontally at 3.2 m s$^{-1}$ from a ball machine 1.5 m high. Find the distance between the landing point and the point directly below the machine. ' + GE,
    r'$t=\sqrt{\dfrac{2(1.5)}{9.81}}=%s$ s 1M；$x=3.2(%s)=%s$ m 1A' % (sf(t), sf(t), sf(u * t)),
    r'$t=\sqrt{\dfrac{2(1.5)}{9.81}}=%s$ s 1M; $x=3.2(%s)=%s$ m 1A' % (sf(t), sf(t), sf(u * t))))

# HSS2 易
h = 0.72
t = math.sqrt(2 * h / g)
Q.append(s(1, 2, 2,
    r'一枝筆從 0.72 m 高的書桌邊緣被水平撥出。求筆在空中的時間。' + GZ,
    r'A pen is flicked horizontally off the edge of a 0.72 m high desk. Find the time the pen spends in the air. ' + GE,
    r'$0.72=\frac{1}{2}(9.81)t^2$ 1M；$t=%s$ s 1A' % sf(t),
    r'$0.72=\frac{1}{2}(9.81)t^2$ 1M; $t=%s$ s 1A' % sf(t)))

# HSS3 中（有圖）
h, R = 2.0, 3.6
t = math.sqrt(2 * h / g); u = R / t
Q.append(s(2, 2, 3,
    r'如圖所示，一個球從 2.0 m 高的牆頂被水平踢出，落在離牆腳 3.6 m 的地上（圖不按比例）。求球被踢出時的速率 $u$。' + GZ,
    r'As shown in the figure, a ball is kicked horizontally off the top of a 2.0 m high wall and lands 3.6 m from the foot of the wall (not to scale). Find the speed $u$ at which it was kicked. ' + GE,
    r'$t=\sqrt{\dfrac{2(2.0)}{9.81}}=%s$ s 1M；$u=\dfrac{3.6}{%s}=%s$ %s 1A' % (sf(t), sf(t), sf(u), U),
    r'$t=\sqrt{\dfrac{2(2.0)}{9.81}}=%s$ s 1M; $u=\dfrac{3.6}{%s}=%s$ %s 1A' % (sf(t), sf(t), sf(u), U),
    **figs(lambda L: scene(L, H=1.8, R=3.6, plat={'zh': '牆', 'en': 'wall'}[L], ulab='$u$', hlab='2.0 m', Rlab='3.6 m'))))

# HSS4 中
u, R = 5.0, 8.0
t = R / u; h = 0.5 * g * t * t
Q.append(s(2, 2, 3,
    r'一塊石以 5.0 m s$^{-1}$ 的速率從崖頂被水平拋出，落在與崖腳相距 8.0 m 的地上。求懸崖的高度。' + GZ,
    r'A stone is thrown horizontally at 5.0 m s$^{-1}$ from a cliff top and lands 8.0 m from the foot of the cliff. Find the height of the cliff. ' + GE,
    r'$t=\dfrac{8.0}{5.0}=%s$ s 1M；$h=\frac{1}{2}(9.81)(%s)^2=%s$ m 1A' % (sf(t), sf(t), sf(h)),
    r'$t=\dfrac{8.0}{5.0}=%s$ s 1M; $h=\frac{1}{2}(9.81)(%s)^2=%s$ m 1A' % (sf(t), sf(t), sf(h))))

# HSS5 中
h, u = 320.0, 70.0
t = math.sqrt(2 * h / g); R = u * t
Q.append(s(2, 3, 3,
    r'一架滅火飛機在離地 320 m 的高度以 70.0 m s$^{-1}$ 水平飛行，要把一袋滅火物料投到地面的火場上。求飛機應在火場之前多遠的水平距離放下物料。' + GZ,
    r'A fire-fighting plane flies horizontally at 70.0 m s$^{-1}$ at a height of 320 m and is to drop a bag of fire retardant onto a fire on the ground. Find the horizontal distance before the fire at which the bag should be released. ' + GE,
    r'物料具有飛機的水平速度 70.0 %s 1；$t=\sqrt{\dfrac{2(320)}{9.81}}=%s$ s 1M；距離 $=70.0(%s)=%s$ m 1A' % (U, sf(t), sf(t), sf(R)),
    r'The bag has the horizontal velocity of the plane, 70.0 %s 1; $t=\sqrt{\dfrac{2(320)}{9.81}}=%s$ s 1M; distance $=70.0(%s)=%s$ m 1A' % (U, sf(t), sf(t), sf(R))))

# HSS6 難
u, D = 45.0, 30.0
t = D / u; y = 0.5 * g * t * t
Q.append(s(3, 3, 3,
    r'一名射箭運動員把箭以 45.0 m s$^{-1}$ 的速率水平射向 30.0 m 外的靶。要令箭射中靶心，箭射出時應瞄準靶心之上多高的位置？' + GZ,
    r'An archer shoots an arrow horizontally at 45.0 m s$^{-1}$ towards a target 30.0 m away. For the arrow to hit the centre, how high above the centre should it be aimed (released) at? ' + GE,
    r'$t=\dfrac{30.0}{45.0}=%s$ s 1M；下落 $=\frac{1}{2}(9.81)(%s)^2=%s$ m 1M；所以應在靶心之上 %s m 射出 1A' % (sf(t), sf(t), sf(y), sf(y)),
    r'$t=\dfrac{30.0}{45.0}=%s$ s 1M; drop $=\frac{1}{2}(9.81)(%s)^2=%s$ m 1M; so it should be released %s m above the centre 1A' % (sf(t), sf(t), sf(y), sf(y))))

# HSS7 難
h1, h2, u2 = 2.4, 0.60, 6.0
ratio = math.sqrt(h1 / h2)
u1 = u2 / ratio
Q.append(s(3, 3, 4,
    r'兩個球分別從同一鉛垂線上離地 2.4 m 和 0.60 m 的位置被水平拋出，落在地上同一點。下方的球的拋出速率為 6.0 m s$^{-1}$。求上方的球的拋出速率。忽略空氣阻力。',
    r'Two balls are thrown horizontally from points 2.4 m and 0.60 m above the ground on the same vertical line, and they land at the same point. The lower ball is thrown at 6.0 m s$^{-1}$. Find the speed at which the upper ball is thrown. Neglect air resistance.',
    r'$t\propto\sqrt h$：$\dfrac{t_1}{t_2}=\sqrt{\dfrac{2.4}{0.60}}=%s$ 1M；射程相同 $u_1t_1=u_2t_2$ 1M；$u_1=\dfrac{6.0}{%s}=%s$ %s 1A' % (sf(ratio), sf(ratio), sf(u1), U),
    r'$t\propto\sqrt h$: $\dfrac{t_1}{t_2}=\sqrt{\dfrac{2.4}{0.60}}=%s$ 1M; equal ranges $u_1t_1=u_2t_2$ 1M; $u_1=\dfrac{6.0}{%s}=%s$ %s 1A' % (sf(ratio), sf(ratio), sf(u1), U)))


# =====================================================================
def _selfcheck():
    from collections import Counter
    for opts, cor, let in CHECK:
        assert opts['ABCD'.index(let)] == cor, (opts, cor, let)
        assert len(set(opts)) == 4, opts
    for q in Q:
        if q['kind'] == 'MC':
            for k in ('opts', 'opts_zh', 'opts_en'):
                if k in q:
                    assert len(set(q[k])) == 4, q[k]
        if q['kind'] == 'SQ':
            assert 2 <= sum(p['marks'] for p in q['parts']) <= 8, q['zh'][:30]
            assert 2 <= len(q['parts']) <= 4
        if q['kind'] == 'S':
            assert 2 <= q['marks'] <= 3
    c = Counter((q['topic'], q['kind']) for q in Q)
    assert c == Counter({('vel', 'MC'): 33, ('vel', 'SQ'): 20, ('vel', 'S'): 13,
                         ('horiz', 'MC'): 17, ('horiz', 'SQ'): 10, ('horiz', 'S'): 7}), c
    d = Counter(q['diff'] for q in Q)
    assert 25 <= d[1] <= 35 and 45 <= d[2] <= 55 and 15 <= d[3] <= 25, d
    for q in Q:
        blob = repr(q)
        assert '上題' not in blob and 'previous question' not in blob.lower()


_selfcheck()

if __name__ == '__main__':
    from collections import Counter
    print(len(Q), Counter(q['diff'] for q in Q), Counter(q['answer'] for q in Q if q['kind'] == 'MC'),
          sum(1 for q in Q if any(k in q for k in ('fig', 'fig_zh')) or any('fig' in p for p in q.get('parts', []))))
