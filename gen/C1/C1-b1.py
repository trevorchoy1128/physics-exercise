# C1 新題 批次 C1-b1：反射定律（law）、平面鏡成像特點（image）
import sys as _sys, os as _os
_sys.path.insert(0, _os.path.dirname(_os.path.dirname(_os.path.abspath(__file__))))
import math
from figlib import thermometer, bulb  # noqa: F401  (本批次不用，保留慣例)

TOPICS = {'law': {'zh': '反射定律', 'en': 'Laws of reflection'},
          'image': {'zh': '平面鏡成像特點', 'en': 'Images in a plane mirror'}}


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


def ang(x):
    """角度數字：整數不帶小數，否則一位小數。"""
    if abs(x - round(x)) < 1e-9:
        return '%d' % round(x)
    return dp(x, 1)


def dg(x):
    return r'$%s^\circ$' % ang(x)


R = math.radians
D = math.degrees
cs = lambda a: math.cos(R(a))
sn = lambda a: math.sin(R(a))

# ---------------- 圖 ----------------
PIC = r'\begin{tikzpicture}[font=\small,line cap=round]'
END = r'\end{tikzpicture}'


def ray(x1, y1, x2, y2, opt='thick'):
    mx, my = (x1 + x2) / 2, (y1 + y2) / 2
    return (r'\draw[%s,-{Stealth[length=2.4mm]}] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, x1, y1, mx, my) +
            r'\draw[%s] (%.3f,%.3f) -- (%.3f,%.3f);' % (opt, mx, my, x2, y2))


def mirror(x1, y1, x2, y2, back=None, step=0.22, hl=0.2):
    """平面鏡：粗線 + 背面斜紋。back：背面方向（度）；預設為線段左手方向的反方向。"""
    L = math.hypot(x2 - x1, y2 - y1)
    ux, uy = (x2 - x1) / L, (y2 - y1) / L
    if back is None:
        bx, by = uy, -ux
    else:
        bx, by = cs(back), sn(back)
    s = r'\draw[line width=1.5pt] (%.3f,%.3f) -- (%.3f,%.3f);' % (x1, y1, x2, y2)
    n = int(L / step)
    off = (L - n * step) / 2
    for k in range(n + 1):
        t = off + k * step
        px, py = x1 + ux * t, y1 + uy * t
        qx, qy = px + hl * bx - 0.6 * hl * ux, py + hl * by - 0.6 * hl * uy
        if t < 0.6 * hl:
            continue
        s += r'\draw[line width=0.4pt] (%.3f,%.3f) -- (%.3f,%.3f);' % (px, py, qx, qy)
    return s


def arc(cx, cy, a1, a2, r, lab=None, lr=None, opt='', lab_opt=''):
    """以 (cx,cy) 為頂點，由方向 a1 到 a2 的小角弧（自動取小於 180° 的一邊）。"""
    dlt = (a2 - a1) % 360
    if dlt > 180:
        a1, dlt = a2, 360 - dlt
    s = r'\draw[%s] (%.3f,%.3f) arc[start angle=%.2f,end angle=%.2f,radius=%.3f];' % (
        opt or 'thin', cx + r * cs(a1), cy + r * sn(a1), a1, a1 + dlt, r)
    if lab:
        am = a1 + dlt / 2
        rr = lr if lr else r + 0.32
        s += r'\node[inner sep=1pt%s] at (%.3f,%.3f) {%s};' % (',' + lab_opt if lab_opt else '', cx + rr * cs(am), cy + rr * sn(am), lab)
    return s


def nlab(x, y, t, pos='', opt=''):
    return r'\node[%s] at (%.3f,%.3f) {%s};' % (','.join(z for z in (pos, opt, 'inner sep=2pt') if z), x, y, t)


def scene(m, d, arcs=(), normal=True, Rr=2.3, M=2.6, show_ref=True, lab_i=None, lab_r=None,
          lab_n=None, hor=False, extra='', mlab=None, O=None):
    """反射場景：鏡線經 O，方向 m（度）；入射光線行進方向 d（度）。
    arcs：[(名1, 名2, 標籤, 半徑)]，名：i 入射、r 反射、n 法線、m+、m-（鏡兩邊）、h+、h-、v+、v-。"""
    dr = (2 * m - d) % 360
    di = (d + 180) % 360
    sx, sy = Rr * cs(di), Rr * sn(di)
    n1 = m + 90
    if cs(n1) * sx + sn(n1) * sy < 0:
        n1 = m - 90
    b = PIC + mirror(-M * cs(m), -M * sn(m), M * cs(m), M * sn(m), back=n1 + 180)
    if normal:
        b += r'\draw[dashed] (0,0) -- (%.3f,%.3f);' % (2.0 * cs(n1), 2.0 * sn(n1))
        if lab_n:
            b += nlab(2.0 * cs(n1), 2.0 * sn(n1), lab_n, 'above' if sn(n1) > 0.3 else ('right' if cs(n1) > 0 else 'left'))
    if hor:
        b += r'\draw[densely dotted] (%.3f,0) -- (%.3f,0);' % (-2.4, 0.5)
    b += ray(sx, sy, 0, 0)
    if show_ref:
        b += ray(0, 0, Rr * cs(dr), Rr * sn(dr))
    nm = {'i': di, 'r': dr, 'n': n1, 'm+': m, 'm-': m + 180, 'h+': 0, 'h-': 180, 'v+': 90, 'v-': 270}
    for a in arcs:
        b += arc(0, 0, nm[a[0]], nm[a[1]], a[3] if len(a) > 3 else 0.7, a[2])
    if lab_i:
        b += nlab(sx, sy, lab_i, 'left' if sx < 0 else 'right')
    if lab_r:
        b += nlab(Rr * cs(dr), Rr * sn(dr), lab_r, 'right' if cs(dr) > 0 else 'left')
    b += r'\fill (0,0) circle (1.3pt);'
    if O:
        b += nlab(0, 0, O, 'below' if sn(n1) > 0 else 'above', 'yshift=-2pt' if sn(n1) > 0 else '')
    if mlab:
        b += nlab(M * cs(m), M * sn(m), mlab, 'right' if cs(m) >= 0 else 'left')
    return b + extra + END


def grid(x0, y0, x1, y1, s=0.5):
    return r'\draw[gray!45,very thin,step=%.3f] (%.3f,%.3f) grid (%.3f,%.3f);' % (s, x0, y0, x1, y1)


def dimh(x1, x2, y, lab, pos='below'):
    return (r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (%.3f,%.3f) -- (%.3f,%.3f) node[midway,%s,inner sep=2pt] {%s};'
            % (x1, y, x2, y, pos, lab))


def dimv(x, y1, y2, lab, pos='right'):
    return (r'\draw[{Stealth[length=1.6mm]}-{Stealth[length=1.6mm]}] (%.3f,%.3f) -- (%.3f,%.3f) node[midway,%s,inner sep=2pt] {%s};'
            % (x, y1, x, y2, pos, lab))


def eye(x, y, flip=False):
    """側視眼睛，望向右（flip=True 望向左）。(x,y) 為瞳孔位置。"""
    k = -1 if flip else 1
    s = (r'\draw[line width=0.6pt] (%.3f,%.3f) .. controls (%.3f,%.3f) and (%.3f,%.3f) .. (%.3f,%.3f) '
         r'.. controls (%.3f,%.3f) and (%.3f,%.3f) .. cycle;') % (
        x - 0.42 * k, y, x - 0.3 * k, y + 0.2, x - 0.05 * k, y + 0.18, x + 0.06 * k, y,
        x - 0.05 * k, y - 0.18, x - 0.3 * k, y - 0.2)
    s += r'\fill (%.3f,%.3f) circle (0.06);' % (x - 0.03 * k, y)
    return s


def ground(x1, x2, y=0):
    s = r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f);' % (x1, y, x2, y)
    t = x1 + 0.1
    while t < x2:
        s += r'\draw[line width=0.3pt] (%.3f,%.3f) -- (%.3f,%.3f);' % (t, y, t - 0.15, y - 0.15)
        t += 0.25
    return s


def tab(rows):
    s = r'{\renewcommand{\arraystretch}{1.3}\begin{tabular}{|' + 'c|' * len(rows[0]) + r'}\hline '
    for r_ in rows:
        s += ' & '.join(r_) + r'\\\hline '
    return s + r'\end{tabular}}'


def figs(fn, *a, **k):
    return {'fig_zh': fn('zh', *a, **k), 'fig_en': fn('en', *a, **k)}


# ---------------- 題目 helper ----------------
CHECK = []
T = 'law'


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
    d['_chk'] = correct[0] if isinstance(correct, tuple) else correct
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


def refl(m, d):
    """鏡線方向 m、入射行進方向 d → 反射行進方向。"""
    return (2 * m - d) % 360


def inc_angle(m, d):
    """入射角（度）。"""
    g = abs(((d - m) + 90) % 180 - 90)  # 光線與鏡面的銳角（掠射角）
    return 90 - g


Q = []

def laserfig(L, h, xm, W, hl, xl, wl, k=0.85, spot='Y'):
    t = {'zh': ('激光筆', '平面鏡', '牆'), 'en': ('laser pointer', 'plane mirror', 'wall')}[L]
    h, xm, W = h * k, xm * k, W * k
    yw = (W - xm) * h / xm
    b = PIC + ground(-0.9, W + 0.05)
    b += r'\draw[thick] (%.3f,0) -- (%.3f,%.3f);' % (W, W, max(3.0, yw + 0.6))
    tt = 0.1
    while tt < max(3.0, yw + 0.6):
        b += r'\draw[line width=0.3pt] (%.3f,%.3f) -- (%.3f,%.3f);' % (W, tt, W + 0.15, tt + 0.15)
        tt += 0.25
    b += nlab(W + 0.2, max(3.0, yw + 0.6) - 0.15, t[2], 'right')
    b += r'\draw[thick,fill=white,rotate around={%.2f:(0,%.3f)}] (-0.75,%.3f) rectangle (0,%.3f);' % (-D(math.atan2(h, xm)), h, h - 0.1, h + 0.1)
    b += nlab(-0.62, h + 0.5, t[0], 'above')
    b += r'\draw[line width=1.6pt] (%.3f,0.02) -- (%.3f,0.02);' % (xm - 0.4, xm + 0.4)
    b += nlab(xm, -0.1, t[1], 'below')
    b += ray(0, h, xm, 0) + ray(xm, 0, W, yw)
    b += r'\fill (%.3f,%.3f) circle (1.6pt);' % (W, yw) + nlab(W, yw, spot, 'left', 'xshift=-2pt')
    b += r'\draw[densely dashed,gray] (0,%.3f) -- (0,0);' % h + dimv(-0.95, 0, h, hl, 'left')
    b += dimh(0, xm, -0.85, xl) + dimh(0, W, -1.45, wl)
    b += r'\draw[gray] (0,-0.1) -- (0,-1.6) (%.3f,-0.55) -- (%.3f,-1.0) (%.3f,-0.1) -- (%.3f,-1.6);' % (xm, xm, W, W)
    return b + END


def bldfig(L, el, dl, Dl):
    t = {'zh': ('平面鏡', '大廈', '（不按比例）'), 'en': ('plane mirror', 'building', '(not to scale)')}[L]
    H, xm, he, WB = 4.0, 5.0, 1.2, 1.6
    xe = xm + (xm - WB) * he / H
    b = PIC + ground(-0.3, xe + 1.0)
    b += r'\draw[thick] (0,0) rectangle (%.3f,%.3f);' % (WB, H) + nlab(WB / 2, H / 2, t[1])
    for yy in (0.9, 2.65, 3.3):
        b += r'\draw[gray] (0.35,%.3f) rectangle (0.65,%.3f) (0.95,%.3f) rectangle (1.25,%.3f);' % (yy, yy + 0.4, yy, yy + 0.4)
    b += r'\draw[line width=1.6pt] (%.3f,0.02) -- (%.3f,0.02);' % (xm - 0.3, xm + 0.3) + nlab(xm, -0.12, t[0], 'below')
    b += ray(WB, H, xm, 0) + ray(xm, 0, xe, he)
    b += nlab(WB, H, 'T', 'above right')
    b += eye(xe + 0.08, he, flip=True) + nlab(xe + 0.1, he + 0.15, 'E', 'above')
    b += r'\draw[densely dashed,gray] (%.3f,%.3f) -- (%.3f,0);' % (xe, he - 0.18, xe) + dimv(xe + 0.7, 0, he, el)
    b += dimh(WB, xm, -0.9, Dl) + dimh(xm, xe, -0.9, dl)
    b += r'\draw[gray] (%.3f,-0.05) -- (%.3f,-1.05) (%.3f,-0.6) -- (%.3f,-1.05) (%.3f,-0.05) -- (%.3f,-1.05);' % (WB, WB, xm, xm, xe, xe)
    b += nlab((xe + 1.0) / 2, -1.45, t[2], 'below', r'font=\footnotesize')
    return b + END


# =====================================================================
# 反射定律 MC（33 題）
# =====================================================================
T = 'law'

# L-MC1 易：圖中光線與鏡面成 58°，求反射角
g = 58
r1 = 90 - g
Q.append(mc(1,
    r'一條光線射向一塊平面鏡，光線與鏡面的夾角如圖所示。虛線為法線。反射角是多少？',
    r'A ray of light strikes a plane mirror. The angle between the ray and the mirror is shown in the figure. The dashed line is the normal. What is the angle of reflection?',
    dg(r1), [dg(g), dg(2 * r1), dg(2 * g)], 'B',
    r'角度一定由法線量起：入射角 $=90^\circ-58^\circ=32^\circ$，反射角 = 入射角 = $32^\circ$。A：把光線與鏡面的夾角當作反射角；C：$64^\circ$ 是入射光線與反射光線的夾角；D：誤把 $58^\circ$ 加倍。',
    r'Angles are measured from the normal: angle of incidence $=90^\circ-58^\circ=32^\circ$, so the angle of reflection is also $32^\circ$. A: the angle with the mirror taken as the angle of reflection; C: $64^\circ$ is the angle between the incident and reflected rays; D: $58^\circ$ wrongly doubled.',
    fig=scene(0, -g, arcs=[('i', 'm-', dg(g), 0.75)])))
assert r1 == 32

# L-MC2 易：兩光線夾角 84°，求反射角
Q.append(mc(1,
    r'一條光線被平面鏡反射，入射光線與反射光線的夾角是 $84^\circ$。反射角是多少？',
    r'A ray of light is reflected by a plane mirror. The angle between the incident ray and the reflected ray is $84^\circ$. What is the angle of reflection?',
    dg(42), [dg(84), dg(48), dg(96)], 'C',
    r'法線平分入射光線與反射光線的夾角，所以反射角 $=\dfrac{84^\circ}{2}=42^\circ$。A：沒有除以 2；B：$48^\circ$ 是反射光線與鏡面的夾角 $(90^\circ-42^\circ)$；D：$180^\circ-84^\circ$，沒有意義。',
    r'The normal bisects the angle between the incident and reflected rays, so the angle of reflection $=\dfrac{84^\circ}{2}=42^\circ$. A: not halved; B: $48^\circ$ is the angle between the reflected ray and the mirror $(90^\circ-42^\circ)$; D: $96^\circ=$ $180^\circ-84^\circ$, which has no meaning here.'))

# L-MC3 易：反射光線與鏡面成 27°，求入射角
Q.append(mc(1,
    r'一條光線被平面鏡反射，反射光線與鏡面的夾角是 $27^\circ$。入射光線與法線的夾角是多少？',
    r'A ray of light is reflected by a plane mirror. The reflected ray makes an angle of $27^\circ$ with the mirror. What is the angle between the incident ray and the normal?',
    dg(63), [dg(27), dg(54), dg(126)], 'D',
    r'反射角 $=90^\circ-27^\circ=63^\circ$。入射光線與法線的夾角就是入射角，等於反射角，即 $63^\circ$。A：沒有由法線量起；B、C：誤把角度加倍。',
    r'Angle of reflection $=90^\circ-27^\circ=63^\circ$. The angle between the incident ray and the normal is the angle of incidence, which equals the angle of reflection, i.e. $63^\circ$. A: not measured from the normal; B, C: angles wrongly doubled.'))

# L-MC4 易：法線定義
Q.append(mc(1,
    r'在光的反射中，「法線」是指',
    r'In the reflection of light, the "normal" is',
    ('在入射點垂直於鏡面的直線。', 'the line perpendicular to the mirror at the point of incidence.'),
    [(r'在入射點與鏡面成 $45^\circ$ 的直線。', r'the line at $45^\circ$ to the mirror at the point of incidence.'),
     ('平分入射光線與鏡面夾角的直線。', 'the line bisecting the angle between the incident ray and the mirror.'),
     ('沿着鏡面的直線。', 'the line along the surface of the mirror.')], 'A',
    r'法線是在入射點垂直於反射面的直線。入射角及反射角都由法線量起。法線平分的是入射光線與反射光線的夾角，不是入射光線與鏡面的夾角，所以 C 錯。',
    r'The normal is the line perpendicular to the reflecting surface at the point of incidence. Both the angle of incidence and the angle of reflection are measured from it. The normal bisects the angle between the incident and reflected rays, not the angle between the incident ray and the mirror, so C is wrong.'))


# L-MC5 易：圖中反射光線與鏡面成 50°，求兩光線夾角
def _f5(L):
    g = 50
    b = scene(0, -g, arcs=[('i', 'm-', '$p$', 0.65), ('i', 'n', '$q$', 0.9), ('r', 'n', '$r$', 0.9), ('r', 'm+', dg(g), 0.65)])
    return b


Q.append(mc(1,
    r'圖中一條光線被平面鏡反射，虛線為法線。反射光線與鏡面的夾角是 $50^\circ$。入射光線與反射光線的夾角 $(q+r)$ 是多少？',
    r'In the figure, a ray of light is reflected by a plane mirror. The dashed line is the normal. The reflected ray makes an angle of $50^\circ$ with the mirror. What is the angle $(q+r)$ between the incident ray and the reflected ray?',
    dg(80), [dg(100), dg(50), dg(40)], 'A',
    r'$r=90^\circ-50^\circ=40^\circ$，$q=r=40^\circ$，所以 $q+r=80^\circ$。B：$100^\circ=2\times50^\circ$，把與鏡面的夾角加倍；C：把 $50^\circ$ 當作反射角；D：只計 $r$。',
    r'$r=90^\circ-50^\circ=40^\circ$ and $q=r=40^\circ$, so $q+r=80^\circ$. B: $100^\circ=2\times50^\circ$, the angle with the mirror doubled; C: $50^\circ$ taken as the angle of reflection; D: only $r$ counted.',
    fig=_f5('zh')))

# L-MC6 易：反射光線沿原路返回，光線與鏡面夾角
Q.append(mc(1,
    r'一條光線射到平面鏡上後，沿原路反射回去。這條光線與鏡面的夾角是多少？',
    r'A ray of light strikes a plane mirror and is reflected back along its own path. What is the angle between the ray and the mirror?',
    dg(90), [dg(0), dg(45), dg(180)], 'C',
    r'光線沿原路返回，即入射角 = 反射角 = $0^\circ$，光線沿法線射到鏡面，所以光線與鏡面的夾角是 $90^\circ$。A：$0^\circ$ 是入射角，不是光線與鏡面的夾角。',
    r'The ray returns along its own path, so the angle of incidence = angle of reflection = $0^\circ$: the ray travels along the normal and hence makes $90^\circ$ with the mirror. A: $0^\circ$ is the angle of incidence, not the angle between the ray and the mirror.'))

# L-MC7 易：入射角 30°→45°，兩光線夾角增加多少
Q.append(mc(1,
    r'一條光線射向一塊固定的平面鏡，入射角由 $30^\circ$ 增至 $45^\circ$。入射光線與反射光線的夾角增加了多少？',
    r'A ray of light strikes a fixed plane mirror. The angle of incidence is increased from $30^\circ$ to $45^\circ$. By how much does the angle between the incident ray and the reflected ray increase?',
    dg(30), [dg(15), dg(45), dg(90)], 'B',
    r'兩光線的夾角 $=2i$：由 $2\times30^\circ=60^\circ$ 增至 $2\times45^\circ=90^\circ$，增加 $30^\circ$。A：$15^\circ$ 只是入射角的增加；C：$45^\circ$ 是新的入射角；D：$90^\circ$ 是新的夾角。',
    r'The angle between the rays $=2i$: it rises from $2\times30^\circ=60^\circ$ to $2\times45^\circ=90^\circ$, an increase of $30^\circ$. A: $15^\circ$ is only the increase in the angle of incidence; C: $45^\circ$ is the new angle of incidence; D: $90^\circ$ is the new angle between the rays.'))

# L-MC8 中：判斷題
Q.append(mc(2,
    r'以下哪些有關反射定律的陳述是正確的？\\(1) 光射到粗糙表面上時，每條光線在其入射點仍然遵守反射定律。\\(2) 反射角是反射光線與鏡面的夾角。\\(3) 鏡面固定時，若入射角增大，反射角亦增大相同的角度。',
    r'Which of the following statements about the laws of reflection is/are correct?\\(1) When light strikes a rough surface, each ray still obeys the laws of reflection at its point of incidence.\\(2) The angle of reflection is the angle between the reflected ray and the mirror.\\(3) For a fixed mirror, if the angle of incidence increases, the angle of reflection increases by the same angle.',
    st('13'), [st('1'), st('12'), st('123')], 'C',
    r'(1) 正確：粗糙表面各點的法線方向不同，所以反射光線射向不同方向，但每條光線都遵守反射定律。(2) 錯誤：反射角由法線量起。(3) 正確：$r=i$，$i$ 增大多少 $r$ 便增大多少。',
    r'(1) Correct: the normals at different points of a rough surface point in different directions, so the reflected rays go in different directions, but each ray obeys the laws. (2) Wrong: the angle of reflection is measured from the normal. (3) Correct: since $r=i$, $r$ increases by the same amount as $i$.'))

