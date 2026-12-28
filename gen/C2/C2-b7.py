# C2 新題 批次 C2-b7：綜合題及難題（多次折射、稜鏡光線路徑、實驗數據與逆向求角或 n）
# 課題：視深 depth、全內反射條件 tir、量度折射率的實驗 exp
import math
import random
import sys as _sys, os as _os; _sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
from figlib import thermometer, bulb  # noqa: F401  (本批次沒有溫度計／燈泡圖)

TOPICS = {
    'depth': {'zh': '視深', 'en': 'Apparent depth'},
    'tir': {'zh': '全內反射條件', 'en': 'Conditions for total internal reflection'},
    'exp': {'zh': '量度折射率的實驗', 'en': 'Measuring refractive index'},
}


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
    x = float('%.12g' % x)
    return str(Decimal(repr(x)).quantize(Decimal(1).scaleb(-n), rounding=ROUND_HALF_UP))


def dg(x):
    """角度，取一位小數，加 °（數學模式內用）。"""
    return dp(x, 1) + r'^\circ'


def sind(x):
    return math.sin(math.radians(x))


def cosd(x):
    return math.cos(math.radians(x))


def tand(x):
    return math.tan(math.radians(x))


def asind(x):
    return math.degrees(math.asin(x))


def atand(x):
    return math.degrees(math.atan(x))


def crit(n1, n2=1.0):
    return asind(n2 / n1)


def snell(n1, t1, n2):
    """n1 sin t1 = n2 sin t2，回傳 t2（度）；不能折射時回傳 None。"""
    s = n1 * sind(t1) / n2
    return None if s > 1 else asind(s)


# ---------------- 圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round,line join=round]'
END = r'\end{tikzpicture}'