# L-MC9 中：表中量的是與鏡面的夾角
Q.append(mc(2,
    r'一名學生用光線箱及平面鏡做實驗，量得入射光線與鏡面的夾角 $\alpha$，以及反射光線與鏡面的夾角 $\beta$，結果如下：\\' +
    tab([[r'$\alpha$', dg(20), dg(35), dg(50), dg(65)], [r'$\beta$', dg(20), dg(35), dg(50), dg(65)]]) +
    r'\\下列哪一項最能描述這組數據？',
    r'A student uses a ray box and a plane mirror. He measures the angle $\alpha$ between the incident ray and the mirror, and the angle $\beta$ between the reflected ray and the mirror. The results are as follows:\\' +
    tab([[r'$\alpha$', dg(20), dg(35), dg(50), dg(65)], [r'$\beta$', dg(20), dg(35), dg(50), dg(65)]]) +
    r'\\Which of the following best describes these data?',
    ('數據符合反射定律：因為 $\\alpha=\\beta$，所以 $90^\\circ-\\alpha=90^\\circ-\\beta$，即入射角等於反射角。',
     'The data agree with the law of reflection: since $\\alpha=\\beta$, $90^\\circ-\\alpha=90^\\circ-\\beta$, i.e. the angle of incidence equals the angle of reflection.'),
    [('數據不符合反射定律，因為表中的角不是入射角及反射角。',
      'The data do not agree with the law of reflection, because the angles in the table are not the angles of incidence and reflection.'),
     ('數據不能用來驗證反射定律，因為角度要先除以 2。',
      'The data cannot be used to test the law of reflection, because the angles must first be halved.'),
     ('數據顯示反射角等於入射角的餘角。',
      'The data show that the angle of reflection equals the complement of the angle of incidence.')], 'D',
    r'入射角 $=90^\circ-\alpha$，反射角 $=90^\circ-\beta$。$\alpha=\beta$ 表示入射角 = 反射角，所以數據符合反射定律。A：雖然表中的角不是由法線量起，但可以換算，結論仍然成立；C：不用除以 2；B：反射角等於入射角，不是它的餘角。',
    r'Angle of incidence $=90^\circ-\alpha$ and angle of reflection $=90^\circ-\beta$. $\alpha=\beta$ means the two are equal, so the data agree with the law. A: the angles are not measured from the normal, but they can be converted and the conclusion still holds; C: no halving is needed; B: the angle of reflection equals the angle of incidence, not its complement.'))
# 注意：正確答案放 D，why 內 A/B/C 的次序按選項
Q[-1]['why_zh'] = r'入射角 $=90^\circ-\alpha$，反射角 $=90^\circ-\beta$。$\alpha=\beta$ 表示入射角 = 反射角，所以數據符合反射定律。A：表中的角雖然不是由法線量起，但可以換算，不能說數據不符合；B：不用除以 2；C：反射角等於入射角，不是它的餘角。'
Q[-1]['why_en'] = r'Angle of incidence $=90^\circ-\alpha$ and angle of reflection $=90^\circ-\beta$. $\alpha=\beta$ means the two are equal, so the data agree with the law. A: although the angles are not measured from the normal, they can be converted, so the data do not contradict the law; B: no halving is needed; C: the angle of reflection equals the angle of incidence, not its complement.'


# L-MC10 易：鏡與水平成 20°，豎直光線
def _f10(L):
    b = scene(20, -90, arcs=[('m-', 'h-', dg(20), 1.2)], normal=False, show_ref=False, hor=True, Rr=2.0, M=2.4)
    return b


Q.append(mc(1,
    r'一塊平面鏡與水平成 $20^\circ$。一條豎直向下的光線射到鏡上，如圖所示。入射角是多少？',
    r'A plane mirror makes an angle of $20^\circ$ with the horizontal. A ray of light travelling vertically downwards strikes the mirror as shown. What is the angle of incidence?',
    dg(20), [dg(70), dg(40), dg(110)], 'A',
    r'法線垂直於鏡面，鏡與水平成 $20^\circ$，所以法線與豎直成 $20^\circ$。光線豎直，故入射角 $=20^\circ$。B：$70^\circ$ 是光線與鏡面的夾角；C：$40^\circ$ 是入射光線與反射光線的夾角。',
    r'The normal is perpendicular to the mirror; since the mirror is at $20^\circ$ to the horizontal, the normal is at $20^\circ$ to the vertical. The ray is vertical, so the angle of incidence is $20^\circ$. B: $70^\circ$ is the angle between the ray and the mirror; C: $40^\circ$ is the angle between the incident and reflected rays.',
    fig=_f10('zh')))
assert abs(inc_angle(20, -90) - 20) < 1e-9

# L-MC11 易：兩光線夾角 150°，求光線與鏡面夾角
Q.append(mc(1,
    r'一條光線被平面鏡反射，入射光線與反射光線的夾角是 $150^\circ$。入射光線與鏡面的夾角是多少？',
    r'A ray of light is reflected by a plane mirror. The angle between the incident ray and the reflected ray is $150^\circ$. What is the angle between the incident ray and the mirror?',
    dg(15), [dg(30), dg(75), dg(60)], 'A',
    r'入射角 $=\dfrac{150^\circ}{2}=75^\circ$，入射光線與鏡面的夾角 $=90^\circ-75^\circ=15^\circ$。B：$30^\circ=180^\circ-150^\circ$，是兩條光線與鏡面夾角之和；C：$75^\circ$ 是入射角；D：$60^\circ=150^\circ-90^\circ$。',
    r'Angle of incidence $=\dfrac{150^\circ}{2}=75^\circ$, so the angle between the incident ray and the mirror is $90^\circ-75^\circ=15^\circ$. B: $30^\circ=180^\circ-150^\circ$ is the sum of the angles the two rays make with the mirror; C: $75^\circ$ is the angle of incidence; D: $60^\circ=150^\circ-90^\circ$.'))

# L-MC12 中：豎直鏡，光線向上 30°
Q.append(mc(2,
    r'一塊平面鏡豎直地掛在牆上。一條光線以與水平成 $30^\circ$ 的方向向上射到鏡上，如圖所示。入射光線與反射光線的夾角是多少？',
    r'A plane mirror hangs vertically on a wall. A ray of light travelling upwards at $30^\circ$ to the horizontal strikes the mirror as shown. What is the angle between the incident ray and the reflected ray?',
    dg(60), [dg(30), dg(120), dg(150)], 'B',
    r'鏡豎直，所以法線是水平的。光線與水平成 $30^\circ$，即入射角 $=30^\circ$，反射角亦是 $30^\circ$，兩光線的夾角 $=2\times30^\circ=60^\circ$。A：只是入射角；C：誤以為入射角是 $60^\circ$（由鏡面量起）再加倍；D：$180^\circ-30^\circ$。',
    r'The mirror is vertical, so the normal is horizontal. The ray makes $30^\circ$ with the horizontal, so the angle of incidence is $30^\circ$; the angle of reflection is also $30^\circ$, and the angle between the rays is $2\times30^\circ=60^\circ$. A: only the angle of incidence; C: $i$ taken as $60^\circ$ (measured from the mirror) and doubled; D: $180^\circ-30^\circ$.',
    fig=scene(90, 30, arcs=[('i', 'n', dg(30), 0.8)], show_ref=True, Rr=2.0, M=1.9)))

# L-MC13 中：陽光與水平成 40° 向下，反射後水平向前進入隧道
Q.append(mc(2,
    r'陽光以與水平成 $40^\circ$ 的方向向下射到地上的一塊平面鏡。要使反射光沿水平方向繼續向前（離開太陽的方向）射入一條隧道，平面鏡應與水平成多少度？',
    r'Sunlight travels downwards at $40^\circ$ to the horizontal and strikes a plane mirror on the ground. For the reflected light to travel horizontally forward (away from the Sun) into a tunnel, at what angle to the horizontal should the mirror be placed?',
    dg(20), [dg(40), dg(50), dg(70)], 'C',
    r'入射光線向下偏離水平 $40^\circ$，反射光線水平向前，光線方向改變了 $40^\circ$。鏡面平分入射光線方向與反射光線方向的夾角，即鏡與水平成 $\dfrac{40^\circ}{2}=20^\circ$（光線與鏡面成 $20^\circ$，入射角 $70^\circ$）。A：沒有除以 2；B：$90^\circ-40^\circ$；D：$70^\circ$ 的鏡會把光反射到後方。',
    r'The incident ray is $40^\circ$ below the horizontal and the reflected ray is horizontal and forward. The mirror bisects the angle between the incident and reflected directions, so it is at $\dfrac{40^\circ}{2}=20^\circ$ to the horizontal (the ray makes $20^\circ$ with the mirror, so $i=70^\circ$). A: not halved; B: $90^\circ-40^\circ$; D: a mirror at $70^\circ$ reflects the light backwards.'))
assert abs(refl(-20, -40) - 0) < 1e-9 and abs(refl(70, -40) - 180) < 1e-9


# L-MC14 中：方格上找反射點
def _f14(L):
    u = 0.5
    b = PIC + grid(-1 * u, 0, 9 * u, 4 * u, u)
    b += mirror(-1 * u, 0, 9 * u, 0, back=270)
    b += r'\fill (0,%.3f) circle (1.8pt);' % (3 * u) + nlab(0, 3 * u, 'A', 'above')
    b += r'\fill (%.3f,%.3f) circle (1.8pt);' % (8 * u, 1 * u) + nlab(8 * u, 1 * u, 'B', 'above')
    for x, lab in ((2, 'P'), (4, 'Q'), (6, 'R'), (7, 'S')):
        b += r'\draw (%.3f,0.07) -- (%.3f,-0.07);' % (x * u, x * u) + nlab(x * u, -0.25, lab, 'below')
    return b + END


Q.append(mc(2,
    r'下圖繪於方格上。一盞小燈 A 和一個目標 B 放在一塊平面鏡前。由 A 發出的一條光線經平面鏡反射後射中 B。這條光線在鏡上哪一點反射？',
    r'The figure is drawn on a grid. A small lamp A and a target B are placed in front of a plane mirror. A ray of light from A is reflected by the mirror and hits B. At which point on the mirror is the ray reflected?',
    'R', ['P', 'Q', 'S'], 'C',
    r'入射角 = 反射角，所以由 A 和 B 到鏡面的兩個直角三角形相似。設反射點離 A 正下方 $x$ 格：$\dfrac{x}{3}=\dfrac{8-x}{1}$，$x=6$，即 R。Q 是 A、B 正下方兩點的中點，只有當 A、B 離鏡一樣遠時才正確。',
    r'Since $i=r$, the two right-angled triangles from A and B to the mirror are similar. Let the point be $x$ squares from the foot of A: $\dfrac{x}{3}=\dfrac{8-x}{1}$, so $x=6$, i.e. R. Q is midway between the feet of A and B, which is correct only if A and B are equally far from the mirror.',
    fig=_f14('zh')))
assert 6 / 3 == (8 - 6) / 1


# L-MC15 中：地上平面鏡，激光射到牆上
def _f15(L, sp='?'):
    t = {'zh': ('激光筆', '平面鏡', '牆'), 'en': ('laser pointer', 'plane mirror', 'wall')}[L]
    k = 0.85
    h, xm, W = 1.5 * k, 2.0 * k, 5.0 * k
    yw = (W - xm) * h / xm
    b = PIC + ground(-0.9, W + 0.05)
    b += r'\draw[thick] (%.3f,0) -- (%.3f,3.0);' % (W, W)
    tt = 0.1
    while tt < 3.0:
        b += r'\draw[line width=0.3pt] (%.3f,%.3f) -- (%.3f,%.3f);' % (W, tt, W + 0.15, tt + 0.15)
        tt += 0.25
    b += nlab(W + 0.2, 2.85, t[2], 'right')
    b += r'\draw[thick,fill=white,rotate around={%.2f:(0,%.3f)}] (-0.75,%.3f) rectangle (0,%.3f);' % (-D(math.atan2(h, xm)), h, h - 0.1, h + 0.1)
    b += nlab(-0.62, h + 0.5, t[0], 'above')
    b += r'\draw[line width=1.6pt] (%.3f,0.02) -- (%.3f,0.02);' % (xm - 0.4, xm + 0.4)
    b += nlab(xm, -0.1, t[1], 'below')
    b += ray(0, h, xm, 0) + ray(xm, 0, W, yw)
    b += r'\fill (%.3f,%.3f) circle (1.6pt);' % (W, yw) + nlab(W, yw, sp, 'left', 'xshift=-2pt')
    b += r'\draw[densely dashed,gray] (0,%.3f) -- (0,0);' % h + dimv(-0.95, 0, h, '1.5 m', 'left')
    b += dimh(0, xm, -0.85, '2.0 m') + dimh(0, W, -1.45, '5.0 m')
    b += r'\draw[gray] (0,-0.1) -- (0,-1.6) (%.3f,-0.55) -- (%.3f,-1.0) (%.3f,-0.1) -- (%.3f,-1.6);' % (xm, xm, W, W)
    return b + END


h15, x15, W15 = 1.5, 2.0, 5.0
y15 = (W15 - x15) * h15 / x15
Q.append(mc(2,
    r'一枝激光筆放在離地 1.5 m 處，把光束射向平放在地上的一塊小平面鏡，光束射到鏡上的位置與激光筆的水平距離是 2.0 m。反射光束射到離激光筆 5.0 m 的一幅豎直的牆上，如圖所示。光點離地多高？',
    r'A laser pointer is held 1.5 m above the floor and aims its beam at a small plane mirror lying flat on the floor. The beam strikes the mirror at a horizontal distance of 2.0 m from the laser pointer. The reflected beam hits a vertical wall 5.0 m from the laser pointer, as shown. How high above the floor is the light spot?',
    sf(y15, 3) + ' m', [sf(h15, 2) + ' m', sf(W15 * h15 / x15, 3) + ' m', sf((W15 - x15) * x15 / h15, 2) + ' m'], 'D',
    r'入射角 = 反射角，所以入射光束與反射光束跟地面所成的角相等，兩個直角三角形相似：$\dfrac{y}{5.0-2.0}=\dfrac{1.5}{2.0}$，$y=%s$ m。A：誤以為光點與激光筆一樣高；B：用了 5.0 m 而不是 3.0 m；C：比例倒轉。' % sf(y15, 3),
    r'Since $i=r$, the incident and reflected beams make equal angles with the floor, so the two right-angled triangles are similar: $\dfrac{y}{5.0-2.0}=\dfrac{1.5}{2.0}$, $y=%s$ m. A: the spot wrongly taken to be as high as the laser; B: 5.0 m used instead of 3.0 m; C: ratio inverted.' % sf(y15, 3),
    **figs(_f15)))
assert sf(y15, 3) == '2.25'


# L-MC16 中：用地上平面鏡量大廈高度
he16, d16, D16 = 1.5, 2.5, 20.0
H16 = he16 * D16 / d16
Q.append(mc(2,
    r'一名學生想量度一幢大廈的高度。她把一塊小平面鏡平放在地上，鏡與大廈底部相距 20 m。她站在鏡的另一邊，離鏡 2.5 m 時剛好在鏡中看見大廈頂部的像。她的眼睛 E 離地 1.5 m，如圖所示。大廈的高度是多少？',
    r'A student wants to measure the height of a building. She places a small plane mirror flat on the ground 20 m from the foot of the building. Standing on the other side of the mirror, she just sees the image of the top of the building in the mirror when she is 2.5 m from the mirror. Her eye E is 1.5 m above the ground, as shown. What is the height of the building?',
    sf(H16, 3) + ' m', [sf(D16 * d16 / he16, 3) + ' m', sf(H16 + he16, 3) + ' m', sf(he16 * d16 / D16, 2) + ' m'], 'B',
    r'入射角 = 反射角，所以兩個直角三角形相似：$\dfrac{H}{20}=\dfrac{1.5}{2.5}$，$H=%s$ m。A：比例倒轉；C：再加上眼睛高度；D：比例上下倒轉。' % sf(H16, 3),
    r'Since $i=r$, the two right-angled triangles are similar: $\dfrac{H}{20}=\dfrac{1.5}{2.5}$, $H=%s$ m. A: ratio inverted; C: eye height added again; D: ratio upside down.' % sf(H16, 3),
    **figs(bldfig, '1.5 m', '2.5 m', '20 m')))
# 選項排列：A 33.3 B 12.0 C 13.5 D 0.19
assert sf(H16, 3) == '12.0'

# L-MC17 難：兩光線夾角是光線與鏡面夾角的 3 倍
g17 = 180 / 5
i17 = 90 - g17
Q.append(mc(3,
    r'一條光線被平面鏡反射。入射光線與反射光線的夾角，是入射光線與鏡面夾角的 3 倍。入射角是多少？',
    r'A ray of light is reflected by a plane mirror. The angle between the incident ray and the reflected ray is 3 times the angle between the incident ray and the mirror. What is the angle of incidence?',
    dg(i17), [dg(g17), dg(45), dg(2 * g17)], 'A',
    r'設光線與鏡面的夾角為 $\theta$。兩光線與鏡面的夾角都是 $\theta$，所以兩光線的夾角 $=180^\circ-2\theta$。$180^\circ-2\theta=3\theta$，$\theta=36^\circ$，入射角 $=90^\circ-36^\circ=54^\circ$。B：$36^\circ$ 是光線與鏡面的夾角；D：$72^\circ$ 是 $2\theta$。',
    r'Let the angle between the ray and the mirror be $\theta$. Both rays make $\theta$ with the mirror, so the angle between them is $180^\circ-2\theta$. $180^\circ-2\theta=3\theta$ gives $\theta=36^\circ$, so $i=90^\circ-36^\circ=54^\circ$. B: $36^\circ$ is the angle with the mirror; D: $72^\circ$ is $2\theta$.'))
assert abs(i17 - 54) < 1e-9

# L-MC18 易：水平鏡，光線與豎直成 50°
Q.append(mc(1,
    r'一塊平面鏡平放在桌上。一條光線射到鏡上，光線與豎直方向的夾角是 $50^\circ$。反射角是多少？',
    r'A plane mirror lies flat on a table. A ray of light strikes the mirror, making an angle of $50^\circ$ with the vertical. What is the angle of reflection?',
    dg(50), [dg(40), dg(80), dg(100)], 'A',
    r'鏡水平，所以法線是豎直的。光線與豎直成 $50^\circ$，即入射角 $=50^\circ$，反射角亦是 $50^\circ$。B：誤以為要用 $90^\circ$ 減去；C：$80^\circ=2\times40^\circ$；D：$100^\circ$ 是兩光線的夾角。',
    r'The mirror is horizontal, so the normal is vertical. The ray makes $50^\circ$ with the vertical, so $i=50^\circ$ and $r=50^\circ$. B: wrongly subtracted from $90^\circ$; C: $80^\circ=2\times40^\circ$; D: $100^\circ$ is the angle between the two rays.'))


# L-MC19 中：鏡頂向前傾 10°，水平光線
def _f19(L):
    m = 100
    b = PIC + mirror(-2.0 * cs(m), -2.0 * sn(m), 2.0 * cs(m), 2.0 * sn(m), back=10)
    b += r'\draw[densely dotted] (0,-1.9) -- (0,2.1);'
    b += arc(0, 0, 90, 100, 1.85, opt='semithick') + nlab(-0.45, 1.7, dg(10), 'left')
    b += ray(-2.6, 0, 0, 0)
    b += r'\fill (0,0) circle (1.3pt);'
    return b + END


Q.append(mc(2,
    r'一塊平面鏡掛在牆上，鏡的頂部向前傾，使鏡面與豎直成 $10^\circ$。一條水平光線射到鏡上，如圖所示（側視圖）。反射光線沿哪個方向離開鏡面？',
    r'A plane mirror hangs on a wall with its top tilted forward so that the mirror makes $10^\circ$ with the vertical. A horizontal ray of light strikes the mirror as shown (side view). In which direction does the reflected ray leave the mirror?',
    ('向下，與水平成 $20^\\circ$', 'downwards at $20^\\circ$ to the horizontal'),
    [('向下，與水平成 $10^\\circ$', 'downwards at $10^\\circ$ to the horizontal'),
     ('向上，與水平成 $20^\\circ$', 'upwards at $20^\\circ$ to the horizontal'),
     ('向上，與水平成 $10^\\circ$', 'upwards at $10^\\circ$ to the horizontal')], 'B',
    r'鏡與豎直成 $10^\circ$，所以法線與水平成 $10^\circ$，並向下指向前方。水平光線的入射角是 $10^\circ$，反射光線在法線另一邊，與法線成 $10^\circ$，即與水平成 $20^\circ$ 向下。A：只計入射角；C、D：鏡頂向前傾，法線指向下方，反射光線向下而不是向上。',
    r'The mirror is at $10^\circ$ to the vertical, so the normal is at $10^\circ$ to the horizontal, pointing forward and downward. The horizontal ray has $i=10^\circ$; the reflected ray is on the other side of the normal at $10^\circ$ to it, i.e. $20^\circ$ below the horizontal. A: only the angle of incidence counted; C, D: with the top tilted forward the normal points downward, so the reflected ray goes down, not up.',
    fig=_f19('zh')))
assert abs(refl(100, 0) - 200) < 1e-9

# L-MC20 中：鏡要垂直於紙面
Q.append(mc(2,
    r'用光線箱及平面鏡驗證反射定律時，平面鏡必須豎直地放在白紙上（鏡面垂直於紙面）。若鏡向後傾斜，便看不見紙上的反射光線。主要原因是',
    r'When the laws of reflection are verified with a ray box and a plane mirror, the mirror must stand upright on the white paper (mirror surface perpendicular to the paper). If the mirror is tilted backwards, the reflected ray cannot be seen on the paper. The main reason is that',
    ('鏡傾斜時，法線不在紙面上，而反射光線、入射光線及法線在同一平面，所以反射光線離開紙面。',
     'when the mirror is tilted, the normal no longer lies in the plane of the paper; since the reflected ray, the incident ray and the normal lie in the same plane, the reflected ray leaves the paper.'),
    [('鏡傾斜時，入射角不等於反射角。', 'when the mirror is tilted, the angle of incidence is no longer equal to the angle of reflection.'),
     ('鏡傾斜時，光線被鏡吸收。', 'when the mirror is tilted, the light is absorbed by the mirror.'),
     ('鏡傾斜時，光線改為漫反射。', 'when the mirror is tilted, the light undergoes diffuse reflection instead.')], 'D',
    r'反射定律之一：入射光線、反射光線及法線在同一平面上。鏡傾斜時法線向上或向下偏離紙面，入射光線沿紙面射來，反射光線便離開紙面。入射角仍然等於反射角，所以 A 錯；鏡面仍然光滑，不會變成漫反射。',
    r'One law of reflection: the incident ray, the reflected ray and the normal lie in the same plane. When the mirror is tilted, the normal points out of the paper; the incident ray travels along the paper, so the reflected ray leaves the paper. The angles of incidence and reflection are still equal, so A is wrong; the mirror is still smooth, so there is no diffuse reflection.'))