def ray(x1, y1, x2, y2, opt='thick', arrow=True):
    if not arrow:
        return r'\draw[%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, x1, y1, x2, y2)
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    return (r'\draw[%s,-{Stealth[length=2.4mm]}] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, x1, y1, mx, my) +
            r'\draw[%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, mx, my, x2, y2))


def rays(pts, opt='thick'):
    return ''.join(ray(*pts[i], *pts[i + 1], opt=opt) for i in range(len(pts) - 1))


def normal(P, ang, L=0.9, L2=None):
    """過 P、方向角 ang（度）的虛線法線，兩邊各長 L（L2 為另一邊）。"""
    L2 = L if L2 is None else L2
    c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    return r'\draw[dashed,gray] (%.3f,%.3f) -- (%.3f,%.3f);' % (P[0] - L2 * c, P[1] - L2 * s, P[0] + L * c, P[1] + L * s)


def arc(P, a1, a2, r, lab=None, lr=None, fs=r'\footnotesize'):
    """以 P 為圓心，由方向角 a1 至 a2（度）畫角弧並在中間加標籤。"""
    if a2 < a1:
        a1, a2 = a2, a1
    s = r'\draw[thin] ([shift={(%.2f:%.3f)}]%.3f,%.3f) arc[start angle=%.2f,end angle=%.2f,radius=%.3f];' % (a1, r, P[0], P[1], a1, a2, r)
    if lab:
        lr = lr or r + 0.32
        am = math.radians((a1 + a2) / 2)
        s += r'\node[font=%s,inner sep=0.5pt] at (%.3f,%.3f) {%s};' % (fs, P[0] + lr * math.cos(am), P[1] + lr * math.sin(am), lab)
    return s


def dot(P, lab=None, pos='right', fill=True):
    s = r'\fill (%.3f,%.3f) circle (1.6pt);' % P if fill else r'\draw[fill=white] (%.3f,%.3f) circle (1.6pt);' % P
    if lab:
        s += r'\node[%s,inner sep=2pt] at (%.3f,%.3f) {%s};' % (pos, P[0], P[1], lab)
    return s


def eye(x, y, rot=-90, sc=1.0):
    """眼睛圖示（側面）；(x, y) 為眼球中心，rot = 視線方向角（度）。"""
    return (r'\begin{scope}[shift={(%.3f,%.3f)},rotate=%.1f,scale=%.2f]' % (x, y, rot, sc) +
            r'\draw[thick] (0,0) circle (0.2);'
            r'\draw[thick] (-0.06,0.2) .. controls (0.14,0.3) and (0.26,0.2) .. (0.33,0.05);'
            r'\draw[thick] (-0.06,-0.2) .. controls (0.14,-0.3) and (0.26,-0.2) .. (0.33,-0.05);'
            r'\fill (0.15,0) ellipse (0.045 and 0.085);\end{scope}')


def dimv(x, y1, y2, lab=None, pos='right'):
    s = r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (%.3f,%.3f) -- (%.3f,%.3f)' % (x, y1, x, y2)
    if lab:
        s += r' node[midway,%s,inner sep=2pt] {%s}' % (pos, lab)
    return s + ';'


def dimh(x1, x2, y, lab=None, pos='below'):
    s = r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (%.3f,%.3f) -- (%.3f,%.3f)' % (x1, y, x2, y)
    if lab:
        s += r' node[midway,%s,inner sep=2pt] {%s}' % (pos, lab)
    return s + ';'


def poly(pts, fill='gray!15', opt='thick'):
    return r'\draw[%s,fill=%s] %s -- cycle;' % (opt, fill, ' -- '.join('(%.3f,%.3f)' % p for p in pts))


# ---- 2D 光線追蹤（用來畫稜鏡圖，保證角度正確）----
def _sub(a, b):
    return (a[0] - b[0], a[1] - b[1])


def _dot(a, b):
    return a[0] * b[0] + a[1] * b[1]


def _norm(a):
    L = math.hypot(*a)
    return (a[0] / L, a[1] / L)


def _refr(d, nrm, n1, n2):
    """d 單位方向；nrm 單位法線（與 d 相反方向）。回傳折射方向，全內反射回傳 None。"""
    ci = -_dot(d, nrm)
    eta = n1 / n2
    k = 1 - eta * eta * (1 - ci * ci)
    if k < 0:
        return None
    a = eta * ci - math.sqrt(k)
    return _norm((eta * d[0] + a * nrm[0], eta * d[1] + a * nrm[1]))


def _refl(d, nrm):
    k = 2 * _dot(d, nrm)
    return (d[0] - k * nrm[0], d[1] - k * nrm[1])


def _hit(pts, p, d):
    """光線 p + t d 與多邊形各邊的最近交點。回傳 (t, 點, 邊序)。"""
    best = None
    n = len(pts)
    for i in range(n):
        a, b = pts[i], pts[(i + 1) % n]
        e = _sub(b, a)
        den = d[0] * (-e[1]) - d[1] * (-e[0])
        if abs(den) < 1e-12:
            continue
        w = _sub(a, p)
        t = (w[0] * (-e[1]) - w[1] * (-e[0])) / den
        u = (d[0] * w[1] - d[1] * w[0]) / den
        if t > 1e-7 and -1e-9 <= u <= 1 + 1e-9 and (best is None or t < best[0]):
            best = (t, (p[0] + t * d[0], p[1] + t * d[1]), i)
    return best


def trace(pts, p0, d0, n_in, n_out=1.0, ext=1.4, maxk=6):
    """pts：逆時針多邊形。由外面的 p0 沿 d0 射入。回傳 (光線各點, 事件列表)。
    事件：(點, 外法線方向角, 入射角, 'in'/'tir'/'out', 折射角或 None)"""
    d = _norm(d0)
    P = [p0]
    ev = []
    h = _hit(pts, p0, d)
    if h is None:
        raise ValueError('miss')
    t, q, i = h
    a, b = pts[i], pts[(i + 1) % len(pts)]
    on = _norm((b[1] - a[1], -(b[0] - a[0])))
    ia = math.degrees(math.acos(min(1, -_dot(d, on))))
    d = _refr(d, on, n_out, n_in)
    ev.append((q, math.degrees(math.atan2(on[1], on[0])), ia, 'in', math.degrees(math.acos(min(1, _dot(d, (-on[0], -on[1])))))))
    P.append(q)
    p = q
    for _ in range(maxk):
        t, q, i = _hit(pts, p, d)
        a, b = pts[i], pts[(i + 1) % len(pts)]
        on = _norm((b[1] - a[1], -(b[0] - a[0])))
        inn = (-on[0], -on[1])
        ia = math.degrees(math.acos(min(1, _dot(d, on))))
        P.append(q)
        nd = _refr(d, inn, n_in, n_out)
        if nd is None:
            ev.append((q, math.degrees(math.atan2(on[1], on[0])), ia, 'tir', None))
            d = _refl(d, inn)
            p = q
            continue
        ra = math.degrees(math.acos(min(1, _dot(nd, on))))
        ev.append((q, math.degrees(math.atan2(on[1], on[0])), ia, 'out', ra))
        P.append((q[0] + ext * nd[0], q[1] + ext * nd[1]))
        return P, ev
    return P, ev


def graph(xs, ys, xlab, ylab, xmax, ymax, dx, dy, c=0.55, line=None, xt=None, yt=None, pts_mark='x', fit=True):
    """方格紙線圖（正方形格）：每格 c cm，代表 dx（橫）、dy（縱）。xt、yt：標數字的間隔（格數）。"""
    nx, ny = int(round(xmax / dx)), int(round(ymax / dy))
    W, H = nx * c, ny * c
    xt = xt or 2
    yt = yt or 2
    X = lambda v: v / dx * c
    Y = lambda v: v / dy * c
    b = PIC
    b += r'\draw[gray!35,line width=0.3pt] (0,0) grid[step=%.3f] (%.3f,%.3f);' % (c, W, H)
    b += r'\draw[->,thick] (0,0) -- (%.3f,0) node[right] {%s};' % (W + 0.3, xlab)
    b += r'\draw[->,thick] (0,0) -- (0,%.3f) node[above] {%s};' % (H + 0.3, ylab)
    for i in range(xt, nx + 1, xt):
        b += r'\draw (%.3f,0) -- (%.3f,-0.08) node[below,font=\footnotesize] {%s};' % (i * c, i * c, ('%g' % round(i * dx, 6)))
    for j in range(yt, ny + 1, yt):
        b += r'\draw (0,%.3f) -- (-0.08,%.3f) node[left,font=\footnotesize] {%s};' % (j * c, j * c, ('%g' % round(j * dy, 6)))
    b += r'\node[below left,font=\footnotesize] at (0,0) {0};'
    for x, y in zip(xs, ys):
        b += r'\draw[thick] (%.3f,%.3f) -- ++(0.09,0.09) (%.3f,%.3f) -- ++(-0.09,0.09) (%.3f,%.3f) -- ++(0.09,-0.09) (%.3f,%.3f) -- ++(-0.09,-0.09);' % ((X(x), Y(y)) * 4)
    if line:
        x0, y0, x1, y1 = line
        b += r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (X(x0), Y(y0), X(x1), Y(y1))
    return b + END


def table(rows, hw=2.6, cw=1.25, rh=0.62):
    """rows: [(標題, [值...]), ...] 畫成表格。"""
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
_rng = random.Random(2707)
_LET = list('ABCD' * 13)[:50]
_rng.shuffle(_LET)
_li = [0]


def mc(topic, diff, zh, en, correct, wrong, why_zh, why_en, letter=None, **kw):
    if letter is None:
        letter = _LET[_li[0]]
    _li[0] += 1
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


def st(n):
    """判斷題選項 (中, 英)。"""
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
NW = 1.33  # 水的折射率


# =====================================================================
# 視深 depth
# =====================================================================
T = 'depth'
WL = {'zh': '水', 'en': 'water'}
AIR = {'zh': '空氣', 'en': 'air'}


def fig_oblique(L, h_lab, x_lab, h, x, n, show_I=True):
    """水中物體 O，光線射到水面 A 點後折射；折射光線向後延長交 O 的垂直線於 I。"""
    Hd = 2.6
    xd = x / h * Hd
    th = atand(x / h)
    r = snell(n, th, 1.0)
    b = PIC
    b += r'\fill[gray!12] (-1.6,%.3f) rectangle (%.3f,0);' % (-Hd - 0.5, xd + 2.6)
    b += r'\draw[thick] (-1.6,0) -- (%.3f,0);' % (xd + 2.6)
    b += r'\node[below left] at (%.3f,0) {%s};' % (xd + 2.6, WL[L])
    b += r'\node[above left] at (%.3f,0) {%s};' % (xd + 2.6, AIR[L])
    b += r'\draw[dashed] (0,%.3f) -- (0,0);' % (-Hd)
    b += ray(0, -Hd, xd, 0)
    L2 = 2.2
    ex, ey = xd + L2 * sind(r), L2 * cosd(r)
    b += ray(xd, 0, ex, ey)
    b += normal((xd, 0), 90, 0.6, 1.1)
    if show_I:
        yi = -xd / tand(r)
        b += r'\draw[dashed] (%.3f,0) -- (0,%.3f);' % (xd, yi)
        b += r'\draw[fill=white] (0,%.3f) circle (1.6pt); \node[left,inner sep=3pt] at (0,%.3f) {I};' % (yi, yi)
    b += dot((0, -Hd), 'O', 'left')
    b += dot((xd, 0), 'A', 'below right')
    b += dimv(-0.9, -Hd, 0, h_lab, 'left')
    b += r'\draw[gray] (0,0) -- (0,0.9) (%.3f,0.6) -- (%.3f,0.9);' % (xd, xd) + dimh(0, xd, 0.78, x_lab, 'above')
    b += eye(ex + 0.3 * sind(r), ey + 0.3 * cosd(r), rot=270 - r)
    return b + END


# ---------- MC ----------
real, n = 24.0, 1.60
app = real / n
Q.append(mc(T, 1,
    r'一枚硬幣放在一杯液體的杯底，液體深 24.0 cm，折射率為 1.60。從正上方垂直向下望，硬幣看來在液面下多深？',
    r'A coin lies at the bottom of a cup of liquid. The liquid is 24.0 cm deep and its refractive index is 1.60. Viewed vertically from directly above, how far below the liquid surface does the coin appear to be?',
    sf(app) + ' cm', [sf(real * n) + ' cm', sf(real - app, 2) + ' cm', sf(real) + ' cm'],
    r'視深 $=\dfrac{\text{實深}}{n}=\dfrac{24.0}{1.60}=%s$ cm。%s cm 是把實深乘以 $n$；%s cm 是像被「提高」的距離，不是視深；24.0 cm 是誤以為沒有折射。' % (sf(app), sf(real * n), sf(real - app, 2)),
    r'Apparent depth $=\dfrac{\text{real depth}}{n}=\dfrac{24.0}{1.60}=%s$ cm. %s cm multiplies the real depth by $n$; %s cm is the distance through which the image is raised, not the apparent depth; 24.0 cm ignores refraction.' % (sf(app), sf(real * n), sf(real - app, 2))))

Q.append(mc(T, 1,
    r'從正上方望向池底的一顆小石。下列哪些陳述是正確的？\\(1) 小石的像是虛像。\\(2) 小石的像位於小石的正上方。\\(3) 來自小石的光離開水面時向法線偏折。',
    r'A pebble at the bottom of a pond is viewed from directly above. Which of the following statements are correct?\\(1) The image of the pebble is virtual.\\(2) The image of the pebble is directly above the pebble.\\(3) Light from the pebble bends towards the normal when it leaves the water surface.',
    st('12'), [st('1'), st('13'), st('123')],
    r'(1) 對：像由折射光線向後延長相交而成，沒有光真正經過像的位置，是虛像。(2) 對：垂直觀察時像在小石的正上方，視深 $=\dfrac{\text{實深}}{n}$。(3) 錯：光由水（光密）進入空氣（光疏），應偏離法線。',
    r'(1) Correct: the image is formed where the refracted rays produced backwards meet; no light actually passes through it, so it is virtual. (2) Correct: for vertical viewing the image is directly above the pebble, with apparent depth $=\dfrac{\text{real depth}}{n}$. (3) Wrong: light goes from water (denser) to air (less dense), so it bends away from the normal.'))

hb = 0.90
Q.append(mc(T, 1,
    r'一隻翠鳥停在水面上方 0.90 m 處。水中一條魚在翠鳥的正下方向上望。對魚來說，翠鳥看來在水面上方多高？（水的折射率 = 1.33）',
    r'A kingfisher is 0.90 m above a water surface. A fish directly below looks up at the kingfisher. To the fish, how high above the water surface does the kingfisher appear to be? (Refractive index of water = 1.33)',
    sf(hb * NW) + ' m', [sf(hb / NW) + ' m', '0.900 m', sf(hb * NW ** 2) + ' m'],
    r'光由空氣進入水，向法線偏折，魚把光線向後延長，覺得翠鳥比實際高：視高 $=n\times\text{實高}=1.33\times0.90=%s$ m。%s m 是誤用「除以 $n$」（只適用於由空氣望入水中）；0.900 m 忽略了折射；%s m 乘了兩次 $n$。' % (sf(hb * NW), sf(hb / NW), sf(hb * NW ** 2)),
    r'Light from air enters water and bends towards the normal; the fish traces the rays back and sees the bird higher than it is: apparent height $=n\times\text{real height}=1.33\times0.90=%s$ m. %s m wrongly divides by $n$ (which applies only when looking from air into water); 0.900 m ignores refraction; %s m multiplies by $n$ twice.' % (sf(hb * NW), sf(hb / NW), sf(hb * NW ** 2))))

t1, t2, ng = 6.0, 4.0, 1.50
app = t1 / NW + t2 / ng
Q.append(mc(T, 2,
    r'一塊厚 4.0 cm 的玻璃（折射率 1.50）平放在燒杯底部，壓着杯底的一個記號 X。燒杯內注入水，水面在玻璃頂面上方 6.0 cm。從正上方垂直向下望，X 看來在水面下多深？（水的折射率 = 1.33）',
    r'A glass block 4.0 cm thick (refractive index 1.50) lies flat on the bottom of a beaker, covering a mark X on the bottom. Water is poured into the beaker until the water surface is 6.0 cm above the top of the block. Viewed vertically from directly above, how far below the water surface does X appear to be? (Refractive index of water = 1.33)',
    sf(app) + ' cm', [sf(10 / NW) + ' cm', sf(10 / ng) + ' cm', sf(10 / ((NW + ng) / 2)) + ' cm'],
    r'每一層的視深分別計算再相加：$\dfrac{6.0}{1.33}+\dfrac{4.0}{1.50}=%s+%s=%s$ cm。%s cm 把 10.0 cm 全當作水；%s cm 全當作玻璃；%s cm 用了兩個折射率的平均值。' % (sf(t1 / NW), sf(t2 / ng), sf(app), sf(10 / NW), sf(10 / ng), sf(10 / ((NW + ng) / 2))),
    r'Find the apparent thickness of each layer and add: $\dfrac{6.0}{1.33}+\dfrac{4.0}{1.50}=%s+%s=%s$ cm. %s cm treats all 10.0 cm as water; %s cm treats it all as glass; %s cm uses the average of the two refractive indices.' % (sf(t1 / NW), sf(t2 / ng), sf(app), sf(10 / NW), sf(10 / ng), sf(10 / ((NW + ng) / 2)))))

real, up = 24.0, 6.0
n = real / (real - up)
Q.append(mc(T, 2,
    r'一枚硬幣在一缸液體的缸底，液體深 24.0 cm。從正上方望，硬幣的像比硬幣高 6.0 cm。液體的折射率是多少？',
    r'A coin lies at the bottom of a tank of liquid 24.0 cm deep. Viewed from directly above, the image of the coin is 6.0 cm higher than the coin. What is the refractive index of the liquid?',
    sf(n), [sf(real / up), sf((real - up) / real), sf((real + up) / real)],
    r'視深 $=24.0-6.0=18.0$ cm，$n=\dfrac{\text{實深}}{\text{視深}}=\dfrac{24.0}{18.0}=%s$。%s 是用 6.0 cm 當作視深；%s 是把實深和視深倒轉（折射率不會小於 1）；%s 是誤把 6.0 cm 加到實深上。' % (sf(n), sf(real / up), sf((real - up) / real), sf((real + up) / real)),
    r'Apparent depth $=24.0-6.0=18.0$ cm, so $n=\dfrac{\text{real depth}}{\text{apparent depth}}=\dfrac{24.0}{18.0}=%s$. %s uses 6.0 cm as the apparent depth; %s inverts the ratio (a refractive index cannot be less than 1); %s wrongly adds 6.0 cm to the real depth.' % (sf(n), sf(real / up), sf((real - up) / real), sf((real + up) / real))))

Q.append(mc(T, 2,
    r'從正上方垂直向下望，泳池池底看來深 1.50 m。若改為從池邊斜望池底同一點，該點看來有多深？',
    r'Viewed vertically from directly above, the bottom of a swimming pool appears to be 1.50 m deep. If the same point on the bottom is viewed obliquely from the side of the pool, how deep does it appear?',
    ('比 1.50 m 更淺', 'Shallower than 1.50 m'),
    [('比 1.50 m 深，但比實深淺', 'Deeper than 1.50 m but shallower than the real depth'),
     ('剛好 1.50 m', 'Exactly 1.50 m'), ('比實深更深', 'Deeper than the real depth')],
    r'斜望時，光線在水面的入射角及折射角都較大，折射光線向後延長後與池底那點的垂直線相交於較高的位置，所以看來比垂直觀察時更淺。公式 $n=\dfrac{\text{實深}}{\text{視深}}$ 只適用於垂直（近法線）觀察。',
    r'When viewed obliquely, the angles of incidence and refraction at the surface are larger. The refracted rays produced backwards meet the vertical line through the point at a higher position, so the point appears even shallower than when viewed vertically. $n=\dfrac{\text{real depth}}{\text{apparent depth}}$ applies only to vertical (near-normal) viewing.'))

h, x = 0.80, 0.30
th = atand(x / h)
r = snell(NW, th, 1.0)
yi = x / tand(r)
Q.append(mc(T, 3,
    r'水中物體 O 在水面下 0.80 m。由 O 發出的一條光線射到水面上的 A 點，A 與 O 的水平距離為 0.30 m。折射光線向後延長，與通過 O 的垂直線相交於 I，如圖所示（不按比例）。I 在水面下多深？（水的折射率 = 1.33）',
    r'An object O is 0.80 m below a water surface. A ray from O strikes the surface at point A, which is 0.30 m horizontally from O. The refracted ray is produced backwards and meets the vertical line through O at I, as shown (not to scale). How far below the water surface is I? (Refractive index of water = 1.33)',
    sf(yi) + ' m', [sf(h / NW) + ' m', sf(h * NW) + ' m', sf(x / sind(r)) + ' m'],
    r'在 A 點：$\tan i=\dfrac{0.30}{0.80}$，$i=%s$；$\sin r=1.33\sin i$，$r=%s$。I 的深度 $=\dfrac{0.30}{\tan r}=%s$ m。%s m 是垂直觀察的公式 $\dfrac{0.80}{1.33}$，斜看時不適用；%s m 是乘以 $n$；%s m 是誤用 $\dfrac{0.30}{\sin r}$（應用 tan）。' % (dg(th), dg(r), sf(yi), sf(h / NW), sf(h * NW), sf(x / sind(r))),
    r'At A: $\tan i=\dfrac{0.30}{0.80}$, $i=%s$; $\sin r=1.33\sin i$, $r=%s$. Depth of I $=\dfrac{0.30}{\tan r}=%s$ m. %s m uses the vertical-viewing formula $\dfrac{0.80}{1.33}$, which does not apply to oblique viewing; %s m multiplies by $n$; %s m wrongly uses $\dfrac{0.30}{\sin r}$ (tan should be used).' % (dg(th), dg(r), sf(yi), sf(h / NW), sf(h * NW), sf(x / sind(r))),
    **figs(fig_oblique, '0.80 m', '0.30 m', h, x, NW)))

Q.append(mc(T, 1,
    r'一枚硬幣在一杯水的杯底。從正上方垂直向下望，下列哪些做法會令硬幣看來較接近水面？\\(1) 再加入一些水\\(2) 把水換成同樣深度、折射率較大的液體\\(3) 觀察者把眼睛升高（仍然垂直向下望）',
    r'A coin lies at the bottom of a cup of water. Viewed vertically from directly above, which of the following would make the coin appear closer to the liquid surface?\\(1) adding more water\\(2) replacing the water with the same depth of a liquid of larger refractive index\\(3) the observer raising his eye (still looking vertically downwards)',
    st('2'), [st('12'), st('23'), st('123')],
    r'視深 $=\dfrac{\text{實深}}{n}$。(1) 加水令實深增加，視深也增加，硬幣看來離水面更遠。(2) $n$ 增大，視深減小，正確。(3) 視深與眼睛的高度無關。',
    r'Apparent depth $=\dfrac{\text{real depth}}{n}$. (1) Adding water increases the real depth, so the apparent depth also increases. (2) A larger $n$ gives a smaller apparent depth, so this is correct. (3) The apparent depth does not depend on the height of the eye.'))

t, ng = 8.0, 1.60
up = t * (1 - 1 / ng)
Q.append(mc(T, 1,
    r'把一塊厚 8.0 cm 的玻璃（折射率 1.60）平放在一頁書上。從正上方垂直向下望，書上的字看來被提高了多少？',
    r'A glass block 8.0 cm thick (refractive index 1.60) is placed flat on a page of a book. Viewed vertically from directly above, by how much do the words on the page appear to be raised?',
    dp(up, 1) + ' cm', [dp(t / ng, 1) + ' cm', dp(t / 2, 1) + ' cm', dp(t * ng, 1) + ' cm'],
    r'視深 $=\dfrac{8.0}{1.60}=%s$ cm，字被提高 $8.0-%s=%s$ cm。%s cm 是視深而不是提高的距離；%s cm 是把厚度除以 2；%s cm 是把厚度乘以 $n$。' % (dp(t / ng, 1), dp(t / ng, 1), dp(up, 1), dp(t / ng, 1), dp(t / 2, 1), dp(t * ng, 1)),
    r'Apparent depth $=\dfrac{8.0}{1.60}=%s$ cm, so the words are raised by $8.0-%s=%s$ cm. %s cm is the apparent depth, not the displacement; %s cm divides the thickness by 2; %s cm multiplies the thickness by $n$.' % (dp(t / ng, 1), dp(t / ng, 1), dp(up, 1), dp(t / ng, 1), dp(t / 2, 1), dp(t * ng, 1))))

to, no, app = 4.0, 1.47, 8.5
tw = (app - to / no) * NW
Q.append(mc(T, 3,
    r'一個缸內有兩層互不相溶的液體：上層是厚 4.0 cm 的油（折射率 1.47），下層是水（折射率 1.33）。從正上方垂直向下望，缸底的一枚硬幣看來在油面下 8.5 cm。水層有多厚？',
    r'A tank contains two layers of immiscible liquids: the upper layer is oil 4.0 cm thick (refractive index 1.47) and the lower layer is water (refractive index 1.33). Viewed vertically from directly above, a coin on the bottom appears to be 8.5 cm below the oil surface. How thick is the water layer?',
    sf(tw) + ' cm', [sf((app - to) * NW) + ' cm', sf(app * NW - to) + ' cm', sf((app - to / no) / NW) + ' cm'],
    r'視深逐層相加：$\dfrac{4.0}{1.47}+\dfrac{t}{1.33}=8.5$，$\dfrac{t}{1.33}=8.5-%s=%s$，$t=%s$ cm。%s cm 是誤把油層的視深當作 4.0 cm；%s cm 是先把 8.5 cm 乘以 1.33 再減 4.0 cm；%s cm 是把水層的視深再除以 1.33。' % (sf(to / no), sf(app - to / no), sf(tw), sf((app - to) * NW), sf(app * NW - to), sf((app - to / no) / NW)),
    r'Add the apparent thicknesses layer by layer: $\dfrac{4.0}{1.47}+\dfrac{t}{1.33}=8.5$, $\dfrac{t}{1.33}=8.5-%s=%s$, $t=%s$ cm. %s cm wrongly takes the apparent thickness of the oil as 4.0 cm; %s cm multiplies 8.5 cm by 1.33 and then subtracts 4.0 cm; %s cm divides the apparent thickness of the water by 1.33 instead of multiplying.' % (sf(to / no), sf(app - to / no), sf(tw), sf((app - to) * NW), sf(app * NW - to), sf((app - to / no) / NW))))

R1, R2, R3 = 5.20, 6.80, 10.00
real, appd = R3 - R1, R3 - R2
n = real / appd


def fig_micro(L):
    if L == 'zh':
        rows = [('步驟', ['移動顯微鏡對焦於……', '顯微鏡高度 / cm']), ('1', ['桌面上的記號（未放玻璃）', '5.20']),
                ('2', ['放上玻璃後記號的像', '6.80']), ('3', ['玻璃頂面上的粉筆末', '10.00'])]
    else:
        rows = [('Step', ['Microscope focused on ...', 'Height / cm']), ('1', ['mark on bench (no block)', '5.20']),
                ('2', ['image of mark through block', '6.80']), ('3', ['chalk dust on top of block', '10.00'])]
    b = PIC
    ws = [1.1, 5.4, 2.6]
    rh = 0.62
    W = sum(ws)
    b += r'\draw (0,0) rectangle (%.2f,%.2f);' % (W, -rh * 4)
    for r in range(1, 4):
        b += r'\draw (0,%.2f) -- (%.2f,%.2f);' % (-r * rh, W, -r * rh)
    b += r'\draw (%.2f,0) -- (%.2f,%.2f) (%.2f,0) -- (%.2f,%.2f);' % (ws[0], ws[0], -4 * rh, ws[0] + ws[1], ws[0] + ws[1], -4 * rh)
    for r, (a, (c1, c2)) in enumerate(rows):
        y = -(r + 0.5) * rh
        b += r'\node at (%.2f,%.2f) {%s}; \node at (%.2f,%.2f) {%s}; \node at (%.2f,%.2f) {%s};' % (
            ws[0] / 2, y, a, ws[0] + ws[1] / 2, y, c1, ws[0] + ws[1] + ws[2] / 2, y, c2)
    return b + END


Q.append(mc(T, 2,
    r'學生用移動顯微鏡量度一塊玻璃的折射率。顯微鏡只可上下移動，下表記錄了三次對焦時顯微鏡的高度讀數。玻璃的折射率是多少？',
    r'A student uses a travelling microscope to measure the refractive index of a glass block. The microscope can only move vertically. The table shows the height readings of the microscope in three focusing steps. What is the refractive index of the glass?',
    sf(n), [sf(real / (R2 - R1)), sf(appd / real), sf(R3 / R2)],
    r'實深 $=10.00-5.20=4.80$ cm，視深 $=10.00-6.80=3.20$ cm，$n=\dfrac{4.80}{3.20}=%s$。%s 是用了像被提高的距離 1.60 cm 作分母；%s 是把比例倒轉；%s 是直接把讀數相除，沒有先求距離。' % (sf(n), sf(real / (R2 - R1)), sf(appd / real), sf(R3 / R2)),
    r'Real depth $=10.00-5.20=4.80$ cm, apparent depth $=10.00-6.80=3.20$ cm, $n=\dfrac{4.80}{3.20}=%s$. %s divides by the displacement 1.60 cm; %s inverts the ratio; %s divides the readings directly without finding the distances first.' % (sf(n), sf(real / (R2 - R1)), sf(appd / real), sf(R3 / R2)),
    **figs(fig_micro)))

Q.append(mc(T, 1,
    r'一名漁夫站在岸上，用魚叉刺向水中的一條魚。他應該把魚叉刺向哪裏？',
    r'A fisherman standing on the bank tries to spear a fish in the water. Where should he aim the spear?',
    ('魚的像的下方，因為魚的像比魚的實際位置高', 'Below the image of the fish, because the image is higher than the actual fish'),
    [('魚的像的上方，因為魚的像比魚的實際位置低', 'Above the image of the fish, because the image is lower than the actual fish'),
     ('正對魚的像，因為光沿直線傳播', 'Directly at the image of the fish, because light travels in straight lines'),
     ('正對魚的像，因為魚的像是實像', 'Directly at the image of the fish, because the image is a real image')],
    r'來自魚的光離開水面時偏離法線，漁夫把光線向後延長，看到的是較高位置的虛像，所以要刺向像的下方。光在水面折射，並非一直沿直線傳播；魚的像是虛像。',
    r'Light from the fish bends away from the normal as it leaves the water. The fisherman traces the rays back and sees a virtual image higher than the fish, so he should aim below the image. Light does not travel in a straight line across the surface, and the image is virtual.'))

side, a1, a2 = 12.0, 3.0, 5.0
n = side / (a1 + a2)
Q.append(mc(T, 3,
    r'一個邊長 12.0 cm 的玻璃立方體內有一個小氣泡。從面 X 垂直望入，氣泡看來在面 X 下 3.0 cm；從相對的面 Y 垂直望入，氣泡看來在面 Y 下 5.0 cm。玻璃的折射率是多少？',
    r'A glass cube of side 12.0 cm contains a small air bubble. Viewed normally through face X, the bubble appears to be 3.0 cm below face X. Viewed normally through the opposite face Y, it appears to be 5.0 cm below face Y. What is the refractive index of the glass?',
    sf(n), [sf(side / a2), sf(side / a1), sf(a2 / a1)],
    r'設氣泡與 X 的實際距離為 $x$：$x=3.0n$，$12.0-x=5.0n$。相加：$12.0=8.0n$，$n=%s$。%s 和 %s 是把整個立方體的邊長當作其中一邊的實深；%s 是把兩個視深相除。' % (sf(n), sf(side / a2), sf(side / a1), sf(a2 / a1)),
    r'Let the real distance of the bubble from X be $x$: $x=3.0n$ and $12.0-x=5.0n$. Adding: $12.0=8.0n$, $n=%s$. %s and %s take the whole side of the cube as the real depth from one face; %s divides the two apparent depths.' % (sf(n), sf(side / a2), sf(side / a1), sf(a2 / a1))))

nl = 1.25
xs = [4, 8, 12, 16, 20]
ys = [3.1, 6.5, 9.5, 12.9, 16.0]
Q.append(mc(T, 2,
    r'學生把一個記號放在不同深度的某液體下，從正上方量度它的視深，並繪畫視深對實深的線圖，如下所示。液體的折射率是多少？',
    r'A student places a mark under different depths of a liquid, measures its apparent depth from directly above, and plots a graph of apparent depth against real depth as shown. What is the refractive index of the liquid?',
    sf(nl), ['0.80', '0.20', '5.00'],
    r'線的斜率 $=\dfrac{\text{視深}}{\text{實深}}=\dfrac{16.0}{20.0}=0.80=\dfrac{1}{n}$，所以 $n=\dfrac{1}{0.80}=%s$。0.80 是斜率本身；0.20 是 $1-$ 斜率；5.00 是 $\dfrac{1}{0.20}$。' % sf(nl),
    r'Slope $=\dfrac{\text{apparent depth}}{\text{real depth}}=\dfrac{16.0}{20.0}=0.80=\dfrac{1}{n}$, so $n=\dfrac{1}{0.80}=%s$. 0.80 is the slope itself; 0.20 is $1-$slope; 5.00 is $\dfrac{1}{0.20}$.' % sf(nl),
    fig_zh=graph(xs, ys, '實深 / cm', '視深 / cm', 20, 16, 1, 1, c=0.3, line=(0, 0, 20, 16), xt=4, yt=4),
    fig_en=graph(xs, ys, 'real depth / cm', 'apparent depth / cm', 20, 16, 1, 1, c=0.3, line=(0, 0, 20, 16), xt=4, yt=4)))

fa, ba = 12.0, 30.0
gap = (ba - fa) * NW
Q.append(mc(T, 3,
    r'從正上方垂直向下望，水缸中的一條魚看來在水面下 12.0 cm，缸底看來在水面下 30.0 cm。魚實際在缸底上方多高？（水的折射率 = 1.33）',
    r'Viewed vertically from directly above, a fish in a tank of water appears to be 12.0 cm below the water surface and the bottom of the tank appears to be 30.0 cm below the surface. How high above the bottom of the tank is the fish actually? (Refractive index of water = 1.33)',
    sf(gap) + ' cm', [sf(ba - fa) + ' cm', sf((ba - fa) / NW) + ' cm', sf(ba * NW) + ' cm'],
    r'實深 $=n\times$ 視深。魚的實深 $=1.33\times12.0$，缸底的實深 $=1.33\times30.0$，兩者相差 $1.33\times(30.0-12.0)=%s$ cm。%s cm 是兩個視深之差，未換算成實際距離；%s cm 是把差除以 $n$（方向錯了）；%s cm 是缸底的實際深度。' % (sf(gap), sf(ba - fa), sf((ba - fa) / NW), sf(ba * NW)),
    r'Real depth $=n\times$ apparent depth. The real depth of the fish is $1.33\times12.0$ and that of the bottom is $1.33\times30.0$, so they differ by $1.33\times(30.0-12.0)=%s$ cm. %s cm is the difference in apparent depths, not converted to a real distance; %s cm divides the difference by $n$ (the wrong way round); %s cm is the real depth of the tank.' % (sf(gap), sf(ba - fa), sf((ba - fa) / NW), sf(ba * NW))))

Q.append(mc(T, 1,
    r'一個人站在泳池中，水深至他的腰部。在池邊從上方望他，他的腿看來比實際短。下列哪一項最能解釋這現象？',
    r'A person stands in a swimming pool with water up to his waist. Seen from above at the side of the pool, his legs look shorter than they really are. Which of the following best explains this?',
    ('來自腿部的光離開水面時偏離法線，令腳看來比實際高', 'Light from the legs bends away from the normal as it leaves the water, so the feet appear higher than they really are'),
    [('來自腿部的光離開水面時向法線偏折，令腳看來比實際高', 'Light from the legs bends towards the normal as it leaves the water, so the feet appear higher than they really are'),
     ('來自腿部的光在水面發生全內反射', 'Light from the legs undergoes total internal reflection at the water surface'),
     ('光在水中的速率比在空氣中的大', 'Light travels faster in water than in air')],
    r'光由水（光密）進入空氣（光疏），速率增加並偏離法線；觀察者沿折射光線向後延長，看到腳的像比腳高，所以腿看來較短。若發生全內反射，便完全看不到腿。',
    r'Light passes from water (denser) to air (less dense); it speeds up and bends away from the normal. The observer traces the rays back and sees the image of the feet above the feet, so the legs look shorter. If total internal reflection occurred, the legs could not be seen at all.'))

hw_, hx = 12.0, 13.5
nx = hx * NW / hw_
Q.append(mc(T, 2,
    r'兩個相同的杯，一個盛有深 12.0 cm 的水（折射率 1.33），另一個盛有深 13.5 cm 的液體 X。從正上方望，兩個杯底的硬幣看來在液面下相同深度。液體 X 的折射率是多少？',
    r'Two identical cups contain water 12.0 cm deep (refractive index 1.33) and liquid X 13.5 cm deep respectively. Viewed from directly above, the coins at the bottoms of the two cups appear to be at the same depth below the liquid surfaces. What is the refractive index of liquid X?',
    sf(nx), [sf(hx / hw_), sf(hw_ * NW / hx), sf(NW ** 2)],
    r'視深相同：$\dfrac{12.0}{1.33}=\dfrac{13.5}{n_X}$，$n_X=\dfrac{13.5\times1.33}{12.0}=%s$。%s 只是兩個深度之比；%s 把比例倒轉；%s 是 $1.33^2$，沒有用深度數據。' % (sf(nx), sf(hx / hw_), sf(hw_ * NW / hx), sf(NW ** 2)),
    r'Equal apparent depths: $\dfrac{12.0}{1.33}=\dfrac{13.5}{n_X}$, $n_X=\dfrac{13.5\times1.33}{12.0}=%s$. %s is only the ratio of the depths; %s inverts the ratio; %s is $1.33^2$ and does not use the depth data.' % (sf(nx), sf(hx / hw_), sf(hw_ * NW / hx), sf(NW ** 2))))


# ---------- SQ ----------
def fig_two_rays(L, h_lab):
    """缸底小石 O 發出兩條光線，在水面折射後進入眼睛（按 n = 1.33 計算方向）。"""
    Hd = 2.4
    b = PIC
    b += r'\fill[gray!12] (-1.4,%.3f) rectangle (4.2,0);' % (-Hd)
    b += r'\draw[thick] (-1.4,0.9) -- (-1.4,%.3f) -- (4.2,%.3f) -- (4.2,0.9);' % (-Hd, -Hd)
    b += r'\draw (-1.4,0) -- (4.2,0);'
    b += r'\node[below right] at (-1.4,0) {%s};' % WL[L]
    O = (0, -Hd)
    ends = []
    for xa in (0.75, 1.15):
        th = atand(xa / Hd)
        r = snell(NW, th, 1.0)
        L2 = 2.3
        e = (xa + L2 * sind(r), L2 * cosd(r))
        b += ray(O[0], O[1], xa, 0) + ray(xa, 0, *e)
        ends.append(e)
    b += dot(O, 'O', 'above left')
    ex = (ends[0][0] + ends[1][0]) / 2 + 0.25
    ey = (ends[0][1] + ends[1][1]) / 2 + 0.35
    b += eye(ex, ey, rot=270 - 32)
    b += dimv(-0.75, -Hd, 0, h_lab, 'right')
    return b + END


hr = 36.0
appd = hr / NW
Q.append(sq(T, 1,
    r'一顆小石 O 在水缸缸底，水深 36 cm。圖中顯示由 O 發出的兩條光線在水面折射後進入觀察者的眼睛（不按比例）。水的折射率為 1.33。',
    r'A small stone O lies on the bottom of a tank of water 36 cm deep. The figure shows two rays from O refracted at the water surface into the eye of an observer (not to scale). The refractive index of water is 1.33.',
    [P(2, 3, r'描述如何在圖上找出 O 的像 I 的位置。', r'Describe how the position of the image I of O can be located on the figure.',
       r'把兩條折射光線向後延長（用虛線） \quad 1\\兩條延長線的交點便是像 I \quad 1',
       r'Produce the two refracted rays backwards (dotted lines) \quad 1\\The image I is where the two lines meet \quad 1', '1+1'),
     P(2, 3, r'若觀察者改為從正上方垂直向下望，求 O 看來在水面下多深。', r'If the observer looks vertically downwards from directly above instead, find how far below the water surface O appears to be.',
       r'視深 $=\dfrac{36}{1.33}$ \quad 1M\\$=%s$ cm \quad 1A' % sf(appd),
       r'Apparent depth $=\dfrac{36}{1.33}$ \quad 1M\\$=%s$ cm \quad 1A' % sf(appd), '1M+1A'),
     P(2, 3, r'解釋為何小石看來比實際淺。', r'Explain why the stone appears to be shallower than it really is.',
       r'來自 O 的光由水進入空氣時偏離法線 \quad 1\\眼睛把進入眼睛的光線沿直線向後延長，光線好像來自 O 上方的一點，所以 O 看來較淺 \quad 1',
       r'Light from O bends away from the normal when it passes from water into air \quad 1\\The eye traces the rays back in straight lines, so they seem to come from a point above O; O looks shallower \quad 1', '1+1')],
    **figs(fig_two_rays, '36 cm')))


def fig_beaker(L, tw_lab, tg_lab):
    lab = {'zh': ('水', '玻璃'), 'en': ('water', 'glass')}[L]
    b = PIC
    b += r'\fill[gray!10] (0,0.7) rectangle (4.0,3.4); \fill[gray!32] (0,0) rectangle (4.0,0.7);'
    b += r'\draw[very thick] (0,4.0) -- (0,0) -- (4.0,0) -- (4.0,4.0);'
    b += r'\draw (0,0.7) -- (4.0,0.7) (0,3.4) -- (4.0,3.4);'
    b += r'\node at (3.2,2.0) {%s}; \node at (3.2,0.35) {%s};' % lab
    b += r'\draw[thick] (1.85,0.05) -- (2.15,0.05) (2.0,-0.1) -- (2.0,0.2); \node[below] at (2.0,-0.1) {X};'
    b += eye(2.0, 4.55, rot=-90)
    b += dimv(-0.5, 0.7, 3.4, tw_lab, 'left') + dimv(-0.5, 0, 0.7, tg_lab, 'left')
    b += r'\draw[gray] (-0.65,0) -- (0,0) (-0.65,0.7) -- (0,0.7) (-0.65,3.4) -- (0,3.4);'
    return b + END


tw, tg, ng, no = 9.0, 3.0, 1.50, 1.47
a1 = tw / NW + tg / ng
a2 = tw / no + tg / ng
Q.append(sq(T, 2,
    r'一塊厚 3.0 cm 的玻璃（折射率 1.50）平放在燒杯底部，壓着杯底的記號 X。玻璃上方注入 9.0 cm 深的水（折射率 1.33），如圖所示。觀察者從正上方垂直向下望。',
    r'A glass block 3.0 cm thick (refractive index 1.50) lies flat on the bottom of a beaker, covering a mark X on the bottom. Water (refractive index 1.33) is poured on top of the block to a depth of 9.0 cm, as shown. An observer looks vertically downwards from directly above.',
    [P(2, 3, r'求 X 看來在水面下多深。', r'Find how far below the water surface X appears to be.',
       r'視深 $=\dfrac{9.0}{1.33}+\dfrac{3.0}{1.50}$ \quad 1M\\$=%s$ cm \quad 1A' % sf(a1),
       r'Apparent depth $=\dfrac{9.0}{1.33}+\dfrac{3.0}{1.50}$ \quad 1M\\$=%s$ cm \quad 1A' % sf(a1), '1M+1A'),
     P(1, 2, r'X 的像比 X 高多少？', r'How much higher than X is the image of X?',
       r'$12.0-%s=%s$ cm \quad 1A' % (sf(a1), sf(12 - a1)), r'$12.0-%s=%s$ cm \quad 1A' % (sf(a1), sf(12 - a1)), '1A'),
     P(3, 4, r'把水換成同樣深度的油（折射率 1.47）。X 的像會升高還是降低？計算新的視深以支持你的答案。',
       r'The water is replaced by the same depth of oil (refractive index 1.47). Will the image of X rise or fall? Calculate the new apparent depth to support your answer.',
       r'新視深 $=\dfrac{9.0}{1.47}+\dfrac{3.0}{1.50}$ \quad 1M\\$=%s$ cm \quad 1A\\比原來的 %s cm 小，所以像升高（較接近液面） \quad 1' % (sf(a2), sf(a1)),
       r'New apparent depth $=\dfrac{9.0}{1.47}+\dfrac{3.0}{1.50}$ \quad 1M\\$=%s$ cm \quad 1A\\This is less than %s cm, so the image rises (closer to the surface) \quad 1' % (sf(a2), sf(a1)), '1M+1A+1')],
    **figs(fig_beaker, '9.0 cm', '3.0 cm')))

reals = [8.0, 12.0, 16.0, 20.0]
apps = [6.0, 9.1, 12.0, 15.1]
ratios = [r_ / a_ for r_, a_ in zip(reals, apps)]
nm = sum(ratios) / 4
Q.append(sq(T, 2,
    r'學生用「無視差法」量度水的折射率。她把物體針 O 放在一個高燒杯的杯底，從正上方垂直向下望，並在燒杯旁上下移動一枝搜索針，直至搜索針與 O 的像之間沒有視差，然後量度水面至搜索針的距離（視深）。她改變水深，結果如下表所示。',
    r'A student uses the no-parallax method to measure the refractive index of water. She places an object pin O at the bottom of a tall beaker, looks vertically downwards from directly above, and moves a search pin up and down beside the beaker until there is no parallax between the search pin and the image of O. She then measures the distance from the water surface to the search pin (the apparent depth). She repeats with different water depths. The results are shown in the table.',
    [P(2, 3, r'「搜索針與 O 的像之間沒有視差」是甚麼意思？為何這樣便可找出像的位置？',
       r'What is meant by "no parallax between the search pin and the image of O"? Why does this locate the position of the image?',
       r'眼睛左右移動時，搜索針與像一起移動、不會分開 \quad 1\\表示兩者在同一位置（同一深度），所以搜索針標示了像的位置 \quad 1',
       r'When the eye moves from side to side, the search pin and the image move together and do not separate \quad 1\\So they are at the same position (same depth), and the search pin marks the position of the image \quad 1', '1+1'),
     P(2, 3, r'利用表中的數據，求水的折射率。', r'Use the data in the table to find the refractive index of water.',
       r'每組 $n=\dfrac{\text{實深}}{\text{視深}}$：%s \quad 1M\\平均值 $n=%s$ \quad 1A' % ('、'.join(sf(x) for x in ratios), sf(nm)),
       r'For each set, $n=\dfrac{\text{real depth}}{\text{apparent depth}}$: %s \quad 1M\\Mean $n=%s$ \quad 1A' % (', '.join(sf(x) for x in ratios), sf(nm)), '1M+1A'),
     P(1, 2, r'寫出一項提高實驗準確度的預防措施。', r'State one precaution to improve the accuracy of the experiment.',
       r'眼睛要在 O 的正上方垂直向下望（或：用較深的水／高而窄的燒杯／量度時視線與尺垂直）\quad 1',
       r'Look vertically downwards with the eye directly above O (or: use deeper water / a tall narrow beaker / read the ruler with the line of sight perpendicular to it) \quad 1', '1')],
    fig_zh=table([('實深 / cm', [sf(x, 2) if x < 10 else sf(x) for x in reals]), ('視深 / cm', [sf(x, 2) if x < 10 else sf(x) for x in apps])], hw=2.2, cw=1.3),
    fig_en=table([('real depth / cm', [sf(x, 2) if x < 10 else sf(x) for x in reals]), ('apparent depth / cm', [sf(x, 2) if x < 10 else sf(x) for x in apps])], hw=3.4, cw=1.3)))


def fig_bird(L, hb_lab, hf_lab):
    lab = {'zh': ('翠鳥', '魚', '水', '空氣'), 'en': ('kingfisher', 'fish', 'water', 'air')}[L]
    b = PIC
    b += r'\fill[gray!12] (-1.6,-1.8) rectangle (2.6,0); \draw[thick] (-1.6,0) -- (2.6,0);'
    b += r'\node[below left] at (2.6,0) {%s}; \node[above left] at (2.6,0) {%s};' % (lab[2], lab[3])
    b += dot((0, 2.0), lab[0], 'right') + dot((0, -1.5), lab[1], 'right')
    b += r'\draw[dashed,gray] (0,-1.5) -- (0,2.0);'
    b += dimv(-0.6, 0, 2.0, hb_lab, 'left') + dimv(-0.6, -1.5, 0, hf_lab, 'left')
    b += r'\draw[gray] (-0.75,2.0) -- (0,2.0) (-0.75,-1.5) -- (0,-1.5);'
    return b + END


hb, hf = 0.60, 0.45
fa = hf / NW
ba = hb * NW
Q.append(sq(T, 2,
    r'一隻翠鳥在水面上方 0.60 m，牠正下方有一條魚在水面下 0.45 m，如圖所示。兩者都垂直地看着對方。水的折射率為 1.33。',
    r'A kingfisher is 0.60 m above a water surface. A fish is 0.45 m below the surface, directly below the kingfisher, as shown. Each looks vertically at the other. The refractive index of water is 1.33.',
    [P(2, 3, r'對翠鳥來說，魚看來在水面下多深？', r'To the kingfisher, how far below the water surface does the fish appear to be?',
       r'$\dfrac{0.45}{1.33}$ \quad 1M\\$=%s$ m \quad 1A' % sf(fa), r'$\dfrac{0.45}{1.33}$ \quad 1M\\$=%s$ m \quad 1A' % sf(fa), '1M+1A'),
     P(2, 3, r'對魚來說，翠鳥看來在水面上多高？', r'To the fish, how high above the water surface does the kingfisher appear to be?',
       r'$1.33\times0.60$ \quad 1M\\$=%s$ m \quad 1A' % sf(ba), r'$1.33\times0.60$ \quad 1M\\$=%s$ m \quad 1A' % sf(ba), '1M+1A'),
     P(2, 3, r'翠鳥和魚各自估計兩者之間的距離是多少？兩個估計是否相同？',
       r'What does each of them estimate the distance between them to be? Are the two estimates the same?',
       r'翠鳥：$0.60+%s=%s$ m；魚：$%s+0.45=%s$ m \quad 1A\\不相同（魚估計的距離較大） \quad 1' % (sf(fa), sf(hb + fa), sf(ba), sf(ba + hf)),
       r'Kingfisher: $0.60+%s=%s$ m; fish: $%s+0.45=%s$ m \quad 1A\\Not the same (the fish estimates a larger distance) \quad 1' % (sf(fa), sf(hb + fa), sf(ba), sf(ba + hf)), '1A+1')],
    **figs(fig_bird, '0.60 m', '0.45 m')))

h, x = 1.20, 0.50
th = atand(x / h)
r = snell(NW, th, 1.0)
yi = x / tand(r)
Q.append(sq(T, 3,
    r'物體 O 在水面下 1.20 m。由 O 發出的一條光線射到水面上的 A 點，A 與 O 的水平距離為 0.50 m。折射光線向後延長，與通過 O 的垂直線相交於 I，如圖所示（不按比例）。水的折射率為 1.33。',
    r'An object O is 1.20 m below a water surface. A ray from O strikes the surface at point A, which is 0.50 m horizontally from O. The refracted ray is produced backwards and meets the vertical line through O at I, as shown (not to scale). The refractive index of water is 1.33.',
    [P(1, 2, r'求光線在 A 點的入射角。', r'Find the angle of incidence of the ray at A.',
       r'$\tan i=\dfrac{0.50}{1.20}$，$i=%s$ \quad 1A' % dg(th), r'$\tan i=\dfrac{0.50}{1.20}$, $i=%s$ \quad 1A' % dg(th), '1A'),
     P(2, 3, r'求折射角。', r'Find the angle of refraction.',
       r'$\sin r=1.33\sin%s$ \quad 1M\\$r=%s$ \quad 1A' % (dg(th), dg(r)), r'$\sin r=1.33\sin%s$ \quad 1M\\$r=%s$ \quad 1A' % (dg(th), dg(r)), '1M+1A'),
     P(2, 3, r'求 I 在水面下的深度。', r'Find the depth of I below the water surface.',
       r'深度 $=\dfrac{0.50}{\tan%s}$ \quad 1M\\$=%s$ m \quad 1A' % (dg(r), sf(yi)), r'Depth $=\dfrac{0.50}{\tan%s}$ \quad 1M\\$=%s$ m \quad 1A' % (dg(r), sf(yi)), '1M+1A'),
     P(1, 2, r'用「視深 $=\dfrac{\text{實深}}{n}$」計算會得到 %s m。解釋為何 (c) 的答案與此不同。' % sf(h / NW),
       r'Using "apparent depth $=\dfrac{\text{real depth}}{n}$" gives %s m. Explain why the answer to (c) is different from this.' % sf(h / NW),
       r'該公式只適用於垂直（近法線）觀察；斜望時入射角較大，像比垂直觀察時更淺 \quad 1',
       r'The formula only applies to vertical (near-normal) viewing; when viewed obliquely the angle is large and the image is even shallower \quad 1', '1')],
    **figs(fig_oblique, '1.20 m', '0.50 m', h, x, NW)))


def fig_cube(L, side_lab):
    b = PIC
    b += r'\fill[gray!15] (0,0) rectangle (3.2,3.2); \draw[thick] (0,0) rectangle (3.2,3.2);'
    b += r'\draw (1.6,%.3f) circle (0.09);' % (3.2 - 3.2 * 4.0 / 10.4)
    b += r'\node[right] at (1.7,%.3f) {%s};' % (3.2 - 3.2 * 4.0 / 10.4, {'zh': '氣泡', 'en': 'bubble'}[L])
    b += r'\node[left] at (0,3.0) {X}; \node[left] at (0,0.2) {Y};'
    b += eye(1.6, 3.85, rot=-90) + eye(1.6, -0.65, rot=90)
    b += dimh(0, 3.2, -1.25, side_lab, 'below')
    b += r'\draw[gray] (0,-1.4) -- (0,-0.05) (3.2,-1.4) -- (3.2,-0.05);'
    return b + END


side, a1, a2 = 10.4, 2.5, 4.0
n = side / (a1 + a2)
x = a1 * n
Q.append(sq(T, 2,
    r'一個邊長 10.4 cm 的玻璃立方體內有一個小氣泡。從頂面 X 垂直望入，氣泡看來在 X 下 2.5 cm；從底面 Y 垂直望入，氣泡看來在 Y 上 4.0 cm，如圖所示。',
    r'A glass cube of side 10.4 cm contains a small air bubble. Viewed normally through the top face X, the bubble appears to be 2.5 cm below X. Viewed normally through the bottom face Y, it appears to be 4.0 cm above Y, as shown.',
    [P(3, 4, r'求玻璃的折射率。', r'Find the refractive index of the glass.',
       r'設氣泡與 X 的實際距離為 $x$：$x=2.5n$ \quad 1M\\$10.4-x=4.0n$ \quad 1M\\$10.4=6.5n$，$n=%s$ \quad 1A' % sf(n),
       r'Let the real distance of the bubble from X be $x$: $x=2.5n$ \quad 1M\\$10.4-x=4.0n$ \quad 1M\\$10.4=6.5n$, $n=%s$ \quad 1A' % sf(n), '2M+1A'),
     P(1, 2, r'求氣泡與 X 的實際距離。', r'Find the actual distance of the bubble from X.',
       r'$x=2.5\times%s=%s$ cm \quad 1A' % (sf(n), sf(x)), r'$x=2.5\times%s=%s$ cm \quad 1A' % (sf(n), sf(x)), '1A')],
    **figs(fig_cube, '10.4 cm')))

real, appd = 2.4, 1.8
n = real / appd
Q.append(sq(T, 1,
    r'泳池池邊的標示寫着「水深 2.4 m」。一名小童站在池邊從正上方望下去，估計池水只有 1.8 m 深。',
    r'A sign at the side of a swimming pool says "Water depth 2.4 m". A child standing at the edge looks down from directly above and estimates the water to be only 1.8 m deep.',
    [P(2, 3, r'根據這些數據，求水的折射率。', r'From these data, find the refractive index of water.',
       r'$n=\dfrac{2.4}{1.8}$ \quad 1M\\$=%s$ \quad 1A' % sf(n), r'$n=\dfrac{2.4}{1.8}$ \quad 1M\\$=%s$ \quad 1A' % sf(n), '1M+1A'),
     P(1, 2, r'解釋為何池邊要有水深標示。', r'Explain why there should be water-depth signs at the side of the pool.',
       r'池水看來比實際淺，泳客可能低估水深而發生危險（例如不懂游泳的人走入深水區）\quad 1',
       r'The pool looks shallower than it really is, so swimmers may underestimate the depth and be in danger (e.g. non-swimmers walking into deep water) \quad 1', '1'),
     P(1, 2, r'若小童改為從池邊斜望遠處的池底，池底看來比 1.8 m 深還是淺？', r'If the child instead looks obliquely at a distant part of the bottom, does the bottom appear deeper or shallower than 1.8 m?',
       r'更淺 \quad 1', r'Shallower \quad 1', '1')]))

ng = 1.52
ts = [2.0, 4.0, 6.0, 8.0]
ss = [0.68, 1.37, 2.05, 2.74]
k = sum(s_ for s_ in ss) / sum(ts)
nn = 1 / (1 - k)
Q.append(sq(T, 3,
    r'學生把不同厚度 $t$ 的同一種玻璃平放在紙上的一點上，從正上方垂直向下望，量度該點的像被提高的距離 $s$，結果如下表所示。',
    r'A student places slabs of the same glass with different thicknesses $t$ flat on a dot on a piece of paper. Looking vertically downwards from directly above, she measures the distance $s$ by which the image of the dot is raised. The results are shown in the table.',
    [P(2, 3, r'玻璃的折射率為 $n$。證明 $s=t\left(1-\dfrac{1}{n}\right)$。', r'The refractive index of the glass is $n$. Show that $s=t\left(1-\dfrac{1}{n}\right)$.',
       r'視深 $=\dfrac{t}{n}$ \quad 1\\$s=t-\dfrac{t}{n}=t\left(1-\dfrac{1}{n}\right)$ \quad 1',
       r'Apparent depth $=\dfrac{t}{n}$ \quad 1\\$s=t-\dfrac{t}{n}=t\left(1-\dfrac{1}{n}\right)$ \quad 1', '1+1'),
     P(3, 4, r'利用表中的數據，求 $n$。', r'Use the data in the table to find $n$.',
       r'$\dfrac{s}{t}$ 約為 %s（各組 %s）\quad 1M\\$1-\dfrac{1}{n}=%s$ \quad 1M\\$n=%s$ \quad 1A' % (sf(k), '、'.join(sf(a_ / b_) for a_, b_ in zip(ss, ts)), sf(k), sf(nn)),
       r'$\dfrac{s}{t}$ is about %s (sets: %s) \quad 1M\\$1-\dfrac{1}{n}=%s$ \quad 1M\\$n=%s$ \quad 1A' % (sf(k), ', '.join(sf(a_ / b_) for a_, b_ in zip(ss, ts)), sf(k), sf(nn)), '2M+1A'),
     P(1, 2, r'預測用 10.0 cm 厚的同一種玻璃時，$s$ 是多少。', r'Predict $s$ for a slab of the same glass 10.0 cm thick.',
       r'$s=10.0\times%s=%s$ cm \quad 1A' % (sf(k), sf(10 * k)), r'$s=10.0\times%s=%s$ cm \quad 1A' % (sf(k), sf(10 * k)), '1A')],
    fig=table([(r'$t$ / cm', [sf(x, 2) for x in ts]), (r'$s$ / cm', ['%.2f' % x for x in ss])], hw=1.6, cw=1.3)))


def fig_aqua(L, dx_lab, dy_lab):
    lab = {'zh': ('前玻璃壁', '魚', '觀察者 A', '觀察者 B'), 'en': ('front wall', 'fish', 'observer A', 'observer B')}[L]
    b = PIC
    b += r'\fill[gray!12] (0,0) rectangle (5.0,2.8); \draw[very thick] (0,3.3) -- (0,0) -- (5.0,0) -- (5.0,3.3);'
    b += r'\draw (0,2.8) -- (5.0,2.8);'
    fx, fy = 3.0, 1.2
    b += dot((fx, fy), lab[1], 'below right')
    b += r'\draw[dashed,gray] (0,%.2f) -- (%.2f,%.2f) (%.2f,2.8) -- (%.2f,%.2f);' % (fy, fx, fy, fx, fx, fy)
    b += dimh(0, fx, 0.55, dx_lab, 'below') + r'\draw[gray] (0,0.4) -- (0,0.7) (%.2f,0.4) -- (%.2f,%.2f);' % (fx, fx, fy)
    b += dimv(3.55, fy, 2.8, dy_lab, 'right') + r'\draw[gray] (%.2f,%.2f) -- (3.7,%.2f);' % (fx, fy, fy)
    b += eye(-0.65, fy, rot=0) + r'\node[left] at (-0.95,%.2f) {%s};' % (fy, lab[2])
    b += eye(fx, 3.75, rot=-90) + r'\node[right] at (%.2f,3.85) {%s};' % (fx + 0.3, lab[3])
    b += r'\node[below] at (0,0) {%s};' % lab[0]
    return b + END


dx_, dy_ = 30.0, 18.0
Q.append(sq(T, 2,
    r'一條魚靜止在魚缸內，牠在前玻璃壁後 30.0 cm、水面下 18.0 cm，如圖所示（玻璃壁很薄，影響可略去不計）。觀察者 A 隔着前玻璃壁垂直望向魚，觀察者 B 從水面正上方垂直向下望。水的折射率為 1.33。',
    r'A fish stays still in an aquarium. It is 30.0 cm behind the front glass wall and 18.0 cm below the water surface, as shown (the glass wall is very thin and its effect can be ignored). Observer A looks at the fish normally through the front wall, and observer B looks vertically downwards from above the water surface. The refractive index of water is 1.33.',
    [P(2, 3, r'對 A 來說，魚看來在前玻璃壁後多遠？', r'To A, how far behind the front wall does the fish appear to be?',
       r'$\dfrac{30.0}{1.33}$ \quad 1M\\$=%s$ cm \quad 1A' % sf(dx_ / NW), r'$\dfrac{30.0}{1.33}$ \quad 1M\\$=%s$ cm \quad 1A' % sf(dx_ / NW), '1M+1A'),
     P(2, 3, r'對 B 來說，魚看來在水面下多深？', r'To B, how far below the water surface does the fish appear to be?',
       r'$\dfrac{18.0}{1.33}$ \quad 1M\\$=%s$ cm \quad 1A' % sf(dy_ / NW), r'$\dfrac{18.0}{1.33}$ \quad 1M\\$=%s$ cm \quad 1A' % sf(dy_ / NW), '1M+1A'),
     P(1, 2, r'只有一條魚，為何 A 和 B 看到魚在不同位置？', r'There is only one fish. Why do A and B see the fish at different positions?',
       r'像由經過不同界面（前壁／水面）折射的光形成，像位於通過魚、垂直於各自界面的直線上，所以位置不同 \quad 1',
       r'The images are formed by light refracted at different surfaces (front wall / water surface); each image lies on the line through the fish normal to that surface, so the positions differ \quad 1', '1')],
    **figs(fig_aqua, '30.0 cm', '18.0 cm')))

hl = 15.0
liq = [('水', 'water', 1.33), ('乙醇', 'ethanol', 1.36), ('甘油', 'glycerol', 1.47)]
ap = [hl / x[2] for x in liq]
Q.append(sq(T, 1,
    r'學生把一枚硬幣放在燒杯杯底，分別注入 15.0 cm 深的三種液體，從正上方垂直向下望，記錄硬幣的視深。下表列出液體的折射率。',
    r'A student puts a coin at the bottom of a beaker and in turn fills it to a depth of 15.0 cm with three different liquids. She views the coin vertically from directly above and records its apparent depth. The table lists the refractive indices of the liquids.',
    [P(2, 3, r'計算硬幣在每種液體中的視深。', r'Calculate the apparent depth of the coin in each liquid.',
       r'視深 $=\dfrac{15.0}{n}$ \quad 1M\\水 %s cm、乙醇 %s cm、甘油 %s cm \quad 1A' % tuple(sf(x) for x in ap),
       r'Apparent depth $=\dfrac{15.0}{n}$ \quad 1M\\water %s cm, ethanol %s cm, glycerol %s cm \quad 1A' % tuple(sf(x) for x in ap), '1M+1A'),
     P(2, 3, r'在哪一種液體中，硬幣看來最接近液面？解釋你的答案。', r'In which liquid does the coin appear closest to the surface? Explain your answer.',
       r'甘油 \quad 1\\甘油的折射率最大，光離開液面時偏折最多，視深最小 \quad 1',
       r'Glycerol \quad 1\\It has the largest refractive index, so light bends the most on leaving it and the apparent depth is the smallest \quad 1', '1+1'),
     P(1, 2, r'若學生把眼睛升高（仍然垂直向下望），視深會否改變？', r'If the student raises her eye (still looking vertically downwards), will the apparent depth change?',
       r'不會改變 \quad 1', r'No, it will not change \quad 1', '1')],
    fig_zh=table([('液體', [x[0] for x in liq]), ('折射率', ['%.2f' % x[2] for x in liq])], hw=1.8, cw=1.5),
    fig_en=table([('liquid', [x[1] for x in liq]), ('refractive index', ['%.2f' % x[2] for x in liq])], hw=3.0, cw=1.6)))


# ---------- S ----------
t, ng = 4.5, 1.50
Q.append(s(T, 1, 2, 3,
    r'一個玻璃紙鎮厚 4.5 cm，折射率為 1.50，底部嵌有一朵乾花。從正上方垂直向下望，乾花看來在紙鎮頂面下多深？',
    r'A glass paperweight is 4.5 cm thick with a dried flower embedded at its bottom. The refractive index of the glass is 1.50. Viewed vertically from directly above, how far below the top surface does the flower appear to be?',
    r'視深 $=\dfrac{4.5}{1.50}$ \quad 1M\\$=%s$ cm \quad 1A' % sf(t / ng, 2),
    r'Apparent depth $=\dfrac{4.5}{1.50}$ \quad 1M\\$=%s$ cm \quad 1A' % sf(t / ng, 2)))

real, appd = 18.0, 12.4
Q.append(s(T, 1, 2, 3,
    r'缸底的一個記號在某液體液面下 18.0 cm。從正上方垂直向下望，記號看來在液面下 12.4 cm。求液體的折射率。',
    r'A mark on the bottom of a tank is 18.0 cm below the surface of a liquid. Viewed vertically from directly above, the mark appears to be 12.4 cm below the surface. Find the refractive index of the liquid.',
    r'$n=\dfrac{\text{實深}}{\text{視深}}=\dfrac{18.0}{12.4}$ \quad 1M\\$=%s$ \quad 1A' % sf(real / appd),
    r'$n=\dfrac{\text{real depth}}{\text{apparent depth}}=\dfrac{18.0}{12.4}$ \quad 1M\\$=%s$ \quad 1A' % sf(real / appd)))

t1, t2, n2 = 10.0, 6.0, 1.60
a_ = t1 / NW + t2 / n2
Q.append(s(T, 2, 2, 3,
    r'一個缸內有兩層互不相溶的液體：上層是 10.0 cm 深的水（折射率 1.33），下層是 6.0 cm 深的液體 Y（折射率 1.60）。從正上方垂直向下望，缸底看來在水面下多深？',
    r'A tank contains two layers of immiscible liquids: the upper layer is 10.0 cm of water (refractive index 1.33) and the lower layer is 6.0 cm of liquid Y (refractive index 1.60). Viewed vertically from directly above, how far below the water surface does the bottom of the tank appear to be?',
    r'視深 $=\dfrac{10.0}{1.33}+\dfrac{6.0}{1.60}$ \quad 1M\\$=%s+%s=%s$ cm \quad 1A' % (sf(t1 / NW), sf(t2 / n2), sf(a_)),
    r'Apparent depth $=\dfrac{10.0}{1.33}+\dfrac{6.0}{1.60}$ \quad 1M\\$=%s+%s=%s$ cm \quad 1A' % (sf(t1 / NW), sf(t2 / n2), sf(a_))))

hb, hf = 1.20, 0.40
dd = hb * NW + hf
Q.append(s(T, 2, 2, 3,
    r'一隻鳥在水面上方 1.20 m，牠正下方有一條魚在水面下 0.40 m。魚垂直向上望鳥。對魚來說，鳥看來離牠多遠？（水的折射率 = 1.33）',
    r'A bird is 1.20 m above a water surface, and a fish is 0.40 m below the surface directly below the bird. The fish looks vertically up at the bird. To the fish, how far away does the bird appear to be? (Refractive index of water = 1.33)',
    r'鳥看來在水面上 $1.33\times1.20=%s$ m \quad 1M\\距離 $=%s+0.40=%s$ m \quad 1A' % (sf(hb * NW), sf(hb * NW), sf(dd)),
    r'The bird appears $1.33\times1.20=%s$ m above the surface \quad 1M\\Distance $=%s+0.40=%s$ m \quad 1A' % (sf(hb * NW), sf(hb * NW), sf(dd))))

ng, up = 1.60, 1.5
t = up / (1 - 1 / ng)
Q.append(s(T, 2, 2, 3,
    r'把一塊玻璃（折射率 1.60）平放在一個記號上，從正上方垂直向下望，記號看來被提高了 1.5 cm。求玻璃的厚度。',
    r'A glass block (refractive index 1.60) is placed flat on a mark. Viewed vertically from directly above, the mark appears to be raised by 1.5 cm. Find the thickness of the block.',
    r'$t-\dfrac{t}{1.60}=1.5$ \quad 1M\\$t=%s$ cm \quad 1A' % sf(t, 2),
    r'$t-\dfrac{t}{1.60}=1.5$ \quad 1M\\$t=%s$ cm \quad 1A' % sf(t, 2)))

a, d = 0.25, 0.36
dist = 2 * (a + d / NW)
Q.append(s(T, 3, 3, 4,
    r'一個水缸深 0.36 m，缸底平放一塊平面鏡。一名學生的眼睛在水面正上方 0.25 m，垂直向下望，看到自己眼睛在平面鏡中的像。求眼睛與這個像之間的視距離。（水的折射率 = 1.33）',
    r'A tank of water 0.36 m deep has a plane mirror lying flat on its bottom. A student’s eye is 0.25 m directly above the water surface. Looking vertically downwards, he sees the image of his eye in the mirror. Find the apparent distance between his eye and this image. (Refractive index of water = 1.33)',
    r'光由眼睛到鏡再回到眼睛：空氣部分 $2\times0.25=0.50$ m \quad 1M\\水的部分 $2\times0.36=0.72$ m，看來只有 $\dfrac{0.72}{1.33}=%s$ m \quad 1M\\視距離 $=0.50+%s=%s$ m \quad 1A' % (sf(2 * d / NW), sf(2 * d / NW), sf(dist)),
    r'Light goes from the eye to the mirror and back: in air $2\times0.25=0.50$ m \quad 1M\\In water $2\times0.36=0.72$ m, which appears as $\dfrac{0.72}{1.33}=%s$ m \quad 1M\\Apparent distance $=0.50+%s=%s$ m \quad 1A' % (sf(2 * d / NW), sf(2 * d / NW), sf(dist))))

h1, h2 = 12.0, 16.0
ds_ = (h2 - h1) * (1 - 1 / NW)
Q.append(s(T, 2, 2, 3,
    r'從正上方垂直向下望，杯底的硬幣的像比硬幣高出一段距離 $s$。把水深由 12.0 cm 增至 16.0 cm，$s$ 增加了多少？（水的折射率 = 1.33）',
    r'Viewed vertically from directly above, the image of a coin at the bottom of a cup is a distance $s$ above the coin. When the water depth is increased from 12.0 cm to 16.0 cm, by how much does $s$ increase? (Refractive index of water = 1.33)',
    r'$s=t\left(1-\dfrac{1}{n}\right)$，$\Delta s=4.0\times\left(1-\dfrac{1}{1.33}\right)$ \quad 1M\\$=%s$ cm \quad 1A' % sf(ds_, 2),
    r'$s=t\left(1-\dfrac{1}{n}\right)$, $\Delta s=4.0\times\left(1-\dfrac{1}{1.33}\right)$ \quad 1M\\$=%s$ cm \quad 1A' % sf(ds_, 2)))


# =====================================================================
# 全內反射條件 tir
# =====================================================================
T = 'tir'


def fig_tr(pts, p0, d0, n, n_out=1.0, upto=None, labs=(), nidx=(), ext=1.4, fill='gray!15', extra='', bg=None):
    """稜鏡光線圖：pts 為逆時針頂點。upto：只畫首 upto 個點。nidx：在第幾個事件點畫法線。"""
    Pp, ev = trace(pts, p0, d0, n, n_out, ext=ext)
    if upto:
        Pp = Pp[:upto]
    b = PIC + (bg or '') + poly(pts, fill) + rays(Pp)
    for k in nidx:
        q, ang = ev[k][0], ev[k][1]
        b += normal(q, ang, 0.8, 0.8)
    for (pt, t, pos) in labs:
        b += r'\node[%s,inner sep=2pt] at (%.3f,%.3f) {%s};' % (pos, pt[0], pt[1], t)
    return b + extra + END


def rangle(V, u1, u2, s_=0.22):
    """直角記號：頂點 V，沿單位向量 u1、u2。"""
    a = (V[0] + s_ * u1[0], V[1] + s_ * u1[1])
    c = (V[0] + s_ * u2[0], V[1] + s_ * u2[1])
    m_ = (a[0] + s_ * u2[0], a[1] + s_ * u2[1])
    return r'\draw (%.3f,%.3f) -- (%.3f,%.3f) -- (%.3f,%.3f);' % (a + m_ + c)


# ---------- MC ----------
Q.append(mc(T, 1,
    r'水和玻璃的折射率分別為 1.33 和 1.50。在下列哪些情況中，只要入射角足夠大，便可能發生全內反射？\\(1) 水中的光射向水–玻璃界面\\(2) 玻璃中的光射向玻璃–水界面\\(3) 空氣中的光射向空氣–水界面',
    r'The refractive indices of water and glass are 1.33 and 1.50 respectively. In which of the following cases could total internal reflection occur if the angle of incidence is large enough?\\(1) light in water striking a water–glass boundary\\(2) light in glass striking a glass–water boundary\\(3) light in air striking an air–water boundary',
    st('2'), [st('1'), st('12'), st('123')],
    r'全內反射只會在光由光密介質射向光疏介質時發生。只有 (2) 是由折射率較大的玻璃射向折射率較小的水。(1) 和 (3) 都是由光疏射向光密，光總會折射進入第二種介質。',
    r'Total internal reflection can only occur when light travels from an optically denser medium towards a less dense one. Only in (2) does light go from glass (larger $n$) to water (smaller $n$). In (1) and (3) light goes from less dense to denser, so it can always be refracted into the second medium.'))

Q.append(mc(T, 1,
    r'玻璃–空氣界面的臨界角為 $42^\circ$。玻璃內的一條光線以入射角 $50^\circ$ 射到玻璃–空氣界面。下列哪一項正確描述界面上的情況？',
    r'The critical angle for a glass–air boundary is $42^\circ$. A ray in the glass strikes the glass–air boundary at an angle of incidence of $50^\circ$. Which of the following correctly describes what happens at the boundary?',
    (r'光全部反射回玻璃內，反射角為 $50^\circ$', r'All the light is reflected back into the glass, with an angle of reflection of $50^\circ$'),
    [(r'光折射進入空氣，折射角為 $90^\circ$', r'The light is refracted into air with an angle of refraction of $90^\circ$'),
     ('部分光反射，部分光折射進入空氣', 'Part of the light is reflected and part is refracted into air'),
     (r'光全部反射回玻璃內，反射角為 $40^\circ$', r'All the light is reflected back into the glass, with an angle of reflection of $40^\circ$')],
    r'光由光密射向光疏，且入射角 $50^\circ$ 大於臨界角 $42^\circ$，發生全內反射，沒有折射光。反射遵守反射定律，反射角 = 入射角 = $50^\circ$。折射角 $90^\circ$ 只在入射角剛好等於臨界角時出現。',
    r'Light goes from denser to less dense and the angle of incidence ($50^\circ$) is greater than the critical angle ($42^\circ$), so total internal reflection occurs and there is no refracted ray. The law of reflection still holds: angle of reflection = angle of incidence = $50^\circ$. An angle of refraction of $90^\circ$ occurs only when the angle of incidence equals the critical angle.'))

n3 = 1.40
pts3 = [(0, 0), (3, 0), (0, 3)]
c3 = crit(n3)
r3 = snell(n3, 45, 1.0)
Q.append(mc(T, 2,
    r'圖中 ABC 是一塊置於空氣中的直角等腰稜鏡，折射率為 1.40。一條光線垂直射入 AC 面，然後射到 BC 面上的 P 點。光線在 P 點會怎樣？',
    r'In the figure, ABC is a right-angled isosceles prism in air with refractive index 1.40. A ray enters face AC normally and then strikes face BC at P. What happens to the ray at P?',
    (r'折射進入空氣，折射角約為 $%s^\circ$' % dp(r3, 0), r'It is refracted into air with an angle of refraction of about $%s^\circ$' % dp(r3, 0)),
    [('發生全內反射，然後垂直射出 AB 面', 'It undergoes total internal reflection and then leaves face AB normally'),
     (r'沿 BC 面射出（折射角為 $90^\circ$）', r'It emerges along face BC (angle of refraction $90^\circ$)'),
     ('不偏折地穿過 BC 面', 'It passes through face BC without bending')],
    r'P 點的入射角為 $45^\circ$。臨界角 $C=\sin^{-1}\dfrac{1}{1.40}=%s$，入射角小於 $C$，不會發生全內反射。$\sin r=1.40\sin45^\circ$，$r=%s$。只有當折射率大於 1.41 時，$45^\circ$ 稜鏡才會發生全內反射。' % (dg(c3), dg(r3)),
    r'The angle of incidence at P is $45^\circ$. Critical angle $C=\sin^{-1}\dfrac{1}{1.40}=%s$. The angle of incidence is less than $C$, so there is no total internal reflection. $\sin r=1.40\sin45^\circ$, $r=%s$. A $45^\circ$ prism gives total internal reflection only if its refractive index exceeds 1.41.' % (dg(c3), dg(r3)),
    fig=fig_tr(pts3, (-1.4, 1.0), (1, 0), n3, upto=3, nidx=(1,),
               labs=[((0, 0), 'A', 'below left'), ((3, 0), 'B', 'below right'), ((0, 3), 'C', 'above left'), ((2.0, 1.0), 'P', 'above right'),
                     ((2.45, 0.12), r'$45^\circ$', 'left')],
               extra=rangle((0, 0), (1, 0), (0, 1)))))

n4 = 1.52
pts4 = [(0, 0), (3, 0), (1.5, 1.5 * 3 ** 0.5)]
_, ev4 = trace(pts4, (1.0, -1.2), (0, 1), n4)
assert ev4[1][3] == 'tir' and abs(ev4[2][2]) < 1e-6
Q.append(mc(T, 2,
    r'圖中 ABC 是一塊置於空氣中的等邊玻璃稜鏡，折射率為 1.52。一條光線垂直射入 AB 面，然後射到 AC 面。光線最終怎樣離開稜鏡？',
    r'In the figure, ABC is an equilateral glass prism in air with refractive index 1.52. A ray enters face AB normally and then strikes face AC. How does the ray finally leave the prism?',
    ('在 AC 面全內反射，然後垂直穿出 BC 面', 'It is totally internally reflected at AC and then leaves face BC normally'),
    [('在 AC 面折射，沿 AC 面射出', 'It is refracted at AC and emerges along face AC'),
     ('在 AC 面折射進入空氣，偏離法線', 'It is refracted into air at AC, bending away from the normal'),
     ('在 AC 面和 BC 面都全內反射，然後由 AB 面射出', 'It is totally internally reflected at both AC and BC and then leaves through AB')],
    r'臨界角 $C=\sin^{-1}\dfrac{1}{1.52}=%s$。光線在 AC 面的入射角為 $60^\circ>C$，發生全內反射。由幾何可知反射光線垂直於 BC 面，所以在 BC 面的入射角為 $0^\circ$，光線不偏折地射出。' % dg(crit(n4)),
    r'Critical angle $C=\sin^{-1}\dfrac{1}{1.52}=%s$. The angle of incidence at AC is $60^\circ>C$, so total internal reflection occurs. By geometry the reflected ray is perpendicular to BC, so its angle of incidence at BC is $0^\circ$ and it leaves without bending.' % dg(crit(n4)),
    fig=fig_tr(pts4, (1.0, -1.2), (0, 1), n4, upto=3, nidx=(1,),
               labs=[((0, 0), 'A', 'below left'), ((3, 0), 'B', 'below right'), ((1.5, 2.598), 'C', 'above')],
               extra=arc((0, 0), 0, 60, 0.45, r'$60^\circ$', 0.8) + arc((3, 0), 120, 180, 0.45, r'$60^\circ$', 0.8))))

D_ = 3.0
cw_ = crit(NW)
hh = (D_ / 2) / tand(cw_)
Q.append(mc(T, 2,
    r'一盞細小的燈放在水池的池底。從水面上方望，燈光只能從水面上一個直徑 3.0 m 的圓形範圍射出。池水有多深？（水的折射率 = 1.33）',
    r'A small lamp is placed on the bottom of a pool. Seen from above, light from the lamp emerges only through a circular region of diameter 3.0 m on the water surface. How deep is the water? (Refractive index of water = 1.33)',
    sf(hh) + ' m', [sf(1.5 * tand(cw_)) + ' m', sf(3.0 / tand(cw_)) + ' m', sf(1.5 * sind(cw_)) + ' m'],
    r'在圓形範圍邊緣，入射角等於臨界角 $C=\sin^{-1}\dfrac{1}{1.33}=%s$。半徑 $=1.5$ m，$\tan C=\dfrac{1.5}{h}$，$h=\dfrac{1.5}{\tan%s}=%s$ m。%s m 是把 $\tan C$ 乘錯了位置；%s m 用了直徑而不是半徑；%s m 用了 $\sin C$。' % (dg(cw_), dg(cw_), sf(hh), sf(1.5 * tand(cw_)), sf(3.0 / tand(cw_)), sf(1.5 * sind(cw_))),
    r'At the edge of the circle the angle of incidence equals the critical angle $C=\sin^{-1}\dfrac{1}{1.33}=%s$. Radius $=1.5$ m, $\tan C=\dfrac{1.5}{h}$, $h=\dfrac{1.5}{\tan%s}=%s$ m. %s m multiplies by $\tan C$ instead of dividing; %s m uses the diameter instead of the radius; %s m uses $\sin C$.' % (dg(cw_), dg(cw_), sf(hh), sf(1.5 * tand(cw_)), sf(3.0 / tand(cw_)), sf(1.5 * sind(cw_)))))

ng6 = 1.60
c6 = crit(ng6, NW)
Q.append(mc(T, 2,
    r'一塊玻璃（折射率 1.60）完全浸在水（折射率 1.33）中。玻璃內的光線分別以下列入射角射到玻璃–水界面。在哪些情況下會發生全內反射？\\(1) $40^\circ$\\(2) $55^\circ$\\(3) $60^\circ$',
    r'A glass block (refractive index 1.60) is completely immersed in water (refractive index 1.33). Rays in the glass strike the glass–water boundary at the following angles of incidence. In which cases does total internal reflection occur?\\(1) $40^\circ$\\(2) $55^\circ$\\(3) $60^\circ$',
    st('3'), [st('23'), st('123'), st('1')],
    r'玻璃–水界面的臨界角 $C=\sin^{-1}\dfrac{1.33}{1.60}=%s$。只有 $60^\circ$ 大於 $C$。若誤用玻璃–空氣的臨界角 $%s$，便會以為三個都發生全內反射。' % (dg(c6), dg(crit(ng6))),
    r'Critical angle for the glass–water boundary: $C=\sin^{-1}\dfrac{1.33}{1.60}=%s$. Only $60^\circ$ is greater than $C$. Wrongly using the glass–air critical angle ($%s$) would suggest that all three give total internal reflection.' % (dg(c6), dg(crit(ng6)))))


def fig_fibre(L, i_draw, n1, n2, lab_i=r'$i$', length=7.2, nb=None):
    lab = {'zh': ('纖芯', '包層', '空氣'), 'en': ('core', 'cladding', 'air')}[L]
    a_, w_ = 0.6, 0.3
    b = PIC
    b += r'\fill[gray!35] (0,%.2f) rectangle (%.2f,%.2f); \fill[gray!35] (0,%.2f) rectangle (%.2f,%.2f);' % (a_, length, a_ + w_, -a_ - w_, length, -a_)
    b += r'\fill[gray!12] (0,%.2f) rectangle (%.2f,%.2f);' % (-a_, length, a_)
    b += r'\draw (0,%.2f) -- (%.2f,%.2f) (0,%.2f) -- (%.2f,%.2f);' % (a_, length, a_, -a_, length, -a_)
    b += r'\draw[thick] (0,%.2f) -- (%.2f,%.2f) (0,%.2f) -- (%.2f,%.2f) (0,%.2f) -- (0,%.2f);' % (a_ + w_, length, a_ + w_, -a_ - w_, length, -a_ - w_, -a_ - w_, a_ + w_)
    b += r'\draw[dashed,gray] (-1.8,0) -- (0.9,0);'
    rr = snell(1.0, i_draw, n1)
    s0 = (-1.6 * cosd(i_draw), -1.6 * sind(i_draw))
    b += ray(s0[0], s0[1], 0, 0)
    x = a_ / tand(rr)
    pts = [(0, 0), (x, a_)]
    y = a_
    while pts[-1][0] + 2 * a_ / tand(rr) < length:
        y = -y
        pts.append((pts[-1][0] + 2 * a_ / tand(rr), y))
    xe = length
    ye = pts[-1][1] + (-1 if pts[-1][1] > 0 else 1) * (xe - pts[-1][0]) * tand(rr)
    pts.append((xe, ye))
    b += rays(pts)
    b += arc((0, 0), 180, 180 + i_draw, 0.6, lab_i, 0.9)
    b += r'\node[font=\footnotesize] at (%.2f,0.3) {%s};' % (length - 0.7, lab[0])
    b += r'\draw[gray] (%.2f,%.2f) -- (%.2f,%.2f); \node[above,font=\footnotesize,inner sep=1pt] at (%.2f,%.2f) {%s};' % (length - 1.0, a_ + w_ / 2, length - 0.8, a_ + w_ + 0.3, length - 0.8, a_ + w_ + 0.3, lab[1])
    b += r'\node[font=\footnotesize] at (-1.4,0.8) {%s};' % lab[2]
    if nb:
        b += nb
    return b + END


n1, n2 = 1.51, 1.43
c7 = crit(n1, n2)
r7 = 90 - c7
i7 = asind(n1 * sind(r7))
Q.append(mc(T, 3,
    r'一條光纖的纖芯折射率為 1.51，包層折射率為 1.43。空氣中的一條光線以入射角 $i$ 射到光纖端面的中心，如圖所示。若光線要在纖芯–包層界面發生全內反射，$i$ 的最大值是多少？',
    r'An optical fibre has a core of refractive index 1.51 and a cladding of refractive index 1.43. A ray in air strikes the centre of the end face of the fibre at an angle of incidence $i$, as shown. What is the maximum value of $i$ for total internal reflection to occur at the core–cladding boundary?',
    r'$%s$' % dg(i7), [r'$%s$' % dg(r7), r'$%s$' % dg(c7), r'$%s$' % dg(asind(sind(r7) / n1))],
    r'纖芯–包層臨界角 $C=\sin^{-1}\dfrac{1.43}{1.51}=%s$。在端面的折射角最大為 $r=90^\circ-C=%s$。$\sin i=1.51\sin%s$，$i=%s$。$%s$ 是端面內的折射角；$%s$ 是臨界角；$%s$ 是在端面把 $n$ 用錯了方向。' % (dg(c7), dg(r7), dg(r7), dg(i7), dg(r7), dg(c7), dg(asind(sind(r7) / n1))),
    r'Critical angle at the core–cladding boundary: $C=\sin^{-1}\dfrac{1.43}{1.51}=%s$. The maximum angle of refraction at the end face is $r=90^\circ-C=%s$. $\sin i=1.51\sin%s$, $i=%s$. $%s$ is the angle of refraction inside the end face; $%s$ is the critical angle; $%s$ uses $n$ the wrong way round at the end face.' % (dg(c7), dg(r7), dg(r7), dg(i7), dg(r7), dg(c7), dg(asind(sind(r7) / n1))),
    **figs(fig_fibre, 25, n1, n2)))

Q.append(mc(T, 2,
    r'潛望鏡可以用兩塊 $45^\circ$–$45^\circ$–$90^\circ$ 玻璃稜鏡代替兩塊平面鏡（背面鍍銀的玻璃）。下列哪些是正確的？\\(1) 全內反射幾乎把所有光反射，所以像較光亮。\\(2) 稜鏡只形成一個像，平面鏡則可能因玻璃前表面的反射而形成多個較暗的像。\\(3) 稜鏡玻璃的折射率必須大於約 1.41。',
    r'In a periscope, two $45^\circ$–$45^\circ$–$90^\circ$ glass prisms can be used instead of two plane mirrors (glass silvered at the back). Which of the following are correct?\\(1) Total internal reflection reflects almost all the light, so the image is brighter.\\(2) Prisms form only one image, while plane mirrors may form several fainter images due to reflection at the front glass surface.\\(3) The refractive index of the prism glass must be greater than about 1.41.',
    st('123'), [st('12'), st('13'), st('23')],
    r'(1) 對：全內反射不會像鍍銀面般吸收部分光。(2) 對：背面鍍銀的鏡，玻璃前表面也會反射部分光，形成多個像。(3) 對：在斜邊的入射角是 $45^\circ$，需要 $C<45^\circ$，即 $n>\dfrac{1}{\sin45^\circ}=1.41$。',
    r'(1) Correct: total internal reflection does not absorb light as a silvered surface does. (2) Correct: with a back-silvered mirror the front glass surface also reflects some light, giving multiple images. (3) Correct: the angle of incidence at the hypotenuse is $45^\circ$, so we need $C<45^\circ$, i.e. $n>\dfrac{1}{\sin45^\circ}=1.41$.'))

Q.append(mc(T, 1,
    r'切割得好的鑽石看來閃閃發光。下列哪一項是主要原因？',
    r'A well-cut diamond sparkles brilliantly. Which of the following is the main reason?',
    ('鑽石的臨界角很小，光在鑽石內多次全內反射後才從頂部射出', 'Diamond has a very small critical angle, so light is totally internally reflected many times before leaving through the top'),
    [('鑽石的臨界角很大，光很容易從各個面射出', 'Diamond has a very large critical angle, so light leaves easily through every face'),
     ('鑽石表面像平面鏡般鍍了一層銀', 'The diamond surface is silvered like a plane mirror'),
     ('光在鑽石中的速率比在空氣中的大', 'Light travels faster in diamond than in air')],
    r'鑽石的折射率約為 2.42，臨界角只有約 $24^\circ$。進入鑽石的光在大部分內表面的入射角都大於臨界角，經多次全內反射後集中從頂部射出，所以特別光亮。光在鑽石中的速率比在空氣中小。',
    r'Diamond has a refractive index of about 2.42, so its critical angle is only about $24^\circ$. Light entering the diamond meets most inner surfaces at angles greater than the critical angle and is totally internally reflected many times, finally leaving through the top, so it looks very bright. Light travels more slowly in diamond than in air.'))


def fig_layers(L, th_draw, ng, lab_th=r'$\theta$'):
    lab = {'zh': ('水', '玻璃', '空氣'), 'en': ('water', 'glass', 'air')}[L]
    b = PIC
    b += r'\fill[gray!12] (-2.2,-1.6) rectangle (3.4,0); \fill[gray!32] (-2.2,0) rectangle (3.4,0.9);'
    b += r'\draw (-2.2,0) -- (3.4,0); \draw[thick] (-2.2,0.9) -- (3.4,0.9);'
    b += r'\node[right] at (3.4,-0.8) {%s}; \node[right] at (3.4,0.45) {%s}; \node[right] at (3.4,1.5) {%s};' % lab
    tg = snell(NW, th_draw, ng)
    ta = snell(ng, tg, 1.0)
    p0 = (-1.6 * tand(th_draw), -1.6)
    x1 = 0.9 * tand(tg)
    b += ray(p0[0], p0[1], 0, 0) + ray(0, 0, x1, 0.9) + ray(x1, 0.9, x1 + 1.2 * sind(ta), 0.9 + 1.2 * cosd(ta))
    b += normal((0, 0), 90, 0.7, 1.3)
    b += arc((0, 0), 270 - th_draw, 270, 0.75, lab_th, 1.05)
    return b + END


ng10 = 1.52
c10 = crit(NW)
Q.append(mc(T, 3,
    r'一塊玻璃板（折射率 1.52）平放在水面上，上面是空氣，各界面互相平行。水中的一條光線以入射角 $\theta$ 射向水–玻璃界面，如圖所示。$\theta$ 最小是多少，便沒有光能從玻璃板頂面射入空氣？（水的折射率 = 1.33）',
    r'A glass plate (refractive index 1.52) lies flat on a water surface with air above it; all boundaries are parallel. A ray in the water strikes the water–glass boundary at an angle of incidence $\theta$, as shown. What is the minimum value of $\theta$ for which no light can emerge from the top of the glass plate into air? (Refractive index of water = 1.33)',
    r'$%s$' % dg(c10), [r'$%s$' % dg(crit(ng10)), r'$%s$' % dg(crit(ng10, NW)), r'$90.0^\circ$'],
    r'界面互相平行，$n\sin\theta$ 在各層保持不變：$1.33\sin\theta=1.52\sin\theta_g=1\times\sin\theta_a$。光剛好不能射入空氣時 $\sin\theta_a=1$，$\sin\theta=\dfrac{1}{1.33}$，$\theta=%s$，與玻璃的折射率無關。$%s$ 是玻璃–空氣的臨界角（那是玻璃內的角）；$%s$ 是 $\sin^{-1}\dfrac{1.33}{1.52}$，但光由水射入玻璃不會全內反射；$90.0^\circ$ 是誤以為要光線貼着界面才射不出。' % (dg(c10), dg(crit(ng10)), dg(crit(ng10, NW))),
    r'The boundaries are parallel, so $n\sin\theta$ is the same in every layer: $1.33\sin\theta=1.52\sin\theta_g=1\times\sin\theta_a$. Light just fails to enter air when $\sin\theta_a=1$, so $\sin\theta=\dfrac{1}{1.33}$, $\theta=%s$, independent of the glass. $%s$ is the glass–air critical angle (an angle inside the glass); $%s$ is $\sin^{-1}\dfrac{1.33}{1.52}$, but light going from water into glass cannot be totally internally reflected; $90.0^\circ$ wrongly assumes the ray must graze the boundary.' % (dg(c10), dg(crit(ng10)), dg(crit(ng10, NW))),
    **figs(fig_layers, 35, ng10)))

Q.append(mc(T, 1,
    r'光由空氣射入水時，無論入射角多大，都不會發生全內反射。下列哪一項是原因？',
    r'When light travels from air into water, total internal reflection never occurs, however large the angle of incidence. Which of the following is the reason?',
    (r'折射角總是小於入射角，所以折射角永遠達不到 $90^\circ$', r'The angle of refraction is always smaller than the angle of incidence, so it can never reach $90^\circ$'),
    [('空氣的折射率比水的大', 'Air has a larger refractive index than water'),
     ('光在空氣中的速率比在水中的小', 'Light travels more slowly in air than in water'),
     (r'入射角最大只可以是 $45^\circ$', r'The angle of incidence can be at most $45^\circ$')],
    r'光由光疏（空氣）射入光密（水）時向法線偏折，折射角 < 入射角。即使入射角接近 $90^\circ$，折射角也只接近臨界角，總有折射光線，所以不會發生全內反射。空氣的折射率較小，光在空氣中較快。',
    r'Light from a less dense medium (air) into a denser one (water) bends towards the normal, so angle of refraction < angle of incidence. Even when the angle of incidence approaches $90^\circ$, the angle of refraction only approaches the critical angle; a refracted ray always exists, so no total internal reflection occurs. Air has the smaller refractive index and light is faster in air.'))

ng12 = 1.55
nmax = ng12 * sind(50)
Q.append(mc(T, 3,
    r'一塊玻璃（折射率 1.55）浸在某液體中。玻璃內的一條光線以入射角 $50^\circ$ 射到玻璃–液體界面。若光線要發生全內反射，液體的折射率最大可以是多少？',
    r'A glass block (refractive index 1.55) is immersed in a liquid. A ray in the glass strikes the glass–liquid boundary at an angle of incidence of $50^\circ$. What is the maximum refractive index of the liquid for total internal reflection to occur?',
    sf(nmax), [sf(ng12 / sind(50)), '1.55', sf(ng12 * cosd(50))],
    r'需要 $50^\circ>C$，即 $\sin50^\circ>\sin C=\dfrac{n_\text{液}}{1.55}$，$n_\text{液}<1.55\sin50^\circ=%s$。%s 是用 1.55 除以 $\sin50^\circ$；1.55 只表示液體要比玻璃光疏，但未考慮入射角；%s 誤用了 cos。' % (sf(nmax), sf(ng12 / sind(50)), sf(ng12 * cosd(50))),
    r'We need $50^\circ>C$, i.e. $\sin50^\circ>\sin C=\dfrac{n_\text{liquid}}{1.55}$, so $n_\text{liquid}<1.55\sin50^\circ=%s$. %s divides 1.55 by $\sin50^\circ$; 1.55 only says the liquid must be less dense than the glass and ignores the angle of incidence; %s wrongly uses cos.' % (sf(nmax), sf(ng12 / sind(50)), sf(ng12 * cosd(50)))))

r13 = snell(NW, 40, 1.0)
ang13 = 180 - 40 - float(dp(r13, 1))
Q.append(mc(T, 2,
    r'水中的一條光線以入射角 $40^\circ$ 射到水面，部分反射，部分折射進入空氣。反射光線與折射光線之間的夾角是多少？（水的折射率 = 1.33）',
    r'A ray in water strikes the water surface at an angle of incidence of $40^\circ$. Part of it is reflected and part is refracted into air. What is the angle between the reflected ray and the refracted ray? (Refractive index of water = 1.33)',
    r'$%s$' % dg(ang13), [r'$%s$' % dg(40 + float(dp(r13, 1))), r'$%s$' % dg(float(dp(r13, 1)) - 40), r'$100.0^\circ$'],
    r'$\sin r=1.33\sin40^\circ$，$r=%s$。反射光線與法線成 $40^\circ$（在水中），折射光線與法線成 $%s$（在空氣中），兩者夾角 $=180^\circ-40^\circ-%s=%s$。$%s$ 是把兩個角直接相加；$%s$ 是兩角之差；$100.0^\circ$ 是誤以為折射光線沿入射方向。' % (dg(r13), dg(r13), dg(r13), dg(ang13), dg(40 + float(dp(r13, 1))), dg(float(dp(r13, 1)) - 40)),
    r'$\sin r=1.33\sin40^\circ$, $r=%s$. The reflected ray makes $40^\circ$ with the normal (in water) and the refracted ray makes $%s$ with the normal (in air), so the angle between them $=180^\circ-40^\circ-%s=%s$. $%s$ simply adds the two angles; $%s$ is their difference; $100.0^\circ$ assumes the refracted ray continues undeviated.' % (dg(r13), dg(r13), dg(r13), dg(ang13), dg(40 + float(dp(r13, 1))), dg(float(dp(r13, 1)) - 40))))

nc14 = 1.48
thr = nc14 * sind(78)
Q.append(mc(T, 2,
    r'光纖纖芯的折射率為 1.48。纖芯內的一條光線以入射角 $78^\circ$ 射到纖芯–包層界面。若包層的折射率分別為下列數值，在哪些情況下光線會發生全內反射？\\(1) 1.40\\(2) 1.45\\(3) 1.46',
    r'The core of an optical fibre has a refractive index of 1.48. A ray in the core strikes the core–cladding boundary at an angle of incidence of $78^\circ$. If the refractive index of the cladding takes the following values, in which cases will the ray be totally internally reflected?\\(1) 1.40\\(2) 1.45\\(3) 1.46',
    st('1'), [st('12'), st('123'), st('23')],
    r'需要 $78^\circ>C$，即 $n_\text{包層}<1.48\sin78^\circ=%s$。只有 1.40 符合。包層折射率 1.45 時 $C=\sin^{-1}\dfrac{1.45}{1.48}=%s$，大於 $78^\circ$；1.46 時 $C$ 更大。只看「包層折射率小於纖芯」是不足夠的。' % (sf(thr, 4), dg(crit(nc14, 1.45))),
    r'We need $78^\circ>C$, i.e. $n_\text{cladding}<1.48\sin78^\circ=%s$. Only 1.40 satisfies this. With 1.45, $C=\sin^{-1}\dfrac{1.45}{1.48}=%s$, which is larger than $78^\circ$; with 1.46, $C$ is even larger. Having a cladding index smaller than the core index is not enough on its own.' % (sf(thr, 4), dg(crit(nc14, 1.45)))))


def fig_cube_ray(L, n, i_draw):
    b = PIC + r'\fill[gray!15] (0,0) rectangle (3,3); \draw[thick] (0,0) rectangle (3,3);'
    rr = snell(1.0, i_draw, n)
    y0 = 1.6
    s0 = (-1.6 * cosd(i_draw), y0 - 1.6 * sind(i_draw))
    x1 = (3 - y0) / tand(rr)
    b += ray(s0[0], s0[1], 0, y0) + ray(0, y0, x1, 3)
    b += normal((0, y0), 0, 1.0, 1.0) + normal((x1, 3), 90, 0.7, 0.7)
    b += arc((0, y0), 180, 180 + i_draw, 0.6, r'$i$', 0.85)
    b += r'\node[above left] at (0,3) {P}; \node[above right] at (3,3) {Q};'
    return b + END


Q.append(mc(T, 3,
    r'空氣中的一條光線以入射角 $i$ 射入一個玻璃立方體（折射率 1.50）的側面，然後射到頂面 PQ，如圖所示。$i$ 可以是 $0^\circ$ 至 $90^\circ$ 之間的任何值。下列哪一項正確？',
    r'A ray in air enters a side face of a glass cube (refractive index 1.50) at an angle of incidence $i$ and then strikes the top face PQ, as shown. $i$ can take any value between $0^\circ$ and $90^\circ$. Which of the following is correct?',
    ('無論 $i$ 是多少，光線在 PQ 都會發生全內反射', 'Whatever the value of $i$, the ray is totally internally reflected at PQ'),
    [(r'只有當 $i>41.8^\circ$ 時，光線在 PQ 才發生全內反射', r'The ray is totally internally reflected at PQ only when $i>41.8^\circ$'),
     (r'只有當 $i<48.2^\circ$ 時，光線在 PQ 才發生全內反射', r'The ray is totally internally reflected at PQ only when $i<48.2^\circ$'),
     ('光線一定會從 PQ 射出', 'The ray always emerges through PQ')],
    r'在側面 $\sin r=\dfrac{\sin i}{1.50}<\dfrac{1}{1.50}$，所以 $r<%s$。光線在 PQ 的入射角 $=90^\circ-r>%s$，總大於臨界角 $%s$，所以一定發生全內反射。' % (dg(crit(1.5)), dg(90 - crit(1.5)), dg(crit(1.5))),
    r'At the side face $\sin r=\dfrac{\sin i}{1.50}<\dfrac{1}{1.50}$, so $r<%s$. The angle of incidence at PQ $=90^\circ-r>%s$, which is always greater than the critical angle $%s$, so total internal reflection always occurs.' % (dg(crit(1.5)), dg(90 - crit(1.5)), dg(crit(1.5))),
    fig=fig_cube_ray('zh', 1.5, 55)))

Q.append(mc(T, 1,
    r'下列哪一項\textbf{不是}全內反射的應用？',
    r'Which of the following is \textbf{not} an application of total internal reflection?',
    ('梳妝用的平面鏡', 'a plane mirror on a dressing table'),
    [('醫生用的內窺鏡', 'an endoscope used by doctors'), ('雙筒望遠鏡內的稜鏡', 'the prisms in prism binoculars'), ('光纖通訊', 'optical fibre communication')],
    r'平面鏡靠背面的鍍銀層反射光，不是全內反射。內窺鏡和光纖通訊用光纖，雙筒望遠鏡用稜鏡，三者都利用全內反射。',
    r'A plane mirror reflects light by its silvered backing, not by total internal reflection. Endoscopes and optical fibre communication use optical fibres, and prism binoculars use prisms; all three rely on total internal reflection.'))

r17 = snell(1.50, 60, NW)
Q.append(mc(T, 2,
    r'一塊玻璃稜鏡 ABC（折射率 1.50）的 $\angle A=60^\circ$、$\angle B=90^\circ$、$\angle C=30^\circ$，完全浸在水（折射率 1.33）中。一條光線垂直射入 AB 面，然後以入射角 $60^\circ$ 射到 AC 面。光線在 AC 面的折射角是多少？',
    r'A glass prism ABC (refractive index 1.50) has $\angle A=60^\circ$, $\angle B=90^\circ$ and $\angle C=30^\circ$, and is completely immersed in water (refractive index 1.33). A ray enters face AB normally and then strikes face AC at an angle of incidence of $60^\circ$. What is the angle of refraction at face AC?',
    r'$%s$' % dg(r17), [r'$%s$' % dg(snell(NW, 60, 1.50)), r'$%s$' % dg(crit(1.50, NW)), r'$60.0^\circ$'],
    r'玻璃–水臨界角 $C=\sin^{-1}\dfrac{1.33}{1.50}=%s>60^\circ$，不會發生全內反射（若在空氣中，$60^\circ$ 大於玻璃–空氣臨界角 $%s$，便會全內反射）。$1.50\sin60^\circ=1.33\sin r$，$r=%s$。$%s$ 是把折射率放錯位置；$%s$ 是臨界角；$60.0^\circ$ 是以為光線不偏折。' % (dg(crit(1.50, NW)), dg(crit(1.50)), dg(r17), dg(snell(NW, 60, 1.50)), dg(crit(1.50, NW))),
    r'Critical angle for glass–water: $C=\sin^{-1}\dfrac{1.33}{1.50}=%s>60^\circ$, so there is no total internal reflection (in air, $60^\circ$ would exceed the glass–air critical angle of $%s$ and the ray would be totally reflected). $1.50\sin60^\circ=1.33\sin r$, $r=%s$. $%s$ puts the refractive indices the wrong way round; $%s$ is the critical angle; $60.0^\circ$ assumes the ray is undeviated.' % (dg(crit(1.50, NW)), dg(crit(1.50)), dg(r17), dg(snell(NW, 60, 1.50)), dg(crit(1.50, NW)))))


# ---------- SQ ----------
ng, nl = 1.52, 1.30
cg = crit(ng)
cl = crit(ng, nl)
rl = snell(ng, 45, nl)
ptsA = [(0, 0), (3, 0), (0, 3)]
Q.append(sq(T, 2,
    r'圖中 ABC 是一塊直角等腰玻璃稜鏡，$\angle B=90^\circ$，玻璃的折射率為 1.52。稜鏡置於空氣中，一條光線垂直射入 AB 面，然後射到 AC 面上的 P 點。',
    r'In the figure, ABC is a right-angled isosceles glass prism with $\angle B=90^\circ$. The refractive index of the glass is 1.52. The prism is in air. A ray enters face AB normally and then strikes face AC at P.',
    [P(1, 1, r'光線在 P 點的入射角是多少？', r'What is the angle of incidence of the ray at P?',
       r'$45^\circ$ \quad 1A', r'$45^\circ$ \quad 1A', '1A'),
     P(2, 2, r'求玻璃–空氣界面的臨界角。', r'Find the critical angle for the glass–air boundary.',
       r'$\sin C=\dfrac{1}{1.52}$ \quad 1M\\$C=%s$ \quad 1A' % dg(cg), r'$\sin C=\dfrac{1}{1.52}$ \quad 1M\\$C=%s$ \quad 1A' % dg(cg), '1M+1A'),
     P(2, 3, r'描述光線在 P 點之後的路徑。', r'Describe the path of the ray after P.',
       r'$45^\circ>C$，光線在 P 點發生全內反射 \quad 1\\反射光線垂直射到 BC 面，不偏折地射出（共轉向 $90^\circ$）\quad 1',
       r'$45^\circ>C$, so the ray is totally internally reflected at P \quad 1\\The reflected ray meets BC normally and leaves without bending (turned through $90^\circ$ in total) \quad 1', '1+1'),
     P(3, 4, r'把稜鏡完全浸入折射率 1.30 的液體中，光線仍然垂直射入 AB 面。求光線在 P 點的折射角。',
       r'The prism is completely immersed in a liquid of refractive index 1.30, and the ray still enters AB normally. Find the angle of refraction at P.',
       r'玻璃–液體臨界角 $=\sin^{-1}\dfrac{1.30}{1.52}=%s>45^\circ$，不會發生全內反射 \quad 1\\$1.52\sin45^\circ=1.30\sin r$ \quad 1M\\$r=%s$ \quad 1A' % (dg(cl), dg(rl)),
       r'Critical angle for glass–liquid $=\sin^{-1}\dfrac{1.30}{1.52}=%s>45^\circ$, so no total internal reflection \quad 1\\$1.52\sin45^\circ=1.30\sin r$ \quad 1M\\$r=%s$ \quad 1A' % (dg(cl), dg(rl)), '1+1M+1A')],
    fig=fig_tr(ptsA, (-1.4, 1.0), (1, 0), ng, upto=3, nidx=(1,),
               labs=[((0, 0), 'B', 'below left'), ((3, 0), 'C', 'below right'), ((0, 3), 'A', 'above left'), ((2.0, 1.0), 'P', 'above right')],
               extra=rangle((0, 0), (1, 0), (0, 1)))))

ng = 1.50
cg = crit(ng)
r40 = snell(1.0, 40, ng)
rmin = 60 - cg
imin = asind(ng * sind(rmin))
B_, C_, A_ = (0, 0), (3.4, 0), (1.7, 1.7 * 3 ** 0.5)
M_ = (0.85, 0.85 * 3 ** 0.5)
dd_ = (cosd(-30 + 40), sind(-30 + 40))
Q.append(sq(T, 3,
    r'ABC 是一塊置於空氣中的等邊玻璃稜鏡，玻璃的折射率為 1.50。一條光線以入射角 $i$ 射到 AB 面，折射後射到 AC 面，如圖所示。設光線在 AB 面的折射角為 $r$，則光線在 AC 面的入射角為 $(60^\circ-r)$。',
    r'ABC is an equilateral glass prism in air. The refractive index of the glass is 1.50. A ray strikes face AB at an angle of incidence $i$, is refracted, and then strikes face AC, as shown. If the angle of refraction at AB is $r$, the angle of incidence at AC is $(60^\circ-r)$.',
    [P(2, 3, r'若 $i=40^\circ$，求 $r$。', r'If $i=40^\circ$, find $r$.',
       r'$\sin40^\circ=1.50\sin r$ \quad 1M\\$r=%s$ \quad 1A' % dg(r40), r'$\sin40^\circ=1.50\sin r$ \quad 1M\\$r=%s$ \quad 1A' % dg(r40), '1M+1A'),
     P(2, 3, r'判斷 (a) 中的光線能否從 AC 面射出。', r'Determine whether the ray in (a) can emerge from face AC.',
       r'在 AC 面的入射角 $=60^\circ-%s=%s$；$C=\sin^{-1}\dfrac{1}{1.50}=%s$ \quad 1\\入射角小於 $C$，光線能射出 \quad 1' % (dg(r40), dg(60 - r40), dg(cg)),
       r'Angle of incidence at AC $=60^\circ-%s=%s$; $C=\sin^{-1}\dfrac{1}{1.50}=%s$ \quad 1\\It is less than $C$, so the ray can emerge \quad 1' % (dg(r40), dg(60 - r40), dg(cg)), '1+1'),
     P(3, 4, r'求 $i$ 的最小值，使光線能從 AC 面射出。', r'Find the minimum value of $i$ for the ray to emerge from face AC.',
       r'需要 $60^\circ-r<C$，即 $r>60^\circ-%s=%s$ \quad 1M\\$\sin i>1.50\sin%s$ \quad 1M\\$i>%s$，最小值為 $%s$ \quad 1A' % (dg(cg), dg(rmin), dg(rmin), dg(imin), dg(imin)),
       r'Need $60^\circ-r<C$, i.e. $r>60^\circ-%s=%s$ \quad 1M\\$\sin i>1.50\sin%s$ \quad 1M\\$i>%s$, so the minimum is $%s$ \quad 1A' % (dg(cg), dg(rmin), dg(rmin), dg(imin), dg(imin)), '2M+1A')],
    fig=fig_tr([B_, C_, A_], (M_[0] - 1.7 * dd_[0], M_[1] - 1.7 * dd_[1]), dd_, ng, nidx=(0, 1), ext=1.2,
               labs=[(B_, 'B', 'below left'), (C_, 'C', 'below right'), (A_, 'A', 'above')],
               extra=arc(M_, 150, 190, 0.55, r'$i$', 0.8))))


def fig_pond(L, h_lab):
    Hd = 2.0
    rr = Hd * tand(crit(NW))
    b = PIC
    b += r'\fill[gray!12] (-3.4,%.2f) rectangle (3.4,0); \draw[thick] (-3.4,0) -- (3.4,0); \draw (-3.4,%.2f) -- (3.4,%.2f);' % (-Hd - 0.3, -Hd, -Hd)
    b += r'\node[below left] at (3.4,0) {%s}; \node[above left] at (3.4,0) {%s};' % (WL[L], AIR[L])
    S_ = (0, -Hd)
    b += r'\draw[dashed] (0,%.2f) -- (0,0);' % (-Hd)
    for sgn in (1, -1):
        b += ray(0, -Hd, sgn * rr, 0)
        b += r'\draw[thick,-{Stealth[length=2.2mm]}] (%.3f,0.03) -- (%.3f,0.03);' % (sgn * rr, sgn * (rr + 0.8))
    b += dot(S_) + r'\node[left,inner sep=2pt] at (-0.1,%.2f) {S};' % (-Hd + 0.15)
    b += arc(S_, 90 - crit(NW), 90, 0.7, r'$C$', 1.0)
    b += dimh(0, rr, 0.45, r'$r$', 'above') + r'\draw[gray] (0,0) -- (0,0.6) (%.3f,0) -- (%.3f,0.6);' % (rr, rr)
    b += dimv(-2.9, -Hd, 0, h_lab, 'right')
    return b + END


h = 0.75
cw_ = crit(NW)
rad = h * tand(cw_)
Q.append(sq(T, 3,
    r'一個細小光源 S 放在深 0.75 m 的水池池底。從水面上方望，S 發出的光只能從水面上一個半徑為 $r$ 的圓形範圍射出，如圖所示。水的折射率為 1.33。',
    r'A small light source S is placed on the bottom of a pool 0.75 m deep. Seen from above, light from S emerges only through a circular region of radius $r$ on the water surface, as shown. The refractive index of water is 1.33.',
    [P(2, 3, r'解釋為何光只能從一個圓形範圍射出。', r'Explain why light emerges only through a circular region.',
       r'射到水面時入射角大於臨界角 $C$ 的光線發生全內反射，不能射出 \quad 1\\只有在以 S 為頂點、半頂角為 $C$ 的圓錐內的光線能射出，在水面形成圓形 \quad 1',
       r'Rays meeting the surface at angles of incidence greater than the critical angle $C$ are totally internally reflected and cannot emerge \quad 1\\Only rays inside a cone with S at its apex and half-angle $C$ emerge, giving a circle on the surface \quad 1', '1+1'),
     P(3, 4, r'求 $C$ 及 $r$。', r'Find $C$ and $r$.',
       r'$C=\sin^{-1}\dfrac{1}{1.33}=%s$ \quad 1A\\$r=0.75\tan%s$ \quad 1M\\$=%s$ m \quad 1A' % (dg(cw_), dg(cw_), sf(rad)),
       r'$C=\sin^{-1}\dfrac{1}{1.33}=%s$ \quad 1A\\$r=0.75\tan%s$ \quad 1M\\$=%s$ m \quad 1A' % (dg(cw_), dg(cw_), sf(rad)), '1A+1M+1A'),
     P(2, 3, r'在水面上鋪一層薄油（折射率 1.45）。光線在水中與法線所成的角要多大，才剛好不能射入空氣？這個角與沒有油時相比有沒有改變？解釋你的答案。',
       r'A thin layer of oil (refractive index 1.45) is spread on the water surface. How large must the angle between a ray in the water and the normal be for the ray just to fail to enter the air? Does this angle change compared with the case without oil? Explain your answer.',
       r'各界面平行，$1.33\sin\theta_\text{水}=1.45\sin\theta_\text{油}=\sin\theta_\text{空氣}$；剛好不能射入空氣時 $\sin\theta_\text{空氣}=1$ \quad 1\\所以 $\theta_\text{水}=%s$，沒有改變 \quad 1' % dg(cw_),
       r'The boundaries are parallel: $1.33\sin\theta_\text{water}=1.45\sin\theta_\text{oil}=\sin\theta_\text{air}$; just failing to enter air means $\sin\theta_\text{air}=1$ \quad 1\\So $\theta_\text{water}=%s$, unchanged \quad 1' % dg(cw_), '1+1')],
    **figs(fig_pond, '0.75 m')))

n1, n2 = 1.52, 1.47
c4 = crit(n1, n2)
r4 = snell(1.0, 20, n1)
Q.append(sq(T, 2,
    r'一條光纖的纖芯折射率為 1.52，包層折射率為 1.47。空氣中的一條光線以入射角 $20^\circ$ 射到光纖端面的中心，如圖所示。',
    r'An optical fibre has a core of refractive index 1.52 and a cladding of refractive index 1.47. A ray in air strikes the centre of the end face of the fibre at an angle of incidence of $20^\circ$, as shown.',
    [P(2, 3, r'求纖芯–包層界面的臨界角。', r'Find the critical angle for the core–cladding boundary.',
       r'$\sin C=\dfrac{1.47}{1.52}$ \quad 1M\\$C=%s$ \quad 1A' % dg(c4), r'$\sin C=\dfrac{1.47}{1.52}$ \quad 1M\\$C=%s$ \quad 1A' % dg(c4), '1M+1A'),
     P(2, 3, r'求光線在端面的折射角。', r'Find the angle of refraction at the end face.',
       r'$\sin20^\circ=1.52\sin r$ \quad 1M\\$r=%s$ \quad 1A' % dg(r4), r'$\sin20^\circ=1.52\sin r$ \quad 1M\\$r=%s$ \quad 1A' % dg(r4), '1M+1A'),
     P(2, 3, r'判斷光線能否在纖芯–包層界面發生全內反射。', r'Determine whether the ray is totally internally reflected at the core–cladding boundary.',
       r'入射角 $=90^\circ-%s=%s$ \quad 1\\大於 $C$，所以能發生全內反射 \quad 1' % (dg(r4), dg(90 - r4)),
       r'Angle of incidence $=90^\circ-%s=%s$ \quad 1\\It is greater than $C$, so total internal reflection occurs \quad 1' % (dg(r4), dg(90 - r4)), '1+1'),
     P(1, 2, r'光纖為何要有包層，而不只用一條裸露的纖芯？寫出一個原因。', r'Why does an optical fibre have a cladding instead of a bare core? Give one reason.',
       r'保護纖芯表面，免得刮花或沾上污垢而令光漏出（或：防止相鄰光纖之間漏光）\quad 1',
       r'It protects the core surface from scratches or dirt that would let light leak out (or: it stops light leaking between neighbouring fibres) \quad 1', '1')],
    **figs(fig_fibre, 20, n1, n2, lab_i=r'$20^\circ$')))


def fig_periscope(L):
    lab = {'zh': ('來自物體的光', '眼睛'), 'en': ('light from object', 'eye')}[L]
    top = [(0, 3.0), (1.2, 3.0), (0, 4.2)]
    bot = [(0, 1.2), (1.2, 0), (1.2, 1.2)]
    P1, _ = trace(top, (-2.9, 3.6), (1, 0), 1.5, ext=0.3)
    P2, _ = trace(bot, P1[-1], (0, -1), 1.5, ext=1.0)
    b = PIC + poly(top) + poly(bot)
    b += rays(P1[:-1]) + ray(P1[-2][0], P1[-2][1], *P2[1]) + rays(P2[1:])
    b += r'\node[above right,font=\footnotesize] at (-3.0,3.62) {%s};' % lab[0]
    b += eye(P2[-1][0] + 0.3, P2[-1][1], rot=180)
    return b + END


cg = crit(1.5)
c35 = crit(1.35)
Q.append(sq(T, 2,
    r'圖中顯示一個潛望鏡，內有兩塊 $45^\circ$–$45^\circ$–$90^\circ$ 玻璃稜鏡（折射率 1.50）。來自物體的光線垂直射入第一塊稜鏡，最後射入觀察者的眼睛。',
    r'The figure shows a periscope containing two $45^\circ$–$45^\circ$–$90^\circ$ glass prisms (refractive index 1.50). A ray from an object enters the first prism normally and finally enters the eye of the observer.',
    [P(2, 2, r'求玻璃–空氣界面的臨界角。', r'Find the critical angle for the glass–air boundary.',
       r'$\sin C=\dfrac{1}{1.50}$ \quad 1M\\$C=%s$ \quad 1A' % dg(cg), r'$\sin C=\dfrac{1}{1.50}$ \quad 1M\\$C=%s$ \quad 1A' % dg(cg), '1M+1A'),
     P(2, 3, r'解釋為何光線在每塊稜鏡的斜邊發生全內反射。', r'Explain why the ray is totally internally reflected at the hypotenuse of each prism.',
       r'光線由玻璃（光密）射向空氣（光疏） \quad 1\\在斜邊的入射角為 $45^\circ$，大於臨界角 \quad 1',
       r'The ray travels from glass (denser) towards air (less dense) \quad 1\\Its angle of incidence at the hypotenuse is $45^\circ$, greater than the critical angle \quad 1', '1+1'),
     P(2, 3, r'與用兩塊平面鏡（背面鍍銀）的潛望鏡比較，寫出用稜鏡的兩個優點。', r'Compared with a periscope using two plane mirrors (silvered at the back), state two advantages of using prisms.',
       r'全內反射把幾乎全部光反射，像較光亮 \quad 1\\不會形成多個像（或：沒有鍍銀層會變舊褪色）\quad 1',
       r'Total internal reflection reflects almost all the light, so the image is brighter \quad 1\\No multiple images are formed (or: there is no silvering to tarnish) \quad 1', '1+1'),
     P(2, 3, r'若改用折射率 1.35 的透明塑膠做稜鏡，會發生甚麼事？以計算支持你的答案。', r'If the prisms were made of a clear plastic of refractive index 1.35 instead, what would happen? Support your answer with a calculation.',
       r'$C=\sin^{-1}\dfrac{1}{1.35}=%s>45^\circ$ \quad 1\\不會發生全內反射，大部分光從斜邊折射射出，觀察者看到的像很暗（或看不到）\quad 1' % dg(c35),
       r'$C=\sin^{-1}\dfrac{1}{1.35}=%s>45^\circ$ \quad 1\\No total internal reflection; most light is refracted out through the hypotenuse, so the image is very dim (or not seen) \quad 1' % dg(c35), '1+1')],
    **figs(fig_periscope)))


def fig_glass_water(L, th_draw, ng, Hw=0.9):
    lab = {'zh': ('玻璃', '水', '空氣'), 'en': ('glass', 'water', 'air')}[L]
    b = PIC
    b += r'\fill[gray!32] (-1.6,-1.2) rectangle (4.4,0); \fill[gray!12] (-1.6,0) rectangle (4.4,%.2f);' % Hw
    b += r'\draw (-1.6,0) -- (4.4,0); \draw[thick] (-1.6,%.2f) -- (4.4,%.2f);' % (Hw, Hw)
    b += r'\node[right] at (4.4,-0.6) {%s}; \node[right] at (4.4,%.2f) {%s}; \node[right] at (4.4,%.2f) {%s};' % (lab[0], Hw / 2, lab[1], Hw + 0.5, lab[2])
    tw_ = snell(ng, th_draw, NW)
    p0 = (-1.1 * tand(th_draw), -1.1)
    x1 = Hw * tand(tw_)
    b += ray(p0[0], p0[1], 0, 0) + ray(0, 0, x1, Hw)
    b += normal((0, 0), 90, 0.6, 1.1) + normal((x1, Hw), 90, 0.6, 0.6)
    b += arc((0, 0), 270 - th_draw, 270, 0.7, r'$\theta$', 0.98)
    b += r'\node[above left] at (%.3f,%.3f) {Q};' % (x1, Hw)
    return b + END


ng = 1.55
cgw = crit(ng, NW)
tw55 = snell(ng, 55, NW)
Q.append(sq(T, 3,
    r'一塊玻璃（折射率 1.55）平放在水缸底部，上面有一層水（折射率 1.33），水面上是空氣，各界面互相平行。玻璃內的一條光線以角 $\theta$ 射向玻璃–水界面，如圖所示（圖中顯示 $\theta=55^\circ$ 時，光線射到水面 Q 點之前的路徑）。',
    r'A glass block (refractive index 1.55) lies flat on the bottom of a tank with a layer of water (refractive index 1.33) above it and air above the water; all boundaries are parallel. A ray in the glass strikes the glass–water boundary at an angle $\theta$, as shown (the figure shows the path for $\theta=55^\circ$ up to the point Q on the water surface).',
    [P(2, 2, r'求玻璃–水界面的臨界角。', r'Find the critical angle for the glass–water boundary.',
       r'$\sin C=\dfrac{1.33}{1.55}$ \quad 1M\\$C=%s$ \quad 1A' % dg(cgw), r'$\sin C=\dfrac{1.33}{1.55}$ \quad 1M\\$C=%s$ \quad 1A' % dg(cgw), '1M+1A'),
     P(1, 2, r'若 $\theta=65^\circ$，光線在玻璃–水界面會怎樣？', r'If $\theta=65^\circ$, what happens to the ray at the glass–water boundary?',
       r'$65^\circ>C$，發生全內反射 \quad 1', r'$65^\circ>C$, so it is totally internally reflected \quad 1', '1'),
     P(2, 3, r'若 $\theta=55^\circ$，求光線進入水中的折射角。', r'If $\theta=55^\circ$, find the angle of refraction of the ray in the water.',
       r'$1.55\sin55^\circ=1.33\sin\theta_w$ \quad 1M\\$\theta_w=%s$ \quad 1A' % dg(tw55), r'$1.55\sin55^\circ=1.33\sin\theta_w$ \quad 1M\\$\theta_w=%s$ \quad 1A' % dg(tw55), '1M+1A'),
     P(2, 3, r'(c) 中的光線能否在 Q 點射入空氣？解釋你的答案。', r'Can the ray in (c) enter the air at Q? Explain your answer.',
       r'水–空氣臨界角 $=\sin^{-1}\dfrac{1}{1.33}=%s$，光線在 Q 點的入射角 $%s$ 大於它 \quad 1\\所以在 Q 點發生全內反射，不能射入空氣 \quad 1' % (dg(crit(NW)), dg(tw55)),
       r'Water–air critical angle $=\sin^{-1}\dfrac{1}{1.33}=%s$; the angle of incidence at Q, $%s$, is larger \quad 1\\So the ray is totally internally reflected at Q and cannot enter the air \quad 1' % (dg(crit(NW)), dg(tw55)), '1+1')],
    **figs(fig_glass_water, 55, ng)))

cd_, cgl = crit(2.42), crit(1.50)
Q.append(sq(T, 1,
    r'鑽石和玻璃的折射率分別為 2.42 和 1.50。一名珠寶商把兩者切割成相同的形狀。',
    r'The refractive indices of diamond and glass are 2.42 and 1.50 respectively. A jeweller cuts both into the same shape.',
    [P(2, 3, r'分別求鑽石–空氣和玻璃–空氣界面的臨界角。', r'Find the critical angles for the diamond–air and glass–air boundaries.',
       r'鑽石：$\sin^{-1}\dfrac{1}{2.42}=%s$ \quad 1A\\玻璃：$\sin^{-1}\dfrac{1}{1.50}=%s$ \quad 1A' % (dg(cd_), dg(cgl)),
       r'Diamond: $\sin^{-1}\dfrac{1}{2.42}=%s$ \quad 1A\\Glass: $\sin^{-1}\dfrac{1}{1.50}=%s$ \quad 1A' % (dg(cd_), dg(cgl)), '1A+1A'),
     P(2, 3, r'在兩件寶石內，光線都以入射角 $30^\circ$ 射到底部的一個面。哪一件寶石會發生全內反射？解釋你的答案。',
       r'In each gem, a ray strikes a face at the bottom at an angle of incidence of $30^\circ$. In which gem does total internal reflection occur? Explain your answer.',
       r'鑽石 \quad 1\\$30^\circ$ 大於鑽石的臨界角但小於玻璃的臨界角 \quad 1',
       r'Diamond \quad 1\\$30^\circ$ is greater than the critical angle of diamond but less than that of glass \quad 1', '1+1'),
     P(1, 2, r'由此解釋為何鑽石比玻璃更閃亮。', r'Hence explain why diamond sparkles more than glass.',
       r'鑽石臨界角小，光在鑽石內較多次全內反射，較少從底部漏出，多從頂部射出 \quad 1',
       r'Diamond has a small critical angle, so light is totally internally reflected more often inside it, less escapes through the bottom and more leaves through the top \quad 1', '1')]))


def fig_rain(L):
    lab = {'zh': ('擋風玻璃', '水點', '由 LED 射來', '空氣'), 'en': ('windscreen glass', 'raindrop', 'from LED', 'air')}[L]
    Hh = 1.2
    dx = Hh * tand(50)
    b = PIC + r'\fill[gray!20] (-0.4,0) rectangle (5.6,%.2f); \draw[thick] (-0.4,0) rectangle (5.6,%.2f);' % (Hh, Hh)
    pts = [(0.2, 0), (0.2 + dx, Hh), (0.2 + 2 * dx, 0), (0.2 + 3 * dx, Hh)]
    b += rays(pts)
    b += normal(pts[1], 90, 0.5, 0.5)
    b += arc(pts[1], 270 - 50, 270, 0.4, r'$50^\circ$', 0.68)
    R_ = pts[3]
    b += r'\fill[gray!50] (%.3f,%.3f) arc[start angle=180,end angle=0,radius=0.45] -- cycle; \draw (%.3f,%.3f) arc[start angle=180,end angle=0,radius=0.45];' % (R_[0] - 0.45, Hh, R_[0] - 0.45, Hh)
    b += r'\node[above right] at (%.3f,%.3f) {%s};' % (R_[0] + 0.3, Hh + 0.3, lab[1])
    b += r'\node[below right,inner sep=2pt] at (%.3f,%.3f) {R};' % (R_[0] + 0.05, Hh)
    b += r'\node[below] at (0.2,-0.05) {%s};' % lab[2]
    b += r'\node[right] at (5.6,%.2f) {%s};' % (Hh / 2, lab[0])
    b += r'\node[above] at (%.3f,%.3f) {%s};' % (pts[1][0], Hh + 0.75, lab[3])
    return b + END


cga, cgw2 = crit(1.50), crit(1.50, NW)
Q.append(sq(T, 2,
    r'汽車的「雨水感應器」利用全內反射。LED 發出的光在擋風玻璃（折射率 1.50）內以入射角 $50^\circ$ 射到玻璃外表面，在玻璃的外表面與內表面之間來回反射，最後到達探測器。圖中 R 點的玻璃外表面上有一滴雨水（折射率 1.33）。',
    r'A car "rain sensor" uses total internal reflection. Light from an LED travels in the windscreen glass (refractive index 1.50) and strikes the outer glass surface at an angle of incidence of $50^\circ$; it is reflected back and forth between the outer and inner surfaces of the glass and finally reaches a detector. In the figure, a raindrop (refractive index 1.33) lies on the outer surface at point R.',
    [P(3, 3, r'求玻璃–空氣界面的臨界角，並說明為何沒有雨水時光線在外表面全部反射。', r'Find the critical angle for the glass–air boundary, and state why the light is totally reflected at the outer surface when there is no rain.',
       r'$C=\sin^{-1}\dfrac{1}{1.50}$ \quad 1M\\$=%s$ \quad 1A\\$50^\circ>C$，發生全內反射 \quad 1' % dg(cga),
       r'$C=\sin^{-1}\dfrac{1}{1.50}$ \quad 1M\\$=%s$ \quad 1A\\$50^\circ>C$, so total internal reflection occurs \quad 1' % dg(cga), '1M+1A+1'),
     P(2, 2, r'求玻璃–水界面的臨界角。', r'Find the critical angle for the glass–water boundary.',
       r'$\sin C=\dfrac{1.33}{1.50}$ \quad 1M\\$C=%s$ \quad 1A' % dg(cgw2), r'$\sin C=\dfrac{1.33}{1.50}$ \quad 1M\\$C=%s$ \quad 1A' % dg(cgw2), '1M+1A'),
     P(2, 3, r'解釋感應器如何偵測到 R 點的雨水。', r'Explain how the sensor detects the raindrop at R.',
       r'在 R 點入射角 $50^\circ$ 小於玻璃–水臨界角，不發生全內反射，部分光折射進入雨水而離開玻璃 \quad 1\\到達探測器的光減少，感應器便知道有雨（啟動水撥） \quad 1',
       r'At R the angle of incidence $50^\circ$ is less than the glass–water critical angle, so there is no total internal reflection and some light is refracted out into the drop \quad 1\\Less light reaches the detector, so the sensor knows it is raining (and starts the wipers) \quad 1', '1+1')],
    **figs(fig_rain)))

n9 = 1.25
c9 = crit(n9)
r9 = snell(n9, 30, 1.0)
pts9 = [(0, 0), (2 * 3 ** 0.5, 0), (0, 2)]
_, ev9 = trace(pts9, (-1.2, 0.7), (1, 0), n9)
assert abs(ev9[1][2] - 60) < 1e-6 and abs(ev9[2][2] - 30) < 1e-6
Q.append(sq(T, 2,
    r'ABC 是一塊置於空氣中的直角稜鏡，$\angle B=90^\circ$，$\angle A=60^\circ$，$\angle C=30^\circ$，物料的折射率為 1.25。一條光線垂直射入 AB 面，然後射到 AC 面上的 P 點，如圖所示。',
    r'ABC is a right-angled prism in air with $\angle B=90^\circ$, $\angle A=60^\circ$ and $\angle C=30^\circ$. The refractive index of its material is 1.25. A ray enters face AB normally and then strikes face AC at P, as shown.',
    [P(1, 1, r'光線在 P 點的入射角是多少？', r'What is the angle of incidence at P?', r'$60^\circ$ \quad 1A', r'$60^\circ$ \quad 1A', '1A'),
     P(2, 3, r'求臨界角，並判斷光線在 P 點是否發生全內反射。', r'Find the critical angle and determine whether total internal reflection occurs at P.',
       r'$C=\sin^{-1}\dfrac{1}{1.25}=%s$ \quad 1A\\$60^\circ>C$，發生全內反射 \quad 1' % dg(c9),
       r'$C=\sin^{-1}\dfrac{1}{1.25}=%s$ \quad 1A\\$60^\circ>C$, so total internal reflection occurs \quad 1' % dg(c9), '1A+1'),
     P(2, 3, r'反射光線其後以入射角 $30^\circ$ 射到 BC 面。求光線射出 BC 面時的折射角。', r'The reflected ray then strikes face BC at an angle of incidence of $30^\circ$. Find the angle of refraction as it leaves face BC.',
       r'$\sin r=1.25\sin30^\circ$ \quad 1M\\$r=%s$ \quad 1A' % dg(r9), r'$\sin r=1.25\sin30^\circ$ \quad 1M\\$r=%s$ \quad 1A' % dg(r9), '1M+1A'),
     P(2, 3, r'若把稜鏡浸入水（折射率 1.33）中，光線在 P 點還會發生全內反射嗎？解釋你的答案。', r'If the prism is immersed in water (refractive index 1.33), will total internal reflection still occur at P? Explain your answer.',
       r'不會 \quad 1\\水的折射率比稜鏡的大，光由光疏射向光密介質，不可能發生全內反射 \quad 1',
       r'No \quad 1\\Water has a larger refractive index than the prism, so light goes from a less dense to a denser medium and total internal reflection is impossible \quad 1', '1+1')],
    fig=fig_tr(pts9, (-1.3, 0.7), (1, 0), n9, upto=3, nidx=(1,),
               labs=[((0, 0), 'B', 'below left'), ((2 * 3 ** 0.5, 0), 'C', 'below right'), ((0, 2), 'A', 'above left'), (ev9[1][0], 'P', 'above right')],
               extra=rangle((0, 0), (1, 0), (0, 1)) + arc((0, 2), -90, -30, 0.45, r'$60^\circ$', 0.78) + arc((2 * 3 ** 0.5, 0), 150, 180, 0.7, r'$30^\circ$', 1.0))))

npl = 1.49
cpl, cpw = crit(npl), crit(npl, NW)
Q.append(sq(T, 2,
    r'單車的反光器由許多細小的直角等腰塑膠稜鏡（折射率 1.49）組成。圖中顯示一條光線垂直射入其中一塊稜鏡的斜邊面 PQ，在兩個短邊面反射後，再由 PQ 射出。',
    r'A bicycle reflector is made of many small right-angled isosceles plastic prisms (refractive index 1.49). The figure shows a ray entering the hypotenuse face PQ of one prism normally; it is reflected at the two shorter faces and then leaves through PQ.',
    [P(1, 1, r'光線在每個短邊面的入射角是多少？', r'What is the angle of incidence at each shorter face?', r'$45^\circ$ \quad 1A', r'$45^\circ$ \quad 1A', '1A'),
     P(2, 3, r'求臨界角，並解釋為何光線在短邊面發生全內反射。', r'Find the critical angle and explain why the ray is totally internally reflected at the shorter faces.',
       r'$C=\sin^{-1}\dfrac{1}{1.49}=%s$ \quad 1A\\光由塑膠射向空氣，且 $45^\circ>C$ \quad 1' % dg(cpl),
       r'$C=\sin^{-1}\dfrac{1}{1.49}=%s$ \quad 1A\\Light goes from plastic to air and $45^\circ>C$ \quad 1' % dg(cpl), '1A+1'),
     P(1, 2, r'射出的光線與射入的光線方向有何關係？', r'How is the direction of the emerging ray related to that of the incoming ray?',
       r'方向相反（互相平行，轉向 $180^\circ$），光被送回光源方向 \quad 1', r'Opposite (parallel, turned through $180^\circ$); the light is sent back towards the source \quad 1', '1'),
     P(3, 4, r'若稜鏡背面（短邊面）沾滿了水（折射率 1.33），反光器還能有效反光嗎？以計算支持你的答案。',
       r'If the back (shorter) faces of the prism are covered with water (refractive index 1.33), will the reflector still work well? Support your answer with a calculation.',
       r'塑膠–水臨界角 $=\sin^{-1}\dfrac{1.33}{1.49}$ \quad 1M\\$=%s$ \quad 1A\\大於 $45^\circ$，不會全內反射，光從背面漏出，反光器失效 \quad 1' % dg(cpw),
       r'Plastic–water critical angle $=\sin^{-1}\dfrac{1.33}{1.49}$ \quad 1M\\$=%s$ \quad 1A\\This is greater than $45^\circ$, so there is no total internal reflection; light escapes through the back and the reflector fails \quad 1' % dg(cpw), '1M+1A+1')],
    fig=fig_tr([(0, 0), (3, 0), (1.5, 1.5)], (1.0, -1.3), (0, 1), npl, ext=1.3, nidx=(1, 2),
               labs=[((0, 0), 'P', 'below left'), ((3, 0), 'Q', 'below right')],
               extra=rangle((1.5, 1.5), (-0.7071, -0.7071), (0.7071, -0.7071)))))


# ---------- S ----------
n = 1.65
Q.append(s(T, 1, 2, 3,
    r'某種塑膠的折射率為 1.65。求塑膠–空氣界面的臨界角。',
    r'A plastic has a refractive index of 1.65. Find the critical angle for the plastic–air boundary.',
    r'$\sin C=\dfrac{1}{1.65}$ \quad 1M\\$C=%s$ \quad 1A' % dg(crit(n)),
    r'$\sin C=\dfrac{1}{1.65}$ \quad 1M\\$C=%s$ \quad 1A' % dg(crit(n))))

C0 = 43.5
Q.append(s(T, 1, 2, 3,
    r'某種透明物料與空氣界面的臨界角為 $43.5^\circ$。求物料的折射率。',
    r'The critical angle for the boundary between a transparent material and air is $43.5^\circ$. Find the refractive index of the material.',
    r'$n=\dfrac{1}{\sin43.5^\circ}$ \quad 1M\\$=%s$ \quad 1A' % sf(1 / sind(C0)),
    r'$n=\dfrac{1}{\sin43.5^\circ}$ \quad 1M\\$=%s$ \quad 1A' % sf(1 / sind(C0))))

Q.append(s(T, 2, 2, 3,
    r'一塊玻璃（折射率 1.58）浸在水（折射率 1.33）中。求玻璃–水界面的臨界角，並指出光要由哪一種介質射向另一種介質才可能發生全內反射。',
    r'A glass block (refractive index 1.58) is immersed in water (refractive index 1.33). Find the critical angle for the glass–water boundary, and state in which direction light must travel for total internal reflection to be possible.',
    r'$\sin C=\dfrac{1.33}{1.58}$，$C=%s$ \quad 1A\\光要由玻璃射向水 \quad 1' % dg(crit(1.58, NW)),
    r'$\sin C=\dfrac{1.33}{1.58}$, $C=%s$ \quad 1A\\Light must travel from the glass towards the water \quad 1' % dg(crit(1.58, NW))))

h, nl = 0.90, 1.40
c_ = crit(nl)
Q.append(s(T, 2, 3, 4,
    r'一個細小光源放在某液體（折射率 1.40）中，在液面下 0.90 m。光只能從液面上一個圓形範圍射出。求這個圓形範圍的半徑。',
    r'A small light source is 0.90 m below the surface of a liquid of refractive index 1.40. Light emerges only through a circular region of the surface. Find the radius of this region.',
    r'$C=\sin^{-1}\dfrac{1}{1.40}=%s$ \quad 1A\\$r=0.90\tan%s$ \quad 1M\\$=%s$ m \quad 1A' % (dg(c_), dg(c_), sf(h * tand(c_))),
    r'$C=\sin^{-1}\dfrac{1}{1.40}=%s$ \quad 1A\\$r=0.90\tan%s$ \quad 1M\\$=%s$ m \quad 1A' % (dg(c_), dg(c_), sf(h * tand(c_)))))

n1, n2 = 1.57, 1.49
c_ = crit(n1, n2)
Q.append(s(T, 3, 3, 4,
    r'一條筆直光纖的纖芯折射率為 1.57，包層折射率為 1.49。纖芯內的光線要在纖芯–包層界面發生全內反射，光線與光纖軸所成的角最大是多少？',
    r'A straight optical fibre has a core of refractive index 1.57 and a cladding of refractive index 1.49. For a ray in the core to be totally internally reflected at the core–cladding boundary, what is the maximum angle between the ray and the axis of the fibre?',
    r'$C=\sin^{-1}\dfrac{1.49}{1.57}$ \quad 1M\\$=%s$ \quad 1A\\最大角 $=90^\circ-C=%s$ \quad 1A' % (dg(c_), dg(90 - c_)),
    r'$C=\sin^{-1}\dfrac{1.49}{1.57}$ \quad 1M\\$=%s$ \quad 1A\\Maximum angle $=90^\circ-C=%s$ \quad 1A' % (dg(c_), dg(90 - c_))))

r_ = snell(1.5, 40, 1.0)
Q.append(s(T, 2, 3, 4,
    r'玻璃（折射率 1.50）內的一條光線以入射角 $40^\circ$ 射到玻璃–空氣界面，部分反射，部分折射。求折射角，以及反射光線與折射光線之間的夾角。',
    r'A ray in glass (refractive index 1.50) strikes a glass–air boundary at an angle of incidence of $40^\circ$. Part of it is reflected and part is refracted. Find the angle of refraction and the angle between the reflected and refracted rays.',
    r'$\sin r=1.50\sin40^\circ$ \quad 1M\\$r=%s$ \quad 1A\\夾角 $=180^\circ-40^\circ-%s=%s$ \quad 1A' % (dg(r_), dg(r_), dg(180 - 40 - float(dp(r_, 1)))),
    r'$\sin r=1.50\sin40^\circ$ \quad 1M\\$r=%s$ \quad 1A\\Angle $=180^\circ-40^\circ-%s=%s$ \quad 1A' % (dg(r_), dg(r_), dg(180 - 40 - float(dp(r_, 1))))))

r1 = snell(1.0, 50, 1.5)
i2 = 60 - float(dp(r1, 1))
e2 = snell(1.5, i2, 1.0)
Q.append(s(T, 3, 3, 4,
    r'一條光線以入射角 $50^\circ$ 射到等邊玻璃稜鏡（折射率 1.50）的一個面上，折射後射到第二個面。光線在第二個面的入射角等於 $60^\circ$ 減去在第一個面的折射角。求光線在第二個面射出時的折射角。',
    r'A ray strikes one face of an equilateral glass prism (refractive index 1.50) at an angle of incidence of $50^\circ$ and is refracted towards a second face. Its angle of incidence at the second face equals $60^\circ$ minus its angle of refraction at the first face. Find the angle of refraction as the ray leaves the second face.',
    r'第一面：$\sin r_1=\dfrac{\sin50^\circ}{1.50}$，$r_1=%s$ \quad 1A\\第二面入射角 $=60^\circ-%s=%s$（小於臨界角 $%s$）\quad 1M\\$\sin r_2=1.50\sin%s$，$r_2=%s$ \quad 1A' % (dg(r1), dg(r1), dg(i2), dg(crit(1.5)), dg(i2), dg(e2)),
    r'First face: $\sin r_1=\dfrac{\sin50^\circ}{1.50}$, $r_1=%s$ \quad 1A\\Angle of incidence at second face $=60^\circ-%s=%s$ (less than the critical angle $%s$) \quad 1M\\$\sin r_2=1.50\sin%s$, $r_2=%s$ \quad 1A' % (dg(r1), dg(r1), dg(i2), dg(crit(1.5)), dg(i2), dg(e2))))


# =====================================================================
# 量度折射率的實驗 exp
# =====================================================================
T = 'exp'

i_, r_ = 90 - 35, 90 - 57
n = sind(i_) / sind(r_)
Q.append(mc(T, 1,
    r'在玻璃塊實驗中，學生量得入射光線與玻璃塊表面成 $35^\circ$，折射光線與玻璃塊表面成 $57^\circ$。玻璃的折射率是多少？',
    r'In a glass-block experiment, a student finds that the incident ray makes $35^\circ$ with the surface of the block and the refracted ray makes $57^\circ$ with the surface. What is the refractive index of the glass?',
    sf(n), [sf(sind(57) / sind(35)), sf(sind(r_) / sind(i_)), sf(i_ / r_)],
    r'入射角和折射角都要由法線量起：$i=90^\circ-35^\circ=55^\circ$，$r=90^\circ-57^\circ=33^\circ$。$n=\dfrac{\sin55^\circ}{\sin33^\circ}=%s$。%s 是直接用與表面所成的角；%s 是把比例倒轉；%s 是用角度相除而不是正弦相除。' % (sf(n), sf(sind(57) / sind(35)), sf(sind(r_) / sind(i_)), sf(i_ / r_)),
    r'Both angles must be measured from the normal: $i=90^\circ-35^\circ=55^\circ$, $r=90^\circ-57^\circ=33^\circ$. $n=\dfrac{\sin55^\circ}{\sin33^\circ}=%s$. %s uses the angles with the surface directly; %s inverts the ratio; %s divides the angles instead of their sines.' % (sf(n), sf(sind(57) / sind(35)), sf(sind(r_) / sind(i_)), sf(i_ / r_))))

xs = [0.15, 0.30, 0.45, 0.60, 0.75, 0.90]
ys = [0.10, 0.21, 0.29, 0.41, 0.50, 0.59]
Q.append(mc(T, 2,
    r'學生讓光由空氣射入一塊玻璃，量度多組入射角 $i$ 和折射角 $r$，並繪畫 $\sin r$ 對 $\sin i$ 的線圖，如下所示。玻璃的折射率是多少？',
    r'A student shines light from air into a glass block, measures several pairs of the angle of incidence $i$ and the angle of refraction $r$, and plots a graph of $\sin r$ against $\sin i$ as shown. What is the refractive index of the glass?',
    '1.50', ['0.67', '0.33', '1.67'],
    r'$\sin i=n\sin r$，所以 $\sin r=\dfrac{1}{n}\sin i$，斜率 $=\dfrac{0.60}{0.90}=0.67=\dfrac{1}{n}$，$n=1.50$。0.67 是斜率本身（此圖的縱軸是 $\sin r$）；0.33 是 $1-$ 斜率；1.67 是 $1+$ 斜率。',
    r'$\sin i=n\sin r$, so $\sin r=\dfrac{1}{n}\sin i$ and the slope $=\dfrac{0.60}{0.90}=0.67=\dfrac{1}{n}$, giving $n=1.50$. 0.67 is the slope itself (the vertical axis here is $\sin r$); 0.33 is $1-$slope; 1.67 is $1+$slope.',
    fig=graph(xs, ys, r'$\sin i$', r'$\sin r$', 1.0, 0.7, 0.05, 0.05, c=0.34, line=(0, 0, 0.9, 0.6), xt=2, yt=2)))

Q.append(mc(T, 1,
    r'在用光線箱和玻璃塊量度折射率的實驗中，學生在每條光線上點兩個點，再把兩點連成直線來代表光線。為甚麼兩個點要盡量相隔遠一些？',
    r'In an experiment to measure refractive index with a ray box and a glass block, a student marks two dots on each ray and joins them to represent the ray. Why should the two dots be as far apart as possible?',
    ('令畫出的光線方向較準確', 'So that the direction of the drawn ray is more accurate'),
    [('令光線較光亮', 'So that the ray is brighter'), ('令玻璃塊不會移動', 'So that the glass block does not move'),
     ('令折射角較大', 'So that the angle of refraction is larger')],
    r'點的位置總有少許誤差；兩點相隔越遠，同樣的位置誤差對直線方向（即量得的角度）影響越小。其他選項與點的距離無關。',
    r'Each dot has a small position error; the farther apart the dots, the smaller the effect of this error on the direction of the line (and hence on the measured angle). The other options have nothing to do with the spacing of the dots.'))

Q.append(mc(T, 1,
    r'在用半圓形玻璃塊量度臨界角的實驗中，光線要沿半徑射向平面的圓心 O。這樣做的原因是甚麼？',
    r'In an experiment to measure the critical angle using a semicircular glass block, the ray is directed along a radius towards the centre O of the flat face. What is the reason for this?',
    ('光線沿法線射到曲面，在曲面不偏折，只在平面 O 點折射', 'The ray meets the curved surface along the normal, so it does not bend there and is refracted only at O on the flat face'),
    [('令光線較容易在曲面發生全內反射', 'So that the ray is more easily totally internally reflected at the curved surface'),
     ('因為玻璃塊在圓心最厚', 'Because the block is thickest at the centre'),
     ('令反射光線最光亮', 'So that the reflected ray is the brightest')],
    r'半徑垂直於圓周，所以沿半徑的光線以入射角 $0^\circ$ 射到曲面，不會偏折。這樣光線在 O 點的入射角便等於量角器量得的角，結果不受曲面的折射影響。',
    r'A radius is perpendicular to the circular surface, so a ray along a radius meets the curved surface at $0^\circ$ incidence and is not bent. The angle of incidence at O then equals the angle read on the protractor and is not affected by refraction at the curved surface.'))

Cs = [41, 42, 40]
Cm = sum(Cs) / 3
n = 1 / sind(Cm)
Q.append(mc(T, 2,
    r'學生用半圓形玻璃塊量度臨界角三次，結果分別為 $41^\circ$、$42^\circ$ 和 $40^\circ$。由此求得玻璃的折射率是多少？',
    r'A student measures the critical angle of a semicircular glass block three times and obtains $41^\circ$, $42^\circ$ and $40^\circ$. What is the refractive index of the glass found from these results?',
    sf(n), [sf(sind(Cm)), sf(1 / cosd(Cm)), sf(1 / tand(Cm))],
    r'平均臨界角 $C=41.0^\circ$，$n=\dfrac{1}{\sin C}=\dfrac{1}{\sin41.0^\circ}=%s$。%s 是 $\sin C$；%s 誤用了 cos；%s 誤用了 tan。' % (sf(n), sf(sind(Cm)), sf(1 / cosd(Cm)), sf(1 / tand(Cm))),
    r'Mean critical angle $C=41.0^\circ$, $n=\dfrac{1}{\sin C}=\dfrac{1}{\sin41.0^\circ}=%s$. %s is $\sin C$; %s wrongly uses cos; %s wrongly uses tan.' % (sf(n), sf(sind(Cm)), sf(1 / cosd(Cm)), sf(1 / tand(Cm)))))

Q.append(mc(T, 1,
    r'在用光線箱和玻璃塊量度折射率的實驗中，下列哪些做法可提高結果的準確度？\\(1) 用多個不同的入射角，繪畫 $\sin i$ 對 $\sin r$ 的線圖，由斜率求折射率\\(2) 用較窄的光線\\(3) 在每條光線上點的兩個點盡量靠近',
    r'In an experiment to measure refractive index with a ray box and a glass block, which of the following would improve the accuracy of the result?\\(1) using several different angles of incidence, plotting $\sin i$ against $\sin r$ and finding the refractive index from the slope\\(2) using a narrower ray\\(3) marking the two dots on each ray as close together as possible',
    st('12'), [st('1'), st('123'), st('23')],
    r'(1) 多組數據畫線圖可減少隨機誤差。(2) 窄光線的位置和方向較易準確標示。(3) 錯：兩點應相隔遠一些，方向才準確。',
    r'(1) Using many sets of data and a graph reduces random errors. (2) A narrow ray can be marked more precisely. (3) Wrong: the dots should be far apart for an accurate direction.'))


def fig_grid(nx, ny, yb, O, A, B, extra='', c=0.42, ybot=0):
    """方格（正方形）光線圖：y < yb 為玻璃。A→O 入射，O→B 折射。座標以格為單位。"""
    b = PIC + r'\begin{scope}[scale=%.3f]' % c
    b += r'\fill[gray!18] (0,%d) rectangle (%d,%d);' % (ybot, nx, yb)
    b += r'\draw[gray!45,line width=0.3pt] (0,0) grid (%d,%d);' % (nx, ny)
    b += r'\draw[thick] (0,%d) -- (%d,%d);' % (yb, nx, yb)
    if ybot:
        b += r'\draw[thick] (0,%d) -- (%d,%d);' % (ybot, nx, ybot)
    b += r'\draw[dashed] (%d,%.1f) -- (%d,%.1f);' % (O[0], max(0, O[1] - 4.5), O[0], min(ny, O[1] + 4.5))
    b += ray(A[0], A[1], O[0], O[1]) + ray(O[0], O[1], B[0], B[1])
    b += r'\fill (%d,%d) circle (0.12); \node[above right] at (%d,%d) {O};' % (O + O)
    b += extra
    b += r'\end{scope}'
    return b + END


ix, iy, rx, ry = 3, 4, 2, 5
si, sr = ix / math.hypot(ix, iy), rx / math.hypot(rx, ry)
n = si / sr
Q.append(mc(T, 2,
    r'下圖畫在正方形方格紙上，顯示一條光線由空氣射入玻璃（灰色部分）時，在 O 點的入射光線和折射光線，虛線為法線。玻璃的折射率是多少？',
    r'The figure, drawn on square grid paper, shows the incident ray and the refracted ray at O when a ray passes from air into glass (shaded). The dashed line is the normal. What is the refractive index of the glass?',
    sf(n), [sf((ix / iy) / (rx / ry)), sf(sr / si), sf(atand(ix / iy) / atand(rx / ry))],
    r'由方格：入射光線橫 3 格、直 4 格，$\sin i=\dfrac{3}{5}=0.600$；折射光線橫 2 格、直 5 格，$\sin r=\dfrac{2}{\sqrt{29}}=%s$。$n=\dfrac{0.600}{%s}=%s$。%s 是用了 tan 的比；%s 是把比例倒轉；%s 是用角度相除。' % (sf(sr), sf(sr), sf(n), sf((ix / iy) / (rx / ry)), sf(sr / si), sf(atand(ix / iy) / atand(rx / ry))),
    r'From the grid: the incident ray goes 3 squares across and 4 down, $\sin i=\dfrac{3}{5}=0.600$; the refracted ray goes 2 across and 5 down, $\sin r=\dfrac{2}{\sqrt{29}}=%s$. $n=\dfrac{0.600}{%s}=%s$. %s uses the ratio of tangents; %s inverts the ratio; %s divides the angles.' % (sf(sr), sf(sr), sf(n), sf((ix / iy) / (rx / ry)), sf(sr / si), sf(atand(ix / iy) / atand(rx / ry))),
    fig=fig_grid(10, 9, 5, (4, 5), (1, 9), (6, 0))))

n8 = sind(30) / sind(19.5)
r8 = asind(sind(70) / n8)
Q.append(mc(T, 3,
    r'學生讓光由空氣射入一塊塑膠，當入射角為 $30^\circ$ 時，折射角為 $19.5^\circ$。若入射角改為 $70^\circ$，折射角是多少？',
    r'A student shines light from air into a plastic block. When the angle of incidence is $30^\circ$, the angle of refraction is $19.5^\circ$. If the angle of incidence is changed to $70^\circ$, what is the angle of refraction?',
    r'$%s$' % dg(r8), [r'$%s$' % dg(19.5 * 70 / 30), r'$%s$' % dg(crit(n8)), r'$%s$' % dg(70 / n8)],
    r'$n=\dfrac{\sin30^\circ}{\sin19.5^\circ}=%s$。$\sin r=\dfrac{\sin70^\circ}{%s}$，$r=%s$。$%s$ 誤以為折射角與入射角成正比；$%s$ 是臨界角；$%s$ 是把入射角直接除以 $n$。' % (sf(n8), sf(n8), dg(r8), dg(19.5 * 70 / 30), dg(crit(n8)), dg(70 / n8)),
    r'$n=\dfrac{\sin30^\circ}{\sin19.5^\circ}=%s$. $\sin r=\dfrac{\sin70^\circ}{%s}$, $r=%s$. $%s$ wrongly assumes $r$ is proportional to $i$; $%s$ is the critical angle; $%s$ divides the angle of incidence directly by $n$.' % (sf(n8), sf(n8), dg(r8), dg(19.5 * 70 / 30), dg(crit(n8)), dg(70 / n8))))

Q.append(mc(T, 2,
    r'學生由實驗數據繪畫 $\sin i$ 對 $\sin r$ 的線圖，得到一條直線，但直線不通過原點。下列哪一項最可能是原因？',
    r'A student plots $\sin i$ against $\sin r$ from experimental data and obtains a straight line that does not pass through the origin. Which of the following is the most likely reason?',
    ('每次量角都有相同的系統誤差，例如所畫的法線不垂直於玻璃塊表面', 'There is the same systematic error in every angle measured, e.g. the normal drawn is not perpendicular to the surface of the block'),
    [('讀量角器時有隨機誤差', 'There are random errors in reading the protractor'), ('玻璃的折射率隨入射角改變', 'The refractive index of the glass changes with the angle of incidence'),
     ('所用的光線太光亮', 'The ray used is too bright')],
    r'理論上 $\sin i=n\sin r$，線應通過原點。若每個角都有相同方向的偏差（系統誤差），整條線便會移位而有截距。隨機誤差只會令數據點散布在直線兩旁；折射率不會隨入射角改變。',
    r'Theory gives $\sin i=n\sin r$, a line through the origin. If every angle has an error in the same direction (a systematic error), the whole line shifts and has an intercept. Random errors only scatter the points about the line; the refractive index does not depend on the angle of incidence.'))

n10 = sind(80) / sind(40)
c10b = crit(n10)
Q.append(mc(T, 2,
    r'在半圓形玻璃塊實驗中，光線沿半徑射向圓心 O。當光線在玻璃內的入射角為 $40^\circ$ 時，射出空氣的折射角為 $80^\circ$。玻璃的臨界角是多少？',
    r'In a semicircular glass block experiment, a ray is directed along a radius towards the centre O. When the angle of incidence in the glass is $40^\circ$, the angle of refraction in air is $80^\circ$. What is the critical angle of the glass?',
    r'$%s$' % dg(c10b), [r'$50.0^\circ$', r'$%s$' % dg(90 - c10b), r'$%s$' % dg(40 * 90 / 80)],
    r'$n=\dfrac{\sin80^\circ}{\sin40^\circ}=%s$，$\sin C=\dfrac{1}{n}=\dfrac{\sin40^\circ}{\sin80^\circ}$，$C=%s$（比 $40^\circ$ 稍大，合理）。$50.0^\circ$ 是 $90^\circ-40^\circ$；$%s$ 是 $90^\circ-C$；$%s$ 誤以為角度成正比（$\dfrac{C}{90^\circ}=\dfrac{40^\circ}{80^\circ}$）。' % (sf(n10), dg(c10b), dg(90 - c10b), dg(40 * 90 / 80)),
    r'$n=\dfrac{\sin80^\circ}{\sin40^\circ}=%s$, $\sin C=\dfrac{1}{n}=\dfrac{\sin40^\circ}{\sin80^\circ}$, $C=%s$ (slightly larger than $40^\circ$, which is reasonable). $50.0^\circ$ is $90^\circ-40^\circ$; $%s$ is $90^\circ-C$; $%s$ wrongly assumes the angles are proportional ($\dfrac{C}{90^\circ}=\dfrac{40^\circ}{80^\circ}$).' % (sf(n10), dg(c10b), dg(90 - c10b), dg(40 * 90 / 80))))

Q.append(mc(T, 2,
    r'學生用大頭針追蹤一條穿過長方形玻璃塊的光線。下列哪些是正確的？\\(1) 射出的光線與射入的光線平行。\\(2) 玻璃塊越厚，射出光線相對入射光線的側向位移越大。\\(3) 射出的光線與射入的光線在同一直線上。',
    r'A student uses pins to trace a ray passing through a rectangular glass block. Which of the following are correct?\\(1) The emergent ray is parallel to the incident ray.\\(2) The thicker the block, the larger the lateral displacement of the emergent ray from the incident ray.\\(3) The emergent ray lies on the same straight line as the incident ray.',
    st('12'), [st('1'), st('13'), st('123')],
    r'兩個表面平行，光線在第二個表面的入射角等於在第一個表面的折射角，所以射出角等於原來的入射角，射出光線與入射光線平行 (1)。但光線在玻璃內偏折，所以有側向位移，玻璃越厚位移越大 (2)；除非入射角為 $0^\circ$，兩者不在同一直線上 (3)。',
    r'The faces are parallel, so the angle of incidence at the second face equals the angle of refraction at the first; the emergent angle equals the original angle of incidence and the emergent ray is parallel to the incident ray (1). The ray is bent inside the block, so it is displaced sideways, more so for a thicker block (2). Unless the angle of incidence is $0^\circ$, the two rays are not on the same line (3).'))

ii = [20, 40, 60]
rr_ = [14.6, 28.4, 40.0]
ratios = [sind(a) / sind(b) for a, b in zip(ii, rr_)]
nmean = sum(ratios) / 3
nang = sum(a / b for a, b in zip(ii, rr_)) / 3
ntan = sum(tand(a) / tand(b) for a, b in zip(ii, rr_)) / 3
Q.append(mc(T, 2,
    r'學生讓光由空氣射入某透明液體，結果如下表所示。由這些數據求得液體的折射率最接近下列哪一個數值？',
    r'A student shines light from air into a transparent liquid and obtains the results shown in the table. Which of the following is closest to the refractive index of the liquid found from these data?',
    sf(nmean), [sf(nang), sf(1 / nmean), sf(ntan)],
    r'每組 $\dfrac{\sin i}{\sin r}$：%s，平均 $n=%s$。%s 是 $\dfrac{i}{r}$ 的平均（角度不可直接相除）；%s 是倒數；%s 是 $\dfrac{\tan i}{\tan r}$ 的平均。' % ('、'.join(sf(x) for x in ratios), sf(nmean), sf(nang), sf(1 / nmean), sf(ntan)),
    r'For each set $\dfrac{\sin i}{\sin r}$: %s; mean $n=%s$. %s is the mean of $\dfrac{i}{r}$ (angles cannot be divided directly); %s is the reciprocal; %s is the mean of $\dfrac{\tan i}{\tan r}$.' % (', '.join(sf(x) for x in ratios), sf(nmean), sf(nang), sf(1 / nmean), sf(ntan)),
    fig_zh=table([(r'入射角 $i$', [r'$%d^\circ$' % a for a in ii]), (r'折射角 $r$', [r'$%s^\circ$' % dp(b, 1) for b in rr_])], hw=2.4, cw=1.4),
    fig_en=table([(r'angle of incidence $i$', [r'$%d^\circ$' % a for a in ii]), (r'angle of refraction $r$', [r'$%s^\circ$' % dp(b, 1) for b in rr_])], hw=4.0, cw=1.4)))

Q.append(mc(T, 2,
    r'在量度折射率的實驗中，量角器的讀數不確定度約為 $\pm1^\circ$。為甚麼實驗時宜用較大的入射角（但不要太接近 $90^\circ$）？',
    r'In an experiment to measure refractive index, the uncertainty in each protractor reading is about $\pm1^\circ$. Why is it better to use fairly large angles of incidence (but not too close to $90^\circ$)?',
    (r'角度較大時，$\pm1^\circ$ 的不確定度所佔的百分比較小', r'For larger angles, an uncertainty of $\pm1^\circ$ is a smaller percentage of the angle'),
    [('只有入射角大時才會發生折射', 'Refraction only occurs at large angles of incidence'),
     ('折射率在入射角大時較大', 'The refractive index is larger at large angles of incidence'),
     ('入射角大時光線較光亮', 'The ray is brighter at large angles of incidence')],
    r'例如 $10^\circ\pm1^\circ$ 的百分誤差是 10%，$50^\circ\pm1^\circ$ 只有 2%，所以較大的角可令 $\sin i$ 和 $\sin r$ 較準確。折射率與入射角無關；任何非零入射角都會有折射。',
    r'For example, $10^\circ\pm1^\circ$ is a 10% error but $50^\circ\pm1^\circ$ is only 2%, so larger angles give more accurate values of $\sin i$ and $\sin r$. The refractive index does not depend on the angle of incidence, and refraction occurs at any non-zero angle.'))

n14 = 1.48
r14 = snell(n14, 35, 1.0)
Q.append(mc(T, 2,
    r'學生由 $\sin i$ 對 $\sin r$ 線圖（光由空氣射入玻璃）求得斜率為 1.48。若玻璃內的一條光線以入射角 $35^\circ$ 射到玻璃–空氣界面，射出空氣的折射角是多少？',
    r'From a graph of $\sin i$ against $\sin r$ (light passing from air into glass), a student finds the slope to be 1.48. If a ray in the glass strikes the glass–air boundary at an angle of incidence of $35^\circ$, what is the angle of refraction in air?',
    r'$%s$' % dg(r14), [r'$%s$' % dg(asind(sind(35) / n14)), r'$%s$' % dg(35 * n14), r'$%s$' % dg(crit(n14))],
    r'斜率即折射率 $n=1.48$。光由玻璃射入空氣：$1.48\sin35^\circ=\sin r$，$r=%s$（$35^\circ$ 小於臨界角 $%s$，所以有折射）。$%s$ 把 $n$ 用錯了方向；$%s$ 是把角度乘以 $n$；$%s$ 是臨界角。' % (dg(r14), dg(crit(n14)), dg(asind(sind(35) / n14)), dg(35 * n14), dg(crit(n14))),
    r'The slope is the refractive index, $n=1.48$. From glass to air: $1.48\sin35^\circ=\sin r$, $r=%s$ ($35^\circ$ is less than the critical angle $%s$, so refraction occurs). $%s$ uses $n$ the wrong way round; $%s$ multiplies the angle by $n$; $%s$ is the critical angle.' % (dg(r14), dg(crit(n14)), dg(asind(sind(35) / n14)), dg(35 * n14), dg(crit(n14)))))


def fig_semi(L, th, n, mode='gen', labs=None):
    """半圓形玻璃塊：平面在上 (y=0)，圓心 O。光線在玻璃內沿半徑射向 O，入射角 th。
    mode='crit'：折射光線沿平面；labs：{'p','q','t'} 角標籤。"""
    R = 1.9
    b = PIC + r'\fill[gray!15] (%.2f,0) arc[start angle=180,end angle=360,radius=%.2f] -- cycle;' % (-R, R)
    b += r'\draw[thick] (%.2f,0) arc[start angle=180,end angle=360,radius=%.2f] -- cycle;' % (-R, R)
    s0 = (-(R + 0.9) * sind(th), -(R + 0.9) * cosd(th))
    b += ray(s0[0], s0[1], 0, 0)
    b += r'\draw[dashed,gray] (0,%.2f) -- (0,1.6);' % (-R - 0.4)
    re = (1.9 * sind(th), -1.9 * cosd(th))
    b += ray(0, 0, *re, opt='thick,gray')
    if mode == 'crit':
        b += r'\draw[thick,-{Stealth[length=2.4mm]}] (0,0.04) -- (1.3,0.04); \draw[thick] (1.3,0.04) -- (2.6,0.04);'
    else:
        rr = snell(n, th, 1.0)
        b += ray(0, 0, 2.0 * sind(rr), 2.0 * cosd(rr))
    b += dot((0, 0))
    b += r'\node[above left] at (0,0) {O};'
    if labs:
        b += arc((0, 0), 270 - th, 270, 0.75, labs[0], 1.02)
        b += arc((0, 0), 180, 270 - th, 0.5, labs[1], 0.75)
        b += arc((0, 0), 0, 90, 0.42, labs[2], 0.65)
    return b + END


Q.append(mc(T, 1,
    r'在半圓形玻璃塊實驗中，光線沿半徑射向圓心 O，並慢慢增大入射角，直至折射光線剛好沿平面射出，如圖所示（虛線為法線）。圖中哪一個角等於臨界角？',
    r'In a semicircular glass block experiment, a ray is directed along a radius towards the centre O and the angle of incidence is increased slowly until the refracted ray just emerges along the flat face, as shown (the dashed line is the normal). Which angle in the figure is equal to the critical angle?',
    r'$q$', [r'$p$', r'$t$', r'$p+q$'],
    r'臨界角是光密介質內的入射光線與法線之間的角，即 $q$。$p$ 是入射光線與平面之間的角（$=90^\circ-q$）；$t$ 是折射角 $90^\circ$；$p+q=90^\circ$。',
    r'The critical angle is the angle between the incident ray in the denser medium and the normal, i.e. $q$. $p$ is the angle between the incident ray and the flat face ($=90^\circ-q$); $t$ is the angle of refraction, $90^\circ$; $p+q=90^\circ$.',
    fig=fig_semi('zh', 42, 1.5, mode='crit', labs=(r'$q$', r'$p$', r'$t$'))))


def fig_block(L, t_lab, x_lab, th, n, t=2.4, W=5.0, x0=1.2, i_lab=None):
    b = PIC + r'\fill[gray!15] (0,0) rectangle (%.2f,%.2f); \draw[thick] (0,0) rectangle (%.2f,%.2f);' % (W, t, W, t)
    rr = snell(1.0, th, n)
    O = (x0, t)
    s0 = (x0 - 1.5 * sind(th), t + 1.5 * cosd(th))
    X = (x0 + t * tand(rr), 0)
    b += ray(s0[0], s0[1], *O) + ray(*O, *X)
    b += ray(X[0], X[1], X[0] + 1.3 * sind(th), -1.3 * cosd(th))
    b += r'\draw[dashed,gray] (%.2f,%.2f) -- (%.2f,%.2f);' % (x0, t + 1.0, x0, -0.6)
    b += arc(O, 90, 90 + th, 0.6, i_lab or (r'$%d^\circ$' % th), 0.92)
    b += r'\node[below left] at (%.2f,0) {N};' % x0 + r'\node[above right] at (%.2f,%.2f) {O};' % (x0, t)
    b += dimv(-0.45, 0, t, t_lab, 'left')
    b += dimh(x0, X[0], -0.95, x_lab, 'below') + r'\draw[gray] (%.2f,-0.6) -- (%.2f,-1.1) (%.2f,0) -- (%.2f,-1.1);' % (x0, x0, X[0], X[0])
    return b + END


t16, x16 = 6.0, 3.2
r16 = atand(x16 / t16)
n16 = sind(45) / sind(r16)
Q.append(mc(T, 3,
    r'一條光線以入射角 $45^\circ$ 射到一塊厚 6.0 cm 的玻璃塊頂面上的 O 點。N 是底面上在 O 正下方的一點，光線在底面射出的位置與 N 相距 3.2 cm，如圖所示（不按比例）。玻璃的折射率是多少？',
    r'A ray strikes the top face of a glass block 6.0 cm thick at point O with an angle of incidence of $45^\circ$. N is the point on the bottom face directly below O. The ray leaves the bottom face 3.2 cm from N, as shown (not to scale). What is the refractive index of the glass?',
    sf(n16), [sf(sind(45) / (x16 / t16)), sf(45 / r16), sf(tand(45) / tand(r16))],
    r'$\tan r=\dfrac{3.2}{6.0}$，$r=%s$；$n=\dfrac{\sin45^\circ}{\sin%s}=%s$。%s 是誤把 $\dfrac{3.2}{6.0}$ 當作 $\sin r$；%s 是用角度相除；%s 是用 tan 相除。' % (dg(r16), dg(r16), sf(n16), sf(sind(45) / (x16 / t16)), sf(45 / r16), sf(tand(45) / tand(r16))),
    r'$\tan r=\dfrac{3.2}{6.0}$, $r=%s$; $n=\dfrac{\sin45^\circ}{\sin%s}=%s$. %s wrongly takes $\dfrac{3.2}{6.0}$ as $\sin r$; %s divides the angles; %s divides the tangents.' % (dg(r16), dg(r16), sf(n16), sf(sind(45) / (x16 / t16)), sf(45 / r16), sf(tand(45) / tand(r16))),
    fig=fig_block('zh', '6.0 cm', '3.2 cm', 45, n16)))


# ---------- SQ ----------
ii = [20, 30, 40, 50, 60, 70]
rr_ = [13, 19, 25, 30, 35, 38]
q40 = sind(40) / sind(25)
q70 = sind(70) / sind(38)
Q.append(sq(T, 1,
    r'學生用光線箱、長方形玻璃塊和量角器量度玻璃的折射率。他讓光由空氣射入玻璃塊，量得入射角 $i$ 和折射角 $r$，如下表所示。',
    r'A student uses a ray box, a rectangular glass block and a protractor to measure the refractive index of glass. He shines light from air into the block and measures the angle of incidence $i$ and the angle of refraction $r$, as shown in the table.',
    [P(2, 3, r'描述如何在紙上找出折射光線及量度 $r$。', r'Describe how to obtain the refracted ray on the paper and measure $r$.',
       r'在紙上描出玻璃塊的輪廓，標出光線的入射點和射出點，連起兩點便是玻璃內的折射光線 \quad 1\\在入射點畫垂直於表面的法線，用量角器量度折射光線與法線之間的角 \quad 1',
       r'Trace the outline of the block on the paper, mark where the ray enters and leaves the block, and join the two points to give the refracted ray inside \quad 1\\Draw the normal perpendicular to the surface at the point of incidence and measure the angle between the refracted ray and the normal with a protractor \quad 1', '1+1'),
     P(2, 3, r'計算 $i=40^\circ$ 和 $i=70^\circ$ 兩組數據的 $\dfrac{\sin i}{\sin r}$。', r'Calculate $\dfrac{\sin i}{\sin r}$ for the sets with $i=40^\circ$ and $i=70^\circ$.',
       r'$\dfrac{\sin40^\circ}{\sin25^\circ}=%s$ \quad 1A\\$\dfrac{\sin70^\circ}{\sin38^\circ}=%s$ \quad 1A' % (sf(q40), sf(q70)),
       r'$\dfrac{\sin40^\circ}{\sin25^\circ}=%s$ \quad 1A\\$\dfrac{\sin70^\circ}{\sin38^\circ}=%s$ \quad 1A' % (sf(q40), sf(q70)), '1A+1A'),
     P(1, 2, r'建議一個利用全部數據求折射率的方法。', r'Suggest a method of using all the data to find the refractive index.',
       r'繪畫 $\sin i$ 對 $\sin r$ 的線圖，畫出最佳擬合直線，其斜率即為折射率 \quad 1',
       r'Plot $\sin i$ against $\sin r$, draw the best-fit straight line, and its slope gives the refractive index \quad 1', '1'),
     P(1, 2, r'寫出一項提高準確度的預防措施。', r'State one precaution to improve accuracy.',
       r'用窄光線（或：光線上的點相隔遠一些／量角時視線垂直量角器／實驗時玻璃塊不可移動）\quad 1',
       r'Use a narrow ray (or: mark dots far apart on each ray / read the protractor straight on / do not move the block during the experiment) \quad 1', '1')],
    fig_zh=table([(r'$i$', [r'$%d^\circ$' % a for a in ii]), (r'$r$', [r'$%d^\circ$' % a for a in rr_])], hw=1.2, cw=1.2),
    fig_en=table([(r'$i$', [r'$%d^\circ$' % a for a in ii]), (r'$r$', [r'$%d^\circ$' % a for a in rr_])], hw=1.2, cw=1.2)))

xs = [0.12, 0.24, 0.35, 0.46, 0.57]
ys = [0.18, 0.34, 0.51, 0.66, 0.83]
sl = 0.87 / 0.60
r50 = asind(sind(50) / sl)
Q.append(sq(T, 2,
    r'學生讓光由空氣射入一塊透明塑膠，根據量得的入射角 $i$ 和折射角 $r$ 繪畫 $\sin i$ 對 $\sin r$ 的線圖，並畫出最佳擬合直線，如下所示。',
    r'A student shines light from air into a clear plastic block. From the measured angles of incidence $i$ and refraction $r$, she plots a graph of $\sin i$ against $\sin r$ and draws the best-fit straight line, as shown.',
    [P(2, 3, r'由線圖求塑膠的折射率。', r'Find the refractive index of the plastic from the graph.',
       r'斜率 $=\dfrac{0.87-0}{0.60-0}$ \quad 1M\\$n=%s$ \quad 1A' % sf(sl),
       r'Slope $=\dfrac{0.87-0}{0.60-0}$ \quad 1M\\$n=%s$ \quad 1A' % sf(sl), '1M+1A'),
     P(1, 2, r'為何最佳擬合直線應通過原點？', r'Why should the best-fit line pass through the origin?',
       r'$\sin i=n\sin r$，$\sin i$ 與 $\sin r$ 成正比（$i=0$ 時 $r=0$）\quad 1',
       r'$\sin i=n\sin r$, so $\sin i$ is directly proportional to $\sin r$ ($r=0$ when $i=0$) \quad 1', '1'),
     P(2, 3, r'預測當入射角為 $50^\circ$ 時的折射角。', r'Predict the angle of refraction when the angle of incidence is $50^\circ$.',
       r'$\sin r=\dfrac{\sin50^\circ}{%s}$ \quad 1M\\$r=%s$ \quad 1A' % (sf(sl), dg(r50)),
       r'$\sin r=\dfrac{\sin50^\circ}{%s}$ \quad 1M\\$r=%s$ \quad 1A' % (sf(sl), dg(r50)), '1M+1A'),
     P(1, 2, r'數據點分布在直線兩旁。寫出一個可能的誤差來源。', r'The data points are scattered on both sides of the line. State one possible source of error.',
       r'光線太闊，難以準確標出光線位置（或：讀量角器時的隨機誤差）\quad 1',
       r'The ray is too wide to mark its position precisely (or: random errors in reading the protractor) \quad 1', '1')],
    fig=graph(xs, ys, r'$\sin r$', r'$\sin i$', 0.7, 1.0, 0.05, 0.05, c=0.34, line=(0, 0, 0.66, 0.957), xt=2, yt=2)))

Cx = 42.5
nC = 1 / sind(Cx)
r30 = snell(nC, 30, 1.0)
Q.append(sq(T, 2,
    r'圖中顯示用半圓形玻璃塊量度臨界角的實驗。光線箱的光線沿半徑射向平面的圓心 O，在 O 點的入射角為 $\theta$，部分光線折射進入空氣，部分反射（虛線為法線）。',
    r'The figure shows an experiment to measure the critical angle using a semicircular glass block. A ray from a ray box is directed along a radius towards the centre O of the flat face. The angle of incidence at O is $\theta$; part of the light is refracted into air and part is reflected (the dashed line is the normal).',
    [P(2, 3, r'描述如何用這裝置量度臨界角。', r'Describe how to measure the critical angle with this set-up.',
       r'慢慢轉動玻璃塊（或光線箱）以增大 $\theta$，直至折射光線剛好沿平面射出 \quad 1\\量度此時入射光線與法線之間的角，即為臨界角 \quad 1',
       r'Slowly rotate the block (or the ray box) to increase $\theta$ until the refracted ray just emerges along the flat face \quad 1\\Measure the angle between the incident ray and the normal at this moment; this is the critical angle \quad 1', '1+1'),
     P(1, 2, r'為何光線要沿半徑射向 O？', r'Why must the ray be directed along a radius towards O?',
       r'光線沿法線射到曲面，在曲面不偏折 \quad 1', r'The ray meets the curved surface along the normal and is not bent there \quad 1', '1'),
     P(2, 3, r'學生量得臨界角為 $42.5^\circ$。求玻璃的折射率。', r'The student finds the critical angle to be $42.5^\circ$. Find the refractive index of the glass.',
       r'$n=\dfrac{1}{\sin42.5^\circ}$ \quad 1M\\$=%s$ \quad 1A' % sf(nC), r'$n=\dfrac{1}{\sin42.5^\circ}$ \quad 1M\\$=%s$ \quad 1A' % sf(nC), '1M+1A'),
     P(2, 3, r'預測當 $\theta=30^\circ$ 時，折射光線與法線所成的角。', r'Predict the angle between the refracted ray and the normal when $\theta=30^\circ$.',
       r'$\sin r=%s\sin30^\circ$ \quad 1M\\$r=%s$ \quad 1A' % (sf(nC), dg(r30)), r'$\sin r=%s\sin30^\circ$ \quad 1M\\$r=%s$ \quad 1A' % (sf(nC), dg(r30)), '1M+1A')],
    fig=fig_semi('zh', 25, 1.5, labs=None) .replace(END, arc((0, 0), 245, 270, 0.75, r'$\theta$', 1.02) + END)))

ix, iy, rx, ry = 4, 3, 2, 3
si, sr = ix / math.hypot(ix, iy), rx / math.hypot(rx, ry)
n4 = si / sr
Q.append(sq(T, 2,
    r'下圖畫在正方形方格紙上，顯示一條光線由空氣射入一塊長方形玻璃塊（灰色部分），在 O 點進入、在 X 點射出（虛線為 O 點的法線）。',
    r'The figure, drawn on square grid paper, shows a ray passing from air into a rectangular glass block (shaded). It enters at O and leaves at X (the dashed line is the normal at O).',
    [P(2, 3, r'利用方格求 $\sin i$ 和 $\sin r$，其中 $i$ 和 $r$ 分別為在 O 點的入射角和折射角。', r'Use the grid to find $\sin i$ and $\sin r$, where $i$ and $r$ are the angles of incidence and refraction at O.',
       r'$\sin i=\dfrac{4}{\sqrt{4^2+3^2}}=%s$ \quad 1A\\$\sin r=\dfrac{2}{\sqrt{2^2+3^2}}=%s$ \quad 1A' % (sf(si), sf(sr)),
       r'$\sin i=\dfrac{4}{\sqrt{4^2+3^2}}=%s$ \quad 1A\\$\sin r=\dfrac{2}{\sqrt{2^2+3^2}}=%s$ \quad 1A' % (sf(si), sf(sr)), '1A+1A'),
     P(1, 2, r'求玻璃的折射率。', r'Find the refractive index of the glass.',
       r'$n=\dfrac{%s}{%s}=%s$ \quad 1A' % (sf(si), sf(sr), sf(n4)), r'$n=\dfrac{%s}{%s}=%s$ \quad 1A' % (sf(si), sf(sr), sf(n4)), '1A'),
     P(2, 3, r'解釋為何在 X 點射出的光線與射入 O 點的光線平行。', r'Explain why the ray leaving at X is parallel to the ray entering at O.',
       r'兩個表面平行，光線在 X 點的入射角等於在 O 點的折射角 $r$ \quad 1\\由光的可逆性，射出角等於 $i$，所以兩光線平行 \quad 1',
       r'The two faces are parallel, so the angle of incidence at X equals the angle of refraction $r$ at O \quad 1\\By the reversibility of light, the emergent angle equals $i$, so the two rays are parallel \quad 1', '1+1'),
     P(1, 2, r'求這種玻璃的臨界角。', r'Find the critical angle of this glass.',
       r'$C=\sin^{-1}\dfrac{1}{%s}=%s$（接受 $%s$–$%s$）\quad 1A' % (sf(n4), dg(crit(float(sf(n4)))), dg(min(crit(n4), crit(float(sf(n4))))), dg(max(crit(n4), crit(float(sf(n4)))))), r'$C=\sin^{-1}\dfrac{1}{%s}=%s$ (accept $%s$–$%s$) \quad 1A' % (sf(n4), dg(crit(float(sf(n4)))), dg(min(crit(n4), crit(float(sf(n4))))), dg(max(crit(n4), crit(float(sf(n4)))))), '1A')],
    fig=fig_grid(13, 12, 9, (4, 9), (0, 12), (8, 3), ybot=3, c=0.36,
                 extra=ray(8, 3, 12, 0) + r'\fill (8,3) circle (0.12); \node[below left] at (8,3) {X};')))


def fig_tank(L, h_lab, x_lab, th, n, H=2.4):
    lab = {'zh': ('激光', '液體', '光點 S'), 'en': ('laser', 'liquid', 'spot S')}[L]
    rr = snell(1.0, th, n)
    b = PIC + r'\fill[gray!12] (-2.2,%.2f) rectangle (4.2,0); \draw[very thick] (-2.2,0.8) -- (-2.2,%.2f) -- (4.2,%.2f) -- (4.2,0.8);' % (-H, -H, -H)
    b += r'\draw (-2.2,0) -- (4.2,0); \node[below right] at (2.4,-0.05) {%s};' % lab[1]
    s0 = (-1.9 * sind(th), 1.9 * cosd(th))
    S_ = (H * tand(rr), -H)
    b += r'\draw[thick,fill=white,rotate around={%.1f:(%.3f,%.3f)}] (%.3f,%.3f) rectangle (%.3f,%.3f);' % (-th, s0[0], s0[1], s0[0] - 0.18, s0[1], s0[0] + 0.18, s0[1] + 0.7)
    b += r'\node[left] at (%.3f,%.3f) {%s};' % (s0[0] - 0.25, s0[1] + 0.3, lab[0])
    b += ray(s0[0], s0[1], 0, 0) + ray(0, 0, *S_)
    b += r'\draw[dashed,gray] (0,1.1) -- (0,%.2f);' % (-H)
    b += arc((0, 0), 90, 90 + th, 0.6, r'$%d^\circ$' % th, 0.9)
    b += dot((0, 0)) + r'\node[above right] at (0,0) {O};'
    b += dot(S_) + r'\node[above right] at (%.3f,%.3f) {%s};' % (S_[0], -H, lab[2])
    b += r'\node[above left] at (0,%.2f) {N};' % (-H)
    b += dimv(-0.75, -H, 0, h_lab, 'left') + dimh(0, S_[0], -H - 0.4, x_lab, 'below')
    return b + END


h5, x5 = 12.0, 8.2
r5 = atand(x5 / h5)
n5 = sind(50) / sind(r5)
Q.append(sq(T, 3,
    r'學生用激光量度某液體的折射率。激光以入射角 $50^\circ$ 射到液面上的 O 點，在缸底形成光點 S。N 是缸底在 O 正下方的一點。液體深 12.0 cm，NS = 8.2 cm，如圖所示（缸壁的影響可略去不計）。',
    r'A student uses a laser to measure the refractive index of a liquid. The laser beam strikes the liquid surface at O with an angle of incidence of $50^\circ$ and forms a spot S on the bottom of the tank. N is the point on the bottom directly below O. The liquid is 12.0 cm deep and NS = 8.2 cm, as shown (the effect of the tank walls can be ignored).',
    [P(2, 3, r'求折射角。', r'Find the angle of refraction.',
       r'$\tan r=\dfrac{8.2}{12.0}$ \quad 1M\\$r=%s$ \quad 1A' % dg(r5), r'$\tan r=\dfrac{8.2}{12.0}$ \quad 1M\\$r=%s$ \quad 1A' % dg(r5), '1M+1A'),
     P(2, 3, r'求液體的折射率。', r'Find the refractive index of the liquid.',
       r'$n=\dfrac{\sin50^\circ}{\sin%s}$ \quad 1M\\$=%s$ \quad 1A' % (dg(r5), sf(n5)), r'$n=\dfrac{\sin50^\circ}{\sin%s}$ \quad 1M\\$=%s$ \quad 1A' % (dg(r5), sf(n5)), '1M+1A'),
     P(2, 3, r'學生再加入液體，令液體深 18.0 cm，激光的入射角不變。求新的 NS（N 仍是缸底在新入射點正下方的一點）。',
       r'The student adds more liquid so that it is 18.0 cm deep, keeping the angle of incidence unchanged. Find the new distance NS (N is still the point on the bottom directly below the new point of incidence).',
       r'折射角不變：NS $=18.0\tan%s$ \quad 1M\\$=%s$ cm \quad 1A' % (dg(r5), sf(18.0 * x5 / h5)),
       r'The angle of refraction is unchanged: NS $=18.0\tan%s$ \quad 1M\\$=%s$ cm \quad 1A' % (dg(r5), sf(18.0 * x5 / h5)), '1M+1A'),
     P(1, 2, r'NS 的量度不確定度約為 $\pm0.1$ cm。建議一個減少 $n$ 的百分誤差的方法。', r'The uncertainty in measuring NS is about $\pm0.1$ cm. Suggest a way to reduce the percentage error in $n$.',
       r'用較深的液體（令 NS 較大），或用多個入射角重複實驗並繪畫 $\sin i$ 對 $\sin r$ 線圖 \quad 1',
       r'Use deeper liquid (so that NS is larger), or repeat with several angles of incidence and plot $\sin i$ against $\sin r$ \quad 1', '1')],
    **figs(fig_tank, '12.0 cm', '8.2 cm', 50, n5)))

xs = [0.10, 0.20, 0.30, 0.40, 0.50, 0.60]
ys = [0.15, 0.31, 0.44, 0.61, 0.74, 0.91]
Q.append(sq(T, 3,
    r'學生用半圓形玻璃塊研究光由玻璃射入空氣的折射。光線沿半徑射向圓心 O，$i$ 為玻璃內的入射角，$r$ 為空氣中的折射角。她繪畫 $\sin r$ 對 $\sin i$ 的線圖，如下所示。當 $\sin i$ 大於約 0.67 時，她找不到折射光線。',
    r'A student uses a semicircular glass block to study refraction of light from glass into air. The ray is directed along a radius towards the centre O; $i$ is the angle of incidence in the glass and $r$ is the angle of refraction in air. She plots $\sin r$ against $\sin i$ as shown. When $\sin i$ is greater than about 0.67, she cannot find any refracted ray.',
    [P(2, 3, r'由線圖求玻璃的折射率。', r'Find the refractive index of the glass from the graph.',
       r'$\sin r=n\sin i$，斜率 $=\dfrac{0.90}{0.60}$ \quad 1M\\$n=1.50$ \quad 1A',
       r'$\sin r=n\sin i$, slope $=\dfrac{0.90}{0.60}$ \quad 1M\\$n=1.50$ \quad 1A', '1M+1A'),
     P(1, 2, r'解釋為何 $\sin i$ 大於約 0.67 時找不到折射光線。', r'Explain why no refracted ray is found when $\sin i$ is greater than about 0.67.',
       r'此時 $i$ 大於臨界角，光線發生全內反射 \quad 1', r'Then $i$ is greater than the critical angle and the ray is totally internally reflected \quad 1', '1'),
     P(2, 3, r'利用線圖求臨界角。', r'Use the graph to find the critical angle.',
       r'在臨界角時 $\sin r=1$，由直線得 $\sin C=\dfrac{1}{1.50}=0.667$ \quad 1M\\$C=%s$ \quad 1A' % dg(crit(1.5)),
       r'At the critical angle $\sin r=1$; from the line $\sin C=\dfrac{1}{1.50}=0.667$ \quad 1M\\$C=%s$ \quad 1A' % dg(crit(1.5)), '1M+1A'),
     P(1, 2, r'若改用折射率較大的玻璃，線圖會有甚麼不同？', r'How would the graph differ for a glass of larger refractive index?',
       r'直線較斜（斜率較大），並在較小的 $\sin i$ 便到達 $\sin r=1$（臨界角較小）\quad 1',
       r'The line is steeper (larger slope) and reaches $\sin r=1$ at a smaller $\sin i$ (smaller critical angle) \quad 1', '1')],
    fig=graph(xs, ys, r'$\sin i$', r'$\sin r$', 0.8, 1.0, 0.05, 0.05, c=0.34, line=(0, 0, 0.6667, 1.0), xt=2, yt=2)))

n7 = sind(55) / sind(34)
Q.append(sq(T, 1,
    r'學生用四枝大頭針和一塊長方形玻璃塊量度玻璃的折射率。她先在紙上描出玻璃塊的輪廓，在玻璃塊一邊插上大頭針 A 和 B 代表入射光線，再從玻璃塊另一邊觀察。',
    r'A student uses four pins and a rectangular glass block to measure the refractive index of glass. She first traces the outline of the block on the paper, inserts pins A and B on one side of the block to mark the incident ray, and then looks through the block from the other side.',
    [P(2, 3, r'描述她如何插上大頭針 C 和 D 以找出射出的光線。', r'Describe how she inserts pins C and D to locate the emergent ray.',
       r'從另一邊透過玻璃塊望向 A 和 B 的像，插上 C，令 C 與 A、B 的像成一直線 \quad 1\\再插上 D，令 D 與 C 及 A、B 的像成一直線；CD 便是射出的光線 \quad 1',
       r'Looking through the block at the images of A and B, insert C so that it is in line with the images of A and B \quad 1\\Then insert D in line with C and the images of A and B; CD gives the emergent ray \quad 1', '1+1'),
     P(1, 2, r'為何每對大頭針要相隔遠一些？', r'Why should the pins of each pair be placed far apart?',
       r'令所定的光線方向較準確 \quad 1', r'So that the direction of the ray is located more accurately \quad 1', '1'),
     P(1, 2, r'為何對齊大頭針時要看大頭針的底部？', r'Why should she look at the bottoms of the pins when lining them up?',
       r'大頭針可能插得不垂直，看底部可減少誤差 \quad 1', r'The pins may not be vertical, so looking at their bottoms reduces error \quad 1', '1'),
     P(2, 3, r'她量得入射角為 $55^\circ$，折射角為 $34^\circ$。求玻璃的折射率。', r'She measures the angle of incidence as $55^\circ$ and the angle of refraction as $34^\circ$. Find the refractive index of the glass.',
       r'$n=\dfrac{\sin55^\circ}{\sin34^\circ}$ \quad 1M\\$=%s$ \quad 1A' % sf(n7), r'$n=\dfrac{\sin55^\circ}{\sin34^\circ}$ \quad 1M\\$=%s$ \quad 1A' % sf(n7), '1M+1A')]))

ii = [15, 30, 45, 60, 75]
rr_ = [10, 20, 28, 40, 41]
rat = [sind(a) / sind(b) for a, b in zip(ii, rr_)]
good = [x for k, x in enumerate(rat) if k != 3]
ng8 = sum(good) / 4
Q.append(sq(T, 2,
    r'學生讓光由空氣射入一塊玻璃，量得以下數據。',
    r'A student shines light from air into a glass block and obtains the following data.',
    [P(2, 3, r'計算每組數據的 $\dfrac{\sin i}{\sin r}$。', r'Calculate $\dfrac{\sin i}{\sin r}$ for each set of data.',
       r'%s（每組 $\dfrac{\sin i}{\sin r}$）\quad 2A（全對 2 分，錯一至兩個 1 分）' % '、'.join(sf(x) for x in rat),
       r'%s (for each set $\dfrac{\sin i}{\sin r}$) \quad 2A (all correct 2 marks; one or two wrong 1 mark)' % ', '.join(sf(x) for x in rat), '2A'),
     P(2, 3, r'指出哪一組數據不正常，並建議一個可能的原因。', r'Identify the anomalous set of data and suggest a possible reason.',
       r'$i=60^\circ$ 那一組（比值 %s 明顯較小）\quad 1\\讀錯量角器（或描錯光線位置）\quad 1' % sf(rat[3]),
       r'The set with $i=60^\circ$ (its ratio %s is clearly smaller) \quad 1\\The protractor was misread (or the ray was traced wrongly) \quad 1' % sf(rat[3]), '1+1'),
     P(1, 2, r'不計不正常的數據，求玻璃的折射率。', r'Ignoring the anomalous data, find the refractive index of the glass.',
       r'平均 $n=%s$ \quad 1A' % sf(ng8), r'Mean $n=%s$ \quad 1A' % sf(ng8), '1A')],
    fig_zh=table([(r'$i$', [r'$%d^\circ$' % a for a in ii]), (r'$r$', [r'$%d^\circ$' % a for a in rr_])], hw=1.2, cw=1.2),
    fig_en=table([(r'$i$', [r'$%d^\circ$' % a for a in ii]), (r'$r$', [r'$%d^\circ$' % a for a in rr_])], hw=1.2, cw=1.2)))

tw9 = [20, 30, 40]
ta9 = [27, 42, 59]
rt9 = [sind(b) / sind(a) for a, b in zip(tw9, ta9)]
n9 = sum(rt9) / 3
Q.append(sq(T, 2,
    r'學生把水注入一個壁很薄的半圓形透明膠盒，讓光線沿半徑射向平面的圓心 O，光由水射入空氣。$\theta$ 為水中的入射角，$\phi$ 為空氣中的折射角，結果如下表所示。',
    r'A student fills a thin-walled semicircular transparent plastic box with water and directs a ray along a radius towards the centre O of the flat face, so that light passes from water into air. $\theta$ is the angle of incidence in the water and $\phi$ is the angle of refraction in air. The results are shown in the table.',
    [P(1, 2, r'為何膠盒的壁要很薄？', r'Why should the walls of the box be thin?',
       r'令膠盒本身對光線路徑的影響（側向位移）可略去不計 \quad 1', r'So that the effect of the plastic itself on the path of the ray (lateral shift) is negligible \quad 1', '1'),
     P(2, 3, r'利用表中數據求水的折射率。', r'Use the data in the table to find the refractive index of water.',
       r'$n=\dfrac{\sin\phi}{\sin\theta}$：%s \quad 1M\\平均 $n=%s$ \quad 1A' % ('、'.join(sf(x) for x in rt9), sf(n9)),
       r'$n=\dfrac{\sin\phi}{\sin\theta}$: %s \quad 1M\\Mean $n=%s$ \quad 1A' % (', '.join(sf(x) for x in rt9), sf(n9)), '1M+1A'),
     P(2, 3, r'預測水–空氣界面的臨界角。', r'Predict the critical angle for the water–air boundary.',
       r'$\sin C=\dfrac{1}{%s}$ \quad 1M\\$C=%s$ \quad 1A' % (sf(n9), dg(crit(float(sf(n9))))),
       r'$\sin C=\dfrac{1}{%s}$ \quad 1M\\$C=%s$ \quad 1A' % (sf(n9), dg(crit(float(sf(n9))))), '1M+1A'),
     P(1, 2, r'若 $\theta=55^\circ$，學生會觀察到甚麼？', r'What will the student observe if $\theta=55^\circ$?',
       r'沒有折射光線，光線在 O 點全內反射 \quad 1', r'No refracted ray; the ray is totally internally reflected at O \quad 1', '1')],
    fig=table([(r'$\theta$', [r'$%d^\circ$' % a for a in tw9]), (r'$\phi$', [r'$%d^\circ$' % a for a in ta9])], hw=1.2, cw=1.3)))

t10, i10, n10b = 4.0, 50, 1.52
r10 = snell(1.0, i10, n10b)
Lp = t10 / cosd(r10)
d10 = Lp * sind(i10 - r10)


def fig_shift(L, t_lab):
    t, W, x0 = 2.0, 5.2, 1.0
    rr = snell(1.0, i10, n10b)
    b = PIC + r'\fill[gray!15] (0,0) rectangle (%.2f,%.2f); \draw[thick] (0,0) rectangle (%.2f,%.2f);' % (W, t, W, t)
    O = (x0, t)
    s0 = (x0 - 1.4 * sind(i10), t + 1.4 * cosd(i10))
    X = (x0 + t * tand(rr), 0)
    E = (X[0] + 1.6 * sind(i10), -1.6 * cosd(i10))
    b += ray(s0[0], s0[1], *O) + ray(*O, *X) + ray(*X, *E)
    F = (x0 + 3.2 * sind(i10), t - 3.2 * cosd(i10))
    b += r'\draw[dashed] (%.3f,%.3f) -- (%.3f,%.3f);' % (O + F)
    b += r'\draw[dashed,gray] (%.2f,%.2f) -- (%.2f,%.2f);' % (x0, t + 0.9, x0, t - 0.9)
    b += arc(O, 90, 90 + i10, 0.55, r'$%d^\circ$' % i10, 0.85)
    u = (sind(i10), -cosd(i10))
    nv = (cosd(i10), sind(i10))
    k = (X[0] - O[0]) * u[0] + (X[1] - O[1]) * u[1]
    Fp = (O[0] + k * u[0], O[1] + k * u[1])
    b += r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (%.3f,%.3f) -- (%.3f,%.3f) node[midway,above left,inner sep=1pt] {$d$};' % (X + Fp)
    b += r'\node[above right] at (%.2f,%.2f) {O}; \node[below left] at (%.3f,0) {X};' % (x0, t, X[0])
    b += dimv(-0.45, 0, t, t_lab, 'left')
    return b + END


Q.append(sq(T, 3,
    r'一條光線以入射角 $50^\circ$ 射到一塊厚 4.0 cm、折射率 1.52 的長方形玻璃塊頂面上的 O 點，在底面的 X 點射出。射出光線與入射光線（虛線為其延長線）平行，兩者之間的垂直距離 $d$ 稱為側向位移，如圖所示（不按比例）。',
    r'A ray strikes the top face of a rectangular glass block 4.0 cm thick (refractive index 1.52) at point O with an angle of incidence of $50^\circ$, and leaves the bottom face at X. The emergent ray is parallel to the incident ray (whose extension is shown dashed); the perpendicular distance $d$ between them is called the lateral displacement, as shown (not to scale).',
    [P(2, 3, r'求在 O 點的折射角。', r'Find the angle of refraction at O.',
       r'$\sin50^\circ=1.52\sin r$ \quad 1M\\$r=%s$ \quad 1A' % dg(r10), r'$\sin50^\circ=1.52\sin r$ \quad 1M\\$r=%s$ \quad 1A' % dg(r10), '1M+1A'),
     P(2, 3, r'求光線在玻璃內走過的距離 OX。', r'Find the distance OX travelled by the ray in the glass.',
       r'$\text{OX}=\dfrac{4.0}{\cos%s}$ \quad 1M\\$=%s$ cm \quad 1A' % (dg(r10), sf(Lp)), r'$\text{OX}=\dfrac{4.0}{\cos%s}$ \quad 1M\\$=%s$ cm \quad 1A' % (dg(r10), sf(Lp)), '1M+1A'),
     P(2, 3, r'已知 $d=\text{OX}\sin(i-r)$。求 $d$。', r'Given that $d=\text{OX}\sin(i-r)$, find $d$.',
       r'$d=%s\sin(50^\circ-%s)$ \quad 1M\\$=%s$ cm \quad 1A' % (sf(Lp), dg(r10), sf(d10)),
       r'$d=%s\sin(50^\circ-%s)$ \quad 1M\\$=%s$ cm \quad 1A' % (sf(Lp), dg(r10), sf(d10)), '1M+1A'),
     P(1, 2, r'若改用同樣厚度、但折射率較大的玻璃塊，$d$ 會增大還是減小？解釋你的答案。', r'If a block of the same thickness but larger refractive index is used, will $d$ increase or decrease? Explain your answer.',
       r'增大：$r$ 較小，光線偏折較多，$(i-r)$ 較大 \quad 1', r'Increase: $r$ is smaller, so the ray bends more and $(i-r)$ is larger \quad 1', '1')],
    fig=fig_shift('zh', '4.0 cm')))


# ---------- S ----------
Q.append(s(T, 1, 2, 3,
    r'光由空氣射入一塊玻璃，入射角為 $35^\circ$ 時，折射角為 $22^\circ$。求玻璃的折射率。',
    r'Light passes from air into a glass block. When the angle of incidence is $35^\circ$, the angle of refraction is $22^\circ$. Find the refractive index of the glass.',
    r'$n=\dfrac{\sin35^\circ}{\sin22^\circ}$ \quad 1M\\$=%s$ \quad 1A' % sf(sind(35) / sind(22)),
    r'$n=\dfrac{\sin35^\circ}{\sin22^\circ}$ \quad 1M\\$=%s$ \quad 1A' % sf(sind(35) / sind(22))))

Q.append(s(T, 1, 2, 3,
    r'學生用半圓形塑膠塊量得塑膠–空氣界面的臨界角為 $39.5^\circ$。求塑膠的折射率。',
    r'Using a semicircular plastic block, a student finds the critical angle for the plastic–air boundary to be $39.5^\circ$. Find the refractive index of the plastic.',
    r'$n=\dfrac{1}{\sin39.5^\circ}$ \quad 1M\\$=%s$ \quad 1A' % sf(1 / sind(39.5)),
    r'$n=\dfrac{1}{\sin39.5^\circ}$ \quad 1M\\$=%s$ \quad 1A' % sf(1 / sind(39.5))))

sl3 = (0.87 - 0.29) / (0.60 - 0.20)
Q.append(s(T, 2, 2, 3,
    r'在 $\sin i$（縱軸）對 $\sin r$（橫軸）的線圖上（光由空氣射入某物料），最佳擬合直線通過 $(0.20,\ 0.29)$ 和 $(0.60,\ 0.87)$ 兩點。求物料的折射率。',
    r'On a graph of $\sin i$ (vertical axis) against $\sin r$ (horizontal axis) for light passing from air into a material, the best-fit line passes through the points $(0.20,\ 0.29)$ and $(0.60,\ 0.87)$. Find the refractive index of the material.',
    r'$n=$ 斜率 $=\dfrac{0.87-0.29}{0.60-0.20}$ \quad 1M\\$=%s$ \quad 1A' % sf(sl3),
    r'$n=$ slope $=\dfrac{0.87-0.29}{0.60-0.20}$ \quad 1M\\$=%s$ \quad 1A' % sf(sl3)))

n4b = sind(62) / sind(38)
Q.append(s(T, 2, 2, 3,
    r'在玻璃塊實驗中，入射光線與玻璃塊表面成 $28^\circ$，折射光線與玻璃塊表面成 $52^\circ$。求玻璃的折射率。',
    r'In a glass-block experiment, the incident ray makes $28^\circ$ with the surface of the block and the refracted ray makes $52^\circ$ with the surface. Find the refractive index of the glass.',
    r'$i=90^\circ-28^\circ=62^\circ$，$r=90^\circ-52^\circ=38^\circ$ \quad 1M\\$n=\dfrac{\sin62^\circ}{\sin38^\circ}=%s$ \quad 1A' % sf(n4b),
    r'$i=90^\circ-28^\circ=62^\circ$, $r=90^\circ-52^\circ=38^\circ$ \quad 1M\\$n=\dfrac{\sin62^\circ}{\sin38^\circ}=%s$ \quad 1A' % sf(n4b)))

n5b = 1.56
r5b = snell(n5b, 25, 1.0)
Q.append(s(T, 3, 3, 4,
    r'學生由實驗求得某玻璃的折射率為 1.56。求這種玻璃的臨界角，並求玻璃內的一條光線以入射角 $25^\circ$ 射到玻璃–空氣界面時的折射角。',
    r'A student finds from an experiment that the refractive index of a glass is 1.56. Find the critical angle of this glass, and the angle of refraction when a ray in the glass strikes the glass–air boundary at an angle of incidence of $25^\circ$.',
    r'$C=\sin^{-1}\dfrac{1}{1.56}=%s$ \quad 1A\\$25^\circ<C$，光線折射射出：$\sin r=1.56\sin25^\circ$ \quad 1M\\$r=%s$ \quad 1A' % (dg(crit(n5b)), dg(r5b)),
    r'$C=\sin^{-1}\dfrac{1}{1.56}=%s$ \quad 1A\\$25^\circ<C$, so the ray is refracted out: $\sin r=1.56\sin25^\circ$ \quad 1M\\$r=%s$ \quad 1A' % (dg(crit(n5b)), dg(r5b))))

h6, x6 = 10.0, 6.0
r6 = atand(x6 / h6)
n6 = sind(45) / sind(r6)
Q.append(s(T, 2, 3, 4,
    r'激光以入射角 $45^\circ$ 射到液面上的 O 點，在缸底形成光點。液體深 10.0 cm，光點與缸底在 O 正下方的一點相距 6.0 cm。求液體的折射率。',
    r'A laser beam strikes a liquid surface at O with an angle of incidence of $45^\circ$ and forms a spot on the bottom of the tank. The liquid is 10.0 cm deep and the spot is 6.0 cm from the point on the bottom directly below O. Find the refractive index of the liquid.',
    r'$\tan r=\dfrac{6.0}{10.0}$，$r=%s$ \quad 1A\\$n=\dfrac{\sin45^\circ}{\sin%s}$ \quad 1M\\$=%s$ \quad 1A' % (dg(r6), dg(r6), sf(n6)),
    r'$\tan r=\dfrac{6.0}{10.0}$, $r=%s$ \quad 1A\\$n=\dfrac{\sin45^\circ}{\sin%s}$ \quad 1M\\$=%s$ \quad 1A' % (dg(r6), dg(r6), sf(n6))))


# =====================================================================
# 自我檢查
# =====================================================================
def _selfcheck():
    from collections import Counter
    for opts, corr, letter in CHECK:
        assert len(opts) == 4 and len(set(opts)) == 4, opts
        assert opts['ABCD'.index(letter)] == corr
    kinds = Counter((q['topic'], q['kind']) for q in Q)
    want = {('depth', 'MC'): 17, ('depth', 'SQ'): 10, ('depth', 'S'): 7,
            ('tir', 'MC'): 17, ('tir', 'SQ'): 10, ('tir', 'S'): 7,
            ('exp', 'MC'): 16, ('exp', 'SQ'): 10, ('exp', 'S'): 6}
    assert dict(kinds) == want, kinds
    assert len(Q) == 100
    diff = Counter(q['diff'] for q in Q)
    assert 25 <= diff[1] <= 35 and 45 <= diff[2] <= 55 and 15 <= diff[3] <= 25, diff
    ans = Counter(q['answer'] for q in Q if q['kind'] == 'MC')
    assert max(ans.values()) - min(ans.values()) <= 2, ans
    nfig = 0
    for q in Q:
        if q['kind'] == 'SQ':
            assert 2 <= sum(p['marks'] for p in q['parts']) <= 8 and 2 <= len(q['parts']) <= 4, q['zh'][:30]
            if q.get('fig') or q.get('fig_zh'):
                nfig += 1
        if q['kind'] == 'S':
            assert 2 <= q['marks'] <= 3
        txt = ' '.join(str(v) for v in q.values())
        assert '<br' not in txt
        for bad in ('上題', 'previous question'):
            assert bad not in txt
    assert nfig >= 15, nfig
    return diff, ans, nfig


_DIFF, _ANS, _NFIG = _selfcheck()
if __name__ == '__main__':
    print('題數', len(Q), '難度', dict(_DIFF), 'MC 答案', dict(_ANS), 'SQ 有圖', _NFIG)