# L-MC21 中：學生誤由鏡面量反射角
Q.append(mc(2,
    r'一名學生做反射實驗，記錄如下：\\' +
    tab([[r'入射角', dg(20), dg(35), dg(50)], [r'反射角', dg(70), dg(55), dg(40)]]) +
    r'\\他正確地量度入射角。最可能的錯誤是甚麼？',
    r'A student carries out a reflection experiment and records the following:\\' +
    tab([[r'angle of incidence', dg(20), dg(35), dg(50)], [r'angle of reflection', dg(70), dg(55), dg(40)]]) +
    r'\\He measures the angles of incidence correctly. What is the most likely mistake?',
    ('他量反射角時由鏡面量起，而不是由法線量起。', 'He measured the angles of reflection from the mirror instead of from the normal.'),
    [('他量反射角時把入射光線與反射光線的夾角記下。', 'He recorded the angle between the incident and reflected rays as the angle of reflection.'),
     ('鏡面不平滑，所以反射角不等於入射角。', 'The mirror is not smooth, so the angles of reflection do not equal the angles of incidence.'),
     ('他的法線畫成與鏡面成 $45^\\circ$。', 'He drew the normal at $45^\\circ$ to the mirror.')], 'A',
    r'每組「反射角」都等於 $90^\circ-$ 入射角（$70^\circ+20^\circ=90^\circ$ 等），即他量的是反射光線與鏡面的夾角。若記下兩光線夾角，數值應是 $2i$（$40^\circ$、$70^\circ$、$100^\circ$）。平面鏡是光滑的，誤差不會這樣有規律。',
    r'Each "angle of reflection" equals $90^\circ-i$ ($70^\circ+20^\circ=90^\circ$, etc.), so he measured the angle between the reflected ray and the mirror. Had he recorded the angle between the rays, the values would be $2i$ ($40^\circ$, $70^\circ$, $100^\circ$). A plane mirror is smooth and would not give such a regular error.'))

# L-MC22 中：電筒射向牆鏡後射中目標
a22, b22, s22 = 1.2, 1.2, 1.8
i22 = D(math.atan((s22 / 2) / a22))
Q.append(mc(2,
    r'一支電筒 A 和一個目標 B 都放在一塊豎直平面鏡前 1.2 m，兩者沿與鏡面平行的方向相距 1.8 m。由 A 射出的光經平面鏡反射後射中 B。入射角是多少？',
    r'A torch A and a target B are both 1.2 m in front of a vertical plane mirror. They are 1.8 m apart along a direction parallel to the mirror. Light from A is reflected by the mirror and hits B. What is the angle of incidence?',
    dg(i22), [dg(90 - i22), dg(D(math.atan(s22 / a22))), dg(D(math.atan(a22 / s22)))], 'D',
    r'A、B 離鏡一樣遠，入射角 = 反射角，所以反射點在兩者正前方兩點的中間，離 A 的正前方 0.9 m。$\tan i=\dfrac{0.9}{1.2}$，$i=%s^\circ$。A：$90^\circ-i$，由鏡面量起；B：用了全段 1.8 m；C：用了 $\tan i=\dfrac{1.2}{1.8}$。' % dp(i22),
    r'A and B are equally far from the mirror and $i=r$, so the reflection point is midway, 0.9 m from the point directly in front of A. $\tan i=\dfrac{0.9}{1.2}$, $i=%s^\circ$. A: $90^\circ-i$, measured from the mirror; B: the whole 1.8 m used; C: $\tan i=\dfrac{1.2}{1.8}$ used.' % dp(i22)))
assert dp(i22) == '36.9'

# L-MC23 中：反射光線與鏡面夾角是入射角的 2 倍
Q.append(mc(2,
    r'一條光線被平面鏡反射，反射光線與鏡面的夾角是入射角的 2 倍。入射角是多少？',
    r'A ray of light is reflected by a plane mirror. The angle between the reflected ray and the mirror is twice the angle of incidence. What is the angle of incidence?',
    dg(30), [dg(60), dg(45), dg(22.5)], 'C',
    r'反射光線與鏡面的夾角 $=90^\circ-r=90^\circ-i$。$90^\circ-i=2i$，$i=30^\circ$。A：$60^\circ$ 是反射光線與鏡面的夾角；B：誤以為兩者相等；D：$\dfrac{45^\circ}{2}$。',
    r'The angle between the reflected ray and the mirror $=90^\circ-r=90^\circ-i$. $90^\circ-i=2i$ gives $i=30^\circ$. A: $60^\circ$ is the angle between the reflected ray and the mirror; B: the two wrongly taken as equal; D: $\dfrac{45^\circ}{2}$.'))
# 選項：A 60 B 45 C 30 D 22.5

# L-MC24 中：鏡與水平成 65°，水平光線
m24 = 65
d24 = refl(m24, 0)
Q.append(mc(2,
    r'一塊平面鏡與水平成 $65^\circ$。一條水平光線射到鏡上，如圖所示。反射光線與水平所成的銳角是多少？',
    r'A plane mirror makes an angle of $65^\circ$ with the horizontal. A horizontal ray of light strikes the mirror as shown. What is the acute angle between the reflected ray and the horizontal?',
    dg(180 - d24), [dg(90 - m24), dg(m24), dg(m24 - (90 - m24))], 'B',
    r'水平光線與鏡面成 $65^\circ$，入射角 $=25^\circ$。入射光線的反方向是水平向左，它與反射光線的夾角 $=2i=50^\circ$，所以反射光線與水平成 $50^\circ$（向左上方）。A：$25^\circ$ 是入射角；C：$65^\circ$ 是鏡與水平的夾角；D：$65^\circ-25^\circ$，沒有意義。',
    r'The horizontal ray makes $65^\circ$ with the mirror, so $i=25^\circ$. The incident ray reversed points horizontally to the left, and the angle between it and the reflected ray is $2i=50^\circ$, so the reflected ray is at $50^\circ$ to the horizontal (up and to the left). A: $25^\circ$ is the angle of incidence; C: $65^\circ$ is the angle between the mirror and the horizontal; D: $65^\circ-25^\circ$, which has no meaning.',
    fig=scene(m24, 0, arcs=[('m-', 'h-', dg(m24), 0.9)], normal=False, show_ref=False, hor=True, Rr=2.3, M=2.0)))
assert abs(d24 - 130) < 1e-9
# 選項：A 25 B 50 C 65 D 40

# L-MC25 難：判斷題（光路可逆、像點、移動 B）
Q.append(mc(3,
    r'由一點 A 發出的光經平面鏡上的 X 點反射後到達 B 點。以下哪些陳述是正確的？\\(1) 若光改由 B 發出，經平面鏡反射後到達 A，反射點仍然是 X。\\(2) 反射光線 XB 反向延長後，會通過 A 在鏡中的像。\\(3) 若把 B 沿垂直於鏡面的方向移離鏡面（A 不動），新的反射點會移向 B 的一方。',
    r'Light from a point A is reflected at point X on a plane mirror and reaches point B. Which of the following statements is/are correct?\\(1) If light is instead sent from B and reflected by the mirror to reach A, the reflection point is still X.\\(2) When the reflected ray XB is extended backwards, it passes through the image of A in the mirror.\\(3) If B is moved away from the mirror along a direction perpendicular to the mirror (A fixed), the new reflection point moves towards the side of B.',
    st('12'), [st('1'), st('2'), st('123')], 'B',
    r'(2) 正確：反射光線看來由像點 A$^\prime$ 發出。(1) 正確：光路可逆，沿 B$\to$X$\to$A 的路徑同樣符合反射定律（入射角與反射角互換仍然相等），所以反射點仍是 X。(3) 錯誤：設 A、B 離鏡 $a$、$b$，沿鏡面相距 $s$，反射點離 A 正前方 $\dfrac{sa}{a+b}$；$b$ 增大時這距離減小，反射點移向 A 的一方。',
    r'(2) Correct: the reflected ray appears to come from the image A$^\prime$. (1) Correct: light paths are reversible; the path B$\to$X$\to$A also obeys the laws of reflection (the angles of incidence and reflection simply swap and are still equal), so the reflection point is still X. (3) Wrong: with A and B at distances $a$ and $b$ from the mirror and $s$ apart along it, the reflection point is $\dfrac{sa}{a+b}$ from the foot of A; a larger $b$ makes this smaller, so the point moves towards A.'))
# 選項：A (1) B (1)(2) C (2) D 全部

# L-MC26 中：水平鏡，光線向下 35°
Q.append(mc(2,
    r'一條光線以與水平成 $35^\circ$ 的方向向下射到一塊平放在地上的平面鏡上。反射角是多少？',
    r'A ray of light travelling downwards at $35^\circ$ to the horizontal strikes a plane mirror lying flat on the ground. What is the angle of reflection?',
    dg(55), [dg(35), dg(70), dg(110)], 'D',
    r'鏡水平，光線與水平成 $35^\circ$ 即與鏡面成 $35^\circ$，所以入射角 $=90^\circ-35^\circ=55^\circ$，反射角亦是 $55^\circ$。A：沒有由法線量起；B：$2\times35^\circ$；C：$2\times55^\circ$，是兩光線的夾角。',
    r'The mirror is horizontal, so the ray makes $35^\circ$ with the mirror; $i=90^\circ-35^\circ=55^\circ$ and $r=55^\circ$. A: not measured from the normal; B: $2\times35^\circ$; C: $2\times55^\circ$, the angle between the rays.'))
# 選項：A 35 B 70 C 110 D 55

# L-MC27 中：牙醫鏡把向下 30° 的光反射至豎直向上
Q.append(mc(2,
    r'牙醫燈射出的光以與水平成 $30^\circ$ 的方向向下行進。牙醫想用一塊小平面鏡把光豎直向上反射到病人牙齒的背面。平面鏡應與水平成多少度？',
    r'Light from a dentist’s lamp travels downwards at $30^\circ$ to the horizontal. The dentist wants to use a small plane mirror to reflect the light vertically upwards onto the back of a patient’s tooth. At what angle to the horizontal should the mirror be held?',
    dg(30), [dg(60), dg(45), dg(15)], 'A',
    r'入射光線方向（向下 $30^\circ$）與反射光線方向（豎直向上）相差 $120^\circ$，即入射光線（反方向）與反射光線的夾角 $=180^\circ-120^\circ=60^\circ$，入射角 $=30^\circ$。法線在兩者中間，與水平成 $60^\circ$；鏡垂直於法線，與水平成 $30^\circ$。B：$60^\circ$ 是法線與水平的夾角；C：只適用於水平入射光；D：$\dfrac{30^\circ}{2}$。',
    r'The incident direction ($30^\circ$ below the horizontal) and the reflected direction (vertically up) differ by $120^\circ$, so the angle between the incident ray (reversed) and the reflected ray is $180^\circ-120^\circ=60^\circ$ and $i=30^\circ$. The normal lies midway, at $60^\circ$ to the horizontal; the mirror is perpendicular to it, at $30^\circ$ to the horizontal. B: $60^\circ$ is the angle of the normal; C: only for a horizontal incident ray; D: $\dfrac{30^\circ}{2}$.'))
assert abs(refl(30, -30) - 90) < 1e-9


# L-MC28 易：四條可能的反射光線
def _f28(L):
    b = PIC + mirror(-2.6, 0, 2.6, 0, back=270)
    b += ray(2.3 * cs(150), 2.3 * sn(150), 0, 0)
    b += arc(0, 0, 150, 180, 0.9, dg(30), 1.25)
    for a_, lab in ((120, 'A'), (90, 'B'), (60, 'C'), (30, 'D')):
        b += ray(0, 0, 2.2 * cs(a_), 2.2 * sn(a_), 'semithick')
        b += nlab(2.2 * cs(a_), 2.2 * sn(a_), lab, 'above' if a_ > 45 else 'right')
    b += r'\fill (0,0) circle (1.3pt);'
    return b + END


Q.append(mc(1,
    r'一條光線射向一塊平面鏡，與鏡面成 $30^\circ$，如圖所示。哪一條是反射光線？',
    r'A ray of light strikes a plane mirror at $30^\circ$ to the mirror, as shown. Which one is the reflected ray?',
    'D', ['A', 'B', 'C'], 'D',
    r'入射角 $=90^\circ-30^\circ=60^\circ$。反射光線在法線另一邊，反射角 $=60^\circ$，即與鏡面成 $30^\circ$，是 D。C 與鏡面成 $60^\circ$（反射角 $30^\circ$），是由鏡面量角的錯誤；B 沿法線；A 與入射光線在法線同一邊。',
    r'$i=90^\circ-30^\circ=60^\circ$. The reflected ray is on the other side of the normal with $r=60^\circ$, i.e. at $30^\circ$ to the mirror: D. C is at $60^\circ$ to the mirror ($r=30^\circ$), the error of measuring from the mirror; B is along the normal; A is on the same side of the normal as the incident ray.',
    fig=_f28('zh')))

# L-MC29 中：入射角增大 10° 的判斷題
Q.append(mc(2,
    r'一塊平面鏡固定不動。入射光線的方向改變，令入射角增大 $10^\circ$。以下哪些陳述是正確的？\\(1) 反射角增大 $10^\circ$。\\(2) 反射光線與鏡面的夾角減小 $10^\circ$。\\(3) 入射光線與反射光線的夾角增大 $10^\circ$。',
    r'A plane mirror is fixed. The direction of the incident ray is changed so that the angle of incidence increases by $10^\circ$. Which of the following statements is/are correct?\\(1) The angle of reflection increases by $10^\circ$.\\(2) The angle between the reflected ray and the mirror decreases by $10^\circ$.\\(3) The angle between the incident ray and the reflected ray increases by $10^\circ$.',
    st('12'), [st('1'), st('13'), st('123')], 'B',
    r'(1) 正確：$r=i$。(2) 正確：反射光線與鏡面的夾角 $=90^\circ-r$，減小 $10^\circ$。(3) 錯誤：兩光線的夾角 $=2i$，增大 $20^\circ$。',
    r'(1) Correct: $r=i$. (2) Correct: the angle between the reflected ray and the mirror is $90^\circ-r$, which decreases by $10^\circ$. (3) Wrong: the angle between the rays is $2i$, which increases by $20^\circ$.'))


# L-MC30 難：牆上燈 → 地上鏡 → 天花板
def _f30(L):
    t = {'zh': ('平面鏡', '天花板', '牆', '燈 L', '（不按比例）'), 'en': ('plane mirror', 'ceiling', 'wall', 'lamp L', '(not to scale)')}[L]
    k = 0.72
    hL, xm, hc = 2.0 * k, 3.0 * k, 2.8 * k
    xc = xm + hc * xm / hL
    b = PIC + ground(-0.05, xc + 0.6)
    b += r'\draw[thick] (0,0) -- (0,%.3f) -- (%.3f,%.3f);' % (hc, xc + 0.6, hc)
    b += nlab(xc * 0.5, hc, t[1], 'above')
    b += nlab(0, hc - 0.25, t[2], 'left')
    b += r'\draw[line width=1.6pt] (%.3f,0.02) -- (%.3f,0.02);' % (xm - 0.3, xm + 0.3) + nlab(xm, -0.1, t[0], 'below')
    b += bulb(0.3, hL, 0.4) + nlab(0.5, hL + 0.1, t[3], 'above right')
    b += ray(0.3, hL, xm, 0) + ray(xm, 0, xc, hc)
    b += r'\fill (%.3f,%.3f) circle (1.6pt);' % (xc, hc) + nlab(xc, hc - 0.05, 'P', 'below right')
    b += dimv(-0.45, 0, hL, '2.0 m', 'left') + dimv(xc + 0.9, 0, hc, '2.8 m', 'right')
    b += dimh(0, xm, -0.85, '3.0 m')
    b += r'\draw[gray] (%.3f,-0.5) -- (%.3f,-1.0) (0,-0.05) -- (0,-1.0);' % (xm, xm)
    b += nlab(xc / 2 + 0.3, -1.35, t[4], 'below', r'font=\footnotesize')
    return b + END


hL30, xm30, hc30 = 2.0, 3.0, 2.8
xc30 = xm30 + hc30 * xm30 / hL30
Q.append(mc(3,
    r'一盞小燈 L 裝在一幅豎直的牆上，離地 2.0 m。一塊小平面鏡平放在地上，與牆相距 3.0 m。由 L 射到鏡中央的光被反射到天花板上的 P 點，天花板離地 2.8 m，如圖所示。P 與牆相距多遠？',
    r'A small lamp L is fixed on a vertical wall 2.0 m above the floor. A small plane mirror lies flat on the floor 3.0 m from the wall. Light from L striking the centre of the mirror is reflected to point P on the ceiling, which is 2.8 m above the floor, as shown. How far is P from the wall?',
    sf(xc30, 2) + ' m', [sf(hc30 * xm30 / hL30, 2) + ' m', sf(2 * xm30, 2) + ' m', sf(xm30 + hL30 * xm30 / hc30, 2) + ' m'], 'C',
    r'入射角 = 反射角，所以反射光線與地面所成的角等於入射光線與地面所成的角：每水平行 3.0 m 升高 2.0 m。升至 2.8 m 需要水平行 $\dfrac{2.8\times3.0}{2.0}=4.2$ m，P 與牆相距 $3.0+4.2=7.2$ m。A：只計鏡到 P 的水平距離；B：誤以為反射光線上升 2.0 m 便到達天花板；D：比例倒轉。',
    r'Since $i=r$, the reflected ray makes the same angle with the floor as the incident ray: it rises 2.0 m for every 3.0 m horizontally. To rise 2.8 m it travels $\dfrac{2.8\times3.0}{2.0}=4.2$ m horizontally, so P is $3.0+4.2=7.2$ m from the wall. A: only the distance from the mirror counted; B: the reflected ray wrongly taken to reach the ceiling after rising 2.0 m; D: ratio inverted.',
    **figs(_f30)))
assert sf(xc30, 2) == '7.2'
# 選項：A 4.2 B 6.0 C 7.2 D 5.1

# L-MC31 難：燈與眼睛在牆鏡前不同距離
a31, b31, s31 = 1.0, 1.5, 3.0
i31 = D(math.atan(s31 / (a31 + b31)))
x31 = s31 * a31 / (a31 + b31)
Q.append(mc(3,
    r'一盞小燈離一塊豎直平面鏡 1.0 m，一名觀察者的眼睛離同一塊鏡 1.5 m，兩者沿與鏡面平行的方向相距 3.0 m（俯視時兩者在鏡的同一邊）。觀察者在鏡中看見燈的像。由燈射到眼睛的光線，在鏡上的入射角是多少？',
    r'A small lamp is 1.0 m from a vertical plane mirror and an observer’s eye is 1.5 m from the same mirror. They are 3.0 m apart along a direction parallel to the mirror (both on the same side of the mirror). The observer sees the image of the lamp in the mirror. What is the angle of incidence on the mirror of the ray that travels from the lamp to the eye?',
    dg(float(dp(i31))), [dg(float(dp(90 - i31))), dg(float(dp(D(math.atan(1.5 / 1.0))))), dg(45)], 'A',
    r'入射角 = 反射角，兩個直角三角形相似：反射點離燈正前方 $x$，$\dfrac{x}{1.0}=\dfrac{3.0-x}{1.5}$，$x=1.2$ m，$\tan i=\dfrac{1.2}{1.0}$，$i=%s^\circ$（亦可用像：$\tan i=\dfrac{3.0}{1.0+1.5}$）。B：$90^\circ-i$；C：誤把反射點放在中間（1.5 m），$\tan i=\dfrac{1.5}{1.0}$；D：在觀察者一方用 $\tan i=\dfrac{1.5}{1.5}$。' % dp(i31),
    r'Since $i=r$, the two right-angled triangles are similar: with the reflection point $x$ from the foot of the lamp, $\dfrac{x}{1.0}=\dfrac{3.0-x}{1.5}$, $x=1.2$ m, $\tan i=\dfrac{1.2}{1.0}$, $i=%s^\circ$ (or using the image: $\tan i=\dfrac{3.0}{1.0+1.5}$). B: $90^\circ-i$; C: the point wrongly taken as midway (1.5 m), $\tan i=\dfrac{1.5}{1.0}$; D: $\tan i=\dfrac{1.5}{1.5}$ on the observer’s side.' % dp(i31)))
assert abs(x31 - 1.2) < 1e-9 and dp(i31) == '50.2'

# L-MC32 難：鏡平移
Q.append(mc(3,
    r'一條光線以入射角 $40^\circ$ 射到一塊水平的平面鏡上。入射光線不變，把平面鏡豎直向上平移 2 cm（鏡面保持水平）。以下哪些陳述是正確的？\\(1) 入射角仍然是 $40^\circ$。\\(2) 新的反射光線與原來的反射光線平行。\\(3) 新的反射光線與原來的反射光線在同一直線上。',
    r'A ray of light strikes a horizontal plane mirror with an angle of incidence of $40^\circ$. With the incident ray unchanged, the mirror is moved vertically upwards by 2 cm (remaining horizontal). Which of the following statements is/are correct?\\(1) The angle of incidence is still $40^\circ$.\\(2) The new reflected ray is parallel to the original reflected ray.\\(3) The new reflected ray lies along the same line as the original reflected ray.',
    st('12'), [st('1'), st('13'), st('123')], 'D',
    r'鏡平移時法線方向不變，入射光線方向不變，所以入射角仍是 $40^\circ$，反射光線方向不變，與原來平行，(1)、(2) 正確。但入射點改變了（沿入射光線向後移），新反射光線由新入射點射出，與原來的反射光線平行但不在同一直線上，(3) 錯誤。',
    r'When the mirror is moved parallel to itself the normal keeps its direction and so does the incident ray, so $i$ is still $40^\circ$ and the reflected ray keeps its direction: (1) and (2) are correct. But the point of incidence changes (it moves back along the incident ray), so the new reflected ray is parallel to, but displaced from, the original one: (3) is wrong.'))
# 選項：A (1) B (1)(3) C 全部 D (1)(2)
Q[-1]['opts_zh'] = [st('1')[0], st('13')[0], st('123')[0], st('12')[0]]
Q[-1]['opts_en'] = [st('1')[1], st('13')[1], st('123')[1], st('12')[1]]

# L-MC33 難：定日鏡把向下 30° 的陽光反射至向後上方 45°
d33, e33 = -30, 135
m33 = (d33 + e33) / 2
Q.append(mc(3,
    r'陽光以與水平成 $30^\circ$ 的方向向下、向東行進。一塊定日鏡要把陽光反射到西面一座塔頂的接收器，反射光線向西、向上，與水平成 $45^\circ$。定日鏡的鏡面應與水平成多少度？',
    r'Sunlight travels eastwards and downwards at $30^\circ$ to the horizontal. A heliostat mirror is to reflect the sunlight onto a receiver at the top of a tower to the west; the reflected ray travels westwards and upwards at $45^\circ$ to the horizontal. At what angle to the horizontal should the mirror surface be?',
    dg(m33), [dg(90 - m33), dg((150 - 135) / 2), dg(90 - (150 - 135) / 2)], 'B',
    r'太陽在西面。入射光線的反方向（指向太陽）是向西、向上 $30^\circ$；反射光線是向西、向上 $45^\circ$。兩者夾角 $=45^\circ-30^\circ=15^\circ$，所以入射角 $=7.5^\circ$。法線平分此角，在向西、向上 $37.5^\circ$ 的方向；鏡面垂直於法線，與水平成 $90^\circ-37.5^\circ=52.5^\circ$。A：$37.5^\circ$ 是法線與水平的夾角；C：$7.5^\circ$ 是入射角；D：$90^\circ-7.5^\circ$。',
    r'The Sun is in the west. The incident ray reversed (pointing to the Sun) is westwards and $30^\circ$ upwards; the reflected ray is westwards and $45^\circ$ upwards. The angle between them is $45^\circ-30^\circ=15^\circ$, so $i=7.5^\circ$. The normal bisects this angle, pointing west and $37.5^\circ$ upwards; the mirror is perpendicular to it, at $90^\circ-37.5^\circ=52.5^\circ$ to the horizontal. A: $37.5^\circ$ is the angle of the normal; C: $7.5^\circ$ is the angle of incidence; D: $90^\circ-7.5^\circ$.'))
assert abs(refl(m33, d33) - e33) < 1e-9 and abs(inc_angle(m33, d33) - 7.5) < 1e-9


# =====================================================================
# 反射定律 SQ（20 題）
# =====================================================================
# L-SQ1 易
g = 34
Q.append(sq(1,
    r'一條光線射向一塊平面鏡，光線與鏡面成 $34^\circ$，如圖所示。虛線為法線。',
    r'A ray of light strikes a plane mirror at $34^\circ$ to the mirror, as shown. The dashed line is the normal.',
    [P(1, 1, r'入射角是多少？', r'What is the angle of incidence?',
       r'$i=90^\circ-34^\circ=56^\circ$', r'$i=90^\circ-34^\circ=56^\circ$', '1A'),
     P(2, 2, r'反射角是多少？寫出你所用的定律。', r'What is the angle of reflection? State the law you use.',
       r'反射角 $=56^\circ$ (1A)；反射定律：入射角等於反射角 (1)', r'Angle of reflection $=56^\circ$ (1A); law of reflection: the angle of incidence equals the angle of reflection (1)', '1A+1'),
     P(1, 1, r'入射光線與反射光線的夾角是多少？', r'What is the angle between the incident ray and the reflected ray?',
       r'$2\times56^\circ=112^\circ$', r'$2\times56^\circ=112^\circ$', '1A')],
    fig=scene(0, -g, arcs=[('i', 'm-', dg(g), 0.8)])))

# L-SQ2 易
Q.append(sq(1,
    r'一名學生說：「光線與鏡面成 $25^\circ$ 射到平面鏡上，所以反射光線與法線成 $25^\circ$。」',
    r'A student says, "A ray strikes a plane mirror at $25^\circ$ to the mirror, so the reflected ray makes $25^\circ$ with the normal."',
    [P(2, 3, r'寫出兩條反射定律。', r'State the two laws of reflection.',
       r'入射光線、反射光線及法線在同一平面上 (1)；入射角等於反射角 (1)',
       r'The incident ray, the reflected ray and the normal lie in the same plane (1); the angle of incidence equals the angle of reflection (1)', '1+1'),
     P(2, 3, r'指出該學生的錯誤，並求反射光線與法線的正確夾角。', r'Point out the student’s mistake and find the correct angle between the reflected ray and the normal.',
       r'入射角應由法線量起，不是由鏡面量起 (1)；入射角 $=90^\circ-25^\circ=65^\circ$，所以反射光線與法線成 $65^\circ$ (1A)',
       r'The angle of incidence should be measured from the normal, not from the mirror (1); $i=90^\circ-25^\circ=65^\circ$, so the reflected ray makes $65^\circ$ with the normal (1A)', '1+1A')]))

# L-SQ3 中：驗證反射定律實驗（數據表）
rows3 = [[r'入射角 $i$', dg(15), dg(30), dg(45), dg(60), dg(75)], [r'反射角 $r$', dg(15), dg(31), dg(52), dg(59), dg(76)]]
rows3e = [[r'angle of incidence $i$', dg(15), dg(30), dg(45), dg(60), dg(75)], [r'angle of reflection $r$', dg(15), dg(31), dg(52), dg(59), dg(76)]]
Q.append(sq(2,
    r'一名學生用光線箱、平面鏡、量角器及白紙驗證反射定律，結果如下：\\' + tab(rows3),
    r'A student uses a ray box, a plane mirror, a protractor and white paper to verify the laws of reflection. The results are as follows:\\' + tab(rows3e),
    [P(3, 5, r'描述該學生怎樣得到入射角及反射角。', r'Describe how the student obtains the angles of incidence and reflection.',
       r'把平面鏡豎直放在白紙上，沿鏡面畫一條直線，並在入射點畫法線 (1)；用光線箱把一條窄光線沿紙面射到入射點，在入射光線及反射光線上各點兩點，移開儀器後連線 (1)；用量角器由法線量出 $i$ 和 $r$，改變 $i$ 重複 (1)',
       r'Stand the mirror upright on the paper, draw a line along the mirror surface and draw the normal at the point of incidence (1); direct a narrow ray from the ray box along the paper to the point of incidence, mark two dots on each of the incident and reflected rays and join them after removing the apparatus (1); measure $i$ and $r$ from the normal with a protractor, and repeat for other values of $i$ (1)', '1+1+1'),
     P(2, 2, r'指出哪一組數據可能有錯，並提出一個可能原因。', r'Identify the set of data that is probably wrong and suggest a possible reason.',
       r'$i=45^\circ$，$r=52^\circ$ 的一組 (1)；例如：法線畫得不準確／光線太闊，點的位置不準確／讀量角器時出錯 (1)',
       r'The set $i=45^\circ$, $r=52^\circ$ (1); e.g. the normal is not drawn accurately / the ray is too wide so the dots are not accurate / the protractor is misread (1)', '1+1'),
     P(1, 2, r'為何平面鏡必須垂直於紙面？', r'Why must the mirror be perpendicular to the paper?',
       r'使法線在紙面上，反射光線（與入射光線及法線在同一平面）才會沿紙面射出，可以畫在紙上 (1)',
       r'So that the normal lies in the plane of the paper; the reflected ray (in the same plane as the incident ray and the normal) then travels along the paper and can be marked (1)', '1')]))

# L-SQ4 中：地上鏡，激光光點
h4, x4, W4 = 1.2, 1.6, 4.0
i4 = D(math.atan(x4 / h4))
y4 = (W4 - x4) * h4 / x4
x4b = 2.0
y4b = (W4 - x4b) * h4 / x4b
Q.append(sq(2,
    r'一枝激光筆放在離地 1.2 m 處，把光束射到平放在地上的小平面鏡上，入射點與激光筆的水平距離是 1.6 m。反射光束射到離激光筆 4.0 m 的一幅豎直的牆上的 Y 點，如圖所示。',
    r'A laser pointer 1.2 m above the floor directs its beam at a small plane mirror lying flat on the floor. The point of incidence is 1.6 m horizontally from the laser pointer. The reflected beam hits point Y on a vertical wall 4.0 m from the laser pointer, as shown.',
    [P(2, 3, r'求入射角。', r'Find the angle of incidence.',
       r'法線豎直，$\tan i=\dfrac{1.6}{1.2}$ (1M)，$i=%s^\circ$ (1A)' % dp(i4),
       r'The normal is vertical: $\tan i=\dfrac{1.6}{1.2}$ (1M), $i=%s^\circ$ (1A)' % dp(i4), '1M+1A'),
     P(2, 3, r'求 Y 點離地的高度。', r'Find the height of Y above the floor.',
       r'反射角 = 入射角，$\dfrac{y}{4.0-1.6}=\dfrac{1.2}{1.6}$ (1M)，$y=%s$ m (1A)' % sf(y4, 2),
       r'$r=i$, so $\dfrac{y}{4.0-1.6}=\dfrac{1.2}{1.6}$ (1M), $y=%s$ m (1A)' % sf(y4, 2), '1M+1A'),
     P(2, 3, r'激光筆的高度不變，但改為把光束射到離激光筆 2.0 m 的地上（鏡移到該處）。牆上的光點會升高還是降低？求新的高度。',
       r'With the laser pointer at the same height, the beam is now aimed at a point on the floor 2.0 m from the laser pointer (the mirror is moved there). Will the spot on the wall rise or fall? Find its new height.',
       r'$y^\prime=\dfrac{(4.0-2.0)(1.2)}{2.0}=%s$ m (1A)；光點降低 (1)' % sf(y4b, 2),
       r'$y^\prime=\dfrac{(4.0-2.0)(1.2)}{2.0}=%s$ m (1A); the spot falls (1)' % sf(y4b, 2), '1A+1')],
    **figs(laserfig, h4, x4, W4, '1.2 m', '1.6 m', '4.0 m')))
assert dp(i4) == '53.1' and sf(y4, 2) == '1.8' and sf(y4b, 2) == '1.2'

# L-SQ5 難：用平面鏡量大廈高度
he5, d5, D5 = 1.55, 1.8, 21.6
H5 = he5 * D5 / d5
D5b = D5 - 5.0
d5b = he5 * D5b / H5
Q.append(sq(3,
    r'一名學生把一塊小平面鏡平放在地上，鏡與一幢大廈的底部相距 21.6 m。他站在鏡的另一邊，離鏡 1.8 m 時剛好在鏡中看見大廈頂部 T 的像。他的眼睛 E 離地 1.55 m，如圖所示。',
    r'A student places a small plane mirror flat on the ground 21.6 m from the foot of a building. Standing on the other side of the mirror, he just sees the image of the top T of the building in the mirror when he is 1.8 m from the mirror. His eye E is 1.55 m above the ground, as shown.',
    [P(2, 3, r'利用反射定律，解釋為何圖中兩個直角三角形相似。', r'Using the law of reflection, explain why the two right-angled triangles in the figure are similar.',
       r'法線豎直，反射角 = 入射角 (1)，所以入射光線與地面所成的角等於反射光線與地面所成的角；兩個三角形都有直角，故相似 (1)',
       r'The normal is vertical and $r=i$ (1), so the incident and reflected rays make equal angles with the ground; both triangles have a right angle, so they are similar (1)', '1+1'),
     P(2, 3, r'求大廈的高度。', r'Find the height of the building.',
       r'$\dfrac{H}{21.6}=\dfrac{1.55}{1.8}$ (1M)，$H=%s$ m (1A)' % sf(H5, 3),
       r'$\dfrac{H}{21.6}=\dfrac{1.55}{1.8}$ (1M), $H=%s$ m (1A)' % sf(H5, 3), '1M+1A'),
     P(2, 3, r'他把鏡移近大廈 5.0 m。他要站在離鏡多遠，才剛好在鏡中看見 T 的像？', r'He moves the mirror 5.0 m closer to the building. How far from the mirror must he stand to just see the image of T?',
       r'鏡與大廈相距 $21.6-5.0=16.6$ m；$\dfrac{d}{16.6}=\dfrac{1.55}{%s}$ (1M)，$d=%s$ m (1A)' % (sf(H5, 3), sf(d5b, 3)),
       r'The mirror is now $21.6-5.0=16.6$ m from the building; $\dfrac{d}{16.6}=\dfrac{1.55}{%s}$ (1M), $d=%s$ m (1A)' % (sf(H5, 3), sf(d5b, 3)), '1M+1A')],
    **figs(bldfig, '1.55 m', '1.8 m', '21.6 m')))
assert sf(H5, 3) == '18.6' and sf(d5b, 3) == '1.38'


# L-SQ6 中：陽光反射入地庫窗
def _fsq6(L):
    t = {'zh': ('陽光', '窗', '鏡放在 O'), 'en': ('sunlight', 'window', 'mirror at O')}[L]
    b = PIC
    b += ray(-2.6 * cs(42), 2.6 * sn(42), 0, 0)
    b += nlab(-2.6 * cs(42), 2.6 * sn(42), t[0], 'above')
    b += arc(0, 0, 138, 180, 0.9, dg(42), 1.25)
    b += r'\draw[thick] (-3.4,-0.5) -- (-3.4,0.5); \draw[line width=2pt] (-3.4,-0.3) -- (-3.4,0.3);' + nlab(-3.4, -0.5, t[1], 'below')
    b += r'\draw[thick,dashed,-{Stealth[length=2.4mm]}] (0,0) -- (-1.7,0); \draw[thick,dashed] (-1.7,0) -- (-3.35,0);'
    b += r'\fill (0,0) circle (1.5pt);' + nlab(0, 0, 'O', 'right')
    b += nlab(0.2, -0.45, t[2], 'below right', r'font=\footnotesize')
    return b + END


d6 = -42
m6 = (d6 + 180) / 2  # 69
Q.append(sq(2,
    r'陽光以與水平成 $42^\circ$ 的方向向下射到 O 點。要在 O 點放一塊平面鏡，把陽光沿水平方向反射回去（向陽光射來的一方），射入一扇地庫窗，如圖所示（虛線為所需的反射光線）。',
    r'Sunlight travels downwards at $42^\circ$ to the horizontal and reaches point O. A plane mirror is to be placed at O to reflect the sunlight horizontally back (towards the side from which the sunlight comes) into a basement window, as shown (the dashed line is the required reflected ray).',
    [P(1, 1, r'入射光線與所需的反射光線的夾角是多少？', r'What is the angle between the incident ray and the required reflected ray?',
       r'$42^\circ$', r'$42^\circ$', '1A'),
     P(1, 1, r'所需的入射角是多少？', r'What is the required angle of incidence?',
       r'$\dfrac{42^\circ}{2}=21^\circ$', r'$\dfrac{42^\circ}{2}=21^\circ$', '1A'),
     P(2, 3, r'平面鏡應與水平成多少度？加以解釋。', r'At what angle to the horizontal should the mirror be placed? Explain.',
       r'法線平分兩光線的夾角，與水平成 $21^\circ$ (1)；鏡垂直於法線，與水平成 $90^\circ-21^\circ=69^\circ$ (1A)',
       r'The normal bisects the angle between the rays and makes $21^\circ$ with the horizontal (1); the mirror is perpendicular to the normal, at $90^\circ-21^\circ=69^\circ$ to the horizontal (1A)', '1+1A')],
    **figs(_fsq6)))
assert abs(refl(m6, d6) - 180) < 1e-9 and abs(inc_angle(m6, d6) - 21) < 1e-9

# L-SQ7 中：用大頭針追蹤反射光線
Q.append(sq(2,
    r'一名學生沒有光線箱，要用大頭針、平面鏡、白紙、軟木板及量角器驗證「入射角等於反射角」。',
    r'A student has no ray box. She is to verify that "the angle of incidence equals the angle of reflection" using pins, a plane mirror, white paper, a soft board and a protractor.',
    [P(3, 5, r'描述她怎樣找出反射光線。', r'Describe how she can locate the reflected ray.',
       r'在紙上畫鏡線及法線，把鏡豎直放在鏡線上；在一條入射光線上插兩枝大頭針 P$_1$、P$_2$ (1)；由鏡的另一邊望入鏡中，插 P$_3$、P$_4$，使 P$_3$、P$_4$ 與 P$_1$、P$_2$ 的像在同一直線上 (1)；移開鏡及大頭針，連接 P$_3$、P$_4$ 至鏡線便是反射光線 (1)',
       r'Draw the mirror line and the normal on the paper and stand the mirror upright on the line; stick two pins P$_1$ and P$_2$ along an incident ray (1); looking into the mirror from the other side, stick P$_3$ and P$_4$ so that they are in line with the images of P$_1$ and P$_2$ (1); remove the mirror and pins and join P$_3$, P$_4$ to the mirror line: this is the reflected ray (1)', '1+1+1'),
     P(1, 2, r'寫出一項提高準確度的做法。', r'State one way to improve the accuracy.',
       r'例如：對齊大頭針的底部（大頭針的像）而不是頂部／大頭針插得豎直／同一光線上兩針相距遠一點 (1)',
       r'E.g. line up the bottoms of the pins (and their images) rather than the tops / keep the pins upright / place the two pins on each ray far apart (1)', '1'),
     P(1, 2, r'她得到反射光線後，怎樣驗證入射角等於反射角？', r'After locating the reflected ray, how does she verify that the angle of incidence equals the angle of reflection?',
       r'用量角器由法線量出入射角和反射角並比較，並以不同的入射角重複 (1)',
       r'Measure both angles from the normal with the protractor and compare them; repeat for different angles of incidence (1)', '1')]))


# L-SQ8 中：方格上 A、B 與反射點
def _fsq8(L):
    u = 0.45
    b = PIC + grid(-1 * u, 0, 11 * u, 5 * u, u)
    b += mirror(-1 * u, 0, 11 * u, 0, back=270)
    b += r'\fill (0,%.3f) circle (1.8pt);' % (4 * u) + nlab(0, 4 * u, 'A', 'above left')
    b += r'\fill (%.3f,%.3f) circle (1.8pt);' % (9 * u, 2 * u) + nlab(9 * u, 2 * u, 'B', 'above right')
    b += nlab(11 * u, 0, 'M', 'right')
    return b + END


i8 = D(math.atan(6 / 4))
Q.append(sq(2,
    r'下圖繪於方格上，每格代表 10 cm。M 為一塊平面鏡。由一點光源 A 發出的一條光線經 M 反射後通過 B 點。',
    r'The figure is drawn on a grid in which each square represents 10 cm. M is a plane mirror. A ray of light from a point source A is reflected by M and passes through point B.',
    [P(2, 3, r'求反射點與 A 正下方鏡上一點的距離。', r'Find the distance between the reflection point and the point on the mirror directly below A.',
       r'設距離為 $x$ 格：$\dfrac{x}{4}=\dfrac{9-x}{2}$ (1M)，$x=6$ 格 $=60$ cm (1A)',
       r'Let the distance be $x$ squares: $\dfrac{x}{4}=\dfrac{9-x}{2}$ (1M), $x=6$ squares $=60$ cm (1A)', '1M+1A'),
     P(2, 2, r'求入射角。', r'Find the angle of incidence.',
       r'$\tan i=\dfrac{6}{4}$ (1M)，$i=%s^\circ$ (1A)' % dp(i8), r'$\tan i=\dfrac{6}{4}$ (1M), $i=%s^\circ$ (1A)' % dp(i8), '1M+1A'),
     P(1, 2, r'利用方格數據，說明在該點反射時符合反射定律。', r'Using the grid data, show that the law of reflection is obeyed at this point.',
       r'反射光線一方：$\tan r=\dfrac{9-6}{2}=1.5=\tan i$，所以 $r=i$ (1)',
       r'On the side of the reflected ray: $\tan r=\dfrac{9-6}{2}=1.5=\tan i$, so $r=i$ (1)', '1')],
    fig=_fsq8('zh')))
assert dp(i8) == '56.3'


# L-SQ9 難：兩塊平行平面鏡之間的光線（導光）
def _fsq9(L):
    t = {'zh': '（不按比例）', 'en': '(not to scale)'}[L]
    Lm, dd = 8.75, 0.7  # 長度比 50 : 4.0 = 12.5，畫齊 8 次反射
    stp = dd * math.tan(R(60))
    b = PIC + mirror(0, 0, Lm, 0, back=270) + mirror(0, dd, Lm, dd, back=90)
    xs = [0.0]
    while xs[-1] + stp <= Lm - 0.1:
        xs.append(xs[-1] + stp)
    b += ray(-1.2 * cs(30), 1.2 * sn(30), 0, 0)
    for k in range(len(xs) - 1):
        y1, y2 = (0, dd) if k % 2 == 0 else (dd, 0)
        b += ray(xs[k], y1, xs[k + 1], y2, 'semithick')
    yl = 0 if (len(xs) - 1) % 2 == 0 else dd
    xe = Lm + 0.3
    ye = yl + (xe - xs[-1]) / stp * (1 if yl == 0 else -1)
    b += ray(xs[-1], yl, xe, ye, 'semithick')
    b += r'\draw[dashed] (0,0) -- (0,0.65);'
    b += arc(0, 0, 90, 150, 0.35, r'\footnotesize ' + dg(60), 0.62)
    b += dimv(Lm + 0.75, 0, dd, '4.0 cm')
    b += dimh(0, Lm, -0.55, '50 cm')
    b += r'\draw[gray] (0,-0.1) -- (0,-0.7) (%.3f,-0.1) -- (%.3f,-0.7);' % (Lm, Lm)
    b += nlab(0, 0, 'X', 'below left')
    b += nlab(Lm / 2, -0.95, t, 'below', r'font=\footnotesize')
    return b + END


d9, i9, L9 = 4.0, 60, 50.0
st9 = d9 * math.tan(R(i9))
n9 = int(L9 // st9) + 1
Q.append(sq(3,
    r'兩塊長 50 cm 的平面鏡互相平行，鏡面相向，相距 4.0 cm。一條光線在其中一塊鏡的一端 X 點以入射角 $60^\circ$ 射到鏡上，然後在兩鏡之間來回反射，如圖所示（不按比例）。',
    r'Two plane mirrors, each 50 cm long, are parallel to each other with their reflecting surfaces facing each other, 4.0 cm apart. A ray of light strikes one mirror at point X at one end with an angle of incidence of $60^\circ$, and is then reflected back and forth between the mirrors, as shown (not to scale).',
    [P(2, 3, r'解釋為何光線在每一次反射時的入射角都是 $60^\circ$。', r'Explain why the angle of incidence is $60^\circ$ at every reflection.',
       r'兩塊鏡平行，所以兩鏡的法線互相平行 (1)；反射角 = 入射角 = $60^\circ$，反射光線與另一鏡的法線所成的角（交錯角）亦是 $60^\circ$，如此類推 (1)',
       r'The mirrors are parallel, so their normals are parallel (1); $r=i=60^\circ$, and the reflected ray makes the same angle (alternate angles) of $60^\circ$ with the normal of the other mirror, and so on (1)', '1+1'),
     P(2, 3, r'求相鄰兩次反射（在不同的鏡上）的反射點沿鏡面方向的距離。', r'Find the distance, measured along the mirrors, between two successive reflection points (on different mirrors).',
       r'$x=4.0\tan60^\circ$ (1M) $=%s$ cm (1A)' % sf(st9, 3), r'$x=4.0\tan60^\circ$ (1M) $=%s$ cm (1A)' % sf(st9, 3), '1M+1A'),
     P(2, 3, r'包括在 X 點的一次，光線在離開兩鏡之前共被反射多少次？', r'Including the reflection at X, how many times is the ray reflected before it leaves the mirrors?',
       r'$\dfrac{50}{%s}=%s$ (1M)，所以 X 之後再反射 %d 次，共 %d 次 (1A)' % (sf(st9, 3), sf(L9 / st9, 3), n9 - 1, n9),
       r'$\dfrac{50}{%s}=%s$ (1M), so there are %d more reflections after X, %d in total (1A)' % (sf(st9, 3), sf(L9 / st9, 3), n9 - 1, n9), '1M+1A')],
    **figs(_fsq9)))
assert sf(st9, 3) == '6.93' and n9 == 8

# L-SQ10 中：斜鏡 25°，豎直光線
d10 = refl(25, -90)
Q.append(sq(2,
    r'一塊平面鏡與水平成 $25^\circ$。一條豎直向下的光線射到鏡上，如圖所示。',
    r'A plane mirror makes an angle of $25^\circ$ with the horizontal. A ray of light travelling vertically downwards strikes the mirror, as shown.',
    [P(1, 1, r'入射角是多少？', r'What is the angle of incidence?',
       r'$25^\circ$', r'$25^\circ$', '1A'),
     P(2, 3, r'求反射光線與水平所成的角。', r'Find the angle between the reflected ray and the horizontal.',
       r'兩光線的夾角 $=2\times25^\circ=50^\circ$ (1M)，反射光線與水平成 $90^\circ-50^\circ=40^\circ$ (1A)',
       r'Angle between the rays $=2\times25^\circ=50^\circ$ (1M), so the reflected ray makes $90^\circ-50^\circ=40^\circ$ with the horizontal (1A)', '1M+1A'),
     P(1, 2, r'要使反射光線水平射出，鏡應與水平成多少度？', r'For the reflected ray to travel horizontally, at what angle to the horizontal should the mirror be?',
       r'$45^\circ$（入射角 $45^\circ$，兩光線成 $90^\circ$）', r'$45^\circ$ ($i=45^\circ$ and the rays are at $90^\circ$)', '1A')],
    fig=scene(25, -90, arcs=[('m-', 'h-', dg(25), 1.2)], normal=True, show_ref=True, hor=True, Rr=2.0, M=2.4)))
assert abs((180 - d10) - 40) < 1e-9

# L-SQ11 易
Q.append(sq(1,
    r'一條光線沿法線射向一塊平面鏡。',
    r'A ray of light travels along the normal towards a plane mirror.',
    [P(2, 2, r'入射角和反射角各是多少？描述反射光線的路徑。', r'What are the angle of incidence and the angle of reflection? Describe the path of the reflected ray.',
       r'入射角 = 反射角 = $0^\circ$ (1)；反射光線沿原路反射回去 (1)',
       r'Angle of incidence = angle of reflection = $0^\circ$ (1); the reflected ray goes back along its own path (1)', '1+1'),
     P(1, 2, r'為何入射角和反射角都由法線量起，而不是由反射面量起？', r'Why are the angles of incidence and reflection measured from the normal rather than from the reflecting surface?',
       r'在曲面或粗糙表面上不能清楚定出與表面的夾角，但每一點都有一條確定的法線 (1)',
       r'For curved or rough surfaces the angle with the surface is not well defined, but every point has a definite normal (1)', '1')]))

# L-SQ12 中：學生量的是與鏡面的夾角（表）
th12 = [15, 28, 40, 57, 71]
ph12 = [16, 27, 40, 58, 70]
Q.append(sq(2,
    r'一名學生量度入射光線與鏡面的夾角 $\theta$ 及反射光線與鏡面的夾角 $\phi$，結果如下：\\' +
    tab([[r'$\theta$'] + [dg(x) for x in th12], [r'$\phi$'] + [dg(x) for x in ph12]]),
    r'A student measures the angle $\theta$ between the incident ray and the mirror and the angle $\phi$ between the reflected ray and the mirror. The results are as follows:\\' +
    tab([[r'$\theta$'] + [dg(x) for x in th12], [r'$\phi$'] + [dg(x) for x in ph12]]),
    [P(2, 3, r'求每組的入射角 $i$ 及反射角 $r$。', r'Find the angle of incidence $i$ and the angle of reflection $r$ for each set.',
       r'$i=90^\circ-\theta$：' + '、'.join(dg(90 - x) for x in th12) + r' (1)；$r=90^\circ-\phi$：' + '、'.join(dg(90 - x) for x in ph12) + ' (1)',
       r'$i=90^\circ-\theta$: ' + ', '.join(dg(90 - x) for x in th12) + r' (1); $r=90^\circ-\phi$: ' + ', '.join(dg(90 - x) for x in ph12) + ' (1)', '1+1'),
     P(1, 2, r'這些結果支持反射定律嗎？加以解釋。', r'Do these results support the law of reflection? Explain.',
       r'支持：每組的 $i$ 與 $r$ 相差不多於 $1^\circ$，在實驗誤差之內，$i=r$ (1)',
       r'Yes: in each set $i$ and $r$ differ by at most $1^\circ$, within experimental error, so $i=r$ (1)', '1'),
     P(1, 2, r'提出一個 $i$ 與 $r$ 相差 $1^\circ$ 的可能原因。', r'Suggest a possible reason why $i$ and $r$ differ by $1^\circ$.',
       r'例如：光線有一定闊度，點的位置不準／鏡線畫得不準確（鏡的反射面在玻璃背面）／量角器讀數誤差 (1)',
       r'E.g. the ray has a finite width so the dots are not exact / the mirror line is not drawn exactly (the reflecting surface is at the back of the glass) / reading error of the protractor (1)', '1')]))

# L-SQ13 難：偏向角
i13 = (180 - 70) / 2
Q.append(sq(3,
    r'一條光線以入射角 $i$ 射到一塊平面鏡上並被反射。光線的行進方向改變了 $\delta$（$\delta$ 稱為偏向角，是反射光線與入射光線延長線的夾角）。',
    r'A ray of light strikes a plane mirror with angle of incidence $i$ and is reflected. The direction of travel of the ray changes by $\delta$ ($\delta$ is called the angle of deviation, the angle between the reflected ray and the forward extension of the incident ray).',
    [P(2, 3, r'證明 $\delta=180^\circ-2i$。', r'Show that $\delta=180^\circ-2i$.',
       r'入射光線與反射光線的夾角 $=i+r=2i$ (1)；入射光線延長線與入射光線成 $180^\circ$，所以 $\delta=180^\circ-2i$ (1)',
       r'The angle between the incident and reflected rays is $i+r=2i$ (1); the forward extension of the incident ray is at $180^\circ$ to the incident ray, so $\delta=180^\circ-2i$ (1)', '1+1'),
     P(1, 2, r'若 $\delta=70^\circ$，求 $i$。', r'If $\delta=70^\circ$, find $i$.',
       r'$i=\dfrac{180^\circ-70^\circ}{2}=%s^\circ$' % ang(i13), r'$i=\dfrac{180^\circ-70^\circ}{2}=%s^\circ$' % ang(i13), '1A'),
     P(1, 2, r'入射角為多少時 $\delta$ 最大？描述此時的反射光線。', r'For what angle of incidence is $\delta$ greatest? Describe the reflected ray in this case.',
       r'$i=0^\circ$ 時 $\delta=180^\circ$ 最大，反射光線沿原路返回 (1)',
       r'$\delta$ is greatest ($180^\circ$) when $i=0^\circ$; the reflected ray goes back along its own path (1)', '1')]))
assert i13 == 55


# L-SQ14 易：圖中四個角
def _fsq14(L):
    g = 28
    return scene(0, -g, arcs=[('i', 'm-', '$p$', 0.65), ('i', 'n', '$q$', 0.95), ('r', 'n', '$r$', 0.95), ('r', 'm+', '$s$', 0.65)])


Q.append(sq(1,
    r'圖中一條光線被平面鏡反射，虛線為法線。已知 $p=28^\circ$。',
    r'In the figure, a ray of light is reflected by a plane mirror. The dashed line is the normal. It is given that $p=28^\circ$.',
    [P(1, 1, r'哪一個角是入射角？', r'Which angle is the angle of incidence?', r'$q$', r'$q$', '1A'),
     P(3, 3, r'求 $q$、$r$ 及 $s$。', r'Find $q$, $r$ and $s$.',
       r'$q=90^\circ-28^\circ=62^\circ$ (1A)；$r=q=62^\circ$ (1A)；$s=90^\circ-62^\circ=28^\circ$ (1A)',
       r'$q=90^\circ-28^\circ=62^\circ$ (1A); $r=q=62^\circ$ (1A); $s=90^\circ-62^\circ=28^\circ$ (1A)', '1A+1A+1A')],
    fig=_fsq14('zh')))


# L-SQ15 中：俯視，A、B 在牆鏡前
def _fsq15(L):
    k = 1.3
    a, bb, ss = 0.8 * k, 2.0 * k, 2.8 * k
    x = ss * a / (a + bb)
    b = PIC + mirror(-0.6, 0, ss + 0.6, 0, back=270)
    b += r'\fill (0,%.3f) circle (1.8pt);' % a + nlab(0, a, 'A', 'above left')
    b += r'\fill (%.3f,%.3f) circle (1.8pt);' % (ss, bb) + nlab(ss, bb, 'B', 'above right')
    b += r'\draw[densely dashed,gray] (0,0) -- (0,%.3f) (%.3f,0) -- (%.3f,%.3f);' % (a, ss, ss, bb)
    b += ray(0, a, x, 0) + ray(x, 0, ss, bb)
    b += nlab(x, 0, 'X', 'below', 'yshift=-2pt')
    b += dimv(-0.35, 0, a, '0.8 m', 'left') + dimv(ss + 0.4, 0, bb, '2.0 m', 'right')
    b += dimh(0, ss, -0.75, '2.8 m')
    b += r'\draw[gray] (0,-0.25) -- (0,-0.9) (%.3f,-0.25) -- (%.3f,-0.9);' % (ss, ss)
    return b + END


x15b = 2.8 * 0.8 / (0.8 + 2.0)
i15b = D(math.atan(x15b / 0.8))
Q.append(sq(2,
    r'圖為俯視圖。一支激光筆 A 離一塊豎直平面鏡 0.8 m，一個目標 B 離鏡 2.0 m，兩者沿鏡面方向相距 2.8 m。由 A 射出的激光在鏡上 X 點反射後射中 B。',
    r'The figure is a top view. A laser pointer A is 0.8 m from a vertical plane mirror and a target B is 2.0 m from the mirror. They are 2.8 m apart along the mirror. The laser beam from A is reflected at point X on the mirror and hits B.',
    [P(1, 2, r'解釋為何圖中兩個直角三角形相似。', r'Explain why the two right-angled triangles in the figure are similar.',
       r'入射角 = 反射角，所以兩光線與鏡面所成的角相等，加上各有一個直角 (1)',
       r'Since $i=r$, the two rays make equal angles with the mirror, and each triangle has a right angle (1)', '1'),
     P(2, 3, r'求 X 與 A 正前方鏡上一點的距離。', r'Find the distance of X from the point on the mirror directly in front of A.',
       r'$\dfrac{x}{0.8}=\dfrac{2.8-x}{2.0}$ (1M)，$x=%s$ m (1A)' % sf(x15b, 2), r'$\dfrac{x}{0.8}=\dfrac{2.8-x}{2.0}$ (1M), $x=%s$ m (1A)' % sf(x15b, 2), '1M+1A'),
     P(1, 2, r'求入射角。', r'Find the angle of incidence.',
       r'$\tan i=\dfrac{0.8}{0.8}=1$，$i=%s^\circ$' % ang(round(i15b, 6)), r'$\tan i=\dfrac{0.8}{0.8}=1$, $i=%s^\circ$' % ang(round(i15b, 6)), '1A')],
    fig=_fsq15('zh')))
assert abs(x15b - 0.8) < 1e-9 and abs(i15b - 45) < 1e-9


# L-SQ16 難：鏡頂向前傾 12°，水平光線，射到地上
def _fsq16(L):
    t = {'zh': ('燈', '平面鏡', '牆', '地面'), 'en': ('lamp', 'plane mirror', 'wall', 'floor')}[L]
    k = 1.0
    h = 1.5 * k
    lean = 12
    b = PIC + ground(-4.9, 0.6)
    b += r'\draw[thick] (0.25,0) -- (0.25,2.6);'
    tt = 0.1
    while tt < 2.6:
        b += r'\draw[line width=0.3pt] (0.25,%.3f) -- (0.4,%.3f);' % (tt, tt + 0.15)
        tt += 0.25
    # 鏡經 (0,h)，方向 90+lean（頂部向左前傾）
    m = 90 + lean
    L1, L2 = 0.75, 0.75
    b += mirror(-L2 * cs(m), h - L2 * sn(m), L1 * cs(m), h + L1 * sn(m), back=lean)
    b += r'\draw[densely dotted] (0,%.3f) -- (0,%.3f);' % (h - 0.9, h + 1.0)
    b += arc(0, h, 90, m, 0.75) + nlab(-0.3, h + 0.95, dg(lean), 'left')
    b += bulb(-3.75, h, 0.6) + nlab(-3.75, h + 0.25, t[0], 'above')
    b += ray(-3.45, h, 0, h)
    b += dimv(-4.45, 0, h, '1.5 m', 'left')
    b += nlab(0.35, 2.45, t[2], 'right') + r'\draw[thin] (-0.12,%.3f) -- (-0.9,%.3f);' % (h - 0.5, h - 0.75) + nlab(-0.9, h - 0.75, t[1], 'left')
    b += r'\fill (0,%.3f) circle (1.3pt);' % h
    return b + END


lean16, h16 = 12, 1.5
x16 = h16 / math.tan(R(2 * lean16))
Q.append(sq(3,
    r'一塊平面鏡掛在牆上，鏡的頂部向前傾，使鏡面與豎直成 $12^\circ$。一盞燈射出一條離地 1.5 m 的水平光線，射到鏡上，如圖所示（側視圖）。',
    r'A plane mirror hangs on a wall with its top tilted forward so that the mirror makes $12^\circ$ with the vertical. A lamp sends a horizontal ray 1.5 m above the floor onto the mirror, as shown (side view).',
    [P(1, 1, r'入射角是多少？', r'What is the angle of incidence?', r'$12^\circ$（法線與水平成 $12^\circ$）', r'$12^\circ$ (the normal is at $12^\circ$ to the horizontal)', '1A'),
     P(1, 2, r'描述反射光線的方向。', r'Describe the direction of the reflected ray.',
       r'向下（向燈的一方），與水平成 $2\times12^\circ=24^\circ$', r'Downwards (back towards the lamp side) at $2\times12^\circ=24^\circ$ to the horizontal', '1A'),
     P(2, 3, r'反射光線射到地上。求落點與入射點正下方一點的距離。', r'The reflected ray reaches the floor. Find the distance between this point and the point on the floor directly below the point of incidence.',
       r'$\tan24^\circ=\dfrac{1.5}{x}$ (1M)，$x=%s$ m (1A)' % sf(x16, 3), r'$\tan24^\circ=\dfrac{1.5}{x}$ (1M), $x=%s$ m (1A)' % sf(x16, 3), '1M+1A'),
     P(1, 2, r'鏡應怎樣放置，反射光線才會沿原路射回燈？', r'How should the mirror be placed so that the reflected ray returns along its path to the lamp?',
       r'把鏡放回豎直位置（鏡面垂直於水平光線，入射角 $0^\circ$）(1)', r'Make the mirror vertical (perpendicular to the horizontal ray, so $i=0^\circ$) (1)', '1')],
    **figs(_fsq16)))
assert sf(x16, 3) == '3.37'


# L-SQ17 易：豎直鏡，畫法線及反射光線
def _fsq17(L):
    b = PIC + mirror(0, -2.0, 0, 2.0, back=0)
    d = 40  # 入射光線行進方向（向右上 40°），與鏡面成 50°
    b += ray(-2.3 * cs(d), -2.3 * sn(d), 0, 0)
    b += arc(0, 0, 180 + d, 270, 0.7, dg(50), 1.0)
    b += r'\fill (0,0) circle (1.3pt);' + nlab(0, 0, 'O', 'right', 'xshift=3pt')
    return b + END


Q.append(sq(1,
    r'一條光線射到一塊豎直平面鏡上的 O 點，光線與鏡面成 $50^\circ$，如圖所示。',
    r'A ray of light strikes a vertical plane mirror at point O, making $50^\circ$ with the mirror, as shown.',
    [P(2, 0, r'在圖上畫出在 O 點的法線及反射光線。', r'On the figure, draw the normal at O and the reflected ray.',
       r'法線：經 O 的水平虛線 (1)；反射光線：在法線上方，與法線成 $40^\circ$，箭咀指離鏡面 (1)',
       r'Normal: horizontal dashed line through O (1); reflected ray: above the normal at $40^\circ$ to it, arrow pointing away from the mirror (1)', '1+1'),
     P(1, 1, r'寫出入射角及反射角。', r'Write down the angle of incidence and the angle of reflection.',
       r'兩者都是 $40^\circ$', r'Both are $40^\circ$', '1A'),
     P(1, 2, r'若另一條光線沿反射光線的反方向射到 O 點，它的反射光線會怎樣？', r'If another ray strikes O travelling in the opposite direction along the reflected ray, what happens to its reflected ray?',
       r'沿原來入射光線的路徑反方向射出（光路可逆）(1)', r'It leaves along the path of the original incident ray in the reverse direction (light paths are reversible) (1)', '1')],
    fig=_fsq17('zh')))

# L-SQ18 中：鏡向後傾，反射光線離開紙面
Q.append(sq(2,
    r'一名學生把平面鏡豎立在白紙上，用光線箱沿紙面射出一條窄光線，在紙上看見反射光線。接着他把鏡的頂部向後傾斜（鏡底仍在紙上的同一直線），發覺紙上再看不見反射光線。',
    r'A student stands a plane mirror upright on white paper and directs a narrow ray from a ray box along the paper. He sees the reflected ray on the paper. He then tilts the top of the mirror backwards (the bottom of the mirror stays on the same line on the paper) and finds that the reflected ray can no longer be seen on the paper.',
    [P(1, 2, r'寫出與此現象有關的反射定律。', r'State the law of reflection related to this observation.',
       r'入射光線、反射光線及法線在同一平面上', r'The incident ray, the reflected ray and the normal lie in the same plane', '1'),
     P(2, 3, r'解釋為何鏡傾斜後紙上看不見反射光線。', r'Explain why the reflected ray cannot be seen on the paper after the mirror is tilted.',
       r'鏡傾斜後，法線指向紙面上方，不再在紙面上 (1)；入射光線沿紙面，而反射光線須與入射光線及法線在同一平面，所以反射光線向上離開紙面 (1)',
       r'After tilting, the normal points upwards out of the paper (1); the incident ray is along the paper, and the reflected ray must be in the plane of the incident ray and the normal, so it leaves the paper upwards (1)', '1+1'),
     P(1, 2, r'此時入射角是否仍然等於反射角？', r'Is the angle of incidence still equal to the angle of reflection?',
       r'是，反射定律仍然成立，只是反射光線不在紙面上', r'Yes, the laws still hold; the reflected ray is just not on the paper', '1')]))


# L-SQ19 中：牙醫鏡
def _fsq19(L):
    t = {'zh': ('燈光', '牙齒', '鏡放在 O'), 'en': ('lamp light', 'tooth', 'mirror at O')}[L]
    b = PIC + r'\draw[densely dotted] (-2.8,0) -- (1.2,0);'
    b += ray(-2.5 * cs(20), 2.5 * sn(20), 0, 0)
    b += nlab(-2.5 * cs(20), 2.5 * sn(20), t[0], 'above')
    b += arc(0, 0, 160, 180, 1.3, dg(20), 1.65)
    b += r'\draw[thick,dashed,-{Stealth[length=2.4mm]}] (0,0) -- (0,1.0); \draw[thick,dashed] (0,1.0) -- (0,2.0);'
    b += r'\draw[thick,fill=gray!15] (-0.35,2.05) .. controls (-0.35,2.6) and (0.35,2.6) .. (0.35,2.05) -- cycle;' + nlab(0.35, 2.3, t[1], 'right')
    b += r'\fill (0,0) circle (1.5pt);' + nlab(0, 0, 'O', 'below')
    b += nlab(0.3, -0.35, t[2], 'below right', r'font=\footnotesize')
    return b + END


d19 = -20
m19 = (d19 + 90) / 2
Q.append(sq(2,
    r'牙醫用一塊小平面鏡把燈光反射到牙齒的背面。',
    r'A dentist uses a small plane mirror to reflect lamp light onto the back of a tooth.',
    [P(1, 2, r'若燈光水平射到鏡上，要把光豎直向上反射，鏡應與水平成多少度？', r'If the lamp light strikes the mirror horizontally, at what angle to the horizontal should the mirror be to reflect the light vertically upwards?',
       r'$45^\circ$', r'$45^\circ$', '1A'),
     P(2, 3, r'改為燈光以與水平成 $20^\circ$ 的方向向下射到 O 點，要把光豎直向上反射到牙齒（圖中虛線）。求所需的入射角。',
       r'The lamp light now travels downwards at $20^\circ$ to the horizontal to point O, and is to be reflected vertically upwards to the tooth (dashed line in the figure). Find the required angle of incidence.',
       r'入射光線（反方向）與反射光線的夾角 $=90^\circ-20^\circ=70^\circ$ (1M)，$i=35^\circ$ (1A)',
       r'Angle between the incident ray (reversed) and the reflected ray $=90^\circ-20^\circ=70^\circ$ (1M), $i=35^\circ$ (1A)', '1M+1A'),
     P(1, 2, r'在這情況下，鏡應與水平成多少度？', r'In this case, at what angle to the horizontal should the mirror be?',
       r'法線與豎直成 $35^\circ$，鏡與水平成 $35^\circ$', r'The normal is at $35^\circ$ to the vertical, so the mirror is at $35^\circ$ to the horizontal', '1A')],
    **figs(_fsq19)))
assert abs(refl(m19, d19) - 90) < 1e-9 and abs(inc_angle(m19, d19) - 35) < 1e-9

# L-SQ20 易
Q.append(sq(1,
    r'一條光線射到一塊平面鏡上後，沿原路反射回去。',
    r'A ray of light strikes a plane mirror and is reflected back along its own path.',
    [P(1, 1, r'入射角是多少？', r'What is the angle of incidence?', r'$0^\circ$', r'$0^\circ$', '1A'),
     P(1, 1, r'光線與鏡面的夾角是多少？', r'What is the angle between the ray and the mirror?', r'$90^\circ$', r'$90^\circ$', '1A'),
     P(2, 2, r'改為讓光線與鏡面成 $75^\circ$ 射到鏡上。求入射光線與反射光線的夾角。', r'The ray is now made to strike the mirror at $75^\circ$ to the mirror. Find the angle between the incident ray and the reflected ray.',
       r'$i=90^\circ-75^\circ=15^\circ$ (1M)；夾角 $=2\times15^\circ=30^\circ$ (1A)', r'$i=90^\circ-75^\circ=15^\circ$ (1M); angle $=2\times15^\circ=30^\circ$ (1A)', '1M+1A')]))


# =====================================================================
# 反射定律 S（13 題）
# =====================================================================
Q.append(s(1, 2, 3,
    r'一條光線射到一塊平面鏡上，光線與鏡面成 $18^\circ$。求入射光線與反射光線的夾角。',
    r'A ray of light strikes a plane mirror at $18^\circ$ to the mirror. Find the angle between the incident ray and the reflected ray.',
    r'入射角 $=90^\circ-18^\circ=72^\circ$ (1M)\par 夾角 $=2\times72^\circ=144^\circ$ (1A)',
    r'Angle of incidence $=90^\circ-18^\circ=72^\circ$ (1M)\par Angle between the rays $=2\times72^\circ=144^\circ$ (1A)'))

Q.append(s(1, 2, 3,
    r'一條光線被平面鏡反射，入射光線與反射光線的夾角是 $112^\circ$。求反射光線與鏡面的夾角。',
    r'A ray of light is reflected by a plane mirror. The angle between the incident ray and the reflected ray is $112^\circ$. Find the angle between the reflected ray and the mirror.',
    r'反射角 $=\dfrac{112^\circ}{2}=56^\circ$ (1M)\par 反射光線與鏡面的夾角 $=90^\circ-56^\circ=34^\circ$ (1A)',
    r'Angle of reflection $=\dfrac{112^\circ}{2}=56^\circ$ (1M)\par Angle between the reflected ray and the mirror $=90^\circ-56^\circ=34^\circ$ (1A)'))

Q.append(s(1, 2, 3,
    r'一塊平面鏡平放在地上。一條光線射到鏡上，入射光線與豎直方向成 $28^\circ$。求反射光線與入射光線的夾角。',
    r'A plane mirror lies flat on the floor. A ray of light strikes it, the incident ray making $28^\circ$ with the vertical. Find the angle between the reflected ray and the incident ray.',
    r'法線豎直，入射角 $=28^\circ$，反射角 $=28^\circ$ (1M)\par 夾角 $=2\times28^\circ=56^\circ$ (1A)',
    r'The normal is vertical, so $i=28^\circ$ and $r=28^\circ$ (1M)\par Angle between the rays $=2\times28^\circ=56^\circ$ (1A)'))

he, d_, D_ = 1.5, 2.4, 12.0
Hs4 = he * D_ / d_
Q.append(s(2, 2, 4,
    r'雨後地上有一個平靜的水窪，可視為一塊水平的平面鏡。一名學生站在離水窪 2.4 m 處，剛好在水中看見一棵樹頂部的像，樹與水窪相距 12.0 m。他的眼睛離地 1.5 m。求樹的高度。',
    r'After rain, a calm puddle on the ground acts as a horizontal plane mirror. A student standing 2.4 m from the puddle just sees the image of the top of a tree in the water. The tree is 12.0 m from the puddle. His eyes are 1.5 m above the ground. Find the height of the tree.',
    r'入射角 = 反射角，兩個直角三角形相似：$\dfrac{H}{12.0}=\dfrac{1.5}{2.4}$ (1M)\par $H=%s$ m (1A)' % sf(Hs4, 2),
    r'Since $i=r$, the two right-angled triangles are similar: $\dfrac{H}{12.0}=\dfrac{1.5}{2.4}$ (1M)\par $H=%s$ m (1A)' % sf(Hs4, 2)))
assert sf(Hs4, 2) == '7.5'

h5, x5, c5 = 0.60, 0.80, 2.4
xc5 = c5 * x5 / h5
Q.append(s(2, 2, 4,
    r'一枝激光筆放在離地 0.60 m 處，把光束射到平放在地上的小平面鏡，入射點與激光筆的水平距離是 0.80 m。反射光束射到離地 2.4 m 的天花板上。求天花板上的光點與入射點的水平距離。',
    r'A laser pointer 0.60 m above the floor aims its beam at a small plane mirror lying flat on the floor. The point of incidence is 0.80 m horizontally from the laser pointer. The reflected beam hits the ceiling, which is 2.4 m above the floor. Find the horizontal distance between the spot on the ceiling and the point of incidence.',
    r'入射角 = 反射角，反射光束每升高 0.60 m 便水平行 0.80 m：$\dfrac{x}{2.4}=\dfrac{0.80}{0.60}$ (1M)\par $x=%s$ m (1A)' % sf(xc5, 2),
    r'Since $i=r$, the reflected beam travels 0.80 m horizontally for every 0.60 m it rises: $\dfrac{x}{2.4}=\dfrac{0.80}{0.60}$ (1M)\par $x=%s$ m (1A)' % sf(xc5, 2)))
assert sf(xc5, 2) == '3.2'

a6, b6, s6 = 0.5, 1.5, 3.0
x6 = s6 * a6 / (a6 + b6)
Q.append(s(2, 2, 4,
    r'一點光源 A 離一塊豎直平面鏡 0.5 m，一點 B 離鏡 1.5 m，A、B 沿與鏡面平行的方向相距 3.0 m。由 A 發出的光經鏡反射後到達 B。求反射點與 A 正前方鏡上一點的距離。',
    r'A point source A is 0.5 m from a vertical plane mirror and a point B is 1.5 m from the mirror. A and B are 3.0 m apart along a direction parallel to the mirror. Light from A is reflected by the mirror and reaches B. Find the distance between the reflection point and the point on the mirror directly in front of A.',
    r'入射角 = 反射角，兩個直角三角形相似：$\dfrac{x}{0.5}=\dfrac{3.0-x}{1.5}$ (1M)\par $x=%s$ m (1A)' % sf(x6, 2),
    r'Since $i=r$, the two right-angled triangles are similar: $\dfrac{x}{0.5}=\dfrac{3.0-x}{1.5}$ (1M)\par $x=%s$ m (1A)' % sf(x6, 2)))
assert sf(x6, 2) == '0.75'

d7 = -64
m7 = d7 / 2
Q.append(s(2, 2, 4,
    r'陽光以與水平成 $64^\circ$ 的方向向下射到地上的一塊平面鏡。要使反射光沿水平方向繼續向前（離開太陽的方向）射出，求平面鏡與水平的夾角。',
    r'Sunlight travels downwards at $64^\circ$ to the horizontal and strikes a plane mirror on the ground. For the reflected light to travel horizontally forward (away from the Sun), find the angle between the mirror and the horizontal.',
    r'入射光線與反射光線（水平）都與鏡面成相同的角，鏡面平分兩者方向的夾角 $64^\circ$ (1M)\par 鏡與水平成 $\dfrac{64^\circ}{2}=32^\circ$ (1A)',
    r'The incident ray and the (horizontal) reflected ray make equal angles with the mirror, so the mirror bisects the $64^\circ$ between their directions (1M)\par The mirror is at $\dfrac{64^\circ}{2}=32^\circ$ to the horizontal (1A)'))
assert abs(refl(m7, d7) - 0) < 1e-9

d8 = 20
m8 = (d8 - 90) / 2
Q.append(s(2, 3, 5,
    r'一條光線以與水平成 $20^\circ$ 的方向向上行進，射到一塊平面鏡上後豎直向下反射。求 (i) 入射角；(ii) 平面鏡與水平的夾角。',
    r'A ray of light travelling upwards at $20^\circ$ to the horizontal strikes a plane mirror and is reflected vertically downwards. Find (i) the angle of incidence; (ii) the angle between the mirror and the horizontal.',
    r'(i) 入射光線（反方向，向下 $20^\circ$）與反射光線（豎直向下）的夾角 $=90^\circ-20^\circ=70^\circ$ (1M)，$i=35^\circ$ (1A)\par (ii) 法線與豎直成 $35^\circ$，所以鏡與水平成 $35^\circ$ (1A)',
    r'(i) The incident ray reversed ($20^\circ$ below the horizontal) and the reflected ray (vertically down) are $90^\circ-20^\circ=70^\circ$ apart (1M), so $i=35^\circ$ (1A)\par (ii) The normal is at $35^\circ$ to the vertical, so the mirror is at $35^\circ$ to the horizontal (1A)'))
assert abs(refl(m8, d8) - 270) < 1e-9 and abs(inc_angle(m8, d8) - 35) < 1e-9

Q.append(s(2, 2, 3,
    r'一條光線以入射角 $25^\circ$ 射到一塊固定的平面鏡上。改變入射光線的方向，使入射角增大 $13^\circ$。求新的入射光線與反射光線的夾角。',
    r'A ray of light strikes a fixed plane mirror with an angle of incidence of $25^\circ$. The direction of the incident ray is changed so that the angle of incidence increases by $13^\circ$. Find the new angle between the incident ray and the reflected ray.',
    r'新入射角 $=25^\circ+13^\circ=38^\circ$ (1M)\par 夾角 $=2\times38^\circ=76^\circ$ (1A)',
    r'New angle of incidence $=25^\circ+13^\circ=38^\circ$ (1M)\par Angle between the rays $=2\times38^\circ=76^\circ$ (1A)'))

i10 = 90 / (1 + 2 / 3)
Q.append(s(2, 2, 3,
    r'一條光線被平面鏡反射。反射光線與鏡面的夾角是入射角的 $\dfrac{2}{3}$。求入射角。',
    r'A ray of light is reflected by a plane mirror. The angle between the reflected ray and the mirror is $\dfrac{2}{3}$ of the angle of incidence. Find the angle of incidence.',
    r'反射光線與鏡面的夾角 $=90^\circ-i$：$90^\circ-i=\dfrac{2}{3}i$ (1M)\par $i=%s^\circ$ (1A)' % ang(round(i10, 9)),
    r'The angle between the reflected ray and the mirror is $90^\circ-i$: $90^\circ-i=\dfrac{2}{3}i$ (1M)\par $i=%s^\circ$ (1A)' % ang(round(i10, 9))))
assert abs(i10 - 54) < 1e-9

d11, i11 = 5.0, 35
sp11 = 2 * d11 * math.tan(R(i11))
Q.append(s(3, 3, 5,
    r'兩塊平面鏡互相平行，鏡面相向，相距 5.0 cm。一條光線以入射角 $35^\circ$ 射到其中一塊鏡上，然後在兩鏡之間來回反射。求光線在同一塊鏡上相鄰兩個反射點之間的距離。',
    r'Two plane mirrors are parallel with their reflecting surfaces facing each other, 5.0 cm apart. A ray of light strikes one mirror with an angle of incidence of $35^\circ$ and is then reflected back and forth between the mirrors. Find the distance between two neighbouring reflection points on the same mirror.',
    r'兩鏡平行，每次反射的入射角都是 $35^\circ$ (1)\par 光線由一塊鏡到另一塊鏡，沿鏡面前進 $5.0\tan35^\circ=%s$ cm (1M)\par 同一塊鏡上相鄰反射點相距 $2\times5.0\tan35^\circ=%s$ cm (1A)' % (sf(sp11 / 2, 3), sf(sp11, 2)),
    r'The mirrors are parallel, so the angle of incidence is $35^\circ$ at every reflection (1)\par From one mirror to the other the ray advances $5.0\tan35^\circ=%s$ cm along the mirrors (1M)\par Neighbouring points on the same mirror are $2\times5.0\tan35^\circ=%s$ cm apart (1A)' % (sf(sp11 / 2, 3), sf(sp11, 2))))
assert sf(sp11, 2) == '7.0'

a12, b12, s12 = 1.2, 1.8, 4.0
x12 = s12 * a12 / (a12 + b12)
i12 = D(math.atan(x12 / a12))
Q.append(s(3, 3, 5,
    r'甲站在一塊豎直的大平面鏡前 1.2 m，乙站在同一塊鏡前 1.8 m，兩人沿鏡面方向相距 4.0 m。甲在鏡中看見乙的眼睛（兩人眼睛同高）。求由乙的眼睛射到甲的眼睛的光線的入射角。',
    r'Person P stands 1.2 m in front of a large vertical plane mirror and person Q stands 1.8 m in front of the same mirror. They are 4.0 m apart along the mirror. P sees Q’s eyes in the mirror (their eyes are at the same height). Find the angle of incidence of the ray that travels from Q’s eyes to P’s eyes.',
    r'設反射點離甲正前方 $x$：$\dfrac{x}{1.2}=\dfrac{4.0-x}{1.8}$ (1M)\par $x=%s$ m (1A)\par $\tan i=\dfrac{%s}{1.2}$，$i=%s^\circ$ (1A)' % (sf(x12, 2), sf(x12, 2), dp(i12)),
    r'Let the reflection point be $x$ from the point in front of P: $\dfrac{x}{1.2}=\dfrac{4.0-x}{1.8}$ (1M)\par $x=%s$ m (1A)\par $\tan i=\dfrac{%s}{1.2}$, $i=%s^\circ$ (1A)' % (sf(x12, 2), sf(x12, 2), dp(i12))))
assert sf(x12, 2) == '1.6' and dp(i12) == '53.1'

H13, X13 = 35.0, 35.0
el13 = D(math.atan(H13 / X13))
i13s = (90 - el13) / 2
Q.append(s(3, 3, 5,
    r'某地某日正午，陽光豎直向下照射。地上一塊平面鏡與一座塔的底部相距 35 m，要把陽光反射到塔上離地 35 m 的接收器（鏡的高度可略去不計）。求 (i) 入射角；(ii) 鏡面與水平的夾角。',
    r'At a certain place at noon on a certain day, sunlight travels vertically downwards. A plane mirror on the ground is 35 m from the foot of a tower and is to reflect sunlight onto a receiver on the tower 35 m above the ground (the height of the mirror can be neglected). Find (i) the angle of incidence; (ii) the angle between the mirror and the horizontal.',
    r'反射光線與水平成 $\theta$：$\tan\theta=\dfrac{35}{35}$，$\theta=%s^\circ$ (1M)\par (i) 入射光線（反方向，豎直向上）與反射光線的夾角 $=90^\circ-\theta$，$i=\dfrac{90^\circ-%s^\circ}{2}=%s^\circ$%s (1A)\par (ii) 法線與豎直成 $%s^\circ$，鏡與水平成 $%s^\circ$ (1A)' % (ang(round(el13, 9)), ang(round(el13, 9)), ang(i13s), '', ang(i13s), ang(i13s)),
    r'The reflected ray makes $\theta$ with the horizontal: $\tan\theta=\dfrac{35}{35}$, $\theta=%s^\circ$ (1M)\par (i) The incident ray reversed (vertically up) and the reflected ray are $90^\circ-\theta$ apart, so $i=\dfrac{90^\circ-%s^\circ}{2}=%s^\circ$%s (1A)\par (ii) The normal is at $%s^\circ$ to the vertical, so the mirror is at $%s^\circ$ to the horizontal (1A)' % (ang(round(el13, 9)), ang(round(el13, 9)), ang(i13s), '', ang(i13s), ang(i13s))))
assert abs(el13 - 45) < 1e-9 and abs(i13s - 22.5) < 1e-9


# =====================================================================
# 平面鏡成像特點 MC（17 題）
# =====================================================================
T = 'image'

Q.append(mc(1,
    r'一名學生站在一塊豎直平面鏡前 2.2 m。她的像在鏡後多遠？',
    r'A student stands 2.2 m in front of a vertical plane mirror. How far behind the mirror is her image?',
    '2.2 m', ['1.1 m', '4.4 m', '0 m'], 'A',
    r'平面鏡的像距等於物距，像在鏡後 2.2 m。C：4.4 m 是她與像之間的距離；D：像不在鏡面上；B：誤把像距當作物距的一半。',
    r'For a plane mirror the image distance equals the object distance, so the image is 2.2 m behind the mirror. C: 4.4 m is the distance between her and her image; D: the image is not on the mirror surface; B: the image distance wrongly taken as half the object distance.'))

Q.append(mc(1,
    r'下列哪一項正確描述一塊平面鏡所成的像？',
    r'Which of the following correctly describes the image formed by a plane mirror?',
    ('正立、與物體大小相同、虛像', 'upright, same size as the object, virtual'),
    [('倒立、與物體大小相同、實像', 'inverted, same size as the object, real'),
     ('正立、比物體小、實像', 'upright, smaller than the object, real'),
     ('正立、比物體小、虛像', 'upright, smaller than the object, virtual')], 'D',
    r'平面鏡的像是正立、與物體同樣大小（放大率為 1）的虛像，並且左右倒轉。像看起來較小只是因為它較遠，像的實際大小不變。',
    r'A plane mirror forms an upright virtual image of the same size as the object (magnification 1), which is laterally inverted. The image may look smaller when it is far away, but its actual size does not change.'))
# 次序：A 倒立實 B 正立小實 C 正立小虛 D 正確
Q[-1]['opts_zh'] = ['倒立、與物體大小相同、實像', '正立、比物體小、實像', '正立、比物體小、虛像', '正立、與物體大小相同、虛像']
Q[-1]['opts_en'] = ['inverted, same size as the object, real', 'upright, smaller than the object, real', 'upright, smaller than the object, virtual', 'upright, same size as the object, virtual']

Q.append(mc(1,
    r'把下列各字放在一塊豎直平面鏡前（字面向鏡）。哪一個字在鏡中的像看起來與原來的字完全相同？',
    r'Each of the following words is placed in front of a vertical plane mirror (facing the mirror). Which word looks exactly the same as the original in its image?',
    'MOM', ['BOB', 'NUN', 'DAD'], 'C',
    r'平面鏡的像左右倒轉：字母次序倒轉，每個字母亦左右倒轉。MOM 前後對稱，而 M 和 O 都是左右對稱的字母，所以像與原字相同。B、D、N 不是左右對稱的字母，倒轉後樣子不同。',
    r'The image in a plane mirror is laterally inverted: the order of the letters is reversed and each letter is flipped left to right. MOM reads the same backwards and M and O are symmetric about a vertical line, so its image looks the same. B, D and N are not symmetric left to right, so they look different when flipped.'))
# 選項：A BOB B NUN C MOM D DAD

Q.append(mc(2,
    r'一名學生慢慢由一塊豎直平面鏡前後退。以下哪些陳述是正確的？\\(1) 她的像的實際大小不變。\\(2) 她看見自己的像好像變小了。\\(3) 她的像移離鏡面。',
    r'A student slowly walks backwards away from a vertical plane mirror. Which of the following statements is/are correct?\\(1) The actual size of her image does not change.\\(2) Her image appears to her to become smaller.\\(3) Her image moves away from the mirror.',
    st('123'), [st('1'), st('13'), st('23')], 'D',
    r'(1) 正確：平面鏡的像永遠與物體大小相同。(2) 正確：像離眼睛愈遠，在眼睛所張的角愈小，看起來便愈小，但實際大小不變。(3) 正確：像距 = 物距，她後退時像亦後退。',
    r'(1) Correct: a plane-mirror image is always the same size as the object. (2) Correct: the farther the image is from the eye, the smaller the angle it subtends, so it looks smaller, though its actual size is unchanged. (3) Correct: image distance = object distance, so the image moves back as she does.'))

Q.append(mc(1,
    r'平面鏡所成的像是虛像。這是指',
    r'The image formed by a plane mirror is virtual. This means that',
    ('反射光線只是看起來由像的位置發出，光並沒有真正經過像的位置。', 'the reflected rays only appear to come from the position of the image; light does not actually pass through it.'),
    [('像是倒立的。', 'the image is inverted.'),
     ('像比物體小。', 'the image is smaller than the object.'),
     ('像可以投射在鏡後的屏幕上。', 'the image can be formed on a screen behind the mirror.')], 'B',
    r'虛像是反射光線反向延長後的交點，光沒有真正會聚在那裏，所以不能投射在屏幕上（D 錯）。平面鏡的像正立、與物體同樣大小。',
    r'A virtual image is where the reflected rays appear to meet when extended backwards; light does not actually converge there, so it cannot be formed on a screen (D is wrong). A plane-mirror image is upright and the same size as the object.'))
Q[-1]['opts_zh'] = ['像是倒立的。', '反射光線只是看起來由像的位置發出，光並沒有真正經過像的位置。', '像比物體小。', '像可以投射在鏡後的屏幕上。']
Q[-1]['opts_en'] = ['the image is inverted.', 'the reflected rays only appear to come from the position of the image; light does not actually pass through it.', 'the image is smaller than the object.', 'the image can be formed on a screen behind the mirror.']

Q.append(mc(1,
    r'一個點物體 O 放在一塊平面鏡前，I 是它的像。連接 O 和 I 的直線',
    r'A point object O is placed in front of a plane mirror and I is its image. The straight line joining O and I',
    ('垂直於鏡面，並被鏡面平分。', 'is perpendicular to the mirror and is bisected by the mirror.'),
    [('垂直於鏡面，但 I 離鏡面比 O 遠。', 'is perpendicular to the mirror, but I is farther from the mirror than O.'),
     ('與鏡面成 $45^\\circ$，並被鏡面平分。', 'makes $45^\\circ$ with the mirror and is bisected by the mirror.'),
     ('經過觀察者的眼睛。', 'passes through the observer’s eye.')], 'A',
    r'像在鏡後，與物體在同一條垂直於鏡面的直線上，而且像距等於物距，所以鏡面平分 OI。像的位置與觀察者在哪裏無關，所以 D 錯。',
    r'The image is behind the mirror on the same line perpendicular to the mirror as the object, and the image distance equals the object distance, so the mirror bisects OI. The image position does not depend on where the observer is, so D is wrong.'))

Q.append(mc(1,
    r'一個玩具放在一塊平面鏡前 40 cm。把玩具移近鏡面 15 cm 後，玩具與它的像相距多遠？',
    r'A toy is 40 cm in front of a plane mirror. After the toy is moved 15 cm closer to the mirror, how far is the toy from its image?',
    '50 cm', ['25 cm', '80 cm', '65 cm'], 'B',
    r'玩具離鏡 $40-15=25$ cm，像亦在鏡後 25 cm，兩者相距 $2\times25=50$ cm。A：只計物距；C：用了原來的 40 cm；D：$80-15$，漏了像亦移近鏡面。',
    r'The toy is $40-15=25$ cm from the mirror and the image is 25 cm behind it, so they are $2\times25=50$ cm apart. A: only the object distance; C: the original 40 cm used; D: $80-15$, forgetting that the image also moves closer.'))
Q[-1]['opts'] = ['25 cm', '50 cm', '80 cm', '65 cm']


# I-MC8 中：方格上斜鏡找像
def _fi8(L):
    u = 0.45
    b = PIC + grid(-3 * u, 0, 7 * u, 8 * u, u)
    b += mirror(0, 0, 6.5 * u, 6.5 * u, back=135, hl=0.11)
    b += r'\fill (%.3f,%.3f) circle (1.9pt);' % (4 * u, 1 * u) + nlab(4 * u, 1 * u, 'O', 'right')
    for (x, y), lab in (((-2, 1), 'A'), ((2, 3), 'B'), ((1, 4), 'C'), ((4, 7), 'D')):
        b += r'\draw[thick] (%.3f,%.3f) -- ++(0.1,0.1) (%.3f,%.3f) -- ++(-0.1,0.1) (%.3f,%.3f) -- ++(0.1,-0.1) (%.3f,%.3f) -- ++(-0.1,-0.1);' % ((x * u, y * u) * 4)
        b += nlab(x * u, y * u, lab, 'above left' if lab != 'B' else 'left')
    b += nlab(6.5 * u, 6.5 * u, 'M', 'right')
    return b + END


Q.append(mc(2,
    r'下圖繪於方格上。平面鏡 M 沿方格的對角線放置，O 為鏡前的一個點物體。A、B、C、D 中哪一點是 O 的像的位置？',
    r'The figure is drawn on a grid. A plane mirror M lies along a diagonal of the grid, and O is a point object in front of it. Which of the points A, B, C and D is the position of the image of O?',
    'C', ['A', 'B', 'D'], 'C',
    r'像在經 O 垂直於鏡面的直線上（另一條對角線方向），而且像距等於物距。O 沿這直線離鏡 $1.5$ 條對角線，像在鏡的另一邊同樣距離，即 C。A 和 D 是錯誤地沿水平或豎直方向找像；B 雖然在該垂直線上，但離鏡太近，像距不等於物距。',
    r'The image lies on the line through O perpendicular to the mirror (along the other diagonal direction), and the image distance equals the object distance. O is 1.5 diagonals from the mirror along this line, so the image is the same distance on the other side: C. A and D come from wrongly going horizontally or vertically; B is on the perpendicular line but too close to the mirror, so the image distance would not equal the object distance.',
    fig=_fi8('zh')))

Q.append(mc(2,
    r'一個物體固定不動。它前面的平面鏡以 $0.25\ \mathrm{m\,s^{-1}}$ 的速率沿垂直於鏡面的方向移離物體，鏡面保持與原來平行。6.0 s 內像移動了多遠？',
    r'An object is fixed. The plane mirror in front of it moves away from the object at $0.25\ \mathrm{m\,s^{-1}}$ along the direction perpendicular to the mirror, staying parallel to its original position. How far does the image move in 6.0 s?',
    '3.0 m', ['1.5 m', '0.75 m', '6.0 m'], 'D',
    r'鏡移動 $0.25\times6.0=1.5$ m，物距增加 1.5 m，像距亦增加 1.5 m，所以像相對地面移動 $2\times1.5=3.0$ m。A：只計鏡的移動；B：誤把 1.5 m 除以 2；C：再多乘一次 2。',
    r'The mirror moves $0.25\times6.0=1.5$ m, so the object distance increases by 1.5 m and so does the image distance; the image moves $2\times1.5=3.0$ m relative to the ground. A: only the mirror’s movement; B: 1.5 m wrongly halved; C: doubled once too often.'))
Q[-1]['opts'] = ['1.5 m', '0.75 m', '6.0 m', '3.0 m']

Q.append(mc(3,
    r'一名學生以 $0.8\ \mathrm{m\,s^{-1}}$ 的速率走向一塊放在小車上的豎直平面鏡，同時小車以 $0.3\ \mathrm{m\,s^{-1}}$ 的速率駛向該學生（鏡面保持垂直於她的行進方向）。她與她的像之間的距離以甚麼速率減小？',
    r'A student walks at $0.8\ \mathrm{m\,s^{-1}}$ towards a vertical plane mirror mounted on a trolley, while the trolley moves towards her at $0.3\ \mathrm{m\,s^{-1}}$ (the mirror stays perpendicular to her direction of motion). At what rate does the distance between her and her image decrease?',
    r'$2.2\ \mathrm{m\,s^{-1}}$', [r'$1.1\ \mathrm{m\,s^{-1}}$', r'$1.6\ \mathrm{m\,s^{-1}}$', r'$1.9\ \mathrm{m\,s^{-1}}$'], 'D',
    r'她與鏡的距離以 $0.8+0.3=1.1\ \mathrm{m\,s^{-1}}$ 減小。她與像的距離是她與鏡距離的 2 倍，所以以 $2\times1.1=2.2\ \mathrm{m\,s^{-1}}$ 減小。A：沒有乘 2；B：漏了小車的速率；C：$2\times0.8+0.3$，只把她的速率加倍。',
    r'The distance between her and the mirror decreases at $0.8+0.3=1.1\ \mathrm{m\,s^{-1}}$. The distance between her and her image is twice that, so it decreases at $2\times1.1=2.2\ \mathrm{m\,s^{-1}}$. A: not doubled; B: the trolley’s speed ignored; C: $2\times0.8+0.3$, only her speed doubled.'))

Q.append(mc(2,
    r'一名學生站在一塊豎直平面鏡前 1.4 m，背向一個掛在牆上的時鐘，時鐘在他後面 0.9 m。他從鏡中看見時鐘的像。他與時鐘的像相距多遠？',
    r'A student stands 1.4 m in front of a vertical plane mirror with his back to a clock on the wall, which is 0.9 m behind him. He sees the image of the clock in the mirror. How far is he from the image of the clock?',
    '3.7 m', ['2.3 m', '4.6 m', '2.8 m'], 'A',
    r'時鐘離鏡 $1.4+0.9=2.3$ m，像在鏡後 2.3 m；學生與像相距 $1.4+2.3=3.7$ m。B：只計時鐘的像距；C：$2\times2.3$，是時鐘與它的像的距離；D：$2\times1.4$，是學生與自己的像的距離。',
    r'The clock is $1.4+0.9=2.3$ m from the mirror, so its image is 2.3 m behind the mirror; the student is $1.4+2.3=3.7$ m from it. B: only the image distance of the clock; C: $2\times2.3$, the distance between the clock and its image; D: $2\times1.4$, the distance between the student and his own image.'))

Q.append(mc(2,
    r'把下列大楷英文字母逐一放在一塊豎直平面鏡前。哪些字母的像看起來與原來的字母相同？\\(1) H\\(2) N\\(3) W',
    r'Each of the following capital letters is placed in front of a vertical plane mirror. Which letter(s) look(s) the same as the original in the image?\\(1) H\\(2) N\\(3) W',
    st('13'), [st('1'), st('2'), st('23')], 'B',
    r'平面鏡的像左右倒轉。H 和 W 都對一條豎直線對稱，倒轉後樣子不變；N 左右倒轉後變成「И」，與原來不同。',
    r'The image is laterally inverted. H and W are symmetric about a vertical line, so they look unchanged; N becomes a reversed N, which is different.'))
Q[-1]['opts_zh'] = [st('1')[0], st('13')[0], st('2')[0], st('23')[0]]
Q[-1]['opts_en'] = [st('1')[1], st('13')[1], st('2')[1], st('23')[1]]

Q.append(mc(2,
    r'一個物體在一塊平面鏡前以 $0.5\ \mathrm{m\,s^{-1}}$ 的速率沿與鏡面平行的方向向右移動。從物體的一方看，它的像怎樣移動？',
    r'An object in front of a plane mirror moves to the right at $0.5\ \mathrm{m\,s^{-1}}$ in a direction parallel to the mirror. Viewed from the object’s side, how does its image move?',
    (r'向右，速率 $0.5\ \mathrm{m\,s^{-1}}$', r'to the right at $0.5\ \mathrm{m\,s^{-1}}$'),
    [(r'向左，速率 $0.5\ \mathrm{m\,s^{-1}}$', r'to the left at $0.5\ \mathrm{m\,s^{-1}}$'),
     (r'向右，速率 $1.0\ \mathrm{m\,s^{-1}}$', r'to the right at $1.0\ \mathrm{m\,s^{-1}}$'),
     (r'向左，速率 $1.0\ \mathrm{m\,s^{-1}}$', r'to the left at $1.0\ \mathrm{m\,s^{-1}}$')], 'C',
    r'像永遠在物體正對鏡面的位置後方（像與物的連線垂直於鏡面）。物體沿鏡面方向移動多少，像便沿同一方向移動多少，所以像亦以 $0.5\ \mathrm{m\,s^{-1}}$ 向右移動，物與像的距離不變。「左右倒轉」是指像的形狀，不是指像移動的方向。',
    r'The image is always directly behind the object (the line joining them is perpendicular to the mirror). Whatever the object moves parallel to the mirror, the image moves the same way, so the image moves to the right at $0.5\ \mathrm{m\,s^{-1}}$ and the object–image distance is unchanged. "Lateral inversion" refers to the shape of the image, not the direction it moves.'))
Q[-1]['opts_zh'] = [r'向左，速率 $0.5\ \mathrm{m\,s^{-1}}$', r'向右，速率 $1.0\ \mathrm{m\,s^{-1}}$', r'向右，速率 $0.5\ \mathrm{m\,s^{-1}}$', r'向左，速率 $1.0\ \mathrm{m\,s^{-1}}$']
Q[-1]['opts_en'] = [r'to the left at $0.5\ \mathrm{m\,s^{-1}}$', r'to the right at $1.0\ \mathrm{m\,s^{-1}}$', r'to the right at $0.5\ \mathrm{m\,s^{-1}}$', r'to the left at $1.0\ \mathrm{m\,s^{-1}}$']

Q.append(mc(2,
    r'甲站在一塊豎直平面鏡前 1.0 m。乙站在甲的正後方，離甲 2.5 m。乙與甲的像相距多遠？',
    r'Person P stands 1.0 m in front of a vertical plane mirror. Person Q stands directly behind P, 2.5 m from P. How far is Q from the image of P?',
    '4.5 m', ['2.5 m', '3.5 m', '7.0 m'], 'B',
    r'甲的像在鏡後 1.0 m；乙離鏡 $1.0+2.5=3.5$ m，所以乙與甲的像相距 $3.5+1.0=4.5$ m。A：乙與甲本人的距離；C：乙與鏡的距離；D：乙與自己的像的距離。',
    r'P’s image is 1.0 m behind the mirror; Q is $1.0+2.5=3.5$ m from the mirror, so Q is $3.5+1.0=4.5$ m from P’s image. A: the distance between Q and P; C: the distance from Q to the mirror; D: the distance between Q and Q’s own image.'))
Q[-1]['opts'] = ['2.5 m', '4.5 m', '3.5 m', '7.0 m']

Q.append(mc(2,
    r'一枝箭咀形的物體平放在桌上，箭咀垂直指向前面的一塊豎直平面鏡。它的像的箭咀指向哪個方向？',
    r'An arrow-shaped object lies on a table, pointing perpendicularly towards a vertical plane mirror in front of it. In which direction does the arrowhead of its image point?',
    ('指向鏡面（與物體的箭咀相對）', 'towards the mirror (facing the object’s arrowhead)'),
    [('指離鏡面（與物體的箭咀同一方向）', 'away from the mirror (the same direction as the object’s arrowhead)'),
     ('與鏡面平行，向左', 'parallel to the mirror, to the left'),
     ('與鏡面平行，向右', 'parallel to the mirror, to the right')], 'A',
    r'箭咀尖端離鏡較近，所以尖端的像亦離鏡較近；箭尾離鏡較遠，箭尾的像亦離鏡較遠。像的箭咀因此指向鏡面，與物體的箭咀面對面。像點都在對應物點正後方，所以像不會轉向與鏡面平行。',
    r'The tip is closer to the mirror, so the image of the tip is also closer to the mirror; the tail is farther, so its image is farther. The image arrow therefore points towards the mirror, facing the object arrow. Each image point is directly behind its object point, so the image does not turn parallel to the mirror.'))

Q.append(mc(3,
    r'一個物體起初在一塊平面鏡前 1.0 m。先把平面鏡沿垂直於鏡面的方向移近物體 0.2 m，然後把物體沿同一直線移離鏡面 0.3 m。與最初相比，物體的像移動了多少？向哪個方向？',
    r'An object is initially 1.0 m in front of a plane mirror. The mirror is first moved 0.2 m towards the object along the direction perpendicular to the mirror, and then the object is moved 0.3 m away from the mirror along the same line. Compared with the start, how far has the image of the object moved, and in which direction?',
    ('0.1 m，移向物體的一方', '0.1 m, towards the object’s side'),
    [('0.1 m，移離物體的一方', '0.1 m, away from the object’s side'),
     ('0.5 m，移向物體的一方', '0.5 m, towards the object’s side'),
     ('0.2 m，移離物體的一方', '0.2 m, away from the object’s side')], 'C',
    r'以鏡的原來位置為原點，物體一方為正。最後鏡在 $+0.2$ m，物體在 $1.0+0.3=1.3$ m，物距 $=1.1$ m，像在 $0.2-1.1=-0.9$ m。最初像在 $-1.0$ m，所以像向物體的一方移動了 0.1 m。A：方向錯誤；B：$0.2+0.3$；D：把鏡的移動誤當作像的移動，方向亦錯。',
    r'Take the original mirror position as the origin, positive towards the object. Finally the mirror is at $+0.2$ m and the object at $1.0+0.3=1.3$ m, so the object distance is 1.1 m and the image is at $0.2-1.1=-0.9$ m. Initially the image was at $-1.0$ m, so the image has moved 0.1 m towards the object’s side. A: wrong direction; B: $0.2+0.3$; D: the mirror’s movement wrongly taken as the image’s, in the wrong direction too.'))
Q[-1]['opts_zh'] = ['0.1 m，移離物體的一方', '0.5 m，移向物體的一方', '0.1 m，移向物體的一方', '0.2 m，移離物體的一方']
Q[-1]['opts_en'] = ['0.1 m, away from the object’s side', '0.5 m, towards the object’s side', '0.1 m, towards the object’s side', '0.2 m, away from the object’s side']
_img16 = (0.2 - (1.0 + 0.3 - 0.2)) - (-1.0)
assert abs(_img16 - 0.1) < 1e-9

Q.append(mc(3,
    r'一個點物體 O 放在一塊細小平面鏡前，但 O 不在鏡的正前方（從 O 作垂直於鏡面所在平面的直線，不會碰到鏡）。以下哪些陳述是正確的？\\(1) 鏡仍然形成 O 的像，像在鏡面所在平面的延長部分之後，與 O 的距離被該平面平分。\\(2) 在適當位置的觀察者可以在鏡中看見這個像。\\(3) 鏡愈小，像便愈小。',
    r'A point object O is placed in front of a small plane mirror, but not directly in front of it (the line from O perpendicular to the plane of the mirror does not meet the mirror). Which of the following statements is/are correct?\\(1) The mirror still forms an image of O, behind the extended plane of the mirror, and that plane bisects the line joining O and its image.\\(2) An observer at a suitable position can see this image in the mirror.\\(3) The smaller the mirror, the smaller the image.',
    st('12'), [st('1'), st('2'), st('123')], 'A',
    r'(1) 正確：像的位置只由鏡面所在的平面決定。(2) 正確：O 發出的光仍可射到鏡上並反射，反射光線看來由像發出，眼睛在這些反射光線的路徑上便看見像。(3) 錯誤：像的大小等於物體的大小，與鏡的大小無關；鏡的大小只影響可以看見像的範圍。',
    r'(1) Correct: the image position depends only on the plane of the mirror. (2) Correct: light from O can still strike the mirror and be reflected; the reflected rays appear to come from the image, so an eye in their path sees it. (3) Wrong: the image is the same size as the object, regardless of the mirror’s size; the mirror’s size only limits where the image can be seen from.'))
Q[-1]['opts_zh'] = [st('12')[0], st('1')[0], st('2')[0], st('123')[0]]
Q[-1]['opts_en'] = [st('12')[1], st('1')[1], st('2')[1], st('123')[1]]


# =====================================================================
# 平面鏡成像特點 SQ（10 題）
# =====================================================================
def _fisq1(L):
    u = 0.45
    b = PIC + grid(-7 * u, 0, 7 * u, 6 * u, u)
    b += mirror(0, 0, 0, 6 * u, back=180)
    pts = {'P': (2, 1), 'Q': (5, 1), 'R': (2, 4)}
    b += r'\draw[thick] (%.3f,%.3f) -- (%.3f,%.3f) -- (%.3f,%.3f) -- cycle;' % (2 * u, u, 5 * u, u, 2 * u, 4 * u)
    for k, (x, y) in pts.items():
        b += nlab(x * u, y * u, k, {'P': 'below left', 'Q': 'below right', 'R': 'above right'}[k])
    b += nlab(0, 6 * u, 'M', 'above')
    return b + END


Q.append(sq(1,
    r'圖中，三角形 PQR 放在平面鏡 M 前，圖繪於方格上，每格代表 1 cm。',
    r'In the figure, a triangle PQR is placed in front of a plane mirror M. The figure is drawn on a grid in which each square represents 1 cm.',
    [P(2, 0, r'在圖上畫出三角形 PQR 的像，並標示 P$^\prime$、Q$^\prime$ 和 R$^\prime$。', r'On the figure, draw the image of triangle PQR and label P$^\prime$, Q$^\prime$ and R$^\prime$.',
       r'P$^\prime$、R$^\prime$ 在鏡左 2 格，Q$^\prime$ 在鏡左 5 格，各與對應的點同高 (1)；以虛線連成三角形 (1)',
       r'P$^\prime$ and R$^\prime$ are 2 squares to the left of the mirror and Q$^\prime$ 5 squares to the left, each at the same height as its object point (1); joined with dashed lines (1)', '1+1'),
     P(2, 2, r'寫出這個像的兩項特點（像距等於物距除外）。', r'State two characteristics of this image (other than image distance = object distance).',
       r'任何兩項：正立／與物體大小相同／虛像／左右倒轉 (1+1)', r'Any two: upright / same size as the object / virtual / laterally inverted (1+1)', '1+1'),
     P(1, 1, r'Q 與 Q$^\prime$ 相距多遠？', r'How far apart are Q and Q$^\prime$?', r'$2\times5=10$ cm', r'$2\times5=10$ cm', '1A')],
    fig=_fisq1('zh')))

Q.append(sq(1,
    r'一名高 1.62 m 的學生站在一塊豎直的大平面鏡前 1.8 m。',
    r'A student 1.62 m tall stands 1.8 m in front of a large vertical plane mirror.',
    [P(1, 1, r'她的像在鏡後多遠？', r'How far behind the mirror is her image?', r'1.8 m', r'1.8 m', '1A'),
     P(1, 1, r'她的像有多高？', r'How tall is her image?', r'1.62 m（與她同高）', r'1.62 m (the same as her height)', '1A'),
     P(2, 2, r'她向鏡走近 0.6 m。求她與她的像之間的新距離。', r'She walks 0.6 m towards the mirror. Find the new distance between her and her image.',
       r'物距 $=1.8-0.6=1.2$ m (1M)；距離 $=2\times1.2=2.4$ m (1A)', r'Object distance $=1.8-0.6=1.2$ m (1M); distance $=2\times1.2=2.4$ m (1A)', '1M+1A')]))


def _fisq3(L):
    b = PIC + mirror(0, -1.7, 0, 1.7, back=0)
    ox = -1.8
    b += r'\fill (%.3f,0) circle (1.8pt);' % ox + nlab(ox, 0, 'O', 'left')
    for yb in (0.75, -0.55):
        b += ray(ox, 0, 0, yb)
        dx, dy = -(0 - ox), yb  # 反射後方向（x 反向）
        k = 1.5 / math.hypot(dx, dy)
        b += ray(0, yb, dx * k, yb + dy * k)
    return b + END


Q.append(sq(1,
    r'圖中，O 是一塊平面鏡前的一個點物體，圖中畫出了由 O 發出的兩條光線及其反射光線。',
    r'In the figure, O is a point object in front of a plane mirror. Two rays from O and their reflected rays are shown.',
    [P(1, 0, r'在圖上找出 O 的像，標為 I。', r'On the figure, locate the image of O and label it I.',
       r'把兩條反射光線向鏡後反向延長（虛線），交點為 I，在鏡後與 O 對稱的位置 (1)', r'Extend the two reflected rays backwards behind the mirror (dashed lines); they meet at I, the point symmetric to O behind the mirror (1)', '1'),
     P(1, 1, r'若 O 離鏡 3.0 cm，O 與 I 相距多遠？', r'If O is 3.0 cm from the mirror, how far apart are O and I?', r'6.0 cm', r'6.0 cm', '1A'),
     P(1, 2, r'為何 I 是虛像？', r'Why is I a virtual image?',
       r'反射光線沒有真正經過 I，只是反向延長後看起來由 I 發出 (1)', r'The reflected rays do not actually pass through I; they only appear to come from I when extended backwards (1)', '1'),
     P(1, 2, r'若在鏡後 I 的位置放一塊屏幕，屏幕上會看見像嗎？解釋你的答案。', r'If a screen is placed behind the mirror at the position of I, will the image be seen on the screen? Explain your answer.',
       r'不會；光不能穿過鏡到達鏡後，沒有光會聚在屏幕上 (1)', r'No; no light passes through the mirror to the back, so no light converges on the screen (1)', '1')],
    fig=_fisq3('zh')))

u4 = [5.0, 8.0, 11.0, 14.0]
v4 = [5.1, 7.9, 11.0, 15.6]
Q.append(sq(2,
    r'一名學生用一塊豎直的薄玻璃片代替平面鏡，在玻璃片前放一枝大頭針 A（物體），在玻璃片後移動另一枝大頭針 B，直至 B 與 A 的像重合，然後量度 A 和 B 與玻璃片的距離 $u$ 和 $v$，結果如下：\\' +
    tab([[r'$u$ / cm'] + [sf(x, 3) if x >= 10 else sf(x, 2) for x in u4], [r'$v$ / cm'] + [sf(x, 3) if x >= 10 else sf(x, 2) for x in v4]]),
    r'A student uses a thin vertical glass plate in place of a plane mirror. She places a pin A (the object) in front of the plate and moves another pin B behind the plate until B coincides with the image of A. She then measures the distances $u$ and $v$ of A and B from the plate. The results are as follows:\\' +
    tab([[r'$u$ / cm'] + [sf(x, 3) if x >= 10 else sf(x, 2) for x in u4], [r'$v$ / cm'] + [sf(x, 3) if x >= 10 else sf(x, 2) for x in v4]]),
    [P(2, 3, r'她怎樣判斷 B 與 A 的像已經重合？', r'How does she decide that B coincides with the image of A?',
       r'由玻璃片前望去，左右移動頭部 (1)；B（在玻璃片後直接看見）與 A 的像沒有相對移動（沒有視差），便是重合 (1)',
       r'Looking from the front of the plate, she moves her head from side to side (1); when B (seen directly through the plate) and the image of A show no relative movement (no parallax), they coincide (1)', '1+1'),
     P(1, 2, r'由這些結果可得出甚麼結論？', r'What conclusion can be drawn from these results?',
       r'像距等於物距（$v=u$）', r'The image distance equals the object distance ($v=u$)', '1'),
     P(1, 2, r'指出哪一組數據可能有錯。', r'Identify the set of data that is probably wrong.',
       r'$u=14$ cm，$v=15.6$ cm 的一組（與 $v=u$ 相差太大）', r'The set $u=14$ cm, $v=15.6$ cm (too far from $v=u$)', '1')]))
Q[-1]['parts'][2]['ms_zh'] = r'$u=14.0$ cm，$v=15.6$ cm 的一組（與 $v=u$ 相差太大）'
Q[-1]['parts'][2]['ms_en'] = r'The set $u=14.0$ cm, $v=15.6$ cm (too far from $v=u$)'

ts5 = [0, 1, 2, 3]
ds5 = [3.0, 2.5, 2.0, 1.5]
Q.append(sq(2,
    r'一名學生沿垂直於一塊豎直平面鏡的方向走向該鏡。下表記錄她在不同時間與鏡的距離：\\' +
    tab([[r'時間 / s'] + ['%d' % x for x in ts5], [r'與鏡的距離 / m'] + [sf(x, 2) for x in ds5]]),
    r'A student walks towards a vertical plane mirror along a direction perpendicular to it. The table shows her distance from the mirror at different times:\\' +
    tab([[r'time / s'] + ['%d' % x for x in ts5], [r'distance from mirror / m'] + [sf(x, 2) for x in ds5]]),
    [P(1, 1, r'在 2 s 時，她與她的像相距多遠？', r'At 2 s, how far is she from her image?', r'$2\times2.0=4.0$ m', r'$2\times2.0=4.0$ m', '1A'),
     P(1, 2, r'她的像相對於鏡的速率是多少？', r'What is the speed of her image relative to the mirror?',
       r'$0.5\ \mathrm{m\,s^{-1}}$（與她相對於鏡的速率相同）', r'$0.5\ \mathrm{m\,s^{-1}}$ (the same as her speed relative to the mirror)', '1A'),
     P(2, 3, r'她與她的像之間的距離以甚麼速率減小？', r'At what rate does the distance between her and her image decrease?',
       r'距離由 6.0 m 每秒減少 1.0 m (1M)，速率 $=1.0\ \mathrm{m\,s^{-1}}$ (1A)', r'The distance falls from 6.0 m by 1.0 m every second (1M), so the rate is $1.0\ \mathrm{m\,s^{-1}}$ (1A)', '1M+1A'),
     P(1, 2, r'在這段時間內，她的像的大小有沒有改變？', r'Does the size of her image change during this time?',
       r'沒有，像永遠與她同樣大小', r'No, the image is always the same size as she is', '1')]))

u6, m6s, v6t = 0.80, 0.30, 0.15
Q.append(sq(2,
    r'一枝蠟燭固定在實驗桌上，放在一塊豎直平面鏡前 0.80 m。平面鏡裝在一輛小車上，小車可沿垂直於鏡面的方向移動。',
    r'A candle is fixed on a bench 0.80 m in front of a vertical plane mirror. The mirror is mounted on a trolley that can move along the direction perpendicular to the mirror.',
    [P(2, 2, r'把小車移離蠟燭 0.30 m。求蠟燭與它的像之間的新距離。', r'The trolley is moved 0.30 m away from the candle. Find the new distance between the candle and its image.',
       r'物距 $=0.80+0.30=1.10$ m (1M)；距離 $=2\times1.10=2.20$ m (1A)', r'Object distance $=0.80+0.30=1.10$ m (1M); distance $=2\times1.10=2.20$ m (1A)', '1M+1A'),
     P(1, 1, r'在這過程中，像移動了多遠？', r'How far does the image move in the process?', r'$2\times0.30=0.60$ m（移離蠟燭）', r'$2\times0.30=0.60$ m (away from the candle)', '1A'),
     P(1, 2, r'若小車以 $0.15\ \mathrm{m\,s^{-1}}$ 移離蠟燭，像相對於實驗桌的速率是多少？', r'If the trolley moves away from the candle at $0.15\ \mathrm{m\,s^{-1}}$, what is the speed of the image relative to the bench?',
       r'$2\times0.15=0.30\ \mathrm{m\,s^{-1}}$', r'$2\times0.15=0.30\ \mathrm{m\,s^{-1}}$', '1A')]))

Q.append(sq(2,
    r'一間髮型屋的顧客坐在一塊豎直的大平面鏡前，面向鏡子。店主想在顧客身後的牆上掛一個「OPEN」字牌，使顧客在鏡中看見正常的「OPEN」字樣。',
    r'In a hair salon, customers sit facing a large vertical plane mirror. The owner wants to hang an "OPEN" sign on the wall behind the customers so that they see the normal word "OPEN" in the mirror.',
    [P(1, 2, r'平面鏡的像「左右倒轉」是甚麼意思？', r'What is meant by the image in a plane mirror being "laterally inverted"?',
       r'像的左右兩邊與物體相反（物體的左邊在像中變成右邊）', r'The left and right sides of the image are reversed compared with the object (the left of the object becomes the right of the image)', '1'),
     P(1, 2, r'字母 O、P、E、N 之中，哪些在鏡中的像看起來與原來的字母相同？', r'Of the letters O, P, E and N, which one(s) look the same as the original in the mirror?',
       r'只有 O（只有 O 對一條豎直線對稱）', r'O only (only O is symmetric about a vertical line)', '1'),
     P(2, 3, r'描述字牌上的字應怎樣寫。', r'Describe how the word should be written on the sign.',
       r'字母的次序倒轉，由左至右寫成 N、E、P、O (1)；每個字母本身亦要左右倒轉（例如 P 的半圓在左邊）(1)',
       r'The order of the letters is reversed, written N, E, P, O from left to right (1); each letter is itself flipped left to right (e.g. the loop of P on the left) (1)', '1+1')]))

Q.append(sq(2,
    r'晚上，一間已關燈的店舖的豎直玻璃窗可視為一塊平面鏡。一名途人站在窗前 1.2 m，他身後 2.0 m 有一盞路燈，路燈與途人在同一條垂直於窗的直線上。途人在窗中看見路燈的像。',
    r'At night, the vertical glass window of a shop with its lights off acts as a plane mirror. A passer-by stands 1.2 m in front of the window, and a street lamp is 2.0 m behind him, on the same line perpendicular to the window. He sees the image of the street lamp in the window.',
    [P(1, 1, r'路燈的像在窗後多遠？', r'How far behind the window is the image of the lamp?', r'$1.2+2.0=3.2$ m', r'$1.2+2.0=3.2$ m', '1A'),
     P(1, 1, r'途人與路燈的像相距多遠？', r'How far is the passer-by from the image of the lamp?', r'$1.2+3.2=4.4$ m', r'$1.2+3.2=4.4$ m', '1A'),
     P(1, 2, r'為何窗中的像比在平面鏡中暗？', r'Why is the image in the window dimmer than in a plane mirror?',
       r'玻璃只把小部分的光反射，大部分的光穿過玻璃', r'Glass reflects only a small fraction of the light; most of the light passes through', '1'),
     P(1, 2, r'若店內亮着燈，途人便較難看見這個像。解釋原因。', r'If the lights in the shop are on, the passer-by finds the image harder to see. Explain why.',
       r'店內的光穿過玻璃射到途人眼中，比微弱的反射光強得多，掩蓋了像', r'Light from inside the shop passes through the glass to his eyes and is much brighter than the weak reflected light, so the image is masked', '1')]))


def _fisq9(L):
    b = PIC + mirror(-2.6, 0, 2.6, 0, back=90)
    cx, cy = -1.4, -2.2
    b += r'\fill (%.3f,%.3f) circle (2pt);' % (cx, cy) + nlab(cx, cy, 'C', 'below left')
    ex, ey = cx + 1.8 * cs(30), cy + 1.8 * sn(30)
    b += r'\draw[very thick,-{Stealth[length=2.8mm]}] (%.3f,%.3f) -- (%.3f,%.3f);' % (cx, cy, ex, ey)
    b += nlab(ex, ey, r'$1.2\ \mathrm{m\,s^{-1}}$', 'right')
    b += r'\draw[densely dotted] (%.3f,%.3f) -- (%.3f,%.3f);' % (cx, cy, cx + 2.3, cy)
    b += arc(cx, cy, 0, 30, 0.9, dg(30), 1.25)
    return b + END


v9, a9 = 1.2, 30
vp9, vq9 = v9 * sn(a9), v9 * cs(a9)
Q.append(sq(3,
    r'圖為俯視圖。一名小孩 C 以 $1.2\ \mathrm{m\,s^{-1}}$ 的速率走向一面裝在牆上的大平面鏡，行進方向與鏡面成 $30^\circ$。',
    r'The figure is a top view. A child C walks at $1.2\ \mathrm{m\,s^{-1}}$ towards a large plane mirror on a wall, in a direction at $30^\circ$ to the mirror.',
    [P(2, 3, r'求小孩的速度垂直於鏡面及平行於鏡面的分量。', r'Find the components of the child’s velocity perpendicular and parallel to the mirror.',
       r'垂直：$1.2\sin30^\circ=%s\ \mathrm{m\,s^{-1}}$ (1A)；平行：$1.2\cos30^\circ=%s\ \mathrm{m\,s^{-1}}$ (1A)' % (sf(vp9, 2), sf(vq9, 3)),
       r'Perpendicular: $1.2\sin30^\circ=%s\ \mathrm{m\,s^{-1}}$ (1A); parallel: $1.2\cos30^\circ=%s\ \mathrm{m\,s^{-1}}$ (1A)' % (sf(vp9, 2), sf(vq9, 3)), '1A+1A'),
     P(2, 3, r'描述小孩的像的速度的兩個分量。', r'Describe the two components of the velocity of the child’s image.',
       r'垂直分量 $%s\ \mathrm{m\,s^{-1}}$，由鏡後走向鏡面 (1)；平行分量 $%s\ \mathrm{m\,s^{-1}}$，與小孩的方向相同 (1)' % (sf(vp9, 2), sf(vq9, 3)),
       r'Perpendicular component $%s\ \mathrm{m\,s^{-1}}$, towards the mirror from behind it (1); parallel component $%s\ \mathrm{m\,s^{-1}}$, in the same direction as the child (1)' % (sf(vp9, 2), sf(vq9, 3)), '1+1'),
     P(1, 2, r'小孩與他的像之間的距離以甚麼速率減小？', r'At what rate does the distance between the child and his image decrease?',
       r'只有垂直分量改變距離：$2\times%s=%s\ \mathrm{m\,s^{-1}}$' % (sf(vp9, 2), sf(2 * vp9, 2)), r'Only the perpendicular components change the distance: $2\times%s=%s\ \mathrm{m\,s^{-1}}$' % (sf(vp9, 2), sf(2 * vp9, 2)), '1A')],
    fig=_fisq9('zh')))
assert sf(vp9, 2) == '0.60' and sf(vq9, 3) == '1.04' and sf(2 * vp9, 2) == '1.2'


def _fisq10(L):
    b = PIC + mirror(0, -1.2, 0, 2.2, back=0)
    ox, by = -2.2, 1.3
    b += r'\fill (%.3f,0) circle (1.8pt);' % ox + nlab(ox, 0, 'O', 'left')
    b += r'\draw[densely dashed] (0,0) -- (%.3f,0);' % (-ox)
    b += r'\fill (%.3f,0) circle (1.8pt);' % (-ox) + nlab(-ox, 0, 'I', 'right')
    b += ray(ox, 0, 0, 0)
    b += ray(ox, 0, 0, by)
    dx, dy = -(0 - ox), by
    k = 1.6 / math.hypot(dx, dy)
    b += ray(0, by, dx * k, by + dy * k)
    b += r'\draw[densely dashed] (0,%.3f) -- (%.3f,0);' % (by, -ox)
    b += r'\draw[dotted] (%.3f,%.3f) -- (0.9,%.3f);' % (-1.2, by, by)
    b += nlab(0, 0, 'M', 'below right', 'yshift=-2pt') + nlab(0, by, 'B', 'above right')
    b += r'\draw (0,0.18) -- (0.18,0.18) -- (0.18,0);'
    return b + END


Q.append(sq(3,
    r'圖中，O 是一塊平面鏡前的一個點物體。由 O 發出的光線 OM 沿法線射到鏡上的 M 點；另一條光線 OB 射到鏡上的 B 點，反射光線反向延長（虛線）後與 OM 的延長線相交於 I。點線是在 B 點的法線。',
    r'In the figure, O is a point object in front of a plane mirror. A ray OM from O travels along the normal to point M on the mirror; another ray OB strikes the mirror at B, and its reflected ray, extended backwards (dashed), meets the extension of OM at I. The dotted line is the normal at B.',
    [P(2, 3, r'利用反射定律，證明 $\angle$OBM $=\angle$IBM。', r'Using the law of reflection, show that $\angle$OBM $=\angle$IBM.',
       r'在 B 點入射角 = 反射角，所以 OB 與 IB 跟鏡面所成的角亦相等 (1)；反射光線與 BI 在同一直線上（對頂角），故 $\angle$OBM $=\angle$IBM (1)',
       r'At B, $i=r$, so the rays make equal angles with the mirror (1); the reflected ray and BI lie on the same straight line (vertically opposite angles), so $\angle$OBM $=\angle$IBM (1)', '1+1'),
     P(2, 3, r'由此證明 OM = MI。', r'Hence show that OM = MI.',
       r'$\triangle$OBM 和 $\triangle$IBM：BM 公共邊，$\angle$OMB $=\angle$IMB $=90^\circ$，$\angle$OBM $=\angle$IBM (1)；兩三角形全等 (ASA)，所以 OM = MI (1)',
       r'In $\triangle$OBM and $\triangle$IBM: BM is common, $\angle$OMB $=\angle$IMB $=90^\circ$ and $\angle$OBM $=\angle$IBM (1); the triangles are congruent (ASA), so OM = MI (1)', '1+1'),
     P(1, 2, r'為何由 O 射到鏡上任何一點的光，反射後都看來由同一點 I 發出？', r'Why does light from O reflected at any point of the mirror appear to come from the same point I?',
       r'對任何反射點 B 都有 OM = MI，I 的位置與 B 無關，所以所有反射光線反向延長都經過 I', r'OM = MI holds for any reflection point B, so I does not depend on B; all reflected rays extended backwards pass through I', '1')],
    fig=_fisq10('zh')))


# =====================================================================
# 平面鏡成像特點 S（7 題）
# =====================================================================
Q.append(s(1, 2, 3,
    r'一名學生站在一塊豎直平面鏡前 2.5 m，然後向後退 1.0 m。求她與她的像之間的新距離。',
    r'A student stands 2.5 m in front of a vertical plane mirror and then steps back 1.0 m. Find the new distance between her and her image.',
    r'物距 $=2.5+1.0=3.5$ m (1M)\par 距離 $=2\times3.5=7.0$ m (1A)',
    r'Object distance $=2.5+1.0=3.5$ m (1M)\par Distance $=2\times3.5=7.0$ m (1A)'))

d2s = 4.0 - 0.7 * 3.0
Q.append(s(2, 2, 4,
    r'一名學生起初站在一塊豎直平面鏡前 4.0 m，然後以 $0.7\ \mathrm{m\,s^{-1}}$ 的速率沿垂直於鏡面的方向走向鏡子，走了 3.0 s。求此時她與她的像之間的距離。',
    r'A student is initially 4.0 m in front of a vertical plane mirror. She then walks towards the mirror, perpendicular to it, at $0.7\ \mathrm{m\,s^{-1}}$ for 3.0 s. Find the distance between her and her image at that moment.',
    r'走了 $0.7\times3.0=2.1$ m，與鏡相距 $4.0-2.1=%s$ m (1M)\par 與像相距 $2\times%s=%s$ m (1A)' % (sf(d2s, 2), sf(d2s, 2), sf(2 * d2s, 2)),
    r'She walks $0.7\times3.0=2.1$ m and is $4.0-2.1=%s$ m from the mirror (1M)\par Distance from her image $=2\times%s=%s$ m (1A)' % (sf(d2s, 2), sf(d2s, 2), sf(2 * d2s, 2))))
assert sf(2 * d2s, 2) == '3.8'

Q.append(s(2, 3, 4,
    r'一個物體固定在一塊平面鏡前 1.2 m。把平面鏡沿垂直於鏡面的方向移近物體 0.35 m。求 (i) 物體與它的像之間的新距離；(ii) 像移動了多遠。',
    r'An object is fixed 1.2 m in front of a plane mirror. The mirror is moved 0.35 m towards the object, perpendicular to the mirror. Find (i) the new distance between the object and its image; (ii) how far the image moves.',
    r'(i) 物距 $=1.2-0.35=0.85$ m (1M)，距離 $=2\times0.85=1.7$ m (1A)\par (ii) 像由離物體 2.4 m 變為 1.7 m，移近物體 $2.4-1.7=0.70$ m (1A)',
    r'(i) Object distance $=1.2-0.35=0.85$ m (1M), distance $=2\times0.85=1.7$ m (1A)\par (ii) The image goes from 2.4 m to 1.7 m from the object, moving $2.4-1.7=0.70$ m towards it (1A)'))

Q.append(s(2, 2, 3,
    r'一隻貓坐在一塊豎直平面鏡前 0.6 m。貓主人站在貓的正後方，離鏡 1.5 m。求主人與貓的像之間的距離。',
    r'A cat sits 0.6 m in front of a vertical plane mirror. Its owner stands directly behind the cat, 1.5 m from the mirror. Find the distance between the owner and the image of the cat.',
    r'貓的像在鏡後 0.6 m (1M)\par 距離 $=1.5+0.6=2.1$ m (1A)',
    r'The image of the cat is 0.6 m behind the mirror (1M)\par Distance $=1.5+0.6=2.1$ m (1A)'))

Q.append(s(2, 2, 3,
    r'一盞燈掛在離地 2.6 m 處，地上平放了一塊大平面鏡。一名學生的眼睛離地 1.5 m，他向下望見燈的像。求他的眼睛與燈的像之間的豎直距離。',
    r'A lamp hangs 2.6 m above the floor, on which a large plane mirror lies flat. A student’s eyes are 1.5 m above the floor and he looks down at the image of the lamp. Find the vertical distance between his eyes and the image of the lamp.',
    r'燈的像在鏡面（地面）下 2.6 m (1M)\par 豎直距離 $=1.5+2.6=4.1$ m (1A)',
    r'The image of the lamp is 2.6 m below the mirror (floor) (1M)\par Vertical distance $=1.5+2.6=4.1$ m (1A)'))

vp5, vq5 = 0.4, 0.3
Q.append(s(3, 3, 5,
    r'一個小球在一塊豎直平面鏡前的地上滾動，它的速度垂直於鏡面的分量是 $0.4\ \mathrm{m\,s^{-1}}$（向着鏡），平行於鏡面的分量是 $0.3\ \mathrm{m\,s^{-1}}$。求小球的像相對於小球的速率。',
    r'A small ball rolls on the floor in front of a vertical plane mirror. Its velocity has a component of $0.4\ \mathrm{m\,s^{-1}}$ perpendicular to the mirror (towards it) and a component of $0.3\ \mathrm{m\,s^{-1}}$ parallel to the mirror. Find the speed of the image of the ball relative to the ball.',
    r'像的平行分量與小球相同（$0.3\ \mathrm{m\,s^{-1}}$，同方向），相對速度的平行分量為 0 (1)\par 像的垂直分量為 $0.4\ \mathrm{m\,s^{-1}}$，方向與小球相反 (1M)\par 相對速率 $=0.4+0.4=0.8\ \mathrm{m\,s^{-1}}$ (1A)',
    r'The image’s parallel component equals the ball’s ($0.3\ \mathrm{m\,s^{-1}}$, same direction), so the relative parallel component is 0 (1)\par The image’s perpendicular component is $0.4\ \mathrm{m\,s^{-1}}$ in the opposite direction (1M)\par Relative speed $=0.4+0.4=0.8\ \mathrm{m\,s^{-1}}$ (1A)'))

vp6, vm6 = 1.0, 0.4
vi6 = 2 * vm6 - vp6
rate6 = vp6 - vi6
Q.append(s(3, 3, 5,
    r'一名學生以 $1.0\ \mathrm{m\,s^{-1}}$ 走向一塊裝在小車上的豎直平面鏡，同時小車以 $0.4\ \mathrm{m\,s^{-1}}$ 沿同一方向駛離她（鏡面保持垂直於她的行進方向）。求 (i) 她與鏡的距離減小的速率；(ii) 她與她的像之間的距離減小的速率。',
    r'A student walks at $1.0\ \mathrm{m\,s^{-1}}$ towards a vertical plane mirror on a trolley, while the trolley moves away from her in the same direction at $0.4\ \mathrm{m\,s^{-1}}$ (the mirror stays perpendicular to her direction of motion). Find (i) the rate at which the distance between her and the mirror decreases; (ii) the rate at which the distance between her and her image decreases.',
    r'(i) $1.0-0.4=0.6\ \mathrm{m\,s^{-1}}$ (1A)\par (ii) 她與像的距離 = 2 × 她與鏡的距離 (1M)，減小的速率 $=2\times0.6=%s\ \mathrm{m\,s^{-1}}$ (1A)' % sf(rate6, 2),
    r'(i) $1.0-0.4=0.6\ \mathrm{m\,s^{-1}}$ (1A)\par (ii) The distance to the image is twice the distance to the mirror (1M), so it decreases at $2\times0.6=%s\ \mathrm{m\,s^{-1}}$ (1A)' % sf(rate6, 2)))
assert abs(rate6 - 1.2) < 1e-9


# =====================================================================
def _selfcheck():
    from collections import Counter
    assert len(Q) == 100, len(Q)
    cnt = Counter((q['topic'], q['kind']) for q in Q)
    assert cnt == Counter({('law', 'MC'): 33, ('law', 'SQ'): 20, ('law', 'S'): 13,
                           ('image', 'MC'): 17, ('image', 'SQ'): 10, ('image', 'S'): 7}), cnt
    for i, q in enumerate(Q):
        assert q['diff'] in (1, 2, 3)
        if q['kind'] == 'MC':
            for L in ('zh', 'en'):
                o = q.get('opts_' + L) or q['opts']
                assert len(o) == 4 and len(set(o)) == 4, (i, o)
            idx = 'ABCD'.index(q['answer'])
            o = q.get('opts_zh') or q['opts']
            assert o[idx] == q['_chk'], (i, o[idx], q['_chk'])
        elif q['kind'] == 'SQ':
            assert 2 <= len(q['parts']) <= 4, i
            assert 2 <= sum(p['marks'] for p in q['parts']) <= 8, i
        else:
            assert 2 <= q['marks'] <= 3, i
    d = Counter(q['diff'] for q in Q)
    a = Counter(q['answer'] for q in Q if q['kind'] == 'MC')
    nf = sum(1 for q in Q if q.get('fig') or q.get('fig_zh'))
    sqf = sum(1 for q in Q if q['kind'] == 'SQ' and (q.get('fig') or q.get('fig_zh') or 'tabular' in q['zh']))
    return dict(diff=sorted(d.items()), ans=sorted(a.items()), figs=nf, sq_fig_or_table=sqf)


if __name__ == '__main__':
    print(_selfcheck())
else:
    _selfcheck()
